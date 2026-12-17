# -*- coding: utf-8 -*-
"""본선넘김: 갈래가 본선에 넘기는 값과 판단 자리를 꼴 있는 칸(`본선넘김[]`)으로 받아, 값은 가정 JSON 에 붓고 판단은 장부에 남긴다.

갈래 산출 파일마다 최상위 `본선넘김[]` 을 둔다. 한 줄이 한 건이다. 값을 짓지 않는다. 갈래가 적은 값을 자리에 옮길 뿐이다.

    python 스크립트/본선넘김.py 넣기 --파일 _raw/동인원천.json --항목 '<JSON 객체>'     # 갈래가 한 건씩 더한다(꼴을 재고 넣는다)
    python 스크립트/본선넘김.py 넣기 --파일 _raw/동인원천.json --항목파일 항목.json     # 긴 한글은 파일로(객체 하나 또는 목록)
    python 스크립트/본선넘김.py 붓기 --가정 가정.json --확인                           # 쓰지 않고 무엇을 할지만
    python 스크립트/본선넘김.py 붓기 --가정 가정.json [--덮기]                         # 값을 붓고 장부 _raw/본선넘김.json 을 쓴다
    python 스크립트/본선넘김.py 닫기 --가정 가정.json --번호 A2-3 --고름 "…" --근거 "…" [--누가 사람]
    python 스크립트/본선넘김.py 닫기 --가정 가정.json --번호 A3-2 --기각 --근거 "…"     # 값을 붓지 않기로 한다
    python 스크립트/본선넘김.py 보기 --가정 가정.json
    python 스크립트/본선넘김.py 보기 --raw _raw                                     # 가정을 짓기 전(갈래 산출만)

한 건의 꼴
  번호      「<갈래>-<차례>」(A2-1 · B1-4). 갈래는 A2 · A3 · B1 · B2 · C1 · C2 · D · E · F. 넣기가 비어 있으면 매긴다
  종류      「값」(공시 · 원문에서 확인한 사실을 그 자리에 옮긴다) 또는 「판단」(본선 · 사람이 고른다)
  자리      가정 JSON 경로를 점으로 잇는다. 값은 필수이고 첫 마디가 관측 · 원천 · 원천근거 · 소비처 가운데 하나다.
            판단은 닿는 자리(모르면 null). 예: 관측.매출스트림.공시갈래수 · 원천.541 · 관측.사업지표.가입자수
  값        값 종류만. 수 · 글 · 객체. 원천.<번호> 는 {기간 ID: 수}
  단위      값이 수일 때 원문 단위(원 · 백만원 · 달러 · 명 · 주 · %). 원천.<번호> 는 필수. 판단 · 글이면 null
  근거      {출처, 기준일, 접수번호(있으면), 원문(인용 한 줄)}. 출처는 필수
  질문      판단 종류만. 무엇을 골라야 하나(한 문장)
  선택지    판단 종류만. 글 둘 이상
  기본      판단 종류만. 안 고르면 쓰는 선택지(규칙이 정한 것이 없으면 null)

붓기 규칙
  · 빈 자리(없음 · null · 빈 글 · 키트 가정 템플릿의 자리표시 글)만 채운다. 객체는 칸마다 견준다. 값이 다르면 덮지 않고 「차이」(종료 1).
    `--덮기` 를 줄 때만 덮는다
  · 원천.<번호> 의 기간 ID 는 가정의 기간 축에 있어야 한다. 단위가 금액이면(원 · 달러 계열) 메타.금액단위로 바꾼다.
    통화가 다르면 붓지 않는다(환율로 옮기지 않는다). 원천근거.<번호> 가 비어 있으면 근거로 채운다
  · 13번 원천 · 원천근거 · 소비처 가운데 500 밑 줄(재무제표 본표)은 어느 갈래도 여기서 붓지 않는다. A2 보정본을 `원천붓기.py` 가 옮긴다.
    A2 는 13번 자리를 아예 쓰지 않는다. 원천근거가 확인불가 · 묶임(다른 줄에 묶여 공시)이면 그 줄은 「자리충돌」로 붓지 않는다
  · 관측.* 은 옮기기만 한다. 단위가 금액이고 메타.금액단위와 다르면 붓지 않는다(「단위다름」)
  · 판단은 가정에 쓰지 않는다. 장부에 「대기」로 남고 `닫기` 로 닫는다. 같은 건(번호 · 지문)이면 다시 돌려도 닫힘이 남는다.
    다만 자리가 엔진 구조 선언 칸(`구조.<경로>` · 엔진이 받는 값 목록이 있는 칸)이고 고른 것이 그 값 하나면, 고름이 곧 그 칸의 값이다.
    `닫기` 가 그 칸에 쓰고 `붓기` 도 값처럼 붓는다(빈 칸만 · 다르면 차이). 예: 구조.할인.베타현금보정 · 보정됨
    βU 현금보정 표식 칸은 엔진과 같은 판정(`엔진.구조.현금보정판정` · 표식의 뜻은 βU 의 출처가 정한다)을 거친다(`_표식거름`).
    판단모형 규칙이 쓴 βU 면 그 뜻과 견주기만 하고 쓰지 않는다. 뜻이 비었으면 지금 βU 의 근거 10 이 같은 기계 표식을 달았을 때만 쓴다
    (C2 산출 βU 를 그 근거 글과 함께 옮긴 판). 그 밖(기본값 · 사람 βU)은 이 판단이 지금 βU 를 말하지 않으므로 쓰지 않고 닫힘으로 둔다
  · 닫힘마다 닫은 쪽과 근거 종류를 `닫힘판정.py` 로 가른다. 사람 닫힘은 `--누가 사람 --사람답파일 _raw/사람답/<파일>` 의 사람근거(파일 · 해시)로만 서고
    읽을 때마다 다시 잰다(확인 실패면 보고됨). 근거가 판단 대기 · 보고 말이면 「보고됨」이고 대기처럼 센다

읽는 파일(자리 고정): 아래 `갈래파일`. 장부: `_raw/본선넘김.json`. 자체검사 70 이 같은 셈(`점검`)으로 붓지 않은 값 · 닫지 않은 판단을 잰다.
종료 코드: 0 통과 · 1 차이, 꼴 오류, 단위다름, 대기 판단, --확인에서 바뀔 것 있음 · 2 입력 오류
"""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import io
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류                # noqa: E402
import 닫힘판정 as _닫힘판정                          # noqa: E402

