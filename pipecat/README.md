# Pronunciada for Pipecat

[![Watch the 40-second terminal walkthrough](Pronunciada-Pipecat.png)](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4)

**[Watch the 40-second walkthrough](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4)** · [Captions](Pronunciada-Pipecat.srt) · [Terminal example](tutor.py) · [Pipecat pipeline](tutor.py#L48-L57) · [Recorded result](capture/run.json) · [Integration](https://github.com/moglearn/pronunciada/tree/main/integrations/pipecat-pronunciada)

A voice tutor asks a learner to repeat a sentence. The learner cuts in and leaves out the L in “float.” Pipecat stops the prompt and Pronunciada scores the learner's speech locally. The tutor uses the weakest sound to choose a practice tip.

| Time | What to look for |
| --- | --- |
| 0:03 | Add `scorer` after voice activity detection (VAD) and before the tutor. |
| 0:10 | Run `python tutor.py` and enter the sentence the learner should say. |
| 0:20 | The learner interrupts. The tutor stops mid-sentence. |
| 0:22 | The app flags the L in “float” and the tutor suggests keeping it as in “fly.” |
| 0:27 | Type `y` to hear both attempts and compare the four sound scores. |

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

## Where Pronunciada fits

The editor shows [the setup in tutor.py](tutor.py#L48-L57). The processor compares one turn against the sentence you enter. In this example, the VAD marks when to stop listening. The one-second pre-roll keeps audio from just before speech detection.

```python
from pipecat.pipeline.pipeline import Pipeline
from pipecat_pronunciada import PronunciadaProcessor

def build_pipeline(vad, tutor, speaker, sentence):
    scorer = PronunciadaProcessor(
        end_on_vad=True, pre_roll_secs=1.0
    )
    scorer.set_reference(sentence)
    pipeline = Pipeline([vad, scorer, tutor, speaker])
    return pipeline, scorer
```

[The tutor](tutor.py#L134-L161) broadcasts an `InterruptionFrame` when Silero detects the learner's voice. Pipecat cancels the rest of the prompt. When the learner stops, `PronunciadaProcessor` emits one `PronunciationResultFrame`. The tutor reads `frame.result.words` and then the `phones` of the lowest-scoring word.

### What the numbers mean

The score estimates the probability that a human rater would accept a pronunciation, on a scale from 0 to 1. In this [recorded turn](capture/run.json), **“float” scored 0.11**. Its sounds scored 0.83 for /f/, **0.25 for /l/**, 0.35 for /oʊ/ and 0.56 for /t/. The word and sound scores are separate estimates.

The app suggests a possible missing L when “float” is the lowest-scoring word and /l/ is its weakest sound with a score below 0.5. The learner recording's human annotations confirm the missing L, shown as `f_oat`. The wording, “Needs practice” label and spoken tip come from the example app. Pronunciada supplies the scores.

### Reproduce the result

While the lesson plays, `pronunciada.timings` finds the tutor's “float” for replay. The learner's clip uses the word timing from the score. The interactive app leaves 1.6 seconds for reading the result before the tutor speaks.

Run `python demo.py` for a plain event log without the replay or reading pause. Both scripts save `build/run.json` and three WAV files. They check that the tutor stopped early, the audio passed through unchanged and the callback and downstream frame delivered the same result. The interactive app also saves `build/terminal.json`. The standalone file example can give slightly different scores because the pipeline uses audio bounded by VAD.

To run the original integration tests from here, use the same environment.

```sh
python -m pip install pytest pytest-asyncio
PRONUNCIADA_TEST_CLIP=assets/learner.wav python -m pytest -q processor/tests
```

## Rebuild the film

The window, pointer and keystrokes are animated. The words, timing and scores follow a real run of `tutor.py`. The renderer reads the [terminal transcript](capture/terminal.json), [pipeline trace](capture/run.json) and audio from `capture/`. Running the example again leaves these inputs intact. The exchange plays at its recorded speed. The film uses the corrected “beautiful” from `assets/tutor.wav` at the original timing. The captured prompt, learner audio, interruption and scores remain intact. The replays use short excerpts from the same audio.

Use Linux with FFmpeg 7, libsndfile, DejaVu Sans, FluidSynth and the TimGM6mb soundfont at `/usr/share/sounds/sf2/TimGM6mb.sf2`. From this folder in the same virtual environment, run the following.

```sh
python -m pip install -r requirements-film.txt
mkdir -p build
python src/export.py
python src/mix.py
sh finish.sh
python src/verify.py
```

[Previous 40-second walkthrough](https://raw.githubusercontent.com/moglearn/pronunciada/ea1f12cb75ba5363eeff67b3b25aceca67784971/pipecat/Pronunciada-Pipecat.mp4)

## Credits

- Learner audio from [speechocean762](https://openslr.org/101/), Zhang et al. (2021), [English learner sample](https://github.com/moglearn/pronunciada/blob/main/site/samples/en-learner-1.mp3), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Resampled, mixed, trimmed and replayed. The audio used for scoring is preserved in `capture/learner-in.wav`.
- Tutor speech generated locally with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) using a mix of the af_heart and af_bella voices. Original score and sound design use the launch film’s instruments and TimGM6mb percussion.
- Pronunciada artwork by Moglearn. [Pipecat wordmark](https://github.com/pipecat-ai/pipecat/blob/main/pipecat.png) by Daily, used for identification. See [Pipecat’s license](assets/Pipecat-LICENSE.txt). This is a community integration. All trademarks belong to their owners.
- Geist and Geist Mono under the [SIL Open Font License](assets/OFL.txt). DejaVu Sans for phonetic symbols.
