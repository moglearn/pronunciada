# Pronunciada · 52 MB vs. the industry

[Watch the one-minute film](Pronunciada-GitHub.mp4)

At 0:22, listen for the L in “float.” The learner leaves it out. Pronunciada scores that word 0.09 and gives the L the lowest score of its four sounds.

One 52 MB speech model handles ten languages. It runs offline on a phone CPU and scores individual words and sounds.

```sh
pip install pronunciada
```

Read the [quickstart](https://github.com/moglearn/pronunciada#quick-start) and download the model once. After setup, scoring works offline.

## The numbers in the film

We compared Pronunciada with Microsoft Azure, Chivox, TonePerfect, Lingolix and both OpenPronounce 1.1 models. For each matchup, we scored the same recordings and checked each metric on the same data.

Pronunciada led on **153 of 163** metric comparisons. Counting statistically significant differences at p < 0.05, the record was **119 wins and 0 losses**. The other 44 comparisons were inconclusive.

| Opponent | Metrics led | Significant wins | Significant losses |
| --- | ---: | ---: | ---: |
| Microsoft Azure | 27 of 29 | 22 | 0 |
| Chivox | 17 of 18 | 17 | 0 |
| TonePerfect | 19 of 19 | 14 | 0 |
| Lingolix | 11 of 12 | 10 | 0 |
| OpenPronounce | 54 of 58 | 37 | 0 |
| OpenPronounce distilled | 25 of 27 | 19 | 0 |

[Benchmark report](https://pronunciada.dev/benchmarks/) · [All 163 comparisons](Metrics.csv) · [Methods and limitations](https://pronunciada.dev/benchmarks/method/)

## On-device speed

In a [test app on an iPhone 17 Pro Max](https://github.com/moglearn/pronunciada/blob/main/docs/CPP_PHONE_MEASUREMENT.md#an-iphone-measured-5-december-2026), the first four-thread run scored speech **39× faster than real time** with an **84 ms** median per sentence.

We timed all three local models on the same 200 English recordings, averaging 3.4 seconds each. With six CPU threads on an Apple M3 Pro, Pronunciada scored a sentence in **51 ms** at the median and processed speech **65× faster than real time**.

| Model | Median per sentence | Audio processed per second |
| --- | ---: | ---: |
| Pronunciada | 51 ms | 65 seconds |
| OpenPronounce distilled | 129 ms | 26 seconds |
| OpenPronounce | 725 ms | 4.6 seconds |

[Timing results and settings](https://github.com/moglearn/pronunciada/blob/main/results/learner_benchmark.md#added-on-5-december-2026-timing-at-six-threads-after-a-faster-pitch-tracker)

## Research update · Finding where each sound starts and ends

To give feedback on a single sound, it helps to know exactly where it falls in the recording. In our [forced alignment proposal for sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/issues/4406), we added a small model that refines ZIPA’s timing estimates.

On isolated words from **41 languages held out of training**, the refiner improved the share of sound boundaries within 20 ms of human labels in **40 of 41** languages compared with ZIPA alone. That run covered 2,000 words and 7,943 speech sounds.

In a separate [sentence evaluation](https://github.com/k2-fsa/sherpa-onnx/issues/4406#issuecomment-7657622514), the updated aligner matched Montreal Forced Aligner on English within the margin of error and came out **2.8 percentage points ahead in Mandarin**. The 41-language study measured sound timing on isolated words. Pronunciada currently grades pronunciation in ten languages.

[Boundary measurements](https://github.com/moglearn/pronunciada/blob/main/results/align_boundaries.md) · [Held-out language evaluation](https://github.com/k2-fsa/sherpa-onnx/issues/4406#issuecomment-7491437628)

*Film audio includes excerpts from [speechocean762](https://openslr.org/101/) by Zhang et al. and [Google FLEURS](https://huggingface.co/datasets/google/fleurs) by Conneau et al. The recordings were trimmed, equalized and mixed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The PyPI figure includes mirror downloads.*
