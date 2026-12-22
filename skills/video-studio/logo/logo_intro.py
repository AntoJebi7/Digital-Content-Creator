#!/usr/bin/env python3
"""Logo renderer for the video-studio skill (Skia -> ffmpeg).

One JSON config describes a logo as vector elements + text lines in "ref units" (pixels of an enlarged
crop, or any design grid you choose), plus a timeline. The same config is used for:
  * logo intro videos, in any intro style (draftline | neon-pulse | pop-burst | gold-reveal)
  * still renders and SVG export for logo concept boards (see logo_board.py)

    python3 logo_intro.py stills CONFIG.json OUTDIR 0.9 2.4 5.9 [--style neon-pulse] [--size 1080x1920]
    python3 logo_intro.py video  CONFIG.json OUT.mp4 [--style ...] [--size WxH]     # silent; add logo_audio.py
    python3 logo_intro.py png    CONFIG.json OUT.png [--px 1600] [--bg "#FFFFFF" | --transparent]
    python3 logo_intro.py svg    CONFIG.json OUT.svg                                  # outlined, editable
    python3 logo_intro.py size   CONFIG.json

Element types in config["mark"]["elements"]:
  stroke : {"points": [[x,y],...]} or {"svg": "M..."}; "width", "color", "cap" butt|round|square, "join" miter|round
  fill   : {"svg": "M..."} or {"points": [...]}; "color"; "fill_rule": "evenodd" for traced shapes with holes;
           "reveal": grow | pop | wipe | fade, "anchor" (grow) bottom|top|left|right|center, "direction" (wipe)
  image  : {"file": "mark.png", "x","y","w","h"} transparent crop for marks that cannot be traced well
  every element: "start", "dur" (seconds)
Text lines in config["text"]: "text", "family" + "weight" (+ "italic") or "file", "cap_height", "baseline",
  "width" (ink width; tracking is solved to fit), "align" center|left (+ "x"), "color", "anim", "start", "dur", "stagger".
Intro style: config["style"] or --style. Per-style overrides: config["style_overrides"][style] = {...}.
"""
import colorsys
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys

import numpy as np
import skia
import uharfbuzz as hb

CACHE = pathlib.Path(os.environ.get("VIDEO_STUDIO_CACHE", pathlib.Path.home() / ".cache" / "video-studio"))

# ------------------------------------------------------------------ intro styles
INTRO_STYLES = {
    # light, architectural: drafting grid + baseline guide, pen-drawn strokes, letters rise from a baseline mask
    "draftline": dict(bg="radial", bg_in="#FFFFFF", bg_out="#EBF0F7", grid=True, guide=True, stroke="draw",
                      fill="grow", text=["rise", "track"], sheen="#78AFFF", sheen_alpha=0.69, push=0.035),
    # dark, electric: tubes flicker on, double glow + white-hot core, letters buzz on one by one, scanlines
    "neon-pulse": dict(bg="radial", bg_in="#19123A", bg_out="#04030A", grid=False, guide=False, stroke="flicker",
                       fill="flicker", text=["flicker", "flicker"], glow=True, recolor="neon", scanlines=True, fill_outline=True,
                       sheen=None, push=0.03),
    # bright, bouncy: shapes pop with overshoot and confetti bursts, letters bounce in, a camera bump on landing
    "pop-burst": dict(bg="tint", grid=False, guide=False, stroke="draw-fast", fill="pop", text=["bounce", "bounce"],
                      particles="burst", bump=True, sheen=None, push=0.0),
    # cinematic: dark stage, everything in brushed gold, wipe reveals, a slow light sweep with a flare, drifting dust
    "gold-reveal": dict(bg="radial", bg_in="#221C13", bg_out="#050404", grid=False, guide=False, stroke="draw",
                        fill="wipe", text=["fade-up", "track"], recolor="gold", sheen="#FFF4D2", sheen_alpha=0.9,
                        flare=True, particles="dust", push=0.05),
}
GOLD_STOPS = ["#5E4216", "#B8892F", "#F6E3A1", "#C99A3E", "#6E4F1E"]


# ------------------------------------------------------------------ helpers
def hexrgb(c):
    c = c.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def color(c, a=1.0):
    r, g, b = hexrgb(c)
    return skia.Color(r, g, b, int(255 * max(0, min(1, a))))


def mix_hex(a, b, k):
    ra, rb = hexrgb(a), hexrgb(b)
    return "#%02X%02X%02X" % tuple(int(x + (y - x) * k) for x, y in zip(ra, rb))


def neonize(c):
    r, g, b = (v / 255 for v in hexrgb(c))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if s < 0.25 or v < 0.35:      # navy / black / grey ink -> cool white-cyan tube
        return "#BFF4FF"
    r, g, b = colorsys.hsv_to_rgb(h, min(1, max(s, 0.65)), 1.0)
    return "#%02X%02X%02X" % (int(r * 255), int(g * 255), int(b * 255))


