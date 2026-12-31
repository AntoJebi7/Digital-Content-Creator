# Prompts for a realistic Blender video

For any product, vehicle, character or object. The owner of this repo wrote them and used an earlier form for a whole vehicle film. After that film they were improved where something had gone wrong.

You do not have to use them. One plain sentence is enough for [blender-film](../../skills/blender-film/SKILL.md). They help when you want to decide more yourself. The reasons and settings behind them are in [photoreal-vehicle.md](../../skills/blender-film/references/photoreal-vehicle.md).

**How to use**
1. Fill the project sheet (Part A).
2. Replace every `[PLACEHOLDER]` in the prompts. Use Find and Replace so none is missed.
3. Send in order: Prompt 1, Prompt 2, Prompt 3. Attach the model, references, song and real photos.
4. Use the short prompts in Part C while the work is going on.
5. Use the terms in Part D to say exactly what you want changed.

## PART A: PROJECT SHEET

| Placeholder | What to write | Example |
|---|---|---|
| `[SUBJECT]` | Main model | rally car |
| `[SUBJECT TYPE]` | Category | race car, watch, shoe, bottle |
| `[MOVING PARTS]` | What must move | 4 wheels, watch hands, bottle cap |
| `[FIXED PARTS]` | What must not move with them | brake calipers |
| `[MATERIALS]` | Main surfaces | car paint, carbon fibre, glass, rubber |
| `[IMPERFECTIONS]` | Real-life wear | dust, tyre wear, fingerprints |
| `[LOCATION 1]` | Detail shots place | old warehouse with skylights |
| `[LOCATION 2]` | Action shots place | pine forest road |
| `[LOCATION 3]` | Ending place | wet autumn street |
| `[LIGHTING]` | Light and time | golden hour, hard sun beams |
| `[MOOD]` | Feeling | dark, fast, aggressive |
| `[ACTION]` | What the subject does | drives past at high speed |
| `[REVEAL EFFECT]` | Clay to real effect | glowing orange energy ring |
| `[ENDING EFFECT]` | Last transition | short glitch |
| `[FORMAT]` | Size | 1080x1920 (vertical) |
| `[FPS]` | Frame rate | 30 |
| `[LENGTH]` | Seconds | 30 |
| `[SONG BPM]` | Tempo, or "find it" | 97.5 |
| `[HOOK TEXT]` | First text on screen | POV: You brought a rally car to life in Blender |
| `[OPENING]` | What comes before the subject, with its files | program logo, then maker's emblem |
| `[END TITLE]` | Handle or brand, with the real logo file | @your.page |

**Beat formulas**
- Frames per beat = 60 / BPM x FPS (example: 60 / 97.5 x 30 = 18.46)
- Seconds per bar = 4 x 60 / BPM (example: 2.46)
- Number of bars = length / seconds per bar, rounded
- Cut frame = round(beat number x frames per beat)

## PART B: MAIN PROMPTS

### Prompt 1: Realism and quality

