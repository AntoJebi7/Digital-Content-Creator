#!/usr/bin/env python3
"""Three picture jobs that are easy to get slightly wrong. Free, local, needs opencv-python, numpy and FFmpeg.

    python picture.py screen room.mp4 film.mp4 out.mp4            # put a film on a green screen that was filmed or rendered
    python picture.py paper product.jpg out.png --page "#EFEBE2"  # set a product photo on a light page and keep its real shadow
    python picture.py hue film.mp4 out.mp4 --from "#E4572E" --to "#1F6FEB"   # change one accent colour in a finished film
    python picture.py --test

screen: the four edges are fitted as straight lines, so a thumb over a corner does not move the picture. --key "#00FF00", --dim 0.1 darkens the
        far side of an angled screen, --still for a locked camera. The sound of the film is kept.
paper:  only for objects photographed on a white or pale ground. The uneven ground is measured at the border and divided out.
hue:    --width 28 is how far from the old colour (degrees) still counts. --protect x,y,w,h leaves a part alone and can be used several times.
"""
import argparse, math, os, subprocess, sys, tempfile
import cv2
import numpy as np


# ---------- colour ----------
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
N1, N2 = np.linalg.inv(M1), np.linalg.inv(M2)
LIN = np.array([v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in np.arange(256) / 255], np.float32)


def oklab(bgr):
    return np.cbrt(LIN[bgr[..., ::-1]] @ M1.T.astype(np.float32)) @ M2.T.astype(np.float32)


def unlab(lab):
    lin = np.clip(((lab @ N2.T.astype(np.float32)) ** 3) @ N1.T.astype(np.float32), 0, 1)
    return (np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)[..., ::-1]


def hexbgr(h):
    h = h.lstrip('#')
    if len(h) != 6: raise SystemExit(f'"{h}" is not a colour like #1F6FEB')
    return np.array([[[int(h[i:i + 2], 16) for i in (4, 2, 0)]]], np.uint8)


# ---------- video in and out ----------
def frames(path):
    c = cv2.VideoCapture(path)
    if not c.isOpened(): raise SystemExit(f'cannot open {path}')
    while True:
        ok, f = c.read()
        if not ok: break
        yield f
    c.release()


def info(path):
    c = cv2.VideoCapture(path); r = c.get(cv2.CAP_PROP_FPS) or 30, int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.release(); return r


class Writer:
    def __init__(self, out, size, fps, sound=None):
        cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{size[0]}x{size[1]}', '-r', str(fps), '-i', '-']
        if sound: cmd += ['-i', sound, '-map', '0:v', '-map', '1:a?', '-c:a', 'aac', '-shortest']
        self.p = subprocess.Popen(cmd + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)

    def add(self, f): self.p.stdin.write(f.tobytes())

    def close(self):
        self.p.stdin.close()
        if self.p.wait(): raise SystemExit('FFmpeg could not write the film')


# ---------- 1. a film on a screen ----------
def keyed(f, key):
    """How much of each pixel is the key colour, 0 to 1. Judged by hue strength, so a shaded green still counts."""
    k = int(np.argmax(key)); g = f[..., k].astype(np.float32); rest = np.delete(f, k, 2).max(2).astype(np.float32)
    return np.clip(((g - rest) / np.maximum(g, 40) - .12) / .5, 0, 1)


