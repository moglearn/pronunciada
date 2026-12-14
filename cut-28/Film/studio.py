"""Build the film from this directory. Does not alter a shipped master."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable


def run(script, *args):
    subprocess.run([PY, str(ROOT / script), *map(str, args)], check=True)


def render_frame(seconds, feed, folder):
    sys.path.insert(0, str(ROOT / "src"))
    from cut_clock import SECONDS, design

    if not 0 <= seconds < SECONDS:
        raise ValueError(f"Choose a frame in the first {SECONDS} seconds.")
    from PIL import Image
    from press import FEED, FULL
    from render import frame
    from timecode import BEAT

    fmt = FEED if feed else FULL
    dest = folder / (f"Frame-{seconds:06.3f}-" + ("feed" if feed else "wide") + ".png")
    Image.fromarray(frame(design(seconds / BEAT), fmt, 2)).convert("RGB").save(dest)
    print(dest)


def edit(b, p):
    if not (p / "Pronunciada.mp4").is_file():
        raise SystemExit("Run the wide build before the edit export.")
    run("src/session.py")
    f = b / "Edit"
    f.mkdir(parents=True, exist_ok=True)
    for name in ("Narration", "Recordings", "Music", "Sound-design"):
        shutil.copyfile(b / "Tracks" / (name + ".wav"), f / (name + ".wav"))
    for name in ("Pronunciada.mp4", "Pronunciada.srt"):
        shutil.copyfile(p / name, f / name)
    run("src/cues.py")
    voice_dir = Path("assets/voice") / os.environ["FILM_VOICE"]
    shutil.copytree(ROOT / voice_dir, f / voice_dir, dirs_exist_ok=True)
    shutil.copyfile(b / "narrated.wav", f / "Pronunciada-Mix.wav")
    shutil.copyfile(b / "Voiceover.csv", f / "Voiceover.csv")
    shutil.copyfile(ROOT / "tools/timeline.py", f / "Relink.py")
    shutil.copyfile(ROOT / "src/cut_clock.py", f / "cut_clock.py")
    run("tools/timeline.py", "--folder", f)
    print("Edit folder", f)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "task",
        choices=[
            "frame",
            "proof",
            "audio",
            "remix",
            "art",
            "loop",
            "wide",
            "feed",
            "edit",
            "all",
            "check",
        ],
    )
    parser.add_argument("--at", type=float, default=4.96, help="time in seconds for a single frame")
    parser.add_argument(
        "--feed", action="store_true", help="use the vertical layout for a single frame"
    )
    parser.add_argument(
        "--voice",
        choices=("Charon",),
        default="Charon",
        help="pick an included narration",
    )
    parser.add_argument(
        "--reuse",
        type=Path,
        help="copy the picture streams from an existing release for wide, feed or all",
    )
    parser.add_argument("--build", type=Path, help="scratch and delivery directory")
    job = parser.parse_args()
    default = ROOT / "build"
    b = (job.build or default).resolve()
    reuse = job.reuse.resolve() if job.reuse else None
    if reuse and job.task not in ("all", "wide", "feed"):
        parser.error("--reuse applies to wide, feed and all")
    if reuse and (b / "Release").resolve() == reuse:
        parser.error("Select a different --build folder from the original release")
    p = b / "Release"
    p.mkdir(exist_ok=True, parents=True)
    os.chdir(ROOT)
    os.environ.update(
        FILM_VOICE=job.voice,
        FILM_BUILD=str(b),
        FILM_OUTPUT=str(p),
        PYTHONDONTWRITEBYTECODE="1",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
    )
    t = job.task
    if t == "frame":
        return render_frame(job.at, job.feed, b)
    if t == "check":
        return run("tools/verify.py", p)
    if t in ("art", "all", "wide", "feed"):
        run("src/evidence.py")
        run("src/captions.py")
        run("src/posters.py")
    if t in ("audio", "all", "remix", "proof", "wide", "feed"):
        run("src/cues.py")
        run("src/captions.py")
    if t in ("audio", "all", "proof", "wide", "feed"):
        run("src/master.py")
    if t == "remix":
        run("src/master.py", "--remix")
    if t in ("audio", "remix"):
        run("src/session.py")
    if t == "proof":
        run("src/export.py", "proof")
        run("src/deliver.py", "proof")
    if t in ("wide", "all"):
        if not reuse:
            run("src/export.py", "uhd")
        run("src/deliver.py", "uhd", "hd", "github", *(["--reuse", reuse] if reuse else []))
    if t in ("feed", "all"):
        if not reuse:
            run("src/export.py", "feedhi")
        run("src/deliver.py", "social", *(["--reuse", reuse] if reuse else []))
    if t in ("loop", "all"):
        run("src/loop.py")
    if t in ("edit", "all"):
        edit(b, p)
    if t == "all":
        run("tools/verify.py", p)
    print("Build folder", b)


if __name__ == "__main__":
    main()
