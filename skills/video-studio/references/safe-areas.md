# Nothing cut off: fit and safe areas

Every video, poster, post, carousel and advert is measured before anyone sees it. The check runs by itself at the end of [render.mjs](../kit/render.mjs) and in [social-design](../../social-design/SKILL.md). For any other design page run [fit-page.mjs](../kit/fit-page.mjs).

```bash
node kit/render.mjs film.html --fit                        # a film, every half second
node kit/fit-page.mjs poster.html 1080x1350                # one picture
node kit/fit-page.mjs carousel.html 4320x1350 --slides 4   # a carousel
node kit/fit-page.mjs story.html 1080x1920 --for stories   # one app only
```

## What it finds

| Message | Fix |
|---|---|
| cut by the edge | Shorten the words, make them smaller or move them in |
| cut by its box | Let the box grow. Never hide the rest |
| text on text | Give each line its own place |
| too close to the edge | Keep at least 2.6% of the shorter side free. 5% looks better |
| cut between two slides | Move the words fully onto one slide. Pictures may cross |
| under the app buttons | Move into the safe area below |
| under the time label | Keep the bottom right corner of a thumbnail free |
| picture stretched, missing or too small | Use `object-fit: cover`, check the file or get a larger one |
| BLANK, an empty moment | Let the next thing arrive before the last one has left. Films only. `--no-blank` when it is wanted |

Something cut on purpose, such as a giant word running off the page, gets `data-fit="off"`. The check reads text and pictures. It cannot judge whether a face or a product is cropped badly, so always look at the stills too. A flat PNG from an image tool cannot be measured: look at it at full size and at phone size.

## Safe areas in a 1080 x 1920 video

| App | Top | Bottom | Left | Right | Source |
|---|---|---|---|---|---|
| Instagram and Facebook Reels | 14% (269) | 35% (672) | 6% (65) | 6% (65) | [Meta ads guide](https://www.facebook.com/business/ads-guide/update/video/instagram-reels) |
| Stories | 14% (269) | 20% (384) | 6% (65) | 6% (65) | [Meta](https://www.facebook.com/fb-answers/instagram-story-ad-safe-zone/) for top and bottom. Sides follow Reels |
| YouTube Shorts | 288 | 672 | 48 | 192 | [Google, PDF](https://services.google.com/fh/files/misc/universalsafezones-youtube.pdf) |
| TikTok | 240 | 660 | 120 | 120, and 300 from 840 down | TikTok's in-feed template, as measured by [Novoads](https://novoads.ai/en/blog/tiktok-safe-zone) |
| **All four** | 288 | 672 | 120 | 192, and 300 from 840 down | The strictest of the above |

Checked on December 22, 2026. The numbers are for adverts, which cover the most. Ordinary posts are covered less, so these are safe for both. A longer caption covers more on TikTok. Tall videos are checked against all four unless `--for` names one. `feeds` means Reels, Stories and Shorts together. The white promo films use `feeds` and lay the whole film out inside it, because TikTok's button column would make everything smaller. For TikTok render once more with `--for tiktok`.

Only words, logos, prices, buttons and faces must stay inside. Backgrounds and the lower part of a phone may run under the buttons.

## Other places that crop

- **Instagram profile grid:** covers are shown 3:4. Keep the title of a Reel cover inside the middle 1080 x 1440.
- **YouTube thumbnail:** the length sits in the bottom right corner. Our check keeps 13% of the width and height free. That is our own margin, not a published number.
- **Square and 4:5 versions:** lay them out again. Never crop the tall one.
- **Print:** keep words 5 mm inside the cut line and let backgrounds run 3 mm past it. Ask the printer for their own numbers.
- **Phone screens inside a design:** the status bar, camera hole and home bar stay clear, as on a real phone.
