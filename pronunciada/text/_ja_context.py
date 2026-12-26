"""Japanese words that Open JTalk reads wrongly, decided by the words around them (この種: シュ, not タネ)."""
from __future__ import annotations

import re

from ..reading.ja import kana_moras

_FOOD = re.compile("料理|食|カレー|味|スープ|ソース|キムチ|ラーメン|唐辛子|口|塩|スパイス|香辛料|わさび|ワサビ|韓国|タイ|物は|ものは|ものが|物が|お菓子|鍋|麺|ピザ")
_OPENS = frozenset("ドア 窓 店 お店 戸 扉 門 口 目 蓋 ふた シャッター ゲート 鍵 穴".split())
_THIS = frozenset("この その あの どの 同じ 同 各 別の ある".split())
_FEELING = frozenset("野望 夢 疑問 疑い 感情 希望 不満 期待 関心 興味 思い 印象 不安 幻想 理想 恐怖 好意 志".split())
_PLACE = frozenset("学校 大学 高校 塾 病院 ジム 教室 幼稚園 保育園 道場 会社 スクール 図書館 小学校 中学校 教会".split())
_STOMACH = ("お腹", "おなか", "腹")
_END = frozenset(("", "。", "、", "！", "？", "."))
_PARTICLE = _END | frozenset("は が を に で の も と へ や から".split())

# before a particle and not after a noun: 紙の有効活用, but ステージ上に
_ALONE = {("手", "シュ"): "テ", ("紙", "シ"): "カミ", ("上", "ジョー"): "ウエ", ("外", "ガイ"): "ソト", ("後", "コー"): "アト",
          ("考", "コー"): "カンガエ"}

# word: reading, wherever it stands
_ALWAYS = {"金星": "キンセー", "荒野": "コーヤ", "叩き": "タタキ", "月頃": "ガツゴロ", "国ご": "クニゴ", "明後日": "アサッテ", "お米": "オコメ",
           "静か": "シズカ", "歯が": "ハガ", "目と": "メト", "山や": "ヤマヤ", "星や": "ホシヤ", "背負わ": "セオワ", "背負い投げ": "セオイナゲ", "汚れる": "ヨゴレル", "汚す": "ヨゴス", "風邪薬": "カゼグスリ"}


