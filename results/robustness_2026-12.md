# Stress test of inputs and recording conditions (December 2026)

What happens when Pronunciada is given something a careful benchmark never contains: a broken
file, an odd text, a recording that is too quiet or too long. Scripts: `bench/robustness/`.
Every number here is from English FLEURS validation recordings of native speakers unless it
says otherwise, so this is a check of stability, not of accuracy.

## Odd inputs (`bench/robustness/inputs.py`)

72 cases through the whole scorer. After the fixes of this round every case ends in a finite
result or in an error that says what is wrong. What changed:

| Input | Before | Now |
|---|---|---|
| NaN samples in the buffer | NaN reached the model | replaced, scored normally |
| a Python list of samples, `None` | cryptic libsndfile error | list is scored; `None` raises `AudioError` |
| WebM / MP4 bytes from a browser | `LibsndfileError: Format not recognised` | `AudioError` naming the format and what to send |
| unsigned 8-bit samples | scored with a DC offset of half the range | centred |
| int16 values left in a float array | clipped to a square wave | rescaled |
| sample rate 0, negative, text | division error or a silent wrong rate | `AudioError` |
| zero-width space inside a word | the word was split in two | removed |
| full-width Latin text (Ｈｅｌｌｏ) | "no scorable sounds" | read as plain letters |
| `bytes` or a list as the text | scored as the text `b'hello` | bytes read as UTF-8; list raises `TypeError` |
| a 5,000-letter "word" | 19 s in the text front-end | refused (limit 100 letters) |
| Japanese text over about 5,000 characters | `RuntimeError` from the tokenizer | `ValueError` asking for sentences |
| strictness = NaN | every probability NaN | `ValueError` |

Also tried, and already fine: stereo in either layout, 8 / 44.1 / 48 kHz, WAV / FLAC / Ogg / MP3
bytes, truncated files, a 50 ms clip, one sample, an empty take, text that is only punctuation or
emoji, the wrong script, HTML, numbers and prices, four threads on one `Scorer`.

336 awkward texts (symbols, mixed scripts, emoji sequences, units, lone combining marks, format
strings) went through the text front-end of each of the ten languages: no exception other than
the documented `ValueError`, nothing slower than a second.

## The same recording under different conditions (`bench/robustness/stability.py`)

30 recordings, 599 words. Change of the sentence probability against the untouched recording:

| Condition | Mean change | Largest change | Words crossing 0.5 |
|---|---:|---:|---:|
| 10 dB quieter | 0.004 | 0.012 | 2 of 599 |
| scaled to full level | 0.005 | 0.021 | 1 of 599 |
| saved as a 16-bit WAV file | 0.004 | 0.021 | 0 of 599 |
| DC offset of 0.05 | 0.000 | 0.007 | 0 of 599 |
| 0.5 s of digital silence added at both ends | 0.014 | 0.211 | 5 of 599 |
| 0.5 s of quiet noise added at both ends | 0.015 | 0.193 | 2 of 599 |
| 20 dB quieter | 0.080 | 0.787 | 31 of 599 |

Two things to know:

- **Very quiet recordings lose score.** FLEURS is already a quiet corpus; 20 dB below it the
  model starts to miss sounds. The audio check catches this: at 14, 20, 26 and 34 dB quieter,
  1, 6, 19 and 22 of the 30 recordings moved by more than 0.05, and every one of them was
  flagged `too_quiet` (or `too_noisy`, `not_heard`). An app that honours
  `audio["retry_recommended"]` never shows those scores.
- **Padding moves a few recordings.** Adding half a second of silence changes most recordings by
  nothing, but one of 30 moved by 0.21. The speech model reads the whole clip at once, so every
  frame shifts a little. This is not fixed.

## Length (`bench/robustness/length.py`)

| Recording | Time to score | Peak memory |
|---|---:|---:|
| 10 s | 0.2 s | 1.1 GB |
| 60 s | 1.7 s | 2.9 GB |
| 180 s | 16.5 s | 6.8 GB |

Memory grows faster than the recording, so a recording over 120 s is now refused before the model
runs (`PRONUNCIADA_MAX_AUDIO_S` changes the limit). The longest recording in any benchmark set is
78 s. Peak memory includes loading the model and the text front-end.

## Not covered

- Other languages for the conditions table (English only).
- Real phone microphones, room echo, music or a second voice in the background.
- Recordings with speech in a different language from the prompt.
