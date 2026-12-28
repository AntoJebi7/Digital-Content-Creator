#!/usr/bin/env python3
"""Speech jobs measured instead of guessed. Free, local, needs numpy, scipy and FFmpeg.

    python speech.py tighten talk.mp4 out.mp4 --pause 0.32       # shorten long pauses, picture and voice stay together. Also for .wav
    python speech.py margin voice.wav rest.wav words.json        # is every word louder than music and effects together?
    python speech.py peak mix.wav out.m4a                        # encode, measure the encoded file, turn down until the peak is safe
    python speech.py rate clip.mp4                               # true frame rate of footage with repeated pictures
    python speech.py --test

tighten: a pause is found in the sound, not in a transcript. 0.12 s before the next word always stays, so a soft s or f is not cut. Speech is never
         sped up. Cuts fall on whole pictures. In a film where the speaker is on screen each cut is a small jump: cover it or change the framing.
margin:  words.json is [{"word": "hello", "start": 0.2, "end": 0.5}]. rest.wav is everything except the voice, at the loudness of the mix.
"""
import argparse, json, os, re, subprocess, sys, tempfile
import numpy as np
from scipy.signal import butter, sosfiltfilt
SR = 48000


def run(*a, raw=False):
    r = subprocess.run([str(x) for x in a], capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode(errors='replace')[-500:])
    return r.stdout if raw else r.stderr.decode(errors='replace')


def load(f, ch=1): return np.frombuffer(run('ffmpeg', '-v', 'error', '-i', f, '-vn', '-ac', ch, '-ar', SR, '-f', 'f32le', '-', raw=True), np.float32).reshape(-1, ch)
def save(f, x): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-c:a', 'pcm_f32le', f], input=x.astype(np.float32).tobytes(), check=True)
def db(x): return 20 * np.log10(max(float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) if len(x) else 0, 1e-7))


