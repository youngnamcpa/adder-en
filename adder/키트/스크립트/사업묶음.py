# -*- coding: utf-8 -*-
"""사업묶음: `원형.json` 의 `_사업모형묶음` 을 읽는 작은 도구(2026-12-03 에스원 9차 결함 5).

A3 유형(동인원천.py 유형.판정)을 사업모형 묶음(제조 · 서비스)으로 묶고, 서비스 하위 유형을 재무 지문(자산 집약도 · 원가 구성)으로 고르고,
C1 후보의 묶음을 생산 모형과 주요 제품 표의 매출유형 칸으로 가른다. 회사 · 업종 이름은 없다. 문턱은 모두 `원형.json` 에 판단값으로 있다.
읽는 곳: 동인원천.py(유형고르기) · 투자능력.py(능력 판정) · 주요제품확인.py(접점 판정 · 묶음 재료 없음 내림).
설정을 못 읽으면 빈 설정을 돌려준다(읽는 쪽은 종전 동작으로 돈다).
"""
from __future__ import annotations

import io
import json
import os
import re

여기 = os.path.dirname(os.path.abspath(__file__))
경로 = os.path.join(여기, "원형.json")
_설 = None


def 설정():
    """`_사업모형묶음` dict. 없거나 못 읽으면 {}."""
    global _설
    if _설 is None:
        try:
            _설 = (json.load(io.open(경로, encoding="utf-8")) or {}).get("_사업모형묶음") or {}
        except (OSError, ValueError):
            _설 = {}
    return _설


def _값(키, 기본=None):
    v = 설정().get(키)
    if isinstance(v, dict) and "값" in v:
        return v["값"]
    return 기본 if v is None else v


def 묶음표():
    """{묶음 이름: {유형[], 능력단위, …}}."""
    return 설정().get("묶음") or {}


def 능력값(이름, 기본):
    """`능력.값` 의 한 칸(능력지표 · 능력유형 · 자산경량유형 · 제조유형). 없으면 기본."""
    v = (_값("능력", {}) or {}).get(이름)
    if v is None:
        return 기본
    return dict(v) if isinstance(기본, dict) else tuple(v)


def 능력없는유형():
    """능력단위가 null 인 묶음의 유형들(서비스 묶음): tuple."""
    return tuple(t for m in 묶음표().values() if isinstance(m, dict) and "능력단위" in m and m.get("능력단위") is None
                 for t in (m.get("유형") or []))


def 유형묶음(유형들):
    """A3 유형 목록 에서 (묶음 이름 | "혼합" | None, {유형: 묶음}). 묶음에 없는 유형은 세지 않는다. 묶음에 든 유형이 하나도 없으면 None."""
    표 = {t: n for n, m in 묶음표().items() if isinstance(m, dict) for t in (m.get("유형") or [])}
    짝 = {t: 표[t] for t in (유형들 or []) if t in 표}
    이름 = set(짝.values())
    if not 이름:
        return None, 짝
    return (이름.pop() if len(이름) == 1 else "혼합"), 짝


def CAPEX동인후보(묶음):
    return list((묶음표().get(묶음) or {}).get("CAPEX동인후보") or [])


def 지문유형들():
    """재무 지문만으로 서는 유형 이름(`서비스유형` 목록): tuple. 사업의 내용 낱말 유형표(동인원천.py 유형낱말) 밖이라 사업지표 기대표가 없다.
    2026-12-03 11차 제일기획 3: 광고 대행사가 외주 비중으로 「시설관리 서비스」 가 됐는데 경보가 없었다. 읽는 쪽이 이 목록으로 경보를 세운다."""
    return tuple(x.get("유형") for x in (_값("서비스유형", []) or []) if isinstance(x, dict) and x.get("유형"))


def 서비스유형고르기(재무, 신호=None):
    """재무 지문 {유형자산÷매출, 재고÷매출, 인건비÷총비용, 외주÷총비용, 상각÷총비용} · A3 신호 에서 ([유형], [근거 글]).
    앞 조건(`서비스공통`)을 못 채우면 빈 목록. 조건 재료가 하나라도 없으면 그 유형은 보지 않는다."""
    공 = _값("서비스공통", {}) or {}
    목록 = _값("서비스유형", []) or []
    if not 목록:
        return [], []
    신 = 신호 or {}
    재고 = 재무.get("재고÷매출")
    if 재고 is None or 재고 >= (공.get("재고÷매출상한") if 공.get("재고÷매출상한") is not None else 0.05):
        return [], []
    if 공.get("생산능력표") == "없음" and 신.get("생산능력표있음"):
        return [], []
    if 공.get("가동률") == "없음" and 신.get("가동률있음"):
        return [], []
    판, 근 = [], []
    for x in 목록:
        조 = x.get("조건") or {}
        if not 조:
            continue
        맞음 = True
        for 키, 범 in 조.items():
            v = 재무.get(키)
            if v is None or not (범[0] <= v <= 범[1]):
                맞음 = False
                break
        if 맞음:
            판.append(x["유형"])
            근.append("%s: 재무 지문 %s(원형.json `_사업모형묶음.서비스유형` · 판단값 · 사람 확인)" % (
                x["유형"], " · ".join("%s %.2f ∈ [%.2f, %.2f]" % (k, 재무[k], 범[0], 범[1]) for k, 범 in 조.items())))
    return 판, 근


