---
name: anti-slop
description: Keeps videos, logos and graphics from looking AI-made. Use before designing any video, reel, advert, explainer, logo or thumbnail and again before showing it to anyone. Also use when the user says something looks AI, generic, cheap, old, dated, templated or sloppy, or asks to clean up a video, captions, fonts, colours, movement or wording.
---

# Anti-slop

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

AI-made work has a look because the same first ideas come out every time. This skill stops that in three steps: choose something only this client could use, build with restraint, then check it.

Read [brand and type](../../docs/brand-and-type.md) first. The client's real brand always wins over anything here.

## 1. Before building

1. **Name the obvious version.** Write one line: "The usual video here is ...". Do not make that one. Do not make its opposite either, because that is the second most common.
2. **Find the client's own thing.** An object, place, habit, number or word that belongs to this business and not to its rivals. In our example a bakery promises bread by seven, so the loaf became a clock.
3. **Write the plan in five lines** and show it to the user before building:

| Line | What to write |
|---|---|
| Says | The one thing a viewer should remember |
| World | The real place or material it comes from. This gives the colours and textures |
| Star | The one element that carries the video. Everything else stays quiet |
| Move | The one main movement and what it means |
| Sound | Two or three sounds that belong to that world |

4. **Ask why for each choice.** Every colour, font and movement needs a reason from this project, in one sentence. "It looks modern" is not a reason.
5. **Look at new work.** Three or more pieces from the last twelve months, with links and dates. The places to look and the list of dated looks are in [references/tells.md](references/tells.md).
6. **Look at the last two videos.** Change the layout, the ground colour and the main move if they match.

## 2. While building

- One star per scene. One main move per scene. The rest holds still.
- Big type with few words. If a sentence works without a word, remove the word.
- Hold important text long enough to read it twice.
- Start on the strongest picture, not on a logo or a black screen.
- Use real things: the client's product, screens, people and numbers. If something is missing, ask for it or leave it out. Never invent proof.
- Cut and move on the voice or on the beat. Uneven shot lengths feel human.

The full list of signs with fixes is in [references/tells.md](references/tells.md). Read the parts that match the job.

## 3. Before showing it

Run the checker on the project folder and on the finished video:

```bash
python scripts/check_look.py my-video/
python scripts/check_look.py final.mp4
```

It reads the code, the captions and the video itself: colours, frozen or restless pictures, equal shot lengths, black frames, loudness and wording. `FIX` must be fixed. `LOOK` needs a decision. To keep something on purpose, write `slop-ok: <rule> <reason>` in a comment.

The checker cannot judge taste, so answer these yourself while looking at the stills:

1. **Cover the logo.** Is it still clear whose video this is?
2. **Swap test.** Could a rival use it by changing the name? Then it is not finished.
3. **First idea test.** Is this what most people would have made from the same request?
4. **Squint.** Does one thing stand out?
5. **Mute it, then close your eyes.** Does it work without sound? Does the sound work without the picture?
6. **Read every word aloud.** Cut what you stumble on.
7. **Would a good studio ship this today?** If it looked new some years ago, change it.

## How much to change

| State | What to do |
|---|---|
| Many signs across colour, type, words and movement | Go back to step 1 and make a new plan |
| A few signs in good work | Fix only those. Keep the rest |
| None | Say so. Do not change good work to look busy |

Do not replace one default with another. A purple gradient swapped for cream paper with a serif font and an orange accent is still a template.

Then tell the user what you changed, what you kept on purpose and what you could not check.

## Example

[examples/early-loaf-ad](examples/early-loaf-ad) holds the same 8.5 second bakery advert made twice. `before.html` has the AI habits left in on purpose. `after.html` follows this guide.

## Credits

Our own guide and checker, written for video after studying these website guides. Thank you to their authors.

- [unslop](https://github.com/heydamir/unslop) was created by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), CC BY 4.0. The five-line plan and the "how much to change" table are adapted from it and changed for video.
- [antialgorithm](https://github.com/mankidev/antialgorithm) by mankidev (MIT): name the obvious version first.
- [unslop-ui](https://github.com/felipebasurto/unslop-ui) by Felipe Basurto (MIT): delete before you rewrite.
- [unslop-anything](https://github.com/erkamyaman/unslop-anything) by Erkam Yaman (MIT): the second default and the way to keep something on purpose.
- [Hallmark](https://github.com/Nutlope/hallmark) by the Hallmark contributors (MIT): the swap test and the split between must fix and may keep.
