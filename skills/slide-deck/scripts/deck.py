#!/usr/bin/env python3
"""Build a native, editable PowerPoint deck from a short JSON plan.
Usage: deck.py deck.json out.pptx [--look clear] [--no-embed]. Needs: pip install python-pptx fonttools pillow"""
import argparse, copy, json, pathlib, re, sys
from lxml import etree
from fontTools.ttLib import TTFont
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt
from embed_fonts import embed
from looks import LOOKS, tones, mix, on, readable

HERE = pathlib.Path(__file__).resolve().parent.parent
PX = 6350                       # one pixel of a 1920 x 1080 slide
SMALL = 22                      # nothing on a slide is smaller than this (11 pt)
FONTS, CMAP = {}, {}


def font_file(family, bold):
    f = HERE / 'fonts' / f"{family.replace(' ', '')}-{'Bold' if bold else 'Regular'}.ttf"
    return f if f.exists() else HERE / 'fonts' / f"{family.replace(' ', '')}-Regular.ttf"


def width(text, family, size, bold, track=0):
    k = (family, bold)
    if k not in FONTS: FONTS[k] = ImageFont.truetype(str(font_file(*k)), 200)
    return FONTS[k].getlength(text) * size / 200 * 1.012 + track * len(text)


def wrap(text, family, size, bold, w, track=0):
    out = []
    for para in str(text).split('\n'):
        line = ''
        for word in para.split(' '):
            t = f'{line} {word}' if line else word
            if line and width(t.replace('*', ''), family, size, bold, track) > w: out.append(line); line = word
            else: line = t
        out.append(line)
    return out


def tidy(text, family, size, bold, w, track=0):
    """A narrower width when the last line would hold one lonely word. The number of lines stays the same."""
    L = wrap(text, family, size, bold, w, track); m = lambda q: width(q.replace('*', ''), family, size, bold, track)
    if len(L) < 2 or '\n' in text: return w
    for k in range(100, 54, -2):
        N = wrap(text, family, size, bold, w * k / 100, track)
        if len(N) > len(L): break
        steady = N == wrap(text, family, size, bold, w * k / 100 * 1.05, track)       # PowerPoint may set the text a little narrower than measured
        if steady and m(N[-1]) >= .42 * max(map(m, N)) and len(N[-1].split()) > 1: return w * k / 100
    return w


def solid(text, family):
    """Highlighted pairs and words with a hyphen stay on one line."""
    text = re.sub(r'\*(\S+) (\S+)\*', lambda m: m[0].replace(' ', '\u00a0') if len(m[0]) < 20 else m[0], text)      # two highlighted words stay together
    f = str(font_file(family, False))
    if f not in CMAP: CMAP[f] = TTFont(f).getBestCmap()
    return re.sub(r'(?<=\w)-(?=\w)', '\u2011', text) if 0x2011 in CMAP[f] else text


