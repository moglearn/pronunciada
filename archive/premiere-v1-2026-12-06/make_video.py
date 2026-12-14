"""Render the overview film (docs/assets/demo.mp4, about 60 s, 1920x1080, 60 frames per second).

    pip install playwright          # drives the installed Google Chrome
    python scripts/graphics/make_video.py                  # the film
    python scripts/graphics/make_video.py --sheet out.jpg  # a contact sheet of still frames
    python scripts/graphics/make_video.py --still 41.5 out.png
    python scripts/graphics/make_video.py --draft out.mp4 --scale 1    # a quick render to another path

The film is one HTML page whose whole state is a function of time: every motion is a paused
Web Animation, and `seek(t)` moves all of them to second t. Each frame is seeked and
screenshotted (several browser processes share the frames), so the motion is exact however slow
the machine is.

It follows one learner recording from the sentence to its word scores, the sounds of the word
that was flagged and the coaching tip, then shows the command line, the 10 languages, tones
and stress on two more recordings, the architecture, size and speed, the results against Azure,
and the logo. The first and last frames are full pictures, because players show them before and after the film. Every number is read from results/ and from the samples' own output; nothing is
typed in by hand. The sound is film_sound.py: synthesized music under the real recordings.
A copy of the film and a cover frame go to site/assets/.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

from common import ROOT, font_css
from make_charts import english, speed, table, zipa
from make_logo import SHAPE, wordmark

OUT = ROOT / "docs/assets/demo.mp4"
SITE = ROOT / "site/assets"
SAMPLES = ROOT / "site/samples"
FPS = 60
WORKERS = 6
MAX_MB = 9.5
COVER_AT = 4.2                       # frame used as the cover image on the site
# the film's timeline, in seconds; scene changes sit on the beats of film_sound.py (120 per minute)
T = {"len": 59.5, "v1": 0.6, "scores": 2.95, "flag": 3.6, "s2": 5.0, "v2": 5.3, "tiles": 5.9, "tip": 8.2, "expert": 10.1,
     "title": 12.0, "code": 14.5, "langs": 20.0, "tone": 24.0, "v3": 24.4, "stress": 27.5, "v4": 28.1, "arch": 30.0,
     "device": 34.0, "nums": 36.0, "race": 38.5, "go": 38.9, "stats": 42.0, "bylang": 45.8, "bars": 49.4, "calm": 52.0, "close": 55.5}
PINYIN = {"我": "wǒ", "家": "jiā", "有": "yǒu", "四": "sì", "口": "kǒu", "人": "rén"}
LANGS = {"en": "English", "zh": "Mandarin", "ja": "Japanese", "es": "Spanish", "fr": "French", "de": "German", "it": "Italian",
         "pt": "Portuguese", "ru": "Russian", "ko": "Korean"}


def sample(key: str) -> dict:
    return json.loads((SAMPLES / f"{key}.json").read_text(encoding="utf-8"))["result"]


def levels(key: str, a0: float, a1: float, n: int) -> list[float]:
    audio, sr = sf.read(str(SAMPLES / f"{key}.mp3"), dtype="float32", always_2d=True)
    mono = audio.mean(axis=1)
    edges = np.linspace(a0, a1, n + 1)
    lv = np.array([np.abs(mono[int(a * sr):max(int(b * sr), int(a * sr) + 1)]).max() for a, b in zip(edges, edges[1:])])
    return [round(float(v), 3) for v in (lv / lv.max()) ** 0.7]


def voices() -> list[dict]:
    """The stretch of each recording that is heard, and the second of the film it starts at."""
    one, zh, two = sample("en-learner-1"), sample("zh-learner-1"), sample("en-learner-2")
    low = next(w for w in one["words"] if w["prob"] < 0.5)
    reg = next(w for w in two["words"] if w["prob"] < 0.5)
    return [
        {"key": "en-learner-1", "at": T["v1"], "start": one["words"][0]["start"] - 0.25, "end": one["words"][-1]["end"] + 0.3},
        {"key": "en-learner-1", "at": T["v2"], "start": low["start"] - 0.03, "end": low["end"] + 0.2},
        {"key": "zh-learner-1", "at": T["v3"], "start": zh["words"][0]["start"] - 0.2, "end": zh["words"][-1]["end"] + 0.2},
        {"key": "en-learner-2", "at": T["v4"], "start": reg["start"] - 0.06, "end": reg["end"] + 0.2},
    ]


def data() -> dict:
    one, zh, two = sample("en-learner-1"), sample("zh-learner-1"), sample("en-learner-2")
    v = voices()
    low = next(w for w in one["words"] if w["prob"] < 0.5)
    reg = next(w for w in two["words"] if w["prob"] < 0.5)
    counts = [[r[0]] + [int(x) for x in r[1:7]] for r in table("By language:")]
    quiet = json.loads((ROOT / "results/tables/learner_benchmark_cost/quiet/pronunciada-int8__t4.json").read_text(encoding="utf-8"))
    ph = next(r for r in english() if r["label"] == "Phoneme")
    ours_s, azure_s, clip_s = speed()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    terminal = re.search(r"<summary>Output as text</summary>\s*```text\n(.*?)```", readme, re.S).group(1).rstrip("\n").split("\n")
    command = re.search(r"^pronunciada check .*$", readme, re.M).group(0)
    return {
        "T": T, "a0": v[0]["start"], "dur": v[0]["end"] - v[0]["start"],
        "levels": levels("en-learner-1", v[0]["start"], v[0]["end"], 120),
        "glyph": levels("en-learner-1", v[0]["start"], v[0]["end"], 18),
        "words": [{"text": w["text"], "prob": w["prob"], "start": w["start"], "end": w["end"]} for w in one["words"]],
        "low": {"text": low["text"], "prob": low["prob"], "start": low["start"], "end": low["end"], "phones": [{"ipa": p["ipa"], "prob": p["prob"], "heard": p["heard"]} for p in low["phones"]]},
        "tip": one["tips"][0]["text"],
        "zh": {"a0": v[2]["start"], "syl": [{"text": s["text"], "pinyin": PINYIN[s["text"]], "start": s["start"], "exp": s["tone_expected"],
                                             "heard": s["tone_heard"], "low": s["tone_prob"] < 0.5} for w in zh["words"] for s in w["syllables"]]},
        "reg": {"a0": v[3]["start"], "start": reg["start"], "stress": [s["start"] for s in reg["syllables"]], "tip": two["tips"][0]["text"]},
        "command": command, "terminal": terminal,
        "langs": [{"name": LANGS[c[0]], "n": c[1], "ahead": c[2], "behind": c[6]} for c in counts],
        "bars": {"ours": ph["ours"][0], "azure": ph["azure"][0], "zipa": zipa()[0]["azure"][0]},
        "mb": round(next(w["mb"] for w in quiet["weight_files"] if w["file"].startswith("model"))), "ms": round(quiet["p50_s"] * 1000),
        "speed": {"ours": ours_s, "azure": azure_s, "clip": round(clip_s)},
        "shape": list(SHAPE), "name": wordmark("#000000", with_mark=False),
    }


def cues() -> dict:
    """The seconds at which the sound marks something on screen."""
    return {
        "title": T["title"], "stats": T["stats"], "calm": T["calm"], "close": T["close"], "quiet": (T["tone"], T["arch"]),
        "ticks": [T["scores"] + i * 0.07 for i in range(8)] + [T["tiles"] + 1.0 + k * 0.1 for k in range(4)] + [T["code"] + 3.9 + i * 0.1 for i in range(5)]
                 + [T["langs"] + 0.5 + i * 0.25 for i in range(10)] + [T["arch"] + 0.15 + i * 0.12 for i in range(6)]
                 + [T["device"], T["device"] + 0.5, T["device"] + 1.0, T["go"] + 0.33, T["go"] + 2.34],
        "runs": [(T["stats"] + 1.0, T["stats"] + 1.9, 12), (T["nums"] + 0.1, T["nums"] + 0.9, 9)],
        "whooshes": [4.85, T["code"], T["langs"], T["tone"], T["stress"], T["arch"], T["device"], T["nums"], T["race"], T["bylang"] + 0.4, T["bars"]],
        "risers": [(T["title"], 1.7), (T["stats"], 1.9), (T["close"], 1.5)],
    }


def sound(path: Path) -> None:
    from film_sound import soundtrack
    soundtrack(path, T["len"], voices(), cues())


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><style>__FONTS__
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1920px;height:1080px;overflow:hidden;background:#fdfcfc;color:#0b0b0c;font-family:'Geist','Inter','PingFang SC','Hiragino Sans','Apple SD Gothic Neo',sans-serif;-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
i,em,u{font-style:normal;text-decoration:none}
.glow{position:absolute;width:1700px;height:1700px;border-radius:50%}
#g1{left:860px;top:-900px;background:radial-gradient(closest-side,rgba(29,78,216,.10),rgba(29,78,216,0))}
#g2{left:-660px;top:400px;background:radial-gradient(closest-side,rgba(14,165,160,.10),rgba(14,165,160,0))}
.sc{position:absolute;inset:0;opacity:0}
.part{position:absolute;inset:0}
.c{position:absolute;left:0;right:0;text-align:center}
.grad{background:linear-gradient(90deg,#1d4ed8,#0ea5a0);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent}
.blue{color:#1d4ed8}
.cap{position:absolute;left:0;right:0;text-align:center;font-size:38px;letter-spacing:-.012em;color:#6b6661}
.src{position:absolute;left:0;right:0;text-align:center;font-size:23px;color:#8c8782}
.h{position:absolute;left:0;right:0;text-align:center;font-size:68px;font-weight:300;letter-spacing:-.035em;line-height:1.12}
.sub{position:absolute;left:0;right:0;text-align:center;font-size:28px;color:#8c8782}
.wd{display:inline-block;white-space:pre}
/* 1: the recording */
#sent{top:286px;font-size:92px;font-weight:300;letter-spacing:-.04em;line-height:1.15;white-space:nowrap}
.sw{display:inline-block;position:relative;margin:0 15px}
.sw .k{color:#0b0b0c}
.sw .g{position:absolute;left:0;top:0;opacity:0}
.sw .p{position:absolute;left:50%;top:132px;translate:-50% 0;font:400 32px 'Geist Mono',monospace;letter-spacing:0;color:#8c8782;opacity:0}
#wv i{position:absolute;width:5px;border-radius:3px;background:#cfcac4}
#ph{position:absolute;left:-1px;top:530px;width:2px;height:280px;background:#1d4ed8;opacity:0}
/* 2: the sounds of one word */
#bw{position:absolute;font-size:260px;font-weight:300;letter-spacing:-.04em;line-height:1;white-space:nowrap;transform-origin:0 0;opacity:0}
#bw .seg{display:inline-block;position:relative}
#bw .seg>span{display:block}
#bw .so{position:absolute;left:0;right:0;top:0;text-align:center;opacity:0;white-space:nowrap;font-family:'Inter',sans-serif;letter-spacing:-.02em}
#bw .sx{display:inline-block;position:relative}
#bw .sx span{display:block}
#bw .sx .new{position:absolute;left:-.25em;right:-.25em;top:0;text-align:center;opacity:0}
.trk{position:absolute;width:180px;height:6px;border-radius:3px;background:#e7e2dd;overflow:hidden;opacity:0}
.trk b{position:absolute;left:0;top:0;bottom:0;border-radius:3px;background:#0b0b0c;width:0}
.trk.low b{background:linear-gradient(90deg,#1d4ed8,#0ea5a0)}
.pn{position:absolute;width:300px;text-align:center;font:400 40px 'Geist Mono',monospace;opacity:0}
.px{position:absolute;width:300px;text-align:center;font-size:27px;color:#6b6661;opacity:0;font-family:'Inter','Geist',sans-serif}
#dot{position:absolute;width:46px;height:46px;border-radius:50%;background:linear-gradient(135deg,#1d4ed8,#0ea5a0);opacity:0}
#tipl{top:770px;font-size:25px;color:#8c8782;opacity:0}
#tip{top:810px;font-size:48px;font-weight:300;letter-spacing:-.025em;line-height:1.2}
#exp{top:940px;font-size:30px;color:#6b6661;opacity:0}
/* 3 and 11: the logo */
.lock i{position:absolute;background:#0b0b0c}
.lock .dot{background:linear-gradient(135deg,#1d4ed8,#0ea5a0)}
.lock .nm{position:absolute}.lock .nm svg{height:100%;display:block}
/* 4: the command line */
#win{position:absolute;left:190px;top:146px;width:1540px;height:712px;border-radius:22px;background:#0b0b0c;box-shadow:0 44px 90px rgba(11,11,12,.2);overflow:hidden;color:#e8e9ee}
#win .bar{height:50px;display:flex;align-items:center;gap:10px;padding:0 20px;border-bottom:1px solid rgba(255,255,255,.08)}
#win .bar i{width:13px;height:13px;border-radius:50%;background:rgba(255,255,255,.2)}
#term{position:absolute;left:46px;top:78px;font:400 27.5px/41px 'Geist Mono','Menlo',monospace;white-space:pre}
#term .ln{height:41px}
#term .dim{color:rgba(255,255,255,.5)}
#term .flag{color:#7db8ff}
#term .ok{color:#5eead4}
#term .cur{display:inline-block;width:15px;height:31px;background:#e8e9ee;vertical-align:-5px;margin-left:1px}
#ways{position:absolute;left:0;right:0;top:912px;display:flex;justify-content:center}
#ways span{padding:0 38px;font-size:31px;letter-spacing:-.012em;border-left:1px solid #dcd7d2;line-height:1.3}
#ways span:first-child{border-left:0}
/* 5: languages */
#ln span{position:absolute;width:340px;text-align:center;font-size:68px;font-weight:300;letter-spacing:-.02em;color:#cfcac4}
#ln span b{position:absolute;left:0;right:0;top:0;font-weight:300;color:#0b0b0c;opacity:0}
/* 6: tones and stress */
.zc{position:absolute;top:404px;width:230px;text-align:center;font-size:164px;font-weight:300;line-height:1.1}
.zc .g{position:absolute;left:0;right:0;top:0;opacity:0;color:#1d4ed8}
.zt{position:absolute;top:286px;width:140px;height:84px;overflow:visible}
.zt path{fill:none;stroke-width:5;stroke-linecap:round;stroke-linejoin:round}
.zp{position:absolute;top:606px;width:230px;text-align:center;font-size:40px;font-weight:300;color:#8c8782}
.zn{position:absolute;top:686px;width:250px;margin-left:-10px;text-align:center;font-size:28px;line-height:1.45;color:#6b6661;opacity:0}
.zn b{font-weight:400;color:#1d4ed8}
#syl{top:388px;font-size:210px;font-weight:300;letter-spacing:-.04em;line-height:1.1}
#syl span{display:inline-block;position:relative}
#syl span u{position:absolute;left:0;top:0;opacity:0}
#syl em{color:#cfcac4;margin:0 .05em}
.mk{position:absolute;top:318px;width:40px;height:40px;border-radius:50%;opacity:0}
.mk.exp{border:3px solid #0b0b0c}
.mk.got{background:linear-gradient(135deg,#1d4ed8,#0ea5a0)}
#key{top:676px;font-size:27px;color:#6b6661}
#key i{display:inline-block;width:20px;height:20px;border-radius:50%;vertical-align:-2px;margin:0 12px 0 34px}
#tip6{top:794px;font-size:44px;font-weight:300;letter-spacing:-.022em;line-height:1.2}
/* 7: architecture */
.cd{position:absolute;top:400px;width:240px;height:260px;border-radius:26px;background:#fff;border:1px solid #e2ddd8;box-shadow:0 14px 34px rgba(11,11,12,.05);opacity:0}
.cd svg{position:absolute;left:28px;top:44px}
.cd b{position:absolute;left:0;right:0;bottom:32px;text-align:center;font-weight:500;font-size:28px;letter-spacing:-.012em}
.cd.io{background:#f6f3f0;box-shadow:none}.cd.io b{font-weight:400}
.cd.zipa{background:#0b0b0c;border-color:#0b0b0c;color:#fff;box-shadow:0 18px 40px rgba(11,11,12,.22)}
.cd.zipa b{font-size:32px;letter-spacing:.02em}
.chip{position:absolute;width:240px;height:84px;border-radius:20px;display:flex;align-items:center;justify-content:center;font-size:27px;font-weight:500;background:#fff;border:1px solid #e2ddd8;box-shadow:0 14px 34px rgba(11,11,12,.05);opacity:0}
.chip.io{background:#f6f3f0;box-shadow:none;font-weight:400}
#region{position:absolute;border-radius:38px;background:rgba(29,78,216,.045);border:1px solid rgba(29,78,216,.16);opacity:0}
#region b{position:absolute;left:34px;top:28px;font-size:24px;font-weight:500;color:#1d4ed8}
#frozen{position:absolute;display:flex;align-items:center;justify-content:center;gap:11px;font-size:25px;color:#6b6661;opacity:0}
#wires{position:absolute;left:0;top:0}
#wires path{fill:none;stroke:#8c8782;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1;stroke-dashoffset:1}
#wires polygon{fill:#6b6661;opacity:0}
/* 8: on the device */
.no{font-size:190px;font-weight:300;letter-spacing:-.05em;line-height:1.12}
#stay{top:728px;font-size:52px;font-weight:300;letter-spacing:-.025em;line-height:1.2}
.big{position:absolute;top:262px;width:800px;text-align:center;font-size:320px;font-weight:300;letter-spacing:-.055em;line-height:1;font-variant-numeric:tabular-nums}
.big small{font-size:112px;letter-spacing:-.03em;color:#8c8782;margin-left:18px}
.bigl{position:absolute;top:620px;width:800px;text-align:center;font-size:40px;color:#6b6661}
.rr{position:absolute;left:240px;right:240px;height:180px;opacity:0}
.rr .who{position:absolute;left:0;top:0;font-size:46px;letter-spacing:-.022em}
.rr .of{position:absolute;left:0;top:64px;font-size:28px;color:#8c8782}
.rr .tm{position:absolute;right:0;top:-18px;font-size:104px;font-weight:300;letter-spacing:-.045em;font-variant-numeric:tabular-nums;color:#8c8782}
.rr .tm small{font-size:46px;letter-spacing:-.02em;margin-left:10px}
.rr .tk{position:absolute;left:0;right:0;top:132px;height:20px;border-radius:10px;background:#ebe7e3;overflow:hidden}
.rr .tk b{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:10px;background:#b9b3ad}
.rr.own .tk b{background:linear-gradient(90deg,#1d4ed8,#0ea5a0)}
.rr.own .tm{color:#0b0b0c}
/* 9: results */
#dots i{position:absolute;width:46px;height:46px;border-radius:50%;background:#e4dfda;transform-origin:0 0;scale:0}
.lg{position:absolute;top:764px;width:480px;text-align:center;opacity:0}
.lg b{display:block;font-size:116px;font-weight:300;letter-spacing:-.045em;line-height:1;font-variant-numeric:tabular-nums}
.lg span{display:block;margin-top:12px;font-size:32px;color:#6b6661}
.ro{position:absolute;font-size:35px;letter-spacing:-.015em;opacity:0}
.ro b{position:absolute;left:230px;top:3px;font:400 29px 'Geist Mono',monospace;color:#8c8782;white-space:nowrap}
#key2{top:934px;font-size:27px;color:#6b6661;opacity:0}
#key2 i{display:inline-block;width:22px;height:22px;border-radius:50%;vertical-align:-3px;margin:0 12px 0 40px}
.br{position:absolute;left:240px;right:240px;height:130px;opacity:0}
.br .who{position:absolute;left:0;top:26px;font-size:44px;letter-spacing:-.022em}
.br .who small{display:block;font-size:26px;color:#8c8782;letter-spacing:0;margin-top:4px}
.br .bar{position:absolute;left:400px;top:42px;height:26px;border-radius:13px;background:#cfcac4;width:0}
.br.own .bar{background:linear-gradient(90deg,#1d4ed8,#0ea5a0)}
.br .num{position:absolute;right:0;top:0;font-size:104px;font-weight:300;letter-spacing:-.045em;font-variant-numeric:tabular-nums;color:#8c8782}
.br.own .num{color:#0b0b0c}
/* 10 and 11 */
#sota{top:330px;font-size:104px;font-weight:300;letter-spacing:-.042em;line-height:1.14}
#open{top:650px;font-size:50px;font-weight:300;letter-spacing:-.022em;color:#8c8782;opacity:0}
#open b{font-weight:300;color:#0b0b0c}
#endh{top:540px;font-size:52px;font-weight:300;letter-spacing:-.03em;line-height:1.2}
#endh .tail{color:#8c8782}
#pip{position:absolute;left:50%;top:700px;translate:-50% 0;height:88px;padding:0 46px;border-radius:18px;background:#0b0b0c;color:#f2f2f4;display:flex;align-items:center;font:400 33px 'Geist Mono',monospace;white-space:nowrap;opacity:0}
#pip span{color:rgba(255,255,255,.45);margin-right:16px}
#links{top:852px;font:400 28px 'Geist Mono',monospace;color:#6b6661;opacity:0}
#links span{margin:0 28px}
</style></head><body>
<div class="glow" id="g1"></div><div class="glow" id="g2"></div>

<div class="sc" id="s1"><div class="src" style="top:168px">Learner recording, speechocean762 test set</div>
  <div class="c" id="sent"></div><div id="wv"></div><div id="ph"></div>
  <div class="cap" id="cap1" style="top:934px">Each word gets the probability that a human rater would accept it.</div></div>

<div class="sc" id="s2"><div class="cap" id="cap2" style="top:92px">Every sound in the word gets one too.</div>
  <div id="bw"></div><div id="dot"></div><div id="labels"></div>
  <div class="c" id="tipl">Coaching tip</div><div class="c" id="tip"></div>
  <div class="c" id="exp">The corpus's expert annotators marked the same sound as dropped.</div></div>

<div class="sc" id="s3"><div class="lock" id="lk1"></div><div class="c" id="t3" style="top:600px;font-size:46px;font-weight:300;letter-spacing:-.025em;color:#6b6661;line-height:1.2">On-device pronunciation assessment</div></div>

<div class="sc" id="s4"><div class="cap" id="cap4" style="top:54px">One command to install it. One to score a recording.</div>
  <div id="win"><div class="bar"><i></i><i></i><i></i></div><div id="term"></div></div><div id="ways"></div></div>

<div class="sc" id="s5"><div class="h" id="h5" style="top:146px;font-size:140px;letter-spacing:-.048em">10 languages</div><div id="ln"></div>
  <div class="cap" id="cap5" style="top:856px">All on one shared speech model.</div></div>

<div class="sc" id="s6"><div class="part" id="s6a"><div class="sub" style="top:150px">Tones, on a learner's Mandarin</div><div id="zh"></div>
    <div class="src" style="top:960px">Learner recording, OMPAL test set</div></div>
  <div class="part" id="s6b" style="opacity:0"><div class="sub" style="top:150px">Stress, on a learner's English</div><div class="c" id="syl"></div><div id="mks"></div>
    <div class="c" id="key"><i style="border:3px solid #0b0b0c;margin-left:0"></i>expected<i style="background:linear-gradient(135deg,#1d4ed8,#0ea5a0)"></i>heard</div>
    <div class="c" id="tip6"></div>
    <div class="src" style="top:960px">Learner recording, speechocean762 test set</div></div></div>

<div class="sc" id="s7"><div id="region"><b>Pronunciada</b></div><svg id="wires" width="1920" height="1080"></svg><div id="cards"></div><div id="frozen"></div>
  <div class="cap" id="cap7" style="top:940px">ZIPA stays frozen. Everything added around it comes to 36 MB.</div></div>

<div class="sc" id="s8"><div class="part" id="s8a"><div class="c no" style="top:200px">No GPU.</div><div class="c no" style="top:420px">No network.</div><div class="c" id="stay">The audio never leaves the device.</div></div>
  <div class="part" id="s8b" style="opacity:0"><div class="big" style="left:160px"><span id="mb">0</span><small>MB</small></div><div class="bigl" style="left:160px">the small model</div>
    <div class="big" style="left:960px"><span id="ms">0</span><small>ms</small></div><div class="bigl" style="left:960px">per sentence on a laptop CPU</div></div>
  <div class="part" id="s8c" style="opacity:0"><div class="h" id="h8" style="top:150px"></div>
    <div class="rr own" style="top:372px"><div class="who">Pronunciada</div><div class="of">on the laptop, one CPU thread</div><div class="tm"><span>0.00</span><small>s</small></div><div class="tk"><b></b></div></div>
    <div class="rr" style="top:636px"><div class="who">Azure</div><div class="of">the request to the cloud and back</div><div class="tm"><span>0.00</span><small>s</small></div><div class="tk"><b></b></div></div></div></div>

<div class="sc" id="s9"><div class="h" id="h9a" style="top:88px">Against Microsoft Azure's cloud service</div><div class="h" id="h9b" style="top:88px;opacity:0">Ahead in all 10 languages</div>
  <div class="h" id="h9c" style="top:88px;opacity:0">Agreement with expert raters</div>
  <div class="sub" id="l9a" style="top:188px"></div><div class="sub" id="l9b" style="top:188px;opacity:0">Significant wins and losses in each</div>
  <div class="sub" id="l9c" style="top:188px;opacity:0">English learners, speechocean762, phoneme scores</div>
  <div id="dots"></div><div id="lgs"></div><div id="rows"></div>
  <div class="c" id="key2"><i style="background:linear-gradient(135deg,#1d4ed8,#0ea5a0);margin-left:0"></i>significantly better<i style="background:#e4dfda"></i>no significant difference<i style="box-shadow:inset 0 0 0 3px #0b0b0c"></i>significantly worse</div>
  <div id="brs"><div class="br own" style="top:330px"><div class="who">Pronunciada</div><div class="bar"></div><div class="num"></div></div>
    <div class="br" style="top:500px"><div class="who">Azure</div><div class="bar"></div><div class="num"></div></div>
    <div class="br" style="top:670px"><div class="who">ZIPA alone<small>the open model underneath</small></div><div class="bar"></div><div class="num"></div></div>
    <div class="cap" id="cap9" style="top:884px;font-size:29px;opacity:0">Correlation with the experts' scores. Higher is better.</div></div></div>

<div class="sc" id="s10"><div class="c" id="sota"></div><div class="c" id="open"><b>Open source</b> · Apache 2.0</div></div>

<div class="sc" id="s11"><div class="lock" id="lk2"></div><div class="c" id="endh"></div>
  <div id="pip"><span>$</span>pip install pronunciada</div>
  <div class="c" id="links"><span>github.com/moglearn/pronunciada</span><span>pronunciada.dev</span></div></div>

<script>
const D=__DATA__, T=D.T, LEN=T.len, anims=[], ticks=[], $=s=>document.querySelector(s);
const OUT='cubic-bezier(.16,1,.3,1)', INOUT='cubic-bezier(.65,0,.35,1)', IN='cubic-bezier(.6,0,.9,.3)', SPRING='cubic-bezier(.3,1.5,.5,1)';
function A(el,kf,t0,d,ease,fill){const a=el.animate(kf,{delay:t0*1000,duration:Math.max(d,.001)*1000,fill:fill||'both',easing:ease||OUT});a.pause();anims.push(a);return a;}
const A2=(el,kf,t0,d,ease)=>A(el,kf,t0,d,ease,'forwards');
function show(el,t0,d,y){A(el,[{opacity:0,transform:`translateY(${y==null?18:y}px)`},{opacity:1,transform:'none'}],t0,d||.5);}
function hide(el,t0,d,y){A2(el,[{opacity:1,transform:'none'},{opacity:0,transform:`translateY(${y==null?-14:y}px)`}],t0,d||.25,'ease-in');}
/* text that rises from behind its own baseline */
function rise(el,t0,d){A(el,[{transform:'translateY(104%)',clipPath:'inset(-12% -4% 104% -4%)'},{transform:'none',clipPath:'inset(-12% -4% -16% -4%)'}],t0,d||.7);}
function scene(s,t0,t1,o){o=o||{};const di=o.din==null?.25:o.din, dout=o.dout==null?.2:o.dout, L=t1-t0;
  A(s,[{opacity:0,offset:0},{opacity:1,offset:di/L},{opacity:1,offset:(L-dout)/L},{opacity:0,offset:1}],t0,L,'linear');
  if(o.from) A(s,[{transform:o.from},{transform:'none'}],t0,.7);
  if(o.to) A2(s,[{transform:'none'},{transform:o.to}],t1-dout,dout,IN);
  if(o.drift!==false) A(s,[{scale:1},{scale:1.028}],t0,L,'linear');}
function swap(a,b,t,dy){dy=dy==null?90:dy;A2(a,[{opacity:1,transform:'none'},{opacity:0,transform:`translateY(${-dy}px)`}],t-.22,.22,IN);A(b,[{opacity:0,transform:`translateY(${dy}px)`},{opacity:1,transform:'none'}],t-.02,.55);}
function count(el,t0,d,to,dec){ticks.push(t=>{const k=Math.min(1,Math.max(0,(t-t0)/d)),e=1-Math.pow(1-k,3);el.textContent=(to*e).toFixed(dec||0);});}
const mk=(host,tag,cls,html,css)=>{const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;if(css)e.style.cssText=css;host.appendChild(e);return e;};
const mix=k=>{k=Math.min(1,Math.max(0,k));const a=[29,78,216],b=[14,165,160];return 'rgb('+a.map((v,i)=>Math.round(v+(b[i]-v)*k)).join(',')+')';};
function words(host,text,t0,step){return text.split(' ').map((w,i,all)=>{const e=mk(host,'span','wd',w+(i<all.length-1?' ':''));rise(e,t0+i*step,.7);return e;});}

/* the logo: the mark's bars spring up, the dot lands, the name wipes in */
function lockup(host,H,cy,t0){const vb=D.name.match(/viewBox="0 -?[\d.]+ ([\d.]+) ([\d.]+)"/), nw=H*vb[1]/vb[2], bw=H*.105/1.02, gap=H*.075/1.02, MH=H*.8/1.02, mw=5*bw+4*gap, sp=H*.3/1.02, X0=960-(mw+sp+nw)/2, Y0=cy-H/2, CY=Y0+H*.412;
  D.shape.forEach((s,i)=>{const dot=s==null, h=dot?bw*1.32:s*MH, w=dot?bw*1.32:bw, e=mk(host,'i',dot?'dot':'',null,`left:${X0+i*(bw+gap)+(bw-w)/2}px;top:${CY-h/2}px;width:${w}px;height:${h}px;border-radius:${w/2}px`);
    if(dot) A(e,[{transform:'scale(0)'},{transform:'scale(1)'}],t0+.34,.5,SPRING);
    else A(e,[{transform:'scaleY(0)'},{transform:'scaleY(1)'}],t0+i*.055,.55,SPRING);});
  const n=mk(host,'div','nm',D.name,`left:${X0+mw+sp}px;top:${Y0}px;height:${H}px`);
  A(n,[{clipPath:'inset(0 100% 0 0)',transform:'translateX(-26px)'},{clipPath:'inset(0 -2% 0 0)',transform:'none'}],t0+.22,.8);}

function setup(){
A($('#g1'),[{transform:'translate(0,0)'},{transform:'translate(-240px,170px)'}],0,LEN,'linear');
A($('#g2'),[{transform:'translate(0,0)'},{transform:'translate(260px,-140px)'}],0,LEN,'linear');
let flagged=null;

/* 1: the sentence the learner was given; each word turns to ink as it is said, then its score */
(function(){const s=$('#s1'), V=T.v1, N=D.levels.length, X0=240, WW=1440, P=WW/N, CY=672, when=x=>V+(x-D.a0);
  A(s,[{opacity:1},{opacity:1}],0,1,'linear');
  D.words.forEach((w,i)=>{const low=w.prob<.5, e=mk($('#sent'),'span','sw',`<span class="k">${w.text}</span>`+(low?`<span class="g grad">${w.text}</span>`:'')+`<span class="p">${w.prob.toFixed(2)}</span>`), k=e.querySelector('.k'), p=e.querySelector('.p');
    A(k,[{color:'#0b0b0c'},{color:'#cfcac4'}],.25,.3,'ease-out');A2(k,[{color:'#cfcac4'},{color:'#0b0b0c'}],when(w.start)-.05,.16,'ease-out');
    A(p,[{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'none'}],T.scores+i*.07,.4);
    if(low){flagged=e;A2(k,[{opacity:1},{opacity:0}],T.flag,.4,'ease-out');A(e.querySelector('.g'),[{opacity:0},{opacity:1}],T.flag,.4);A2(p,[{color:'#8c8782'},{color:'#1d4ed8'}],T.flag,.4,'ease-out');}
    else {A2(k,[{color:'#0b0b0c'},{color:'#b9b3ad'}],T.flag,.5,'ease-out');A2(p,[{color:'#8c8782'},{color:'#cfcac4'}],T.flag,.5,'ease-out');}});
  D.levels.forEach((v,i)=>{const h=Math.max(6,Math.round(v*250)), b=mk($('#wv'),'i','',null,`left:${X0+i*P+(P-5)/2}px;top:${CY-h/2}px;height:${h}px`), ft=D.a0+(i+.5)/N*D.dur, k=(ft-D.low.start)/(D.low.end-D.low.start);
    A(b,[{transform:`scaleY(${6/h})`,backgroundColor:'#cfcac4'},{transform:'scaleY(1.14)',backgroundColor:'#0b0b0c',offset:.5},{transform:'scaleY(1)',backgroundColor:'#0b0b0c'}],when(ft)-.05,.24,'ease-out');
    if(k>=-.05&&k<=1.05) A2(b,[{backgroundColor:'#0b0b0c'},{backgroundColor:mix(k)}],T.flag,.4,'ease-out'); else A2(b,[{opacity:1},{opacity:.22}],T.flag,.5,'ease-out');});
  A($('#ph'),[{transform:`translateX(${X0}px)`},{transform:`translateX(${X0+WW}px)`}],V,D.dur,'linear');
  A($('#ph'),[{opacity:0},{opacity:1,offset:.05},{opacity:1,offset:.93},{opacity:0}],V-.12,D.dur+.3,'linear');
  rise($('#cap1'),T.scores+.2,.7);
  A2(s,[{opacity:1},{opacity:0}],T.s2-.45,.3,'ease-out');
})();

/* 2: the flagged word moves to the centre and parts into its sounds */
(function(){const s=$('#s2'), IN_=T.s2-.45, SP=T.tiles, P=D.low.phones, TOP=214;
  A(s,[{opacity:0},{opacity:1}],IN_,.01,'linear');A2(s,[{opacity:1},{opacity:0}],T.title-.05,.02,'linear');
  const parts=D.low.text.match(/^(f)(l)(oa)(t)$/)?['f','l','oa','t']:D.low.text.split(''), bw=$('#bw');
  const segs=parts.map((ch,k)=>{const ipa=P[k]?P[k].ipa:ch, low=P[k]&&P[k].prob<.5;let c=0;while(c<ch.length&&ch[c]===ipa[c])c++;
    const solid=ipa===ch?ch:`${ch.slice(0,c)}<span class="sx"><span class="old">${ch.slice(c)}</span><span class="new">${ipa.slice(c)}</span></span>`;
    return mk(bw,'span','seg',`<span class="gr">${ch}</span><span class="so${low?' blue':''}">${solid}</span>`);});
  const W=bw.offsetWidth, LEFT=960-W/2, xs=segs.map(e=>e.offsetLeft), wz=segs.map(e=>e.offsetWidth);
  bw.style.left=LEFT+'px';bw.style.top=TOP+'px';
  segs.forEach((e,k)=>{e.querySelector('.gr').style.cssText=`background:linear-gradient(90deg,#1d4ed8,#0ea5a0) ${-xs[k]}px 0/${W}px 100% no-repeat;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent`;});
  const g=flagged.querySelector('.g'), r=g.getBoundingClientRect(), fs=parseFloat(getComputedStyle(g).fontSize), s0=fs/260, top0=r.top+(r.height-fs)/2;
  A(bw,[{opacity:0},{opacity:1}],IN_,.02,'linear');A2(flagged,[{opacity:1},{opacity:0}],IN_,.02,'linear');
  A(bw,[{transform:`translate(${r.left-LEFT}px,${top0-TOP}px) scale(${s0})`},{transform:'none'}],IN_,.95,INOUT);
  const cx=k=>960+(k-(parts.length-1)/2)*330, labels=$('#labels');
  rise($('#cap2'),SP,.7);
  segs.forEach((e,k)=>{const p=P[k], dx=cx(k)-(LEFT+xs[k]+wz[k]/2), sx=e.querySelector('.sx');
    A(e,[{transform:'translateX(0)'},{transform:`translateX(${dx}px)`}],SP,.85,INOUT);
    A(e.querySelector('.gr'),[{opacity:1},{opacity:0}],SP,.85,'linear');A(e.querySelector('.so'),[{opacity:0},{opacity:1}],SP,.85,'linear');
    if(sx){A(sx.querySelector('.old'),[{opacity:1,transform:'translateY(0)'},{opacity:0,transform:'translateY(-24px)'}],SP+.95,.28,'ease-in');
           A(sx.querySelector('.new'),[{opacity:0,transform:'translateY(24px)'},{opacity:1,transform:'none'}],SP+1.15,.4);}
    if(!p) return;
    const low=p.prob<.5, t=SP+1.0+k*.1, tr=mk(labels,'div','trk'+(low?' low':''),'<b></b>',`left:${cx(k)-90}px;top:${TOP+322}px`);
    show(tr,t,.4,10);A(tr.firstChild,[{width:'0%'},{width:(p.prob*100)+'%'}],t+.1,.9);
    const n=mk(labels,'div','pn'+(low?' blue':''),'0.00',`left:${cx(k)-150}px;top:${TOP+346}px`);show(n,t,.4,10);count(n,t+.1,.9,p.prob,2);
    const note=p.heard==null?'':(p.heard===''?'not heard':'heard as <span class="blue">'+p.heard+'</span>');
    if(note) show(mk(labels,'div','px',note,`left:${cx(k)-150}px;top:${TOP+410}px`),SP+1.75+k*.06,.45,10);
    if(p.heard===''){const d=$('#dot');d.style.left=(cx(k)-23)+'px';d.style.top=(TOP+118)+'px';
      A2(e,[{opacity:1},{opacity:0}],SP+1.85,.35,'ease-in');A(d,[{opacity:0,transform:'scale(.2)'},{opacity:1,transform:'scale(1)'}],SP+2.1,.5,SPRING);}});
  show($('#tipl'),T.tip,.4,8);$('#tip').textContent=D.tip;rise($('#tip'),T.tip+.1,.8);
  show($('#exp'),T.expert,.5,12);
})();

/* 3: the name */
(function(){scene($('#s3'),T.title-.03,T.code,{din:.02,to:'translateY(-70px)'});lockup($('#lk1'),176,470,T.title-.03);rise($('#t3'),T.title+.8,.7);})();

/* 4: the command line, with the tool's own output for the recording above */
(function(){const s=$('#s4'), t0=T.code;scene(s,t0-.16,T.langs,{from:'translateY(90px)',to:'translateY(-70px)'});
  rise($('#cap4'),t0+.1,.7);
  const term=$('#term'), esc=x=>x.replace(/&/g,'&amp;').replace(/</g,'&lt;');
  function typed(text,a,b){const ln=mk(term,'div','ln','<span class="dim">$ </span><span></span><i class="cur"></i>'), sp=ln.children[1], cur=ln.children[2];
    A(ln,[{opacity:0},{opacity:1}],a-.25,.01,'linear');
    ticks.push(t=>{const k=Math.min(1,Math.max(0,(t-a)/(b-a)));sp.textContent=text.slice(0,Math.round(k*text.length));cur.style.opacity=(t<b+.18)?1:0;});}
  typed('pip install pronunciada',t0+.5,t0+1.0);typed(D.command,t0+1.5,t0+2.5);
  D.terminal.forEach((line,i)=>{let h=esc(line).replace(/\[[^\]]+\]/g,m=>`<span class="flag">${m}</span>`);
    if(i===0) h=h.replace(/^(\S+ \S+)(.*)$/,(m,a,b)=>`<span class="flag">${a}</span><span class="dim">${b}</span>`);
    if(/^[\s~^]+$/.test(line)&&line.trim()) h=`<span class="flag">${h}</span>`;
    if(line.trim().startsWith('→')) h=`<span class="ok">${h}</span>`;
    const ln=mk(term,'div','ln',h||' ');if(i===0) ln.style.marginTop='18px';
    A(ln,[{opacity:0},{opacity:1}],t0+2.8+i*.045,.12,'linear');});
  ['Python','Command line','Local HTTP server','Azure-compatible API','MCP server'].forEach((w,i)=>show(mk($('#ways'),'span','',w),t0+3.9+i*.1,.45,14));
})();

/* 5: the languages */
(function(){const s=$('#s5'), t0=T.langs;scene(s,t0-.16,T.tone,{from:'translateY(90px)',to:'translateX(-160px)'});
  rise($('#h5'),t0,.8);
  ['English','中文','日本語','Español','Français','Deutsch','Italiano','Português','Русский','한국어'].forEach((t,i)=>{
    const e=mk($('#ln'),'span','',t+`<b>${t}</b>`,`left:${160+(i%5)*315}px;top:${430+Math.floor(i/5)*170}px`);
    A(e,[{opacity:0},{opacity:1}],t0+.15+i*.02,.3,'linear');A(e.querySelector('b'),[{opacity:0},{opacity:1}],t0+.5+i*.25,.22,'ease-out');});
  rise($('#cap5'),t0+3.0,.6);
})();

/* 6: tones on a Mandarin recording, stress on an English one */
(function(){const s=$('#s6'), t0=T.tone;scene(s,t0-.16,T.arch,{from:'translateX(160px)',to:'translateY(-70px)'});
  const shape={1:'M10 14 L130 14',2:'M12 58 Q80 54 128 12',3:'M10 30 C40 30 50 74 72 74 S108 52 130 16',4:'M12 10 Q70 22 126 70'};
  D.zh.syl.forEach((y,i)=>{const cx=385+i*230, at=T.v3+(y.start-D.zh.a0);
    const c=mk($('#zh'),'div','zc',y.text+(y.low?`<span class="g">${y.text}</span>`:''),`left:${cx-115}px`);
    mk($('#zh'),'div','zp',y.pinyin,`left:${cx-115}px`);
    const sv=mk($('#zh'),'div','',`<svg class="zt" viewBox="0 0 140 84" width="140" height="84" style="left:${cx-70}px">`+(y.low?`<path d="${shape[y.exp]}" stroke="#b9b3ad" stroke-dasharray="2 12"/>`:'')+`<path class="dr" pathLength="1" d="${shape[y.heard]}" stroke="${y.low?'#1d4ed8':'#0b0b0c'}" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`);
    A(sv.querySelector('.dr'),[{strokeDashoffset:1},{strokeDashoffset:0}],at,.38,'ease-out');
    if(y.low){A(c.querySelector('.g'),[{opacity:0},{opacity:1}],at+.1,.3);
      show(mk($('#zh'),'div','zn',`tone ${y.exp} expected<br><b>tone ${y.heard} heard</b>`,`left:${cx-115}px`),T.v3+2.25+(i%2)*.12,.45,10);}});
  const a=$('#s6a'), b=$('#s6b'), t1=T.stress;
  A2(a,[{opacity:1,transform:'none'},{opacity:0,transform:'translateX(-160px)'}],t1-.22,.22,IN);
  A(b,[{opacity:0,transform:'translateX(160px)'},{opacity:1,transform:'none'}],t1-.04,.6);
  const sy=['reg','is','ter'].map((t,i)=>{if(i) mk($('#syl'),'em','','·');return mk($('#syl'),'span','',t+`<u class="grad">${t}</u>`);});
  const mid=e=>{const r=e.getBoundingClientRect();return r.left+r.width/2;}, said=T.v4+(D.reg.stress[1]-D.reg.a0);
  const ex=mk($('#mks'),'div','mk exp',null,`left:${mid(sy[0])-20}px`), got=mk($('#mks'),'div','mk got',null,`left:${mid(sy[1])-20}px`);
  A(ex,[{opacity:0,transform:'scale(.4)'},{opacity:1,transform:'none'}],t1+.35,.5,SPRING);
  A(got,[{opacity:0,transform:'translateY(-46px) scale(.4)'},{opacity:1,transform:'none'}],said,.5,SPRING);
  A(sy[1].querySelector('u'),[{opacity:0},{opacity:1}],said,.3);
  $('#tip6').textContent=D.reg.tip;rise($('#tip6'),said+.4,.7);
})();

/* 7: the architecture */
(function(){const s=$('#s7'), t0=T.arch;scene(s,t0-.16,T.device,{from:'translateY(90px)',dout:.02});
  const CW=240, CH=260, X=[0,1,2,3,4,5].map(i=>114+i*290), top=400, mid=top+CH/2, yp=236, yl=744, ch=84, G='url(#ag)';
  const glyphs=c=>{const wave=D.glyph.map((v,i)=>{const h=Math.max(1.5,v*22);return `<rect x="${i*5}" y="${26-h}" width="2.6" height="${2*h}" rx="1.3" fill="${c}"/>`;}).join('');
    const layers=[1,.78,.58,.42,.28].map((o,i)=>`<rect x="10" y="${3+i*10}" width="68" height="6" rx="3" fill="${c}" opacity="${o}"/>`).join('');
    let grid='';for(let r=0;r<5;r++)for(let q=0;q<5;q++)grid+=`<circle cx="${24+q*10}" cy="${6+r*10}" r="${r==q?3.1:2}" fill="${r==q?G:c}" opacity="${r==q?1:.26}"/>`;
    const cols=[8,32,56,80], rws=[8,26,44], best=[1,0,1,2];let lat='';
    for(let i=0;i<3;i++)for(const a of rws)for(const b of rws)lat+=`<line x1="${cols[i]}" y1="${a}" x2="${cols[i+1]}" y2="${b}" stroke="${c}" stroke-opacity=".14"/>`;
    lat+=`<polyline points="${cols.map((x,i)=>x+','+rws[best[i]]).join(' ')}" fill="none" stroke="${G}" stroke-width="2"/>`;
    cols.forEach((x,i)=>rws.forEach((y,k)=>{lat+=`<circle cx="${x}" cy="${y}" r="${best[i]==k?3.6:2.3}" fill="${best[i]==k?G:c}" opacity="${best[i]==k?1:.34}"/>`;}));
    const curve=`<path d="M8 3V49H84" fill="none" stroke="${c}" stroke-opacity=".3" stroke-width="1.2"/><path d="M11 45C40 45 46 8 82 8" fill="none" stroke="${G}" stroke-width="2.3" stroke-linecap="round"/>`;
    const bars=[62,20,48].map((w,i)=>`<rect x="6" y="${6+i*16}" width="76" height="7" rx="3.5" fill="${c}" opacity=".12"/><rect x="6" y="${6+i*16}" width="${w}" height="7" rx="3.5" fill="${c}"/>`).join('');
    return {wave,layers,grid,lat,curve,bars};};
  const ink=glyphs('#0b0b0c'), wht=glyphs('#ffffff');
  const defs='<defs><linearGradient id="ag" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d4ed8"/><stop offset="1" stop-color="#0ea5a0"/></linearGradient></defs>';
  const list=[['Audio',ink.wave,'io'],['ZIPA',wht.layers,'zipa'],['Adapter',ink.grid,''],['Lattice scoring',ink.lat,''],['Calibration',ink.curve,''],['Scores',ink.bars,'io']];
  const cards=list.map((c,i)=>{const e=mk($('#cards'),'div','cd '+c[2],`<svg width="184" height="109" viewBox="0 0 88 52">${defs}${c[1]}</svg><b>${c[0]}</b>`,`left:${X[i]}px`);
    A(e,[{opacity:0,transform:'translateY(46px)'},{opacity:1,transform:'none'}],t0+.1+i*.12,.6);return e;});
  [['Prosody heads',X[3],yp,''],['Text',X[0],yl,'io'],['Lexicon + G2P',X[2],yl,'']].forEach((c,i)=>show(mk($('#cards'),'div','chip '+c[3],c[0],`left:${c[1]}px;top:${c[2]}px`),t0+.95+i*.1,.5,20));
  const rg=$('#region');rg.style.cssText=`left:${X[2]-32}px;top:${yp-78}px;width:${X[4]+CW-X[2]+64}px;height:${yl+ch-yp+112}px`;A(rg,[{opacity:0},{opacity:1}],t0+.8,.6,'ease-out');
  const fz=$('#frozen');fz.style.cssText=`left:${X[1]}px;top:${top+CH+22}px;width:${CW}px`;
  fz.innerHTML='<svg width="26" height="26" viewBox="-8 -8 16 16" fill="none" stroke="#6b6661" stroke-width="1.15" stroke-linecap="round" stroke-linejoin="round">'+[0,60,120].map(a=>`<g transform="rotate(${a})"><path d="M0 -6.6V6.6M-1.9 -4.9L0 -3.2L1.9 -4.9M-1.9 4.9L0 3.2L1.9 4.9"/></g>`).join('')+'</svg>Frozen';
  show(fz,t0+1.2,.5,-12);
  const tip={r:'-11,-6.5 0,0 -11,6.5',u:'-6.5,11 0,0 6.5,11',d:'-6.5,-11 0,0 6.5,-11'}, xl=X[3]+CW/2, xc=X[4]+CW/2, xz=X[1]+CW/2, cy=y=>y+ch/2;
  const wires=[...[0,1,2,3,4].map(c=>[`M${X[c]+CW+2} ${mid} L ${X[c+1]-4} ${mid}`,'r',t0+.5+c*.12,.3]),
    [`M${X[0]+CW+2} ${cy(yl)} L ${X[2]-4} ${cy(yl)}`,'r',t0+1.2,.5],
    [`M${X[2]+CW+2} ${cy(yl)} H${xl-22} Q${xl} ${cy(yl)} ${xl} ${cy(yl)-22} L ${xl} ${top+CH+4}`,'u',t0+1.5,.5],
    [`M${xz} ${top-2} V${cy(yp)+22} Q${xz} ${cy(yp)} ${xz+22} ${cy(yp)} L ${X[3]-4} ${cy(yp)}`,'r',t0+1.25,.6],
    [`M${X[3]+CW+2} ${cy(yp)} H${xc-22} Q${xc} ${cy(yp)} ${xc} ${cy(yp)+22} L ${xc} ${top-4}`,'d',t0+1.6,.5]];
  const NS='http://www.w3.org/2000/svg', sv=$('#wires');
  wires.forEach(w=>{const p=document.createElementNS(NS,'path');p.setAttribute('d',w[0]);p.setAttribute('pathLength','1');sv.appendChild(p);
    const xy=w[0].trim().split(/\s+/).slice(-2), a=document.createElementNS(NS,'polygon');a.setAttribute('points',tip[w[1]]);a.setAttribute('transform',`translate(${xy[0]} ${xy[1]})`);sv.appendChild(a);
    A(p,[{strokeDashoffset:1},{strokeDashoffset:0}],w[2],w[3],'ease-in-out');A(a,[{opacity:0},{opacity:1}],w[2]+w[3]-.08,.15,'linear');});
  cards.forEach((e,i)=>{if(i==1) return;const base=i==0||i==5?'#f6f3f0':'#ffffff';
    A2(e,[{borderColor:'#e2ddd8',backgroundColor:base},{borderColor:'#1d4ed8',backgroundColor:'#edf2ff',offset:.3},{borderColor:'#e2ddd8',backgroundColor:base}],t0+2.2+i*.22,.75,'ease-out');});
  rise($('#cap7'),t0+1.7,.7);
})();

/* 8: on the device */
(function(){const s=$('#s8'), t0=T.device;scene(s,t0-.02,T.stats,{din:.02,dout:.02,drift:false});
  document.querySelectorAll('.no').forEach((e,i)=>rise(e,t0+i*.5,.5));rise($('#stay'),t0+1.0,.6);
  const a=$('#s8a'), b=$('#s8b'), c=$('#s8c');
  swap(a,b,T.nums);count($('#mb'),T.nums,.85,D.mb,0);count($('#ms'),T.nums+.1,.85,D.ms,0);
  swap(b,c,T.race);
  $('#h8').textContent=`Scoring a ${D.speed.clip}-second recording`;
  document.querySelectorAll('.rr').forEach((r,i)=>{const d=i?D.speed.azure:D.speed.ours, tm=r.querySelector('.tm span');A(r,[{opacity:0},{opacity:1}],T.race+.05+i*.08,.3);
    A(r.querySelector('.tk b'),[{width:'0%'},{width:'100%'}],T.go,d,'linear');
    ticks.push(t=>{tm.textContent=Math.min(d,Math.max(0,t-T.go)).toFixed(2);});
    A2(r.querySelector('.tm'),[{transform:'scale(1)'},{transform:'scale(1.1)',offset:.3},{transform:'scale(1)'}],T.go+d,.4,'ease-out');});
})();

/* 9: the results */
(function(){const s=$('#s9'), t0=T.stats, L=D.langs, n=L.reduce((a,l)=>a+l.n,0), won=L.reduce((a,l)=>a+l.ahead,0), lost=L.reduce((a,l)=>a+l.behind,0);
  scene(s,t0-.02,T.calm,{din:.02,dout:.25,drift:false});
  $('#l9a').textContent=`${n} public tests in ${L.length} languages`;
  rise($('#h9a'),t0,.7);show($('#l9a'),t0+.3,.5,10);
  const COLS=14, PITCH=68, GX=960-(COLS*PITCH-22)/2, GY=292, dots=[];
  for(let i=0;i<n;i++){const col=i%COLS,row=Math.floor(i/COLS), e=mk($('#dots'),'i','',null,`left:${GX+col*PITCH}px;top:${GY+row*PITCH}px`);dots.push({e,x:GX+col*PITCH,y:GY+row*PITCH});
    A(e,[{scale:0},{scale:1}],t0+.1+(col+row*1.4)*.022,.5,SPRING);
    if(i<won) A2(e,[{backgroundColor:'#e4dfda'},{backgroundColor:mix(col/(COLS-1))}],t0+1.0+i*.018,.3,'ease-out');
    else if(i>=n-lost) A2(e,[{backgroundColor:'#e4dfda',boxShadow:'inset 0 0 0 0 #0b0b0c'},{backgroundColor:'rgba(228,223,218,0)',boxShadow:'inset 0 0 0 4px #0b0b0c'}],t0+3.0+(i-(n-lost))*.12,.4,'ease-out');}
  [[won,'significantly better',t0+1.0,'grad'],[n-won-lost,'no significant difference',t0+2.2,''],[lost,'significantly worse',t0+3.0,'']].forEach((g,i)=>{
    const e=mk($('#lgs'),'div','lg',`<b class="${g[3]}">0</b><span>${g[1]}</span>`,`left:${240+i*480}px`);show(e,g[2],.45,20);count(e.querySelector('b'),g[2],i?.5:.95,g[0],0);
    hide(e,T.bylang-.1,.25,30);});
  // the same dots, sorted into their languages
  const tb=T.bylang, pool={w:dots.slice(0,won),m:dots.slice(won,n-lost),l:dots.slice(n-lost)}, S=32/46, P2=44;
  hide($('#h9a'),tb-.1,.25);show($('#h9b'),tb+.25,.5);hide($('#l9a'),tb-.1,.25,0);show($('#l9b'),tb+.35,.5,0);
  L.forEach((l,k)=>{const colx=360, y=280+k*62, dx=colx+370;
    const r=mk($('#rows'),'div','ro',`${l.name}<b>${l.ahead}–${l.behind}</b>`,`left:${colx}px;top:${y-5}px`);show(r,tb+.8+k*.06,.45,0);hide(r,T.bars-.15,.25,0);
    const seq=[...pool.w.splice(0,l.ahead),...pool.m.splice(0,l.n-l.ahead-l.behind),...pool.l.splice(0,l.behind)];
    seq.forEach((d,j)=>{A(d.e,[{transform:'translate(0,0) scale(1)'},{transform:`translate(${dx+j*P2-d.x}px,${y-d.y}px) scale(${S})`}],tb+.1+k*.035+j*.012,1.0,INOUT);
      A2(d.e,[{opacity:1},{opacity:0}],T.bars-.2+j*.006,.25,'ease-in');});});
  show($('#key2'),tb+1.5,.5,0);hide($('#key2'),T.bars-.15,.25,0);
  // one test in full: English phoneme scores against the experts'
  const tc=T.bars;hide($('#h9b'),tc-.15,.25);show($('#h9c'),tc,.5);hide($('#l9b'),tc-.15,.25,0);show($('#l9c'),tc+.1,.5,0);
  [['ours',tc+.1],['azure',tc+.35],['zipa',tc+.6]].forEach(([k,t],i)=>{const r=document.querySelectorAll('.br')[i], v=D.bars[k];
    show(r,t,.45,24);A(r.querySelector('.bar'),[{width:'0px'},{width:(v*1000)+'px'}],t+.1,1.0);count(r.querySelector('.num'),t+.1,1.0,v,2);});
  show($('#cap9'),tc+1.2,.5);
})();

/* 10: what that adds up to */
(function(){const s=$('#s10'), t0=T.calm;scene(s,t0-.12,T.close-.03,{dout:.02});
  const h=$('#sota');words(h,'The state of the art for',t0+.15,.08);mk(h,'br');words(h,'on-device pronunciation assessment.',t0+.55,.08);
  show($('#open'),t0+1.9,.6,16);
})();

/* 11: the close */
(function(){const s=$('#s11'), t0=T.close;A(s,[{opacity:0},{opacity:1}],t0-.03,.02,'linear');A(s,[{scale:1},{scale:1.028}],t0,LEN-t0,'linear');
  lockup($('#lk2'),132,400,t0-.03);
  const h=$('#endh');words(h,'On-device pronunciation assessment',t0+.7,.05);const sp=mk(h,'span','tail');words(sp,' with cloud-level accuracy.',t0+.9,.05);
  show($('#pip'),t0+1.5,.5,20);show($('#links'),t0+1.85,.5,12);
})();

window.seek=t=>{anims.forEach(a=>a.currentTime=t*1000);ticks.forEach(f=>f(t));};seek(0);
}
Promise.all(["300 20px Geist","400 20px Geist","500 20px Geist","400 20px 'Geist Mono'","300 20px Inter","400 20px Inter"].map(f=>document.fonts.load(f))).then(()=>document.fonts.ready).then(setup);
</script></body></html>"""


