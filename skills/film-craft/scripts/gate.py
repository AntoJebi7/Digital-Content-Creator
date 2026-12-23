#!/usr/bin/env python3
"""The last gate before a film is posted. It stays blocked until every line that matters is passed.

  python gate.py new film.mp4 gate.json                       check the file, list what is left
  python gate.py set gate.json hook pass --note "3 compared"  pass, fail, cannot_tell or not_applicable
  python gate.py set gate.json facts pass --by user --note "approved"        lines for a person need --by user, after they really said so
  python gate.py show gate.json                               blocked or ready

Exit code 0 ready, 1 blocked, 2 wrong use. Needs Python 3.10 or newer, FFmpeg and numpy."""
import datetime, json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
STATES = ("pass", "fail", "cannot_tell", "not_applicable")
# id: who decides, does it block, what must be true
LINES = {
    "file": ("script", True, "Size, frame rate, codec and sound are right"),
    "picture_sound": ("script", True, "No stray frame, flash, silence or wrong loudness without a reason"),
    "hook": ("agent", True, "The first frame is a real picture and the first three seconds work without sound"),
    "purpose": ("agent", True, "Every shot has a purpose line and none can be removed without a loss"),
    "pace": ("agent", True, "check_pace.py finds nothing to fix"),
    "words": ("agent", True, "Captions, names and the logo match the script and the original, clear of the app buttons"),
    "ai_faults": ("user", True, "A person watched every AI shot. Not applicable without AI footage"),
    "names_spoken": ("user", True, "Each name and Tamil word sounds right to someone who speaks the language. Not applicable without a voice"),
    "listened": ("user", True, "A person listened once with headphones and once on a phone"),
    "facts": ("user", True, "Every claim is proved, reworded or removed"),
    "rights": ("user", True, "Every song, picture, logo, face and voice has its licence or consent"),
    "ai_label": ("user", True, "The AI label is decided for each app"),
    "title_thumbnail": ("user", True, "Title and thumbnail promise only what the film shows"),
    "promotion": ("user", True, "Paid promotion: yes or no is decided"),
    "call_to_action": ("agent", False, "One action that can be tapped in that app"),
    "viewers": ("user", False, "Two or three people watched it and could say what it is about"),
    "uploaded_copy": ("agent", False, "The unlisted link opens signed out with the right picture, sound and label"),
}


def die(m): print("gate: " + m, file=sys.stderr); sys.exit(2)


def load(p):
    try: g = json.loads(pathlib.Path(p).read_text(encoding="utf-8")); assert set(g["lines"]) == set(LINES); return g
    except (OSError, ValueError, KeyError, TypeError, AssertionError): die(f"cannot read {p}. Make it with: gate.py new film.mp4 gate.json")


def save(p, g): pathlib.Path(p).write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def show(g):
    mark = {"pass": "ok  ", "fail": "FAIL", "cannot_tell": "?   ", "not_applicable": "-   ", "not_done": "open"}
    for i, (who, blocks, text) in LINES.items():
        x = g["lines"][i]; print(f"{mark.get(x['state'], '?   ')} {i:16} {who:6} {text}" + (f"\n{'':29}{x['note']}" if x.get("note") else ""))
    left = [i for i, (w, b, _) in LINES.items() if b and g["lines"][i]["state"] not in ("pass", "not_applicable")]
    print(f"\nBLOCKED. Still open: {', '.join(left)}." if left else "\nREADY. It becomes public only when the user says so.")
    if g["lines"]["viewers"]["state"] != "pass": print("Tell the user: not tested with people.")
    return 1 if left else 0


def new(film, to):
    if pathlib.Path(to).exists(): die(f"{to} exists already. Use another name for a new version")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,avg_frame_rate,pix_fmt,sample_rate", "-of", "json", film], capture_output=True, text=True)
    try: s = json.loads(r.stdout)["streams"]; v = next(x for x in s if x["codec_type"] == "video")
    except (ValueError, KeyError, StopIteration): die(f"cannot read {film}")
    a = next((x for x in s if x["codec_type"] == "audio"), None); n, d = map(int, v["avg_frame_rate"].split("/")); fps = n / max(d, 1); bad = []
    if v["codec_name"] not in ("h264", "hevc"): bad.append(f"the codec is {v['codec_name']}, use H.264")
    if v["pix_fmt"] not in ("yuv420p", "yuvj420p"): bad.append(f"the pixel format is {v['pix_fmt']}, use yuv420p")
    if v["width"] % 2 or v["height"] % 2: bad.append("width and height must be even")
    if min(v["width"], v["height"]) < 720: bad.append("it is smaller than 720 pixels")
    if not 23 <= fps <= 60.1: bad.append(f"{fps:.2f} frames a second")
    if a and a["codec_name"] != "aac": bad.append(f"the sound is {a['codec_name']}, use AAC")
    if a and a["sample_rate"] != "48000": bad.append(f"the sound is {a['sample_rate']} Hz, use 48000")
    g = {"film": pathlib.Path(film).name, "date": datetime.date.today().isoformat(), "lines": {i: {"state": "not_done"} for i in LINES}}
    g["lines"]["file"] = {"state": "fail" if bad else "pass", "by": "script", "note": "; ".join(bad) or f"{v['width']}x{v['height']}, {fps:.4g} frames a second"}
    c = subprocess.run([sys.executable, str(HERE / "check_film.py"), film, "--json"], capture_output=True, text=True)
    try: p = json.loads(c.stdout)["problems"]
    except (ValueError, KeyError): g["lines"]["picture_sound"] = {"state": "cannot_tell", "by": "script", "note": c.stderr.strip()[-200:]}
    else: g["lines"]["picture_sound"] = {"state": "cannot_tell" if p else "pass", "by": "script", "note": "; ".join(f"{x['at']} s: {x['what']}" for x in p[:6])}
    save(to, g); return show(g)


def change(p, args):
    by, note, rest = "agent", None, []; it = iter(args)
    for a in it:
        if a == "--by": by = next(it, "")
        elif a == "--note": note = next(it, "")
        else: rest.append(a)
    if len(rest) != 2 or rest[0] not in LINES or rest[1] not in STATES or by not in ("agent", "user"): die(f"write: set gate.json LINE STATE. Lines: {', '.join(LINES)}. States: {', '.join(STATES)}. --by is agent or user")
    line, state = rest; g = load(p)
    if LINES[line][0] == "user" and state in ("pass", "not_applicable") and by != "user": die(f"only the user can pass '{line}'. Ask them, then add --by user")
    if state in ("pass", "not_applicable") and not note: die("say why with --note, for example what was checked or what the user answered")
    g["lines"][line] = {"state": state, "by": by, "date": datetime.date.today().isoformat(), **({"note": note} if note else {})}
    save(p, g); return show(g)


def main():
    a = sys.argv[1:]
    if a[:1] == ["new"] and len(a) == 3: sys.exit(new(a[1], a[2]))
    if a[:1] == ["set"] and len(a) >= 4: sys.exit(change(a[1], a[2:]))
    if a[:1] == ["show"] and len(a) == 2: sys.exit(show(load(a[1])))
    print(__doc__); sys.exit(0 if a[:1] in (["-h"], ["--help"]) else 2)


if __name__ == "__main__": main()
