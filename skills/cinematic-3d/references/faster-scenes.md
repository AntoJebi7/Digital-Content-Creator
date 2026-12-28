# Twelve ways to make a 3D scene lighter

Culling, batching, level of detail, imposters, baking, pooling, quantization, trim sheets, tree shaking, sound and shapes made in code. This page says which one helps, when it does harm and how to use ours. The helpers are in [speed.js](../kit/speed.js) and [bake.py](../blender/bake.py).

## Film or live page?

This decides nearly everything.

| | Film drawn frame by frame | Live page or game |
|---|---|---|
| Limit | Your patience and the memory of the graphics card | 16 ms for a frame at 60 a second, on a weak phone |
| Cost | Our engine draws the scene 32 to 64 times for each frame, plus shadows and the mirror floor | Once |
| Worth it first | Occlusion for the planned camera, batching, fewer triangles far away | Draw calls, then triangles, then file size |
| Hardly matters | Tree shaking, quantization | Nothing here is free to ignore |
| Never allowed | A visible change in the middle of a shot | Waiting for a long load |

## Measure first

```bash
node <skill>/kit/measure.mjs speed      # in a folder with three and esbuild. About 10 seconds. Close other renders first
```

It draws the same picture without and with each helper, prints the table and saves both pictures. In your own scene read `gl.info.render.calls` and `.triangles` after a render.

- **Many calls, few triangles:** batching, instancing, trim sheets, occlusion.
- **Few calls, many triangles:** level of detail, imposters, squares for copies.
- **Both small and still slow:** the pixels cost, not the shapes. Fewer lights, smaller shadow maps, less glass and fog, a smaller picture. Nothing on this page but baking helps.

Measured on a GTX 1650 at 1280x720 with three 0.188, one plain render per frame. Test scenes are built to show one thing, so expect less in a real one.

| Technique | Draw calls | Triangles | Time of a frame | Pixels changed |
|---|---|---|---|---|
| Frustum culling, 3,600 single blocks | 3,600 to 1,117 | 43,200 to 13,404 | 5.1 to 2.4 ms | 0% |
| Frustum culling, 6,000 copies in squares | 1 to 54 | 5.9 to 3.2 million | 6 to 3.4 ms | 0% |
| Occlusion culling, camera in a street | 1,003 to 42 | 12,036 to 504 | 2.7 to 1 ms | 0.01% |
| Draw call batching | 3,102 to 4 | 37,224 to 43,200 | 5.6 to 1 ms | 0% |
| Level of detail, 6,000 stones | 1 to 3 | 5.9 to 0.7 million | 6 to 0.9 ms | 0.84% |
| Billboard imposters, 1,500 trees | 3 to 2 | 4.6 million to 3,002 | 4.8 to 0.6 ms | 6.56% |
| Trim sheet, then batching | 512 to 1 | 6,144 to 7,680 | 2.6 to 0.5 ms | 1.92% |
| Object pooling, 200 sparks | 200 | 100,000 | 75.5 to 1.7 ms | 0% |
| Quantization, one model in memory | 1 | 48,000 | no change | 0% |

A pixel counts as changed when it differs by more than 8 of 255 steps.

## The twelve

### 1. Frustum culling
- **Does:** skips what lies outside the picture. three.js does it by itself for every mesh.
- **Use:** for copies. An `InstancedMesh` is drawn whole or not at all, so split a wide field: `cells(mesh, 20)` makes squares of 20 m.
- **Not:** when nearly all copies are in the picture. More squares then only mean more calls.
- **Careful:** a shader that moves points (`SWAY`, displacement) can push a thing into the picture while its box is outside. It then vanishes at the edge. Enlarge the bounding sphere or set `frustumCulled = false`, as `foliage()` and `scatter()` do.
- **Check:** move the camera slowly past the edges. Nothing pops.

### 2. Occlusion culling
- **Does:** skips what is hidden behind something else. The WebGL renderer in three.js does not do this alone.
- **Use:** in cities, rooms and behind walls. A film has a planned camera, so the answer can be found once for each shot:
  `const gone = unseen(gl, scene, camera, st.eye, times); gone.forEach((o) => (o.visible = false));`
