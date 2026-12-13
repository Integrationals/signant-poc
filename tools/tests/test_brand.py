"""The EvidenceCore brand on every page (WE-2386 design D-1, D-2, D-3, D-5 and D-8; test plan k145ki1037, LA-1 to LA-3)."""
import os, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
# The settings come from AWS Parameter Store; the tests read a stand-in with made-up values instead (task 2363).
os.environ["SITE_SETTINGS_FILE"] = str(ROOT / "tools" / "tests" / "settings_fixture.json")
HISTORY = "EvidenceCore is the name of this proof of concept; its working title was EvidentAI."


def dev_build():
    out = pathlib.Path(tempfile.mkdtemp())
    result = subprocess.run([sys.executable, "tools/build.py", "--env", "dev", "--out", str(out)], cwd=ROOT,
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return out


def outside_history(html):
    """LA-2: the working title's occurrences once the history line is taken out."""
    return html.replace(HISTORY, "").count("EvidentAI")


class BrandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = dev_build()

    def framed(self):
        # The trial map is shown only inside the Business page, so it carries no frame of its own.
        return [p for p in self.out.glob("*.html") if p.name != "trial-map.html"]

    def test_every_framed_page_carries_the_brand(self):
        # LA-1, path 1 (D-1, D-3, D-5): favicon, tab title, lockup and history line on every framed page.
        self.assertTrue((self.out / "favicon.svg").exists())
        for p in self.framed():
            html = p.read_text()
            self.assertIn('rel="icon" type="image/svg+xml" href="favicon.svg"', html, p.name)
            self.assertRegex(html, r"<title>[^<]* · EvidenceCore, a Signant proof of concept</title>", p.name)
            self.assertIn("Evidence<i>Core</i>", html, p.name)
            self.assertIn(HISTORY, html, p.name)

    def test_trial_map_carries_no_frame(self):
        # LA-1, path 2: the trial map opens inside the Business page.
        html = (self.out / "trial-map.html").read_text()
        for absent in ("brand-bar", "favicon.svg", HISTORY):
            self.assertNotIn(absent, html)

    def test_working_title_allowed_in_the_footer_line(self):
        # LA-2, path 1 (D-2): the footer's history line is the only working title on an ordinary page.
        self.assertEqual(outside_history((self.out / "index.html").read_text()), 0)

    def test_working_title_allowed_in_the_release_answers_sentence(self):
        # LA-2, path 2 (D-8): the Release Answers carry the same history sentence, beside the footer's.
        html = (self.out / "release-answers.html").read_text()
        self.assertGreaterEqual(html.count(HISTORY), 2)
        self.assertEqual(outside_history(html), 0)

    def test_working_title_refused_anywhere_else(self):
        # LA-2, path 3 (D-1, D-8): no other "EvidentAI" on any built page.
        found = {p.name: outside_history(p.read_text()) for p in self.out.glob("*.html")}
        self.assertEqual({name: count for name, count in found.items() if count}, {})

    def test_publish_copies_the_favicon(self):
        # LA-3 (D-5): the publisher copies favicon.svg with the pages.
        self.assertRegex((ROOT / "tools" / "publish.sh").read_text(), r'cp "\$O"/\*\.html "\$O"/favicon\.svg')


if __name__ == "__main__":
    unittest.main()
