# The camera: zooms, close-ups and angles for any screen

Use this for demos of phones, dashboards, websites and desktop apps, in any size. It works on the drawn screens in this skill and on the person's own screenshots and recordings.

**Turn it on for every demo.** A still view is right only when the person asks for one or the whole screen must be read at once.

```json
"camera": "auto"
```

On `auto` the camera moves in while someone types, follows each tap, stops while people read and pulls back at the end so the film finishes on the whole screen. Places close together share one move, so it does not jump about.

## The person's own screenshots or recording

This is the best material there is. Use `my-screen`.

```json
{
  "app": "my-screen",
  "headline": "Your recording, *closer*",
  "camera": "auto",
  "content": {
    "video": "demo.mp4", "start": 2, "end": 14,
    "taps": [{ "at": 2.6, "x": 320, "y": 1472 }],
    "typing": [{ "from": 7.4, "to": 8.6, "x": 380, "y": 330 }],
    "hide": [{ "x": 40, "y": 200, "w": 300, "h": 40 }]
  }
}
```

| Field | What it does |
|---|---|
| `video` | A phone or screen recording, up to 60 seconds at a time. Its own sound is left out |
| `images` | Screenshots in order: `[{ "file": "one.jpg", "for": 2.4 }]`. `"scroll": true` moves down a tall one |
| `address` | Puts a browser bar with this address above a website or web app |
| `frame` | `phone` or `window`. Without it, a tall picture gets a phone and a wide one gets a window |
| `taps`, `typing`, `read` | Where the camera should look and when. A pointer or touch circle is drawn on screenshots. A recording already has its own |
| `hide` | Covers private details with a solid patch. Add `from` and `to` if it shows only for a while |

Places are the picture's own pixels, counted from its top left corner. Times are seconds from the start of the finished film. To find them, open a still at each tap and read off the position:

```
ffmpeg -ss 2.6 -i demo.mp4 -frames:v 1 tap.png
node scripts/screen.mjs job.json --stills 2.6,8
```

Check the stills before the full render. A hidden detail must stay covered in every frame, including while the page scrolls. If it moves, record again with sample data.

**Sharpness.** A close-up only looks good when the capture is large. The script warns when it is too small. Record phones at full size. Record websites at double size with [screen-capture](../../screen-capture/SKILL.md).

## Three feelings

| `feel` | Closest zoom | Move | Suits |
|---|---|---|---|
| `subtle` | 1.3 times | 1 s | Dashboards, finance, health, help pages |
| `balanced` | 1.7 times | 0.8 s | Most product films. This is the default |
| `punchy` | 2.15 times | 0.55 s | Reels, Shorts and ads |

```json
"camera": { "feel": "punchy", "reveal": "high" }
```

`reveal` is the angle the screen turns from as it arrives: `left`, `right`, `low`, `high`, `flat` or `false` for none.

## Choosing every shot

```json
"camera": { "shots": [
  { "at": 1.6, "to": "typing", "zoom": 2, "for": 1.5 },
  { "at": 4, "to": "tap 2", "angle": "left" },
  { "at": 6, "to": [1000, 120], "style": "whip", "zoom": 1.6 },
  { "at": 8.5, "to": "whole" }
] }
```

`to` is `typing`, `tap 2`, `message 1`, `whole` or a place on the screen in screen points. A phone is 393 wide and a desktop is 1280 wide, whatever the size of your picture.

| Shot | How | Good for |
|---|---|---|
| Close-up on typing | `"to": "typing"` | Search, chat, prompts, forms |
| Tap close-up | `"to": "tap 1"` | The one button that matters |
| Turned to the side | `"angle": "left"` or `"right"` | Showing one feature, side panels |
| From below | `"angle": "low"` | Big numbers, a proud moment |
| From above | `"angle": "high"` or `"flat"` | Openings, showing a whole layout |
| Fast swing | `"style": "whip"` | Going between two far places |
| Hard cut | `"style": "cut"` | On a beat in the music |
| Pull back | `"to": "whole"` | The result and the ending |

## Rules that keep it calm

1. The camera arrives a little before the action, never after it.
2. It holds still for at least 0.8 seconds. People cannot read a moving screen.
3. It never zooms in and straight back out. Go to the next place, or stay.
4. Steep angles are for looking, not reading. Go flat before people need to read.
5. One fast swing in a short film is enough.
6. The last picture is the whole screen or the result.
7. A phone gets a touch circle. A computer gets a pointer. Never swap them.

## Sizes

| Size | What changes |
|---|---|
| `16:9` | The headline sits beside a phone or above a desktop screen |
| `1:1` and `4:5` | The camera stays wide enough for a whole phone. Desktop close-ups show about half the screen |
| `9:16` | Best for phones. A desktop screen is small when whole, so plan close-ups on one part and keep its labels in view |

Phone close-ups keep the full width of the screen, so words are not cut. Setting `zoom` yourself removes that limit. Desktop close-ups do cut the sides. Look at the stills and move `to` if a label is lost.

## Where this comes from

Timings were compared across these guides and then set by looking at our own films. The code is our own.

- [varghq/skills](https://github.com/varghq/skills): moves into a screen, tilted openings and touch timing. MIT
- [PicsArt/gen-ai-skills](https://github.com/PicsArt/gen-ai-skills): when nearby actions share one zoom. MIT
- [HyperFrames](https://github.com/heygen-com/hyperframes): pointer-led zoom and layered cameras. Apache 2.0
- [cursorfly](https://github.com/anugotta/cursorfly): pointer paths. MIT
- [evoflow](https://github.com/evovexai/evoflow) and [focus-cam](https://github.com/choya-tomoki/focus-cam): no clear licence, so linked only
