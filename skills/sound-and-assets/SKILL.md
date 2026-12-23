---
name: sound-and-assets
description: Finds and adds sound effects, music, stock video, photos, icons and fonts that are free to use in paid work, with a licence record for each file. Includes 36 built-in sounds, a search that only returns sounds needing no credit, a guide for which sound fits which motion and a mixer that places effects, lowers music under a voice and sets the loudness. Use when a video needs sound, music, a whoosh, a click or background footage, when paid voice or sound credits run out, or when the user asks where to get free assets.
---

# Sound and assets

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

Sound is half of how finished a video feels. A wrong licence can get the video blocked. This skill handles both.

## Ask once

If the user has not said it, ask with the other questions: music or no music, a voice or no voice, captions or no captions.

## Steps

1. **Plan on the timeline.** List each motion that deserves a sound, with its second. Use [sound-map.md](references/sound-map.md). Fewer is better: one sound for the main motion of a scene, silence for small ones.
2. **Find.** The built-in library first, then online.

   ```bash
   python scripts/find_sound.py --list
   python scripts/find_sound.py whoosh
   python scripts/find_sound.py whoosh --get 2 --out audio/
   ```

   Results are CC0 only. Each download is written to `audio/licences.csv`. Listen before using it: the title is written by a stranger and may be wrong.
3. **Mix.**

   ```bash
   python scripts/add_sound.py video.mp4 cues.json with-sound.mp4
   ```

   [cues.json](examples/cues.json) lists the effects, the music and the voice. The picture is copied untouched. Music drops while someone speaks. The result sits near -14 LUFS, which suits YouTube and social media.
4. **Listen twice.** Once with headphones and once on a phone speaker. A sound that you notice as a sound is too loud.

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

## Check a song for voices

Singing or a spoken word fights with a voice-over and often hides at the start or the end of a track. Check the whole file, not one minute of it:

```bash
python scripts/check_voices.py MODEL_FOLDER song1.mp3 song2.mp3
```

It prints `clean` or the seconds where it hears a voice. The first lines of the script say where the free model comes from.

If the user finds the made-up music plain, move to a produced track from [sources.md](references/sources.md). Measure tempo, brightness and hits per second for about 20 tracks, drop the ones with voices, then join two tracks of the same tempo and notes on the beat when one is too short. Hand over one or two other options as well, because Claude cannot hear them.

## Cut a film on a real song

`find_beats.py` reads any song and writes its tempo, every beat, the bars, the drums and the drops. It uses [librosa](https://github.com/librosa/librosa).

```bash
pip install librosa
python scripts/find_beats.py song.mp3 beats.json --snap 2.1,4.8,7.6
```

`--snap` moves your planned scene times onto the nearest beat and bar. Choose the song first, then write the shot list in beats: scene changes on bars, small movements on beats, the reveal on a drop. Three hits that shake the whole screen are enough for one film. A cut may miss its beat by three frames at most. If it warns that the tempo is not steady, cut by ear.

## Which sound source

| Need | First | Then |
|---|---|---|
| Effects and simple music for a drawn film | The film's own sound kit in [sound.js](../video-studio/kit/sound.js) | The library here |
| Effects for real footage | The library here | `find_sound.py` online, then the sites in [sources.md](references/sources.md) |
| Music with real instruments | [sources.md](references/sources.md) | The four music beds here |
| Voice | ElevenLabs, see [sources.md](references/sources.md#voice) | The user's own recording, or captions with music. Never a computer voice |
| Footage, photos, icons, fonts | [sources.md](references/sources.md#pictures-and-footage) | Draw it in code |

Before a paid voice or sound tool starts, compare its remaining credits with what the whole script needs. If it is not enough, switch before starting, so the voice never changes halfway. For a voice that means the user's own recording or no voice at all. Tell the user which source was used.

## Never

- Songs from the charts, film clips or sounds taken from another creator's video.
- "Free" without a licence page. No licence means all rights reserved.
- Non-commercial licences (NC) in work for a client.
- A file that needs credit, unless the credit is really shown where the licence asks for it.
- Sounds in a tool's own library used outside that tool. TikTok and Instagram music is for posts made there, and business accounts get a smaller choice.
