#!/usr/bin/env python3
"""Build GALLERY.md from styles/library.json: preview, credit, link and prompt for every style.

    python scripts/build-gallery.py          # write GALLERY.md and the numbers at the top of README.md
    python scripts/build-gallery.py --check  # fail if a ready style lacks a preview, prompt or credit, or the page is out of date
"""
import html, json, pathlib, re, subprocess, sys, textwrap

from numbers_panel import THEMES, panel

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = [("promo", "Promo videos"), ("brand-pack", "Brand packs from a link"), ("effect", "Effects for talking videos"), ("edit-style", "Whole-video editing styles"), ("caption", "Caption styles"),
         ("move", "Camera and motion moves"), ("capture", "Screen recording and screenshots"), ("screenshot", "Screenshots, presented"), ("app-screen", "Popular app screens"), ("wa-message", "WhatsApp business messages and Flows"), ("business-app", "Business software: hotels, sales, billing and more"), ("deck", "Presentations"), ("explainer", "Animated explainers"), ("logo-intro", "Logo intros"), ("logo-concept", "Logo concepts"), ("carousel", "Carousels"), ("poster", "Posters"), ("thumbnail", "Thumbnails"), ("social-set", "Matching sets: thumbnail, post, poster and carousel"), ("ad", "Ads and social posts")]

MARK = ("<!-- numbers: written by scripts/build-gallery.py -->", "<!-- end of numbers -->")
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


def anchor(title):
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")


PANEL = [("Promo videos and edits", {"promo", "edit-style"}), ("Camera and motion moves", {"move"}), ("Screens and recordings", {"capture", "screenshot", "brand-pack"}), ("App screens", {"app-screen"}), ("WhatsApp messages", {"wa-message"}), ("Business software", {"business-app"}), ("Presentations", {"deck"}), ("Animated explainers", {"explainer"}),
         ("Logo designs and intros", {"logo-intro", "logo-concept"}), ("Talking video looks", {"effect", "caption"}), ("Social sets", {"social-set"}), ("Carousels and ads", {"carousel", "thumbnail", "ad"}), ("Posters", {"poster"})]
FEWEST = 10                       # a line on the README panel needs at least this many designs


def shipped():
    """Paths that are in the repo. Files only on this computer are not counted, so the page matches GitHub. Stage new files first."""
    r = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.splitlines() if r.returncode == 0 and r.stdout else [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()]


def links():
    """Every different outside page or repo this repo points to in its guides and source list."""
    files = [ROOT / "README.md", ROOT / "sources/index.json", *(ROOT / "docs").glob("*.md"), *(ROOT / "skills").glob("*/SKILL.md"), *(ROOT / "skills").glob("*/references/*.md")]
    found = {u.rstrip("/.,").split("#")[0].lower() for f in files for u in re.findall(r"https?://[^\s\"'<>)\]`]+", f.read_text(encoding="utf-8"))}
    return {u for u in found if "." in u.split("/")[2] and not re.search(r"localhost|127\.0|example\.|w3\.org|yoursite|\{|\$|…", u)}


def numbers(lib, src):
    """The panel at the top of README.md, counted from the files so it is never out of date. Returns the text and the pictures."""
    files = shipped(); ready = [s for s in lib if s["ready"]]; per = [(t, sum(s["kind"] in k for s in ready)) for t, k in PANEL]
    holiday = len(set(re.findall(r"\b(?:xmas|ny|cny|val)-[a-z0-9-]+", (ROOT / "skills/poster-generator/references/festivals/index.md").read_text(encoding="utf-8"))))
    per = [(t, n) for t, n in per if n] + [("Holiday posters", holiday)]; total = len(ready) + holiday
    stats = [(len(per), "categories"), (sum(bool(re.fullmatch(r"skills/[^/]+/SKILL\.md", f)) for f in files), "skills"), (sum(s["kind"] == "social-set" for s in ready), "business types"),
             (sum((ROOT / "showcase" / f"{s['id']}-live.webp").exists() for s in ready), "moving previews"), (len(src), "credited sources"),
             (len(links()), "linked resources"), (len({re.sub(r"[^a-z]", "", re.split(r"-\d|-latin|-var|\.", f.split("/")[-1].lower())[0]) for f in files if f.endswith((".woff2", ".ttf", ".otf"))}), "bundled fonts"), ("Any", "ratio or size")]
    apps = ROOT / "skills/app-screens/references/apps.json"
    if "skills/app-screens/references/apps.json" in files: stats[7] = (sum(map(len, json.loads(apps.read_text(encoding="utf-8"))["apps"].values())), "app guides")
    thin = [t for t, n in per if n < FEWEST]; assert not thin, f"too few designs to show on the panel: {thin}"
    pics = {f"docs/numbers-{t}.svg": panel(t, total, f"{len(ready)} with a preview and a prompt", stats, per) for t in THEMES}
    alt = f"{total} styles: " + ", ".join(f"{n} {t.lower()}" for t, n in per) + ". " + ", ".join(f"{n} {t}" for n, t in stats if n != "Any")
    return (f'{MARK[0]}\n<a href="GALLERY.md"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/numbers-dark.svg">'
            f'<img src="docs/numbers-light.svg" width="100%" alt="{alt}"></picture></a>\n\n**[See every style moving](GALLERY.md)**\n{MARK[1]}'), pics


def main():
    lib = json.loads((ROOT / "styles" / "library.json").read_text(encoding="utf-8"))["styles"]
    src = {s["id"]: s for s in json.loads((ROOT / "sources" / "index.json").read_text(encoding="utf-8"))["sources"]}
    bad, ids = [], [s["id"] for s in lib]
    bad += [f"{i}: listed twice" for i in set(ids) if ids.count(i) > 1]
    known = {k for k, _ in KINDS}
    out = ["# Gallery", "", "Every style this skill can make: what it looks like in motion, the prompt to use and who the idea came from.",
           "This repo rendered the pictures unless the credit line says otherwise. Click a picture to see it large. Open *Copy the prompt*, press the copy button and replace the words in [brackets].", "",
           "**Jump to:** " + " · ".join(f"[{t}](#{anchor(t)})" for k, t in KINDS if any(s["kind"] == k and s["ready"] for s in lib)), ""]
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
    readme = ROOT / "README.md"; text = readme.read_text(encoding="utf-8"); block, pics = numbers(lib, src); a, b = (text.find(m) for m in MARK)
    if a < 0 or b < a: bad.append("README.md has lost the markers around its numbers"); fresh = text
    else: fresh = text[:a] + block + text[b + len(MARK[1]):]
    if "--check" in sys.argv:
        if fresh != text or any(not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != v for p, v in pics.items()): bad.append("the numbers in README.md are out of date, run scripts/build-gallery.py")
        if not f.exists() or f.read_text(encoding="utf-8") != page: bad.append("GALLERY.md is out of date, run scripts/build-gallery.py")
    else:
        f.write_text(page, encoding="utf-8", newline="\n"); readme.write_text(fresh, encoding="utf-8", newline="\n")
        for p, v in pics.items(): (ROOT / p).write_text(v, encoding="utf-8", newline="\n")
    print(*bad, sep="\n") if bad else print(f"gallery ok: {sum(s['ready'] for s in lib)} ready styles")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
