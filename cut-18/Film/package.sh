#!/bin/sh
set -eu
mkdir -p ../Premiere
credit="English recording from speechocean762 (Zhang et al., 2021), https://openslr.org/101/. Spanish, Japanese and Korean excerpts from Google FLEURS (Conneau et al., 2022), https://huggingface.co/datasets/google/fleurs. Audio via https://pronunciada.dev/samples/. Recordings trimmed, EQ'd and mixed under CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. PyPI Stats downloads include mirrors. Figures from https://pronunciada.dev/benchmarks/."
case "$1" in
wide) src=picture; name=Pronunciada; rate=192k ;;
feed) src=vertical; name=Pronunciada-LinkedIn; rate=192k ;;
esac
ffmpeg -loglevel error -y -i build/$src.mp4 -i build/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a "$rate" -ar 48000 -metadata title='Pronunciada | 52 MB. Six matchups.' -metadata artist='moglearn' -metadata comment="$credit" -movflags +faststart "../Premiere/$name.mp4"
if [ "$1" = wide ]; then
    ffmpeg -loglevel error -y -threads 2 -i "../Premiere/Pronunciada.mp4" -map_metadata 0 -c:v libx264 -threads 2 -pix_fmt yuv420p -preset veryfast -crf 21.3 -tune animation -g 180 -force_key_frames "9.166667,17.683333" -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a copy -movflags +faststart "../Premiere/Pronunciada-GitHub.mp4"
    ffmpeg -loglevel error -y -ss 4.55 -i ../Premiere/Pronunciada.mp4 -t 13.133333 -map_metadata 0 -metadata title='Pronunciada | Six matchups' -af 'afade=t=in:d=0.006,afade=t=out:st=12.65:d=0.455' -c:v libx264 -preset veryfast -crf 16 -g 180 -tune animation -threads 2 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ../Premiere/Pronunciada-matchup.mp4
fi
if [ "$1" = wide ]; then
    review_clip() {
        ffmpeg -v error -y -ss "$1" -threads 2 -i ../Premiere/Pronunciada.mp4 -t "$2" -map_metadata 0 -metadata title="Pronunciada | $3" -af "afade=t=in:d=0.006,afade=t=out:st=$4:d=0.105" -c:v libx264 -threads 2 -crf 16 -g 180 -preset veryfast -tune animation -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "../Premiere/Pronunciada-$5.mp4"
    }
    review_clip 10.700000 6.983333 "Pronunciada and the industry" 6.873 score
    review_clip 17.683333 14.133333 "One missing L" 14.025 replay
    review_clip 45.550000 5.816667 "11,000+ PyPI downloads" 5.705 downloads
    review_clip 35.900000 9.633333 "Spanish, Japanese and Korean" 9.525 languages
    ffmpeg -loglevel error -y -ss 39.666667 -threads 1 -i ../Premiere/Pronunciada.mp4 -t 3.216667 -metadata title='Pronunciada | Word scores' -map_metadata 0 -c:v libx264 -crf 15 -preset veryfast -tune animation -threads 1 -pix_fmt yuv420p -c:a aac -b:a 192k -af "afade=t=in:d=0.008,afade=t=out:st=3.18:d=0.036" -movflags +faststart ../Premiere/Pronunciada-words.mp4
fi
