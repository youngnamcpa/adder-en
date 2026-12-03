# -*- coding: utf-8 -*-
"""시나리오귀속. 시나리오 보간, 홀로 귀속, 지렛대, 손잡이 이름.

자체검사(64번 귀속 단조 검사), 결합민감도, 장부 키 「가:홀로」 「가:격자」 「가:지난」 이 함께 쓰는 함수를 모았다.
장부 모듈과 서로 부른다.

  보간과 홀로    시나리오보간, 홀로가정, 홀로키, 열갈리나
  딸린행         축딸린, 딸림뺀
  귀속 잣대      귀속문턱, 움직임, _변동, 절가정
  지렛대         지렛대셈, 지렛대독립, 대안후보, 표3손잡이
  손잡이 이름    손잡이본편이름, 지렛대이름, 가정말, 이름묶기, 이름다듬기
  그 밖          반대논거들, 격자값, 지난값

숫자 표기와 장부 키 풀이는 `장부.py` 에 있다.
"""
from __future__ import annotations

import copy
import importlib
import io
import json
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

import 장부  # noqa: E402  (서로 부른다. 맨 위에서는 이름만 묶고 함수 안에서 쓴다)


# ======================================================================
# 옮겨 온 것
# ======================================================================

시나리오들 = ("비관", "기준", "낙관")


def _n(x):
    try:
        if x is None or isinstance(x, bool):
            return None
        return float(x)
    except (TypeError, ValueError):
        return None


def _글(x):
    return ("%s" % x).strip() if isinstance(x, str) else ""


def 가정말(맥, 번):
    if 번 == "WACC":
        return "WACC"
    return 이름다듬기(장부.가정이름(번, 맥.구) or "가정 %s" % 번)


def 이름묶기(맥, 이름들):
    """「DRAM 판매단가 누적 변동률 · NAND 판매단가 누적 변동률」 → 「DRAM · NAND 판매단가 누적 변동률」 — 매출 구분 이름만 다른 가정을 묶는다."""
    구분들 = sorted({("%s" % (x.get("이름") or "")).strip() for x in (맥.구.get("매출구분") or [])} - {""}, key=len, reverse=True)
    묶음, 차례 = {}, []
    for 이름 in dict.fromkeys(이름들):
        앞 = next((g for g in 구분들 if 이름.startswith(g + " ")), None)
        열쇠 = 이름[len(앞) + 1:] if 앞 else ("", 이름)
        if 열쇠 not in 묶음:
            묶음[열쇠] = []
            차례.append(열쇠)
        if 앞:
            묶음[열쇠].append(앞)
    낸 = [("%s %s" % (" · ".join(묶음[k]), k)) if isinstance(k, str) else k[1] for k in 차례]
    return (", " if any(" · " in x for x in 낸) else " · ").join(낸)


def 이름다듬기(이름):
    """본문에서 부르는 가정 이름 — 기호 괄호(「영구성장률 (g)」)를 걷는다(제안 1절 — 기호는 표 머리 · 워크북에만)."""
    import 용어                                                # noqa: PLC0415
    for 기 in 용어.기호괄호():
        이름 = 이름.replace(" (%s)" % 기, "").replace("(%s)" % 기, "")
    return 이름


_보간끝 = {"비관": -1.0, "기준": 0.0, "낙관": 1.0}


def _연도꼴(*vs):
    return all(_n(v) is not None and float(_n(v)).is_integer() and 1900 <= _n(v) <= 2200 for v in vs)


영구시점번호 = ("212", "213", "219")        # 한 값 가정 가운데 영구기간에만 닿는 칸(영구성장률 · Normalization 영업이익률 · 영구기간 ROIC) — 열 거르개 「영구」 에 든다


def _영구열ID():
    try:
        return importlib.import_module("기간축").영구ID
    except Exception:                                        # noqa: BLE001
        return "TV"


