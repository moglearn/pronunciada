"""Audio loading, resampling and Kaldi fbank features (lhotse-compatible, no torch)."""
from __future__ import annotations

import io
import os
from fractions import Fraction

import numpy as np

SAMPLE_RATE = 16000
NUM_MEL_BINS = 80
FRAME_SHIFT = 0.01          # fbank frame shift, seconds
FLOAT_PCM_PEAK = 4.0        # float samples above this are taken to be unscaled integer PCM
MIN_RATE, MAX_RATE = 1000, 768000


class AudioError(ValueError):
    """The audio could not be read, or is not something a score can be made from."""


def _downmix(wav: np.ndarray) -> np.ndarray:
    """[samples, channels] -> the mean of the channels, or the loudest one where the channels cancel
    out (one side wired or processed upside down)."""
    mean = wav.mean(axis=1)
    if wav.shape[1] < 2 or not len(wav):
        return mean
    own = np.nan_to_num(wav).var(axis=0, dtype=np.float64)
    if float(np.nan_to_num(mean).var(dtype=np.float64)) < 0.1 * own.max() / max(1, wav.shape[1] / 2) ** 2:
        return wav[:, int(own.argmax())]
    return mean


def _to_mono_float(wav: np.ndarray) -> np.ndarray:
    try:
        wav = np.asarray(wav)
    except Exception as e:                           # ragged nested lists and the like
        raise AudioError(f"audio samples are not a numeric array: {e}") from None
    if wav.dtype == object or not (np.issubdtype(wav.dtype, np.number) or wav.dtype == np.bool_):
        raise AudioError(f"audio samples must be numbers, got dtype {wav.dtype}")
    if np.issubdtype(wav.dtype, np.complexfloating):
        raise AudioError("audio samples must be real numbers, got complex")
    if np.issubdtype(wav.dtype, np.unsignedinteger):
        # unsigned PCM (8-bit WAV data) is centred on half the range, not on zero
        half = float(np.iinfo(wav.dtype).max // 2 + 1)
        wav = (wav.astype(np.float64) - half) / half
    elif np.issubdtype(wav.dtype, np.integer):
        full = float(np.iinfo(wav.dtype).max) + 1
        if full > 32768 and wav.size:   # 16- and 24-bit samples kept in wider integers (a Python list becomes 64-bit)
            peak = max(-float(wav.min()), float(wav.max()))
            full = next((f for f in (2.0**15, 2.0**23, 2.0**31) if peak <= f), full)
        wav = wav.astype(np.float32) / np.float32(full)
    if wav.ndim == 2:
        # soundfile gives [n, ch]; accept [ch, n] too when channels is the short side.
        wav = _downmix(wav if wav.shape[0] >= wav.shape[1] else wav.T)
    elif wav.ndim != 1:
        raise AudioError(f"expected 1-D or 2-D audio, got shape {wav.shape}")
    wav = wav.astype(np.float32, copy=False)
    if wav.size and not np.isfinite(wav).all():
        # a NaN or infinity in the buffer would turn every score into NaN
        wav = np.nan_to_num(wav, nan=0.0, posinf=1.0, neginf=-1.0)
    if wav.size:
        peak = float(np.abs(wav).max())
        if peak > FLOAT_PCM_PEAK:
            # far outside [-1, 1]: clipping would leave a square wave. Whole numbers are integer PCM
            # cast to float without dividing (int16, then int32); anything else is scaled to its peak
            whole = bool(np.all(wav == np.round(wav)))          # all of them: a recording may begin with zeros
            wav = wav / (32768.0 if whole and peak <= 32768.0 else
                         2147483648.0 if whole and peak <= 2147483648.0 else peak)
    return wav


def resample(wav: np.ndarray, sr_in: int, sr_out: int = SAMPLE_RATE) -> np.ndarray:
    if sr_in == sr_out:
        return wav.astype(np.float32, copy=False)
    from ciada._resample import resample_poly     # = scipy.signal.resample_poly, without importing scipy

    f = Fraction(int(sr_out), int(sr_in)).limit_denominator(10000)
    return resample_poly(wav.astype(np.float64), f.numerator, f.denominator).astype(np.float32)


_CONTAINERS = ((b"\x1aE\xdf\xa3", 0, "WebM/Matroska"), (b"ftyp", 4, "MP4/M4A"), (b"#!AMR", 0, "AMR"),
               (b"\xff\xf1", 0, "AAC"), (b"\xff\xf9", 0, "AAC"), (b"caff", 0, "CAF"))


def _rate(sr) -> int:
    try:
        ok = float(sr) == int(sr) and MIN_RATE <= int(sr) <= MAX_RATE
    except (TypeError, ValueError, OverflowError):
        ok = False
    if not ok:
        raise AudioError(f"sample rate must be a whole number of Hz between {MIN_RATE} and {MAX_RATE}, got {sr!r}")
    return int(sr)


def _limit(samples: int, rate: int, max_s: float | None) -> None:
    if max_s and samples > max_s * rate:
        raise AudioError(f"audio is {round(samples / rate, 1):g} s long; the limit is {max_s:g} s (memory grows quickly with "
                         "length). Score it in sentences, or set PRONUNCIADA_MAX_AUDIO_S")


def _finished(data: bytes) -> bytes | None:
    """A WAV whose recorder never went back to write the sizes (0 for the samples), with the sizes put in; None for any other."""
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        return None
    at = 12
    while at + 8 <= len(data):
        size = int.from_bytes(data[at + 4:at + 8], "little")
        if data[at:at + 4] == b"data":
            left = len(data) - at - 8
            if size or not left:
                return None
            return data[:4] + (len(data) - 8).to_bytes(4, "little") + data[8:at + 4] + left.to_bytes(4, "little") + data[at + 8:]
        at += 8 + size + size % 2
    return None


def _read_file(src, max_s: float | None = None):
    import soundfile as sf

    head = b""
    if isinstance(src, (bytes, bytearray, memoryview)):
        data = bytes(src)
        if not data:
            raise AudioError("audio is empty (0 bytes)")
        head, src = data[:16], io.BytesIO(data)
    elif isinstance(src, (str, os.PathLike)):
        src = os.fspath(src)
        if not os.path.exists(src):
            raise FileNotFoundError(f"audio file not found: {src}")
        if os.path.isdir(src):
            raise AudioError(f"audio path is a folder, not a file: {src}")
        with open(src, "rb") as f:
            if not os.path.isfile(src):                         # a pipe can be read only once
                return _read_file(f.read(), max_s)
            head = f.read(16)
        if not head:
            raise AudioError("audio is empty (0 bytes)")
    elif not hasattr(src, "read"):
        raise AudioError(
            f"audio must be a path, file bytes, a file object, a NumPy array or (array, sample_rate); got {type(src).__name__}")
    start = 0 if isinstance(src, (str, bytes)) or not hasattr(src, "tell") else src.tell()
    try:
        with sf.SoundFile(src) as f:
            if not f.frames and f.format == "WAV":
                if isinstance(src, str):
                    with open(src, "rb") as g:
                        whole = g.read()
                else:
                    src.seek(start)
                    whole = src.read()
                whole = _finished(whole) if isinstance(whole, bytes) else None
                if whole:
                    return _read_file(whole, max_s)
            _limit(f.frames, f.samplerate, max_s)               # before a small file that holds hours is unpacked
            return f.read(dtype="float32", always_2d=False), f.samplerate
    except AudioError:
        raise
    except Exception as e:
        kind = next((k for magic, at, k in _CONTAINERS if head[at:at + len(magic)] == magic), None)
        if kind:
            raise AudioError(
                f"{kind} audio is not supported (a browser's MediaRecorder produces it): send WAV, FLAC, "
                "Ogg or MP3, or decode it first and pass the samples as (array, sample_rate)") from None
        why = str(e).split(": ", 1)[-1] if "Error opening" in str(e) else str(e)
        raise AudioError(f"could not read the audio (WAV, FLAC, Ogg and MP3 are supported): {why}") from None


def load_audio(src, sr: int | None = None, *, max_s: float | None = None) -> np.ndarray:
    """Return float32 mono 16 kHz audio in [-1, 1].

    `src` may be a path, raw file bytes, a file object, a (array, sample_rate) tuple, or a bare
    array or list of samples (then `sr` gives its rate; default 16 kHz). Raises AudioError (a
    ValueError) for audio that cannot be read, FileNotFoundError for a missing path. A recording
    with no samples comes back empty and is scored as silence.
    max_s: refuse a recording longer than this many seconds, before all of it is in memory."""
    if src is None:
        raise AudioError("audio is None")
    if isinstance(src, tuple) and len(src) == 2 and np.ndim(src[1]) == 0 and np.ndim(src[0]) >= 1:
        wav, sr_in = src
        wav = _to_mono_float(wav)
    elif isinstance(src, tuple) and len(src) == 2 and np.ndim(src[0]) == 0 and np.ndim(src[1]) >= 1:
        raise AudioError("the audio tuple is (samples, sample_rate), not (sample_rate, samples)")
    elif isinstance(src, (np.ndarray, list, tuple)):
        wav, sr_in = _to_mono_float(src), (SAMPLE_RATE if sr is None else sr)
    else:
        wav, sr_in = _read_file(src, max_s)
        wav = _to_mono_float(wav)
    sr_in = _rate(sr_in)
    if wav.size == 0:                     # an empty take is scored (as silence), not refused
        return np.zeros(0, np.float32)
    _limit(len(wav), sr_in, max_s)
    wav = resample(wav, sr_in, SAMPLE_RATE)
    return np.clip(wav, -1.0, 1.0)


EDGE_FRAME = 320            # 20 ms: one output frame of the speech model (two fbank frames)
EDGE_TARGET_S = 0.3         # silence the speech model gets before and after the speech ...
EDGE_TRIGGER_S = 0.06       # ... on a side where the speech starts or ends closer than this to the edge
# German: every side with less than EDGE_TARGET_S of silence is topped up (not only tightly cut ones).
# FLEURS-de dev guards are unchanged by it (native acceptance, changed-word and stress detection);
# the setting was chosen after its effect on the LeaP German learner test had been seen
# (results/prereg_2026-11-28.md, amendment 1), so that test is not blind to it.
EDGE_TRIGGER_BY_LANG = {"de": EDGE_TARGET_S}
EDGE_REL_DB = 35.0          # "speech" = a 20 ms frame within this many dB of the loud frames ...
EDGE_NOISE_DB = 12.0        # ... and this many dB above the background noise


DIGITAL_SILENCE_DB = -90.0   # below this a frame holds zeros (padding, a muted start), not the sound of a room


def loud_level(db: np.ndarray) -> float:
    """The level of the loud frames: the 95th percentile, or, in a recording that is nearly all silence (one word and ten
    seconds of nothing), where that percentile is silence too, 2 dB under the tenth loudest frame (0.2 s)."""
    p95 = float(np.percentile(db, 95))
    if len(db) < 10:
        return p95
    gap = float(np.partition(db, -10)[-10]) - p95           # at most 6 dB in 2,250 recorded sentences
    return p95 + min(max((gap - 6.0) / 4.0, 0.0), 1.0) * (gap - 2.0)


def _floor(db: np.ndarray) -> float:
    """The background noise: the quietest 60 ms. Frames of zeros are not the room: where the rest of the recording has a
    steady background (0.2 s within 4 dB of its quietest 60 ms), that is the noise."""
    def quietest(v):
        return float((np.convolve(v, np.ones(3) / 3, mode="valid") if len(v) >= 3 else v).min())

    live = db[db > DIGITAL_SILENCE_DB]
    if 0 < len(live) < len(db):
        room = quietest(live)
        if int((np.abs(live - room) <= 4.0).sum()) >= 10:
            return room
    return quietest(db)


def speech_frames(wav: np.ndarray) -> tuple[int, int, int] | None:
    """(20 ms frames of non-speech before the speech, after it, whole frames in the clip), or None
    for an empty or digitally silent clip. A frame counts as speech when its energy is within
    EDGE_REL_DB of the loud frames (loud_level) and EDGE_NOISE_DB above the background noise (_floor)."""
    n = len(wav) // EDGE_FRAME
    if n == 0:
        return None
    x = wav[: n * EDGE_FRAME].astype(np.float64).reshape(n, EDGE_FRAME)
    x = x - x.mean(1, keepdims=True)
    db = 10.0 * np.log10((x * x).mean(1) + 1e-12)
    loud = loud_level(db)
    if loud < DIGITAL_SILENCE_DB:
        return None
    # (a clip with no quiet 60 ms at all is speech throughout: the cap keeps its frames as speech)
    idx = np.flatnonzero(db >= min(max(loud - EDGE_REL_DB, _floor(db) + EDGE_NOISE_DB), loud - 6.0))
    return int(idx[0]), int(n - 1 - idx[-1]), n


def edge_pad(wav: np.ndarray, target_s: float = EDGE_TARGET_S,
             trigger_s: float = EDGE_TRIGGER_S) -> tuple[int, int]:
    """Whole 20 ms frames of silence to add before and after `wav`: on a side where the speech
    starts or ends within EDGE_TRIGGER_S of the edge, enough to give the speech model `target_s` of
    non-speech there (issue #3: a clip trimmed to 20 ms before ついたち lost the start of つ; the
    same audio with 0.3 s of silence in front scores as native). Only tightly cut clips change:
    padding perturbs every frame of the model's output a little, so a clip with a normal margin
    is left exactly as it is. What counts as speech: speech_frames. Silent recordings get nothing."""
    want = int(round(target_s * SAMPLE_RATE / EDGE_FRAME))
    if want <= 0:
        return 0, 0
    sp = speech_frames(wav)
    if sp is None:
        return 0, 0
    lead, trail, _ = sp
    trig = int(round(trigger_s * SAMPLE_RATE / EDGE_FRAME))
    return (want - lead if lead < min(trig, want) else 0), (want - trail if trail < min(trig, want) else 0)


EDGE_ROOM_S = 0.2            # silence a tightly cut clip keeps at that edge for every stage after the speech model
# Somebody who stops halfway, or a recording that starts late: every sound of the text takes at least a moment in the alignment,
# so the sounds that are not in the recording were laid over the ones that are. Of a complete reading the speech model hears about
# as many symbols as the text has, whoever reads and however slowly (in 82 recordings of eight languages 0.79 at the least and 0.96 in the middle;
# with the last four words missing 0.8 in the middle). Where it hears less than PARTLY of them, the recording is heard again
# with room for the others on both sides: PARTLY_ROOM_S for each, between the two limits.
PARTLY, PARTLY_ROOM_S, PARTLY_LIMITS_S = 0.9, 0.08, (1.0, 10.0)


def room_for_unsaid(heard: int, wanted: int) -> int:
    """Samples of silence to add on either side when the speech model heard `heard` symbols of a text of `wanted`."""
    if not 0 < heard < PARTLY * wanted:
        return 0
    s = min(max(PARTLY_ROOM_S * (wanted - heard), PARTLY_LIMITS_S[0]), PARTLY_LIMITS_S[1])
    return int(round(s * SAMPLE_RATE / EDGE_FRAME)) * EDGE_FRAME


def edge_room(wav: np.ndarray) -> tuple[np.ndarray, float]:
    """`wav` with EDGE_ROOM_S of silence on each side where the speech starts or ends within
    EDGE_TRIGGER_S of the edge, and the seconds added in front. Other clips come back as they are.
    PRONUNCIADA_EDGE_ROOM (seconds, 0 = off) is for A/B runs."""
    from ._overrides import env_number

    room = env_number("PRONUNCIADA_EDGE_ROOM")
    n = int(round((EDGE_ROOM_S if room is None else max(0.0, room)) * SAMPLE_RATE / EDGE_FRAME))
    k, m = edge_pad(wav)
    k, m = n * bool(k), n * bool(m)
    if not (k or m):
        return wav, 0.0
    return (np.concatenate([np.zeros(k * EDGE_FRAME, np.float32), wav, np.zeros(m * EDGE_FRAME, np.float32)]),
            k * EDGE_FRAME / SAMPLE_RATE)


# Issue #10: on a lone short word the speech model, which is told nothing about the language, often
# does not hear a French nasal vowel as nasal (vingt heard as "va"); the same audio after a stretch
# of French speech scores as native. A clip whose speech is at most CARRIER_MAX_SPEECH_S long is
# heard by the model after each of the short native recordings in data/carrier/<lang>.npz (played
# at the clip's speech level, then CARRIER_GAP_S of silence); the carriers' frames are dropped from
# the model's output, so the clip keeps its own timeline, and the model's output is averaged over
# the carriers (one carrier alone helps or hurts depending on which one). Longer clips are not
# touched. PRONUNCIADA_CARRIER=0 turns it off. FLEURS fr validation, isolated words cut from
# sentences: natives below 0.6 nasal 23% -> 11%, others 18% -> 10%, wrong-word rejection kept.
CARRIER_LANGS = ("fr",)
# Languages whose carriers ship but are used only when PRONUNCIADA_CARRIER=1 is set: on isolated words
# cut from FLEURS validation they cut the share of correctly said words scored below 0.5 (English 20 % ->
# 9 %, German 16 -> 7, Spanish 9 -> 0, Italian 1 -> 0, Russian 8 -> 1, Japanese 16 -> 9, Mandarin 11 -> 1;
# 100 words each) without lowering the said-against-wrong AUC. Portuguese and Korean (2 % and 1 % without
# carriers) did not improve and have none. Opt-in because scores of short clips change, and the published
# benchmark figures were measured without them (results/shortword_carriers.md).
CARRIER_OPT_IN_LANGS = ("en", "de", "es", "it", "ru", "ja", "zh")
CARRIER_MAX_SPEECH_S = 1.2
CARRIER_GAP_S = 0.1
_CARRIERS: dict = {}


def carriers(lang: str, paths=None, opt_in: bool = False) -> list:
    """The carrier recordings for `lang` (float32, 16 kHz, each a whole number of EDGE_FRAMEs);
    [] when the language has none. `opt_in` also allows the languages of CARRIER_OPT_IN_LANGS.
    `paths` (.npy / .npz / audio files, joined by os.pathsep) replace the shipped ones; used for
    experiments."""
    key = (lang, paths, bool(opt_in))
    if key not in _CARRIERS:
        from pathlib import Path

        if paths is None:
            f = Path(__file__).parent / "data" / "carrier" / f"{lang}.npz"
            allowed = CARRIER_LANGS + (CARRIER_OPT_IN_LANGS if opt_in else ())
            files = [f] if lang in allowed and f.exists() else []
        else:
            files = [Path(p) for p in str(paths).split(os.pathsep) if p]
        out = []
        for f in files:
            if f.suffix == ".npz":
                with np.load(f) as z:
                    ws = [z[n] for n in sorted(z.files)]
            elif f.suffix == ".npy":
                ws = [np.load(f)]
            else:
                ws = [load_audio(os.fspath(f))]
            for w in ws:
                w = _to_mono_float(w)
                w = np.ascontiguousarray(w[: len(w) // EDGE_FRAME * EDGE_FRAME], np.float32)
                if len(w):
                    out.append(w)
        _CARRIERS[key] = out
    return _CARRIERS[key]


def vtln_warp(fb: np.ndarray, alpha: float) -> np.ndarray:
    """Vocal-tract-length warp in the log-mel domain (round 19 experiment, off by default):
    the value of bin m becomes the (linearly interpolated) value of the original spectrum at
    frequency f_m / alpha, so alpha < 1 moves formants DOWN by the factor alpha. Bins that would
    read above the top band keep the top band's value."""
    if alpha == 1.0:
        return fb
    lo, hi = 20.0, SAMPLE_RATE / 2 - 400.0

    def mel(f):
        return 1127.0 * np.log1p(np.asarray(f, np.float64) / 700.0)

    edges = np.linspace(mel(lo), mel(hi), NUM_MEL_BINS + 2)
    centres_mel = edges[1:-1]
    centres_hz = 700.0 * np.expm1(centres_mel / 1127.0)
    src = mel(np.clip(centres_hz / alpha, centres_hz[0], centres_hz[-1]))
    pos = np.interp(src, centres_mel, np.arange(NUM_MEL_BINS))
    i0 = np.floor(pos).astype(int)
    i1 = np.minimum(i0 + 1, NUM_MEL_BINS - 1)
    w = (pos - i0).astype(np.float32)
    return (fb[:, i0] * (1 - w) + fb[:, i1] * w).astype(np.float32)


def num_fbank_frames(num_samples: int) -> int:
    """Kaldi frame count with snip_edges=False."""
    return (int(num_samples) + 80) // 160


def fbank(wav: np.ndarray) -> np.ndarray:
    """80 log-mel bands [T, 80] float32, 20 to 7600 Hz, every 10 ms, of a [-1, 1] waveform: the input of
    Ciada's speech model, computed by Ciada."""
    from ciada.speech import fbank as bands

    wav = np.ascontiguousarray(wav, dtype=np.float32).reshape(-1)
    return bands(wav)[:num_fbank_frames(len(wav))]
