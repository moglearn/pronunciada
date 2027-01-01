---
license: other
license_name: apache-2.0-and-cc-by-sa-4.0
license_link: https://github.com/moglearn/pronunciada/blob/main/docs/LICENSING.md
library_name: pronunciada
pipeline_tag: audio-classification
base_model: anyspeech/zipa-small-crctc-500k
base_model_relation: adapter
language:
  - en
  - zh
  - ja
  - es
  - fr
  - de
  - it
  - pt
  - ru
  - ko
tags:
  - pronunciation-assessment
  - mispronunciation-detection
  - speech
  - language-learning
  - onnx
  - on-device
---

<p align="center">
  <img src="https://raw.githubusercontent.com/moglearn/pronunciada/main/docs/assets/banner-cloud-2.jpg" alt="Pronunciada: on-device pronunciation assessment with cloud-level accuracy." width="100%">
</p>

# Pronunciada

Open source · 35 languages · runs on the device

[Website](https://pronunciada.dev) · [GitHub](https://github.com/moglearn/pronunciada) · [PyPI](https://pypi.org/project/pronunciada/) · [Benchmarks](https://pronunciada.dev/benchmarks/)

Pronunciada listens to someone read a sentence and scores each sound, each word and the whole sentence. In 163 comparisons with Azure and four other systems on recordings of real learners, it was significantly better in 123 and significantly worse in none.

![Key figures: 123 significant wins and no significant loss against five other systems, 35 languages, a 31 MB model, 224 times faster than real time in batches on a laptop CPU.](https://raw.githubusercontent.com/moglearn/pronunciada/main/docs/assets/key-figures-2-1-1.jpg)

## What is in this repository

Pronunciada listens with [Ciada](https://github.com/moglearn/ciada), our forced aligner, and an add-on of its own that is made from [ZIPA](https://huggingface.co/anyspeech/zipa-small-crctc-500k). This repository holds the add-on and the small models that score what it hears:

| Folder | Contents |
| --- | --- |
| `addon.onnx` | The add-on (20 MB). It reads the output of Ciada's speech model and works out how each sound was said. |
| `adapters/` | One output adapter per language. It corrects the speech model's systematic confusions for that language. |
| `calib/` | Gradient-boosted calibrators that turn the acoustic evidence into acceptance probabilities for phonemes, words and sentences. |
| `prosody/` | Mandarin tone and word stress models (ONNX). |
| `length/` | Japanese vowel length. |
| `coach/` | Small classifiers on the speech model's inner layers for consonant contrasts, such as Korean tense consonants. They feed the word scores and the two-sound check. |
| `judge/` | The second scoring network, in eleven files of about 2 MB: English, Mandarin, the other eight of the first ten languages, prompts of one word, and seven for the added languages. Only the ones a language needs are loaded. Its answer is averaged with the calibrators'. |
| `native/` | Accepted native variants per language. |
| `zipa-small-crctc-500k/` | The 52 MB copy of ZIPA that versions 1.1.5 to 1.6.0 download. Later versions do not use it. |

All of these except the last folder ship inside the pip package, so there is nothing to download; the pip package always has the current ones.

## Use

```bash
pip install pronunciada
pronunciada check clip.wav "It was a beautiful day for a float" --lang en
```

```python
from pronunciada import Scorer

scorer = Scorer("en")
result = scorer.score("clip.wav", "It was a beautiful day for a float")
for word in result.words:
    print(word.text, round(word.prob, 2))
```

## Results

The same recordings of language learners were scored by Pronunciada and by Microsoft Azure Pronunciation Assessment, OpenPronounce, Lingolix, TonePerfect and Chivox. Each system's scores were compared with the ratings of experts and teachers or, in tests without ratings, with whether the speaker is a native or a learner. A comparison is one system on one measure of one test. Of the 163 comparisons, Pronunciada is significantly better in 123, level in 40 and worse in none.

<br>

![Head-to-head with every system tested. Significantly ahead, no significant difference, significantly behind: OpenPronounce 38, 20, 0. Azure 24, 5, 0. OpenPronounce distilled 17, 10, 0. TonePerfect 18, 1, 0. Chivox 17, 1, 0. Lingolix 9, 3, 0.](https://raw.githubusercontent.com/moglearn/pronunciada/main/docs/assets/chart-headtohead-2-1-1.png)

<br>

Taken together, Pronunciada's overall score is significantly higher than every other system's. Each row compares the two on the tests both of them ran.

| Compared with | Languages | Pronunciada | Other system |
| --- | ---: | ---: | ---: |
| OpenPronounce | 5 | **0.856** | 0.674 |
| OpenPronounce distilled | 1 | **0.860** | 0.828 |
| Azure | 3 | **0.801** | 0.681 |
| Lingolix | 2 | **0.800** | 0.682 |
| TonePerfect | 3 | **0.801** | 0.693 |
| Chivox | 2 | **0.831** | 0.676 |

Recordings of learners graded by experts are public for only a few languages. To cover the ten languages that have their own models, Pronunciada was also compared with Azure, the cloud service most language-learning apps use, on 84 public tests with the same recordings and text given to both. Pronunciada is significantly better on 64 of them and Azure on none. On Common Voice clips that volunteers voted right or wrong, Pronunciada was significantly ahead in Spanish, French and German and no other difference was significant. Japanese was the closest to a loss (AUC 0.808 to Azure's 0.835, p = 0.15).

<details>
<summary>The 84 tests against Azure, language by language</summary>

<br>

![Head-to-head comparisons with Azure by language. Significantly ahead, no significant difference, significantly behind: English 14, 5, 0. Mandarin 11, 5, 0. Japanese 4, 2, 0. Spanish 5, 1, 0. French 6, 0, 0. German 6, 1, 0. Italian 5, 1, 0. Portuguese 5, 1, 0. Russian 5, 1, 0. Korean 3, 3, 0.](https://raw.githubusercontent.com/moglearn/pronunciada/main/docs/assets/chart-azure-2-1-1.png)

<br>

One of those tests runs the same way in all ten. A native recording is scored against a text in which one word was replaced by a word one sound away, and the system has to notice the mismatch. Pronunciada notices it more often than Azure in every language, from 0.952 against 0.909 in Russian to 0.997 against 0.942 in Spanish, and every difference is significant.

</details>

The [benchmark page](https://pronunciada.dev/benchmarks/) has every test on real learner speech with its confidence interval. It also says what the tests do not show. The [scoreboard](https://github.com/moglearn/pronunciada/blob/main/results/SCOREBOARD.md) has the 84 tests against Azure, which was called through its REST API (region `westus`) in November 2026 and was not tuned on any of this data.

## On the device

Pronunciada runs on the device. No server is involved and the recording never leaves it. The table compares it with OpenPronounce, the other open system tested, on the same laptop.

| | Size on disk | Memory | Time per sentence |
| --- | ---: | ---: | ---: |
| **Pronunciada** | **108 MB** | **0.46 GB** | **36 ms** |
| OpenPronounce distilled | 396 MB | 1.43 GB | 129 ms |
| OpenPronounce | 2,603 MB | 3.77 GB | 725 ms |

Size on disk is everything a system needs. For Pronunciada that is the package with all 35 languages, and Ciada. Only the languages in use are loaded. Times are for the first 200 speechocean762 test sentences, 3.4 seconds long on average, on an Apple M3 Pro with six CPU threads.

- With one CPU thread the same sentences take 66 ms.
- `score_many` scores many recordings at once. On the same laptop that is 224 times faster than real time, and one at a time it is 73 times.
- In an app on an iPhone 17 Pro Max an earlier version took 84 ms per sentence, 39 times faster than real time ([how it was measured](https://github.com/moglearn/pronunciada/blob/main/docs/CPP_PHONE_MEASUREMENT.md)).
- An 11-second recording took half a second in a phone's browser.
- A request to Azure for a nine-second sentence took 2.34 seconds. Pronunciada scores a sentence of that length in 0.24 seconds on one CPU thread.
- How the add-on was made and tested is in [results/addon.md](https://github.com/moglearn/pronunciada/blob/main/results/addon.md).

## How it works

![How it works. Audio goes to Ciada's speech model, which is used unchanged, then through Pronunciada's add-on, lattice scoring and calibration to the scores. The text goes through a lexicon into the lattice scoring, and prosody heads read from the add-on into the calibration.](https://raw.githubusercontent.com/moglearn/pronunciada/main/docs/assets/pipeline-line-4.jpg)

<br>

Pronunciada is built on [Ciada](https://github.com/moglearn/ciada). Ciada's speech model turns the recording into a row of numbers every 20 milliseconds and gives the time of every word and sound. It is used unchanged. The add-on reads those rows and works out how each sound was said, which it learned from [ZIPA](https://github.com/lingjzhu/zipa), a larger open phone recognizer. Neither of them sees the text.

A dictionary and the sound rules of each language turn the text into the sounds a speaker should produce. In the ten core languages a small adapter corrects the speech model's habits. For every expected sound, the scorer weighs three explanations: it was said, it was replaced by another sound, or it was dropped. Calibration models fitted on expert-scored speech turn that evidence into the probabilities you get back. Separate small models read tone, stress and length from the speech model's inner layers.

<details>
<summary><b>Our breakthroughs</b></summary>
<br>

1. **One speech model does two jobs.** Ciada was made to place sounds in time. A 20 MB add-on goes on from the same layers to tell how each sound was said, and Ciada's own weights stay as they are. One pair of files serves every language.
2. **The text side runs on rules.** A dictionary and the sound rules of each language say which sounds a sentence calls for and which alternatives a native speaker may use. No neural network is involved, so every expected sound can be traced to a dictionary entry or a rule.
3. **Every sound gets three explanations.** The standard method only asks how well the expected sound fits. Pronunciada also asks whether another sound fits better and whether the sound is missing. On the overall test of real learner speech, ZIPA with the standard method scores 0.621 and Pronunciada 0.847.
4. **Known mistakes are planted in native speech.** Recordings of learners marked by experts exist for only a few languages. For the other languages a native recording is scored against a text with one word changed, so the place of the mistake is known. That made it possible to fit and test the languages nobody has marked.
5. **Tone and stress come from a model that has no symbols for them.** The speech model only writes down sounds. Small models read tone, stress and length from its inner layers and from the pitch of the voice.
6. **The speech model went from 260 MB to 31 MB.** Version 1.1.5 stored ZIPA in 52 MB by keeping its weights in 4 and 8 bits. Now Ciada and the 20 MB add-on take its place.

</details>

The design is described in [docs/DESIGN.md](https://github.com/moglearn/pronunciada/blob/main/docs/DESIGN.md).

## Limitations

- The text being read is required. For free speech, transcribe first and pass the transcript.
- The tests on recordings of real learners cover six languages: English, Mandarin, Spanish, German, French and Italian. For Japanese, Korean, Portuguese and Russian the evidence is native speech with altered text and Common Voice recordings judged by volunteers. The 25 languages read by spelling rules (Arabic, Bulgarian, Catalan, Croatian, Czech, Danish, Dutch, Filipino, Finnish, Greek, Hebrew, Hindi, Hungarian, Indonesian, Malay, Norwegian, Polish, Romanian, Slovak, Swahili, Swedish, Thai, Turkish, Ukrainian and Vietnamese) were tested on native speech with planted mistakes only.
- The benchmarks compare complete pronunciation-assessment systems: libraries, apps and cloud services. Research models built for a single task were not run, and neither were other commercial services such as SpeechSuper, Speechace and ELSA.
- A native English speaker's words are marked down a little more often than by Azure. 2.7% of them score below 0.6 and Azure's figure is 2.2%. The difference is not statistically significant.
- Italian double consonants and Portuguese nasal vowels are detected poorly, and Japanese pitch accent is not scored ([results/contrast_audit.md](https://github.com/moglearn/pronunciada/blob/main/results/contrast_audit.md)).
- There are no packaged iOS or Android libraries yet. The C++ core has been run on macOS, in a test app on an iPhone and in desktop and phone browsers; it builds on Linux and Windows.
- Pronunciada needs ONNX Runtime 1.23 or newer. Pronunciada runs on the CPU; there is no GPU option.

## License

The code and most of these files are Apache-2.0. The Italian, Portuguese and Russian adapters (`adapters/it.npz`, `pt.npz`, `ru.npz`) were trained towards pronunciation dictionaries derived from Wiktionary and are CC BY-SA 4.0. ZIPA is CC BY 4.0 (Zhu et al., ACL 2025), and so is the modified copy of it in `zipa-small-crctc-500k/`. The corpora each file was fitted on are listed in [docs/LICENSING.md](https://github.com/moglearn/pronunciada/blob/main/docs/LICENSING.md).

Azure is a trademark of Microsoft. This project is not affiliated with or endorsed by Microsoft.

## Citation

See [CITATION.cff](https://github.com/moglearn/pronunciada/blob/main/CITATION.cff).
