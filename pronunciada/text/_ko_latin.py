"""Latin letters inside Korean text, written in the Hangul a reader says: USB -> 유에스비, iPhone -> 아이폰."""
from __future__ import annotations

import re

from ._zh_ja_ko_latin import find

LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ&", (
    "에이 비 씨 디 이 에프 지 에이치 아이 제이 케이 엘 엠 엔 오 피 큐 알 에스 티 유 브이 더블유 엑스 와이 제트 앤").split()))
# one digit after letters is said in English (A4 에이포, MP3 엠피쓰리, H5N1); longer numbers are Sino-Korean (F-16)
DIGITS = "제로 원 투 쓰리 포 파이브 식스 세븐 에잇 나인".split()

NAMES = {k.replace("_", " "): v.replace("_", " ") for k, v in (x.split("=") for x in """
nato=나토 nasa=나사 opec=오펙 fifa=피파 unesco=유네스코 unicef=유니세프 asean=아세안 apec=에이펙 kaist=카이스트 kotra=코트라 posco=포스코
lan=랜 sim=심 ram=램 rom=롬 pin=핀 cad=캐드 aids=에이즈 sars=사스 mers=메르스 covid=코비드 toeic=토익 toefl=토플 ielts=아이엘츠 jpeg=제이펙 nafta=나프타
ecmo=에크모 rem=렘 brics=브릭스 tv=티비 cctv=씨씨티비 mtv=엠티비
iphone=아이폰 ipad=아이패드 ipod=아이팟 imac=아이맥 ios=아이오에스 mac=맥 macbook=맥북 macos=맥오에스 airpods=에어팟
apple=애플 google=구글 youtube=유튜브 youtuber=유튜버 facebook=페이스북 instagram=인스타그램 twitter=트위터 whatsapp=왓츠앱 tiktok=틱톡 line=라인
netflix=넷플릭스 amazon=아마존 microsoft=마이크로소프트 windows=윈도우 office=오피스 excel=엑셀 word=워드 powerpoint=파워포인트 outlook=아웃룩 teams=팀즈
zoom=줌 skype=스카이프 slack=슬랙 gmail=지메일 chrome=크롬 safari=사파리 android=안드로이드 linux=리눅스 wikipedia=위키피디아 yahoo=야후 ebay=이베이
paypal=페이팔 spotify=스포티파이 uber=우버 airbnb=에어비앤비 tesla=테슬라 intel=인텔 samsung=삼성 hyundai=현대 kakao=카카오 kakaotalk=카카오톡 naver=네이버
sony=소니 toyota=도요타 honda=혼다 nissan=닛산 nintendo=닌텐도 playstation=플레이스테이션 xbox=엑스박스 disney=디즈니 starbucks=스타벅스 adobe=어도비
oracle=오라클 myspace=마이스페이스 nike=나이키 adidas=아디다스 gucci=구찌 ikea=이케아 lego=레고 visa=비자
wi-fi=와이파이 wifi=와이파이 bluetooth=블루투스 e-mail=이메일 email=이메일 x-ray=엑스레이 web=웹 blog=블로그 online=온라인 internet=인터넷 app=앱
jr=주니어 k-pop=케이팝 kpop=케이팝 new_york=뉴욕 london=런던 paris=파리 hello=헬로 apple_tv=애플티비
""".split())}

_CODES = {"3D": "쓰리디", "2D": "투디", "4D": "포디", "B2B": "비투비", "B2C": "비투씨", "P2P": "피투피", "C++": "씨플플", "C#": "씨샵", "O157": "오일오칠", "O-157": "오일오칠", "Tom & Jerry": "톰앤제리"}
_CODE = re.compile("(?<![A-Za-z0-9.,-])(?:" + "|".join(map(re.escape, _CODES)) + ")(?![A-Za-z0-9])")
_SITE = re.compile(r"(?<![A-Za-z0-9.@/-])(www\.)?([A-Za-z]+)\.(com|net|org|co\.kr|kr)(?![A-Za-z0-9/-])")
_ENDS = {"com": "닷컴", "net": "닷넷", "org": "닷오알지", "co.kr": "닷씨오닷케이알", "kr": "닷케이알"}


def spelled(word: str) -> str:
    word = word.upper()
    if word.endswith("TV"):                                  # HDTV: 에이치디티비
        return spelled(word[:-2]) + "티비"
    return "".join(LETTERS[c] for c in word if c in LETTERS)


def readings(text: str) -> list[tuple[int, int, str]]:
    """(start, end, Hangul) of the Latin words that are read, with a digit that belongs to them; the others are left as they are."""
    said = [(*m.span(), _CODES[m[0]]) for m in _CODE.finditer(text)]
    for m in _SITE.finditer(text):
        if name := NAMES.get(m[2].lower()):
            said.append((*m.span(), ("더블유더블유더블유닷" if m[1] else "") + name + _ENDS[m[3]]))
    for x in find(text, NAMES):
        if not x.kind or any(a < x.end and x.start < b for a, b, _ in said):
            continue
        if x.word == "X" and re.search("(?:Apollo|아폴로) ?$", text[:x.start]):          # X or ten
            continue
        end = x.end
        if x.word == "Jr":
            if text[end:end + 1] == ".":
                said.append((x.start, end + 1, NAMES["jr"]))
            continue
        hangul = spelled(x.word) if x.kind == "letters" or x.word == "JR" else NAMES[x.word.lower()]
        if x.kind == "letters" and re.match(r"\d(?![\d.,]*\d)", text[end:]):
            hangul += DIGITS[int(text[end])]
            end += 1
        elif re.match(r"[-‐–]\d", text[end:]):                                            # F-16
            end += 1
        said.append((x.start, end, hangul))
    return said
