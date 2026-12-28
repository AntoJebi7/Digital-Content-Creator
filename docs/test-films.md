# Test films from plain wishes

Each film started from one ordinary sentence and went the whole way: idea, build, check, render, sound, looking at the result. Made on one Windows 11 laptop with 12 threads, 16 GB of memory and a GTX 1650 with 4 GB. Written on 28 December 2026.

| The wish | What came out | Result | Limits |
|---|---|---|---|
| "Create a zombie walking along a rainy street." | 60 pictures, 2.5 s, 640x360, about 13 s to render each | Gate: 0 to repair | One figure, seen at a distance |
| "Create a house in the middle of a forest with a car driving to it." | 120 pictures, 5 s, 640x360 | Gate: 0 to repair | Simple trees, a stylised look and not a photo |
| "Make a premium Instagram advertisement for my product." | 11.5 s, 1080x1920, words, music made for it | Both film checks: no fault. Reading time good | Invented lamp, brand and price. No real product was used |
| "Create a cinematic 3D animation on my available hardware." | The three lamp shots, 276 pictures, 1.9 to 2.4 s each | `tune.py` halved the samples: 1.88 times as fast in its test | Shares its scene with the advert. One computer only |
| "Create a professional video using the best available AI tools." | Services, plans and prices were read | **Open.** Nothing generated yet | Video models need a paid plan. The one free picture we asked for did not start because the service was busy |

## What the checks found on the way

- Words touched the lamp in the first and last shot. No script saw it, only the look at the stills did.
- Text left before a new viewer could read it. `check_pace.py` found it on the plan, before the full render.
- Stripes in a dark soft wall. `qa_frames.py` found them. Fine grain removed them.
- Edges without length and book covers in the same place. The gate refused to render until they were repaired.
- A stopped render blocked the next one for 15 minutes. `render_shots.py` now sees that the old program is gone.

## Not tested

The first two films in full size, Mac and Linux, other graphics cards, a real client product, films longer than about 12 seconds in 3D and paid video models.
