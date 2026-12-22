"""Draws the numbers panel at the top of README.md as two SVG pictures, one for GitHub's light theme and one for dark.

Every number is counted from the files by build-gallery.py. Text is drawn as shapes, so it looks the same on every computer.
Needs: pip install fonttools brotli
"""
import pathlib
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = pathlib.Path(__file__).resolve().parent.parent / "skills/social-design/fonts"
THEMES = {"light": ("#17142B", "#625F70", "#E3E2E8", "#E8461F"), "dark": ("#F4F3F7", "#A3A0B0", "#34323F", "#FF6A45")}
W = 900


class Face:
    def __init__(s, name): f = TTFont(FONTS / name); s.g, s.map, s.up, s.adv = f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm, f["hmtx"]
    def width(s, t, size, track=0): return sum(s.adv[s.map[ord(c)]][0] * size / s.up + track for c in t)
    def draw(s, t, x, y, size, fill, right=False, track=0):
        if right: x -= s.width(t, size, track)
        pen = SVGPathPen(s.g, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in t:
            n = s.map[ord(c)]; k = size / s.up; s.g[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += s.adv[n][0] * k + track
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def panel(theme, total, note, stats, groups):
    """total and note on the left, nine smaller numbers on the right, every category below."""
    ink, soft, line, accent = THEMES[theme]; big, mid = Face("Onest-800.woff2"), Face("Hanken_Grotesk-600.woff2"); out = []
    out += [big.draw(str(total), -6, 146, 180, accent, track=-2), mid.draw("styles, ready to use", 0, 204, 32, ink), mid.draw(note, 0, 238, 20, soft)]
    for i, (n, t) in enumerate(stats):
        x, y = 420 + (i % 3) * 168, 48 + (i // 3) * 100
        out += [big.draw(str(n), x, y, 50, ink, track=-1.5), mid.draw(t, x, y + 28, 19, soft)]
    rows = -(-len(groups) // 3); top = 312; out.append(f'<path stroke="{line}" stroke-width="2" d="M0 {top}H{W}"/>')
    for i, (t, n) in enumerate(groups):
        x, y = (i // rows) * 312, top + 44 + (i % rows) * 38
        out += [mid.draw(t, x, y, 21, ink), mid.draw(str(n), x + 276, y, 21, accent, right=True)]
    h = top + 44 + rows * 38 - 18
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}">' + "".join(out) + "</svg>\n"
