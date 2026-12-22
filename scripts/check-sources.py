#!/usr/bin/env python3
"""Check that nothing from a source was missed. Fails when a source has no items, an item has no
valid status, a kept item is not used anywhere, or a file an item points to does not exist.

    python scripts/check-sources.py
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
STATUS = {"verified", "dead", "paid", "needs-login", "unreadable", "unverified"}
STATE = {"done", "in-progress"}


def main(path=ROOT / "sources" / "index.json"):
    bad, n = [], 0
    for s in json.loads(pathlib.Path(path).read_text(encoding="utf-8"))["sources"]:
        sid = s.get("id", "?")
        for k in ("title", "credit", "added", "state"):
            if not s.get(k): bad.append(f"{sid}: no {k}")
        if s.get("state") not in STATE: bad.append(f"{sid}: state must be one of {sorted(STATE)}")
        if not s.get("items"): bad.append(f"{sid}: no items")
        for i in s.get("items", []):
            n += 1; name = f"{sid} / {i.get('item', '?')}"
            if i.get("status") not in STATUS: bad.append(f"{name}: status must be one of {sorted(STATUS)}")
            if s.get("state") == "done" and i.get("status") == "verified" and not i.get("used_in") and not i.get("why_not_used"):
                bad.append(f"{name}: not used in any file and no reason given")
            bad += [f"{name}: {u} does not exist" for u in i.get("used_in", []) if not (ROOT / u).exists()]
    print(*bad, sep="\n") if bad else print(f"sources ok: {n} items checked")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