def 시나리오보간(가정, 번들, t, 바탕=None, 열=None):
    """번들(가정 · 시점가정 번호)의 기준 시나리오 값을 t 만큼 옮긴 사본 — t = −1 이면 비관 값, +1 이면 낙관 값(그 시나리오의 칸 그대로), 0 이면 기준,
    그 사이 · 바깥은 열마다 선형(연도 칸은 정수로 반올림). 바탕(이미 다른 손잡이를 옮긴 가정)을 주면 그 위에 쓴다. 세 시나리오 값은 원래 가정에서 읽는다.
    세 값 가운데 하나라도 비면 그 칸은 그대로 둔다. 장부 키 「가:홀로」 · 결합 민감도 · 민감도 격자가 같은 함수로 옮긴다(엔진 산식은 그대로 — 기준 칸만 바꾼다).
    v27(R5 P1) — 열 거르개: 열 = None · 「전부」 면 모든 칸, 「예측」 이면 열별 가정의 영구기간 열 밖의 칸만, 「영구」 면 영구기간 열만 옮긴다.
    한 값 가정(시점가정)은 「전부」 에서만 옮기고, 영구기간에만 닿는 칸(`영구시점번호`)은 「영구」 에서도 옮긴다(「예측」 에서는 기준 그대로)."""
    a = copy.deepcopy(바탕 if 바탕 is not None else 가정)
    끝 = {1.0: "낙관", -1.0: "비관"}.get(float(t))
    열 = None if 열 in (None, "", "전부") else 열
    if 열 not in (None, "예측", "영구"):
        raise ValueError("열 거르개는 전부 · 예측 · 영구 가운데 하나입니다: %s" % 열)
    영 = _영구열ID()

    def 든다(c):
        return 열 is None or ((c == 영) if 열 == "영구" else (c != 영))

    def 새(b, lo, hi):
        v = b + t * ((hi - b) if t >= 0 else (b - lo))
        return int(round(v)) if _연도꼴(b, lo, hi) else v
    for 번 in ("%s" % x for x in 번들):
        원벌 = (가정.get("가정") or {}).get(번)
        if isinstance(원벌, dict) and "공통" not in 원벌 and isinstance(원벌.get("기준"), dict):
            벌 = (a.get("가정") or {}).get(번)
            if not isinstance(벌, dict):
                continue
            if 끝 and isinstance(원벌.get(끝), dict):
                if 열 is None:
                    벌["기준"] = copy.deepcopy(원벌[끝])
                elif isinstance(벌.get("기준"), dict):
                    for c, v in 원벌[끝].items():
                        if 든다(c):
                            벌["기준"][c] = copy.deepcopy(v)
                continue
            if not isinstance(벌.get("기준"), dict):
                continue
            for c, b in 원벌["기준"].items():
                if not 든다(c):
                    continue
                lo, hi = (원벌.get("비관") or {}).get(c), (원벌.get("낙관") or {}).get(c)
                if all(_n(v) is not None for v in (b, lo, hi)):
                    벌["기준"][c] = 새(_n(b), _n(lo), _n(hi))
            continue
        원시 = (가정.get("시점가정") or {}).get(번)
        if isinstance(원시, dict) and "공통" not in 원시 and isinstance((a.get("시점가정") or {}).get(번), dict):
            if 열 == "예측" or (열 == "영구" and 번 not in 영구시점번호):
                continue
            if 끝 and 끝 in 원시:
                a["시점가정"][번]["기준"] = copy.deepcopy(원시[끝])
                continue
            b, lo, hi = 원시.get("기준"), 원시.get("비관"), 원시.get("낙관")
            if all(_n(v) is not None for v in (b, lo, hi)):
                a["시점가정"][번]["기준"] = 새(_n(b), _n(lo), _n(hi))
    return a


def 홀로가정(가정, 번들, 시, 열=None):
    """번들만 시나리오 시 의 값으로 둔 기준 가정(다른 가정은 기준 그대로) — 장부 키 「가:홀로:<시>:<번+번>」.
    열(v27) — 「예측」 · 「영구」 면 그 열만 옮긴다(장부 키 「가:홀로열:<시>:<예측 | 영구>:<번+번>」)."""
    return 시나리오보간(가정, 번들, _보간끝[시], 열=열)


def _번차례(번들):
    return sorted(("%s" % b for b in 번들), key=lambda x: (len(x), x))


def 홀로키(시, 번들):
    return "가:홀로:%s:%s" % (시, "+".join(_번차례(번들)))


def 열갈리나(가정, 번들):
    """번들 가운데 예측 · 영구로 가를 수 있는 가정(열별 가정 · 영구기간에만 닿는 한 값 가정)이 있나 — 없으면 「예측만 · 영구만」 셈을 싣지 않는다."""
    for 번 in ("%s" % b for b in 번들):
        벌 = (가정.get("가정") or {}).get(번)
        if isinstance(벌, dict) and "공통" not in 벌 and isinstance(벌.get("기준"), dict):
            return True
        if 번 in 영구시점번호 and 번 in (가정.get("시점가정") or {}):
            return True
    return False


def _선언번호(이야, 키):
    return {("%s" % x).replace("A-", "").strip() for x in (이야.get(키) or []) if ("%s" % x).replace("A-", "").strip()}


def 축딸린(가정):
    """→ (축 번호 합집합, 딸린 번호 합집합) — 비관 · 낙관 시나리오 이야기의 driver · 딸린행(어느 쪽이든 driver 인 번호는 딸린에서 뺀다)."""
    이야 = 가정.get("시나리오이야기") if isinstance(가정.get("시나리오이야기"), dict) else {}
    축, 딸 = set(), set()
    for 시 in ("비관", "낙관"):
        x = 이야.get(시) if isinstance(이야.get(시), dict) else {}
        축 |= _선언번호(x, "driver")
        딸 |= _선언번호(x, "딸린행")
    return 축, 딸 - 축


