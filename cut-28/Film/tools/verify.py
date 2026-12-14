"""Offline delivery tests. Verify exports, frames, audio, subtitle timing and totals."""

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cut_clock import FRAMES, SECONDS

FILES = {
    "Pronunciada.mp4": (1920, 1080, True),
    "Pronunciada-Music.mp4": (1920, 1080, True),
    "Pronunciada-4K.mp4": (3840, 2160, True),
    "Pronunciada-LinkedIn.mp4": (1080, 1350, False),
    "Pronunciada-GitHub.mp4": (1920, 1080, False),
}


def data(path, *args):
    return json.loads(
        subprocess.check_output(["ffprobe", "-loglevel", "error", "-of", "json", *args, str(path)])
    )


def probe(path, spec):
    w, h, sub = spec
    info = data(path, "-show_streams", "-show_format")
    streams = info["streams"]
    v, a = streams[:2]
    assert len(streams) == 2 + int(sub)
    assert (v["width"], v["height"]) == (w, h)
    assert v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and v["profile"] == "High"
    assert v["field_order"] == "progressive"
    assert v["level"] <= (52 if w == 3840 else 42), v["level"]
    assert (
        int(v["nb_frames"]) == FRAMES
        and Fraction(v["r_frame_rate"]) == Fraction(v["avg_frame_rate"]) == 60
    )
    for k in ("color_primaries", "color_space", "color_transfer"):
        assert v[k] == "bt709", (k, v[k])
    assert v["color_range"] == "tv"
    assert all(
        float(x["start_time"]) == 0 and float(x["duration"]) == SECONDS
        for x in (v, a, info["format"])
    )
    assert a["codec_name"] == "aac" and a["channels"] == 2 and a["sample_rate"] == "48000"
    assert "CC BY 4.0" in info["format"]["tags"]["comment"]
    with path.open("rb") as f:
        header = f.read(1024 * 1024)
    assert 0 < header.index(b"moov") < header.index(b"mdat")
    packets = data(path, "-select_streams", "v:0", "-show_entries", "packet=pts,duration")[
        "packets"
    ]
    times = sorted(int(p["pts"]) for p in packets)
    delta = 1 / (60 * Fraction(v["time_base"]))
    assert len(times) == FRAMES and all(t == j * delta for j, t in enumerate(times))
    assert {int(p["duration"]) for p in packets} == {delta}
    cues = 0
    if sub:
        s = streams[2]
        assert s["codec_name"] == "mov_text" and s["tags"]["language"] == "eng"
        assert s["disposition"]["default"] == s["disposition"]["forced"] == 0
        cc = subprocess.check_output(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                str(path),
                "-map",
                "0:s:0",
                "-c:s",
                "srt",
                "-f",
                "srt",
                "-",
            ]
        )
        text = cc.decode("utf8").replace("\r", "")
        ref = "Pronunciada-Music.srt" if "Music" in path.name else "Pronunciada.srt"
        assert text.strip() == (path.parent / ref).read_text(encoding="utf-8").strip()
        cues = text.count("-->")
    if "GitHub" in path.name:
        assert path.stat().st_size < 10000000
    return {
        "width": w,
        "height": h,
        "fps": 60,
        "seconds": SECONDS,
        "frames": FRAMES,
        "bytes": path.stat().st_size,
        "h264_level": v["level"] / 10,
        "subtitle_cues": cues,
        "colour": "Rec. 709",
    }