def _reading(w: str, now: str, i: int, words: list[str], numeral: bool) -> str | None:
    """The reading of word i, or None to keep what the analyser gave (now). numeral: the word two before is a number."""
    at = lambda k: words[k] if 0 <= k < len(words) else ""  # noqa: E731
    a2, a, b, b2 = at(i - 2), at(i - 1), at(i + 1), at(i + 2)
    if w in _ALWAYS:
        return _ALWAYS[w]
    if w == "種" and now == "タネ" and a in _THIS:
        return "シュ"
    if w == "値" and now == "ネ" and a == "の":
        return "アタイ"
    if w == "環" and now == "タマキ":
        return "ワ"
    if w == "微" and now == "ホロ":
        return "ビ"
    if w == "異" and now == "コト" and b in ("を", "と"):
        return "イ"
    if w == "後" and b == "を" and b2.startswith("継"):
        return "アト"
    if w == "相" and now == "アイ" and b.startswith("変化"):
        return "ソー"
    if w == "生" and now == "セー" and b in _PARTICLE:
        return "ナマ"
    if w == "方" and now == "カタ" and b == "が" and not a.endswith(("の", "な")):
        return "ホー"
    if w == "方" and now == "ホー" and a in ("ない", "する", "いる", "た") and b == "の" and b2 in ("ため", "為"):
        return "カタ"
    if w == "辛い" and now == "ツライ" and (len(words) <= 2 or _FOOD.search("".join(words))):
        return "カライ"
    if w == "空い" and a in ("が", "も") and a2 in _STOMACH:
        return "スイ"
    if w == "空く" and a2 not in _STOMACH:
        return "アク"
    if w in ("開い", "開く") and (a in ("が", "は", "も") and a2 in _OPENS or i == 0 and len(words) <= 4):
        return "アイ" if w == "開い" else "アク"
    if w in ("通っ", "通う") and a in ("に", "へ") and a2 in _PLACE:
        return "カヨッ" if w == "通っ" else "カヨウ"
    if w == "身体" and b in _PARTICLE:
        return "カラダ"
    if w == "抱く" and a2 not in _FEELING:
        return "ダク"
    if w in ("描い", "描く", "描き") and a2 in ("絵", "漫画", "図", "字", "マンガ", "イラスト"):
        return {"描い": "カイ", "描く": "カク", "描き": "カキ"}[w]
    if w == "大分" and b not in ("県", "市", "駅", "空港", "で", "に", "から", "へ", "の"):
        return "ダイブ"
    if w == "一時" and now == "イットキ" and b == "間":
        return "イチジ"
    if w in ("五分", "八分") and now.endswith("ブ") and b not in ("五分", "の", "咲き", "目"):
        return "ゴフン" if w == "五分" else "ハップン"
    if w == "時" and now == "ジ" and b in ("が", "を", "の", "は", "と") and (a in _END or a in ("の", "は", "に", "で")):
        return "トキ"
    if w == "何" and b == "色":
        return "ナニ"
    if w == "色" and a == "何":
        return "イロ"
    if w == "色" and now == "イロ" and a in ("表示", "背景", "文字", "発光", "保護"):
        return "ショク"
    if w == "中" and now == "チュー" and a == "年" and numeral:
        return "ジュー"
    if w == "今" and b in ("シーズン", "シリーズ", "大会"):
        return "コン"
    if w == "手" and b == "工芸":
        return "シュ"
    if (w, b) == ("極", "夜"):
        return "キョク"
    if (w, a) == ("夜", "極"):
        return "ヤ"
    if w == "夜" and now == "ヨル" and (b, b2[:2]) == ("が", "明け"):
        return "ヨ"
    if w == "周" and b in ("る", "ら", "り", "れ", "ろ") or w == "周" and b == "っ":
        return "マワ"
    if w == "等" and a == "何" and b in ("か", "の"):
        return "ラ"
    if w == "心" and a in ("子供", "親", "女"):
        return "ゴコロ"
    if w == "都" and a == "全":
        return "ト"
    if w == "小" and b == "砂利":
        return "コ"
    if w == "物" and now == "ブツ" and a[-1:] in tuple("りきいべしえけせみ") and a not in _PARTICLE:
        return "モノ"
    if w == "ある日" and b == "曜日":
        return "アルニチ"
    if w == "露" and now == "アラワ" and b == "に" and b2.startswith("濡"):
        return "ツユ"
    if w == "間" and now == "アイダ" and (a2, a) == ("知ら", "ぬ"):
        return "マ"
    if w == "間" and now == "カン" and a.endswith(("もの", "の")):
        return "アイダ"
    if w == "降り" and now == "オリ" and a2 in ("雨", "雪"):
        return "フリ"
    if (w, now) in _ALONE and b in _PARTICLE - _END and (not a or a in _END or "ぁ" <= a[-1] <= "ん"):
        return _ALONE[w, now]
    if w == "陸海" and b == "軍":
        return "リクカイ"
    return None


def say(x: dict, kana: str) -> None:
    """Give a word of the analyser another reading."""
    if kana != x["pron"].replace("’", ""):
        x["pron"], x["read"], x["mora_size"] = kana, kana, len(kana_moras(kana))
        if x.get("acc", 0) > x["mora_size"]:
            x["acc"] = 0


def fix_readings(njd: list[dict]) -> list[dict]:
    """Correct the analyser's word list in place."""
    words = [x["string"] for x in njd]
    for i, x in enumerate(njd):
        now = x["pron"].replace("’", "")
        said = _reading(x["string"], now, i, words, i > 1 and njd[i - 2].get("pos_group1") == "数")
        if said:
            say(x, said)
    return njd