def 딸림뺀(가정, 번들):
    """v27(R5 P4) — 홀로 귀속을 셀 번들 → (남은 번호, 뺀 딸린 번호). 번들에 축(driver)이 들면 같은 묶음의 딸린행도 함께 옮긴다(축 + 딸린 — 그대로),
    축이 없으면 딸린행 번호를 뺀다(그 줄만 따로 옮기면 「다른 가정은 기준 그대로」 가 성립하지 않는다). 차례는 그대로."""
    축, 딸 = 축딸린(가정)
    번 = ["%s" % b for b in 번들]
    if set(번) & 축:
        return 번, []
    return [b for b in 번 if b not in 딸], [b for b in 번 if b in 딸]


def 귀속문턱(가정=None):
    """레터 v27 P2 · P5 · P9 — 귀속 상대 문턱(기준 주당가치 대비 몫 · 정합설정 「귀속.상대문턱」 · 기본 0.001)."""
    return 장부.귀속설정()["상대문턱"]


def 움직임(v, 기, 문=None):
    """기준 기 대비 v 의 쪽 → −1 · 0 · +1(상대 문턱 `귀속문턱` 안이면 0)."""
    v, 기 = _n(v), _n(기)
    if v is None or 기 is None:
        return 0
    문 = 귀속문턱() if 문 is None else 문
    if abs(v - 기) <= 문 * max(abs(기), 1e-12):
        return 0
    return 1 if v > 기 else -1


def _변동(가정, 번):
    return ("%s" % 번).isdigit() and 장부._변동(가정, "%s" % 번)


def _지렛대설정():
    try:
        return (장부.정합설정().get("지렛대")) or {}
    except Exception:                                        # noqa: BLE001
        return {}


_대안이름 = {"βU": "Unlevered Beta 산정 방법", "WACC": "WACC 산정 방법", "영구": "영구기간 자본비용"}     # 1.1.19 — 「사양」 은 도구 안의 말(결론 표 · 본문에 섰다)


def 대안후보(가정, 원=None):
    """1.1.7 — 할인율 대안 사양을 지렛대 후보로(같은 잣대 — 그 사양만 바꾸고 다른 가정은 기준 그대로 둔 주당가치의 폭). → [{"묶음", "꼴", "키들", "대상"}].
      자본비용 대안(가정 「자본비용」 · 없으면 레터부록 — 부록 B 와 같은 읽기): βU 로 댄 대안은 「대안β:<βU>:주당」 · WACC 로 댄 대안은 「대안:<예측>:<영구>」
      영구기간 자본비용 판(`_raw/안정성장.json` 「영구베타.판」 — 업종 성숙 평균 · Levered Beta 1.0 · 수렴 없음): 「파일:안정성장:영구베타:판:i:주당」
    키들의 첫째는 채택(기준 시나리오 주당가치)이다 — 폭은 채택과 대안 가운데 가장 낮은 값 ~ 가장 높은 값. 설정 「지렛대.대안사양」 이 거짓이면 빈 목록."""
    if not _지렛대설정().get("대안사양", True):
        return []
    import 자본비용옮기기 as _자본                               # noqa: PLC0415
    기 = "R:기준:2.DCF:68"
    낸 = []
    try:
        입, _출, _알 = _자본.읽기(가정, (원 or {}).get("부록"))
    except Exception:                                        # noqa: BLE001
        입 = None
    점 = []
    for x in ((입 or {}).get("대안") or []) if isinstance(입, dict) else []:
        if not isinstance(x, dict):
            continue
        if _n(x.get("βU")) is not None and _n(x.get("예측기간WACC")) is None:
            점.append(("대안β:%r:주당" % _n(x["βU"]), "βU"))
        elif _n(x.get("예측기간WACC")) is not None:
            예, 영 = _n(x["예측기간WACC"]), _n(x.get("영구기간WACC"))
            점.append(("대안:%r:%r" % (예, 예 if 영 is None else 영), "WACC"))
    if 점:
        낸.append({"묶음": "할인율 대안 사양", "꼴": "βU" if all(f == "βU" for _k, f in 점) else "WACC",
                  "키들": [기] + list(dict.fromkeys(k for k, _f in 점)), "대상": ["WACC.예측기간", "WACC.영구기간"]})
    판 = (((((원 or {}).get("파일") or {}).get("안정성장") or {}).get("영구베타") or {}).get("판")) or []
    키 = ["파일:안정성장:영구베타:판:%d:주당" % i for i, x in enumerate(판) if isinstance(x, dict) and _n(x.get("주당")) is not None]
    if 키:
        낸.append({"묶음": "영구기간 자본비용", "꼴": "영구", "키들": [기] + 키, "대상": ["WACC.영구기간"]})
    return 낸


