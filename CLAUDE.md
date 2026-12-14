# Working on the Pronunciada films

Use the `media/films` branch of `moglearn/pronunciada`. Its history is independent of the Python package. All material needed to edit the launch film is under `cut-18`. This is the approved version. Cut 19 was set aside.

## Publish the existing approved film

Use the existing exports directly. Under `cut-18/Premiere/`, choose `Pronunciada.mp4` for 16:9 at 1920 × 1080, `Pronunciada-LinkedIn.mp4` for 1080 × 1350, or `Pronunciada-GitHub.mp4` for a smaller widescreen upload. Each has a matching cover. The same SRT works with all three. LinkedIn.txt and GitHub.md are drafts. Keep the attribution in Notes.md with uploads. If pasting the GitHub copy outside this folder, adjust its relative links to the video and Metrics.csv.

A GitHub release in this repository triggers software publishing. Film updates use ordinary commits on the media branch. Publishing to another service requires the owner's authorization and a connection to that service.

## Make a revision

The project is Python with Skia, NumPy and FFmpeg. Use a Linux machine with Python 3.12, FFmpeg, libsndfile, DejaVu and Noto Sans CJK. See [Film/README.md](cut-18/Film/README.md) for full commands, optional audio synthesis and the editing map. Work from the repository root.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r cut-18/Film/requirements.txt
mkdir -p work/revision
cp -R cut-18/Film work/revision/
cd work/revision/Film
mkdir -p build ../Premiere
python src/testgrid.py
python src/feedgrid.py
```

Edit the working copy. Widescreen and common graphics are in `src/render.py`, vertical layout in `src/feed.py`, the score in `src/identity.py` and timing in `src/timecode.py`. Run the following from the working Film directory to build both layouts with the supplied mix.

```sh
ffmpeg -y -i audio/master.flac -c:a pcm_s24le build/master.wav
python src/export.py
python src/export.py --feed
sh package.sh wide
sh package.sh feed
python src/cover.py
python src/evidence.py
python src/validate.py
```

Review the proof sheets, captions, playback and sync. For approved changes, copy the revised project and selected outputs to a new named directory on the media branch, leaving the original snapshot and checksums available. The scratch directory `work/` is ignored. Keep the black, ivory and cobalt palette, score tiles, uncluttered waveform readings and the original spoken recordings unless the brief changes.

## Claims and credits

Read `cut-18/Film/Notes.md`. The 119–0 result counts statistically significant differences, with 44 inconclusive comparisons. The 65× measurement is from an Apple M3 Pro. The PyPI count includes mirrors. English comes from speechocean762 and the three other recordings come from Google FLEURS, under CC BY 4.0. Font terms are in `Film/assets/OFL.txt`.
