#!/usr/bin/env python3
"""Build GALLERY.md from styles/library.json: preview, credit, link and prompt for every style.

    python scripts/build-gallery.py          # write GALLERY.md
    python scripts/build-gallery.py --check  # fail if a ready style lacks a preview, prompt or credit, or the page is out of date
"""
import json, pathlib, sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = [("effect", "Effects for talking videos"), ("edit-style", "Whole-video editing styles"), ("caption", "Caption styles"),
         ("explainer", "Animated explainers"), ("promo", "Promo videos"), ("logo-intro", "Logo intros"), ("logo-concept", "Logo concepts"), ("carousel", "Carousels"), ("poster", "Posters"), ("thumbnail", "Thumbnails"), ("social-set", "Matching sets: thumbnail, post, poster and carousel"), ("ad", "Ads and social posts")]


def previews(sid):
    """The moving preview first, then one still beside it (two stills when nothing moves)."""
    show = ROOT / "showcase"
    live = show / f"{sid}-live.webp"
    still = sorted(p for p in show.glob(f"{sid}-[0-9].*") if p.suffix in (".jpg", ".png", ".gif", ".webp"))
    return [live, still[0] if sid.startswith("set-") else still[-1]] if live.exists() and still else still


def row(pics, name):
    """Give the pictures the same height side by side."""
    shape = [w / h for w, h in (Image.open(p).size for p in pics)]
    width = [round(96 * r / sum(shape)) for r in shape] if len(pics) > 1 else [36]
    return " ".join(f'<img src="showcase/{p.name}" width="{w}%" alt="{name} {"moving preview" if p.stem.endswith("-live") else f"preview {i}"}">' for i, (p, w) in enumerate(zip(pics, width), 1))


def main():
    lib = json.loads((ROOT / "styles" / "library.json").read_text(encoding="utf-8"))["styles"]
    src = {s["id"]: s for s in json.loads((ROOT / "sources" / "index.json").read_text(encoding="utf-8"))["sources"]}
    bad, ids = [], [s["id"] for s in lib]
    bad += [f"{i}: listed twice" for i in set(ids) if ids.count(i) > 1]
    known = {k for k, _ in KINDS}
    out = ["# Gallery", "", "Every style this skill can make: what it looks like in motion, the prompt to use and who the idea came from.",
           "This repo rendered the pictures unless the credit line says otherwise. Replace the words in [brackets] with your own.", ""]
    for kind, title in KINDS:
        group = [s for s in lib if s["kind"] == kind and s["ready"]]
        if not group:
            continue
        out += [f"## {title}", ""]
        for s in group:
            pics, credit = previews(s["id"]), src.get(s["source"])
            if not pics: bad.append(f"{s['id']}: no preview picture in showcase/")
            if not s.get("prompt"): bad.append(f"{s['id']}: no prompt")
            if not credit or not credit.get("credit"): bad.append(f"{s['id']}: source {s['source']} has no credit"); continue
            link = f"[{credit['credit']}]({credit['url']})" if credit.get("url") else credit["credit"]
            out += [f"### {s['name']}", "", row(pics, s["name"]), "",
                    s["look"], "", f"**Good for:** {', '.join(s['suits'])}. **Sizes:** {', '.join(s['formats'])}.", "",
                    "```text", s["prompt"], "```", "", f"**Credit:** {link} ({s['source']})" + (f". {s['credit_note']}" if s.get("credit_note") else ""), ""]
    bad += [f"{s['id']}: unknown kind {s['kind']}" for s in lib if s["kind"] not in known]
    page, f = "\n".join(out).rstrip() + "\n", ROOT / "GALLERY.md"
    if "--check" in sys.argv:
        if not f.exists() or f.read_text(encoding="utf-8") != page: bad.append("GALLERY.md is out of date, run scripts/build-gallery.py")
    else:
        f.write_text(page, encoding="utf-8", newline="\n")
    print(*bad, sep="\n") if bad else print(f"gallery ok: {sum(s['ready'] for s in lib)} ready styles")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
