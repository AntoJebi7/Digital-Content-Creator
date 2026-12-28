#!/usr/bin/env python3
"""One photo becomes the last picture of a flying take. Writes the prompt, checks the clip, lands it on the photo.

    python hero.py prompt job.json                                   # prompt and cost
    python hero.py check clip.mp4 photo.jpg --seconds 20 --size 720x1280
    python hero.py finish clip.mp4 photo.jpg out.mp4 [--hold 1.2] [--mute]
    python hero.py --test
Needs FFmpeg, numpy and opencv-python."""
import argparse, json, pathlib, subprocess, sys, tempfile
import cv2
import numpy as np

NEED = ('ground', 'behind', 'subject', 'small', 'pieces', 'light', 'framing')
PRICE = .08                                                                      # dollars a second, Meta Model API, 28 December 2026
OUT = ['-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart']


def run(*a): return subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding='utf8', errors='replace')
def words(x): return x if isinstance(x, str) else x[0] if len(x) == 1 else ', '.join(x[:-1]) + ' and ' + x[-1]


def prompt(j):
    """The film in five steps with times. Short takes get fewer steps, because each one needs time to be seen."""
    gone = [k for k in NEED if not j.get(k)]
    if gone: sys.exit('Look at the photo and fill in: ' + ', '.join(gone))
    n = int(j.get('seconds', 20)); assert 4 <= n <= 30, 'Muse Video makes 4 to 30 seconds'
    S = [(.0, f"The sky is full of {words(j['pieces'])}. They fall past the lens, very close. The camera dives between them, rolls and turns hard."),
         (.2, f"Time almost stops: the pieces hang in the air with fine dust while the camera still glides around them. Then at full speed the ground slams together below, {j['ground']}, and a soft wave of dust runs outwards."),
         (.4, f"The large shapes behind build themselves from flying parts while the camera races along them: {words(j['behind'])}."),
         (.6, f"Time slows once more. The main subject comes together in the middle, each part landing with weight: {j['subject']}. Then {words(j['small'])} drop into place."),
         (.8, f"The camera shoots backwards, {j['light']} spreads over the scene, the camera brakes and stands still. The clip ends on @Image1: the same place, framing ({j['framing']}), colours and materials. It holds this picture.")]
    if n < 9: S = [S[0], (.3, S[1][1].split('Then ')[1][0].upper() + S[1][1].split('Then ')[1][1:]), (.55, S[3][1]), (.8, S[4][1])]
    t = [round(a * n) for a, _ in S] + [n]
    return '\n'.join([f"A {n}-second continuous shot, no cuts, {j.get('ratio', '9:16')}, photoreal, filmed by a very fast racing drone." + (f" The place is {j['place']}." if j.get('place') else ''),
                      "@Image1 is the last picture of the film. Every object in the film comes from it, with its size, colour and material.", '',
                      *[f"{t[i]}-{t[i + 1]} s: {x}" for i, (_, x) in enumerate(S)], '',
                      "Heavy, real weight. Motion blur along the flight, light rays in the dust.", "Sound: rushing air, close passes, deep landings, a low wave after each big one. No music. No speech."])


def info(v):
    r = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v).stdout or '{}'); S = r.get('streams', []); p = next((s for s in S if s['codec_type'] == 'video'), None)
    if not p: sys.exit(f'{v} is not a film')
    a, b = p['r_frame_rate'].split('/'); return {'w': p['width'], 'h': p['height'], 'fps': float(a) / float(b), 'sec': float(r['format']['duration']), 'sound': any(s['codec_type'] == 'audio' for s in S)}


def photo(f):
    i = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_COLOR)
    return i if i is not None else sys.exit(f'{f} is not a picture OpenCV can read')


