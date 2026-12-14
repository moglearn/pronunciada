"""Print the four final, time-aligned mix stems as 24-bit stereo PCM.

No additional normalization or mixer moves. The common master gain curve is
applied to each track, so the four files at unity reconstruct the main mix.
"""

import numpy as np
import pyloudnorm as pyln
import scipy.signal as si
import soundfile as sf
from balance import NARRATION_GAINS, mix_layers
from cut_clock import SECONDS
from scipy.ndimage import maximum_filter1d
from synthesis import S, clock, db, env, hp
from timecode import BUILD

layers = ["Narration", "Recordings", "Music", "Sound design"]


def render_tracks(out=None):
    if out is None:
        out = BUILD / "Tracks"
    out.mkdir(parents=True, exist_ok=True)
    cache = [
        sf.read(BUILD / (n + ".wav"), dtype="float32")[0]
        for n in ("Music", "Effects", "Voices", "Narrator")
    ]
    music, fx, sp, vo = cache
    times = clock(SECONDS)
    tracks = mix_layers(music, fx, sp, vo)
    gate = env(times, 0.006, 0.305)[:, None]
    x = hp((tracks[0] + tracks[1]) + tracks[2] + tracks[3], 26, 2) * gate
    gain = gate.copy()
    for k in range(3):
        if NARRATION_GAINS is not None:
            g = NARRATION_GAINS[k]
        else:
            g = db(-15.0 - pyln.Meter(S).integrated_loudness(x))
        x *= g
        v1 = maximum_filter1d(abs(x).max(axis=1), round(S * 0.022))
        v2 = si.sosfiltfilt(si.butter(1, 54, fs=S, output="sos"), v1)
        z = np.maximum(1.0, v2 / 0.768)[:, None]
        x = x / z
        gain *= g / z
    run = np.zeros_like(x)
    for label, pcm in zip(layers, tracks):
        v = hp(pcm, 26, 2) * gain
        assert abs(v).max() < 1.0
        p = out / (label.replace(" ", "-") + ".wav")
        sf.write(p, np.rint(v * 8388608) / 8388608, S, subtype="PCM_24")
        run += sf.read(p)[0]
    reference, sr = sf.read(BUILD / "narrated.wav")
    assert sr == S and reference.shape == (S * SECONDS, 2)
    peak = 20 * np.log10(abs(run - reference).max())
    print(
        "Four stems summed at unity, peak null difference from the 24-bit mix",
        round(peak, 2),
        "dBFS",
    )
    assert peak < -120.0


if __name__ == "__main__":
    render_tracks()