```
Build a photorealistic [LENGTH] second video in Blender using the [SUBJECT] model I provided. Size [FORMAT], [FPS] fps. Work in the order below. After each step, render a test frame, look at it, fix problems and only then continue.

1. INSPECT AND CLEAN THE MODEL
Save a backup first. Set real-world scale using the real size of the [SUBJECT] and apply scale. Place it exactly on the ground with no floating or sinking. Fix flipped normals, duplicate faces, overlapping surfaces, missing textures and shading artifacts. Add small bevels to sharp edges. Do not change its shape, design or logos. Separate [MOVING PARTS], set each origin to its correct pivot point and parent everything to one main control. [FIXED PARTS] must not move with them. Read every word and number on the model once and tell me which do not fit this film.

2. REALISTIC MATERIALS
Use Principled BSDF with real PBR values for [MATERIALS]. Glass needs real thickness and correct IOR. Metal uses metallic 1 with varied roughness. Never use pure black or pure white. Add subtle [IMPERFECTIONS]. Set roughness, metallic and normal maps to Non-Color. Nothing should look like clean plastic unless it is plastic.

3. ENVIRONMENT AND LIGHTING
Build [LOCATION 1], [LOCATION 2] and [LOCATION 3] with foreground, middle and background detail. No visible tiling, empty horizon or floating objects. Lighting: [LIGHTING]. Use one HDRI or Sky Texture with one matching key light direction per location. Use area lights only to shape reflections and hide them from camera. Add light haze and proper contact shadows.

4. CAMERA AND ANIMATION
Use 35 to 85mm lenses (macro for close-ups) with focus locked on the subject and 180 degree shutter motion blur. Movement must follow real physics and weight. Rolling parts must match distance travelled with no sliding. Use smooth curves, natural acceleration and subtle camera shake. No sudden jumps. The camera must never pass through any object. Keep the subject inside the safe area. When the camera drives along, the subject stays sharp and only the world and turning parts blur. Near and middle scenery must be real objects, because a sky picture stands still.

5. RENDER WITHOUT GLITCHES
Use Cycles on GPU with AgX, OpenImageDenoise with albedo and normal passes and an indirect clamp around 10. Start from noise threshold 0.01, 512 samples and 12 light bounces. Then test lower values on the hardest still and take the fastest that looks the same. Vary the seed per frame. Check for flicker, fireflies, popping and blurry textures. Show me a low resolution preview first. Do the final render only after I approve. Render to a PNG or EXR sequence, never directly to MP4.

6. FINISH AND QUALITY CHECK
Add mild colour grading, soft glare, slight vignette, fine film grain and very low chromatic aberration. Do not overdo any effect. Export H.264 MP4 at high bitrate. Check the first, middle and last frame of every shot. Fix and re-render only the bad frames. At the end, list what you checked and anything still not perfect.
```

### Prompt 2: Story, song and effects

```
Continue the [SUBJECT] project. Keep all quality rules from my first prompt. I am attaching reference videos and the song. Match their style and energy. Do not copy their exact shots, logos or usernames. Mood: [MOOD].

1. SYNC TO THE SONG
Tempo: [SONG BPM] BPM. Verify it on the waveform. Work out the frames per beat and total bars for [LENGTH] seconds. Calculate each cut as round(beat number x frames per beat) so timing never drifts. Add timeline markers for every bar. Place every cut, snap and flash on a beat. If the song has no quiet intro, low-pass filter it and lower its volume before the reveal, then open it fully at the reveal.

2. FIRST THIRD: UNFINISHED TO REAL
Open with [OPENING]. Then show the [SUBJECT] in grey clay with thin wireframe lines, like Blender's solid view. Move the camera across its best details. Show the text "[HOOK TEXT]". Then assemble one important part piece by piece on the beat. Then the big reveal: [REVEAL EFFECT] starts at the subject and spreads outward, changing everything it passes from clay to real material. Drive it with one animated mask by distance, use the same mask in all materials and make the effect cast real light.

3. SECOND PART: DARK MACRO SHOTS
In [LOCATION 1], use 4 fast close-ups, one every 2 beats: [DETAIL 1], [DETAIL 2], [DETAIL 3], [DETAIL 4]. Keep them mostly dark with bright reflections sliding across the surface. Use shallow focus and whip movements with motion blur between shots. End with a full hero shot.

4. THIRD PART: ACTION
In [LOCATION 2], show [ACTION] with one shot per bar: low front, side tracking, close mounted camera, rear three-quarter. Then in [LOCATION 3], lock the camera on the empty scene, let the subject pass very fast with strong motion blur and make the surroundings react (leaves, dust, water or smoke).

5. ENDING AND EDIT
Use [ENDING EFFECT] for 6 to 8 frames, made only in the edit and never in the 3D render. Darken the scene and let the real logo with "[END TITLE]" grow out of something that is already in the last scene. No coloured glow around the letters. Fade to black on the last beat. Add matching sound effects under the music. Keep text away from the top 15% and bottom 20%. Clay and final versions must use the identical camera and frames. First show me a storyboard with one still per shot, then a low resolution preview with the song. For the preview, first check the first, middle and last picture of every moving shot. Start the final render only after I approve both.
```

