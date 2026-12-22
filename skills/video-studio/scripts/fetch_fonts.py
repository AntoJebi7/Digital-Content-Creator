#!/usr/bin/env python3
"""Bundle the Google Fonts a style needs into kit/fonts/<slug>/ (woff2, latin + latin-ext).

Source: Fontsource npm packages (@fontsource/<slug>), which repackage the Google Fonts
files unchanged under their OFL licence. npm's registry is reachable from most sandboxes
even where fonts.googleapis.com is not.

    python3 fetch_fonts.py STYLE_ID            # fonts listed in styles/STYLE_ID/style.json
    python3 fetch_fonts.py --all               # every style
"""
import json
import pathlib
import shutil
import shutil
import subprocess
import sys
import tempfile

SKILL = pathlib.Path(__file__).resolve().parent.parent
FONTS = SKILL / "kit" / "fonts"


def slug(family):
    return family.lower().replace(" ", "-")


def fetch(family, weights, italic_weights):
    s = slug(family)
    dest = FONTS / s
    want = [(w, "normal") for w in weights] + [(w, "italic") for w in italic_weights]
    if dest.exists() and all((dest / f"{s}-latin-{w}-{st}.woff2").exists() for w, st in want):
        print(f"  {family}: already bundled")
        return
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([shutil.which("npm") or "npm", "install", "--silent", "--no-audit", "--no-fund", "--prefix", tmp,
                        f"@fontsource/{s}"], check=True)
        pkg = pathlib.Path(tmp) / "node_modules" / "@fontsource" / s
        dest.mkdir(parents=True, exist_ok=True)
        n = 0
        for w, st in want:
            for subset in ("latin", "latin-ext"):
                f = pkg / "files" / f"{s}-{subset}-{w}-{st}.woff2"
                if f.exists():
                    shutil.copy(f, dest / f.name)
                    n += 1
                elif subset == "latin":
                    sys.exit(f"missing {f.name}: check the weight/style exists for {family}")
        for lic in ("LICENSE", "LICENSE.md", "OFL.txt"):
            if (pkg / lic).exists():
                shutil.copy(pkg / lic, dest / "LICENSE.txt")
                break
        print(f"  {family}: {n} files")


def main():
    ids = [p.name for p in (SKILL / "styles").iterdir() if p.is_dir()] if "--all" in sys.argv \
        else [a for a in sys.argv[1:] if not a.startswith("--")]
    for sid in ids:
        meta = json.loads((SKILL / "styles" / sid / "style.json").read_text(encoding="utf-8"))
        print(sid)
        for f in meta["fonts"]:
            fetch(f["family"], f["weights"], f.get("italic_weights", []))


if __name__ == "__main__":
    main()
