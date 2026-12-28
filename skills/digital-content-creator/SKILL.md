---
name: digital-content-creator
description: The one entrance to everything here. Use when the user writes "use digital content creator", "use the digital content creator skill", "use this skill" or simply asks for a video, reel, advert, promo, animation, 3D film, logo, poster, carousel, slide deck, thumbnail, captions or an edit of their clip, in any language and without technical words. Also for "make it like After Effects", "Premiere Pro style" or "Blender style". Finds out what the person means, checks which tools this computer and this session have, picks the right skill, makes the piece, checks it, repairs it and delivers it.
---

# Digital Content Creator

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md).

**The user says what they want. You decide how.** They may only write "use digital content creator skill and make a video for my shop". That is a complete order. They do not know the names of the skills, styles, programs or commands and must never need them. Do not answer with a list of skills or a menu of styles.

## The way from wish to file

1. **Understand.** Use [creative-director](../creative-director/SKILL.md): purpose, viewer, mood, brand, place, length. If a program is named, read [what people expect](../creative-director/references/program-looks.md). Look at everything they gave.
2. **Plan.** One direction, a shot list, a reason for each shot. Say in one or two plain sentences what you will make.
3. **Choose the tools.** `python scripts/studio.py` shows what this computer has. Then look at the connected services of this session. The user hears about tools only when something costs money or is missing.
4. **Find material.** The user's own first, then free with a licence record.
5. **Make** it with the skill in the table.
6. **Edit** picture, words and sound together.
7. **Make it quick to render** without a visible loss. Never claim a gain that was not measured.
8. **Check.** Structure, pictures, sound, then your own eyes on the stills.
9. **Repair and check again.** A failed check is repaired or told, never passed over.
10. **Deliver** the file in the right size and say in two lines what it is and what was not possible.

Ask only what nobody can guess and what changes the result: the logo file, a price, a date, where it will be shown. One short message, at most.

## Which skill

| They want | Go to |
|---|---|
| A promo from screens, a product or an app film | [promo-video](../promo-video/SKILL.md) |
| Their own clip cut, cleaned, with captions or effects | [video-use](../video-use/SKILL.md), [film-craft](../film-craft/SKILL.md) |
| An explainer, a logo intro, moving graphics | [video-studio](../video-studio/SKILL.md), [animate](../animate/SKILL.md) |
| A real looking 3D place, product or figure | [blender-film](../blender-film/SKILL.md) |
| Things that fall, stack and roll | [physics-scenes](../physics-scenes/SKILL.md) |
| Quick 3D or a 3D web page | [cinematic-3d](../cinematic-3d/SKILL.md) |
| An app or a chat on the screen | [app-screens](../app-screens/SKILL.md), [screen-rebuild](../screen-rebuild/SKILL.md) |
| A post, carousel, thumbnail, poster | [social-design](../social-design/SKILL.md), [poster-generator](../poster-generator/SKILL.md) |
| A logo or a whole brand | [logo-design](../logo-design/SKILL.md), [brand-identity](../brand-identity/SKILL.md) |
| A spectacular reel from one strong photo, made by an AI service | [photo-to-hero-shot](../photo-to-hero-shot/SKILL.md). One option among several: read there when to offer it and when not |
| Slides | [slide-deck](../slide-deck/SKILL.md) |
| Voice, music, effects | [sound-and-assets](../sound-and-assets/SKILL.md) |
| Only a link or a business name was given | First [brand-from-link](../brand-from-link/SKILL.md) |

Two or more often work together. Brand first, film second, sound third.

## What this computer can do

```bash
python scripts/studio.py                 # programs, graphics card, what is ready, what is missing and the way round it
python scripts/studio.py --json          # the same for another script
python scripts/studio.py --check         # every ability in registry.json points to files that exist
```

[registry.json](registry.json) holds each ability with its engine, its test and an honest state:

| State | Means |
|---|---|
| `documented` | A guide exists. Try it on one shot and look before you promise it |
| `implemented` | A script exists. Not every part has a test |
| `tested` | A test measures the result |
| `proven` | Tested and a finished piece made with it is in this repo |

Never promise more than the state says. Connected services are not in this list, because only the session knows them.