def saturation(c):
    r, g, b = (v / 255 for v in hexrgb(c))
    return colorsys.rgb_to_hsv(r, g, b)[1] * colorsys.rgb_to_hsv(r, g, b)[2]


def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def prog(t, start, dur):
    return clamp01((t - start) / max(dur, 1e-6))


def ease_io_cubic(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_io_quart(x):
    return 8 * x ** 4 if x < 0.5 else 1 - (-2 * x + 2) ** 4 / 2


def ease_out_cubic(x):
    return 1 - (1 - x) ** 3


def ease_out_back(x, s=1.5):
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


def lerp(a, b, x):
    return a + (b - a) * x


def hash01(*k):
    h = 2166136261
    for v in k:
        for ch in repr(v):
            h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return (h & 0xFFFFFF) / 0xFFFFFF


def flicker(t, t_on, seed, dur=0.45):
    """neon-tube switch-on: off, a stutter of on/off, then on with a faint mains shimmer."""
    if t < t_on:
        return 0.0
    u = (t - t_on) / dur
    if u >= 1:
        return 0.94 + 0.06 * hash01(seed, int(t * 24))
    return 1.0 if hash01(seed, int((t - t_on) * 30)) < 0.25 + 0.75 * u * u else 0.08


# ------------------------------------------------------------------ fonts (Google Fonts, consistently)
def _fc_files(family):
    try:
        out = subprocess.run(["fc-list", f":family={family}", "file"], capture_output=True, text=True).stdout
    except FileNotFoundError:
        return []
    return [l.split(":")[0].strip() for l in out.splitlines() if l.strip()]


def _instance(path, weight):
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    dst = CACHE / "fonts" / f"{pathlib.Path(path).stem.replace('[', '_').replace(']', '_')}-{weight}.ttf"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        f = TTFont(path)
        lo, hi = {a.axisTag: (a.minValue, a.maxValue) for a in f["fvar"].axes}.get("wght", (weight, weight))
        instancer.instantiateVariableFont(f, {"wght": max(lo, min(hi, weight))}).save(dst)
    return str(dst)


def _fontsource(family, weight, italic=False):
    """Google Fonts files via the Fontsource npm mirror, converted to TTF for Skia/HarfBuzz."""
    from fontTools.ttLib import TTFont
    slug, style = family.lower().replace(" ", "-"), ("italic" if italic else "normal")
    dst = CACHE / "fonts" / f"{slug}-{weight}-{style}.ttf"
    if dst.exists():
        return str(dst)
    root = CACHE / "npm"
    pkg = root / "node_modules" / "@fontsource" / slug
    if not pkg.exists():
        root.mkdir(parents=True, exist_ok=True)
        subprocess.run([shutil.which("npm") or "npm", "install", "--silent", "--no-audit", "--no-fund", "--prefix", str(root),
                        f"@fontsource/{slug}"], check=True)
    files = {}
    for f in (pkg / "files").glob(f"{slug}-latin-*-{style}.woff2"):
        w = f.name.split("-latin-")[1].split("-")[0]
        if w.isdigit():
            files[int(w)] = f
    if not files:
        sys.exit(f"Fontsource has no latin files for {family} ({style})")
    tt = TTFont(str(files[min(files, key=lambda w: abs(w - weight))]))
    tt.flavor = None
    dst.parent.mkdir(parents=True, exist_ok=True)
    tt.save(dst)
    return str(dst)


def resolve_font(spec):
    """{"file": path} or {"family": "Montserrat", "weight": 700, "italic": false} -> a TTF path."""
    if spec.get("file"):
        return spec["file"]
    from fontTools.ttLib import TTFont
    family, weight, italic = spec["family"], int(spec.get("weight", 400)), bool(spec.get("italic", False))
    cands = []
    for f in _fc_files(family):
        if not f.lower().endswith((".ttf", ".otf")):
            continue
        try:
            tt = TTFont(f, lazy=True)
            if (bool(tt["OS/2"].fsSelection & 1) or "italic" in f.lower()) != italic:
                continue
            if "fvar" in tt:
                return _instance(f, weight)
            cands.append((abs(tt["OS/2"].usWeightClass - weight), f))
        except Exception:
            continue
    cands.sort()
    if cands and cands[0][0] <= 50:
        return cands[0][1]
    return _fontsource(family, weight, italic)


class TextLine:
    def __init__(self, cfg):
        self.cfg, self.text = cfg, cfg["text"]
        path = resolve_font(cfg)
        self.tf = skia.Typeface.MakeFromFile(path)
        face = hb.Face(hb.Blob.from_file_path(path))
        self.upem = face.upem
        buf = hb.Buffer()
        buf.add_str(self.text)
        buf.guess_segment_properties()
        hb.shape(hb.Font(face), buf, {"kern": True, "liga": False})
        self.adv = [p.x_advance for p in buf.glyph_positions]
        self.gids = [g.codepoint for g in buf.glyph_infos]
        probe = skia.Font(self.tf, self.upem)
        cap = -probe.getBounds(probe.textToGlyphs("H"))[0].top()
        self.size = cfg["cap_height"] * self.upem / max(1.0, cap)
        self.bounds = self.font().getBounds(self.gids)
        if cfg.get("width"):
            xs = self._xs(0.0)
            ink = (xs[-1] + self.bounds[-1].right()) - (xs[0] + self.bounds[0].left())
            self.track = (cfg["width"] - ink) / max(1, len(self.gids) - 1)
            if self.track < -0.03 * self.size:
                print(f"warning: '{self.text}' is squeezed (tracking {self.track:.1f}); widen 'width' or lower 'cap_height'",
                      file=sys.stderr)
        else:
            self.track = cfg.get("tracking", 0.0)

    def font(self):
        f = skia.Font(self.tf, self.size)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setSubpixel(True)
        f.setHinting(skia.FontHinting.kNone)
        f.setLinearMetrics(True)
        return f

    def _xs(self, track):
        k, x, xs = self.size / self.upem, 0.0, []
        for a in self.adv:
            xs.append(x)
            x += a * k + track
        return xs

    def layout(self, track):
        xs = self._xs(track)
        l, r = xs[0] + self.bounds[0].left(), xs[-1] + self.bounds[-1].right()
        off = l if self.cfg.get("align") == "left" else (l + r) / 2
        return [x - off for x in xs]

    def ink_box(self, ax):
        xs = self.layout(self.track)
        return (ax + xs[0] + self.bounds[0].left(), self.cfg["baseline"] + min(b.top() for b in self.bounds),
                ax + xs[-1] + self.bounds[-1].right(), self.cfg["baseline"] + max(b.bottom() for b in self.bounds))

    def glyph_path(self, i, x, y):
        p = self.font().getPath(self.gids[i])
        if p is None:
            return None
        p.offset(x, y)
        return p


# ------------------------------------------------------------------ geometry
def path_from(el):
    p = skia.Path()
    if "points" in el:
        pts = el["points"]
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        if el.get("closed") or el["type"] == "fill":
            p.close()
    else:
        from svg.path import parse_path, Move, Line, CubicBezier, QuadraticBezier, Arc, Close
        for seg in parse_path(el["svg"]):
            if isinstance(seg, Move):
                p.moveTo(seg.end.real, seg.end.imag)
            elif isinstance(seg, Close):
                p.close()
            elif isinstance(seg, Line):
                p.lineTo(seg.end.real, seg.end.imag)
            elif isinstance(seg, CubicBezier):
                p.cubicTo(seg.control1.real, seg.control1.imag, seg.control2.real, seg.control2.imag,
                          seg.end.real, seg.end.imag)
            elif isinstance(seg, QuadraticBezier):
                p.quadTo(seg.control.real, seg.control.imag, seg.end.real, seg.end.imag)
            elif isinstance(seg, Arc):
                n = max(16, int(seg.length() / 2.5))
                for i in range(1, n + 1):
                    q = seg.point(i / n)
                    p.lineTo(q.real, q.imag)
    if el.get("fill_rule") == "evenodd":
        p.setFillType(skia.PathFillType.kEvenOdd)
    return p


class Element:
    def __init__(self, el, base_dir, idx):
        self.el, self.type, self.idx = el, el["type"], idx
        if self.type == "image":
            self.img = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(str(base_dir / el["file"])))
            self.box = skia.Rect.MakeXYWH(el["x"], el["y"], el["w"], el["h"])
            return
        self.path = path_from(el)
        b = self.path.computeTightBounds()
        pad = el.get("width", 0) / 2 if self.type == "stroke" else 0
        self.box = skia.Rect(b.left() - pad, b.top() - pad, b.right() + pad, b.bottom() + pad)
        if self.type == "stroke":
            it, self.total = skia.PathMeasure(self.path, False), 0.0
            while True:
                self.total += it.getLength()
                if not it.nextContour():
                    break

    @property
    def start(self):
        return self.el.get("start", 0.3)

    @property
    def dur(self):
        return self.el.get("dur", 1.0)

    def trimmed(self, frac):
        if frac >= 1:
            return self.path
        dst = skia.Path()
        want = self.total * frac
        it = skia.PathMeasure(self.path, False)
        while want > 0:
            L = it.getLength()
            it.getSegment(0, min(L, want), dst, True)
            want -= L
            if not it.nextContour():
                break
        return dst

    def stroke_paint(self, shader_or_color, width_mul=1.0):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=self.el.get("width", 10) * width_mul)
        if isinstance(shader_or_color, str):
            p.setColor(color(shader_or_color))
        else:
            p.setShader(shader_or_color)
        p.setStrokeJoin(skia.Paint.kMiter_Join if self.el.get("join", "miter") == "miter" else skia.Paint.kRound_Join)
        p.setStrokeMiter(10)
        p.setStrokeCap({"butt": skia.Paint.kButt_Cap, "round": skia.Paint.kRound_Cap,
                        "square": skia.Paint.kSquare_Cap}[self.el.get("cap", "butt")])
        return p


