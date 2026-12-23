#!/usr/bin/env python3
"""Finds sound effects in a catalogue of more than 8,000, downloads only the one you pick and keeps a licence record.

  python find_sound.py "deep whoosh"                       search
  python find_sound.py "deep whoosh" --get 2 --out audio/  download result 2, check it and write audio/licences.csv
  python find_sound.py "crowd cheer" --max-seconds 6       short ones only
  python find_sound.py "paper rip" --share                 only sounds that may also be passed on as files
  python find_sound.py --list                              the 36 built-in sounds
  python find_sound.py --topics                            what the catalogue holds
  add --json for a program, --offline to stay off the internet

No account and no key. Searching works without internet. Nothing in the results needs a credit.
Sonniss sounds may be used in any film, paid or not, but never handed on as sound files. The rest is CC0 or public domain.
For songs use find_music.py. Needs Python 3.10 or newer."""
import argparse, csv, datetime, io, json, pathlib, re, shutil, sys, urllib.parse, urllib.request, zipfile
HERE = pathlib.Path(__file__).resolve().parent; LIB = HERE.parent / "library"; CAT = HERE.parent / "catalog"
GROUPS = {"ambience": "birds fire murmur night rain room-tone sea wind hum", "music": "bright calm pulse tense"}
UA = {"User-Agent": "sound-finder/2.0"}
# What an editor says, and the words sound libraries use for it.
ALIAS = {
    "whoosh": "whoosh woosh swoosh swish whooshes flyby pass", "swoosh": "whoosh woosh swoosh swish", "transition": "transition whoosh sweep", "riser": "riser rise risers uplifter build buildup", "impact": "impact hit boom slam thud punch",
    "hit": "hit impact slam punch", "boom": "boom explosion impact booms", "braam": "braam braams horn bram", "drop": "drop downer sub bass", "sub": "sub bass low drop", "glitch": "glitch digital distortion static", "stinger": "stinger sting",
    "click": "click button tap switch", "tap": "tap click", "pop": "pop bubble plop", "notification": "notification alert chime message ping", "success": "success confirm confirmation win positive", "error": "error deny denied wrong negative",
    "ui": "ui interface button menu", "typing": "typing keyboard type typewriter keys", "camera": "camera shutter dslr", "shutter": "shutter camera", "money": "money cash coin coins register", "cash": "cash money register coins", "coin": "coin coins money",
    "crowd": "crowd walla audience people", "cheer": "cheer cheering applause crowd", "applause": "applause clapping clap", "restaurant": "restaurant bar cafe diner dining", "hotel": "hotel lobby reception", "office": "office",
    "food": "food cooking kitchen eating", "cooking": "cooking sizzle frying kitchen", "sizzle": "sizzle frying fry", "knife": "knife chop cut slice", "pour": "pour pouring liquid", "glass": "glass clink bottle", "water": "water splash stream",
    "paper": "paper page cardboard book", "page": "page paper book", "rip": "rip tear", "cloth": "cloth fabric clothing", "footsteps": "footsteps footstep steps walking walk", "door": "door", "car": "car auto vehicle", "engine": "engine motor",
    "train": "train railroad", "plane": "airplane plane jet aircraft", "rain": "rain rainfall", "thunder": "thunder storm", "wind": "wind breeze", "birds": "bird birds chirping", "sea": "sea ocean waves beach surf", "fire": "fire flame campfire bonfire",
    "forest": "forest woods jungle", "city": "city street urban traffic", "traffic": "traffic street cars", "phone": "phone telephone ring", "clock": "clock tick ticking", "tick": "tick ticking clock", "heartbeat": "heartbeat heart",
    "magic": "magic shimmer sparkle spell", "sparkle": "sparkle shimmer magic", "chime": "chime bell chimes", "bell": "bell bells ding", "scifi": "scifi sci-fi alien laser futuristic", "robot": "robot servo mechanical", "horror": "horror creepy eerie haunted",
    "cartoon": "cartoon toon boing slide", "boing": "boing spring", "sport": "sport sports ball stadium", "ball": "ball basketball football tennis", "bat": "bat baseball", "gun": "gun gunshot", "explosion": "explosion explode blast", "punch": "punch hit",
    "laugh": "laugh laughter laughing", "baby": "baby child", "dog": "dog bark", "cat": "cat meow", "horse": "horse hoof", "drone": "drone hum", "ambience": "ambience ambient atmosphere", "static": "static noise vinyl tape", "vhs": "vhs tape vcr", "scratch": "scratch scrape"}
