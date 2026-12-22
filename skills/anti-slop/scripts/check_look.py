#!/usr/bin/env python3
"""Find the habits that make a video look AI-made.

    python check_look.py my-video/              # code, captions and videos in a folder
    python check_look.py final.mp4              # one finished video
    python check_look.py scene.html captions.srt

FIX  = against our rules. Change it. Exit code 1.
LOOK = often a habit. Keep it only for a reason you can say in one sentence.
To keep something on purpose, write  slop-ok: <rule> <reason>  in a comment in that file.
A clean result does not mean the video is good. Look at it as well. Needs FFmpeg and numpy for videos.
"""
import json, pathlib, re, subprocess, sys

CODE, SUBS, VIDEO = {".html", ".css", ".js", ".mjs", ".jsx", ".tsx", ".ts", ".svg"}, {".srt", ".vtt"}, {".mp4", ".mov", ".webm", ".mkv"}
SKIP = {"node_modules", ".git", "private", "vendor", "dist"}
CURVY = r"\b(?:Caveat|Pacifico|Lobster|Dancing Script|Great Vibes|Satisfy|Sacramento|Kalam|Patrick Hand|Indie Flower|Shadows Into Light|Permanent Marker|Amatic|Brush Script|Comic (?:Sans|Neue)|Segoe (?:Print|Script)|cursive)\b"
HYPE = r"\b(?:unlock|elevate|seamless(?:ly)?|supercharge|revolutioni[sz]e|game[- ]chang(?:er|ing)|next[- ]level|unleash|effortless(?:ly)?)\b"
EMOJI = "[\U0001F300-\U0001FAFF\u2728\u26A1\u2B50\u2705\u274C\u2764]"
HEX = re.compile(r"#([0-9a-f]{6}|[0-9a-f]{3})(?:[0-9a-f]{2})?\b", re.I)


def hue(hexa):
    h = hexa if len(hexa) == 6 else "".join(c * 2 for c in hexa)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hi, lo = max(r, g, b), min(r, g, b)
    if hi - lo < .15: return None
    d = hi - lo
    return 60 * ((g - b) / d % 6 if hi == r else (b - r) / d + 2 if hi == g else (r - g) / d + 4)


def purple_gradient(line):
    for g in re.findall(r"gradient\((?:[^()]|\([^()]*\))*\)", line):
        hues = [hue(m) for m in HEX.findall(g)]
        if any(h is not None and 240 <= h <= 300 for h in hues): return g[:60]


def rx(p, flags=re.I):
    return lambda line: (m := re.search(p, line, flags)) and m[0]


def caps_label(line):
    return "tracked capitals" if re.search(r"text-transform:\s*uppercase", line) and re.search(r"letter-spacing:\s*(?:0?\.(?:0[5-9]|[1-9])\d*em|[2-9]\d*px)", line) else None


