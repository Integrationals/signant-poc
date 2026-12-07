#!/usr/bin/env python3
"""Build the Signant POC site's pages for one environment (WE-2307 design D-1 to D-4).

Copied in form from the DataBP site's tools/build.py (Integrationals/databp-demo at 1b8c951): the look comes from
tools/brand.css, tools/header.html and tools/footer.html, and the environment decides which Sisu Ask Sisu calls,
from tools/environments.json. This is the frame: one page per menu item, each to be filled in.

    python3 tools/build.py --env dev --out DIR    build dev's pages into DIR, outside the repository
"""
import html, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENVIRONMENTS = json.loads((ROOT / "tools" / "environments.json").read_text())
USAGE = "build.py: name the environment: --env dev or qa, and the folder: --out DIR"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@700'
         '&family=Source+Sans+3:wght@400;600&family=Roboto:wght@700&display=swap">')

# The pages, in the header's order (design D-2): file, title with its highlighted word, lead, what comes there.
PAGES = [
    ("index.html", "The path from trial data to <mark>answers</mark>",
     "Two public clinical trials, integrated once into a universal model, answered by a dashboard and by Sisu.",
     "The dashboard, the Hex app, is embedded here."),
    ("business.html", "Clinical trials and <mark>Signant</mark>",
     "What a trial must prove, and where the data that proves it comes from.",
     "The business story: clinical trials and Signant's place in them."),
    ("platform.html", "From ImmPort to <mark>answers</mark>",
     "The trials as published, the Clinical UDM, and the governed semantic layer every answer reads.",
     "The platform: landing, the integration layer, the marts and the semantic layer."),
    ("ask.html", "Ask <mark>Sisu</mark>",
     "Sisu answers questions about the two trials in your own words. Every number comes from a query on the trials' governed metrics, the same ones the dashboard reads.",
     "Sisu's conversation."),
    ("release-answers.html", "EvidentAI v2026.12.1 Release <mark>Answers</mark>",
     "Twenty-four questions this release answers, each a prompt you can put to Sisu, with the answer to expect.",
     "The Release Answers."),
    ("build-log.html", "How it was <mark>built</mark>",
     "The work, in the order it was done.",
     "The build log."),
    ("documents.html", "The <mark>documents</mark>",
     "Every agreed design, test plan and guide behind the platform.",
     "The documents, by effort, in delivery order."),
    ("next-steps.html", "What comes <mark>next</mark>",
     "Where the platform goes from here.",
     "The next steps."),
]


def environment(argv):
    name = argv[argv.index("--env") + 1] if "--env" in argv and argv.index("--env") + 1 < len(argv) else None
    out = argv[argv.index("--out") + 1] if "--out" in argv and argv.index("--out") + 1 < len(argv) else None
    if name not in ENVIRONMENTS or not out:
        sys.exit(USAGE)
    return name, pathlib.Path(out)


# Sisu's four suggested questions, as her persona carries them (clinical-udm agent/personas/sisu.py, WE-2357 design D-4).
SUGGESTIONS = ["Did the peanut patch work?", "Why did subjects leave the trials?",
               "How do the two trials compare?", "Which sites kept their subjects?"]


def sisu_face(size, prefix):
    """Sisu's face (the interview prep, knowledge 122 item 870), its gradient ids renamed per use so two faces share a page."""
    svg = (ROOT / "tools" / "sisu_face.svg").read_text().strip()
    svg = re.sub(r'(id="|url\(#)ss-', lambda m: m.group(1) + prefix + "-", svg)
    return svg.replace('width="84" height="84"', f'width="{size}" height="{size}"', 1)


def ask_body(env):
    """Ask Sisu: DataBP's Ask page in form (databp-demo ask.html at 1b8c951), calling its environment's Sisu (design D-10)."""
    body = (ROOT / "tools" / "ask.html").read_text()
    body = body.replace('data-url="" data-env=""', f'data-url="{html.escape(ENVIRONMENTS[env]["sisu"])}" data-env="{env}"', 1)
    body = body.replace("{{HEAD_FACE}}", sisu_face(34, "sh"))
    return body.replace("{{SUGGESTIONS}}", "".join(f'<button type="button" class="s">{html.escape(q)}</button>' for q in SUGGESTIONS))


