# C++ core against Python: es (with tones)

Written by `scripts/cpp_parity.py`. Package 1.5.0; 40 FLEURS train clips (8.2 minutes, 1054 words, 5273 sounds); model `model.q4.scoring.onnx`, bundle `pronunciada-es.bin` (12.20 MB).

Python side: `Scorer(lang, frontend=False): the default product, nothing switched off`.

Words re-scored against their other readings (round 20) by the Python side: 1.

## End-to-end check: see the gate below

The C++ tool starts from the WAV file: its own features, its own run of the speech model, its own adapter. Tolerance 0.0001; largest difference 3.98e-04.

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 40 | 1.13e-07 | 5.03e-09 | 0 |
| sentence: nativeness | 40 | 2.88e-07 | 5.96e-08 | 0 |
| word score (0-10) | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 5273 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1054 | 8.96e-07 | 1.16e-08 | 0 |
| word: sounds | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1054 | 1.77e-06 | 6.72e-09 | 0 |
| word: stress | 625 | 1.26e-06 | 3.30e-08 | 0 |
| sound probability | 5273 | 8.81e-05 | 2.13e-08 | 0 |
| sound: lenient | 5273 | 3.98e-04 | 7.54e-08 | 1 |
| sound: strict | 5273 | 1.63e-19 | 3.41e-20 | 0 |
| syllable: stress | 625 | 1.41e-06 | 1.27e-07 | 0 |
| timestamps | 17300 | | | 0 |

## Where the differences come from

39 of 40 clips are within the tolerance. Every difference above it is in the pitch-based numbers (tones or word stress, and the word, character and sentence scores that read them), and it has one cause. In a stretch of digital silence the pitch tracker's input is constant, its difference function is zero at every lag, and what Python then reports there (a voicing probability, sometimes a pitch) is decided by the rounding noise of NumPy's single-precision FFT. The C++ tracker sums the same correlation directly, finds no pitch in a constant signal and reports the frame as unvoiced.

Two checks of that explanation:

1. **Python with the correlation summed directly.** The same Python scorer, with one change made inside this script only: the tracker's correlation is summed term by term instead of through the FFT (`DirectCorrelation` in `scripts/cpp_parity.py`). Against that reference the C++ core is **over the tolerance on 1 clips** (largest difference 3.98e-04).

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 40 | 1.13e-07 | 5.03e-09 | 0 |
| sentence: nativeness | 40 | 2.88e-07 | 5.96e-08 | 0 |
| word score (0-10) | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 5273 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1054 | 8.96e-07 | 1.16e-08 | 0 |
| word: sounds | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1054 | 1.77e-06 | 6.72e-09 | 0 |
| word: stress | 625 | 1.26e-06 | 3.30e-08 | 0 |
| sound probability | 5273 | 8.81e-05 | 2.13e-08 | 0 |
| sound: lenient | 5273 | 3.98e-04 | 7.54e-08 | 1 |
| sound: strict | 5273 | 1.63e-19 | 3.41e-20 | 0 |
| syllable: stress | 625 | 1.41e-06 | 1.27e-07 | 0 |
| timestamps | 17300 | | | 0 |

2. **Python against itself.** Every recording is scored a second time by the unchanged Python scorer, one part in a million louder. On 4 of 40 clips its own probabilities move by more than 0.0001, by up to 0.0019.

Clips over the tolerance, largest difference in any probability:

| clip | C++ against Python | C++ against Python with direct correlation | Python against itself, one part in a million louder |
|---|---|---|---|
| `fleurs-es-train-10153098544070867875` | 3.98e-04 | 3.98e-04 | 3.98e-04 |

Gate: every probability within 0.0001 of Python with the correlation summed directly: **FAIL**.

## How far this configuration is from the default product

Python against Python: the configuration above compared with `Scorer(lang, frontend=False)` and nothing switched off. "Over the tolerance" counts values that differ by more than 0.0001.

| output | values | largest difference | mean difference | over the tolerance |
|---|---|---|---|---|
| sentence probability | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: accuracy (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: fluency (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: prosody (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: total (0-1) | 40 | 0.00e+00 | 0.00e+00 | 0 |
| sentence: nativeness | 40 | 0.00e+00 | 0.00e+00 | 0 |
| word score (0-10) | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| sound score (0-2) | 5273 | 0.00e+00 | 0.00e+00 | 0 |
| word probability | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| word: sounds | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| word: was it said | 1054 | 0.00e+00 | 0.00e+00 | 0 |
| word: stress | 625 | 0.00e+00 | 0.00e+00 | 0 |
| sound probability | 5273 | 0.00e+00 | 0.00e+00 | 0 |
| sound: lenient | 5273 | 0.00e+00 | 0.00e+00 | 0 |
| sound: strict | 5273 | 0.00e+00 | 0.00e+00 | 0 |
| syllable: stress | 625 | 0.00e+00 | 0.00e+00 | 0 |
| timestamps | 17300 | | | 0 |