# (rule, level, what it is and what to do, test, "code" = anywhere in the line, "words" = only text a viewer reads)
RULES = [
    ("purple", "FIX", "purple or violet gradient. Use the brand's colours", purple_gradient, "code"),
    ("gradient-text", "FIX", "gradient text. Use one solid colour", rx(r"background-clip:\s*text"), "code"),
    ("glow", "FIX", "glowing text or box. Use none", rx(r"(?:text-shadow|box-shadow|drop-shadow\(?)[:\s]*0 0 (?:[2-9]\d|\d{3})px"), "code"),
    ("curvy-font", "FIX", "curvy font. Use a professional one", rx(CURVY), "code"),
    ("emoji", "FIX", "emoji as decoration. Show the real thing", rx(EMOJI), "words"),
    ("hype", "FIX", "hype word. Say what it does", rx(HYPE), "words"),
    ("long-dash", "FIX", "long dash. Start a new sentence", rx("[\u2013\u2014]"), "words"),
    ("comma-and", "FIX", "comma before and, or, but", rx(r", (?:and|or|but)\b"), "words"),
    ("edge-stripe", "LOOK", "coloured stripe on one side of a card", rx(r"border-(?:left|top|right):\s*(?:[3-9]|\d\d)px solid"), "code"),
    ("caps-label", "LOOK", "small spaced capitals label. The heading is enough", caps_label, "code"),
    ("glass", "LOOK", "frosted glass card", rx(r"backdrop-filter:\s*blur"), "code"),
    ("blob", "LOOK", "blurred colour blob behind the content", rx(r"filter:\s*blur\((?:[6-9]\d|\d{3})px"), "code"),
    ("bounce", "LOOK", "bounce on simple movement", rx(r"\b(?:bounce|elastic|easeOutBack|back\.out)\b"), "code"),
    ("endless", "LOOK", "movement that repeats for ever", rx(r"animation:[^;]*\binfinite\b"), "code"),
    ("numbering", "LOOK", "01 02 03 labels. Number only real steps", rx(r"(?:^|>|\s)0[1-9][ ./](?=[A-Z])", 0), "words"),
    ("arrow", "LOOK", "arrow stuck on a button or link", rx(r"\w\s*[\u2192\u279C\u2794]"), "words"),
    ("claim", "LOOK", "a number the client must confirm", rx(r"\b\d[\d,.]*k?\+ (?:\w+ )?(?:people|customers|clients|users|teams|guests|businesses)|\b\d+x (?:faster|better)"), "words"),
]
STRING = re.compile(r"""'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`""")


def visible(line, suffix, in_script):
    line = re.sub(r"<!--.*?-->", " ", line)
    if suffix == ".css": return ""
    if suffix in (".html", ".svg") and not in_script: return re.sub(r"<[^>]+>", "\n", line)
    line = re.sub(r"(^|\s)//.*$|/\*.*?\*/", "", line)
    return "\n".join(re.sub(r"<[^>]+>", "\n", next(g for g in m.groups() if g is not None)) for m in STRING.finditer(line))


