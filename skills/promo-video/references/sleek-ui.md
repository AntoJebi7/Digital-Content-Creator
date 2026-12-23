# Sleek UI motion

Fast, smooth product films where nothing is cut: one object becomes the next. The button shrinks into a pill, the pill opens into a card, the card becomes the logo. Use it for launches, software, AI products and app ads that should feel quick and expensive. Do not use it for tutorials, long explanations or stories about people.

## Find the one shape first

Ask which single shape could live through the whole film: a line, a dot, a button, a card. It must come from the product or its logo, so the last change into the logo feels earned. Write one row for each step before any code: seconds, what the shape is now, what it says. If a step says nothing, take it out.

## What good films of this kind do

Measured on three short films of this kind from December 2026, 13 to 18 seconds without their end logos.

| | Found | Do this |
|---|---|---|
| Movement | Something moves in about 77 of 100 frames, end logos included | Keep a slow drift while people read |
| Hard cuts | 1 to 5 in a film | One or two, on the beat |
| A change | 5 to 12 frames at 30 a second | 0.2 to 0.4 s, then let it settle |
| Rest | 0.5 to 1.5 s | Give each line the time from [pace](../../film-craft/references/pace.md). Fast changes, calm holds |
| Sound | Up to 3 hits a second | One sound for each main move, on its fastest frame |

## The nine habits

1. **One shape carries the story.** Size, corner, colour and content change. The shape stays.
2. **Wind up, travel, land.** It grows 4 to 6% before it shrinks. `travel` for the way, a spring with little bounce for the landing.
3. **Blur only at speed.** The engine adds up more moments when things move fast. Nothing is blurred by hand except words on their way in.
4. **Few things on screen.** One object, one line, empty space.
5. **Go close for typing.** 1.7 to 2.3 times, the camera follows the cursor, then it pulls back just before the click.
6. **Light runs along the edge** of the one thing that matters. One accent colour.
7. **Words arrive letter by letter** from blur to sharp in about 0.4 s and leave in 0.2 s.
8. **Every change has a cause:** a click, a key, a drop, a line that arrives.
9. **Swap light and dark** two to four times. The new ground opens as a circle from the thing that was pressed.

Then make one stop. Half a second of silence and one small dot before the logo is worth more than another effect.

## Build it

Needs Node, FFmpeg, Chrome and `npm i -g playwright`. The page is drawn by the graphics card. A 42 second film at 60 frames a second took about 3 minutes on a laptop with a GTX 1650.

```bash
cp -r skills/promo-video/sleek my-film && cd my-film && npm install
node build.mjs --size 1080x1920 --fonts PATH/skills/video-studio/kit/fonts/inter
node PATH/skills/video-studio/kit/render.mjs film.html --stills 0.2,2,4.3,5.8,7.6,11.5 --no-fit   # look first
node PATH/skills/video-studio/kit/render.mjs film.html film.mp4 --fps 60 --no-audio --no-fit
python PATH/skills/sound-and-assets/scripts/add_sound.py film.mp4 sound.json final.mp4
```

`film.js` is a 12 second sample for an invented booking app. Replace its scenes. The film is one picture for the browser, so the fit check cannot read its words. Look at stills of every line and every change yourself.

| Tool in `engine.js` | What it gives |
|---|---|
| `box()` | A round-cornered shape: size, corner, two colours, border, shadow, glow, edge light, a picture inside, a bend |
| `line()` | A line of 48 points. `morph` turns any shape into any other: `straight`, `frame`, `even` for charts, ticks and waves |
| `pressed()` | A frame pressed flat, so a line opens into a frame cleanly |
| `type()` and `words()` | Words made of single letters with their way in and out |
| `group()` | A holder for cards that turn in depth |
| `back` | The ground, two soft glows and the opening circle |
| `camera()` | Pan, zoom and tilt |
| `spr`, `go`, `travel`, `arrive`, `leave` | Springs and curves |

Things drawn later lie on top. Make the hero shape before the words that sit on it.

## Music

Choose the song first and take one at 120 beats a minute, where a beat is 30 frames at 60 a second: `python find_music.py "driving bright" --bpm 120 --fps 60`. Look for a quiet start, a clear drop and a thin part. Put the first click on the drop, fast words on the thin part, silence before the logo and the second drop on the logo. A steady song can be cut at whole bars and joined without a gap.

## Faults to look for

| Fault | Fix |
|---|---|
| Rings in a soft glow on a pale ground | Leave pale grounds flat. Keep glows for dark or strong colours |
| A line turns into a frame through odd shapes | Start from `pressed(frame, ...)`, not from a line with other points |
| Two cards for a moment when one becomes the other | Give both the same place, size and tilt, then swap in one frame |
| A shape fades while its twin appears and both look pale | Show the new one fully first, then hide the old one |
| A headline shows in a plain default font | Do not name a font Serif or Sans. Browsers read those as their own |
| Objects in depth cover the title | Lower the front ones and raise the back ones only as far as the title allows |
