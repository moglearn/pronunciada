# Words the text readers got wrong

A score is only as good as the sounds it expects. When the reader turns a word into the wrong sounds, a native speaker who says
it right is marked wrong. In December 2026 we looked for such words in the first ten languages except Korean, and then in 21 of the later ones: recordings of Common Voice 15
that two or more voters accepted and none rejected, by speakers of the half used for development, and the words several of
them failed.

## Words that changed, on native recordings

Only recordings with a word whose reading changed. "Fail" is the share of those words with a score under 0.5. All of these words
were said by accepted native speakers, so lower is better. The compared version is 1.6.0 with the one-word network and the Japanese town names.

| | recordings | speakers | fail, before | fail, now |
|---|---|---|---|---|
| English | 895 | 686 | 18.0 % | 8.8 % |
| German | 600 | 315 | 5.8 % | 1.8 % |
| French | 569 | 119 | 9.4 % | 5.6 % |
| Italian | 600 | 200 | 11.9 % | 3.3 % |
| Spanish | 700 | 381 | 3.2 % | 1.7 % |
| Portuguese | 700 | 63 | 6.7 % | 2.2 % |

In these four rows the share is of all words in the recordings, because one reading can change its neighbours:

| | recordings | speakers | fail, before | fail, now |
|---|---|---|---|---|
| Japanese, first round | 114 | 68 | 7.3 % | 1.4 % |
| Japanese, second round | 90 | 44 | 7.3 % | 2.4 % |
| Mandarin, single words | 194 | 89 | 11.8 % | 7.0 % |
| Russian | 34 | 25 | 4.9 % | 0.9 % |

Mandarin 为 alone: 242 uses by 117 speakers, 14.0 % failed before and 8.3 % now, and 62 % scored under 0.8 before and 10 % now.

The French row was scored before anyone looked at those recordings. In the others the recordings also helped to find or correct
some of the words, so expect a somewhat smaller gain elsewhere.

## Are wrong names still caught?

Many names now have two accepted readings, as spelled and as in the original language. To check that this does not hide mistakes,
each recording was also scored against a text in which one name was swapped for the most similar other name in the table (two
sounds away or more).

| | right names fail, before | now | swapped names caught, before | now |
|---|---|---|---|---|
| English | 20.7 % | 11.4 % | 75.5 % | 85.7 % |
| German | 6.3 % | 4.2 % | 48.4 % | 80.0 % |
| French | 8.0 % | 4.0 % | 76.3 % | 83.5 % |
| Italian | 14.5 % | 4.1 % | 79.5 % | 80.9 % |
| Spanish | 0.9 % | 1.7 % | 63.2 % | 78.6 % |
| Portuguese | 10.1 % | 2.4 % | 71.0 % | 72.2 % |

95 to 237 recordings per language. Spanish fails slightly more right names (4 of 234, 2 before).

## On the voted recordings used for development

516 recordings of the development half of the main benchmark have a changed reading. How well the sentence score separates
accepted from rejected ones did not change beyond chance in any language. Italian and Mandarin went up a little (0.751 to 0.765, 0.784
to 0.831), and French and German down a little (0.719 to 0.698, 0.892 to 0.871). In the rejected French recordings that gained most, the
old reader expected wrong sounds for names such as Leipzig and Saint-Didier.

## On the main benchmarks

Every recording whose reading changed since 1.6.0 was scored again, together with the one-word prompts. The full benchmarks will be
run again before the next release.

Voted recordings, test half, 633 of 4,396 scored again. AUC of the sentence score:

| | 1.6.0 | now | Azure | against Azure |
|---|---|---|---|---|
| German | 0.828 | 0.836 | 0.782 | better (was level) |
| French | 0.806 | 0.820 | 0.732 | better |
| Spanish | 0.781 | 0.783 | 0.726 | better |
| Mandarin | 0.767 | 0.763 | 0.764 | level |
| Portuguese | 0.753 | 0.756 | 0.760 | level |

The other languages moved by 0.001 or less and keep their result, except the small Korean test on weaker labels (0.793 to 0.784, level). Learner tests in German, Spanish, French and Italian: 17 of 46 rows moved,
none by more than 0.004. The L3HK recordings (German, French, Spanish) are not part of this.

## The languages added in 1.5.0

The same search in 21 of the 25 later languages (Common Voice 15 has no Croatian, Norwegian, Malay or Filipino): 490 to 1,000 recordings
each. Native speakers fail between 0.5 and 2.2 % of the words there, so little was wrong; for Hebrew there were only 12
recordings (3.6 %). Three faults were systematic, and the table has only speakers nobody had looked at before the fix:

| | recordings | speakers | changed words | fail, before | fail, now |
|---|---|---|---|---|---|
| Ukrainian words typed with a Latin i ("вiн") | 69 | 18 | 161 | 23.6 % | 1.2 % |
| Greek cut-off words (σ' αγαπώ, τ' άλλα) | 32 | 20 | 33 | 36.4 % | 0.0 % |
| Turkish names with an ending (Zonguldak'a) | 9 | 9 | 9 | 11.1 % | 0.0 % |

The other changes are some seventy words and spellings in Danish (paa, gaar), Catalan, Dutch, Hungarian, Thai, Arabic, Polish, Czech,
Slovak, Indonesian, Swahili and Vietnamese. They are too rare in the recordings of other speakers to give a number.

## Still open

Rare foreign names are still guessed, Czech ř in German and names like Lviv in English among them. The tables were written
for this project and are not taken from a dictionary.