### Prompt 3: Working rules (send last)

```
Final rules before you start:

1. Check my Blender version, GPU, VRAM and free disk space. Estimate render time per frame and in total. If it is too heavy, suggest what to reduce before building.
2. Work on one shot at a time. Save a new .blend version after every step (v01, v02...) and never overwrite my original model.
3. Use a separate scene for each location, all linked to the same subject, so any fix updates everywhere.
4. Use only free, licensed assets such as Poly Haven. Tell me before downloading anything large.
5. Judge only from rendered images, never from code alone. Compare each still with the references and real photos, list what looks fake and fix it.
6. If something fails twice, stop and tell me with 2 options. Do not hide it, skip it or simplify it without asking.
7. If instructions conflict, my latest message wins. Subject realism comes first, effects come second.
8. Look for logic errors in every still: what holds it up, which side of the road, which lamps are on, does the weather fit the parts, is anything stuck on that should be built in.
9. Start now with only step 1: inspect the model and report its problems, missing parts and whether [MOVING PARTS] are separate. Then wait for my reply.
```

## PART C: SHORT PROMPTS DURING THE WORK

**Realism check**
```
Render a still of shot [NUMBER]. Compare it with the real photo I attached. List the 5 things that look most fake, in order of importance, then fix them one by one and show before and after.
```

**Fix one thing only**
```
In shot [NUMBER], [PART] looks [PROBLEM]. Change only that. Do not touch the camera, lighting or other materials. Show me the new still.
```

**Fix flicker or noise**
```
Frames [START] to [END] have [flicker / noise / fireflies / popping]. Find the cause first and tell me. Fix it, then re-render only these frames.
```

**Make it lighter for my PC**
```
Reduce render time and VRAM without visible quality loss. Check texture sizes, subdivision levels, instances, volumetrics, samples and light bounces. Show time per frame before and after.
```

**Logic check**
```
Look at every still as someone who knows the real thing. List what could not happen or would not be built like this. Repair the list, then show the stills again.
```

**How long still**
```
Measure the time of the last ten pictures and tell me how many are left, when it will be done and what comes after the render.
```

**Resume after a crash**
```
Blender stopped during the final render. Check which frames exist, delete the last incomplete one and continue from the next missing frame with the same settings.
```

**Final check before posting**
```
Check the final video for resolution, fps, length, beat sync, text safe area, flicker, missing frames and sound level. Export one version with the song and one with only sound effects.
```

## PART D: TERMS TO USE

### Say this instead of "make it realistic"

| What you see | What to write |
|---|---|
| Looks like plastic | Increase roughness variation, add imperfections, check IOR |
| Edges look too sharp or CG | Add bevels with weighted normals |
| Object looks like it is floating | Fix contact shadow and ground position |
| Looks flat | Add a rim light, more contrast and stronger key light |
| Looks like a toy | Check real-world scale, reduce depth of field blur |
| Texture looks blurry | Increase texel density or texture resolution |
| Texture repeats | Break up tiling with noise and scale variation |
| White dots in the render | Remove fireflies, clamp indirect light |
| Image shimmers in motion | Fix temporal flicker, raise samples |
| Surfaces flash or fight | Fix z-fighting (overlapping faces) |
| Black patches on the model | Recalculate normals |
| Movement looks robotic | Add easing, weight and follow-through in the Graph Editor |
| Wheels slide | Match wheel rotation to distance travelled |
| Highlights look burnt | Use AgX, lower exposure |
| Skin or wax looks like stone | Add subsurface scattering |
| Background looks empty | Add foreground, middle and background layers with haze |
| Chrome looks black | Give it a large bright card that only the metal sees |
| A part looks stuck on | Match its size, colour and curve to the body and show how it is fixed |
| The whole subject is smeared | Camera and subject must move alike inside one picture, linear keys |
| Outdoors looks grey and flat | Clear air, stronger sun, weaker sky light, brightness last |

