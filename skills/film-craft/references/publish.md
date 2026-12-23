# Before, during and after: the way to a film you can post

Checked on December 23, 2026. Rules of apps and laws change, so open the linked page again if this is older than 90 days. This is not legal advice.

If only three things get your time, make them the hook, the story and the sound.

## Before making

| Step | Done when |
|---|---|
| Goal | One sentence with one verb: what should people feel or do? |
| Viewer | One kind of person and one main app |
| Shape and length | Size, seconds and frame rate are written down |
| Understanding | The sheet in [purpose.md](purpose.md) is filled in |
| Hook | Three real openings were compared, see [hooks.md](hooks.md) |
| Story | The script exists before any picture is made |
| Storyboard | One approved still for each shot, each with a purpose line |
| Style | One style card from [editing-styles.md](editing-styles.md) |
| Route | Code, real footage or AI for each shot with a reason, see [ai-footage.md](ai-footage.md) |

## While making

- One idea in one scene. The same characters, colours and light throughout.
- Voice: list each name, brand, number and Tamil word and ask how it is said. Test one short line with only the hard words. For Tamil speech write Tamil script. ElevenLabs v4 also takes sound spelling between slashes. A native speaker approves.
- Sound carries emotion. Remove clicks and noise. No song without permission.
- Not everything fast. Leave quiet moments. Run the pace check in [pace.md](pace.md).

## After making: the gate

```bash
python scripts/gate.py new film.mp4 gate.json      # checks the file and lists what is left
python scripts/gate.py set gate.json facts pass --by user --note "claims.csv approved"
python scripts/gate.py show gate.json              # says blocked or ready
```

Lines for a person can only be passed with `--by user`, after the user really said so. "Cannot tell" and "not done" count as open.

## Facts

Write each number, price, date, "first", "only", "best", "free" and comparison from the script, the screen, the title and the thumbnail into [claims.csv](../examples/claims.csv). Find the owner's own page, copy the exact sentence and the date. Do each sum again. No source means the line goes. "Best app" becomes "built for X". What only the client says is "client confirmed", not "proved".

## Rights

[rights.csv](../examples/rights.csv) has one line for each song, sound, picture, font, logo, face and voice.

- **Logos:** only to name the real product, unchanged. Add "not an official ad" where true.
- **App screens:** demo accounts only. No real names, numbers or messages.
- **Faces and voices:** written consent that names the use, the apps, the time, AI changes and cloning. Agreeing to be filmed is not agreeing to be cloned.
- **Children:** consent from a parent. Never generate or clone a real child.
- **ElevenLabs free plan:** no commercial licence. Anything published from it needs "elevenlabs.io" or "11.ai" in the title and a later upgrade does not free older clips ([rule](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)). Check the plan before a client film.

## Label for AI

The question is nearly always "does it look or sound real?", not "was AI used?". When unsure, label. YouTube says a label alone does not change how a video is recommended ([source](https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/)).

| The film has | YouTube | Instagram, Facebook, TikTok |
|---|---|---|
| Animation in code, rebuilt screens, charts | No | No |
| Real footage with colour, crop and captions | No | No |
| AI music, clearly heard | Yes | The user decides |
| ElevenLabs voice over animation | No rule names it | Yes, to be safe |
| The user's own cloned voice | No | Yes |
| Another person's cloned voice | Consent first, then yes | Consent first, then yes |
| Realistic AI people, places or events | Yes | Yes. In adverts also in words on screen |

Where: on YouTube in Studio under Attributes, *AI use* ([rules](https://support.google.com/youtube/answer/14328491)). On TikTok under More options, *AI-generated content*. Meta offers an AI label while posting ([policy](https://transparency.meta.com/enforcement/taking-action/transparency-for-ai-generated-media/)).

Law: the EU asks businesses to disclose realistic fakes since August 2, 2026 ([Article 50](https://artificialintelligenceact.eu/article/50/)). India asks platforms to label realistic synthetic media since February 20, 2026 and has [new rules for adverts](https://foxmandal.in/wp-content/uploads/2026/09/Guidelines-for-Responsible-Labelling-of-Synthetically-Generated-Content-in-Advertising.pdf). New York asks adverts to disclose synthetic performers since June 9, 2026. A label never allows a false review.

## Show it to two or three people

They match the audience and did not help. One at a time, on a phone. Say only: "I am testing the video, not you. Please watch once. I cannot answer questions until the end." Then ask in this order and write the exact words:

1. What was that about?
2. Who do you think it is for?
3. What do you remember most?
4. What did you feel?
5. What was unclear, if anything?
6. What would you do next, if anything?
7. Did anything look or sound strange or untrue?

Then show the title and thumbnail: "What did this make you expect? Did you get it?" Play it once more without sound.

Fix it when one person takes away something false or finds a wrong fact or name, when two cannot say what it is about or when two name the wrong next step. One person who dislikes the style is only a note. Test the new version with new people. Three people find big misunderstandings but cannot predict views. An agent that plays a viewer is not a test: write "not tested with people".

## Title, thumbnail and call to action

- **True:** the thing is really in the film, the promise is kept at a second you can name and someone who watched to the end calls it fair.
- **Title:** short, important words first, the brand last.
- **Thumbnail:** YouTube now asks for 3840 x 2160, for Shorts 2160 x 3840 ([sizes](https://support.google.com/youtube/answer/72431)). It must still read at 160 pixels.
- **Call to action:** one verb, one place, one benefit. Links in the description of a Short cannot be tapped, so use the related video or the profile ([source](https://support.google.com/youtube/answer/13748639)).
- **Hashtags:** three on YouTube, five at most on Instagram.

## The file

One file suits nearly every app: H.264 High, 4:2:0, 30 or 60 constant frames a second, AAC 48 kHz stereo, fast start, 12 to 20 Mbps at 1080 x 1920. Lay out each other shape anew.

| App | Length | Largest file | Note |
|---|---|---|---|
| [YouTube](https://support.google.com/youtube/answer/1722171) | Any | | 4K at 60 needs 53 to 68 Mbps |
| [Instagram Reels](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media) | 3 s to 15 min | 300 MB | 25 Mbps at most |
| [Facebook Reels](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) | 3 to 90 s | | |
| [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a548372) | 3 s to 15 min | 5 GB | |
| [X](https://docs.x.com/x-api/media/quickstart/best-practices) | 0.5 s to 20 min | 512 MB | |

Upload as unlisted, open the link signed out, check picture, sound, thumbnail and label. It becomes public only when the user says so.