# The generated pages are built from Pilot items read through the Pilot connector into a folder outside the repository;
# no Pilot text is committed (design D-6). The Release Answers' words record: knowledge 130, item 973.
SOURCES = pathlib.Path(os.environ.get("PILOT_COPIES", pathlib.Path.home() / ".cache/signant-site/pilot"))


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def release_answers():
    """The Release Answers page: the words record's consumer text in the site's look; each prompt opens in Ask Sisu."""
    text = (SOURCES / "k130ki973.md").read_text()
    text = text[text.index("\n---\n") + 5:text.index("Provenance, outside the consumer text")]
    sections = {m.group(1): m.group(2).strip() for m in re.finditer(r"^#{2,3} (.+?)\n(.*?)(?=^#{2,3} |\Z)", text, re.S | re.M)}
    terms = text[:text.index("## ")].strip()
    prompts = re.findall(r'^(\d+)\. "(.+?)"\n\s+(Expected, [^:]+:) (.+)$', sections["Prompts you can run"], re.M)
    assert len(prompts) == 24, len(prompts)
    cards = "".join(
        f'<div class="ra-card"><p class="ra-q"><span class="ra-n">{n}</span>{html.escape(q)}</p>'
        f'<p class="ra-a"><b>{html.escape(lbl)}</b> {html.escape(a)}</p>'
        f'<a class="ra-ask" href="ask.html?q={html.escape(re.sub(" ", "%20", q))}">Ask Sisu ›</a></div>' for n, q, lbl, a in prompts)
    def bullets(block):
        out, items = [], [l[2:] for l in block.split("\n") if l.startswith("- ")]
        paras = [l for l in block.split("\n\n") if l and not l.startswith("- ")]
        return "".join(f"<p>{inline(p)}</p>" for p in paras) + ("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>" if items else "")
    css = ("<style>.ra-intro{max-width:70ch}.ra-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px;margin:24px 0}"
           ".ra-card{background:#fff;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow);padding:18px 20px;display:flex;flex-direction:column}"
           ".ra-q{font-family:Figtree,sans-serif;font-weight:700;color:var(--ink);margin:0 0 8px;font-size:18px;line-height:1.35}"
           ".ra-n{display:inline-block;min-width:28px;height:28px;line-height:28px;text-align:center;border-radius:50%;background:var(--mint);margin-right:8px;font-size:14px}"
           ".ra-a{margin:0 0 12px;font-size:16px;line-height:1.55;flex:1}.ra-a b{font-weight:600;color:var(--muted)}"
           ".ra-ask{align-self:flex-start;font-family:Roboto,sans-serif;font-weight:700;font-size:13px;letter-spacing:.4px;text-transform:uppercase;"
           "background:var(--black);color:var(--mint);text-decoration:none;border-radius:50px;padding:8px 16px}"
           ".ra-sect h2{margin-top:40px}</style>")
    return (css + f'<div class="ra-intro"><p>{inline(sections["For Signant Health"])}</p><p>{inline(terms)}</p></div>'
            f'<h2>Prompts you can run</h2><div class="ra-grid">{cards}</div>'
            f'<div class="ra-sect"><h2>What you should know</h2>{bullets(sections["What you should know"])}'
            f'<h2>Technical section</h2>{bullets(sections["Technical section"])}'
            f'<h2>Verification</h2>{bullets(sections["Verification"])}</div>')


def page(env, name, title, lead, soon):
    text = html.unescape(title.replace("<mark>", "").replace("</mark>", ""))
    body = f'<div class="soon">{html.escape(soon)} Coming next.</div>'
    heading = f"<h1>{title}</h1>"
    if name == "release-answers.html":
        body = release_answers()
    if name == "ask.html":
        body = ask_body(env)
        heading = f'<div class="band-title">{sisu_face(84, "sb").replace('class="sisu"', 'class="sisu band-face"', 1)}<h1>{title}</h1></div>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(text)} · EvidentAI, a Signant POC</title>
{FONTS}
<style>
{(ROOT / "tools" / "brand.css").read_text().strip()}
{(ROOT / "tools" / "sisu_face.css").read_text().strip()}
</style>
</head>
<body>
{(ROOT / "tools" / "header.html").read_text().strip()}
<section class="page-band"><div class="in">{heading}<p class="lead">{html.escape(lead)}</p></div></section>
<main class="sect"><div class="in">
{body}
</div></main>
{(ROOT / "tools" / "footer.html").read_text().strip()}
</body>
</html>
"""


def build(env, out):
    out.mkdir(parents=True, exist_ok=True)
    for name, title, lead, soon in PAGES:
        (out / name).write_text(page(env, name, title, lead, soon))
    return [name for name, *_ in PAGES]


if __name__ == "__main__":
    env, out = environment(sys.argv)
    print("\n".join(build(env, out)))
