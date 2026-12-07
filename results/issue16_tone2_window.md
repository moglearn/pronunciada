# Issue 16: tone 2 heard as tone 3 on one-syllable Mandarin prompts (2026-12-07)

[moglearn/pronunciada#16](https://github.com/moglearn/pronunciada/issues/16) tested 1.2.0 on a
full table of citation syllables read by two native speakers and reports three things:

1. female tone 2 is heard as tone 3 on a third of the clips, because the syllable window ends long
   before the voice does;
2. 44 male tone 4 clips are heard as tone 3 where the voice ends in a creak and the pitch tracker
   follows it down an octave;
3. 10 of 2,765 clean clips get the "none of the text's sounds was heard" zero.

The reporter attached 1,327 of the recordings (every tone 2 and tone 3 clip of both speakers, the 44
tone 4 clips of point 2 and one tone 1 clip). They are used here for evaluation only. Nothing was
fitted on them. The current code reproduces the reported figures on them exactly.

## What changed (one-syllable Mandarin prompts only)

The model of `pronunciada/prosody/isolated.py` is now version 2:

- **The window ends with the voice.** The alignment puts a long vowel on one or two frames, so the
  window of a 0.5 s citation syllable ended up to 0.4 s early and the sequence tone model saw only
  the start of the rise. The window's end now moves to the end of the voiced stretch.
- **Five more inputs**: the pitch level of the contour (first fifth, last fifth, highest, lowest,
  median, in semitones above 100 Hz).
- **Fitted again** on the same recordings as before (AISHELL-3 train speakers, last syllable cut out;
  Common Voice zh-CN one-character clips, dev-half speakers), same model size, same calibration rule
  (wrong tones accepted as often as by the sequence model on the training clips).
- The model's inputs are rounded to six decimals, so that the Python library and the C++ core take
  the same branch where a flat contour gives a difference that is 0 up to rounding error.

Moving the window without fitting again was the reporter's ablation and ours in issue 12: it fixes
tone 2 and breaks tone 3. Fitted together they both hold.

## Results

Pass = `tone_prob` at least 0.5 for the tone that was said. Top-1 = the tone heard is the tone said.

**The issue's recordings** (scored end to end with the library, strictness 0.5):

| | clips | pass, 1.2.0 | pass, now | top-1, 1.2.0 | top-1, now |
|---|---|---|---|---|---|
| tone 2, female | 294 | 70.4 % | **92.2 %** | 65.3 % | 87.4 % |
| tone 2, male | 293 | 95.6 % | 98.6 % | 94.9 % | 98.3 % |
| tone 3, female | 347 | 90.5 % | 89.3 % | 87.3 % | 85.0 % |
| tone 3, male | 348 | 85.3 % | 91.4 % | 84.2 % | 89.9 % |
| tone 4, male, the 44 creak clips | 44 | 43.2 % | 25.0 % | 0 % | 15.9 % |

**Recordings held out from the fit** (the model alone, same calibration rule):

| | clips | flagged, 1.2.0 | flagged, now | wrong tone accepted | AUC |
|---|---|---|---|---|---|
| Common Voice one-character clips, test-half speakers | 4,902 | 19.5 % | 18.3 % | 9.0 % → 8.9 % | 0.937 → 0.943 |
| AISHELL-3 test speakers, last syllable cut out | 625 | 29.0 % | 28.3 % | 13.6 % → 13.7 % | 0.884 → 0.885 |

Both held-out sets and the issue's recordings were looked at while choosing between the variants
below, so none of them is a blind test of the final choice.

## Tried and not used

- **Undoing octave steps in the contour** (point 2). On the 44 clips the raw contour is a fall of 16
  to 20 semitones and the sequence model already says tone 4 (0.53 to 0.81). Undoing the step
  flattens the contour and made nothing better.
- **Simulated creak**: tone 4 training clips again with the pitch of their last 25 to 60 % halved.
  The 44 clips passed 55 to 70 % of the time, but female tone 2 fell from 96 % to 89 to 93 % and the
  Common Voice clips were flagged one point more often. A wash, so it is not in.
- **Moving the nucleus end too**: worse on every set.

## Still open

- **Tone 4 ending in creak** (point 2). The training recordings hold no falling tone of that size,
  and a fall into creak looks like the low third tone to a model that hears one syllable and does
  not know the speaker's range. This needs real examples: the full table (tones 1 and 4 too), with
  permission to train on it. The 44 attached clips are the failures only; training on them alone
  would teach the model that every creaky ending is tone 4.
- **Point 3, 10 clean clips zeroed.** They are cut so tight to the voice that the audio check has no
  quiet frame to read a noise floor from and calls them noisy, which switches off the guard that
  keeps clear speech from being zeroed; the speech model itself hears little in them (nine are male
  third tones in creak). Letting such clips through on the strength of the waveform was tried: short
  cuts of the animal-noise recording of issue 13 then score up to 0.93 against a one-syllable prompt.
  The waveform cannot tell a creaky syllable from a voiced noise of the same length, so the rule
  stays as it is. A margin of 0.15 s or more of room tone around the syllable avoids it.

Scripts: `bench/prosody/issue16/` (`capture3.py`, `head2.py`, `export_head2.py`).
