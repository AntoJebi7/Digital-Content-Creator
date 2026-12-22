#!/bin/bash
# Mix the voiceover over the rendered video: lift the music bed, duck it under the voice, normalise to -16 LUFS.
# usage: final_mix.sh rendered.mp4 voiceover.mp3 out.mp4 [offset_seconds=0] [music_db=7]
#   offset: where the voiceover starts in the video (0 for a track made by place_vo.py, which already starts at 0 s)
#   music_db: gain on the rendered music and effects before ducking; the synthesized bed renders quietly, +7 dB sits it
#             about 11 to 13 dB under the voice and keeps it audible between lines
set -e
OFF_MS=$(awk "BEGIN{printf \"%d\", ${4:-0}*1000}")
MDB=${5:-7}
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
ffmpeg -loglevel error -y -i "$1" -i "$2" -filter_complex \
 "[0:a]volume=${MDB}dB[m];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=${OFF_MS}|${OFF_MS},apad,asplit=2[vo1][vo2];\
  [m][vo1]sidechaincompress=threshold=0.03:ratio=4:attack=25:release=450:makeup=1[bed];\
  [bed][vo2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart -t "$DUR" "$3"
ffmpeg -hide_banner -i "$3" -af ebur128=peak=true -f null - 2>&1 | grep -E " I:|Peak:" | tail -2
