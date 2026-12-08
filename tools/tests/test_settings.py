"""The site's settings live outside the code, in AWS Parameter Store, one path per environment (task 2363; Ray,
2026-12-07 20:39 to 20:52 ET: an environment's change never needs a promotion)."""
import os, pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tools" / "tests" / "settings_fixture.json"
sys.path.insert(0, str(ROOT / "tools"))
import site_settings  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
