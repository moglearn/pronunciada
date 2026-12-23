# The languages read by spelling rules

25 languages besides the first ten are read by spelling rules, without a dictionary. This page says how well
each one tells a right word from a wrong one, and which five missed the mark.

## The test

Native recordings from the FLEURS test split (CC BY 4.0), up to 100 per language and round. Each is scored with
its right text, and with three texts in which about one word in six has one sound changed for a near one, one
sound added or dropped, or is another real word. The mistakes are in the text, the speech is always native. No
rated learners exist for these languages, so nothing here measures agreement with a human rater.

*Wrong words caught* is the share of changed words that score below the lowest 5 % of the right words. *Right words
flagged* is the share of right words under 0.5, the usual pass line.

The rule was written down before the test: at least 83 % caught and at most 2.0 % of right words flagged. The
rules were written and corrected on the train and dev splits only.

Eight languages that missed in round 1 had their spelling rules improved on train and dev and were tested once more on
recordings round 1 had not used. Both rounds are shown. There is no third round. Part of the change comes from accepting
more regional and fast-speech forms, which also takes some hard cases out of the test. For Filipino no recordings of
the usual length were left, so round 2 used longer ones (13 to 20 s).

## Passed: the extended tier

| language | wrong words caught, round 1 | round 2 | right words flagged | words |
|---|---|---|---|---|
| Catalan `ca` | 96.2 % |  | 0.7 % | 1936 |
| Swahili `sw` | 94.2 % | 95.8 % | 1.4 % | 1120 |
| Slovak `sk` | 92.5 % |  | 1.7 % | 1579 |
| Hindi `hi` | 92.3 % |  | 1.6 % | 2003 |
| Filipino `fil` | 85.6 % | 91.4 % | 1.9 % | 2472 |
| Dutch `nl` | 91.1 % |  | 1.6 % | 2206 |
| Ukrainian `uk` | 91.1 % |  | 0.7 % | 1677 |
| Bulgarian `bg` | 90.9 % |  | 1.2 % | 1901 |
| Turkish `tr` | 90.8 % |  | 0.6 % | 1371 |
| Croatian `hr` | 90.3 % |  | 1.3 % | 1742 |
| Thai `th` | 87.4 % |  | 1.6 % | 2253 |
| Czech `cs` | 86.8 % |  | 1.3 % | 1546 |
| Swedish `sv` | 86.2 % |  | 1.6 % | 1702 |
| Norwegian Bokmål `nb` | 85.9 % |  | 1.5 % | 1717 |
| Polish `pl` | 79.9 % | 85.8 % | 1.4 % | 1804 |
| Greek `el` | 85.8 % |  | 1.5 % | 2024 |
| Indonesian `id` | 85.0 % |  | 1.0 % | 1547 |
| Malay `ms` | 79.7 % | 84.5 % | 0.6 % | 1714 |
| Hungarian `hu` | 84.3 % |  | 1.2 % | 1577 |
| Finnish `fi` | 83.9 % |  | 1.1 % | 1297 |

## Missed: the experimental tier

| language | wrong words caught, round 1 | round 2 | right words flagged | words |
|---|---|---|---|---|
| Arabic `ar` | 79.4 % | 80.3 % | 1.6 % | 1578 |
| Danish `da` | 79.2 % | 77.6 % | 1.9 % | 1778 |
| Hebrew `he` | 53.8 % |  | 6.1 % | 1696 |
| Romanian `ro` | 81.0 % | 82.8 % | 1.4 % | 2147 |
| Vietnamese `vi` | 82.7 % | 82.1 % | 1.4 % | 2492 |

Hebrew and Arabic are written without most vowels. Words not in the small word list have to be guessed: with every word
treated that way, Hebrew catches 46.1 %. Danish says far fewer sounds than it writes. Romanian and Vietnamese are close to
the mark.

Swahili and Filipino missed round 1 only on right words flagged (2.1 and 2.3 %).

## The first ten on the same test

English 92.2 %, Mandarin Chinese 92.7 %, Japanese 93.7 %, Spanish 98.2 %, French 96.2 %, German 93.6 %, Italian 96.3 %, Portuguese 91.7 %, Russian 87.5 %, Korean 83.7 %. Mean 92.6 %.