def 지렛대셈(가정, 구, 민, 값, 원=None):
    """「값을 가장 크게 가르는 가정」 → {"대상", "번호들", "원천"(선언 · 후보), "잣대"(시나리오 · 범위 · 대안 · 관행 · None), "하키", "상키", "폭", "가장큼",
    "표3"(민감도 표 Ⅲ 의 줄 · 없으면 None), "후보"(근거 범위 후보 — 폭 큰 차례), "선언"(1.1.7 — 선언보다 넓은 후보가 이겼을 때 그 선언)} 또는 None.
    값 = 장부 키 → 값(결합 민감도는 `장부.키풀기(키, 원)`). 원 = 부록 입력 · 재료 파일(대안 사양 후보 — `대안후보`).
    장부에 적지 않는다 — 글은 `지렛대문장` 이 적는다. 이름은 `지렛대(맥)`.
    1.1.7 — 대안 사양(자본비용 대안 · 영구기간 자본비용 판)을 같은 잣대(「대안」 — 채택과 대안 가운데 가장 낮은 · 높은 주당가치의 폭)로 후보에 넣고,
    선언한 지렛대보다 폭이 큰 근거 범위 후보(선언과 겹치지 않는)가 있으면 폭 1위를 고른다(설정 「지렛대.선언보다넓으면」 = 1위 · 「선언」 이면 종전)."""
    기 = _n(값("R:기준:2.DCF:68"))
    후보 = []
    for c in 대안후보(가정, 원):
        점 = []
        for k in c["키들"]:
            try:
                v = _n(값(k))
            except Exception:                                # noqa: BLE001
                v = None
            if v is not None:
                점.append((v, k))
        if 기 and len(점) >= 2 and max(점)[0] > min(점)[0]:
            후보.append({"잣대": "대안", "묶음": c["묶음"], "번호들": ["WACC"], "대상": list(c["대상"]), "하키": min(점)[1], "상키": max(점)[1],
                       "폭": (max(점)[0] - min(점)[0]) / abs(기), "표3": None, "대안꼴": c["꼴"]})
    for 묶, 번들 in 장부.폭포묶음(가정, 구):
        번들, _뺀 = 딸림뺀(가정, 번들)                          # v27(R5 P4) — 축이 물고 가는 딸린행은 홀로 옮긴 폭을 후보에 넣지 않는다(축이 든 묶음은 그대로)
        if not 번들:
            continue
        하키, 상키 = 홀로키("비관", 번들), 홀로키("낙관", 번들)
        lo, hi = _n(값(하키)), _n(값(상키))
        if 기 and lo is not None and hi is not None:
            후보.append({"잣대": "시나리오", "묶음": 묶, "번호들": ["%s" % b for b in 번들], "대상": ["%s" % b for b in 번들], "하키": 하키, "상키": 상키,
                       "폭": abs(hi - lo) / abs(기), "표3": None})
    for i, r in enumerate((민 or {}).get("표3") or []):
        lo, hi = _n(r.get("하")), _n(r.get("상"))
        if not 기 or lo is None or hi is None:
            continue
        대 = ["%s" % x for x in r.get("대상") or []]
        번 = [d for d in 대 if d.isdigit()] or (["WACC"] if 대 and all(d.startswith("WACC") for d in 대) else [])
        후보.append({"잣대": "범위" if r.get("범위") else "관행", "묶음": r.get("이름"), "번호들": 번, "대상": 대, "하키": "민:표3:%d:하" % i,
                   "상키": "민:표3:%d:상" % i, "폭": abs(hi - lo) / abs(기), "표3": i})
    근 = sorted([c for c in 후보 if c["잣대"] in ("시나리오", "범위", "대안")], key=lambda c: -c["폭"])
    관 = sorted([c for c in 후보 if c["잣대"] == "관행"], key=lambda c: -c["폭"])
    N_ = 가정.get("Narrative") if isinstance(가정.get("Narrative"), dict) else {}
    틀 = N_.get("틀림") if isinstance(N_.get("틀림"), dict) else {}
    선 = list(dict.fromkeys("%s" % x for x in (틀.get("가정") or []) if "%s" % x))
    고른 = None
    if 선:
        if any(s.startswith("WACC") for s in 선):
            c = next((c for c in 근 + 관 if c["대상"] and all(d.startswith("WACC") for d in c["대상"])), None)
            고른 = dict(c, 번호들=["WACC"]) if c else {"잣대": None, "번호들": ["WACC"], "대상": ["WACC"], "하키": None, "상키": None, "폭": None, "표3": None}
        else:
            갈 = [s for s in 선 if _변동(가정, s)]
            if 갈:
                하키, 상키 = 홀로키("비관", 갈), 홀로키("낙관", 갈)
                lo, hi = _n(값(하키)), _n(값(상키))
                고른 = {"잣대": "시나리오", "번호들": 선, "대상": 선, "하키": 하키, "상키": 상키, "표3": None,
                       "폭": (abs(hi - lo) / abs(기)) if (기 and lo is not None and hi is not None) else None}
            else:
                c = next((c for c in 근 + 관 if set(c["번호들"]) & set(선)), None)
                고른 = dict(c, 번호들=선) if c else {"잣대": None, "번호들": 선, "대상": 선, "하키": None, "상키": None, "폭": None, "표3": None}
        고른["원천"] = "선언"
        일위 = (_지렛대설정().get("선언보다넓으면") or "1위") == "1위"
        선판 = None
        if 일위 and 고른.get("폭") is not None and 고른.get("잣대") == "시나리오":
            # v27 — 선언한 가정을 품은 더 넓은 시나리오 묶음(같은 뜻의 가정을 매출 구분마다 묶은 것)이 더 넓으면 그 묶음이 지렛대다(선언은 그 일부).
            #   종전에는 「선언과 겹친다」 고 그 묶음을 빼고 선언과 무관한 다음 후보가 지렛대가 됐다
            갈번 = {"%s" % s for s in 선 if _변동(가정, s)}
            품 = [c for c in 근 if c["잣대"] == "시나리오" and 갈번 <= set(c["번호들"]) and set(c["번호들"]) - 갈번]
            if 품 and 품[0]["폭"] > 고른["폭"] + 1e-12:
                선판 = {k: 고른.get(k) for k in ("잣대", "번호들", "대상", "하키", "상키", "폭", "표3")}
                고른 = dict(품[0], 원천="후보", 선언=선판, 품음=True)
        넓 = [c for c in 근 if not (set(c["번호들"]) & set(고른["번호들"]))]       # 선언(또는 선언을 품은 묶음)과 무관한 다른 가정만 견준다
        if 일위 and 고른.get("폭") is not None and 넓 and 넓[0]["폭"] > 고른["폭"] + 1e-12:
            선판 = 선판 or {k: 고른.get(k) for k in ("잣대", "번호들", "대상", "하키", "상키", "폭", "표3")}
            고른 = dict(넓[0], 원천="후보", 선언=선판)              # 1.1.7 — 같은 잣대로 선언보다 넓은 후보(폭 1위)가 첫 장의 지렛대
    elif 근 or 관:
        고른 = dict((근 or 관)[0], 원천="후보")
    if not 고른:
        return None
    남 = [c for c in 근 if not (set(c["번호들"]) & set(고른["번호들"]))]
    고른["가장큼"] = bool(고른.get("폭") is not None and 고른.get("잣대") in ("시나리오", "범위", "대안") and 남
                     and all(고른["폭"] >= c["폭"] - 1e-12 for c in 남))
    고른["후보"] = [{k: c.get(k) for k in ("잣대", "묶음", "번호들", "대상", "하키", "상키", "폭", "표3", "대안꼴")} for c in 근]
    return 고른


