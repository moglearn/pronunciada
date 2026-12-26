"""Japanese text front-end: kanji/kana -> readings (pyopenjtalk-plus / Open JTalk) -> moras ->
ZIPA-convention phones. (Pitch accent is not scored; the full-context labels are read for the
mora segmentation and devoicing only.)

Unit structure: one RefSyllable per mora, except that ZIPA writes geminates as a doubled
consonant and long vowels as V+ː, so a っ mora is merged into the following mora ("ッカ" ->
[kk a]) and a long-vowel mora ー into the preceding one ("トー" -> [t oː]). ん is its own unit
whose nucleus is the (place-assimilated) nasal.

This is layer 2 (a dictionary: Open JTalk via pyopenjtalk-plus, the "ja" extra). It finds the
reading; the moras -> phones rules are layer 1 (pronunciada.reading.ja), shared with the kana input
path pronunciada.phones_from_kana.
"""
from __future__ import annotations

import re
import threading
import unicodedata

from ..reading.ja import (CONS, SPLIT, VOICELESS, VOW, build_words, kana_moras,  # noqa: F401
                          kana_ph_fallback)
from ..reading.ja import SMALL as _SMALL  # noqa: F401
from ..types import Reference
from . import _zh_ja_ko_latin as SIGN
from ._cjk_common import Wd, assemble, is_latin
from ._ja_context import fix_readings, say
from ._ja_latin import readings as latin_readings
from ._ja_names import said as names_said
from .base import G2P

_LAB = re.compile(r"\^(.+?)-(.+?)\+(.+?)=")
_ACC = re.compile(r"/A:([\-\d]+|xx)\+(\d+|xx)\+(\d+|xx)")


# pyopenjtalk-plus run_frontend options, all written out so that a change of a default upstream cannot
# change our readings silently. Every value is the package default except use_sudachi_kanji_yomi: the
# Sudachi reading correction (a second, ~190 MB dictionary) is never used. The "nani" reading model
# (predict_nani, two small ONNX files inside pyopenjtalk-plus) and the other rule-based post-processing
# steps stay on.
FRONTEND_OPTIONS = {
    "run_marine": False, "use_vanilla": False, "use_tsqyomi": False, "use_sudachi_kanji_yomi": False,
    "predict_nani": True, "normalize_mode": "None", "iu_pronunciation": None, "use_read_as_pron": False,
    "revert_long_vowels": False, "revert_yotsugana": False,
}

INSTALL_HINT = ('the Japanese text front-end needs the optional "ja" extra: pip install "pronunciada[ja]"; '
                "without it, pass a kana reading (pronunciada.phones_from_kana) or phones "
                "(pronunciada.core.score_phones)")


class _NoSudachiTokenizer:
    """Stand-in for sudachipy.tokenizer.Tokenizer when sudachipy is not installed: pyopenjtalk-plus
    imports sudachipy at module level (and names this class in an annotation), but with FRONTEND_OPTIONS
    and JaG2P.run_frontend it never calls it."""

    class SplitMode:
        A = B = C = None


class _NoSudachiDictionary:
    """Stand-in for sudachipy.dictionary.Dictionary (also named in annotations): never constructed."""

    def __init__(self, *a, **k):
        raise RuntimeError("Sudachi is not used by Pronunciada (see pronunciada.text.ja)")


def _unihan_only(orig):
    def read_unknown_kanji(njd_features, text=None):
        return orig(njd_features, None)
    return read_unknown_kanji


