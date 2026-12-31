"""Fader rides shared by the stereo master and the four edit stems."""

import numpy as np
from cut_clock import SECONDS
from synthesis import clock

# Preserve the three measured loudness gains from the approved Cut 27 mix.
# Local peak reduction can still follow the replacement voice without
# changing the level of unrelated scenes. Set to None to remeasure a new mix.
NARRATION_GAINS = (0.9793895036395829, 1.0239294049608967, 1.0024142637931805)


def slow_curve(beats, points):
    """Cosine ramps through the written dynamics, with flat ends."""
    edges, heights = (np.asarray(z) for z in zip(*points))
    u = np.interp(beats, edges, np.arange(len(edges)))
    k = np.minimum(u.astype(int), len(edges) - 2)
    return (heights[k] + (heights[k + 1] - heights[k]) * (0.5 - 0.5 * np.cos(np.pi * (u - k))))[
        :, None
    ]


def score_gain():
    # A single fader move across each listening test. No word-by-word pumping.
    return slow_curve(
        clock(SECONDS) * 2,
        [
            (0, 0.99),
            (3.0, 0.98),
            (5.7, 0.64),
            (10.0, 0.69),
            (11.9, 0.60),
            (13.0, 0.60),
            (16.7, 0.99),
            (25.4, 1),
            (28.0, 0.77),
            (35.7, 0.76),
            (38.6, 0.98),
            (48, 1.02),
            (58.8, 0.96),
            (65.4, 0.92),
            (72.4, 0.936),
            (77, 0.935),
            (81.8, 1.02),
            (85.6, 1.06),
            (90, 1.01),
            (95.5, 0.97),
            (111.9, 1),
            (114.45, 0.9),
            (117.3, 0.54),
            (119.0, 0.54),
            (122.3, 0.99),
            (128.0, 1.02),
            (129, 0.985),
            (132, 0),
        ],
    )


def mix_layers(music, fx, recordings, narration):
    # Leave a constant pocket for the voice. Open gently at the two ends of
    # the narrative so the sonic signature can speak without a volume step.
    bed = slow_curve(
        clock(SECONDS),
        [
            (0, 0.551),
            (1.68, 0.56),
            (2.60, 0.542),
            (6.25, 0.54),
            (8.95, 0.523),
            (14.15, 0.522),
            (18.20, 0.53),
            (22.0, 0.527),
            (40.8, 0.538),
            (45.96, 0.52),
            (55.7, 0.54),
            (58.25, 0.521),
            (60.62, 0.577),
            (61.72, 0.54),
            (63.24, 0.54),
            (64.42, 0.728),
            (66, 0.728),
        ],
    )
    return [
        narration * 2 * 1.055,
        recordings * 2 * 0.927,
        music * bed,
        fx * 0.542,
    ]
