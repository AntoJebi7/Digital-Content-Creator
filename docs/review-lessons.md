# Lessons from reviews

Every correction a client or user makes is written here the same day: what was wrong, the rule and how to check it. Read this list before starting a video and go through it again before showing one.

## Story and message

| What was wrong | Rule | Check |
|---|---|---|
| A demo showed a typing mistake being corrected. Viewers thought the product makes mistakes | Never show an error, a typo or a failure inside a product demo, not even one the product fixes. Show the clean question and the good answer | Read every message on screen as a stranger would. Could one still frame be misread? |
| The film began in the middle of the story | Open with a short logo intro of 1 to 2.5 seconds that moves from its first frames, then go straight into the problem. Skip it only for feed adverts or when the user says so | Is the logo complete before second 2? |
| A corrected version and a new version were both wanted | Keep every version as its own file and never overwrite one the user has seen | List the files with their length in the message |
| A payment went from the button straight to done | Show every handover. When a button opens a page, show that page where it really opens. Ask if that is inside the app or in the phone's own browser. Copy the real one from a phone screenshot. In WhatsApp it is full screen: a dark bar with a close cross, the title WhatsApp over the small link and three dots, then the page. No address pill and no bottom buttons. Keep that bar in view while the person pays, then the action, then the result. Hold the page for at least 2 seconds | Can a viewer say where the payment happened? Use a sample link that ends in `.example` |
| Live prices appeared without showing where they come from | Show the source. Draw the request going out and the answer coming back between the product and the other system, name both and keep a small source line beside the result | Can a viewer say where the numbers come from? |
| Slow, even pace | An energetic cut moves something with meaning every 1 to 3 seconds, gives each new idea 4 seconds or more and each line its reading time, lands its big moments on the beat and stays under the length asked for. A faster cut needs a new edit, not the old one sped up | Note the start of each scene. Any scene over 5 seconds needs a reason |
| A film about one person's life was to speak for every person like them | Ask at the start: one named person or anyone? For anyone, leave out names, dates, pay and employers on screen, in the voice, in file names and in the post text. Keep the true details in private notes | Search the script, the subtitles and the post text for each private detail |
| Place names were spoken although the user only wanted them seen | Write a place and a time on the screen over a picture of that place, as in a feature film. Speak them only when asked. Never on plain black | Read the voice script alone. It names no place |
| The film ended on the gift and never showed the person who receives it | When someone is given something, show them receiving it. A quiet shot with no words can say the most | Does the last scene answer the question the film asked? |
| A new last scene was built at home, but the story had the person abroad | Before building an added scene, say in one line where the person is, who is there and what they hold. Compare it with the scene before | The user can correct the line before anything is drawn |

## Brand

| What was wrong | Rule | Check |
|---|---|---|
| The end screen used another file of the same logo and its letters did not match | Use the exact logo file the user gave. A second file, a white version or a redraw can have different letters | Put the logo in the film beside the original at the same size. Letters, spacing and colours must match |
| A small logo looked soft when enlarged | Cut it into clean pieces at a larger size and compare them with the original. Never type the name in a similar font | Measure the difference between the two pictures |
| The colour list used the bright accent from the logo, but the client meant the calmer colour of the product | A logo colour and a product colour can differ. Read the main colour from the real product, show both and ask which one leads | The buttons in the product and the main colour in the work match |
| Colours looked slightly green after export | Check that white is still white in the finished file | Read a white pixel from the video |

## Voice and music

