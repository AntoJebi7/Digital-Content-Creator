#!/usr/bin/env python3
"""Synthesised sound for a logo intro, timed from the same JSON config as logo_intro.py, with one
sound palette per intro style. No samples, no licensed music.

    python3 logo_audio.py CONFIG.json OUT.wav [--style draftline|neon-pulse|pop-burst|gold-reveal]

  draftline   : airy pen swipes, soft settle whoomp, sub thump + warm bell arpeggio, sparkle on the sheen, pad
  neon-pulse  : electric buzz-crackle as each tube flickers on, mains hum, synth bass drop + filtered saw arp
  pop-burst   : bubbly boops as shapes pop, letter ticks rising in pitch, clap + bright chord stab, confetti pings
  gold-reveal : low drone riser, deep boom with a long tail, metallic shimmer on the light sweep, warm choir pad
"""
import json
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

args = sys.argv[1:]
cfg = json.load(open(args[0], encoding="utf-8"))
out_path = args[1]
STYLE = args[args.index("--style") + 1] if "--style" in args else cfg.get("style", "draftline")
SR = 48000
DUR = cfg.get("canvas", {}).get("duration", 6.0)
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
snd = cfg.get("sound", {})
L = np.zeros(N)
R = np.zeros(N)


# ------------------------------------------------------------------ building blocks
def env(t0, attack, decay, shape=4.0):
    x = t - t0
    e = np.zeros(N)
    a = (x >= 0) & (x < attack)
    e[a] = np.sin(0.5 * np.pi * x[a] / attack) ** 2
    d = x >= attack
    e[d] = np.exp(-shape * (x[d] - attack) / decay)
    return e


def swell(t0, t1, peak_at=0.7):
    x = (t - t0) / max(t1 - t0, 1e-3)
    e = np.zeros(N)
    m = (x >= 0) & (x <= 1)
    xm = x[m]
    e[m] = np.where(xm < peak_at, np.sin(0.5 * np.pi * xm / peak_at) ** 2,
                    np.cos(0.5 * np.pi * (xm - peak_at) / (1 - peak_at)) ** 2)
    return e


def sweep_bp(noise, f0, f1, t0, t1, q=1.2):
    x = np.clip((t - t0) / max(t1 - t0, 1e-3), 0, 1)
    g = np.tan(np.pi * np.minimum(f0 * (f1 / f0) ** x, SR * 0.45) / SR)
    k = 1.0 / q
    out = np.zeros(N)
    ic1 = ic2 = 0.0
    for i in range(max(0, int(t0 * SR) - 1), min(N, int(t1 * SR) + 1)):
        gi = g[i]
        a1 = 1 / (1 + gi * (gi + k))
        v1 = a1 * ic1 + gi * a1 * (noise[i] - ic2)
        v2 = ic2 + gi * v1
        ic1, ic2 = 2 * v1 - ic1, 2 * v2 - ic2
        out[i] = v1
    return out


def add(sig, gain=1.0, pan=0.0):
    global L, R
    L += sig * gain * np.sqrt(0.5 * (1 - pan))
    R += sig * gain * np.sqrt(0.5 * (1 + pan))


def bell(t0, f, amp, pan, decay=2.4, partials=((1, 1.0, 1.0), (2.0, 0.35, 0.6), (3.01, 0.12, 0.35), (4.2, 0.05, 0.25))):
    sig = np.zeros(N)
    for ratio, a, dk in partials:
        sig += a * np.sin(2 * np.pi * f * ratio * (t - t0)) * env(t0, 0.006, decay * dk, 4.5)
    add(sig, amp, pan)


def sub_thump(t0, f_hi=62, f_lo=40, gain=0.9, decay=0.9):
    x = np.clip(t - t0, 0, None)
    add(np.sin(2 * np.pi * np.cumsum(f_hi * np.exp(-x * 3) + f_lo - f_hi * 0 ) / SR) * env(t0, 0.012, decay, 5), gain)


def saw(f, phase=0.0):
    return 2 * ((f * t + phase) % 1.0) - 1


def lowpass(x, fc, order=2):
    b, a = signal.butter(order, min(fc, SR * 0.45) / (SR / 2))
    return signal.lfilter(b, a, x)


def pad(freqs, t_in, gain, cutoff=1400, wave="sine"):
    p = np.zeros(N)
    for f in freqs:
        for det in (-0.6, 0.6):
            p += (np.sin(2 * np.pi * (f + det) * t + rng.uniform(0, 6.28)) if wave == "sine" else saw(f + det, rng.uniform()))
    p = lowpass(p, cutoff) * np.clip((t - t_in) / 1.2, 0, 1) ** 2 * np.clip((DUR - t) / 0.9, 0, 1) ** 1.5
    add(p, gain)


def noise_hit(t0, dur, fc_lo, fc_hi, gain, pan=0.0):
    n = rng.standard_normal(N) * env(t0, 0.002, dur, 6)
    b, a = signal.butter(2, [fc_lo / (SR / 2), min(fc_hi, SR * 0.45) / (SR / 2)], "band")
    add(signal.lfilter(b, a, n), gain, pan)


