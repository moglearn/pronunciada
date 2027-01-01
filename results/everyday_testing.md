# A night of testing against everyday use

On the night of 31 December 2026 version 2.1.0 was tested by hand and by script in all 35 languages: real recordings with the right and the wrong text,
skipped words, numbers and dates as people write them, unusual audio files, the HTTP server, threads and long runs. What was found and fixed is in the
[changelog](../CHANGELOG.md). These are the results of version 2.1.1, which has all of it. No network was taught again.

## Accuracy

Every benchmark was scored again on 1 January 2027. The outputs of the other systems are the saved ones.

| | 2.1.0 | 2.1.1 |
|---|---:|---:|
| 163 learner comparisons with other systems: better / level / worse | 122 / 41 / 0 | 123 / 40 / 0 |
| 84 comparisons with Azure: ahead / level / behind | 63 / 21 / 0 | 64 / 20 / 0 |
| overall score, six languages | 0.844 | 0.847 |
| English words, Pearson (speechocean762) | 0.724 | 0.720 |
| English sentence accuracy, Pearson (speechocean762) | 0.818 | 0.817 |
| English sentence total, Pearson (speechocean762) | 0.832 | 0.833 |
| Spanish sentences, native or learner, AUC (Heroico) | 0.730 | 0.741 |
| Italian reading, native or learner, AUC (L2FOC) | 0.752 | 0.766 |
| French reading, native or learner, AUC (L2FOC) | 0.900 | 0.905 |
| Spanish stories, native or learner, AUC (SPLLOC2) | 0.891 | 0.885 |
| the same with the weakest learners only (Year 10) | 0.965 | 0.953 |
| German stories, learners ranked by nativeness, Spearman (L3HK) | 0.304 | 0.256 |
| French stories, the same | 0.207 | 0.177 |
| Spanish stories, the same | 0.203 | 0.178 |

The new significant win among the learner comparisons is the Spanish Heroico test against Azure. The one against Azure is French, native words flagged.

Three rows got worse for a reason we know.

- **L3HK.** These learners tell a story in their own words, and the weaker ones speak in shorter pieces. The `total` of 2.1.0 fell with
  the length of a short prompt alone, so it got credit for that: the number of sounds per piece ranks the German learners at 0.287 by itself. That fall was a fault
  (85 of 283 native readings under 15 sounds had a total below 0.5) and is gone. The sentence `prob`, which never had it, ranks them as before (0.307 and 0.306).
- **SPLLOC2** is free speech too. There the number of sounds alone tells natives from the Year 10 learners at 0.705.
- **English words.** A word that was left out now always has the grade 0. It changed 18 of the 15,967 words, most of them
  badly garbled, to which the experts gave 3.4 of 10 on average. With their old grades the correlation is the same as in 2.1.0.

Native speakers reading the right text pass as often as in 2.1.0, within 0.1 points in each of the ten languages of the FLEURS test.

## Skipped words

Practice recordings (Common Voice) in seven languages, with one word put into the text that the speaker did not say:

| | 2.1.0 | 2.1.1 |
|---|---:|---:|
| right words next to the gap that fail | 14 to 21 % | about 2 % |
| sentences that pass with one word missing | 62 % | 60 % |

## Speed

Unchanged. The same 25 recordings per language, two threads, the two versions in turn, three times: 54 times real time in English, 71 in Spanish, 48 and 49 in
Mandarin, and 58 to 60 in Ukrainian with both.

## What is still open

These were found in the same night, and only teaching the networks again will fix them.

- Some English contractions such as `ain't` can fail although every sound is right ([issue 28](https://github.com/moglearn/pronunciada/issues/28)).
- A word said with one sound too many at its end usually passes.
- French: *une* said for *un* passes.
- Arabic: a plain consonant said for an emphatic one passes.
- Thai, Hindi and Arabic are more lenient than the other languages.
- Babble sometimes passes a prompt of one word.
