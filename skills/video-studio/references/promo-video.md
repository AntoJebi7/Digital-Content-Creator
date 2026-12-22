# Promo video workflow

A template-based promo: real footage and photos, white cards, data and line icons, a voiceover and captions, rendered
to MP4. Read this whole file, then `styles/<style>/style.md` for the template catalogue.

## 1. Intake (from SKILL.md Step 1)

Settle these before building. Ask only what the request has not already answered:

| Question | Options | Default |
|---|---|---|
| Duration | 15 s, 30 s, 60 s, 90 s | 30 s |
| Ratio | 16:9 landscape, 9:16 vertical, 1:1 square | 16:9 |
| Style | the Promo video styles in SKILL.md | Brightline |
| Voiceover | With voiceover, Without voiceover (music and captions only) | With voiceover |
| Language | English, or another language the user types | English |

Then collect the brand material: name, logo, colours, fonts, facts, contact details, legal lines, words to avoid, and
any photos or footage. A brand kit, brand sheet or website covers most of it. Use the material wisely: pick what tells
the story, never every fact. Never invent figures, awards, reviews or claims; label any sample data "Sample data".

## 2. Preflight: connectors and sources

Check before writing anything, silently, with ToolSearch:

| Need | Connector | Tools to look for | If missing |
|---|---|---|---|
| Voiceover | ElevenLabs | `creative_generate_speech`, `creative_list_voices`, `creative_get_flow_run_status` | SearchMcpRegistry ["elevenlabs", "voiceover", "text to speech"], then SuggestConnectors. Until it is connected, offer to go on without a voiceover or with an audio file the user attaches |
| Finding footage and brand facts | Firecrawl | `firecrawl_search`, `firecrawl_scrape` | SearchMcpRegistry ["firecrawl", "web scraping"]; WebSearch and WebFetch can stand in |
| Generated stills (optional) | Figma | `generate_image`, `get_screenshot` | Skip; stock photos and the user's photos are enough |

Then test the download hosts from the shell (`curl -sI -o /dev/null -w "%{http_code}" URL`): `www.pexels.com`,
`videos.pexels.com`, `assets.mixkit.co`, `elevenlabsusercontent.com`. If any is refused, tell the user which, and ask
them to allow it (Settings, Capabilities, network access) or to attach the files. Say once which connections are in
place and which are missing; do not stop for optional ones.

**Never use ElevenLabs (or any model) to generate video.** Footage comes from stock clips; it is faster, cheaper and
looks real.

## 3. Script and scene plan

- One script line per scene. A narrator reads about 2.6 words a second; plan speech for about 80% of the length
  (30 s: about 65 words in 6 to 7 lines; 60 s: about 130 words in 10 lines). Scenes run 4 to 7 s.
- Shape: a hook question or promise, who the brand is, what it does (one scene per service), proof or people,
  where to find it, and a call to action that matches the end card.
- Write it to be spoken: short sentences, plain words, numbers as they are said ("thirteen"), the brand's own voice.
- Copy rules (script, on-screen text and captions): no comma before "and"; no em or en dashes; sentence case except
  the brand's own uppercase uses; follow the brand's never-say list.
- On-screen text complements the voice instead of repeating it word for word: a short title per scene, a kicker,
  at most one supporting line.
- Show the script to the user in a message before recording (recording spends credits). Go ahead unless they asked to
  approve it first.

## 4. Footage and photos

- Mostly short video clips, with photos for tiles, grids and fallbacks. Every media slot takes `{ clip, photo }`:
  the clip plays when ready and the photo stands in otherwise.
- Find clips on Pexels or Mixkit: scrape a search page (`https://www.pexels.com/search/videos/<words>/`) for video ids,
  download with `https://www.pexels.com/download/video/<id>/` (a browser User-Agent is needed), Mixkit with
  `https://assets.mixkit.co/videos/<id>/<id>-1080.mp4`. Use `promo/prep_clips.py clips.json --out media --size WxH`
  to download, cut, conform (cover-crop, 30 fps, short GOP) and make a contact sheet. Look at the sheet and replace
  weak clips: wrong subject, dark, shaky, visible logos or text, or stock people who would pass as the brand's staff.
