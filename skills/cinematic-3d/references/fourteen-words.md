# Fourteen words for 3D that looks filmed

Fourteen effects take a scene from plain blocks to a film picture. This page says what each one does, when it belongs in a scene, when it does not and how to see that it worked. The list and the idea of adding one word at a time come from the guide "14 words that turn flat blocks into movie-grade 3D" by The AI Copilot. The choices, warnings and links to our kit are our own.

## The method

1. **Blocks first.** Build the whole scene from plain boxes in flat colours, with the final camera move. Settle size, place, outline and empty space for words now. No effect repairs a weak layout.
2. **One word at a time.** Add an effect, make a still, compare it with the still before. Ask for one change in each message and end it with "keep everything else the same".
3. **A switch for each effect.** Every effect can be turned off alone. If nobody sees the difference, leave it off: it costs time in every frame.
4. **Say what looks wrong, not what to code.** "The stones float" is a better note than "raise the value".
5. **Live page or film?** A page that runs live must save on every effect. A film drawn frame by frame can use the full quality. Decide this first.

## Which words does this scene need?

Use the smallest set. All fourteen belong together only in a landscape with sun, plants, water and fire.

| Scene | Needs | Often helps | Leave out |
|---|---|---|---|
| Product on a plain ground | Roughness, ambient occlusion, soft shadows, Fresnel, tone mapping | Fine normal mapping, a mirror floor | Volumetric light, caustics, flow |
| Glass, bottle or drink | Fresnel, roughness, soft shadows, tone mapping | Caustics on the table, a little bloom | Strong noise |
| Person or face | Soft shadows, ambient occlusion, subsurface scattering, tone mapping | Fine normal mapping on cloth and skin | Strong bloom, wet shine on skin |
| Room | Ambient occlusion, soft shadows, roughness, tone mapping | Volumetric light through a window, bloom on lamps | Flow, caustics |
| City at night | Instancing, roughness, bloom, tone mapping | Planar reflection on wet ground, light haze | Subsurface scattering |
| Rain or wet street | Roughness, planar reflection, Fresnel, flow mapping | Bloom on lights, haze | Caustics |
| Forest or garden | Instancing, noise, soft shadows, subsurface scattering | Volumetric light, normal mapping | Planar reflection without water |
| Pool, river, sea | Flow mapping, Fresnel, planar reflection, roughness | Caustics where the bottom shows, mist | Caustics in deep or muddy water |
| Desert, stone, ruin | Noise, normal mapping, soft shadows, ambient occlusion | Instancing for gravel, light dust | Fresnel on dry stone |
| Machine or spaceship | Normal mapping, roughness, Fresnel, bloom on lights | Instancing for bolts and panels | Volumetric light in empty space |
| Flat, paper or cartoon style | Soft shadows | Ambient occlusion | Most of the others. They fight with the style |

## The words

### 1. Geometry instancing
- **Does:** draws one leaf, stone or window thousands of times at the price of a few.
- **Use:** for more than about fifty copies of a thing. Change size, turn and colour of every copy.
- **Not:** for the hero or for anything seen close more than once. Equal copies side by side look cheap.
- **Kit:** `foliage()` and `scatter()` in `air.js`. For another shape use `InstancedMesh` with your own geometry.
- **Check:** no row, no grid and no two equal copies next to each other. For thousands of copies see [faster-scenes.md](faster-scenes.md).

### 2. Procedural noise
- **Does:** paints moss, dirt, bark and stains by calculation, with no picture file.
- **Use:** on every large natural or old surface. Mix a large, a middle and a small pattern. Take it from the position in the world, so it never stretches.
- **Not:** strongly on new products, skin or clean paint.
- **Kit:** `amp` and `f` in `surf()`, own patterns through `map`. For things that move, take the noise from `vO` and not from the world, or the pattern swims over them.
- **Check:** the pattern has a reason. Moss sits on top and in the shade, damp sits low.

