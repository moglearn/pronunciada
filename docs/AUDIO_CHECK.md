# The audio check: `result.audio`

`pronunciada/quality.py` looks at the recording itself and says when it is too poor to score fairly.

Measured from the waveform before scoring (about 0.5 ms per 10 s; `Scorer(audio_check=False)`
turns it off). Scores are returned either way; the app decides whether to ask for a retry.

`result.audio` = `{schema_version, duration_s, clipped_share, peak_dbfs, noise_db, speech_db,
snr_db, speech_s, speech_share, lead_sil_s, trail_sil_s, expected_s, speech_ratio, issues,
retry_recommended}` (20 ms frames; `expected_s` = prompt syllables × the language's median
speech seconds per syllable on FLEURS validation; Japanese counts morae).

| issue code | rule | threshold |
|---|---|---|
| `clipped` | share of samples at the rail (≥ 0.99) or in flat runs at the clip's own peak | > 0.002 |
| `too_noisy` | SNR estimate = 95th − 10th percentile frame level | < 12.1 dB |
| `too_quiet` | mean level of the speech frames | < -69.1 dBFS |
| `too_short` | speech seconds / what the prompt needs | < 0.716 |
| `mostly_silence` | speech share of the recording, or less than 0.3 s of speech | < 0.312 |
| `not_heard` | the speech model found none of the text's sounds (see below) | n/a |

For a prompt expected to take at most 1.5 s (a word or a short phrase), `mostly_silence` does not go by the
share: one word in a two-second take is mostly silence. It fires only when the speech is shorter than both 0.3 s
and 0.716 of what the prompt needs. On real single-word recordings (Common Voice, seven languages) the old rule
flagged 45 to 71 % of takes and the new one 0 to 2 %; the noise-only recordings of issue #13 are all still
caught (`results/shortword_real.md`).

The noise floor (10th percentile) is read from frames above -90 dBFS, so zero padding at the
start of a recording does not count as a quiet room.

**`not_heard`** is the one issue that needs the speech model, so it is added after scoring. It
fires when the model's own reading of the recording has fewer than a fifth as many sounds as the
text, or has no more sounds than the text and none of the expected sounds reaches a posterior of
0.3. Then nobody read the text: `prob`, every word and sound, `completeness`, `fluency` and all
four `scores` are 0 (0.0001 for probabilities), every word is `omitted`, and `warnings` says so.
Without this rule such recordings got mid-range values, because the score models were only ever
fitted on recordings of people reading the text (issue #13). Measured in
`results/issue13_not_heard.md`. `PRONUNCIADA_NOT_HEARD=0` turns it off.

Set from data (`bench/coach/audio_gate.py`): each threshold is the 0.4 % tail of FLEURS
validation (normal audio), so together they flag 1.6 % of it (target < 2 %; Japanese 9.4 %,
English 3.6 %: those sets contain noisy and very quiet recordings). Synthetic degradations of
FLEURS validation: clipping caught 97–100 %, truncation to 40 % 99 %, a clip inside 4× silence
100 %, white noise at 0 / 5 dB SNR 100 %, at 10 dB 33 %, −50 dB attenuation 99.5 %, −35 dB 47 %.
Common Voice dev: 5.9 % of accepted and 13.4 % of rejected clips are flagged. Silence trimming
was not added: the gate reports `lead_sil_s` / `trail_sil_s` instead.