def scan_code(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    ok = set(re.findall(r"slop-ok:\s*([a-z-]+)\s+\S", text)); block = None
    for n, line in enumerate(text.split("\n"), 1):
        opened = re.search(r"<(script|style)\b", line); inside = block or (opened and opened[1])
        words = "" if inside == "style" else visible(line, path.suffix, inside == "script")
        for rule, level, why, test, where in RULES:
            if rule in ok: continue
            hit = test(line if where == "code" else words)
            if hit: yield level, rule, f"line {n}: {why} ({hit.strip()[:50]})"
        if opened: block = opened[1]
        if re.search(r"</(?:script|style)>", line): block = None


def seconds(s):
    p = s.replace(",", ".").split(":"); return sum(float(x) * 60 ** i for i, x in enumerate(reversed(p)))


def scan_subs(path):
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    for block in re.split(r"\r?\n\s*\r?\n", text):
        m = re.search(r"([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n(.+)", block, re.S)
        if not m: continue
        rows = re.sub(r"<[^>]+>", "", m[3]).strip().split("\n"); said = " ".join(rows); took = max(.01, seconds(m[2]) - seconds(m[1]))
        if len(said) > 12 and len(said) / took > 20: yield "LOOK", "caption-speed", f"{m[1]}: {len(said) / took:.0f} letters a second is hard to read ({said[:40]})"
        if len(rows) > 2: yield "LOOK", "caption-lines", f"{m[1]}: {len(rows)} lines. Use two at most"
        for rule, level, why, test, where in RULES:
            if where == "words" and (hit := test(said)): yield level, rule, f"{m[1]}: {why} ({hit.strip()[:50]})"


def scan_video(path):
    import numpy as np
    run = lambda *a: subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a], capture_output=True)
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True).stdout or "{}")
    streams = info.get("streams", []); v = next((s for s in streams if s["codec_type"] == "video"), None)
    if not v: yield "FIX", "video", "no picture could be read"; return
    length = float(info["format"]["duration"]); w, h, fps = 96, 96, 10 if length <= 180 else 4
    raw = run("-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout
    f = np.frombuffer(raw, np.uint8)[: len(raw) // (w * h * 3) * w * h * 3].reshape(-1, h, w, 3).astype(np.float32) / 255
    if len(f) < 2: yield "FIX", "video", "too short to check"; return
    hi, lo = f.max(3), f.min(3); d = np.maximum(hi - lo, 1e-6); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    deg = 60 * np.where(hi == r, (g - b) / d % 6, np.where(hi == g, (b - r) / d + 2, (r - g) / d + 4))
    wash = ((deg >= 238) & (deg <= 305) & (hi - lo > .3) & (hi > .3)).mean((1, 2))
    if (share := (wash > .35).mean()) > .3: yield "LOOK", "purple", f"purple or violet fills the picture for {share:.0%} of the video. Is it the client's colour?"
    move = np.abs(np.diff(f, axis=0)).mean(3)                       # change per pixel between samples
    amount = move.mean((1, 2)); still = amount < .0004
    best = run_len = 0
    for i, s in enumerate(still):
        run_len = run_len + 1 if s else 0
        if run_len > best: best, end = run_len, i
    if best / fps >= 3: yield "LOOK", "frozen", f"nothing moves for {best / fps:.1f} seconds, ending at {end / fps:.1f}"
    cells = move[:, : h // 6 * 6, : w // 6 * 6].reshape(len(move), 6, h // 6, 6, w // 6).mean((2, 4))
    busy = (cells > .001).mean((1, 2)) > .6
    if length >= 5 and busy.mean() > .75: yield "LOOK", "never-rests", f"most of the picture is moving {busy.mean():.0%} of the time. Is there a constant zoom or drift?"
    cuts = [i for i in range(1, len(amount)) if amount[i] > .12 and amount[i] > 4 * np.median(amount[max(0, i - 5):i + 6])]
    gaps = np.diff([0, *cuts]) / fps
    if len(gaps) >= 6 and gaps.std() / gaps.mean() < .15: yield "LOOK", "even-cuts", f"{len(gaps)} shots, all close to {gaps.mean():.1f} seconds. Cut on the meaning instead"
    dark = hi.mean((1, 2)) < .02
    if dark[0]: yield "LOOK", "black-start", "the first frame is black. Many feeds use it as the cover"
    if dark[fps // 2: -fps].any(): yield "LOOK", "black-gap", f"black picture at {(np.flatnonzero(dark[fps // 2:-fps])[0] + fps // 2) / fps:.1f} seconds"
    if not any(s["codec_type"] == "audio" for s in streams): yield "LOOK", "no-sound", "there is no sound track"; return
    log = run("-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode("utf-8", "replace").rsplit("Summary:", 1)[-1]
    loud, peak = float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", log)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", log)[1])
    if loud < -60: yield "FIX", "silent", "the sound track is silent"; return
    if not -16 <= loud <= -12: yield "LOOK", "loudness", f"{loud} LUFS. Aim for -14"
    if peak > -.9: yield "FIX", "peak", f"sound peaks at {peak} dB. Keep it at -1 or lower"


def main():
    if len(sys.argv) < 2: print(__doc__); return 2
    files = []
    for a in map(pathlib.Path, sys.argv[1:]):
        if not a.exists(): print(f"not found: {a}"); return 2
        files += sorted(p for p in a.rglob("*") if p.is_file() and not SKIP & set(p.relative_to(a).parts)) if a.is_dir() else [a]
    bad = looks = seen = 0
    for p in files:
        scan = scan_code if p.suffix in CODE else scan_subs if p.suffix in SUBS else scan_video if p.suffix in VIDEO else None
        if not scan: continue
        seen += 1; found = list(dict.fromkeys(scan(p)))
        bad += sum(x[0] == "FIX" for x in found); looks += sum(x[0] == "LOOK" for x in found)
        print(f"{p.name}: {'nothing found' if not found else ''}")
        for level, rule, text in sorted(found, key=lambda x: x[0]): print(f"  {level:4} {rule:14} {text}")
    print(f"\n{seen} files checked: {bad} to fix, {looks} to look at")
    return 2 if not seen else int(bad > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); sys.exit(main())
