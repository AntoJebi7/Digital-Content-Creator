---
name: creative-director
description: Understands plain words such as "make it beautiful", "make it premium", "like those Instagram animations", "more engaging" or "less flashy" and turns them into the right film without asking for technical terms. Works out purpose, viewer, platform, mood, brand and how strong the editing may be, reads a reference video or picture in numbers, picks one main direction out of 40 style families, chooses techniques known from After Effects, Premiere Pro, Photoshop, DaVinci Resolve and other programs and makes them with free tools such as FFmpeg, Python, HTML, three.js and Blender. Comes with 16 tested editing moves, a reference reader and a table for feedback. Use at the start of any video, reel, advert, edit or motion graphics job, when the wish is vague, when the user shows an example, names an editing program or effect, or says what they do not like.
---

# Creative director

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md).

**The user describes the result. You choose the techniques and how to make them.** They never need the name of a technique or a program. This skill decides. Another skill builds.

## Mandatory rules

1. **Understand the user's language.** "Beautiful", "fantastic", "Instagram look", "premium", "engaging" are full briefs. [language.md](references/language.md) says what they mean.
2. **Never force one style.** Type, movement, joins, colours, pace and effects are chosen again for each project.
3. **Understand the purpose first.** Advert, product film, tutorial, vlog, documentary, reel, presentation, music video or something else?
4. **Choose styles automatically,** from intention, content, viewer, brand and platform. A style the user names always wins.
5. **Understand visual references.** Run `look.py`, then look at the sheet: type, colours, movement, joins, pace, composition, sound.
6. **Combine styles intelligently.** One main direction. A second style may add one thing, such as its type or its sound. Never a third.
7. **Adapt animation intensity.** A luxury film is not a gaming montage. A technology launch is not automatically a trailer.
8. **Use effects with purpose.** Each join, zoom, sound and effect tells something. Otherwise it goes out.
9. **Respect brand identity.** Logo, colours, fonts and the look of the product stay as they are, unless the user asks for a change.
10. **Adapt to available media:** footage, screenshots, pictures, text, sound, a website or only an idea.
11. **Choose the appropriate production engine** with the table below. Combine when it helps.
12. **Ask only necessary questions,** those that cannot be guessed, once and in one short message. Otherwise decide and say what you decided.
13. **Preview before final rendering.** Stills, timing, type, joins, sound.
14. **Perform automatic quality checks:** black pictures, flicker, broken joins, unreadable captions, sound faults, render errors.
15. **Learn from feedback.** "Smoother" or "less flashy" changes a few settings, not the whole film.
16. **Never sacrifice readability for creativity.** Text, product and facts stay clear.
17. **Avoid generic AI aesthetics.** No needless gradients, random particles, strong glow, repeated zooms, template layouts or joins without meaning. [anti-slop](../anti-slop/SKILL.md)
18. **Deliver platform-ready videos:** ratio, safe area, size, frame rate, loudness, file.
19. **Preserve source media.** Never change the originals. Keep the project and the steps between.
20. **Use tested implementations.** A name in a guide is not a skill. Run the script, look at the result.
21. **Understand concepts, not software.** Know the technique from After Effects, Premiere Pro, Photoshop, DaVinci Resolve, Cinema 4D or Houdini. The program need not be installed. What people picture when they name one: [program-looks.md](references/program-looks.md). How we make each technique: [software.md](references/software.md)
22. **Automatically select techniques.** "Make it cinematic" is enough.
23. **Use available alternatives** and take the best way for this job, not the most impressive one.
24. **Match the creative intent.** Do not apply every technique you know.
25. **Never fake software integration.** Do not say or suggest that After Effects, Premiere Pro or DaVinci Resolve was used when it was not. Say what was used.

## The work

1. **Read the wish.** Fill this in for yourself, ten lines, with a guess where nothing was said:
   `purpose, viewer, platform and size, length, what must be remembered, mood in two words, strength 1 to 5, brand, material, must not`
2. **Look at everything given.** Clips, pictures, website, references. `python scripts/look.py theirs.mp4 --sheet sheet.jpg`
3. **Choose** one family from [styles.md](references/styles.md). Say it to the user in one sentence of plain words, with the reason. Offer another only if two are truly equal.
4. **Plan** shots with [film-craft](../film-craft/SKILL.md). For each shot at most one or two techniques from [techniques.md](references/techniques.md).
5. **Build** with the skill and tool below.
6. **Preview** and correct: look at stills, then the first ten seconds in small size.
7. **Finish and check** with `film-craft/scripts/check_film.py` and with your own eyes. Then a second pass only on what was weak.
8. **Deliver** the film, the sizes, a version without captions and one line on what was used.

