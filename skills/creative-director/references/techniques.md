# Techniques: what, when and how it is made here

**Tested** means a script here was run and measured. **Here** means another skill in this repo makes it. **Knowledge** means we can explain it and would have to test it first. Say this difference to the user when it matters.

## Editing footage

| Technique | Use it when | How | State |
|---|---|---|---|
| Automatic Scene Detection | Finished video as material | `edit.py scenes` | Tested |
| Shot Boundary Detection | The same, exact cut frames | `edit.py scenes`. Finds hard cuts. Slow fades are not found | Tested for cuts |
| Intelligent Clip Selection | Many takes | Transcript in video-use, then watch. Best meaning, clean start, open eyes | Here |
| Highlight Extraction | Long event or game | `edit.py highlights` sorts by movement and sound. A person or you decide | Tested |
| Face Detection | Speakers in a tall format | YuNet model in `edit.py` | Tested on one photo |
| Subject Tracking | One thing moves through a wide picture | `edit.py reframe` follows movement when there is no face | Tested |
| Motion Tracking | Words or marks that stick to something | OpenCV points in 2D, Blender for 3D | 3D tested |
| Smart Auto-Reframing | Wide into tall | `edit.py reframe`. For graphics lay out again, never crop | Tested |
| Face-Aware Cropping | Two people, one tall frame | As above, or split the frame | One face tested, two not |
| Video Stabilization | Shaky hand clips | `edit.py steady`. Loses some edge. Not for blurred steps | Tested |
| Optical Flow | Needed by slow motion and smoothing | DIS in OpenCV | Tested |
| Speed Ramping | One hit, jump or pour | `edit.py ramp`. Film at 60 or more if you can | Tested |
| Time Remapping | Fast, slow, still, back | The same curve with other values | Tested as ramp |
| Frame Interpolation | 25 to 50 or 60 | `edit.py smooth`. Look at hands, wheels and edges | Tested on simple movement |
| Slow Motion Synthesis | No fast recording exists | Up to about 4 times. More looks like jelly | Tested on simple movement |
| Background Removal | Person or product without a green wall | rembg for pictures. For film `behind.py --alpha` in [film-craft](../../film-craft/references/word-led-films.md) | Tested on two talking clips |
| Object Removal | Small mark on a still wall | `edit.py remove`. Moving things need an AI tool or a new shot | Tested for a plain wall |
| Rotoscoping | Hair and hands in front of graphics | Mask on key frames, move it between. Costs time | Knowledge |
| Green Screen Keying | Filmed on green | `edit.py key`, then match light and grain | Tested |
| Mask Tracking | Blur a face or number plate | Follow the box, blur, check every picture | Knowledge |
| Picture-in-Picture | Speaker with screen | FFmpeg overlay, corner away from app buttons | Here |
| Split-Screen Composition | Compare, two speakers | Equal framing, change one side at a time | Here |
| Multi-Layer Compositing | Graphics behind a person | Back, person, front as own files with alpha | Alpha tested |
| 2.5D Parallax | One photo must live | Layers and slow camera, less than 5% shift | Here |
| Depth-Based Animation | Words behind mountains or people | People: `behind.py` in film-craft. Mountains: depth picture as a mask | People tested |
| Camera Projection | A photo as a place | Blender | Knowledge |
| Match-Move Tracking | 3D in a clip | `blender-film` block `track` | Tested on a made clip |
| Seamless Loop Creation | Web background | Same first and last state, or crossfade of the last half second | Here |
| Shot Matching | Two cameras, two days | `edit.py match`, then by eye on skin | Tested |
| Temporal Consistency | Everything drawn or made by AI | Frame number and seed. No flicker | Here |

## Motion graphics

| Technique | Use it when | How | State |
|---|---|---|---|
| Shape Morphing | One thing becomes another with a meaning | SVG paths with equal point count | Here |
| Fluid Shape Animation | Drinks, music, soft brands | Soft minimum of circles, noise from time | Here |
| Liquid Transitions | Once, for a liquid subject | Mask with a wavy edge | Knowledge |
| Kinetic Text Systems | Speech, songs | Rules for each kind of word, times from the transcript | Here |
| Text-to-Shape Transformation | A word becomes the product | Letters as paths, then points | Knowledge |
| Path Animation | Routes, lines, signatures | `stroke-dashoffset`, or camera on a path | Here |
| SVG Animation | Logos, icons, diagrams | From the frame number, not from CSS time | Here |
| Lottie Animation | The user has a Lottie file or needs one for an app | Show it frame by frame in the browser. Check its licence | Knowledge |
| Particle Systems | A thing breaks, gathers or burns | Position from seed and time | Here |
| Motion Trails | Sport, light, paths | Earlier places, fading | Here |
| Glow and Light Effects | A true light source in the picture | Weak, never on text | Here |
| 3D Typography | Title, one word | three.js or Blender | Here |
| 2.5D Scene Animation | Illustration with depth | Layers in CSS 3D | Here |
| Animated UI Mockups | Apps | screen-rebuild with the real screen | Here |
| Device Mockup Animation | Show where it runs | Right device, straight, readable | Here |
| Animated Infographics | Steps, numbers | One fact at a time | Here |
| Dynamic Data Visualization | Values that change | Data file in, picture out | Here |
| Abstract Background Generation | Rarely | Something from the subject is better | Here |
| Procedural Motion Design | Many equal parts | Offset by place, seed | Here |
| Audio-Reactive Motion Graphics | Music and voice | Loudness for each frame, one or two things react | Tested in Blender |
| Logo Animation | Start or end | Short. Exact file. [video-studio](../../video-studio/SKILL.md) | Here |
| Icon Animation | Guides, apps | One movement that shows the meaning | Here |
| Animated Lower Thirds | Names | 3 to 5 s, two lines, inside the safe area | Here |
| Animated Callouts | Details on a product or screen | Line from the thing to the word, not over it | Here |
| Animated Charts and Graphs | Proof | Axis first, then the value, then the word | Here |

