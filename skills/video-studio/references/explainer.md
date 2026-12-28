# Animated explainer workflow

Make an animated explainer in the chosen style. The style folder `styles/<id>/` holds the style card (`style.md`), the complete source of a reference animation in exactly this style (`reference.js`) and its font list (`style.json`). `kit/` holds the H helper library, the SOUND kit, the player and storyboard templates, the assembler and the MP4 renderer. Use the reference as your style guide and rebuild it around the user's content.

**Content:** the user's topic or script. If they have not given it, ask for it before building anything.

## Read first

1. `styles/<id>/style.md`: look, motion, how it explains, fonts.
2. `styles/<id>/reference.js`, the whole file. Its `explainer()` is the explainer (it explains "How does AI learn?"), `draw()` is the single hero frame of the style, and `explainerSound(k)` is its sound design. Study them, but do not reuse that topic unless the content asks for it.
3. `kit/sound.js`: the named sounds (`k.play(name, t, opts)`), `k.tone`, `k.noise`, `k.bed`, `k.music`.
4. `kit/harness.js`: `H.rng`, `H.makeNoise`, easing, colour and canvas helpers.

## Code contract

Write your code as plain top-level script (not wrapped in a `{ }` block), so the templates can see it:

```js
const DURATION = 18;                       // seconds; aim for 12–30 unless the content needs more
const FONT_SPECS = ['900 64px "Nunito"'];  // every font spec you draw with (families from style.json)
// ...helpers copied from reference.js (keep its texture and finishing passes unchanged)...
function explainer(ctx, W, H_, t) { /* W×H_ is 1280×720 unless the code sets CANVAS, as the 1080×1920 styles do; a pure function of t */ }
function scoreSound(k) { /* schedules the SOUND kit, same times as the picture */ }
```

The fonts are the style's Google Fonts, bundled in `kit/fonts/` and embedded as data URLs by the assembler, so the player, the published page and the MP4 always use identical fonts. Do not add a Google Fonts `<link>`. If you need a weight that is not bundled, add it to `style.json` and run `python3 scripts/fetch_fonts.py <id>`.

## STORYBOARD FIRST: make a visual storyboard and wait for the user's OK

