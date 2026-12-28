#!/usr/bin/env python3
"""Present and explain a screenshot instead of posting it plain. Makes a still, a short video, or both.

  python present.py JOB.json --style tour|lens|lift|crop|spec|mosaic|deck|compare [--format 16:9 | 4:5 | any ratio | 1200x628] [--out NAME] [--still-only] [--at SECONDS]

JOB.json: {"image": "shot.png", "headline": "...", "brand": {"ground","ink","accent"},
           "parts": [{"title","text","box":[x,y,w,h] in picture pixels}]}      deck: "images": [...]    compare: "before", "after"
Parts can also come from shot.parts.json, written by the screen-capture skill.
"""
import argparse, json, math, os, pathlib, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, skia
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "promo-video/scripts"))
from polish import FONT, RGBA, canvas, clamp, colour, inout, out, typeface

SMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNearest)
SMALL = pathlib.Path(__file__).resolve().parents[2] / "social-design/fonts/Hanken_Grotesk-500.woff2"
STEP = 2.2


def die(m): sys.exit("present: " + m)
def mix(a, b, u): return [x + (y - x) * u for x, y in zip(a, b)]


class Job:
    def __init__(s, path, fmt):
        j = json.loads(path.read_text(encoding="utf-8")); s.dir = path.parent; (s.W, s.H), s.size = canvas(fmt); s.wide = s.W / s.H > 1.2; s.head = j.get("headline", "")
        s.b = {"ground": "#FFFFFF", "ink": "#17142B", "accent": "#E8461F", **j.get("brand", {})}; s.j = j
        s.big, s.small = typeface(FONT), typeface(SMALL); s.img = s.load(j["image"]) if j.get("image") else None
        side = (s.dir / j["image"]).with_suffix(".parts.json") if j.get("image") else None
        s.parts = j.get("parts") or (json.loads(side.read_text(encoding="utf-8")) if side and side.exists() else [])
        s.ink, s.ground, s.accent = (skia.Paint(AntiAlias=True, Color=colour(s.b[k])) for k in ("ink", "ground", "accent"))

    def load(s, f): im = skia.Image.open(str(s.dir / f)) or die(f"cannot read {f}"); im = im.makeRasterImage(); return im.withDefaultMipmaps() if hasattr(im, 'withDefaultMipmaps') else im
    def font(s, size, big=True): f = skia.Font(s.big if big else s.small, size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f

    def wrap(s, text, f, width):
        rows, row = [], ""
        for w in text.split():
            if row and f.measureText(row + " " + w) > width: rows.append(row); row = w
            else: row = (row + " " + w).strip()
        return rows + [row] if row else rows

    def text(s, c, text, x, y, size, width, u=1., big=True, paint=None, lead=1.06, most=9):
        """Lines rise from behind their own edge. y is the top. Returns the bottom."""
        f = s.font(size, big)
        while len(s.wrap(text, f, width)) > most or any(f.measureText(w) > width for w in text.split()): size *= .94; f = s.font(size, big)
        for i, r in enumerate(s.wrap(text, f, width)):
            v = out(clamp(u * 1.4 - i * .12)); yy = y + i * size * lead; c.save(); c.clipRect(skia.Rect.MakeXYWH(x - 8, yy - size * .06, width + 60, size * 1.2)); c.drawString(r, x, yy + size * .84 + (1 - v) * size * 1.25, f, paint or s.ink); c.restore()
        return y + len(s.wrap(text, f, width)) * size * lead

    def shot(s, c, x, y, w, h, view=None, img=None, r=18, shadow=True):
        """Draw a view [x,y,w,h] of the picture in a rounded frame. Returns a function: picture point to canvas point."""
        img = img or s.img; v = view or [0, 0, img.width(), img.height()]; rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
        if shadow: c.drawRRect(rr.makeOffset(0, 16), skia.Paint(AntiAlias=True, Color=colour(s.b["ink"], .22), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 24)))
        c.save(); c.clipRRect(rr, True); c.drawImageRect(img, skia.Rect.MakeXYWH(*v), skia.Rect.MakeXYWH(x, y, w, h), SMP); c.restore()
        return lambda px, py: (x + (px - v[0]) * w / v[2], y + (py - v[1]) * h / v[3])

    def fit(s, aspect, box=None, room=1.35, img=None):
        """The view with this shape that shows the part and some air around it, kept inside the picture."""
        img = img or s.img; W, H = img.width(), img.height()
        if box is None: w = min(W, H * aspect); return [(W - w) / 2, (H - w / aspect) / 2, w, w / aspect]
        x, y, w, h = box; vw = min(max(w * room, h * room * aspect, W * .28), W, H * aspect); vh = vw / aspect
        return [clamp(x + w / 2 - vw / 2, 0, W - vw), clamp(y + h / 2 - vh / 2, 0, H - vh), vw, vh]

    def step(s, t, lead=.9):
        """Which part is being explained: from, to, how far between, time since it began."""
        k = int(clamp((t - lead) // STEP, -1, len(s.parts) - 1)); since = t - lead - k * STEP
        return max(k - 1, -1), k, inout(since / .75) if k >= 0 else 1., since

    def length(s): return .9 + STEP * len(s.parts) + .5


def tour(j, c, t):
    """The camera visits each part. Everything else goes dark, and a large number and one sentence explain it."""
    c.clear(colour(j.b["ground"])); W, H = j.W, j.H; x, y, w, h = (W * .375, 0, W * .625, H) if j.wide else (0, 0, W, H * .6)
    a, k, u, since = j.step(t); view = lambda i: j.fit(w / h, j.parts[i]["box"] if i >= 0 else None, 1.5); v = mix(view(a), view(k), u)
    at = j.shot(c, x, y, w, h, v, r=0, shadow=False)
    if k >= 0:
        q = lambda i: j.parts[i]["box"] if i >= 0 else [0, 0, j.img.width(), j.img.height()]; b = mix(q(a), q(k), u); p0, p1 = at(b[0], b[1]), at(b[0] + b[2], b[1] + b[3]); pad = 14
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h)); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(p0[0] - pad, p0[1] - pad, p1[0] + pad, p1[1] + pad), 18, 18), skia.ClipOp.kDifference, True); c.drawColor(colour(j.b["ink"], .62 * (u if a < 0 else 1))); c.restore()
    tx, tw = W * .05, (W * .29 if j.wide else W * .86); ty = H * .2 if j.wide else H * .635
    if k < 0: j.text(c, j.head, tx, ty, 92 if j.wide else 84, tw, t / .7); return
    p = j.parts[k]; e = clamp(since / .6); size = 210 if j.wide else 130; f = j.font(size); c.save(); c.clipRect(skia.Rect.MakeXYWH(tx, ty, tw, size * .84)); c.drawString(str(k + 1), tx, ty + size * .8 + (1 - out(e)) * size, f, j.accent); c.restore()
    yy = j.text(c, p["title"], tx, ty + size * .98, 66, tw, e); j.text(c, p["text"], tx, yy + 18, 34, tw, clamp((since - .15) / .6), False, lead=1.32)
    for i in range(len(j.parts)): c.drawRect(skia.Rect.MakeXYWH(tx + i * 74, H * .93, 60, 8), skia.Paint(Color=colour(j.b["ink"], .22))); c.drawRect(skia.Rect.MakeXYWH(tx + i * 74, H * .93, 60 * (1 if i < k else clamp(since / STEP) if i == k else 0), 8), j.ink)


