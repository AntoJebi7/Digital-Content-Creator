# Captions

Checked on December 23, 2026. Phrases in normal sentence case are the safe default. Always hand over a plain SRT or VTT file next to the film, so captions can be switched off, translated and read by a screen reader.

Captions help understanding, above all for second language and deaf viewers ([review of over 100 studies](https://doi.org/10.1177/2372732215602130)). The claim that coloured words raise watch time comes only from companies that sell them. In one small study people found timed highlights too distracting for everyday viewing ([study](https://arxiv.org/abs/2307.05870)).

## Size and place

Font size in pixels. Ours, worked out from the [BBC's line heights](https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/).

| Frame | Phrase | Tracked words, most | Letters a line | Lines | Lower edge |
|---|---|---|---|---|---|
| 1080 x 1920 | 54 to 68 | 88 | 18 to 25 | 2, at most 3 | above the lowest 672 px |
| 1080 x 1350 | 48 to 66 | 80 | 22 to 28 | 2 | 8 to 12% up |
| 1080 x 1080 | 44 to 64 | 76 | 24 to 30 | 2 | 8 to 12% up |
| 1920 x 1080 | 40 to 64 | 72 | 32 to 42 | 2 | 7 to 10% up |
| 2560 x 1080 | 40 to 60 | 68 | 32 to 42, never the full width | 2 | 7 to 10% up |

Compare the height of real letters, because fonts differ at the same size. If a caption would cover a name, a product or a mouth, move the whole caption to the top. Never let it hop from phrase to phrase.

## Timing

- Start with the first sound of the phrase. Stay up to half a second after the last word. Close gaps shorter than half a second.
- At least 0.83 s, at most 7 s. In English 20 letters a second at most, in Tamil and Hindi 22 ([Netflix](https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines)).
- Break after punctuation and before small joining words. No lonely word on the last line.
- With tracked words the line stands still and only the colour changes, on the word or up to two frames before it. Whisper places words about 150 ms early, so check ten words against the sound and correct once.
- Mark at most one word in a phrase, about one in ten in the film: a number, a name or a "not". Use weight or colour, not both.

## Styles

| Style | Use | Looks old or AI-made when |
|---|---|---|
| Plain phrase | Default for any length. White, soft shadow or a dark box | The box is far wider than the words |
| Editorial | Brand, culture, luxury. The brand's font, 3 to 6 words, soft fade | One word in italics on every line |
| Documentary | Interview, translation. Small, full clauses, no movement | It pops |
| Active word in colour | Spoken clips up to a minute. 3 to 5 words, one accent colour | Yellow, green and red take turns |
| Filling line | Songs, poems, language lessons | Used on ordinary speech |
| One word at a time | One punchline | The whole film does it |
| Moving type | The hook or one key line. A scene, not a caption track | Every word bounces |
| Word by word in place | Calm explainer. The full line is laid out first | The line shifts while it grows |
| Tight box | Busy pictures | Rainbow boxes |
| Named speakers | Podcast, debate. The name on the first turn | Colour is the only sign |
| For deaf viewers | Adds [sounds] and speakers | Only the words are there |
| Two languages | The main one at full size, the second at 0.75 | Four lines or more |

Leave captions out, or thin them, when the picture already shows the same words, when the viewer must watch a hand or a small control and when the text gives a joke away.

## Tamil, Hindi, Sinhala, Arabic and mixed speech

- FFmpeg joins the letters of all four correctly. In a browser never cut text into single characters: that breaks Tamil. Use `Intl.Segmenter` with `granularity: 'grapheme'` or colour whole words.
- One font size gives very different letter heights. To match Noto Sans Tamil, start Noto Sans Devanagari at 1.54 times the size and Noto Sans Arabic at 1.75, then measure.
- Arabic runs from right to left. The `\kf` fill in ASS files runs the wrong way there, so change the colour of whole words.
- No letter spacing, no capitals and no false italics. Line height 1.35 to 1.5, for Arabic up to 1.6.
- Tamil is long. Three lines are normal on tall video. Break between words and keep a verb with its ending.
- Mixed speech: write what was said. Keep product names in the brand's spelling. Choose one way for the whole film: mixed scripts or all in one.
- Two languages on every screen: the main one large, the second below it at 0.55 to 0.75 of the size and in one line if it fits. Both come from the same line of the script, so neither can be forgotten. Break the main one by sense, not by width.
- Someone who reads the language approves the final text.

Free fonts, all under the open font licence at [Google Fonts](https://github.com/google/fonts/tree/main/ofl): Tamil: Mukta Malar, Hind Madurai, Catamaran, Anek Tamil, Noto Sans Tamil. Hindi: Mukta, Poppins, Anek Devanagari. Sinhala: Noto Sans Sinhala, Abhaya Libre. Arabic: IBM Plex Sans Arabic, Cairo, Tajawal.

## Free tools, no account

| Tool | For | Licence |
|---|---|---|
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Words from speech. Runs on a normal processor | MIT |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | The same, small and fast | MIT |
| [WhisperX](https://github.com/m-bain/whisperX) | Closer word times. Leave its speaker labels out, they need an account | BSD |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Who is speaking | Apache 2.0 |
| [libass](https://github.com/libass/libass), inside FFmpeg | Puts styled captions on footage | ISC |
| [Subtitle Edit](https://github.com/SubtitleEdit/subtitleedit) | Repair by hand | MIT |

If the script exists, use its words and take only the times from the recording. Compare every brand name with the right spelling, capitals too.

## Check

Overlaps, gaps, length, speed and size are in [check_pace.py](../scripts/check_pace.py) when captions are listed as `caption`. Contrast comes from [check_words.py](../scripts/check_words.py) with two pictures of the same moment, with and without the words. By eye, on five stills: contrast of 4.5 to 1 behind the words, no face or logo covered, no missing letters. At the end turn the finished sound back into text and compare it with the captions.