def 표3손잡이(가정):
    """엔진 민감도 표 Ⅲ(손잡이 줄만 — 격자는 셈하지 않는다)을 `표다섯` 의 표3 꼴로 — 맥 없이 지렛대를 셈할 때(결합 민감도 · 민감도 격자)."""
    import importlib                                          # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    return [{"이름": r["이름"], "폭": r["폭"], "방식": r["손잡이"].get("방식", "가산"), "대상": r["손잡이"]["대상"], "하값": r.get("하값"),
             "기준값": r["기준값"], "상값": r.get("상값"), "하": r.get("하"), "기준": r["기준"], "상": r.get("상"), "범위": r.get("범위")}
            for r in M.민감도(가정, "기준")]


def 지렛대독립(가정, 가정경로=None):
    """맥 없이 지렛대를 셈한다 — 결합 민감도가 같은 가정을 손잡이로 넣는다.
    선언(Narrative.틀림.가정)이 시나리오가 가른 가정이고 설정이 종전(「선언」)이면 민감도 표 Ⅲ 을 셈하지 않는다(1.1.7 기본 「1위」 는 선언보다 넓은
    범위 손잡이가 있는지 보아야 하므로 늘 셈한다). 가정경로를 주면 곁의 `_raw/안정성장.json`(영구기간 자본비용 판 — 대안 후보)을 읽는다.
    → 지렛대 dict(+ 이름 · 이름들) 또는 None."""
    import importlib                                          # noqa: PLC0415
    import types                                              # noqa: PLC0415
    _오, _경, 구, _축 = importlib.import_module("엔진.스키마").검증전부(가정)
    파일 = {}
    q = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "안정성장.json") if 가정경로 else None
    if q and os.path.isfile(q):
        try:
            파일["안정성장"] = json.load(io.open(q, encoding="utf-8"))
        except (OSError, ValueError):
            pass
    원 = 장부.원천만들기(가정, 표다섯=False, 파일=파일)
    원["민"] = {"표3": []}
    d = 지렛대셈(가정, 구, 원["민"], lambda k: 장부.키풀기(k, 원), 원=원)
    종전 = (_지렛대설정().get("선언보다넓으면") or "1위") != "1위"
    if not (종전 and d and d.get("원천") == "선언" and d.get("잣대") == "시나리오"):
        원["민"] = {"표3": 표3손잡이(가정)}
        원.pop("_가성", None)
        d = 지렛대셈(가정, 구, 원["민"], lambda k: 장부.키풀기(k, 원), 원=원)
    if d:
        맥 = types.SimpleNamespace(구=구, 가정=가정, 민=원["민"])
        d["이름"] = 지렛대이름(맥, d)
        d["이름들"] = list(dict.fromkeys([d["이름"]] + [가정말(맥, b) for b in d["번호들"] if b != "WACC" and b.isdigit()]))
    return d