def lens(j, c, t):
    """A large magnifying glass travels over a softened screen and stops at each part."""
    c.clear(colour(j.b["ground"])); W, H = j.W, j.H; v = j.fit(W / H); s = W / v[2]; 
    if not hasattr(j, "soft"):                                            # the soft background never changes, so draw it once
        sf = skia.Surface.MakeRasterN32Premul(W, H); k = sf.getCanvas(); k.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(7, 7))); j.shot(k, 0, 0, W, H, v, r=0, shadow=False); k.restore(); k.drawColor(colour(j.b["ground"], .56)); j.soft = sf.makeImageSnapshot()
    c.drawImage(j.soft, 0, 0)
    a, k, u, since = j.step(t); R = H * .3 if j.wide else W * .36
    def spot(i):
        if i < 0: return [v[0] + v[2] * .5, v[1] + v[3] * .5]
        b = j.parts[i]["box"]; return [clamp(b[0] + b[2] / 2, v[0], v[0] + v[2]), clamp(b[1] + b[3] / 2, v[1], v[1] + v[3])]
    zoom = lambda i: clamp(R * 1.75 / max(j.parts[i]["box"][2], j.parts[i]["box"][3]), s * 1.35, s * 3.4) if i >= 0 else s * 1.35
    p, z = mix(spot(a), spot(k), u), zoom(a) + (zoom(k) - zoom(a)) * u; e = out(t / .7)
    def place(i): x, y = (spot(i)[0] - v[0]) * s, (spot(i)[1] - v[1]) * s; return [clamp(x, R * 1.12, W - R * 1.12), clamp(y, R * 1.1, H - R * 1.25)]
    cx, cy = mix(place(a), place(k), u); cy -= math.sin(math.pi * u) * 60; r = R * e
    c.drawCircle(cx + 10, cy + 30, r, skia.Paint(AntiAlias=True, Color=colour(j.b["ink"], .35), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34)))
    c.save(); m = skia.Path(); m.addCircle(cx, cy, r); c.clipPath(m, True); c.translate(cx, cy); c.scale(z, z); c.translate(-p[0], -p[1]); c.drawImage(j.img, 0, 0, SMP); c.restore()
    c.drawCircle(cx, cy, r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=16, Color=colour(j.b["ink"])))
    q = j.parts[k] if k >= 0 else {"title": j.head, "text": ""}; e = clamp((since - .35) / .5) if k >= 0 else clamp(t / .6); size = 58; f = j.font(size); g = j.font(33, False); tw = W * .33 if j.wide else W * .84
    rows, more = j.wrap(q["title"], f, tw), j.wrap(q["text"], g, tw); w = max([f.measureText(r) for r in rows] + [g.measureText(r) for r in more]) + 68; h = len(rows) * size * 1.06 + len(more) * 44 + 56 + (12 if more else 0)
    x = (cx + R * .72 if cx < W / 2 else cx - R * .72 - w) if j.wide else (W - w) / 2; y = clamp(cy + R * .5, 40, H - h - 50) if j.wide else H - h - 90; x = clamp(x, 40, W - w - 40)
    if e > 0: c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w * out(e), h)); c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), j.ink); yy = j.text(c, q["title"], x + 34, y + 26, size, tw + 4, 1, paint=j.ground); j.text(c, q["text"], x + 34, yy + 12, 33, tw + 4, 1, False, j.ground, 1.33); c.restore()


