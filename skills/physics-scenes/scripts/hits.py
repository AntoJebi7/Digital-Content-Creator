#!/usr/bin/env python3
"""Give every hit of a physics scene its sound, on the exact frame.

    python hits.py scene.hits.json scene.wav                     # from check.mjs
    python hits.py scene.hits.json scene.wav --video film.mp4 --out film-sound.mp4
    python hits.py scene.hits.json scene.wav --sample tap.wav    # your own recorded tap for every hit

Faster hits are louder, heavy things sound lower and the place in the picture sets left and right.
Hits closer than --gap ms become one, because hundreds at once are only noise. Needs numpy, scipy and FFmpeg."""
import argparse, json, pathlib, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('hits'); A.add_argument('wav'); A.add_argument('--video'); A.add_argument('--out'); A.add_argument('--sample'); A.add_argument('--gap', type=float, default=28); A.add_argument('--peak', type=float, default=-6); A = A.parse_args()
SR = 48000; D = json.load(open(A.hits, encoding='utf8')); rng = np.random.default_rng(1)
# tones as multiples of the lowest one, how long they ring in seconds, how much rustle and where it lies in Hz
KIND = {'card': ([1, 1.6], .03, .9, (150, 1800)), 'wood': ([1, 2.7, 5.2], .045, .35, (500, 5000)), 'plastic': ([1, 2.3, 3.9], .035, .5, (700, 6000)),
        'stone': ([1, 1.9], .03, .8, (300, 4000)), 'metal': ([1, 2.76, 5.4, 8.9], .35, .15, (2000, 9000)), 'rubber': ([1, 1.5], .06, .2, (80, 700))}
BASE = {'card': 150, 'wood': 420, 'plastic': 520, 'stone': 260, 'metal': 900, 'rubber': 120}
if A.sample: tap = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A.sample, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, dtype=np.float32)


def sound(kind, mass):
    if A.sample: return tap.copy()
    tones, ring, noise, band = KIND[kind]; low = BASE[kind] * np.clip((.1 / max(mass, 1e-4)) ** .22, .45, 2.2) * rng.uniform(.94, 1.06); t = np.arange(int(SR * ring * 7)) / SR
    y = sum(np.sin(2 * np.pi * low * k * t + rng.uniform(0, 6)) * np.exp(-t / ring * (1 + i * .8)) / (1 + i) for i, k in enumerate(tones))
    return (y + noise * 2.2 * sosfilt(butter(2, band, 'bandpass', fs=SR, output='sos'), rng.standard_normal(len(t))) * np.exp(-t / .012)) * np.minimum(1, t / .0008)


groups = []
for h in D['hits']:
    h['power'] = h['speed'] * max(h['mass'], 1e-4) ** .35
    if groups and h['t'] - groups[-1]['t'] < A.gap / 1000:
        if h['power'] > groups[-1]['power']: groups[-1] = {**h, 't': groups[-1]['t']}
    else: groups.append(dict(h))
if not groups: sys.exit('no hits in this scene')
out = np.zeros((int(SR * (D['seconds'] + 1)), 2)); top = max(h['power'] for h in groups); wide = max(1, max(abs(h['x']) for h in groups)); used = 0
for h in groups:
    g = (h['power'] / top) ** .7
    if g < .04: continue
    y = sound(h['stuff'], h['mass']) * g; i = int(h['t'] * SR); y = y[:len(out) - i]; p = (h['x'] / wide * .5 + 1) * np.pi / 4; out[i:i + len(y), 0] += y * np.cos(p); out[i:i + len(y), 1] += y * np.sin(p); used += 1
out = out[:int(SR * D['seconds'])]; out[-480:] *= np.linspace(1, 0, 480)[:, None]; out = np.tanh(out / np.percentile(np.abs(out[np.abs(out).max(1) > 0]), 99.7) * .8); out *= 10 ** (A.peak / 20) / np.abs(out).max()
wavfile.write(A.wav, SR, (out * 32767).astype(np.int16)); print(f'{A.wav}: {used} sounds from {len(D["hits"])} hits')
if A.video:
    o = A.out or str(pathlib.Path(A.video).with_suffix('')) + '-sound.mp4'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A.video, '-i', A.wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', o], check=True); print(o)