형식 = "본선넘김 1"
장부이름 = "본선넘김.json"
칸이름 = "본선넘김"
갈래들 = ("A2", "A3", "B1", "B2", "C1", "C2", "D", "E", "F")
# _raw 아래 상대 경로: (기본 갈래, 받는 갈래들)
갈래파일 = {
    "원천_조립.json": ("A2", ("A2",)),
    "동인원천.json": ("A3", ("A3",)),
    "매출스트림_웹조사.json": ("B1", ("B1",)),            # 병합은 본선넘김을 옮기지 않는다(B1 줄만)
    "매출스트림_심화.json": ("B2", ("B2",)),
    "외부제약.json": ("D", ("D",)),
    "경쟁사제약.json": ("D", ("D",)),
    "peers/핵심표본.json": ("C1", ("C1", "C2")),
    "peers/C2_상태.json": ("C2", ("C2",)),                # C2 는 C1 산출(핵심표본)을 쓰지 못한다(훅 소유 표). 판단 문항은 제 상태 파일에 둔다
    "동인진단.json": ("E", ("E",)),
    "투자능력.json": ("F", ("F",)),
}
값뿌리 = ("관측", "원천", "원천근거", "소비처")
A2몫 = ("원천", "원천근거", "소비처")
A2줄상한 = 500                                         # 13번 원천 행 가운데 이 번호 밑(재무제표 본표 줄)은 A2 보정본 · 원천붓기 몫이다
묶임낱말 = ("확인불가", "확인 불가", "묶여", "묶임", "묶음", "합산")   # 원천근거가 이 글이면 그 칸은 다른 줄에 이미 들어 있다


class 멈춤(Exception):
    pass


