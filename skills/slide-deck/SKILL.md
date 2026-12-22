---
name: slide-deck
description: Makes professional presentations as real PowerPoint files that stay fully editable, with real titles, text, tables, charts and speaker notes and the fonts packed inside, plus a PDF. Ten looks from plain white to dark keynote, Swiss, magazine, board report and pitch, 16 kinds of slide, matched to the brand colour and logo. Use for a presentation, slides, slide deck, pitch deck, product tour, sales deck, board or quarterly review, talk, training or welcome evening, when the user gives screenshots, notes, a document or a link to turn into slides, or when an existing deck needs a better design.
---

# Slide deck

A short plan in JSON becomes a PowerPoint file in a few seconds. Everything stays editable: titles are real titles, charts open their numbers, one theme colour recolours the deck.

## 1. Ask, then plan

Ask only what the user has not said, in one message:

1. **Who is it for and what should they do after it?** One answer decides the last slide.
2. **Spoken or read alone?** Spoken: few words, large. Read alone: whole sentences and sources.
3. **How long?** About one slide a minute when spoken.
4. **Look.** Offer three that fit from the table below and show their previews. Do not ask for taste in words.
5. **Logo, colour, screenshots, numbers.** Only a link? Use [brand from link](../brand-from-link/SKILL.md). Need clean screens? Use [screen capture](../screen-capture/SKILL.md).

Then write the titles alone, one per line, and read them in order. They must tell the whole story without the slides. Fix the story here, not later. More in [story.md](references/story.md).

## 2. Pick a look

| Look | Feels like | Good for |
|---|---|---|
| `clear` | White, one strong colour | Product tours, sales |
| `alternate` | White and deep brand colour in turns | Long feature tours |
| `night` | Dark, centred, large | Launches, stage talks |
| `swiss` | Title in a left column, strict grid | Plans, proposals |
| `editorial` | Tall serif, fine lines | Yearbooks, studios, stories |
| `block` | A band of colour holds each title | Pitches, bold brands |
| `soft` | A light tint of the brand colour, round cards | Schools, health, community |
| `report` | Quiet serif titles, numbers first | Board and quarterly reviews |
| `big-type` | Title under the picture, huge words | Talks |
| `technical` | Grey ground, small machine letters | Hardware, engineering, how it works |

All examples are in [examples](examples). A style the user names always wins.

## 3. Write the plan

```json
{ "name": "Slotted", "brand": "#E8502A", "look": "clear", "logo": "logo.png", "logo_dark": "logo-white.png",
  "slides": [
    { "kind": "cover", "title": "Meetings book *themselves*", "sub": "A product tour", "picture": "screen.png" },
    { "kind": "screen", "title": "A guest books in *three taps*", "picture": "times.png",
      "items": [["Pick a day", "Only free days can be tapped."], ["Pick a time", "In their own time zone."]],
      "notes": "Say how long this takes today." } ] }
```

Words between `*stars*` get the brand colour. Use it once in a title, on the word that matters. Every slide takes `notes`, `sub`, `source` and `bg` (`white`, `tint`, `grey`, `dark`, `night`, `brand`).

| Kind | Shows | Fields |
|---|---|---|
| `cover`, `close` | First and last slide | `picture`, `phone: true`, `date` / `contact` |
| `agenda` | What is coming | `items` |
| `section` | A new part | `number` |
| `statement` | One sentence, large | |
| `screen` | A real screen with a panel that explains it | `picture`, `items`, `side`: `steps`, `timeline`, `facts`, `pins`: numbered points as [0 to 1, 0 to 1], `wide: true` for the panel below, `focus` to crop |
| `phone` | A phone screen beside its points | `picture`, `items` |
| `photo` | A photo over half the slide | `picture`, `items` |
| `numbers` | Two to four large numbers | `items`: number, label, note |
| `chart` | A real chart | `chart`: `column`, `bar`, `line`, `stack`, `share`, `labels`, `series`, `key` for the one that matters, `format`, `note` |
| `table` | A comparison | `rows`, `key` for the winning column |
| `compare` | Before and after | `before`, `after` |
| `steps`, `timeline` | How it works, when it happens | `items`, `now` |
| `quote`, `plans` | A person's words, prices | `name`, `role` / `items`, `key` |

## 4. Build and look

```bash
pip install python-pptx fonttools pillow pypdfium2
python scripts/deck.py plan.json deck.pptx            # --look night tries another look
powershell -ExecutionPolicy Bypass -File scripts/export.ps1 deck.pptx   # PDF through PowerPoint
python scripts/pictures.py deck.pdf check/            # one picture per slide and an overview
```

No PowerPoint? `soffice --headless --convert-to pdf deck.pptx` does the same with LibreOffice. In a browser session without either, hand over the PowerPoint file and say the pictures were not checked.

The builder measures every line and names each text that is too long, each blurry picture and each crowded slide. Shorten the words or split the slide. Never shrink the type. Then open the overview and check:

- The titles still tell the story in order.
- One idea a slide and one thing that catches the eye first.
- No word alone on a last line, nothing cut off, no picture stretched.
- Every number has a source and matches what the user gave. Made-up figures are marked as samples.
- Real screens hold no private names, phone numbers or bookings.
- No long dashes, no card with a coloured left edge. Run the [anti-slop](../anti-slop/SKILL.md) list.

Look at the PDF and not at PowerPoint's own picture export. That export draws packed fonts as Arial although the deck and the PDF are right.

## 5. Hand over

Give the `.pptx` and the PDF. Say in one line what the user can change by hand. Fonts travel inside the file for PowerPoint. Google Slides has the same fonts by name. Keynote needs them installed from [fonts](fonts).

## An old deck to improve

Read its text and notes with python-pptx, keep every fact and number, write new titles that say something, then build it again with a look. Say what you left out and why. To keep the company template, edit the file itself and leave its master alone.

## Slides as a film

Turn the PDF pages into pictures with `pictures.py`, then use [promo video](../promo-video/SKILL.md) for camera moves, voice and music.
