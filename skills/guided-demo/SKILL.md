---
name: guided-demo
description: Makes a guided demo of an app, dashboard or website. The film shows where to click, what opens and what each part is for, with a moving camera, a smooth pointer, parts lifting off the screen, typed text and a numbered caption for every step. Uses living copies of the real screens, so text stays sharp in close-ups. Also works from screenshots. Any size, with or without captions, music only or with a voice. Use when the user asks for a guided demo, product tour, walkthrough, onboarding or how-to video of software.
---

# Guided demo

The viewer must be able to do it alone afterwards. Read the shared rules in [CLAUDE.md](../../CLAUDE.md) first.

```bash
node scripts/snap.mjs PLAN.json                       # 1. save the real screens
node scripts/guide.mjs JOB.json --script              # 2. the voice text, to approve
node scripts/guide.mjs JOB.json --stills 3,9,15,22    # 3. look first
node scripts/guide.mjs JOB.json                       # 4. the film with music and clicks
node scripts/guide.mjs JOB.json --format 9:16 --for reels
```

Needs Node, FFmpeg, Chrome and `npm i -g playwright`. A full example is in [spoke-yard](examples/spoke-yard).

## 1. Get the screens

| You have | Do this |
|---|---|
| The code of the app | Make a private copy on your own computer and fill it with made-up data. Never change the real app and never put the copy online |
| A website or an app you can open | `snap.mjs` with `"url"`. For a page behind a login the person signs in first with [screen capture](../screen-capture/SKILL.md), then `"login"` names that profile folder |
| Only screenshots | Rebuild them with [screen rebuild](../screen-rebuild/SKILL.md) for sharp close-ups. Or put the pictures in `screens/` and give every part as a box: `[left, top, width, height]` on a picture 1440 wide |

`snap.mjs` saves every state as a living copy: real text, real layout, its fonts and its pictures. Steps: `click`, `fill`, `hover`, `key`, `scroll`, `goto`, `wait`. `"hide"` removes parts. `"names"` swaps a word everywhere. Look at each `screens/NAME.jpg` before going on.

**Private data.** Only made-up people, numbers and addresses. Snapshots hold the whole page, also what is scrolled away, so never save one with real customers. Say on the last screen that the data is a sample.

## 2. Write the tour

Ask in one message: who watches, what they must be able to do afterwards, where it is posted, captions or not, voice or music only, the logo file.

1. Follow a real working day, not the menu from top to bottom.
2. One step is one place in the app. Two or three short lines each. A line says what to do or what it is good for.
3. Start from the first screen a new user sees. End with what they gain.
4. 45 to 90 seconds for one task. Two to three minutes for a whole product.

```json
{"title": "New repair", "say": [
  {"text": "A customer walks in. Click New repair.", "click": "New repair", "to": "new", "enter": ["$.drawer", "right"], "then": "$.drawer"},
  {"text": "Write what is wrong.", "type": ["$#work", "Clicks when pedalling uphill."]},
  "A line can also be only words."
]}
```

| Setting on a line | What it does |
|---|---|
| `look`, `zoom` | Camera goes there. `"all"` shows the full screen |
| `point` | Pointer goes there without a click |
| `click`, `to` | Pointer clicks, the next screen opens |
| `enter` | How a panel arrives: `right`, `drop` or `pop` |
| `then`, `thenZoom` | Where the camera goes after the click |
| `type` | Types into a field |
| `lift`, `grow` | The part rises off the screen. A list rises one by one |
| `sound` | One extra sound, for example `ding` |
| `voice` | Spoken words when they differ from the caption |

A target is the exact words on the screen, `$` and a CSS selector, or a box. A wrong target stops with the step and the line.

For the whole film: `brand` (name, logo, accent, deep, second, font), `end`, `note`, `"captions": false`, `"music": false`, `"wall": false`, `"intro": false`.

## 3. Add a voice

Film first, voice second. The person approves the film with music, then the voice is made.

1. `--script` prints the text. Spell-check it and read it aloud once.
2. Find the start and end of every line in the finished voice. The local transcriber in [video use](../video-use/SKILL.md) gives the times. `voice_mix.py` in [sound and assets](../sound-and-assets/SKILL.md) puts the voice over the music.
3. Save them as `times.json`: `[[0.4, 2.9], [3.2, 5.1]]`, one pair per line. Add `"times": "times.json"` to the job. Clicks and camera follow the voice.

## Check before showing

- Is every click on the right button, and does the right screen follow?
- Can small text be read in each close-up, at the size people will watch?
- Is the pointer clear of the word it clicks?
- Does each caption match what is on screen at that moment?
- Is every real name, number and address gone? Read all stills once only for this.
- Does it look different from the last video for the same client? Change ground, accent, music and shots.