| What was wrong | Rule | Check |
|---|---|---|
| The voice sounded slow and like a machine | Choose a natural, conversational voice and not an announcer. Write short spoken sentences with small reactions. Aim for 165 to 190 words a minute, less when the film explains steps | Divide the words by the minutes. Listen to one short sample before paying for the whole script |
| The music was slow, lazy and like any other stock track | Make music for this film: its own hook, 118 to 128 beats a minute for energy, drops on the big moments and a stop before the largest one. See [make_beat.py](../skills/sound-and-assets/scripts/make_beat.py) | Would this track fit ten other videos? Then change it |
| A free voice made on the computer was used in a finished film and did not sound good | Use ElevenLabs for every spoken film. Compare its remaining credits with the whole script first. If they do not cover it, make no computer voice: use the person's own recording or tell the story with words on screen, music and effects. A computer voice is only for timing a draft | Name the source of the voice in the message. A finished film never holds a voice from Kokoro, Chatterbox, Windows or FFmpeg |
| A whoosh or riser came late although its start was right | Place an effect by its loudest moment, not by the start of the file. Use `hit` in the cue list | Measure where the peak lands. It may miss by one frame |
| Sounds and songs came from one small synthetic set | Search the large catalogue of recorded sounds first and take sounds from the real world of the film | No whoosh is used twice in a row |
| A source was suggested that needs a sign-up | Only offer what works without an account or key | Test each source signed out |
| Music covered the voice | Keep the voice 12 to 14 dB above the music while someone speaks | [voice_mix.py](../skills/sound-and-assets/scripts/voice_mix.py) prints the levels |
| The sound stopped before the picture ended | Sound and picture must have the same length | Compare both with `ffprobe` and turn the finished sound back into text to find missing words |
| Thirty short recordings are slow to make and the voice changes between them | Give the user one script to copy whole, a blank line after every line. Cut the one recording with [split_voice.py](../skills/sound-and-assets/scripts/split_voice.py) | It finds as many parts as the script has lines and no line is marked LISTEN |
| The average gap between voice and song was right, but one line drowned in the chorus | Measure every line by itself. `voice_mix.py --even` lowers only the loud part under it | The weakest phrase it prints is near the wanted gap |
| A scene was added after the song had been cut to the film | Repeat 4, 8 or 16 bars with [extend_song.py](../skills/sound-and-assets/scripts/extend_song.py), so the real ending of the song still meets the credits. Put the join under a spoken line, where the song is low | Everything after the join moved by whole bars and still sits on the beat |
| The user chose a famous song for a personal film | It is their choice. Say once that a site may mute, block or claim the film and that a credit is not permission. Keep the song out of any public folder. Offer a free song under the same picture | The message says it. The first upload is unlisted |

## Picture

