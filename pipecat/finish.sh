#!/bin/sh
set -eu
out=Pronunciada-Pipecat
cc="Learner recording from speechocean762 (Zhang et al., 2021), https://openslr.org/101/, CC BY 4.0 https://creativecommons.org/licenses/by/4.0/. English sample resampled, excerpted, mixed and replayed. Tutor lines generated with Kokoro-82M. Real Pipecat 1.18.0 run with pipecat-pronunciada 0.1.0 and Pronunciada 1.3.1. Reproduce it at https://github.com/moglearn/pronunciada/tree/media/films/pipecat"
ffmpeg -v error -y -i build/picture.mp4 -i build/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart -metadata title="Pronunciada for Pipecat | A repeat-after-me tutor" -metadata artist="Moglearn" -metadata comment="$cc" "$out.mp4"
ffmpeg -v error -y -ss 1.92 -i "$out.mp4" -frames:v 1 -vf scale=1280:720 "$out.png"
