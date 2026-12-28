---
name: physics-scenes
description: Short films with real physics in code - letters that gather into a word, a row of dominoes, parcels that pile up, a sign that swings on cords and own scenes with falling, stacking, rolling, colliding or hanging things. White studio look, brand colour, any size and a sound on the exact frame of every hit. Uses the free Rapier engine and three.js, without Blender or an account. Use when things should fall, drop, stack, tumble, collide, topple, swing or scatter, for a chain reaction, for heavy 3D letters or when an animation made by hand looks weightless.
---

# Physics scenes

**Not sure what the user means, or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

Things fall, hit and come to rest as they really do. The movement is calculated once when the page opens, stored and then played like a recording. So every frame can be drawn alone, a stopped render goes on and the film may run slower or backwards. Read the shared rules in [CLAUDE.md](../../CLAUDE.md) first.

```bash
npm i --prefix <skill>/kit                                                    # once. Also needs Node, Chrome, FFmpeg and npm i -g playwright
node <skill>/scripts/build.mjs letters,sign --size 1080x1920 --words "Open|Come in from Monday." --accent "#1f55d8"
node <skill>/scripts/check.mjs sign-1080x1920.html --stills 0,1,2.5,4.4       # errors, both runs equal, at rest, stills and the list of hits
node <skill>/../video-studio/kit/render.mjs sign-1080x1920.html film.mp4 --fps 30 --no-audio
python <skill>/scripts/hits.py parcels-1080x1920.hits.json hits.wav --video film.mp4 --out film-sound.mp4
```

It uses the picture engine of [cinematic-3d](../cinematic-3d/SKILL.md), so both skills must be there. A wide picture at 1080p took about 0.7 seconds on a GTX 1650.

## The scenes

| Scene | Says | Words | Not for |
|---|---|---|---|
| `letters` | Parts come together, order out of a mess | 1. the word in 3D, one word of up to about 10 letters 2. the line below | Long names, legal or sad topics |
| `dominoes` | Cause and effect, one step starts the rest | 1. line at the start 2. line when the big one falls | A process where order can change |
| `parcels` | Quantity, many things in one place | 1. line while they fall 2. line at the end | One single product |
| `sign` | Open, new, sale, a date | 1. the word on the sign 2. the line below | Long texts |

`--words` changes the words, `--accent` the colour, `--seed 7` gives another heap and `--size` any size. Each shape of picture has its own camera, nothing is cropped from another one. Look at the stills after every change of words or size.

## When physics and when not

- **Use it** when weight, quantity or cause and effect is the message. The viewer must be able to say why the thing falls.
- **Leave it out** when order or an exact end position matters: logos, prices, charts, screens. Animate those by hand. Or let physics run and play it **backwards**, as `letters` does: the end is then exact.
- **One physics moment** for each film. A second one is only noise.
- Never let a client's product fall, break or lie in a heap.

## Your own scene

Copy [scenes.js](examples/scenes.js) into the project, change it and build with `--file my-scenes.js`. In the copy point the three `../kit/` lines to this skill's kit folder.

```js
const w = await world();                                                  // 1 unit = 10 cm. For furniture world({ unit: 1 })
w.add({ box: [400, 1, 400], at: [0, -.5, 0], still: true });              // the ground
const o = w.add({ mesh, box: [2, 1, 2], at: [0, 8, 0], turn: [.2, 0, .1], stuff: 'wood', from: .5 });
const rec = w.record(4, (t, all) => {});                                  // runs before every step: wind, magnets, a push at one moment
const time = clock([[0, 0], [1, 1], [3, 1.3], [5, 3.3]]);                 // film second, physics second: slow motion from 1 to 3
```

| Need | Use |
|---|---|
| Shape for the calculation | `box`, `ball`, `can: [r, h]` or `hulls`. Simple shapes are faster and calmer than exact ones |
| A thing with a hole or a bend | `hulls` with several parts. One hull closes an O and fills a U |
| Material | `stuff`: card, wood, plastic, stone, metal, rubber. Sets bounce, friction, weight and sound |
| Start | `from` second, `push` and `spin` as speeds |
| Joined things | `rope`, `hinge`, `ballJoint` |
| Pull to a point, wind | In `record`: add an impulse to each body towards the point, a little on every step |
| Solid letters | `word(text, size, depth)` gives the mesh and the parts for each letter |

## Weight that looks right

- **True size.** A 15 cm domino falls in a blink, a wall slowly. The wrong `unit` makes everything look like a toy or like the moon.
- **Bounce** low: .05 to .2. High bounce looks like rubber balls.
- **Small differences:** size, angle and start time of each thing differ a little, from a seed.
- **The last thing** is the message. Give it the colour, let it come alone and hold the picture for at least a second after it lies still.
- **Camera** moves slowly and never together with the main hit.
- **Sound** on the first contact and not later. The sign touches nothing, so it needs a cord creak or music from [sound and assets](../sound-and-assets/SKILL.md). The picture without sound feels light.

## Mistakes already made

| It looked wrong | Do this |
|---|---|
| The first domino only trembled | A turn alone pushes its foot into the ground. Give the middle speed forwards too |
| The film began with an empty ground | Start the clock when the first things are already in the air |
| The coloured parcel landed behind the heap | Try twelve seeds. `window.LAST` prints where the last thing lies in `check.mjs` |
| Letters were grey and pale in the tall version | Haze must begin behind the subject. The camera stands further away in tall pictures |
| The page waited for the internet | The font reader of three.js loads from another server. `build.mjs` puts it into the page |
| The big domino fell flat without a sound | Its foot touched the ground all along, so there was no new contact. The kit now also hears a sudden stop |
| Hundreds of hits at once were noise | `hits.py` keeps the strongest within 28 ms |

## Check

- `check.mjs` says ok, both runs have the same number and the fastest thing at the end is under .05 m/s.
- First frame is not empty. Last frame reads as a still picture.
- No word or main thing is cut in any size. Falling things may enter from outside.
- Nothing sinks into the ground or trembles while lying still.
- With sound: hit and picture fall on the same frame.

Engine: [Rapier](https://github.com/dimforge/rapier) (Apache 2.0) and [three.js](https://github.com/mrdoob/three.js) (MIT). The idea of what a physics kit needs comes from [React Three Rapier](https://github.com/pmndrs/react-three-rapier) (MIT). For a live React page use that library. Letters: Hanken Grotesk, [SIL Open Font License](kit/LETTERS-LICENSE.txt).
