"""Japanese words the analyser takes apart or reads wrongly, found in the written text: towns (金武町: キンチョウ),
readings the writer gives in brackets (浴衣（ゆかた）) and spellings it does not know (立ち上って: 立ち上がって)."""
from __future__ import annotations

import re
from functools import lru_cache
from importlib import resources

_KANJI = "\u4e00-\u9fff々ヶケ"

# written: what the analyser is given in its place. Katakana stays as it is.
_SPELLED = [(re.compile(a), b) for a, b in (
    ("(?<!大人[・、と／/])小人(?!料金|運賃|用|[・、と／/]?大人|[ 　]*[0-9０-９]|[のは]?[0-9０-９]+円)", "コビト"),
    ("(?<!相)互に", "互いに"), ("床板", "ユカイタ"), ("斉合性", "整合性"), ("(?<=[ぁ-ん一-鿿])許り", "ばかり"), ("大屋根", "オオヤネ"),
    ("西軍", "セーグン"), ("有様", "ありさま"), ("(?<![一-鿿])国中(?=[のにをがで])", "クニジュー"), ("就活生", "シュウカツセー"),
    ("大(?:うそ|嘘)", "オオウソ"), ("どん欲", "貪欲"), ("育メン", "イクメン"),
    ("陽イオン", "ヨーイオン"), ("陰イオン", "インイオン"), ("鋼製", "コーセー"), ("導関数", "ドーカンスウ"), ("超常", "チョージョー"),
    ("(?<=的)安定性", "アンテーセー"), ("点(?=け[るたてなまよばれ])", "つ"), ("廻り道", "回り道"), ("(?<![一-鿿])録り", "撮り"),
    ("石垣島", "イシガキジマ"), ("矢張り?", "やはり"), ("俄か", "にわか"), ("(?<![一-鿿])庭内", "テーナイ"), ("越前", "エチゼン"),
    ("黒犬", "クロイヌ"), ("(?<=生き)かた(?=[をがはもにので])", "方"), ("(?<=[しえりき])来った", "きたった"),
    ("(?<=[ぁ-ん])来ら(?=[ざずぬん])", "きたら"), ("然ら(?=[ばざずし])", "しから"), ("集っ(?=[てた])", "集まっ"), ("高だか", "高々"),
    ("西安", "セーアン"), ("蘭州", "ランシュウ"), ("海口市", "カイコーシ"), ("(?<=[右左])前方", "ゼンポー"), ("陰陽師", "オンミョージ"),
    ("十日市場", "トオカイチバ"), ("能働", "能動"), ("既約", "キヤク"), ("乾ドック", "カンドック"), ("大(?=ケガ|けが|怪我)", "オオ"),
    ("(?<=[日週月年])中(?=って)", "チュウ"), ("品(?=[のが][良よ]い)", "ヒン"), ("防氷", "ボーヒョー"), ("相対立", "ソータイリツ"),
    ("(?<=を)有(?=[っつち])", "持"), ("今流行(?=の|り)", "今はやり"), ("二三四", "ニサンシ"),
    ("所謂", "いわゆる"), ("灯り", "アカリ"), ("デカ盛り", "デカモリ"), ("(?<=と)口(?=をはさ|を挟)", "クチ"), ("(?<![一-鿿])実(?=を[いゆ言]う)", "ジツ"), ("人(?=いな)",
    "ヒト"), ("(?<![一-鿿])多(?=から|と一|の一|即)", "タ"), ("否(?=、)", "イナ"), ("真実在", "シンジツザイ"), ("(?<=[だの])はいい(?=が|けど)", "ワイイ"), ("中間者",
    "チューカンシャ"), ("(?<=を)明に(?=[すしせ])", "アキラカニ"), ("(?<=し)店(?=出)", "ミセ"), ("幸(?=の薄|薄)", "サチ"), ("(?<![一-鿿])屈(?=[しせす])", "クッ"), ("物力",
    "ブツリョク"), ("(?<=約束の)下(?=[にで])", "モト"), ("一日家(?=[にで])", "一日イエ"), ("掠(?=[わい])", "さら"), ("(?<![一-鿿])放っ(?=て[おとくけ])", "ほうっ"),
    ("(?<=最先端を)行(?=っ)", "い"), ("転手古舞", "テンテコマイ"), ("水(?=ギョウザ|餃子)", "スイ"), ("無上命法", "ムジョーメーホー"), ("飛ばっちり", "とばっちり"),
    ("(?<![一-鿿])大事(?=に(?:なっ|なる|なり|発展))", "オーゴト"), ("(?<![一-鿿])魚(?=ばかり)", "サカナ"), ("長ズボン", "ナガズボン"), ("(?<![一-鿿])間もな(?=[いく])",
    "まもな"), ("(?<![一-鿿])間に(?=合|あ[いうえおわっ])", "まに"), ("仕合せ者", "シアワセモノ"), ("他我", "タガ"))]
