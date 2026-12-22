"""Free transcript on this computer: FFmpeg's whisper filter plus real pause detection. Added by Digital Content Creator.

Used by transcribe.py when ElevenLabs is missing, out of credits or unreachable. Writes the same word list, without
speaker names or sound events. Whisper hides pauses by stretching words over them, so words are moved back
to where the voice really is. That makes the silences usable as cut points.

Needs FFmpeg 8 or newer built with whisper, and a whisper.cpp model file (ggml-*.bin). The model is found through
WHISPER_MODEL, then <skill>/models/, then ~/.cache/whisper-cpp/. Models: https://huggingface.co/ggerganov/whisper.cpp
  ggml-base.en.bin   148 MB   English, quick
  ggml-small.bin     488 MB   about 100 languages
  ggml-large-v3-turbo.bin  1.6 GB   about 100 languages, most accurate (use this for Tamil and Hindi)
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

PLACES = [Path(__file__).resolve().parent.parent / "models", Path.home() / ".cache" / "whisper-cpp"]
LINE = re.compile(r'^\{"start":(\d+),"end":(\d+),"text":"(.*?)"(?:,"language":"([^"]*)")?\}\s*$')


def find_model(language: str | None = None) -> Path | None:
    given = os.environ.get("WHISPER_MODEL")
    if given and Path(given).exists():
        return Path(given)
    found = [m for d in PLACES if d.is_dir() for m in d.glob("ggml-*.bin")]
    if language and not language.startswith("en"):
        found = [m for m in found if ".en" not in m.name]
    return max(found, key=lambda m: m.stat().st_size, default=None)


def why_not(language: str | None = None) -> str | None:
    """None when the free route works here, otherwise what is missing."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, errors="replace").stdout
    if " whisper " not in out:
        return "this FFmpeg has no whisper filter (install FFmpeg 8 or newer, full build)"
    if not find_model(language):
        return "no whisper model found (download one from https://huggingface.co/ggerganov/whisper.cpp and set WHISPER_MODEL)"
    return None


def voiced_frames(wav: Path, hop: float = 0.01) -> np.ndarray:
    """True for every 10 ms that has voice in it, with gaps under 80 ms closed."""
    with wave.open(str(wav), "rb") as w:
        sr, pcm = w.getframerate(), np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    n = int(sr * hop)
    pcm = pcm[: len(pcm) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((pcm ** 2).mean(axis=1)) + 1e-7)
    loud, floor = np.percentile(db, 95), np.percentile(db, 10)
    on = db > max(loud - 38, min(floor + 9, loud - 15))
    edges = np.flatnonzero(np.diff(np.r_[1, on.astype(int), 1]))
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < 8:
            on[a:b] = True
    return on


def talking(on: np.ndarray, hop: float = 0.01, pause: float = 0.2) -> list[tuple[float, float]]:
    """Stretches of speech, split wherever there is a pause of 0.2 s or more."""
    e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    out: list[list[float]] = []
    for a, b in zip(e[::2] * hop, e[1::2] * hop):
        if out and a - out[-1][1] < pause:
            out[-1][1] = b
        elif b - a >= 0.05:
            out.append([a, b])
    return [(a, b) for a, b in out]


def settle(words: list[dict], stretches: list[tuple[float, float]]) -> list[dict]:
    """Put every word inside a stretch of speech. Whisper starts a word during the pause before it, so a word that starts
    in a pause, or right at one after a full stop, belongs to the speech that follows. The words of one stretch are then spread over its real length."""
    if not stretches:
        return words
    groups: dict[int, list[dict]] = {}
    last = 0
    before = ""
    for w in words:
        slack = 0.25 if before.endswith((".", "?", "!")) else 0.05
        last = max(last, next((i for i, (a, b) in enumerate(stretches) if w["start"] < b - slack), len(stretches) - 1))
        groups.setdefault(last, []).append(w)
        before = w["text"]
    for i, group in groups.items():
        a, b = stretches[i]
        s, e = group[0]["start"], max(group[-1]["end"], group[0]["start"] + 0.01)
        s, e = (s if s < a or s > a + 0.15 else a), (e if e > b or e < b - 0.15 else b)
        k = (b - a) / (e - s)
        for w in group:
            w["start"], w["end"] = round(a + (w["start"] - s) * k, 3), round(a + (w["end"] - s) * k, 3)
    return words


def transcribe_wav(wav: Path, language: str | None = None) -> dict:
    problem = why_not(language)
    if problem:
        raise RuntimeError(problem)
    model = find_model(language)
    lang = language or ("en" if ".en" in model.name else "auto")
    with tempfile.TemporaryDirectory() as tmp:   # run inside a folder with plain names: the filter cannot take C:\ paths
        shutil.copy(wav, Path(tmp) / "a.wav")
        try:
            os.link(model, Path(tmp) / "m.bin")
        except OSError:
            shutil.copy(model, Path(tmp) / "m.bin")
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-i", "a.wav", "-af",
                        f"whisper=model=m.bin:language={lang}:queue=30:max_len=1:destination=w.json:format=json", "-f", "null", "-"],
                       cwd=tmp, check=True)
        lines = (Path(tmp) / "w.json").read_text(encoding="utf-8", errors="replace").splitlines()
        words, seen = [], None
        for line in lines:   # not json.loads: FFmpeg leaves quotes inside the text unescaped
            m = LINE.match(line)
            text = m[3].replace('"', "").strip() if m else ""
            if not re.search(r"\w", text) or re.fullmatch(r"[\[(].*[\])]", text):
                continue
            seen = m[4] or seen
            words.append({"type": "word", "text": text, "start": int(m[1]) / 1000, "end": int(m[2]) / 1000, "speaker_id": None})
        words = settle(words, talking(voiced_frames(Path(tmp) / "a.wav")))
    return {"source": f"local whisper ({model.name})", "language_code": seen or lang, "text": " ".join(w["text"] for w in words), "words": words}
