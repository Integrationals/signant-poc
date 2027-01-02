#!/usr/bin/env python3
"""Build the Signant POC site's pages for one environment (WE-2307 design D-1 to D-4).

Copied in form from the DataBP site's tools/build.py (Integrationals/databp-demo at 1b8c951): the look comes from
tools/brand.css, tools/header.html and tools/footer.html, and the environment decides which Sisu Ask Sisu calls,
from the environment's settings (tools/site_settings.py, AWS Parameter Store). This is the frame: one page per menu item, each to be filled in.

    python3 tools/build.py --env dev --out DIR    build dev's pages into DIR, outside the repository
"""
import hashlib, html, json, os, pathlib, re, shutil, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import site_settings  # noqa: E402

ENVIRONMENTS = {}   # the named environment's settings, read once from outside the code (task 2363)
USAGE = "build.py: name the environment: --env dev, qa or prod, and the folder: --out DIR"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@700'
         '&family=Source+Sans+3:wght@400;600&family=Roboto:wght@700&display=swap">')

# The pages, in the header's order (design D-2): file, title with its highlighted word, lead, what comes there.
PAGES = [
    ("index.html", "The path from trial data to <mark>answers</mark>",
     "EvidenceCore, this proof of concept, turns two public clinical trials into answers: on a dashboard, and from Sisu, its research agent.",
     "The dashboard, the Hex app, is embedded here."),
    ("business.html", "The clinical trial <mark>world</mark>",
     "What a trial must prove, who takes part, and where Signant Health and the trial's data fit.",
     "The business story: clinical trials and Signant's place in them."),
    ("platform.html", "From source to <mark>answer</mark>",
     "How two published trials become answers: one universal model, one set of defined metrics, two ways to read them.",
     "The platform: landing, the integration layer, the marts and the semantic layer."),
    ("model.html", "The data <mark>model</mark>",
     "The trials' integration layer and marts, drawn in ER/Studio: every table, column and relationship, with its description.",
     "The data model."),
    ("ask.html", "Ask <mark>Sisu</mark>",
     "Sisu, this proof of concept's research agent, answers questions about the two trials in your own words. Every number comes from a query on the trials' defined metrics, the same ones the dashboard reads.",
     "Sisu's conversation."),
    ("release-answers.html", "v2026.12.2 Release <mark>Answers</mark>",
     "Twenty-nine questions this release answers, each a prompt you can put to Sisu with the answer to expect. Each expected answer gives the date it was read and the environment it was read on, QA; this site reads {DATA}.",
     "The Release Answers."),
    ("build-log.html", "How it was <mark>built</mark>",
     "The work, in the order it was done.",
     "The build log."),
    ("documents.html", "The <mark>library</mark>",
     "Every agreed design, test plan, guide, review and certification behind the platform, as kept in Pilot.",
     "The library, by effort, in delivery order."),
    ("next-steps.html", "What comes <mark>next</mark>",
     "Where the platform goes from here.",
     "The next steps."),
]


def environment(argv):
    name = argv[argv.index("--env") + 1] if "--env" in argv and argv.index("--env") + 1 < len(argv) else None
    out = argv[argv.index("--out") + 1] if "--out" in argv and argv.index("--out") + 1 < len(argv) else None
    if not name or not out:
        sys.exit(USAGE)
    ENVIRONMENTS[name] = site_settings.load(name)
    return name, pathlib.Path(out)


# Sisu's four suggested questions, as her persona carries them (clinical-udm agent/personas/sisu.py, WE-2357 design D-4).
SUGGESTIONS = ["Did the peanut patch work?", "Why did subjects leave the trials?",
               "How do the two trials compare?", "Which sites kept their subjects?"]


def sisu_face(size, prefix):
    """Sisu's face (the interview prep, knowledge 122 item 870), its gradient ids renamed per use so two faces share a page."""
    svg = (ROOT / "tools" / "sisu_face.svg").read_text().strip()
    svg = re.sub(r'(id="|url\(#)ss-', lambda m: m.group(1) + prefix + "-", svg)
    return svg.replace('width="84" height="84"', f'width="{size}" height="{size}"', 1)


# The suggested questions of the Sisu that people sign in to, one for each chart (WE-2460 guide k173ki1200, B1).
SIGNED_IN_SUGGESTIONS = ["How many people took part at each site?", "Did the peanut patch work, by dose?", "Did the body respond, by dose?",
                         "Who took part, by age and sex?", "Who is in the unreleased trial?"]

# The text above its chat: it knows more than the two trials, and shows each person what their key opens.
SIGNED_IN_LEAD = ("Sisu, this proof of concept's research agent, answers questions about the trials in your own words. "
                  "Every number comes from a query on the trials' defined metrics, and what you see depends on who you are.")


def with_sign_in(name, signed_in, asks):
    """A page with a sign-in at Okta: its file, what it does at Okta (tools/sign_in.js), and the address that it asks with the sign-in."""
    body = (ROOT / "tools" / name).read_text()
    body = body.replace('data-url="" data-issuer="" data-client=""', f'data-url="{html.escape(signed_in[asks])}" '
                        f'data-issuer="{html.escape(signed_in["issuer"])}" data-client="{html.escape(signed_in["client"])}"', 1)
    return body.replace("{{SIGN_IN}}", (ROOT / "tools" / "sign_in.js").read_text().strip(), 1)


def ask_signed_in(signed_in):
    """Ask Sisu with a sign-in at Okta in place of the access code (WE-2460 design k173ki1198, D-6)."""
    body = with_sign_in("ask_signed_in.html", signed_in, "sisu")
    body = body.replace("{{HEAD_FACE}}", sisu_face(34, "sh"))
    return body.replace("{{SUGGESTIONS}}", "".join(f'<button type="button" class="s" disabled>{html.escape(q)}</button>' for q in SIGNED_IN_SUGGESTIONS))


def ask_body(env):
    """Ask Sisu: DataBP's Ask page in form (databp-demo ask.html at 1b8c951), calling its environment's Sisu (design D-10)."""
    signed_in = ENVIRONMENTS[env].get("signed_in")   # WE-2460 design D-9: only an environment that has them gets the new page
    if signed_in:
        return ask_signed_in(signed_in)
    body = (ROOT / "tools" / "ask.html").read_text()
    body = body.replace('data-url="" data-env=""', f'data-url="{html.escape(ENVIRONMENTS[env]["sisu"])}" data-env="{env}"', 1)
    body = body.replace("{{HEAD_FACE}}", sisu_face(34, "sh"))
    return body.replace("{{SUGGESTIONS}}", "".join(f'<button type="button" class="s">{html.escape(q)}</button>' for q in SUGGESTIONS))


