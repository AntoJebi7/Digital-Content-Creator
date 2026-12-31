# Prompts to work with

Written for this repo. They work in any AI tool. Paste one, add the project's facts and go on to the next. They have not been compared in a test, so improve them when a job shows a weakness. Prompts for AI pictures and footage are in [ai-footage.md](ai-footage.md).

For a realistic film made in Blender there is a set of its own: [blender-realistic-video.md](../../../docs/prompts/blender-realistic-video.md).

**1. Understand**

```text
Study this project before you suggest anything visual. Open the site, store page, documents, reviews and files.
If the product can be used without signing up, use it. Fill the sheet in purpose.md: truth, before and after,
five exact phrases from users, tension, habit, ten ownable things, proof, viewer, limits.
Give each line a link or write "assumed". Never invent a quote or a number.
Three ownable things must be details most visitors miss. Then list only what you could not find.
Ask at most five questions in one message, each with the answer you will use if there is no reply. No style yet.
```

**2. Ideas**

```text
Use only the sheet. Write the one message in 12 words or fewer. Write the film most people would make: it is banned.
Write 12 ideas: three prove it, three transform, three turn it round, three borrow a form.
For each: one sentence, the single still that holds it and the line of the sheet it grows from.
Strike out each idea that fails a test and name the test. Compare the last three in pairs. Choose one.
Say what is weakest about it.
```

**3. Hooks**

```text
List ten true facts, five visible actions, three real sounds and the second of the payoff.
Write 12 hooks from at least five types. For each: the line, the first frame, the first movement, the sound,
when it pays off and the source of the fact. Drop what is untrue, does not pay off or means nothing without sound.
Score the rest. Give me the best three from different types and say who each one would lose.
```

**4. Purpose lines**

```text
Break the idea into shots. For each write: Says, Why this, Feel, Eye, From / to, If removed.
"Why this" names a line of the sheet. "If removed" names what the viewer would no longer understand or feel.
Read the Says lines alone. If they make no argument, fix the order first. Cut or join every shot that loses nothing
and tell me how many you cut.
```

**5. Look**

```text
Take the look from the idea and the project's world. For each choice write "because" and a fact:
ground, light and its source, one material, leading shape, type, camera, sound world.
Make a strip with one colour per scene. Name the colour that is held back and when it appears.
Name one returning object and its three states. Name three things this film will never show.
If a "because" would fit another client, replace the choice.
```

**6. A stronger frame**

```text
Look at this still at full size, at 160 pixels, blurred and in grey. What do you see first, second and third?
Compare that with the Eye line. Make three versions that differ in idea, not in polish: change the scale,
change the viewpoint or the moment, remove half. No added glow, particles, gradients or objects.
Choose the one that says the line fastest. Keeping the original is allowed.
```

**7. Pace**

```text
Write the timeline as JSON for check_pace.py: when each word and picture enters, settles and leaves.
Run the check. Fix it by cutting words first, then by giving time, never by shrinking type.
Then tell me the longest hold, the fastest moment and where the viewer can breathe.
```

**8. A viewer who knows nothing** (new session, sees only the stills or the film)

```text
You know nothing about this project. Do not guess what the maker wanted.
For each picture: what do you see first, what does it tell you, what do you feel, what confuses you?
At the end: what is offered, to whom, and what is the one thing you remember?
Which pictures would you delete first? Which could belong to another company?
```

**9. The critic** (new session, sees the film, the brief and the table, not the maker's reasons)

```text
Review this as work you may reject. First write only observations with times and positions.
Name five details that are visible only in the picture. Then up to five problems, most serious first: what, where,
which line of the table, what the viewer loses and the smallest fix. Name what must not be changed.
Only now give points and quote the evidence. No evidence means 2 or lower. Do not praise effort.
End with one word: rebuild, revise or show.
```
