# C++ core against Python: de (with tones)

Written by `scripts/cpp_parity.py`. Package 1.5.0; 60 FLEURS train clips (10.9 minutes, 1305 words, 6660 sounds); model `model.q4.scoring.onnx`, bundle `pronunciada-de.bin` (11.83 MB).

Python side: `Scorer(lang, frontend=False): the default product, nothing switched off`.

## End-to-end check: see the gate below

The C++ tool starts from the WAV file: its own features, its own run of the speech model, its own adapter. Tolerance 0.0001; largest difference 1.22e-06.

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 60 | 1.41e-07 | 4.93e-09 | 0 |
| sentence: nativeness | 60 | 3.71e-07 | 7.94e-08 | 0 |
| word score (0-10) | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 6660 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1305 | 7.45e-07 | 2.21e-08 | 0 |
| word: sounds | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1305 | 3.07e-07 | 5.41e-09 | 0 |
| word: stress | 724 | 9.43e-07 | 2.03e-08 | 0 |
| sound probability | 6660 | 7.15e-07 | 6.49e-09 | 0 |
| sound: lenient | 6660 | 5.89e-07 | 2.16e-09 | 0 |
| sound: strict | 6660 | 3.40e-07 | 1.38e-09 | 0 |
| syllable: stress | 724 | 1.22e-06 | 8.18e-08 | 0 |
| timestamps | 21084 | | | 0 |

## Where the differences come from

60 of 60 clips are within the tolerance. Every difference above it is in the pitch-based numbers (tones or word stress, and the word, character and sentence scores that read them), and it has one cause. In a stretch of digital silence the pitch tracker's input is constant, its difference function is zero at every lag, and what Python then reports there (a voicing probability, sometimes a pitch) is decided by the rounding noise of NumPy's single-precision FFT. The C++ tracker sums the same correlation directly, finds no pitch in a constant signal and reports the frame as unvoiced.

Two checks of that explanation:

1. **Python with the correlation summed directly.** The same Python scorer, with one change made inside this script only: the tracker's correlation is summed term by term instead of through the FFT (`DirectCorrelation` in `scripts/cpp_parity.py`). Against that reference the C++ core is **within the tolerance on all 60 clips** (largest difference 1.22e-06).

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 60 | 1.41e-07 | 4.93e-09 | 0 |
| sentence: nativeness | 60 | 3.71e-07 | 7.94e-08 | 0 |
| word score (0-10) | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 6660 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1305 | 7.45e-07 | 2.21e-08 | 0 |
| word: sounds | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1305 | 3.07e-07 | 5.41e-09 | 0 |
| word: stress | 724 | 9.43e-07 | 2.03e-08 | 0 |
| sound probability | 6660 | 7.15e-07 | 6.49e-09 | 0 |
| sound: lenient | 6660 | 5.89e-07 | 2.16e-09 | 0 |
| sound: strict | 6660 | 3.40e-07 | 1.38e-09 | 0 |
| syllable: stress | 724 | 1.22e-06 | 8.18e-08 | 0 |
| timestamps | 21084 | | | 0 |

2. **Python against itself.** Every recording is scored a second time by the unchanged Python scorer, one part in a million louder. On 0 of 60 clips its own probabilities move by more than 0.0001.

Gate: every probability within 0.0001 of Python with the correlation summed directly: **PASS**.

## How far this configuration is from the default product

Python against Python: the configuration above compared with `Scorer(lang, frontend=False)` and nothing switched off. "Over the tolerance" counts values that differ by more than 0.0001.

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: nativeness | 60 | 0.00e+00 | 0.00e+00 | 0 |
| word score (0-10) | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 6660 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| word: sounds | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1305 | 0.00e+00 | 0.00e+00 | 0 |
| word: stress | 724 | 0.00e+00 | 0.00e+00 | 0 |
| sound probability | 6660 | 0.00e+00 | 0.00e+00 | 0 |
| sound: lenient | 6660 | 0.00e+00 | 0.00e+00 | 0 |
| sound: strict | 6660 | 0.00e+00 | 0.00e+00 | 0 |
| syllable: stress | 724 | 0.00e+00 | 0.00e+00 | 0 |
| timestamps | 21084 | | | 0 |
