#!/usr/bin/env python3
"""Download and conform the clips a promo needs, then make a contact sheet to review them.

    python3 prep_clips.py clips.json --out media/ [--size 1280x720] [--sheet clips_sheet.jpg]

clips.json is a list of {"name": "clip_team", "url": "https://...mp4", "start": 0.8, "dur": 8, "source": "...", "licence": "..."}.
Each clip is cut from `start` for `dur` seconds and conformed to the frame size (cover-crop), 30 fps, no audio,
H.264 with a short GOP so the page can seek it frame-accurately. A download that fails names the host to allow.
"""
import argparse, json, pathlib, subprocess, sys, urllib.request, urllib.error

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest"); ap.add_argument("--out", default="media"); ap.add_argument("--size", default="1280x720")
    ap.add_argument("--sheet", default="clips_sheet.jpg"); ap.add_argument("--raw", default="raw_clips")
    a = ap.parse_args()
    w, h = a.size.split("x")
    out, raw = pathlib.Path(a.out), pathlib.Path(a.raw)
    out.mkdir(parents=True, exist_ok=True); raw.mkdir(parents=True, exist_ok=True)
    clips, blocked = json.loads(pathlib.Path(a.manifest).read_text(encoding="utf-8")), set()
    for c in clips:
        src = raw / (c["name"] + pathlib.Path(c["url"].split("?")[0]).suffix)
        if not src.exists() or src.stat().st_size == 0:
            try:
                with urllib.request.urlopen(urllib.request.Request(c["url"], headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}), timeout=60) as r:
                    src.write_bytes(r.read())
            except (urllib.error.URLError, OSError) as e:
                host = c["url"].split("/")[2]; blocked.add(host)
                print(f"  {c['name']}: download failed from {host} ({e})"); continue
        dst = out / f"{c['name']}.mp4"
        run(["ffmpeg", "-y", "-ss", str(c.get("start", 0)), "-i", str(src), "-t", str(c.get("dur", 8)), "-an",
             "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-g", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dst)])
        print(f"  {c['name']}: {dst}")
    if blocked:
        sys.exit("Allow these hosts (claude.ai > Settings > Capabilities), or attach the clips: " + ", ".join(sorted(blocked)))
    # contact sheet: four frames per clip, labelled, to check content and framing before building
    frames = []
    for c in clips:
        for t in (0.5, 2.5, 4.5, 6.5):
            f = out / f".sheet_{c['name']}_{t}.jpg"
            run(["ffmpeg", "-y", "-ss", str(t), "-i", str(out / f"{c['name']}.mp4"), "-frames:v", "1", "-vf",
                 f"scale=320:-2,drawtext=text='{c['name']} {t}':x=6:y=6:fontsize=16:fontcolor=white:box=1:boxcolor=black@0.6", str(f)])
            frames.append(f)
    listing = out / ".sheet.txt"; listing.write_text("".join(f"file '{f.resolve().as_posix()}'\n" for f in frames), encoding="utf-8")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-vf", f"tile=4x{len(clips)}:padding=4:color=white", "-frames:v", "1", a.sheet])
    for f in frames: f.unlink()
    listing.unlink()
    print(f"contact sheet: {a.sheet}")

if __name__ == "__main__":
    main()
