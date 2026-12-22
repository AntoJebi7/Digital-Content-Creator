# Changes from the original

This skill is [video-use](https://github.com/browser-use/video-use) by Browser Use (MIT, see [LICENSE](LICENSE)). Changed here:

- `helpers/transcribe_local.py` is new: a free transcript on your own computer when ElevenLabs is not available. It repairs broken FFmpeg output and puts back the pauses that Whisper hides.
- `transcribe.py` and `transcribe_batch.py` switch to it on their own.
- Captions use a bundled professional font (Archivo) and sit lower on wide video.
- A clip that reports 23.94 frames a second now exports at its real 24.
- All helpers read and write UTF-8, so they work on Windows.
- Manim notes use JetBrains Mono, which every system can have.
- House rules added to `SKILL.md`, plus our own worked example in `examples/baker/`.
- Left out: the original install guide, poster and pictures.
