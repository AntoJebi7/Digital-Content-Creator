---
name: photo-to-hero-shot
description: Turns one reference photo into a short AI film in a single flying take. Parts of the scene rain past the camera, build the place piece by piece and the last picture is the photo itself. Writes the prompt for Meta Muse Video or another video model that takes a reference photo, names the cost, checks the finished clip for hidden cuts and a wrong ending and lands it exactly on the photo. Use when the user asks for this kind of shot, names Muse or has one strong photo and wants a spectacular opening or reel from it. One method among several, not the default for videos.
---

# Photo to hero shot

One photo is the end of the film. Everything before it is the way there: pieces of that scene fly past the camera, land one after the other and the camera pulls back and stops on the photo. Read the shared rules in [CLAUDE.md](../../CLAUDE.md) first.

## When to offer it

**It is one option, never the standard.** Offer it in one sentence, next to the way you recommend and only when all of these are true:

- There is one strong photo of a place, a product in a scene, a dish, a room, a building or a vehicle.
- The film is short: a reel, a story, an opening or an advert.
- The user wants a spectacular picture, not an explanation.
- An AI film is fine for them.

> "One more way: your photo could build itself out of flying pieces in one take and end on exactly this picture. An AI service makes it. I can write everything for it."

Do not offer it for app and screen promos, films with a lot of information, calm brands, documentary subjects or when price, label or lettering must be right all the time. If the user names it or Muse, use it.

## Where it can be made

Looked up on 28 December 2026. Look again before a paid job.

| Way | Known | Cost |
|---|---|---|
| Muse, Meta's own app | The maker of this idea used it on an iPhone. Meta does not say which phones and countries have video | Not stated by Meta |
| [Meta Model API](https://dev.meta.ai/docs/muse-video) | `muse-video-2.0`, 4 to 30 s, 9:16 and five other shapes, 720p, 24 pictures a second, with sound | [$0.08 a second](https://dev.meta.ai/docs/pricing-rate-limits), so 20 s cost $1.60 for each try |
| Another connected video model with a reference photo | [Connected services](../creative-director/references/connected.md). Best with a field for the last picture | See the service |
| Without any account | [blender-film](../blender-film/SKILL.md) or [physics-scenes](../physics-scenes/SKILL.md): model the main things and let them land. Or cut the photo into layers with [cinematic-3d](../cinematic-3d/SKILL.md) | Free, more work, less wild |

Always name the free way too. Agree on the money before anything paid and count two or three tries.

## Steps

1. **Look at the photo.** Write down the ground, the large things behind, the main subject, the small things, the light and what the pieces are made of. Only what is really in it.
2. **Fill in** [example.json](example.json) and write the prompt:
   ```bash
   python scripts/hero.py prompt job.json
   ```
3. **Give both to the user** or send them yourself when a service is connected and the cost is agreed. In the app: attach the photo, then paste the prompt.
4. **Check the clip** against the photo:
   ```bash
   python scripts/hero.py check clip.mp4 photo.jpg --seconds 20 --size 720x1280
   ```
   It finds hard cuts, a wrong length or size, missing sound and an ending that is not the photo and saves the last picture beside the photo as `ending.png`. Look at that and at the whole clip.
5. **Land on the real photo** when the ending is close but not the same:
   ```bash
   python scripts/hero.py finish clip.mp4 photo.jpg out.mp4
   ```
   It dissolves into the photo and holds it. If the framing differs a lot this shows as a jump. Then make a new clip instead.
6. **Sound.** If music came although none was asked for, take the sound off (`finish --mute`) and add effects with [sound-and-assets](../sound-and-assets/SKILL.md).

## What goes wrong

| You see | Why | Do |
|---|---|---|
| A cut in the middle | Long takes of about 20 s do that, says [Meta's guide](https://dev.meta.ai/docs/skills/muse-video-2-guide.md). About 10 s is safest | Two clips of 10 s: the second continues the first (`previous_video`) and has the photo as reference |
| The ending is a similar place, not this one | The API has no field for the last picture. It is only asked for in words | `finish` or a model with an end picture |
| Things appear that nobody wanted | Naming a thing can bring it, also after "no" | Say what should be there. Keep only "no cuts", "no speech" and "no music" |
| Titles inside the picture | The prompt spoke about a title | Add words afterwards, never in the prompt |
| Label, logo or number is wrong | Video models redraw letters | Put the real one in afterwards or land on the photo early |
| A part flies through the camera or grows out of nothing | Too many events for the time | Fewer parts, longer near-misses |
| Request refused | A well known person, a film character or a picture that breaks the rules | Another photo |

## People and honesty

Use a photo only if the user may use it. With a recognisable person in it, ask first if they agree. Better, choose a photo without people. Do not show a real place or product doing something false. Meta puts an invisible mark into what Muse makes. When posting, switch on the AI label of the platform too.

## Tested or not

`hero.py` is tested on films made for it: `python scripts/hero.py --test`. **No clip was made with Muse here**, so how well the prompt works there is not proven. The idea and first prompt come from aravindh_sundarraj. The prompt in this skill is written new, shaped by Meta's guide.