_엔진손잡이말 = {"영구ROIC": "영구기간 ROIC", "매출성장": "예측기간 매출 증가율", "목표마진": "예측 끝 영업이익률", "영구이익률가감": "영구기간 영업이익률",
             "비영업할인": "비영업자산 할인율"}


def 손잡이본편이름(구, 대상, 바탕=None):
    """손잡이 대상 → 본편 가정 표의 이름(결합 민감도 · 격자 손잡이 — 화면 글에 내부 번호 「A-182」 를 내지 않는다 · 2026-10-25 R3).
    가정 번호면 가정 이름(매출 구분 이름만 다른 것은 묶음), WACC 대상이면 「WACC」, 엔진 전용 대상이면 그 뜻의 이름, 모르면 바탕 이름에서 번호를 걷은 것."""
    import types                                              # noqa: PLC0415
    맥 = types.SimpleNamespace(구=구 or {})
    대 = [("%s" % d).replace("A-", "") for d in 대상 or []]
    번 = [d for d in 대 if d.isdigit()]
    if 번:
        return 이름묶기(맥, list(dict.fromkeys(가정말(맥, b) for b in 번)))
    if 대 and all(d.startswith("WACC") for d in 대):
        return "WACC"
    if 대 and 대[0] in _엔진손잡이말:
        return _엔진손잡이말[대[0]]
    글 = re.sub(r"\s*\(A-[\d\s+A-]+\)|A-\d+\s*", "", "%s" % (바탕 or "")).strip()
    return 이름다듬기(글) or " · ".join(대)


def 지렛대이름(맥, d):
    """지렛대의 본편 이름 — 가정 번호면 가정 표의 이름(매출 구분 이름만 다른 것은 묶는다), WACC 면 「WACC」, 엔진 전용 손잡이면 민감도 표의 이름."""
    번 = [b for b in d.get("번호들") or [] if b.isdigit()]
    if d.get("잣대") == "대안":                               # 1.1.7 — 할인율 대안 사양 · 영구기간 자본비용 판
        return _대안이름.get(d.get("대안꼴"), _대안이름["WACC"])
    if "WACC" in (d.get("번호들") or []):
        return "WACC"
    if 번:
        return 이름묶기(맥, [가정말(맥, b) for b in 번])
    if d.get("표3") is not None:
        r = 맥.민["표3"][d["표3"]]
        return 이름다듬기(장부.손잡이이름({"이름": r["이름"], "대상": r["대상"], "방식": r.get("방식")}, 맥))
    return 이름다듬기(" · ".join(d.get("대상") or []))


def _바꿈짝(b):
    """바꿈 하나 → 견줄 짝(가정 · 방식 · 값 · 열). 꼴이 어긋나면 None."""
    if not isinstance(b, dict) or b.get("가정") is None or _n(b.get("값")) is None:
        return None
    열 = tuple("%s" % c for c in b["열"]) if isinstance(b.get("열"), list) else None
    return ("%s" % b["가정"]).strip(), ("%s" % (b.get("방식") or "가산")).strip(), round(float(_n(b["값"])), 12), 열


def _바꿈모음(x):
    """반대 논거 한 줄 → 바꿈 짝의 집합(`장부.반대바꿈` 과 같은 읽기 — 「바꿈」 목록이 없으면 줄 자신이 바꿈 하나)."""
    if not isinstance(x, dict):
        return frozenset()
    바 = x.get("바꿈") if isinstance(x.get("바꿈"), list) else [x]
    return frozenset(s for s in (_바꿈짝(b) for b in 바) if s is not None)


