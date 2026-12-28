#!/usr/bin/env python3
"""Checks rendered pictures, a finished film or a render log. Second half of qa.py: what only the picture shows.

    python qa_frames.py render/01-street --from 1 --to 120 [--size 1920x1080] [--cuts 49] [--loop] [--alpha] [--sheet look.jpg]
    python qa_frames.py film.mp4 [--fps 24] [--seconds 10] [--size 1080x1920] [--cuts 2.0,4.5] [--hits 1.5,3.0] [--silent]
    python qa_frames.py --log render/01-street/log1.txt
    python qa_frames.py --before old/ --after new/ [--part 0.3,0.2,0.6,0.7]     did the repair change what it should and nothing else?
    python qa_frames.py --test

--cuts are pictures in a folder and seconds in a film. The numbers are those of references/qa.md. Exit code 1 when a REPAIR is left.
Light leaks, wrong shadows, wrong reflections and sense need eyes: open the sheet. Needs opencv-python, numpy and FFmpeg."""
import argparse, json, os, pathlib, re, subprocess, sys, tempfile
import cv2
import numpy as np
L = []


def found(n, at, what, fix, level='REPAIR'): L.append({'n': n, 'at': at, 'what': what, 'fix': fix, 'level': level})
def read(p):
    try: return cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_UNCHANGED)
    except (OSError, cv2.error): return None


def eight(i): return i if i.dtype == np.uint8 else np.clip(i / 257 if i.dtype == np.uint16 else i * 255, 0, 255).astype(np.uint8)
def grey(i): return cv2.cvtColor(i[:, :, :3], cv2.COLOR_BGR2GRAY) if i.ndim == 3 else i


def folder(A):
    """Pictures by number. Missing and broken ones are reported here."""
    D = {}; paths = {}
    for p in pathlib.Path(A.what).iterdir():
        m = re.search(r'(\d+)\.(png|jpe?g|tiff?|webp)$', p.name, re.I)
        if m: paths[int(m[1])] = p
    if not paths: sys.exit('no numbered pictures here')
    a, b = A.first or min(paths), A.last or max(paths); gone = [f for f in range(a, b + 1) if f not in paths]
    if gone: found(119, gone[0], f'{len(gone)} pictures are missing: {gone[:8]}', 'render only these again')
    sizes = {}
    for f in range(a, b + 1):
        if f not in paths: continue
        i = read(paths[f])
        if i is None or not i.size: found(120, f, 'broken file', 'delete it and render it again'); continue
        sizes.setdefault((i.shape[1], i.shape[0]), []).append(f)
        if A.alpha and (i.ndim < 3 or i.shape[2] < 4): found(132, f, 'has no transparent layer', 'Film Transparent on, PNG with RGBA') if not any(x['n'] == 132 for x in L) else None
        elif A.alpha and i.shape[2] == 4 and (i[:, :, 3].min() == i[:, :, 3].max()): found(132, f, 'the transparent layer is all one value', 'Film Transparent on') if not any(x['n'] == 132 for x in L) else None
        yield f, eight(i)
    if A.size:
        for s, v in sizes.items():
            if f'{s[0]}x{s[1]}' != A.size: found(124, v[0], f'{len(v)} pictures are {s[0]}x{s[1]}', f'{A.size}, resolution at 100%')
    elif len(sizes) > 1: found(124, min(v[0] for v in sizes.values()), f'different sizes: {sorted(sizes)}', 'one size for all')


def film(A, w, h):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', A.what, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-fps_mode', 'passthrough', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); n = 0
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3: yield n, np.frombuffer(b, np.uint8).reshape(h, w, 3); n += 1
    p.wait()