# ------------------------------------------------------------------ the intro
class Intro:
    def __init__(self, cfg_path, style=None, size=None):
        self.cfg_path = pathlib.Path(cfg_path)
        cfg = json.loads(self.cfg_path.read_text(encoding="utf-8"))
        self.cfg = cfg
        self.style_name = style or cfg.get("style", "draftline")
        if self.style_name not in INTRO_STYLES:
            sys.exit(f"unknown intro style {self.style_name!r}: {', '.join(INTRO_STYLES)}")
        self.S = dict(INTRO_STYLES[self.style_name], **cfg.get("style_overrides", {}).get(self.style_name, {}))
        cv = cfg.get("canvas", {})
        self.W, self.H = cv.get("width", 1920), cv.get("height", 1080)
        if size:
            self.W, self.H = size
        self.fps, self.dur = cv.get("fps", 30), cv.get("duration", 6.0)
        m = cfg.get("mark", {})
        self.els = [Element(e, self.cfg_path.parent, i) for i, e in enumerate(m.get("elements", []))]
        self.texts = [TextLine(t) for t in cfg.get("text", [])]
        boxes = [e.box for e in self.els]
        self.mark_box = skia.Rect(min(b.left() for b in boxes), min(b.top() for b in boxes),
                                  max(b.right() for b in boxes), max(b.bottom() for b in boxes)) if boxes else None
        self.anchor_x = [t.cfg["x"] if t.cfg.get("align") == "left" else
                         t.cfg.get("x", self.mark_box.centerX() if self.mark_box else 0) for t in self.texts]
        allb = [(b.left(), b.top(), b.right(), b.bottom()) for b in boxes] + \
               [t.ink_box(ax) for t, ax in zip(self.texts, self.anchor_x)]
        l, tp = min(b[0] for b in allb), min(b[1] for b in allb)
        r, bt = max(b[2] for b in allb), max(b[3] for b in allb)
        self.block = (l, tp, r, bt)
        fit = cfg.get("fit", {})
        self.scale = min(fit.get("max_w", 0.62) * self.W / (r - l), fit.get("max_h", 0.49) * self.H / (bt - tp))
        self.bcx, self.bcy = (l + r) / 2, (tp + bt) / 2
        cols = [e.el.get("color") for e in self.els if e.el.get("color")] + [t.cfg.get("color", "#000000") for t in self.texts]
        self.accent = max(cols, key=saturation) if cols else "#3366FF"
        self.static = False

    # ---- colours per style
    def ink(self, c, box=None):
        rc = self.S.get("recolor")
        if self.static or not rc:
            return c
        if rc == "neon":
            return neonize(c)
        if rc == "gold":
            l, tp, r, bt = self.block
            return skia.GradientShader.MakeLinear([(l, tp), (r, bt)], [color(s) for s in GOLD_STOPS],
                                                  [0.0, 0.3, 0.5, 0.72, 1.0])
        return c

    def paint_fill(self, c, alpha=1.0):
        ink = self.ink(c)
        p = skia.Paint(AntiAlias=True)
        if isinstance(ink, str):
            p.setColor(color(ink))
        else:
            p.setShader(ink)
        p.setAlphaf(alpha)
        return p

    # ---- background
    def background(self, c, t):
        S = self.S
        if S["bg"] == "tint":
            base = S.get("bg_color") or mix_hex(self.accent, "#FFFFFF", 0.88)
            edge = mix_hex(base, self.accent, 0.10)
            sh = skia.GradientShader.MakeRadial((self.W / 2, self.H * 0.45), max(self.W, self.H) * 0.7, [color(base), color(edge)])
        else:
            sh = skia.GradientShader.MakeRadial((self.W / 2, self.H * 0.46), max(self.W, self.H) * 0.62,
                                                [color(S["bg_in"]), color(S["bg_out"])])
        c.drawPaint(skia.Paint(Shader=sh))
        if S.get("grid"):
            g = self.cfg.get("grid_timing", {"in": [0.0, 0.6], "out": [1.9, 1.2]})
            a = ease_out_cubic(prog(t, *g["in"])) * (1 - ease_io_cubic(prog(t, *g["out"])))
            if a > 0.001:
                gp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.0, Color=color(self.accent))
                gp.setAlphaf(0.055 * a)
                step, x, y = 64, (self.W / 2) % 64, (self.H / 2) % 64
                while x < self.W:
                    c.drawLine(x, 0, x, self.H, gp)
                    x += step
                while y < self.H:
                    c.drawLine(0, y, self.W, y, gp)
                    y += step
        if S.get("particles") == "dust":
            p = skia.Paint(AntiAlias=True, Color=color("#F6E3A1"))
            for i in range(70):
                x = (hash01("dx", i) * self.W + t * (8 + 14 * hash01("vx", i))) % self.W
                y = (hash01("dy", i) * self.H - t * (5 + 10 * hash01("vy", i))) % self.H
                p.setAlphaf(0.10 + 0.25 * hash01("da", i) * (0.6 + 0.4 * math.sin(t * 2 + i)))
                c.drawCircle(x, y, 0.8 + 1.8 * hash01("ds", i), p)

    def overlay(self, c, t):
        if self.S.get("scanlines"):
            p = skia.Paint(Color=color("#000000"))
            p.setAlphaf(0.10)
            for y in range(0, self.H, 4):
                c.drawRect(skia.Rect(0, y, self.W, y + 1.5), p)
        if self.S.get("bg") != "tint":
            sh = skia.GradientShader.MakeRadial((self.W / 2, self.H / 2), math.hypot(self.W, self.H) * 0.6,
                                                [color("#000000", 0), color("#000000", 0.0), color("#000000", 0.35 if self.S.get("recolor") else 0.0)],
                                                [0.0, 0.55, 1.0])
            c.drawPaint(skia.Paint(Shader=sh))

    # ---- logo layers
    def guide(self, c, t):
        gd = self.cfg.get("mark", {}).get("guide")
        if self.static or not gd or not self.mark_box or not self.S.get("guide"):
            return
        g = ease_io_cubic(prog(t, *gd.get("in", [0.10, 0.75])))
        out = ease_io_cubic(prog(t, *gd.get("out", [1.75, 0.55])))
        if g <= 0 or out >= 1:
            return
        half, y, cx = gd.get("half_width", self.mark_box.width() * 0.8) * g, gd.get("y", self.mark_box.bottom()), self.mark_box.centerX()
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.2, Color=color(gd.get("color", self.accent)))
        p.setAlphaf(0.45 * (1 - out))
        c.drawLine(cx - half, y + 1, cx + half, y + 1, p)
        p.setAlphaf(0.45 * (1 - out) * clamp01(g * 3 - 2))
        for sx in (-1, 1):
            c.drawLine(cx + sx * half, y - 7, cx + sx * half, y + 9, p)

    def draw_element(self, c, e, t, core=False):
        el, S = e.el, self.S
        if self.static:
            t = 1e9
        p = prog(t, e.start, e.dur)
        if p <= 0:
            return
        mode = S["stroke"] if e.type == "stroke" else S["fill"]
        if not self.static and el.get("reveal") and e.type != "stroke" and mode not in ("flicker",):
            mode = el["reveal"]
        b = e.box
        if e.type == "stroke":
            ink = "#FFFFFF" if core else self.ink(el.get("color", "#000000"))
            paint = e.stroke_paint(ink, 0.38 if core else 1.0)
            if mode == "flicker" and not self.static:
                paint.setAlphaf(flicker(t, e.start, ("s", e.idx)) * (0.85 if core else 1))
                c.drawPath(e.path, paint)
            else:
                fr = 1.0 if self.static else ease_io_cubic(prog(t, e.start, e.dur * (0.7 if mode == "draw-fast" else 1)))
                c.drawPath(e.trimmed(fr), paint)
            return
        c.save()
        alpha = 1.0
        if self.static:
            pass
        elif mode == "flicker":
            alpha = flicker(t, e.start, ("f", e.idx))
        elif mode == "grow":
            s = ease_out_back(p, 1.3)
            anchor = el.get("anchor", "bottom")
            ax, ay = {"bottom": (b.centerX(), b.bottom()), "top": (b.centerX(), b.top()), "left": (b.left(), b.centerY()),
                      "right": (b.right(), b.centerY()), "center": (b.centerX(), b.centerY())}[anchor]
            c.translate(ax, ay)
            c.scale(s if anchor in ("left", "right", "center") else 1, s if anchor in ("bottom", "top", "center") else 1)
            c.translate(-ax, -ay)
        elif mode == "pop":
            s = ease_out_back(p, 2.2 if S.get("particles") == "burst" else 1.6)
            c.translate(b.centerX(), b.centerY())
            c.rotate((1 - ease_out_cubic(p)) * (-12 if e.idx % 2 else 12))
            c.scale(s, s)
            c.translate(-b.centerX(), -b.centerY())
            alpha = clamp01(p * 3)
        elif mode == "wipe":
            k = ease_io_cubic(p)
            d = el.get("direction", "right")
            c.clipRect({"right": skia.Rect(b.left() - 2, b.top() - 2, lerp(b.left(), b.right(), k) + 2, b.bottom() + 2),
                        "left": skia.Rect(lerp(b.right(), b.left(), k) - 2, b.top() - 2, b.right() + 2, b.bottom() + 2),
                        "down": skia.Rect(b.left() - 2, b.top() - 2, b.right() + 2, lerp(b.top(), b.bottom(), k) + 2),
                        "up": skia.Rect(b.left() - 2, lerp(b.bottom(), b.top(), k) - 2, b.right() + 2, b.bottom() + 2)}[d])
        elif mode == "fade":
            alpha = ease_out_cubic(p)
        if e.type == "image":
            pt = skia.Paint(AntiAlias=True)
            pt.setAlphaf(alpha)
            c.drawImageRect(e.img, e.box, skia.SamplingOptions(skia.CubicResampler.Mitchell()), pt)
        elif self.S.get("fill_outline") and not self.static:
            # neon: a filled shape becomes a glowing tube that traces its outline
            w = max(5.0, 0.03 * max(b.width(), b.height()))
            pt = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w * (0.38 if core else 1.0),
                            Color=color("#FFFFFF" if core else neonize(el.get("color", "#000000"))))
            pt.setStrokeJoin(skia.Paint.kRound_Join)
            pt.setAlphaf(alpha * (0.85 if core else 1))
            c.drawPath(e.path, pt)
        else:
            c.drawPath(e.path, self.paint_fill("#FFFFFF" if core else el.get("color", "#000000"), alpha * (0.5 if core else 1)))
        c.restore()

    def draw_text(self, c, t, core=False):
        anims = self.S["text"]
        for li, (tl, ax) in enumerate(zip(self.texts, self.anchor_x)):
            cfg, font = tl.cfg, tl.font()
            anim = cfg.get("anim") if self.style_name == "draftline" and cfg.get("anim") else anims[min(li, len(anims) - 1)]
            start, dur, base, cap = cfg.get("start", 2.0), cfg.get("dur", 0.6), cfg["baseline"], cfg["cap_height"]
            paint = self.paint_fill("#FFFFFF" if core else cfg.get("color", "#000000"))
            if self.static:
                for i, x in enumerate(tl.layout(tl.track)):
                    gp = tl.glyph_path(i, ax + x, base)
                    if gp:
                        c.drawPath(gp, paint)
                continue
            if anim in ("rise", "bounce", "flicker"):
                xs = tl.layout(tl.track)
                c.save()
                if anim == "rise":
                    c.clipRect(skia.Rect(-1e5, base - cap * 1.6, 1e5, base + max(3, max(b.bottom() for b in tl.bounds) + 3)))
                for i, (ch, x) in enumerate(zip(tl.text, xs)):
                    if ch == " ":
                        continue
                    ts = start + i * cfg.get("stagger", 0.05)
                    if anim == "flicker":
                        a = flicker(t, start + hash01("t", li, i) * 0.45, ("t", li, i), 0.3)
                        if a <= 0:
                            continue
                        pt = self.paint_fill("#FFFFFF" if core else cfg.get("color", "#000000"), a)
                        c.drawTextBlob(skia.TextBlob.MakeFromText(ch, font), ax + x, base, pt)
                        continue
                    pr = prog(t, ts, dur)
                    if pr <= 0:
                        continue
                    if anim == "rise":
                        k = ease_out_cubic(pr)
                        paint.setAlphaf(clamp01(k * 1.6))
                        c.drawTextBlob(skia.TextBlob.MakeFromText(ch, font), ax + x, base + (1 - k) * (cap + 14), paint)
                    else:  # bounce
                        k = ease_out_back(pr, 2.4)
                        w = tl.bounds[i].width()
                        c.save()
                        c.translate(ax + x + w / 2, base)
                        c.scale(k, k)
                        c.translate(-(ax + x + w / 2), -base - (1 - ease_out_cubic(pr)) * cap * 0.6)
                        paint.setAlphaf(clamp01(pr * 4))
                        c.drawTextBlob(skia.TextBlob.MakeFromText(ch, font), ax + x, base, paint)
                        c.restore()
                c.restore()
            else:  # track | fade | fade-up
                pr = ease_out_cubic(prog(t, start, dur))
                if pr <= 0:
                    continue
                track = lerp(tl.track * cfg.get("track_from", 0.25), tl.track, pr) if anim == "track" else tl.track
                dy = (1 - pr) * cap * 0.5 if anim == "fade-up" else 0
                paint.setAlphaf(clamp01(pr * 1.3))
                for ch, x in zip(tl.text, tl.layout(track)):
                    if ch != " ":
                        c.drawTextBlob(skia.TextBlob.MakeFromText(ch, font), ax + x, base + dy, paint)

    def particles_burst(self, c, t):
        if self.S.get("particles") != "burst" or self.static:
            return
        cols = [e.el.get("color", self.accent) for e in self.els] + [self.accent, mix_hex(self.accent, "#FFD23F", 0.6)]
        events = [(e.start + e.dur * 0.55, e.box.centerX(), e.box.centerY(), max(e.box.width(), e.box.height()), i)
                  for i, e in enumerate(self.els)]
        if self.texts:
            tl = self.texts[0]
            l, tp, r, bt = tl.ink_box(self.anchor_x[0])
            events.append((tl.cfg.get("start", 2.0) + 0.35, (l + r) / 2, (tp + bt) / 2, (r - l) * 0.9, 99))
        for t0, x0, y0, size, k in events:
            age = t - t0
            if age < 0 or age > 0.9:
                continue
            for j in range(16):
                a = (j / 16 + 0.35 * hash01("pa", k, j) + 0.13 * k) * math.tau
                d = max(size, 160) * (0.55 + 0.6 * hash01("pd", k, j)) * ease_out_cubic(min(1, age / 0.6))
                r = (14 + 14 * hash01("pr", k, j)) * (1 - age / 0.9) ** 0.6
                pt = skia.Paint(AntiAlias=True, Color=color(cols[(j + k) % len(cols)]))
                if j % 3 == 0:
                    c.save()
                    c.translate(x0 + math.cos(a) * d, y0 + math.sin(a) * d)
                    c.rotate(age * 400 + j * 30)
                    c.drawRoundRect(skia.Rect(-r, -r * 0.45, r, r * 0.45), r * 0.3, r * 0.3, pt)
                    c.restore()
                else:
                    c.drawCircle(x0 + math.cos(a) * d, y0 + math.sin(a) * d, r * 0.6, pt)

    def sheen(self, c, t):
        col = self.S.get("sheen")
        sh = self.cfg.get("sheen")
        if self.static or not col or not sh:
            return
        p = prog(t, sh["start"], sh["dur"])
        if p <= 0 or p >= 1:
            return
        l, tp, r, bt = self.block
        x = lerp(l - 300, r + 300, ease_io_cubic(p))
        band, ang = sh.get("band", 150), math.radians(22)
        dx, dy = math.cos(ang) * band, -math.sin(ang) * band
        a = self.S.get("sheen_alpha", 0.69)
        g = skia.GradientShader.MakeLinear([(x - dx, self.bcy - dy), (x + dx, self.bcy + dy)],
                                           [color(col, 0), color(col, a), color(col, 0)], [0.0, 0.5, 1.0])
        c.drawRect(skia.Rect(-1e5, -1e5, 1e5, 1e5), skia.Paint(Shader=g, BlendMode=skia.BlendMode.kSrcATop))

    def flare(self, c, t):
        sh = self.cfg.get("sheen")
        if self.static or not self.S.get("flare") or not sh:
            return
        p = prog(t, sh["start"], sh["dur"])
        if p <= 0 or p >= 1:
            return
        l, tp, r, bt = self.block
        x, y = lerp(l - 300, r + 300, ease_io_cubic(p)), lerp(tp, bt, 0.35)
        k = math.sin(math.pi * p)
        g = skia.GradientShader.MakeRadial((x, y), 260, [color("#FFF4D2", 0.55 * k), color("#FFB648", 0.12 * k), color("#FFB648", 0)])
        c.drawCircle(x, y, 260, skia.Paint(Shader=g, BlendMode=skia.BlendMode.kPlus))
        s = skia.GradientShader.MakeLinear([(x - 700, y), (x + 700, y)], [color("#FFE7A8", 0), color("#FFF4D2", 0.5 * k), color("#FFE7A8", 0)])
        c.drawRect(skia.Rect(x - 700, y - 1.5, x + 700, y + 1.5), skia.Paint(Shader=s, BlendMode=skia.BlendMode.kPlus))

    def logo(self, c, t, core=False):
        if self.mark_box:
            st = self.cfg.get("mark", {}).get("settle")
            mcx, mcy = self.mark_box.centerX(), self.mark_box.centerY()
            if st and self.texts and not self.static:
                mv = ease_io_quart(prog(t, st["start"], st["dur"]))
                cx, cy, sc = lerp(self.bcx, mcx, mv), lerp(self.bcy, mcy, mv), lerp(st.get("from_scale", 1.14), 1.0, mv)
            else:
                cx, cy, sc = mcx, mcy, 1.0
            c.save()
            c.translate(cx, cy)
            c.scale(sc, sc)
            c.translate(-mcx, -mcy)
            if not core:
                self.guide(c, t)
            for e in self.els:
                self.draw_element(c, e, t, core)
            c.restore()
        self.draw_text(c, t, core)

    def frame(self, c, t):
        self.background(c, t)
        cam = 1.0 + self.S.get("push", 0.035) * (t / self.dur)
        if self.S.get("bump") and self.texts:
            land = self.texts[0].cfg.get("start", 2.0) + 0.3
            cam *= 1 + 0.035 * math.sin(math.pi * prog(t, land, 0.35))
        c.save()
        c.translate(self.W / 2, self.H / 2)
        c.scale(cam * self.scale, cam * self.scale)
        c.translate(-self.bcx, -self.bcy)
        if self.S.get("glow"):
            for sigma, a in ((26, 0.9), (9, 0.9)):
                gp = skia.Paint(ImageFilter=skia.ImageFilters.Blur(sigma, sigma), BlendMode=skia.BlendMode.kPlus)
                gp.setAlphaf(a)
                c.saveLayer(paint=gp)
                self.logo(c, t)
                c.restore()
        c.saveLayer()
        self.logo(c, t)
        if self.S.get("glow"):
            self.logo(c, t, core=True)   # white-hot tube core
        self.sheen(c, t)
        c.restore()
        self.particles_burst(c, t)
        self.flare(c, t)
        c.restore()
        self.overlay(c, t)

    def rgba(self, t):
        surf = skia.Surface(self.W, self.H)
        with surf as c:
            self.frame(c, t)
        return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

    # ---- still / vector output for concept boards
    def draw_static(self, c, px_w, px_h, pad=0.1):
        self.static = True
        l, tp, r, bt = self.block
        s = min(px_w * (1 - 2 * pad) / (r - l), px_h * (1 - 2 * pad) / (bt - tp))
        c.save()
        c.translate(px_w / 2, px_h / 2)
        c.scale(s, s)
        c.translate(-self.bcx, -self.bcy)
        self.logo(c, 1e9)
        c.restore()
        self.static = False

    def png(self, out, px=1600, bg="#FFFFFF", transparent=False):
        l, tp, r, bt = self.block
        w = px
        h = int(px * (bt - tp) / (r - l) * 1.0 + px * 0.2)
        h = max(h, int(px * 0.4))
        surf = skia.Surface(w, h)
        with surf as c:
            c.clear(skia.ColorTRANSPARENT if transparent else color(bg))
            self.draw_static(c, w, h, pad=0.08)
        surf.makeImageSnapshot().save(str(out), skia.kPNG)

    def svg(self, out):
        l, tp, r, bt = self.block
        w, h = 1000, int(1000 * (bt - tp) / (r - l) * 1.16 + 120)
        stream = skia.FILEWStream(str(out))
        c = skia.SVGCanvas.Make((w, h), stream)
        self.draw_static(c, w, h, pad=0.06)
        del c
        stream.flush()


