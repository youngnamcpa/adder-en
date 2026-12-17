# -*- coding: utf-8 -*-
"""가치점검: 막는 점검 둘. 자체검사 92 · 93 과 레터 게이트 ㉓ 이 이 한 파일을 쓴다.

    python 스크립트/가치점검.py 가정.json [--레터 레터_편집.md] [--장부 레터_초안.장부.json] [--엑셀 모델.xlsx] [--듀엣 판.html ...]
    # 걸린 것을 찍는다. 종료 1 = 막음 있음 · 2 = 입력을 못 읽음

1. 값 하한(자체검사 92)
   나쁜 경우라도 회사 가치가 0 이하로 나오면 가정이 서로 맞지 않는다는 표지다. 세 시나리오(비관 · 기준 · 낙관) 모두에서 영업가치 · 주주가치 · 주당가치가
   0 이하이거나 비었으면 막는다. 0 으로 잘라 붙이지 않는다(값은 엔진 그대로 두고 가정을 고치게 한다).
   주주가치가 음수인 회사를 「유한책임 하한 0」 으로 읽던 ⑳ ④ 의 경보는 그대로 두되, 막음은 이 점검이 한다.

2. 같은 이름 다른 값(자체검사 93 · 게이트 ㉓)
   순현금 · 순차입금 · 순부채처럼 한 대상의 이름(`정합설정.json` 「같은이름값」)에 붙은 금액은 엔진 값 하나와 같아야 한다.
   엔진 값은 장부 키 `R:기준:11.NOA:31:순평가`(11번 31 순차입금 = 이자부부채(리스부채 포함) − 현금 및 단기금융자산)다.
   순현금은 그 부호를 바꾼 값이다. 레터 · 엑셀 마감본의 글 칸 · 듀엣 판(html) · 가정의 저자 글을 다 본다.
   정의가 달라 값이 다르면 이름을 다르게 쓴다. 이름 바로 앞 꾸밈말(「리스부채를 뺀 순현금」 · 「리스 포함 순차입금」),
   이름 뒤 괄호(「순현금(리스부채 제외)」), 다른 해(재무기준일과 다른 연도) · 다른 때(전분기 · 전년 …), 다른 회사(「○○의 순현금」)는
   다른 이름으로 본다. 다른 이름끼리도 같은 이름에 값이 둘이면 막는다.
   견줌 · 변동 · 조건 글(「순현금이 10조 원을 넘으면」 · 「순현금이 5조 원 늘었다」)은 그 이름의 값이 아니라서 뺀다.
   허용 오차는 글에 찍힌 자릿수의 반(「96조 원」 = ±0.5조)이다.

3. 종가 배수(자체검사 95 · 사전컴파일 진단 · 레터 첫 화면). 막지 않는 경보
   기준 주당가치가 평가기준일 종가의 3배를 넘거나 3분의 1 에 못 미치면 경보 글을 낸다. 문턱은 `판단경보문턱.json` 「종가배수」(근거 약).

판단값은 없다. 이름 · 꾸밈말 · 다른 때 말 · 문턱은 설정 파일에 둔다.
"""
from __future__ import annotations

import argparse
import html as _html
import importlib
import io
import json
import math
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
설정파일 = os.path.join(여기, "정합설정.json")
시나리오들 = ("비관", "기준", "낙관")
경우말 = {"비관": "나쁜 경우(비관)", "기준": "보통 경우(기준)", "낙관": "좋은 경우(낙관)"}


