#!/usr/bin/env python3
"""Turn recordings, screenshots and clips into a finished product demo.

  python polish.py PROJECT [--style window|angle|split|dive] [--format 16:9 | 9:16 | 4:5 | any ratio | 1200x628] [--fps 30] [--out FILE] [--stills 1.2,4,9]

Reads PROJECT/edit.json (scene order) and PROJECT/brand/brand.json (colours, font, words).
Draws the pointer again, moves the camera to what matters, writes the captions and adds click sounds.
Needs: ffmpeg, and  pip install numpy skia-python fonttools brotli
"""
import argparse, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile, wave
import numpy as np, skia

def canvas(text):
    """'16:9', '4:5', '21:9' or exact pixels like '1200x628'. Returns the drawing size and the size of the finished file."""
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([:x])\s*(\d+(?:\.\d+)?)", text.strip().lower())
    if not m or not float(m[1]) or not float(m[3]): die(f"cannot read the size '{text}'. Use a ratio like 4:5 or pixels like 1200x628")
    a, b = float(m[1]), float(m[3])
    if not 1 / 4 <= a / b <= 4: die("shapes longer than 4 to 1 leave no room for a screen and words")
    k = 1080 / min(a, b); W, H = (2 * round(v * k / 2) for v in (a, b))   # always drawn with a short side of 1080
    return (W, H), ((2 * round(a / 2), 2 * round(b / 2)) if m[2] == "x" else (W, H))


STYLES = ("window", "angle", "split", "dive")
RGBA = skia.kRGBA_8888_ColorType


def layout(style, size):
    """Where the screen (x, y, w, h) and the words (x, y, size, widest line) go, for any shape."""
    W, H = size; wide = W / H > 1.2
    if style == "split":
        if wide: return (W * .45, 0, W * .55, H), (W * .055, H * .5, min(104, W * .058), W * .36)
        return (0, H * .4, W, H * .6), (W * .08, H * .22, min(104, H * .068), W * .84)
    if style in ("angle", "dive"): return (0, 0, W, H), (W * .05, H * (.9 if wide else .82), 54 if wide else 62, W * .84)
    if wide: h = H * .8; w = min(W * .84, h * 1.78); return ((W - w) / 2, H * .06, w, h), (W / 2, H * .937, 46, W * .8)
    size = min(74, H * .047); y = H * (.115 + .06 * clamp((H / W - 1) / .78)); top = y + size * .95; w = W * .9
    return ((W - w) / 2, top, w, min(H * (.955 - .1 * clamp((H / W - 1) / .78)) - top, w * 1.25)), (W / 2, y, size, W * .87)


HERE = pathlib.Path(__file__).resolve().parent
FONT = HERE.parents[1] / "social-design/fonts/Onest-800.woff2"
R = 48000


def die(m): sys.exit("polish: " + m)
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def out(u): u = clamp(u); return 1 - (1 - u) ** 4
def inout(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
def colour(h, a=1.): h = h.lstrip("#"); return skia.Color(*(int(h[i:i + 2], 16) for i in (0, 2, 4)), int(255 * a))


def typeface(path):
    data = pathlib.Path(path).read_bytes()
    if data[:4] in (b"wOF2", b"wOFF"):                                    # skia reads plain fonts only
        import io
        from fontTools.ttLib import TTFont
        f = TTFont(io.BytesIO(data)); f.flavor = None; b = io.BytesIO(); f.save(b); data = b.getvalue()
    return skia.Typeface.MakeFromData(skia.Data.MakeWithCopy(data)) or die(f"cannot read the font {path}")


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(f)], capture_output=True, text=True)
    if r.returncode: die(f"cannot read {f}: {r.stderr.strip()}")
    j = json.loads(r.stdout); return j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"]["duration"])


