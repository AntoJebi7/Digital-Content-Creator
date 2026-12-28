# Edit recipes

Eleven short edits, watched frame by frame, and what each one is good for. Use this page when someone shows a reel and says "make it like this" or asks for an edit by name. The moves are our own code in [edits.js](../kit/edits.js). Nothing from the films is stored here. Makers are named so you can watch the originals.

## The 18 edits by name

Lengths are in frames at 30 a second. "Seen" is what the film did, counted on its frames. "Ours" is what the move does by default.

| Name | Move | What the eye gets | Seen | Ours | Use it for | Not for |
|---|---|---|---|---|---|---|
| Clip Tunnel | `clip-tunnel` | Dozens of clips pour out of the middle and fly past the camera | About 11 seconds, a few clips negative for a moment, then the year rolls over | 72 clips in 3.6 s, each 52 on screen, the last digit rolls in 16 | Year in review, portfolio, "all of this in one place" | Fewer than 10 pictures |
| Subject Flash | `subject-flash` | Only the person or product turns white on the beat. The negative picture carries the cut | White for 7. On objects: 2 each, all 2, off 1, all 1. Negative 3, small negative of the next shot 5, then the cut | White 4 per beat, negative 4, small negative 5 | Vlogs, product drops, music | People who react badly to flashes, calm brands |
| Pixel Wipe | `pixel-wipe` | Blocks in one colour eat the picture and leave the next | 22, edge first in colour, then white, then the picture | 40, new state every 2 | Software, games, a change from old to new | Luxury, food |
| Matched Cuts | `shape-cuts` | Hard cuts, the same shape in the same place | 5 to 6 per picture | 6 per picture, then the last one rests | Many subjects with one form: wheels, cups, faces | Pictures whose shapes do not match |
| Panel Turns | `panel-turns` | Every word brings its own coloured panel from another side | About 12 per panel, right, down, left, down | 12 per panel, right, bottom, left, top | Three to five short words, a name in parts | Sentences |
| Button Fill | `button-fill` | The button runs out of the frame, comes back larger and is the next scene | Leaves in 4, back in 3, full in 3 | Leaves in 10, back in 12, full in 12 | From a call to action to the answer | A screen with many buttons |
| Torn Print | `tear-apart` | A printed picture is torn and the message lies below | Breaks in 1, the pieces drift for 17 | Tears in 10, drifts and leaves in 28, on twos | The old way ends, a change of mind | Good news about the thing in the picture |
| Light Beam | `light-beam` | Two plain shapes click together as a lamp. Its beam shows the name | Opens in 7, waits 6, turns | Opens in 8, turns in 25, fills in 20 | Name reveals, "look here" | Long names |
| One Dot | `one-dot` | A full stop jumps up, holds the picture and lands as the full stop of the name | One red dot stays through the whole 12 seconds | Up in 15, open for 16, down in 15 | A film with one idea | Names that already hold a dot |
| Route Dot | `route-dot` | The pressed button shrinks to a dot, walks a dotted line and opens the next card | About 1 second per walk | 24 per walk, 40 per step | Steps in order, bookings, travel | Choices without an order |
| Screens in Orbit | `orbit-screens` | Screens circle a person, in front and behind | About 2 seconds, screens light the person | One turn in 10 s after a fast start | What someone does or runs | Screens that must be read |
| Dark Set | `dark-set` | One light in a dark room, words start as solid blocks, a drawn line will not sit still | Block for 1 frame, then the word. The line is new every 2 or 3 | Block 3, a word every 8, line on 12 a second | A confession, a warning, a film about craft | Happy offers |
| Pill World | `pill-world` | The word in the pill grows until the pill is the next scene. Then the verbs roll | Swells for 5, fills in 7, letters 2 apart | Swells for 6, fills in 15, letters 1 apart | "The shop that runs itself" | Sentences without a strong verb |
| Words Part | `words-part` | The sentence opens in the middle and lets the real thing in | About 10 to open | 18 to open, a new picture every 15 | Showing the object while naming it | Three things at once |
| Last Keys | `keys-left` | A keyboard goes dark until only the word is left | About 2 seconds, a few keys at a time | 28 to go dark, 18 to line up | One word people type or do | Words over eight letters |
| Acting Words | `acting-words` | Each word does what it says, on its own colour | About 15 per word. Snap lands in 3, its line in 5 | 22 per word, snap lands in 7 | Three to five verbs, sport, reels | Nouns that cannot act |
| Rolling Rewrite | `roll-rewrite` | The logo rolls through the search bar and changes the text | About 12 for one pass | 13 out, 11 back | Assistants, search, "ask anything" | Long questions |
| Heat Title | `heat-title` | A word seen by a heat camera, then dark against the glow | Glow rises in about 12 | Glow rises in 54 | Heat, food, fear, attention | Any film where heat means nothing |

