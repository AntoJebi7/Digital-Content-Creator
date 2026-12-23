# Pace: understood on the first watch

For any length and any shape. Checked on December 23, 2026. **Proven** means a standard or a study stands behind the number. **Ours** means a starting value that seems to work. Change ours when a real viewer disagrees.

"Too fast" nearly always means "I could not read it or find it in time". "Too slow" nearly always means "nothing new came" or "you told me twice". One film can be both. So never change the speed of the whole film. Move time from the slow places to the fast ones.

## Rules

1. A line stays still for half a second plus 0.3 seconds a word. If it does not fit, cut words. Reading speed is proven ([BBC](https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/), [Netflix](https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-Timed-Text-Style-Guide)). The half second is ours.
2. One new thing to look at, at a time.
3. Something moves with meaning every 2 to 3 seconds. A new idea gets 4 seconds or more. Ours.
4. After a cut the eye needs about a third of a second to find the subject ([study](https://pmc.ncbi.nlm.nih.gov/articles/PMC4659561/)). Put nothing important there.
5. Show a thing within half a second of naming it. Showing and saying together is proven to help. The half second is ours.
6. Rest for half a second after each idea.
7. Text is at least 4.4% of the frame's width when a phone may show it: 48 px at 1080 wide, 84 px at 1920. Ours, from viewing distance.
8. Choose the hold first, then round up to the next beat. Never shorten a hold to hit a beat.
9. No more than three flashes in any second ([WCAG](https://www.w3.org/TR/WCAG22/)).
10. Keep words still while they are read. The background or the product may move gently.

More cuts do not make a film feel shorter. In one study of 1,200 short videos interest peaked near 12 shots a minute and the overloaded group had 24 ([study](https://arxiv.org/abs/2604.19995)). That shows a link, not a cause.

## Check it before the render

```bash
python scripts/check_pace.py timeline.json
```

Write the plan as a timeline first, or let the film's own code print it. [pace-good.json](../examples/pace-good.json) and [pace-bad.json](../examples/pace-bad.json) show the form. The check plays a viewer who takes in one thing at a time and reports by second what is missed and where they wait. A pause that is meant gets `"hold": "reason"`.

It cannot feel boredom, humour or suspense. One person who knows nothing about the film watches it once, without a pause. Then ask: what is it, who is it for, what do you do next, where did you wait and where did you miss something?

## What people say and what to do

| They say | Likely cause | Fix |
|---|---|---|
| Too fast, I could not read it | The line is shorter than its reading time | Cut words, then hold longer |
| Too fast, but every line is long enough | Two things at once, or words during a camera move | One after the other. Let the camera settle |
| I do not know what it does | Too many ideas and no main one | Drop ideas. The main one gets the most time |
| I cannot follow it | The eye jumps across the frame at each cut, or the zoom goes in and out | Keep the subject in the same place across a cut. Stay close until the result shows |
| Too much | No rest and everything moves | A short stop after each idea. One thing moves at a time |
| The diagram went away | It left while the voice still spoke about it | Keep it and build on it |
| Too slow, it drags | Nothing new | Take the beat out. Extra cuts do not help |
| Slow and choppy | Many cuts and little news | Fewer cuts, shorter moves, real holds |
| I got it already | The same point twice | Say it once and show it once |
| Boring | Every shot has the same size and length | Vary both. Bring a question or a change earlier |
| The intro is long | The first useful thing comes late | Start with the result |
| The voice is slow or rushed | Words a minute or no pauses | Rewrite. Never stretch the sound |
| It feels off | Cuts land near the beat but not on it | Snap to the beat, or clearly leave it |
| It makes me dizzy | Flashes, long fast pans, spins | A plain cut, or a smaller moving area |
| It ended before I got it | The last card is short | Its reading time plus one second |

When a note is unclear ask two things: at which second, and did you miss something or were you waiting?

## By length

Ours, built from reading and speaking speed. Words are the most a voice can say with room to breathe.

| Length | Ideas | Scenes | Words, most | Hook by | Subject clear by | Ending | Rests |
|---|---|---|---|---|---|---|---|
| 6 s | 1 | 2 to 3 | 14 | 0.5 s | 2 s | last 1.5 s | none |
| 15 s | 1 and a proof | 4 to 7 | 36 | 1 s | 3 s | last 2.5 s | 1 |
| 30 s | 2 to 3 | 7 to 12 | 72 | 2 s | 5 s | last 3 to 4 s | 2 |
| 60 s | 3 to 4 | 12 to 22 | 145 | 2 s | 6 s | last 4 to 5 s | 3 to 4 |
| 90 s | 4 to 5 | 16 to 30 | 215 | 3 s | 8 s | last 5 s | one per idea |
| 2 to 3 min | 5 to 7 | 25 to 45 | 410 | 5 s | 12 s | last 6 to 8 s | every 20 to 30 s |
| 5 to 10 min | 3 to 5 chapters | 60 to 120 | 1,360 | 10 s | 30 s | after the main payoff and at the end | every minute |
| 20 min | 5 to 7 chapters | 120 to 240 | 2,700 | 15 s | 30 s | soft early, full at the end | every 60 to 90 s |
| 60 min | 8 to 12 chapters | varies | 7,600 | 20 s, best moment first | 60 s | after a strong chapter and at the end | every 2 min |

- **6 to 15 s:** result, one proof, name. No logo intro.
- **30 to 90 s:** hook, problem, turn, proofs, peak at 70 to 80%, ending. The main feature gets the longest hold.
- **2 to 3 min:** promise, the whole in one picture, steps, recap, next step. Each step is named, done, shown and rested on.
- **Over 5 min:** chapters under six minutes, each with its own question and answer. Change place, speaker, kind of picture or energy at every chapter.

## By shape

Lay it out again for each shape and never crop. Keep the timeline and the script. Two things side by side in a wide film become one after the other in a tall one, which takes more time, so run the check again.

| Shape | Letters a line | Lines | Shots | Camera, most | Extra time |
|---|---|---|---|---|---|
| 9:16 | 25 | 3 | Close. The subject fills 60 to 80% of the width | 40% of the width a second | none |
| 4:5 and 1:1 | 28 | 2 to 3 | Close, centred | 40% | none |
| 16:9 | 37 | 2 | Medium, close-ups for screens | 30% | 10% when two areas matter |
| 21:9 | 37, in the middle half | 1 | One subject and space | 20% | 20% |

The camera values are for 60 frames a second. At 30 stay under 18% and at 24 under 14%, or it stutters, see [motion.md](motion.md).

A wide film on an upright phone shows its words at about half the size. If phones are possible, use the 4.4% rule or make a tall version.

## By viewer

Start from someone who sees it for the first time without sound. The check knows these: expert 0.85, first 1, second language 1.3, older 1.4, children 1.5 times the time. Slow a voice with pauses between ideas, not by stretching words.
