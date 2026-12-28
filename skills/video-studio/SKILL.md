---
name: video-studio
description: Creates logo concept boards, animated logo intro videos, animated explainer videos and template-based promo videos (real footage, data cards, line icons and a voiceover), each in a choice of named styles, with synced sound and MP4 output. Use when the user asks for logo ideas or logo concepts, a logo intro, logo reveal or logo animation, an intro video from a logo image, an animated explainer, motion-graphics explainer or explainer video on any topic, a promo, brand, company, agency, product or real estate video, an ad or social video with footage and a voiceover, or names any style listed in this skill.
---

# Video Studio

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

**Is the wish unclear or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

Four things, each in named styles. Every path below is relative to this skill's base directory.

| Make | Styles | Workflow |
|---|---|---|
| **Logo concepts**: a numbered board of logo options, plus each as PNG + editable SVG | Fineline · Solid Geometry · Letter Mark · Crest · Pure Type · Hidden Shape | `references/logo-concepts.md` |
| **Logo intro video**: a 5–8 s reveal of a logo (from an image, or a concept made here) | Draftline · Panel Cut · Pop Burst · Close-Up | `references/logo-intro.md` |
| **Animated explainer**: a 12–30 s explainer about the user's topic, storyboard first | Cosmo Pop · Sketchbook Bloom · Lantern Shadows · Halftone Collage · Pen Plot · Red Type · Signal HUD | `references/explainer.md` |
| **Promo video**: a 15 to 90 s template-based promo with real footage and photos, data cards, line icons, a voiceover and captions | Brightline | `references/promo-video.md` |

## Step 1: Ask what to create

Unless the request already settles it, ask with ONE AskUserQuestion card before doing anything else (no AskUserQuestion available: ask in plain text):

- **What to create:** Logo concepts / Logo intro video / Animated explainer / Promo video.
- **Which style:** the styles for that choice, one line each (from the tables below), first option marked (Recommended) when one clearly fits. Offer "Mix of styles" for logo concepts (the default board shows one concept per style).
- Add the mode's own first question to the same card (logo intro: which concept on a board, and format; explainer: the first three styles are drawn at 16:9 1280×720, the last four at 9:16 1080×1920. Another size means laying the scene out again).
- **Promo video always asks, on the same card or a second one, whatever the request has not already settled:** duration (15 s / 30 s / 60 s / 90 s), ratio (16:9 landscape / 9:16 vertical / 1:1 square), style, voiceover (With voiceover (Recommended) / Without voiceover: music and captions only) and its language (English (Recommended) / another language, typed). Default to a voiceover in English when the user does not choose.

Then ask in plain text for what the card cannot hold: the brand name and tagline (logo concepts), the logo image (logo intro, if none is attached), the topic or script (explainer: if the user has not given it, ask before building anything), or the brand material (promo: brand name, logo, colours, fonts, facts, contact details and any photos or footage; a brand kit or website covers most of it). If the user is away, take the most reasonable reading, state it at the top of the work, and carry on.

## Step 2: Follow the workflow file for that mode

Read the whole workflow file before starting. It says which files to read, what to build, how to check it and how to deliver.

## Style catalogue

**Logo concept styles** (how a mark is designed):

| Style | One line |
|---|---|
| Fineline | Single-weight outline marks, open line ends, architectural and calm |
| Solid Geometry | Bold flat shapes (squares, quarter-circles, triangles) composed into a mark |
| Letter Mark | A monogram built from the brand's initial(s) as geometric pieces |
| Crest | A badge or seal: ring + emblem, classic serif type |
| Pure Type | Wordmark only, carefully spaced, one accent shape or colour |
| Hidden Shape | A negative-space idea: a second shape hidden inside the first |

**Logo intro styles** (how a logo is revealed; each has its own sound palette):

| Style | One line |
|---|---|
| Draftline | Light drafting grid, pen-drawn strokes, letters rise from a baseline, cool light sweep |
| Panel Cut | Flat panels in the brand's colours with close crops of the logo, cut on a beat, then one clean lock-up |
| Pop Burst | Bright tint, shapes pop with overshoot and confetti bursts, bouncy letters, clap + chord |
| Close-Up | Starts inside the logo on one flat brand colour, pulls back in one move, the name slides out, the ground turns over |

**Explainer styles** (each folder in `styles/` holds the style card, reference code and font list):

