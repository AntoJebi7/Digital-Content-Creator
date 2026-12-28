---
name: sound-and-assets
description: Finds and adds sound effects, music, stock video, photos, icons and fonts that are free to use in paid work, with a licence record for each file. Includes 36 built-in sounds, an offline search over more than 8,000 real effects and 1,700 finished songs without any account, a guide for which sound fits which motion and a mixer that places effects, lowers music under a voice and sets the loudness. Use when a video needs sound, music, a whoosh, a click or background footage, when paid voice or sound credits run out, or when the user asks where to get free assets.
---

# Sound and assets

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

**Not sure what the user means, or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

Sound is half of how finished a video feels. A wrong licence can get the video blocked. This skill handles both.

## Ask once

If the user has not said it, ask with the other questions: music or no music, a voice or no voice, captions or no captions.

## Steps

1. **Plan on the timeline.** List each motion that deserves a sound, with its second. Use [sound-map.md](references/sound-map.md). Fewer is better: one sound for the main motion of a scene, silence for small ones.
2. **Find.** One search covers the built-in sounds and more than 8,000 recorded ones: film sound libraries, a Hollywood archive and open packs. It works offline and downloads only what you pick.

   ```bash
   python scripts/find_sound.py --list
   python scripts/find_sound.py "deep whoosh" --max-seconds 6
   python scripts/find_sound.py "deep whoosh" --max-seconds 6 --get 2 --out audio/
   python scripts/find_music.py "dark driving" --bpm 100-130
   ```

   No effect needs a credit. Sonniss sounds may be used in any film but never handed on as files, so add `--share` when the user wants the sound files too. Some songs need a credit: the script writes the exact line to `audio/credits.txt`. Each download is checked for faults and written to `audio/licences.csv`. Ask the user to listen: a title may be wrong.

   Take effects from the real world of the film before a synthetic one. Never use the same whoosh twice in a row.
3. **Mix.**

   ```bash
   python scripts/add_sound.py video.mp4 cues.json with-sound.mp4
   ```

   [cues.json](examples/cues.json) lists the effects, the music and the voice. Give each effect a `hit`: the second when its loudest part must be heard. The mixer finds that point in the file and starts it earlier, because a whoosh peaks about half a second in and a riser peaks at its end. Use `at` only for long sounds such as typing or rain. The picture is copied untouched. Music drops while someone speaks. The result sits near -14 LUFS, which suits YouTube and social media.
4. **Listen twice.** Once with headphones and once on a phone speaker. A sound that you notice as a sound is too loud.

## Music

Choose it before the pictures. [music.md](references/music.md) says where the songs come from, how to pick one that does not sound like stock, how to cut it to the film and how to avoid claims.

## Music made for one film

Stock tracks sound like stock. `make_beat.py` writes an original dance track that follows the film: where it is quiet, where it builds, where it drops and where it stops. Nothing is sampled, so there is nothing to license.

```bash
python scripts/make_beat.py examples/beat.json music.wav            # the plan sets tempo, key and sections
python scripts/make_beat.py examples/beat.json music.wav --seed 12  # same plan, another tune
```

[beat.json](examples/beat.json) counts in bars. Modes: `intro`, `tense`, `build`, `stop`, `groove`, `full`. One bar lasts 240 divided by the tempo, in seconds. Put scene changes on the same bars.

`voice_mix.py` places each voice phrase at its own second, lowers the music under it and checks that the sound is as long as the picture:

```bash
python scripts/voice_mix.py voice.mp3 phrases.json music.wav mix.wav --effects effects.wav
```

[phrases.json](examples/phrases.json) lists start and end in the recording and the second in the film. It prints the levels. The voice should sit 12 to 14 dB above the music while someone speaks. Claude can measure sound but not hear it, so ask the user to listen.

The average can hide a loud chorus under one line. The script names the weakest phrase. Add `--even` to lower the song further only where a phrase needs it.

### One long recording

The user reads or generates the whole script in one take, with a clear pause after every line. Give them the script as one block to copy. Then:

```bash
python scripts/split_voice.py voice.mp3 lines.json phrases.json     # finds each line and says when to look again
python scripts/voice_mix.py voice.mp3 phrases.json music.wav mix.wav --even
```

