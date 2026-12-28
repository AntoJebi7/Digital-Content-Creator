# Technical director and tester

Find the fault, name the cause, repair what is safe, render again, prove that it is gone. 136 of these 150 points are found by a script. 14 need eyes, because no number says that a shadow looks wrong.

```bash
blender film.blend -b -P scripts/qa.py -- --subject Cup --ground Ground,Road --moving Car          # before the render, seconds
blender film.blend -b -P scripts/qa.py -- --subject Cup --fix film-fixed.blend                     # repairs a copy, opens it again, compares
python scripts/qa_frames.py render/01-street --from 1 --to 120 --sheet look.jpg                    # after the render
python scripts/qa_frames.py --log render/01-street/log1.txt
python scripts/qa_frames.py --before old --after new --part 0.3,0.2,0.6,0.7                        # did the repair do what it should?
python scripts/qa_frames.py film.mp4 --size 1920x1080 --fps 24 --seconds 10 --cuts 3.0,6.5         # the finished film
```

## The order

1. **Look at the scene** with `qa.py`. Every line has a number from the table, the place, the cause and what to do.
2. **Repair.** `--fix` does only what cannot change the look on purpose: dead faces, turned faces, wrong colour space, scale, things that float. Everything else is your decision. It looks again after each round, up to three times.
3. **Render three pictures** of the shot: start, middle, end.
4. **Look at them** with `qa_frames.py --sheet`, then with your eyes, point by point from the list below.
5. **Compare** with the pictures from before. The faulty part must differ, the rest must not.
6. **A REPAIR that is left stops the film.** Either it is repaired or the user is told in plain words. A NOTE may stay when there is a reason.

The ground, moving things and figures are found alone. `--ground` and `--moving` are only for scenes where it guesses wrong. **The gate in `render_shots.py` runs all of this before each shot.** What must stay gets a reason in the plan: `"accept": {"70": "the post stands in the ground"}`.

## For your eyes

Go through the sheet and answer each one. "Looks fine" is not an answer.

- Has everything that stands a dark contact line below it? Does each shadow fall away from the same light?
- Are there bright lines in corners, stripes on smooth surfaces or dirty corners?
- Does the wet ground or the mirror show what stands above it?
- Does somebody in this picture do something that makes sense? How did each thing get there?
- Is it the same person, car and time of day in every shot?
- Is there anything a viewer would call strange within two seconds?

## All 150

*Repairs itself* means that `--fix` does it. The tests plant the fault, look for it and look again after the repair.

### Mesh and geometry

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 1 | Non-Manifold Geometry Detection | `qa.py` |  | Three or more faces on one edge. Open edges are normal on planes, so they are not reported |
| 2 | Degenerate Face Detection | `qa.py` | yes |  |
| 3 | Zero-Area Face Detection | `qa.py` | yes |  |
| 4 | Duplicate Vertex Detection | `qa.py` | yes | Only without UV map. With one, double points at seams are right |
| 5 | Duplicate Face Detection | `qa.py` | yes |  |
| 6 | Inverted Normal Detection | `qa.py` | yes |  |
| 7 | Self-Intersection Detection | `qa.py` |  |  |
| 8 | Mesh Overlap Detection | `qa.py` |  | Objects without physics |
| 9 | Z-Fighting Detection | `qa.py` |  |  |
| 10 | Loose Geometry Detection | `qa.py` | yes |  |
| 11 | Disconnected Mesh Detection | `qa.py` |  |  |
| 12 | Mesh Distortion Detection | `qa.py` with `--ground` |  | Stretching of the skin of a figure. For other things look at the stills |
| 13 | Geometry Clipping Detection | `qa.py` with `--ground` |  | The same as 8 and 65 |
| 14 | Incorrect Transform Detection | `qa.py` | yes |  |
| 15 | Non-Uniform Scale Detection | `qa.py` | yes |  |

