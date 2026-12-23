# Where to get free assets

Checked on December 22, 2026. Licences change, so open the licence page again before a paid job and save the link with the file.

**Finding beats:** [librosa](https://github.com/librosa/librosa) by Brian McFee and the librosa team, ISC licence. Used by [find_beats.py](../scripts/find_beats.py).

## Sound effects and music

| Source | Credit | Good for | Watch out |
|---|---|---|---|
| [Built-in library](../library/README.md) | No | Interface sounds, whooshes, weather, short beds | Synthetic |
| [Freesound](https://freesound.org) | Only choose Creative Commons 0 | Real recordings | Other files ask for credit or forbid paid use. The full file needs an account, `find_sound.py` gets the preview quality |
| [Pixabay](https://pixabay.com/service/license-summary/) | No | Music and effects | Never pass the file on by itself. Some music is registered with Content ID, so keep the download page |
| [Mixkit music](https://mixkit.co/license/modal/musicFree/) | No | Web videos, adverts, podcasts | Not for CDs, video games, television or radio |
| [YouTube Audio Library](https://support.google.com/youtube/answer/3376882) | Filter by "Attribution not required" | Videos on YouTube | Needs a YouTube account. Creative Commons tracks there still need credit |
| [Kenney](https://kenney.nl/assets/category:Audio) | No, CC0 on each pack page | Clicks, game and interface sounds | We could not open the page automatically, so read it first |
| [Openverse](https://openverse.org) | Filter by CC0 | Searching many libraries at once | Check the page of the file too |
| [Bombo Library](https://github.com/krechkry/bombo-library) | No, CC0 or public domain | Hand-picked music and effects with proof for each file | Built for one video editor. Its published list came back empty when we tested it |
| [huashu-motion music](https://github.com/alchaincyf/huashu-motion/blob/master/music/LICENSE.md) | No | Ready instrumental tracks | Made with AI by its author, who gives no promise about Content ID |

**Read twice before use:** Free Music Archive, ccMixter and Wikimedia Commons, because every track has its own licence. Jamendo, the free plans of Uppbeat and Bensound, and Kevin MacLeod's free tracks ask for credit or limit paid use.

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
