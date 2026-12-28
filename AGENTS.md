# Agents

These rules are for any AI tool: Claude, Codex, Cursor, Copilot, Gemini, Windsurf or another.

1. Read [CLAUDE.md](CLAUDE.md) first. The name says Claude, but the rules are for every tool.
2. Pick the skill that fits the job. Each one is a plain text guide in `skills/<name>/SKILL.md`. If your tool cannot load skills, open the file and follow its steps.
3. Paths in the guides start at this folder or at the skill's own folder. Client files stay in the user's project, never in this repo.

| Skill | Use it for |
|---|---|
| [digital-content-creator](skills/digital-content-creator/SKILL.md) | The entrance. For "use digital content creator skill" and any plain wish: leads to the right skill, shows what this computer can do. |
| [animate](skills/animate/SKILL.md) | Makes short animated videos in code as one canvas file with its own music and sound, rendered to MP4 in any size. |
| [anti-slop](skills/anti-slop/SKILL.md) | Keeps videos, logos and graphics from looking AI-made. |
| [app-screens](skills/app-screens/SKILL.md) | Builds accurate moving screens of popular apps, websites and software when the user has no screenshots or recordings, on iPhone, Android, tablet, Windows, Mac or in a browser. |
| [brand-from-link](skills/brand-from-link/SKILL.md) | Collects a brand's real logo, colours, fonts, words and pictures from a website, social page, map listing, document or folder before any video, promo, poster or post is made. |
| [brand-identity](skills/brand-identity/SKILL.md) | Brand identity sets from one brief - logo, typography and colour palette built together, measured (contrast, colour blindness, glyph coverage, font licences, small-size logo renders) and compared side by side as identity cards, shown on the user's own site, then a brand guidelines kit (PDF, logo files, tokens) for the chosen set. |
| [cinematic-3d](skills/cinematic-3d/SKILL.md) | Lighting and surface kit for 3D films made in code with three.js: soft shadows, volumetric light, height fog, steam, softbox, wet floors, foliage, depth of field and selective bloom. |
| [physics-scenes](skills/physics-scenes/SKILL.md) | Short films with real physics: letters that gather into a word, dominoes, parcels, a swinging sign and own scenes, with a sound for every hit. |
| [creative-director](skills/creative-director/SKILL.md) | Start here for any video. Turns plain words into style, techniques and tools, reads references, 16 editing moves, connected services and feedback. |
| [blender-film](skills/blender-film/SKILL.md) | A 3D film in Blender from a plain wish: plan, tested building blocks, free models with licence proof, figures that walk on the ground, roads and cars, scene check, settings tuned to the computer, render queue and film check. |
| [film-craft](skills/film-craft/SKILL.md) | Plans and checks any film of any length and shape: purpose for every shot, hooks, pace, editing styles, captions, transitions, motion, 99 effects, prompts, AI labels and the gate before posting. |
| [logo-design](skills/logo-design/SKILL.md) | Professional logo and brand-mark design, from brief to production files. |
| [poster-generator](skills/poster-generator/SKILL.md) | Generates designer-grade posters, campaign key visuals, festival/holiday posters (Christmas, New Year, Spring Festival, Valentine's Day), event flyers, recruitment posters, and product visuals using pure Text-Only de-themed visual grammar cards (gene-vs-variable separation) with any image-generation capability available to the host agent, plus smart reference-image routing (img2img for product/portrait/style refs; slot reservation + precision post-compositing for QR codes and strict brand logos). |
| [promo-video](skills/promo-video/SKILL.md) | Turns screen recordings, screenshots, clips or plain facts into a finished promo or product demo video with planned camera moves, angles, captions, sound and brand colours in any size. |
| [screen-rebuild](skills/screen-rebuild/SKILL.md) | Rebuilds a screenshot as an exact live page and animates it with taps, typing, counting numbers and growing charts. |
| [screen-capture](skills/screen-capture/SKILL.md) | Records videos and takes screenshots of websites, web apps, signed-in dashboards and desktop windows such as WhatsApp, then sorts every file into a clean project folder with private data hidden. |
| [guided-demo](skills/guided-demo/SKILL.md) | Guided demo of an app, dashboard or website: where to click, what opens and what it is for. |
| [film-drafts](skills/film-drafts/SKILL.md) | A finished film with its rough drafts below it, in sync, or the drafts alone as a moving storyboard. |
| [photo-to-hero-shot](skills/photo-to-hero-shot/SKILL.md) | One option for a reel from a single photo: an AI film in one flying take that ends on the photo. Prompt, cost, check and exact landing. |
| [shot-moves](skills/shot-moves/SKILL.md) | 51 camera, type, transition and reel edit moves, frame counts for 18 named edits and an index of 124 shot ideas. |
| [slide-deck](skills/slide-deck/SKILL.md) | Makes professional presentations as editable PowerPoint files and PDF in ten looks. |
| [screenshot-styles](skills/screenshot-styles/SKILL.md) | Presents and explains a screenshot in eight designed styles, as a picture or a short moving clip, instead of posting it plain. |
| [social-design](skills/social-design/SKILL.md) | Design thumbnails, social posts, posters and swipe carousels for any business, as one matching set built from its colours, font and one strong picture. |
| [sound-and-assets](skills/sound-and-assets/SKILL.md) | Finds and adds sound effects, music, stock video, photos, icons and fonts that are free to use in paid work, with a licence record for each file. |
| [video-studio](skills/video-studio/SKILL.md) | Creates logo concept boards, animated logo intro videos, animated explainer videos and template-based promo videos (real footage, data cards, line icons and a voiceover), each in a choice of named styles, with synced sound and MP4 output. |
| [video-use](skills/video-use/SKILL.md) | Edit real footage by conversation. |


## If something is missing

- **No skill support:** read the files directly. Everything is plain text and scripts.
- **No terminal:** give the user the plan, the words and the finished job file, then say which command to run.
- **No Chrome or Playwright:** the films, posters and app screens cannot be rendered. Say so. Do not replace them with a guess.
- **No paid search or scraping tool:** use the free route each guide names.
- **No ElevenLabs or too few credits:** no computer voice in the finished film. Use the user's own recording or words on screen with music.
- **Cannot see pictures:** run the fit check and ask the user to look at the stills before the full render.
