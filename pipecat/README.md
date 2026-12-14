# Pronunciada for Pipecat

[![Watch the 32-second terminal walkthrough](Pronunciada-Pipecat.png)](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4)

**[Watch the 32-second walkthrough](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4)** · [Captions](Pronunciada-Pipecat.srt) · [Terminal example](tutor.py) · [Pipecat pipeline](demo.py) · [Integration](https://github.com/moglearn/pronunciada/tree/main/integrations/pipecat-pronunciada)

A learner interrupts a voice tutor and leaves out the L in “float.” Pipecat stops the prompt, Pronunciada scores the turn locally, and the tutor suggests keeping the L as in “fly.” Listen to the two versions of “float” back to back.

| Time | In the terminal |
| --- | --- |
| 0:04 | Run `python tutor.py` and enter the practice sentence. |
| 0:14 | The learner cuts in. The tutor stops mid-sentence. |
| 0:18 | The tutor gives a tip based on the weakest sound in the lowest-scoring word. |
| 0:21 | Type `y` to replay “float” and see the score for each sound. |

## Try it

Use Python 3.12. The processor, its original example, license and tests are a snapshot of [pipecat-pronunciada 0.1.0 at 5d07951](https://github.com/moglearn/pronunciada/tree/5d079516782544fb573a5f182f5558bb25aef115/integrations/pipecat-pronunciada). The following commands install that snapshot from this directory. Pipecat 1.18.0 and Pronunciada 1.3.1 were used for the recording.

```sh
git clone --depth 1 --single-branch --branch media/films --sparse https://github.com/moglearn/pronunciada.git pronunciada-films
cd pronunciada-films
git sparse-checkout set pipecat
cd pipecat
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tutor.py
```

At `Sentence`, press Enter to use the example or type `It was a beautiful day for a float`. At `Review “float”? [y/N]`, type `y` and press Enter to hear both versions and see the sound scores.

This demo uses one recorded learner and a matching sentence. Both tutor lines are prerecorded synthetic speech. No microphone or API key is required. The first run downloads model files. On a machine without speakers, run `python tutor.py --silent`.

## What happens during the turn

Silero detects the learner's voice in the incoming audio. The example bot broadcasts an `InterruptionFrame` and Pipecat cancels the rest of the prompt. With `end_on_vad=True`, `PronunciadaProcessor` finishes scoring when the learner stops speaking. The bot reads the `PronunciationResultFrame` and plays the tip for the L in “float.”

In the [recorded result](capture/run.json), “float” scored 0.11 and /l/ scored 0.25, the lowest of its four sounds. The gap in `f_oat` illustrates the omission marked by the human annotators of the recording. The numbers come from Pronunciada. Scoring the whole file in the standalone example can give slightly different numbers because this demo scores the turn detected by Silero at 16 kHz.

Run `python demo.py` for the event log and all word scores. Both programs save `build/run.json` and three WAV files. They verify that the tutor stopped early, the learner audio passed through unchanged and the callback and downstream processor received the same single result. The interactive program also saves `build/terminal.json`.

To run the original integration tests from here, use the same environment.

```sh
python -m pip install pytest pytest-asyncio
PRONUNCIADA_TEST_CLIP=assets/learner.wav python -m pytest -q processor/tests
```

## Rebuild the film

The window, pointer and keystrokes are animated. The words, timing and scores follow a real run of `tutor.py`. The renderer reads the [terminal transcript](capture/terminal.json), [pipeline trace](capture/run.json) and audio from `capture/`. Running the example again leaves these inputs intact. The exchange plays at its recorded speed. The replays use short excerpts from the same audio.

Use Linux with FFmpeg 7, libsndfile, DejaVu Sans, FluidSynth and the TimGM6mb soundfont at `/usr/share/sounds/sf2/TimGM6mb.sf2`. From this folder in the same virtual environment, run the following.

```sh
python -m pip install -r requirements-film.txt
mkdir -p build
python src/export.py
python src/mix.py
sh finish.sh
python src/verify.py
```

## Credits

- Learner audio from [speechocean762](https://openslr.org/101/), Zhang et al. (2021), [English learner sample](https://github.com/moglearn/pronunciada/blob/main/site/samples/en-learner-1.mp3), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Resampled, mixed, trimmed and replayed. The audio used for scoring is preserved in `capture/learner-in.wav`.
- Tutor speech generated locally with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) using a mix of the af_heart and af_bella voices. Original score and sound design use the launch film’s instruments and TimGM6mb percussion.
- Pronunciada artwork by Moglearn. [Pipecat wordmark](https://github.com/pipecat-ai/pipecat/blob/main/pipecat.png) by Daily, used for identification. See [Pipecat’s license](assets/Pipecat-LICENSE.txt). This is a community integration. All trademarks belong to their owners.
- Geist and Geist Mono under the [SIL Open Font License](assets/OFL.txt). DejaVu Sans for phonetic symbols.
