"""Presentation of a SentenceResult: the machine-readable payload and the terminal report.

    from pronunciada.report import payload, render
    d = payload(result)                      # dict: the result fields
    print(render(result, color=False))       # compact human report (pronunciada check)

Nothing here changes a score: it only reads the result. Every optional field may be missing or None; the renderer never raises on a
result rebuilt with SentenceResult.from_dict.
"""
from __future__ import annotations

import os
import shutil
import unicodedata

# word / sound color bands (probability the word / sound is acceptable)
GOOD, OK = 0.8, 0.5
MAX_WORD_ROWS = 8

AUDIO_ISSUES = {
    "clipped": "the recording is clipped (too loud); move back from the microphone",
    "too_noisy": "there is a lot of background noise; try a quieter place",
    "too_quiet": "the recording is very quiet; move closer to the microphone",
    "too_short": "less speech than the text needs; was the whole sentence recorded?",
    "mostly_silence": "the recording is mostly silence",
    "not_heard": "none of the text's sounds was heard: noise or silence instead of speech",
}

_SGR = {"bold": "1", "dim": "2", "under": "4", "green": "32", "amber": "33", "red": "31",
        "magenta": "35", "cyan": "36"}


# ----------------------------------------------------------------------------- payload

def payload(result, debug: bool = True) -> dict:
    """The JSON document of `pronunciada score --json` / `check --json`: every SentenceResult
    field. debug=False drops the raw evidence (PhoneResult "features") for compact output."""
    d = result.to_dict()
    if not debug:
        for w in d.get("words") or []:
            for p in w.get("phones") or []:
                p.pop("features", None)
    return d


# ----------------------------------------------------------------------------- terminal

def want_color(stream=None, no_color: bool = False) -> bool:
    """Color only on a TTY, never with --no-color or a non-empty NO_COLOR (no-color.org);
    FORCE_COLOR (non-empty) turns it on for a non-TTY."""
    if no_color or os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    isatty = getattr(stream, "isatty", None)
    try:
        return bool(isatty and isatty())
    except (ValueError, OSError):
        return False


def cell_width(s: str) -> int:
    """Terminal columns of `s`: wide / full-width characters count 2, combining marks 0."""
    n = 0
    for ch in s:
        if unicodedata.combining(ch) or unicodedata.category(ch) in ("Mn", "Me", "Cf"):
            continue
        n += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return n


def _pad(s: str, width: int) -> str:
    return s + " " * max(0, width - cell_width(s))


class _Style:
    def __init__(self, color: bool):
        self.color = color

    def __call__(self, text: str, *names: str) -> str:
        if not self.color or not names or not text:
            return text
        return "\x1b[" + ";".join(_SGR[n] for n in names) + "m" + text + "\x1b[0m"

    def band(self, p) -> str:
        return "dim" if p is None else "green" if p >= GOOD else "amber" if p >= OK else "red"


def _pct(p) -> str:
    return "–" if p is None else f"{round(100 * float(p)):d}%"


def _verdict(p: float) -> tuple[str, str]:
    if p >= GOOD:
        return "✓ Good", "green"
    if p >= OK:
        return "~ Close", "amber"
    return "✗ Try again", "red"


def _sentence_rows(words, st: _Style, width: int) -> list[str]:
    """The prompt with every word colored by its probability; skipped words underlined.
    Without color a marker line underneath carries the same information (^ low, ~ middling,
    _ skipped)."""
    toks = []                                  # (text, style names, marker char)
    for wi, w in enumerate(words):
        p = getattr(w, "prob", None)
        if getattr(w, "omitted", False):
            toks.append((w.text, ("red", "under"), "_"))
        else:
            band = st.band(p)
            toks.append((w.text, (band,) if band != "green" else ("green",),
                         {"red": "^", "amber": "~"}.get(band, " ")))
    rows, line, marks, used = [], [], [], 0
    indent = "  "
    for text, names, mk in toks:
        w = cell_width(text)
        if line and used + 1 + w > width - len(indent):
            rows.append((line, marks))
            line, marks, used = [], [], 0
        if line:
            used += 1
        line.append(st(text, *names))
        marks.append(mk * w if mk.strip() else " " * w)
        used += w
    if line:
        rows.append((line, marks))
    out = []
    for line, marks in rows:
        out.append(indent + " ".join(line))
        if not st.color:
            m = " ".join(marks).rstrip()
            if m:
                out.append(indent + m)
    return out


def _sound_cell(p, st: _Style) -> str:
    prob = getattr(p, "prob", None)
    weak = prob is not None and prob < OK
    s = p.ipa + " " + _pct(prob)
    lp = getattr(p, "length_prob", None)
    if lp is not None and lp < OK:
        s += f" ({getattr(p, 'length_expected', None) or 'length'} {_pct(lp)})"
    if not weak:
        return st(s, "dim")
    return st(s, "red" if prob is None or prob < OK else "amber", "bold") if st.color else f"[{s}]"


