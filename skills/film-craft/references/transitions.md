# Transitions

Checked on December 23, 2026. The plain cut is the default. In 150 films from 70 years it was by far the most common change ([study](https://doi.org/10.2190/em.29.2.b)). Use anything else only when time, place, topic or viewpoint changes and the viewer should feel it. The table is our own craft guide.

First write for every join what changes: the thought, the time, the place, the topic, the viewpoint or nothing. For "nothing" and "the thought" cut plainly. One main kind and one special moment are enough for a film under a minute, two kinds up to ten minutes. The same meaning always gets the same transition.

A cut hides best when movement starts right after it and the sound runs across it.

## Choose by meaning

Frames count at 30 a second. Double them at 60. Sound is the moment of its loudest part.

| Meaning | Transition | Frames | Sound | Build | Dated when |
|---|---|---|---|---|---|
| The next thought | Plain cut | 0 | The place's own sound | join | never |
| Same moment, new view | Cut on the action | 0 | The contact runs across | join | the direction flips |
| The next place calls | Its sound comes first, J cut | sound 6 to 20 early | New place early | shift the sound | the lead is unclear |
| The thought stays | Its sound stays, L cut | sound 6 to 30 longer | Old place lingers | shift the sound | voices overlap |
| These two are one idea | Match of shape | 0 | One tone bridges both | same box on both sides | it needs explaining |
| The energy goes on | Match of movement | 0 | Whoosh on the cut | same speed and direction | it slows at the cut |
| Contrast or a joke | Smash cut | 0 | Loud to silent, exact | join | used twice |
| Time was trimmed | Jump cut | 0 | Room sound goes on | scale 8 to 15% | on every breath |
| Time passes, a memory | Dissolve | 12 to 24 | Both places overlap | `xfade=fade` | between two screens |
| A chapter ends | Dip to black | 8, hold 4 to 12, 8 | A tail, then new air | `fadeblack` | no chapter ends |
| Light, a memory, a restart | Dip to white | 6 to 10 | Soft air | `fadewhite` | it plays a camera flash |
| A new section | Dip to the brand's colour | 6 to 10 | One low tap | full colour | every section has another colour |
| Next in a row | Push | 10 to 16 | Short slide | `slideleft` | directions change at random |
| New on top of old | Cover | 10 to 14 | Paper or panel lands | `coverleft` | deep false shadow |
| It was underneath | Reveal | 10 to 16 | A soft lift | `revealleft` | it slides and fades |
| Compare | Hard wipe | 8 to 14 | Thin swish | `wipeleft` | star or clock shapes |
| The world changes the scene | An object wipes | 6 to 14 | The object's sound | mask from the object | the object has no reason |
| Into this detail | Circle from the real point | 10 to 18 | A click at the start | `circleopen`, canvas clip | always from the centre |
| Go inside | Zoom through | 12 to 20 | Rises to the middle | scale or 3D camera | in every scene |
| Part of something larger | Pull back | 18 to 30 | The space opens | camera | it copies a drone |
| Same thing, new state | Shared object | 14 to 24 | Soft contact on the last frame | move and resize one box | its contents stretch |
| One becomes the other | Shape change | 12 to 20 | Small texture | vector path | the two have no link |
| A word opens the scene | Through a letter | 14 to 24 | One swell | clip to the text | the word is empty |
| Same time, elsewhere | Whip | 6 to 10 | Whoosh on the cut | real blur, `gblur` | more than two a minute |
| Energy, arrival | Speed ramp | 8 to 20 | Pitch follows | `setpts` | hands smear |
| Remember this | Freeze, then go | hold 12 to 30 | The music stops | `tpad` | a record scratch |
| Two sides meet | Split screens join | 12 to 20 | Two sounds become one | `hstack` | four panels |
| One of many | A grid builds | 14 to 24 | Few small clicks | canvas | every tile bounces |
| A new page | Page turns | 16 to 26 | Paper lands | bent plane in 3D | a curl on ordinary video |
| Past something | Move through depth | 10 to 20 | The near thing passes | 3D camera | an empty tunnel |
| Attention shifts | Focus moves | 10 to 18 | The tone shifts focus | blur crosses | used as "premium" |
| Day or mood changes | The light changes | 12 to 30 | A switch, if visible | lights | a random light leak |
| Cause and effect | The data travels on | 14 to 24 | A small arrival | draw the path | a glowing line to nowhere |
| Handmade or old | Ink, grain, print | 12 to 24 | The real material | brightness mask | the subject is digital |
| A real fault | Glitch | 3 to 8 | Matching noise | shader | it only means "tech" |

- **Real footage:** cuts, sound that leads or stays and now and then a dissolve or a whip. Keep the direction of travel.
- **Screens:** shared object, circle, push or data. Never dissolve between two similar screens, because the words double.
- **3D:** move the camera or change the light. No flat wipes over a 3D world.
- **Words:** the old line is gone two to four frames before the middle. The new one starts two to six frames after the scene stands.

A plain cut needs no whoosh. Give effects a `hit` in [add_sound.py](../../sound-and-assets/scripts/add_sound.py) and they land on the frame.

**Ready to use:** pixel wipe, matched cuts, button fill, subject flash, torn print and more are working moves with frame counts in [edit recipes](../../shot-moves/references/edit-recipes.md).

## Free code

- [gl-transitions](https://github.com/gl-transitions/gl-transitions): 501 shaders, MIT except two BSD files. Best for canvas and three.js. Keep the author line. Start with `Directional`, `CrossZoom`, `WhipPan`, `CircleOpen` and `FilmDissolve`.
- [FFmpeg xfade](https://ffmpeg.org/ffmpeg-filters.html#xfade): 58 built in. A normal dissolve is `fade`. The one called `dissolve` is pixel noise. They run at an even speed, so use [xfade-easing](https://github.com/scriptituk/xfade-easing) (MIT) for smooth starts and stops.
- [HyperFrames shader transitions](https://github.com/heygen-com/hyperframes/tree/HEAD/packages/shader-transitions): Apache 2.0.
- Remotion is free only for people and companies of up to three, so nothing here depends on it.

## Check

```bash
python scripts/check_film.py film.mp4
```

It finds a single black, white or stray frame, which FFmpeg's own check misses. Then look at each transition: three frames before, all of it and three after.
