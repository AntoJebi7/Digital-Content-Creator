# Video tools: what to use, when, and where it comes from

Checked on 22 December 2026. **We start with what this repo already does.** Open one of these when the job needs something we do not have. Install one only when the user agrees, and read its files first.

## Pick by job

| You need | Start here | If you need more |
|---|---|---|
| A promo from recordings or screenshots | [promo-video](../skills/promo-video/SKILL.md) | [huashu-motion](https://github.com/alchaincyf/huashu-motion), [HyperFrames](https://github.com/heygen-com/hyperframes) |
| Cut real footage and add captions | [video-use](../skills/video-use/SKILL.md) | [ghost-editor](https://github.com/kurbaitaev/ghost-editor) |
| Long video into Shorts | [video-use](../skills/video-use/SKILL.md), one clip at a time | [claude-shorts](https://github.com/AgriciDaniel/claude-shorts) |
| Know what After Effects, Premiere Pro, Resolve and others do, without having them | [software guide](../skills/creative-director/references/software.md) | The program itself, if the user has it |
| AI pictures and video from a connected account | [connected services](../skills/creative-director/references/connected.md) | Higgsfield, Runway, Luma, InVideo |
| Trim, join, resize, convert | FFmpeg directly, `edit.py` in [creative-director](../skills/creative-director/SKILL.md) | [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) |
| Words from speech, with times | The local transcriber in [video-use](../skills/video-use/SKILL.md) | [Whisper](https://github.com/openai/whisper) |
| Moving type, charts, diagrams | [video-studio](../skills/video-studio/SKILL.md), [animate](../skills/animate/SKILL.md) | [motion-skills](https://github.com/iart-ai/motion-skills), [motion-graphics](https://github.com/Barty-Bart/motion-graphics) |
| Real 3D | Tilted screens in [promo-video](../skills/promo-video/SKILL.md) | [threejs-skills](https://github.com/CloudAI-X/threejs-skills) |
| Save a video you own or may use | [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Ask the owner for the original file |

## The 15 repos shared by @aiagently

| # | Repo | Licence | What it is for |
|---|---|---|---|
| 1 | [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Unlicense | Saves online video and sound. Only for your own videos or ones you have permission to use |
| 2 | [Whisper](https://github.com/openai/whisper) | MIT | Turns speech into text on your own computer |
| 3 | [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) by kajisho5 | MIT | 41 ready FFmpeg jobs for Claude Code |
| 4 | [claude-ffmpeg-skill](https://github.com/ychoi-kr/claude-ffmpeg-skill) by ychoi-kr | MIT | Older and smaller. Number 3 covers more |
| 5 | [ghost-editor](https://github.com/kurbaitaev/ghost-editor) by kurbaitaev | MIT | Edits footage from plain instructions |
| 6 | [claude-shorts](https://github.com/AgriciDaniel/claude-shorts) by AgriciDaniel | MIT | Finds the best parts of a long video and cuts them tall. Captions are drawn with Remotion, which has its own licence |
| 7 | [threejs-skills](https://github.com/CloudAI-X/threejs-skills) by CloudAI-X | MIT | Teaches Claude real 3D scenes |
| 8 | threejs-claude-skill-package by impertio-studio | none | **Dead link.** GitHub says the repo does not exist. Use number 7 |
| 9 | [motion-skills](https://github.com/iart-ai/motion-skills) by iart-ai | MIT | 56 motion skills: moving type, data, explainers |
| 10 | [motion-graphics](https://github.com/Barty-Bart/motion-graphics) by Barty-Bart | MIT, from its licence file | Motion graphics from a brief |
| 11 | [Motion-graphics-skill](https://github.com/mattypark/Motion-graphics-skill) by mattypark | none given | Look only. Without a licence we may not copy it |
| 12 | [MotionClone](https://github.com/LPengYang/MotionClone) by LPengYang | none given | 2025 research code that copies movement from one video to another. Needs a strong graphics card |
| 13 | [Bujiazi/MotionClone](https://github.com/Bujiazi/MotionClone) | none given | The same repo as number 12. The link forwards there |
| 14 | [HyperFrames](https://github.com/heygen-com/hyperframes) by HeyGen | Apache-2.0 | Makes video from HTML, close to how we work |
| 15 | [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) by zhuyansen | CC0, from its licence file | A list of about 180 video repos, sorted by type. Best place to look for something new |

We checked that each link opens, its licence and its description. Only HyperFrames is planned for a full read.

## huashu-motion

[huashu-motion](https://github.com/alchaincyf/huashu-motion) by alchaincyf, MIT, version 0.6.1. It makes launch films through a command called `om`. You can point at a frame in its studio and say what to change. Needs Node 22 or newer. We have read its guide and not run it.

Three questions it asks of every film, now part of our own check:

1. Could this film belong to another product? Then it is not specific enough.
2. Does the energy have a shape: a hook within 3 seconds, a burst, a stop, a peak and a landing?
3. Is any stretch just a slide? Then something has to happen in it.

Also worth keeping: real material before design, three directions to choose from, stills approved before building and never zooming in and straight back out.

## Motion Graphics MAX

[MAX](https://damianodesu.gumroad.com/l/max) by damianodesu. **Paid, $99 when checked.** We have not bought it. This is what its public page teaches, in our words:

- Ask questions first, then write the script with three possible hooks.
- Agree the look from stills and the first four seconds before making the rest.
- Time every scene to the voice.
- Have a second reviewer look before the draft goes out.
- Check: something moves on the first frame, the hook lands by 2.5 seconds, something new happens about every 2 seconds, one main colour, believable screens, a sound on every hit, numbers that add up and a clear ending.

## Sandcastles collections

[Sandcastles](https://sandcastles.ai/collections) sorts short videos that did well: 22 formats, 30 editing styles, 47 opening pictures and 6 series ideas. Browse it for a hook before writing a Reel. The videos belong to their makers, so take the idea and film your own.

Names we could see without an account: Breakdowns and Explainers, Unusual First Image, Comparison, Case Study, Crash Zoom, About Me, Anticipated Disaster, A vs B, Beat Match Switch, Camera Whip, Car Talk and Challenge.
