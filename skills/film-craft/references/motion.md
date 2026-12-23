# Motion: how things move

Checked on December 23, 2026. Lines with a link are measured or published by others. All other numbers are our own starting values.

**One question first:** what does this movement tell the viewer? If the meaning stays when the movement is gone, take it out.

## Weight and curve

Timing decides how heavy a thing looks, more than anything else ([Lasseter, 1987](https://www.ics.uci.edu/~fowlkes/class/ics162/exercises/lasseter.pdf)). A slow start and a slow stop make movement easiest to follow ([study](https://cs.au.dk/~elm/pdf/timedistort.pdf)). So choose by meaning, never one curve for everything:

| Meaning | Curve | Use |
|---|---|---|
| Enters | `.2, .3, .1, 1` | Default for things that arrive |
| Enters softly | `.22, .61, .36, 1` | Type, captions |
| Moves, both ends seen | `.45, 0, .25, 1` | Camera, large panels |
| Moves, light | `.3, 0, .1, 1` | Cards, chips |
| Heavy | `.7, 0, .2, 1` | 900 ms or more |
| Leaves | `.5, 0, .9, .4` | Only when it leaves the frame or is covered |
| Settles | `.34, 1.25, .64, 1` | 2% past the goal |
| Playful snap | `.34, 1.56, .64, 1` | 10% past the goal. One small thing |
| Machine, clock, scan | linear | Only where constant speed is the meaning |

Springs, as felt length in seconds and bounce: light `.4, .15`, normal `.7, 0`, heavy `1.1, 0`. Type, logos, screens and the camera never bounce. Colour and opacity never go past their goal.

**Length:** `300 + 600 x root of (distance / frame width)` milliseconds. Light things 0.8 times, heavy 1.4 times, leaving 0.75 times. So a label takes about 435, a card 600 and a whole screen 900.

**Not the values of app design.** An app answers a finger, so it may jump at once and finish in 200 ms. In a film nobody pressed anything and the eye must find the thing first. The first frame covers less than 12% of the way at 60 frames a second. A real tap shown inside a screen keeps its app speed, 200 to 350 ms.

**Frozen tail:** very steep curves crawl under one pixel at the end. Use a softer one or start the next move inside the tail.

## The principles as numbers

| Principle | Start with |
|---|---|
| Prepare | 3 to 8% backwards for 80 to 200 ms, only before a fast move |
| Follow | A label, shadow or tail follows its parent 40 to 120 ms later with its own spring |
| Overlap | The next move starts when the last one is 60 to 80% done |
| Arc | Living and thrown things bow by 5 to 12% of the distance |
| Squash | 1.15 at most, soft things only. Never type, logos or screens |
| Exaggerate | One peak, 1.5 to 2 times larger or faster than anything else |
| Stage | One leader. Helpers start 60 to 150 ms later and travel less than half as far |
| Stand still | 125 to 500 ms before the peak, one second or more after it. A hold is planned, not empty |
| Group | 40 to 80 ms between items, 700 ms in all, the gaps get smaller. More than seven items: two or three groups |

## A scene, step by step

1. What does the viewer know at the end that they did not know before?
2. Draw the last picture, then the first, then the path of the eye with three stops at most.
3. Name the leader, the helpers and the ground. The ground hardly moves.
4. One main direction. The opposite direction only for conflict, comparison or parting.
5. Prepare, go, land, settle, rest. Put the **landing** on the beat, not the start.
6. The most important thing arrives last and stays longest.
7. Nothing but the ground moves while words are read.

Things that move together are seen as one ([study](https://arxiv.org/pdf/1908.00661)). A staged change needs about a full second for each stage ([study](http://vis.berkeley.edu/papers/animated_transitions/2007-AnimatedTransitions-InfoVis.pdf)).

## What movement says

| Movement | Viewers see | Known from |
|---|---|---|
| Fast | Excited, urgent, threatening | [Experiments](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/14331/etd8422_CFeng.pdf), small |
| Slow and curved | Calm, positive | [Experiments](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/9904/ETD4866.pdf), small |
| B moves the moment A touches it | A pushed B | [Many studies](https://www.frontiersin.org/articles/10.3389/fpsyg.2023.1167809/full) |
| The same more than 140 ms later | Two separate events | The same |
| A sudden change of speed or direction without a cause | It is alive | The same |
| Growing towards the viewer | Look here, urgent | [Study](https://link.springer.com/article/10.3758/BF03206486) |

So in a demo the panel answers within 100 ms of the click. "Left to right means progress" and "a push in means importance" are habits of the craft. We found no proof.

## Blur and frame rate

- **Samples for one frame:** pixels moved in that frame x shutter / 360 / the thinnest stroke. At least 8, at most 64. 600 pixels with 10 pixel strokes need 30.
- **Shutter:** 180 degrees normally, 90 for sport and impact, 270 or more for one whip, none for drawings on twos.
- No blur on words that are read or on details of a screen.
- **Fastest clear camera**, as a share of the width in one second: 14% at 24 frames, 18% at 30, 40% at 60. The value for 24 follows the [rule of seven seconds for one width](https://achapiro.github.io/Cha19a/cha19a.pdf). Anything faster is a blurred whip.
- **Drawn look:** characters step twelve times a second with `floor(t * 12) / 12` while camera and sound stay smooth.

## Signs of machine motion

| Sign | Instead |
|---|---|
| Everything fades in and rises 20 pixels | Its nature decides: a line draws, a list builds, a number counts, a panel opens from its button |
| Linked things move in the wrong order | Write down who touches whom and when, before any curve |
| One length, one curve | Three of each, by weight |
| Never a rest or a cut | Phrases with pauses |
| Bounce on headlines and whole screens | None |
| Everything drifts and glows | Stillness around the leader |

**To look like nobody else:** take one physical rule from the subject, such as melting, tearing, stacking, winding or pouring, and let every movement of the film obey it.

## Check it

```bash
node ../video-studio/kit/render.mjs film.html --motion tracks.json --fps 60
python scripts/check_motion.py tracks.json
```

It reads the movement of every element out of the page and names jumps, trembling, constant speed, bounce on words and films in which everything moves alike. It gives warnings, not orders. A canvas film has to answer `window.MOTION(t)` with `{ name: [x, y, size] }`.
