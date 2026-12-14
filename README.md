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

## Pipecat walkthrough · 32 seconds

[Watch or download the walkthrough](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4) · [Run the demo](pipecat/) · [Captured events](pipecat/capture/run.json)

Run `python tutor.py` to follow the walkthrough in your terminal. At 0:14 the learner interrupts the tutor. Press `y` when prompted to compare the two pronunciations of “float.” The project includes the film, captions, runnable example, recorded audio and renderer.

[Previous 42-second walkthrough](https://raw.githubusercontent.com/moglearn/pronunciada/d1f2ea6822df96de81706e539aefab3740a060d1/pipecat/Pronunciada-Pipecat.mp4)
