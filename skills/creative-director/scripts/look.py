#!/usr/bin/env python3
"""Reads a video or picture the user likes, or the user's own clips, and describes how it is made in numbers.

  python look.py reference.mp4 [--sheet sheet.jpg] [--json look.json]
  python look.py mine.mp4 --like reference.mp4        what differs, in words
  python look.py --test

It measures cuts, pace, movement, colours, light, sound and beat. It does not know the subject, the fonts or if it is good.
For that open the sheet and look. Learn the way it is made. Never copy pictures, logos, music or characters of others.
Needs Python 3.10, FFmpeg, opencv-python and numpy."""
import argparse, json, math, pathlib, sys, tempfile
import cv2
import numpy as np
import edit


def beat(a, sr=16000):
    if len(a) < sr * 4: return None
    h = 160; n = (len(a) - 1024) // h; w = np.hanning(1024); S = np.log1p(100 * np.abs(np.array([np.fft.rfft(a[i * h:i * h + 1024] * w) for i in range(n)]))); o = np.maximum(0, np.diff(S, axis=0)).sum(1); o = o - np.convolve(o, np.ones(51) / 51, 'same'); o = np.maximum(o, 0); c = np.correlate(o, o, 'full')[len(o) - 1:]; k = np.arange(len(c)); bpm = np.where(k > 0, 6000 / np.maximum(k, 1), 0); q = c * np.exp(-.5 * (np.log2(np.maximum(bpm, 1) / 118) / .7) ** 2) * ((bpm >= 60) & (bpm <= 190)); i = int(q.argmax()); return round(float(bpm[i])) if c[0] > 0 and c[i] / c[0] > .25 else None
def palette(imgs, n=5):
    x = np.concatenate([cv2.cvtColor(cv2.resize(i, (48, 48), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2LAB).reshape(-1, 3) for i in imgs]).astype(np.float32); cv2.setRNGSeed(1); _, l, c = cv2.kmeans(x, n, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS); k = np.bincount(l.ravel(), minlength=n) / len(l); out = []
    for j in np.argsort(-k): b, g, r = cv2.cvtColor(np.uint8([[np.clip(c[j], 0, 255)]]), cv2.COLOR_LAB2BGR)[0, 0]; out.append([f'#{r:02X}{g:02X}{b:02X}', round(float(k[j]), 2)])
    return out
def camera(a, b):
    """Movement of the whole picture between two small frames: shift and zoom in percent."""
    p = cv2.goodFeaturesToTrack(a, 120, .01, 6)
    if p is None or len(p) < 12: return None
    q, ok, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None); ok = ok.ravel() == 1
    if ok.sum() < 12: return None
    M, _ = cv2.estimateAffinePartial2D(p[ok], q[ok], ransacReprojThreshold=1.5)
    if M is None: return None
    h, w = a.shape; mid = M @ (w / 2, h / 2, 1) - (w / 2, h / 2); return float(np.hypot(*mid) / w * 100), float((math.hypot(M[0, 0], M[1, 0]) - 1) * 100)