SMALL = set("a an the of in on for with and to sound sounds effect effects sfx".split())


def words(s): return re.findall(r"[a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", s).lower())
def die(m): print("find_sound: " + m, file=sys.stderr); sys.exit(1)
def group(n): return next((g for g, w in GROUPS.items() if n in w.split()), "effect")
def sources(): return json.loads((CAT / "sources.json").read_text(encoding="utf-8"))


def wanted(q):
    out = []
    for w in words(q):
        if w in SMALL: continue
        one = {w, w.rstrip("s"), w + "s"}; more = set(ALIAS.get(w, ALIAS.get(w.rstrip("s"), "")).split())
        out.append((one, more - one))
    return out


def score(ask, title, folder):
    total = 0
    for one, more in ask:
        if one & title: total += 4
        elif more & title: total += 2.6
        elif one & folder: total += 2
        elif more & folder: total += 1.2
        else: total -= 3
    return total


def built_in(ask):
    lic = {"by": "Constructive, foley", "licence": "CC0 1.0", "page": "https://github.com/constructive-io/media-engine-library-foley", "where": "built in", "share": True}
    out = []
    for f in sorted(LIB.glob("*.m4a")):
        if group(f.stem) == "music": continue
        s = score(ask, set(words(f.stem)), {group(f.stem)})
        if s >= 2: out.append({"title": f.stem, "file": str(f), "score": s - 1, "folder": "built in", **lic})  # synthetic, so a recording goes first
    return out


def catalogue(ask, share, longest):
    src = sources(); out = []
    with (CAT / "effects.tsv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            kind = r["source"].split("-")[0]; s = src[kind]; sec = float(r["seconds"] or 0); mb = float(r["mb"] or 0)
            if share and not s["share"] or longest and (sec or mb / .29) > longest: continue
            p = pathlib.PurePosixPath(r["path"]); n = score(ask, set(words(p.stem)), set(words(str(p.parent) + " " + r["tags"])))
            if n <= 0: continue
            n += .6 if kind == "sonniss" else .4 if "soundkit" in r["path"] else 0
            out.append({"title": p.stem, "by": s["name"] + (", " + p.parts[0] if kind == "sonniss" else ""), "licence": s["licence"], "page": s["page"], "where": kind, "share": s["share"], "seconds": sec or None, "mb": mb or None, "score": n - len(words(p.stem)) * .03, "folder": str(p.parent), "source": r["source"], "path": r["path"]})
    return out


def online(q, n):
    p = {"q": q, "license": "cc0", "page_size": n}
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.openverse.org/v1/audio/?" + urllib.parse.urlencode(p), headers=UA), timeout=20) as r: d = json.load(r)
    except Exception as e:
        print(f"Openverse did not answer ({e}). It allows ten searches a day.", file=sys.stderr); return []
    return [{"title": r["title"], "by": r.get("creator") or "unknown", "licence": "CC0 1.0", "page": r["foreign_landing_url"], "file": r["url"], "where": "openverse", "share": True, "seconds": (r.get("duration") or 0) / 1000 or None, "score": 0, "folder": r["source"]} for r in d.get("results", []) if r.get("license") == "cc0"]


def search(q, share=False, longest=None, offline=False, most=10):
    ask = wanted(q)
    if not ask: die("say what you need, for example: whoosh")
    found = sorted(built_in(ask) + catalogue(ask, share, longest), key=lambda r: -r["score"])
    best, used = [], {}
    for r in found:  # at most two from one folder, so the choice is wide
        if used.get(r["folder"], 0) < 2: best.append(r); used[r["folder"]] = used.get(r["folder"], 0) + 1
        if len(best) == most: break
    if len(best) < 3 and not offline: best += online(q, most - len(best))
    return best


class Far(io.RawIOBase):
    """A file on a server, read in pieces, so one sound can be taken out of a pack of several gigabytes."""
    def __init__(self, url):
        self.url, self.at, self.start, self.data = url, 0, 0, b""
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA, method="HEAD"), timeout=40) as r:
            self.size = int(r.headers["Content-Length"])
            if r.headers.get("Accept-Ranges") != "bytes": die("the server no longer sends parts of a pack. Pick another sound")
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.at
    def seek(self, to, how=0): self.at = to if how == 0 else self.at + to if how == 1 else self.size + to; return self.at
    def readinto(self, b):
        n = min(len(b), self.size - self.at)
        if n <= 0: return 0
        if not (self.start <= self.at and self.at + n <= self.start + len(self.data)):
            end = min(self.size, self.at + max(n, 262144)) - 1
            with urllib.request.urlopen(urllib.request.Request(self.url, headers={**UA, "Range": f"bytes={self.at}-{end}"}), timeout=90) as r:
                if r.status != 206: die("the server no longer sends parts of a pack. Pick another sound")
                self.data = r.read(); self.start = self.at
        i = self.at - self.start; b[:n] = self.data[i:i + n]; self.at += n; return n


