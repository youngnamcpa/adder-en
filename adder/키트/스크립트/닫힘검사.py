# -*- coding: utf-8 -*-
"""닫힘검사 — 항등식 · 역사 밴드 · 단위 · 격자 검산 · 재료 신선도를 한 번에 보고 **master check 한 값**을 낸다 (2026-10-23 · 연구/동인연동_업그레이드_연구.md P5).

    python 스크립트/닫힘검사.py 가정.json                 # → 가정 곁 _raw/닫힘검사.json · 표를 찍는다
    python 스크립트/닫힘검사.py 가정.json --격자없이      # 민감도 격자 검산(엔진 75바퀴)을 건너뛴다

다섯 + 둘(값을 바꾸지 않는다 · 엔진 산식을 고치지 않는다 · 자체검사 ㊹ · ㊼ · ㉕ 이 보는 것은 되풀이하지 않고 그 사이를 본다)
  ① 성장 출처 ↔ 반응(Mauboussin · Rappaport 의 factor 층) — 비관 · 낙관이 기준과 갈린 마지막 예측 해에서 Δln 매출을 물량(4번 191 전사 판매량 지수)과 가격(나머지)으로
     가르고, **가격 주도**인데 CAPEX ÷ 매출이 움직였으면(투자가 매출액에 묶여 있다 — 매출연동 · Sales-to-Capital) 참고, **물량 주도**인데 영업이익률이 그대로면(고정비가
     없다 — 전부 매출액비율) 참고. 191 이 없으면(전부 증가율 경로 · 원가가중 미선언) 건너뛴다
  ② 효율 성장(다모다란 [[1권 p.188~189]] — g = 재투자율 × ROC + ΔROC ÷ ROC) — 예측기간 NOPLAT 성장률에서 재투자율 × 기초 ROIC 를 뺀 **효율 성장 항**과 그 가운데
     마진 개선 몫 · 회전 개선 몫을 숫자로 낸다(참고 — 경보는 ㊹ ③ 이 낸다). 효율 항이 양인데 마진 · 회전 어느 쪽도 개선이 없으면 참고(「재투자 없는 성장」의 출처 불명)
  ③ 역사 밴드(McKinsey 「비율로 예측」) — 매출원가율 · 판관비율 · 감가상각 ÷ 매출 · 순운전자본 ÷ 매출의 예측 · 영구 열이 회사 자신의 회계연도 실적 범위 ±15% 밖이면 참고,
     ±50% 밖이면 경보(CAPEX ÷ 매출 · 매출 ÷ 유무형자산은 ㊹ ① 이 본다 — 되풀이하지 않는다). 실적 열 둘 미만이면 건너뛴다
  ④ 단위 — `_raw/동인그래프.json`(P1)의 단위 검사 결과를 받는다(경보 수 · 참고 수). 없으면 「동인그래프.py 를 먼저」 참고
  ⑤ master check — 이 도구의 경보 + 신호 파일 목록(`신호파일.목록`)의 경보 합이 0 이면 「닫힘」. ICAEW Financial Modelling Code #17(따로 계산되지만 같아야 하는 값마다
     등식 검사 · master check 한 셀)의 자리 — 15번 판정을 대신하지 않는다(자체검사 · 모순 장부는 그대로)
  ⑥ 격자 검산(Anthropic dcf-model 스킬) — 14번 표 Ⅰ · Ⅱ(엔진 `민감도.표다섯`)의 가운데 칸(가감 0 × 0)이 모델 주당가치와 같은가(차 1e-6 넘으면 경보 —
     격자 축이 기준을 안 지난다는 뜻). `--격자없이` 로 건너뛴다
  ⑦ 재료 신선도(무디스 context layer 의 temporal validity 자리) — 가정 곁 `_raw/*.json` 의 만든날 · 조회일 · 작성이 가정 파일보다 오래되면 「가정 뒤에 안 돌린 도구」(참고),
     평가기준일보다 180일 넘게 뒤의 조회일(참고 — 기준일 뒤 자료는 사후 정보일 수 있다). 날짜 칸이 없는 파일은 세지 않는다
     낡음은 내용 지문으로 먼저 본다(고침 36회). 산출에 찍힌 `가정값해시`, 진행판에 적힌 그 산출을 지은 단계의 가정 입력 지문
     (산출 해시가 지금 파일과 같을 때), 산출 안 `가정해시` 가 지금 가정과 같으면 그것으로 정한다. 회차실행이 다시 짓지 않는 산출
     (보호 산출, 진행판에 지은 단계가 없는 산출)은 이 도구가 `_raw/닫힘검사.json` 의 `신선도.기억` 에 적어 둔 가정 값 해시와 견줘
     가정 값이 바뀌었을 때만 줄을 세운다. 지문이 없는 옛 산출은 종전처럼 수정 시각으로 본다
     회차 안에서 이 도구 뒤 단계(신호 끝 · 기법재료 · 요약글 · 넘긴몫 등)가 곧 다시 지을 산출은 낡음에 세지 않고 `뒤에지음` 에 적는다(고침 37회)
     고침 38회(판정 24회차 N24-4). 회차실행이 다시 짓지 않는 산출은 판단값 `닫힘검사돌기밖산출`(자체검사문턱.json)의 「그 도구가 읽는 가정 칸」
     값이 바뀌었을 때만 줄을 세운다(기억에 칸마다 값 해시). 줄 글에는 산출마다 닫는 길(다시 짓는 명령, 사람 확정판이면 그 사실과 닫는 법)을 적는다.
     보고 그대로 둘 산출은 `--본것 <산출 이름>` 으로 적어 둔다(기억에 본 때 값을 더한다). 본 때 값은 본 산출(sha · 지은지문의 지은때)에 묶여
     산출을 다시 지으면 버린다(고침 42회 H28-5)
     고침 39회(판정 25회차 C25-7 · C25-9). 기억의 지은 때 값은 산출 파일이 가정 파일보다 뒤에 쓰였을 때만 지금 가정으로 배운다.
     가정이 산출보다 뒤면 옛 기억을 지킨다(60초 창 안에 가정을 바꿔도 덮이지 않는다). 지금 값이 지은 때 값이나 본 때 값과 같으면 줄이 없다
     고침 40회(판정 26회차 D26-6). 돌기 밖 산출을 짓는 도구가 지을 때 읽은 가정 지문을 `_raw/닫힘검사_지은지문.json` 에 적는다(`지은지문적기`).
     이 도구는 산출 내용 해시가 같은 지문을 기억보다 먼저 본다. 지문이 없는 옛 산출만 기억 · 시각으로 본다
     고침 41회(판정 27회차 F27-1 · F27-2). 지문 파일을 못 읽거나 그 산출 지문이 무효(가정값해시 빈 값, 읽는 칸이 있는데 읽는칸해시 없음 · 빈 값)면
     지문을 쓰지 않는다. 유효한 기억이 없으면 시각으로 보지 않고 줄을 세우며 줄 글과 근거에 「지문 무효」 까닭을 적는다. 무효 지문은 기억에 옮기지 않는다.
     sha 가 다른 지문(지은 뒤 산출이 바뀜)은 종전 길로 가되 근거와 줄 글에 그 사실을 적는다
종료 코드 — 0 경보 없음 · 1 경보 있음 · 2 입력 오류. 회사 · 업종 이름이 코드에 없다.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import importlib
import io
import json
import fnmatch
import math
import os
import sys
import unicodedata

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류           # noqa: E402
from 기간축 import 기간축                              # noqa: E402
import 신호파일                                        # noqa: E402

출처이름 = "닫힘검사"
형식 = "닫힘검사 1"
밴드폭, 밴드경보폭 = 0.15, 0.50
신선도일수 = 180


def _수(v):
    try:
        return None if (v is None or isinstance(v, bool)) else float(v)
    except (TypeError, ValueError):
        return None


def _줄(R, 시트, 번호, ID):
    v = (R.get(시트) or {}).get(str(번호))
    if isinstance(v, dict):
        return [_수(v.get(c)) for c in ID]
    return [None] * len(ID)


def _비(a, b):
    return (a / b) if (a is not None and b not in (None, 0)) else None


# ────────────────────────────────────────────────────────────── 검사들

def 성장출처검사(R들, 축, 신):
    ID, 끝 = 축.ID, 축.끝예측
    기 = R들["기준"]
    Q기 = _줄(기, "4.Sales", "191", ID)[끝]
    if not Q기:
        return {"건너뜀": "4번 191(전사 판매량 지수)이 없다 — 물량 · 가격을 가를 수 없다"}
    낸 = {}
    for 시 in ("비관", "낙관"):
        R = R들[시]
        S기, S시 = _줄(기, "4.Sales", "54", ID)[끝], _줄(R, "4.Sales", "54", ID)[끝]
        Q시 = _줄(R, "4.Sales", "191", ID)[끝]
        if not (S기 and S시 and Q시 and S기 > 0 and S시 > 0):
            continue
        dS, dQ = math.log(S시 / S기), math.log(Q시 / Q기)
        dP = dS - dQ
        m기 = _비(_줄(기, "2.DCF", "15", ID)[끝], S기)
        m시 = _비(_줄(R, "2.DCF", "15", ID)[끝], S시)
        c기 = _비(abs(_줄(기, "8.CapEx", "31", ID)[끝] or 0), S기)
        c시 = _비(abs(_줄(R, "8.CapEx", "31", ID)[끝] or 0), S시)
        한 = {"Δln매출": dS, "Δln물량": dQ, "Δln가격": dP, "Δ영업이익률": (m시 - m기) if (m기 is not None and m시 is not None) else None,
             "ΔCAPEX비율": (c시 - c기) if (c기 is not None and c시 is not None) else None}
        if abs(dS) < 0.005:
            한["판정"] = "기준과 매출이 같다"
        elif abs(dP) > 2 * abs(dQ):
            한["판정"] = "가격 주도"
            if 한["ΔCAPEX비율"] is not None and abs(한["ΔCAPEX비율"]) > 0.005:
                신("성장 출처 ↔ 투자", 시, 한["ΔCAPEX비율"], 0.005,
                  "%s 의 매출 차이는 가격(Δln %.3f)이 물량(%.3f)보다 큰데 CAPEX ÷ 매출이 %+.1f%%p 움직였다 — 가격이 올라도 설비는 그대로여야 한다. 투자가 매출액에 묶여 있지 않은지(매출연동 851 · Sales-to-Capital 859)를 본다"
                  % (시, dP, dQ, 한["ΔCAPEX비율"] * 100), "참고")
        elif abs(dQ) > 2 * abs(dP):
            한["판정"] = "물량 주도"
            if 한["Δ영업이익률"] is not None and abs(한["Δ영업이익률"]) < 0.001:
                신("성장 출처 ↔ 마진", 시, 한["Δ영업이익률"], 0.001,
                  "%s 의 매출 차이는 물량(Δln %.3f)인데 영업이익률이 그대로다(%+.2f%%p) — 고정비가 없는 모형이다(원가 줄 전부 매출액비율?). 영업레버리지가 서려면 물가연동 · 설비계수 줄이 있어야 한다"
                  % (시, dQ, 한["Δ영업이익률"] * 100), "참고")
        else:
            한["판정"] = "섞임"
        낸[시] = 한
    return 낸


def 효율성장검사(R들, 축, 신):
    ID = 축.ID
    기 = R들["기준"]
    예 = [i for i in 축.예측 if 축.열[i].개월 >= 12] if hasattr(축, "열") else 축.예측
    if len(예) < 2:
        return {"건너뜀": "연간 예측 열이 둘 미만"}
    n19 = _줄(기, "2.DCF", "19", ID)
    a, b = 예[0], 예[-1]
    if not (n19[a] and n19[b] and n19[a] > 0 and n19[b] > 0):
        return {"건너뜀": "NOPLAT 이 양수가 아니다"}
    g = (n19[b] / n19[a]) ** (1.0 / (b - a)) - 1
    cap, da, wc = _줄(기, "2.DCF", "21", ID), _줄(기, "2.DCF", "20", ID), _줄(기, "2.DCF", "22", ID)
    wc14, t21, n28 = _줄(기, "9.WC", "14", ID), _줄(기, "8.CapEx", "21", ID), _줄(기, "8.CapEx", "28", ID)
    S = _줄(기, "4.Sales", "54", ID)
    RR, ROIC = [], []
    for i in 예[:-1]:
        if n19[i] and n19[i] > 0:
            RR.append(((cap[i] or 0) - (da[i] or 0) + (wc[i] or 0)) / n19[i])
        기초 = (wc14[i - 1] or 0) + (t21[i - 1] or 0) + (n28[i - 1] or 0) if i > 0 else None
        if 기초 and n19[i]:
            ROIC.append(n19[i] / 기초)
    if not RR or not ROIC:
        return {"건너뜀": "재투자율 · ROIC 를 못 냈다"}
    rr, roic = sum(RR) / len(RR), sum(ROIC) / len(ROIC)
    펀 = rr * roic
    효율 = g - 펀
    m_a, m_b = _비(_줄(기, "2.DCF", "15", ID)[a], S[a]), _비(_줄(기, "2.DCF", "15", ID)[b], S[b])
    turn_a = _비(S[a], (wc14[a] or 0) + (t21[a] or 0) + (n28[a] or 0))
    turn_b = _비(S[b], (wc14[b] or 0) + (t21[b] or 0) + (n28[b] or 0))
    마진몫 = ((m_b / m_a) ** (1.0 / (b - a)) - 1) if (m_a and m_b and m_a > 0 and m_b > 0) else None
    회전몫 = ((turn_b / turn_a) ** (1.0 / (b - a)) - 1) if (turn_a and turn_b and turn_a > 0 and turn_b > 0) else None
    낸 = {"NOPLAT성장률": g, "재투자율": rr, "기초ROIC": roic, "펀더멘털성장": 펀, "효율성장항": 효율, "마진개선률_연": 마진몫, "회전개선률_연": 회전몫,
         "열": [ID[a], ID[b]]}
    if 효율 > 0.03 and (마진몫 is None or 마진몫 <= 0.002) and (회전몫 is None or 회전몫 <= 0.002):
        신("효율 성장의 출처 불명", "기준", 효율, 0.03,
          "NOPLAT 성장 %.1f%% 가운데 재투자율 %.2f × ROIC %.1f%% = %.1f%% 를 뺀 효율 성장 %.1f%%p 가 남는데 마진도 회전도 개선되지 않는다 — 어디서 오는 성장인가(㊹ ③ 과 같은 자리의 분해)"
          % (g * 100, rr, roic * 100, 펀 * 100, 효율 * 100), "참고")
    return 낸


_밴드항목 = (("매출원가율", "5.COGS", "17", "흐름"), ("판관비율", "6.SG&A", "16", "흐름"), ("감가상각÷매출", "8.CapEx", "32", "흐름"), ("순운전자본÷매출", "9.WC", "14", "저량"))


def _매출자(R, ID, 꼴):
    """흐름(원가 · 상각)은 그 열의 매출(54 — 잔여 기간 열도 같은 기간), 저량(순운전자본 잔액)은 연환산 매출(55)."""
    S = _줄(R, "4.Sales", "55" if 꼴 == "저량" else "54", ID)
    S2 = _줄(R, "4.Sales", "54", ID)
    return [S[i] if S[i] else S2[i] for i in range(len(ID))]


def 역사밴드검사(R들, 축, 신):
    ID = 축.ID
    기 = R들["기준"]
    낸 = {}
    for 이름, 시트, 줄, 꼴 in _밴드항목:
        S = _매출자(기, ID, 꼴)
        v = _줄(기, 시트, 줄, ID)
        실 = [v[i] / S[i] for i in 축.FY실적 if v[i] is not None and S[i]]
        if len(실) < 2:
            낸[이름] = {"건너뜀": "실적 열 둘 미만"}
            continue
        lo, hi = min(실), max(실)
        폭 = max(abs(lo), abs(hi), 1e-9)
        밖, 멀리 = {}, {}
        for 시, R in R들.items():
            vv, ss = _줄(R, 시트, 줄, ID), _매출자(R, ID, 꼴)
            for i in 축.예측 + [축.영구]:
                if vv[i] is None or not ss[i]:
                    continue
                x = vv[i] / ss[i]
                if x < lo - 밴드경보폭 * 폭 or x > hi + 밴드경보폭 * 폭:
                    멀리.setdefault(시, []).append(ID[i])
                elif x < lo - 밴드폭 * 폭 or x > hi + 밴드폭 * 폭:
                    밖.setdefault(시, []).append(ID[i])
        낸[이름] = {"실적범위": [lo, hi], "밖": 밖, "멀리": 멀리}
        if 멀리:
            신("역사 밴드 멀리 밖", 이름, {k: len(v) for k, v in 멀리.items()}, "±50%",
              "%s 의 예측이 회사 실적 범위 %.3f~%.3f 에서 ±50%% 넘게 벗어난다 — %s. 외부 제약 · 구조 변화의 근거가 있어야 한다"
              % (이름, lo, hi, " / ".join("%s %s" % (k, " · ".join(v[:4])) for k, v in 멀리.items())), "경보")
        elif 밖:
            신("역사 밴드 밖", 이름, {k: len(v) for k, v in 밖.items()}, "±15%",
              "%s 의 예측이 회사 실적 범위 %.3f~%.3f 의 ±15%% 밖 — %s(㊹ · ㊼ 이 보지 않는 비율)" % (이름, lo, hi, " / ".join("%s %s" % (k, " · ".join(v[:4])) for k, v in 밖.items())), "참고")
    return 낸


def 단위검사받기(가정경로, 신):
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "동인그래프.json") if 가정경로 else None
    if not p or not os.path.exists(p):
        신("단위 검사 없음", "동인그래프.json", None, None, "동인 그래프가 없다 — `python 스크립트/동인그래프.py 가정.json` 을 먼저 돌리면 단위 검사가 여기 든다", "참고")
        return {"있음": False}
    try:
        j = json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return {"있음": False, "문제": "JSON 깨짐"}
    단 = j.get("단위검사") or []
    경 = [s for s in 단 if s.get("등급") == "경보"]
    return {"있음": True, "경보": len(경), "참고": len(단) - len(경), "만든날": j.get("만든날"), "구조지문": j.get("구조지문")}


def 격자검산(가정, 신):
    M = importlib.import_module("엔진.민감도")
    T = M.표다섯(가정, (가정.get("스위치") or {}).get("적용시나리오") or "기준")
    낸 = {"주당가치": T.get("주당가치")}
    for k in ("표1", "표2"):
        t = T.get(k)
        if not isinstance(t, dict) or not t.get("값"):
            continue
        세, 가 = t.get("세로가감") or [], t.get("가로가감") or []
        i = next((n for n, x in enumerate(세) if _수(x) is not None and abs(_수(x)) < 1e-12), None)
        j = next((n for n, x in enumerate(가) if _수(x) is not None and abs(_수(x)) < 1e-12), None)
        if i is None or j is None:
            낸[k] = {"가운데": None, "까닭": "가감 0 인 축 칸이 없다(홀수 칸 · 가운데 = 기준이어야 한다)"}
            신("격자 가운데 칸 없음", k, None, "가감 0", "%s 의 축에 가감 0(기준) 칸이 없다 — 홀수 칸 · 가운데 = 기준 주당가치여야 검산이 된다" % k, "경보")
            continue
        v = _수(t["값"][i][j])
        낸[k] = {"가운데": v, "자리": [i, j]}
        if v is None or T.get("주당가치") is None or abs(v - T["주당가치"]) > 1e-6 * max(1.0, abs(T["주당가치"])):
            신("격자 가운데 ≠ 주당가치", k, v, T.get("주당가치"), "%s 의 가운데 칸 %s 가 모델 주당가치 %s 와 다르다 — 격자 축이 기준을 지나지 않는다(손잡이 · 가감이 어긋났다)" % (k, v, T.get("주당가치")), "경보")
    return 낸


def _파일sha(p):
    import hashlib                                   # noqa: PLC0415
    try:
        with open(p, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


def _가정지문들(가정, 가정경로):
    """지금 가정의 지문 꼴들. 낸다: {"값": h, "전체": h, "파일": h, "검토": h}. 못 내는 칸은 None."""
    import hashlib                                   # noqa: PLC0415
    낸 = {"값": None, "전체": None, "파일": _파일sha(가정경로) if 가정경로 else None, "검토": None, "정렬": None}
    try:
        import 가정해시 as _가                       # noqa: PLC0415
        낸["값"], 낸["전체"] = _가.값(가정), _가.전체(가정)
        낸["검토"] = hashlib.sha256(json.dumps(가정.get("검토의견"), sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()
    except Exception:                                # noqa: BLE001
        pass
    try:
        낸["정렬"] = hashlib.sha256(json.dumps(가정, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    except (TypeError, ValueError):
        pass
    return 낸


def _진행판지문(진행판, 가정키, 이름, 경로, 지금sha):
    """진행판에서 이 산출을 지은 단계의 가정 입력 지문. 낸다: (지문 | None, 단계 | None, 보호인가, 지은단계있나).
    지문은 산출 해시가 지금 파일과 같거나(산출) 자동 산출이 그 단계 끝 뒤에 고쳐지지 않았을 때만 낸다."""
    rel = "_raw/" + 이름
    지문, 단계, 보호, 있음 = None, None, False, False
    for 단, rec in ((진행판 or {}).get("단계") or {}).items():
        if not isinstance(rec, dict):
            continue
        산출 = rec.get("산출") if isinstance(rec.get("산출"), dict) else {}
        자동 = rec.get("자동산출") if isinstance(rec.get("자동산출"), list) else []
        판정 = rec.get("마지막판정") if isinstance(rec.get("마지막판정"), dict) else {}
        보호산출 = 판정.get("보호산출") if isinstance(판정.get("보호산출"), dict) else {}
        if rel not in 산출 and rel not in 자동 and rel not in 보호산출:
            continue
        있음 = True
        if rel in 보호산출 or (판정.get("상태") == "보호" and rel in 산출) or rec.get("상태") == "보호":
            보호 = True
        입 = (rec.get("입력") or {}).get(가정키) if isinstance(rec.get("입력"), dict) else None
        if not 입 or 지문:
            continue
        if rel in 산출 and 산출[rel] and 산출[rel] == 지금sha:
            지문, 단계 = 입, 단
        elif rel in 자동 and isinstance(rec.get("끝"), str):
            try:
                끝 = datetime.datetime.fromisoformat(rec["끝"]).timestamp()
            except ValueError:
                continue
            if os.path.getmtime(경로) <= 끝 + 2:
                지문, 단계 = 입, 단
    return 지문, 단계, 보호, 있음


def _진행판지문같나(입, 지):
    """진행판 가정 입력 지문(「값:h」 · 「값:h|검토:h2」 · 「전체:h」 · 파일 해시)이 지금 가정과 같나. 낸다: True · False · None(모름)."""
    if not isinstance(입, str):
        return None
    if 입.startswith("값:"):
        몸, _, 검 = 입[2:].partition("|검토:")
        if 지["값"] is None:
            return None
        return 몸 == 지["값"] and (not 검 or 검 == 지["검토"])
    if 입.startswith("전체:"):
        return None if 지["전체"] is None else 입[3:] == 지["전체"]
    return 입 == 지["파일"]


def _자기지문같나(j, 지):
    """산출 안 `가정해시` 가 지금 가정의 어느 꼴과 같나(도구마다 꼴이 다르다: 파일 · 전체 · 정렬 직렬 · 앞자리). 같으면 True, 아니면 None(모름)."""
    h = j.get("가정해시")
    if not isinstance(h, str) or len(h) < 12:
        return None
    for v in (지["파일"], 지["전체"], 지["값"], 지["정렬"]):
        if v and v[:len(h)] == h:
            return True
    return None


def _뒤에지을(진행판, 가정키, 지):
    """고침 37회 N23-3. 같은 회차에서 이 도구(닫힘검사) 뒤에 다시 지어질 `_raw` 산출. 낸다: {이름: 지을 단계}.
    회차실행은 닫힘검사를 「신호」 단계(신호돌리기 뒤 단계) 안에서 돌린다. 그 뒤의 끝 단계 도구(DCF적합성 · 갭해석 · 안정성장 등)와
    뒤 단계(기법재료 · 요약글 · 넘긴몫 등)의 산출은 이 회차가 곧 다시 짓는다. 지금 가정으로 앞 단계가 돌았을 때만(진행판의 바로 앞
    단계 입력 지문이 지금 가정과 같을 때만) 뺀다. 가정만 고치고 닫힘검사를 따로 돌리면 앞 단계 지문이 달라 빼지 않는다.
    보호 산출(회차실행이 덮지 않는다)은 빼지 않는다."""
    단계들 = (진행판 or {}).get("단계") if isinstance(진행판, dict) else None
    if not isinstance(단계들, dict):
        return {}
    try:
        import 회차실행 as _회                     # noqa: PLC0415
        차례 = []
        for s in _회.단계표():
            if s.이름 not in 차례:
                차례.append(s.이름)
    except Exception:                                # noqa: BLE001
        차례 = list(단계들.keys())
    나rel = "_raw/닫힘검사.json"

    def 쓰는(rec):
        산출 = rec.get("산출") if isinstance(rec.get("산출"), dict) else {}
        자동 = rec.get("자동산출") if isinstance(rec.get("자동산출"), list) else []
        return set(산출) | set(자동)
    나단 = next((n for n in 차례 if isinstance(단계들.get(n), dict) and 나rel in 쓰는(단계들[n])), None)
    if not 나단:
        return {}
    앞 = [n for n in 차례[:차례.index(나단)] if isinstance(단계들.get(n), dict)
         and 단계들[n].get("상태") in ("통과", "발견") and isinstance(단계들[n].get("입력"), dict) and 단계들[n]["입력"].get(가정키)]
    if not 앞 or _진행판지문같나(단계들[앞[-1]]["입력"][가정키], 지) is not True:
        return {}
    try:                                             # 같은 단계 안에서 신호돌리기가 닫힘검사 뒤에 돌리는 도구
        단계차례 = ("준비", "앞", "뒤", "끝")
        줄 = 신호파일.단계읽기()["도구"]
        키 = {x["산출"]: (단계차례.index(x["단계"]) if x.get("단계") in 단계차례 else -1, x.get("차례") or 0) for x in 줄}
        내키 = 키.get("닫힘검사.json")
    except Exception:                                # noqa: BLE001
        키, 내키 = {}, None
    낸 = {}
    for i, n in enumerate(차례):
        rec = 단계들.get(n)
        if not isinstance(rec, dict) or i < 차례.index(나단):
            continue
        판정 = rec.get("마지막판정") if isinstance(rec.get("마지막판정"), dict) else {}
        보호산출 = 판정.get("보호산출") if isinstance(판정.get("보호산출"), dict) else {}
        if rec.get("상태") == "보호" or 보호산출:
            continue
        for rel in 쓰는(rec):
            if not rel.startswith("_raw/") or rel == 나rel or "/" in rel[5:]:
                continue
            이름 = rel[5:]
            if n == 나단 and not (내키 and 키.get(이름) and 키[이름] > 내키):
                continue
            낸.setdefault(이름, n)
    return 낸


def _돌기밖설정():
    """판단값 `닫힘검사돌기밖산출`(자체검사문턱.json). 회차실행 돌기가 다시 짓지 않는 산출마다 그 도구가 읽는 가정 칸과 닫는 길. 못 읽으면 {}."""
    try:
        d = json.load(io.open(os.path.join(여기, "자체검사문턱.json"), encoding="utf-8"))
        v = (d.get("닫힘검사돌기밖산출") or {}).get("값")
        return v if isinstance(v, dict) else {}
    except (OSError, ValueError, AttributeError):
        return {}


def _돌기밖찾기(설, 이름):
    """산출 이름(NFC)에 맞는 설정 한 칸. 이름 그대로, 없으면 「*」 꼴(종가_*_시세창구.json). 없으면 None."""
    이름 = unicodedata.normalize("NFC", 이름)
    for 꼴, v in 설.items():
        if isinstance(v, dict) and unicodedata.normalize("NFC", 꼴) == 이름:
            return v
    for 꼴, v in 설.items():
        if isinstance(v, dict) and "*" in 꼴 and fnmatch.fnmatchcase(이름, unicodedata.normalize("NFC", 꼴)):
            return v
    return None


def _읽는칸해시(가정, 지, 칸들):
    """도구가 읽는 가정 칸마다 값 해시 {칸: h}. 「*」 는 가정 값 전체(엔진을 돌리는 도구). 점 경로가 없으면 빈 값으로 해시한다."""
    import hashlib                                   # noqa: PLC0415
    낸 = {}
    for 칸 in 칸들 or ():
        if 칸 == "*":
            낸[칸] = 지["값"]
            continue
        o = 가정
        for k in ("%s" % 칸).split("."):
            o = o.get(k) if isinstance(o, dict) else None
        낸[칸] = hashlib.sha256(json.dumps(o, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()[:16]
    return 낸


지은지문파일 = "닫힘검사_지은지문.json"


def 지은지문(가정, 이름):
    """돌기 밖 산출 `이름` 을 짓는 도구가 읽은 가정의 지문. 낸다: {"가정값해시", "읽는칸해시"}(읽는 칸은 판단값 `닫힘검사돌기밖산출`).
    도구는 가정을 읽은 바로 뒤(고치기 전)에 부른다. 이 도구의 견줌(`_읽는칸해시` · 가정해시.값)과 같은 셈이다."""
    지 = _가정지문들(가정, None)
    설 = _돌기밖찾기(_돌기밖설정(), 이름)
    키해 = _읽는칸해시(가정, 지, 설["읽는칸"]) if (설 and isinstance(설.get("읽는칸"), list)) else None
    return {"가정값해시": 지["값"], "읽는칸해시": 키해}


def 지은지문적기(산출경로, 지문):
    """산출 곁 `_raw/닫힘검사_지은지문.json` 의 「파일」 에 {산출 이름: {sha, 가정값해시, 읽는칸해시, 지은때}} 를 적는다.
    sha 는 지금 쓴 산출의 내용 해시다(산출이 뒤에 손으로 고쳐지면 지문을 쓰지 않는다). 낸다: 적은 경로 | None(못 적음)."""
    try:
        sha = _파일sha(산출경로)
        if not (sha and isinstance(지문, dict) and 지문.get("가정값해시")):
            return None
        p = os.path.join(os.path.dirname(os.path.abspath(산출경로)), 지은지문파일)
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            d = None
        if not isinstance(d, dict) or not isinstance(d.get("파일"), dict):
            d = {"형식": "닫힘검사 지은지문 1", "뜻": "돌기 밖 산출을 지은 도구가 지을 때 읽은 가정 지문. 닫힘검사 ⑦ 이 기억보다 먼저 본다. "
                 "sha 가 지금 산출과 같을 때만 쓴다", "파일": {}}
        d["파일"][unicodedata.normalize("NFC", os.path.basename(산출경로))] = {
            "sha": sha, "가정값해시": 지문.get("가정값해시"), "읽는칸해시": 지문.get("읽는칸해시"),
            "지은때": datetime.datetime.now().isoformat(timespec="microseconds")}     # 고침 42회 H28-5. 1초 안에 다시 지어도 본 때 값을 가른다
        임 = p + ".tmp"
        with io.open(임, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        os.replace(임, p)
        return p
    except Exception:                                # noqa: BLE001
        return None


def _지문무효까닭(항, 설):
    """지은지문 항목(또는 기억의 지은 때 값)이 견줌에 못 쓰는 꼴이면 그 까닭 글, 쓸 수 있으면 None(고침 41회 F27-1 · F27-2).
    가정값해시가 빈 글이면 무효다. 그 산출의 읽는 칸이 판단값에 있으면 읽는칸해시가 없거나(키 없음 · null) 빈 사전이거나 빈 값이 든 사전도 무효다
    (가정값해시는 글 블록을 빼므로, 읽는칸해시가 비면 검토의견 같은 칸의 바뀜을 놓친다)."""
    if not isinstance(항, dict):
        return "항목 꼴 틀림"
    h = 항.get("가정값해시")
    if not (isinstance(h, str) and h.strip()):
        return "가정값해시 빈 값"
    칸들 = 설.get("읽는칸") if (isinstance(설, dict) and isinstance(설.get("읽는칸"), list)) else None
    if not 칸들:
        return None
    if "읽는칸해시" not in 항:
        return "읽는칸해시 키 없음"
    k = 항.get("읽는칸해시")
    if k is None:
        return "읽는칸해시 null"
    if not isinstance(k, dict) or not k or any(not (isinstance(x, str) and x.strip()) for x in k.values()):
        return "읽는칸해시 빈 값"
    return None


def _기억칸(sha, 지은, 본때):
    """돌기 밖 산출 기억 한 칸. 지은 때 값(가정값해시 · 읽는칸해시)을 모르면 None 으로 둔다. 본 때 값은 `--본것` 때만."""
    낸 = {"sha": sha, "가정값해시": (지은 or {}).get("가정값해시"), "읽는칸해시": (지은 or {}).get("읽는칸해시")}
    if 본때:
        낸["본때"] = {"가정값해시": 본때.get("가정값해시"), "읽는칸해시": 본때.get("읽는칸해시")}
        if 본때.get("지은때"):                          # 고침 42회 H28-5. 본 산출을 지은 때(지은지문). 다시 지으면 본 때 값을 버린다
            낸["본때"]["지은때"] = 본때["지은때"]
    return 낸


def _기억견줌(기준, 키해, 지):
    """지금 가정을 기억의 한 값(지은 때 · 본 때)과 견준다. 낸다: (같나 | None 모름, 바뀐 칸 목록 | None, 이행된 기준 | None).
    읽는 칸이 판단값에서 늘었으면 겹치는 칸과 가정 값 해시로 견주고, 같으면 새 칸을 지금 값으로 이어 적은 기준을 낸다(판이 바뀐 기억 한 번)."""
    if not 기준 or not 기준.get("가정값해시"):
        return None, None, None
    옛키 = 기준.get("읽는칸해시") if isinstance(기준.get("읽는칸해시"), dict) else None
    if 키해 is not None and 옛키 is not None and (not 키해 or set(옛키) == set(키해)):
        바뀐 = sorted(x for x in 키해 if 옛키.get(x) != 키해[x]) if 키해 else []
        return not 바뀐, 바뀐, None
    if 키해 is not None and 옛키 is not None and set(옛키) & set(키해):
        바뀐 = sorted(x for x in 키해 if x in 옛키 and 옛키[x] != 키해[x])
        if not 바뀐 and 기준["가정값해시"] == 지["값"]:
            return True, [], {"가정값해시": 기준["가정값해시"], "읽는칸해시": {x: 옛키.get(x, 키해[x]) for x in 키해}}
        return False, 바뀐 or None, None
    return 기준["가정값해시"] == 지["값"], None, None


def _닫는길(이름, 설, 바뀐, 덧=None):
    """낡은 돌기 밖 산출 하나의 닫는 길 글. 덧 = 지문 무효 · 지문 sha 다름 까닭(고침 41회 F27-1)."""
    if 바뀐 and "*" in 바뀐:
        머리 = "%s(가정 값 전체를 읽는 도구)" % 이름
    else:
        머리 = "%s(읽는 가정 칸 %s 바뀜)" % (이름, " · ".join(바뀐)) if 바뀐 else 이름
    if 덧:
        머리 += "(%s)" % 덧
    본 = "`python 스크립트/닫힘검사.py 가정.json --본것 %s`" % 이름
    if 설 and 설.get("다시"):
        return "%s: 다시 짓는 명령 `%s`" % (머리, 설["다시"])
    if 설 and 설.get("닫는길"):
        return "%s: %s. 보고 그대로 두려면 %s" % (머리, 설["닫는길"], 본)
    return "%s: 회차실행 돌기가 다시 짓지 않는다. 지은 도구를 다시 돌리거나, 보고 그대로 두려면 %s" % (머리, 본)


def 신선도검사(가정, 가정경로, 신, 본것=()):
    if not 가정경로:
        return {"건너뜀": "가정 경로 없음"}
    raw = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw")
    if not os.path.isdir(raw):
        return {"건너뜀": "_raw 없음"}
    기준일 = None
    try:
        기준일 = datetime.date.fromisoformat(("%s" % ((가정.get("메타") or {}).get("평가기준일") or ""))[:10])
    except ValueError:
        pass
    지 = _가정지문들(가정, 가정경로)
    폴더 = os.path.dirname(os.path.abspath(가정경로))
    진행판, 가정키 = None, os.path.relpath(os.path.abspath(가정경로), 폴더).replace("\\", "/")
    try:
        진행판 = json.load(io.open(os.path.join(폴더, "진행판.json"), encoding="utf-8"))
    except (OSError, ValueError):
        진행판 = None
    뒤에지을 = _뒤에지을(진행판, 가정키, 지)       # 고침 37회 N23-3. 같은 회차에서 이 도구 뒤에 다시 지을 산출
    옛기억 = {}
    try:
        옛 = json.load(io.open(os.path.join(raw, "닫힘검사.json"), encoding="utf-8"))
        옛기억 = ((옛.get("신선도") or {}).get("기억") or {}).get("파일") or {}
    except (OSError, ValueError, AttributeError):
        옛기억 = {}
    # 고침 40회 D26-6. 도구가 지을 때 적은 지문. 고침 41회 F27-1: 파일이 있는데 못 읽거나 「파일」 칸이 없으면 지문 무효로 적는다(조용히 종전 길로 가지 않는다)
    지은들, 지은파일무효 = {}, None
    _지p = os.path.join(raw, 지은지문파일)
    if os.path.exists(_지p):
        try:
            _지d = json.load(io.open(_지p, encoding="utf-8"))
        except (OSError, ValueError):
            _지d = None
            try:
                지은파일무효 = "지문 파일 못 읽음(%s)" % ("빈 파일" if os.path.getsize(_지p) == 0 else "깨진 json")
            except OSError:
                지은파일무효 = "지문 파일 못 읽음"
        if 지은파일무효 is None:
            if isinstance(_지d, dict) and isinstance(_지d.get("파일"), dict):
                지은들 = {unicodedata.normalize("NFC", k): v for k, v in _지d["파일"].items()}
            else:
                지은파일무효 = "지문 파일에 「파일」 칸 없음"
    새기억 = {}
    낡음, 사후, 본, 근거, 뒤에지음 = [], [], 0, {}, []
    돌밖, 밖낡음 = _돌기밖설정(), {}                # 고침 38회 N24-4. 돌기 밖 산출의 읽는 칸 · 닫는 길
    본것 = {unicodedata.normalize("NFC", ("%s" % x).replace("\\", "/").split("/")[-1]) for x in 본것 or ()}
    for p in sorted(glob.glob(os.path.join(raw, "*.json"))):
        이름 = os.path.basename(p)
        if 이름 in ("닫힘검사.json", 지은지문파일):
            continue
        try:
            j = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(j, dict):
            continue
        날 = next((j[k] for k in ("만든날", "조회일", "작성", "작성일") if isinstance(j.get(k), str)), None)
        if not 날:
            continue
        본 += 1
        시각낡음 = os.path.getmtime(p) < os.path.getmtime(가정경로) - 60
        지금sha = _파일sha(p)
        판정 = None                                  # True 낡음 · False 새것 · None 아직 모름
        if isinstance(j.get(신호파일.값해시키), str) and 지["값"]:
            판정, 근거[이름] = j[신호파일.값해시키] != 지["값"], "가정값해시"
        입, 단계, 보호, 있음 = _진행판지문(진행판, 가정키, 이름, p, 지금sha) if 진행판 else (None, None, False, False)
        if 판정 is None and 입:
            같 = _진행판지문같나(입, 지)
            if 같 is not None:
                판정, 근거[이름] = (not 같), "진행판:%s" % 단계
        if 판정 is None and _자기지문같나(j, 지):
            판정, 근거[이름] = False, "가정해시"
        # 고침 41회 F27-1 · F27-2. 지문이 무효면 쓰지 않고 까닭을 적는다. 다른 sha 는 손으로 고친 산출과 같아 종전 길로 가되 그 사실을 적는다
        지문항, 지문무효, 지문다름 = None, None, None
        _원항, _설 = 지은들.get(unicodedata.normalize("NFC", 이름)), _돌기밖찾기(돌밖, 이름)
        if 지은파일무효 and _설:
            지문무효 = 지은파일무효
        elif _원항 is not None:
            if isinstance(_원항, dict) and isinstance(_원항.get("sha"), str) and _원항.get("sha") and _원항["sha"] != 지금sha:
                지문다름 = "지문 sha 다름: 지은 뒤 산출이 바뀌어 지문을 쓰지 않음"
            elif isinstance(_원항, dict) and _원항.get("sha") == 지금sha:
                지문무효 = _지문무효까닭(_원항, _설)
                지문항 = None if 지문무효 else _원항
            else:
                지문무효 = "지문 항목 꼴 틀림"
        if 판정 is None and (지문항 or 지문무효 or (진행판 and (보호 or not 있음))):
            # 회차실행이 다시 짓지 않는 산출. 시각은 가정을 같은 내용으로 다시 써도 낡아 보인다. 이 도구가 지난번에 적은 가정 값 해시와 견준다
            # 고침 38회(N24-4). 판단값에 그 도구가 읽는 가정 칸이 있으면 그 칸들의 값 해시로 견준다(안 읽는 칸이 바뀌면 줄이 없다)
            # 고침 39회(판정 25회차 C25-7 · C25-9). 기억의 「지은 때 값」 은 산출이 가정 파일보다 뒤에 쓰였을 때만 지금 가정으로 배운다
            # (가정이 산출 뒤에 바뀌지 않았다는 확실한 근거). 가정이 산출보다 뒤면 옛 기억을 지킨다. 60초 창 안에 가정을 바꿔도 기억이 덮이지 않는다.
            # `--본것` 은 「본 때 값」 을 따로 적는다. 지금 값이 지은 때 값이나 본 때 값과 같으면 줄을 세우지 않는다
            설 = _돌기밖찾기(돌밖, 이름)
            키해 = _읽는칸해시(가정, 지, 설["읽는칸"]) if (설 and isinstance(설.get("읽는칸"), list)) else None
            k = 옛기억.get(이름) if isinstance(옛기억.get(이름), dict) else None
            k = k if (k and k.get("sha") == 지금sha) else None          # 내용이 같은 산출의 기억만 쓴다
            지금값 = {"가정값해시": 지["값"], "읽는칸해시": 키해}
            산출뒤 = os.path.getmtime(p) > os.path.getmtime(가정경로)   # 가정의 마지막 쓰기 뒤에 산출을 썼다
            지은 = 지금값 if 산출뒤 else ({"가정값해시": k.get("가정값해시"), "읽는칸해시": k.get("읽는칸해시")} if k else None)
            if 지은 and not 산출뒤 and 설 and 설.get("읽는칸") and isinstance(지은.get("읽는칸해시"), dict) and _지문무효까닭(지은, 설):
                지은 = None                                 # 고침 41회 F27-2. 무효 지문을 이어받은 기억(빈 사전 · 빈 값)은 쓰지 않는다
            if 지문항:
                # 고침 40회 D26-6. 지은 도구가 적은 지문이 기억 · 시각보다 먼저다(산출을 다시 지은 뒤 닫힘검사 없이 가정을 바꿔도 지은 때 값을 안다)
                지은, 산출뒤 = {"가정값해시": 지문항.get("가정값해시"), "읽는칸해시": 지문항.get("읽는칸해시")}, False
            본때 = k.get("본때") if (k and isinstance(k.get("본때"), dict)) else None
            # 고침 42회 H28-5. 본 때 값은 사람이 본 그 산출에 묶는다. 기억은 산출 sha 가 같을 때만 쓰고, 지은 도구가 지문을 적은 산출이면
            # 지문의 지은때도 같아야 한다(같은 내용으로 다시 지어 sha 가 같아도 다시 지은 산출은 사람이 본 산출이 아니다). 다르면 본 때 값을 버린다
            if 본때 and 지문항 and 본때.get("지은때") != 지문항.get("지은때"):
                본때 = None
            if unicodedata.normalize("NFC", 이름) in 본것:
                판정, 근거[이름] = False, "본것"            # 사람이 보고 그대로 둔다(`--본것`). 지은 때 값은 지킨다
                새기억[이름] = _기억칸(지금sha, 지은, dict(지금값, 지은때=(지문항 or {}).get("지은때")))
            elif 산출뒤:
                판정, 근거[이름] = False, "기억(산출이 가정 뒤)"
                새기억[이름] = _기억칸(지금sha, 지금값, None)
            elif 키해 == {}:
                판정, 근거[이름] = False, "가정 안 읽음"       # 판단값이 가정 칸을 읽지 않는다고 적은 도구
                새기억[이름] = _기억칸(지금sha, 지은 or 지금값, 본때)
            else:
                같, 바뀐, 이행 = _기억견줌(지은, 키해, 지)
                본같 = _기억견줌(본때, 키해, 지)[0] if 본때 else None
                머리 = "지은지문" if 지문항 else "기억"             # 지은 때 값을 도구가 적은 지문에서 얻었나 이 도구의 기억에서 얻었나
                if 같 is None:
                    # 지은 때 값을 모른다(첫 기억 · 산출이 바뀐 뒤 가정이 더 뒤에 쓰임). 배우지 않고 시각으로만 본다
                    # 고침 41회 F27-1. 지문이 무효면 시각으로 보지 않고 줄을 세운다(읽는 칸이 바뀌었을 수 있다). 본 때 값과 같으면 줄이 없다
                    if 본같:
                        판정, 근거[이름] = False, "기억(본 때 값)"
                    elif 지문무효:
                        판정, 근거[이름] = True, "지문 무효"
                    else:
                        판정, 근거[이름] = 시각낡음, "시각(지은 때 값 모름)"
                    바뀐 = None
                elif 같:
                    판정, 근거[이름] = False, "%s(읽는 칸)" % 머리 if 바뀐 is not None else 머리
                elif 본같:
                    판정, 근거[이름] = False, "기억(본 때 값)"
                else:
                    판정, 근거[이름] = True, "%s(읽는 칸)" % 머리 if 바뀐 is not None else 머리
                새기억[이름] = _기억칸(지금sha, 이행 or 지은, 본때)
                if 판정:
                    밖낡음[이름] = (설, 바뀐, ("지문 무효: %s. %s" % (지문무효, "지은 때 읽은 칸 값을 몰라 줄을 세움" if 근거[이름] == "지문 무효" else "기억으로 견줌")) if 지문무효 else 지문다름)
        if 판정 is None:
            판정, 근거[이름] = 시각낡음, "시각"
        if 지문무효 and 근거.get(이름):
            근거[이름] = "%s · 지문 무효(%s)" % (근거[이름], 지문무효) if 근거[이름] != "지문 무효" else "지문 무효(%s)" % 지문무효
        elif 지문다름 and 근거.get(이름):
            근거[이름] = "%s · %s" % (근거[이름], 지문다름)
        if 판정 and 이름 in 뒤에지을:
            뒤에지음.append(이름)
            근거[이름] = "%s · 뒤에 지음:%s" % (근거.get(이름), 뒤에지을[이름])
        elif 판정:
            낡음.append(이름)
        조 = j.get("조회일") if isinstance(j.get("조회일"), str) else None       # 사후 정보는 바깥 자료를 조회한 날로만 본다(도구가 만든 날이 아니다)
        if 조 and 기준일:
            try:
                d = datetime.date.fromisoformat(조[:10])
            except ValueError:
                continue
            if d > 기준일 + datetime.timedelta(days=신선도일수):
                사후.append("%s(%s)" % (이름, d.isoformat()))
    if 낡음:
        글 = "가정 파일이 이 재료보다 새것이다(%s). 가정이 바뀐 뒤 다시 돌리지 않았다(엔진 값을 읽는 도구면 낡은 신호다)" % " · ".join(낡음[:8])
        닫는 = [_닫는길(n, *밖낡음[n]) for n in 낡음 if n in 밖낡음]
        if 닫는:
            글 += ". 회차실행 돌기가 다시 짓지 않는 산출의 닫는 길: " + "; ".join(닫는)
        신("가정 뒤에 안 돌린 도구", "_raw", len(낡음), 0, 글, "참고")
    if 사후:
        신("평가기준일 뒤 자료", "_raw", len(사후), 신선도일수, "평가기준일 %s 보다 %d일 넘게 뒤에 조회한 재료 — %s. 기준일 뒤 정보(사후 정보)가 가정에 섞이지 않았는지 본다" % (기준일, 신선도일수, " · ".join(사후[:6])), "참고")
    return {"본파일": 본, "낡음": 낡음, "사후": 사후, "근거": 근거, "뒤에지음": 뒤에지음,
            "돌기밖낡음": {n: {"바뀐칸": b, "닫는길": _닫는길(n, s, b, w), **({"지문": w} if w else {})} for n, (s, b, w) in 밖낡음.items() if n in 낡음},
            "뒤에지음뜻": "지금 가정으로 이 도구 앞 단계까지 돈 회차에서, 이 도구 뒤 단계가 다시 지을 산출. 낡음 줄에 세지 않는다",
            "기억": {"뜻": "회차실행이 다시 짓지 않는 산출(보호 · 지은 단계 없음)의 내용 해시와 지은 때 가정 값 해시 · 읽는 칸 값 해시(산출이 가정 파일보다 뒤에 쓰였을 때만 배운다. 모르면 null), `--본것` 때의 본때 값. 다음 닫힘검사가 견준다", "파일": 새기억}}


# ────────────────────────────────────────────────────────────── 조립

def 분석(가정, 가정경로=None, 격자=True, 본것=()):
    신호 = []

    def 신(종류, 대상, 값, 문턱, 글, 등급="참고"):
        신호.append({"출처": 출처이름, "종류": 종류, "대상": 대상, "값": 값, "문턱": 문턱, "글": 글, "등급": 등급})
    # 고침 41회 F27-3. 이 결과를 낸 가정의 전체 해시(엔진을 돌리기 전). 자체검사가 지금 가정과 견줘 다르면 옛 신호를 세지 않는다
    가정지문 = {"전체": _가정지문들(가정, 가정경로).get("전체"),
             "뜻": "이 결과를 낸 가정의 전체 해시(가정해시.전체, 글 블록 포함). 자체검사 51 이 지금 가정과 견줘 다르면 옛 신호를 싣지 않고 다시 돌리라는 한 줄을 낸다"}
    try:
        축 = 기간축(가정)
        E = importlib.import_module("dcf엔진")
        R들 = {s: E.계산(가정, s) for s in ("비관", "기준", "낙관")}
    except Exception as e:                           # noqa: BLE001
        return None, "엔진이 가정을 계산하지 못했다 — %s" % ("%s" % e)[:200]
    낸 = {"형식": 형식, "만든날": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "가정": os.path.basename(가정경로) if 가정경로 else None,
         "구조지문": (R들["기준"].get("요약") or {}).get("구조지문"), "가정지문": 가정지문}
    낸["성장출처"] = 성장출처검사(R들, 축, 신)
    낸["효율성장"] = 효율성장검사(R들, 축, 신)
    낸["역사밴드"] = 역사밴드검사(R들, 축, 신)
    낸["단위"] = 단위검사받기(가정경로, 신)
    if 격자:
        try:
            낸["격자"] = 격자검산(가정, 신)
        except Exception as e:                       # noqa: BLE001
            낸["격자"] = {"건너뜀": "격자를 못 냈다 — %s" % ("%s" % e)[:120]}
    else:
        낸["격자"] = {"건너뜀": "--격자없이"}
    낸["신선도"] = 신선도검사(가정, 가정경로, 신, 본것)
    # master check — 이 도구 + 신호 파일 목록의 경보
    raw = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw") if 가정경로 else None
    파일들 = 신호파일.읽기(raw) if raw else []
    파일경보 = {x["이름"]: sum(1 for s in x["신호"] if s.get("등급") == "경보") for x in 파일들 if x["이름"] != "닫힘검사.json"}
    내경보 = sum(1 for s in 신호 if s["등급"] == "경보")
    단위경보 = (낸["단위"].get("경보") or 0) if 낸["단위"].get("있음") else 0
    낸["master"] = {"이도구_경보": 내경보, "신호파일_경보": 파일경보, "신호파일_경보합": sum(파일경보.values()), "단위_경보": 단위경보,
                  "닫힘": 내경보 == 0 and sum(파일경보.values()) == 0,
                  "뜻": "닫힘 = 이 도구의 경보 0 ∧ 신호 파일 경보 0. 자체검사 · 모순 장부 · 15번 판정은 따로다(이 값이 그것을 대신하지 않는다)"}
    낸["신호"] = 신호
    return 낸, ""


def 쓰기(낸, 가정경로, 낼=None):
    p = 낼 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "닫힘검사.json")
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(낸, f, ensure_ascii=False, indent=1, default=str)
    return p


def 표찍기(낸):
    m = 낸["master"]
    print("닫힘검사 — master %s (이 도구 경보 %d · 신호 파일 경보 %d · 단위 경보 %d)" % ("닫힘" if m["닫힘"] else "열림", m["이도구_경보"], m["신호파일_경보합"], m["단위_경보"]))
    for 시, h in (낸["성장출처"] or {}).items():
        if isinstance(h, dict) and "판정" in h:
            print("  성장 출처 %s — %s(Δln 매출 %.3f = 물량 %.3f + 가격 %.3f · Δ마진 %s · ΔCAPEX비율 %s)" % (
                시, h["판정"], h["Δln매출"], h["Δln물량"], h["Δln가격"], ("%+.2f%%p" % (h["Δ영업이익률"] * 100)) if h["Δ영업이익률"] is not None else "-",
                ("%+.2f%%p" % (h["ΔCAPEX비율"] * 100)) if h["ΔCAPEX비율"] is not None else "-"))
    e = 낸["효율성장"]
    if "NOPLAT성장률" in e:
        print("  효율 성장 — NOPLAT %.1f%% = 재투자율 %.2f × ROIC %.1f%%(%.1f%%) + 효율 %.1f%%p(마진 %s · 회전 %s)" % (
            e["NOPLAT성장률"] * 100, e["재투자율"], e["기초ROIC"] * 100, e["펀더멘털성장"] * 100, e["효율성장항"] * 100,
            ("%+.1f%%/년" % (e["마진개선률_연"] * 100)) if e["마진개선률_연"] is not None else "-", ("%+.1f%%/년" % (e["회전개선률_연"] * 100)) if e["회전개선률_연"] is not None else "-"))
    for 이름, b in 낸["역사밴드"].items():
        if "실적범위" in b:
            print("  역사 밴드 %s — 실적 %.3f~%.3f · 밖 %s · 멀리 %s" % (이름, b["실적범위"][0], b["실적범위"][1], b["밖"] or "-", b["멀리"] or "-"))
    g = 낸.get("격자") or {}
    for k in ("표1", "표2"):
        if k in g:
            print("  격자 %s 가운데 %s (주당 %s)" % (k, g[k].get("가운데"), g.get("주당가치")))
    for s in 낸["신호"]:
        print("  [%s] %s — %s: %s" % (s["등급"], s["종류"], s["대상"], s["글"]))


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description=__doc__.split("\n")[0])
    ap.add_argument("가정")
    ap.add_argument("--낼")
    ap.add_argument("--격자없이", action="store_true")
    ap.add_argument("--본것", action="append", default=[], metavar="산출이름",
                    help="회차실행이 다시 짓지 않는 _raw 산출을 사람이 보고 그대로 둔다(기억에 본 때 값을 더하고 지은 때 값은 지킨다). 여러 번 줄 수 있다")
    a = ap.parse_args()
    if not os.path.exists(a.가정):
        print("가정 파일이 없다: %s" % a.가정)
        return 입력오류
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except ValueError as e:
        print("가정 JSON 파손 — %s" % e)
        return 입력오류
    낸, 까 = 분석(가정, a.가정, 격자=not a.격자없이, 본것=a.본것)
    if 낸 is None:
        print("입력 오류 — %s" % 까)
        return 입력오류
    print("→ %s" % 쓰기(낸, a.가정, a.낼))
    표찍기(낸)
    return 발견 if 낸["master"]["이도구_경보"] else 통과


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    sys.exit(main())