def lift(j, c, t):
    """The screen lies at an angle. Its parts rise off it one after another, each with a line to its name."""
    c.clear(colour(j.b["ground"])); W, H = j.W, j.H; I = j.img; u = inout(t / j.length()); a, r = math.radians(52 - 5 * u), math.radians(-30 + 12 * u); k = (W * .62 if j.wide else W * .86) / I.width(); d = W * 2.4
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Z = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]); Q = X @ Z
    L = np.array([[1, 0, W * (.5 if j.wide else .5)], [0, 1, H * (.64 if j.wide else .66)], [0, 0, 1]]) @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1 / d, 1]])
    def at(z): A = np.zeros((4, 3)); A[:3, 0], A[:3, 1] = Q[:, 0] * k, Q[:, 1] * k; A[:3, 2] = Q @ np.array([-I.width() / 2 * k, -I.height() / 2 * k, z]); A[3, 2] = 1; return L @ A
    def mat(z): m = skia.Matrix(); m.setAll(*[float(q) for q in at(z).ravel()]); return m
    def pt(x, y, z): q = at(z) @ np.array([x, y, 1.]); return q[0] / q[2], q[1] / q[2]
    e0 = out(t / .8); c.save(); c.translate(0, (1 - e0) * H * .7); c.save(); c.concat(mat(0)); full = skia.RRect.MakeRectXY(skia.Rect.MakeWH(I.width(), I.height()), 30, 30)
    c.drawRRect(full.makeOffset(30, 60), skia.Paint(AntiAlias=True, Color=colour(j.b["ink"], .3), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 50))); c.clipRRect(full, True); c.drawImage(I, 0, 0, SMP)
    ups = [out((t - .9 - i * .8) / .8) for i in range(len(j.parts))]
    for p, e in zip(j.parts, ups):
        if e > 0: b = skia.Rect.MakeXYWH(*p["box"]); c.drawRect(b, skia.Paint(Color=colour(j.b["ink"], .55 * e)))
    c.restore(); order = sorted(range(len(j.parts)), key=lambda i: pt(j.parts[i]["box"][0], j.parts[i]["box"][1], 0)[1])
    for i in order:
        p, e = j.parts[i], ups[i]
        if e <= 0: continue
        b = p["box"]; z = (150 + 34 * i) * e; c.save(); c.concat(mat(z)); rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(*b), 22, 22); c.drawRRect(rr.makeOffset(18, 40), skia.Paint(AntiAlias=True, Color=colour(j.b["ink"], .28 * e), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34))); c.clipRRect(rr, True); c.drawImage(I, 0, 0, SMP); c.restore()
    c.restore(); n = len(j.parts); f = j.font(40 if j.wide else 36); spots = sorted(range(n), key=lambda i: pt(j.parts[i]["box"][0] + j.parts[i]["box"][2] / 2, j.parts[i]["box"][1], 150 + 34 * i)[0 if j.wide else 1])
    j.text(c, j.head, W * .05, H * .065, 84 if j.wide else 78, W * .8, t / .8, most=2)
    for col, i in enumerate(spots):
        p, e = j.parts[i], clamp((t - 1.25 - i * .8) / .6)
        if e <= 0: continue
        b = p["box"]; ax, ay = pt(b[0] + b[2] / 2, b[1] + 6, 150 + 34 * i); lx, ly = (W * (.1 + .84 * (col + .5) / n), H * .235) if j.wide else (W * .1, H * (.2 + .07 * col)); w = f.measureText(p["title"]); lx = clamp(lx - w / 2, 40, W - w - 40)
        x0, y0 = clamp(ax, lx, lx + w), ly + 22; c.drawLine(x0, y0, x0 + (ax - x0) * out(e), y0 + (ay - y0) * out(e), skia.Paint(AntiAlias=True, StrokeWidth=4, Color=colour(j.b["ink"]))); c.drawCircle(ax, ay, 9 * clamp(e * 3 - 2), j.accent); j.text(c, p["title"], lx, ly - 36, f.getSize(), w + 4, e)


