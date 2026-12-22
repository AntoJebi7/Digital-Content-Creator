# Logo intro workflow

Output: an MP4 (default 1920×1080, 30 fps, ~6 s) where the logo is revealed in the chosen intro style with synced, synthesized sound. Works from an uploaded logo image, a concept board image (one concept chosen), or a concept config made with `references/logo-concepts.md` (then skip to step 3).

## 1. Settle the details (one AskUserQuestion card, with the style question from Step 1)

- Which concept, if the image is a board: name them by number/label, recommend one.
- Format: 16:9 1920×1080 (Recommended) · 9:16 1080×1920 · 1:1 1080×1080. Length 6 s unless asked.
- Sound is on by default; mention that it is generated, so it is free to use.

## 2. Rebuild the logo as a config (the important part)

The intro must look exactly like the logo. Rebuild it as vectors, never animate a blurry screenshot.

1. **Crop and enlarge.** Crop the chosen logo from the image with PIL and upscale 3× (LANCZOS). Save it and look at it. The crop's pixel grid is the config's "ref units".
2. **Colours.** Sample them from pixels (most common colours inside the mark and inside the letters, ignoring anti-aliased edges).
3. **Mark geometry**, by mark type:
   - Straight-line or geometric marks: read corner coordinates off the enlarged crop; write `stroke` elements (`points`, `width`) or `fill` elements (`points` or `svg`). Where one shape hides another, end the hidden line at the intersection (compute it, as the line drawings in the examples do).
   - Circles and arcs: `svg` with `A` commands.
   - Organic, detailed or emblem shapes: `python3 logo/trace_mask.py crop.png --color "#RRGGBB" [--box x0 y0 x1 y1]` prints an SVG path in the same ref units; use it as a `fill` with `"fill_rule": "evenodd"`. Trace each colour separately so each part can animate on its own.
   - Truly untraceable artwork (photos, textures): an `image` element with a cleaned transparent crop, revealed by `wipe`, `pop` or `fade`.
4. **Text.** Identify the typeface and pick the closest Google Font (geometric sans → Montserrat, Poppins, Urbanist; humanist → Lato, Source Sans 3; serif → Playfair Display, Cinzel, Cormorant Garamond, Libre Baskerville; slab → Roboto Slab; script → Great Vibes, Dancing Script). Measure each line's cap height, baseline and ink width on the crop and put them in the config; the renderer solves the letter spacing to match.
5. **Timeline.** Start from `logo/examples/example-logo.json`: strokes and fills start 0.3–1.3 s (stagger them in reading order), `settle` 1.7–2.55 s (the mark starts centred and larger, then moves into place), first text line 2.12 s, second 2.62 s, `sheen` 3.35 s, hold to the end. The intro style changes how each step looks; the timings stay valid.

Check it before animating: `python3 logo/logo_intro.py png config.json check.png --px 1600`, then put it side by side with the crop and fix anything off (position, weight, spacing, colour) until they match.

## 3. Intro styles

Pass `--style` (or set `"style"` in the config). Per-style tweaks go in `"style_overrides": {"<style>": {...}}`.

| Style | What happens | Sound palette (logo_audio.py) |
|---|---|---|
| `draftline` | Light radial background with a drafting grid that fades out, a baseline guide draws, strokes draw on like a pen, fills grow, letters rise from behind a baseline mask, tagline tracks out, cool light sweep, slow push-in | Airy pen swipes, settle whoomp, sub thump + warm bell arpeggio, sparkle, soft pad |
| `neon-pulse` | Dark violet room with scanlines; every stroke and filled shape becomes a neon tube that flickers on, with a double glow and white-hot core; letters buzz on one by one | Electric crackle per tube, mains hum, synth bass drop, filtered saw arpeggio |
| `pop-burst` | Bright tint of the brand colour; shapes pop in with overshoot and a little spin, confetti bursts from each landing, letters bounce in, camera bump | Bubbly boops per shape, rising letter ticks, clap + bright chord stab, confetti pings |
| `gold-reveal` | Dark cinematic stage with drifting dust; the whole logo in brushed gold; wipe reveals, letters fade up, slow light sweep with a lens flare, stronger push-in | Low drone riser, deep boom with a long tail, metallic shimmer, warm choir pad |

Colours: Draftline and Pop Burst keep the logo's colours; Neon Pulse turns each colour into a bright tube colour (dark inks become white-cyan); Gold Reveal renders everything in gold.

## 4. Render

```bash
python3 logo/logo_intro.py size   config.json --style S [--size 1080x1920]          # fitted scale, sanity check
python3 logo/logo_intro.py stills config.json frames 0.9 1.6 2.4 3.7 5.9 --style S  # look at these first
python3 logo/logo_intro.py video  config.json intro_video.mp4 --style S
python3 logo/logo_audio.py        config.json intro_audio.wav --style S
ffmpeg -y -i intro_video.mp4 -i intro_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest intro.mp4
```
Look at the stills at full size before the video: the end frame must match the logo exactly; mid frames should read clearly. Fix and re-check, then render once. Vertical and square versions only need `--size`; the block refits automatically.

## 5. Verify and deliver

ffprobe the result (duration, both streams), pull 3–4 frames from the finished file and look at them. Send the MP4 with SendUserFile. Say in one line what happens in the intro and that the sound is generated, then offer one next step (the same logo in another intro style, or a vertical or square version).