def sparks(i, before):
    """Single very bright points that were not there one picture ago: fireflies. Stars and lamps stay in place and do not count."""
    g = grey(i).astype(np.int16); m = cv2.medianBlur(i[:, :, :3], 5); m = grey(m).astype(np.int16); hot = ((g - m > 70) & (g > 170)).astype(np.uint8)
    if not hot.any(): return hot, 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(hot, connectivity=8); small = [k for k in range(1, n) if st[k, 4] <= 6]; keep = np.isin(lab, small); old = cv2.dilate(before, np.ones((5, 5), np.uint8)) if before is not None else np.zeros_like(hot)
    return hot, sum(not old[lab == k].any() for k in small) if len(small) < 3000 else len(small)


def bands(g):
    """Share of the picture where a soft change shows as steps: flat stripes with one clean edge and no grain."""
    a = g.astype(np.int16); h, w = a.shape; n = 64; bad = all_ = 0
    for y in range(0, h - n, n):
        for x in range(0, w - n, n):
            b = a[y:y + n, x:x + n]; r = int(b.max() - b.min())
            if r > 14 or b.mean() < 4 or b.mean() > 250: continue
            all_ += 1; dx, dy = np.abs(np.diff(b, axis=1)), np.abs(np.diff(b, axis=0)); steps = max((dx > 0).mean(), (dy > 0).mean())
            if 2 <= r and steps < .13 and max(dx.max(), dy.max()) <= 3: bad += 1
    return bad / max(1, (h // n) * (w // n))


def dotted(i):
    """Share of the picture that is full of small light dots, as on wet ground whose bumps are smaller than a pixel. Streaks of rain are long and do not count."""
    g = grey(i); h, w = g.shape; k = 2 * max(2, round(w / 900)) + 1; m = cv2.medianBlur(g, k); n, _, st, c = cv2.connectedComponentsWithStats((g.astype(int) - m > 18).astype(np.uint8), connectivity=8); st, c = st[1:], c[1:]
    ok = (st[:, 2] <= k + 1) & (st[:, 3] <= k + 1) & (st[:, 3] <= 2 * st[:, 2] + 1) & (st[:, 2] <= 2 * st[:, 3] + 1); c = c[ok]; H = np.histogram2d(c[:, 1], c[:, 0], bins=[max(1, round(h / w * 24)), 24], range=[[0, h], [0, w]])[0]; return float((H >= 10).mean())


def pictures(it, A, cuts, at, fps):
    """One pass over all pictures. Everything in time is measured on a small copy, points and stripes at full size."""
    G = []; F = []; C = []; hot = None; spark = []; band = []; dots = []; over = []; under = []; keep = {}
    for f, i in it:
        g = grey(i); F.append(f); s = cv2.resize(g, (96, 96), interpolation=cv2.INTER_AREA).astype(np.float32); G.append(s); C.append(cv2.resize(i[:, :, :3], (24, 24), interpolation=cv2.INTER_AREA).astype(np.float32))
        over.append(float((i[:, :, :3].min(2) >= 253).mean()) if i.ndim == 3 else 0); under.append(float(np.percentile(g, 97)))
        was = hot; hot, n = sparks(i, hot); spark.append(n if was is not None else 0)
        if len(F) % max(1, round(fps / 2)) == 1: band.append((bands(g), f)); dots.append((dotted(eight(i)), f))
        if len(F) % 12 == 1: keep[f] = cv2.resize(i[:, :, :3], (480, max(2, 480 * i.shape[0] // i.shape[1])), interpolation=cv2.INTER_AREA)
    if len(G) < 2: sys.exit('fewer than two pictures')
    G = np.array(G); m = G.mean((1, 2)); sd = G.std((1, 2)); C = np.array(C); d = np.abs(np.diff(G, axis=0)).mean((1, 2)); cut = lambda k: any(abs(F[k] - c) <= 1 for c in cuts); typ = float(np.median(d))
    once = lambda idx: [k for k in idx if k - 1 not in idx]
    black = [k for k in range(len(F)) if m[k] < 1.5 and sd[k] < 1.5]; white = [k for k in range(len(F)) if m[k] > 250 and sd[k] < 3]; dark = [k for k in range(len(F)) if k not in black and m[k] < 6 and np.percentile(G[k], 99) < 24]
    if len(black) == len(F): found(121, at(F[0]), 'every picture is black', 'look at the camera, the light and the log')
    else:
        for k in once(black)[:5]: found(121, at(F[k]), 'black picture', 'render it again')
        if len(dark) > len(F) * .5: found(96, at(F[0]), 'almost the whole film is close to black', 'more light or exposure', 'NOTE')
        else: [found(123, at(F[k]), 'almost black picture between lighter ones', 'render it again') for k in once(dark)[:5]]
    for k in once(white)[:5]: found(122, at(F[k]), 'white picture', 'render it again')
    if np.median(over) > .04: found(95, at(F[int(np.argmax(over))]), f'{max(over):.0%} of the picture is burnt out to plain white', 'less light or exposure. A white ground is fine', 'NOTE')
    lit = [u for k, u in enumerate(under) if k not in black]
    if lit and np.median(lit) < 60 and not any(x['n'] == 96 for x in L): found(96, at(F[0]), f'nothing is brighter than {np.median(lit):.0f} of 255', 'more light, or say that it is meant', 'NOTE')
    s = [n for k, n in enumerate(spark) if k and not cut(k) and d[k - 1] < 8]
    if s and np.mean(np.array(s) >= 3) > .3: k = int(np.argmax(spark)); found(94, at(F[k]), f'about {int(np.median(s))} bright points that jump in each picture', 'more samples, clamp indirect light, denoise. Rain, snow and sparks are fine', 'NOTE')
    x = float(np.median([q[0] for q in dots])) if dots else 0
    if x > .12: found(94, at(max(dots)[1]), f'{x:.0%} of the picture is full of small white dots', 'blocks.calm for the shiny ground, more samples. A paper look in a drawn film is fine', 'REPAIR' if os.path.isdir(A.what) else 'NOTE')
    b = max(band, default=(0, 0))
    if b[0] > .12: found(102, at(b[1]), f'soft light shows as stripes in {b[0]:.0%} of the picture', '16 bit pictures, a little grain or dither')
    # time
    freeze = [k for k in range(len(d)) if d[k] < .02]; run = 0
    single = [k for k in freeze if 0 < k < len(d) - 1 and d[k - 1] > .15 and d[k + 1] > .15]
    if len(single) >= 3 and len(single) > .15 * len(d): found(109, at(F[single[0]]), f'every {round(len(d) / len(single))}. picture is a copy of the one before', 'the frame rate was changed. Render at the final rate', 'NOTE')
    elif single: found(111, at(F[single[0] + 1]), f'{len(single)} doubled pictures', 'render them again or look at the join')
    for k in range(len(d)):
        run = run + 1 if d[k] < .02 else 0
        if run == round(fps * 1.5): found(110, at(F[k - run + 1]), 'nothing moves for more than 1.5 seconds', 'fine if words are read there', 'NOTE')
    for k in range(1, len(d) - 1):
        near = np.median(np.r_[d[max(0, k - 6):k], d[k + 1:k + 7]])
        if d[k] > 9 and d[k] > near * 6 and not cut(k + 1) and k + 1 not in black + white and k not in black + white: found(105, at(F[k + 1]), 'jump between two pictures', 'name it with --cuts if it is a cut, otherwise look at the movement')
    alt = np.array([m[k] - (m[k - 1] + m[k + 1]) / 2 for k in range(1, len(m) - 1)]); fl = [k + 1 for k in range(1, len(alt)) if abs(alt[k]) > 1.2 and abs(alt[k - 1]) > 1.2 and alt[k] * alt[k - 1] < 0]
    if len(fl) > 2: found(100, at(F[fl[0]]), f'the light flickers in {len(fl)} pictures', 'fixed noise seed, more samples, bake the light')
    elif len(G) > 6:                                                          # one place only: a texture, smoke, a thin line
        B = G.reshape(len(G), 12, 8, 12, 8).mean((2, 4)); q = B[1:-1] - (B[:-2] + B[2:]) / 2; sw = ((q[1:] * q[:-1] < 0) & (np.minimum(abs(q[1:]), abs(q[:-1])) > 2.5)).mean(0)
        if sw.max() > .4: y, x = np.unravel_index(sw.argmax(), sw.shape); found(28, at(F[0]), f'one place flickers, {(x + .5) / 12:.0%} from the left and {(y + .5) / 12:.0%} from above', 'two faces in one place, a too fine picture, or smoke with little detail')
    for k in range(6, len(m) - 6):
        a, b_ = m[k - 5:k].mean(), m[k + 1:k + 6].mean()
        if abs(b_ - a) > 8 and abs(m[k] - m[k - 1]) > .5 * abs(b_ - a) and not any(cut(j) for j in range(k - 2, k + 3)):
            u, v = G[k - 1] - m[k - 1], G[k + 1] - m[k + 1]; r = float((u * v).sum() / (np.sqrt((u * u).sum() * (v * v).sum()) + 1e-6))
            if r > .9: found(87, at(F[k]), f'the light jumps by {b_ - a:+.0f} of 255 while the picture stays the same', 'same exposure for all parts of the shot'); break
    if A.loop:
        e = float(np.abs(G[-1] - G[0]).mean())
        if e > max(1.2, 2.5 * typ): found(114, at(F[-1]), 'the end does not lead into the start', 'last picture one step before the first')
    col = C.reshape(len(C), -1, 3).mean(1)
    if A.sheet:
        pick = sorted({F[0], F[len(F) // 2], F[-1]} & set(keep) | set(list(keep)[:: max(1, len(keep) // 9)]))[:12]; T = [cv2.putText(keep[f].copy(), str(at(f)), (12, 30), cv2.FONT_HERSHEY_SIMPLEX, .8, (255, 255, 255), 2) for f in pick]
        while len(T) % 3: T.append(np.zeros_like(T[0]))
        cv2.imencode('.jpg', np.vstack([np.hstack(T[k:k + 3]) for k in range(0, len(T), 3)]), [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(A.sheet)
    return len(F), col


def one_film(A):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', A.what], capture_output=True, text=True, errors='replace')
    try: I = json.loads(r.stdout); v = next(s for s in I['streams'] if s['codec_type'] == 'video')
    except (ValueError, KeyError, StopIteration): found(133, 0, 'the file cannot be opened', 'write it again, the export was stopped'); return
    if r.stderr.strip(): found(133, 0, 'the file has faults: ' + r.stderr.strip()[:90], 'write it again')
    e = subprocess.run(['ffmpeg', '-v', 'error', '-i', A.what, '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr.strip()
    if e: found(134, 0, 'some pictures or sounds cannot be read: ' + e.splitlines()[0][:90], 'write it again')
    n, k = map(int, v['avg_frame_rate'].split('/')); fps = n / max(1, k); w, h = v['width'], v['height']; a = next((s for s in I['streams'] if s['codec_type'] == 'audio'), None); sec = float(v.get('duration', I['format']['duration']))
    if A.fps and abs(fps - A.fps) > .02: found(125, 0, f'{fps:.2f} pictures a second', f'{A.fps:g} wanted')
    if A.size and A.size != f'{w}x{h}': found(124, 0, f'size {w}x{h}', f'{A.size} wanted')
    if A.seconds and abs(sec - A.seconds) > .1: found(127, 0, f'{sec:.2f} s long', f'{A.seconds:g} s wanted')
    tags = [v.get(x) for x in ('color_space', 'color_primaries', 'color_transfer')]
    if any(t in (None, 'unknown') for t in tags): found(131, 0, 'the file does not say which colours it uses', 'write bt709 for all three, otherwise phones guess', 'NOTE')
    if v.get('pix_fmt') not in ('yuv420p', 'yuvj420p') and not A.alpha: found(131, 0, f"pixel format {v.get('pix_fmt')}", 'yuv420p for phones and social media')
    if A.alpha and 'a' not in v.get('pix_fmt', '').replace('gray', ''): found(132, 0, 'has no transparent layer', 'ProRes 4444 or WebM with alpha')
    cuts = [round(float(x) * fps) for x in A.cuts.split(',') if x]; got, _ = pictures(film(A, w, h), A, cuts, lambda f: f'{f / fps:.2f} s', fps)
    if v.get('nb_frames') and abs(int(v['nb_frames']) - got) > 1 or abs(got - sec * fps) > 2: found(126, 0, f"{got} pictures can be read, {v.get('nb_frames', round(sec * fps))} were promised", 'write it again')
    if a is None:
        if not A.silent: found(130, 0, 'there is no sound', 'say --silent if that is meant')
        return
    if abs(float(a.get('start_time', 0)) - float(v.get('start_time', 0))) > .045 or abs(float(a.get('duration', sec)) - sec) > .15: found(128, 0, 'sound and picture do not start or end together', 'cut both to the same length')
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A.what, '-vn', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    raw = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A.what, '-vn', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    top = np.abs(raw) >= .985; flat = (top[:-2] & top[1:-1] & top[2:]).sum() if len(top) > 2 else 0
    if flat > 20: found(129, 0, f'the sound is cut off at the top in {flat} places', 'mix it lower, peak at -1 dB')
    z = 4800; e = np.sqrt((x[:len(x) // z * z].reshape(-1, z) ** 2).mean(1)) if len(x) >= z else np.zeros(1)
    if e.max() < 1e-3: found(130, 0, 'the sound is silent', 'look at the mix')
    else:
        q = e < 1e-3; run = 0
        for i, s in enumerate(q):
            run = run + 1 if s else 0
            if run == 20: found(130, f'{(i - 19) / 10:.1f} s', 'more than two seconds of silence', 'fine if it is meant', 'NOTE')
    for t in [float(t) for t in A.hits.split(',') if t]:                       # a sound that belongs to something in the picture
        s = 240; c = x[max(0, int((t - .3) * 48000)):int((t + .3) * 48000)]; c = np.sqrt((c[:len(c) // s * s].reshape(-1, s) ** 2).mean(1)) if len(c) > s else np.zeros(1); j = int(np.argmax(np.diff(c))) + 1 if len(c) > 2 else 0; late = j * s / 48000 - min(t, .3)
        if abs(late) > .06: found(128, f'{t:.2f} s', f'the sound comes {abs(late):.2f} s too {"late" if late > 0 else "early"}', 'move it on the picture')


LOG = ((141, r'Traceback \(most recent call last\)|^\w*(Error|Exception): ', 'a script stopped with an error'), (144, r'out of (GPU |device |video )?memory|CUDA_ERROR_OUT_OF_MEMORY|OUT_OF_DEVICE_MEMORY|std::bad_alloc|Malloc returns null', 'memory was full'), (27, r'(shader|kernel).{0,60}(fail|error)|(failed|error).{0,40}(compil|link).{0,30}(shader|kernel|program)', 'a material could not be prepared'), (90, r'Shadow buffer full', 'shadows are missing: eevee.shadow_pool_size 1024, smaller or fewer soft lights'), (142, r'Unable to open|cannot (open|read) file|EXCEPTION_ACCESS_VIOLATION|Segmentation fault|Blender quit unexpectedly|^Error: (?!Shadow buffer)', 'the render did not run as planned'), (16, r'(cannot|could not|unable to) (find|load) (image|texture)', 'a picture was not found'))


def log(path):
    t = pathlib.Path(path).read_text(encoding='utf8', errors='replace'); lines = t.splitlines()
    for n, pat, what in LOG:
        for i, l in enumerate(lines):
            if re.search(pat, l, re.I | re.M):
                last = next((q for q in lines[i:i + 40] if re.match(r'\w*(Error|Exception)\b', q)), l) if n == 141 else l; found(n, f'line {i + 1}', f'{what}: {last.strip()[:110]}', 'read the lines above it'); break
    mem = [float(a) * (1024 if b == 'G' else 1) for a, b in re.findall(r'\bMem:\s*([\d.]+)([MG])', t)]
    if len(mem) > 20:
        k = np.polyfit(range(len(mem)), mem, 1)[0] * len(mem)
        if k > .5 * mem[0] + 200 and mem[-1] > 1.4 * mem[0]: found(143, 'log', f'memory grows from {mem[0]:.0f} to {mem[-1]:.0f} MB', 'start Blender again for each part, persistent data off')


def compare(A):
    """After a repair: the part that was wrong must differ, the rest must stay."""
    P = [{int(re.search(r'(\d+)\.\w+$', p.name)[1]): p for p in pathlib.Path(x).iterdir() if re.search(r'\d+\.(png|jpe?g)$', p.name)} for x in (A.before, A.after)]; both = sorted(set(P[0]) & set(P[1])); inn, out = [], []
    if not both: sys.exit('no pictures with the same number')
    for f in both:
        a, b = (cv2.GaussianBlur(eight(read(q[f]))[:, :, :3], (3, 3), 0).astype(np.float32) for q in P)
        if a.shape != b.shape: sys.exit(f'picture {f} has another size')
        d = np.abs(a - b).mean(2); h, w = d.shape; x0, y0, x1, y1 = [float(v) for v in A.part.split(',')] if A.part else (0, 0, 1, 1); k = np.zeros_like(d, bool); k[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = True; inn.append(float(d[k].mean())); out.append(float(d[~k].mean()) if (~k).any() else 0.0)
    print(f'{len(both)} pairs. Change inside {np.mean(inn):.2f}, outside {np.mean(out):.2f} of 255')
    if max(inn) < .3: found(148, both[0], 'the picture is the same as before: the repair did nothing that can be seen', 'look for another cause')
    if A.part and max(out) > 1.5: found(113, both[int(np.argmax(out))], f'the rest of the picture changed too, by {max(out):.1f}', 'something else was touched', 'NOTE')


def test():
    d = pathlib.Path(tempfile.mkdtemp()); bad = []; rng = np.random.default_rng(1); W, H = 320, 192
    def scene(k, x=0.0, light=1.0):
        y, u = np.mgrid[0:H, 0:W]; b = 70 + 50 * np.sin(u / 23 + 1) * np.cos(y / 17) + rng.normal(0, 1.2, (H, W)); i = np.repeat(b[:, :, None], 3, 2); c = int(40 + x); i[60:120, c:c + 50] = (60, 120, 210); return np.clip(i * light, 0, 255).astype(np.uint8)
    def go(name, change, want, n=36, **k):
        p = d / name; p.mkdir()
        for f in range(1, n + 1):
            i = change(f)
            if i is not None: cv2.imencode('.png', i)[1].tofile(str(p / f'f{f:04d}.png'))
        run(name, str(p), want, **{'first': 1, 'last': n, **k})
    def run(name, what, want, **k):
        L.clear(); A = argparse.Namespace(**{**dict(what=what, first=0, last=0, size='', cuts='', loop=False, alpha=False, sheet='', fps=0, seconds=0, hits='', silent=False), **k})
        if os.path.isdir(what): pictures(folder(A), A, [int(x) for x in A.cuts.split(',') if x], lambda f: f, 24)
        elif what.endswith('.txt'): log(what)
        else: one_film(A)
        n = {x['n'] for x in L}; ok = set(want) <= n if want else not n; print(('ok     ' if ok else 'FAILED ') + f'{name}: ' + (f'found {sorted(n)}, wanted {want}' if want else 'quiet' if not n else f'not quiet, {L}'), flush=True); ok or bad.append(name)
    mv = lambda f: scene(f, f * 3)
    go('clean', mv, []); go('missing', lambda f: None if f in (7, 8) else mv(f), [119]); go('black', lambda f: mv(f) * 0 if f == 9 else mv(f), [121]); go('white', lambda f: mv(f) * 0 + 255 if f == 9 else mv(f), [122]); go('nearly black', lambda f: (mv(f) * .06).astype(np.uint8) if f == 9 else mv(f), [123])
    go('size', lambda f: mv(f)[:100] if f == 9 else mv(f), [124]); go('burnt', lambda f: np.where(np.arange(W)[None, :, None] < 60, 255, mv(f)).astype(np.uint8), [95]); go('dark', lambda f: (mv(f) * .25).astype(np.uint8), [96])
    def points(f):
        i = mv(f); y, x = rng.integers(5, H - 5, 9), rng.integers(5, W - 5, 9); i[y, x] = 255; return i
    go('fireflies', points, [94]); star = [(20, 30), (30, 200), (150, 250), (170, 90), (10, 300)]
    def stars(f):
        i = mv(f)
        for y, x in star: i[y, x] = 255
        return i
    go('stars that stay', stars, [])
    go('stripes', lambda f: np.repeat((60 + np.arange(W) // 28)[None, :, None].repeat(H, 0), 3, 2).astype(np.uint8) if f != 3 else mv(f), [102], cuts='3,4')
    go('light flickers', lambda f: scene(f, f * 3, 1 + .06 * (-1) ** f), [100]); go('light jumps', lambda f: scene(f, f * 3, 1.25 if f > 18 else 1), [87]); go('jump', lambda f: mv(f) if f < 18 else np.roll(scene(f, 0), 70, 1)[::-1], [105]); go('the same as a cut', lambda f: mv(f) if f < 18 else np.roll(scene(f, 0), 70, 1)[::-1], [], cuts='18')
    def spot(f): i = mv(f); i[150:180, 250:290] = 60 if f % 2 else 110; return i
    go('one place flickers', spot, [28]); P = {f: mv(f) for f in range(1, 37)}; go('doubled', lambda f: P[f - 1] if f == 12 else P[f], [111]); go('half rate', lambda f: P[f // 2 * 2 or 1], [109]); go('stands still', lambda f: P[1], [110], n=48)
    go('loop open', mv, [114], loop=True); go('loop closed', lambda f: scene(f, 40 + 30 * np.sin(f / 36 * 2 * np.pi)), [], loop=True); go('no alpha', mv, [132], alpha=True)
    p = d / 'broken'; p.mkdir(); [cv2.imencode('.png', mv(f))[1].tofile(str(p / f'f{f:04d}.png')) for f in range(1, 9)]; (p / 'f0004.png').write_bytes(b'\x89PNG broken'); run('broken file', str(p), [120])
    t = np.arange(48000 * 2) / 48000; tone = lambda g: g * np.sin(2 * np.pi * 220 * t); hit = np.zeros_like(t); hit[48000:52800] = .6 * np.sin(2 * np.pi * 300 * t[:4800])
    def make(name, snd, *more, fps=24):
        f = str(d / name); s = str(d / (name + '.raw')); snd.astype(np.float32).tofile(s); q = d / 'src'; q.mkdir(exist_ok=True); [cv2.imencode('.png', scene(k, k * 2))[1].tofile(str(q / f'f{k:04d}.png')) for k in range(1, 49)] if not any(q.iterdir()) else None
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-i', str(q / 'f%04d.png'), '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', s, '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', *more, f], check=True); return f
    good = make('good.mp4', tone(.3) + hit); run('good film', good, [], size='320x192', fps=24, seconds=2, hits='1.0'); run('film with other numbers', good, [124, 125, 127], size='640x384', fps=30, seconds=5); run('sound late', good, [128], hits='0.8'); run('clipped sound', make('loud.mp4', np.clip(tone(3), -1, 1), '-b:a', '320k'), [129]); run('silent sound', make('mute.mp4', tone(0)), [130]); run('sound shorter', make('short.mp4', tone(.3)[:48000]), [128])
    b = bytearray(open(good, 'rb').read()); h = d / 'hurt.mp4'; k = b.find(b'mdat') + len(b) // 4
    b[k:k + 40000] = rng.integers(0, 255, len(b[k:k + 40000]), dtype=np.uint8).tobytes(); h.write_bytes(bytes(b)); run('damaged film', str(h), [134]); h = d / 'cut.mp4'; h.write_bytes(open(good, 'rb').read()[:9000]); run('half a file', str(h), [133])
    q = d / 'log.txt'; q.write_text('Fra:1 Mem:900.0M\nTraceback (most recent call last):\n  File "x.py"\nKeyError: \'Cup\'\nSystem is out of GPU memory\n' + '\n'.join(f'Fra:{k} Mem:{900 + 60 * k}.0M' for k in range(40))); run('log', str(q), [141, 144, 143]); q = d / 'fine.txt'; q.write_text('\n'.join(f'Fra:{k} Mem:900.0M\nSaved: f{k}.png' for k in range(40))); run('clean log', str(q), [])
    L.clear(); a, b, c = (d / x for x in ('was', 'mended', 'same')); [x.mkdir() for x in (a, b, c)]
    for f in range(1, 4): i = P[f]; j = i.copy(); j[60:120, 200:260] = 200; [cv2.imencode('.png', y)[1].tofile(str(x / f'f{f:04d}.png')) for x, y in ((a, i), (b, j), (c, i))]
    compare(argparse.Namespace(before=str(a), after=str(b), part='.6,.3,.85,.65')); one = not L; compare(argparse.Namespace(before=str(a), after=str(c), part='')); two = any(x['n'] == 148 for x in L); print(('ok     ' if one and two else 'FAILED ') + 'before and after: a real repair is seen, a useless one is reported'); one and two or bad.append('compare')
    print(f'{len(bad)} failed'); sys.exit(bool(bad))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a = p.add_argument; a('what', nargs='?'); a('--from', dest='first', type=int, default=0); a('--to', dest='last', type=int, default=0)
    for k in ('size', 'cuts', 'sheet', 'hits', 'log', 'before', 'after', 'part', 'json'): a('--' + k, default='')
    a('--fps', type=float, default=0); a('--seconds', type=float, default=0)
    for k in ('loop', 'alpha', 'silent', 'test'): a('--' + k, action='store_true')
    A = p.parse_args()
    if A.test: test()
    if A.before: compare(A)
    if A.log: log(A.log)
    if A.what and os.path.isdir(A.what): n, _ = pictures(folder(A), A, [int(x) for x in A.cuts.split(',') if x], lambda f: f, 24); print(n, 'pictures read')
    elif A.what: one_film(A)
    elif not (A.log or A.before): p.error('what shall be checked?')
    for x in sorted(L, key=lambda x: x['level'] != 'REPAIR'): print(f"{x['level']:6} {x['n']:3} at {x['at']}: {x['what']}. Do: {x['fix']}")
    b = sum(x['level'] == 'REPAIR' for x in L); print(f'PICTURES {b} to repair, {len(L) - b} notes' + (f'. Now look at {A.sheet}: light leaks, shadows, reflections, sense' if A.sheet else ''))
    if A.json: json.dump(L, open(A.json, 'w', encoding='utf8'), indent=1)
    sys.exit(1 if b else 0)


if __name__ == '__main__': main()
