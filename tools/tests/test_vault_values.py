"""Settings whose values are held in the vault (task 2370, Sisu one function; Ray, 2026-12-08 14:13 to 14:16 ET): the
Hex dashboard's URL per environment comes from the vault item Hex Clinical Trial APP URLs of lines "<environment> <url>", read over Parameter
Store's copy, and a publish copies it into Parameter Store. No URL is held in code."""
import pathlib, sys, unittest
from types import SimpleNamespace
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import site_settings  # noqa: E402

NOTE = "dev https://hex.example.invalid/d\nqa https://hex.example.invalid/q\n\nprod https://hex.example.invalid/p\n"


def op(stdout, code=0):
    return SimpleNamespace(returncode=code, stdout=stdout)


class VaultValueTests(unittest.TestCase):
    def test_each_environment_takes_its_own_line(self):
        for env, url in (("dev", "/d"), ("qa", "/q"), ("prod", "/p")):
            self.assertEqual(site_settings.line_for(env, NOTE, "hex/dashboard"), "https://hex.example.invalid" + url)

    def test_bad_notes_are_refused(self):
        for text, env in (("prod", "prod"), ("prod a b", "prod"), ("prod https://a\nprod https://b", "prod"),
                          ("qa https://q", "prod"), ("prod http://insecure", "prod")):
            with self.assertRaises(SystemExit, msg=repr(text)):
                site_settings.line_for(env, text, "hex/dashboard")

    def test_load_reads_the_vault_over_the_store(self):
        store = {"sisu": "https://s", "repo": "r", "data": "QA", "hex": {"dashboard": "https://stale"}}
        with mock.patch.dict(site_settings.os.environ, {}, clear=False), \
                mock.patch.object(site_settings.os.environ, "get", return_value=None), \
                mock.patch.object(site_settings, "from_parameter_store", return_value=dict(store)), \
                mock.patch.object(site_settings.subprocess, "run", return_value=op(NOTE)):
            settings = site_settings.load("prod")
        self.assertEqual(settings["hex"]["dashboard"], "https://hex.example.invalid/p")

    def test_an_unreadable_vault_item_stops_the_build(self):
        with mock.patch.object(site_settings.subprocess, "run", return_value=op("", 1)), self.assertRaises(SystemExit):
            site_settings.vault_values("prod")

    def test_copy_writes_the_vault_value_under_the_environment(self):
        ssm = mock.MagicMock()
        session = mock.MagicMock()
        session.client.return_value = ssm
        key = '{"access_key_id": "a", "credential": "b", "region": "us-east-1"}'
        boto3 = SimpleNamespace(Session=mock.MagicMock(return_value=session))
        with mock.patch.dict(sys.modules, {"boto3": boto3}), \
                mock.patch.object(site_settings.subprocess, "run",
                                  side_effect=lambda args, **kw: op(key if args[2] == site_settings.AWS_KEY else NOTE)):
            site_settings.copy_from_vault("prod")
        ssm.put_parameter.assert_called_once_with(Name="/signant/site/prod/hex/dashboard",
                                                  Value="https://hex.example.invalid/p", Type="String",
                                                  Tier="Standard", Overwrite=True)

    def test_no_hex_url_held_in_code(self):
        # An app's address starts with its workspace id; build.py's pattern that hides addresses in documents is not one.
        for path in (ROOT / "tools").glob("*.py"):
            self.assertNotRegex(path.read_text(), r"app\.hex\.tech/[0-9a-f]{8}-", str(path))


if __name__ == "__main__":
    unittest.main()