class Slide:
    """One slide with drawing helpers. All numbers are pixels on a 1920 x 1080 canvas."""
    def __init__(s, deck, spec, kind):
        spec = dict(spec, title=solid(spec.get('title', ''), deck.look['head']))
        s.d, s.x, s.L = deck, spec, deck.look; s.c = tones(deck.brand, kind); s.head, s.body = s.L['head'], s.L['body']; s.mono = s.L.get('mono', s.body)
        s.s = deck.prs.slides.add_slide(deck.layout); s.t = s.s.shapes.title; s.shapes = s.s.shapes; s.n = len(deck.prs.slides)
        f = s.s.background.fill; f.solid(); s.paint(f.fore_color, s.c['bg'])
        if spec.get('notes'): s.s.notes_slide.notes_text_frame.text = spec['notes']

    def paint(s, col, h):
        if h.upper() == s.d.brand.upper(): col.theme_color = MSO_THEME_COLOR.ACCENT_1        # follows the theme, so one change recolours the deck
        else: col.rgb = RGBColor.from_string(h.lstrip('#').upper())

    def text(s, x, y, w, t, size=30, color='ink', bold=False, font=None, align='l', line=1.28, track=0, h=None, anchor='t', shape=None, most=None):
        """Write text and return its height. *Stars* give the brand colour. `most` = lines allowed."""
        font = font or s.body; t = solid(str(t), font); c = s.c.get(color, color); full = w; w = tidy(t, font, size, bold, w, track); x += (full - w) / 2 if align == 'c' else full - w if align == 'r' else 0; L = wrap(t, font, size, bold, w, track); H = len(L) * size * line
        assert size >= SMALL, f'slide {s.n}: text of {size} px is too small: {t[:40]}'
        if most and len(L) > most: s.d.warn(s.n, f'"{t[:50]}" takes {len(L)} lines, the most here is {most}. Shorten it.')
        if h and H > h + 2: s.d.warn(s.n, f'"{t[:50]}" is {round(H - h)} px too tall for its place. Shorten it or split the slide.')
        long = max((width(q.replace('*', ''), font, size, bold, track) for q in L), default=0)
        if long > w * 1.02: s.d.warn(s.n, f'"{max(L, key=len)[:40]}" is wider than its place.')
        b = shape or s.shapes.add_textbox(0, 0, 10, 10); b.left, b.top, b.width, b.height = (Emu(round(v * PX)) for v in (x, y, w, h or H)); s.d.boxes.append((s.n, x, y, w, h or H, t))
        f = b.text_frame; f.word_wrap = True; f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0; f.vertical_anchor = {'t': MSO_ANCHOR.TOP, 'm': MSO_ANCHOR.MIDDLE, 'b': MSO_ANCHOR.BOTTOM}[anchor]
        for i, para in enumerate(str(t).split('\n')):
            p = f.paragraphs[0] if i == 0 else f.add_paragraph(); p.alignment = {'l': PP_ALIGN.LEFT, 'c': PP_ALIGN.CENTER, 'r': PP_ALIGN.RIGHT}[align]; p.line_spacing = Pt(size * line / 2); p.space_before = p.space_after = Pt(0)
            for j, bit in enumerate(para.split('*')):
                if not bit: continue
                r = p.add_run(); r.text = bit; r.font.size = Pt(size / 2); r.font.bold = bold; r.font.name = font; s.paint(r.font.color, s.c['say'] if j % 2 else c)
                e = r._r.get_or_add_rPr()
                if track: e.set('spc', str(round(track * 50)))
                for tag in ('a:ea', 'a:cs'): etree.SubElement(e, qn(tag)).set('typeface', font)
        return H

    def box(s, x, y, w, h, fill=None, line=None, r=0, thick=2, shadow=False, kind=None):
        g = s.shapes.add_shape(kind or (MSO_SHAPE.ROUNDED_RECTANGLE if r else MSO_SHAPE.RECTANGLE), *(Emu(round(v * PX)) for v in (x, y, w, h)))
        if r and not kind: g.adjustments[0] = min(.5, r / min(w, h))
        if fill: g.fill.solid(); s.paint(g.fill.fore_color, s.c.get(fill, fill))
        else: g.fill.background()
        if line: s.paint(g.line.color, s.c.get(line, line)); g.line.width = Pt(thick / 2)
        else: g.line.fill.background()
        s.shade(g._element.spPr, shadow); return g

    def shade(s, pr, show):
        e = etree.SubElement(pr, qn('a:effectLst'))
        if show:
            o = etree.SubElement(e, qn('a:outerShdw'), blurRad=str(46 * PX), dist=str(16 * PX), dir='5400000', algn='t', rotWithShape='0'); k = etree.SubElement(o, qn('a:srgbClr'), val='0A1F18'); etree.SubElement(k, qn('a:alpha'), val='16000')

    def panel(s, x, y, w, h, r=None):
        """The container of this look: a soft shadow, a filled block, a card or only a line on top."""
        r = s.L['radius'] if r is None else r; k = s.L['panel']
        if k == 'rule': s.box(x, y, w, 3, 'ink'); return 0
        s.box(x, y, w, h, 'panel' if k != 'shadow' or s.c['kind'] not in ('white',) else '#FFFFFF', 'line' if k == 'shadow' or s.c['kind'] == 'grey' else None, r, 2, k == 'shadow' and s.c['kind'] == 'white'); return 40

    def picture(s, path, x, y, w, h, focus=(.5, 0), r=None, frame=True, fit='cover'):
        """A picture that fills its place without being stretched. focus = the part to keep, 0..1 from left and top."""
        f = s.d.base / path; im = Image.open(f); a, b = im.size; r = s.L['radius'] if r is None else r
        if fit in ('contain', 'left'): k = min(w / a, h / b); nw, nh = a * k, b * k; x, y, w, h = x + (w - nw) / 2 * (fit == 'contain'), y + (h - nh) / 2 * (fit == 'contain'), nw, nh
        p = s.shapes.add_picture(str(f), *(Emu(round(v * PX)) for v in (x, y, w, h))); k = max(w / a, h / b); cx, cy = 1 - w / (a * k), 1 - h / (b * k)
        p.crop_left, p.crop_right, p.crop_top, p.crop_bottom = cx * focus[0], cx * (1 - focus[0]), cy * focus[1], cy * (1 - focus[1])
        if a < w * .95: s.d.warn(s.n, f'{path} is {a} px wide but shown at {round(w)} px. Use a sharper picture.')
        if r: p.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE; p._element.spPr.find(qn('a:prstGeom')).find(qn('a:avLst')).append(etree.fromstring(f'<a:gd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="adj" fmla="val {round(min(.5, r / min(w, h)) * 100000)}"/>'))
        if frame: s.paint(p.line.color, s.c['line']); p.line.width = Pt(1)
        s.shade(p._element.spPr, frame); p._element.nvPicPr.cNvPr.set('descr', s.x.get('alt') or s.x.get('title', '').replace('*', '')); return x, y, w, h

    def bezel(s, x, y, w, h): s.box(x - 14, y - 14, w + 28, h + 28, '#0C0F0E', r=w * .11 + 14, shadow=True)

    def dot(s, x, y, d, t='', fill='accent', color='on'):
        s.box(x, y, d, d, fill, kind=MSO_SHAPE.OVAL if s.L['radius'] else MSO_SHAPE.RECTANGLE)
        if t: s.text(x, y, d, str(t), max(SMALL, d * .42), color, True, s.mono, 'c', 1.1, h=d, anchor='m')

    def logo(s, x, y, w=170, h=52, align='l'):
        d = s.d.job; f = d.get('logo_dark' if s.c['kind'] in ('dark', 'night', 'brand') else 'logo')
        if f: im = Image.open(s.d.base / f); k = min(w / im.width, h / im.height); s.picture(f, x + (w - im.width * k if align == 'r' else 0), y + (h - im.height * k) / 2, im.width * k, im.height * k, r=0, frame=False)
        else: s.text(x - (300 if align == 'r' else 0), y, w + 300, d['name'], 30, 'ink', True, s.head, align, h=h, anchor='m', track=-.4)

    def title(s, top=84):
        """The claim of the slide, in the place this look keeps for it. Returns the free area below or beside it."""
        t, sub, k, z, L = s.x.get('title', ''), s.x.get('sub'), s.L['title'], s.L['size'], s.L; M = 96; W = 1920 - 2 * M; B = 1000
        put = lambda x, y, w, size=z, color='ink', align='l', most=2: s.text(x, y, w, t, size, color, L['bold'], s.head, align, 1.1, L['track'], shape=s.t, most=most)
        if k == 'rail':
            s.box(M, 96, 400, 8, 'accent'); h = put(M, 132, 430, most=6)
            if sub: s.text(M, 132 + h + 28, 400, sub, 27, 'soft', most=7)
            s.logo(M, 962); return 620, 96, 1204, 888
        if k == 'band':
            h = len(wrap(t, s.head, z, L['bold'], 1440, L['track'])) * z * 1.1; H = max(236, h + 84 + (52 if sub else 0)); g = s.box(0, 0, 1920, H, 'accent')._element; g.getparent().insert(2, g); s.c = dict(s.c, say=s.c['on']); y = (H - h - (52 if sub else 0)) / 2; put(M, y, 1440, color='on')
            if sub: s.text(M, y + h + 14, 1400, sub, 29, 'on', most=1)
            s.c = tones(s.d.brand, s.c['kind']); return M, H + 64, W, B - H - 64
        if k == 'foot':
            h = len(wrap(t, s.head, z, L['bold'], 1420, L['track'])) * z * 1.02; y = B - h; s.text(M, y, 1420, t, z, 'ink', True, s.head, 'l', 1.02, L['track'], shape=s.t, most=2); s.logo(1654, B - 52, align='r')
            if sub: s.text(M, y - 56, 1420, sub, 30, 'soft', most=1)
            return M, 84, W, y - 84 - (100 if sub else 48)
        if k == 'center':
            h = put(260, top - 4, 1400, align='c')
            if sub: h += 18 + s.text(330, top + h + 14, 1260, sub, 31, 'soft', align='c', most=2)
            return M, top + h + 52, W, B - top - h - 52
        if k == 'index':
            s.text(M, 60, 600, s.x.get('label', s.d.job['name']), 23, 'soft', False, s.mono, h=34, anchor='m'); s.text(1524, 60, 300, f'{s.n:02d}', 23, 'soft', False, s.mono, 'r', h=34, anchor='m'); s.box(M, 108, W, 2, 'line'); h = put(M, 138, 1500); y = 138 + h
            if sub: y += 12 + s.text(M, y + 12, 1400, sub, 28, 'soft', most=2)
            return M, y + 48, W, B - y - 48
        s.logo(1654, top + 4, align='r'); h = put(M, top - 6, 1420)
        if sub: h += 12 + s.text(M, top + h + 6, 1400, sub, 30, 'soft', most=2)
        return M, top + h + 44, W, B - top - h - 44

    # ---------- side panels that explain a picture ----------
    def points(s, x, y, w, h, items, style='steps'):
        n = len(items); step = h / n; b = 36 if n < 5 else 31; q = 29 if n < 5 else 26
        for i, it in enumerate(items):
            a, t = (it + ['', ''])[:2] if isinstance(it, list) else (it, ''); Y = y + i * step
            if style == 'steps':
                s.dot(x, Y + 2, 48, i + 1); k = s.text(x + 72, Y + 4, w - 72, a, b, 'ink', True, line=1.2, most=2)
                if t: s.text(x + 72, Y + k + 10, w - 72, t, q, 'soft', line=1.32, h=step - k - 14, most=4)
            elif style == 'timeline':
                if i < n - 1: s.box(x + 12, Y + 22, 4, step, 'line')
                s.dot(x + 2, Y + 8, 24); k = s.text(x + 60, Y, w - 60, a, b + 5, 'ink', True, s.head if s.L['bold'] else s.body, line=1.15, most=1); s.text(x + 60, Y + k + 6, w - 60, t, q, 'soft', line=1.3, h=step - k - 10, most=3)
            elif style == 'facts':
                if i: s.box(x, Y, w, 2, 'line')
                k = s.text(x, Y + 22, w, a, 26, 'soft', line=1.2, most=1); s.text(x, Y + 22 + k + 4, w, t, b + 1, 'ink', True, line=1.18, h=step - k - 30, most=2)
            else: raise SystemExit(f'Unknown panel style: {style}')

    # ---------- layouts ----------
    def cover(s):
        x, k = s.x, s.L['title']; pic = x.get('picture'); w = 860 if pic else 1500; z = min(132, s.L['size'] * 1.75) if pic else min(176, s.L['size'] * 2.35); f = s.L['bold']
        while z > 60 and (len(wrap(x['title'], s.head, z, f, w, s.L['track'] * 1.6)) > (4 if pic else 3) or max(width(q.replace('*', ''), s.head, z, f, s.L['track'] * 1.6) for q in x['title'].split(' ')) > w): z -= 4
        T = lambda X, Y, al='l': s.text(X, Y, w, x['title'], z, 'ink', f, s.head, al, 1.03, s.L['track'] * 1.6, shape=s.t); H = len(wrap(x['title'], s.head, z, f, w, s.L['track'] * 1.6)) * z * 1.03
        if k == 'center': s.logo(960 - 235, 110, align='l') if s.d.job.get('logo') else s.text(460, 104, 1000, s.d.job['name'], 34, 'ink', True, s.head, 'c'); y = (360 if not pic else 200); w = 1500; H = T(210, y, 'c'); s.text(360, y + H + 30, 1200, x.get('sub', ''), 36, 'soft', align='c', most=2); pic and s.picture(pic, 330, y + H + 170, 1260, 1080 - y - H - 170 + 30, x.get('focus', (.5, 0))); return
        s.logo(96, 84, 260, 70); low = k in ('foot', 'rail'); y = 1000 - H - (110 if x.get('sub') else 0) if low else (1080 - H - (110 if x.get('sub') else 0)) / 2 + 20
        if k == 'index': s.box(96, y - 60, 120, 6, 'accent')
        T(96, y); x.get('sub') and s.text(96, y + H + 26, min(w, 900), x['sub'], 35, 'soft', most=3)
        if x.get('date'): s.text(1224 if not pic else 96, 84 if not pic else 1000, 600, x['date'], 26, 'soft', False, s.mono, 'r' if not pic else 'l', h=70 if not pic else None, anchor='m')
        if not pic: return
        if x.get('phone'): im = Image.open(s.d.base / pic); ph = min(860, 560 * im.height / im.width); pw = ph * im.width / im.height; s.bezel(1720 - pw, 540 - ph / 2, pw, ph); s.picture(pic, 1720 - pw, 540 - ph / 2, pw, ph, r=pw * .11, frame=False)
        elif k in ('rail', 'band', 'index'): s.picture(pic, 1040, 0, 880, 1080, x.get('focus', (.5, 0)), 0, False)
        else: s.picture(pic, 1040, 190, 960, 700, x.get('focus', (0, 0)))

    def close(s):
        x = s.x; z = min(124, s.L['size'] * 1.7); w = 1300; al = 'c' if s.L['title'] == 'center' else 'l'; X = 310 if al == 'c' else 96; H = len(wrap(x['title'], s.head, z, s.L['bold'], w, s.L['track'] * 1.6)) * z * 1.04; y = 540 - H / 2 - 60; s.logo(X if al == 'l' else 960 - 235, 84, 260, 70) if al == 'l' or s.d.job.get('logo') else s.text(460, 90, 1000, s.d.job['name'], 34, 'ink', True, s.head, 'c')
        s.text(X, y, w, x['title'], z, 'ink', s.L['bold'], s.head, al, 1.04, s.L['track'] * 1.6, shape=s.t, most=3); s.text(X, y + H + 26, w, x.get('sub', ''), 36, 'soft', align=al, most=2)
        if x.get('contact'): s.text(X, 940, w, x['contact'], 34, 'ink', True, align=al, most=1)

    def section(s):
        z = s.L['size'] * 1.9; H = len(wrap(s.x['title'], s.head, z, s.L['bold'], 1500, s.L['track'] * 1.6)) * z * 1.04; s.text(96, 1000 - H, 1500, s.x['title'], z, 'ink', s.L['bold'], s.head, line=1.04, track=s.L['track'] * 1.6, shape=s.t, most=3); s.text(96, 84, 500, s.x.get('number', ''), 60, 'say', True, s.head)

    def statement(s):
        x = s.x; al = 'c' if s.L['title'] == 'center' else 'l'; w = 1560; z = s.L['size'] * 1.8; X = 180 if al == 'c' else 96
        while len(wrap(x['title'], s.head, z, s.L['bold'], w, s.L['track'] * 1.6)) > 4: z -= 4
        H = len(wrap(x['title'], s.head, z, s.L['bold'], w, s.L['track'] * 1.6)) * z * 1.08; y = 540 - H / 2 - (40 if x.get('sub') else 0); s.text(X, y, w, x['title'], z, 'ink', s.L['bold'], s.head, al, 1.08, s.L['track'] * 1.6, shape=s.t); x.get('sub') and s.text(X, y + H + 34, 1200 if al == 'l' else w, x['sub'], 34, 'soft', align=al, most=3)

    def agenda(s):
        x, y, w, h = s.title(); it = s.x['items']; n = len(it); st = min(h / n, 205)
        for i, a in enumerate(it):
            a, t = (a + [''])[:2] if isinstance(a, list) else (a, ''); s.box(x, y + i * st, w, 2, 'line'); s.text(x, y + i * st, 110, f'{i + 1:02d}', 32, 'say', True, s.mono, h=st, anchor='m'); s.text(x + 130, y + i * st, w * .5, a, 54 if n < 6 else 40, 'ink', s.L['bold'], s.head, h=st, anchor='m', track=-.6, most=1); t and s.text(x + 130 + w * .5, y + i * st, w * .5 - 130, t, 31, 'soft', h=st, anchor='m', align='r', most=2)

    def screen(s):
        """A real screen, large, with a small panel that explains it. `pins` puts numbers on the screen."""
        x, y, w, h = s.title(); X = s.x; it = X.get('items'); side = X.get('side', 'steps'); wide = X.get('wide')
        if not it: r = s.picture(X['picture'], x, y, w, h, X.get('focus', (.5, 0)), fit='cover' if 'focus' in X else 'contain')
        elif wide: n = len(it); hh = 168; r = s.picture(X['picture'], x, y, w, h - hh - 40, X.get('focus', (.5, 0))); cw = w / n; [s.points(x + i * cw, y + h - hh, cw - 40, hh, [a], 'steps') if side != 'steps' else s.one(x + i * cw, y + h - hh, cw - 40, hh, i + 1, a) for i, a in enumerate(it)]
        else: pw = 450 if w > 1300 else 370; r = s.picture(X['picture'], x, y, w - pw - 64, h, X.get('focus', (0, 0)), fit='cover' if 'focus' in X else 'left'); s.points(r[0] + r[2] + 64, y + 6, x + w - r[0] - r[2] - 64, min(h, max(r[3], 170 * len(it))) - 6, it, side)
        for i, (px, py) in enumerate(X.get('pins', [])): s.dot(r[0] + r[2] * px - 26, r[1] + r[3] * py - 26, 52, i + 1)

    def one(s, x, y, w, h, n, a):
        a, t = (a + [''])[:2] if isinstance(a, list) else (a, ''); s.dot(x, y + 2, 48, n); k = s.text(x + 68, y + 4, w - 68, a, 30, 'ink', True, line=1.2, most=1); s.text(x + 68, y + k + 10, w - 68, t, 25, 'soft', line=1.3, h=h - k - 10, most=3)

    def phone(s):
        x, y, w, h = s.title(); im = Image.open(s.d.base / s.x['picture']); ph = min(h, 1080 - y - 60); pw = ph * im.width / im.height; s.bezel(x + w - pw - 60, y, pw, ph); s.picture(s.x['picture'], x + w - pw - 60, y, pw, ph, r=pw * .11, frame=False); s.points(x, y + 6, min(w - pw - 220, 940), ph - 6, s.x['items'], s.x.get('side', 'steps'))

    def numbers(s):
        x, y, w, h = s.title(); it = s.x['items']; n = len(it); g = 40; cw = (w - g * (n - 1)) / n; H = min(h, 500); y += (h - H) * .42; z = min(190, 640 / n + 20)
        for _ in range(40):
            if all(width(a[0], s.head, z, s.L['bold'], -z * .03) < cw - 80 for a in it): break
            z -= 4
        for i, a in enumerate(it): p = s.panel(x + i * (cw + g), y, cw, H); q = x + i * (cw + g) + p; k = s.text(q, y + 44, cw - 2 * p, a[0], z, 'say' if i == s.x.get('key', 0) else 'ink', s.L['bold'], s.head, line=1.05, track=-z * .03, most=1); k += s.text(q, y + 44 + k + 18, cw - 2 * p, a[1], 38, 'ink', True, line=1.2, most=2); len(a) > 2 and s.text(q, y + 44 + k + 28, cw - 2 * p, a[2], 31, 'soft', line=1.34, h=H - k - 70, most=4)
        s.source()

    def compare(s):
        x, y, w, h = s.title(); g = 44; cw = (w - g) / 2; H = min(h, 720)
        for i, key in enumerate(('before', 'after')):
            d = s.x[key]; X = x + i * (cw + g); hot = i == 1; old = s.c
            if hot: s.box(X, y, cw, H, 'accent', r=s.L['radius']); s.c = dict(s.c, ink=s.c['on'], soft=mix(s.c['on'], s.c['accent'], .18), line=mix(s.c['on'], s.c['accent'], .7), say=s.c['on'])
            else: s.box(X, y, cw, H, 'panel', 'line' if s.c['kind'] == 'white' else None, s.L['radius'])
            s.text(X + 48, y + 44, cw - 96, d['title'], 46, 'ink', s.L['bold'], s.head, most=1); n = len(d['items']); st = (H - 140) / n
            for j, a in enumerate(d['items']): s.box(X + 48, y + 122 + j * st, cw - 96, 2, 'line'); s.text(X + 48, y + 122 + j * st, cw - 96, a, 37, 'ink', hot, h=st, anchor='m', most=2)
            s.c = old

    def steps(s):
        x, y, w, h = s.title(); it = s.x['items']; n = len(it); g = 36; cw = (w - g * (n - 1)) / n; b, q = (50, 34) if n < 4 else (42, 32) if n < 5 else (34, 28); card = s.L['panel'] in ('card', 'fill', 'shadow'); H = min(h, 560); y += (h - H) * .35
        if not card: s.box(x, y + 40, w, 4, 'line')
        for i, a in enumerate(it):
            X = x + i * (cw + g); p = 40 if card else 0
            if card: s.panel(X, y, cw, H)
            s.dot(X + p, y + (40 if card else 0), 84, i + 1); Y = y + (H * .44 if card else 150); k = s.text(X + p, Y, cw - (2 * p or 30), a[0], b, 'ink', s.L['bold'], s.head, line=1.12, track=-.8, most=2); s.text(X + p, Y + k + 16, cw - (2 * p or 30), a[1], q, 'soft', line=1.36, h=y + H - Y - k - 16 - p, most=6)

    def timeline(s):
        x, y, w, h = s.title(); it = s.x['items']; n = len(it); st = min(h / n, 178); now = s.x.get('now')
        y += (h - st * n) * .4; s.box(x + 292, y + 26, 4, st * (n - 1), 'line')
        for i, a in enumerate(it): Y = y + i * st; s.text(x, Y, 240, a[0], 34, 'say' if i == now else 'soft', True, s.mono, h=52, anchor='m', most=1); s.dot(x + 280, Y + 12, 28, fill='accent' if now is None or i <= now else 'line'); s.text(x + 360, Y, w * .32, a[1], 44, 'ink', s.L['bold'], s.head, line=1.15, h=52, anchor='m', most=1); s.text(x + 380 + w * .32, Y + 6, w - 380 - w * .32, a[2], 32, 'soft', line=1.3, h=st - 10, most=3)

    def table(s):
        x, y, w, h = s.title(); rows = s.x['rows']; n = len(rows[0]); key = s.x.get('key'); R = min(h / len(rows), 132); first = s.x.get('first', .34); cs = [w * first] + [w * (1 - first) / (n - 1)] * (n - 1)
        g = s.shapes.add_table(len(rows), n, *(Emu(round(v * PX)) for v in (x, y, w, R * len(rows)))); t = g.table; pr = t._tbl.tblPr; pr.attrib.clear(); [pr.remove(e) for e in list(pr)]; pr.append(etree.fromstring('<a:tableStyleId xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">{2D5ABB26-0587-4C30-8999-92F81FD0307C}</a:tableStyleId>')); pr.set('firstRow', '1')
        for j, c in enumerate(cs): t.columns[j].width = Emu(round(c * PX))
        for i, row in enumerate(rows):
            t.rows[i].height = Emu(round(R * PX))
            for j, v in enumerate(row):
                c = t.cell(i, j); c.margin_left = c.margin_right = Emu(24 * PX); c.margin_top = c.margin_bottom = 0; c.vertical_anchor = MSO_ANCHOR.MIDDLE; hot = j == key; size = 29 if i == 0 else 34 if n < 5 else 31; bold = i == 0 or j == 0 or hot
                L = wrap(str(v), s.body, size, bold, cs[j] - 48)
                if len(L) * size * 1.2 > R: s.d.warn(s.n, f'table cell "{v}" does not fit. Shorten it.')
                c.fill.solid() if hot else c.fill.background(); hot and s.paint(c.fill.fore_color, s.c['accent']); p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER; p.line_spacing = Pt(size * .6); r = p.add_run(); r.text = str(v); r.font.size = Pt(size / 2); r.font.bold = bold; r.font.name = s.body; s.paint(r.font.color, s.c['on'] if hot else s.c['soft'] if i == 0 else s.c['ink'])
                tc = c._tc.get_or_add_tcPr(); ln = etree.fromstring(f'<a:lnB xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{PX * (3 if i == 0 else 1)}"><a:solidFill><a:srgbClr val="{(s.c["ink"] if i == 0 else s.c["line"]).lstrip("#")}"/></a:solidFill></a:lnB>'); tc.insert(0, ln)
        s.source()

    def chart(s):
        """A real chart that stays editable. `key` is the point the title talks about; the rest is quiet."""
        x, y, w, h = s.title(); X = s.x; kind = X.get('chart', 'column'); note = X.get('note'); cw = w - (430 if note else 0); src = 44 if X.get('source') else 0; src *= s.L['title'] != 'foot'
        d = CategoryChartData(number_format=X.get('format', '#,##0')); d.categories = X['labels']; ser = X['series']; [d.add_series(k, v) for k, v in ser.items()]
        g = s.shapes.add_chart({'column': XL_CHART_TYPE.COLUMN_CLUSTERED, 'bar': XL_CHART_TYPE.BAR_CLUSTERED, 'line': XL_CHART_TYPE.LINE, 'share': XL_CHART_TYPE.DOUGHNUT, 'stack': XL_CHART_TYPE.COLUMN_STACKED}[kind], *(Emu(round(v * PX)) for v in (x, y, cw, h - src)), d); c = g.chart; g._element.nvGraphicFramePr.cNvPr.set('descr', X.get('alt') or X['title'].replace('*', ''))
        c.font.size = Pt(13); c.font.name = s.body; c.font.bold = True      # inside charts PowerPoint only draws the bold cut of an embedded font
        s.paint(c.font.color, s.c['soft']); quiet = mix(s.c['accent'], s.c['bg'], .72); key = X.get('key', -1); P = c.plots[0]; many = len(ser) > 1; P.vary_by_categories = kind == 'share'
        c.has_title = False; c.has_legend = many or kind == 'share'
        if c.has_legend: c.legend.position = XL_LEGEND_POSITION.RIGHT if kind == 'share' else XL_LEGEND_POSITION.TOP; c.legend.include_in_layout = False; c.legend.font.size = Pt(18); c.legend.font.name = s.body; c.legend.font.bold = True; s.paint(c.legend.font.color, s.c['ink'])
        shades = [s.c['accent'], mix(s.c['accent'], s.c['ink'], .55), mix(s.c['accent'], s.c['bg'], .45), quiet, mix(s.c['accent'], s.c['bg'], .86)]
        if kind == 'share':
            for i in range(len(X['labels'])): q = P.series[0].points[i].format; q.fill.solid(); s.paint(q.fill.fore_color, shades[i % 5]); s.paint(q.line.color, s.c['bg']); q.line.width = Pt(3)
            P._element.find(qn('c:holeSize')).set('val', '62') if P._element.find(qn('c:holeSize')) is not None else None
        else:
            v, a = c.value_axis, c.category_axis; v.has_major_gridlines = kind != 'bar' and many or kind == 'line'; v.visible = many or kind == 'line'; v.format.line.fill.background(); a.format.line.fill.background(); a.has_major_gridlines = False; a.tick_labels.font.size = Pt(16); a.tick_labels.font.name = s.body; a.tick_labels.font.bold = v.tick_labels.font.bold = True; v.tick_labels.font.size = Pt(14); v.tick_labels.font.name = s.body; s.paint(v.tick_labels.font.color, s.c['soft']); s.paint(a.tick_labels.font.color, s.c['ink'])
            if v.has_major_gridlines: s.paint(v.major_gridlines.format.line.color, s.c['line']); v.major_gridlines.format.line.width = Pt(.75)
            if kind == 'bar': a.reverse_order = True
            if kind != 'line': P.gap_width = 55; v.minimum_scale = 0
            if kind == 'column' and many: P.overlap = -8
            for k, r in enumerate(P.series):
                if kind == 'line': r.smooth = False; s.paint(r.format.line.color, shades[0] if k == 0 else mix(s.c['soft'], s.c['bg'], .45)); r.format.line.width = Pt(4 if k == 0 else 2.5); r.marker.style = None; r.marker.format.fill.background(); etree.SubElement(r._element.find(qn('c:marker')), qn('c:symbol')).set('val', 'none') if r._element.find(qn('c:marker')) is not None and r._element.find(qn('c:marker')).find(qn('c:symbol')) is None else None; continue
                r.format.fill.solid(); s.paint(r.format.fill.fore_color, shades[k] if many else (quiet if key >= -1 and 'key' in X else s.c['accent']))
                if not many and 'key' in X: q = r.points[key % len(X['labels'])].format; q.fill.solid(); s.paint(q.fill.fore_color, s.c['accent'])
            if not many and kind != 'line': P.has_data_labels = True; l = P.data_labels; l.number_format = X.get('format', '#,##0'); l.number_format_is_linked = False; l.position = XL_LABEL_POSITION.OUTSIDE_END; l.font.size = Pt(18); l.font.name = s.body; l.font.bold = True; s.paint(l.font.color, s.c['ink'])
        if note: nx = x + cw + 60; q = s.text(nx, y + h * .2, 370, note[0], 116, 'say', s.L['bold'], s.head, line=1.05, track=-2.5, most=1); s.text(nx, y + h * .2 + q + 14, 370, note[1], 34, 'ink', line=1.36, most=6)
        s.source()

    def source(s):
        if s.x.get('source'): s.text(620 if s.L['title'] == 'rail' else 96, 1016 if s.L['title'] != 'foot' else 1030, 1200, s.x['source'], SMALL, 'soft', most=1)

    def quote(s):
        x = s.x; al = 'c' if s.L['title'] == 'center' else 'l'; w = 1480; X = 220 if al == 'c' else 96; z = s.L['size'] * 1.3
        while len(wrap(x['title'], s.head, z, s.L['bold'], w, s.L['track'])) > 5: z -= 2
        H = len(wrap(x['title'], s.head, z, s.L['bold'], w, s.L['track'])) * z * 1.16; y = 500 - H / 2; s.text(X, y, w, x['title'], z, 'ink', s.L['bold'], s.head, al, 1.16, s.L['track'], shape=s.t); s.text(X, y + H + 48, w, x['name'], 32, 'ink', True, align=al, most=1); s.text(X, y + H + 94, w, x.get('role', ''), 28, 'soft', align=al, most=1)

    def plans(s):
        x, y, w, h = s.title(); it = s.x['items']; n = len(it); g = 36; cw = (w - g * (n - 1)) / n; key = s.x.get('key', 1); H = min(h, 740)
        for i, a in enumerate(it):
            X = x + i * (cw + g); hot = i == key; old = s.c
            if hot: s.box(X, y, cw, H, 'accent', r=s.L['radius']); s.c = dict(s.c, ink=s.c['on'], soft=mix(s.c['on'], s.c['accent'], .2), line=mix(s.c['on'], s.c['accent'], .7))
            else: s.box(X, y, cw, H, 'panel' if s.c['kind'] != 'white' else '#FFFFFF', 'line', s.L['radius'])
            s.text(X + 44, y + 40, cw - 88, a['name'], 38, 'ink', True, most=1); k = s.text(X + 44, y + 92, cw - 88, a['price'], 100, 'ink', s.L['bold'], s.head, line=1.08, track=-2, most=1); s.text(X + 44, y + 96 + k, cw - 88, a['per'], 30, 'soft', most=1); st = (H - 290) / len(a['items'])
            for j, q in enumerate(a['items']): s.box(X + 44, y + 264 + j * st, cw - 88, 2, 'line'); s.text(X + 44, y + 264 + j * st, cw - 88, q, 33, 'ink', hot, h=st, anchor='m', most=2)
            s.c = old

    def photo(s):
        """A picture over half the slide with the claim beside it."""
        x = s.x; right = x.get('right', True); s.picture(x['picture'], 960 if right else 0, 0, 960, 1080, x.get('focus', (.5, .5)), 0, False); X = 96 if right else 1056; H = len(wrap(x['title'], s.head, s.L['size'] * 1.15, s.L['bold'], 760, s.L['track'])) * s.L['size'] * 1.15 * 1.08; y = 96 if s.L['title'] != 'foot' else 1000 - H - 260; s.text(X, y, 760, x['title'], s.L['size'] * 1.15, 'ink', s.L['bold'], s.head, line=1.08, track=s.L['track'], shape=s.t, most=5); x.get('sub') and s.text(X, y + H + 30, 720, x['sub'], 32, 'soft', line=1.4, most=6); x.get('items') and s.points(X, 640, 740, 350, x['items'], x.get('side', 'facts'))


