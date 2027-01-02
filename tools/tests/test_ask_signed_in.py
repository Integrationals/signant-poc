"""The Ask page with a sign-in at Okta (WE-2460 design k173ki1198, D-6; test plan k173ki1199, logic areas 2 and 3, A-06 and A-07).

The page runs in a real browser, through the Playwright of Node that is on the machine (guide k173ki1200, G-8). The stand-ins for Okta
and for Sisu answer inside that browser at their made-up addresses, and every other address is refused, so nothing leaves the machine.
All the tests share one built page and one browser, and each gets a fresh browser session. NODE_PATH names Playwright's folder."""
import json, os, pathlib, re, subprocess, sys, unittest, unittest.mock

ROOT = pathlib.Path(__file__).resolve().parents[2]
# The settings come from AWS Parameter Store; the tests read a stand-in with made-up values instead (task 2363).
os.environ["SITE_SETTINGS_FILE"] = str(ROOT / "tools" / "tests" / "settings_fixture.json")
sys.path.insert(0, str(ROOT / "tools"))
import build, site_settings  # noqa: E402

SIGN_IN = "Please sign in, then ask again."
NOT_REACHED = "Sisu could not reach the data just now. Please try again."
DONE = {"reply": "Dana sees **16** people.", "evidence": [
    {"label": "Participants", "split by": ["Site", "Age group"], "lines": 4, "made of": "From the rows you may see"},
    {"label": "Patch success rate", "split by": [], "lines": 1, "made of": "A total"}]}
MADE_OF = ["Participants, by Site and Age group: From the rows you may see", "Patch success rate: A total"]

