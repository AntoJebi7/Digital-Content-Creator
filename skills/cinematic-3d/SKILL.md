---
name: cinematic-3d
description: Lighting and surface kit for 3D films made in code with three.js or in Blender, so they look filmed and not like a game. Soft shadows, ambient occlusion, volumetric light, fog, steam, softboxes, wet floors, reflections, displacement, bump, roughness, skin, foliage, depth of field, motion blur, bloom and colour grade. Use for a 3D scene, a realistic or cinematic look, or when a render looks flat, plastic or childish. Says which of 14 effects a scene needs. For Blender: a tested scene in eight steps, a viewport to final render reveal and a guide to action films with fights, cars and people. Also makes slow scenes lighter with tested helpers: frustum and occlusion culling, draw call batching, level of detail, billboard imposters, light baking, object pooling, mesh quantization, trim sheets, tree shaking and procedural generation. Use it too when a 3D render or a live 3D page is slow, stutters or runs out of memory.
---

# Cinematic 3D

**Not sure what the user means, or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

One idea makes the picture: every frame is the mean of many exposures. Each exposure moves the lens, the key light, the sky light and the time a little. Soft shadows, dark corners, lens blur, motion blur and clean edges then come out right by themselves. Read the shared rules in [CLAUDE.md](../../CLAUDE.md) first.

```bash
npm i three@0.188 esbuild                                             # in the project folder
node <skill>/kit/build.mjs <skill>/example/scene.js night,studio      # writes look-night.html, look-studio.html and 4K pages
node <skill>/kit/still.mjs night,studio 1,3                           # stills in st/. Stops at the first error
node <skill>/../video-studio/kit/render.mjs look-night.html night.mp4 --fps 30 --no-audio
```

Needs Node, Chrome, FFmpeg, `npm i -g playwright` and a graphics card. Copy `example/scene.js` into the project and change it. The kit is tested on three 0.188. A frame at 1080p took 1 to 2 seconds on a GTX 1650, so agree on stills before the film. For another size set `window.SIZE = [1080, 1920]` in the page before the script and frame the camera again for it.

## three.js or Blender?

| Choose | When |
|---|---|
| three.js (this page) | Shapes made in code, live pages, words and screens in the same picture |
| Blender ([blender-steps.md](references/blender-steps.md)) | Downloaded models, animated characters and cars, real reflections, a making-of or the viewport on screen |

```bash
blender -b --factory-startup -P <skill>/blender/steps.py -- --out shots --steps 1-8 --looks wire,solid,final
```

For a fight, a chase, a car at night or a scene with several people read [action-film.md](references/action-film.md) before planning the shots. `blender/check_frames.py` finds missing and black pictures after a long render.

## Which effects does the scene need?

Read [fourteen-words.md](references/fourteen-words.md) before choosing. It says for each of the 14 effects where it belongs, where it does not, what it depends on and how to check it, with a table for 11 kinds of scene. Start with plain blocks, add one effect at a time and drop every effect nobody would miss. Caustics, backlit leaves, a waterfall, a see-through pool and flames are not in the kit yet: the page says how to build them, so test them on stills first.

## The scene is slow or large

Read [faster-scenes.md](references/faster-scenes.md). Decide first if it is a film or a live page, then measure, then change one thing. For a film start with `unseen()`, which finds everything the planned camera never sees. The helpers are in `kit/speed.js`, `blender/bake.py` bakes the light of a still room and `kit/measure.mjs` shows what each one gains on your computer.

## Order of work

1. **Shape** without colour. If the outline does not read, no light will save it.
2. **Key light:** one direction, one reason (sun, window, lamp). Then the soft sky light at a third of it or less.
3. **Surfaces:** roughness variation first, bump second, colour noise last.
4. **Air:** fog and shafts. Stop when the far things lose contrast. The subject keeps its black.
5. **Lens and grade** at the very end.

## What is in the kit

