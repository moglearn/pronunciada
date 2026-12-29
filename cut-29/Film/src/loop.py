"""A mute, continuously looping excerpt for a README. One palette for all frames."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
from draw import crop, cross, mix, mono, ss
from listener import opening
from press import BLUE, FULL, INK, MUTED, image_frame, lockup, squeeze
from timecode import PUBLISH

FPS = 25
SECONDS = 10
W, H = 960, 540


def loop(c, d, t):
    # A strong poster frame for clients where autoplay has been disabled.
    if t < 6.3:
        opening(c, d, min(19.94, 10.15 + 2 * max(0, t - 0.84)))
        return
    if t >= 7.83:
        opening(c, d, min(10.15, 5.88 + 2 * (t - 7.83)))
        return
    # Carry the last frame's full-size wordmark into the file header.
    k = squeeze(t, 6.32, 7.38, 2)
    if t > 6.92:
        p = squeeze(t, 6.92, 7.82, 1.98)
        crop(c, 0, 190, d.w * p, d.h - 190)
        opening(c, d, 5.88)
        c.restore()
    lockup(
        c,
        mix(d.cx, 257.5, k),
        mix(d.cy, 112, k) - 63 * k * (1 - k),
        mix(834, 275, k),
        1,
        blue=cross(BLUE, INK, k),
    )
    mono(c, "float.wav", d.w - 120, 112, 32, MUTED, ss(t, 7.38, 7.78), 1, -0.034)


def render(t):
    raw = image_frame(lambda c, d: loop(c, d, t), FULL, 1)
    return cv2.resize(raw, (W, H), interpolation=cv2.INTER_AREA)


def write(target=PUBLISH):
    target.mkdir(exist_ok=True, parents=True)
    path = target / "Pronunciada-preview.gif"
    with TemporaryDirectory() as tmp:
        temp = Path(tmp)
        base = [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-filter_threads",
            "1",
            "-filter_complex_threads",
            "1",
        ]
        cmd = base + [
            "-f",
            "rawvideo",
            "-s",
            f"{W}x{H}",
            "-pix_fmt",
            "rgba",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-c:v",
            "ffv1",
            "-threads",
            "2",
            "-pix_fmt",
            "bgra",
            str(temp / "source.mkv"),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            frame = None
            for i in range(SECONDS * FPS):
                t = i / FPS
                if frame is None or t > 0.84:
                    frame = render(t)
                proc.stdin.write(memoryview(frame))
            proc.stdin.close()
            if proc.wait():
                raise RuntimeError("Failed to render the preview.")
        cmd = base + ["-threads", "2", "-i", str(temp / "source.mkv")]
        palette = str(temp / "palette.png")
        subprocess.run(
            cmd
            + [
                "-vf",
                "palettegen=stats_mode=full:max_colors=256",
                "-frames:v",
                "1",
                "-threads",
                "1",
                palette,
            ],
            check=True,
        )
        subprocess.run(
            cmd
            + [
                "-i",
                palette,
                "-lavfi",
                "paletteuse=dither=none:diff_mode=rectangle",
                "-loop",
                "0",
                str(path),
            ],
            check=True,
        )
    print(path, path.stat().st_size, "bytes")


if __name__ == "__main__":
    write()
