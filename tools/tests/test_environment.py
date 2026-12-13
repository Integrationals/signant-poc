"""The builder and the publisher take an environment and refuse to run without one (WE-2307 design D-4)."""
import os, pathlib, shutil, subprocess, sys, tempfile, unittest, unittest.mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
# The settings come from AWS Parameter Store; the tests read a stand-in with made-up values instead (task 2363).
os.environ["SITE_SETTINGS_FILE"] = str(ROOT / "tools" / "tests" / "settings_fixture.json")


def run(*args):
    return subprocess.run(list(args), cwd=ROOT, capture_output=True, text=True)


class EnvironmentTests(unittest.TestCase):
    def test_build_refuses_without_an_environment(self):
        result = run(sys.executable, "tools/build.py", "--out", tempfile.mkdtemp())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("name the environment", result.stderr)

    def test_build_refuses_an_unknown_environment(self):
        # Production is an environment since task 2363; any other name is refused.
        result = run(sys.executable, "tools/build.py", "--env", "staging", "--out", tempfile.mkdtemp())
        self.assertNotEqual(result.returncode, 0)

    def test_prod_build_calls_prod_sisu(self):
        # Task 2363: production's Ask Sisu calls production's own Sisu (task 2367), never dev's or QA's.
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "prod", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        ask = (out / "ask.html").read_text()
        self.assertIn('data-url="https://prod-sisu.example.invalid/', ask)
        self.assertIn('data-env="prod"', ask)

    def test_publish_takes_prod_and_its_own_repository(self):
        # The publisher accepts prod and names signant-poc-prod. git and the Pilot reader are stand-ins that only fail,
        # so the run stops at the Pilot fetch and can never clone or push.
        stubs = pathlib.Path(tempfile.mkdtemp())
        (stubs / "git").write_text("#!/bin/sh\nexit 1\n")
        (stubs / "git").chmod(0o755)
        env = {**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}", "PILOT_READER": "false",
               "PILOT_COPIES": str(stubs / "copies")}
        result = subprocess.run(["sh", "tools/publish.sh", "--env", "prod", "--dry-run"], cwd=ROOT, env=env,
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 2, result.stderr)
        self.assertNotIn("name the environment", result.stderr)

    def test_dev_build_has_every_page_and_dev_sisu(self):
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "dev", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(sorted(p.name for p in out.glob("*.html") if not p.name.startswith("doc-")),
                         sorted(["index.html", "business.html", "platform.html", "model.html", "ask.html",
                                 "build-log.html", "documents.html", "next-steps.html", "release-answers.html", "trial-map.html"]))
        self.assertIn("--g:#0b7d93", (out / "trial-map.html").read_text())
        self.assertEqual(len(list(out.glob("doc-*.html"))), 36)   # WE-2380: twelve person documents and the real-time reference design (k12ki1014)
        for p in out.glob("doc-*.html"):
            for private in ("mgb11914", "tz463", "op://", "523608012184"):
                self.assertNotIn(private, p.read_text(), p.name)
        self.assertEqual((out / "release-answers.html").read_text().count('class="ra-card '), 29)   # WE-2380: v2026.12.2's Release Answers
        self.assertIn('data-url="https://dev-sisu.example.invalid/', (out / "ask.html").read_text())
        self.assertIn('src="https://hex.example.invalid/dev-dashboard"', (out / "index.html").read_text())
        self.assertTrue((out / "model" / "integration" / "index.htm").is_file())
        self.assertIn("signant-hex-height", (out / "index.html").read_text())
        self.assertIn('class="dd-data"', (out / "platform.html").read_text())
        ask = (out / "ask.html").read_text()
        self.assertEqual(ask.count('<button type="button" class="s">'), 4)
        self.assertEqual(ask.count('<svg class="sisu'), 2)
        self.assertNotIn('id="ss-', ask)
        self.assertNotIn("{{", ask)
        for p in out.glob("*.html"):
            if p.name == "trial-map.html":
                continue
            text = p.read_text()
            self.assertIn("This is not Signant Health's site", text, p.name)
            self.assertIn("Ray Serrano, Integrationals", text, p.name)

    def test_ask_sisu_posts_only_to_its_own_sisu(self):
        # Review finding S-1 (k131ki982): a ?chat= in the page's address must not redirect the access code elsewhere.
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "qa", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        ask = (out / "ask.html").read_text()
        self.assertNotIn("get('chat')", ask)
        self.assertNotIn('get("chat")', ask)
        self.assertIn("url=chat.dataset.url||''", ask)

    def test_build_log_claims_only_what_sisu_shows(self):
        # Review finding S-2 (k131ki982): the page shows Sisu's reply only; the evidence under answers was removed (D-10).
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "qa", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        log = (out / "build-log.html").read_text()
        self.assertNotIn("lists under every answer", log)
        self.assertIn("only after a query ran for it", log)

    def test_release_answers_open_ask_sisu_with_the_whole_prompt(self):
        # Review finding S-3 (k131ki982): each prompt travels to Ask Sisu fully encoded, whatever characters it holds.
        import html as h, re, urllib.parse
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "qa", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (out / "release-answers.html").read_text()
        prompts = [h.unescape(p) for p in re.findall(r'<p class="ra-q">(.*?)</p>', page)]
        hrefs = [h.unescape(x) for x in re.findall(r'href="(ask\.html\?q=[^"]*)"', page)]
        self.assertEqual(len(prompts), 29)
        self.assertEqual(hrefs, ["ask.html?q=" + urllib.parse.quote(p, safe="") for p in prompts])

    def test_no_page_carries_a_private_detail(self):
        # Review finding S-4 (k131ki982): every built page and the model's report, not only the document pages.
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "qa", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        pages = [p for p in out.rglob("*") if p.suffix in (".html", ".htm", ".js", ".css") and p.is_file()]
        self.assertGreater(len(pages), 100)
        for p in pages:
            text = p.read_text(errors="replace")
            for private in ("mgb11914", "tz463", "op://", "523608012184", "arn:aws", "/home/claude/"):
                self.assertNotIn(private, text, str(p.relative_to(out)))

    @unittest.skipUnless(shutil.which("python3.11"), "python3.11 not installed")
    def test_build_runs_on_python_3_11(self):
        # Review finding S-5 (k131ki982): the builder parses on the oldest Python the workstations carry.
        result = run("python3.11", "-c", "import ast,sys; ast.parse(open('tools/build.py').read())")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_data_a_site_reads_comes_from_its_settings(self):
        # Task 2363 (Ray, 2026-12-07 19:41 ET): no sentence names the data a site reads in code; each environment's
        # setting "data" says it, and the switch to production changes the setting, not the code.
        import json
        settings = json.loads((ROOT / "tools" / "tests" / "settings_fixture.json").read_text())
        source = (ROOT / "tools" / "build.py").read_text()
        for fixed in ("the copy of the data this site reads", "QA is the copy this site", "the same copy of the data the dashboard and Sisu read"):
            self.assertNotIn(fixed, source)
        for env in ("dev", "qa", "prod"):
            data = settings[env]["data"]
            out = pathlib.Path(tempfile.mkdtemp())
            result = run(sys.executable, "tools/build.py", "--env", env, "--out", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f"this site reads {data}", (out / "release-answers.html").read_text())
            self.assertIn(f"read <mark>{data}</mark>", (out / "release-answers.html").read_text())
            log = (out / "build-log.html").read_text()
            self.assertIn(f"this site reads {data}", log)
            self.assertIn(f"This site and its dashboard read {data}", log)

    def test_hex_apps_come_from_each_environments_settings(self):
        # Task 2363 (Ray, 2026-12-07 20:17 to 20:19 ET): the site deals with Hex apps' URLs, never the apps. Each
        # environment's settings map an app's name to its URL; a page embeds an app by name; no URL is in the code.
        import json
        settings = json.loads((ROOT / "tools" / "tests" / "settings_fixture.json").read_text())
        self.assertNotIn("https://app.hex.tech/", (ROOT / "tools" / "build.py").read_text())
        for env in ("dev", "qa", "prod"):
            self.assertIn("dashboard", settings[env]["hex"])
            out = pathlib.Path(tempfile.mkdtemp())
            result = run(sys.executable, "tools/build.py", "--env", env, "--out", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            home = (out / "index.html").read_text()
            self.assertIn(f'src="{settings[env]["hex"]["dashboard"]}"', home)
            self.assertIn('data-hex="dashboard"', home)

    def test_a_page_naming_an_app_its_environment_lacks_is_refused(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import build
        with unittest.mock.patch.dict(build.ENVIRONMENTS, {"qa": {"sisu": "https://s", "repo": "r", "data": "QA", "hex": {}}}):
            with self.assertRaises(SystemExit) as stop:
                build.hex_embed("qa", "dashboard", "Signant trial dashboard")
        self.assertIn("dashboard", str(stop.exception))

    def test_qa_build_calls_qa_sisu(self):
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "qa", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        ask = (out / "ask.html").read_text()
        self.assertIn('data-url="https://qa-sisu.example.invalid/', ask)
        self.assertIn('data-env="qa"', ask)

    def test_ask_sends_its_environment_with_every_call(self):
        # WE-2370 design D-5 (test plan k136ki984, LA-6): one function serves every site
        # and refuses a call that names no environment, so the page sends its own, taken from data-env.
        out = pathlib.Path(tempfile.mkdtemp())
        result = run(sys.executable, "tools/build.py", "--env", "prod", "--out", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        ask = (out / "ask.html").read_text()
        self.assertIn("JSON.stringify({access_code:c,environment:chat.dataset.env,messages:history})", ask)
        self.assertEqual(ask.count("JSON.stringify({access_code:c"), 1)

    def test_publish_refuses_without_an_environment(self):
        for args in ([], ["--env", "staging"]):
            result = run("sh", "tools/publish.sh", *args)
            self.assertEqual(result.returncode, 2)

    def test_publish_refuses_an_argument_it_does_not_know(self):
        # WE-2361: a misplaced --dry-run once published the QA site for real (2026-12-07 22:20 UTC). git and the Pilot
        # reader are stand-ins that only fail, so this test can never clone, push or read, even while the guard is missing.
        stubs = pathlib.Path(tempfile.mkdtemp())
        (stubs / "git").write_text("#!/bin/sh\necho stand-in git refused >&2\nexit 1\n")
        (stubs / "git").chmod(0o755)
        env = {**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}", "PILOT_READER": "false",
               "PILOT_COPIES": str(stubs / "copies")}
        for args in (["--env", "qa", "x", "--dry-run"], ["--env", "qa", "--dry-run", "x"], ["--env", "qa", "--dryrun"],
                     ["--env", "dev", "--dry-run", "--dry-run"], ["--env", "qa", "--approve"],
                     ["--env", "qa", "--approve", "x", "--dry-run"]):   # WE-2390: --approve takes a hash and stands alone
            result = subprocess.run(["sh", "tools/publish.sh", *args], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2, (args, result.stderr))
            self.assertIn("name the environment", result.stderr)

    def test_publish_takes_an_approval(self):
        # WE-2390 design D-2 (test plan k147ki1045, LA-2 paths 2 and 3): --approve HASH, or nothing, after the environment
        # is accepted. git and the Pilot reader are stand-ins that only fail, so the run stops at the Pilot fetch and can
        # never clone, push or read.
        stubs = pathlib.Path(tempfile.mkdtemp())
        (stubs / "git").write_text("#!/bin/sh\necho stand-in git refused >&2\nexit 1\n")
        (stubs / "git").chmod(0o755)
        env = {**os.environ, "PATH": f"{stubs}:{os.environ['PATH']}", "PILOT_READER": "false",
               "PILOT_COPIES": str(stubs / "copies")}
        for args in (["--env", "qa", "--approve", "abc"], ["--env", "qa"]):
            result = subprocess.run(["sh", "tools/publish.sh", *args], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 2, (args, result.stderr))
            self.assertNotIn("name the environment", result.stderr)


if __name__ == "__main__":
    unittest.main()