def 후보묶음(생산모형=None, 제품표=None):
    """C1 후보 에서 {"묶음": 제조 | 서비스 | 미확인, "근거", "제품몫", "용역몫", "능력표"}. 제품표 줄의 「유형글」(매출유형 칸) · 「몫」 을 읽는다."""
    잣 = _값("후보묶음", {}) or {}
    낱 = _값("매출유형낱말", {}) or {}
    모 = 생산모형 or {}
    능 = 모.get("능력표")
    능 = int(능) if isinstance(능, (int, float)) else None
    제꼴 = re.compile(낱.get("제품") or r"제품|상품")
    용꼴 = re.compile(낱.get("용역") or r"용역|서비스")
    제몫 = 용몫 = 0.0
    for r in 제품표 or []:
        if not isinstance(r, dict) or r.get("제외"):
            continue
        글 = "%s" % (r.get("유형글") or "")
        m = r.get("몫") or 0.0
        제, 용 = bool(제꼴.search(글)), bool(용꼴.search(글))
        if 제 and not 용:
            제몫 += m
        elif 용 and not 제:
            용몫 += m
    제 = 잣.get("제조") or {}
    서 = 잣.get("서비스") or {}
    if 모.get("모형") in (제.get("생산모형") or []):
        return {"묶음": "제조", "근거": "생산모형 %s(%s)" % (모.get("모형"), (모.get("근거") or "")[:60]), "제품몫": round(제몫, 4), "용역몫": round(용몫, 4), "능력표": 능}
    if 능 is not None and 능 >= (제.get("능력표최소") or 1) and 제몫 >= (제.get("제품몫최소") or 0.5):
        return {"묶음": "제조", "근거": "생산능력 · 가동률 표 %d · 매출유형 제품 · 상품 몫 %.0f%%" % (능, 제몫 * 100),
                "제품몫": round(제몫, 4), "용역몫": round(용몫, 4), "능력표": 능}
    if 용몫 >= (서.get("용역몫최소") or 0.5) and (능 or 0) <= (서.get("능력표최대") or 0) and 모.get("모형") != "설비":
        return {"묶음": "서비스", "근거": "매출유형 용역 · 서비스 몫 %.0f%% · 생산능력 표 %d" % (용몫 * 100, 능 or 0),
                "제품몫": round(제몫, 4), "용역몫": round(용몫, 4), "능력표": 능}
    return {"묶음": "미확인", "근거": "생산모형 %s · 능력표 %s · 제품 몫 %.0f%% · 용역 몫 %.0f%%: 묶음을 가르지 못함" % (
        모.get("모형") or "없음", "%d" % 능 if 능 is not None else "없음", 제몫 * 100, 용몫 * 100), "제품몫": round(제몫, 4), "용역몫": round(용몫, 4), "능력표": 능}


def 재료없음내림(대상, 후묶):
    """2026-12-03 에스원 10차 8번. 대상 묶음(제조 · 서비스)을 아는데 후보 묶음이 「미확인」 일 때 「유」 를 내릴지. 내리면 까닭 글, 두면 None.
    잣대는 원형.json `_사업모형묶음.묶음재료없음`(판단값). 매출유형 몫이 대상 쪽 문턱을 넘으면(같은쪽몫이면_둠) 어긋나는 재료가 없어 둔다."""
    규 = _값("묶음재료없음", {}) or {}
    if not 규.get("내림") or 대상 not in ("제조", "서비스") or (후묶 or {}).get("묶음") != "미확인":
        return None
    잣 = _값("후보묶음", {}) or {}
    if 규.get("같은쪽몫이면_둠"):
        if 대상 == "제조" and (후묶.get("제품몫") or 0) >= ((잣.get("제조") or {}).get("제품몫최소") or 0.5):
            return None
        if 대상 == "서비스" and (후묶.get("용역몫") or 0) >= ((잣.get("서비스") or {}).get("용역몫최소") or 0.5):
            return None
    return "묶음 재료 없음(대상 %s · 후보 %s)" % (대상, 후묶.get("근거") or "미확인")


def 대상묶음읽기(폴더):
    """회차 폴더의 `_raw/동인원천.json`(A3) 유형.판정 에서 (묶음 | 혼합 | None, 출처 글). 없거나 판정 보류면 `_raw/투자능력.json` 유형.판정(F 손 판정)."""
    for 이름 in ("동인원천.json", "투자능력.json"):
        p = os.path.join(폴더, "_raw", 이름)
        if not os.path.exists(p):
            continue
        try:
            유 = (json.load(io.open(p, encoding="utf-8")) or {}).get("유형") or {}
        except (OSError, ValueError):
            continue
        판 = 유.get("판정") if isinstance(유, dict) else 유
        묶, _짝 = 유형묶음(판 if isinstance(판, list) else [])
        if 묶:
            return 묶, "_raw/%s 유형.판정 %s" % (이름, " · ".join(판))
    return None, ""