| What was wrong | Rule | Check |
|---|---|---|
| A bare screenshot on a plain slide | Move the camera, let the screen work and add one clear line of text | Is anything on screen just a slide? |
| Words lay over a phone or over each other | Measure the text in the largest state it reaches, not only at rest | Look at stills at the start, middle and end of each entrance |
| A dark panel behind a phone in a white film | Keep the ground light unless the dark has a meaning, such as night | Look at all stills side by side |
| A layer stayed visible or never appeared | Easing curves may never return exactly 0 or 1. Clamp the ends before using them to show or hide something | Still frames just before and after each cut |
| A tilted or zoomed screen looked soft while the captions were sharp | Chrome draws a 3D layer at its layout size and then enlarges it. Lay the screen out at twice its size with `zoom: 2` and halve it in the 3D scale | Look at one close-up at full size and compare small text with a caption |
| Parts of a scene with many large screens came out blank | Every layer needs graphics memory. Load only the screens a part needs and keep small ones at normal size | Check stills from the scenes with the most screens, not only the close-ups |
| The picture went empty for a moment between two scenes and the fit check still said ok | Overlap the change: the next thing is already visible before the last one has left. The fit check only judges what is on screen, so nothing on screen passes it | The render prints `blank ok`. Every time under `BLANK` is wanted or fixed |
| The fit check said ok while a title drawn on a canvas was cut at the edge | The check now reads canvas words too, but not whether something is painted over them. Look at every still, also when all checks pass | `render.mjs --fit` and a sheet of stills |
| The finished file was smaller than planned | Read the real picture size of the file, never the setting | `ffprobe` shows width, height and frame rate |
| A film stopped at the very end because one sound name did not exist | Check every sound name against the list in the sound kit before a long render | Make the sound first, it takes seconds |
| A slide showed Arial in the check picture although the font was packed in the file | PowerPoint's picture export skips packed fonts. Its PDF export draws them | Check slides from the PDF |
| One word stood alone on the last line of a title | Break earlier so the last line holds two words or more. Keep a highlighted pair together | Look at the overview of all slides |
| A screenshot on a slide lost its edges | Fit the whole screen first. Crop only when the plan names the part to show | The full screen is visible |
| The first slide named one thing and its picture showed another | The picture on a cover shows the thing in the title. When either one changes, check the other and the line below it | Cover the title. Does the picture alone say the same? |
| A wide screenshot was cut out of another slide and placed small on the cover. It looked flat, its text could not be read and much of the slide was empty | Do not reuse a cut-out. Lay the screen out again for the space, as in [a strong cover](../skills/slide-deck/SKILL.md#a-strong-cover) | The main numbers can be read in the slide overview |
| A picture was taken from a slide and its "Sample data" label stayed behind | The label travels with the picture. Put it inside the picture, small and in a quiet place | Every picture with made-up numbers says so by itself |
| A client's photo was cropped to make a second picture and a blurry copy stayed in the folder | Use the client's photo whole. If another one is needed, ask for it. Hand over only the sharpest copy of each picture | Compare the size and edges with the original. No second, smaller copy in the folder |
| A logo at the start and the end sat on a card with a shadow over a coloured ground | Show a logo large on a plain white ground. No card, no shadow, no tint | Look at the first and last seconds. Only the logo and its line are there |
| A logo looked cut because one piece had a gap waiting for the piece that lands later | Show every shape whole from its first frame. Open the gap only as the second piece arrives, then finish on the exact logo | Stop the film before the second piece lands. The first shape looks complete |
| Music under a voice was too quiet and the film lost its energy | Keep the voice about 12 to 14 dB above the music while someone speaks and let the music rise in the pauses | Measure the gap. Read the finished mix back with speech to text and compare it with the script |
| A phone was a plain rounded frame or had a thick black border | Draw the real phone: metal edge, side buttons, a hairline screen edge, camera island and status bar. Show the real app inside | Put a still next to a photo of the phone |
| A long guided tour was correct but flat | Pull back for a short part title, dive in again, zoom close on each change and use a magnifier or a short label where the eye should go | Every part has at least one close-up. No label covers the text it explains |
| Music written by a script was called generic twice | Offer a produced track with a free licence, with no voices in it | `check_voices.py` says clean for the whole film |
| Extra features were added to a film that had a reference | Follow the feature list of the reference. Suggest extras, do not add them | Compare the two lists line by line |
| Things jumped on their first frame and then crawled, so fast moves showed steps | A film curve starts softly: less than 12% of the way in the first frame at 60 frames a second. Curves made for apps start too hard | `render.mjs --motion`, then `check_motion.py` |
| The camera was fine at 60 frames a second and stuttered at 30 | The fastest clear camera depends on the frame rate: 14% of the width a second at 24, 18% at 30, 40% at 60 | [motion.md](../skills/film-craft/references/motion.md) |
| Curvy fonts, long dashes, cards with a coloured edge, gold or neon shine | Not used here. See [brand-and-type.md](brand-and-type.md) | `python scripts/check-text.py` and the anti-slop check |
| A cinematic one-shot film was good but the user wanted fast, sleek interface motion | Ask for one or two films they like before choosing the category. Learn how those move and make an original one | [sleek-ui](../skills/promo-video/references/sleek-ui.md). Put the new film beside the reference |
| A soft glow on a pale ground showed rings after compression | Keep pale grounds flat. Use glows on dark or strong colours | Look at a frame of the finished file, not the still |
| Two 3D worlds dissolved into each other and the hero showed twice for a moment | Both cameras aim straight at the hero before the dissolve starts, so it sits on the same spot in both | Look at ten pictures across each join |
| Small lights were built but never added to the scene, so the film looked poorer and nobody noticed | After building a part, look for it in a still at full size. Missing things give no error | One still for each thing on the list of parts |
| A light dropped in one picture of a slow fade | One fade for each light. Two fades that overlap cut each other short | Compare every picture with the one before it. A single high value outside a cut is a fault |
| An endless zoom jumped where one world became the next | Every world uses the same camera and opens through a flat hole at the same depth. Restart each world's clock when the loop turns | Compare the last picture with the first |
| Sugar and glitter made from square cells looked like pixels | Use round dots or smooth noise | A full-size crop of the finished file |
| The end card stood still for ten seconds | Keep the last picture alive: light that travels, sparks, sky, a slow camera | No stretch of five seconds without a new movement |
| The picture was liked and the song was not. Older stock music sounded dated | Choose modern music first. When the music carries the film, offer three different songs under the same picture and let the user pick | Three files with the same picture, one for each song |
| A new song had another tempo, so the changes missed the beat | Bend the film's clock to the new tempo and cut the song on its bar lines. Do not stretch the song | Each big moment lands within one picture of its beat |
| The sound step stopped near the end of a long mix and never finished | Hold the mix open with a silent track of the exact length. Do not pad after the mix. The padding step in FFmpeg 9.1 can freeze or cut everything when one effect ends | No silence that was not planned. An equal length alone does not prove it |
| A white flash turned the picture grey | A flash brightens the background only. It never lies over the subject as a veil | One still at the middle of the flash |
| Cards that flew back to the screen vanished before they landed | Hide a card only after its copy on the screen is back | Three stills across each landing |
| 3D words on a coloured set looked dull and brown | Give letters a little light of their own and a soft light from the camera side | Words read clearly in a small picture |
| Loose objects flew in front of the screen and hid the words | Keep loose objects behind the phone and the text. Only the hero may pass in front | Read every word in the stills |
| A portfolio film with thick 3D letters, glossy shapes, a rainbow gradient and a new loud ground for each scene was called childish | Use flat type, black and paper grounds and one solid accent. Put depth into light, lens, shadow and camera, not into the letters | Shrink the stills to one sheet. It reads as one brand with one accent |
| A name written on small keys in the first scene could not be read | The first scene shows its words large and flat, one at a time, and holds the full line for a second | Read the first five seconds at phone size |
| Air whooshes on every change were disliked although the other effects were liked | Mark a change with a short low knock and a dry tick. Keep a climbing tone for the two or three biggest moments | List the sounds by name. No whoosh unless the user likes it |
| A person did not want their photo in their own film | Ask before a face is used. A mark, a cursor or an icon can play the person. Look for the photo inside recorded pages too | Search the recording and every still for the face |
| 3D letters such as H and L came out as other shapes | Some fonts have outlines that cross themselves. Merge the outlines before making them solid | Draw the whole alphabet once and read it |
| Moving panels were fine in stills and black in the finished film | Never free a picture from memory while a panel still shows it | Look at two pictures a second from the finished file |
| A person's hair looked like another people's hair | Look up the usual hair, skin and clothes of the person's region before modelling. Follow the comb direction and keep a soft hairline | Enlarge the face in a still and name what you see |
| Seven style previews took too long and the client asked for three | Show the first finished preview at once. Offer three strong looks before making more | One preview is out before the second is polished |
| 3D fog hid the background and the words | Start with a tenth of the fog and compare with and without it. See [cinematic-3d](../skills/cinematic-3d/SKILL.md) | Far things still have shape. Words read at phone size |
| A Blender script from an older tutorial stopped, because names and nodes changed in version 5 | Ask Blender which settings exist before writing, then render one still per step. See [blender-steps.md](../skills/cinematic-3d/references/blender-steps.md) | Every step renders alone and the console shows no error |
| The last word of a line came in just before the line left | All words are up in the first 60% of the shot. Test the frame where the last word lands, not only the middle | One still at that moment for every line |
| Subtitles stood on a chair, a balloon and a lit window | Plan the empty place for words with the camera, before the objects. Then measure with [check_words.py](../skills/film-craft/scripts/check_words.py) | 4.5 to 1 or more, 3 for large titles. No thing touches a letter |
| A city could have been anywhere | Use two or three landmarks everyone knows, in their true shape and place, with floors, frames and rooms behind the windows. Add the name of the place on the screen | Cover the words. Someone still names the city |
| People in one family differed in height, age and skin from shot to shot | Write a small table first: height, skin, hair, clothes and age for each person. Build every shot from it | Cut the people out of all stills and put them side by side |
| A smile was lost because the face went dark as the head lifted | Light the face for the end of the movement. Let a soft warm light rise with the head | Still at the start, the middle and the end of the movement |
| Text printed on an object touched the thing beside it | An object with words needs its own clear space, like a logo | Look at each printed word at full size |
| Two renders at once reached the same shot and one failed | Two at once is safe for browser renders on a normal PC, but each gets its own list of shots | No shot name is in both lists |
| A quick test beside a running Blender render made 50 of its pictures black, without a clear error | One Blender render at a time on one graphics card. Check every picture afterwards with [check_frames.py](../skills/cinematic-3d/blender/check_frames.py) | The script finds nothing |
| Friends in a last fight looked like bodyguards of the main person | Equal people stand in one row, same size, and each gets the same time for their own strike | Cover the names. Nobody looks like the boss |
| Effects were added because they exist, so the picture looked like a game | Name the reason in the scene for each effect and leave out the rest. See [fourteen words](../skills/cinematic-3d/references/fourteen-words.md) | The same still with the effect off. If nobody sees a difference, it goes |
| A word behind a person shone faintly through their hair | The mask is often only partly solid in thick hair. Make it solid where the colour differs from the wall and keep only the thin outline soft | Zoom three times into hair and shoulders on a still |
| A word behind a person could not be read | The head hid the middle letters. Move it above the head or choose a longer word | Someone who does not know the word reads it aloud |
| A foot sank, the other hung in the air, figures glided or stood like statues | The movement must know the ground. Walk with steps, breathe when standing. See [body-physics.md](../skills/blender-film/references/body-physics.md) | `qa.py` 40, 41, 42 and 110 are quiet |
| Only the hand moved and the person looked like a robot | A reach starts in the hips. Back, shoulder and weight go with it | `motion.person` has no problems |
| Hands went into walls, the body and the mouth, a held box into the belly | Hands get a surface, not only a target. What is held counts as part of the hand | `hands.clash` finds nothing |
| A figure went into the car that hit it and the car slid on | From the hit on physics moves the body. The car brakes as on a real road and comes on a real road | `character.hit`, `motion.car` |
| White dots on wet ground, dotted skin, torn wheels | Details smaller than a pixel fade, more samples for soft light, more blur steps for wheels | `qa.py` 82 and 94, then the still at full size |
| A repair against dots also took the rain rings and made puddles dull | A repair is only done when the picture still has everything it should have. Each layer fades by its own size | Before and after side by side, not only the number |
| Blood drops hung as round balls | Drops fly in curves, get long and lie flat | `motion.hangs` |
| A car was still rolling when the shot ended | Braking takes twice as long as the same way at full speed. Plan the stop first, then the start | `drive` says `stops: True` |
| New words came while the old ones were still there, so two sentences lay on each other for a moment | Old words leave first. New ones wait until their place is free, also inside a box that still grows | Look at pictures from the middle of a change, not only at the resting screens |
| Words disappeared under their own button while it moved | What is lifted takes everything on it along. What leaves stays above the thing it belonged to | `ui.mjs check` |
| A carried card, a menu entry or a loader flew in from a wrong place | New things in an open box only fade in. They do not repeat the entrance of the box | `ui.mjs check` finds jumps |
| Every test was green and a real downloaded car still stopped the check | Test each tool also on real files from outside: turned main parts, floors inside, pictures with fine structure | One full film from start to end before saying it works |
| Words were clear of the product at the start of the shot and touched it at the end | Place words for the whole camera move. Compare the first and last picture of each shot | Stills at the start and end of every shot with words |
| A film with grain became 65 MB | Keep one master and make a second, smaller file for posting | Look at the file size before handing over |
| A zoom jumped back for one frame when the next move began | The next move starts with the value the last one ended with | `check_film.py` calls it a stray frame. Look at eight frames in a row there |
| Words inside a clip lay behind the headline | Blur and darken the upper part of such clips or take another second | Sheet of the whole film, four pictures a second |
| A name badge on every shot looked like a plaster | The name belongs to the design: on a pointer and large in intro and outro, not as a small header line | Cover the badge with a finger. If the picture gets better, it was a badge |
| Thick 3D letters in a reel looked bad | Text stays flat, large and straight to the viewer. Depth is for objects and pictures | Look for a side face on any letter |
| Music and effects fought, nobody knew what to listen to | The song leads, few effects in its key, 11 to 20 dB under it in loud parts | Measure effects against the song for each part |
| Plain bold words on a still page were called basic | Letters pass through several faces, the camera flies and ends straight | Watch without sound: does the camera ever move? |
| A name or a word alone on black looked empty | Give each scene its own ground, dark and calm behind the words | Is there something to look at besides the word? |
| The thumbnail was a wall of small pictures | One strong picture, two words | Look at it 180 pixels wide |
| Nobody understood the intro, because the title was tiny | The title fills the picture for at least one second and a half | Show the first six seconds on a phone and ask what the film is |
| A showreel of full screen clips with headlines was called basic and dated | Flat, large words lead, clips live inside objects. Real intro, real outro. See [showreel](../skills/film-craft/references/showreel.md) | Put stills beside the user's example at the same size before rendering |
| A number plate looked stuck on, then bent | Small, dark, bolted, almost flat and in capitals like real ones | Hold a photo of a real plate beside the still |
| A closing name in glowing red was not professional | The ending uses the real logo and grows out of something in the last scene | Would the maker of the logo accept this picture? |
| Single frames were right, the film had errors in between | Test the first, middle and last picture of every moving shot, not only the storyboard still | Contact sheet of each shot before the long render |

## Adding a lesson

Add one row in the matching table. No client names, no product names. If a script can test it, add the test. If the same mistake happens twice, move the rule into [CLAUDE.md](../CLAUDE.md).
