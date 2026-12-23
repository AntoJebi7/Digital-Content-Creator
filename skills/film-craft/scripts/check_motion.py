#!/usr/bin/env python3
"""Looks at how things move in a film page: jumps, machine-like speed, jitter, everything moving alike.

  node ../../video-studio/kit/render.mjs film.html --motion tracks.json --fps 60     first write down the movement
  python check_motion.py tracks.json                                                 then judge it
  python check_motion.py tracks.json --json

Works for any page the renderer can draw. A canvas film has to answer window.MOTION(t) = { name: [x, y, size] }.
The limits are ours and are warnings: a stop on a hit or a cut in place can be right. Taste, weight and meaning need a person.
Exit code 0 nothing found, 1 something to look at, 2 the file cannot be read. Needs Python 3.10 or newer."""
import json, math, sys


def die(m): print("check_motion: " + m, file=sys.stderr); sys.exit(2)


def moves(t, fps, w):
    """Splits one element's path into moves. A change of size counts as movement of its edge."""
    out, runs, eps = [], [], .0005 * w * 30 / fps / 2
    for p in t["at"]:
        q = [*p[1:4]] + [0] * (4 - len(p))
        if runs and p[0] == runs[-1][0] + len(runs[-1][1]): runs[-1][1].append(q)
        else: runs.append((p[0], [q]))
    for start, P in runs:
        d = lambda a, b: math.hypot(b[0] - a[0], b[1] - a[1], (b[2] - a[2]) / 2)
        v = [d(P[i], P[i + 1]) for i in range(len(P) - 1)]; i = 0
        while i < len(v):
            if v[i] <= eps: i += 1; continue
            j = i
            while j < len(v) and v[j] > eps: j += 1
            a, b = P[i], P[j]; dist = d(a, b); s = v[i:j]; path = sum(s)
            unit = [(b[k] - a[k]) / dist / (4 if k == 2 else 1) for k in range(3)] if dist > 1e-6 else [0, 0, 0]
            along = [sum((p[k] - a[k]) * unit[k] for k in range(3)) for p in P[i:j + 1]]
            step = [[P[k + 1][m] - P[k][m] for m in (0, 1)] for k in range(i, j)]
            part = [next((k for k, z in enumerate(along) if z >= q * dist), 0) / max(1, j - i) for q in (.25, .5, .75)]
            out.append({"id": t["id"], "text": t.get("text"), "at": (start + i) / fps, "n": j - i, "s": (j - i) / fps, "dist": dist, "path": path, "peak": max(s), "mean": path / len(s), "first": s[0], "last": s[-1], "grew": abs(b[2] - a[2]) > .5, "gone": j == len(v),
                        "over": (max(along) - dist) / dist if dist > 1 else 0, "turns": sum(x[0] * y[0] + x[1] * y[1] < 0 for x, y in zip(step, step[1:])), "way": round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) / 45) % 8, "shape": part})
            i = j
    return out


def judge(T):
    fps, w = T["fps"], T["w"]; M = [m for t in T["tracks"] for m in moves(t, fps, w)]; R = []
    shot = lambda at: next((s[0] + ": " for s in reversed(T.get("shots") or []) if s[1] <= at), "")
    def say(m, what, fix): R.append({"at": round(m["at"], 2), "who": shot(m["at"] + .001) + m["id"], "what": what, "fix": fix})
    for m in M:
        if m["dist"] < .004 * w and m["turns"] >= 3: say(m, f"trembles, {m['turns']} turns inside {m['path']:.0f} px", "hold it still or move it in part pixels"); continue
        if m["dist"] < .012 * w: continue
        if m["n"] == 1:
            if not (m["text"] and m["grew"]): say(m, f"jumps {m['dist']:.0f} px in one frame", "fine as a cut, otherwise give it time")  # a number that gets wider is not a jump
            continue
        if m["n"] > 4 and m["over"] < .5 and m["peak"] > .3 * m["dist"]: say(m, f"covers {m['peak'] / m['dist']:.0%} of its way in one frame", "use a softer start, for example the curve .2, .3, .1, 1")
        elif m["n"] > 4 and m["peak"] < 1.15 * m["mean"]: say(m, "moves at one constant speed", "ease it, unless it is a machine, a clock or a slow drift") if m["dist"] / m["s"] > .06 * w else None
        elif m["n"] > 4 and m["last"] > .5 * m["peak"] and not m["gone"]: say(m, "stops dead", "let it slow down, unless it hits something")
        if .5 > m["over"] > (.03 if m["text"] else .12):  # more than half is a trip out and back, not a bounce
            say(m, f"swings {m['over']:.0%} past its goal", "words do not bounce" if m["text"] else "10% at most, for one small thing")
    big = [m for m in M if m["dist"] >= .012 * w and m["n"] > 1]
    if len(big) >= 8:
        alike = lambda a, b: abs(a["s"] - b["s"]) <= .1 * max(a["s"], b["s"]) and all(abs(p - q) < .05 for p, q in zip(a["shape"], b["shape"]))
        some = big[::max(1, len(big) // 300)]
        k = max(sum(alike(a, b) for b in some) for a in some) / len(some)
        if k > .6: R.append({"at": 0, "who": "film", "what": f"{k:.0%} of the moves share one length and one curve", "fix": "give light, normal and heavy things their own"})
        k = max(sum(a["way"] == b["way"] and abs(a["dist"] - b["dist"]) < .1 * a["dist"] for b in some) for a in some) / len(some)
        if k > .6: R.append({"at": 0, "who": "film", "what": f"{k:.0%} of the moves have the same direction and distance", "fix": "let each thing arrive in its own way: a line draws, a list builds, a number counts"})
    return sorted(R, key=lambda r: r["at"]), len(big)


def main():
    a = [x for x in sys.argv[1:] if x != "--json"]
    if len(a) != 1 or a[0] in ("-h", "--help"): print(__doc__); sys.exit(0 if a else 2)
    try: T = json.load(open(a[0], encoding="utf-8")); found, n = judge(T)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as e: die(f"cannot read {a[0]} ({e})")
    groups = {}
    for r in found: groups.setdefault((r["fix"], r["who"] == "film"), []).append(r)
    if "--json" in sys.argv: print(json.dumps({"moves": n, "found": found}, ensure_ascii=False, indent=1))
    else:
        for g in groups.values():
            for r in g[:4]: print(f"LOOK {r['at']:6.2f} s  {r['who'][:34]:34} {r['what']}")
            if len(g) > 4: print(f"{'':15}and {len(g) - 4} more like this")
            print(f"{'':15}{g[0]['fix'][0].upper() + g[0]['fix'][1:]}.")
        print(f"{n} moves, {len(found)} to look at." if found else f"{n} moves, nothing found by these checks.")
    sys.exit(1 if found else 0)


if __name__ == "__main__": main()