def _n(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return None if x != x else x


def 설정():
    try:
        return (json.load(io.open(설정파일, encoding="utf-8")).get("같은이름값")) or {}
    except (OSError, ValueError):
        return {}


def _금액(v, 메타):
    try:
        return importlib.import_module("레터").금액글(v, 메타)
    except Exception:                                        # noqa: BLE001
        return "%s" % v


def _주당(v, 메타):
    try:
        return importlib.import_module("레터").주당글(v, 메타)
    except Exception:                                        # noqa: BLE001
        return "%s" % v


def _화면(글):
    try:
        return importlib.import_module("용어").화면글(글)
    except Exception:                                        # noqa: BLE001
        return 글


# ══════════════════════════════════════════════════════════════════ 1. 값 하한
_하한항목 = (("영업가치", "본업의 가치(영업가치)", "금액"), ("주주가치", "주주에게 남는 가치(주주가치)", "금액"),
          ("주당가치", "한 주의 가치(주당가치)", "주당"))


def 하한(요약들, 메타=None):
    """{시나리오: 엔진 요약}, 내는 것: 막을 것 [{"시", "항목", "값", "글"}]. 0 이하 · 빈 값을 막는다(아주 작은 양수는 지난다).

    요약들에 시나리오가 빠졌으면(엔진이 못 돌았으면) 그 시나리오의 세 칸을 다 「비었음」 으로 막는다."""
    걸 = []
    for 시 in 시나리오들:
        S = (요약들 or {}).get(시)
        S = S if isinstance(S, dict) else {}
        영 = _n(S.get("영업가치"))
        for 키, 이름, 꼴 in _하한항목:
            v = _n(S.get(키))
            if v is not None and v > 0 and math.isfinite(v):
                continue
            앞 = "%s의 %s" % (경우말[시], 이름)
            if v is None:
                글 = ("%s를 계산 결과에서 찾지 못했습니다. 모델 계산이 이 경우를 끝까지 마쳤는지, 주식 수 같은 입력이 비지 않았는지 보십시오" % 앞)
            elif not math.isfinite(v):
                글 = ("%s가 끝없이 큰 값으로 나왔습니다. 가정이 서로 맞지 않는다는 뜻입니다. 할인율이 영구성장률보다 높은지, "
                     "주식 수가 0 이 아닌지 보십시오" % 앞)
            else:
                찍 = (_주당 if 꼴 == "주당" else _금액)(v, 메타)
                if 키 == "영업가치" or (영 is not None and 영 <= 0):
                    볼곳 = "매출을 낮춘 해에 비용도 함께 줄었는지, 설비투자가 매출과 같이 움직였는지 보십시오"
                else:
                    볼곳 = ("빚이 본업의 가치보다 큽니다. 빚(이자부부채)과 주식 수가 맞게 들어갔는지, "
                          "매출을 낮춘 해에 비용도 함께 줄었는지 보십시오")
                글 = "%s가 0 %s로 나왔습니다(%s). 가정이 서로 맞지 않는다는 뜻입니다. %s" % (
                    앞, "이하" if v == 0 else "아래", 찍, 볼곳)
            걸.append({"시": 시, "항목": 키, "값": v, "글": _화면(글)})
    return 걸


# ══════════════════════════════════════════════════════════════════ 3. 종가 배수(경보 · 막지 않음)
def 종가배수문턱():
    """`판단경보문턱.json` 「종가배수」 에서 (아래, 위, 근거강도)를 읽는다. 판단값은 설정 파일에만 둔다."""
    p = os.path.join(여기, "판단경보문턱.json")
    한 = json.load(io.open(p, encoding="utf-8"))["종가배수"]
    아래, 위 = 한["값"]
    return float(아래), float(위), 한.get("근거강도") or "약"


def _강말(강):
    """근거 강도 표지를 쉬운 말로(근거 약 표지)."""
    return {"약": "근거가 약한 어림값입니다(경보만 내고 막지 않습니다)", "중": "근거가 보통인 값입니다", "강": "근거가 있는 값입니다"}.get(강, "근거 강도가 %s 인 값입니다" % 강)


def 종가배수(기준주당, 종가, 메타=None):
    """기준 시나리오 주당가치 ÷ 평가기준일 종가. 문턱 밖이면 {"배수", "쪽", "문턱", "근거강도", "글"}, 안이거나 잴 수 없으면 None.
    경보만 낸다. 값을 바꾸거나 막지 않는다."""
    v, p = _n(기준주당), _n(종가)
    if v is None or p is None or p <= 0 or not math.isfinite(v):
        return None
    아래, 위, 강 = 종가배수문턱()
    배 = v / p
    if 아래 <= 배 <= 위:
        return None
    쪽 = "위" if 배 > 위 else "아래"
    if v <= 0:
        글 = ("보통 경우(기준)의 한 주의 가치(주당가치 %s)가 0 이하입니다. 평가기준일 주가(%s)와 견줄 수 없습니다. "
             "회사 가치가 0 이하로 나온 까닭(손실 지속 · 순부채 · 가정 오류)을 먼저 보십시오"
             % (_주당(v, 메타), _주당(p, 메타)))
    elif 쪽 == "위":
        글 = ("보통 경우(기준)의 한 주의 가치(주당가치 %s)는 평가기준일 주가(%s)의 %.1f배입니다. 주가와 %.0f배 넘게 벌어졌습니다. "
             "이익률 · 성장 가정이 회사의 지난 실적 범위를 벗어나지 않았는지 먼저 보십시오. %.0f배라는 선은 %s"
             % (_주당(v, 메타), _주당(p, 메타), 배, 위, 위, _강말(강)))
    else:
        글 = ("보통 경우(기준)의 한 주의 가치(주당가치 %s)는 평가기준일 주가(%s)의 %.0f%%입니다. 주가의 %.0f분의 1 에도 못 미칩니다. "
             "이익률 · 성장 가정이 회사의 지난 실적보다 지나치게 낮지 않은지 먼저 보십시오. %.0f분의 1 이라는 선은 %s"
             % (_주당(v, 메타), _주당(p, 메타), 배 * 100, 1 / 아래, 1 / 아래, _강말(강)))
    return {"배수": 배, "쪽": 쪽, "문턱": (아래, 위), "근거강도": 강, "글": _화면(글)}


# ══════════════════════════════════════════════════════════════════ 2. 같은 이름 다른 값
_배 = {"조": 1e12, "천억": 1e11, "백억": 1e10, "십억": 1e9, "억": 1e8, "천만": 1e7, "백만": 1e6, "십만": 1e5, "만": 1e4, "천": 1e3, "": 1.0}
_통화꼬리 = {"원": "KRW", "달러": "USD", "유로": "EUR", "엔": "JPY"}
_수 = r"\d[\d,]*(?:\.\d+)?"
_자 = r"(?:조|천억|백억|십억|억|천만|백만|십만|만|천)"
# 금액: 「12.34조 원」 · 「12조 3,000억 원」 · 「12,300,000백만원」 · 「△0.12조 원」
_금액식 = (r"(?P<부>[−\-+△]?)\s*(?P<몸>" + _수 + r"\s*" + _자 + r"?(?:\s*" + _수 + r"\s*" + _자 + r")*)\s*"
         r"(?P<꼬>원|달러|유로|엔)(?!가|화|칙|래|자재|천)")


def _식들(설):
    이름 = sorted((설.get("이름") or {}).keys(), key=len, reverse=True)
    if not 이름:
        return None
    사이 = "|".join(re.escape(x) for x in (설.get("사이말") or ())) or "(?!)"
    조사 = r"(?:은|는|이|가|을|를|도|만|으로|로|의)"
    본 = re.compile(r"(?<![가-힣A-Za-z])(?P<이름>" + "|".join(re.escape(x) for x in 이름) + r")"
                   r"(?:\s*\(\s*(?P<괄값>" + _금액식.replace("?P<", "?P<괄_") + r")\s*\)"          # 「순현금(12.3조 원)」: 괄호 안이 값
                   r"|(?P<괄>\s*\([^()]{1,40}\))?(?P<등>\s*등)?" + 조사 + r"?"
                   r"(?:\s+(?:" + 사이 + r")" + 조사 + r"?)?"                                                 # 「순현금 규모는」
                   r"\s*(?:[:：|]\s*)?(?:약\s*|대략\s*|어림잡아\s*|모두\s*|총\s*)?" + _금액식 + r")")
    return 본


def _읽기(부, 몸, 약, 설=None):
    """금액 글, 내는 것: (값, 허용).

    어림말(「약」 · 「가량」 · 「안팎」 …)이 없으면 적힌 마지막 자리의 반(「100조」 ±0.5조 · 「12.34조」 ±0.005조). 끝의 0 을 반올림으로 보는 것은
    그 금액의 상대 「끝0상한」 안에서만이다(「123,400억」 은 ±50억이 0.04% 라 반올림으로 본다).
    어림말이 있으면 0 이 아닌 마지막 자리 하나까지, 상대 「어림상한」 안에서만 허용한다(설정 「반올림」)."""
    반 = ((설 if 설 is not None else 설정()).get("반올림") or {})
    덩 = re.findall("(" + _수 + r")\s*(" + _자 + "?)", 몸)
    값, 적힌, 끝 = 0.0, 0.0, 0.0
    for 수, 자 in 덩:
        t = 수.replace(",", "")
        곱 = _배.get(자, 1.0)
        값 += float(t) * 곱
        if "." in t:
            적힌 = 끝 = 10 ** (-len(t.split(".")[1])) * 곱
        else:
            끝0 = len(t) - len(t.rstrip("0")) if t.strip("0") else 0
            적힌, 끝 = 곱, 10 ** 끝0 * 곱
    if 약:
        허 = max(0.5 * 적힌, min(끝, float(반.get("어림상한", 0.05)) * abs(값)))
    else:
        허 = max(0.5 * 적힌, min(0.5 * 끝, float(반.get("끝0상한", 0.005)) * abs(값)))
    return (-값 if 부 in ("−", "-", "△") else 값), 허


def _분기(글):
    """글 끝 쪽의 때 표기, 내는 것: (해 또는 None, 분기 1~4 · 반기 「H1」 「H2」 또는 None, FY 해 또는 None)."""
    해 = re.findall(r"((?:19|20)\d\d)\s*년?", 글)
    fy = re.findall(r"FY\s?'?(\d{4}|\d{2})(?!\d)", 글)
    분 = re.findall(r"([1-4])\s*분기|([1-4])Q(?:\d{2})?\b|Q([1-4])\b", 글)
    반 = re.findall(r"(상|하)반기|\b(H[12])\b", 글)
    f = None
    if fy:
        f = fy[-1] if len(fy[-1]) == 4 else "20" + fy[-1]
    q = None
    if 분:
        q = next(x for x in 분[-1] if x)
    elif 반:
        q = {"상": "H1", "하": "H2"}.get(반[-1][0]) or 반[-1][1]
    return (해[-1] if 해 else None), q, f


def 언급(글, 설=None, 기준해=None, 회사=(), 기준날=None, 다른회사=()):
    """글 하나, 내는 것: 이름 · 금액 짝 [{"이름", "표준", "꾸밈", "값"(부호 있는 통화 단위 금액), "통화", "허용", "원문", "자리"}].

    「꾸밈」 이 빈 글이면 맨 이름(모델 계산 값과 견준다). 꾸밈이 있으면 다른 이름이다(같은 꾸밈끼리만 견준다).
    기준날 = 재무기준일(「2026-09-30」). 그 해 · 그 분기 · 그 반기 표기는 맨 이름으로 보고, 다른 해 · 분기 · FY 는 다른 이름이다."""
    설 = 설정() if 설 is None else 설
    식 = _식들(설)
    if not 식 or not 글:
        return []
    글 = re.sub(r"\*\*|<[^>]+>", " ", 글)
    꾸밈말 = tuple(설.get("꾸밈말") or ())
    때말 = tuple(설.get("다른때말") or ())
    회사꼬리 = tuple(설.get("회사꼬리") or ())
    날 = "%s" % (기준날 or "")
    기월 = int(날[5:7]) if re.match(r"\d{4}-\d\d", 날) else None
    기분 = None if 기월 is None else "%d" % ((기월 - 1) // 3 + 1)
    기반 = None if 기월 is None else ("H1" if 기월 <= 6 else "H2")
    문턱 = re.compile(r"\s*(?:을|를|이|가|에|보다)?\s*(?:넘|초과|이상|이하|미만|밑돌|웃돌|못\s?미치|미치지|만큼|더\s|늘|줄|증가|감소|차이|빠|올라|내려|변)")
    조건 = re.compile(r"(?:면|라면|어도|아도|더라도)\s|대안|가정하면|바꾸|옮기")
    out = []
    for m in 식.finditer(글):
        g = m.groupdict()
        이름 = g["이름"]
        괄값 = g.get("괄값") is not None
        부, 몸, 꼬 = (g["괄_부"], g["괄_몸"], g["괄_꼬"]) if 괄값 else (g["부"], g["몸"], g["꼬"])
        앞 = 글[max(0, m.start() - 40):m.start()]
        절앞 = re.split(r"[.。;:|「」()\n,·]|(?<=다)\s", 앞)[-1]
        뒤 = 글[m.end():m.end() + 12]
        if (not 괄값 and 문턱.match(뒤)) or 조건.search(절앞) or _조건경우(절앞) or re.match(r"\s*(?:로|으로)\s*(?:두|놓|바꾸|올리|낮추|잡)", 뒤):
            continue
        꾸 = []
        if g.get("괄"):
            꾸.append(g["괄"].strip())
        if g.get("등"):
            꾸.append("등")
        말들 = 절앞.split()
        끝말 = 말들[-1] if 말들 else ""
        뿌리 = re.sub(r"(?:의|는|은|가|이|와|과|도|에서|에|만)$", "", 끝말)
        나 = ("회사", "이 회사", "당사") + tuple(회사)
        if 끝말 and (_법인걷기(끝말, 설) in 나 or 끝말 in 나):
            pass                                                                      # 이 회사 이름 원문 먼저(「LG디스플레이」 의 「이」 를 떼지 않게)
        elif 끝말 and any(끝말.endswith(w) for w in 꾸밈말):
            꾸.insert(0, " ".join(말들[-2:]))
        elif 뿌리 and (뿌리 in 나 or _법인걷기(뿌리, 설) in 나):
            pass                                                                      # 「LG전자는 순현금」 · 「LG 순현금」: 이 회사 이름 · 약칭이면 맨 이름
        elif 끝말.endswith("의") and len(끝말) > 1:
            꾸.insert(0, 끝말)
        elif 뿌리 and (any(뿌리.endswith(x) for x in 다른회사) or any(뿌리.endswith(x) and len(뿌리) > len(x) for x in 회사꼬리)):
            꾸.insert(0, 끝말)                                                        # 「삼성전자 순현금」: 비교 회사 목록 · 회사 이름 꼬리(전자 · 증권 …)
        elif 끝말 and re.search(r"[A-Za-z]", 끝말) and not re.match(r"(?:FY|[1-4]Q|Q[1-4]|H[12])", 끝말):
            꾸.insert(0, 끝말)                                                        # 「TSMC 순현금」: 다른 회사 이름
        해, 분, fy = _분기(절앞[-24:])
        if fy and fy != (기준해 or ""):
            꾸.insert(0, "FY%s" % fy)
        if 해 and 해 != (기준해 or ""):
            꾸.insert(0, "%s년" % 해)
        if 분 and 분 not in (기분, 기반):
            꾸.insert(0, "%s 분기" % 분)
        때 = _때꾸밈(말들, 때말)
        if 때:
            꾸.insert(0, 때)
        어 = tuple((설.get("반올림") or {}).get("앞말") or ("약",))
        뒷 = tuple((설.get("반올림") or {}).get("뒷말") or ())
        약 = bool(re.search(r"(?:" + "|".join(re.escape(w) for w in 어) + r")\s*[−\-+△]?\s*$", 글[m.start():m.start("괄_몸" if 괄값 else "몸")])) or \
            bool(뒷 and re.match(r"\s*(?:" + "|".join(re.escape(w) for w in 뒷) + ")", 글[m.end():m.end() + 6]))
        v, 허 = _읽기(부, 몸, 약, 설)
        out.append({"이름": 이름, "표준": 이름, "꾸밈": " · ".join(꾸), "값": v, "통화": _통화꼬리.get(꼬, 꼬),
                    "허용": 허, "원문": 글[m.start():m.end()].strip(), "자리": m.start()})
    return out


def 엔진기준(R기준, 메타, 설=None, 장부=None):
    """맨 이름의 엔진 값, 내는 것: {"이름": 값(통화 단위 · 부호 있는)} · 통화 · 근거 키. 장부에 그 키가 있으면 장부 값, 없으면 엔진 결과.

    설정의 이름마다 부호(순차입금 +1 · 순현금 −1)를 곱한다. 엔진 결과 · 장부 모두 없으면 ({}, 통화, None)."""
    설 = 설정() if 설 is None else 설
    키 = 설.get("장부키") or "R:기준:11.NOA:31:순평가"
    v = None
    for x in ((장부 or {}).get("숫자") or []):
        k = "%s" % (x.get("키") or "")
        if k == 키 and _n(x.get("값")) is not None:
            v = _n(x["값"])
            break
        if k == "식:" + json.dumps(["음", 키], ensure_ascii=False) and _n(x.get("값")) is not None:
            v = -_n(x["값"])
            break
    if v is None and isinstance(R기준, dict):
        v = _n(((R기준.get("NOA") or {}).get("H31")))
    통화 = ("%s" % ((메타 or {}).get("표시통화") or "KRW")).upper()
    if v is None:
        return {}, 통화, None
    배 = importlib.import_module("레터").단위배(메타)
    return {이름: 부호 * v * 배 for 이름, 부호 in (설.get("이름") or {}).items()}, 통화, 키


def 대조(언급들, 기준, 통화, 메타=None, 설=None):
    """[(곳, 언급)], 내는 것: 막을 것 [{"이름", "곳", "글"}]. 맨 이름은 엔진 값과, 꾸민 이름은 같은 꾸밈끼리 견준다."""
    설 = 설정() if 설 is None else 설
    정의 = 설.get("정의") or {}
    걸, 본 = [], {}
    for 곳, x in 언급들:
        if x["통화"] != 통화:
            continue
        if not x["꾸밈"] and x["이름"] in 기준:
            e = 기준[x["이름"]]
            if abs(x["값"] - e) > x["허용"] + 1e-9 * max(1.0, abs(e)):
                글 = ("「%s」이 두 값으로 나옵니다. %s에는 「%s」이 있고, 모델 계산은 %s입니다(%s). 정의가 달라 값이 다르면 이름을 다르게 쓰십시오"
                     "(예: 「리스부채를 뺀 %s」). 같은 정의라면 글의 숫자를 모델 계산에 맞추십시오"
                     % (x["이름"], 곳, x["원문"], _금액(e / importlib.import_module("레터").단위배(메타), 메타),
                        정의.get(x["이름"]) or "엔진 11번 31", x["이름"]))
                걸.append({"이름": x["이름"], "곳": 곳, "글": _화면(글)})
            continue
        이름 = ("%s %s" % (x["꾸밈"], x["이름"])).strip()
        본.setdefault(이름, []).append((곳, x))
    for 이름, 목 in 본.items():
        a곳, a = 목[0]
        for b곳, b in 목[1:]:
            if abs(a["값"] - b["값"]) > max(a["허용"], b["허용"]) + 1e-9 * max(1.0, abs(a["값"])):
                걸.append({"이름": 이름, "곳": b곳, "글": _화면(
                    "「%s」이 두 값으로 나옵니다. %s에는 「%s」, %s에는 「%s」이 있습니다. 같은 이름에는 한 값만 씁니다. 정의가 다르면 이름을 다르게 쓰십시오"
                    % (이름, a곳, a["원문"], b곳, b["원문"]))})
                break
    return 걸


# 글 모으기: 레터 · 엑셀 · 듀엣 · 가정
def 가정글들(가정):
    """가정의 저자 글(모든 문자열), 내는 것: [(곳, 글)]. 곳 = JSON 경로."""
    out = []

    def 걷(v, 길):
        if isinstance(v, str):
            if re.search(r"\d", v):
                out.append(("가정 파일의 %s 칸" % 길, v))
        elif isinstance(v, dict):
            for k, w in v.items():
                걷(w, "%s.%s" % (길, k) if 길 else "%s" % k)
        elif isinstance(v, list):
            for i, w in enumerate(v):
                걷(w, "%s[%d]" % (길, i))
    걷(가정, "")
    return out


def 레터글들(편, 이름="레터"):
    return [("%s %d행" % (이름, n), 줄) for n, 줄 in enumerate((편 or "").split("\n"), 1) if 줄.strip() and not 줄.startswith("<!--")]


def 엑셀글들(경로):
    """엑셀(마감본)의 글 칸, 내는 것: [(곳, 글)]. 숫자 칸은 마감(⑥)이 엔진과 칸마다 맞대므로 여기서는 글 칸만 본다."""
    from openpyxl import load_workbook                     # noqa: PLC0415
    wb = load_workbook(경로, read_only=True, data_only=True)
    out = []
    try:
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    v = getattr(c, "value", None)
                    if isinstance(v, str) and not v.startswith("=") and re.search(r"\d", v):
                        out.append(("엑셀 「%s」 %s" % (ws.title, getattr(c, "coordinate", "")), v))
    finally:
        wb.close()
    return out


def html글들(경로, 이름="듀엣"):
    t = io.open(경로, encoding="utf-8", errors="replace").read()
    t = re.sub(r"(?is)<style.*?</style>", " ", t)
    t = re.sub(r"(?i)</t[dh]>\s*<t[dh]\b[^>]*>", " | ", t)                       # 표 칸은 한 줄로 잇는다(「순현금 | 12.3조 원」)
    t = re.sub(r"(?i)</?(?:p|div|br|li|ul|ol|tr|td|th|table|h[1-6]|section|article|header|footer|script)\b[^>]*>", "\n", t)   # 덩이 태그는 줄을 가른다
    t = _html.unescape(re.sub(r"<[^>]+>", "", t))                                    # 글 안 태그(b · span · em …)는 글을 잇는다
    t = re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), t)
    return [("%s %s" % (이름, os.path.basename(경로)), 줄) for 줄 in re.split(r"\n+|\\n", t) if re.search(r"\d", 줄)]


