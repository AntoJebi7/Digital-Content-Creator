# Cutting recipes: plan, cut, repair and check

Pauses are shortened by `../sound-and-assets/scripts/speech.py tighten`, which keeps picture and voice together. `speech.py rate` finds the true frame rate. When a job runs in [video-use](../../video-use/SKILL.md), its own cutting rules stay in force.

Ideas and numbers come from the [free guides of Etheron Club](https://etheronclub.com/g/), in our own words. The name in brackets is the guide, all of them are listed in [etheron-guides.md](etheron-guides.md). The values worked in single films there. We have not tested them unless a script is named, so treat them as starting points.

**Rights:** rework another maker's edit only with permission. Take its structure and timing, never its pictures, words or sound.

**Voice:** ElevenLabs or the user's own recording. The AI clips below are silent.

## Plan from a script or voice

| Technique | How | When |
|---|---|---|
| Photo test | Could you photograph what the phrase names? Show that. If not, stay on the face and set the key word large. [one-sentence-a-scene-for-every-phrase] | Choosing cutaways |
| Face or picture | Face for opinions, turns and direct address. Picture for a number, person or object. [show-the-story-he-is-telling] | Talking heads |
| Object table | One row per line: words, one object, how it enters, what it does on the stressed word, how it opens the next scene. A line without an object is rewritten. [edit-videos-like-mine-with-claude] | Explainers without a host |
| Symbol test | The object must read as a silhouette on a phone, look good while turning and not be the first idea anyone has. [open-a-photo-and-show-the-idea-inside-with-claude] | One object carries the film |
| Deny, then explain | 30 to 40 words. Reject the obvious answer, name the real one in a very short line, then show how it works. [open-a-photo-and-show-the-idea-inside-with-claude] | 15 s ideas |
| Six-line story | 43 to 50 words in 17 to 20 s, 5 to 9 words a line. Start with a visible problem. The last line changes the meaning. [a-photo-story-where-every-cut-has-a-reason-with-claude] | Short true stories |
| Four-line app advert | About 20 words: a question answered with yes, a reply of four words or fewer, the gain, the action. 5.4 s of voice sat in 13.6 s, so the app fills the silence. [turn-four-sentences-into-a-moving-app-ad-with-claude] | App adverts |
| Nine-line advert | Open with a question and the growing problem, show the delay and its price, then the tasks it causes. Turn to the product, back it with facts and close with one action. About 22 s of voice. One scene type for each job. [a-food-waste-app-ad-in-tomato-and-lime] | Series of adverts |
| One tap per scene | One verb, a headline of 3 to 4 words and one visible tap that causes the next scene. No tap to name means no scene. [a-launch-film-in-golden-hour] | Product films |

## Keep picture, voice and sound on one clock

| Technique | How | When |
|---|---|---|
| One beat file | Every word, cut and move time lives in one file that picture and sound both read. [delegate-the-rest-the-terracotta-room] | Every coded film |
| Named beats | Store times as an offset from a word, such as 0.10 s after the line. Changing one pause then moves everything. [a-motion-film-without-after-effects] | The voice may change |
| Find the word, not its number | Look a cue up by its text within the line. A new take keeps its cues. [an-invoice-app-ad-timed-to-a-voice] | Several voice takes |
| Screen text from the transcript | Read counters and quotes from the transcript. Do not retype them. [crawl-walk-run-the-snow-cut] | Word graphics |
| Room for a click | Widen the gap after the product line, there from 0.36 to 0.86 s. The press waits for the end of the word. [an-invoice-app-ad-timed-to-a-voice] | Screen action after speech |
| Stable random | Seed from a CRC32 of the item's name. Python's `hash()` changes text values between runs. [a-keyboard-made-only-of-code] | Several programs share one motion |

## Choose takes and moments

| Technique | How | When |
|---|---|---|
| Gesture map | List where hands move and where the person is still. Use a striking gesture once, since a repeat looks like a loop. [a-founder-reel-with-a-robot-editor] | Few clips |
| Slide the window | Start the clip earlier or later so its event meets the word. An event at 3.0 s with a start at 2.1 s lands 0.9 s into the shot. [a-mafia-story-told-like-a-documentary] | Gestures, impacts |
| Calmest three seconds | Measure shake in each candidate and take its steadiest 3 s. [b-roll-on-every-word] | Handheld cutaways |
| Start on action | Begin where a card turns, a number counts or a title lands. Avoid odd faces and blank pages. [app-promos-on-a-midnight-laptop] | Showreels |
| Closed mouths | Without a voice, reject every clip where lips move. Check a strip of mouth crops. [the-first-second-fixed] | Silent films |

## Cut speech

| Technique | How | When |
|---|---|---|
| Measured silence | Find cuts in the sound, not in transcript times, which ran about 0.1 s late. Use the quietest 20 ms, 40 dB or more below speech. [the-poster-reel-made-with-claude] | Every speech cut |
| Search from zero | Look for the first word from 0.00 s. One clip spoke within 0.03 s. [crawl-walk-run-the-coast-cut] | Start of each take |
| Save soft sounds | Keep 0.12 s before the first word with a 20 ms fade. Otherwise an opening S can vanish. [your-face-beats-your-logo] | S, F and H |
| Move edges outward | If a word is clipped, widen the piece, then shorten the gap. Transcribe the cut again to prove nothing is lost. [graphics-that-explain-every-line] | After the first cut |
| Two pause tests | Combine sound level with word gaps of 0.20 to 0.24 s and more. Quick breaths fool a level test. [a-podcast-trailer-from-eight-ai-clips] | Breathy speakers |
| Pause length | Tight reel 0.09 to 0.16 s. Calm story 0.3 to 0.5 s between sentences. [turn-a-short-story-into-a-moving-magazine-page-with-claude] | Choose one per film |
| Squeeze a pause | Keep the first 0.10 to 0.16 s, run the rest at 2.6 to 6 times speed, mostly 3.4. The body keeps moving without a jump. [crawl-walk-run-the-old-town-cut] | Host stays on screen |
| One time map | Use the same list of source time, film time and speed for picture and voice. [a-podcast-take-in-flash-cards] | Any speed change |
| Face at true speed | Keep 1.0x on words. Ease between 0.4x and 1.7x only in pauses. 0.8x to 1.2x is safer. [the-before-after-reel-made-with-claude] | New voice timing |
| Longer pause, no freeze | Insert quiet frames from the same take with four-frame flow blends. Stay under 0.3x for three frames at most. [the-neon-stage-podcast-reel-made-with-claude] | A pause must grow |
| Take times again | Transcribe the finished cut before placing graphics. [a-podcast-clip-in-lime-and-purple] | After every recut |

## Pictures around speech

| Technique | How | When |
|---|---|---|
| Picture leads | Cut 0.04 to 0.12 s before the word in quick reels, 0.15 to 0.26 s in calm ones. [eight-scenes-on-cream-paper] | Scene changes |
| Three cameras from one | Make three crops: 1.05x for wide, 1.4x for medium and 1.6x for close. Switch at sentences, push 3.5% inside each and settle for 0.22 s. Needs a large source. [a-talking-reel-edited-on-the-monitor] | One fixed camera |
| New size on return | Use another framing each time the face comes back, such as 1.0x, 1.22x, 1.1x and 1.28x. [talking-head-to-a-reel-that-shows-it] | Many cutaways |
| Equal faces | Track face height and scale all takes to one value. Change zoom only under a join. [a-talking-head-list-that-flies-in] | Several takes |
| Cover the fault | Lay a full graphic over exactly the bad sentence. Return on the next one. [original-edited-and-the-timeline] | Stumbles, bad lips |
| Shortest shot | At least 0.7 s and longer than its own join. Give the words of shorter shots to neighbours. [a-video-essay-in-28-scenes] | Dense essays |
| Join by relation | Face to face: whip. Face to page: push. Page to page: cover. About 0.40 s, blurred only while moving. [a-rooftop-podcast-in-four-clips] | A steady system |
| Five-frame soft cut | Blend for five frames from a bright card to a dark shot. It reads as a cut without the flash. [delegate-the-rest-the-teal-room] | Strong light change |
| Colour match cut | End and start on almost the same flat colour, within 2 steps of 255. Stop the move 3 frames early. [a-3d-ad-built-by-claude] | Dive into an object |
| Shared blur | Blur out, cut at the strongest point, start the next shot equally blurred. [open-a-photo-and-show-the-idea-inside-with-claude] | Hidden scene change |
| Soft ending | Stop on the last strong word, hold 0.45 to 0.6 s, fade music over 1.1 s. [the-focus-routine-reel-made-with-claude] | Talking reels |

## Learn the structure of an edit you may rework

| Technique | How | When |
|---|---|---|
| Scene table | Look at every third or fourth frame with its time. List start, end, content, camera, each word's size, place and landing frame, then the join. [rebuild-an-edit-voice-and-all] | First step |
| Measure ink | Log when a word reaches 8, 50 and 90% of its final ink. Fit one curve per kind of word. [the-deep-focus-reel-made-with-claude] | Matching text motion |
| Lines that fit slots | Write 10 to 15% shorter than the slot, speak it and compare seconds. Aim for 0.1 s average difference. [the-before-after-reel-made-with-claude] | New topic, old timing |
| Equal word count | Keep the number of words in each line, so word seven still meets scene seven. Then check real times. [crawl-walk-run-the-desert-cut] | Quick versions |
| Match by job | Map name, promise, list and punchline to lines with the same job, in order. [copy-an-edit-onto-a-new-speaker] | Real interviews |
| One change per version | Keep words, timing and voice. Change the look only, so a difference in views has fewer possible causes. [one-mascot-five-worlds-with-claude] | Tests |
| Sameness check | Play old and new side by side. List what still looks alike and change it. [turn-your-voiceover-into-posters-with-claude] | Series |

## Start pictures and prompts

| Technique | How | When |
|---|---|---|
| Frame for the edit | Head in the upper third, empty wall above and beside, mouth closed, hands placed. For full body name closed shoes. [crawl-walk-run-the-forest-cut] | Before any clip |
| Loose or close | Leave room for crops up to 1.9x. If the result plays on a small screen, choose the larger face. [seven-ai-clips-one-talking-head] | Pick by final size |
| Marked reference | Put a thick red border round the approved invented person. Call it the bordered photo and say not to draw the border. [a-silent-ad-on-a-laptop] | Several uploads |
| Two people, one room | Same room and light in both prompts. One sits left looking right, the other right looking left. [two-ai-people-one-big-idea] | Invented dialogue scenes |
| Fix the still | Change one item and list everything that stays. Correct pose and clothes here, before paying for video. [she-was-never-filmed] | Any fault in frame one |
| Backdrop by material | Green for people, blue if they wear green, magenta for metal and flowers, black for glass. Flat light, no shadow or floor. [six-scenes-from-one-voiceover] | Objects to cut out |
| Sets in one picture | Ask for all pieces in rows, not touching. Split them by connected areas. [swap-a-letter-for-a-person-with-claude] | Matching objects |
| Blank signs | Ask for a plain mic cube, plate or watch face. Add the real logo, text or hands later. [one-sentence-a-scene-for-every-phrase] | Any lettering |
| Calm clip | Hands rest, no gestures or counting, small head movement, camera completely still. The word tripod may draw one. [a-mascot-that-walks-out-of-the-post] | Host shots |
| Silent output | Use the tool's silent setting. Asking for silence in words caused sound errors. Otherwise ask for soft room tone and discard it. [claude-edited-this-the-sage-room] | Clips under a separate voice |

## Match and repair AI clips

| Technique | How | When |
|---|---|---|
| Safe middle | Drop the first 0.6 s if it starts stiff. Drop the last 0.5 to 0.8 s. Use nothing after about frame 172 to 178 of an 8 s clip at 24 fps. [a-silent-ad-on-a-laptop] | Every clip, then look |
| Last clean frame | Plot frame change over the final 1.6 s and end before the jump. [a-restaurant-ad-from-four-ai-takes] | Replacing the fixed limit |
| Forward and back | Play 3.6 s of quiet movement forward, then back. Hide the turn under a blur or graphic. [a-raw-clip-that-blooms-into-a-lounge] | Tiny movement only |
| Held patch | Cover a changing background corner with a soft patch from a clean frame. Camera locked. [seven-reels-from-one-raw-take] | Objects that appear |
| Blended upscale | Upscale before cropping. Mix about 60% AI result with 40% Lanczos. On faces use Lanczos alone. [claude-edited-this-the-cobalt-room] | Small sources |
| Double the rate | Show 24 fps footage in a 48 fps film or 25 in 50. Graphics move smoothly and no frames are invented. [a-before-after-that-sells-the-edit] | If the platform accepts it |

## Cut a person out

| Technique | How | When |
|---|---|---|
| Order of work | Change the frame rate first, then matte at full size with one alpha per frame. Reset at each cut. [words-that-move-around-him] | Filmed people, for example with Robust Video Matting |
| Hair edge | Refine only the edge band with a guided filter led by the graded picture. No threshold, no shrinking. [words-that-move-around-him] | Hair and beard |
| Remove the old wall | Take edge colour from inside the person or subtract an estimate of the old wall. [a-reel-inside-a-reel] | Bright wall to dark room |
| Furniture mask | Person mattes lose chairs, desks and mics. Mask them on about five frames with SAM2 and join the masks. [raw-vs-edit-perfectionism-cut-live] | Locked camera |
| Median foreground | If the camera moves under 0.15 px, take the median of 120 frames. Moving hands vanish and one mask fits the shot. [the-luxury-look-words-behind-the-mic] | Mic in front of words |
| Text from the head | The matte's top row is the head. Smooth it over 9 to 15 frames. Put the baseline about 16% of letter height below it. [delegate-the-rest-the-terracotta-room] | Words behind a head |
| Magenta key | Use min(R, B) minus G. It also removes magenta shadows and keeps silver neutral. [six-scenes-from-one-voiceover] | Metal objects |
| Matte for a still | Feed the same photo six times so the video model settles. [the-cooking-poster-reel-made-with-claude] | One photo |
| Leak test | Lay the matte over the clip in cyan. Check at least 3 to 6 frames with different poses. [an-evening-promo-in-cocoa-and-sky-blue] | Before compositing |

## Restyle a finished edit

| Technique | How | When |
|---|---|---|
| Colour map | Sample every third frame. List where the accent appears and which lights or clothes must stay. [swap-the-colour-keep-her-red] | Before recolouring |
| Difference mask | Align the clean footage and change only pixels that differ, lie inside graphics and match the accent. [recolour-when-the-room-matches] | Room shares the colour |
| Free the edge | Protect the person inside and let the outer 4 px change. Otherwise old colour stays in the hair. [swap-the-colour-keep-her-red] | Coloured light |

## Check

| Technique | How | When |
|---|---|---|
| Local jumps | Compare frames in 64 px squares. Flag a square that changes far more than in nearby frames. [a-night-sky-one-card-at-a-time] | Small pops |
| Lip curve | Plot lip gap against voice level. Flat lips under a loud voice mean a frozen word. [original-edited-and-the-timeline] | Before editing |
| B, M and P | Compare lip opening with the sound, take the median per take, shift the voice and check by eye. Results were within 25 ms. [the-swiss-minimal-edit-made-with-claude] | Small offsets |
| True frame rate | If every fifth frame repeats in a 30 fps file, the footage is 24. Remove copies and build at 24. [rebuild-an-edit-with-your-own-mark] | Received files |
| Round means round | Measure a circle in the picture. 59 by 54 px shows a 9% stretch. [she-was-never-filmed] | Odd proportions |
| Fix note | Give the time, what you see and what you want. Change only that and save a new version. [edit-videos-like-mine-with-claude] | Review rounds |
