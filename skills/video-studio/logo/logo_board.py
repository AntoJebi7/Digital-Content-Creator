#!/usr/bin/env python3
"""Render a logo concept board (grid of numbered, labelled concepts) plus each concept as a
transparent PNG and an outlined, editable SVG. Every concept is an ordinary logo config, so the
one the user picks goes straight into logo_intro.py for the intro video.

    python3 logo_board.py BOARD.json OUTDIR [--cols 4] [--width 1920]

BOARD.json: {"title": "optional heading", "concepts": [{"label": "Fineline", "config": "01-fineline.json"}, ...]}
(config paths are relative to BOARD.json; a concept may also inline its config under "config").
"""
import json
import pathlib
import sys
import tempfile

import skia

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from logo_intro import Intro, TextLine, color  # noqa: E402


def main():
    args = sys.argv[1:]
    board_path, outdir = pathlib.Path(args[0]), pathlib.Path(args[1])
    cols = int(args[args.index("--cols") + 1]) if "--cols" in args else 4
    width = int(args[args.index("--width") + 1]) if "--width" in args else 1920
    board = json.loads(board_path.read_text(encoding="utf-8"))
    outdir.mkdir(parents=True, exist_ok=True)
    concepts = board["concepts"]
    intros = []
    for c in concepts:
        cfg = c["config"]
        if isinstance(cfg, dict):
            tmp = pathlib.Path(tempfile.mkdtemp()) / "c.json"
            tmp.write_text(json.dumps(cfg), encoding="utf-8")
            intros.append(Intro(tmp))
        else:
            intros.append(Intro(board_path.parent / cfg))

    rows = (len(concepts) + cols - 1) // cols
    tile_w = width // cols
    tile_h = int(tile_w * 0.68)
    head = 110 if board.get("title") else 30
    H = head + rows * tile_h + 30
    surf = skia.Surface(width, H)
    label_line = lambda s: TextLine({"text": s, "family": "Montserrat", "weight": 600, "cap_height": 11, "baseline": 0})
    with surf as cv:
        cv.clear(color("#FFFFFF"))
        if board.get("title"):
            tl = TextLine({"text": board["title"].upper(), "family": "Montserrat", "weight": 700, "cap_height": 20, "baseline": 0})
            xs = tl.layout(4.0)
            for i, x in enumerate(xs):
                gp = tl.glyph_path(i, width / 2 + x, 66)
                if gp:
                    cv.drawPath(gp, skia.Paint(AntiAlias=True, Color=color("#1A1A1A")))
        sep = skia.Paint(AntiAlias=True, Color=color("#E4E4E7"), StrokeWidth=1.2, Style=skia.Paint.kStroke_Style)
        for i, (c, intro) in enumerate(zip(concepts, intros)):
            r, k = divmod(i, cols)
            x0, y0 = k * tile_w, head + r * tile_h
            cv.save()
            cv.translate(x0, y0)
            cv.clipRect(skia.Rect(0, 0, tile_w, tile_h))
            intro.draw_static(cv, tile_w, tile_h * 0.80, pad=0.13)
            cv.restore()
            lab = label_line(f"{i + 1}. {c['label']}".upper())
            for j, x in enumerate(lab.layout(2.4)):
                gp = lab.glyph_path(j, x0 + tile_w / 2 + x, y0 + tile_h * 0.88)
                if gp:
                    cv.drawPath(gp, skia.Paint(AntiAlias=True, Color=color("#2B2B30")))
            if k < cols - 1:
                cv.drawLine(x0 + tile_w, y0 + 24, x0 + tile_w, y0 + tile_h - 24, sep)
            if r < rows - 1:
                cv.drawLine(x0 + 24, y0 + tile_h, x0 + tile_w - 24, y0 + tile_h, sep)
            slug = c["label"].lower().replace(" ", "-")
            intro.png(outdir / f"{i + 1:02d}-{slug}.png", px=1600, transparent=True)
            intro.svg(outdir / f"{i + 1:02d}-{slug}.svg")
    surf.makeImageSnapshot().save(str(outdir / "board.png"), skia.kPNG)
    print("wrote", outdir / "board.png", f"+ {len(concepts)} PNG/SVG pairs")


if __name__ == "__main__":
    main()
