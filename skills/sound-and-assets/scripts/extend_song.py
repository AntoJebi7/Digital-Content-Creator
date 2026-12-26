#!/usr/bin/env python3
"""Make a song longer by repeating whole bars, so a new scene fits and the real ending stays.
It compares every bar line with the bar line N bars earlier and joins where the two sound most alike.
Tempo and first beat come from find_beats.py. Needs FFmpeg and numpy."""
import argparse, subprocess, sys
import numpy as np
SR = 44100


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('song'); p.add_argument('out'); p.add_argument('--bpm', type=float, required=True); p.add_argument('--first', type=float, default=0, help='second of the first beat')
    p.add_argument('--bars', type=int, required=True, help='how many bars to repeat, best 4, 8 or 16'); p.add_argument('--beats', type=int, default=4, help='beats in a bar')
    p.add_argument('--between', help='look for the join only here, in seconds: 180,250'); p.add_argument('--at', type=float, help='use this join instead of the best one')
    a = p.parse_args()
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', a.song, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, '<f4').reshape(-1, 2).astype(float); bar = 60 / a.bpm * a.beats; add = a.bars * bar; total = len(x) / SR
    # Sound of every eighth of a bar: loudness in 24 bands
    n = int(bar / 8 * SR); edges = np.geomspace(50, 14000, 25); f = np.fft.rfftfreq(n, 1 / SR); band = [(f >= lo) & (f < hi) for lo, hi in zip(edges, edges[1:])]
    def look(t):
        i = round(t * SR); s = np.abs(np.fft.rfft(x[i:i + n].mean(1) * np.hanning(n))) ** 2
        return np.array([10 * np.log10(s[b].mean() + 1e-6) if b.any() else 0 for b in band])
    count = int((total - a.first) / bar) - 1; grid = np.array([look(a.first + k * bar / 8) for k in range(count * 8)])
    lo, hi = map(float, a.between.split(',')) if a.between else (add + bar, total - 2 * bar); found = []
    for k in range(a.bars + 1, count - 1):
        t = a.first + k * bar
        if lo <= t <= hi: u, v = grid[(k - 1) * 8:(k + 1) * 8], grid[(k - 1 - a.bars) * 8:(k + 1 - a.bars) * 8]; found.append((float(np.abs(u - v).mean()), t))
    if not found and a.at is None: sys.exit('No bar line in that range')
    for d, t in sorted(found)[:5]: print(f'join at {t:7.2f} s back to {t - add:7.2f} s, difference {d:4.1f} dB')
    t = a.at if a.at is not None else min(found)[1]
    if not add <= t < total: sys.exit('The join must lie after the repeated bars and before the end')
    i, j, k = round(t * SR), round((t - add) * SR), int(.09 * SR); h = k // 2; j = max(j, h); w = np.linspace(0, np.pi / 2, k)[:, None]
    y = np.concatenate([x[:i - h], x[i - h:i - h + k] * np.cos(w) + x[j - h:j - h + k] * np.sin(w), x[j - h + k:]])
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', a.out], input=y.astype('<f4').tobytes(), capture_output=True)
    if r.returncode: sys.exit(r.stderr.decode(errors='ignore')[-400:])
    print(f'{total:.2f} s became {len(y) / SR:.2f} s, joined at {t:.2f} s. Everything after it moves {add:.2f} s later. Under 4 dB is close. Sung words may still repeat: ask the user to listen')


if __name__ == '__main__': main()