# ------------------------------------------------------------------ timing shared by every style
els = cfg.get("mark", {}).get("elements", [])
texts = cfg.get("text", [])
xs = [e["points"][0][0] if "points" in e else e.get("x", 0) for e in els]
cx = (min(xs) + max(xs)) / 2 if xs else 0
span = (max(xs) - min(xs)) / 2 if xs and max(xs) > min(xs) else 1
pan_of = lambda i: float(np.clip((xs[i] - cx) / span * 0.35, -0.5, 0.5)) if xs else 0.0
settle = cfg.get("mark", {}).get("settle")
land = texts[0].get("start", 2.1) if texts else max((e.get("start", 0) + e.get("dur", 1) for e in els), default=1.5)
sheen = cfg.get("sheen")
notes = snd.get("notes", [523.25, 659.25, 783.99, 1046.5])
pad_notes = snd.get("pad", [130.81, 196.0, 261.63, 293.66, 392.0])

if STYLE == "draftline":
    for i, e in enumerate(els[:4]):
        st, d = e.get("start", 0.3), e.get("dur", 1.0)
        s = sweep_bp(rng.standard_normal(N), 380 + 60 * i, 2600 + 300 * i, st, st + d * 1.05, q=1.6)
        add(s * swell(st, st + d * 1.1, 0.75), 0.55 if e["type"] == "stroke" else 0.4, pan_of(i))
    if settle and texts:
        s = sweep_bp(rng.standard_normal(N), 900, 220, settle["start"], settle["start"] + settle["dur"], q=0.9)
        add(s * swell(settle["start"], settle["start"] + settle["dur"], 0.55), 0.5)
    sub_thump(land)
    for i, f in enumerate(notes):
        bell(land + 0.02 + 0.10 * i + (0.04 if i == len(notes) - 1 else 0), f, 0.22 - 0.03 * i, [-0.25, 0.1, 0.3, -0.1][i % 4])
    pad(pad_notes, land, 0.045)
    if sheen:
        for k in range(14):
            t0 = sheen["start"] + 0.03 + sheen["dur"] * 0.9 * k / 14 + rng.uniform(-0.02, 0.02)
            add(np.sin(2 * np.pi * rng.uniform(2600, 5200) * (t - t0)) * env(t0, 0.003, 0.35, 6), 0.035 * (1 - abs(k - 7) / 9), -0.6 + 1.2 * k / 13)
        s = sweep_bp(rng.standard_normal(N), 3000, 9000, sheen["start"] - 0.05, sheen["start"] + sheen["dur"] + 0.1, q=1.4)
        add(s * swell(sheen["start"] - 0.05, sheen["start"] + sheen["dur"] + 0.1, 0.5), 0.18)

elif STYLE == "neon-pulse":
    first = min((e.get("start", 0.3) for e in els), default=0.3)
    hum = (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t) + 0.2 * saw(180)) * np.clip((t - first) / 0.3, 0, 1) * np.clip((DUR - t) / 0.6, 0, 1)
    add(lowpass(hum, 900), 0.05)
    starts = [(e.get("start", 0.3), pan_of(i)) for i, e in enumerate(els)] + [(tx.get("start", 2.0), 0.0) for tx in texts]
    for k, (st, pn) in enumerate(starts):
        for j in range(7):   # the stutter of a tube catching
            tj = st + 0.45 * (j / 7) ** 1.4 + rng.uniform(0, 0.02)
            z = saw(118) * env(tj, 0.002, 0.03 + 0.03 * rng.random(), 5)
            add(lowpass(z, 2400), 0.24, pn)
            noise_hit(tj, 0.012, 2500, 9000, 0.14, pn)
        add(lowpass(saw(236) * env(st + 0.45, 0.01, 0.6, 4), 1800), 0.09, pn)  # settles into a steady zing
    x = np.clip(t - land, 0, None)
    add(np.sin(2 * np.pi * np.cumsum(110 * np.exp(-x * 4) + 48) / SR) * env(land, 0.01, 1.2, 4), 0.85)  # bass drop
    arp = [220.0, 277.18, 329.63, 440.0, 554.37, 659.25]
    for i, f in enumerate(arp):
        ti = land + 0.08 + i * 0.09
        add(lowpass(saw(f) * env(ti, 0.004, 0.5, 5), 2600 - 200 * i), 0.09, [-0.3, 0.3][i % 2])
    pad([110.0, 164.81, 220.0, 277.18], land, 0.035, cutoff=900, wave="saw")

