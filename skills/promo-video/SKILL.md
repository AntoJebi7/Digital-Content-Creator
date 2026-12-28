---
name: promo-video
description: Turns screen recordings, screenshots, clips or plain facts into a finished promo or product demo video with planned camera moves, angles, captions, sound and brand colours in any size. White, clean product films by default, other looks on request. Use when the user wants a promo, launch video, product demo, app ad or feature clip.
---

# Promo videos from recordings and screenshots

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

**Is the wish unclear or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

**Start white.** Unless the user or the brand asks for something else, use a white ground, one accent colour and the real product. Everything runs on this repo and Claude Code. No After Effects, Remotion or paid editor.

## The order of work

1. **Brand.** Given a link or files, run [brand-from-link](../brand-from-link/SKILL.md).
2. **Material.** No recordings yet? Use [screen-capture](../screen-capture/SKILL.md). Already have files? Put them in `inbox/` and run its `project.py sort`. Only screenshots? Rebuild the ones that must move with [screen-rebuild](../screen-rebuild/SKILL.md).
3. **Ask once:** what it does in one sentence, who watches, the one thing to show, where it goes (this sets size and length), look, voice or captions only, the last line. Show two or three styles from the [gallery](../../GALLERY.md).
4. **Shot list.** Write one sentence per shot. Get a yes before rendering.
5. **Stills, then video, then check.**

```bash
python ../screen-capture/scripts/project.py draft PROJECT      # first scene order
python scripts/polish.py PROJECT --style angle --stills 1,4,8  # look first
python scripts/polish.py PROJECT --style angle --format 9:16
```

For the six white films, fill in a job file and name the style:

```bash
node scripts/white.mjs JOB.json --style keynote --stills 0,2,4,6   # look first
node scripts/white.mjs JOB.json --style keynote --format 9:16
```

`white.mjs` needs Node, FFmpeg, Chrome and `npm i -g playwright`. `polish.py` needs FFmpeg and `pip install numpy skia-python fonttools brotli`. A 10 to 18 second film takes about a minute.

## Six white films, from screenshots and words

| Style | What happens | Best for |
|---|---|---|
| `keynote` | One object in the middle changes shape into the next, a short line above it, one large number | Launches, new features |
| `bento` | A tidy wall of tiles builds itself, the camera enters one and comes back out | Showing range in one shot |
| `board` | Named pointers pick up cards and drop them, the camera follows the work | Team, task and planning tools |
| `chat` | Messages stack up, then turn into the finished result | Messaging, support, team tools |
| `flow` | One shape from start to end: typed words become the answer, the answer becomes a tick | AI products, search, one clear action |
| `laptop` | A plain laptop opens and the camera goes into its screen | Websites, web apps, dashboards |

Copy [white-slotted.json](examples/white-slotted.json) (screens, parts, number, prompt) or [white-team.json](examples/white-team.json) (board, chat) and replace the content. `box` is the part of the screenshot to show: left, top, width, height in its own pixels. Put stars around the one word that takes the accent colour.

Simplify what is on screen. Show the three or four things that matter and not the whole menu. Use real screenshots when they read well at that size. No screenshot of a known app? Use [app-screens](../app-screens/SKILL.md). To explain one screenshot use [screenshot-styles](../screenshot-styles/SKILL.md).

## Sleek UI motion, the fast one

No cuts: a cursor becomes a box, the box a button, the button a card, the card the logo, with edge light, real depth and motion blur. For launches and app ads that should feel quick. Read [sleek-ui](references/sleek-ui.md) and start from the sample in [sleek](sleek/film.js). It works in any size.

## Living Interface, the one that is used

Somebody uses the product: fills in a form, drags a card, opens a page. Every button has all its states, pages flow into each other and the pointer moves like a hand. Read [ui-motion](references/ui-motion.md) and copy one of nine films in [examples/ui-motion](examples/ui-motion). For real products show only what they can do.

## Four looks for recordings

| Style | What you see | Best for |
|---|---|---|
| `window` | The app in a clean frame, camera gliding to each action, words below | Tutorials, help pages, feature clips |
| `angle` | The screen lies tilted in space, turns slowly and blurs at the far edge | Launches, software, premium feel |
| `split` | Very large words on one side, the screen running off the other | Ads, sound-off feeds, one benefit per shot |
| `dive` | The app is seen inside the title's letters, then the camera flies through them | Openings, teasers |

Pick by the job. Do not use the same one twice in a row for one client. For logos, paper, pixel, 3D and other full styles see [video-studio](../video-studio/SKILL.md) and [animate](../animate/SKILL.md).

## Any size

`--format` takes any ratio or exact pixels, up to 4 to 1 either way: `16:9`, `9:16`, `1:1`, `4:5`, `21:9`, `2:3`, `1200x628`, `1080x1920`. Each size gets its own layout. It is never one video with the sides cut off.

| Where | Size | Length |
|---|---|---|
| Reels, Shorts, TikTok, Status | `9:16` | 10 to 30 s |
| Instagram and Facebook feed | `4:5` | 10 to 30 s |
| YouTube, website | `16:9` | 30 to 90 s |
| LinkedIn, X | `1:1` or `16:9` | 15 to 45 s |
| Link ads | `1200x628` | 6 to 15 s |
| Website banner | `21:9` | 6 to 12 s, loops |

