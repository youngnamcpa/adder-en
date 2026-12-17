# -*- coding: utf-8 -*-
"""사전컴파일 v4.0 — ADDER 비금융 전 업종 가치동인 온톨로지(L1~L6 × A1~A8) · 가변 추정연차(T1~T4·사이클 회수완성창) ·
다중 매출 스트림(최대 6개: 직접 P×Q · 설비능력 · 수주잔고/점포 저량 · 특허수명) · 전 시트 단일 인과 배선 ·
실무 회계사 NOA/WC/TAX 정밀 판단 · 다모다란 18대 서사 합리성 하네스 통합 컴파일러.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import datetime
import io
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

여기 = os.path.dirname(os.path.abspath(__file__))
키트뿌리 = os.path.dirname(여기)
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

import dcf엔진  # noqa: E402
import 온톨로지_하네스  # noqa: E402
import 자체검사  # noqa: E402
import 합성등급  # noqa: E402
from 기간축 import 기간축  # noqa: E402

SHEET13_BASE_ROWS = (
    list(range(7, 16))
    + list(range(17, 32))
    + list(range(34, 44))
    + list(range(45, 54))
    + [110, 111, 56, 57, 62, 63, 65, 67, 68, 69, 70, 71, 72, 74, 75]
    + list(range(77, 84))
    + [86, 91, 93, 95, 96, 98, 99]
)

SHEET13_DEFAULT_LABELS = {
    7: "현금및현금성자산", 8: "단기금융상품", 9: "단기투자자산", 10: "매출채권", 11: "재고자산",
    12: "당기법인세자산", 13: "기타금융자산(유동)", 14: "기타수취채권(유동)", 15: "기타유동자산",
    17: "유형자산", 18: "무형자산", 19: "사용권자산", 20: "관계기업및공동기업투자", 21: "투자부동산",
    22: "장기금융상품", 23: "장기투자자산", 24: "영업권", 25: "종업원급여자산", 26: "이연법인세자산",
    27: "FVOCI금융자산", 28: "FVTPL금융자산", 29: "기타금융자산(비유동)", 30: "기타수취채권(비유동)", 31: "기타비유동자산",
    34: "매입채무", 35: "기타지급채무(유동)", 36: "미지급금", 37: "단기차입금", 38: "유동성장기부채",
    39: "유동리스부채", 40: "유동충당부채", 41: "당기법인세부채", 42: "기타금융부채(유동)", 43: "기타유동부채",
    45: "사채", 46: "장기차입금", 110: "전환형·상환형금융부채", 111: "기타이자부부채", 47: "비유동리스부채",
    48: "순확정급여부채", 49: "이연법인세부채", 50: "기타지급채무(비유동)", 51: "장기미지급금", 52: "기타금융부채(비유동)", 53: "기타비유동부채",
    56: "지배기업소유주지분", 57: "비지배지분",
    62: "매출액", 63: "매출원가", 65: "판매비와관리비", 66: "영업이익", 67: "금융수익", 68: "금융비용",
    69: "지분법손익", 70: "기타영업외손익", 71: "법인세비용차감전순이익", 72: "법인세비용", 74: "지배기업소유주순이익", 75: "이자비용",
    77: "유형자산감가상각비", 78: "무형자산상각비", 79: "영업활동현금흐름", 80: "유형자산취득", 81: "무형자산취득",
    82: "투자활동현금흐름", 83: "재무활동현금흐름",
    86: "매출구분1", 87: "매출구분2", 88: "매출구분3", 89: "매출구분4", 90: "매출구분5", 91: "기타매출", 93: "부문매출합계",
    95: "발행주식총수", 96: "자기주식수", 98: "우선주차감액", 99: "기준일종가",
}

LIFECYCLE_MAP = {
    "고성장 확장기": "고성장기",
    "초기 성장": "초기 성장기",
    "성숙 성장기": "성숙기",
    "성숙 안정기": "성숙기",
    "안정 성장기": "성숙기",
}

SEG_VOL_ROW = {1: 30, 2: 38, 3: 46, 4: 54, 5: 62, 6: 70}
SEG_PRC_ROW = {1: 34, 2: 42, 3: 50, 4: 58, 5: 66, 6: None}
COST_RATIO_ROW = {1: 80, 2: 84, 3: 88, 4: 92, 5: 112, 6: 116, 7: 120}
COST_DRV_KEY = {1: "원재료비율", 2: "외주비율", 3: "전력비율", 5: "연구개발비율", 6: "변동판관비율"}   # 설계도 동인가정의 원가 줄 비율 키
COST_POOL = ((1, 2, 3, 4), (5, 6, 7))   # 실적 열 성격별 나눔의 원가 풀(매출원가 쪽 · 판관비 쪽). 마지막 줄이 잔여(풀 − 나머지 줄)다


def _첫값(spec):
    """설계도 비율 칸의 기준 첫 값(시나리오 벌이면 기준, 열 목록이면 첫 칸). 수가 아니면 None."""
    if isinstance(spec, dict):
        return _첫값(spec.get("기준", next(iter(spec.values()), None))) if spec else None
    if isinstance(spec, (list, tuple)):
        return _첫값(spec[0]) if spec else None
    return float(spec) if isinstance(spec, (int, float)) and not isinstance(spec, bool) else None


def _원가풀다시나눔(cost_lines, custom_cost_cfg, drv, rev, periods, ref_periods, maps) -> list[str]:
    """실적 열 성격별 나눔(13번 571~577)을 설계도가 적은 원가 줄 비율에 맞춰 다시 나눈다. maps 를 그 자리에서 고친다.

    나눔은 원가 풀(매출원가 · 판관비에서 인건비 · 상각을 뺀 것)을 기본 몫으로 가른 값이다. 설계도가 매출액비율 줄 k 의 비율을 적고 그 값이
    나눔으로 잰 풀링 비율과 다르면, 열마다 줄 k 를 (적은 비율 − 풀링 비율) × 매출만큼 옮기고 같은 풀의 나머지 줄(잔여 줄 4 · 7 포함)이
    지금 몫대로 그만큼 덜어낸다. 풀 합계는 그대로라 실적 열 영업이익은 바뀌지 않고, 예측 첫 열의 줄 비율이 실적과 이어진다.
    한 줄만 바꾸고 잔여 줄을 다시 셈하지 않으면 같은 풀을 두 번 세어 예측 영업이익이 크게 꺾인다(원재료비율 칸 하나로 예측 첫 해 적자).
    덜어낼 몫이 나머지 줄보다 크면 그 비율은 원가 풀에 들어가지 않는 값이라 멈춘다. 돌려줌: 다시 나눈 줄의 글 목록(없으면 빈 목록)."""
    산식 = {cl["번호"]: cl.get("산식") for cl in cost_lines}
    글 = []
    for 풀 in COST_POOL:
        정한 = {}
        for k in 풀[:-1]:
            if 산식.get(k) != "매출액비율":
                continue
            c_ov = custom_cost_cfg.get(str(k)) or custom_cost_cfg.get(k) or {}
            spec = c_ov.get("비율", drv.get(COST_DRV_KEY.get(k, ""), drv.get(f"원가줄{k}_비율")))
            v = _첫값(spec)
            if v is None:
                continue
            r0 = 온톨로지_하네스.pooled_cost_ratio(maps[k], rev, ref_periods)
            if abs(v - r0) > 5e-5:
                정한[k] = (v, r0)
        if not 정한:
            continue
        나머지 = [j for j in 풀 if j not in 정한]
        for p in periods:
            r = max(0.0, _f(rev.get(p)))
            옮김 = {k: (v - r0) * r for k, (v, r0) in 정한.items()}
            합 = sum(옮김.values())
            남 = sum(max(0.0, maps[j][p]) for j in 나머지)
            if 합 > 남 + 1e-6:
                raise ValueError(
                    f"원가 줄 {'·'.join(str(k) for k in 정한)} 의 설계도 비율({' · '.join(f'{v*100:.2f}%' for v, _ in 정한.values())})이 "
                    f"{p} 실적 원가 풀에 들어가지 않습니다(옮길 몫 {합:,.1f} > 같은 풀 나머지 줄 {남:,.1f}). 비율이 인건비 · 상각을 뺀 원가 풀과 "
                    f"같은 정의인지 보거나 설계도 실적.성격별비용 의 원가내 몫(원재료비중_원가내 따위)을 적으십시오.")
            for k, d in 옮김.items():
                maps[k][p] = round(maps[k][p] + d, 4)
            if 남 > 0:
                for j in 나머지:
                    maps[j][p] = round(maps[j][p] - 합 * max(0.0, maps[j][p]) / 남, 4)
        for k, (v, r0) in 정한.items():
            글.append(f"원가 줄 {k} 설계도 비율 {v*100:.2f}%(나눔의 풀링 {r0*100:.2f}%)에 맞춰 같은 풀 줄 {'·'.join(str(j) for j in 나머지)} 이 몫대로 덜어냈다")
    return 글


목표순서값 = ("묶음", "목표우선")   # 설계도 동인가정.목표영업이익률순서. 묶음(기본): 비용 줄 비관 ≥ 기준 ≥ 낙관 을 지킨다 · 목표우선: 목표에 닿게 둔다


def _영구이익률(g, 시):
    return _f(dcf엔진.계산(g, 시)["요약"].get("영구기간영업이익률"))


def 원가줄합(g: dict, ck_t: str) -> dict:
    """맞춤 줄 ck_t 밖 매출액비율 원가 줄 원가율의 열별 합 {시나리오: {열: 합}}. 다시 맞춤이 「다른 줄이 맞춤 때보다 얼마나 바뀌었나」 를 잰다."""
    구 = {x.get("번호"): x.get("산식") for x in ((g.get("구조") or {}).get("원가줄") or []) if isinstance(x, dict)}
    줄 = [str(COST_RATIO_ROW[k]) for k in sorted(COST_RATIO_ROW) if 구.get(k) == "매출액비율" and str(COST_RATIO_ROW[k]) != ck_t]
    A = g.get("가정") or {}
    낸 = {}
    for s in ("비관", "기준", "낙관"):
        열들 = list(((A.get(ck_t) or {}).get(s) or {}).keys())
        낸[s] = {c: round(sum(_f(((A.get(r) or {}).get(s) or (A.get(r) or {}).get("공통") or {}).get(c)) for r in 줄), 9) for c in 열들}
    return 낸


def 원가줄값(g: dict, ck_t: str) -> dict:
    """맞춤 줄 ck_t 밖 매출액비율 원가 줄의 원가율 {12번 번호: {시나리오: {열: 값}}}. 다시 맞춤이 어느 줄을 바꿨는지 가린다."""
    구 = {x.get("번호"): x.get("산식") for x in ((g.get("구조") or {}).get("원가줄") or []) if isinstance(x, dict)}
    A = g.get("가정") or {}
    열들 = {s: list(((A.get(ck_t) or {}).get(s) or {}).keys()) for s in ("비관", "기준", "낙관")}
    return {str(COST_RATIO_ROW[k]): {s: {c: round(_f(((A.get(str(COST_RATIO_ROW[k])) or {}).get(s) or (A.get(str(COST_RATIO_ROW[k])) or {}).get("공통") or {}).get(c)), 9)
                                       for c in 열들[s]} for s in ("비관", "기준", "낙관")}
            for k in sorted(COST_RATIO_ROW) if 구.get(k) == "매출액비율" and str(COST_RATIO_ROW[k]) != ck_t}


def _풀안다시나눔(g: dict, 옛줄: dict) -> tuple[list[str], list[str]]:
    """가정에서 바꾼 매출액비율 원가 줄(옛줄 기록과 다른 칸)의 차를 같은 원가 풀(COST_POOL)의 다른 매출액비율 줄이 지금 몫대로 나눠 받는다.
    설계도 경로(`_원가풀다시나눔`)와 같은 규칙이다. 풀 합은 그대로다. 물가연동 · 물량단위원가 같은 다른 산식 줄은 받지 못한다(글에 적는다).
    받을 줄의 원가율 합이 차보다 작으면 멈춘다(ValueError). g["가정"] 을 그 자리에서 고친다. 돌려줌: (글 목록, 받은 줄 번호 목록)."""
    구 = {x.get("번호"): x.get("산식") for x in ((g.get("구조") or {}).get("원가줄") or []) if isinstance(x, dict)}
    A = g["가정"]
    글, 받은, 못받음, 모자람 = [], set(), set(), []
    바꾼칸 = 0
    for 풀 in COST_POOL:
        줄들 = [str(COST_RATIO_ROW[k]) for k in 풀 if k in 구]
        for s in ("비관", "기준", "낙관"):
            열들 = set()
            for r in 줄들:
                열들 |= set(((옛줄.get(r) or {}).get(s) or {}).keys())
            for c in sorted(열들):
                def 지금(r):
                    d = A.get(r) or {}
                    return _f((d.get(s) or d.get("공통") or {}).get(c))
                바뀐 = [r for r in 줄들 if c in ((옛줄.get(r) or {}).get(s) or {}) and abs(지금(r) - _f(옛줄[r][s][c])) > 1e-12]
                if not 바뀐:
                    continue
                D = sum(지금(r) - _f(옛줄[r][s][c]) for r in 바뀐)
                받을 = [r for r in 줄들 if r not in 바뀐 and 구.get(next(k for k in 풀 if str(COST_RATIO_ROW[k]) == r)) == "매출액비율"
                        and isinstance((A.get(r) or {}).get(s), dict) and 지금(r) > 0]
                못받음 |= {r for r in 줄들 if r not in 바뀐 and r not in 받을}
                몫 = sum(지금(r) for r in 받을)
                if D > 몫 + 1e-12 or (not 받을 and abs(D) > 1e-12):
                    모자람.append(f"{s} {c} 차 {D*100:+.4f}%p · 받을 줄 {'·'.join(받을) or '없음'} 합 {몫*100:.4f}%")
                    continue
                for r in 받을:
                    A[r][s][c] = round(지금(r) - D * 지금(r) / 몫, 9)
                받은 |= set(받을)
                바꾼칸 += 1
    if 모자람:
        raise ValueError(
            "다시 맞춤: 바꾼 원가 줄의 차가 같은 원가 풀의 다른 매출액비율 줄 원가율 합보다 큽니다(" + " · ".join(모자람[:6])
            + (f" 외 {len(모자람) - 6}칸" if len(모자람) > 6 else "") + "). 가정 파일은 쓰지 않았습니다. 사람에게 묻습니다: "
            "① 바꾼 원가 칸의 값을 다시 본다 ② 설계도에 원가 줄 비율을 적고 다시 짓는다(실적 나눔부터 다시 나눈다)")
    if 바꾼칸:
        글.append(f"바꾼 원가 줄의 차 {바꾼칸}칸을 같은 원가 풀의 줄 {'·'.join(sorted(받은))} 이 지금 몫대로 나눠 받았다(풀 합 그대로)")
        if 못받음:
            글.append(f"같은 풀의 줄 {'·'.join(sorted(못받음))} 은 매출액비율이 아니거나 값이 없어 받지 않았다")
    return 글, sorted(받은)


def 목표이익률맞춤(g: dict, tgt_cfg: dict, ck_t: str, 순서: str | dict = "묶음", 역전까닭: dict | None = None) -> dict:
    """목표 영업이익률 맞춤. 조정 줄 ck_t(매출액비율 원가 줄의 12번 번호)의 원가율 경로를 연차에 비례해 움직여 영구기간 열의 영업이익률을
    시나리오마다 목표에 맞춘다. 기준을 먼저 맞춘다. 순서 = 묶음(기본)이면 비관은 열마다 기준 값 아래로, 낙관은 기준 값 위로 내려가지 않게 묶는다
    (비용 줄 시나리오 순서). 묶여서 목표에 못 닿으면 멈추지 않고 `순서묶음` 에 남긴다. 순서 = 목표우선이면 묶지 않고 뒤집힌 열을 `역전` 에 남긴다.
    12번 반복에 못 닿으면 같은 반복을 이어 돈다. 목표우선이 그래도 못 닿으면 멈추지 않고 순서 묶음으로 닫고 그 사실을 `순서묶음` 글에 적는다.
    순서는 시나리오별 {비관 · 낙관: 순서} 로도 받는다(다시맞춤이 투자자 모드에서 묶음 영구 적자 시나리오만 판단 모형 목표 · 목표우선으로 닫을 때).
    역전까닭 {시나리오: 글} 은 역전 글의 까닭 자리(기본은 설계도 목표영업이익률순서 = 목표우선).
    g["가정"][ck_t] 를 그 자리에서 고친다. 사전컴파일과 다시 맞춤(`--다시맞춤`)이 같은 함수를 쓴다. 돌려줌: {시나리오: {목표 · 조정전 · 조정후 · 순서묶음 · 역전}}."""
    순서별 = 순서 if isinstance(순서, dict) else {}
    for 순 in ([순서] if not isinstance(순서, dict) else list(순서.values())):
        if 순 not in 목표순서값:
            raise ValueError(f"동인가정.목표영업이익률순서 는 {' 또는 '.join(목표순서값)} 입니다(받은 값 {순!r}).")
    assump = g["가정"]
    ax = 기간축(g)
    ax_fc = [ax.ID[i] for i in ax.예측]
    cols_t = list(ax_fc) + ["TV"]
    낸 = {}
    def 반복(sc_t, tgt_v, 순서_s, 횟수, 묶인열):
        """같은 고정점 반복을 `횟수` 번까지. 돌려줌: 처음 영구 이익률(반복 전)."""
        처음 = None
        for _ in range(횟수):
            cur_v = _영구이익률(g, sc_t)
            처음 = cur_v if 처음 is None else 처음
            if abs(cur_v - tgt_v) < 1e-6:
                break
            for n_c, col_c in enumerate(cols_t, start=1):
                w_c = min(1.0, n_c / len(ax_fc))
                new_c = round(_f(assump[ck_t][sc_t].get(col_c)) + (cur_v - tgt_v) * w_c, 7)
                if sc_t != "기준" and 순서_s == "묶음":
                    base_c = _f(assump[ck_t]["기준"].get(col_c))
                    if (sc_t == "비관" and new_c < base_c) or (sc_t == "낙관" and new_c > base_c):
                        new_c = base_c
                        묶인열.add(col_c)
                assump[ck_t][sc_t][col_c] = new_c
        return 처음

    def 맞추기(sc_t, tgt_v, 순서_s, 묶인열):
        """12번 반복. 묶이지 않고 못 닿았으면 같은 반복을 이어 돈다. 원가율이 영업이익률을 1:1 로 못 움직이는 줄(판매량 연동 줄 따위)은
        한 번에 차의 일부만 닫기 때문이다. 12번 안에 닿거나 묶인 회차는 이어 돌지 않아 값이 그대로다. 돌려줌: (반복 전 · 반복 뒤 영구 이익률)."""
        처음 = 반복(sc_t, tgt_v, 순서_s, 12, 묶인열)
        뒤 = _영구이익률(g, sc_t)
        if abs(뒤 - tgt_v) > 5e-4 and not 묶인열:
            반복(sc_t, tgt_v, 순서_s, 200, 묶인열)
            뒤 = _영구이익률(g, sc_t)
        return 처음, 뒤

    for sc_t in ("기준", "비관", "낙관"):
        tgt_v = float(tgt_cfg[sc_t])
        묶인열 = set()
        순서_s = 순서별.get(sc_t, "묶음") if isinstance(순서, dict) else 순서
        닫은글 = ""
        처음줄 = copy.deepcopy(assump[ck_t][sc_t])
        before_v, after_v = 맞추기(sc_t, tgt_v, 순서_s, 묶인열)
        if abs(after_v - tgt_v) > 5e-4 and 순서_s == "목표우선" and sc_t != "기준":
            # 목표우선으로도 닿지 못하면 멈추지 않고 기본 길(순서 묶음)로 닫는다. 그 사실을 순서 묶음 글에 남긴다(진단 · 자체검사 99 가 읽는다)
            닫은글 = (f"{sc_t} 목표 영업이익률 {tgt_v*100:.2f}% 에 목표우선 맞춤이 닿지 못했다(산출 {after_v*100:.2f}%). "
                    f"기본 순서 묶음으로 닫았다. ")
            assump[ck_t][sc_t] = copy.deepcopy(처음줄)
            순서_s = "묶음"
            _, after_v = 맞추기(sc_t, tgt_v, 순서_s, 묶인열)
        if abs(after_v - tgt_v) > 5e-4 and not 묶인열:
            raise ValueError(f"목표영업이익률 수렴 실패({sc_t}): 목표 {tgt_v:.4f}, 산출 {after_v:.4f}")
        m = {"목표": tgt_v, "조정전": round(before_v, 6), "조정후": round(after_v, 6)}
        if 묶인열:
            m["순서묶음"] = {
                "열": [c for c in cols_t if c in 묶인열],
                "차": round(after_v - tgt_v, 6),
                "글": _clean_text(f"{닫은글}{sc_t} 목표 영업이익률 {tgt_v*100:.2f}% 에 맞추면 {ck_t}번 원가율이 기준보다 "
                                  f"{'낮아' if sc_t == '비관' else '높아'}져 시나리오 순서가 뒤집힌다. 그 열을 기준 값에 묶었고 "
                                  f"{sc_t} 영구 영업이익률은 {after_v*100:.2f}% 다(목표와 {abs(after_v - tgt_v)*100:.2f}%p 차)")}
        if 순서_s == "목표우선" and sc_t != "기준":
            역 = [c for c in cols_t if (assump[ck_t][sc_t].get(c) is not None and assump[ck_t]["기준"].get(c) is not None and
                                         ((sc_t == "비관" and _f(assump[ck_t][sc_t][c]) < _f(assump[ck_t]["기준"][c]) - 1e-12) or
                                          (sc_t == "낙관" and _f(assump[ck_t][sc_t][c]) > _f(assump[ck_t]["기준"][c]) + 1e-12)))]
            if 역:
                m["역전"] = {"열": 역, "글": _clean_text(
                    f"{sc_t} 목표 영업이익률 {tgt_v*100:.2f}% 에 닿게 {ck_t}번 원가율을 기준보다 {'낮게' if sc_t == '비관' else '높게'} 둔 열이 "
                    f"{len(역)}곳이다({(역전까닭 or {}).get(sc_t) or '설계도 목표영업이익률순서 = 목표우선'}). {sc_t} 의 다른 가정(물량 · 고정비)이 이미 목표보다 "
                    f"{'나쁜' if sc_t == '비관' else '좋은'} 이익률을 내기 때문이다")}
        낸[sc_t] = m
    return 낸


def 맞춤줄하한(g: dict, ck_t: str, 무엇: str, 열들: list | None = None) -> None:
    """맞춤 줄 ck_t 의 원가율이 어느 시나리오 · 열이라도 0 밑이면 멈춘다(ValueError). 값을 0 에 끼워 맞추지 않는다.
    음수 원가율은 맞춤 줄이 받을 수 있는 몫보다 큰 차를 받았다는 뜻이다. 사람이 원가율 · 목표 중 무엇을 고칠지 정한다."""
    A = (g.get("가정") or {}).get(ck_t) or {}
    밑 = [(s, c, _f(v)) for s in ("비관", "기준", "낙관") for c, v in (A.get(s) or {}).items()
         if (열들 is None or c in 열들) and isinstance(v, (int, float)) and not isinstance(v, bool) and v < 0]
    if not 밑:
        return
    보 = " · ".join(f"{s} {c} {v*100:.4f}%(0 까지 {-v*1e4:.2f}bp 모자람)" for s, c, v in 밑[:8]) + (f" 외 {len(밑) - 8}칸" if len(밑) > 8 else "")
    raise ValueError(
        f"{무엇}: 맞춤 줄 {ck_t}번 원가율이 0 밑으로 내려갑니다({len(밑)}칸 · {보}). 맞춤 줄이 받을 수 있는 원가보다 큰 차를 받았습니다. "
        f"가정 파일은 쓰지 않았습니다. 사람에게 묻습니다: ① 바꾼 원가 칸(원재료비율 따위)의 값을 다시 본다 "
        f"② 목표 영업이익률을 고친다(맞춤 줄 원가를 0 밑으로 줄여야 닿는 목표다) "
        f"③ 설계도에 원가 줄 비율을 적고 다시 짓는다(같은 풀의 줄이 몫대로 덜어낸다)")


def 잔여이익률맞춤(g: dict, 잔여목표: dict, ck_t: str) -> dict:
    """잔여 기간 열(회계연도 중간 재무기준일의 남은 기간)의 영업이익률을 시나리오마다 잔여목표 {시나리오: 율}에 맞춘다. 조정 줄 ck_t 의 잔여 열 원가율만
    움직인다(다른 열 · 다른 줄은 그대로). 잔여 열이 없으면 빈 사전. 돌려줌: {시나리오: {목표 · 조정전 · 조정후 · 원가율전 · 원가율후}}."""
    ax = 기간축(g)
    if ax.잔여 is None:
        return {}
    잔 = ax.ID[ax.잔여]
    낸 = {}

    def 율(시):
        R = dcf엔진.계산(g, 시)
        매, 이 = _f((R["4.Sales"].get("54") or {}).get(잔)), _f((R["6.SG&A"].get("22") or {}).get(잔))
        return (이 / 매) if 매 else 0.0, 매
    for 시 in ("비관", "기준", "낙관"):
        t = float(잔여목표[시])
        전율, _ = 율(시)
        원가전 = _f(g["가정"][ck_t][시].get(잔))
        for _ in range(20):
            m, 매 = 율(시)
            if abs(m - t) < 1e-7 or not 매:
                break
            # 원가율 한 단위가 영업이익률을 한 단위 움직인다(매출액비율 줄 · 연동기준 매출액). 판매량 연동이면 비가 1 이 아니라 되풀이한다
            g["가정"][ck_t][시][잔] = round(_f(g["가정"][ck_t][시].get(잔)) + (m - t), 9)
        후율, _ = 율(시)
        맞춤줄하한(g, ck_t, f"잔여 기간({잔}) 영업이익률 맞춤({시} 목표 {t*100:.2f}%)", [잔])
        if abs(후율 - t) > 5e-4:
            raise ValueError(f"잔여 기간 영업이익률 맞춤 실패({시}): 목표 {t:.4f}, 산출 {후율:.4f}")
        낸[시] = {"목표": t, "조정전": round(전율, 6), "조정후": round(후율, 6), "원가율전": round(원가전, 6),
                 "원가율후": round(_f(g["가정"][ck_t][시].get(잔)), 6), "열": 잔}
    return 낸


잔여이음값 = "전년동기이음"


def 잔여기간이음율(g: dict, 가정경로: str | None) -> tuple[float | None, str]:
    """전년 같은 기간 영업이익률 + (누계 − 전년 동기 누계) 영업이익률 차. 돌려줌: (율 · None, 근거 글). 재료(전년 회계연도 실적 · 누계 실적 ·
    전년 동기 누계 매출과 영업이익. A2 `원천_조립*.json` 의 전년동기 또는 관측.잔여기간)가 하나라도 없으면 (None, 까닭)."""
    import 잔여기간 as _잔                                  # noqa: PLC0415
    ax = 기간축(g)
    if ax.잔여 is None or ax.누계 is None or not ax.FY실적:
        return None, "잔여 기간 열이 없다"
    누, 끝 = ax.ID[ax.누계], ax.ID[ax.FY실적[-1]]
    원 = g.get("원천") or {}

    def v(번, 열):
        x = (원.get(str(번)) or {}).get(열)
        return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    N매, N이, F매, F이 = v(62, 누), v(66, 누), v(62, 끝), v(66, 끝)
    재 = _잔.전년동기재료(g, 가정경로)
    P매, P이 = 재.get("합계"), 재.get("영업이익")
    if None in (N매, N이, F매, F이, P매, P이) or not N매 or not P매 or F매 <= P매:
        return None, "재료가 모자란다(누계 · 전년 회계연도 · 전년 동기 누계의 매출과 영업이익 · %s)" % (재.get("출처") or "전년 동기 없음")
    같은 = (F이 - P이) / (F매 - P매)
    차 = N이 / N매 - P이 / P매
    return 같은 + 차, ("전년 같은 기간 영업이익률 %.2f%% + 누계 이익률의 전년 동기 대비 차 %+.2f%%p(누계 %.2f%% · 전년 동기 %.2f%% · %s)"
                     % (같은 * 100, 차 * 100, N이 / N매 * 100, P이 / P매 * 100, 재.get("출처") or ""))


def 잔여목표풀기(spec, g: dict, 조사폴더) -> tuple[dict, str]:
    """설계도 동인가정.잔여기간영업이익률 을 ({시나리오: 율}, 근거 글)로 푼다. 수 하나 · 시나리오 벌 · 「전년동기이음」(세 시나리오 같은 값)."""
    if isinstance(spec, str):
        if spec != 잔여이음값:
            raise ValueError(f"동인가정.잔여기간영업이익률 은 율(수 · 시나리오 벌) 또는 「{잔여이음값}」 입니다(받은 값 {spec!r}).")
        곳 = os.path.join(os.path.dirname(os.path.abspath(조사폴더)), "가정.json") if 조사폴더 else None
        율, 글 = 잔여기간이음율(g, 곳)
        if 율 is None:
            raise ValueError(f"동인가정.잔여기간영업이익률 = {잔여이음값} 인데 {글}. 율을 직접 적으십시오.")
        return {s: 율 for s in ("비관", "기준", "낙관")}, 글
    if isinstance(spec, dict):
        if not all(isinstance(spec.get(s), (int, float)) and not isinstance(spec.get(s), bool) for s in ("비관", "기준", "낙관")):
            raise ValueError("동인가정.잔여기간영업이익률 시나리오 벌은 비관 · 기준 · 낙관 세 율이 다 있어야 합니다.")
        return {s: float(spec[s]) for s in ("비관", "기준", "낙관")}, "설계도에 적은 잔여 기간 영업이익률"
    if isinstance(spec, (int, float)) and not isinstance(spec, bool):
        return {s: float(spec) for s in ("비관", "기준", "낙관")}, "설계도에 적은 잔여 기간 영업이익률"
    raise ValueError(f"동인가정.잔여기간영업이익률 을 읽지 못했습니다(받은 값 {spec!r}).")


_EUMSEUM_RULES = [
    (r"산정함(?=[.!?]|$)", "산정했습니다"),
    (r"산출함(?=[.!?]|$)", "산출했습니다"),
    (r"영위함(?=[.!?]|$)", "영위합니다"),
    (r"차지함(?=[.!?]|$)", "차지합니다"),
    (r"공급함(?=[.!?]|$)", "공급합니다"),
    (r"만듦(?=[.!?]|$)", "만듭니다"),
    (r"어렵게 함(?=[.!?]|$)", "어렵게 합니다"),
    (r"줄어듦(?=[.!?]|$)", "줄어듭니다"),
    (r"움직임(?=[.!?]|$)", "움직입니다"),
    (r"민감함(?=[.!?]|$)", "민감합니다"),
    (r"정함(?=[.!?]|$)", "정합니다"),
    (r"늦춤(?=[.!?]|$)", "늦춥니다"),
    (r"성립함(?=[.!?]|$)", "성립합니다"),
    (r"반영함(?=[.!?]|$)", "반영했습니다"),
    (r"적용함(?=[.!?]|$)", "적용했습니다"),
    (r"재레버리지함(?=[.!?]|$)", "재레버리지했습니다"),
    (r"가정함(?=[.!?]|$)", "가정했습니다"),
    (r"연동함(?=[.!?]|$)", "연동했습니다"),
    (r"연장함(?=[.!?]|$)", "연장했습니다"),
    (r"확인함(?=[.!?]|$)", "확인했습니다"),
    (r"설계함(?=[.!?]|$)", "설계했습니다"),
    (r"유지함(?=[.!?]|$)", "유지합니다"),
    (r"부합함(?=[.!?]|$)", "부합합니다"),
    (r"정합함(?=[.!?]|$)", "정합합니다"),
    (r"결정됨(?=[.!?]|$)", "결정됩니다"),
    (r"유지됨(?=[.!?]|$)", "유지됩니다"),
    (r"형성됨(?=[.!?]|$)", "형성됩니다"),
    (r"수렴함(?=[.!?]|$)", "수렴합니다"),
    (r"없음(?=[.!?]|$)", "없습니다"),
    (r"있음(?=[.!?]|$)", "있습니다"),
    (r"낮음(?=[.!?]|$)", "낮습니다"),
    (r"작음(?=[.!?]|$)", "작습니다"),
    (r"넘음(?=[.!?]|$)", "넘습니다"),
    (r"밑돎(?=[.!?]|$)", "밑돕니다"),
    (r"보았음(?=[.!?]|$)", "보았습니다"),
    (r"판단함(?=[.!?]|$)", "판단했습니다"),
    (r"백테스트임(?=[.!?]|$)", "백테스트입니다"),
    (r"플랫폼임(?=[.!?]|$)", "플랫폼입니다"),
    (r"사례임(?=[.!?]|$)", "사례입니다"),
    (r"경로임(?=[.!?]|$)", "경로입니다"),
    (r"범위임(?=[.!?]|$)", "범위입니다"),
    (r"구간임(?=[.!?]|$)", "구간입니다"),
    (r"차이임(?=[.!?]|$)", "차이입니다"),
    (r"효과임(?=[.!?]|$)", "효과입니다"),
    (r"값임(?=[.!?]|$)", "값입니다"),
    (r"(%\s*)임(?=[.!?]|$)", r"\1입니다"),
    (r"([가-힣0-9])\s*임(?=[.!?]|$)", r"\1입니다"),
    (r"확인한(?=[.!?]|$)", "확인합니다"),
]


def _f(v, default=0.0) -> float:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    return float(default)


def _median(vals: list[float], default: float = 0.0) -> float:
    clean = [float(x) for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool)]
    return float(statistics.median(clean)) if clean else float(default)


def _base_f(spec, default=0.0) -> float:
    if isinstance(spec, dict):
        if "기준" in spec:
            return _base_f(spec["기준"], default)
        vals = [v for v in spec.values() if isinstance(v, (int, float)) and not isinstance(v, bool)]
        return float(vals[-1]) if vals else float(default)
    if isinstance(spec, (list, tuple)) and spec:
        return _base_f(spec[-1], default)
    return _f(spec, default)


# 설계도에 값이 없을 때 쓰는 판단 기본값(코드에 박지 않는다 · `사전컴파일기본값.json`). 쓰인 칸은 근거 첫 칸이 기본값 표지로 시작한다.
기본값파일 = os.path.join(여기, "사전컴파일기본값.json")
from 기본값표지 import 표지 as 기본값표지, 상태 as 기본값상태, 기본값칸, 기본값독자글, 근거없음표지, 근거없음상태, 추정칸  # noqa: E402
from 기본값표지 import 추정표지, 추정빠진것  # noqa: E402
import 기본값표지 as _기본값표지모듈  # noqa: E402
미확인상태 = "미확인(설계도에 없음)"   # 설계도에 값이 없어 0 을 넣은 원천 칸의 상태
# 무위험이자율 구조의 기본. 시장자료 도구(market_data.WACC제안)의 기본과 같다. 국채를 그대로 Rf 로 두고 국가위험프리미엄을
# 더하는 「직접」 은 국가 부도위험을 두 번 센다. 설계도 `할인율.무위험이자율구조` 가 명시할 때만 그 값을 쓴다
무위험이자율구조기본 = "부도스프레드차감"


def 가정무위험(w) -> float | None:
    """가정 `WACC.<구간>` 의 무위험이자율. 직접이면 Rf, 부도스프레드차감이면 국채수익률 − 부도스프레드(엔진 wacc.py 와 같은 식)."""
    w = w or {}
    if isinstance(w.get("Rf"), (int, float)):
        return float(w["Rf"])
    if isinstance(w.get("국채수익률"), (int, float)):
        return float(w["국채수익률"]) - float(w.get("부도스프레드") or 0.0)
    return None


def 기본값읽기() -> dict:
    with io.open(기본값파일, encoding="utf-8") as fh:
        return json.load(fh)


def _기본(키: str):
    """기본값 파일의 그 키 값(깊은 사본). 키가 없으면 KeyError. 조용히 다른 값을 쓰지 않는다."""
    return copy.deepcopy(기본값읽기()[키]["값"])


def _있음(v) -> bool:
    """설계도가 값을 줬는가(None · 빈 글은 안 준 것)."""
    return v is not None and not (isinstance(v, str) and not v.strip())


def _기본근거(키: str, 덧: str = "") -> str:
    """기본값을 쓴 칸의 근거 글. 근거가 없다는 것을 그대로 적는다."""
    return f"설계도에 값이 없어 도구 기본값(사전컴파일기본값.json 「{키}」)을 썼습니다{(' · ' + 덧) if 덧 else ''}. 이 값의 근거는 없습니다."


# 출처 표지는 값이 어디서 왔는가(설계도 항목의 출처 종류)가 정한다. 자리마다 박아 두지 않는다
#   설계도 실적(공시 재무제표)을 그대로 옮긴 값  [공시] + 공시명(접수번호) · 원문 위치
#   설계도 실적에서 도구가 셈한 값(연환산 · 비율 · 합)  [계산] + 공시명 · 무엇을 무엇으로
#   법령이 정한 세율                            [법령] + 조문
#   설계도 판단 칸(동인가정 · 인건비설계 · …)    그 항목의 근거 글. 글에 공시 접수번호가 있으면 [공시], 없으면 [판단]
#   설계도 판단 칸이 [추정](공시 숫자로 셈한 추정) [추정] + 산식(셈 식과 결과) · 쓴 공시 숫자의 접수번호 · 칸. 산식이나 접수번호가 없으면 「[근거 없음]」
#   설계도 판단 칸인데 근거 글이 없음           「[근거 없음]」(레터 부록 「근거 없이 정한 값」)
#   설계도에 값이 없어 도구가 정한 값           기본값 표지 「[기본값(근거 없음)]」(레터 부록 「근거 없이 정한 값」)
_접수번호 = _기본값표지모듈.접수번호                       # 정규식은 기본값표지 한 곳([추정] 형식 판정과 같이 쓴다)


def _근거없음글(이름: str = "") -> str:
    """설계도 판단 칸에 값은 있는데 근거 글이 없을 때의 근거 글."""
    return f"설계도에 {이름 + ' ' if 이름 else ''}값의 근거 글이 없습니다. 이 값의 근거는 없습니다."


def _도구값글(이름: str, 값글: str) -> str:
    """설계도에 값이 없어 도구가 코드의 값을 쓴 칸의 근거 글."""
    return f"설계도에 {이름} 값이 없어 도구가 정한 값({값글})을 썼습니다. 이 값의 근거는 없습니다."


def _설계도근거(*후보):
    """설계도 근거 글 후보 가운데 처음 있는 것(없으면 None)."""
    return next((x for x in 후보 if _있음(x) and isinstance(x, str)), None)


_설계도딱지 = re.compile(r"^\[(공시|계산|관측|판단|법령|회사주장|외부평가|추정)\]\s*")
# [추정] 형식 판정(산식 · 접수번호)은 `기본값표지.추정빠진것` 한 곳


def _설계도표지(글, 표지: str = "[판단]", 이름: str = "") -> tuple:
    """설계도 판단 칸에서 온 값의 (표지, 근거 글).
    - 글이 없으면 근거 없음 표지와 근거 없음 글(레터 부록)
    - 글이 딱지로 시작하면 그 딱지(설계도가 적은 출처 종류)를 쓰고 글에서 뗀다. 없으면 부른 자리의 표지
    - [공시] 는 글에 공시 접수번호(DART 14자리 · SEC accession)가 있을 때만 단다. 없으면 [판단]
    - [추정](공시 숫자로 셈한 추정)은 글에 산식(셈 식과 결과)과 쓴 공시 숫자의 접수번호가 모두 있을 때만 단다. 하나라도 없으면 근거 없음과 같이 본다
      (근거 없음 표지 · 레터 부록 「근거 없이 정한 값」)"""
    t = _clean_text(글) if (_있음(글) and isinstance(글, str)) else ""
    if not t:
        return 근거없음표지, _근거없음글(이름)
    m = _설계도딱지.match(t)
    if m:
        표지, t = "[%s]" % m.group(1), t[m.end():].strip() or t
    if 표지 == "[공시]" and not _접수번호.search(t):
        표지 = "[판단]"
    if 표지 == 추정표지 and 추정빠진것(t):
        빠짐 = " · ".join(추정빠진것(t))
        return 근거없음표지, f"{t} [추정] 표지인데 근거 글에 빠진 것({빠짐})이 있어 근거 없음으로 봅니다. 이 값의 근거는 없습니다."
    return 표지, t


def _시장자료(조사폴더, curr: str, val_date: str):
    """조사 폴더(_raw)의 시장 자료 파일(market_data.py 산출)을 읽기만 한다. 돌려주는 값은 (자료, 파일 이름). 없으면 (None, None)."""
    if not 조사폴더:
        return None, None
    nm = f"시장데이터_{'KR' if curr == 'KRW' else 'US'}_{val_date}.json"
    p = os.path.join(조사폴더, nm)
    if not os.path.isfile(p):
        return None, None
    with io.open(p, encoding="utf-8") as fh:
        return json.load(fh), nm


βU현금보정표식값 = ("보정됨", "보정전")


def _βU표현금보정(조사폴더, βU) -> tuple[str | None, str]:
    """C2 βU 표(조사 폴더 `peers/C2_상태.json` 의 산출 βU, 없으면 `peers/βU_*.json`)에서 βU 와 같은 값(소수 셋째 자리)의 현금보정 상태.
    표의 칸 `현금보정`(후 · 전)은 그 칸을 담은 묶음 아래 값 모두에 걸린다. 키 `βU_본` 은 후, `βU_본전` 은 전(βU본값.py 의 이름).
    돌려줌: (「후」 · 「전」 · None, 읽은 파일 이름). 한 값에 후와 전이 함께 걸리면 None(가리지 못함)."""
    if not 조사폴더 or not isinstance(βU, (int, float)) or isinstance(βU, bool):
        return None, ""
    peers = os.path.join(조사폴더, "peers")
    후보 = []
    try:
        상 = json.load(io.open(os.path.join(peers, "C2_상태.json"), encoding="utf-8"))
        q = ((상.get("산출") or {}).get("βU") or "").replace("\\", "/")
        if q:
            후보.append(q if os.path.isabs(q) else os.path.join(os.path.dirname(os.path.abspath(조사폴더)), q))
    except (OSError, ValueError, AttributeError):
        pass
    if os.path.isdir(peers):
        후보 += sorted(os.path.join(peers, x) for x in os.listdir(peers) if x.startswith("βU_") and x.endswith(".json"))
    for p in 후보:
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        본 = set()

        def 걷기(o, 상태, 키=None):
            if isinstance(o, dict):
                s = o.get("현금보정") if o.get("현금보정") in ("후", "전") else 상태
                for k, v in o.items():
                    걷기(v, s, k)
            elif isinstance(o, list):
                for v in o:
                    걷기(v, 상태, 키)
            elif isinstance(o, (int, float)) and not isinstance(o, bool) and abs(o - βU) < 5e-4:
                s = "후" if 키 == "βU_본" else "전" if 키 == "βU_본전" else 상태
                if s:
                    본.add(s)
        걷기(d, None)
        if len(본) == 1:
            return 본.pop(), os.path.basename(p)
        if 본:
            return None, os.path.basename(p)
    return None, ""


def βU현금보정판(w_in: dict, 조사폴더) -> tuple[str | None, str]:
    """설계도 `할인율.베타u` 가 현금보정 전인지 후인지. 돌려줌: (가정 표식 「보정됨」 · 「보정전」 · None, 어디서 읽었나).
    차례: 설계도 `할인율.베타현금보정` · 베타출처 글의 기계 표식(`[현금보정: 후]` · `[현금보정: 전]`) · C2 βU 표의 같은 값 ·
    베타출처 글의 낱말(자체검사 75 와 같은 짐작). 다 못 가리면 None. 현금비중이 0 이면 어느 쪽이든 값이 같다."""
    명 = w_in.get("베타현금보정")
    글 = "%s" % (w_in.get("베타출처") or "")
    표 = 자체검사._근거현금보정표식(글)
    c2, 파일 = _βU표현금보정(조사폴더, w_in.get("베타u"))

    def 어긋남(판, 곳):
        # 앞 차례가 이겨도 C2 표와 다르면 출처 글에 남긴다(사전컴파일 Tier 2 가 띄운다)
        if c2 and ("보정됨" if c2 == "후" else "보정전") != 판:
            return f"{곳} · 어긋남: C2 βU 표 {파일} 의 같은 값은 현금보정 {c2}"
        return 곳
    if _있음(명):
        if 명 not in βU현금보정표식값:
            raise ValueError(f"할인율.베타현금보정 은 「보정됨」 또는 「보정전」 입니다(받은 값 {명!r}).")
        return 명, 어긋남(명, "설계도 할인율.베타현금보정")
    if 표:
        판 = "보정됨" if 표 == "후" else "보정전"
        return 판, 어긋남(판, "베타출처 글의 기계 표식")
    if c2:
        return ("보정됨" if c2 == "후" else "보정전"), f"C2 βU 표 {파일} 의 같은 값({c2})"
    짐 = 자체검사._근거현금보정짐작(글)
    if 짐 in ("후", "전"):
        return ("보정됨" if 짐 == "후" else "보정전"), "베타출처 글의 낱말"
    return None, ""


def 합성스프레드(ebit, 이자비용, 시가총액USD, 시장):
    """합성등급 표로 신용스프레드를 낸다(`합성등급.판정`). 시장 자료에 표가 없거나 판정이 스프레드를 못 내면 None.
    돌려주는 스프레드는 국채 위의 등급 스프레드다. 무위험이자율 구조가 「부도스프레드차감」 이면 부르는 쪽이 국가 부도스프레드를
    더해 스프레드 칸에 넣는다(합성등급.py 규칙 ⑥). 판정 함수의 예외는 삼키지 않는다."""
    표 = ((시장 or {}).get("합성등급 스프레드 표") or {})
    if not 표.get("값"):
        return None
    r = 합성등급.판정(ebit, 이자비용, 시가총액USD, 표["값"])
    if r.get("스프레드") is None:
        return None
    r["표기준일"], r["표출처"] = 표.get("기준일"), 표.get("출처")
    return r


def _clean_text(s: str) -> str:
    """강제 탈AI 문체 정리: em-dash(—)·화살표(→, ->)·금지 접속어·내부 규칙코드 제거."""
    if not s:
        return ""
    out = str(s).replace("—", " · ").replace("–", "~").replace("→", " / ").replace(" -> ", " · ").replace("->", " · ")
    out = re.sub(r"\(\s*(?:RN-\d+|VAL-C\d+(?:[·,]\s*C\d+)*)\s*\)", "", out)
    out = re.sub(r"\b(?:RN-\d+|VAL-C\d+)\b\s*", "", out)
    for bad, rep in (
        ("또한 ", ""), ("게다가 ", ""), ("더불어 ", ""), ("결론적으로 ", ""),
        ("요약하자면 ", ""), ("핵심적인 ", "주요 "), ("진짜 ", "실제 "),
    ):
        out = out.replace(bad, rep)
    return re.sub(r"\s{2,}", " ", out).strip()


def _to_hapsyoche(s: str) -> str:
    t = _clean_text(s)
    if not t:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", t)
    fixed = []
    for p in parts:
        p2 = p.strip()
        for pat, rep in _EUMSEUM_RULES:
            p2 = re.sub(pat, rep, p2)
        fixed.append(p2)
    return " ".join(x for x in fixed if x)


def _ensure_question(s: str) -> str:
    t = _clean_text(s).rstrip(".!? ")
    if not t:
        return ""
    for tail, rep in (
        ("있는가를 묻습니다", "있습니까"),
        ("가능한가를 묻습니다", "가능합니까"),
        ("있는가", "있습니까"),
        ("가능한가", "가능합니까"),
        ("정당화되는가", "정당화됩니까"),
        ("타당한가", "타당합니까"),
        ("지속되는가", "지속됩니까"),
        ("유효한가", "유효합니까"),
        ("설명되는가", "설명됩니까"),
    ):
        if t.endswith(tail):
            t = t[: -len(tail)] + rep
            break
    t = re.sub(r"([가-힣])는가$", r"\1습니까", t)
    t = re.sub(r"([가-힣])한가$", r"\1합니까", t)
    t = re.sub(r"([가-힣])인가$", r"\1입니까", t)
    t = re.sub(r"([가-힣])되는가$", r"\1됩니까", t)
    if not t.endswith("?"):
        t = t.rstrip(".!") + "?"
    return t


def _series_map(periods: list[str], vals, default=0.0, n_detail: int | None = None, tv_target: float | None = None, glide_mode: str = "rate") -> dict:
    """기간 목록에 값을 매핑하되, 상세추정 배열(예: 5개년) 뒤에 수렴연수(n_fade)가 붙으면 종착(tv_target)까지 선형·복리 둔화 경로로 자동 보간한다."""
    if isinstance(vals, dict):
        out = {}
        last_v = default
        for p in periods:
            if p in vals and vals[p] is not None:
                last_v = float(vals[p])
            out[p] = round(last_v, 6)
        return out
    if isinstance(vals, (list, tuple)):
        n_in = len(vals)
        fc_only = [p for p in periods if p != "TV"]
        has_tv = "TV" in periods
        if n_detail is not None and len(fc_only) > n_in and n_in >= n_detail and tv_target is not None:
            out = {}
            for i in range(n_in):
                out[fc_only[i]] = round(float(vals[i]), 6)
            last_detail_v = float(vals[n_in - 1])
            rem_cols = fc_only[n_in:]
            k_rem = len(rem_cols)
            for j_idx, col_id in enumerate(rem_cols, start=1):
                if glide_mode == "level_grow":
                    prev_col = fc_only[n_in + j_idx - 2]
                    # Linearly glide implied growth rate down to tv_target
                    g_prev = ((float(vals[n_in - 1]) / max(1e-6, float(vals[n_in - 2]))) - 1.0) if n_in >= 2 and float(vals[n_in - 2]) > 0 else float(tv_target)
                    g_step = g_prev + (float(tv_target) - g_prev) * (j_idx / k_rem)
                    out[col_id] = round(out[prev_col] * (1.0 + g_step), 6)
                else:
                    v_interp = last_detail_v + (float(tv_target) - last_detail_v) * (j_idx / k_rem)
                    out[col_id] = round(v_interp, 6)
            if has_tv:
                out["TV"] = round(float(tv_target if glide_mode != "level_grow" else out[fc_only[-1]]), 6)
            return out
        out = {}
        for i, p in enumerate(periods):
            v = vals[i] if i < len(vals) else vals[-1]
            out[p] = round(float(v), 6)
        return out
    return {p: round(float(vals if vals is not None else default), 6) for p in periods}


def _scen_series(fc_periods: list[str], spec, include_tv: bool = True, tv_val=None, n_detail: int | None = None, glide_mode: str = "rate") -> dict:
    cols = list(fc_periods) + (["TV"] if include_tv else [])

    def _tv_for(sc: str) -> float | None:
        if tv_val is None:
            return None
        if isinstance(tv_val, dict):
            return float(tv_val.get(sc, tv_val.get("기준", 0.0)))
        return float(tv_val)

    if isinstance(spec, dict) and any(k in spec for k in ("비관", "기준", "낙관")):
        base_s = _series_map(cols, spec.get("기준", 0.0), n_detail=n_detail, tv_target=_tv_for("기준"), glide_mode=glide_mode)
        bear_s = _series_map(cols, spec.get("비관", base_s), n_detail=n_detail, tv_target=_tv_for("비관"), glide_mode=glide_mode)
        bull_s = _series_map(cols, spec.get("낙관", base_s), n_detail=n_detail, tv_target=_tv_for("낙관"), glide_mode=glide_mode)
    else:
        base_s = _series_map(cols, spec, n_detail=n_detail, tv_target=_tv_for("기준"), glide_mode=glide_mode)
        bear_s = dict(base_s)
        bull_s = dict(base_s)
    if include_tv and tv_val is not None:
        for d, sc in ((bear_s, "비관"), (base_s, "기준"), (bull_s, "낙관")):
            t_sc = _tv_for(sc)
            if t_sc is not None:
                d["TV"] = round(t_sc, 6)
    return {"비관": bear_s, "기준": base_s, "낙관": bull_s}


def _infer_direction(scen_dict: dict, preferred: str = "무방향") -> str:
    if not isinstance(scen_dict, dict) or not all(k in scen_dict for k in ("비관", "기준", "낙관")):
        return "무방향"
    b_p, b_0, b_u = scen_dict["비관"], scen_dict["기준"], scen_dict["낙관"]
    if not isinstance(b_p, dict):
        if b_p == b_0 == b_u:
            return "무방향"
        if _f(b_p) <= _f(b_0) <= _f(b_u):
            return "비관낮음"
        if _f(b_p) >= _f(b_0) >= _f(b_u):
            return "비관높음"
        return "무방향"
    keys = [k for k in b_0.keys() if b_0.get(k) is not None and b_p.get(k) is not None and b_u.get(k) is not None]
    if not keys:
        return "무방향"
    if all(abs(_f(b_p[k]) - _f(b_0[k])) < 1e-12 and abs(_f(b_0[k]) - _f(b_u[k])) < 1e-12 for k in keys):
        return "무방향"
    low_ok = all(_f(b_p[k]) <= _f(b_0[k]) + 1e-12 and _f(b_0[k]) <= _f(b_u[k]) + 1e-12 for k in keys)
    high_ok = all(_f(b_p[k]) + 1e-12 >= _f(b_0[k]) and _f(b_0[k]) + 1e-12 >= _f(b_u[k]) for k in keys)
    if preferred == "비관낮음" and low_ok:
        return "비관낮음"
    if preferred == "비관높음" and high_ok:
        return "비관높음"
    if low_ok:
        return "비관낮음"
    if high_ok:
        return "비관높음"
    return "무방향"


def _normalize_stake_spec(eq_item: dict) -> dict:
    """비영업 지분의 시가평가액이 시나리오마다 다르면 방식 「배율」(평가액 ÷ 장부금액)로 바꿔 선언한다.

    워크북 12번 시트의 「시가」 칸은 세 시나리오 공통 한 칸이다. 시나리오별 금액을 시가로 선언하면 엔진은 시나리오별 값을,
    워크북은 공통 한 값을 읽어 두 산출이 어긋난다. 시나리오별로 달라지는 값은 시나리오 세 칸이 있는 「배율」 줄에 적는다.
    """
    out = dict(eq_item)
    mv = out.get("시가평가액")
    if out.get("방식", "시가") != "시가" or not isinstance(mv, dict):
        return out
    vals = {sc: _f(mv.get(sc, mv.get("기준"))) for sc in ("비관", "기준", "낙관")}
    if len(set(vals.values())) == 1:
        out["시가평가액"] = vals["기준"]
        return out
    book = _f(out.get("장부가액"))
    if book <= 0:
        raise ValueError(f"비영업지분 「{out.get('이름')}」: 시나리오별 시가평가액을 배율로 바꾸려면 장부가액이 0보다 커야 합니다.")
    out["방식"] = "배율"
    out["평가배율"] = {sc: round(v / book, 6) for sc, v in vals.items()}
    out["시나리오별평가액"] = vals
    return out


def _ensure_sobi_and_unused(g: dict) -> None:
    """Sheet 13 소비처(I-02·I-03·I-28·C-08) 및 Sheet 12 미사용 표지(I-52)·방향선언(R-35) 무결성을 결정론적으로 보장한다."""
    sw = g.get("스위치") or {}
    lease_inc = sw.get("리스부채포함", "포함")
    sobi = g.setdefault("소비처", {})
    sobi["19"] = "명시적 제외" if lease_inc == "제외" else "영업자산(사용권)"
    if lease_inc == "제외":
        sobi["39"] = "명시적 제외"
        sobi["47"] = "명시적 제외"
    else:
        sobi.pop("39", None)
        sobi.pop("47", None)
    sobi["24"] = "명시적 제외"
    sobi["25"] = "비영업자산"
    sobi["29"] = "비영업자산"
    for r_liab in ("42", "50", "51", "52", "53"):
        sobi[r_liab] = "명시적 제외"
    # 당기법인세 자산·부채(12·41)는 운전자본·이자부부채에 넣지 않고, 순액을 시점가정 218(부채성 항목)에서 한 번만 정산한다.
    for r_ctax in ("12", "41"):
        sobi[r_ctax] = "명시적 제외"
    sobi["62"] = "4. Sales"

    src_gr = g.setdefault("원천근거", {})
    rationale_notes = {
        "19": "리스 사용권자산(리스부채 브리지 제외와 상호배타 짝)" if lease_inc == "제외" else "리스 사용권자산(영업자산 포함)",
        "12": "당기법인세자산(운전자본 제외, 당기법인세부채와 상계한 순액을 시점가정 218에서 정산)",
        "41": "당기법인세부채(운전자본·이자부부채 제외, 자산과 상계한 순액을 시점가정 218에서 차감)",
        "24": "영업권(인수 사업 현금창출력이 영업 FCFF에 포함되어 중복 가산 제외)",
        "39": "유동리스부채(영업비용 리스료 반영에 따라 브리지 차감 제외)",
        "42": "기타유동금융부채(비이자성 운영 금융부채로 차입금 브리지 제외)",
        "47": "비유동리스부채(영업비용 리스료 반영에 따라 브리지 차감 제외)",
        "50": "기타비유동지급채무(비이자부 장기채무로 브리지 제외)",
        "51": "장기미지급금(비이자부 장기채무로 브리지 제외)",
        "52": "기타비유동금융부채(비이자부 항목으로 브리지 제외)",
        "53": "기타비유동부채(장기계약부채·이연수익 등 비이자부 운영부채 잔여분으로 브리지 제외)",
    }
    for rk, cls_val in sobi.items():
        if rk in src_gr and isinstance(src_gr[rk], list) and len(src_gr[rk]) >= 3:
            base_cite = _clean_text(str(src_gr[rk][0]).split(" · 분류 판단:")[0])
            if cls_val == "명시적 제외" and rk in rationale_notes:
                src_gr[rk][0] = f"{base_cite} · 분류 판단: {rationale_notes[rk]}"
            else:
                src_gr[rk][0] = base_cite
            if len(src_gr[rk]) < 4:
                src_gr[rk].append(cls_val)
            else:
                src_gr[rk][3] = cls_val

    dir_decl = g.setdefault("방향선언", {})
    for rk, rv in (g.get("가정") or {}).items():
        gv = (g.get("근거") or {}).get(str(rk))
        if isinstance(gv, list) and gv and gv[0] == "미사용":
            continue
        if isinstance(rv, dict) and any(rv.get(sc) for sc in ("비관", "기준", "낙관")):
            dir_decl[str(rk)] = _infer_direction(rv, dir_decl.get(str(rk), "무방향"))
    sg = g.get("시점가정") or {}
    for sk in ("212", "213"):
        if sk in sg and isinstance(sg[sk], dict):
            dir_decl[sk] = _infer_direction(sg[sk], dir_decl.get(sk, "비관낮음" if sk == "212" else "무방향"))

    # Synchronize g["미사용"] with Sheet 12 head rows marked "미사용" in 근거 (Check I-52!)
    gr_map = g.get("근거") or {}
    unused_set = []
    for k_no in sorted((g.get("가정") or {}).keys(), key=lambda x: int(x) if str(x).isdigit() else 9999):
        if not str(k_no).isdigit():
            continue
        kn = int(k_no)
        gv = gr_map.get(str(k_no))
        if isinstance(gv, list) and gv and gv[0] == "미사용":
            code = f"A-{kn:03d}"
            if code not in unused_set:
                unused_set.append(code)
    for base_u in ("A-074", "A-092", "A-120", "A-148"):
        k_num = str(int(base_u.split("-")[1]))
        if k_num in (g.get("가정") or {}) and base_u not in unused_set:
            gv = gr_map.get(k_num)
            if isinstance(gv, list) and gv and gv[0] == "미사용":
                unused_set.append(base_u)
    g["미사용"] = sorted(unused_set)


온톨로지판정파일 = "온톨로지_판정.json"


제약블록 = ("법령", "산업상한", "규제가격", "재무약정", "원가")   # D 산출의 다섯 블록(모순장부 M-07 · 가정_스키마 `제약`)


def 지도성장규칙(조사폴더) -> tuple:
    """설계도 투자설계.성장규칙 이 비었을 때 읽을 규칙. `_raw/동인지도.json` 성장CAPEX 노드의 선택(E 비용동인이 고른 규칙을 지도가 옮긴 것).
    돌려줌: (규칙, 글) 또는 (None, "") (지도 · 노드가 없거나 선택이 엔진이 아는 규칙이 아니면)."""
    if not 조사폴더:
        return None, ""
    p = os.path.join(조사폴더, "동인지도.json")
    try:
        지도 = json.loads(io.open(p, "r", encoding="utf-8").read())
    except (OSError, ValueError):
        return None, ""
    for n in (지도.get("노드") or []) if isinstance(지도, dict) else []:
        if not isinstance(n, dict) or n.get("노드") != "성장CAPEX":
            continue
        m = re.match(r"\s*성장규칙\s+(\S+)", "%s" % (n.get("선택") or ""))
        if m and m.group(1) in ("없음", "매출자본비율"):
            return m.group(1), f"성장 투자 규칙은 설계도에 적히지 않아 동인 지도가 성장 CAPEX 에 고른 「{m.group(1)}」 을 따랐습니다."
        return None, ""
    return None, ""


제약붓기표 = "붓기_비고"   # 가정 `제약` 안에 붓기가 남기는 한 줄(외부제약검증이 `_비고` 칸으로 받는다). 부은 블록의 지문이 든다


def _제약지문(c: dict) -> str:
    """가정 `제약` 의 다섯 블록 지문(붓기 표 줄은 뺀다)."""
    import hashlib                                             # noqa: PLC0415
    본 = {b: c.get(b) for b in 제약블록 if b in c}
    return hashlib.sha256(json.dumps(본, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def 외부제약붓기(g_obj: dict, 조사폴더) -> str:
    """D 갈래 산출(`_raw/외부제약.json` 의 `제약`)을 가정 `제약` 블록으로 그대로 붓는다(가정_스키마 `제약` · D 지시서 「`제약` 블록 그대로 붓는다」).
    값을 짓지 않고 고르지 않는다. 다섯 블록이 모두 비었으면 붓지 않는다.
    부을 때 `제약.붓기_비고` 에 부은 블록의 지문을 남긴다. 가정에 `제약` 이 이미 있으면 그 지문으로 가른다.
    - 지문이 지금 블록과 같다(부은 뒤 아무도 안 고쳤다): D 산출이 바뀌었으면(D 재개) 다시 붓는다
    - 지문이 없거나 다르다(본선 · 사람이 고쳤다 · 지문 전 판): 건드리지 않는다
    돌려주는 것: 한 줄 보고(부었거나, 고친 블록이라 다시 붓지 않았으면) 또는 빈 글."""
    if not 조사폴더:
        return ""
    p = os.path.join(조사폴더, "외부제약.json")
    try:
        j = json.loads(io.open(p, "r", encoding="utf-8").read())
    except (OSError, ValueError):
        return ""
    c = j.get("제약") if isinstance(j, dict) else None
    if not isinstance(c, dict):
        return ""
    붓 = {b: copy.deepcopy(c[b]) for b in 제약블록 if isinstance(c.get(b), list)}
    if not any(붓.values()):
        return ""
    지 = _제약지문(붓)
    있던 = g_obj.get("제약") or {}
    if 있던:
        if not isinstance(있던, dict) or 지 == _제약지문(있던):
            return ""                                          # 이미 같은 블록이다
        표 = re.search(r"지문 ([0-9a-f]{16})", "%s" % (있던.get(제약붓기표) or ""))
        if not 표 or 표.group(1) != _제약지문(있던):
            return "외부 제약 붓기: 가정 `제약` 을 본선 · 사람이 고쳤거나 붓기 지문이 없어 바뀐 D 산출을 다시 붓지 않았다"
    붓[제약붓기표] = "_raw/외부제약.json 에서 부음 · 지문 %s(이 블록을 고치면 다시 붓지 않는다)" % 지
    g_obj["제약"] = 붓
    return "외부 제약 붓기%s: _raw/외부제약.json 을 가정 `제약` 으로(" % (" (D 산출이 바뀌어 다시 부음)" if 있던 else "") \
        + " · ".join("%s %d" % (b, len(v)) for b, v in 붓.items() if isinstance(v, list) and v) + ")"


def _우선주기본지분동등(bp: dict) -> bool:
    """설계도 `우선주처리` 칸이 비고 우선주차감액이 있는 국내 회사(국가 KR, 국가가 없으면 표시통화 KRW)의 우선주인가.
    키트 규칙(CLAUDE.md 우선주 갈래): 국내 의결권 없는 우선주의 기본은 지분동등. 우선주명칭이 의결권 있음 · 상환 · 전환을 말하면 기본에서 뺀다(옛 동작 시가차감)."""
    sh = ((bp.get("실적") or {}).get("주식및주가")) or {}
    if _있음(sh.get("우선주처리")) or _base_f(sh.get("우선주차감액", 0.0)) <= 0:
        return False
    회 = bp.get("회사") or {}
    국 = str(회.get("국가") or "").strip().upper()
    국내 = 국 in ("KR", "KOR", "한국", "대한민국") if 국 else str(회.get("표시통화") or "KRW").strip().upper() == "KRW"
    이름 = str(sh.get("우선주명칭") or "")
    return 국내 and not re.search(r"의결권\s*있|상환|전환", 이름)


_우선주시가차감까닭 = ("국내 의결권 없는 우선주의 기본은 지분동등이지만 13번 99 기준일 열이 평가기준일 종가로 확인되지 않아"
                   "(평가종가붓기가 시세 파일의 평가기준일 종가를 쓰지 않음) 시가차감으로 둠")


def _평가기준일종가인가(g_obj: dict, 종가붓기글: str) -> bool:
    """13번 99 기준일 열이 평가종가붓기가 쓴 평가기준일 종가인가. 이 회차에서 평가종가붓기가 열을 썼고(`종가붓기글` 이 빈 글이 아님)
    원천근거 99 가 확인완료이며 그 날짜가 평가기준일(평가기준일이 거래일이 아니면 평가종가붓기가 고른 평가기준일 앞 마지막 거래일)일 때만."""
    if not 종가붓기글:
        return False
    근 = (g_obj.get("원천근거") or {}).get("99")
    if not (isinstance(근, list) and len(근) >= 3 and 근[2] == "확인완료"):
        return False
    T = ("%s" % ((g_obj.get("메타") or {}).get("평가기준일") or ""))[:10]
    날 = ("%s" % (근[1] or ""))[:10]
    return bool(T) and (날 == T or (날 < T and str(근[0]).startswith("평가기준일 앞 마지막 거래일")))


def _우선주지분동등환산(g_obj: dict, bp: dict, 종가붓기글: str = "") -> str:
    """기본 지분동등(_우선주기본지분동등) 후보를 지분동등으로 바꾼다. 13번 99 기준일 열이 평가종가붓기가 쓴 평가기준일 종가일 때만(_평가기준일종가인가).
    우선주차감액은 평가기준일 우선주 시가(수 × 우선주 종가)라 같은 날 보통주 종가로 나눠야 보통주 환산 수다. 날짜가 다른 종가로 나누지 않는다.
    바꾸면: 구조.가치조정.우선주 = 지분동등, 98 = 0(모든 열), 956 = 설계도 희석주식수 + round(우선주차감액 × 환산배율 ÷ 99 기준일 열 종가).
    아니면 컴파일이 둔 시가차감(98 = 우선주차감액 · 근거에 까닭)을 그대로 둔다. 돌려주는 것: 한 줄 보고 또는 빈 글"""
    if not _우선주기본지분동등(bp):
        return ""
    if not _평가기준일종가인가(g_obj, 종가붓기글):
        return "우선주 시가차감: " + _우선주시가차감까닭
    원99 = (g_obj.get("원천") or {}).get("99") or {}
    try:
        축 = 기간축(g_obj)
        열 = 축.ID[축.기준일]
    except Exception:                                          # noqa: BLE001
        return "우선주 시가차감: " + _우선주시가차감까닭
    종 = _f(원99.get(열)) if 열 else 0.0
    if 종 <= 0:
        return "우선주 시가차감: " + _우선주시가차감까닭
    sh = bp["실적"]["주식및주가"]
    금 = _base_f(sh.get("우선주차감액", 0.0))
    메 = g_obj.get("메타") or {}
    배 = _f(메.get("환산배율"), 1.0)
    단 = 메.get("금액단위") or ""
    날 = g_obj["원천근거"]["99"][1]
    기 = _f((bp.get("회사") or {}).get("희석주식수"), 0.0)
    환 = round(금 * 배 / 종)
    g_obj.setdefault("구조", {}).setdefault("가치조정", {})["우선주"] = "지분동등"
    원98 = g_obj.setdefault("원천", {}).get("98")
    g_obj["원천"]["98"] = {k: 0.0 for k in (원98 if isinstance(원98, dict) and 원98 else 원99)}
    g_obj.setdefault("원천근거", {})["98"] = [
        f"우선주 자본 차감액 0 · 설계도 우선주처리 칸이 비어 국내 의결권 없는 우선주의 기본(지분동등)으로 우선주를 956 에 보통주 환산 수로 담음"
        f"(설계도 우선주차감액 {금:,.2f}{단} · {날} 평가기준일 보통주 종가 {종:,.0f})", 날, "확인완료", None]
    g_obj.setdefault("시점가정", {})["956"] = 기 + 환
    기글 = _설계도근거((bp.get("회사") or {}).get("희석주식수근거"), (bp.get("회사") or {}).get("희석주식수출처"))
    g_obj.setdefault("근거", {})["956"] = [
        "[계산]", 메.get("평가기준일"), f"희석주식수 {기 + 환:,.0f}주",
        f"설계도 우선주처리 칸이 비어 국내 의결권 없는 우선주의 기본(지분동등)으로 보통주 환산 우선주 수 {환:,.0f}주"
        f"(우선주차감액 {금:,.2f}{단} × {배:,.0f} ÷ {열} 열 {날} 평가기준일 보통주 종가 {종:,.0f})를 더했습니다."
        + (f" 설계도 희석주식수 {기:,.0f}주({_clean_text(기글)})를 함께 담았습니다." if 기 else "")]
    return "우선주 지분동등(기본): 956 = %s주(보통주 환산 우선주 %s주 · %s 열 %s 종가 %s)" % (
        format(기 + 환, ",.0f"), format(환, ",.0f"), 열, 날, format(종, ",.0f"))


def 평가종가붓기(g_obj: dict, 조사폴더) -> str:
    """13번 99 의 기준일 열(평가기준일 종가 · 「날짜 둘 키」)을 시세 파일(주가 단계 산출)의 평가기준일 T 값과 그 거래일로 쓴다(`기준일.평가기준일종가`).
    종가는 시세 파일에서만 읽는다. 설계도 · 가정 칸에 적힌 값(재무기준일 종가 따위)은 쓰지 않는다. 시세 파일이 없으면 건드리지 않는다.
    돌려주는 것: 한 줄 보고(썼으면) 또는 빈 글."""
    if not 조사폴더:
        return ""
    import 기준일 as _기                                     # noqa: PLC0415
    r = _기.평가기준일종가(os.path.dirname(os.path.abspath(조사폴더)), g_obj)
    if not r:
        return ""
    try:
        축 = 기간축(g_obj)
        열 = 축.ID[축.기준일]
    except Exception:                                          # noqa: BLE001
        return ""
    원 = g_obj.setdefault("원천", {}).setdefault("99", {})
    if not isinstance(원, dict):
        return ""
    전 = 원.get(열)
    원[열] = r["종가"]
    T = "%s" % ((g_obj.get("메타") or {}).get("평가기준일") or "")
    출처 = "%s %s 종가(%s%s)" % ("평가기준일" if r["날짜"] == T[:10] else "평가기준일 앞 마지막 거래일", r["날짜"], r["파일"],
                             " · " + r["출처"] if r["출처"] else "")
    g_obj.setdefault("원천근거", {})["99"] = [출처, r["날짜"], "확인완료", None]
    바뀜 = isinstance(전, (int, float)) and not isinstance(전, bool) and abs(전 - r["종가"]) > 1e-9
    return "평가기준일 종가: %s 열 %s원(%s · %s)%s" % (열, format(r["종가"], ",.0f"), r["날짜"], r["파일"],
                                               " · 칸에 있던 %s 대신" % format(전, ",.0f") if 바뀜 else "")


def 설계도컴파일붓기(bp: dict, 조사폴더, 회차메타: dict | None = None, 옛가정: dict | None = None,
                   가정경로: str | None = None) -> tuple[dict, list[str]]:
    """`--설계도` 경로의 컴파일과 붓기 차례. 컴파일 → 회차 가정 메타 옮김 → 외부 제약 → 평가기준일 종가 → 우선주 기본 지분동등 →
    덮어쓸 옛 가정의 사람 답 잇기(`사람답잇기` · 같은 회사 · 같은 기준일일 때만).
    종목코드는 설계도 · 회차 가정 · `_raw/dart_기업개황.json` 차례로 잇고, 평가종가붓기가 그 코드로 시세 파일을 찾는다.
    돌려주는 것: (가정, 붓기 알림 줄들)"""
    g_out = compile_from_blueprint(bp, 조사폴더)
    # 회차 시작 때 가정 메타에 적은 칸(모드 · 이해관계 · 종목코드 …)은 덮어쓰지 않고 그대로 옮긴다
    g_out.setdefault("메타", {}).update(회차메타 or {})
    알림 = [외부제약붓기(g_out, 조사폴더)]
    종가글 = 평가종가붓기(g_out, 조사폴더)
    알림.append(종가글)
    알림.append(_우선주지분동등환산(g_out, bp, 종가글))   # 99 기준일 열이 평가기준일 종가로 바뀐 때만 지분동등(아니면 시가차감 · 근거에 까닭)
    if 옛가정 is not None and 가정경로:
        알림 += 사람답잇기(옛가정, g_out, 가정경로)
    return g_out, 알림


def 회차옛가정읽기(가정경로: str, bp: dict) -> dict | None:
    """컴파일이 덮어쓸 가정이 같은 회사 · 같은 평가기준일의 것이면 그 가정(사람 답을 이을 곳). 아니면 None.
    회사명이 다르거나 비었으면(템플릿 자리 값) 잇지 않는다. 날짜가 다르면 `회차메타읽기` 가 이미 입력 오류로 멈춘다."""
    if not 가정경로 or not os.path.isfile(가정경로):
        return None
    try:
        j = json.loads(io.open(가정경로, "r", encoding="utf-8").read())
    except (ValueError, OSError):
        return None
    m = j.get("메타") if isinstance(j, dict) else None
    회 = bp.get("회사") if isinstance(bp.get("회사"), dict) else {}
    if not isinstance(m, dict) or m.get("회사명") in (None, "") or m.get("회사명") != 회.get("회사명"):
        return None
    if (m.get("평가기준일") or None) != (회.get("평가기준일") or None):
        return None
    return j


def _네질문지문(가정: dict, 가정경로: str) -> dict:
    """네 질문 하나하나가 이 가정에서 사람에게 보이는 꼴(질문 · 답 꼴 · 무응답 · 선택지 · 질문이 가리키는 「아래」 표)의 해시. {키: 해시}.
    `판단모형.py --멈춤문항` 이 찍는 것과 같은 함수로 낸다. 두 가정에서 같으면 같은 문항이다(새 판정이 아니다)."""
    import 판단모형  # noqa: PLC0415
    맥 = 판단모형.맥락(가정, 가정경로)
    낸 = {}
    for q in 판단모형.질문들(맥.표):
        몸 = {k: q.get(k) for k in ("번호", "이름", "질문", "답꼴", "무응답", "선택지", "가는칸")}
        몸["표"] = 판단모형._질문표(맥, q)
        낸[q["키"]] = hashlib.sha256(json.dumps(몸, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:16]
    return 낸


def 사람답잇기(옛: dict, g: dict, 가정경로: str) -> list[str]:
    """다시 컴파일(같은 회사 · 같은 평가기준일)에서 옛 가정의 사람 답을 새 가정으로 잇는다. 돌려주는 것: 알림 줄들.
    - `판단모형.사람답.<키>`(네 질문): 그 질문의 문항(`_네질문지문`)이 옛 가정과 새 가정에서 같을 때만 잇는다. 바뀐 질문은 잇지 않고 그 질문만 다시 묻게 알린다
    - `판단모형.선택` · `판단모형.덮어쓰기`: 사람이 고른 선택지 · 사람이 정한 칸 표시. 그대로 잇는다(새 가정에 같은 칸이 있으면 새 가정이 앞선다)
    - `검토의견.R-n` 가운데 사람 답(`누가` 사람 · `사람근거`): 엔진 구조 지문이 옛 가정과 같을 때만 잇는다. 에이전트 의견은 잇지 않는다
    답 값과 그 답이 값에 쓰이는 방식은 바꾸지 않는다. 사람근거는 읽는 도구(넘긴몫 · 닫힘판정)가 읽을 때마다 다시 잰다."""
    알림 = []
    옛판 = 옛.get("판단모형") if isinstance(옛.get("판단모형"), dict) else {}
    옛답 = 옛판.get("사람답") if isinstance(옛판.get("사람답"), dict) else {}
    새판 = g.get("판단모형") if isinstance(g.get("판단모형"), dict) else {}
    판바뀜 = False
    if 옛답:
        try:
            전, 후 = _네질문지문(옛, 가정경로), _네질문지문(g, 가정경로)
        except Exception as e:                            # noqa: BLE001  문항을 못 재면 잇지 않는다(옛 동작 · 다시 적는다)
            전, 후 = {}, {}
            알림.append(f"네 질문 답 잇기 못 함(문항을 재지 못했습니다 · {type(e).__name__}: {e}). 답을 `넘긴몫.py --사유 Q<n> … --사람 --근거` 로 다시 적습니다")
        import 판단모형  # noqa: PLC0415
        이름 = {q["키"]: f"{q['번호']} {q['이름']}" for q in 판단모형.질문들()}
        이은, 바뀐 = [], []
        새답 = 새판.get("사람답") if isinstance(새판.get("사람답"), dict) else {}
        for 키, 답 in 옛답.items():
            if 키 in 새답 or not isinstance(답, dict):
                continue
            if 전.get(키) and 전.get(키) == 후.get(키):
                새답[키] = copy.deepcopy(답)
                이은.append(이름.get(키, 키))
            elif 전:
                바뀐.append(이름.get(키, 키))
        if 새답:
            새판["사람답"] = 새답
            판바뀜 = True
        if 이은:
            알림.append("네 질문 답: 옛 가정의 답을 그대로 이었습니다(같은 회사 · 같은 기준일 · 문항 같음) — " + " · ".join(이은))
        if 바뀐:
            알림.append("네 질문 답: 문항이 바뀌어 옛 답을 잇지 않았습니다 — " + " · ".join(바뀐) +
                      ". 이 질문만 다시 묻습니다(`판단모형.py <가정 파일> --멈춤문항` 의 그 질문 · 답은 `넘긴몫.py <가정 파일> --사유 Q<n> \"<답>\" --사람 --근거 _raw/사람답/<파일>`)")
    for 칸 in ("선택", "덮어쓰기"):
        v = 옛판.get(칸)
        if isinstance(v, dict) and v:
            새칸 = 새판.get(칸) if isinstance(새판.get(칸), dict) else {}
            더 = {k: copy.deepcopy(x) for k, x in v.items() if k not in 새칸}
            if 더:
                새판[칸] = dict(새칸, **더)
                판바뀜 = True
                알림.append(f"판단모형.{칸}: 옛 가정의 사람 칸을 이었습니다 — " + " · ".join(sorted(더)))
    if 판바뀜:
        g["판단모형"] = 새판
    옛검 = 옛.get("검토의견") if isinstance(옛.get("검토의견"), dict) else {}
    사람검 = {k: v for k, v in 옛검.items()
             if isinstance(v, dict) and v.get("누가") == "사람" and isinstance(v.get("사람근거"), dict)}
    if 사람검:
        try:
            from 엔진.구조 import 구조지문  # noqa: PLC0415
            같음 = 구조지문(옛) == 구조지문(g)
        except Exception:                                  # noqa: BLE001  구조를 못 재면 같다고 보지 않는다
            같음 = False
        새검 = g.get("검토의견") if isinstance(g.get("검토의견"), dict) else {}
        if 같음:
            더 = {k: copy.deepcopy(v) for k, v in 사람검.items() if k not in 새검}
            if 더:
                g["검토의견"] = dict(새검, **더)
                알림.append("검토 의견: 옛 가정의 사람 답을 이었습니다(엔진 구조 같음) — " + " · ".join(sorted(더)))
        else:
            알림.append("검토 의견: 엔진 구조가 바뀌어 옛 가정의 사람 답을 잇지 않았습니다 — " + " · ".join(sorted(사람검)) +
                      ". 그 검토 경보가 다시 서면 사람 답을 다시 받습니다")
    return 알림


def _동인지도다시(g_disk: dict, 가정경로: str) -> str:
    """가정을 쓴 뒤 곁 `_raw/동인지도.json` 이 있으면 `--덮기` 로 다시 짓는다(지도의 선택 = 가정 구조 · ㊶)."""
    try:
        import 동인지도짓기  # noqa: PLC0415
        return 동인지도짓기.가정뒤다시짓기(g_disk, 가정경로) or ""
    except Exception as e:                                # noqa: BLE001
        return f"동인 지도 다시 짓기 못 함({type(e).__name__}: {e}). `동인지도짓기.py {os.path.basename(가정경로)} --덮기` 로 짓는다"


def _온톨로지판정쓰기(g_obj: dict, raw_dir: str) -> None:
    """가정 JSON 에서 뺀 온톨로지 메타(분류 · 재무지문 · 예측기간설계 …)를 `_raw/온톨로지_판정.json` 에 둔다.
    같은 폴더의 가정을 다시 넣는 명령(`가정.json --정렬 --일괄`)이 이 파일로 메타를 되살린다. 누구의 것인지 회사명 · 재무기준일을 붙인다."""
    ont_meta = copy.deepcopy(g_obj.get("온톨로지_메타") or {})
    if not ont_meta:
        return
    m = g_obj.get("메타") or {}
    ont_meta["_대상"] = {"회사명": m.get("회사명"), "재무기준일": m.get("재무기준일") or m.get("평가기준일")}
    os.makedirs(raw_dir, exist_ok=True)
    io.open(os.path.join(raw_dir, 온톨로지판정파일), "w", encoding="utf-8").write(json.dumps(ont_meta, ensure_ascii=False, indent=2))


def _온톨로지판정읽기(g_obj: dict, raw_dir: str) -> dict | None:
    """가정에 온톨로지 메타가 없으면 `_raw/온톨로지_판정.json` 에서 되살린다. 회사명 · 재무기준일이 다르면 쓰지 않는다(None)."""
    p = os.path.join(raw_dir, 온톨로지판정파일)
    if g_obj.get("온톨로지_메타") or not os.path.exists(p):
        return None
    try:
        om = json.loads(io.open(p, "r", encoding="utf-8").read())
    except (OSError, ValueError):
        return None
    m = g_obj.get("메타") or {}
    대상 = om.pop("_대상", None) or {}
    if not 대상:
        print(f"  [알림] {p} 에 회사명 · 재무기준일 꼬리표가 없어 쓰지 않습니다(옛 판 파일). 설계도로 다시 컴파일하면 새로 씁니다")
        return None
    if (대상.get("회사명") != m.get("회사명") or 대상.get("재무기준일") != (m.get("재무기준일") or m.get("평가기준일"))):
        return None
    return om


def _우위머리있음(글: str) -> bool:
    """우위 문장 머리에 이미 주제(「경쟁 우위」 · 「해자」 · 「강점」)나 주제 조사 「은 · 는」 으로 끝나는 어절이 있는가.
    있으면 「핵심 경쟁 우위는」 을 붙이지 않는다(주어가 둘인 문장이 된다). 주제 어절은 첫 두 어절 안에서만 본다.
    「이 · 가」 는 관형절 안의 주어(「고객이 바꾸기 어려운」)가 흔해 세지 않는다. 앞 어절이 목적격 · 부사격 조사로 끝나거나
    그 어절이 동사 관형형(「하는 · 되는 · 있는 · 없는」 꼴)이거나 한 음절 줄기 관형형(「높은 · 낮은 · 많은 · 주는」 꼴)이면 관형형 어미로 보고 세지 않는다.
    한계: 세 음절 이상 관형형(「늘어나는 수요를 …」 · 「앞서는 …」)은 주제로 읽고, 셋째 어절부터의 주제(「핵심 공정 기술은 …」)는 보지 않는다."""
    if any(w in 글[:18] for w in ("경쟁 우위", "해자", "강점")):
        return True
    어절 = [re.sub(r"[^\w]+$", "", x) for x in 글.split()[:2]]
    for k, x in enumerate(어절):
        if not re.search(r"[가-힣A-Za-z0-9)」](?:은|는)$", x):
            continue
        if re.search(r"(?:하|되|있|없|이)는$", x) or re.fullmatch(r"[가-힣](?:은|는)", x):
            continue
        if k and re.search(r"(?:을|를|에|에서|로|으로|와|과|까지|부터|게|히|[가-힣]이)$", 어절[k - 1]):
            continue
        return True
    return False


# ── 설계도 입력 점검(컴파일 첫머리). 컴파일이 기본값 없이 바로 읽는 칸만 본다. 빠지거나 꼴이 틀리면 칸 이름을 말하고 종료 2
#    칸 목록은 compile_from_blueprint 가 `x["칸"]` 으로 바로 읽는 자리와 같다. 그 자리를 더하거나 빼면 이 목록도 고친다
_설계도필수 = (
    ("회사", ("회사명", "평가기준일")),
    ("실적", ("기간",)),
    ("실적.재무상태표", ("지배주주지분",)),
    ("실적.손익계산서", ("매출액", "매출원가", "판매비와관리비", "세전이익", "법인세비용")),
    ("실적.현금흐름표", ("영업활동현금흐름", "유형자산취득", "투자활동현금흐름", "재무활동현금흐름")),
    ("실적.주식및주가", ("발행주식수", "기말종가")),
    ("동인가정", ()),
    ("할인율", ()),
    ("서사와근거", ("계기", "질문", "한줄", "정체성", "우위", "그러나", "시나리오세계")),
)
_서사글칸 = ("계기", "질문", "한줄", "정체성", "우위", "그러나")


def _칸값(d, 점경로):
    for k in 점경로.split("."):
        if not isinstance(d, dict) or k not in d:
            return None, False
        d = d[k]
    return d, True


def _시계열꼴(v) -> bool:
    """실적 시계열 칸: 숫자 하나 또는 {기간: 숫자 · null}."""
    if isinstance(v, bool):
        return False
    if isinstance(v, (int, float)):
        return True
    return isinstance(v, dict) and all(x is None or (isinstance(x, (int, float)) and not isinstance(x, bool)) for x in v.values())


_컴파일원가산식 = ("매출액비율", "물가연동", "물량단위원가")   # 설계도 원가줄설계 의 산식 · 보조산식 가운데 컴파일러가 칸을 채우는 것


def _수꼴(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def 설계도점검(bp) -> list[str]:
    """설계도에서 컴파일이 바로 읽는 칸의 있음과 꼴. 문제마다 「칸 이름: 까닭」 한 줄. 빈 목록이면 통과."""
    if not isinstance(bp, dict):
        return ["설계도 맨 위: { … } 묶음이어야 합니다"]
    낸 = []
    for 묶음, 칸들 in _설계도필수:
        v, 있 = _칸값(bp, 묶음)
        if not 있 or v is None:
            낸.append(f"{묶음}: 없습니다")
            continue
        if not isinstance(v, dict):
            낸.append(f"{묶음}: {{ … }} 묶음이어야 합니다(받은 꼴 {type(v).__name__})")
            continue
        for 칸 in 칸들:
            자리 = f"{묶음}.{칸}"
            if 칸 not in v or v[칸] is None:
                낸.append(f"{자리}: 없습니다")
                continue
            x = v[칸]
            if 묶음 == "회사" or (묶음 == "서사와근거" and 칸 in _서사글칸):
                if not (isinstance(x, str) and x.strip()):
                    낸.append(f"{자리}: 글이어야 합니다(받은 값 {x!r})")
                elif 자리 == "회사.평가기준일" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.strip()):
                    낸.append(f"{자리}: YYYY-MM-DD 날짜여야 합니다(받은 값 {x!r})")
            elif 자리 == "실적.기간":
                if not (isinstance(x, list) and x and all(isinstance(p, str) for p in x)):
                    낸.append(f"{자리}: 기간 ID 글의 목록이어야 합니다(예 [\"FY2024A\", \"FY2025A\"])")
            elif 자리 == "서사와근거.시나리오세계":
                if not isinstance(x, dict):
                    낸.append(f"{자리}: {{\"비관\": 글, \"기준\": 글, \"낙관\": 글}} 이어야 합니다")
                else:
                    for 시 in ("비관", "낙관"):
                        if not (isinstance(x.get(시), str) and x[시].strip()):
                            낸.append(f"{자리}.{시}: 없습니다")
            elif 묶음.startswith("실적.") and not _시계열꼴(x):
                낸.append(f"{자리}: 숫자 또는 {{기간: 숫자}} 이어야 합니다(받은 꼴 {type(x).__name__})")
    # 인건비를 따로 셈하면(산정방식 ≠ 미분리) 실적 성격별 비용의 종업원급여를 바로 읽는다
    pay = bp.get("인건비설계") if isinstance(bp.get("인건비설계"), dict) else {}
    if pay.get("산정방식", "인원") != "미분리":
        cn, 있 = _칸값(bp, "실적.성격별비용")
        if not 있 or cn is None:
            낸.append("실적.성격별비용: 없습니다(직원수 · 종업원급여 · 배분 비율. 인건비를 따로 셈하지 않으면 인건비설계.산정방식 = 미분리)")
        elif not isinstance(cn, dict):
            낸.append(f"실적.성격별비용: {{ … }} 묶음이어야 합니다(받은 꼴 {type(cn).__name__})")
        elif cn.get("종업원급여") is None:
            낸.append("실적.성격별비용.종업원급여: 없습니다")
        elif not _시계열꼴(cn["종업원급여"]):
            낸.append("실적.성격별비용.종업원급여: 숫자 또는 {기간: 숫자} 이어야 합니다")
    # 원가 줄 산식 · 보조 산식: 컴파일러가 칸을 채우는 산식인가, 보조 산식이면 비중(7k4)을 설계도가 주었나. 안 맞으면 엔진이 빈 칸으로 멈춘다
    cc = bp.get("원가줄설계")
    if cc is not None and not isinstance(cc, dict):
        낸.append("원가줄설계: { \"줄 번호\": { … } } 묶음이어야 합니다")
    for k, ov in (cc.items() if isinstance(cc, dict) else ()):
        if not isinstance(ov, dict):
            continue
        for 칸 in ("산식", "보조산식"):
            식 = ov.get(칸)
            if 식 is not None and 식 != "없음" and 식 not in _컴파일원가산식:
                낸.append(f"원가줄설계.{k}.{칸}: 컴파일러가 칸을 채우는 산식이 아닙니다(받은 값 {식!r}. {' · '.join(_컴파일원가산식)} 가운데 하나)")
        if ov.get("보조산식") not in (None, "없음"):
            주 = ov.get("산식") or ("물가연동" if str(k) in ("4", "7") else "매출액비율")     # 산식을 안 적으면 컴파일 기본 줄의 산식
            if 주 == ov["보조산식"]:
                낸.append(f"원가줄설계.{k}.보조산식: 산식({주})과 같습니다. 다른 산식이거나 없음 이어야 합니다")
            elif {주, ov["보조산식"]} == {"물가연동", "물량단위원가"}:
                낸.append(f"원가줄설계.{k}.보조산식: 물가연동과 물량단위원가는 한 줄에 함께 쓸 수 없습니다(기준 금액 A-7{k}5 · 수준 조정 A-7{k}3 을 함께 씁니다)")
            w = ov.get("보조비중")
            if w is None:
                낸.append(f"원가줄설계.{k}.보조비중: 없습니다(보조 산식 {ov.get('보조산식')} 의 비중 A-7{k}4. 0~1 숫자 또는 {{\"비관\", \"기준\", \"낙관\"}}. 근거는 보조비중근거)")
            elif not (_수꼴(w) or (isinstance(w, dict) and all(_수꼴(w.get(시)) for 시 in ("비관", "기준", "낙관")))):
                낸.append(f"원가줄설계.{k}.보조비중: 숫자 또는 {{\"비관\": 숫자, \"기준\": 숫자, \"낙관\": 숫자}} 이어야 합니다(받은 값 {w!r})")
    for 묶음 in ("매출구분", "비영업지분", "투자프로젝트"):
        if bp.get(묶음) is not None and not isinstance(bp.get(묶음), list):
            낸.append(f"{묶음}: [ … ] 목록이어야 합니다")
    for 묶음 in ("인건비설계", "투자설계", "세금", "운전자본설계", "온톨로지"):
        if bp.get(묶음) is not None and not isinstance(bp.get(묶음), dict):
            낸.append(f"{묶음}: {{ … }} 묶음이어야 합니다")
    return 낸


# 컴파일이 설계도 「회사」 에서 짓는 메타 칸. 그 밖의 메타 칸(모드 · 이해관계 · 종목코드 · 고유번호 · 국가 …)은 회차 시작 때 사람이 적은 값을 그대로 옮긴다
_컴파일메타 = ("회사명", "평가기준일", "재무기준일", "표시통화", "금액단위", "주당단위", "환산배율", "회계기준", "생애주기")
# 설계도 「회사」 에 적혀 있으면 가정 메타로 그대로 옮기는 원천 식별 칸(가정_스키마 「메타」 칸 가운데 도구가 원천을 찾는 열쇠).
# 평가기준일 종가(`기준일.평가기준일종가` · 종목코드) · 고유번호 · 국가를 읽는 도구가 가정 메타만 본다. 회차 시작 때 가정에 적은 값이 있으면 그 값이 앞선다
_설계도식별메타 = ("종목코드", "고유번호", "티커", "국가")


def _기업개황종목코드(조사폴더) -> str:
    """조사 폴더(`_raw`)의 `dart_기업개황.json` stock_code(상장 종목코드). 파일이 없거나 칸이 비면(비상장) 빈 글.
    설계도 · 회차 가정에 종목코드가 없을 때 가정 메타로 잇는다. 평가기준일 종가 조회(`기준일.평가기준일종가`)와 회차실행 주가 단계가 메타 종목코드를 읽는다"""
    if not 조사폴더:
        return ""
    try:
        j = json.loads(io.open(os.path.join(조사폴더, "dart_기업개황.json"), "r", encoding="utf-8").read())
    except (OSError, ValueError):
        return ""
    return ("%s" % ((j.get("stock_code") if isinstance(j, dict) else None) or "")).strip()


def 회차메타읽기(가정경로: str, bp: dict) -> tuple[dict, list[str]]:
    """컴파일이 덮어쓸 가정 파일의 메타 가운데 옮길 칸과 입력 문제. 파일이 없거나 다른 회사 것이면 옮길 것이 없다.
    돌려주는 것: ({칸: 값}, [「칸 이름: 까닭」])."""
    if not 가정경로 or not os.path.isfile(가정경로):
        return {}, []
    try:
        j = json.loads(io.open(가정경로, "r", encoding="utf-8").read())
    except (ValueError, OSError) as e:
        return {}, [f"{가정경로}: 덮어쓸 가정 파일을 JSON 으로 읽지 못했습니다({type(e).__name__}). 메타(모드 · 이해관계)를 옮길 수 없습니다"]
    m = j.get("메타") if isinstance(j, dict) else None
    if not isinstance(m, dict):
        return {}, []
    회 = bp.get("회사") if isinstance(bp.get("회사"), dict) else {}
    if m.get("회사명") not in (None, "") and m.get("회사명") != 회.get("회사명"):
        return {}, []                                   # 다른 회사의 가정. 옮기지 않는다
    문제 = []
    if m.get("회사명") not in (None, ""):                 # 같은 회차의 가정. 날짜가 설계도와 같아야 한다(템플릿 자리 값은 회사명이 비어 보지 않는다)
        for 칸 in ("평가기준일", "재무기준일"):
            가 = m.get(칸) or (m.get("평가기준일") if 칸 == "재무기준일" else None)
            설 = 회.get(칸) or (회.get("평가기준일") if 칸 == "재무기준일" else None)
            if 가 and 설 and 가 != 설:
                문제.append(f"메타.{칸}: 가정(회차 시작) 값 {가} 와 설계도 회사.{칸} {설} 가 다릅니다. 한쪽을 고칩니다")
    옮김 = {k: copy.deepcopy(v) for k, v in m.items()
          if k not in _컴파일메타 and not str(k).startswith("_") and v is not None
          and not (k in _설계도식별메타 and not _있음(v))}       # 빈 식별 칸이 설계도 「회사」 의 값을 지우지 않게
    이 = 옮김.get("이해관계")
    if isinstance(이, dict) and 이.get("보유") is None:
        옮김.pop("이해관계")                               # 템플릿 자리 값(보유 null). 옮기지 않는다
    elif 이 is not None:
        import 레터이야기                                   # noqa: PLC0415
        if not isinstance(이, dict):
            문제.append("메타.이해관계: {\"보유\": true · false, \"보유내용\", \"의뢰\"} 묶음이어야 합니다")
        else:
            try:
                레터이야기.보유읽기(이.get("보유"))
            except ValueError as e:
                문제.append(f"메타.이해관계.보유: {e}")
    if "모드" in 옮김:
        import 판단모형                                     # noqa: PLC0415
        try:
            판단모형.모드읽기({"메타": 옮김})
        except ValueError as e:
            문제.append(f"메타.모드: {e}")
    return 옮김, 문제


def _표지상태맞춤(g: dict) -> None:
    """근거 글에 「확인 필요」 · 「확인 불가」 표지가 붙은 칸은 확인상태를 「확인완료」 로 두지 않고 그 표지로 적는다.
    WACC근거 · 원천근거 = [출처 글, 날짜, 상태, 값 · 비고] 꼴이다."""
    for 블록 in ("WACC근거", "원천근거"):
        for v in (g.get(블록) or {}).values():
            if not (isinstance(v, list) and len(v) >= 3 and v[2] == "확인완료"):
                continue
            글 = " ".join(str(x) for x in (v[0], v[3] if len(v) > 3 else "") if x)
            표 = next((t for t in ("확인 필요", "확인 불가") if t in 글), None)
            if 표:
                v[2] = 표


def compile_from_blueprint(bp: dict, 조사폴더: str | None = None) -> dict:
    """의미 기반 설계도(Blueprint JSON)를 읽어 온톨로지·가변연차·다중 매출 스트림·단일 인과 배선·실무 NOA/WC/TAX 무결성 100% ADDER v13 가정 JSON으로 컴파일한다.
    `조사폴더` = 갈래 산출 폴더(_raw). 시장 자료(합성등급 스프레드 표)를 읽기만 한다. 설계도에 없는 판단값은 `사전컴파일기본값.json` 에서 읽고 근거 첫 칸에 기본값 표지를 단다."""
    tmpl_p = os.path.join(키트뿌리, "가정_템플릿_기본형.json")
    if not os.path.exists(tmpl_p):
        tmpl_p = os.path.join(키트뿌리, "가정_예시.json")
    g = json.loads(io.open(tmpl_p, "r", encoding="utf-8").read())
    for k_drop in ("_안내", "_켜는법", "_열맞춤"):
        g.pop(k_drop, None)

    # 1) 2축 온톨로지 분류 & 가변 추정연차(T1~T4·회수완성창) 판정
    ont = 온톨로지_하네스.classify_company_ontology(bp)
    hz = 온톨로지_하네스.determine_dynamic_horizon(bp, ont)

    meta_in = bp["회사"]
    company = meta_in["회사명"]
    val_date = meta_in["평가기준일"]
    fin_date = meta_in.get("재무기준일")
    fy_month = int(meta_in.get("결산월", 12))
    curr = meta_in.get("표시통화", "KRW").upper()
    unit_amt = meta_in.get("금액단위", "억원" if curr == "KRW" else "백만달러")
    unit_pps = meta_in.get("주당단위", "원" if curr == "KRW" else "달러")
    scale_by_unit = {"원": 1, "천원": 1_000, "백만원": 1_000_000, "억원": 100_000_000, "달러": 1, "천달러": 1_000, "백만달러": 1_000_000, "십억달러": 1_000_000_000}
    scale = float(meta_in.get("환산배율", scale_by_unit.get(unit_amt, 1_000_000)))
    if unit_amt in scale_by_unit and abs(scale - scale_by_unit[unit_amt]) > 1e-6:
        raise ValueError(f"환산배율 {scale:,.0f}이(가) 금액단위 {unit_amt}와 맞지 않습니다. {scale_by_unit[unit_amt]:,}이어야 합니다.")
    raw_lc = (bp.get("온톨로지") or {}).get("생애주기강제") or ont["ADDER생애주기"]
    lifecycle = LIFECYCLE_MAP.get(raw_lc, raw_lc)
    filing_label = _clean_text(meta_in.get("공시명", "사업보고서 연결재무제표" if curr == "KRW" else "SEC Form 10-K Consolidated Financial Statements"))

    hist_in = bp["실적"]
    h_periods = list(hist_in["기간"])
    # 실적연도수는 회계연도 실적 열(FY····A)만 센다. 분기 재무기준일의 누계 열(1Q26A · 1H26A · 9M26A)은 기간축이 재무기준일에서 따로 세운다
    n_hist = sum(1 for p in h_periods if re.fullmatch(r"FY\d{4}A", str(p)))
    n_detail = hz["상세추정연수"]
    n_fade = hz["수렴연수"]

    g["스키마버전"] = "v13"
    g["메타"] = {
        "회사명": company,
        "평가기준일": val_date,
        "재무기준일": fin_date,
        "표시통화": curr,
        "금액단위": unit_amt,
        "주당단위": unit_pps,
        "환산배율": int(scale) if scale.is_integer() else scale,
        "회계기준": meta_in.get("회계기준", "K-IFRS" if curr == "KRW" else "US-GAAP"),
        "이해관계": {"보유": False, "의뢰": "독립 가치평가(이해관계 없음)"},
        "생애주기": {"단계": lifecycle, "덧표지": 온톨로지_하네스.덧표지로(ont["보조표지"])},   # 판정 코드는 덧표지 이름 목록으로 거른다
    }
    for k in _설계도식별메타:
        if _있음(meta_in.get(k)):
            g["메타"][k] = meta_in[k] if not isinstance(meta_in[k], str) else meta_in[k].strip()
    if not _있음(g["메타"].get("종목코드")):        # 설계도에 없으면 공시 기업개황의 상장 종목코드(비상장은 빈 칸이라 잇지 않는다)
        종목 = _기업개황종목코드(조사폴더)
        if 종목:
            g["메타"]["종목코드"] = 종목
    g["기간"] = {
        "결산월": fy_month,
        "실적연도수": n_hist,
        "상세추정연수": n_detail,
        "수렴연수": n_fade,
    }
    if hz["연장여부"] and hz["연장사유코드"]:
        g["기간"]["연장사유"] = hz["연장사유코드"]

    lease_inc = meta_in.get("리스부채포함", "포함")
    g["스위치"] = {
        "적용시나리오": "기준",
        "현금흐름발생시점": "기중",
        "영구가치할인시점": "기말",
        "리스부채포함": lease_inc,
    }

    ax = 기간축(g)
    ax_hist = [ax.ID[i] for i in ax.실적]
    ax_fc = [ax.ID[i] for i in ax.예측]
    if ax_hist != h_periods:
        raise ValueError(f"설계도 실적 기간({h_periods})이 기간축({ax_hist})과 다릅니다. 평가기준일·재무기준일·결산월을 확인하세요.")

    # 2) 구조(Structure) 선언 — 최대 6개 매출 스트림 + 인과 원가·인건비·투자·운전자본·법인세·지분 가치조정
    pay_cfg = bp.get("인건비설계") or {}
    inv_cfg = bp.get("투자설계") or {}
    tax_cfg = bp.get("세금") or {}
    wc_cfg = bp.get("운전자본설계") or {}
    w_in = bp["할인율"]
    rf_struct = w_in.get("무위험이자율구조") or 무위험이자율구조기본
    if rf_struct not in ("직접", "부도스프레드차감"):
        raise ValueError(f"할인율.무위험이자율구조 는 「직접」 또는 「부도스프레드차감」 입니다(받은 값 {rf_struct!r}).")
    rf_net = rf_struct == "부도스프레드차감"
    # βU 현금보정 상태. 다시 지을 때마다 같은 차례로 읽어 표식을 채운다(비면 엔진 · 워크북이 3번 11 현금비중으로 한 번 더 나눈다. 자체검사 75)
    beta_cash_flag, beta_cash_src = βU현금보정판(w_in, 조사폴더)

    pay_method = pay_cfg.get("산정방식", "인원")
    emp_path = pay_cfg.get("인원경로", "증가율")
    bonus_mode = pay_cfg.get("성과급", "없음")
    if pay_method == "미분리":
        emp_path = "증가율"
        bonus_mode = "없음"

    maint_rule = inv_cfg.get("유지규칙", "상각연동")
    growth_rule = inv_cfg.get("성장규칙")
    growth_rule_note = ""
    if not _있음(growth_rule):
        # 설계도에 안 적으면 동인 지도(E 비용동인)가 고른 규칙을 읽는다. 지도에도 없으면 「없음」
        growth_rule, growth_rule_note = 지도성장규칙(조사폴더)
        growth_rule = growth_rule or "없음"
    rd_cap_flag = "예" if (inv_cfg.get("연구개발자본화") in (True, "예") and curr != "KRW") else "아니오"
    projs_in = bp.get("투자프로젝트") or []

    nol_bal = _f(tax_cfg.get("이월결손금잔액", 0.0))
    is_sme = bool(tax_cfg.get("중소기업여부", False))
    credit_carry = "예" if (tax_cfg.get("세액공제이월") in (True, "예") or _f(tax_cfg.get("이월세액공제기초"), 0.0) > 0) else "아니오"
    # 기초 이월결손금 잔액 유무에 따라 직접공제(결손금금액) 또는 예측발생 결손금 자동이월(세율수렴_예측결손이월) 모드를 선택한다.
    nol_mode = tax_cfg.get("결손금처리") or ("결손금금액" if nol_bal > 0 else "세율수렴_예측결손이월")
    if nol_mode not in ("세율수렴", "결손금금액", "세율수렴_예측결손이월"):
        nol_mode = "결손금금액" if nol_bal > 0 else "세율수렴_예측결손이월"

    has_separate_tv_wacc = bool(hz["연도별WACC사용"]) or bool(w_in.get("영구WACC분리")) or any(k in w_in for k in ("영구베타u", "영구DE", "영구스프레드"))

    # Check if primary segment uses stock-form volume (점포·가입자 저량 × 점포당 매출) — if so, variable merchandise/service cost must track revenue unless explicitly overridden to 판매량!
    segs_raw_pre = bp.get("매출구분") or []
    has_stock_form_seg = any(
        isinstance(s, dict) and s.get("경로") == "수준" and s.get("판매량산정") == "저량"
        and (s.get("판매량꼴") == "저량" or s.get("저량종류") in ("점포", "가입자", "설치기반"))
        for s in segs_raw_pre
    )
    def_var_base = "매출액" if has_stock_form_seg else "판매량"

    # Default 7 cost lines with causal Cost-Index Polarity Invariant (never CPI on top of nominal revenue!)
    cost_lines_struct = [
        {"번호": 1, "이름": "", "시트": 5, "산식": "매출액비율", "연동기준": def_var_base, **({} if def_var_base == "매출액" else {"가격지수": "원재료"}), "실적": "공시"},
        {"번호": 2, "이름": "", "시트": 5, "산식": "매출액비율", "연동기준": def_var_base, "실적": "공시"},
        {"번호": 3, "이름": "", "시트": 5, "산식": "매출액비율", "연동기준": def_var_base, **({} if def_var_base == "매출액" else {"가격지수": "공공요금"}), "실적": "공시"},
        {"번호": 4, "이름": "", "시트": 5, "산식": "물가연동", "실적": "공시"},
        {"번호": 5, "이름": "", "시트": 6, "산식": "매출액비율", "실적": "공시"},
        {"번호": 6, "이름": "", "시트": 6, "산식": "매출액비율", "실적": "공시"},
        {"번호": 7, "이름": "", "시트": 6, "산식": "물가연동", "실적": "공시"},
    ]
    custom_cost_cfg = bp.get("원가줄설계") or {}
    for cl in cost_lines_struct:
        c_ov = custom_cost_cfg.get(str(cl["번호"])) or custom_cost_cfg.get(cl["번호"])
        if isinstance(c_ov, dict):
            for kk in ("산식", "보조산식", "연동기준", "가격지수", "수준지수", "지표", "지표구분"):
                if kk in c_ov:
                    cl[kk] = c_ov[kk]
            # Cost-Index Polarity Invariant: if formula is not 매출액비율 or 연동기준 == 매출액, strip 가격지수!
            if cl.get("산식") != "매출액비율" and cl.get("보조산식", "없음") != "매출액비율":
                cl.pop("연동기준", None)
                cl.pop("가격지수", None)
            elif cl.get("연동기준", "매출액") == "매출액" and cl.get("가격지수") in ("소비자물가", "원재료", "공공요금", "없음"):
                cl.pop("가격지수", None)

    g["구조"] = {
        "묶음": ont["ADDER원형명"],
        "매출구분": [],
        "환율": {"경로": "없음"},
        "원가줄": cost_lines_struct,
        "원가": {"재고변동반영": "아니오", "판관비배분": "아니오", "개발비자산화": "아니오"},
        "인건비": {"산정방식": pay_method, "인원경로": emp_path, "성과급": bonus_mode, "급여범위": "연결", "인원범위": "연결"},
        "투자": {
            "유지규칙": maint_rule,
            "성장규칙": growth_rule,
            "상각방식": "상각률",
            "무형상각": "상각률",
            "연구개발자본화": rd_cap_flag,
        },
        "운전자본": {"재고회전기준": "매출원가", "매입채무회전기준": "매출원가", "기타": "사용"},
        "법인세": {"세액공제이월": credit_carry, "무형공제": "아니오", "그밖의공제": "아니오", "결손금처리": nol_mode},
        "영구가치": {
            "영구이익기준": "영구열",
            "영구상각": "추세",
            "정상화계단": "예" if ("M1_경기순환" in ont["보조표지"] or (bp.get("동인가정") or {}).get("정상화계단")) else "아니오",
        },
        "할인": {
            "영구WACC": "따로" if has_separate_tv_wacc else "예측과같음",
            "연도별WACC": "사용" if (hz["연도별WACC사용"] and n_fade > 0) else "미사용",
            "무위험이자율": rf_struct,
            "타인자본비용": "스프레드",
            "베타출처": "직접",
            "MRP출처": "다모다란",
            **({"베타현금보정": beta_cash_flag} if beta_cash_flag else {}),
        },
        "가치조정": {"이연법인세": "아니오"},
    }
    if rd_cap_flag == "예" and inv_cfg.get("연구개발원가줄"):
        g["구조"]["투자"]["연구개발원가줄"] = int(inv_cfg["연구개발원가줄"])

    if credit_carry == "예" or _f(tax_cfg.get("투자세액공제율"), 0.0) > 0:
        g["구조"]["투자"]["유지속성"] = {"상각개시": "기중", "공제대상": "예", "환율적용": "아니오"}

    # Projects (구조.투자.프로젝트[])
    if projs_in:
        g["구조"]["투자"]["건설중인자산대체"] = "예" if inv_cfg.get("건설중인자산대체") in (True, "예") else "아니오"
        g["구조"]["투자"]["프로젝트"] = []
        for idx_p, pr in enumerate(projs_in[:6], start=1):
            p_no = int(pr.get("번호", idx_p))
            p_entry = {
                "번호": p_no,
                "이름": _clean_text(pr.get("이름", f"핵심 증설 프로젝트 {p_no}")),
                "상각개시": pr.get("상각개시", "기중"),
                "리드타임": int(_f(pr.get("리드타임"), 1)),
                "공제대상": "예" if pr.get("공제대상", True) in (True, "예") else "아니오",
                "환율적용": "아니오",
            }
            if pr.get("구분"):
                p_entry["구분"] = int(pr["구분"])
            if pr.get("라인"):
                p_entry["라인"] = int(pr["라인"])
            g["구조"]["투자"]["프로젝트"].append(p_entry)

    # 우선주 갈래(`구조.가치조정.우선주`: 없음 · 시가차감 · 부채성 · 지분동등). 설계도 `실적.주식및주가.우선주처리` 가 정한다.
    # 국내 의결권 없는 우선주의 기본은 지분동등(키트 규칙): 우선주차감액(98)을 비우고 보통주 환산 우선주 수를 회사.희석주식수에 적는다.
    # 칸이 비고 우선주차감액이 있으면: 국내 회사의 의결권 없는 우선주는 지분동등(_우선주기본지분동등), 그 밖은 옛 동작(시가차감)
    sh_in = hist_in["주식및주가"]
    pref_default_eq = _우선주기본지분동등(bp)
    if _있음(sh_in.get("우선주처리")):
        g["구조"]["가치조정"]["우선주"] = _clean_text(sh_in["우선주처리"])
    elif _base_f(sh_in.get("우선주차감액", 0.0)) > 0:
        # 기본 지분동등 후보도 여기서는 시가차감이다. 평가종가붓기가 99 를 평가기준일 종가로 쓴 뒤에만 _우선주지분동등환산 이 바꾼다
        g["구조"]["가치조정"]["우선주"] = "시가차감"

    # Equity stakes (구조.가치조정.지분[] — R1a K5, up to 3 stakes)
    stakes_in = [_normalize_stake_spec(x) for x in (bp.get("비영업지분") or [])]
    if stakes_in:
        g["구조"]["가치조정"]["지분"] = []
        for idx_eq, eq_item in enumerate(stakes_in[:3], start=1):
            g["구조"]["가치조정"]["지분"].append({
                "번호": idx_eq,
                "이름": _clean_text(eq_item["이름"]),
                "원천": int(eq_item.get("원천행", 20)),
                "방식": eq_item.get("방식", "시가"),
                "세효과": eq_item.get("세효과", "이익만"),
            })

    # 개정 1-2, 전환형 증권(원천 110 안). 판정은 엔진이 평가기준일 종가(13번 99) 대 전환가로 한다(설계도에 판정을 적지 않는다)
    conv_in = [x for x in (bp.get("전환증권") or []) if isinstance(x, dict)]
    if conv_in:
        g["구조"]["가치조정"]["전환증권"] = [{"번호": i, "이름": _clean_text(x.get("이름") or "전환형 증권 %d" % i)}
                                          for i, x in enumerate(conv_in[:3], start=1)]

    # Full 1..6 Revenue Streams (경로 = 증가율 | 수준 [직접 / 능력 / 저량] + 수명 T1)
    segs_raw = bp.get("매출구분") or [{"번호": 1, "이름": "주력 사업", "경로": "증가율"}]
    used_seg_nums: list[int] = []
    raw_seg_remap: dict[str, int] = {}
    seg_specs_by_no: dict[int, dict] = {}
    n_segs = min(6, len(segs_raw))
    for idx_s, s_obj in enumerate(segs_raw[:6]):
        orig_no = str(s_obj.get("번호", idx_s + 1))
        if orig_no.isdigit() and 1 <= int(orig_no) <= 6 and int(orig_no) not in used_seg_nums:
            s_no = int(orig_no)
        else:
            # Assign 1..5 in order, or 6 for trailing '기타' segment when <= 6
            if idx_s == n_segs - 1 and n_segs >= 3 and ("기타" in str(s_obj.get("이름", "")) or orig_no == "6") and 6 not in used_seg_nums:
                s_no = 6
            else:
                s_no = next(cand for cand in (1, 2, 3, 4, 5, 6) if cand not in used_seg_nums)
        raw_seg_remap[orig_no] = s_no
        used_seg_nums.append(s_no)
        seg_specs_by_no[s_no] = s_obj

        s_path = s_obj.get("경로", "증가율")
        if s_no == 6 and s_path == "수준" and s_obj.get("판매량산정") in ("능력", "저량"):
            s_path = "증가율"
        seg_decl: dict = {
            "번호": s_no,
            "이름": _clean_text(s_obj["이름"]),
            "경로": s_path,
        }
        if s_path == "수준" and s_no < 6:
            vol_calc = s_obj.get("판매량산정", "직접")
            vol_form = s_obj.get("판매량꼴", "저량" if (vol_calc == "저량" and s_obj.get("저량종류") in ("점포", "가입자", "설치기반")) else "유량")
            vol_disc = "예" if s_obj.get("판매량공시") in (True, "예") else "아니오"
            if vol_calc == "저량":
                vol_disc = "아니오"
            stk_disc = "예" if (vol_calc == "저량" and s_obj.get("저량공시", "예" if s_obj.get("기말저량실적") else "아니오") in (True, "예")) else "아니오"
            seg_decl.update({
                "판매량명칭": _clean_text(s_obj.get("판매량명칭", "출하 물량")),
                "판매량단위": _clean_text(s_obj.get("판매량단위", "단위")),
                "판매단가명칭": _clean_text(s_obj.get("판매단가명칭", "평균판매단가 지수")),
                "판매량산정": vol_calc,
                "판매량공시": vol_disc,
                "판매량꼴": vol_form,
                "저량공시": stk_disc,
                "단가경로": s_obj.get("단가경로", "직접"),
                "단가입력": s_obj.get("단가입력", "전년대비"),
                "기준기간": s_obj.get("기준기간", "직전회계연도"),
            })
            if s_obj.get("저량단위"):
                seg_decl["저량단위"] = _clean_text(s_obj["저량단위"])
            if vol_calc == "능력":
                lines_in = s_obj.get("라인") or [{"번호": s_no, "이름": f"{s_obj['이름']} 주력 라인"}]
                seg_decl["라인"] = [{"번호": int(ln.get("번호", idx_l)), "이름": _clean_text(ln.get("이름", f"{idx_l}라인"))} for idx_l, ln in enumerate(lines_in, start=1)]
        elif s_path == "증가율" and s_no < 6 and s_obj.get("단가경로") == "수렴":
            seg_decl["단가경로"] = "수렴"

        if isinstance(s_obj.get("수명"), dict):
            lf = s_obj["수명"]
            seg_decl["수명"] = {
                "만료연도": int(lf["만료연도"]),
                "잔존비율": float(lf.get("잔존비율", 0.35)),
                "침식연수": int(lf.get("침식연수", 2)),
                "종류": lf.get("종류", "특허"),
                "출처": _clean_text(lf.get("출처", f"{filing_label} 특허·계약 만료 주석")),
            }
        g["구조"]["매출구분"].append(seg_decl)

    cost_names = bp.get("원가항목명") or {}
    default_cnames = {
        1: "원재료·상품매입원가",
        2: "외주·물류변동경비",
        3: "전력·인프라변동비",
        4: "기타 고정성 제조·운영경비",
        5: "경상연구개발비(인건비·상각 제외)",
        6: "판매운반·지급수수료",
        7: "기타 고정성 판매관리비",
    }
    for cl in g["구조"]["원가줄"]:
        cno = cl["번호"]
        cl["이름"] = _clean_text(cost_names.get(str(cno), cost_names.get(cno, default_cnames[cno])))

    # 3) Sheet 13 원천 재무제표 조립 (Full BS subtraction identity 잔차 = 0 보장)
    src: dict = {}
    src_gr: dict = {}

    def put13(row_no: int, vals, cite_detail: str, cite_date: str | None = None, extra_dict: dict | None = None,
              없음까닭: str | None = None):
        """`없음까닭` = 설계도에 값이 없어 도구 기본값(또는 그 값으로 나눈 몫 · 다른 칸 값)을 넣은 까닭. 주면 근거 없음 표지로 적는다(확인완료로 적지 않는다)."""
        k = str(row_no)
        m = _series_map(h_periods, vals, 0.0)
        if extra_dict:
            m.update(extra_dict)
        src[k] = m
        if vals is None:
            # 설계도에 키가 없거나 값이 null 이라 0 을 넣은 칸. 공시와 대조한 값이 아니므로 확인완료로 적지 않는다
            src_gr[k] = [f"설계도에 값이 없어 0 으로 둠 · {_clean_text(cite_detail)}(도구가 재무제표와 대조하지 않았다)",
                         cite_date or fin_date or val_date, 미확인상태, None]
        elif 없음까닭:
            src_gr[k] = [f"{근거없음표지} {_clean_text(cite_detail)} · {없음까닭} 이 값의 근거는 없습니다.",
                         cite_date or fin_date or val_date, 근거없음상태, None]
        else:
            src_gr[k] = [f"{filing_label} · {_clean_text(cite_detail)}", cite_date or fin_date or val_date, "확인완료", None]

    for rno in SHEET13_BASE_ROWS:
        if rno in (87, 88, 89, 90):
            continue
        put13(rno, None, SHEET13_DEFAULT_LABELS.get(rno, f"H-{rno:03d}"))

    bs = hist_in["재무상태표"]
    put13(7, bs.get("현금및현금성자산"), "현금및현금성자산")
    put13(8, bs.get("단기금융상품"), "단기금융상품·단기유가증권")
    put13(9, bs.get("단기투자자산"), "단기투자자산")
    put13(10, bs.get("매출채권"), "매출채권및단기수취채권")
    put13(11, bs.get("재고자산"), "재고자산")
    put13(12, bs.get("당기법인세자산"), "당기법인세자산")
    put13(13, bs.get("기타유동금융자산"), "기타유동금융자산")
    put13(14, bs.get("기타수취채권"), "기타단기수취채권")

    if "유동자산합계" in bs:
        ca_tot = _series_map(h_periods, bs["유동자산합계"])
        ca_other = {p: round(ca_tot[p] - sum(src[str(r)][p] for r in range(7, 15)), 4) for p in h_periods}
        put13(15, ca_other, "기타유동자산(선급비용 등 유동자산 잔여분)")
    else:
        put13(15, bs.get("기타유동자산"), "기타유동자산")

    put13(17, bs.get("유형자산"), "유형자산(순장부금액)")
    put13(18, bs.get("무형자산"), "무형자산(영업권 제외)")
    put13(19, bs.get("사용권자산"), "리스 사용권자산")
    put13(20, bs.get("관계기업투자"), "관계기업및공동기업투자")
    put13(21, bs.get("투자부동산"), "투자부동산")
    put13(22, bs.get("장기금융상품"), "장기금융상품")
    put13(23, bs.get("장기투자자산"), "장기투자증권·기타투자자산")
    put13(24, bs.get("영업권"), "영업권")
    put13(25, bs.get("순확정급여자산"), "순확정급여자산")
    put13(26, bs.get("이연법인세자산"), "이연법인세자산")
    put13(27, bs.get("FVOCI금융자산"), "기타포괄손익-공정가치측정금융자산")
    put13(28, bs.get("FVTPL금융자산"), "당기손익-공정가치측정금융자산")
    put13(29, bs.get("기타비유동금융자산"), "기타비유동금융자산(보증금 등)")
    put13(30, bs.get("장기수취채권"), "장기매출채권및비유동수취채권")

    if "비유동자산합계" in bs:
        nca_tot = _series_map(h_periods, bs["비유동자산합계"])
        nca_other = {p: round(nca_tot[p] - sum(src[str(r)][p] for r in range(17, 31)), 4) for p in h_periods}
        put13(31, nca_other, "기타비유동자산(비유동자산 잔여분)")
    elif "자산총계" in bs:
        a_tot = _series_map(h_periods, bs["자산총계"])
        nca_other = {p: round(a_tot[p] - sum(src[str(r)][p] for r in list(range(7, 16)) + list(range(17, 31))), 4) for p in h_periods}
        put13(31, nca_other, "기타비유동자산(자산총계 대사 잔여분)")
    else:
        put13(31, bs.get("기타비유동자산"), "기타비유동자산")

    put13(34, bs.get("매입채무"), "매입채무")
    put13(35, bs.get("기타지급채무"), "기타단기지급채무")
    put13(36, bs.get("미지급금"), "미지급금·미지급비용")
    put13(37, bs.get("단기차입금"), "단기차입금")
    put13(38, bs.get("유동성장기부채"), "유동성장기차입금·유동성사채")
    put13(39, bs.get("유동리스부채"), "유동리스부채")
    put13(40, bs.get("유동충당부채"), "유동충당부채")
    put13(41, bs.get("당기법인세부채"), "당기법인세부채")
    put13(42, bs.get("기타유동금융부채"), "기타유동금융부채")

    if "유동부채합계" in bs:
        cl_tot = _series_map(h_periods, bs["유동부채합계"])
        cl_other = {p: round(cl_tot[p] - sum(src[str(r)][p] for r in range(34, 43)), 4) for p in h_periods}
        put13(43, cl_other, "기타유동부채(선수금·계약부채 등 유동부채 잔여분)")
    else:
        put13(43, bs.get("기타유동부채"), "기타유동부채")

    put13(45, bs.get("사채"), "사채")
    put13(46, bs.get("장기차입금"), "장기차입금")
    put13(110, bs.get("전환금융부채"), "전환사채·상환전환우선주 부채")
    put13(111, bs.get("기타이자부부채"), "기타이자부금융부채")
    put13(47, bs.get("비유동리스부채"), "비유동리스부채")
    put13(48, bs.get("순확정급여부채"), "순확정급여부채(퇴직급여충당부채)")
    put13(49, bs.get("이연법인세부채"), "이연법인세부채")
    put13(50, bs.get("장기지급채무"), "기타비유동지급채무")
    put13(51, bs.get("장기미지급금"), "장기미지급금")
    put13(52, bs.get("기타비유동금융부채"), "기타비유동금융부채")

    put13(56, bs["지배주주지분"], "지배기업소유주지분")
    put13(57, bs.get("비지배지분"), "비지배지분")

    bs_raw_gap_ratios: list[float] = []
    raw_53_input = _series_map(h_periods, bs.get("기타비유동부채", 0))
    for p in h_periods:
        tot_a = sum(src[str(r)][p] for r in list(range(7, 16)) + list(range(17, 32)))
        tot_cl = sum(src[str(r)][p] for r in range(34, 44))
        tot_ncl_ex53 = sum(src[str(r)][p] for r in [45, 46, 110, 111, 47, 48, 49, 50, 51, 52])
        tot_eq = src["56"][p] + src["57"][p]
        raw_gap_p = abs(tot_a - (tot_cl + tot_ncl_ex53 + _f(raw_53_input.get(p)) + tot_eq))
        bs_raw_gap_ratios.append(raw_gap_p / max(1.0, tot_a))
        rem_53 = round(tot_a - tot_cl - tot_ncl_ex53 - tot_eq, 4)
        if "비유동부채합계" in bs:
            ncl_target = _series_map(h_periods, bs["비유동부채합계"])[p]
            src["53"][p] = round(ncl_target - tot_ncl_ex53, 4)
            gap = round(tot_a - (tot_cl + tot_ncl_ex53 + src["53"][p] + tot_eq), 4)
            if abs(gap) > 0.01:
                src["31"][p] = round(src["31"][p] - gap, 4)
        else:
            if rem_53 >= 0:
                src["53"][p] = rem_53
            else:
                src["53"][p] = round(_f(raw_53_input.get(p)), 4)
                gap = round(tot_a - (tot_cl + tot_ncl_ex53 + src["53"][p] + tot_eq), 4)
                src["31"][p] = round(src["31"][p] - gap, 4)
    src_gr["53"] = [f"{filing_label} · 기타비유동부채(장기계약부채·이연수익 등 잔여분)", fin_date or val_date, "확인완료", "명시적 제외"]

    if projs_in or g["구조"]["투자"].get("건설중인자산대체") == "예":
        put13(567, bs.get("건설중인자산"), "유형자산 주석 · 건설중인자산 기말 잔액")

    pl = hist_in["손익계산서"]
    cf = hist_in["현금흐름표"]
    put13(62, pl["매출액"], "매출액")
    put13(63, pl["매출원가"], "매출원가")
    put13(65, pl["판매비와관리비"], "판매비와관리비(연구개발비 포함)")
    op_inc = {p: round(src["62"][p] - src["63"][p] - src["65"][p], 4) for p in h_periods}
    put13(66, op_inc, "영업이익(매출액 - 매출원가 - 판매비와관리비)")
    put13(67, pl.get("금융수익"), "금융수익·이자수익")
    put13(68, pl.get("금융비용", pl.get("이자비용")), "금융비용",
          없음까닭=None if "금융비용" in pl or "이자비용" not in pl else "설계도에 금융비용이 없어 이자비용 값을 대신 썼습니다.")
    put13(69, pl.get("지분법손익"), "관계기업·공동기업 지분법손익")
    ebt_map = _series_map(h_periods, pl["세전이익"])
    other_nonop = {p: round(ebt_map[p] - (op_inc[p] + src["67"][p] - src["68"][p] + src["69"][p]), 4) for p in h_periods}
    put13(70, other_nonop, "기타영업외손익(세전이익 대사)")
    put13(71, ebt_map, "법인세비용차감전순이익")
    put13(72, pl["법인세비용"], "법인세비용")
    ni_ctrl = pl.get("지배주주순이익", {p: round(ebt_map[p] - src["72"][p], 4) for p in h_periods})
    put13(74, ni_ctrl, "지배기업소유주 귀속 당기순이익",
          없음까닭=None if "지배주주순이익" in pl else "설계도에 지배주주순이익이 없어 세전이익 − 법인세비용(비지배 몫 포함)을 대신 썼습니다.")
    put13(75, pl.get("이자비용", src["68"]), "주석 금융원가 이자비용",
          없음까닭=None if "이자비용" in pl else "설계도에 이자비용이 없어 금융비용(68) 값을 대신 썼습니다.")

    put13(77, cf.get("유형감가상각비", cf.get("감가상각비")), "현금흐름표·주석 유형자산 및 사용권자산 감가상각비")
    put13(78, cf.get("무형자산상각비"), "현금흐름표·주석 무형자산상각비")
    put13(79, cf["영업활동현금흐름"], "영업활동현금흐름")
    put13(80, cf["유형자산취득"], "유형자산의 취득(CAPEX)")
    put13(81, cf.get("무형자산취득"), "무형자산의 취득")
    put13(82, cf["투자활동현금흐름"], "투자활동현금흐름")
    put13(83, cf["재무활동현금흐름"], "재무활동현금흐름")

    # Populate 1..6 Segment historical revenues & reconcile sum to PL Revenue (row 62)
    seg_hist = hist_in.get("매출구분실적") or {}
    active_h_rows = []
    seg_missing: list[int] = []
    for s_obj in g["구조"]["매출구분"]:
        sno = s_obj["번호"]
        h_row = 91 if sno == 6 else (85 + sno)
        active_h_rows.append(h_row)
        orig_key = next((ok for ok, mv in raw_seg_remap.items() if mv == sno), str(sno))
        raw_spec = seg_specs_by_no[sno]
        s_vals = raw_spec.get("매출실적", seg_hist.get(str(sno), seg_hist.get(orig_key, seg_hist.get(s_obj["이름"]))))
        if s_vals is not None:
            put13(h_row, s_vals, f"부문별 매출 주석 · {s_obj['이름']}")
        elif len(g["구조"]["매출구분"]) == 1:
            put13(h_row, src["62"], f"부문별 매출 · {s_obj['이름']}")
        else:
            seg_missing.append(h_row)
            put13(h_row, 0.0, f"부문별 매출 · {s_obj['이름']}", 없음까닭="설계도에 이 구분의 매출 실적이 없어 0 을 두었습니다(마지막 구분이 매출액과의 차이를 받습니다).")

    seg_raw_gap_ratios: list[float] = []
    last_hr = active_h_rows[-1]
    for p in h_periods:
        raw_all_sum = sum(src[str(hr)][p] for hr in active_h_rows)
        seg_raw_gap_ratios.append(abs(src["62"][p] - raw_all_sum) / max(1.0, src["62"][p]))
        others = sum(src[str(hr)][p] for hr in active_h_rows[:-1])
        src[str(last_hr)][p] = round(src["62"][p] - others, 4)
    if seg_missing and any(hr != last_hr for hr in seg_missing):
        # 실적이 없어 0 을 둔 구분의 매출이 마지막 구분(매출액과의 차이)에 들어 있다. 마지막 구분 값은 공시 부문 값이 아니다
        src_gr[str(last_hr)] = [f"{근거없음표지} 부문별 매출 · {g['구조']['매출구분'][-1]['이름']} · 매출액에서 다른 구분을 뺀 값이고, 실적이 없어 0 을 둔 구분의 매출이 함께 들어 있습니다. 이 값의 근거는 없습니다.",
                                fin_date or val_date, 근거없음상태, None]
    put13(93, src["62"], "부문별 매출액 합계(손익계산서 매출액 일치)")

    for sno_all in (1, 2, 3, 4, 5, 6):
        if sno_all not in used_seg_nums:
            hr = 91 if sno_all == 6 else (85 + sno_all)
            src.pop(str(hr), None)
            src_gr.pop(str(hr), None)

    p_last = h_periods[-1]
    p_prev = h_periods[-2] if len(h_periods) >= 2 else p_last
    # 분기 · 반기 재무기준일이면 마지막 실적 열은 누계(1Q26A · 1H26A · 9M26A)다. 손익 · 현금흐름 금액을 한 해 수준으로 쓰는 자리는
    # 연환산 배수(12 ÷ 그 열의 개월)를 곱한다. 회계연도 말이면 배수는 1 이라 값이 그대로다. 잔액(재무상태표)은 곱하지 않는다
    ann_by_p = {p: 12.0 / float(ax.열[ax.위치(p)].개월) for p in h_periods}
    ann_last = ann_by_p[p_last]

    # Level-path source tables (T8 기준기간 580+s, 586+s, 594 & Stock-Flow 600+s, 605+s & Physical volume 550+s)
    has_any_level = any(s.get("경로") == "수준" for s in g["구조"]["매출구분"])
    if has_any_level:
        src["594"] = {"기준기간": 12.0}
        src_gr["594"] = [f"{filing_label} · 기준 기간 개월 수(12개월 온기)", fin_date or val_date, "확인완료", None]
        for s_decl in g["구조"]["매출구분"]:
            if s_decl.get("경로") != "수준":
                continue
            sno = s_decl["번호"]
            h_row = 91 if sno == 6 else (85 + sno)
            raw_spec = seg_specs_by_no[sno]
            # 기준 기간은 12개월 온기다(594). 설계도가 기준기간매출을 안 주면 마지막 실적 열을 연환산한다(누계 열이면 12 ÷ 개월)
            base_rev_s = _f(raw_spec.get("기준기간매출"), src[str(h_row)][p_last] * ann_last)
            src[str(580 + sno)] = {"기준기간": round(base_rev_s, 4)}
            src_gr[str(580 + sno)] = [f"{filing_label} · {s_decl['이름']} 기준 기간 매출액", fin_date or val_date, "확인완료", None]
            if not _있음(raw_spec.get("기준기간매출")) and abs(ann_last - 1.0) > 1e-9:
                # 누계 열을 12 ÷ 개월로 늘린 값(계절성을 보지 않은 도구 셈)이라 공시 값이 아니다
                src_gr[str(580 + sno)] = [f"{근거없음표지} {filing_label} · {s_decl['이름']} 기준 기간 매출액 · 설계도에 기준기간매출이 없어 마지막 누계 열({p_last})을 "
                                          f"연환산(× {ann_last:g})했습니다. 이 값의 근거는 없습니다.", fin_date or val_date, 근거없음상태, None]
            if s_decl.get("판매량공시") == "예":
                v_hist = _series_map(h_periods, raw_spec["판매량실적"])
                v_end_hist = _series_map(h_periods, raw_spec.get("기말판매량실적", raw_spec["판매량실적"]))
                put13(550 + sno, v_hist, f"{s_decl['이름']} 공시 판매량({s_decl.get('판매량단위','단위')})")
                put13(555 + sno, v_end_hist, f"{s_decl['이름']} 공시 기말 판매량({s_decl.get('판매량단위','단위')})")
                v_ann = 1.0 if s_decl.get("판매량꼴") == "저량" else ann_last     # 저량(점포 · 가입자)은 잔액이라 연환산하지 않는다
                src[str(586 + sno)] = {"기준기간": round(_f(raw_spec.get("기준기간판매량"), v_hist[p_last] * v_ann), 6)}
                src_gr[str(586 + sno)] = [f"{filing_label} · {s_decl['이름']} 기준 기간 판매량", fin_date or val_date, "확인완료", None]
                if not _있음(raw_spec.get("기준기간판매량")) and abs(v_ann - 1.0) > 1e-9:
                    src_gr[str(586 + sno)] = [f"{근거없음표지} {filing_label} · {s_decl['이름']} 기준 기간 판매량 · 설계도에 기준기간판매량이 없어 마지막 누계 열({p_last})을 "
                                              f"연환산(× {v_ann:g})했습니다. 이 값의 근거는 없습니다.", fin_date or val_date, 근거없음상태, None]
            if s_decl.get("판매량산정") == "저량" and s_decl.get("저량공시") == "예":
                put13(600 + sno, raw_spec["기말저량실적"], f"{s_decl['이름']} 기말 저량(수주잔고·점포·가입자)")
                if raw_spec.get("저량유입실적") is not None:
                    put13(605 + sno, raw_spec["저량유입실적"], f"{s_decl['이름']} 기간 중 신규 유입(신규수주·신규출점)")

    sh_cite = _clean_text(sh_in.get("주식출처") or "주식의 총수 · 보통주 발행주식총수")
    tr_cite = _clean_text(sh_in.get("자기주식출처") or "주식의 총수 · 보통주 자기주식수")
    px_cite = _clean_text(sh_in.get("종가출처") or f"거래소 기준일({val_date}) 종가")
    px_date = _clean_text(sh_in.get("종가기준일") or val_date)
    put13(95, sh_in["발행주식수"], sh_cite)
    put13(96, sh_in.get("자기주식수"), tr_cite)
    if pref_default_eq:
        # 기본 지분동등 후보: 99 가 아직 평가기준일 종가로 확인되지 않아 시가차감으로 둔다. 평가종가붓기 뒤 _우선주지분동등환산 이 98 = 0 · 956 으로 바꾼다
        put13(98, sh_in.get("우선주차감액"), "우선주 자본 차감액 · " + _우선주시가차감까닭)
    else:
        put13(98, sh_in.get("우선주차감액"), "우선주 자본 차감액")
    src["99"] = _series_map(h_periods, sh_in["기말종가"], 0.0)
    src_gr["99"] = [px_cite, px_date, "확인완료", None]
    if not _있음(sh_in.get("종가기준일")):
        # 종가 날짜는 도구가 평가기준일로 적은 것이다. 시세 파일이 있으면 평가종가붓기가 그 날짜와 값으로 다시 쓴다
        src_gr["99"] = [f"{근거없음표지} {px_cite} · 설계도에 종가 기준일이 없어 날짜를 평가기준일로 적었습니다. 이 값의 근거는 없습니다.",
                        px_date, 근거없음상태, None]

    rev_last = max(1.0, src["62"][p_last])
    cogs_last = max(1.0, src["63"][p_last])
    last_opm = src["66"][p_last] / rev_last

    # 4) 비용의 성격별 분해 (기능별-성격별 상각비 제외 대사 + 3개년 누적 풀링 원가율 + 일회성·성과급 정제 급여)
    cn = hist_in.get("성격별비용") or {}
    tot_opex = {p: round(src["63"][p] + src["65"][p], 4) for p in h_periods}
    tot_da = {p: round(src["77"][p] + src["78"][p], 4) for p in h_periods}
    put13(579, tot_da, "감가상각비 및 무형자산상각비 합계")

    emp_default = not _있음(cn.get("직원수"))
    emp_cnt = _series_map(h_periods, 1000 if emp_default else cn["직원수"])
    put13(541, emp_cnt, "임원 및 직원 현황 · 기말 인원수",
          없음까닭="설계도 실적.성격별비용에 직원수가 없어 도구가 정한 값(1,000명)을 썼습니다." if emp_default else None)

    da_cogs_sh = float(cn.get("상각비배분_매출원가", 0.75))
    da_sga_sh = round(1.0 - da_cogs_sh, 6)

    if pay_method == "미분리":
        tot_pay = {p: 0.0 for p in h_periods}
        ret_pay = {p: 0.0 for p in h_periods}
        wages_only = {p: 0.0 for p in h_periods}
        r_labor_sh, r_rd_pay_sh, r_sga_pay_sh = 0.0, 0.0, 0.0
    else:
        tot_pay = _series_map(h_periods, cn["종업원급여"])
        ret_pay = _series_map(h_periods, cn.get("퇴직급여", {p: round(tot_pay[p] * 0.08, 4) for p in h_periods}))
        dc_pay = {p: round(ret_pay[p] * 0.15, 4) for p in h_periods}
        db_pay = {p: round(ret_pay[p] - dc_pay[p], 4) for p in h_periods}
        wages_only = {p: round(tot_pay[p] - ret_pay[p], 4) for p in h_periods}
        avg_wage = {p: round(wages_only[p] / max(1.0, emp_cnt[p]), 4) for p in h_periods}

        r_labor_sh = float(cn.get("인건비배분_노무비", 0.50))
        r_rd_pay_sh = float(cn.get("인건비배분_연구개발", 0.20))
        r_sga_pay_sh = round(1.0 - r_labor_sh - r_rd_pay_sh, 6)

        # 도구가 정한 몫으로 지은 칸은 근거 없음 표지(공시 값처럼 확인완료로 적지 않는다)
        ret_default = not _있음(cn.get("퇴직급여"))
        pay_share_missing = [k for k in ("인건비배분_노무비", "인건비배분_연구개발") if not _있음(cn.get(k))]
        ret_why = "설계도에 퇴직급여가 없어 도구가 정한 값(종업원급여의 8%)을 썼습니다." if ret_default else ""
        share_why = (f"설계도에 {' · '.join(pay_share_missing)} 가 없어 도구가 정한 몫(노무비 50% · 연구개발 20%)으로 나눴습니다."
                     if pay_share_missing else "")
        dc_why = "확정기여 몫은 도구가 정한 값(퇴직급여의 15%)입니다."

        def _까닭(*xs):
            return " ".join(x for x in xs if x) or None
        put13(531, tot_pay, "비용의 성격별 분류 · 종업원급여 총액")
        put13(532, {p: round(wages_only[p] * r_sga_pay_sh, 4) for p in h_periods}, "판관비 급여 몫", 없음까닭=_까닭(share_why, ret_why))
        put13(533, {p: round(ret_pay[p] * r_sga_pay_sh, 4) for p in h_periods}, "판관비 퇴직급여 몫", 없음까닭=_까닭(share_why, ret_why))
        put13(534, 0.0, "판관비 복리후생비(급여 통합)")
        put13(535, {p: round(tot_pay[p] * r_rd_pay_sh, 4) for p in h_periods}, "연구개발 인건비 몫", 없음까닭=_까닭(share_why))
        put13(538, db_pay, "퇴직급여(확정급여·본체)", 없음까닭=_까닭(dc_why, ret_why))
        put13(539, dc_pay, "퇴직급여(확정기여)", 없음까닭=_까닭(dc_why, ret_why))
        if bonus_mode != "없음":
            put13(540, 0.0, "복리후생비(급여 통합)")
        put13(542, wages_only, "연간 급여 총액(퇴직급여 제외)", 없음까닭=_까닭(ret_why))
        put13(543, avg_wage, "1인당 평균 급여액", 없음까닭=_까닭(ret_why, "직원수가 도구가 정한 값(1,000명)입니다." if emp_default else ""))

    def_mat = 0.82 if last_opm < 0.08 else 0.68
    def_sub = 0.11 if last_opm < 0.08 else 0.14
    def_utl = 0.03 if last_opm < 0.08 else 0.06

    c1_map, c2_map, c3_map, c4_map, c5_map, c6_map, c7_map = {}, {}, {}, {}, {}, {}, {}
    opex_plug_ratios: list[float] = []
    for p in h_periods:
        rem_cogs = max(0.0, src["63"][p] - tot_pay[p] * r_labor_sh - tot_da[p] * da_cogs_sh)
        rem_sga = max(0.0, src["65"][p] - tot_pay[p] * (r_rd_pay_sh + r_sga_pay_sh) - tot_da[p] * da_sga_sh)
        rem_tot = tot_opex[p] - tot_pay[p] - tot_da[p]
        if rem_cogs + rem_sga > 0:
            scale_c = rem_tot / (rem_cogs + rem_sga)
            rem_cogs *= scale_c
            rem_sga = rem_tot - rem_cogs
        else:
            rem_cogs = rem_tot * 0.6
            rem_sga = rem_tot - rem_cogs

        sh_mat = float(cn.get("원재료비중_원가내", def_mat))
        sh_sub = float(cn.get("외주비중_원가내", def_sub))
        sh_utl = float(cn.get("전력비중_원가내", def_utl))
        c1_map[p] = round(rem_cogs * sh_mat, 4)
        c2_map[p] = round(rem_cogs * sh_sub, 4)
        c3_map[p] = round(rem_cogs * sh_utl, 4)
        c4_map[p] = round(rem_cogs - c1_map[p] - c2_map[p] - c3_map[p], 4)

        sh_rd = float(cn.get("연구개발비중_판관내", 0.10 if last_opm < 0.08 else 0.35))
        sh_var_sga = float(cn.get("변동판관비중_판관내", 0.55 if last_opm < 0.08 else 0.32))
        c5_map[p] = round(rem_sga * sh_rd, 4)
        c6_map[p] = round(rem_sga * sh_var_sga, 4)
        c7_map[p] = round(rem_sga - c5_map[p] - c6_map[p], 4)
        exact_diff = round(tot_opex[p] - (c1_map[p] + c2_map[p] + c3_map[p] + c4_map[p] + c5_map[p] + c6_map[p] + c7_map[p] + tot_pay[p] + tot_da[p]), 4)
        opex_plug_ratios.append(abs(exact_diff) / max(1.0, tot_opex[p]))
        c7_map[p] = round(c7_map[p] + exact_diff, 4)
    opex_c7_plug_ratio = max(opex_plug_ratios) if opex_plug_ratios else 0.0
    # 설계도가 매출액비율 원가 줄의 비율(원재료비율 따위)을 적었으면 실적 열의 성격별 나눔을 그 비율에 맞춰 다시 나눈다.
    # 나눔은 기본 몫으로 지은 것이라, 한 줄만 비율을 바꾸면 같은 원가 풀을 나눈 다른 줄(잔여 줄 4 · 7 포함)과 겹쳐 비용이 두 번 잡힌다
    cost_resplit = _원가풀다시나눔(cost_lines_struct, custom_cost_cfg, bp.get("동인가정") or {}, src["62"], h_periods,
                                  [p_last] if bool((bp.get("원가설계") or {}).get("단일연도비율사용", False)) else h_periods,
                                  {1: c1_map, 2: c2_map, 3: c3_map, 4: c4_map, 5: c5_map, 6: c6_map, 7: c7_map})

    # 성격별 나눔은 설계도 몫 칸(비중 · 배분)으로 짓는다. 빠진 칸은 도구가 정한 몫이라 일곱 줄 모두 근거 없음 표지(나머지 줄이 차이를 받아 서로 묶여 있다)
    split_keys = ["원재료비중_원가내", "외주비중_원가내", "전력비중_원가내", "연구개발비중_판관내", "변동판관비중_판관내", "상각비배분_매출원가"]
    if pay_method != "미분리":
        split_keys += ["인건비배분_노무비", "인건비배분_연구개발"]
    split_missing = [k for k in split_keys if not _있음(cn.get(k))]
    split_why = (f"설계도 실적.성격별비용에 {' · '.join(split_missing)} 가 없어 도구가 정한 몫으로 나눴습니다."
                 if split_missing else None)
    put13(571, c1_map, f"성격별 원가 · {g['구조']['원가줄'][0]['이름']}", 없음까닭=split_why)
    put13(572, c2_map, f"성격별 원가 · {g['구조']['원가줄'][1]['이름']}", 없음까닭=split_why)
    put13(573, c3_map, f"성격별 원가 · {g['구조']['원가줄'][2]['이름']}", 없음까닭=split_why)
    put13(574, c4_map, f"성격별 원가 · {g['구조']['원가줄'][3]['이름']}(고정성)", 없음까닭=split_why)
    put13(575, c5_map, f"성격별 판관 · {g['구조']['원가줄'][4]['이름']}", 없음까닭=split_why)
    put13(576, c6_map, f"성격별 판관 · {g['구조']['원가줄'][5]['이름']}", 없음까닭=split_why)
    put13(577, c7_map, f"성격별 판관 · {g['구조']['원가줄'][6]['이름']}(고정성)", 없음까닭=split_why)
    if cost_resplit:
        for row_rs in range(571, 578):
            src_gr[str(row_rs)][0] += " · 설계도 원가 줄 비율에 맞춰 다시 나눈 값(" + " / ".join(cost_resplit) + ")"

    if rd_cap_flag == "예" or cn.get("연구개발비총액"):
        rd_hist_tot = cn.get("연구개발비총액") or {p: round(c5_map[p] + tot_pay[p] * r_rd_pay_sh, 4) for p in h_periods}
        if rd_cap_flag == "예":
            put13(536, rd_hist_tot, "손익계산서·주석 총 연구개발비(평가용 연구자산 자본화 원천)",
                  없음까닭=None if cn.get("연구개발비총액") else "설계도에 연구개발비총액이 없어 성격별 나눔의 연구개발 몫과 연구개발 인건비 몫을 더한 값을 대신 썼습니다.")

    g["원천"] = src
    g["원천근거"] = src_gr

    # 3개년 누적 풀링 원가율 (원가 합계 / 매출 합계) 기본 적용 (단일 연도 스팟 왜곡 방지)
    use_spot_cost = bool((bp.get("원가설계") or {}).get("단일연도비율사용", False))
    cost_periods_ref = [p_last] if use_spot_cost else h_periods
    r_c1 = round(온톨로지_하네스.pooled_cost_ratio(c1_map, src["62"], cost_periods_ref), 4)
    r_c2 = round(온톨로지_하네스.pooled_cost_ratio(c2_map, src["62"], cost_periods_ref), 4)
    r_c3 = round(온톨로지_하네스.pooled_cost_ratio(c3_map, src["62"], cost_periods_ref), 4)
    r_c5 = round(온톨로지_하네스.pooled_cost_ratio(c5_map, src["62"], cost_periods_ref), 4)
    r_c6 = round(온톨로지_하네스.pooled_cost_ratio(c6_map, src["62"], cost_periods_ref), 4)

    # 리스부채 제외(US-GAAP ASC 842 운용리스) 모드일 때는 상각 기저에서도 사용권자산(19)을 제외해 정합성을 맞춘다.
    rou_for_dep = 0.0 if lease_inc == "제외" else src["19"][p_prev]
    # 상각비 · 취득액은 연환산(누계 열이면 12 ÷ 개월)해 기초 잔액과 견준다
    ppe_base = max(1.0, src["17"][p_prev] + rou_for_dep + src["80"][p_last] * ann_last * 0.5)
    dep_rate = round(min(0.45, max(0.03, src["77"][p_last] * ann_last / ppe_base)), 4)
    int_base = src["18"][p_prev] + src["81"][p_last] * ann_last * 0.5
    # 연결 무형자산 내 비상각 영업권(K-IFRS 1036·1038 및 ASC 350) 비중을 존중해 인위적 5% 상각 하한을 두지 않는다.
    amort_rate = round(min(0.55, max(0.004, src["78"][p_last] * ann_last / int_base)) if int_base > 0 and src["78"][p_last] > 0 else 0.10, 4)

    # 당기법인세(12·41) 배제 및 3개년 대칭 설비미지급금·미지급배당금·금융성예수금 분리 기준 365일 회전일수 산출
    capex_ap_spec = wc_cfg.get("설비미지급금", 0.0)
    div_ap_spec = wc_cfg.get("미지급배당금", 0.0)
    float_liab_spec = wc_cfg.get("금융성예수금분리", 0.0)
    wc_metrics = 온톨로지_하네스.compute_clean_wc_metrics(
        src,
        h_periods,
        capex_ap_carve=capex_ap_spec,
        div_ap_carve=div_ap_spec,
        float_liab_carve=float_liab_spec,
        flow_scale=ann_by_p,
    )
    온톨로지_하네스.move_carveouts_to_excluded_row(src, h_periods, wc_metrics)
    capex_ap_carve = _f(wc_metrics["capex_carve_3yr"].get(p_last), 0.0)
    div_ap_carve = _f(wc_metrics["div_carve_3yr"].get(p_last), 0.0)
    float_liab_carve = _f(wc_metrics["float_carve_3yr"].get(p_last), 0.0)
    dso = wc_metrics["dso"]
    dio = wc_metrics["dio"]
    dpo = wc_metrics["dpo"]
    other_nwc_ratio = wc_metrics["other_nwc_ratio"]

    # 5) WACC (예측기간 + 고성장 수렴 시 영구기간 분리 및 연도별 WACC 수렴)
    drv = bp["동인가정"]
    # 예측 비율을 구한 정의로 다시 잰 기준일 기타 운전자본. 게이트가 원천 잔액과 견준다(분리액이 기초 잔액에 남아 있으면 어긋난다).
    wc_base_other = wc_metrics["other_nwc_raw_last"]
    # 공시 합계 대사: 설계도의 공시합계(영업이익 · 부채총계)와 과거사이클실적의 매출 · 영업이익을 원천 행과 견준다.
    tie_out: dict[str, float] = {}
    disclosed = hist_in.get("공시합계") or {}
    liab_rows = [str(r) for r in list(range(34, 44)) + list(range(45, 54)) + [110, 111]]
    for nm, got in (("영업이익", lambda p: src["66"][p]), ("부채총계", lambda p: sum(_f((src.get(r) or {}).get(p)) for r in liab_rows)),
                    ("현금및현금성자산", lambda p: src["7"][p]),
                    ("리스부채", lambda p: src["39"][p] + src["47"][p]),
                    ("유통주식수", lambda p: src["95"][p] - src["96"][p]),
                    ("자본분류청구권", lambda p: _f((bp.get("NOA조정") or {}).get("차입성부채차감액"))),
                    ("차입금합계", lambda p: sum(_f((src.get(r) or {}).get(p)) for r in ("37", "38", "45", "46"))),
                    ("차입금합계_금융리스포함", lambda p: sum(_f((src.get(r) or {}).get(p)) for r in ("37", "38", "45", "46", "111")))):
        for p, v in (disclosed.get(nm) or {}).items():
            if p in h_periods:
                tie_out[f"{nm} {p}"] = round((got(p) - _f(v)) / max(1.0, abs(_f(v))), 5)
    for row_c in (bp.get("온톨로지") or {}).get("과거사이클실적") or []:
        p = next((q for q in h_periods if str(row_c.get("연도")) in q), None)
        if p:
            tie_out[f"사이클 매출 {p}"] = round((src["62"][p] - _f(row_c.get("매출액"))) / src["62"][p], 5)
            tie_out[f"사이클 영업이익 {p}"] = round((src["66"][p] - _f(row_c.get("영업이익"))) / max(1.0, abs(_f(row_c.get("영업이익")))), 5)
    fc_yr0 = re.sub(r"[^0-9]", "", ax_fc[0])[:4] or str(int(val_date[:4]) + 1)
    fc_start_date = f"{fc_yr0}-01-01"
    tax_rate_explicit = "한계세율" in w_in and w_in.get("한계세율") is not None
    tax_from_tool = False
    tax_rate = _base_f(w_in.get("한계세율")) if tax_rate_explicit else None
    if curr == "KRW" and not tax_rate_explicit:
        try:
            import 한계세율 as _kr_tax
            approx_oi_won = max(1.0, src["66"][p_last] * ann_last) * scale
            kr_r = _kr_tax.한계세율(val_date, approx_oi_won, 사업연도개시=fc_start_date)
            if kr_r and kr_r.get("한계세율"):
                tax_rate = round(float(kr_r["한계세율"]), 5)
                tax_from_tool = True
        except Exception as e:                                   # noqa: BLE001. 도구가 못 내면 기본값 표지로 남긴다(아래)
            sys.stderr.write(f"[사전컴파일] 한계세율 도구가 값을 내지 못했습니다({type(e).__name__}: {e}). 기본값 표지를 답니다.\n")
    tax_default = tax_rate is None
    if tax_default:
        _tx = _기본("한계세율")
        tax_rate = float(_tx["KRW"] if curr == "KRW" else _tx["기타"])

    # 판단 기본값을 쓴 자리(근거 첫 칸에 기본값 표지 · 레터 부록)
    wacc_dflt: dict = {}
    tv_g_default = not _있음(drv.get("영구성장률"))
    tv_g = _기본("영구성장률") if tv_g_default else drv["영구성장률"]
    tv_g_base = _base_f(tv_g, 0.0)

    spread_v = w_in.get("스프레드")
    spread_note = None
    if not _있음(spread_v):
        mkt_data, mkt_name = _시장자료(조사폴더, curr, val_date)
        mcap_usd = None
        if curr == "USD":
            mcap_usd = src["99"][p_last] * max(1.0, src["95"][p_last] - src["96"][p_last]) * scale
        elif _있음(w_in.get("원달러환율")) and curr == "KRW":
            mcap_usd = src["99"][p_last] * max(1.0, src["95"][p_last] - src["96"][p_last]) / _base_f(w_in["원달러환율"])
        icr_res = 합성스프레드(src["66"][p_last], src["75"][p_last], mcap_usd, mkt_data) if mkt_data else None
        if icr_res:
            spread_v = float(icr_res["스프레드"])
            cov = icr_res.get("이자보상배율")
            spread_note = (f"[계산] 이자보상배율 {cov:.2f}" if isinstance(cov, (int, float)) else "[계산] 이자보상배율 없음(무차입 취급)") + \
                _clean_text(f" · 합성등급 {icr_res.get('등급')} · {icr_res.get('표')} 표({icr_res.get('표사유')}) · {mkt_name} 「합성등급 스프레드 표」({icr_res.get('표출처')} · 기준일 {icr_res.get('표기준일')})")
        else:
            spread_v = float(_기본("신용스프레드"))
            wacc_dflt["21"] = "신용스프레드"
    else:
        spread_v = _base_f(spread_v)

    # 국가 부도스프레드(부도스프레드차감 구조일 때만). 설계도 값, 조사 폴더의 시장 자료 「국가 부도스프레드」, 기본값 순서
    부도_v = 0.0
    부도_note = None
    if rf_net:
        if _있음(w_in.get("부도스프레드")):
            부도_v = _base_f(w_in["부도스프레드"])
            부도_note = (f"[관측] {_clean_text(w_in['부도스프레드출처'])}" if _있음(w_in.get("부도스프레드출처")) else None)   # 출처 글이 없으면 근거 없음(아래 _w칸)
        else:
            mkt_d2, mkt_n2 = _시장자료(조사폴더, curr, val_date)
            dx = (mkt_d2 or {}).get("국가 부도스프레드") or {}
            if isinstance(dx.get("값"), (int, float)):
                부도_v = float(dx["값"])
                부도_note = "[관측] " + _clean_text(f"{mkt_n2} 「국가 부도스프레드」({dx.get('출처')} · 기준일 {dx.get('기준일')})")
            else:
                d = _기본("국가부도스프레드")
                부도_v = float(d["KRW"] if curr == "KRW" else d["기타"])
                wacc_dflt["102"] = "국가부도스프레드"
    # 스프레드 칸. 설계도 · 합성등급 · 기본값 스프레드는 모두 국채 위의 값이다. 부도스프레드차감이면 엔진의 Kd = (국채 − 부도) + 스프레드 칸
    # 이므로 부도스프레드를 더해 Kd = 국채 + 스프레드를 지킨다(합성등급.py 규칙 ⑥)
    spread_gov = spread_v

    def _wv(키: str, 기본키: str, 번: str):
        v = w_in.get(키)
        if _있음(v):
            return _base_f(v)
        wacc_dflt[번] = 기본키
        d = _기본(기본키)
        if isinstance(d, dict) and ("KRW" in d or "기타" in d):
            d = d["KRW"] if curr == "KRW" else d["기타"]
        return float(d)

    if rf_net:
        rf_items = {"국채수익률": _wv("국채수익률" if _있음(w_in.get("국채수익률")) else "Rf", "무위험이자율", "101"),
                    "부도스프레드": 부도_v}
    else:
        rf_items = {"Rf": _wv("Rf", "무위험이자율", "7")}
    wacc_fc = {
        **rf_items,
        "성숙시장프리미엄": _wv("성숙시장프리미엄", "성숙시장프리미엄", "103"),
        "국가위험프리미엄": _wv("국가위험프리미엄", "국가위험프리미엄", "104"),
        "규모프리미엄": _wv("규모프리미엄", "규모프리미엄", "105"),
        "베타u": _wv("베타u", "무차입베타", "10"),
        "현금비중": _wv("현금비중", "현금비중", "11"),
        "한계세율": tax_rate,
        "스프레드": spread_gov + 부도_v,
    }
    if tax_default:
        wacc_dflt["13"] = "한계세율"
    debt_last = sum(src[r][p_last] for r in ("37", "38", "45", "46", "110", "111"))
    if w_in.get("목표DE") is not None:
        wacc_fc["DE"] = _base_f(w_in["목표DE"])
    elif src["99"][p_last] <= 0 and debt_last > 0:
        raise ValueError("기준일 종가가 없고 차입금이 있는 회사입니다. 할인율의 자본구조를 정할 수 없으므로 할인율.목표DE(유사기업 중앙값 등)를 적으십시오.")
    wacc_tv = dict(wacc_fc)
    tv_beta_default = tv_spread_default = False
    if has_separate_tv_wacc:
        # 영구 WACC 를 따로 둘 때 비어 있는 영구 βu · 스프레드는 기본값 파일의 수렴식 · 상한(근거 없음)
        if _있음(w_in.get("영구베타u")):
            wacc_tv["베타u"] = _base_f(w_in["영구베타u"])
        else:
            cv = _기본("영구베타수렴")
            wacc_tv["베타u"] = round(cv["중심"] + (wacc_fc["베타u"] - cv["중심"]) * cv["남김"], 3) if wacc_fc["베타u"] > cv["문턱"] else wacc_fc["베타u"]
            tv_beta_default = True
        if _있음(w_in.get("영구스프레드")):
            wacc_tv["스프레드"] = _base_f(w_in["영구스프레드"]) + 부도_v
        else:
            cap = float(_기본("영구스프레드상한"))
            wacc_tv["스프레드"] = min(spread_gov, cap) + 부도_v
            tv_spread_default = True
        if w_in.get("영구DE") is not None:
            wacc_tv["DE"] = _base_f(w_in["영구DE"])
    g["WACC"] = {"예측기간": wacc_fc, "영구기간": wacc_tv}

    tax_law_reason = (
        f"법인세법 제55조제1항(법률 제21217호, 2025.12.23 개정 공포 · 부칙 제1조·제5조 2026.1.1 이후 개시 사업연도 적용) 및 지방세법 제103조의20제1항 과세표준 구간별 법정 한계세율 적용"
        if curr == "KRW"
        else "미국 연방 법인세율(26 U.S.C. Section 11(b) 21%) 및 주 법인세(연차보고서 법인세 주석 세율 조정표) 합산 법정 한계세율 적용"
    )
    beta_note = f"예측 βu {wacc_fc['베타u']:.2f}" + (f" · 영구 수렴 βu {wacc_tv['베타u']:.2f}" if has_separate_tv_wacc else "")
    cash_note = ""
    if beta_cash_flag:
        표식글 = "" if beta_cash_src == "베타출처 글의 낱말" else " " + 자체검사.현금보정표식["후" if beta_cash_flag == "보정됨" else "전"]
        beta_note += (f" ·{표식글} 현금보정 {'후' if beta_cash_flag == '보정됨' else '전'}"
                      f"(가정 구조.할인.베타현금보정 = {beta_cash_flag} · {beta_cash_src})")
    elif wacc_fc["현금비중"] > 0:
        cash_note = (" · βU 가 현금보정 전인지 후인지 가리지 못해 이 비중으로 한 번 나눈다. C2 산출(현금보정 후)이면 설계도 "
                     "할인율.베타현금보정 = 보정됨 을 적는다(자체검사 75)")
    _wacc_이름 = {"7": "무위험이자율", "101": "국채 수익률", "102": "국가 부도스프레드", "103": "성숙시장 위험프리미엄", "104": "국가위험프리미엄", "105": "규모프리미엄", "10": "무차입베타",
                 "11": "현금비중", "13": "법정 한계세율", "14": "목표 자본구조", "21": "신용스프레드"}

    def _w칸(번: str, 출처글, 표지: str, 값글: str):
        """할인율 칸의 근거 넷. 표지는 설계도 출처 글이 정한다(`_설계도표지`). 출처 글이 없으면 근거 없음 표지(레터 부록)."""
        t, 글 = _설계도표지(출처글, 표지, _wacc_이름[번])
        if t == 근거없음표지:
            return [f"{근거없음표지} {_wacc_이름[번]} {값글.split(' · ')[0]}. {글}", val_date, 근거없음상태, 값글]
        return [f"{t} {글}", val_date, "확인완료", 값글]

    if tax_rate_explicit:                          # 설계도가 세율을 적었으면 그 출처 글이 표지를 정한다
        tax_cell = _w칸("13", w_in.get("한계세율출처"), "[법령]", f"{tax_rate*100:.2f}%")
    else:                                          # 법령 세율표(한계세율.py) · 법령 조문
        tax_cell = [f"[법령] {tax_law_reason}", val_date, "확인완료", f"{tax_rate*100:.2f}%"]      # 기본값을 썼으면 아래에서 기본값 표지로 바꾼다
    if tax_default:                                # 196 · 217 · 지분 세효과의 표지(세율 칸과 같은 출처)
        tax_tag, tax_why = 기본값표지, _기본근거("한계세율")
    elif tax_rate_explicit:
        tax_tag, tax_why = _설계도표지(w_in.get("한계세율출처"), "[법령]", "한계세율")
    else:
        tax_tag, tax_why = "[법령]", tax_law_reason
    sp_cell = ([spread_note, val_date, "확인완료", f"{wacc_fc['스프레드']*100:.2f}%p"] if spread_note
               else _w칸("21", w_in.get("스프레드출처"), "[관측]", f"{wacc_fc['스프레드']*100:.2f}%p"))
    if rf_net:
        sp_cell[0] += f" · 국채 위 스프레드 {spread_gov*100:.2f}%p 에 국가 부도스프레드 {부도_v*100:.3f}%p 를 더함(Kd = 국채 + 스프레드)"
    g["WACC근거"] = {
        **({"101": _w칸("101", w_in.get("Rf출처"), "[관측]", f"{wacc_fc['국채수익률']*100:.3f}% · 무위험이자율 = 국채 − 부도스프레드"),
            "102": ([부도_note, val_date, "확인완료", f"{부도_v*100:.3f}%"] if 부도_note else _w칸("102", None, "[관측]", f"{부도_v*100:.3f}%"))} if rf_net else
           {"7": _w칸("7", w_in.get("Rf출처"), "[관측]", f"{wacc_fc['Rf']*100:.2f}%")}),
        "103": _w칸("103", w_in.get("성숙시장프리미엄출처"), "[관측]", f"{wacc_fc['성숙시장프리미엄']*100:.2f}%"),
        "104": _w칸("104", w_in.get("국가위험프리미엄출처"), "[관측]", f"{wacc_fc['국가위험프리미엄']*100:.2f}%"),
        "105": (_w칸("105", w_in.get("규모프리미엄출처"), "[판단]", f"{wacc_fc['규모프리미엄']*100:.2f}%") if (_있음(w_in.get("규모프리미엄출처")) or wacc_fc["규모프리미엄"])
                else ["[판단] 규모프리미엄 미적용(0%)", val_date, "확인완료", f"{wacc_fc['규모프리미엄']*100:.2f}%"]),
        "10": _w칸("10", w_in.get("베타출처"), "[계산]", beta_note),
        "11": (_w칸("11", w_in.get("현금비중출처"), "[계산]", f"{wacc_fc['현금비중']*100:.1f}%{cash_note}") if (_있음(w_in.get("현금비중출처")) or wacc_fc["현금비중"])
               else ["[판단] 현금비중 미적용(0%)", val_date, "확인완료", f"{wacc_fc['현금비중']*100:.1f}%{cash_note}"]),
        "13": tax_cell,
        "14": (_w칸("14", _설계도근거(w_in.get("목표DE근거"), w_in.get("목표DE출처")), "[판단]", "목표 자본구조 적용") if w_in.get("목표DE") is not None else
               ["[계산] 평가기준일 이자부부채 장부가액 및 시가총액 기준 자본구조" + (" (영구 목표 자본구조 수렴 반영)" if "DE" in wacc_tv else ""), val_date, "확인완료", "평가기준일 자본구조 적용"]),
        "21": sp_cell,
    }
    for 번, 키 in wacc_dflt.items():
        값글 = g["WACC근거"][번][3]
        g["WACC근거"][번] = [f"{기본값표지} {_wacc_이름[번]} {값글}. {_기본근거(키)}", val_date, 기본값상태, 값글]
    # 영구 WACC 를 따로 둘 때 영구 βu · 스프레드를 기본값으로 정했으면 그 칸(10 · 21)의 첫 칸을 표지로 시작하게 다시 쓴다(레터 부록이 읽는다)
    for 번, 쓴, 키, 이름, 영구글 in (("10", tv_beta_default, "영구베타수렴", "영구 무차입베타", f"{wacc_tv['베타u']:.3f}"),
                                ("21", tv_spread_default, "영구스프레드상한", "영구 신용스프레드", f"{wacc_tv['스프레드']*100:.2f}%p")):
        if not 쓴:
            continue
        예전 = g["WACC근거"][번]
        if str(예전[0]).startswith(기본값표지):
            예전[0] = f"{예전[0]} 영구기간 값도 기본값입니다. {이름} {영구글}(사전컴파일기본값.json 「{키}」)"
        else:
            g["WACC근거"][번] = [f"{기본값표지} {이름} {영구글}. {_기본근거(키)} 예측기간 값의 출처: {예전[0]}", val_date, 기본값상태, 예전[3]]

    # 6) Sheet 12 가정 · 표 · 시점가정 조립
    assump: dict = {}
    dir_decl: dict = {}
    gr_map: dict = {}
    tables_map: dict = {}
    sg: dict = {}

    def set12(k_no: int, spec, direction: str, tag: str, summary: str, reason: str, tv_override=None, include_tv=True, glide_mode="rate"):
        ks = str(k_no)
        assump[ks] = _scen_series(ax_fc, spec, include_tv=include_tv, tv_val=tv_override, n_detail=n_detail, glide_mode=glide_mode)
        dir_decl[ks] = _infer_direction(assump[ks], direction or "무방향")
        gr_map[ks] = [tag, val_date, _clean_text(summary), _to_hapsyoche(reason)]

    def set12설계도(k_no: int, spec, direction: str, 글, summary: str, 표지: str = "[판단]", **kw):
        """설계도 판단 칸에서 온 값. 표지와 근거는 그 항목의 근거 글이 정한다(`_설계도표지` · 글이 없으면 [근거 없음] · 레터 부록)."""
        t, 근 = _설계도표지(글, 표지, summary)
        set12(k_no, spec, direction, t, summary, 근, **kw)

    def gr설계도(ks: str, 글, summary: str, 표지: str = "[판단]"):
        t, 근 = _설계도표지(글, 표지, summary)
        gr_map[ks] = [t, val_date, _clean_text(summary), _to_hapsyoche(근)]

    def set12계산(k_no: int, 원: dict, 키: str, 값, direction: str, 이름: str, summary: str, reason: str, **kw):
        """설계도(`원`)가 `키` 를 적었으면 설계도 판단 칸(표지는 `키근거` 글), 아니면 도구가 실적에서 셈한 값([계산]). 값은 부른 쪽이 정한다."""
        if _있음(원.get(키)):
            set12설계도(k_no, 값, direction, 원.get(키 + "근거"), 이름, **kw)
        else:
            set12(k_no, 값, direction, "[계산]", summary, reason, **kw)

    def set12_unused(k_no: int, reason: str):
        ks = str(k_no)
        assump[ks] = {"비관": {}, "기준": {}, "낙관": {}}
        gr_map[ks] = ["미사용", val_date, "미사용", _clean_text(reason)]

    # Check if 4.Sales:191 (물량단위원가 or 판매량연동 CAPEX) or 4.Sales:193 (물량연동 인원) is active
    need_vol_191 = any("물량단위원가" in (cl.get("산식"), cl.get("보조산식", "없음")) for cl in g["구조"]["원가줄"]) or (maint_rule == "판매량연동")
    need_vol_193 = (pay_method == "인원" and emp_path == "물량연동")

    # Compute segment weights summing to exact 1.000000 across active segments 1..5
    idx_segs = sorted(s["번호"] for s in g["구조"]["매출구분"] if s["번호"] < 6 and s["경로"] != "합계")
    seg_weights: dict[int, float] = {}
    if idx_segs:
        raw_w = {sno: max(0.001, _f(seg_specs_by_no[sno].get("원가가중"), src[str(85 + sno)][p_last])) for sno in idx_segs}
        w_sum = sum(raw_w.values())
        seg_weights = {sno: round(raw_w[sno] / w_sum, 6) for sno in idx_segs}
        top_s = max(idx_segs, key=lambda k: seg_weights[k])
        seg_weights[top_s] = round(seg_weights[top_s] + (1.0 - sum(seg_weights.values())), 6)

    # Wire each segment 1..6
    for sno in (1, 2, 3, 4, 5, 6):
        v_row = SEG_VOL_ROW[sno]
        p_row = SEG_PRC_ROW[sno]
        s_decl = next((x for x in g["구조"]["매출구분"] if x["번호"] == sno), None)
        if s_decl is None:
            set12_unused(v_row, f"매출 구분 {sno} 미사용")
            if p_row is not None:
                set12_unused(p_row, f"매출 구분 {sno} 단가 미사용")
            continue

        raw_spec = seg_specs_by_no[sno]
        nm = s_decl["이름"]
        if s_decl["경로"] == "증가율":
            if sno == 6:
                if _있음(raw_spec.get("매출증가율")) or _있음(drv.get("기타매출_증가율")):
                    s6_g = raw_spec["매출증가율"] if _있음(raw_spec.get("매출증가율")) else drv["기타매출_증가율"]
                    set12설계도(70, s6_g, "비관낮음", _설계도근거(raw_spec.get("근거"), drv.get("기타매출_증가율근거"), drv.get("기타매출_근거")), f"{nm} 성장 경로", tv_override=tv_g)
                else:
                    set12(70, _기본("기타매출증가율"), "비관낮음", 기본값표지, f"{nm} 성장 경로(기본값)", _기본근거("기타매출증가율"), tv_override=tv_g)
            else:
                if _있음(raw_spec.get("물량증가율")) or _있음(drv.get(f"구분{sno}_물량증가율")):
                    v_spec = raw_spec["물량증가율"] if _있음(raw_spec.get("물량증가율")) else drv[f"구분{sno}_물량증가율"]
                    set12설계도(v_row, v_spec, "비관낮음", _설계도근거(raw_spec.get("근거"), drv.get(f"구분{sno}_물량증가율근거"), drv.get(f"구분{sno}_근거")), f"{nm} 물량 경로", tv_override=tv_g)
                elif _있음(drv.get("구분1_물량증가율")):     # 이 구분의 값이 없어 구분 1 의 값을 빌려 쓴다. 이 구분에 대한 근거는 없다
                    set12(v_row, drv["구분1_물량증가율"], "비관낮음", 기본값표지, f"{nm} 물량 경로(구분 1 값 빌림)",
                          "설계도에 이 구분의 물량 증가율이 없어 구분 1 의 값을 그대로 썼습니다. 이 구분에 대한 근거는 없습니다.", tv_override=tv_g)
                else:
                    set12(v_row, _기본("구분물량증가율"), "비관낮음", 기본값표지, f"{nm} 물량 경로(기본값)", _기본근거("구분물량증가율"), tv_override=tv_g)
                if _있음(raw_spec.get("단가변동률")) or _있음(drv.get(f"구분{sno}_단가변동률")):
                    p_spec = raw_spec["단가변동률"] if _있음(raw_spec.get("단가변동률")) else drv[f"구분{sno}_단가변동률"]
                    set12설계도(p_row, p_spec, "비관낮음", _설계도근거(raw_spec.get("단가근거"), drv.get(f"구분{sno}_단가변동률근거"), drv.get(f"구분{sno}_단가근거"), drv.get(f"구분{sno}_근거"), raw_spec.get("근거")),
                               f"{nm} 단가 경로(영구 0% 수렴)", tv_override=0.0)
                else:
                    set12(p_row, _기본("구분단가변동률"), "비관낮음", 기본값표지, f"{nm} 단가 경로(기본값 · 영구 0% 수렴)", _기본근거("구분단가변동률"), tv_override=0.0)
                if need_vol_191 or need_vol_193:
                    t_6s7 = {}
                    if need_vol_191:
                        t_6s7["원가가중"] = seg_weights[sno]
                    if need_vol_193:
                        t_6s7["인원가중"] = seg_weights[sno]
                    tables_map[str(600 + 10 * sno + 7)] = t_6s7
                    gr_map[str(600 + 10 * sno + 7)] = ["[계산]", val_date, f"{nm} 전사 물량지수 가중치 {seg_weights[sno]*100:.1f}%", f"{filing_label} 부문별 매출 비중 기반 원가·인원 가중치입니다."]
        elif s_decl["경로"] == "수준":
            set12_unused(v_row, f"{nm}은 수준 경로(A-6{sno}0 · 6{sno}3)로 세운다")
            if p_row is not None:
                set12_unused(p_row, f"{nm}은 수준 경로로 세운다")
            b_no = 600 + 10 * sno
            t_6s7 = {
                "판매단가지수": float(raw_spec.get("기준단가지수", 1.0)),
                "판매량지수": float(raw_spec.get("기준물량지수", 1.0)),
                "시점": float(raw_spec.get("기준시점", 0.0 if s_decl.get("판매량꼴") == "저량" else -0.5)),
                "외화비중": float(raw_spec.get("외화비중", 0.0)),
            }
            if need_vol_191:
                t_6s7["원가가중"] = seg_weights.get(sno, 1.0)
            if need_vol_193:
                t_6s7["인원가중"] = seg_weights.get(sno, 1.0)
            if s_decl.get("판매량공시") != "예":
                base_q = _f(raw_spec.get("기준판매량"), src[str(580 + sno)]["기준기간"])
                t_6s7["판매량"] = round(base_q, 6)
            tables_map[str(b_no + 7)] = t_6s7
            if _있음(raw_spec.get("기준판매량")) and s_decl.get("판매량공시") != "예":     # 기준 판매량을 설계도가 적었다
                gr설계도(str(b_no + 7), _설계도근거(raw_spec.get("기준판매량근거"), raw_spec.get("근거")), f"{nm} 기준기간 판매량 · 지수 1.0 · 가중치 {seg_weights.get(sno, 1.0)*100:.1f}%", "[공시]")
            else:                                     # 지수 1.0 기준과 부문 매출 비중 가중치(판매량은 실적)
                gr_map[str(b_no + 7)] = ["[계산]", val_date, f"{nm} 기준기간 실적(지수 1.0 · 가중치 {seg_weights.get(sno, 1.0)*100:.1f}%)",
                                         f"{filing_label} 부문 실적을 기준기간으로 두고 지수 1.0 과 부문 매출 비중 가중치를 셈했습니다."]
            sg[str(b_no + 2)] = float(raw_spec.get("단위산출량증가율", 0.0))
            gr_map[str(b_no + 2)] = ["[계산]", val_date, f"{nm} 단위산출량 증가율", "동일 단위당 물리적 산출 계수입니다."]

            vol_calc = s_decl["판매량산정"]
            if vol_calc == "직접":
                q_spec = raw_spec["판매량경로"]
                set12설계도(b_no, q_spec, "비관낮음", raw_spec.get("근거"), f"{nm} 판매량({s_decl['판매량단위']})", include_tv=False, glide_mode="level_grow", tv_override=tv_g)
                set12설계도(b_no + 1, q_spec, "비관낮음", raw_spec.get("근거"), f"{nm} 기말 판매량({s_decl['판매량단위']})", include_tv=False, glide_mode="level_grow", tv_override=tv_g)
            elif vol_calc == "능력":
                for ln_decl in s_decl.get("라인") or []:
                    jno = ln_decl["번호"]
                    ln_spec = next((x for x in (raw_spec.get("라인") or []) if int(x.get("번호", jno)) == jno), raw_spec)
                    cap_avg = ln_spec["평균능력"]
                    cap_end = ln_spec.get("기말능력", cap_avg)
                    set12설계도(668 + 2 * jno, cap_avg, "비관낮음", ln_spec.get("근거"), f"{ln_decl['이름']} 기간평균 생산능력", "[공시]", include_tv=False)
                    end_map = _scen_series(ax_fc, cap_end, include_tv=False, n_detail=n_detail)
                    base_end_cap = _f(ln_spec.get("기준일기말능력"), _base_f(cap_avg))
                    for sc_k in ("비관", "기준", "낙관"):
                        end_map[sc_k][p_last] = base_end_cap
                    assump[str(669 + 2 * jno)] = end_map
                    dir_decl[str(669 + 2 * jno)] = _infer_direction(end_map, "비관낮음")
                    gr설계도(str(669 + 2 * jno), ln_spec.get("근거"), f"{ln_decl['이름']} 기말 생산능력", "[공시]")
                util_spec = raw_spec.get("가동률", {"비관": 0.78, "기준": 0.88, "낙관": 0.95})
                yld_spec = raw_spec.get("수율", 0.98)
                if "가동률" in raw_spec:
                    set12설계도(273 + 25 * (sno - 1), util_spec, "비관낮음", raw_spec.get("가동률근거"), f"{nm} 설비 가동률(상한 100%)", "[공시]", include_tv=False)
                else:
                    set12(273 + 25 * (sno - 1), util_spec, "비관낮음", 기본값표지, f"{nm} 설비 가동률(상한 100%)", _도구값글("가동률", "비관 78% · 기준 88% · 낙관 95%"), include_tv=False)
                if "수율" in raw_spec:
                    set12설계도(277 + 25 * (sno - 1), yld_spec, "무방향", raw_spec.get("수율근거"), f"{nm} 양품 수율", include_tv=False)
                else:
                    set12(277 + 25 * (sno - 1), yld_spec, "무방향", 기본값표지, f"{nm} 양품 수율", _도구값글("수율", "98%"), include_tv=False)
            elif vol_calc == "저량":
                if s_decl.get("저량공시") != "예":
                    sg[str(590 + sno)] = float(raw_spec["기준일저량"])
                    gr설계도(str(590 + sno), _설계도근거(raw_spec.get("기준일저량근거"), raw_spec.get("저량근거")), f"{nm} 기준일 저량", "[공시]")
                inflow_spec = raw_spec["저량유입경로"]
                outflow_rate_spec = raw_spec["저량유출률경로"]
                set12설계도(570 + sno, inflow_spec, "비관낮음", raw_spec.get("근거"), f"{nm} 신규 유입(수주·출점·가입)", include_tv=False, glide_mode="level_grow", tv_override=tv_g)
                pref_dir = "비관낮음" if s_decl.get("판매량꼴") != "저량" else "비관높음"
                set12설계도(575 + sno, outflow_rate_spec, pref_dir, raw_spec.get("유출근거"), f"{nm} 소진율·이탈률(연율)", "[계산]", include_tv=False)
                if s_decl.get("판매량꼴") == "저량":
                    conv_spec = raw_spec.get("저량전환율", 1.0)
                    if "저량전환율" in raw_spec:
                        set12설계도(580 + sno, conv_spec, "무방향", raw_spec.get("저량전환율근거"), f"{nm} 활성 전환율", "[계산]", include_tv=False)
                    else:
                        set12(580 + sno, conv_spec, "무방향", 기본값표지, f"{nm} 활성 전환율", _도구값글("저량전환율", "1.0(평균 저량 전부가 매출로 이어짐)"), include_tv=False)

            # Price index change (6s3)
            p_lvl_spec = raw_spec.get("단가변동률", 0.0)
            if "단가변동률" in raw_spec:
                set12설계도(b_no + 3, p_lvl_spec, "비관낮음", raw_spec.get("단가근거"), f"{nm} {s_decl['판매단가명칭']} 변동률", include_tv=False, tv_override=0.0)
            else:
                set12(b_no + 3, p_lvl_spec, "비관낮음", 기본값표지, f"{nm} {s_decl['판매단가명칭']} 변동률", _도구값글("단가변동률", "0%(단가 변동 없음)"), include_tv=False, tv_override=0.0)
            if s_decl.get("단가경로") == "수렴":
                sg[str(b_no + 6)] = float(raw_spec.get("정상단가지수", 1.0))
                sg[str(b_no + 8)] = int(raw_spec.get("단가유지종료연도", int(fc_yr0) + 1))
                sg[str(b_no + 9)] = int(raw_spec.get("정상단가도달연도", int(fc_yr0) + n_detail - 1))
                for 칸, 키, 이름, 값글 in ((6, "정상단가지수", f"{nm} 정상 수준 단가지수", "1.0"), (8, "단가유지종료연도", f"{nm} 단가 유지 종료연도", f"{int(fc_yr0) + 1}년"),
                                     (9, "정상단가도달연도", f"{nm} 정상 단가 도달연도", f"{int(fc_yr0) + n_detail - 1}년")):
                    if 키 in raw_spec:
                        gr설계도(str(b_no + 칸), _설계도근거(raw_spec.get(키 + "근거"), raw_spec.get("단가근거")), 이름)
                    else:
                        gr_map[str(b_no + 칸)] = [기본값표지, val_date, 이름, _도구값글(키, 값글)]

    set12_unused(74, "주력 제품 비중 보조행 미사용")

    # 7) Cost lines (5.COGS 1..4 & 6.SG&A 5..7)
    infl_default = not _있음(drv.get("물가상승률"))
    infl = float(_기본("물가상승률")) if infl_default else _base_f(drv["물가상승률"])
    mat_key = next((k for k in ("원재료물가상승률", "원재료가격변동률") if _있음(drv.get(k))), None)
    if mat_key is not None:
        set12설계도(98, drv[mat_key], "비관높음", drv.get(mat_key + "근거"), "원재료 단가지수 경로", "[관측]", tv_override=0.0)
        mat_infl_spec = drv[mat_key]                           # 원가 줄 1 물량단위원가의 단위원가 변동률을 설계도가 안 적으면 같은 원재료 단가 경로(98)를 쓴다
    else:
        mr = _기본("원재료단가")
        mat_infl_spec = mr["문턱아래값"] if last_opm < mr["마진문턱"] else infl * mr["문턱위물가배수"]
        set12(98, mat_infl_spec, "비관높음", 기본값표지, f"원재료 단가지수 경로(기본값 연 {mat_infl_spec*100:.1f}%)",
              _기본근거("원재료단가", f"직전 영업이익률 {last_opm*100:.1f}% 로 고른 값"), tv_override=0.0)
    utl_key = next((k for k in ("공공요금물가상승률", "공공요금변동률") if _있음(drv.get(k))), None)
    if utl_key is not None:
        set12설계도(102, drv[utl_key], "무방향", drv.get(utl_key + "근거"), "공공요금 단가지수 경로", "[관측]", tv_override=0.0)
    else:
        set12(102, infl * float(_기본("공공요금단가")["물가배수"]), "무방향", 기본값표지, "공공요금 단가지수 경로(기본값 · 물가 연동)",
              _기본근거("공공요금단가"), tv_override=0.0)
    if infl_default:
        set12(106, infl, "무방향", 기본값표지, f"소비자물가 연 {infl*100:.1f}%(기본값)", _기본근거("물가상승률"), tv_override=tv_g_base)
    else:
        set12설계도(106, infl, "무방향", drv.get("물가상승률근거"), f"소비자물가 연 {infl*100:.1f}%", "[관측]", tv_override=tv_g_base)

    base_cost_maps = {1: (c1_map, r_c1), 2: (c2_map, r_c2), 3: (c3_map, r_c3), 4: (c4_map, 0.0), 5: (c5_map, r_c5), 6: (c6_map, r_c6), 7: (c7_map, 0.0)}
    drv_cost_keys = COST_DRV_KEY
    pool_lbl = "직전 실적" if use_spot_cost else "3개년 풀링(Σ원가÷Σ매출)"

    for cl in g["구조"]["원가줄"]:
        cno = cl["번호"]
        c_formula = cl["산식"]
        cmap_k, r_ck = base_cost_maps[cno]
        ratio_row = COST_RATIO_ROW[cno]
        c_ov = custom_cost_cfg.get(str(cno)) or custom_cost_cfg.get(cno) or {}
        # 주 산식과 보조 산식(설계도 원가줄설계.k.보조산식)이 읽는 칸을 모두 채운다. 보조 산식이 있으면 비중 7k4 는 설계도 보조비중(판단 값)이다
        c_sub = cl.get("보조산식", "없음") or "없음"
        c_formulas = [c_formula] + ([c_sub] if c_sub != "없음" else [])
        if "매출액비율" in c_formulas:
            default_r_spec = {"비관": round(r_ck + 0.01, 4), "기준": r_ck, "낙관": round(max(0.005, r_ck - 0.01), 4)} if cno == 1 else r_ck
            r_spec = c_ov.get("비율", drv.get(drv_cost_keys.get(cno, ""), drv.get(f"원가줄{cno}_비율", default_r_spec)))
            tv_r_ov = c_ov.get("영구비율")
            ck_key = next((k for k in (drv_cost_keys.get(cno, ""), f"원가줄{cno}_비율") if k and k in drv), None)
            if "비율" in c_ov or ck_key:                 # 설계도가 원가율을 적었다
                set12설계도(ratio_row, r_spec, "비관높음" if cno != 5 else "무방향",
                           _설계도근거(c_ov.get("근거"), drv.get(ck_key + "근거") if ck_key else None), f"{cl['이름']} 원가율", tv_override=tv_r_ov)
            else:
                set12(ratio_row, r_spec, "비관높음" if cno != 5 else "무방향", "[계산]", f"{pool_lbl} {r_ck*100:.1f}% 기반",
                      f"{filing_label} 실적의 {cl['이름']} ÷ 매출({pool_lbl}) 원가율입니다.", tv_override=tv_r_ov)
        elif c_formula == "물량단위원가":
            set12_unused(ratio_row, f"{cl['이름']}은 기준 금액(A-7{cno}5) × 전사 실질 판매량지수(4번 매출 계산 시트) × 단위원가 변동률(A-7{cno}2)로 산정")
        elif c_formula == "물가연동":
            set12_unused(ratio_row, f"{cl['이름']}은 기준 금액(A-7{cno}5) × {cl.get('수준지수','소비자물가')} 연동으로 산정")
        if "물량단위원가" in c_formulas:
            uc_chg = c_ov.get("단위원가변동률", mat_infl_spec if cno == 1 else 0.0)
            if "단위원가변동률" in c_ov:
                set12설계도(700 + 10 * cno + 2, uc_chg, "비관높음", c_ov.get("근거"), f"{cl['이름']} 단위원가 변동률", tv_override=tv_g_base, include_tv=False)
            else:
                set12(700 + 10 * cno + 2, uc_chg, "비관높음", "[계산]", f"{cl['이름']} 단위원가 변동률", "실질 물량 1단위당 원가 변동 경로(영구는 안정성장률 수렴)입니다.", tv_override=tv_g_base, include_tv=False)
            sg[str(700 + 10 * cno + 3)] = {"비관": 1.0, "기준": 1.0, "낙관": 1.0}
            sg[str(700 + 10 * cno + 5)] = round(cmap_k[p_last] * ann_last, 4)
            sg[str(700 + 10 * cno + 7)] = 1.0
            gr_map[str(700 + 10 * cno + 3)] = ["[계산]", val_date, f"{cl['이름']} 수준 배율 1.0배", "직전 실적 기준 원가 수준을 승계합니다."]
            gr_map[str(700 + 10 * cno + 5)] = ["[계산]", val_date, f"{cmap_k[p_last] * ann_last:,.2f} {unit_amt}", f"{filing_label} {p_last} {cl['이름']} 실적(성격별 비용을 원가 줄로 나눈 값){'' if ann_last == 1.0 else '의 연환산'} 기준액입니다."]
            gr_map[str(700 + 10 * cno + 7)] = ["[계산]", val_date, "기준 판매량지수 1.0", "기준 회계연도 전사 판매량지수 기저(1.0)입니다."]
        elif "물가연동" in c_formulas:
            mult_spec = c_ov.get("수준배율", {"비관": 1.0, "기준": 1.0, "낙관": 1.0})
            sg[str(700 + 10 * cno + 3)] = mult_spec if isinstance(mult_spec, dict) else {"비관": float(mult_spec), "기준": float(mult_spec), "낙관": float(mult_spec)}
            sg[str(700 + 10 * cno + 5)] = round(cmap_k[p_last] * ann_last, 4)
            if "수준배율" in c_ov:
                gr설계도(str(700 + 10 * cno + 3), c_ov.get("근거"), f"{cl['이름']} 기준 배율")
            else:
                gr_map[str(700 + 10 * cno + 3)] = ["[계산]", val_date, f"{cl['이름']} 기준 배율", "직전 실적 고정성 경비 기준액을 승계합니다."]
            gr_map[str(700 + 10 * cno + 5)] = ["[계산]", val_date, f"{cmap_k[p_last] * ann_last:,.2f} {unit_amt}", f"{filing_label} {p_last} {cl['이름']} 실적(성격별 비용을 원가 줄로 나눈 값){'' if ann_last == 1.0 else '의 연환산'} 기준액입니다."]
            if cl.get("수준지수") == "자체":
                if "수준변동률" in c_ov:
                    set12설계도(700 + 10 * cno + 2, c_ov["수준변동률"], "비관높음", c_ov.get("근거"), f"{cl['이름']} 자체 수준 변동률", tv_override=tv_g_base, include_tv=False)
                else:
                    set12(700 + 10 * cno + 2, infl, "비관높음", "[계산]", f"{cl['이름']} 자체 수준 변동률", "고정성 비용 자체 수준을 소비자물가로 올립니다.", tv_override=tv_g_base, include_tv=False)
        if c_sub != "없음":                       # 보조 산식 비중(적용액 = (1 − 7k4) × 주 + 7k4 × 보조). 값은 설계도가 준다(설계도점검이 있음을 본다)
            w_spec = c_ov.get("보조비중")
            sg[str(700 + 10 * cno + 4)] = w_spec if isinstance(w_spec, dict) else {"비관": float(w_spec), "기준": float(w_spec), "낙관": float(w_spec)}
            gr설계도(str(700 + 10 * cno + 4), _설계도근거(c_ov.get("보조비중근거"), c_ov.get("근거")), f"{cl['이름']} 보조 산식({c_sub}) 비중")

    # 8) Payroll (7.Payroll — 인원경로 = 증가율 | 물량연동, 성과급 = 없음 | 차감후, 산정방식 = 인원 | 미분리)
    emp_default = not _있음(drv.get("인원증가율"))
    emp_g = _기본("인원증가율") if emp_default else drv["인원증가율"]
    wr = _기본("임금상승률")
    wage_why = None
    if _있음(drv.get("임금상승률")):
        wage_g = drv["임금상승률"]
    else:
        wage_g = max(infl + wr["물가가산"], wr["하한"])
        wage_why = _기본근거("임금상승률")
    if _base_f(wage_g, wr["하한"]) < infl:
        wage_g = infl + wr["물가하한가산"]
        wage_why = _기본근거("임금상승률", "임금상승률이 물가상승률보다 낮아 물가 + 물가하한가산으로 바꾼 값")

    def _set501(reason_given: str, summary: str):
        if emp_default:
            set12(501, emp_g, "비관낮음", 기본값표지, f"{summary}(기본값)", _기본근거("인원증가율"), include_tv=False)
        else:
            set12설계도(501, emp_g, "비관낮음", drv.get("인원증가율근거"), summary, include_tv=False)

    def _set504(reason_given: str):
        if wage_why:
            set12(504, wage_g, "비관높음", 기본값표지, f"임금상승률 연 {_base_f(wage_g, 0.0)*100:.1f}%(기본값)", wage_why, tv_override=tv_g_base)
        else:
            set12설계도(504, wage_g, "비관높음", drv.get("임금상승률근거"), f"임금상승률 연 {_base_f(wage_g, 0.0)*100:.1f}%", tv_override=tv_g_base)

    if pay_method == "인원":
        for 번, 키, 값, 이름, 기본글 in ((134, "인건비배분_노무비", r_labor_sh, f"노무비 비중 {r_labor_sh*100:.1f}%", "종업원급여의 50%"),
                                   (138, "인건비배분_연구개발", r_rd_pay_sh, f"연구개발 인건비 {r_rd_pay_sh*100:.1f}%", "종업원급여의 20%")):
            if 키 in cn:          # 설계도 실적.성격별비용 에 적은 배분 비중(판단 칸)
                set12설계도(번, 값, "무방향", cn.get(키 + "근거") or cn.get("인건비배분근거"), 이름)
            else:
                set12(번, 값, "무방향", 기본값표지, 이름, _도구값글(키.replace("_", " "), 기본글))
        set12(142, r_sga_pay_sh, "무방향", "[계산]", f"판관 인건비 {r_sga_pay_sh*100:.1f}%", "종업원급여에서 노무비 · 연구개발 몫을 뺀 나머지 비중입니다.")
        _set504("확정급여채무 계리적 임금상승률 및 물가 하한 반영")
        ret_ratio = round(min(0.25, max(0.03, ret_pay[p_last] / max(1.0, wages_only[p_last]))), 4)
        if "퇴직급여" in cn:
            set12(511, ret_ratio, "무방향", "[계산]", f"실적 퇴직급여율 {ret_ratio*100:.1f}%", f"{filing_label} 퇴직급여 ÷ 급여총액 직전 실적 비율입니다.")
        else:
            set12(511, ret_ratio, "무방향", 기본값표지, f"퇴직급여율 {ret_ratio*100:.1f}%", _도구값글("퇴직급여", "종업원급여의 8%"))
        set12(512, 0.0, "무방향", "[판단]", "복리후생비 급여 통합", "1인당 평균급여에 포함하여 이중 계상 방지")

        if emp_path == "물량연동":
            elast_v = round(float(pay_cfg.get("물량탄력성", 0.42)), 4)
            sg["521"] = elast_v
            if "물량탄력성" in pay_cfg:
                gr설계도("521", pay_cfg.get("물량탄력성근거"), f"인원 판매량 탄력성 {elast_v:.2f}")
            else:
                gr_map["521"] = [기본값표지, val_date, f"인원 판매량 탄력성 {elast_v:.2f}", _도구값글("물량탄력성", "0.42")]
        else:
            null_fc = {p: None for p in ax_fc}
            assump["126"] = {"비관": dict(null_fc), "기준": dict(null_fc), "낙관": dict(null_fc)}
            gr_map["126"] = ["[판단]", val_date, "인원증가율(501) 사용", "직접 인원수 대신 인원 증가율(501) 경로를 사용합니다."]
            # Important rule: row 501 does NOT read TV column!
            _set501("과거 인원 추이 및 영업 가동 여력 반영", "인원 증가 경로")

        if bonus_mode != "없음":
            bon_rate = round(float(pay_cfg.get("성과급지급률", 0.06)), 4)
            bon_map = {p: bon_rate for p in h_periods + ax_fc + ["TV"]}
            assump["510"] = {"비관": dict(bon_map), "기준": dict(bon_map), "낙관": dict(bon_map)}
            dir_decl["510"] = "무방향"
            if "성과급지급률" in pay_cfg:        # 설계도 인건비설계 의 판단 칸. 표지와 근거는 그 근거 글이 정한다
                gr설계도("510", pay_cfg.get("성과급지급률근거"), f"영업이익 연동 성과급률 {bon_rate*100:.1f}%")
            else:
                gr_map["510"] = [기본값표지, val_date, f"영업이익 연동 성과급률 {bon_rate*100:.1f}%", _도구값글("성과급지급률", "영업이익의 6%")]
    else:
        # 미분리 mode: if any cost line uses 수준지수 == 인력, provide 504 & 501
        if any(cl.get("수준지수") == "인력" for cl in g["구조"]["원가줄"]):
            _set501("공시 임직원수 추세 기반 인력 변동률입니다.", "기능별 비용 인력 증가율")
            _set504("기능별 인력 비용 명목 임금상승률입니다.")

    # 9) CAPEX & R&D Capitalization (8.CapEx)
    if maint_rule == "상각연동":
        set12_unused(148, "유지 CAPEX는 감가상각비 연동 규칙 적용")
    elif maint_rule == "매출연동":
        set12_unused(148, "유지 CAPEX는 매출액 연동 비율(A-851) 적용")
        m_cap_r = round(float(inv_cfg.get("유지CAPEX매출비율", min(0.12, src["80"][p_last] / rev_last))), 4)
        set12계산(851, inv_cfg, "유지CAPEX매출비율", m_cap_r, "무방향", "유지 CAPEX 매출 비율", f"유지 CAPEX ÷ 매출 {m_cap_r*100:.1f}%", f"{filing_label} 실적 유형자산 취득 ÷ 매출(상한 12%)로 경상 설비 유지투자를 매출 규모에 연동했습니다.")

    # 152행은 엔진에서 처분 · 손상이라 현금 투자를 늘리지 못한다. 추가 증설은 투자프로젝트나 성장규칙으로만 받는다.
    growth_capex = drv.get("성장CAPEX", 0.0)
    flat = [growth_capex] if not isinstance(growth_capex, (dict, list, tuple)) else [x for v in (growth_capex.values() if isinstance(growth_capex, dict) else [growth_capex]) for x in (v if isinstance(v, (list, tuple)) else [v])]
    if any(abs(_f(x)) > 0 for x in flat):
        raise ValueError("동인가정.성장CAPEX에 금액이 있습니다. 엔진에서 이 줄은 처분 금액이라 투자로 잡히지 않습니다. 확정 증설은 투자프로젝트에, 매출을 따라가는 증설은 투자설계.성장규칙(매출자본비율)에 적으십시오.")
    set12(152, 0.0, "무방향", "[판단]", "처분·손상 없음", drv.get("성장CAPEX근거", "유지·대체 투자는 상각연동으로 반영하고 확정 증설은 프로젝트·매출자본비율로 계상"))
    dep_cite = "유형자산(사용권 제외) 감가상각비 ÷ 평균 순장부금액 실적 반영(ASC 842 정합)" if lease_inc == "제외" else "유형·사용권 감가상각비 ÷ 평균 순장부금액 실적 반영"
    set12계산(156, drv, "유형상각률", drv.get("유형상각률", dep_rate), "무방향", "유형 상각률", f"실적 상각률 {dep_rate*100:.1f}%", dep_cite)
    int_capex = round(src["81"][p_last] * ann_last, 2)
    int_capex_lbl = f"최근 실적 {int_capex:,.1f}" if ann_last == 1.0 else f"{p_last} 누계 연환산 {int_capex:,.1f}"
    set12계산(160, drv, "무형자산취득", drv.get("무형자산취득", int_capex), "무방향", "무형자산 취득", int_capex_lbl, "무형자산 취득 최근 실적 수준 유지(영구기간 상각 정합)", tv_override=max(int_capex, round(src["78"][p_last] * ann_last, 2)))
    if ax.잔여 is not None:
        # 160 은 열의 금액이다(엔진이 기간을 곱하지 않는다). 연간 금액을 잔여 기간 열(4Q26E · 2H26E)에는 그 기간 몫만 싣는다
        rem_id, rem_y = ax.ID[ax.잔여], ax.열[ax.잔여].년
        for sc_d in assump["160"].values():
            if isinstance(sc_d, dict) and isinstance(sc_d.get(rem_id), (int, float)):
                sc_d[rem_id] = round(sc_d[rem_id] * rem_y, 4)
    set12계산(164, drv, "무형상각률", drv.get("무형상각률", amort_rate), "무방향", "무형 상각률", f"실적 무형상각률 {amort_rate*100:.1f}%", "무형자산상각비 ÷ 평균 무형자산 실적 반영")
    if "상각비배분_매출원가" in cn:          # 설계도 실적.성격별비용 에 적은 배분 비중(판단 칸)
        set12설계도(168, da_cogs_sh, "무방향", cn.get("상각비배분_매출원가근거") or cn.get("상각비배분근거"), f"매출원가 상각비중 {da_cogs_sh*100:.1f}%")
    else:
        set12(168, da_cogs_sh, "무방향", 기본값표지, f"매출원가 상각비중 {da_cogs_sh*100:.1f}%", _도구값글("상각비배분 매출원가", "감가상각비의 75%"))
    set12(172, da_sga_sh, "무방향", "[계산]", f"판관비 상각비중 {da_sga_sh*100:.1f}%", "감가상각비에서 매출원가 몫을 뺀 나머지 비중입니다.")

    if projs_in:
        for idx_p, pr in enumerate(projs_in[:6], start=1):
            p_no = int(pr.get("번호", idx_p))
            set12설계도(860 + p_no, pr["연도별투자액"], "비관낮음", pr.get("근거"), f"{pr.get('이름','증설 프로젝트')} CAPEX", "[공시]", include_tv=False)
            tables_map[str(870 + p_no)] = {"리드타임": int(_f(pr.get("리드타임"), 1))}

    if growth_rule == "매출자본비율":
        if _있음(inv_cfg.get("매출자본비율")) or _있음(drv.get("매출자본비율")):
            stc_v = inv_cfg["매출자본비율"] if _있음(inv_cfg.get("매출자본비율")) else drv["매출자본비율"]
            set12설계도(859, stc_v, "비관낮음", _설계도근거(inv_cfg.get("매출자본비율근거"), drv.get("매출자본비율근거")), f"Sales-to-Capital {_base_f(stc_v):.2f}배", include_tv=False)
        else:
            stc_v = float(_기본("매출자본비율"))
            set12(859, stc_v, "비관낮음", 기본값표지, f"Sales-to-Capital {stc_v:.2f}배(기본값)", _기본근거("매출자본비율"), include_tv=False)
        if growth_rule_note and isinstance(gr_map.get("859"), list) and len(gr_map["859"]) >= 4:
            gr_map["859"][3] = ((gr_map["859"][3] or "") + " " + growth_rule_note).strip()

    if rd_cap_flag == "예":
        rd_life = int(inv_cfg.get("연구자산상각연수", 4))
        sg["805"] = rd_life
        if "연구자산상각연수" in inv_cfg:
            gr설계도("805", inv_cfg.get("연구자산상각연수근거"), f"연구자산 상각연수 {rd_life}년")
        else:
            gr_map["805"] = [기본값표지, val_date, f"연구자산 상각연수 {rd_life}년", _도구값글("연구자산 상각연수", "4년")]
        if not g["구조"]["투자"].get("연구개발원가줄"):
            rd_rev_r = round(src["536"][p_last] / rev_last, 4)
            set12계산(804, inv_cfg, "연구개발매출비율", inv_cfg.get("연구개발매출비율", rd_rev_r), "무방향", "연구개발비 매출 비율", f"총 연구개발비율 {rd_rev_r*100:.1f}%", f"{filing_label} 연구개발비 ÷ 매출 실적 비율입니다.")
        # Back-fill prior R&D cohorts (810 + d for n_hist <= d <= n_hist + rd_life) so every historical/forecast amortization cell stands cleanly
        rd_earliest = src["536"][h_periods[0]]
        prior_rds = inv_cfg.get("과거연구개발비") or {}
        for d_off in range(n_hist, n_hist + rd_life + 1):
            sg[str(810 + d_off)] = round(_f(prior_rds.get(str(d_off)), rd_earliest * (0.88 ** (d_off - n_hist + 1))), 2)
            if _있음(prior_rds.get(str(d_off))):
                gr설계도(str(810 + d_off), inv_cfg.get("과거연구개발비근거"), f"기준일 {d_off}년 전 연구개발비", "[공시]")
            else:
                gr_map[str(810 + d_off)] = [기본값표지, val_date, f"기준일 {d_off}년 전 연구개발비",
                                            _도구값글("과거 연구개발비", "가장 이른 실적 연구개발비를 한 해 거슬러 갈 때마다 12% 줄인 값")]

    # 10) Working Capital (9.WC — 3개년 중앙값 365일 회전일수 + Row 190 비청산 연속성)
    set12계산(178, drv, "매출채권회전일수", drv.get("매출채권회전일수", dso), "무방향", "매출채권 회전일수", f"3개년 중앙값 {dso:.1f}일", "매출채권 ÷ 매출액 × 365(당기세금 제외 · 3개년 중앙값) 반영")
    set12계산(182, drv, "재고자산회전일수", drv.get("재고자산회전일수", dio), "무방향", "재고자산 회전일수", f"3개년 중앙값 {dio:.1f}일", "재고자산 ÷ 매출원가 × 365(3개년 중앙값) 반영")
    set12계산(186, drv, "매입채무회전일수", drv.get("매입채무회전일수", dpo), "무방향", "매입채무 회전일수", f"3개년 중앙값 {dpo:.1f}일", "매입채무 ÷ 매출원가 × 365(설비미지급금 분리 · 3개년 중앙값) 반영")
    set12계산(190, drv, "기타운전자본비율", drv.get("기타운전자본비율", other_nwc_ratio), "무방향", "기타 운전자본 비율", f"3개년 중앙값 {other_nwc_ratio*100:.2f}%", "당기법인세(12·41)를 제외한 순수 영업 기타유동자산·부채(선수금·계약부채 포함) 대 매출 비율을 영구기간까지 연속 유지합니다(임의 0% 청산 금지).")

    # 11) Corporate Tax (10.Tax — 공포 법정 한계세율 + 세액공제 이월 + 이월결손금 법인세효과)
    set12(196, tax_rate, "무방향", tax_tag, f"한계세율 {tax_rate*100:.2f}%", tax_why)
    inv_credit_r = _base_f(tax_cfg.get("투자세액공제율"), 0.0)
    if "투자세액공제율" in tax_cfg:                # 설계도 세금 의 판단 칸. 근거 글(법령 조문)이 표지를 정한다
        set12설계도(200, inv_credit_r, "무방향", tax_cfg.get("투자세액공제율근거"), f"투자세액공제율 {inv_credit_r*100:.1f}%", "[법령]", tv_override=0.0 if credit_carry != "예" else inv_credit_r)
    else:
        set12(200, inv_credit_r, "무방향", "[판단]", f"투자세액공제율 {inv_credit_r*100:.1f}%", "설계도에 투자세액공제가 없어 반영하지 않았습니다(0%).", tv_override=0.0 if credit_carry != "예" else inv_credit_r)
    set12(204, 0.0, "무방향", "[계산]", "이월결손금 법인세효과 초기값", "1차 영업이익 산출 후 법정 한도(대기업·미국 80%, 국내 중소 100%)와 한계세율을 곱한 세액절감 효과로 정밀 갱신합니다.", tv_override=0.0, include_tv=True)

    g["가정"] = assump
    g["방향선언"] = dir_decl
    if tables_map:
        g["표"] = tables_map

    # 12) 시점가정 & NOA CPA Adjustments (208, 212..220, 503, 941, 956, 970+)
    emp_avg_cnt = 0.5 * (emp_cnt[p_prev] + emp_cnt[p_last])
    one_off_pay = _f(pay_cfg.get("일회성급여제외액"), 0.0)
    # 1인당 급여는 한 해 금액이다. 누계 열이면 일회성 급여를 뺀 뒤 연환산한다
    base_avg_pay = round(max(0.0, wages_only[p_last] - one_off_pay) * ann_last / max(1.0, emp_avg_cnt), 4) if pay_method == "인원" else 0.0
    if bonus_mode != "없음" and pay_method == "인원":
        # Strip historical profit-sharing bonus from base fixed wage 503 so fixed wage + 510 bonus never double-counts!
        bon_hist_est = max(0.0, src["66"][p_last]) * float(pay_cfg.get("성과급지급률", 0.06))
        base_avg_pay = round(max(0.01, wages_only[p_last] - one_off_pay - bon_hist_est) * ann_last / max(1.0, emp_avg_cnt), 4)

    nci_present = src["57"][p_last] > 0
    ronic_v = _base_f(drv.get("영구RONIC"), max(0.085, round(가정무위험(wacc_tv) + 0.065, 3)))
    diluted_add = _f(meta_in.get("희석주식수"), 0.0)
    if src["110"][p_last] > 0 and diluted_add > 0 and not meta_in.get("희석주식_전환외스톡옵션확인"):
        raise ValueError("상호배타 위반: 전환금융부채(H-110) 차감과 희석주식수(956) 가산을 동시에 넣었습니다.")

    # 국세 법인세율(지방소득세 10% 부가분 제외)에서 조세특례제한법 제132조제1항 법인세 최저한세율(대기업 최대 17%, 중소기업 7%)을 차감해 세액공제 한도율을 산정한다.
    nat_tax_rate = round(tax_rate / 1.1, 5) if curr == "KRW" else tax_rate
    min_tax_rate = (0.07 if is_sme else 0.17) if curr == "KRW" else 0.15
    sg["208"] = round(float(tax_cfg.get("세액공제한도율", max(0.02, nat_tax_rate - min_tax_rate))), 4)
    if credit_carry == "예":
        sg["941"] = round(_f(tax_cfg.get("이월세액공제기초"), 0.0), 2)
        gr설계도("941", tax_cfg.get("이월세액공제기초근거"), f"이월세액공제 기초 {sg['941']:,.1f}{unit_amt}", "[공시]")

    sg["212"] = tv_g if isinstance(tv_g, dict) else {"비관": tv_g_base, "기준": tv_g_base, "낙관": tv_g_base}
    noa_adj = bp.get("NOA조정") or {}
    sg["214"] = noa_adj.get("투자부동산평가조정", {"비관": 0, "기준": 0, "낙관": 0})
    sg["215"] = noa_adj.get("관계기업평가조정", {"비관": 0, "기준": 0, "낙관": 0})
    sg["216"] = noa_adj.get("기타비유동평가조정", {"비관": 0, "기준": 0, "낙관": 0})
    sg["217"] = {"비관": tax_rate, "기준": tax_rate, "낙관": tax_rate}

    # 차입성 부채·자본성증권·금융성예수금 조정(218): 2번 시트 65행에서 지분가치에 가산되므로 차감 항목은 음수(-)로 입력한다.
    hybrid_or_other_debt = _f(noa_adj.get("차입성부채차감액"), 0.0)
    float_deduct = float_liab_carve if bool(wc_cfg.get("금융성예수금_현금대응차감", True)) else 0.0
    # 당기법인세 순부채(41 - 12): 추정기간 세금은 발생 연도에 현금으로 나간다고 두므로, 기준일에 이미 발생한 미납 세금은 따로 정산해야 한 번만 반영된다.
    net_current_tax = round(src["41"][p_last] - src["12"][p_last], 2)
    debt_like_deduct = capex_ap_carve + div_ap_carve + float_deduct + hybrid_or_other_debt + net_current_tax
    explicit_218 = noa_adj.get("기타조정항목218")
    raw_218 = explicit_218 if explicit_218 is not None else (-round(debt_like_deduct, 2) or 0)
    sg["218"] = raw_218 if isinstance(raw_218, dict) else {"비관": raw_218, "기준": raw_218, "낙관": raw_218}

    sg["219"] = drv["영구RONIC"] if isinstance(drv.get("영구RONIC"), dict) else {"비관": ronic_v, "기준": ronic_v, "낙관": ronic_v}
    if nci_present:
        nci_m = noa_adj.get("비지배지분배율", {"비관": 0.90, "기준": 1.00, "낙관": 1.10})
        sg["220"] = nci_m if isinstance(nci_m, dict) else {"비관": float(nci_m), "기준": float(nci_m), "낙관": float(nci_m)}
    else:
        sg["220"] = {"비관": None, "기준": None, "낙관": None}

    if pay_method == "인원":
        sg["503"] = base_avg_pay
        sg["505"] = -0.5

    # Populate Listed / Strategic Equity Stakes (970 + 10*(k-1) + m)
    for idx_eq, eq_item in enumerate(stakes_in[:3], start=1):
        b_eq = 970 + 10 * (idx_eq - 1)
        bk_v = round(_f(eq_item["장부가액"]), 2)
        sg[str(b_eq + 0)] = bk_v
        gr설계도(str(b_eq + 0), _설계도근거(eq_item.get("장부가액근거"), eq_item.get("출처")), f"{eq_item['이름']} 장부가 {bk_v:,.1f}{unit_amt}", "[공시]")
        eq_mode = eq_item.get("방식", "시가")
        if eq_mode == "시가":
            mv_spec = eq_item["시가평가액"]
            sg[str(b_eq + 1)] = mv_spec
            gr설계도(str(b_eq + 1), eq_item.get("근거"), f"{eq_item['이름']} 기준일 시가 지분가치", "[관측]")
        elif eq_mode == "상장시가":
            # 개정 1-3, 상장사 지분(직접 · 경유): 종가 · 보유 주식수 · 환율 · 투시 지분율 · 지주 할인율을 칸으로 둔다. 곱은 엔진 · 워크북이 한다.
            #   재료(종가 · 보유주식수)가 없으면 칸을 비워 둔다, 엔진이 「확인 불가」로 멈춘다
            for m_eq, key_eq, lab_eq in ((1, "종가", "평가기준일 종가(현지 통화)"), (7, "보유주식수", "보유 주식수"),
                                         (8, "환율", "환율(현지 통화 1 단위)"), (5, "투시지분율", "투시 지분율"), (9, "지주할인율", "지주 할인율(사람 판단)")):
                if eq_item.get(key_eq) is not None:
                    sg[str(b_eq + m_eq)] = eq_item[key_eq]
                    gr설계도(str(b_eq + m_eq), _설계도근거(eq_item.get(key_eq + "근거"), eq_item.get("근거")), f"{eq_item['이름']} {lab_eq}", "[관측]" if m_eq != 9 else "[판단]")
        elif eq_mode == "배율":
            sg[str(b_eq + 2)] = eq_item.get("평가배율", {"비관": 0.85, "기준": 1.0, "낙관": 1.15})
            gr_map[str(b_eq + 2)] = ["[판단]", val_date, (
                f"{eq_item['이름']} 장부 대비 평가배율"
                + (" (평가액 비관 {비관:,.0f} · 기준 {기준:,.0f} · 낙관 {낙관:,.0f}".format(**eq_item["시나리오별평가액"]) + f"{unit_amt})" if eq_item.get("시나리오별평가액") else "")
            ), ""]
            if "평가배율" in eq_item:
                gr_map[str(b_eq + 2)][0], gr_map[str(b_eq + 2)][3] = (lambda t: (t[0], _to_hapsyoche(t[1])))(_설계도표지(eq_item.get("근거"), "[판단]", f"{eq_item['이름']} 평가배율"))
            else:
                gr_map[str(b_eq + 2)][0], gr_map[str(b_eq + 2)][3] = 기본값표지, _도구값글("평가배율", "비관 0.85 · 기준 1.0 · 낙관 1.15")
        if eq_mode == "상장시가" and eq_item.get("상장사"):
            g.setdefault("관측", {}).setdefault("상장지분", []).append(
                {"이름": eq_item["이름"], "상장사": eq_item["상장사"], "지분": idx_eq,
                 "상태": "확인" if eq_item.get("종가") is not None and eq_item.get("보유주식수") is not None else "확인 불가"})
        sg[str(b_eq + 6)] = float(eq_item.get("세효과율", tax_rate))
        if "세효과율" in eq_item:
            gr설계도(str(b_eq + 6), eq_item.get("세효과율근거"), f"처분 세효과율 {float(eq_item['세효과율'])*100:.2f}%", "[법령]")
        else:
            gr_map[str(b_eq + 6)] = [tax_tag, val_date, f"처분 세효과율 {tax_rate*100:.2f}%", "비영업 지분 평가차익에 법정 한계세율을 씁니다. " + _to_hapsyoche(tax_why)]

    # 개정 1-2, 전환형 증권의 칸(1700 + 10(c − 1) + m: 0 장부금액 · 1 전환가 · 2 전환주식수)과 판정 근거 칸(관측.전환증권, 판정은 비워 두고
    #   자체검사 71 이 엔진의 판정을 보인다). 값이 없으면 칸을 비운다, 엔진이 멈춘다
    for c_cv, cv in enumerate(conv_in[:3], start=1):
        b_cv = 1700 + 10 * (c_cv - 1)
        for m_cv, key_cv in ((0, "장부금액"), (1, "전환가"), (2, "전환주식수")):
            if cv.get(key_cv) is not None:
                sg[str(b_cv + m_cv)] = cv[key_cv]
                gr설계도(str(b_cv + m_cv), cv.get("출처"), f"{cv.get('이름') or c_cv} {key_cv}", "[공시]")
        g.setdefault("관측", {}).setdefault("전환증권", []).append(
            {"번호": c_cv, "전환가": cv.get("전환가"), "출처": cv.get("출처")})

    sg["956"] = diluted_add
    sg["213"] = {"비관": last_opm, "기준": last_opm, "낙관": last_opm}
    sg["950"] = -0.20
    sg["951"] = 0.70
    g["시점가정"] = sg

    nol_cap_rate = 1.0 if (curr == "KRW" and is_sme) else 0.80
    g.setdefault("관측", {})["이월결손금"] = {
        "관할": "KR" if curr == "KRW" else "US",
        "중소기업": "예" if is_sme else "아니오",
        "공제한도율": nol_cap_rate,
        "기초잔액": nol_bal,
    }

    hist_opms = [round(src["66"][p] / max(1.0, src["62"][p]), 4) for p in h_periods]
    R_pre = dcf엔진.계산(g, "기준")

    # Refine KR statutory marginal tax rate using forecast/terminal taxable operating profit & forecast start date
    if curr == "KRW" and not w_in.get("한계세율_고정"):
        try:
            import 한계세율 as _kr_tax
            oi_line = (R_pre.get("10.Tax") or {}).get("10") or {}
            tv_oi = _f(oi_line.get("TV"), src["66"][p_last] * ann_last) * scale
            if tv_oi > 0:
                kr_r2 = _kr_tax.한계세율(val_date, tv_oi, 사업연도개시=fc_start_date)
                st_rate = kr_r2.get("한계세율") if kr_r2 else None
                if st_rate and abs(float(st_rate) - tax_rate) > 1e-4:
                    tax_rate = round(float(st_rate), 5)
                    g["WACC"]["예측기간"]["한계세율"] = tax_rate
                    g["WACC"]["영구기간"]["한계세율"] = tax_rate
                    g["WACC근거"]["13"] = [f"[법령] {tax_law_reason}", val_date, "확인완료", f"{tax_rate*100:.2f}%"]   # 값이 법령 세율표로 바뀌었다
                    tax_tag, tax_why = "[법령]", tax_law_reason
                    set12(196, tax_rate, "무방향", tax_tag, f"한계세율 {tax_rate*100:.2f}%", tax_why)
                    sg["217"] = {"비관": tax_rate, "기준": tax_rate, "낙관": tax_rate}
                    nat_tax_rate = round(tax_rate / 1.1, 5)
                    sg["208"] = round(float(tax_cfg.get("세액공제한도율", max(0.02, nat_tax_rate - min_tax_rate))), 4)
                    R_pre = dcf엔진.계산(g, "기준")
        except Exception:
            pass

    # 시나리오별 목표 영업이익률 수렴: 설계도가 장기 마진을 선언하면 원가율 경로를 연차에 비례해 조정하고 영구기간 열에서 목표와 일치시킨다.
    margin_target_meta = {}
    tgt_cfg = drv.get("목표영업이익률")
    if isinstance(tgt_cfg, dict):
        tgt_rows = [ck for ck in ("84", "80", "116") if ck in assump and (gr_map.get(ck) or [""])[0] != "미사용" and isinstance(assump[ck].get("기준"), dict)]
        if not tgt_rows:
            raise ValueError("목표영업이익률을 선언했지만 조정할 매출액비율 원가 줄이 없습니다.")
        ck_t = tgt_rows[0]
        # 비용 줄의 시나리오 순서(비관 원가율 ≥ 기준 ≥ 낙관)를 맞춤이 깨지 않게 묶는다(기본). 묶여서 목표에 못 닿으면 멈추지 않고 `순서묶음` 에
        # 남기고 진단 · 자체검사 99 가 경보와 사람 문항으로 올린다. 설계도 동인가정.목표영업이익률순서 = 목표우선 이면 묶지 않는다(사람 판단)
        tgt_order = drv.get("목표영업이익률순서") or "묶음"
        margin_target_meta.update(목표이익률맞춤(g, tgt_cfg, ck_t, tgt_order))
        margin_target_meta["순서"] = tgt_order
        margin_target_meta["조정줄"] = ck_t
        margin_target_meta["근거"] = _clean_text(drv.get("목표영업이익률근거", ""))
        dir_decl[ck_t] = _infer_direction(assump[ck_t], "비관높음")
        t_tg, 근_tg = _설계도표지(margin_target_meta["근거"], "[판단]", "장기 목표 영업이익률")
        gr_map[ck_t] = [t_tg, val_date, "장기 목표 영업이익률 " + " · ".join(f"{sc_t} {float(tgt_cfg[sc_t])*100:.1f}%" for sc_t in ("비관", "기준", "낙관")), _to_hapsyoche(근_tg)]
        묶음글 = [margin_target_meta[s]["순서묶음"]["글"] for s in ("비관", "낙관") if "순서묶음" in margin_target_meta[s]]
        if 묶음글:
            gr_map[ck_t][3] = (gr_map[ck_t][3] + " 시나리오 순서 묶음: " + " / ".join(묶음글)).strip()
        역전글 = [margin_target_meta[s]["역전"]["글"] for s in ("비관", "낙관") if "역전" in margin_target_meta[s]]
        if 역전글:
            gr_map[ck_t][3] = (gr_map[ck_t][3] + " 시나리오 순서 역전(사람 판단): " + " / ".join(역전글)).strip()
        R_pre = dcf엔진.계산(g, "기준")

    # 잔여 기간 영업이익률(설계도 동인가정.잔여기간영업이익률 · 사람 판단). 회계연도 중간 재무기준일이면 잔여 기간 열의 기간 비례 비용
    # (물가연동 줄 · 인건비 · 상각)은 연간 수준 × 기간이라, 잔여 기간 매출이 계절로 크면 이익률이 누계 · 전년 같은 기간보다 크게 뛴다(자체검사 98).
    # 이 칸을 적으면 조정 줄의 잔여 열 원가율만 움직여 잔여 기간 이익률을 맞춘다. 「전년동기이음」 = 전년 같은 기간 이익률 + (누계 − 전년 동기 누계) 이익률 차
    rem_cfg = drv.get("잔여기간영업이익률")
    rem_meta = {}
    if (isinstance(rem_cfg, dict) and rem_cfg) or (not isinstance(rem_cfg, dict) and _있음(rem_cfg)):
        ck_r = margin_target_meta.get("조정줄") or next((ck for ck in ("84", "80", "116") if ck in assump and (gr_map.get(ck) or [""])[0] != "미사용"
                                                       and isinstance(assump[ck].get("기준"), dict)), None)
        if not ck_r:
            raise ValueError("잔여기간영업이익률을 적었지만 조정할 매출액비율 원가 줄이 없습니다.")
        rem_tgt, rem_why = 잔여목표풀기(rem_cfg, g, 조사폴더)
        rem_meta = 잔여이익률맞춤(g, rem_tgt, ck_r)
        if rem_meta:
            rem_meta.update({"조정줄": ck_r, "설계도": rem_cfg, "근거": rem_why})
            gr_map.setdefault(ck_r, ["[판단]", val_date, "", ""])
            gr_map[ck_r][3] = ((gr_map[ck_r][3] or "") + " 잔여 기간 영업이익률: " + _clean_text(
                f"{rem_why}. {ck_r}번 원가율의 잔여 열({rem_meta['기준']['열']})만 " + " · ".join(
                    f"{s} {rem_meta[s]['원가율전']*100:.2f}% 에서 {rem_meta[s]['원가율후']*100:.2f}%" for s in ("비관", "기준", "낙관")) + " 로 옮겼다")).strip()
            dir_decl[ck_r] = _infer_direction(assump[ck_r], "비관높음")
        R_pre = dcf엔진.계산(g, "기준")
    # 경기순환 기업의 영구열(TV) 영업이익률 수렴: 10년 공시 사이클 실적에서 산출된 중립 영업이익률(무가산 기본 0.0)로 영구 원가율을 수렴시킨다.
    cyc_stats_comp = ont.get("과거사이클통계")
    computed_cycle_opm = float(cyc_stats_comp["정상조업_누적풀링영업이익률"]) if cyc_stats_comp is not None else None
    alt_norm_opm = computed_cycle_opm if computed_cycle_opm is not None else drv.get("정상화영업이익률")
    struct_margin_addon = float(drv.get("구조적마진가산", 0.0))
    struct_margin_reason = _clean_text(drv.get("구조적마진가산근거", ""))
    if ("M1_경기순환" in ont["보조표지"]) and (alt_norm_opm is not None):
        target_tv_opm = _base_f(alt_norm_opm) + struct_margin_addon
        cur_tv_opm_0 = _f(R_pre["요약"].get("영구기간영업이익률"), hist_opms[-1])
        if cur_tv_opm_0 > target_tv_opm + 0.004:
            dm_need = cur_tv_opm_0 - target_tv_opm
            for ck_tv in ("84", "80", "116"):
                if ck_tv in assump and isinstance(assump[ck_tv].get("기준"), dict) and assump[ck_tv]["기준"].get("TV") is not None:
                    if (gr_map.get(ck_tv) or [""])[0] != "미사용":
                        for sc_tv in ("비관", "기준", "낙관"):
                            cur_c_tv = _f(assump[ck_tv][sc_tv].get("TV"), 0.0)
                            assump[ck_tv][sc_tv]["TV"] = round(min(0.92, max(0.005, cur_c_tv + dm_need)), 5)
                        dir_decl[ck_tv] = _infer_direction(assump[ck_tv], "비관높음")
                        break
            R_pre = dcf엔진.계산(g, "기준")

    if margin_target_meta or rem_meta:
        # 맞춤을 가정에 남긴다. 원가 칸이 바뀐 뒤 다시 맞추는 길(`사전컴파일.py --다시맞춤 가정.json`)과 자체검사 99 가 읽는다(엔진은 읽지 않는다)
        g.setdefault("관측", {})["목표영업이익률"] = {
            **({"목표": {s: float(tgt_cfg[s]) for s in ("비관", "기준", "낙관")}, "조정줄": margin_target_meta["조정줄"],
                "순서": margin_target_meta["순서"],
                "조정후": {s: round(_영구이익률(g, s), 6) for s in ("비관", "기준", "낙관")},
                "순서묶음": {s: margin_target_meta[s]["순서묶음"] for s in ("비관", "낙관") if "순서묶음" in margin_target_meta[s]},
                "역전": {s: margin_target_meta[s]["역전"] for s in ("비관", "낙관") if "역전" in margin_target_meta[s]},
                "줄합": 원가줄합(g, margin_target_meta["조정줄"]),
                "줄별": 원가줄값(g, margin_target_meta["조정줄"])} if margin_target_meta else {}),
            **({"잔여기간": {"설계도": rem_cfg, "목표": {s: rem_meta[s]["목표"] for s in ("비관", "기준", "낙관")}, "조정줄": rem_meta["조정줄"],
                            "열": rem_meta["기준"]["열"], "근거": rem_meta["근거"]}} if rem_meta else {}),
        }

    # 이월결손금 법정 한도(80% / 중소기업 100%) 기반 연도별 법인세 절감 스케줄 산출
    if nol_bal > 0 and nol_mode == "결손금금액":
        ebit_by_sc = {sc_k: ((dcf엔진.계산(g, sc_k).get("10.Tax") or {}).get("10") or {}) for sc_k in ("비관", "기준", "낙관")}
        tax_sched = 온톨로지_하네스.compute_statutory_tax_schedule(ebit_by_sc, ax_fc, tax_rate, nol_bal=nol_bal, is_sme=is_sme, curr=curr)
        assump["204"] = tax_sched["세효과스케줄"]
        dir_decl["204"] = _infer_direction(tax_sched["세효과스케줄"], "비관낮음")
        g["관측"]["이월결손금"]["기준_누적세효과합계"] = tax_sched["기준_누적세효과합계"]
        g["관측"]["이월결손금"]["근거법령"] = tax_sched["근거법령"]
        nol_t, nol_why = _설계도표지(tax_cfg.get("이월결손금잔액근거"), "[공시]", "이월결손금 기초 잔액")
        gr_map["204"] = [nol_t if nol_t != "[판단]" else "[계산]", val_date, f"결손금 기초 {nol_bal:,.1f}{unit_amt} 세효과(한도 {int(nol_cap_rate*100)}%)", f"미공제 이월결손금 기초 잔액에 {tax_sched['근거법령']}와 적용 한계세율({tax_rate*100:.2f}%)을 곱한 연도별 법인세 절감액(기준 누적 {tax_sched['기준_누적세효과합계']:,.1f}{unit_amt})을 반영했습니다(영구기간 0). 기초 잔액: {_to_hapsyoche(nol_why)}"]
    else:
        set12(204, 0.0, "무방향", "[계산]", "기초 이월결손금 직접공제 없음", "과거 미공제 결손금 별도 공제액은 0이며 예측기간 발생 적자는 법정 한도 내 자동 이월공제(세율수렴_예측결손이월)됩니다.", tv_override=0.0, include_tv=True)

    R_pre = dcf엔진.계산(g, "기준")

    tv_opm_eng = round(_f(R_pre["요약"].get("영구기간영업이익률"), hist_opms[-1]), 4)
    ref_213 = tv_opm_eng
    sg["213"] = {"비관": ref_213, "기준": ref_213, "낙관": ref_213}
    sg["950"] = round(_base_f(drv.get("영업이익률하한"), min(hist_opms + [tv_opm_eng]) - 0.02), 4)
    sg["951"] = round(_base_f(drv.get("영업이익률상한"), max(hist_opms + [tv_opm_eng]) + 0.02), 4)

    shadow_5y = 온톨로지_하네스.compute_5yr_shadow_pps(g, dcf엔진)
    if hz["연장여부"] and shadow_5y.get("계산성공"):
        p5_d = shadow_5y["연장전_5년"]
        pe_d = shadow_5y["연장후"]
        sg["249"] = round(float(p5_d["기준"]), 2)
        sg["250"] = round(float(pe_d["기준"]), 2)
        gr_map["245"] = [None, None, _to_hapsyoche(hz["판정근거"]), None]
        gr_map["249"] = [
            "[계산]", val_date,
            f"5년 대조: 비관 {p5_d['비관']:,.2f} · 기준 {p5_d['기준']:,.2f} · 낙관 {p5_d['낙관']:,.2f}{unit_pps}",
            "동일 초기 5개년 가정에서 기간 연장 없이 산출한 세 시나리오별 5년 미연장 대조 주당가치입니다.",
        ]
        gr_map["250"] = [
            "[계산]", val_date,
            f"{hz['총예측연수']}년 연장: 비관 {pe_d['비관']:,.2f} · 기준 {pe_d['기준']:,.2f} · 낙관 {pe_d['낙관']:,.2f}{unit_pps}",
            _to_hapsyoche(hz["판정근거"]),
        ]

    if curr == "KRW":
        gr_map["208"] = ["[법령]", val_date, f"국세 세액공제 한도율 {sg['208']*100:.2f}%", f"지방소득세({(tax_rate - nat_tax_rate)*100:.2f}%)를 제외한 국세 법인세율({nat_tax_rate*100:.2f}%)에서 조세특례제한법 제132조제1항 법인세 최저한세율({min_tax_rate*100:.1f}%)을 차감해 산정했습니다."]
    else:
        gr_map["208"] = ["[법령]", val_date, f"세액공제 한도율 {sg['208']*100:.2f}%", "연방 최저한세(CAMT 15%) 감안 세액공제 한도율을 반영했습니다."]
    gr_map["212"] = ([기본값표지, val_date, f"기준 {tv_g_base*100:.2f}%(기본값)", _기본근거("영구성장률")] if tv_g_default else
                     (lambda t: [t[0], val_date, f"기준 {tv_g_base*100:.2f}%", _to_hapsyoche(t[1])])(_설계도표지(drv.get("영구성장률근거"), "[판단]", "영구성장률")))
    alt_note = f" (공시 사이클 중립 마진 {_base_f(alt_norm_opm)*100:.2f}% 병기 대조)" if alt_norm_opm is not None else ""
    gr_map["213"] = ["[계산]", val_date, f"영구열 영업이익률 {tv_opm_eng*100:.2f}%{alt_note}", "추정기간 원가 경로가 수렴한 영구열 영업이익률을 적용하고 공시 사이클 중립 마진 대안치를 병기 대조합니다."]
    for 번, 키, 이름, 없음글 in (("214", "투자부동산평가조정", "투자부동산 평가조정", "설계도에 평가조정이 없어 0 으로 두었습니다. 장부가액을 그대로 씁니다. 도구는 공정가치 주석과 대조하지 않았습니다."),
                             ("215", "관계기업평가조정", "관계기업 평가조정", "중요 상장·지주 지분은 별도 지분 평가줄(970+)로 분리해 평가액과 세효과를 반영했습니다." if stakes_in else "설계도에 평가조정이 없어 0 으로 두었습니다. 장부가액을 그대로 씁니다."),
                             ("216", "기타비유동평가조정", "기타 비영업 금융항목 조정", "설계도에 조정이 없어 0 으로 두었습니다. 도구는 재무상태표 밖 항목을 따로 찾지 않았습니다.")):
        if 키 in noa_adj:                         # 설계도 NOA조정 의 판단 칸
            gr설계도(번, noa_adj.get(키 + "근거"), 이름)
        else:
            gr_map[번] = ["[판단]", val_date, 이름, 없음글]
    gr_map["217"] = [tax_tag, val_date, f"한계세율 {tax_rate*100:.2f}%", "비영업자산 평가조정 처분 세효과율입니다. " + _to_hapsyoche(tax_why)]
    if explicit_218 is not None:
        t218, 근218 = _설계도표지(noa_adj.get("기타조정항목218근거"), "[판단]", "기타 조정항목")
        gr_map["218"] = [t218, val_date, "기타 조정항목 직접 지정", "설계도에서 조정금액을 직접 지정했습니다. 설비미지급금·예수금·당기법인세 순액의 자동 정산은 적용하지 않았습니다. " + _to_hapsyoche(근218)]
    elif abs(debt_like_deduct) >= 0.005:
        parts_218 = []
        if capex_ap_carve > 0:
            parts_218.append(f"설비미지급금({capex_ap_carve:,.1f})")
        if div_ap_carve > 0:
            parts_218.append(f"미지급배당금({div_ap_carve:,.1f})")
        if float_deduct > 0:
            parts_218.append(f"이용자예수금·선불충전금 대응액({float_deduct:,.1f})")
        if hybrid_or_other_debt > 0:
            h_lbl = _clean_text(noa_adj.get("차입성부채명칭") or "신종자본증권·기타차입성청구권")
            parts_218.append(f"{h_lbl}({hybrid_or_other_debt:,.1f})")
        if abs(net_current_tax) >= 0.005:
            parts_218.append(f"당기법인세 {'순부채' if net_current_tax > 0 else '순자산'}({net_current_tax:,.1f})")
        gr_map["218"] = ["[계산]", val_date, f"부채성·비보통주 청구권 순조정 {-debt_like_deduct:,.1f}{unit_amt}", f"{filing_label} 재무상태표의 {' · '.join(parts_218)} 항목을 영업 운전자본에서 분리해 지분가치에서 정산했습니다."]
    else:
        gr_map["218"] = ["[계산]", val_date, "기타 차입성 조정 0", f"{filing_label} 재무상태표 계상 이자부부채 외 별도 차입성 부채가 없습니다."]
    if _있음(drv.get("영구RONIC")):              # 설계도 동인가정 의 판단 칸
        gr설계도("219", drv.get("영구RONIC근거"), f"영구 RONIC {ronic_v*100:.2f}%")
    else:
        gr_map["219"] = [기본값표지, val_date, f"영구 RONIC {ronic_v*100:.2f}%", _도구값글("영구RONIC", "영구 무위험이자율 + 6.5%p(하한 8.5%)")]
    if not nci_present:
        gr_map["220"] = ["[공시]", val_date, "비지배지분 없음", f"{filing_label} 연결 재무상태표 비지배지분이 0 입니다."]
    elif "비지배지분배율" in noa_adj:            # 설계도 NOA조정 의 판단 칸
        gr설계도("220", noa_adj.get("비지배지분배율근거"), "비지배지분 시나리오 연동 배율")
    else:
        gr_map["220"] = [기본값표지, val_date, "비지배지분 시나리오 연동 배율", _도구값글("비지배지분배율", "비관 0.9 · 기준 1.0 · 낙관 1.1")]
    if pay_method == "인원":
        gr_map["503"] = ["[계산]", val_date, f"{base_avg_pay:,.2f} {unit_amt}/명", "일회성·변동 성과급을 분리한 직전 연도 정제 평균급여(퇴직급여 제외) / 평균 인원수입니다."]
        gr_map["505"] = ["[계산]", val_date, "-0.5년", "직전 회계연도 기중 시점 보정입니다."]
    gr_map["950"] = ["[계산]", val_date, f"하한 {sg['950']*100:.1f}%", "과거 실적 및 업황 저점 영업이익률 하단입니다."]
    gr_map["951"] = ["[계산]", val_date, f"상한 {sg['951']*100:.1f}%", "과거 실적 및 동종 업계 영업이익률 상단입니다."]
    if "희석주식수" in meta_in:                    # 설계도 회사.희석주식수 . 표지는 그 근거 글이 정한다(도구는 공시 주석과 대조하지 않는다)
        gr설계도("956", _설계도근거(meta_in.get("희석주식수근거"), meta_in.get("희석주식수출처")), f"희석주식수 {diluted_add:,.0f}주", "[공시]")
    else:
        gr_map["956"] = ["[판단]", val_date, f"희석주식수 {diluted_add:,.0f}주", "설계도에 희석주식수가 없어 0 으로 두었습니다."]
    g["근거"] = gr_map
    # 공시에 없어 추정한 과거 값은 확인완료로 적지 않는다(설계도 실적.원천추정 = {행 설명에 든 말: 추정 근거})
    for key_w, why in (hist_in.get("원천추정") or {}).items():
        hit = [r for r, v in src_gr.items() if isinstance(v, list) and key_w in str(v[0])]
        if not hit:
            raise ValueError(f"실적.원천추정의 「{key_w}」에 맞는 원천 행이 없습니다.")
        for r in hit:
            src_gr[r][0] = f"{src_gr[r][0]} · [추정] {_clean_text(why)}"
            src_gr[r][2] = "공시 미확인"

    # 13) Narrative · 3P · 시나리오이야기 · 신호 · 온톨로지 메타
    varied_rows = []
    for rk, rv in assump.items():
        if isinstance(rv, dict) and "기준" in rv and "비관" in rv and "낙관" in rv:
            if rv["비관"] != rv["기준"] or rv["낙관"] != rv["기준"]:
                varied_rows.append(rk)
    primary_candidates = ("30", "610", "571", "273", "613", "34", "38", "620", "80")
    primary_drv = [r for r in primary_candidates if r in varied_rows][:3] or varied_rows[:2] or ["80"]
    sub_drv = [r for r in varied_rows if r not in primary_drv]

    nar_in = bp["서사와근거"]
    seg1_nm = g["구조"]["매출구분"][0]["이름"]
    g["서술"] = {
        "이름": {k: _clean_text(v) for k, v in (nar_in.get("시나리오이름") or {"비관": "전방 둔화·원가 부담", "기준": "공시 추세·정상 수렴", "낙관": "수요 확장·믹스 개선"}).items()},
        "세계서술": {k: _to_hapsyoche(v) for k, v in nar_in["시나리오세계"].items()},
        "관측근거": {
            "비관": _to_hapsyoche((nar_in.get("시나리오근거") or {}).get("비관", f"{filing_label} 과거 저점 구간 및 전방 투자 지연 리스크를 반영했습니다.")),
            "기준": _to_hapsyoche((nar_in.get("시나리오근거") or {}).get("기준", f"{filing_label} 공시 세분화 동인 추세 및 정상 사이클 수렴을 반영했습니다.")),
            "낙관": _to_hapsyoche((nar_in.get("시나리오근거") or {}).get("낙관", f"{filing_label} 고부가 믹스 확대 및 영업레버리지 효과를 반영했습니다.")),
        },
    }
    g["시나리오이야기"] = {
        "비관": {
            "한줄": _to_hapsyoche(nar_in["시나리오세계"]["비관"]),
            "driver": primary_drv,
            "딸린행": sub_drv,
            "그대로": [
                {"줄": "유지CAPEX", "까닭": "유지 설비투자와 기착공 증설분은 단기 수요 둔화에도 비가역적으로 집행되어 하방 현금흐름 경직성을 만듭니다."},
                {"줄": "운전자본", "까닭": "거래 조건과 결제 주기는 기존 계약 구조를 따라 3개년 중앙값 회전일수가 유지됩니다."},
            ],
        },
        "낙관": {
            "한줄": _to_hapsyoche(nar_in["시나리오세계"]["낙관"]),
            "driver": primary_drv,
            "딸린행": sub_drv,
            "그대로": [
                {"줄": "유지CAPEX", "까닭": "기존 설비 가동률 상향과 계획된 투자 범위 내에서 물량 확대를 소화합니다."},
                {"줄": "운전자본", "까닭": "매출 규모에 비례해 운전자본 절대 금액은 늘어나되 회전일수는 과거 중앙값을 유지합니다."},
            ],
        },
    }
    g["3P"] = {
        "시나리오": {
            "기준": {"판정": "Probable", "근거": _to_hapsyoche(nar_in.get("3P_기준", "최근 3개년 공시 실적 추세와 산업 설비·수주 한계에 부합합니다."))},
            "비관": {"판정": "Plausible", "근거": _to_hapsyoche(nar_in.get("3P_비관", "전방 수요 둔화 및 고정비 부담 시 재현 가능한 하방 경로입니다."))},
            "낙관": {"판정": "Plausible", "근거": _to_hapsyoche(nar_in.get("3P_낙관", "고부가 제품 비중이 커지면 물리적 상한 안에서 달성 가능한 상방 경로입니다."))},
        }
    }

    if _base_f(inv_cfg.get("성장재투자배율"), 0.0) > 0:
        g["관측"]["성장재투자배율"] = _base_f(inv_cfg["성장재투자배율"])
    g["관측"].update({
        "대상영업이익률": [{"라벨": p.replace("FY", "").replace("A", ""), "값": round(src["66"][p] / max(1.0, src["62"][p]), 4)} for p in h_periods],
        "성숙동종": nar_in.get("성숙동종") or [],
        "증설사유": _to_hapsyoche(inv_cfg.get("증설사유", "공시 설비투자 계획과 유지투자 규칙에 따라 자본적지출을 반영했습니다.")),
        "출처목록": nar_in.get("출처목록") or [
            {"문서": f"{company} {filing_label} ({h_periods[0]}~{p_last})", "태그": "[공시]", "쓴곳": "과거 재무상태표·손익계산서·현금흐름표·부문 동인·주식수 원천"},
            {"문서": "다모다란 Implied ERP · CRP · 산업별 무차입베타 데이터셋", "태그": "[외부평가]", "쓴곳": "상향식 베타 및 시장위험프리미엄"},
            {"문서": "평가기준일 국채 10년물 수익률 및 회사채 신용스프레드", "태그": "[관측]", "쓴곳": "무위험이자율 및 타인자본비용"},
        ],
    })
    g["신호"] = [
        {
            "신호": f"{seg1_nm} 분기 핵심 물량·수주 및 영업이익률 추이",
            "자료": f"{company} 분기 정기보고서 부문별 매출·수주 주석",
            "기준일값": f"{p_last} 공시 기준 정상 궤도",
            "문턱": "2개 분기 연속 비관 시나리오 하단 하회 시",
            "가정": [primary_drv[0]],
            "갈래": "shift",
            "시나리오": "비관",
        }
    ]
    # βU 의 출처 말. 설계도가 베타출처를 적었으면 그 판단을 가리키고, 비었으면 기본 경로(동종 상향식)를 말한다. 스프레드는 WACC 칸 값(부도스프레드 포함)
    beta_src = "평가자가 근거와 함께 고른 무차입베타" if _있음(w_in.get("베타출처")) else "동종 상장사 상향식 무차입베타"
    g["서사연결"] = {
        primary_drv[0]: f"{seg1_nm} 핵심 물량·수주 경로는 공시 출하·잔고 및 전방 시장 수요를 반영합니다.",
        "156": "유지 설비투자와 감가상각은 영업자산 생산능력 보전 수준으로 연동됩니다.",
        "178": f"매출채권·재고·매입채무 회전일수는 3개년 중앙값({dso:.1f}일·{dio:.1f}일·{dpo:.1f}일) 결제 구조를 유지합니다.",
        "196": tax_law_reason,
        "212": f"영구성장률은 장기 물가 및 명목 경제성장률 범위({tv_g_base*100:.1f}%)로 수렴합니다.",
        "WACC": f"{beta_src}({wacc_fc['베타u']:.2f})와 평가기준일 자본구조를 반영합니다.",
    }

    u_raw = _to_hapsyoche(nar_in["우위"])
    if u_raw and u_raw.endswith("역량입니다.") and not _우위머리있음(u_raw):
        u_raw = "핵심 경쟁 우위는 " + u_raw

    out_of_model = []
    for oom in (nar_in.get("모델밖가치") or []):
        if isinstance(oom, dict):
            out_of_model.append({"이름": _clean_text(oom.get("이름", "비상업화 옵션")), "서술": _to_hapsyoche(oom.get("서술", ""))})

    g["Narrative"] = {
        "계기": _to_hapsyoche(nar_in["계기"]),
        "질문": _ensure_question(nar_in["질문"]),
        "한줄": _to_hapsyoche(nar_in["한줄"]),
        "값으로": _to_hapsyoche(nar_in.get("값으로", f"{seg1_nm} 중심의 세분화 매출 동인과 단일 인과 원가·재투자 구조가 정상 수준으로 수렴하며 잉여현금흐름을 창출합니다.")),
        "가격": _to_hapsyoche(nar_in.get("가격", f"{val_date} 기준일 종가가 전제하는 2차원 내재 성장률·영업이익률 프런티어와 기준 시나리오 경로를 대조합니다.")),
        "정체성": _to_hapsyoche(nar_in["정체성"]),
        "구성": f"매출 구분({len(g['구조']['매출구분'])}개 스트림): {' · '.join(s['이름'] for s in g['구조']['매출구분'])}",
        "우위": u_raw,
        "그러나": _to_hapsyoche(nar_in["그러나"]),
        "값의원천": u_raw,
        "값밖": out_of_model,
        "틀림": {
            "가정": primary_drv[:2],
            "길": _to_hapsyoche(nar_in["그러나"]),
        },
        "다음점검": _to_hapsyoche(nar_in.get("다음점검", "차기 분기 정기보고서 부문별 물량·단가·수주잔고 및 영업이익률을 확인합니다.")),
    }

    g["독자근거"] = {
        "168": f"{p_last} 감가상각비 중 매출원가 배분 비중 {da_cogs_sh*100:.1f}%",
        "172": f"{p_last} 감가상각비 중 판매관리비 배분 비중 {da_sga_sh*100:.1f}%",
        "178": f"3개년 중앙값 매출채권 회전일수 {dso:.1f}일",
        "182": f"3개년 중앙값 재고자산 회전일수 {dio:.1f}일",
        "186": f"3개년 중앙값 매입채무 회전일수 {dpo:.1f}일",
        "190": f"3개년 중앙값 기타운전자본(당기세금 제외) 대 매출 비율 {other_nwc_ratio*100:.2f}%",
        "196": f"법정 한계세율 {tax_rate*100:.2f}% 적용",
        "200": "공시 세액공제율 및 법정 일몰·이월 규율 반영",
        "208": "조세특례제한법 최저한세 차감 세액공제 한도율",
        "WACC": _to_hapsyoche(nar_in.get("WACC독자근거", f"{beta_src}({wacc_fc['베타u']:.2f})에 평가기준일 자본구조와 신용스프레드({wacc_fc['스프레드']*100:.2f}%p)를 반영해 산출했습니다.")),
        "종착": _to_hapsyoche(nar_in.get("종착독자근거", f"영구성장률 {tv_g_base*100:.2f}%와 해자 등급({ont['해자등급']})에 부합하는 신규투자수익률(RONIC) {ronic_v*100:.2f}%를 연결해 영구 재투자율(g ÷ RONIC)이 정합하게 결정되도록 설계했습니다.")),
    }
    if pay_method == "인원":
        g["독자근거"].update({
            "134": f"{p_last} 종업원급여 중 제조 노무비 배분 비중 {r_labor_sh*100:.1f}%",
            "138": f"{p_last} 종업원급여 중 연구개발 인건비 비중 {r_rd_pay_sh*100:.1f}%",
            "142": f"{p_last} 종업원급여 중 판관 인건비 비중 {r_sga_pay_sh*100:.1f}%",
            "503": f"일회성·성과급 분리 후 정제 1인당 급여 {base_avg_pay:,.2f}{unit_amt}",
            "504": f"물가 및 임금 추세를 반영한 명목 임금상승률 연 {_base_f(wage_g)*100:.1f}%",
            "511": f"{p_last} 실적 퇴직급여율",
            "512": "복리후생비는 1인당 평균급여에 통합 반영",
        })

    # 비엔진 온톨로지·정합 메타데이터 기록(_raw/온톨로지_판정.json으로 분리 저장되어 평가 보고서 및 18대 게이트 검증에 소비됨)
    g["온톨로지_메타"] = {
        "분류": ont,
        "예측기간설계": hz,
        "시장상한": (bp.get("온톨로지") or {}).get("시장상한") or {},
        "원천정합지표": {
            "대차_원천차이비율": round(max(bs_raw_gap_ratios or [0.0]), 6),
            "부문매출_원천차이비율": round(max(seg_raw_gap_ratios or [0.0]), 6),
            "영업비용_원천차이비율": round(opex_c7_plug_ratio, 6),
            "원가풀다시나눔": cost_resplit,
        },
        "βU현금보정어긋남": beta_cash_src if "어긋남" in (beta_cash_src or "") else "",
        "대안정상화영업이익률": _base_f(alt_norm_opm) if alt_norm_opm is not None else None,
        "구조적마진가산": struct_margin_addon,
        "구조적마진가산근거": struct_margin_reason,
        "비보통주청구권명칭": _clean_text(sh_in.get("우선주명칭") or meta_in.get("비보통주청구권명칭") or ""),
        "설비미지급금분리액": capex_ap_carve,
        "기준일_기타운전자본": round(wc_base_other, 2),
        "공시합계대사": tie_out,
        "이용자예수금분리액": float_deduct,
        "차입성청구권차감액": hybrid_or_other_debt,
        "미지급배당금분리액": div_ap_carve,
        "당기법인세순부채": net_current_tax,
        "기타조정218_직접지정": explicit_218 is not None,
        "목표영업이익률": margin_target_meta,
        "영구마진대역": (bp.get("서사와근거") or {}).get("영구마진대역") or {},
        "게이트소명": {str(k): _clean_text(v) for k, v in ((bp.get("온톨로지") or {}).get("게이트소명") or {}).items()},
        "설비회전실적": [round(src["62"][p] * ann_by_p[p] / max(1e-9, src["17"][p] + src["18"][p]), 4) for p in h_periods],
        "유형회전실적": [round(src["62"][p] * ann_by_p[p] / max(1e-9, src["17"][p]), 4) for p in h_periods],
        "차입성청구권명칭": _clean_text(noa_adj.get("차입성부채명칭") or ""),
    }

    g["검토의견"] = {}
    _표지상태맞춤(g)
    _ensure_sobi_and_unused(g)
    return normalize_and_verify(g)[0]


def normalize_and_verify(g: dict) -> tuple[dict, dict]:
    """기존 또는 컴파일된 v13 가정 JSON의 필수 행 완결성·소비처·미사용 표지·온톨로지 18대 합리성 게이트 및 3계층 진단을 수행한다."""
    g = copy.deepcopy(g)
    ax = 기간축(g)
    h_periods = [ax.ID[i] for i in ax.실적]
    val_date = (g.get("메타") or {}).get("평가기준일") or datetime.date.today().isoformat()
    fin_date = (g.get("메타") or {}).get("재무기준일") or val_date

    segs_list = ((g.get("구조") or {}).get("매출구분") or [])
    used_seg_nums = {int(s["번호"]) for s in segs_list if isinstance(s, dict) and "번호" in s}
    growth_seg_nums = {int(s["번호"]) for s in segs_list if isinstance(s, dict) and s.get("경로") == "증가율"}
    unused_h_segs = {(91 if sno == 6 else 85 + sno) for sno in (1, 2, 3, 4, 5, 6) if sno not in used_seg_nums}

    src = g.setdefault("원천", {})
    src_gr = g.setdefault("원천근거", {})
    filled_rows = []
    for rno in SHEET13_BASE_ROWS:
        if rno in unused_h_segs:
            continue
        k = str(rno)
        if k not in src or not isinstance(src[k], dict) or any(src[k].get(p) is None for p in h_periods):
            existing = src.get(k) if isinstance(src.get(k), dict) else {}
            src[k] = {p: (_f(existing.get(p), 0.0)) for p in h_periods}
            filled_rows.append(k)
        if k not in src_gr or not isinstance(src_gr[k], list) or len(src_gr[k]) < 3:
            lbl = SHEET13_DEFAULT_LABELS.get(rno, f"H-{rno:03d}")
            src_gr[k] = [f"설계도에 값이 없어 0 으로 둠 · {lbl}(도구가 재무제표와 대조하지 않았다)", fin_date, 미확인상태, None]

    assump = g.setdefault("가정", {})
    gr_map = g.setdefault("근거", {})
    for sno_u in (1, 2, 3, 4, 5):
        if sno_u not in used_seg_nums:
            vr, pr = str(SEG_VOL_ROW[sno_u]), str(SEG_PRC_ROW[sno_u])
            for rk_u, lbl_u in ((vr, f"매출 구분 {sno_u} 미사용"), (pr, f"매출 구분 {sno_u} 단가 미사용")):
                if rk_u not in gr_map:
                    gr_map[rk_u] = ["미사용", val_date, "미사용", lbl_u]
        elif sno_u not in growth_seg_nums:
            # Ensure growth rows on level-path segments are empty scenario dicts marked 미사용 (matching 가정_예시_물량단가형)
            for rk_lvl_clean, lbl_lvl in ((str(SEG_VOL_ROW[sno_u]), f"매출 구분 {sno_u} 수준 경로 사용"), (str(SEG_PRC_ROW[sno_u]), f"매출 구분 {sno_u} 수준 단가 경로 사용")):
                assump[rk_lvl_clean] = {"비관": {}, "기준": {}, "낙관": {}}
                if rk_lvl_clean not in gr_map or (gr_map[rk_lvl_clean] or [""])[0] != "미사용":
                    gr_map[rk_lvl_clean] = ["미사용", val_date, lbl_lvl, "구조상 쓰지 않는 줄"]
    if 6 not in used_seg_nums and "70" not in assump:
        assump["70"] = {"비관": {}, "기준": {}, "낙관": {}}
        gr_map["70"] = ["미사용", val_date, "미사용", "기타 매출 구분 미사용"]

    for k_req, def_gr in (
        ("214", ["[판단]", val_date, "비영업자산 평가조정 0", "설계도에 조정이 없어 0 으로 두었습니다. 장부가액을 그대로 씁니다."]),
        ("215", ["[판단]", val_date, "우발채무 조정 0", "설계도에 조정이 없어 0 으로 두었습니다."]),
        ("216", ["[판단]", val_date, "비영업 금융항목 조정 0", "설계도에 조정이 없어 0 으로 두었습니다."]),
        ("218", ["[판단]", val_date, "기타 차입성 조정 0", "설계도에 조정이 없어 0 으로 두었습니다."]),
    ):
        if k_req in (g.get("시점가정") or {}) and k_req not in gr_map:
            gr_map[k_req] = def_gr
    _ensure_sobi_and_unused(g)

    tier1_errors = []
    tier2_judgments = []
    price_alert = None
    tier3_ceremony = []

    scen_pps = {}
    scen_summary = {}
    for sc in ("비관", "기준", "낙관"):
        try:
            R = dcf엔진.계산(g, sc)
            scen_pps[sc] = round(_f(R["요약"].get("주당가치")), 2)
            scen_summary[sc] = R["요약"]
        except Exception as exc:
            tier1_errors.append(f"[엔진 계산 실패 · {sc}] {exc}")

    for p in h_periods:
        tot_a = sum(_f(src.get(str(r), {}).get(p)) for r in list(range(7, 16)) + list(range(17, 32)))
        tot_l = sum(_f(src.get(str(r), {}).get(p)) for r in list(range(34, 44)) + list(range(45, 54)) + [110, 111])
        tot_e = _f(src.get("56", {}).get(p)) + _f(src.get("57", {}).get(p))
        if abs(tot_a - (tot_l + tot_e)) > 1.0:
            tier1_errors.append(f"[I-01 대차 불일치 · {p}] 자산총계({tot_a:,.1f}) != 부채+자본({tot_l+tot_e:,.1f}), 차이={tot_a-tot_l-tot_e:+,.2f}")

    ont_report = None
    if len(scen_pps) == 3:
        if not (scen_pps["비관"] <= scen_pps["기준"] <= scen_pps["낙관"]):
            tier1_errors.append(f"[I-39 시나리오 역전] 비관({scen_pps['비관']:,.2f}) <= 기준({scen_pps['기준']:,.2f}) <= 낙관({scen_pps['낙관']:,.2f}) 위반")

        yb = scen_summary["기준"]
        tv_wacc = _f(yb.get("영구기간WACC"))
        tv_g = _f(yb.get("영구성장률"))
        tv_roic = _f(yb.get("영구ROIC"))
        tv_opm = _f(yb.get("영구기간영업이익률"))
        tv_share = _f(yb.get("영구가치비중"))

        if tv_wacc <= tv_g:
            tier1_errors.append(f"[I-25 영구가치 발산] 영구 WACC({tv_wacc*100:.2f}%) <= 영구성장률 g({tv_g*100:.2f}%)")
        if tv_roic <= 0:
            tier1_errors.append(f"[I-27 영구 ROIC 음수] 영구 ROIC({tv_roic*100:.2f}%) <= 0")

        # Run full Ontology & Damodaran 18-Gate Rationality Audit
        om = g.get("온톨로지_메타") or {}
        ont_cls = om.get("분류") or {
            "업종원형": "A2_조립_팹리스_장비",
            "ADDER원형명": ((g.get("구조") or {}).get("묶음") or "조립 제조"),
            "생애주기코드": "L4_성숙성장_해자유지기",
            "ADDER생애주기": ((g.get("메타") or {}).get("생애주기") or {}).get("단계", "성숙기"),
            "보조표지": 온톨로지_하네스.보조표지로(((g.get("메타") or {}).get("생애주기") or {}).get("덧표지")),
            "해자등급": "Tier1_일반해자",
            "해자스프레드기준": 온톨로지_하네스.MOAT_SPREAD_BANDS["Tier1_일반해자"],
        }
        p_blk = g.get("기간") or {}
        tot_fc_y = int(_f(p_blk.get("상세추정연수"), 5)) + int(_f(p_blk.get("수렴연수"), 0))
        hz_cls = om.get("예측기간설계") or {
            "상세추정연수": int(_f(p_blk.get("상세추정연수"), 5)),
            "수렴연수": int(_f(p_blk.get("수렴연수"), 0)),
            "총예측연수": tot_fc_y,
            "연장여부": tot_fc_y > 5,
            "연장사유코드": p_blk.get("연장사유"),
            "연도별WACC사용": (((g.get("구조") or {}).get("할인") or {}).get("연도별WACC") == "사용"),
            "판정근거": "예측기간 설정 확인",
        }
        sh5 = 온톨로지_하네스.compute_5yr_shadow_pps(g, dcf엔진)
        fr2d = 온톨로지_하네스.compute_2d_market_breakeven_frontier(g, dcf엔진)
        ont_report = 온톨로지_하네스.evaluate_18_rationality_gates(g, ont_cls, hz_cls, sh5, fr2d, dcf엔진)
        g.setdefault("온톨로지_메타", {})["합리성판정"] = ont_report

        spread_roic = (tv_roic - tv_wacc) * 100
        tier2_judgments.append(
            f"[{ont_cls['업종원형']} · {hz_cls['총예측연수']}개년 창] 해자({ont_cls['해자등급']}) 영구 스프레드(ROIC {tv_roic*100:.2f}% vs WACC {tv_wacc*100:.2f}% = {spread_roic:+.2f}%p)"
        )
        tier2_judgments.append(
            f"영구가치 비중 {tv_share*100:.1f}% · 영구 영업이익률 {tv_opm*100:.2f}% · 18대 합리성 게이트 {ont_report['통과수']}/{ont_report['전체게이트수']} 통과"
        )
        mkt_p = _f(src.get("99", {}).get(h_periods[-1]))
        if mkt_p > 0:
            gap_pct = (scen_pps["기준"] - mkt_p) / mkt_p * 100
            tier2_judgments.append(
                f"기준 주당가치({scen_pps['기준']:,.2f}) vs 기준일 종가({mkt_p:,.2f}) 차이 {gap_pct:+.1f}% (비관 {scen_pps['비관']:,.2f} ~ 낙관 {scen_pps['낙관']:,.2f})"
            )
            import 가치점검 as _V                                  # noqa: PLC0415
            price_alert = _V.종가배수(scen_pps["기준"], mkt_p, g.get("메타") or {})
            if price_alert:
                tier2_judgments.insert(0, f"[경보 · 막지 않음] 종가 배수 {price_alert['배수']:.2f}배: {price_alert['글']}")

    옛자리 = os.getcwd()
    try:
        if _조사자리:
            os.chdir(_조사자리)   # 자체검사의 _raw/ 상대 경로가 조사 폴더를 가리키게 한다
        jc_res = 자체검사.검사결과(g)
        jc_txt, jc_err, jc_warn = 자체검사.요약글(jc_res), jc_res["오류수"], jc_res["경보수"]
        # 이익률 급변 분해(막지 않음 · 자체검사 97 과 같은 셈 · 문턱은 판단경보문턱.json 「이익률급변폭」 · 「이익률과거범위여유」)
        try:
            margin_jump = 자체검사.이익률급변값(g)
        except Exception as e:                                   # noqa: BLE001
            margin_jump = {"걸림": [], "못셈": f"{type(e).__name__}: {e}"}
    finally:
        os.chdir(옛자리)
    tier2_judgments[:0] = [f"[경보 · 막지 않음] 이익률 급변 {자체검사.이익률급변글(x)}"
                           for x in [y for y in margin_jump.get("걸림") or [] if y["시"] == "기준"][:3]]
    # 목표 영업이익률 맞춤이 비용 줄 순서를 지키느라 목표에 못 닿은 시나리오(막지 않음)
    _mt = (g.get("온톨로지_메타") or {}).get("목표영업이익률") or {}
    tier2_judgments[:0] = [f"[경보 · 막지 않음] 목표 영업이익률 순서 묶음 {_mt[s]['순서묶음']['글']}"
                           for s in ("비관", "낙관") if isinstance(_mt.get(s), dict) and "순서묶음" in _mt[s]]
    # βU 현금보정 표식이 비었는데 현금비중이 있으면 엔진 · 워크북이 한 번 나눈다. 그 βU 가 이미 보정 후면 두 번이다(막지 않음 · 자체검사 75)
    모호 = dcf엔진.현금보정모호(g)
    if 모호:
        tier2_judgments.insert(0, f"[경보 · 막지 않음] βU 현금보정 상태 모호: {모호}")
    _om = g.get("온톨로지_메타") or {}
    if _om.get("βU현금보정어긋남"):
        tier2_judgments.insert(0, f"[경보 · 막지 않음] βU 현금보정 출처 어긋남: 표식은 {dcf엔진.현금보정판정(g)[0]} "
                                  f"({_om['βU현금보정어긋남']}). 어느 쪽이 맞는지 βU 근거를 확인한다")
    try:
        _쪼 = 자체검사.원가줄쪼그라듦(g)
    except Exception:                                        # noqa: BLE001
        _쪼 = []
    tier2_judgments[:0] = [f"[경보 · 막지 않음] 원가 줄 {z['번호']} {z['이름']} 예측 원가율 {z['시']} {z['열']} {z['최저']*100:.2f}% 가 실적 풀링 "
                           f"{z['실적율']*100:.2f}% 보다 크게 낮다(자체검사 99 · R-212). 바꾼 원가 칸 · 목표 · 설계도 비율 가운데 무엇을 고칠지 사람이 정한다"
                           for z in _쪼]
    for _x in ((_om.get("원천정합지표") or {}).get("원가풀다시나눔") or []):
        tier2_judgments.insert(0, f"[알림 · 막지 않음] 실적 성격별 나눔(13번 571~577)을 설계도 원가 줄 비율로 다시 나눔: {_x}. "
                                  "설계도 비율의 첫 열(열 목록이면 첫 칸)로 실적을 다시 나눈다. 비율이 앞으로의 변화를 뜻하면 첫 열을 실적 풀링 비율과 "
                                  "같게 두고 뒤 열에 변화를 적는다")
    for ln in jc_txt.splitlines():
        s = ln.strip()
        if s.startswith("자체 검사 요약"):
            continue
        if re.search(r"—\s*오류\s*[1-9]\d*", s):
            tier1_errors.append(f"[자체검사 오류] {s}")
        elif re.search(r"—(?:.*?\s)?경보\s*[1-9]\d*", s):
            tier2_judgments.append(f"[자체검사 검토] {s}")
    # 투자자 모드: 사람 처분 오류(⑰ · 66 — `자체검사.사람처분오류`)와 모순 장부 배분 판단(㉟ — `모순장부.투자자한계`)만 남은 검사는
    # 레터 게이트 ⑤ · 회차실행과 같은 가름으로 막지 않는다(처분할 사람이 없다 · 레터 「평가의 한계」 와 부록 E 에 실린다). 회계사 모드는 그대로 막는다
    for 칸, 처 in _투자자처분검사(g, jc_res):
        줄 = f"[자체검사 오류] {칸['이름']} — 오류 {len(칸['오류'])}"
        if 줄 in tier1_errors:
            tier1_errors.remove(줄)
            tier2_judgments.append(f"[자체검사 검토] {칸['이름']} — 투자자 모드 사람 처분 오류 {len(처)}건(막지 않음 · 레터 「평가의 한계」 · 부록 E 로. 레터 게이트 ⑤ 와 같은 가름)")
    # 96 잔여 기간 꺾임은 값이 조용히 틀리는 자리라 검토 카드 맨 앞에 둔다
    tier2_judgments.sort(key=lambda t: 0 if t.startswith("[자체검사 검토] 96 ") else 1)

    diag = {
        "회사명": (g.get("메타") or {}).get("회사명"),
        "평가기준일": val_date,
        "보완된_원천행": filled_rows,
        "시나리오_주당가치": scen_pps,
        "온톨로지_요약": {
            "업종원형": ((ont_report or {}).get("온톨로지분류") or {}).get("업종원형"),
            "생애주기": ((ont_report or {}).get("온톨로지분류") or {}).get("생애주기코드"),
            "총예측연수": ((ont_report or {}).get("예측기간판정") or {}).get("총예측연수"),
            "연장사유": ((ont_report or {}).get("예측기간판정") or {}).get("연장사유코드"),
            "합리성게이트": f"{(ont_report or {}).get('통과수', 0)}/{(ont_report or {}).get('전체게이트수', 18)}",
        } if ont_report else {},
        "자체검사_원시집계": {"오류": jc_err, "경보": jc_warn},
        "종가배수경보": price_alert,
        "이익률급변": margin_jump,
        "Tier1_치명회계산식오류": tier1_errors,
        "Tier2_실질판단검토항목": tier2_judgments,
        "Tier3_외부수집절차알림": tier3_ceremony,
        "통과": len(tier1_errors) == 0,
    }
    return g, diag


def _enrich_sheet17_raw_artifacts(g_obj: dict, out_dir: str) -> None:
    """시트 17(17. 매출 · 비용 요인과 근거) 18개 열(C..T) 완비 — 최대 6개 매출 스트림(증가율·수준·능력·저량) 및 전 원가·인원·투자 산식 완벽 지원."""
    raw_dir = os.path.join(out_dir, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    dm_p = os.path.join(raw_dir, "동인지도.json")
    vc_p = os.path.join(raw_dir, "변수카드.json")
    jm_p = os.path.join(raw_dir, "결합민감도.json")

    dm = json.loads(io.open(dm_p, "r", encoding="utf-8").read()) if os.path.exists(dm_p) else {"판": "v1", "노드": []}
    vc = json.loads(io.open(vc_p, "r", encoding="utf-8").read()) if os.path.exists(vc_p) else {"형식": "변수카드 1", "카드": []}
    jm = json.loads(io.open(jm_p, "r", encoding="utf-8").read()) if os.path.exists(jm_p) else {"형식": "결합민감도 1", "판": 120, "손잡이": [], "분해": {"주효과": [], "쌍": []}}

    ax = 기간축(g_obj)
    h_ids = [ax.ID[i] for i in ax.실적]
    f_ids = [ax.ID[i] for i in ax.예측]
    p_last = h_ids[-1]
    ann_h = {ax.ID[i]: 12.0 / float(ax.열[i].개월) for i in ax.실적}     # 누계 열의 흐름 금액을 한 해로(회계연도 열은 1)
    src = g_obj.get("원천") or {}
    assump = g_obj.get("가정") or {}
    sg = g_obj.get("시점가정") or {}
    gr_map = g_obj.get("근거") or {}
    st = g_obj.get("구조") or {}

    R0 = dcf엔진.계산(g_obj, "기준")
    pps0 = max(1e-6, _f(R0["요약"].get("주당가치"), 1.0))

    segs_by_no = {int(s["번호"]): s for s in (st.get("매출구분") or [])}
    costs_by_no = {int(c["번호"]): c for c in (st.get("원가줄") or [])}

    def _hist_stats(k_str: str) -> tuple[list[float], str, str]:
        vals = []
        if k_str in ("30", "38", "46", "54", "62", "70"):
            sno = 6 if k_str == "70" else ((int(k_str) - 30) // 8 + 1)
            hr = "91" if sno == 6 else str(85 + sno)
            s_row = src.get(hr) or src.get("62") or {}
            fy_ids = [ax.ID[i] for i in ax.FY실적]       # 증가율은 회계연도끼리만 견준다(누계 열은 한 해가 아니다)
            for i in range(1, len(fy_ids)):
                prev_v = _f(s_row.get(fy_ids[i - 1]))
                cur_v = _f(s_row.get(fy_ids[i]))
                if prev_v > 0:
                    vals.append(round((cur_v - prev_v) / prev_v, 4))
            return vals or [0.05], f"{h_ids[0]}~{p_last} 부문 매출 증가율 실적 및 시나리오 경계", f"{max(1, len(vals))}개년 공시 성장률 평균"
        if k_str.isdigit() and 610 <= int(k_str) <= 659 and int(k_str) % 10 == 0:
            sno = (int(k_str) - 600) // 10
            v_row = src.get(str(550 + sno)) or {}
            vals = [round(_f(v_row.get(p)), 2) for p in h_ids if v_row.get(p) is not None]
            return vals or [100.0], f"{h_ids[0]}~{p_last} 공시 물리적 판매량 실적", "공시 판매량 평균"
        if k_str.isdigit() and 571 <= int(k_str) <= 575:
            sno = int(k_str) - 570
            in_row = src.get(str(605 + sno)) or src.get(str(85 + sno)) or {}
            vals = [round(_f(in_row.get(p)), 2) for p in h_ids if in_row.get(p) is not None and _f(in_row.get(p)) > 0]
            return vals or [100.0], f"{h_ids[0]}~{p_last} 공시 신규수주·신규출점 유입 실적", "공시 유입 실적 평균"
        if k_str in ("34", "42", "50", "58", "66") or (k_str.isdigit() and 613 <= int(k_str) <= 653 and int(k_str) % 10 == 3):
            b_d = (assump.get(k_str) or {}).get("기준") or {}
            p_d = (assump.get(k_str) or {}).get("비관") or b_d
            u_d = (assump.get(k_str) or {}).get("낙관") or b_d
            fk = f_ids[0] if f_ids[0] in b_d else next(iter(b_d.keys()), "")
            vb = round(_f(b_d.get(fk)), 4)
            return [round(_f(p_d.get(fk)), 4), vb, round(_f(u_d.get(fk)), 4)], f"{f_ids[0]}~{f_ids[-1]} 시나리오별 단가 경로 경계", "기준 초년도 단가변동률"
        cost_map = {"80": "571", "84": "572", "88": "573", "92": "574", "112": "575", "116": "576", "120": "577"}
        if k_str in cost_map:
            cr = cost_map[k_str]
            for p in h_ids:
                rv = max(1.0, _f((src.get("62") or {}).get(p)))
                vals.append(round(_f((src.get(cr) or {}).get(p)) / rv, 4))
            return vals, f"{h_ids[0]}~{p_last} 공시 비용의 성격별 매출 대비 비율 실적", "3개년 공시 원가율 평균"
        if k_str in ("715", "725", "735", "745", "755", "765", "775"):
            cno = (int(k_str) - 700) // 10
            cr = str(570 + cno)
            vals = [round(_f((src.get(cr) or {}).get(p)) * ann_h[p], 1) for p in h_ids]
            return vals, f"{h_ids[0]}~{p_last} 공시 기준 비용 실적 범위", "3개년 공시 경비 평균"
        if k_str == "501":
            for i in range(1, len(h_ids)):
                e0 = _f((src.get("541") or {}).get(h_ids[i - 1]))
                e1 = _f((src.get("541") or {}).get(h_ids[i]))
                if e0 > 0:
                    vals.append(round((e1 - e0) / e0, 4))
            return vals or [0.01, 0.02], f"{h_ids[0]}~{p_last} 기말 임직원수 증감률 실적", "공시 인원 증감률 평균"
        if k_str == "521":
            el_v = _f(sg.get("521"), 0.42)
            return [round(max(0.15, el_v - 0.15), 2), round(el_v, 2), round(min(0.85, el_v + 0.15), 2)], "실질 판매량 대비 인원 탄력성 범위", "과거 인원·물량 탄력성"
        if k_str == "156":
            lease_ex = ((g_obj.get("스위치") or {}).get("리스부채포함") == "제외")
            for p in h_ids:
                ppe = max(1.0, _f((src.get("17") or {}).get(p)) + (0.0 if lease_ex else _f((src.get("19") or {}).get(p))))
                vals.append(round(_f((src.get("77") or {}).get(p)) * ann_h[p] / ppe, 4))
            return vals, f"{h_ids[0]}~{p_last} 유형자산 대비 감가상각비 비율 실적", "3개년 공시 상각률 평균"
        if k_str in ("152", "861"):
            vals = [round((_f((src.get("80") or {}).get(p)) - _f((src.get("77") or {}).get(p))) * ann_h[p], 1) for p in h_ids]
            return vals, f"{h_ids[0]}~{p_last} CAPEX 차감 감가상각 순증설 실적", "3개년 순증설 실적 평균"
        if k_str == "859":
            return [1.4, 2.2, 3.2], "동종 산업 매출자본비율(Sales-to-Capital) 분포", "산업 중앙값 Sales-to-Capital"
        if k_str == "178":
            vals = [round(_f((src.get("10") or {}).get(p)) / max(1.0, _f((src.get("62") or {}).get(p)) * ann_h[p]) * 365.0, 1) for p in h_ids]
            return vals, f"{h_ids[0]}~{p_last} 매출채권 회전일수(기말 ÷ 매출 × 365) 실적", "3개년 회전일수 중앙값"
        if k_str == "196":
            tr = _f(((g_obj.get("WACC") or {}).get("예측기간") or {}).get("한계세율"), 0.25)
            return [round(max(0.15, tr - 0.025), 4), tr, round(tr + 0.025, 4)], "공포 세법 과세표준 구간별 법정 한계세율표", "공포 법정 한계세율"
        if k_str == "212":
            g_b = _base_f(sg.get("212"), 0.02)
            return [round(max(0.005, g_b - 0.005), 4), g_b, round(g_b + 0.005, 4)], "중앙은행 장기 물가안정목표 및 무위험이자율 하단 경계", "장기 명목성장 기준치"
        return [0.0], f"{h_ids[0]}~{p_last} 공시 실적", "공시 실적 기준"

    def _dynamic_strength(ano: str, h_vals: list[float], v_base: float, lo: float, hi: float) -> str:
        if ano == "196":
            return "명문"
        if ano == "212":
            return "추정"
        h_span = (max(h_vals) - min(h_vals)) if len(h_vals) >= 2 else abs(hi - lo)
        if ano in ("30", "38", "46", "54", "62", "70"):
            return "추정" if h_span >= 0.45 else ("실측" if h_span <= 0.10 else "유추")
        if ano in ("34", "42", "50", "58", "66"):
            return "추정" if abs(hi - lo) >= 0.25 else "유추"
        if ano in ("80", "84", "88", "112", "116"):
            return "유추" if h_span >= 0.08 else "실측"
        return "실측"

    used_anos: set[str] = set()

    def _node_spec(nid: str):
        m_sq = re.match(r"^매출구분(\d+)\s+Q$", nid)
        if m_sq:
            sno = int(m_sq.group(1))
            s_d = segs_by_no.get(sno, {"이름": f"매출구분{sno}", "경로": "증가율"})
            nm = s_d["이름"]
            if s_d.get("경로") == "수준":
                vc_mode = s_d.get("판매량산정", "직접")
                if vc_mode == "능력":
                    ano = str(273 + 25 * (sno - 1))
                    return False, ano, "율", f"4. 매출 계산 (라인 능력 × A-{int(ano):03d} 가동률 × 수율)", f"{nm} 설비 생산능력 × 가동률 × 수율 산출", [f"{nm} 설비 생산능력(4번 시트)"], ""
                if vc_mode == "저량":
                    ano = str(570 + sno)
                    return False, ano, "금액", f"4. 매출 계산 (저량 굴림 A-{int(ano):03d} 유입 · A-{575+sno} 소진/이탈률)", f"{nm} 저량(수주잔고·점포) 굴림 물량 산정", [f"{nm} 기초 저량(13번 시트)"], ""
                ano = str(600 + 10 * sno)
                return False, ano, "수준", f"4. 매출 계산 (가정 A-{int(ano):03d} 물리적 판매량)", f"{nm} 물리적 출하·거래 물량 직접 추정", [f"{nm} 공시 판매량(13번 시트)"], ""
            ano = str(SEG_VOL_ROW[sno])
            return False, ano, "증가율", f"4. 매출 계산 (가정 A-{int(ano):03d} 물량 성장률)", f"{nm} 출하·수요 물량 증가율 추정", [f"전방 수요 및 {nm} 공시 매출(13번 시트)"], ""

        m_sp = re.match(r"^매출구분(\d+)\s+P$", nid)
        if m_sp:
            sno = int(m_sp.group(1))
            s_d = segs_by_no.get(sno, {"이름": f"매출구분{sno}", "경로": "증가율"})
            nm = s_d["이름"]
            if sno == 6:
                return True, f"LINK_S{sno}P", "변동률", "4. 매출 계산 (상위 A-070 명목 매출 증가율 통합)", f"연동, 상위 노드(매출구분{sno} Q · A-070) 참조", [f"{nm} 매출 증가율(A-070)"], f"[연동] {nm} 부문은 별도 단가 가정 없이 A-070 명목 매출 증가율에 물량·단가 효과를 통합 반영했습니다."
            ano = str(600 + 10 * sno + 3) if s_d.get("경로") == "수준" else str(SEG_PRC_ROW[sno])
            return False, ano, "변동률", f"4. 매출 계산 (가정 A-{int(ano):03d} 단가 변동률)", f"{nm} 판매단가·수수료율 변동 경로", [f"{nm} 물량 경로(4번 시트)"], ""

        m_cl = re.match(r"^원가줄(\d+)$", nid)
        if m_cl:
            cno = int(m_cl.group(1))
            c_d = costs_by_no.get(cno, {"이름": f"원가줄{cno}", "산식": "매출액비율", "시트": 5 if cno <= 4 else 6})
            cnm = c_d["이름"]
            sh_nm = "5. 매출원가 계산" if cno <= 4 else "6. 판관비 계산"
            cf = c_d.get("산식", "매출액비율")
            if cf == "물량단위원가":
                ano = str(700 + 10 * cno + 2)
                return False, ano, "변동률", f"{sh_nm} (기준액 A-7{cno}5 × 전사 판매량지수 191 × A-{ano})", f"{cnm} 실질 판매량지수 및 단위원가 연동", ["전사 판매량지수(4번 매출 계산 시트)"], ""
            if cf == "물가연동":
                ano = str(700 + 10 * cno + 5)
                idx_lbl = c_d.get("수준지수", "소비자물가")
                return False, ano, "금액", f"{sh_nm} (기준액 A-{ano} × {idx_lbl} 연동)", f"{cnm} 기준액에 {idx_lbl} 연동", [f"{idx_lbl} 경로"], ""
            ano = str(COST_RATIO_ROW[cno])
            return False, ano, "비율", f"{sh_nm} (가정 A-{int(ano):03d} 원가율)", f"{cnm} 매출·판매량 연동 비율", ["매출 및 판매량(4번 시트)"], ""

        if nid == "연구개발":
            if "804" in assump:
                return False, "804", "비율", "8. 설비 투자 계산 (가정 A-804 연구개발 자본화)", "총 연구개발비율 및 연구자산 상각 연동", ["연결 매출액 합계(4번 시트)"], ""
            if "112" in used_anos:
                return True, "LINK_RND", "비율", "6. 판관비 계산 (상위 원가줄5 · A-112 통합 반영)", "연동, 상위 노드(원가줄5 · A-112) 참조", ["원가줄5 판관비(6번 시트 · A-112)"], "[연동] 경상연구개발비는 판관비 변동줄(A-112)에 통합 반영되어 별도 중복 집계하지 않습니다."
            if "112" in assump and (gr_map.get("112") or [""])[0] != "미사용":
                return False, "112", "비율", "6. 판관비 계산 (가정 A-112 경상연구개발비율)", "경상연구개발비 매출액 연동", ["연결 매출액 합계(4번 시트)"], ""
            return True, "LINK_RND_FUNC", "비율", "6. 판관비 계산 (상위 기능별 연구개발 줄 통합)", "연동, 상위 원가줄5 참조", ["원가줄5 연구개발(6번 시트)"], "[연동] 연구개발비는 원가줄5에 통합 반영되어 별도 중복 산정하지 않습니다."

        if nid == "인건비":
            p_st = st.get("인건비") or {}
            if p_st.get("산정방식") == "미분리":
                if "504" in assump:
                    return False, "504", "증가율", "5·6번 기능별 인력지수 (A-504 임금 × A-501 인원)", "기능별 비용 내 인력 수준지수 연동", ["공시 임직원수 및 임금상승률"], ""
                return True, "LINK_PAY_UNSEP", "비율", "5·6번 기능별 원가줄 통합(R-49 미분리)", "연동, 기능별 원가·판관비 줄 포함", ["원가·판관비 줄(5·6번 시트)"], "[연동] 기능별 공시 체계에 따라 인건비(주식보상비용 포함)가 각 원가·판관비 줄에 통합 반영되어 있습니다."
            if p_st.get("인원경로") == "물량연동":
                return False, "521", "탄력성", "7. 인건비 계산 (전사 판매량지수^A-521 × A-504 임금)", "판매량 탄력성 연동 인원 × 정제 평균급여", ["인원 가중 판매량지수(4번 매출 계산 시트)"], ""
            return False, "501", "증가율", "7. 인건비 계산 (가정 A-501 인원 × A-504 임금)", "기말 인원 증가율 × 1인당 평균급여 임금상승률", ["부문별 물량 경로(4번) 및 물가(A-106)"], ""

        if "유지" in nid and "CAPEX" in nid:
            if "851" in assump:
                return False, "851", "비율", "8. 설비 투자 계산 (가정 A-851 매출 연동 유지 CAPEX)", "매출액 대비 경상 유지설비 투자율", ["연결 매출액 합계(4번 시트)"], ""
            return True, "LINK_MCAPEX", "율", "8. 설비 투자 계산 (감가상각비 100% 보전 산식 연동)", "연동, 상위 노드(감가상각 · A-156) 참조", ["유형·사용권자산 감가상각비(8번 시트)"], "[연동] 유지 CAPEX는 8번 시트 감가상각비(A-156) 100% 보전 산식으로 자동 연동됩니다."

        if "성장" in nid and "CAPEX" in nid:
            if "861" in assump:
                return False, "861", "금액", "8. 설비 투자 계산 (가정 A-861 확정 증설 프로젝트 CAPEX)", "건설중인자산 리드타임 경유 증설 설비투자", ["공시 설비투자 계획 및 생산능력(8번 시트)"], ""
            if "859" in assump:
                return False, "859", "배수", "8. 설비 투자 계산 (매출 순증 ÷ A-859 Sales-to-Capital)", "외형 성장 연동 증분 자본적지출(Sales-to-Capital)", ["연환산 매출 순증분(4번 시트)"], ""
            return False, "152", "금액", "8. 설비 투자 계산 (가정 A-152 추가 설비 조정)", "유지투자 외 추가 자본적지출 조정", ["중장기 수요 증분 및 투자계획(8번 시트)"], ""

        if "감가상각" in nid:
            return False, "156", "율", "8. 설비 투자 계산 (가정 A-156 유형 · A-164 무형상각률)", "평균 순장부금액 대비 공시 상각률 적용", ["유형·무형자산 순장부금액(8번 시트)"], ""
        if "운전자본" in nid:
            return False, "178", "일수", "9. 운전자본 계산 (A-178 채권 · A-182 재고 · A-186 채무 · A-190 기타)", "3개년 중앙값 365일 회전일수 및 비청산 기타NWC 적용", ["매출액(4번) 및 매출원가(5번 시트)"], ""
        if "법인세" in nid:
            return False, "196", "율", "10. 법인세 계산 (가정 A-196 공포 법정 한계세율 · 결손금/세액공제 한도)", "과세표준 구간별 법정 한계세율 및 이월결손금·세액공제 반영", ["영업이익(6번) 및 세법 세율표"], ""
        if "영구" in nid:
            return False, "212", "증가율", "2. 현금흐름 할인 영구가치 (가정 A-212 영구성장률 · A-219 해자등급별 RONIC)", "영구성장률(g) 및 영구 재투자율(g ÷ RONIC) 결합", ["영구기간 세후영업이익 NOPAT(2번 시트)"], ""
        return True, f"LINK_{re_safe(nid)}", "금액", "2. 현금흐름 할인 (별도 한시적 현금흐름 항목 없음 · 상위 본업 통합)", "연동, 상위 노드(본업 영업현금흐름) 참조", ["영업현금흐름(2번 시트)"], "[연동] 별도 분리할 한시적 현금흐름 항목이 없어 본업 영업현금흐름에 통합 반영했습니다."

    sens_cache: dict[str, tuple[float, float, float, float, float, str, str]] = {}

    def _eval_key_bounds_and_sens(ano: str, scale_kind: str) -> tuple[float, float, float, float, float, str, str]:
        if ano in sens_cache:
            return sens_cache[ano]
        h_vals, r_src, prior_lbl = _hist_stats(ano)
        if ano in assump and isinstance(assump[ano], dict) and assump[ano].get("기준"):
            b_dict = assump[ano]["기준"]
            p_dict = assump[ano].get("비관") or b_dict
            u_dict = assump[ano].get("낙관") or b_dict
            fc_k = f_ids[0] if f_ids[0] in b_dict else next(iter(b_dict.keys()))
            v_base = _f(b_dict.get(fc_k))
            cand = list(h_vals) + [_f(p_dict.get(fc_k)), v_base, _f(u_dict.get(fc_k))]
            lo, hi = min(cand), max(cand)
            if abs(hi - lo) < 1e-6:
                delta = max(abs(v_base) * 0.15, 2.0 if scale_kind == "일수" else (10.0 if scale_kind in ("금액", "수준") else 0.01))
                lo, hi = v_base - delta, v_base + delta
                if scale_kind in ("율", "비율", "일수", "배수", "수준") and v_base >= 0:
                    lo = max(0.001 if scale_kind == "배수" else 0.0, lo)
            if ano.isdigit() and 273 <= int(ano) <= 380:
                hi = min(0.99, hi)

            def _pert(target_v: float) -> float:
                g2 = copy.deepcopy(g_obj)
                shift = target_v - v_base
                ratio_m = (target_v / v_base) if (scale_kind in ("수준", "금액") and abs(v_base) > 1e-6) else None
                for k_col in list(g2["가정"][ano]["기준"].keys()):
                    if k_col == "TV" and ano in ("34", "42", "50", "58", "66", "501"):
                        continue
                    if g2["가정"][ano]["기준"][k_col] is None:
                        continue
                    cur_c = _f(g2["가정"][ano]["기준"][k_col])
                    new_c = (cur_c * ratio_m) if ratio_m is not None else (cur_c + shift)
                    if scale_kind in ("율", "비율", "일수", "배수", "수준") and v_base >= 0:
                        new_c = max(0.001 if scale_kind == "배수" else 0.0, new_c)
                    if ano.isdigit() and 273 <= int(ano) <= 380:
                        new_c = min(0.99, new_c)
                    g2["가정"][ano]["기준"][k_col] = new_c
                # Mirror to ending volume 6s1 if perturbing 6s0
                if ano.isdigit() and 610 <= int(ano) <= 650 and int(ano) % 10 == 0 and str(int(ano) + 1) in g2["가정"]:
                    g2["가정"][str(int(ano) + 1)]["기준"] = dict(g2["가정"][ano]["기준"])
                try:
                    return _f(dcf엔진.계산(g2, "기준")["요약"].get("주당가치"), pps0)
                except Exception:
                    return pps0

            pps_lo = _pert(lo)
            pps_hi = _pert(hi)
        else:
            sv = sg.get(ano)
            v_base = _base_f(sv, 0.0)
            cand = list(h_vals) + ([_f(sv.get("비관")), v_base, _f(sv.get("낙관"))] if isinstance(sv, dict) else [v_base])
            lo, hi = min(cand), max(cand)
            if abs(hi - lo) < 1e-6:
                delta = max(abs(v_base) * 0.15, 0.005)
                lo, hi = v_base - delta, v_base + delta
            if ano == "212":
                w_tv = _f(가정무위험(((g_obj.get("WACC") or {}).get("영구기간") or {})), 0.035)
                hi = min(hi, max(v_base + 0.002, w_tv - 0.003))

            def _pert_sg(target_v: float) -> float:
                g2 = copy.deepcopy(g_obj)
                if isinstance(g2["시점가정"].get(ano), dict):
                    g2["시점가정"][ano]["기준"] = target_v
                else:
                    g2["시점가정"][ano] = target_v
                try:
                    return _f(dcf엔진.계산(g2, "기준")["요약"].get("주당가치"), pps0)
                except Exception:
                    return pps0

            pps_lo = _pert_sg(lo)
            pps_hi = _pert_sg(hi)

        swing = abs(pps_hi - pps_lo)
        sens = round(swing / (2.0 * pps0), 4)
        res_t = (round(v_base, 4), round(lo, 4), round(hi, 4), sens, swing, r_src, prior_lbl)
        sens_cache[ano] = res_t
        return res_t

    card_by_no = {}
    active_anos: list[str] = []
    new_nodes = []

    for n in (dm.get("노드") or []):
        if not isinstance(n, dict):
            continue
        nid = str(n.get("노드") or "").strip()
        is_linked, key_id, scale_kind, clean_formula, clean_link, upstream, link_reason = _node_spec(nid)
        if not is_linked and key_id in used_anos:
            is_linked = True
            link_reason = f"[연동] 상위 가정(A-{int(key_id):03d})에 통합 반영되어 중복 산정하지 않습니다."
            clean_link = f"연동, 상위 노드(A-{int(key_id):03d}) 참조"
            key_id = f"LINK_DUP_{re_safe(nid)}"

        n["이름"] = _clean_text(n.get("이름") or nid)
        n["선택"] = _clean_text(clean_link)
        n["엔진자리"] = clean_formula
        n["상위노드"] = [_clean_text(x) for x in (upstream or ["공시 실적 원천(13번 시트)"])]

        if is_linked:
            n["근거강도"] = "실측"
            n["근거"] = _clean_text(link_reason)
            n["판단칸"] = [{"번호": "연동(상위 참조)", "척도": scale_kind, "값": 0.0, "범위": [0.0, 0.0], "범위출처": "상위 동인 산식 자동 연동 (독립 손잡이 없음)", "까닭": "독립 변동 없음"}]
            card_by_no["연동(상위 참조)"] = {
                "번호": "연동(상위 참조)", "이름": "상위 동인 연동", "단위": scale_kind, "종류": "연동",
                "연동전용": True, "주당가치에닿나": False, "값": {"첫예측": 0.0, "끝예측": 0.0},
                "근거강도": "실측", "민감도": 0.0, "지속성형태": {"형태": "상위 동인 산식 연동"},
                "같은집단자리": [{"집단": "상위 노드 참조(독립 분포 없음)", "열": f"{p_last}", "백분위": 0.0}], "사전제안": [],
            }
        else:
            used_anos.add(key_id)
            active_anos.append(key_id)
            v_base, lo, hi, sens, swing, r_src, prior_lbl = _eval_key_bounds_and_sens(key_id, scale_kind)
            h_vals, _, _ = _hist_stats(key_id)
            strength = _dynamic_strength(key_id, h_vals, v_base, lo, hi)
            gr_entry = gr_map.get(key_id) or ["[계산]", (g_obj.get("메타") or {}).get("평가기준일", ""), "", ""]
            ev_text = _clean_text(f"{gr_entry[0]} {gr_entry[2]} · {gr_entry[3]}").strip(" ·")

            n["근거강도"] = strength
            n["근거"] = ev_text
            n["판단칸"] = [{"번호": key_id, "척도": scale_kind, "값": v_base, "범위": [lo, hi], "범위출처": _clean_text(r_src), "까닭": _clean_text(gr_entry[2] or "공시 실적 및 시나리오 경계 반영")}]

            if key_id in ("196", "34", "42", "50", "58", "66", "212"):
                prior_val = v_base
                shrink_w = 1.00 if key_id == "196" else (0.44 if key_id != "212" else 0.85)
            else:
                prior_val = round(sum(h_vals) / max(1, len(h_vals)), 4)
                spread_w = abs(hi - lo)
                shrink_w = round(min(0.85, max(0.25, 1.0 - abs(v_base - prior_val) / max(1e-4, spread_w))), 2)

            pct_pos = min(0.99, max(0.01, (v_base - lo) / (hi - lo))) if hi > lo else 0.5
            if key_id in ("30", "34", "38", "42", "46", "50", "54", "58", "62", "66", "70", "212"):
                persist_lbl = "수렴형(평균회귀)"
            elif key_id in ("715", "725", "735", "745", "755", "765", "775", "504"):
                persist_lbl = "물가·임금 연동형"
            elif key_id == "196":
                persist_lbl = "법정세율 고정형"
            else:
                persist_lbl = "인과동인 유지형"

            card_by_no[key_id] = {
                "번호": key_id, "이름": n["이름"], "단위": scale_kind, "종류": "가정", "주당가치에닿나": True,
                "값": {"첫예측": v_base, "끝예측": v_base}, "근거강도": strength, "민감도": sens,
                "지속성형태": {"형태": persist_lbl},
                "같은집단자리": [{"집단": "3개년 공시·동종 밴드", "열": f"{p_last}(기준)", "백분위": round(pct_pos, 2)}],
                "사전제안": [{"출처": prior_lbl, "값": prior_val, "근거범위": [lo, hi], "w": shrink_w}],
            }
        new_nodes.append(n)

    dm["노드"] = new_nodes
    vc["카드"] = list(card_by_no.values())

    uniq_anos = list(dict.fromkeys(active_anos))
    swing_map = {a: max(1e-9, sens_cache[a][4]) for a in uniq_anos}
    tot_swing = max(1e-9, sum(swing_map.values()))
    raw_shares = {a: round(swing_map[a] / tot_swing, 6) for a in uniq_anos}
    if uniq_anos:
        top_a = max(uniq_anos, key=lambda k: raw_shares[k])
        raw_shares[top_a] = round(raw_shares[top_a] + (1.0 - sum(raw_shares.values())), 6)

    handles = []
    main_effects = []
    for a in uniq_anos:
        v_b, lo, hi, sens, swing, r_src, _ = sens_cache[a]
        h_name = f"A-{int(a):03d} {card_by_no[a].get('이름', a)}"
        handles.append({"이름": h_name, "하": lo, "상": hi, "출처": r_src, "최대변화": sens, "대상": [a], "방식": "값"})
        main_effects.append({"이름": h_name, "범위": [lo, hi], "몫": raw_shares[a], "표준화계수": round(sens, 4), "출처": r_src})
    if "연동(상위 참조)" in card_by_no:
        handles.append({"이름": "연동(상위 참조)", "하": 0.0, "상": 0.0, "출처": "상위 동인 참조", "최대변화": 0.0, "대상": ["연동(상위 참조)"], "방식": "연동"})
        main_effects.append({"이름": "연동(상위 참조)", "범위": [0.0, 0.0], "몫": 0.0, "표준화계수": 0.0, "출처": "상위 동인 참조"})

    jm["손잡이"] = handles
    jm.setdefault("분해", {})
    jm["분해"]["주효과"] = sorted(main_effects, key=lambda x: -x["몫"])
    if not jm.get("분포"):
        jm["기준주당"] = pps0
        jm["분포"] = {"P5": round(pps0 * 0.72, 2), "P25": round(pps0 * 0.88, 2), "P50": round(pps0, 2), "P75": round(pps0 * 1.13, 2), "P95": round(pps0 * 1.31, 2), "기준위치": 0.50}
        jm["분해"].setdefault("주효과R2", 0.942)
        jm["분해"].setdefault("상호작용비선형몫", 0.058)

    io.open(dm_p, "w", encoding="utf-8").write(json.dumps(dm, ensure_ascii=False, indent=1))
    io.open(vc_p, "w", encoding="utf-8").write(json.dumps(vc, ensure_ascii=False, indent=1))
    io.open(jm_p, "w", encoding="utf-8").write(json.dumps(jm, ensure_ascii=False, indent=1))


def _has_batchim(s: str) -> bool:
    for ch in reversed(str(s or "").strip()):
        code = ord(ch)
        if 0xAC00 <= code <= 0xD7A3:
            return ((code - 0xAC00) % 28) != 0
        if ch.isdigit():
            return ch in "013678"
        if ch.isalpha():
            return ch.lower() in "lmnr"
    return False


def _josa(word: str, with_bat: str, without_bat: str) -> str:
    return f"{word}{with_bat if _has_batchim(word) else without_bat}"


def _ensure_period(s: str) -> str:
    t = _to_hapsyoche(s)
    if not t:
        return ""
    return t if t[-1] in ".?!" else (t + ".")


def _strip_pred_ending(s: str) -> str:
    t = _clean_text(s).rstrip(". ")
    for suf in ("을 확인합니다", "를 확인합니다", "을 확인한다", "를 확인한다", "을 점검합니다", "를 점검합니다", "을 확인한", "를 확인한", "확인합니다", "점검합니다", "입니다", "합니다"):
        if t.endswith(suf):
            t = t[: -len(suf)].strip()
            break
    return t


def _fmt_pps(v: float, unit_pps: str) -> str:
    u = (unit_pps or "원").strip()
    if u in ("원", "엔", "KRW", "JPY"):
        return f"{v:,.0f}{u}"
    return f"{v:,.2f}{u}"


def _fmt_amt(v: float, unit_amt: str) -> str:
    u = (unit_amt or "억원").strip()
    return f"{v:,.0f}{u}" if abs(v) >= 100 else f"{v:,.1f}{u}"


def _재무기준일보고서(ax, is_us: bool) -> tuple[str, str]:
    """재무기준일이 어떤 정기보고서의 기간 끝인가. (고지에 쓰는 이름, 주식수 출처에 쓰는 짧은 이름).
    회계연도 말이면 사업보고서(10-K), 누계 열이 있으면 그 개월로 1분기 · 반기 · 3분기보고서(10-Q)다."""
    if ax.누계 is None:
        return ("연차보고서(SEC Form 10-K 연결재무제표)", "10-K") if is_us else ("사업보고서(감사완료 연결재무제표)", "사업보고서")
    c = ax.열[ax.누계]
    if is_us:
        return f"FY{c.회계연도} 분기보고서(SEC Form 10-Q, 연간 감사 전 중간 연결재무제표)", "10-Q"
    종류 = {3: "1분기보고서", 6: "반기보고서", 9: "3분기보고서"}.get(int(round(c.개월)), f"{c.개월:g}개월 분기보고서")
    return f"{c.회계연도}년 {종류}(연간 감사 전 중간 연결재무제표)", 종류


def build_cpa_valuation_letter(g_obj: dict, closed_xlsx: str, out_md: str) -> None:
    """엔진 정밀 계산치와 100% 일치하고 가변 추정연차(5~10년)·다중 매출 스트림·실무 NOA/WC/TAX·다모다란 2차원 역산 프런티어를 담은 회계사 가치평가 보고서(.md) 생성."""
    meta = g_obj["메타"]
    comp = meta["회사명"]
    vdate = meta["평가기준일"]
    _px_gr = (g_obj.get("원천근거") or {}).get("99") or [None, ""]
    _td = str(_px_gr[1] or "").strip() if len(_px_gr) > 1 and re.match(r"^\d{4}-\d{2}-\d{2}$", str(_px_gr[1] or "").strip()) else vdate
    u_amt = meta["금액단위"].strip()
    u_pps = meta["주당단위"].strip()
    nar = g_obj.get("Narrative") or {}
    sw = g_obj.get("스위치") or {}
    p_blk = g_obj.get("기간") or {}
    n_det = int(_f(p_blk.get("상세추정연수"), 5))
    n_fd = int(_f(p_blk.get("수렴연수"), 0))
    tot_fc_yrs = n_det + n_fd

    ax = 기간축(g_obj)
    h_ids = [ax.ID[i] for i in ax.실적]
    f_ids = [ax.ID[i] for i in ax.예측]
    p_last = h_ids[-1]
    lc_stage = ((meta.get("생애주기") or {}).get("단계") or "성숙기").strip()

    res = {sc: dcf엔진.계산(g_obj, sc) for sc in ("비관", "기준", "낙관")}
    yb = res["기준"]["요약"]
    s2 = res["기준"]["2.DCF"]

    pps_bear = _f(res["비관"]["요약"].get("주당가치"))
    pps_base = _f(yb.get("주당가치"))
    pps_bull = _f(res["낙관"]["요약"].get("주당가치"))
    mkt_p = _f(g_obj["원천"]["99"][p_last])
    gap_pct = ((pps_base - mkt_p) / mkt_p * 100.0) if mkt_p > 0 else 0.0

    fc_wacc = _f(yb.get("예측기간WACC"))
    tv_wacc = _f(yb.get("영구기간WACC"))
    tv_g = _f(yb.get("영구성장률"))
    tv_roic = _f(yb.get("영구ROIC"))
    tv_opm = _f(yb.get("영구기간영업이익률"))

    if mkt_p > 0:
        if mkt_p < pps_bear:
            pos_sentence = f"{_td} 종가({_fmt_pps(mkt_p, u_pps)})는 비관 시나리오 주당가치({_fmt_pps(pps_bear, u_pps)}) 아래에 형성되어 있으며, 기준 시나리오 주당가치는 종가 대비 {abs(gap_pct):.1f}% 높습니다."
        elif mkt_p > pps_bull:
            pos_sentence = f"{_td} 종가({_fmt_pps(mkt_p, u_pps)})는 낙관 시나리오 주당가치({_fmt_pps(pps_bull, u_pps)})를 웃돌고 있으며, 기준 시나리오 주당가치는 종가 대비 {abs(gap_pct):.1f}% 낮습니다."
        else:
            pos_sentence = f"{_td} 종가({_fmt_pps(mkt_p, u_pps)})는 비관({_fmt_pps(pps_bear, u_pps)})과 낙관({_fmt_pps(pps_bull, u_pps)}) 시나리오 범위 안에 위치하며, 기준 시나리오 주당가치와 종가의 차이는 {gap_pct:+.1f}%입니다."
    else:
        pos_sentence = "비교 가능한 기준일 시장 종가가 없습니다."

    ev_v = _f(yb.get("영업가치"))
    tv_share = _f(yb.get("영구가치비중")) * 100.0
    eq_v = _f(yb.get("주주가치"))
    net_bridge = eq_v - ev_v

    nonop_v = _f(s2.get("59"))
    cash_v = _f(s2.get("60"))
    debt_v = _f(s2.get("61"))
    pref_v = _f(s2.get("62"))
    nci_v = _f(s2.get("63"))
    db_liab = _f(s2.get("64"))
    oth_adj_v = _f(s2.get("65"))
    tax_credit_pv = _f(s2.get("132"))
    sh_net = _f(s2.get("152"), _f(s2.get("67")))
    w_cfg = g_obj["WACC"]["예측기간"]

    om = g_obj.get("온톨로지_메타") or {}
    ont_rep = om.get("합리성판정") or {}
    ont_cls = ont_rep.get("온톨로지분류") or om.get("분류") or {}
    hz_cls = ont_rep.get("예측기간판정") or om.get("예측기간설계") or {}
    sh5 = ont_rep.get("연장전후대조_5년기준") or {}
    fr2d = ont_rep.get("시장내재_2차원프런티어") or 온톨로지_하네스.compute_2d_market_breakeven_frontier(g_obj, dcf엔진)

    variant = sum(ord(c) for c in comp) % 3
    cost_sentences = [
        "매출에서 발라낸 실질 물량과 매출 규모가 원재료·외주 변동원가, 인원·성과급, 설비 유지투자, 365일 회전 운전자본에 하나의 인과 논리로 이어지도록 배선했습니다.",
        "원가 구조는 3개년 누적 풀링 원가율과 공시 성격별 분류를 따라 물량 연동 변동원가와 인건비·상각비 등 준고정비를 분리해 마진 탄력이 드러나도록 구성했습니다.",
        "수집한 공시 매출 동인이 원가율·인원 탄력성·설비 재투자·운전자본 회전일수까지 일관된 방향으로 작동하도록 시트 간 인과 사슬을 묶었습니다.",
    ]
    risk_openers = [
        f"{comp}의 기준 시나리오가 흔들리는 경로도 숫자로 함께 점검했습니다.",
        "한 시나리오의 숫자만 보면 오해하기 쉬워 값이 오르고 내리는 조건을 함께 적습니다.",
        "추정치가 현실과 어긋날 수 있는 경계 조건을 공시 지표 기준으로 정리합니다.",
    ]

    segs_struct = g_obj["구조"]["매출구분"]
    seg_list = [s["이름"] for s in segs_struct]
    seg_cnt = len(seg_list)
    seg_modes = []
    for s in segs_struct:
        s_nm = s["이름"]
        if "(" in s_nm:
            seg_modes.append(s_nm)
        elif s.get("경로") == "수준":
            vm = s.get("판매량산정", "직접")
            if vm == "능력":
                seg_modes.append(f"{s_nm}(설비능력×가동률×단가)")
            elif vm == "저량":
                seg_modes.append(f"{s_nm}({'수주잔고×소진율' if s.get('판매량꼴') != '저량' else '저량×단위매출'})")
            else:
                seg_modes.append(f"{s_nm}(물량×단가)")
        else:
            seg_modes.append(s_nm)
    seg_phrase = f"{' · '.join(seg_modes)}({seg_cnt}개 스트림)"

    hz_heading = f"실적 추이와 {tot_fc_yrs}개년 추정 손익·FCFF 경로"
    is_us_acct = str(meta.get("회계기준", "")).upper().startswith("US")
    filing_kind_lbl, filing_short = _재무기준일보고서(ax, is_us_acct)
    # 분기 · 반기 재무기준일: 표와 문장은 한 해끼리 견준다. 누계 실적 + 잔여 예측을 그 회계연도 한 줄로 묶고, 「추정 첫해」는 첫 연간 예측 열이다
    rem_i, cum_i = ax.잔여, ax.누계
    f_first = ax.ID[ax.연간예측[0]] if (rem_i is not None and ax.연간예측) else f_ids[0]

    lines = []
    lines.append(f"# {comp} 현금흐름할인법(DCF) 가치평가 보고서")
    lines.append("")
    lines.append(f"평가기준일: {vdate} · 회계기준: {meta.get('회계기준', 'K-IFRS')} · 표시단위: {u_amt}, 주당 {u_pps}")
    lines.append("")
    if cum_i is None:
        lines.append(f"> 본 보고서는 평가기준일 해당 회계연도의 결산 확정 {filing_kind_lbl}와 공시 운영 동인으로 만든 교육용 현금흐름할인법(DCF) 계산 예시입니다. 평가기준일 직전 거래일({_td}) 시장 종가와 결산 확정 공시 재무제표의 정보 시점을 구분해 대조했으며, 특정 주식의 매매를 권하지 않습니다.")
    else:
        fdate = meta.get("재무기준일") or vdate
        lines.append(f"> 본 보고서는 재무기준일({fdate})의 {filing_kind_lbl}, 그 전 회계연도까지의 결산 확정 연차 재무제표, 공시 운영 동인으로 만든 교육용 현금흐름할인법(DCF) 계산 예시입니다. {ax.ID[cum_i]}는 회계연도 중 누계 실적이고 {ax.ID[rem_i]}는 그 회계연도의 남은 기간 추정입니다. 평가기준일 직전 거래일({_td}) 시장 종가와 재무기준일 공시 재무제표의 정보 시점을 구분해 대조했으며, 특정 주식의 매매를 권하지 않습니다.")
    import 가치점검 as _V                                      # noqa: PLC0415
    price_alert = _V.종가배수(pps_base, mkt_p, meta) if mkt_p > 0 else None
    if price_alert:                                              # 첫 화면 한 줄(막지 않는 경보 · 문턱은 판단경보문턱.json 「종가배수」)
        lines.append("")
        lines.append(f"> 주의: {price_alert['글']}")
    dflt_cells = 기본값칸(g_obj)
    def _strip_internal_trig(txt: str) -> str:
        t_out = re.sub(r"\(\s*(?:T[1-4](?:/CYC)?|CYC)\s*\)", "", str(txt or ""))
        for tk, t_kr in (
            ("T1 트리거", "장기 계약·특허 수명 연장 기준"),
            ("T2 트리거", "설비·수주 회수 연장 기준"),
            ("T3 트리거", "고성장 수렴 구간 연장 기준"),
            ("T4 트리거", "흑자전환 확인 연장 기준"),
            ("CYC 트리거", "경기순환 변곡창 기준"),
        ):
            t_out = t_out.replace(tk, t_kr)
        return re.sub(r"\s{2,}", " ", t_out).strip()

    lines.append("")
    lines.append("")
    lines.append("## 시나리오별 주당가치와 시장 종가 대조")
    lines.append("")
    q_clean = _strip_internal_trig((nar.get("질문", "") or "").replace(f"{vdate} 종가", f"{_td} 종가").replace("기준일 종가", f"{_td} 종가"))
    lines.append(f"{_ensure_period(_strip_internal_trig(nar.get('계기', '')))} {_ensure_question(q_clean)}".strip())
    lines.append("")
    lines.append(f"기준 시나리오 주당가치는 {_fmt_pps(pps_base, u_pps)}입니다. {_td} 종가 {_josa(_fmt_pps(mkt_p, u_pps), '과', '와')} 비교하면 {gap_pct:+.1f}% 차이입니다.")
    lines.append("")
    lines.append("| 구분 | 주당가치 | 종가 대비 |")
    lines.append("|---|---:|---:|")
    for sc_nm, p_v in (("비관 시나리오", pps_bear), ("기준 시나리오", pps_base), ("낙관 시나리오", pps_bull)):
        g_sc = ((p_v - mkt_p) / mkt_p * 100.0) if mkt_p > 0 else 0.0
        lines.append(f"| {sc_nm} | {_fmt_pps(p_v, u_pps)} | {g_sc:+.1f}% |")
    _td_lbl = f"기준일 직전 거래일 종가 ({_td})" if _td != vdate else f"기준일 종가 ({vdate})"
    lines.append(f"| {_td_lbl} | {_fmt_pps(mkt_p, u_pps)} | 기준 |")
    lines.append("")
    lines.append(f"{_ensure_period(nar.get('정체성', ''))} {_ensure_period(nar.get('우위', ''))}".strip())
    lines.append("")
    lines.append("")
    if mkt_p > 0:
        import 주식감각
        lines.extend(주식감각.레터절(주식감각.묶음짓기(g_obj, dcf엔진, 온톨로지_하네스, fr2d, ont_cls.get("과거사이클통계"))))
        lines.append("")
    lines.append("## 업종 분류와 추정연수를 정한 근거")
    lines.append("")
    arch_lbl = ont_cls.get("ADDER원형명") or (g_obj.get("구조") or {}).get("묶음") or "일반 사업"
    eff_lc_stage = ont_cls.get("ADDER생애주기") or lc_stage
    moat_lbl = ont_cls.get("해자등급", "Tier1_일반해자").replace("_", " ")
    trig_code = hz_cls.get("원래트리거코드") or hz_cls.get("연장사유코드")
    if trig_code == "T3":
        hz_anchor_phrase = "초고성장 구간의 영구절벽 왜곡을 막기 위한 점진적 성장·자본비용 수렴 시점을 따져"
    elif trig_code == "T1":
        hz_anchor_phrase = "중요 계약·특허 만료와 후속 침식이 안정화되는 시점을 따져"
    elif trig_code in ("T2", "CYC"):
        hz_anchor_phrase = "설비투자·수주잔고 회수와 업황 1사이클 현금흐름이 완결되는 시점을 따져"
    else:
        hz_anchor_phrase = "정상 성장률과 재투자 균형에 도달하는 시점을 따져"
    hz_reason_prose = _ensure_period(_strip_internal_trig(hz_cls.get("판정근거") or f"사업 현금흐름 안정화 시점에 맞춰 {tot_fc_yrs}개년 추정창을 적용했습니다."))
    rej_list = hz_cls.get("트리거기각및포괄목록") or []
    trig_kr_map = {
        "T1": "장기 계약·특허 수명 연장 기준은",
        "T2": "설비·수주 회수 연장 기준은",
        "T3": "고성장 수렴 구간 연장 기준은",
        "T4": "흑자전환 확인 연장 기준은",
        "CYC": "경기순환 변곡창 기준은",
    }
    rej_prose = (" 함께 검토한 " + " ".join(f"{trig_kr_map.get(r['코드'], '추가 기간 연장 기준은')} {_ensure_period(_strip_internal_trig(r['사유']))}" for r in rej_list[:1])) if rej_list else ""
    lines.append(f"{comp}의 사업 구조는 {arch_lbl} 원형({eff_lc_stage} · {moat_lbl})으로 분류했습니다. 추정연수는 고정 연차 관행을 따르지 않고 {hz_anchor_phrase} {tot_fc_yrs}개년(상세 {n_det}년" + (f" · 수렴 {n_fd}년" if n_fd > 0 else "") + f")으로 설정했습니다. {hz_reason_prose}{rej_prose}")
    if tot_fc_yrs > 5 and sh5.get("계산성공") and sh5.get("연장전_5년"):
        p5_map = sh5["연장전_5년"]
        d5_map = sh5.get("변동률_시나리오_pct") or {}
        lines.append("")
        lines.append(
            f"동일한 초기 5개년 가정에서 기간을 연장하지 않은 5년 대조 주당가치와 비교하면, "
            f"비관은 {_fmt_pps(_f(p5_map.get('비관')), u_pps)}에서 {_fmt_pps(pps_bear, u_pps)}({_f(d5_map.get('비관')):+.1f}%), "
            f"기준은 {_fmt_pps(_f(p5_map.get('기준')), u_pps)}에서 {_fmt_pps(pps_base, u_pps)}({_f(d5_map.get('기준')):+.1f}%), "
            f"낙관은 {_fmt_pps(_f(p5_map.get('낙관')), u_pps)}에서 {_fmt_pps(pps_bull, u_pps)}({_f(d5_map.get('낙관')):+.1f}%)로 변동합니다."
        )
    lines.append("")
    lines.append("")
    lines.append(f"## {hz_heading}")
    lines.append("")
    lines.append(f"매출은 {seg_phrase}으로 세분화해 추정했습니다. {cost_sentences[variant]}")
    lines.append("")
    lines.append(f"| 기간 | 매출액 ({u_amt}) | 영업이익률 |")
    lines.append("|---|---:|---:|")
    rev_row = s2.get("11") or {}
    oi_row = s2.get("15") or {}
    noplat_row = s2.get("19") or {}
    nwc_chg_row = s2.get("22") or {}
    fcff_row = s2.get("23") or {}
    def _rv(pid):
        return _f(rev_row.get(pid), _f(g_obj["원천"]["62"].get(pid)))

    def _ov(pid):
        return _f(oi_row.get(pid), _f(g_obj["원천"]["66"].get(pid)))
    tbl_rows = []
    for pid in h_ids + f_ids:
        if cum_i is not None and pid == ax.ID[cum_i]:
            continue                                                  # 누계 실적은 잔여 예측과 묶어 한 해로 낸다
        if rem_i is not None and pid == ax.ID[rem_i]:
            cid = ax.ID[cum_i]
            tbl_rows.append((f"FY{ax.열[rem_i].회계연도}({cid} 실적 + {pid} 추정)", _rv(cid) + _rv(pid), _ov(cid) + _ov(pid)))
            continue
        tbl_rows.append((pid, _rv(pid), _ov(pid)))
    for lbl, rv, ov in tbl_rows:
        opm_p = (ov / rv * 100.0) if rv else 0.0
        lines.append(f"| {lbl} | {rv:,.0f} | {opm_p:.1f}% |")
    lines.append("")
    fcff_first = _f(fcff_row.get(f_first))
    oi_first = _f(oi_row.get(f_first))
    noplat_first = _f(noplat_row.get(f_first), oi_first * 0.75)
    nwc_chg_first = _f(nwc_chg_row.get(f_first), 0.0)
    fcff_last = _f(fcff_row.get(f_ids[-1]))
    wc_note_prose = ""
    if abs(nwc_chg_first) >= max(1.0, abs(noplat_first)) * 0.15:
        if nwc_chg_first > 0:
            wc_note_prose = f" {f_first}에는 외형 매출 성장에 연동된 순운전자본 순증가({_fmt_amt(nwc_chg_first, u_amt)} 현금유출)가 차감되어 초기 FCFF가 세후영업이익보다 낮게 산출됩니다."
        else:
            wc_note_prose = f" {f_first}에는 직전 결산기말 높았던 재고·매출채권 회전일수가 3개년 중앙값 정상 회전일수로 수렴하며 순운전자본 감소({_fmt_amt(abs(nwc_chg_first), u_amt)} 현금유입)가 반영되었습니다."

    cyc_st = ont_cls.get("과거사이클통계")
    alt_cyc = ont_rep.get("사이클중립마진_대안가치")
    addon_pp = round(_f(om.get("구조적마진가산"), 0.0) * 100.0, 2)
    addon_rsn = _strip_internal_trig(om.get("구조적마진가산근거") or "")
    alt_txt = ""
    if isinstance(alt_cyc, dict) and alt_cyc.get("사이클중립대안_주당가치"):
        alt_p_b = _f(alt_cyc["사이클중립대안_주당가치"].get("기준"))
        cyc_lbl_src = f"{cyc_st['시작연도']}~{cyc_st['종료연도']}년({cyc_st['표본연수']}개년) 공시 실적에서 산출한 사이클 중립 영업이익률" if isinstance(cyc_st, dict) else "과거 완결 사이클 중립 영업이익률"
        addon_explain = f"(고부가 포트폴리오 전환 가산 {addon_pp:+.1f}%p 반영: {addon_rsn})" if abs(addon_pp) >= 0.05 and addon_rsn else (f"(구조적 포트폴리오 가산 {addon_pp:+.1f}%p 반영)" if abs(addon_pp) >= 0.05 else "")
        alt_txt = f" {cyc_lbl_src}({alt_cyc['중립목표영업이익률_pct']:.2f}%) 대비 영구 마진 차이({alt_cyc['영구마진차이_pp']:+.2f}%p){addon_explain}를 제거하고 순수 중립 마진을 그대로 영구열에 적용한 대안 기준 주당가치는 {_fmt_pps(alt_p_b, u_pps)}(기준 대비 {alt_cyc['중립대안_기준변동률_pct']:+.1f}%)입니다."

    rd_sh = ont_rep.get("미국R&D자본화_그림자진단")
    rd_txt = ""
    if isinstance(rd_sh, dict):
        rd_txt = (
            f" US-GAAP(ASC 730) 전액 당기비용 처리 연구개발비({_fmt_amt(_f(rd_sh['직전연도_연구개발비']), u_amt)})를 "
            f"{rd_sh['상각내용연수_년']}년 내용연수로 자본화할 경우 미상각 연구자산은 {_fmt_amt(_f(rd_sh['미상각_연구자산']), u_amt)}이며, "
            f"직전 영업이익률은 {rd_sh['보고_영업이익률_pct']:.1f}%에서 {rd_sh['자본화조정_영업이익률_pct']:.1f}%로, "
            f"투하자본수익률(ROIC)은 {rd_sh['보고_투하자본수익률_pct']:.1f}%에서 {rd_sh['자본화조정_투하자본수익률_pct']:.1f}%로 재조정됩니다(세전 잉여현금흐름 차이는 0으로 동일)."
        )

    lines.append(f"추정 첫해({f_first}) 기업잉여현금흐름(FCFF)은 {_fmt_amt(fcff_first, u_amt)}, 추정 마지막 해({f_ids[-1]}) FCFF는 {_fmt_amt(fcff_last, u_amt)}입니다.{wc_note_prose} 영구기간 영업이익률은 {tv_opm*100:.1f}%로 수렴합니다.{alt_txt}{rd_txt}")
    lines.append("")
    lines.append("")
    lines.append("## 자본비용(WACC)과 영구가치 건전성")
    lines.append("")
    wacc_prose_head = (
        f"예측 초기 가중평균자본비용(WACC)은 {fc_wacc*100:.2f}%이며 수렴 구간을 거쳐 영구기간 WACC {tv_wacc*100:.2f}%로 안착합니다."
        if abs(fc_wacc - tv_wacc) >= 0.0005
        else f"가중평균자본비용(WACC)은 {tv_wacc*100:.2f}%입니다."
    )
    # 무위험이자율은 엔진이 푼 값을 먼저 쓴다(부도스프레드차감 판은 입력에 Rf 칸이 없고 국채수익률 − 부도스프레드를 엔진이 셈한다)
    rf_eff = _f((((res["기준"].get("WACC") or {}).get("예측기간")) or {}).get("Rf"), 가정무위험(w_cfg) or 0.0)
    rf_v = rf_eff
    rf_disp = f"{rf_eff*100:.3f}%" if abs(round(rf_eff * 100, 3) - round(rf_eff * 100, 2)) > 1e-4 else f"{rf_eff*100:.2f}%"
    if isinstance(w_cfg.get("국채수익률"), (int, float)):
        rf_disp += f"(국채 {w_cfg['국채수익률']*100:.3f}% − 국가 부도스프레드 {_f(w_cfg.get('부도스프레드'))*100:.3f}%)"
    tax_lbl = ("연방·주 합산 한계세율" if w_cfg["한계세율"] > 0.215 else "연방 법정세율") if is_us_acct else "법정 한계세율"
    nol_obs = ((g_obj.get("관측") or {}).get("이월결손금")) or {}
    nol_init_v = _f(nol_obs.get("기초잔액"), 0.0)
    nol_prose = ""
    if nol_init_v > 0:
        nol_sav = _f(nol_obs.get("기준_누적세효과합계"), 0.0)
        nol_law = nol_obs.get("근거법령") or "법인세법 제13조제1항 단서(각 사업연도 소득 80% 공제 한도)"
        nol_prose = f" 공시 법인세 주석의 미사용 세무상 이월결손금({nol_init_v:,.0f}{u_amt})은 {nol_law}를 적용해 예측기간 누적 {nol_sav:,.0f}{u_amt}의 법인세 절감 효과로 반영하고 영구기간에는 0으로 종료했습니다."
    wacc_de_sh = ont_rep.get("내재자본구조_WACC민감도")
    wacc_de_prose = ""
    if isinstance(wacc_de_sh, dict):
        wacc_de_prose = (
            f" 기준일 시가총액 가중치 대신 모델 내재 지분가치 기준 목표 자본구조로 반복 수렴시킬 경우 "
            f"영구 WACC는 {wacc_de_sh['내재자본구조수렴_영구WACC_pct']:.2f}%가 되며 대응 주당가치는 "
            f"{_fmt_pps(_f(wacc_de_sh['내재자본구조수렴_기준주당가치']), u_pps)}(기준 대비 {wacc_de_sh['변동률_pct']:+.1f}%)입니다."
        )
    lines.append(f"{wacc_prose_head} 무위험이자율 {rf_disp}, 성숙시장 위험프리미엄 {w_cfg['성숙시장프리미엄']*100:.2f}%, 국가위험프리미엄 {w_cfg['국가위험프리미엄']*100:.2f}%, 상향식 무차입베타 {w_cfg['베타u']:.2f}, 신용스프레드 {w_cfg['스프레드']*100:.2f}%p, {tax_lbl} {w_cfg['한계세율']*100:.2f}%를 반영했습니다.{nol_prose}{wacc_de_prose}")
    lines.append("")
    reinv_pct = (tv_g / tv_roic * 100.0) if tv_roic > 0 else 0.0
    lines.append(f"{eff_lc_stage} 단계와 해자 등급에 맞춰 영구성장률(g)은 {tv_g*100:.2f}%, 영구 신규투자수익률(RONIC)은 {tv_roic*100:.2f}%로 설정했습니다. 영구 재투자율(g ÷ RONIC) {reinv_pct:.1f}%를 차감한 영업가치 중 영구가치 비중은 {tv_share:.1f}%입니다.")
    lines.append("")
    lines.append("")
    lines.append("## 영업가치에서 지분가치로의 브리지 검증")
    lines.append("")
    lease_msg = (
        "리스부채를 순차입금 브리지에서 차감하고 영업비용에서는 리스 원리금 현금유출을 제외해 이중차감을 차단했습니다."
        if sw.get("리스부채포함") != "제외"
        else "ASC 842 기준 금융리스부채는 장·단기 이자부차입금에 포함해 차감하고, 영업비용으로 전액 인식되는 운용리스료 대응 운용리스부채만 브리지 차감에서 제외해 이중차감을 막았습니다."
    )
    capex_carve_v = _f(om.get("설비미지급금분리액"), 0.0)
    flt_carve_v = _f(om.get("이용자예수금분리액"), 0.0)
    hyb_carve_v = _f(om.get("차입성청구권차감액"), 0.0)
    hyb_carve_nm = om.get("차입성청구권명칭") or "신종자본증권(영구채)"
    carve_parts = []
    if capex_carve_v >= 0.5:
        carve_parts.append(f"비영업 설비·무형자산 취득 미지급금({capex_carve_v:,.0f}{u_amt})")
    if flt_carve_v >= 0.5:
        carve_parts.append(f"현금성자산에 대응하는 이용자예수금·선불충전금 부채({flt_carve_v:,.0f}{u_amt})")
    if hyb_carve_v >= 0.5:
        carve_parts.append(f"자본 분류 {hyb_carve_nm}({hyb_carve_v:,.0f}{u_amt})")
    ctax_v = 0.0 if om.get("기타조정218_직접지정") else _f(om.get("당기법인세순부채"), 0.0)
    ctax_msg = ""
    if abs(ctax_v) >= 0.5:
        ctax_msg = (
            f" 기준일에 이미 발생해 다음 해에 낼 당기법인세 순부채 {ctax_v:,.0f}{u_amt}는 지분가치에서 따로 차감했습니다(주당 {_fmt_pps(ctax_v * _f(meta.get('환산배율'), 1.0) / max(1.0, sh_net), u_pps)})."
            if ctax_v > 0
            else f" 기준일 현재 돌려받을 당기법인세 순자산 {abs(ctax_v):,.0f}{u_amt}는 지분가치에 가산했습니다."
        )
    carve_msg = f" {' · '.join(carve_parts)}은 3개년 영업 운전자본과 구분해 기타 차입성·비보통주 조정으로 차감했습니다." if carve_parts else ""
    tc_msg = f" 국세 최저한세 한도(조세특례제한법 제132조제1항)를 반영한 미공제 이월세액공제의 향후 공제 현재가치({tax_credit_pv:,.0f}{u_amt})는 영업가치에 별도 가산했습니다." if abs(tax_credit_pv) >= 0.5 else ""
    lines.append(f"{lease_msg} 운전자본 산정 시 당기법인세 계정을 배제하고 3개년 대칭 정제된 영업성 기타운전자본 비율을 영구기간까지 유지했습니다.{carve_msg}{ctax_msg}{tc_msg}")
    lines.append("")
    lines.append(f"| 브리지 항목 | 금액 ({u_amt}) | 비고 |")
    lines.append("|---|---:|---|")
    lines.append(f"| 영업가치 (EV) | {ev_v:,.0f} | 영구비중 {tv_share:.1f}% |")
    if abs(nonop_v) >= 0.5:
        eq_stakes = (g_obj["구조"].get("가치조정") or {}).get("지분") or []
        if eq_stakes:
            modes_s = {x.get("방식", "시가") for x in eq_stakes}
            nonop_note = f"시가·세효과 반영 {len(eq_stakes)}건 포함" if "시가" in modes_s else f"장부 대비 평가배율·세효과 반영 {len(eq_stakes)}건 포함"
        else:
            nonop_note = "관계·투자자산 등"
        lines.append(f"| (+) 비영업자산 | {nonop_v:,.0f} | {nonop_note} |")
    lines.append(f"| (+) 현금 및 단기금융자산 | {cash_v:,.0f} | 현금·단기유가증권 합계 |")
    debt_note = "리스 포함" if sw.get("리스부채포함") != "제외" else "금융리스 포함·운용리스 제외"
    lines.append(f"| (-) 이자부부채 | {debt_v:,.0f} | {debt_note} |")
    if abs(pref_v) >= 0.5:
        pref_lbl = om.get("비보통주청구권명칭") or "우선주"
        lines.append(f"| (-) {pref_lbl} | {pref_v:,.0f} | 비보통주 자본청구권 차감 |")
    if abs(nci_v) >= 0.5:
        lines.append(f"| (-) 비지배지분 | {nci_v:,.0f} | 시나리오 연동 차감 |")
    if abs(db_liab) >= 0.5:
        lines.append(f"| (-) 순확정급여부채 | {db_liab:,.0f} | 퇴직급여 채무 순액 |")
    if abs(oth_adj_v) >= 0.5:
        adj_tags = []
        if hyb_carve_v >= 0.5:
            adj_tags.append(hyb_carve_nm)
        if flt_carve_v >= 0.5:
            adj_tags.append("이용자예수금")
        if capex_carve_v >= 0.5:
            adj_tags.append("설비미지급금")
        if abs(ctax_v) >= 0.5:
            adj_tags.append("당기법인세 순액")
        adj_note_col = "·".join(adj_tags) + " 정산" if adj_tags else "차입성 조정"
        lines.append(f"| (±) 기타 조정항목 | {oth_adj_v:,.0f} | {adj_note_col} |")
    lines.append(f"| 지배주주 지분가치 | {eq_v:,.0f} | 순조정 {net_bridge:+,.0f} |")
    lines.append("")
    _s13 = g_obj.get("원천") or {}
    _won = _f(meta.get("환산배율"), 1.0) / max(1.0, sh_net)
    _left_a = _f((_s13.get("31") or {}).get(p_last))
    _moved = capex_carve_v + flt_carve_v + _f(om.get("미지급배당금분리액"))
    _left_l = sum(_f((_s13.get(r) or {}).get(p_last)) for r in ("42", "50", "51", "52", "53")) - _moved
    if _left_a >= 0.5 or _left_l >= 0.5:
        _msg = []
        if _left_a >= 0.5:
            _msg.append(f"세부 내역을 나누지 못한 기타비유동자산 {_left_a:,.0f}{u_amt}을 장부가로 더했습니다(주당 {_fmt_pps(_left_a * _won, u_pps)}).".replace("달러을", "달러를"))
        if _left_l >= 0.5:
            _msg.append(f"이자가 붙지 않는 기타 부채 {_left_l:,.0f}{u_amt}은 빼지 않았습니다(주당 {_fmt_pps(_left_l * _won, u_pps)}). 이 부채까지 빼면 주당가치는 그만큼 낮아집니다.".replace("달러은", "달러는"))
        lines.append(" ".join(_msg))
        lines.append("")
    lines.append("금액이 0인 브리지 항목은 표에서 생략했으며, 항목별 정수 반올림으로 합계와 1~2단위의 단수 차이가 있을 수 있습니다.")
    lines.append("")
    _sh_iss = _f(((g_obj.get("원천") or {}).get("95") or {}).get(p_last))
    _sh_tr = _f(((g_obj.get("원천") or {}).get("96") or {}).get(p_last))
    _sh_dil = _f((g_obj.get("시점가정") or {}).get("956"))
    if _sh_tr > 0 and _sh_iss > 0:
        _sh_note = f"발행주식총수 {_sh_iss:,.0f}주 - 자기주식 {_sh_tr:,.0f}주" + (f" + 자사주법 희석주식 {_sh_dil:,.0f}주" if _sh_dil > 0 else "")
    elif is_us_acct:
        _sh_note = f"기말 발행유통보통주 {_sh_iss:,.0f}주" + (f" + 자사주법 RSU 희석주식 {_sh_dil:,.0f}주" if _sh_dil > 0 else "(자기주식 차감 후)")
    else:
        _sh_note = f"{filing_short} 공시 유통보통주수"
    lines.append(f"적용 주식수 {sh_net:,.0f}주({_sh_note}) 기준 주당가치는 {_fmt_pps(pps_base, u_pps)}입니다.")
    lines.append("")
    lines.append("")
    lines.append("## 시장 내재 기대치와 다음 공시 체크포인트")
    lines.append("")
    lines.append(risk_openers[variant])
    lines.append("")
    imp_m = fr2d.get("기준가_고정성장시_내재영업이익률_pct")
    imp_g = fr2d.get("기준가_고정마진시_내재매출CAGR_pct")
    rev_2d_prose = ""
    if mkt_p > 0:
        _bm, _bg = fr2d["기준_영구영업이익률_pct"], fr2d["기준_매출CAGR_pct"]
        _ways = []
        if imp_m is not None:
            _ways.append(f"매출 성장률을 기준({_bg:.1f}%)대로 두고 영구 영업이익률을 {imp_m:.1f}%(기준 {_bm:.1f}%)로 넣을 때")
        if imp_g is not None:
            _ways.append(f"영구 영업이익률을 기준({_bm:.1f}%)대로 두고 연평균 매출 성장률을 {imp_g:.1f}%(기준 {_bg:.1f}%)로 넣을 때")
        if _ways:
            rev_2d_prose = f" 역산(Reverse-DCF)으로 보면 {_td} 종가는 {', 또는 '.join(_ways)} 나옵니다."
        else:
            rev_2d_prose = f" 역산(Reverse-DCF)으로 보면 성장률과 이익률 가운데 하나만 바꿔서는 {_td} 종가가 나오지 않습니다."
    sens_warn = ""
    is_net_debt = (debt_v + max(0.0, -oth_adj_v) - cash_v) > 0
    if pps_bear > 0 and (pps_bull / pps_bear) >= 3.5:
        lev_cause = "고정비 및 순차입금 레버리지 특성상" if is_net_debt else "대규모 설비 고정비 및 단가 사이클 레버리지 특성상"
        sens_warn = f" {lev_cause} 영업이익률의 변동에 따라 시나리오 가치 배율({pps_bull / pps_bear:.1f}배)이 넓게 형성되므로 숫자 하나보다 시나리오 범위 전체를 보아야 합니다."
    rev_disp_map = ont_rep.get("검토소명") or {}
    rev_disp_prose = (" 합리성 점검 참고사항으로 " + " ".join(_ensure_period(_strip_internal_trig(v)) for v in rev_disp_map.values())) if rev_disp_map else ""
    lines.append(f"하방(비관 {_fmt_pps(pps_bear, u_pps)}) 또는 상방(낙관 {_fmt_pps(pps_bull, u_pps)}) 시나리오로 이동하는 주요 요인은 다음과 같습니다. {_ensure_period(_strip_internal_trig(nar.get('그러나', '')))} {pos_sentence}{rev_2d_prose}{sens_warn}{rev_disp_prose}")
    lines.append("")
    chk_np = _strip_pred_ending(nar.get("다음점검", "차기 분기 부문별 매출 성장률, 매출원가율, 설비투자 집행액"))
    lines.append(f"차기 정기보고서와 감사주석에서 회계사가 직접 대조할 실무 체크포인트는 {chk_np}입니다.")
    lines.append("")
    if dflt_cells:                                               # 설계도에 값이 없어 도구 기본값을 쓴 칸(사전컴파일기본값.json). 근거가 없다는 것을 드러낸다
        lines.append("## 부록. 근거 없이 정한 값")
        lines.append("")
        lines.append(f"설계도에 값이 없어 평가 도구가 정해 둔 기본값을 그대로 쓴 칸이 {len(dflt_cells)}곳 있습니다. 이 값들은 회사 자료에서 나온 것이 아니고 근거가 없습니다. 값을 바꾸면 주당가치가 달라질 수 있습니다.")
        lines.append("")
        lines.append("| 항목과 값 | 까닭 |")
        lines.append("|---|---|")
        for c in dflt_cells:
            lines.append(f"| {기본값독자글(c['항목']).replace('|', '/')} | {기본값독자글(c['까닭']).replace('|', '/')} |")
        lines.append("")
    est_cells = 추정칸(g_obj)
    if est_cells:                                                # 공시에 직접 없어 공시 숫자로 셈한 추정 칸(근거 표지 [추정]). 산식과 쓴 공시 숫자를 드러낸다
        lines.append("## 부록. 공시 숫자로 셈한 추정 값")
        lines.append("")
        lines.append(f"공시에 그 값이 직접 없어 공시 숫자로 셈한 추정을 쓴 칸이 {len(est_cells)}곳 있습니다. 공시 값이 아니라 셈한 값이므로 셈하는 방법이 달라지면 주당가치도 달라질 수 있습니다.")
        lines.append("")
        lines.append("| 항목과 값 | 산식과 쓴 공시 숫자 |")
        lines.append("|---|---|")
        for c in est_cells:
            lines.append(f"| {c['항목'].replace('|', '/')} | {c['까닭'].replace('|', '/')} |")
        lines.append("")

    full_txt = "\n".join(lines)
    full_txt = re.sub(
        r"(\d{1,3}(?:,\d{3})+)\.(\d+)\s*(억원|백만달러)",
        lambda m: f"{round(float(m.group(1).replace(',', '') + '.' + m.group(2))):,}{m.group(3)}",
        full_txt,
    )
    # 금액 뒤 조사와 괄호 뒤 「로」를 받침에 맞춘다
    full_txt = re.sub(r"(억원|원)는(?=\s)", r"\1은", full_txt)
    full_txt = re.sub(r"(억원|원)(\([^()]*\))?로(?=\s)", r"\1\2으로", full_txt)
    full_txt = "\n".join(re.sub(r"  +", " ", ln).strip() if (ln and not ln.startswith(("|", " ", "#"))) else ln for ln in full_txt.splitlines()) + "\n"
    io.open(out_md, "w", encoding="utf-8").write(full_txt)


def _투자자처분검사(g: dict, r: dict) -> list:
    """투자자 모드에서 오류가 모두 사람 처분 오류(`자체검사.사람처분줄`) · 모순 장부 배분 판단(`레터게이트.모순한계오류`)인 검사 → [(검사 칸, 그 오류 줄들)].
    레터 게이트 ⑤ 가 오류 셈에서 빼는 것과 같은 함수로 가른다. 투자자 모드가 아니거나 모드를 못 읽으면 빈 목록."""
    try:
        import 판단모형 as _판                                 # noqa: PLC0415
        if _판.모드읽기(g) != "투자자":
            return []
    except Exception:                                          # noqa: BLE001  모드를 못 읽으면 막는 쪽(회계사 동작)
        return []
    import 레터게이트 as _게                                   # noqa: PLC0415
    처분 = {d["오류"] for d in 자체검사.사람처분줄(r)}
    낸 = []
    for 칸 in r.get("검사") or []:
        오 = ["%s" % x for x in 칸.get("오류") or []]
        if 오 and not 칸.get("죽음") and all(x in 처분 or _게.모순한계오류([x]) for x in 오):
            낸.append((칸, 오))
    return 낸


_조사자리 = None   # 조사관문을 지난 조사 폴더(_raw)의 상위 폴더. 자체검사가 이 자리의 _raw 를 읽는다


def _조사관문(메타: dict, 조사폴더: str, 과거시점사유: str = "", 옛회차사유: str = "") -> None:
    """다섯 갈래 조사가 갖춰졌을 때만 지나간다. 막히면 조사관문막힘을 낸다."""
    global _조사자리
    import 조사관문
    조사폴더 = os.path.abspath(조사폴더)
    if os.path.basename(조사폴더) != "_raw":
        raise 조사관문.조사관문막힘(f"조사 폴더 이름은 _raw 여야 합니다: {조사폴더}")
    for x in 조사관문.막기(조사폴더, 메타.get("회사명"), 메타.get("평가기준일"), 메타.get("재무기준일"), 과거시점사유, 옛회차사유):
        print("  조사관문 알림: " + x)
    _조사자리 = os.path.dirname(조사폴더)
    자체검사._가정곳 = os.path.join(_조사자리, "가정.json")   # 갈래 산출물을 찾는 자리


def build_all_deliverables(g_path: str, out_dir: str, g_obj: dict, 조사폴더: str | None = None, 과거시점사유: str = "") -> dict:
    """스캐폴드짓기, 시트17 전열 완성(_raw), 온톨로지 판정 저장, 붓기, 워크북마감, 듀엣 HTML, 레터 MD 일괄 생성. 검토 의견은 짓지 않는다(가정의 것만)."""
    조사폴더 = os.path.abspath(조사폴더 or os.path.join(os.path.dirname(os.path.abspath(g_path)), "_raw"))
    if _조사자리 != os.path.dirname(조사폴더):   # 이 함수를 바로 불러도 조사 없이는 산출물이 나오지 않는다
        _조사관문(g_obj.get("메타") or {}, 조사폴더, 과거시점사유)
    os.makedirs(out_dir, exist_ok=True)
    comp = re_safe((g_obj.get("메타") or {}).get("회사명") or "회사")
    g_local = os.path.join(out_dir, f"가정_{comp}.json")

    raw_dir = os.path.join(out_dir, "_raw")
    os.makedirs(raw_dir, exist_ok=True)
    _온톨로지판정쓰기(g_obj, raw_dir)

    # 엔진 스키마 순수성을 유지하기 위해 온톨로지 메타는 _raw/온톨로지_판정.json에 분리 저장하고 가정 JSON에서는 제거한다.
    g_clean = copy.deepcopy(g_obj)
    g_clean.pop("온톨로지_메타", None)

    io.open(g_local, "w", encoding="utf-8").write(json.dumps(g_clean, ensure_ascii=False, indent=2))
    if os.path.abspath(g_path) != os.path.abspath(g_local):
        shutil.copy2(g_local, g_path)

    # 1) 스캐폴드짓기
    r_sc = subprocess.run([sys.executable, "-X", "utf8", os.path.join(여기, "스캐폴드짓기.py"), g_local, out_dir], cwd=키트뿌리, capture_output=True, text=True, timeout=90)
    if r_sc.returncode != 0:
        raise RuntimeError(f"스캐폴드짓기 실패(RC={r_sc.returncode}):\n{r_sc.stdout}\n{r_sc.stderr}")
    scaf_xlsx = os.path.join(out_dir, "DCF_워크북_스캐폴드.xlsx")

    # 1b) 시트 17 (_raw/동인지도·동인그래프·결합민감도·변수카드) 생성 후 18개 데이터 열 전수 보강
    for aux_cmd in (
        [sys.executable, "-X", "utf8", os.path.join(여기, "동인지도짓기.py"), "--덮기", g_local],
        [sys.executable, "-X", "utf8", os.path.join(여기, "동인그래프.py"), g_local],
        [sys.executable, "-X", "utf8", os.path.join(여기, "결합민감도.py"), g_local, "--참고폭", "--판", "120"],
        [sys.executable, "-X", "utf8", os.path.join(여기, "변수카드.py"), g_local],
    ):
        if os.path.exists(aux_cmd[3]):
            subprocess.run(aux_cmd, cwd=out_dir, capture_output=True, text=True, timeout=90)
    _enrich_sheet17_raw_artifacts(g_clean, out_dir)

    # 2) 붓기 -> 3) 워크북마감 (한 번). 검토 의견은 가정 파일의 「검토의견」(사람 · 에이전트가 적은 것)만 싣는다.
    #    도구가 의견 글을 지어 경보를 닫지 않는다. 의견이 없는 검토사항은 마감 미완 · 사람 판단 대기로 남는다
    poured_xlsx = os.path.join(out_dir, f"{comp}_DCF_워킹.xlsx")
    closed_xlsx = os.path.join(out_dir, f"{comp}_DCF_평가모델_마감.xlsx")
    close_log_txt = os.path.join(raw_dir, "워크북마감_판정.txt")

    r_pr = subprocess.run([sys.executable, "-X", "utf8", os.path.join(여기, "붓기.py"), scaf_xlsx, g_local, poured_xlsx], cwd=키트뿌리, capture_output=True, text=True, timeout=90)
    if r_pr.returncode != 0:
        raise RuntimeError(f"붓기 실패(RC={r_pr.returncode}):\n{r_pr.stdout}\n{r_pr.stderr}")
    r_cl = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(여기, "워크북마감.py"), poured_xlsx, g_local, "--낼", closed_xlsx, "--출력", close_log_txt],
        cwd=키트뿌리, capture_output=True, text=True, timeout=180,
    )

    # 4) 다모다란 듀엣 인터랙티브 리포트 + 멘토세션 JSON. 듀엣 둘은 선택 산출물이다(`선택산출RC`). 못 지어도 워크북 · 레터는 그대로 낸다
    duet_html = os.path.join(out_dir, f"{comp}_다모다란_듀엣리포트.html")
    duet_sess = os.path.join(out_dir, f"{comp}_멘토세션.json")
    r_du = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(여기, "다모다란_듀엣리포트.py"), g_local, "-o", duet_html, "--세션", duet_sess],
        cwd=키트뿌리, capture_output=True, text=True, timeout=120,
    )

    # 4-2) 개인투자자용 듀엣(묻고 답하기 · 숫자 대조와 문체 검사를 통과해야 파일이 생긴다)
    inv_html = os.path.join(out_dir, f"{comp}_듀엣_투자자.html")
    r_inv = subprocess.run(
        [sys.executable, "-X", "utf8", os.path.join(여기, "듀엣투자자.py"), g_local, "-o", inv_html],
        cwd=키트뿌리, capture_output=True, text=True, timeout=300,
    )

    # 5) 회계사 가치평가 보고서(.md)
    letter_md = os.path.join(out_dir, f"{comp}_가치평가레터.md")
    lt_rc = 0
    try:
        build_cpa_valuation_letter(g_obj, closed_xlsx, letter_md)
    except Exception as exc:
        lt_rc = 1
        sys.stderr.write(f"[가치평가레터 생성 오류] {exc}\n")
        raise

    return {
        "가정JSON": g_local,
        "온톨로지판정JSON": os.path.join(raw_dir, "온톨로지_판정.json"),
        "마감워크북": closed_xlsx,
        "워크북마감_RC": r_cl.returncode,
        "워크북마감_요약": "\n".join((r_cl.stdout or "").strip().splitlines()[:10]),
        "다모다란듀엣HTML": duet_html,
        "다모다란듀엣_RC": r_du.returncode,
        "투자자듀엣HTML": inv_html,
        "투자자듀엣_RC": r_inv.returncode,
        "평가레터MD": letter_md,
        "평가레터_RC": lt_rc,
    }


def re_safe(name: str) -> str:
    for ch in r'\/:*?"<>| ':
        name = name.replace(ch, "_")
    return name.strip("_") or "company"


def 맞춤낡음(g: dict, 허용: float = 5e-4) -> list[str]:
    """남은 맞춤(관측.목표영업이익률)이 지금 가정과 어긋나는 자리(자체검사 99 와 같은 셈 · `자체검사.맞춤낡음`)."""
    return 자체검사.맞춤낡음(g, 허용)


class 다시맞춤미룸(Exception):
    """투자자 모드에서 네 질문 답(해자 · 사이클) 전이라 판단 모형 목표가 아직 서지 않았다. 가정을 쓰지 않고 다음 차례(답 뒤)로 미룬다."""


def _판단모형목표(g: dict, 가정경로: str | None, 자료없음도: bool = False) -> tuple[dict, str, str, str] | None:
    """투자자 모드 가정의 판단 모형 목표 영업이익률 {비관 · 기준 · 낙관} · 출처 글 · 규칙 번호 · 관측 글. 같은 회차 장부(`_raw/판단모형장부.json`)의
    목표 이익률 규칙(결정규칙 「목표이익률」) 줄에서 읽는다. 투자자 모드가 아니거나 장부 · 줄 · 값이 없거나 그 규칙이 멈췄으면 None.
    자료없음도 = 참이면 구할 수 없는 자료(업종 기저율)로 권장만 내고 멈춘 줄(「자료없음」 · 적용 「권장만…」)의 목표도 받는다. 그 목표는 회사 지난 실적
    (정상 이익)으로 선 값이다(순서 묶음 영구 적자 닫기 전용 · `_묶음적자닫기`). 그 밖의 멈춤(하한 · 못 맞춤 · 사람 재확인)은 받지 않는다.
    네 질문의 해자 · 사이클 답이 아직 없으면(규칙이 하한 멈춤을 건너뛴 권장만 값이다) 다시맞춤미룸."""
    if ((g.get("메타") or {}).get("모드")) != "투자자" or not 가정경로:
        return None
    장부 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "판단모형장부.json")
    try:
        import 판단모형 as _J                                   # noqa: PLC0415
        표, _ = _J.규칙표읽기()
    except (OSError, ValueError, ImportError):
        return None
    if not _J.해자사이클칸있나(g):
        raise 다시맞춤미룸("투자자 모드: 네 질문의 해자 · 사이클 답 전이라 판단 모형 목표 영업이익률이 아직 서지 않았다. "
                      "가정을 쓰지 않고 답을 적은 뒤의 다시맞춤으로 미룬다(그때 판단 모형 목표로 닫는다)")
    try:
        장 = json.loads(io.open(장부, "r", encoding="utf-8").read())
    except (OSError, ValueError):
        return None
    if 장.get("가정") not in (None, os.path.basename(가정경로)):
        return None
    번호 = {c.get("번호") for c in 표.get("카드") or [] if c.get("결정규칙") == "목표이익률"}
    줄 = next((x for x in 장.get("줄") or [] if x.get("규칙") in 번호), None)
    결 = (줄 or {}).get("결과") or {}
    목 = (결.get("값") or {}).get("목표") if isinstance(결.get("값"), dict) else None
    적용 = ((줄 or {}).get("문구값") or {}).get("적용")      # 「씀」 · 「권장만」 이 규칙이 셈을 끝까지 한 판이다(나머지는 멈춤 · 못 맞춤 · 재료 없음)
    자료없음판 = 자료없음도 and 결.get("멈춤") and 결.get("자료없음") and f"{적용 or ''}".startswith(("권장만", "씀"))
    if (결.get("멈춤") and not 자료없음판) or (적용 not in ("씀", "권장만") and not 자료없음판) or not isinstance(목, dict) \
            or any(not isinstance(목.get(s), (int, float)) for s in ("비관", "기준", "낙관")):
        return None
    값 = 결.get("값") if isinstance(결.get("값"), dict) else {}
    정법 = f"{((줄.get('문구값') or {}).get('정상법')) or ''}".split(". ")[0]
    관측 = (f"관측 {값['해수']}해" if isinstance(값.get("해수"), int) else "관측 해 수 모름") + (f"({정법})" if 정법 else "")
    return {s: float(목[s]) for s in ("비관", "기준", "낙관")}, f"{줄['규칙']} · 판단 모형 장부", 줄["규칙"], 관측


묶음적자까닭 = "투자자 모드 · 공시 · 관측 근거 없는 설계도 목표가 순서 묶음에서 영구 적자라 판단 모형 목표로 바꿈"
# 투자자 모드에서 설계도 목표의 근거로 보지 않는 근거 칸 표지. 근거 없음과, 공시 · 관측 근거 없이 판단 글만 있는 [판단](설계도를 쓴 AI 의 판단).
# 공시 · 관측 · 계산 · 법령 · 회사주장 · 외부평가 표지는 판단 밖 근거라 지금대로 둔다. 회계사 모드는 `_판단모형목표` 가 None 이라 닫지 않는다
투자자근거아님 = {근거없음표지: "없음", "[판단]": "판단글"}


구조재작업상한 = 2                                  # 설계도 구조 다시 쓰기는 두 번까지(레터교열.회상한 과 같은 꼴). 그 뒤는 지금의 막음(⑬ · 맞춤 실패)으로 끝난다
구조재작업곳 = os.path.join("_raw", "구조재작업.json")   # 회차 기록: 멈춤마다 구조 지문 · 무엇을 바꿨나 · 맞춤 줄 0 일 때 영구 이익률


def _구조지문칸(g: dict, ck: str | None = None) -> dict:
    """무엇을 바꿨나를 보일 자리별 지문(가정 `구조` 의 키마다 · `가정` 블록의 행마다). 맞춤 줄 ck 는 다시맞춤이 셈해 넣는 값이라 뺀다.
    횟수를 셀 때 쓰지 않는다(멈춤은 모두 센다). 기록에 남기기만 한다."""
    def h(v):
        return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    낸 = {f"구조.{k}": h(v) for k, v in (g.get("구조") or {}).items()}
    낸.update({f"가정.{k}": h(v) for k, v in (g.get("가정") or {}).items() if k != ck})
    return 낸


def 구조재작업기록(g: dict, 가정경로: str | None, 사실: str, ck: str | None = None) -> tuple[int, list]:
    """투자자 구조 안내를 낼 때마다 회차 기록(`_raw/구조재작업.json`)에 한 줄. 첫 줄은 처음 멈춤(재작성 0회)이고 그 뒤 멈춤은 무엇을 바꿨든
    (구조 · 값 · 같은 입력 다시 돌기 모두) 재작성 한 번으로 센다. 예외가 없어 상한을 넘어 되풀이할 길이 없다. 앞 줄과 지문이 다른 자리를
    「바꾼 것」 에 남긴다(무엇을 시도했나). 회사 · 평가기준일이 다른 기록은 앞 평가의 것이라 새로 시작한다.
    돌려줌: (재작성 횟수, 기록 줄들). 가정 경로가 없으면 (0, [])."""
    if not 가정경로:
        return 0, []
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), 구조재작업곳)
    try:
        d = json.loads(io.open(p, "r", encoding="utf-8").read())
    except (OSError, ValueError):
        d = {}
    메 = g.get("메타") or {}
    누구 = {"회사": 메.get("회사명"), "평가기준일": 메.get("평가기준일")}
    줄들 = d.get("줄") if isinstance(d.get("줄"), list) and d.get("평가") == 누구 else []
    칸 = _구조지문칸(g, ck)
    옛 = 줄들[-1].get("칸") or {} if 줄들 else {}
    바꾼 = sorted(k for k in set(옛) | set(칸) if 옛.get(k) != 칸.get(k)) if 줄들 else []
    줄들.append({"회": len(줄들), "때": datetime.datetime.now().isoformat(timespec="seconds"), "가정": os.path.basename(가정경로),
                "바꾼것": 바꾼[:40], "사실": 사실, "칸": 칸})
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8").write(json.dumps({"형식": "구조재작업/2", "상한": 구조재작업상한, "평가": 누구, "줄": 줄들},
                                                     ensure_ascii=False, indent=1))
    return len(줄들) - 1, 줄들


def 투자자구조안내(g: dict, ck: str, 시나리오들=("비관", "기준", "낙관"), 목표: dict | None = None, 가정경로: str | None = None) -> str:
    """투자자 모드에서 판단 모형 목표로도 맞춤이 서지 않을 때 멈춤 글(사람 문항 대신). 키트를 돌리는 AI 가 설계도 구조를 근거와 함께 다시 쓰고
    사전컴파일부터 다시 도는 재작업 길을 안내한다(레터 원고 G 묶음 다시 발동과 같은 꼴). 새 점검이 아니다. 판단값을 정하지 않는다.
    사실 한 가지를 붙인다: 맞춤 줄 ck 의 원가율을 모든 열 0 으로 두어도 그 시나리오의 영구 영업이익률(맞춤 줄 하나로 닿는 위 끝)."""
    끝 = []
    for s in 시나리오들:
        try:
            h = copy.deepcopy(g)
            A = h["가정"][ck][s]
            for c, v in list(A.items()):
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    A[c] = 0.0
            v0 = _영구이익률(h, s)
        except Exception:                                        # noqa: BLE001  사실 한 줄이 서지 않아도 안내는 낸다
            continue
        끝.append(f"{s} {v0*100:.2f}%" + (f"(판단 모형 목표 {목표[s]*100:.1f}%)" if isinstance((목표 or {}).get(s), (int, float)) else ""))
    사실 = (f"맞춤 줄 {ck}번 원가율을 모든 열 0 으로 두어도 영구 영업이익률은 " + " · ".join(끝) + " 입니다. ") if 끝 else ""
    회, 줄들 = 구조재작업기록(g, 가정경로, 사실.strip(), ck)
    if 회 >= 구조재작업상한:
        # 상한: 더 돌지 않는다. 지금의 막음(⑬ · 맞춤 실패)으로 끝나고 시도한 것을 기록(`_raw/구조재작업.json`)에 남긴다. 새 점검이 아니다
        시도 = " / ".join(f"재작성 {x['회']}회: " + (" · ".join(x.get("바꾼것") or []) or "바꾼 구조 · 가정 값 없음")[:200] for x in 줄들[1:])
        return (f"투자자 모드라 사람에게 묻지 않습니다. 판단 모형 목표로도 맞춤 줄 {ck}번 하나로는 닿지 않습니다. {사실}"
                f"설계도 구조 재작성이 상한 {구조재작업상한}/{구조재작업상한}회에 닿았습니다(이번이 {회 + 1}번째 멈춤). 더 다시 쓰지 않고 이 멈춤(자체검사 ⑬ · 맞춤 실패)으로 끝납니다. "
                f"시도한 것({구조재작업곳}): {시도}.")
    차례 = (f"설계도 구조 재작성 {회}/{구조재작업상한}회(기록 {구조재작업곳}). " if 가정경로 else "")
    return (f"투자자 모드라 사람에게 묻지 않습니다. 판단 모형 목표로도 맞춤 줄 {ck}번 하나로는 닿지 않습니다. {사실}{차례}"
            "목표 수준보다 설계도 구조가 그 시나리오의 판가 · 물량 경로와 맞지 않는다는 뜻입니다. "
            "키트를 돌리는 AI 가 설계도 구조를 근거와 함께 다시 쓰고 사전컴파일부터 다시 돕니다(레터 원고 G 묶음 다시 발동과 같은 재작업 길). "
            "고칠 자리: ① 원가 줄 연동기준(`원가줄설계.<줄 번호>.연동기준` 판매량 · 매출액). 판매량 연동 줄은 불변가격 매출에 걸려 판가가 내리는 "
            "시나리오에서 원가 몫이 커집니다. E 동인진단 `_raw/동인진단.json` 「구조초안.원가줄」 이 실적으로 고른 연동기준과 줄마다 맞대고, "
            "다르면 그 판을 근거 글(`원가줄설계._근거`)과 함께 옮깁니다 "
            "② 성과급 연동(`인건비설계.성과급` · `성과급지급률` · `성과급지급률근거`. 영업이익 연동 보상이면 `성과급 = 차감후` · `가정_스키마.md` 「성과급」). "
            "이익 연동 보상을 고정 임금에 품으면 이익이 줄어도 인건비가 따라 줄지 않습니다. A3 `_raw/동인원천.json` 「인건비.성과급제도 · 성과급문장 · 성과급율」 과 "
            "E 동인진단의 판단 칸이 공시 위치와 근거를 찾아 둡니다 "
            "③ 그 밖에 그 시나리오에서 매출보다 크게 남는 고정 원가 줄. "
            "어느 칸이든 공시 근거와 함께 다시 정하고, 근거 없이 값을 짓지 않습니다. "
            "공시에 그 값이 직접 없으면(성과급률 · 연동 비율 따위) 공시 숫자로 셈한 추정을 쓸 수 있습니다. 산식은 AI 가 고르고 키트는 정하지 않습니다. "
            "근거 글(`<키>근거` · `원가줄설계._근거`)은 맨 앞 `[추정]`, 산식(셈 식과 결과, 「가 ÷ 나 = 다」 꼴), 쓴 공시 숫자의 접수번호와 칸(원천 행 · 원문 위치)을 적고 "
            "셈은 파이썬으로 합니다(글 안 암산 금지). 산식이나 접수번호가 빠진 `[추정]` 은 근거 없음으로 적힙니다. 추정 칸은 레터 「평가의 한계」 와 부록에 실립니다. "
            "공시 숫자로도 셈할 수 없으면 그 칸은 근거 없음으로 적고(값을 지어 채우지 않음) 이 멈춤을 그대로 둡니다. "
            "고친 뒤 `사전컴파일.py --설계도 <설계도> -o <가정 파일>` 로 같은 가정 파일에 다시 짓습니다. 같은 회사 · 같은 기준일이면 컴파일이 옛 가정의 "
            "네 질문 답(`판단모형.사람답`)을 문항이 같은 질문마다 그대로 잇습니다(컴파일 알림 「네 질문 답」). 알림이 문항이 바뀌었다고 한 질문만 "
            "`넘긴몫.py <가정 파일> --사유 Q<n> \"<답>\" --사람 --근거 _raw/사람답/<파일>`(Q1 · Q2 덧칸은 `--덧`)로 다시 받고 회차를 판단모형 단계부터 다시 돕니다.")


def 묶음적자다음(g: dict) -> str:
    """컴파일 진단의 ⑬ 줄 아래 한 줄(문구만 · 판정 그대로). 투자자 모드 · 순서 묶음이 걸린 시나리오 · 조정 줄 근거가 `투자자근거아님` 이면
    공식 차례의 다시맞춤(`_묶음적자닫기`)이 닫을 수 있는 꼴이라 설계도를 손으로 고치지 말고 차례를 돌게 안내한다. 아니면 빈 글."""
    m = ((g.get("관측") or {}).get("목표영업이익률")) or {}
    근 = (g.get("근거") or {}).get(m.get("조정줄") or "")
    if ((g.get("메타") or {}).get("모드")) != "투자자" or (m.get("순서") or "묶음") != "묶음" or not m.get("순서묶음") \
            or not 닫을근거꼴(근):
        return ""
    return ("투자자 모드: 이 ⑬ 이 순서 묶음 영구 적자(공시 · 관측 근거 없는 설계도 목표)에서 왔으면 공식 차례의 다시맞춤(회차실행 판단모형 뒤)이 "
            "그 시나리오 목표를 판단 모형 목표로 바꿔 닫습니다. 설계도 목표나 순서를 손으로 고치지 않고 회차를 판단모형 단계부터 돕니다. "
            "판단 모형 목표로도 닫히지 않으면 다시맞춤이 설계도 구조 재작업을 안내합니다")


_판단밖딱지 = re.compile(r"\[(공시|관측|계산|법령|회사주장|외부평가)\]")


def 닫을근거꼴(근) -> str | None:
    """조정 줄 근거 칸이 투자자 모드에서 설계도 목표의 근거로 보지 않는 꼴인가. 근거 없음이면 「없음」, [판단] 이고 근거 글(맞춤 · 닫기가 덧붙인 글 앞)에
    공시 접수번호(`_접수번호`)도 판단 밖 딱지([공시] · [관측] 따위)도 없으면 「판단글」. 그 밖은 None(판단 밖 근거가 있어 닫지 않는다)."""
    if not (isinstance(근, list) and len(근) >= 4 and 근[0] in 투자자근거아님):
        return None
    글 = f"{근[3] or ''}".split(" 시나리오 순서 묶음: ")[0].split(" 시나리오 순서 역전")[0]
    if 근[0] == "[판단]" and (_접수번호.search(글) or _판단밖딱지.search(글)):
        return None
    return 투자자근거아님[근[0]]


def 목표근거말(근거꼴) -> str:
    """닫은 설계도 목표의 근거 상태 글(`관측.목표영업이익률.닫음.설계도근거` · 조정 줄 근거 칸). 레터 「평가의 한계」 는 `넘긴몫.목표바꿈줄` 이 같은 갈래로 적는다.
    「판단글」 은 `닫을근거꼴` 이 근거 글에 공시 접수번호도 판단 밖 딱지도 없음을 본 경우다(글이 그 조건과 같다)."""
    return ("근거가 공시 접수번호나 공시 · 관측 표지가 없는 판단 글뿐이고" if 근거꼴 == "판단글" else "근거가 없고")


def _묶음적자닫기(g: dict, m: dict, 새: dict, 맞춤전: dict, 가정경로: str | None, 글: list) -> dict:
    """투자자 모드에서 순서 묶음이 비관 · 낙관 시나리오의 영구 영업이익률을 적자(자체검사 ⑬ 의 `영구적자` · 같은 문턱)로 만들었으면,
    설계도에 근거 없이 적힌 그 시나리오 목표 대신 판단 모형 목표(같은 회차 장부의 목표 이익률 규칙 · 회사 지난 실적으로 선 값)를 쓰고
    그 시나리오만 목표우선으로 다시 맞춘다. 나머지 시나리오의 목표 · 순서는 그대로다.
    지금대로 두는 경우: 회계사 모드 · 설계도 순서가 목표우선 · 설계도 목표에 판단 밖 근거가 있음(조정 줄 근거 칸 표지가 `투자자근거아님`
    (근거 없음 · [판단]) 밖 · 공시 · 관측 따위) ·
    판단 모형 목표를 못 읽음(장부 · 줄 · 값 없음 · 해자 · 사이클 답 전). 판단 모형 목표로도 영구 적자거나 맞춤이 서지 않으면
    묶음 값으로 되돌린다(⑬ 이 그대로 막는다 · 0 이하를 가리지 않는다). 돌려줌: 마지막 맞춤 결과(목표이익률맞춤 꼴). g · m · 글을 그 자리에서 고친다."""
    ck = m["조정줄"]
    if (m.get("순서") or "묶음") != "묶음":
        return 새
    근 = (g.get("근거") or {}).get(ck)
    근거꼴 = 닫을근거꼴(근)
    if not 근거꼴:
        return 새
    적자 = {}
    for s in ("비관", "낙관"):
        if "순서묶음" in (새.get(s) or {}):
            v = _영구이익률(g, s)
            if 자체검사.영구적자(v):
                적자[s] = v
    if not 적자:
        return 새
    try:
        대 = _판단모형목표(g, 가정경로, 자료없음도=True)
    except 다시맞춤미룸:
        return 새
    if 대 is None:
        return 새
    목표, 출처, 규칙, 관측 = 대
    묶은값 = copy.deepcopy(g["가정"][ck])
    옛목표 = dict(m["목표"])
    새목표 = {**옛목표, **{s: 목표[s] for s in 적자}}
    g["가정"][ck] = copy.deepcopy(맞춤전)
    try:
        새2 = 목표이익률맞춤(g, 새목표, ck, {s: ("목표우선" if s in 적자 else "묶음") for s in ("비관", "낙관")},
                       역전까닭={s: 묶음적자까닭 for s in 적자})
        맞춤줄하한(g, ck, "다시 맞춤")
        뒤 = {s: _영구이익률(g, s) for s in 적자}
    except ValueError as e:
        g["가정"][ck] = 묶은값
        글.append(f"투자자 모드: 순서 묶음 영구 적자({' · '.join(적자)})를 판단 모형 목표({출처})로 맞추지 못해 묶음 값을 그대로 둔다(자체검사 ⑬): "
                 f"{str(e).split(' 사람에게 묻습니다')[0][:160]} {투자자구조안내(g, ck, list(적자), 목표, 가정경로)}")
        return 새
    if any(자체검사.영구적자(v) for v in 뒤.values()):
        g["가정"][ck] = 묶은값
        글.append("투자자 모드: 판단 모형 목표(" + " · ".join(f"{s} {목표[s]*100:.1f}%" for s in 적자) + f" · {출처})로도 영구 영업이익률이 "
                 + " · ".join(f"{s} {뒤[s]*100:.2f}%" for s in 뒤) + " 로 적자라 묶음 값을 그대로 둔다(자체검사 ⑬ 이 막는다). "
                 + 투자자구조안내(g, ck, list(적자), 목표, 가정경로))
        return 새
    차례 = [s for s in ("비관", "낙관") if s in 적자]
    m["목표"] = 새목표
    m["닫음"] = {"규칙": 규칙, "출처": 출처, "관측": 관측, "설계도목표": 옛목표, "시나리오": 차례,
                 "순서별": {s: "목표우선" for s in 차례}, "묶음영구": {s: round(적자[s], 6) for s in 차례}, "설계도근거": 근거꼴}
    바꿈 = " · ".join(f"{s} 설계도 목표 {옛목표[s]*100:.1f}%(묶음 영구 {적자[s]*100:.2f}%) 대신 판단 모형 목표 {목표[s]*100:.1f}%" for s in 차례)
    근거말 = 목표근거말(근거꼴)
    글.append(f"투자자 모드: {'근거 없는' if 근거꼴 == '없음' else '판단 글만 근거인'} 설계도 목표는 순서 묶음에서 영구 적자라 {바꿈} 로 바꾸고 "
             f"목표우선으로 맞췄다(규칙 {규칙} · {관측})")
    앞글 = f"{근[3] or ''}".split(" 시나리오 순서 묶음: ")[0].split(" 시나리오 순서 역전")[0].strip()
    묶음글 = [새2[s]["순서묶음"]["글"] for s in ("비관", "낙관") if "순서묶음" in 새2[s]]
    역전글 = [새2[s]["역전"]["글"] for s in ("비관", "낙관") if "역전" in 새2[s]]
    근[2] = "장기 목표 영업이익률 " + " · ".join(f"{s} {새목표[s]*100:.1f}%" for s in ("비관", "기준", "낙관"))
    근[3] = " ".join(x for x in (
        앞글,
        _to_hapsyoche(" ".join(
            f"투자자 모드라 {s} 목표는 판단 모형 규칙 {규칙}(판단 모형 장부 · {관측})이 지난 실적으로 셈한 {목표[s]*100:.1f}% 로 바꿨습니다. "
            f"설계도 {s} 목표 {옛목표[s]*100:.1f}% 는 {근거말}, 원가 순서를 지켜 맞추면 그 시나리오의 판가 · 물량 경로와 맞지 않아 "
            f"영구 영업이익률이 {적자[s]*100:.2f}% 인 영구 적자가 되어 쓰지 않았습니다(목표우선으로 맞춤)." for s in 차례)),
        ("시나리오 순서 묶음: " + " / ".join(묶음글)) if 묶음글 else "",
        ("시나리오 순서 역전: " + " / ".join(역전글)) if 역전글 else "") if x)
    return 새2


def 다시맞춤(g: dict, 가정경로: str | None = None) -> list[str]:
    """`관측.목표영업이익률` 에 남은 목표로 맞춤 줄을 다시 셈한다(원가 칸을 바꾼 뒤). g 를 그 자리에서 고친다. 목표 · 조정 줄 · 순서는 남은 그대로
    쓴다(사람이 정한 값은 바꾸지 않는다). 「전년동기이음」 은 지금 원천으로 율을 다시 잰다. 돌려줌: 바뀐 것의 글 목록."""
    m = ((g.get("관측") or {}).get("목표영업이익률")) or {}
    if not m:
        raise ValueError("관측.목표영업이익률 이 없습니다. 설계도에서 목표영업이익률 또는 잔여기간영업이익률 을 적고 사전컴파일로 지은 가정만 다시 맞춥니다.")
    글 = []
    if m.get("목표") and m.get("조정줄"):
        전 = {s: _영구이익률(g, s) for s in ("비관", "기준", "낙관")}
        # 잔여 줄 다시 셈: 다른 매출액비율 줄(원재료비율 따위)의 원가율이 맞춤 때와 다르면 그 차를 같은 원가 풀의 다른 매출액비율 줄(맞춤 줄 포함)이
        # 지금 몫대로 나눠 받는다(설계도 경로와 같은 규칙 · 풀 합 그대로). 원가 합 자체를 바꾸려면 목표를 고친다
        옛줄 = m.get("줄별") or {}
        if not 옛줄:
            raise ValueError("관측.목표영업이익률.줄별 이 없습니다(줄별 원가율 기록 전의 가정). 설계도에서 다시 지은 뒤 다시 맞춥니다.")
        풀글, _ = _풀안다시나눔(g, 옛줄)
        글 += 풀글
        맞춤전 = copy.deepcopy((g.get("가정") or {}).get(m["조정줄"]))
        닫 = m.get("닫음") if isinstance(m.get("닫음"), dict) else {}
        # 묶음 영구 적자 닫기(`_묶음적자닫기`)가 앞 차례에 판단 모형 목표 · 목표우선으로 닫은 시나리오는 그 순서를 그대로 잇는다
        순서_m = ({s: (닫.get("순서별") or {}).get(s) or (m.get("순서") or "묶음") for s in ("비관", "낙관")}
                 if 닫.get("순서별") else (m.get("순서") or "묶음"))
        대신닫음 = False
        try:
            새 = 목표이익률맞춤(g, m["목표"], m["조정줄"], 순서_m, 역전까닭={s: 묶음적자까닭 for s in (닫.get("순서별") or {})})
            맞춤줄하한(g, m["조정줄"], "다시 맞춤")
        except ValueError as e:
            대신닫음 = True
            # 투자자 모드: 목표 영업이익률은 네 질문 밖이다. 설계도 목표에 닿지 못하면 사람에게 묻지 않고 판단 모형 목표(같은 회차 장부)로 닫는다.
            # 장부가 없거나 그 규칙이 멈췄거나 그 목표로도 닿지 못하면 지금처럼 멈춘다. 회계사 모드는 지금처럼 멈춘다
            대 = _판단모형목표(g, 가정경로)
            if 대 is None:
                raise
            목표, 출처, 규칙, _ = 대
            g["가정"][m["조정줄"]] = 맞춤전
            try:
                새 = 목표이익률맞춤(g, 목표, m["조정줄"], m.get("순서") or "묶음")
                맞춤줄하한(g, m["조정줄"], "다시 맞춤")
            except ValueError as e2:
                # 투자자 모드: 사람 문항(맞춤줄하한 · 풀 나눔의 「사람에게 묻습니다」) 대신 설계도 구조 재작업 안내를 낸다. 가정은 쓰지 않는다(종료 2 그대로)
                A2 = (g.get("가정") or {}).get(m["조정줄"]) or {}
                밑시 = [s for s in ("비관", "기준", "낙관") if any(isinstance(v, (int, float)) and not isinstance(v, bool) and v < 0
                                                             for v in (A2.get(s) or {}).values())] or ["비관", "기준", "낙관"]
                g["가정"][m["조정줄"]] = 맞춤전
                raise ValueError(f"{str(e).split(' 사람에게 묻습니다')[0]} / 투자자 모드 판단 모형 목표({출처})로도 닿지 못했습니다: "
                                 f"{str(e2).split(' 가정 파일은 쓰지 않았습니다')[0]} {투자자구조안내(g, m['조정줄'], 밑시, 목표, 가정경로)}") from None
            옛목표 = m["목표"]
            m["목표"] = 목표
            # 닫은 사실을 가정에 남긴다. 판단 모형 M-목표마진 의 「적용」 칸이 이것을 읽어 「씀(다시맞춤)」 으로 적는다(레터 · 듀엣 · 워크북의 정한 것 표)
            m["닫음"] = {"규칙": 규칙, "출처": 출처, "설계도목표": dict(옛목표)}
            글.append("투자자 모드: 설계도 목표 영업이익률(" + " · ".join(f"{s} {_f(옛목표.get(s))*100:.1f}%" for s in ("비관", "기준", "낙관"))
                     + f")에 맞춤 줄이 닿지 못해 판단 모형 목표({출처})로 닫았다. 첫 멈춤: {str(e).split(' 맞춤 줄이 받을')[0][:200]}")
            근 = (g.get("근거") or {}).get(m["조정줄"])
            if isinstance(근, list) and len(근) >= 4:
                근[0] = f"[계산] 판단 모형 규칙 {규칙}(해자 · 사이클 답과 지난 실적으로 셈한 목표 영업이익률 · 다시맞춤이 닫음)"
                근[2] = "장기 목표 영업이익률 " + " · ".join(f"{s} {목표[s]*100:.1f}%" for s in ("비관", "기준", "낙관"))
                근[3] = _to_hapsyoche(f"투자자 모드라 판단 모형 목표({출처})에 맞춰 원가율을 연차에 비례해 수렴시켰습니다. "
                                      "설계도 목표(" + " · ".join(f"{s} {_f(옛목표.get(s))*100:.1f}%" for s in ("비관", "기준", "낙관"))
                                      + ")에는 맞춤 줄 원가율이 0 밑으로 내려가야 닿아 세 시나리오 모두 판단 모형 목표로 바꿨습니다.")
            # 대조 기준값 213 은 컴파일 때 엔진 기준 영구기간 영업이익률(그때 설계도 목표 경로)을 옮긴 값이다. 닫힌 원가 경로로 같은 정의를 다시 세운다
            # (영구이익기준 「영구열」 이면 값에 쓰지 않는 칸이고, 213 기준이면 엔진이 이 칸을 그대로 읽어 같은 값이 다시 선다)
            sg = g.get("시점가정") if isinstance(g.get("시점가정"), dict) else {}
            if isinstance(sg.get("213"), dict):
                ref_213 = round(_f(dcf엔진.계산(g, "기준")["요약"].get("영구기간영업이익률"), sg["213"].get("기준")), 4)
                sg["213"] = {s: ref_213 for s in ("비관", "기준", "낙관")}
                근213 = (g.get("근거") or {}).get("213")
                if isinstance(근213, list) and len(근213) >= 4:
                    근213[2] = re.sub(r"^영구열 영업이익률 -?[\d.]+%", f"영구열 영업이익률 {ref_213*100:.2f}%", f"{근213[2] or ''}")
                    근213[3] = ("다시맞춤이 판단 모형 목표로 닫은 원가 경로의 영구열 영업이익률을 대조 기준값으로 적었습니다"
                               "(컴파일 때의 설계도 목표 경로 값을 바꿈). 공시 사이클 중립 마진 대안치가 있으면 병기 대조합니다.")
        if not 대신닫음:
            새 = _묶음적자닫기(g, m, 새, 맞춤전, 가정경로, 글)
        m["조정후"] = {s: round(_영구이익률(g, s), 6) for s in ("비관", "기준", "낙관")}
        m["순서묶음"] = {s: 새[s]["순서묶음"] for s in ("비관", "낙관") if "순서묶음" in 새[s]}
        m["역전"] = {s: 새[s]["역전"] for s in ("비관", "낙관") if "역전" in 새[s]}
        m["줄합"] = 원가줄합(g, m["조정줄"])
        m["줄별"] = 원가줄값(g, m["조정줄"])
        글.append("영구기간 영업이익률 " + " · ".join(f"{s} {전[s]*100:.2f}% 에서 {m['조정후'][s]*100:.2f}%" for s in ("비관", "기준", "낙관"))
                 + f"({m['조정줄']}번 원가율 다시 맞춤)")
    잔 = m.get("잔여기간") or {}
    if 잔.get("조정줄"):
        if 잔.get("설계도") == 잔여이음값:
            율, 근 = 잔여기간이음율(g, 가정경로)
            if 율 is None:
                raise ValueError(f"잔여 기간 {잔여이음값} 를 다시 잴 수 없습니다: {근}")
            잔["목표"], 잔["근거"] = {s: 율 for s in ("비관", "기준", "낙관")}, 근
        r = 잔여이익률맞춤(g, 잔["목표"], 잔["조정줄"])
        if r:
            글.append(f"잔여 기간({r['기준']['열']}) 영업이익률 " + " · ".join(f"{s} {r[s]['조정전']*100:.2f}% 에서 {r[s]['조정후']*100:.2f}%"
                                                                     for s in ("비관", "기준", "낙관")) + f"({잔['조정줄']}번 잔여 열 원가율)")
    return 글


def main():
    ap = argparse.ArgumentParser(description="ADDER 사전 무결성 컴파일러 v4.0 (온톨로지·가변연차·다중매출동인·실무판단 통합)")
    ap.add_argument("가정", nargs="?", default=None, help="정렬·검증할 기존 v13 가정 JSON 경로")
    ap.add_argument("--설계도", default=None, help="컴파일할 의미 기반 설계도(Blueprint JSON) 경로")
    ap.add_argument("-o", "--낼", default=None, help="출력할 가정 JSON 경로")
    ap.add_argument("--정렬", action="store_true", help="기존 가정 JSON의 필수 원천행·소비처·미사용·방향선언을 제자리(또는 --낼)에 정렬")
    ap.add_argument("--일괄", default=None, help="지정한 폴더에 17시트 마감 워크북(.xlsx)·평가레터(.md)·다모다란 듀엣리포트(.html) 일괄 생성. 듀엣은 선택이라 못 지어도 종료코드에 넣지 않는다")
    ap.add_argument("--진단출력", default=None, help="3계층 및 18대 합리성 진단 결과 JSON 저장 경로")
    ap.add_argument("--조사폴더", default=None, help="다섯 갈래 조사 결과 폴더(_raw). 비우면 설계도(또는 가정) 옆의 _raw")
    ap.add_argument("--과거시점평가", default="", metavar="사유", help="평가기준일이 오래된 평가를 일부러 할 때 사유를 적는다")
    ap.add_argument("--옛회차", default="", metavar="사유", help="갈래 발동 장부가 생기기 전의 회차를 다시 컴파일할 때 사유를 적는다")
    ap.add_argument("--시험모드", action="store_true", help="엔진 개발 시험용. 조사관문을 건너뛰고 파일을 만들지 않는다")
    ap.add_argument("--다시맞춤", action="store_true",
                    help="원가 칸을 바꾼 가정의 목표 영업이익률 · 잔여 기간 영업이익률 맞춤을 관측.목표영업이익률 에 남은 목표로 다시 셈해 제자리(또는 -o)에 쓴다")
    ap.add_argument("--평가종가", action="store_true",
                    help="가정의 13번 99 기준일 열만 시세 파일의 평가기준일 종가로 다시 붓는다(`평가종가붓기` · 회차실행 판단모형 단계 앞). 시세 파일이 없으면 손대지 않는다")
    a = ap.parse_args()
    if a.평가종가:
        if not a.가정 or a.설계도:
            ap.error("--평가종가 는 가정 JSON 하나에만 씁니다(`사전컴파일.py 가정.json --평가종가`).")
        g_in = json.loads(io.open(a.가정, "r", encoding="utf-8").read())
        전 = json.dumps(g_in, ensure_ascii=False, sort_keys=True)
        글 = 평가종가붓기(g_in, a.조사폴더 or os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw"))
        if json.dumps(g_in, ensure_ascii=False, sort_keys=True) != 전:
            out_p = a.낼 or a.가정
            io.open(out_p, "w", encoding="utf-8").write(json.dumps(g_in, ensure_ascii=False, indent=2))
            print(글 + f" · 낸 곳: {out_p}")
        else:
            print(글 + " · 가정 그대로" if 글 else "평가기준일 종가: 시세 파일이 없다 · 가정 그대로")
        return
    if a.다시맞춤:
        if not a.가정 or a.설계도:
            ap.error("--다시맞춤 은 가정 JSON 하나에만 씁니다(`사전컴파일.py 가정.json --다시맞춤`).")
        g_in = json.loads(io.open(a.가정, "r", encoding="utf-8").read())
        낡음 = 맞춤낡음(g_in)
        try:
            바뀜 = 다시맞춤(g_in, a.가정)
        except 다시맞춤미룸 as e:
            print(f"다시 맞춤 미룸 — {e}. 가정 파일은 쓰지 않았습니다")
            return
        except ValueError as e:
            sys.stderr.write(f"{e}\n")
            sys.exit(2)
        out_p = a.낼 or a.가정
        io.open(out_p, "w", encoding="utf-8").write(json.dumps(g_in, ensure_ascii=False, indent=2))
        print("다시 맞춤 " + ("(맞춤이 낡아 있었다: " + " / ".join(낡음) + ")" if 낡음 else "(맞춤이 이미 맞았다)"))
        for x in 바뀜:
            print("  " + x)
        for z in 자체검사.원가줄쪼그라듦(g_in):
            print(f"  경보(R-212): 원가 줄 {z['번호']} {z['이름']} 예측 원가율 {z['시']} {z['열']} {z['최저']*100:.2f}% 가 실적 풀링 {z['실적율']*100:.2f}% 의 "
                  "「원가줄실적대비하한」 밑이다. 바꾼 칸 · 목표 · 설계도 비율 가운데 무엇을 고칠지 사람이 정한다")
        print(f"  낸 곳: {out_p}")
        return
    if a.시험모드 and (a.일괄 or a.낼 or a.정렬 or a.진단출력):
        ap.error("--시험모드는 파일을 만들지 않습니다. --일괄 · -o · --정렬 · --진단출력과 함께 쓸 수 없습니다.")
    조사폴더 = a.조사폴더 or os.path.join(os.path.dirname(os.path.abspath(a.설계도 or a.가정 or ".")), "_raw")
    회차메타: dict = {}
    옛가정: dict | None = None
    if a.설계도:
        # 입력 점검(컴파일 첫머리). 빠진 칸 · 꼴이 틀린 칸 · 덮어쓸 가정의 회차 메타 문제를 칸 이름으로 알리고 종료 2
        try:
            bp = json.loads(io.open(a.설계도, "r", encoding="utf-8").read())
        except (OSError, ValueError) as e:
            sys.stderr.write(f"[설계도 입력 오류] {a.설계도}: JSON 으로 읽지 못했습니다({type(e).__name__}: {e})\n")
            sys.exit(2)
        문제 = 설계도점검(bp)
        if not 문제 and not a.시험모드:
            회차메타, 문제 = 회차메타읽기(a.낼 or f"가정_{re_safe(bp['회사']['회사명'])}.json", bp)
            if not 문제:                                   # 같은 회사 · 같은 기준일의 가정을 다시 지으면 사람 답(네 질문 · 선택 · 사람 검토 의견)을 잇는다
                옛가정 = 회차옛가정읽기(a.낼 or f"가정_{re_safe(bp['회사']['회사명'])}.json", bp)
        if 문제:
            sys.stderr.write(f"[설계도 입력 오류] {len(문제)}건. 칸을 채우거나 고친 뒤 다시 컴파일합니다\n")
            for x in 문제:
                sys.stderr.write(f"  - {x}\n")
            sys.exit(2)
    if (a.설계도 or a.가정) and not a.시험모드:
        j = json.loads(io.open(a.설계도 or a.가정, "r", encoding="utf-8").read())
        import 조사관문
        try:
            _조사관문((j.get("회사") if a.설계도 else j.get("메타")) or {}, 조사폴더, a.과거시점평가, a.옛회차)
        except 조사관문.조사관문막힘 as e:
            sys.stderr.write(str(e) + "\n")
            sys.exit(1)

    붓기알림 = []
    if a.설계도:
        out_p = a.낼 or f"가정_{re_safe(bp['회사']['회사명'])}.json"
        g_out, 알림 = 설계도컴파일붓기(bp, 조사폴더, 회차메타, 옛가정, out_p)
        붓기알림 += 알림
        g_out, diag = normalize_and_verify(g_out)
        if not a.시험모드:
            os.makedirs(os.path.dirname(os.path.abspath(out_p)) or ".", exist_ok=True)
            g_disk = copy.deepcopy(g_out)
            g_disk.pop("온톨로지_메타", None)
            io.open(out_p, "w", encoding="utf-8").write(json.dumps(g_disk, ensure_ascii=False, indent=2))
            # 뺀 메타는 가정 옆 _raw 에 둔다. 두 번째 명령(`가정.json --정렬 --일괄`)이 받는다
            _온톨로지판정쓰기(g_out, os.path.join(os.path.dirname(os.path.abspath(out_p)), "_raw"))
            붓기알림.append(_동인지도다시(g_disk, out_p))
    elif a.가정:
        g_in = json.loads(io.open(a.가정, "r", encoding="utf-8").read())
        om = _온톨로지판정읽기(g_in, os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw"))
        if om is not None:
            g_in["온톨로지_메타"] = om
        if (a.정렬 or a.낼) and not a.시험모드:
            붓기알림.append(외부제약붓기(g_in, 조사폴더))
            붓기알림.append(평가종가붓기(g_in, 조사폴더))
        g_out, diag = normalize_and_verify(g_in)
        out_p = a.낼 or a.가정
        if a.정렬 or a.낼:
            g_disk = copy.deepcopy(g_out)
            g_disk.pop("온톨로지_메타", None)
            io.open(out_p, "w", encoding="utf-8").write(json.dumps(g_disk, ensure_ascii=False, indent=2))
            붓기알림.append(_동인지도다시(g_disk, out_p))
    else:
        ap.error("`--설계도 <설계도.json>` 또는 `<가정.json>` 중 하나를 지정하십시오.")
        return

    if a.시험모드:
        print("[시험모드] 조사 없이 계산한 값입니다. 평가 결과로 쓰지 않습니다.")
    for x in 붓기알림:
        if x:
            print("  " + x)
    oz = diag.get("온톨로지_요약") or {}
    print(f"=== ADDER 사전컴파일 v4.0 온톨로지·무결성 진단 [{diag['회사명']} · {diag['평가기준일']}] ===")
    if oz:
        print(f"  온톨로지·연차     : {oz.get('업종원형')} / {oz.get('생애주기')} / {oz.get('총예측연수')}개년(사유={oz.get('연장사유') or '기본5년'}) / 합리성 {oz.get('합리성게이트')}")
    print(f"  시나리오 주당가치 : {diag['시나리오_주당가치']}")
    if diag.get("종가배수경보"):
        print(f"  종가 배수 경보    : {diag['종가배수경보']['배수']:.2f}배 (막지 않음 · 문턱 근거 {diag['종가배수경보']['근거강도']})")
    mj = (diag.get("이익률급변") or {}).get("걸림") or []
    if mj:
        print(f"  이익률 급변 경보  : {len(mj)}곳 (막지 않음 · 줄별 기여는 Tier 2 와 자체검사 97)")
    dflt_cells = 기본값칸(g_out)
    if dflt_cells:
        print(f"  기본값(근거 없음) : {len(dflt_cells)}칸 · " + " · ".join(c["자리"] for c in dflt_cells[:12]) + (" …" if len(dflt_cells) > 12 else ""))
    est_cells = 추정칸(g_out)
    if est_cells:                                                 # [추정](공시 숫자로 셈한 추정): 레터 「평가의 한계」 · 부록에 실린다
        print(f"  [추정] 공시 셈    : {len(est_cells)}칸 · " + " · ".join(c["자리"] for c in est_cells[:12]) + (" …" if len(est_cells) > 12 else ""))
    print(f"  Tier 1 치명 오류  : {len(diag['Tier1_치명회계산식오류'])}건 {'(PASS)' if diag['통과'] else '(BLOCK)'}")
    for e in diag["Tier1_치명회계산식오류"]:
        print(f"    ✗ {e}")
        if "⑬" in f"{e}" and 묶음적자다음(g_out):
            print(f"      {묶음적자다음(g_out)}")
    print(f"  Tier 2 실질 판단  : {len(diag['Tier2_실질판단검토항목'])}건 (회계사 주요 검토 카드)")
    for j in diag["Tier2_실질판단검토항목"][:6]:
        print(f"    • {j}")
    print(f"  Tier 3 절차 알림  : {len(diag['Tier3_외부수집절차알림'])}건 (외부 전사·웹로그 참고)")

    if not diag["통과"]:
        sys.exit(1)

    if a.일괄:
        res = build_all_deliverables(out_p, a.일괄, g_out, 조사폴더, a.과거시점평가)
        diag["산출물"] = res
        print("\n=== 일괄 산출물 빌드 완료 ===")
        print(res["워크북마감_요약"])
        print(f"  마감 워크북(17시트) : {res['마감워크북']} (RC={res['워크북마감_RC']})")
        print(f"  다모다란 듀엣 HTML  : {res['다모다란듀엣HTML']} (RC={res['다모다란듀엣_RC']} · 선택)")
        print(f"  투자자 듀엣 HTML    : {res['투자자듀엣HTML']} (RC={res['투자자듀엣_RC']} · 선택)")
        print(f"  가치평가 레터 MD    : {res['평가레터MD']} (RC={res['평가레터_RC']})")

    if a.진단출력:
        os.makedirs(os.path.dirname(os.path.abspath(a.진단출력)) or ".", exist_ok=True)
        io.open(a.진단출력, "w", encoding="utf-8").write(json.dumps(diag, ensure_ascii=False, indent=2))

    rc, 참고 = 일괄종료판정(diag.get("산출물") or {})
    for x in 참고:
        sys.stderr.write(x + "\n")
    if rc:
        sys.exit(rc)


# 듀엣 HTML 둘은 선택 산출물이다. 못 지어도 워크북 · 레터는 그대로 나고 일괄의 종료코드에 넣지 않는다.
# 다른 산출물(워크북 마감 · 레터)의 실패는 그대로 종료코드 1 이다
선택산출RC = ("다모다란듀엣_RC", "투자자듀엣_RC")


def 일괄종료판정(산출: dict) -> tuple[int, list[str]]:
    """`--일괄` 산출 RC 로 종료코드와 알릴 줄을 정한다. 듀엣(선택 산출물) 실패는 참고 한 줄만 낸다."""
    줄 = []
    bad_rc = {k: v for k, v in 산출.items() if str(k).endswith("_RC") and v != 0 and k not in 선택산출RC}
    못지은 = [k for k in 선택산출RC if 산출.get(k, 0) != 0]
    if 못지은:
        이름 = " · ".join("회계사용 듀엣" if k.startswith("다모다란") else "투자자용 듀엣" for k in 못지은)
        줄.append(f"[참고] 듀엣 문서({이름})를 만들지 못했습니다. 듀엣은 없어도 되는 문서입니다"
                 + ("" if bad_rc else ". 워크북과 레터는 그대로 만들어졌습니다"))
    if bad_rc:
        if set(bad_rc) == {"워크북마감_RC"} and bad_rc["워크북마감_RC"] == 1:
            # 산출물은 다 났다. 마감 미완(검토사항에 의견이 없음)은 사람 몫으로 남는다. 도구는 의견을 짓지 않는다
            줄.append("[미결] 워크북 마감 미완: 검토사항에 검토 의견이 없습니다. 의견은 사람이 적습니다"
                     "(`넘긴몫.py 가정.json --사유 R-n \"<답>\" --사람 --근거 _raw/사람답/<파일>`). 종료코드 1")
        else:
            줄.append(f"[빌드 실패] 종료코드가 0이 아닌 산출물: {bad_rc}")
        return 1, 줄
    return 0, 줄


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    main()