KINDS = ['cover', 'agenda', 'section', 'statement', 'screen', 'phone', 'numbers', 'compare', 'steps', 'timeline', 'table', 'chart', 'quote', 'plans', 'photo', 'close']


class Deck:
    def __init__(d, job, base, look):
        d.job, d.base, d.look, d.brand, d.warnings, d.boxes = job, base, LOOKS[look], job['brand'], [], []; d.prs = Presentation(); d.prs.slide_width, d.prs.slide_height = Emu(1920 * PX), Emu(1080 * PX)
        d.layout = d.prs.slide_layouts[5]; d.layout.name = 'Slide'
        for l in list(d.prs.slide_layouts):
            if l is not d.layout and l.name != 'Slide': d.prs.slide_layouts.remove(l)
        for p in list(d.layout.placeholders):
            if p.placeholder_format.type is None or p.placeholder_format.idx != 0: p._element.getparent().remove(p._element)
        d.theme(); d.prs.core_properties.title = job.get('title') or job['name']; d.prs.core_properties.author = job['name']; turn = 0
        for x in job['slides']:
            k = x['kind']; assert k in KINDS, f'Unknown slide kind "{k}". Choose from {", ".join(KINDS)}'
            bg = x.get('bg') or (d.look['cover'] if k == 'cover' else d.look['close'] if k == 'close' else None)
            if not bg: bg = d.look['middle'][turn % len(d.look['middle'])]; turn += 1
            s = Slide(d, x, bg); getattr(s, k)(); d.fade(s.s)

    def warn(d, n, t): d.warnings.append(f'Slide {n}: {t}')

    def theme(d):
        """Brand colours and fonts go into the theme too, so new slides made by hand match."""
        m = d.prs.slide_master.part; r = next(x for x in m.rels.values() if x.reltype.endswith('/theme')); t = etree.fromstring(r.target_part.blob); A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
        cs = t.find(f'.//{A}clrScheme'); c = tones(d.brand, 'white'); new = dict(dk1=c['ink'], lt1='#FFFFFF', dk2=tones(d.brand, 'dark')['bg'], lt2='#F5F7F6', accent1=d.brand, accent2=mix(d.brand, '#101312', .5), accent3=mix(d.brand, '#FFFFFF', .4), accent4=mix(d.brand, '#FFFFFF', .7), accent5='#5B6663', accent6='#A9B2AF', hlink=c['say'], folHlink='#5B6663')
        for k, v in new.items(): e = cs.find(A + k); [e.remove(q) for q in list(e)]; etree.SubElement(e, A + 'srgbClr').set('val', v.lstrip('#'))
        for k, f in (('majorFont', d.look['head']), ('minorFont', d.look['body'])): t.find(f'.//{A}{k}/{A}latin').set('typeface', f)
        r.target_part._blob = etree.tostring(t, xml_declaration=True, encoding='UTF-8', standalone=True)

    def fade(d, s):
        e = etree.fromstring('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>'); c = s._element; c.insert(list(c).index(c.find(qn('p:clrMapOvr'))) + 1 if c.find(qn('p:clrMapOvr')) is not None else len(c), e)


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('plan'); p.add_argument('out'); p.add_argument('--look'); p.add_argument('--no-embed', action='store_true'); a = p.parse_args()
    f = pathlib.Path(a.plan); job = json.loads(f.read_text(encoding='utf-8')); look = a.look or job.get('look', 'clear')
    if look not in LOOKS: sys.exit(f'Unknown look "{look}". Choose from {", ".join(LOOKS)}')
    d = Deck(job, f.resolve().parent, look); d.prs.save(a.out); L = LOOKS[look]
    if not a.no_embed:
        need = {(n, b) for n in {L['head'], L['body'], L.get('mono', L['body'])} for b in (False, True) if font_file(n, b).stem.endswith('Bold') == b}; embed(a.out, [(n, b, False, font_file(n, b)) for n, b in sorted(need)])
    print(f"{len(job['slides'])} slides in the {look} look saved to {a.out}"); print('\n'.join(d.warnings) or 'Every text fits.')
    words = [(i + 1, len(re.findall(r'\w+', json.dumps({k: v for k, v in x.items() if k not in ('notes', 'kind', 'picture', 'alt', 'source')}, ensure_ascii=False)))) for i, x in enumerate(job['slides'])]
    for i, n in words:
        if n > 110: print(f'Slide {i} has about {n} words. Fine for reading, too much for speaking.')
    return 1 if d.warnings else 0


if __name__ == '__main__': sys.exit(main())
