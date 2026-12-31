# Pronunciada · One Missing L

## Credits

Moglearn · 66 seconds · Cut 30

The adult English learner recording comes from [speechocean762](https://openslr.org/101/), Zhang et al. (2021). The replay is taken from the same recording. The Spanish, Japanese and Korean excerpts come from [Google FLEURS](https://huggingface.co/datasets/google/fleurs), Conneau et al. (2022). All four excerpts came via [Pronunciada’s published samples](https://pronunciada.dev/samples/). They are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and were trimmed, resampled, equalized, noise-reduced, levelled and mixed for this film.

Google Gemini 3.8 Flash TTS generated Charon’s narration and Achird’s separate reference word, “float.” The original learner speaks at the start. The corrected example at the end uses a different voice.

The new score uses electric piano, picked strings, bass, brushed percussion and synthesized sound effects. The three closing notes are D, A and E. The mark belongs to Pronunciada. The mountain wallpaper was generated for the film. The typefaces are Geist, Geist Mono and a subset of Noto Sans CJK JP. The source package includes both font licenses.

The comparison uses the [Microsoft Azure symbol](https://commons.wikimedia.org/wiki/File:Microsoft_Azure.svg) and the marks of [Chivox](https://www.chivox.com/en/brand-mark-transparent.png), [TonePerfect](https://toneperfect.app/press/toneperfect-icon-512.png), [Lingolix](https://lingolix.com/icons/logo.svg) and [OpenPronounce](https://github.com/OpenPronounce). Their names and marks belong to their respective owners. Their inclusion implies no endorsement.

## What the film measures

**The missing L.** The original annotations identify the missing sound. Pronunciada 2.1.0 scored “float” at 0.3046 in the learner sentence and 1.00 in the separate reference recording. In the learner’s word the /l/ got 0.43 and the vowel after it 0.27. The numbers under words are estimated probabilities of acceptable pronunciation. The opening replay comes from the final word of the same sentence. The Spanish, Japanese and Korean words were scored inside their full sentences.

**One model.** The [31 MB figure](https://github.com/moglearn/pronunciada/blob/main/results/addon.md) covers Ciada’s 10 MB speech model and Pronunciada’s 20 MB add-on, shared by all 35 languages. With dictionaries and language files the installation takes about 108 MB. Nothing is downloaded when it runs.

**Speed.** [Both speeds](https://github.com/moglearn/pronunciada/blob/main/results/second_listen.md#speed) were measured on an Apple M3 Pro. One recording at a time, on six CPU threads, the median sentence takes 36 ms, and the average speed is 73 times real time. Twelve recordings at once, over the 2.7 hours of the speechocean762 test, ran at 224 times real time. At that rate an hour of speech takes 16 seconds.

**Accuracy.** The [benchmark](https://pronunciada.dev/benchmarks/) compares paired metrics on learner speech across six languages. A metric can cover a specific dataset, scoring unit and opponent. Multiple comparisons can use the same recordings. The chart groups the full and distilled versions of OpenPronounce under one name. See the [method](https://pronunciada.dev/benchmarks/method/) and [all 163 comparisons](Metrics.csv). A clear winner means a difference at p < 0.05 under the project’s reporting convention.

| Comparison | Pronunciada wins | Inconclusive | Opponent wins |
| --- | ---: | ---: | ---: |
| Microsoft Azure | 23 | 6 | 0 |
| OpenPronounce | 55 | 30 | 0 |
| Chivox | 17 | 1 | 0 |
| TonePerfect | 18 | 1 | 0 |
| Lingolix | 9 | 3 | 0 |
| **Total** | **122** | **41** | **0** |

**Adoption.** The [PyPI Stats](https://pypistats.org/api/packages/pronunciada/overall) snapshot totals 20,748 downloads over the 42 days from November 17 through December 28, 2026. The count includes mirrors and automated retrievals. Without mirrors it is 11,293. A person can account for multiple downloads. Moglearn supplied the list of apps using the software — Moglearn, Nihongo Go Academy and Phonimo.
