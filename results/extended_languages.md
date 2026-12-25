# The languages read by spelling rules

25 languages besides the first ten are read by spelling rules. Danish, Hebrew, Norwegian and Swedish also have a word list. This
page says how well each one tells a right word from a wrong one. All 25 pass the test, five of them since 1.6.0. The latest
numbers are in rounds 3 and 4.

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
recordings round 1 had not used. Both rounds are shown. Part of the change comes from accepting
more regional and fast-speech forms, which also takes some hard cases out of the test. For Filipino no recordings of
the usual length were left, so round 2 used longer ones (13 to 20 s).

## Passed in 1.5.0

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

Swahili and Filipino missed round 1 only on right words flagged (2.1 and 2.3 %).

## The five that missed in 1.5.0, and round 3

Arabic, Danish, Hebrew, Romanian and Vietnamese missed the mark in rounds 1 and 2 and were marked experimental in 1.5.0.
For 1.6.0 they were worked on again:

- Danish and Hebrew are looked up in a word list first. Danish says far fewer sounds than it writes, and Hebrew is written
  without most vowels. The Danish list is the NST lexicon, the Hebrew one was made from web text with its vowels filled in.
- Vietnamese and Romanian got better rules for numbers, dates, units and foreign names.
- The five share a second scoring network of their own. It is the one of 1.5.0, taught on with about four times as much
  native speech from FLEURS, with Common Voice recordings of many more speakers, and with single words and short phrases.

Rounds 1 and 2 had used up their recordings, so this page used to say there would be no third round. Round 3 uses
recordings of the same test split that no version had scored, up to 100 per language. The rule was fixed before any of them was scored, the version was frozen first,
and it was run once. The mark is the same. 1.5.0 was scored on the same recordings.

| language | 1.5.0, rounds 1 and 2 | 1.5.0, round 3 | 1.6.0, round 3 | right words flagged, 1.5.0 | 1.6.0 | words |
|---|---|---|---|---|---|---|
| Vietnamese `vi` | 82.7, 82.1 % | 85.1 % | **94.0 %** | 1.0 % | 1.0 % | 2206 |
| Arabic `ar` | 79.4, 80.3 % | 83.0 % | **91.7 %** | 0.9 % | 0.6 % | 1596 |
| Romanian `ro` | 81.0, 82.8 % | 83.8 % | **88.9 %** | 1.4 % | 0.7 % | 1841 |
| Hebrew `he` | 53.8 % | 68.0 % | **85.2 %** | 3.1 % | 1.6 % | 1603 |
| Danish `da` | 79.2, 77.6 % | 76.3 % | **84.6 %** | 2.8 % | 1.5 % | 1805 |

Round 3 is a little easier than the first two for most of these languages, as the 1.5.0 column shows, so compare within it.

Two kinds of recordings were left out, by a rule fixed beforehand. Those the audio check asks to record again were
skipped: 34 in Romanian, 22 in Hebrew, 3 in Vietnamese, 1 each in Arabic and Danish. In Arabic and Hebrew, sentences with
words in Latin letters were left out, because many readers took them in another order than the text. With those
sentences in, and with recordings that are only too short, Arabic catches 89.3 % and flags 2.7 % of right words, and Hebrew
catches 67.8 % and flags 5.1 %. Neither passes that way. The other three barely move (Vietnamese 94.0, Romanian 88.5, Danish 84.0 %).

With every word treated as one that is not in the word list, Arabic catches 92.8 % and Hebrew 85.2 %. All the recordings of these
languages in the test split are used now.

Single words are harder. On 171 single words read by 115 Arabic speakers (Common Voice, also used to set the pass line for one-word
prompts), 1.6.0 passes 91 % of the right ones and catches 79 % of those with one sound changed. 1.5.0 passed 88 % and caught 74 %.
The other four have no such recordings.

## Round 4: the other twenty, again

For 1.6.0 these languages were worked on too. Each group of about four has a second scoring network of its own, made the same
way as the one in round 3. Norwegian and Swedish are looked up in word lists first (the NST lexicons, CC0). All of them
read numbers, dates, units and foreign names better.

Round 4 uses up to 100 recordings per language that no version had scored. The rule was written down first: a language gets its new
network only if that catches more on these recordings and flags at most 2.0 % of right words. Each group was frozen and then
run once, with 1.5.0 on the same recordings.

| language | 1.5.0 caught | new network caught | right words flagged, 1.5.0 | new network | words |
|---|---|---|---|---|---|
| Catalan `ca` | 95.2 % | **98.4 %** | 1.1 % | 0.4 % | 2028 |
| Slovak `sk` | 94.3 % | **98.1 %** | 1.1 % | 0.5 % | 1602 |
| Dutch `nl` | 91.3 % | **98.1 %** | 1.0 % | 0.5 % | 2021 |
| Hindi `hi` | 92.0 % | **98.1 %** | 1.3 % | 0.8 % | 1966 |
| Thai `th` | 89.3 % | **97.1 %** | 1.4 % | 0.8 % | 2260 |
| Swahili `sw` | 97.4 % | 96.2 % | 2.0 % | 2.0 % | 150 |
| Croatian `hr` | 92.5 % | **95.8 %** | 1.2 % | 1.0 % | 1673 |
| Czech `cs` | 88.0 % | **95.8 %** | 1.7 % | 0.6 % | 1566 |
| Ukrainian `uk` | 91.1 % | **95.1 %** | 1.0 % | 1.0 % | 1577 |
| Indonesian `id` | 88.6 % | **94.8 %** | 0.7 % | 1.4 % | 1601 |
| Bulgarian `bg` | 91.9 % | **94.8 %** | 1.1 % | 0.6 % | 1802 |
| Filipino `fil` | 86.3 % | **94.6 %** | 0.8 % | 1.5 % | 615 |
| Malay `ms` | 85.4 % | **94.0 %** | 0.6 % | 0.4 % | 1646 |
| Norwegian Bokmål `nb` | 85.5 % | **93.7 %** | 2.3 % | 1.2 % | 1749 |
| Swedish `sv` | 84.9 % | **93.3 %** | 0.8 % | 0.4 % | 1674 |
| Greek `el` | 84.3 % | **93.1 %** | 1.5 % | 1.0 % | 2066 |
| Finnish `fi` | 83.2 % | **92.9 %** | 1.9 % | 0.9 % | 1269 |
| Turkish `tr` | 88.9 % | **92.0 %** | 0.9 % | 1.6 % | 1407 |
| Polish `pl` | 82.2 % | **91.3 %** | 2.0 % | 1.0 % | 1828 |
| Hungarian `hu` | 79.3 % | **89.7 %** | 1.9 % | 1.4 % | 1551 |

Swahili had only 10 recordings left. The new network caught a little less there, so by the rule Swahili keeps the network it had in
1.5.0. Filipino had 36 recordings. All recordings of these languages in the test split are used now.

### Smaller files

After the tests the networks of the added languages were stored in 8 bits instead of 16, 2.2 MB each instead of 4.0
(`bench/opt/judge_q8.py`). On 36 practice recordings of each of 24 languages the two catch the same number of wrong words, 93.9 %, and flag as many right ones
(0.76 %). The tables above were measured with the 16-bit files.

## The first ten on the same test

English 92.2 %, Mandarin Chinese 92.7 %, Japanese 93.7 %, Spanish 98.2 %, French 96.2 %, German 93.6 %, Italian 96.3 %, Portuguese 91.7 %, Russian 87.5 %, Korean 83.7 %. Mean 92.6 %.
