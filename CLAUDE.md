# Digital Content Creator: rules for the agent

Read this first. `styles/library.json` lists every style, `GALLERY.md` shows them, `sources/index.json` says where each came from.

## Brand, type and text
Read [docs/brand-and-type.md](docs/brand-and-type.md) before every job. Match the client's colours, fonts and words. No curvy fonts, no long dashes, no comma before "and", nothing that looks AI-made.

## Choosing a style
1. A style the user names always wins.
2. Otherwise keep only the styles whose `suits` fit the job and whose `not_for` does not, then vary between them. Do not use the same style for every video.

## Starting from a link
When the user gives a website, social page, business name or files, run [brand-from-link](skills/brand-from-link/SKILL.md) first. Use the real logo, colours, fonts and facts it finds. It works without Firecrawl or Apify.

## Making a video
1. Settle length, size, voice and style before building. Ask once, not in pieces.
2. Render still frames first and look at them. Render the full video only when the stills are right.
3. After the render, check it: picture size, length, sound present, no blank or broken frames, nothing cut off at the edges.
4. Long renders are saved in parts, so a stopped render continues where it left off.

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