def _prosody_notes(w) -> list[str]:
    notes = []
    for k, sy in enumerate(getattr(w, "syllables", None) or []):
        tp = getattr(sy, "tone_prob", None)
        if tp is not None and tp < OK and getattr(sy, "tone_expected", None):
            th = getattr(sy, "tone_heard", None)
            lab = (sy.text or f"syllable {k + 1}")
            notes.append(f"tone {lab}: {sy.tone_expected}" + (f"→{th}" if th and th != sy.tone_expected else "")
                         + f" {_pct(tp)}")
    sp = getattr(w, "stress_prob", None)
    if sp is not None and sp < OK:
        exp = [k for k, sy in enumerate(getattr(w, "syllables", None) or [])
               if getattr(sy, "stress_expected", None) == 1]
        where = f" on syllable {exp[0] + 1}" if exp and len(w.syllables) > 1 else ""
        notes.append(f"stress{where} {_pct(sp)}")
    tn = getattr(w, "tone_prob", None)
    if tn is not None and tn < OK and not any(n.startswith("tone") for n in notes):
        notes.append(f"tones {_pct(tn)}")
    lp = getattr(w, "length_prob", None)
    if lp is not None and lp < OK and not any("long" in n or "short" in n for n in notes):
        notes.append(f"sound length {_pct(lp)}")
    snd = getattr(w, "sounds_prob", None)
    phones = getattr(w, "phones", None) or []
    if snd is not None and snd < OK and not any((getattr(p, "prob", 1.0) or 0.0) < OK for p in phones):
        notes.append(f"the sounds together {_pct(snd)}")
    cp = getattr(w, "contrast_prob", None)
    if cp is not None and cp < OK:
        notes.append(f"sound contrast {_pct(cp)}")
    return notes


def render(result, color: bool = False, width: int | None = None) -> str:
    """Compact terminal report. color: ANSI escapes. width: wrap width (default: terminal,
    max 100)."""
    st = _Style(color)
    if width is None:
        width = min(100, shutil.get_terminal_size((80, 24)).columns)
    width = max(40, int(width))
    words = list(getattr(result, "words", None) or [])
    L = []

    # 1. verdict line
    prob = float(getattr(result, "prob", 0.0) or 0.0)
    label, col = _verdict(prob)
    sc = getattr(result, "scores", None) or {}
    parts = [f"sentence {_pct(prob)}"]
    acc = sc.get("accuracy")
    flu = sc.get("fluency", getattr(result, "fluency", None))
    if acc is not None:
        parts.append(f"accuracy {10 * acc:.1f}/10")
    if flu is not None:
        parts.append(f"fluency {10 * flu:.1f}/10")
    comp = getattr(result, "completeness", None)
    if comp is not None and comp < 0.999:
        parts.append(f"completeness {_pct(comp)}")
    meta = f"{getattr(result, 'lang', '?')} · strictness {getattr(result, 'strictness', 0.5):g}"
    L.append(st(label, col, "bold") + "  " + " · ".join(parts) + "   " + st(meta, "dim"))
    L.append("")

    # 2. the sentence
    L += _sentence_rows(words, st, width)

    # 3. flagged words with their sounds
    rows = []
    for wi, w in enumerate(words):
        p = getattr(w, "prob", None)
        if not (getattr(w, "omitted", False) or (p is not None and p < GOOD)):
            continue
        rows.append((wi, w))
    if rows:
        L.append("")
        wcol = min(16, max(cell_width(w.text) for _, w in rows[:MAX_WORD_ROWS]))
        for wi, w in rows[:MAX_WORD_ROWS]:
            p = getattr(w, "prob", None)
            name = _truncate(w.text, wcol)
            head = st(_pad(name, wcol), st.band(p), "bold") + " " + st(f"{_pct(p):>4}", st.band(p))
            if getattr(w, "omitted", False):
                head += "  " + st("not heard", "red")
                L.append("  " + head)
                continue
            cells = [_sound_cell(ph, st) for ph in getattr(w, "phones", None) or []]
            line = "  " + head + "  "
            cur = cell_width(_strip(line))
            for c in cells:
                cw = cell_width(_strip(c))
                if cur + cw + 2 > width and cur > wcol + 9:
                    L.append(line.rstrip())
                    line = " " * (wcol + 9)
                    cur = wcol + 9
                line += c + "  "
                cur += cw + 2
            L.append(line.rstrip())
            notes = _prosody_notes(w)
            if notes:
                L.append(" " * (wcol + 9) + st("; ".join(notes), "amber"))
        if len(rows) > MAX_WORD_ROWS:
            L.append(st(f"  … and {len(rows) - MAX_WORD_ROWS} more", "dim"))

    # 4. audio quality and warnings
    au = getattr(result, "audio", None) or {}
    issues = au.get("issues") or []
    warn = list(getattr(result, "warnings", None) or [])
    if issues or warn:
        L.append("")
    for k in issues:
        L.append("  " + st("⚠ audio:", "amber", "bold") + " " + AUDIO_ISSUES.get(k, k.replace("_", " ")))
    if au.get("retry_recommended"):
        L.append("    " + st("scores are less reliable; recording again is recommended", "dim"))
    for w in warn:
        L.append("  " + st("⚠", "amber") + " " + str(w))
    return "\n".join(L) + "\n"


def _truncate(s: str, width: int) -> str:
    if cell_width(s) <= width:
        return s
    out = ""
    for ch in s:
        if cell_width(out + ch) > width - 1:
            break
        out += ch
    return out + "…"


def _strip(s: str) -> str:
    """Remove ANSI SGR sequences."""
    import re

    return re.sub(r"\x1b\[[0-9;]*m", "", s)
