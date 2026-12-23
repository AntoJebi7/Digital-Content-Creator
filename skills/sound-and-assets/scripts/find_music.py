#!/usr/bin/env python3
"""Finds a real, finished song by mood, genre, tempo and length, downloads it and writes the credit line.

  python find_music.py "dark driving" --bpm 100-130            search
  python find_music.py "piano" --genre classical --seconds 60-240
  python find_music.py "bright" --fps 60                       only tempos whose beats fall on whole frames
  python find_music.py "dark driving" --get 3 --out audio/     download number 3
  python find_music.py --picks --genre house                   only the 88 chosen by hand from their descriptions
  python find_music.py --words                                 the genres and moods to choose from
  add --no-credit for songs that need no credit, --json for a program

No account and no key. Searching works without internet. A song that needs a credit says so: put the line from
audio/credits.txt into the description of the video or into the film. Needs Python 3.10 or newer."""
import argparse, collections, csv, datetime, json, pathlib, re, shutil, sys, urllib.parse, urllib.request
HERE = pathlib.Path(__file__).resolve().parent; CAT = HERE.parent / "catalog"
ALIAS = {"happy": "bright bouncy uplifting", "sad": "somber calming", "epic": "epic intense action", "calm": "calming relaxed", "chill": "relaxed grooving calming", "tense": "suspenseful unnerving intense", "scary": "horror eerie unnerving dark", "energetic": "driving action grooving",
         "cinematic": "soundtrack epic", "funny": "humorous bouncy", "dramatic": "intense epic dark", "inspiring": "uplifting bright", "corporate": "bright uplifting contemporary", "lofi": "lo chill relaxed", "hiphop": "hip hop trap urban", "samba": "latin", "edm": "house electronic", "fashion": "luxury house", "house": "electronic disco", "dance": "electronic disco grooving",
         "orchestral": "strings orchestra classical soundtrack", "acoustic": "guitar", "techno": "electronic driving", "ambient": "calming mystical", "trailer": "epic action intense", "luxury": "relaxed jazz calming", "indian": "world sitar tabla", "dreamy": "mystical calming"}


def die(m): print("find_music: " + m, file=sys.stderr); sys.exit(1)
def words(s): return re.findall(r"[a-z0-9]+", s.lower())


def length(r): return f"{int(r['seconds']) // 60}:{int(r['seconds']) % 60:02}" if r["seconds"] else "   ?"


def span(s, name):
    if not s: return None
    m = re.fullmatch(r"(\d+)(?:-(\d+))?", s)
    if not m: die(f"write --{name} as 120 or 100-130")
    return int(m[1]), int(m[2] or m[1])


