#!/usr/bin/env python3
"""Put a word, a picture or a film behind a filmed person. Free, local, needs rembg, onnxruntime, opencv-python, pillow and FFmpeg. No green wall.

    python behind.py talk.mp4 out.mp4 --word "Quiet" --font Archivo.ttf --at 0.8 --until 3.5
    python behind.py talk.mp4 out.mp4 --word "Quiet" --font Archivo.ttf --at 0.8 --until 3.5 --y 0.55 --size 0.3   # place it by hand
    python behind.py talk.mp4 out.mp4 --layer wall.png --at 0.8 --until 3.5      # any picture or film behind the person, see-through parts show the room
    python behind.py talk.mp4 out.mp4 --word "Quiet" --font Archivo.ttf --dim 0.75     # the room goes dark, the person stays lit
    python behind.py talk.mp4 --alpha masks/ --at 0.8 --until 3.5      # only the cut-out: one PNG with alpha per picture
    python behind.py --test

The word stands with its feet 16% of its height below the top of the head. When the room above the head is too small the tool says so: use --y, the
baseline as a share of the height, so the person covers the middle letters and both ends stay clear. It prints how much of each letter is hidden.
Only the pictures between --at and --until are cut out, about 1.3 s each on a processor. Masks are kept in <video>.masks, so a second try is quick.
Next to the film lies <out>.proof.jpg: the cut-out in cyan. Look at it. A chair, a microphone or a hand in fast motion can be missing.
The model is ISNet (Apache 2.0). --model birefnet-portrait (MIT) has finer hair but is about 15 times slower. The first run downloads the model.
"""
import argparse, hashlib, json, os, subprocess, sys, tempfile
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def probe(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', f], capture_output=True, check=True).stdout)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video'); return v['r_frame_rate'], eval_rate(v['r_frame_rate']), float(j['format']['duration'])


def eval_rate(s): a, b = s.split('/'); return int(a) / int(b)


def frames(f):
    c = cv2.VideoCapture(f)
    while True:
        ok, g = c.read()
        if not ok: return
        yield g


# ---------- the mask ----------
def guided(g, a, r, eps=1e-4):
    """Pull the soft mask onto the real edges of the picture (guided filter)."""
    b = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1)); mg, ma = b(g), b(a); k = (b(g * a) - mg * ma) / (b(g * g) - mg * mg + eps); return b(k) * g + b(ma - k * mg)


def refine(img, a):
    r = max(2, img.shape[0] // 270); g = img.astype(np.float32).mean(2) / 255; f = np.clip(guided(g, a, r), 0, 1); band = cv2.dilate(a, np.ones((2 * r + 1,) * 2)) - cv2.erode(a, np.ones((2 * r + 1,) * 2))
    w = np.clip(band * 1.5, 0, 1); a = np.clip((a * (1 - w) + f * w - .04) / .92, 0, 1)
    deep = cv2.distanceTransform((a > .1).astype(np.uint8), cv2.DIST_L2, 5); away = np.abs(img.astype(np.float32) - ground(img, a, 3)).max(2); return np.maximum(a, np.clip((away - 18) / 30, 0, 1) * np.clip((a - .25) / .25, 0, 1) * np.clip((deep - 2 * r) / r, 0, 1))   # half-clear hair that does not look like the wall is solid, the thin outline stays soft


def biggest(a):
    """Keep the main person and what touches them. Loose spots elsewhere are dropped."""
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .3).astype(np.uint8))
    if n < 2: return a
    top = st[1:, 4].max(); keep = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= .15 * top]).astype(np.uint8); return a * cv2.dilate(keep, np.ones((9, 9))).astype(np.float32)


def cutter(model):
    from rembg import new_session, remove
    s = new_session(model); return lambda img: np.asarray(remove(Image.fromarray(img[..., ::-1]), session=s, only_mask=True), np.float32) / 255


