---
name: shot-moves
description: Camera, type and transition moves for product films, ready to use one by one or as a chain. 51 working moves and edits such as crash zoom, pointer tour, parts lifting off a screen, dealt cards, a wall of screens, words that change in place, a chart that breaks its scale, a circle opening into the next screen and a closing group shot. Also 18 named edits from current reels: clip tunnel, person or subject flash, pixel wipe, matched cuts, light beam, screens in orbit, words that act and more, with frame counts. Takes screenshots and words, any brand colour and any size. Also holds an index of 124 shot ideas. Use when a video needs a stronger shot, a transition, a camera move or a shot list, when the user names one of these moves or edits or shows a reel and wants the same kind of edit.
---

# Shot moves

**Not sure what the user means, or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

One shot, one move, one thing to look at. Read the shared rules in [CLAUDE.md](../../CLAUDE.md) first.

```bash
node scripts/shots.mjs --list                                        # every move in one line
node scripts/shots.mjs JOB.json --move crash-zoom                    # one move
node scripts/shots.mjs JOB.json --stills 0.5,2,6 --format 9:16       # look first
node scripts/shots.mjs JOB.json                                      # the whole list as one film with sound
```

Needs Node, FFmpeg, Chrome and `npm i -g playwright`. Copy [marsh-trade.json](examples/marsh-trade.json) and replace the pictures, parts and words. `box` is a part of a screenshot: left, top, width, height in its own pixels. `spot` is a point on it from 0 to 1. `len` on a shot makes it shorter or longer. `"music": true` adds a soft beat.

## Which move for which job

| You want to | Move | Main settings |
|---|---|---|
| Point at one number or button | `crash-zoom`, `three-cuts` | `spot`, `zoom`, `title` |
| Walk through a screen | `cursor-tour` | `spots`: x, y, name |
| Open on a detail, then show all of it | `crane-up` | `spot`, `zoom` |
| Give a flat screen depth | `side-glide`, `exploded`, `layers` | `parts`, `hero` |
| Say one sentence with force | `lead-word`, `marker-line`, `outline-fill` | `title`, stars around the word that matters |
| Show many uses in one line | `slot-word` | `before`, `words` |
| Start a new part | `title-to-label`, `push-up` | `title`, `parts` / `items` |
| Show how much there is | `deal`, `fan`, `wall` | `parts`, `count` |
| Let something build itself | `field-by-field`, `tile-gather` | `card` |
| Show what it connects to | `hub` | `items` |
| Prove a change | `before-after`, `axis-break`, `gauge`, `dots-to-number`, `flip-cards` | `labels`, `values`, `value`, `number`, `items` |
| Show one simple action | `switch`, `type-filter`, `voice` | `items`, `search`, `say` |
| Change the scene | `iris`, `blinds`, `theme-sweep`, `quad` | `next`, `spot`, `dark` |
| Flash, cut or wipe like a reel | `subject-flash`, `shape-cuts`, `pixel-wipe`, `panel-turns`, `button-fill`, `tear-apart` | `beats`, `cutout`, `next`, `items`, `step` |
| Let one object carry the film | `light-beam`, `one-dot`, `route-dot`, `orbit-screens` | `title`, `next_title`, `items`, `subject` |
| Make the words act | `pill-world`, `words-part`, `keys-left`, `acting-words`, `roll-rewrite` | `words`, `word`, `items` |
| Set a mood or look back | `dark-set`, `heat-title`, `clip-tunnel` | `title`, `subject`, `from`, `to` |
| Close | `strip-away`, `group-photo` | `button`, `title` |

## "Make it like this reel"

Open [edit recipes](references/edit-recipes.md). It names 18 edits, gives the frame counts seen in eleven films, says why each is worth using and lists the moves that rebuild each film. A working job with all of them is [edit-moves.json](examples/edit-moves.json). Real people need a cut-out: a transparent PNG as large as the shot. Flash a whole bright picture three times a second at most.

## Put them together

1. Write what each shot must say in one sentence. No sentence, no shot.
2. Give it the quietest move that says it. Loud moves (`crash-zoom`, `outline-fill`, `wall`) go on the strongest beats only.
3. Never use the same family twice in a row: camera, type, arriving, number, action.
4. Match what leaves with what comes in: same place, same shape or same direction.
5. Check stills at the start, middle and end of every shot.

## Rules that keep it professional

- **Speed comes from changing speed.** Nothing moves at one constant pace. A group arrives faster and faster, then rests for half a second.
- **Let it land.** What people should remember stays still for at least one second. The logo gets a full second at the start and at the end.
- **Three big hits at most** that move the whole picture, with about 16 beats between them. On other beats only one part moves.
- **One hero in the opening shot**, with a start, a rise and a landing.
- **No camera shake** in clean product films.
- **A shine passes once per shot** and stays inside the round corners.
- **Dense screens are shown straight on.** Tilt them on the way in and settle flat before anyone has to read.
- **Sharp type:** use screenshots two to four times larger than they appear.
- **Actions run at human speed.** Typing, filtering and pressing must be easy to follow.
- **Cutting to a song?** Find the beat first with [find_beats.py](../sound-and-assets/scripts/find_beats.py), plan the shots in beats and stay within three frames.

Tall videos keep content inside the part apps leave free. Wide screenshots look small there, so use tall parts or `phone` pictures.

More ideas for shots: [124 shot ideas](references/shot-index.md). Full films: [promo-video](../promo-video/SKILL.md). Phone and app screens: [app-screens](../app-screens/SKILL.md).