| Technique | Where | How to use it |
|---|---|---|
| Soft shadows, contact shadows, ambient occlusion | `engine.js` | `shadows(sun, size, res, focus)` and the same for `sky`. `st.sunSoft` is the size of the light |
| Softbox key light | `engine.js`, `air.js` | `st.softbox = [w, h]` for the shadow and `softboxes()` for the reflection in shiny things |
| Practical lights | `example` | A visible lamp on the line of the key light. Colour above 1 makes it glow |
| Image based lighting | `air.js` | `skyEnv()` photographs the scene's own sky. Keep `env.soft` low so corners stay dark |
| Volumetric light | `air.js` | `st.air`. Marched through the shadow map, so objects cut real shafts. `cone` makes a spot |
| Height fog | `air.js` | `d` density, `y0` height, `fall` how fast it thins. `far: 0` for a lamp, `1` for the sun |
| Volumetric steam | `air.js` | `steam: [x, y, z, strength]` above a cup, a pot or a vent |
| Soft particles | `air.js` | `puffs()` for mist and dust. They fade where they would cut into a surface |
| Procedural noise, bump mapping, roughness variation | `surface.js` | `surf(material, { amp, f, bump, bf, rv })` |
| Skin and wax | `surface.js` | `sss: .4` lets warm light through |
| Flow map, water refraction, ripples, reflection | `surface.js` | `ripples()` with `wet()` and `st.wet`. For flat floors at height 0 |
| Displacement mapping | your geometry | Move the points of a fine mesh once with noise, then `computeVertexNormals()`. Move edges inward only |
| Instanced foliage | `air.js` | `foliage()` with a material that has `vert: SWAY` |
| Instance scattering | `air.js` | `scatter()` for gravel, leaves, screws. `keep(x, z)` leaves room for the subject |
| Depth of field, motion blur | `engine.js` | `lens` and `focus` in `st.eye`. Keep `lens` small: a big one looks half blurred |
| Selective bloom | `engine.js` | Only glowing parts bloom. White cloth and pale concrete stay clean |
| Culling, batching, level of detail, imposters, pooling, quantization, trim sheets | `speed.js` | See [faster-scenes.md](references/faster-scenes.md) |
| Colour grade, film curve, grain, vignette | `engine.js` | `look.ex`, `lift`, `gain`, `sat`, `con`, `vig`, `bl` |

A matcap (light baked into one round picture) is not in the kit. It suits a single object in a flat style. It ignores the lamp, so never mix it with this lighting.

## A film of several minutes

A film of 4 min 42 s in 30 shots was made with this kit on a GTX 1650. What made it possible:

- **One clip for each shot.** A corrected shot is drawn alone and the rest stay. Note finished shots in a small file, so a stopped render goes on where it left off.
- **Lengths from the song.** Every shot lasts whole bars and starts on a full frame. Write the starts to one file that the voice, the song and the words all read.
- **One place, many shots.** Build the site, the room and the home once. A new hour of the day, another lens and other weather make the next shot.
- **Exposures:** 32 a frame for most shots, 64 where small lights such as a city lie out of focus. Fewer leave grain in the blur.
- **Time:** a shot of 8.6 s at 24 frames a second took 2 to 7 minutes. Two shots at once ran safely with 4 GB of graphics memory. More was not tried.
- **A finished shot on a screen.** To show a video call or a message on a phone, take 9 to 12 small pictures a second from the finished clip, put them on one sheet and step through it. It is cheap and matches the film exactly.
- **People:** one body and several heads. Eyes open, half closed and closed, calm and smiling. Change heads during a blink or a turn.
- **Join** the clips and read the finished file again: number of pictures, length and sound.

## Mistakes already made

| It looked wrong | Do this |
|---|---|
| Fog hid the city and washed out the sun | Fog is a tenth of what you first think. Compare with and without it |
| Dust looked like stars or fireflies | Under 60 specks, dim, only where the light falls |
| Things floated on a wet floor | The lights must be mirrored together with the scene. The engine does it |
| Gravel took over the picture | Many small, few large, none near the subject |
| Clouds looked like snow dunes | Use round noise with creased valleys, not ridges |
| A person's hair looked like a helmet, or like another people's hair | Ask or look up the person's hair type. Follow the comb direction, soften the hairline and keep the shine low |
| The background blur made the film look half blurred | Subject sharp in every still. Lens at .012 or less for a person at 5 m |

## Check

- Stills at the start, middle and end at full size, then an enlarged face or product.
- Subject readable in a small copy and in black and white.
- No bright ring or gap where things touch the ground.
- Words readable over the brightest and darkest frame.