def masks(src, a, b, model, cut=None):
    """{picture number: mask}. Neighbours are averaged only where the picture stands still, which calms the edge without trailing a moving hand."""
    d = src + '.masks'; os.makedirs(d, exist_ok=True); st = os.stat(src); key = hashlib.md5(f'{st.st_size}{int(st.st_mtime)}{model}'.encode()).hexdigest()[:8]; P, raw = {}, {}
    for i, g in enumerate(frames(src)):
        if i >= b + 1: break
        if i < a - 1: continue
        f = os.path.join(d, f'{key}-{i:06d}.png'); m = cv2.imread(f, 0) if os.path.exists(f) else None
        if m is None:
            cut = cut or cutter(model); m = (cut(g) * 255).astype(np.uint8); cv2.imwrite(f, m); print(f'\r  cutting out picture {i - a + 2} of {b - a + 2}', end='', flush=True)
        P[i], raw[i] = cv2.GaussianBlur(g, (0, 0), 2).astype(np.float32), biggest(refine(g, m.astype(np.float32) / 255))
    print(); out = {}
    for i in range(a, b):
        if i not in raw: break
        s, w = raw[i].copy(), np.ones_like(raw[i])
        for k in (i - 1, i + 1):
            if k in raw: c = np.clip(1 - np.abs(P[k] - P[i]).max(2) / 10, 0, 1); s += raw[k] * c; w += c
        out[i] = s / w
    return out


# ---------- the word ----------
def head(M):
    """Highest row of the person, steady: median over all pictures."""
    t = [np.flatnonzero((m > .5).sum(1) > m.shape[1] * .01) for m in M.values()]; t = [x[0] for x in t if len(x)]
    if len(t) < len(M) * .8: raise SystemExit('no clear person in this part of the film')
    return float(np.median(t))


def letters(word, font, size, W, x):
    """One mask for the word and the left and right edge of each letter."""
    f = ImageFont.truetype(font, size); l, t, r, b = f.getbbox(word, anchor='ls'); pad = 4; im = Image.new('L', (r - l + 2 * pad, b - t + 2 * pad)); ImageDraw.Draw(im).text((pad - l, pad - t), word, 255, f, anchor='ls'); left = x * W - (r - l) / 2 - pad
    return np.asarray(im, np.float32) / 255, left, t - pad, [(left + pad - l + f.getlength(word[:i]), left + pad - l + f.getlength(word[:i + 1])) for i in range(len(word))]


def place(word, font, W, H, top, size, y, x):
    cap = lambda s: -ImageFont.truetype(font, s).getbbox('H', anchor='ls')[1]; width = lambda s: (lambda q: q[2] - q[0])(ImageFont.truetype(font, s).getbbox(word, anchor='ls')); full = cap(1000) / 1000
    h = (size or .3) * H; s = int(min(h / full, .9 * W / (width(1000) / 1000)))
    if y: base = y * H
    else:
        room = top - .04 * H; s = int(min(s, room / .84 / full))
        if s * full < .07 * H: raise SystemExit(f'only {max(0, top) / H:.0%} of the height is free above the head, too little for a word. Use --y 0.5 to place it at the sides of the head')
        base = top + .16 * s * full
    if base > .97 * H or base - s * full < .02 * H: raise SystemExit('the word would touch the edge of the picture. Change --y or --size')
    return s, base


def ground(img, a, wide=1):
    """What the wall behind the person looks like close by, for clean hair edges."""
    s = max(3, img.shape[0] / 60) * wide; w = (a < .02).astype(np.float32); n = cv2.GaussianBlur(w, (0, 0), s); b = cv2.GaussianBlur(img * w[..., None], (0, 0), s) / np.maximum(n, 1e-3)[..., None]; return np.where((w > 0)[..., None], img, np.where((n > 1e-3)[..., None], b, img))


def lay(img, a, word, colour):
    """Exact for picture = person x a + wall x (1 - a): only the wall's share is replaced, so no wall colour stays in the hair."""
    img = img.astype(np.float32); k = ((1 - a) * word)[..., None]; return np.clip(img + k * (np.array(colour, np.float32) - ground(img, a)), 0, 255)