# The generated pages are built from Pilot items read through the Pilot connector into a folder outside the repository;
# no Pilot text is committed (design D-6). The Release Answers' words record: RELEASE_ANSWERS, the release's own
# (v2026.12.1: knowledge 130 item 975; v2026.12.2: knowledge 138, WE-2380).
RELEASE_ANSWERS = (138, 1012)
RELEASE_PROMPTS = 29   # v2026.12.1 had 24; v2026.12.2 adds five about who took part (WE-2380)
SOURCES = pathlib.Path(os.environ.get("PILOT_COPIES", pathlib.Path.home() / ".cache/signant-site/pilot"))


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def release_answers(env):
    """The Release Answers page: the words record's consumer text in the site's look; each prompt opens in Ask Sisu,
    except where people sign in: these questions belong to today's Sisu, and the sign-in would lose them (WE-2460 guide G-5).
    The data this site reads is its environment's setting "data", never named in code (task 2363)."""
    data = html.escape(ENVIRONMENTS[env]["data"])
    text = (SOURCES / f"k{RELEASE_ANSWERS[0]}ki{RELEASE_ANSWERS[1]}.md").read_text()
    text = text[text.index("\n---\n") + 5:text.index("Provenance, outside the consumer text")]
    sections = {m.group(1): m.group(2).strip() for m in re.finditer(r"^#{2,3} (.+?)\n(.*?)(?=^#{2,3} |\Z)", text, re.S | re.M)}
    terms = text[:text.index("## ")].strip()
    prompts = re.findall(r'^(\d+)\. "(.+?)"\n\s+(Expected, [^:]+:) (.+)$', sections["Prompts you can run"], re.M)
    heads = dict(re.findall(r'^(\d+)\. \*\*.+?\*\* (.+)$', sections["Questions this release answers"], re.M))
    assert len(prompts) == RELEASE_PROMPTS, len(prompts)
    def figures(s):
        # Each number in an expected answer stands out, so the eye finds the figures first.
        return re.sub(r"(?<![&#\w])(\d(?:[\d,]*\d)?(?:\.\d+)?%?(?: of \d(?:[\d,]*\d)?)?)", r"<b>\1</b>", html.escape(s, quote=False))

    def ask(q):
        if ENVIRONMENTS[env].get("signed_in"):
            return ""
        return f'<a class="arrow-link ra-ask" href="ask.html?q={html.escape(urllib.parse.quote(q, safe=""))}">Ask Sisu</a>'

    cards = "".join(
        f'<div class="ra-card reveal"><div class="ra-top"><span class="ra-n">{n}</span><p class="ra-q">{html.escape(q)}</p></div>'
        f'<div class="ra-body"><p class="ra-h">{html.escape(heads.get(n, ""))}</p>'
        f'<div class="ra-exp"><span class="ra-tag">{html.escape(lbl.rstrip(":"))}</span><p>{figures(a)}</p></div>'
        f'{ask(q)}</div></div>' for n, q, lbl, a in prompts)
    def bullets(block):
        out, items = [], [l[2:] for l in block.split("\n") if l.startswith("- ")]
        paras = [l for l in block.split("\n\n") if l and not l.startswith("- ")]
        return "".join(f"<p>{inline(p)}</p>" for p in paras) + ("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>" if items else "")
    css = ("<style>.ra-intro{max-width:70ch}.ra-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin:24px 0}"
           ".ra-card{background:#fff;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow);display:flex;flex-direction:column;overflow:hidden;transition:transform .2s,box-shadow .2s}"
           ".ra-card:hover{transform:translateY(-3px);box-shadow:0 16px 36px rgba(154,161,177,.32)}"
           ".ra-top{background:var(--mint-soft);border-bottom:1px solid var(--mint);padding:16px 20px;display:flex;gap:12px;align-items:flex-start;position:relative;overflow:hidden}"
           ".ra-top:after{content:'';position:absolute;width:90px;height:90px;border-radius:50%;right:-30px;top:-40px;background:rgba(35,184,214,.14)}"
           ".ra-q{font-family:Figtree,sans-serif;font-weight:700;color:var(--ink);margin:0;font-size:18px;line-height:1.35;position:relative;z-index:1}"
           ".ra-n{flex:none;width:30px;height:30px;line-height:30px;text-align:center;border-radius:50%;background:#000;color:var(--mint);font-family:Figtree,sans-serif;font-weight:700;font-size:14px}"
           ".ra-body{padding:16px 20px 18px;display:flex;flex-direction:column;flex:1}"
           ".ra-h{margin:0 0 12px;font-family:Figtree,sans-serif;font-size:19px;font-weight:700;line-height:1.35;color:var(--ink);border-left:4px solid var(--mint);padding-left:12px}"
           ".ra-exp{background:var(--gray);border-radius:8px;padding:12px 14px;margin:0 0 14px;flex:1}"
           ".ra-tag{display:block;font-family:Roboto,sans-serif;font-weight:700;font-size:11.5px;letter-spacing:.5px;text-transform:uppercase;color:#0b7d93;margin:0 0 6px}"
           ".ra-exp p{margin:0;font-size:15px;line-height:1.55;color:var(--text)}.ra-exp b{font-family:Figtree,sans-serif;font-weight:700;color:var(--ink);background:rgba(182,249,246,.7);padding:0 3px;border-radius:3px}"
           ".ra-ask{align-self:flex-start}"
           ".ra-terms{background:var(--gray);border-left:4px solid var(--mint);border-radius:0 10px 10px 0;padding:18px 24px;margin:20px 0 0;max-width:900px}"
           ".ra-terms p{margin:0 0 10px;font-size:16px;line-height:1.65}.ra-terms p:last-child{margin:0}"
           ".ra-sect{display:grid;gap:18px;margin:40px 0 0}.ra-sect h2{margin:0 0 10px;font-size:24px}.ra-sect ul{margin:0;padding-left:20px}.ra-sect li{margin:0 0 6px;line-height:1.6}.ra-sect p{line-height:1.65}</style>")
    return (css + f'<div class="ra-intro"><p>{inline(sections["For Signant Health"])}</p></div>'
            + '<div class="ra-terms"><span class="ra-tag">The terms used here</span>' + "".join(f"<p>{inline(x)}</p>" for x in terms.split("\n\n") if x.strip()) + '</div>'
            + warm(f"Every expected answer was read from <mark>QA</mark>; the dashboard and Sisu on this site read <mark>{data}</mark>.")
            + f'<h2>Prompts you can run</h2><div class="ra-grid">{cards}</div>'
            f'<div class="ra-sect"><div class="brand-card reveal">{icon("lens")}<h2>What you should know</h2>{bullets(sections["What you should know"])}</div>'
            f'<div class="brand-card reveal">{icon("book")}<h2>Technical section</h2>{bullets(sections["Technical section"])}</div>'
            f'<div class="brand-card reveal">{icon("shield")}<h2>Verification</h2>{bullets(sections["Verification"])}</div></div>')


def trial_map():
    """The Clinical Trial Map (the interview prep's knowledge, item 871) in Signant's look: its own colours and fonts swapped
    for the branding kit's, forced light, its title band left to the page that frames it."""
    t = (SOURCES / "k122ki871.md").read_text()
    t = t[t.index("<!DOCTYPE"):]
    t = re.sub(r":root\{color-scheme:light dark;[^}]*\}",
               ":root{color-scheme:light;--bg:#ffffff;--ink:#1A1A1A;--mute:#5f6368;--g:#0b7d93;--mist:#e9fdfc;--line:#d7e6e6;--card:#ffffff}", t, count=1)
    t = t.replace('family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600', 'family=Figtree:wght@700&family=Source+Sans+3:wght@400;600')
    t = t.replace('"Space Grotesk"', 'Figtree').replace("Inter,", '"Source Sans 3",')
    t = re.sub(r'<header class="band">.*?</header>', '', t, count=1, flags=re.S)
    t = t.replace("Green-edged", "Teal-edged")
    # the centre box stays dark when it is also the selected box, so its white title stays readable
    t = t.replace("</style>", "g.center rect,g.center.sel rect{fill:var(--ink)!important;stroke:var(--ink)}g.center text{fill:#fff!important}</style>", 1)
    if "--g:#0b7d93" not in t:
        sys.exit("build.py: the map's colours were not found")
    return t


# Hex apps: the site deals with each app's URL, never the app (Ray, 2026-12-07 20:17 to 20:19 ET). Each environment's
# settings map an app's name to its URL (hex/<name> in its settings); a page embeds an app by name, framed as the
# reference's (k111ki802, design D-9), 960 wide in a full-width wrapper. A URL ending in latest reaches republished versions.
# Each app reports its height whenever it changes; its origin arrives as null (Hex sandboxes it), so the message is checked
# by its type and a sane range (the Hex session, task 2307 comment 2287), and sized on the frame it came from, or on the
# page's only Hex frame when the message's window cannot be matched to one.
HEIGHT_LISTENER = ('<script>window.addEventListener("message",function(e){var d=e.data;if(!d||d.type!=="signant-hex-height")return;'
                   'var h=Number(d.height);if(!isFinite(h)||h<200||h>8000)return;var fs=document.querySelectorAll(".hex-embed iframe"),f=null;'
                   'fs.forEach(function(x){if(x.contentWindow===e.source)f=x;});if(!f&&fs.length===1)f=fs[0];'
                   'if(f)f.style.height=Math.ceil(h+24)+"px";});</script>')


def hex_embed(env, name, title):
    """The frame of the Hex app this environment's settings name; a page naming an app its environment lacks stops the build."""
    apps = ENVIRONMENTS[env].get("hex", {})
    if name not in apps:
        sys.exit(f"build.py: environment {env} sets no Hex app named {name} (its settings, hex/{name})")
    return (f'<div class="hex-embed"><iframe title="{html.escape(title)}" src="{html.escape(apps[name])}" data-hex="{html.escape(name)}" '
            f'loading="lazy"></iframe></div>')


