"""Mandarin Chinese text front-end (Simplified and Traditional input).

Pipeline: original text -> (Traditional -> Simplified with OpenCC, length-preserving) ->
jieba words -> pypinyin (phrase-aware) -> lexical tones -> neutral tone / 一 / 不 / third-tone
sandhi -> ZIPA-convention phones (initial, glide, nucleus, coda) + connected-speech alternatives.

Everything after the script conversion runs on Simplified text, so equivalent Simplified and
Traditional prompts give identical phones and tones; only `text` fields keep the user's script.
"""
from __future__ import annotations

import math
import re
import threading
import unicodedata

from ..reading.zh import (FINALS, INITIALS, PARTICLES, after_sandhi_alts, build_words,  # noqa: F401
                          parse_pinyin, third_tone_sandhi, yibu_sandhi)
from ..reading.zh import ERHUA_NOT as _ERHUA_NOT  # noqa: F401
from ..reading.zh import REDUP_SANDHI as _REDUP_SANDHI  # noqa: F401
from ..types import Reference
from . import _zh_ja_ko_latin as SIGN
from ._cjk_common import Wd, assemble, data_lines, is_han, is_latin, nfkc_digit
from ._zh_latin import readings as latin_readings
from .base import G2P

# --------------------------------------------------------------------------- numbers

_DIG = "零一二三四五六七八九"
_MEASURE = set("个只件位名本条张次天岁种家口人辆台把双对项场倍份座艘架头匹间所棵枝支颗粒块片层趟遍回声句首部群批组周")


