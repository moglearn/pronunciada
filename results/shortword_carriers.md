# Single-word prompts in every language

A word recorded on its own is scored lower than the same word inside a sentence: the speech model
was trained on sentences and hears little context in half a second of audio. French has had a fix
since issue #10: a short clip is heard after six short native recordings, and the model's output
for those recordings is thrown away. This page tests the same fix in the other nine languages.

## Result

100 words per language, each cut from a FLEURS validation recording of a native speaker.
"Said" is the word scored against its own text; "wrong" is the word scored against a different
word's text. Before = no native recordings, after = with them.

| Language | Said, scored below 0.5: before | after | Wrong, accepted: before | after | AUC before | after | Used |
|---|---|---|---|---|---|---|---|
| English | 20 % | 9 % | 6 % | 10 % | 0.951 | 0.975 | with the switch |
| German | 16 % | 7 % | 2 % | 7 % | 0.964 | 0.972 | with the switch |
| Spanish | 9 % | 0 % | 4 % | 3 % | 0.973 | 1.000 | with the switch |
| French | 12 % | 7 % | 7 % | 2 % | 0.960 | 0.994 | default (since 1.1.5) |
| Italian | 1 % | 0 % | 2 % | 4 % | 0.996 | 0.999 | with the switch |
| Portuguese | 2 % | 4 % | 8 % | 7 % | 0.991 | 0.995 | no |
| Russian | 8 % | 1 % | 0 % | 2 % | 0.999 | 0.999 | with the switch |
| Japanese | 16 % | 9 % | 9 % | 9 % | 0.955 | 0.976 | with the switch |
| Korean | 1 % | 2 % | 2 % | 6 % | 0.999 | 0.996 | no |
| Mandarin | 11 % | 1 % | 2 % | 2 % | 0.992 | 0.999 | with the switch |

The rule was fixed before the run: a language gets the recordings when the share of correctly said
words below 0.5 falls by at least a fifth and the AUC does not fall by more than 0.005. Seven
languages pass. Portuguese and Korean were already at 1 to 2 % and did not improve.

## How to turn it on

Set `PRONUNCIADA_CARRIER=1`. It then applies to English, German, Spanish, Italian, Russian,
Japanese and Mandarin clips with at most 1.2 s of speech. French has it on by default;
`PRONUNCIADA_CARRIER=0` turns it off everywhere. Longer clips are never touched.

It is a switch and not the default because scores of short clips change, and the published
benchmark figures were measured without it.

## Limits

- This is a partial fix. English, German, Japanese and French still score 7 to 9 % of correct
  words below 0.5.
- More wrong words are accepted in English (6 to 10 %), German (2 to 7 %) and Italian (2 to 4 %).
- A short clip costs six model runs instead of one.
- The words are cut out of sentences read by native speakers, which is harsher than a word said on
  its own. On real single-word recordings the problem is smaller and the recordings help less:
  `results/shortword_real.md`. Learners were not tested.
- 100 words per language: a difference of two or three words is noise.

## The noise rule and short clips

The first run of this test showed the "no speech heard" rule (issue #13) firing on correctly said
short words when the native recordings were in use (English 4 %, German 7 %, Japanese 6 % of said
words). The rule now fires on such a clip only if the clip heard alone also sounds empty. After
that change it fired on at most 1 % of said words in any language, the same as without the
recordings. The table above is from the run after the change.

## Reproduce

    python -m bench.shortword.carriers build
    python -m bench.shortword.carriers run
    python -m bench.shortword.carriers report

Numbers: `results/tables/shortword_carriers.json`. The recordings are the first 1.4 to 1.7 s of
six FLEURS train recordings per language (CC BY 4.0), listed in
`pronunciada/data/carrier/ATTRIBUTION.txt`.
