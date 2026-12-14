# Pronunciada by Moglearn

## Release files

The widescreen and 4:5 cuts run for exactly one minute. They use the same original music, speech excerpts and sound design. The key lines of speech appear in the picture so the story works on mute. The SRT adds optional captions for the audio.

- **Pronunciada.mp4** is the 1920 × 1080 widescreen master. Its matching cover is Pronunciada-cover.png.
- **Pronunciada-GitHub.mp4** carries the same widescreen edit at a smaller file size for repository uploads. It shares the widescreen cover.
- **Pronunciada-LinkedIn.mp4** is the 1080 × 1350 feed release, with a vertical matchup, a separate score layout and a two-line transcript. Its cover is Pronunciada-LinkedIn-cover.png.
- **Pronunciada-matchup.mp4** is a 13-second excerpt for reviewing the comparison and score. **Pronunciada-score.mp4** isolates the last seven seconds of that sequence.
- **Pronunciada-replay.mp4** starts at the listening question and runs through the word scores, the missing L and the phone CPU caption. **Pronunciada-languages.mp4** starts with the speed result and includes all three language excerpts. **Pronunciada-words.mp4** isolates the three examples. **Pronunciada-downloads.mp4** shows the open-source announcement and PyPI counter.
- **LinkedIn.txt** and **GitHub.md** contain draft launch copy. Keep GitHub.md, Pronunciada-GitHub.mp4 and Metrics.csv together to preserve the relative links, or replace them with uploaded URLs. The videos use H.264 at 60 frames per second, Rec. 709 and stereo AAC at 48 kHz.
- **Metrics.csv** contains all 163 paired observations, with source links, score differences, p-values and outcomes.
- **Pronunciada-cover-brand.png** and **Pronunciada-LinkedIn-cover-brand.png** show the speech graphic and product name. The other two covers lead with the result.

## Inside the edit

- **0:05–0:09** · The 52 MB Pronunciada model faces Microsoft Azure. The Azure symbol resolves from pixels. “Pronunciada runs offline” and “and 4 more providers” arrive on the four notes. The other products are Chivox, TonePerfect, Lingolix and OpenPronounce.
- **0:09–0:15** · The chart asks “Who graded pronunciation most accurately?” The Microsoft Azure logo separates into 163 squares. They line up in five rows. Each blue square represents one statistically significant win for Pronunciada. Each gray square represents an inconclusive result. The totals on the right give wins out of comparisons for each product.
- **0:15–0:18** · The 119 blue squares form the 119–0 score. The 44 gray squares fade out. The score counts statistically significant wins for Pronunciada and for the opposing systems.
- **0:22–0:29** · Each word’s score appears as the learner says it. The lowest score, 0.09 for “float,” appears in red. A click highlights the L in blue. During the replay it disappears where the scorer expected that sound. The blue line marks the gap as the caption appears. “One missing L. Pronunciada catches it.”
- **0:30–0:43** · “All on a phone CPU.” introduces offline use. The following speed measurement names the Apple M3 Pro on which the team recorded 65×. Spanish, Japanese and Korean examples follow. Pronunciada’s score appears beneath each word as it plays.
- **0:48–1:00** · Each bar represents one day of PyPI downloads. The running total stops at 11,000+. Each app contributes a square to the closing Pronunciada mark.

## How pronunciation was tested

