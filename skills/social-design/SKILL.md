---
name: social-design
description: Design thumbnails, social posts, posters and swipe carousels for any business, as one matching set built from its colours, font and one strong picture. Use when someone asks for a YouTube thumbnail, an Instagram post, a flyer, a poster, a carousel or a set of social pictures. Works without paid image tools.
---

# Social design: thumbnail, post, poster and carousel

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

**Not sure what the user means, or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

One brief makes four matching pieces. Each one has a single picture, a short headline in a real display font and the client's colours. Nothing here needs image credits.

| Piece | Size | Use |
|---|---|---|
| Thumbnail | 1280 x 720, saved at 3840 x 2160 | YouTube, video covers |
| Post | 1080 x 1350 | Instagram and Facebook feed |
| Poster | 1080 x 1440 | Print, WhatsApp, stories with margins |
| Carousel | 4 slides, 1080 x 1350 each | Instagram and LinkedIn swipe posts |

## 1. Ask once, together
1. What is the business and what should people do next: visit, book, buy, call or save the post?
2. What is the one true fact worth saying? A date, a price, a habit, an odd detail. Never invent reviews, numbers or awards.
3. Colours, logo and font. If there is a brand kit, use it.
4. Do they have a good photo? A real photo beats a drawing for food, rooms, people and homes.
5. Which pieces and which languages?

## 2. Choose
| Business | Picture that works | Font mood | Say this | Avoid |
|---|---|---|---|---|
| Restaurant, cafe | One dish or cup, close and from above | Warm serif or round-shouldered sans | What is fresh, when you open | A table full of dishes |
| Hotel, resort | The view a guest gets | Tall light serif | The view, the room, book direct | Stock couples, "luxury" as a word |
| Real estate | The front of the house in daylight | Plain sturdy sans | Rooms, street, viewing time | Ten small photos |
| Gym, sport | One piece of kit, very large | Heavy condensed caps | Time needed, start date | Before and after bodies |
| Salon, beauty, spa | Texture: hair, cream, cloth | High-contrast serif | The result and how to keep it | Face swaps, false results |
| Clinic, dentist | One friendly object, no pain | Clear sans | What happens first, the price | Needles, medical promises |
| Shop | The product alone | Serif with character | What is new, how many, when | Fake countdowns |
| School, tutor | The subject itself | Open sans | Age, day, one skill learned | Graduation caps, light bulbs |
| Event | One icon of the night | Loud poster caps | Date, place, one reason to come | Long line-ups in small type |
| Garage, trades | The part being fixed | Wide heavy sans | How long, where, no booking | Clip-art spanners |
| Software | One screen or one action | Clean geometric sans | What it saves, in one step | Purple glow, floating dashboards |

## 3. Build
Copy one entry from `examples/twelve-businesses.json`, change the words, colours, font and picture, then:

```bash
cd skills/social-design
node kit/render.mjs my-brief.json out/            # all four pieces
node kit/render.mjs my-brief.json out/ --only thumb,post
```

Each picture is measured as it is made. A line starting with `FIT` means words are cut, overlap, cross two slides or sit under the time label of a thumbnail. Fix it before showing anything. See [safe-areas.md](../video-studio/references/safe-areas.md).

- `art` is one of the drawn pictures: tin, cup, arch, house, plate, hair, tooth, pots, maths, record, wheel, month. `photo` uses the client's own picture instead: give its path.
- `p` holds the colours: `bg` ground, `ink` text, `a`, `b`, `c` for the picture and `paper` for the lightest tone.
- `font` is a family from `fonts/` and its weight. Add a client font to `fonts/` with its licence.
- The renderer prints a warning when a headline gets too small, a thumbnail has more than four words or text is hard to read on its ground. Fix every warning.
- New subject? Add one drawing function to `kit/art.js`: flat shapes, five colours, one clear outline, readable at 160 pixels wide.

## 4. Rules for each piece
**Thumbnail:** at most four words. The video title says the rest, so never repeat it. One thing to look at. Check it at 168 x 94 pixels. Keep the bottom-right corner empty, because the video length sits there.

**Post:** headline first, one supporting line, name and place at the bottom.

**Poster:** readable from three metres. Date, place and one action are enough.

**Carousel:** the cover has at most eight words. Slide two must also work alone, because Instagram may show it second time round. One idea per slide and at most 30 words. The picture runs across the edge so people want to swipe. The last slide asks for one thing only. No slide numbers and no progress bars.

Ways of working, partly from Michael Ly's [carousel guide](https://milleemd.com/guides/instagram-carousel-system/):
- Write the words of all slides first and let the user agree. Then design.
- One ground, one ink and one accent colour for the whole set.
- From a video: one claim per slide, the strongest sentence as the cover, stills only where they prove something.
- "Slide 3, break the line after got": change only that slide and keep the file names, because phones sort by name.
- Look at the cover at 146 px wide, about the size in a profile grid. All slides at once: `ffmpeg -i slide-%02d.png -vf "scale=146:-1,tile=4x1" -frames:v 1 grid.png`, with the number of slides in place of 4.

**Every piece:** follow [brand and type](../../docs/brand-and-type.md) and the [anti-slop check](../anti-slop/SKILL.md). No curvy fonts, no long dashes, no comma before "and".

## 5. Check before showing
1. Open every picture and look. Is anything cut off, touching or too small?
2. Shrink it to phone size. Is the headline still clear?
3. Compare with the brief: names, dates, prices and spelling.
4. Put this client's last three pieces side by side. If they look the same, change the picture or the crop.

## Want a photo-real picture?
Use [poster generator](../poster-generator/SKILL.md) for the picture, then set the words here so the spelling is exact.
