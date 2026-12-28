# 3D concepts: when to use each one and when not

Part 1: making the scene. Part 2, [film, layers, editing and AI](blender-concepts-video.md), covers everything after it. This is a list to choose from, never a list to complete.

**Where it belongs:** **B** is Blender, **T** is three.js or another live page, **V** is the video and AI side. **Tested** names the block in [blocks.py](../scripts/blocks.py) or the script that was run on Blender 5.3.1. Everything without that word is knowledge and not a test: try it on one small still first.

## 1. Modeling and geometry

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Hard Surface Modeling | B | Machines, phones, packaging, furniture | Razor edges look fake | Simple shapes, Bevel modifier of 1 to 3 mm, Weighted Normal |
| Subdivision Modeling | B | Smooth, round and soft forms | Flat boxes. It multiplies the points by four each level | Subdivision Surface, 1 level in view and 2 in the render, extra edges near corners |
| Retopology | B | Scans, sculpts and AI models that must bend or be light | Things that stand still in the distance | `quadriflow_remesh` or `voxel_remesh`, by hand for faces |
| Boolean Modeling | B | Holes, slots, cut-outs | Bending parts, thin overlaps | Boolean modifier, exact solver, bevel after it |
| Curve Modeling | B | Cables, pipes, rails, cords, letters | Closed solid forms | Curve with bevel depth, Resample in geometry nodes |
| Geometry Nodes | B | Anything repeated or that must change by a number | One simple object | Tested: `scatter` |
| Mesh Deformation | B | Bend, twist, squeeze, wrap | A character with joints | Simple Deform, Lattice, Shrinkwrap, Surface Deform |
| Array Modeling | B | Fences, stairs, windows, tiles | Natural things. Equal steps look dead | Array modifier or instances on a line |
| Shape Keys | B | Faces, lips, soft presses, one form into another | Forms with a different number of points | `shape_key_add`, then keys on `value` |
| Rigging | B | People, animals, machines with joints | A thing that only moves as a whole | Bones, or the Rigify add-on that comes with Blender |
| Character Rigging | B | A person who acts | A person far away or from behind: use a recorded walk | A ready rigged person first, [action-film.md](../../cinematic-3d/references/action-film.md) |
| Inverse Kinematics (IK) | B | A hand on a handle, a foot on the ground | Free swinging arms | Tested: `ik`. Bend the chain slightly before, or it folds the wrong way |
| Forward Kinematics (FK) | B | Swinging arms, tails, waves | A hand that must stay on something | Turn each bone, start with the one nearest the body, later ones follow 2 to 4 frames behind |
| Curve Deformation | B | A snake, a ribbon, a train on a track | Stiff things | Curve modifier along the same axis as the object |
| Mesh Instancing | B, T | More than about 50 equal things | The hero | Linked copies, Instance on Points. Tested: `scatter` |
| Skeletal Animation | B, T | Walks, gestures, recorded movement | Simple machines: parent them | Actions and the NLA editor. In three.js `AnimationMixer` |

## 2. Materials and textures

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| PBR Materials | B, T | Always, for anything that shall look real | Flat and drawn styles | Tested: `pbr`. Metallic is 0 or 1. Only the color picture is color, all others are Non-Color |
| Texture Baking | B, T | A heavy material for a live page, light in a still room | Things that move under moving light | Tested: [bake.py](../../cinematic-3d/blender/bake.py) |
| Triplanar Mapping | B, T | Rock, walls and ground without a UV map | Labels, wood that must follow a form | `pbr(..., triplanar=True)`: Object coordinates and Box projection |
| UV Distortion | B, T | Heat, water, old glass, flags | By accident: a stretched pattern is a mistake | Add small noise to the coordinates. Check with a checker picture |
| Parallax Mapping | T | Bricks and rooms behind windows on a live page | Blender: use real displacement | A shader that shifts the picture by the view angle |
| Bump Mapping | B, T | Pores, scratches, leather, plaster | Forms larger than a finger: the outline stays flat | Bump node, distance in real metres |
| Height Mapping | B, T | One grey picture that feeds bump or displacement | 8 bit pictures show steps on large forms | 16 bit or EXR, Non-Color |
| Displacement Mapping | B | Rock, bark, tracks in mud, seen from close or from the side | Far things | Displacement node, method Displacement and Bump, enough points |
| Vertex Painting | B, T | Dirt, wear or wetness in chosen places without a picture | Fine detail on few points | Color attribute, read with the Attribute node |
| Procedural Materials | B | Large, old or natural surfaces, no visible repeat | A real label or a real fabric | Noise in three sizes: large, middle, small |
| Shader Blending | B, T | Wet and dry, rust on paint, snow on top | More than about three layers | Mix Shader with a mask that has a reason: height, slope, edge |
| Alpha Clipping | B, T | Leaves, fences, torn paper | Smoke, glass, hair: they need soft edges | Greater Than on the alpha into Mix with Transparent. Faster and without sorting faults |
| Anisotropic Shading | B | Brushed metal, pans, discs, hair | Everything else. In 5.3 look at it with Cycles first | Anisotropic value and a tangent |
| Subsurface Scattering Profiles | B, T | Skin, wax, milk, leaves, marble | Wood, metal. Too much turns skin to wax | Weight 1 with a true Scale in metres, radius red over green over blue for skin |