class Reader:
    """Frames of a video in order, at our frame rate."""
    def __init__(s, f, fps, start=0.):
        s.w, s.h, _ = probe(f); s.img, s.f, s.fps, s.start = None, f, fps, start; s.open(0)
    def open(s, i):
        s.i = i - 1; s.p = subprocess.Popen(["ffmpeg", "-v", "quiet", "-ss", f"{s.start + i / s.fps:.4f}", "-i", str(s.f), "-vf", f"fps={s.fps}", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE, bufsize=1 << 24)
    def at(s, i):
        if i - s.i > 12: s.close(); s.open(i)                             # far ahead: jump instead of reading everything between
        while s.i < i:
            b = s.p.stdout.read(s.w * s.h * 4)
            if len(b) < s.w * s.h * 4: break
            s.i += 1; s.buf = b
            s.img = None
        if s.img is None: s.img = skia.Image.fromarray(np.frombuffer(s.buf, np.uint8).reshape(s.h, s.w, 4), colorType=RGBA, copy=True)
        return s.img
    def close(s): s.p.stdout.close(); s.p.kill(); s.p.wait()


def stillness(f, fps):
    """True for every frame that looks the same as the one before."""
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"fps={fps},scale=320:180,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(d, np.uint8).reshape(-1, 180 * 320).astype(np.int16)
    return np.r_[False, np.abs(np.diff(a, axis=0)).max(1) < 6]


def read_time(s): return max(1.3, len(s.split()) * .33)


class Scene:
    def __init__(s, d, root, fps, base):
        s.kind, s.d, s.fps, s.say, s.targets, s.moves, s.clicks, s.keys, s.r = d["type"], d, fps, [], [], [], [], [], None
        f = root / d["file"] if d.get("file") else None
        if f and not f.exists(): die(f"scene file is missing: {f}")
        if s.kind == "recording":
            w, h, L = probe(f); ev = f.with_suffix(".events.json"); s.f, s.start = f, 0.
            e = json.loads(ev.read_text(encoding="utf-8")) if ev.exists() else {"viewport": [w, h], "events": []}
            s.vw, s.vh = e["viewport"]; ev = e["events"]; still = stillness(f, fps); n = len(still)
            busy = np.zeros(n, bool)
            for v in ev:
                if v.get("move"): busy[int(v["move"]["from"] * fps):int(v["move"]["to"] * fps) + 4] = True
                if v.get("click"): busy[int(v["click"] * fps) - 2:int((v["click"] + .7) * fps)] = True
                for k in v.get("keys", []): busy[int(k * fps):int((k + .3) * fps)] = True
                if v.get("say"): busy[int(v["start"] * fps):int((v["start"] + read_time(v["say"])) * fps)] = True
            s.idx, run = [], 0                                          # frames to keep: long waits are cut to 0.6 s
            for i in range(n):
                run = run + 1 if still[i] and not busy[i] else 0
                if run <= .6 * fps: s.idx.append(i)
            ix = np.array(s.idx); T = lambda t: float(np.searchsorted(ix, t * fps)) / fps
            s.len = len(ix) / fps
            for v in ev:
                t = T(v["move"]["from"] if v.get("move") else v["start"])
                if v.get("box") or v.get("zoom"): s.targets.append((t, v.get("box"), v.get("zoom")))
                if v.get("move"): m = v["move"]; s.moves.append((T(m["from"]), T(m["to"]), m["a"], m["b"]))
                if v.get("click"): s.clicks.append(T(v["click"]))
                s.keys += [T(k) for k in v.get("keys", [])]
                if v.get("say"): s.say.append([T(v["start"]), s.len, v["say"]])
            for a, b in zip(s.say, s.say[1:]): a[1] = b[0]
            for c in d.get("captions", []): s.say.append([c["at"], c["at"] + c.get("seconds", read_time(c["text"])), c["text"]])
            for c in d.get("focus", []): b = c.get("box"); s.targets.append((c["at"], [b[0] * w, b[1] * h, b[2] * w, b[3] * h] if b else None, c.get("zoom")))
            s.targets.sort(key=lambda x: x[0])
        else:
            s.len = d.get("seconds", 3.)
            if d.get("say"): s.say = [[.15, s.len, d["say"]]]
            if s.kind == "shot":
                s.img = skia.Image.open(str(f)) or die(f"cannot read {f}"); s.vw, s.vh = s.img.width(), s.img.height()
                if d.get("focus"): b = d["focus"]; s.targets = [(.7, [b[0] * s.vw, b[1] * s.vh, b[2] * s.vw, b[3] * s.vh], d.get("zoom"))]
            if s.kind == "clip": w, h, _ = probe(f); s.f, s.vw, s.vh, s.start, s.idx = f, w, h, d.get("start", 0.), range(int(s.len * fps) + 1)
        s.camera(base)

    def camera(s, aspect):
        """One smooth camera path: a soft spring that follows the thing being used."""
        if s.kind in ("title", "end"): return
        bw = min(s.vw, s.vh * aspect); s.bw, s.bh = bw, bw / aspect
        goal = [s.vw / 2, s.vh / 2, 0.]; first = next((b for t, b, z in s.targets if t < 1.5 and b), None)
        if first and s.bw < s.vw - 1: goal[0] = first[0] + first[2] / 2
        pos, vel, s.path, k = np.array(goal), np.zeros(3), [], 0
        for i in range(int(s.len * s.fps) + 2):
            while k < len(s.targets) and s.targets[k][0] <= i / s.fps:
                _, b, z = s.targets[k]; k += 1
                if b:
                    z = z or clamp(.7 * min(s.bw / b[2], s.bh / b[3]), 1, 2.1); goal = [b[0] + b[2] / 2, b[1] + b[3] / 2, math.log(z)]
                else: goal = [s.vw / 2, s.vh / 2, math.log(z or 1)]
            z = math.exp(goal[2]); hw, hh = s.bw / z / 2, s.bh / z / 2
            g = np.array([clamp(goal[0], hw, s.vw - hw), clamp(goal[1], hh, s.vh - hh), goal[2]])
            for _ in range(4): dt = 1 / s.fps / 4; vel += (30 * (g - pos) - 11 * vel) * dt; pos = pos + vel * dt
            z = math.exp(max(0., pos[2])); hw, hh = s.bw / z / 2, s.bh / z / 2
            s.path.append((clamp(pos[0], hw, s.vw - hw), clamp(pos[1], hh, s.vh - hh), z))

    def picture(s, t):
        if s.kind == "shot": return s.img
        if s.r is None: s.r = Reader(s.f, s.fps, s.start)
        return s.r.at(s.idx[min(len(s.idx) - 1, max(0, int(t * s.fps + .5)))])

    def pointer(s, t):
        if not s.moves: return None
        p = s.moves[0][2]
        for a, b, p0, p1 in s.moves:
            if t >= a: u = inout((t - a) / max(.01, b - a)); p = [p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u]
        return p


ARROW = skia.Path(); ARROW.moveTo(0, 0); [ARROW.lineTo(*p) for p in ((0, 17), (4.1, 13.3), (6.7, 19.3), (9.5, 18.1), (6.9, 12.2), (12.3, 12.2))]; ARROW.close()


class Film:
    def __init__(s, root, fmt, fps, style=None):
        s.root, s.fps = root, fps
        s.brand = json.loads((root / "brand/brand.json").read_text(encoding="utf-8")); s.edit = json.loads((root / "edit.json").read_text(encoding="utf-8"))
        s.style = style or s.edit.get("style", "window"); (s.W, s.H), s.size = canvas(fmt); s.win, s.cap = layout(s.style, (s.W, s.H)); s.brand.update(s.edit.get("colours", {}))
        if s.style not in STYLES: die(f"no style called {s.style}. Choose from {', '.join(STYLES)}")
        s.face = typeface(root / "brand" / s.brand["font"] if s.brand.get("font") else FONT)
        s.logo = skia.Image.open(str(root / "brand" / s.brand["logo"])) if s.brand.get("logo") else None
        s.scenes = [Scene(d, root, fps, s.win[2] / s.win[3]) for d in s.edit["scenes"]]; t = 0.
        for c in s.scenes: c.at = t; t += c.len
        s.len = t

    def font(s, size): f = skia.Font(s.face, size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f

    def lines(s, text, font, width):
        rows = []
        for part in text.split("\n"):
            words, row = part.split(), ""
            for w in words:
                if row and font.measureText(row + " " + w) > width: rows.append(row); row = w
                else: row = (row + " " + w).strip()
            rows.append(row)
        if len(rows) == 2 and "\n" not in text:                         # even out two lines
            ws = text.split(); k = min(range(1, len(ws)), key=lambda i: abs(font.measureText(" ".join(ws[:i])) - font.measureText(" ".join(ws[i:]))))
            two = [" ".join(ws[:k]), " ".join(ws[k:])]
            if max(map(font.measureText, two)) <= width: rows = two
        return rows

    def big(s, c, text, t, L, y, size, sub=None):
        """Title or ending: each line slides up from behind its own edge."""
        while size > 40 and len(s.lines(text, s.font(size), s.W * .86)) > (2 if s.W > s.H else 4): size -= 6
        f = s.font(size); rows = s.lines(text, f, s.W * .86); lh = size * 1.06; top = y - lh * len(rows) / 2
        ink = skia.Paint(AntiAlias=True, Color=colour(s.brand["ink"])); leave = inout((t - L + .4) / .4)
        for i, r in enumerate(rows):
            u = out((t - .08 - i * .09) / .6); yy = top + i * lh; c.save(); c.clipRect(skia.Rect.MakeXYWH(0, yy - size * .08, s.W, lh * 1.12))
            c.drawString(r, (s.W - f.measureText(r)) / 2, yy + size * .86 + (1 - u) * lh * 1.2 - leave * lh * 1.25, f, ink); c.restore()
        if sub:
            g = s.font(size * .36); w = g.measureText(sub); u = out((t - .4) / .5); h = size * .82; x = (s.W - w) / 2 - h * .45; yy = top + lh * len(rows) + size * .42
            if u > 0:
                c.save(); c.clipRect(skia.Rect.MakeXYWH(x, yy, (w + h * .9) * u, h)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, yy, w + h * .9, h), h * .2, h * .2), ink)
                c.drawString(sub, (s.W - w) / 2, yy + h * .63, g, skia.Paint(AntiAlias=True, Color=colour(s.brand["ground"]))); c.restore()

    def plane(s, sc, t, cx, cy, z):
        """The screen lying at an angle in space. It turns slowly and never quite squares up."""
        u = inout(t / max(4., sc.len)); a, b, r = (math.radians(v) for v in (34 - 22 * u, -20 + 14 * u, 9 - 6 * u)); k = s.W / sc.bw * 1.12 * z ** .8 * (1 if s.W > s.H else .82); d = s.W * 1.35
        X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
        Q = X @ Y @ Z; lift = np.array([[1, 0, s.W / 2], [0, 1, s.H * .47], [0, 0, 1]]) @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1 / d, 1]])
        A = np.zeros((4, 3)); A[:3, 0], A[:3, 1], A[:3, 2] = Q[:, 0] * k, Q[:, 1] * k, -(Q[:, 0] * cx + Q[:, 1] * cy) * k; A[3, 2] = 1
        return lift @ A

    def pointer(s, c, sc, t, px, py):
        press = 0.
        for q0 in sc.clicks:
            d = t - q0
            if 0 <= d < .55:
                u = out(d / .55); c.drawCircle(px, py, 14 + 46 * u, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7 * (1 - u) + .5, Color=colour(s.brand["accent"], 1 - u)))
            if -.08 <= d < .2: press = max(press, 1 - abs(d - .03) / .17)
        c.save(); c.translate(px, py); g = (2.5 if s.W > s.H else 3.) * (1.25 if s.style != "window" else 1) * (1 - .16 * clamp(press)); c.scale(g, g)
        c.drawPath(ARROW, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.6)))
        c.drawPath(ARROW, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.6, StrokeJoin=skia.Paint.kRound_Join, Color=skia.ColorWHITE)); c.drawPath(ARROW, skia.Paint(AntiAlias=True, Color=skia.Color(18, 18, 20))); c.restore()

    def tilted(s, c, sc, t, dx=0.):
        cx, cy, z = sc.path[min(len(sc.path) - 1, int(t * s.fps + .5))]; img = sc.picture(t); q = img.width() / sc.vw; H = s.plane(sc, t, cx, cy, z); M = skia.Matrix(); M.setAll(*[float(v) for v in (H @ np.diag([1 / q, 1 / q, 1])).ravel()])
        smp = skia.SamplingOptions(skia.FilterMode.kLinear); rr = skia.RRect.MakeRectXY(skia.Rect.MakeWH(img.width(), img.height()), 14 * q, 14 * q)
        def sheet(k):
            k.save(); k.translate(dx, 0); k.concat(M); k.clipRRect(rr, True); k.drawImage(img, 0, 0, smp); k.restore()
        sheet(c)                                                          # sharp, then a soft copy over the far edge
        top = skia.Rect.MakeWH(s.W, s.H * .36); c.save(); c.clipRect(top); far = skia.Paint(ImageFilter=skia.ImageFilters.Blur(9, 9)); c.saveLayer(top, None); c.saveLayer(top, far); c.clear(colour(s.brand["ground"])); sheet(c); c.restore()
        c.drawPaint(skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, s.H * .34)], [skia.ColorBLACK, skia.ColorTRANSPARENT]))); c.restore(); c.restore()
        p = sc.pointer(t)
        if p: v = H @ np.array([p[0], p[1], 1.]); s.pointer(c, sc, t, dx + v[0] / v[2], v[1] / v[2])

    def screen(s, c, sc, t, dx=0.):
        if s.style == "angle": return s.tilted(c, sc, t, dx)
        x, y, w, h = s.win; cx, cy, z = sc.path[min(len(sc.path) - 1, int(t * s.fps + .5))]; img = sc.picture(t); q = img.width() / sc.vw; vw, vh = sc.bw / z, sc.bh / z
        src = skia.Rect.MakeXYWH((cx - vw / 2) * q, (cy - vh / 2) * q, vw * q, vh * q)
        c.drawImageRect(img, src, skia.Rect.MakeXYWH(x + dx, y, w, h), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True))
        p = sc.pointer(t)
        if p is None: return
        k = w / vw; s.pointer(c, sc, t, x + dx + (p[0] - cx + vw / 2) * k, y + (p[1] - cy + vh / 2) * k)

    def caption(s, c, sc, t):
        mx, y, size, width = s.cap
        for a, b, text in sc.say:
            if not (a <= t < b) or not text: continue
            if s.style in ("angle", "dive"): s.tag(c, text, t - a, b - t); continue
            f = s.font(size); rows = s.lines(text, f, width); lh = size * (1.12 if s.style == "window" else 1.02)
            if s.style == "split":                                        # very large, left, one line after another
                for i, r in enumerate(rows):
                    u = out((t - a - i * .08) / .5); yy = y + (i - (len(rows) - 1) / 2) * lh + size * .35; c.save(); c.clipRect(skia.Rect.MakeXYWH(0, yy - size * .86, s.W, size * 1.1))
                    c.drawString(r, mx, yy + (1 - u) * size * 1.2, f, skia.Paint(AntiAlias=True, Color=colour(s.brand["ink"]))); c.restore()
                continue
            y0 = y - (len(rows) - 1) * lh / (1 if s.W <= s.H else 2)
            for i, r in enumerate(rows):
                u = out((t - a - i * .06) / .4); yy = y0 + i * lh; c.save(); c.clipRect(skia.Rect.MakeXYWH(0, yy - size * .95, s.W, size * 1.3))
                c.drawString(r, mx - f.measureText(r) / 2, yy + (1 - u) * size * 1.3, f, skia.Paint(AntiAlias=True, Color=colour(s.brand["ink"]))); c.restore()

    def tag(s, c, text, t, left):
        """Words on a solid label that opens from the left edge."""
        x, y, size, width = s.cap; f = s.font(size); rows = s.lines(text, f, width); w = max(map(f.measureText, rows)); lh = size * 1.1; h = lh * len(rows) + size * .62; u = out(t / .45) * (1 - inout((.22 - left) / .22) if left < .22 else 1)
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y - h, (w + size * 1.1) * u, h)); c.drawRect(skia.Rect.MakeXYWH(x, y - h, w + size * 1.1, h), skia.Paint(Color=colour(s.brand["ground"])))
        for i, r in enumerate(rows): c.drawString(r, x + size * .55, y - h + size * 1.08 + i * lh, f, skia.Paint(AntiAlias=True, Color=colour(s.brand["ink"])))
        c.restore()

    def way_in(s, sc, f, rows, size, lh):
        """The point inside a letter stroke, near the middle, that the camera flies through and how far it must grow to fill the frame."""
        if not hasattr(sc, "hole"):
            a = np.zeros((s.H, s.W, 4), np.uint8); k = skia.Surface(a, colorType=RGBA)
            with k as c:
                for i, r in enumerate(rows): c.drawString(r, (s.W - f.measureText(r)) / 2, s.H / 2 + (i - len(rows) / 2) * lh + size * .8, f, skia.Paint(Color=skia.ColorBLACK))
            I = np.pad((a[..., 3] > 200).astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1); sc.hole = (s.W / 2, s.H / 2, 70.)
            for q in range(int(size * .12), 2, -1):                       # the widest square of solid letter wins
                n = 2 * q + 1; full = I[n:, n:] - I[:-n, n:] - I[n:, :-n] + I[:-n, :-n] == n * n; ys, xs = np.nonzero(full)
                if len(xs):
                    b = np.argmin((xs + q - s.W / 2) ** 2 + (ys + q - s.H / 2) ** 2); x, y = xs[b] + q + .5, ys[b] + q + .5
                    sc.hole = (x, y, 1.08 * max(max(x, s.W - x), max(y, s.H - y)) / q); break
        return sc.hole

    def portal(s, c, sc, t):
        """The title is a window: its letters grow until the screen inside them fills the frame."""
        text = sc.d.get("text", ""); size = s.H * .2 if s.W > s.H else s.W * .17
        while size > 40 and len(s.lines(text, s.font(size), s.W * .9)) > (2 if s.W > s.H else 4): size -= 6
        f = s.font(size); rows = s.lines(text, f, s.W * .9); lh = size * .98; g = inout((t - sc.len + .95) / .95) ** 2
        c.drawColor(colour(s.brand["ink"], .9 * (1 - inout(g / .22))))             # letters stay dark until the camera is on its way in, so a light screen never hides the title
        c.saveLayer(None, None); c.clear(colour(s.brand["ground"])); hole = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kDstOut); hole.setAlphaf(1.)
        ax, ay, Z = s.way_in(sc, f, rows, size, lh)
        c.translate(ax, ay); c.scale(1 + Z * g, 1 + Z * g); c.translate(-ax, -ay)
        for i, r in enumerate(rows):
            u = out((t + .25 - i * .1) / .6); yy = s.H / 2 + (i - len(rows) / 2) * lh; c.save()
            if g == 0: c.clipRect(skia.Rect.MakeXYWH(0, yy - size * .05, s.W, lh * 1.1))
            c.drawString(r, (s.W - f.measureText(r)) / 2, yy + size * .8 + (1 - u) * lh, f, hole); c.restore()
        c.restore()
        if g > .6: c.drawColor(colour(s.brand["ground"], 0))

    def draw(s, c, T):
        i = max(k for k, x in enumerate(s.scenes) if x.at <= T + 1e-6); sc = s.scenes[i]; t = T - sc.at; c.clear(colour(s.brand["ground"]))
        prev = s.scenes[i - 1] if i else None; words = ("title", "end"); nxt = s.scenes[i + 1] if i + 1 < len(s.scenes) else None
        if s.style == "dive" and sc.kind == "title" and nxt and nxt.kind not in words:
            s.window(c, nxt, 0., 0); s.portal(c, sc, t); return
        if sc.kind in words:
            y = s.H * (.5 if sc.kind == "title" else .46)
            if sc.kind == "end" and prev and prev.kind not in words and t < .5: s.window(c, prev, prev.len - .001, s.H * inout(t / .5)); t2 = t - .25
            else: t2 = t - (.25 if sc.kind == "end" else 0)
            if s.logo and sc.kind == "end":
                h = s.H * .11; w = h * s.logo.width() / s.logo.height(); u = out(t2 / .5); y += h * .7
                if u > 0: c.save(); c.translate(s.W / 2, y - h * 2.1); c.scale(.6 + .4 * u, .6 + .4 * u); c.drawImageRect(s.logo, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(AntiAlias=True, Alphaf=u)); c.restore()
            s.big(c, sc.d.get("text", ""), t2, 99 if i == len(s.scenes) - 1 or (nxt and nxt.kind not in words) else sc.len, y, s.H * .135 if s.W > s.H else s.W * .125, sc.d.get("link"))
            if sc.kind == "title" and nxt and nxt.kind not in words and t > sc.len - .5: s.window(c, nxt, 0., s.H * (1 - inout((t - sc.len + .5) / .5)))
            return                                                        # the screen rises over the title, so the frame is never empty
        if prev is None or prev.kind in words: s.window(c, sc, t, 0)
        else: s.window(c, sc, t, 0, prev if t < .5 else None)
        s.caption(c, sc, t)

    def window(s, c, sc, t, dy, prev=None):
        x, y, w, h = s.win; c.save(); c.translate(0, dy); edge = 22 if s.style == "window" else 0; rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), edge, edge)
        if edge: c.drawRRect(rr.makeOffset(0, 14), skia.Paint(AntiAlias=True, Color=colour(s.brand["ink"], .20), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
        c.save(); c.clipRRect(rr, True); u = inout(t / .5) if prev else 1.
        if prev: s.screen(c, prev, prev.len - .001, -w * u)
        s.screen(c, sc, t, w * (1 - u)); c.restore(); c.restore()

    has_music = False
    def bed(s, n):
        """A soft bed of chords with a light pulse, so a film with no music file is not silent between clicks."""
        a = np.zeros(n); beat = 60 / 108; bar = beat * 4; chords = [(146.8, 220, 277.2, 370), (123.5, 185, 220, 293.7), (98, 146.8, 246.9, 370), (110, 164.8, 246.9, 277.2)]
        for i in range(int(n / R / bar) + 1):
            b = int(i * bar * R); m = min(int((bar + .5) * R), n - b)
            if m <= 0: break
            t = np.arange(m) / R; env = np.minimum(1, t / .35) * np.clip((bar + .5 - t) / .5, 0, 1); a[b:b + m] += env * sum(np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 1.004 * t) + .15 * np.sin(4 * np.pi * f * t) for f in chords[i % 4]) * .022
            for q in range(4):
                k = int((i * bar + q * beat) * R); m = min(int(.22 * R), n - k)
                if m > 0: t = np.arange(m) / R; a[k:k + m] += np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 28)))) * np.exp(-t * 17) * (.13 if q % 2 == 0 else .07)
        f = int(1.2 * R); a[:R // 4] *= np.linspace(0, 1, R // 4); e = int(s.len * R); a[max(0, e - f):e] *= np.linspace(1, 0, min(f, e)); a[e:] = 0; return a

    # ---- sound: made here, so there is nothing to license ----
    def sound(s, path):
        n = int(s.len * R) + R // 2; a = np.zeros(n); rng = np.random.default_rng(4)
        def add(t, x, g): i = int(t * R); x = x[:max(0, n - i)]; a[i:i + len(x)] += x * g
        t = np.arange(int(.09 * R)) / R; noise = rng.standard_normal(len(t)); noise = np.convolve(noise, np.ones(5) / 5, "same")
        click = noise * np.exp(-t * 420) * 1.2 + np.sin(2 * np.pi * 1450 * t) * np.exp(-t * 170) * .35 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 75) * .5
        tw = np.arange(int(.5 * R)) / R; nz = np.cumsum(rng.standard_normal(len(tw))); nz -= np.convolve(nz, np.ones(400) / 400, "same"); sweep = nz / np.abs(nz).max() * np.sin(np.pi * tw / .5) ** 3
        for i, c in enumerate(s.scenes):
            if i: add(c.at + .02, sweep, .10)
            for q in c.clicks: add(c.at + q, click, .34); add(c.at + q + .085, click, .15)
            for j, q in enumerate(c.keys): add(c.at + q, np.interp(np.arange(0, len(click), .86 + .07 * (j * 7 % 5)), np.arange(len(click)), click), .10)
        if not s.has_music: a += s.bed(n)
        a = np.tanh(a); w = wave.open(str(path), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((a * 32000).astype("<i2").tobytes()); w.close()


def parts(o, f, fmt, tmp, N):
    """Draw the film in several pieces at once. Uses half the processor cores, so the computer stays usable."""
    n = max(1, min((os.cpu_count() or 2) // 2, 6, N // 45)); cut = [round(N * i / n) for i in range(n + 1)]; jobs = []
    for i in range(n):
        jobs.append(subprocess.Popen([sys.executable, "-X", "utf8", __file__, str(o.project), "--style", f.style, "--format", fmt, "--fps", str(o.fps), "--part", f"{cut[i]},{cut[i + 1]}", "--out", str(tmp / f"{i}.mp4")]))
    if any([j.wait() for j in jobs]): die("a part of the video could not be drawn")
    (tmp / "list.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(n))); return ["-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt")]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("project", type=pathlib.Path); p.add_argument("--style", choices=STYLES); p.add_argument("--format"); p.add_argument("--fps", type=int, default=30); p.add_argument("--out", type=pathlib.Path); p.add_argument("--stills"); p.add_argument("--part", help=argparse.SUPPRESS)
    o = p.parse_args(); root = o.project.resolve(); ex = root / "exports"; ex.mkdir(exist_ok=True)
    if not (root / "edit.json").exists(): die("edit.json is missing. Run: project.py draft PROJECT")
    for fmt in [o.format] if o.format else json.loads((root / "edit.json").read_text(encoding="utf-8")).get("formats", ["16:9"]):
        f = Film(root, fmt, o.fps, o.style); tag = f"{f.style}-{fmt.replace(':', 'x')}"; N = round(f.len * o.fps); px = np.zeros((f.H, f.W, 4), np.uint8); c = skia.Surface(px, colorType=RGBA)
        if o.stills:
            for t in sorted(float(x) for x in o.stills.split(",")):
                with c as k: f.draw(k, min(t, f.len - .01))
                q = ex / f"still-{tag}-{t:05.2f}.png"; skia.Image.fromarray(px, colorType=RGBA, copy=True).save(str(q)); print(q)
        elif o.part:
            a, b = map(int, o.part.split(",")); e = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{f.W}x{f.H}", "-r", str(o.fps), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-threads", "2",
                "-vf", f"scale={f.size[0]}:{f.size[1]}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", str(o.out)], stdin=subprocess.PIPE)
            for i in range(a, b):
                with c as k: f.draw(k, i / o.fps)
                e.stdin.write(px)
            e.stdin.close(); sys.exit(e.wait())
        else:
            dst = o.out or ex / f"{pathlib.Path(root).name}-{tag}.mp4"; tmp = pathlib.Path(tempfile.mkdtemp())
            voice, music = (next(iter(sorted((root / "audio").glob(n + ".*"))), None) for n in ("voice", "music")); f.has_music = bool(voice or music); f.sound(tmp / "fx.wav")
            ins, g, mix = ["-i", str(tmp / "fx.wav")], [], ["[1:a]"]
            if voice: ins += ["-i", str(voice)]; g.append(f"[{len(ins) // 2}:a]aresample=48000,asplit[v][key]"); mix.append("[v]")
            if music:
                ins += ["-stream_loop", "-1", "-i", str(music)]; m = 2 + bool(voice); g.append(f"[{m}:a]aresample=48000,loudnorm=I={-30 if voice else -20},afade=t=in:d=.4,afade=t=out:st={f.len - 1.2:.2f}:d=1.2[mu]")
                if voice: g.append("[mu][key]sidechaincompress=threshold=.03:ratio=5:attack=15:release=350[m]")
                mix.append("[m]" if voice else "[mu]")
            elif voice: g[-1] = g[-1].replace("asplit[v][key]", "anull[v]")
            g.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,apad" + ",loudnorm=I=-14:TP=-1.5" + "[a]")
            subprocess.run(["ffmpeg", "-y", "-v", "error", *parts(o, f, fmt, tmp, N), *ins, "-filter_complex", ";".join(g), "-map", "0:v", "-map", "[a]", "-t", f"{f.len:.3f}", "-c:v", "copy", "-c:a", "aac", "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", str(dst)], check=True); shutil.rmtree(tmp, ignore_errors=True)
            print(f"{dst}  {f.len:.1f} s  {f.size[0]}x{f.size[1]}")
        for x in f.scenes: x.r and x.r.close()


if __name__ == "__main__": main()