# Reads one command a line, {"js", "args"}, and answers with one line. `s` is the state of the stand-ins.
BRIDGE = r"""
const {chromium} = require('playwright'), crypto = require('crypto');
const HERE = 'https://site.example.invalid/ask.html';
let browser, page, s;

// Okta, as its documents say: a code is good once, for the one who holds the verifier; a refresh token is replaced at each use
async function okta(route, request, url) {
  const path = url.pathname.split('/v1/')[1], sent = new URLSearchParams(request.postData() || ''), heads = request.headers();
  const said = (status, body) => route.fulfill({status, headers: s.cors, contentType: 'application/json', body: JSON.stringify(body)});
  s.calls.push({to: path, sent: Object.fromEntries(['authorize', 'logout'].includes(path) ? url.searchParams : sent), authorization: heads.authorization || null});
  if (path === 'logout') {
    s.session = false; s.isBack = false;
    return route.fulfill({contentType: 'text/html', body: `<script>location.replace(${JSON.stringify(url.searchParams.get('post_logout_redirect_uri'))})</script>`});
  }
  if (path === 'authorize') {
    const q = url.searchParams, code = 'code-' + crypto.randomUUID();
    s.codes[code] = {challenge: q.get('code_challenge'), to: q.get('redirect_uri'), client: q.get('client_id')};
    const back = new URLSearchParams(s.denied || q.get('prompt') === 'none' && !s.session ? {error: s.denied ? 'access_denied' : 'login_required', state: q.get('state')} : {code, state: s.strange ? 'strange' : q.get('state')});
    s.session = !back.has('error');
    return route.fulfill({contentType: 'text/html', body: `<script>location.replace(${JSON.stringify(q.get('redirect_uri') + '?' + back)})</script>`});
  }
  if (path === 'token') {
    if (sent.get('grant_type') === 'authorization_code') {
      const was = s.codes[sent.get('code')], made = crypto.createHash('sha256').update(sent.get('code_verifier') || '').digest('base64url');
      delete s.codes[sent.get('code')];
      if (!was || was.challenge !== made || was.to !== sent.get('redirect_uri') || was.client !== sent.get('client_id')) return said(400, {error: 'invalid_grant'});
    } else if (s.refuses || sent.get('refresh_token') !== s.refresh) return said(400, {error: 'invalid_grant'});
    s.n += 1; s.refresh = `refresh-${s.who}-${s.n}`; s.access = `access-${s.who}-${s.n}`;
    if (s.slow) await new Promise(go => { s.go = go; });
    return said(200, {token_type: 'Bearer', expires_in: s.n === 1 ? s.seconds : 300, access_token: s.access, refresh_token: s.refresh, id_token: 'id-token-' + s.who, scope: 'openid profile offline_access'});
  }
  if (path === 'userinfo') return heads.authorization === 'Bearer ' + s.access ? said(200, {sub: 'id-' + s.who, name: s.who}) : said(401, {});
  if (path === 'revoke') { if (sent.get('token') === s.refresh) s.refresh = null; return said(200, {}); }
  return route.abort();
}

// Sisu, in the core's own form (agentic infra/cui/src/cui/way_in.py): a list is an answer in pieces, anything else a whole one
function sisu(route, request) {
  if (request.method() === 'GET') return route.fulfill({headers: s.cors, contentType: 'application/json', body: '{"status": "ok"}'});
  s.calls.push({to: 'sisu', sent: JSON.parse(request.postData()), authorization: request.headers().authorization || null, accept: request.headers().accept});
  const [status, answer] = s.answers.shift();
  if (!Array.isArray(answer)) return route.fulfill({status, headers: s.cors, contentType: 'application/json', body: JSON.stringify(answer)});
  s.pieces = [...answer];
  return route.fulfill({headers: {...s.cors, 'x-pieces': 'yes'}, contentType: 'text/event-stream', body: ''});
}

async function open(options) {
  if (page) await page.context().close();
  s = {who: 'Dana', seconds: 300, n: 0, codes: {}, calls: [], answers: [], pieces: [], log: [], cors: {'access-control-allow-origin': new URL(HERE).origin,
       'access-control-allow-headers': 'authorization, content-type', 'access-control-expose-headers': 'x-pieces'}, ...options};
  const context = await browser.newContext({viewport: {width: options.width || 1100, height: 844}, reducedMotion: 'reduce'});
  context.setDefaultTimeout(2500);
  // Playwright sends an answer in one part, so the pieces of an answer reach the page one by one through here
  await context.exposeFunction('nextPiece', async () => {
    const piece = s.pieces.shift();
    if (piece === undefined) { s.isRead = true; return null; }
    if (piece !== 'HOLD') return piece;
    await new Promise(go => { s.go = go; });
    return '';
  });
  await context.addInitScript(() => {
    const real = window.fetch, next = window.nextPiece;
    window.fetch = async (...a) => {
      const answer = await real(...a);
      if (!answer.headers.get('x-pieces')) return answer;
      return new Response(new ReadableStream({async pull(to) {
        const piece = await next();
        if (piece === null) to.close(); else if (piece === 'CUT') to.error(new TypeError('network error')); else to.enqueue(new TextEncoder().encode(piece));
      }}), {status: answer.status, headers: answer.headers});
    };
  });
  await context.route('**/*', (route, request) => {
    const url = new URL(request.url());
    if (url.href.startsWith(HERE) && s.isBack === false) s.isBack = true;
    if (url.href.startsWith(HERE)) return route.fulfill({contentType: 'text/html', body: s.html});
    if (url.host === 'okta.example.invalid') return okta(route, request, url);
    if (url.host === 'demo-new-sisu.example.invalid') return sisu(route, request);
    return route.abort();
  });
  page = await context.newPage();
  page.on('console', m => s.log.push(m.text())); page.on('pageerror', e => s.log.push('error: ' + e.message));
  page.on('dialog', d => { s.log.push('dialog'); d.dismiss(); });
  await page.goto(HERE + (options.address || ''));
}

(async () => {
  browser = await chromium.launch();
  for await (const line of require('readline').createInterface({input: process.stdin})) {
    let out;
    try {
      const {js, args} = JSON.parse(line);
      out = {ok: await (new (async () => {}).constructor('args', 'open', 'page', 's', js))(args, open, page, s)};
    } catch (e) { out = {error: e.message}; }
    console.log(JSON.stringify(out));
  }
  await browser.close();
})();
"""


def piece(kind, **body):
    return f"event: {kind}\ndata: {json.dumps(body)}\n\n"


