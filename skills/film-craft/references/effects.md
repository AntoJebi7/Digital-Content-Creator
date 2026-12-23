# Effects: 99 motion graphics effects and what they mean

Checked on December 23, 2026. Choose by the second column. **Name the cause inside the scene. No cause, no effect.** The values are our own starting points at 1080 pixels, so look at a still and a short test before a whole film. Movement itself is in [motion.md](motion.md), cuts are in [transitions.md](transitions.md).

## Rules for all of them

1. Every picture comes from the time and a seed: `state = f(t, seed)`. Never `Math.random`, the clock or adding up from the last frame.
2. Noise in a shader uses a whole number hash, because `fract(sin())` differs between graphics cards.
3. Falling things, cloth and liquid are worked out once before the first frame, in fixed steps, then looked up.
4. Libraries stay paused and are moved to a time. They never play.
5. Order at the end: bloom, lens blur, tone, colour, words, grain, dither.
6. Render one film on one graphics chip. Two chips never give the same pixels.

## Measured on one laptop with a GTX 1650

- Grain, dither, halftone, glass, light shafts, lens blur and 200,000 particles take 1 to 9 ms a frame. Saving the frame takes 31 to 42. So choose by meaning, not by cost.
- Real motion blur is the expensive one: 93 ms with 16 samples, 173 with 32. Spend it only where things are fast.
- **Fine grain dies in the upload.** It needs 52 Mb/s and turns to mud at 2.5. Halftone and dither survive. Text of 44 pixels inside them cannot be read.
- Dark gradients show bands. Noise of one brightness level as the last step halves them for almost nothing.
- **Green screen:** use `chromakey` with `despill` in FFmpeg. `colorkey` made the person nearly transparent.
- **A sign on filmed footage:** compare every frame with one reference frame (0.1 pixel error). Going from frame to frame drifts by 2 pixels.
- **A live page on a 3D surface:** Chrome 157 and later can draw real HTML into a canvas (`<canvas content="drawable">`, `drawElementImage`). Shadows are cut at the box and brand colours can shift, so check them with a pixel reader.
- **Real light and materials:** Blender runs from its [official zip](https://download.blender.org/release/) without installing or an account: `blender -b -P scene.py`. EEVEE takes about 2 seconds a frame, Cycles about 16. What you make with it is yours. Set the colour view to Standard for exact brand colours.

## Moving type

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Masked line rise | A clear statement arrives | More than two lines | Clip box = line height x 1.15. Move from 110% to 0 in 14 to 18 frames at 30, `1-(1-p)^4`, lines 3 frames apart. No fade | Own canvas, `Intl.Segmenter` for letters | Every title does it |
| Letters by width or weight (variable font) | The voice gets louder, tension, growth | The brand font has one weight | `ctx.font = weight + ' 160px RF'`. Weight 300→800 in 12 frames, wave: `w = 300 + 500*exp(-((i-c)/1.5)^2)`, c moves 1 letter per 1.5 frames. Lay out from measured widths each frame or lock the width axis | [Roboto Flex](https://github.com/googlefonts/roboto-flex), OFL | It breathes forever |
| Word as window | The place inside the name | Thin letters | Draw footage, then `globalCompositeOperation='destination-in'` with the word. Hold readable 24 frames, then scale 1→40 around the centre of a stroke | Canvas | The scene behind is empty |
| Type on a path | Travel, a route, a badge | Long sentences | Sample path by arc length, place each glyph at `s = s0 + advance/2`, angle from the tangent. Speed 180 to 260 px/s, bend radius over 1.5 x type size | [opentype.js](https://github.com/opentypejs/opentype.js) MIT | A circle that spins with no reason |
| Letters with weight (physics) | A heavy, playful or collapsing idea | Serious or legal topics | One convex hull per glyph from opentype.js. Bake Rapier: gravity 9.81, bounce .15 to .25, friction .7. Play it backwards so the letters end readable | [Rapier](https://github.com/dimforge/rapier) Apache 2.0 | Letters end as an unreadable pile |
| Cut and shifted letters | Break, doubt, two truths | Small type | Clip into 2 or 3 bands, shift ±4 to 9% of type size, 6 frames, hard stop | Canvas | Used as decoration |
| Stretched type | Speed, reach | Brand names | Split glyph outlines at the middle of straight stems and move only the right half. Never scale the glyph | opentype.js | The curves stretch |
| Repeated lines echo | Noise, crowd, insistence | The words matter once | 5 to 9 outline copies, spacing .9 line, each delayed 2 frames, colour steps to the ground | Canvas | Marquee as filler |
| Solid type in 3D | The word is the object, a title peak | Small copy | Blender text: extrude .15, bevel .02 or three `TextGeometry`. Lens 50 mm, one large area light, slow push of 4% | Blender, three MIT | Gold, chrome, lens flare |
| Handwriting drawn on | A real person's note | Brand rule forbids script fonts | Real scanned writing: centre line drawn with a wide mask stroke over the ink picture. 350 to 500 px/s, slower in curves | [perfect-freehand](https://github.com/steveruizok/perfect-freehand) MIT | A script font with a wipe |
| Scramble | Real code or data resolving | Any calm brand | Each letter shows hashed glyphs for 6 to 9 frames changing every 2, locks left to right | [HyperFrames scramble-reveal](https://github.com/heygen-com/hyperframes/tree/HEAD/registry/components) Apache 2.0 | Means only "tech" |

## Shapes and lines

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Trim path | Something is being made, a route | Icons that everyone knows | `pathLength=1`, dash = `end-start`, offset = `-start`. Start edge follows end by 4 to 8 frames. Weight 2 to 6 px at 1080 | SVG, Canvas `setLineDash` | Every icon draws itself |
| Shape becomes shape | One thing turns into another | The two are not related | Resample both to 128 to 256 points, turn the start index to the smallest total distance, blend in 14 to 20 frames. Morph the main shape, cut details in after | [flubber](https://github.com/veltman/flubber) MIT, last release 2018. `animate/kit/morph.js` exists | Lumpy middle frames |
| Boolean build | A mark explained, overlap means shared | More than four shapes | paper.js `unite`, `subtract`, `intersect` on each frame or canvas compositing. Slide shapes 12 to 16 frames, colour only the overlap | [paper.js](https://github.com/paperjs/paper.js) MIT, 0.17 Nov 2026 | Construction circles that never existed |
| Liquid join | Merging, softness, food, cosmetics | Finance, precision | 2D: blur 12 to 20 px then alpha contrast (`alpha*22-9`). 3D: smooth-min radius .45, 72 steps | [Paper metaballs](https://github.com/paper-design/shaders) Apache 2.0 | Blobs floating behind text |
| Stroke with a hand's weight | A human mark, correction | Clean product lines | Width = `base*(.7+.3*noise(s/60))`, taper 40 px at both ends, wobble on twos | [rough.js](https://github.com/rough-stuff/rough) MIT, unchanged since 2023, set `seed` | Boil at 30 fps |
| Lines that react | A field around a cause | No cause on screen | 40x24 grid of short lines, angle toward the subject, strength `1/(1+(d/r)^2)` | Canvas | Wallpaper |
| Offset and echo outlines | Impact, sound, reach | Every click | 3 rings, radius grows as `1-(1-p)^3` over 18 frames, width 6→0, 3 frames apart | Canvas | Ripples in every scene |
| Pattern tiling | A brand system unfolding | One idea to say | One tile turned by 90° steps from a hash, wave from the subject, 2 frames per ring | Canvas | It never ends |

## Data, charts, maps, diagrams, time

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Bars that grow | Compare sizes | Numbers without source | From the zero line, 16 to 22 frames, all with the same speed in units (the big one finishes last). Label rides the end. Hold 1.5 s | [d3](https://github.com/d3/d3) ISC | Bounce, 3D bars, cut axis without saying so |
| Line with a camera | A story over time | Fewer than five points | Reveal by x, not by path length, so time runs evenly. View window follows with 12 frames lag. Slow down 40% before the turning point | d3-shape | Glow and gradient under every line |
| Counter | Growth itself is the story | A plain fact. The skill already warns | Tabular figures. Value from the same function as the picture. Last 20% in 40% of the time. No blur on digits | Own | From zero every time |
| Odometer or split flap | A real meter, a departure board | Nothing physical | Each digit rolls by `frac`, carry only in the last 10% of the lower digit | [HyperFrames split-flap-board](https://github.com/heygen-com/hyperframes/tree/HEAD/registry/blocks) Apache 2.0 | Random digits |
| Dots as people | Proportions people can feel | Over about 1,000 with labels | One dot = stated amount. Move from crowd to groups, 24 to 36 frames, delay by distance, no crossing if possible | d3-force, baked | Dots do not add up |
| Race of bars | Rank changing over years | Two items | Rank position eased over 10 frames after a swap, 1 s per year | HyperFrames `bar-chart-race` | A 2019 social look |
| Flat map with route | Where and how far | Place names not checked | Natural Earth land, `d3-geo`. Route = `geoInterpolate` great circle, trimmed. Camera scale from distance. Name appears on arrival | [Natural Earth](https://github.com/nvkelso/natural-earth-vector) public domain, [world-atlas](https://github.com/topojson/world-atlas) ISC, dated 2019 | Disputed borders ignored, glowing arcs |
| Globe turn | Real worldwide reach | One city | `geoOrthographic` in canvas, turn 40 to 90°, 30 frames, stop on the place | d3-geo, HyperFrames `world-map` | A blue wireframe globe |
| Street map | The way to the door | No licence line | [MapLibre](https://github.com/maplibre/maplibre-gl-js) BSD-3 with local tiles, wait for `idle` before each frame. Show the map data credit | MapLibre | Tiles pop in |
| Flow diagram | Who hands what to whom | More than seven nodes | Build one step per sentence. The object itself travels: 260 to 420 px/s, node answers 2 frames later. Dim old steps to 35% | d3-sankey, own | Dots run in circles for ever |
| Time line | Order and gaps | Only two dates | Distance true to time. Camera goes to each stop with one curve, long gaps stay long | Own | Equal spacing for unequal years |
| Cutaway or parts view | How it works inside | Invented insides | Clip plane moves .3 s per layer or parts leave along their own axis by 1.2 x size, labels after they rest | three clipping planes | Parts fly at random |
| Maths look | Exact relations | Feelings | Manim scene or `animate` math style | [Manim Community](https://github.com/ManimCommunity/manim) MIT, active | Everyone knows the look |

## Logo, icons and endings

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Logo built from its own logic | What the mark is made of | You must redraw it | Find its grid, cut or hidden shape. Move only those parts, 20 to 40 frames, last part closes, hold 1 s. Compare last frame with the original pixel by pixel | paper.js, SVG | Particles, glint, flare |
| Logo through material | A physical brand: glass, oil, cloth, paper | A software brand with no reason | Mark as displacement map or 3D object under real light. Ends flat and exact | Blender, `three` | Default "liquid metal" |
| Mark becomes name | Symbol known, name new | Logo has no symbol | Mark moves left by half the name's width, letters leave from behind it, 16 frames, 1 to 2 frames apart | Own | Bouncy letters |
| Icon acts its verb | A function without words | Icons used as decoration | One moving part, 3 poses: wind up 3 frames, act 5, settle 6. Pivot at the real hinge | SVG, `animate` | Line icons drawing on |
| Icon to icon | State changed: play, pause | Different topics | Match strokes one by one, 8 to 10 frames | flubber, paper.js | Spin and swap |
| End card | What to do next | The story is not finished | Three things at most: mark, line, address. Everything still by frame 10. Hold 2.5 to 3 s (YouTube end screens need their own space) | Own | Rotating buttons, five social icons |

## Screens and products

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Live HTML on a surface | The real screen bends, tilts, passes behind things | Straight reading is enough | `THREE.HTMLTexture` on a plane with 80x40 parts. Draw the page 2x larger than seen. Settle flat before reading | Chrome 157 and later, three r188 MIT | Phone floats over a gradient |
| Card becomes page | The same thing, opened | Unrelated screens | One box: position, size and corner by one curve, 14 to 20 frames. Content swaps at 40 to 55% in 4 frames. No stretch | Own | Text is squeezed |
| Finger and response | Cause and effect | Pointer has nothing to do | Finger lands, 2 frames, surface goes to 97%, release, answer after 2 to 4 frames | Own | Answer before the tap |
| Scroll with mass | A long page, a feed | Text to be read | Closed form: `x = v0*tau*(1-exp(-t/tau))`, tau .325 s, stop on the wanted row by solving v0 | Own | Constant speed |
| Glass lens over a screen | A magnifier, the platform's real glass | A card style. Creatives name glass as tired | Rounded box distance field, bend only the last 70 px, 90 px strength, colour split 6%, blur 5 px, thin top-left rim | Own shader, Paper `fluted-glass` | Everything is glass |
| Turntable and macro | A product's shape and finish | No real product model | 50 to 85 mm lens, 40° of turn, never 360. One moving strip light tells the shape | Blender, [Poly Haven](https://polyhaven.com/license) and [ambientCG](https://docs.ambientcg.com/license/) CC0 | Invented details |

## Depth from flat pictures

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Layers in space | A place, a memory | Cut edges are bad | Cut-out, fill the hole behind, planes at z 0, -2, -5, scale to match. Camera slides 2 to 4% of width | rembg code MIT with BiRefNet weights MIT | Paper doll edges |
| Depth map move | One photo gains life | Faces near the lens | Shift each pixel by `(depth-.5)*max`, max 1.2 to 1.8% of width, 12 to 16 steps to avoid tears. Zoom 3% hides the edges | [Depth Anything V2 Small](https://huggingface.co/depth-anything/Depth-Anything-V2-Small) Apache 2.0. **Large is non-commercial** | Rubber faces |
| Miniature look | A whole town as a model | People as the topic | Blur grows with distance from a band 25% high, 18 px, colour +12%, time on twos | pmndrs `TiltShiftEffect` | On interiors |
| Stop on a moment | Look at this | Nothing happens there | Freeze, cut the subject out, ground goes to one colour, name beside it. 36 to 60 frames | rembg or SAM 2 | Record scratch |

## Real 3D

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Camera with weight | A person looks | A flat chart | Curve through 3 or 4 points, look-at follows its own curve 6 frames late. 35 mm place, 50 to 85 product. Handheld: 2 sines of .4 and 1.1 Hz, .15° | three | Orbit at constant speed |
| Real motion blur | Speed looks true | Hand-drawn on twos | Average N full renders over half the frame time in a float target, linear light, then tone. N by speed (see tests) | TSL has `MotionBlur` | Trails without blur steps |
| Light tells the shape | Premium, focus | Flat brand | One large key at 45°, a rim, a dark side kept. HDR picture turned slowly .1 turn per shot. Emission only for real lights | three, Blender | Three equal lights |
| Glass and clear plastic | Hidden layer, clarity | Text behind must be read | `MeshPhysicalMaterial` transmission 1, roughness .05 to .15, thickness 1, ior 1.45, dispersion 2 to 4. It needs something to bend behind it | three | Empty white room |
| Cloth | Reveal, softness, flag, fabric brand | Quick cuts | Bake a grid 60x40, 240 steps/s, 12 passes, wind 3±2. Drop from pinned corners | Own verlet, Blender cloth | It never settles |
| Things fall and stack | Quantity, weight | Order matters | Rapier baked at 120 steps/s, bounce .2. Camera shows the last piece land | Rapier Apache 2.0 | Rubber balls |
| Many copies | Scale, network, crowd | One hero needed | `InstancedMesh`, delay = distance / 9 units per second, one curve per copy | three | Wave of cubes with no topic |
| Volume of light or fog | Morning, stage, dust | A clean interface | 64 steps toward the light, start jittered with a seed, strength under .2. Needs something in the way | three `GodraysNode`, pmndrs `GodRaysEffect` | Beams behind a headline |
| Path-traced still or slow push | One perfect product picture | Fast motion | Blender Cycles 64 samples with denoise. Or three-gpu-pathtracer | Blender, [three-gpu-pathtracer](https://github.com/gkjohnson/three-gpu-pathtracer) MIT | Used for flat things |

## Particles and simulation

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Real small matter | Dust, flour, sparks, rain that belongs there | "Atmosphere" | Hash per number, speed .8 to 1.8, drag `(1-exp(-k*age))/k`, k 2 to 4, gravity, size and life spread 3:1. Stretch along speed | Own point shader | Round soft dots |
| Shape made of points | Data becomes a form | Logo reveals (dated in `tells.md`) | Target points from picture alpha, start from the previous form, curl noise in the middle only, 30 to 45 frames | [psrdnoise](https://github.com/stegu/psrdnoise) MIT | Any AI brand |
| Flow lines | Wind, water, traffic | No direction to show | Follow a noise field from fixed starts, 60 to 120 steps, trim the line by time | psrdnoise | Screen saver |
| Fluid ink | Mixing, taste, mood | Text on top | Bake at 256 or 512 cells and store frames or fake with warped noise | [WebGL-Fluid-Simulation](https://github.com/PavelDoGreat/WebGL-Fluid-Simulation) MIT | Rainbow smoke |
| Growth | Roots, spread, frost | Business charts | Precompute the tree, store birth time per branch, show `birth < t` | Own | Hexagon networks |
| Break apart | End, failure, reveal | Happy news | Voronoi pieces from 30 to 60 seeded points, thickness .02, baked fall, starts at the hit point | HyperFrames `vfx-shatter` | Glass logo |

## Texture and light

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Fine dither | Stops bands in dark gradients | - | ±1 of 255 seeded noise as the very last step | Own | You should never see it |
| Film grain | Joins footage and graphics | Clean graphics | Strength .03 to .07, 1.5 px, less in white and black, 12 new pictures a second | Own, FFmpeg `noise` with a fixed `all_seed` | Heavy: feed turns it to mud |
| Halftone | Print, press, comic, photo with one ink | Small text | Cell 8 to 14 px at 1080, angles 15/75/0/45, dot = `sqrt(ink)*.72`, soft edge .07, paper `#f7f4eb` | Paper `halftone-cmyk`, `halftone-dots` | An overlay at 20% |
| Ordered dither | Old screens, one-bit ink | Photos that must show detail | 8x8 matrix, pixel 3 to 5, two brand colours. Lock the grid to the screen | Paper `image-dithering` | Crawls on slow moves |
| Photocopy | Zine, protest, office | Luxury | Grey, contrast 1.6, threshold with noise, streaks along y, 2% shift, new scan every 3 to 4 frames | Own shader | The same crumple picture twice |
| Bloom | A real lamp, sun, screen in the dark | To look premium | Threshold above white paper, only emission passes it, strength .2 to .5 | three `BloomNode`, pmndrs MIT-like Zlib | Glowing text |
| Focus | Look here, then there | "Premium" | Circle by depth, 0 to 26 px, 64 taps or more, bright points weigh up to 5x, pull in 12 to 18 frames | three `DepthOfFieldNode`, pmndrs | Text half blurred for ever |
| Colour split | A lens edge, one hit | Whole film | Only toward the edges: `offset = d*|d|*k`, k .002 to .004. On a hit 6 px for 3 frames | three `ChromaticAberrationNode` | Red and blue ghost on text |
| Displacement | Heat, water, a wave passing | Reading time | Noise 2 to 4 waves per screen, 6 to 14 px or a ring that travels 18 frames | Pixi `shockwave`, SVG `feDisplacementMap` | Constant wobble |
| Light leak | A camera was open, memory | Graphics. In `tells.md` | Filmed on real film or warm fog from one edge, screen blend 25%, 10 frames | HyperFrames `light-leak` | Orange blobs at random |
| Paper and cloth ground | A made thing | Digital product | Own scan or CC0 photo, multiply 8 to 15%, shift by hash every 3 frames | [ambientCG](https://docs.ambientcg.com/license/) CC0 | Cream paper default |

## Handmade, mixed and frame by frame

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Collage of real cut-outs | A brand's real things, history | No own photos | Cut with a 6 to 10 px uneven paper edge, shadow 4 px, moves on twos or threes, turn ±2°, joints at pins | rembg with BiRefNet, `animate` cut-paper | Stock pictures and torn-edge packs |
| Printed frames | A film that was really printed | Tight deadline | Export every 3rd frame, print, scan or photograph, align with OpenCV, show at 8 to 10 fps | OpenCV Apache 2.0 | Only the filter |
| Drawn over footage | Energy, a thought around a real person | Over the face | Rotoscope matte, lines follow the edge at 1.05 x, redrawn on twos, 2 colours | SAM 2, rough.js | Doodles on everything |
| Cel shading | Drawn film from 3D | Realistic brand | 2 or 3 tones with hard edge, outline from normals and depth, 12 fps body, 24 fps camera, smear one frame | three `ToonMaterial`, `OutlineNode` | Soft shadow on top |
| Drawn effects (smoke, splash) | Impact with character | Every hit | 6 to 9 drawings: burst, open, thin, holes, gone. Hold 2,1,1,2,2,3 | Own shapes with seeded noise | Stock "cartoon FX" |
| Clay or felt | Warm, childhood | Precision | Blender: fingerprint bump, colour uneven 5%, pose on twos, no motion blur | Blender | Smooth camera with stepped figures |
| Two frame rates | A hand-made thing in a real world | - | Subject `floor(t*12)/12`, camera and light smooth. Or all on twos | Own | By accident |

## Fault and signal

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Glitch | Something really broke | "Tech" | 4 bands from a hash, shift up to 6%, colour split 3 to 6 px, 3 to 8 frames, new state every 2 | pmndrs `GlitchEffect`, Pixi `glitch` | On every beat |
| Tape or tube | A real year | Only nostalgia | 4:3, 480 lines, colour blurred 6 px sideways, line shake .5 px, head noise in the last 8 lines | three `CRT`, Pixi `crt`, `old-film` | Creatives name retro 90s as tired |
| Compression smear | Memory failing, stream lost | Brand logo | Blocks of 16 px keep the old picture and move with the new one, baked, 12 to 20 frames | FFmpeg plus own | Client thinks the file is broken |

## Graphics on footage, keying, colour

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Sign on a wall or screen | The words live in the place | Heavy cover by people | SIFT each frame to one reference, homography, smooth corners over 5 frames, warp. Then match blur, grain, black level and light (multiply plate shading) | OpenCV | Too sharp, too white |
| Label follows a thing | Names a part | It moves too fast | Track the point, label lags 4 to 6 frames, stays level, line to the point, off when lost | OpenCV | Corner brackets with fake numbers |
| Text behind a person | Depth, place | Poor edge | Matte, text between plates, 1 to 2 px edge blur, light wrap 3% | SAM 2 Apache 2.0, [BiRefNet](https://github.com/ZhengPeng7/BiRefNet) MIT | Hair cut hard |
| Green screen | Person in another place | Light does not match | `chromakey=0xHEX:.10:.02,despill=type=green:mix=.5:expand=.1`. Take the colour from the footage. Shrink 1 px, blur .7 px, then grade the person to the plate. Shoot with 4:2:2 or 4K if possible | FFmpeg | Green rim, floating feet |
| Object clean-up | A distracting thing | It changes the truth | Clean patch from another frame, tracked, grain added | OpenCV | Smudge |
| One grade | Shots belong together | Before exposure is matched | Match grey and skin by eye with `waveform` and `vectorscope`, then one look as `.cube`, 33 points, at 40 to 70% | FFmpeg `lut3d` | Orange and teal |
| Brand duotone | Mixed photos become one set | Food, skin, property | Brightness to a two or three colour ramp, 85%, keep contrast | Own | Purple and pink |
| Day to night | Time passes | Proof of a real place | Exposure -1.5, blue shift, windows by mask with own light | Own | Blue filter only |

## Loops and names on screen

| Effect | Says | Not when | Recipe to start from | Free code | Dated when |
|---|---|---|---|---|---|
| Seamless loop | Social, screens, web | A story with an end | `p = t/L`. Every speed a whole number of turns. Noise on a circle: `n(x, R*cos 2πp, R*sin 2πp)`. Export frames 0 to N-1, never the repeat | psrdnoise is periodic | A visible jump or a fade |
| Loop by handover | The end is the start | - | Last camera frame = first frame by going into a detail that holds the start | Own | Forced |
| Still photo, one thing moves | Calm, quality | Fast films | Mask one natural mover, crossfade its own loop over 12 frames | HyperFrames `cinemagraph` | Water moves backwards |
| Lower third | Who speaks | Everyone knows or it is written elsewhere | Name 44 to 52 px at 1080, role 30 to 34, one left edge, in at the second breath, 8 frames, hold 3 s, out 6. No bar unless the picture needs it | Own | Sliding coloured bars |
| Callout | This exact part | Three at once | Dim rest to 55% or thin line from the part to words at rest. Words within 300 px | Own | Red circles and arrows |
| Chapter title | A new part | Under 60 s | One shape or colour of the film changes function. 24 to 45 frames | Own | 01, 02, 03 on non-steps |
| Opening title | Promise and world | The hook is footage | Titles made from the film's own material, first name by second 2 | Own | Fades on black |

## Fresh and tired

**Fresh in 2026:** real materials that were filmed, handmade frames, collage of a client's own things, characters and 3D that means something ([Creative Bloq](https://www.creativebloq.com/news/i-predicted-2026s-biggest-graphic-design-trends-heres-what-i-got-wrong), [It's Nice That](https://www.itsnicethat.com/features/forward-thinking-graphic-trends-2026-graphic-design-120126), [Stash](https://www.stashmedia.tv/)).

**Tired, named by working creatives:** glass on everything, gradients, the four-pointed star, bento grids, chrome type, pixel fonts and movement for its own sake ([Creative Boom](https://www.creativeboom.com/insight/10-trends-creatives-are-so-over-in-2026/)).

**Signs of a machine, our view:** a glowing headline on a dark gradient, a grid floor with a light sweep, every word going from blurred to sharp, cards circling a logo, a liquid metal logo, scrambled text and one spring for everything.

## Free code and its limits

| Use | Licence |
|---|---|
| [three.js](https://github.com/mrdoob/three.js), [Motion](https://github.com/motiondivision/motion), [anime.js](https://github.com/juliangarnier/anime), [paper.js](https://github.com/paperjs/paper.js), [opentype.js](https://github.com/opentypejs/opentype.js), [PixiJS](https://github.com/pixijs/pixijs), [Manim](https://github.com/ManimCommunity/manim) | MIT |
| [Rapier](https://github.com/dimforge/rapier), [Paper Shaders](https://github.com/paper-design/shaders), [HyperFrames](https://github.com/heygen-com/hyperframes) | Apache 2.0 |
| [d3](https://github.com/d3/d3) | ISC |
| [Natural Earth](https://github.com/nvkelso/natural-earth-vector) maps | Public domain |
| [Poly Haven](https://polyhaven.com/license), [ambientCG](https://docs.ambientcg.com/license/) materials and light | CC0 |

**Not for client work or not to copy:** LYGIA (no paid use), Shadertoy code without its own licence, Hydra and RobustVideoMatting (their licence spreads), CoTracker and Depth Anything V2 Large (no paid use). **Rive** needs an account to export. **GSAP** is free to use but not open source and its licence speaks of websites, not of films. **Remotion** needs a paid licence for companies of more than three people.
