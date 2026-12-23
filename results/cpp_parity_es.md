# C++ core against Python: es (with tones)

Written by `scripts/cpp_parity.py`. Package 1.5.0; 60 FLEURS train clips (11.3 minutes, 1491 words, 7385 sounds); model `model.q4.scoring.onnx`, bundle `pronunciada-es.bin` (12.20 MB).

Python side: `Scorer(lang, frontend=False): the default product, nothing switched off`.

## End-to-end check: see the gate below

The C++ tool starts from the WAV file: its own features, its own run of the speech model, its own adapter. Tolerance 0.0001; largest difference 2.63e-06.

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: nativeness | 60 | 1.31e-07 | 3.22e-08 | 0 |
| word score (0-10) | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 7385 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1491 | 1.11e-06 | 9.66e-09 | 0 |
| word: sounds | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1491 | 7.25e-07 | 3.02e-09 | 0 |
| word: stress | 854 | 1.03e-06 | 2.89e-08 | 0 |
| sound probability | 7385 | 7.64e-07 | 2.92e-09 | 0 |
| sound: lenient | 7385 | 1.63e-19 | 2.46e-20 | 0 |
| sound: strict | 7385 | 1.63e-19 | 2.46e-20 | 0 |
| syllable: stress | 854 | 2.63e-06 | 1.32e-07 | 0 |
| timestamps | 24208 | | | 0 |

## Where the differences come from

60 of 60 clips are within the tolerance. Every difference above it is in the pitch-based numbers (tones or word stress, and the word, character and sentence scores that read them), and it has one cause. In a stretch of digital silence the pitch tracker's input is constant, its difference function is zero at every lag, and what Python then reports there (a voicing probability, sometimes a pitch) is decided by the rounding noise of NumPy's single-precision FFT. The C++ tracker sums the same correlation directly, finds no pitch in a constant signal and reports the frame as unvoiced.

Two checks of that explanation:

1. **Python with the correlation summed directly.** The same Python scorer, with one change made inside this script only: the tracker's correlation is summed term by term instead of through the FFT (`DirectCorrelation` in `scripts/cpp_parity.py`). Against that reference the C++ core is **within the tolerance on all 60 clips** (largest difference 2.63e-06).

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: nativeness | 60 | 1.31e-07 | 3.22e-08 | 0 |
| word score (0-10) | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 7385 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1491 | 1.11e-06 | 9.66e-09 | 0 |
| word: sounds | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1491 | 7.25e-07 | 3.02e-09 | 0 |
| word: stress | 854 | 1.03e-06 | 2.89e-08 | 0 |
| sound probability | 7385 | 7.64e-07 | 2.92e-09 | 0 |
| sound: lenient | 7385 | 1.63e-19 | 2.46e-20 | 0 |
| sound: strict | 7385 | 1.63e-19 | 2.46e-20 | 0 |
| syllable: stress | 854 | 2.63e-06 | 1.32e-07 | 0 |
| timestamps | 24208 | | | 0 |

2. **Python against itself.** Every recording is scored a second time by the unchanged Python scorer, one part in a million louder. On 2 of 60 clips its own probabilities move by more than 0.0001, by up to 0.0003.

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
| word score (0-10) | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 7385 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| word: sounds | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1491 | 0.00e+00 | 0.00e+00 | 0 |
| word: stress | 854 | 0.00e+00 | 0.00e+00 | 0 |
| sound probability | 7385 | 0.00e+00 | 0.00e+00 | 0 |
| sound: lenient | 7385 | 0.00e+00 | 0.00e+00 | 0 |
| sound: strict | 7385 | 0.00e+00 | 0.00e+00 | 0 |
| syllable: stress | 854 | 0.00e+00 | 0.00e+00 | 0 |
| timestamps | 24208 | | | 0 |