def 반대결합줄(목):
    """`Narrative.반대논거` 목록 → 결합 줄의 자리 번호 집합. 결합 줄 = 다른 줄 둘 이상의 바꿈이 모두 그 줄의 바꿈에 들고(그 줄보다 좁게)
    그 줄의 바꿈이 그 줄들의 바꿈을 합친 것과 같은 줄. 번호는 목록 그대로의 차례(장부 키 「반:<i>」 와 같다)."""
    모 = [_바꿈모음(x) for x in (목 or [])]
    낸 = set()
    for i, s in enumerate(모):
        if not s:
            continue
        든 = [t for j, t in enumerate(모) if j != i and t and t < s]
        if len(든) >= 2 and frozenset().union(*든) == s:
            낸.add(i)
    return 낸


def 반대논거들(목):
    """결합 줄을 뺀 반대 논거 → [(자리 번호, 줄)] — 논거 수와 표의 줄은 이것으로 센다(번호는 장부 키 「반:<i>」 의 번호)."""
    결 = 반대결합줄(목)
    return [(i, x) for i, x in enumerate(목 or []) if isinstance(x, dict) and i not in 결]


def 절가정(번):
    """가정 번호(또는 WACC) → 그 가정을 숫자로 옮기는 본문 절의 키."""
    if 번 == "WACC":
        return "할인율"
    try:
        n = int(번)
    except (TypeError, ValueError):
        return None
    if n < 80 or 600 <= n < 700 or (270 <= n < 400 and not 394 <= n <= 421):
        return "매출"
    if 80 <= n < 146 or 500 <= n < 530 or 700 <= n < 800:
        return "비용"
    if 146 <= n < 194 or 800 <= n < 940 or 960 <= n < 970 or 394 <= n <= 421:
        return "재투자"
    if 194 <= n < 212 or 940 <= n < 950:
        return "세금"
    if n in (212, 213, 219) or 950 <= n <= 952:
        return "영구"
    if 214 <= n < 270 or 953 <= n < 960:
        return "주주가치"
    return None


격자한도 = 40                         # 세로 축을 넓히는 칸 수의 한도(한 쪽)


def 격자축(원):
    """민감도 표2 의 두 축을 종가가 들어오는 칸과 세 시나리오의 자리까지 넓힌 축 → (h세, 세x, h가, 가x) 또는 None.
    세로 축은 값 목록의 간격으로 넓힌다(종가 칸 + 한 칸, 시나리오 값을 덮는 데까지). 가로 축은 그대로(시나리오 값이 밖이면 더한다)."""
    가정 = 원["가정"]
    표2 = (가정.get("민감도") or {}).get("표2")
    t5 = (원.get("민") or {}).get("표5")
    종 = _n(((원.get("민") or {}).get("표4") or {}).get("종가"))
    if not (isinstance(표2, dict) and t5 and 종 and "값" in (표2.get("세로") or {}) and "값" in (표2.get("가로") or {})):
        return None
    세, 가 = 표2["세로"], 표2["가로"]
    h세 = {"이름": 세["이름"], "대상": ["%s" % x for x in 세["대상"]], "방식": "값"}
    h가 = {"이름": 가["이름"], "대상": ["%s" % x for x in 가["대상"]], "방식": "값"}
    세x = [float(x) for x in 세["값"]]
    가x = [float(x) for x in 가["값"]]
    if len(세x) < 2:
        return None
    폭 = round(세x[1] - 세x[0], 10)

    def 시값(h):
        낸 = []
        for s in 시나리오들:
            v = _n(장부._시점값(가정, h["대상"][0], s)) if h["대상"][0] in (가정.get("시점가정") or {}) else None
            if v is not None:
                낸.append(v)
        return 낸
    for v in 시값(h가):
        if all(abs(v - x) > 1e-9 for x in 가x):
            가x.append(v)
    가x = sorted(가x)
    시세 = 시값(h세)
    while 시세 and min(시세) < 세x[0] - 1e-9 and len(세x) < 격자한도:
        세x.insert(0, round(세x[0] - 폭, 10))
    최대 = max(max(r for r in 줄 if _n(r) is not None) for 줄 in t5["값"] if any(_n(r) is not None for r in 줄))
    더 = 0
    while (최대 < 종 or (시세 and max(시세) > 세x[-1] + 1e-9)) and 더 < 격자한도:
        세x.append(round(세x[-1] + 폭, 10))
        더 += 1
        최대 = max(최대, max((장부._계산.계산(장부._민감도.움직이기(장부._민감도.움직이기(가정, h세, 세x[-1], "기준"), h가, xg, "기준"),
                                       "기준")["요약"]["주당가치"]) for xg in 가x))
    if 최대 >= 종:
        세x.append(round(세x[-1] + 폭, 10))                    # 종가 칸 위로 한 칸
    return h세, 세x, h가, 가x


