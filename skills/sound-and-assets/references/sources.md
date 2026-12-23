# Where to get free assets

Checked on December 23, 2026. Licences change, so open the licence page again before a paid job and save the link with the file.

**Finding beats:** [librosa](https://github.com/librosa/librosa) by Brian McFee and the librosa team, ISC licence. Used by [find_beats.py](../scripts/find_beats.py).

## Sound effects and music

| Source | Credit | Good for | Watch out |
|---|---|---|---|
| **`find_sound.py`**: [Sonniss](https://sonniss.com/gdc-bundle-license/) | No | 1,800 professional film and game sounds: braams, whooshes, magic, crowds, glitches | Only inside a finished film. Never as files, never in a repo, never to train AI |
| **`find_sound.py`**: [USC archive](https://archive.org/details/usc-sound-effect-archive) | No, CC0 | 3,800 recordings from old Hollywood films: places, doors, cars, crowds, weather | Old, some with noise. Good for warmth |
| **`find_sound.py`**: [Free SFX Library](https://github.com/Robj1925/free-sfx-library) | No, CC0 or public domain | 2,800 files: interface, motion, foley, paper, money | Some are made in code. May be passed on |
| **`find_music.py`** | Some songs, it says which | 1,700 finished songs | See [music.md](music.md) |
| [Built-in library](../library/README.md) | No | Interface sounds, whooshes, weather, short beds | Synthetic |
| [Freesound](https://freesound.org) | Only choose Creative Commons 0 | Real recordings | Other files ask for credit or forbid paid use. The full file needs an account, `find_sound.py` gets the preview quality |
| [Pixabay](https://pixabay.com/service/license-summary/) | No | Music and effects | Never pass the file on by itself. Some music is registered with Content ID, so keep the download page |
| [Mixkit music](https://mixkit.co/license/modal/musicFree/) | No | Web videos, adverts, podcasts | Not for CDs, video games, television or radio |
| [Kenney](https://kenney.nl/assets/category:Audio) | No, CC0 on each pack page | Clicks, game and interface sounds | We could not open the page automatically, so read it first |
| [Openverse](https://openverse.org) | Filter by CC0 | Searching many libraries at once | Ten searches a day without an account. Check the page of the file too |
| [Bombo Library](https://github.com/krechkry/bombo-library) | No, CC0 or public domain | Hand-picked music and effects with proof for each file | Built for one video editor. Its published list came back empty when we tested it |
| [huashu-motion music](https://github.com/alchaincyf/huashu-motion/blob/master/music/LICENSE.md) | No | Ready instrumental tracks | Made with AI by its author, who gives no promise about Content ID |

**Not used here,** because they need an account or a key: Free Music Archive, Jamendo, YouTube Audio Library, ZapSplat, Freesound's full files. **Not for paid work:** BBC Sound Effects, NCS. On ccMixter and Wikimedia Commons every file has its own licence, so read each one.

## Voice

| Source | Cost | Notes |
|---|---|---|
| ElevenLabs | Paid credits | The only made voice for a finished film. Check the credits against the whole script first |
| The user's phone | Free | Quiet room, 20 cm away, one clean take per paragraph |
| No voice | Free | Words on screen with music and effects. Use this when the credits are too low and there is no recording |
| [Kokoro](https://github.com/hexgrad/kokoro), [Chatterbox](https://github.com/resemble-ai/chatterbox), Windows or FFmpeg voice | Free, on this computer | **Only for timing a draft.** Not good enough for a finished film |

## Pictures and footage

| Source | Credit | Watch out |
|---|---|---|
| [Pexels](https://help.pexels.com/hc/en-us/articles/360042295174-What-is-the-license-of-the-photos-and-videos-on-Pexels) | No | Logos, brands and people in the picture may still need permission |
| [Pixabay](https://pixabay.com/service/license-summary/) | No | Same |
| [Mixkit video](https://mixkit.co/license/) | No for the free licence | Some clips carry a restricted licence. Look at the label on each |
| [Unsplash](https://unsplash.com/license) | No | Photos only |
| [Lucide icons](https://lucide.dev/license) | No, keep the licence file | ISC licence |
| [Google Fonts](https://fonts.google.com) | No | Keep the licence file when a font is bundled |

Real people in stock pictures must not look like customers, staff or patients of the client.

## Keep the proof

For every file: name, author, licence, page and date. `find_sound.py` writes this by itself to `licences.csv`. Add the rest by hand and give the list to the client with the video.
