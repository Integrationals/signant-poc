"""The Pilot copies the build reads are fetched by a committed step, not kept by hand (WE-2361, site to QA)."""
import json, os, pathlib, re, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402

HEADER = re.compile(r"<!-- Pilot knowledge (\d+) item (\d+), version (\d{4}-\d\d-\d\d \d\d:\d\d|current): (.*) -->")


class FetchTests(unittest.TestCase):
    def fake_reader(self, folder):
        """A stand-in for the Pilot reader: answers `select pilot.item_get(N)` as pgq.sh does."""
        script = folder / "reader.py"
        script.write_text(
            "import json,re,sys\n"
            "n=int(re.search(r'item_get\\((\\d+)\\)',sys.stdin.read()).group(1))\n"
            "print(json.dumps({'item_get':{'found':True,'title':f'Item {n}','practice':f'# Item {n}\\nBody {n}\\n',"
            "'date_updated':'2026-12-07T04:42:04.007Z','knowledge_id':1,'knowledge_item_id':n}}))\n")
        return f"{sys.executable} {script}"

    def test_fetch_writes_every_item_the_build_reads(self):
        folder = pathlib.Path(tempfile.mkdtemp())
        copies = folder / "copies"
        env = {**os.environ, "PILOT_READER": self.fake_reader(folder), "PILOT_COPIES": str(copies)}
        result = subprocess.run([sys.executable, "tools/fetch_pilot.py"], cwd=ROOT, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for k, item in build.PILOT_ITEMS:
            text = (copies / f"k{k}ki{item}.md").read_text()
            first, body = text.split("\n", 1)
            m = HEADER.match(first)
            self.assertIsNotNone(m, first)
            self.assertEqual((m.group(1), m.group(2), m.group(3)), (str(k), str(item), "2026-12-07 04:42"))
            self.assertEqual(body, f"# Item {item}\nBody {item}\n")

    def test_fetch_stops_on_a_missing_item(self):
        folder = pathlib.Path(tempfile.mkdtemp())
        script = folder / "reader.py"
        script.write_text("import json\nprint(json.dumps({'item_get':{'found':False}}))\n")
        env = {**os.environ, "PILOT_READER": f"{sys.executable} {script}", "PILOT_COPIES": str(folder / "copies")}
        result = subprocess.run([sys.executable, "tools/fetch_pilot.py"], cwd=ROOT, env=env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not found", result.stderr)


if __name__ == "__main__":
    unittest.main()