def 비교회사(가정=None, 회차=None):
    """유사기업 · 비교 회사 이름(이 회사는 뺀다): 가정 `관측.경쟁[].회사`(대상 아님) · `관측.성숙동종`, 회차 폴더의 `유사기업_재료_*.csv` 회사명 · 티커."""
    낸 = set()
    관 = ((가정 or {}).get("관측") or {})
    for x in 관.get("경쟁") or []:
        if isinstance(x, dict) and not x.get("대상") and x.get("회사"):
            낸.add("%s" % x["회사"])
    for x in 관.get("성숙동종") or []:
        n = x.get("회사") or x.get("회사명") if isinstance(x, dict) else x
        if isinstance(n, str):
            낸.add(n)
    if 회차 and os.path.isdir(회차):
        import csv                                         # noqa: PLC0415
        import glob as _glob                               # noqa: PLC0415
        for p in _glob.glob(os.path.join(회차, "유사기업_재료_*.csv")):
            try:
                for 줄 in csv.DictReader(io.open(p, encoding="utf-8-sig")):
                    for k in ("회사명", "티커"):
                        v = ("%s" % (줄.get(k) or "")).strip()
                        if v and "(대상)" not in v:
                            낸.add(v)
            except (OSError, ValueError, csv.Error):
                continue
    메 = (가정 or {}).get("메타") or {}
    나 = {("%s" % x).strip() for x in (메.get("회사명"), 메.get("표기")) if x}
    return tuple(sorted((x.strip() for x in 낸 if len(x.strip()) >= 2 and x.strip() not in 나), key=len, reverse=True))


