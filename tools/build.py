#!/usr/bin/env python3
"""Build the Signant POC site's pages for one environment (WE-2307 design D-1 to D-4).

Copied in form from the DataBP site's tools/build.py (Integrationals/databp-demo at 1b8c951): the look comes from
tools/brand.css, tools/header.html and tools/footer.html, and the environment decides which Sisu Ask Sisu calls,
from tools/environments.json. This is the frame: one page per menu item, each to be filled in.

    python3 tools/build.py --env dev --out DIR    build dev's pages into DIR, outside the repository
"""
import hashlib, html, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENVIRONMENTS = json.loads((ROOT / "tools" / "environments.json").read_text())
USAGE = "build.py: name the environment: --env dev or qa, and the folder: --out DIR"
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@700'
         '&family=Source+Sans+3:wght@400;600&family=Roboto:wght@700&display=swap">')

# The pages, in the header's order (design D-2): file, title with its highlighted word, lead, what comes there.
PAGES = [
    ("index.html", "The path from trial data to <mark>answers</mark>",
     "EvidentAI, the working title of this proof of concept, turns two public clinical trials into answers: on a dashboard, and from Sisu, its research agent.",
     "The dashboard, the Hex app, is embedded here."),
    ("business.html", "The clinical trial <mark>world</mark>",
     "What a trial must prove, who takes part, and where Signant Health and the trial's data fit.",
     "The business story: clinical trials and Signant's place in them."),
    ("platform.html", "From source to <mark>answer</mark>",
     "How two published trials become answers: one universal model, one set of defined metrics, two ways to read them.",
     "The platform: landing, the integration layer, the marts and the semantic layer."),
    ("ask.html", "Ask <mark>Sisu</mark>",
     "Sisu, this proof of concept's research agent, answers questions about the two trials in your own words. Every number comes from a query on the trials' defined metrics, the same ones the dashboard reads.",
     "Sisu's conversation."),
    ("release-answers.html", "EvidentAI v2026.12.1 Release <mark>Answers</mark>",
     "Twenty-four questions this release answers, each a prompt you can put to Sisu with the answer to expect. Each expected answer gives the date it was read and the environment, QA, the copy of the data this site reads.",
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
# no Pilot text is committed (design D-6). The Release Answers' words record: knowledge 130, item 975.
SOURCES = pathlib.Path(os.environ.get("PILOT_COPIES", pathlib.Path.home() / ".cache/signant-site/pilot"))


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


def release_answers():
    """The Release Answers page: the words record's consumer text in the site's look; each prompt opens in Ask Sisu."""
    text = (SOURCES / "k130ki975.md").read_text()
    text = text[text.index("\n---\n") + 5:text.index("Provenance, outside the consumer text")]
    sections = {m.group(1): m.group(2).strip() for m in re.finditer(r"^#{2,3} (.+?)\n(.*?)(?=^#{2,3} |\Z)", text, re.S | re.M)}
    terms = text[:text.index("## ")].strip()
    prompts = re.findall(r'^(\d+)\. "(.+?)"\n\s+(Expected, [^:]+:) (.+)$', sections["Prompts you can run"], re.M)
    heads = dict(re.findall(r'^(\d+)\. \*\*.+?\*\* (.+)$', sections["Questions this release answers"], re.M))
    assert len(prompts) == 24, len(prompts)
    cards = "".join(
        f'<div class="ra-card"><p class="ra-q"><span class="ra-n">{n}</span>{html.escape(q)}</p>'
        f'<p class="ra-h">{html.escape(heads.get(n, ""))}</p>'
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
           ".ra-h{margin:0 0 8px;font-size:17px;font-weight:600;color:var(--ink)}.ra-a{margin:0 0 12px;font-size:15.5px;line-height:1.55;flex:1;color:var(--muted)}.ra-a b{font-weight:600;color:var(--muted)}"
           ".ra-ask{align-self:flex-start;font-family:Roboto,sans-serif;font-weight:700;font-size:13px;letter-spacing:.4px;text-transform:uppercase;"
           "background:var(--black);color:var(--mint);text-decoration:none;border-radius:50px;padding:8px 16px}"
           ".ra-sect h2{margin-top:40px}</style>")
    return (css + f'<div class="ra-intro"><p>{inline(sections["For Signant Health"])}</p>' + "".join(f"<p>{inline(x)}</p>" for x in terms.split("\n\n") if x.strip()) + '</div>'
            f'<h2>Prompts you can run</h2><div class="ra-grid">{cards}</div>'
            f'<div class="ra-sect"><h2>What you should know</h2>{bullets(sections["What you should know"])}'
            f'<h2>Technical section</h2>{bullets(sections["Technical section"])}'
            f'<h2>Verification</h2>{bullets(sections["Verification"])}</div>')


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


# The dashboard: the Hex app "Signant trial dashboard", shared to anyone with the link, App only; framed as the reference's
# (k111ki802, design D-9), 960 wide in a full-width wrapper. Its address ends in latest, so republishing reaches the site.
HEX_APP = "https://app.hex.tech/01a24dac-5ea1-702e-ac15-6ee502f7c30b/app/01a24dcd-8940-72a9-99b5-c236d1dea083/latest?embedded=true"
HOME = ('<style>.home-intro{max-width:70ch;margin:0 0 20px}.hex-embed{width:100%}'
        '.hex-embed iframe{display:block;width:100%;max-width:960px;height:2700px;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow);background:#fff}'
        '.next{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin:28px 0 0}.next h3{margin:0 0 6px}.next p{margin:0 0 12px;font-size:16px}</style>'
        '<p class="home-intro">The trials come from ImmPort, the public immunology data repository: a skin patch for peanut allergy, and a drug for Sjögren\'s syndrome. '
        'Both are integrated once into one universal data model, in which a subject, a visit or a test means the same thing in every trial. '
        'Each figure is then defined once, as a metric, and both the dashboard below and Sisu read only those metrics, so they always agree. '
        'The dashboard has three views, Did it work?, Who responds? and Running the trials, a switch between the two trials, and every bar opens on the people behind it.</p>'
        '<div class="next"><a class="brand-card" href="ask.html"><h3>Ask Sisu</h3><p>Put your own question to the trials, in your own words.</p><span class="brand-btn">Ask Sisu</span></a>'
        '<a class="brand-card" href="release-answers.html"><h3>Release Answers</h3><p>Twenty-four questions this release answers, each a prompt with its expected answer.</p><span class="brand-btn mint">Read them</span></a></div>'
        f'<h2 style="margin-top:40px">The dashboard</h2><div class="hex-embed"><iframe title="Signant trial dashboard, a Hex app" src="{HEX_APP}" loading="lazy"></iframe></div>')


def platform():
    """The Platform: DV Digest's "From source to agent" in form (knowledge 35 item 354): one flow, each layer with its one job,
    today and next marked, tap to enlarge."""
    cols = [  # each column one step of the flow; each box: (title, its one job, next?)
        [("Peanut allergy trial", "ImmPort, as published", False), ("Sjögren's syndrome trial", "ImmPort, as published", False),
         ("A third source", "such as a trial's eCOA data", True)],
        [("Landing and staging", "what ImmPort sends, as it arrives", False)],
        [("Storage", "keyed, with history", False)],
        [("The Clinical UDM", "every trial integrated once, 30 tables", False)],
        [("The mart", "20 metric and dimension tables", False)],
        [("Defined metrics", "57 metrics, 26 saved questions", False)],
        [("Sisu", "the research agent", False), ("The dashboard", "the same metrics, shown", False),
         ("You", "in your own words", False), ("Any BI tool", "the same metrics, through a connector", True)],
    ]
    W, H, bw, gapx = 958, 520, 118, 20

    def wrap(text, width):
        words, lines, line = text.split(), [], ""
        for w in words:
            if len(line + " " + w) > width and line:
                lines.append(line); line = w
            else:
                line = (line + " " + w).strip()
        return lines + [line]

    out, centers = [], []
    for c, boxes in enumerate(cols):
        x = c * (bw + gapx) + 4
        sizes = []
        for t, line, nxt in boxes:
            tl, sl = wrap(t, 14), wrap(line, 19)
            sizes.append((tl, sl, 18 + 17 * len(tl) + 15 * len(sl) + 8))
        gap = (H - sum(h for *_, h in sizes)) / (len(boxes) + 1)
        y, cs = gap, []
        for (t, line, nxt), (tl, sl, h) in zip(boxes, sizes):
            dash = ' stroke-dasharray="6 5"' if nxt else ""
            udm = t == "The Clinical UDM"
            fill, ink = ("#1A1A1A", "#ffffff") if udm else (("#ffffff", "#1A1A1A") if nxt else ("#e9fdfc", "#1A1A1A"))
            g = [f'<rect x="{x}" y="{y:.0f}" width="{bw}" height="{h}" rx="12" fill="{fill}" stroke="#0b7d93" stroke-width="1.8"{dash}/>']
            ty = y + 22
            for l in tl:
                g.append(f'<text x="{x+bw/2}" y="{ty:.0f}" text-anchor="middle" font-family="Figtree,sans-serif" font-weight="700" font-size="14" fill="{ink}">{html.escape(l)}</text>'); ty += 17
            ty += 2
            for l in sl:
                g.append(f'<text x="{x+bw/2}" y="{ty:.0f}" text-anchor="middle" font-family="Source Sans 3,sans-serif" font-size="12.5" fill="{ink}" opacity=".85">{html.escape(l)}</text>'); ty += 15
            if nxt:
                g.append(f'<text x="{x+bw-8}" y="{y-5:.0f}" text-anchor="end" font-family="Roboto,sans-serif" font-weight="700" font-size="10" fill="#0b7d93" letter-spacing=".5">NEXT</text>')
            out.append("".join(g)); cs.append((x, y + h / 2)); y += h + gap
        centers.append(cs)
    lines = []
    for a_, b_ in zip(centers, centers[1:]):
        for (xa, ya) in a_:
            for (xb, yb) in b_:
                lines.append(f'<path d="M{xa+bw} {ya:.0f} C{xa+bw+12} {ya:.0f} {xb-12} {yb:.0f} {xb} {yb:.0f}" fill="none" stroke="#9fd3dc" stroke-width="1.6"/>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="From the trials as published to the answers: each layer and its one job">'
           + "".join(lines) + "".join(out) + "</svg>")
    layers = [
        ("Landing and staging", "Each trial's files, as ImmPort publishes them, loaded as they arrive and typed, each row given its key and a fingerprint that tells an unchanged row from a changed one."),
        ("Storage", "Every row kept with its history, so any answer can be traced back to the release it came from."),
        ("The Clinical UDM", "The integration layer: a universal data model in which a subject, a site, an arm, a visit, a test and its findings mean the same thing in every trial. A new trial is mapped into it once; nothing downstream changes."),
        ("The mart and its defined metrics", "Tables with one row per subject, per test or per finding, as each question needs, and the metrics defined over them, each with its definition in plain words. The dashboard and Sisu read only these metrics."),
        ("Sisu and the dashboard", "Two consumers of one set of metrics: the dashboard shows them, Sisu answers questions with them, and both give the same figure for the same question."),
    ]
    rows = "".join(f'<div class="brand-card"><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p></div>' for t, d in layers)
    return ('<style>.pf-intro{max-width:70ch;margin:0 0 20px}.pf-fig{display:block;background:#fff;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow);padding:12px;margin:0 0 6px}'
            '.pf-hint{font-size:14px;color:var(--muted);margin:0 0 32px}.pf-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}'
            '.pf-grid h3{margin:0 0 6px;font-size:19px}.pf-grid p{margin:0;font-size:16px}.pf-test{margin:32px 0 0;max-width:70ch}</style>'
            '<p class="pf-intro">From the trials as ImmPort publishes them to the answers you read. Each step below has one job, and each is built and tested on every release; '
            'the Clinical UDM is our universal data model for clinical trials, and the dashed boxes are what comes next.</p>'
            f'<a class="pf-fig" href="platform-flow.svg" target="_blank" rel="noopener">{svg}</a><p class="pf-hint">Tap the picture to open it full size.</p>'
            f'<div class="pf-grid">{rows}</div>'
            '<p class="pf-test">Every build is tested in seven layers: the database\'s own keys and rules; tests of each step of the code; checks that the data obeys the '
            'trials\' own logic; watches for unexpected change; each figure reconciled against its source; and last, the metrics as the '
            'dashboard and Sisu read them. The designs, test plans and guides behind each layer are on the <a href="documents.html">Documents</a> page.</p>',
            svg)


def page(env, name, title, lead, soon):
    text = html.unescape(title.replace("<mark>", "").replace("</mark>", ""))
    body = f'<div class="soon">{html.escape(soon)} Coming next.</div>'
    heading = f"<h1>{title}</h1>"
    if name == "index.html":
        body = HOME
    if name == "platform.html":
        body = platform()[0]
    if name == "business.html":
        body = ('<p class="lead-in">Who takes part in a clinical trial, what happens inside one, and where Signant Health and the trial\'s data fit. '
                'Tap any box for a short definition and the universal data model concept it maps to; filled boxes open a level down, and boxes marked in this POC, short for this proof of concept, are held in its data and name the tables that hold them.</p>'
                '<iframe class="trial-map" src="trial-map.html?v=' + hashlib.sha256(trial_map().encode()).hexdigest()[:10] + '" title="The clinical trial world, one level at a time" loading="lazy"></iframe>'
                '<style>.lead-in{max-width:70ch;margin:0 0 20px}.trial-map{width:100%;height:860px;border:1px solid var(--mint);border-radius:10px;box-shadow:var(--shadow)}'
                '@media(max-width:760px){.trial-map{height:1400px}}</style>')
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
<title>{html.escape(text)} · EvidentAI, a Signant proof of concept</title>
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
    (out / "trial-map.html").write_text(trial_map())
    (out / "platform-flow.svg").write_text(platform()[1].replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1))
    for name, title, lead, soon in PAGES:
        (out / name).write_text(page(env, name, title, lead, soon))
    return [name for name, *_ in PAGES]


if __name__ == "__main__":
    env, out = environment(sys.argv)
    print("\n".join(build(env, out)))
