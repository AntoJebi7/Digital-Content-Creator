#!/usr/bin/env python3
"""Trace one colour of a logo crop into an SVG path (ref units = crop pixels), for "fill" elements
whose shapes are organic or detailed (animals, swooshes, monograms, emblems).

    python3 trace_mask.py CROP.png --color "#0E5BB5" [--tol 60] [--box x0 y0 x1 y1] [--smooth 1.0]
    python3 trace_mask.py CROP.png --dark            # every pixel darker than the background

Prints JSON: {"svg": "M ...", "bbox": [x0, y0, x1, y1], "pixels": n}. Use it as
{"type": "fill", "svg": ..., "fill_rule": "evenodd", "color": ..., "reveal": ...}.
Trace each colour separately so each can animate on its own. Needs: pip install potracer
"""
import argparse
import json

import numpy as np
from PIL import Image


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("crop")
    ap.add_argument("--color")
    ap.add_argument("--dark", action="store_true")
    ap.add_argument("--tol", type=float, default=60.0, help="RGB distance that still counts as the colour")
    ap.add_argument("--box", type=float, nargs=4, help="only trace inside x0 y0 x1 y1")
    ap.add_argument("--smooth", type=float, default=1.0, help="potrace alphamax: 0 = sharp corners, 1.3 = very round")
    ap.add_argument("--turd", type=int, default=6, help="ignore specks smaller than this many pixels")
    a = ap.parse_args()

    import potrace  # potracer

    img = np.asarray(Image.open(a.crop).convert("RGB")).astype(np.float32)
    if a.dark:
        lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
        bg = np.median(np.concatenate([lum[0], lum[-1], lum[:, 0], lum[:, -1]]))
        ink = lum < bg - 60
    else:
        c = a.color.lstrip("#")
        rgb = np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
        ink = np.linalg.norm(img - rgb, axis=2) < a.tol
    if a.box:
        x0, y0, x1, y1 = map(int, a.box)
        m = np.zeros_like(ink)
        m[y0:y1, x0:x1] = True
        ink &= m
    if not ink.any():
        raise SystemExit("no pixels matched: check --color / --tol / --box")
    # potracer traces the False cells, so hand it the inverse of the ink mask
    plist = potrace.Bitmap(~ink).trace(turdsize=a.turd, alphamax=a.smooth, opticurve=True, opttolerance=0.2)
    f = lambda p: f"{p.x:.2f} {p.y:.2f}"
    d = []
    for curve in plist:
        d.append(f"M {f(curve.start_point)}")
        for s in curve.segments:
            if s.is_corner:
                d.append(f"L {f(s.c)} L {f(s.end_point)}")
            else:
                d.append(f"C {f(s.c1)} {f(s.c2)} {f(s.end_point)}")
        d.append("Z")
    ys, xs = np.nonzero(ink)
    print(json.dumps({"svg": " ".join(d), "bbox": [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                      "pixels": int(ink.sum())}))


if __name__ == "__main__":
    main()