def render_video(intro, out):
    tmp = out[:-4] + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{intro.W}x{intro.H}",
           "-r", str(intro.fps), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(intro.dur * intro.fps))
    for i in range(n):
        proc.stdin.write(intro.rgba(i / intro.fps).tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg failed")
    os.replace(tmp, out)
    print("wrote", out, n, "frames")


def _opt(args, name, default=None):
    return args[args.index(name) + 1] if name in args else default


if __name__ == "__main__":
    args = sys.argv[1:]
    mode, cfg = args[0], args[1]
    size = _opt(args, "--size")
    intro = Intro(cfg, style=_opt(args, "--style"), size=tuple(map(int, size.split("x"))) if size else None)
    rest = [a for i, a in enumerate(args[2:], 2) if not a.startswith("--") and not args[i - 1].startswith("--")]
    if mode == "size":
        print(json.dumps({"scale": intro.scale, "block_ref": intro.block, "canvas": [intro.W, intro.H], "style": intro.style_name}))
    elif mode == "stills":
        from PIL import Image
        outdir = pathlib.Path(rest[0])
        outdir.mkdir(parents=True, exist_ok=True)
        for t in map(float, rest[1:]):
            f = outdir / f"{intro.style_name}_{t:05.2f}.png"
            Image.fromarray(intro.rgba(t)[:, :, :3]).save(f)
            print(f)
    elif mode == "video":
        render_video(intro, rest[0])
    elif mode == "png":
        intro.png(rest[0], px=int(_opt(args, "--px", 1600)), bg=_opt(args, "--bg", "#FFFFFF"), transparent="--transparent" in args)
        print("wrote", rest[0])
    elif mode == "svg":
        intro.svg(rest[0])
        print("wrote", rest[0])
