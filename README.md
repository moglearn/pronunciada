<p align="center">
  <a href="https://pronunciada.dev/">
    <picture>
      <source media="(max-width: 610px), (min-width: 768px) and (max-width: 872px)" srcset="docs/assets/readme-compact-35.jpg">
      <img src="docs/assets/readme-cover-35.jpg" width="100%" alt="Pronunciada — On-device pronunciation scoring in 35 languages with a 52 MB model">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://pypi.org/project/pronunciada/"><img src="https://img.shields.io/pypi/v/pronunciada?label=PyPI&amp;logo=pypi&amp;logoColor=white&amp;labelColor=121c31&amp;color=2455ab" alt="Latest PyPI version"></a>
  <a href="https://github.com/moglearn/pronunciada/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/moglearn/pronunciada/ci.yml?branch=main&amp;label=CI&amp;labelColor=121c31&amp;color=147969" alt="Test status"></a>
  <a href="https://github.com/moglearn/pronunciada/commits/main/pronunciada/data"><img src="https://img.shields.io/github/last-commit/moglearn/pronunciada/main?path=pronunciada%2Fdata&amp;label=model%20data&amp;labelColor=121c31&amp;color=2455ab" alt="Last update to the model data"></a>
  <a href="https://pepy.tech/projects/pronunciada"><img src="https://img.shields.io/pepy/dt/pronunciada?label=downloads&amp;labelColor=121c31&amp;color=2455ab" alt="Total PyPI downloads"></a>
  <a href="https://github.com/moglearn/pronunciada/tree/badges"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmoglearn%2Fpronunciada%2Fbadges%2Fclones.json" alt="GitHub clones since November 30, 2026"></a>
</p>

<p align="center">
  <strong><a href="https://pronunciada.dev/demo/">Demo</a></strong> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#accuracy">Results</a> ·
  <a href="https://pronunciada.dev/docs/">Docs</a>
</p>

**Pronunciada** scores each sound, word and sentence offline from a recording and its transcript.

https://github.com/user-attachments/assets/4ee4bb96-5a3f-40f0-aa7a-69de84f8182f

<picture>
  <source media="(max-width: 558px), (min-width: 768px) and (max-width: 832px)" srcset="docs/assets/readme-metrics-80x-compact.jpg">
  <source media="(max-width: 1160px)" srcset="docs/assets/readme-metrics-80x-medium.jpg">
  <img src="docs/assets/readme-metrics-80x.jpg" width="100%" alt="128 significant wins and no significant losses on learner speech. First for sentence accuracy among the systems we tested on speechocean762 and OMPAL. 80 times real time on an Apple M3 Pro CPU.">
</picture>

## Accuracy