def _받침(글자):
    """한글 음절의 받침 번호(0 = 없음 · 4 = ㄴ · 8 = ㄹ). 한글이 아니면 None."""
    c = ord(글자) - 0xAC00
    return c % 28 if 0 <= c < 11172 else None


def _관형(말):
    """낱말이 뒤 이름을 꾸미는 꼴(「사는」 · 「산」 · 「살」 · 「예상한」)인가."""
    if not 말:
        return False
    return 말.endswith(("는", "던")) or _받침(말[-1]) in (4, 8)


def _조건경우(절앞):
    """「자사주를 사는 경우」 처럼 관형형 뒤 「경우」 로 끝나는 조건 마디. 「이 경우」 · 「이런 경우가」 · 「경우에도」 는 아니다."""
    for m in re.finditer(r"(\S+)\s+경우(?!에도|가|도|를|와|처럼)", 절앞):
        if m.group(1) not in ("이", "그", "이런", "그런", "저런", "어떤", "이번", "모든") and _관형(m.group(1)):
            return True
    return False


def _때꾸밈(말들, 때말):
    """다른 시점 말이 금액 이름을 바로 꾸밀 때만 그 말을 낸다. 끝말에 들었거나(「회사가 예상한」), 끝말이 「말 · 초 · 중」 이나
    관형형이고 바로 앞 낱말에 들었을 때(「내년 말 순현금」 · 「목표를 넘어선 순현금」). 「전망이 밝고 순현금」 은 아니다."""
    if not 말들:
        return None
    끝 = 말들[-1]
    w = next((x for x in 때말 if x in 끝), None)
    if w:
        return w
    if len(말들) >= 2 and (끝 in ("말", "초", "중", "말의", "초의", "기준") or _관형(끝)):
        return next((x for x in 때말 if x in 말들[-2]), None)
    return None


