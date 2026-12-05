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

## When the speaker does not simply read the prompt (`bench/robustness/behaviour.py`)

20 native FLEURS recordings per language. Each cell is the mean sentence probability; no case raised an error.

| What the speaker did | English | Spanish | Japanese | Mandarin |
|---|---:|---:|---:|---:|
| as read | 0.90 | 0.98 | 0.95 | 0.96 |
| said twice | 0.15 | 0.09 | 0.26 | 0.14 |
| first half only | 0.20 | 0.18 | 0.24 | 0.23 |
| second half only | 0.22 | 0.19 | 0.22 | 0.21 |
| restart | 0.42 | 0.41 | 0.72 | 0.50 |
| extra speech after | 0.39 | 0.29 | 0.29 | 0.36 |
| extra speech before | 0.42 | 0.33 | 0.30 | 0.39 |
| other sentence | 0.14 | 0.13 | 0.10 | 0.09 |
| other language | 0.07 | 0.11 | 0.08 | 0.07 |
| long pause inside | 0.82 | 0.98 | 0.92 | 0.92 |
| fast | 0.88 | 0.98 | 0.94 | 0.96 |
| slow | 0.85 | 0.98 | 0.92 | 0.95 |

- **Wrong content is rejected.** Half the sentence, a different sentence or a different language score
  0.07 to 0.24, and the missing words are reported as `missing_word` in every half-sentence clip.
- **Pauses and speed do not matter.** A 1.5 s pause in the middle, 25 % faster or 20 % slower move the
  mean by at most 0.08.
- **Extra speech lowers the sentence, not the words.** After a restart, a repeat or added words the
  sentence probability falls to 0.09 to 0.72 while 69 to 97 % of the words still pass. `coaching()`
  explains it with an `extra_speech` item in 75 to 100 % of the repeated or extended recordings
  (English and Mandarin), and in 40 to 50 % of the restarts. An app that wants to forgive a false
  start can use the word probabilities.
- **The 0 to 1 `total` score stays near 0.45 on wrong content.** It was trained on recordings in which
  the text was read. Use the probability, `completeness` or the omitted words to tell that the text
  was not read.

## Phones, codecs, rooms and background sound (`bench/robustness/channel.py`)

20 native recordings per language. Mean change of the sentence probability, and how many of the 20
moved by more than 0.1.

| Condition | English | moved | Mandarin | moved |
|---|---:|---:|---:|---:|
| phone band (8 kHz) | -0.04 | 2 | -0.01 | 0 |
| mp3 32 kbit/s | +0.00 | 0 | -0.00 | 0 |
| aac 32 kbit/s | -0.00 | 0 | -0.01 | 0 |
| opus 12 kbit/s | -0.00 | 0 | -0.01 | 0 |
| opus 6 kbit/s | -0.06 | 4 | -0.02 | 0 |
| clipped (x8) | +0.01 | 0 | -0.00 | 0 |
| fan noise, 15 dB | -0.01 | 0 | -0.02 | 0 |
| fan noise, 5 dB | -0.00 | 3 | -0.07 | 5 |
| second voice, 15 dB | -0.04 | 3 | -0.20 | 10 |
| second voice, 5 dB | -0.34 | 14 | -0.58 | 18 |
| tones, 10 dB | -0.01 | 0 | -0.01 | 0 |
| room echo, small room (RT60 0.4 s, direct 10 dB above) | +0.00 | 0 | -0.01 | 0 |
| room echo, living room (0.6 s, 5 dB) | -0.01 | 0 | -0.02 | 0 |
| room echo, hall (0.9 s, 0 dB) | -0.05 | 5 | -0.11 | 6 |
| room echo, far from the microphone (0.9 s, -10 dB) | -0.42 | 18 | -0.74 | 19 |

- **Safe:** MP3 and AAC at 32 kbit/s, Opus at 12 kbit/s, hard clipping, a fan at 15 dB, steady tones,
  and echo in a small room or a living room.
- **Small loss:** a telephone band (8 kHz), Opus at 6 kbit/s, a hall, a fan at 5 dB.
- **Scores collapse, and the audio check does not notice:** a speaker far from the microphone in an
  echoing room, and a second person talking nearly as loudly (5 dB below; in Mandarin already at
  15 dB below). Neither is detected today. Apps should ask for a phone held close and no one else
  talking.

## Not covered

- Recordings from real phone microphones in real rooms (the conditions above are simulated).
- Real music.
- The conditions tables in the other eight languages.
