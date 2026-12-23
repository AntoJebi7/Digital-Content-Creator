#!/usr/bin/env python3
"""Reads a film's timeline and says where a first-time viewer would miss something (too fast) or wait (too slow).

  python check_pace.py timeline.json          plain report
  python check_pace.py timeline.json --json   the same for a program

Run it on the plan, before the render. It works for any length and any shape. Exit code: 0 good, 1 something to fix, 2 the file is wrong.

timeline.json: { "duration": 15, "width": 1080, "height": 1920, "type": "promo", "audience": "first", "events": [
  { "in": 1.2, "settled": 1.6, "leave": 4.1, "kind": "text", "text": "Plan a week in one tap", "px": 96, "idea": "plan" } ] }
kind      text, caption, picture, place, ui, screen, result, number, chart, diagram, logo, cta or camera
settled   the second when it stands still and can be read. "leave" is when it starts to go
said      true when the voice says the same words. seen: true when the viewer already knows this picture
idea      a short name for the point it makes. hold: "reason" marks a pause that is meant
speed     for a camera: how much of the frame width it travels in one second, 0.2 is 20%
speech    optional list of { "in": 0.5, "out": 3.0, "words": 7 }
type      promo, ad, demo, explainer, talk or long. audience: expert, first, second-language, older or children
Needs Python 3.10 or newer and nothing else."""
import json, pathlib, sys

# Reading time and text size come from subtitle rules and studies. The rest are our own starting values. See references/pace.md.
AUDIENCE = {"expert": .85, "first": 1, "second-language": 1.3, "older": 1.4, "children": 1.5}
LOOK = {"picture": .5, "place": .8, "ui": 1, "screen": 2, "result": .8, "number": 1.3, "chart": 2.5, "diagram": 4, "logo": .8}
WAIT = {"ad": 2, "promo": 2.5, "demo": 3.5, "explainer": 4, "talk": 8, "long": 8}
VOICE = {"ad": (150, 200), "promo": (150, 200), "demo": (125, 170), "explainer": (135, 185), "talk": (125, 200), "long": (125, 190)}
WORDY = ("text", "caption", "cta")


def die(m):
    print("check_pace: " + m, file=sys.stderr)
    sys.exit(2)


def reading(text):
    return .5 + max(.3 * len(text.split()), len(text) / 17)


def need(e, k):
    if e["kind"] in WORDY:
        n = reading(e["text"]) * (.5 if e.get("said") else 1)
        return max(.83, n * k)
    n = LOOK[e["kind"]] + (.3 * len(e["text"].split()) if e.get("text") else 0)
    return n * k * (.5 if e.get("seen") else 1)


def name(e):
    return f'"{e["text"]}"' if e.get("text") else e.get("id") or e["kind"]


def load(path):
    try:
        t = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        for key in ("duration", "width", "height", "events"):
            t[key]
    except (OSError, ValueError) as x:
        die(f"cannot read {path}: {x}")
    except KeyError as x:
        die(f"{x} is missing")
    t.setdefault("type", "promo"); t.setdefault("audience", "first")
    if t["type"] not in WAIT: die("type must be one of: " + ", ".join(WAIT))
    if t["audience"] not in AUDIENCE: die("audience must be one of: " + ", ".join(AUDIENCE))
    for i, e in enumerate(t["events"], 1):
        if e.get("kind") not in (*WORDY, *LOOK, "camera"): die(f"event {i}: unknown kind {e.get('kind')}")
        if e["kind"] in WORDY and not e.get("text"): die(f"event {i}: {e['kind']} has no text")
        if "in" not in e: die(f"event {i}: in is missing")
        e.setdefault("settled", e["in"]); e.setdefault("leave", t["duration"])
        if not e["in"] <= e["settled"] <= e["leave"] <= t["duration"] + .05: die(f"event {i} ({name(e)}): times must run in, settled, leave and stay inside the film")
    return t


