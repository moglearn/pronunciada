# Pronunciada for Pipecat

[![Pronunciada for Pipecat. Watch the 42-second demo.](Pronunciada-Pipecat.png)](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4)

**[Watch or download the 42-second MP4](https://raw.githubusercontent.com/moglearn/pronunciada/refs/heads/media/films/pipecat/Pronunciada-Pipecat.mp4)** · [Captions](Pronunciada-Pipecat.srt) · [Example](demo.py) · [Recorded events and scores](capture/run.json) · [Moglearn’s integration](https://github.com/moglearn/pronunciada/tree/main/integrations/pipecat-pronunciada)

A Pipecat voice tutor asks a learner to repeat a sentence. The learner interrupts the tutor and leaves out the L in “float.” Pronunciada scores the turn locally, and the tutor responds with a practice tip.

| In the film | What to look for |
| --- | --- |
| 0:03 | `PronunciadaProcessor` follows voice activity detection. |
| 0:07 | `set_reference()` sets the text for one turn. |
| 0:11 | The tutor starts speaking. The learner recording enters the pipeline in 20 ms chunks, with a shorter final chunk. |
| 0:14 | Silero detects the learner. The demo bot broadcasts an `InterruptionFrame`. Pipecat stops the remaining prompt audio. |
| 0:16 | `end_on_vad=True` triggers local scoring on `VADUserStoppedSpeakingFrame`. |
| 0:18 | The bot receives a `PronunciationResultFrame` and selects a response based on the lowest-scoring word and sound. |
| 0:21 | The returned scores appear word by word. The sentence scored 0.75 and “float” scored 0.11. |
| 0:27 | Listen to both versions of “float.” The /l/ scored 0.25, the lowest of the four sounds. |
| 0:32 | The event log confirms 172 input audio frames passed through unchanged and one result arrived. |

## Reproduce the turn

The learner is a real recorded speaker. Both tutor lines are prerecorded synthetic speech. This is a recorded pipeline run visualized with synchronized graphics. The upper and lower tracks show the actual tutor output and learner input. During the exchange, the timeline uses elapsed time from the start of the prompt. Pronunciada supplies the scores. The example app handles interruptions and chooses the spoken tip.

Use Python 3.12. The processor, its original example, license and tests are a snapshot of [pipecat-pronunciada 0.1.0 at 5d07951](https://github.com/moglearn/pronunciada/tree/5d079516782544fb573a5f182f5558bb25aef115/integrations/pipecat-pronunciada). The following commands install that snapshot from this directory. Pipecat 1.18.0 and Pronunciada 1.3.1 were used for the recording.

```sh
git clone --depth 1 --single-branch --branch media/films --sparse https://github.com/moglearn/pronunciada.git pronunciada-films
cd pronunciada-films
git sparse-checkout set pipecat
cd pipecat
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
```

No microphone or API key is required. The first run needs a connection to fetch model files. A run takes about the duration of the conversation plus model initialization. The program writes `build/run.json` and three WAVs. It checks that Pipecat cuts the prompt short, each input byte reaches the bot, and the event callback and downstream frame agree on one result. Listen to the two output WAVs to hear the cut and response. Runtime varies by machine.

To run the original integration tests from here, use the same environment.

```sh
python -m pip install pytest pytest-asyncio
PRONUNCIADA_TEST_CLIP=assets/learner.wav python -m pytest -q processor/tests
```

In this example, the learner audio is resampled to 16 kHz and Silero determines the turn boundary. The repository’s separate file example submits the full recording. Its scores can differ slightly. The L omission is also marked in the human annotations for the source recording.

## Rebuild the film

The frozen inputs in `capture/` keep later runs from changing the edited timing. The Python renderer reads the result values, event times and recordings from that folder. The spoken exchange plays at its recorded speed. The two short word replays later in the video are excerpts. The terminal view presents selected lines from the trace.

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
