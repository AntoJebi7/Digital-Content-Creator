# Brightline

Category: **Promo video**. A modern white template system for brand, agency, product and real estate promos.

## Look

- White pages and white cards on footage; light grey (`surface`) for alternate pages. White theme by default.
- One accent colour (`palette.accent`), used for the kicker, the short bar under titles, progress lines, the main
  button and one highlighted item. A partner company's colours appear only in its own `partner` scene.
- Titles: the heading font at a heavy weight with tight tracking (Inter 800 by default; a brand font such as Outfit
  500 also works: set `type`). Body and labels in the body font. Clean modern sans serifs only.
- Cards: radius 6 to 8, a soft two-layer shadow, never side borders, outlines as decoration or heavy frames.
- Text is always dark on light (`ink`, `text`, `mute` are all dark): no faded or grey-on-grey text.
- Everything sits on a 72 px margin grid; equal gaps between siblings; bottoms of neighbouring cards align.
- Icons: small line icons (24 px grid, 1.6 stroke, Lucide manner), drawn on as they appear. Use them sparingly: a step
  track, a fact list, an address row. Built in: `wallet badgeCheck home filePen search key mapPin phone globe hardHat
  calendar heart check building eho` (`eho` is the Equal Housing Opportunity house). Add more to `ICON_D` as 24 px SVG
  path strings.
- Motion: words rise out of line masks, panels and tiles open from an edge, cards rise and settle, chips pop with a
  little overshoot, counters slow as they settle, content lifts away before each wipe. Transitions: `wipe` (accent
  hairline), `push`, `rise`, `fade`.
- Sound: a synthesized pad and pulse bed (`music`), soft UI effects per template, whooshes on transitions.

## CONFIG

```js
type:    { head: 'Inter', body: 'Inter', titleWeight: 800, lightWeight: 500, titleTrack: -0.032 },
look:    { kickerDot: true },            // false: plain kicker text (no dot)
brand:   { name, wordmark, sub, est, tagline, logo /* MEDIA name or null */, lanes: [..], phone, web, legal, fair, note },
palette: { bg, bg2, surface, surface2, ink, ink2, text, mute, line, track, accent, accentSoft, accentTint, tint, bench, ok, dot,
           partnerInk, partnerAccent, partnerTint },
music:   { bpm, gain, intro: [chords], body: [chords], outro: [chords] },
cues: [0, ...], end: 60, voOffset: 0, voName: 'voiceover',
scenes: [ { template, in /* wipe | push | rise | fade */, ...fields }, ... ],
```

Every media slot is `{ clip, clipIn, rate, photo, vkb }`: the clip (a MEDIA video name) plays from `clipIn` seconds,
`photo` stands in until it loads, `vkb` re-frames a clip `{ z: [from, to], f: [[x, y], [x, y]] }`. Photos take
`kb` (Ken Burns, same shape). A missing slot draws a labelled placeholder.

The brand badge (logo or mark plus name) shows from the end of the `brand` or `brandLogo` scene until the closing
`end` or `cta` scene.

## Templates

Fields marked * are required.

| Template | What it shows | Fields |
|---|---|---|
| `hook` | Footage fills the frame, then a white panel slides in with the title | slot*, `kicker`, `lines`* (2 to 3) |
| `brand` | Placeholder mark draws on, wordmark tracks in, sub line, tagline | uses `brand` |
| `brandLogo` | The logo image settles, accent bar, tagline, a row of service lanes | uses `brand` (`logo`, `tagline`, `lanes`) |
| `mosaic` | Title left, three media tiles opening in turn with label chips | `kicker`, `lines`*, `sub` (lines), `tiles`* (3 slots with `label`, `f` focal point) |
| `steps` | Title and a clip panel above a step track; the accent line lights each step | slot*, `kicker`, `lines`*, `steps`* ([icon, label] x 4 to 6) |
| `valueCard` | Footage with a white card: mini map of nearby points, an address field typing, a button | slot*, `kicker`, `title`*, `field`, `button`, `mapLabel` |
| `build` | Footage, then a white seam sweeps to a second clip (before and after); lower-third card with an icon | slot*, `alt`* (slot), `reveal` (s), `kicker`, `lines`*, `sub`, `icon` |
| `areas` | A photo band, a counter, chips for each area; the office area in the accent; spoken names pulse | slot*, `kicker`, `count`*, `label` (2 lines), `areas`*, `office`, `legend`, `spoken` ({ name: seconds into the scene }) |
| `partner` | A sister company in its own colours: its logo, title, pill chips, a photo panel, its note | slot*, `logo`, `kicker`, `lines`*, `sub`, `chips`, `note`, `colors` ({ ink, accent, tint }) |
| `profile` | A 4:5 headshot opening on an offset block; name, role and facts with icons | `photo`*, `kicker`, `name`*, `role`, `facts` ([icon, text] x 2 to 3) |
| `office` | Title, address and phone rows with icons; a quiet street map draws on and a pin drops | `kicker`, `lines`*, `address` (2 lines), `mapLabel`, `pinLabel`; phone from `brand` |
| `end` | Logo, call to action, call button, website, divider, legal line, fair housing, note | `title`*; the rest from `brand` |
| `lowerThird` | People footage with a floating card and chips | slot*, `kicker`, `title`*, `sub`, `chips` |
| `statChart` | A big counter and a bar chart card with a computed growth badge | `kicker`, `counterSub`, `chartTitle`, `series`* ([[label, value]]), `note` |
| `compare` | Two track bars (ours vs a benchmark), a computed "faster" badge, a clip panel | slot*, `kicker`, `lines`*, `unit`, `rows`* ([{ label, value, ours }]), `caption`, `note` |
| `heroStat` | Emotional footage with two stat cards; the main number counts up and lands | slot*, `main`* ({ kicker, prefix, value, suffix, label }), `side` ({ kicker, from, value, decimals, suffix, label }) |
| `cards` | Three listing cards with clip thumbnails and status pills | `kicker`, `title`*, `cards`* (3 slots with price, beds, baths, sqft, tag) |
| `cta` | Headshot in a drawn ring, headline, a call button with a light sweep, the mark lockup | `photo`, `kicker`, `lines`*, `sub`, `caption`, `button`, `web` |

The reference (`reference.js`) runs the 30 s real estate example (`promo/examples/real-estate/`) through `hook`,
`brand`, `lowerThird`, `statChart`, `compare`, `heroStat`, `cards` and `cta`. A 60 s brand promo usually runs
`hook`, `brandLogo`, `mosaic`, `steps`, `valueCard`, `build`, `areas`, `partner`, `profile`, `office`, `end`.

## Making a brand's version

Copy the folder under a new id, set `type` to the brand's fonts (and list them in `style.json`), the palette to its
colours (one accent), `brand` to its details, `look.kickerDot` to taste, then write the scene list. Data templates
only show figures the brand has approved; anything else is labelled "Sample data".
