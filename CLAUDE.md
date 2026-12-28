# Digital Content Creator: rules for the agent

Read this first, then [docs/review-lessons.md](docs/review-lessons.md): every mistake already corrected once. `styles/library.json` lists every style, `GALLERY.md` shows them, `sources/index.json` says where each came from.

## Brand, type and text
Read [docs/brand-and-type.md](docs/brand-and-type.md) before every job. Match the client's colours, fonts and words. No curvy fonts, no long dashes, no comma before "and", nothing that looks AI-made.

## Current and neat
Nothing dated and nothing sloppy leaves this repo. No coloured stripe on the edge of a card, no icon tiles, no neon or gold shine, no floating mock-ups over a gradient. Before every design look at new work from the last twelve months and note the links. Then check the stills against [anti-slop](skills/anti-slop/references/tells.md). This also counts for the styles already here: when one looks old, update it.

## Choosing a style
1. A style the user names always wins.
2. If they name none, start white: a white ground, real product screens, one accent colour from the brand and top-grade motion. For promos that means the white films in [promo-video](skills/promo-video/SKILL.md). Offer darker, coloured or illustrated styles when the user asks or the brand needs them.
3. For every other kind of job keep only the styles whose `suits` fit the job and whose `not_for` does not, then vary between them. Do not use the same style for every video.

## Plain words are enough
When somebody only writes "use digital content creator skill", [that skill](skills/digital-content-creator/SKILL.md) is the entrance and leads to the right one. Start every video job with [creative-director](skills/creative-director/SKILL.md). Its 25 rules are mandatory. The user says the result they want. Choose the style, the techniques and the tools alone, without asking for technical terms. Program names such as After Effects or DaVinci Resolve are knowledge, not requirements. Never say a program or service was used when it was not.

## Connected services
At the start of a job see which services are connected in this session, such as Higgsfield, Runway, Luma, InVideo or ElevenLabs, and what their tools really offer. Use one when it makes the film better, also several together. Agree on a credit limit before anything paid, log each result with `ledger.py` and fall back to another service or to local tools. Rules and all steps: [connected services](skills/creative-director/references/connected.md).

## Promo videos come first
Promos made from recordings and screenshots are the main job here. Order: brand, capture, shot list, stills, film, checks. Use [promo-video](skills/promo-video/SKILL.md).

## Any size
Every video, poster, post and advert can be made in any ratio or exact pixel size. Ask where it will be shown, lay it out again for each size and never crop one version into another. If a script has a fixed list of sizes, say so and add the size.

## Nothing cut off
No word, logo, price or face may be cut by an edge, lie on another word or sit under an app's buttons. Renders run a fit check by themselves. For any other design page run `node skills/video-studio/kit/fit-page.mjs page.html 1080x1350`. Fix everything it lists, then look at the picture yourself. Safe areas for Reels, Stories, Shorts, TikTok, thumbnails and print are in [safe-areas.md](skills/video-studio/references/safe-areas.md).

## The right screen
Ask whether the product runs on iPhone, Android, tablet, Windows, Mac or the web and show that one. Bars, arrows, keyboards and window buttons must match the system. See [app-screens](skills/app-screens/SKILL.md).

## A screenshot and no recording
Rebuild the screen exactly with [screen-rebuild](skills/screen-rebuild/SKILL.md) and let it move inside the film. This is a must in promos. The rebuild counts only when `compare.mjs` says Good.

## Starting from a link
When the user gives a website, social page, business name or files, run [brand-from-link](skills/brand-from-link/SKILL.md) first. Use the real logo, colours, fonts and facts it finds. It works without Firecrawl or Apify.

## Understood the first time
Every film goes through [film-craft](skills/film-craft/SKILL.md): understand the project, one purpose for each shot, a hook made for this subject, enough time to read and the gate before posting. A visual without a purpose is removed. Never offer a tool or source that needs a sign-up as the only way: many people who use this repo have no accounts. A service the user has connected may be used fully, but always name the free way too. ElevenLabs for the voice is the one exception.

## Glitches are our job
Users say "no bugs" at most and never name the fault. Every film with figures, vehicles, rain or physics goes through [body-physics](skills/blender-film/references/body-physics.md) and [science](skills/blender-film/references/science.md) without being asked. The gate in `render_shots.py` must be green or have a written reason.

## Making a video
1. Settle these before building. Ask once, in one short message, and skip whatever the user already said:
   - **Captions:** with or without words on screen that follow the speech? If with, which style and language?
   - **Where it will be shown:** Reels, Stories, Shorts, TikTok, YouTube, a website or an advert. This sets the size and safe area.
   - **Length, voice and style.**
   - **Post text:** for social media, do they also want the text and hashtags to post with it?
   If they do not answer the caption question, make spoken videos with captions, because many people watch without sound, and say they can be left out. Always keep a version without captions so changing this is quick.
2. Render still frames first and look at them. Render the full video only when the stills are right.
3. After the render, check it: picture size, length, sound present, no blank or broken frames and a clean fit check.
4. Long renders are saved in parts, so a stopped render continues where it left off.

## Corrections
When the user corrects something, fix the job and add the lesson to [docs/review-lessons.md](docs/review-lessons.md) the same day, in general words with no client names. Before showing any video, go through that list. The ones that come up most: exact logo file, short logo intro, natural voice at a lively pace, music made for the film and never an error on screen.

## Sound and free assets
Use [sound-and-assets](skills/sound-and-assets/SKILL.md) for effects, music, footage and voices. Only files whose licence allows paid work, with the licence record kept. Compare paid credits with the whole script before starting. If they do not cover effects or music, use the free route.

**Voice:** ElevenLabs only. If its credits do not cover the whole script, never fall back to a voice made on the computer (Kokoro, Chatterbox, Windows, FFmpeg). Use the user's own recording or make the film with words on screen, music and effects. Say which one was used.

## Adding a source
0. Store it before reading it. Every image, link, file or page the user shares goes into `sources/private/S-NNNN-name/` at once, with a line in `sources/private/INBOX.md`. Work from that stored copy. When the source is finished and its push to GitHub is confirmed, delete the stored copy and mark the line done. Keep the copy while any item is still unread or unpushed. Remove tracking codes and email addresses from links before opening or publishing them.
1. Finish one source completely before starting the next: read all of it, list every item in `sources/index.json` with a status, build what it teaches, render previews, then push.
2. Each new style needs an entry in `styles/library.json` with its prompt and source, plus previews in `showcase/` rendered by us. Anything that moves also needs a 3 second loop: `python scripts/make-live.py`.
3. Write in our own words. Link and credit the maker. Never publish their files, footage or paid material.
4. Say plainly what could not be read or checked. Never guess.

## Before every push
```bash
python scripts/check-sources.py
python scripts/build-gallery.py --check
python scripts/check-text.py
```
Then search the changes for client names, private addresses and keys. This repo is public. Commits carry no AI co-author line.

The owner's copy is pushed over SSH as **AntoJebi7** only, never over HTTPS and never from another GitHub account. Before pushing, check that `git config user.name` says AntoJebi7 and that `ssh -T` to the remote's host answers "Hi AntoJebi7". If it names someone else, stop.

## The numbers in the README
The panel at the top of the README is counted from the files. Never type a number into it. After adding a style, skill, source, link or font, stage the new files with git, run `python scripts/build-gallery.py`, then the same with `--check`, before every push. A total may only count things that work today.