elif STYLE == "pop-burst":
    for i, e in enumerate(els):
        tl = e.get("start", 0.3) + e.get("dur", 1.0) * (0.55 if e["type"] != "stroke" else 0.15)
        f0 = 380 * (1.12 ** i)
        x = np.clip(t - tl, 0, None)
        add(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.6 * (1 - np.exp(-x * 25)))) / SR) * env(tl, 0.004, 0.18, 5), 0.32, pan_of(i))
        noise_hit(tl, 0.02, 2500, 8000, 0.10, pan_of(i))
    for li, tx in enumerate(texts):
        n_letters = len(tx["text"].replace(" ", ""))
        for j in range(n_letters):
            tj = tx.get("start", 2.0) + j * tx.get("stagger", 0.05) + 0.06
            f = 700 * 2 ** (j / 12) * (0.5 if li else 1)
            add(np.sin(2 * np.pi * f * (t - tj)) * env(tj, 0.002, 0.07, 6), 0.08 if li else 0.11, (j / max(1, n_letters - 1) - 0.5) * 0.6)
    noise_hit(land + 0.32, 0.09, 900, 6000, 0.55)          # clap
    noise_hit(land + 0.335, 0.06, 1200, 5000, 0.35)
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):  # bright stab
        add(lowpass(np.sign(np.sin(2 * np.pi * f * t)) * 0.4 + np.sin(2 * np.pi * f * t), 3500) * env(land + 0.32, 0.005, 0.7, 4), 0.06, [-0.3, -0.1, 0.1, 0.3][i])
    sub_thump(land + 0.32, gain=0.6, decay=0.5)
    for k in range(10):                                     # confetti pings
        tk = land + 0.36 + k * 0.035 + rng.uniform(0, 0.02)
        add(np.sin(2 * np.pi * rng.uniform(2000, 4200) * (t - tk)) * env(tk, 0.002, 0.25, 6), 0.04, rng.uniform(-0.7, 0.7))
    pad(pad_notes, land + 0.3, 0.03)

elif STYLE == "gold-reveal":
    end_rise = land
    drone = sum(saw(f, rng.uniform()) for f in (55.0, 55.3, 82.4, 110.2))
    rise = np.clip(t / max(end_rise, 0.1), 0, 1)
    b, a = signal.butter(2, 300 / (SR / 2))
    d = signal.lfilter(b, a, drone) * (0.2 + 0.8 * rise ** 2) * (t < end_rise + 0.05) * np.clip(t / 0.6, 0, 1)
    add(d, 0.18)
    s = sweep_bp(rng.standard_normal(N), 200, 3000, end_rise - 1.2, end_rise, q=0.8)
    add(s * swell(end_rise - 1.2, end_rise, 0.92), 0.35)
    x = np.clip(t - land, 0, None)
    add(np.sin(2 * np.pi * np.cumsum(70 * np.exp(-x * 2.5) + 38) / SR) * env(land, 0.01, 2.2, 3.5), 1.0)  # deep boom
    noise_hit(land, 0.5, 60, 600, 0.6)
    for i, f in enumerate([392.0, 587.33, 783.99, 1174.66]):
        bell(land + 0.05 + 0.12 * i, f, 0.12, [-0.3, 0.3, -0.15, 0.15][i], decay=3.2,
             partials=((1, 1.0, 1.0), (2.76, 0.4, 0.5), (5.4, 0.2, 0.3), (8.9, 0.08, 0.2)))
    if sheen:
        s = sweep_bp(rng.standard_normal(N), 800, 6000, sheen["start"], sheen["start"] + sheen["dur"], q=1.1)
        add(s * swell(sheen["start"], sheen["start"] + sheen["dur"], 0.5), 0.22)
        for k in range(9):
            tk = sheen["start"] + sheen["dur"] * (0.2 + 0.6 * k / 9)
            bell(tk, rng.uniform(2400, 4200), 0.025, rng.uniform(-0.6, 0.6), decay=1.5,
                 partials=((1, 1.0, 1.0), (2.76, 0.5, 0.5)))
    pad([98.0, 146.83, 196.0, 246.94, 293.66], land, 0.04, cutoff=1100, wave="saw")
else:
    sys.exit(f"unknown style {STYLE!r}")

# ------------------------------------------------------------------ reverb, clean-up, -3 dBFS
ti = np.arange(int((3.2 if STYLE == "gold-reveal" else 2.4) * SR)) / SR
bl, al = signal.butter(1, 5000 / (SR / 2))
irs = []
for _ in range(2):
    ir = signal.lfilter(bl, al, rng.standard_normal(ti.size) * np.exp(-ti * (2.4 if STYLE == "gold-reveal" else 3.2)))
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
wet = {"draftline": 0.32, "neon-pulse": 0.22, "pop-burst": 0.18, "gold-reveal": 0.42}[STYLE]
mixL = L + wet * signal.fftconvolve(L, irs[0])[:N]
mixR = R + wet * signal.fftconvolve(R, irs[1])[:N]
bh, ah = signal.butter(2, 28 / (SR / 2), "high")
fade = np.clip((DUR - t) / 0.35, 0, 1)
mixL, mixR = signal.lfilter(bh, ah, mixL) * fade, signal.lfilter(bh, ah, mixR) * fade
gain = 10 ** (-3 / 20) / max(np.abs(mixL).max(), np.abs(mixR).max(), 1e-9)
wavfile.write(out_path, SR, (np.stack([mixL, mixR], axis=1) * gain * 32767).astype(np.int16))
print("wrote", out_path, "style", STYLE)