def crop(j, c, t):
    """No whole screen at all: one detail, enormous, running off the edge, with one short line beside it."""
    W, H = j.W, j.H; n = len(j.parts); k = int(clamp(t // STEP, 0, n - 1)); since = t - k * STEP; g = [j.b["ground"], j.b["accent"], j.b["ink"]]; fg = [j.b["ink"], j.b["ink"], j.b["ground"]]
    def panel(i, q, dy):
        c.save(); c.translate(0, dy); c.clipRect(skia.Rect.MakeWH(W, H)); c.drawPaint(skia.Paint(Color=colour(g[i % 3]))); p = j.parts[i]; w, h = (W * .66, H * .86) if j.wide else (W * .94, H * .56); left = i % 2 and j.wide
        x, y = ((-W * .04 if left else W * .43), H * .22) if j.wide else (W * .12, H * .5); s = 1.06 - .06 * out(q / 1.6); v = j.fit(w / h, p["box"], 1.12 * s); j.shot(c, x + (1 - out(q / .8)) * (-1 if left else 1) * W * .25, y, w, h, v, r=26)
        tx = W * .66 if left else W * .05; tw = W * .3 if left else (W * .34 if j.wide else W * .88); pn = skia.Paint(AntiAlias=True, Color=colour(fg[i % 3])); yy = j.text(c, p["title"], tx, H * (.24 if j.wide else .07), 118 if j.wide else 122, tw, q / .8, paint=pn, lead=.98, most=4); j.text(c, p["text"], tx, yy + 26, 38, tw, clamp((q - .2) / .7), False, pn, 1.3); c.restore()
    if k and since < .6: panel(k - 1, STEP, -H * inout(since / .6)); panel(k, since, H * (1 - inout(since / .6)))
    else: panel(k, since if k else since + .35, 0)


def spec(j, c, t):
    """A drawing sheet: thin lines run from each part to numbered notes in the margin."""
    paper, W, H = j.b.get("paper", "#F3F0E7"), j.W, j.H; c.clear(colour(paper)); faint = skia.Paint(StrokeWidth=1, Color=colour(j.b["ink"], .1))
    for x in range(0, W, 60): c.drawLine(x, 0, x, H, faint)
    for y in range(0, H, 60): c.drawLine(0, y, W, y, faint)
    A = j.img.width() / j.img.height(); w = W * .54 if j.wide else W * .84; h = w / A; x, y = ((W - w) / 2, H * .29) if j.wide else ((W - w) / 2, H * .21); e = out(t / .7); c.save(); c.clipRect(skia.Rect.MakeXYWH(x - 60, y - 60, (w + 120) * e, h + 140)); at = j.shot(c, x, y, w, h, r=6); c.restore()
    j.text(c, j.head, W * .05 if j.wide else W * .08, H * .06, 82 if j.wide else 74, W * .84, t / .7, most=2); n = len(j.parts); mid = j.img.width() / 2; middle = lambda i: j.parts[i]["box"][0] + j.parts[i]["box"][2] / 2
    left = [i for i in range(n) if middle(i) < mid]; right = [i for i in range(n) if i not in left]
    while len(left) > len(right) + 2: left.sort(key=middle); right.append(left.pop())
    while len(right) > len(left) + 2: right.sort(key=middle); left.append(right.pop(0))
    for g in (left, right): g.sort(key=lambda i: j.parts[i]["box"][1])
    f = j.font(30)
    for i, p in enumerate(j.parts):
        q = t - .7 - i * .6
        if q <= 0: continue
        b = p["box"]; L = i in left; r = (left if L else right).index(i); x0, y0 = at(b[0], b[1]); x1, y1 = at(b[0] + b[2], b[1] + b[3]); u = inout(q / .5); per = skia.Path(); per.addRect(skia.Rect(x0, y0, x1, y1)); m = skia.PathMeasure(per, True); seg = skia.Path(); m.getSegment(0, m.getLength() * u, seg, True); c.drawPath(seg, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=colour(j.b["accent"])))
        v = inout((q - .35) / .45); e = clamp((q - .6) / .5)
        if j.wide:                                                        # a line runs from the part to its note in the margin
            tw = W * .17; tx = W * .03 if L else W * .8; ty = H * (.32 + .3 * r); sx, sy = (x0 if L else x1), clamp(ty + 26, y0 + 12, y1 - 12); ex, ey = (tx + tw + 8 if L else tx - 14), ty + 26; mx = x - 26 if L else x + w + 26
            P = skia.Path(); P.moveTo(sx, sy); [P.lineTo(*z) for z in [(mx, sy), (mx, ey), (ex, ey)]]; m = skia.PathMeasure(P, False); seg = skia.Path(); m.getSegment(0, m.getLength() * v, seg, True); c.drawPath(seg, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, Color=colour(j.b["ink"])))
            if v > 0: c.drawCircle(sx, sy, 6, j.accent)
            yy = j.text(c, p["title"], tx, ty, 40, tw, e); j.text(c, p["text"], tx, yy + 8, 27, tw, e, False, lead=1.32); continue
        gap = min(200, (H * .95 - y - h - 50) / n); ty = y + h + 50 + i * gap; tx = W * .08 + 84   # tall shapes: matching numbers
        for bx, by in ((x0, y0), (W * .08 + 26, ty + 26)):
            c.drawCircle(bx, by, 26 * out(v), j.ink); c.drawString(str(i + 1), bx - f.measureText(str(i + 1)) / 2, by + 11, f, j.ground) if v > .5 else None
        yy = j.text(c, p["title"], tx, ty, 44, W * .84 - 84, e, most=1); j.text(c, p["text"], tx, yy + 6, 30, W * .84 - 84, e, False, lead=1.3, most=2)


