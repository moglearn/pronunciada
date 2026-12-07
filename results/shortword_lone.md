# A word model for single-word prompts

Issue #15: two clips of a learner saying "four" and "apples" scored 0.45 and 0.47 as words, although
every sound in them scored above 0.5. This page measures that effect, describes the fix and gives the
held-out result.

## The effect

The word model was trained on words inside sentences. A word recorded alone gives it inputs it never
saw: there are no neighbouring words, and the speech model has half a second of audio instead of a
sentence. There is no open set of learners recorded saying single words with expert ratings, so the
nearest real data was used: speechocean762 words (learners of English, five expert raters, word
accuracy 0 to 10) cut out of their sentence at the scorer's own word times and scored as a one-word
prompt (`bench/shortword/learner_cut.py`). The cut is artificial; the audio and the ratings are real.

On the 10,982 test words (125 speakers), the same word scored inside its sentence and alone:

| | Rated 10 / 10, scored below 0.5 | Rated 5 or less, scored 0.5 or more | AUC (rated 9-10 against 5 or less) |
|---|---|---|---|
| Inside the sentence | 6.0 % | 38.2 % | 0.904 |
| Alone, sentence-trained word model | 14.3 % | 39.9 % | 0.824 |
| Alone, new word model | 9.7 % | 49.3 % | 0.818 |

A good word was failed more than twice as often when it was scored alone.

## What was tried

- **Lead-in recordings** (`PRONUNCIADA_CARRIER=1`): good words below 0.5 fell from 13.5 % to 9.3 % on a
  development sample, at six model runs per clip, and more poor words passed. Not adopted as the default.
- **The clip heard after a copy of itself**: worse (11 % to 21 %). Dropped.
- **A word model for lone words**, fitted on real recordings. Adopted; described below.
- **The speech model's internal activations as extra inputs**: AUC 0.896 to 0.905 in cross-validation,
  too little for the added size. Not used.

## The model

`pronunciada/word_lone.py`, `pronunciada/data/calib/word_lone.json`. For a prompt of one word, the word's
lenient and strict log-odds come from two logistic regressions on the sentence-trained word model's own
inputs and outputs (18 numbers; nothing new is computed from the audio). Fitted by
`bench/shortword/lone_fit.py` on:

- 11,014 speechocean762 **train** words cut out of their sentences, with the labels the shipped word
  model uses (lenient: every sound at least 1.0 and word accuracy at least 5; strict: 1.8 and 8);
- 1,703 Common Voice single-word clips of native speakers in seven languages (development half) against
  their own word, and 1,699 against another word.

Each of the three groups carries the same weight. Prompts of two or more words are untouched. It is
applied in the seven languages it could be checked in: English, German, Spanish, French, Portuguese,
Russian and Japanese. Italian, Korean and Mandarin keep the sentence-trained model, because there is no
real single-word set to check them on. Switch: `PRONUNCIADA_WORD_LONE=0`.

## Held-out result

Scored once, after the model file was written (`bench/shortword/lone_report.py`,
`results/tables/shortword_lone_heldout.json`).

**Native speakers, Common Voice single words, the held-out half.** "Said" is the clip against its own
word, "wrong" against another word.

| Language | Clips | Said, below 0.5: before | after | Wrong, accepted: before | after | AUC before | after |
|---|---|---|---|---|---|---|---|
| English | 400 | 8.5 % | 6.5 % | 4.5 % | 1.5 % | 0.965 | 0.979 |
| German | 85 | 12.9 % | 7.1 % | 8.2 % | 2.4 % | 0.968 | 0.988 |
| Spanish | 246 | 4.9 % | 4.5 % | 6.9 % | 6.5 % | 0.957 | 0.956 |
| French | 104 | 5.8 % | 6.7 % | 3.8 % | 2.9 % | 0.975 | 0.982 |
| Portuguese | 400 | 1.5 % | 0.7 % | 4.0 % | 3.0 % | 0.997 | 0.999 |
| Russian | 279 | 4.7 % | 3.6 % | 0.4 % | 0.4 % | 0.999 | 0.999 |
| Japanese | 336 | 9.8 % | 8.9 % | 1.5 % | 0.9 % | 0.983 | 0.986 |

Fewer wrong words pass in six languages and none more; fewer correct words fail in six (French: 7 clips
instead of 6 of 104). English and Spanish are mostly digits, "yes" and "no" from clips nobody has
voted on, and some hold no audible word.

**Learners** (first table): good words fail a third less often (14.3 % to 9.7 %) and poor words pass
more often (39.9 % to 49.3 %). The ranking is no better (AUC 0.824 and 0.818). On learners the new model
is more lenient, not more accurate: the evidence in half a second of audio is the limit, and no model
that reads the same evidence gets past it.

The two clips of issue #15 score 0.65 ("four") and 0.65 ("apples"); against "door" and "april" they
score 0.03 and 0.27. On the 1,120 noise-only recordings of issue #13 in these seven languages nothing
changed (0.3 % score 0.5 or more, as before).

## A score next to the probability

`prob` is the probability that a strict listener accepts the word. It is the right number for a pass or
fail decision and the wrong one to show as a grade: it falls steeply on one weak sound. Every word now
also has `score`, 0 to 1, the expert 0-10 word accuracy scale divided by ten, and every sound has
`score` on the expert 0-2 scale divided by two. Both were computed before and not returned.

On the speechocean762 test words, inside their sentences:

| Word value | Agreement with the experts (PCC) | Agreement with Azure (PCC) | Mean distance from Azure, 0-100 |
|---|---|---|---|
| `prob` x 100 | 0.583 | 0.568 | 12.2 |
| `score` x 100 | 0.676 | 0.659 | 7.5 |
| Azure word accuracy | 0.610 | | |

For sounds (14,809 of the test set): `prob` 0.628, `score` 0.707, Azure 0.539. The Azure-format output
(`pronunciada.compat.azure`) therefore reports the scores as `AccuracyScore` for words, syllables and
sounds; `accuracy_from="prob"` gives the earlier values.

For a single-word prompt the word score alone is lenient on a different word (5.3 of 10 on average for
a native clip scored against another word). When the word's probability is below 0.5 its score is capped
at 3 + 14 x probability on the 0-10 scale, 3 being where the raters put a wrong word. Held-out natives:
0.93 to 0.97 for the word that was said, 0.32 to 0.38 for another word. On learner words scored alone the
score agrees with the experts at 0.46 (inside the sentence 0.68).

## Reproduce

    python -m bench.shortword.learner_cut run --split train --n 2500 --conds off --tag _full
    python -m bench.shortword.real run --split dev --n 400 --off-only --features --out-tag _feat
    python -m bench.shortword.real run --split dev --n 400 --langs fr --default --features --out-tag _feat
    python -m bench.shortword.lone_fit cv
    python -m bench.shortword.lone_fit fit
    python -m bench.shortword.learner_cut run --split test --n 2500 --conds old,new --tag _ab
    python -m bench.shortword.real run --split test --n 400 --ab --out-tag _ab
    python -m bench.shortword.lone_report