# Line-art icons in mint and teal, Signant's card move 3 (branding kit, knowledge 122 item 874). Drawn for this site; 44 by 44.
ICON_PATHS = {
    "person": '<circle class="fl" cx="30" cy="14" r="9"/><circle class="st" cx="22" cy="15" r="7"/><path class="st" d="M8 38c1.5-8 7-12 14-12s12.5 4 14 12"/>',
    "people": '<circle class="fl" cx="32" cy="13" r="8"/><circle class="st" cx="16" cy="15" r="6"/><circle class="st" cx="30" cy="17" r="5"/><path class="st" d="M4 37c1.2-7 5.6-10.5 12-10.5S26.8 30 28 37M26 28.5c1.2-.6 2.6-.9 4-.9 5.2 0 8.8 3 10 9.4"/>',
    "clock": '<circle class="fl" cx="30" cy="13" r="8"/><circle class="st" cx="20" cy="23" r="14"/><path class="st" d="M20 14v9l6 4"/>',
    "chart": '<rect class="fl" x="26" y="8" width="12" height="12" rx="6"/><path class="st" d="M6 38h32M11 34V22M19 34V14M27 34V24M35 34V18"/>',
    "trials": '<circle class="fl" cx="30" cy="30" r="9"/><path class="st" d="M15 6h10M17 6v10L8 34a3 3 0 0 0 2.7 4.3h18.6A3 3 0 0 0 32 34l-9-18V6M12 27h16"/>',
    "graph": '<circle class="fl" cx="30" cy="12" r="7"/><circle class="st" cx="10" cy="12" r="4"/><circle class="st" cx="32" cy="12" r="4"/><circle class="st" cx="21" cy="32" r="5"/><path class="st" d="M14 12h14M12 15.5l6.5 12.5M30 15.5L23.5 28"/>',
    "clipboard": '<circle class="fl" cx="30" cy="14" r="8"/><rect class="st" x="9" y="8" width="24" height="30" rx="3"/><path class="st" d="M16 6h10v5H16zM14 20l3 3 5-6M14 30l3 3 5-6M26 21h3M26 31h3"/>',
    "pulse": '<circle class="fl" cx="29" cy="15" r="9"/><path class="st" d="M22 36S7 27 7 17a7.5 7.5 0 0 1 15-2 7.5 7.5 0 0 1 15 2c0 10-15 19-15 19z"/><path class="st" d="M10 22h6l2.5-4 3.5 8 3-6h9"/>',
    "pencil": '<circle class="fl" cx="30" cy="14" r="8"/><path class="st" d="M10 34l3-9L29 9l6 6-16 16-9 3zM26 12l6 6M13 25l6 6"/>',
    "check": '<circle class="fl" cx="30" cy="13" r="8"/><rect class="st" x="8" y="8" width="26" height="28" rx="3"/><path class="st" d="M13 16h4M13 23h4M13 30h4M21 16h8M21 23h8M21 30h8"/>',
    "book": '<circle class="fl" cx="31" cy="13" r="8"/><path class="st" d="M22 12c-4-3-9-3-14-2v24c5-1 10-1 14 2 4-3 9-3 14-2V10c-5-1-10-1-14 2zM22 12v24"/>',
    "flag": '<circle class="fl" cx="29" cy="14" r="8"/><path class="st" d="M10 38V7M10 8h20l-4 7 4 7H10"/>',
    "lens": '<circle class="fl" cx="30" cy="13" r="8"/><circle class="st" cx="19" cy="19" r="10"/><path class="st" d="M26.5 26.5L37 37M14 19h10M19 14v10"/>',
    "shield": '<circle class="fl" cx="30" cy="13" r="8"/><path class="st" d="M22 6l13 5v9c0 9-6 15-13 18-7-3-13-9-13-18v-9z"/><path class="st" d="M16 21l4.5 4.5L29 17"/>',
    "columns": '<circle class="fl" cx="30" cy="12" r="8"/><rect class="st" x="7" y="9" width="30" height="27" rx="2"/><path class="st" d="M7 16h30M17 9v27M27 9v27"/>',
    "grid": '<circle class="fl" cx="30" cy="13" r="8"/><rect class="st" x="8" y="8" width="11" height="11" rx="2"/><rect class="st" x="25" y="8" width="11" height="11" rx="2"/><rect class="st" x="8" y="25" width="11" height="11" rx="2"/><rect class="st" x="25" y="25" width="11" height="11" rx="2"/>',
}
KIND_ICON = {"Design document": "pencil", "Mart design": "grid", "Test plan": "check", "Implementation guide": "book",
             "Post-implementation guide": "flag", "Code review": "lens", "QA certification": "shield", "Source profile": "columns"}


def icon(name):
    return f'<svg class="icon" viewBox="0 0 44 44" aria-hidden="true">{ICON_PATHS[name]}</svg>'


def warm(statement, small=""):
    """Signant's warm dark block (#403B34), one per page, for the page's key statement."""
    return f'<div class="warm reveal"><p>{statement}</p>' + (f'<p class="small">{small}</p>' if small else "") + "</div>"


REVEAL = ('<script>(function(){var e=document.querySelectorAll(".reveal");if(!("IntersectionObserver"in window)){e.forEach(function(x){x.classList.add("in-view")});return}'
          'var o=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add("in-view");o.unobserve(x.target)}})},{threshold:.12});'
          'e.forEach(function(x){o.observe(x)})})();</script>')


HEX_VIEWS = ('The dashboard has three views, Did it work?, Who responds? and Running the trials, a switch between the two trials, '
             'and every bar opens on the people behind it.')
CUBE_VIEWS = ('The dashboard has five views, Did it work?, Who was in it?, Who responds?, Running the trials and Explore, and a switch between the trials. '
              'You sign in first, and every number counts only what your key opens.')


def dashboard(env):
    """The app in Cube, opened as the person who signs in, where the environment's settings name the function that opens it (WE-2500 design
    k181ki1238, D-18). Every other environment has the Hex app."""
    signed_in = ENVIRONMENTS[env].get("signed_in", {})
    if "dashboard" in signed_in:
        return with_sign_in("dashboard_signed_in.html", signed_in, "dashboard")
    return hex_embed(env, "dashboard", "Signant trial dashboard, a Hex app") + HEIGHT_LISTENER


def home(env):
    views = CUBE_VIEWS if "dashboard" in ENVIRONMENTS[env].get("signed_in", {}) else HEX_VIEWS
    return ('<style>.home-intro{max-width:70ch;margin:0 0 20px}.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:0 0 30px}.facts h3{margin:0 0 6px}.facts p{margin:0;font-size:16px;line-height:1.55}.hex-embed{width:100%}'
            '.hex-embed iframe{display:block;width:100%;max-width:960px;height:900px;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow);background:#fff}'
            '.next{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin:28px 0 0}.next h3{margin:0 0 6px}.next p{margin:0 0 12px;font-size:16px}</style>'
            '<div class="facts">'
            '<div class="brand-card reveal">' + icon("trials") + '<h3>Two public trials</h3><p>From ImmPort, the public immunology data repository: a skin patch for peanut allergy, and a drug for Sjögren\'s syndrome.</p></div>'
            '<div class="brand-card reveal">' + icon("grid") + '<h3>One universal model</h3><p>Both trials integrated once, so a subject, a visit or a test means the same thing in every trial.</p></div>'
            '<div class="brand-card reveal">' + icon("chart") + '<h3>Every figure defined once</h3><p>As a metric. The dashboard below and Sisu read only those metrics, so they always agree.</p></div></div>'
            '<p class="home-intro">' + views + '</p>'
            '<h2 id="dashboard" style="margin-top:8px;scroll-margin-top:90px">The dashboard</h2>'
            + dashboard(env))


def digest_diagram(views):
    """A Digest Diagram (Standard: Digest Diagrams, knowledge 1 item 808): level 0 first, each boxed step opening its view,
    Up one and Start, each view at #its-id. DataBP's tools/digest_diagram.js at 1b8c951, unchanged; the look is Signant's."""
    root = next(k for k, v in views.items() if v["parent"] is None)
    data = json.dumps(views, ensure_ascii=False).replace("</", "<\\/")
    return ('<section class="dd" id="dd-' + root + '" data-root="' + root + '">'
            '<style>' + (ROOT / "tools" / "digest_diagram.css").read_text().strip() + '</style>'
            '<p class="dd-crumbs"></p><h3 class="dd-title"></h3><p class="dd-lead"></p>'
            '<div class="dd-bar"><button type="button" class="dd-up">Up one</button><button type="button" class="dd-home">Start</button></div>'
            '<div class="dd-diagram"></div><table class="dd-facts"><thead><tr></tr></thead><tbody></tbody></table><p class="dd-note"></p>'
            '<script type="application/json" class="dd-data">' + data + '</script>'
            '<script>' + (ROOT / "tools" / "digest_diagram.js").read_text().strip() + '</script></section>')