In [one English test](https://pronunciada.dev/benchmarks/languages/), five experts graded pronunciation in 2,500 recordings. The researchers checked whether a system tended to give higher scores to the words that the experts rated more highly and lower scores to the words they rated lower. Other tests measured whether systems could pick out mispronounced sounds or tell apart recordings by learners and native speakers.

## Two readings of the same 163 comparisons

The [November 30 benchmark](https://pronunciada.dev/benchmarks/) covers six languages where the team had learner data. Each bar segment represents a metric for one opponent on a specific dataset and scoring unit. For example, how well the word scores correlate with teacher grades on an English dataset is one comparison with Azure. The same calculation against Chivox is another. The same recordings can contribute to several metrics. The [methods page](https://pronunciada.dev/benchmarks/method/) explains differences in datasets and coverage.

**153 of 163** counts every paired metric where Pronunciada had the higher number, even if the margin was small. Its opponents led nine times and the remaining comparison tied exactly.

**119–0** counts only statistically significant differences at p < 0.05, following the project’s reporting rule. The 44 inconclusive outcomes include 34 narrow leads for Pronunciada, nine for the other models and one exact tie. Pronunciada had at least ten significant wins and zero significant losses against each of the six entries.

| Opponent | Comparisons | Raw leads | Significant wins | Inconclusive | Significant losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Microsoft Azure | 29 | 27 | 22 | 7 | 0 |
| Chivox | 18 | 17 | 17 | 1 | 0 |
| TonePerfect | 19 | 19 | 14 | 5 | 0 |
| Lingolix | 12 | 11 | 10 | 2 | 0 |
| OpenPronounce 1.1 | 58 | 54 | 37 | 21 | 0 |
| OpenPronounce 1.1 distilled | 27 | 25 | 19 | 8 | 0 |
| **Total** | **163** | **153** | **119** | **44** | **0** |

The counts follow the project’s [benchmark script](https://github.com/moglearn/pronunciada/blob/main/scripts/graphics/make_benchmarks.py) and the three [underlying tables](https://github.com/moglearn/pronunciada/tree/main/results/tables). The source archive contains the values in assets/accuracy.json. Running src/evidence.py exports the CSV and checks the totals. The graph lists Microsoft Azure, OpenPronounce, Chivox, TonePerfect and Lingolix in that order. OpenPronounce accounts for 37 wins against the full model and 19 against the distilled model.

## Product and adoption

- [Model and performance](https://github.com/moglearn/pronunciada#size-and-speed) · 52 MB is the quantized speech model shared across ten supported languages. The reported on-disk total with supporting files is 93 MB. The initial download needs a connection. Local scoring can then run offline.
- [Speed](https://github.com/moglearn/pronunciada/blob/main/results/learner_benchmark.md#added-on-5-december-2026-timing-at-six-threads-after-a-faster-pitch-tracker) · The December 5 measurements used the first 200 speechocean762 test sentences, 3.4 seconds long on average. At six CPU threads on an Apple M3 Pro, Pronunciada ran 65× faster than real time with a median of 51 ms per sentence. The two OpenPronounce models took 129 ms and 725 ms at the median. These are on-device figures. The film makes no claim about relative latency against cloud services.
- [Phone measurement](https://github.com/moglearn/pronunciada/blob/main/docs/CPP_PHONE_MEASUREMENT.md#an-iphone-measured-5-december-2026) · The C++ core ran in a test app on an iPhone 17 Pro Max. On the same 200 recordings, the first four-thread pass measured 39× real time with an 84 ms median per sentence. The second four-thread pass measured 35× and 94 ms.
- **English scores** · The values come from the saved Pronunciada result for the full recording in `assets/en.json`. Each number is `word.prob` to two decimals and appears at the word’s start time. The sequence is 0.87, 0.97, 0.97, 0.63, 0.96, 0.93, 0.78 and 0.09. The color draws attention to the lowest word in this example.
- **Word readings** · We ran Pronunciada 1.3.1 on each of the three trimmed recordings. The blue numbers under the words are the model’s estimated probabilities that each word was pronounced acceptably, rounded to two decimal places. Los and luchadores each round to 0.98. The Japanese words その and ため score 1.00 and 0.76. The Korean words 하지만 and 여전히 score 1.00 and 0.85. The Japanese reference includes a space so Pronunciada scores the two words separately. The audio is unchanged. These short examples replay the stored readings in sync with the recording.
- [Alignment research](https://github.com/k2-fsa/sherpa-onnx/issues/4406) · The proposal evaluated boundary timing on isolated words in 41 languages held out of training. Separate English and Mandarin sentence measurements used a revised model. GitHub.md includes both findings. The film’s ten languages are the released pronunciation scoring languages.
- [PyPI Stats](https://pypistats.org/api/packages/pronunciada/overall) · The 26 daily observations from November 17 through December 12, 2026 total **11,377 downloads including mirrors**, or 5,580 excluding mirrors. The film rounds down to 11,000+. This counts downloads, which can include automated retrievals. It does not count distinct users or include any GitHub clones. The source package contains the daily data behind the animation.
- Moglearn supplied the production deployment list of Moglearn, Nihongo Go Academy and Phonimo.
- [Source code](https://github.com/moglearn/pronunciada) · The project code is licensed under Apache 2.0. The project lists ZIPA under CC BY 4.0.

## Audio and visual credits

The speaking voices are real recordings from the [published samples](https://pronunciada.dev/samples/). Credit the following sources when reposting. The same credits travel in the MP4 metadata.

- English · [speechocean762](https://openslr.org/101/), Zhang et al. (2021), adult learner test recording en-learner-1.mp3. The final word is replayed. The people who graded the recording marked the missing L in “float.” A local Pronunciada run scored “float” lowest in the sentence, and L lowest in that word. The typography illustrates the finding.
- Spanish, Japanese and Korean · [Google FLEURS](https://huggingface.co/datasets/google/fleurs), Conneau et al. (2022), test recordings es-native.mp3, ja-native.mp3 and ko-native.mp3.
- All four audio excerpts are used under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). The edit includes trimming, resampling, level adjustments, equalization and mixing. The English replay is a cut from the same take.
- The brand mark comes from Pronunciada. The desktop file, network switch and waveform views are original motion graphics. The mountain wallpaper was generated for the film. Type uses Geist, Geist Mono and Noto Sans CJK. The score and cues were composed for this edit using synthesis and TimGM6mb percussion. No footage, dialogue or music from Cursor or Base44 is included.

## Visual references

The graph groups 163 results by product. The blue and gray segments correspond to the wins and inconclusive results in the table above. The score uses a custom grid with exactly 119 filled squares. The opening and speed graphics use the energy and frequency distribution of the English recording. The file icon and listening scene use 30 and 184 rounded bars respectively, drawn from the audio. The Spanish, Japanese and Korean waveforms plot the level of each voice over 97 equal windows. Their bars fill in cobalt, black and vermilion respectively.

The [Microsoft Azure symbol](https://commons.wikimedia.org/wiki/File:Microsoft_Azure.svg) is Microsoft Corporation’s artwork, via Wikimedia Commons. All trademarks belong to their respective owners. The comparison implies no affiliation or endorsement.
