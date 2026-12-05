"""Odd audio inputs get a clear error or a sane waveform, never a NaN score or a cryptic crash."""
import io

import numpy as np
import pytest
import soundfile as sf

from pronunciada.audio import AudioError, load_audio

SR = 16000
W = (np.sin(np.arange(SR) * 0.1) * 0.3).astype(np.float32)


def _peak(x):
    return float(np.abs(load_audio(x)).max())


def test_error_is_a_value_error():
    assert issubclass(AudioError, ValueError)


@pytest.mark.parametrize("bad", [None, {"a": 1}, 3.5, ["a", "b"], np.zeros((2, 3, 4)), b"", np.array([1 + 2j])])
def test_unusable_audio_raises_audio_error(bad):
    with pytest.raises(AudioError):
        load_audio(bad)


@pytest.mark.parametrize("sr", [0, -16000, None, "16k", float("nan"), 16000.5, 10 ** 9])
def test_bad_sample_rate(sr):
    with pytest.raises(AudioError, match="sample rate"):
        load_audio((W, sr))


def test_whole_float_sample_rate_is_fine():
    assert len(load_audio((W, 16000.0))) == SR


def test_list_of_samples():
    np.testing.assert_allclose(load_audio(W.tolist()), W, atol=1e-6)


def test_non_finite_samples_are_removed():
    x = W.copy()
    x[::100] = np.nan
    x[5::100] = np.inf
    x[7::100] = -np.inf
    out = load_audio(x)
    assert np.isfinite(out).all() and np.abs(out).max() <= 1.0


def test_unsigned_8_bit_is_centred():
    out = load_audio((W * 127 + 128).astype(np.uint8))
    assert abs(float(out.mean())) < 0.02 and 0.25 < float(np.abs(out).max()) < 0.35


def test_integer_pcm_left_in_floats_is_rescaled():
    assert _peak(np.round(W * 32767)) == pytest.approx(0.3, abs=0.01)
    assert _peak(np.round(W.astype(np.float64) * 2 ** 31)) == pytest.approx(0.3, abs=0.01)


def test_floats_far_out_of_range_are_scaled_not_squared_off():
    out = load_audio(W * 100)
    assert np.corrcoef(out, W)[0, 1] > 0.999


def test_mild_overshoot_is_clipped_as_before():
    np.testing.assert_array_equal(load_audio(W * 3), np.clip(W * 3, -1, 1))


def test_browser_container_bytes_name_the_format():
    with pytest.raises(AudioError, match="WebM"):
        load_audio(b"\x1aE\xdf\xa3" + b"x" * 900)
    with pytest.raises(AudioError, match="MP4"):
        load_audio(b"\x00\x00\x00\x18ftypmp42" + b"x" * 900)


def test_garbage_bytes_and_paths(tmp_path):
    with pytest.raises(AudioError, match="could not read"):
        load_audio(b"not audio" * 100)
    with pytest.raises(FileNotFoundError):
        load_audio(tmp_path / "missing.wav")
    with pytest.raises(AudioError, match="folder"):
        load_audio(tmp_path)


def test_no_samples_is_an_empty_take_not_an_error():
    b = io.BytesIO()
    sf.write(b, W, SR, format="WAV")
    for empty in (b.getvalue()[:44], np.zeros(0, np.float32), [], (np.zeros(0), 44100)):
        out = load_audio(empty)
        assert out.dtype == np.float32 and out.shape == (0,)


def test_file_object():
    b = io.BytesIO()
    sf.write(b, W, SR, format="WAV", subtype="FLOAT")
    b.seek(0)
    np.testing.assert_allclose(load_audio(b), W, atol=1e-6)
