---
name: blender-film
description: Turns a plain wish into a finished 3D film made in Blender. The user only says what they want to see, such as a rainy street at night, a product turning in soft light, boxes that fall over, a zombie on a road, a car driving to a house in the forest or a beautiful ten second video. The skill plans the shots, chooses the techniques that this scene needs, finds free models with their licence, repairs them, makes figures walk with their feet on the ground, builds roads that reach the house, uses tested blocks for cloth, liquid, fire, camera and light, checks the scene before the render and the film after it, and continues after a crash. Also explains more than 200 3D and film concepts with when to use each one and when not. Use when the user wants a 3D scene, 3D animation, simulation or a realistic film that is not a recording, or asks which 3D technique fits.
---

# Blender film

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md).

**Is the wish unclear or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

**The user says what. You decide how.** They never have to say lighting, UV, PBR, fog or samples. Do not ask them about these words either. Ask only what changes the film and cannot be guessed: where it will be shown, the length, the product or logo files.

## First: is Blender the right place?

| The wish | Make it with |
|---|---|
| Real light, glass, people, rooms, cloth, liquid, fire, a street | Blender, this skill |
| Letters, dominoes and parcels with weight, in a graphic look | [physics-scenes](../physics-scenes/SKILL.md), quicker |
| One object or a camera move with few materials, or a live page | three.js in [cinematic-3d](../cinematic-3d/SKILL.md) |
| Flat graphics, words, app screens | [promo-video](../promo-video/SKILL.md) or [video-studio](../video-studio/SKILL.md) |
| Filmed footage | [video-use](../video-use/SKILL.md), Blender only for things put into it |

## The eight steps

1. **Understand.** Write three lines: what the viewer sees, what they feel, what has changed at the end. Note the place, time of day and weather, even if the user did not say them. Then the fact sheet of [science.md](references/science.md): real size, weight, speed and force of everything that appears.
2. **Plan.** A shot list: name, seconds, camera from and to, subject, purpose. Then a list of techniques. **Each technique needs a reason that can be seen in this scene.** Without a reason it goes out. Three to seven are normal for a shot.
3. **Build.** Ask of every thing who uses it and how it is reached: [scene-logic.md](references/scene-logic.md). Search free models before building your own: [assets.md](references/assets.md). Grey boxes first, real sizes in metres, the final camera. Look at one still. Then materials and light.
4. **Cinematic effects.** One at a time, weak, with a still before and after. If nobody sees the difference, remove it.
5. **Optimize.** Copies as instances, hide what the shot does not see: [faster-scenes.md](../cinematic-3d/references/faster-scenes.md). Then `tune.py` finds the fastest settings on this computer that still look the same: [adaptive-rendering.md](references/adaptive-rendering.md)
6. **Simulate.** Low detail until the movement is right, then bake, then render.
7. **Render.** `render_shots.py`, first with `--test`. **It is a strict gate:** each shot is checked first and is not rendered while a REPAIR is left, unless the plan gives a reason. Tell the user the expected time before the full render, when it is more than a few minutes.
8. **Validate and repair.** `qa.py` before the render, `qa_frames.py` on the pictures, the log and the film: 150 points in [qa.md](references/qa.md). Repair, render the same pictures again, compare. `world.py --look` shows the whole scene from six sides. Then look at the stills yourself. A REPAIR that is left is mended or told, never passed over.

## From a wish to techniques

| The user says | Needed | Often good | Leave out |
|---|---|---|---|
| "A cinematic rainy street" | Night lamps, wet ground with puddles, rain from the frame number, thin fog, slow push | Reflected signs, a person from behind, bloom on lamps, a drop on the lens once | Fluid simulation, orbit, lens flare, shake |
| "A realistic product animation" | True form and label, three lights, soft shadow, 85 mm, slow turn of 20 to 60 degrees | Focus pull to a detail, cloth pulled off, light sweep | Fog, particles, dutch angle, grain |
| "A 3D physics simulation" | Rigid bodies, true sizes, baked, quiet camera, a sound on each hit | Slow motion at the hit, dust | Depth of field that hides the action, more than one trick |
| "A beautiful ten second video" | One place, one light idea, one movement, a clear end picture | Three shots: wide, close, result. Atmospheric depth | Everything else. Beauty comes from fewer things |
| "A real looking car film", "a photoreal machine" | True size, coat with weak flakes, one sky and one sun, wheels that turn by distance, near trees that are real: [photoreal-vehicle.md](references/photoreal-vehicle.md) | Cuts on the beat, grey model turning real, leaves or water in its wind | A sky picture as the moving background, effects before the car looks right |
| "A house or a room" | Global illumination, window light, 24 to 35 mm, straight vertical lines, eye height | Curtain moving, dust in a beam, day to evening | Shake, bloom, extreme lens |
| "A car drives to a house in the forest" | Road to the door, level ground, no trees on it, a place to park, wheels that roll | Dust, headlights, a light in the window | A car that slides over grass |
| "Nature, forest, mountain" | Terrain, scattered plants in groups, sky light, far things paler | Wind, slow cloud shadow, birds far away | Studio light, equal spacing |
| "Pour, splash, drink" | Liquid at detail 128 or more, thin glass, bright back light | Drops on the glass, slow motion | Fog, dark ground, many props |
| "Fire, explosion" | Fire simulation, warm lamp that flickers, smoke, late sound | One wave through the air, light shake after the hit | A second explosion |
| "A character walks or speaks", "a zombie on the road" | Ready rigged person, recorded walk, feet fixed to the ground: [characters.md](references/characters.md) | Seen from behind, hands, shadow | Close-up of the face if it is not good enough |
| "Put this 3D thing in my clip" | Camera tracking, same light direction, shadow catcher, same grain | Lens distortion from the clip | A clip with zoom or strong blur |