- **Not:** for a camera the viewer steers. There, split the place into rooms and show only the open ones.
- **Careful:** a hidden thing can still throw a shadow into the picture or stand in the mirror floor. Leave those visible. Give enough `times`: every half second and more in a fast move. Things that move need their positions set for each time, so leave them out of the list. Very thin things can slip between the pixels.
- **Check:** the same still with and without, at the start, middle and end.

### 3. Draw call batching
- **Does:** joins many still things into one. Each call costs the processor time, however small the thing is.
- **Use:** `batch(group)` for things that stand still and share a material. For many equal shapes use instancing instead: it needs less memory.
- **Not:** for things that move alone or are switched on and off alone.
- **Careful:** what is joined is no longer culled one by one. The triangles went up in our test. Join by street or room, not the whole city. Find hidden things with `unseen()` before joining.
- **Check:** `gl.info.render.calls` fell and the still is identical.

### 4. Level of detail
- **Does:** draws far things with fewer triangles.
- **Use:** when a thing is much smaller in the picture than it was built for. Judge by its height in pixels: `pixels(size, distance, fov, H)`, then `level(levels, px)`. We used the fine shape from 60 pixels, a middle one from 14 and a rough one below. For things made in code build each level with fewer segments. For downloaded models use Decimate in Blender or `gltf-transform simplify`.
- **Not:** for the hero.
- **Careful:** a swap in the middle of a shot is seen as a jump. In a film choose one level for the whole shot, from the **nearest** distance. On a live page use `THREE.LOD` with a little hysteresis, so it does not flicker at the border.
- **Check:** the outline against a bright sky. It shows missing triangles first.

### 5. Billboard imposters
- **Does:** replaces a far object by a flat picture of it that turns to the camera.
- **Use:** for forests, crowds and parked cars in the distance: `imposters(gl, object, lights, spots)`. It photographs 16 sides under your lights.
- **Not:** near the camera, from above or below, for things that move their parts or when the light changes. Our cards cast no shadow, take no fog and do not show in depth like the real thing. Trees of 4 m from 50 m away, about 12 times their height, were fine in our test.
- **Careful:** the light is baked in. If a finished card is turned, its light turns too and some trees are lit from the wrong side. This happened in our first version. Ours now photographs four turned versions under the same light.
- **Check:** real and flat side by side. Light and dark sides agree. No jump between two views in a slow camera move.

### 6. Light baking
- **Does:** calculates light and shadow once and stores them as a picture on the surface.
- **Use:** for a still room with still lamps, above all on a live page or for many shots in one room. `bake.py` does it in Blender and writes the pictures and a comparison:
  `blender room.blend -b -P <skill>/blender/bake.py -- --out baked --size 2048 --samples 512`
- **Not:** when lamps, sun or furniture move. Not for shiny things: shine depends on the camera and is not stored. A person who walks through needs their own light and shadow.
- **Not in our engine:** it builds soft shadows by moving the light in every exposure. Baked light beside it means two kinds of shadow in one picture.
- **Measured:** the small test room took 12.2 s for a picture with Cycles. Baked, EEVEE draws it in 0.5 s. The baking took 11.7 s, so it pays from the second picture on.
- **Careful:** too few samples leave grain in the picture, seen in our test at 64. Too small a picture gives blurred shadows. Values brighter than white are cut off.
- **Check:** `before.png` beside `after.png`. No dark lines where walls meet.

### 7. Object pooling
- **Does:** makes sparks, drops or bullets once and uses them again. No new ones in each frame.
- **Use:** `const p = pool(300, make); p.show(count, place);` with places calculated from the time.
- **Not:** for more than some hundred small things. One `InstancedMesh` or `puffs()` is better, because each pooled thing is still its own call.
- **Careful:** a film must look the same when it starts in the middle. Never let a spark remember its last frame.
- **Check:** draw frame 100 alone and again after frames 1 to 99. Both are equal. `gl.info.memory.geometries` stays the same.

### 8. Mesh quantization
- **Does:** stores points with 16 bits and not 32. Files and memory shrink. The drawing is not faster in our test.
- **Use:** for downloaded models on a live page:
  `npx @gltf-transform/cli quantize in.glb out.glb` or, smaller, `npx @gltf-transform/cli meshopt in.glb out.glb`
  A test model of 1,328 KB became 760 KB and 213 KB. The second needs `loader.setMeshoptDecoder(MeshoptDecoder)`. For shapes made in code: `quantize(geometry)`.
