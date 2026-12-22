# Digital Content Creator

A video editing and content creation brain for Claude. Tell it what you want in plain words. It picks a style that fits, builds the video, adds sound and checks its own work before showing you.

It grows one source at a time. Everything listed here works today.

## What it can do

**[Open the full gallery](GALLERY.md)** for all styles, each with a moving preview or picture, its prompt and credit.

<table>
<tr>
<td width="33%"><img src="showcase/cosmo-pop-live.webp" alt="Cosmo Pop explainer"><br><b>Cosmo Pop.</b> Cartoon space explainer.</td>
<td width="33%"><img src="showcase/sketchbook-bloom-live.webp" alt="Sketchbook Bloom explainer"><br><b>Sketchbook Bloom.</b> Watercolour explainer.</td>
<td width="33%"><img src="showcase/lantern-shadows-live.webp" alt="Lantern Shadows explainer"><br><b>Lantern Shadows.</b> Shadow-puppet explainer.</td>
</tr>
<tr>
<td><img src="showcase/brightline-live.webp" alt="Brightline promo"><br><b>Brightline.</b> Clean promo with data cards.</td>
<td><img src="showcase/close-up-live.webp" alt="Close-Up logo intro"><br><b>Close-Up.</b> Logo intro that pulls back from inside the mark.</td>
<td><img src="showcase/panel-cut-live.webp" alt="Panel Cut logo intro"><br><b>Panel Cut.</b> Logo intro in flat brand colours.</td>
</tr>
<tr>
<td align="center"><img src="showcase/cut-paper-live.webp" width="60%" alt="Cut Paper explainer"><br><b>Cut Paper.</b> Torn-paper story.</td>
<td align="center"><img src="showcase/riso-print-live.webp" width="60%" alt="Riso Print explainer"><br><b>Riso Print.</b> Three-ink print look.</td>
<td align="center"><img src="showcase/math-board-live.webp" width="60%" alt="Math Board explainer"><br><b>Math Board.</b> Formulas that move.</td>
</tr>
<tr>
<td align="center"><img src="showcase/editorial-hero-photo-1.jpg" width="60%" alt="Croissant poster"><br><b>Editorial Hero Photo.</b> One of 30 poster styles.</td>
<td align="center"><img src="showcase/quiet-window-luxury-1.jpg" width="60%" alt="Perfume poster"><br><b>Quiet Window Light.</b> Calm poster for hotels, spas and beauty.</td>
<td align="center"><img src="showcase/kinetic-action-type-1.jpg" width="60%" alt="Dance event poster"><br><b>Action Type.</b> Poster for sport, music and fashion.</td>
</tr>
<tr>
<td align="center"><img src="showcase/set-restaurant-live.webp" width="60%" alt="Seafood restaurant carousel being swiped"><br><b>Restaurant set.</b> A picture that runs across the slides.</td>
<td align="center"><img src="showcase/set-hotel-live.webp" width="60%" alt="Hotel carousel being swiped"><br><b>Hotel set.</b> One of 12 business types.</td>
<td align="center"><img src="showcase/set-event-live.webp" width="60%" alt="Record night carousel being swiped"><br><b>Event set.</b> Loud type for one night.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/set-real-estate-1.jpg" alt="Thumbnail, post and poster for a made-up estate agent"><br><b>Matching set.</b> Thumbnail, post and poster from one brief.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/logo-identity-2.jpg" alt="Logo shown on packaging, a sign, an app icon, a website, a shirt and cards"><br><b>Full Logo Identity.</b> From three ideas to a logo shown in use.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/footage-edit-live.webp" alt="A baker talking to camera with captions"><br><b>Clean Footage Cut.</b> Pauses and slips removed, captions on the exact word.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/brand-system-2.jpg" alt="Brand guidelines pages for a made-up bakery"><br><b>Full Brand System.</b> Logo, fonts and colours built together, with a guidelines PDF.</td>
</tr>
<tr>
<td colspan="3"><img src="showcase/anti-slop-1.jpg" alt="The same bakery advert before and after the anti-slop guide"><br><b>Anti-Slop Check.</b> The same advert before and after.</td>
</tr>
</table>

| You want | Styles | Guide |
|---|---|---|
| Animated explainer | Cosmo Pop, Sketchbook Bloom, Lantern Shadows | [explainer](skills/video-studio/references/explainer.md) |
| Short explainer or story, tall or wide | Cut Paper, Ink Crosshatch, Riso Print, Pencil Sketchbook, Math Board, Pixel Game, Isometric Line | [animate](skills/animate/SKILL.md) |
| Promo with footage, voice and captions | Brightline | [promo video](skills/video-studio/references/promo-video.md) |
| Logo intro with sound | Close-Up, Panel Cut, Draftline, Pop Burst | [logo intro](skills/video-studio/references/logo-intro.md) |
| Logo ideas | Fineline, Solid Geometry, Letter Mark, Crest, Pure Type, Hidden Shape | [logo concepts](skills/video-studio/references/logo-concepts.md) |
| A full logo identity, tested and shown in use | Full Logo Identity | [logo design](skills/logo-design/SKILL.md) |
| Logo, fonts and colours as one brand | Full Brand System | [brand identity](skills/brand-identity/SKILL.md) |
| Real footage cut clean with captions | Clean Footage Cut | [video use](skills/video-use/SKILL.md) |
| Posters and flyers | 30 styles, from Editorial Hero Photo to Torn Horizons, plus 40 for holidays | [poster generator](skills/poster-generator/SKILL.md) |
| Thumbnail, post, poster and carousel that match | 12 business types: restaurant, cafe, hotel, real estate, gym, salon, clinic, shop, school, event, garage, software | [social design](skills/social-design/SKILL.md) |
| Work that does not look AI-made | Anti-Slop Check | [anti-slop](skills/anti-slop/SKILL.md) |

## Install

**Claude Code (terminal):**

```text
/plugin marketplace add AntoJebi7/Digital-Content-Creator
/plugin install digital-content-creator@digital-content-creator
```

**Claude in the browser or the desktop app:** download this repo as a zip (green Code button, Download ZIP), then add it in Claude under Customize, Plugins, Add, Upload plugin.

Then just ask, for example: *"Turn this logo into a 6 second intro in the Panel Cut style, with sound."*

**It needs:** Python 3.10 or newer, Node.js, FFmpeg and Chrome or Chromium. The skill checks for its Python and Node packages and installs what is missing. Video Studio is tested on Windows 11 and Ubuntu 24.04. The other skills are tested on Windows 11 so far.

## Made for your business

Every video starts from the client's own colours, fonts and words. No curvy fonts, no filler text and nothing that looks AI-made. The rules are in [brand and type](docs/brand-and-type.md).

## Sources and credits

Every idea keeps its source. [sources/index.json](sources/index.json) lists each one with everything found in it. The [gallery](GALLERY.md) credits the source under every style.

Bundled fonts are Google Fonts under the SIL Open Font License, with each licence beside its font.

## Rule for this repo

It is public: method, scripts and sample pictures only. No client names, logins or client footage. Nobody else's files unless their licence allows it.
