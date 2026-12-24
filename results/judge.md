# The second scoring network

Until 1.4.1 every sound was judged from one row of numbers: how well the expected sound fits the recording, how well
its neighbors do, how long it is. `data/judge/judge.onnx` (3.9 MB) also reads the speech model's 20 ms rows around
the sound, with pitch and loudness. Its answer is averaged with the earlier one in log-odds, half and half, for words,
sounds and Mandarin tones, and for the sentence grades in English and Mandarin. The 0 to 1 grades of single words and sounds
are unchanged.

It was trained on native recordings in 35 languages, with the right text and with texts that have one mistake planted,
and on rated learners: the training half of speechocean762 and the development half of OMPAL. One in five speakers or
sentences was kept out to choose settings on. `PRONUNCIADA_JUDGE=0` turns it off.

## Sentences with a planted mistake, ten languages

The benchmark of [azure_swap.md](azure_swap.md), 4,650 scored texts, averages over the languages.

| | 1.4.1 | now | Azure |
|---|---|---|---|
| a similar sound: right word named | 79.5 % | 84.8 % | 59.2 % |
| a similar sound: caught at 5 % false alarms | 89.0 % | 92.3 % | 69.0 % |
| another word: right word named | 94.7 % | 96.7 % | 88.9 % |
| native words flagged | 2.4 % | 1.9 % | 3.2 % |
| Mandarin tones, area under the curve | 0.833 | 0.888 | 0.846 |

Of 73 comparisons with planted mistakes, 26 were better than 1.4.1, 47 level and none worse (p < 0.05, build of
23 December; the averages above moved by at most half a point since). [SCOREBOARD.md](SCOREBOARD.md) has every
comparison with Azure.

## Learners rated by people

| | 1.4.1 | now |
|---|---|---|
| Mandarin characters with any error (OMPAL test), area | 0.862 | 0.891 |
| Mandarin sentence accuracy (OMPAL test), correlation with teachers | 0.634 | 0.696 |
| English stories, native or learner (LeaP, exact readings), area | 0.755 | 0.827 |
| English sentence total (speechocean762 test), correlation | 0.806 | 0.814 (level) |
| English word grade (speechocean762 test), correlation | 0.674 | 0.672 |
| English marked sounds (L2-ARCTIC / EpaDB), area | 0.773 / 0.755 | 0.773 / 0.754 (level) |

German, Spanish, French and Italian learner rows are level. One Mandarin row is slightly lower: the order in which it puts
sentences by teacher accuracy, 0.639 to 0.636. On rated learners of English the gain is small: at 0.5 it flags 3.7 %
of the good words instead of 4.4 % and finds about the same share of the bad ones (56 %).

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

| | clips | 1.4.1 | now | Azure | p against Azure |
|---|---|---|---|---|---|
| English | 400 | 0.745 | 0.750 | 0.707 | 0.046 (ahead) |
| Mandarin (China) | 386 | 0.742 | 0.766 | 0.764 | 0.92 |
| Mandarin (Taiwan) | 400 | 0.879 | 0.887 | 0.861 | 0.17 |
| Japanese | 390 | 0.812 | 0.799 | 0.835 | 0.052 (behind) |
| Spanish | 396 | 0.743 | 0.779 | 0.726 | 0.056 |
| French | 396 | 0.768 | 0.802 | 0.732 | 0.007 (ahead) |
| German | 396 | 0.819 | 0.823 | 0.782 | 0.11 |
| Italian | 398 | 0.766 | 0.785 | 0.755 | 0.21 |
| Portuguese | 400 | 0.708 | 0.750 | 0.760 | 0.77 |
| Russian | 400 | 0.788 | 0.810 | 0.809 | 1.00 |
| Korean | 22 | 0.851 | 0.818 | 0.926 | 0.39 |

Japanese is the weak spot. The gap to Azure just misses significance at the 0.05 used everywhere here, and Japanese is
one of two languages below 1.4.1. The other is Korean, with 22 clips.

This test was run twice for 1.5.0. In the first run, before the sentence formula above and the fixes to old Japanese
spelling, Japanese had 0.796 and Azure was significantly ahead (p 0.043). Both changes were then made on the practice
clips, and the test was run once more. Clips are often voted down for noise, a cut start or a missing word.

## Single words

Real recordings of one word from Common Voice test speakers, 739 words in seven languages, each with the right text and with
one sound changed, one dropped, or another word.

| | right words failed | wrong words caught |
|---|---|---|
| 1.4.1 | 6.5 % | 49 % |
| now | 7.4 % | 62 % |

A dropped sound in a single word is still mostly missed (about 1 in 5 caught).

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

| `tone_prob` at 0.5 | right tones passed, 1.4.1 | now | wrong tones passed, 1.4.1 | now |
|---|---|---|---|---|
| learners, 7,123 characters | 67 % | 77 % | 12 % | 12 % |
| native sentences, one tone changed in the text, 795 | 81 % | 93 % | 6 % | 6 % |
| syllables cut from sentences, 2,132 | 73 % | 80 % | 13 % | 14 % |
| studio syllables of two speakers (not used to set it), 1,040 | 89 % | 89 % | 6 % | 6 % |

A prompt of one syllable also fails as a word when its tone is wrong: on the studio syllables 18 % of the wrong
tones pass as a word (29 % in 1.4.1) and 92 % of the right ones (93 %).

## Cost

About 40 ms for a 10 s recording on a laptop CPU. The C++ core, the npm package and the browser build have it too, with the same scores as Python
(`results/cpp_parity_summary.md`).