- **Not:** for films. The file never travels, so there is nothing to win.
- **Careful:** the steps grow with the size of the object. Over 100 m one step is about 1.5 mm, over 10 km it is 15 cm. Split large ground first.
- **Check:** a close view of a smooth, shiny part. No steps in the highlight, no gaps between parts.

### 9. Trim sheets
- **Does:** puts many strips such as skirting, metal edge, brick and wood into one picture. Every part takes its strip.
- **Use:** for buildings, machines and sets with many edges. One picture means one material, so everything can be joined afterwards: `trim(geometry, strip, strips, repeat)`, then `batch()`.
- **Not:** for one hero object. It earns its own picture. Not for noise by position in the world, which needs no picture.
- **Careful:** strips repeat along their length only. Small mip levels mix neighbours, so `trim()` keeps 6% away from each edge. Leave the same colour there when you draw the sheet.
- **Check:** look from far away. No foreign colour along the edges.

### 10. Tree shaking
- **Does:** leaves unused code out of the page. It has nothing to do with trees in the picture.
- **Use:** for live pages. esbuild in `build.mjs` already does it. Import what you need from `three` and single files from `three/addons/...`.
- **Not:** for films. It changes loading time only, not the picture and not the drawing time.
- **Careful:** `window.THREE = THREE` or passing the whole library along keeps everything. A small scene had 743 KB that way and 532 KB without. The renderer itself is most of the rest.
- **Check:** build once with `metafile: true` and look at the largest entries.

### 11. Audio synthesis
- **Does:** calculates sounds and needs no file and no licence.
- **Use:** interface sounds, whooshes, risers, hits, drones and beats. It is already here: `sound.js` for effects and `make_beat.py` for music. See [sound made in code](../../sound-and-assets/SKILL.md#sound-made-in-code).
- **Not:** for real things such as rain, steps, doors, crowds and engines. Take a recording. Never for a voice.

### 12. Procedural generation
- **Does:** builds cities, stones, plants and patterns from rules and one number, the seed.
- **Use:** for everything there is a lot of and nobody looks at alone. `scatter()`, `foliage()`, `surf()` and `rnd(seed)` from the kit.
- **Not:** for the hero, a real place or a product. Those need their true shape.
- **Careful:** never `Math.random()` or the clock. Every frame and every restarted render must build the same world. Use a new `rnd(seed)` for each group, so one more stone does not move all the houses. Rules alone look even and dull: place the few things that matter by hand.
- **Check:** build twice with one seed and compare. Then try five seeds and choose the best.

## Which ones for this scene?

| Scene | First | Then | Leave out |
|---|---|---|---|
| One product | Nothing. Spend it on light | Quantization on a live page | All culling, imposters |
| Room | Baking on a live page | Trim sheet, batching | Imposters |
| Street or city | Procedural, instancing or batching | Occlusion for the shot, level of detail far away | Baking when cars have lamps |
| Forest, field | Instancing in squares | Level of detail, imposters at the back | Batching |
| Sparks, rain, confetti | Instancing or `puffs()` | A pool for a few large ones | Level of detail |
| Machine with many parts | Trim sheet, batching of still parts | Level of detail for bolts | Imposters |

## Order of work

1. Finish the look with one shot. Time a real frame.
2. Occlusion for that shot. Nothing in the picture changes.
3. Instancing and squares, then batching.
4. Level of detail, then imposters, only for what is small in the picture.
5. After each step the same still beside the last one. If the picture got worse, go back. A slower film is better than a poorer one.

`batch()` and `unseen()` were also tested inside our film engine with wet floor, steam and shadows: stills with and without them were equal to the eye (98 dB). The other helpers were tested in the plain renderer only.

## Prompt

```text
This scene is for a [film / live page on phones]. Print draw calls, triangles and the time of one frame first.
Name the one thing that costs most. Suggest one change from: culling, occlusion, batching, level of detail, imposters,
baking, pooling, quantization, trim sheet. Say what it could spoil. Make only that change behind a switch,
show the same frame before and after with the new numbers and keep everything else the same.
```