### Model
- **Topology:** how the mesh faces are arranged
- **Normals:** the direction each face points
- **Bevel:** small rounded edge that catches light
- **Subdivision Surface:** smooths the mesh
- **Origin / Pivot:** the point an object rotates around
- **Parenting:** makes parts follow a main object
- **Apply Scale:** resets scale so effects work correctly
- **Instance:** a light copy that saves memory

### Material
- **PBR:** materials based on real light behaviour
- **Principled BSDF:** Blender's main realistic material
- **Base Color / Albedo:** plain colour with no shadows
- **Roughness:** shiny (0) to matte (1)
- **Metallic:** metal (1) or not (0)
- **Normal / Bump map:** fake small surface detail
- **Displacement:** real surface detail
- **IOR:** how much light bends (glass about 1.5, water 1.33)
- **Transmission:** see-through, such as glass
- **Coat:** clear layer on top, such as car paint
- **Subsurface Scattering:** light passing inside skin or wax
- **Emission:** surface that glows
- **UV Unwrap:** flattening the model to place textures

### Light
- **HDRI:** 360 degree photo that lights the scene
- **Key / Fill / Rim light:** main light, soft shadow light, edge light
- **Area light:** soft studio light, good for reflections
- **Blackbody / Kelvin:** warm (3000K) to cool (6500K and above)
- **Volumetrics / God rays:** visible light beams in haze
- **Caustics:** light patterns from glass or water
- **Contact shadow:** dark line where an object touches the ground

### Camera
- **Focal length:** 24mm wide, 50mm natural, 85mm portrait
- **F-stop:** low number means more background blur
- **Depth of Field / Bokeh:** background blur and its shape
- **180 degree shutter:** natural motion blur
- **Hero shot:** the main beauty shot
- **Three-quarter view:** front or rear at an angle
- **Low angle:** makes the subject look powerful
- **Tracking shot:** camera moves along with the subject
- **Dolly / Push in:** camera moves closer
- **Orbit:** camera circles the subject
- **Whip pan:** very fast turn used as a transition
- **Macro shot:** extreme close-up
- **Locked camera:** no movement at all

### Animation and effects
- **Keyframe:** a saved position at one frame
- **Easing:** slow start and slow stop
- **Follow-through:** parts that keep moving after a stop
- **Geometry Nodes:** scattering, growth and procedural effects
- **Rigid Body / Cloth / Particles:** physics simulations
- **Clay render:** plain grey version without materials
- **Wireframe overlay:** shows the mesh lines
- **Animated mask:** controls where an effect has reached
- **Match cut:** two shots that line up exactly
- **Beat sync:** cuts placed on the music

### Render and finish
- **Cycles:** realistic render engine
- **EEVEE:** fast render engine, good for previews
- **Samples:** more samples, less noise
- **Noise threshold:** stops when the image is clean enough
- **Denoise:** removes leftover grain
- **Light bounces:** how many times light reflects
- **AgX:** natural, film-like colours
- **EXR / PNG sequence:** one image per frame, safe after a crash
- **Render passes / Cryptomatte:** separate layers for editing
- **Colour grading:** final colour mood
- **Glare / Bloom:** soft glow around bright areas
- **Vignette:** slightly darker corners
- **Film grain:** fine texture that hides the CG look

### Words that describe the look
- **Realistic:** photorealistic, physically accurate, natural imperfections, shot on a real camera
- **Cinematic:** moody, high contrast, anamorphic, shallow focus, volumetric light
- **Luxury product:** clean studio, soft gradient reflections, slow movement, minimal
- **Aggressive:** low angle, hard light, whip pans, fast cuts, camera shake
- **Calm:** soft light, slow push in, pastel tones, wide space

## CHECKLIST BEFORE SENDING

- [ ] No `[PLACEHOLDER]` left in the prompts
- [ ] Model attached
- [ ] 1 or 2 reference videos attached
- [ ] Song attached
- [ ] 2 or 3 real photos of the subject attached
- [ ] Logo files attached, with the right to use them
- [ ] Enough free disk space, sleep mode off
