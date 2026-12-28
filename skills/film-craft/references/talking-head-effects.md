# 46 effects for someone talking to the camera

The list of effects comes from the public page and sample films of [Ten Fold's Creator Studio](https://www.tenfoldmarketing.com/), a paid product. We did not buy or open it. The descriptions and ways to build are ours. "Tested" means a script here did it on real footage. Everything else is a plan: make one still first.

**Choose two or three for a film.** Each one needs a word in the speech as its reason. Lamp, glow and burn effects only when the user asks for that look.

## Behind the person

One tool does the hard part: `scripts/behind.py` keeps the person in front of any word, picture or film. Make the wall as its own file, then:

    python scripts/behind.py talk.mp4 out.mp4 --layer wall.mp4 --at 2.1 --until 4.6
    python scripts/behind.py talk.mp4 out.mp4 --word "Quiet" --font Archivo.ttf --dim 0.75

| Effect | What the viewer sees | Build |
|---|---|---|
| Word wall | Rows of the spoken word fill the wall, every second row only as an outline, rows slide against each other | Page with 5 to 7 rows as `--layer`. Swap the word on the spoken word. Tested with a still wall |
| Headline wall | The wall fills with real headlines | `--layer`. Only headlines that exist, with their source |
| Cover wall | Your own covers become a grid behind you | `--layer` with alpha. Rises from below in about 0.5 s, soft first and then sharp |
| App world | An app fills the upper half, you sit in front | Screen from [app-screens](../../app-screens/SKILL.md) as `--layer` |
| Knocked-out names | Name tiles stand on the wall and fall one by one | `--layer`, falls from [physics-scenes](../../physics-scenes/SKILL.md) |
| Room goes dark | The room dims, you stay lit, the key word is large | `--dim 0.75` with `--word`. Tested |
| Sign on the wall | The phrase lights up as a lamp sign | `--layer`, flicker once, never a row of flashes. On request |
| Glass word | One word in thick clear glass | Blender or [cinematic-3d](../../cinematic-3d/SKILL.md), alpha as `--layer` |
| Words printed on the wall | A small line on the real wall, then two large words | `--layer` bent to the wall's angle, multiply for ink |
| Growing chart | A chart draws itself behind you and jumps on the word | `--layer`. True numbers only |
| Light from behind the head | The room dims and beams come from behind you | `--dim` and a soft light picture. On request |
| Room stretches away | You stay the same size while the room moves back | Zoom the room only, fill the hole behind you first. Hard: needs a clean wall |
| Another clip inside you | Your shape becomes a window to another film | Mask from `--alpha`, used the other way round |
| Circling reels | Your films pass behind you and in front of you | `move-orbit-screens` in [shot-moves](../../shot-moves/SKILL.md), far half as `--layer` |

Look closely beside curly hair. In our test two small spots of the old room stayed there with a full wall behind the person. A calm, plain wall while filming avoids it.

## On top of the picture

| Effect | What the viewer sees | Build |
|---|---|---|
| Stuck label | A tag moves with a cap or a shirt | Track the spot with OpenCV, smooth over 9 frames |
| Freeze with labels | The picture stops and lines name things | Still for 1.2 to 2 s, voice goes on |
| Phone beside you | A phone turns in and plays a screen | [app-screens](../../app-screens/SKILL.md) frame, 0.5 s |
| Tick list | Every step is ticked as you say it | One row per spoken step |
| Tied cards | Cards hang on lines that follow you | Tracked point, line drawn anew in each frame |
| Rolling number | Digits turn like a mileage counter | One strip of digits per place, last digit lands last |
| Data cards | Cards with racing bars stack up | Same scale on every bar |
| Comment and answer | A comment is typed, sent and answered | See the times below |
| Three glass cards | Three soft cards stand around you | One per step. At most three |
| Dots that count | A dot appears for each point to come | Fill the dot when its point starts |
| Row of pills | Each thing you list gets a pill under the captions | Wrap to a second row before the safe area ends |
| Prompt box | What you ask the AI is typed | Typing tied to the words. Real text, no invented result |
| Large number | The number lands very large with one small line | Number at least four times the small line |
| Magazine cover | The shot becomes a cover while you talk | Own title, never a real magazine's name |
| Drawn line around you | A chalk line follows your outline, small drawings appear | Outline from `--alpha`, new every third frame |
| Sticker of you | A still of you is cut out with a white edge | `--alpha`, edge of 10 to 14 px, two short notes |
| Scattered opening words | Words lie at several depths and lose focus | Never blur the word being said |
| Focus change | Sharpness goes from you to a title | Blur 0 to 9 px in 10 frames, one at a time |
| Word pile | Named things fall as blocks onto a line | [physics-scenes](../../physics-scenes/SKILL.md) |

## The whole picture changes

| Effect | What the viewer sees | Build |
|---|---|---|
| Step out of the frame | The film becomes a card and you stand out of it | Card as `--layer`, you on top, only the lower body stays cut |
| Creep and snap | A slow push, then a hard step closer on the key word | 3 to 5% slowly, then 15 to 20% in one cut |
| Through the lens | The camera flies through you into the next shot | `move-crash-zoom`, cut at the fastest frame |
| More of you | Copies appear beside you on your words | Locked camera, second take. Only with the person's consent |
| Before and after | A line wipes from the raw clip to the finished one | `move-before-after`. Both sides at the same second |
| You in front of the topic | You are small at the bottom, the topic fills the screen | `--alpha`, person at 45 to 55% of the height |
| Lights out | The room goes black on a line and returns on the next | `--dim 1` for one short line |
| Timeline that burns | An editing timeline builds and catches fire | On request. Fire is easy to overdo |
| Pull back | The film shrinks into an app window and is edited there | [film-drafts](../../film-drafts/SKILL.md) |
| Breaking glass | The picture breaks into pieces and shows you | One use at most, 0.6 s |
| Paper room | The room tears away and becomes a collage | `move-tear-apart`, look `halftone-collage` |
| Picture from code | The image comes together from characters | 0.5 s, then the clean picture |
| Quiet process card | A dark card draws your steps in a serif font | One line per step, no icons |

## Times we measured in the samples

- **Comment and answer:** field in 0.25 s, one letter about every 0.13 s, sent after a short stop. The comment jumps up, three dots, then the answer. About 2.2 s in all.
- **Cover wall:** comes in over about 0.5 s, stays 2 to 2.5 s and leaves in about 0.3 s.
- **Word wall:** a new word arrives soft and is sharp after 2 to 4 frames.
- **Cuts:** the 25 second reel has 5 hard cuts. The changes between them come from words and layers.

## Several versions for a test

Instagram can show trial reels to people who do not follow the account yet. A test only teaches something when **one real thing** changes: the hook, the captions, the look or the first three seconds. Keep the rest. Write down which version was posted and do not touch it again.

The samples also change speed, crop and colour in each version so that they do not look like copies. We do not use that to get round a platform's rules on repeated posts. Posting needs a connected account and the user's yes for every post.
