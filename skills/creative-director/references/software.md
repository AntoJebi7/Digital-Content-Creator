# What the big programs do and how we do it

The names are sources of knowledge, not requirements. **We do not run any of these programs.** Nothing here claims an automation of them. Each line says what the technique is for and what we use. Where a script is named, it was tested. The rest is knowledge: test it on one shot first.

If the user owns the program and wants to go on there, give them good files: see the last table.

## Adobe

### Adobe After Effects
| Technique | For | Here |
|---|---|---|
| Expressions | Movement by formula | JavaScript from the frame number |
| Pre-compositions | A group handled as one | A component or its own rendered clip |
| Graph Editor | Weight | Curves in [motion.md](../../film-craft/references/motion.md) |
| Text Animators | Letters one after another | Offset by letter, word or line |
| Shape Layers | Vector movement | SVG or Canvas |
| Track Mattes | A picture inside letters | `mask`, `clip-path`, alpha in FFmpeg |
| Rotoscoping | Person in front of words | `behind.py` in [film-craft](../../film-craft/references/word-led-films.md), masks by hand where it fails |
| Motion Tracking | Word sticks to a thing | OpenCV points, Blender |
| Puppet Pins | Bend a drawing | Mesh warp in Canvas, bones in Blender |
| 3D Camera Tracking | 3D text in footage | `track` in blender-film |
| Particle Effects | Dust, sparks | Seed and time in Canvas, geometry nodes |
| Motion Blur | Fast things look right | Several part frames for one picture, Blender's own |

### Adobe Premiere Pro
| Technique | For | Here |
|---|---|---|
| Timeline Editing | Order | Cut list in JSON, [video-use](../../video-use/SKILL.md) |
| Ripple Editing | Close the gap after a cut | Times are calculated from the list |
| J-Cuts and L-Cuts | Sound comes before or stays after | Own in and out for sound, 0.2 to 1 s |
| Multicam Editing | Several cameras | Line up by sound, then choose by speaker |
| Proxy Editing | Quick work with large files | Small copies, final from the originals |
| Nested Sequences | A part as one clip | Render the part without loss |
| Adjustment Layers | One look over many shots | One filter after joining |
| Lumetri Color | Grade | `edit.py grade`, `match`, FFmpeg curves |
| Essential Sound | Voice, music, effects | `edit.py voice`, `duck` |
| MOGRT Templates | Titles to fill in | HTML with a data file. We cannot make MOGRT |
| Dynamic Link | No file between programs | Automatic render on change |
| XML / EDL / AAF Workflows | Go to another editor | `edit.py timeline` for EDL and FCPXML. No AAF |

### Adobe Photoshop
| Technique | For | Here |
|---|---|---|
| Layer Compositing | Build a picture | HTML layers, Pillow, Blender |
| Smart Objects | Change without loss | Keep the original, calculate the rest |
| Layer Masks | Hide parts | Alpha pictures |
| Blend Modes | Light and shadow | `mix-blend-mode`, FFmpeg `blend` |
| Generative Fill | Add what is missing | A connected picture tool, labelled |
| Content-Aware Fill | Remove small things | `edit.py remove` for plain ground |
| Image Retouching | Skin, dust | Little. No other body or face for real people |
| Photo Manipulation | A new picture from several | Same light, horizon, grain. Never fake news |
| Matte Painting | A far world | Photo layers behind the real scene |
| Perspective Warp | A screen into a photo | Four points in OpenCV or CSS `matrix3d` |

### Adobe Illustrator
| Technique | For | Here |
|---|---|---|
| Vector Illustration | Sharp at each size | SVG |
| Pen Tool | Exact curves | Few points, handles at the outermost places |
| Shape Builder | Join forms | Boolean paths in [logo-design](../../logo-design/SKILL.md) |
| Pathfinder | Cut and join | The same |
| SVG Animation Assets | Parts that shall move | Named groups, turning points noted |
| Logo Construction | Marks | [logo-design](../../logo-design/SKILL.md) |
| Icon Design | Signs | One grid, one line width |
| Typography Design | Words as form | Real fonts as paths, spacing by eye |

### Adobe Audition
| Technique | For | Here |
|---|---|---|
| Multitrack Mixing | All sounds together | `voice_mix.py`, `add_sound.py`, FFmpeg |
| Spectral Editing | Remove a cough or a phone | FFmpeg only roughly. Better cut around it |
| Noise Reduction | Hiss, hum | `edit.py voice` |
| Audio Restoration | Clicks, clipping | FFmpeg `adeclick`, `adeclip` |
| Parametric EQ | Clear voice | FFmpeg `equalizer` |
| Dynamics Processing | Even level | `acompressor`, `alimiter` |
| Reverb | Same room for all | `aecho` is poor, better a room recording with `afir` |
| Audio Mastering | Last level | `edit.py`, -14 LUFS, peak under -1 |

### Adobe Media Encoder
| Technique | For | Here |
|---|---|---|
| Batch Rendering | Many films | A loop, `render_shots.py` for Blender |
| Encoding Presets | Right file each time | `edit.py master --for ...` |
| Watch Folders | New file starts a job | A small script, only when asked |
| Queue Management | One after another | One heavy job at a time |
| Proxy Generation | Quick work | `edit.py master --for small` |
| Format Conversion | Other file | FFmpeg |

**Adobe Animate:** drawn frames, symbols, cut-out figures. Here [animate](../../animate/SKILL.md). **Adobe Character Animator:** a drawing follows a face. Here mouth forms from the times of the words, no live face.

## Blackmagic Design

