# Changelog

Each release has full notes, with the measurements behind every change, on the
[releases page](https://github.com/moglearn/pronunciada/releases). This file is the short version.

## Unreleased

- Prompts of one word have a scoring network of their own in the first ten languages except Mandarin. On recordings by speakers it has
  not heard, 86 % of the missing sounds are caught (78 % in 1.6.0) and 69 % of the changed ones (65 %), and no more right words fail.
  English learners' words with full marks fail less often (4.7 %, 8.1 % before), and more of the badly graded ones are caught
  (53 %, 46 % before). The file is 2.2 MB and is loaded for one-word prompts only (`results/judge.md`, Single words).
- Japanese town names are read the way each town says its own: 金武町 is Kin-chō, not "Kanatake-machi", and 熊本市南区 is no
  longer read "ichi-nanku". 599 of the 1,892 cities, wards, towns and villages were misread. A reading given in brackets,
  浴衣（ゆかた）, is said once and always followed, and some fifty words the dictionary took apart are fixed (立ち上る, 床板, 互に).
  On 822 native recordings with such words that Common Voice's voters had accepted, 12 % fail (47 % in 1.6.0)
  (`results/shortword_real.md`, Japanese town names).
- Names, foreign words and derived words are read far better in English, German, French, Italian, Spanish and Portuguese.
  French read Laurent as "lor", German read James with German letters, and English guessed British spellings (organised,
  colourful) and places (Gloucestershire). Spelling rules, compound rules and tables of 750 to 2,250 names per language replace
  most of the guessing. On native recordings the changed words fail 40 to 70 % less often, and names swapped for a similar one
  are caught more often in all six (`results/reader_words.md`).
- Ukrainian and Bulgarian words typed with Latin letters that look the same ("вiн" with a Latin i) are read as the words they are;
  native speakers failed 24 % of them before and 1 % now. Greek cut-off words (σ' αγαπώ) are no longer read by the name of the
  letter, Turkish names soften their last consonant before an ending (Zonguldak'a), and about seventy words are corrected in
  twelve other languages (`results/reader_words.md`).
- Mandarin: 为 is wéi or wèi by its sentence (it was always wèi), 率, 藏, 茄, 佛, 朝鲜 and about sixty other readings are fixed,
  and 为 is no longer glued to the word beside it. Japanese: about ninety more words read by context (店, 種, 灯り, 所謂).
  Russian: -его and -ого keep their г where they should (строго, много), and X-нибудь, X-либо, кое-X are one word.
- Letters of other languages (Yōko, Łódź, Şahin) are read as the nearest letter. They used to be dropped.

## 1.6.0 (2026-12-25)

- Arabic, Danish, Hebrew, Romanian and Vietnamese are no longer experimental (#21). On native recordings no version had
  scored, they catch 85 to 94 % of the changed words, and 1.5.0 caught 68 to 85 % of the same ones. No more right words are
  flagged. They have a second scoring network of their own, Danish and Hebrew are looked up in word lists, and
  Vietnamese and Romanian read numbers, dates and foreign names better (`results/extended_languages.md`).
- The other added languages catch more wrong words, and most flag fewer right ones. On native recordings no version had scored,
  Dutch goes from 91 to 98 %, Norwegian from 86 to 94 %, Finnish from 83 to 93 %, Polish from 82 to 91 %, Hungarian from 79 to
  90 %, and so on for 19 of the 20. Swahili keeps the network it had (`results/extended_languages.md`, round 4). Norwegian
  and Swedish are looked up in word lists. The networks are 2.2 MB each, one per two to five languages, and only the one
  a language needs is loaded.
- The second scoring network of the first ten languages was taught on with 285,000 texts, mostly native recordings paired with their
  own text or with one that has a planted mistake. On sentences kept out of training it catches 84 % of the slightly wrong words (80 %
  before) and flags as many right ones (1.3 %). The grades of rated learners stay as they were
  (`results/judge.md`).
- Against Azure 66 of 84 comparisons are now significantly better (62 before) and none worse. In prompts of one word 4.0 % of the
  right words fail (4.9 % before) and 80 % of the wrong ones are caught (79 % before).
- Codes, units, version numbers, amounts like "$2.3 million" and words in another script are read the way people say them, in all
  35 languages. Fewer words are skipped in Japanese, Korean, Mandarin and Russian.
- `tier` is now `core`, `extended` or `ipa`. `languages("experimental")` returns an empty list, and so does `EXPERIMENTAL` in
  the npm package.
- The installed package grows by 30 MB because of the added networks and word lists. Speed and memory are the same
  (`results/speed_2026-12-25.md`).

## 1.5.0 (2026-12-24)

- A second scoring network (3.9 MB) reads the speech model's own rows around every sound, and its answer is averaged
  with the one from before. It finds more wrong words in all ten languages and hears Mandarin tones better
  (`results/judge.md`). In single words it catches 62 % of planted mistakes, 49 % before. `PRONUNCIADA_JUDGE=0` turns it
  off, and so does `PRONUNCIADA_PERMISSIVE=1`.
- Faster: the speech model runs with 8-bit arithmetic in most of its products (the weights are the same) and pitch
  tracking runs beside it. The default model file is a new download of the same size, and the prepared copy of the old one
  in the cache folder (`model.q4.emb-*`) can be deleted (`results/speed_2026-12-24.md`).
- ONNX Runtime's usage reports to Microsoft are switched off. Its recent official builds send them unless told not
  to (`docs/SETTINGS.md`).
- 25 more languages, read by spelling rules. 20 passed a test on native speech and are the new `extended` tier: Bulgarian,
  Catalan, Croatian, Czech, Dutch, Filipino, Finnish, Greek, Hindi, Hungarian, Indonesian, Malay, Norwegian, Polish,
  Slovak, Swahili, Swedish, Thai, Turkish and Ukrainian. Arabic, Danish, Hebrew, Romanian and Vietnamese missed the mark
  and are marked `experimental` (`docs/LANGUAGES.md`, `results/extended_languages.md`).
- The C++ core, the npm package and the browser build have the second network, the 25 languages and the one-word
  models too. Their language files are larger (7 to 15 MB) and belong to this version.
- The C++ core scores a pronunciation written in IPA, for any language, from a target made ahead of time in Python
  (#22, by @jaysonvirissimo). Its bundle is `pronunciada-ipa.bin`. The exporter used to build that bundle with the
  wrong language's models (`docs/CPP_PORT.md`).
- A recording cut tight at its start or end no longer costs the first or last word its score.
- Korean and Japanese text whose letters are stored in pieces (macOS file names and some editors do
  this) is now read correctly. Korean gave no sounds at all, and Japanese lost its voicing marks.
- Audio passed as 32- or 64-bit integers that hold 16- or 24-bit samples no longer loads as near
  silence, and stereo whose two sides cancel out uses the louder side.
- Text reading, checked against native recordings in seven languages. A second dictionary pronunciation
  is now accepted when it is longer or shorter than the first (about 11,000 English, German, French and
  Italian words, such as "discounted" without its second t).
- Russian: written-out dictionary entries are read in one notation, and друг, кто, хорошо and others
  have their right sounds. Clusters such as those in позднего, легче and отзывы are simplified the way people say
  them, ты, любовь, езжу and менеджер are fixed, and about 1,400 words have their stress on the right syllable (#23,
  from the lists by @itsbaratov).
- A word whose two meanings are stressed differently (за́мок and замо́к, English "record", "present")
  is no longer marked down for either stress.
- German: tun, Daten, Beamte, China, geht's and words in -ungen. Italian: c and g are soft in plurals such as nemici and
  scientifici; famiglia, miliardi and azienda. French: sœurs, suffit, viennent, and œ typed as "oe". Portuguese: the
  four sounds of x (próximo, táxi, exame, caixa).
- Short forms are read by what stands next to them: "no." is number only before a number, "8 h" is
  read as hours, "100 m" as meters and "km/h" as kilometers per hour, "$5" is five dollars and "$2 million" two million
  dollars, "St Peter" and "Main St" differ, "v. Chr." and "a.C." are written out, "secolo XV" and "Louis XIV" are read
  as numbers, "3. Oktober" is an ordinal and 11:00 is said without the zeros. Numbers may be grouped with a
  period, a comma or any kind of space. COVID, NASA and UNICEF are words.
- The added languages compare the sounds they heard with the whole text. A recording of another sentence passed about one
  time in twelve; it now fails, and `warnings` says so.
- The sentence probability hears single wrong words: it now adds the average sound to the sentence model's answer. With
  one word changed, 67 % of long sentences still pass instead of 92 %, and 6 % of phrases of two to four words instead of
  59 %. Right sentences pass as often as before (`results/judge.md`).
- A single Mandarin syllable said with another tone fails more often.
- Japanese texts in the spelling from before 1946, as in books out of copyright, are read correctly: 思つた, 言ふ, いゝ.
- A fast reader is no longer told that the recording is too short when every word was heard.
- A word that was not said gets a `score` of 0. Mandarin `fluency` and `scores["fluency"]` are the same number.
- Units after a number are read in Mandarin and Korean too (5 kg, 25 °C), and g and l in every language. English
  words with accents (café, résumé), joined letters copied from a PDF, Portuguese "â" before m or n, French fasse, blog
  and sherpa.
- The server answers every method with JSON and says when its port is taken, on Windows too. A country code given as a language
  (`jp`, `kr`) gets a hint.
- The C++ core and the npm package no longer crash on a recording shorter than 5 ms, and scale samples that hold 16-bit
  values as Python does. The npm package builds with webpack, says why a file cannot be used, does not keep a broken
  download, drops the `threads` option (it had no effect) and stops at 60 seconds of audio.

## 1.4.1 (2026-12-17)

- `timings`: more exact word and sound edges. A second small network (1.6 MB) places the same edges from
  the whole recording and the two are averaged. On held-out speech, words that play whole go from 90.5 to
  94.3 % in English, 98.4 to 99.1 % in Mandarin and 91.1 to 93.0 % in German, and fewer clips catch a piece of
  the next word. It takes 11 to 48 ms longer. Scores do not change (`results/timings.md`).
- Browser demo: a sentence you type is turned into its expected sounds on your device, in all ten
  languages, by the library's own text code running in the page (Pyodide). The demo no longer sends
  the text to a server. Same answers as the Python library on 3,876 test sentences
  (`docs/CPP_DEMO_DEPLOY.md`).

## 1.4.0 (2026-12-14)

- Experimental: `Scorer.live(text)` marks words as correct while the speaker is still reading. On
  learners in six languages 78 to 94 % of the words are marked about 0.4 s after they end, and 0.2 to
  1.2 % of those are wrong at the end. Mistakes come with the final result (`docs/LIVE.md`,
  `results/live.md`). Python only.
- The scoring server as a container image, `ghcr.io/moglearn/pronunciada`, with the model inside
  (`docs/SERVER.md`).
- `pronunciada` on npm: the C++ core for browsers and Node (`cpp/npm`).
- `lang="ipa"`: score a pronunciation written in IPA, for any language or for a name in one of the
  ten. It uses models that are not fitted to the language and gives sounds, words and sentence
  scores only. Measured on the ten core languages with their own dictionaries writing the IPA, it
  catches 38 to 83 % of planted wrong words where the core scorers catch 75 to 87 %
  (`docs/LANGUAGES.md`, `results/ipa_tier.md`). `pronunciada.phones_from_ipa()` builds a target
  from IPA, also for a core language. `result.tier` is `"core"` or `"ipa"`. Python only.
- Fixed (#18): a text with about 20 or more words that are not in the recording could use more than
  16 GB of memory and take minutes. The aligner now falls back to a log-domain pass and runs the
  exact pass in batches: 25 unspoken words take 1.3 s and 0.7 GB, 125 take 1.7 s and 1.0 GB.
- New page on which number to show a learner: `docs/SCORES.md`.
- Fixed: a region code the table did not list (`es-ES`, `en-AU`, `fr-CA`, `pt-PT`) raised in the
  Python API; it now falls back to its language. The server read `zh-HK` as Mandarin; it is now
  refused everywhere.
- Fixed: a malformed target (a missing key, a wrong type, a NaN prior) raised `KeyError` or
  `TypeError` from inside the scorer; it now raises a `ValueError` that names the problem. A
  sample rate that is not exactly 16000 is refused by `score_phones`.
- Fixed: the server answered 400 instead of 501 when a language's optional package failed to
  import during scoring.
- C++ core, browser and npm: a text much longer than what was spoken no longer takes minutes
  (31 s of audio against a text twice as long: 91 s before, 2.8 s now) and gives Python's numbers.
  The aligner has the log-domain pass Python gained for issue #18 (`docs/CPP_PORT.md`).
- `phones_for()` writes the `uncertain` and `oov` marks the on-device core reads. Without them the
  word score of a number or an abbreviation differed from Python by up to 0.6 in the browser. Make
  stored targets again.
- A target is bounded in Python and C++: 4000 sounds, 32 alternatives of a sound, 16 other readings
  of a word. One sound with thousands of alternatives could use gigabytes of memory.
- C++ core: a damaged language bundle (a download that was cut off) is refused instead of being
  scored with wrong numbers or crashing. Bundles carry a checksum from now on; earlier ones still
  load.
- C++ core and npm: a `strictness` that is not a number is an error instead of NaN scores.
- Fixed: `Scorer.live()` accepts only a sensible sample rate, interval and budget, and its cache
  of log-probabilities no longer grows past `cache_size`. `contrast()` checks the types of its
  arguments.

## 1.3.1 (2026-12-12)

- `timings(audio, text)`: the start and end of every word and sound, and a range to play for each
  word, for playing a learner's word next to the same word from a reference recording. Held out, the
  range keeps the whole word 90.5 % of the time in English, 98.4 % in Mandarin and 91.1 % in German
  (`docs/TIMINGS.md`, `results/timings.md`). Also `pronunciada timings` on the command line. It is a
  separate pass and changes no score.
- Single-word prompts: the sounds of the word have their own model in the same seven languages as the
  word model of 1.3.0. On held-out learner words cut from speechocean762 sentences, poor sounds that
  pass fall from 49.0 % to 36.7 % with as many good sounds failed as before (3.9 %), and good against
  poor sounds are told apart better (AUC 0.900 to 0.920). Alone is still behind inside a sentence
  (0.951). Only `prob` of the sounds of a one-word prompt changes (`results/shortword_sounds.md`).
  Switch: `PRONUNCIADA_SOUND_LONE=0`. The C++ core does not have this model yet.
- A word that was not said has no length estimate (Python and C++ core).

## 1.3.0 (2026-12-07)

- Single-word prompts have their own word model in English, German, Spanish, French, Portuguese,
  Russian and Japanese (#15). The sentence-trained one failed good words about twice as often when
  they were said alone. On held-out native recordings fewer wrong words pass in six languages and fewer
  correct words fail in six; learner words rated 10 / 10 fail a third less often
  (`results/shortword_lone.md`). Switch: `PRONUNCIADA_WORD_LONE=0`.
- Every word and every sound has a `score` (0 to 1): a grade on the expert raters' scale, next to
  `prob`, the pass or fail probability. For a failed single word the score is capped so that a
  different word does not get a passing grade.
- Azure-format output: `AccuracyScore` of words, syllables and sounds is now the score, which sits
  closer to Azure's values and to expert ratings than the probability did. `accuracy_from="prob"`
  gives the earlier numbers.
- When nothing was heard, `sounds_prob` is at the floor like the other values.
- One-syllable Mandarin prompts (#16): the tone model's window now ends where the voice ends (a long
  citation vowel was cut off up to 0.4 s early, and a rising tone 2 was heard as tone 3), it also
  reads the pitch level, and it was fitted again on the same recordings. On the reporter's native
  recordings tone 2 passes 95 % of the time (83 % before) and tone 3 90 % (88 %); held-out Common
  Voice clips are flagged 18.3 % of the time (19.5 %). A tone 4 that ends in creaky voice is still
  often heard as tone 3 (`results/issue16_tone2_window.md`).
- Tables scored again on this version. No comparison on learner recordings changed side. On the
  Common Voice native-speaker table English, French and German are still ahead of Azure but no longer
  significantly, mostly from the stricter short-prompt and not-heard rules of 1.2.0, so the count
  against Azure is 52 significantly better of 84 (55 before) and still none significantly worse.
- The pitch tracker is faster (one double-precision FFT for its correlation). Scores are unchanged on
  every recording checked; a sentence takes about 3 ms less.
- C++ core: it now builds on Linux, macOS and Windows on every change (`.github/workflows/cpp.yml`),
  and `cpp/ios-bench/` is a small app that times it on an iPhone. On an iPhone 17 Pro Max a sentence
  takes 84 ms, 39 times faster than real time (`docs/CPP_PHONE_MEASUREMENT.md`).
- Browser build as one download, with a minimal example page (`cpp/wasm/example.html`) and
  `scripts/make_targets.py`, which writes the expected sounds of your own sentences (`cpp/README.md`).

## 1.2.0 (2026-12-05)

Scope: the library scores a reading against its text. Extras that did not meet that bar were removed.

**Removed** (still in 1.1.7)

- `result.coaching()`, `pronunciada.tips`, `result.sound_feedback()` and the `--coach`,
  `--sensitivity` and `--max-tips` options. Use the scores, and `result.contrast()` for a known pair
  of sounds.
- `PhoneResult.heard` (also the second entry of `NBestPhonemes` in the Azure layout, and `heard` in
  the C header; C code must be rebuilt).
- `pronunciada mcp` and the `mcp` extra.
- `Scorer(device=...)` and `--device`. Pronunciada runs on the CPU.

**Short prompts**

- Mandarin: one-syllable prompts get their own tone model (#12).
- One-word prompts: the sentence result follows the word. Short phrases: `result.prob` cannot be
  higher than the mean of the word probabilities.
- The audio check no longer reports `mostly_silence` for a lone word.
- `PRONUNCIADA_CARRIER=1` extends the lone-word fix to seven more languages (off by default).

**Recordings with no speech** score 0 and carry `not_heard` in `result.audio["issues"]` (#13).

**Robustness**

- Bad audio raises `pronunciada.AudioError` with the reason; NaN samples, 8-bit audio and odd text
  input are handled. Limits: 10,000 characters per prompt, 120 seconds per recording.
- A read-only model folder gives the same scores as a writable one. Before, the scorer silently fell
  back to a reduced model there and scores changed.
- One `Scorer` can be used from several threads.
- Model downloads: fixed commit and SHA-256 for every file, a cut download is retried, a timeout and
  a clear `ModelDownloadError`.
- Server: body-size limit holds for chunked uploads, idle connections time out, failures are logged.
- A setting that is not a number is reported by name. Supported settings: `docs/SETTINGS.md`.
- C++ core: no exception crosses the C interface; malformed targets, oversized input and damaged
  language files give an error instead of a crash; output does not depend on the system locale.
- Windows: data files are read as UTF-8.

**Licensing:** `PRONUNCIADA_PERMISSIVE=1` uses a Korean and Mandarin aspiration model trained without
share-alike data (#14).

## 1.1.7 (2026-11-30)

Pitch tracking on recordings with digital silence fixed; every benchmark re-scored.

## 1.1.6 (2026-11-29)

`result.contrast()`: a strict two-way check of one sound.

## 1.1.5 (2026-11-29)

The 52 MB model (`q4`) is the default; the 71 MB model is removed. Lone French words fixed (#10).

## 1.1.0 to 1.1.4 (2026-11-24 to 2026-11-29)

Accuracy work across the ten languages, a score for each Mandarin character, the 52 MB model as an
option. See the releases page.

## 1.0.0 to 1.0.2 (2026-11-17 to 2026-11-19)

First public releases.
