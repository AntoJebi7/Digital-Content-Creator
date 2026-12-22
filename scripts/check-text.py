#!/usr/bin/env python3
"""Find text that breaks docs/brand-and-type.md: curvy fonts, long dashes, a comma before and/or/but, hype words.

    python scripts/check-text.py             # this repo: README, GALLERY, docs, the style list and every style's code
    python scripts/check-text.py my-video/   # a project: its scripts, captions and page text
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CURVY = r"Caveat|Pacifico|Lobster|Dancing Script|Great Vibes|Satisfy|Sacramento|Kalam|Patrick Hand|Indie Flower|Shadows Into Light|Permanent Marker|Amatic|Brush Script|Comic (?:Sans|Neue)|Segoe (?:Print|Script)|Ink Free|Bradley Hand|Marker Felt|Chalkboard|Zapfino|Homemade Apple|\bcursive\b"
HYPE = r"\b(?:unlock|elevate|seamless(?:ly)?|supercharge|revolutioni[sz]e|game[- ]chang(?:er|ing)|next[- ]level)\b"
TEXT = [("long dash", "[\u2013\u2014]"), ("comma before and/or/but", r", (?:and|or|but)\b"), ("hype word", HYPE)]
STRING = re.compile(r"""'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`""")
SKIP = {"node_modules", ".git", "private", "notes", "renders", "frames"}


def words(path):
    """(line number, text a viewer or reader can see)"""
    for n, line in enumerate(path.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        if path.suffix in (".js", ".mjs", ".py", ".json"):
            code = re.sub(r"(^|\s)//.*$", "", line)
            for m in STRING.finditer(code):
                yield n, next(g for g in m.groups() if g is not None)
        elif path.suffix == ".html":
            yield n, re.sub(r"<!--.*?-->|<[^>]+>", " ", line)
        else:
            yield n, line


def main():
    own, bad = len(sys.argv) < 2, []
    base = ROOT if own else pathlib.Path(sys.argv[1]).resolve()
    ext = {".js", ".html", ".css", ".json", ".md", ".txt", ".srt", ".vtt", ".ass"}
    files = [p for p in base.rglob("*") if p.suffix in ext and not SKIP & set(p.relative_to(base).parts)] if base.is_dir() else [base]
    rule = ROOT / "docs" / "brand-and-type.md"
    # lists of every known font; the brand skill refuses to pick the curvy ones (precheck.py: type.curvy)
    catalogues = {ROOT / "skills" / "brand-identity" / "assets" / "fonts" / "catalog.json",
                  ROOT / "skills" / "anti-slop" / "examples" / "early-loaf-ad" / "before.html"}  # bad on purpose
    readable = {ROOT / "README.md", ROOT / "GALLERY.md", ROOT / "styles" / "library.json"}
    for p in files:
        name = p.relative_to(base) if base.is_dir() else p.name
        if p == rule or p in catalogues: continue
        code = p.suffix in (".js", ".html", ".css", ".json", ".ass")
        if code:
            for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
                m = re.search(CURVY, line)
                if m: bad.append(f"{name}:{n}: curvy font: {m[0]}")
        if own and p not in readable: continue   # in this repo, wording is checked where people read it
        if not own and p.name in ("package.json", "package-lock.json", "index.html") and (base / "src").exists(): continue
        for n, text in words(p):
            for why, rx in TEXT:
                m = re.search(rx, text, re.I)
                if m: bad.append(f"{name}:{n}: {why}: ...{text[max(0, m.start() - 30):m.end() + 20].strip()}...")
    print(*bad, sep="\n") if bad else print(f"text ok: {len(files)} files checked")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
