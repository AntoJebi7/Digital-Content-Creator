#!/usr/bin/env python3
"""Add an explainer style from a long style prompt (brief + style card + H library + SOUND kit +
reference source), stored under a NEW name of your choosing.

    python3 add_style.py PROMPT.txt --id new-id --name "New Name" --family "Short family"

What it does:
  1. checks the prompt's H library and SOUND kit are identical to kit/harness.js and kit/sound.js
     (if not, it stops and shows what differs; merge by hand);
  2. writes styles/<id>/reference.js (registered id/name/category replaced with yours),
     styles/<id>/style.md (the card, renamed) and styles/<id>/style.json (fonts + specs);
  3. bundles the style's Google Fonts into kit/fonts/ (scripts/fetch_fonts.py).
Then add a row for the style to the catalogue in SKILL.md and repackage the plugin.
"""
import argparse
import difflib
import json
import pathlib
import re
import subprocess
import sys
import urllib.parse

SKILL = pathlib.Path(__file__).resolve().parent.parent


def block_after(src, marker):
    i = src.index(marker)
    m = re.compile(r"```js\n(.*?)\n```", re.S).search(src, i)
    return m.group(1)


def parse_fonts(src, specs):
    fonts = {}
    link = re.search(r'href="(https://fonts\.googleapis\.com/css2\?[^"]+)"', src)
    if link:
        q = urllib.parse.urlparse(link.group(1)).query
        for fam in re.findall(r"family=([^&]+)", q):
            fam = urllib.parse.unquote_plus(fam)
            name, _, axes = fam.partition(":")
            normal, italic = set(), set()
            if not axes:
                normal.add("400")
            else:
                keys, _, vals = axes.partition("@")
                keys = keys.split(",")
                for tup in vals.split(";"):
                    v = dict(zip(keys, tup.split(",")))
                    w = v.get("wght", "400")
                    (italic if v.get("ital") == "1" else normal).add(w)
            fonts[name] = (normal, italic)
    for spec in specs:
        m = re.match(r'\s*(italic\s+)?(\d{3})\s+\d+px\s+"([^"]+)"', spec)
        if m:
            n, it = fonts.setdefault(m.group(3), (set(), set()))
            (it if m.group(1) else n).add(m.group(2))
    return [{"family": f, "weights": sorted(n or {"400"}), "italic_weights": sorted(it)} for f, (n, it) in fonts.items()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--id", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--family", required=True)
    a = ap.parse_args()
    src = pathlib.Path(a.prompt).read_text(encoding="utf-8")

    for marker, kitfile in (("H HELPER LIBRARY", "harness.js"), ("SOUND KIT", "sound.js")):
        got, have = block_after(src, marker), (SKILL / "kit" / kitfile).read_text(encoding="utf-8")
        if got.strip() != have.strip():
            diff = "\n".join(list(difflib.unified_diff(have.splitlines(), got.splitlines(), "kit/" + kitfile, "prompt", lineterm=""))[:60])
            sys.exit(f"{kitfile} in the prompt differs from the kit; merge by hand first:\n{diff}")

    code = block_after(src, "REFERENCE STYLE SOURCE")
    card = src[src.index("STYLE CARD"):src.index("H HELPER LIBRARY")]
    old_name = re.search(r"^Name:\s*(.+)$", card, re.M).group(1).strip()
    old_family = re.search(r"^Family:\s*(.+)$", card, re.M).group(1).strip()
    get = lambda k: re.search(rf"^{k}:\s*(.+?)(?=^\w[\w ]*:|\Z)", card, re.M | re.S).group(1).strip()
    code = re.sub(r"id:\s*'[^']*'", f"id: '{a.id}'", code, count=1)
    code = re.sub(r"name:\s*'[^']*'", f"name: '{a.name}'", code, count=1)
    code = re.sub(r"category:\s*'[^']*'", f"category: '{a.family}'", code, count=1)
    code = code.replace(old_name, a.name)
    specs = re.findall(r"'([^']+)'", re.search(r"fonts:\s*\[([^\]]*)\]", code).group(1))
    rp = re.search(r"readsPixels:\s*(\w+)", code)
    meta = {"id": a.id, "name": a.name, "family": a.family, "fonts": parse_fonts(src, specs), "font_specs": specs,
            "reference_duration": 15, "reads_pixels": bool(rp and rp.group(1) == "true")}

    d = SKILL / "styles" / a.id
    d.mkdir(parents=True, exist_ok=True)
    (d / "reference.js").write_text(code, encoding="utf-8")
    (d / "style.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    fonts_txt = "; ".join(f"{f['family']} ({', '.join(f['weights'])}{'; italic ' + ', '.join(f['italic_weights']) if f['italic_weights'] else ''})" for f in meta["fonts"])
    rename = lambda s: s.replace(old_name, a.name).replace(old_family, a.family)
    (d / "style.md").write_text(f"""# {a.name}

Family: {a.family}

**Look:** {rename(get('Look'))}

**Motion:** {rename(get('Motion'))}

**How it explains:** {rename(get('How it explains'))}

**Fonts (Google Fonts, bundled and embedded automatically):** {fonts_txt}
Font specs to await in FONT_SPECS (from the reference): {', '.join(specs)}

**Reference:** `reference.js` in this folder: its `explainer()` is the reference explainer, `draw()` the single hero frame, `explainerSound(k)` its sound design. Reads pixels: {meta['reads_pixels']}.
""", encoding="utf-8")
    subprocess.run([sys.executable, str(SKILL / "scripts" / "fetch_fonts.py"), a.id], check=True)
    print(f"added style {a.name} ({a.id}). Now add its row to the SKILL.md catalogue and repackage.")


if __name__ == "__main__":
    main()
