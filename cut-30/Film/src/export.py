"""Draw at the selected resolution. Example: python src/export.py wide"""

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

from cut_clock import SECONDS
from press import FEED, FULL
from render import hold_key, recorded
from timecode import BEAT, BUILD

profiles = {
    "proof": (FULL, 0.50, 18, "veryfast", 0),
    "squareproof": (FEED, 0.6, 17, "veryfast", 0),
    "feedhi": (FEED, 2, 15, "medium", 2),
    "feed": (FEED, 1, 15, "medium", 1),
    "wide": (FULL, 1, 15, "medium", 1),
    "uhd": (FULL, 2, 15, "medium", 2),
}


def main():
    ag = argparse.ArgumentParser()
    ag.add_argument("layout", choices=profiles)
    ag.add_argument("--quality", type=int, default=None)
    ag.add_argument("--start", type=float, default=0, help="time in seconds")
    ag.add_argument("--end", type=float, default=SECONDS)
    ag.add_argument("--fps", type=int, default=60)
    ag.add_argument("--crf", type=float)
    ag.add_argument("--preset")
    ag.add_argument("--out", type=Path)
    x = ag.parse_args()
    d, q, quant, preset, qual = profiles[x.layout]
    if x.quality is not None:
        qual = x.quality
    path = x.out or BUILD / (x.layout + ".mp4")
    path.parent.mkdir(parents=True, exist_ok=True)
    fps = x.fps
    W, H = round(d.w * q), round(d.h * q)
    a, n = round(x.start * fps), round(x.end * fps)
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        f"{W}x{H}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-filter_threads",
        "2",
        "-vf",
        "scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=bicubic+accurate_rnd,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709",
        "-c:v",
        "libx264",
        "-threads",
        os.environ.get("FILM_THREADS", "4"),
        "-crf",
        str(x.crf or quant),
        "-preset",
        x.preset or preset,
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-x264-params",
        "ref=4:colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-g",
        str(3 * fps),
        "-tune",
        "animation",
        "-an",
        str(path),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t = time.monotonic()
    key = None
    for i in range(a, n):
        k = hold_key(i / (fps * BEAT))
        if k is None or k != key:
            out = recorded(i, d, q, fps, qual)
            key = k
        p.stdin.write(memoryview(out))
        if i % 300 == 0:
            print(x.layout, i, "/", n, "%.1fs" % (time.monotonic() - t), flush=True)
    p.stdin.close()
    if p.wait() != 0:
        sys.exit(1)
    print(
        "Complete", path, round(time.monotonic() - t, 2), round(path.stat().st_size / 1e6, 2), "MB"
    )


if __name__ == "__main__":
    main()
