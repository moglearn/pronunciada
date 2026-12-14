# Pronunciada films

Moglearn’s production files live on the independent [media/films](https://github.com/moglearn/pronunciada/tree/media/films) branch. [Pronunciada’s software](https://github.com/moglearn/pronunciada/tree/main) lives on main.

## Launch film · Cut 18

[![Watch the launch film](cut-18/Premiere/Pronunciada-cover-brand.png)](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/cut-18/Premiere/Pronunciada.mp4)

[1080p master](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/cut-18/Premiere/Pronunciada.mp4) · [LinkedIn 4:5](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/cut-18/Premiere/Pronunciada-LinkedIn.mp4) · [GitHub version](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/cut-18/Premiere/Pronunciada-GitHub.mp4) · [Captions](cut-18/Premiere/Pronunciada.srt)

[Editable project](cut-18/Film/) · [Publication copy and covers](cut-18/Premiere/) · [Credits and benchmark sources](cut-18/Film/Notes.md) · [Editing guide](CLAUDE.md)

The approved launch film runs 60 seconds at 60 fps. The source includes all picture assets, the score, effects, voice stems and the original stereo mix. See the credits before reposting.

## Get a local copy

```sh
git clone --branch media/films --single-branch --depth 1 https://github.com/moglearn/pronunciada.git pronunciada-films
cd pronunciada-films
(cd cut-18 && sha256sum -c SHA256SUMS)
```

## Pipecat walkthrough · 40 seconds

[Watch or download the walkthrough](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4) · [Run the demo](pipecat/) · [Captions](pipecat/Pronunciada-Pipecat.srt) · [Captured events](pipecat/capture/run.json)

See where Pronunciada fits in a Pipecat pipeline. At 0:20 the learner interrupts the tutor. The tutor responds to the weakest sound in “float.” Run `python tutor.py` and press `y` when prompted to hear the two pronunciations back to back.

[Previous terminal cut · 32 seconds](https://raw.githubusercontent.com/moglearn/pronunciada/818bd88476e83879a7ccf01016b32a25e64ed292/pipecat/Pronunciada-Pipecat.mp4) · [Original walkthrough · 42 seconds](https://raw.githubusercontent.com/moglearn/pronunciada/d1f2ea6822df96de81706e539aefab3740a060d1/pipecat/Pronunciada-Pipecat.mp4)
