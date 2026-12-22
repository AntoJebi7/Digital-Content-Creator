---
name: screenshot-styles
description: Presents and explains a screenshot in eight designed styles, as a picture or a short moving clip, instead of posting it plain. Use when the user has a screenshot of an app, website, dashboard, chat or result and wants a post, ad, carousel slide, store picture or promo shot from it.
---

# Present a screenshot, do not just post it

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

White by default. Use other colours when the brand or the user asks.

A bare screenshot asks the viewer to find the point. Each style here finds it for them.

| Style | What it does | Best for |
|---|---|---|
| `tour` | Dims everything except one part, with a large number and one sentence, then moves on | Explaining a new screen |
| `lens` | A big magnifying glass travels over a softened screen | Small details, dashboards |
| `lift` | The screen lies at an angle and its parts rise off it, each with a name | Launch posts, feature overview |
| `crop` | One detail, huge, running off the edge beside one short line | Ads and store pictures |
| `spec` | A drawing sheet with outlines and notes in the margin | Technical buyers, help pages |
| `mosaic` | Everything turns into colour blocks except the part that matters | Private data, one clear point |
| `deck` | Several screens stand in a row and step forward one by one | A process, many features |
| `compare` | A bar crosses once from the old screen to the new one | Redesigns, before and after |

See all of them moving in the [gallery](../../GALLERY.md).

## Make one

1. Take a sharp screenshot. [screen-capture](../screen-capture/SKILL.md) can save where each part sits. For a picture from the user, look at it and measure the parts in picture pixels.
2. Write two to four parts. Title: two to four words. Text: one sentence with the benefit, not a description of the button.
3. Render a still, look at it, then render the clip.

```json
{"image": "ready.png", "headline": "Booking on one page",
 "brand": {"ground": "#FFFFFF", "ink": "#17142B", "accent": "#E8461F"},
 "parts": [{"title": "Only free days", "text": "Green days come straight from your own calendar.", "box": [510, 170, 1240, 760]}]}
```

```bash
python scripts/present.py job.json --style tour --format 4:5 --still-only
python scripts/present.py job.json --style tour --format 9:16
```

`deck` needs `"images"` and can take `"names"`. `compare` needs `"before"` and `"after"`. `--format` takes any ratio or exact pixels such as `1242x2688`. Needs FFmpeg and `pip install numpy skia-python fonttools brotli`.

## Choose well

- One picture says one thing. Three points are three slides or a `tour`.
- Use the brand's own colours from `brand/brand.json`. A purple gradient behind a floating phone is the look everyone already has.
- Match the style to the viewer: `crop` for a fast feed, `spec` for engineers, `tour` for new users.
- For a carousel, use a different part per slide in one style. Not a different style per slide.
- Never change what the screen says. Do not draw features that do not exist.
- `mosaic` hides what is outside the box. Still check the box itself for private details.
- App stores have their own rules on size and on what may be shown. Check the current page before uploading.

Links to the guides behind this: [promo research](../../docs/promo-research.md).
