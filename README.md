# Digital Content Creator

A video editing and content creation brain for Claude. Tell it what you want in plain words. It picks a style that fits, builds the video, adds sound and checks its own work before showing you.

It grows one source at a time. Everything listed here works today.

## What it can do

Every picture below was rendered by this repo. **[Open the full gallery](GALLERY.md)** for all styles, each with its prompt and credit.

<table>
<tr>
<td width="33%"><img src="showcase/cosmo-pop-2.jpg" alt="Cosmo Pop explainer"><br><b>Cosmo Pop.</b> Cartoon space explainer.</td>
<td width="33%"><img src="showcase/sketchbook-bloom-2.jpg" alt="Sketchbook Bloom explainer"><br><b>Sketchbook Bloom.</b> Watercolour explainer.</td>
<td width="33%"><img src="showcase/lantern-shadows-1.jpg" alt="Lantern Shadows explainer"><br><b>Lantern Shadows.</b> Shadow-puppet explainer.</td>
</tr>
<tr>
<td><img src="showcase/brightline-2.jpg" alt="Brightline promo"><br><b>Brightline.</b> Clean promo with data cards.</td>
<td><img src="showcase/gold-reveal-2.jpg" alt="Gold Reveal logo intro"><br><b>Gold Reveal.</b> Cinematic logo intro.</td>
<td><img src="showcase/neon-pulse-2.jpg" alt="Neon Pulse logo intro"><br><b>Neon Pulse.</b> Neon logo intro.</td>
</tr>
</table>

| You want | Styles | Guide |
|---|---|---|
| Animated explainer | Cosmo Pop, Sketchbook Bloom, Lantern Shadows | [explainer](skills/video-studio/references/explainer.md) |
| Promo with footage, voice and captions | Brightline | [promo video](skills/video-studio/references/promo-video.md) |
| Logo intro with sound | Draftline, Neon Pulse, Pop Burst, Gold Reveal | [logo intro](skills/video-studio/references/logo-intro.md) |
| Logo ideas | Fineline, Solid Geometry, Letter Mark, Crest, Pure Type, Hidden Shape | [logo concepts](skills/video-studio/references/logo-concepts.md) |

## Install

**Claude Code (terminal):**

```text
/plugin marketplace add AntoJebi7/Digital-Content-Creator
/plugin install digital-content-creator@digital-content-creator
```

**Claude in the browser or the desktop app:** download this repo as a zip (green Code button, Download ZIP), then add it in Claude under Customize, Plugins, Add, Upload plugin.

Then just ask, for example: *"Turn this logo into a 6 second intro in the Neon Pulse style, with sound."*

**It needs:** Python 3.10 or newer, Node.js, FFmpeg and Chrome or Chromium. The skill checks for its Python and Node packages and installs what is missing. Tested on Windows 11 and Ubuntu 24.04.

## Sources and credits

Every idea keeps its source. [sources/index.json](sources/index.json) lists each one with everything found in it, and the [gallery](GALLERY.md) credits the source under every style.

Bundled fonts are Google Fonts under the SIL Open Font License, with each licence beside its font.

## Rule for this repo

It is public: method, scripts and sample pictures only. No client names, logins or client footage, and no one else's files without a licence that allows it.
