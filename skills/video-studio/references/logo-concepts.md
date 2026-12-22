# Logo concepts workflow

Output: a numbered concept board (PNG), and each concept as a transparent PNG and an outlined, editable SVG. Every concept is a logo config, so the one the user picks can go straight into a logo intro (`references/logo-intro.md`) with no re-tracing.

## 1. Brief

Have, or ask for, in one go: brand name, optional tagline, what the business does (one line), audience or feel (e.g. trustworthy, playful, premium), colours to use or avoid, and the style(s) from Step 1. Default board: 6 concepts, one per concept style. If the user picked one style, make 6 variations within it (different ideas, not recolours). Up to 12 concepts on one board.

## 2. Design each concept on paper first (in your head, then as numbers)

For each concept, decide the idea in one sentence before drawing ("two nested peaks = growth and shelter"). A good mark:
- reads at 32 px and in one colour; no thin details under 2% of the mark size;
- has one idea, built from few shapes with consistent stroke weights, radii and gaps;
- sits on a simple grid (use a 1000-unit design space; marks about 300–400 units across, centred near x = 500);
- relates to what the business does without being literal clip-art;
- pairs with type from Google Fonts that fits the feel.

Draw every subject accurately (a house has a believable roofline; an initial is the correct letter).

### Concept styles

**Fineline**: single-weight outline strokes (width ≈ 4% of mark height), mitred corners, butt ends; lines stop where a front shape would hide them (overlap by occlusion, not crossings). Type: Montserrat 600 / 400, or Urbanist, Outfit. Intro fit: Draftline, Neon Pulse.

**Solid Geometry**: 2–5 filled primitives (square, circle, quarter-circle, triangle, bar) on a tight grid with equal gaps, two colours max plus neutral. Type: Poppins 700 / 500, Sora, Lexend. Intro fit: Pop Burst.

**Letter Mark**: the initial(s) built from geometric parts (bars, diagonals, arcs, counters as negative space); one part in the accent colour. Type: Raleway 700, Josefin Sans, Red Hat Display. Intro fit: Draftline, Gold Reveal.

**Crest**: outer ring (stroke) + inner emblem (fill, often with negative-space cut-outs using `fill_rule: evenodd`); symmetrical; classic proportions. Type: Cinzel 700 / 400, Cormorant Garamond, Playfair Display. Intro fit: Gold Reveal.

**Pure Type**: the name is the logo: choose weight and tracking deliberately, then add exactly one accent (a bar, a dot, a cut, a colour change in one letter). Type: Montserrat 800, Archivo Black, DM Serif Display, Space Grotesk. Intro fit: Draftline, Pop Burst.

**Hidden Shape**: one solid shape with a second meaning cut into it (an arrow, a leaf, a letter) via `fill_rule: evenodd`; the hidden shape must be obvious once seen. Type: Poppins 600 / 400, Manrope, Plus Jakarta Sans. Intro fit: Neon Pulse, Pop Burst.

Colour: start from the user's colours; otherwise one deep neutral (navy, ink, forest, oxblood) + one accent. Check contrast on white.

## 3. Write the configs

One JSON file per concept, schema in the header of `logo/logo_intro.py`. Copy the closest example from `logo/examples/concepts/` (01-fineline … 06-hidden-shape) and change it; they also carry intro timings, so each concept is intro-ready. Text lines: set `cap_height`, `baseline` and `width` (the ink width the line should span); the renderer solves tracking. It warns if a line gets squeezed: then widen `width`. Set `"style"` to the concept's best-fit intro style.

Board file: `{"title": "Brand · logo concepts", "concepts": [{"label": "Fineline", "config": "01-fineline.json"}, ...]}`. Labels use the concept style name, or a short idea name when all concepts share one style.

## 4. Render, look, fix

```bash
python3 logo/logo_board.py board.json OUTDIR --cols 3      # board.png + NN-label.png + NN-label.svg
```
Open board.png and look at every tile: balance between mark and type, nothing touching, spacing even, labels right. Fix the configs and re-render until it is clean. Also look at one SVG in a browser-free way (count paths, check width/height) to be sure the export worked.

## 5. Deliver

Send board.png with SendUserFile (display render), then the PNG/SVG files as attachments. One line on each concept's idea. Offer the next step: "Pick one and I'll make its intro video in <best-fit intro style>."

If the user wants photographic, painterly or mascot-illustration logos that geometry cannot express, say so and offer an image model through a connected tool (for example Figma's image generation, when connected). Concepts made that way are rasters: for an intro, trace them with `logo/trace_mask.py`.
