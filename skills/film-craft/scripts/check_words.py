#!/usr/bin/env python3
"""Measure how clearly words stand out from the moving picture behind them.
Give two pictures of the same moment, one with the words and one without: check_words.py with.png without.png [more pairs]
It reads the weakest tenth of the letters. 4.5 is right for captions, 3 is the lowest for large titles. Needs numpy and pillow."""
import sys
import numpy as np
from PIL import Image


def light(path):
    c = np.asarray(Image.open(path).convert('RGB'), float) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722]


def main():
    files = sys.argv[1:]; weak = 0
    if not files or len(files) % 2: sys.exit(__doc__)
    for a, b in zip(files[::2], files[1::2]):
        u, v = light(a), light(b)
        if u.shape != v.shape: sys.exit(f'{a} and {b} differ in size')
        # The strongest change shows whether the letters are light or dark and how light they are.
        # A soft shade behind them changes less and does not count. Letters on an equally bright spot do count.
        d = u - v; up, down = np.percentile(d, 99.5), -np.percentile(d, .5); side = d if up > down else -d
        strong = side > max(up, down) * .7; ink = np.median(u[strong]) if strong.any() else 0
        m = (np.abs(u - ink) < max(.01, ink * .12)) & (np.abs(d) > .005) & (max(up, down) > .02)
        if m.sum() < 200: print(f'{a}: NO WORDS FOUND, or they are as bright as the picture behind them'); weak += 1; continue
        k = np.percentile((np.maximum(u, v)[m] + .05) / (np.minimum(u, v)[m] + .05), 10)
        print(f'{a}: {k:.1f} to 1, {"ok" if k >= 4.5 else "large titles only" if k >= 3 else "WEAK"}'); weak += k < 3
    sys.exit(1 if weak else 0)


if __name__ == '__main__': main()
