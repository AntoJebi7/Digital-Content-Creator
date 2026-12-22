#!/usr/bin/env python3
"""Find the tempo, beats, bars, drums and drops of a song, so a film can be cut on them.
Usage: find_beats.py song.mp3 beats.json [--snap 0,2.1,4.8] [--bpm 120]. Needs librosa (pip install librosa) and FFmpeg for mp3 or m4a."""
import argparse, json, subprocess, sys
import numpy as np
import librosa
SR, HOP = 22050, 128
LATE = .026  # the detector answers this much after the real hit, measured on tracks with known beats


def load(path):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True)
    if r.returncode or not r.stdout: sys.exit('This file has no sound that can be read: ' + r.stderr.decode(errors='ignore')[-200:])
    return np.frombuffer(r.stdout, '<f4').copy()


def line(found, period):
    """The straight line through the found beats: exact seconds per beat and the first beat. Stray beats are left out."""
    n = np.round((found - found[0]) / period); keep = np.ones(len(found), bool)
    for _ in range(4):
        step, first = np.polyfit(n[keep], found[keep], 1); off = found - (first + step * n)
        keep = abs(off - np.median(off[keep])) < max(.02, 2.5 * np.std(off[keep]))
        if keep.sum() < 8: break
    return step, first, float(np.sqrt(np.mean(off[keep] ** 2)) * 1000) if keep.any() else 99.0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('song'); p.add_argument('out'); p.add_argument('--bpm', type=float, help='tempo if you know it'); p.add_argument('--snap', help='scene times to move onto the nearest beat')
    a = p.parse_args(); y = load(a.song); length = len(y) / SR
    if length < 6: sys.exit('The song is shorter than 6 seconds. That is too short to find a tempo.')
    onset = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, aggregate=np.median)
    guess = a.bpm or float(np.atleast_1d(librosa.feature.tempo(onset_envelope=onset, sr=SR, hop_length=HOP))[0])
    _, found = librosa.beat.beat_track(onset_envelope=onset, sr=SR, hop_length=HOP, start_bpm=guess, tightness=400, units='time', **({'bpm': a.bpm} if a.bpm else {}))
    if len(found) < 8: sys.exit('No steady beat found. Choose the cuts by hand for this one.')
    found = found - LATE
    step, first, error = line(found, float(np.median(np.diff(found))))
    first %= step; beats = np.arange(first, length, step)
    # Energy of the drums around every beat, in three bands.
    spec = np.abs(librosa.stft(y, n_fft=1024, hop_length=HOP)); hz = librosa.fft_frequencies(sr=SR, n_fft=1024)
    rise = lambda lo, hi: np.maximum(0, np.diff(np.log1p(spec[(hz >= lo) & (hz <= hi)].sum(0)), prepend=0))
    near = lambda env, t: float(env[max(0, int((t - .03) * SR / HOP)):int((t + .06) * SR / HOP) + 1].max(initial=0))
    kick, snare, hat = rise(35, 160), rise(1000, 3500), rise(6000, 10500)
    level = lambda env: np.array([near(env, t) for t in beats]); K, N, H = level(kick), level(snare), level(hat)
    # Beat one of the bar: where new chords and heavy kicks begin most often.
    chroma = librosa.feature.chroma_stft(S=spec ** 2, sr=SR, hop_length=HOP); at = librosa.util.fix_frames(librosa.time_to_frames(beats, sr=SR, hop_length=HOP), x_max=chroma.shape[1])
    sync = librosa.util.sync(chroma, at)[:, -len(beats):]; new = np.r_[0, np.linalg.norm(np.diff(sync, axis=1), axis=0)][:len(beats)]; new = np.pad(new, (0, len(beats) - len(new)))
    scale = lambda x: x / (x.max() + 1e-9); score = scale(new) * 1.5 + scale(K); one = int(np.argmax([score[i::4].mean() for i in range(4)]))
    # Drops: a bar that is clearly louder in the bass than the two before it.
    bass = spec[(hz >= 35) & (hz <= 200)].sum(0); bars = beats[one::4]
    power = np.array([bass[int(b * SR / HOP):max(int(b * SR / HOP) + 1, int((b + 4 * step) * SR / HOP))].mean() for b in bars]); drops = []
    for i in range(1, len(power)):
        before = power[max(0, i - 2):i].min()
        if power[i] > 1.8 * before and power[i] > .7 * np.percentile(power, 80) and (not drops or bars[i] - drops[-1] > 4 * step * 2.5): drops.append(float(bars[i]))
    r = lambda x: [round(float(v), 3) for v in x]
    out = {'song': a.song.replace('\\', '/').split('/')[-1], 'seconds': round(length, 2), 'bpm': round(60 / step, 2), 'beat': round(step, 5), 'error_ms': round(error, 1), 'beats': r(beats), 'bars': r(bars), 'drops': r(drops),
           'kicks': r(beats[K > .5 * np.percentile(K, 90)]), 'snares': r(beats[N > .6 * np.percentile(N, 90)]), 'hats': r(beats[H > .6 * np.percentile(H, 90)])}
    if a.snap: out['scenes'] = [{'wanted': t, 'beat': round(float(beats[np.argmin(abs(beats - t))]), 3), 'bar': round(float(bars[np.argmin(abs(bars - t))]), 3)} for t in map(float, a.snap.split(','))]
    json.dump(out, open(a.out, 'w', encoding='utf8'), indent=1)
    print(f"{out['bpm']} beats a minute, first beat {beats[0]:.3f} s, {len(bars)} bars, drops at {out['drops']}, beats lie within {error:.1f} ms")
    if error > 15: print('Warning: the tempo is not steady. A live recording or a wrong tempo. Check with --bpm, or cut by ear.')
    half = out['bpm']
    if half < 75 or half > 165: print(f'Check: the real tempo may be {half * 2 if half < 75 else half / 2:.1f}. If so, run again with --bpm.')


main()
