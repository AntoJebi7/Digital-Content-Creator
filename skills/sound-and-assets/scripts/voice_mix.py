#!/usr/bin/env python3
"""Place voice phrases on a film's timeline, lower the music under them and set the loudness.
phrases.json: {"length": 30, "phrases": [[start, end, at], ...]} in seconds. Needs FFmpeg and numpy."""
import argparse, json, re, subprocess, sys
import numpy as np
SR = 48000


def read(path, ch=2, af=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-i', path] + (['-af', af] if af else [])
    out = subprocess.run(cmd + ['-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(out, '<f4').reshape(-1, ch).copy()


def pipe(x, args):
    return subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-'] + args,
                          input=x.astype('<f4').tobytes(), capture_output=True)


def lufs(x):
    found = re.findall(r'I:\s+(-?[\d.]+) LUFS', pipe(x, ['-af', 'ebur128', '-f', 'null', '-']).stderr.decode(errors='ignore'))
    return float(found[-1]) if found else -70.0


def fit(x, n):
    out = np.zeros((n, 2), 'f4'); out[:min(n, len(x))] = x[:n]; return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('voice'); p.add_argument('phrases'); p.add_argument('music'); p.add_argument('out')
    p.add_argument('--effects'); p.add_argument('--above', type=float, default=13, help='voice above music in dB, measured while someone speaks')
    p.add_argument('--even', action='store_true', help='lower a loud part of the song further under each phrase that needs it. For songs that rise and fall')
    p.add_argument('--loudness', type=float, default=-14)
    a = p.parse_args()
    plan = json.load(open(a.phrases, encoding='utf8')); n = round(plan['length'] * SR)
    src = read(a.voice, 1, 'highpass=f=70,acompressor=threshold=-24dB:ratio=2.2:attack=8:release=120:makeup=1.3')
    voice = np.zeros((n, 2), 'f4'); last = -1
    for start, end, at in plan['phrases']:
        if end <= start or at < 0: sys.exit(f'Wrong times in phrase {start} to {end}')
        if at < last - .02: print(f'Warning: the phrase at {at} s starts before the one before it ends')
        if at + end - start > plan['length'] + .01: sys.exit(f'The phrase at {at} s runs past the end of the film')
        c = src[round(max(0, start) * SR):round(end * SR)].copy(); k = min(960, len(c) // 2)
        c[:k] *= np.linspace(0, 1, k)[:, None]; c[len(c) - k:] *= np.linspace(1, 0, k)[:, None]
        i = round(at * SR); c = c[:n - i]; voice[i:i + len(c)] += c; last = at + end - start
    music = fit(read(a.music), n); k = min(n, int(.6 * SR)); music[n - k:] *= np.linspace(1, 0, k)[:, None]
    # Lower the music by 4 dB while someone speaks, quickly down and slowly back.
    hop = SR // 100; talk = np.array([np.sqrt((voice[i:i + hop] ** 2).mean()) for i in range(0, n, hop)]) > .008
    g, line = 1.0, np.zeros(len(talk))
    for i, on in enumerate(talk): goal = .63 if on else 1.0; g += (goal - g) * (.45 if goal < g else .05); line[i] = g
    music *= np.interp(np.arange(n), np.arange(len(line)) * hop, line)[:, None].astype('f4')
    # Compare the two only where someone speaks. Pauses would make the music look louder than it is under the voice.
    said = np.repeat(talk, hop)[:n]; under = (lambda x: lufs(x[said])) if said.sum() > SR else lufs
    v = lufs(voice); music *= 10 ** ((under(voice) - a.above - under(music)) / 20); 
    # The average hides a loud chorus under one phrase, so measure every phrase by itself.
    rms = lambda x: 20 * np.log10(np.sqrt((x.astype(float) ** 2).mean()) + 1e-9); spans = [(round(at * SR), round((at + e - s) * SR)) for s, e, at in plan['phrases']]
    if a.even:
        cut = np.zeros(n)
        for i, j in spans:
            need = a.above - (rms(voice[i:j]) - rms(music[i:j]))
            if need > 0: lo, hi = max(0, i - int(.4 * SR)), min(n, j + int(.6 * SR)); cut[lo:hi] = np.maximum(cut[lo:hi], need)
        w = int(.3 * SR); c = np.cumsum(np.pad(cut, (w // 2 + 1, w - w // 2 - 1), mode='edge')); smooth = np.append(c[w:] - c[:-w], 0)[:n] / w
        music *= 10 ** (-np.pad(smooth, (0, n - len(smooth))) / 20)[:, None].astype('f4')
    gaps = [rms(voice[i:j]) - rms(music[i:j]) for i, j in spans]; low = int(np.argmin(gaps)); mix = voice + music
    print(f'weakest phrase: number {low + 1} at {spans[low][0] / SR:.1f} s, {gaps[low]:.1f} dB above the music' + ('' if gaps[low] > a.above - 4 or a.even else '. Try --even'))
    print(f'voice {under(voice) - under(music):.1f} dB above the music while someone speaks')
    if a.effects:
        fx = fit(read(a.effects), n); mix += fx; print(f'effects {lufs(fx):.1f} LUFS')
    gain = a.loudness - lufs(mix)
    for _ in range(3):
        r = pipe(mix, ['-af', f'volume={gain}dB,aresample=192000,alimiter=limit=0.8:attack=3:release=80:level=false,aresample={SR}', '-ar', str(SR), a.out])
        if r.returncode: sys.exit(r.stderr.decode(errors='ignore')[-500:])
        done = read(a.out); now = lufs(done); gain += a.loudness - now
    print(f'voice {v:.1f} LUFS, music {lufs(music):.1f} LUFS, finished {now:.1f} LUFS, peak {20 * np.log10(abs(done).max()):.1f} dB, {len(done) / SR:.2f} s')
    if abs(len(done) - n) > SR * .05: sys.exit('The sound is not as long as the film')


main()