def corners(a, last=None):
    """Four corners of the keyed area from straight lines through its edges. None when no screen is seen."""
    m = (a > .5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return None
    i = 1 + int(np.argmax(st[1:, 4]))
    if st[i, 4] < .002 * m.size: return None
    c = max(cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(np.float32); hull = cv2.convexHull(c)
    q = None
    for e in np.linspace(.01, .12, 24):                               # simplify the outline until four corners are left
        p = cv2.approxPolyDP(hull, e * cv2.arcLength(hull, True), True)
        if len(p) <= 4: q = p[:, 0] if len(p) == 4 else None; break
    if q is None: q = cv2.boxPoints(cv2.minAreaRect(c))
    H, W = m.shape; inside = c[(c[:, 0] > 1) & (c[:, 1] > 1) & (c[:, 0] < W - 2) & (c[:, 1] < H - 2)]
    for _ in range(4):
        L = []
        for k in range(4):
            A, B = q[k], q[(k + 1) % 4]; d = (B - A) / max(np.linalg.norm(B - A), 1e-6); v = inside - A; s = v @ d / max(np.linalg.norm(B - A), 1e-6); off = np.abs(v @ np.array([-d[1], d[0]]))
            near = inside[(s > .06) & (s < .94) & (off < max(3, .02 * math.hypot(W, H) / (_ + 1) ** 2))]
            if len(near) < 12: L.append((A, d)); continue
            vx, vy, x, y = cv2.fitLine(near, cv2.DIST_WELSCH, 0, .01, .01)[:, 0]; L.append((np.array([x, y]), np.array([vx, vy])))
        new = []
        for k in range(4):
            (p, u), (r, w) = L[k - 1], L[k]; det = u[0] * -w[1] + w[0] * u[1]
            if abs(det) < 1e-6: return last
            new.append(p + u * ((r - p) @ np.array([-w[1], w[0]])) / det)
        q = np.array(new, np.float32)
    if cv2.contourArea(q.astype(np.float32), True) < 0: q = q[::-1]   # clockwise on the screen
    if last is None: s = int(np.argmin(q.sum(1)))                     # first picture: top left is nearest to the corner of the frame
    else: s = min(range(4), key=lambda k: np.linalg.norm(np.roll(q, -k, 0) - last))
    return np.roll(q, -s, 0) + .5


def smooth(Q, still):
    Q = np.array(Q, np.float64)
    if still: return np.repeat(np.median(Q, 0)[None], len(Q), 0)
    out = Q.copy(); r = 2                                             # a short quadratic fit: steadier, without lagging behind the camera
    for i in range(len(Q)):
        a, b = max(0, i - r), min(len(Q), i + r + 1); t = np.arange(a, b) - i
        if len(t) >= 4: out[i] = np.polyfit(t, Q[a:b].reshape(len(t), -1), 2)[2].reshape(4, 2)
    return out


def screen(room, film, out, key='#00FF00', dim=.0, still=False, grow=2.0):
    k = hexbgr(key)[0, 0]; fps, _ = info(room); Q, last, missed = [], None, 0
    for f in frames(room):
        q = corners(keyed(f, k), last)
        if q is None: missed += 1; q = last
        else: last = q
        Q.append(q)
    first = next((q for q in Q if q is not None), None)
    if first is None: raise SystemExit(f'no {key} screen found in {room}')
    Q = smooth([first if q is None else q for q in Q], still); film_fps, _ = info(film); src = frames(film); cur, at, w = None, -1, None; ki = int(np.argmax(k))
    for i, f in enumerate(frames(room)):
        while at < int(i / fps * film_fps + 1e-6):
            n = next(src, None)
            if n is None: break
            cur, at = n, at + 1
        H, W = f.shape[:2]; w = w or Writer(out, (W, H), fps, film); h, b = cur.shape[:2]; q = Q[i]; c = q.mean(0); q2 = c + (q - c) * (1 + grow / np.linalg.norm(q - c, axis=1, keepdims=True))
        size = max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[3])), max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])); r = max(size[0] / b, size[1] / h)
        pic = cv2.resize(cur, (max(2, round(b * r)), max(2, round(h * r))), interpolation=cv2.INTER_AREA) if r < 1 else cur      # reduce once, warp once
        ph, pw = pic.shape[:2]; T = cv2.getPerspectiveTransform(np.float32([[0, 0], [pw, 0], [pw, ph], [0, ph]]) - .5, np.float32(q2) - .5)
        P = cv2.warpPerspective(pic, T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        if dim:
            left, right = np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1]); x = np.linspace(0, 1, W)[None, :, None]; P *= 1 - dim * (1 - x if left < right else x)
        a = keyed(f, k)[..., None]; F = f.astype(np.float32); rest = np.delete(F, ki, 2).max(2); F[..., ki] = np.minimum(F[..., ki], rest)     # no green left on fingers and frame
        zone = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(zone, np.int32(c + (q - c) * 1.03 + .5), 1); a = a * zone[..., None]; F = np.where(zone[..., None] > 0, F, f)
        w.add(np.clip(F * (1 - a) + P * a + .5, 0, 255).astype(np.uint8))
    w.close(); return Q, missed


# ---------- 2. a product photo on a page ----------
def paper(pic, page='#EFEBE2'):
    """Returns the picture on the page colour. The ground becomes exactly the page, the shadow stays."""
    f = pic.astype(np.float32); H, W = f.shape[:2]; b = max(6, min(H, W) // 25); ring = np.zeros((H, W), bool); ring[:b] = ring[-b:] = ring[:, :b] = ring[:, -b:] = True; light = f.min(2)
    ok = ring & (light > np.percentile(light[ring], 40) - 25)
    if np.median(light[ring]) < 150: raise SystemExit('the ground of this photo is not pale. This way only works on white or light grounds')
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = x / W - .5; y = y / H - .5; B = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], -1); out = np.empty_like(f)
    for c in range(3): out[..., c] = f[..., c] / np.maximum(B @ np.linalg.lstsq(B[ok], f[..., c][ok], rcond=None)[0].astype(np.float32), 1)
    lin = hexbgr(page)[0, 0].astype(np.float32); out = np.clip(out, 0, 1); near = np.clip((out.min(2, keepdims=True) - .955) / .03, 0, 1); out = out * (1 - near) + near
    return (out * lin + .5).astype(np.uint8)