def mosaic(j, c, t):
    """The whole screen falls into flat blocks of its own colours. Only the part that matters stays real."""
    W, H = j.W, j.H; c.clear(colour(j.b["ground"])); I = j.img
    if not hasattr(j, "tiny"): n = 24; sf = skia.Surface.MakeRasterN32Premul(n, max(1, round(n * I.height() / I.width()))); sf.getCanvas().drawImageRect(I, skia.Rect.MakeWH(sf.width(), sf.height()), SMP); j.tiny = sf.makeImageSnapshot()
    foot = 190 if j.wide else 330; v = j.fit(W / (H - foot)); at = j.shot(c, 0, 0, W, H - foot, v, r=0, shadow=False); a, k, u, since = j.step(t, .7); s = W / v[2]; cell = I.width() / j.tiny.width() * s
    b = lambda i: j.parts[i]["box"] if i >= 0 else v; q = mix(b(a), b(k), u) if k >= 0 else v; p0, p1 = at(q[0], q[1]), at(q[0] + q[2], q[1] + q[3]); keep = skia.Rect(p0[0] - 10, p0[1] - 10, p1[0] + 10, p1[1] + 10)
    if k >= 0: c.save(); c.clipRect(skia.Rect.MakeWH(W, H - foot)); c.clipRect(keep, skia.ClipOp.kDifference, True); o = at(0, 0); c.drawImageRect(j.tiny, skia.Rect.MakeXYWH(o[0], o[1], I.width() * s, I.height() * s), skia.SamplingOptions(skia.FilterMode.kNearest)); c.restore(); c.drawRect(keep, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, Color=colour(j.b["ink"])))
    c.drawRect(skia.Rect.MakeXYWH(0, H - foot, W, foot), j.ground); p = j.parts[k] if k >= 0 else {"title": j.head, "text": ""}; e = clamp(since / .5) if k >= 0 else clamp((t + .3) / .6)
    if j.wide: f = j.font(66); j.text(c, p["title"], W * .04, H - foot + 58, 66, W * .92 if not p["text"] else W * .46, e, most=1); j.text(c, p["text"], W * .54, H - foot + 56, 34, W * .42, e, False, lead=1.3, most=2)
    else: yy = j.text(c, p["title"], W * .06, H - foot + 44, 72, W * .88, e, most=2); j.text(c, p["text"], W * .06, yy + 14, 36, W * .88, e, False, lead=1.3, most=3)