def platform():
    """The Platform: a Digest Diagram whose views are kept in Pilot (knowledge 131, item 977), then the testing line."""
    text = (SOURCES / "k131ki977.md").read_text()
    views = json.loads(text[text.index("```json") + 7:text.rindex("```")])
    return ('<style>.pf-intro{max-width:70ch;margin:0 0 12px}.pf-test{margin:32px 0 0;max-width:70ch}</style>'
            '<p class="pf-intro">From the trials as ImmPort publishes them to the answers you read, in five steps. Each step has one job, and each is built '
            'and tested on every release; the Clinical UDM is our universal data model for clinical trials. Click a step marked open to go a level down; '
            'Up one and Start bring you back.</p>'
            + digest_diagram(views) +
            '<p class="pf-test">Every build is tested in seven layers: the database\'s own keys and rules; tests of each step of the code; checks that the data obeys the '
            'trials\' own logic; watches for unexpected change; each figure reconciled against its source; and last, the metrics as the '
            'dashboard and Sisu read them.</p>'
            + warm("Every figure is defined <mark>once</mark>, as a metric, and read the same way by the dashboard and by Sisu.",
                   "The designs, test plans and guides behind each step are in the Library.")
            + '<a class="arrow-link" href="documents.html">See the library</a>')


DOCS = [  # (knowledge, effort, item, kind, gist), by effort in delivery order (site design D-7)
 (121, "The Clinical UDM integration layer", 865, "Design document", "The integration layer's decisions, each with its reason and evidence"),
 (121, "The Clinical UDM integration layer", 866, "Test plan", "Every logic path and the test that proves it, written before the code"),
 (121, "The Clinical UDM integration layer", 867, "Implementation guide", "Building the integration layer, step by step"),
 (121, "The Clinical UDM integration layer", 868, "Post-implementation guide", "What was built and how it was checked live"),
 (121, "The Clinical UDM integration layer", 937, "Code review", "The review's findings and their fixes"),
 (121, "The Clinical UDM integration layer", 941, "QA certification", "The QA tests, run on the QA copy, and the verdict"),
 (129, "The treatment outcomes", 943, "Source profile", "What the outcome columns hold, column by column"),
 (129, "The treatment outcomes", 946, "Design document", "Tests, findings and units into the universal model"),
 (129, "The treatment outcomes", 950, "Test plan", "The outcomes' paths and the test that proves each"),
 (129, "The treatment outcomes", 951, "Implementation guide", "Integrating the outcomes, step by step"),
 (129, "The treatment outcomes", 952, "Post-implementation guide", "What was built and how it was checked live"),
 (129, "The treatment outcomes", 953, "Code review", "The review's findings and their fixes"),
 (129, "The treatment outcomes", 954, "QA certification", "The QA tests and the verdict"),
 (130, "The outcome marts and metrics", 956, "Mart design", "The 24 questions, the metrics that answer them, and the tables behind them"),
 (130, "The outcome marts and metrics", 958, "Test plan", "The marts' paths and the test that proves each"),
 (130, "The outcome marts and metrics", 959, "Implementation guide", "Building the marts and metrics, step by step"),
 (130, "The outcome marts and metrics", 960, "Code review", "The review's findings and their fixes"),
 (130, "The outcome marts and metrics", 961, "QA certification", "The QA tests and the verdict"),
 (138, "The person and demographics", 994, "Source profile", "What ImmPort sends about each person, and the age worked back to a generation"),
 (138, "The person and demographics", 995, "Design document", "Sex, race and ethnicity and age into the universal model, on published categories"),
 (138, "The person and demographics", 996, "Test plan", "The person's paths and the test that proves each"),
 (138, "The person and demographics", 997, "Implementation guide", "Integrating the person, step by step"),
 (138, "The person and demographics", 1006, "Mart design", "The marts redesigned as one cube of each trial subject, and the five questions about who took part"),
 (138, "The person and demographics", 1007, "Test plan", "The cube's paths and the test that proves each"),
 (138, "The person and demographics", 1008, "Implementation guide", "Building the cube, step by step"),
 (138, "The person and demographics", 1009, "Code review", "The review's findings and their fixes"),
 (138, "The person and demographics", 1010, "QA certification, first round", "The round that failed on one answer, and why"),
 (138, "The person and demographics", 1011, "QA certification", "The QA tests and the verdict"),
 (138, "The person and demographics", 1012, "Release Answers", "The 29 questions, each with a prompt for Sisu and its expected answer"),
 (138, "The person and demographics", 1015, "Post-implementation guide", "What was built and how it was checked live"),
 (12, "Real-time data (Lambda, with an operational data store)", 1014, "Reference design", "How the platform delivers real-time data within about a minute: an operational data store beside the warehouse, merged by the Lambda pattern"),
 (133, "Sisu, the research agent", 970, "Design document", "Sisu built from DataBP's agent: its persona, evidence and deployment"),
 (133, "Sisu, the research agent", 971, "Test plan", "Sisu's paths and the test that proves each"),
 (133, "Sisu, the research agent", 972, "Implementation guide", "Building and deploying Sisu, step by step"),
 (131, "This site", 963, "Design document", "The site, the dashboard and Sisu's page"),
 (131, "This site", 968, "Test plan", "The site's checks"),
]

# Every Pilot item the build reads, fetched into SOURCES by tools/fetch_pilot.py before a build (WE-2361, site to QA).
PILOT_ITEMS = [(k, item) for k, _, item, _, _ in DOCS] + [RELEASE_ANSWERS, (122, 871), (131, 977)]

# Private details masked when a Pilot item is built for the public site; Pilot keeps the item whole (design D-6). Order matters.
MASKS = [
    (r"op://[^`\s|)]+", "[vault item]"),
    (r"(?i)\bmgb11914\b", "[Snowflake account]"),
    (r"\btz463\.(semantic-layer\.)?us1\.dbt\.com[^\s`|),;]*", "[dbt host]"),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]{2,}", "[email address]"),
    (r"https://[a-z0-9]+\.lambda-url\.[^\s`|)]+", "[Sisu's address]"),
    (r"arn:aws:[^\s`|]+", "[AWS resource]"),
    (r"C:\\Users\\[^`\s,;)]+", "[local path]"),
    (r"/home/claude/[^`\s,;)|]+", "[local path]"),
    (r"\b(?:\d{1,3}\.){3}\d{1,3}(?:/\d{1,2})?\b", "[IP address]"),
    (r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", "[id]"),
    (r"\b\d{11,}\b", "[id]"),
    (r"app\.hex\.tech/[^\s`\"|)]+", "app.hex.tech/[app address]"),
]


def mask(text):
    for pattern, repl in MASKS:
        text = re.sub(pattern, repl, text)
    return text


def four_space(text):
    """List continuations written with three spaces get four, as Markdown needs (the reference's builder, unchanged)."""
    out, fence = [], None
    for line in text.split("\n"):
        lead = len(line) - len(line.lstrip(" "))
        if fence is None and line.lstrip().startswith("```") and lead == 3:
            fence = 3; out.append(" " + line); continue
        if fence is not None:
            out.append(" " + line if line.strip() else line)
            if line.lstrip().startswith("```") and lead == 3:
                fence = None
            continue
        out.append(re.sub(r"^ {3}(?! )", "    ", line))
    return "\n".join(out)


# Wide tables scroll sideways inside their own box, and no column shrinks below a readable width, so cells never break word by
# word (the DataBP site's narrow columns, Ray, 2026-12-07 00:37 ET).
DOC_CSS = (".doc{max-width:1000px;margin:0 auto;line-height:1.65;font-size:17px;overflow-wrap:break-word}"
           ".doc h2{margin-top:40px}.doc h3{margin-top:28px}"
           ".doc .tw{overflow-x:auto;margin:12px 0 22px;border:1px solid var(--line);border-radius:10px}"
           ".doc table{border-collapse:collapse;width:max-content;min-width:100%;font-size:15px}"
           ".doc th,.doc td{border-bottom:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top;"
           "min-width:12ch;max-width:58ch;overflow-wrap:normal;word-break:normal;hyphens:none}"
           ".doc th{background:var(--gray);font-weight:600;white-space:nowrap}"
           ".doc td:first-child{min-width:8ch}"
           ".doc code{font-size:14px;background:var(--gray);padding:1px 4px;border-radius:4px;overflow-wrap:anywhere}"
           ".doc pre{background:var(--gray);border:1px solid var(--line);border-radius:8px;padding:12px;overflow-x:auto}.doc pre code{background:none;padding:0}"
           ".doc svg{max-width:100%;height:auto}.doc-note{background:var(--mint-soft);border-radius:10px;padding:12px 16px;font-size:15px;margin:0 0 24px}")