"Give me prompts for this": [blender-realistic-video.md](../../docs/prompts/blender-realistic-video.md), a sheet to fill in, three main prompts and short ones for repairs.

All concepts with when, when not and how: [scene](references/blender-concepts.md) and [film, layers, editing, AI](references/blender-concepts-video.md). Look up the ones on your list. Do not read them as a to-do list.

## Checked without being asked

Users say "no glitches" at most. They never name a sliding foot, a hand in a wall or dots on wet ground. So every film with a figure, a vehicle, rain or shiny ground goes through [body-physics.md](references/body-physics.md): what it looks like, its term, its cause and the function that repairs it.

## Tested blocks

[blocks.py](scripts/blocks.py) for Blender 5.3. Each block has a test that measures something and not only that it ran.

| Block | What it gives | What the test measured |
|---|---|---|
| `scatter` | Copies on a surface | 235 copies, another seed another picture |
| `limb` | Bones whose tip follows a target | 0.17 mm away from it |
| `rigid`, `cloth` | Falling and stacking, covering | Four boxes stand still, no cloth point inside the ball |
| `fluid` | Liquid, smoke, fire | Surface and flame exist, at detail 32. Smoke alone not tested |
| `camera`, `three_point` | Fits any subject in tall, wide and square | Fills 70% in all three, key side brighter |
| `dolly_zoom`, `on_path`, `shake` | Camera moves | Subject keeps its size, stays in the middle |
| `track` | Camera from a clip | 0.35 pixels error on a clip we made, the same in 12 runs, not on real footage |
| `object_mask`, light layers | Change one object after the render | Mask clean, layers add up to the same picture |
| `loudness` | One value for each frame from a sound | All beats found within one frame |
| `pbr` | Real materials | Plain values. Picture maps and triplanar not tested |
| [assets.py](scripts/assets.py), [model.py](scripts/model.py) | Free models with licence proof, import, repair | A real model broken in six ways, all six repaired |
| [character.py](scripts/character.py) | Rig, retargeting, walking on any ground | On stairs a foot slid 39 cm before and 0 after |
| [hands.py](scripts/hands.py) | Hands that stop at walls and at the body, hold a wheel, eat | Nothing deeper than 2 cm, eating ends 3.5 cm from the lips |
| [motion.py](scripts/motion.py) | Laws of movement for people, zombies, cars, falling things and drops, with repairs | Stiff, gliding and sliding ones found, right ones quiet |
| [qa.py](scripts/qa.py), [qa_frames.py](scripts/qa_frames.py) | Finds faults, names the cause, repairs what is safe, proves it | Over 100 planted faults and clean scenes: all found, clean ones quiet |
| [world.py](scripts/world.py) | Road, driving, check of the whole scene | Wheels at most 1.5 cm from the road, also with two real vehicles, four planted faults found |

```bash
blender -b --factory-startup -P scripts/blocks.py -- --test all        # seconds, tiny pictures
blender street.blend -b -P scripts/check_scene.py -- --subject Cup     # before each long render
blender street.blend -b -P scripts/tune.py -- --minutes 30             # writes a faster copy and a comparison
python scripts/render_shots.py film.json --test                        # three small pictures for each shot
python scripts/render_shots.py film.json                               # run it again after a stop, it goes on
python scripts/check_film.py render/film.mp4 --seconds 10 --size 1080x1920 --cuts 3.0,6.5
```

A finished rainy courtyard in eight steps with fog, wet ground and a grade is in [blender-steps.md](../cinematic-3d/references/blender-steps.md). A film with several shots, cars and people is in [action-film.md](../cinematic-3d/references/action-film.md).

## Rules that saved us time

- Everything depends on the frame number or a seed. Then one broken picture can be made again alone.
- One Blender at a time on one graphics card. `render_shots.py` refuses a second.
- Never render straight to MP4. Single pictures survive a crash.
- `check_scene.py` finds missing files, a hidden subject and unbaked physics. It cannot see that a scene is boring.
- Ask before a render that takes longer than a few minutes.
- Say which parts are simulated, bought, downloaded or made by AI.

## Needs

Blender 5.3, Python 3.10 or newer, FFmpeg, `pip install opencv-python numpy`. No account and no key.
