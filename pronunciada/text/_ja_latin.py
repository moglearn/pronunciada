"""Latin letters inside Japanese text, written in the kana a reader says: USB -> ユーエスビー, iPhone -> アイフォーン."""
from __future__ import annotations

import re

from ._zh_ja_ko_latin import find

LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ&", (
    "エー ビー シー ディー イー エフ ジー エイチ アイ ジェー ケー エル エム エヌ オー ピー キュー アール エス ティー ユー ブイ ダブリュー "
    "エックス ワイ ゼット アンド").split()))

NAMES = {k.replace("_", " "): v for k, v in (x.split("=") for x in """
nato=ナトー nasa=ナサ opec=オペック fifa=フィファ uefa=ウエファ unesco=ユネスコ unicef=ユニセフ asean=アセアン apec=エイペック jaxa=ジャクサ jal=ジャル
lan=ラン sim=シム ram=ラム rom=ロム pin=ピン cad=キャド aids=エイズ sars=サーズ mers=マーズ covid=コビッド toeic=トーイック toefl=トーフル ielts=アイエルツ
jpeg=ジェイペグ nafta=ナフタ ecmo=エクモ ufo=ユーフォー rem=レム tv=テレビ
iphone=アイフォーン ipad=アイパッド ipod=アイポッド imac=アイマック ios=アイオーエス mac=マック macbook=マックブック macos=マックオーエス airpods=エアポッズ
apple=アップル google=グーグル youtube=ユーチューブ youtuber=ユーチューバー facebook=フェイスブック instagram=インスタグラム twitter=ツイッター whatsapp=ワッツアップ
tiktok=ティックトック line=ライン netflix=ネットフリックス amazon=アマゾン microsoft=マイクロソフト windows=ウィンドウズ office=オフィス excel=エクセル
word=ワード powerpoint=パワーポイント outlook=アウトルック teams=チームズ zoom=ズーム skype=スカイプ slack=スラック gmail=ジーメール chrome=クローム
safari=サファリ android=アンドロイド linux=リナックス wikipedia=ウィキペディア yahoo=ヤフー ebay=イーベイ paypal=ペイパル paypay=ペイペイ spotify=スポティファイ
uber=ウーバー airbnb=エアビーアンドビー tesla=テスラ intel=インテル samsung=サムスン sony=ソニー toyota=トヨタ honda=ホンダ nissan=ニッサン nintendo=ニンテンドー
playstation=プレイステーション switch=スイッチ xbox=エックスボックス disney=ディズニー starbucks=スターバックス adobe=アドビ oracle=オラクル myspace=マイスペース
nike=ナイキ adidas=アディダス gucci=グッチ ikea=イケア lego=レゴ visa=ビザ mastercard=マスターカード suica=スイカ pasmo=パスモ
wi-fi=ワイファイ wifi=ワイファイ bluetooth=ブルートゥース e-mail=イーメール email=イーメール x-ray=エックスレイ t-shirt=ティーシャツ web=ウェブ blog=ブログ
online=オンライン internet=インターネット app=アプリ apple_tv=アップルティービー jr=ジェイアール new_york=ニューヨーク los_angeles=ロサンゼルス
london=ロンドン paris=パリ hello=ハロー
""".split())}

# a code whose digit is said in English; any other digit keeps its Japanese reading (A4: エーヨン)
_CODES = {k: v for k, v in (x.split("=") for x in """
MP3=エムピースリー MP4=エムピーフォー F1=エフワン F2=エフツー F3=エフスリー A1=エーワン A1GP=エーワンジーピー G7=ジーセブン G8=ジーエイト CO2=シーオーツー
O2=オーツー H2O=エイチツーオー PS2=ピーエスツー PS3=ピーエススリー PS4=ピーエスフォー PS5=ピーエスファイブ J1=ジェイワン J2=ジェイツー J3=ジェイスリー
M1=エムワン K2=ケーツー B2B=ビートゥービー B2C=ビートゥーシー 2D=ツーディー 3D=スリーディー COVID-19=コビッドナインティーン C++=シープラスプラス C#=シーシャープ O157=オーイチゴーナナ O-157=オーイチゴーナナ
""".split())}
_CODE = re.compile("(?<![A-Za-z0-9.,-])(?:" + "|".join(re.escape(c) for c in sorted(_CODES, key=len, reverse=True)) + ")(?![A-Za-z0-9])")
_SITE = re.compile(r"(?<![A-Za-z0-9.@/-])(www\.)?([A-Za-z]+)\.(com|net|org|co\.jp|jp)(?![A-Za-z0-9/-])")
_ENDS = {"com": "コム", "net": "ネット", "org": "オーグ", "co.jp": "シーオードットジェーピー", "jp": "ジェーピー"}


def spelled(word: str) -> str:
    return "".join(LETTERS[c] for c in word.upper() if c in LETTERS)


def readings(text: str) -> list[tuple[int, int, str]]:
    """(start, end, kana) of the Latin words that are read; the others are left as they are."""
    said = [(*m.span(), _CODES[m[0]]) for m in _CODE.finditer(text)]
    for m in _SITE.finditer(text):
        if name := NAMES.get(m[2].lower()):
            said.append((*m.span(), ("ダブリュー、" * 3 if m[1] else "") + name + "ドット" + _ENDS[m[3]]))
    for x in find(text, NAMES):
        if any(a < x.end and x.start < b for a, b, _ in said):
            continue
        end = x.end + (text[x.end:x.end + 1] in ("-", "‐", "–") and text[x.end + 1:x.end + 2].isdigit())      # F-16
        if x.word == "X" and (text[x.end:x.end + 1] == "号" or text[:x.start].endswith("アポロ")):     # X or ten
            continue
        if not x.kind:
            continue
        if x.word == "Jr" and text[x.end:x.end + 1] == ".":
            said.append((x.start, x.end + 1, "ジュニア"))
        elif x.word == "GP" and re.search("[ァ-ヶー]$", text[:x.start]):
            said.append((x.start, x.end, "グランプリ"))
        elif x.kind == "letters":
            said.append((x.start, end, spelled(x.word)))
        elif x.word not in ("Jr", "jr", "Pin", "pin", "Ram", "ram", "Rom", "Lan"):
            said.append((x.start, end, NAMES[x.word.lower()]))
    return said