def 격자셈(원):
    """격자 — {"세로": [x], "가로": [x], "값": [[주당]], "자리": {시나리오: (i, j) 또는 None}} (원 「_격자」 에 담아 둔다)."""
    if "_격자" in 원:
        return 원["_격자"]
    축 = 격자축(원)
    if 축 is None:
        원["_격자"] = None
        return None
    h세, 세x, h가, 가x = 축
    t = 장부._민감도._격자(원["가정"], "기준", (h세, 세x), (h가, 가x))
    자리 = {}
    for s in 시나리오들:
        vs = _n(장부._시점값(원["가정"], h세["대상"][0], s))
        vg = _n(장부._시점값(원["가정"], h가["대상"][0], s))
        i = next((k for k, x in enumerate(세x) if vs is not None and abs(x - vs) < 1e-9), None)
        j = next((k for k, x in enumerate(가x) if vg is not None and abs(x - vg) < 1e-9), None)
        자리[s] = (i, j) if i is not None and j is not None else None
    원["_격자"] = {"세로": 세x, "가로": 가x, "값": [[_n(v) for v in 줄] for 줄 in t["값"]], "자리": 자리,
                "세로이름": h세["이름"], "가로이름": h가["이름"], "h세": h세, "h가": h가}
    return 원["_격자"]


def 격자값(부, 원):
    """장부 키 「가:격자:…」 — 가:격자:값:<i>:<j> · 가:격자:세로:<i> · 가:격자:가로:<j>."""
    g = 격자셈(원)
    if g is None:
        return None
    if 부[0] == "값":
        return g["값"][int(부[1])][int(부[2])]
    if 부[0] == "세로":
        return g["세로"][int(부[1])]
    if 부[0] == "가로":
        return g["가로"][int(부[1])]
    raise KeyError("모르는 격자 키: %s" % ":".join(부))


def _옮겨심기(지금, 지난, 키들):
    """지금 가정에 지난 가정의 키들(가정 · 시점가정 · 표는 번호 · 시나리오 · 기간 ID 가 같은 칸만)을 심은 사본."""
    a = copy.deepcopy(지금)
    for k in 키들:
        if k not in 지난:
            continue
        if k in ("가정",):
            for 번, 벌 in (지난.get("가정") or {}).items():
                if 번 not in (a.get("가정") or {}) or not isinstance(벌, dict):
                    continue
                for 시, 열들 in 벌.items():
                    if isinstance(열들, dict) and isinstance(a["가정"][번].get(시), dict):
                        for c, v in 열들.items():
                            if c in a["가정"][번][시]:
                                a["가정"][번][시][c] = copy.deepcopy(v)
        elif k in ("시점가정", "표"):
            for 번, v in (지난.get(k) or {}).items():
                if 번 in (a.get(k) or {}):
                    a[k][번] = copy.deepcopy(v)
        elif k == "구조":
            continue                                         # 구조는 옮기지 않는다(축 · 줄이 갈린다 — 값만 옮긴다)
        else:
            a[k] = copy.deepcopy(지난[k])
    return a


def 지난셈(원):
    """→ {"지난": 주당, "실적": 주당, "이야기": 주당, "지금": 주당} — 지난 가정에서 지금 가정으로 한 번에 하나씩(실적 갱신 →
    Narrative → 할인율). 실적 갱신 = 지금 가정에 지난 가정의 가정 값 · WACC 를 심은 판(기간 ID 가 같은 칸만), Narrative = 지난 WACC 만 심은 판."""
    if "_지난" in 원:
        return 원["_지난"]
    지난 = 원.get("지난")
    if not isinstance(지난, dict):
        원["_지난"] = None
        return None
    지금 = 원["가정"]
    def 주(a):
        return 장부._계산.계산(a, "기준")["요약"]["주당가치"]
    낸 = {"지난": 주(지난)}
    a1 = _옮겨심기(지금, 지난, ("가정", "시점가정", "표"))
    a1["WACC"] = copy.deepcopy(지난.get("WACC") or a1.get("WACC"))
    낸["실적"] = 주(a1)
    a2 = copy.deepcopy(지금)
    a2["WACC"] = copy.deepcopy(지난.get("WACC") or a2.get("WACC"))
    낸["이야기"] = 주(a2)
    낸["지금"] = 원["R"]["기준"]["요약"]["주당가치"]
    원["_지난"] = 낸
    return 낸


def 지난값(부, 원):
    r = 지난셈(원)
    return None if r is None else r.get(부[0])