def fetch(r, to):
    if r["where"] == "built in": shutil.copyfile(r["file"], to); return
    if r["where"] == "sonniss":
        _, year, part = r["source"].split("-"); s = sources()["sonniss"]
        with zipfile.ZipFile(io.BufferedReader(Far(s["base"].format(year=year, part=part, parts=s["parts"][year])), 65536)) as z: to.write_bytes(z.read(r["path"])); return
    url = r.get("file") or sources()[r["where"]]["base"] + urllib.parse.quote(r["path"])
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as q: to.write_bytes(q.read(200_000_000))


def record(out, name, r):
    log = out / "licences.csv"; new = not log.exists()
    with log.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["file", "title", "by", "licence", "page", "date"])
        w.writerow([name, r["title"], r["by"], r["licence"] + ("" if r["share"] else ". Only inside a finished film, never as a file"), r["page"], datetime.date.today().isoformat()])


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("what", nargs="?"); a.add_argument("--max", type=int, default=10); a.add_argument("--get", type=int); a.add_argument("--out", default="audio"); a.add_argument("--max-seconds", type=float)
    for x in ("--share", "--list", "--topics", "--offline", "--json"): a.add_argument(x, action="store_true")
    o = a.parse_args()
    if o.list: [print(f"{group(f.stem):9} {f.stem}") for f in sorted(LIB.glob("*.m4a"), key=lambda f: (group(f.stem), f.stem))]; return
    if o.topics: print(", ".join(sorted(ALIAS))); print("Any other plain word works too."); return
    if not o.what: a.error("say what you need, for example: whoosh")
    found = search(o.what, o.share, o.max_seconds, o.offline, o.max)
    if not found: die("nothing found. Try one or two plain words, such as whoosh, click or rain")
    if o.get is None:
        if o.json: print(json.dumps([{"number": i, **{k: r.get(k) for k in ("title", "seconds", "mb", "by", "licence", "share", "page")}} for i, r in enumerate(found, 1)], ensure_ascii=False, indent=1)); return
        for i, r in enumerate(found, 1): print(f"{i:2} {r['title'][:60]:60} {('%.1f s' % r['seconds']) if r.get('seconds') else ('%.1f MB' % r['mb']) if r.get('mb') else '':>8}  {r['where']:9} {r['folder'][:50]}")
        print("Add --get NUMBER to download one."); return
    if not 1 <= o.get <= len(found): die("there is no result with that number")
    r = found[o.get - 1]; out = pathlib.Path(o.out); out.mkdir(parents=True, exist_ok=True)
    ext = pathlib.PurePosixPath(urllib.parse.urlparse(r.get("path") or r["file"]).path if r["where"] == "openverse" else r.get("path") or r["file"]).suffix.lower()
    if ext not in (".mp3", ".wav", ".ogg", ".oga", ".flac", ".m4a", ".aac", ".opus", ".aif", ".aiff"): ext = ".mp3"
    to = out / ((re.sub(r"[^a-z0-9]+", "-", r["title"].lower()).strip("-")[:60] or "sound") + ext)
    try: fetch(r, to)
    except (OSError, zipfile.BadZipFile, KeyError) as e: to.unlink(missing_ok=True); die(f"the download failed ({e}). Pick another sound")
    record(out, to.name, r)
    info = None
    if shutil.which("ffmpeg"):
        sys.path.insert(0, str(HERE)); import check_sound; info = check_sound.measure(to)
    if o.json: print(json.dumps({"file": str(to), "licence": r["licence"], "share": r["share"], "check": info}, ensure_ascii=False, indent=1)); return
    print(to)
    if info: print("Check: " + ("; ".join(info["problems"]) if info["problems"] else "no fault found") + (f". Loudest at {info['loudest_at']} s" if "loudest_at" in info else ""))


if __name__ == "__main__": main()
