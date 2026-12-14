# One Missing L · Source

This directory contains the animation, layouts, sound design, score, recorded excerpts, locally saved Gemini takes, captions and benchmark evidence for Cut 28. Charon narrates the film and Achird supplies the separately scored reference word. Rendering uses the included speech files and never calls a synthesis service.

## Setup

Use Python 3.12 and FFmpeg with ffprobe, libx264 and AAC on the command path. The optional chapter export also needs prores_ks. The release was built with FFmpeg 7.1.1 on macOS. Run these commands from this directory.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-edit.txt
python studio.py proof
```

The 960 × 540 proof is in `build/Proof-66.mp4`. The build directory is disposable. Choose another location with `--build`. The base dependencies in `requirements.txt` suffice for the movie and XML. The edit requirements add OpenTimelineIO, the XML adapter and interchange checks.

## Rebuilds

```sh
python studio.py audio
python studio.py frame --at 58.98
python studio.py frame --at 38.2 --feed
python studio.py all
```

The 66-second build draws 3,960 frames for each layout, exports the five MP4s, GIF, covers, captions and metric table to `build/Release`, prepares `build/Edit`, then verifies the release. Both layouts are drawn at twice the HD delivery dimensions before scaling. The 4K master uses the native 3840 × 2160 render. Use `wide` or `feed` to render one layout.

For audio changes alone, point `--reuse` to a release directory with all the required MP4s. This keeps the original encoded pictures, including the benchmark slide. In the complete Cut 28 folder the example below uses the sibling Premiere directory.

```sh
python studio.py all --voice Charon --reuse ../Premiere
python tools/verify.py ../Premiere
```

## Editing

- **Speech** lives in `assets/voice/Charon`. The file `script.json` contains a list of takes with exact start times, end times and caption line breaks. The first caption start places the mono 48 kHz FLAC on the timeline. Replace audio and caption text together. The mixer reads the duration of the file. The cue test rejects overlaps with other voices.
- **Sound** starts in `src/music.py`, `src/acoustic.py`, `src/foley.py` and `src/synthesis.py`. The mix, level automation and additive WAV tracks are in `src/master.py`, `src/balance.py` and `src/session.py`. Use `studio.py audio` after changing a line or an effect. The remix command uses existing intermediates. The narrated master holds its three loudness gains constant so a pickup leaves other scenes at their approved level. Set `NARRATION_GAINS` in `src/balance.py` to `None` to measure a new mix.
- **Pictures** use `src/listener.py`, `src/product.py`, `src/competition.py` and `src/release.py`. One beat is 30 frames at 120 BPM. The drawing cues live in `src/timecode.py`. The functions in `src/cut_clock.py` map 120 drawing beats to 132 beats of screen time. The extra beats give seven shots more time while all speech, keystrokes and synced transitions play at normal speed. The final L lands at 58.980 seconds.
- **Chapter replacements** can be drawn with `python src/shot.py --chapter 19 --handles 3`. This gives a picture-only ProRes 4444 file with three extra frames at either end and matching timecode. Use `--large` for 4K and `--feed` for the portrait layout. Chapter 0 covers the full film.
- **Delivery** uses `studio.py edit` after a wide build to create a portable XML and OTIO timeline with four stereo tracks. Use `studio.py check` after a complete build to verify video, sound, captions and the comparison table.

## Optional scoring tests

The film uses the saved word and phone results in assets. The following checks run Pronunciada 1.3.1 again. They can download model files and language resources on first use. They are independent of Google TTS.

```sh
python -m pip install -r requirements-score.txt
python src/verify_readings.py
python src/score_clips.py
```

See [credits and sources](CREDITS.md) and [the 163 comparisons](Metrics.csv). The Japanese text uses a space when scored to separate its two words, while the animation displays continuous Japanese text.
