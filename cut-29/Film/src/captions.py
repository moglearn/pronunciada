"""Closed captions for both soundtracks. Cue times in seconds, not beats."""

from cut_clock import SECONDS, seconds_for
from narrator import narration_captions
from timecode import EN, PUBLISH, en_on, ref_on, replay, voices


def tracks(narrated):
    t = [
        (seconds_for(en_on), 5.34, EN),
        (seconds_for(replay) - 0.345, 6.595 if narrated else 7.46, "[Replay] “Foat.”"),
        (seconds_for(ref_on), 60.173, "[Second voice] Float."),
        (64.0, 65.91, "[Three notes fade]"),
    ]
    for b, key, _, __, label, language in voices:
        if key == "ja":
            label = label.replace(" ", "")
        t.append(
            (
                seconds_for(b) - 0.07,
                seconds_for(b) + (1.293 if key == "es" else 1.135),
                "[" + language + "] " + label,
            )
        )
    if narrated:
        t.append((1.865, 2.726, "[Double-click]"))
        t.extend(narration_captions)
    else:
        t.extend(
            [
                (0.04, 1.955, "[Bright keys over a bass pulse]"),
                (2.015, 2.835, "[Double-click]"),
                (8.52, 10.13, "[Soft percussion builds]"),
                (21.305, 22.365, "[Switch clicks]"),
                (24.36, 26.05, "[Two soft chimes]"),
                (39.23, 41.43, "[A rising melody]"),
                (41.901, 44.03, "[Bass and bright keys]"),
                (46.347, 48.95, "[Keyboard taps]"),
                (57.12, 58.52, "[Music softens]"),
                (60.44, 63.68, "[Piano and soft percussion]"),
            ]
        )
    t.sort()
    last = -1
    for a, b, k in t:
        assert last < a < b <= SECONDS, (last, a, b, k)
        assert max(map(len, k.split("\n"))) <= 39 and k.count("\n") < 2
        assert len(k) / (b - a) <= 19.2, (k, len(k) / (b - a))
        last = b
    return t


def fmt(t, web=False):
    ms = round(t * 1000)
    hh, s = divmod(ms, 3600000)
    mm, s = divmod(s, 60000)
    sec, sub = divmod(s, 1000)
    return f"{hh:02}:{mm:02}:{sec:02}" + ("." if web else ",") + f"{sub:03}"


def output(narrated=True, web=False):
    out = "WEBVTT\n\n" if web else ""
    for i, (a, b, k) in enumerate(tracks(narrated), 1):
        out += f"{i}\n{fmt(a, web)} --> {fmt(b, web)}\n{k}\n\n"
    return out


def write(out=PUBLISH):
    out.mkdir(exist_ok=True, parents=True)
    for main in (True, False):
        name = "Pronunciada" + ("" if main else "-Music")
        (out / (name + ".srt")).write_text(output(main), encoding="utf-8")
        (out / (name + ".vtt")).write_text(output(main, web=True), encoding="utf-8")
        print(name, len(tracks(main)), "caption cues")


if __name__ == "__main__":
    write()
