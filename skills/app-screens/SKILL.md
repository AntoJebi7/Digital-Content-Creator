---
name: app-screens
description: Builds accurate moving screens of popular apps, websites and software when the user has no screenshots or recordings, on iPhone, Android, tablet, Windows, Mac or in a browser. Covers WhatsApp with business templates, carousels and Flows, Instagram, Telegram, Messenger, Gmail, ChatGPT, Google Maps, Uber, Spotify, LinkedIn, X, Slack, TikTok, YouTube, Teams, Airbnb, Google Calendar, Threads, Netflix, Notion, Trello, Uber Eats, DoorDash, Facebook, Amazon, Booking.com, PayPal, Discord, Apple Music, Snapchat, Pinterest and Reddit, any website, camera moves for the user's own screenshots or recordings, and business software in old and modern looks such as booking engines, hotel front desk, CRM, billing, point of sale, help desk and stock. Guides for 200 apps. Use when a video needs a chat, post, email, map or any known app or software on screen, or when the user names an app and gives no pictures of it.
---

# App screens

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md): brand, text, sizes, safe areas and checks.

**Is the wish unclear or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

Use this when a video needs a known app and there is no recording of it. For a screenshot of the user's own product use [screen-rebuild](../screen-rebuild/SKILL.md). If the user has a real recording or screenshot, use that instead. The `my-screen` app puts it in a phone or window with zooms and angles: see [camera.md](references/camera.md). For full promo films see [promo-video](../promo-video/SKILL.md) and for still pictures [screenshot-styles](../screenshot-styles/SKILL.md).

A copied screen fails in two ways. It looks slightly wrong, or it behaves wrongly. Check both.

## Steps

1. **Look at the app as it is today.** Apps change every few weeks, so memory and old guides are not enough.
   ```
   node scripts/reference.mjs "WhatsApp"
   ```
   This saves the current version, its date, the official store pictures and a written design guide when there is one. Open every picture. For a website or desktop app, open the real page with [screen-capture](../screen-capture/SKILL.md) and take pictures at the size you need.
2. **Read the rules of that app** in [app-rules.md](references/app-rules.md). They say what happens first, what follows and what never happens.
3. **Write the job file** with the user's own words, names and prices. Start from a file in [examples](examples). When the product is invented or needs drag and drop, forms or several pages, use [ui-motion](../promo-video/references/ui-motion.md).
4. **Draw stills first** and put them beside the store pictures from step 1. Compare the header, spacing, colours, icons, text sizes and bottom bar. Fix what differs.
5. **Render**, then watch the whole film once.
   ```
   node scripts/screen.mjs job.json --stills 1,3,5
   node scripts/screen.mjs job.json --format 9:16
   ```

| Option | What it does |
|---|---|
| `--format 9:16` | Any ratio or exact size up to 4 to 1 |
| `--dark` | The app's dark look: WhatsApp, Telegram, Instagram, Instagram messages, Messenger and ChatGPT. X is dark unless the job says `"dark": false` |
| `--camera` | Moves in while someone types, follows taps and pulls back at the end. The same as `"camera": "auto"` in the job |
| `--bare` | Only the screen, to place inside another film |
| `--stills 1,3` | Pictures at those seconds |

## Apps that are ready

Compared by eye with the store pictures of these versions on 2026-12-22.

| `app` | Version | Needs in `content` |
|---|---|---|
| `whatsapp` | 26.49.75 | `name`, `messages` |
| `telegram` | 13.5.1 | `name`, `messages` |
| `instagram` | 459.1 | `user`, `caption` |
| `instagram-dm` | 459.1 | `name`, `messages` |
| `messenger` | 591.0.0 | `name`, `messages` |
| `gmail` | 6.0.261207 | `name`, `subject`, `text`, `replies` |
| `chatgpt` | 1.2026.342 | `question`, `answer` |
| `google-maps` | 26.50.1 | `place` |
| `uber` | 3.752.10003 | `rides` |
| `spotify` | 9.2.10 | `title`, `about`, `songs` |
| `linkedin` | 9.1.598 | `name`, `role`, `text` |
| `x` | 12.53 | `name`, `handle`, `text` |
| `slack` | 26.12.30 | `channel`, `messages` |
| `tiktok` | 48.3.0 | `user`, `caption` |
| `youtube` | 21.51.1 | `title`, `channel` |
| `microsoft-teams` | 8.22.2 | `chats`, `arrives` |
| `airbnb` | 26.51.1 | `places` |
| `google-calendar` | 26.48.0 | `event` |
| `threads` | 460.0 | `user`, `text`, `poll` |
| `netflix` | 26.10.0 | `title` |
| `notion` | 1.7.361 | `title`, `tasks` |
| `trello` | 2026.25 | `board`, `lists` |
| `uber-eats` | 6.353.10002 | `arrives`, `courier` |
| `doordash` | 8.50.0 | `shop`, `menu` |
| `facebook` | 591.0.0 | `page`, `text` |
| `amazon-shopping` | 27.21.2 | `title`, `brand`, `price` |
| `booking-com` | 72.3 | `place`, `dates`, `stays` |
| `paypal` | 10.11.4 | `amount`, `to` |
| `discord` | 359.1 | `channel`, `messages` |
| `apple-music` | 3.19 | `title`, `artist`, `lyrics` |
| `snapchat` | 14.37.0.55 | `friends` |
| `pinterest` | 14.47 | `title`, `from` |
| `reddit` | 2026.50.0 | `community`, `user`, `title`, `answers` |