### DaVinci Resolve
| Technique | For | Here |
|---|---|---|
| Cut Page | Rough cut fast | Transcript and cut list |
| Edit Page | Fine cut | The same, frame exact |
| Color Page | Grade | `edit.py grade`, `match` |
| Node-Based Color Grading | Order: correct, match, look | Filters in this order |
| Power Windows | Light only one part | Soft mask in FFmpeg or OpenCV |
| Qualifiers | Change one colour | Mask by hue and brightness, soft edge |
| Color Matching | Two cameras | `edit.py match`, then skin by eye |
| HDR Grading | HDR screens | Needs an HDR screen to judge. Not done here |
| Fusion Compositing | Effects | Canvas, OpenCV, Blender's compositor |
| Fairlight Audio | Sound | As Audition |
| Deliver Page | Files | `edit.py master` |
| Remote Rendering | Other computer | Not done here |

### DaVinci Fusion
| Technique | For | Here |
|---|---|---|
| Node-Based Compositing | Each step can be changed | Blender's compositor, FFmpeg filter graph |
| Merge Nodes | Put one over another | Overlay, Alpha Over |
| Mask Nodes | Only here | Alpha pictures |
| Particle Nodes | Dust, sparks | Canvas, geometry nodes |
| 3D Compositing | Cards in space | CSS 3D, three.js, Blender |
| Planar Tracking | A new screen on a wall | OpenCV homography |
| Keying | Green screen | `edit.py key` |
| Optical Effects | Glow, blur, flare | Blender, shader. Weak |

## Apple

| Program | Known for | Here |
|---|---|---|
| Final Cut Pro | Magnetic timeline, quick cut | `edit.py timeline out.fcpxml`. Not opened there by us |
| Apple Motion | Titles and templates | HTML and SVG |
| Apple Compressor | Files for every place | `edit.py master` |
| Logic Pro | Music | [sound-and-assets](../../sound-and-assets/SKILL.md), `make_beat.py` |

## Professional VFX

| Program | Known for | What to learn from it | Here |
|---|---|---|---|
| Foundry Nuke | Film compositing in nodes | Work in linear light, match black, white, grain and edges | Blender's compositor |
| Nuke Studio | Timeline with versions of each shot | Shot numbers, versions | Folders and `ledger.py` |
| Mocha Pro | Planar tracking | Follow the surface, not the corner | OpenCV homography |
| Silhouette | Masks and paint | Many simple masks, not one large | By hand |
| Autodesk Flame | Finishing with the client beside | Small changes at once | Quick previews |
| Boris FX Sapphire | Light and glow effects | Real lens behaviour | Shader, weak |
| Boris FX Continuum | Repairs, titles, joins | Choose few | FFmpeg, Canvas |

## Motion graphics and 3D

| Program | Known for | What to learn from it | Here |
|---|---|---|---|
| Cinema 4D | Copies that follow fields | Many parts, one rule, offset | Geometry nodes, three.js instances |
| Redshift | Fast rendering | Spend samples where noise is | Cycles, EEVEE |
| Houdini | Simulation from rules | Each step can be changed, seed | Geometry nodes, [blender-film](../../blender-film/SKILL.md) |
| Substance 3D Painter | Wear where hands touch | Dirt has a reason: edge, gravity, use | Masks in Blender |
| Substance 3D Sampler | Material from a photo | True size, no light in the picture | Free scans, Blender |

## Other editors

| Program | Known for | Here |
|---|---|---|
| CapCut | Reels, captions, effects | [captions.md](../../film-craft/references/captions.md), [shot-moves](../../shot-moves/SKILL.md) |
| Descript | Cut by deleting text | Transcript in video-use |
| Canva | Quick templates | social-design, own layout |
| Avid Media Composer | Long films in teams | Order, bins, EDL |
| Kdenlive | Free editor | A good free place for the user to go on |
| Shotcut | Free editor | The same |
| HitFilm | Editor with effects | See After Effects |
| VEGAS Pro | Fast work with sound | See Premiere Pro |
| Lightworks | Film cutting | See Premiere Pro |
| OBS Studio | Records the screen, live | [screen-capture](../../screen-capture/SKILL.md) |

## Between programs

| Concept | What to know | Here |
|---|---|---|
| OpenTimelineIO | Open format for cuts, with adapters | Not installed. Our JSON is close to it |
| AAF Interchange | Avid and sound studios | Not made here. Say so |
| XML Timeline Interchange | FCPXML and the older Final Cut XML are two formats | FCPXML 1.9, valid XML, not opened in an editor by us |
| EDL Interchange | Only cuts, one video track | CMX3600, whole frame rates. Times tested |
| LUT Management | Made for one kind of input. Note which | `edit.py grade` with .cube |
| ACES Color Management | One large colour space for film teams | Blender 5.3 has ACES views. Not tested here |
| OCIO Color Management | The file with all colour rules | Blender uses it |
| EXR Workflow | Light values without loss, layers | Blender writes it. Not for the web |
| ProRes Workflow | Editing, alpha with 4444 | `master --for alpha`. Tested |
| DNxHR Workflow | Editing on Windows and Avid | `master --for edit`. Tested |
| Alpha Channel Export | Titles over video | ProRes 4444 tested, PNG pictures, WebM for the web |
| Relink Media | Paths broke after moving | Keep names and folders. Paths beside the project |
| Project Consolidation | Hand over everything | Copy only used files, list with sizes, fonts and licences |
| Cross-Application Compositing | A shot goes through several programs | One frame rate, size and colour space, agreed first |

**What to give an editor:** a clean film without words, words and graphics with alpha, voice, music and effects as own files of equal length, the timeline, fonts, a small film to compare.