### 3. Normal mapping
- **Does:** tilts the light on a flat surface so small bumps and cracks seem real.
- **Use:** for relief smaller than about a finger. Build it from the same noise as the colour, so a dark crack is also deep. It needs light from the side.
- **Not:** for large shapes. The outline stays flat, so real relief needs real points (displacement).
- **Kit:** `bump` and `bf` in `surf()`.
- **Check:** turn the light. The bumps must turn with it. Far surfaces do not flicker.

### 4. Roughness
- **Does:** decides how sharp a surface mirrors. About 0.15 looks wet or polished, about 0.9 looks dry.
- **Use:** always. It separates materials more than colour does. Wet things are glossier and also darker. Blend wet into dry with height above the water and with noise.
- **Not:** one equal value over a whole object. That is the plastic look.
- **Kit:** `roughness` for the base, `rv` for the variation. Give shiny things something to mirror with `skyEnv()` or `softboxes()`.
- **Check:** highlights break up across a surface and change as the camera moves.

### 5. Ambient occlusion
- **Does:** darkens corners, creases and the line where things touch.
- **Use:** always when things stand on something. It cures floating.
- **Not:** on direct sun and not as a black outline around everything. It belongs to the soft light only.
- **Kit:** comes by itself from the shadowed `sky` light. Keep `env.soft` low. Do not add a second pass.
- **Check:** cover the sun shadow with a finger. The object still stands on the floor.

### 6. Soft shadows
- **Does:** gives one main light a direction and depth. Sharp where things touch, softer further away.
- **Use:** always. One main light with a reason. Leaves, a window or bars between light and subject make a large empty wall interesting.
- **Not:** two suns or shadows in different directions. Not on the words or across a face by accident.
- **Kit:** `shadows(sun, ...)`, `st.sunSoft` for the size of the light, `st.softbox` for a studio.
- **Check:** point at the light from the shadows alone.

### 7. Subsurface scattering
- **Does:** lets light pass through thin or soft things: leaves, ears, wax, milk, thin cloth.
- **Use:** when the light is behind or beside them. Yellow-green for leaves, red-orange for skin.
- **Not:** on wood, stone, metal or thick things. Too much turns skin into wax.
- **Kit:** `sss` in `surf()` is made for skin and wax, with a warm tint. Leaves lit from behind are **not in the kit yet**: add light for the side turned away from the sun, tinted yellow-green and strongest when the camera looks toward the sun.
- **Check:** turn the light to the front. The glow must fade.

### 8. Flow mapping
- **Does:** moves a pattern along a path, so water, smoke or lava streams.
- **Use:** for anything that streams. Two copies half a cycle apart, blended, hide the restart. Fast long streaks for falling water, slow turns in a pool, foam and mist where it lands.
- **Not:** for still water. A lake needs small ripples and no current.
- **Kit:** `ripples()` for water on flat floors. A waterfall is **not in the kit yet**.
- **Check:** watch one spot for ten seconds. No jump, no pulse and the stream goes round stones.

### 9. Planar reflection
- **Does:** draws the scene a second time from below, so a flat surface mirrors it truly.
- **Use:** for flat water, a wet floor, polished stone or a studio mirror floor. Bend it a little with the ripples.
- **Not:** on curved or rough things. Use the environment picture there. It nearly doubles the drawing work.
- **Kit:** `wet()` and `st.wet`, for one flat floor at height 0. A pool with stones showing under the surface is **not in the kit yet**: parts below the water must be cut out of the mirrored picture.
- **Check:** feet and reflected feet touch at one line. The lights are mirrored too.

### 10. Caustics
- **Does:** draws the thin, bright, moving net of light that sun makes under water or behind glass.
- **Use:** for clear, shallow, sunlit water, wet stone just above it or light through a glass.
- **Not:** in shade, at night without a lamp, in muddy water or in the deep.
- **Kit:** **not in the kit yet.** Multiply the direct light by two moving nets of curved lines and fade them with depth. Tied to the direct light, they vanish in shadow by themselves.
- **Check:** lines are thin and uneven, not a honeycomb. None crosses a shadow.