## 3. Lighting and rendering

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Three-Point Lighting | B, T | Products, people, interviews | Landscapes and streets: they have their own lamps | Tested: `light` places key, fill and rim from the size of the subject |
| Area Lighting | B | Soft light, windows, studio | Hard sun | A large lamp close by is soft, far away it is hard |
| Rim Lighting | B, T | A dark subject on a dark ground | On every shot. It then looks like an advert for a game | A narrow lamp behind, outside the picture |
| Bounce Lighting | B | Color from a wall or a floor on the subject | A pure white studio | Real surfaces beside the subject. Tested: `bounce` |
| Global Illumination | B, T | Rooms, streets between houses, all real light | A single object on white | Cycles does it. EEVEE: ray tracing on, plus light probes |
| Light Linking | B | One stubborn reflection or one dark face | As a habit. The eye notices wrong light | Object, Shading, Light Linking: receiver and blocker collections |
| Shadow Mapping | T | All live pages | Blender chooses its own shadows | Small area, `bias` just high enough |
| Contact Shadows | B, T | Whenever things stand on something | Floating things | Come with soft area light. On a live page use a dark soft patch |
| Screen Space Reflections | B, T | Quick wet floors | When things outside the picture must mirror | EEVEE ray tracing with method Screen. Add a sphere or plane probe |
| Ray Tracing | B | Glass, mirrors, exact shadows | Hazy, blurred shots where nobody sees it | Cycles, or EEVEE ray tracing |
| Path Tracing | B | The hero picture, glass, metal, rooms | Long films on a small card | Cycles. Compare time and look with EEVEE on one still |
| Light Probes | B, T | EEVEE rooms and mirrors, live pages | Cycles does not need them | Volume probe for rooms, plane for flat mirrors, sphere for shiny things. Bake before rendering |
| Light Portals | B | A dark room lit by a small window in Cycles | EEVEE, open air | Area lamp with Portal on, exactly in the window |
| Emissive Lighting | B, T | Screens, neon, lamps in the picture | As the only strong light: it is noisy | Emission above 1 for the look, a real lamp beside it for the light |
| Volumetric Scattering | B, T | Rain at night, dust in a beam, mist | Clean product films | Volume in a box, density near .01. Start with a tenth of what you think |

## 4. Camera and cinematography

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Camera Tracking | B | 3D things in filmed footage | A film that is all 3D | Tested: `tracking`. Sharp footage, no zoom, known lens. An error under 0.5 pixels is good |
| Camera Rigging | B | Moves with several parts: arm, head, focus | A plain push | Empties as parents: one travels, one turns, one shakes |
| Camera Choreography | B, V | A film of several shots | One loop | One idea for each move, written before building: from where, to where, why |
| Dolly Zoom | B, T | One moment of shock or insight | Twice in one film | Tested: `dolly`. The subject keeps its size |
| Orbit Camera | B, T | A product or a place seen from all sides | When the back is empty or ugly | Tested: `path`. 20 to 60 degrees say more than a full circle |
| Tracking Shots | B | Someone walks or drives | A subject that stands still | Follow with a little delay. Tested: `path` |
| Camera Shake | B, T | Hand camera, impact | Product films and text | `shake` moves the lens shift. After the hit, never before it |
| Cinematic Composition | B, V | Always | | One subject, a clear outline, depth in three layers, room for words |
| Rule of Thirds | B, V | A person who looks into the room, landscape, words beside it | A logo or symmetrical product: put it in the middle | Tested: `camera(thirds=1)` |
| Dutch Angle | B | Danger, confusion, one shot | Calm or honest messages | Roll of 5 to 15 degrees |
| Focal Length Control | B, T | Every shot | Mixing without reason | 24 mm for places, 35 to 50 for people, 85 and more for faces and products |
| Focus Pulling | B | The eye must move from one thing to another | Fast shots | Keys on the focus distance, 12 to 24 frames, on a word or a beat |
| Camera Projection | B | Life in one photo or painting | Moves of more than about 10 degrees | UV Project onto simple forms, paint what was hidden |
| Lens Distortion | B | 3D must match filmed footage | Graphics and text | Movie Distortion node from the tracked clip. Else a tiny value |
| Anamorphic Effects | B | Night streets, wide film look | Clean brand films | Pixel aspect of the bokeh, streak glare used sparsely |

