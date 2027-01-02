"""The dashboard's page with a sign-in at Okta, and Cube's app in the place of Hex (WE-2500 design k181ki1238, D-18; test plan k181ki1239, area V).

The browser, and the stand-in for Okta in it, are those of test_ask_signed_in.py. Two more stand-ins answer here: the function that opens the
app, and Cube, whose page holds the app in a frame of its own, as Cube's does."""
import os, pathlib, sys, unittest, unittest.mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
os.environ["SITE_SETTINGS_FILE"] = str(ROOT / "tools" / "tests" / "settings_fixture.json")
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "tests")]
import build, site_settings  # noqa: E402
import test_ask_signed_in as ask  # noqa: E402

HOME = "https://site.example.invalid/index.html"
SISU = "    if (url.host === 'demo-new-sisu.example.invalid') return sisu(route, request);\n"
STAND_INS = r"""
    if (url.host === 'opener.example.invalid') {
      s.calls.push({to: 'opener', method: request.method(), authorization: request.headers().authorization || null, sent: request.postData()});
      const [status, body] = (s.openings || []).shift() || [200, {address: `https://cube.example.invalid/embed/dashboard/abc?session=${s.calls.filter(c => c.to === 'opener').length}-${s.who}`}];
      if (s.slowly) await new Promise(go => { s.go = go; });
      if (status === null) return route.abort();
      return route.fulfill({status, headers: s.cors, contentType: 'application/json', body: JSON.stringify(body)});
    }
    if (url.host === 'cube.example.invalid') return route.fulfill({contentType: 'text/html', body: `<body>${url.search}<iframe src="https://app.example.invalid/"></iframe></body>`});
    if (url.host === 'app.example.invalid') return route.fulfill({contentType: 'text/html', body: 'the app'});
"""
assert SISU in ask.BRIDGE and "ask.html'" in ask.BRIDGE
BRIDGE = ask.BRIDGE.replace("/ask.html'", "/index.html'", 1).replace("'**/*', (route", "'**/*', async (route", 1).replace(SISU, STAND_INS, 1)
SAYS = {401: ("sign in again", "Please sign in again."), 403: ("not for you", "This dashboard is not open to you yet."),
        409: ("not the same key", "Your key has changed, and the dashboard does not know it yet. Please tell Ray."), 502: ("failed", "The dashboard could not be opened just now. Please try again.")}


def home(env):
    with unittest.mock.patch.dict(build.ENVIRONMENTS, {env: site_settings.load(env)}):
        return build.page(env, *next(p for p in build.PAGES if p[0] == "index.html"))


class DashboardSignedInTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with unittest.mock.patch.object(ask, "BRIDGE", BRIDGE):
            cls.page = ask.Page(home("show"))
        cls.page.address_of = HOME

    @classmethod
    def tearDownClass(cls):
        cls.page.close()

    def signed_in(self, who="Dana", **options):
        self.page.open(**options)
        self.page.sign_in(who)
        return self.page

    def sent_back(self, **options):           # one whose sign-in does not last until the dashboard is open
        self.page.open(**options)
        self.page.click("#sign-in")
        return self.page

    def frames(self):
        return self.page.run("return page.$$eval('#app iframe', all => all.map(f => f.src.split('session=')[1]))")

    def opened(self, *sessions):
        self.page.run("await page.waitForFunction(n => document.querySelectorAll('#app iframe').length === n, args.n)", n=len(sessions))
        self.assertEqual(self.frames(), list(sessions))

    def said(self, words):
        self.page.run("await page.waitForFunction(t => document.querySelector('#said').innerText.includes(t), args.words)", words=words)

    def from_frame(self, js, **args):
        """The app, in its frame inside Cube's frame, does something. Then the page has had the time to hear it."""
        self.page.run("const app = await (async () => { for (;;) { const f = page.frames().find(f => f.url().startsWith('https://app.')); if (f) return f; await page.waitForTimeout(10); } })();"
                      "await app.evaluate(args.code); await page.waitForTimeout(50)", code=js, **args)

    def height(self):
        return self.page.run("return page.$eval('#app iframe', f => f.offsetHeight)")

    def test_V_01_nobody_has_signed_in(self):
        page = self.page
        page.open()
        self.assertEqual((page.is_visible("#sign-in"), page.is_visible("#sign-out"), self.frames(), page.calls("opener")), (True, False, [], []))
        self.assertNotIn("hex.example.invalid", page.html)

    def test_V_02_back_from_okta(self):
        page = self.signed_in()
        self.opened("1-Dana")
        self.assertIn("Dana", page.run("return page.innerText('#who')"))
        call, = page.calls("opener")
        self.assertEqual((call["method"], call["authorization"], call["sent"]), ("POST", "Bearer access-Dana-1", None))
        self.assertEqual(page.calls("authorize")[0]["sent"]["redirect_uri"], HOME)
        self.assertEqual(page.address(), HOME)
        self.assertEqual(page.kept(), [[], [["signed in", "yes"]]])
        self.assertTrue(page.run("return page.$eval('#app', e => { const r = e.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; })"))

    def test_V_03_refused(self):
        for status, (word, sentence) in SAYS.items():
            with self.subTest(word):
                page = (self.sent_back if status == 401 else self.signed_in)(openings=[[status, {"error": word}]])
                self.said(sentence)
                self.assertEqual((self.frames(), page.is_visible("#sign-in")), ([], status == 401))
        for opening in ([None, {}], [200, {"address": "javascript:alert(1)"}], [200, {}]):
            with self.subTest(opening):
                self.signed_in(openings=[opening])
                self.said(SAYS[502][1])
                self.assertEqual(self.frames(), [])

    def test_V_04_signed_out(self):
        page = self.signed_in()
        self.opened("1-Dana")
        page.sign_out()
        self.opened()
        self.assertEqual((page.is_visible("#sign-in"), "Dana" in page.run("return page.innerText('#app')")), (True, False))
        page.until("s.calls.some(c => c.to === 'revoke')")
        self.assertEqual(page.calls("revoke")[0]["sent"]["token"], "refresh-Dana-1")

    def test_V_05_another_person(self):
        page = self.signed_in()
        self.opened("1-Dana")
        page.sign_out()
        page.sign_in("Kim")
        self.opened("2-Kim")
        self.assertEqual(page.calls("opener")[1]["authorization"], "Bearer access-Kim-1")

    def test_V_06_its_time_has_run_out(self):
        page = self.signed_in(seconds=59)
        self.opened("1-Dana")
        page.run("const cube = page.frames().find(f => f.url().startsWith('https://cube.')); await cube.evaluate(() => parent.postMessage({source: 'cube-embed', type: 'cube:event:error'}, '*'))")
        self.said("The dashboard has closed.")
        self.opened()
        page.click("#again")
        self.opened("2-Dana")
        self.assertEqual(page.calls("opener")[1]["authorization"], "Bearer access-Dana-2")     # renewed once, before the first opening: a minute was not left
        page.run("await page.evaluate(() => window.postMessage({source: 'cube-embed', type: 'cube:event:error'}, '*')); await page.waitForTimeout(50)")
        self.opened("2-Dana")                     # the page itself is not Cube

    def test_V_06_not_renewed(self):
        page = self.sent_back(seconds=59, refuses=True)
        self.said(SAYS[401][1])
        self.assertEqual((self.frames(), page.calls("opener"), page.is_visible("#sign-in")), ([], [], True))

    def test_V_07_its_height(self):
        page = self.signed_in()
        self.opened("1-Dana")
        before = self.height()
        tell = "top.postMessage({type: 'evidencecore-height', height: %s}, '*')"
        for wrong in ("50", "90000", "'x'", "null"):
            self.from_frame(tell % wrong)
            self.assertEqual(self.height(), before)
        page.run("await page.evaluate(() => window.postMessage({type: 'evidencecore-height', height: 1500}, '*')); await page.waitForTimeout(50)")
        self.assertEqual(self.height(), before)
        self.from_frame(tell % 1500)
        self.assertGreaterEqual(self.height(), 1500)
        self.from_frame(tell % 260)               # a person without a key sees two sentences
        self.assertLess(self.height(), 300)

    def test_V_08_a_strange_answer_from_okta(self):
        page = self.page
        for options in ({"address": "?code=stolen&state=x"}, {"strange": True}, {"denied": True}):
            with self.subTest(options):
                page.open(**options)
                if "address" not in options:
                    page.click("#sign-in")
                self.said("The sign-in did not work. Please try again.")
                self.assertEqual((page.calls("token"), page.calls("opener"), page.address()), ([], [], HOME))

    def test_V_09_signed_out_while_it_opens(self):
        page = self.signed_in(slowly=True)
        page.until("s.go")
        page.sign_out()
        page.go_on()
        page.run("await page.waitForTimeout(80)")
        self.assertEqual((self.frames(), page.run("return page.innerText('#said')")), ([], ""))

    def test_V_10_a_site_without_the_function(self):
        for env in ("demo", "qa"):
            html = home(env)
            self.assertIn(f'src="https://hex.example.invalid/{env}-dashboard"', html)
            self.assertNotIn('id="app"', html)

    def test_V_11_half_the_settings(self):
        with unittest.mock.patch.dict(build.ENVIRONMENTS, {"show": site_settings.load("show")}):
            settings = build.ENVIRONMENTS["show"]
        for gone in ("sisu", "issuer", "client"):
            half = settings | {"signed_in": {k: v for k, v in settings["signed_in"].items() if k != gone}}
            with self.subTest(gone), self.assertRaises(SystemExit) as stop:
                site_settings.check("show", half)
            self.assertIn(f"signed_in/{gone}", str(stop.exception))
        without = site_settings.check("show", settings | {"signed_in": settings["signed_in"] | {"dashboard": site_settings.NOT_SET}})
        self.assertNotIn("dashboard", without["signed_in"])

    def test_V_12_a_phone_and_the_keyboard_alone(self):
        page = self.page
        page.open(width=360)
        page.set(who="Dana", n=0)
        page.run("await page.focus('#sign-in')")
        page.press("Enter")
        self.opened("1-Dana")
        self.assertLessEqual(page.run("return page.evaluate(() => document.documentElement.scrollWidth)"), 360)
        page.run("await page.focus('#sign-out')")
        page.press("Enter")
        page.back_from_okta()
        self.opened()
        self.assertEqual([line for line in page.run("return s.log") if "error" in line.lower()], [])

    def test_V_13_opened_after_a_sign_in(self):
        page = self.signed_in()
        self.opened("1-Dana")
        page.again("#next")
        self.opened("2-Dana")
        self.assertEqual((page.address(), page.calls("authorize")[1]["sent"]["prompt"]), (HOME + "#next", "none"))
        self.assertIn("Dana", page.run("return page.innerText('#who')"))

    def test_V_14_okta_knows_nobody_any_more(self):
        page = self.signed_in()
        self.opened("1-Dana")
        page.set(session=False)
        page.again()
        page.until("s.calls.filter(c => c.to === 'authorize').length === 2")
        page.run("await page.waitForURL(url => url.host === 'site.example.invalid'); await page.waitForTimeout(80)")
        self.assertEqual((page.is_visible("#sign-in"), page.run("return page.innerText('#said')"), page.kept()), (True, "", [[], []]))
        page.again()
        page.run("await page.waitForTimeout(80)")
        self.assertEqual((len(page.calls("authorize")), page.address()), (2, HOME))

    def test_V_15_the_sign_out_is_okta_s_too(self):
        page = self.signed_in()
        self.opened("1-Dana")
        page.sign_out()
        self.assertEqual(page.calls("logout")[0]["sent"], {"id_token_hint": "id-token-Dana", "post_logout_redirect_uri": HOME})
        self.assertEqual(page.kept(), [[], []])
        page.sign_in("Kim")
        self.assertEqual([c["sent"]["prompt"] for c in page.calls("authorize")], ["login", "login"])

    def test_V_16_signed_out_on_another_page(self):
        page = self.signed_in()
        self.opened("1-Dana")
        page.run("s.other = await page.context().newPage(); await s.other.goto(args.to); await s.other.waitForSelector('#sign-out'); await s.other.click('#sign-out')", to=HOME)
        self.opened()
        page.run("await page.waitForSelector('#sign-in')")
        self.assertNotIn("Dana", page.run("return page.innerText('#app')"))
        page.run("await page.evaluate(() => localStorage.clear())")

    def test_V_16_back_from_the_history(self):
        page = self.signed_in()
        self.opened("1-Dana")
        page.run("await page.evaluate(() => { localStorage.clear(); dispatchEvent(new PageTransitionEvent('pageshow', {persisted: true})); })")
        self.opened()
        self.assertTrue(page.is_visible("#sign-in"))

    def test_the_words_of_the_page_name_cubes_views(self):
        html = home("show")
        for view in ("Did it work?", "Who was in it?", "Who responds?", "Running the trials", "Explore"):
            self.assertIn(view, html)
        self.assertNotIn("Hex", html)