def deck(j, c, t):
    """Several screens stand one behind another. The front one leaves and the next steps forward."""
    if not hasattr(j, "ims"): j.ims = [j.load(f) for f in j.j.get("images") or die('deck needs "images": [...]')]
    W, H = j.W, j.H; c.clear(colour(j.b["ground"])); n = len(j.ims); names = j.j.get("names", []); cyc = 1.7; k = min(int(t // cyc), n - 1); since = t - k * cyc; go = inout((since - cyc + .6) / .6) if k < n - 1 else 0.; w = W * .6 if j.wide else W * .84
    for i in reversed(range(k, n)):
        z = i - k - go; im = j.ims[i]; h = w * im.height() / im.width(); e = out((t + .1 - (i - k) * .12) / .8) if k == 0 else 1.
        if z < 0: x, y, s, al, rot = 0., -(H * 1.05) * (-z) ** 1.4, 1 + .1 * -z, 1., 7 * z
        else: x, y, s, al, rot = (z * W * .055 if j.wide else z * W * .03), -z * H * .085, .87 ** z, 1., 0.
        if z > 3.2: continue
        c.save(); c.translate(W * (.6 if j.wide else .5) + x, H * (.58 if j.wide else .62) + y + (1 - e) * H * .8); c.rotate(rot); c.scale(s, s); j.shot(c, -w / 2, -h / 2, w, h, img=im, r=20); 
        if z > .02: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 20, 20), skia.Paint(AntiAlias=True, Color=colour(j.b["ground"], clamp(z * .34, 0, .8))))
        c.restore()
    j.text(c, j.head, W * .045, H * .08, 78, W * (.24 if j.wide else .9), t / .7)
    if names: m = k + (go > .5); q = names[min(m, len(names) - 1)]; e = clamp((since - (0 if m == k else cyc - .3)) / .5) if m else clamp((t - .3) / .5); j.text(c, q, W * .045, H * (.74 if j.wide else .25), 44, W * (.22 if j.wide else .9), e, False, lead=1.22)


