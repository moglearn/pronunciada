"""Samples in wide integers, and stereo whose sides cancel, used to load as silence."""
import numpy as np

from pronunciada.audio import load_audio

X = (0.2 * np.sin(np.arange(8000) / 5) * 32767).astype(np.int16)


def test_wide_integers():
    for y in (X.tolist(), X.astype(np.int64), X.astype(np.int32), X.astype(np.int32) * 256, X.astype(np.int32) * 65536):
        assert np.abs(load_audio(np.asarray(y)) - X / 32768).max() < 1e-4


def test_cancelling_stereo():
    x = (X / 32768).astype(np.float32)
    assert np.allclose(load_audio(np.stack([x, -x], 1)), x)
    assert np.allclose(load_audio(np.stack([x, 0 * x], 1)), x / 2)
