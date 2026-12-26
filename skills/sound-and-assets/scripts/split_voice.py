#!/usr/bin/env python3
"""Cut one long voice recording into the lines of the script, ready for voice_mix.py.
lines.json: {"length": 30, "lines": [["The words of line one", 1.2], ["Line two", 6.4]]}. The number is the second in the film.
Record the whole script in one take, with a clear pause after every line. Needs FFmpeg and numpy."""
import argparse, json, subprocess, sys
import numpy as np
SR, HOP = 16000, 160


def parts(loud, gap):
    """Stretches of speech, joined when the pause between them is shorter than gap seconds."""
    out = []
    for i in np.flatnonzero(loud):
        if out and (i - out[-1][1]) * HOP / SR < gap: out[-1][1] = i + 1
        else: out.append([i, i + 1])
    return [(a * HOP / SR, b * HOP / SR) for a, b in out if (b - a) * HOP / SR > .12]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('voice'); p.add_argument('lines'); p.add_argument('out')
    p.add_argument('--floor', type=float, default=-32, help='dB below the loud parts that still counts as speech')
    a = p.parse_args(); plan = json.load(open(a.lines, encoding='utf8')); lines = plan['lines']
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', a.voice, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, '<f4'); x = x[:len(x) // HOP * HOP].reshape(-1, HOP)
    db = 10 * np.log10((x.astype(float) ** 2).mean(1) + 1e-12); loud = db > np.percentile(db, 95) + a.floor
    tried = {round(g, 2): parts(loud, g) for g in np.arange(.1, 2.5, .05)}
    good = [g for g, s in tried.items() if len(s) == len(lines)]
    if not good:
        near = min(tried, key=lambda g: abs(len(tried[g]) - len(lines)))
        sys.exit(f'The script has {len(lines)} lines and the closest cut gives {len(tried[near])} parts. A line is missing, said twice or runs into the next one. '
                 'Listen to it, or change --floor. Never guess which part is which line.')
    gap = good[len(good) // 2]; seg = tried[gap]; end = x.shape[0] * HOP / SR; phrases = []; odd = 0
    rate = np.median([len(t.replace(' ', '')) / (b - s) for (t, _), (s, b) in zip(lines, seg)])
    for i, ((text, at), (s, b)) in enumerate(zip(lines, seg)):
        s0 = max(0, s - .06); b0 = min(end, b + .16, seg[i + 1][0] - .02 if i + 1 < len(seg) else end); r = len(text.replace(' ', '')) / (b - s) / rate
        note = '' if .6 < r < 1.6 else '   LISTEN: its length does not suit its words'; odd += bool(note)
        if i + 1 < len(lines) and at + b0 - s0 > lines[i + 1][1]: note += '   TOO LONG: runs into the next line'; odd += 1
        phrases.append([round(s0, 3), round(b0, 3), at]); print(f'{i + 1:3} {s:7.2f} to {b:7.2f}  at {at:7.2f}{note}')
    json.dump({'length': plan['length'], 'phrases': phrases}, open(a.out, 'w'), indent=1)
    print(f'{len(seg)} parts for {len(lines)} lines, cut at pauses over {gap:.2f} s, {odd} to check. A match of length is no proof: ask the user to listen')
    if odd: sys.exit('Do not mix yet. When a line is missing or extra, every line after it can sit on the wrong scene')


if __name__ == '__main__': main()
