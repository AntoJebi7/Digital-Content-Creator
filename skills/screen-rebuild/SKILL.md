---
name: screen-rebuild
description: Rebuilds an app, website or dashboard screenshot as an exact live page, then brings it to life in a video with taps, typing, counting numbers, growing charts and close-ups. Use when the user shares a screenshot of their own product and has no recording, or asks to copy a screen exactly and animate it in a promo, demo or advert.
---

# From one screenshot to a moving screen

**Is the wish unclear or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

A screenshot is a still. Rebuild it as a page that looks the same, give each part a name, then say what moves and when. The film ends on the exact screen in the screenshot.

Use it when there is a screenshot and no recording. With a recording use `my-screen` in [app-screens](../app-screens/SKILL.md). Without either, app-screens draws the popular apps.

## Steps

1. **Store the screenshot** in the project's `inbox/`. Ask for a sharp one: 2 pixels for each point (2560 wide for a laptop, 1170 wide for a phone). Check it for private data and ask what to change. Swap real names, phones and amounts for sample ones.
2. **Measure it.** Never guess a size or colour.
   ```bash
   node scripts/measure.mjs shot.png              # size, colours, blocks, corners, borders, text lines
   node scripts/measure.mjs shot.png --at 40,60   # colour at one place
   node scripts/measure.mjs shot.png --crop 20,20,200,80 piece.png
   ```
3. **Find the fonts.** `node scripts/match-font.mjs shot.png --text "February 2027" --box 374,40,180,30` gives the font, size and letter spacing.
4. **Write the page.** One html file with one box called `#screen`, the size of the screen in points. Place each part where it was measured. Give every part that will move a name: `data-part="total"`. Icons are drawn as svg. Photos are cut from the screenshot or come from the user.
5. **Compare until it says Good.**
   ```bash
   node scripts/compare.mjs shot.png page.html
   ```
   It lists what is missing, what is extra and how far to move each word. Then look at the picture it saves with your own eyes. Use `--ignore x,y,w,h` only for a mouse pointer or a clock.
6. **Bring it to life** with a small job file and the `my-ui` app. All steps are in [steps.md](references/steps.md).
   ```bash
   node ../app-screens/scripts/screen.mjs examples/booking.json --stills 1,3,5
   node ../app-screens/scripts/screen.mjs examples/booking.json --format 9:16
   ```
   For drag and drop, menus, pages that flow into each other or a finger, use the page in [ui-motion](../promo-video/references/ui-motion.md) instead.
7. **Check** the first frame, one frame in each step and the last frame, which must match the screenshot.

## Rules

- Copy the screen as it is. No nicer colours, no new buttons, no better numbers. If the user wants a change, ask which one.
- Only things the real product does may happen. A tap on a day opens the times. It does not pay the bill.
- A number counts up to the number in the screenshot. A chart grows to its real shape.
- One thing moves at a time, in the order a person would do it. Hold still for one second after the last one.
- Rebuild only the user's own product or a screen they may show. Never a bank, payment or sign-in page of another company.
- Say in the film notes that the screen was rebuilt from a screenshot.

## Examples

| Example | Screenshot | What moves |
|---|---|---|
| [booking.json](examples/booking.json) | [booking-shot.png](examples/booking-shot.png) | Pick a day, pick a time, type a name, book |
| [dashboard.json](examples/dashboard.json) | [dashboard-shot.jpg](examples/dashboard-shot.jpg) | Filter tapped, numbers count, bars grow, shares fill |

Both are sample products made for this repo.
