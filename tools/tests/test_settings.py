"""The site's settings live outside the code, in AWS Parameter Store, one path per environment (task 2363; Ray,
2026-12-07 20:39 to 20:52 ET: an environment's change never needs a promotion)."""
import contextlib, html, importlib.util, io, json, os, pathlib, subprocess, sys, tempfile, unittest, unittest.mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tools" / "tests" / "settings_fixture.json"
sys.path.insert(0, str(ROOT / "tools"))
import build, site_settings  # noqa: E402


class SettingsTests(unittest.TestCase):
    def test_no_settings_file_in_the_repository(self):
        self.assertFalse((ROOT / "tools" / "environments.json").exists())

    def test_parameter_names_become_settings(self):
        params = [{"Name": "/signant/site/qa/sisu", "Value": "https://s"}, {"Name": "/signant/site/qa/repo", "Value": "r"},
                  {"Name": "/signant/site/qa/data", "Value": "QA"}, {"Name": "/signant/site/qa/hex/dashboard", "Value": "https://h"}]
        self.assertEqual(site_settings.nest("qa", params),
                         {"sisu": "https://s", "repo": "r", "data": "QA", "hex": {"dashboard": "https://h"}})

    def test_a_missing_setting_is_refused_by_name(self):
        with self.assertRaises(SystemExit) as stop:
            site_settings.check("qa", {"sisu": "https://s", "data": "QA"})
        self.assertIn("repo", str(stop.exception))

    def test_an_environment_with_no_settings_is_refused(self):
        env = {**os.environ, "SITE_SETTINGS_FILE": str(FIXTURE)}
        result = subprocess.run([sys.executable, "tools/site_settings.py", "staging", "repo"], cwd=ROOT, env=env,
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("staging", result.stderr)

    def test_one_setting_read_by_name(self):
        env = {**os.environ, "SITE_SETTINGS_FILE": str(FIXTURE)}
        result = subprocess.run([sys.executable, "tools/site_settings.py", "prod", "repo"], cwd=ROOT, env=env,
                                capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "signant-poc-prod"), result.stderr)

    # The page with a sign-in, or today's (WE-2460 design k173ki1198, D-9; test plan k173ki1199, logic area 5)

    def ask_body(self, env):
        settings = json.loads(FIXTURE.read_text())[env]
        with unittest.mock.patch.dict(build.ENVIRONMENTS, {env: settings}):
            return build.ask_body(env), settings

    def test_S_01_the_new_page(self):
        body, settings = self.ask_body("demo")
        new = settings["signed_in"]
        self.assertIn(f'data-url="{new["sisu"]}" data-issuer="{new["issuer"]}" data-client="{new["client"]}"', body)
        for absent in (settings["sisu"], "access_code", "sisu_code", "{{"):
            self.assertNotIn(absent, body)
        for question in ("How many people took part at each site?", "Did the peanut patch work, by dose?", "Did the body respond, by dose?",
                         "Who took part, by age and sex?", "Who is in the unreleased trial?"):
            self.assertIn(f'<button type="button" class="s" disabled>{question}</button>', body)

    def test_S_02_the_old_page(self):
        for env in ("dev", "qa", "prod"):
            body, settings = self.ask_body(env)
            today = (ROOT / "tools" / "ask.html").read_text()
            for place, value in (('data-url="" data-env=""', f'data-url="{settings["sisu"]}" data-env="{env}"'), ("{{HEAD_FACE}}", build.sisu_face(34, "sh")),
                                 ("{{SUGGESTIONS}}", "".join(f'<button type="button" class="s">{html.escape(q)}</button>' for q in build.SUGGESTIONS))):
                today = today.replace(place, value)
            self.assertEqual(body, today, env)

    def test_S_03_half_a_setting(self):
        whole = json.loads(FIXTURE.read_text())["demo"]
        self.assertEqual(site_settings.check("demo", whole), whole)
        for missing in ("sisu", "issuer", "client"):
            for half in ({k: v for k, v in whole["signed_in"].items() if k != missing}, {missing: "", **{k: v for k, v in whole["signed_in"].items() if k != missing}}):
                with self.assertRaises(SystemExit) as stop:
                    site_settings.check("demo", {**whole, "signed_in": half})
                self.assertIn(f"missing signed_in/{missing} ", str(stop.exception))
        with tempfile.TemporaryDirectory() as folder:
            settings = pathlib.Path(folder) / "settings.json"
            settings.write_text(json.dumps({"demo": {**whole, "signed_in": {"client": "demo-client"}}}))
            result = subprocess.run([sys.executable, "tools/build.py", "--env", "demo", "--out", folder + "/out"], cwd=ROOT,
                                    env={**os.environ, "SITE_SETTINGS_FILE": str(settings)}, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("missing signed_in/sisu, signed_in/issuer ", result.stderr)
            self.assertFalse((pathlib.Path(folder) / "out").exists())

    def test_S_03_half_a_setting_taken_away(self):
        # "none" is not set, so one or two of them beside a real value are half a setting
        whole = json.loads(FIXTURE.read_text())["demo"]
        for gone in (["sisu"], ["issuer"], ["client"], ["sisu", "issuer"], ["sisu", "client"], ["issuer", "client"]):
            with self.assertRaises(SystemExit) as stop:
                site_settings.check("demo", {**whole, "signed_in": {**whole["signed_in"], **dict.fromkeys(gone, "none")}})
            self.assertIn(f"missing {', '.join('signed_in/' + name for name in gone)} under", str(stop.exception))

    def test_the_dashboard_needs_the_sign_in(self):
        # WE-2500: the app in Cube is a fourth setting. It may be missing or "none", and is of no use without the other three
        show = json.loads(FIXTURE.read_text())["show"]
        self.assertEqual(site_settings.check("show", show), show)
        for off in ({"dashboard": "none"}, {}):
            three = {k: v for k, v in show["signed_in"].items() if k != "dashboard"}
            self.assertEqual(site_settings.check("show", {**show, "signed_in": {**three, **off}})["signed_in"], three)
        with self.assertRaises(SystemExit) as stop:
            site_settings.check("show", {**show, "signed_in": {"dashboard": "https://d"}})
        self.assertIn("missing signed_in/sisu, signed_in/issuer, signed_in/client under", str(stop.exception))

    def test_S_04_the_way_back(self):
        # Set, unset and set again, from the admin script through the store to the pages. Only the sign-in comes and goes
        fixture = json.loads(FIXTURE.read_text())
        before, new = fixture["qa"], fixture["demo"]["signed_in"]
        held = {f"/signant/site/qa/{name}": before[name] for name in ("sisu", "repo", "data")} | {"/signant/site/qa/hex/dashboard": before["hex"]["dashboard"]}

        def read():
            with tempfile.TemporaryDirectory() as folder:
                settings = pathlib.Path(folder) / "settings.json"
                settings.write_text(json.dumps({"qa": site_settings.nest("qa", [{"Name": n, "Value": v} for n, v in held.items()])}))
                with unittest.mock.patch.dict(os.environ, {"SITE_SETTINGS_FILE": str(settings)}):
                    return site_settings.load("qa")

        def pages(settings):
            with unittest.mock.patch.dict(build.ENVIRONMENTS, {"qa": settings}):
                return {p[0]: build.page("qa", *p) for p in build.PAGES}

        today = pages(before)
        there = [word for name, value in new.items() for word in ("--set", f"signed_in/{name}={value}")]
        for turn in ("set", "set again"):
            self.admin("--env", "qa", *there, held=held)
            self.assertEqual(read(), {**before, "signed_in": new}, turn)
            self.assertIn(f'data-client="{new["client"]}"', pages(read())["ask.html"], turn)
            self.admin("--env", "qa", "--unset", "signed_in", held=held)
            self.assertEqual(read(), before, turn)
            self.assertEqual(pages(read()), today, turn)

    def built(self, env, name):
        with unittest.mock.patch.dict(build.ENVIRONMENTS, {env: json.loads(FIXTURE.read_text())[env]}):
            return build.page(env, *next(p for p in build.PAGES if p[0] == name))

    def test_the_text_above_the_chat_fits_its_sisu(self):
        new = ("Sisu, this proof of concept&#x27;s research agent, answers questions about the trials in your own words. Every number comes from a "
               "query on the trials&#x27; defined metrics, and what you see depends on who you are.")
        today = html.escape(next(p for p in build.PAGES if p[0] == "ask.html")[2])
        self.assertIn("about the two trials", today)
        for env, shown, absent in (("demo", new, today), ("dev", today, new), ("qa", today, new), ("prod", today, new)):
            page = self.built(env, "ask.html")
            self.assertEqual((page.count(f'<p class="lead">{shown}</p>'), page.count(absent)), (1, 0), env)

    def test_the_release_answers_open_only_todays_sisu(self):
        # Their questions belong to today's Sisu, and would be lost at the sign-in (G-5)
        for env, buttons in (("demo", 0), ("dev", 29), ("qa", 29), ("prod", 29)):
            page = self.built(env, "release-answers.html")
            self.assertEqual((page.count('class="ra-card '), page.count(">Ask Sisu</a></div></div>"), page.count("ask.html?q=")), (29, buttons, buttons), env)

    def admin(self, *args, held=None):
        """setup/site_settings.py with a stand-in for Parameter Store: what it asked of it, and what it said. `held` is what the store holds.
        As in AWS, the login may write and read a setting and never delete one."""
        spec = importlib.util.spec_from_file_location("setup_site_settings", ROOT / "setup" / "site_settings.py")
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        store = unittest.mock.MagicMock()
        store.delete_parameters.side_effect = store.delete_parameter.side_effect = PermissionError("AccessDeniedException")
        if held is not None:
            store.put_parameter.side_effect = lambda Name, Value, **_: held.update({Name: Value})
        with unittest.mock.patch.object(script, "client", return_value=store), contextlib.redirect_stdout(io.StringIO()) as said:
            script.main(list(args))
        return store, said.getvalue()

    def test_the_sign_in_is_set_and_taken_away_by_name(self):
        # The guide's step C2: the three settings, and --unset signed_in as the way back to today's page
        names = ["/signant/site/qa/signed_in/sisu", "/signant/site/qa/signed_in/issuer", "/signant/site/qa/signed_in/client", "/signant/site/qa/signed_in/dashboard"]
        wrote = lambda store: [(c.kwargs["Name"], c.kwargs["Value"]) for c in store.put_parameter.call_args_list]   # noqa: E731
        store, _ = self.admin("--env", "qa", "--set", "signed_in/sisu=https://s", "--set", "signed_in/issuer=https://i", "--set", "signed_in/client=c")
        self.assertEqual(wrote(store), list(zip(names, ("https://s", "https://i", "c"))))
        store, said = self.admin("--env", "qa", "--unset", "signed_in")
        self.assertEqual(wrote(store), [(name, "none") for name in names])
        self.assertEqual(said, "".join(f"unset {name}\n" for name in names))
        for wrong in (["--set", "signed_in/other=x"], ["--unset", "sisu"], ["--unset", "signed_in", "--set", "signed_in/client=c"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                self.admin("--env", "qa", *wrong)


if __name__ == "__main__":
    unittest.main()