def import_pyopenjtalk():
    """Import pyopenjtalk (pyopenjtalk-plus). Works whether or not sudachipy / sudachidict-core are
    installed: if sudachipy is missing, placeholder modules are registered only for the duration of the
    import (pyopenjtalk keeps its references; the placeholders are removed from sys.modules again)."""
    import importlib.util
    import sys
    import types

    if "pyopenjtalk" in sys.modules:
        return sys.modules["pyopenjtalk"]
    try:
        have = importlib.util.find_spec("pyopenjtalk") is not None
    except (ImportError, ValueError):
        have = False
    if not have:
        raise ImportError(INSTALL_HINT)
    stubs = {}
    try:
        sudachi = importlib.util.find_spec("sudachipy") is not None
    except (ImportError, ValueError):
        sudachi = False
    if not sudachi:
        pkg = types.ModuleType("sudachipy")
        dic = types.ModuleType("sudachipy.dictionary")
        tok = types.ModuleType("sudachipy.tokenizer")
        dic.Dictionary = _NoSudachiDictionary
        tok.Tokenizer = _NoSudachiTokenizer
        pkg.dictionary, pkg.tokenizer = dic, tok
        stubs = {"sudachipy": pkg, "sudachipy.dictionary": dic, "sudachipy.tokenizer": tok}
        sys.modules.update(stubs)
    try:
        import pyopenjtalk
    finally:
        for k, v in stubs.items():
            if sys.modules.get(k) is v:
                del sys.modules[k]
    return pyopenjtalk


# Units after a number, and how many of their moras are always said: キロ(メートル).
_UNITS = {"km": ("キロメートル", 2), "kg": ("キログラム", 2), "cm": ("センチメートル", 3), "mm": ("ミリメートル", 2), "m": ("メートル", 4),
          "g": ("グラム", 3), "°C": ("度", 2), "℃": ("度", 2), "°": ("度", 2), "mg": ("ミリグラム", 9), "ml": ("ミリリットル", 9),
          "mL": ("ミリリットル", 9), "L": ("リットル", 9), "ha": ("ヘクタール", 9), "GB": ("ギガバイト", 9), "MB": ("メガバイト", 9),
          "TB": ("テラバイト", 9), "GHz": ("ギガヘルツ", 9), "MHz": ("メガヘルツ", 9), "kHz": ("キロヘルツ", 9), "Hz": ("ヘルツ", 9),
          "kW": ("キロワット", 9), "W": ("ワット", 9), "V": ("ボルト", 9)}
for _s in "²2":
    _UNITS |= {"km" + _s: ("平方キロメートル", 4), "m" + _s: ("平方メートル", 9), "cm" + _s: ("平方センチメートル", 9), "mm" + _s: ("平方ミリメートル", 9)}
_UNITS |= {"°F": ("度", 2), "m³": ("立方メートル", 9), "m3": ("立方メートル", 9), "cm³": ("立方センチメートル", 9)}
_WRITTEN = re.compile(r"(?<![\d０-９:：])(?P<h>[01]?\d|2[0-4])[:：](?P<m>[0-5]\d)(?![\d０-９:：])"
                      r"|(?<=[\d０-９])(?P<gap>[ \u3000]?)(?P<unit>" + "|".join(sorted(_UNITS, key=len, reverse=True))
                      + r")(?![A-Za-z0-9²³/／])")
_MONEY = {"$": "ドル", "＄": "ドル", "€": "ユーロ", "£": "ポンド", "¥": "円", "￥": "円", "₩": "ウォン"}
_COUNTED = re.compile(" ?(?:[%％]|km|kg|cm|mm|m|g|[日人回年時分秒円個本枚台度週歳倍]|か月|ヶ月|カ月|ドル|ユーロ|メートル|キロ|センチ|マイル|フィート|パーセント)")


# Spelling from before 1946, which texts out of copyright still have, put in today's: 思つた -> 思った, 言ふ -> 言う,
# いゝ -> いい, 小供 -> 子供. Every change keeps the number of characters.
_KANJI = "[\u4e00-\u9fff]"
_OLD = [(re.compile(f"(?<={_KANJI})(?<![一二三四五六七八九十幾])つ(?=て|た(?![びめちくい]))"), "っ"),
        (re.compile("(?<=[にくとうが])なつ(?=[たて])"), "なっ"),
        (re.compile("(?<=[てで])いつ(?=て)"), "いっ"),
        (re.compile("(?<=て)しまつ(?=[たて])"), "しまっ"), (re.compile("(?<=[てで])やつ(?=[たて])"), "やっ"),
        (re.compile("(?<=[でがはも])あつ(?=[たて])"), "あっ"),
        (re.compile("(?<=[言思会買使笑歌違習扱争拾洗祝誘従])ふ"), "う"),
        (re.compile("(?<=[言思会買使笑歌違習扱争拾洗祝誘従])ひ(?=[まなた])"), "い"),
        (re.compile("小供"), "子供"), (re.compile("附(?=[きくけい])"), "付"),
        (re.compile("([ぁ-ん])ゝ"), r"\1\1"), (re.compile("([ァ-ヶ])ヽ"), r"\1\1")]