def _법인걷기(이름, 설=None):
    """회사 이름의 법인 꼬리 · 머리((주) · ㈜ · 주식회사 · Inc. · Corp. · Co., Ltd. …, 설정 「법인꼬리」)를 걷는다."""
    설 = 설정() if 설 is None else 설
    t = "%s" % (이름 or "")
    for w in sorted(설.get("법인꼬리") or (), key=len, reverse=True):
        t = re.sub(r"(?<![A-Za-z])" + re.escape(w) + r"(?![A-Za-z])", " ", t) if re.match(r"[A-Za-z]", w) else t.replace(w, " ")
    return re.sub(r"\s+", " ", t).strip(" ,.")


def 이회사(메, 설=None):
    """평가 대상 회사 자신의 이름 · 약칭: 메타 회사명 · 표기 · 종목명 · 영문명 · 약칭 · 종목코드, 설정 「약칭」 이 「앞라틴」 이면 이름 앞 라틴 글자(「LG전자」 의 「LG」)."""
    설 = 설정() if 설 is None else 설
    낸 = []
    for k in ("회사명", "표기", "종목명", "영문명", "약칭", "종목코드", "티커"):
        v = (메 or {}).get(k)
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, str) and x.strip():
                낸.append(x.strip())
                if _법인걷기(x, 설) and _법인걷기(x, 설) != x.strip():
                    낸.append(_법인걷기(x, 설))
    if "앞라틴" in (설.get("약칭") or ()):
        for x in list(낸):
            m = re.match(r"([A-Za-z]{2,})(?=[가-힣])", x)
            if m:
                낸.append(m.group(1))
    return tuple(dict.fromkeys(낸))