def cover(q, W, H):
    """Fill the frame without stretching. Gives colour and alpha."""
    if q.ndim == 2: q = cv2.cvtColor(q, cv2.COLOR_GRAY2BGR)
    h, w = q.shape[:2]; k = max(W / w, H / h); q = q.astype(np.float32)
    if q.shape[2] == 4: q[..., :3] *= q[..., 3:] / 255
    q = cv2.resize(q, (max(W, round(w * k)), max(H, round(h * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); y, x = (q.shape[0] - H) // 2, (q.shape[1] - W) // 2; q = q[y:y + H, x:x + W].clip(0, 255); a = q[..., 3] / 255 if q.shape[2] == 4 else np.ones((H, W), np.float32)
    return q[..., :3] / np.maximum(a, 1e-3)[..., None], a


def layers(f, W, H, fps):
    """The layer for every moment. A picture stays, a film plays at its own speed and holds its last picture."""
    q = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if q is not None: one = cover(q, W, H); return lambda t: one
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'json', f], capture_output=True).stdout or '{}').get('streams')
    if not pr: raise SystemExit(f'cannot read the layer {f}')
    w, h = pr[0]['width'], pr[0]['height']; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', f'fps={fps}', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-'], stdout=subprocess.PIPE); st = dict(n=-1, q=None)
    def at(t):
        while st['n'] < round(t * fps):
            b = p.stdout.read(w * h * 4); st['n'] += 1
            if len(b) == w * h * 4: st['q'] = cover(np.frombuffer(b, np.uint8).reshape(h, w, 4), W, H)
        return st['q']
    return at


def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def bgr(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (4, 2, 0)]


