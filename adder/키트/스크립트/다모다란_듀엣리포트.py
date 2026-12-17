# -*- coding: utf-8 -*-
"""다모다란_듀엣리포트  ·  Claude Duet × ADDER 다모다란 방법론(Narrative & Numbers) 6단계 대화형 멘토 세션 및 인터랙티브 시각 리포트 생성기.

쓰는 법:
    python -X utf8 스크립트/다모다란_듀엣리포트.py 가정.json [-o 듀엣리포트.html] [--세션 _raw/멘토세션.json] [--종가 16500]

설계 원칙:
  1. 계산은 파이썬 엔진만 한다: 브라우저는 어림셈 수식을 계산하지 않고, 파이썬 `dcf엔진.계산()`이 미리 산출한
     125개(5 × 5 × 5) 정밀 격자와 3대 시나리오(비관·기준·낙관) 장부 값만 조회한다.
  2. 투자권유 금지어 0건: `레터인터랙티브.py`와 동일하게 목표주가·적정가치·저평가·고평가·매수·매도·상승여력 표현을 쓰지 않는다.
  3. 인물 사칭 금지: 지어낸 1인칭 발언 대신 '다모다란 방법론(Narrative & Numbers · 3P 프레임워크) 기반 멘토'로 표기한다.
  4. 사람이 최종 결정: 각 단계는 관측 수치·반문·체크포인트만 제시하고 회계사가 직접 서명(Sign-off)한다.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import html
import importlib
import io
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

import dcf엔진  # noqa: E402
import 안정성장  # noqa: E402
import 자체검사  # noqa: E402
try:
    import 온톨로지_하네스  # noqa: E402
except Exception:
    온톨로지_하네스 = None

import 주식감각  # noqa: E402

민감도엔진 = importlib.import_module("엔진.민감도")
엔진wacc = importlib.import_module("엔진.wacc")

금지어 = (
    "적정가치", "적정 가치", "목표주가", "목표 주가", "저평가", "고평가",
    "매수", "매도", "상승 확률", "상승확률", "상승 여력", "상승여력",
    "upside", "Upside", "UPSIDE", "Overvalued", "Undervalued", "경고등", "과열",
)


def _fmt_pps(v, unit_pps: str) -> str:
    fv = float(v or 0.0)
    u = (unit_pps or "원").strip()
    if u in ("원", "엔", "KRW", "JPY"):
        return f"{fv:,.0f}{u}"
    return f"{fv:,.2f}{u}"


def _num(v, default=0.0):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else default


def _hash_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:16]


def _extract_market_price(g: dict, base_pps: float, cli_price: float | None) -> tuple[float | None, str]:
    if isinstance(cli_price, (int, float)) and cli_price > 0:
        return float(cli_price), "입력 기준가"
    try:
        h99 = 민감도엔진.종가(g)
        if isinstance(h99, (int, float)) and not isinstance(h99, bool) and h99 > 0:
            return float(h99), "평가기준일 종가·H-099"
    except Exception as exc:
        sys.stderr.write(f"[경고] 평가기준일 종가(H-099) 조회 건너뜀: {exc}\n")
    obs = g.get("관측") or {}
    for k in ("기준일종가", "종가", "주가", "현재주가"):
        v = obs.get(k)
        if isinstance(v, (int, float)) and v > 0:
            return float(v), f"관측.{k}"
        if isinstance(v, dict) and isinstance(v.get("값"), (int, float)) and v["값"] > 0:
            return float(v["값"]), f"관측.{k}"
    # 종가가 없으면 지어내지 않는다. 종가에 기대는 비교 · 역산은 「확인 불가」 로 둔다
    return None, "종가 없음"


def _perturb_and_run(base_g: dict, rf_shift: float, g_shift: float, margin_shift: float) -> dict:
    g2 = copy.deepcopy(base_g)
    # 1) 무위험이자율 이동. 엔진이 읽는 입력 키를 움직인다(직접: Rf · 부도스프레드차감: 국채수익률. 엔진 wacc.무위험이자율키)
    rf_key = 엔진wacc.무위험이자율키(g2)
    wacc_blk = g2.get("WACC") or {}
    for pk in ("예측기간", "영구기간"):
        if isinstance(wacc_blk.get(pk), dict) and isinstance(wacc_blk[pk].get(rf_key), (int, float)):
            wacc_blk[pk][rf_key] = max(0.002, float(wacc_blk[pk][rf_key]) + rf_shift)
    # 2) 영구성장률: 영구기간 물량 · 물가연동 원가 · 임금까지 함께 옮기는 공식 손잡이를 쓴다
    if abs(g_shift) > 1e-12:
        g2 = 온톨로지_하네스.shift_terminal_growth(g2, g_shift)
    sg = g2.setdefault("시점가정", {})
    # 3) Terminal operating margin shift via official 엔진.민감도 handle (supports both 영구열 & 입력 A-213)
    if abs(margin_shift) > 1e-12:
        try:
            hm = 민감도엔진.손잡이풀기("영구이익률", g2)
            g2 = 민감도엔진.움직이기(g2, dict(hm, 방식="가산"), margin_shift, "기준")
        except Exception as exc:
            sys.stderr.write(f"[경고] 영구이익률 공식 손잡이 적용 실패({exc})에서 A-213 폴백 시도\n")
            if "213" in sg:
                if isinstance(sg["213"], dict) and isinstance(sg["213"].get("기준"), (int, float)):
                    sg["213"]["기준"] = max(0.01, min(0.65, float(sg["213"]["기준"]) + margin_shift))
                elif isinstance(sg["213"], (int, float)):
                    sg["213"] = max(0.01, min(0.65, float(sg["213"]) + margin_shift))
    R = dcf엔진.계산(g2, "기준")
    y = R["요약"]
    return {
        "pps": round(_num(y.get("주당가치")), 1),
        "ev": round(_num(y.get("영업가치")), 1),
        "eq": round(_num(y.get("주주가치")), 1),
        "wacc": round(_num(y.get("예측기간WACC")) * 100, 2),
        "tv_wacc": round(_num(y.get("영구기간WACC")) * 100, 2),
        "tv_g": round(_num(y.get("영구성장률")) * 100, 2),
        "tv_margin": round(_num(y.get("영구기간영업이익률")) * 100, 2),
        "tv_share": round(_num(y.get("영구가치비중")) * 100, 1),
        "reinv": round(_num(y.get("재투자율")) * 100, 1),
    }



def _build_ontology_panel(g_path: str, g: dict, R_base: dict) -> dict:
    p_blk = g.get("기간") or {}
    n_det = int(_num(p_blk.get("상세추정연수"), 5))
    n_fd = int(_num(p_blk.get("수렴연수"), 0))
    tot_y = n_det + n_fd
    reason_cd = p_blk.get("연장사유") or ("기본5년" if tot_y <= 5 else "사이클완결")
    sg = g.get("시점가정") or {}
    p249 = sg.get("249")
    p250 = sg.get("250")
    pps_5y = _num(p249.get("기준") if isinstance(p249, dict) else p249, _num(R_base["요약"].get("주당가치")))
    pps_ext = _num(p250.get("기준") if isinstance(p250, dict) else p250, _num(R_base["요약"].get("주당가치")))
    ext_diff_pct = round(((pps_ext - pps_5y) / pps_5y * 100.0) if (tot_y > 5 and pps_5y > 0) else 0.0, 2)

    # Extract granular stream summary from 4.Sales
    s4 = R_base.get("4.Sales") or {}
    f_cols = [k for k in (R_base["2.DCF"].get("11") or {}).keys() if k.endswith("E")]
    h_cols = [k for k in (R_base["2.DCF"].get("11") or {}).keys() if not k.endswith("E") and k != "TV"]
    p_last = h_cols[-1] if h_cols else ""
    f_last = f_cols[-1] if f_cols else ""
    seg_rows_map = {1: "13", 2: "21", 3: "27", 4: "33", 5: "39", 6: "44"}
    streams = []
    for s_decl in ((g.get("구조") or {}).get("매출구분") or []):
        sno = int(s_decl["번호"])
        rk = seg_rows_map.get(sno, "13")
        r_dict = s4.get(rk) or {}
        v0 = round(_num(r_dict.get(p_last)), 1)
        v1 = round(_num(r_dict.get(f_last)), 1)
        mode_lbl = "증가율(물량·단가)"
        if s_decl.get("경로") == "수준":
            vc = s_decl.get("판매량산정", "직접")
            if vc == "능력":
                mode_lbl = f"설비능력×가동률({s_decl.get('판매량단위','')})"
            elif vc == "저량":
                mode_lbl = "수주잔고×소진율" if s_decl.get("판매량꼴") != "저량" else f"저량×단위매출({s_decl.get('판매량단위','')})"
            else:
                mode_lbl = f"직접 P×Q({s_decl.get('판매량단위','')})"
        if isinstance(s_decl.get("수명"), dict):
            mode_lbl += f" · 수명만료 {s_decl['수명'].get('만료연도')}년"
        streams.append({"no": sno, "name": s_decl.get("이름", f"구분{sno}"), "mode": mode_lbl, "rev_base": v0, "rev_end": v1})

    # Load _raw/온톨로지_판정.json if available, else compute via 온톨로지_하네스
    ont_dir = os.path.join(os.path.dirname(os.path.abspath(g_path)), "_raw")
    ont_p = os.path.join(ont_dir, "온톨로지_판정.json")
    rep = {}
    if os.path.exists(ont_p):
        try:
            raw_om = json.loads(io.open(ont_p, "r", encoding="utf-8").read())
            rep = raw_om.get("합리성판정") or {}
        except Exception:
            rep = {}
    if not rep and 온톨로지_하네스 is not None:
        try:
            ont_cls = {
                "업종원형": "A2_조립_팹리스_장비",
                "ADDER원형명": (g.get("메타") or {}).get("원형", "일반 사업"),
                "생애주기코드": "L4_성숙성장_해자유지기",
                "ADDER생애주기": ((g.get("메타") or {}).get("생애주기") or {}).get("단계", "성숙기"),
                "보조표지": 온톨로지_하네스.보조표지로(((g.get("메타") or {}).get("생애주기") or {}).get("덧표지")),
                "해자등급": "Tier1_일반해자",
                "해자스프레드기준": 온톨로지_하네스.MOAT_SPREAD_BANDS["Tier1_일반해자"],
            }
            hz_cls = {
                "상세추정연수": n_det, "수렴연수": n_fd, "총예측연수": tot_y,
                "연장여부": tot_y > 5, "연장사유코드": p_blk.get("연장사유"),
                "연도별WACC사용": (((g.get("구조") or {}).get("할인") or {}).get("연도별WACC") == "사용"),
                "판정근거": "사업 사이클 완결 기준 추정창",
            }
            sh5 = 온톨로지_하네스.compute_5yr_shadow_pps(g, dcf엔진)
            fr2d = 온톨로지_하네스.compute_2d_market_breakeven_frontier(g, dcf엔진)
            rep = 온톨로지_하네스.evaluate_18_rationality_gates(g, ont_cls, hz_cls, sh5, fr2d, dcf엔진)
        except Exception:
            rep = {}

    ont_c = rep.get("온톨로지분류") or {}
    hz_c = rep.get("예측기간판정") or {}
    fr_c = rep.get("시장내재_2차원프런티어") or {}
    gates = rep.get("합리성게이트_18") or []
    # Scrub any forbidden advisory words if ever present
    clean_gates = []
    for gt in gates:
        g_str = json.dumps(gt, ensure_ascii=False)
        for bad in 금지어:
            g_str = g_str.replace(bad, "가치차이")
        g_str = g_str.replace("->", " · ").replace("→", " · ").replace("—", " · ")
        clean_gates.append(json.loads(g_str))

    return {
        "archetype": ont_c.get("ADDER원형명") or (g.get("메타") or {}).get("원형") or "일반 사업",
        "archetype_code": ont_c.get("업종원형") or "표준 원형",
        "moat_tier": (ont_c.get("해자등급") or "Tier1_일반해자").replace("_", " "),
        "n_detail": n_det,
        "n_fade": n_fd,
        "total_years": tot_y,
        "horizon_reason_code": reason_cd,
        "horizon_rationale": (hz_c.get("판정근거") or f"{tot_y}개년 추정창 적용").replace("->", " · ").replace("—", " · "),
        "pps_5yr_unextended": round(pps_5y, 2),
        "pps_extended": round(pps_ext, 2),
        "ext_diff_pct": ext_diff_pct,
        "yearly_wacc": (((g.get("구조") or {}).get("할인") or {}).get("연도별WACC") == "사용"),
        "streams": streams,
        "p_last": p_last,
        "f_last": f_last,
        "frontier_2d": {
            "base_cagr": fr_c.get("기준_매출CAGR_pct"),
            "base_opm": fr_c.get("기준_영구영업이익률_pct"),
            "imp_opm": fr_c.get("기준가_고정성장시_내재영업이익률_pct"),
            "imp_cagr": fr_c.get("기준가_고정마진시_내재매출CAGR_pct"),
            "pairs": fr_c.get("손익분기_등가곡선") or [],
        },
        "gates": clean_gates,
        "pass_cnt": sum(1 for x in clean_gates if x.get("판정") == "통과"),
        "total_gates": len(clean_gates),
    }


def _cycle_stats(g_path: str) -> dict | None:
    """사전컴파일이 _raw에 남긴 과거 업황 사이클 통계(없으면 None)."""
    p = os.path.join(os.path.dirname(os.path.abspath(g_path)), "_raw", "온톨로지_판정.json")
    if not os.path.exists(p):
        return None
    m = json.loads(io.open(p, "r", encoding="utf-8").read())
    return (m.get("분류") or {}).get("과거사이클통계")


def _review_notes(g_path: str) -> list:
    """합리성 점검에서 「검토」로 남은 항목의 소명 문장."""
    p = os.path.join(os.path.dirname(os.path.abspath(g_path)), "_raw", "온톨로지_판정.json")
    if not os.path.exists(p):
        return []
    m = json.loads(io.open(p, "r", encoding="utf-8").read())
    return list(((m.get("합리성판정") or {}).get("검토소명") or {}).values())


# 단계별 상태는 자체검사의 실제 경보에서 읽는다. 경보 한 줄마다 듀엣투자자설정.json 「경보풀이」 규칙(기호 + 경보 글의 무늬)으로
# 단계를 정한다. 기호만 보고 단계를 정하지 않는다. 경보가 닿지 않는 6단계는 「검사 안 함」 이다.
_검사닿는단계 = (1, 2, 3, 4, 5)


def _stage_states(g: dict, g_path: str, err_cnt: int) -> dict:
    """{단계 번호: (상태, 근거)}. 상태는 「자체검사 오류 N건」 · 「관련 경보 N건」 · 「관련 경보 없음」 · 「검사 안 함」."""
    try:
        import 듀엣투자자
        r = 자체검사.검사결과(g, None, 복사=True, 가정경로=g_path)
        단계별 = {}
        for 규, _원문 in 듀엣투자자.경보풀기(r, 듀엣투자자.설정읽기()):
            단계별.setdefault(int(규["단계"]), []).append(규["제목"])
    except Exception as exc:                                  # noqa: BLE001
        sys.stderr.write(f"[경고] 자체검사 단계 상태 읽기 실패({exc})\n")
        단계별 = None
    낸 = {}
    for n in range(1, 7):
        if 단계별 is None or n not in _검사닿는단계:
            낸[n] = ("검사 안 함", "이 단계와 닿는 자동 검사가 없다 · 회계사 검토 대기")
            continue
        걸 = 단계별.get(n) or []
        if 걸:
            제목들 = list(dict.fromkeys(걸))
            낸[n] = (f"관련 경보 {len(걸)}건", "자체검사 경보: " + " / ".join(제목들))
        else:
            낸[n] = ("관련 경보 없음", "이 단계로 분류된 자체검사 경보 0 · 회계사 검토 대기")
    if err_cnt:
        낸[1] = (f"자체검사 오류 {err_cnt}건", "계산 오류가 남았다 · " + 낸[1][1])
    return 낸


def _stock_sense(g: dict, g_path: str):
    """주식 감각 카드 묶음. 종가가 없거나 조작판 격자를 엔진으로 풀지 못하면 카드를 싣지 않는다(지어 채우지 않는다)."""
    if not 온톨로지_하네스 or _num(((g.get("원천") or {}).get("99") or {}).get(list((g.get("원천") or {}).get("62") or {"": 0})[-1])) <= 0:
        return None
    try:
        return 주식감각.묶음짓기(g, dcf엔진, 온톨로지_하네스, 사이클통계=_cycle_stats(g_path), 참고=_review_notes(g_path))
    except Exception as exc:                                  # noqa: BLE001
        sys.stderr.write(f"[경고] 주식 감각 카드를 싣지 않음: {exc}\n")
        return None


def build_duet_bundle(g_path: str, cli_price: float | None = None) -> tuple[dict, dict]:
    raw_bytes = open(g_path, "rb").read()
    g_hash = _hash_bytes(raw_bytes)
    g = json.loads(raw_bytes.decode("utf-8"))

    meta = g.get("메타") or {}
    company = meta.get("회사명") or "평가대상기업"
    val_date = meta.get("평가기준일") or datetime.date.today().isoformat()
    unit_amt = meta.get("금액단위") or "백만원"
    unit_pps = meta.get("주당단위") or "원"
    lifecycle = ((meta.get("생애주기") or {}).get("단계")) or "성숙 성장기"

    # Run all 3 scenarios via real dcf엔진
    scen_res = {}
    for sc in ("비관", "기준", "낙관"):
        scen_res[sc] = dcf엔진.계산(g, sc)

    R_base = scen_res["기준"]
    y_base = R_base["요약"]
    d_base = R_base["2.DCF"]
    w_base = R_base["3.WACC"]
    err_cnt, warn_cnt = 자체검사.오류셈(g)
    stage_state = _stage_states(g, g_path, err_cnt)

    mkt_price, mkt_src = _extract_market_price(g, _num(y_base.get("주당가치")), cli_price)

    # Extract period series (Historical + Forecast)
    rev_dict = d_base.get("11") or {}
    ebit_hist = ((R_base.get("6.SG&A") or {}).get("22")) or {}
    ebit_fc = ((R_base.get("10.Tax") or {}).get("10")) or {}
    noplat_dict = d_base.get("19") or {}
    fcff_dict = d_base.get("23") or {}

    periods = [k for k in rev_dict.keys() if k != "TV"]
    series = []
    for pid in periods:
        rev = _num(rev_dict.get(pid))
        ebit = ebit_fc.get(pid)
        if not isinstance(ebit, (int, float)):
            ebit = ebit_hist.get(pid)
        ebit_v = _num(ebit)
        opm = (ebit_v / rev * 100.0) if rev else 0.0
        is_fc = pid.endswith("E")
        series.append({
            "id": pid,
            "kind": "예측" if is_fc else "실적",
            "rev": round(rev, 1),
            "ebit": round(ebit_v, 1),
            "opm": round(opm, 2),
            "noplat": round(_num(noplat_dict.get(pid)), 1) if is_fc else None,
            "fcff": round(_num(fcff_dict.get(pid)), 1) if is_fc else None,
        })

    # Precompute 125-point (5 x 5 x 5) exact Python DCF engine tensor!
    rf_steps = [-0.010, -0.005, 0.0, 0.005, 0.010]
    g_steps = [-0.010, -0.005, 0.0, 0.005, 0.010]
    m_steps = [-0.020, -0.010, 0.0, 0.010, 0.020]
    try:
        _probe_m = _perturb_and_run(g, 0.0, 0.0, 0.02)
        has_213 = abs(_probe_m["pps"] - _num(y_base.get("주당가치"))) > 0.5
    except Exception as exc:
        sys.stderr.write(f"[경고] 영구이익률 민감도 탐침 실패({exc})에서 25격자(WACC×g) 모드로 축소\n")
        has_213 = False
    if not has_213:
        m_steps = [0.0]

    tensor = {}
    for ri, rs in enumerate(rf_steps):
        for gi, gs in enumerate(g_steps):
            for mi, ms in enumerate(m_steps):
                key = f"{ri}_{gi}_{mi}"
                tensor[key] = _perturb_and_run(g, rs, gs, ms)

    # Reverse-DCF curve: sweep terminal margin (or terminal g) via real dcf엔진 to locate market-implied point
    rev_curve = []
    implied_desc = ""
    if mkt_price is None:
        implied_desc = "종가 없음: 역산 확인 불가"
    if has_213:
        base_m = _num(y_base.get("영구기간영업이익률"), _num(y_base.get("Normalization영업이익률"), 0.10))
        test_margins = [max(0.015, base_m + d) for d in (-0.05, -0.035, -0.02, -0.01, 0.0, 0.01, 0.02, 0.035, 0.05)]
        for tm in test_margins:
            pt = _perturb_and_run(g, 0.0, 0.0, tm - base_m)
            rev_curve.append({"x_label": f"{pt['tv_margin']:.1f}%", "x_val": pt["tv_margin"], "pps": pt["pps"]})
        # Linear interpolation on precomputed engine curve for implied margin
        imp_m = None
        for idx in range(len(rev_curve) - 1):
            a, b = rev_curve[idx], rev_curve[idx + 1]
            if mkt_price is not None and ((a["pps"] <= mkt_price <= b["pps"]) or (b["pps"] <= mkt_price <= a["pps"])):
                span = (b["pps"] - a["pps"]) or 1.0
                imp_m = a["x_val"] + (mkt_price - a["pps"]) / span * (b["x_val"] - a["x_val"])
                break
        if mkt_price is None:
            pass
        elif imp_m is not None:
            implied_desc = f"종가({_fmt_pps(mkt_price, unit_pps)})는 영구기간 이익률만 바꾸면 약 {imp_m:.1f}%에서 나옴(기준 {base_m*100:.1f}%)"
        else:
            implied_desc = f"종가({_fmt_pps(mkt_price, unit_pps)})는 영구기간 이익률만 {rev_curve[0]['x_label']}~{rev_curve[-1]['x_label']}로 바꿔서는 나오지 않음"
    else:
        base_tg = _num(y_base.get("영구성장률"), 0.015)
        for d in (-0.015, -0.010, -0.005, 0.0, 0.005, 0.010, 0.015):
            pt = _perturb_and_run(g, 0.0, d, 0.0)
            rev_curve.append({"x_label": f"{pt['tv_g']:.1f}%", "x_val": pt["tv_g"], "pps": pt["pps"]})
        if mkt_price is not None:
            implied_desc = f"종가({_fmt_pps(mkt_price, unit_pps)})와 영구성장률별 엔진 산출 주당가치 대조 곡선"

    # Extract Narrative & 3P
    nar = g.get("Narrative") or {}
    three_p = ((g.get("3P") or {}).get("시나리오")) or {}
    sc_story = g.get("시나리오이야기") or {}

    # EV에서 Equity Bridge
    pv_fcff = _num(d_base.get("40"))
    pv_tv = _num(d_base.get("54"))
    ev_other = _num(d_base.get("58")) - pv_fcff - pv_tv
    ev_val = _num(d_base.get("58"))
    nonop_val = _num(d_base.get("59"))
    cash_val = _num(d_base.get("60"))
    debt_val = _num(d_base.get("61"))
    pref_val = _num(d_base.get("62"))
    nci_val = _num(d_base.get("63"))
    db_val = _num(d_base.get("64"))
    oth_adj_val = _num(d_base.get("65"))
    eq_val = _num(d_base.get("66"))
    shares = _num(d_base.get("67"))
    pps_base = _num(d_base.get("68"))

    # WACC breakdown
    def _wv(row_k):
        cell = w_base.get(row_k)
        return _num(cell.get("예측값") if isinstance(cell, dict) else cell)

    _w_in = ((g.get("WACC") or {}).get("예측기간") or {})
    _rf_pct = round(_num(_w_in.get("Rf", _wv("7"))) * 100, 3)
    _erp_mature_pct = round(_num(_w_in.get("성숙시장프리미엄", _wv("8"))) * 100, 2)
    _crp_pct = round(_num(_w_in.get("국가위험프리미엄", 0.0)) * 100, 2)
    wacc_info = {
        "rf": _rf_pct,
        "erp": _erp_mature_pct,
        "crp": _crp_pct,
        "erp_total": round(_wv("8") * 100, 2),
        "tax_rate": round(_num(_w_in.get("한계세율", 0.0)) * 100, 2),
        "beta_u": round(_wv("10"), 3),
        "beta_l": round(_wv("15"), 3),
        "ke": round(_wv("16") * 100, 2),
        "kd_pre": round(_wv("19") * 100, 2),
        "kd_after": round(_wv("20") * 100, 2),
        "spread": round(_wv("21") * 100, 2),
        "we": round(_wv("23") * 100, 1),
        "wd": round(_wv("24") * 100, 1),
        "wacc": round(_wv("27") * 100, 2),
    }

    # Build Mentor Session JSON (Fable 5.2 Part 4 schema)
    ronic_pct = round(_num(y_base.get("영구ROIC")) * 100, 2)
    inc_roic_pct = round(_num(y_base.get("증분ROIC")) * 100, 2)
    tv_wacc_pct = round(_num(y_base.get("영구기간WACC")) * 100, 2)
    spread_pct = round(ronic_pct - tv_wacc_pct, 2)

    mentor_session = {
        "형식": "멘토세션/1",
        "가정해시": g_hash,
        "회사명": company,
        "평가기준일": val_date,
        "자체검사": {"오류수": err_cnt, "경보수": warn_cnt},
        "단계": [
            {
                "번호": 1,
                "이름": "기업 서사와 3P 테스트",
                "상태": stage_state[1][0],
                "상태근거": stage_state[1][1],
                "판정요약": f"생애주기 [{lifecycle}] · 한줄 서사: {nar.get('한줄') or '사업 구조 기반 추정'}",
                "멘토해설": (
                    f"{company}의 핵심 질문은 '{nar.get('질문') or '주력 사업의 수익성 유지 여부'}'입니다. "
                    f"경쟁 우위는 '{nar.get('우위') or '공정·원가 경쟁력'}'에서 나오지만, '{nar.get('그러나') or '전방 수요 둔화'}'가 현실화되면 값이 낮아집니다. "
                    f"자체 점검의 계산 오류는 {err_cnt}건입니다. 계산이 맞다는 뜻이며 가정이 맞다는 뜻은 아닙니다."
                ),
                "질문": "경쟁 우위가 예측기간 말까지 유지된다고 본 외부 근거(수주잔고·공시 설비계획)가 주석과 일치합니까?",
            },
            {
                "번호": 2,
                "이름": "매출 성장과 시장 상한",
                "상태": stage_state[2][0],
                "상태근거": stage_state[2][1],
                "판정요약": f"실적 마지막 해 {series[2]['rev']:,.0f}{unit_amt}에서 예측 말({y_base.get('마지막예측열')}) {series[-1]['rev']:,.0f}{unit_amt}로 변동",
                "멘토해설": (
                    f"예측 매출은 {series[0]['id']} {series[0]['rev']:,.0f}{unit_amt}에서 {series[-1]['id']} {series[-1]['rev']:,.0f}{unit_amt}로 움직입니다. "
                    f"다모다란 방법론에서 매출 추정의 첫째 함정은 시장 전체 크기나 설비 가동 상한을 넘는 외삽입니다. "
                    f"비관 시나리오({_fmt_pps(scen_res['비관']['요약']['주당가치'], unit_pps)})와 낙관 시나리오({_fmt_pps(scen_res['낙관']['요약']['주당가치'], unit_pps)})의 물량·단가 동인을 분리해 확인합니다."
                ),
                "질문": "최종 예측연도 매출이 전방 시장 점유율 상한이나 현재 증설 설비 능력을 넘지 않습니까?",
            },
            {
                "번호": 3,
                "이름": "목표 영업이익률 수렴 경로",
                "상태": stage_state[3][0],
                "상태근거": stage_state[3][1],
                "판정요약": f"예측 말 영업이익률 {_num(y_base.get('마지막해영업이익률'))*100:.1f}%에서 영구 영업이익률 {_num(y_base.get('영구기간영업이익률'))*100:.1f}%로 수렴",
                "멘토해설": (
                    f"비용의 성격별 분류(원재료·외주·인건비·상각비)를 동인별로 연결한 결과, 예측 마지막 해 영업이익률은 "
                    f"{_num(y_base.get('마지막해영업이익률'))*100:.2f}%, 영구기간 영업이익률은 {_num(y_base.get('영구기간영업이익률'))*100:.2f}%입니다. "
                    f"호황기 정점 마진을 영구화하지 않고 정상화 마진으로 수렴시켰는지 점검합니다."
                ),
                "질문": "영구기간 영업이익률이 동종 업계 중위수 및 회사의 과거 1주기 평균 마진과 정합합니까?",
            },
            {
                "번호": 4,
                "이름": "재투자 효율과 ROIC 대 WACC 스프레드",
                "상태": stage_state[4][0],
                "상태근거": stage_state[4][1],
                "판정요약": f"영구 ROIC {ronic_pct:.2f}% vs 영구 WACC {tv_wacc_pct:.2f}% (스프레드 {spread_pct:+.2f}%p) · 영구 재투자율 {_num(y_base.get('재투자율'))*100:.1f}%",
                "멘토해설": (
                    f"성장은 공짜로 나오지 않습니다. 영구성장률 {_num(y_base.get('영구성장률'))*100:.2f}%를 지탱하려면 세후영업이익의 "
                    f"{_num(y_base.get('재투자율'))*100:.1f}%(g ÷ RONIC)를 해마다 재투자해야 합니다. "
                    f"영구 ROIC({ronic_pct:.2f}%)와 영구 WACC({tv_wacc_pct:.2f}%)의 차이는 {spread_pct:+.2f}%p로, 경쟁 진입에 따른 초과수익 수렴 여부를 함께 봅니다."
                ),
                "질문": "영구기간에 ROIC가 WACC보다 높게 유지된다면, 경쟁사의 모방을 막는 진입장벽 근거가 명시되어 있습니까?",
            },
            {
                "번호": 5,
                "이름": "상향식 베타와 합성신용등급 WACC",
                "상태": stage_state[5][0],
                "상태근거": stage_state[5][1],
                "판정요약": f"무차입베타 {wacc_info['beta_u']:.2f} · Rf {wacc_info['rf']:g}% · ERP {wacc_info['erp']:.2f}%" + (f" · CRP {wacc_info['crp']:.2f}%" if wacc_info['crp'] > 0 else "") + f" · Ke {wacc_info['ke']:.2f}% · 세후 Kd {wacc_info['kd_after']:.2f}% · WACC {wacc_info['wacc']:.2f}%",
                "멘토해설": (
                    f"개별 종목 회귀베타 대신 동종 표본의 상향식 무차입베타({wacc_info['beta_u']:.2f})에 목표 자본구조(자기자본 {wacc_info['we']:.1f}%, 차입금 {wacc_info['wd']:.1f}%)를 입혀 "
                    f"차입베타 {wacc_info['beta_l']:.2f}와 자기자본비용 {wacc_info['ke']:.2f}%를 산출했습니다. "
                    f"세전 타인자본비용({wacc_info['kd_pre']:.2f}% = 무위험 {wacc_info['rf']:g}% + 스프레드 {wacc_info['spread']:.2f}%)보다 자기자본비용이 높은 자본비용 서열도 정상입니다."
                ),
                "질문": "차입금 내역의 리스부채 포함 여부와 FCFF 리스료 처리가 상호 배타적으로 일치합니까?",
            },
            {
                "번호": 6,
                "이름": "가치 브리지와 시장 내재 기대치 역산",
                "상태": stage_state[6][0],
                "상태근거": stage_state[6][1],
                "판정요약": f"영업가치 {ev_val:,.0f}{unit_amt}에서 지분가치 {eq_val:,.0f}{unit_amt} 산출 · 기준 주당가치 {_fmt_pps(pps_base, unit_pps)} (종가 {_fmt_pps(mkt_price, unit_pps) if mkt_price is not None else '없음: 확인 불가'})",
                "멘토해설": (
                    f"영업가치 {ev_val:,.0f}{unit_amt} 중 영구가치 비중은 {_num(y_base.get('영구가치비중'))*100:.1f}%입니다. "
                    f"여기에 (+)비영업자산({nonop_val:,.0f})과 (+)현금 및 단기금융자산({cash_val:,.0f})을 가산하고, (-)이자부부채({debt_val:,.0f})" + (f" · (-)우선주({pref_val:,.0f})" if abs(pref_val) >= 0.5 else "") + (f" · (-)비지배지분({nci_val:,.0f})" if abs(nci_val) >= 0.5 else "") + (f" · (-)순확정급여부채({db_val:,.0f})" if abs(db_val) >= 0.5 else "") + (f" · (±)기타 조정항목({oth_adj_val:+,.0f})" if abs(oth_adj_val) >= 0.5 else "") + "을 반영해 "
                    f"지분가치 {eq_val:,.0f}{unit_amt}(주당 {_fmt_pps(pps_base, unit_pps)})에 도달했습니다. {implied_desc}."
                ),
                "질문": f"내가 틀릴 조건('{nar.get('그러나') or '핵심 전방 수주 이탈'}')을 다음 공시({nar.get('다음점검') or '차기 분기보고서'})에서 어떤 숫자로 확인할지 확정했습니까?",
            },
        ],
    }

    payload = {
        "company": company,
        "val_date": val_date,
        "unit_amt": unit_amt,
        "unit_pps": unit_pps,
        "lifecycle": lifecycle,
        "g_hash": g_hash,
        "err_cnt": err_cnt,
        "warn_cnt": warn_cnt,
        "mkt_price": mkt_price,
        "mkt_src": mkt_src,
        "has_213": has_213,
        "scenarios": {
            sc: {
                "pps": round(_num(scen_res[sc]["요약"].get("주당가치")), 2),
                "ev": round(_num(scen_res[sc]["요약"].get("영업가치")), 1),
                "eq": round(_num(scen_res[sc]["요약"].get("주주가치")), 1),
                "wacc": round(_num(scen_res[sc]["요약"].get("예측기간WACC")) * 100, 2),
                "tv_g": round(_num(scen_res[sc]["요약"].get("영구성장률")) * 100, 2),
                "tv_share": round(_num(scen_res[sc]["요약"].get("영구가치비중")) * 100, 1),
                "judge_3p": (three_p.get(sc) or {}).get("판정") or ("Probable" if sc == "기준" else "Plausible"),
                "reason_3p": (three_p.get(sc) or {}).get("근거") or "",
                "story": (nar.get("한줄") if sc == "기준" else (sc_story.get(sc) or {}).get("한줄")) or "",
            }
            for sc in ("비관", "기준", "낙관")
        },
        "bridge": {
            "pv_fcff": round(pv_fcff, 1),
            "pv_tv": round(pv_tv, 1),
            "ev_other": round(ev_other, 1),
            "ev": round(ev_val, 1),
            "nonop": round(nonop_val, 1),
            "cash": round(cash_val, 1),
            "debt": round(debt_val, 1),
            "pref": round(pref_val, 1),
            "nci": round(nci_val, 1),
            "db_liab": round(db_val, 1),
            "oth_adj": round(oth_adj_val, 1),
            "rows_19_25": [
                {"row": 19, "key": "nonop", "label": "(+) 비영업자산", "signed": round(nonop_val, 1)},
                {"row": 20, "key": "cash", "label": "(+) 현금 및 단기금융자산", "signed": round(cash_val, 1)},
                {"row": 21, "key": "debt", "label": "(-) 이자부부채", "signed": round(-debt_val, 1)},
                {"row": 22, "key": "pref", "label": "(-) 우선주", "signed": round(-pref_val, 1)},
                {"row": 23, "key": "nci", "label": "(-) 비지배지분", "signed": round(-nci_val, 1)},
                {"row": 24, "key": "db_liab", "label": "(-) 순확정급여부채", "signed": round(-db_val, 1)},
                {"row": 25, "key": "oth_adj", "label": "(±) 기타 조정항목", "signed": round(oth_adj_val, 1)},
            ],
            "eq": round(eq_val, 1),
            "shares": shares,
            "pps": round(pps_base, 1),
        },
        "wacc_info": wacc_info,
        "roic_info": {
            "ronic": ronic_pct,
            "inc_roic": inc_roic_pct,
            "tv_wacc": tv_wacc_pct,
            "spread": spread_pct,
            "reinv": round(_num(y_base.get("재투자율")) * 100, 1),
        },
        "series": series,
        "rf_labels": ["-1.0%p", "-0.5%p", "기준(0)", "+0.5%p", "+1.0%p"],
        "g_labels": ["-1.0%p", "-0.5%p", "기준(0)", "+0.5%p", "+1.0%p"],
        "m_labels": ["-2.0%p", "-1.0%p", "기준(0)", "+1.0%p", "+2.0%p"] if has_213 else ["기준(0)"],
        "tensor": tensor,
        "rev_curve": rev_curve,
        "implied_desc": implied_desc,
        "mentor_session": mentor_session,
        "ontology_panel": _build_ontology_panel(g_path, g, R_base),
        "stock_sense": _stock_sense(g, g_path),
    }
    return payload, mentor_session


def render_html(payload: dict) -> str:
    data_json = json.dumps({k: v for k, v in payload.items() if k != "stock_sense"}, ensure_ascii=False)
    comp = html.escape(payload["company"])
    vdate = html.escape(payload["val_date"])
    u_amt = html.escape(payload["unit_amt"])
    u_pps = html.escape(payload["unit_pps"])

    html_doc = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{comp} · ADDER × Claude Duet 다모다란 방법론 가치평가 브리핑</title>
<style>
  :root {{
    --bg: #0f1117;
    --bg-card: #171a23;
    --bg-elev: #1f2430;
    --border: rgba(255,255,255,0.09);
    --border-hi: rgba(167,139,250,0.42);
    --txt-1: #f1f3f9;
    --txt-2: #a7b0c4;
    --txt-3: #98a1b8;
    --accent: #a78bfa;
    --accent-bg: rgba(167,139,250,0.13);
    --cyan: #38bdf8;
    --cyan-bg: rgba(56,189,248,0.13);
    --green: #34d399;
    --green-bg: rgba(52,211,153,0.13);
    --amber: #fbbf24;
    --amber-bg: rgba(251,191,36,0.14);
    --rose: #fb7185;
    --rose-bg: rgba(251,113,133,0.14);
    --font: "Pretendard Variable", "Pretendard", -apple-system, BlinkMacSystemFont, "Malgun Gothic", sans-serif;
    --mono: "JetBrains Mono", "Consolas", monospace;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 0;
    width: 100%;
    max-width: 100vw;
    overflow-x: hidden;
    background: var(--bg);
    color: var(--txt-1);
    font-family: var(--font);
    font-size: 14px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }}
  .container {{
    max-width: 1120px;
    margin: 0 auto;
    padding: 18px 16px 48px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  .hero {{
    background: linear-gradient(135deg, #191c28 0%, #141824 100%);
    border: 1px solid var(--border-hi);
    border-radius: 16px;
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }}
  .hero-top {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
  }}
  .badge-row {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; }}
  .pill {{
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 99px;
    display: inline-flex;
    align-items: center;
    gap: 5px;
  }}
  .pill.purple {{ background: var(--accent-bg); color: var(--accent); border: 1px solid rgba(167,139,250,0.3); }}
  .pill.cyan {{ background: var(--cyan-bg); color: var(--cyan); border: 1px solid rgba(56,189,248,0.3); }}
  .pill.green {{ background: var(--green-bg); color: var(--green); border: 1px solid rgba(52,211,153,0.3); }}
  .pill.amber {{ background: var(--amber-bg); color: var(--amber); border: 1px solid rgba(251,191,36,0.3); }}
  h1 {{ margin: 0; font-size: 21px; font-weight: 800; letter-spacing: -0.02em; }}
  .sub-meta {{ font-size: 12.5px; color: var(--txt-2); margin-top: 3px; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 10px;
  }}
  .kpi-card {{
    min-width: 0;
    background: var(--bg-elev);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 11px 12px;
  }}
  .kpi-label {{ font-size: 11.5px; color: var(--txt-2); font-weight: 600; }}
  .kpi-val {{ font-family: var(--mono); font-size: 20px; font-weight: 800; margin-top: 3px; font-variant-numeric: tabular-nums; }}
  .kpi-foot {{ font-size: 11.2px; color: var(--txt-3); margin-top: 2px; }}

  .grid-2 {{
    display: grid;
    grid-template-columns: 1.08fr 0.92fr;
    gap: 14px;
  }}
  @media (max-width: 860px) {{
    .grid-2 {{ grid-template-columns: minmax(0, 1fr); }}
    .container {{ padding: 10px 9px 32px; gap: 12px; }}
    .hero {{ padding: 14px 12px; }}
    .card {{ padding: 13px 11px; }}
    h1 {{ font-size: 17px; line-height: 1.35; }}
    .kpi-grid {{ grid-template-columns: 1fr 1fr; gap: 8px; }}
    .kpi-val {{ font-size: 16px; }}
    .live-readout {{ grid-template-columns: minmax(0, 1fr); }}
  }}
  .card {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .card-title {{
    font-size: 15px;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin: 0;
  }}
  .card-note {{ font-size: 11.8px; color: var(--txt-3); }}

  /* Interactive What-If Python Engine Lookup Panel */
  .slider-group {{
    display: flex;
    flex-direction: column;
    gap: 10px;
    background: var(--bg-elev);
    border-radius: 11px;
    padding: 12px 14px;
    border: 1px solid var(--border);
  }}
  .slider-row {{
    display: flex;
    flex-direction: column;
    gap: 4px;
  }}
  .slider-head {{
    display: flex;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 700;
  }}
  .slider-head span:last-child {{ font-family: var(--mono); color: var(--cyan); }}
  input[type="range"] {{
    width: 100%;
    accent-color: var(--accent);
    cursor: pointer;
  }}
  .live-readout {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
    margin-top: 4px;
  }}
  .lr-box {{
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 8px 10px;
    text-align: center;
  }}
  .lr-lbl {{ font-size: 11px; color: var(--txt-3); }}
  .lr-num {{ font-family: var(--mono); font-size: 15.5px; font-weight: 800; margin-top: 2px; }}

  /* 6-Stage Damodaran Mentor Stepper */
  .stage-tabs {{
    display: flex;
    gap: 6px;
    overflow-x: auto;
    scrollbar-width: none;
    padding-bottom: 2px;
  }}
  .stage-tabs::-webkit-scrollbar {{ display: none; }}
  .stage-tab {{
    padding: 7px 12px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--bg-elev);
    color: var(--txt-2);
    font-size: 12.3px;
    font-weight: 700;
    cursor: pointer;
    white-space: nowrap;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .stage-tab.active {{
    background: var(--accent-bg);
    color: var(--txt-1);
    border-color: var(--accent);
  }}
  .stage-tab.signed {{
    border-color: rgba(52,211,153,0.45);
  }}
  .mentor-panel {{
    background: var(--bg-elev);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 15px 16px;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }}
  .mp-summary {{
    font-family: var(--mono);
    font-size: 12.3px;
    color: var(--cyan);
    background: rgba(56,189,248,0.09);
    padding: 7px 10px;
    border-radius: 8px;
    border-left: 3px solid var(--cyan);
  }}
  .mp-prose {{
    font-size: 14px;
    color: var(--txt-1);
    line-height: 1.68;
  }}
  .mp-question {{
    background: rgba(251,191,36,0.09);
    border: 1px solid rgba(251,191,36,0.32);
    border-radius: 9px;
    padding: 10px 12px;
    font-size: 13px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .sign-btn {{
    align-self: flex-start;
    padding: 6px 13px;
    border-radius: 7px;
    border: 1px solid rgba(52,211,153,0.5);
    background: var(--green-bg);
    color: var(--green);
    font-size: 12.3px;
    font-weight: 800;
    cursor: pointer;
  }}
  .sign-btn.done {{
    background: #065f46;
    color: #ecfdf5;
  }}

  /* Scenario 3P Cards */
  .scen-row {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 9px;
  }}
  @media (max-width: 640px) {{
    .scen-row {{ grid-template-columns: 1fr; }}
  }}
  .scen-card {{
    background: var(--bg-elev);
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 11px 12px;
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .scen-card.base {{ border-color: var(--accent); }}
  .scen-head {{ display: flex; justify-content: space-between; align-items: center; font-weight: 800; font-size: 13px; }}
  .scen-pps {{ font-family: var(--mono); font-size: 17px; font-weight: 800; }}
  .scen-story {{ font-size: 12px; color: var(--txt-2); line-height: 1.45; }}

  /* Heatmap Table */
  .hm-wrap {{ overflow-x: auto; }}
  table.hm {{
    width: 100%;
    border-collapse: collapse;
    font-family: var(--mono);
    font-size: 12px;
  }}
  table.hm th, table.hm td {{
    padding: 7px 8px;
    text-align: right;
    border: 1px solid var(--border);
    font-variant-numeric: tabular-nums;
  }}
  table.hm th {{ background: var(--bg-elev); color: var(--txt-2); font-family: var(--font); font-weight: 700; text-align: center; }}
  table.hm td.hm-center {{ outline: 2px solid var(--accent); font-weight: 800; color: #fff; }}

  .svg-box {{
    width: 100%;
    background: var(--bg-elev);
    border-radius: 11px;
    padding: 10px;
    border: 1px solid var(--border);
  }}
  svg {{ width: 100%; height: auto; display: block; }}
  .footer-note {{
    font-size: 11.8px;
    color: var(--txt-3);
    border-top: 1px solid var(--border);
    padding-top: 12px;
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .pro > summary {{ cursor: pointer; padding: 14px 16px; border: 1px solid var(--border); border-radius: 12px; background: var(--bg-elev); font-weight: 800; }}
  .pro > summary span {{ color: var(--txt-2); font-weight: 500; font-size: 13px; }}
  .pro-body {{ display: flex; flex-direction: column; gap: 14px; margin-top: 14px; }}
  .svg-box {{ overflow-x: auto; }}
  @media (max-width: 640px) {{ .svg-box svg {{ min-width: 620px; }} }}
  .copy-duet-btn {{
    padding: 7px 12px;
    border-radius: 8px;
    border: 1px solid var(--border-hi);
    background: var(--accent-bg);
    color: var(--accent);
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
  }}
</style>
</head>
<body>
<div class="container">
  <section class="hero">
    <h1>{comp} DCF로 읽는 주식 감각</h1>
    <div class="sub-meta">평가기준일 {vdate} · 금액단위 {u_amt} · 주당단위 {u_pps}</div>
  </section>

  {주식감각.화면(payload["stock_sense"]) if payload.get("stock_sense") else ""}

  <details class="pro" id="proView"{"" if payload.get("stock_sense") else " open"}>
  <summary>계산 근거 자세히 보기 <span>(할인율 · 이익률 · 가치 구성 · 검토 기록)</span></summary>
  <div class="pro-body">
  <section class="hero">
    <div class="hero-top">
      <div>
        <div class="badge-row"><span class="pill green" id="gatePill"></span></div>
        <div class="sub-meta">생애주기 <strong id="lcTxt"></strong> · 가정 파일 확인값 <code id="hashTxt"></code> · 회계사 검토용 화면(최종 검토 전에는 외부 발송 금지)</div>
      </div>
      <button class="copy-duet-btn" id="btnCopyDuetPrompt">검토 질문 복사</button>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">기준 시나리오 주당가치</div>
        <div class="kpi-val" id="kpiBasePps" style="color:var(--accent)">-</div>
        <div class="kpi-foot" id="kpiGapTxt">-</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">기준일 종가 (<span id="kpiMktSrc"></span>)</div>
        <div class="kpi-val" id="kpiMktPps">-</div>
        <div class="kpi-foot" id="kpiImpliedShort">-</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">영업가치(EV) 및 지분가치</div>
        <div class="kpi-val" id="kpiEvEq" style="font-size:16.5px">-</div>
        <div class="kpi-foot" id="kpiTvShare">-</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">영구 ROIC 대 영구 WACC</div>
        <div class="kpi-val" id="kpiRoicSpread" style="color:var(--green)">-</div>
        <div class="kpi-foot" id="kpiReinv">-</div>
      </div>
    </div>
  </section>

  <!-- 6-Stage Damodaran Interactive Mentor Walkthrough -->
  <section class="card">
    <div class="card-title">
      <span>6단계 검증 해설 (회계사 검토용)</span>
      <span class="card-note" id="signProgressTxt">서명 0 / 6 단계</span>
    </div>
    <div class="stage-tabs" id="stageTabs"></div>
    <div class="mentor-panel" id="mentorPanel"></div>
    <div class="scen-row" id="scenCards"></div>
  </section>

  <!-- Interactive Python Grid Sliders + EV to Equity Waterfall -->
  <div class="grid-2">
    <section class="card">
      <div class="card-title">
        <span>할인율 · 영구성장률 · 이익률 민감도</span>
        <span class="card-note">사전 계산 격자 조회</span>
      </div>
      <div class="slider-group">
        <div class="slider-row">
          <div class="slider-head"><span>할인율(무위험이자율 Rf 및 WACC) 변동</span><span id="lblRf">기준(0)</span></div>
          <input type="range" aria-label="할인율 변동" id="slRf" min="0" max="4" step="1" value="2" />
        </div>
        <div class="slider-row">
          <div class="slider-head"><span>영구성장률 (g) 변동</span><span id="lblG">기준(0)</span></div>
          <input type="range" aria-label="영구성장률 변동" id="slG" min="0" max="4" step="1" value="2" />
        </div>
        <div class="slider-row" id="rowMarginSlider">
          <div class="slider-head"><span>영구 정상화 영업이익률 변동</span><span id="lblM">기준(0)</span></div>
          <input type="range" aria-label="영구 영업이익률 변동" id="slM" min="0" max="4" step="1" value="2" />
        </div>
        <div class="live-readout">
          <div class="lr-box">
            <div class="lr-lbl">선택 격자 주당가치</div>
            <div class="lr-num" id="lrPps" style="color:var(--accent)">-</div>
          </div>
          <div class="lr-box">
            <div class="lr-lbl">적용 WACC / 영구 g</div>
            <div class="lr-num" id="lrWaccG" style="font-size:13.5px">-</div>
          </div>
          <div class="lr-box">
            <div class="lr-lbl">영구가치 비중 / 재투자율</div>
            <div class="lr-num" id="lrTvReinv" style="font-size:13.5px">-</div>
          </div>
        </div>
      </div>

      <div class="card-title" style="font-size:13.5px;margin-top:2px">
        <span>WACC × 영구성장률(g) 5×5 주당가치 매트릭스 (단위: {u_pps})</span>
      </div>
      <div class="hm-wrap" id="heatmapBox"></div>
    </section>

    <section class="card">
      <div class="card-title">
        <span>영업가치(EV)에서 지분가치로의 워터폴 브리지</span>
        <span class="card-note">단위: {u_amt}</span>
      </div>
      <div class="svg-box" id="waterfallSvgBox"></div>
      <div class="hm-wrap" id="bridgeTableBox"></div>

      <div class="card-title" style="font-size:13.5px;margin-top:4px">
        <span>시나리오 가치 범위 &amp; 종가 내재 기대치(Reverse-DCF)</span>
      </div>
      <div class="svg-box" id="footballSvgBox"></div>
    </section>
  </div>

  <!-- Historical and Forecast Revenue, Margin & FCFF Trajectory -->
  <div class="grid-2">
    <section class="card">
      <div class="card-title">
        <span>실적 및 예측 매출액·영업이익률 수렴 궤적</span>
        <span class="card-note">단위: {u_amt}, %</span>
      </div>
      <div class="svg-box" id="revMarginSvgBox"></div>
    </section>

    <section class="card">
      <div class="card-title">
        <span>자본비용(WACC) 서열 및 역산(Reverse-DCF) 대조</span>
        <span class="card-note" id="impliedNoteTxt"></span>
      </div>
      <div class="svg-box" id="reverseSvgBox"></div>
    </section>
  </div>

  <!-- Ontology, Dynamic Horizon, Granular Revenue Streams & 18-Gate Rationality Harness -->
  <div class="grid-2">
    <section class="card">
      <div class="card-title">
        <span>업종 분류 · 추정연수 · 매출 동인</span>
        <span class="card-note" id="ontBadgeNote"></span>
      </div>
      <div class="mp-summary" id="ontHorizonSummary"></div>
      <div class="hm-wrap" id="streamTableBox"></div>
      <div class="card-title" style="font-size:13.5px;margin-top:4px">
        <span>종가 내재 2차원(매출 CAGR × 영구 영업이익률) 손익분기 조합</span>
      </div>
      <div class="hm-wrap" id="frontier2dBox"></div>
    </section>

    <section class="card">
      <div class="card-title">
        <span>합리성 점검 18개 항목</span>
        <span class="card-note" id="gate18CountTxt"></span>
      </div>
      <div class="hm-wrap" style="max-height:420px;overflow-y:auto" id="gates18TableBox"></div>
    </section>
  </div>

  </div>
  </details>

  <footer class="footer-note">
    <span>본 보고서는 ADDER 가치평가 엔진의 사전 계산 수치와 민감도 격자만 표시하며 투자 권유가 아닙니다.</span>
  </footer>
</div>

<script>
(() => {{
  const D = {data_json};
  const fmtPps = (n) => {{
    const u = String(D.unit_pps || "원").trim();
    if (u === "원" || u === "엔" || u === "KRW" || u === "JPY") {{
      return Number(n || 0).toLocaleString("ko-KR", {{ maximumFractionDigits: 0 }});
    }}
    return Number(n || 0).toLocaleString("ko-KR", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
  }};
  const fmtInt = (n) => Number(n || 0).toLocaleString("ko-KR", {{ maximumFractionDigits: 0 }});
  const fmt1 = (n) => Number(n || 0).toLocaleString("ko-KR", {{ minimumFractionDigits: 1, maximumFractionDigits: 1 }});

  document.getElementById("lcTxt").textContent = D.lifecycle;
  document.getElementById("hashTxt").textContent = D.g_hash;
  document.getElementById("gatePill").textContent = `자체검사 오류 ${{D.err_cnt}}건 · 경보 ${{D.warn_cnt}}건`;

  const basePps = D.scenarios["기준"].pps;
  const hasMkt = typeof D.mkt_price === "number" && D.mkt_price > 0;
  const diffPct = hasMkt ? ((basePps - D.mkt_price) / D.mkt_price * 100) : 0;
  document.getElementById("kpiBasePps").textContent = `${{fmtPps(basePps)}}${{D.unit_pps}}`;
  document.getElementById("kpiGapTxt").textContent = hasMkt ? `종가 대비 ${{diffPct >= 0 ? "+" : ""}}${{diffPct.toFixed(1)}}% 차이` : "종가 없음 · 비교 확인 불가";
  document.getElementById("kpiMktSrc").textContent = D.mkt_src;
  document.getElementById("kpiMktPps").textContent = hasMkt ? `${{fmtPps(D.mkt_price)}}${{D.unit_pps}}` : "확인 불가";
  document.getElementById("kpiImpliedShort").textContent = D.implied_desc;
  document.getElementById("kpiEvEq").textContent = `EV ${{fmtInt(D.bridge.ev)}} / 지분 ${{fmtInt(D.bridge.eq)}} ${{D.unit_amt}}`;
  document.getElementById("kpiTvShare").textContent = `예측현가 ${{fmtInt(D.bridge.pv_fcff)}} · 영구현가 ${{fmtInt(D.bridge.pv_tv)}} (영구비중 ${{D.scenarios["기준"].tv_share}}%)`;
  document.getElementById("kpiRoicSpread").textContent = `${{D.roic_info.ronic.toFixed(1)}}% vs ${{D.roic_info.tv_wacc.toFixed(1)}}% (${{D.roic_info.spread >= 0 ? "+" : ""}}${{D.roic_info.spread.toFixed(2)}}%p)`;
  document.getElementById("kpiReinv").textContent = `영구 재투자율(g ÷ RONIC) ${{D.roic_info.reinv.toFixed(1)}}%`;
  document.getElementById("impliedNoteTxt").textContent = D.implied_desc;

  // 6-Stage Mentor Tabs
  let curStage = 0;
  const signedSet = new Set();
  const stages = D.mentor_session["단계"] || [];

  function renderStages() {{
    document.getElementById("signProgressTxt").textContent = `회계사 서명 ${{signedSet.size}} / ${{stages.length}} 단계`;
    const tabsEl = document.getElementById("stageTabs");
    tabsEl.innerHTML = stages.map((s, idx) => {{
      const isSigned = signedSet.has(s["번호"]);
      return `<button class="stage-tab${{idx === curStage ? " active" : ""}}${{isSigned ? " signed" : ""}}" data-st="${{idx}}">
        <span>${{isSigned ? "[서명]" : `0${{s["번호"]}}`}}</span><span>${{s["이름"]}}</span>
      </button>`;
    }}).join("");
    tabsEl.querySelectorAll("[data-st]").forEach(b => {{
      b.addEventListener("click", () => {{ curStage = Number(b.dataset.st); renderStages(); }});
    }});

    const st = stages[curStage];
    const isSigned = signedSet.has(st["번호"]);
    const panel = document.getElementById("mentorPanel");
    panel.innerHTML = `
      <div class="mp-summary">${{st["판정요약"]}}</div>
      <div class="mp-prose">${{st["멘토해설"]}}</div>
      <div class="mp-question">
        <div><strong>[회계사 검증 포인트]</strong> ${{st["질문"]}}</div>
        <button class="sign-btn${{isSigned ? " done" : ""}}" id="btnSignStage">
          ${{isSigned ? "[서명 완료] 이 단계 검토 확인됨 (클릭 시 해제)" : "이 단계 숫자·근거 검토 완료 서명"}}
        </button>
      </div>
    `;
    document.getElementById("btnSignStage").addEventListener("click", () => {{
      if (signedSet.has(st["번호"])) signedSet.delete(st["번호"]);
      else signedSet.add(st["번호"]);
      renderStages();
    }});
  }}
  renderStages();

  // 3P Scenario Cards
  const scenEl = document.getElementById("scenCards");
  scenEl.innerHTML = ["비관", "기준", "낙관"].map(sc => {{
    const info = D.scenarios[sc];
    const pColor = info.judge_3p === "Probable" ? "green" : "cyan";
    return `<div class="scen-card${{sc === "기준" ? " base" : ""}}">
      <div class="scen-head">
        <span>${{sc}} 시나리오</span>
        <span class="pill ${{pColor}}">${{info.judge_3p}}</span>
      </div>
      <div class="scen-pps">${{fmtPps(info.pps)}}${{D.unit_pps}} <span style="font-size:11.5px;color:var(--txt-3);font-weight:500">(WACC ${{info.wacc}}%)</span></div>
      <div class="scen-story">${{info.story || info.reason_3p || "-"}}</div>
    </div>`;
  }}).join("");

  // Sliders & 5x5 Heatmap (pure Python engine tensor lookup)
  const slRf = document.getElementById("slRf");
  const slG = document.getElementById("slG");
  const slM = document.getElementById("slM");
  if (!D.has_213) {{
    document.getElementById("rowMarginSlider").style.display = "none";
  }}

  function updateGridReadout() {{
    const ri = Number(slRf.value);
    const gi = Number(slG.value);
    const mi = D.has_213 ? Number(slM.value) : 0;
    document.getElementById("lblRf").textContent = D.rf_labels[ri];
    document.getElementById("lblG").textContent = D.g_labels[gi];
    if (D.has_213) document.getElementById("lblM").textContent = D.m_labels[mi];

    const cell = D.tensor[`${{ri}}_${{gi}}_${{mi}}`] || D.tensor["2_2_0"];
    document.getElementById("lrPps").textContent = `${{fmtPps(cell.pps)}}${{D.unit_pps}}`;
    document.getElementById("lrWaccG").textContent = `${{cell.wacc}}% / ${{cell.tv_g}}%`;
    document.getElementById("lrTvReinv").textContent = `${{cell.tv_share}}% / ${{cell.reinv}}%`;

    // Render 5x5 Heatmap for current Margin slice (mi)
    let tbl = `<table class="hm"><thead><tr><th>WACC \\ 영구 g</th>`;
    for (let gIdx = 0; gIdx < 5; gIdx++) {{
      const c0 = D.tensor[`2_${{gIdx}}_${{mi}}`];
      tbl += `<th>g ${{c0 ? c0.tv_g.toFixed(1) + "%" : D.g_labels[gIdx]}}</th>`;
    }}
    tbl += `</tr></thead><tbody>`;
    for (let rIdx = 0; rIdx < 5; rIdx++) {{
      const r0 = D.tensor[`${{rIdx}}_2_${{mi}}`];
      tbl += `<tr><th>WACC ${{r0 ? r0.wacc.toFixed(2) + "%" : D.rf_labels[rIdx]}}</th>`;
      for (let gIdx = 0; gIdx < 5; gIdx++) {{
        const c = D.tensor[`${{rIdx}}_${{gIdx}}_${{mi}}`];
        const isSel = (rIdx === ri && gIdx === gi);
        const ratio = hasMkt ? (c.pps / D.mkt_price) : 1;
        const bg = `rgba(109,123,214,${{Math.max(0, Math.min(0.4, 0.2 * ratio)).toFixed(2)}})`;
        tbl += `<td class="${{isSel ? "hm-center" : ""}}" style="background:${{bg}}">${{fmtInt(c.pps)}}</td>`;
      }}
      tbl += `</tr>`;
    }}
    tbl += `</tbody></table>`;
    document.getElementById("heatmapBox").innerHTML = tbl;
  }}
  [slRf, slG, slM].forEach(el => el.addEventListener("input", updateGridReadout));
  updateGridReadout();

  // SVG 1: EV to Equity 7-Item Waterfall & Exact Workbook Rows 19..25 Table
  function drawWaterfall() {{
    const B = D.bridge;
    const steps = [
      {{ label: "영업가치", val: B.ev, type: "total" }},
    ];
    if (Math.abs(B.nonop || 0) >= 0.5) steps.push({{ label: "(+)비영업", val: B.nonop, type: "add" }});
    if (Math.abs(B.cash || 0) >= 0.5) steps.push({{ label: "(+)현금성", val: B.cash, type: "add" }});
    if (Math.abs(B.debt || 0) >= 0.5) steps.push({{ label: "(-)차입금", val: -B.debt, type: "sub" }});
    if (Math.abs(B.pref || 0) >= 0.5) steps.push({{ label: "(-)우선주", val: -B.pref, type: "sub" }});
    if (Math.abs(B.nci || 0) >= 0.5) steps.push({{ label: "(-)비지배", val: -B.nci, type: "sub" }});
    if (Math.abs(B.db_liab || 0) >= 0.5) steps.push({{ label: "(-)퇴직급여", val: -B.db_liab, type: "sub" }});
    if (Math.abs(B.oth_adj || 0) >= 0.5) steps.push({{ label: "(±)기타", val: B.oth_adj, type: B.oth_adj >= 0 ? "add" : "sub" }});
    steps.push({{ label: "지분가치", val: B.eq, type: "total" }});
    const rows7 = B.rows_19_25 || [];
    let bTbl = `<table class="hm"><thead><tr><th>워크북 행</th><th>브리지 항목</th><th>금액 (${{D.unit_amt}})</th></tr></thead><tbody>`;
    bTbl += `<tr><td style="text-align:center">18행</td><td style="text-align:left;font-family:var(--font)">영업가치 (EV)</td><td>${{fmtInt(B.ev)}}</td></tr>`;
    rows7.forEach(r => {{
      const disp = Math.abs(r.signed) < 0.05 ? "-" : ((r.signed > 0 ? "+" : "") + fmtInt(r.signed));
      bTbl += `<tr><td style="text-align:center">${{r.row}}행</td><td style="text-align:left;font-family:var(--font)">${{r.label}}</td><td>${{disp}}</td></tr>`;
    }});
    bTbl += `<tr><td style="text-align:center;font-weight:800">26행</td><td style="text-align:left;font-family:var(--font);font-weight:800">지배주주 지분가치</td><td style="font-weight:800;color:var(--accent)">${{fmtInt(B.eq)}}</td></tr>`;
    bTbl += `</tbody></table>`;
    const btEl = document.getElementById("bridgeTableBox");
    if (btEl) btEl.innerHTML = bTbl;
    let running = 0;
    const bars = steps.map(s => {{
      if (s.type === "total") {{
        running = s.val;
        return {{ ...s, y0: 0, y1: s.val }};
      }}
      const prev = running;
      running += s.val;
      return {{ ...s, y0: Math.min(prev, running), y1: Math.max(prev, running) }};
    }});
    const maxV = Math.max(...bars.map(b => b.y1), 1) * 1.16;
    const W = 520, H = 225, padL = 18, padR = 18, padT = 26, padB = 38;
    const plotH = H - padT - padB;
    const colW = (W - padL - padR) / bars.length;
    const yPos = (v) => padT + plotH * (1 - Math.max(0, v) / maxV);

    let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
    svg += `<line x1="${{padL}}" y1="${{padT + plotH}}" x2="${{W - padR}}" y2="${{padT + plotH}}" stroke="rgba(255,255,255,0.18)" stroke-width="1"/>`;
    bars.forEach((b, i) => {{
      const x = padL + i * colW + colW * 0.16;
      const bw = colW * 0.68;
      const top = yPos(b.y1);
      const bot = yPos(b.y0);
      const bh = Math.max(3, bot - top);
      const fill = b.type === "total" ? "#a78bfa" : (b.type === "add" ? "#38bdf8" : "#fb7185");
      svg += `<rect x="${{x.toFixed(1)}}" y="${{top.toFixed(1)}}" width="${{bw.toFixed(1)}}" height="${{bh.toFixed(1)}}" rx="4" fill="${{fill}}" opacity="0.88"/>`;
      const disp = (b.val < 0 ? "-" : "") + fmtInt(Math.abs(b.val));
      svg += `<text x="${{(x + bw/2).toFixed(1)}}" y="${{(top - 6).toFixed(1)}}" fill="#eceef4" font-size="9.4" font-weight="700" text-anchor="middle">${{disp}}</text>`;
      svg += `<text x="${{(x + bw/2).toFixed(1)}}" y="${{H - 14}}" fill="#a7b0c4" font-size="9.2" text-anchor="middle">${{b.label}}</text>`;
    }});
    svg += `</svg>`;
    document.getElementById("waterfallSvgBox").innerHTML = svg;
  }}
  drawWaterfall();

  // SVG 2: Scenario Football Field vs Market Comparison Price
  function drawFootball() {{
    const pBear = D.scenarios["비관"].pps;
    const pBase = D.scenarios["기준"].pps;
    const pBull = D.scenarios["낙관"].pps;
    const vals = Object.values(D.tensor).map(x => x.pps);
    const mk = hasMkt ? [D.mkt_price] : [];
    const gMin = Math.min(...vals, pBear, ...mk) * 0.88;
    const gMax = Math.max(...vals, pBull, ...mk) * 1.10;
    const W = 520, H = 135, padL = 95, padR = 26;
    const xPos = (v) => padL + ((v - gMin) / Math.max(1, gMax - gMin)) * (W - padL - padR);

    let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
    // Row 1: 3 Scenarios
    svg += `<text x="12" y="44" fill="#a7b0c4" font-size="11.2" font-weight="700">시나리오 범위</text>`;
    svg += `<rect x="${{xPos(pBear)}}" y="30" width="${{Math.max(4, xPos(pBull) - xPos(pBear))}}" height="20" rx="10" fill="rgba(167,139,250,0.28)" stroke="#a78bfa"/>`;
    svg += `<circle cx="${{xPos(pBase)}}" cy="40" r="6" fill="#a78bfa"/>`;
    svg += `<text x="${{xPos(pBear)}}" y="24" fill="#a7b0c4" font-size="10" text-anchor="middle">비관 ${{fmtInt(pBear)}}</text>`;
    svg += `<text x="${{xPos(pBase)}}" y="64" fill="#e9d5ff" font-size="9.4" font-weight="700" text-anchor="middle">기준 ${{fmtInt(pBase)}}</text>`;
    svg += `<text x="${{xPos(pBull)}}" y="24" fill="#a7b0c4" font-size="10" text-anchor="middle">낙관 ${{fmtInt(pBull)}}</text>`;

    // Row 2: 125-Grid Min-Max
    const tMin = Math.min(...vals), tMax = Math.max(...vals);
    svg += `<text x="12" y="98" fill="#a7b0c4" font-size="11.2" font-weight="700">엔진 ${{Object.keys(D.tensor).length}}격자</text>`;
    svg += `<rect x="${{xPos(tMin)}}" y="85" width="${{Math.max(4, xPos(tMax) - xPos(tMin))}}" height="18" rx="9" fill="rgba(56,189,248,0.22)" stroke="#38bdf8"/>`;
    svg += `<text x="${{xPos(tMin)}}" y="118" fill="#7dd3fc" font-size="10" text-anchor="middle">${{fmtInt(tMin)}}</text>`;
    svg += `<text x="${{xPos(tMax)}}" y="118" fill="#7dd3fc" font-size="10" text-anchor="middle">${{fmtInt(tMax)}}</text>`;

    // Market Reference Line
    if (hasMkt) {{
      const xm = xPos(D.mkt_price);
      svg += `<line x1="${{xm}}" y1="14" x2="${{xm}}" y2="122" stroke="#fbbf24" stroke-width="2" stroke-dasharray="4,3"/>`;
      svg += `<text x="${{xm}}" y="12" fill="#fbbf24" font-size="10.5" font-weight="800" text-anchor="middle">종가 ${{fmtPps(D.mkt_price)}}</text>`;
    }} else {{
      svg += `<text x="${{W - padR}}" y="12" fill="#a7b0c4" font-size="10.5" text-anchor="end">종가 없음 · 비교 확인 불가</text>`;
    }}
    svg += `</svg>`;
    document.getElementById("footballSvgBox").innerHTML = svg;
  }}
  drawFootball();

  // SVG 3: Revenue Bars + Operating Margin Line
  function drawRevMargin() {{
    const S = D.series;
    const W = 520, H = 225, padL = 34, padR = 34, padT = 26, padB = 36;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const maxRev = Math.max(...S.map(s => s.rev), 1) * 1.18;
    const minM = Math.min(0, ...S.map(s => s.opm));
    const maxM = Math.max(...S.map(s => s.opm), 15) * 1.18;
    const colW = plotW / Math.max(1, S.length);
    const yRev = (v) => padT + plotH * (1 - v / maxRev);
    const yOpm = (m) => padT + plotH * (1 - (m - minM) / Math.max(1, maxM - minM));

    let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
    let pts = [];
    S.forEach((s, i) => {{
      const cx = padL + i * colW + colW / 2;
      const bw = colW * 0.56;
      const top = yRev(s.rev);
      const bh = Math.max(2, padT + plotH - top);
      const fill = s.kind === "실적" ? "rgba(148,163,184,0.45)" : "rgba(56,189,248,0.62)";
      svg += `<rect x="${{(cx - bw/2).toFixed(1)}}" y="${{top.toFixed(1)}}" width="${{bw.toFixed(1)}}" height="${{bh.toFixed(1)}}" rx="3" fill="${{fill}}"/>`;
      svg += `<text x="${{cx.toFixed(1)}}" y="${{H - 12}}" fill="#a7b0c4" font-size="9.8" text-anchor="middle">${{s.id}}</text>`;
      const py = yOpm(s.opm);
      pts.push(`${{cx.toFixed(1)}},${{py.toFixed(1)}}`);
    }});
    svg += `<polyline fill="none" stroke="#34d399" stroke-width="2.4" points="${{pts.join(" ")}}"/>`;
    S.forEach((s, i) => {{
      const cx = padL + i * colW + colW / 2;
      const py = yOpm(s.opm);
      svg += `<circle cx="${{cx.toFixed(1)}}" cy="${{py.toFixed(1)}}" r="3.6" fill="#34d399"/>`;
      svg += `<text x="${{cx.toFixed(1)}}" y="${{(py - 7).toFixed(1)}}" fill="#6ee7b7" font-size="9.6" font-weight="700" text-anchor="middle">${{s.opm.toFixed(1)}}%</text>`;
    }});
    svg += `</svg>`;
    document.getElementById("revMarginSvgBox").innerHTML = svg;
  }}
  drawRevMargin();

  // SVG 4: Reverse-DCF Curve vs Market Price
  function drawReverseCurve() {{
    const C = D.rev_curve;
    const W = 520, H = 225, padL = 48, padR = 22, padT = 24, padB = 36;
    const plotW = W - padL - padR, plotH = H - padT - padB;
    const allP = C.map(c => c.pps).concat(hasMkt ? [D.mkt_price] : []);
    const minP = Math.min(...allP) * 0.9, maxP = Math.max(...allP) * 1.1;
    const yP = (v) => padT + plotH * (1 - (v - minP) / Math.max(1, maxP - minP));

    let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
    if (hasMkt) {{
      const ym = yP(D.mkt_price);
      svg += `<line x1="${{padL}}" y1="${{ym.toFixed(1)}}" x2="${{W - padR}}" y2="${{ym.toFixed(1)}}" stroke="#fbbf24" stroke-width="1.8" stroke-dasharray="5,3"/>`;
      svg += `<text x="${{W - padR - 4}}" y="${{(ym - 6).toFixed(1)}}" fill="#fbbf24" font-size="10.2" font-weight="700" text-anchor="end">종가 ${{fmtPps(D.mkt_price)}}${{D.unit_pps}}</text>`;
    }} else {{
      svg += `<text x="${{W - padR - 4}}" y="16" fill="#a7b0c4" font-size="10.2" text-anchor="end">종가 없음 · 역산 확인 불가</text>`;
    }}

    let pts = [];
    C.forEach((c, i) => {{
      const x = padL + (i / Math.max(1, C.length - 1)) * plotW;
      const y = yP(c.pps);
      pts.push(`${{x.toFixed(1)}},${{y.toFixed(1)}}`);
    }});
    svg += `<polyline fill="none" stroke="#a78bfa" stroke-width="2.5" points="${{pts.join(" ")}}"/>`;
    C.forEach((c, i) => {{
      const x = padL + (i / Math.max(1, C.length - 1)) * plotW;
      const y = yP(c.pps);
      svg += `<circle cx="${{x.toFixed(1)}}" cy="${{y.toFixed(1)}}" r="3.8" fill="#a78bfa"/>`;
      if (i % 2 === 0 || i === C.length - 1) {{
        svg += `<text x="${{x.toFixed(1)}}" y="${{(y - 8).toFixed(1)}}" fill="#e9d5ff" font-size="9.6" text-anchor="middle">${{fmtInt(c.pps)}}</text>`;
        svg += `<text x="${{x.toFixed(1)}}" y="${{H - 12}}" fill="#a7b0c4" font-size="9.8" text-anchor="middle">${{c.x_label}}</text>`;
      }}
    }});
    svg += `</svg>`;
    document.getElementById("reverseSvgBox").innerHTML = svg;
  }}
  drawReverseCurve();

  // Render Ontology, Variable Horizon, Multi-Stream Table, 2D Breakeven & 18-Gate Scorecard
  function renderOntologyPanel() {{
    const OP = D.ontology_panel || {{}};
    const nDet = OP.n_detail || 5, nFd = OP.n_fade || 0, totY = OP.total_years || 5;
    document.getElementById("ontBadgeNote").textContent = `${{OP.archetype || "표준 원형"}} · ${{OP.moat_tier || ""}}`;
    let hzHtml = `<strong>[${{totY}}개년 추정창 · 상세 ${{nDet}}년${{nFd > 0 ? " + 수렴 " + nFd + "년" : ""}}${{OP.yearly_wacc ? " · 연도별 WACC 수렴" : ""}}]</strong> ${{OP.horizon_rationale || ""}}`;
    if (totY > 5 && OP.pps_5yr_unextended > 0) {{
      const sgn = OP.ext_diff_pct >= 0 ? "+" : "";
      hzHtml += `<br/><span>5년 미연장 대조가(A-249): ${{fmtPps(OP.pps_5yr_unextended)}}${{D.unit_pps}} / ${{totY}}년 연장 적용가(A-250): ${{fmtPps(OP.pps_extended)}}${{D.unit_pps}} (${{sgn}}${{OP.ext_diff_pct}}%)</span>`;
    }}
    document.getElementById("ontHorizonSummary").innerHTML = hzHtml;

    const stList = OP.streams || [];
    let stTbl = `<table class="hm"><thead><tr><th>스트림</th><th>인과 동인 방식</th><th>최근 실적 (${{D.unit_amt}})</th><th>예측 말 (${{D.unit_amt}})</th></tr></thead><tbody>`;
    stList.forEach(s => {{
      stTbl += `<tr><td style="text-align:left;font-family:var(--font);font-weight:700">${{s.no}}. ${{s.name}}</td><td style="text-align:left;font-family:var(--font);color:var(--txt-2)">${{s.mode}}</td><td>${{fmtInt(s.rev_base)}}</td><td>${{fmtInt(s.rev_end)}}</td></tr>`;
    }});
    stTbl += `</tbody></table>`;
    document.getElementById("streamTableBox").innerHTML = stTbl;

    const F2 = OP.frontier_2d || {{}};
    const pairs = F2.pairs || [];
    let f2Html = `<table class="hm"><thead><tr><th>전제 매출 CAGR</th><th>예측 말 매출 (${{D.unit_amt}})</th><th>이 종가에 필요한 영구이익률</th></tr></thead><tbody>`;
    if (pairs.length > 0) {{
      pairs.forEach(p => {{
        f2Html += `<tr><td>연 ${{Number(p.매출CAGR_pct).toFixed(1)}}%</td><td>${{fmtInt(p.최종연도매출)}}</td><td style="color:var(--amber);font-weight:700">${{Number(p.요구영구영업이익률_pct).toFixed(2)}}%</td></tr>`;
      }});
    }} else {{
      f2Html += `<tr><td>기준 연 ${{Number(F2.base_cagr || 0).toFixed(1)}}%</td><td>-</td><td>${{F2.imp_opm != null ? Number(F2.imp_opm).toFixed(2) + "%" : "탐색 범위 밖"}}</td></tr>`;
    }}
    f2Html += `</tbody></table>`;
    document.getElementById("frontier2dBox").innerHTML = f2Html;

    const gates = OP.gates || [];
    document.getElementById("gate18CountTxt").textContent = `${{OP.pass_cnt || gates.length}} / ${{OP.total_gates || gates.length}} 관문 통과`;
    let gTbl = `<table class="hm"><thead><tr><th>코드</th><th>검증 항목 및 측정값</th><th>판정</th></tr></thead><tbody>`;
    gates.forEach(gt => {{
      const ok = gt["판정"] === "통과";
      const badge = `<span class="pill ${{ok ? "green" : "amber"}}">${{gt["판정"]}}</span>`;
      gTbl += `<tr><td style="text-align:center;font-weight:700">${{gt["코드"]}}</td><td style="text-align:left;font-family:var(--font)"><div><strong>${{gt["항목"]}}</strong></div><div style="font-size:11.3px;color:var(--cyan)">${{gt["측정치"]}}</div><div style="font-size:11.2px;color:var(--txt-2)">${{gt["근거"]}}</div></td><td style="text-align:center">${{badge}}</td></tr>`;
    }});
    gTbl += `</tbody></table>`;
    document.getElementById("gates18TableBox").innerHTML = gTbl;
  }}
  renderOntologyPanel();

  // Copy Claude Duet Follow-up Prompt
  document.getElementById("btnCopyDuetPrompt").addEventListener("click", () => {{
    const promptTxt = `[Claude Duet × ADDER 다모다란 방법론 후속 검토]\n` +
      `대상: ${{D.company}} (평가기준일 ${{D.val_date}}, 가정해시 ${{D.g_hash}})\n` +
      `현재 기준 주당가치: ${{fmtPps(basePps)}}${{D.unit_pps}} (WACC ${{D.wacc_info.wacc}}%, 영구ROIC ${{D.roic_info.ronic}}%, 영구비중 ${{D.scenarios["기준"].tv_share}}%)\n` +
      `서명 완료 단계: ${{signedSet.size}}/${{stages.length}}\n` +
      `요청: 미서명 단계의 핵심 반론 시나리오와 차기 분기 공시에서 대조할 실무 체크리스트 3가지를 정리해 줘.`;
    navigator.clipboard.writeText(promptTxt);
    const btn = document.getElementById("btnCopyDuetPrompt");
    btn.textContent = "Duet 프롬프트 복사 완료";
    setTimeout(() => {{ btn.textContent = "Claude Duet 후속 브리핑 프롬프트 복사"; }}, 2200);
  }});
}})();
</script>
</body>
</html>
"""
    for bad in 금지어:
        if bad in html_doc:
            raise ValueError(f"금지어 위반 검출: {bad}")
    return html_doc


