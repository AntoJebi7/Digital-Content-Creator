# Fault finder: what you see, why and what to do

For faults the user or a viewer reports. Our own corrections are in [review-lessons.md](../../../docs/review-lessons.md).

Ideas and numbers come from the [free guides of Etheron Club](https://etheronclub.com/g/), in our own words. The name in brackets is the guide, all of them are listed in [etheron-guides.md](etheron-guides.md). The values worked in single films there. We have not tested them unless a script is named, so treat them as starting points.

"Guides" counts, closely but not exactly, how many guides report the fault. dB gaps are measured in the speech band, 300 Hz to 4 kHz, where the source says so.

## Picture

| You see | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| Pale words vanish on a pale wall or shirt | One text colour for all shots | Switch to dark ink or put a soft dark oval behind the words | 10 | one-template-twenty-stories |
| The 3D room takes the accent colour | Coloured light is too strong | Cut it to a third, then grade the room pass alone | 6 | three-reasons-eight-ai-clips |
| A page is empty at the start or at a flash | Its content fades in too late | Show content on frame 1. Hold the old scene until just before the word | 5 | a-motion-explainer-on-an-ivory-card |
| A round icon looks like a no-entry sign | Diagonal cut through a circle | Cut it upright and drop one half. Test at 48 px | 5 | an-app-launch-film-made-in-code |
| A mirrored strip or head at the edge | Edge fill by reflection | Crop closer or extend the backdrop | 3 | the-liquid-gold-reel-made-with-claude |
| A lamp behind the person seems in front of the words | Its bright spot shines through | Darken bright spots inside the text band | 2 | less-effects-more-feeling |
| Skin looks like wax | Full AI enlargement | Blend it half and half with the original, then add grain | 1 | the-after-effects-look-in-code |
| White cloth gets a tint | A separate curve per colour channel | One shared curve, then channel gains | 1 | the-after-effects-look-in-code |
| First 3D render is white | Lamp power is far too high | Cut watts about ten times before touching anything else | 1 | a-keyboard-made-only-of-code |
| 3D close-up is soft | Depth of field is too shallow | Use f/11 and lift the camera above the part | 1 | a-keyboard-made-only-of-code |

## Motion

| You see | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| Two half-visible cards, people or lines | Crossfade between unlike layouts | Push for 0.40 s or flip. Let old text leave first | 13 | claude-edited-this-the-cobalt-room |
| Something appears, glows or sharpens in one frame | An effect switches without a ramp | Ramp for 0.15 to 0.3 s. Fade blur out with the move | 4 | a-wave-then-four-looks |
| Rebuilt footage stutters | 24 fps material in a 30 fps film | Read the true rate and build at 24 | 3 | rebuild-an-edit-from-an-edited-source |
| A film burn or flash reads as an empty screen | White lasts 4 to 12 frames | Keep white to 1 or 2 frames. A burn goes from red to amber | 2 | raw-vs-edit-perfectionism-cut-live |
| A bright card flashes on return | Hard cut from bright to dark | Crossfade over five frames at 60 fps | 2 | delegate-the-rest-the-teal-room |
| Text repeats in a fast blur | Too few blur samples | One blur along the path, as long as the speed | 2 | a-raw-clip-that-blooms-into-a-lounge |
| Counter flickers | It jumps 5 to 20 steps a frame | At most half a digit per frame | 1 | a-night-sky-one-card-at-a-time |
| Camera stalls before a cut | The move ends too early | Let moves overlap the cut on both sides | 1 | a-true-invention-story-in-14-stills |
| One jolt in a smooth move | Two keys 0.01 s apart | Space the keys out | 1 | an-app-ad-on-two-screens |
| A pendulum snaps like a clock hand | Hand-set keys | Calculate the swing. Pass the bottom within 5 ms of the beat | 1 | a-pendulum-that-writes-the-words |
| Shots end before they register | They are too short for the eye | No shot under 0.7 s | 1 | a-video-essay-in-28-scenes |

## Cut-outs

| You see | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| A seated person floats | The person mask dropped the chair | Add a second, still mask for the chair | 6 | raw-home-tour-to-cinematic-listing-reel |
| Cream parts of an icon disappear | White key is too wide | Use a stricter white limit for that icon | 2 | a-whole-edit-suite-on-one-screen |
| Old colour rims a recoloured shape | Mask edge is locked or hard | Free the outer 4 px and feather it | 2 | swap-the-colour-keep-her-red |
| Recolour also changes wall or skin | Mask works by colour alone | Compare with a clean frame of the room | 2 | recolour-when-the-room-matches |
| Pale halo round the arms | Background blur crossed the person | Blur only outside the mask | 1 | put-your-reel-on-a-monitor-with-claude |
| Objects sit in white boxes | Their white ground is uneven | Divide by the white field, then multiply onto the page | 1 | eight-scenes-on-cream-paper |
| A fast hand vanishes in an effect | Masks fail on motion blur | No mask effects on fast hands | 1 | a-hiring-reel-from-one-waving-clip |

## Screens and tracking

| You see | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| The screen becomes a trapezium | The camera is tilted | Level it and use lens shift | 2 | a-motion-reel-on-a-curved-monitor |
| Background swings when a character is steadied | The whole frame was stabilised | Steady only that layer. Background under 0.2 px a frame | 1 | a-mascot-that-walks-out-of-the-post |
| Tracked object wobbles | The path follows noisy measurements | Allow one direction only, then smooth lightly | 1 | the-raw-to-result-reel-made-with-claude |
| Person slides over the floor | Person and set move separately | One picture and one camera | 1 | make-your-journey-impossible-to-forget |
| Stripes on a filmed screen | Moire texture is too strong | Lower it from 1 to 0.25 percent | 1 | an-app-launch-film-made-in-code |
| Corner jumps when a hand covers it | The corner is tracked directly | Fit the edges and use their crossing | 1 | one-hook-five-headlines |

## AI clips

| You see | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| A silent clip fails to generate | The tool expects sound | Turn on silent videos or ask for soft music | 9 | delegate-the-rest-the-slate-room |
| Wrong clothes or shoes in every clip | The first still was not checked | Zoom in on clothes, feet and lips. Fix the still before paying for video | 7 | one-voice-a-graphic-on-every-line |
| Hands count, point or wave | The script suggests gestures | Ask for resting hands. Check every 6 frames, full lower half | 6 | three-reasons-eight-ai-clips |
| Face changes or picture breaks near the end | Eight second clips drift late | Use nothing after about 7.2 s | 5 | a-silent-ad-on-a-laptop |
| Host freezes while the camera moves | A still fills the pause | Use quiet moving frames or cut to the next person sooner | 2 | the-neon-stage-podcast-reel-made-with-claude |
| A tripod appears | The prompt names it | Remove the word | 2 | a-mascot-that-walks-out-of-the-post |
| Clip opens on a blink | Eyes are half shut for 0.2 s | Inspect frames 0 to 12. Ask for open eyes | 1 | one-sentence-a-scene-for-every-phrase |

## Sound

| You hear | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| Effects are lost | One loud hit sets the level for all | Set each sound alone. Clicks about 17 dB under the voice | 8 | seven-reels-from-one-raw-take |
| A word drowns under a hit | The effect lands on it | Move it into a pause. A 5 dB gap failed, 13 dB worked | 6 | open-a-photo-and-show-the-idea-inside-with-claude |
| First word is clipped | Speech search began at 0.10 s | Search from frame one | 5 | crawl-walk-run-the-coast-cut |
| Ticks, rattle or tones in a separated voice | Remains of old effects | Find them in a spectrogram and remove them | 4 | rebuild-an-edit-voice-and-all |
| Holes inside a sentence | The voice was cut to fit pictures | Keep the voice whole and move the pictures | 3 | turn-your-voiceover-into-posters-with-claude |
| Voice cracks | It was stretched up to 1.6 times | Record again at the right length and play at 1.0 | 1 | the-before-after-reel-made-with-claude |
| A cut is audible between joined words | The join is only 19 dB down | Keep them together. Joins sit 27 dB down or more | 1 | the-focus-routine-reel-made-with-claude |
| Buzz in the pauses | Room tone contains bits of speech | Build it from the quietest frames | 1 | the-neon-stage-podcast-reel-made-with-claude |

## Words

| You see | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| The head hides a letter or digit | Word height is fixed | Follow the top of the head per frame, through each zoom | 7 | a-neon-line-around-a-raw-clip |
| Graphics miss the word | Transcript times drift and hide pauses | Correct starts and ends by loudness | 4 | raw-take-to-a-data-reel |
| Transcript skips or invents a word | A long file or a breath | Transcribe line by line and listen to the snippet | 3 | a-runway-story-told-in-photos |
| A letter is misread | Thin crossbars or an unclear italic | Change the font. Read captions letter by letter | 3 | three-editing-mistakes-shown-live |
| Label box stays after its word | Box and word fade separately | Share one opacity. Draw nothing under 4 percent | 1 | a-talking-head-on-a-portrait-monitor |

## Export

| You see | Likely cause | Fix | Guides | Source |
|---|---|---|---|---|
| A finished file is overwritten | Only part of an old job was stopped | Stop the whole job, including its loop | 2 | learn-editing-in-order-the-coast-cut |
| Render stops halfway | Damaged picture or full disk | Read every PNG back and check free space first | 2 | a-founder-reel-with-a-robot-editor |
| Two renders differ | Python `hash()` changes each run | Seed with `crc32` | 1 | a-keyboard-made-only-of-code |
| Peaks clip only in the finished file | AAC raised the first hit to +3 dBTP | Add a 6 ms fade-in and measure the AAC file | 1 | one-template-twenty-stories |

## Measure before showing

| Check | Value and tolerance |
|---|---|
| Unplanned jumps | 0 frames that change over 3 times the local median |
| Frozen host | 0 still runs of 12 frames or more |
| Lips and voice | Within 1 frame at 30 fps. Lips close on m, b and p in the final file |
| Weakest word | 8 dB or more above music and effects together |
| Pause noise | 35 dB or more under the words |
| Graphic and its word | Within 1 frame |
| Repeated sound | 3 uses at most |
| Face on a filmed screen | Width to height within 3 percent of the source |
| Restored or enlarged clip | Scaled back down, average difference from the original about 2 of 255 |
| Exact frame count | Difference 0 |
