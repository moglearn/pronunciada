# An aspiration model with no share-alike data (issue #14)

5 December 2026.

## The question

A Korean scoring bundle reads one file whose licence is an open question:
`pronunciada/data/coach/attr_heads.npz`. It was trained on FLEURS speech of all ten languages. For
Italian, Portuguese and Russian the expected sounds it was trained against come from the CC BY-SA
WikiPron lexicons (`docs/LICENSING.md`, open question 4). Korean and Mandarin scoring read only its
aspiration part, to tell ㅋ ㅌ ㅍ ㅊ from ㄱ ㄷ ㅂ ㅈ and Mandarin p t k from b d g.

## What was added

`pronunciada/data/coach/aspirated_head.npz` (8 KB, Apache-2.0): the same aspiration model, trained
by the same rule on seven languages only: English, Mandarin, Japanese, Spanish, French, German and
Korean, 2,500 sounds each from FLEURS train (CC BY 4.0). None of the seven uses a share-alike
lexicon. Script: `bench/coach/fit_aspirated_clean.py`.

It is used when `PRONUNCIADA_PERMISSIVE=1` is set, or when a C++ bundle is exported with
`python scripts/export_cpp_bundle.py --lang ko --permissive`. A Korean bundle built that way holds
no file with an open licence question (`pronunciada/data/LICENSES_SHIPPED.json`).

It is off by default. The published benchmark figures were measured with the original file, and
the default scores are unchanged by this addition (the default Korean and Mandarin C++ bundles are
byte-identical to before).

## How the two compare

The model alone, on FLEURS validation (native sounds, and swaps where the recording has one sound
and the expected text was edited to the other; "caught" = the model sides with the recording):

| | original (ten languages) | new (seven languages) |
|---|---|---|
| Korean native stops classified right | 96.2 % | 95.8 % |
| Mandarin native stops classified right | 98.5 % | 98.4 % |
| Korean swaps caught (240) | 81.3 % | 80.8 % |
| Mandarin swaps caught (240) | 86.3 % | 87.5 % |

In the scorer, the model sets a ceiling on a sound's score. The ceiling's threshold was refitted for
the new model by the rule of `bench/round17/fit.py` on FLEURS validation, then both were run once on
the held-out FLEURS test clips (120 swaps per direction):

| held-out FLEURS test | no ceiling | original | new |
|---|---|---|---|
| Korean: native sounds accepted | 99.54 % | 99.33 % | 99.38 % |
| Korean: aspirated / plain swaps flagged | 5.0 % / 26.7 % | 85.8 % / 97.5 % | 82.5 % / 98.3 % |
| Korean: planted wrong sounds (AUC) | 0.9716 | 0.9714 | 0.9698 |
| Mandarin: native sounds accepted | 99.68 % | 99.59 % | 99.60 % |
| Mandarin: aspirated / plain swaps flagged | 90.0 % / 67.5 % | 100 % / 99.2 % | 98.3 % / 99.2 % |
| Mandarin: planted wrong sounds (AUC) | 0.9841 | 0.9833 | 0.9827 |

The differences are a few items out of 120 in either direction, so the two models are equivalent
within what this test can resolve.

On 60 native FLEURS test recordings per language, switching to the new model changed no sentence
score in either language and no Korean word score. 13 of 1,090 Mandarin character scores moved, by
at most 0.10. Sound scores moved on about one sound in six, by 0.003 on average.

C++ core: `scripts/cpp_parity.py --lang ko --full` with the permissive bundle passes on 60 clips
(largest difference from Python 2.6e-06).

## Limits

- Only the aspiration part was refitted. A Japanese bundle reads the vowel-length part of
  `attr_heads.npz` and a Russian bundle the hard / soft part, which needs Russian data.
- The English, German and Spanish bundles read the shared stress model, which has the same open
  question. This file does not change that.
- This is not legal advice.

Tables: `results/tables/aspirated_head_clean.json`, `results/tables/aspirated_head_clean_caps.json`.
