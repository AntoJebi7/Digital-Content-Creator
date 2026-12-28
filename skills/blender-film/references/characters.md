# Characters: rig, walk, stand on the ground

A figure that floats, sinks or skates is the first thing a viewer sees. [character.py](../scripts/character.py) puts the feet on the real ground, at every frame, on roads, slopes, bumps and stairs.

```python
import character as ch
ch.walk(rig, path=[(0, 0), (4, 1), (9, 0)], ground=[terrain, road], start=1, end=120)               # any figure that has a walk
ch.walk(rig, path, ground, 1, 120, zombie=True)                                                      # leans, drags a leg, arms in front
print(ch.check(rig, ground, 1, 120))                                                                 # problems: [] means it stands well
```

**The zombie on the road.** Model with [assets.md](assets.md), then `walk(..., zombie=True)` on terrain **and** road together, then `check`, then `touches(rig, [car, wall], frame)`. For a crowd give each one another start, speed and lean.

**Game models** often hang the feet on the root bone and not on the leg. `walk` notices that, joins them and writes the movement again, so it stays the same. Found with a free zombie from [Quaternius](https://poly.pizza/m/VlXjG0N8Eg), CC0. Models whose leg is a single bone cannot walk on uneven ground: choose another one.

Hands, stiff bodies, statues and hits: [body-physics.md](body-physics.md).

## What `walk` does

1. Finds legs, arms and spine by the shape of the skeleton, so names do not matter. Two legs or four.
2. Reads from the recorded walk how fast the feet say the figure moves. The body then travels at exactly that speed. A wrong speed is the usual cause of skating.
3. While a foot stands, the point that touches does not move, also when the foot rolls from heel to toe.
4. The foot is put on the ground below it and tilted with it. On stairs it looks for a flat place.
5. The hips go down when a leg would not reach. The knee bends to its own side.
6. In the air the foot stays above the ground.

## Measured

| Figure | Ground | Sliding before | after | Sinking before | after |
|---|---|---|---|---|---|
| Made person, 1.75 m | Slope of 20% | 4.4 cm | 0.1 cm | 5.5 cm | 0.4 cm |
| Made person | Bumps | 3.3 cm | 0.2 cm | 1.8 cm | 0.4 cm |
| Made person | Stairs, 16 cm | 39 cm | 0 | 16 cm | 0.5 cm |

Before is the same walk moved along the path at the right speed without foot correction. Two sample models from the [Khronos collection](https://github.com/KhronosGroup/glTF-Sample-Assets) were tried too: Cesium Man (Cesium, CC BY 4.0) and Fox (tomkranis, @AsoboStudio and @scurest, CC BY 4.0), neither is part of this repo. Both walk well on bumps. **Stairs depend on the length of the leg.** Cesium Man passes when a step is 15% of his leg, which is 13 cm for a grown person. At 18% and more a foot slides 3 to 4 cm. The fox does not pass on any stairs: use a recorded climb for animals.

## Rig and skeleton

| Concept | How | State |
|---|---|---|
| Automatic Character Rigging | `rig_human(mesh)`: upright, arms out, facing -Y | Tested on a made person |
| Skeleton Detection | `skeleton(rig)` | Tested on three skeletons |
| Humanoid Rig Detection | Two legs that reach the ground | Tested |
| Creature Rig Detection | Four legs | Tested on a fox |
| Automatic Bone Mapping | `names(rig)`: shared names such as `thigh_r` | Tested for humans. Skeletons with twist bones may need a map by hand |
| Armature Generation | 19 bones placed from slices of the body | Tested |
| Automatic Skin Weight Binding | Blender's automatic weights, then `fix_weights` | Tested |
| Weight Painting | By hand in Blender, for shoulders and hips seen close | Knowledge |
| Weight Normalization | At most four bones, sum 1 | Tested |
| Weight Transfer | `copy_weights(body, shirt, rig)` | Tested |
| Weight Painting Correction | Points without a bone take the weights next to them | Tested |
| IK / FK Rigging | IK for feet and hands that touch something, FK for arms that swing | IK by calculation, tested |
| Control Rig Generation | Rigify comes with Blender | Not tested |
| Bone Hierarchy Validation | Stops with a message when no legs are found | Tested in part |
| Joint Deformation Validation | `skin_stretch` in `check` | Tested |
| Corrective Shape Keys | A shape for the bent elbow or knee, driven by the angle | Knowledge |
| Facial Rigging | Shape keys are quicker than bones for a short film | Knowledge |
| Blend Shape Mapping | Same names on both faces, for example the 52 ARKit names | Knowledge |
| Viseme Mapping | Word times from the voice, 8 to 12 mouth shapes, each a little before its sound | Not tested |

## Movement

| Concept | How | State |
|---|---|---|
| Mixamo Animation Integration | FBX from the user, then `retarget` or directly `walk` | Not tested with a Mixamo file |
| Motion Capture Integration | Import BVH or FBX, `smooth`, then `retarget`. A figure that lies on its back after the import is refused: import it again with other axes | Tested with a BVH written by Blender, not with a studio recording |
| Animation Retargeting | `retarget(from_rig, to_rig, first, last)` | Tested on two figures of different size |
| Skeleton Retargeting | The same, over the shared names | Tested |
| Rest Pose Alignment | Limbs are lined up before the turn is copied | Tested |
| T-Pose / A-Pose Correction | The same step | Tested |
| Root Motion Extraction | `walk` takes the travel out of the clip | Written, our clips walk on the spot |
| Root Motion Alignment | The travel follows your path instead | Tested |
| Animation Blending | `join` | Tested |
| Animation Transition Matching | Joins where both poses are most alike | Tested |
| Motion Looping | `loop` | Tested |
| Gait Cycle Generation | `gait(rig)`: a plain walk from the length of the legs | Tested. A recording looks better |
| Locomotion Systems | Walk, turn, stop as single clips joined in order | By hand |
| Procedural Walking Animation | `gait` and then `walk` | Tested |
| Motion Matching | Needs a large library of movement. Not worth it for a film | Knowledge |
| Animation Speed Adaptation | `speed=`: steps play faster or slower with the travel | Written, tested at its own speed |
| Character Pose Correction | `turn(...)` on one bone, `zombie=True` as an example | Tested |

## Ground and feet

| Concept | How | State |
|---|---|---|
| Ground Detection | `Ground([road, terrain])` | Tested |
| Surface Detection | Height and slope below each point | Tested |
| Foot Ground Contact Detection | Low, and the touching point is slow | Tested |
| Foot Planting | On a flat place near the step | Tested |
| Foot Locking | The touching point stays | Tested |
| Foot Sliding Detection | `slide_m` | Tested |
| Foot Penetration Detection | `deepest_m` with its frame | Tested |
| Foot IK Correction | Place and tilt | Tested |
| Leg IK Correction | Two bones, calculated | Tested |
| Automatic Knee Alignment | Keeps the side of the recording | Tested |
| Pelvis Height Compensation | Hips down until both legs reach | Tested |
| Ground Height Alignment | Body follows the ground softly | Tested |
| Terrain-Aware Walking | All of this | Tested |
| Stair Climbing Adaptation | Whole foot on one step | Tested on the made person. See the limit above |
| Slope-Aware Locomotion | Foot tilt up to 35 degrees, animals tilt the body | Tested at 20 to 22% |
| Uneven Terrain Adaptation | Bumps | Tested |
| Collision-Based Foot Correction | A foot below the ground is lifted out | Tested |
| Contact Point Validation | `steps` and `floating_m` | Tested |

## Body and things

| Concept | How | State |
|---|---|---|
| Body-to-Environment Collision Detection | `touches(rig, things, frame)` | Tested |
| Mesh Intersection Detection | The same | Tested |
| Self-Collision Detection | Look at stills from two sides | By eye |
| Character Clipping Detection | `touches` on some frames of each shot | Tested on one frame |
| Object Penetration Detection | `world.check(moving=[...])` | Tested with a car |
| Hand-to-Object Contact Matching | Put the thing in the hand, not the hand on the thing | By hand |
| Hand Gripping and Object Attachment | `attach(thing, rig, 'hand_r')`. Fingers by hand | Tested without fingers |
| Weapon Attachment to Bones | The same with an offset | Tested with a box |
| Clothing-to-Body Collision | `cloth(on=[body])` in [blocks.py](../scripts/blocks.py). Tight clothes: `copy_weights` | Tested apart, not on a walking body |
| Hair-to-Body Collision | Short hair as a mesh on the head, long hair as cloth strips | Knowledge |
| Accessory Rigging | Hat, bag, glasses: `attach` | Tested with a box |
| Secondary Motion | Bags, ears, tails follow 2 to 4 frames later | Knowledge |
| Ragdoll Physics | Rigid bodies for each limb with joints, only for a fall | Not tested |
| Character-Environment Interaction | Someone sits, opens, leans: the thing must have the right height first | By hand |

## Checks and repair

| Concept | How | State |
|---|---|---|
| Frame-by-Frame Animation Validation | `check` looks at every frame | Tested |
| Character Deformation Analysis | Longest stretch of the skin | Tested |
| Joint Rotation Validation | Knee angle | Knees only |
| Foot Contact Validation | Steps, sliding, floating | Tested |
| Body Clipping Validation | `touches` | Tested |
| Animation Artifact Detection | `problems` in plain words | Tested |
| Foot Sliding Correction | `walk` | Tested |
| Automatic Weight Correction | `fix_weights` | Tested |
| Automatic IK Correction | `walk` | Tested |
| Motion Smoothing | `smooth`, before `walk` and never after | Tested |
| Animation Jitter Removal | The same | Tested |
| Temporal Consistency Validation | `hips_jerk_m` | Tested |
| Character Consistency Validation | One model file for all shots, stills side by side | By eye |
| Automated Character Repair | `check`, then `fix_weights`, `smooth`, `walk`, then `check` again | Each step tested |
| Before-and-After Animation Comparison | `walk(lock=False)` against `walk()` with `check` on both | Tested |

A figure that still fails after two rounds is replaced, or the shot shows it from the waist up. Say so.
