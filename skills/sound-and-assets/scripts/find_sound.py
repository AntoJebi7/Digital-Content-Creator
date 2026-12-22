#!/usr/bin/env python3
"""Finds sounds and music that need no credit, and keeps a licence record.

  python find_sound.py whoosh                       look in the built-in library, then online
  python find_sound.py "soft piano" --music         music only
  python find_sound.py whoosh --get 2 --out audio/  download result 2 and write audio/licences.csv
  python find_sound.py --list                       every built-in sound

Online search uses Openverse, which covers Freesound, Jamendo and Wikimedia Commons. Only CC0 results are shown.
No account and no key. Needs Python 3.10 or newer."""
import argparse, csv, datetime, json, pathlib, re, shutil, sys, urllib.parse, urllib.request
LIB = pathlib.Path(__file__).resolve().parent.parent / "library"
GROUPS = {"ambience": "birds fire murmur night rain room-tone sea wind hum", "music": "bright calm pulse tense", "effect": ""}
WORDS = {"whoosh": "swoosh swipe slide move fly", "riser": "build rise tension", "impact": "hit boom slam thud logo", "pop": "bubble appear", "click": "tap button mouse press", "tick": "counter step clock", "typing": "keyboard keys type", "success": "done win correct complete", "error": "wrong fail", "notification": "message alert ping", "chime": "sparkle magic", "shutter": "camera photo", "page-turn": "paper book", "calm": "soft gentle piano relax", "bright": "happy upbeat light", "pulse": "tech modern drive", "tense": "dark drama suspense", "room-tone": "office quiet silence", "murmur": "crowd restaurant people cafe", "sea": "beach ocean waves", "night": "crickets"}
UA = {"User-Agent": "sound-finder/1.0"}

def group(n): return next((g for g, w in GROUPS.items() if n in w.split()), "effect")
def built_in(q, music):
    ask = set(re.findall(r"[a-z]+", q.lower())); out = []
    for f in sorted(LIB.glob("*.m4a")):
        g = group(f.stem)
        if music and g != "music": continue
        if ask & (set(f.stem.split("-")) | set(WORDS.get(f.stem, "").split()) | {g}): out.append({"title": f.stem, "by": "Constructive, foley", "licence": "CC0 1.0", "page": "https://github.com/constructive-io/media-engine-library-foley", "file": str(f), "where": "built in"})
    return out
def online(q, music, n):
    p = {"q": q, "license": "cc0", "page_size": min(20, n * 2)}
    if music: p["page_size"] = 20
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode(p), headers=UA), timeout=25) as r: d = json.load(r)
    except Exception as e:
        print(f"Online search did not work ({e}). Use the built-in sounds or a site from references/sources.md.", file=sys.stderr); return []
    return [{"title": r["title"], "by": r.get("creator") or "unknown", "licence": "CC0 1.0", "page": r["foreign_landing_url"], "file": r["url"], "where": r["source"], "s": (r.get("duration") or 0) / 1000} for r in d.get("results", []) if r.get("license") == "cc0" and (not music or (r.get("duration") or 0) > 12000)][:n]
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", nargs="?"); a.add_argument("--music", action="store_true"); a.add_argument("--max", type=int, default=8); a.add_argument("--get", type=int); a.add_argument("--out", default="audio"); a.add_argument("--list", action="store_true"); a.add_argument("--offline", action="store_true")
    o = a.parse_args()
    if o.list: [print(f"{group(f.stem):9} {f.stem}") for f in sorted(LIB.glob("*.m4a"), key=lambda f: (group(f.stem), f.stem))]; return
    if not o.what: a.error("say what you need, for example: whoosh")
    found = built_in(o.what, o.music); found += [] if o.offline else online(o.what, o.music, max(1, o.max - len(found)))
    if not found: sys.exit("Nothing found. Try one plain word, such as whoosh, click, rain or piano.")
    if o.get is None:
        for i, r in enumerate(found, 1): print(f"{i:2} {r['title'][:46]:46} {('%.1f s' % r['s']) if r.get('s') else '':>8}  {r['where']:10} {r['page']}")
        print("Listen first, then add --get NUMBER."); return
    if not 1 <= o.get <= len(found): sys.exit("There is no result with that number.")
    r = found[o.get - 1]; out = pathlib.Path(o.out); out.mkdir(parents=True, exist_ok=True); ext = pathlib.Path(urllib.parse.urlparse(r["file"]).path).suffix.lower() if r["where"] != "built in" else ".m4a"
    if ext not in (".mp3", ".wav", ".ogg", ".oga", ".flac", ".m4a", ".aac", ".opus"): ext = ".mp3"
    to = out / ((re.sub(r"[^a-z0-9]+", "-", r["title"].lower()).strip("-")[:50] or "sound") + ext)
    if r["where"] == "built in": shutil.copyfile(r["file"], to)
    else:
        with urllib.request.urlopen(urllib.request.Request(r["file"], headers=UA), timeout=60) as q: data = q.read(60_000_000)
        to.write_bytes(data)
    log = out / "licences.csv"; new = not log.exists()
    with log.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["file", "title", "by", "licence", "page", "date"])
        w.writerow([to.name, r["title"], r["by"], r["licence"], r["page"], datetime.date.today().isoformat()])
    print(to)
main()
