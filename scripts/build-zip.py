#!/usr/bin/env python3
"""Builds the zip for Claude in the browser and the desktop app:  python scripts/build-zip.py

The zip holds the files that are committed to git, with the plugin file at the top as the upload needs it.
It is written to dist/, which is not committed. Upload it in Claude under Customize, Plugins, Add, Upload plugin."""
import json, pathlib, subprocess, sys, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
info = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
out = ROOT / "dist" / f"{info['name']}-{info['version']}.zip"; out.parent.mkdir(exist_ok=True)
r = subprocess.run(["git", "archive", "--format=zip", "-o", str(out), "HEAD"], cwd=ROOT)
if r.returncode: sys.exit("git could not build the zip")
with zipfile.ZipFile(out) as z: files = [i for i in z.infolist() if not i.is_dir()]
size = sum(i.file_size for i in files) / 1e6; big = [i.filename for i in files if i.file_size > 30e6]
assert any(i.filename == ".claude-plugin/plugin.json" for i in files), "the plugin file is missing"
if len(files) > 5000 or size > 200 or big: sys.exit(f"Too big to upload: {len(files)} files, {size:.0f} MB. The limits are 5,000 files, 200 MB in all and 30 MB for one file. {big}")
print(f"{out}  {len(files)} files, {size:.0f} MB")
