# -*- coding: utf-8 -*-
"""요약글. 워크북 맨 앞 「0. 요약」 시트에 실을 줄글을 짓고 검사한다.

    python 스크립트/요약글.py 가정.json                  # 한국어 요약 글을 가정 곁 _raw/요약글.json 에 쓴다
    python 스크립트/요약글.py 가정.json --언어 en        # 영어 요약 글을 _raw/요약글.en.json 에 쓴다
    python 스크립트/요약글.py 가정.json --검사           # 쓰지 않고 관문만 돈다(한국어)
    python 스크립트/요약글.py 가정.json --언어 en --검사 # 한국어판과 영어판을 함께 짓고 맞댄다
    python 스크립트/요약글.py 가정.json --자리표시       # 저자 글에 쓸 수 있는 자리표시 키의 보기를 값과 함께 낸다

무엇을 짓나
  도구가 짓는 줄   결론(값, 가격, 가격의 전제(능력 상한이 적혀 있으면 그 대비 배수), 갈림, 근거의 기간 문장), 신호의 덧문장, 한계, 고지. 문장 틀은 templates/<언어>/요약글.json 에 있고
                   숫자는 틀 안의 자리표시 「{키|꼴}」 을 엔진 값으로 편다. 엔진 결과는 이 도구가 가정으로 다시 계산한다
  저자 글          회사(Narrative.정체성, 구성, 우위, 그러나, 질문), 블록(Narrative.절결론), 시나리오(서술.이름, 시나리오이야기.<시>.한줄,
                   Narrative.값으로, 서술.세계서술), 신호(신호[]), 결론에 붙는 글(Narrative.한줄, 가격, 반대논거(논거 수와 바꿈), 틀림.길, 다음점검, 3P.시나리오.기준.근거),
                   메타.이해관계, 관측.조사공백. 한국어는 가정 파일에서, 영어는 가정 곁 _raw/요약원고.en.json(같은 키, 같은 자리표시)에서 읽는다.
                   가정이 읽기 전용이라 W 가 _raw/요약원고.ko.json(같은 키)으로 냈으면 그 글을 가정 위에 덮어 읽는다(빈 칸은 덮지 않는다. 7차 결함 21)
                   템플릿 자리글(괄호로 싼 「(주요 전제, …)」 꼴. 요약글설정 `자리글`)만 있는 칸은 빈 칸으로 보고 빠짐과 경보를 남긴다
  재료가 없는 줄   지어내지 않고 뺀다. 무엇이 없어 뺐는지 산출의 「빠짐」 과 화면에 적는다
  영어판           영어 원고가 없는 줄은 비운다. 한국어 글을 영어판에 섞어 싣지 않는다

산출의 꼴(붓기가 읽는다)
  {형식 「요약글 1」, 언어, 만든날, 가정해시, 머리{회사, 평가기준일, 안내}, 구획[{id, 줄[{id, 글, 머리 | 이름 | 지금 | 시트}]}], 빠짐[], 경보[], 알림[]}

관문(짓기와 --검사 가 같은 검사를 돈다)
  불통   못 푼 자리표시(저자 글) · 한 칸이 글자 기준의 넘김 배수를 넘음 · 구획 줄 수 상한 넘음 ·
         영어판: 한국어판과 구획의 줄 id 가 다름 · 저자 글의 자리표시가 줄마다 다름 · 한글이 남음 · 영어 이름이 없어 문장이 빠짐 ·
         가격의 전제(Narrative.가격)가 종가 · 날짜만 되풀이하거나 너무 짧음 · 저자 글이 든 칸에 합쇼체와 다른 끝맺음이 섞임(설정 `끝맺음.섞임`)
  경보   자리표시에서 오지 않은 숫자(연도, 날짜, 분기, 기간 ID 는 허용) · 금지 낱말 · 금지 문자 · 한 칸이 글자 기준을 넘음 ·
         Narrative 꼴 경보 · 디스크의 요약 글이 지금 지은 글과 다름(--검사) · 저자 글 칸이 합쇼체가 아님(설정 `끝맺음.합쇼아님`) ·
         결합 분포(_raw/결합민감도.json)가 있는데 갈림 칸에 분포 문장이 없음 · 음수 판 조건(설정 `갈림.결합음수몫문턱`)인데 중앙값 · 음수 판 문장이 없음 ·
         반기 · 분기 기준일 회차에서 잔여 기간 매출의 전년 같은 기간 대비 증가율이 누계 실적의 것과 설정 `반기견줌.값` 넘게 다름
         (견줌 창에 연결 범위 변동이 있으면 그 사실을 적고 전년 동기 길을 권하지 않는다. 편입 크기를 모두 재었고 정합설정 `거친범위.편입크기문턱`
         아래면 차를 범위 변동 탓으로 돌리지 않고 설명되지 않음으로 적는다. 크기를 못 잰 편입이 있으면 범위 변동 탓인지 가릴 수 없다고 적는다) ·
         저자 글이 해만 적은 값(「2025년 2,917원」)이 원문 표(_raw/공시표*.json)의 그 해 연간 칸에는 없고 부분 기간 칸(「2025년 1~6월」)에만 있음,
         또는 원문 표에서 그 값의 기간을 못 읽었는데 같은 칸에 부분 기간 표지가 있음(설정 `기간머리`)
  알림   신호 칸의 맨 숫자(저자가 관측해 적는 값) · 긴 문장 · 길이 상한으로 뺀 문장 · 짧은 꼴로 바꾼 문장 ·
         빼지 않는 문장(결합 분포)을 실어 칸이 글자 기준을 넘음(넘김 배수 안)
판단값(줄 수 상한, 글자 기준, 허용 꼴, 금지 낱말)은 스크립트/요약글설정.json 한 곳에 있다.

종료 코드는 `종료코드.py` 규약: 0 통과(경보는 화면에만) · 1 불통 · 2 입력오류(가정을 못 읽음, 엔진이 계산하지 못함, Narrative 꼴 오류).
`--엄격` 을 주면 경보도 1 이다.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import io
import json
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

import 장부  # noqa: E402
import 시나리오귀속  # noqa: E402
import 가정해시  # noqa: E402

try:
    from 종료코드 import 통과, 발견, 입력오류  # noqa: E402
except ImportError:                                           # pragma: no cover
    통과, 발견, 입력오류 = 0, 1, 2

형식 = "요약글 1"
원고형식 = "요약원고 1"
키트 = os.path.dirname(여기)
설정파일 = os.path.join(여기, "요약글설정.json")
시트설정파일 = os.path.join(여기, "요약시트설정.json")
글파일 = {"ko": os.path.join("_raw", "요약글.json"), "en": os.path.join("_raw", "요약글.en.json")}
원고파일 = {"en": os.path.join("_raw", "요약원고.en.json"), "ko": os.path.join("_raw", "요약원고.ko.json")}
시나리오들 = ("비관", "기준", "낙관")
구획차례 = ("결론", "회사", "시나리오", "블록", "신호", "한계", "고지")

_자리표 = re.compile(r"\{([^{}|]+?)(?:\|([^{}|]+))?\}")
_칸 = re.compile(r"\[\[([^\[\]]+)\]\]")
_이름열, _이름닫, _저자열, _저자닫 = "\x02", "\x03", "\x04", "\x05"
_표식 = re.compile("[\x02\x03\x04\x05]")
_한글 = re.compile(r"[가-힣ㄱ-ㅎㅏ-ㅣ]")
_숫자 = re.compile(r"\d[\d,.]*")


class 이름(str):
    """도구가 채우는 말(가정 이름, 날짜, 기간 ID). 맨 숫자 검사에서 뺀다."""


class 저자(str):
    """저자 글. 맨 숫자 검사와 자리표시 대조의 대상이다."""


def _읽기(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def _글(x):
    return re.sub(r"\s+", " ", "%s" % x).strip() if isinstance(x, str) else ""


def 설정읽기():
    설 = _읽기(설정파일)
    try:                                                      # 칸 글자 기준은 붓기와 같은 값을 쓴다
        시 = _읽기(시트설정파일)
        for k in ("칸글자기준", "칸글자넘김"):
            if 시.get(k):
                설[k] = 시[k]
    except (OSError, ValueError):
        pass
    return 설


def 틀읽기(언어):
    return _읽기(os.path.join(키트, "templates", 언어, "요약글.json"))


_경보틀 = {}


def _경보말(m, 키, **값):
    """경보 글의 언어별 틀(templates/<언어>/요약글.json 「경보」 · str.format). m 에 언어가 없거나 그 언어 틀에 키가 없으면 한국어 틀.
    한국어 틀은 종전 글과 글자까지 같다(자체검사가 같은 셈으로 읽는 경보도 한국어로 짓는다)."""
    언 = ("%s" % (getattr(m, "언어", None) or "ko")).strip() or "ko"
    for l in (언, "ko"):
        if l not in _경보틀:
            try:
                _경보틀[l] = 틀읽기(l).get("경보") or {}
            except (OSError, ValueError):
                _경보틀[l] = {}
        t = _경보틀[l].get(키)
        if t is not None:
            return t.format(**값)
    raise KeyError("templates/ko/요약글.json 「경보」 에 %s 없음" % 키)


_시트라벨 = {}


def 시트라벨말(한글이름, 언어):
    """판정 7회차 O7-4. 워크북 영어판이 줄 이름에 쓰는 말(templates/<언어>/시트라벨.json 의 「글」). 띄어쓰기를 빼고 맞댄다. 없으면 ""."""
    if 언어 == "ko" or not 한글이름:
        return ""
    if 언어 not in _시트라벨:
        try:
            글 = _읽기(os.path.join(키트, "templates", 언어, "시트라벨.json")).get("글") or {}
        except (OSError, ValueError, AttributeError):
            글 = {}
        _시트라벨[언어] = {re.sub(r"\s+", "", k): v for k, v in 글.items() if isinstance(k, str) and isinstance(v, str) and v.strip()}
    return _글(_시트라벨[언어].get(re.sub(r"\s+", "", "%s" % 한글이름)))


_한글 = re.compile(r"[\uac00-\ud7a3]")


def 꼬리말(한글이름, 언어):
    """「<영어 이름> <한국어 꼬리>」 꼴(「Total revenue 판매량 증가율」 · 「Cost of sales (excl. D&A) (매출액 대비)」)의 영어 말(2026-12-05 미국시험 3회).
    구분 · 경비 이름은 회사가 영어로 적었고 꼬리만 도구의 한국어다. 꼬리의 영어는 시트라벨에서 같은 꼬리로 끝나는 줄(「매출 구분 1 판매량 증가율」
    · 「경비 1 (매출액 대비)」 …) 둘 이상의 영어 말이 함께 끝나는 낱말 묶음으로 읽는다(목록을 박지 않는다). 한글이 없는 이름은 그대로. 못 찾으면 ""."""
    글 = ("%s" % (한글이름 or "")).strip()
    if 언어 == "ko" or not 글:
        return ""
    if not _한글.search(글):
        return 글
    시트라벨말("x", 언어)                                      # 표를 읽어 둔다
    낱 = 글.split()
    i = next((j for j, w in enumerate(낱) if _한글.search(w)), None)
    if not i or any(_한글.search(w) for w in 낱[:i]):
        return ""
    앞, 꼬리 = " ".join(낱[:i]), re.sub(r"\s+", "", "".join(낱[i:]))
    짝 = [v for k, v in _시트라벨.get(언어, {}).items() if k.endswith(꼬리) and len(k) > len(꼬리)]
    if len(짝) < 2:
        return ""
    끝 = [w.split(" ") for w in 짝]
    공 = []
    for 묶 in zip(*(x[::-1] for x in 끝)):
        if len(set(묶)) != 1:
            break
        공.append(묶[0])
    if not 공 or any(len(x) <= len(공) for x in 끝):
        return ""
    return "%s %s" % (앞, " ".join(공[::-1]))


# ── 숫자 꼴(영어) ─────────────────────────────────────────────────────────
def _부호(글, v, 양수도=False):
    if v < 0:
        return "-" + 글
    return ("+" + 글) if (양수도 and v > 0) else 글


def 영어꼴(x, 꼴, 메타):
    """값 하나를 영어 꼴로 찍는다(KRW 45,590 · 4.6% · KRW 372.5 billion). 통화는 메타.표시통화를 따른다. 꼴 이름은 장부.꼴글 과 같다."""
    if 꼴 == "글":
        return _글("%s" % x) or None
    v = 장부._n(x)
    if v is None:
        return None
    통 = 장부.통화(메타)
    if 꼴 == "연도":
        return "%d" % int(round(v))
    if 꼴 in ("주당", "어림주당", "부호주당", "부호어림주당"):
        자리 = 0 if 통 in ("KRW", "JPY") else 2
        return _부호("%s %s" % (통, "{:,.{}f}".format(abs(v), 자리)), v if abs(v) >= 0.5 * 10 ** -자리 else 0.0, 꼴.startswith("부호"))
    if 꼴 in ("금액", "어림금액", "어림금액1", "부호금액", "부호어림금액"):
        a = abs(v * 장부.단위배(메타))
        if a >= 1e12:
            글 = "%s %.2f trillion" % (통, a / 1e12)
        elif a >= 1e9:
            글 = "%s %.1f billion" % (통, a / 1e9)
        elif a >= 1e6:
            글 = "%s %.1f million" % (통, a / 1e6)
        else:
            글 = "%s %s" % (통, "{:,.0f}".format(a))
        return _부호(글, v if a >= 0.5 else 0.0, 꼴.startswith("부호"))
    for 머, 뒤, 부호 in (("퍼p", " pp", True), ("폭p", " pp", None), ("퍼", "%", False), ("폭", "%", None), ("증", "%", True)):
        mo = re.match(r"^%s(\d)(?::([^/]+)/([^/]+)(?:/([^/]+))?)?$" % 머, 꼴)
        if mo:
            글 = 장부._반올림글(abs(v * 100), int(mo.group(1))) + 뒤
            영 = not float(글[:-len(뒤)])
            if mo.group(2):                                   # 방향 낱말(「{…|증1:higher/lower}」)
                return 글 if 영 and not mo.group(4) else "%s %s" % (글, (mo.group(4) if 영 else mo.group(2) if v > 0 else mo.group(3)).strip())
            if 부호 is None or 영:
                return 글
            return _부호(글, v, 부호)
    mo = re.match(r"^배(\d?)$", 꼴)
    if mo:
        return _부호("{:,.{}f}x".format(abs(v), {"": 2, "1": 1, "0": 0}.get(mo.group(1), 2)), v)
    mo = re.match(r"^(?:수|지수|원)(\d)$", 꼴)
    if mo:
        return _부호("{:,.{}f}".format(abs(v), int(mo.group(1))), v)
    뒤말 = {"명": (0, " people"), "일": (1, " days"), "날수": (0, " days"), "년": (2, " years"), "주": (0, " shares"), "어림주": (0, " shares")}
    if 꼴 in 뒤말:
        자리, 뒤 = 뒤말[꼴]
        return _부호("{:,.{}f}{}".format(abs(v), 자리, 뒤), v)
    raise ValueError("모르는 꼴: %s" % 꼴)


def 날짜말(iso, 언어):
    if 언어 == "ko":
        return 장부.날짜말(iso)
    try:
        d = datetime.date.fromisoformat(("%s" % iso)[:10])
    except ValueError:
        return "%s" % iso
    달 = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
    return "%s %d, %d" % (달[d.month - 1], d.day, d.year)


# ── 맥(한 언어의 요약 글을 짓는 동안의 재료) ──────────────────────────────
class 맥:
    def __init__(self, 가정, 가정경로, 언어, 원, 설, 원고=None):
        self.가정, self.경로, self.언어, self.원, self.설 = 가정, 가정경로, 언어, 원, 설
        self.메타 = 가정.get("메타") if isinstance(가정.get("메타"), dict) else {}
        self.틀 = 틀읽기(언어)
        self.원고 = 원고                                       # 영어 저자 글(없으면 None)
        self.저자원 = 가정 if 언어 == "ko" else (원고 or {})
        self.폴더 = os.path.dirname(os.path.abspath(가정경로))
        self.빠짐, self.경보, self.알림, self.불통 = [], [], [], []
        self.기준 = (설["칸글자기준"].get(언어) or 설["칸글자기준"]["ko"]) if isinstance(설["칸글자기준"], dict) else 설["칸글자기준"]
        자 = (설.get("자리글") or {}).get("값")
        self.자리글꼴 = re.compile(자) if 자 else None
        self.퍼센트이상 = (설.get("퍼센트이상") or {}).get("값")
        self.꼭넘침 = set()                                    # 길이 상한에서 빼지 않는 문장 때문에 기준을 넘은 칸(자리)

    def 자리글인가(self, 글, 길=()):
        """7차 결함 21. 템플릿 자리글만 있는 칸이면 True(경보를 한 번 남긴다)."""
        if not (글 and self.자리글꼴 and self.자리글꼴.search(글)):
            return False
        t = "템플릿 자리글이 남음: %s 「%s」. 빈 칸으로 보고 뺐습니다. 저자 글을 적거나 칸을 비웁니다" % (".".join("%s" % p for p in 길), 글[:30])
        if t not in self.경보:
            self.경보.append(t)
        return True

    # 저자 글 ────────────────────────────────────────────────────────────
    def 저자글(self, *길):
        v = self.저자원
        for p in 길:
            if isinstance(v, dict):
                v = v.get(p)
            elif isinstance(v, list) and isinstance(p, int) and 0 <= p < len(v):
                v = v[p]
            else:
                return None
        글 = _글(v)
        if self.자리글인가(글, 길):
            return None
        return 저자(글) if 글 else None

    def 한글글(self, *길):
        """한국어 가정에 그 글이 있나(영어 원고가 없어 빠진 것인지 가르는 데 쓴다)."""
        v = self.가정
        for p in 길:
            if isinstance(v, dict):
                v = v.get(p)
            elif isinstance(v, list) and isinstance(p, int) and 0 <= p < len(v):
                v = v[p]
            else:
                return ""
        글 = _글(v)
        return "" if (글 and self.자리글꼴 and self.자리글꼴.search(글)) else 글

    def 없음까닭(self, *길):
        if self.언어 != "ko" and self.한글글(*길):
            return "영어 원고 없음(%s 의 %s)" % (원고파일[self.언어].replace(os.sep, "/"), ".".join("%s" % p for p in 길))
        return "가정에 %s 없음" % ".".join("%s" % p for p in 길)

    def 이름말(self, 한글이름, 기록=True, 대상=None):
        """엔진과 가정이 붙인 한국어 이름 → 이 언어의 말. 한국어판은 틀의 「이름」 이 작업어를 읽는 말로 바꾼다(2차 결함 34).
        영어 말이 없으면 막지 않는다(2차 결함 34): 대상(가정 번호)이 있으면 틀 말 「이름대체」(줄 번호로 부르는 이름)를 쓰고, 없으면 None.
        어느 쪽이든 경보에 「원고의 이름 칸에 적으면 바뀐다」 를 남긴다."""
        표 = self.틀.get("이름") or {}
        if self.언어 == "ko":
            return 이름(표.get(한글이름) or 한글이름)
        원고표 = (self.원고 or {}).get("이름") if isinstance((self.원고 or {}).get("이름"), dict) else {}
        말 = _글(원고표.get(한글이름)) or _글(표.get(한글이름))
        if not 말:                                            # 판정 7회차 O7-4. 원고 · 틀에 없으면 워크북 영어판의 줄 이름(시트라벨)을 찾는다.
            후보 = [한글이름, re.sub(r"^\s*A-\d+\s*", "", "%s" % 한글이름)]   # 「A-186 매입채무 회전일수」 는 번호 뒤 이름으로도 찾는다
            for x in (대상 or []) or (_번호대상(한글이름) or []):
                if ("%s" % x).replace("A-", "").isdigit():
                    try:
                        후보.append(장부.가정이름(int(("%s" % x).replace("A-", "")), self.가정.get("구조")))
                    except Exception:                         # noqa: BLE001
                        pass
            말 = next((v for v in (_글(원고표.get(k)) or _글(표.get(k)) or 시트라벨말(k, self.언어) for k in 후보 if k) if v), "")
        if not 말:                                            # 2026-12-05 미국시험 3회: 한글 없는 이름(Sales-to-Capital)은 그대로, 「영어 이름 + 한국어 꼬리」 는 꼬리만 옮긴다
            말 = 꼬리말(한글이름, self.언어)
        if 말:
            return 이름(말)
        번호 = [("%s" % x).replace("A-", "") for x in (대상 or [])]
        번호 = [x for x in 번호 if x.isdigit()]
        대체 = (self.틀["말"].get("이름대체여럿" if len(번호) > 1 else "이름대체") or "").replace(
            "[[번호]]", self.이름목록(["A-%s" % x for x in 번호])) if 번호 else ""
        if 기록 or 대체:                                      # 판정 7회차 O7-4. 대체 이름을 글에 실으면 기록=False 여도 경보를 남긴다(조용히 「line A-92」 가 나가지 않게)
            t = ("영어 이름 없음: 「%s」. %s. %s 의 「이름」 에 영어 말을 적으면 바뀝니다"
                 % (한글이름, ("대체 이름 「%s」 로 실었습니다" % 대체) if 대체 else "그 문장을 뺐습니다", 원고파일["en"].replace(os.sep, "/")))
            if t not in self.경보:
                self.경보.append(t)
        return 이름(대체) if 대체 else None

    def 이름목록(self, 말들):
        """이름 여럿을 한 덩이로(틀 말 「이름잇기」 · 마지막 앞은 「이름끝잇기」 — 영어 「A, B and C」. 2차 결함 34)."""
        말 = self.틀["말"]
        if len(말들) <= 1:
            return "".join(말들)
        return 말["이름잇기"].join(말들[:-1]) + 말.get("이름끝잇기", 말["이름잇기"]) + 말들[-1]

    # 틀 채우기와 펴기 ─────────────────────────────────────────────────────
    def 채움(self, 키, **칸):
        def 바(mo):
            v = 칸[mo.group(1)]
            if isinstance(v, 이름):
                return _이름열 + v + _이름닫
            if isinstance(v, 저자):
                return _저자열 + v + _저자닫
            return "%s" % v
        return _칸.sub(바, self.틀["틀"][키])

    def 값(self, 키):
        try:
            return 값풀기(self.원, 키)
        except Exception:                                     # noqa: BLE001
            return None

    def 펴기(self, raw):
        """raw(표식 · 자리표시가 든 글) → (편 글, 못 푼 자리표시 목록)."""
        못 = []
        메타, 언어, 원 = self.메타, self.언어, self.원

        def 바꿈(mo):
            안, 꼴 = mo.group(1).strip(), (mo.group(2) or "").strip()
            try:
                if 언어 == "ko" and (안.startswith("눈금:") or 안.split()[0] == "백"):
                    글 = 장부.키풀어글(원, mo.group(0), 메타)
                    if 글 == mo.group(0):
                        raise KeyError(안)
                    return 글
                v = 값풀기(원, 안)
                if not 꼴:
                    부 = 장부.표4키(안, 장부.표4줄들(원.get("민"))).split(":")
                    꼴 = 장부.가정꼴(부[1], 원["가정"].get("구조")) if 부[0] in ("A", "S") and len(부) > 1 and 부[1].isdigit() else "지수2"
                if 꼴 == "글":
                    글 = _글("%s" % (v or ""))
                elif v is None or (꼴 != "연도" and 장부._n(v) is None):
                    raise KeyError(안)
                else:
                    글 = 장부.꼴글(v, 꼴, 메타) if 언어 == "ko" else 영어꼴(v, 꼴, 메타)
                    if (꼴.startswith("퍼") and self.퍼센트이상 is not None and 장부._n(v) is not None
                            and abs(장부._n(v)) > self.퍼센트이상):      # 7차 결함 21. 수준 값을 퍼센트 꼴로 적은 자리표시(297,639,536.8%)
                        t = "퍼센트 값이 이상함: %s 이 %s 로 폅니다(절댓값 %s 넘음. 요약글설정 퍼센트이상). 자리표시의 키 · 꼴을 고칩니다" % (
                            mo.group(0), 글, self.퍼센트이상)
                        if t not in self.경보:
                            self.경보.append(t)
                if not 글:
                    raise KeyError(안)
                return 글
            except Exception:                                 # noqa: BLE001
                못.append(mo.group(0))
                return mo.group(0)
        글 = _표식.sub("", raw)
        글 = 장부.조사맞춰펴기(글, 바꿈) if 언어 == "ko" else _자리표.sub(바꿈, 글)
        if not 못:                                            # 7차 결함 21. 편 뒤에도 키 꼴 자리표시({민:표4:…})가 남으면 못 푼 것으로 친다
            못.extend(re.findall(r"\{[^{}\s]+:[^{}]*\}", 글))
        return 글, 못

    def 문장(self, raw, 자리):
        """문장 하나(raw)를 펴 본다. 못 푼 자리표시가 있으면 그 문장을 뺀다(저자 글이면 불통, 도구 문장이면 빠짐). 되면 raw 를 돌려준다."""
        if not raw:
            return None
        _글자, 못 = self.펴기(raw)
        if 못:
            if _저자열 in raw:
                self.불통.append("못 푼 자리표시: %s 의 %s (저자 글. 키와 꼴을 고칩니다)" % (자리, " ".join(못)))
            else:
                self.빠짐.append({"자리": 자리, "까닭": "재료 없음(자리표시 %s 를 풀지 못함)" % " ".join(못)})
            return None
        return raw

    def 마침(self, raw):
        """문장 끝에 마침표가 없으면 붙인다."""
        끝 = _표식.sub("", raw).rstrip()
        return raw if (not 끝 or 끝[-1] in ".!?。」\"”)") else raw + "."

    def 잇기(self, 문장들, 자리, 먼저=(), 꼭=(), 짧은꼴=()):
        """문장(raw)들을 칸 글자 기준 안에서 차례로 잇는다. 첫 문장은 늘 싣는다.
        `먼저` 는 자리를 먼저 잡는 문장들이다(실리는 차례는 그대로다. 칸이 모자라면 `먼저` 에 없는 문장부터 빠진다).
        `꼭` 은 길이 상한에서 빼지 않는 문장들이다. `짧은꼴` 은 (문장, 짧은 문장[, 딸린 문장]) 짝이다: 그 문장이 칸에 안 들면
        짧은 문장으로 바꿔 빼지 않고 싣는다. 딸린 문장은 그 문장이 제 꼴로 실릴 때만 바로 뒤에 붙인다(길이 상한에서 빼지 않는다)."""
        있는 = [x for x in 문장들 if x]
        든 = lambda x, 목: any(x is y for y in 목)            # noqa: E731
        차례 = sorted(range(len(있는)), key=lambda i: (i != 0, not 든(있는[i], 꼭), not 든(있는[i], 먼저), i))
        실, 길, 딸 = set(), 0, {}
        for i in 차례:
            짝 = next((t for t in 짧은꼴 if t[0] is 있는[i]), None)
            n = len(self.펴기(있는[i])[0])
            if 실 and 길 + 1 + n > self.기준 and not 든(있는[i], 꼭):
                if 짝 is None or not 짝[1]:
                    self.알림.append("길이 상한으로 뺀 문장: %s 의 %d째 문장(%d자)" % (자리, i + 1, n))
                    continue
                self.알림.append("길이 상한으로 짧은 꼴로 바꾼 문장: %s 의 %d째 문장(%d자)" % (자리, i + 1, n))
                있는[i] = 짝[1]
                n = len(self.펴기(짝[1])[0])
            elif 짝 is not None and len(짝) > 2 and 짝[2]:
                딸[i] = 짝[2]
                n += 1 + len(self.펴기(짝[2])[0])
            실.add(i)
            길 += n + (1 if len(실) > 1 else 0)
        if 길 > self.기준 and (꼭 or 짧은꼴):                  # 빼지 않는 문장이 칸을 넘겼다. 칸 길이는 경보가 아니라 알림(넘김 배수 안일 때)
            self.꼭넘침.add(자리)
        return " ".join(있는[i] + (" " + 딸[i] if i in 딸 else "") for i in sorted(실))


def 값풀기(원, 안):
    """자리표시의 키 또는 식 → 값(장부.키풀어글 과 같은 셈)."""
    줄들 = 장부.표4줄들((원 or {}).get("민"))
    부 = 안.split()
    if 부 and 부[0] in 장부._연산:
        return 장부.식값(장부.식키바꿈(장부.식만들기(부), 줄들), 원)
    return 장부.키풀기(장부.표4키(안, 줄들), 원)


# ── 역산값의 근거 범위 판정 ───────────────────────────────────────────────
# 손잡이 하나만 돌려 종가에 맞춘 값(엔진 민감도 표 Ⅳ 의 내재값)이 그 손잡이의 근거 범위 안인가. 문턱을 새로 두지 않고 이미 있는 재료만 읽는다.
#   엔진 비고     엔진이 그 값을 성립 범위 밖으로 적었다(`엔진.민감도.역산비고`: 무위험이자율보다 낮은 WACC, 무위험이자율보다 높은 영구성장률 등). 밖
#   세 시나리오   그 손잡이의 비관 · 기준 · 낙관 값(WACC, 영구기간 · 예측 끝 영업이익률, 예측기간 매출 증가율, 번호 가정의 값)
#   연간 실적     영업이익률 손잡이: 연간 실적 열의 영업이익률(반기 · 분기 열은 넣지 않는다)
#   정상화 범위   영구기간 영업이익률: 가정 950 · 951 이 둘 다 있을 때
#   다른 산정     WACC: 세 시나리오가 한 값일 때만. 기준 값과, 저자가 반대 논거에서 WACC 를 값으로 놓은 것 · 가정의 자본비용 대안 사양.
#                 다른 산정의 값이 없는 쪽(기준 값 너머)으로 벗어난 값은 판정하지 않는다
# 범위 가운데 하나라도 그 값을 품으면 「안」, 범위가 있는데 모두 벗어나면 「밖」, 범위가 없으면(한 값뿐인 것은 범위가 아니다) 판정하지 않는다(None).
def _매출CAGR키(부, 원):
    """장부 키 「매출CAGR:<시나리오>」: 엔진이 표 Ⅳ 의 매출 증가율 줄에 쓰는 것과 같은 셈(`엔진.민감도.매출CAGR`)."""
    return 장부._민감도.매출CAGR(원["R"][부[1]])


장부.덧머리.setdefault("매출CAGR", _매출CAGR키)


def _기간(m):
    try:
        기 = m.원["R"]["기준"]["기간"]
        return 기["열"], 기["속성"]
    except (KeyError, TypeError):
        return [], {}


def _연간실적열(m):
    열, 속 = _기간(m)
    return [c for c in 열 if (속.get(c) or {}).get("구분") == "실적" and (속.get(c) or {}).get("개월") == 12]


def _끝예측(m):
    try:
        return m.원["R"]["기준"]["요약"].get("마지막예측열")
    except (KeyError, TypeError, AttributeError):
        return None


def _해말(m, c):
    """기간 열 → 읽는 말. 역년과 같은 회계연도는 연도로, 1월 시작 6개월은 상반기, 7월 시작 6개월은 하반기(틀 말 「상반기」 · 「하반기」),
    그 밖은 기간 표기에서 실적 · 예측 꼬리(A · E)를 뗀 것(2차 결함 34 — 「1H26A」 같은 작업어를 결론 글에 내지 않는다)."""
    속 = (_기간(m)[1].get(c) or {})
    끝 = "%s" % (속.get("종료일") or "")
    시 = "%s" % (속.get("시작일") or "")
    if 속.get("개월") == 12 and 끝.endswith("-12-31") and 속.get("회계연도"):
        return 이름(m.틀["말"]["해"].replace("[[연도]]", "%d" % int(속["회계연도"])))
    if 속.get("개월") == 6 and len(끝) >= 4 and 끝[:4].isdigit():
        반 = "상반기" if (시[5:10] == "01-01" and 끝.endswith("-06-30")) else ("하반기" if (시[5:10] == "07-01" and 끝.endswith("-12-31")) else None)
        if 반 and m.틀["말"].get(반):
            return 이름(m.틀["말"][반].replace("[[연도]]", 끝[:4]))
    표 = "%s" % (속.get("표기") or c)
    return 이름(표[:-1] if (len(표) > 2 and 표[-1] in "AE" and 표[-2].isdigit()) else 표)


def _역산범위(m, r):
    """표 Ⅳ 의 줄 하나 → 근거 범위들 [[(잣대 갈래, 장부 키, 값, 시나리오 또는 None), …], …]."""
    대 = ["%s" % x for x in (r.get("대상") or [])]
    if not 대:
        return []

    def 셋(키틀):
        return [("시나리오", 키틀 % s, 장부._n(m.값(키틀 % s)), s) for s in 시나리오들]

    def 실적():
        낸 = []
        for c in _연간실적열(m):
            키 = "÷ R:기준:2.DCF:15:%s R:기준:2.DCF:11:%s" % (c, c)
            낸.append(("실적", 키, 장부._n(m.값(키)), None))
        return 낸
    범위, 첫 = [], 대[0]
    if set(대) <= set(장부._민감도.WACC대상):
        세 = 셋("R:%s:WACC:예측기간:WACC")
        범위.append(세)
        if len({round(b[2], 9) for b in 세 if b[2] is not None}) <= 1:
            덧 = [("기준",) + b[1:] for b in 세 if b[3] == "기준"]
            목 = (m.가정.get("Narrative") or {}).get("반대논거") if isinstance(m.가정.get("Narrative"), dict) else None
            try:
                논 = 시나리오귀속.반대논거들(목 if isinstance(목, list) else [])
            except Exception:                                 # noqa: BLE001
                논 = []
            for j, x in 논:
                바 = x.get("바꿈") if isinstance(x.get("바꿈"), list) else [x]
                놓 = {("%s" % b.get("가정")).strip(): (k, 장부._n(b.get("값"))) for k, b in enumerate(바)
                     if isinstance(b, dict) and b.get("방식") == "값" and b.get("열") is None}
                if all(d in 놓 and 놓[d][1] is not None for d in 대) and len({round(놓[d][1], 12) for d in 대}) == 1:
                    k, v = 놓[첫]
                    덧.append(("반대", ("N:반대논거:%d:바꿈:%d:값" % (j, k)) if isinstance(x.get("바꿈"), list) else "N:반대논거:%d:값" % j, v, None))
            try:
                import 자본비용옮기기 as _자본                    # noqa: PLC0415
                블 = _자본.읽기(m.가정, m.원.get("부록"))[0]
                for x in ((블 or {}).get("대안") or []):
                    v = 장부._n(_자본.대안WACC(m.가정, x)[0])
                    if v is not None:
                        덧.append(("대안", "상:%r" % v, v, None))
            except Exception:                                 # noqa: BLE001
                pass
            범위.append(덧)
    elif 첫 in ("영구이익률가감", "213"):
        범위.append(실적())
        정 = [("정상화", "S:%s:기준" % k, 장부._n(m.값("S:%s:기준" % k)), None) for k in ("950", "951")]
        if all(b[2] is not None for b in 정):
            범위.append(정)
        범위.append(셋("R:%s:2.DCF:42"))
    elif 첫 == "목표마진":
        범위.append(실적())
        범위.append(셋("R:%s:요약:마지막해영업이익률"))
    elif 첫 == "매출성장":
        범위.append(셋("매출CAGR:%s"))
    elif len(대) == 1 and 첫.isdigit():
        if 첫 in (m.가정.get("시점가정") or {}):
            범위.append(셋("S:" + 첫 + ":%s"))
        elif 첫 in (m.가정.get("가정") or {}) and _끝예측(m):
            범위.append(셋("A:" + 첫 + ":%s:" + _끝예측(m)))
    return 범위


def _역산판정(m, r, 꼴):
    """표 Ⅳ 의 풀린 줄 하나 → {"판정": 안 · 밖 · None, "높낮": 높 · 낮(근거 범위의 어느 쪽으로 벗어났나), "잣대": 견준 끝의 글(raw) 또는 None}."""
    v = 장부._n(r.get("내재값"))
    낸 = {"판정": None, "높낮": None, "잣대": None}
    if v is None:
        return 낸
    대 = ["%s" % x for x in (r.get("대상") or [])]

    def 잣대글(끝):
        갈, 키, _v, 시 = 끝
        if 갈 == "시나리오":
            return m.채움("잣대.시나리오", 시=이름(m.틀["말"]["시나리오"][시]), 끝키=키, 꼴=꼴)
        if 갈 == "실적":
            return m.채움("잣대.실적높" if 낸["높낮"] == "높" else "잣대.실적낮", 끝키=키, 꼴=꼴)
        return m.채움("잣대." + 갈, 끝키=키, 꼴=꼴)
    if ("%s" % (r.get("비고") or "")).strip():                # 엔진이 성립 범위 밖으로 적은 값
        낸["판정"] = "밖"
        rf키 = "R:기준:WACC:예측기간:Rf"
        rf = 장부._n(m.값(rf키))
        if rf is not None and 대 and ((set(대) <= set(장부._민감도.WACC대상) and v < rf) or (대 == ["212"] and v > rf)):
            낸["높낮"] = "낮" if v < rf else "높"
            낸["잣대"] = 잣대글(("무위험", rf키, rf, None))
        return 낸
    끝들 = []
    for 범 in _역산범위(m, r):
        있 = [b for b in 범 if b[2] is not None]
        if not 있 or max(b[2] for b in 있) - min(b[2] for b in 있) < 1e-9:      # 한 값은 범위가 아니다
            continue
        if min(b[2] for b in 있) - 1e-9 <= v <= max(b[2] for b in 있) + 1e-9:
            낸["판정"] = "안"
            return 낸
        끝들 += 있
    if not 끝들:
        return 낸
    위, 아래 = max(끝들, key=lambda b: b[2]), min(끝들, key=lambda b: b[2])
    if v > 위[2]:
        끝, 낸["높낮"] = 위, "높"
    elif v < 아래[2]:
        끝, 낸["높낮"] = 아래, "낮"
    else:                                                     # 떨어진 두 범위의 사이: 가까운 끝과 견준다
        끝 = min(끝들, key=lambda b: abs(b[2] - v))
        낸["높낮"] = "높" if v > 끝[2] else "낮"
    if 끝[0] == "기준":                                      # 다른 산정의 값이 없는 쪽으로 벗어났다: 그쪽에는 견줄 근거가 없다
        낸["높낮"] = None
        return 낸
    낸["판정"], 낸["잣대"] = "밖", 잣대글(끝)
    return 낸


# ── 구획 짓기 ─────────────────────────────────────────────────────────────
def 결합분포있음(결):
    """결합민감도 재료에 분포(P5 · P95)가 있는가."""
    분 = (결 or {}).get("분포") if isinstance(결, dict) else None
    return isinstance(분, dict) and 장부._n(분.get("P5")) is not None and 장부._n(분.get("P95")) is not None


def 짝꼴미정(결, 가정):
    """판정 2회차 3번. 결합 분포가 사람이 정하지 않은 짝 꼴(설정 기본)로 흔든 짝 무리를 담았으면 그 꼴 이름(같은분위 · 같은변동률), 아니면 None.
    가정 `민감도.짝[i].꼴` 이 그 무리 자리에 적혀 있으면 None(사람이 정한 꼴이다)."""
    짝들 = (((가정 or {}).get("민감도") or {}).get("짝") if isinstance(가정, dict) else None) or []
    for r in ((결 or {}).get("짝무리") or []) if isinstance(결, dict) else []:
        if not isinstance(r, dict) or r.get("꼴출처") == "가정(사람)" or r.get("꼴") not in ("같은분위", "같은변동률"):
            continue
        번 = [int(x) for x in re.findall(r"짝\[(\d+)\]", " ".join("%s" % x for x in (r.get("자리") or [])))]
        if any(0 <= i < len(짝들) and isinstance(짝들[i], dict) and 짝들[i].get("꼴") for i in 번):
            continue
        return r["꼴"]
    return None


def 결합음수조건(결, 기, 갈):
    """결합 분포의 음수 판 몫이 판단값 `갈림.결합음수몫문턱` 을 넘거나 P50 이 기준 주당가치와 부호가 다른가(대한유화 오픈 판정 B)."""
    if not isinstance(결, dict):
        return False
    p50 = 장부._n((결.get("분포") or {}).get("P50"))
    음 = 장부._n(결.get("음수몫"))
    문턱 = 장부._n(((갈 or {}).get("결합음수몫문턱") or {}).get("값"))
    기 = 장부._n(기) if 기 is not None else 장부._n(결.get("기준주당"))
    if 음 is not None and 문턱 is not None and 음 > 문턱:
        return True
    return p50 is not None and 기 is not None and (p50 > 0) != (기 > 0)


def 표본부족옮김(결, 설):
    """판정 3회차 S2(제일기획). 결합 손잡이 가운데 근거 표본이 적다는 표지(설정 `갈림.표본부족표지`)가 출처에 있고
    근거 범위가 지금 값을 감싸지 않는(`범위밖`) 것. 이런 손잡이는 모든 판에서 지금 값의 한쪽에 서 분포를 통째로 옮긴다. 설정이 없으면 []."""
    표지 = ((설.get("갈림") or {}).get("표본부족표지") or {}).get("값") or []
    if not isinstance(결, dict):
        return []
    # 판정 5회차 J5-1. 결합민감도가 거친 바퀴의 「범위 근거 약」 표지를 손잡이 `범위약` 에 싣는다. 출처 낱말이 없어도 그 표지를 읽는다
    return [h for h in (결.get("손잡이") or []) if isinstance(h, dict) and h.get("범위밖")
            and (h.get("범위약") or any(t in "%s" % (h.get("출처") or "") for t in 표지))]


def 결합쏠림(결):
    """12차 한섬 Q2. 결합민감도가 기준 자리 경보에서 적은 `쏠림손잡이`(분포를 한쪽으로 민 손잡이). 대상은 손잡이 표에서 이름으로 찾는다. 없으면 []."""
    if not isinstance(결, dict):
        return []
    대상 = {h.get("이름"): h.get("대상") for h in (결.get("손잡이") or []) if isinstance(h, dict)}
    return [dict(h, 대상=h.get("대상") or 대상.get(h.get("이름"))) for h in (결.get("쏠림손잡이") or []) if isinstance(h, dict) and h.get("이름")]


def _글이름(말):
    """12차. 결합 손잡이 이름을 글에 실을 꼴로 다듬는다: 긴 줄표(U+2014)는 쉼표로, 끝의 「(판단 칸 …)」 표지는 뺀다(14번 시트가 원래 이름을 싣는다)."""
    t = re.sub(r"\s*\u2014\s*", ", ", "%s" % (말 or ""))
    return re.sub(r"\s*\(판단 칸 [^()]*\)\s*$", "", t).strip() or None


def _번호대상(이름_):
    """「A-080 경비 1」 꼴 이름의 가정 번호(영어판 대체 이름용). 없으면 None."""
    mo = re.match(r"\s*A-(\d+)", "%s" % (이름_ or ""))
    return [mo.group(1)] if mo else None


def 결합단서문(m, 결, 쏠=()):
    """12차 코웨이 Q19 · M5. 결합 분포를 「근거 범위 안에서 함께 움직인 계산」 으로 적을 때, 함께 움직인 손잡이 가운데 지금 값이 범위 밖이거나
    (`범위밖`) 범위 근거가 약한(`범위약`) 것이 있으면 이름과 함께 단서를 붙인다(분포를 민 손잡이로 이미 적은 것은 뺀다). 문장 목록을 낸다.
    결합에 넣지 않은 손잡이(`뺀손잡이`)는 한계 구획이 적는다(`결합뺀문`)."""
    낸 = []
    # 판정 7회차 Q19(코웨이). `쏠` 은 앞 문장이 이름으로 실제로 적은 손잡이다(부르는 쪽이 넘긴다). 범위 밖 손잡이는 넷이어도 모두 이름으로 적고,
    # 범위만 약한 손잡이는 모두 합쳐 셋까지 채운다. 범위 밖 손잡이가 든 문장은 부르는 쪽이 길이 상한에서 빼지 않는다(`결합단서밖`)
    이미 = {h.get("이름") if isinstance(h, dict) else h for h in (쏠 or ())}
    밖 = [h for h in (결.get("손잡이") or []) if isinstance(h, dict) and h.get("범위밖") and h.get("이름") not in 이미]
    약 = [h for h in (결.get("손잡이") or []) if isinstance(h, dict) and h.get("범위약") and not h.get("범위밖") and h.get("이름") not in 이미]
    단 = 밖 + 약[:max(0, 3 - len(밖))]
    말들 = [x for x in (_글이름(m.이름말(h.get("이름") or "", 기록=False, 대상=h.get("대상"))) for h in 단) if x]
    m.결합단서밖, m.결합단서짧음 = False, None
    if 말들:
        은 = 장부.조사(말들[-1], "은", "는") if m.언어 == "ko" else ""
        t = m.문장(m.채움("갈림.범위단서", 이름=이름(m.이름목록(말들)), 은=은), "결론.갈림")
        if t:
            낸.append(t)
            m.결합단서밖 = bool(밖)
            if m.틀["틀"].get("갈림.범위단서짧음"):
                m.결합단서짧음 = m.문장(m.채움("갈림.범위단서짧음", 이름=이름(m.이름목록(말들)), 은=은), "결론.갈림")
    return 낸


def 결합뺀문(m):
    """12차 코웨이 M3 · 한섬 Q3. 근거 범위가 있는데 결합 분포에 넣지 않은 손잡이(`_raw/결합민감도.json` 의 `뺀손잡이`)의 수와 이름(앞 셋).
    까닭은 14번 결합 구획이 싣는다. 결합 분포가 없거나 뺀 손잡이가 없으면 None."""
    결 = (m.원.get("파일") or {}).get("결합민감도")
    if not isinstance(결, dict) or not 결합분포있음(결):
        return None
    뺀 = [x for x in (결.get("뺀손잡이") or []) if isinstance(x, dict) and x.get("이름")]
    if not 뺀:
        return None
    뺀.sort(key=lambda x: -(장부._n(x.get("최대변화")) or 0))       # 홀로 흔든 주당 변화가 큰 차례(없으면 뒤)
    말들 = [x for x in (_글이름(m.이름말(x["이름"], 기록=False, 대상=_번호대상(x["이름"]))) for x in 뺀[:2]) if x]
    return m.채움("한계.결합뺌" if 말들 else "한계.결합뺌수", 수=len(뺀), 이름=이름(m.이름목록(말들)))


def 견줌창단절(m):
    """판정 3회차 S1(대한유화). 반기 견줌의 창(전년 같은 기간 시작부터 기준일까지)에 걸린 연결 범위 변동(편입 · 처분 따위)을 이미 있는 산출에서 읽는다.
    읽는 곳: A2 `원천_조립.json` 의 `앵커.구조단절후보`(해 · 종류 · 의심), `넘긴몫.json` 의 「구조 단절」 원천 물음 글,
    가정 `관측.구조블록시작연도`(사람이 끊은 해). 창은 재무기준일의 해와 그 전해다(전년 같은 기간 누계가 전해에 놓인다).
    돌려주는 것: 창에 걸린 단절 [{해, 종류, 글, 출처}] 목록. 어느 재료도 못 읽으면 None(부르는 쪽은 옛 경보 글을 그대로 쓴다)."""
    try:
        import 잔여기간 as _잔                                   # noqa: PLC0415
        F = _잔._재무기준일글(m.가정) or (m.메타.get("평가기준일") or "")
        끝해 = int(("%s" % F)[:4])
    except Exception:                                         # noqa: BLE001
        return None
    읽음, 걸림 = False, []

    def 더(해, 종류, 글, 출처, 덧=None):
        if 끝해 - 1 <= 해 <= 끝해 and not any(x["해"] == 해 for x in 걸림):
            걸림.append(dict({"해": 해, "종류": 종류 or "구조 단절", "글": 글 or "", "출처": 출처}, **(덧 or {})))

    for 이름_ in ("원천_조립.json", os.path.join("도구원본", "원천_조립.json")):
        조 = _raw읽기(m, 이름_)
        앵 = 조.get("앵커") if isinstance(조, dict) else None
        후보 = 앵.get("구조단절후보") if isinstance(앵, dict) else None
        if isinstance(후보, list):
            읽음 = True
            for x in 후보:
                해들 = re.findall(r"\d{4}", "%s" % x.get("해", "")) if isinstance(x, dict) else []
                if 해들:                                        # 「앞해 이음 뒷해」 의 뒷해가 범위가 바뀐 해
                    더(int(해들[-1]), x.get("종류"), x.get("의심"), "_raw/%s 앵커.구조단절후보" % 이름_.replace(os.sep, "/"), _단절덧(x, int(해들[-1])))
            break
    넘 = _raw읽기(m, "넘긴몫.json")
    if isinstance(넘, dict) and isinstance(넘.get("줄"), list):
        읽음 = True
        for q in 넘["줄"]:
            mo = re.match(r"\s*구조 단절 (\d{4})\D+(\d{4})\s*:\s*(.*)", (q.get("글") if isinstance(q, dict) else None) or "")
            if mo:
                더(int(mo.group(2)), None, mo.group(3), "_raw/넘긴몫.json 원천 물음")
    블 = (m.가정.get("관측") or {}).get("구조블록시작연도") if isinstance(m.가정.get("관측"), dict) else None
    if isinstance(블, int) and not isinstance(블, bool):
        읽음 = True
        더(블, "구조 블록 시작", "사람이 끊은 해", "가정 관측.구조블록시작연도")
    return 걸림 if 읽음 else None


_날짜꼴 = re.compile(r"((?:19|20)\d{2})\s*[-./년]\s*(\d{1,2})\s*[-./월]\s*(\d{1,2})")


def _단절덧(x, 해):
    """판정 5회차 D5-2. 구조 단절 후보의 신호에서 편입일(그 해의 날짜 꼴)과 기여 매출(`기여매출`)을 읽는다. 없으면 빈 사전."""
    덧 = {}
    글들 = ["%s" % x.get("의심") or ""] + ["%s" % (y.get("글") or "") for y in (x.get("신호") or []) if isinstance(y, dict)]
    for 글 in 글들:
        for mo in _날짜꼴.finditer(글):
            try:
                d = datetime.date(int(mo.group(1)), int(mo.group(2)), int(mo.group(3)))
            except ValueError:
                continue
            if d.year == 해:
                덧["날짜"] = d
                break
        if "날짜" in 덧:
            break
    for y in (x.get("신호") or []):
        if isinstance(y, dict) and isinstance(y.get("기여매출"), (int, float)) and not isinstance(y.get("기여매출"), bool):
            덧["기여매출"] = y["기여매출"]
            for k in ("기여매출_개월", "기여매출_연환산"):           # 판정 6회차 D6-2. 원천이 취득일을 읽었으면 개월 수와 연환산 값
                if isinstance(y.get(k), (int, float)) and not isinstance(y.get(k), bool):
                    덧[k] = y[k]
            break
    # 판정 6회차 D6-2. 원천이 사업결합 주석에서 읽은 취득일(`취득일`, 여럿이면 목록)이 글 속 날짜보다 먼저다
    for y in (x.get("신호") or []):
        취 = y.get("취득일") if isinstance(y, dict) else None
        날들 = []
        for t in (취 if isinstance(취, list) else [취]):
            mo = _날짜꼴.fullmatch("%s" % (t or "").strip())
            if mo:
                try:
                    d = datetime.date(int(mo.group(1)), int(mo.group(2)), int(mo.group(3)))
                except ValueError:
                    continue
                if d.year == 해:
                    날들.append(d)
        if 날들:
            덧["날짜들"] = sorted(set(날들))
            덧["날짜"] = 덧["날짜들"][0]
            break
    return 덧


def _범위효과글(m, 단절, 누계말, 잔여말):
    """판정 5회차 D5-2. 견줌 창에 걸린 편입이 누계 · 잔여 두 증가율 가운데 어느 쪽에 범위 변동 효과를 싣는지 적는다.
    편입 회사가 그 기간에 연결된 몫이 올해와 전년 같은 기간에서 다르면 그 증가율이 효과를 품는다. 편입일을 알면 셈하고, 해만 알면
    올해 편입은 두 증가율 모두, 전년 편입은 누계 증가율만 확정이고 잔여 기간 증가율은 편입이 전년 하반기 시작 전인지에 달렸다고 적는다."""
    try:
        import 기준일 as _기                                   # noqa: PLC0415
        F = _기.재무기준일(m.가정)
        결 = int(((m.가정.get("기간") or {}).get("결산월")) or 12)
    except Exception:                                         # noqa: BLE001
        return None
    시작 = datetime.date(F.year, 1, 1) if 결 == 12 else datetime.date(F.year if F.month > 결 else F.year - 1, 결 + 1, 1)
    끝 = datetime.date(시작.year + 1, 시작.month, 1) - datetime.timedelta(days=1)

    def 앞해(d):
        try:
            return d.replace(year=d.year - 1)
        except ValueError:
            return d.replace(year=d.year - 1, day=28)

    def 몫(D, a, b):
        if D <= a:
            return 1.0
        if D > b:
            return 0.0
        return ((b - D).days + 1) / float((b - a).days + 1)
    누 = (시작, F, 앞해(시작), 앞해(F))
    잔 = (F + datetime.timedelta(days=1), 끝, 앞해(F) + datetime.timedelta(days=1), 앞해(끝))
    글 = []
    # 판정 6회차 D6-1. 기여 매출은 원천 통화 단위(원)의 날 숫자다. 넘긴 몫 · 거친 바퀴와 같은 백만 단위로 적는다
    통 = ("%s" % ((m.가정.get("메타") or {}).get("표시통화") or "KRW")).upper() if isinstance(m.가정.get("메타"), dict) else "KRW"
    단 = _경보말(m, "단원") if 통 == "KRW" else " " + 통
    잇 = _경보말(m, "잇기")
    for x in 단절:
        크 = _경보말(m, "편입크기", v="{:,.0f}".format(x["기여매출"] / 1e6), 단=단) if x.get("기여매출") is not None else ""
        if x.get("기여매출") is not None and x.get("기여매출_연환산") is not None:     # 판정 6회차 D6-2. 기여 매출은 취득일 뒤 몫이다
            크 += _경보말(m, "편입연환산", 개월=_경보말(m, "편입개월", g="%g" % x["기여매출_개월"]) if x.get("기여매출_개월") is not None else "",
                         v="{:,.0f}".format(x["기여매출_연환산"] / 1e6), 단=단)
        D = x.get("날짜")
        Ds = [d for d in (x.get("날짜들") or [D]) if isinstance(d, datetime.date)]
        if Ds:
            # 편입이 여럿이면 어느 하나라도 두 기간의 몫이 다르면 그 증가율이 효과를 품는다
            품 = [말 for 말, (a, b, c, d) in ((누계말, 누), (잔여말, 잔)) if any(abs(몫(E, a, b) - 몫(E, c, d)) > 1e-9 for E in Ds)]
            유 = [말 for 말 in (누계말, 잔여말) if 말 not in 품]
            글.append(_경보말(m, "편입일있음", 해="%d" % x["해"], 날=잇.join(E.isoformat() for E in Ds), 크=크,
                             품=_경보말(m, "편입품음", 목록=잇.join(품)) if 품 else _경보말(m, "편입같은범위"),
                             유=_경보말(m, "편입유기", 목록=잇.join(유)) if 품 and 유 else ""))
        elif x["해"] >= F.year:
            글.append(_경보말(m, "편입올해", 해="%d" % x["해"], 크=크))
        else:
            글.append(_경보말(m, "편입전년", 해="%d" % x["해"], 크=크, 누=누계말, 잔=잔여말, d=잔[2].isoformat()))
    return _경보말(m, "문장잇기").join(글) if 글 else None


def 작은편입글(m, 단절):
    """판정 7회차 M9. 견줌 창에 걸린 범위 변동이 모두 크기를 잰 편입이고 그 크기가 판단값 `거친범위.편입크기문턱`(정합설정.json, 거친 바퀴와 같은 값) 아래면
    그 사실을 적은 글, 아니면 None. 크기는 거친 바퀴와 같은 셈(`거친바퀴._편입크기재기`: 기여매출 ÷ 전년 매출)이고, 연환산이 있으면 큰 쪽을 쓴다.
    크기를 모르는 편입 · 사람이 끊은 해(관측.구조블록시작연도)가 하나라도 있으면 None(옛 글을 쓴다)."""
    판 = 편입크기판정(m, 단절)
    return 판[1] if 판 and 판[0] == "작음" else None


def 편입크기판정(m, 단절):
    """판정 8회차 K8-1. 견줌 창 편입의 크기 판정. 낸다: ("작음", 글) · ("모름", [해]) · None.
    「작음」: 모두 크기를 재었고 판단값 `거친범위.편입크기문턱` 아래(판정 7회차 M9). 문턱 이상인 편입이 하나라도 있으면 None(옛 글: 범위 변동 탓일 수 있다).
    「모름」: 문턱 이상으로 잰 편입은 없고 크기를 못 잰 편입이 있다(옛 원천 · 기여매출 없음 · 재료를 못 읽음). 그러면 범위 변동 탓인지 가릴 수 없다."""
    if not 단절:
        return None
    try:
        import 거친바퀴 as _거                                   # noqa: PLC0415
        문 = 장부._n(_거.거친범위설정().get("편입크기문턱"))
        A2 = _거._A2읽기(m.경로, m.가정)
    except Exception:                                         # noqa: BLE001
        return ("모름", [x.get("해") for x in 단절])
    if 문 is None:
        return None
    조각, 모름 = [], []
    for x in 단절:
        if not ("%s" % x.get("출처") or "").startswith("_raw/원천_조립") or not isinstance(A2, dict):
            모름.append(x.get("해"))
            continue
        try:
            크 = _거._편입크기재기(m.가정, {}, A2, int(x["해"]))
        except Exception:                                     # noqa: BLE001
            모름.append(x.get("해"))
            continue
        잰 = [v for v in (크.get("기여매출비"), 크.get("기여매출연환산비")) if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if not 잰:
            모름.append(x.get("해"))
            continue
        if max(잰) >= 문:
            return None
        조각.append(_경보말(m, "작은편입조각", 해="%d" % x["해"], p="%.2f" % (max(잰) * 100),
                           기준=_경보말(m, "작은편입연환산자") if 크.get("기여매출연환산비") is not None
                           and max(잰) == 크.get("기여매출연환산비") else _경보말(m, "작은편입자")))
    if 모름:
        return ("모름", 모름)
    return ("작음", _경보말(m, "작은편입끝", 조각=_경보말(m, "잇기").join(조각), 문="%.2f" % (문 * 100)))


def 반기견줌(m):
    """11차 제일기획 결함 16. 반기 · 분기 기준일 회차에서 기준 시나리오 잔여 기간 매출의 전년 같은 기간 대비 증가율을 누계 실적의 전년 같은
    기간 대비 증가율과 견준다. 차가 판단값 `반기견줌.값` 을 넘으면 경보 글, 아니면 None. 전년 같은 기간 누계는 잔여기간.py 의 재료를 그대로 읽는다.
    잔여 열이 없거나 재료가 없으면 견주지 않는다(None)."""
    문턱 = 장부._n(((m.설.get("반기견줌") or {}).get("값")))
    if 문턱 is None:
        return None
    try:
        import 잔여기간 as _잔                                   # noqa: PLC0415
        R들 = {시: m.원["R"][시] for 시 in 시나리오들 if 시 in (m.원.get("R") or {})}
        사정 = _잔.상황(m.가정, m.경로, R들)
        if not 사정:
            return None
        P = 장부._n(_잔.전년동기재료(m.가정, m.경로).get("합계"))
    except Exception:                                         # noqa: BLE001
        return None
    d = (사정.get("시나리오") or {}).get("기준") or {}
    N, F, 잔매 = 장부._n(d.get("누계")), 장부._n(d.get("전년")), 장부._n(d.get("잔여매출"))
    if None in (N, F, 잔매, P) or P <= 0 or F - P <= 0:
        return None
    누율, 잔율 = N / P - 1, 잔매 / (F - P) - 1
    if abs(잔율 - 누율) <= 문턱:
        return None
    머리 = _경보말(m, "반기머리", 잔여="%s" % (사정.get("잔여"),), 잔율="%+.1f%%" % (잔율 * 100), 누계="%s" % (사정.get("누계"),),
                누율="%+.1f%%" % (누율 * 100), 차="%.1f%%" % (abs(잔율 - 누율) * 100), 문턱="%.1f%%" % (문턱 * 100))
    # 판정 3회차 S1. 견줌 창에 연결 범위 변동이 걸리면 두 증가율 모두 편입 · 처분 효과를 품어 유기 증가율이 아니다.
    # 전년 동기 길은 그 효과를 잔여 기간에 한 번 더 싣는다. 그래서 그 사실을 적고 전년 동기 길 권고를 거둔다. 재료를 못 읽으면 옛 글
    단절 = 견줌창단절(m)
    크판 = 편입크기판정(m, 단절) if 단절 else None
    작 = 크판[1] if 크판 and 크판[0] == "작음" else None
    if 작:
        # 판정 7회차 M9(코웨이). 창에 걸린 편입이 모두 크기를 재었고 판단값 `거친범위.편입크기문턱` 아래면 차를 범위 변동 탓으로 돌리지 않고
        # 전년 동기 길을 막지도 않는다. 차는 설명되지 않은 것으로 적는다
        return 머리 + _경보말(m, "반기작은편입", 단절=_경보말(m, "잇기").join(
            "%d %s: %s [%s]" % (x["해"], x["종류"], x["글"][:80], x["출처"]) for x in 단절), 작=작)
    if 단절:
        # 판정 5회차 D5-2. 「두 증가율 모두 범위 변동 효과를 품는다」 는 편입이 전년 하반기에 이미 온전하면 틀린다(잔여 기간 증가율은 유기).
        # 편입일을 알면 어느 쪽이 품는지 셈하고, 모르면 조건으로 적는다
        효 = _범위효과글(m, 단절, _경보말(m, "누계말", x="%s" % (사정.get("누계"),)), _경보말(m, "잔여말", x="%s" % (사정.get("잔여"),)))
        if 크판 and 크판[0] == "모름":
            # 판정 8회차 K8-1(코웨이 옛 원천). 편입 크기를 모르면 이 차가 범위 변동 탓인지 가릴 수 없다. 전년 동기 길을 막지도 권하지도 않는다
            return 머리 + _경보말(m, "반기편입크기모름", 단절=_경보말(m, "잇기").join(
                "%d %s: %s [%s]" % (x["해"], x["종류"], x["글"][:80], x["출처"]) for x in 단절),
                효=효 or _경보말(m, "반기편입일모름"), 해=_경보말(m, "잇기").join("%s" % y for y in 크판[1]))
        return 머리 + _경보말(m, "반기단절", 단절=_경보말(m, "잇기").join(
            "%d %s: %s [%s]" % (x["해"], x["종류"], x["글"][:80], x["출처"]) for x in 단절),
            효=효 or _경보말(m, "반기편입일모름"))
    return 머리 + _경보말(m, "반기기본")


def 기간머리글(가정, 가정경로):
    """판정 5회차 O5-1. 자체검사가 요약 관문과 같은 기간 머리 경보를 읽게 한다. 한국어 요약 글을 (쓰지 않고) 지어 `기간머리검사` 를 돈다.
    돌려주는 것: 경보 글 목록. 못 지으면 빈 목록."""
    try:
        가, 설, 원, _꼴 = 재료읽기(가정경로)
        _낸, m, raw표 = 짓기(가, 가정경로, "ko", 원, 설)
        return [t for t in m.경보 if t.startswith("기간 머리")]
    except Exception:                                         # noqa: BLE001
        return []


def 반기견줌글(가정, 가정경로, R들):
    """판정 4회차. 자체검사가 요약 관문과 같은 반기 견줌 경보를 읽게 한다(같은 셈, 같은 판단값). R들 = {시나리오: 엔진 결과}. 경보 글 또는 None."""
    import types                                              # noqa: PLC0415
    try:
        m = types.SimpleNamespace(설=설정읽기(), 원={"R": R들}, 가정=가정, 경로=가정경로,
                                  메타=가정.get("메타") if isinstance(가정.get("메타"), dict) else {},
                                  폴더=os.path.dirname(os.path.abspath(가정경로)))
        return 반기견줌(m)
    except Exception:                                         # noqa: BLE001
        return None


def _수읽기(글):
    mo = re.search(r"\d[\d,]*(?:\.\d+)?", "%s" % (글 or ""))
    try:
        return float(mo.group(0).replace(",", "")) if mo else None
    except ValueError:
        return None


def 공시칸기간(폴더):
    """판정 4회차 Q19. 회차 `_raw/공시표*.json`(공시표뽑기.py 산출)의 표 칸 값을 열쇠로 [(기간, 개월, 접수, 표번호, 열이름)] 을 내는 사전.
    표에 `열기간` 이 없으면 공시표뽑기의 열 머리 읽기(`열기간들`)로 다시 읽는다. 표가 없으면 빈 사전."""
    import glob as _glob                                      # noqa: PLC0415
    try:
        import 공시표뽑기 as _뽑                               # noqa: PLC0415
    except Exception:                                         # noqa: BLE001
        _뽑 = None
    낸 = {}
    for p in sorted(_glob.glob(os.path.join(폴더, "_raw", "공시표*.json"))):
        try:
            d = _읽기(p)
        except (OSError, ValueError):
            continue
        문들 = {x.get("접수"): x for x in (d.get("보고서") or []) if isinstance(x, dict)} if isinstance(d, dict) else {}
        for t in (d.get("표") or []) if isinstance(d, dict) else []:
            if not isinstance(t, dict):
                continue
            이름들 = t.get("열이름") or []
            열기 = t.get("열기간")
            if _뽑 is not None and (not 열기 or not any(열기)):
                try:
                    열기 = _뽑.열기간들(t, 문들.get(t.get("접수")) or {})
                except Exception:                             # noqa: BLE001
                    열기 = None
            열기 = 열기 or [None] * len(이름들)
            for r in t.get("줄") or []:
                칸들 = r.get("칸") or []
                시작 = max(0, len(이름들) - len(칸들))
                for k, c in enumerate(칸들):
                    v = _수읽기(c)
                    j = 시작 + k
                    x = 열기[j] if j < len(열기) else None
                    if v is None or not x:
                        continue
                    낸.setdefault(round(v, 6), []).append((x.get("기간") or "", x.get("개월"), t.get("접수"), t.get("표번호"), 이름들[j] if j < len(이름들) else ""))
    return 낸


def 발췌칸기간(폴더, 설):
    """판정 5회차 O5-1. `_raw/매출스트림_웹조사.json` 의 전문발췌 「내용」 에서 값과 열 머리 기간을 읽는다(요약글설정 `기간머리.발췌머리`).
    돌려주는 것: {값: [(기간, 개월, 문서, 위치, 머리 글, 곳 글)]}. `공시칸기간` 과 같은 꼴에 곳 글을 더했다. 재료가 없으면 빈 사전."""
    규 = 설 if isinstance(설, dict) else {}
    낸 = {}
    try:
        부분 = re.compile(규["부분"]) if 규.get("부분") else None
        상대 = re.compile(규["상대"]) if 규.get("상대") else None
    except (re.error, TypeError):
        return 낸
    말 = 규.get("상대말") or {}
    try:
        웹 = _읽기(os.path.join(폴더, "_raw", "매출스트림_웹조사.json"))
    except (OSError, ValueError):
        return 낸
    for x in ((웹 or {}).get("전문발췌") or []) if isinstance(웹, dict) else []:
        if not isinstance(x, dict):
            continue
        글, 문서 = "%s" % (x.get("내용") or ""), "%s" % (x.get("문서") or "")
        곳 = "_raw/매출스트림_웹조사.json 전문발췌 %s %s" % (문서, x.get("위치") or "")
        for mo in (부분.finditer(글) if 부분 else ()):
            v = _수읽기(mo.group(4))
            a, b = int(mo.group(2)), int(mo.group(3))
            if v is not None and 1 <= a <= b <= 12:
                낸.setdefault(round(v, 6), []).append(("%s년 %d~%d월" % (mo.group(1), a, b) if b - a + 1 < 12 else "연간:%s" % mo.group(1),
                                                    b - a + 1, 문서, x.get("위치"), mo.group(0), 곳))
        공 = re.match(r"\s*((?:19|20)\d{2})", "%s" % (x.get("공표일") or ""))
        if not (상대 and 공):
            continue
        기준해 = int(공.group(1)) + (int(규.get("사업보고서해") or 0) if "사업보고서" in 문서 else 0)
        for mo in 상대.finditer(글):
            v, 쪽 = _수읽기(mo.group(1)), 말.get(mo.group(2))
            if v is None or not (isinstance(쪽, list) and len(쪽) == 2):
                continue
            해, 개월 = 기준해 + int(쪽[0]), int(쪽[1])
            낸.setdefault(round(v, 6), []).append(("연간:%d" % 해 if 개월 == 12 else "%d년 %d개월" % (해, 개월), 개월, 문서, x.get("위치"), mo.group(0), 곳))
    return 낸


def 기간머리검사(m, raw표):
    """판정 4회차 Q19(오뚜기 0번 D40). 저자 글에서 해만 붙은 값(「2025년 2,917원」 · 「KRW 2,917 in 2025」)을 원문 표 칸과 견준다.
    그 해 연간 칸에는 없고 부분 기간 칸에만 있으면 경보, 원문 표에서 못 찾았는데 같은 칸에 부분 기간 표지가 있으면 확인 못 함 경보.
    글 꼴 규칙은 요약글설정 `기간머리`. 돌려주는 것: 경보 글 목록."""
    설 = m.설.get("기간머리") or {}
    해값 = [re.compile(x) for x in ((설.get("해값") or {}).get(m.언어) or [])]
    차례 = (설.get("해값차례") or {}).get(m.언어) or [[1, 2]] * len(해값)
    부분 = [re.compile(x, re.I) for x in ((설.get("부분표지") or {}).get(m.언어) or [])]
    if not 해값:
        return []
    표칸 = None
    낸 = []
    for 자리, 칸 in raw표.items():
        for k, raw in 칸.items():
            조각 = " ".join(_자리표.sub(" ", x) for x in re.findall("\x04([^\x05]*)\x05", raw or ""))
            if not 조각.strip():
                continue
            짝 = []
            for rx, (a, b) in zip(해값, 차례):
                for mo in rx.finditer(조각):
                    짝.append((int(mo.group(a)), mo.group(b)))
            if not 짝:
                continue
            if 표칸 is None:
                표칸 = 공시칸기간(m.폴더)
                for 값_, 칸들_ in 발췌칸기간(m.폴더, 설.get("발췌머리")).items():      # 판정 5회차 O5-1. 공시표에 없는 값은 전문발췌의 열 머리로 읽는다
                    표칸.setdefault(값_, []).extend(칸들_)
            부분있음 = any(rx.search(조각) for rx in 부분)
            for 해, 수글 in 짝:
                v = _수읽기(수글)
                if v is None:
                    continue
                걸 = [x for x in 표칸.get(round(v, 6), []) if ("%04d" % 해) in x[0]]
                연 = [x for x in 걸 if x[0].startswith("연간:") or x[1] == 12]
                if 연:
                    continue
                if 걸:
                    x = 걸[0]
                    곳 = ("%s 의 「%s」(%s개월)" % (x[5], x[4], x[1] or "?")) if len(x) > 5 else ("원문 표(접수 %s 표%s)의 「%s」 칸(%s개월)" % (x[2], x[3], x[4], x[1] or "?"))
                    낸.append("기간 머리: %s.%s 의 「%d년 %s」 은 %s 값입니다. 해만 적어 연간 값으로 읽힙니다. "
                             "문장에 그 기간을 적습니다(예: 1H25 · %d년 1~6월)" % (자리, k, 해, 수글, 곳, 해))
                elif 부분있음:
                    낸.append("기간 머리 미확인: %s.%s 은 부분 기간 값과 해만 적은 값(「%d년 %s」)을 견줍니다. 원문 표(_raw/공시표*.json)에서 그 값의 열 머리 기간을 "
                             "읽지 못했습니다(`python 스크립트/공시표뽑기.py` 를 다시 돌리거나 원문 열 머리를 봅니다). 부분 기간 값이면 문장에 그 기간을 적습니다"
                             % (자리, k, 해, 수글))
    return 낸


def 부분기간자리검사(m, raw표):
    """12차 한섬 Q14. 저자 글의 자리표시가 부분 기간 열(엔진 기간 속성 개월 < 12, 예: 1H26A)의 값을 펴는데, 그 자리표시가 든 문장에
    기간 표기가 없으면 경보한다. 「2026년 매출은 {R:기준:2.DCF:11:1H26A|금액}」 은 6개월 값을 연간처럼 싣는다.
    기간 표기 = 요약글설정 `기간머리.부분표지`(1H26 · 반기 · 1~6월 · first half 따위)와 틀 말 「상반기」 · 「하반기」 의 낱말, 그 열의 표기.
    돌려주는 것: 경보 글 목록. 기간 속성이 없으면 []."""
    _열, 속 = _기간(m)
    부분열 = {c: v for c, v in (속 or {}).items() if isinstance(v, dict) and isinstance(v.get("개월"), (int, float)) and v["개월"] < 12}
    if not 부분열:
        return []
    표지 = [re.compile(x, re.I) for x in (((m.설.get("기간머리") or {}).get("부분표지") or {}).get(m.언어) or [])]
    낱 = [max(re.sub(r"\[\[[^\]]*\]\]", " ", "%s" % (m.틀["말"].get(k) or "")).split() or [""], key=len) for k in ("상반기", "하반기")]
    낱 = [x for x in 낱 if x] + ["누계", "개월", "months", "year-to-date"]          # 틀 말의 가장 긴 낱(상반기 · 1H)
    낸 = []
    for 자리, 칸 in raw표.items():
        for k, raw in 칸.items():
            for 조각 in re.findall("\x04([^\x05]*)\x05", raw or ""):
                for 문 in re.split(r"(?<=[.。!?])\s+", 조각):
                    for mo in _자리표.finditer(문):
                        c = mo.group(1).strip().split(":")[-1]
                        if c not in 부분열:
                            continue
                        밖 = _자리표.sub(" ", 문)
                        표기 = "%s" % (부분열[c].get("표기") or c)
                        if any(rx.search(밖) for rx in 표지) or any(x in 밖 for x in 낱) or c in 밖 or 표기 in 밖:
                            continue
                        글 = _경보말(m, "부분기간자리", 자리=자리, k=k, 자표=mo.group(1).strip(), 표기=표기, 개월="%d" % int(부분열[c]["개월"]))
                        if 글 not in 낸:
                            낸.append(글)
    return 낸


def _iso날(v):
    """「YYYY-MM-DD」 · 「YYYYMMDD」 로 시작하는 글은 YYYY-MM-DD 로 돌려주고, 아니면 None."""
    t = ("%s" % (v or "")).strip()
    mo = re.match(r"^(\d{4})-?(\d{2})-?(\d{2})", t)
    if not mo:
        return None
    try:
        return datetime.date(int(mo.group(1)), int(mo.group(2)), int(mo.group(3))).isoformat()
    except ValueError:
        return None


def 종가날짜(m, 종):
    """결론.가격 문장의 종가일(미국시험 2회차 새 결함 7). 평가기준일 T 를 그대로 찍으면 T 가 거래일이 아니거나 장 마감 전이면
    종가일과 다르다(NKE: T 12-04, 종가는 12-03). 차례: (1) 가정 옆 시세 파일(레터_주가.csv · _raw/종가_*.json)의 T 이하 마지막 행 값이
    종가와 같으면 그 날 (2) 가정 원천근거 99 둘째 칸(기준일)이 T 이하 날짜면 그 날 (3) T. 시세 파일 마지막 행이 종가와 다르면 알림을 남긴다.
    (2026-12-05 미국시험 3회) 시세 파일 대조가 없으면(99 근거가 「대조 없음」 을 적었거나 근거 날짜도 없어 T 로 떨어질 때) 날짜를 단정하지 않는다.
    그때는 날짜 대신 「평가기준일(날, 거래일 미확인)」 꼴의 글을 낸다(날짜말 이 날짜 아닌 글은 그대로 둔다)."""
    T = _iso날(m.메타.get("평가기준일"))
    if not T:
        return m.메타.get("평가기준일")
    v = 장부._n(종)
    후 = []
    d = 장부.주가읽기(os.path.join(m.폴더, "레터_주가.csv"))
    if d:
        후.append(("레터_주가.csv", [(r[0], r[1]) for r in d.get("줄") or []]))
    for p in sorted(glob.glob(os.path.join(m.폴더, "_raw", "종가_*.json"))):
        try:
            with io.open(p, encoding="utf-8") as f:
                j = json.load(f)
        except Exception:                                    # noqa: BLE001
            continue
        후.append((os.path.basename(p), [(_iso날(r[0]), 장부._n(r[1])) for r in (j or {}).get("rows") or []
                                        if isinstance(r, (list, tuple)) and len(r) >= 2]))
    다름 = []
    for 이름_, 줄 in 후:
        행 = [(날, 값) for 날, 값 in 줄 if 날 and 값 is not None and 날 <= T]
        if not 행 or v is None:
            continue
        날, 값 = max(행)
        if abs(값 - v) <= 1e-9 * max(1.0, abs(v)):
            return 날
        다름.append("%s %s 종가 %s" % (이름_, 날, 값))
    if 다름:
        m.알림.append("결론.가격: 평가기준일 종가 %s 이(가) 시세 파일의 평가기준일 이하 마지막 행(%s)과 다릅니다. 종가일은 가정 근거 날짜나 평가기준일로 적었습니다"
                     % (종, " · ".join(다름)))
    근 = ((m.가정.get("원천근거") or {}).get("99")) if isinstance(m.가정.get("원천근거"), dict) else None
    근날 = _iso날(근[1]) if isinstance(근, list) and len(근) > 1 else None
    대조없음 = isinstance(근, list) and any("대조 없음" in ("%s" % x) for x in 근[:2] if x)
    if 근날 and 근날 <= T and not 대조없음:
        return 근날
    return 미확인종가날(근날 if (근날 and 근날 <= T) else T, m.언어)


def 미확인종가날(날, 언어):
    """시세 파일과 대조하지 않은 종가일: 날짜를 단정하지 않는 글."""
    if 언어 == "ko":
        return "평가기준일(%s, 시세 파일과 대조하지 않아 거래일 미확인)" % 장부.날짜말(날)
    return "the valuation date (%s; not checked against a price file, so the trading day is unconfirmed)" % 날짜말(날, 언어)


def _결론(m):
    줄 = []
    틀림 = (m.가정.get("Narrative") or {}).get("틀림") if isinstance((m.가정.get("Narrative") or {}).get("틀림"), dict) else {}
    # 값
    글 = m.잇기([m.문장(m.채움("값.셋"), "결론.값"), m.문장(m.채움("값.폭"), "결론.값")], "결론.값")
    if 글:
        줄.append({"id": "값", "글": 글})
    # 가격
    문 = []
    종 = m.값("민:표4:종가")
    비, 기, 낙 = (m.값("R:%s:요약:주당가치" % s) for s in 시나리오들)
    if 장부._n(종) and None not in (비, 기, 낙):
        자 = "가격.위" if 종 > max(비, 낙) else "가격.아래" if 종 < min(비, 낙) else "가격.안높" if 종 >= 기 else "가격.안낮"
        문.append(m.문장(m.채움(자, 날짜=이름(날짜말(종가날짜(m, 종), m.언어))), "결론.가격"))
        표4 = 장부.표4줄들(m.원.get("민"))
        닿 = []
        for i, r in enumerate(표4):
            if not isinstance(r, dict) or 장부._n(r.get("내재값")) is None:
                continue
            대 = ["%s" % x for x in (r.get("대상") or [])]
            꼴 = 장부.가정꼴(대[0], m.가정.get("구조")) if 대 and all(x.isdigit() for x in 대) else "퍼1"
            닿.append((i, r, 꼴, _역산판정(m, r, 꼴)))
        모두밖 = bool(닿) and all(판["판정"] == "밖" for _i, _r, _꼴, 판 in 닿)
        if 모두밖:
            문.append(m.채움("가격.모두밖"))
        실은 = 밖실은 = 0
        # 근거 범위 안에서 풀린 값을 먼저, 판정하지 못한 값을 그다음에, 범위 밖 값을 끝에 싣는다
        for i, r, 꼴, 판 in sorted(닿, key=lambda x: {"안": 0, None: 1, "밖": 2}[x[3]["판정"]])[:m.설.get("역산줄", 2)]:
            말 = m.이름말(r.get("이름") or "", 대상=r.get("대상"))
            if 말 is None:
                continue
            키들 = dict(이름=말, 내재키="민:표4:줄:%d:내재값" % i, 적용키="민:표4:줄:%d:적용값" % i, 꼴=꼴)
            if 판["판정"] == "밖":
                덧 = "덧" if (모두밖 or 밖실은) else ""
                적 = 장부._n(r.get("적용값"))
                바 = m.틀["말"]["높아져야" if 적 is None or 장부._n(r.get("내재값")) > 적 else "낮아져야"]
                if 판["잣대"]:
                    r_ = m.문장(m.채움("가격.밖" + 덧, 바뀜=바, 잣대=판["잣대"], 높낮=m.틀["말"][판["높낮"]], **키들), "결론.가격")
                else:
                    r_ = m.문장(m.채움("가격.밖뜻" + 덧, 바뀜=바, **키들), "결론.가격")
                밖실은 += 1 if r_ else 0
            else:
                r_ = m.문장(m.채움("가격.역산덧" if 실은 else "가격.역산", **키들), "결론.가격")
                실은 += 1 if r_ else 0
            if r_:
                문.append(r_)
        if 표4 and not 닿:
            문.append(m.채움("가격.역산없음"))
    else:
        m.빠짐.append({"자리": "결론.가격", "까닭": "평가기준일 종가 없음(엔진 민감도 표 4 의 종가)"})
    글 = m.잇기(문, "결론.가격", 먼저=문[:2])
    if 글:
        줄.append({"id": "가격", "글": 글})
    # 전제: 종가가 전제하는 세계(저자 글, 금액으로 푼 매출, 반대 논거를 받아들인 주당가치). 종가가 있을 때만 선다
    문, 먼저 = [], []
    if 장부._n(종) and None not in (비, 기, 낙):
        가 = m.저자글("Narrative", "가격")
        if 가:
            전제되풀이(m, 가)
            문.append(m.문장(m.채움("전제.저자", 가격=가), "결론.전제"))
        elif m.한글글("Narrative", "가격"):
            m.빠짐.append({"자리": "결론.전제", "까닭": m.없음까닭("Narrative", "가격")})
        끝, 실열 = _끝예측(m), (_연간실적열(m) or [None])[-1]
        for i, r in enumerate(장부.표4줄들(m.원.get("민"))):
            if not isinstance(r, dict) or ["%s" % x for x in (r.get("대상") or [])] != ["매출성장"] or 장부._n(r.get("내재값")) is None or not 끝:
                continue
            말 = m.이름말(r.get("이름") or "")
            끝키, 기준키 = "역세:%d:끝매출" % i, "R:기준:2.DCF:11:%s" % 끝
            끝v, 기v = 장부._n(m.값(끝키)), 장부._n(m.값(기준키))
            if 말 is None or 끝v is None or not 기v:
                break
            매 = [m.문장(m.채움("전제.매출", 이름=말, 끝=_해말(m, 끝), 끝키=끝키), "결론.전제")]
            많 = "많" if 끝v >= 기v else "적"
            if 실열 and 장부._n(m.값("R:기준:2.DCF:11:%s" % 실열)):
                매.append(m.문장(m.채움("전제.매출둘", 끝키=끝키, 기준키=기준키, 많적고=m.틀["말"][많 + "고"], 실=_해말(m, 실열), 실키="R:기준:2.DCF:11:%s" % 실열), "결론.전제"))
            else:
                매.append(m.문장(m.채움("전제.매출기준", 끝키=끝키, 기준키=기준키, 많적=m.틀["말"][많]), "결론.전제"))
            if all(매):
                문.append(" ".join(매))
                먼저.append(문[-1])
                # 조사가 찾은 능력(매출 환산)이 그 해에 적혀 있으면(관측.생산능력.매출환산상한) 전제하는 매출이 그 몇 배인지 덧붙인다. 없으면 싣지 않는다
                상키 = "G:관측:생산능력:매출환산상한:%s" % 끝
                상v = 장부._n(m.값(상키))
                if 상v is not None and 상v > 0:
                    문.append(m.문장(m.채움("전제.능력", 끝키=끝키, 상키=상키), "결론.전제"))
                영v, 기영 = 장부._n(m.값("역세:%d:영구이익률" % i)), 장부._n(m.값("R:기준:요약:영구기간영업이익률"))
                if 영v is not None and 기영 is not None and abs(영v - 기영) > (m.설.get("전제") or {}).get("이익률차문턱", 0.005):
                    문.append(m.문장(m.채움("전제.이익률", 영키="역세:%d:영구이익률" % i), "결론.전제"))
            break
        목 = (m.가정.get("Narrative") or {}).get("반대논거") if isinstance(m.가정.get("Narrative"), dict) else None
        if isinstance(목, list) and 목:
            try:
                수 = len(시나리오귀속.반대논거들(목))
            except Exception:                                 # noqa: BLE001
                수 = 0
            합 = 장부._n(m.값("반:합")) if 수 else None
            if 합 is not None:
                문.append(m.문장(m.채움("전제.반대" if 수 > 1 else "전제.반대하나", 수=수, 높낮=m.틀["말"]["높" if 합 > 종 else "낮"]), "결론.전제"))
                먼저.append(문[-1])
            else:
                m.빠짐.append({"자리": "결론.전제", "까닭": "반대 논거를 받아들인 주당가치를 셈하지 못함(Narrative.반대논거 의 바꿈)"})
    글 = m.잇기(문, "결론.전제", 먼저=먼저)
    if 글:
        줄.append({"id": "전제", "글": 글})
    # 갈림
    문, 갈 = [], m.설.get("갈림") or {}
    홀로짧음 = None
    이야 = m.가정.get("시나리오이야기") if isinstance(m.가정.get("시나리오이야기"), dict) else {}
    번들 = [("%s" % b) for b in (틀림.get("가정") or [])] or sorted({"%s" % b for s in ("비관", "낙관") for b in ((이야.get(s) or {}).get("driver") or [])}, key=lambda x: (len(x), x))
    번들 = [b for b in 번들 if b.isdigit()]
    if 번들:
        키 = {s: "가:홀로:%s:%s" % (s, "+".join(sorted(번들, key=lambda x: (len(x), x)))) for s in ("비관", "낙관")}
        a, b = m.값(키["비관"]), m.값(키["낙관"])
        if a is not None and b is not None and 기 and abs(a - b) > abs(기) * 갈.get("중립문턱", 0.001):
            말들 = [m.이름말(장부.가정이름(x, m.가정.get("구조")), 대상=[x]) for x in 번들]
            if all(말들):
                하, 상 = (키["비관"], 키["낙관"]) if a <= b else (키["낙관"], 키["비관"])
                문.append(m.문장(m.채움("갈림.홀로", 이름=이름(m.이름목록(말들)), 하키=하, 상키=상), "결론.갈림"))
                if len(말들) > 1 and 문[-1]:                  # 판정 7회차 D6-4. 이름이 여럿인 홀로 문장의 짧은 꼴(빼지 않는 문장이 칸을 넘길 때 바꾼다)
                    홀로짧음 = (문[-1], m.문장(m.채움("갈림.홀로짧음", 이름=말들[0], 수=len(말들), 하키=하, 상키=상), "결론.갈림"))
    표3 = (m.원.get("민") or {}).get("표3") or []
    후보 = []
    for i, r in enumerate(표3):
        if not isinstance(r, dict):
            continue
        하, 상 = 장부._n(r.get("하")), 장부._n(r.get("상"))
        if 하 is None or 상 is None or not 기 or abs(상 - 하) <= abs(기) * 갈.get("중립문턱", 0.001):
            continue
        후보.append((abs(상 - 하), i, r, 하, 상))
    # 판정 4회차. 할인율(WACC) 민감도 문장은 뒤에 붙는 결합 · 기준 자리 문장에 밀려 빠지지 않게 길이 상한에서 빼지 않는다(긴 결합 문장은 짧은 꼴로 바뀐다)
    꼭갈림, 할인율먼저 = [], []
    고른 = sorted(후보, key=lambda x: -x[0])[:갈.get("민감도줄", 2)]
    # 판정 5회차 D5-3. 할인율(WACC) 줄이 민감도 상위 줄 밖이어도 설정 `갈림.할인율늘` 이 참이면 뒤에 붙인다(꼭 싣지는 않는다. 칸 길이 안에서만)
    if ((갈.get("할인율늘") or {}).get("값") if isinstance(갈.get("할인율늘"), dict) else 갈.get("할인율늘")) \
            and not any(any(("%s" % x).upper().startswith("WACC") for x in (r.get("대상") or [])) for _p, _i, r, _a, _b in 고른):
        고른 += [t for t in sorted(후보, key=lambda x: -x[0]) if any(("%s" % x).upper().startswith("WACC") for x in (t[2].get("대상") or []))][:1]
    for _폭, i, r, 하, 상 in 고른:
        말 = m.이름말(r.get("이름") or "", 대상=r.get("대상"))
        할인율 = any(("%s" % x).upper().startswith("WACC") for x in (r.get("대상") or []))
        if 말 is None:
            continue
        낮, 높 = ("하", "상") if 하 <= 상 else ("상", "하")
        if r.get("범위"):                       # 2차 결함 19 · 34 — 범위 손잡이는 폭이 없다(「0.0%p 움직이면」 을 쓰지 않는다)
            문.append(m.문장(m.채움("갈림.범위", 이름=말, 하키="민:표3:%d:%s" % (i, 낮), 상키="민:표3:%d:%s" % (i, 높)), "결론.갈림"))
            continue
        폭꼴 = "폭p1" if r.get("방식") == "가산" else "폭1"
        폭v = abs(장부._n(r.get("폭")) or 0.0)
        if 폭v and round(폭v * 100, 1) == 0:       # 0 에 가까운 폭이 「0.0」 으로 찍히지 않게 한 자리 더
            폭꼴 = "폭p2" if 폭꼴 == "폭p1" else "폭2"
        문.append(m.문장(m.채움("갈림.민감도", 이름=말, 폭키="민:표3:%d:폭" % i, 폭꼴=폭꼴,
                              하키="민:표3:%d:%s" % (i, 낮), 상키="민:표3:%d:%s" % (i, 높)), "결론.갈림"))
        if 할인율 and 문[-1]:
            # 판정 7회차 D6-4. 상위 줄 밖에서 덧붙인 할인율 문장도 길이 상한에서 빼지 않는다(대한유화: 67자 WACC 문장이 빠졌다).
            # 칸이 넘김 배수를 넘게 되면 아래에서 이름이 여럿인 홀로 문장을 짧은 꼴로 바꾼다
            꼭갈림.append(문[-1])
            할인율먼저.append(문[-1])
    결 = (m.원.get("파일") or {}).get("결합민감도") if isinstance((m.원.get("파일") or {}).get("결합민감도"), dict) else None
    먼저갈림, 짧은꼴갈림 = [], []
    if 결:
        n0 = len(문)
        주 = ((결.get("분해") or {}).get("주효과") or [])
        쏠 = 결합쏠림(결)                                     # 12차 한섬 Q2. 기준 자리 경보에서 분포를 한쪽으로 민 손잡이
        s_, 적은이름 = None, set()
        for j, r in list(enumerate(주))[:갈.get("결합줄", 2)]:
            if not isinstance(r, dict) or (장부._n(r.get("분산몫")) or 0) < 갈.get("결합분산몫문턱", 0.05):
                continue
            if 쏠 and r.get("이름") not in {h.get("이름") for h in 쏠}:
                break                                          # 폭의 몫이 큰 손잡이를 분포를 민 손잡이로 읽지 않게 몫 문장을 싣지 않는다(짧은 꼴)
            대 = r.get("대상") or next((h.get("대상") for h in (결.get("손잡이") or []) if isinstance(h, dict) and h.get("이름") == r.get("이름")), None)
            말 = None
            if r.get("이름들") and m.언어 != "ko":              # 4차 결함 4 — 짝 무리는 낱 이름의 말을 이어 붙인다(다 있을 때). 없으면 합친 대상으로 대체 이름
                낱 = [m.이름말(x, 기록=False) for x in r["이름들"]]
                if all(낱):
                    말 = 이름(m.이름목록(list(낱)))
            if 말 is None:
                말 = m.이름말(r.get("이름") or "", 대상=대)
            if 말 is None:
                continue
            문.append(m.문장(m.채움("갈림.결합", 수=len(결.get("손잡이") or []), 몫키="파일:결합민감도:분해:주효과:%d:분산몫" % j, 이름=말), "결론.갈림"))
            break
        결합문 = 문[-1] if len(문) > n0 else None
        # 대한유화 오픈 판정 B. 결합 분포가 있으면 분포 문장을 길이 상한에서 빼지 않는다(긴 꼴이 안 들면 짧은 꼴).
        # 음수 판 몫이 판단값 `갈림.결합음수몫문턱` 을 넘거나 P50 이 기준과 부호가 다르면 중앙값 · 음수 판 문장을 기준 자리와 무관하게 싣는다
        수_ = len(결.get("손잡이") or [])
        음수 = 결합음수조건(결, 기, 갈)
        if 결합분포있음(결):
            if 음수:          # 긴 문장이 칸에 들면 중앙값 · 음수 판 문장을 딸리고, 안 들면 분포와 음수 판을 함께 적은 짧은 꼴로 바꾼다
                짧 = m.문장(m.채움("갈림.결합음수짧음", 수=수_), "결론.갈림")
                딸 = m.문장(m.채움("갈림.결합음수"), "결론.갈림")
            else:
                짧, 딸 = m.문장(m.채움("갈림.결합짧음", 수=수_), "결론.갈림"), None
            if 결합문 and 짧:
                짧은꼴갈림.append((결합문, 짧, 딸))
            elif 짧:
                문.append(짧)
                꼭갈림.append(짧)
            # 판정 2회차 3번. 짝 꼴을 사람이 정하지 않은 분포면 그 사실을 한 마디 붙인다(길이 상한에서 빼지 않는다)
            미정 = 짝꼴미정(결, m.가정)
            t_ = m.문장(m.채움("갈림.짝꼴미정.%s" % 미정), "결론.갈림") if 미정 else None
            if t_:
                문.append(t_)
                꼭갈림.append(t_)
        # 10차 결함 15. 결합민감도가 기준 자리 경보(판단값 `결합기준위치띠` 밖)를 세웠으면 P5~P95 만 적지 않고 기준의 자리를 싣는다(길이 상한에서 먼저 남긴다)
        자 = 장부._n((결.get("분포") or {}).get("기준위치"))
        if 자 is not None and any(isinstance(s, dict) and s.get("종류") == "기준 자리" and s.get("등급") == "경보" for s in (결.get("신호") or [])):
            # 판정 3회차 S2. 기준위치는 기준 이하 판의 몫이다. 0 이면 모든 판이 기준보다 높고 1 이면 모든 판이 기준 이하다.
            # 그때는 「대부분」 이 아니라 「모두」 로 적고, 그 밖에는 몫을 숫자로 적는다
            if 자 <= 0 or 자 >= 1:
                r_ = m.문장(m.채움("갈림.기준자리위전부" if 자 <= 0 else "갈림.기준자리아래전부"), "결론.갈림")
            else:
                r_ = m.문장(m.채움("갈림.기준자리위" if 자 < 0.5 else "갈림.기준자리아래", 몫=(1 - 자) if 자 < 0.5 else 자), "결론.갈림")
            # 표본이 적은 근거 범위가 지금 값을 감싸지 않는 손잡이는 모든 판을 한쪽으로 옮긴다. 그 이름을 적는다
            옮김 = 표본부족옮김(결, m.설)
            말들 = [x for x in (m.이름말(h.get("이름") or "", 대상=h.get("대상")) for h in 옮김) if x]
            s_ = m.문장(m.채움("갈림.표본부족옮김", 이름=이름(m.이름목록(말들))), "결론.갈림") if 말들 else None
            s이름 = [h.get("이름") for h in 옮김] if s_ else []
            if s_ is None and 쏠:                              # 12차 한섬 Q2. 표본 표지가 없어도 분포를 민 손잡이를 이름으로 적는다
                말들 = [x for x in (_글이름(m.이름말(h.get("이름") or "", 기록=False, 대상=h.get("대상"))) for h in 쏠[:2]) if x]
                s_ = m.문장(m.채움("갈림.쏠림옮김", 이름=이름(m.이름목록(말들))), "결론.갈림") if 말들 else None
                s이름 = [h.get("이름") for h in 쏠[:2]] if s_ else []
            if r_:
                먼저갈림 += [x for x in (결합문, r_) if x]
                문.append(r_)
                꼭갈림.append(r_)                              # 판정 4회차. 할인율 문장을 빼지 않게 한 뒤에도 기준 자리 문장이 밀려 빠지지 않게(결합 문장이 짧은 꼴로 바뀐다)
                if s_:                                         # 분포가 왜 기준 한쪽에 몰렸는지의 까닭이라 기준 자리 문장과 함께 길이 상한에서 빼지 않는다
                    문.append(s_)
                    꼭갈림.append(s_)
                    적은이름 = set(s이름)
        if 결합분포있음(결):                                   # 12차 코웨이 Q19 · M5 · M3 · 한섬 Q3. 분포가 근거 범위 그대로가 아닌 까닭과 뺀 손잡이
            # 판정 7회차 Q19. 앞 문장이 실제로 이름을 적은 손잡이만 빼고, 범위 밖 손잡이가 든 단서 문장은 길이 상한에서 빼지 않는다
            for t_ in 결합단서문(m, 결, 적은이름):
                문.append(t_)
                if not (s_ and s_ in 꼭갈림):
                    꼭갈림.append(t_)
                elif getattr(m, "결합단서밖", False):           # 칸에 안 들면 짧은 꼴로 바꿔 싣는다(범위 밖 이름은 빠지지 않는다)
                    if getattr(m, "결합단서짧음", None):
                        짧은꼴갈림.append((t_, m.결합단서짧음))
                    else:
                        꼭갈림.append(t_)
    else:
        m.빠짐.append({"자리": "결론.갈림", "까닭": "결합 민감도 재료 없음(_raw/결합민감도.json). 엔진 민감도만 실었습니다"})
    # 판정 7회차 D6-4. 빼지 않는 문장(할인율 · 결합 분포 · 단서)이 칸을 글자 기준의 넘김 배수 넘게 채우면, 이름이 여럿인 첫 홀로 문장을 짧은 꼴로 바꾼다
    if 홀로짧음 and 홀로짧음[1] and 문 and 문[0] is 홀로짧음[0]:
        길 = (lambda x: len(m.펴기(x)[0]) + 1)
        꼭합 = 길(문[0]) + sum(길(x) for x in 꼭갈림 if x and x is not 문[0])
        꼭합 += sum(길(t[1]) for t in 짧은꼴갈림 if t[1] and not any(t[0] is y for y in 꼭갈림))
        if 꼭합 > m.기준 * m.설.get("칸글자넘김", 1.5):
            m.알림.append("길이 상한으로 짧은 꼴로 바꾼 문장: 결론.갈림 의 1째 문장(홀로 문장, 빼지 않는 문장이 칸을 넘겨서)")
            문[0] = 홀로짧음[1]
    글 = m.잇기(문, "결론.갈림", 먼저=먼저갈림 + 할인율먼저, 꼭=꼭갈림, 짧은꼴=짧은꼴갈림)
    if 글:
        줄.append({"id": "갈림", "글": 글})
    else:
        m.빠짐.append({"자리": "결론.갈림", "까닭": "값을 움직이는 가정을 잴 재료 없음(시나리오 driver, 엔진 민감도 표 3)"})
    # 근거
    문 = []
    한 = m.저자글("Narrative", "한줄")
    if 한:
        편, _못 = m.펴기(한)
        문.append(m.문장(m.채움("근거.한줄", 한줄=한, 을=이름(장부.조사(편, "을", "를") if m.언어 == "ko" else "")), "결론.근거"))
    else:
        m.빠짐.append({"자리": "결론.근거", "까닭": m.없음까닭("Narrative", "한줄")})
    판 = m.저자글("3P", "시나리오", "기준", "근거")
    if 판:
        문.append(m.문장(m.마침(m.채움("근거.판정", 근거=판)), "결론.근거"))
    try:
        기간 = m.원["R"]["기준"]["기간"]
        속 = 기간["속성"]
        실 = [c for c in 기간["열"] if (속.get(c) or {}).get("구분") == "실적"]
        예 = [c for c in 기간["열"] if (속.get(c) or {}).get("구분") not in ("실적", None) and c != "TV" and (속.get(c) or {}).get("종류") != "영구"]
        if 실 and 예:
            문.append(m.문장(m.채움("근거.기간", 실적수=len(실), 예측수=len(예), 첫=_해말(m, 실[0]), 끝=_해말(m, 실[-1])), "결론.근거"))
    except (KeyError, TypeError):
        pass
    글 = m.잇기(문, "결론.근거")
    if 글:
        줄.append({"id": "근거", "글": 글})
    # 틀림
    문 = []
    길 = m.저자글("Narrative", "틀림", "길")
    if 길:
        문.append(m.문장(m.마침(m.채움("틀림.길", 길=길)), "결론.틀림"))
    else:
        m.빠짐.append({"자리": "결론.틀림", "까닭": m.없음까닭("Narrative", "틀림", "길")})
    신호 = [s for s in (m.가정.get("신호") or []) if isinstance(s, dict)]
    고른 = next((i for i, s in enumerate(신호) if set("%s" % x for x in (s.get("가정") or [])) & set("%s" % x for x in (틀림.get("가정") or []))), 0 if 신호 else None)
    if 고른 is not None:
        말 = m.저자글("신호", 고른, "신호")
        if 말:
            문.append(m.문장(m.채움("틀림.신호", 신호=말), "결론.틀림"))
    다 = m.저자글("Narrative", "다음점검")
    if 다:
        문.append(m.문장(m.채움("틀림.다음", 다음점검=다), "결론.틀림"))
    글 = m.잇기(문, "결론.틀림")
    if 글:
        줄.append({"id": "틀림", "글": 글})
    return 줄


def _회사(m):
    줄 = []
    for 칸 in m.설.get("회사줄") or []:
        문 = []
        for k in 칸["키"]:
            글 = m.저자글("Narrative", k)
            if 글:
                문.append(m.문장(m.마침(_저자열 + 글 + _저자닫), "회사.%s" % 칸["id"]))
            else:
                m.빠짐.append({"자리": "회사.%s" % 칸["id"], "까닭": m.없음까닭("Narrative", k)})
        글 = " ".join(x for x in 문 if x)
        if 글:
            줄.append({"id": 칸["id"], "머리": (m.틀.get("회사머리") or {}).get(칸["id"]) or 칸["id"], "글": 글})
    return 줄


def _시나리오(m):
    줄 = []
    for 시 in 시나리오들:
        길들 = [("시나리오이야기", 시, "한줄")] + ([("Narrative", "값으로")] if 시 == "기준" else []) + [("서술", "세계서술", 시)]
        글 = next((g for g in (m.저자글(*길) for 길 in 길들) if g), None)
        이 = m.저자글("서술", "이름", 시)
        if not 글:
            m.빠짐.append({"자리": "시나리오.%s" % 시, "까닭": " / ".join(dict.fromkeys(m.없음까닭(*길) for 길 in 길들))})
            continue
        r = m.문장(m.마침(_저자열 + 글 + _저자닫), "시나리오.%s" % 시)
        if not r:
            continue
        d = {"id": 시, "글": r}
        if 이:
            d["이름"] = _저자열 + 이 + _저자닫
        elif m.한글글("서술", "이름", 시):
            m.빠짐.append({"자리": "시나리오.%s.이름" % 시, "까닭": m.없음까닭("서술", "이름", 시)})
        줄.append(d)
    return 줄


def _블록(m):
    줄 = []
    한 = (m.가정.get("Narrative") or {}).get("절결론") if isinstance(m.가정.get("Narrative"), dict) else None
    if not isinstance(한, dict) or not any(_글(v) for v in 한.values()):
        m.빠짐.append({"자리": "블록", "까닭": "가정에 Narrative.절결론 없음(추정 블록별 한 문장)"})
        return 줄
    차례 = [k for k in (m.설.get("블록차례") or []) if _글(한.get(k))]
    차례 += [k for k in 한 if k not in 차례 and _글(한.get(k)) and not ("%s" % k).startswith("_")]
    for k in 차례:
        글 = m.저자글("Narrative", "절결론", k)
        if not 글:
            m.빠짐.append({"자리": "블록.%s" % k, "까닭": m.없음까닭("Narrative", "절결론", k)})
            continue
        r = m.문장(m.마침(_저자열 + 글 + _저자닫), "블록.%s" % k)
        if not r:
            continue
        머 = (m.틀.get("블록머리") or {}).get(k) or (k if m.언어 == "ko" else None)
        if not 머:
            m.빠짐.append({"자리": "블록.%s" % k, "까닭": "templates/%s/요약글.json 의 블록머리에 「%s」 없음" % (m.언어, k)})
            continue
        d = {"id": k, "머리": 머, "글": r}
        if (m.설.get("블록시트") or {}).get(k):
            d["시트"] = m.설["블록시트"][k]
        줄.append(d)
    # 판정 7회차 M5(코웨이). 저자 글이 「정하지 않았다」 고만 적어도 엔진은 도구 기본값으로 이미 한 갈래를 실었다. 그 배정을 운전자본 블록에 덧붙인다
    덧 = 소비처기본문(m)
    if 덧:
        d = next((x for x in 줄 if x["id"] == "운전자본"), None)
        if d is not None:
            d["글"] = d["글"] + " " + 덧
        elif (m.틀.get("블록머리") or {}).get("운전자본"):
            줄.append(dict({"id": "운전자본", "머리": m.틀["블록머리"]["운전자본"], "글": 덧},
                           **({"시트": m.설["블록시트"]["운전자본"]} if (m.설.get("블록시트") or {}).get("운전자본") else {})))
    return 줄


def 소비처미정(가정, 폴더):
    """판정 7회차 M5. 원천 조립이 구획 규칙으로 자동 배치한 줄(물음 표지 「자동 배치, 소비처 미확인」) 가운데 사람이 정하지 않은 것.
    닫힘 잣대는 자체검사 ㉑ 과 같다: 가정 `소비처` 의 분류가 기본과 다르거나, 넘긴몫 장부의 그 원천 물음 줄에 사유가 있으면 닫힘.
    낸다: [{번호, 줄이름, 계정, 기본}] (계정 = 물음 글의 「당기: 「…」」 계정 이름, 없으면 None). 재료가 없으면 []."""
    조 = None
    for 곳 in (os.path.join(폴더, "_raw", "원천_조립.json"), os.path.join(폴더, "_raw", "도구원본", "원천_조립.json")):
        try:
            조 = _읽기(곳)
        except (OSError, ValueError):
            continue
        if isinstance(조, dict) and isinstance(조.get("물음"), list):
            break
    if not (isinstance(조, dict) and isinstance(조.get("물음"), list)):
        return []
    try:
        넘 = _읽기(os.path.join(폴더, "_raw", "넘긴몫.json"))
    except (OSError, ValueError):
        넘 = {}
    사유번 = {"%s" % x.get("번호") for x in ((넘 or {}).get("줄") or []) if isinstance(x, dict) and x.get("출처") == "원천 조립" and x.get("사유")}
    try:
        from 엔진.noa import 계정분류                          # noqa: PLC0415
    except Exception:                                         # noqa: BLE001
        계정분류 = None
    낸, 본 = [], set()
    for q in 조["물음"]:
        if not (isinstance(q, dict) and q.get("종류") == "소비처" and q.get("자동배치")):
            continue
        try:
            r = int(q.get("번호"))
        except (TypeError, ValueError):
            continue
        기본 = _글(q.get("기본"))
        금 = 장부._n(q.get("금액"))
        적 = 계정분류(가정, r) if 계정분류 else _글(((가정.get("소비처") or {}).get("%d" % r)))
        if r in 본 or not 기본 or not 금 or (적 and 적 != 기본) or ("%d" % r) in 사유번:
            continue
        본.add(r)
        mo = re.search(r"당기:\s*「([^「」]+)」", "%s" % (q.get("물음") or ""))
        낸.append({"번호": r, "줄이름": _글(q.get("이름")), "계정": mo.group(1).strip() if mo else None, "기본": 기본})
    return 낸


def _스캐폴드13이름(번호):
    """스캐폴드 13번 그 줄의 이름(생성기/줄명세/줄이름.json 의 첫 이름). 없으면 ""."""
    try:
        v = _읽기(os.path.join(키트, "생성기", "줄명세", "줄이름.json"))["시트"]["S13"].get("S13R%03d" % int(번호))
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    return _글(v[0] if isinstance(v, list) and v else v)


def 소비처기본문(m):
    """판정 7회차 M5. 소비처를 정하지 않은 자동 배치 줄의 도구 기본 배정을 한 문장으로(계정 이름과 분류). 없으면 None.
    영어판은 원고 「이름」 · 워크북 영어판 줄 이름(시트라벨)의 말을 쓰고, 없으면 13번 줄 번호로 부르고 경보를 남긴다."""
    미 = 소비처미정(m.가정, m.폴더)
    if not 미:
        return None
    말 = m.틀["말"]
    분류말 = 말.get("소비처말") or {}
    항목들 = []
    for x in 미:
        if m.언어 == "ko":
            이 = x["계정"] or x["줄이름"] or "13번 %d" % x["번호"]
        else:
            원고표 = (m.원고 or {}).get("이름") if isinstance((m.원고 or {}).get("이름"), dict) else {}
            이 = (next((v for v in (_글(원고표.get(k)) for k in (x["계정"], x["줄이름"]) if k) if v), "") or 시트라벨말(x["줄이름"], m.언어)
                 or 시트라벨말(_스캐폴드13이름(x["번호"]), m.언어))
            if not 이:
                이 = "balance sheet line %d" % x["번호"]
                t = ("영어 이름 없음: 「%s」. 대체 이름 「%s」 로 실었습니다. %s 의 「이름」 에 영어 말을 적으면 바뀝니다"
                     % (x["계정"] or x["줄이름"], 이, 원고파일["en"].replace(os.sep, "/")))
                if t not in m.경보:
                    m.경보.append(t)
        항목들.append(말.get("소비처항목", "[[이름]] [[분류]]").replace("[[이름]]", 이).replace(
            "[[은]]", 장부.조사(이, "은", "는") if m.언어 == "ko" else "").replace("[[분류]]", 분류말.get(x["기본"]) or x["기본"]))
    return m.문장(m.채움("블록.소비처기본", 목록=이름(m.이름목록(항목들))), "블록.운전자본")


def _문장꼴(글, 언어):
    끝 = 글.rstrip()
    return bool(re.search(r"(다|요|까)[.]?$", 끝)) if 언어 == "ko" else 끝.endswith((".", "!", "?"))


def _신호(m):
    줄 = []
    for i, s in enumerate(m.가정.get("신호") or []):
        if not isinstance(s, dict) or not _글(s.get("신호")):
            continue
        자리 = "신호.s%d" % (i + 1)
        머 = m.저자글("신호", i, "신호")
        if not 머:
            m.빠짐.append({"자리": 자리, "까닭": m.없음까닭("신호", i, "신호")})
            continue
        문 = []
        문턱 = m.저자글("신호", i, "문턱")
        if 문턱:
            if _문장꼴(문턱, m.언어):
                문.append(m.문장(m.마침(_저자열 + 문턱 + _저자닫), 자리))
            else:
                문.append(m.문장(m.채움("신호.문턱", 문턱=저자(문턱.rstrip("."))), 자리))
                if s.get("시나리오") in ("비관", "낙관"):
                    문.append(m.채움("신호.쪽", 시=이름(m.틀["말"]["시나리오"][s["시나리오"]])))
        elif m.한글글("신호", i, "문턱"):
            m.빠짐.append({"자리": 자리 + ".글", "까닭": m.없음까닭("신호", i, "문턱")})
        d = {"id": "s%d" % (i + 1), "머리": _저자열 + 머 + _저자닫}
        지금 = m.저자글("신호", i, "기준일값")
        if 지금:
            r = m.문장(_저자열 + 지금 + _저자닫, 자리)
            if r:
                d["지금"] = r
        elif m.한글글("신호", i, "기준일값"):
            m.빠짐.append({"자리": 자리 + ".지금", "까닭": m.없음까닭("신호", i, "기준일값")})
        글 = " ".join(x for x in 문 if x)
        if 글:
            d["글"] = 글
        if d.get("글") or d.get("지금"):
            줄.append(d)
    if not (m.가정.get("신호") or []):
        m.빠짐.append({"자리": "신호", "까닭": "가정에 신호 없음"})
    return 줄


def _raw읽기(m, 이름_):
    p = os.path.join(m.폴더, "_raw", 이름_)
    if not os.path.isfile(p):
        return None
    try:
        return _읽기(p) if 이름_.endswith(".json") else io.open(p, encoding="utf-8").read()
    except (OSError, ValueError):
        return None


def _목록(m, 말들, 번역=None):
    """목록 글(앞의 몇 개 + 「등」). 영어판은 번역이 있는 것만 싣는다. 없으면 None."""
    n = m.설.get("한계목록", 3)
    if m.언어 != "ko":
        전체 = len(말들)
        말들 = [(_글((번역 or {}).get(x)) or (m.이름말(x, 기록=False) or "")) for x in 말들[:n]]
        if not all(말들):
            m.알림.append("영어 이름이 없어 목록을 빼고 건수만 실었습니다(%s 의 「이름」)" % 원고파일["en"].replace(os.sep, "/"))
            return None
        말들 += [""] * (전체 - len(말들))
    if not 말들:
        return None
    t = m.틀["말"]
    return 저자(t["목록잇기"].join(말들[:n]) + (t["목록더"] if len(말들) > n else "") + t["목록끝"])


def _한계(m):
    줄 = []

    def 싣(id_, raw, 자리):
        r = m.문장(raw, 자리)
        if r:
            줄.append({"id": id_, "글": r})

    # 자체검사
    글 = _raw읽기(m, "자체검사.txt")
    mo = re.search(r"오류\s*(\d+)\s*건\s*·\s*경보\s*(\d+)\s*건", 글 or "")
    if mo:
        싣("자체검사", m.채움("한계.자체검사", 오류=int(mo.group(1)), 경보=int(mo.group(2))), "한계.자체검사")
    else:
        m.빠짐.append({"자리": "한계.자체검사", "까닭": "_raw/자체검사.txt 없음 또는 요약 줄(오류 n건 · 경보 n건)을 못 찾음"})
    # 넘긴 몫
    넘 = _raw읽기(m, "넘긴몫.json")
    요 = (넘 or {}).get("요약") if isinstance(넘, dict) else None
    if isinstance(요, dict) and 장부._n(요.get("미결")) is not None:
        종 = sorted(((k, v) for k, v in (요.get("종류별미결") or {}).items() if 장부._n(v)), key=lambda x: -x[1])[:m.설.get("한계목록", 3)]
        번 = (m.설.get("넘긴몫종류") or {}).get(m.언어) or {}
        항 = [m.채움("한계.넘긴몫항", 종류=이름(k if m.언어 == "ko" else 번.get(k, "")), 수=int(v)) for k, v in 종 if m.언어 == "ko" or 번.get(k)]
        if 항 and len(항) == len(종):
            싣("넘긴몫", m.채움("한계.넘긴몫내역", 수=int(요["미결"]), 내역=m.틀["말"]["목록잇기"].join(항)), "한계.넘긴몫")
        else:
            싣("넘긴몫", m.채움("한계.넘긴몫", 수=int(요["미결"])), "한계.넘긴몫")
    else:
        m.빠짐.append({"자리": "한계.넘긴몫", "까닭": "_raw/넘긴몫.json 없음"})
    # 모순 장부
    모 = _raw읽기(m, "모순장부.json")
    요 = (모 or {}).get("요약") if isinstance(모, dict) else None
    if isinstance(요, dict):
        미 = sum(int(v) for k, v in 요.items() if k.endswith("_미해결") and 장부._n(v) is not None)
        if 미:
            # 대한유화 오픈 판정 B. critical 만 세면 high 미해결이 「0곳」 뒤에 숨는다. 미해결이 있는 가장 높은 등급과 그 수를 적는다
            등 = next(((g, int(장부._n(요.get(g + "_미해결")))) for g in ("critical", "high", "medium", "low")
                      if (장부._n(요.get(g + "_미해결")) or 0) > 0), None)
            if 등 is None:
                등 = next(((k[:-len("_미해결")], int(장부._n(v))) for k, v in 요.items() if k.endswith("_미해결") and (장부._n(v) or 0) > 0), ("", 0))
            싣("모순", m.채움("한계.모순", 수=미, 등급=이름(등[0]), 큰수=등[1]), "한계.모순")
    else:
        m.빠짐.append({"자리": "한계.모순", "까닭": "_raw/모순장부.json 없음"})
    뺀글 = 결합뺀문(m)                                        # 12차 코웨이 M3 · 한섬 Q3. 결합에서 뺀 손잡이
    if 뺀글:
        싣("결합뺌", 뺀글, "한계.결합뺌")
    # 조사 공백
    공 = [x for x in ((m.가정.get("관측") or {}).get("조사공백") or []) if isinstance(x, dict) and _글(x.get("항목"))] if isinstance(m.가정.get("관측"), dict) else []
    if 공:
        if m.언어 == "ko":
            목 = _목록(m, [_글(x["항목"]) for x in 공])
        else:
            영 = [m.저자글("관측", "조사공백", i, "항목") for i in range(len(공))]
            t = m.틀["말"]
            n = m.설.get("한계목록", 3)
            목 = 저자(t["목록잇기"].join(영[:n]) + (t["목록더"] if len(영) > n else "") + t["목록끝"]) if all(영[:n]) else None
        싣("조사공백", m.채움("한계.조사공백목록", 수=len(공), 목록=목) if 목 else m.채움("한계.조사공백", 수=len(공)), "한계.조사공백")
        if not 목:
            m.알림.append("한계.조사공백: 영어 원고에 관측.조사공백 항목이 없어 건수만 실었습니다")
    # 기법 검토(다른 갈래의 산출. 있으면 읽는다)
    기 = _raw읽기(m, "기법검토.json")
    if isinstance(기, dict):
        행 = next((v for k, v in 기.items() if isinstance(v, list) and v and all(isinstance(x, dict) for x in v) and any("판정" in x for x in v)), [])
        # 꼴은 기법검토.py 의 산출(기법[].판정, 기법[].제안[].권고)이다. 재료가 부족해 되돌린 기법과 권고가 「사람이 정함」 인 제안이 걸린 기법을 센다.
        # 도구 이름은 독자에게 내부 기호라 싣지 않고 건수만 싣는다.
        판 = m.설.get("기법부족판정") or []
        권 = m.설.get("기법사람권고") or []
        부족 = [x for x in 행 if x.get("판정") in 판
                or any(isinstance(z, dict) and z.get("권고") in 권 for z in (x.get("제안") or []))]
        if 부족:
            싣("기법", m.채움("한계.기법", 수=len(부족)), "한계.기법")
    # 정합 경로(변수 짝의 어긋남. 있으면 읽는다)
    정 = _raw읽기(m, "정합경로.json")
    짝 = [x for x in ((정 or {}).get("짝") or []) if isinstance(x, dict)] if isinstance(정, dict) else []
    어 = [x for x in 짝 if x.get("판정") in (m.설.get("정합어긋남판정") or [])]
    if 어:
        목 = _목록(m, [_글(x.get("짝")) for x in 어 if _글(x.get("짝"))])
        싣("정합", m.채움("한계.정합목록", 전체=len(짝), 수=len(어), 목록=목) if 목 else m.채움("한계.정합", 전체=len(짝), 수=len(어)), "한계.정합")
    # 판단으로 둔 가정
    근 = [v for v in (m.가정.get("근거") or {}).values() if isinstance(v, list) and v and isinstance(v[0], str)] if isinstance(m.가정.get("근거"), dict) else []
    쓰 = [v for v in 근 if not v[0].strip().startswith("미사용")]
    판 = [v for v in 쓰 if v[0].strip().startswith("[판단]") or v[0].strip().lower().startswith("[judgment]")]   # 영문판 딱지도
    if 쓰 and 판:
        싣("판단", m.채움("한계.판단", 전체=len(쓰), 수=len(판)), "한계.판단")
    # 영구가치 비중
    if m.값("R:기준:요약:영구가치비중") is not None:
        싣("영구", m.채움("한계.영구"), "한계.영구")
    return 줄


def _고지(m):
    줄 = [{"id": "g1", "글": m.채움("고지.고정")}]
    이 = m.메타.get("이해관계") if isinstance(m.메타.get("이해관계"), dict) else None
    if 이 is None:
        m.빠짐.append({"자리": "고지.g2", "까닭": "가정에 메타.이해관계 없음"})
        return 줄
    if 이.get("보유") is None:                                # 7차 결함 21. 비어 있으면(null) 보유하지 않음으로 단정하지 않는다
        m.빠짐.append({"자리": "고지.g2", "까닭": "가정에 메타.이해관계.보유 없음(null). 보유 여부를 적으면 그 문장을 싣습니다"})
        문 = []
    else:
        문 = [m.채움("고지.보유" if 이.get("보유") else "고지.보유아님")]
    for k in ("보유내용", "의뢰"):
        글 = m.저자글("메타", "이해관계", k)
        if 글:
            문.append(m.문장(m.마침(_저자열 + 글 + _저자닫), "고지.g2"))
        elif m.한글글("메타", "이해관계", k):
            m.빠짐.append({"자리": "고지.g2", "까닭": m.없음까닭("메타", "이해관계", k)})
    if any(문):
        줄.append({"id": "g2", "글": " ".join(x for x in 문 if x)})
    return 줄


_짓기 = {"결론": _결론, "회사": _회사, "시나리오": _시나리오, "블록": _블록, "신호": _신호, "한계": _한계, "고지": _고지}
_글칸 = ("글", "머리", "이름", "지금")


# ── 검사 ──────────────────────────────────────────────────────────────────
def 전제되풀이(m, 가):
    """결함 40. 「가격의 전제」 저자 글(Narrative.가격)이 종가 · 날짜만 되풀이하거나 너무 짧으면 불통.
    자리표시 · 숫자 · 날짜를 걷고, 되풀이 낱말(설정 `전제.되풀이낱말`)과 그 낱말에 조사만 붙은 토막을 뺀 뒤 남는 글자를 센다.
    문턱은 설정 `전제.저자최소글자`(판단값)."""
    설 = m.설.get("전제") or {}
    문턱 = (설.get("저자최소글자") or {}).get(m.언어)
    if not 문턱:
        return
    낱 = set((설.get("되풀이낱말") or {}).get(m.언어) or [])
    글 = _자리표.sub(" ", "%s" % 가)
    글 = re.sub(r"\d[\d,.\-/:]*", " ", 글)
    남 = []
    for t in re.findall(r"[가-힣A-Za-z]+", 글):
        if t in 낱 or (m.언어 == "ko" and any(t.startswith(w) and len(t) - len(w) <= 2 and len(w) >= 2 for w in 낱)):
            continue
        if m.언어 != "ko" and t.lower() in {w.lower() for w in 낱}:
            continue
        남.append(t)
    n = sum(len(t) for t in 남)
    if n < 문턱:
        m.불통.append("가격의 전제: Narrative.가격 「%s」 이 종가 · 날짜를 되풀이하거나 너무 짧습니다(걷어 낸 뒤 %d자, 문턱 %d자). "
                     "종가가 전제하는 세계(무엇이 어디까지 가야 이 종가가 되는지)를 명사구로 적습니다" % (("%s" % 가)[:40], n, 문턱))


def _끝꼴(문장, 합쇼꼴):
    """문장 하나의 끝맺음을 합쇼 · 음슴 · 해라 · 명사로 가른다. 끝의 마침표와 괄호 묶음을 벗기고 본다."""
    s = 문장.strip().rstrip(".!?。 ")
    for _ in range(3):
        if not s.endswith(")"):
            break
        깊이 = 0
        for i in range(len(s) - 1, -1, -1):
            if s[i] == ")":
                깊이 += 1
            elif s[i] == "(":
                깊이 -= 1
                if 깊이 == 0:
                    s = s[:i].rstrip()
                    break
        else:
            break
    if re.search(합쇼꼴, s):
        return "합쇼"
    if s and "가" <= s[-1] <= "힣":
        if (ord(s[-1]) - 0xAC00) % 28 == 16:                  # 받침 ㅁ(함 · 임 · 음 · 됨)
            return "음슴"
        if s[-1] == "다":
            return "해라"
    return "명사"


def 끝맺음검사(글, 자리, m):
    """결함 40. 저자 글이 든 칸(한국어)의 문장 끝맺음을 본다. 합쇼체와 다른 끝맺음이 한 칸에 섞이면 설정 `끝맺음.섞임`,
    칸이 모두 합쇼체가 아니면 `끝맺음.합쇼아님` 등급(불통 · 경보)으로 적는다."""
    설 = m.설.get("끝맺음") or {}
    if m.언어 != "ko" or not 설.get("합쇼꼴"):
        return
    문장들 = [s for s in re.split(r"(?<=[.!?])\s+", 글.strip()) if s.strip()]
    꼴 = [(_끝꼴(s, 설["합쇼꼴"]), s) for s in 문장들]
    아님 = [(k, s) for k, s in 꼴 if k != "합쇼"]
    if not 아님:
        return
    보기 = " · ".join("%s 「…%s」" % (k, s.strip()[-14:]) for k, s in 아님[:3])
    if len(아님) < len(꼴):
        등급, 글머리 = 설.get("섞임", "불통"), "끝맺음 섞임: %s 칸에 합쇼체 문장과 다른 끝맺음이 함께 있습니다(%s). 저자 글을 합쇼체(「~입니다」)로 고칩니다"
    else:
        등급, 글머리 = 설.get("합쇼아님", "경보"), "끝맺음: %s 칸의 저자 글이 합쇼체가 아닙니다(%s). 요약은 합쇼체(「~입니다」)로 씁니다"
    (m.불통 if 등급 == "불통" else m.경보).append(글머리 % (자리, 보기))


def 맨숫자(raw, 언어, 설):
    """raw 에서 도구가 채운 이름과 자리표시를 걷어 낸 뒤 남는 숫자(허용 꼴은 뺀다)."""
    글 = re.sub("\x02[^\x03]*\x03", " ", raw)
    글 = _표식.sub("", _자리표.sub(" ", 글))
    for 꼴 in ((설.get("맨숫자") or {}).get("허용") or {}).get(언어) or []:
        글 = re.sub(꼴, " ", 글)
    return [x.rstrip(".,") for x in _숫자.findall(글)]


def 저자자리(raw):
    """raw 의 저자 글 안 자리표시 → 정렬한 목록(키와 꼴의 머리)."""
    낸 = []
    for 조각 in re.findall("\x04([^\x05]*)\x05", raw):
        for mo in _자리표.finditer(조각):
            낸.append("%s|%s" % (re.sub(r"\s+", " ", mo.group(1).strip()), (mo.group(2) or "").split(":")[0].strip()))
    return sorted(낸)


def 금지찾기(글, 언어, 설):
    낱 = (설.get("금지낱말") or {}).get(언어) or []
    if 언어 == "ko":
        걸 = [w for w in 낱 if w in 글]
    else:
        걸 = [w for w in 낱 if re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(w), 글, re.I)]
    return 걸 + [c for c in (설.get("금지문자") or []) if c in 글] + (["이모지"] if re.search("[\U0001F000-\U0001FAFF☀-➿]", 글) else [])


def 원고덮기(가정, 원고, 자리글꼴=None):
    """7차 결함 21. 한국어 원고(_raw/요약원고.ko.json)의 저자 글로 가정 사본의 빈 칸을 채운다. 돌려주는 것은 (사본, 채운 칸 수).
    사전은 깊이 내려가고, 가정 칸이 비었거나(None · 빈 글 · 빈 목록) 템플릿 자리글일 때만 채운다(가정에 적힌 글이 먼저다)."""
    import copy                                               # noqa: PLC0415
    셈 = [0]

    def 빈(x):
        return x is None or (isinstance(x, (str, list, dict)) and not x) or (
            isinstance(x, str) and 자리글꼴 is not None and bool(자리글꼴.search(_글(x))))

    def 덮(a, b):
        for k, v in b.items():
            if isinstance(v, dict) and isinstance(a.get(k), dict):
                덮(a[k], v)
            elif v is None or (isinstance(v, (str, list, dict)) and not v):
                continue
            elif 빈(a.get(k)):
                a[k] = copy.deepcopy(v)
                셈[0] += 1
    낸 = copy.deepcopy(가정)
    덮(낸, {k: v for k, v in 원고.items() if k not in ("형식", "언어")})
    return 낸, 셈[0]


def 짓기(가정, 가정경로, 언어, 원, 설, 원고=None):
    """한 언어의 요약 글 → (산출 dict, 맥, 줄별 raw {구획.id: {칸: raw}})."""
    한원고, 한알림 = 원고읽기(가정경로, "ko")                # 7차 결함 21. 한국어 원고로 가정의 빈 칸을 채워 읽는다(가정해시는 가정 그대로)
    자 = (설.get("자리글") or {}).get("값")
    덮인, 채움 = 원고덮기(가정, 한원고, re.compile(자) if 자 else None) if 한원고 else (가정, 0)
    m = 맥(덮인, 가정경로, 언어, 원, 설, 원고)
    if 채움:
        m.알림.append("한국어 원고 %s 로 가정의 빈 칸 %d개를 채워 읽었습니다. 가정에 옮기면 가정 글이 먼저입니다" % (원고파일["ko"].replace(os.sep, "/"), 채움))
    if 한알림:
        m.경보.append(한알림)
    구획, raw표 = [], {}
    알림칸 = set((설.get("맨숫자") or {}).get("알림칸") or [])
    넘김 = m.기준 * 설.get("칸글자넘김", 1.5)
    문장상한 = (설.get("문장글자") or {}).get(언어)
    관측숫자 = 0
    for gid in 구획차례:
        줄들 = _짓기[gid](m)
        상한 = (설.get("줄상한") or {}).get(gid)
        if 상한 is not None and len(줄들) > 상한:
            for d in 줄들[상한:]:
                m.빠짐.append({"자리": "%s.%s" % (gid, d["id"]), "까닭": "구획 줄 수 상한 %d줄을 넘어 뺐습니다" % 상한})
            줄들 = 줄들[:상한]
        낸 = []
        for d in 줄들:
            자리 = "%s.%s" % (gid, d["id"])
            새 = {"id": d["id"]}
            raw표[자리] = {}
            뺌 = False
            for k, v in d.items():
                if k not in _글칸:
                    if k != "id":
                        새[k] = v
                    continue
                raw표[자리][k] = v
                글, 못 = m.펴기(v)
                if 못:                                        # 짓는 함수가 문장마다 걸렀으므로 여기까지 오지 않는다(안전판)
                    m.불통.append("못 푼 자리표시: %s.%s 의 %s" % (자리, k, " ".join(못)))
                    뺌 = True
                    break
                if 언어 != "ko" and _한글.search(글):
                    m.불통.append("영어판에 한글이 남음: %s.%s 「%s」" % (자리, k, 글[:40]))
                    뺌 = True
                    break
                수 = 맨숫자(v, 언어, 설)
                if 수:
                    if "%s.%s" % (gid, k) in 알림칸:
                        관측숫자 += len(수)
                    else:
                        m.경보.append("자리표시에서 오지 않은 숫자: %s.%s 의 %s (엔진 값이면 {키|꼴} 로 적습니다)" % (자리, k, " · ".join(수[:6])))
                걸 = 금지찾기(글, 언어, 설)
                if 걸:
                    m.경보.append("금지 낱말 · 문자: %s.%s 의 %s" % (자리, k, " · ".join("「%s」" % w for w in 걸)))
                if k == "글":
                    if _저자열 in v:
                        끝맺음검사(글, 자리, m)
                    if len(글) > 넘김:
                        m.불통.append("칸 길이: %s 칸이 %d자입니다(기준 %d자의 %.1f배를 넘음)" % (자리, len(글), m.기준, 설.get("칸글자넘김", 1.5)))
                    elif len(글) > m.기준 and 자리 in m.꼭넘침:
                        m.알림.append("칸 길이: %s 칸이 %d자입니다(기준 %d자. 빼지 않는 문장을 실어 넘었습니다)" % (자리, len(글), m.기준))
                    elif len(글) > m.기준:
                        m.경보.append("칸 길이: %s 칸이 %d자입니다(기준 %d자)" % (자리, len(글), m.기준))
                    if 문장상한:
                        긴 = [s for s in re.split(r"(?<=[.!?])\s+", 글) if len(s) > 문장상한]
                        if 긴:
                            m.알림.append("긴 문장: %s 에 %d자를 넘는 문장 %d개" % (자리, 문장상한, len(긴)))
                새[k] = 글
            if not 뺌 and (새.get("글") or 새.get("지금")):
                낸.append(새)
            else:
                raw표.pop(자리, None)
        if 낸:
            구획.append({"id": gid, "줄": 낸})
    if 관측숫자:
        m.알림.append("신호 칸의 맨 숫자 %d곳: 저자가 관측해 적은 값과 문턱이라 엔진 값과 맞대지 않았습니다" % 관측숫자)
    # 대한유화 오픈 판정 B. 결합 분포가 있는데 요약에 없으면(또는 음수 판 조건인데 중앙값 · 음수 판 문장이 없으면) 경보
    결 = (m.원.get("파일") or {}).get("결합민감도")
    if isinstance(결, dict) and 결합분포있음(결):
        갈raw = (raw표.get("결론.갈림") or {}).get("글") or ""
        if "파일:결합민감도:분포:P" not in 갈raw:
            m.경보.append("결합 분포가 요약에 없음: _raw/결합민감도.json 에 분포(P5 · P95)가 있는데 결론.갈림 칸에 분포 문장이 없습니다. 요약 글을 다시 짓거나 갈림 칸을 봅니다")
        elif 결합음수조건(결, m.값("R:기준:요약:주당가치"), 설.get("갈림")) and "파일:결합민감도:음수몫" not in 갈raw:
            m.경보.append("결합 분포 음수 판이 요약에 없음: 음수 판 %s · P50 %s 인데 결론.갈림 칸에 중앙값 · 음수 판 문장이 없습니다(판단값 `갈림.결합음수몫문턱`)" % (
                ("%.1f%%" % (장부._n(결.get("음수몫")) * 100)) if 장부._n(결.get("음수몫")) is not None else "없음",
                format(round(장부._n((결.get("분포") or {}).get("P50")) or 0), ",")))
    반 = 반기견줌(m)
    if 반:
        m.경보.append(반)
    m.경보.extend(기간머리검사(m, raw표))
    m.경보.extend(부분기간자리검사(m, raw표))                 # 12차 한섬 Q14
    낸 = {"형식": 형식, "언어": 언어, "만든날": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "가정해시": 가정해시.전체(가정),
         "머리": {"회사": m.메타.get("회사명"), "평가기준일": m.메타.get("평가기준일"), "안내": m.틀.get("안내") or ""},
         "구획": 구획, "빠짐": m.빠짐, "경보": m.경보, "알림": m.알림}
    return 낸, m, raw표


def 맞대기(한, 한raw, 영, 영raw, m):
    """영어판을 한국어판과 맞댄다: 구획의 줄 id · 줄의 칸 · 저자 글의 자리표시."""
    한표 = {g["id"]: [d["id"] for d in g["줄"]] for g in 한["구획"]}
    영표 = {g["id"]: [d["id"] for d in g["줄"]] for g in 영["구획"]}
    for gid in 구획차례:
        a, b = 한표.get(gid, []), 영표.get(gid, [])
        없 = [x for x in a if x not in b]
        남 = [x for x in b if x not in a]
        if 없:
            m.불통.append("영어판에 없는 줄: 구획 「%s」 의 %s (한국어판에는 있습니다. 영어 원고를 채웁니다)" % (gid, " · ".join(없)))
        if 남:
            m.불통.append("한국어판에 없는 줄: 구획 「%s」 의 %s" % (gid, " · ".join(남)))
    for 자리, 칸들 in 한raw.items():
        if 자리 not in 영raw:
            continue
        for k in sorted(set(칸들) | set(영raw[자리])):
            if (k in 칸들) != (k in 영raw[자리]):
                m.불통.append("칸이 다름: %s 의 「%s」 칸이 %s에만 있습니다" % (자리, k, "한국어판" if k in 칸들 else "영어판"))
                continue
            a, b = 저자자리(칸들[k]), 저자자리(영raw[자리][k])
            if a != b:
                m.불통.append("자리표시가 다름: %s.%s 한국어 저자 글 [%s] / 영어 저자 글 [%s]" % (자리, k, " ".join(a) or "없음", " ".join(b) or "없음"))


def 원천(가정, 가정경로):
    원 = 장부.원천만들기(가정, 경로=가정경로)
    try:
        원["파일"] = 장부.재료파일읽기(가정경로, 가정=가정)[0]
    except Exception:                                         # noqa: BLE001
        원["파일"] = {}
    return 원


def 원고읽기(가정경로, 언어):
    """그 언어의 저자 글 원고. 돌려주는 것은 (원고 dict 또는 None, 알림 글 또는 None). 한국어 원고는 없어도 알리지 않는다(가정 파일이 먼저다)."""
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), 원고파일[언어])
    상대 = 원고파일[언어].replace(os.sep, "/")
    if not os.path.isfile(p):
        if 언어 == "ko":
            return None, None
        return None, "영어 원고 없음: %s 이 없어 저자 글에서 오는 줄을 비웠습니다" % 상대
    try:
        d = _읽기(p)
    except (OSError, ValueError) as e:
        return None, "원고 못 읽음: %s: %s" % (상대, e)
    if not isinstance(d, dict):
        return None, "원고 못 읽음: %s 은 객체여야 합니다" % 상대
    return d, (None if d.get("형식") == 원고형식 else "원고(%s)의 형식이 「%s」 가 아닙니다: %r" % (상대, 원고형식, d.get("형식")))


def 자리표시보기(가정, 원, 언어):
    """저자 글에 쓸 수 있는 자리표시의 보기(키와 지금 값)."""
    메타 = 가정.get("메타") or {}
    기간 = 원["R"]["기준"]["기간"]
    속 = 기간["속성"]
    실 = [c for c in 기간["열"] if (속.get(c) or {}).get("구분") == "실적"]
    예 = [c for c in 기간["열"] if c not in 실 and c != "TV"]
    보기 = [("R:기준:요약:주당가치", "주당"), ("R:비관:요약:주당가치", "주당"), ("R:낙관:요약:주당가치", "주당"), ("민:표4:종가", "주당"),
          ("괴리 민:표4:종가 R:기준:요약:주당가치", "폭0"), ("R:기준:요약:영구가치비중", "퍼0"), ("R:기준:요약:영구기간영업이익률", "퍼1"),
          ("R:기준:3.WACC:27:예측값", "퍼2"), ("S:212:기준", "퍼2")]
    if 실:
        보기 += [("R:기준:2.DCF:11:%s" % 실[-1], "금액"), ("R:기준:2.DCF:15:%s" % 실[-1], "금액")]
    if 예:
        보기 += [("R:기준:2.DCF:11:%s" % 예[-1], "금액"), ("CAGR R:기준:2.DCF:11:%s R:기준:2.DCF:11:%s" % (예[-1], 실[-1] if 실 else 예[0]), "퍼1")]
        for 번 in sorted((가정.get("가정") or {}), key=lambda x: (len(x), x))[:3]:
            if 번.isdigit():
                보기.append(("A:%s:기준:%s" % (번, 예[-1]), ""))
    for i, r in enumerate(장부.표4줄들(원.get("민"))):
        if isinstance(r, dict) and 장부._n(r.get("내재값")) is not None:
            보기.append(("민:표4:줄:%d:내재값" % i, "퍼1"))
    줄 = ["저자 글에 쓰는 자리표시의 보기(지금 값). 꼴: 주당 · 금액 · 퍼0~퍼2 · 폭0 · 퍼p1 · 배 · 수0 · 일 · 연도",
         "키: R:<시나리오>:<시트>:<줄>:<기간 ID> · R:<시나리오>:요약:<이름> · A:<가정 번호>:<시나리오>:<기간 ID> · S:<가정 번호>:<시나리오> · 민:표4:… · 식(÷ − 괴리 CAGR 합)"]
    for 키, 꼴 in 보기:
        자 = "{%s%s}" % (키, ("|" + 꼴) if 꼴 else "")
        try:
            v = 값풀기(원, 키)
            if not 꼴:
                부 = 키.split(":")
                꼴 = 장부.가정꼴(부[1], 가정.get("구조"))
            글 = 장부.꼴글(v, 꼴, 메타) if 언어 == "ko" else 영어꼴(v, 꼴, 메타)
        except Exception:                                     # noqa: BLE001
            continue
        if 글 and 글 != "—":
            줄.append("  %-64s %s" % (자, 글))
    return "\n".join(줄)


class 요약입력오류(Exception):
    """요약 글을 짓기 전에 멈춘 까닭(화면에 낼 줄 목록)."""

    def __init__(self, 줄):
        super().__init__(줄[0] if 줄 else "")
        self.줄 = list(줄)


def 재료읽기(가정경로):
    """가정 · 설정 · 엔진 원천을 읽는다. 돌려주는 것: (가정, 설, 원, Narrative 꼴 경보). 못 읽으면 요약입력오류."""
    try:
        가정 = _읽기(가정경로)
        if not isinstance(가정, dict):
            raise ValueError("가정 파일은 객체여야 합니다")
        설 = 설정읽기()
    except (OSError, ValueError) as e:
        raise 요약입력오류(["입력 오류: %s" % e])
    try:
        오류, 꼴경보 = 장부.입력검사(가정)
    except Exception as e:                                    # noqa: BLE001
        오류, 꼴경보 = ["Narrative 꼴 검사 실패: %s" % e], []
    if 오류:
        raise 요약입력오류(["입력 오류: Narrative 꼴"] + ["  " + t for t in 오류])
    try:
        원 = 원천(가정, 가정경로)
    except Exception as e:                                    # noqa: BLE001
        raise 요약입력오류(["입력 오류: 엔진이 이 가정을 계산하지 못했습니다: %s" % e])
    return 가정, 설, 원, 꼴경보


def 지어보기(가정, 가정경로, 언어, 원, 설, 꼴경보=()):
    """그 언어의 요약 글을 짓고 관문을 돈다(쓰지 않는다). 돌려주는 것: (낸, 맥). 영어판은 한국어판도 지어 맞댄다. 못 지으면 요약입력오류."""
    try:
        한, 한맥, 한raw = 짓기(가정, 가정경로, "ko", 원, 설)
        if 언어 == "ko":
            낸, m = 한, 한맥
        else:
            원고, 원고알림 = 원고읽기(가정경로, 언어)
            낸, m, 영raw = 짓기(가정, 가정경로, 언어, 원, 설, 원고)
            if 원고알림:
                m.알림.insert(0, 원고알림)
            맞대기(한, 한raw, 낸, 영raw, m)
    except (OSError, ValueError, KeyError) as e:
        raise 요약입력오류(["입력 오류: 요약 글을 짓지 못했습니다: %s: %s" % (type(e).__name__, e)])
    m.경보.extend("Narrative 꼴: %s" % t for t in 꼴경보)
    return 낸, m


def 글곳(가정경로, 언어):
    return os.path.join(os.path.dirname(os.path.abspath(가정경로)), 글파일[언어])


def 디스크견줌(낸, 곳):
    """디스크의 요약 글이 지금 지은 글과 같은가: 「같음」 · 「다름」 · 「없음」 · 「못 읽음」. 만든날은 견주지 않는다."""
    if not os.path.isfile(곳):
        return "없음"
    try:
        옛 = _읽기(곳)
    except (OSError, ValueError):
        return "못 읽음"
    if not isinstance(옛, dict):
        return "못 읽음"
    return "다름" if 옛.get("구획") != 낸["구획"] or 옛.get("가정해시") != 낸["가정해시"] else "같음"


def 관문보기(가정경로, 언어="ko"):
    """납품 관문(납품관문.py)이 부른다. 쓰지 않고 지금 가정과 재료로 요약 글을 다시 지어 관문과 디스크의 글을 본다.
    돌려주는 것: {언어, 곳, 입력오류(줄 목록 또는 None), 불통[], 경보[], 알림[], 빠짐[], 디스크(같음 · 다름 · 없음 · 못 읽음), 가정해시}"""
    곳 = 글곳(가정경로, 언어)
    낸 = {"언어": 언어, "곳": 곳, "입력오류": None, "불통": [], "경보": [], "알림": [], "빠짐": [], "디스크": None, "가정해시": None}
    try:
        가정, 설, 원, 꼴경보 = 재료읽기(가정경로)
        글, m = 지어보기(가정, 가정경로, 언어, 원, 설, 꼴경보)
    except 요약입력오류 as e:
        낸["입력오류"] = e.줄
        return 낸
    낸.update(불통=list(m.불통), 경보=list(m.경보), 알림=list(m.알림), 빠짐=list(m.빠짐), 디스크=디스크견줌(글, 곳), 가정해시=글["가정해시"])
    return 낸


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="0. 요약 시트의 줄글을 짓고 검사한다")
    ap.add_argument("가정")
    ap.add_argument("--언어", default="ko", choices=("ko", "en"))
    ap.add_argument("--검사", action="store_true", help="쓰지 않고 관문만 돈다")
    ap.add_argument("--엄격", action="store_true", help="경보도 종료 코드 1 로 친다")
    ap.add_argument("--낼", default=None, help="산출 경로(기본: 가정 곁 _raw/요약글.json · 영어는 _raw/요약글.en.json)")
    ap.add_argument("--자리표시", action="store_true", help="저자 글에 쓸 수 있는 자리표시의 보기를 낸다")
    a = ap.parse_args(argv)
    try:
        가정, 설, 원, 꼴경보 = 재료읽기(a.가정)
        if a.자리표시:
            print(자리표시보기(가정, 원, a.언어))
            return 통과
        낸, m = 지어보기(가정, a.가정, a.언어, 원, 설, 꼴경보)
    except 요약입력오류 as e:
        print("\n".join(e.줄))
        return 입력오류
    곳 = a.낼 or 글곳(a.가정, a.언어)
    if a.검사:
        견 = 디스크견줌(낸, 곳)
        if 견 == "다름":
            m.경보.append("디스크의 요약 글이 지금 지은 글과 다릅니다(%s). 다시 지은 뒤 붓습니다" % os.path.relpath(곳, os.path.dirname(os.path.abspath(a.가정))).replace(os.sep, "/"))
        elif 견 == "못 읽음":
            m.경보.append("디스크의 요약 글을 읽지 못했습니다: %s" % 곳)
    줄수 = sum(len(g["줄"]) for g in 낸["구획"])
    글자 = sum(len(d.get("글") or "") + len(d.get("지금") or "") for g in 낸["구획"] for d in g["줄"])
    print("요약 글(%s): 구획 %d · 줄 %d · 글 %s자 (%s)" % (a.언어, len(낸["구획"]), 줄수, format(글자, ","),
                                              " · ".join("%s %d" % (g["id"], len(g["줄"])) for g in 낸["구획"])))
    for 머, 목 in (("불통", m.불통), ("경보", m.경보), ("알림", m.알림)):
        for t in 목:
            print("  %s: %s" % (머, t))
    for b in m.빠짐:
        print("  빠짐: %s: %s" % (b["자리"], b["까닭"]))
    if not a.검사:
        # 만든날만 다른 글은 다시 쓰지 않는다(파일이 그대로면 회차실행의 붓기 · 마감 · 대조가 「같은 입력」으로 건너뛴다)
        뺀 = lambda d: {k: v for k, v in d.items() if k != "만든날"}      # noqa: E731
        try:
            같음 = os.path.isfile(곳) and 뺀(_읽기(곳)) == 뺀(json.loads(json.dumps(낸, ensure_ascii=False)))
        except (OSError, ValueError, AttributeError):
            같음 = False
        if 같음:
            print("그대로: 디스크의 요약 글과 같아 다시 쓰지 않았습니다(%s)" % 곳)
        else:
            os.makedirs(os.path.dirname(곳), exist_ok=True)
            with io.open(곳, "w", encoding="utf-8", newline="\n") as f:
                json.dump(낸, f, ensure_ascii=False, indent=1)
                f.write("\n")
            print("씀: %s" % 곳)
    if m.불통 or (a.엄격 and m.경보):
        print("판정: 불통(불통 %d · 경보 %d)" % (len(m.불통), len(m.경보)))
        return 발견
    print("판정: 통과(경보 %d · 알림 %d · 빠짐 %d)" % (len(m.경보), len(m.알림), len(m.빠짐)))
    return 통과


if __name__ == "__main__":
    sys.exit(main())