def look(f):
    f = str(f); one = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) else None
    def tone(I): x = np.concatenate([cv2.resize(i, (96, 54)).reshape(-1, 3) for i in I]).astype(np.uint8)[None]; g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY); s = cv2.cvtColor(x, cv2.COLOR_BGR2HSV)[..., 1]; m = x[0].mean(0); return {'brightness': round(float(g.mean()) / 255, 2), 'contrast': round(float(np.percentile(g, 95) - np.percentile(g, 5)) / 255, 2), 'saturation': round(float(s.mean()) / 255, 2), 'warmth': round(float(m[2] - m[0]) / 255, 2)}
    if one is not None: return {'size': f'{one.shape[1]}x{one.shape[0]}', 'colours': palette([one]), **tone([one])}, [one]
    I = edit.info(f); cut = edit.scenes(f); every = max(1, round(I['fps'] / 12)); keep, sm, mv, cam, n = [], [], [], [], 0; cf = {round(x * I['fps']) // every for x in cut}
    for n, i in enumerate(edit.frames(f)):
        if n % every: continue
        g = cv2.cvtColor(cv2.resize(i, (240, max(2, round(240 * i.shape[0] / i.shape[1]))), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if sm and len(sm) not in cf and len(sm) - 1 not in cf: mv.append(float(np.abs(g.astype(int) - sm[-1]).mean())); c = camera(sm[-1], g); cam.append(c or (0, 0))
        sm.append(g)
        if len(sm) % max(1, round(12 * I['seconds'] / 40)) == 1 or len(keep) == 0: keep.append(cv2.resize(i, None, fx=360 / i.shape[1], fy=360 / i.shape[1], interpolation=cv2.INTER_AREA))
    S = np.diff([0, *cut, I['seconds']]); a = edit.sound(f) if I['sound'] else np.zeros(0); r = {'size': f"{I['w']}x{I['h']}", 'seconds': round(I['seconds'], 2), 'fps': round(I['fps'], 2), 'shots': len(S), 'shot_length': {'middle': round(float(np.median(S)), 2), 'shortest': round(float(S.min()), 2), 'longest': round(float(S.max()), 2)}, 'first_cut': cut[0] if cut else None, 'cuts': cut, 'movement': round(float(np.mean(mv)), 2) if mv else 0, 'still_share': round(float(np.mean(np.array(mv) < .15)), 2) if mv else 1, 'camera_shift': round(float(np.median([c[0] for c in cam])) * 12, 1) if cam else 0, 'camera_zoom': round(float(np.median([c[1] for c in cam])) * 12, 1) if cam else 0, 'colours': palette(keep), **tone(keep)}
    if len(a) and np.abs(a).max() > 1e-3:
        l, p = edit.loud(f); r |= {'loudness': l, 'beat': beat(a), 'gaps': edit.silence(f)}
        if r['beat'] and len(cut) > 3: b = 60 / r['beat']; ph = np.exp(2j * np.pi * np.array(cut) / b); r['cuts_on_beat'] = round(float(abs(ph.mean())), 2)
    return r, keep
def words(r):
    if 'seconds' not in r: return []
    m = r['shot_length']['middle']; w = ['one shot' if r['shots'] == 1 else f"{'very fast' if m < .8 else 'fast' if m < 1.6 else 'medium' if m < 3.5 else 'calm'} cuts, a shot is about {m} s"]
    w.append('camera nearly still' if abs(r['camera_zoom']) < .6 and r['camera_shift'] < 1 else f"camera moves: {r['camera_shift']}% sideways and {r['camera_zoom']}% zoom a second"); w.append('dark' if r['brightness'] < .3 else 'bright' if r['brightness'] > .7 else 'middle light'); w.append('nearly without colour' if r['saturation'] < .12 else 'soft colour' if r['saturation'] < .35 else 'strong colour'); w.append('warm' if r['warmth'] > .05 else 'cool' if r['warmth'] < -.05 else 'neutral')
    if r.get('beat'): w.append(f"about {r['beat']} beats a minute" + (', cuts follow the beat' if r.get('cuts_on_beat', 0) > .75 else ''))
    return w
def differ(a, b):
    o = []
    if 'seconds' in a and 'seconds' in b:
        x, y = a['shot_length']['middle'], b['shot_length']['middle']
        if max(x, y) / max(min(x, y), .04) > 1.35: o.append(f"shots: {x} s here, {y} s there. Cut {'faster' if x > y else 'slower'}")
        if abs(a['movement'] - b['movement']) > .35 * max(a['movement'], b['movement'], 1): o.append(f"{'less' if a['movement'] < b['movement'] else 'more'} movement than there ({a['movement']} against {b['movement']})")
    for k, up, dn in (('brightness', 'brighter', 'darker'), ('contrast', 'harder', 'softer'), ('saturation', 'more colourful', 'less colourful'), ('warmth', 'warmer', 'cooler')):
        if abs(a[k] - b[k]) > .08: o.append(f'{k}: {a[k]} here, {b[k]} there. Make it {up if a[k] < b[k] else dn}')
    return o or ['no large difference in what can be measured']
def sheet(imgs, out):
    n = min(len(imgs), 40); I = [imgs[round(i * (len(imgs) - 1) / max(1, n - 1))] for i in range(n)]; c = min(8, n); h, w = I[0].shape[:2]; k = 220 / w; h2 = round(h * k); S = np.full((math.ceil(n / c) * h2, c * 220, 3), 20, np.uint8)
    for i, x in enumerate(I): S[i // c * h2:(i // c + 1) * h2, i % c * 220:(i % c + 1) * 220] = cv2.resize(x, (220, h2), interpolation=cv2.INTER_AREA)
    cv2.imencode('.jpg', S)[1].tofile(str(out))
def test():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        d = pathlib.Path(d); big = cv2.resize(np.random.default_rng(2).integers(0, 255, (60, 100, 3)).astype(np.uint8), (800, 480), interpolation=cv2.INTER_CUBIC); tint = [np.array(c) for c in ((.3, .5, 1), (1, .5, .3), (.5, 1, .5), (.9, .9, .9))]
        def dr(i): z = 1 + (i % 25) / 25 * .1; return cv2.warpAffine(big, np.float32([[z, 0, 160 - 400 * z], [0, z, 90 - 240 * z]]), (320, 180)) * tint[i // 25 % 4]
        v = edit.made(d / 'v.mp4', 200, dr); sr = 48000; t = np.arange(sr * 8) / sr; import wave; x = np.exp(-(t % .5) * 30) * np.sin(2 * np.pi * 90 * t) * .8; w = wave.open(str(d / 'a.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32000).astype(np.int16).tobytes()); w.close(); edit.ff('-i', v, '-i', d / 'a.wav', '-c:v', 'copy', d / 'f.mp4'); r, k = look(d / 'f.mp4'); assert r['shots'] == 8 and r['shot_length']['middle'] == 1 and abs(r['camera_zoom'] - 10) < 2 and r['beat'] in (119, 120, 121) and r['cuts_on_beat'] > .95, r; sheet(k, d / 's.jpg'); print('ok   ', r['shots'], 'shots of 1 s, zoom', r['camera_zoom'], '% a second where 10 is right, beat', r['beat'], 'of 120, cuts on the beat', r['cuts_on_beat'])
        a = {'brightness': .5, 'contrast': .5, 'saturation': .5, 'warmth': 0}; assert differ(a, a | {'saturation': .2}) == ['saturation: 0.5 here, 0.2 there. Make it less colourful']; print('ok    difference in words')


if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('file', nargs='?'); A.add_argument('--like'); A.add_argument('--sheet'); A.add_argument('--json'); A.add_argument('--test', action='store_true'); A = A.parse_args()
    if A.test: test(); sys.exit()
    if not A.file: sys.exit('Which file?')
    r, k = look(A.file); print(json.dumps(r)); print('\n'.join('- ' + w for w in words(r)))
    if A.like: print('Compared:'); print('\n'.join('- ' + w for w in differ(r, look(A.like)[0])))
    if A.sheet: sheet(k, A.sheet); print(A.sheet)
    if A.json: pathlib.Path(A.json).write_text(json.dumps(r, indent=1), encoding='utf8')