class Page:
    """The page in the browser, and the stand-ins behind it."""
    def __init__(self, html):
        env = {**os.environ, "NODE_PATH": os.environ.get("NODE_PATH", "/opt/node-tools/node_modules")}
        self.html, self.address_of = html, re.search(r"HERE = '([^']+)'", BRIDGE)[1]
        self.node = subprocess.Popen(["node", "-e", BRIDGE], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def run(self, js, **args):
        self.node.stdin.write(json.dumps({"js": js, "args": args}) + "\n")
        self.node.stdin.flush()
        line = self.node.stdout.readline()
        if not line:
            raise RuntimeError("the browser did not start: Node's Playwright is needed, and NODE_PATH names its folder")
        out = json.loads(line)
        if "error" in out:
            raise AssertionError(out["error"])
        return out.get("ok")

    def close(self):
        self.node.stdin.close()
        self.node.wait(20)
        self.node.stdout.close()

    def open(self, **options):
        self.run("await open(args)", html=self.html, **options)

    def set(self, **state):
        self.run("Object.assign(s, args)", **state)

    def click(self, what):
        self.run("await page.click(args.what)", what=what)

    def sign_out(self):
        """By way of Okta, which ends its own session and sends the page back."""
        self.click("#sign-out")
        self.back_from_okta()

    def back_from_okta(self):
        self.until("s.isBack")
        self.run("await page.waitForURL(url => url.host === 'site.example.invalid'); await page.waitForLoadState(); s.isBack = undefined")

    def again(self, more=""):
        """The page is opened once more, as a link of the site or the browser's reload does."""
        self.run("await page.goto('about:blank'); await page.goto(args.to)", to=self.address_of + more)

    def kept(self):
        return json.loads(self.run("return page.evaluate(() => JSON.stringify([Object.entries(sessionStorage), Object.entries(localStorage)]))"))

    def press(self, *keys):
        self.run("for (const key of args.keys) await page.keyboard.press(key)", keys=keys)

    def see(self, what):
        self.run("await page.waitForSelector(args.what)", what=what)

    def until(self, state):
        """Goes on as soon as the stand-ins are in this state, and fails when they never are."""
        self.run(f"for (let n = 0; !({state}); n++) {{ if (n === 250) throw new Error('never: ' + args.state); await page.waitForTimeout(10); }}", state=state)

    def sign_in(self, who):
        self.set(who=who, n=0)
        self.click("#sign-in")
        self.see("#sign-out")

    def send(self, question):
        self.run("await page.fill('#q', args.question); await page.press('#q', 'Enter')", question=question)

    def ask(self, question, *answers):
        self.set(answers=answers or [[200, DONE]])
        self.send(question)
        self.settled()

    def settled(self):
        self.see("#log[aria-busy=false]")

    def go_on(self):
        self.run("s.go()")

    def messages(self):
        return self.run("return page.$$eval('#log .msg:not(#hello)', all => all.map(m => (m.querySelector('.said') || m).innerText.trim()))")

    def made_of(self):
        return self.run("return page.$$eval('#log .made-of', all => all.map(m => m.innerText.trim()))")

    def input_value(self, what):
        return self.run("return page.inputValue(args.what)", what=what)

    def is_visible(self, what):
        return self.run("return page.isVisible(args.what)", what=what)

    def calls(self, to):
        return [c for c in self.run("return s.calls") if c["to"] == to]

    def body(self):
        return self.run("return page.innerText('body')")

    def address(self):
        return self.run("return page.url()")


class AskSignedInTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with unittest.mock.patch.dict(build.ENVIRONMENTS, {"demo": site_settings.load("demo")}):
            html = build.page("demo", *next(p for p in build.PAGES if p[0] == "ask.html"))
        cls.page = Page(html)

    @classmethod
    def tearDownClass(cls):
        cls.page.close()

    def signed_in(self, who, **options):
        self.page.open(**options)
        self.page.sign_in(who)
        return self.page

    def signed_out(self, page):
        self.assertEqual((page.is_visible("#sign-in"), page.is_visible("#sign-out")), (True, False))

    # Logic area 2: who is signed in

    def test_W_01_no_sign_in_no_question(self):
        page = self.page
        page.open(address="?q=How%20many%3F")     # a question that a link brings
        self.signed_out(page)
        self.assertEqual(page.input_value("#q"), "How many?")
        page.run("await page.focus('#q'); await page.keyboard.press('Enter')")
        page.run("await page.evaluate(() => { document.querySelector('#send').click(); document.querySelector('.sugg button.s').click(); })")
        self.assertEqual((page.calls("sisu"), page.messages()), ([], []))

    def test_W_02_back_from_okta(self):
        page = self.signed_in("Dana")
        self.assertIn("Dana", page.run("return page.innerText('#who')"))
        self.assertEqual(page.address(), "https://site.example.invalid/ask.html")
        asked = page.calls("authorize")[0]["sent"]
        self.assertEqual({k: asked[k] for k in ("client_id", "response_type", "redirect_uri", "scope", "code_challenge_method", "prompt")},
                         {"client_id": "demo-client", "response_type": "code", "redirect_uri": "https://site.example.invalid/ask.html",
                          "scope": "openid profile offline_access", "code_challenge_method": "S256", "prompt": "login"})
        got = page.calls("token")
        self.assertEqual((len(got), got[0]["authorization"], len(got[0]["sent"]["code_verifier"]) >= 43), (1, None, True))
        self.assertEqual(page.kept(), [[], [["signed in", "yes"]]])

    def test_W_03_a_strange_answer_from_okta(self):
        page = self.page
        for options in ({"address": "?code=stolen&state=x"}, {"strange": True}, {"denied": True}):
            with self.subTest(options):
                page.open(**options)
                if "address" not in options:
                    page.run("await page.click('#sign-in'); await page.waitForURL(/ask.html$/)")
                    page.see("#log .err")
                self.signed_out(page)
                self.assertEqual((page.calls("token"), page.address()), ([], "https://site.example.invalid/ask.html"))
                self.assertEqual(page.run("return page.evaluate(() => sessionStorage.length)"), 0)

    def test_W_04_a_question_with_its_sign_in(self):
        page = self.signed_in("Dana")
        page.ask("How many took part?")
        page.ask("And by site?")
        first, second = page.calls("sisu")
        self.assertEqual((first["authorization"], first["accept"]), ("Bearer access-Dana-1", "text/event-stream"))
        self.assertEqual(first["sent"], {"messages": [{"role": "user", "content": "How many took part?"}]})
        self.assertEqual(second["sent"], {"messages": [{"role": "user", "content": "How many took part?"}, {"role": "assistant", "content": DONE["reply"]},
                                                       {"role": "user", "content": "And by site?"}]})
        self.assertEqual(len(page.calls("token")), 1)

    def test_W_05_renewed_before_the_question(self):
        page = self.signed_in("Dana", seconds=59)
        page.ask("How many took part?")
        self.assertEqual(page.calls("token")[1]["sent"], {"grant_type": "refresh_token", "refresh_token": "refresh-Dana-1", "client_id": "demo-client"})
        self.assertEqual([c["authorization"] for c in page.calls("sisu")], ["Bearer access-Dana-2"])
        page.ask("And by site?")
        self.assertEqual(len(page.calls("token")), 2)

    def test_W_06_not_renewed(self):
        page = self.signed_in("Dana", seconds=59, refuses=True)
        page.ask("How many took part?")
        self.signed_out(page)
        self.assertEqual((page.input_value("#q"), page.messages(), page.calls("sisu")), ("How many took part?", [SIGN_IN], []))

    def test_W_07_signed_out(self):
        page = self.signed_in("Dana")
        page.ask("How many took part?")
        page.run("await page.fill('#q', 'And by')")
        page.sign_out()
        self.assertEqual((page.messages(), page.input_value("#q"), page.is_visible("#sign-in")), ([], "", True))
        self.assertNotIn("Dana", page.body())
        page.until("s.calls.some(c => c.to === 'revoke')")
        self.assertEqual([c["sent"] for c in page.calls("revoke")], [{"token": "refresh-Dana-1", "token_type_hint": "refresh_token", "client_id": "demo-client"}])

    def test_W_10_opened_after_a_sign_in(self):
        page = self.signed_in("Dana")
        page.again("?q=How%20many%3F")
        page.see("#sign-out")
        self.assertIn("Dana", page.run("return page.innerText('#who')"))
        self.assertEqual((page.input_value("#q"), page.calls("authorize")[1]["sent"]["prompt"]), ("How many?", "none"))
        page.ask("How many?")
        self.assertEqual(page.calls("sisu")[0]["authorization"], "Bearer access-Dana-2")

    def test_W_08_another_person(self):
        page = self.signed_in("Dana")
        page.ask("How many took part?", [401, {"error": "sign in again"}])
        page.sign_in("Kim")                       # the page never was signed out by hand
        self.assertIn("Kim", page.run("return page.innerText('#who')"))
        self.assertEqual((page.messages(), page.input_value("#q")), ([], ""))
        page.ask("And now?")
        self.assertEqual(page.calls("sisu")[-1]["sent"], {"messages": [{"role": "user", "content": "And now?"}]})
        self.assertEqual(page.calls("sisu")[-1]["authorization"], "Bearer access-Kim-1")
        page.run("await page.goBack().catch(() => {})")
        self.assertNotIn("Dana", page.body())

    def test_W_09_signed_out_during_an_answer(self):
        page = self.signed_in("Dana")
        page.set(answers=[[200, [piece("text", text="Dana sees "), "HOLD", piece("text", text="16"), piece("done", **DONE)]]])
        page.send("How many took part?")
        page.see("#log .bot:not(#hello)")
        page.sign_out()
        page.go_on()
        page.run("await page.waitForTimeout(50)")
        self.assertEqual((page.messages(), page.made_of(), page.input_value("#q")), ([], [], ""))
        self.signed_out(page)

    def test_W_09_signed_out_during_a_renewal(self):
        # The sign-in that Okta gives after the person left is taken back, and never used
        page = self.signed_in("Dana", seconds=59)
        page.set(slow=True)
        page.send("How many took part?")
        page.until("s.go")
        page.click("#sign-out")
        self.assertEqual(page.calls("logout"), [])                                   # the page waits for the renewal, to take it back
        page.go_on()
        page.back_from_okta()
        self.assertIn("refresh-Dana-2", [c["sent"]["token"] for c in page.calls("revoke")])
        self.assertEqual((page.messages(), page.calls("sisu")), ([], []))
        self.signed_out(page)

    # Logic area 3: what the page says

    def test_B_01_pieces_and_evidence(self):
        page = self.signed_in("Dana")
        both = piece("text", text="Dana sees ") + piece("text", text="**16")
        page.set(answers=[[200, [both[:30], both[30:], "HOLD", piece("text", text="** people."), piece("done", **DONE)]]])
        page.send("How many took part?")
        page.run("await page.waitForFunction(() => /16/.test(document.querySelector('#log').innerText))")
        self.assertEqual((page.messages()[-1], page.made_of()), ("Dana sees **16", []))
        page.go_on()
        page.settled()
        self.assertEqual((page.messages(), page.made_of()), (["How many took part?", "Dana sees 16 people."], MADE_OF))

    def test_B_02_a_whole_answer(self):
        page = self.signed_in("Dana")
        page.ask("How many took part?")
        self.assertEqual((page.messages(), page.made_of()), (["How many took part?", "Dana sees 16 people."], MADE_OF))

    def refused(self, word, status, says):
        """One word of the core, as a whole answer and after a piece of an answer."""
        page = self.page
        for answer in ([status, {"error": word}], [200, [piece("text", text="Dana sees 16"), piece("error", error=word)]]):
            with self.subTest(word, answer=answer):
                self.signed_in("Dana")
                page.ask("How many took part?", answer)
                self.assertEqual((page.messages(), page.input_value("#q")), ([says], "How many took part?"))
        return page

    def test_B_03_the_core_wants_a_sign_in(self):
        for word in ("sign in first", "sign in again"):
            self.signed_out(self.refused(word, 401, SIGN_IN))

    def test_B_04_too_long(self):
        self.refused("too long", 413, "That question is too long. Please shorten it.")

    def test_B_05_the_day_is_full(self):
        self.refused("no more questions today", 429, "Today's limit of questions has been reached. Please try again tomorrow.")

    def test_B_06_not_checked(self):
        page = self.refused("the answer could not be checked", 502,
                            "Sisu could not back that answer with the data. Please ask again, perhaps more specifically.")
        self.assertNotIn("16", page.run("return page.innerText('#log')"))
        page.ask("How many took part?")           # what was refused is not part of the conversation
        self.assertEqual(page.calls("sisu")[-1]["sent"], {"messages": [{"role": "user", "content": "How many took part?"}]})

    def test_B_07_the_data_is_not_reached(self):
        for word, status in (("no list", 502), ("failed", 502), ("unreadable", 400), ("a word nobody knows", 500)):
            self.refused(word, status, NOT_REACHED)

    def test_B_08_a_broken_answer(self):
        for end in (["CUT"], [], ["event: done\ndata: {\"rep"]):
            with self.subTest(end):
                page = self.signed_in("Dana")
                page.ask("How many took part?", [200, [piece("text", text="Dana sees 16"), *end]])
                self.assertEqual((page.messages(), page.made_of()), (["The answer was cut short. Please ask again."], []))

    def test_B_09_text_stays_text(self):
        page = self.signed_in("<img src=x onerror=alert(1)>")
        bad = "<img src=x onerror=alert(1)><script>alert(2)</script>"
        table = f"{bad}\n\n| {bad} | b |\n|---|---|\n| `{bad}` | **{bad}** |\n\n- {bad}"
        made = [{"label": bad, "split by": [bad], "lines": 1, "made of": bad}]
        page.ask(bad, [200, [piece("text", text=table), piece("done", reply=table, evidence=made)]])
        self.assertEqual(page.run("return page.$$eval('#log img, #log script, #who img', all => all.length)"), 0)
        self.assertEqual((page.messages()[0], page.made_of()), (bad, [f"{bad}, by {bad}: {bad}"]))
        self.assertEqual(page.run("return page.$$eval('#log td', all => all.map(c => c.innerText))"), [bad, bad])
        self.assertEqual([line for line in page.run("return s.log") if line == "dialog" or line.startswith("error")], [])

    # The logic assertions

    def test_A_06_nothing_is_left_behind(self):
        page = self.signed_in("Dana")
        page.ask("How many took part?", [200, [piece("text", text="Dana sees 16"), piece("done", **DONE)]])
        left = page.run("""return JSON.stringify([s.log, page.url(), await page.context().cookies(), await page.evaluate(async () =>
            [Object.entries(sessionStorage), Object.entries(localStorage), await indexedDB.databases(), await caches.keys(), history.state, window.name, document.cookie])])""")
        for private in ("access-", "refresh-", "code-", "Dana", "16", "took part"):
            self.assertNotIn(private, left)

    def test_A_07_a_phone_and_the_keyboard_alone(self):
        page = self.page
        page.open(width=390)
        tab_to = """for (let n = 0; n < 60; n++) {
            if (await page.evaluate(what => document.activeElement.matches(what), args.what))
                return page.evaluate(() => { const r = document.activeElement.getBoundingClientRect(), o = getComputedStyle(document.activeElement);
                    return r.left >= 0 && r.right <= innerWidth && r.height >= 44 && o.outlineStyle !== 'none'; });
            await page.keyboard.press('Tab');
        } return 'not reached'"""
        fits = "return page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)"
        self.assertIs(page.run(tab_to, what="#sign-in"), True)
        self.assertTrue(page.run(fits))
        page.press("Enter")
        page.see("#sign-out")
        self.assertIs(page.run(tab_to, what="#q"), True)
        page.set(answers=[[200, {"reply": "| " + " | ".join(["A long heading"] * 9) + " |\n|" + "---|" * 9 + "\n|" + " 16 |" * 9, "evidence": DONE["evidence"]}]] * 2)
        page.run("await page.keyboard.type('How many took part?'); await page.keyboard.press('Enter')")
        page.settled()
        self.assertEqual((len(page.messages()), page.made_of()), (2, MADE_OF))
        self.assertTrue(page.run(fits))
        self.assertIs(page.run(tab_to, what="#send"), True)
        self.assertIs(page.run(tab_to, what="#sugg-toggle"), True)
        page.press("Enter")
        self.assertIs(page.run(tab_to, what=".sugg button.s"), True)
        page.press("Enter")
        page.settled()
        self.assertEqual(len(page.calls("sisu")), 2)
        self.assertIs(page.run(tab_to, what="#sign-out"), True)
        page.press("Enter")
        page.back_from_okta()
        self.signed_out(page)


if __name__ == "__main__":
    unittest.main()