# ---------- 3. another accent colour ----------
def hue_table(old, new, width):
    o, n = oklab(hexbgr(old))[0, 0], oklab(hexbgr(new))[0, 0]; co, cn = np.hypot(*o[1:]), np.hypot(*n[1:])
    if co < .04: raise SystemExit('the old colour is almost grey, so it cannot be found by its hue')
    return dict(h=math.atan2(o[2], o[1]), turn=math.atan2(n[2], n[1]) - math.atan2(o[2], o[1]), chroma=cn / co, light=n[0] - o[0], L=o[0], c=co, width=math.radians(width))


def rehue(f, t, protect=()):
    lab = oklab(f); a, b = lab[..., 1], lab[..., 2]; C = np.hypot(a, b); d = np.abs((np.arctan2(b, a) - t['h'] + math.pi) % (2 * math.pi) - math.pi)
    m = np.clip((t['width'] * 1.35 - d) / (t['width'] * .35), 0, 1) * np.clip((C - .012) / .03, 0, 1)
    for x, y, w, h in protect: m[y:y + h, x:x + w] = 0
    s = np.clip(C / t['c'], 0, 1); ca, sa = math.cos(t['turn']), math.sin(t['turn']); k = t['chroma']                               # weaker tints move less in lightness
    out = lab.copy(); out[..., 0] += t['light'] * s * m; out[..., 1] = a + ((a * ca - b * sa) * k - a) * m; out[..., 2] = b + ((a * sa + b * ca) * k - b) * m
    r = unlab(out); r[m == 0] = f[m == 0]; return r


def hue(film, out, old, new, width=28, protect=()):
    t = hue_table(old, new, width); w = None; fps, _ = info(film)
    for f in frames(film): w = w or Writer(out, (f.shape[1], f.shape[0]), fps, film); w.add(rehue(f, t, protect))
    w.close()


