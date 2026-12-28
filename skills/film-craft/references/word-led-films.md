# Films led by a voice: word hits, drawn stories and a hand-over to After Effects

Ideas from the free guides of [Visionary Clown](https://instagram.com/visionaryclown.tv), in our own words. Numbers come from single films of the maker. Only what names a script here was tested by us.

## A film where every key word does something

1. **Listen.** Word times from the recording, corrected to the real start of the sound. Captions follow what was said, not the script.
2. **Cue table before any design.** One row per moment: second, word, what appears, what is heard. One idea is one scene. One key word is one visible event with one sound. One line in the whole film gets the big moment, with a short silence before it.
3. **Storyboard from real frames.** One rendered still per scene with its time, line, picture and sound. The user agrees before the full render.
4. **One frame around all scenes.** A title, a chapter name and a thin time line that stay in place hold very different scenes together. See the style [signal-hud](../../video-studio/styles/signal-hud).
5. **Read the result.** A sheet with every third frame and its number. Look for words that leave the picture, touch a hand or face or are too small.

The maker's film had 49 key words in 47 seconds. That is a lot: with [pace.md](pace.md) most films need fewer.

**Recording tips for the user:** one idea per sentence, clear key words, a breath before the big line and one action word at the end.

## Words around a filmed person

`scripts/behind.py` puts a word behind a person without a green wall. We tested it on two public domain interviews with long loose hair and a busy room.

    python scripts/behind.py talk.mp4 out.mp4 --word "Quiet" --font Archivo.ttf --at 0.8 --until 3.5

| Question | Answer |
|---|---|
| What footage works | Camera on a tripod, even light, clothes unlike the wall, room above the head and at the sides. 4K if you want close crops |
| Which word | Short words above the head. At face height a long word whose middle letters are easy to guess. The tool lists how much of each letter is hidden |
| What to check | The cyan proof picture. A chair, a microphone or a fast hand can be missing from the mask |
| How long it takes | About 1.3 s for each picture on a processor, so 3 seconds of film need about two minutes |
| Focus change | Blur the words from 0 to 9 px over 10 frames when the face matters again |
| Ring of words round the head | Draw the ring twice: letters at the back under the person, letters at the front over them. Tilt about 24 degrees. Not built here |

## A paper explainer from the user's own pictures

After Michael Ly's guides on [this look](https://milleemd.com/guides/vox-style-edits/) and on [editing by voice](https://milleemd.com/guides/claude-x-remotion/). Not built here as a style of its own. Start from [halftone-collage](../../video-studio/styles/halftone-collage).

- **Ground:** off-white paper, a faint old print and fine line art above it, each drifting slowly at its own speed. Take old newspapers and patent drawings whose rights have ended and note the source.
- **Each full screen has depth:** one picture that almost fills the frame, one very large word behind it and one or two small pictures in front.
- **Movement** in steps, 12 pictures a second. Each piece glides in, settles and gets one paper sound.
- **Order:** open on a full screen, then change between the speaker and new full screens when they describe something.
- **Idea as a working object:** show a thought as a thing with moving parts, such as a lock whose pins must fit. One object per idea and easy to recognise beats clever. The open skill [anatomy](https://github.com/wheresryan22/anatomy) (MIT) is made for this, not tested here.
- **Corrections by word, not by clock:** "when I say growth, show the chart" is exact. Tell the user so.

## A drawn story of 60 to 100 seconds

For true events, legends and "what if" stories. The maker's own open skill (MIT) is [ink-cel-shorts](https://github.com/visionaryclown/ink-cel-shorts). We did not install or run it.

1. Offer five ideas, each with a title, a first line and a turn at the end. The user picks.
2. Check the facts and give the user two lists: what is confirmed and what is disputed.
3. Script: strange first line, characters who speak for themselves, a quick row of events, a jump in time and an ending that changes the meaning. About 2.7 words a second.
4. Voice: ElevenLabs or the user's own recording, one file per line. Say when a line is missing. Never pay twice for a line that exists.
5. One sheet with all characters, their faces and a fixed set of colours. Agree on it first.
6. About one new framing every two seconds, checked on one contact sheet.
7. A 10 second scene first, then the whole film. Render in parts, so one failed scene is made again alone.

Changes cost little in the script and a lot after the render. No living people as cartoon figures.

## When the user wants an After Effects project

**Not tested here:** After Effects is not on our computer. So we say that we can prepare it, not that it works. The format is closed, so a script (ExtendScript, `.jsx`) must build the project inside the program.

1. Ask for the version and whether scripts may run. Try a one-line script first.
2. Build film and project from the same data, never by hand. Then a change reaches both.
3. Test small things first: one turned word, one blurred word, one word on a curve. Compare them with the browser picture.
4. Words stay real text layers. Screens and logos may be clips with alpha. Say that their inside cannot be edited.
5. Render from After Effects and compare it frame by frame with the film.

| In the browser | In After Effects, as measured by the maker |
|---|---|
| `rotateZ(a)` | Orientation Z = a, not Z Rotation |
| `rotateY(a)`, `rotateX(a)` | Y Rotation = -a, X Rotation = -a |
| Closer to the camera, +z | Position Z = -z |
| `blur(9px)` | Gaussian Blur about 3.3 times the number |
| Font from a folder | It must be installed on that computer |

Without the program: hand over the film, cut-outs with alpha (`behind.py --alpha`), the sound as separate files and the cue table.
