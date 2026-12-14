# Pronunciada launch film

The source contains two programmatically rendered cuts. Both run for 60 seconds at 60 fps. The widescreen and 4:5 versions share the music and edit points. The latter has a different layout for the matchup, score, transcript, titles and desktop.

## Editing

- Edit `src/render.py` for the widescreen text and shared graphics. The opening and final lockups use the product artwork in `assets`.
- Edit the Azure comparison, chart and score in `src/identity.py`. From beat 17.1 to 17.5 the Azure mark breaks into the 163 squares used in the graph. At beat 25.8 the blue squares start moving into the final 119–0. They hold until beat 33. The 4:5 chart places each bar under its label. The widescreen `chart()` uses the original local beat offset of 6.5.
- The benchmark source is `assets/accuracy.json`. The function `by_product()` in `src/victory.py` groups the two OpenPronounce runs in the same row. The chart draws one segment per comparison. Blue segments represent statistically significant wins for Pronunciada. Gray segments represent inconclusive differences. No competitor recorded a statistically significant win.
- `src/evidence.py` exports Metrics.csv to the Premiere directory and verifies the counts per opponent. It runs offline with the standard library.
- The Pronunciada and Microsoft Azure marks come from the original SVG files. The renderer in `src/marks.py` prepares them at the required sizes. See Notes.md for the sources.
- The opening and speed shots in `src/sonic.py` use short-time spectral features to shape cubic curves. The language shots use the original 97-bar waveforms calculated from the three recordings. The playback position follows the audio in `src/timecode.py`. Each word and its reading come from `output.words` in `assets/clip_scores.json`. The blue number beneath each word is `word.prob` rounded to two decimal places. It appears at the recorded word onset and is centred on the rendered word. We included a word boundary in the Japanese reference “その ため” to obtain two word readings from that recording. The Japanese phrase is printed without the space. To check them against the WAV files, use an environment with Pronunciada 1.3.1 and its Japanese language support installed. Make the models available and run `python src/score_clips.py`. Normal rendering reads the saved values offline.
- The recorded speech plot and WAV icon are drawn in `src/recording.py`. Both layouts call `word_replay` in `src/render.py`. The cues in `src/timecode.py` connect the replay to the original learner WAV and the expected L position in `assets/en.json`. The chord and the answer share a cue.
- Edit the alternate portrait layouts in `src/feed.py`. The helper functions referenced in that file live in `src/render.py`.
- The PyPI shot in `src/render.py` uses daily download counts from `assets/downloads.json`. Each bar shows one day. The counter interpolates between running totals and holds at 11,000+ once the figure passes that threshold.
- The beat map and metric totals are in `src/timecode.py`. Multiply a beat by 60/112 to get seconds. The raw lead count and significant win count both derive from the same six matchups.
- The English transcript reads `words` from `assets/en.json` through `src/timecode.py`. The `word_score` function in `src/render.py` draws the saved pronunciation probability at each word’s onset in both layouts. The last score is red. The thin blue gap during the replay marks the missing L. The separate streaming experiment in `src/replay_live.py` has its own output in `assets/live.json` and does not supply the onscreen scores.
- `src/music.py` creates the score, Foley, voice mix and master. The archive includes lossless FLAC copies of the master and all three stems. The master has mix gain and peak control applied. For a clean remix, start from the three stems.
- `src/cover.py` creates the score and product covers in both aspect ratios. See Notes.md for data sources, voice credits and license details.

## Reproducing the files

Use Python 3.12 with the packages in requirements.txt. The render uses CPU Skia. The release environment was Linux with FFmpeg 7, libsndfile, Noto Sans CJK Regular in /usr/share/fonts/opentype/noto and DejaVu Sans. To resynthesize the score, the audio script also uses FluidSynth and TimGM6mb.sf2 in /usr/share/sounds/sf2. On Debian those packages include fonts-noto-cjk, fonts-dejavu-core, libfluidsynth3 and timgm6mb-soundfont.

In the extracted project directory, run the following commands. To use the supplied original mix, the audio rebuild is optional. The widescreen master, GitHub copy, LinkedIn video, six review clips and covers will be in the Premiere directory next to this directory.

```sh
python -m pip install -r requirements.txt
mkdir -p build ../Premiere
ffmpeg -y -i audio/master.flac -c:a pcm_s24le build/master.wav
# To regenerate the mix instead, run python src/music.py
python src/export.py
python src/export.py --feed
sh package.sh wide
sh package.sh feed
python src/cover.py
python src/evidence.py
python src/validate.py
```

For review while editing, `python src/testgrid.py` and `python src/feedgrid.py` render contact sheets in build. The final validation script checks all three encodes, including a size check for the supplied GitHub release. File sizes can vary by encoder build.