[lines.json](examples/lines.json) holds every line and its second in the film. The script stops when the number of parts differs from the number of lines, or when a part is too long or too short for its words. A missing line would otherwise move every line after it to the wrong scene. It compares lengths, not words, so the user still listens once.

## Make a song longer

When a scene is added, repeat whole bars and keep the real ending. Take tempo and first beat from `find_beats.py`:

```bash
python scripts/extend_song.py song.mp3 longer.wav --bpm 112 --first 0.32 --bars 8 --between 200,250
```

It compares the sound at every bar line and prints the five best joins. Choose one that falls under a spoken line. The repeated bars may repeat sung words, so ask the user to listen.

## Check a song for voices

Singing or a spoken word fights with a voice-over and often hides at the start or the end of a track. Check the whole file, not one minute of it:

```bash
python scripts/check_voices.py MODEL_FOLDER song1.mp3 song2.mp3
```

It prints `clean` or the seconds where it hears a voice. The first lines of the script say where the free model comes from.

If the user finds the made-up music plain, move to a produced track with `find_music.py`. Measure tempo, brightness and hits per second for about 20 tracks, drop the ones with voices, then join two tracks of the same tempo and notes on the beat when one is too short. Hand over one or two other options as well, because Claude cannot hear them.

## Cut a film on a real song

`find_beats.py` reads any song and writes its tempo, every beat, the bars, the drums and the drops. It uses [librosa](https://github.com/librosa/librosa).

```bash
pip install librosa
python scripts/find_beats.py song.mp3 beats.json --snap 2.1,4.8,7.6
```

`--snap` moves your planned scene times onto the nearest beat and bar. Choose the song first, then write the shot list in beats: scene changes on bars, small movements on beats, the reveal on a drop. Three hits that shake the whole screen are enough for one film. A cut may miss its beat by three frames at most. If it warns that the tempo is not steady, cut by ear.

## Sound made in code

Audio synthesis calculates a sound from tones and noise. No file, no licence and the length fits the movement exactly.

| Sound | Made from |
|---|---|
| Click, tick, pop | A tone or noise of 0.02 to 0.1 s. A falling tone sounds like a pop |
| Whoosh | Pink noise through a band filter that rises and falls with the movement |
| Riser | The same noise, only rising, with the hit on the cut |
| Thud, impact | A tone falling from about 130 to 42 Hz, with a short noise on top |
| Bell, success | Two or three tones that fade slowly |
| Room, drone | Quiet filtered noise or low tones a little apart |

- `k.play()`, `k.tone()` and `k.noise()` in [sound.js](../video-studio/kit/sound.js) make all of these. `make_beat.py` makes music the same way.
- Good for interfaces, type, charts and drawn films. For rain, steps, doors, cars and crowds take a recording. Never make a voice this way.
- Change pitch and loudness a little from one to the next and use a seed, so every render sounds the same.
- Start and end every sound with a short fade of about 5 ms. Without it you hear a click.

## Which sound source

| Need | First | Then |
|---|---|---|
| Effects and simple music for a drawn film | The film's own sound kit in [sound.js](../video-studio/kit/sound.js) | The library here |
| Effects for real footage | `find_sound.py`, recorded sounds first | The library here |
| Music with real instruments | `find_music.py` | [music.md](references/music.md) for making one |
| Voice | ElevenLabs, see [sources.md](references/sources.md#voice) | The user's own recording, or captions with music. Never a computer voice |
| Shorter pauses, a margin for every word, safe peaks | `speech.py` | [speech-and-levels.md](references/speech-and-levels.md) |
| Footage, photos, icons, fonts | [sources.md](references/sources.md#pictures-and-footage) | Draw it in code |

Before a paid voice or sound tool starts, compare its remaining credits with what the whole script needs. If it is not enough, switch before starting, so the voice never changes halfway. For a voice that means the user's own recording or no voice at all. Tell the user which source was used.

## Never

- Songs from the charts, film clips or sounds taken from another creator's video.
- "Free" without a licence page. No licence means all rights reserved.
- Non-commercial licences (NC) in work for a client.
- A file that needs credit, unless the credit is really shown where the licence asks for it.
- Sounds in a tool's own library used outside that tool. TikTok and Instagram music is for posts made there, and business accounts get a smaller choice.