## Story

**Problem** (3 to 8 s) **> the moment it is solved > proof > next step.** Show one task, not a tour. By second five a person with the sound off must know what it is. Demos and launch films open with a logo intro of 1 to 2.5 seconds that moves at once, then go straight to the problem. Feed adverts skip it and open on a finished picture. Never show a typo, an error or a failure, not even one the product fixes.

## Calm cut or fast cut

| | Guided demo | Fast cut |
|---|---|---|
| Length | 90 to 120 s | 45 to 75 s |
| Picture | The product stays in view and works from start to end | Full-frame words, close-ups and objects. The product appears where it proves something |
| Scene | As long as its sentence | 1 to 3 s |
| Change of scene | Panel changes shape beside the product | Hard cut, circle or push with a new ground colour, on the beat |
| Voice | 165 to 185 words a minute | 180 to 200 words a minute, short lines, one small reaction |
| Music | Steady beat, drop at the turning point | Drop every 4 to 8 bars, one full stop before the biggest moment |

Write the fast cut as a new film. Speeding up the slow one only makes it hard to follow. Plan it in bars: put the largest word, the reveal and the final button exactly on a drop.

**Sound for both.** Make the track with [make_beat.py](../sound-and-assets/scripts/make_beat.py) from the same plan, then lay the voice with [voice_mix.py](../sound-and-assets/scripts/voice_mix.py).

## Camera moves

For close-ups on typing, taps and dashboards from a screenshot or recording, the quickest way is `my-screen` in [app-screens](../app-screens/references/camera.md).

Name the move for every shot in the shot list. One kind of move leads the video and the others support it.

| Move | How it goes | Use it to |
|---|---|---|
| Push | Moves in to 1.3 to 2.4 times, arrives just before the click and holds until the result shows | Point at one control |
| Pull back | Starts on a detail, opens to the whole screen in about 1.2 s | Reveal what it was part of |
| Track | Slides beside a list or a form at one distance | Follow a process |
| Slow turn | Screen tilted 12 to 34 degrees, turning a little all the way through | Give depth to a still screen |
| Crane | Rises from the lower edge to look down | Open or close a launch film |
| Low glide | Skims close to the surface with the far edge blurred | Texture and pace |
| Fly through | Goes through a letter, a logo or a button into the next scene | Change scene |
| Lift | One part rises off the screen while the rest dims | Name a feature |
| Wall | One screen, then dozens as the camera backs away | Show how much there is |
| Match | The same shape stays in the same place across a cut | Join two scenes with no effect |

**Timing.** Moves 0.3 to 0.8 s. Reading pauses 1 to 2.5 s. Something moves with meaning every 2 to 3 s and a new idea gets 4 s or more ([pace](../film-craft/references/pace.md)). Action, response, result, short hold.

**Do not** move and turn quickly at once, zoom in and straight back out, let the camera drift for no reason, or tilt text people need to read by more than about 35 degrees.

## Scene file

`edit.json` holds the order. `brand/brand.json` holds the colours.

```json
{"style": "split", "formats": ["16:9", "9:16"], "scenes": [
  {"type": "title", "text": "Book a call without the emails", "seconds": 1.8},
  {"type": "recording", "file": "raw/recordings/01-book-a-call.mp4"},
  {"type": "shot", "file": "raw/screenshots/02-booked.png", "text": "Done in four taps", "seconds": 2},
  {"type": "end", "text": "Slotted", "link": "slotted.example", "seconds": 2.4}]}
```

Captions, zooms and the pointer come from the recording plan. A plain video from a phone or another recorder works too, without the drawn pointer.

**Sound.** Clicks, keys and transitions are made by the script, so there is nothing to license. Add `audio/voice.*` or `audio/music.*`. Music drops under the voice and the mix is set to -14 LUFS.

## Motion that feels expensive

- Things change shape or slide. They do not fade into each other.
- Words rise out of their own baseline, one after the other, 0.05 s apart.
- One movement at a time carries the meaning. Everything else waits.
- Large things arrive in 0.5 to 0.7 s and settle softly. Buttons react in 0.05 to 0.15 s. Leaving is faster than arriving.
- Hold a result long enough to read: at least 0.8 s for a tick or a colour, and half a second plus 0.3 s a word when it has words.
- One line of one to five words at a time. White space is part of the design.
- Bounce only on something small and happy, such as a tick.

## Check before showing anyone

Go through [the review lessons](../../docs/review-lessons.md). Then ask three things. Could this film belong to another product? Does it have a hook, a burst, a stop, a peak and a landing? Is any part just a slide? (From [huashu-motion](https://github.com/alchaincyf/huashu-motion).)

- First frame is a real picture. No empty frame anywhere.
- Every word can be read on a phone. Nothing important is under app buttons at the bottom of a 9:16 video.
- The pointer lands on the thing it clicks.
- Colours match the brand sheet. The logo is the exact file the user gave, compared side by side.
- No real customer names, numbers or addresses. No claims the product cannot prove.
- Length, size and sound are right: `ffprobe FILE`.

Links to every guide behind these rules: [promo research](../../docs/promo-research.md).
