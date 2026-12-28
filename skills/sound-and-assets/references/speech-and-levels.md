# Speech, effects, levels and captions: recipes with numbers

Four of these are ready as a tested tool, `scripts/speech.py`:

    python scripts/speech.py tighten talk.mp4 out.mp4 --pause 0.32    # long pauses shorter, picture and voice together
    python scripts/speech.py margin voice.wav rest.wav words.json     # is every word louder than the rest?
    python scripts/speech.py peak mix.wav out.m4a                     # safe peak in the encoded file
    python scripts/speech.py rate clip.mp4                            # true frame rate of received footage

Measured on clips we made: picture and voice at most 3 ms apart, soft first sounds kept and the margin right within 0.2 dB. Where a level here differs from [review-lessons.md](../../../docs/review-lessons.md), ours wins: voice 12 to 14 dB above the music.

Ideas and numbers come from the [free guides of Etheron Club](https://etheronclub.com/g/), in our own words. The name in brackets is the guide, all of them are listed in [etheron-guides.md](../../film-craft/references/etheron-guides.md). The values worked in single films there. We have not tested them unless a script is named, so treat them as starting points.

"Under" means dB below the voice. Pixels are for 1080x1920: * means converted from 720x1280, ? means the guide gave no frame size.

## Cutting speech

| Job | How | Use when | Source |
|---|---|---|---|
| Find real pauses | Call sound 24 dB below the loud speech a pause. Do not trust transcript gaps | Before any cut | [seven-ai-clips-one-talking-head] |
| Safe join | Cut at the quietest 10 to 20 ms. It must lie 27 dB or more under speech, better 35. One join at 19 dB was heard | Every join | [the-focus-routine-reel-made-with-claude] |
| Linked words | Never cut between words said as one, such as "so I" | The gap shows only in the transcript | [the-before-after-reel-made-with-claude] |
| Pause caps | Full stop 0.30 to 0.34 s, comma 0.24 to 0.26 s. Never lengthen. Leave more after a heavy line | Short social films | [a-night-sky-one-card-at-a-time] |
| Keep soft consonants | Start 0.12 s before the detected speech with a 20 ms fade | Lines that open on s, f or h | [learn-editing-in-order] |
| Squeeze a pause | Over 0.26 s: keep 0.13 s, play the rest 5 times faster, picture too | A face on camera, no jump cut wanted | [a-restaurant-ad-from-four-ai-takes] |
| One time map | Source time = piece start + (film time - film start) x speed. Use it for sound and picture | Any speed change | [one-take-stamped-and-posted] |
| Speed limit | Stay at 1.0x. If the user wants it faster, use one speed per sentence, 1.03 to 1.15x, then transcribe again. About 12 guides never change speed and about 26 do. One line changed meaning at 1.15x | The user's own slow recording | [a-podcast-edit-from-sketch-to-timeline] |
| Lip limit | Sound may be off by 0.05 s on a close face, 0.08 s on a small one | Moving words under a face | [the-three-panel-edit-made-with-claude] |
| Close a stammer | Shorten a 0.22 s hole inside a number to 0.03 s | Holes too short for the pause rule | [a-raw-vsl-edited-by-claude] |
| Fill a pause | Use the take's own quietest frames, at least 25 dB under. A short loop buzzes, so one guide leaves pauses empty | Room sound drops out at joins | [the-neon-stage-podcast-reel-made-with-claude] |
| Mouth click | Measure how far it stands above the gap and lower only that spot by the same amount | One click in a good take | [the-language-lesson-reel-made-with-claude] |
| Clean a split voice | Look at 1 s spectrograms above 1 kHz. Remove ticks and tones. Check that speech below 1.5 kHz did not change | The user's own clip has music baked in | [rebuild-an-edit-voice-and-all] |

## Making takes match

ElevenLabs or the user's own recording only.

| Job | How | Use when | Source |
|---|---|---|---|
| Score takes | Make 2 or 3 per line and transcribe them. Closest text wins. Take off 0.2 points for a silence over 0.6 s. The shorter take wins a tie | Credits allow several takes | [a-voice-over-turned-into-a-story] |
| Blind name test | Transcribe without telling the model the brand name. If it is misheard, record again | Any name or invented word | [an-app-ad-on-two-screens] |
| Repair by line | Redo only failed lines, before any animation is timed | One bad line | [a-fitness-app-ad-in-electric-blue] |
| Line gaps | 0.32 to 0.36 s between lines, plus 0.5 s where a click is shown | Separate line files | [a-home-search-app-ad-teal-and-gold] |
| Whole sentences | One take per sentence. Joined phrases sound chopped | Writing the voice job | [a-reel-with-a-3d-mascot] |
| One gain per person | Match speakers by speech loudness, then keep one gain for each across all clips | Two or more speakers | [two-ai-people-one-big-idea] |

## Placing effects

| Job | How | Use when | Source |
|---|---|---|---|
| Hits in breaths | List pauses over 80 ms (two guides use 50). Put big hits there. Start the whoosh 0.22 s before the cut, never over a word's end | A voice runs throughout | [every-graphic-redrawn-in-your-look] |
| Hit after the word | Play only the sub on a heavy word. Bring the bright part when it ends | No breath is free | [a-true-invention-story-in-14-stills] |
| Soft landings | Put the hit a third into a slow entrance, where it looks arrived. Lower it 1 dB | Long ease out | [a-founder-intro-from-one-ai-clip] |
| Limit repeats | Use each file 2 or 3 times at most. One edit used 32 sounds for 53 moments | Many small events | [the-three-panel-edit-made-with-claude] |
| Merge neighbours | Whooshes within 60 ms become one | Several things move together | [four-stories-one-drop] |
| Event log | The animation saves a list of its moves and their seconds. Build the cues from that list | Films made in code | [a-luxury-watch-made-only-of-code] |
| Time from pixels | Trigger on the frame where new graphic pixels appear, not on the transcript | Finished footage without a cue list | [recolour-the-graphics-keep-the-room] |
| Follow direction | Pan the sound the way the object moves | Side pushes and wipes | [restyle-an-edit-in-your-brand-colour] |
| Rising count | One pop every 0.2 s, each a step higher | Months, dots or tiles fill up | [redraw-a-graphics-heavy-edit] |
| Layered glitch | Digital crack first, hit on the cut, short sub after | One hard change | [raw-talking-head-to-a-scroll-stopping-reel] |
| Soften harshness | Low-pass crackle at 5.5 kHz | A glitch hurts on headphones | [a-reel-inside-a-reel] |
| Sweep into hit | The sweep's tail ends on the cut frame, where the impact starts | Big scene change | [put-your-reel-on-a-monitor-with-claude] |
| Short tails | Trim to under 0.3 s | Fast talking edits | [re-edit-a-talking-head-from-the-reel-itself] |
| Sound from physics | Loudness follows turning speed, with a flap each time the sheet faces the camera | Falling paper or cards | [a-brand-story-with-real-paper-physics] |

## Levels

| Job | How | Use when | Source |
|---|---|---|---|
| Margin per word | Compare voice with music plus effects from 300 Hz to 4 kHz for every word. Ten guides report 7 to 12 dB: four under 8, three between 8 and 10, three near 12 | Before every export | [six-scenes-from-one-voiceover] |
| Duck the speech band | Lower only that band under words and keep lows and highs. Eleven guides use 9 to 10 dB, two use 12 | Effects or music mask words | [the-cleanest-captions-made-in-code] |
| Peak on a word | Seven guides cut 3 dB and remove the lows. About as many keep only the lows. Test both | A hit cannot move | [crawl-walk-run-the-old-town-cut] |
| Ladder by role | Impact 11 under, whoosh 13, swish 16, pop 19, interface 20, tick 23. For main hits seven guides use 3 to 5, four use 10, six use 12 to 15 | First mix with a voice | [the-editor-screen-reel-made-with-claude] |
| Phone floor | Effects 23 to 39 under were not heard on phones. Main sounds went to 8 and details to 15 | Someone says it has no effects | [raw-vs-edit-perfectionism-cut-live] |
| Measure short sounds | Use the loudest 50 ms, not the file average | Clicks, keys and taps | [seven-reels-from-one-raw-take] |
| Rescue one word | Lower the music's middle band by up to 8 dB under that word. Leave the voice alone | One soft word drowns | [turn-a-short-story-into-a-moving-magazine-page-with-claude] |
| Bed floor | 29 under vanished on a phone, 22 worked | A bed meant to be barely there | [a-raw-vsl-edited-by-claude] |
| Music dip | Seven guides dip 7 to 11 dB under words, two dip 4 to 6. A fast setting is 15 ms down, 180 ms back | Music is loud in the pauses | [a-company-history-cut-on-every-hit] |
| Room for a hit | Dip the bed 4 dB under big moves | The hit feels weak | [delegate-the-rest-the-slate-room] |
| AAC overshoot | Measure the encoded file. A hit on frame one went from -2 dB to +3 dBTP. Fade in over 6 ms and lower that hit. If the peak comes after 150 ms, lower the limiter | Every MP4 with a loud start | [one-template-twenty-stories] |
| Null test | Subtract the old mix from the new one. Only the added layer may remain | Adding to an approved mix | [a-motion-film-without-after-effects] |

## Music made in code

| Job | How | Use when | Source |
|---|---|---|---|
| Never restart | Half a second before a big card, drop only drums and sub. Chords go on through a filter | Scene changes inside one song | [a-talking-head-on-a-portrait-monitor] |
| Opening filter | No sub in the intro. Open a low-pass from 500 to 2200 Hz, then full sound on the drop | A hook before the first reveal | [a-coffee-shop-ad-in-six-looks] |
| Hold before a number | Mute drums and low-pass the music for 0.8 s. One hit per digit | A key figure | [a-silent-ad-on-a-laptop] |
| Tempo from picture | BPM = 240 x bars / seconds between two events | Events are fixed | [a-collage-explainer-in-black-and-white] |
| Lo-fi bed | 90 BPM, Fmaj7 Em7 Dm7 Cmaj7, soft kick and snap, swung hats, electric piano, light crackle | Calm teaching | [crawl-walk-run-the-snow-cut] |
| Half-time trap | 136 BPM, Cm Cm Ab Bb, clap on 3, dark bell, 808 on the drop | Fast edits | [a-restaurant-ad-from-four-ai-takes] |
| Gentle house | 112 BPM, Dmaj7 Bm7 Gmaj7 A, claps on 2 and 4, off-beat bass | Friendly product film | [your-face-beats-your-logo] |
| Chords only | Held major chords near -17 dB, louder in pauses | A beat would fight the story | [one-sentence-a-scene-for-every-phrase] |

## Cutting to a song

| Job | How | Use when | Source |
|---|---|---|---|
| Place it backwards | Put the opening-up moment on the best cut and the last chord on the last word. Join in quiet places | Picture is locked | [a-photo-story-where-every-cut-has-a-reason-with-claude] |
| Clean loop | Seconds x BPM / 60 must be a whole number, best 20 or 24. Change speed by 5% at most | Looping posts | [one-mascot-five-worlds-with-claude] |
| Find hits | Measure spectral flux. A hit is a peak more than two standard deviations high. Ignore any that follows within 70 ms. Strong hits get big moves | Songs without a steady beat | [every-sound-gets-a-picture] |
| Lyric check | Transcribe the part you use and stop before unsuitable words | Songs with singing | [six-skills-cut-to-a-real-song] |
| Old music | The recording must be free too, not only the composition | Classical pieces | [a-photo-story-where-every-cut-has-a-reason-with-claude] |

## Captions

| Job | How | Use when | Source |
|---|---|---|---|
| Lead time | Start 0.04 to 0.06 s early. Of 15 guides that lead, nine do this, four use one or two frames, two use 0.07 to 0.1 s. Some never lead | Words that fade in | [cook-up-a-poster-for-every-line-with-claude] |
| Correct onsets | Move each start to the real rise in loudness, above all after a pause | Any speech model | [b-roll-on-every-word] |
| Align per line | Get word times line by line. One pass over the whole file lost words | Long narration | [a-runway-story-told-in-photos] |
| Calm entrance | Normal word: small rise, 7 px? blur to 0 in 0.26 s. Key word: 80 to 100% in 0.42 s | Editorial captions | [crawl-walk-run-the-coast-cut] |
| Clear first | The old word leaves in 0.10 s before the new one enters in 0.16 s | One word at a time | [delegate-the-rest-the-teal-room] |
| End with the shot | The word leaves on the cut. Start it earlier if its entrance will not finish | Words tied to a scene | [seven-ai-clips-one-talking-head] |
| Two sizes | Small line about 70 px?, key word about 180 px? below | Few words, not full subtitles | [open-a-photo-and-show-the-idea-inside-with-claude] |
| Behind the head | Baseline 28 px* below the head top, about 16% of letter height. Raise short words so the head does not hide a middle letter | One hero word | [delegate-the-rest-the-slate-room] |
| Type outside the zoom | Move the person with the camera and draw the word afterwards, pinned to the head | Push-ins that cut words off | [a-coffee-shop-ad-in-six-looks] |
| Growing box | Widen the box word by word. Otherwise it looks like a loading bar | Boxed captions | [a-raw-vsl-edited-by-claude] |
| Typed with the voice | Spread a word's letters over its spoken time | Notes or a prompt on screen | [crawl-walk-run-the-forest-cut] |
| Silent timing | Bring key words at 0.7, 2.1 and 2.9 s, small words first | No voice | [claude-edited-this-the-mustard-room] |
