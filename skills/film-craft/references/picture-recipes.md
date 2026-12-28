# Picture recipes: layers, screens, layout, colour and 3D

Sizes are for 1080x1920 unless stated. A matte is the cut-out mask of the person.

Three of these are ready as a tested tool, `scripts/picture.py`:

    python scripts/picture.py screen room.mp4 film.mp4 out.mp4        # a film on a green screen, also with a thumb over a corner
    python scripts/picture.py paper product.jpg out.png --page "#EFEBE2"   # a product photo on a light page with its own shadow
    python scripts/picture.py hue film.mp4 out.mp4 --from "#E4572E" --to "#1F6FEB"   # another accent colour in a finished film

Measured on clips we made, not on real footage: corners at most 0.7 px off, the ground within 1 of 255 of the page colour and no old colour left in soft edges.

Ideas and numbers come from the [free guides of Etheron Club](https://etheronclub.com/g/), in our own words. The name in brackets is the guide, all of them are listed in [etheron-guides.md](etheron-guides.md). The values worked in single films there. We have not tested them unless a script is named, so treat them as starting points.

## Words behind a person

Tested tool: `scripts/behind.py`, see [word-led-films.md](word-led-films.md).

| Does | Build | Use when | Source |
|---|---|---|---|
| Lets hair cover the word | Order: graded room, word, person. Highest matte row is the head line. Put the word's top just under it | Hook with one or two words | [same-footage-a-new-story] |
| Covers only the letter feet | Baseline 15 to 52 px below the head line. That is about 16% of letter height | The whole word must be read | [delegate-the-rest-the-teal-room] |
| Hides the middle letters | Baseline just under the chin. Both ends stay clear of the head | Long word, familiar name | [a-scent-reel-with-words-behind-her] |
| Keeps lines above the head | Set lines 190 to 300 px over the head line and move them with the zoom | Person low in the frame | [crawl-walk-run-the-coast-cut] |
| Fixes the word to the room | Give the word the shot's zoom and pan matrix, then multiply it by 1 minus the matte | Any camera move or punch-in | [a-scent-reel-with-words-behind-her] |
| Stops lamps jumping forward | Dim bright lamps and flames inside the word band before drawing | A lamp crosses the letters | [less-effects-more-feeling] |
| Shows a number on both sides | Digits about 640 px high, count tied to the phrase | One figure is the point | [original-edited-and-the-timeline] |
| Puts a line round someone | Draw the full path under the matte. Redraw only the floor part above it | A route or ring around a person | [a-neon-line-around-a-raw-clip] |
| Rings a person with cards | Place 16 cards on a cylinder. Back half under the matte, front half over it | Showing a body of work | [one-line-per-look] |

## A video on a filmed or 3D screen

| Does | Build | Use when | Source |
|---|---|---|---|
| Finds steady corners | Key the green, fit a straight line to each edge and intersect them. Number corners by the screen's true orientation | Filmed or generated green screen | [a-wave-then-four-looks] |
| Keeps fingers in front | Push corners out 3 px. Let the green key set the edge, then remove spill | A hand holds the phone | [a-mascot-that-walks-out-of-the-post] |
| Separates prop from screen | Prop on `#00FF00`, its screen in `#FF00FF`. The largest magenta patch gives the corners | You generate the prop | [a-restaurant-ad-from-four-ai-takes] |
| Avoids double softening | Draw the page at the screen's exact ratio and pixels. Reduce once, warp once | Every screen insert | [a-silent-ad-on-a-laptop] |
| Stays crisp in close-ups | Warp the film onto the finished picture at full size. Do not bake it into the render of the room | Push into the screen | [one-prompt-a-wall-of-edits] |
| Makes a panel look filmed | Dim the far edge, lift black, add one soft lamp reflection. Moire 0.25%: 1% became stripes | Screen looks pasted on | [an-app-launch-film-made-in-code] |
| Gives the screen real focus | Blur each page pixel by its distance to the lens | Angled laptop, macro | [faceless-videos-on-a-laptop] |
| Pulls out of the screen | Start 1.55 to 1.6x inside. Reach 1.0x in about 1 s with smootherstep and 5 blur sub-frames | Opening that shows where it plays | [delegate-the-rest-the-slate-room] |
| Lifts the video off the screen | Animate its four corners to a free card in 0.5 s. Defocus and darken the room | Move from room to detail | [a-motion-explainer-on-an-ivory-card] |
| Copies real hand drift | Track only still parts, one homography per frame, smooth over 13 frames | Drawn rooms that feel dead | [a-reel-inside-a-reel] |
| Recovers the camera | A rectangle of known ratio gives focal length. `solvePnP` gives position | 3D room must match a clip | [a-glowing-desk-built-in-code] |
| Keeps true proportions | Camera level with the picture's centre. Use lens shift, not tilt, to show the desk | A face plays on the monitor | [a-talking-head-on-a-portrait-monitor] |
| Pins a poster to a board | Generate an empty framed board. Draw the poster in code and warp it to four tracked corners | Words belong in a street | [crawl-walk-run-the-old-town-cut] |

## Light and grain that match

| Does | Build | Use when | Source |
|---|---|---|---|
| Lights a room from its screen | Render room, screen light and screen mask once. Tint the screen pass by the film's average colour per frame | Any screen in a still room | [two-reels-on-one-desk] |
| Makes that light directional | Split the screen into 4x2 or 6x2 patches. One white pass each, multiplied by its patch colour, then added | Colours differ across the film | [a-motion-reel-on-a-curved-monitor] |
| Reflects the film in the desk | Render mirror coordinates once and real surface brightness once. Feed in a small blurred film | Lacquer or stone desk | [a-motion-reel-on-a-curved-monitor] |
| Stops a washed-out film | Mask the lit panel out of its own light passes | Screen turns pale | [a-motion-reel-on-a-curved-monitor] |
| Changes hour or lamp | Render every light in white. Tint and mix later | Several looks from one room | [podcast-clips-on-a-laptop-at-night] |
| Hides the edge of a shake | Render at 1.5x with 8% spare border. Shake room and screen as one | Hand-held look on a still | [a-reel-inside-a-reel] |
| Dims the room, not the person | Lower the plate up to 42% through the matte, slowly | One line needs attention | [a-perfume-ad-bottle-and-all] |
| Joins drawn light and photo | Brighten the picture under the beam, keep its texture and soften the edge with distance | A window or lamp explains it | [open-a-photo-and-show-the-idea-inside-with-claude] |

## Cut-outs, edges and clean plates

| Does | Build | Use when | Source |
|---|---|---|---|
| Puts a photo on paper without cutting | Fit a smooth surface to the near-white border, divide by it, then multiply on the page. The shadow stays | Product on pale studio ground | [four-stories-one-drop] |
| Does it on a dark page | Set black point near 7%, then screen | Object on true black, no dark parts | [a-collage-explainer-in-black-and-white] |
| Cuts from flat white | Remove white joined to the border, then closed holes over 400 to 600 px | Drawn or generated objects | [a-doodle-next-to-every-frame] |
| Chooses the right ground | Solid things on flat green. Glass, sand and light on pure black with a brightness matte | Before generating props | [the-deep-focus-reel-made-with-claude] |
| Makes icons one colour | White line art on black. Brightness becomes alpha, then tint | Icon sets | [a-podcast-take-in-flash-cards] |
| Gains wall above a head | Repeat a clean strip per frame, 60 to 120 px, with a soft join. Shift matte and head data equally | Titles need room | [a-founder-intro-from-one-ai-clip] |
| Builds an empty plate | Locked camera: per-pixel median over frames where the person is elsewhere | Clean-up, reveal of the room | [words-that-move-around-him] |
| Avoids a pale halo | Leave the person out of the blur source. Grow the wall mask about 2 px | Blurred or recoloured wall | [put-your-reel-on-a-monitor-with-claude] |
| Steps out of a window | Whole frame inside the window, matte alone outside. Offset shadow at 30%, only after leaving | One surprise per film | [a-mascot-that-walks-out-of-the-post] |
| Swaps a scene inside a shot | Align two versions to under a pixel. Roll a soft uneven edge down for 1.4 s while the push continues | One thing changed | [a-photo-story-where-every-cut-has-a-reason-with-claude] |
| Enlarges without wax | Mix 50 to 70% AI upscale with Lanczos, once, before crops. One test at 72% looked waxy. Use Lanczos alone on faces | Places and products | [the-after-effects-look-in-code] |

## Layout for vertical video

| Does | Build | Use when | Source |
|---|---|---|---|
| Shows raw, edit and timeline | Bands of 628, 608 and 664 px with thin gaps, all at one moment | Case study | [a-podcast-edit-from-sketch-to-timeline] |
| Makes the timeline true | Build bars from the edit list and ticks from sound times. Playhead at 38%, 8 s scrolls below | Making-of | [original-edited-and-the-timeline] |
| Compares before and after | Result 630x1110, original 330x575 in grey, same frame, labels above | Showing the change | [one-sentence-a-scene-for-every-phrase] |
| Shows four clips | Tiles 432x768 with 28 px gaps. Text over the middle join | Portfolio | [the-four-reel-compilation-made-with-claude] |
| Fits three clips | Each 640 px wide, middle 1080 rows, on 1920x1080 | Landscape showreel | [turn-your-best-reels-into-one-flex-reel-with-claude] |
| Splits speaker and proof | Face 55% of height, fixed-width caption just under the join | Data while someone talks | [raw-take-to-a-data-reel] |
| Moves attention between cards | Active card at 1.1x, others dimmed but playing, hand-over 0.47 s | Two or three equal items | [the-three-app-travel-reel-made-with-claude] |
| Prevents collisions | Measure words before drawing their box. Separate lines need 75 px: 27 looked merged | Every label | [a-night-sky-one-card-at-a-time] |
| Keeps nested text readable | Screen inside a phone frame: 5 lines at 56 px worked, 4 at 42 failed | Monitor scenes | [six-scenes-from-one-voiceover] |
| Ties a title to a screen | Place it 40 px above the screen's top edge | One title in a room | [three-editing-mistakes-shown-live] |

## Recolouring a finished edit

| Does | Build | Use when | Source |
|---|---|---|---|
| Changes one accent | In Lab, rotate hue around the measured source and keep chroma. Use a wide band or old colour stays in soft edges | New brand colour | [swap-the-colour-keep-her-red] |
| Fixes muddy results | Set lightness per target. One red needed x0.86, dark violet to orange needed more light | Hue alone looks wrong | [recolour-when-the-room-matches] |
| Maps a whole ramp | Pair accent, gradient ends, light and shadow one by one at equal OKLab lightness | Many shades of one colour | [make-your-journey-impossible-to-forget] |
| Protects what is real | Work inside a graphics mask and marked times. Leave skin, logos and footage | Graphics over people | [two-reels-on-one-desk] |
| Finds leftovers | Check the 2 to 3 frames of every wipe and flash, plus spill on hands | Before delivery | [restyle-an-edit-in-your-brand-colour] |
| Repaints a wall | Keep brightness, replace colour, retain 10 to 12% of the old | Room fights the brand | [the-poster-reel-made-with-claude] |
| Makes room variants | Multiply a neutral wall render by one colour | Series | [claude-edited-this-the-mustard-room] |
| Matches two versions | One shared tone curve plus a gain per channel. Three separate curves tinted white cloth | Raw beside graded | [the-after-effects-look-in-code] |

## 3D built in code

| Does | Build | Use when | Source |
|---|---|---|---|
| Turns a flat drawing | Compute four corners from a tilt, then warp. Order: move, perspective, turn y, turn x, scale. Shadow uses the same matrix | Cards, notes, phones | [a-product-film-on-a-grey-day] |
| Gives layers real depth | Each layer has a height and its own homography from one camera | Dials, layered objects | [a-luxury-watch-made-only-of-code] |
| Flies over photos | Treat wall and table as planes. Guide the camera with PCHIP keys, which do not overshoot | Desk or gallery | [a-brand-story-with-real-paper-physics] |
| Bends paper | Draw the print on a 10x12 grid. Shade cells by lamp angle. Shadow sharpens near contact | Falling prints | [a-brand-story-with-real-paper-physics] |
| Keeps blurred paper solid | Add sub-frames per sheet, not per whole picture | Fast overlapping sheets | [a-brand-story-with-real-paper-physics] |
| Thickens a tile | Stack 48 thin slices and light the sides from above | One turning tile, no 3D program | [the-swiss-minimal-edit-made-with-claude] |
| Draws a metal ball | Look up each pixel's reflection in a painted studio: soft horizon, two tall lights. Rotate slowly | The subject is metal | [an-evening-promo-in-cocoa-and-sky-blue] |

## Blender

| Does | Build | Use when | Source |
|---|---|---|---|
| Changes a screen without rendering | Save a UV pass: red across, green down. Remap any picture through it and multiply by the blank face's light | Dials, screens, labels | [rooms-that-tell-the-time] |
| Reuses one turning object | Render 72 angles once with alpha | Coin or token seen often | [a-podcast-clip-in-lime-and-purple] |
| Lights a 30 cm set | Main 7 W, rim 5 W, fill 0.6 W. Room lamps are about 10x too strong | Small products | [a-keyboard-made-only-of-code] |
| Keeps macro sharp | At 7 cm try f/11: f/2 held about 0.3 mm. Put the face in the focal plane | Keys, watches | [a-keyboard-made-only-of-code] |
| Tilts to top view without spin | Blend the camera's up vector from sky to object back | Side to overhead move | [a-keyboard-made-only-of-code] |
| Prints on curved parts | Text to mesh, Shrinkwrap, 0.06 mm above | Keys, caps | [a-keyboard-made-only-of-code] |
| Closes holes in letters | Join overlapping outlines before extruding. For small labels use a drawn mask on a plane | Logo from SVG | [storyboard-to-3d-motion-ad] |
| Shapes dark glass | IOR 1.5, colour by volume absorption, two narrow rim strips behind | Bottles | [a-perfume-ad-bottle-and-all] |
| Keeps labels on moving parts | Export each part's projected point for every frame | Parts view | [six-animations-one-line-each] |
| Stops tiles turning to diamonds | Flip around the grid axis, not the ripple angle | Tile walls | [a-3d-ad-built-by-claude] |

## Before you use these

- Remove text only from footage you may edit. Never rebuild a face.
- Check the licence of each matting, fill or upscale model for paid work. Our [effects page](effects.md) already warns about RobustVideoMatting.
- App buttons differ by platform. Our safe areas win over any position above.
