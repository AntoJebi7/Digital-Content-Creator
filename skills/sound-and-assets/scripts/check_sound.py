#!/usr/bin/env python3
"""Measures a sound or a song, because an agent cannot hear it.

  python check_sound.py file.wav more.mp3        plain report
  python check_sound.py file.wav --json          for a program

It finds faults: clipping, silence before the sound, a low quality source and one-sided stereo. It cannot say whether a sound is beautiful.
Needs Python 3.10 or newer and FFmpeg."""
import array, json, re, subprocess, sys


def run(*a): return subprocess.run(["ffmpeg", "-hide_banner", *a], capture_output=True)


def measure(f):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels,bit_rate:format=duration", "-of", "json", str(f)], capture_output=True, text=True)
    try:
        d = json.loads(p.stdout); s = d["streams"][0]; length = float(d["format"]["duration"])
    except (ValueError, KeyError, IndexError): return {"file": str(f), "problems": ["this is not a sound file FFmpeg can read"]}
    pcm = array.array("h", run("-v", "error", "-t", "600", "-i", str(f), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-").stdout)
    if sys.byteorder == "big": pcm.byteswap()
    power = [sum(x * x for x in pcm[i:i + 160]) / 160 for i in range(0, len(pcm), 160)]
    top = max(power, default=0)
    if not top: return {"file": str(f), "seconds": round(length, 2), "problems": ["it is silent"]}
    first = next(i for i, x in enumerate(power) if x > top * .00001) / 100
    t = run("-i", str(f), "-af", "ebur128=peak=true,astats=measure_perchannel=RMS_level+Peak_level+Peak_count", "-vn", "-f", "null", "-").stderr.decode("utf-8", "replace")
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t)[-1]) if re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t) else 0.0
    loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1]); span = float(re.findall(r"LRA:\s+(-?[\d.]+) LU", t)[-1])
    sides = [float(x) for x in re.findall(r"RMS level dB: (-?[\d.]+)", t)[:2]]
    flat = max([float(x) for x in re.findall(r"Peak count: ([\d.]+)", t)] or [0])
    r = {"file": str(f), "seconds": round(length, 2), "sample_rate": int(s["sample_rate"]), "channels": s["channels"], "loudest_at": round(power.index(top) / 100, 2), "starts_at": first,
         "true_peak_db": peak, "loudness_lufs": loud if length >= .4 else None, "loudness_range": span}
    bad = []
    if peak >= -.1 and flat > 8: bad.append("it is clipped, so it may sound harsh")
    if peak > .5: bad.append(f"its peak is {peak} dB, so lower it by {peak + 1:.0f} dB or more before mixing")
    if first > .3: bad.append(f"it is silent for the first {first:.2f} s")
    if r["sample_rate"] < 44100: bad.append(f"it was saved at only {r['sample_rate']} Hz, so it may sound dull")
    if s["channels"] == 2 and len(sides) == 2 and abs(sides[0] - sides[1]) > 12: bad.append("nearly all the sound is on one side")
    r["problems"] = bad
    return r


def main():
    files = [a for a in sys.argv[1:] if a != "--json"]
    if not files or files[0] in ("-h", "--help"): print(__doc__); sys.exit(0 if files else 2)
    out = [measure(f) for f in files]
    if "--json" in sys.argv: print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        for r in out:
            print(r["file"])
            if "true_peak_db" in r: print(f"   {r['seconds']} s, loudest at {r['loudest_at']} s, peak {r['true_peak_db']} dB, {r['channels']} channel, {r['sample_rate']} Hz" + (f", {r['loudness_lufs']} LUFS" if r["loudness_lufs"] else ""))
            print("   " + ("; ".join(r["problems"]) if r["problems"] else "no fault found"))
    sys.exit(1 if any(r["problems"] for r in out) else 0)


if __name__ == "__main__": main()