We ranked seven systems in English and four in Mandarin by how closely their sentence accuracy scores matched human ratings. The chart covers [all 163 paired tests on learner speech](https://pronunciada.dev/benchmarks/).

<picture>
  <source media="(max-width: 660px), (min-width: 768px) and (max-width: 920px)" srcset="docs/assets/chart-headtohead-128-compact.png">
  <img src="docs/assets/chart-headtohead-128-3.png" width="100%" alt="Significant wins out of comparisons on learner speech. OpenPronounce 43 of 58, Azure 22 of 29, OpenPronounce distilled 21 of 27, TonePerfect 17 of 19, Chivox 16 of 18, Lingolix 9 of 12. Of 163 tests, 128 were wins, 35 showed no significant difference and none were losses.">
</picture>

<details>
<summary>Rankings on four benchmarks</summary>

| Dataset | Rank | Top two scores |
| --- | ---: | ---: |
| speechocean762 | 1/7 | **0.801** vs 0.766 |
| OMPAL | 1/4 | **0.696** vs 0.424 |
| L2-ARCTIC | 1/4 | **0.773** vs 0.753 |
| EpaDB | 1/4 | **0.754** vs 0.741 |

- **Sentence accuracy** measures agreement with human ratings (Pearson correlation). We tested 2,500 English recordings on speechocean762 and 663 Mandarin recordings on OMPAL. TonePerfect returned 2,496 English scores, so we compared it on those recordings.
- **Sound errors** use ROC AUC on L2-ARCTIC and EpaDB. This measures how well each system separates correct sounds from mistakes. The figures are for Pronunciada's 0–1 [`score`](docs/SCORES.md). Its pass-or-fail `prob` ranks sounds less well here (0.713 and 0.722), behind OpenPronounce.

Pronunciada was trained on other recordings from speechocean762 and OMPAL, so it has seen their raters and prompts. The commercial systems were used as they are.

Rankings cover the configurations in [our benchmark](https://pronunciada.dev/benchmarks/). OpenPronounce and its distilled model count separately.

</details>

<details>
<summary>Overall scores and test method</summary>

Each comparison uses a paired test at `p < 0.05` without adjustment for multiple tests. Some tests share recordings, so the 163 are not independent. Most compare scores with human ratings. The others check whether native speakers score above learners.

The [overall score](results/learner_benchmark.md#overall-multilingual-score-as-published-six-languages-without-l3hk) measures how often two recordings are ranked in the expected order. Each row below uses only the tests both systems ran.

| System | Languages | Pronunciada | Other system |
| --- | ---: | ---: | ---: |
| OpenPronounce | 5 | **0.850** | 0.674 |
| OpenPronounce distilled | 1 | **0.853** | 0.828 |
| Azure | 3 | **0.807** | 0.681 |
| TonePerfect | 3 | **0.807** | 0.693 |
| Chivox | 2 | **0.822** | 0.676 |
| Lingolix | 2 | **0.815** | 0.682 |

We left three tests on the L3HK learner recordings out of this score after seeing the results, because no system did much better than chance on them. The [score as first planned](results/learner_benchmark.md#overall-multilingual-score-as-fixed-before-the-first-run-five-languages-with-l3hk-without-l2foc) includes them, and there OpenPronounce is much closer (0.713 vs 0.665).

[Results and confidence intervals](https://pronunciada.dev/benchmarks/) · [Reproduce the benchmark](docs/benchmarks_data.md)

</details>

<details>
<summary>Ten languages against Azure</summary>

In a [controlled test](results/azure_swap.md#what-was-tested), we changed one sound in one word of the transcript. Pronunciada scored higher than Azure on detection AUC in **all ten languages**, and every difference was significant. The chart includes [all 84 comparisons with Azure](results/SCOREBOARD.md). On Common Voice clips that volunteers voted right or wrong, Pronunciada was significantly ahead in English, Spanish and French and no other difference was significant. Japanese was the closest to a loss (AUC 0.800 to Azure's 0.835, p = 0.054).

<picture>
  <source media="(max-width: 660px), (min-width: 768px) and (max-width: 920px)" srcset="docs/assets/chart-azure-66-compact.png">
  <img src="docs/assets/chart-azure-66-3.png" width="100%" alt="Against Azure, Pronunciada won 66 of 84 comparisons, 18 showed no significant difference and none were losses. English 16 of 19, Mandarin 10 of 16, German 6 of 7, Spanish 6 of 6. French, Italian, Russian and Korean each had 5 wins out of 6, and Japanese and Portuguese 4 out of 6.">
</picture>

</details>

### Size and speed

Median time per sentence was **42 ms** on an [Apple M3 Pro](results/speed_2026-12-25.md). An earlier version took **84 ms** on an [iPhone 17 Pro Max](docs/CPP_PHONE_MEASUREMENT.md#an-iphone-measured-5-december-2026). On the same laptop CPU, Pronunciada ran **17× as fast** as OpenPronounce and takes **95% less disk space**.

<details>
<summary>CPU timing, memory and disk use</summary>

| System | Files on disk | Peak memory | Median time |
| --- | ---: | ---: | ---: |
| **Pronunciada** | **129 MB** | **0.38 GB** | **42 ms** |
| OpenPronounce distilled | 396 MB | 1.43 GB | 129 ms |
| OpenPronounce | 2,603 MB | 3.77 GB | 725 ms |

We timed 200 English recordings averaging 3.4 seconds with the model already loaded. The laptop used six CPU threads and the phone used four. Files include the [speech model](results/small_model_2026-11-29.md), dictionaries and scoring models. For Pronunciada that is all 35 languages, and each program loads only the ones it uses.

</details>

## Quick start

Try the [recording from the film](https://pronunciada.dev/samples/en-learner-1.mp3). The [raters](site/samples/en-learner-1.json) marked a missing **/l/** in *float*.

```sh
pip install pronunciada
curl -fLO https://pronunciada.dev/samples/en-learner-1.mp3
pronunciada check en-learner-1.mp3 "It was a beautiful day for a float" --lang en
```

The [model](https://huggingface.co/kimitonatsu/pronunciada) downloads on first use. Save [score.py](docs/examples/score.py) beside the MP3 and run `python score.py`.

<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 579px), (prefers-reduced-motion: reduce) and (min-width: 768px) and (max-width: 849px)" srcset="docs/assets/readme-terminal-1-6-compact.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/readme-terminal-1-6.png">
  <source media="(max-width: 579px), (min-width: 768px) and (max-width: 849px)" srcset="docs/assets/readme-terminal-1-6-compact.gif">
  <img src="docs/assets/readme-terminal-1-6.gif" width="100%" alt="Running score.py on the learner recording prints the terminal report. Sentence 73%, accuracy 8.2/10, fluency 8.8/10. The words beautiful and float score 77% and 44%. For float the sounds score /f/ 95%, /l/ 73%, /oʊ/ 64% and /t/ 90%, and together 11%.">
</picture>

<details>
<summary>Score words and sounds in Python</summary>

```python
from pronunciada import Scorer

scorer = Scorer("en")
text = "It was a beautiful day for a float"
result = scorer.score("en-learner-1.mp3", text)

word = min(result.words, key=lambda w: w.prob)
print(word.text, round(word.prob, 2))  # float 0.44
for phone in word.phones:
    print(phone.ipa, round(phone.prob, 2))
```

Reuse the same `Scorer` across recordings. [`prob`](docs/SCORES.md) estimates the chance that a rater would accept the pronunciation. *float* is below 0.5, so it counts as mispronounced.

</details>

## How it works

**All languages share one [52 MB speech model](results/small_model_2026-11-29.md).** [ZIPA](https://github.com/lingjzhu/zipa) predicts sounds from the recording alone. In the ten core languages a [66–722 KB adapter](pronunciada/data/adapters/) adjusts those predictions without retraining ZIPA.

![How it works. Audio goes to the ZIPA speech model, which is frozen, then through Pronunciada's adapter, lattice scoring and calibration to the scores. The text goes through a lexicon into the lattice scoring, and prosody heads read from ZIPA into the calibration.](docs/assets/pipeline-line-3.jpg)

Dictionaries and [language rules](pronunciada/text/) tell the [aligner](pronunciada/align.py) which variations to allow. In the example above, *was* can have a full or reduced vowel, but *float* needs the /l/. [Calibration](docs/SCORES.md) combines sound evidence with cues like stress and tone to estimate what a human rater would accept. A [second network](results/judge.md) (2 to 8 MB, depending on the language) looks at the recording around each sound again, and the two estimates are averaged.

On our [six-language benchmark](results/learner_benchmark.md#overall-multilingual-score-as-published-six-languages-without-l3hk), Pronunciada ranked **84.0%** of recording pairs correctly on average, compared with **62.1%** for ZIPA alone.

## Languages

<picture>
  <source media="(max-width: 610px), (min-width: 768px) and (max-width: 872px)" srcset="docs/assets/readme-languages-compact.jpg">
  <img src="docs/assets/languages-35.jpg" width="100%" alt="English, Mandarin, Japanese, Spanish, French, German, Italian, Brazilian Portuguese, Russian and Korean.">
</picture>

These ten have their own dictionaries and models. Add Mandarin and Japanese with `pip install "pronunciada[all]"`.

**25 more languages** are read by spelling rules: Arabic, Bulgarian, Catalan, Croatian, Czech, Danish, Dutch, Filipino, Finnish, Greek, Hebrew, Hindi, Hungarian, Indonesian, Malay, Norwegian, Polish, Romanian, Slovak, Swahili, Swedish, Thai, Turkish, Ukrainian and Vietnamese. On native speech with planted mistakes they [caught 85 to 98% of the wrong words](results/extended_languages.md) with 5% false alarms.

<details>
<summary>Language codes and extra features</summary>

| Language | Code | Install | Extra checks |
| --- | --- | --- | --- |
| English | `en` | `pronunciada` | Word stress |
| Mandarin | `zh` | `pronunciada[zh]` | Tone, aspiration, per-character scores |
| Japanese | `ja` | `pronunciada[ja]` | Vowel and consonant length |
| Spanish | `es` | `pronunciada` | Word stress |
| French | `fr` | `pronunciada` | — |
| German | `de` | `pronunciada` | Word stress |
| Italian | `it` | `pronunciada` | Word stress |
| Brazilian Portuguese | `pt` | `pronunciada` | Word stress |
| Russian | `ru` | `pronunciada` | Word stress, palatalization |
| Korean | `ko` | `pronunciada` | Aspirated and tense consonants |

Mandarin accepts Simplified and Traditional Chinese. Japanese adds about 300 MB of dictionaries. The [codes of the 25 other languages](docs/LANGUAGES.md#extended) work the same way, without tone, stress or length checks. In Python, `lang="ipa"` also lets you supply a pronunciation for other languages, names or dialects. [How IPA scoring differs](docs/LANGUAGES.md#ipa)

</details>

## Forced alignment in 40+ languages

Align a recording to its transcript to get word and sound timestamps in seconds. Use ordinary text for the 35 languages above. For other languages, supply an [IPA transcription](docs/LANGUAGES.md#ipa) with `lang="ipa"`.

```python
from pronunciada import timings

text = "It was a beautiful day for a float"
result = timings("en-learner-1.mp3", text, lang="en")
word = result.words[3]  # beautiful
print(word.start, word.end)
print([(s.ipa, s.start, s.end) for s in word.sounds])
```

For playback, use `word.clip_start` and `word.clip_end`. [Timing guide](docs/TIMINGS.md) · [Multilingual evaluation](results/align_boundaries.md#more-training-languages-and-a-split-of-the-other-language-test)

## For language apps

- [Live scoring](docs/LIVE.md) (experimental) marks correct words with a delay of about 0.4 seconds. The final result flags mistakes.
- [`result.contrast()`](docs/CONTRAST.md) distinguishes between two sounds, like the vowels in *ship* and *sheep*.
- [Build a practice loop](docs/PRACTICE_LOOP.md) to replay a word alongside a reference recording and score the next attempt.

[Browser and Node.js](cpp/npm/) · [C and C++](cpp/) · [CLI](docs/CLI.md) · [HTTP and Docker](docs/SERVER.md) · [Pipecat voice agents](https://github.com/moglearn/pipecat-pronunciada)

## Limits

- Scoring needs a transcript. For unscripted speech, transcribe the recording first.
- Learner benchmarks cover six languages. For Japanese, Korean, Portuguese and Russian, we use altered prompts and recordings rated by volunteers. The 20 languages read by spelling rules were tested on native speakers only.
- Russian is the weakest of the ten languages with their own models. In the altered-prompt test, one in four words with a changed sound still scored above 0.6. [Table](results/languages.md)
- Italian double consonants and Portuguese nasal vowels remain difficult. Japanese pitch accent is not scored. [Sound-by-sound tests](results/contrast_audit.md)

## About

We built Pronunciada at [Moglearn](https://moglearn.com) so learners could practice without uploading their recordings.

[Design](docs/DESIGN.md) · [Experiments](results/) · [Contributing](.github/CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Citation](CITATION.cff)

[Apache 2.0](LICENSE) covers the code. ZIPA is [CC BY 4.0](https://github.com/lingjzhu/zipa). The Italian, Portuguese and Russian dictionaries derive from Wiktionary and remain under CC BY-SA. See [licensing](docs/LICENSING.md) and [NOTICE](NOTICE) for model and data credits.