def 이름값(글들, 기준, 통화, 메타=None, 설=None, 다른회사=()):
    """[(곳, 글)], 내는 것: 막을 것. 기준해 = 재무기준일(없으면 평가기준일)의 연도."""
    설 = 설정() if 설 is None else 설
    메 = 메타 or {}
    날 = "%s" % (메.get("재무기준일") or 메.get("평가기준일") or "")
    기준해 = 날[:4] if re.match(r"\d{4}", 날) else None
    회사 = 이회사(메, 설)
    언 = [(곳, x) for 곳, 글 in 글들 for x in 언급(글, 설, 기준해, 회사, 날, 다른회사)]
    return 대조(언, 기준, 통화, 메타, 설), len(언)


def 엔진결과(가정):
    """세 시나리오 엔진 결과, 내는 것: ({시: 결과}, 못 돈 까닭 또는 None)."""
    엔 = importlib.import_module("dcf엔진")
    R = {}
    for 시 in 시나리오들:
        try:
            R[시] = 엔.계산(가정, 시)
        except Exception as e:                               # noqa: BLE001
            return R, "%s: %s" % (시, ("%s" % e).split("\n")[0][:160])
    return R, None


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="값 하한 · 같은 이름 다른 값(막는 점검)")
    ap.add_argument("가정")
    ap.add_argument("--레터", default=None)
    ap.add_argument("--장부", default=None)
    ap.add_argument("--엑셀", default=None)
    ap.add_argument("--듀엣", nargs="*", default=[])
    ap.add_argument("--json", action="store_true", help="결과를 JSON 으로 찍는다")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
        장부 = json.load(io.open(a.장부, encoding="utf-8")) if a.장부 else None
    except (OSError, ValueError) as e:
        print("입력을 못 읽었습니다: %s" % e)
        return 2
    메 = 가정.get("메타") or {}
    R, 못 = 엔진결과(가정)
    하 = 하한({시: (R[시].get("요약") if 시 in R else None) for 시 in 시나리오들}, 메)
    기준, 통화, 키 = 엔진기준(R.get("기준"), 메, None, 장부)
    글들 = 가정글들(가정)
    if a.레터:
        글들 += 레터글들(io.open(a.레터, encoding="utf-8").read())
    if a.엑셀:
        글들 += 엑셀글들(a.엑셀)
    for p in a.듀엣 or []:
        글들 += html글들(p)
    이, 수 = 이름값(글들, 기준, 통화, 메, None, 비교회사(가정, os.path.dirname(os.path.abspath(a.가정))))
    낸 = {"못돈": 못, "하한": 하, "이름값": 이, "언급수": 수, "기준": 기준, "키": 키}
    if a.json:
        print(json.dumps(낸, ensure_ascii=False, indent=1))
    else:
        if 못:
            print("엔진이 계산하지 못했습니다: %s" % 못)
        for x in 하:
            print("[막음] 값 하한: %s" % x["글"])
        for x in 이:
            print("[막음] 같은 이름 다른 값: %s" % x["글"])
        print("값 하한 막음 %d · 같은 이름 다른 값 막음 %d (이름 언급 %d곳)" % (len(하), len(이), 수))
    return 1 if (하 or 이) else 0


if __name__ == "__main__":
    sys.exit(main())
