# The second scoring network

Until 1.4.1 every sound was judged from one row of numbers: how well the expected sound fits the recording, how well
its neighbors do, how long it is. `data/judge/judge.onnx` (3.9 MB) also reads the speech model's 20 ms rows around
the sound, with pitch and loudness. Its answer is averaged with the earlier one in log-odds, half and half, for words,
sounds and Mandarin tones, and for the sentence grades in English and Mandarin. The 0 to 1 grades of single words and sounds
are unchanged.

Since 1.6.0 Mandarin has a file of its own, `mandarin.onnx` (7.6 MB), and 24 of the 25 added languages use networks of their
own ([extended_languages.md](extended_languages.md)). `judge.onnx` serves the other nine of the first ten, and Swahili. In those nine a prompt of one word reads `single.onnx`
(2.2 MB, [Single words](#single-words)).

It was trained on native recordings in 35 languages, with the right text and with texts that have one mistake planted,
and on rated learners: the training half of speechocean762 and the development half of OMPAL. One in five speakers or
sentences was kept out to choose settings on. `PRONUNCIADA_JUDGE=0` turns it off.

## 1.6.0: taught on with more native speech

The network of 1.5.0 was taught on with 285,000 more texts, most of them native recordings paired with their own text or with one that has
a planted mistake. Choices were made on recordings kept out of training. On those, right words flagged go from 1.31 to 1.10 %,
and slightly wrong words caught at the 0.5 line from 79.8 to 83.2 %.

The 0.5 line for words was then set again. On rated learners of English the new network had passed more bad words than 1.5.0
(35 % of the worst-rated ones against 33 %), because it flagged fewer words of every kind. The line now stands where as many right
words of native speakers fall under it as in 1.5.0, 101 of about 8,000 (1.31 %), and 84.1 % of the slightly wrong ones are caught.
Only the word scores moved. Sounds, tones and sentence grades did not. All tests were then run again on the finished version. One
row of the comparison with Azure changed: right words flagged in Portuguese, 1.3 to 1.5 % against Azure's 2.0 %, is no longer a
significant difference, which makes 66 of 84 where it had been 67.

The first version of it was better at words and worse at sentence grades. On the learner tests the Speech Accent Archive
fell from 0.864 to 0.849 (p 0.03), and Mandarin sentence accuracy on OMPAL from 0.696 to 0.682 (p 0.002). The sentence output had
gone out of step with the layers below it. A new network was then taught both things at once, the new answers for words and sounds
and the 1.5.0 grades for sentences. The learner tests were run a second time. English was level again and Mandarin accuracy was still
a little lower (0.690, p 0.01), so Mandarin's file also carries the 1.5.0 networks and takes its sentence grades from them. So the
learner tests were looked at twice for this version, and what was changed after each look is what this paragraph says.

## Sentences with a planted mistake, ten languages

The benchmark of [azure_swap.md](azure_swap.md), 4,650 scored texts, averages over the languages.

| | 1.4.1 | 1.5.0 | 1.6.0 | Azure |
|---|---|---|---|---|
| a similar sound: right word named | 79.5 % | 84.8 % | 88.2 % | 59.2 % |
| a similar sound: caught at 5 % false alarms | 89.0 % | 92.3 % | 94.1 % | 69.0 % |
| another word: right word named | 94.7 % | 96.7 % | 97.6 % | 88.9 % |
| native words flagged | 2.4 % | 1.9 % | 1.9 % | 3.2 % |
| Mandarin tones, area under the curve | 0.833 | 0.888 | 0.896 | 0.846 |

[SCOREBOARD.md](SCOREBOARD.md) has every comparison with Azure: 66 of 84 are significantly better (62 in 1.5.0), 18 show no
significant difference and none are worse. Azure's answers are the ones from November 2026.

## Learners rated by people

| | 1.4.1 | 1.5.0 | 1.6.0 |
|---|---|---|---|
| Mandarin characters with any error (OMPAL test), area | 0.862 | 0.891 | 0.891 |
| Mandarin sentence accuracy (OMPAL test), correlation with teachers | 0.634 | 0.696 | 0.696 |
| English stories, native or learner (LeaP, exact readings), area | 0.755 | 0.828 | 0.830 |
| English paragraph, native or learner (Speech Accent Archive), area | | 0.864 | 0.862 |
| English sentence total (speechocean762 test), correlation | 0.806 | 0.814 | 0.815 |
| English word grade (speechocean762 test), correlation | 0.674 | 0.672 | 0.672 |
| English marked sounds (L2-ARCTIC / EpaDB), area | 0.773 / 0.755 | 0.773 / 0.754 | 0.773 / 0.754 |

German, Spanish, French and Italian learner rows are level. One Mandarin row is slightly lower than in 1.4.1: the order in which it
puts sentences by teacher accuracy, 0.639 to 0.636.

## Sentences

The sentence models were trained on whole sentences and hardly notice one wrong word. Since 1.5.0 the sentence `prob` adds
two log-odds, the sentence models' and that of the average sound probability, and takes off 2.8. In Mandarin the tones
count as sounds. One-word prompts keep the word's probability.

The formula was chosen on the practice half of the Common Voice clips. The 2.8 lets as many good recordings pass as
before. The same 711 clips from nine languages in both versions, with the right text and with one word swapped for another:

| passing | clips | 1.4.1 | 1.5.0 |
|---|---|---|---|
| right text, 5 words or more | 598 | 98.3 % | 98.0 % |
| one word wrong, 5 words or more | 598 | 92.1 % | 66.6 % |
| right text, 2 to 4 words | 113 | 97.3 % | 98.2 % |
| one word wrong, 2 to 4 words | 113 | 59.3 % | 6.2 % |

These are the clips the formula was chosen on, so expect a little less elsewhere. One wrong Mandarin tone rarely fails a
sentence in either version. It shows on the word and the character.

## Clips that volunteers voted right or wrong

Common Voice test clips, half of them voted down by its reviewers, area under the curve for the sentence `prob`. This is
the one test with human labels in all ten languages.

| | clips | 1.4.1 | 1.5.0 | 1.6.0 | Azure | p, 1.6.0 against Azure |
|---|---|---|---|---|---|---|
| English | 400 | 0.745 | 0.750 | 0.749 | 0.707 | 0.048 (ahead) |
| Mandarin (China) | 386 | 0.742 | 0.766 | 0.767 | 0.764 | 0.88 |
| Mandarin (Taiwan) | 400 | 0.879 | 0.887 | 0.888 | 0.861 | 0.15 |
| Japanese | 390 | 0.812 | 0.799 | 0.800 | 0.835 | 0.054 (behind) |
| Spanish | 396 | 0.743 | 0.779 | 0.781 | 0.726 | 0.044 (ahead) |
| French | 396 | 0.768 | 0.802 | 0.806 | 0.732 | 0.005 (ahead) |
| German | 396 | 0.819 | 0.823 | 0.828 | 0.782 | 0.07 |
| Italian | 398 | 0.766 | 0.785 | 0.785 | 0.755 | 0.21 |
| Portuguese | 400 | 0.708 | 0.750 | 0.753 | 0.760 | 0.81 |
| Russian | 400 | 0.788 | 0.810 | 0.807 | 0.809 | 0.88 |
| Korean | 22 | 0.851 | 0.818 | 0.818 | 0.926 | 0.40 |

Japanese is the weak spot. The gap to Azure just misses significance at the 0.05 used everywhere here, and Japanese is
one of two languages below 1.4.1. The other is Korean, with 22 clips.

This test was run twice for 1.5.0. In the first run, before the sentence formula above and the fixes to old Japanese
spelling, Japanese had 0.796 and Azure was significantly ahead (p 0.043). Both changes were then made on the practice
clips, and the test was run once more. For 1.6.0 it was run once, on the finished version. Clips are often voted down for noise, a cut start or a missing word.

## Single words

Real recordings of one word from Common Voice test speakers, 739 words in seven languages, each with the right text and with
one sound changed, one dropped, or another word.

| | right words failed | wrong words caught |
|---|---|---|
| 1.4.1 | 6.5 % | 49 % |
| 1.5.0 | 7.4 % | 62 % |

A dropped sound in a single word is still mostly missed (about 1 in 5 caught).

For 1.6.0 a new test was written (`bench/shortword/singles.py`): 679 recordings of one word by Common Voice speakers of the held-out
half, seven languages, both versions on the same recordings and texts.

| | 1.5.0 | 1.6.0 |
|---|---|---|
| right words failed | 4.9 % | 4.0 % |
| one sound changed for a near one: caught | 61.9 % | 64.8 % |
| a sound in the text that was not said: caught | 75.1 % | 77.8 % |
| another word: caught | 98.5 % | 98.1 % |

English is the weakest: 6.9 % of the right words fail and half of the changed sounds are caught.

### A network for single words (not released yet)

`single.onnx` is `judge.onnx` taught on with single words only: about 15,000 Common Voice recordings of one word, words cut out of
FLEURS train sentences, and learners' words cut out of the speechocean762 training half with their experts' grades. It answers for
prompts of one word in the first ten languages except Mandarin, and counts for 0.7 of the mean instead of half. The same test, by
speakers none of the networks has heard:

| | 1.6.0 | with `single.onnx` | change, 95 % range |
|---|---|---|---|
| right words failed | 4.0 % | 3.7 % | -1.5 to +0.9 |
| one sound changed for a near one: caught | 64.8 % | 68.8 % | +1.9 to +6.2 |
| a sound in the text that was not said: caught | 77.8 % | 86.0 % | +5.7 to +10.8 |
| another word: caught | 98.1 % | 98.4 % | -0.3 to +0.9 |

German catches slightly fewer changed sounds (74.7 %, 77.1 % before) and missing sounds (86.7 %, 89.2 % before), two of its 83
recordings each. The other six languages catch more of both.

Learners gain more. In 2,210 words cut out of test sentences of speechocean762 (a fifth of them), 4.7 % of the 1,925 words with
full marks fail (8.1 % before), and 52.8 % of the 212 words graded 5 or lower are caught (45.8 % before).

A sound the speaker added is the mistake that was missed most. On practice recordings of the seven languages, kept out of the
training, about 60 % are now caught (24 % before). That was not measured on the test speakers.

The pass lines were set per language on those practice recordings. The test had been run once before with one line for all
languages (3.2 %, 64.8 %, 82.9 % and 98.2 % in the order of the table), so it is not a first look.

## Reading along (`Scorer.live`)

On 80 recordings of English learners it marks as many words while the speaker reads (68 %), none of them wrong at
the end (0.6 % before), and 6 of 40 badly rated words instead of 13. In Mandarin it waits more: 53 % of words marked while
reading, 64 % before.

## Where the 0.5 line sits

The network alone passes more words than the earlier scorer did, so a fixed amount is taken off its answer. The amounts
were chosen on the recordings kept out of training, so that about as many right words fall under 0.5 as before. A
prompt of one word has its own amount.

## Tones

The network accepts a tone more easily than the earlier scorer, so 3.0 is taken off its log-odds. That was set on
rated learners (OMPAL, development speakers) and on native sentences and syllables cut from them (AISHELL-3, test
speakers), where it lets as many wrong tones through as 1.4.1 and passes more of the right ones:

| `tone_prob` at 0.5 | right tones passed, 1.4.1 | 1.5.0 | wrong tones passed, 1.4.1 | 1.5.0 |
|---|---|---|---|---|
| learners, 7,123 characters | 67 % | 77 % | 12 % | 12 % |
| native sentences, one tone changed in the text, 795 | 81 % | 93 % | 6 % | 6 % |
| syllables cut from sentences, 2,132 | 73 % | 80 % | 13 % | 14 % |
| studio syllables of two speakers (not used to set it), 1,040 | 89 % | 89 % | 6 % | 6 % |

A prompt of one syllable also fails as a word when its tone is wrong: on the studio syllables 18 % of the wrong
tones pass as a word (29 % in 1.4.1) and 92 % of the right ones (93 %).

## Cost

About 40 ms for a 10 s recording on a laptop CPU, and a few more in Mandarin since 1.6.0. The C++ core, the npm package and the browser build have it too, with the same scores as Python
(`results/cpp_parity_summary.md`).
