---
name: film-drafts
description: Shows a finished film with its rough black and white drafts below it, in sync, as one MP4. Also makes the drafts alone, as a moving storyboard to agree on before the real work starts. 23 kinds of draft such as headline, logo, phone, app window, chat, chart, number, steps and before and after. Use when the user wants a making-of, a breakdown of an ad, a pitch, a case study of a video, a study of how a good film is built, or a quick storyboard that moves.
---

# Film and drafts

The finished film plays on top. Below it, each part has a plain draft: black, white, Arial, one simple move. The draft for the part on screen follows the film and gets an outline. Read the shared rules in [CLAUDE.md](../../CLAUDE.md) first.

Two jobs:

- **Before a film:** the drafts alone, full size. Agree on the idea and the timing in minutes, before anything is designed.
- **After a film:** film and drafts together, for a pitch, a case study, a post or to learn how a good ad is built.

Runs on your own computer. No account, no keys. Needs Node, FFmpeg, Chrome and `npm i -g playwright`.

## Storyboard first

```bash
node scripts/drafts.mjs board.json --storyboard --stills 1,4,7   # look
node scripts/drafts.mjs board.json --storyboard                  # MP4
```

The job needs only `sections`. Give each one a `name`, a `len` in seconds and its `beats`. Show it, change words and timing, then build the film with [promo-video](../promo-video/SKILL.md), [shot-moves](../shot-moves/SKILL.md) or another skill.

## Breakdown of a finished film

```bash
node scripts/drafts.mjs plan film.mp4                       # finds the cuts, writes drafts.json and sections.jpg
node scripts/drafts.mjs drafts.json --stills 1,5,9          # look
node scripts/drafts.mjs drafts.json --format 16:9           # film, drafts and the film's own sound
```

1. Run `plan`. Open `sections.jpg`: two pictures per part.
2. Correct each `start` so it sits on the real scene change. A film without hard cuts gets equal parts, so read the times from the film.
3. Name each part by its job: Hook, Problem, Reveal, Proof, End card.
4. Give each part the draft that shows its **idea**, not its look. Use the words that are on screen.
5. Check one still per part. The draft and the film must say the same thing at the same moment.

[slotted.json](examples/slotted.json) is a full example. Put your own film next to it as `film.mp4`.

## The job

| Field | What it does |
|---|---|
| `film` | The finished film, any shape. Left out for a storyboard |
| `title` | Small line at the top. Leave it empty for none |
| `accent` | Colour of the outline and the progress line. Use the brand colour |
| `sections` | 1 to 8 parts: `name`, `start` or `len`, `beats`, `"dark": true` for white on black |
| `beats` | `[second, kind, words, settings]`. The second counts from the start of the part. Without it the beats share the time |

## Kinds of draft

| Kind | Words | Good for |
|---|---|---|
| `text` | The line. Settings: `size`, `x`, `y` from 0 to 1 | A claim |
| `logo` | The name. `sub` is a line below | Opening, end card |
| `input` | What is typed. `title` above it | Search, prompt, form |
| `chat` | The message | Messages and assistants |
| `window` | The heading | Desktop app or website |
| `phone` | A line beside it | Mobile app |
| `cards`, `icons`, `logos`, `photos` | A heading, or nothing | Many things at once |
| `list` | `One\|Two\|Three` | Features, a checklist |
| `steps` | `Choose\|Pay\|Done` | How it works |
| `chart` | A label. `"type": "line"` for a line | Growth |
| `number` | `$48.50`. `label` below it | Proof |
| `compare` | `Before\|After` | A change |
| `notify` | The text | An alert |
| `hub` | A line below | Connections |
| `cloud` | `Main\|small\|small` | Benefits around one name |
| `shape` | A line beside it | A product or object |
| `burst` | A line below | A launch or a date |
| `grid` | Up to four, with `\|` | Four ideas |
| `split` | A line | Claim beside details |
| `face` | A line beside it | A person or character |

## Sizes

Any format up to 3 to 1. The script tries every arrangement, below or beside the film, and keeps the one that shows both best. Tall films go beside their drafts in a wide frame. In 9:16 the top and bottom stay free for app buttons.

## Rules

- Keep the drafts rough. No colour, no shadows, no second idea. If a draft looks finished it stops explaining.
- Only use a film you made or may show. For someone else's ad, study it privately and do not publish the copy.
- A storyboard that moves is still a question. Ask for a yes before you spend time on the real film.

The idea and the first list of kinds come from [Null Motion](https://github.com/blixvip/NullMotion) by blixvip (MIT). This version is written from scratch for this repo and needs no server.
