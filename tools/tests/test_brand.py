"""The EvidenceCore brand on every page (WE-2386 design D-1, D-2, D-3, D-5 and D-8; test plan k145ki1037, LA-1 to LA-3)."""
import os, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
# The settings come from AWS Parameter Store; the tests read a stand-in with made-up values instead (task 2363).
os.environ["SITE_SETTINGS_FILE"] = str(ROOT / "tools" / "tests" / "settings_fixture.json")
NAME_LINE = "EvidenceCore is the name of this proof of concept."


def dev_build():
    out = pathlib.Path(tempfile.mkdtemp())
    result = subprocess.run([sys.executable, "tools/build.py", "--env", "dev", "--out", str(out)], cwd=ROOT,
                            capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return out


class BrandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = dev_build()

    def framed(self):
        # The trial map is shown only inside the Business page, so it carries no frame of its own.
        return [p for p in self.out.glob("*.html") if p.name != "trial-map.html"]

    def test_every_framed_page_carries_the_brand(self):
        # LA-1, path 1 (D-1, D-2, D-3, D-5): favicon, tab title, lockup and name line on every framed page.
        self.assertTrue((self.out / "favicon.svg").exists())
        for p in self.framed():
            html = p.read_text()
            self.assertIn('rel="icon" type="image/svg+xml" href="favicon.svg"', html, p.name)
            self.assertRegex(html, r"<title>[^<]* · EvidenceCore, a Signant proof of concept</title>", p.name)
            self.assertIn("Evidence<i>Core</i>", html, p.name)
            self.assertIn(NAME_LINE, html, p.name)

    def test_every_framed_page_carries_the_tagline(self):
        # WE-2387, LA-1 (D-1): the header says what the site is.
        for p in self.framed():
            html = p.read_text()
            self.assertIn("<span>a proof of concept for Signant Health</span>", html, p.name)   # the header's own span
            self.assertNotIn("a demo for Signant Health", html, p.name)

    def test_trial_map_carries_no_frame(self):
        # LA-1, path 2: the trial map opens inside the Business page.
        html = (self.out / "trial-map.html").read_text()
        for absent in ("brand-bar", "favicon.svg", NAME_LINE):
            self.assertNotIn(absent, html)

    def test_working_title_gone_from_the_footer(self):
        # LA-2, path 1 (D-2): the footer names EvidenceCore and no working title.
        footer = (ROOT / "tools" / "footer.html").read_text()
        self.assertIn(NAME_LINE, footer)
        self.assertNotIn("EvidentAI", footer)

    def test_working_title_gone_from_the_release_answers(self):
        # LA-2, path 2 (D-8): the Release Answers carry the same name line and no working title.
        html = (self.out / "release-answers.html").read_text()
        self.assertGreaterEqual(html.count(NAME_LINE), 2)   # the footer's and the answers' own
        self.assertNotIn("EvidentAI", html)

    def test_working_title_refused_anywhere_else(self):
        # LA-2, path 3 (D-1, D-2, D-8): no "EvidentAI" on any built page, the Model page's ER/Studio reports included.
        pages = list(self.out.glob("*.html")) + [p for p in (self.out / "model").rglob("*") if p.suffix in (".htm", ".html")]
        self.assertTrue(any(p.parent.name in ("mart", "integration") for p in pages))   # the reports were built
        found = {str(p.relative_to(self.out)): p.read_text(errors="replace").count("EvidentAI") for p in pages}
        self.assertEqual({name: count for name, count in found.items() if count}, {})

    def test_publish_copies_the_favicon(self):
        # LA-3 (D-5): the publisher copies favicon.svg with the pages.
        self.assertRegex((ROOT / "tools" / "publish.sh").read_text(), r'cp "\$O"/\*\.html "\$O"/favicon\.svg')


if __name__ == "__main__":
    unittest.main()
