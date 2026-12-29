"""Keep text tracks available without switching them on by default.

FFmpeg's MOV writer can enable the first stream of each type, even when
the stream's default disposition is explicitly zero. ISO 14496-12 places
that switch in bit zero of the track header. Change only that one flag for
the timed-text track. Never touch samples or any media offsets.
"""

from pathlib import Path


def boxes(f, start, end):
    i = start
    while i < end:
        f.seek(i)
        h = f.read(8)
        if len(h) != 8:
            raise ValueError("Incomplete MP4 atom")
        size = int.from_bytes(h[:4], "big")
        after = i + 8
        if size == 1:
            size = int.from_bytes(f.read(8), "big")
            after += 8
        elif size == 0:
            size = end - i
        if after > i + size or i + size > end:
            raise ValueError("Out-of-bounds MP4 atom")
        yield h[4:8], after, i + size
        i += size


def members(f, interval):
    return {key: (lo, hi) for key, lo, hi in boxes(f, *interval)}


def optional_text(path):
    p = Path(path)
    with p.open("r+b") as f:
        movie = members(f, (0, p.stat().st_size))[b"moov"]
        slots = []
        for key, a, b in boxes(f, *movie):
            if key != b"trak":
                continue
            track = members(f, (a, b))
            handler = members(f, track[b"mdia"])[b"hdlr"]
            f.seek(handler[0] + 8)
            if f.read(4) in (b"sbtl", b"text", b"subt"):
                slots.append(track[b"tkhd"][0] + 3)
        if len(slots) != 1:
            raise ValueError("Expected one caption track")
        f.seek(slots[0])
        flags = f.read(1)[0]
        if flags & 1:
            f.seek(slots[0])
            f.write(bytes([flags & 0xFE]))
