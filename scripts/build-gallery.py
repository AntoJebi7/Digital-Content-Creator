#!/usr/bin/env python3
"""Build GALLERY.md from styles/library.json: preview, credit, link and prompt for every style.

    python scripts/build-gallery.py          # write GALLERY.md
    python scripts/build-gallery.py --check  # fail if a ready style lacks a preview, prompt or credit, or the page is out of date
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = [("effect", "Effects for talking videos"), ("edit-style", "Whole-video editing styles"), ("caption", "Caption styles"),
         ("explainer", "Animated explainers"), ("promo", "Promo videos"), ("logo-intro", "Logo intros"), ("logo-concept", "Logo concepts"), ("carousel", "Carousels"), ("poster", "Posters"), ("thumbnail", "Thumbnails"), ("ad", "Ads and social posts")]


def previews(sid):
    return sorted(p for p in (ROOT / "showcase").glob(f"{sid}-[0-9].*") if p.suffix in (".jpg", ".png", ".gif", ".webp"))


def main():
    lib = json.loads((ROOT / "styles" / "library.json").read_text(encoding="utf-8"))["styles"]
    src = {s["id"]: s for s in json.loads((ROOT / "sources" / "index.json").read_text(encoding="utf-8"))["sources"]}
    bad, ids = [], [s["id"] for s in lib]
    bad += [f"{i}: listed twice" for i in set(ids) if ids.count(i) > 1]
    known = {k for k, _ in KINDS}
    out = ["# Gallery", "", "Every style this skill can make: what it looks like, the prompt to use and who the idea came from.",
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
            out += [f"### {s['name']}", "", " ".join(f'<img src="showcase/{p.name}" width="{48 if len(pics) > 1 else 36}%" alt="{s["name"]} preview {i}">' for i, p in enumerate(pics, 1)), "",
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
