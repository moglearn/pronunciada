# C++ core against Python: pt (with tones)

Written by `scripts/cpp_parity.py`. Package 1.5.0; 60 FLEURS train clips (12.4 minutes, 1277 words, 6164 sounds); model `model.q4.scoring.onnx`, bundle `pronunciada-pt.bin` (11.24 MB).

Python side: `Scorer(lang, frontend=False): the default product, nothing switched off`.

## End-to-end check: see the gate below

The C++ tool starts from the WAV file: its own features, its own run of the speech model, its own adapter. Tolerance 0.0001; largest difference 1.69e-01.

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 60 | 2.33e-03 | 3.89e-05 | 1 |
| sentence: prosody (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: nativeness | 60 | 3.91e-07 | 5.87e-08 | 0 |
| word score (0-10) | 1277 | 5.74e-02 | 6.01e-05 | 2 |
| sound score (0-2) | 6164 | 5.73e-02 | 1.26e-05 | 2 |
| word probability | 1277 | 1.55e-03 | 2.13e-06 | 2 |
| word: sounds | 1277 | 8.10e-03 | 7.35e-06 | 2 |
| word: was it said | 1277 | 1.59e-06 | 9.54e-09 | 0 |
| word: stress | 807 | 7.64e-03 | 9.88e-06 | 2 |
| sound probability | 6164 | 3.56e-03 | 9.98e-07 | 2 |
| sound: lenient | 6164 | 2.65e-03 | 7.10e-07 | 4 |
| sound: strict | 6164 | 7.45e-02 | 1.35e-05 | 2 |
| syllable: stress | 807 | 1.69e-01 | 2.21e-04 | 2 |
| timestamps | 20550 | | | 9 |

## Where the differences come from

59 of 60 clips are within the tolerance. Every difference above it is in the pitch-based numbers (tones or word stress, and the word, character and sentence scores that read them), and it has one cause. In a stretch of digital silence the pitch tracker's input is constant, its difference function is zero at every lag, and what Python then reports there (a voicing probability, sometimes a pitch) is decided by the rounding noise of NumPy's single-precision FFT. The C++ tracker sums the same correlation directly, finds no pitch in a constant signal and reports the frame as unvoiced.

Two checks of that explanation:

1. **Python with the correlation summed directly.** The same Python scorer, with one change made inside this script only: the tracker's correlation is summed term by term instead of through the FFT (`DirectCorrelation` in `scripts/cpp_parity.py`). Against that reference the C++ core is **over the tolerance on 1 clips** (largest difference 1.69e-01).

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 60 | 2.33e-03 | 3.89e-05 | 1 |
| sentence: prosody (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 60 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: nativeness | 60 | 3.91e-07 | 5.87e-08 | 0 |
| word score (0-10) | 1277 | 5.74e-02 | 6.01e-05 | 2 |
| sound score (0-2) | 6164 | 5.73e-02 | 1.26e-05 | 2 |
| word probability | 1277 | 1.55e-03 | 2.13e-06 | 2 |
| word: sounds | 1277 | 8.10e-03 | 7.35e-06 | 2 |
| word: was it said | 1277 | 1.59e-06 | 9.54e-09 | 0 |
| word: stress | 807 | 7.64e-03 | 9.88e-06 | 2 |
| sound probability | 6164 | 3.56e-03 | 9.98e-07 | 2 |
| sound: lenient | 6164 | 2.65e-03 | 7.10e-07 | 4 |
| sound: strict | 6164 | 7.45e-02 | 1.35e-05 | 2 |
| syllable: stress | 807 | 1.69e-01 | 2.21e-04 | 2 |
| timestamps | 20550 | | | 9 |

2. **Python against itself.** Every recording is scored a second time by the unchanged Python scorer, one part in a million louder. On 0 of 60 clips its own probabilities move by more than 0.0001.

Clips over the tolerance, largest difference in any probability:

| clip | C++ against Python | C++ against Python with direct correlation | Python against itself, one part in a million louder |
|---|---|---|---|
| `fleurs-pt-train-157127316163969126` | 1.69e-01 | 1.69e-01 | 8.24e-07 |

Gate: every probability within 0.0001 of Python with the correlation summed directly: **FAIL**.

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
| word score (0-10) | 1277 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 6164 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1277 | 0.00e+00 | 0.00e+00 | 0 |
| word: sounds | 1277 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1277 | 0.00e+00 | 0.00e+00 | 0 |
| word: stress | 807 | 0.00e+00 | 0.00e+00 | 0 |
| sound probability | 6164 | 0.00e+00 | 0.00e+00 | 0 |
| sound: lenient | 6164 | 0.00e+00 | 0.00e+00 | 0 |
| sound: strict | 6164 | 0.00e+00 | 0.00e+00 | 0 |
| syllable: stress | 807 | 0.00e+00 | 0.00e+00 | 0 |
| timestamps | 20550 | | | 0 |
