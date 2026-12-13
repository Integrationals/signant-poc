"""The publisher's comparison and approval (WE-2390 design D-2; test plan k147ki1045, LA-1)."""
import hashlib, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]


def site(files):
    root = pathlib.Path(tempfile.mkdtemp())
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    return root


def compare(built, served, *approval):
    return subprocess.run([sys.executable, "tools/changed_pages.py", str(built), str(served), *approval], cwd=ROOT,
                          capture_output=True, text=True)


class ChangedPagesTests(unittest.TestCase):
    def setUp(self):
        self.built = site({"index.html": "a", "doc-1.html": "new text", "doc-3.html": "added", "favicon.svg": "f",
                           "model/top.htm": "m"})
        self.served = site({"index.html": "a", "doc-1.html": "old text", "doc-2.html": "removed", "favicon.svg": "f",
                            "model/top.htm": "m", "CNAME": "x", ".nojekyll": "", ".git/HEAD": "y"})
        self.listing = "changed doc-1.html\ngone doc-2.html\nnew doc-3.html"

    def test_nothing_changed(self):
        # LA-1 path 1: no page differs, so nothing needs approval.
        result = compare(self.served, self.served)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "no changed page"))

    def test_lists_and_stops_without_approval(self):
        # LA-1 path 2: the three changes, sorted by path, with the list's hash; CNAME, .nojekyll and .git are never listed.
        result = compare(self.built, self.served)
        self.assertEqual(result.returncode, 3)
        digest = hashlib.sha256(self.listing.encode()).hexdigest()
        self.assertEqual(result.stdout, f"{self.listing}\nsha256 {digest}\n")

    def test_stops_on_a_wrong_approval(self):
        # LA-1 path 3: a hash of another list publishes nothing.
        result = compare(self.built, self.served, hashlib.sha256(b"changed doc-1.html").hexdigest())
        self.assertEqual(result.returncode, 3)
        self.assertIn("does not match", result.stderr)

    def test_passes_on_the_right_approval(self):
        # LA-1 path 4: the approved list's own hash lets the publish go on.
        result = compare(self.built, self.served, hashlib.sha256(self.listing.encode()).hexdigest())
        self.assertEqual(result.returncode, 0)
        self.assertIn(self.listing, result.stdout)


if __name__ == "__main__":
    unittest.main()
