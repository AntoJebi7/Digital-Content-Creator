#!/usr/bin/env python3
"""Puts effects, music and a voice on a video. Music goes down by itself while someone speaks.

  python add_sound.py video.mp4 cues.json out.mp4

cues.json: { "effects": [ { "at": 1.2, "sound": "whoosh", "db": -13 } ],
             "music": { "sound": "calm", "db": -26 }, "voice": "voice.wav", "keep_sound": true }
"sound" is a name from the built-in library or a file next to cues.json. "db" is the peak for an effect and the loudness for music. Both are optional. Add "until" to cut a sound short.
Needs Python 3.10 or newer and FFmpeg."""
import json, pathlib, re, subprocess, sys
LIB = pathlib.Path(__file__).resolve().parent.parent / "library"
LEVEL = {"whoosh": -13, "riser": -15, "impact": -9, "pop": -18, "click": -18, "tick": -22, "typing": -20, "success": -15, "notification": -15}
def die(m): sys.exit("add_sound: " + m)
def probe(f, what, stream=None):
    r = subprocess.run(["ffprobe", "-v", "error", *(["-select_streams", stream] if stream else []), "-show_entries", what, "-of", "csv=p=0", str(f)], capture_output=True, text=True); return r.stdout.strip()
def measure(f, what):
    # peak for effects, loudness for music and voice, so every file starts from the same level
    r = subprocess.run(["ffmpeg", "-hide_banner", "-t", "120", "-i", str(f), "-af", "volumedetect" if what == "peak" else "ebur128", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    v = re.findall(r"max_volume: (-?[\d.]+) dB" if what == "peak" else r"I:\s+(-?[\d.]+) LUFS", r)
    if not v: die(f"cannot read the sound in {f}")
    return float(v[-1])
def main():
    if len(sys.argv) != 4: die("use: add_sound.py video.mp4 cues.json out.mp4")
    video, cues, out = map(pathlib.Path, sys.argv[1:]); job = json.loads(cues.read_text(encoding="utf-8")); D = float(probe(video, "format=duration") or 0)
    if not D: die(f"cannot read {video}")
    if out.resolve() == video.resolve(): die("give the new video another name")
    def find(n):
        for f in (cues.parent / n, LIB / f"{n}.m4a"):
            if f.is_file(): return f
        die(f"there is no sound called {n}")
    args, parts, buses, k = ["-i", str(video)], [], [], 1; fmt = "aresample=48000,aformat=channel_layouts=stereo"
    fx = []
    for e in job.get("effects", []):
        if not 0 <= e["at"] < D: die(f"{e['sound']} at {e['at']} s is outside the video ({D:.1f} s)")
        f = find(e["sound"]); args += ["-i", str(f)]; cut = f",atrim=0:{e['until'] - e['at']}" if "until" in e else ""
        parts.append(f"[{k}:a]{fmt}{cut},volume={e.get('db', LEVEL.get(e['sound'], -16)) - measure(f, 'peak'):.1f}dB,adelay={int(e['at'] * 1000)}:all=1[e{k}]"); fx.append(f"[e{k}]"); k += 1
    if fx: parts.append("".join(fx) + f"amix=inputs={len(fx)}:normalize=0:duration=longest[fx]"); buses.append("[fx]")
    voice = None
    if job.get("voice"): f = find(job["voice"]); args += ["-i", str(f)]; parts.append(f"[{k}:a]{fmt},volume={-16 - measure(f, 'loud'):.1f}dB,asplit=2[vo][key]"); voice = "[vo]"; k += 1
    if job.get("keep_sound", True) and probe(video, "stream=index", "a"):
        if voice: parts.append(f"[0:a]{fmt}[own]"); buses.append("[own]")
        else: parts.append(f"[0:a]{fmt},asplit=2[vo][key]"); voice = "[vo]"
    m = job.get("music")
    if m:
        f = find(m["sound"]); args += ["-stream_loop", "-1", "-i", str(f)]; parts.append(f"[{k}:a]{fmt},atrim=0:{D},volume={m.get('db', -26 if voice else -18) - measure(f, 'loud'):.1f}dB,afade=t=in:d=0.4,afade=t=out:st={max(0, D - 1.2)}:d=1.2[mu]"); k += 1
        if voice: parts.append("[key]apad[side];[mu][side]sidechaincompress=threshold=.03:ratio=6:attack=25:release=450[bed]"); buses.append("[bed]")
        else: buses.append("[mu]")
    elif voice: parts.append("[key]anullsink")
    if voice: buses.append(voice)
    if not buses: die("nothing to add")
    parts.append("".join(buses) + f"amix=inputs={len(buses)}:normalize=0:duration=longest,apad,atrim=0:{D}[mix]")
    # Measured first, then set to -14 LUFS in one straight gain, so the balance stays as mixed.
    r = subprocess.run(["ffmpeg", "-hide_banner", *args, "-filter_complex", ";".join(parts + ["[mix]ebur128=peak=true[o]"]), "-map", "[o]", "-f", "null", "-"], capture_output=True, text=True)
    if r.returncode: die(r.stderr[-900:])
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1]); gain = max(-20, min(20, -14 - lufs))
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", ";".join(parts + [f"[mix]volume={gain:.2f}dB,alimiter=limit=.84:level=false:attack=3:release=60[o]"]), "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)], capture_output=True, text=True)
    if r.returncode: die(r.stderr[-900:])
    print(f"{out}  {len(fx)} effects" + (", music" if m else "") + (", voice" if voice else ""))
main()
