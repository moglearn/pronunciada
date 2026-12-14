"""Create an editable 60 fps timeline from the full mix's four additive stems.

Only Python's standard library is needed for XML. With OpenTimelineIO and
otio-fcp-adapter installed, also check the XML and write an OTIO timeline.
Use this file from inside the Edit directory with --absolute for local URLs.
"""

import argparse
import csv
import itertools
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote

if not Path(__file__).with_name("cut_clock.py").is_file():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cut_clock import FPS, SECONDS, seconds_for
from cut_clock import FRAMES as LAST

TITLE = "Pronunciada • One Missing L • Cut 28"
STEMS = ["Narration", "Recordings", "Music", "Sound design"]
# Start beat and project source. The sound and movement continue across edits.
SCENES = [
    (0, "Can you hear what’s missing?", "listener.py"),
    (2.35, "The recording", "listener.py"),
    (5.72, "Word scores", "listener.py"),
    (10.28, "The missing L", "listener.py"),
    (17.28, "The gap becomes the mark", "listener.py"),
    (19.96, "Pronunciada", "product.py"),
    (25.15, "Spanish", "product.py"),
    (28.71, "Japanese", "product.py"),
    (31.71, "Korean", "product.py"),
    (34.5, "52 MB in ten languages", "product.py"),
    (39.02, "Airplane mode", "product.py"),
    (45.23, "Phone and laptop speed", "product.py"),
    (53.95, "The matchup", "competition.py"),
    (61.30, "163 comparisons", "competition.py"),
    (73.64, "119–0", "competition.py"),
    (83.41, "Install", "release.py"),
    (89.59, "PyPI downloads", "release.py"),
    (95.64, "Three apps", "release.py"),
    (102.23, "The L returns", "release.py"),
    (107.89, "Moglearn and source link", "release.py"),
]


def stamp(frame):
    s, f = divmod(int(frame), FPS)
    return f"00:{s // 60:02}:{s % 60:02}:{f:02}"


def child(parent, tag, value=None, **attrs):
    e = ET.SubElement(parent, tag, attrib=attrs)
    if value is not None:
        e.text = str(value)
    return e


def rate(parent):
    node = child(parent, "rate")
    child(node, "timebase", FPS)
    child(node, "ntsc", "FALSE")


def timecode(parent):
    t = child(parent, "timecode")
    rate(t)
    child(t, "string", stamp(0))
    child(t, "frame", 0)
    child(t, "displayformat", "NDF")


def format_details(parent, audio):
    s = child(parent, "samplecharacteristics")
    if audio:
        child(s, "depth", 24)
        child(s, "samplerate", 48000)
    else:
        rate(s)
        child(s, "width", 1920)
        child(s, "height", 1080)
        child(s, "anamorphic", "FALSE")
        child(s, "pixelaspectratio", "square")
        child(s, "fielddominance", "none")
        child(s, "colordepth", 24)


def slices():
    points = [int(seconds_for(b) * FPS + 0.5) for b, n, m in SCENES] + [LAST]
    for i, (_, name, code) in enumerate(SCENES):
        yield points[i], points[i + 1], name, code


