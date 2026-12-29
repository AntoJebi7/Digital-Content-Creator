---
name: film-craft
description: Plans and checks any film of any length and shape so viewers understand it the first time - understanding the project, a purpose for every shot, hooks, pace and reading time, 27 editing styles, captions in many languages, transitions chosen by meaning, how things move, 99 motion graphics effects, prompts, AI labels, rights, a test with viewers and a gate before posting. Use together with the skill that builds the film, when a video feels too fast, too slow, generic or confusing, when the user asks for a better hook, captions, transitions or editing style, and before any film is shown or posted.
---

# Film craft

Before any job read the shared rules in [CLAUDE.md](../../CLAUDE.md). Another skill builds the film. This one makes sure it is worth watching.

**Is the wish unclear or did the user name a program such as After Effects?** Go through [creative-director](../creative-director/SKILL.md) first. It decides direction, strength and tools, so nobody has to know the terms.

The three that matter most: the hook, the story and the sound.

## Steps

1. **Understand.** Fill the sheet in [purpose.md](references/purpose.md) from the real site, store page, reviews and product. No style before that.
2. **Idea.** Twelve ideas, one survives. It must break when a rival's name is put on it.
3. **Hook.** Write 8 to 12, build the best three as real clips and compare them without sound. See [hooks.md](references/hooks.md).
4. **Shots.** Each one gets a purpose line. If removing it loses nothing, remove it.
5. **Style and pace.** One card from [editing-styles.md](references/editing-styles.md). Then plan the time with [pace.md](references/pace.md) and check the plan before rendering:

   ```bash
   python scripts/check_pace.py examples/pace-good.json
   ```

6. **Movement and effects.** Weight, curve and length for each thing in [motion.md](references/motion.md). An effect only with a cause in the scene, from [effects.md](references/effects.md).
7. **Joins.** A plain cut unless something changes. Choose by meaning in [transitions.md](references/transitions.md).
8. **Captions.** Size, place, timing and languages in [captions.md](references/captions.md).
9. **Sound.** [sound-and-assets](../sound-and-assets/SKILL.md): choose the music before the pictures.
10. **Stills, then the film.** A new session or another agent judges them with the table in [purpose.md](references/purpose.md#6-judge-it).
11. **Finished file.**

    ```bash
    python scripts/check_film.py film.mp4               # stray frames, flashes, stillness, silence, loudness
    python scripts/gate.py new film.mp4 gate.json       # what is still open before posting
    python scripts/check_words.py with.png without.png  # do the words stand out from the picture behind them
    ```

    [publish.md](references/publish.md) explains each line, the AI labels, the rights and the test with two or three people.

The scripts measure. They do not know whether a film is good. Say that to the user and ask them to watch and listen.

## What to open

| The user says | Open |
|---|---|
| "Too fast", "I could not read it", "boring", "too long" | [pace.md](references/pace.md) |
| "It looks generic", "Why is this here?" | [purpose.md](references/purpose.md) |
| "Nobody keeps watching" | [hooks.md](references/hooks.md), then [pace.md](references/pace.md) |
| "Make it like a trailer, a vlog, an explainer" | [editing-styles.md](references/editing-styles.md) |
| "The captions are too big, too low, wrong language" | [captions.md](references/captions.md) |
| "Make it like this reel", "person flash", "pixel wipe" | [edit-recipes.md](../shot-moves/references/edit-recipes.md) |
| "The changes feel cheap" | [transitions.md](references/transitions.md) |
| "It moves like a machine", "jumpy", "stiff" | [motion.md](references/motion.md), then `scripts/check_motion.py` |
| "More effects", "motion graphics", "3D" | [effects.md](references/effects.md) |
| "Use AI video" | [ai-footage.md](references/ai-footage.md) |
| "Can I post this?" | [publish.md](references/publish.md) |
| "Something looks or sounds wrong" | [fault-finder.md](references/fault-finder.md) |
| "Shorten the pauses", "cut my talking video", "repair this AI clip" | [cutting-recipes.md](references/cutting-recipes.md) |
| "Effects for my talking video", "a wall behind me", "several versions to test" | [talking-head-effects.md](references/talking-head-effects.md), `scripts/behind.py` |
| "Like an old map", "like stained glass", any look by name | [look-atlas.md](references/look-atlas.md), 86 looks |
| "Words behind me", "a story from my voice", "I want an After Effects file" | [word-led-films.md](references/word-led-films.md), `scripts/behind.py` |
| "Put it on a phone or laptop", "change the brand colour" | [picture-recipes.md](references/picture-recipes.md), `scripts/picture.py` |
| "Make me a showreel", "best of my work", "first post for my page" | [showreel.md](references/showreel.md): flat, large words lead, films live inside them, with a real intro and outro |
| "A fresh opening, list, counter or ending" | [motion-recipes.md](references/motion-recipes.md) |
| "Show me a guide for this kind of video" | [etheron-guides.md](references/etheron-guides.md), 205 links |
| "Give me the prompts" | [prompts.md](references/prompts.md) |

The scripts need Python 3.10 or newer. `check_film.py` and `gate.py` also need FFmpeg and `pip install numpy`, `check_words.py` needs `pip install numpy pillow`. No account and no key.
