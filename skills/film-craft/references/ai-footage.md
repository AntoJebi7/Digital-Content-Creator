# AI pictures and AI footage

Optional. Every hosted video model needs an account, so no step in this repo depends on one. Offer it only when the user already has access. Checked on December 23, 2026.

## Choose the route for each shot

| The shot shows | Use |
|---|---|
| A real app, screen, price, chart, map, logo or an exact word | Code |
| The product being sold | A real photo or recording. A generated product that looks better than the real one misleads |
| Customers, staff, results, reviews, before and after | Real people who agreed or leave it out. A made-up person praising a product is a false review |
| A real place, an event or news | Real footage |
| Hands with small objects, sport, liquids, crowds | Real footage. This is where generation fails most |
| Mood, weather, texture | Code or free footage. AI only if neither exists |
| Something that cannot exist | Drawn animation first, AI second |

If a shot would need more than two repairs, change the shot.

**On your own computer without an account:** Wan 2.1 1.3B (Apache 2.0) downloads freely and officially needs about 8 GB of graphics memory. Smaller builds run through [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp). Not tested here. HunyuanVideo and MiniMax H3 leave out whole countries in their licences, so do not use them for work that is published worldwide.

## Prompts

Our own templates. Not tested with paid credits. One subject, one action, one camera move, one light. Never put real words, logos, prices or screens in the prompt: add them in code. No names of living artists, films or brands.

**One shot from text**

```text
Single continuous shot, no cuts. [Shot size and angle] of [subject: age, build, clothes, one mark].
[Subject] [one visible action], then [small finishing action].
Place: [location, time of day, two real details].
Camera: [locked / slow push-in / track beside], ending on [final framing].
Light: [one source, direction, warm or cool]. Look: [medium, three colours, grain or clean].
Sound: [ambience], [one action sound]. No dialogue, no music, no subtitles.
```

**A still that starts to move** (describe only the movement)

```text
The subject [one movement]. [Hair, cloth, steam or water] [reaction].
The camera [one move] and stops. Everything else stays still.
```

**A product kept true**

```text
Image 1 is the product: keep its shape, label, colours and proportions exactly.
The product stays still on [surface]. Only the light moves: a soft highlight travels left to right.
Locked camera, close-up. Plain [colour] background. No hands, no extra objects, no added text.
```

**The same person in every shot**

```text
Image 1 is ANNA: [a fixed description of 15 words, copied word for word in every shot].
Image 2 is the room. Shot [N] of [total]. ANNA [one action].
Light as in Image 2: window on the left. She faces [left/right] of frame.
```

**From one picture to another**

```text
Start on Image 1, finish on Image 2. The change happens through [one cause].
The movement is even and settles in the last half second. No new objects appear.
```

**Repair**

```text
[Change one thing]. Keep everything else the same.
```

## Keep it consistent

1. One look sheet: five colour codes, the direction of light, the feel of the lens, the grain and three things that never appear.
2. Stills first, approved: the face from the front, from three quarters and from the side, the whole body, the product from a real photo and the empty place.
3. Order the shots by place and light. Make the hardest one first.
4. The approved still is the first frame. To join two shots use the last good frame of the first. Two joins at most.
5. Grade everything to one frame at the end and add the same grain.
6. Per shot three drafts at the smallest size and two finals at most. Stop when 60% of the credits are gone and less than half the shots are approved.

## Find the mistakes

AI reviewers miss most of these. In one test the best model named the exact fault less than 10% of the time and people 80% ([study](https://arxiv.org/html/2605.18984v1)). So never write "no AI faults". Write "none found by these checks" and have a person watch once at normal speed, once without sound and once at quarter speed.

| Look at | Sign |
|---|---|
| Hands | Extra, joined or missing fingers. The grip goes through the object |
| Face | Changes after a turn. Teeth or ears move |
| Eyes | They look past the person or product |
| Lips | Not closed on m, b and p |
| Words and logo | Nearly right letters |
| Physics | Feet slide, things float, liquid comes from nowhere |
| Objects | Their number changes |
| Light | A shadow jumps, a reflection is wrong |
| Between shots | Clothes, colour or side of the frame change |
