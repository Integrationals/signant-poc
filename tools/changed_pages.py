#!/usr/bin/env python3
"""The pages a publish would change on its site, and their approval (WE-2390 design D-2).
    python3 tools/changed_pages.py BUILT SERVED [HASH]
BUILT is the build's output folder; SERVED a clone of the site's hosting repository. The pages compared are the ones
tools/publish.sh copies: the top-level *.html, favicon.svg and model/; every file the served repository holds counts,
except what publish.sh keeps (.git, CNAME, .nojekyll).
Prints one line per changed page, "changed", "new" or "gone" and its path, sorted by path, then the list's SHA-256.
Exits 0 when nothing changed or HASH is that SHA-256; otherwise 3, and the publisher publishes nothing (guide G-1, G-2)."""
import hashlib, pathlib, sys

KEPT = {".git", "CNAME", ".nojekyll"}   # what publish.sh leaves in the served repository


def built_pages(root):
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file() and (
        (p.parent == root and (p.suffix == ".html" or p.name == "favicon.svg")) or p.relative_to(root).parts[0] == "model")}


def served_pages(root):
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*")
            if p.is_file() and p.relative_to(root).parts[0] not in KEPT}


def changed(built, served):
    b, s = built_pages(pathlib.Path(built)), served_pages(pathlib.Path(served))
    lines = [f"new {n}" for n in b if n not in s] + [f"gone {n}" for n in s if n not in b]
    lines += [f"changed {n}" for n in b if n in s and b[n].read_bytes() != s[n].read_bytes()]
    return sorted(lines, key=lambda line: line.split(" ", 1)[1])


def main(argv):
    if len(argv) not in (3, 4):
        sys.exit("usage: changed_pages.py BUILT SERVED [HASH]")
    lines = changed(argv[1], argv[2])
    if not lines:
        print("no changed page")
        return 0
    digest = hashlib.sha256("\n".join(lines).encode()).hexdigest()
    print("\n".join(lines) + f"\nsha256 {digest}")
    approval = argv[3] if len(argv) > 3 else ""
    if approval == digest:
        return 0
    print("changed_pages.py: " + ("the approval does not match this list" if approval else f"approve this list with --approve {digest}"),
          file=sys.stderr)
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv))
