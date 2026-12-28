#!/usr/bin/env python3
"""Last check of a finished film: size, length, sound, black, frozen, flicker and jumps.

    python check_film.py film.mp4 [--seconds 10] [--size 1080x1920] [--cuts 2.0,4.5] [--silent]

--cuts are the planned cuts in seconds. A jump anywhere else is reported. Needs opencv-python, numpy and FFmpeg."""
import argparse, json, re, subprocess, sys
import cv2
import numpy as np
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('film'); A.add_argument('--seconds', type=float); A.add_argument('--size'); A.add_argument('--cuts', default=''); A.add_argument('--silent', action='store_true'); A = A.parse_args(); bad, note = [], []
I = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', A.film], capture_output=True, text=True, check=True).stdout); v = next(s for s in I['streams'] if s['codec_type'] == 'video'); a = [s for s in I['streams'] if s['codec_type'] == 'audio']; sec = float(I['format']['duration']); fps = eval(v['avg_frame_rate'].replace('/', '/ ')) if re.fullmatch(r'\d+/\d+', v['avg_frame_rate']) else 24
if A.size and A.size != f"{v['width']}x{v['height']}": bad.append(f"size is {v['width']}x{v['height']}")
if A.seconds and abs(sec - A.seconds) > .1: bad.append(f'length is {sec:.2f} s')
if v.get('pix_fmt') != 'yuv420p': bad.append(f"pixel format {v.get('pix_fmt')}: many phones cannot play it")
if a:
    if abs(float(a[0].get('duration', sec)) - float(v.get('duration', sec))) > .15: bad.append('picture and sound differ in length')
    t = subprocess.run(['ffmpeg', '-hide_banner', '-i', A.film, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'], capture_output=True, text=True, errors='replace').stderr; lufs, peak = float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', t)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', t)[-1])
    if lufs < -40: bad.append('the sound is silent')
    elif not -18 <= lufs <= -12: note.append(f'loudness {lufs:.0f} LUFS, usual is about -14')
    if peak > -.3: note.append(f'loudest point {peak:.1f} dB, keep it under -1')
elif not A.silent: bad.append('no sound')
c = cv2.VideoCapture(A.film); g = []
while True:
    ok, f = c.read()
    if not ok: break
    g.append(cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (96, 96), interpolation=cv2.INTER_AREA).astype(np.float32))
g = np.array(g); m = g.mean((1, 2)); d = np.abs(np.diff(g, axis=0)).mean((1, 2)); cuts = [round(float(x) * fps) for x in A.cuts.split(',') if x]; at = lambda i: f'{i / fps:.2f} s'
if len(g) < 3: sys.exit('cannot read the pictures')
black = [i for i in range(len(g)) if m[i] < 2 and g[i].std() < 1.5]; inner = [i for i in black if .5 * fps < i < len(g) - fps]
if inner: bad.append(f'black at {at(inner[0])}, {len(inner)} pictures')
if m[0] < 2: note.append('the film starts black')
run = 0
for i, x in enumerate(d):
    run = run + 1 if x < .02 else 0
    if run == round(fps * 1.0) and i < len(d) - fps * 1.5: note.append(f'nothing moves around {at(i)}')
for i in range(1, len(d) - 1):
    near = np.median(np.r_[d[max(0, i - 6):i], d[i + 1:i + 7]])
    if d[i] > 12 and d[i] > near * 6 and not any(abs(i + 1 - q) <= 1 for q in cuts): note.append(f'jump or cut at {at(i + 1)}')
s = np.array([m[i] - (m[i - 1] + m[i + 1]) / 2 for i in range(1, len(m) - 1)]); fl = [i + 1 for i in range(1, len(s)) if abs(s[i]) > 1.5 and abs(s[i - 1]) > 1.5 and s[i] * s[i - 1] < 0]
if len(fl) > 2: bad.append(f'brightness flickers from {at(fl[0])}, {len(fl)} pictures')
print(f"{v['width']}x{v['height']}, {sec:.2f} s, {fps:.2f} frames a second, {len(g)} pictures, sound {'yes' if a else 'no'}")
for x in bad: print('REPAIR', x)
for x in note[:20]: print('NOTE  ', x)
print('FILM', 'must be repaired' if bad else 'ok. Now watch it once with sound and once without'); sys.exit(bool(bad))