def film(src, out, word, font, at, until, size=None, y=None, x=.5, colour='#FFFFFF', model='isnet-general-use', alpha=None, cut=None, layer=None, dim=0):
    rate, fps, dur = probe(src); until = min(until or dur, dur); a, b = round(at * fps), round(until * fps)
    if b - a < 2: raise SystemExit('--until must be after --at')
    M = masks(src, a, b, model, cut); H, W = next(iter(M.values())).shape
    if alpha:
        os.makedirs(alpha, exist_ok=True)
        for i, g in enumerate(frames(src)):
            if i in M: cv2.imwrite(os.path.join(alpha, f'{i:06d}.png'), np.dstack([g, (M[i] * 255).astype(np.uint8)]))
        if not out: return None
    plate = layers(layer, W, H, fps) if layer else None; s = base = None; cols = []
    if word: s, base = place(word, font, W, H, head(M), size, y, x); L, left, up, cols = letters(word, font, s, W, x)
    hide = np.zeros(len(word or '')); mean = sum(M.values()) / len(M)
    def drawn(dy): m = np.zeros((H, W), np.float32); return cv2.warpAffine(L, np.float32([[1, 0, left], [0, 1, base + up + dy]]), (W, H), dst=m, borderMode=cv2.BORDER_CONSTANT)
    full = drawn(0) if word else None
    for i, (p, q) in enumerate(cols): c = slice(max(0, int(p)), int(q) + 1); hide[i] = (full[:, c] * mean[:, c]).sum() / max(full[:, c].sum(), 1)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', rate, '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', out], stdin=subprocess.PIPE); proof = []
    show = {a + round((b - a - 1) * k / 5) for k in range(6)}
    for i, g in enumerate(frames(src)):
        if i in M:
            t = (i - a) / fps; e = ease(t / .3); on = min(1, t / .16 + .15) * min(1, (b - i) / fps / .1); f = g.astype(np.float32)
            if dim: f *= 1 - dim * min(1, t / .25) * min(1, (b - i) / fps / .25) * (1 - M[i][..., None])
            if plate: q, qa = plate(t); f = lay(f, M[i], qa * on, q)
            if word: f = lay(f, M[i], drawn(.02 * H * (1 - e)) * on, bgr(colour))
            if i in show: c = g * (1 - .6 * M[i][..., None]) + np.float32([255, 255, 0]) * .6 * M[i][..., None]; proof.append(cv2.resize(np.vstack([c, f]), None, fx=360 / W, fy=360 / W, interpolation=cv2.INTER_AREA))
            g = f.round().astype(np.uint8)
        p.stdin.write(g.tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit('FFmpeg failed')
    cv2.imwrite(out + '.proof.jpg', np.hstack(proof).clip(0, 255).astype(np.uint8)); return dict(size=s, baseline=base and round(base / H, 3), hidden={f'{c}{i + 1}': round(float(v), 2) for i, (c, v) in enumerate(zip(word or '', hide)) if c != ' '})


def report(r):
    if not r['hidden']: return []
    print('hidden: ' + ', '.join(f'{k[0]} {v:.0%}' for k, v in r['hidden'].items())); lost = [k for k, v in r['hidden'].items() if v > .6]
    if lost: print(f'CHECK: {len(lost)} letter(s) almost gone ({", ".join(k[0] for k in lost)}). Move the word with --y or --x, or choose a longer word')
    return lost


# ---------- tests with a made person whose true mask is known ----------
def test():
    bad = 0; d = tempfile.mkdtemp(); W, H, n = 640, 360, 24; rng = np.random.default_rng(3); font = next((f for f in ('C:/Windows/Fonts/arialbd.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf') if os.path.exists(f)), None)
    def say(name, ok, t):
        nonlocal bad; bad += not ok; print(('ok     ' if ok else 'FAILED ') + name + ': ' + t, flush=True)
    wall = np.dstack([np.tile(np.linspace(c, c + 40, W, dtype=np.float32), (H, 1)) for c in (150, 140, 120)]); who = np.zeros((H, W, 3), np.float32) + [40, 60, 110]; A = []
    for i in range(n): m = np.zeros((H * 4, W * 4), np.uint8); cv2.ellipse(m, (int(1280 + 6 * i), 760), (170, 220), 0, 0, 360, 255, -1); cv2.ellipse(m, (int(1280 + 6 * i), 1440), (460, 480), 0, 0, 360, 255, -1); A.append(cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 1.2))
    F = [who * a[..., None] + wall * (1 - a[..., None]) for a in A]; word = np.zeros((H, W), np.float32); word[60:200, 60:600] = 1; got = lay(F[5], A[5], word, (255, 255, 255)); true = who * A[5][..., None] + (wall * (1 - word[..., None]) + 255 * word[..., None]) * (1 - A[5][..., None]); err = np.abs(got - true)[A[5] > .02]
    say('edge of the person', err.max() < 6, f'at most {err.max():.1f} of 255 from the true picture, plain laying over gives {np.abs(F[5] * A[5][..., None] + 255 * (1 - A[5][..., None]) - true)[60:200, 60:600].max():.0f}')
    src = os.path.join(d, 'p.mp4'); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-f', 'lavfi', '-i', 'sine=440:d=1', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', src], stdin=subprocess.PIPE)
    for f in F: p.stdin.write((f + rng.normal(0, 1.5, f.shape)).clip(0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); it = iter(range(99)); rough = lambda g: np.clip(cv2.GaussianBlur(A[min(next(it), n - 1)], (0, 0), 3) + rng.normal(0, .02), 0, 1); M = masks(src, 0, n, 'made', rough); e = np.mean([np.abs(M[i] - A[i]).mean() for i in range(1, n - 1)]); e0 = np.mean([np.abs(cv2.GaussianBlur(a, (0, 0), 3) - a).mean() for a in A]); say('rough mask of a moving person', e < .7 * e0, f'error {e / e0:.0%} of the rough mask, no trail')
    if not font: print('skipped: no test font found'); return bad
    t = head(M); s, base = place('QUIET', font, W, H, t, None, None, .5); c = -ImageFont.truetype(font, s).getbbox('H', anchor='ls')[1]; say('word above the head', abs(t - 135) < 3 and abs((base - t) / c - .16) < .03 and base - c > .02 * H, f'top of the head found at {t:.0f} (true 135), feet {(base - t) / c:.0%} of the letter height below it')
    try: place('QUIET', font, W, H, 20, None, None, .5); say('no room above the head', False, 'accepted')
    except SystemExit as x: say('no room above the head', 'free above' in str(x), 'refused with advice')
    r = film(src, os.path.join(d, 'o.mp4'), 'BEHIND', font, 0, 1, y=.6, size=.3, model='made'); g = list(frames(os.path.join(d, 'o.mp4'))); h = list(r['hidden'].values()); snd = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', os.path.join(d, 'o.mp4')], capture_output=True, text=True).stdout
    face = np.abs(g[12][170:190, 325:345].astype(int) - [40, 60, 110]).max(); say('word at the sides', len(g) == n and 'audio' in snd and face < 14 and h[0] < .1 and .3 < max(h[2:4]) < .6, f'{len(g)} pictures and sound kept, face untouched, hidden {h[0]:.0%} at the ends and {max(h[2:4]):.0%} in the middle'); say('warning for lost letters', bool(report(r)) == (max(h) > .6), 'follows the measured share')
    c = np.zeros((90, 160, 4), np.uint8); c[:, :80] = [0, 0, 220, 255]; cv2.imwrite(os.path.join(d, 'l.png'), c); film(src, os.path.join(d, 'l.mp4'), None, None, 0, 1, model='made', layer=os.path.join(d, 'l.png'), dim=.8); g = list(frames(os.path.join(d, 'l.mp4')))[12].astype(int)
    say('picture behind, room dark', abs(g[60, 100] - [0, 0, 220]).max() < 14 and abs(g[60, 540] - wall[60, 540] * .2).max() < 14 and abs(g[180, 335] - [40, 60, 110]).max() < 14, 'picture in place, clear half shows the darkened room, person unchanged')
    run = ['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', "color=blue:s=160x90:r=24:d=0.5,format=yuv420p", '-f', 'lavfi', '-i', "color=red:s=160x90:r=24:d=0.5,format=yuv420p", '-filter_complex', 'concat=n=2', os.path.join(d, 'm.mp4')]; subprocess.run(run, check=True); film(src, os.path.join(d, 'k.mp4'), None, None, 0, 1, model='made', layer=os.path.join(d, 'm.mp4')); g = list(frames(os.path.join(d, 'k.mp4'))); say('film behind keeps its own time', g[8][60, 540, 0] > 200 and g[16][60, 540, 2] > 200, 'changes colour at the right moment')
    import shutil; shutil.rmtree(d, ignore_errors=True); print(f'{bad} failed'); return bad


if __name__ == '__main__':
    if '--test' in sys.argv: sys.exit(1 if test() else 0)
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('src'); q.add_argument('out', nargs='?'); q.add_argument('--word'); q.add_argument('--font'); q.add_argument('--at', type=float, default=0); q.add_argument('--until', type=float)
    q.add_argument('--size', type=float, help='letter height as a share of the picture height, 0.3'); q.add_argument('--y', type=float); q.add_argument('--x', type=float, default=.5); q.add_argument('--colour', default='#FFFFFF'); q.add_argument('--model', default='isnet-general-use'); q.add_argument('--alpha'); q.add_argument('--layer', help='picture or film to put behind the person'); q.add_argument('--dim', type=float, default=0, help='0 to 1, how dark the room gets'); a = q.parse_args()
    if not a.alpha and not (a.out and (a.word or a.layer or a.dim)): q.error('give out and --word, --layer or --dim, or use --alpha FOLDER')
    if a.word and not a.font: q.error('--word needs --font')
    r = film(a.src, a.out, a.word, a.font, a.at, a.until, a.size, a.y, a.x, a.colour, a.model, a.alpha, layer=a.layer, dim=a.dim)
    if r: report(r); print(f'wrote {a.out}. Look at {a.out}.proof.jpg')
