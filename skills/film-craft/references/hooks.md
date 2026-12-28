# Hooks: the first seconds

Checked on December 23, 2026. "Exactly three seconds" is a planning habit, not a law. TikTok asks for the proposition within 3 seconds and YouTube's own intro measure looks at 30. The well-known "71% decide in three seconds" has no source we could find, so do not quote it. The tables are our own craft rules.

| By | The viewer has |
|---|---|
| First frame | A complete picture with one clear subject. No black, no lonely logo, no half-built words |
| 1 s | A change that matters: a movement, a word or a sound |
| 2 to 3 s | The topic and a reason to stay |
| 5 s | Who it is for and what comes next, also without sound |
| 10 to 15 s | The first real proof, in films of one to five minutes |
| 30 s | The promise of the title confirmed, in long films |

## How to write one

1. List ten true facts, five visible actions, three real sounds and the moment of the payoff.
2. Write 8 to 12 hooks from at least five types below. For each: the line, the first frame, the first movement, the sound, when it pays off and the source of the fact.
3. Drop any hook that is not true, does not pay off or means nothing without sound.
4. Score the rest from 0 to 5: only this subject (3 times), understood in two seconds (3), makes the next beat needed (3), a picture without words (2), fresh (2), fits the brand (1), can be made well (1). If a rival could use it, the first score is 1 at most.
5. Make the best three as real three second clips from different types. Compare them first without sound.

A score is an opinion, not a forecast. When the opening is tested with real viewers, look at what happens at ten seconds as well. A hook that wins three seconds and loses ten is bait.

## Types

The lines are examples. Write your own from the project's facts.

| Type | Suits | Example | First frame | Fails when |
|---|---|---|---|---|
| Result first | Food, craft, app, renovation | "This took one tray and ten minutes." | The finished thing, large | What follows is about something else |
| Live demonstration | App, tool | "Watch the total when I move this." | A finger already on the control | The setup takes five seconds |
| Before and after | Property, software | "Same room. One wall gone." | Both with the same framing | The light or the lens differs |
| Exact question | Lesson, business | "Why does the second coat always peel?" | The peeling, close | The answer is "it depends" |
| Contradiction | Explainer | "The slower queue is the faster one." | Both queues | It is only wordplay |
| Common mistake | Lesson | "You are salting this too early." | A hand about to do it | It shames the viewer |
| Exact number | Business, property | "41 minutes. For one invoice." | The number with its object | It is rounded or invented |
| Unfinished action | Sport, craft | "If this joint slips, we start again." | The moment before contact | The outcome is held back to the end |
| Start in the middle | Documentary | "By now the water was at the door." | The peak | The viewer is lost for ten seconds |
| Open question | Long film | "One of these three is fake." | All three | It is never answered |
| Strange object | Food, science | "This is a lemon." | Extreme close-up | It is only blurry |
| Scale | Property, engineering | "That dot is a person." | Wide, a tiny figure | Nothing shows the size |
| Through their eyes | Travel, work | "Your first morning on the night shift." | Hands at eye level | "POV" is written on ordinary footage |
| By situation | Advert | "For anyone who still copies orders by hand." | That task | "Attention everyone" |
| Real line | Customer story | "I honestly wanted to cancel it." | The speaker mid-sentence | The meaning is twisted |
| Test | Product, science | "Ten drops from this height." | The object up there | The bad results are left out |
| Comparison | Buying advice | "Cheap knife. Good knife. Same tomato." | Both, same scale | The test is unfair |
| Myth check | Lesson, health | "Searing does not seal it." | The juice on the plate | Nobody believed the myth |
| Limit | Craft, sport | "Three minutes until it sets." | Material and a real clock | The timer is fake |
| Confession | Founder | "We built the wrong thing for a year." | The wrong thing | It is hidden praise |
| Stakes | Documentary, safety | "This valve holds back the whole lake." | The valve | Fear without use |
| Unexpected use | App, tool | "We measured the garden with a phone." | The odd use | It is a trick |
| Broken rule | Design | "Every line here is crooked." | The crooked thing | It is random |
| Two things, one shape | Brand, music | no words | Both shapes meet | It is only clever |
| Sound first | Music, food | no words | A quiet picture whose sound does not fit | Viewers without sound get nothing |
| Sudden stillness | Fast feeds, luxury | "Look at this for two seconds." | One object, only the light moves | It looks frozen |
| Words as the picture | Opinion, sale | "Page 9 is the problem." | Three to six huge words | It is a paragraph |
| The screen acts | App | "It answered before I finished." | The real screen, close | The screen is invented |
| Route | Property, travel | "Eleven doors to the station." | The way from above | The map is decoration |
| One of a list | Lesson, food | "Number two ruined my first batch." | Item two | It comes a minute later |
| Best moment, then title | Long film | 5 to 15 s of the best scene | The strongest shot | It gives the ending away |
| Plain promise | How-to, support | "Reset the meter in two steps." | Meter and hand | There is a third step |

**Worn out:** "Stop scrolling", "Nobody is talking about this", "Wait for it", "This changed everything", greetings, "In today's video", a shocked face, a red arrow at nothing, a riser before every sentence.

## By job, length and shape

- **Advert:** result, demonstration, situation or test. The product is visible by 3 s.
- **App:** demonstration or the screen acts. One control, close. Not a phone turning in empty space.
- **Explainer and lesson:** question, contradiction, mistake or myth. Not the history first.
- **Business software:** exact number, situation or plain promise. Name the task and its cost.
- **Property:** scale, before and after or route. The best room, not the front door.
- **Long film:** best moment or question. No channel intro and no request to subscribe.
- **Length:** 6 s is hook and product in one shot. 30 s allows 2 to 3 s, 90 s allows 3 to 5 and ten minutes allows 5 to 15.
- **Shape:** in 9:16 one subject fills 45 to 70% of the width. In 16:9 the subject sits on one third and the words on the other. Lay it out again, never crop.
- **Again inside long films:** at each real turn close one question, show a new problem and open the next. Never keep more than two open.

## Check the opening

```bash
ffmpeg -i film.mp4 -t 3 -vf "fps=4,scale=270:-2,tile=12x1" -frames:v 1 -update 1 hook-strip.png
```

Look at the strip without knowing the script. Can you say what it is about and why to stay? The first headline is whole on the first frame, no more than seven words are visible in the first two seconds, a speaker starts within half a second and something moves in the first second.

Sources: [TikTok's advice](https://ads.tiktok.com/help/article/creative-best-practices?lang=en), [YouTube's intro measure](https://support.google.com/youtube/answer/9314415?hl=en), [hook scoring in social-media-skills, MIT](https://github.com/social-media-skills/skills/blob/HEAD/skills/hook-writer/references/scoring.md), [how fast hooks wear out](https://virlo.ai/blog/hook-inflation-why-the-most-copied-hooks-stop-working).

## Learn from others without copying

After Michael Ly's [competitor research guide](https://milleemd.com/guides/competitor-research-skill/), not run here. A post is a success when it beats **that account's own median** of the last four weeks, not when its number is large. Compare reels with reels and carousels with carousels, use one kind of count throughout and take at most two posts per account. For each winner note the spoken hook, the words on screen, the format and the ending. Look at seconds 0, 1, 2 and 3 side by side, because the cover hides the hook. Take the structure, never the words or pictures. Collecting posts by a paid service needs the user's yes first.
