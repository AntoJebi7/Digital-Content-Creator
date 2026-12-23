# Music that does not sound like stock

Checked on December 23, 2026. Nothing here needs an account or a key. An agent can measure a song but not hear it. So take three candidates, measure them, put each under the film and let the user choose.

## Where the songs come from

`find_music.py` searches 1,700 finished songs by real composers without internet and downloads only the one you pick. Of these, 88 are picks: chosen by category from what the artist says about them, not by listening. They come first.

| Source | Credit | Strong in | Watch out |
|---|---|---|---|
| [Scott Buckley](https://www.scottbuckley.com.au/library/using-this-music/) | Yes, in the description | Film scores, epic, piano, ambient | Claims the video when the credit is missing. An advert that cannot show a credit needs a paid licence |
| [Silverman Sound](https://www.silvermansound.com/licenses) | Yes, in the description | Jazz, funk, Latin, horror, Christmas | The same. Download single songs, not the catalogue |
| [Incompetech](https://incompetech.com/music/royalty-free/faq.html) | Yes | Comedy, world, film, silent film | Heard in very many videos. The most worn songs are left out of the results |
| [Mixkit](https://mixkit.co/license/modal/musicFree/) | No | House, hip hop, lo-fi, lounge | Not for television, radio or games. No remixing. Often too loud, so lower it first |
| [Loyalty Freak Music and Komiku](https://loyaltyfreakmusic.com/faq/), Kimiko Ishizaka | No, CC0 | Disco, robot house, game music, Bach on piano | |
| Broke For Free, Tours, Lee Rosevere, Josh Woodward, Jason Shaw, Chris Zabriskie | Yes | Chill, electronic, folk, ambient | Only the listed albums. Others forbid paid use |

**A paid advert with no room for a credit:** use `--no-credit`.

**Weak or missing without an account:** amapiano, afrobeats, phonk, modern Tamil and modern Arabic. Say so instead of offering a neighbour under the wrong name. For these, use the user's own licensed song or make one, see below.

**Never pick from an open search of the Internet Archive.** Well-known records are up there with a false free licence. Use only artists who confirm the licence on their own page.

**Left out:** Free Music Archive, Jamendo, YouTube Audio Library and StreamBeats need an account, a key or an email. NCS and Free To Use do not allow client work. FreePD has closed. Openverse allows ten searches a day.

## Choose by measuring

| Film | Look for |
|---|---|
| Story, trailer | Loudness range of 8 or more, loudest part after 70% of the song |
| Under a voice | Range of 2 to 6, no singing, little between 1 and 4 kHz |
| Product, app | A steady beat on whole frames, see `--fps`, with a clear break or drop |
| Any | Three levels of energy, a dip before the peak and a real ending |

These limits are our own, from a small sample. Always run `check_voices.py` too.

**Signs of a dull song:** a title made of search words, ukulele with claps and whistling, a delayed guitar over four piano chords, a riser every eight bars.

## Make a free song sound made for this film

1. Skip the intro. Start where the song has character.
2. Cut on the first beat of a bar, at 4 or 8 bars. Join drums over 10 to 30 ms and pads over 100 to 400 ms.
3. Move the best eight bars onto the peak of the film.
4. Take away one beat of sound just before it.
5. Keep the real ending and let it ring.
6. Do not stretch it more than 6%.
7. Put real sounds from the film's world on the hits, in the same key.

With Mixkit only cut and change the level.

## Make a song on this computer

Good when nothing fits, when an exact length is needed or when no credit is possible.

| Way | Licence | Know first |
|---|---|---|
| `make_beat.py` | Yours | Fast and exact, but synthetic. Has been called generic |
| Code that plays recorded instruments: [VSCO 2](https://github.com/sgossner/VSCO-2-CE), [VCSL](https://github.com/sgossner/VCSL) and the CC0 sets of [sfzinstruments](https://github.com/sfzinstruments), played by [sfizz](https://github.com/sfztools/sfizz) or [FluidSynth](https://github.com/FluidSynth/fluidsynth) | CC0 sounds, the song is yours | No AI. Large downloads. Read the licence of each set, some ask for credit |
| [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5), an AI model | MIT, paid use allowed | Its makers list a mode for 4 GB of graphics memory. Not tested here. Make four to eight versions. YouTube asks to disclose AI music |

**Not for paid work:** MusicGen, YuE2, AudioLDM2, TangoFlux, MMAudio and the free plan of Suno. Stable Audio 3 asks paid users to register, so it is left out. Never ask a model for a living artist or a known song.

What makes programmed music sound played: velocity 100 to 115 on accents, 75 to 95 normally and 25 to 45 on ghost notes. Swing of 54% loosens straight sixteenths. Add or remove one part every four or eight bars. Everything under 120 Hz in mono. Music dips 3 to 6 dB under each kick. Reverb only between 600 Hz and 10 kHz.

## Copyright claims

A claim is not a strike, but a Short of one to three minutes with an active claim is blocked. Put the credit in the description before the first upload, upload as unlisted and wait for the check. Keep the page, the licence, the date and the file. Even CC0 songs get wrong claims: `licences.csv` is the proof. Give the client the credit line in writing, because it binds them too.
