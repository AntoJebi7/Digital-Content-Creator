# UI motion: real interfaces that are used

For films in which somebody uses a product: a form is filled in, a card is dragged, a list opens a page. You describe screens as states. The engine works out every movement between them, moves the pointer like a hand and checks that each click hits something.

| You want | Use |
|---|---|
| One shape that becomes everything, light, depth, fast | [sleek-ui](sleek-ui.md) |
| Buttons, forms, menus, charts and pages that behave like a real product | this page |
| The user's own app from a screenshot | [screen-rebuild](../../screen-rebuild/SKILL.md) for the exact look, this engine for what happens on it |
| A known app such as a chat or a map | [app-screens](../../app-screens/SKILL.md) |

## First: what kind of film

1. **A real product.** Show only what it can do. Use its layout, words, colours and icons. Never invent a function. If a step is shortened, such as a wait, keep the order true.
2. **An idea or a product that does not exist yet.** Free design, sample names and sample numbers. Say in the text that goes with it that the screen is a concept.
3. **An advert.** One task from start to result. Three to five actions are enough for ten seconds.

## Start

```bash
cd skills/video-studio/kit/ui
node ui.mjs build ../../../promo-video/examples/ui-motion/form.js form.html --size 1080x1350
node ui.mjs check form.html
node ../render.mjs form.html --stills 1,3,6 --outdir stills      # look at them before the film
node ../render.mjs form.html form.mp4                            # with --for reels when it is a Reel
```

A film is a view and a list of steps:

```js
UI.run({ state: { sent: '' }, view: (s, L) => {
  const c = UI.parts(L, { accent: [31, 92, 214] });
  return c.page(c.button({ key: 'send', label: 'Send', done: 'Sent', state: s.sent }, s));
} }, (f) => {
  f.wait(.5).click('send', (s) => { s.sent = 'busy'; }).wait(.9).set((s) => { s.sent = 'done'; }).end(1.2);
});
```

**The one rule:** give everything that matters a `key`. A part with the same key on the next screen travels there, changes its size, its colour and its words. A part without a partner fades in or out. This gives shared pictures between pages, lists that close up, panels that change places and layouts that rebuild themselves, with no extra work.

## Steps

| Step | What it does |
|---|---|
| `wait(s)`, `end(s)` | A pause. Give words time to be read |
| `set(change)` | Something happens by itself: loading ends, data arrives |
| `hover(key, s)` | The pointer goes there and stays |
| `click(key, change)` | Goes there, presses, the change follows |
| `type(key, words, { change })` | Types at an uneven human pace. `change` runs with each letter, for suggestions |
| `press('Enter', change, { focus })` | A key. `focus` moves the ring as Tab does |
| `select(key)` | Marks the text in a field |
| `drag(key, to, { over, drop })` | Picks up, carries, `over` opens a gap, `drop` puts it down |
| `swipe(key, dx, change)` | A finger. Needs `touch: true` |
| `scroll(name, px)` | Moves `s.scroll[name]`, which the view uses. It is kept when you come back |
| `look(key, zoom)` | The camera goes closer |
| `play(sound)` | A sound from the kit. Clicks and keys sound by themselves |

`UI.run` also takes `zone` (`reels`, `stories`, `shorts`, `tiktok` or `none`), `pace` (1 is normal), `silent` and `ground`.

## Parts that are ready

`button` (rest, pointer over it, pressed, focus, locked, busy, done, failed), `field` (hint, focus, mark, wrong, right), `select`, `menu`, `toggle`, `check`, `tabs`, `fold`, `modal`, `drawer`, `toast`, `tip`, `keycap`, `bone` for loading, `stat`, `lines`, `donut`, `bars`, `track` for a plan over time, `card`, `text`, `icon`, `row`, `col`. All take their colours, corners and sizes from the tokens in `UI.parts(L, { accent, ink, ground, page, good, bad, font, radius, scale })`. Change the tokens and the whole film changes. An accent that is too light for white words is darkened a little. A very light one gets dark words.

`fit: 'off'` on a part tells the renderer that it may be cut, such as the next card of a carousel or a long list. `data-roll` makes numbers count. Two shapes from `UI.outline(path)` turn into each other. Colours, shadows and gradients of the same build blend.

## Nine films to copy from

In [examples/ui-motion](../examples/ui-motion): `form` (wrong address, menu, switch, loading, done), `board` (drag and drop, tip, question, message), `dashboard` (lines, ring, period, filter, panels change places), `help` (suggestions, arrow key, answers unfold, marked text), `swipe` (finger, cards, sheet from below), `launch` (locked button, failed try, plan, bars, shape into shape). Across several screens: `shop` (a picture travels from list to page to basket and back, the list keeps its place), `nested` (three levels, a path, another tab and back), `resize` (phone, tablet, laptop).

## A page rebuilt from a screenshot

A page made with [screen-rebuild](../../screen-rebuild/SKILL.md) works as a view: return its style and its `#screen` box. Every `data-part` counts as a `key`, so the pointer can go to it. Change its words or classes from the state. Build with `--face Name=file.woff2` for each font of the page and check with `--real`, which accepts the product's own pale colours. Tried with one rebuilt page and one pointer movement.

## Every size is its own layout

`L.kind` is `tall`, `square` or `wide`. The view decides what stands where. In films taller than 4:5 the screen is laid out inside the part that no app covers, while the ground, shades and sheets fill the whole picture. For a website or an app store film without buttons on top, set `zone: 'none'`.

## Movement

- 0.2 to 0.24 s for small things, 0.35 to 0.5 s for panels, 0.6 s for a change of page.
- Old words leave before new words come. The engine does this. Do not hurry it with a very short `dur`.
- One thing at a time. A click, then its result, then a pause.
- 0.7 s after a result that must be seen. Longer for a sentence.
- `spring` only for small happy moments, such as a heart.
- `--calm` makes a version without travel, for people who get dizzy from movement.

## What the check looks at

The pointer is on its target, the target is there, large enough, not covered and not cut off. Each action changes something. Two clicks are not too close. Words are readable on their ground (4.5 to 1, large ones 3 to 1), not cut, not on other words and not under their own box. Nothing jumps. No font is missing. The same second always gives the same picture.

`--save shots` keeps a picture of every state. After a change, `--against shots` names each state that looks different. `node ui.mjs test` proves the check itself with films that have one fault each.

**It cannot tell** if the story makes sense, if the pause is long enough for a slow reader or if the screen looks like the real product. Look at the stills, then watch the film once with sound.

## Speed and limits

Measured on a laptop with 12 threads, without the graphics card, two films at once: a film of 10 seconds at 30 pictures a second took 11 to 21 seconds to render, between 1080 x 1080 and 1920 x 1080. The check takes one to two seconds.

Tried only in Chrome. Real video inside a screen, masks that change and web pages with their own running scripts were not tried. Rebuild those as parts. Otherwise put them in with [promo-video](../SKILL.md) as recordings.