def page_html() -> str:
    return PAGE.replace("__FONTS__", font_css()).replace("__DATA__", json.dumps(data(), ensure_ascii=False))


def open_page(play, html: Path, scale: float):
    browser = play.chromium.launch(channel="chrome", headless=True)
    page = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=scale).new_page()
    page.goto(html.as_uri())
    page.wait_for_function("typeof window.seek === 'function'")
    return browser, page


def shoot(job: tuple[str, int, int, str, float]) -> int:
    """Screenshot frames [first, last) of the film into a folder; runs in its own process."""
    from playwright.sync_api import sync_playwright
    html, first, last, folder, scale = job
    with sync_playwright() as play:
        browser, page = open_page(play, Path(html), scale)
        for k in range(first, last):
            page.evaluate(f"seek({k / FPS})")
            page.screenshot(path=f"{folder}/{k:05d}.jpg", type="jpeg", quality=96)
        browser.close()
    return last - first


def stills(times: list[float], out: Path, scale: float = 1.0) -> list[Path]:
    from playwright.sync_api import sync_playwright
    paths = []
    with tempfile.TemporaryDirectory() as d, sync_playwright() as play:
        html = Path(d) / "film.html"
        html.write_text(page_html(), encoding="utf-8")
        browser, page = open_page(play, html, scale)
        for i, t in enumerate(times):
            page.evaluate(f"seek({t})")
            p = out if len(times) == 1 else out.with_name(f"{out.stem}-{i:02d}{out.suffix}")
            page.screenshot(path=str(p), type="jpeg" if p.suffix == ".jpg" else "png", **({"quality": 92} if p.suffix == ".jpg" else {}))
            paths.append(p)
        browser.close()
    return paths