**Closer to the film:** make it faster with the settings, not by speeding up the file. `beats` sets the flashes, `step` sets the time per word or picture, `turns` sets how often the cuts go round, `count` sets the number of clips or screens, `blocks` sets the size of the pixels and `len` sets the length of the shot. For a person, give a cut-out as `cutout` or `subject`.

```bash
node ../scripts/shots.mjs ../examples/edit-moves.json --move subject-flash
```

## Real footage in these edits

A cut-out is a transparent PNG with the same size as the shot. Make it with rembg and BiRefNet, both MIT. Check hair and fingers at full size. For moving footage cut the person out on every frame of the flash, for example with `behind.py --alpha` in film-craft. Four to seven frames are enough. Outside the flash the normal clip plays, so no other frames need a cut-out. Put the title between the background and the cut-out and it stands behind the person.

## The eleven films

"Moving" is the share of frames in which something large moved. "Cuts" are hard cuts. Both were measured on the film without the platform's end card. Sound hits were counted by loudness and not judged by ear.

### 1. Year recap, @diego_bastardo, 14.6 s
**Why take it:** one simple camera push carries a hundred clips. No clip has to be good alone. Moving 75%, 4 cuts.
**Order:** a dark room with one person at a desk and the year on the wall. Clips pour from the middle for about 11 seconds. They thin out, the year rolls over and a small line closes.
**Rebuild:** `clip-tunnel` with 30 to 100 clips, `from`, `to`, `title`.

### 2. Five effects for vlogs, @simon_saad, 13 s
**Why take it:** the effects sit on ordinary shots. The person or thing is picked out, never the whole frame. Moving 79%, 24 cuts.
**Order:** negative house, blurred turn of the camera into the first white person, objects lit one by one, a whole negative, the next shot as a small negative card, nine pictures in a grid with the word cut out of white cells.
**Rebuild:** `subject-flash`, a whip from [transitions.md](../../film-craft/references/transitions.md), `subject-flash` with `beats` 2 frames apart, `quad`. Leave the camera data in the corners out unless it is true.

### 3. Studio name, @thecreatorstudioo, 11.6 s
**Why take it:** two shapes nobody would notice become the tool that shows the name. Only 1 cut.
**Order:** block, half dot, click, beam, turn, a coloured panel pushes in, three words on three panels, logo.
**Rebuild:** `light-beam`, `panel-turns`, logo.

### 4. Shop software launch, @eth.motion, 17.9 s
**Why take it:** the sentence is the set. A word opens into a world, words step aside for an object and nothing flies in without a reason. 3 cuts.
**Order:** sentence with one word in a pill, the pill fills the frame, verbs roll, words part for an invoice, a ring of app tiles, a grey wall with one coloured tile, the tile is dragged into the prompt bar, a progress bar with the camera on the number, logo.
**Rebuild:** `pill-world`, `words-part`, `hub`, `wall`, `type-filter`, logo.

### 5. Assistant that books, @kreatively.ke, 12.5 s
**Why take it:** the logo does the work on screen. It rolls, writes, presses and ends as the tick. 3 cuts.
**Order:** dark ground, a glowing block becomes a caret, light ground, the ball rewrites the search, cards fall into one icon, plus becomes Apply becomes Booked, a phone list, a tick.
**Rebuild:** `roll-rewrite`, then the shapes that become shapes in [sleek-ui.md](../../promo-video/references/sleek-ui.md).

