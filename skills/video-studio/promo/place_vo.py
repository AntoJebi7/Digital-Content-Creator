#!/usr/bin/env python3
"""Space a one-take voiceover over the whole video, one script line per scene, and derive scene cues and captions.

    python3 place_vo.py take.mp3 words.json script.txt OUTDIR --length 60 [--start 0.45] [--hold 3.1] [--lead 0.3]

take.mp3    the narration, recorded as ONE take so the voice stays consistent
words.json  its word timings: a list of {"text", "start", "end"} (ElevenLabs returns these; audio tags such as
            [warmly] or [pause] may appear and are skipped)
script.txt  one line per scene, exactly as sent to the voice model (audio tags allowed). A "|" inside a line starts
            an extra scene at the next word, for a scene that begins mid-sentence.

TTS models often run sentences together even when asked to pause. This tool cuts the take at each line boundary (at the
quietest point when two lines touch), then lays the lines out with even breaths between them so the last word lands
`hold` seconds before `length`. Breaths are kept between 0.45 and 1.4 s; if the take is too long for that, the video
grows instead.

Writes OUTDIR/voiceover.mp3 (full length, starting at 0 s, so set CONFIG.voOffset to 0), placed_words.json,
captions.srt, captions.vtt and cues.json ({"cues", "end", "lines", "scene_secs", "words_by_line"}). Copy cues and end
into CONFIG and use the placed word times for anything that should land on a spoken word.
"""
import argparse, json, pathlib, re, subprocess, sys
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("take"); ap.add_argument("words"); ap.add_argument("script"); ap.add_argument("out")
ap.add_argument("--length", type=float, default=60.0); ap.add_argument("--start", type=float, default=0.45)
ap.add_argument("--hold", type=float, default=3.1); ap.add_argument("--lead", type=float, default=0.3)
a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)

TAG = re.compile(r"\[[^\]]*\]")
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
script = [l.strip() for l in pathlib.Path(a.script).read_text(encoding="utf-8").splitlines() if l.strip()]
plan = []   # per line: token list and the token indexes where an extra scene starts
for l in script:
    toks, splits = [], []
    for tok in TAG.sub(" ", l).split():
        if tok == "|": splits.append(len(toks)); continue
        toks.append(tok)
    plan.append((toks, splits))
raw = json.loads(pathlib.Path(a.words).read_text(encoding="utf-8"))
words = [w for w in raw if not TAG.fullmatch(w["text"].strip())]
lines, i = [], 0
for toks, _ in plan:
    ln = words[i:i + len(toks)]; i += len(toks)
    got, want = [norm(w["text"]) for w in ln], [norm(t) for t in toks]
    if got != want: sys.exit(f"script and word timings differ near: {' '.join(toks)!r} vs {' '.join(w['text'] for w in ln)!r}")
    lines.append(ln)
if i != len(words): sys.exit(f"{len(words) - i} timed words are not in the script")

SR = 48000
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", a.take, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(pcm, dtype=np.float32)
dur = len(x) / SR

def quietest(t0, t1):
    best, bt, t = 9e9, (t0 + t1) / 2, t0
    while t <= t1:
        k = int(t * SR); e = float(np.sqrt(np.mean(x[max(0, k - 240):k + 240] ** 2)))
        if e < best: best, bt = e, t
        t += 0.005
    return bt

cuts = [[max(0.0, lines[0][0]["start"] - 0.05), None]]
for k in range(len(lines) - 1):
    e0, ns = lines[k][-1]["end"], lines[k + 1][0]["start"]
    if ns - e0 >= 0.3: end_k, start_n = min(e0 + 0.3, ns - 0.05), max(ns - 0.12, e0 + 0.05)
    else: end_k = start_n = quietest(e0 - 0.1, ns + 0.06)
    cuts[-1][1] = end_k; cuts.append([start_n, None])
cuts[-1][1] = min(dur, lines[-1][-1]["end"] + 0.5)

segs = []
for ca, cb in cuts:
    seg = x[int(ca * SR):int(cb * SR)].copy()
    fi, fo = int(0.008 * SR), int(0.03 * SR)
    seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
    segs.append((ca, cb, seg))
total = sum(cb - ca for ca, cb, _ in segs)
tail = cuts[-1][1] - lines[-1][-1]["end"]
gap = (a.length - a.start - total + tail - a.hold) / max(1, len(segs) - 1)
gap = max(0.45, min(1.4, gap))

placed, t = [], a.start
track = np.zeros(int((a.length + 30) * SR), dtype=np.float32)
by_line = []
for (ca, cb, seg), ln in zip(segs, lines):
    k = int(t * SR); track[k:k + len(seg)] += seg
    pl = [{"text": w["text"], "start": round(t + w["start"] - ca, 3), "end": round(t + w["end"] - ca, 3)} for w in ln]
    placed += pl; by_line.append(pl)
    t += (cb - ca) + gap
end = max(a.length, round(placed[-1]["end"] + a.hold, 2))
track = track[:int(end * SR)]
raw_path = out / "voiceover.f32"
raw_path.write_bytes(track.tobytes())
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(raw_path),
                "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(out / "voiceover.mp3")], check=True)
raw_path.unlink()
(out / "placed_words.json").write_text(json.dumps(placed, indent=1), encoding="utf-8")

starts = []
for (toks, splits), pl in zip(plan, by_line):
    starts.append(pl[0]["start"])
    for s in splits: starts.append(pl[s]["start"])
cues = [0.0] + [round(s - a.lead, 2) for s in starts[1:]]

def ts(v, sep):
    ms = int(round(v * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"
def wrap(text, width=42):
    if len(text) <= width: return text
    ws, best = text.split(), None
    for k in range(1, len(ws)):
        p, q = " ".join(ws[:k]), " ".join(ws[k:])
        if best is None or max(len(p), len(q)) < best[0]: best = (max(len(p), len(q)), p + "\n" + q)
    return best[1]
caps = []
for pl in by_line:
    chunk = []
    for w in pl:
        chunk.append(w); txt = " ".join(c["text"] for c in chunk)
        if (w["text"].endswith((".", "?", "!")) and len(txt) > 24) or (w["text"].endswith(",") and len(txt) > 48):
            caps.append(chunk); chunk = []
    if chunk: caps.append(chunk)
srt, vtt = [], ["WEBVTT", ""]
for k, c in enumerate(caps, 1):
    nxt = caps[k][0]["start"] - 0.04 if k < len(caps) else 9e9
    t0, t1, text = c[0]["start"], min(c[-1]["end"] + 0.25, nxt), wrap(" ".join(w["text"] for w in c))
    srt += [str(k), f"{ts(t0, ',')} --> {ts(t1, ',')}", text, ""]
    vtt += [f"{ts(t0, '.')} --> {ts(t1, '.')}", text, ""]
(out / "captions.srt").write_text("\n".join(srt), encoding="utf-8"); (out / "captions.vtt").write_text("\n".join(vtt), encoding="utf-8")
info = {"cues": cues, "end": end, "breath": round(gap, 2), "speech_secs": round(total, 2),
        "scene_secs": [round(b - c, 2) for c, b in zip(cues, cues[1:] + [end])],
        "lines": [" ".join(w["text"] for w in pl) for pl in by_line], "words_by_line": by_line}
(out / "cues.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print(json.dumps({k: info[k] for k in ("cues", "end", "breath", "speech_secs", "scene_secs", "lines")}, indent=1))