## 5. Animation and motion

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Keyframe Animation | B, T | Everything that acts on purpose | Heaps and cloth | Few keys: start, end and one in the middle |
| Graph Editor | B | A move feels like a robot | | Look at the curve: weight means slow start and slow end |
| F-Curves | B | Noise, loops, small corrections by script | | In Blender 5 they live in layers and slots. `curves_of()` finds them |
| Motion Paths | B | Check if a hand or ball travels in a clean arc | It is a view aid and does not render | `object.paths_calculate` |
| Follow Path Animation | B | Cars, cameras, birds | Feet on the ground | Tested: `path` |
| Constraints Animation | B | A cup in a hand, eyes on a target | Hidden chains nobody can repair | Child Of, Track To, Copy Location with keys on the influence |
| Parenting Animation | B, T | Wheels on a car, parts of a machine | Things that change hands: use Child Of | Parent in the still position |
| Procedural Animation | B, T | Grass, light flicker, idle movement | The main act | From the frame number, never from the last frame |
| Motion Capture | B | People that walk, fight, dance | Simple gestures from behind | FBX or BVH import. Check the licence, clean sliding feet with IK |
| Character Animation | B | A person is the story | One week job in one hour: show hands, back or shadow | Pose first, then timing, then small movements |
| Facial Animation | B | Close-ups | Middle and wide shots | Shape keys: brows, lids, mouth corners. The eyes move first |
| Lip Sync | B, V | A person speaks to the camera | Speaker seen from behind or small | 8 to 10 mouth forms on the sounds of the recording, 1 to 2 frames early |
| Audio-Reactive Animation | B, T, V | Music films, bars, light on the beat | Everything moving on every beat | Tested: `sound` gives one value for each frame |
| Cloth Simulation | B | Flags, curtains, covers pulled off a product | Tight clothes of small people | Tested: `cloth`. New Cloth Dynamics nodes in 5.2 are still experimental and miss self collision |
| Fluid Simulation | B | Pouring, splash, filling a glass | Sea and rain: cheaper ways exist | Tested: `liquid` at low detail. Detail 128 and more for close shots |
| Rigid Body Simulation | B, T | Fall, stack, topple, break | Exact end positions | Tested: `rigid`. In code see [physics-scenes](../../physics-scenes/SKILL.md) |
| Rigid Body Physics | B, T | The same thing under another name | | Real sizes, apply the scale, bake |
| Soft Body Simulation | B | Jelly, tyres, cushions | Cloth | Soft Body modifier, high goal, bake |
| Particle Systems | B, T | Sparks, dust, snow, confetti | Few large things | Geometry nodes from the frame number. Old particles still exist |
| Hair Simulation | B | Fur or long hair in a close-up | Middle distance: a still groom is enough | Hair curves. Hair Dynamics in 5.2 is experimental |
| Smoke Simulation | B | Chimney, tyre, explosion | Light mist: use a plain volume | `fluid('SMOKE')`, detail 64 for tests |
| Fire Simulation | B | Fire close to the camera | A candle: use a small shape with emission | Tested: `fire`. Add a warm flickering lamp |
| Destruction Simulation | B | One strong break | A client's product | Break it before into pieces, hold them, release on the hit. Dust hides the seams |
| Spring Dynamics | B, T | Aerials, lamps, bouncing interface parts | Heavy things | A damped spring calculated from the start of the move |
| Secondary Motion | B, T | Hair, straps, a cup that trembles after a hit | More than the main act | 2 to 6 frames later and a third as large |