- Write `storyboard.js` with the drawing code for each beat (built from the reference's own drawing, texture and finishing functions, so the panels already look like the finished piece), plus:
  ```js
  const BEATS = [{ n: 1, t0: 0, t1: 2.0, key: 1.4, text: 'exact on-screen text', flow: 'Opens: …', sounds: '…' }, ...];
  const ASSUMPTIONS = ['any fact or number you had to assume', ...];
  ```
  About 6–10 beats. Each panel draws `storyboardFrame(ctx, W, H_, beat)` if you define it, otherwise `explainer(ctx, W, H_, beat.key)`. Still frames only, no animation or sound yet.
- `flow` says how the beat gets there from the previous panel: continuous (which elements carry over and how they move or change) or a scene change (which transition, and why the story wants one). Start it with "Scene change:" for cuts.
- Assemble and show it: `python3 kit/assemble.py storyboard --style <id> --code storyboard.js --title "<Title>" --out storyboard.html`. Look at it yourself first (`node kit/render.mjs storyboard.html --page storyboard.png`, then read the PNG), then publish it as an artifact if you can (otherwise send the file).
- Wait for approval. When the user approves (or after their changes), build the full animation exactly as storyboarded, reusing the storyboard's drawing code.

## WHAT TO BUILD

One self-contained HTML file, from `kit/player.html` via the assembler:
- A 1280×720 canvas, scaled to fit the window with letterboxing, and a small control bar: play/pause, a scrub slider, the current time, a sound on/off toggle, and loop on by default. The template provides all of this.
- Your new `explainer(ctx, W, H_, t)` that tells the user's content in this style, with the length in `DURATION`.
- Your `scoreSound(k)` that schedules the sound effects with the SOUND kit. The player plays it in sync: on play it calls `stopSound = SOUND.live(scoreSound, currentT, { voiceover: false })`, and calls `stopSound()` on pause, on seek and when the sound toggle is turned off.
- The H helper library and the SOUND kit are included unchanged by the assembler; keep the reference's own helper functions where they are useful.
- The template exposes `window.seek = (t) => …`, `window.DURATION` and `window.scoreSound`, so the animation can be rendered frame by frame to video.

`python3 kit/assemble.py player --style <id> --code explainer.js --title "<Title>" --out explainer.html`

To show the user what a style looks like before they choose: `python3 kit/assemble.py reference --style <id> --out preview.html` builds the style's own 15 s reference piece in the player.

## HOW TO STAY IN THE STYLE

- Reuse the reference's rendering techniques, palette, textures, lettering, line quality, arrows, labels, number treatment, transitions and timing feel. Change the story, the text and the things being drawn; do not change the medium.
- Draw every subject accurately for the topic. Don't carry over the reference's props and drawing recipes (its characters, robots, cats and dogs, rings, icons) unless they genuinely fit, and double-check that the science and facts shown in the visuals are right.
- The surface texture and finishing passes are what make the style read as the real medium (paper grain, ink pooling, misregistration, grain, glow, scanlines and so on). Copy those functions from the reference and run them on every frame at the same strength. Don't simplify or skip them to save effort.
- Every frame is a pure function of t: create all randomness from `H.rng(seed)` / `H.makeNoise(seed)` inside the draw (never `Math.random`), so the same t always gives the same frame. Caching static textures across frames is fine.
- It is video, often watched on a phone: at 1280×720 keep headlines ≥ 44px, every label or caption the story depends on ≥ 28px (including small annotations and the corner header), key numbers ≥ 64px, and frame each beat so it fills most of the screen. Keep frames fast (well under 100 ms each if you can).

## STRUCTURE

Structure it like a real explainer, not a title card: a hook that gets out of the way within ~2 s, then beats where something changes every 1–2 s; arrows that draw on to show cause and flow; labels that land on what they label; any full scene change done the medium's own way (see the reference); an emphasis move on the key moment; a short takeaway held ~1 s at the end.

## FLOW BETWEEN BEATS

- Decide beat by beat what the story needs. A new beat does not automatically mean a new scene.
- When the next idea builds on the last, keep it continuous: elements that matter stay on screen and move, grow, re-arrange or transform into the next idea (a label becomes the next heading, a counter grows into a chart, the camera travels to a new part of the same scene, a shape morphs into the next one).
- When the story really moves on (a new topic, a jump in time or place, a before/after contrast, a reveal), a full scene change is the right call. Do it the medium's own way, as the reference does.
- Aim for a mix that fits the content, not a rule: avoid both a hard cut on every beat and forcing everything into one unbroken shot. The reference's own transitions show how this medium changes scene; its scene count is not a template to copy.

## SOUND (no voiceover: a fuller mix)

- Sync is everything: a sound starts on the exact frame its event appears, using the same times as the picture.
- Score the events that land: things popping or stamping on, labels landing, arrows completing, scene transitions, a wrong/right moment, the key number (the biggest hit) and the takeaway landing (a resolving sound).
- Drawing makes its medium's noise while it draws (marker, chalk, pen strokes matched to the draw-on length; typing while text types; chip blips while game dialog prints). Counters tick at most ~12 times a second, slowing as they settle.
- A quiet ambience bed suited to the medium is welcome, and music only if it suits the style (`k.music`, gain 0.6 or less).
- Keep a hierarchy: effects in front, any bed or music clearly underneath, no more than ~3 sounds at once, and small silences so the big hits read. Medium-true palette, not generic swooshes.

## Render to MP4

```bash
node kit/render.mjs explainer.html --stills 1.5,4.2,8.0,12.5 --outdir frames   # look at the busiest moments first
node kit/render.mjs explainer.html explainer.mp4                                # frames from headless Chrome + SOUND.renderOffline
```
The renderer loads the page with `?render=1`, calls `window.seek(i/30)` for every frame, captures the canvas as JPEG (quality 92) into ffmpeg, renders the score with `SOUND.renderOffline(window.scoreSound, DURATION, 48000, { voiceover: false })` and muxes it. About 90 ms per frame, so a 20 s piece takes about a minute. `--start/--end` render a section for a quick check.

## Deliver

Publish the player HTML as an artifact if you can (else send it), and send the MP4 with SendUserFile. One line on what the piece shows; offer one next step (a vertical cut, a different style, a voiceover-friendly mix with `{ voiceover: true }`).