def check(t):
    k, D, W, H = AUDIENCE[t["audience"]], t["duration"], t["width"], t["height"]
    out = []
    say = lambda level, at, what, fix: out.append({"level": level, "at": round(at, 2), "what": what, "fix": fix})
    items = sorted((dict(e, need=need(e, k)) for e in t["events"] if e["kind"] not in ("camera", "caption")), key=lambda e: e["settled"])

    # The viewer takes in one thing at a time. What must leave first is looked at first.
    now, busy, left, missed = 0.0, [], list(items), 0.0
    while left:
        ready = [e for e in left if e["settled"] <= now + 1e-6]
        if not ready:
            now = min(e["settled"] for e in left); continue
        e = min(ready, key=lambda e: (e["leave"], e["settled"])); left.remove(e)
        given, had = e["leave"] - e["settled"], max(0, e["leave"] - now)
        end = min(now + e["need"], max(now, e["leave"]))
        short = e["need"] - had
        if short > .05:
            alone = given >= e["need"]
            words = e["kind"] in WORDY
            fail = had < e["need"] * .8 and (words or alone)
            missed += min(short, e["need"])
            if alone:
                say("FAIL" if fail else "WARN", e["settled"], f"{name(e)} competes with something else shown at the same time. The viewer has {had:.1f} s left for it and needs {e['need']:.1f} s", "show one after the other, or remove one")
            else:
                fix = f"hold it {short:.1f} s longer" + (" or use fewer words" if e.get("text") else "")
                say("FAIL" if fail else "WARN", e["settled"], f"{name(e)} stays {given:.1f} s and needs {e['need']:.1f} s", fix)
        if end > now: busy.append((now, end))
        now = max(now, end)

    # Waiting: everything has been read, nobody speaks and nothing new comes.
    speech = t.get("speech", [])
    held = [(e["settled"], e["leave"]) for e in t["events"] if e.get("hold")]
    spans = sorted(busy + [(s["in"], s["out"]) for s in speech] + held)
    at, waits = 0.0, []
    last = max((e["settled"] + e["need"] for e in items), default=0)
    for a, b in spans + [(D, D)]:
        if a - at > 0: waits.append((at, a))
        at = max(at, b)
    waited = 0.0
    for a, b in waits:
        limit = WAIT[t["type"]] + (1 if a >= last - .1 else 0)  # the end card may rest a little longer
        if b - a > limit:
            waited += b - a
            say("WARN", a, f"nothing new for {b - a:.1f} s, up to {b:.1f} s", f"take about {b - a - limit / 2:.1f} s out, or give it to a place that is too fast")

    for e in t["events"]:
        if e["kind"] == "caption":
            given = e["leave"] - e["settled"]; rate = len(e["text"]) / max(given, .01)
            if given < .83 or rate > 25: say("FAIL", e["settled"], f"caption {name(e)} runs at {rate:.0f} letters a second for {given:.1f} s", "split it or shorten it: 20 letters a second at most, 0.83 s at least")
            elif rate * k > 20: say("WARN", e["settled"], f"caption {name(e)} runs at {rate:.0f} letters a second", f"aim for {20 / k:.0f} or fewer")
        if e.get("px") and e["kind"] != "camera":
            share = e["px"] / W * 100
            if share < 4.4 and not t.get("large_screen_only"): say("FAIL" if share < 3.3 else "WARN", e["settled"], f"{name(e)} is {e['px']} px, {share:.1f}% of the width. That is small on a phone", f"use at least {round(W * .044)} px")
        if e["kind"] in WORDY:
            most = 25 if W / H < .7 else 28 if W / H < 1.2 else 37
            line = max(map(len, e["text"].split("\n")))
            if e.get("px") and line > most and "\n" in e["text"]: say("WARN", e["settled"], f"a line of {name(e)!r} has {line} letters", f"{most} or fewer fit this shape")
        if e["kind"] == "camera":
            top = .4 if W / H < 1.2 else .3 if W / H < 2 else .2
            if e.get("speed", 0) > top and any(i["kind"] in WORDY and i["settled"] < e["leave"] and i["settled"] + i["need"] > e["in"] for i in items):
                say("WARN", e["in"], f"the camera moves {e['speed'] * 100:.0f}% of the width a second while words are being read", "let it settle first, or slow it down")

    ideas = {}
    for e in items:
        if e.get("idea"): ideas.setdefault(e["idea"], []).append(e)
    room = max(1, round(D / 4.5)) if D <= 90 else round(D / 10)
    if len(ideas) > room: say("WARN", 0, f"{len(ideas)} ideas in {D:g} s", f"keep the strongest {room}")
    main = [i for i, l in ideas.items() if any(e.get("main") for e in l)]
    if main and len(ideas) > 1:
        time = {i: sum(e["leave"] - e["settled"] for e in l) for i, l in ideas.items()}
        if time[main[0]] < max(time.values()): say("WARN", ideas[main[0]][0]["settled"], f"the main idea, {main[0]}, gets less time than {max(time, key=time.get)}", "give the main idea the longest time")
    if speech:
        rate = 60 * sum(s["words"] for s in speech) / max(.1, sum(s["out"] - s["in"] for s in speech)); lo, hi = VOICE[t["type"]]
        if rate > 220: say("FAIL", speech[0]["in"], f"the voice runs at {rate:.0f} words a minute", "write fewer words. Do not stretch the sound")
        elif not lo <= rate <= hi: say("WARN", speech[0]["in"], f"the voice runs at {rate:.0f} words a minute", f"{lo} to {hi} suits this kind of film")
    out.sort(key=lambda x: (x["level"] != "FAIL", x["at"]))
    fast, slow = missed / D * 100, waited / D * 100
    many = sum(x["level"] == "FAIL" for x in out)
    verdict = "uneven: move time from the slow places to the fast ones" if (fast > 5 or many) and slow > 15 else "too fast" if fast > 5 or many else "too slow" if slow > 15 else "good pace"
    return {"verdict": verdict, "missed_percent": round(fast), "waiting_percent": round(slow), "problems": out}


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 1 or args[0] in ("-h", "--help"):
        print(__doc__); sys.exit(0 if args and args[0] in ("-h", "--help") else 2)
    r = check(load(args[0]))
    if "--json" in sys.argv: print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        for p in r["problems"]: print(f"{p['level']} {p['at']:7.2f} s  {p['what']}.\n                Fix: {p['fix']}.")
        print(f"Verdict: {r['verdict']}. Missed {r['missed_percent']}%, waiting {r['waiting_percent']}% of the film.")
        print("Numbers cannot feel boredom. Let one person who knows nothing about it watch once.")
    sys.exit(1 if r["verdict"] != "good pace" else 0)


if __name__ == "__main__": main()
