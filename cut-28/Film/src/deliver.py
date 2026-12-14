"""Encode the public MP4s from the native pictures and the two 48 kHz mixes."""

import argparse
import json
import os
import subprocess
from pathlib import Path

from cut_clock import FRAMES
from narrator import VOICE
from timecode import BUILD, PUBLISH
from tracks import optional_text

CREDIT = (
    "English excerpt from speechocean762 (Zhang et al., 2021), https://openslr.org/101/. "
    "Spanish, Japanese and Korean excerpts from Google FLEURS (Conneau et al., 2022), "
    "https://huggingface.co/datasets/google/fleurs. Via https://pronunciada.dev/samples/. "
    "Trimmed, resampled, equalized, noise-reduced and mixed under CC BY 4.0, "
    "https://creativecommons.org/licenses/by/4.0/. "
    "The separate reference word uses Google Gemini 3.8 Flash TTS, Achird. Original music and sound design for Moglearn. "
    "Accuracy data from https://pronunciada.dev/benchmarks/. The 119–0 result counts differences at "
    "p < 0.05 in 163 comparisons. PyPI download figures include mirrors."
)

FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y"]


def run(*args):
    print("Encoding", args[-1], flush=True)
    subprocess.run([*FF, *[str(i) for i in args]], check=True)


def image_size(p):
    return json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,nb_frames,r_frame_rate",
                "-of",
                "json",
                str(p),
            ]
        )
    )["streams"][0]


def video_opts(width, height, preset="medium"):
    vf = f"zscale=w={width}:h={height}:filter=spline36,format=yuv420p,setsar=1"
    if os.environ.get("FILM_SCALER") == "scale" or " zscale " not in subprocess.check_output(
        ["ffmpeg", "-hide_banner", "-filters"], text=True
    ):
        vf = f"scale={width}:{height}:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1"
    vf += ",setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    return [
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-filter_threads",
        "2",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-threads",
        os.environ.get("FILM_THREADS", "5"),
        "-pix_fmt",
        "yuv420p",
        "-preset",
        preset,
        "-tune",
        "animation",
        "-x264-params",
        "ref=4:colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-g",
        "180",
        "-color_range",
        "tv",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-colorspace",
        "bt709",
    ]


def check(name, expected):
    v = image_size(name)
    assert (v["width"], v["height"]) == expected
    assert v["r_frame_rate"] == "60/1" and int(v["nb_frames"]) == FRAMES


def down(src, out, w, h, crf=14.5, preset="slow"):
    run("-threads", 2, "-i", src, *video_opts(w, h, preset), "-crf", crf, out)
    check(out, (w, h))


def within_budget(src, out, w=1920, h=1080, kbps=986):
    # Keep the whole video below the 10 MB limit, including the sound.
    cmd = [
        "-threads",
        os.environ.get("FILM_THREADS", "5"),
        "-i",
        src,
        *video_opts(w, h, "slow"),
        "-b:v",
        str(kbps) + "k",
        "-passlogfile",
        str(out.with_suffix(".pass")),
    ]
    run(*cmd, "-pass", 1, "-f", "null", os.devnull)
    run(*cmd, "-pass", 2, out)
    check(out, (w, h))


def mux(pic, dest, version, voice=True, abr=288, cc=True, folder=BUILD, narrator=VOICE):
    take = "narrated" if voice else "master"
    prefix = ["-i", pic, "-i", folder / (take + ".wav")]
    streams = [
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        str(abr) + "k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-metadata:s:a:0",
        "language=eng",
        "-metadata:s:a:0",
        "handler_name=" + ("Narrated mix" if voice else "Music and recordings"),
    ]
    if cc:
        name = "Pronunciada" + ("" if voice else "-Music") + ".srt"
        prefix += ["-i", dest.parent / name]
        streams += [
            "-map",
            "2:s:0",
            "-c:s",
            "mov_text",
            "-disposition:s:0",
            "0",
            "-metadata:s:s:0",
            "language=eng",
            "-metadata:s:s:0",
            "handler_name=English CC",
        ]
    credit = CREDIT + (f" Narration by Google Gemini 3.8 Flash TTS, {narrator}." if voice else "")
    run(
        *prefix,
        *streams,
        "-metadata",
        "title=Pronunciada | One Missing L | " + version,
        "-metadata",
        "artist=Moglearn",
        "-metadata",
        "comment=" + credit,
        "-metadata",
        "album=Pronunciada | Cut 28",
        "-movflags",
        "+faststart",
        dest,
    )
    if cc:
        optional_text(dest)


def deliver(action, source=BUILD, dest=PUBLISH, tracks=None, reuse=None):
    dest.mkdir(exist_ok=True, parents=True)
    tracks = Path(tracks or source)

    def output(suffix=""):
        return dest / ("Pronunciada" + suffix + ".mp4")

    if reuse is not None:
        if reuse.resolve() == dest.resolve():
            raise ValueError("Use a separate output folder for a new voice mix")
        config = {
            "uhd": ("-4K", (3840, 2160), "4K", 288, True),
            "hd": ("", (1920, 1080), "HD", 288, True),
            "github": ("-GitHub", (1920, 1080), "GitHub", 168, False),
            "social": ("-LinkedIn", (1080, 1350), "LinkedIn", 224, False),
        }
        suffix, size, title, bitrate, captions = config[action]
        target = output(suffix)
        pic = reuse / target.name
        check(pic, size)
        mux(pic, target, title, abr=bitrate, cc=captions, folder=tracks)
        if action == "github":
            assert target.stat().st_size < 10_000_000
        if action == "hd":
            mux(pic, output("-Music"), "Music edition", voice=False, folder=tracks)
        return
    if action == "uhd":
        pic = source / "uhd.mp4"
        check(pic, (3840, 2160))
        mux(pic, output("-4K"), "4K", folder=tracks)
    if action == "hd":
        pic = source / "hd.mp4"
        down(source / "uhd.mp4", pic, 1920, 1080)
        mux(pic, output(), "HD", folder=tracks)
        mux(pic, output("-Music"), "Music edition", voice=False, folder=tracks)
    if action == "social":
        pic = source / "portrait.mp4"
        down(source / "feedhi.mp4", pic, 1080, 1350)
        mux(pic, output("-LinkedIn"), "LinkedIn", abr=224, cc=False, folder=tracks)
    if action == "github":
        pic = source / "github.mp4"
        within_budget(source / "hd.mp4", pic)
        target = output("-GitHub")
        mux(pic, target, "GitHub", abr=168, cc=False, folder=tracks)
        assert target.stat().st_size < 10_000_000
    if action == "proof":
        mux(
            source / "proof.mp4",
            source / "Proof-66.mp4",
            "Review",
            abr=192,
            cc=False,
            folder=tracks,
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="+", choices=["uhd", "hd", "social", "github", "proof"])
    ap.add_argument("--audio", default=BUILD, type=Path)
    ap.add_argument(
        "--reuse", type=Path, help="Reuse an existing release as the picture source for a new mix."
    )
    options = ap.parse_args()
    for action in options.targets:
        deliver(action, tracks=options.audio, reuse=options.reuse)