def _int_reading(n: int) -> str:
    if n == 0:
        return "零"
    units = [(10 ** 12, "万亿"), (10 ** 8, "亿"), (10 ** 4, "万")]
    for u, name in units:
        if n >= u:
            hi, lo = divmod(n, u)
            s = _int_reading(hi) + name
            if lo:
                s += ("零" if lo < u // 10 else "") + _int_reading(lo)
            return s
    s, zero = "", False
    for u, name in ((1000, "千"), (100, "百"), (10, "十"), (1, "")):
        d, n = divmod(n, u)
        if d:
            if zero and s:
                s += "零"
            s += _DIG[d] + name
            zero = False
        elif s:
            zero = True
    return s


# what follows a 2 that is said 两
_TWO = re.compile("点(?!\\d)|小时|公里|公斤|公分|公尺|分钟|秒|天|周|星期|个|倍|吨|斤|元|块|美元|美分|欧元|英里|英尺|英镑|米|千米|厘米|平方|立方|磅|升|毫升|毫克|公顷|种|"
                  "年(?!级|代|月)|岁|届|支|瓶|杯|碗|盒|包|袋|盘|件|条|张|本|只|头|匹|位|名|人|家|座|所|栋|层(?!楼)|步|句|页|场|次|遍|回|部|辆|艘|架|台|套|"
                  "双|对|组|队|片|颗|棵|朵|根|把")
_LENGTH = re.compile("年(?:前(?!后)|来|间|的历史|历史|以上|以前|之久)")          # 1000年前: a length of time, not a year
_DATED = re.compile(r"(?:(?:公元|元)前?|[于在自从到至])\s*$")
# units after a number
_UNIT_NAMES = {"km": "公里", "kg": "公斤", "cm": "厘米", "mm": "毫米", "m": "米", "g": "克", "°C": "摄氏度", "℃": "摄氏度", "°F": "华氏度", "°": "度",
               "mg": "毫克", "ml": "毫升", "mL": "毫升", "L": "升", "ha": "公顷", "kW": "千瓦", "W": "瓦", "V": "伏", "Hz": "赫兹", "MHz": "兆赫",
               "m/s": "米每秒", "km/h": "公里每小时", "$": "美元", "＄": "美元", "€": "欧元", "£": "英镑", "¥": "元", "￥": "元", "₩": "韩元"}
_UNIT_NAMES |= {u + s: n + name for u, name in (("km", "公里"), ("m", "米"), ("cm", "厘米"), ("mm", "毫米"))
                for s, n in (("²", "平方"), ("2", "平方"), ("³", "立方"), ("3", "立方"))}
_UNIT = re.compile("(?:" + "|".join(re.escape(u) for u in sorted(_UNIT_NAMES, key=len, reverse=True)) + ")(?![A-Za-z0-9²³/／])")
_PLAIN = re.compile("[^0-9A-Za-z\uff10-\uff5a]*")          # neither digits nor Latin letters
_CLOCK = re.compile(r"([01]?\d|2[0-4])[:：]([0-5]\d)(?![\d:：.])")


def _in_context(tok: str, after: str, before: str, prev: str) -> str | None:
    """The reading of a whole number that the text around it calls for, or None for the default."""
    if not tok.replace(",", "").isdigit():
        return None
    n, after = int(tok.replace(",", "")), after.lstrip()
    if n == 2 and prev != "第" and _TWO.match(after):
        return "两"
    digits = "".join(_DIG[int(c)] for c in tok if c.isdigit())
    if len(tok) == 4 and re.match(r"(?:到|至|-|—|–|~|～)\s*\d{4}\s*年", after):          # 1998-2001年
        return digits
    if len(tok) == 4 and after.startswith("年") and n % 100 == 0 and (
            not _DATED.search(before) and (n > 2100 or _LENGTH.match(after)) or n > 2100 and _LENGTH.match(after)):
        return re.sub("^二(?=千)", "两", _int_reading(n))
    if len(tok) == 3 and after.startswith("年") and _DATED.search(before):                 # 公元前323年
        return digits
    return None


def _tens(n: int) -> str:
    return _int_reading(n)[1 if 10 <= n < 20 else 0:]


def number_reading(tok: str, nxt: str, prev: str, after: str = "", before: str = "") -> str:
    """Chinese reading (Simplified) of a digit token like '2019', '3.5', '7,000', '45%'."""
    said = _in_context(tok, after, before, prev)
    if said is not None:
        return said
    pct = tok.endswith("%")
    tok = tok.rstrip("%")
    tok_nc = tok.replace(",", "")
    if "." in tok_nc:
        ip, fp = tok_nc.split(".", 1)
        s = _int_reading(int(ip or "0")) + "点" + "".join(_DIG[int(c)] for c in fp if c.isdigit())
    elif (len(tok_nc) == 4 and nxt == "年") or len(tok_nc) > 12 or (len(tok_nc) > 1 and tok_nc[0] == "0"):
        s = "".join(_DIG[int(c)] for c in tok_nc)          # years, codes, phone numbers
    else:
        n = int(tok_nc)
        s = _int_reading(n)
        if 10 <= n < 20 and s.startswith("一十"):
            s = s[1:]
        if n == 2 and prev != "第" and (nxt in _MEASURE or nxt == "年"):
            s = "两"
        s = re.sub(r"^二(?=[千万亿])", "两", s)
    if pct:
        s = "百分之" + s
    return s


def _signs(text: str) -> dict[int, tuple[int, str]]:
    """start -> (end, reading) for numbers written with signs, in simplified text: 1/2 二分之一, $100 一百美元, -5 负五."""
    out: dict[int, tuple[int, str]] = {}
    for m in SIGN.GROUPED.finditer(text):
        out[m.start()] = m.end(), number_reading(re.sub("[ .]", "", m[0]), text[m.end():].lstrip()[:1], "", text[m.end():m.end() + 12])
    for m in SIGN.fractions(text):
        out[m.start()] = m.end(), ("又" if re.search(r"\d $", text[:m.start()]) else "") + _tens(int(m[2])) + "分之" + _tens(int(m[1]))
    for m in SIGN.RATIO.finditer(text):
        if not _CLOCK.match(text, m.start()):
            out[m.start()] = m.end(), _tens(int(m[1])) + "比" + _tens(int(m[2]))
    for m in SIGN.MONEY.finditer(text):
        many = re.match("[十百千]?[万亿]?", text[m.end():])[0]
        out[m.start()] = m.end() + len(many), ("两" if m[2] == "2" else number_reading(m[2], "", "")) + many + _UNIT_NAMES[m[1]]
    for m in SIGN.MINUS.finditer(text):
        cold = re.match(" ?(?:°C|℃)", text[m.end():])
        pct = text[m.end():m.end() + 1] in ("%", "％")
        out[m.start()] = m.end() + pct, ("零下" if cold else "负") + number_reading(m[1] + "%" * pct, "", "")
    for pat, said in ((SIGN.LESS, "减"), (SIGN.PLUS, "加"), (SIGN.EQUALS, "等于"), (SIGN.TIMES, "乘")):
        out |= {m.start(1): (m.end(1), said) for m in pat.finditer(text)}
    return out


# --------------------------------------------------------------------------- tone tables

_ZI_FULL = set("原电分质中离光粒量因孔老庄孟荀墨韩君男女天太王弟学有丙戊庚壬游才赤甲臣公仙骄棋种瓜莲")  # X子 with full tone 3
_ZHU = {"著名", "著作", "显著", "著称", "著述", "卓著", "土著", "编著", "名著", "原著", "巨著", "专著", "论著",
        "著者", "昭著", "著录", "拙著", "遗著", "新著", "译著", "合著", "所著", "大著",
        "彰著", "撰著", "杰著", "近著", "著译"}


# Words that the phrase table reads wrongly or that must not be split greedily.
_WORDS = {w: r.split() for w, r in (x.split("=") for x in """
满头大汗=man3 tou2 da4 han4|大汗淋漓=da4 han4 lin2 li2|大汗=da4 han4|大都市=da4 du1 shi4|都市=du1 shi4|都市人=du1 shi4 ren2
很长=hen3 chang2|长时间=chang2 shi2 jian1|较长=jiao4 chang2|长文=chang2 wen2|视为=shi4 wei2|仅为=jin3 wei2|最为=zui4 wei2|名为=ming2 wei2
变为=bian4 wei2|称之为=cheng1 zhi1 wei2|更为=geng4 wei2|以此为荣=yi3 ci3 wei2 rong2|为荣=wei2 rong2|白头发=bai2 tou2 fa4|照片=zhao4 pian4
落下=luo4 xia4|落下来=luo4 xia4 lai2|商量=shang1 liang5|分子=fen1 zi3|水分子=shui3 fen1 zi3|大分子=da4 fen1 zi3|小分子=xiao3 fen1 zi3
高分子=gao1 fen1 zi3|单分子=dan1 fen1 zi3|知识分子=zhi1 shi2 fen4 zi3|恐怖分子=kong3 bu4 fen4 zi3|极端分子=ji2 duan1 fen4 zi3
犯罪分子=fan4 zui4 fen4 zi3|积极分子=ji1 ji2 fen4 zi3|不法分子=bu4 fa3 fen4 zi3|武装分子=wu3 zhuang1 fen4 zi3|极右分子=ji2 you4 fen4 zi3
疑似=yi2 si4|感兴趣=gan3 xing4 qu4|大堡礁=da4 bao3 jiao1|吓倒=xia4 dao3|供应=gong1 ying4|文化差异=wen2 hua4 cha1 yi4
喝倒彩=he4 dao4 cai3|小时候=xiao3 shi2 hou5|变着法儿=bian4 zhe5 fa3 er2|变着法=bian4 zhe5 fa3|和药=he2 yao4
朝阳路=chao2 yang2 lu4|朝阳门=chao2 yang2 men2|朝阳门外=chao2 yang2 men2 wai4|朝阳市=chao2 yang2 shi4|朝阳区=chao2 yang2 qu1
朝阳医院=chao2 yang2 yi1 yuan4|重重地=zhong4 zhong4 de5|重重的=zhong4 zhong4 de5|九华山=jiu3 hua2 shan1|志在必得=zhi4 zai4 bi4 de2
势在必得=shi4 zai4 bi4 de2|第一场=di4 yi1 chang3|下一场=xia4 yi1 chang3|上一场=shang4 yi1 chang3|第一通=di4 yi1 tong1
脑出血=nao3 chu1 xue4|出血热=chu1 xue4 re4|出血点=chu1 xue4 dian3|出血性=chu1 xue4 xing4|出血病=chu1 xue4 bing4
工作坊=gong1 zuo4 fang1|漯河=luo4 he2|漯河市=luo4 he2 shi4|没着没落=mei2 zhao2 mei2 luo4|运转=yun4 zhuan3|旋转=xuan2 zhuan3
所得=suo3 de2|非法所得=fei1 fa3 suo3 de2
质朴=zhi4 pu3|古朴=gu3 pu3|简朴=jian3 pu3|纯朴=chun2 pu3|素朴=su4 pu3|诚朴=cheng2 pu3|浑朴=hun2 pu3|拙朴=zhuo1 pu3|敦朴=dun1 pu3|醇朴=chun2 pu3
勤朴=qin2 pu3|还款=huan2 kuan3|摊还=tan1 huan2|饱和点=bao3 he2 dian3|少不了=shao3 bu5 liao3|马尾=ma3 wei3|豆角儿=dou4 jiao3 er2
流血=liu2 xue4|出血=chu1 xue4|献血=xian4 xue4|换血=huan4 xue4|放血=fang4 xue4|相片=xiang4 pian4|褪色=tui4 se4|暴晒=bao4 shai4
房脊=fang2 ji3|沤肥=ou4 fei2|轻徭薄赋=qing1 yao2 bo2 fu4|相扑=xiang4 pu1|大相扑=da4 xiang4 pu1|应天府=ying4 tian1 fu3
率兵=shuai4 bing1|率军=shuai4 jun1|率部=shuai4 bu4|率众=shuai4 zhong4|玄参=xuan2 shen1|玄参科=xuan2 shen1 ke1|重整=chong2 zheng3|伺服=si4 fu2|伺服器=si4 fu2 qi4|上行=shang4 xing2|下行=xia4 xing2
丽水=li2 shui3|解元=jie4 yuan2|八剌=ba1 la4|剌=la4
藏传=zang4 chuan2|藏传佛教=zang4 chuan2 fo2 jiao4|藏语=zang4 yu3|藏文=zang4 wen2|藏民=zang4 min2|藏人=zang4 ren2|藏区=zang4 qu1|藏獒=zang4 ao2
藏南=zang4 nan2|藏北=zang4 bei3|藏东=zang4 dong1|藏书=cang2 shu1|朝鲜=chao2 xian3|北朝鲜=bei3 chao2 xian3|朝鲜人=chao2 xian3 ren2
朝鲜半岛=chao2 xian3 ban4 dao3|朝鲜战争=chao2 xian3 zhan4 zheng1|朝鲜语=chao2 xian3 yu3|朝鲜王朝=chao2 xian3 wang2 chao2
葛根=ge2 gen1|葛布=ge2 bu4|葛城=ge2 cheng2|僧伽=seng1 qie2|僧伽罗=seng1 qie2 luo2|甸=dian4|似=si4|佛=fo2|勒=le4|帖=tie3|尽=jin4|葛=ge3|伽=jia1|茄=qie2|泊=bo2|萎=wei3|椎=zhui1|脊=ji3|肋=lei4|囤=tun2|龈=yin2|耶=ye1|靓=liang4""".replace("\n", "|").split("|") if x)}
_GET = frozenset("彼得 乍得 塞得 圣彼得 亚得 哈得 汉得 免得了 取得 获得 赢得 难得 心得 博得 求得 夺得 应得 只得 不得 自得 贪得 摘得 荣获得 赚得 "
                 "喜得 购得 习得".split())                  # 得 is dé here
_FOR = frozenset("能 能够 必须 专 专门 曾 曾经 可 可以 会 要 将 来 并 并且 还 而 是 就 特 特地 都 也 又 去 想 愿 愿意 只 一直 正在 在 主要".split())
_GIVE = re.compile("提供|服务|准备|设计|创[造作]|做出|作出|工作|辩护|增添|着想|祈|演出|献|争取|撰|拍摄|进行|寻找|开展|举行|带来|留下|赢得|命名|打造|建造|担[忧心]|高兴|骄傲|报仇|配音|作[曲词序]|而")
_MUST = frozenset("我你他她它们您谁总都也还就必须又可才非人家")    # 你得去: děi


INSTALL_HINT = ('the Mandarin text front-end (Chinese characters) needs the optional "zh" extra: '
                'pip install "pronunciada[zh]"; without it, pass pinyin (pronunciada.phones_from_pinyin) '
                "or phones (pronunciada.core.score_phones)")


class ZhG2P(G2P):
    lang = "zh"

    def __init__(self) -> None:
        import importlib.util
        import logging

        missing = []
        for m in ("jieba", "pypinyin", "opencc"):
            try:
                if importlib.util.find_spec(m) is None:
                    missing.append(m)
            except (ImportError, ValueError):
                missing.append(m)
        if missing:
            raise ImportError(INSTALL_HINT + f" (missing: {', '.join(missing)})")
        import jieba
        from opencc import OpenCC
        from pypinyin import Style, lazy_pinyin

        logging.getLogger("jieba").setLevel(logging.ERROR)
        jieba.setLogLevel(logging.ERROR)
        jieba.initialize()
        self._jieba = jieba
        self._freq = jieba.dt.FREQ
        self._lazy = lazy_pinyin
        self._style = Style.TONE3
        self._t2s = OpenCC("t2s")
        self._s2t = OpenCC("s2t")
        self._lock = threading.Lock()   # jieba / opencc keep small mutable caches
        self.neutral: dict[str, list[int] | None] = {}
        for parts in data_lines("zh_neutral.txt"):
            if parts[0].startswith("="):
                self.neutral[parts[0][1:]] = [int(x) for x in parts[1:]]
            else:
                for w in parts:
                    self.neutral.setdefault(w, None)
        self.tw: dict[tuple[str, str], int] = {}
        for ch, py, t in data_lines("zh_tw_tones.txt"):
            self.tw[(ch, py)] = int(t)
        self._cit: dict[str, tuple[str, int]] = {}
        for w in self.neutral:              # register neutral-tone words with jieba so they stay whole
            if w not in self._freq:
                jieba.add_word(w, 50)
        for w in ("应天府", "长臂蟹", "玄参科", "八剌"):
            jieba.add_word(w, 50)
        self("你好，今天天氣很好。我們一起去公園吧！2019年")   # warm-up

    # ----------------------------------------------------------------- helpers
    def citation(self, ch: str) -> tuple[str, int]:
        """Most common single-character reading (base, tone)."""
        r = self._cit.get(ch)
        if r is None:
            p = self._lazy(ch, style=self._style, neutral_tone_with_five=True)[0]
            r = (p[:-1], int(p[-1])) if p[-1:].isdigit() else (p, 5)
            self._cit[ch] = r
        return r

    def to_simplified(self, chunk: str) -> str:
        s = self._t2s.convert(chunk)
        if len(s) != len(chunk):
            s = "".join(self._t2s.convert(c)[:1] or c for c in chunk)
        if "著" in s:
            # Taiwan-standard text writes the particle/verb 着 as 著; OpenCC t2s keeps 著.
            # Keep 著 (zhù) only inside its own words (著名, 显著, 土著 ...).
            s = "".join("着" if c == "著" and s[max(0, i - 1):i + 1] not in _ZHU and s[i:i + 2] not in _ZHU
                        else c for i, c in enumerate(s))
        return s

    def _segment(self, simp: str) -> list[str]:
        out: list[str] = []
        for w in self._jieba.lcut(simp, HMM=True):
            # 慢慢地走 -> jieba sometimes glues the adverbial 地 to the next word
            if (len(w) > 1 and w[0] in "地的" and out and len(out[-1]) >= 2 and out[-1][-1] == out[-1][-2]):
                out.append(w[0])
                w = w[1:]
            if len(w) > 1 and ("为" in w or w[1:] == "率") and w not in self._freq and w not in _WORDS:    # 蕨为, 他率: not words
                out += [x for x in re.split("([为率])", w) if x]
            else:
                out.append(w)
        return out

    def _read(self, words: list[str]) -> list[str]:
        """Pinyin per character. pypinyin reads a word that its phrase table does not hold one character at
        a time (音乐节: lè); here such a word is read by the known words it is made of (音乐 + 节)."""
        from pypinyin.constants import PHRASES_DICT as known

        out: list[str] = []
        for w in words:
            for p in [w] if len(w) < 3 or w in known or w in _WORDS else self._split(w, known):
                for q in [p] if p in _WORDS or p in known else p:           # 缅甸 is in neither table: 缅 + 甸
                    out += _WORDS[q] if q in _WORDS else self._lazy(
                        [q], style=self._style, neutral_tone_with_five=True, errors=lambda x: ["?"] * len(x))
        return out

    def _split(self, w: str, known) -> list[str]:
        """The split of w with the fewest single characters, then the fewest parts, then the most frequent words."""
        best: list = [(0, 0, 0.0, [])]
        for j in range(1, len(w) + 1):
            ways = []
            for i in range(max(0, j - 6), j):
                q = w[i:j]
                if len(q) == 1 or q in known or q in _WORDS:
                    one, parts, rare, qs = best[i]
                    ways.append((one + (len(q) == 1), parts + 1, rare - math.log(self._freq.get(q, 0) + 1), qs + [q]))
            best.append(min(ways, key=lambda x: x[:3]))
        return best[-1][3]

    # ----------------------------------------------------------------- main
    def __call__(self, text: str) -> Reference:
        warnings: list[str] = []
        with self._lock:
            phrases, trad = self._scan(text, warnings)
            words: list[Wd] = []
            for ph in phrases:
                if ph[0][0] == "latin":
                    a, b = ph[0][2]
                    words.append(Wd(text=text[a:b], span=(a, b), syls=ph[0][1]))
                else:
                    words.extend(self._phrase(ph, text, trad, warnings))
        return assemble("zh", text, words, warnings)

    def _scan(self, text: str, warnings: list[str]):
        """Split into phrases (between punctuation); each phrase is a list of segments:
        ('han', simplified, [(orig_start, orig_end, shown_char)]) or ('num', simplified, span);
        a Latin word that is read is a phrase [('latin', syllables, span)]."""
        simple = self.to_simplified(text)
        trad = simple != text
        signs, latin = {}, {}
        if not _PLAIN.fullmatch(text):
            signs = _signs(simple)
            latin = {a: (b, syls) for a, b, syls in latin_readings(text)}
        phrases: list[list] = []
        cur: list = []
        i, n = 0, len(text)
        while i < n:
            ch = text[i]
            if i in signs:
                cur.append(("num", signs[i][1], (i, signs[i][0])))
                i = signs[i][0]
            elif is_han(ch):
                j = i
                while j < n and is_han(text[j]):
                    j += 1
                chunk = text[i:j]
                simp = self.to_simplified(chunk)
                cur.append(("han", simp, [(i + k, i + k + 1, chunk[k]) for k in range(len(chunk))]))
                i = j
            elif nfkc_digit(ch) is not None and (ck := _CLOCK.match(text, i)) and (i == 0 or nfkc_digit(text[i - 1]) is None):
                h, m = int(ck[1]), int(ck[2])                      # 9:30: 九点三十
                cur.append(("num", ("两" if h == 2 else _tens(h)) + "点", (i, ck.end(1))))
                if m:
                    cur.append(("num", ("零" if m < 10 else "") + _tens(m), ck.span(2)))
                i = ck.end()
            elif nfkc_digit(ch) is not None:
                j = i
                while j < n and (nfkc_digit(text[j]) is not None or (
                        unicodedata.normalize("NFKC", text[j]) in ".,%" and j + 1 <= n and (
                        unicodedata.normalize("NFKC", text[j]) == "%" or
                        (j + 1 < n and nfkc_digit(text[j + 1]) is not None)))):
                    if unicodedata.normalize("NFKC", text[j]) == "%":
                        j += 1
                        break
                    j += 1
                tok = unicodedata.normalize("NFKC", text[i:j])
                jn = j
                while jn < n and text[jn].isspace():
                    jn += 1
                nxt = self.to_simplified(text[jn]) if jn < n else ""
                prev = self.to_simplified(text[i - 1]) if i > 0 else ""
                if "," in tok and not re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?%?", tok):
                    # a list separator, not a thousands separator: read the parts separately
                    parts = re.split(r"(,)", tok)
                    pos = i
                    for p in parts:
                        if p == ",":
                            phrases.append(cur) if cur else None
                            cur = []
                        elif p:
                            cur.append(("num", number_reading(p, nxt, prev), (pos, pos + len(p))))
                        pos += len(p)
                else:
                    after, before = self.to_simplified(text[j:j + 12]), self.to_simplified(text[max(0, i - 4):i])
                    if u := _UNIT.match(text, jn):
                        after = _UNIT_NAMES[u[0]]
                    said = number_reading(tok, nxt, prev, after, before)
                    if len(tok) > 2 and tok.isdigit() and "1" not in tok and phrases and phrases[-1][0][0] == "latin" and phrases[-1][0][2][1] == i:
                        said = "".join(_DIG[int(c)] for c in tok)               # A320: one by one (a 1 is said yī or yāo)
                    cur.append(("num", said, (i, j)))
                i = j
            elif cur and cur[-1][0] == "num" and (u := _UNIT.match(text, i)) and not text[cur[-1][2][1]:i].strip():
                cur.append(("num", _UNIT_NAMES[u[0]], u.span()))     # 5 kg: 五公斤
                i = u.end()
            elif i in latin:                                      # a phrase of its own: the tones around it stay
                phrases += [cur] if cur else []
                cur = []
                phrases.append([("latin", latin[i][1], (i, latin[i][0]))])
                i = latin[i][0]
            elif is_latin(ch):
                j = i
                while j < n and (is_latin(text[j]) or text[j] in "'-"):
                    j += 1
                warnings.append(f"skipped non-Chinese text: {text[i:j]}")
                if cur:
                    phrases.append(cur)
                cur = []
                i = j
            else:
                cat = unicodedata.category(ch)
                if not ch.isspace() and cat[0] in "PSZ" or ch in "\n\r\t":
                    if cur:
                        phrases.append(cur)
                    cur = []
                elif not ch.isspace() and cat[0] not in "PSZC":
                    warnings.append(f"skipped unsupported character: {ch}")
                i += 1
        if cur:
            phrases.append(cur)
        return phrases, trad

    def _phrase(self, segs, text: str, trad: bool, warnings: list[str]) -> list[Wd]:
        # 1. words: (simplified word, [(start, end, shown)] per char, is_number)
        wl: list[tuple[str, list[tuple[int, int, str]], bool]] = []
        for kind, simp, info in segs:
            if kind == "han":
                pos = 0
                for w in self._segment(simp):
                    wl.append((w, info[pos:pos + len(w)], False))
                    pos += len(w)
            else:
                shown = self._s2t.convert(simp) if trad else simp
                if len(shown) != len(simp):
                    shown = simp
                s, e = info
                wl.append((simp, [(s, e, c) for c in shown], True))
        # 2. syllables with pinyin and lexical tones
        syls: list[dict] = []
        pys = self._read([w for w, _, _ in wl])
        k = 0
        for wi, (w, chars, isnum) in enumerate(wl):
            for ci, ch in enumerate(w):
                p = pys[k] if k < len(pys) else None
                k += 1
                if p is None or not p[-1:].isdigit():
                    if is_han(ch):
                        warnings.append(f"no reading for character: {chars[ci][2]}")
                    continue
                base, tone = p[:-1], int(p[-1])
                if ch == "一":
                    base, tone = "yi", 1
                elif ch == "不":
                    base, tone = "bu", 4
                syls.append({"ch": ch, "w": wi, "ci": ci, "wl": len(w), "word": w, "base": base, "lex": tone,
                             "tone": tone, "alts": [], "span": chars[ci][:2], "shown": chars[ci][2]})
            if len(pys) < k:
                break
        if not syls:
            return []
        self._context(syls)
        self._tones(syls)
        return self._build(syls, wl, text, trad)

    # ----------------------------------------------------------------- context
    def _context(self, S: list[dict]) -> None:
        """Characters with several readings that the words around them decide."""
        for i, s in enumerate(S):
            c, w = s["ch"], s["word"]
            if c not in "得地率藏勒什塞长教朝为":
                continue
            p, x = S[i - 1]["ch"] if i else "", S[i + 1]["ch"] if i + 1 < len(S) else ""
            r = None
            if c == "得" and w not in self.neutral:
                if s["wl"] == 1 and p:
                    if p not in _MUST:
                        r = ("de", 5)                              # 跑得快
                    elif x and x not in "了到出奖胜救分第知以益病":
                        r = ("dei", 3)                             # 你得去
                elif s["wl"] == 2 and s["ci"] == 1 and w not in _GET and s["base"] == "de":
                    r = ("de", 5)                                  # 变得
            elif c == "地" and s["base"] == "di" and p and x and (s["wl"] == 1 or w in ("多地", "地说", "更多地")):
                more = p == "多" and i > 1 and S[i - 2]["ch"] in "越更许"
                if x not in "的上下里中是很有" and (more or p not in "场源目等这块那此各两多本外当某产片陆异"):
                    r = ("de", 5)                                  # 高兴地说
            elif c == "率" and s["wl"] == 1 and i and x and x not in "为是达高低较约超和与的最在也不及等降上下仅只可会将比有过已就都又还以偏很近变提":
                r = ("shuai", 4)                                   # 率军
            elif c == "为" and s["wl"] == 1:
                rest = "".join(y["ch"] for y in S[i + 1:i + 22])
                if x and x in "你我他她它您谁了何什此":                # 为你
                    r = ("wei", 4)
                elif not i or S[i - 1]["word"] in _FOR or _GIVE.search(rest):
                    s["alts"].append(2)                            # 为市民提供; 为 (is) cannot be ruled out
                    r = ("wei", 4)
                else:
                    r = ("wei", 2)                                 # 年代为清代
            elif c == "藏" and s["wl"] == 1 and x and x in "汉族区文语医历民地北南东獒香羌":
                r = ("zang", 4)                                    # 藏汉语
            elif c == "勒" and x not in tuple("紧死住脖索令"):
                r = ("le", 4)                                      # 加勒比
            elif c == "什" and x not in ("么", "麼"):
                r = ("shi", 2)                                     # 布什
            elif c == "塞" and s["wl"] > 1 and (x and x in "尔罗浦纳内舌" or w in ("巴塞罗那", "巴塞尔")):
                r = ("sai", 4)
            elif c == "长" and s["wl"] == 1:
                grow = x and x in "着出了得大满成高" and not (x == "了" and i and S[i - 1]["wl"] > 1)
                r = ("zhang", 3) if grow or p and p in "队部校院局厅科班组船馆厂社团连排村镇乡县区州" else ("chang", 2)
            elif w == "朝阳" and c == "朝" and i + 2 < len(S) and S[i + 2]["ch"] not in "升初下照洒东般光里的似映正刚已" and p not in tuple("着向迎在的轮"):
                r = ("chao", 2)                                    # 朝阳轮胎; 迎着朝阳 is the morning sun
            elif c == "教" and s["wl"] == 1:
                r = ("jiao", 1)
            if r:
                s["base"], s["lex"], s["tone"] = r[0], r[1], r[1]

    # ----------------------------------------------------------------- tones
    def _tones(self, S: list[dict]) -> None:
        # lexical tone of neutral-toned dictionary readings: citation tone of the same syllable
        for s in S:
            if s["lex"] == 5:
                cb, ct = self.citation(s["ch"])
                if cb == s["base"] and ct != 5:
                    s["lex"] = ct
        # neutral tone (surface)
        n = len(S)
        for i, s in enumerate(S):
            w, ci, wl, ch = s["word"], s["ci"], s["wl"], s["ch"]
            neutral = None
            if w in self.neutral:
                pat = self.neutral[w]
                if pat is None:
                    neutral = ci == wl - 1
                else:
                    t = pat[ci] if ci < len(pat) else s["lex"]
                    if t == 5:
                        neutral = True
                    else:
                        if ch not in "一不":
                            s["tone"] = t
                        neutral = False
                        s["fixed"] = True
            elif s["tone"] == 5:
                neutral = True
                if ch == "子" and wl >= 2 and ci == wl - 1 and w[ci - 1] in _ZI_FULL:
                    neutral = False
                    s["tone"] = s["lex"] = 3
            elif ch == "们" or (ch == "子" and ci == wl - 1 and wl >= 2 and w[ci - 1] not in _ZI_FULL
                                and s["base"] == "zi"):
                neutral = True
            elif ch == "得" and s["base"] == "de" and 0 < ci < wl - 1:
                neutral = True            # V得C complement
            elif ch == "不" and wl == 3 and ci == 1:
                neutral = True            # V不C potential complement / A不A
            elif ch == "一" and wl == 3 and ci == 1 and w[0] == w[2]:
                neutral = True            # 看一看
            elif (ch == "地" and wl == 1 and 0 < i < n - 1 and S[i - 1]["w"] == s["w"] - 1
                  and S[i - 1]["wl"] >= 2 and S[i + 1]["w"] == s["w"] + 1):
                s["base"], neutral = "de", True   # adverbial marker: 有效地 寻找
            elif ch == "过" and ci == 0 and wl == 1 and i > 0 and S[i - 1]["w"] == s["w"] - 1:
                s["alts"].append(5)       # aspect particle 过 (guo) vs verb guò
            if ch == "不" and wl == 1 and 0 < i < n - 1 and S[i - 1]["ch"] == S[i + 1]["ch"]:
                neutral = True            # 是不是 / 好不好 (separate words)
            if ch == "一" and wl == 1 and 0 < i < n - 1 and S[i - 1]["ch"] == S[i + 1]["ch"]:
                neutral = True
            if neutral:
                s["tone"] = 5
                s["neutral"] = True
        yibu_sandhi(S)
        freq = self._freq

        def split3(seg):                                   # A+BC (小老虎) when BC is the likelier word
            w = "".join(x["ch"] for x in seg)
            return freq.get(w[1:], 0) > freq.get(w[:2], 0)

        third_tone_sandhi(S, split3)
        after_sandhi_alts(S, self.tw)

    # ----------------------------------------------------------------- phones
    def _build(self, S: list[dict], wl, text: str, trad: bool) -> list[Wd]:
        spans = {}
        for s in S:
            wi = s["w"]
            if wi not in spans:
                chars = wl[wi][1]
                span = (min(c[0] for c in chars), max(c[1] for c in chars))
                spans[wi] = (span, text[span[0]:span[1]])
        out = build_words(S, spans)
        for w in out:                                       # 丹佛, 佛罗里达: many say fu in foreign names
            for i, y in enumerate(w.syls):
                near = w.syls[i - 1].text if i else "", w.syls[i + 1].text if i + 1 < len(w.syls) else ""
                if y.text == "佛" and any(near) and near[0] not in tuple("大活拜成念信礼仿") \
                        and near[1] not in tuple("教经祖学像法寺门道家徒心山塔音堂珠说") and len(y.phones) == 3:
                    y.phones[1].alt("", -0.7)
                    y.phones[2].alt("u", -0.7)
        return out

def build() -> G2P:
    return ZhG2P()
