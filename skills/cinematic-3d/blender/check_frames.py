"""Finds missing, broken and suddenly black pictures of a render, so only those are made again.
python check_frames.py FOLDER --from 1 --to 240 [--name "f{:04d}.png"] [--delete]      exit code 1 when something is wrong
Needs opencv-python and numpy."""
import argparse, os, sys
import cv2
import numpy as np

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('folder')
p.add_argument('--from', dest='a', type=int, required=True)
p.add_argument('--to', dest='b', type=int, required=True)
p.add_argument('--name', default='f{:04d}.png')
p.add_argument('--delete', action='store_true', help='remove the bad pictures')
A = p.parse_args()

path = lambda f: os.path.join(A.folder, A.name.format(f))
light = {}
for f in range(A.a, A.b + 1):
    try:
        i = cv2.imdecode(np.fromfile(path(f), np.uint8), cv2.IMREAD_COLOR)
    except (OSError, cv2.error):
        i = None
    light[f] = -1.0 if i is None else float(i.mean())

bad = []
for f, m in light.items():
    near = [light[g] for g in range(f - 6, f + 7) if light.get(g, 0) > 1]
    if m < 0:
        bad.append((f, 'missing or broken'))
    elif m < .6 and near and np.median(near) > 4:
        bad.append((f, 'black between bright pictures'))
for f, why in bad:
    print(f'{A.name.format(f)}: {why}')
    if A.delete and os.path.exists(path(f)):
        os.remove(path(f))
if all(0 <= m < .6 for m in light.values()):
    print('Every picture is black. Look at the scene before rendering again.')
    sys.exit(1)
print(f'{len(light)} pictures, {len(bad)} bad')
sys.exit(1 if bad else 0)
