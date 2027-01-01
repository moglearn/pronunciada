<p align="center">
  <a href="https://pronunciada.dev/">
    <picture>
      <source media="(max-width: 610px), (min-width: 768px) and (max-width: 872px)" srcset="docs/assets/readme-compact-ciada.jpg">
      <img src="docs/assets/readme-cover-ciada.jpg" width="100%" alt="Pronunciada — On-device pronunciation scoring in 35 languages with a 31 MB model">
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

**Pronunciada** compares a recording with the sentence the speaker was reading, and scores how each sound, each word and the whole sentence was pronounced. It runs offline on a laptop, on a phone or in the browser. It is built on **[Ciada](https://github.com/moglearn/ciada)**, our forced aligner for 1,000+ languages.

https://github.com/user-attachments/assets/ce4c9219-c8e0-453b-a0e7-48ceef8a83d0

<picture>
  <source media="(max-width: 558px), (min-width: 768px) and (max-width: 832px)" srcset="docs/assets/readme-metrics-2-1-1-compact.jpg">
  <source media="(max-width: 1160px)" srcset="docs/assets/readme-metrics-2-1-1-medium.jpg">
  <img src="docs/assets/readme-metrics-2-1-1.jpg" width="100%" alt="123 significant wins and no significant losses on learner speech. First for sentence accuracy among the systems we tested on speechocean762 and OMPAL. 224 times real time with many recordings at once on an Apple M3 Pro CPU.">
</picture>

## What it does

Every score is the chance that a human rater would accept the pronunciation. In one test recording, a learner reads “It was a beautiful day for a float” and leaves out the /l/. The word *float* scores 30%, and its sounds show why:

| /f/ | /l/ | /oʊ/ | /t/ |
| :---: | :---: | :---: | :---: |
| 89% | **43%** | **27%** | 92% |

The human raters marked the missing /l/. Without it, the vowel after it sounds wrong too. [Hear it](https://pronunciada.dev/samples/), or [try your own voice](https://pronunciada.dev/demo/).

Pronunciada is more accurate than [every open-source and commercial tool we tested](https://pronunciada.dev/benchmarks/), including Microsoft Azure. It fits language-learning apps, pronunciation coaching, voice AI and speech research. In our case, we built it for learners on [Moglearn](https://moglearn.com).

## Accuracy

We ranked seven systems in English and four in Mandarin by how closely their sentence accuracy scores matched human ratings. The chart covers [all 163 paired tests on learner speech](https://pronunciada.dev/benchmarks/).

<picture>
  <source media="(max-width: 660px), (min-width: 768px) and (max-width: 920px)" srcset="docs/assets/chart-headtohead-2-1-1-compact.png">
  <img src="docs/assets/chart-headtohead-2-1-1.png" width="100%" alt="Significant wins out of comparisons on learner speech. OpenPronounce 38 of 58, Azure 24 of 29, OpenPronounce distilled 17 of 27, TonePerfect 18 of 19, Chivox 17 of 18, Lingolix 9 of 12. Of 163 tests, 123 were wins, 40 showed no significant difference and none were losses.">
</picture>

<details>
<summary>Rankings on four benchmarks</summary>

| Dataset | Rank | Top two scores |
| --- | ---: | ---: |
| speechocean762 | 1/7 | **0.817** vs 0.766 |
| OMPAL | 1/4 | **0.717** vs 0.424 |
| L2-ARCTIC | tied for 1st of 4 | 0.752 vs 0.753 |
| EpaDB | 1/4 | **0.747** vs 0.741 |

- **Sentence accuracy** measures agreement with human ratings (Pearson correlation). We tested 2,500 English recordings on speechocean762 and 663 Mandarin recordings on OMPAL. TonePerfect returned 2,496 English scores, so we compared it on those recordings.
- **Sound errors** use ROC AUC on L2-ARCTIC and EpaDB. This measures how well each system separates correct sounds from mistakes. The figures are for Pronunciada's 0–1 [`score`](docs/SCORES.md). Its pass-or-fail `prob` ranks sounds less well here (0.714 and 0.740), behind OpenPronounce.

Pronunciada was trained on other recordings from speechocean762 and OMPAL, so it has seen their raters and prompts. The commercial systems were used as they are.

Rankings cover the configurations in [our benchmark](https://pronunciada.dev/benchmarks/). OpenPronounce and its distilled model count separately.

</details>

<details>
<summary>Overall scores and test method</summary>

Each comparison uses a paired test at `p < 0.05` without adjustment for multiple tests. Some tests share recordings, so the 163 are not independent. Most compare scores with human ratings. The others check whether native speakers score above learners.

The [overall score](results/learner_benchmark.md#overall-multilingual-score-as-published-six-languages-without-l3hk) measures how often two recordings are ranked in the expected order. Each row below uses only the tests both systems ran.

| System | Languages | Pronunciada | Other system |
| --- | ---: | ---: | ---: |
| OpenPronounce | 5 | **0.856** | 0.674 |
| OpenPronounce distilled | 1 | **0.860** | 0.828 |
| Azure | 3 | **0.801** | 0.681 |
| TonePerfect | 3 | **0.801** | 0.693 |
| Chivox | 2 | **0.831** | 0.676 |
| Lingolix | 2 | **0.800** | 0.682 |

We left three tests on the L3HK learner recordings out of this score after seeing the results, because no system did much better than chance on them. The [score as first planned](results/learner_benchmark.md#overall-multilingual-score-as-fixed-before-the-first-run-five-languages-with-l3hk-without-l2foc) includes them, and there OpenPronounce is much closer (0.728 vs 0.665).

[Results and confidence intervals](https://pronunciada.dev/benchmarks/) · [Reproduce the benchmark](docs/benchmarks_data.md)

</details>

<details>
<summary>Ten languages against Azure</summary>

In a [controlled test](results/azure_swap.md#what-was-tested), we changed one sound in one word of the transcript. Pronunciada scored higher than Azure on detection AUC in **all ten languages**, and every difference was significant. The chart includes [all 84 comparisons with Azure](results/SCOREBOARD.md). On Common Voice clips that volunteers voted right or wrong, Pronunciada was significantly ahead in Spanish, French and German and no other difference was significant. Japanese was the closest to a loss (AUC 0.808 to Azure's 0.835, p = 0.15).

<picture>
  <source media="(max-width: 660px), (min-width: 768px) and (max-width: 920px)" srcset="docs/assets/chart-azure-2-1-1-compact.png">
  <img src="docs/assets/chart-azure-2-1-1.png" width="100%" alt="Against Azure, Pronunciada won 64 of 84 comparisons, 20 showed no significant difference and none were losses. English 14 of 19, Mandarin 11 of 16, German 6 of 7, French 6 of 6. Spanish, Italian, Portuguese and Russian each had 5 wins out of 6, Japanese 4 out of 6, and Korean 3 out of 6.">
</picture>

</details>

### Size and speed

Median time per sentence was **36 ms** on an [Apple M3 Pro](results/second_listen.md#speed). A word that is hard to judge is heard twice, and a sentence with one takes about 100 ms. On average that is 73 times real time. With many recordings at once, the same laptop scores speech at **224 times** real time. An earlier version took **84 ms** on an [iPhone 17 Pro Max](docs/CPP_PHONE_MEASUREMENT.md#an-iphone-measured-5-december-2026). On the same laptop CPU, Pronunciada ran **20× as fast** as OpenPronounce and takes **95% less disk space**.

<details>
<summary>CPU timing, memory and disk use</summary>

| System | Files on disk | Peak memory | Median time |
| --- | ---: | ---: | ---: |
| **Pronunciada** | **108 MB** | **0.46 GB** | **36 ms** |
| OpenPronounce distilled | 396 MB | 1.43 GB | 129 ms |
| OpenPronounce | 2,603 MB | 3.77 GB | 725 ms |

We timed 200 English recordings averaging 3.4 seconds with the model already loaded. The laptop used six CPU threads and the phone used four. Files include [Ciada and the add-on](results/addon.md), dictionaries and scoring models. For Pronunciada that is all 35 languages, and each program loads only the ones it uses.

</details>

## Quick start

Try the [recording from the film](https://pronunciada.dev/samples/en-learner-1.mp3). The [raters](site/samples/en-learner-1.json) marked a missing **/l/** in *float*.

```sh
pip install pronunciada
curl -fLO https://pronunciada.dev/samples/en-learner-1.mp3
pronunciada check en-learner-1.mp3 "It was a beautiful day for a float" --lang en
```

Save [score.py](docs/examples/score.py) beside the MP3 and run `python score.py`.

<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 579px), (prefers-reduced-motion: reduce) and (min-width: 768px) and (max-width: 849px)" srcset="docs/assets/readme-terminal-2-1-compact.png">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/readme-terminal-2-1.png">
  <source media="(max-width: 579px), (min-width: 768px) and (max-width: 849px)" srcset="docs/assets/readme-terminal-2-1-compact.gif">
  <img src="docs/assets/readme-terminal-2-1.gif" width="100%" alt="Running score.py on the learner recording prints the terminal report. Sentence 76%, accuracy 8.0/10, fluency 8.8/10. The word float scores 30%. Its sounds score /f/ 89%, /l/ 43%, /oʊ/ 27% and /t/ 92%.">
</picture>

<details>
<summary>Score words and sounds in Python</summary>

```python
from pronunciada import Scorer

scorer = Scorer("en")
text = "It was a beautiful day for a float"
result = scorer.score("en-learner-1.mp3", text)

word = min(result.words, key=lambda w: w.prob)
print(word.text, round(word.prob, 2))  # float 0.30
for phone in word.phones:
    print(phone.ipa, round(phone.prob, 2))
```

Reuse the same `Scorer` across recordings. To score a folder of them, [`score_many`](docs/SETTINGS.md#threads-and-processes) runs several at a time. [`prob`](docs/SCORES.md) estimates the chance that a rater would accept the pronunciation. *float* is below 0.5, so it counts as mispronounced. So do two of its sounds, the missing /l/ and the vowel after it.

</details>

## How it works

**Pronunciada is an add-on to [Ciada](https://github.com/moglearn/ciada), our forced aligner.** Ciada's 10 MB speech model hears the recording and gives the time of every word and sound. It is used unchanged. Pronunciada's [20 MB add-on](results/addon.md) goes on from what Ciada heard and works out how each sound was said. It is made from the later layers of [ZIPA](https://github.com/lingjzhu/zipa), an open model. In the ten core languages a [66–722 KB adapter](pronunciada/data/adapters/) then adjusts the predictions.

![How it works. Audio goes to Ciada's speech model, which is used unchanged, then through Pronunciada's add-on, lattice scoring and calibration to the scores. The text goes through a lexicon into the lattice scoring, and prosody heads read from the add-on into the calibration.](docs/assets/pipeline-line-4.jpg)

Dictionaries and [language rules](pronunciada/text/) tell the [aligner](pronunciada/align.py) which variations to allow. In the example above, *was* can have a full or reduced vowel, but *float* needs the /l/. [Calibration](docs/SCORES.md) combines sound evidence with cues like stress and tone to estimate what a human rater would accept. A [second network](results/judge.md) (2 MB) looks at the recording around each sound again, and the two estimates are averaged.

On our [six-language benchmark](results/learner_benchmark.md#overall-multilingual-score-as-published-six-languages-without-l3hk), Pronunciada ranked **84.7%** of recording pairs correctly on average, compared with **62.1%** for ZIPA alone.

## Languages

<picture>
  <source media="(max-width: 610px), (min-width: 768px) and (max-width: 872px)" srcset="docs/assets/readme-languages-compact.jpg">
  <img src="docs/assets/languages-35.jpg" width="100%" alt="English, Mandarin, Japanese, Spanish, French, German, Italian, Brazilian Portuguese, Russian and Korean.">
</picture>

These ten have their own dictionaries and models. Add Mandarin and Japanese with `pip install "pronunciada[all]"`.

**25 more languages** are read by spelling rules: Arabic, Bulgarian, Catalan, Croatian, Czech, Danish, Dutch, Filipino, Finnish, Greek, Hebrew, Hindi, Hungarian, Indonesian, Malay, Norwegian, Polish, Romanian, Slovak, Swahili, Swedish, Thai, Turkish, Ukrainian and Vietnamese. On native speech with planted mistakes, version 1.6.0 [caught 85 to 98% of the wrong words](results/extended_languages.md) with 5% false alarms. Version 2 catches about as many on average, and fewer in Catalan, Polish and Bulgarian.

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

## Built on Ciada

<a href="https://github.com/moglearn/ciada">
  <picture>
    <source media="(max-width: 610px)" srcset="docs/assets/ciada-addon-compact.png">
    <img src="docs/assets/ciada-addon.png" width="100%" alt="Ciada, 10 MB, finds when each sound was said. Plus Pronunciada, 20 MB, scores how well each sound was said.">
  </picture>
</a>

Pronunciada is a 20 MB add-on to the 10 MB speech model of **[Ciada](https://github.com/moglearn/ciada)**, our forced aligner. Ciada finds every sound in the recording, and Pronunciada scores how well each one was said. `pip install pronunciada` brings both.

To find out only when each word was said, use Ciada alone. It is a smaller install, it aligns 1,000+ languages, and it has a [demo in the browser](https://ciada.dev/demo/).

Pronunciada gives the same times next to its scores, for ordinary text in the 35 languages above:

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
- Learner benchmarks cover six languages. For Japanese, Korean, Portuguese and Russian, we use altered prompts and recordings rated by volunteers. The 25 languages read by spelling rules were tested on native speakers only.
- Russian is the weakest of the ten languages with their own models. In the altered-prompt test, one in four words with a changed sound still scored above 0.6. [Table](results/languages.md)
- Italian double consonants and Portuguese nasal vowels remain difficult. Japanese pitch accent is not scored. [Sound-by-sound tests](results/contrast_audit.md)

## About

We built Pronunciada at [Moglearn](https://moglearn.com) so learners could practice without uploading their recordings.

[Design](docs/DESIGN.md) · [Experiments](results/) · [Contributing](.github/CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Citation](CITATION.cff)

[Apache 2.0](LICENSE) covers the code. ZIPA is [CC BY 4.0](https://github.com/lingjzhu/zipa). The Italian, Portuguese and Russian dictionaries derive from Wiktionary and remain under CC BY-SA. See [licensing](docs/LICENSING.md) and [NOTICE](NOTICE) for model and data credits.
