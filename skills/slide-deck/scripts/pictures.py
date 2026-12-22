#!/usr/bin/env python3
"""Turn a PDF of the deck into one picture per slide and one overview sheet, to look at before you send it.
Usage: pictures.py deck.pdf folder [--width 1600]. Needs: pip install pypdfium2 pillow"""
import argparse, pathlib
import pypdfium2 as pdfium
from PIL import Image
p = argparse.ArgumentParser(description=__doc__); p.add_argument('pdf'); p.add_argument('out'); p.add_argument('--width', type=int, default=1600); a = p.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); pics = []
for i, page in enumerate(pdfium.PdfDocument(a.pdf), 1):
    im = page.render(scale=a.width / page.get_width()).to_pil().convert('RGB'); im.save(out / f'{i:02d}.png'); pics.append(im)
w, n = 640, 3; h = round(w * pics[0].height / pics[0].width); sheet = Image.new('RGB', (n * w + (n + 1) * 16, -(-len(pics) // n) * (h + 16) + 16), '#8A9096')
for i, im in enumerate(pics): sheet.paste(im.resize((w, h), Image.LANCZOS), (16 + i % n * (w + 16), 16 + i // n * (h + 16)))
sheet.save(out / 'overview.jpg', quality=88); print(f'{len(pics)} slides, overview in {out / "overview.jpg"}')
