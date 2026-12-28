# Film, layers, editing and AI: when to use each one and when not

Part 2 of the [concepts](blender-concepts.md). **B** is Blender, **T** a live page, **V** the video and AI side. **Tested** means it was run by us.

## 8. Compositing and visual effects

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Alpha Compositing | B, V | 3D over footage or a page | Dark edges: wrong kind of alpha | Film Transparent, PNG or EXR, Alpha Over with the right premultiply |
| Cryptomatte | B | Change one object after the render | Glass: it only knows the front | Tested: `mask` picks an object by name |
| Render Pass Compositing | B | Tune light, shine and color without a new render | Simple shots | Tested: `passes`. The parts give the same picture again |
| Z-Depth Compositing | B | Fog or blur after the render | Hair and glass edges | Use the Mist pass for fog. Real lens blur in the render is cleaner |
| Glare Effects | B | Lamps, sun on chrome, night | White cloth, words, everything | Glare node, Bloom, threshold above 1 |
| Lens Flare | B, V | The sun or a lamp is truly in the picture | Clean brands. It looks dated fast | Weak, follows the lamp, goes when the lamp is covered |
| Chromatic Aberration | B, V | A trace at the edge for a filmed look | Words and logos | Lens Distortion node, dispersion under .01 |
| Film Grain | B, V | The last step, hides bands in the sky | Before enlarging or interpolation | Fine, changing each frame, less in white |
| Screen Space Distortion | B, T, V | Water on the lens, glass, a wave through the picture | Over words | Displace node with a moving picture |
| Heat Distortion | B, T, V | Fire, road in summer, engine | Without a hot thing in the picture | Slow upward noise, only near the heat |
| Shockwave Effects | B, T, V | One explosion or arrival | More than once | A ring that bends the picture for 6 to 12 frames |
| Particle Trails | B, T | Sparks, magic, fast small things | Heavy real things | Points with their earlier places joined to a curve |
| Motion Trails | B, V | Sport, dance, showing a path | Every move | Earlier pictures under the new one, fading |
| Light Rays | B, T | Window, forest, stage with haze | Without anything that cuts the light | Real volume and shadow. A false glow only far away |
| Green Screen Keying | B, V | A filmed person in another place | Bad light on the screen | Keying node, clean the spill, match light direction and grain |
| Masking & Rotoscoping | B, V | One thing in footage must be separated | When cryptomatte can do it | Masks in the clip editor, keys on extremes first |
| Color Separation | B, V | Glitch, print look, two color graphics | Real scenes | Separate Color, move the parts by a few pixels |
| Digital Glitch Effects | V, B | Technology, break, one cut | More than 4 to 8 frames, serious topics | Shifted blocks and color parts, from a seed |
| Color Grading | B, V | Always as the last small step | To save bad light | AgX for real light. Neutral first, then mood, then compare all shots side by side |

## 9. Video generation and editing

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Storyboarding | V | More than one shot | | One plain picture for each shot. [film-drafts](../../film-drafts/SKILL.md) makes it move |
| Scene Blocking | B, V | Before any material | | Boxes, final camera, final timing. Agree on it |
| Shot Composition | V, B | Every shot | | Who, where, what changes. One purpose each |
| Scene Transitions | V | Time or place changes | Decoration | By meaning, [film-craft](../../film-craft/SKILL.md) has 35 |
| Match Cuts | V, B | Two things with the same form or movement | When it needs explaining | Same place, size and direction on both sides of the cut |
| Seamless Looping | B, V | Web backgrounds, short posts | Stories | Move noise in a circle, last picture is one before the first |
| Temporal Consistency | B, V | Always | | All from the frame number or a seed. No flicker from noise or denoising |
| Frame Interpolation | V | Slow camera moves, 24 to 48 pictures, saving time | Fast hands, wheels, rain, words, cuts | Render every second frame, then RIFE or FFmpeg `minterpolate`. Work shot by shot. Look at each new frame of the fastest moment |
| Motion Continuity | V, B | Movement goes on over a cut | | Same direction and speed on both sides |
| Scene Sequencing | V, B | Order of shots | | Wide, closer, detail, result. Then remove one |
| Timeline Synchronization | V, B | Several files must agree | | One JSON with all times, read by scene, sound and words |
| Audio Synchronization | V, B | Hits, steps, beats | | Frame is second times fps. Tested: `sound`. Beats with `find_beats.py` |
| Audio-Video Synchronization | V | The finished file | | `check_film.py` compares the lengths. Look at one hit frame by frame |
| Sound Design | V | Always | | Room, movement, contact, music. [sound-and-assets](../../sound-and-assets/SKILL.md) |
| Foley Effects | V | Hands, cloth, steps | Drawn films may use made sounds | Recorded, on the contact frame, very low |
| Cinematic Pacing | V | Every film | | Fast needs slow beside it. Hold the result for at least a second |
| Multi-Shot Generation | B, V | A story | One idea in ten seconds may be one shot | One place, several cameras. A shot is a small file of its own |
| Multi-Shot Continuity | B, V | Two shots of one place | | Same light direction, props, weather and time. Compare stills in a row |
| Automatic Video Editing | V, B | Many clips, many versions | The final choice of the best shot | [video-use](../../video-use/SKILL.md), FFmpeg or Blender's sequencer |

