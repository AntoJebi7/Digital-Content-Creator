#!/usr/bin/env python3
"""Make the moving previews in showcase/: a silent 3 second loop per style, saved as <style>-live.webp.

    python scripts/make-live.py                     # every style this repo can render
    python scripts/make-live.py cosmo riso          # only styles whose name contains a word
    python scripts/make-live.py --from clip.mp4 --id my-style --start 2.5   # cut one from a finished video

Animated WebP plays on GitHub like a GIF, looks cleaner and is a fraction of the size.
Only use clips this repo rendered, or clips whose licence allows it.
"""
import os, pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS, OUT = ROOT / "skills", ROOT / "showcase"
VS, AN = SKILLS / "video-studio", SKILLS / "animate"
LEN, FPS, LIMIT = 3.0, 15, 1_500_000
# style -> second the loop starts at
EXPLAINERS = {"cosmo-pop": 8.0, "sketchbook-bloom": 7.0, "lantern-shadows": 5.0, "brightline": 9.6,
              "halftone-collage": 3.0, "pen-plot": 5.8, "red-type": 0.2, "signal-hud": 1.8}
INTROS = {"draftline": 0.6, "panel-cut": 0.4, "pop-burst": 0.4, "close-up": 0.2}
ANIMATE = {"cut-paper": ("cut-paper", 2.0), "crosshatch": ("crosshatch", 2.0), "riso-print": ("riso", 2.0), "pencil-sketchbook": ("sketchbook", 2.0),
           "math-board": ("math", 2.0), "pixel-game": ("pixel", 2.0), "isometric-line": ("isometric", 2.0)}


def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))[:160]}\n{(r.stderr or r.stdout)[-900:]}")


def loop(video, sid, start=0.0):
    """Cut LEN seconds, 480 px on the long side, and lower the quality until it is small enough for a web page."""
    out = OUT / f"{sid}-live.webp"
    for q in (72, 60, 48, 36):
        run(["ffmpeg", "-y", "-loglevel", "error", "-ss", start, "-t", LEN, "-i", video, "-an", "-vf",
             f"fps={FPS},scale='if(gt(iw,ih),560,-2)':'if(gt(iw,ih),-2,560)':flags=lanczos", "-c:v", "libwebp_anim", "-quality", q, "-compression_level", 5, "-loop", 0, out])
        if out.stat().st_size < LIMIT:
            break
    print(f"wrote {out.name} {out.stat().st_size // 1024} KB")


def explainer(sid, start, tmp):
    html, mp4 = tmp / f"{sid}.html", tmp / f"{sid}.mp4"
    run([sys.executable, VS / "kit" / "assemble.py", "reference", "--style", sid, "--out", html])
    run(["node", VS / "kit" / "render.mjs", html, mp4, "--fps", FPS, "--start", start, "--end", start + LEN, "--no-audio"])
    loop(mp4, sid)


def intro(sid, start, tmp):
    mp4 = tmp / f"{sid}.mp4"
    run([sys.executable, VS / "logo" / "logo_intro.py", "video", VS / "logo" / "examples" / "example-logo.json", mp4, "--style", sid, "--size", "960x540"])
    loop(mp4, sid, start)


def animate(sid, spec, tmp):
    name, start = spec
    work = tmp / f"animate-{name}"        # the exporter writes beside the piece, so work on a copy
    shutil.copytree(AN, work, ignore=shutil.ignore_patterns("node_modules", "examples"))
    piece = work / "styles" / name / "demo"
    run(["node", work / "tools" / "build.mjs", piece], cwd=AN)
    fps = 30
    import json, re
    m = re.search(r"fps\s*[:=]\s*(\d+)", (piece / "index.html").read_text(encoding="utf-8", errors="replace"))
    fps = int(m[1]) if m else fps
    run(["node", work / "tools" / "export.mjs", piece, "--from", round(start * fps), "--to", round((start + LEN) * fps), "--workers", 2, "--no-audio", "--no-mux", "--no-captions"], cwd=AN)
    frames = sorted((piece / "frames").glob("*.png"))
    lst = tmp / f"{sid}.txt"
    lst.write_text("".join(f"file '{f.as_posix()}'\nduration {1 / fps}\n" for f in frames), encoding="utf-8")
    mp4 = tmp / f"{sid}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", 0, "-i", lst, "-pix_fmt", "yuv420p", "-crf", 14, "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", mp4])
    loop(mp4, sid)


def main():
    a = sys.argv[1:]
    if "--from" in a:
        g = lambda k, d=None: a[a.index(k) + 1] if k in a else d
        return loop(g("--from"), g("--id"), float(g("--start", 0)))
    want = lambda s: not a or any(w in s for w in a)
    bad = 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t, ThreadPoolExecutor(3) as pool:
        tmp = pathlib.Path(t)
        jobs = {s: pool.submit(f, s, x, tmp) for f, d in ((explainer, EXPLAINERS), (intro, INTROS), (animate, ANIMATE)) for s, x in d.items() if want(s)}
        for s, j in jobs.items():
            try: j.result()
            except Exception as e: bad += 1; print(f"FAILED {s}: {e}")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