### Material and texture

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 16 | Missing Texture Detection | `qa.py` |  |  |
| 17 | Broken Material Reference Detection | `qa.py` |  | An index that is too high is repaired, an empty slot is not |
| 18 | Missing Shader Node Detection | `qa.py` | yes |  |
| 19 | Incorrect UV Mapping Detection | `qa.py` | yes |  |
| 20 | UV Stretching Detection | `qa.py` |  |  |
| 21 | Texture Seams Detection | **Eyes** |  | Turn the object once in close-up |
| 22 | Texture Resolution Mismatch | `qa.py` |  |  |
| 23 | Incorrect Normal Map Detection | `qa.py` | yes |  |
| 24 | Incorrect Color Space Detection | `qa.py` | yes |  |
| 25 | Material Compatibility Validation | `qa.py` | yes |  |
| 26 | Transparency Sorting Errors | `qa.py` | yes |  |
| 27 | Shader Compilation Errors | `qa_frames.py` |  | From the log |
| 28 | Texture Flickering Detection | `qa_frames.py` |  |  |
| 29 | Material Inconsistency Detection | `qa.py` |  |  |

### Character and rig

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 30 | Incorrect Bone Weight Detection | `qa.py` | yes |  |
| 31 | Weight Painting Error Detection | `qa.py` |  | Weights far from their bone |
| 32 | Bone Deformation Detection | `qa.py` |  |  |
| 33 | Bone Scale Drift Detection | `qa.py` |  |  |
| 34 | Broken Constraint Detection | `qa.py` |  |  |
| 35 | Incorrect Joint Rotation Detection | `qa.py` with `--ground` |  | Knees |
| 36 | Skeleton Mapping Errors | `qa.py` |  |  |
| 37 | Character Mesh Clipping | `qa.py` | hands | Every body part against every thing, in every picture. A hand in the own body is repaired. A hit: `character.hit` |
| 38 | Facial Deformation Errors | **Eyes** |  | Look at open mouth, closed eyes and smile in close-up |
| 39 | Lip Sync Misalignment | `qa.py` |  | `qa.lips(face, key, voice.wav, first, last)`: how many pictures too late or early |
| 40 | Foot Sliding Detection | `qa.py` | gliding | Gliding without steps is repaired. Skating feet: `character.walk` on this ground |
| 41 | Foot Ground Penetration | `qa.py` |  | `character.walk` on this ground |
| 42 | Character Ground Floating | `qa.py` |  | Also one foot that never comes down. `character.walk` on this ground |
| 43 | Hand-to-Object Alignment Errors | `qa.py` | yes | Hands in walls, body or face. `qa.grip(rig, bone, thing, first, last)`: distance and slipping |
| 44 | Character Pose Discontinuity | `qa.py` |  |  |
| 45 | Root Motion Errors | `qa.py` | stiff body | Only the arm moves and the body is stiff or the hips jump. Skating is 40 |

### Physics and simulation

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 46 | Rigid Body Collision Errors | `qa.py` |  |  |
| 47 | Collision Tunneling Detection | `qa.py` | yes |  |
| 48 | Physics Jitter Detection | `qa.py` |  | For everything that trembles, not only physics |
| 49 | Unstable Simulation Detection | `qa.py` |  |  |
| 50 | Cloth Penetration Detection | `qa.py` |  | Tested without gravity |
| 51 | Cloth Self-Collision Errors | `qa.py` | yes | Turns self collision on, then bake again |
| 52 | Hair Collision Errors | `qa.py` |  |  |
| 53 | Fluid Leakage Detection | `qa.py` |  | The rule is tested with numbers, not with a real simulation |
| 54 | Fluid Mesh Artifacts | **Eyes** |  | Holes, drops as thick as plums: more detail |
| 55 | Particle Clipping Detection | `qa.py` |  |  |
| 56 | Smoke and Fire Flickering | `qa_frames.py` |  |  |
| 57 | Simulation Cache Corruption | `qa.py` |  | Fluid folders: missing or empty files. Not tested with a real broken bake |
| 58 | Stale Simulation Cache Detection | `qa.py` |  |  |
| 59 | Gravity and Physics Scale Validation | `qa.py` | yes | Also drops that hang in the air |
| 60 | Object Collision Interpenetration | `qa.py` |  |  |