| Style | One line |
|---|---|
| Cosmo Pop (`cosmo-pop`) | Flat cartoon space look: navy-violet gradients, glowing planets, cute round characters, big rounded numbers |
| Sketchbook Bloom (`sketchbook-bloom`) | Watercolour on a long sketchbook sheet: pooled washes, blooms, pencil lines, brush lettering |
| Lantern Shadows (`lantern-shadows`) | Shadow-puppet stage: black cut-out puppets on rods against a lamp-lit amber cloth, punched-paper labels |
| Halftone Collage (`halftone-collage`) | Black dot-printed cut-outs with a paper edge on two flat colours, placed like stop motion. Vertical 9:16 |
| Pen Plot (`pen-plot`) | A drawing machine inks one object on grid paper, then red ink shows how it works. Vertical 9:16 |
| Red Type (`red-type`) | Heavy white words on red cards with real depth, each landing on the spoken word. Vertical 9:16 |
| Signal HUD (`signal-hud`) | Orange and near black by turns, one huge word at a time, corner marks and a running time code. Vertical 9:16 |

**Promo video styles** (category "Promo video"; a folder in `styles/` holding the template engine, style card and fonts):

| Style | One line |
|---|---|
| Brightline (`brightline`) | Modern white template system: real footage in panels and tiles, white cards with soft shadows, one accent colour, tight bold titles, line icons drawn on, counters, charts, maps and step tracks, a brand badge and an end card. Takes a brand's own fonts and colours |

## Rules that apply to every mode

- **Fonts are Google Fonts only, from consistent sources.** Explainer fonts are bundled in `kit/fonts/` and embedded into every HTML by `kit/assemble.py`. Logo fonts resolve through `logo/logo_intro.py`: installed Google fonts first, otherwise the Fontsource npm mirror of Google Fonts, cached. Never fall back to a system font silently: if a font fails to load, fix it.
- **Examples are generic.** The bundled examples use "BRAND NAME" / "YOUR TAGLINE HERE". Never put a real client's name or logo into this skill's files.
- **Check before the full render.** Render key frames at full size and look at them, compare logos side by side with the source image, then render once.
- **Every frame is a pure function of t** (seeded randomness only), so re-renders match exactly.
- **Copy rules for every on-screen line, script and caption:** no comma before "and", no em or en dashes (use commas, "to" or a new sentence), no faded or low-contrast text, even margins on one grid.
- **Deliver** MP4s and images with SendUserFile; publish storyboards, players and boards as artifacts when an Artifact tool exists. Read its pages guide before the first publish.

## Setup check (run once per session, install only what is missing)

Commands in this skill say `python3`. On Windows use `python` when `python3` is missing.

```bash
PY=$(python3 -c "" 2>/dev/null && echo python3 || echo python)
$PY -c "import skia, uharfbuzz, fontTools, svg.path, scipy, potrace" 2>/dev/null || \
  $PY -m pip install -q skia-python uharfbuzz fonttools brotli svg.path scipy potracer pillow   # add --break-system-packages if pip refuses
ffmpeg -version | head -1; node --version
(npm ls -g playwright || npm ls -g puppeteer) >/dev/null 2>&1 || npm i -g playwright
```
Every still and film ends with a fit check for cut-off, overlapping or covered words. Fix what it lists. See [safe-areas.md](references/safe-areas.md).

Interfaces that are used on screen (buttons, forms, menus, charts, pages that flow into each other) are built with `kit/ui` and rendered with the same `kit/render.mjs`. The guide is [ui-motion](../promo-video/references/ui-motion.md).

Chrome or Chromium must exist for explainer renders (`kit/render.mjs` looks in the usual places and `$CHROME_PATH`).

## Adding a style later

- **Promo video style:** copy `styles/brightline/` to a new folder with a new id and name, change the type, look, palette and templates, keep the scene machinery (transitions, clip clock, badge), fetch its fonts with `scripts/fetch_fonts.py NEW-ID`, document its templates in its `style.md` and add a catalogue row with category "Promo video".
- **Explainer style from a long style prompt:** `python3 scripts/add_style.py PROMPT.txt --id NEW-ID --name "New Name" --family "Short family"`. It checks that the prompt's helper library and sound kit match `kit/`, stores the style card and reference code under the new name, and fetches the fonts. Then add a row to the catalogue above. Always give the style a new name of its own; do not reuse the name in the prompt.
- **Logo intro style:** add a preset to `INTRO_STYLES` in `logo/logo_intro.py` and a matching branch in `logo/logo_audio.py`, then add a catalogue row.
- **Logo concept style:** add a section to `references/logo-concepts.md` and a generic example config in `logo/examples/concepts/`.
- Repackage the plugin after any change (the installed copy is read-only).
