# The two-sound check: `result.contrast()`

```python
res = scorer.score("clip.wav", "Look at the ship")

# "Was it this sound or that one?"  (word 3 = "ship", sound 1 = /ɪ/)
res.contrast(3, 1, against="i")
# {"expected": "ɪ", "against": "i", "prob": 0.04, "margin": -6.1, "named": True}
res.contrast(3, 1)                       # no competitor named: the best other sound of the language
```

`result.contrast(word_index, phone_index, against=None)` does not change a score. The returned
keys and their meaning are stable. All the measurements are in
[results/sound_feedback_2026-12.md](../results/sound_feedback_2026-12.md).

`prob` is the probability that the expected sound was said, given that the expected sound or
`against` was said. It is a two-way acoustic decision. `PhoneResult.prob` answers a different
question, "would a rater accept this sound?", and raters accept some substitutions, so it can stay
high when the wrong sound of a pair was said. Use `contrast` when the app knows the pair it is
teaching (ship / sheep, think / sink): flag the sound when `prob < 0.5`.

- `margin` is the raw evidence in nats: the log-likelihood of the recording with the expected sound
  at that position minus the same with `against` there, everything else in the reference unchanged.
- The expected side keeps the position's accepted alternatives (weak forms, flaps), except the
  competitor itself. `against` may be any sound written in the model's symbols, also one outside
  the language.
- Without `against`, the best-fitting other sound of the language is used and `named` is false.
  This open form is looser: about 2.5 % of native English sounds fall below 0.5.

What to expect (held-out, rules written beforehand):

| | flagged at `prob < 0.5` | correct sounds flagged |
|---|---|---|
| English swaps planted in native sentences (FLEURS test), 24 directions | 94 % to 100 % | 0 % to 3.8 % |
| the same on lone words cut out of sentences (practice data) | 93 % | 6.9 % |
| speechocean762 test, substitutions the experts wrote down | 79 % | 6.2 % |
| L2-ARCTIC test, substitutions phoneticians marked | 20 % | 2.4 % |
| EpaDB test, the same | 25 % | 5.9 % |

The last two rows matter. A swap planted in native speech, like a scripted error read by a
synthetic voice, is a clean example of the other sound, and the score catches it. Most
substitutions that phoneticians mark in real learner speech are not clean: a /ð/ made as a stop at
the teeth, a final /z/ with little voicing, an /ɪ/ that is a little too close. The speech model
still hears those as the expected sound more often than not, and so does this score. It answers
"which of the two sounds was this closer to", not "would a phonetician mark it".

Other languages: the same recipe passes (at least 85 % of planted swaps at 5 % native false alarms)
in 108 of 119 directions. It does not for German final devoicing and vowel length, Italian and
Portuguese open / close mid vowels, Portuguese s for ʃ, Russian final devoicing and unstressed
vowels, and Korean aspiration; for Korean and Mandarin aspiration and Russian soft / hard, the
word's `contrast_prob` stays the better source. Italian doubling, Portuguese nasal vowels
and Mandarin tone are not two-sound contrasts and are not covered.