# Diagrams in a document open full screen, to be magnified and moved around (Ray, 2026-12-10 05:09 ET): a Magnify button
# above each diagram, or a click on it; then zoom in, zoom out, fit, and Close or Escape. The figure is a copy of the same drawing.
DOC_ZOOM = (
    "<style>.dz-wrap{position:relative;margin:8px 0 22px}.dz-wrap>svg{cursor:zoom-in}"
    ".dz-open{font-family:Figtree,sans-serif;font-weight:700;font-size:14px;border:2px solid #000;background:#fff;border-radius:50px;padding:4px 14px;cursor:pointer;margin:0 0 6px}"
    ".dz{position:fixed;inset:0;z-index:1000;background:#fff;display:flex;flex-direction:column}.dz[hidden]{display:none}"
    ".dz-bar{display:flex;gap:8px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line)}"
    ".dz-bar button{font-family:Figtree,sans-serif;font-weight:700;font-size:16px;border:2px solid #000;background:#fff;border-radius:50px;padding:6px 16px;cursor:pointer}"
    ".dz-bar .dz-close{margin-left:auto;background:#000;color:var(--mint)}.dz-pct{min-width:5ch;text-align:center;font-weight:700}"
    ".dz-view{flex:1;overflow:auto;padding:20px}.dz-view svg{display:block;max-width:none;height:auto}</style>"
    '<div class="dz" hidden role="dialog" aria-modal="true" aria-label="Diagram, magnified"><div class="dz-bar">'
    '<button type="button" data-z="out" aria-label="Zoom out">−</button><span class="dz-pct">100%</span>'
    '<button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="fit">Fit</button>'
    '<button type="button" class="dz-close">Close</button></div><div class="dz-view"></div></div>'
    "<script>(function(){var D=document.querySelector('.dz'),V=D.querySelector('.dz-view'),P=D.querySelector('.dz-pct'),s=1,w=0,svg=null;"
    "function size(){svg.style.width=(w*s)+'px';P.textContent=Math.round(s*100)+'%'}"
    "function fit(){s=Math.max(0.25,(V.clientWidth-40)/w);size()}"
    "function open(src){V.innerHTML='';svg=src.cloneNode(true);svg.removeAttribute('width');svg.removeAttribute('height');"
    "var vb=(src.getAttribute('viewBox')||'').split(/[ ,]+/);w=+vb[2]||src.getBoundingClientRect().width;V.appendChild(svg);D.hidden=false;"
    "document.body.style.overflow='hidden';fit();D.querySelector('.dz-close').focus()}"
    "function close(){D.hidden=true;document.body.style.overflow='';V.innerHTML=''}"
    "document.querySelectorAll('.doc > svg, .doc > p > svg').forEach(function(g){var b=document.createElement('div');b.className='dz-wrap';"
    "var k=document.createElement('button');k.type='button';k.className='dz-open';k.textContent='Magnify';g.parentNode.insertBefore(b,g);b.appendChild(k);b.appendChild(g);"
    "k.addEventListener('click',function(){open(g)});g.addEventListener('click',function(){open(g)})});"
    "D.querySelector('[data-z=in]').addEventListener('click',function(){s=Math.min(6,s*1.25);size()});"
    "D.querySelector('[data-z=out]').addEventListener('click',function(){s=Math.max(0.25,s/1.25);size()});"
    "D.querySelector('[data-z=fit]').addEventListener('click',fit);D.querySelector('.dz-close').addEventListener('click',close);"
    "document.addEventListener('keydown',function(e){if(!D.hidden&&e.key==='Escape')close()})})();</script>")


def render(k, item):
    """A Pilot item's copy as HTML, masked, its own first heading left to the page band."""
    import markdown
    src = (SOURCES / f"k{k}ki{item}.md").read_text()
    origin, body = src.split("\n", 1)
    body = re.sub(r"^\s*# .*\n", "", body, count=1)
    out = markdown.markdown(four_space(mask(body)), extensions=["tables", "pymdownx.superfences"])
    out = re.sub(r"<table>", '<div class="tw"><table>', out).replace("</table>", "</table></div>")
    m = re.match(r"<!-- Pilot knowledge (\d+) item (\d+), version (\d{4}-\d\d-\d\d \d\d:\d\d|current): (.*) -->", origin)
    return m, out


def doc_slug(item):
    return f"doc-{item}.html"


def doc_pages():
    """Each document's own page: its band, a note on where it comes from, and its text, masked."""
    pages = {}
    for k, effort, item, kind, gist in DOCS:
        m, content = render(k, item)
        note = (f"{effort}: {kind.lower()}. Built from Pilot, our knowledge base, knowledge {m.group(1)} item {m.group(2)}, as of "
                f"{m.group(3)} UTC; private details such as addresses, identifiers and accounts are masked here.")
        pages[doc_slug(item)] = (kind + " · " + effort, gist + ".",
                                 f'<style>{DOC_CSS}</style><div class="doc"><p class="doc-note">{html.escape(note)}</p>{content}</div>' + DOC_ZOOM)
    return pages


def documents():
    groups = {}
    for k, effort, item, kind, gist in DOCS:
        groups.setdefault(effort, []).append((item, kind, gist))
    out = ['<p class="lead-in">Every piece of work here ran the same way: a task and a branch; a profile of the source where data is read; '
           'a design whose numbered decisions each carry their reason and evidence; a test plan written before the code; an implementation guide; '
           'then a code review, a QA certification on the QA copy of the data, and a pull request. Claude, an AI agent, wrote these documents and did '
           'the engineering; Ray Serrano made every decision, each quoted with its time in the documents themselves. They are the working files as kept '
           'in Pilot, our knowledge base: every code in them is an address there.</p>']
    for effort, docs in groups.items():
        out.append(f'<h2>{html.escape(effort)}</h2><div class="docgrid">')
        for item, kind, gist in docs:
            out.append(f'<a class="brand-card doccard reveal" href="{doc_slug(item)}">{icon(KIND_ICON.get(kind, "pencil"))}<span class="kind">{html.escape(kind)}</span>'
                       f'<p>{html.escape(gist)}</p><span class="arrow-link">Read</span></a>')
        out.append("</div>")
    css = ('<style>.lead-in{max-width:70ch}.docgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin:16px 0 8px}'
           '.doccard .kind{font-weight:700;color:var(--ink);font-family:Figtree,sans-serif}.doccard p{margin:6px 0 0;font-size:15px;line-height:1.55}'
           '.doccard{display:flex;flex-direction:column}.doccard p{flex:1}.doccard .arrow-link{margin-top:14px}</style>')
    out.insert(1, warm("Claude did the engineering. Ray Serrano made every <mark>decision</mark>.", "Each decision is quoted with its reason in the documents themselves."))
    return css + "\n".join(out)