### 11. Fresnel
- **Does:** makes a surface mirror weakly when seen straight on and strongly at a flat angle.
- **Use:** on water, glass, lacquer, wet stone and polished floors. It gives them a fine bright edge.
- **Not:** as a glowing outline round everything. That is the old game look. Keep it slight on dry things.
- **Kit:** built into `MeshPhysicalMaterial` and so into `surf()`. `wet()` has its own for floors.
- **Check:** look straight down at the water and you see the bottom. Look across it and you see the sky.

### 12. Volumetric light
- **Does:** makes air visible: beams, haze, mist.
- **Use:** when something blocks part of the light, such as a window, branches or a door. Also to push a far background back.
- **Not:** in clean product films, in empty space or in every shot. It takes contrast away.
- **Kit:** `st.air`, `puffs()` and `steam`. Start with a tenth of what you first think.
- **Check:** beams start at a gap and point to the light. No stripes in the haze. The subject keeps its black.

### 13. Bloom
- **Does:** lets very bright things spill light: flame, lamp, sun glint.
- **Use:** for real sources of light only. Give them values above 1, then keep the spill small.
- **Not:** on white cloth, skin, words or the whole picture. That looks blurred and dated.
- **Kit:** `look.bl`. Only glowing parts bloom. A flame with sparks is **not in the kit yet**. Its light on the wall must flicker with it.
- **Check:** switch it off. The picture stays sharp and only the sources lose their glow.

### 14. Tone mapping
- **Does:** presses very large differences in brightness into a picture that still has detail in light and dark.
- **Use:** always. Afterwards a gentle grade: warm lights, cool shadows, slight vignette, fine grain.
- **Not:** on logos, words and brand colours. Draw those after it, or their colours change.
- **Kit:** built in with the ACES curve, then `ex`, `lift`, `gain`, `sat`, `con`, `vig`. Words are drawn after it.
- **Check:** white water and sky keep their shape. The brand colour still has its exact value.

## Order and what depends on what

Shape (1), surface (2 to 4), light (5 to 7), water (8 to 11), air (12), glow (13), film (14).

- Tone mapping is taught last but changes every brightness. In our kit it is on from the first still. Without the kit, switch it on before you set any light and do only the grade at the end.
- Normal mapping shows nothing without side light. Judge 2 to 4 with one rough sun switched on.
- Roughness and Fresnel show nothing without something to mirror. Set the environment first.
- Volumetric beams and caustics need finished shadows, because shadows cut them.
- Planar reflection copies the scene, so do it when the scene stands.
- Bloom needs values above 1. If all is capped at white, everything or nothing blooms.

## When it looks wrong

| You see | Look at |
|---|---|
| Things float | Ambient occlusion, then the contact of the shadow |
| Plastic | Roughness variation, then a real environment to mirror |
| Flat like cardboard | Direction of the main light, then normal mapping |
| A computer game | Too much bloom, outlines from Fresnel, haze over everything |
| Repeated wallpaper | Three sizes of noise, more variety in the copies |
| Water like jelly or paint | Fresnel, then the reflection, then the speed of the flow |
| Washed out | Less haze, then the grade |
| Dirty | Less noise in the colour, softer occlusion |
| White holes | Tone mapping before the light is judged |
| Flicker in the distance | Smaller bumps far away or more exposures |

## Prompts

For work without this kit, or in another tool. Fill the brackets, send one at a time and look before the next.

**Blocks**

```text
Build [place] as one three.js page. Only plain boxes in flat colours: [list of things with rough sizes in metres].
Frame [ratio], camera [move] over [seconds]. No light effects or textures. Leave [area] empty for words.
I will add effects one by one. Give each its own switch so I can compare with and without it.
```

**One effect**

```text
Add only [word] to [which surfaces]. It is there because [reason in the scene].
It should be strongest at [place] and absent at [place]. Keep everything else the same.
Show me the same frame with it off and on, and tell me what it costs per frame.
```

**Correct it**

```text
In this frame [what I see] looks wrong. It should look like [real thing]. Name the effect that causes it,
change only that one and show the same frame before and after.
```