### Place and scene logic

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 61 | Floating Object Detection | `qa.py` | yes |  |
| 62 | Ground Penetration Detection | `qa.py` | yes |  |
| 63 | Road Connectivity Validation | `qa.py` |  |  |
| 64 | Path Accessibility Validation | `qa.py` |  | `--walk "0,0>12,4"`: looks for a real way on foot |
| 65 | Vehicle Route Validation | `qa.py` |  | Road, direction, wheels and braking of each car. Width for a car: `walk_to(wide=2, cell=.5)` |
| 66 | Building Entrance Accessibility | `qa.py` |  | `--door "3,1"` |
| 67 | Door and Window Clearance Validation | `qa.py` |  |  |
| 68 | Staircase Geometry Validation | `qa.py` |  |  |
| 69 | Terrain and Road Intersection Detection | `qa.py` |  |  |
| 70 | Object Placement Logic Validation | **Eyes** |  | Things in each other. Whether it makes sense needs eyes |
| 71 | Character-Environment Interaction Validation | `qa.py` with `--ground` |  | Hands, feet and body by code, sense by eye |
| 72 | Obstacle Detection | `qa.py` |  | What stands on the way |
| 73 | Scene Spatial Consistency Validation | `qa.py` |  |  |
| 74 | Real-World Scale Validation | `qa.py` |  | By the name of the object: chair, door, car and 25 more |
| 75 | Object Reachability Validation | `qa.py` |  | The same way search as 64, up to the thing |

### Camera

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 76 | Camera Geometry Intersection Detection | `qa.py` |  |  |
| 77 | Camera Clipping Detection | `qa.py` | yes |  |
| 78 | Subject Cut-Off Detection | `qa.py` |  |  |
| 79 | Accidental Object Occlusion Detection | `qa.py` |  |  |
| 80 | Camera Focus Accuracy Validation | `qa.py` |  |  |
| 81 | Depth-of-Field Artifact Detection | **Eyes** |  | Halos at sharp edges |
| 82 | Motion Blur Artifact Detection | `qa.py` | yes | Shutter above one picture, wheels torn by too few steps. Smears by eye |
| 83 | Camera Shake Discontinuity | `qa.py` |  |  |
| 84 | Camera Path Collision Detection | `qa.py` |  |  |
| 85 | Shot Framing Consistency | `qa.py` |  | Too small in the picture. The feeling of a series by eye |
| 86 | Aspect Ratio Composition Validation | `qa.py` |  | `--also 1080x1080,1920x1080` |
| 87 | Unwanted Camera Exposure Changes | `qa.py` |  | Keys in the scene and jumps in the pictures |

### Light and rendering

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 88 | Light Leakage Detection | **Eyes** |  | Bright lines where walls meet: walls at least 10 cm thick |
| 89 | Shadow Acne Detection | **Eyes** |  | Stripes on lit surfaces |
| 90 | Shadow Peter-Panning Detection | `qa.py`, **Eyes** | yes | The script finds shadows lost by a full store. By eye: the shadow begins beside the foot |
| 91 | Missing Shadow Detection | `qa.py` | yes | Shadow turned off at a lamp or object |
| 92 | Incorrect Reflection Detection | **Eyes** |  | Mirror picture from the wrong side |
| 93 | Reflection Mismatch Detection | **Eyes** |  | Wet ground must show the same lamps |
| 94 | Firefly Artifact Detection | `qa.py`, `qa_frames.py` | yes | Dots from fine bumps, dots in shadows, points that jump. Rain, snow and sparks look alike, so in a finished film it is a note |
| 95 | Overexposure Detection | `qa_frames.py` |  |  |
| 96 | Underexposure Detection | `qa_frames.py` |  |  |
| 97 | Denoising Detail Loss Detection | **Eyes** |  | `tune.py` measures the detail that is kept |
| 98 | Volumetric Noise Detection | **Eyes** |  | Grain that crawls in fog: more samples or steps |
| 99 | Bloom Overexposure Detection | `qa_frames.py` |  | With 95, then look at lamps |
| 100 | Lighting Flicker Detection | `qa_frames.py` |  |  |
| 101 | Ambient Occlusion Artifacts | **Eyes** |  | Dark dirt in corners |
| 102 | Color Banding Detection | `qa_frames.py` |  | Written with 16 bit it goes away |
| 103 | Color Management Inconsistency | `qa.py` |  |  |