- Never present stock people as the brand's team. Real team photos only for real people, at their own crop.
- Logos are drawn at no more than their native size, never recoloured, stretched or given effects.

## 5. Voiceover (when chosen)

1. `creative_list_voices` and pick a voice that fits the brand and the language (a warm commercial narrator is the
   default for English); say which voice you used.
2. Write `script.txt`: one line per scene, an audio tag such as `[warmly]` at the start, `[pause]` between lines, and
   `|` inside a line where a scene starts mid-sentence (the `|` is not sent to the model).
3. `creative_generate_speech` once, model `eleven_v4` (or `eleven_multilingual_v2` for a language v4 reads poorly),
   `generations_count: 1`, the whole script as ONE take so the voice stays consistent. Never call it again to retry.
   A 60 s script costs roughly 900 credits.
4. `creative_get_flow_run_status` once it has had time to finish: download the mp3 and save its `words` as
   `words.json`.
5. `python3 promo/place_vo.py take.mp3 words.json script.txt vo --length <seconds>`: models often run lines together,
   so this cuts the take into its lines and spaces them evenly over the video, then writes `vo/voiceover.mp3`
   (starting at 0 s), `vo/cues.json` (scene cues and end) and captions. Copy `voiceover.mp3` into the media folder and
   set `CONFIG.cues`, `CONFIG.end` and `voOffset: 0`. Use the placed word times for anything that lands on a spoken
   word (for example the chip pulses in `areas`).

Without a voiceover: time each scene by its on-screen reading time (about 0.3 s a word plus 2 s), raise the music gain
in CONFIG, and keep captions off.

## 6. Build

1. Work in a writable copy of this skill (`cp -r <skill base> ~/vs-work`); the installed copy is read-only.
2. Make the project's own style folder there: `styles/<project-id>/reference.js` copied from the chosen style and
   `style.json` with the brand's Google Fonts, then `python3 scripts/fetch_fonts.py <project-id>`. Fonts must be
   clean modern sans serifs (the brand's own, otherwise Inter); no curvy or script faces.
3. Edit only CONFIG: `type` (fonts, title weight and tracking), `look`, `brand`, `palette` (one accent; partner
   colours only in the partner scene), `music`, `cues`, `end`, and the scene list (templates in `style.md`).
4. `python3 kit/assemble.py reference --style <project-id> --media <media folder> --out out/promo.html`.

**Ratio:** the frame size comes from `canvas` in `registerStyle` (`{ w: 720, h: 1280 }` for 9:16, `{ w: 1080, h: 1080 }`
for 1:1); the player and renderer follow it. Brightline's templates are laid out for 1280×720, so for 9:16 or 1:1
re-lay out each template the scene list uses (stack media above text, widths from the frame) and check every scene.

## 7. Check before the full render

- `node kit/render.mjs out/promo.html --stills t1,t2,... --outdir stills`: one still in the middle of every scene,
  one in the middle of every transition, one at each count or reveal. Tile them into a contact sheet and look, then
  open text-heavy frames at full size.
- Look for: text over faces, anything closer than the 72 px margin, uneven gaps, clipped icons or chips, faded or
  low-contrast text, outdated decoration (side borders, heavy frames), wrong brand colours or logo misuse.
- After the render, compare two frames 0.5 s apart inside each clip region (PSNR well under 30 dB means the clip
  moves).

## 8. Render, mix, deliver

1. `node kit/render.mjs out/promo.html out/render.mp4` (music and effects; about 2 minutes for 60 s).
2. `bash promo/final_mix.sh out/render.mp4 media/voiceover.mp3 out/<Name>.mp4 0 7`: lifts the music bed, ducks it under
   the voice and normalises to -16 LUFS.
3. Deliver the MP4 and the captions (`.srt`) with SendUserFile. Mention the credits spent and the voice used. Publish
   the player page as an artifact only when the user wants a playable page.