## 10. AI and procedural workflow

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Text-to-Scene Generation | B, V | The user says only what they want | | The eight steps in [SKILL.md](../SKILL.md) |
| Image-to-Scene Reconstruction | B, V | A photo shall become a place | A turn around it: the back is unknown | Match lens and horizon, boxes first, then camera projection |
| Image-to-3D Reconstruction | V, B | Side objects from one picture | The client's product: ask for real data. Check the licence for paid work | See the note below |
| Prompt-to-Geometry | B, V | Simple objects by script | Organic heroes | Python with real sizes, one check still from three sides |
| AI-Assisted Texturing | V, B | Surfaces without a stock picture | Labels, logos, words | Make it flat lit and seamless, then build roughness by hand |
| AI-Assisted Rigging | V, B | Many side characters | The hero's hands and face | Rigify first. Test: bend all joints to the limit |
| Reference Image Matching | V, B | The user shows a picture | Copying a protected design | Same lens, horizon, light side, then colors. Put both side by side |
| Scene Understanding | V, B | Before changing a foreign file | | List objects, sizes, cameras and lights first, render one still |
| Automated Camera Placement | B, T | First framing, many products | The final emotional shot | Tested: `camera` fits any subject in any ratio |
| Automated Lighting | B, T | First light, many products | Night and story scenes | Tested: `light` |
| Automated Scene Planning | V, B | Always | | Shot list with purpose, time, camera, subject before any code |
| Intelligent Technique Selection | V, B | Always | | The table in [SKILL.md](../SKILL.md). Each technique needs a reason in the scene |
| Procedural Storytelling | V, B | Many versions from data | One important film | Fixed beats, changing content. A person reads each one |
| Procedural Asset Generation | B, T | The many: stones, books, windows | The one | Rules with 3 to 6 numbers and a seed |
| Deterministic Scene Generation | B, T | Always | | Same input, same picture. Tested by running twice |
| Seed-Based Randomization | B, T | All variety | `random` without a seed, the clock | One seed for each group |
| Batch Scene Generation | B, V | Sizes, languages, products | Before one version is approved | One script, a list of values, a sheet with a still of each |
| Batch Rendering | B | Several shots or versions | Two at once on one card | Tested: [render_shots.py](../scripts/render_shots.py) |
| Automated Scene Validation | B | Before each long render | It does not judge beauty | Tested: [check_scene.py](../scripts/check_scene.py) |
| Frame Validation | B, V | After each render | | Black, broken and missing pictures. Tested: `render_shots.py`, `check_film.py` |
| Asset Pipeline Automation | B, T, V | The same steps for many files | Three files | Import, scale to metres, check, name, thumbnail |

**Making 3D from a picture, looked up on 28 December 2026 and not run by us.** TRELLIS.2 from Microsoft is MIT itself. Reports say it uses two NVIDIA parts that are for research only, so paid work needs a check. Reports name 16 GB of graphics memory as the least for the full version. Hunyuan3D has a licence of its own that leaves out the EU, the UK and South Korea. TripoSR is smaller and MIT. Read the licence file on the day you use it. None of them is needed for this skill.

## 11. Running a production

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| End-to-End Production Pipeline | V, B | Every film | | Plan, blocks, look, movement, check, render, sound, check |
| Scene State Management | B, V | Things change between shots: open, empty, broken, wet | | A table: shot, time of day, each prop and its state. Scripts read it |
| Character Consistency | B, V | One person in several shots | | One file for the person. Height, hair, clothes, side of the watch in a table |
| Object Consistency | B, V | A product or prop in several shots | | One linked file, never a second copy |
| Asset Discovery | V | Before building | Files without a licence page | Poly Haven (CC0) first, [sources](../../sound-and-assets/references/sources.md) |
| Asset Management | V, B | More than ten files | | One folder for each: file, maker, licence, link, size in metres |
| HDRI Management | B, T | Outdoor light, things that mirror | The picture as visible background at low size | 4K for mirrors, 1K for light. Turn it until the sun fits. Note time and place |
| Texture Library Management | B, T | Many materials | | Folder for each surface, same names: color, rough, normal, height, true width in metres |
| Render Queue Management | B | More than one shot | | Tested: `render_shots.py`, one after the other |
| Render Recovery | B | A stop or a crash | | Tested: run the same command again, only missing pictures are made |
| Checkpoint Rendering | B | Every render over ten minutes | Never render straight to MP4 | Tested: each picture is a file of its own and is only named when complete |
| Automated Error Recovery | B | Nights without a person | The same error three times: stop and read the log | Tested: up to three tries, later ones free the memory after each picture |
| Animation Validation | B, V | Before the final render | | Small version with all frames. Sliding feet, jumps, things through things, robots |
| Physics Validation | B, T | Every simulation | | At rest at the end, nothing sinks in, two runs equal. Tested: `rigid`, `cloth` |
| Final Video Quality Assurance | V | Before anybody sees it | | Tested: [check_film.py](../scripts/check_film.py), then watch it with and without sound |

## The fifteen to know first

| Order | Concept | State here |
|---|---|---|
| 1 | Geometry Nodes | Tested |
| 2 | Rigging & IK, in full Rigging & Inverse Kinematics | IK tested, full persons not |
| 3 | Camera Tracking | Tested on a made clip, not on real footage |
| 4 | Cinematic Composition | Camera fit and thirds tested |
| 5 | Rigid Body Simulation | Tested |
| 6 | Cloth Simulation | Tested |
| 7 | Fluid Simulation | Tested at low detail |
| 8 | Global Illumination | Tested |
| 9 | PBR Materials | Tested with plain values, not with picture sets |
| 10 | Texture Baking | Tested |
| 11 | Cryptomatte | Tested |
| 12 | Render Pass Compositing | Tested |
| 13 | Temporal Consistency | Rule, checked with `check_film.py` |
| 14 | Frame Interpolation | Not tested by us |
| 15 | Automated Scene Validation | Tested |
