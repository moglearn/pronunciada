# C++ core against the Python package: ten languages

Every language against the default product (`Scorer(lang, frontend=False)`, nothing switched off), 60 FLEURS train clips each, from the WAV file (the C++ tool's own features, speech model and adapter). Compared: the sentence probability, the four sentence scores and nativeness; per word the probability, its parts (sounds, was it said, tone, stress, length) and the 0-10 score; per syllable the tone, stress and character scores; per sound the probability, its lenient and strict forms, the 0-2 score and the length probability; every timestamp and "heard instead". Tolerance 1e-4.

The reference is Python with one change made inside `scripts/cpp_parity.py` only: the pitch tracker's correlation summed directly instead of through NumPy's single-precision FFT, whose rounding noise decides the pitch in digital silence (see `results/cpp_parity_zh.md`). The column "against the unchanged package" is the comparison without that change; "Python unstable" counts the clips on which the unchanged package itself moves by more than 1e-4 when the recording is one part in a million louder.

| language | clips | values compared | largest difference | values over 1e-4 | clips within 1e-4 of the unchanged package | Python unstable |
|---|---|---|---|---|---|---|
| English | 60 | 28,878 | 1.0e-06 | none | 60 of 60 | 1 |
| German | 60 | 33,668 | 1.2e-06 | none | 60 of 60 | 0 |
| Spanish | 60 | 37,572 | 2.6e-06 | none | 60 of 60 | 2 |
| French | 60 | 29,272 | 8.9e-07 | none | 60 of 60 | 0 |
| Italian | 60 | 35,768 | 1.4e-05 | none | 60 of 60 | 0 |
| Japanese | 60 | 36,953 | 1.8e-06 | none | 60 of 60 | 2 |
| Korean | 60 | 29,452 | 2.6e-06 | none | 60 of 60 | 0 |
| Portuguese | 60 | 31,798 | 1.9e-06 | none | 60 of 60 | 0 |
| Russian | 60 | 32,880 | 2.4e-06 | none | 60 of 60 | 7 |
| Mandarin | 60 | 29,985 | 1.7e-06 | none | 60 of 60 | 1 |
| French, short clips (carrier recordings) | 30 | 1,280 | 4.3e-07 | none | 30 of 30 | 3 |
| Spanish, prompts with numbers | 40 | 26,838 | 1.5e-06 | none | 40 of 40 | 3 |

The runs above are package 1.5.0 (23 December 2026), with its second scoring network on both sides. Both sides use the same number of threads: ONNX Runtime adds in another order on another number of threads, and in five of these runs one or two clips differed by up to 0.2 on one value when the two sides did not match. The 20 `extended` languages and the IPA tier have their own checks (`docs/CPP_PORT.md`, `results/cpp_parity_ipa.md`).

## The five values that were over 1e-4 before 29 November, evening

The first full run had one value over the tolerance in five places (table below). The C++ posteriors put into Python gave the C++ numbers on every one (`scripts/cpp_flip_check.py`), so the difference was in the frame posteriors. Comparing each stage on these clips found where: the features and the speech model's output are bit-identical between the C++ tool (ONNX Runtime 1.28.2) and the Python package (ONNX Runtime 1.32.0); the whole difference came from the adapter's matrix product, which NumPy hands to Apple's Accelerate library and the C++ adapter summed in another order. An earlier version of this page blamed the ONNX Runtime versions; that was wrong.

On Apple systems the C++ adapter now calls the same Accelerate routine (`cblas_sgemm`, build option `PRONUNCIADA_USE_ACCELERATE`, on by default), its posteriors are bit-identical to Python's, and the table above has no value over the tolerance. Builds for other systems (WebAssembly, Android, Linux) keep the portable product and can differ from Python in the last bits of a posterior, as these five values did.

| clip | value | before the fix | after |
|---|---|---|---|
| `fleurs-de-train-13993343083184598341` | a sound's 0-2 score | 5.4e-4 | within 1e-4 |
| `fleurs-fr-train-1221853642798676695` | a sound's 0-2 score | 1.1e-3 | within 1e-4 |
| `fleurs-ru-train-11537573224966048001` | a vowel's probability | 2.1e-4 | within 1e-4 |
| `fleurs-ja-train-16839407793754876766` | a sound's length probability | 6.3e-3 | within 1e-4 |
| `fleurs-es-train-10063558363705353521` (numbers) | a sound's probability | 1.4e-4 | within 1e-4 |

Per-language reports: `results/cpp_parity_<lang>.md`.

## 5 December: short prompts

`scripts/cpp_parity.py --full --clips 30`, package 1.1.7 plus the short-prompt changes. Largest difference from Python on any value:

| check | options | clips | largest difference | within 1e-4 |
|---|---|---|---|---|
| French, one word | `--short 1.0 --words 1` | 30 | 2.6e-07 | 30 of 30 |
| English, one word, lead-in recordings on | `--short 1.0 --words 1 --lead-in` | 30 | 2.9e-06 | 30 of 30 |
| Mandarin, one word, lead-in recordings on | `--short 1.0 --words 1 --lead-in` | 30 | 5.5e-07 | 30 of 30 |
| Japanese, two words, lead-in recordings on | `--short 1.0 --words 2 --lead-in` | 30 | 6.7e-07 | 30 of 30 |
| Mandarin, one syllable (Common Voice one-character recordings) | `--manifest` | 120 | 8.2e-04 (one tone probability) | 119 of 120 |
| English, German, Mandarin full sentences | | 30 each | 1.3e-06 | all |