def _읽기(p):
    try:
        with io.open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _쓰기(p, d):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    t = p + ".쓰는중"
    with io.open(t, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(t, p)


def _수(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _같음(a, b):
    x, y = _수(a), _수(b)
    if x is not None and y is not None:
        return abs(x - y) <= max(1e-9 * max(abs(x), abs(y)), 1e-12)
    return json.dumps(a, ensure_ascii=False, sort_keys=True) == json.dumps(b, ensure_ascii=False, sort_keys=True)


def 지문(항목):
    """닫힘을 잇는 지문. 번호와 뜻 칸(종류 · 자리 · 값 · 단위 · 질문 · 선택지)으로 잰다. 근거 글만 고치면 그대로다."""
    뜻 = {k: 항목.get(k) for k in ("번호", "종류", "자리", "값", "단위", "질문", "선택지")}
    return hashlib.sha256(json.dumps(뜻, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


# ── 꼴 ────────────────────────────────────────────────────────────────

def 꼴검사(항목, 받는갈래=갈래들):
    """꼴 한 건을 잰다. 낸다: 틀린 곳[] (비면 통과)."""
    틀 = []
    if not isinstance(항목, dict):
        return ["객체가 아니다"]
    번 = 항목.get("번호")
    m = re.match(r"^([A-Z][0-9]?)-(\d+)$", "%s" % (번 or ""))
    if not m or m.group(1) not in 갈래들:
        틀.append("번호 「%s」 가 「<갈래>-<차례>」 꼴이 아니다(갈래: %s)" % (번, " · ".join(갈래들)))
    elif m.group(1) not in 받는갈래:
        틀.append("번호 %s 의 갈래가 이 파일의 갈래(%s)가 아니다" % (번, " · ".join(받는갈래)))
    종 = 항목.get("종류")
    근 = 항목.get("근거")
    if not (isinstance(근, dict) and ("%s" % (근.get("출처") or "")).strip()):
        틀.append("근거.출처가 없다")
    자 = 항목.get("자리")
    if 종 == "값":
        if not (isinstance(자, str) and 자.strip()):
            틀.append("값인데 자리가 없다")
        else:
            뿌 = 자.split(".")[0]
            if 뿌 not in 값뿌리:
                틀.append("값의 자리는 %s 아래만 된다(「%s」). 다른 자리는 판단으로 넘긴다" % (" · ".join(값뿌리), 자))
            if any(not x.strip() for x in 자.split(".")):
                틀.append("자리에 빈 마디가 있다(「%s」)" % 자)
            if m and m.group(1) == "A2" and 뿌 in A2몫:
                틀.append("A2 의 13번 원천 · 원천근거 · 소비처는 보정본(_raw/원천_조립.json)에 두고 원천붓기.py 가 옮긴다")
            if 뿌 in A2몫 and len(자.split(".")) > 1:
                n = 자.split(".")[1]
                if not n.isdigit():
                    틀.append("%s 자리의 번호가 수가 아니다(「%s」)" % (뿌, 자))
                elif int(n) < A2줄상한:
                    틀.append("13번 %s 줄은 A2 몫이다(%d 밑). A2 보정본에 두고 원천붓기.py 가 옮긴다. 다른 갈래는 판단으로 넘긴다" % (n, A2줄상한))
            if 뿌 == "원천":
                if len(자.split(".")) != 2:
                    틀.append("원천 자리는 「원천.<번호>」 꼴이다")
                if not (isinstance(항목.get("값"), dict) and 항목["값"] and all(_수(v) is not None for v in 항목["값"].values())):
                    틀.append("원천 값은 {기간 ID: 수} 꼴이다")
                if not ("%s" % (항목.get("단위") or "")).strip():
                    틀.append("원천 값에 단위가 없다(원 · 백만원 · 달러 · 명 · 주 · %)")
        if 항목.get("값") is None:
            틀.append("값 종류인데 값이 null 이다(못 찾았으면 넘기지 않고 확인불가에 적는다)")
    elif 종 == "판단":
        if not ("%s" % (항목.get("질문") or "")).strip():
            틀.append("판단인데 질문이 없다")
        선 = 항목.get("선택지")
        if not (isinstance(선, list) and len([x for x in 선 if ("%s" % x).strip()]) >= 2):
            틀.append("판단의 선택지는 글 둘 이상이다")
        elif 항목.get("기본") is not None and 항목.get("기본") not in 선:
            틀.append("기본 「%s」 가 선택지에 없다" % 항목.get("기본"))
        if 자 is not None and not isinstance(자, str):
            틀.append("판단의 자리는 글 또는 null 이다")
    else:
        틀.append("종류는 「값」 또는 「판단」 이다(「%s」)" % 종)
    return 틀


def 모으기(raw):
    """갈래 파일의 본선넘김[] 을 모은다. 낸다: (항목[], 꼴오류[]). 항목마다 `파일` 을 단다. 같은 번호가 두 파일에 같은 뜻으로 있으면 한 건이다."""
    모, 틀린 = {}, []
    for 상, (_기본, 받는) in 갈래파일.items():
        p = os.path.join(raw, *상.split("/"))
        d = _읽기(p) if os.path.exists(p) else None
        if not isinstance(d, dict) or 칸이름 not in d:
            continue
        줄들 = d.get(칸이름)
        if not isinstance(줄들, list):
            틀린.append({"파일": 상, "번호": None, "틀림": ["본선넘김 이 목록이 아니다"]})
            continue
        for x in 줄들:
            틀 = 꼴검사(x, 받는)
            if 틀:
                틀린.append({"파일": 상, "번호": x.get("번호") if isinstance(x, dict) else None, "틀림": 틀})
                continue
            y = dict(x, 파일=상, 지문=지문(x))
            옛 = 모.get(x["번호"])
            if 옛 and 옛["지문"] != y["지문"]:
                틀린.append({"파일": 상, "번호": x["번호"], "틀림": ["번호가 %s 에도 있는데 뜻이 다르다" % 옛["파일"]]})
                continue
            모.setdefault(x["번호"], y)
    차례 = lambda 번: (갈래들.index(번.split("-")[0]), int(번.split("-")[1]))   # noqa: E731
    return [모[k] for k in sorted(모, key=차례)], 틀린


# ── 가정 자리 ─────────────────────────────────────────────────────────

def _틀값():
    try:
        import 원천붓기 as _w                           # noqa: PLC0415
        return _w.틀값()
    except Exception:                                    # noqa: BLE001
        return {"원천근거": {}, "소비처": {}}


def _빈(v, 뿌=None, 번호=None, 틀=None):
    if v is None or (isinstance(v, str) and not v.strip()):
        return True
    if isinstance(v, list) and all(x is None or (isinstance(x, str) and not x.strip()) for x in v):
        return True
    if 틀 and 뿌 in ("원천근거", "소비처") and 번호 is not None:
        return v in 틀.get(뿌, {}).get(번호, [])
    return False


def _자리값(가정, 자리):
    """낸다: (있나, 값, 충돌 글). 중간 마디가 객체가 아니면 충돌."""
    cur = 가정
    마디 = 자리.split(".")
    for i, k in enumerate(마디):
        if not isinstance(cur, dict):
            return False, None, "「%s」 가 객체가 아니다" % ".".join(마디[:i])
        if k not in cur:
            return False, None, None
        cur = cur[k]
    return True, cur, None


def _자리쓰기(가정, 자리, 값):
    cur = 가정
    마디 = 자리.split(".")
    for k in 마디[:-1]:
        if k not in cur or cur[k] is None:
            cur[k] = {}
        cur = cur[k]
    cur[마디[-1]] = 값


def _배율(가정, 단위, 번호=None):
    """원천 값의 단위에서 (배, 설명) 을 낸다. 금액 단위가 아니면 (1.0, None). 통화가 다르거나 가정 단위를 못 읽으면 멈춤."""
    import 도착점가드 as 가드                          # noqa: PLC0415
    원 = 가드.단위풀기(단위)
    if not 원:
        return 1.0, None
    메 = 가정.get("메타") or {}
    키 = "주당단위" if 번호 == "99" else "금액단위"
    금 = 가드.단위풀기(메.get(키))
    if not 금:
        raise 멈춤("가정 메타.%s 「%s」 를 읽지 못했다" % (키, 메.get(키)))
    if 원[0] != 금[0]:
        raise 멈춤("통화가 다르다(넘긴 값 %s · 가정 %s %s). 환율로 옮기지 않는다" % (단위, 키, 메.get(키)))
    return 원[1] / 금[1], "%s 에서 %s 로" % (단위, 메.get(키))


def _축ID(가정):
    try:
        from 기간축 import 기간축                       # noqa: PLC0415
        return list(기간축(가정).ID)
    except Exception:                                    # noqa: BLE001
        return None


def 견주기(가정, 항목, 축=None, 틀=None, 덮기=False):
    """값 한 건을 가정과 견준다. 낸다: {상태, 바꿈[(자리, 새값)], 차이[글], 알림}.
    상태: 같음 · 부을것 · 차이 · 단위다름 · 자리충돌."""
    자리 = 항목["자리"]
    뿌 = 자리.split(".")[0]
    번호 = 자리.split(".")[1] if 뿌 in A2몫 and len(자리.split(".")) > 1 else None
    값 = copy.deepcopy(항목["값"])
    알림 = None
    if 뿌 in A2몫 and 번호:
        _g, 근옛, _c = _자리값(가정, "원천근거.%s" % 번호)
        글 = " ".join("%s" % x for x in (근옛 if isinstance(근옛, list) else [근옛]) if x is not None)
        if not _빈(근옛, "원천근거", 번호, 틀) and any(w in 글 for w in 묶임낱말):
            return {"상태": "자리충돌", "바꿈": [], "차이": ["원천근거.%s 가 「%s」 다. 그 값은 다른 줄에 묶여 있을 수 있어 붓지 않는다(이중 계상)" % (번호, 글[:60])],
                    "알림": None}
    if 뿌 == "원천":
        try:
            배, 알림 = _배율(가정, 항목.get("단위"), 번호)
        except 멈춤 as e:
            return {"상태": "단위다름", "바꿈": [], "차이": ["%s" % e], "알림": None}
        if 축 is not None:
            밖 = [k for k in 값 if k not in 축]
            if 밖:
                return {"상태": "자리충돌", "바꿈": [], "차이": ["기간 ID %s 가 가정의 기간 축에 없다" % " · ".join(밖)], "알림": None}
        값 = {k: float(v) * 배 for k, v in 값.items()}
    elif 뿌 == "관측":
        try:
            배, _a = _배율(가정, 항목.get("단위"))
        except 멈춤 as e:
            return {"상태": "단위다름", "바꿈": [], "차이": ["%s" % e], "알림": None}
        if abs(배 - 1.0) > 1e-12:
            return {"상태": "단위다름", "바꿈": [], "차이": ["관측 자리는 단위를 바꾸지 않는다 · 넘긴 단위 %s 가 메타.금액단위 %s 와 다르다"
                                                      % (항목.get("단위"), (가정.get("메타") or {}).get("금액단위"))], "알림": None}
    있, 옛, 충 = _자리값(가정, 자리)
    if 충:
        return {"상태": "자리충돌", "바꿈": [], "차이": [충], "알림": 알림}
    바꿈, 차이 = [], []
    if isinstance(값, dict) and 있 and isinstance(옛, dict):
        for k, v in 값.items():
            o = 옛.get(k)
            if _빈(o):
                바꿈.append(("%s.%s" % (자리, k), v))
            elif not _같음(o, v):
                차이.append("%s.%s 가정 %s · 넘김 %s" % (자리, k, json.dumps(o, ensure_ascii=False)[:60], json.dumps(v, ensure_ascii=False)[:60]))
                if 덮기:
                    바꿈.append(("%s.%s" % (자리, k), v))
    elif not 있 or _빈(옛, 뿌, 번호, 틀):
        바꿈.append((자리, 값))
    elif not _같음(옛, 값):
        차이.append("%s 가정 %s · 넘김 %s" % (자리, json.dumps(옛, ensure_ascii=False)[:60], json.dumps(값, ensure_ascii=False)[:60]))
        if 덮기:
            바꿈.append((자리, 값))
    # 원천 값을 붓는데 원천근거가 비었으면 근거로 채운다(A2 몫은 여기 오지 않는다)
    if 뿌 == "원천" and 바꿈:
        _g, 옛근, _c = _자리값(가정, "원천근거.%s" % 번호)
        if _빈(옛근, "원천근거", 번호, 틀):
            근 = 항목.get("근거") or {}
            출 = ("%s" % 근.get("출처")).strip()
            if 근.get("접수번호"):
                출 += " · 접수 %s" % 근["접수번호"]
            바꿈.append(("원천근거.%s" % 번호, [출, 근.get("기준일"), "확인완료", None]))
    상태 = "차이" if 차이 else ("부을것" if 바꿈 else "같음")
    return {"상태": 상태, "바꿈": 바꿈, "차이": 차이, "알림": 알림}


# ── 장부 ──────────────────────────────────────────────────────────────

def 장부경로(raw):
    return os.path.join(raw, 장부이름)


def _닫힘표(raw):
    d = _읽기(장부경로(raw)) or {}
    return {x.get("번호"): x for x in d.get("항목") or [] if isinstance(x, dict) and x.get("닫힘")}


def _닫힘(항목, 닫힘표):
    옛 = 닫힘표.get(항목["번호"])
    if 옛 and 옛.get("지문") == 항목["지문"]:
        return 옛["닫힘"]
    return None


def 구조받는값(자리):
    """판단의 자리가 엔진 구조 선언 칸(`구조.<경로>` · 엔진 `등록.지금받는전부()` 에 있는 경로)이면 그 칸이 받는 값 목록. 아니면 None.
    목록 경로(`[]`)는 받지 않는다. 받는 값 표는 엔진이 정한다(여기서 따로 두지 않는다)."""
    if not isinstance(자리, str) or not 자리.startswith("구조.") or "[" in 자리:
        return None
    try:
        import importlib                                      # noqa: PLC0415
        받 = importlib.import_module("엔진.등록").지금받는전부()
    except Exception:                                        # noqa: BLE001
        return None
    v = 받.get(자리[len("구조."):])
    return tuple(v) if v else None


def 판단쓸값(항목, 닫):
    """닫은 판단이 가정 칸에 닿는 값. 자리가 구조 선언 칸이고 고른 것이 그 칸이 받는 값이면 그 값, 아니면 None.
    판단의 고름은 대개 글이라 가정에 쓰지 않는다. 구조 선언 칸은 고름이 곧 칸의 값이다(예: 구조.할인.베타현금보정 · 보정됨)."""
    if not 닫 or 닫.get("기각") or 항목.get("종류") != "판단":
        return None
    받 = 구조받는값(항목.get("자리"))
    고름 = 닫.get("고름")
    return 고름 if 받 and 고름 in 받 else None


표식자리 = "구조.할인.베타현금보정"


def _표식거름(가정, 항목, 쓸):
    """βU 현금보정 표식 칸을 쓰기 전에 표식의 뜻(`현금보정판정`)을 거친다. 돌려줌: (「견주기」 · 「닫힘」 · 「차이」, 차이 글).
    견주기 = 적힌 칸과 견주어 비었으면 쓴다(옛 동작). 닫힘 = 쓸 것 없음. 차이 = 규칙이 정한 뜻과 고른 것이 다름(덮어도 뜻이 바뀌지 않는다)."""
    if 항목.get("자리") != 표식자리:
        return "견주기", None
    import importlib                                          # noqa: PLC0415
    구모 = importlib.import_module("엔진.구조")
    v, 출처 = 구모.현금보정판정(가정)
    if 출처 == "규칙":
        if v == 쓸:
            return "닫힘", None
        return "차이", "판단모형 규칙이 쓴 βU 의 표식 뜻은 %s(βU 표 재료의 현금보정)인데 고른 것은 %s" % (v, 쓸)
    if v is not None:
        return "견주기", None
    표 = 구모.근거현금보정표식(구모.근거지금글(((가정.get("WACC근거") or {}).get("10")) or []))
    return ("견주기", None) if 표 and 구모.현금보정표식말.get(표) == 쓸 else ("닫힘", None)


def 판정(가정, raw, 덮기=False):
    """낸다: (줄[], 꼴오류[]). 줄마다 상태와 바꿈. 가정은 바꾸지 않는다.
    닫은 판단의 자리가 구조 선언 칸이면(`판단쓸값`) 값처럼 견준다. 비었으면 부을것, 다르면 차이, 같으면 닫힘."""
    항목들, 틀린 = 모으기(raw)
    축 = _축ID(가정)
    틀 = _틀값()
    닫표 = _닫힘표(raw)
    줄 = []
    for x in 항목들:
        r = {k: x.get(k) for k in ("번호", "파일", "지문", "종류", "자리", "값", "단위", "근거", "질문", "선택지", "기본")}
        닫 = _닫힘(x, 닫표)
        보고 = None
        if 닫:
            r["닫힘"] = 닫
            # 사람 닫힘은 사람근거를 읽을 때마다 다시 잰다. 보고 · 판단 대기 근거로 닫은 것은 보고됨(미결)
            판 = _닫힘판정.판정(닫.get("근거"), _닫힘판정.사람근거주장(닫), 회차=os.path.dirname(os.path.abspath(raw)))
            r["닫은쪽"], r["근거종류"] = 판["닫은쪽"], 판["근거종류"]
            if 판["근거실패"]:
                r["근거실패"] = 판["까닭"]
            보고 = None if 판["닫힘"] else 판
        if 보고:
            r["상태"] = "보고됨"
            r["바꿈"] = []
            r["보고까닭"] = 보고["까닭"]
        elif x["종류"] == "판단":
            r["상태"] = "닫힘" if 닫 else "대기"
            r["바꿈"] = []
            쓸 = 판단쓸값(x, 닫)
            거, 거글 = _표식거름(가정, x, 쓸) if 쓸 is not None else ("닫힘", None)
            if 거 == "차이":
                r.update(상태="차이", 바꿈=[], 차이=[거글])
            elif 거 == "견주기":
                s = 견주기(가정, dict(x, 값=쓸), 축, 틀, 덮기)
                if s["상태"] in ("부을것", "차이"):
                    r.update(상태=s["상태"], 바꿈=s["바꿈"], 차이=s["차이"])
        elif 닫 and 닫.get("기각"):
            r["상태"] = "기각"
            r["바꿈"] = []
        else:
            s = 견주기(가정, x, 축, 틀, 덮기)
            r.update(상태=s["상태"], 바꿈=s["바꿈"], 차이=s["차이"])
            if s["알림"]:
                r["단위바꿈"] = s["알림"]
        줄.append(r)
    return 줄, 틀린


def 점검(가정, raw):
    """자체검사 70 의 셈. 낸다: (오류[], 경보[], 목록[]). 파일을 쓰지 않는다."""
    오류, 경보, 목록 = [], [], []
    if not raw or not os.path.isdir(raw):
        목록.append("  _raw 가 없다(시험 가정) · 해당 없음")
        return 오류, 경보, 목록
    줄, 틀린 = 판정(가정, raw)
    if not 줄 and not 틀린:
        목록.append("  갈래가 넘긴 건이 없다(본선넘김[] 없음)")
        return 오류, 경보, 목록
    for t in 틀린:
        경보.append("  %s %s 꼴 오류: %s" % (t["파일"], t.get("번호") or "", " · ".join(t["틀림"])))
    for r in 줄:
        머 = "%s(%s)" % (r["번호"], r["파일"])
        if r["상태"] == "부을것":
            오류.append("  **%s 가 넘긴 값을 가정에 붓지 않았다(%s)** · `python 스크립트/본선넘김.py 붓기 --가정 <가정>` 으로 붓거나 "
                      "`닫기 --기각` 으로 까닭을 남긴다" % (머, r["자리"]))
        elif r["상태"] == "차이":
            경보.append("  %s 넘긴 값과 가정 값이 다르다: %s · 갈래 값이 맞으면 `붓기 --덮기`, 가정 값이 맞으면 `닫기 --번호 %s --기각`"
                      % (머, " · ".join(r.get("차이") or [])[:200], r["번호"]))
        elif r["상태"] in ("단위다름", "자리충돌"):
            경보.append("  %s %s: %s" % (머, r["상태"], " · ".join(r.get("차이") or [])[:200]))
        elif r["상태"] == "보고됨":
            경보.append("  %s 보고됨(미결): %s · %s%s · 사람 답이면 `닫기 --번호 %s … --누가 사람 --사람답파일 _raw/사람답/<파일>`, 원문 · 도구로 확정한 사실이면 근거 첫 칸을 [원문 · 값 차이] 꼴로 · 출처와 함께"
                      % (머, r.get("질문") or r.get("자리") or "", r.get("보고까닭"), " · 경보: 사람근거 확인 실패" if r.get("근거실패") else "", r["번호"]))
        elif r["상태"] == "대기":
            경보.append("  %s 판단 대기: %s (선택지 %s · 기본 %s) · 멈춤 문항으로 올리거나 `닫기 --번호 %s --고름 …`"
                      % (머, r.get("질문"), " / ".join("%s" % s for s in r.get("선택지") or []), r.get("기본"), r["번호"]))
        else:
            닫 = r.get("닫힘") or {}
            목록.append("  %s %s %s%s" % (머, r["상태"], r.get("자리") or "",
                                        (" · %s" % (닫.get("고름") or "기각")) if 닫 else ""))
    return 오류, 경보, 목록


# ── 명령 ──────────────────────────────────────────────────────────────

def _raw곳(가정경로, raw=None):
    return os.path.abspath(raw) if raw else os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw")


def 넣기(파일, 항목들, 갈래=None, 쓰기=print):
    p = os.path.abspath(파일)
    raw = None
    for 상, (기본, 받는) in 갈래파일.items():
        꼬리 = os.sep + os.path.join("_raw", *상.split("/"))
        if p.endswith(꼬리):
            raw, 기갈, 받 = p[: -len(꼬리)], 기본, 받는
            break
    if raw is None:
        raise 멈춤("갈래 산출 자리가 아니다: %s (받는 자리: %s)" % (파일, " · ".join("_raw/" + k for k in 갈래파일)))
    갈 = 갈래 or 기갈
    if 갈 not in 받:
        raise 멈춤("이 파일은 %s 갈래 자리다(--갈래 %s)" % (" · ".join(받), 갈))
    d = _읽기(p) if os.path.exists(p) else {}
    if not isinstance(d, dict):
        raise 멈춤("파일을 읽지 못했다(JSON 객체가 아니다): %s" % 파일)
    줄들 = d.setdefault(칸이름, [])
    if not isinstance(줄들, list):
        raise 멈춤("파일의 본선넘김 이 목록이 아니다")
    있는 = {x.get("번호") for x in 줄들 if isinstance(x, dict)}
    낸 = []
    for x in 항목들:
        x = dict(x)
        if not x.get("번호"):
            n = 1 + max([int(b.split("-")[1]) for b in 있는 if isinstance(b, str) and b.startswith(갈 + "-") and b.split("-")[1].isdigit()] or [0])
            x["번호"] = "%s-%d" % (갈, n)
        틀 = 꼴검사(x, 받)
        if 틀:
            raise 멈춤("꼴이 틀렸다(%s): %s" % (x.get("번호"), " · ".join(틀)))
        if x["번호"] in 있는:
            raise 멈춤("번호 %s 가 이미 있다" % x["번호"])
        있는.add(x["번호"])
        줄들.append(x)
        낸.append(x["번호"])
    _쓰기(p, d)
    쓰기("넣음 %s · %s" % (" · ".join(낸), os.path.relpath(p)))
    return 낸


def 붓기(가정경로, raw=None, 확인=False, 덮기=False, 쓰기=print):
    가정 = _읽기(가정경로)
    if not isinstance(가정, dict):
        raise 멈춤("가정 파일을 읽지 못했다: %s" % 가정경로)
    raw = _raw곳(가정경로, raw)
    if not os.path.isdir(raw):
        raise 멈춤("_raw 가 없다: %s" % raw)
    줄, 틀린 = 판정(가정, raw, 덮기)
    바꿀 = [(r, a, v) for r in 줄 if r["상태"] in ("부을것", "차이") for a, v in r["바꿈"]]
    for t in 틀린:
        쓰기("꼴오류 %s %s: %s" % (t["파일"], t.get("번호") or "", " · ".join(t["틀림"])))
    for r in 줄:
        덧 = ""
        if r.get("차이"):
            덧 = " · " + " · ".join(r["차이"])[:200]
        elif r["종류"] == "판단" and r["상태"] == "대기":
            덧 = " · %s (기본 %s)" % (r.get("질문"), r.get("기본"))
        쓰기("%-6s %-5s %-6s %s%s%s" % (r["번호"], r["종류"], r["상태"], r.get("자리") or "",
                                     (" · " + r["단위바꿈"]) if r.get("단위바꿈") else "", 덧))
    if 확인:
        쓰기("확인만: 바꿀 칸 %d" % len(바꿀))
        return 발견 if (바꿀 or 틀린 or any(r["상태"] in ("차이", "단위다름", "자리충돌", "대기", "보고됨") for r in 줄)) else 통과
    if 바꿀:
        for _r, a, v in 바꿀:
            _자리쓰기(가정, a, v)
        _쓰기(가정경로, 가정)
        for r in 줄:
            if r["상태"] == "부을것" or (덮기 and r["상태"] == "차이" and r["바꿈"]):
                r["상태"] = "덮음" if r["상태"] == "차이" else "부음"
    장부 = {"형식": 형식, "지은때": datetime.datetime.now().replace(microsecond=0).isoformat(),
          "가정": os.path.basename(가정경로), "항목": 줄, "꼴오류": 틀린,
          "셈": {s: sum(1 for r in 줄 if r["상태"] == s) for s in sorted({r["상태"] for r in 줄})}}
    _쓰기(장부경로(raw), 장부)
    쓰기("부은 칸 %d · 장부 %s · %s" % (len(바꿀), os.path.relpath(장부경로(raw)),
                                     " · ".join("%s %d" % kv for kv in 장부["셈"].items()) or "건 없음"))
    남음 = 틀린 or any(r["상태"] in ("차이", "단위다름", "자리충돌", "대기", "보고됨") for r in 줄)
    return 발견 if 남음 else 통과


def 닫기(가정경로, 번호, 고름=None, 기각=False, 근거="", 누가="본선", raw=None, 쓰기=print, 사람답파일=None, 답줄=None):
    가정 = _읽기(가정경로)
    if not isinstance(가정, dict):
        raise 멈춤("가정 파일을 읽지 못했다: %s" % 가정경로)
    raw = _raw곳(가정경로, raw)
    if not ("%s" % (근거 or "")).strip():
        raise 멈춤("--근거 가 비었다(무엇을 보고 왜)")
    항목들, _t = 모으기(raw)
    x = {h["번호"]: h for h in 항목들}.get(번호)
    if not x:
        raise 멈춤("번호 %s 가 갈래 파일에 없다" % 번호)
    if x["종류"] == "판단" and not 고름:
        raise 멈춤("판단은 --고름 이 필요하다(선택지: %s)" % " / ".join("%s" % s for s in x.get("선택지") or []))
    if x["종류"] == "값" and not 기각:
        raise 멈춤("값은 붓기로 닫는다. 붓지 않기로 했으면 --기각")
    d = _읽기(장부경로(raw)) or {"형식": 형식, "항목": []}
    줄들 = [r for r in d.get("항목") or [] if r.get("번호") != 번호]
    닫 = {"누가": 누가, "근거": 근거, "때": datetime.datetime.now().replace(microsecond=0).isoformat()}
    회차 = os.path.dirname(os.path.abspath(raw))
    if 누가 == "사람":
        사람근거, 까닭 = _닫힘판정.사람근거짓기(사람답파일 or "", 회차, [답줄, 번호])     # 그 판단의 답 줄만으로 닫힘을 잰다
        if not 사람근거:
            raise 멈춤("--누가 사람 을 받지 않았다: %s. 무인 · 과거 시점 회차에서는 쓰지 않는다" % 까닭)
        닫["사람근거"] = 사람근거
    판 = _닫힘판정.판정(근거, _닫힘판정.사람근거주장(닫), 회차=회차)
    닫["닫은쪽"], 닫["근거종류"] = 판["닫은쪽"], 판["근거종류"]
    if not 판["닫힘"]:
        쓰기("알림 %s: %s. 장부에 「보고됨(미결)」으로 남는다" % (번호, 판["까닭"]))
    if 기각:
        닫["기각"] = True
    else:
        닫["고름"] = 고름
        if 고름 not in (x.get("선택지") or []):
            닫["선택지밖"] = True
    r = {k: x.get(k) for k in ("번호", "파일", "지문", "종류", "자리", "값", "단위", "근거", "질문", "선택지", "기본")}
    r.update(상태="기각" if 기각 else "닫힘", 닫힘=닫)
    줄들.append(r)
    # 고른 것이 구조 선언 칸의 값이면 그 칸에 쓴다(빈 칸만 · 다르면 덮지 않고 알린다 · 보고됨이면 쓰지 않는다)
    쓸 = 판단쓸값(x, 닫) if 판["닫힘"] else None
    거, 거글 = _표식거름(가정, x, 쓸) if 쓸 is not None else ("닫힘", None)
    if 거 == "차이":
        r.update(상태="차이", 바꿈=[], 차이=[거글])
        쓰기("알림 %s: %s. 쓰지 않았다" % (번호, 거글))
    elif 거 == "견주기":
        s = 견주기(가정, dict(x, 값=쓸))
        if s["상태"] == "부을것":
            for a, v in s["바꿈"]:
                _자리쓰기(가정, a, v)
            _쓰기(가정경로, 가정)
            r["상태"] = "부음"
            쓰기("씀 %s · %s = %s" % (번호, x["자리"], 쓸))
        elif s["상태"] == "차이":
            r.update(상태="차이", 바꿈=[(x["자리"], 쓸)], 차이=s["차이"])
            쓰기("알림 %s: 가정 %s 에 다른 값이 있어 쓰지 않았다(%s). 고른 것이 맞으면 `붓기 --덮기`" % (번호, x["자리"], " · ".join(s["차이"])))
    d["항목"] = 줄들
    _쓰기(장부경로(raw), d)
    쓰기("닫음 %s · %s%s%s" % (번호, "기각" if 기각 else 고름, " · 선택지 밖" if 닫.get("선택지밖") else "",
                           " · AI 대리 답" if 판["근거종류"] == "AI 대리 답" else ""))
    return 통과


def 목록보기(raw, 쓰기=print):
    """가정 없이 갈래 산출의 본선넘김[] 만 보인다(설계도를 쓰기 전)."""
    if not os.path.isdir(raw):
        raise 멈춤("_raw 가 없다: %s" % raw)
    항목들, 틀린 = 모으기(raw)
    닫표 = _닫힘표(raw)
    for t in 틀린:
        쓰기("꼴오류 %s %s: %s" % (t["파일"], t.get("번호") or "", " · ".join(t["틀림"])))
    for x in 항목들:
        닫 = _닫힘(x, 닫표)
        if x["종류"] == "값":
            쓰기("%-6s 값   %s = %s%s · %s" % (x["번호"], x["자리"], json.dumps(x["값"], ensure_ascii=False)[:80],
                                           (" " + x["단위"]) if x.get("단위") else "", (x.get("근거") or {}).get("출처")))
        else:
            쓰기("%-6s 판단 %s %s (선택지 %s · 기본 %s)" % (x["번호"], "닫힘 " + ("%s" % 닫.get("고름")) if 닫 else "대기", x.get("질문"),
                                                  " / ".join("%s" % s for s in x.get("선택지") or []), x.get("기본")))
    쓰기("값 %d · 판단 %d · 꼴오류 %d" % (sum(1 for x in 항목들 if x["종류"] == "값"), sum(1 for x in 항목들 if x["종류"] == "판단"), len(틀린)))
    return 발견 if 틀린 else 통과


def _항목읽기(a):
    if a.항목파일:
        d = _읽기(a.항목파일)
        if d is None:
            raise 멈춤("항목 파일을 읽지 못했다: %s" % a.항목파일)
    elif a.항목:
        try:
            d = json.loads(a.항목)
        except ValueError as e:
            raise 멈춤("항목 JSON 을 읽지 못했다: %s" % e)
    else:
        raise 멈춤("--항목 또는 --항목파일")
    return d if isinstance(d, list) else [d]


def main(argv=None):
    ap = argparse.ArgumentParser(description="갈래가 본선에 넘긴 값 · 판단(본선넘김[])을 가정에 붓고 장부에 남긴다", allow_abbrev=False)
    sub = ap.add_subparsers(dest="일", required=True)
    s = sub.add_parser("넣기", allow_abbrev=False, help="갈래 산출 파일에 한 건(또는 여럿)을 꼴을 재고 넣는다")
    s.add_argument("--파일", required=True, help="갈래 산출(_raw/원천_조립.json · 동인원천.json · 매출스트림_웹조사.json …)")
    s.add_argument("--항목", default=None, help="JSON 객체 또는 목록")
    s.add_argument("--항목파일", default=None, help="JSON 객체 또는 목록이 든 파일(긴 한글은 이쪽)")
    s.add_argument("--갈래", default=None, help="번호를 매길 갈래(기본: 파일 자리의 갈래)")
    for 이름, 도움 in (("붓기", "값을 가정에 붓고 장부를 쓴다"), ("보기", "쓰지 않고 장부 꼴로 보인다")):
        s = sub.add_parser(이름, allow_abbrev=False, help=도움)
        s.add_argument("--가정", required=(이름 == "붓기"), help="가정 JSON(보기는 없어도 된다. 그때는 --raw 의 갈래 산출만 읽는다)")
        s.add_argument("--raw", default=None, help="기본: 가정 곁 _raw")
        if 이름 == "붓기":
            s.add_argument("--확인", action="store_true", help="쓰지 않고 차이만")
            s.add_argument("--덮기", action="store_true", help="가정 값과 달라도 넘긴 값으로 덮는다")
    s = sub.add_parser("닫기", allow_abbrev=False, help="판단을 고르거나 값을 기각한다")
    s.add_argument("--가정", required=True)
    s.add_argument("--raw", default=None)
    s.add_argument("--번호", required=True)
    s.add_argument("--고름", default=None)
    s.add_argument("--기각", action="store_true")
    s.add_argument("--근거", required=True)
    s.add_argument("--누가", default="본선", choices=["본선", "사람"])
    s.add_argument("--사람답파일", default=None, help="--누가 사람 일 때 필수. 회차 폴더 _raw/사람답/ 아래의 사람 답 파일(「받은 시각:」 줄 · 「## 원문」 절)")
    s.add_argument("--답줄", default=None, help="사람 답 파일 `## 원문` 에서 이 판단의 답 줄 머리 표지(기본: --번호). 그 줄만으로 닫힘을 잰다")
    a = ap.parse_args(argv)
    try:
        if a.일 == "넣기":
            넣기(a.파일, _항목읽기(a), a.갈래)
            return 통과
        if a.일 == "붓기":
            return 붓기(a.가정, a.raw, a.확인, a.덮기)
        if a.일 == "보기":
            return 붓기(a.가정, a.raw, 확인=True) if a.가정 else 목록보기(a.raw or "_raw")
        return 닫기(a.가정, a.번호, a.고름, a.기각, a.근거, a.누가, a.raw, 사람답파일=a.사람답파일, 답줄=a.답줄)
    except 멈춤 as e:
        print("멈춤: %s" % e)
        return 입력오류


if __name__ == "__main__":
    sys.exit(main())