_UP = re.compile("(立ち|起き|浮き|舞い|飛び|盛り|沸き|湧き|出来|召し|震え|跳ね|晴れ|でき)(上)(?=[らりるれろっ])")
_SMOKE = re.compile("煙|湯気|香|匂|臭|炎|蒸気")

_GIVEN = re.compile(f"([{_KANJI}]+)[（(]([ぁ-んー]{{1,14}})[）)]")
_REMARK = frozenset("など たち のみ とも まで だけ ほか または もしくは および あるいは かな わら いわゆる つまり すなわち ただし "
                    "から より ごろ ころ くらい ぐらい ほど いか いじょう いない みまん くん ちゃん さん さま うち ただ また".split())
_AFTER = "役場|役所|議会|民|長|立|内|営|産|出身|在住|公式|教育|生まれ|大字"


@lru_cache(1)
def _towns() -> tuple[re.Pattern, dict[str, list[tuple[str, str]]]]:
    said: dict[str, list[tuple[str, str]]] = {}
    lines = resources.files("pronunciada").joinpath("data/lex/ja_towns.txt").read_text(encoding="utf-8").splitlines()
    for line in lines:
        if line and line[0] != "#":
            pref, *names = line.split()
            for name, kana in zip(names[::2], names[1::2]):
                said.setdefault(name, []).append((pref, kana))
    pat = "|".join(sorted(said, key=len, reverse=True))
    return re.compile(f"(?:(?<![{_KANJI}])|(?<=[都道府県郡]))(?:{pat})(?:(?![{_KANJI}])|(?={_AFTER}))"), said


def long_vowels(kana: str) -> str:
    """コウセイ -> コーセー"""
    return re.sub("(?<=[エケセテネヘメレゲゼデベペ])イ", "ー", re.sub("(?<=[オコソトノホモヨロゴゾドボポョ])ウ", "ー", kana))


def _kana(text: str) -> str:
    return long_vowels("".join(chr(ord(c) + 96) if "ぁ" <= c <= "ん" else c for c in text))


def said(text: str, last_word, given: dict[str, str]) -> list[tuple[int, int, str]]:
    """(start, end, what to read there). last_word(kanji): its last word and how the analyser reads that in hiragana.
    Words whose bracket is dropped go into given, with their katakana: in a sentence the analyser may read them otherwise."""
    out = []
    for m in _GIVEN.finditer(text):
        if m[2] in _REMARK:
            continue
        word, read = last_word(m[1])
        if m[2] == read:                                      # 東京都庁（とちょう）: the bracket is for the last word
            given[word] = _kana(m[2])
            out.append((m.end(1), m.end(), ""))
        elif len(m[2]) >= len(m[1]):
            out.append((*m.span(), _kana(m[2])))
    if any(c in text for c in "市区町村"):
        pat, names = _towns()
        for m in pat.finditer(text):
            before = [k for p, k in names[m[0]] if re.search(p + f"(?:[{_KANJI}]{{1,5}}郡)?$", text[:m.start()])]
            every = {k for _, k in names[m[0]]}
            if before or len(every) == 1 and "*" not in every:
                out.append((*m.span(), before[0] if before else every.pop()))
    out += [(*m.span(), new) for pat, new in _SPELLED for m in pat.finditer(text)]
    if not _SMOKE.search(text):
        out += [(*m.span(2), "上が") for m in _UP.finditer(text)]
    keep: list[tuple[int, int, str]] = []
    for x in out:
        if not any(a < x[1] and x[0] < b for a, b, _ in keep):
            keep.append(x)
    return keep
