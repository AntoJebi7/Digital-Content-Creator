# Brand, type and text rules

Read this before every video, logo or graphic. The goal is work that looks made for one business by a professional designer.

**The client has no brand yet, or it looks weak?** Build one first with the [brand identity](../skills/brand-identity/SKILL.md) skill. It gives you measured colours, licensed fonts and logo files for every video after that.

## 1. Match the business first
Fill in this card before choosing a style. Take it from the client's website, logo and past posts. Ask only for what is missing.

| Card | What to write |
|---|---|
| Business | What it sells and to whom, in one sentence |
| Character | Three concrete words. "Modern", "clean" and "premium" do not count because they fit everyone |
| Colours | The real hex values: background, text, one accent |
| Type | The brand's own fonts. If unknown, one from the table below |
| Words | How the business talks. Its product names, spelled its way |
| World | The real place, material or object the business belongs to. Pictures and textures come from here |
| Never | Anything the client dislikes or a rival already owns |

**Logo.** Use the exact file the client gave. Brands often have several files and the letters can differ between them, so compare any second version with the first before using it. Never retype the name in a similar font.

Then recolour the style with the brand's colours, set its text in the brand's font and write in the brand's words. A style's own palette is only a starting point. The logo, colours and fonts stay the same from the first frame to the last and from video to video.

## 2. Type
- Use professional design fonts. **No curvy, script, brush or handwriting fonts.** They make a video look AI-made. The only exception is a client who asks for one or whose real logo uses one.
- One family per video, two at most. Get contrast from size and weight, not from more fonts.
- Put the brand's font files in the project so the video looks the same on every computer. Check the licence.
- No tilted or wobbling letters. No outlines, glows or rainbow fills on text.
- Large text gets slightly tighter spacing. Small text does not.
- Keep every line inside the safe area. On a 1080 x 1920 video: headlines 100 px or more, captions 50 px or more.
- Break lines by meaning. Never leave one short word alone on the last line.

| The business feels | Fonts to start from (all free to use commercially) |
|---|---|
| Direct, confident | Archivo, Inter |
| Technical, precise | Space Grotesk, IBM Plex Mono, JetBrains Mono |
| Established, literary | Libre Baskerville |
| High-end, fashion, hospitality | Cormorant Garamond with Archivo |
| Loud, sport, events | Archivo 900, Anton, Unbounded, Six Caps |
| Friendly, consumer | Poppins |

Do not use the same font for every client. Pick for the business, then check what the last two videos used.

## 3. Text
- No long dashes. Use a full stop or start a new sentence.
- No comma before "and", "or" or "but".
- Plain words. Short lines. Correct spelling.
- Say something only this business could say. If a rival could use the line unchanged, rewrite it.
- No hype words: unlock, elevate, seamless, supercharge, revolutionise, game-changing, next-level.
- No "not just X, it's Y". No three-word slogans in a row. No invented numbers, reviews or awards.

## 4. Things that make a video look AI-made
Remove these unless the brief gives a reason for them.

| Avoid | Do this instead |
|---|---|
| Purple to blue gradient, neon glow, sparkles | The brand's colours on a calm ground |
| Curvy fonts | A professional font from the table |
| Small label above every heading, 01 02 03 numbering | The heading alone. Number only real steps |
| Emoji and icons as decoration | A real product shot or a drawn object that means something |
| Everything fades up the same way | One main move per scene. The rest stays still |
| Constant zoom, bounce on everything | Movement that shows where to look |
| Stickers or text over a face | Text beside the person or behind them |
| Same beige paper look every time | A ground taken from the client's world |
| Fake app screens | Real screenshots |
| Stock voice reading long sentences | A script written to be spoken |

The full list with fixes is in the [anti-slop](../skills/anti-slop/SKILL.md) skill.

Before building, name the first idea that comes to mind. If any other business could use it, choose something from this client's own world instead.

## 5. Check before showing anyone
1. Run `python scripts/check-text.py <project folder>`, then `python skills/anti-slop/scripts/check_look.py <project folder or video>`.
2. Look at the stills next to the client's website. They must look like the same company.
3. Cover the logo. If you cannot tell who the video is for, it is not finished.

## Credits
The rules here are our own, written after studying [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (CC BY 4.0), [unslop-ui](https://github.com/felipebasurto/unslop-ui) by Felipe Basurto (MIT) and [antialgorithm](https://github.com/mankidev/antialgorithm) by mankidev (MIT).