| Computer screen | Needs in `content` | Note |
|---|---|---|
| `browser` | `address` | A plain browser window for any website. Put a tall picture of the real page in `photos.main` |
| `slack-desktop` | `workspace`, `channel`, `messages` | **Not** compared with the real computer app yet. Open Slack and compare before client work |
| `whatsapp-web` | `name`, `messages` | **Not** compared with the live site, because it needs a login. Open it and compare before client work |
| `gmail-web` | `mails`, `reply` | **Not** compared with the live site, because it needs a login. Open it and compare before client work |

## iPhone, Android, tablet, Windows, Mac

Ask which one the customers use. Set `"device"` or `"os"` in the job, or add it to the command.

| Screen | How | What changes |
|---|---|---|
| iPhone | Nothing to set | |
| Android | `--device android` | Frame, camera hole, status bar, Roboto, keyboard, back arrow and share icon |
| Tablet | `--device tablet` with `my-screen` | Needs a real picture or recording from a tablet |
| Mac or a website | Nothing to set for computer screens | |
| Windows | `--os windows` | Window buttons on the right |

The app screens were checked against iPhone store pictures. Some apps arrange their Android version differently, such as the place of a button. Compare with the Google Play pictures before client work. Never show a system the product does not run on.

## Nothing cut off

Every render ends with a fit check: words cut by an edge, words on words and, in tall videos, words under the buttons of Reels, Stories, Shorts and TikTok. Fix what it lists. In a tall video the headline and note already sit inside the safe area. `--for reels` checks one app only. Numbers and sources are in [safe-areas.md](../video-studio/references/safe-areas.md).

Known differences: text is set in Inter, because the apps' own fonts are not free to share. Icons are from Lucide and close, not identical. Names such as Instagram are typed, not drawn as the logo.

Messages with `"before": true` are already on screen when the film starts. Give your own pictures in `content.photos`: `main` for the post, or a person's name for their face.

## Camera

Turn on `"camera": "auto"` for every demo. It moves in while someone types, follows taps and ends on the whole screen, in any size. Read [camera.md](references/camera.md) for the three feelings, the angles, choosing each shot and using the person's own screenshots or recording.

## WhatsApp for a business

Templates, buttons, lists, carousels, offers, codes, orders and Flows all run inside `whatsapp`. Read [whatsapp-business.md](references/whatsapp-business.md), then copy one of the 15 `wa-` files in [examples](examples). The script stops if a message breaks a limit that WhatsApp has.

## Business software

Booking engines, hotel front desks, channel rates, sales boards, old and new billing, sales counters, help desks, stock lists, reports, schedules and automations. Read [business-software.md](references/business-software.md). It has the twelve screens, the rules each one keeps and which screen fits 286 well-known products and short names. Add `"look": { "era": "classic" }` for the old look.

These screens are our own designs. For a named product, look at its real screen first.

## An app that is not in the list

1. Run `reference.mjs` for it. `node scripts/reference.mjs --list` shows the 200 apps with a written guide.
2. Pick the closest screen in [kit/apps.js](kit/apps.js), [kit/more.js](kit/more.js), [kit/more-apps.js](kit/more-apps.js) or [kit/chats.js](kit/chats.js) as a base. Chats only need a new colour table.
3. Take colours from the store picture itself, not from the guide. The guide for WhatsApp still had an older green.
4. Add its rules to [app-rules.md](references/app-rules.md), an example file and a line in the table above.

For the user's **own** product, the same idea applies. Ask what each button does and what the product never does, then follow it. Never show a feature that does not exist.

## Rules

- Use made-up names and messages, or ones the user owns. Never copy a real private chat.
- A drawn chat, review, payment or email must not be shown as proof that something happened. Keep the small "Screen recreated for this video" note. If the user turns it off, the story must still be clearly an example.
- Do not suggest that the app's owner made or supports the video.
- The app is the setting. The user's product is the subject.
- Look at store pictures, never publish them. Do not add an app's logo unless its brand page allows it. For film or television use, some owners ask for permission first. Links are in [research.md](references/research.md).
