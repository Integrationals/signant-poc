#!/usr/bin/env python3
"""Build the Signant POC site's pages for one environment (WE-2307 design D-1 to D-4).

Copied in form from the DataBP site's tools/build.py (Integrationals/databp-demo at 1b8c951): the look comes from
tools/brand.css, tools/header.html and tools/footer.html, and the environment decides which Sisu Ask Sisu calls,
from tools/environments.json. This is the frame: one page per menu item, each to be filled in.

    python3 tools/build.py --env dev --out DIR    build dev's pages into DIR, outside the repository
"""
import html, json, pathlib, sys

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
     "A research scientist who answers from the trials' governed metrics, and only from them.",
     "Sisu's conversation."),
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


def page(env, name, title, lead, soon):
    text = html.unescape(title.replace("<mark>", "").replace("</mark>", ""))
    body = f'<div class="soon">{html.escape(soon)} Coming next.</div>'
    if name == "ask.html":
        body = (f'<div class="chat" id="chat" data-url="{html.escape(ENVIRONMENTS[env]["sisu"])}" data-env="{env}">'
                + body + '</div>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(text)} · EvidentAI, a Signant POC</title>
{FONTS}
<style>
{(ROOT / "tools" / "brand.css").read_text().strip()}
</style>
</head>
<body>
{(ROOT / "tools" / "header.html").read_text().strip()}
<section class="page-band"><div class="in"><h1>{title}</h1><p class="lead">{html.escape(lead)}</p></div></section>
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