# ---------- tests ----------
def test():
    bad = 0
    def say(name, ok, text):
        nonlocal bad; bad += not ok; print(('ok     ' if ok else 'FAILED ') + name + ': ' + text, flush=True)
    d = tempfile.mkdtemp(); p = lambda n: os.path.join(d, n); rng = np.random.default_rng(3); W, H, N = 640, 360, 40
    film = np.zeros((450, 800, 3), np.uint8); film[:] = (200, 120, 40)
    for x, y, c in ((0, 0, (0, 0, 255)), (720, 0, (255, 255, 255)), (720, 370, (0, 0, 0)), (0, 370, (0, 100, 235))): film[y:y + 80, x:x + 80] = c
    w = Writer(p('film.mp4'), (800, 450), 20); [w.add(film) for _ in range(30)]; w.close()
    true = []; w = Writer(p('room.mp4'), (W, H), 30)
    for i in range(N):
        s = 4; q = np.array([[190, 80], [470, 105], [462, 268], [182, 285]], float) + [30 * math.sin(i / 14), 9 * math.cos(i / 11)]; true.append(q); big = np.full((H * s, W * s, 3), 96, np.uint8)
        cv2.fillConvexPoly(big, np.int32(q * s), (30, 215, 25)); cv2.ellipse(big, (int((q[2][0] - 4) * s), int((q[2][1] + 2) * s)), (34 * s, 24 * s), 30, 0, 360, (120, 150, 205), -1)      # a thumb over one corner
        f = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA); w.add(np.clip(f + rng.normal(0, 4, f.shape), 0, 255).astype(np.uint8))
    w.close(); Q, missed = screen(p('room.mp4'), p('film.mp4'), p('out.mp4')); e = np.linalg.norm(Q - np.array(true), axis=2); j = np.linalg.norm(np.diff(Q - np.array(true), axis=0), axis=2)
    F = list(frames(p('out.mp4'))); last = F[-1].astype(int); green = max(int(((g[..., 1].astype(int) - np.maximum(g[..., 0], g[..., 2])) > 40).sum()) for g in F); T = cv2.getPerspectiveTransform(np.float32([[0, 0], [800, 0], [800, 450], [0, 450]]), np.float32(true[-1]))
    at = lambda x, y: last[tuple(np.int32((v := T @ [x, y, 1])[:2] / v[2])[::-1])]; marks = [at(40, 40)[2] > 180 > at(40, 40)[1], at(760, 40).min() > 180, at(40, 410)[2] > 180 > at(40, 410)[0]]; thumb = last[int(true[-1][2][1]) - 4, int(true[-1][2][0]) - 6]
    say('film on a moving screen with a thumb over a corner', e.max() < 1.5 and j.max() < .8 and all(marks) and green < 5 and len(F) == N and not missed and abs(thumb - [120, 150, 205]).max() < 25, f'corners at most {e.max():.2f} px off, jitter at most {j.max():.2f} px, {green} green pixels left, thumb stays in front')
    try: screen(p('film.mp4'), p('film.mp4'), p('x.mp4')); say('no screen in the picture', False, 'accepted')
    except SystemExit as x: say('no screen in the picture', 'no #00FF00' in str(x), 'refused')
    y, x = np.mgrid[0:400, 0:500].astype(np.float32); ground = (246 - 26 * (x / 500) - 14 * (y / 400) ** 2)[..., None] * [.97, .99, 1]; sh = 1 - .45 * np.exp(-(((x - 270) / 90) ** 2 + ((y - 300) / 22) ** 2)); pic = ground * sh[..., None]; pic[140:290, 200:320] = (60, 90, 170)
    r = paper(np.clip(pic + rng.normal(0, 1, pic.shape), 0, 255).astype(np.uint8), '#D9E4E0').astype(int); page = hexbgr('#D9E4E0')[0, 0].astype(int); edge = np.abs(np.concatenate([r[0], r[-1], r[:, 0], r[:, -1]]) - page).max(); deep = r[305, 270].mean() / page.mean(); want = sh[305, 270]
    say('product photo on a page', edge <= 1 and abs(deep - want) < .04, f'ground at most {edge} of 255 from the page colour, shadow {deep:.2f} of the page (true {want:.2f})')
    try: paper(np.full((200, 200, 3), 40, np.uint8)); say('dark ground', False, 'accepted')
    except SystemExit: say('dark ground', True, 'refused')
    f = np.full((300, 500, 3), 245, np.uint8); f[40:120, 40:200] = hexbgr('#E4572E'); f[40:120, 300:460] = hexbgr('#E4572E'); f[160:240, 40:200] = (90, 130, 60); f[160:240, 300:460] = (128, 128, 128); f = cv2.GaussianBlur(f, (9, 9), 2); r = rehue(f, hue_table('#E4572E', '#1F6FEB', 28), [(280, 0, 220, 150)]).astype(int)
    a = np.abs(r[80, 120] - hexbgr('#1F6FEB')[0, 0]).max(); L = oklab(r[:140, :240].astype(np.uint8)); dl = np.abs((np.arctan2(L[..., 2], L[..., 1]) - hue_table('#E4572E', '#1F6FEB', 28)['h'] + math.pi) % (2 * math.pi) - math.pi); left = int(((dl < .5) & (np.hypot(L[..., 1], L[..., 2]) > .03)).sum())
    say('accent colour', a <= 3 and left == 0 and np.array_equal(r[:150, 280:], f[:150, 280:].astype(int)) and np.abs(r[160:240, 40:460] - f[160:240, 40:460].astype(int)).max() <= 1, f'new colour within {a} of 255, {left} pixels of the old colour in soft edges, protected part and other colours unchanged')
    import shutil; shutil.rmtree(d, ignore_errors=True); print(f'{bad} failed'); return bad


if __name__ == '__main__':
    if '--test' in sys.argv: sys.exit(1 if test() else 0)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest='do', required=True)
    q = sp.add_parser('screen'); [q.add_argument(x) for x in ('room', 'film', 'out')]; q.add_argument('--key', default='#00FF00'); q.add_argument('--dim', type=float, default=0); q.add_argument('--still', action='store_true')
    q = sp.add_parser('paper'); [q.add_argument(x) for x in ('photo', 'out')]; q.add_argument('--page', default='#EFEBE2')
    q = sp.add_parser('hue'); [q.add_argument(x) for x in ('film', 'out')]; q.add_argument('--from', dest='old', required=True); q.add_argument('--to', dest='new', required=True); q.add_argument('--width', type=float, default=28); q.add_argument('--protect', action='append', default=[], type=lambda s: tuple(int(v) for v in s.split(',')))
    a = ap.parse_args()
    if a.do == 'screen': _, miss = screen(a.room, a.film, a.out, a.key, a.dim, a.still); print(f'wrote {a.out}' + (f'. No screen seen in {miss} pictures: look at them' if miss else ''))
    elif a.do == 'paper':
        pic = cv2.imread(a.photo)
        if pic is None: raise SystemExit(f'cannot open {a.photo}')
        cv2.imwrite(a.out, paper(pic, a.page)); print(f'wrote {a.out}')
    else: hue(a.film, a.out, a.old, a.new, a.width, a.protect); print(f'wrote {a.out}')