_PLAIN = re.compile("[^0-9A-Za-z\uff10-\uff5a]*")          # neither digits nor Latin letters


def _modern(text: str) -> str:
    for pat, new in _OLD:
        text = pat.sub(new, text)
    return text


def _signs(text: str) -> list[tuple[int, int, str]]:
    """(start, end, words) of the numbers written with signs: 1/2 -> 2分の1, $100 -> 100ドル, -5 -> マイナス5."""
    out = [(*m.span(), re.sub("[ .]", "", m[0])) for m in SIGN.GROUPED.finditer(text)]
    for m in SIGN.fractions(text):
        out.append((*m.span(), ("と" if re.search(r"\d $", text[:m.start()]) else "") + f"{m[2]}分の{m[1]}"))
    out += [(*m.span(), f"{m[1]}対{m[2]}") for m in SIGN.RATIO.finditer(text) if not _WRITTEN.match(text, m.start())]
    for m in SIGN.MONEY.finditer(text):
        many = re.match("[十百千]?[万億兆]?", text[m.end():])[0]
        out.append((m.start(), m.end() + len(many), m[2] + many + _MONEY[m[1]]))
    out += [(*m.span(1), _MONEY[m[1]]) for m in SIGN.MONEY_AFTER.finditer(text)]
    out += [(*m.span(), "マイナス" + m[1]) for m in SIGN.MINUS.finditer(text)]
    for pat, said in ((SIGN.LESS, "ひく"), (SIGN.EQUALS, "は"), (SIGN.TIMES, "かける")):
        out += [(*m.span(1), said) for m in pat.finditer(text)]
    out += [(*m.span(1), "プラス") for m in SIGN.PLUS.finditer(text) if not text[m.start() - 1].isdigit()]
    out += [(*m.span(2), "から") for m in SIGN.RANGE.finditer(text)
            if SIGN.is_range(m) and (m[2] in "~～〜" or _COUNTED.match(text, m.end()))]
    return out


def _spelled_out(text: str, last_word, given: dict[str, str]) -> tuple[str, list[int], list[int]]:
    """Clock times, units, signs and Latin letters as words (9:30 -> 9時30分, 5 km -> 5キロメートル, USB -> ユーエスビー),
    with the place in the written text where each character starts and ends."""
    out, start, end, i = [], [], [], 0

    def put(s: str, a: int, b: int, whole: bool = False):
        for k, c in enumerate(s):
            out.append(c)
            start.append(a if whole else a + k)
            end.append(b if whole else a + k + 1)

    edits: list = [(*m.span(), m) for m in _WRITTEN.finditer(text)]
    for new in (names_said(text, last_word, given), *(() if _PLAIN.fullmatch(text) else (_signs(text), latin_readings(text)))):
        edits += [x for x in new if not any(a < x[1] and x[0] < b for a, b, _ in edits)]
    edits.sort(key=lambda x: x[0])
    for a, b, m in edits:
        put(text[i:a], i, a)
        if isinstance(m, str):
            put(m, a, b, True)
        elif m["unit"]:
            put(m["gap"], *m.span("gap"))
            put(_UNITS[m["unit"]][0], *m.span("unit"), True)
        else:
            put(m["h"], *m.span("h"))
            put("時", m.end("h"), m.start("m"), True)
            if int(m["m"]):
                put(m["m"].lstrip("0") + "分", *m.span("m"), True)
        i = b
    put(text[i:], i, len(text))
    return "".join(out), start, end


