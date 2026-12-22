#!/usr/bin/env python3
"""Render the gallery pictures in showcase/ from this repo's own styles (two frames per style).

    python scripts/make-showcase.py            # everything
    python scripts/make-showcase.py neon cosmo # only styles whose name contains a word

Only frames we render ourselves go in showcase/. Never put another creator's pictures there.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
VS, OUT = ROOT / "skills" / "video-studio", ROOT / "showcase"
LOGO = VS / "logo" / "examples" / "example-logo.json"
EXPLAINERS = {"cosmo-pop": (3, 9), "sketchbook-bloom": (4, 14.5), "lantern-shadows": (4, 11), "brightline": (5, 13.5)}
INTROS = {"draftline": (1.0, 4.5), "neon-pulse": (1.2, 4.5), "pop-burst": (1.7, 4.0), "gold-reveal": (1.6, 4.4)}


def save(src, name):
    im = Image.open(src).convert("RGB")
    im.thumbnail((960, 960))
    im.save(OUT / name, quality=86, optimize=True)
    print("wrote", name)


def explainer(style, times, tmp):
    html, d = tmp / f"{style}.html", tmp / style
    subprocess.run([sys.executable, str(VS / "kit" / "assemble.py"), "reference", "--style", style, "--out", str(html)], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["node", str(VS / "kit" / "render.mjs"), str(html), "--stills", ",".join(map(str, times)), "--outdir", str(d)], check=True, stdout=subprocess.DEVNULL)
    for i, f in enumerate(sorted(d.glob("*.jpg")), 1):
        save(f, f"{style}-{i}.jpg")


def intro(style, times, tmp):
    d = tmp / style
    subprocess.run([sys.executable, str(VS / "logo" / "logo_intro.py"), "stills", str(LOGO), str(d), *map(str, times), "--style", style], check=True, stdout=subprocess.DEVNULL)
    for i, f in enumerate(sorted(p for p in d.iterdir() if p.suffix in (".png", ".jpg")), 1):
        save(f, f"{style}-{i}.jpg")


def main():
    OUT.mkdir(exist_ok=True)
    want = lambda s: not sys.argv[1:] or any(w in s for w in sys.argv[1:])
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(3) as pool:
        tmp = pathlib.Path(t)
        jobs = [pool.submit(explainer, s, x, tmp) for s, x in EXPLAINERS.items() if want(s)]
        jobs += [pool.submit(intro, s, x, tmp) for s, x in INTROS.items() if want(s)]
        for j in jobs:
            j.result()
        if want("logo-concepts"):
            subprocess.run([sys.executable, str(VS / "logo" / "logo_board.py"), str(VS / "logo" / "examples" / "concepts" / "board.json"), str(tmp / "board")], check=True, stdout=subprocess.DEVNULL)
            im = Image.open(tmp / "board" / "board.png").convert("RGB"); im.thumbnail((1440, 1440)); im.save(OUT / "logo-concepts.png", optimize=True)
            print("wrote logo-concepts.png")
            for f in sorted((tmp / "board").glob("0*.png")):
                src = Image.open(f).convert("RGBA"); im = Image.new("RGB", src.size, "white"); im.paste(src, mask=src.split()[3])
                im.thumbnail((720, 720)); im.save(OUT / f"{f.stem[3:]}-1.png", optimize=True); print("wrote", f"{f.stem[3:]}-1.png")


if __name__ == "__main__":
    main()