def main(args: list[str]) -> None:
    if args[:1] == ["--still"]:
        stills([float(args[1])], Path(args[2]))
        return
    if args[:1] == ["--sheet"]:
        times = [float(x) for x in args[2:]] or [1.6, 2.6, 4.2, 4.85, 5.6, 7.4, 9.6, 11.4, 12.5, 13.8, 16.4, 19.2, 21.6, 23.6, 25.6, 27.2, 29.4,
                                                 31.3, 33.2, 35.4, 37.6, 39.6, 41.6, 43.4, 45.8, 46.9, 48.8, 51.2, 53.0, 54.8, 56.6, 58.4]
        out = Path(args[1])
        with tempfile.TemporaryDirectory() as d:
            paths = stills(times, Path(d) / "s.jpg")
            for i, p in enumerate(paths):
                p.rename(Path(d) / f"s{i:02d}.jpg")
            rows = -(-len(times) // 4)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(Path(d) / "s%02d.jpg"), "-vf", f"scale=640:-1,tile=4x{rows}", "-q:v", "3", str(out)], check=True)
        return
    scale = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.5
    out = Path(args[args.index("--draft") + 1]) if "--draft" in args else OUT        # a draft goes to the given path and nowhere else
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        (tmp / "film.html").write_text(page_html(), encoding="utf-8")
        (tmp / "f").mkdir()
        sound(tmp / "sound.wav")
        total = int(T["len"] * FPS)
        cuts = [round(i * total / WORKERS) for i in range(WORKERS + 1)]
        with ProcessPoolExecutor(WORKERS) as pool:
            done = sum(pool.map(shoot, [(str(tmp / "film.html"), a, b, str(tmp / "f"), scale) for a, b in zip(cuts, cuts[1:])]))
        assert done == total
        frames = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "f/%05d.jpg")]
        video = ["-c:v", "libx264", "-preset", "veryslow", "-pix_fmt", "yuv420p", "-vf", "scale=1920:1080:flags=lanczos"]
        audio = ["-movflags", "+faststart", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)]
        subprocess.run(frames + ["-i", str(tmp / "sound.wav")] + video + ["-crf", "17"] + audio, check=True)
        if out.stat().st_size > MAX_MB * 1e6:                    # over GitHub's 10 MB limit for a video in a README: two passes at a bitrate that fits
            rate = ["-b:v", f"{int(MAX_MB * 8000 / T['len']) - 215}k", "-passlogfile", str(tmp / "pass")]
            subprocess.run(frames + video + rate + ["-pass", "1", "-an", "-f", "null", "-"], check=True)
            subprocess.run(frames + ["-i", str(tmp / "sound.wav")] + video + rate + ["-pass", "2"] + audio, check=True)
        if "--master" in args:                                   # a near-lossless copy, for checking the encode against
            subprocess.run(frames + ["-i", str(tmp / "sound.wav"), "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p",
                                     "-vf", "scale=1920:1080:flags=lanczos", "-c:a", "aac", "-b:a", "256k", "-shortest", args[args.index("--master") + 1]], check=True)
    if out != OUT:
        return
    shutil.copy2(OUT, SITE / "demo.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(COVER_AT), "-i", str(OUT), "-frames:v", "1", "-vf", "scale=1616:-2",
                    "-q:v", "2", str(SITE / "cover.jpg")], check=True)
    print(f"wrote {OUT.relative_to(ROOT)} ({T['len']:.1f} s, {OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main(sys.argv[1:])