def frames(path, w, h):
    """Decode every frame. Look for blank frames, flashes and flicker on the score."""
    x, y = (192, 108) if w > h else (128, 160)
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-xerror",
        "-threads",
        "2",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-filter_threads",
        "1",
        "-vf",
        f"scale={x}:{y}:flags=area",
        "-fps_mode",
        "passthrough",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "pipe:1",
    ]
    diffs = []
    contrast = []
    last = None
    holds = {}
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as p:
        while True:
            raw = p.stdout.read(x * y * 3)
            if not raw:
                break
            assert len(raw) == x * y * 3
            v = np.frombuffer(raw, np.uint8).astype("float32")
            diffs.append(float(np.mean(np.abs(v - last))) if last is not None else 0.0)
            contrast.append(float(v.std()))
            j = len(diffs) - 1
            for name, start, end in [("chart", 36.5, 40.5), ("score", 42.8, 45.15)]:
                if start * 60 <= j <= end * 60:
                    first, worst = holds.get(name, (v, 0.0))
                    holds[name] = first, max(worst, float(np.mean(np.abs(v - first))))
            last = v
        assert p.wait() == 0
    assert len(diffs) == FRAMES
    anomalies = [
        round(j / 60, 3)
        for j in range(2, FRAMES - 2)
        if diffs[j] > max(1.5, 4.1 * max(diffs[j - 2 : j] + diffs[j + 1 : j + 3]))
    ]
    assert min(contrast) > 1, "Possible blank frame at " + str(np.argmin(contrast))
    assert max(holds[n][1] for n in holds) < 1.0, [(k, s[1]) for k, s in holds.items()]
    return {
        "minimum_frame_standard_deviation": round(min(contrast), 3),
        "largest_average_pixel_drift_on_chart": round(holds["chart"][1], 4),
        "largest_average_pixel_drift_on_score": round(holds["score"][1], 4),
        "isolated_changes_for_review": anomalies,
    }


def listen(path):
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-nostats",
        "-xerror",
        "-i",
        str(path),
        "-map",
        "0:a:0",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    out = subprocess.run(cmd, capture_output=True, check=True, text=True).stderr
    i = float(re.findall(r"I:\s+([-0-9.]+) LUFS", out)[-1])
    peak = float(re.findall(r"Peak:\s+([-0-9.]+) dBFS", out)[-1])
    assert -15.6 <= i <= -14.4 and peak <= -1.0, (i, peak)
    return {"LUFS": i, "dBTP": peak}


def stream_hash(p, s):
    return (
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(p),
                "-map",
                f"0:{s}:0",
                "-c",
                "copy",
                "-f",
                "hash",
                "-hash",
                "sha256",
                "-",
            ]
        )
        .decode()
        .split("=")[-1]
        .strip()
    )


def evidence(folder):
    with (folder / "Metrics.csv").open(encoding="utf8") as f:
        r = list(csv.DictReader(f))
    assert len(r) == 163
    counts = Counter(t["significant_result_for_Pronunciada"] for t in r)
    assert counts == {"Win": 119, "No significant difference": 44}
    assert Counter(t["raw_leader"] for t in r) == {"Pronunciada": 153, "Opponent": 9, "Level": 1}
    return counts


def verify(folder, names, quick=False):
    reports = {}
    for name in names:
        p = folder / name
        print("Testing", p, flush=True)
        info = probe(p, FILES[name])
        info.update(listen(p))
        if not quick:
            info.update(frames(p, info["width"], info["height"]))
        reports[name] = info
        print(name, info, flush=True)
    if "Pronunciada.mp4" in names and "Pronunciada-Music.mp4" in names:
        assert stream_hash(folder / "Pronunciada.mp4", "v") == stream_hash(
            folder / "Pronunciada-Music.mp4", "v"
        )
    if "Pronunciada.mp4" in names and "Pronunciada-4K.mp4" in names:
        assert stream_hash(folder / "Pronunciada.mp4", "a") == stream_hash(
            folder / "Pronunciada-4K.mp4", "a"
        )
    if len(names) == len(FILES):
        print("Metric counts", dict(evidence(folder)), flush=True)
    return reports


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--only", nargs="+", choices=FILES)
    ap.add_argument("--quick", action="store_true", help="Skip full frame decode")
    ap.add_argument("--json", type=Path, help="Optional file to save results")
    args = ap.parse_args()
    out = verify(args.folder, args.only or list(FILES), args.quick)
    if args.json:
        args.json.write_text(json.dumps(out, indent=2) + "\n")
