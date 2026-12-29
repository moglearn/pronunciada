"""Map animation beats to the film clock. Audio and music always run at native speed."""

BEAT = 0.5
FPS = 60
# Start and end in drawing beats, followed by extra beats to spend on the shot.
# Cubic easing keeps velocity continuous through the title and the speed ribbon.
# All recordings, transitions, keystrokes and the final logo stay at unit speed.
EXTRA = (
    (21.38, 25.02, 2),  # product explanation
    (48.64, 52.88, 2),  # minute of speech
    (57.22, 61.18, 3),  # five providers
    (65.67, 73.30, 1),  # chart
    (87.86, 88.88, 1),  # command
    (92.61, 95.11, 2),  # downloads
    (98.84, 102.08, 1),  # apps
)
LEN = 120 + sum(extra for _, _, extra in EXTRA)
SECONDS = round(LEN * BEAT)
FRAMES = SECONDS * FPS


def at_beat(design):
    """Drawing beat -> film beat."""
    offset = 0
    for a, b, extra in EXTRA:
        if design <= a:
            break
        if design < b:
            x = (design - a) / (b - a)
            return design + offset + extra * x * x * (3 - 2 * x)
        offset += extra
    return design + offset


def seconds_for(design):
    return at_beat(design) * BEAT


def design(beat):
    """Film beat -> drawing beat. Invert only the short sections that gained time."""
    offset = 0
    for a, b, extra in EXTRA:
        if beat <= a + offset:
            break
        if beat < b + offset + extra:
            left, right = a, b
            for _ in range(40):
                mid = (left + right) / 2
                if at_beat(mid) < beat:
                    left = mid
                else:
                    right = mid
            return (left + right) / 2
        offset += extra
    return beat - offset