class JaG2P(G2P):
    lang = "ja"

    def __init__(self) -> None:
        pyopenjtalk = import_pyopenjtalk()

        self._pj = pyopenjtalk
        self._lock = threading.Lock()   # Open JTalk instance is not re-entrant
        self._stop = pyopenjtalk.run_frontend("はい。", **FRONTEND_OPTIONS)[-1]
        self("今日は良い天気ですね。東京に行きました、3人で。")

    def run_frontend(self, seg: str):
        """pyopenjtalk.run_frontend with FRONTEND_OPTIONS, Sudachi-free. Its unknown-kanji step
        (read_unknown_kanji) would tokenise the sentence with Sudachi when a kanji is missing from Open
        JTalk's dictionary; during our call it gets no text, so it uses only its Unihan per-character
        readings, exactly as pyopenjtalk-plus does for a call without text. Call with self._lock held."""
        pj = self._pj
        orig = getattr(pj, "read_unknown_kanji", None)
        if orig is not None:
            pj.read_unknown_kanji = _unihan_only(orig)
        try:
            out = []                              # a full stop changes the reading of a short sentence: 買って。
            for part in re.split("(。)", seg):
                if part == "。":
                    out.append(dict(self._stop))
                elif part.strip():
                    out += pj.run_frontend(part, **FRONTEND_OPTIONS)
            return fix_readings(out)
        except RuntimeError as e:             # Open JTalk refuses a very long stretch without a break
            if "too long" in str(e):
                raise ValueError(f"text is too long for the Japanese front-end ({len(seg)} characters "
                                 "in one stretch); split it into sentences") from None
            raise
        finally:
            if orig is not None:
                pj.read_unknown_kanji = orig

    # ------------------------------------------------------------ main
    def __call__(self, text: str) -> Reference:
        warnings: list[str] = []
        words: list[Wd] = []
        given: dict[str, str] = {}
        said, start, end = _spelled_out(_modern(text), self._last_word, given)
        for seg_start, seg in self._segments(said, warnings):
            words.extend(self._segment(seg, seg_start, text, start, end, warnings, given))
        for w in words:
            if w.text in _UNITS:                                      # キロ(メートル): the rest may be left out
                for syl in w.syls[_UNITS[w.text][1]:]:
                    for p in syl.phones:
                        p.alt("", -0.3)
        return assemble("ja", text, words, warnings)

    def _last_word(self, kanji: str) -> tuple[str, str]:
        """The last word of a run of kanji, and its hiragana."""
        with self._lock:
            njd = [x for x in self.run_frontend(kanji) if x["mora_size"] > 0]
        read = njd[-1]["read"].replace("’", "") if njd else ""
        return njd[-1]["string"] if njd else "", "".join(chr(ord(c) - 96) if "ァ" <= c <= "ン" else c for c in read)

    @staticmethod
    def _segments(text: str, warnings: list[str]):
        """Cut out the Latin-letter runs that nothing reads (skipped with a warning); yield (offset, chunk)."""
        i, n, start = 0, len(text), 0
        while i < n:
            if is_latin(text[i]):
                j = i
                while j < n and (is_latin(text[j]) or text[j] in "'-. "):
                    j += 1
                warnings.append(f"skipped non-Japanese text: {text[i:j].strip()}")
                if i > start:
                    yield start, text[start:i]
                start = i = j
            else:
                i += 1
        if start < n:
            yield start, text[start:n]

    def _segment(self, seg: str, off: int, text: str, start: list[int], end: list[int], warnings: list[str],
                 given: dict[str, str]) -> list[Wd]:
        if not seg.strip():
            return []
        with self._lock:
            njd = self.run_frontend(seg)
            for x in njd:
                if x["string"] in given:
                    say(x, given[x["string"]])
            labels = self._pj.make_label(njd) if any(x["mora_size"] > 0 for x in njd) else []
        # --- moras from the labels: (consonant, vowel/N/cl, a1, a2, devoiced)
        lab_moras: list[list] = []
        cur_c = ""
        for lab in labels:
            m = _LAB.search(lab)
            if not m:
                continue
            ph = m.group(2)
            if ph in ("sil", "pau"):
                cur_c = ""
                continue
            a = _ACC.search(lab)
            a1 = int(a.group(1)) if a and a.group(1) != "xx" else 0
            a2 = int(a.group(2)) if a and a.group(2) != "xx" else 1
            if ph in ("a", "i", "u", "e", "o", "A", "I", "U", "E", "O", "N", "cl"):
                lab_moras.append([cur_c, ph.lower() if ph not in ("N", "cl") else ph, a1, a2, ph in "AIUEO"])
                cur_c = ""
            else:
                cur_c = ph
        # --- words
        wl, wl_at, pause_before, brk = [], [], [], True
        for t, x in enumerate(njd):
            if x["mora_size"] > 0 and kana_moras(x["pron"]):
                wl.append(x)
                wl_at.append(t)
                pause_before.append(brk)
                brk = False
            else:
                brk = True
        total = sum(len(kana_moras(x["pron"])) for x in wl)
        if total != len(lab_moras):
            warnings.append("full-context labels out of sync; kana readings used for: " + seg.strip())
            lab_moras = []
        # Spans are mapped over every analyser token, punctuation included: the silent tokens
        # (、。…～) anchor the positions between numbers the analyser rewrote as kanji, so that
        # "47、48、49" gives three words instead of one (issue #4).
        all_spans = self._spans([x["string"] for x in njd], seg, off)
        spans = [(start[a], end[b - 1]) if b > a else (start[a] if a < len(start) else len(text),) * 2
                 for a, b in (all_spans[t] for t in wl_at)]
        spans = [(a, a + len(text[a:b].rstrip()) or b) for a, b in spans]          # "5 km": the word is "5"
        # --- build mora records over the whole segment
        recs: list[dict] = []
        k = 0
        for wi, x in enumerate(wl):
            km = kana_moras(x["pron"])
            read = x.get("read", "")
            for j, kana in enumerate(km):
                lm = lab_moras[k] if lab_moras else None
                k += 1
                recs.append({"w": wi, "kana": kana, "lab": lm, "read": read, "pos": x["pos"],
                             "first": j == 0, "string": x["string"], "pause": j == 0 and pause_before[wi]})
        return self._build(recs, wl, spans, text)

    @staticmethod
    def _spans(strings: list[str], seg: str, off: int) -> list[tuple[int, int]]:
        """Map analyser word strings back to offsets in the original text. Words the analyser
        rewrote (numbers -> kanji) get the gap between their found neighbours."""
        norm = [unicodedata.normalize("NFKC", c) for c in seg]
        flat = "".join(norm)
        idx = []                       # flat position -> seg index
        for i, c in enumerate(norm):
            idx.extend([i] * len(c))
        idx.append(len(seg))
        found: list[tuple[int, int] | None] = []
        pos = 0
        for s in strings:
            s2 = unicodedata.normalize("NFKC", s)
            j = flat.find(s2, pos) if s2 else -1
            gap = flat[pos:j] if j >= 0 else ""
            if j >= 0 and (j - pos <= 12 or not re.search(r"[\w]", gap)):
                found.append((idx[j], idx[j + len(s2)]))
                pos = j + len(s2)
            else:
                found.append(None)
        # fill gaps
        out: list[tuple[int, int]] = []
        for i, f in enumerate(found):
            if f is not None:
                out.append((f[0] + off, f[1] + off))
                continue
            prev_end = next((found[q][1] for q in range(i - 1, -1, -1) if found[q] is not None), 0)
            nxt = next((found[q][0] for q in range(i + 1, len(found)) if found[q] is not None), len(seg))
            while prev_end < nxt and seg[prev_end].isspace():
                prev_end += 1
            out.append((prev_end + off, max(prev_end, nxt) + off))
        return out

    # ------------------------------------------------------------ phones
    def _build(self, recs: list[dict], wl, spans, text: str) -> list[Wd]:
        words: list[Wd] = []
        wmap: dict[tuple[int, int], Wd] = {}
        widx: dict[int, Wd] = {}
        for wi in range(len(wl)):
            sp = spans[wi]
            if sp in wmap and sp[1] > sp[0]:
                widx[wi] = wmap[sp]     # analyser split one written token (e.g. digits): one word
                continue
            wd = Wd(text=text[sp[0]:sp[1]] or wl[wi]["string"], span=sp)
            wmap[sp] = widx[wi] = wd
            words.append(wd)
        build_words(recs, widx)
        return words


def build() -> G2P:
    return JaG2P()
