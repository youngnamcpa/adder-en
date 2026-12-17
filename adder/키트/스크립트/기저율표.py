# -*- coding: utf-8 -*-
"""국내 공시 분위표 읽기. 키트에 실린 요약 표(`기저율표_KR.json`)에서 평가기준일에 맞는 판을 고르고 줄을 꺼낸다.

표는 관리자가 한 번 받은 국내 상장사 공시 패널(협업/패널/국내패널받기.py)에서 지은 요약 통계다(협업/패널/분위표만들기.py).
사용자는 공시를 받지 않는다. 표에는 회사 단위 값이 없다.

  표읽기(경로=None)                       표 전체(dict). 없거나 깨지면 None
  날짜(값)                                 평가기준일을 날짜로(YYYY-MM-DD · YYYYMMDD · 날짜시각 꼴 · date 객체). 못 읽으면 None
  창끝상한(평가기준일, 판바꿈달=None)       기준일에 이미 나와 있었을 사업보고서의 마지막 사업연도(판바꿈 달 이후면 해 - 1, 아니면 해 - 2. 달은 표 「판바꿈」)
  고르기(표, 평가기준일)                   (사업연도 상한, 그 판) · 맞는 판이 없으면 (None, None)
  성장줄(판, 창, 규모, 최소)               매출성장분위 한 줄. 같은 규모가 최소 관측 미만이면 전체. 둘 다 모자라면 None
  순위상관(판, 지평, 집단="전체", 종류="그해")   (값, 관측수). 종류 「그해」 = h년 뒤 한 해 증가율 · 「연평균」 = h년 연평균
  이익률줄(판, 집단)                       영업이익률5년분위 한 줄
  수렴줄(판, 집단)                         영업이익률수렴 한 줄
  규모찾기(가정)                           (규모 이름, 원화 매출, 회계연도). 엔진 기준 시나리오 마지막 실적 해 매출 × 메타.환산배율

읽기만 한다. 값을 정하지 않는다. 표준 라이브러리만 쓴다.
"""
from __future__ import annotations

import datetime
import io
import json
import os
import re

여기 = os.path.dirname(os.path.abspath(__file__))
기본경로 = os.path.join(여기, "기저율표_KR.json")


def 표읽기(경로=None):
    p = 경로 or 기본경로
    try:
        t = json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return t if isinstance(t, dict) and isinstance(t.get("창끝상한"), dict) else None


기본판바꿈달 = 5            # 표에 「판바꿈.달」 이 없을 때. 까닭은 협업/패널/분위표설정.json 「_판바꿈_달」(접수일 분포)


def 날짜(값):
    """평가기준일을 날짜로. 받는 꼴: date · datetime 객체, 「YYYY-MM-DD」, 「YYYYMMDD」, 「YYYY-MM-DDTHH:MM:SS」(뒤 시각은 버림).
    그 밖의 꼴(「2023-4-1」 처럼 자릿수가 다른 것)과 없는 날짜는 None. 달을 글자 자리로 짐작하지 않는다."""
    if isinstance(값, datetime.datetime):
        return 값.date()
    if isinstance(값, datetime.date):
        return 값
    s = ("%s" % (값 or "")).strip()
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})(?:[T ].*)?$", s) or re.match(r"^(\d{4})(\d{2})(\d{2})$", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def 창끝상한(평가기준일, 판바꿈달=None):
    """기준일에 이미 나와 있었을 사업보고서의 마지막 사업연도. 기준일 달이 판바꿈달(기본 5) 이상이면 해 - 1, 아니면 해 - 2. 날짜를 못 읽으면 None."""
    d = 날짜(평가기준일)
    if d is None:
        return None
    return d.year - 1 if d.month >= int(판바꿈달 or 기본판바꿈달) else d.year - 2


def 고르기(표, 평가기준일):
    if not 표:
        return None, None
    c = 창끝상한(평가기준일, (표.get("판바꿈") or {}).get("달"))
    if c is None:
        return None, None
    후 = sorted(int(k) for k in 표["창끝상한"] if k.isdigit() and int(k) <= c)
    if not 후:
        return None, None
    return 후[-1], 표["창끝상한"][str(후[-1])]


def 성장줄(판, 창, 규모=None, 최소=30):
    줄들 = [r for r in (판 or {}).get("매출성장분위") or [] if r.get("창(년)") == int(창)]
    for 이름 in (("같은 규모(%s)" % 규모) if 규모 else None, "전체"):
        if not 이름:
            continue
        r = next((r for r in 줄들 if r.get("집단") == 이름), None)
        if r and (r.get("관측수") or 0) >= 최소 and r.get("q50") is not None:
            return r
    return None


def 순위상관(판, 지평, 집단="전체", 종류="그해"):
    d = (((판 or {}).get("매출성장순위상관") or {}).get(집단) or {}).get(str(int(지평))) or {}
    return d.get(종류), d.get("관측수")


def 이익률줄(판, 집단="전체"):
    return next((r for r in (판 or {}).get("영업이익률5년분위") or [] if r.get("집단") == 집단), None)


def 수렴줄(판, 집단="전체"):
    return next((r for r in (판 or {}).get("영업이익률수렴") or [] if r.get("집단") == 집단), None)


def 규모찾기(가정, 표=None):
    """(규모 이름, 원화 매출, 회계연도). 못 세면 (None, None, None)."""
    try:
        import 기저율 as 기                                   # noqa: PLC0415
        길, _오 = 기.경로(가정, ("기준",))
        경 = 길.get("기준") or {}
        y = 경.get("마지막실적해")
        if y is None:
            return None, None, None
        배 = 기._수((가정.get("메타") or {}).get("환산배율")) or 1.0
        원 = 경["해"][y]["매출"] * 배
    except Exception:                                         # noqa: BLE001
        return None, None, None
    구 = ((표 or 표읽기() or {}).get("규모구간")) or {}
    경계, 이름 = 구.get("경계_원") or [], 구.get("이름") or []
    if not 이름 or 원 is None:
        return None, 원, y
    for b, n in zip(경계, 이름):
        if 원 < b:
            return n, 원, y
    return 이름[-1], 원, y