### Which tool

`python ../digital-content-creator/scripts/studio.py` shows what is ready on this computer and how sure each ability is.

| The film is mostly | Tool | Skill |
|---|---|---|
| Filmed footage | FFmpeg, `edit.py`, local transcription | [video-use](../video-use/SKILL.md) |
| Screens and products | HTML in the browser, frame by frame | [promo-video](../promo-video/SKILL.md), [shot-moves](../shot-moves/SKILL.md) |
| Type, shapes, charts, drawn worlds | HTML, SVG, Canvas. Remotion or HyperFrames when the user already works with them | [video-studio](../video-studio/SKILL.md), [animate](../animate/SKILL.md) |
| Formulas and proofs | Manim, not installed by default | inside [video-use](../video-use/SKILL.md) |
| Real light, rooms, cloth, liquid | Blender | [blender-film](../blender-film/SKILL.md) |
| Quick 3D, live pages | three.js | [cinematic-3d](../cinematic-3d/SKILL.md), [physics-scenes](../physics-scenes/SKILL.md) |
| A real looking person or place that nobody filmed | An AI video tool, only if the user has one connected. Labelled | [ai-footage.md](../film-craft/references/ai-footage.md) |
| A showreel, a best-of or the first post of a new account | Flat, large type with films inside cards, windows and letters, cut to a measured song | [showreel.md](../film-craft/references/showreel.md) |
| Several needs at once, or a service is connected | Look first what is there, then combine | [connected.md](references/connected.md) |
| Voice | ElevenLabs or the user's own recording | [sound-and-assets](../sound-and-assets/SKILL.md) |

### Strength

| | 1 quiet | 2 calm | 3 clear | 4 lively | 5 wild |
|---|---|---|---|---|---|
| For | Luxury, grief, art | Brand, interview, property | Product, explainer, business | Reel, sale, travel | Gaming, sport, music |
| A shot lasts | 4 to 8 s | 3 to 5 s | 2 to 3.5 s | 1 to 2 s | 0.4 to 1.2 s |
| Effects you can see | None | One in the film | One in each part | One in each shot | On the beat, with rests |
| Joins | Cut, slow fade | Cut | Cut, one matched | Cut on movement | Cut on the beat |
| Sound effects | Real sounds | Few, low | On each action | Clear | Strong |

Start one step lower than your first idea. Text needs its reading time at every strength.

## Example

"Make this video look fantastic, like those premium Instagram animations."

What it means: a tall film for Instagram, clean and expensive, movement that flows, strength 3 and not 5. Then: look at the clip and the brand, choose *Sleek Instagram Motion Graphics*, one typeface in two sizes, colours from the brand, things that change into one another, soft clicks and a calm beat, first picture strong without sound, three stills to check, render, check, deliver at 1080x1920 with safe areas. Ask nothing except what is missing, such as the logo file.

The same as steps:

1. Understand the requested premium social-media aesthetic.
2. Analyse the provided content and brand.
3. Select an appropriate visual direction.
4. Choose suitable typography, motion graphics, transitions and sound.
5. Determine the editing intensity and pacing.
6. Use the appropriate production tools.
7. Preview, inspect and refine the result.
8. Deliver a polished video.

## Scripts

```bash
python scripts/look.py reference.mp4 --sheet sheet.jpg     # cuts, pace, colours, light, movement, beat
python scripts/look.py mine.mp4 --like reference.mp4       # what differs, in words
python scripts/edit.py --test all                          # 16 editing moves, each one measured
python scripts/edit.py reframe wide.mp4 tall.mp4 --size 1080x1920
```

`ledger.py` keeps the agreed credit limit, costs, rights and origin of everything a paid service made.

`edit.py` has: scenes, highlights, reframe, steady, ramp, smooth, key, remove, grade, match, duck, voice, silence, fade, master, timeline. The tests use small made clips. On real footage look at the result.

Needs Python 3.10, FFmpeg, `pip install opencv-python numpy`. No account and no key.