def rows():
    with (CAT / "music.tsv").open(encoding="utf-8", newline="") as f: return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", nargs="?", default=""); a.add_argument("--genre"); a.add_argument("--bpm"); a.add_argument("--seconds"); a.add_argument("--fps", type=int); a.add_argument("--max", type=int, default=12); a.add_argument("--get", type=int); a.add_argument("--out", default="audio")
    for x in ("--no-credit", "--picks", "--words", "--json"): a.add_argument(x, action="store_true")
    o = a.parse_args(); src = json.loads((CAT / "sources.json").read_text(encoding="utf-8"))["music"]; every = rows()
    if o.words:
        for k in ("genre", "mood", "instruments"): print(f"{k}: " + ", ".join(f"{w} {n}" for w, n in collections.Counter(w.strip() for r in every for w in r[k].split(",") if w.strip()).most_common(26)))
        return
    if not (o.what or o.genre or o.picks or o.no_credit or o.bpm or o.seconds): a.error("say what you need, for example: dark driving")
    bpm, sec = span(o.bpm, "bpm"), span(o.seconds, "seconds"); found = []
    for r in every:
        t = int(r["bpm"] or 0)
        if o.picks and r["note"] != "pick" or o.genre and o.genre.lower() not in r["genre"] or bpm and not bpm[0] <= t <= bpm[1] or sec and r["seconds"] and not sec[0] <= int(r["seconds"]) <= sec[1] or o.no_credit and src[r["source"]].get("credit") or o.fps and (not t or o.fps * 60 % t): continue
        title, tags, inst = set(words(r["title"])), set(words(r["mood"] + " " + r["genre"])), set(words(r["instruments"])); n = 0
        if r["note"] == "worn" and o.what.lower() not in r["title"].lower(): continue  # everybody knows these
        for w in words(o.what):
            also = set(ALIAS.get(w, "").split())
            n += 4 if w in tags else 3 if {w, w + "s", w.rstrip("s")} & inst else 1.5 + .5 * len(also & (tags | inst)) if also & (tags | inst) else 1 if w in title else -2
        if o.what and n <= 0: continue
        found.append((n + max(0, int(r["year"] or 2000) - 2005) * .05 + (3 if r["note"] == "pick" else 0), r))  # our picks first, then newer recordings
    found.sort(key=lambda x: (-x[0], x[1]["title"])); found = [r for _, r in found[:max(o.max, o.get or 0)]]
    if not found: die("nothing found. Look at --words, use fewer words or a wider tempo")
    if o.get is None:
        if o.json: print(json.dumps([{"number": i, **{k: r[k] for k in ("title", "by", "seconds", "bpm", "genre", "mood", "instruments", "year", "note")}, "credit_needed": bool(src[r["source"]].get("credit")), "licence": src[r["source"]]["licence"]} for i, r in enumerate(found, 1)], ensure_ascii=False, indent=1)); return
        for i, r in enumerate(found, 1): print(f"{i:2} {r['title'][:34]:34} {length(r)} {r['bpm'] or '?':>4} bpm  {r['genre']:12} {r['mood'][:44]:44} {'credit' if src[r['source']].get('credit') else 'free'}")
        print("Add --get NUMBER to download one. Take three, measure them and let the user choose."); return
    if not 1 <= o.get <= len(found): die("there is no result with that number")
    r = found[o.get - 1]; s = src[r["source"]]; page = s["page"].format(item=r["path"].split("/")[0]); out = pathlib.Path(o.out); out.mkdir(parents=True, exist_ok=True)
    to = out / ((re.sub(r"[^a-z0-9]+", "-", r["title"].lower()).strip("-")[:60] or "song") + (pathlib.PurePosixPath(r["path"]).suffix.lower() or ".mp3"))
    try:
        with urllib.request.urlopen(urllib.request.Request(s["base"] + urllib.parse.quote(r["path"]), headers={"User-Agent": "sound-finder/2.0"}), timeout=120) as q: to.write_bytes(q.read(200_000_000))
    except OSError as e: to.unlink(missing_ok=True); die(f"the download failed ({e}). Pick another song")
    log = out / "licences.csv"; new = not log.exists()
    with log.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["file", "title", "by", "licence", "page", "date"])
        w.writerow([to.name, r["title"], r["by"], s["licence"], page, datetime.date.today().isoformat()])
    credit = s.get("credit", "").format(title=r["title"], by=r["by"], page=page)
    if credit:
        c = out / "credits.txt"; old = c.read_text(encoding="utf-8") if c.exists() else ""
        if credit not in old: c.write_text(old + credit + "\n\n", encoding="utf-8")
    info = None
    if shutil.which("ffmpeg"):
        sys.path.insert(0, str(HERE)); import check_sound; info = check_sound.measure(to)
    if o.json: print(json.dumps({"file": str(to), "licence": s["licence"], "credit": credit or None, "warning": s.get("warn"), "check": info}, ensure_ascii=False, indent=1)); return
    print(to)
    if info: print("Check: " + ("; ".join(info["problems"]) if info["problems"] else "no fault found"))
    print("Must be shown with the video:\n" + credit if credit else "No credit needed.")
    if s.get("warn"): print("Note: " + s["warn"])


if __name__ == "__main__": main()