def build_log(env):
    """The Build Log: how the proof of concept was built and proven, from the certified documents (site page, after DV Digest's).
    The data this site reads is its environment's setting "data", never named in code (task 2363)."""
    data = html.escape(ENVIRONMENTS[env]["data"])
    def table(head, rows):
        return ('<div class="tw"><table><thead><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr></thead><tbody>"
                + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table></div>")
    steps = [
        ("Landing", "Both trials' files, as published, into Snowflake: 249 tables, every column kept as text."),
        ("Profiles", "Each trial read column by column: what every field holds, how complete it is, and what it can and cannot answer."),
        ("Integration design agreed", "Each decision on how the trials enter the universal model, with its reason and the evidence for it."),
        ("Integration layer certified", "Trials, arms, centers, subjects and each subject's path from screening to exit, built and passed on the QA copy."),
        ("Treatment outcomes certified", "Lab tests, food challenges and their findings added to the same model: 13 more tables."),
        ("Marts and metrics certified", "Twenty tables for analysis and 57 defined metrics, starting from 24 questions a trial sponsor asks."),
        ("Dashboard, Sisu and this site", "The dashboard and Sisu, both reading the same metrics; this site, built from the documents themselves."),
    ]
    timeline = "".join(f'<li><b>{t}</b><p>{d}</p></li>' for t, d in steps)
    css = ("<style>.bl{max-width:1000px}.bl p,.bl li{line-height:1.65}.bl h2{margin-top:44px}"
           ".bl .tw{overflow-x:auto;margin:14px 0 24px;border:1px solid var(--mint);border-radius:10px;background:#fff}"
           ".bl table{border-collapse:collapse;width:100%;font-size:15.5px}.bl th{background:var(--mint);text-align:left;font-family:Figtree,sans-serif}"
           ".bl th,.bl td{padding:10px 14px;vertical-align:top;border-top:1px solid #e6efe9}.bl td:first-child{font-weight:600;white-space:nowrap}"
           ".bl-steps{list-style:none;padding:0;margin:18px 0;border-left:3px solid var(--mint)}"
           ".bl-steps li{position:relative;padding:0 0 18px 26px}.bl-steps li:before{content:'';position:absolute;left:-9px;top:6px;width:15px;height:15px;border-radius:50%;background:var(--black);border:3px solid var(--mint)}"
           ".bl-when{display:block;font-family:Roboto,sans-serif;font-size:13px;font-weight:700;letter-spacing:.4px;text-transform:uppercase;color:var(--muted)}"
           ".bl-steps p{margin:4px 0 0}.bl code{font-size:14px}</style>")
    out = css + '<div class="bl">' + "".join([
        "<p>EvidenceCore (from here on, the platform) turns two public clinical trials into answers: a dashboard, and Sisu, a research agent that answers in plain words. "
        "The trials come from ImmPort, the immunology data archive of the US National Institute of Allergy and Infectious Diseases: a trial of baminercept in Sjögren's syndrome, "
        "and CoFAR6, a trial of a skin patch for peanut allergy (from here on, the peanut patch trial). Every number on the dashboard and every number Sisu gives comes from one place, "
        "the metrics defined once in the dbt Semantic Layer, and every metric is checked against an independent count from the data.</p>",
        table(["#", "What", "Evidence"], [
            ["1", "Landing", "249 tables loaded as published; each table's rows reconciled against the file it came from"],
            ["2", "Integration layer", f"33 tables in the universal model, certified in three pieces of work on QA, where every release is certified; no test failed; this site reads {data}"],
            ["3", "Marts and metrics", "One cube of each trial subject and its nine dimensions, read by 55 metrics; certified on the QA copy, 535 tests and none failed"],
            ["4", "Accuracy", "Every metric computed two ways, through the Semantic Layer and from the integration tables directly, with no difference"],
            ["5", "Answers", 'The 29 questions of the <a href="release-answers.html">Release Answers</a>, each asked of Sisu before release'],
        ]),
        warm("Every metric was computed <mark>two ways</mark>, and the two agree row for row.",
             "Once by the Semantic Layer's own SQL, once from its business definition over the integration tables."),
        "<h2>1. The build, in order</h2>",
        f'<ol class="bl-steps">{timeline}</ol>',
        "<p>Each step above is a piece of work with its own documents: a design, a test plan, an implementation guide, a code review and a QA certification. "
        'All of them are in the Library.</p><a class="arrow-link" href="documents.html">See the library</a>',
        "<h2>2. The platform, layer by layer</h2>",
        table(["Layer", "What we built", "How we know it works"], [
            ["Landing", "The trials' files in Snowflake, one table per file, nothing changed", "Each table's row count equals its file's"],
            ["Integration", "The trials in Len Silverston's Universal Data Model, with full history", "Tests on every key, and a test for every path through the logic"],
            ["Marts", "Dimensions and metric tables, read from the integration layer and never writing to it", "Checked against the integration layer they read"],
            ["Metrics", "57 metrics and the saved queries behind the 24 questions, in the dbt Semantic Layer", "Each metric equals an independent derivation"],
            ["Answers", "The dashboard, and Sisu on AWS Lambda; both ask the Semantic Layer, never the tables", "Read live on this site"],
        ]),
        "<p><b>Landing.</b> ImmPort publishes each trial two ways: the trial's own forms, and ImmPort's standardized tables, released in numbered versions. "
        "Both were landed in one landing database, SOURCE_LAND, under one schema for the source. A script reads each file's header and writes one table per file, "
        "every column as text and named as in the file; ImmPort's tables carry their release in the name, since their names carry no trial. "
        "A second script writes the load: each file is uploaded to a Snowflake stage, a dry run reports any error without loading, and COPY INTO loads each table, "
        "stopping at the first error. The stage is emptied once the load is checked. Nothing is interpreted at landing: types, keys and history start in dbt.</p>",
        "<p><b>Integration.</b> The universal model holds any trial the same way. A trial is a piece of work, each arm at each center is a piece of work under it, "
        "and a subject is a person in a role on that work, with the role's status over time: screened, randomized, in a protocol segment, completed or withdrawn. "
        "Outcomes are health care deliveries: a lab test or a food challenge, with its findings. Both trials share the same tables.</p>",
        "<p><b>Marts and metrics.</b> The marts were designed backwards from the 24 questions. Each question has a saved query, and each saved query reads defined metrics. The dashboard, Sisu and any other tool ask the Semantic Layer, so a number means the same thing everywhere.</p>",
        "<p><b>Sisu.</b> Sisu is built on the agent we wrote for an earlier proof of concept, with a persona of its own. Sisu reads the Semantic Layer's own descriptions "
        "to learn which questions it can answer and asks for the metrics each question needs; an answer with figures is served only after a query ran for it.</p>",
        "<h2>3. How it is proven</h2>",
        "<p>Every piece of work had its test plan before its code: each path through the logic is named and given the test that proves it. "
        "Tests run in layers: keys and codes on every table; unit tests that feed a model fixed rows and check its output; reconciliations between layers; "
        "and, for the metrics, accuracy. Each metric is computed twice, once by the Semantic Layer's own SQL and once from its business definition over the integration tables, "
        "written without copying the mart, and the two must agree row for row.</p>",
        "<p>A piece of work is done when it is certified on QA: built from a clean copy of the code by QA's own identity, on QA's own copy of the data, "
        "with each table's expected row count declared before the build and checked after it. " f"This site and its dashboard read {data}.</p>",
        "<h2>4. How we deliver</h2>",
        "<p>Claude, an AI agent, did the engineering and wrote the documents. Ray Serrano made every decision, and each one is quoted with its time in the documents themselves. "
        "A design is agreed before its test plan, and the test plan before the code. "
        "That record is the point: anyone can trace a number on the dashboard back to the decision that shaped it and the test that proves it.</p>",
    ]) + "</div>"
    # The platform's four parts, each a card (Ray, 03:54 ET: less white, moderately).
    marks = {"Landing": "columns", "Integration": "people", "Marts and metrics": "chart", "Sisu": "graph"}
    parts = "".join(f'<div class="brand-card bl-part reveal">{icon(marks[h])}<h3>{h}</h3><p>{body}</p></div>'
                    for h, body in re.findall(r"<p><b>(Landing|Integration|Marts and metrics|Sisu)\.</b> (.*?)</p>", out, re.S))
    out = re.sub(r"<p><b>Landing\.</b>.*?<p><b>Sisu\.</b>.*?</p>", lambda m: f'<div class="bl-parts">{parts}</div>', out, count=1, flags=re.S)
    return out.replace("</style>", ".bl-parts{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin:8px 0 10px}"
                       ".bl-part:first-child{grid-column:1/-1}.bl-part h3{margin:0 0 6px}.bl-part p{margin:0;font-size:16px;line-height:1.6}</style>", 1)


def hero(env):
    """The home page's hero, in Signant's own moves (uppercase headline on a mint block, translucent cyan circles, pill buttons, the warm dark block), after DataBP's structure: the promise, one real subject's case, and the path every figure takes.
    The case is SUB204640 of the peanut patch trial, read on QA 2026-12-07 (subject_trial_metric) and in the outcomes design's instance model."""
    in_cube = "dashboard" in ENVIRONMENTS[env].get("signed_in", {})   # WE-2500
    metrics, app = ("24 metrics", "Dashboard and Sisu") if in_cube else ("55 metrics", "Hex and Sisu")
    flow = [("ImmPort", "Two public trials, as published"), ("Snowflake", "249 tables landed, reconciled"),
            ("Universal model", "33 tables: one meaning for a person, a visit, a test"), ("Marts", "One cube of each trial subject and 9 dimensions, from 29 questions"),
            ("Semantic Layer", f"{metrics}, defined once"), (app, "The dashboard and the research agent")]
    steps = "".join(f'<li style="--i:{i}"><div class="dot">{i + 1}</div><strong>{a}</strong><span>{b}</span></li>' for i, (a, b) in enumerate(flow))
    face = sisu_face(30, "hb").replace('class="sisu"', 'class="sisu hero-face"', 1)
    css = """<style>
.hero{position:relative;overflow:hidden;background:linear-gradient(180deg,#fff 0%,var(--mint-soft) 100%);padding:64px 24px 60px}
.hero .in{max-width:1140px;margin:0 auto;position:relative;z-index:1}
.hero .circles i:nth-child(1){width:520px;height:520px;right:-120px;top:-160px;background:rgba(35,184,214,.18);animation:drift 14s ease-in-out infinite alternate}
.hero .circles i:nth-child(2){width:300px;height:300px;right:300px;top:250px;background:rgba(182,249,246,.9);animation:drift 18s ease-in-out infinite alternate-reverse}
.hero .circles i:nth-child(3){width:150px;height:150px;right:40px;bottom:-40px;background:rgba(68,182,230,.22);animation:drift 11s ease-in-out infinite alternate}
.hero-grid{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:48px;align-items:center}
.hero .label{font-family:Roboto,sans-serif;font-weight:700;font-size:13.5px;letter-spacing:.405px;text-transform:uppercase;color:#0b7d93;margin:0 0 16px}
.hero h1{text-transform:uppercase;color:var(--ink);font-size:clamp(34px,4.8vw,60px);line-height:1.04;margin:0 0 18px;letter-spacing:.3px;max-width:15ch}
.hero h1 mark{background:var(--mint);color:var(--ink);padding:0 8px}
.hero .sub{font-size:clamp(18px,2vw,21px);margin:0 0 28px;max-width:44ch;color:var(--text)}
.hero .ctas{display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.hero .brand-btn{display:inline-flex;align-items:center;gap:8px}
.hero-face{margin:-6px 0}
.case{background:#fff;color:var(--text);border-radius:10px;padding:22px 24px;box-shadow:var(--shadow);border:1px solid var(--mint);animation:rise .8s ease-out both}
.case .tag{font-family:Roboto,sans-serif;font-size:12px;font-weight:700;letter-spacing:.5px;text-transform:uppercase;color:#0b7d93;margin:0}
.case h3{margin:4px 0 14px;font-size:21px}
.case table{width:100%;border-collapse:collapse;font-size:15.5px}
.case th{text-align:left;font-weight:600;color:var(--muted);font-size:13px;text-transform:uppercase;letter-spacing:.4px;padding:0 0 6px}
.case td{padding:8px 0;border-top:1px solid var(--line);vertical-align:top}.case td b{font-family:Figtree,sans-serif;font-size:19px;color:var(--ink)}
.case td.up{color:#0b7d93;font-weight:700;white-space:nowrap;text-align:right}
.verdicts{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 8px}
.verdicts span{background:#000;color:var(--mint);font-family:Roboto,sans-serif;font-weight:700;font-size:12.5px;letter-spacing:.4px;text-transform:uppercase;border-radius:50px;padding:6px 12px;opacity:0;animation:pop .45s ease-out forwards}
.verdicts span:nth-child(1){animation-delay:1.1s}.verdicts span:nth-child(2){animation-delay:1.5s}.verdicts span:nth-child(3){animation-delay:1.9s}
.case .rule{font-size:13.5px;color:var(--muted);margin:6px 0 0;line-height:1.5}
.path{background:var(--warm);color:#e9e2d8;padding:44px 24px 48px;position:relative;overflow:hidden}
.path:after{content:"";position:absolute;width:340px;height:340px;border-radius:50%;left:-120px;bottom:-200px;background:rgba(182,249,246,.12)}
.path .in{max-width:1140px;margin:0 auto;position:relative;z-index:1}
.path h2{color:#fff;text-transform:uppercase;font-size:clamp(22px,2.6vw,30px);margin:0 0 6px}
.path h2 mark{background:var(--mint);color:#000;padding:0 6px}
.path .note{margin:0;color:#d8d0c4;font-size:16px}
.flow{list-style:none;display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:34px 0 0;padding:0;position:relative}
.flow:before,.flow:after{content:"";position:absolute;top:21px;left:8%;height:3px;border-radius:3px}
.flow:before{width:84%;background:rgba(182,249,246,.22)}
.flow:after{width:0;background:var(--mint)}
.path.in-view .flow:after{animation:run 2.6s .2s ease-in-out forwards}
.flow li{position:relative;z-index:1;text-align:center;font-size:14px;line-height:1.4;color:#d8d0c4}
.flow .dot{width:44px;height:44px;border-radius:50%;margin:0 auto 10px;display:grid;place-items:center;font-family:Figtree,sans-serif;font-weight:700;border:3px solid rgba(182,249,246,.4);background:var(--warm);color:var(--mint)}
.path.in-view .flow .dot{animation:lit .4s ease-out forwards;animation-delay:calc(.2s + var(--i) * .45s)}
.flow strong{display:block;color:#fff;font-family:Figtree,sans-serif;font-size:16px;margin-bottom:2px}
@keyframes run{to{width:84%}}
@keyframes lit{to{border-color:var(--mint);background:var(--mint);color:#000}}
@keyframes pop{from{opacity:0;transform:scale(.7)}to{opacity:1;transform:scale(1)}}
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes drift{to{transform:translate(-26px,18px)}}
@media (max-width:900px){.hero-grid{grid-template-columns:1fr}.flow{grid-template-columns:repeat(3,1fr);row-gap:24px}.flow:before,.flow:after{display:none}}
@media (prefers-reduced-motion:reduce){.hero .circles i{animation:none}.path .flow:after{animation:none;width:84%}.path .flow .dot{animation:none;border-color:var(--mint);background:var(--mint);color:#000}.verdicts span{animation:none;opacity:1}.case{animation:none}}
</style>"""
    return (css + '<section class="hero"><div class="circles" aria-hidden="true"><i></i><i></i><i></i></div><div class="in"><div class="hero-grid"><div>'
            '<p class="label">Clinical trial evidence · a proof of concept</p>'
            '<h1>Every trial answer, <mark>traced</mark> to its data</h1>'
            f'<p class="sub">Two public clinical trials in one universal model, and {metrics} defined once, each cut by the person&#39;s sex, race and ethnicity, age and generation. '
            'A dashboard and a research agent that always agree, because they read the same definitions.</p>'
            f'<div class="ctas"><a class="brand-btn" href="#dashboard">See the dashboard</a><a class="brand-btn mint" href="ask.html">{face}Ask Sisu</a></div></div>'
            '<aside class="case" aria-label="One subject in the peanut patch trial">'
            '<p class="tag">One subject, read from the data</p><h3>Peanut patch trial, subject SUB204640</h3>'
            '<table><thead><tr><th></th><th>At the start</th><th>After one year</th><th></th></tr></thead><tbody>'
            '<tr><td>Peanut protein eaten before a reaction</td><td><b>14 mg</b></td><td><b>144 mg</b></td><td class="up">10×</td></tr>'
            '<tr><td>Tolerance antibody in the blood</td><td><b>1.76</b> mg/L</td><td><b>13.7</b> mg/L</td><td class="up">7.8×</td></tr>'
            '</tbody></table>'
            '<div class="verdicts"><span>Succeeded tenfold</span><span>Body responded</span><span>Benefited</span></div>'
            '<p class="rule">The trial counts a success as ten times the starting amount, or the full 5,044 mg, at one year. '
            'Nothing in the data says "succeeded": the model compares the two findings and calls it.</p></aside></div>'
            '</div></section>'
            '<section class="path reveal"><div class="in"><h2>The path every <mark>figure</mark> takes</h2>'
            '<p class="note">From the published trial to the answer on your screen, every step checked against the one before it.</p>'
            f'<ol class="flow" aria-label="The path every figure takes">{steps}</ol></div></section>')


def model_page():
    """The Model page: ER/Studio's HTML report of each model, kept whole under model/ (Ray, 2026-12-07 01:44 ET)."""
    css = ('<style>.lead-in{max-width:70ch}.model-wide{width:calc(100vw - 32px);margin-left:calc(50% - 50vw + 16px)}.model-frame{display:block;width:100%;height:calc(100vh - 130px);min-height:640px;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow);background:#fff}'
           '.model-bar{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin:28px 0 12px}.model-bar h2{margin:0}'
           '.subs{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:18px 0}.subs .brand-card h3{margin:0 0 6px}.subs .brand-card p{margin:0;font-size:15.5px}</style>')
    subs = [("Party", "Who takes part: people and organizations, and the roles they play. PARTY_ROLE is how people and centers connect to everything else."),
            ("Work effort", "The trial as planned work: the trial, an effort for each arm at each center, the roles on them, and each subject's status from screening to exit."),
            ("Healthcare", "What happened to each subject: episodes, visits, and each lab test or food challenge with its outcome and findings.")]
    marks = {"Party": "people", "Work effort": "clipboard", "Healthcare": "pulse"}
    cards = "".join(f'<div class="brand-card reveal">{icon(marks[n])}<h3>{n}</h3><p>{d}</p></div>' for n, d in subs)
    return (css + '<p class="lead-in">Both trials are held in one model, Len Silverston\'s Universal Data Model: a subject, a visit or a test means the same thing in every trial, '
            'and both trials share the same tables. The integration layer is drawn in three submodels, with the tables that join them in more than one:</p>'
            f'<div class="subs">{cards}</div>'
            + warm("People and centers never relate to each other directly: each takes a <mark>role</mark> on what happened.",
                   "The trial's work, or a health care delivery such as a lab test or a food challenge.") +
            '<div class="model-bar"><div class="model-tabs" role="tablist">'
            '<button type="button" role="tab" data-src="model/integration/index.htm" aria-selected="true">The integration layer</button>'
            '<button type="button" role="tab" data-src="model/mart/index.htm" aria-selected="false">The marts</button></div>'
            '<a class="brand-btn model-open" href="model/integration/index.htm" target="_blank" rel="noopener">Open full screen</a></div>'
            '<p class="lead-in model-note" data-for="model/integration/index.htm">Pick a submodel or a table in the list on the left; each table shows its columns, keys and descriptions.</p>'
            '<p class="lead-in model-note" data-for="model/mart/index.htm" hidden>Read from the integration layer and never writing to it: one table, a cube of each trial subject at four kinds of point (the whole course, a stay in a segment, the change on a test, a test result), and its nine dimensions, the subject among them. '
            'The 55 metrics of the Semantic Layer are defined on it.</p>'
            '<div class="model-wide" id="model-view" style="scroll-margin-top:110px"><iframe class="model-frame" src="model/integration/index.htm" title="The data model, ER/Studio report"></iframe></div>'
            # One frame for both reports: ER/Studio's reports name their inner frames alike, so two on one page send each other's links to the wrong frame.
            '<script>(function(){var f=document.querySelector(".model-frame"),o=document.querySelector(".model-open"),b=document.querySelectorAll(".model-tabs button");'
            'function show(src){f.src=src;o.href=src;b.forEach(function(x){x.setAttribute("aria-selected",x.dataset.src===src?"true":"false")});'
            'document.querySelectorAll(".model-note").forEach(function(n){n.hidden=n.dataset.for!==src})}'
            'b.forEach(function(x){x.addEventListener("click",function(){show(x.dataset.src)})});'
            'if(location.hash==="#mart-model")show("model/mart/index.htm")})();</script>'
            '<style>.model-tabs{display:flex;gap:8px;flex-wrap:wrap}.model-tabs button{font-family:Figtree,sans-serif;font-weight:700;font-size:18px;border:2px solid #000;background:#fff;color:#000;border-radius:50px;padding:8px 20px;cursor:pointer}'
            '.model-tabs button[aria-selected="true"]{background:#000;color:var(--mint)}</style>')


def next_steps():
    """Next Steps: real time proven, population data through the person (Ray, 1b, 07:23 ET 2026-12-10), the panels, more trials and instinct."""
    steps = [
        ("1", "Real time, proven",
         "One Kafka topic through Snowpipe Streaming into the landing layer, an ODS of dynamic tables, and the merge model under the Semantic Layer, "
         "so a new record shows on the dashboard and in Sisu within about a minute, then gives way to the warehouse's."),
        ("2", "Population data, through the person",
         "Release 2026.12.2 put each subject's sex, race and ethnicity, age band and generation in the model. Published population figures "
         "can now join through them, never through a person: food allergy prevalence by race and Hispanic origin from the CDC's National Health "
         "Interview Survey, peanut allergy at birth by generation, and lymphoma risk in Sjögren's by age decade. Each comes with its source and "
         "year, read from the source's own table."),
        ("3", "More of each trial",
         "The panels planned from the start, each its own increment through the same design, test plan and certification: adverse events, medications, dosing and visits, "
         "from forms both trials already publish and we have already landed."),
        ("4", "More trials, and real ones",
         "A third trial enters the same tables through its mapping. Real Signant data brings what public trials leave out: the parties around a subject, "
         "such as an investigator at a site, a sponsor contracting a research organization, or a caregiver reporting outcomes for a patient. The model's party relationships are ready for them."),
        ("5", "Instinct for the agents",
         "A graph added to Pilot, our knowledge base, so that Sisu and the agents that build the platform carry what the work has learned: "
         "how a trial is shaped, which questions follow which, and where the data needs care."),
    ]
    marks = {"1": "clock", "2": "people", "3": "chart", "4": "trials", "5": "graph"}
    cards = "".join(f'<div class="ns-card reveal"><span class="ns-n">{n}</span>{icon(marks[n])}<h2>{t}</h2><p>{d}</p></div>' for n, t, d in steps)
    css = ("<style>.ns{display:grid;gap:18px;max-width:900px}.ns-card{position:relative;background:#fff;border:1px solid var(--mint);border-radius:12px;"
           "box-shadow:var(--shadow);padding:22px 26px 22px 84px}.ns-card h2{margin:0 0 8px;font-size:24px}.ns-card p{margin:0;line-height:1.65}"
           ".ns-n{position:absolute;left:24px;top:22px;width:40px;height:40px;border-radius:50%;background:#000;color:var(--mint);display:grid;place-items:center;"
           "font-family:Figtree,sans-serif;font-weight:700;font-size:18px}.ns-card:first-child{border:2px solid #000}"
           ".ns-close{max-width:70ch;margin-top:30px}</style>")
    return (css + f'<div class="ns">{cards}</div>'
            + warm("Each step runs the way this release did: decisions with their reasons, a test plan before the code, and a <mark>certification</mark> before anything reaches you.")
            + '<a class="arrow-link" href="build-log.html">See how this release was built</a>')


def page(env, name, title, lead, soon):
    text = html.unescape(title.replace("<mark>", "").replace("</mark>", ""))
    body = f'<div class="soon">{html.escape(soon)} Coming next.</div>'
    heading = f"<h1>{title}</h1>"
    if name == "index.html":
        body = home(env)
    if name == "platform.html":
        body = platform()
    if name == "business.html":
        body = ('<p class="lead-in">Who takes part in a clinical trial, what happens inside one, and where Signant Health and the trial\'s data fit. '
                'Tap any box for a short definition and the universal data model concept it maps to; filled boxes open a level down, and boxes marked in this POC, short for this proof of concept, are held in its data and name the tables that hold them.</p>'
                '<iframe class="trial-map" src="trial-map.html?v=' + hashlib.sha256(trial_map().encode()).hexdigest()[:10] + '" title="The clinical trial world, one level at a time" loading="lazy"></iframe>'
                '<style>.lead-in{max-width:70ch;margin:0 0 20px}.trial-map{width:100%;height:860px;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow)}'
                '@media(max-width:760px){.trial-map{height:1400px}}</style>'
                + warm("A trial exists to find out what happens to <mark>people</mark>.",
                       "Every box marked in this POC is held in its data, in named tables of the universal model.")
                + '<a class="arrow-link" href="model.html">See the model</a>')
    if name == "documents.html":
        body = documents()
    if name == "release-answers.html":
        body = release_answers(env)
    if name == "next-steps.html":
        body = next_steps()
    if name == "model.html":
        body = model_page()
    if name == "build-log.html":
        body = build_log(env)
    if name == "ask.html":
        body = ask_body(env)
        lead = SIGNED_IN_LEAD if ENVIRONMENTS[env].get("signed_in") else lead
        face = sisu_face(84, "sb").replace('class="sisu"', 'class="sisu band-face"', 1)
        heading = f'<div class="band-title">{face}<h1>{title}</h1></div>'
    band = f'<section class="page-band"><div class="in">{heading}<p class="lead">{html.escape(lead.replace("{DATA}", ENVIRONMENTS[env]["data"]))}</p></div></section>'
    if name == "index.html":
        band = hero(env)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(text)} · EvidenceCore, a Signant proof of concept</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg">
{FONTS}
<style>
{(ROOT / "tools" / "brand.css").read_text().strip()}
{(ROOT / "tools" / "sisu_face.css").read_text().strip()}
</style>
</head>
<body>
{(ROOT / "tools" / "header.html").read_text().strip()}
{band}
<main class="sect"><div class="in">
{body}
</div></main>
{(ROOT / "tools" / "footer.html").read_text().strip()}
{REVEAL}
</body>
</html>
"""


def build(env, out):
    out.mkdir(parents=True, exist_ok=True)
    for name, (title, lead, body) in doc_pages().items():
        (out / name).write_text(page(env, name, html.escape(title), lead, "").replace(
            '<div class="soon"> Coming next.</div>', body))
    (out / "trial-map.html").write_text(trial_map())
    shutil.copyfile(ROOT / "tools" / "favicon.svg", out / "favicon.svg")  # the EvidenceCore mark (task 2386)
    if (ROOT / "model").is_dir():
        shutil.copytree(ROOT / "model", out / "model", dirs_exist_ok=True)
    for name, title, lead, soon in PAGES:
        (out / name).write_text(page(env, name, title, lead, soon))
    return [name for name, *_ in PAGES]


if __name__ == "__main__":
    env, out = environment(sys.argv)
    print("\n".join(build(env, out)))
