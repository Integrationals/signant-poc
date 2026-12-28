"""One build of each environment for a whole run, shared by the tests that only read it (Application Testing, k12ki908, principle 10).

The three builds start when the first test file that needs them is loaded, so they run side by side and beside the tests of the page with
the sign-in. They are removed when the run ends. A test that expects a build to be refused makes its own."""
import atexit, functools, os, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tools" / "tests" / "settings_fixture.json"   # made-up values in place of AWS Parameter Store (task 2363)
FOLDER = tempfile.TemporaryDirectory()
BUILDS = {e: subprocess.Popen([sys.executable, "tools/build.py", "--env", e, "--out", f"{FOLDER.name}/{e}"], cwd=ROOT,
                              env={**os.environ, "SITE_SETTINGS_FILE": str(FIXTURE)}, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
          for e in ("dev", "qa", "prod")}


@functools.cache
def built(environment):
    """The folder of this environment's build. A failed build fails every test that asks for it, with what the builder said."""
    said = BUILDS[environment].communicate()[1]
    if BUILDS[environment].returncode:
        raise AssertionError(f"the {environment} build failed: {said}")
    return pathlib.Path(FOLDER.name) / environment


@atexit.register
def removed():
    for build in BUILDS.values():   # one that no test asked for may still run
        build.kill()
        build.wait()
    FOLDER.cleanup()
