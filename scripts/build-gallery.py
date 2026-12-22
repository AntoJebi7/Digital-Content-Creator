#!/usr/bin/env python3
"""Build GALLERY.md from styles/library.json: preview, credit, link and prompt for every style.

    python scripts/build-gallery.py          # write GALLERY.md
    python scripts/build-gallery.py --check  # fail if a ready style lacks a preview, prompt or credit, or the page is out of date
"""
import html, json, pathlib, re, sys, textwrap

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = [("promo", "Promo videos"), ("brand-pack", "Brand packs from a link"), ("effect", "Effects for talking videos"), ("edit-style", "Whole-video editing styles"), ("caption", "Caption styles"),
         ("capture", "Screen recording and screenshots"), ("explainer", "Animated explainers"), ("logo-intro", "Logo intros"), ("logo-concept", "Logo concepts"), ("carousel", "Carousels"), ("poster", "Posters"), ("thumbnail", "Thumbnails"), ("social-set", "Matching sets: thumbnail, post, poster and carousel"), ("ad", "Ads and social posts")]

FOUR = {"poster"}                 # four cards in a row; every other kind gets three
PAIRS = {"social-set"}            # kinds where the second picture matters too


def previews(sid):
    """The moving preview first, then one still beside it (two stills when nothing moves)."""
    show = ROOT / "showcase"
    live = show / f"{sid}-live.webp"
    still = sorted(p for p in show.glob(f"{sid}-[0-9].*") if p.suffix in (".jpg", ".png", ".gif", ".webp"))
    return [live, still[0] if sid.startswith("set-") else still[-1]] if live.exists() and still else still


def card(s, pics, credit, share, chars):
    """One table cell: the moving preview (or the picture), the name, and the prompt behind a click."""
    link = f'<a href="{credit["url"]}">{html.escape(credit["credit"])}</a>' if credit.get("url") else html.escape(credit["credit"])
    note = f" {html.escape(s['credit_note'])}." if s.get("credit_note") else ""
    prompt = "\n".join(textwrap.wrap(s["prompt"], chars, break_long_words=False))
    return "\n".join([f'<td width="{share}%" valign="top">', "", f'<a href="showcase/{pics[0].name}"><img src="showcase/{pics[0].name}" width="100%" alt="{html.escape(s["name"])}"></a>'
                      + "".join(f'<br><a href="showcase/{q.name}"><img src="showcase/{q.name}" width="100%" alt="{html.escape(s["name"])}, second picture"></a>' for q in pics[1:2] if s["kind"] in PAIRS), "",
                      f"**{s['name']}**<br>{s['look']}", "", f"<details><summary>Copy the prompt</summary>", "", "```text", prompt, "```", "",
                      f"<b>Good for:</b> {html.escape(', '.join(s['suits']))}.<br><b>Sizes:</b> {', '.join(s['formats'])}.<br><b>Credit:</b> {link} ({s['source']}).{note}", "", "</details>", "", "</td>"])


def main():
    lib = json.loads((ROOT / "styles" / "library.json").read_text(encoding="utf-8"))["styles"]
    src = {s["id"]: s for s in json.loads((ROOT / "sources" / "index.json").read_text(encoding="utf-8"))["sources"]}
    bad, ids = [], [s["id"] for s in lib]
    bad += [f"{i}: listed twice" for i in set(ids) if ids.count(i) > 1]
    known = {k for k, _ in KINDS}
    out = ["# Gallery", "", "Every style this skill can make: what it looks like in motion, the prompt to use and who the idea came from.",
           "This repo rendered the pictures unless the credit line says otherwise. Click a picture to see it large. Open *Copy the prompt*, press the copy button and replace the words in [brackets].", "",
           "**Jump to:** " + " · ".join(f"[{t}](#{re.sub(r'[^a-z0-9 -]', '', t.lower()).replace(' ', '-')})" for k, t in KINDS if any(s["kind"] == k and s["ready"] for s in lib)), ""]
    for kind, title in KINDS:
        group = [s for s in lib if s["kind"] == kind and s["ready"]]
        if not group:
            continue
        n = 4 if kind in FOUR else 2 if len(group) == 2 else 3
        cells = []
        for s in group:
            pics, credit = previews(s["id"]), src.get(s["source"])
            if not pics: bad.append(f"{s['id']}: no preview picture in showcase/"); continue
            if not s.get("prompt"): bad.append(f"{s['id']}: no prompt"); continue
            if not credit or not credit.get("credit"): bad.append(f"{s['id']}: source {s['source']} has no credit"); continue
            cells.append(card(s, pics, credit, 100 // n, {4: 27, 3: 36, 2: 56}[n]))
        out += [f"## {title}", "", "<table>"]
        for i in range(0, len(cells), n):
            out += ["<tr>", *cells[i:i + n], "</tr>"]
        out += ["</table>", ""]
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
