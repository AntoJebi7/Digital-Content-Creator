#!/usr/bin/env python3
"""Keep a product demo project tidy and say what is still missing.

  python project.py new    FOLDER --name "Product"      make the project folders and a brief to fill in
  python project.py sort   FOLDER                       move everything from inbox/ to the right folder, with clear names
  python project.py status FOLDER                       what is there, what is missing, what to ask the person
  python project.py draft  FOLDER                       write edit.json, a first scene order made from the files
"""
import argparse, json, pathlib, re, shutil, sys

FOLDERS = {"inbox": "drop anything here, then run sort", "raw/recordings": "screen recordings", "raw/screenshots": "screenshots",
           "raw/clips": "camera footage", "references": "videos and pictures whose look you like", "brand": "logo, fonts, brand.json",
           "audio": "voice.wav, music.mp3 and licence notes", "plans": "capture plans", "exports": "finished videos"}
IMG, VID, AUD, FONT = {".png", ".jpg", ".jpeg", ".webp"}, {".mp4", ".mov", ".webm", ".mkv", ".m4v"}, {".mp3", ".wav", ".m4a", ".flac", ".ogg"}, {".ttf", ".otf", ".woff2"}
SCREEN = re.compile(r"screen|record|capture|bandicam|obs|whatsapp video|simulator", re.I)
BRIEF = {"product": "", "what_it_does_in_one_sentence": "", "who_watches": "", "the_one_thing_to_show": "", "where_it_will_be_posted": "",
         "format": "16:9", "length_seconds": 30, "style": "", "voice": "none, captions only", "call_to_action": "", "must_not_show": ""}
BRAND = {"name": "", "ground": "#F7C948", "ink": "#17142B", "accent": "#F0532D", "font": "", "logo": "", "headline": "", "ending": "", "link": ""}


def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48] or "file"


def number(folder):
    return max([int(m[0]) for f in folder.iterdir() if (m := re.match(r"\d+", f.name))] or [0]) + 1


def new(root, name):
    for f, why in FOLDERS.items():
        (root / f).mkdir(parents=True, exist_ok=True)
    for path, data, key in ((root / "brief.json", BRIEF, "product"), (root / "brand/brand.json", BRAND, "name")):
        if not path.exists(): path.write_text(json.dumps({**data, key: name}, indent=1), encoding="utf-8")
    print(f"ready: {root}\n" + "\n".join(f"  {f + '/':18} {why}" for f, why in FOLDERS.items()))


def sort(root):
    moved = 0
    for f in sorted(p for p in (root / "inbox").rglob("*") if p.is_file()):
        e, n = f.suffix.lower(), f.name
        if re.search(r"logo|brand|icon", n, re.I) and (e in IMG or e == ".svg") or e in FONT: to, keep = "brand", True
        elif e in IMG: to, keep = "raw/screenshots", False
        elif e in VID: to, keep = ("raw/recordings" if SCREEN.search(n) else "raw/clips"), False
        elif e in AUD: to, keep = "audio", True
        else: print(f"  left in inbox (unknown type): {n}"); continue
        d = root / to; d.mkdir(parents=True, exist_ok=True)
        out = d / (slug(f.stem) + e if keep else f"{number(d):02d}-{slug(f.stem)}{e}")
        k = 2
        while out.exists(): out = d / f"{slug(f.stem)}-{k}{e}"; k += 1
        shutil.move(str(f), str(out)); moved += 1; print(f"  {n}  ->  {out.relative_to(root).as_posix()}")
    print(f"{moved} files sorted")


def files(root, sub, kinds): return sorted(f for f in (root / sub).glob("*") if f.suffix.lower() in kinds) if (root / sub).exists() else []


def status(root):
    if not (root / "brief.json").exists(): sys.exit("No brief.json here. Run: project.py new FOLDER --name NAME")
    brief, brand = (json.loads((root / p).read_text(encoding="utf-8")) for p in ("brief.json", "brand/brand.json"))
    rec, shots, clips = files(root, "raw/recordings", VID), files(root, "raw/screenshots", IMG), files(root, "raw/clips", VID)
    print(f"{len(rec)} recordings, {len(shots)} screenshots, {len(clips)} clips, {len(files(root, 'references', IMG | VID))} references, {len(files(root, 'audio', AUD))} sound files")
    ask = [f"brief: {k.replace('_', ' ')}" for k in ("what_it_does_in_one_sentence", "who_watches", "the_one_thing_to_show", "where_it_will_be_posted", "style", "call_to_action", "must_not_show") if not brief.get(k)]
    if not rec + shots + clips: ask.insert(0, "at least one recording or screenshot of the product")
    if not brand.get("logo"): ask.append("brand: logo file (the name is set in type without it)")
    for r in rec:
        if not r.with_suffix(".events.json").exists(): print(f"  note: {r.name} has no events file, so it plays without a drawn pointer. Add \"focus\" in edit.json to move the camera")
    left = [f for f in (root / "inbox").glob("*") if f.is_file()] if (root / "inbox").exists() else []
    if left: print(f"  {len(left)} files wait in inbox/. Run sort")
    print("Missing:\n" + "\n".join("  - " + a for a in ask) if ask else "Nothing is missing.")


def draft(root):
    out = root / "edit.json"
    if out.exists(): sys.exit("edit.json is already there. Edit it, or move it away first")
    brand = json.loads((root / "brand/brand.json").read_text(encoding="utf-8")); sc = [{"type": "title", "text": brand.get("headline") or brand["name"], "seconds": 1.8}]
    for f in files(root, "raw/recordings", VID): sc.append({"type": "recording", "file": f.relative_to(root).as_posix()})
    if len(sc) == 1:
        for f in files(root, "raw/screenshots", IMG): sc.append({"type": "shot", "file": f.relative_to(root).as_posix(), "seconds": 3, "say": "", "focus": [0.25, 0.25, 0.5, 0.5]})
    for f in files(root, "raw/clips", VID): sc.append({"type": "clip", "file": f.relative_to(root).as_posix(), "start": 0, "seconds": 3, "say": ""})
    sc.append({"type": "end", "text": brand.get("ending") or brand["name"], "link": brand.get("link", ""), "seconds": 2.4})
    out.write_text(json.dumps({"formats": ["16:9"], "scenes": sc}, indent=1, ensure_ascii=False), encoding="utf-8"); print(f"wrote {out} with {len(sc)} scenes")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("do", choices=["new", "sort", "status", "draft"]); a.add_argument("folder", type=pathlib.Path); a.add_argument("--name", default="")
    o = a.parse_args(); r = o.folder.resolve()
    if o.do == "new": new(r, o.name or r.name)
    else: {"sort": sort, "status": status, "draft": draft}[o.do](r)