### 6. Designer's reel, @hamza_naimii, 31.1 s
**Why take it:** paintings, 3D, paper and screens in one film. It holds together through one blue, one red and joins that always come from a shape. 83 cuts.
**Order:** paintings with a zoom into the eye, cards over a field, a ring of round pictures, cards inside a ring of fire, painting cuts five a second, pixel wipe into a drawn room, a pixel plant that becomes a real flower, a torn hole in paper, circles closing in, the red arrow that fills the frame, a notebook on a desk.
**Rebuild:** `shape-cuts`, `fan`, `pixel-wipe`, `tear-apart`, `button-fill`. The pixel flower and the 3D room need their own scene and are not a ready move.

### 7. One colour on black, @qasim.motion, 9.3 s
**Why take it:** restraint. One green on black, no cut at all and every line grows out of the last thing. 0 cuts.
**Order:** the logo turns in, its text comes out of it, one word of the heading changes, a list rolls, the colour jumps from chip to chip, a chip bursts into a ring and the ring opens the next line.
**Rebuild:** `slot-word`, `type-filter`, `iris` on a dark ground. The [sleek engine](../../promo-video/references/sleek-ui.md) already does the rest.

### 8. What are you afraid of, @mahdiedits_, 17.2 s
**Why take it:** feeling before facts. Very little light, few words, one drawn line that acts like a nervous thought. 15 cuts.
**Order:** dark set with an old computer, words as blocks, the red line around them, a torn paper sticker on red, people as red depth shapes, the word behind a dark figure in heat colours, a rising glow, one plain line on black.
**Rebuild:** `dark-set`, `tear-apart` on red, `dark-set`, `heat-title`, a line on black. For the depth shapes use a depth map from [effects.md](../../film-craft/references/effects.md) and colour it from black to red.

### 9. Travel app on a monitor, @eujeanlino, 20.8 s, tall
**Why take it:** the film of a screen on a real desk looks like work in progress, so people believe it and stay. The picture around the monitor never moves. 1 cut.
**Order:** a wheel of app names stops on one, a line is typed, a search, a card, the button becomes a dot, the dot walks to the next card, all cards at once, a pin, the logo, back to the list.
**Rebuild:** `type-filter`, `route-dot`. Play the finished film on a monitor and film it with a phone on a stand, or use a laptop scene. Filming it needs the user.

### 10. Swiss motion reel, @cevox_, 15.6 s
**Why take it:** four flat colours, one typeface and one dot. Proof that movement alone is enough. Moving 83%, the most of all. 9 cuts.
**Order:** the O of a word becomes a dot, through the dot into rings, a wave of cubes, a soft shape between rows of type, four words that act, shapes that swarm into a ball and a grid, the dot lands as the full stop of the name.
**Rebuild:** `one-dot`, `acting-words`, `one-dot`. Keep one corner label and one thin progress line if the film has chapters.

### 11. Create, @whatswrongwithkhubab, 6.7 s
**Why take it:** an everyday thing gives the word. The word then stays in the same place over every next picture, so the eye never searches. 7 cuts.
**Order:** keys go dark until the word is left, a close eye that changes between normal and negative on every frame for 8 frames, the iris, screens around the person.
**Rebuild:** `keys-left`, `subject-flash`, `orbit-screens`. Changing a whole bright picture on every frame can harm people with epilepsy. Stay at three flashes a second or fewer for public films.

## Chains worth trying

| Film | Shots |
|---|---|
| Launch, 12 s | `pill-world`, `words-part`, `button-fill`, `one-dot` |
| Year in review, 15 s | `keys-left`, `clip-tunnel`, `panel-turns`, logo |
| Reel for a maker, 10 s | `subject-flash`, `shape-cuts`, `acting-words`, `light-beam` |
| How it works, 14 s | `roll-rewrite`, `route-dot`, `button-fill` |
| A serious story, 15 s | `dark-set`, `tear-apart`, `heat-title`, a line on black |

One loud edit per film is a signature. Three are noise.

## How to add the next one

1. Store the film privately and look at it at 5 pictures a second. Then look at every single frame of the fastest moments.
2. Count frames for the start, the change and the rest. Count hard cuts.
3. Look for the edit in the table above and in the [shot index](shot-index.md). Only what is missing becomes a new move.
4. Build it from own shapes, pictures and words, check it in wide, tall and square, then add its row here with both frame counts.