def video(f):
    j = json.loads(run('ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'json', f, raw=True))['streams']
    if not j: return None
    a, b = map(int, j[0]['r_frame_rate'].split('/')); return a / b


# ---------- pauses ----------
def pauses(x, under=24, least=.18):
    """Quiet runs in seconds: (start, end). Quiet means `under` dB below the loud parts of the speech."""
    n = SR // 100; m = x.mean(1); e = np.array([db(m[i:i + n]) for i in range(0, len(m) - n + 1, n)])
    if not len(e) or e.max() < -60: raise SystemExit('no speech found: the file is silent')
    q = e < np.percentile(e[e > e.max() - 30], 75) - under; out = []; i = 0
    while i < len(q):
        k = i
        while k < len(q) and q[k] == q[i]: k += 1
        if q[i] and (k - i) / 100 >= least: out.append((i / 100, k / 100))
        i = k
    return out, e


def plan(x, pause, fps, before=.12, under=24):
    """Pieces to keep, in pictures: (first, last + 1). What is removed lies in the quietest part of each long pause."""
    P, e = pauses(x, under); total = int(len(x) / SR * fps + .5); keep, at, note = [], 0, []
    for a, b in P:
        extra = (b - a) - pause
        if extra * fps < 1 or a == 0 or b > len(x) / SR - .02: continue
        n = int(extra * fps + 1e-6); lo, hi = a + .04, b - before - n / fps                                          # where the removed part may start
        if hi < lo: continue
        S = np.arange(int(np.ceil(lo * fps)), int(hi * fps) + 1)
        if not len(S): continue
        loud = lambda t: e[int(min(max(t * 100, 0), len(e) - 1))]; s = min(S, key=lambda k: max(loud(k / fps), loud((k + n) / fps)))
        keep.append((at, int(s))); at = int(s) + n; note.append((a, b, n / fps))
    return keep + [(at, total)], note


def tighten(src, out, pause=.32, under=24):
    fps = video(src); x = load(src, 2); f = fps or 100; keep, note = plan(x, pause, f, under=under); fade = int(.006 * SR); parts = []
    for i, (a, b) in enumerate(keep):
        p = x[int(round(a / f * SR)):int(round(b / f * SR))].copy(); r = np.linspace(0, 1, min(fade, len(p)))[:, None]
        if i and len(r): p[:len(r)] *= r
        if i < len(keep) - 1 and len(r): p[-len(r):] *= r[::-1]
        parts.append(p)
    y = np.concatenate(parts)
    if not fps: save(out, y); return keep, note
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, 'a.wav'); save(w, y); sel = '+'.join(f'between(n,{a},{b - 1})' for a, b in keep); g = os.path.join(d, 'f.txt'); open(g, 'w').write(f"[0:v]fps={fps},select='{sel}',setpts=N/({fps})/TB[v]")
        run('ffmpeg', '-y', '-v', 'error', '-i', src, '-i', w, '-filter_complex_script' if old_ffmpeg() else '-/filter_complex', g, '-map', '[v]', '-map', '1:a', '-r', fps, '-c:v', 'libx264', '-crf', 16, '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', out)
    return keep, note


def old_ffmpeg(): m = re.search(rb'version n?(\d+)', run('ffmpeg', '-version', raw=True)); return bool(m) and int(m[1]) < 7


# ---------- every word against the rest ----------
def margin(voice, rest, words, least=8):
    B = butter(4, [300, 4000], 'bandpass', fs=SR, output='sos'); v, r = (sosfiltfilt(B, load(f)[:, 0]) for f in (voice, rest)); out = []
    for w in words: a, b = int(w['start'] * SR), int(w['end'] * SR); out.append((w['word'], w['start'], db(v[a:b]) - db(r[a:b])))
    return out, [q for q in out if q[2] < least]


# ---------- peak of the encoded file ----------
def peak(f): return float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', run('ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'))[-1])
def safe(src, out, top=-1.0):
    x = load(src, 2).copy(); n = int(.006 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; gain = 0.0; first = None
    with tempfile.TemporaryDirectory() as d:
        for _ in range(8):
            w = os.path.join(d, 'm.wav'); save(w, x * 10 ** (gain / 20)); run('ffmpeg', '-y', '-v', 'error', '-i', w, '-c:a', 'aac', '-b:a', '192k', out); p = peak(out); first = p if first is None else first
            if p <= top: return first, p, gain
            gain -= p - top + .1
    raise SystemExit('the peak could not be made safe')


# ---------- true frame rate ----------
def rate(f):
    fps = video(f); W, H = 160, 90; x = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', f, '-an', '-vf', f'scale={W}:{H}:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-', raw=True), np.uint8).reshape(-1, H, W).astype(np.int16)
    d = np.abs(np.diff(x, axis=0)).mean((1, 2)); near = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); move = near > .25
    if move.sum() < 2 * fps / 3: return fps, None, 'too little movement to tell'
    same = move & (d < .12 * near); share = same.sum() / move.sum(); gaps = np.diff(np.flatnonzero(same))
    if share < .03 or len(gaps) < 3 or np.mean(np.abs(gaps - np.median(gaps)) <= 1) < .8: return fps, fps, 'no regular repeats'
    true = fps * (1 - share); near_ = min((12, 15, 24, 25, 30, 50) if abs(fps - round(fps)) < .001 else (23.976, 29.97, 25), key=lambda v: abs(v - true)); return fps, near_ if abs(near_ - true) < .8 else true, f'one picture in {1 / share:.1f} is a repeat'


# ---------- tests ----------
def test():
    bad = 0; d = tempfile.mkdtemp(); p = lambda n: os.path.join(d, n); rng = np.random.default_rng(2); fps = 30
    def say(n, ok, t):
        nonlocal bad; bad += not ok; print(('ok     ' if ok else 'FAILED ') + n + ': ' + t, flush=True)
    L = 9.0; t = np.arange(int(L * SR)) / SR; x = rng.normal(0, .0006, len(t)); beeps = [1.0, 3.0, 5.5, 7.8]                      # room noise, four words, a soft s before each
    for b in beeps: m = (t >= b) & (t < b + .7); x[m] += .3 * np.sin(2 * np.pi * 440 * t[m]); s = (t >= b - .09) & (t < b); x[s] += rng.normal(0, .009, s.sum())
    save(p('v.wav'), np.stack([x, x], 1)); cond = '+'.join(f'between(n,{round(b * fps)},{round(b * fps) + 3})' for b in beeps)
    run('ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'color=black:s=160x90:r={fps}:d={L}', '-i', p('v.wav'), '-vf', f"drawbox=c=white:t=fill:enable='{cond}'", '-c:v', 'libx264', '-crf', 12, '-c:a', 'aac', p('talk.mp4'))
    keep, note = tighten(p('talk.mp4'), p('t.mp4'), .32); g = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', p('t.mp4'), '-vf', 'scale=1:1,format=gray', '-f', 'rawvideo', '-', raw=True), np.uint8); y = load(p('t.mp4'))[:, 0]
    F = np.flatnonzero((g[1:] > 120) & (g[:-1] <= 120)) + 1; e = np.array([db(y[i:i + 240]) for i in range(0, len(y) - 240, 240)]); up = [i * 240 / SR for i in range(1, len(e)) if e[i] > -25 and e[i - 1] <= -25]; off = max(abs(a / fps - b) for a, b in zip(F, up)) if len(F) == len(up) == 4 else 9
    P, _ = pauses(load(p('t.mp4'), 2)); mid = [b - a for a, b in P if a > .01 and b < len(y) / SR - .05]; soft = min(db(y[int((u - .07) * SR):int((u - .02) * SR)]) for u in up) if up else -99
    say('pauses shortened', len(note) == 3 and off < 1.5 / fps and max(mid) <= .36 and soft > -48 and abs(len(g) / fps - len(y) / SR) < .06, f'{L:.1f} s to {len(g) / fps:.1f} s, longest pause {max(mid):.2f} s, picture and voice at most {off * 1000:.0f} ms apart, soft first sounds kept')
    keep, note = tighten(p('t.mp4'), p('t2.mp4'), .32); say('second run changes almost nothing', sum(n[2] for n in note) < .15, f'{sum(n[2] for n in note):.2f} s more removed')
    save(p('zero.wav'), np.zeros((SR, 2)))
    try: tighten(p('zero.wav'), p('z.wav')); say('silent file', False, 'accepted')
    except SystemExit: say('silent file', True, 'refused')
    v = .2 * np.sin(2 * np.pi * 900 * t); r = .02 * np.sin(2 * np.pi * 1500 * t) + .5 * np.sin(2 * np.pi * 50 * t); m = (t > 3) & (t < 3.5); r[m] += .13 * np.sin(2 * np.pi * 1200 * t[m]); save(p('a.wav'), v[:, None]); save(p('b.wav'), r[:, None])
    al, weak = margin(p('a.wav'), p('b.wav'), [dict(word='clear', start=1, end=1.4), dict(word='buried', start=3.05, end=3.45)]); say('margin of every word', [w[0] for w in weak] == ['buried'] and abs(al[0][2] - 20) < .5 and abs(al[1][2] - 3.7) < .5, f'clear {al[0][2]:.1f} dB (true 20.0), buried {al[1][2]:.1f} dB (true 3.7), deep bass not counted')
    z = np.clip(rng.normal(0, .5, (SR * 2, 2)), -.97, .97); z[:600] = np.sign(z[:600]) * .97; save(p('hot.wav'), z); a, b, gain = safe(p('hot.wav'), p('hot.m4a')); say('peak of the encoded file', a > -1 >= b, f'{a:+.1f} dBTP after encoding, {b:+.1f} after turning down {-gain:.1f} dB')
    for n, src, conv, want in (('24', 24, 'fps=30', 24), ('30', 30, 'null', 30)):
        run('ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'testsrc2=s=320x180:r={src}:d=4', '-vf', f"crop=280:160:'20+18*sin(n/9)':'10+8*cos(n/7)',{conv}", '-r', 30, '-c:v', 'libx264', '-crf', 18, p(n + '.mp4')); f, tr, why = rate(p(n + '.mp4')); say(f'{n} pictures a second in a 30 file', tr == want, f'read as {tr}, {why}')
    run('ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=gray:s=320x180:r=30:d=3', p('s.mp4')); say('still shot', rate(p('s.mp4'))[1] is None, 'no guess made')
    import shutil; shutil.rmtree(d, ignore_errors=True); print(f'{bad} failed'); return bad


if __name__ == '__main__':
    if '--test' in sys.argv: sys.exit(1 if test() else 0)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest='do', required=True)
    q = sp.add_parser('tighten'); q.add_argument('src'); q.add_argument('out'); q.add_argument('--pause', type=float, default=.32); q.add_argument('--under', type=float, default=24)
    q = sp.add_parser('margin'); [q.add_argument(x) for x in ('voice', 'rest', 'words')]; q.add_argument('--least', type=float, default=8)
    q = sp.add_parser('peak'); q.add_argument('src'); q.add_argument('out'); q.add_argument('--top', type=float, default=-1)
    q = sp.add_parser('rate'); q.add_argument('src'); a = ap.parse_args()
    if a.do == 'tighten': k, n = tighten(a.src, a.out, a.pause, a.under); [print(f'  pause {x:.2f} to {y:.2f} s: {z:.2f} s removed') for x, y, z in n]; print(f'wrote {a.out}, {sum(z for *_, z in n):.2f} s shorter')
    elif a.do == 'margin':
        al, weak = margin(a.voice, a.rest, json.load(open(a.words, encoding='utf-8')), a.least); [print(f'  {s:.2f} s "{w}" only {m:.1f} dB above the rest') for w, s, m in weak]; print(f'{len(al) - len(weak)} of {len(al)} words are {a.least:g} dB or more above the rest'); sys.exit(bool(weak))
    elif a.do == 'peak': f, p, g = safe(a.src, a.out, a.top); print(f'wrote {a.out}: peak {p:+.1f} dBTP, turned down {-g:.1f} dB')
    else: f, tr, why = rate(a.src); print(f'file says {f:g}. ' + (why if tr is None else f'True rate {tr:g}: {why}'))
