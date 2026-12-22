---
name: screen-capture
description: Records videos and takes screenshots of websites, web apps, signed-in dashboards and desktop windows such as WhatsApp, then sorts every file into a clean project folder with private data hidden. Use when the user asks for a screen recording, a screenshot, a product walkthrough or the raw material for a promo video.
---

# Record a screen, take a screenshot

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

Sharp material first. A promo can fix pace and colour. It cannot fix a blurry or messy recording.

## 1. Ask once, then start the folder

Ask in one message: what the product does, who will watch, the one thing to show, where it will be posted, what must stay hidden and how they want it to look. Offer styles from the [gallery](../../GALLERY.md).

```bash
python scripts/project.py new PROJECT --name "Product"
```

| Folder | What goes in |
|---|---|
| `inbox/` | Anything the person drops in. `project.py sort PROJECT` files it with a clear name |
| `raw/recordings`, `raw/screenshots`, `raw/clips` | Untouched material |
| `references/`, `brand/`, `audio/` | Looks they like, logo and colours, voice and music |
| `plans/`, `exports/` | Steps to record, finished files |

`python scripts/project.py status PROJECT` lists what is there and what to ask for.

## 2. Choose how to record

| What | How |
|---|---|
| A website or web app | `node scripts/capture.mjs run plan.json PROJECT` |
| A page behind a login | `node scripts/capture.mjs login URL --profile NAME` first. The person signs in themselves, then closes the window. Add `"profile": "NAME"` to the plan |
| A desktop window, for example WhatsApp | `node scripts/capture.mjs windows` to list them, then `window PROJECT --title "WhatsApp" --seconds 20`. Add `--shot` for a screenshot instead. Windows only, needs FFmpeg 8.1 or newer |
| A phone | Use its own recorder: Control Centre on iPhone, Quick Settings on Android. Send the file at full size and put it in `inbox/` |
| Mac or Linux windows | Use a free recorder below |
| Their own voice and hand | [OpenScreen](https://github.com/siddharthvaddem/openscreen) (free, MIT, all systems), [OBS Studio](https://obsproject.com) (free, all systems) or [Cap](https://cap.so) (open source) |

## 3. Write the plan

```json
{
 "name": "book a call", "url": "https://example.com", "viewport": [1280, 720], "scale": 2,
 "hide": [".chat-widget"], "mask": ["phone", "email"], "names": {"Real Person": "Sample Guest"},
 "steps": [
  {"do": "point", "on": "#calendar", "say": "Only free days are shown"},
  {"do": "click", "on": "#day-11", "focus": "main", "zoom": 1.35},
  {"do": "type", "on": "#name", "text": "Theo Lind", "say": "Add a name"},
  {"do": "shot", "name": "ready", "parts": [{"on": "#form", "title": "One field", "text": "A name is all it takes."}]}
 ]
}
```

- Steps: `click`, `type`, `point`, `scroll`, `key`, `goto`, `wait`, `shot`. Set `"record": false` for screenshots only.
- `say` becomes the caption, `focus` and `zoom` tell the camera where to go. The pointer is saved separately, so it can be drawn large and smooth later.
- `parts` saves where each piece sits in the picture. The [screenshot styles](../screenshot-styles/SKILL.md) use it to explain the screen.
- For a phone layout use `"viewport": [390, 844]` and `"scale": 3`.
- A working example is in [examples/slotted](examples/slotted).

## 4. Make it worth filming

- Record at double size: 1280 x 720 at scale 2 gives a 2560 x 1440 file, so the camera can move close and stay sharp.
- Use a test account with believable, made-up data. No empty tables, "test 123" or yesterday's errors.
- One task from start to result. Not a tour of the menu.
- Leave a still second before the first action and after the last.
- Close notifications, bookmarks, chat bubbles and cookie banners.
- Take three stills as well: the start, the best moment and the result.

## 5. Keep people safe

- The recorder refuses every request that would save or send. Turn that off for one job only with `allowSaving` or `allowSending`, and only when the person says yes.
- Never type a password. Sign-ins stay in the person's home folder, never in the project.
- `mask` hides phone numbers, emails or all numbers. `names` swaps real names. Chats with real customers need this every time.
- `window` films only the window you name, even when something covers it. It does not hide private text inside that window, so open a test chat first.
- Look at the first, middle and last frame before you use a recording. Search them for names, numbers and addresses.

## Next

[promo-video](../promo-video/SKILL.md) turns recordings into a finished promo. [screenshot-styles](../screenshot-styles/SKILL.md) turns screenshots into designed posts and short clips.

Tested on Windows 11. The `window` command uses a Windows-only recorder. The rest should work on Mac and Linux but has not been tried there.
