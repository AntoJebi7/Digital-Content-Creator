#!/usr/bin/env python3
"""Check songs for singing or speech over their whole length, before one is used as background music.
Usage: check_voices.py MODEL_FOLDER song.mp3 [more.mp3 ...]. Needs sherpa-onnx, numpy and FFmpeg.
MODEL_FOLDER holds model.int8.onnx and class_labels_indices.csv (23 MB) from
https://huggingface.co/k2-fsa/sherpa-onnx-ced-small-audio-tagging-2024-04-19"""
import os, subprocess, sys
import numpy as np

SR, VOICE = 16000, ('sing', 'vocal music', 'speech', 'chant', 'choir', 'rap', 'humming', 'shout', 'yell', 'a capella', 'beatbox')
LIMIT = .2  # clean instrumental tracks stayed below .12 in our tests, spoken parts reached .7 and more


def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    import sherpa_onnx as so
    folder, songs, bad = sys.argv[1], sys.argv[2:], 0
    tagger = so.AudioTagging(so.AudioTaggingConfig(model=so.AudioTaggingModelConfig(ced=os.path.join(folder, 'model.int8.onnx'), num_threads=2), labels=os.path.join(folder, 'class_labels_indices.csv'), top_k=527))
    for song in songs:
        r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', song, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], capture_output=True)
        y = np.frombuffer(r.stdout, '<f4').copy()
        if not len(y): print('unreadable', song); bad += 1; continue
        hits, top = [], 0
        for k in range(0, max(1, len(y) - 2 * SR), 3 * SR):
            s = tagger.create_stream(); s.accept_waveform(SR, y[k:k + 5 * SR])
            p = max((e.prob for e in tagger.compute(s) if any(w in e.name.lower() for w in VOICE) and 'bowl' not in e.name), default=0)
            top = max(top, p)
            if p >= LIMIT: hits.append(k // SR)
        bad += bool(hits)
        print('VOICE ' if hits else 'clean ', f'{top:.2f}', song, ('at seconds ' + ', '.join(map(str, hits))) if hits else '')
    sys.exit(1 if bad else 0)


if __name__ == '__main__': main()