## Sound

| Technique | Use it when | How | State |
|---|---|---|---|
| Automatic Beat Detection | Film on music | `find_beats.py` in sound-and-assets, `look.py` for the speed | Tested |
| Beat-Synchronized Editing | Music leads | Cut on the first beat of a part, not on every beat | Here |
| Sound Effect Synchronization | Each visible contact | Loudest point on the contact frame | Here |
| Audio Ducking | Music under a voice | `edit.py duck`, about 12 dB | Tested |
| Voice Isolation | Voice in a loud song or street | `split_voice.py` in sound-and-assets | Here |
| Background Noise Reduction | Hum, air, hiss | `edit.py voice`, measured from the quiet part | Tested on a made voice |
| Dialogue Enhancement | Dull voice | The same: low cut, less 250 Hz, a little 3.5 kHz | Tested on a made voice |
| Audio Equalization | Two sounds fight | Take away before adding | Tested as part of voice |
| Audio Compression | Loud and quiet words | Ratio 3, not more | Tested as part of voice |
| Loudness Normalization | Every film | Two passes, about -14 LUFS, peak under -1 dB | Tested |
| Foley Sound Design | Hands, cloth, steps | Recorded, low, close | Here |
| Cinematic Sound Design | Story films | Room, contact, tension, silence | Here |
| Ambient Sound Design | Every place | One quiet bed for each place, joined softly | Here |
| Impact Sound Layering | One big hit | Snap, body, sub, tail | Here |
| Music Synchronization | Music has a peak | Peak on the reveal. Shorten by whole bars | Here |
| Audio Crossfading | Two songs or rooms | `edit.py fade`, equal power | Tested |
| Silence Detection | Speech with long gaps | `edit.py silence`. Leave 0.2 s and all pauses with meaning | Tested |
| Automatic Music Selection | No music given | `find_music.py` by speed and mood, licence kept | Here |
| Voiceover Synchronization | Pictures explain the voice | Word times first, then pictures | Here |
| Audio-Visual Synchronization | Finished film | Look at one hit frame by frame | Here |

## Sizes and platforms

| Technique | How | State |
|---|---|---|
| Automatic Aspect Ratio Adaptation | Graphics: lay out again. Footage: `edit.py reframe` | Tested for footage |
| Instagram Reels Optimization | 1080x1920, strong without sound, [safe areas](../../video-studio/references/safe-areas.md) | Here |
| YouTube Shorts Optimization | 1080x1920, end flows into the start, title matters | Here |
| TikTok Video Optimization | 1080x1920, larger free area on the right and below | Here |
| YouTube Landscape Optimization | 1920x1080 or more, chapters, thumbnail first | Here |
| LinkedIn Video Optimization | 1080x1350 or 1920x1080, captions, the point in the first line | Knowledge |
| Platform Safe-Zone Detection | Fit check in the renders | Here |
| Adaptive Caption Placement | Away from faces, product and buttons. One place for a whole shot | Here |
| Smart Thumbnail Generation | Sharp picture with a face or product, up to four words, own layout | Here |
| Multi-Format Export | `edit.py master --for web, edit, alpha, small` | Tested |
| Automatic Video Resizing | Never larger than the source without saying so | Here |
| Resolution Upscaling | Lanczos up to 1.5 times. More needs an AI tool and a look at faces and text | Knowledge |
| Adaptive Bitrate Encoding | Only for an own player: several sizes as HLS | Knowledge |
| Social Media Compression Optimization | Give a clean high file. Platforms press again. Avoid heavy grain | Here |
| Multi-Platform Content Repurposing | One idea, a new start and length for each place | Here |

Platform rules change. Look them up on the day.

## Judgement and control

| Technique | How | State |
|---|---|---|
| Automated Creative Direction | [SKILL.md](../SKILL.md) | Here |
| Visual Storytelling | Turn the sound off. Is it clear? | Here |
| Narrative Pacing | Tension, rest, answer. `check_pace.py` | Here |
| Retention-Based Editing | With real numbers from the user's account: look where people leave | Knowledge |
| Hook Optimization | Three first clips, compare without sound | Here |
| Emotional Rhythm Detection | Write one feeling for each shot. Three equal ones in a row: change one | Here |
| Visual Hierarchy | Blur the still. What is first? | Here |
| Composition Analysis | Edges, space for the eyes, one subject | Here |
| Typography Hierarchy | Two sizes, two weights, clear difference | Here |
| Brand Consistency Checking | Colours measured with `look.py`, logo beside the original | Tested for colours |
| Color Consistency Checking | `look.py` on each shot, stills in a row | Tested |
| Motion Consistency Checking | One set of curves and lengths. `check_motion.py` | Here |
| Scene Continuity Checking | Things, light, clothes, direction before and after each cut | Here |
| Visual Clutter Detection | Count what asks for attention. More than three: remove | Here |
| AI-Looking Artifact Detection | [anti-slop](../../anti-slop/SKILL.md), hands, letters, eyes | Here |
| Caption Readability Validation | `check_words.py` and reading time | Here |
| Audio Quality Validation | `check_film.py`, then listen on a phone | Here |
| Visual Quality Assessment | Stills at full size, corners, text | Here |
| Multi-Pass Video Review | Once for sense, once without sound, once only listening, once for faults | Here |
| Automated Editing Refinement | Fix the three worst points, render, compare. Stop when nothing gets better | Here |

**Faces:** the small YuNet model (MIT, from OpenCV Zoo) comes with `edit.py`. We tested that it finds a face in one public photo. Test it on the user's clip before you rely on it.
