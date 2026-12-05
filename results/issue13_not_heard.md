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

When the rule fires every score is 0, `completeness` is 0, every word is `omitted`, the result
carries a warning, and `audio["issues"]` gains `not_heard` with `retry_recommended` set.
`PRONUNCIADA_NOT_HEARD=0` turns the rule off.

The second part exists for single words: a one-syllable prompt expects two or three sounds, so
a count alone cannot separate noise from a short word.

## Check

`bench/issue13/collect.py` scores, in each of the ten languages: 40 native FLEURS validation
sentences against their own text and against another sentence's text, 40 words cut from them
against their own text and another word's, and eight kinds of noise-only audio (white, pink and
brown noise, hum, babble made of reversed speech, the reporter's clip, near silence, clicks)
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

## Limits

- Speech in the wrong language, or the wrong sentence, is not noise: it is scored as
  mispronounced or omitted words, as before. The rule is about recordings with no speech.
- Thresholds were chosen on this set, so the table is a fit, not a blind test. The published
  learner benchmarks were not re-scored with the rule; on the 800 real sentence recordings above
  it never fired.
- A missing or added word is reported the same way as before: `word.omitted`, `completeness`,
  and the `missing_word`, `extra_speech` and `mispronounced_word` entries of `coaching()`.