### Animation and time

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 104 | Animation Flicker Detection | `qa_frames.py` |  | One place that flickers, with where it is |
| 105 | Frame-to-Frame Discontinuity | `qa_frames.py` |  | In pictures |
| 106 | Sudden Position Jump Detection | `qa.py` |  |  |
| 107 | Sudden Rotation Jump Detection | `qa.py` |  |  |
| 108 | Object Teleportation Detection | `qa.py` |  |  |
| 109 | Animation Stuttering Detection | `qa.py` |  |  |
| 110 | Frozen Animation Detection | `qa.py` | yes | Also figures that stand like statues |
| 111 | Duplicate Frame Detection | `qa_frames.py` |  |  |
| 112 | Motion Trail Artifacts | **Eyes** |  | Rain and lights with long tails |
| 113 | Temporal Geometry Consistency | `qa_frames.py` |  | After a repair: did anything else change? |
| 114 | Animation Loop Discontinuity | `qa.py` |  |  |
| 115 | Keyframe Interpolation Overshoot | `qa.py` | yes |  |
| 116 | Motion Blur Across Cut Detection | `qa.py` |  |  |
| 117 | Object Disappearance Detection | `qa.py` |  |  |
| 118 | Character Identity Consistency | **Eyes** |  | Same face, clothes and size in every shot, side by side |

### Rendered output

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 119 | Missing Frame Detection | `qa_frames.py` |  |  |
| 120 | Corrupted Image Detection | `qa_frames.py` |  |  |
| 121 | Black Frame Detection | `qa_frames.py` |  |  |
| 122 | White Frame Detection | `qa_frames.py` |  |  |
| 123 | Near-Black Frame Detection | `qa_frames.py` |  |  |
| 124 | Incorrect Frame Resolution | `qa_frames.py` |  | Pictures and film |
| 125 | Incorrect FPS Validation | `qa_frames.py` |  |  |
| 126 | Frame Count Validation | `qa_frames.py` |  |  |
| 127 | Video Duration Validation | `qa_frames.py` |  |  |
| 128 | Audio-Video Synchronization | `qa_frames.py` |  | Length, start and `--hits 1.5,3.0` for a sound that belongs to an action |
| 129 | Audio Clipping Detection | `qa_frames.py` |  | Flat tops |
| 130 | Audio Silence Detection | `qa_frames.py` |  |  |
| 131 | Color Space Export Validation | `qa_frames.py` |  | Found a real fault in our own export on the first day |
| 132 | Alpha Channel Validation | `qa_frames.py` |  |  |
| 133 | Video Container Integrity | `qa_frames.py` |  |  |
| 134 | Final Render Decode Validation | `qa_frames.py` |  | Damage inside one picture can still slip through |

### Project and automation

| | Point | Found by | Repairs itself | Note |
|---|---|---|---|---|
| 135 | Missing External Asset Detection | `qa.py` |  |  |
| 136 | Broken File Path Detection | `qa.py` |  |  |
| 137 | Missing Font Detection | `qa.py` |  |  |
| 138 | Missing Linked Library Detection | `qa.py` |  |  |
| 139 | Add-on Dependency Validation | `qa.py` |  | Nodes that are not known here |
| 140 | Blender Version Compatibility | `qa.py` |  |  |
| 141 | Python Script Exception Detection | `qa_frames.py` |  | From the log |
| 142 | Background Render Failure Detection | `qa_frames.py` |  | From the log |
| 143 | Render Memory Leak Detection | `qa_frames.py` |  | From the log |
| 144 | GPU Memory Overflow Detection | `qa_frames.py` |  | From the log. Before the render `tune.py --look` compares the need with the card |
| 145 | Dependency Graph Update Validation | `qa.py` |  | The same picture reached from two sides |
| 146 | Modifier Evaluation Errors | `qa.py` |  |  |
| 147 | Unpacked Asset Detection | `qa.py` | yes |  |
| 148 | Project Save Integrity Validation | `qa.py` |  | The repaired copy is a new file. The original stays byte for byte |
| 149 | Project Reopen Validation | `qa.py` |  | Opened in a second Blender and compared |
| 150 | Random Seed Reproducibility Validation | `qa.py` |  | `qa.state(frames)`: same seed, same number |

## What it cannot do

- It does not judge taste or realism.
- The tests use small made scenes. On a large scene with millions of faces some checks are skipped or sampled, because they would take too long.
- Hair from old particle systems, soft bodies and smoke are not checked before the render, only in the pictures.
- Overlapping things are often right, such as a post in the ground. That is why it is only a note.
- On EEVEE and Cycles, not on other render engines.
