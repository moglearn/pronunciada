"""Draw a single replacement scene straight into a 4:4:4 edit file.

The chapter, in and out frames, and record timecode all come from the
same scene list used by the XML and OTIO timelines. Leave sound in place.
"""

import argparse
import subprocess
import sys
from pathlib import Path

import cv2
from press import FEED, FULL
from render import hold_key, recorded
from timecode import BUILD

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from timeline import FPS, LAST, TITLE, slices, stamp


def draw(chapter, vertical, large, dest, handle=0):
    cuts = list(slices())
    if chapter:
        a, b, name, _ = cuts[chapter - 1]
        a = max(0, a - handle)
        b = min(LAST, b + handle)
    else:
        a, b, name = 0, LAST, TITLE
    d = FEED if vertical else FULL
    w, h = (d.w * 2, d.h * 2) if large else (d.w, d.h)
    if dest is None:
        extra = f"-{handle}f" if handle else ""
        dest = BUILD / "Shots" / f"Cut28-{chapter:02d}-{w}x{h}{extra}.mov"
    dest.parent.mkdir(parents=True, exist_ok=True)
    print(f"{name} • {stamp(a)} to {stamp(b)} • {b - a} frames", flush=True)
    opts = "scale=out_color_matrix=bt709:in_range=full:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_inp+full_chroma_int"
    opts += ",format=yuv444p10le,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    args = [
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
        f"{w}x{h}",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
        "-filter_threads",
        "2",
        "-vf",
        opts,
        "-an",
        "-c:v",
        "prores_ks",
        "-threads",
        "2",
        "-profile:v",
        "4",
        "-alpha_bits",
        "0",
        "-pix_fmt",
        "yuv444p10le",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
        "-metadata",
        "title=" + name,
        "-timecode",
        stamp(a),
        str(dest),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as p:
        previous = None
        for n in range(a, b):
            key = hold_key(n / 30)
            if key is None or key != previous:
                im = recorded(n, d, 2, FPS, 2)
                if not large:
                    im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
                previous = key
            p.stdin.write(memoryview(im))
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("ProRes encode failed")
    print("Picture only", dest)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter", type=int, choices=range(len(list(slices())) + 1), default=15)
    ap.add_argument("--feed", action="store_true")
    ap.add_argument("--large", action="store_true")
    ap.add_argument("--handles", type=int, default=0)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.handles < 0:
        ap.error("Handles must be nonnegative.")
    draw(args.chapter, args.feed, args.large, args.out, args.handles)