## 6. Environment and world building

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Terrain Generation | B, T | Hills, deserts, planets | Flat city ground | Grid with noise in several sizes, erosion look by sharp valleys |
| Landscape Sculpting | B | One place that the camera knows | Large far land | Sculpt only where the camera looks |
| Heightmap Terrain | B, T | A real place | Low quality maps show steps | 16 bit height data, true scale, licence of the map |
| Ocean Simulation | B | Open sea | A pool or a glass | Ocean modifier, foam as attribute, time from the frame |
| Cloud Generation | B, T | Sky as a subject | Background: a sky picture is enough | Volume with noise. Slow, so test one still |
| Sky Atmosphere | B, T | Outdoor light by time of day | Studio | Sky Texture with multiple scattering. Low sun gives form |
| Foliage Distribution | B, T | Fields, forests, gardens | Equal spacing | Tested: `scatter`. Groups, gaps, more at edges and wet places |
| Scatter Systems | B, T | Gravel, leaves, crumbs, screws | Near the subject: keep it free | Tested: `scatter`, a mask for free places |
| Rock Generation | B, T | Many rocks | The one rock in front: use a scan | Ball, noise, flat cuts, 5 forms turned in many ways |
| Building Generation | B, T | City behind the subject | A known place: build that | Floors and windows from rules, true floor height of about 3 m |
| Procedural Environment Generation | B, T | Whole streets and lands from one seed | A real address | Rules for the many, by hand for the few that matter |
| Modular Environments | B, T | Corridors, streets, sets for many shots | One shot | Parts on a grid that fit, change dirt and light to hide the repeat |
| World Streaming | T | Live worlds that are larger than the memory | Films: hide what the shot does not see | Load squares near the viewer |
| Environmental Storytelling | B, V | A place must say who lives here | Clean product shots | Three things that only this person would own |
| Atmospheric Perspective | B, T | Depth in wide shots | Close rooms | Mist pass or thin fog: far things lighter, bluer and with less contrast |

## 7. Rendering optimization

| Concept | Where | Use it when | Leave it or watch out | How |
|---|---|---|---|---|
| Adaptive Sampling | B | Every Cycles render | | On, noise limit .01 to .03 |
| Denoising | B | Cycles with few samples | Too few samples: it paints and swims in motion | OpenImageDenoise with albedo and normal. Look at three frames in a row |
| Render Region | B | Test one corner | Forgotten in the final: `check_scene.py` finds it | `use_border` |
| Render Layers | B | Subject and background need separate work | Simple shots | View layers with their own collections |
| Texture Atlasing | T | Many small pictures on a live page | Films | One picture, moved UVs. Trim sheets in [faster-scenes.md](../../cinematic-3d/references/faster-scenes.md) |
| Instanced Rendering | B, T | Many copies | Few things | Do not use Realize Instances before the end |
| GPU Rendering | B | Always when a card is there | A scene larger than its memory | Cycles: choose the device in the preferences. EEVEE always uses the card |
| Memory Optimization | B, T | Black pictures, stops, a 4 GB card | | Smaller pictures on far things, Simplify, one render at a time |
| Render Resolution Scaling | B | Fog, rain, blur, night | Text and screens | Render at 50 to 70%, enlarge, add words at full size |
| Sample Optimization | B | Before each long render | | Compare 8, 16, 32 and 64 on the hardest still. Take the lowest you cannot tell apart |
| Shader Optimization | T | Live pages on phones | Films | Fewer layers, less noise in the pixel part |
| Polygon Budgeting | T, B | Live pages, large scenes | One hero | Points where the camera is near. The outline decides |
| Mesh Decimation | B, T | Scans and AI models | Things that bend | Decimate, then normal picture from the original |
| Visibility Optimization | B, T | Large places | | Hide what the shot never sees. Watch shadows and mirrors |
| Automated Render Optimization | B | Before a long render | Never lower the quality without looking | Order: hide, copies, samples, size. Time one real frame after each |

The twelve ways for lighter scenes, from Frustum Culling and Draw Call Batching to LOD, are measured in [faster-scenes.md](../../cinematic-3d/references/faster-scenes.md).
