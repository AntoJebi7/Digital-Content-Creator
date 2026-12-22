#!/usr/bin/env python3
"""Fetch the 1,400+ reference logos (SVG) to this computer, for study only. Added by Digital Content Creator.

    python scripts/get_library.py

The logos are trademarks of their owners and are not part of this repo. They are copied from the original skill into
assets/library/svg/, which git ignores. Searching the catalog by name, type or industry works without them.
"""
import os, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svglib  # noqa: E402

REPO, PART = "https://github.com/kaankiziltug/logo-design-skill", "skills/logo-design/assets/library/svg"

if os.path.isdir(svglib.LIBRARY_SVG_DIR) and os.listdir(svglib.LIBRARY_SVG_DIR):
    sys.exit(f"already here: {svglib.LIBRARY_SVG_DIR}")
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", REPO, tmp], check=True)
    subprocess.run(["git", "-C", tmp, "sparse-checkout", "set", PART], check=True)
    shutil.copytree(os.path.join(tmp, *PART.split("/")), svglib.LIBRARY_SVG_DIR, dirs_exist_ok=True)
print(f"{len(os.listdir(svglib.LIBRARY_SVG_DIR))} logos in {svglib.LIBRARY_SVG_DIR}. For study only, never to copy.")
