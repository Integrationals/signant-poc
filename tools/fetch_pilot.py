#!/usr/bin/env python3
"""Fetch the Pilot items the build reads into the folder build.py reads them from (WE-2361, the site to QA).

Each copy is the item's text under one header line, the one build.py's render() reads:
    <!-- Pilot knowledge K item I, version YYYY-MM-DD HH:MM: title -->
The version is the item's last update, in UTC, so each document page says how current it is.

The reader is a command that takes `select pilot.item_get(N)` on standard input and prints its JSON, as the agent
workstation's pgq.sh does; set PILOT_READER to use another. PILOT_COPIES names the folder, as for build.py.
    python3 tools/fetch_pilot.py
"""
import json, os, pathlib, shlex, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build import PILOT_ITEMS, SOURCES  # noqa: E402

AGENTIC = pathlib.Path(os.environ.get("AGENTIC", pathlib.Path.home() / "agentic"))
DEFAULT_READER = f"{AGENTIC}/infra/workstation/run_in.sh production {AGENTIC}/infra/workstation/neon/pgq.sh"


def read(item):
    command = shlex.split(os.environ.get("PILOT_READER", DEFAULT_READER))
    cwd = AGENTIC if "PILOT_READER" not in os.environ else None
    out = subprocess.run(command, input=f"select pilot.item_get({item})", capture_output=True, text=True, cwd=cwd, check=True).stdout
    found = json.loads(out[out.index("{"):out.rindex("}") + 1])["item_get"]
    if not found.get("found"):
        sys.exit(f"fetch_pilot.py: item {item} not found in Pilot")
    return found


def main():
    SOURCES.mkdir(parents=True, exist_ok=True)
    for k, item in PILOT_ITEMS:
        found = read(item)
        version = found["date_updated"][:16].replace("T", " ")
        header = f"<!-- Pilot knowledge {k} item {item}, version {version}: {found['title']} -->"
        (SOURCES / f"k{k}ki{item}.md").write_text(header + "\n" + found["practice"])
    print(f"fetched {len(PILOT_ITEMS)} Pilot items into {SOURCES}")


if __name__ == "__main__":
    main()
