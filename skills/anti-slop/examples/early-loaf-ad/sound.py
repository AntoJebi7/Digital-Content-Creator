"""Make the sound for after.html: a clock tick that speeds up with the hand, an oven bell at seven and a soft low note.

    python sound.py sound.wav
"""
import sys, wave
import numpy as np

SR, LENGTH, START, SEVEN = 48000, 8.5, 0.7, 3.6
mix, rng = np.zeros(int(SR * LENGTH)), np.random.default_rng(7)


def add(at, wave_, gain):
    i = int(at * SR); wave_ = wave_[: len(mix) - i]; mix[i:i + len(wave_)] += wave_ * gain


def bell(freq, seconds):
    t = np.arange(int(SR * seconds)) / SR
    parts = [(1, 1, 1), (2.0, .55, 1.7), (3.01, .3, 2.6), (4.2, .16, 4)]
    return sum(a * np.sin(2 * np.pi * freq * k * t) * np.exp(-t * 2.1 * d) for k, a, d in parts) * np.minimum(1, t / .002)


def tick(freq):
    t = np.arange(int(SR * .05)) / SR
    soft = np.convolve(rng.standard_normal(len(t)), np.ones(12) / 12, 'same')          # a dull wooden tick, no hiss
    return (np.sin(2 * np.pi * freq * t) + soft) * np.exp(-t * 110) * np.minimum(1, t / .0015)


def low(freqs, seconds, rise):
    t = np.arange(int(SR * seconds)) / SR
    env = np.minimum(1, t / rise) * np.minimum(1, (seconds - t) / 1.2)
    return sum(np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t) for f in freqs) * env


ease = lambda x: 4 * x ** 3 if x < .5 else 1 - (2 - 2 * x) ** 3 / 2
steps = [START + (SEVEN - START) * x for x in np.linspace(0, 1, 4000)]
hour, last = [2 * ease((s - START) / (SEVEN - START)) for s in steps], -1
for s, h in zip(steps, hour):                      # one tick for every ten minutes on the clock
    if int(h * 6) != last: last = int(h * 6); add(s, tick(1900 if last % 2 else 1500), .16)
add(0, low([98, 147], 3.8, 1.5), .085)
add(SEVEN, bell(1318.5, 3.2), .30); add(SEVEN + .26, bell(1318.5, 3.0), .22)
add(SEVEN, low([130.8, 196, 329.6], LENGTH - SEVEN, .5), .07)
add(6.0, tick(420), .3)
mix = np.tanh(mix * 2.6); mix *= 10 ** (-4.6 / 20) / np.abs(mix).max()        # even and loud enough for phones
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.repeat(mix[:, None], 2, 1) * 32767).astype('<i2').tobytes())