def compare(j, c, t):
    """Before and after on the same spot. A bar crosses once and the new screen takes over."""
    if not hasattr(j, "two"): j.two = [j.load(j.j[k]) if j.j.get(k) else die(f'compare needs "{k}"') for k in ("before", "after")]
    W, H = j.W, j.H; c.clear(colour(j.b["ground"])); A = j.two[1].width() / j.two[1].height(); w = min(W * .9, (H * .7 if j.wide else 9e9) * A); h = w / A; x, y = (W - w) / 2, H * (.235 if j.wide else .36); u = inout((t - .7) / 1.5); X = x + w * (.86 - .72 * u)
    j.shot(c, x, y, w, h, img=j.two[0]); c.save(); c.clipRect(skia.Rect(X, 0, W, H)); j.shot(c, x, y, w, h, img=j.two[1], shadow=False); c.restore(); c.drawRect(skia.Rect.MakeXYWH(X - 5, y - 26, 10, h + 52), j.ink); c.drawCircle(X, y + h / 2, 34, j.ink)
    for d in (-1, 1): p = skia.Path(); p.moveTo(X + d * 8, y + h / 2 - 11); p.lineTo(X + d * 19, y + h / 2); p.lineTo(X + d * 8, y + h / 2 + 11); c.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=colour(j.b["ground"])))
    j.text(c, j.head, x, H * (.065 if j.wide else .09), 82, w, (t + .3) / .7, most=2 if not j.wide else 1); f = j.font(38)
    for word, right in ((j.j.get("before_label", "Before"), False), (j.j.get("after_label", "After"), True)):
        q = f.measureText(word) + 44; xx = X + 30 if right else X - 30 - q
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h)); c.drawRect(skia.Rect.MakeXYWH(xx, y + h - 92, q, 62), j.accent if right else j.ink); c.drawString(word, xx + 22, y + h - 49, f, j.ink if right else j.ground); c.restore()


STYLES = {f.__name__: f for f in (tour, lens, lift, crop, spec, mosaic, deck, compare)}


def same_size(j): return j.size == (j.W, j.H)


def start(path, fmt, style, fps):
    global W_
    j = Job(pathlib.Path(path), fmt); px = np.zeros((j.H, j.W, 4), np.uint8); W_ = j, STYLES[style], fps, px, skia.Surface(px, colorType=RGBA)


def frame(i):
    j, fn, fps, px, sf = W_
    with sf as c: fn(j, c, i / fps)
    return px.tobytes()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("job", type=pathlib.Path); p.add_argument("--style", choices=STYLES, required=True); p.add_argument("--format", default="16:9"); p.add_argument("--out"); p.add_argument("--fps", type=int, default=30); p.add_argument("--still-only", action="store_true"); p.add_argument("--at", type=float)
    o = p.parse_args(); j = Job(o.job.resolve(), o.format); fn = STYLES[o.style]; n = len(j.parts)
    if o.style not in ("deck", "compare") and not (j.img and n): die("this style needs an image and at least one part to explain")
    L = {"lift": 1.9 + .8 * n + .8, "spec": 1.8 + .6 * n + .9, "crop": STEP * n, "deck": 1.7 * len(j.j.get("images", [])), "compare": 3.4}.get(o.style, j.length()); S = {"tour": .9 + STEP * .75, "lens": .9 + STEP * .75, "crop": 1.6, "mosaic": .7 + STEP * .75, "deck": .95, "compare": 1.45}.get(o.style, L - .1)
    out_ = pathlib.Path(o.out or o.job.with_name(f"{o.job.stem}-{o.style}-{o.format.replace(':', 'x')}")); px = np.zeros((j.H, j.W, 4), np.uint8); sf = skia.Surface(px, colorType=RGBA)
    with sf as c: fn(j, c, S if o.at is None else o.at)
    im = skia.Image.fromarray(px, colorType=RGBA, copy=True); im = im if same_size(j) else im.resize(*j.size, skia.SamplingOptions(skia.CubicResampler.Mitchell())); im.save(str(out_.with_suffix(".png"))); print(out_.with_suffix(".png"))
    if o.still_only: return
    e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{j.W}x{j.H}", "-r", str(o.fps), "-i", "-", "-vf", f"scale={j.size[0]}:{j.size[1]}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "16", "-movflags", "+faststart", str(out_.with_suffix(".mp4"))], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(max(1, min((os.cpu_count() or 2) // 2, 6)), initializer=start, initargs=(str(o.job.resolve()), o.format, o.style, o.fps)) as pool:
        N = round(L * o.fps)
        for a in range(0, N, 60):                                         # a few at a time, so memory stays small
            for b in pool.map(frame, range(a, min(N, a + 60))): e.stdin.write(b)
    e.stdin.close()
    if e.wait(): die("ffmpeg could not write the video")
    print(f"{out_.with_suffix('.mp4')}  {L:.1f} s")


if __name__ == "__main__": main()