def timeline(folder, absolute=False):
    xml = ET.Element("xmeml", version="5")
    seq = child(xml, "sequence", id="sequence-1")
    child(seq, "name", TITLE)
    child(seq, "duration", LAST)
    rate(seq)
    timecode(seq)
    media = child(seq, "media")
    v = child(media, "video")
    format_details(child(v, "format"), False)
    track = child(v, "track", **{"MZ.TrackName": "Picture"})
    child(track, "name", "Picture")
    child(track, "enabled", "TRUE")
    child(track, "locked", "FALSE")
    counter = 0
    file_ids = {}

    def clip(track, path, a, b, name, audio=False):
        nonlocal counter
        counter += 1
        role = "audio" if audio else "video"
        src = quote(path.name) if not absolute else path.resolve().as_uri()
        attrs = {"premiereChannelType": "stereo"} if audio else {}
        item = child(track, "clipitem", id=f"clipitem-{counter}", **attrs)
        child(item, "name", name)
        child(item, "enabled", "TRUE")
        child(item, "duration", LAST)
        rate(item)
        for k, u in [("start", a), ("end", b), ("in", a), ("out", b)]:
            child(item, k, u)
        if src in file_ids:
            child(item, "file", id=file_ids[src])
        else:
            number = "file-" + str(len(file_ids) + 1)
            file_ids[src] = number
            f = child(item, "file", id=number)
            child(f, "name", path.name)
            child(f, "pathurl", src)
            rate(f)
            child(f, "duration", LAST)
            timecode(f)
            stream = child(child(f, "media"), role)
            format_details(stream, audio)
            if audio:
                child(stream, "channelcount", 2)
        source = child(item, "sourcetrack")
        child(source, "mediatype", role)
        child(source, "trackindex", 1)

    for a, b, name, module in slices():
        clip(track, folder / "Pronunciada.mp4", a, b, name)
        marker = child(seq, "marker")
        child(marker, "name", name)
        child(marker, "comment", "Film/src/" + module)
        child(marker, "in", a)
        child(marker, "out", -1)
    ad = child(media, "audio")
    child(ad, "numOutputChannels", 2)
    format_details(child(ad, "format"), True)
    # Break the two speech tracks between takes. Never mute or discard a tail.
    # Preserve the full master clock so users can extend an edit to either side.
    with (folder / "Voiceover.csv").open(encoding="utf-8") as cues:
        raw = list(csv.DictReader(cues))
    assert raw and [int(r["Cue"]) for r in raw] == list(range(1, len(raw) + 1))
    # Each cut is in a clean gap between the previous reverb tail and the next consonant.
    voice_cuts = [
        0,
        *[
            (float(a["End seconds"]) + float(b["Start seconds"])) * 0.5
            for a, b in itertools.pairwise(raw)
        ],
        SECONDS,
    ]
    boundaries = {
        "Narration": voice_cuts,
        "Recordings": [0, 5.55, 10, seconds_for(28.52), seconds_for(31.36), 36, SECONDS],
    }
    for label in STEMS:
        at = child(ad, "track", **{"MZ.TrackName": label, "premiereTrackType": "Stereo"})
        child(at, "name", label)
        child(at, "enabled", "TRUE")
        child(at, "locked", "FALSE")
        points = [round(s * FPS) for s in boundaries.get(label, [0, SECONDS])]
        for i, (a, b) in enumerate(itertools.pairwise(points)):
            nm = f"{label} {i + 1:02d}" if len(points) > 2 else label
            clip(at, folder / (label.replace(" ", "-") + ".wav"), a, b, nm, True)
    return xml


def build(folder, absolute=False):
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    name = "Pronunciada-local" if absolute else "Pronunciada"
    xml = timeline(folder, absolute)
    ET.indent(xml, space="  ")
    path = folder / (name + ".xml")
    path.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n'
        + ET.tostring(xml, encoding="unicode")
        + "\n",
        encoding="utf-8",
    )
    for channel in xml.findall("./sequence/media/*/track"):
        c = 0
        for clip in channel.findall("clipitem"):
            a, b, i, o = [int(clip.findtext(n)) for n in ("start", "end", "in", "out")]
            assert c == a == i and a < b == o
            c = b
        assert c == LAST
    print("XML edit exported to", path)
    with (folder / "Chapters.csv").open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "In at 60 fps",
                "Out (exclusive)",
                "First frame",
                "Frames",
                "Chapter",
                "Animation source",
            ]
        )
        for a, b, n, m in slices():
            out.writerow([stamp(a), stamp(b), a, b - a, n, "Film/src/" + m])
    try:
        import opentimelineio as otio
    except ImportError:
        return
    if "fcp_xml" not in otio.adapters.available_adapter_names():
        return
    cut = otio.adapters.read_from_file(str(path), adapter_name="fcp_xml")
    assert cut.duration().to_frames(FPS) == LAST
    assert len(cut.tracks) == 5 and len(cut.tracks.markers) == len(SCENES)
    for track, label in zip(cut.tracks, ["Picture", *STEMS], strict=True):
        assert track.duration().to_frames(FPS) == LAST
        track.name = label
        for clip in track:
            assert isinstance(clip, otio.schema.Clip)
            assert clip.range_in_parent().start_time == clip.source_range.start_time
    otio.adapters.write_to_file(cut, str(folder / (name + ".otio")))
    verify = otio.adapters.read_from_file(str(folder / (name + ".otio")))
    assert verify.is_equivalent_to(cut)
    print("XML and OTIO agree. 20 chapters, one video track and four stereo tracks.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument(
        "--absolute", action="store_true", help="Write a second XML using absolute media paths"
    )
    options = ap.parse_args()
    build(options.folder, options.absolute)
