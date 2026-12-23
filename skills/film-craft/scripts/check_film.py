#!/usr/bin/env python3
"""Checks a finished film for faults that are easy to miss by eye.

  python check_film.py film.mp4                       plain report
  python check_film.py film.mp4 --planned 12.0-12.6   a black or still moment that is meant
  python check_film.py film.mp4 --json                for a program

Finds: a stray, black or white frame, flashes, long still moments, sound shorter than the picture, silence, loudness and peaks.
Any length: the film is read in a stream. Exit code 0 good, 1 something to look at, 2 the file cannot be read.
Needs Python 3.10 or newer, FFmpeg and numpy."""
import json, re, subprocess, sys
import numpy as np
W, H = 96, 96


def die(m): print("check_film: " + m, file=sys.stderr); sys.exit(2)


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate,duration:format=duration", "-of", "json", f], capture_output=True, text=True)
    try: d = json.loads(r.stdout); v = next(s for s in d["streams"] if s["codec_type"] == "video")
    except (ValueError, KeyError, StopIteration): die(f"cannot read {f}")
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None); n, m = map(int, v["avg_frame_rate"].split("/"))
    whole = float(d["format"]["duration"]); return v["width"], v["height"], n / max(m, 1), float(v.get("duration", whole)), a and float(a.get("duration", whole))


def frames(f):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    while len(b := p.stdout.read(W * H)) == W * H: yield np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)
    p.wait()


def picture(f, fps):
    out, back, still, prev_light, swings, last = [], [], 0, None, [], 0
    small = lambda x: ((x.reshape(8, H // 8, 8, W // 8).mean((1, 3)) / 255 + .055) / 1.055) ** 2.4  # light in 64 fields
    mark = None; way = None; n = 0
    for n, x in enumerate(frames(f)):
        flat = x.std() < 2.5 and (x.mean() < 8 or x.mean() > 247); back.append((x, flat)); back = back[-5:]
        # A stray picture: one to three frames that differ from both sides while both sides agree.
        for k in (1, 2, 3):
            if len(back) >= k + 2:
                a, b, c = back[-k - 2][0], back[-k - 1][0], back[-1][0]
                if abs(a - b).mean() > 12 and abs(a - c).mean() < .4 * min(abs(a - b).mean(), abs(c - back[-2][0]).mean()):
                    out.append((n - k, "a stray frame" if not back[-k - 1][1] else "a flat black or white frame", "remove it")); break
        # One to three black or white frames between two different pictures.
        if len(back) == 5 and not back[-1][1]:
            run = 0
            while run < 4 and back[-2 - run][1]: run += 1
            if 1 <= run <= 3 and abs(back[-2 - run][0] - back[-1][0]).mean() > 12 and abs(back[-2 - run][0].mean() - back[-1 - run][0].mean()) > 25 and not any(abs(o[0] - (n - run)) <= 1 for o in out):
                out.append((n - run, "a flat black or white frame", "remove it"))
        light = small(x)
        if mark is None: mark = light; way = np.zeros((8, 8))
        up, down = (light - mark) >= .1, (mark - light) >= .1; dark = np.minimum(light, mark) < .8
        turn_up, turn_down = up & dark & (way <= 0), down & dark & (way >= 0)
        if max(turn_up.mean(), turn_down.mean()) > .25: swings.append(n / fps)
        way = np.where(up, 1, np.where(down, -1, way)); mark = np.where(up | down | ((way > 0) & (light > mark)) | ((way < 0) & (light < mark)), light, mark)
        if n and abs(x - back[-2][0]).max() < 1.5: still += 1
        else:
            if still / fps > 2: out.append((n - still, f"nothing moves for {still / fps:.1f} s", "fine if words are read there, otherwise add life or cut"))
            still = 0
    if still / fps > 2: out.append((n - still, f"nothing moves for {still / fps:.1f} s", "fine for an end card, otherwise cut"))
    problems = [{"at": round(i / fps, 2), "what": w, "fix": x} for i, w, x in out]
    grouped = []
    for p in sorted(problems, key=lambda p: p["at"]):  # a flicker is one fault, not twenty
        if grouped and "frame" in p["what"] and "frame" in grouped[-1]["what"] and p["at"] - grouped[-1].get("end", grouped[-1]["at"]) < .5: grouped[-1]["end"] = p["at"]; grouped[-1]["more"] = grouped[-1].get("more", 0) + 1
        else: grouped.append(p)
    for p in grouped:
        if "more" in p: p["what"] += f", and {p.pop('more')} more until {p['end']:.2f} s"
    problems = grouped
    for i, t in enumerate(swings):
        near = [s for s in swings[i:] if s < t + 1]
        if len(near) > 6 and t > last: problems.append({"at": round(t, 2), "what": f"{len(near) // 2} flashes in one second", "fix": "three at most, more can cause seizures"}); last = t + 1
    return problems


def sound(f, video, audio):
    if audio is None: return [{"at": 0, "what": "there is no sound", "fix": "fine only for a silent film"}], {}
    t = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", "silencedetect=n=-50dB:d=1.5,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1]); peak = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", t)[-1]; peak = -99.0 if peak == "-inf" else float(peak); out = []
    if abs(video - audio) > .1: out.append({"at": round(min(video, audio), 2), "what": f"the picture lasts {video:.2f} s and the sound {audio:.2f} s", "fix": "make both equally long"})
    if not -16 <= loud <= -12: out.append({"at": 0, "what": f"the loudness is {loud} LUFS", "fix": "about -14 suits YouTube and social media"})
    if peak > -.5: out.append({"at": 0, "what": f"the peak is {peak} dB", "fix": "keep it at -1 or lower"})
    for a, b in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_duration: ([\d.]+)", t): out.append({"at": round(float(a), 2), "what": f"silence for {float(b):.1f} s", "fix": "fine if it is meant"})
    return out, {"loudness_lufs": loud, "peak_db": peak}


def main():
    args, planned, show = [], [], False; it = iter(sys.argv[1:])
    for a in it:
        if a == "--json": show = True
        elif a == "--planned":
            try: planned.append(tuple(map(float, next(it).split("-"))))
            except (StopIteration, ValueError): die("write --planned as start-end, for example 12.0-12.6")
        elif a in ("-h", "--help"): print(__doc__); return
        else: args.append(a)
    if len(args) != 1: print(__doc__); sys.exit(2)
    w, h, fps, video, audio = probe(args[0]); s, levels = sound(args[0], video, audio)
    problems = [p for p in sorted(picture(args[0], fps) + s, key=lambda p: p["at"]) if not any(a - .1 <= p["at"] <= b + .1 for a, b in planned)]
    r = {"file": args[0], "size": f"{w}x{h}", "fps": round(fps, 2), "seconds": round(video, 2), **levels, "problems": problems}
    if show: print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(f"{r['size']}, {r['fps']} frames a second, {r['seconds']} s" + (f", {levels['loudness_lufs']} LUFS, peak {levels['peak_db']} dB" if levels else ""))
        for p in problems: print(f"LOOK {p['at']:7.2f} s  {p['what']}. {p['fix'][0].upper() + p['fix'][1:]}.")
        print("No fault found by these checks." if not problems else f"{len(problems)} places to look at.")
    sys.exit(1 if problems else 0)


if __name__ == "__main__": main()
