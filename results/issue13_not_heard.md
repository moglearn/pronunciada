# Noise-only recordings (issue #13)

A recording that held only background noise came back with overall scores between 0.26 and 0.78,
depending on the prompt, and with short words marked as passed. This note records what was wrong, the rule that fixes it and how
the rule was checked.

## What was wrong

Two separate things.

1. **The audio check missed the clip.** The noise floor was read as the 10th percentile of all
   20 ms frames. The reporter's clip starts with 0.24 s of digital zeros (12.6 % of its frames),
   so the floor read -120 dB and the signal-to-noise estimate read 76 dB. The floor is now read
   from frames that hold a signal (above -90 dB). The same clip now reads 10.3 dB and is flagged
   `too_noisy`. Recordings without digital silence are measured exactly as before.
2. **Nothing said "no speech was heard".** On noise the speech model decodes almost no sounds
   (0 to 7 for a whole sentence), but the scorer still aligned the text to the audio and gave
   each sound whatever weak evidence it found. Short words such as "by" came out at 0.5 to 0.66.

## The rule

After the speech model has run, the recording is treated as not containing the text when

- the model decoded fewer than 0.2 sounds for every sound the text expects, or
- it decoded no more sounds than the text expects and no expected sound reached a probability
  of 0.3 anywhere in the recording.

The rule stands down when the waveform itself shows that somebody spoke: the audio check raises
nothing and the pitch tracker finds an unbroken voiced stretch of at least 50 ms (added on
5 December, see "Real single words" below).

When the rule fires every score is 0, `completeness` is 0, every word is `omitted`, the result
carries a warning, and `audio["issues"]` gains `not_heard` with `retry_recommended` set.
`PRONUNCIADA_NOT_HEARD=0` turns the rule off.

The second part exists for single words: a one-syllable prompt expects two or three sounds, so
a count alone cannot separate noise from a short word.

## Check

`bench/issue13/collect.py` scores, in each of the ten languages: 40 native FLEURS validation
sentences against their own text and against another sentence's text, 40 words cut from them
against their own text and another word's, and eight kinds of noise-only audio (white, pink and
brown noise, mains hum, clicks, digital silence, the reporter's clip)
against 10 sentence prompts and 10 word prompts. English adds 400 learner recordings from
speechocean762. 3,600 scored items in all. Numbers are from the scorer's own output with the
rule on (`results/tables/issue13_not_heard.json`).

| Group | Items | `not_heard` raised | Mean overall score | Any audio issue raised |
|---|---:|---:|---:|---:|
| Noise only, sentence prompt | 800 | 800 (100 %) | 0.00 | 100 % |
| Noise only, single-word prompt | 800 | 785 (98.1 %) | 0.01 | 100 % |
| Native sentence, own text | 400 | 0 | 0.79 | 2.3 % |
| Learner sentence, own text (speechocean762) | 400 | 0 | 0.74 | 0 % |
| Native word, own text | 400 | 1 (0.25 %) | 0.78 | 10.8 % |
| Native sentence, another sentence's text | 400 | 1 (0.25 %) | 0.44 | 24.5 % |
| Native word, another word's text | 400 | 32 (8 %) | 0.51 | 21.8 % |

Before the rule the noise-only groups had a mean overall score of 0.5 (sentences) and 0.6
(words), and 3.2 % and 13.9 % of them passed at 0.5. After it 0 % and 0.6 % pass, and all 1,600
carry an audio issue.

The one native word that the rule fires on is an English "which" that had already scored 0.21.
The 15 noise-only word items that escape `not_heard` are all flagged by the waveform check.
No score of an item the rule did not fire on changed.

## Real single words (5 December)

The check above used words cut out of sentences. On words recorded on their own the rule did
something it should not: it called correct recordings "no speech". `bench/issue13/short_real.py`
scores validated Common Voice 22.0 single-word recordings (CC0; Mandarin: one-character
recordings), each against its own word and against another word, and the eight noise kinds
(1.5 s and 3 s) against 12 words per language. The recordings were split by speaker into a
development and a held-out half before any scoring. Everything is scored with the rule off and
the numbers the rule reads are kept, so both versions are judged on the same scores.

Development half, the rule as first written: it fired on 4 of 1,073 correct words in seven
languages and on 53 of 300 correct Mandarin characters (18 %), 42 of which would have passed.
The speech model makes little of some lone Mandarin syllables (五, 二, 一 are a single vowel),
and on those clips its output looks the way it does on noise. The waveform does not: these are
clean recordings with a voiced syllable in them, while every noise recording either fails the
audio check (stationary noise, hum, silence, the reporter's clip) or has no voiced stretch
(clicks). So the rule now stands down when the audio check raises nothing and there are 50 ms of
unbroken voicing. The condition and its two numbers were fixed on the development half; the
held-out half was scored once:

| Held-out half | Rule as first written | With the waveform condition |
|---|---:|---:|
| Correct Mandarin characters called "no speech" (300) | 39 (13 %) | 9 (3 %) |
| Correct words called "no speech", seven other languages (1,150) | 6 | 2 |
| Noise-only recordings called "no speech" (1,424) | 1,365 | 1,365 |
| Noise-only recordings that pass at 0.5 | 20 | 20 |
| Another word's text accepted at 0.5, seven other languages (1,151) | 29 (2.5 %) | 31 (2.7 %) |
| Another character's text accepted at 0.5, Mandarin (300) | 38 (13 %) | 55 (18 %) |

The cost is in the last row. The first version of the rule also zeroed many Mandarin recordings
scored against the wrong character, because it could not tell them from noise either. Those now
get the scorer's ordinary result, and 18 % of them pass, against 21 % with no rule at all. The nine
Mandarin recordings still called "no speech" are flagged too noisy or too quiet, or have no voiced
stretch. Every noise result is the same as before in both halves, and in the 1,600 noise-only
items of the first check all have an audio issue, so none of them can be affected.
`PRONUNCIADA_NOT_HEARD_WAVEFORM=0` gives the rule as first written.

    python -m bench.issue13.short_real run --split dev      # then: report --split dev

## Limits

- A loud voiced sound that is not speech (humming a note, a dog's bark) in an otherwise clean
  recording is not called "no speech" by the rule any more; it is scored against the text like any
  other recording. None of the test recordings is of that kind.
- Speech in the wrong language, or the wrong sentence, is not noise: it is scored as
  mispronounced or omitted words, as before. The rule is about recordings with no speech.
- Thresholds were chosen on this set, so the table is a fit, not a blind test. The published
  learner benchmarks were not re-scored with the rule; on the 800 real sentence recordings above
  it never fired.
- A missing or added word is reported the same way as before: `word.omitted`, `completeness`,
  and the `missing_word`, `extra_speech` and `mispronounced_word` entries of `coaching()`.
