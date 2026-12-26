# Short prompts on real recordings

`results/shortword_carriers.md` tested words cut out of sentences. This page tests what an app records:
a word, or a phrase of two to four words, said on its own. The clips are Common Voice 22.0 recordings
(CC0) whose whole sentence is one word or a short phrase, read by native speakers. They were picked and
split by speaker into a development half and a held-out half before anything was scored. Tables
are the development half unless they say held-out.

"Said" scores a clip against its own text. "Wrong" scores it against another prompt of the same set.
"With lead-in" is `PRONUNCIADA_CARRIER=1`.

## Single words

| Language | Clips | Different prompts | Said, below 0.5 | Wrong, accepted | AUC | With lead-in: said below 0.5 | wrong accepted | AUC |
|---|---|---|---|---|---|---|---|---|
| English | 250 | 58 | 6.4 % | 6.4 % | 0.980 | 5.2 % | 8.4 % | 0.982 |
| German | 62 | 55 | 9.7 % | 3.2 % | 0.973 | 6.5 % | 3.2 % | 0.983 |
| Spanish | 250 | 16 | 6.4 % | 6.0 % | 0.959 | 6.4 % | 8.0 % | 0.958 |
| French | 110 | 86 | 2.7 % | 8.2 % | 0.981 | 0.9 % | 6.4 % | 0.991 |
| Portuguese | 200 | 200 | 1.0 % | 1.5 % | 0.999 | 1.0 % | 1.5 % | 0.999 |
| Russian | 200 | 196 | 4.0 % | 0.5 % | 0.997 | 4.5 % | 0.5 % | 0.997 |
| Japanese | 200 | 199 | 8.5 % | 9.6 % | 0.964 | 8.5 % | 10.6 % | 0.965 |

English and Spanish are mostly the digits, yes and no from clips nobody has voted on, and some of
those clips hold no audible word: of the 16 Spanish clips scored below 0.5, 6 were marked "no speech
heard". Portuguese, Russian, Japanese and French are mostly validated clips of many different words.

What this shows:

- Real lone words score better than words cut out of sentences (English 6.4 % against 20 %, Russian
  4 % against 8 %, Portuguese 1 %).
- The lead-in recordings help French and German here and change little elsewhere. They mainly repair
  the abrupt cuts of the other test.
- Japanese is the weak language: 8.5 % of correct words score below 0.5 and 10 % of wrong words pass.

## Phrases of two to four words

| Language | Clips | Different prompts | Said, below 0.5 | Wrong, accepted | AUC | With lead-in: said below 0.5 | wrong accepted | AUC |
|---|---|---|---|---|---|---|---|---|
| English | 100 | 100 | 2.0 % | 5.0 % | 0.991 | 2.0 % | 6.0 % | 0.991 |
| German | 100 | 100 | 0.0 % | 29.0 % | 1.000 | 0.0 % | 29.0 % | 1.000 |
| Spanish | 97 | 97 | 2.1 % | 0.0 % | 0.995 | 2.1 % | 0.0 % | 0.995 |
| French | 99 | 99 | 0.0 % | 6.1 % | 1.000 | 0.0 % | 6.1 % | 1.000 |
| Italian | 89 | 89 | 0.0 % | 5.6 % | 1.000 | 0.0 % | 5.6 % | 1.000 |
| Portuguese | 100 | 100 | 0.0 % | 15.0 % | 1.000 | 0.0 % | 15.0 % | 1.000 |
| Russian | 94 | 94 | 0.0 % | 5.3 % | 1.000 | 0.0 % | 5.3 % | 1.000 |
| Japanese | 100 | 100 | 6.0 % | 14.0 % | 0.950 | 6.0 % | 12.0 % | 0.951 |
| Korean | 21 | 21 | 0.0 % | 38.1 % | 1.000 | 0.0 % | 38.1 % | 1.000 |
| Mandarin | 89 | 89 | 1.1 % | 6.7 % | 0.992 | 1.1 % | 6.7 % | 0.993 |

The table above is from before the fix below. Correct phrases were scored below 0.5 in at most 2 % of
clips, except Japanese (6 %). The weak side was the other one: a completely different phrase got an
overall probability of 0.5 or more in 29 % of German, 15 % of Portuguese, 14 % of Japanese and 38 % of
Korean clips. The overall score of a multi-word prompt comes from models trained on sentences.

### Fixed: a short phrase's probability follows its words

For a prompt of at most 4 words or 8 syllables, `result.prob` may not be higher than the mean of the
word probabilities. The 0-1 `scores` are unchanged, and so is every longer prompt. Development half,
then the held-out half, which was scored once after the rule was fixed:

| Language | Wrong accepted: before | after (dev) | Said below 0.5 (dev) | Held-out clips | Wrong accepted | Said below 0.5 |
|---|---|---|---|---|---|---|
| English | 5 % | 0 % | 3 % | 99 | 1 % | 2 % |
| German | 29 % | 0 % | 2 % | 93 | 1 % | 1 % |
| Spanish | 0 % | 0 % | 3 % | 100 | 2 % | 1 % |
| French | 6 % | 3 % | 0 % | 100 | 0 % | 1 % |
| Italian | 6 % | 2 % | 0 % | 100 | 1 % | 0 % |
| Portuguese | 15 % | 1 % | 1 % | 91 | 1 % | 2 % |
| Russian | 5 % | 3 % | 2 % | 100 | 1 % | 1 % |
| Japanese | 14 % | 0 % | 8 % | 98 | 0 % | 12 % |
| Korean | 38 % | 0 % | 0 % | 20 | 0 % | 0 % |
| Mandarin | 7 % | 0 % | 2 % | 100 | 0 % | 2 % |

Japanese correct phrases stay the weak spot (see below); 5 % of the held-out Japanese clips hold no
audible phrase.

## The audio check on short prompts (fixed)

`audio["issues"]` reported `mostly_silence` on most single-word takes: one word in a two-second
recording is mostly silence by share. An app that follows `retry_recommended` would have asked for a
new take about half the time. For a prompt expected to take at most 1.5 s the check now goes by
whether the speech the prompt needs is there.

| Language | Single words | flagged before | after | Phrases | flagged before | after |
|---|---|---|---|---|---|---|
| English | 300 | 71 % | 0.3 % | 200 | 17 % | 0 % |
| German | 147 | 68 % | 0.7 % | 200 | 15 % | 0 % |
| Spanish | 300 | 67 % | 0 % | 200 | 19 % | 0 % |
| French | 214 | 63 % | 0 % | 200 | 17 % | 0 % |
| Italian | | | | 200 | 16 % | 0.5 % |
| Portuguese | 300 | 45 % | 0 % | 200 | 13 % | 1 % |
| Russian | 300 | 61 % | 0 % | 200 | 15 % | 0.5 % |
| Japanese | 300 | 48 % | 0.3 % | 200 | 14 % | 1 % |
| Korean | | | | 41 | 7 % | 0 % |
| Mandarin | | | | 200 | 10 % | 0 % |

The 1,600 noise-only recordings of issue #13 are all still caught, by the no-speech rule or by the
audio check. Scores do not change.

## Japanese

Japanese is the one language where a correct lone word still fails often. Three causes were found.

- **The written form.** A word written in kanji can have more than one reading, and on its own there
  is no sentence to choose by. Correct words written only in kana scored below 0.5 in 3.3 % of clips;
  words containing kanji in 10.1 %. Passing the kana reading of a single-word prompt
  (`phones_from_kana`, or kana as the text) removes this cause.
- **Vowel length.** On a lone word the speech model rarely marks a vowel as long, and the check
  compares each vowel with the clip's own typical vowel, which on a two-vowel word is the vowel
  itself. Of 41 correct words that got a length penalty, 71 % ended below 0.5. A length model trained
  on 4,983 real short prompts was tried: over single words and phrases together it brought correct
  prompts below 0.5 from 9.1 % to 6.8 % on the held-out half, but it separated planted length errors
  from correct phrases less well (AUC down 0.035, past the 0.03 allowed before the run), so it is not
  adopted. It is kept on a branch.
- **One low sound.** In the remaining failures a single slightly low sound pulls the word down.

## Japanese town names

Open JTalk's dictionary misreads 599 of the 1,892 Japanese cities, wards, towns and villages, mostly because 町 is always
"machi" there and many towns say "chō". Since 1.6.0 the reader knows them from Japan Post's postal code table
(`scripts/build_ja_towns.py`). A name two prefectures read differently (松前町) follows the prefecture written before it.
The same change follows readings given in brackets and fixes some fifty words.

Checked on every recording of Common Voice 15 (Japanese, `validated`, the half of the speakers used for development) whose
reading changed: 822 clips by 224 speakers, all accepted by the voters.

| | clips | fail, 1.6.0 | fail, now | clips with a word under 0.5, 1.6.0 | now |
|---|---|---|---|---|---|
| town names | 731 | 51.7 % | 13.1 % | 85.5 % | 33.7 % |
| other sentences | 91 | 7.7 % | 4.4 % | 95.6 % | 40.7 % |
| all | 822 | 46.8 % | 12.2 % | 86.6 % | 34.4 % |

99 clips score lower than before, all of them town names. Some of their readers may say "machi" where the town says "chō";
nobody has listened to them to check. How many wrong readings are caught was not measured here.

## Reproduce

    python bench/shortword/cv_scan.py en,de,es,fr,pt,ru,ja        # which clips are single words
    python bench/shortword/cv_pick.py ru:test:0 ...               # download the picked clips
    python bench/shortword/cv_phrases.py en,de,es,fr,it,pt,ru,ja,ko,zh-CN
    python -m bench.shortword.real run [--set phrases]
    python -m bench.shortword.real report [--set phrases]
    python bench/shortword/gate.py en,de,...                      # the audio check, no speech model needed

The three download scripts run from `$PRONUNCIADA_CACHE/shortword/cv/`.