def main():
    ap = argparse.ArgumentParser(description="ADDER × Claude Duet 다모다란 방법론 6단계 인터랙티브 가치평가 리포트 생성기")
    ap.add_argument("가정", help="ADDER v13 가정.json 경로")
    ap.add_argument("-o", "--출력", default="다모다란_듀엣리포트.html", help="생성할 단일 HTML 보고서 경로")
    ap.add_argument("--세션", default=None, help="멘토세션 JSON 저장 경로(선택)")
    ap.add_argument("--종가", type=float, default=None, help="비교 기준가(종가) 직접 지정(선택)")
    a = ap.parse_args()

    payload, session_obj = build_duet_bundle(a.가정, a.종가)
    html_out = render_html(payload)
    try:                                                     # 재무 용어 · 개념 이름의 첫 등장에 짧은 풀이(용어표 「첫풀이」 · 화면에 박힌 글만)
        import 용어                                            # noqa: PLC0415
        html_out = 용어.첫풀이HTML(html_out)[0]
    except (OSError, ValueError, KeyError):
        pass

    os.makedirs(os.path.dirname(os.path.abspath(a.출력)) or ".", exist_ok=True)
    with io.open(a.출력, "w", encoding="utf-8") as f:
        f.write(html_out)

    if a.세션:
        os.makedirs(os.path.dirname(os.path.abspath(a.세션)) or ".", exist_ok=True)
        with io.open(a.세션, "w", encoding="utf-8") as f:
            json.dump(session_obj, f, ensure_ascii=False, indent=2)

    print(f"[완료] {payload['company']} 다모다란 듀엣 리포트 생성: {a.출력} ({len(payload['tensor'])}격자 엔진 계산 완료 · 금지어 0건)")


if __name__ == "__main__":
    main()