def fill(i, w, h): k = max(w / i.shape[1], h / i.shape[0]); i = cv2.resize(i, (max(w, round(i.shape[1] * k)), max(h, round(i.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); y, x = (i.shape[0] - h) // 2, (i.shape[1] - w) // 2; return i[y:y + h, x:x + w]


def alike(a, b):
    """1 is the same picture. Half from the shapes, half from the colours, both a little soft so that grain does not count."""
    a, b = (cv2.GaussianBlur(cv2.resize(x, (180, round(180 * a.shape[0] / a.shape[1]))), (0, 0), 2) for x in (a, b)); g = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(float) for x in (a, b)]; g = [x - x.mean() for x in g]
    shape = float((g[0] * g[1]).sum() / (np.sqrt((g[0] ** 2).sum() * (g[1] ** 2).sum()) + 1e-6)); return round(max(0, shape) * .5 + max(0, 1 - float(np.abs(a.astype(float) - b).mean()) / 64) * .5, 3)


def cuts(v, fps):
    """Hard cuts. A wild flight changes a lot in every picture, so a cut must stand out from its neighbours and also bring other colours."""
    c = cv2.VideoCapture(str(v)); D, H, last = [], [], None; end = None
    while True:
        ok, f = c.read()
        if not ok: break
        end = f; s = cv2.resize(f, (96, 96), interpolation=cv2.INTER_AREA); h = cv2.calcHist([cv2.cvtColor(s, cv2.COLOR_BGR2HSV)], [0, 2], None, [16, 16], [0, 180, 0, 256]); cv2.normalize(h, h, 1, 0, cv2.NORM_L1)
        if last is not None: D.append(float(np.abs(s.astype(float) - last[0]).mean())); H.append(float(cv2.compareHist(last[1], h, cv2.HISTCMP_BHATTACHARYYA)))
        last = (s, h)
    D, H = np.array(D), np.array(H); out = []
    for i in range(len(D)):
        n = np.r_[D[max(0, i - 6):i], D[i + 1:i + 7]]; m = np.r_[H[max(0, i - 6):i], H[i + 1:i + 7]]
        if len(n) and D[i] > 12 and D[i] > 2.5 * np.median(n) + 4 and H[i] > .25 and H[i] > 2 * np.median(m): out.append(round((i + 1) / fps, 2))
    return out, end


def check(v, p, seconds=None, size=None, ending='ending.png'):
    i = info(v); bad = []; C, last = cuts(v, i['fps']); ref = fill(photo(p), i['w'], i['h']); s = alike(last, ref)
    if C: bad.append(f"hard cut at {', '.join(f'{c} s' for c in C)}: it is not one take")
    if s < .8: bad.append(f'the last picture is not the photo ({s:.2f} of 1). ' + ('Close: use finish' if s > .6 else 'Too far away: make a new clip'))
    if seconds and abs(i['sec'] - seconds) > .5: bad.append(f"{i['sec']:.1f} s long, wanted {seconds}")
    if size and f"{i['w']}x{i['h']}" != size: bad.append(f"{i['w']}x{i['h']}, wanted {size}")
    if not i['sound']: bad.append('no sound')
    if ending: cv2.imencode('.png', np.hstack([last, ref]))[1].tofile(str(ending))
    return {'ending': s, 'cuts': C, 'problems': bad}


def finish(v, p, out, hold=1.2, mute=False):
    i = info(v); d = min(.5, i['sec'] / 4); w, h = i['w'] // 2 * 2, i['h'] // 2 * 2; at = i['sec'] - d
    with tempfile.TemporaryDirectory() as t:
        still = pathlib.Path(t) / 'p.png'; cv2.imencode('.png', fill(photo(p), w, h))[1].tofile(str(still)); snd = i['sound'] and not mute
        f = f"[0:v]fps={i['fps']},scale={w}:{h},format=yuv420p,settb=AVTB,setpts=PTS-STARTPTS[a];[1:v]fps={i['fps']},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,settb=AVTB[b];[a][b]xfade=transition=fade:duration={d}:offset={at:.3f},setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]"
        r = run('ffmpeg', '-v', 'error', '-y', '-i', v, '-loop', '1', '-t', d + hold, '-i', still, '-filter_complex', f + (f";[0:a]apad=pad_dur={hold}[s]" if snd else ''), '-map', '[v]', *(['-map', '[s]', '-c:a', 'aac', '-b:a', '192k', '-shortest'] if snd else ['-an']), *OUT, out)
        if r.returncode: sys.exit(r.stderr[-400:])
    return info(out)


def test():
    bad = 0
    def say(n, ok, t=''):
        nonlocal bad; bad += not ok; print('ok    ' if ok else 'FAILED', n, t)
    with tempfile.TemporaryDirectory() as t:
        T = pathlib.Path(t); rng = np.random.default_rng(1); W, H = 180, 320; big = cv2.resize(rng.integers(0, 255, (60, 50, 3), np.uint8), (900, 1500), interpolation=cv2.INTER_CUBIC); other = cv2.resize(rng.integers(0, 70, (12, 8, 3), np.uint8), (900, 1500)); P = big[600:600 + H, 300:300 + W]; cv2.imwrite(str(T / 'p.png'), P)
        def film(name, cut=False, end=True, sound=True):
            c = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', *(['-f', 'lavfi', '-t', '4', '-i', 'sine=220'] if sound else []), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', str(T / name)], stdin=subprocess.PIPE)
            for k in range(96):
                u = 1 - k / 95; x, y = round(300 + 280 * np.sin(u * 5) * (u > 0)), round(600 + 550 * u * np.cos(u * 4)); src = other if cut and 40 <= k < 70 else big; f = src[y:y + H, x:x + W]; f = cv2.GaussianBlur(f, (0, 0), 1 + 4 * u); c.stdin.write((f if end else 255 - f).astype(np.uint8).tobytes())
            c.stdin.close(); c.wait(); return T / name
        q = lambda f, **k: check(f, T / 'p.png', ending=None, **k)
        a = q(film('good.mp4'), seconds=4, size='180x320'); say('a wild take that ends on the photo is right', not a['problems'], a)
        b = q(film('cut.mp4', cut=True)); say('two hidden cuts are found', len(b['cuts']) == 2, b['cuts'])
        f = film('end.mp4', end=False); c = q(f); say('a wrong ending is found', c['ending'] < .8, c['ending']); say('no sound and wrong length are found', len(q(film('dumb.mp4', sound=False), seconds=20)['problems']) == 2)
        i = finish(f, T / 'p.png', T / 'o.mp4', 1.0); d = q(T / 'o.mp4'); say('finish lands on the photo, longer by the hold, sound kept', d['ending'] > .95 and abs(i['sec'] - 5) < .15 and i['sound'], (d['ending'], round(i['sec'], 2))); say('finish --mute takes the sound off', not finish(f, T / 'p.png', T / 'm.mp4', 1.0, True)['sound'])
        j = json.loads((pathlib.Path(__file__).parent.parent / 'example.json').read_text(encoding='utf8')); L = [prompt({**j, 'seconds': n}) for n in (5, 10, 20)]; say('every fact of the photo is in the prompt', all(words(j[k]).lower() in L[2].lower() for k in NEED), f'{len(L[2])} letters'); say('the times join without a gap', all((x := [tuple(map(int, l.split(' s:')[0].split('-'))) for l in p.splitlines() if ' s: ' in l]) and x[0][0] == 0 and x[-1][1] == n and all(u[1] == w[0] and u[1] > u[0] for u, w in zip(x, x[1:])) for p, n in zip(L, (5, 10, 20))))
    print(f'{bad} failed'); return bad


if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('do', nargs='?', choices=['prompt', 'check', 'finish']); A.add_argument('files', nargs='*'); A.add_argument('--test', action='store_true'); A.add_argument('--seconds', type=float); A.add_argument('--size'); A.add_argument('--hold', type=float, default=1.2); A.add_argument('--mute', action='store_true'); a = A.parse_args()
    if a.test: sys.exit(bool(test()))
    if not a.do or len(a.files) != {'prompt': 1, 'check': 2, 'finish': 3}[a.do]: A.print_help(); sys.exit(2)
    if a.do == 'prompt':
        j = json.loads(pathlib.Path(a.files[0]).read_text(encoding='utf8')); print(prompt(j)); n = j.get('seconds', 20); print(f"\n[not part of the prompt] Over the Meta Model API each try costs about ${n * PRICE:.2f}. Ask before paying." + (' Takes of about 20 s can hide a cut: run check.' if n > 12 else ''), file=sys.stderr)
    elif a.do == 'check': r = check(*a.files, a.seconds, a.size); print(json.dumps(r, indent=1)); sys.exit(bool(r['problems']))
    else: print(finish(*a.files, a.hold, a.mute))
