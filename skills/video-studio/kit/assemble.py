#!/usr/bin/env python3
"""Assemble a self-contained explainer HTML: H library + SOUND kit + your code + the style's
Google Fonts embedded as data URLs (so the player, the artifact and the MP4 render all use
identical fonts, with or without network).

    assemble.py player     --style ID --code explainer.js  --title "..." --out out.html
    assemble.py storyboard --style ID --code storyboard.js --title "..." --out board.html
    assemble.py reference  --style ID --out preview.html      # the style's own 15 s reference piece
    add  --media DIR  to any mode to embed every .jpg/.png/.webp in DIR as window.MEDIA[name] (template styles)

Your code must define: DURATION, FONT_SPECS, explainer(ctx, W, H_, t), scoreSound(k).
Storyboard code must define BEATS (and ASSUMPTIONS); it may define storyboardFrame(ctx, W, H_, beat),
otherwise each panel is explainer(ctx, W, H_, beat.key).
"""
import argparse
import base64
import json
import pathlib
import sys

KIT = pathlib.Path(__file__).resolve().parent
SKILL = KIT.parent

LATIN = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, "
         "U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD")
LATIN_EXT = ("U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, "
             "U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, "
             "U+2C60-2C7F, U+A720-A7FF")

REFERENCE_ADAPTER = """
// ---- adapter: expose the reference style's own explainer through the player contract ----
const STYLE = STYLES[STYLES.length - 1];
const DURATION = STYLE.explainerDuration || 15;
const FONT_SPECS = STYLE.fonts || [];
const CANVAS = STYLE.canvas || { w: 1280, h: 720 };
function explainer(ctx, W, H_, t) { STYLE.explainer(ctx, W, H_, t); }
function scoreSound(k) { STYLE.explainerSound(k); }
"""


def font_faces(meta):
    css = []
    for f in meta["fonts"]:
        slug = f["family"].lower().replace(" ", "-")
        d = KIT / "fonts" / slug
        variants = [(w, "normal") for w in f["weights"]] + [(w, "italic") for w in f.get("italic_weights", [])]
        for w, st in variants:
            for subset, rng in (("latin-ext", LATIN_EXT), ("latin", LATIN)):
                p = d / f"{slug}-{subset}-{w}-{st}.woff2"
                if not p.exists():
                    if subset == "latin":
                        sys.exit(f"font file missing: {p.name}. Run scripts/fetch_fonts.py {meta['id']}")
                    continue
                b64 = base64.b64encode(p.read_bytes()).decode()
                css.append(f"@font-face {{ font-family: '{f['family']}'; font-style: {st}; font-weight: {w}; "
                           f"font-display: block; src: url(data:font/woff2;base64,{b64}) format('woff2'); "
                           f"unicode-range: {rng}; }}")
    return "\n".join(css)


MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
LINKED = {".mp4": "video", ".webm": "video", ".mov": "video", ".mp3": "audio", ".m4a": "audio", ".wav": "audio"}


def media_block(folder, out_path):
    """Media for template styles. Photos are embedded as data URLs; video clips and audio (voiceover) are copied to
    media/ beside the page and linked by relative path, so the page stays small. Everything is decoded before the first
    frame: the player and the renderer wait for window.MEDIA_READY."""
    if not folder:
        return "window.MEDIA = window.MEDIA || {};\n"
    import shutil
    d = pathlib.Path(folder)
    files = sorted(f for f in d.iterdir() if f.suffix.lower() in MIME or f.suffix.lower() in LINKED)
    if not files:
        sys.exit(f"no media files in {d}")
    imgs = [f for f in files if f.suffix.lower() in MIME]
    links = [f for f in files if f.suffix.lower() in LINKED]
    if links:
        mdir = pathlib.Path(out_path).parent / "media"
        mdir.mkdir(parents=True, exist_ok=True)
        for f in links:
            if (mdir / f.name).resolve() != f.resolve():
                shutil.copy(f, mdir / f.name)
    src = ",\n".join(f'  {json.dumps(f.stem)}: "data:{MIME[f.suffix.lower()]};base64,{base64.b64encode(f.read_bytes()).decode()}"' for f in imgs)
    lnk = ",\n".join(f'  {json.dumps(f.stem)}: {{ kind: "{LINKED[f.suffix.lower()]}", src: "media/{f.name}" }}' for f in links)
    return ("window.MEDIA = {};\nwindow.MEDIA_SRC = {\n" + src + "\n};\nwindow.MEDIA_LINKED = {\n" + lnk + "\n};\n"
            "window.MEDIA_READY = Promise.all([\n"
            "  ...Object.entries(window.MEDIA_SRC).map(([k, s]) => { const im = new Image(); im.src = s; "
            "return im.decode().then(() => { window.MEDIA[k] = im; }).catch(() => console.error('media failed: ' + k)); }),\n"
            "  ...Object.entries(window.MEDIA_LINKED).map(([k, m]) => new Promise((res) => { const el = document.createElement(m.kind); "
            "el.preload = 'auto'; el.muted = m.kind === 'video'; el.playsInline = true; "
            "const ok = () => { window.MEDIA[k] = el; res(); }; el.addEventListener(m.kind === 'video' ? 'loadeddata' : 'canplaythrough', ok, { once: true }); "
            "el.addEventListener('error', () => { console.error('media failed: ' + k); res(); }, { once: true }); el.src = m.src; el.load(); })),\n"
            "]);\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["player", "storyboard", "reference"])
    ap.add_argument("--style", required=True)
    ap.add_argument("--code")
    ap.add_argument("--title")
    ap.add_argument("--out", required=True)
    ap.add_argument("--media", help="folder of photos to embed as window.MEDIA[<file stem>]")
    a = ap.parse_args()

    sdir = SKILL / "styles" / a.style
    if not sdir.exists():
        sys.exit(f"unknown style {a.style!r}; have: {', '.join(p.name for p in (SKILL / 'styles').iterdir())}")
    meta = json.loads((sdir / "style.json").read_text(encoding="utf-8"))
    if a.mode == "reference":
        code = (sdir / "reference.js").read_text(encoding="utf-8") + REFERENCE_ADAPTER
        tpl, title = "player.html", a.title or f"{meta['name']}: reference explainer"
    else:
        if not a.code:
            sys.exit("--code is required")
        code = pathlib.Path(a.code).read_text(encoding="utf-8")
        tpl, title = ("player.html" if a.mode == "player" else "storyboard.html"), a.title or meta["name"]

    html = (KIT / tpl).read_text(encoding="utf-8")
    code = media_block(a.media, a.out) + code
    parts = {
        "@@TITLE@@": title.replace("<", "&lt;"),
        "@@STYLE_NAME@@": meta["name"],
        "@@FONT_FACES@@": font_faces(meta),
        "@@HARNESS@@": (KIT / "harness.js").read_text(encoding="utf-8"),
        "@@SOUND@@": (KIT / "sound.js").read_text(encoding="utf-8"),
        "@@CODE@@": code,
    }
    for k, v in parts.items():
        html = html.replace(k, v)
    out = pathlib.Path(a.out)
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
