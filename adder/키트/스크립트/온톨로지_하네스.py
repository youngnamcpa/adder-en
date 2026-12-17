# -*- coding: utf-8 -*-
"""온톨로지_하네스: 비금융 전 업종 가치동인 온톨로지(L1~L6 x A1~A8), 자율 가변 추정연차(T1~T4 및 CYC),
회계사 평가실무 NOA/WC/TAX 정밀 검산, 10년 사이클 중립마진 산출, 미국 R&D 자본화 및 내재 자본구조 그림자 진단,
반증 가능한 18대 합리성 검증 게이트(18개 전 게이트 결함 주입 단위테스트 포함) 모듈.
"""
from __future__ import annotations

import copy
import math
import re
import statistics
from typing import Any


def _f(v: Any, default: float = 0.0) -> float:
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        fv = float(v)
        if not math.isnan(fv) and not math.isinf(fv):
            return fv
    return float(default)


def _가정rf(w: Any, default: float = 0.0) -> float:
    """가정 `WACC.<구간>` 의 무위험이자율. 직접이면 Rf, 부도스프레드차감이면 국채수익률 − 부도스프레드(엔진 wacc.py 와 같은 식)."""
    w = w if isinstance(w, dict) else {}
    if isinstance(w.get("Rf"), (int, float)):
        return _f(w["Rf"], default)
    if isinstance(w.get("국채수익률"), (int, float)):
        return _f(w["국채수익률"]) - _f(w.get("부도스프레드"))
    return float(default)


def _median(vals: list[float], default: float = 0.0) -> float:
    clean = [float(x) for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(float(x))]
    if not clean:
        return float(default)
    return float(statistics.median(clean))


def _mean(vals: list[float], default: float = 0.0) -> float:
    clean = [float(x) for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(float(x))]
    if not clean:
        return float(default)
    return float(sum(clean) / len(clean))


def pooled_cost_ratio(cost_series: dict[str, float], rev_series: dict[str, float], periods: list[str]) -> float:
    """단일 연도 스팟 비율 왜곡을 방지하기 위해 구간 누적 합계 비율(원가 합계 / 매출 합계)을 산출한다."""
    num = sum(max(0.0, _f(cost_series.get(p))) for p in periods)
    den = sum(max(0.0, _f(rev_series.get(p))) for p in periods)
    if den <= 0:
        return 0.0
    return round(num / den, 6)


def resolve_3yr_carve_series(
    spec: Any,
    h_periods: list[str],
    capex_series: dict[str, float] | None = None,
) -> dict[str, float]:
    """설비미지급금·미지급배당금·이용자예수금 분리액을 3개 실적연도 모두 대칭으로 산출한다.
    시계열 dict가 주어지면 그대로 사용하고, 기준일 스칼라만 주어지면 연도별 유형자산취득(또는 동일 금액) 비율로 3개년에 대칭 배분해
    기타운전자본 중앙값과 차입성 부채(218) 사이의 연도별 비대칭 이중반영을 원천 차단한다.
    """
    if not h_periods:
        return {}
    if isinstance(spec, dict):
        return {p: max(0.0, round(_f(spec.get(p)), 4)) for p in h_periods}
    scalar_v = max(0.0, _f(spec, 0.0))
    if scalar_v <= 0.0:
        return {p: 0.0 for p in h_periods}
    p_last = h_periods[-1]
    cap_last = _f((capex_series or {}).get(p_last), 0.0)
    if capex_series and cap_last > 0.0:
        out: dict[str, float] = {}
        for p in h_periods:
            ratio_p = min(1.8, max(0.35, _f(capex_series.get(p), cap_last) / cap_last))
            out[p] = round(scalar_v * (1.0 if p == p_last else ratio_p), 4)
        return out
    return {p: round(scalar_v, 4) for p in h_periods}


def compute_clean_wc_metrics(
    src: dict[str, dict[str, float]],
    h_periods: list[str],
    capex_ap_carve: Any = 0.0,
    div_ap_carve: Any = 0.0,
    float_liab_carve: Any = 0.0,
    flow_scale: dict[str, float] | None = None,
) -> dict[str, Any]:
    """당기법인세자산(12)·당기법인세부채(41) 및 3개년 대칭 분리된 비영업 설비미지급금·미지급배당금·금융성 예수금을 배제한
    3개년 중앙값 365일 운전자본 지표를 산출한다.
    Note: src['36'] 또는 src['43']이 이미 컴파일 단계에서 3개년 분리된 금액으로 적재된 경우 중복 차감하지 않도록 caller가 원천 분리 전/후를 구분한다.
    """
    if not h_periods:
        return {
            "dso": 30.0, "dio": 30.0, "dpo": 30.0, "other_nwc_ratio": 0.0,
            "dso_hist": [], "dio_hist": [], "dpo_hist": [], "other_nwc_hist": [],
            "capex_carve_3yr": {}, "div_carve_3yr": {}, "float_carve_3yr": {},
        }
    cap_3yr = resolve_3yr_carve_series(capex_ap_carve, h_periods, src.get("80"))
    div_3yr = resolve_3yr_carve_series(div_ap_carve, h_periods, None)
    flt_3yr = resolve_3yr_carve_series(float_liab_carve, h_periods, src.get("62"))

    dso_hist: list[float] = []
    dio_hist: list[float] = []
    dpo_hist: list[float] = []
    onwc_hist: list[float] = []
    for p in h_periods:
        # 누계 열(분기 · 반기)의 매출 · 매출원가는 연환산해 잔액과 견준다(flow_scale = {기간: 12 ÷ 개월}). 없으면 1
        k_p = _f((flow_scale or {}).get(p), 1.0) or 1.0
        rev_p = max(1.0, _f((src.get("62") or {}).get(p)) * k_p)
        cogs_p = max(1.0, _f((src.get("63") or {}).get(p)) * k_p)
        ar_p = _f((src.get("10") or {}).get(p))
        inv_p = _f((src.get("11") or {}).get(p))
        ap_p = _f((src.get("34") or {}).get(p))
        dso_hist.append(round(min(260.0, max(1.0, ar_p / rev_p * 365.0)), 2))
        dio_hist.append(round(min(650.0, max(0.0, inv_p / cogs_p * 365.0)), 2))
        dpo_hist.append(round(min(260.0, max(2.0, ap_p / cogs_p * 365.0)), 2))

        # Apply 3-year symmetric carve-out across H36 (기타지급채무) and H43 (기타유동부채) without going negative
        raw_36 = _f((src.get("36") or {}).get(p))
        raw_43 = _f((src.get("43") or {}).get(p))
        need_carve_ap = cap_3yr.get(p, 0.0) + div_3yr.get(p, 0.0)
        take_36 = min(raw_36, need_carve_ap)
        rem_carve_43 = max(0.0, need_carve_ap - take_36) + flt_3yr.get(p, 0.0)
        clean_36 = max(0.0, raw_36 - take_36)
        clean_43 = max(0.0, raw_43 - rem_carve_43)

        # H12(당기법인세자산) 및 H41(당기법인세부채) 원천 배제
        onwc_amt = (
            _f((src.get("14") or {}).get(p))
            + _f((src.get("15") or {}).get(p))
            - _f((src.get("35") or {}).get(p))
            - clean_36
            - _f((src.get("40") or {}).get(p))
            - clean_43
        )
        onwc_hist.append(round(max(-0.55, min(0.35, onwc_amt / rev_p)), 6))

    return {
        "dso": round(_median(dso_hist, dso_hist[-1]), 1),
        "dio": round(_median(dio_hist, dio_hist[-1]), 1),
        "dpo": round(_median(dpo_hist, dpo_hist[-1]), 1),
        "other_nwc_ratio": round(_median(onwc_hist, onwc_hist[-1]), 4),
        "dso_hist": dso_hist,
        "dio_hist": dio_hist,
        "dpo_hist": dpo_hist,
        "other_nwc_hist": onwc_hist,
        "other_nwc_raw_last": onwc_amt,
        "capex_carve_3yr": cap_3yr,
        "div_carve_3yr": div_3yr,
        "float_carve_3yr": flt_3yr,
    }


def move_carveouts_to_excluded_row(src: dict[str, dict[str, float]], h_periods: list[str], wc_metrics: dict[str, Any]) -> None:
    """설비미지급금 · 미지급배당금 · 예수금 분리액을 영업부채(36 · 43)에서 운전자본 밖의 유동금융부채(42)로 옮긴다.

    예측 운전자본 비율만 분리 기준으로 구하고 기준일 잔액은 그대로 두면, 첫해 운전자본 증감에서 한 번, 시점가정 218에서 또 한 번 빠진다.
    유동부채 합계는 그대로다. 영업부채 잔액보다 큰 분리액은 계정 분류가 틀린 것이므로 멈춘다.
    """
    for p in h_periods:
        ap_like = wc_metrics["capex_carve_3yr"].get(p, 0.0) + wc_metrics["div_carve_3yr"].get(p, 0.0)
        flt = wc_metrics["float_carve_3yr"].get(p, 0.0)
        if ap_like + flt <= 0.0:
            continue
        take36 = min(max(0.0, _f((src.get("36") or {}).get(p))), ap_like)
        take43 = ap_like - take36 + flt
        if take43 > _f((src.get("43") or {}).get(p)) + 0.01:
            raise ValueError(
                f"{p} 분리액 {ap_like + flt:,.2f}이(가) 미지급금(36)과 기타유동부채(43) 잔액 {_f((src.get('36') or {}).get(p)) + _f((src.get('43') or {}).get(p)):,.2f}보다 큽니다. "
                "설비미지급금이 매입채무에 섞여 있으면 설계도의 매입채무에서 미지급금으로 나눠 적으십시오."
            )
        src["36"][p] = round(_f((src.get("36") or {}).get(p)) - take36, 4)
        src["43"][p] = round(_f((src.get("43") or {}).get(p)) - take43, 4)
        src["42"][p] = round(_f((src.get("42") or {}).get(p)) + take36 + take43, 4)


def compute_historical_cycle_metrics(cycle_rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """10개년 이상 공시 실적 시계열([{'연도': 2016, '매출액': ..., '영업이익': ...}, ...])로부터
    완결 사이클 누적 풀링 영업이익률, 중앙값, 정상조업 구간 풀링 영업이익률, 장기 복합성장률(CAGR)을 직접 산출한다.
    """
    valid = [r for r in (cycle_rows or []) if isinstance(r, dict) and _f(r.get("매출액")) > 0]
    if len(valid) < 5:
        return None
    tot_rev = sum(_f(r["매출액"]) for r in valid)
    tot_oi = sum(_f(r["영업이익"]) for r in valid)
    opms = [round(_f(r["영업이익"]) / _f(r["매출액"]), 4) for r in valid]
    pooled_all = round(tot_oi / max(1.0, tot_rev), 4)
    med_all = round(_median(opms, pooled_all), 4)

    # Normal operating years excluding pre-acquisition restructuring crisis years (OPM < -15% explicitly flagged or structural)
    norm_rows = [r for r in valid if not r.get("구조조정특이연도")]
    if len(norm_rows) >= 4 and len(norm_rows) < len(valid):
        norm_pooled = round(sum(_f(r["영업이익"]) for r in norm_rows) / max(1.0, sum(_f(r["매출액"]) for r in norm_rows)), 4)
    else:
        norm_pooled = pooled_all

    n_span = max(1, len(valid) - 1)
    cycle_cagr = round((_f(valid[-1]["매출액"]) / max(1.0, _f(valid[0]["매출액"]))) ** (1.0 / n_span) - 1.0, 4)
    return {
        "표본연수": len(valid),
        "시작연도": valid[0].get("연도"),
        "종료연도": valid[-1].get("연도"),
        "전체기간_누적풀링영업이익률": pooled_all,
        "전체기간_중앙값영업이익률": med_all,
        "정상조업_누적풀링영업이익률": norm_pooled,
        "최고영업이익률": round(max(opms), 4),
        "최저영업이익률": round(min(opms), 4),
        "사이클_장기매출CAGR": cycle_cagr,
        "연도별요약": [
            {"연도": r.get("연도"), "매출액": round(_f(r["매출액"]), 1), "영업이익": round(_f(r["영업이익"]), 1), "영업이익률_pct": round(_f(r["영업이익"]) / _f(r["매출액"]) * 100.0, 2)}
            for r in valid
        ],
    }


def compute_statutory_tax_schedule(
    ebit_by_scen: dict[str, dict[str, float]],
    ax_fc: list[str],
    tax_rate: float,
    nol_bal: float = 0.0,
    is_sme: bool = False,
    curr: str = "KRW",
) -> dict[str, Any]:
    """이월결손금 기초잔액에 법정 공제한도(한국 법인세법 제13조제1항 단서 대기업 80%/중소기업 100%, 미국 IRC 172(a)(2) 80%)와
    적용 한계세율을 곱한 연도별 법인세 절감액 스케줄(A-204, 영구기간 0)을 산출한다.
    """
    cap_rate = 1.0 if (str(curr).upper() == "KRW" and is_sme) else 0.80
    shield_by_scen: dict[str, dict[str, float]] = {}
    used_by_scen: dict[str, dict[str, float]] = {}
    rem_by_scen: dict[str, float] = {}

    for sc_k in ("비관", "기준", "낙관"):
        ebit_sc = ebit_by_scen.get(sc_k) or {}
        rem = max(0.0, float(nol_bal))
        sc_shield: dict[str, float] = {}
        sc_used: dict[str, float] = {}
        for col in ax_fc:
            oi_p = max(0.0, _f(ebit_sc.get(col)))
            use_nol = min(rem, round(oi_p * cap_rate, 4)) if (rem > 0.0 and oi_p > 0.0) else 0.0
            sc_used[col] = round(use_nol, 4)
            sc_shield[col] = round(use_nol * tax_rate, 4)
            rem = max(0.0, round(rem - use_nol, 4))
        sc_shield["TV"] = 0.0
        sc_used["TV"] = 0.0
        shield_by_scen[sc_k] = sc_shield
        used_by_scen[sc_k] = sc_used
        rem_by_scen[sc_k] = rem

    law_cite = (
        "법인세법 제13조제1항 단서 및 조세특례제한법 제6조제1항(중소기업 과세표준 100% 한도)"
        if (str(curr).upper() == "KRW" and is_sme)
        else ("법인세법 제13조제1항 단서(각 사업연도 소득의 80% 공제 한도)" if str(curr).upper() == "KRW" else "미국 IRC Section 172(a)(2)(과세소득 80% 공제 한도)")
    )
    return {
        "공제한도율": cap_rate,
        "적용세율": round(tax_rate, 5),
        "기초결손금": round(max(0.0, float(nol_bal)), 2),
        "근거법령": law_cite,
        "세효과스케줄": shield_by_scen,
        "결손금사용액": used_by_scen,
        "예측말미공제잔액": rem_by_scen,
        "기준_누적세효과합계": round(sum(v for k, v in shield_by_scen["기준"].items() if k != "TV"), 2),
    }


MOAT_SPREAD_BANDS = {
    "Tier0_경쟁균형": {"권장상한_bp": 50, "경보상한_bp": 150, "설명": "범용 제조·원자재·진입장벽 낮은 경쟁 시장(영구 RONIC이 WACC 부근으로 수렴)"},
    "Tier1_일반해자": {"권장상한_bp": 350, "경보상한_bp": 500, "설명": "규모의 경제·공정 노하우·유통망 우위(제한적 초과수익 유지)"},
    "Tier2_구조적독점해자": {"권장상한_bp": 750, "경보상한_bp": 950, "설명": "양면 네트워크 효과·회원제 생태계·과점 기술 해자"},
}


def 덧표지이름들() -> tuple:
    """`메타.생애주기.덧표지` 가 받는 이름 목록. 레터 원고 요건(`레터이야기.덧표지들`)이 받는 목록 하나를 컴파일러도 읽는다."""
    import 레터이야기                                     # noqa: PLC0415
    return tuple(레터이야기.덧표지들)


def 덧표지로(보조표지: list) -> list:
    """온톨로지 보조표지(M1_경기순환 따위 판정 코드)에서 `메타.생애주기.덧표지` 에 쓸 이름. 덧표지 이름 목록에 있는 것만 쓴다.
    판정 코드는 이름 목록에 없으므로 쓰지 않는다. 코드는 `_raw/온톨로지_판정.json` 에 남는다. 경기순환 · 원자재 덧표지는 레터가
    가격변수를 받고 사이클 판정(정상화.사이클판정)의 재료가 되므로, 설비 비율로 고른 원형 코드를 그 자리에 옮기지 않는다."""
    이름 = 덧표지이름들()
    return [x for x in (보조표지 or []) if x in 이름]


def 보조표지로(덧표지: list) -> list:
    """`메타.생애주기.덧표지` 를 컴파일러 안 보조표지 판정 코드로 읽는다(온톨로지 판정이 없을 때의 대용). 경기순환 이름은 M1_경기순환 으로."""
    낸 = [("%s" % x) for x in (덧표지 or [])]
    if "경기순환" in 낸 and "M1_경기순환" not in 낸:
        낸.append("M1_경기순환")
    return 낸

ARCHETYPE_SPECS = {
    "A1_설비집약_사이클": {
        "원형명": "설비 집약 제조",
        "설명": "자체 생산라인·팹 능력이 물량 상한을 정하고 감가상각·설비유지비 비중이 높은 경기순환 제조",
        "권장매출경로": "다구분 물량·단가 분리 및 사이클 변곡·중립 단가 수렴",
        "권장원가배선": "물량단위원가 + 물량연동 인원(탄력성) + 영업이익 연동 성과급",
        "권장투자배선": "상각연동 유지투자 + 확정 증설 프로젝트(건설중 리드타임)",
        "기본해자등급": "Tier1_일반해자",
    },
    "A2_조립_팹리스_장비": {
        "원형명": "조립 제조",
        "설명": "실물 제품·반도체 시스템 출하 물량과 평균판매단가(ASP) 및 파운드리·부품 원가가 손익을 좌우하는 팹리스·장비·조립 제조",
        "권장매출경로": "수준(직접 물량x단가) 또는 다구분 물량·단가 분리",
        "권장원가배선": "물량·매출 연동 파운드리·부품원가 + 연구개발 인력 연동",
        "권장투자배선": "상각연동 유지투자 + 매출자본비율(Sales-to-Capital) 성장 재투자",
        "기본해자등급": "Tier1_일반해자",
    },
    "A3_소프트웨어_AI_구독": {
        "원형명": "소프트웨어(라이선스)",
        "설명": "실물 재고 없이 코드·라이선스·구독(ARR/RPO)으로 반복 매출을 창출하고 연구개발·인력 레버리지가 작동하는 순수 소프트웨어",
        "권장매출경로": "다구분 구독·라이선스 스트림 + 고성장 수렴창",
        "권장원가배선": "매출액비율(클라우드 호스팅) + 인력지수 연동",
        "권장투자배선": "상각연동 유지투자 + 매출자본비율 재투자",
        "기본해자등급": "Tier2_구조적독점해자",
    },
    "A4_바이오_제약": {
        "원형명": "바이오(파이프라인)",
        "설명": "상업화 의약품 포트폴리오와 임상 성공확률(PoS) 조정 파이프라인 및 특허·계약 수명이 결합된 제약·바이오",
        "권장매출경로": "상업화 제품군(판가 침식 반영) + 위험조정 파이프라인 + 중요 특허·계약 수명 검토",
        "권장원가배선": "생산원가(물량·매출 연동) + 경상연구개발비·무형자산취득 총지출 보존",
        "권장투자배선": "GMP 설비 유지·증설 + 비상각 영업권 왜곡 없는 무형 상각 정합",
        "기본해자등급": "Tier1_일반해자",
    },
    "A5_수주_중공업_방산": {
        "원형명": "수주 산업",
        "설명": "수주잔고 저량 굴림(기초잔고 + 신규수주 - 건조소진)으로 매출이 인식되고 진행기준 순계약자산(미청구공사·선수금 결제조건)이 변동하는 조선·방산·중공업",
        "권장매출경로": "수준(수주잔고 저량x소진율 + 인도선가 디플레이터)",
        "권장원가배선": "명목 잔고 단위 시 매출액비율 원가(이중 물가가산 차단) + 물량연동 인원",
        "권장투자배선": "도크·야드 유지투자 + 매출자본비율 증설 + 수주잔고 회수완성창 반영",
        "기본해자등급": "Tier1_일반해자",
    },
    "A6_유통_회원제소매_물류": {
        "원형명": "유통 · 소매",
        "설명": "점포 저량x점포당 매출(+연회비) 또는 물류 처리물량x단가 구조로 낮은 영업이익률과 높은 자본회전율이 결합된 유통·물류",
        "권장매출경로": "수준(점포 저량x점포당매출 / 택배 상자x단가) + 연회비·계약물류 분리",
        "권장원가배선": "3개년 풀링 매입·하역 변동원가율 + 물량연동 현장인력 + 리스 상호배타 정합",
        "권장투자배선": "출점·풀필먼트 매출자본비율 재투자 + 운전자본 회전일수 유지",
        "기본해자등급": "Tier1_일반해자",
    },
    "A7_플랫폼_커머스": {
        "원형명": "플랫폼 · 중개",
        "설명": "검색광고·커머스 수수료·핀테크·콘텐츠 다중 스트림과 주요 상장 관계기업 투자지분이 결합된 양면 플랫폼",
        "권장매출경로": "4~6개 사업부문 분리(광고·커머스 Take-Rate·핀테크·콘텐츠·클라우드)",
        "권장원가배선": "파트너정산·결제수수료 변동비 + 개발인력 준고정비",
        "권장투자배선": "데이터센터·AI GPU 매출자본비율 설비투자 + 관계기업 지분 투시 시가·처분세효과 반영",
        "기본해자등급": "Tier2_구조적독점해자",
    },
    "A8_구조전환_턴어라운드": {
        "원형명": "경공업 · 소비재",
        "설명": "구조적 적자 또는 사업 재편 구간으로 유동성 생존 점검과 흑자전환 뒤 최소 2년 정상 확인창이 필요한 전환 기업",
        "권장매출경로": "유지 사업과 구조조정 사업 분리 + 보수적 기저율 수렴",
        "권장원가배선": "고정비 절감 경로 명시 + 예측발생 결손금 이월공제",
        "권장투자배선": "필수 유지투자 하한 보존",
        "기본해자등급": "Tier0_경쟁균형",
    },
}


def 누계개월(기간ID: str) -> float:
    """실적 열 ID 의 개월 수. FY2025A 는 12, 누계 열 1Q26A · 1H26A · 9M26A · nM26A 는 3 · 6 · 9 · n(`기간축.기간ID` 의 꼴)."""
    p = str(기간ID)
    m = re.fullmatch(r"(1Q|1H|9M|[0-9.]+M)\d{2}A", p)
    if not m:
        return 12.0
    머리 = m.group(1)
    return {"1Q": 3.0, "1H": 6.0, "9M": 9.0}.get(머리) or float(머리[:-1])


def classify_company_ontology(bp: dict) -> dict:
    """재무제표 비율, 재고·설비 집약도, 수주잔고·점포·수명 동인 및 10년 사이클 시계열을 결합해 2축 온톨로지를 분류한다."""
    hist = bp.get("실적") or {}
    h_periods = list(hist.get("기간") or [])
    bs = hist.get("재무상태표") or {}
    pl = hist.get("손익계산서") or {}
    cf = hist.get("현금흐름표") or {}
    ont_hint = bp.get("온톨로지") or {}

    def _s(d: dict, key: str, alt_key: str | None = None) -> list[float]:
        if not h_periods:
            return [0.0]
        raw = d.get(key)
        if raw is None and alt_key:
            raw = d.get(alt_key, 0.0)
        if raw is None:
            raw = 0.0
        if isinstance(raw, dict):
            return [_f(raw.get(p)) for p in h_periods]
        if isinstance(raw, (list, tuple)):
            return [_f(x) for x in raw] if raw else [0.0]
        return [_f(raw) for _ in h_periods]

    # 분기 · 반기 재무기준일의 누계 열(1Q26A · 1H26A · 9M26A)은 흐름 금액을 연환산해 잔액과 견준다. 성장률은 회계연도 열끼리만 잰다
    ann = [12.0 / 누계개월(p) for p in h_periods] or [1.0]
    fy_idx = [i for i, p in enumerate(h_periods) if 누계개월(p) == 12] or list(range(len(h_periods) or 1))

    def _연(xs: list[float]) -> list[float]:
        return [x * (ann[i] if i < len(ann) else 1.0) for i, x in enumerate(xs)]

    revs = _연(_s(pl, "매출액"))
    cogss = _연(_s(pl, "매출원가"))
    sgas = _연(_s(pl, "판매비와관리비"))
    ois = [r - c - s for r, c, s in zip(revs, cogss, sgas)]
    opms = [oi / max(1.0, r) for oi, r in zip(ois, revs)]
    ppes = _s(bs, "유형자산")
    rous = _s(bs, "사용권자산")
    ints = _s(bs, "무형자산")
    invs = _s(bs, "재고자산")
    ars = _s(bs, "매출채권")
    aps = _s(bs, "매입채무")
    tot_assets_s = _s(bs, "자산총계")
    assocs = [a + b + c for a, b, c in zip(_s(bs, "관계기업투자"), _s(bs, "장기투자자산"), _s(bs, "FVOCI금융자산"))]
    ppe_das = _s(cf, "유형감가상각비", "감가상각비")
    int_das = _s(cf, "무형자산상각비")
    das = _연([a + b for a, b in zip(ppe_das, int_das)])

    rev_last = max(1.0, revs[-1])
    cogs_last = max(1.0, cogss[-1])
    ppe_rev = (ppes[-1] + rous[-1] * 0.5) / rev_last
    da_rev = das[-1] / rev_last
    inv_rev = invs[-1] / rev_last
    int_rev = ints[-1] / rev_last
    rou_rev = rous[-1] / rev_last
    assoc_rev = assocs[-1] / rev_last
    tot_asset_approx = tot_assets_s[-1] if tot_assets_s[-1] > 0 else max(rev_last, ppes[-1] + ints[-1] + invs[-1] + ars[-1] + assocs[-1])
    assoc_asset_share = assocs[-1] / max(1.0, tot_asset_approx)
    cogs_ratio = cogss[-1] / rev_last
    dio = invs[-1] / cogs_last * 365.0
    dso = ars[-1] / rev_last * 365.0
    dpo = aps[-1] / cogs_last * 365.0
    opm_last = opms[-1]
    opm_swing = (max(opms) - min(opms)) if len(opms) >= 2 else 0.0

    fy_revs = [revs[i] for i in fy_idx if i < len(revs)]
    rev_cagr = 0.0
    if len(fy_revs) >= 2 and fy_revs[0] > 0 and fy_revs[-1] > 0:
        rev_cagr = (fy_revs[-1] / fy_revs[0]) ** (1.0 / max(1, len(fy_revs) - 1)) - 1.0
    rev_yoy = ((fy_revs[-1] - fy_revs[-2]) / fy_revs[-2]) if (len(fy_revs) >= 2 and fy_revs[-2] > 0) else rev_cagr
    yoy_first = ((revs[1] - revs[0]) / revs[0]) if (len(revs) >= 3 and revs[0] > 0) else rev_yoy

    segs = [s for s in (bp.get("매출구분") or []) if isinstance(s, dict)]
    has_backlog_stream = any(s.get("판매량산정") == "저량" and s.get("판매량꼴", "유량") == "유량" for s in segs)
    stream_backlog_sum = 0.0
    if h_periods:
        for s in segs:
            if s.get("판매량산정") == "저량" and s.get("판매량꼴", "유량") == "유량":
                st_hist = s.get("기말저량실적") or {}
                if isinstance(st_hist, dict):
                    stream_backlog_sum += _f(st_hist.get(h_periods[-1]))
    backlog_ratio = round(stream_backlog_sum / rev_last, 3) if stream_backlog_sum > 0 else _f(ont_hint.get("수주잔고연수"), 0.0)

    has_store_or_sub_stock = any(s.get("판매량산정") == "저량" and s.get("판매량꼴") == "저량" for s in segs)
    has_patent_life = any(isinstance(s.get("수명"), dict) for s in segs)
    has_capacity_lines = any(s.get("판매량산정") == "능력" for s in segs)

    explicit_arch = str(ont_hint.get("업종원형") or "").strip()
    if explicit_arch in ARCHETYPE_SPECS:
        if explicit_arch == "A3_소프트웨어_AI_구독" and inv_rev >= 0.025:
            archetype = "A2_조립_팹리스_장비"
        else:
            archetype = explicit_arch
    elif has_backlog_stream or backlog_ratio >= 1.5:
        archetype = "A5_수주_중공업_방산"
    elif has_patent_life or (int_rev >= 0.22 and _f((hist.get("성격별비용") or {}).get("연구개발비중_판관내"), 0) >= 0.25):
        archetype = "A4_바이오_제약"
    elif (has_store_or_sub_stock and cogs_ratio >= 0.72) or (rou_rev >= 0.08 and cogs_ratio >= 0.75):
        archetype = "A6_유통_회원제소매_물류"
    elif has_capacity_lines or (ppe_rev >= 0.42 and (da_rev >= 0.06 or opm_swing >= 0.15)):
        archetype = "A1_설비집약_사이클"
    elif opm_last < 0.0 and all(x <= 0.02 for x in opms):
        archetype = "A8_구조전환_턴어라운드"
    elif ppe_rev < 0.40 and inv_rev < 0.025 and len(segs) >= 3 and assoc_asset_share >= 0.12:
        archetype = "A7_플랫폼_커머스"
    elif inv_rev >= 0.025:
        archetype = "A2_조립_팹리스_장비"
    elif ppe_rev < 0.40 and inv_rev < 0.025 and len(segs) >= 4:
        archetype = "A7_플랫폼_커머스"
    else:
        archetype = "A3_소프트웨어_AI_구독"

    cycle_stats = compute_historical_cycle_metrics(ont_hint.get("과거사이클실적") or [])

    merger_distorted = bool(ont_hint.get("합병기저조정")) or (
        len(revs) >= 3 and yoy_first >= 0.55 and yoy_first >= 2.5 * max(0.03, rev_yoy) and archetype == "A4_바이오_제약"
    )

    modifiers: list[str] = []
    inherently_cyclical = archetype in ("A1_설비집약_사이클", "A5_수주_중공업_방산")
    non_cyclical_arch = archetype in ("A3_소프트웨어_AI_구독", "A4_바이오_제약", "A7_플랫폼_커머스")
    is_cyclical = (
        bool(ont_hint.get("경기순환여부"))
        or inherently_cyclical
        or (not merger_distorted and not non_cyclical_arch and opm_swing >= 0.14)
    )
    if is_cyclical:
        modifiers.append("M1_경기순환")
    if len(segs) >= 3 and (assoc_asset_share >= 0.12 or len(bp.get("비영업지분") or []) >= 1):
        modifiers.append("M2_다사업_지분복합")
    if merger_distorted:
        modifiers.append("M3_합병기저조정")

    # Prevent trough-to-peak 2-year cyclical rebound (e.g. FY23 trough -> FY25 peak) from misclassifying cyclical firms as L2 hyper-growth
    if is_cyclical:
        if cycle_stats is not None:
            organic_growth_ref = float(cycle_stats["사이클_장기매출CAGR"])
        else:
            organic_growth_ref = min(rev_cagr, 0.16)
    elif merger_distorted:
        organic_growth_ref = rev_yoy
    else:
        organic_growth_ref = max(rev_yoy, rev_cagr)

    if opm_last < 0.0 and not is_cyclical:
        lc_code, ad_stage = "L1_전환_초기상업화", "초기 성장기"
    elif (not is_cyclical) and organic_growth_ref >= 0.25:
        lc_code, ad_stage = "L2_초고성장_스케일업", "고성장기"
    elif organic_growth_ref >= 0.11:
        lc_code, ad_stage = "L3_고성장_확장기", "고성장기"
    elif has_patent_life and organic_growth_ref < 0.02:
        lc_code, ad_stage = "L6_수명전환_성숙기", "성숙기"
    elif organic_growth_ref >= 0.035 or (is_cyclical and backlog_ratio >= 1.5):
        lc_code, ad_stage = "L4_성숙성장_해자유지기", "성숙기"
    else:
        lc_code, ad_stage = "L5_성숙안정_현금창출기", "성숙기"

    default_moat = "Tier2_구조적독점해자" if (archetype == "A2_조립_팹리스_장비" and opm_last >= 0.35 and inv_rev < 0.15) else ARCHETYPE_SPECS[archetype]["기본해자등급"]
    moat_tier = str(ont_hint.get("해자등급") or default_moat)
    if moat_tier not in MOAT_SPREAD_BANDS:
        moat_tier = default_moat

    return {
        "업종원형": archetype,
        "ADDER원형명": ARCHETYPE_SPECS[archetype]["원형명"],
        "원형설명": ARCHETYPE_SPECS[archetype]["설명"],
        "생애주기코드": lc_code,
        "ADDER생애주기": ad_stage,
        "보조표지": modifiers,
        "해자등급": moat_tier,
        "해자스프레드기준": MOAT_SPREAD_BANDS[moat_tier],
        "과거사이클통계": cycle_stats,
        "재무지문": {
            "유형자산_매출비율": round(ppe_rev, 3),
            "상각비_매출비율": round(da_rev, 3),
            "재고자산_매출비율": round(inv_rev, 3),
            "관계기업_총자산비율": round(assoc_asset_share, 3),
            "매출원가율_최근": round(cogs_ratio, 4),
            "재고회전일수_최근": round(dio, 1),
            "매출채권회전일수_최근": round(dso, 1),
            "매입채무회전일수_최근": round(dpo, 1),
            "영업이익률_최근": round(opm_last, 4),
            "영업이익률_변동폭": round(opm_swing, 4),
            "매출_최근성장률": round(rev_yoy, 4),
            "매출_복합성장률": round(rev_cagr, 4),
            "생애주기판정성장률": round(organic_growth_ref, 4),
            "수주잔고_매출연수": backlog_ratio,
        },
    }


def _simulate_stock_stream_yr5_growth(s: dict, p_last: str, tv_g: float) -> float:
    """저량(수주잔고 유량 소진 또는 점포·가입자 저량) 스트림의 실제 4차년도 대비 5차년도 매출 소진 성장률을 시뮬레이션한다."""
    st_hist = s.get("기말저량실적") or {}
    b_prev = _f(st_hist.get(p_last), _f(s.get("기준일저량"), 100.0))
    inflow_spec = s.get("저량유입경로")
    in_b = inflow_spec.get("기준", inflow_spec) if isinstance(inflow_spec, dict) else inflow_spec
    out_spec = s.get("저량유출률경로", 0.35)
    out_b = out_spec.get("기준", out_spec) if isinstance(out_spec, dict) else out_spec
    pg = s.get("단가변동률", 0.0)
    pb = pg.get("기준", pg) if isinstance(pg, dict) else pg
    is_stock_form = (s.get("판매량꼴") == "저량")

    revs_sim: list[float] = []
    p_idx = 1.0
    for yr_i in range(5):
        inf_i = _f(in_b[yr_i] if isinstance(in_b, (list, tuple)) and yr_i < len(in_b) else (in_b[-1] if isinstance(in_b, (list, tuple)) and in_b else in_b), 0.0)
        out_i = _f(out_b[yr_i] if isinstance(out_b, (list, tuple)) and yr_i < len(out_b) else (out_b[-1] if isinstance(out_b, (list, tuple)) and out_b else out_b), 0.35)
        pr_i = _f(pb[yr_i] if isinstance(pb, (list, tuple)) and yr_i < len(pb) else (pb[-1] if isinstance(pb, (list, tuple)) and pb else pb), 0.0)
        p_idx *= (1.0 + pr_i)
        if is_stock_form:
            b_end = b_prev * (1.0 - out_i) + inf_i
            vol_i = 0.5 * (b_prev + b_end)
        else:
            depl_i = (b_prev + 0.5 * inf_i) * out_i
            b_end = max(0.0, b_prev + inf_i - depl_i)
            vol_i = depl_i
        revs_sim.append(max(1e-6, vol_i * p_idx))
        b_prev = b_end
    if len(revs_sim) >= 5 and revs_sim[3] > 0:
        return (revs_sim[4] - revs_sim[3]) / revs_sim[3]
    return tv_g


def _estimate_yr5_weighted_growth(bp: dict, h_periods: list[str], tv_g: float) -> float:
    """매출 구분별 직전 매출 가중치로 5차년도 예상 명목 매출성장률을 정량 추정한다."""
    segs = [s for s in (bp.get("매출구분") or []) if isinstance(s, dict)]
    if not segs:
        return tv_g
    p_last = h_periods[-1] if h_periods else "FY2025A"
    weighted_sum = 0.0
    total_w = 0.0
    for s in segs:
        rev_hist = s.get("매출실적") or {}
        w = _f(rev_hist.get(p_last), 1.0) if isinstance(rev_hist, dict) else 1.0
        if s.get("경로", "증가율") == "증가율":
            if int(s.get("번호", 1)) == 6 or "매출증가율" in s:
                sg_spec = s.get("매출증가율", tv_g)
                b_val = sg_spec.get("기준", sg_spec) if isinstance(sg_spec, dict) else sg_spec
                g5 = _f(b_val[4] if isinstance(b_val, (list, tuple)) and len(b_val) >= 5 else (b_val[-1] if isinstance(b_val, (list, tuple)) and b_val else b_val), tv_g)
            else:
                vg = s.get("물량증가율", tv_g)
                pg = s.get("단가변동률", 0.0)
                vb = vg.get("기준", vg) if isinstance(vg, dict) else vg
                pb = pg.get("기준", pg) if isinstance(pg, dict) else pg
                v5 = _f(vb[4] if isinstance(vb, (list, tuple)) and len(vb) >= 5 else (vb[-1] if isinstance(vb, (list, tuple)) and vb else vb), tv_g)
                p5 = _f(pb[4] if isinstance(pb, (list, tuple)) and len(pb) >= 5 else (pb[-1] if isinstance(pb, (list, tuple)) and pb else pb), 0.0)
                g5 = (1.0 + v5) * (1.0 + p5) - 1.0
        elif s.get("판매량산정") == "저량":
            g5 = _simulate_stock_stream_yr5_growth(s, p_last, tv_g)
        else:
            qp = s.get("판매량경로")
            qb = qp.get("기준", qp) if isinstance(qp, dict) else qp
            if isinstance(qb, (list, tuple)) and len(qb) >= 5 and _f(qb[3]) > 0:
                v5 = (_f(qb[4]) - _f(qb[3])) / _f(qb[3])
            else:
                v5 = tv_g
            pg = s.get("단가변동률", 0.0)
            pb = pg.get("기준", pg) if isinstance(pg, dict) else pg
            p5 = _f(pb[4] if isinstance(pb, (list, tuple)) and len(pb) >= 5 else (pb[-1] if isinstance(pb, (list, tuple)) and pb else pb), 0.0)
            g5 = (1.0 + v5) * (1.0 + p5) - 1.0
        weighted_sum += w * g5
        total_w += w
    return round(weighted_sum / max(1e-6, total_w), 4)


def determine_dynamic_horizon(bp: dict, ont: dict) -> dict:
    """연장 트리거(T1~T4 및 CYC) 정량 규칙과 중요성 기준(T1 연매출 비중 >= 10%)에 따라 추정연수를 자율 판정하고 기각·포괄 사유를 기록한다."""
    meta = bp.get("회사") or {}
    hist = bp.get("실적") or {}
    h_periods = list(hist.get("기간") or [])
    p_last = h_periods[-1] if h_periods else "FY2025A"
    pl_rev_raw = (hist.get("손익계산서") or {}).get("매출액") or {}
    tot_rev_last = max(1.0, _f(pl_rev_raw.get(p_last) if isinstance(pl_rev_raw, dict) else 0.0, 1.0))

    val_year = int(str(meta.get("평가기준일", "2025-12-31"))[:4])
    hz_cfg = bp.get("기간설계") or {}
    drv = bp.get("동인가정") or {}
    segs = [s for s in (bp.get("매출구분") or []) if isinstance(s, dict)]

    triggers_fired: list[dict] = []
    triggers_rejected: list[dict] = []

    # T1: 명시적 계약·특허·독점권 수명 만료 (중요성 기준: 해당 특허·계약 연환산 매출 비중이 전사 매출의 10.0% 이상이고, 잔여+침식+안착확인 1년 > 5년일 때만 발동)
    max_t1_yr = 0
    for s in segs:
        if isinstance(s.get("수명"), dict):
            lf = s["수명"]
            exp_yr = int(_f(lf.get("만료연도"), 0))
            ero_yrs = max(0, int(_f(lf.get("침식연수"), 2)))
            seg_rev_last = _f((s.get("매출실적") or {}).get(p_last)) if isinstance(s.get("매출실적"), dict) else 0.0
            exposed_rev = _f(lf.get("대상연매출"), seg_rev_last)
            mat_share = exposed_rev / tot_rev_last
            if exp_yr > val_year:
                raw_need = (exp_yr - val_year) + ero_yrs + 1
                if mat_share < 0.10:
                    triggers_rejected.append({
                        "코드": "T1",
                        "사유": f"{s.get('이름','주요 계약')}의 만료 대상 연환산 매출 비중({mat_share*100:.1f}%)이 전사 중요성 기준(10.0%) 미만이어서 전사 추정기간을 인위적으로 연장하지 않고 기본 5개년 창을 유지했습니다.",
                    })
                elif raw_need > 5:
                    need_yrs = min(10, raw_need)
                    max_t1_yr = max(max_t1_yr, need_yrs)
                    triggers_fired.append({
                        "코드": "T1",
                        "이름": "중요 계약·특허 만료 후 침식 및 정상 안착 확인창",
                        "요구상세연수": need_yrs,
                        "요구수렴연수": 0,
                        "요구총연수": need_yrs,
                        "근거": f"{s.get('이름','주력 특허·계약')}(매출 비중 {mat_share*100:.1f}%) 만료({exp_yr}년)와 후속 침식·재계약 조정({ero_yrs}년) 및 침식 종료 뒤 정상 현금흐름 안착 확인(1년)을 포착하기 위해 {need_yrs}개년 상세추정창을 채택했습니다.",
                    })
                else:
                    triggers_rejected.append({
                        "코드": "T1",
                        "사유": f"{s.get('이름','주요 계약')} 만료({exp_yr}년) 및 침식({ero_yrs}년)이 기본 5개년 창 안에 완결(소요 {raw_need}년)되어 별도 연장이 불필요합니다.",
                    })

    # T2: 확정 설비투자 리드타임 또는 장기 수주잔고 인도 회수완성창
    max_t2_yr = 0
    for pr in (bp.get("투자프로젝트") or []):
        if isinstance(pr, dict):
            cap_spec = pr.get("연도별투자액")
            cap_base = cap_spec.get("기준", cap_spec) if isinstance(cap_spec, dict) else cap_spec
            inferred_last_spend = 0
            if isinstance(cap_base, (list, tuple)):
                pos_indices = [idx + 1 for idx, v in enumerate(cap_base) if _f(v) > 0]
                if pos_indices:
                    inferred_last_spend = max(pos_indices)
            last_spend_offset = int(_f(pr.get("최종집행연차"), inferred_last_spend or 3))
            lead_t = max(0, int(math.ceil(_f(pr.get("리드타임"), 1))))
            ramp_t = max(1, int(_f(pr.get("램프업연수"), 1)))
            raw_need = last_spend_offset + lead_t + ramp_t
            if raw_need > 5:
                need_yrs = min(10, raw_need)
                max_t2_yr = max(max_t2_yr, need_yrs)
                triggers_fired.append({
                    "코드": "T2",
                    "이름": "확정 설비투자 준공 리드타임 및 가동 회수완성창",
                    "요구상세연수": need_yrs,
                    "요구수렴연수": 0,
                    "요구총연수": need_yrs,
                    "근거": f"{pr.get('이름','확정 증설 설비')} 투자 집행({last_spend_offset}년차 종료), 건설중 준공 리드타임({lead_t}년), 정상 가동 회수 확인({ramp_t}년)까지 총 {need_yrs}개년 회수완성창을 채택했습니다.",
                })
            else:
                triggers_rejected.append({
                    "코드": "T2",
                    "사유": f"{pr.get('이름','설비투자')} 집행·준공·램프업 소요 연수({raw_need}년)가 기본 5개년 안에서 완결됩니다.",
                })

    backlog_yrs = _f(ont["재무지문"].get("수주잔고_매출연수"), 0.0)
    if ont["업종원형"] == "A5_수주_중공업_방산" and backlog_yrs >= 2.2:
        raw_need = int(math.ceil(backlog_yrs)) + 4
        if raw_need > 5 and raw_need > max_t2_yr:
            need_yrs = min(9, raw_need)
            max_t2_yr = max(max_t2_yr, need_yrs)
            triggers_fired.append({
                "코드": "T2",
                "이름": "장기 수주잔고 건조 인도 및 중립 수주마진 안착창",
                "요구상세연수": need_yrs,
                "요구수렴연수": 0,
                "요구총연수": need_yrs,
                "근거": f"기말 합산 수주잔고가 연매출의 {backlog_yrs:.2f}년치에 달해 기수주 물량 건조 인도({int(math.ceil(backlog_yrs))}년) 이후 후속 신규수주 인도 및 중립 사이클 마진 안착(4년)까지 확인하기 위해 {need_yrs}개년 상세추정창을 채택했습니다.",
            })

    # T3: 고성장 수렴 미완 (비순환 고성장 기업의 5차년도 가중 매출성장률이 영구성장률을 4.5%p 이상 상회할 때만 발동)
    tv_g = _f((drv.get("영구성장률") or {}).get("기준") if isinstance(drv.get("영구성장률"), dict) else drv.get("영구성장률"), 0.025)
    yr5_g = _estimate_yr5_weighted_growth(bp, h_periods, tv_g)
    is_cyc = "M1_경기순환" in ont["보조표지"]
    max_t3_fade = 0
    gap_g = round(yr5_g - tv_g, 4)

    if gap_g > 0.045:
        if is_cyc:
            triggers_rejected.append({
                "코드": "T3",
                "사유": f"5차년도 성장률({yr5_g*100:.1f}%)이 영구성장률({tv_g*100:.1f}%)을 웃돌지만 경기순환 업종이므로 선형 둔화 구간 대신 업황 변곡과 중립 마진 수렴을 담는 상세추정창으로 처리하고 수렴 구간 연장은 채택하지 않았습니다.",
            })
        else:
            max_t3_fade = min(5, max(2, int(math.ceil(gap_g / 0.012))))
            triggers_fired.append({
                "코드": "T3",
                "이름": "고성장 수렴 미완(영구절벽 방지를 위한 수렴 구간 및 성숙기 WACC 수렴)",
                "요구상세연수": 5,
                "요구수렴연수": max_t3_fade,
                "요구총연수": 5 + max_t3_fade,
                "근거": f"5차년도 가중 매출 성장률({yr5_g*100:.1f}%)이 영구 안정성장률({tv_g*100:.1f}%)보다 {gap_g*100:.1f}%p 높아 영구절벽 왜곡을 막기 위해 상세 5개년 뒤에 수렴 {max_t3_fade}개년(총 {5 + max_t3_fade}개년)과 연도별 자본비용(WACC) 수렴 경로를 채택했습니다.",
            })

    # T4: 적자·구조전환 기업의 흑자전환 후 최소 2년 정상 확인창
    max_t4_yr = 0
    if ont["생애주기코드"] == "L1_전환_초기상업화" or ont["업종원형"] == "A8_구조전환_턴어라운드":
        max_t4_yr = 7
        triggers_fired.append({
            "코드": "T4",
            "이름": "손익·현금흐름 흑자전환 뒤 2개년 정상 궤도 확인창",
            "요구상세연수": 7,
            "요구수렴연수": 0,
            "요구총연수": 7,
            "근거": "영업손익과 잉여현금흐름이 흑자로 전환된 이후 최소 2개 회계연도의 정상 과세·재투자 안착을 확인하기 위해 7개년 상세추정창을 채택했습니다.",
        })

    # CYC: 경기순환 극단 정점/저점 통과 후 중립 마진 안착창 (T2가 이미 발동한 경우 포괄 목록에 투명 기록)
    max_cyc_yr = 0
    cyc_extreme = is_cyc and (ont["재무지문"]["영업이익률_최근"] >= 0.25 or ont["재무지문"]["영업이익률_최근"] <= 0.03)
    if cyc_extreme:
        if max_t2_yr >= 6:
            triggers_rejected.append({
                "코드": "CYC",
                "사유": f"직전 영업이익률({ont['재무지문']['영업이익률_최근']*100:.1f}%) 기준 경기순환 1사이클 변곡창(6개년) 요건도 충족하며, 확정 설비·수주 회수완성창({max_t2_yr}개년) 안에 통합 반영했습니다.",
            })
        else:
            max_cyc_yr = 6
            triggers_fired.append({
                "코드": "CYC",
                "이름": "경기순환 상승·하강 변곡 통과 후 중립 마진 안착창",
                "요구상세연수": 6,
                "요구수렴연수": 0,
                "요구총연수": 6,
                "근거": f"직전 실적 영업이익률({ont['재무지문']['영업이익률_최근']*100:.1f}%)이 업황 극단에 위치해 정점·저점 영구 외삽을 막고 조정 후 중립 마진 회복까지 포착하기 위해 6개년 상세추정창을 채택했습니다.",
            })

    if max_t3_fade > 0 and max(max_t1_yr, max_t2_yr, max_t4_yr, max_cyc_yr) <= 5 + max_t3_fade:
        eng_detail, eng_fade, eng_code = 5, max_t3_fade, "T3"
    elif max(max_t1_yr, max_t2_yr, max_t4_yr, max_cyc_yr) > 5:
        best_detail = max(max_t1_yr, max_t2_yr, max_t4_yr, max_cyc_yr)
        eng_detail, eng_fade = best_detail, 0
        if max_t1_yr == best_detail:
            eng_code = "T1"
        elif max_t4_yr == best_detail:
            eng_code = "T4"
        elif max_t2_yr == best_detail:
            eng_code = "T2"
        else:
            eng_code = "CYC"
    else:
        eng_detail, eng_fade, eng_code = 5, 0, None

    for tr in triggers_fired:
        if tr["코드"] != eng_code:
            triggers_rejected.append({
                "코드": tr["코드"],
                "사유": f"동시 검토된 상위 기간창({eng_detail + eng_fade}개년) 안에 포괄되어 통합 반영했습니다.",
            })

    explicit_detail = hz_cfg.get("상세추정연수")
    explicit_fade = hz_cfg.get("수렴연수")
    if explicit_detail is not None and (int(explicit_detail) != eng_detail or int(explicit_fade or 0) != eng_fade):
        n_detail = int(explicit_detail)
        n_fade = int(explicit_fade or 0)
        raw_code = str(hz_cfg.get("연장사유") or eng_code or ("T3" if n_fade > 0 else "T2")) if (n_detail + n_fade > 5) else None
        decision_mode = f"수동지정(엔진산출 {eng_detail + eng_fade}개년 대비 평가자 지정 {n_detail + n_fade}개년)"
        manual_reason = str(hz_cfg.get("연장근거") or "").strip()
        rationale_txt = manual_reason or f"평가자 지정에 따라 상세 {n_detail}개년" + (f" 및 수렴 {n_fade}개년(총 {n_detail + n_fade}개년)" if n_fade > 0 else "") + " 추정창을 적용했습니다."
    else:
        n_detail, n_fade, raw_code = eng_detail, eng_fade, eng_code
        decision_mode = "엔진자동판정"
        if n_detail + n_fade == 5:
            rationale_txt = "주력 사업이 5차년도에 장기 정상 성장률과 재투자 균형에 도달하고 전사 중요성(매출 비중 10%)을 넘는 장기 수명 만료나 미완결 증설 리드타임이 없어 인위적 기간 연장 없이 5개년 상세추정창을 채택했습니다."
        else:
            matched_tr = next((t for t in triggers_fired if t["코드"] == raw_code and t["요구총연수"] == n_detail + n_fade), None)
            rationale_txt = matched_tr["근거"] if matched_tr else f"현금흐름 정상 안착 시점에 맞춰 총 {n_detail + n_fade}개년(상세 {n_detail}년, 수렴 {n_fade}년) 추정창을 채택했습니다."

    total_yrs = n_detail + n_fade
    adder_schema_reason = ("T2" if raw_code == "CYC" else raw_code) if total_yrs > 5 else None
    use_yearly_wacc = bool(hz_cfg.get("연도별WACC") == "사용") or (n_fade > 0)

    return {
        "결정방식": decision_mode,
        "상세추정연수": n_detail,
        "수렴연수": n_fade,
        "총예측연수": total_yrs,
        "연장여부": total_yrs > 5,
        "원래트리거코드": raw_code if total_yrs > 5 else None,
        "연장사유코드": adder_schema_reason,
        "연도별WACC사용": use_yearly_wacc,
        "5차년도가중성장률": yr5_g,
        "트리거채택목록": [t for t in triggers_fired if t["코드"] == raw_code],
        "트리거기각및포괄목록": triggers_rejected,
        "판정근거": rationale_txt,
    }


def compute_5yr_shadow_pps(g_ext: dict, dcf_engine_mod) -> dict[str, Any]:
    """연장 모델(6~10년)에서 동일 엔진·동일 초기 5개년 가정 기준 5년 미연장 주당가치(249)를 세 시나리오 모두 정량 산출한다."""
    p_blk = g_ext.get("기간") or {}
    tot = int(_f(p_blk.get("상세추정연수"), 5)) + int(_f(p_blk.get("수렴연수"), 0))
    pps_ext = {sc: round(_f(dcf_engine_mod.계산(g_ext, sc)["요약"].get("주당가치")), 2) for sc in ("비관", "기준", "낙관")}
    if tot <= 5:
        return {
            "계산성공": True,
            "오류": None,
            "연장전_5년": dict(pps_ext),
            "연장후": dict(pps_ext),
            "변동률_시나리오_pct": {"비관": 0.0, "기준": 0.0, "낙관": 0.0},
            "변동률_기준_pct": 0.0,
        }

    from 기간축 import 기간축
    g5 = copy.deepcopy(g_ext)
    g5["기간"]["상세추정연수"] = 5
    g5["기간"]["수렴연수"] = 0
    g5["기간"].pop("연장사유", None)
    if ((g5.get("구조") or {}).get("할인") or {}).get("연도별WACC") == "사용":
        g5["구조"]["할인"]["연도별WACC"] = "미사용"
    for rk in ("249", "250"):
        (g5.get("시점가정") or {}).pop(rk, None)

    ax5 = 기간축(g5)
    keep_cols = set(ax5.ID)
    for _, v_obj in list((g5.get("가정") or {}).items()):
        if isinstance(v_obj, dict):
            for sc_k, series_d in list(v_obj.items()):
                if isinstance(series_d, dict):
                    v_obj[sc_k] = {col: val for col, val in series_d.items() if col in keep_cols}

    pps_5: dict[str, float | None] = {}
    diff_by_sc: dict[str, float | None] = {}
    errors: list[str] = []
    for sc in ("비관", "기준", "낙관"):
        try:
            v5 = round(_f(dcf_engine_mod.계산(g5, sc)["요약"].get("주당가치")), 2)
            pps_5[sc] = v5
            diff_by_sc[sc] = round((pps_ext[sc] - v5) / abs(v5) * 100.0, 2) if abs(v5) > 1e-6 else None
        except Exception as exc:
            pps_5[sc] = None
            diff_by_sc[sc] = None
            errors.append(f"{sc}: {exc}")

    return {
        "계산성공": len(errors) == 0,
        "오류": "; ".join(errors) if errors else None,
        "연장전_5년": pps_5,
        "연장후": pps_ext,
        "변동률_시나리오_pct": diff_by_sc,
        "변동률_기준_pct": diff_by_sc.get("기준") if diff_by_sc.get("기준") is not None else 0.0,
    }


def compute_midcycle_normalized_shadow_pps(g_obj: dict, mid_opm_target: float | None, dcf_engine_mod) -> dict[str, Any] | None:
    """경기순환 기업에 대해 영구 영업이익률을 10개년 공시 사이클 중립 영업이익률(무가산 순수 중립치)로 고정했을 때의 대안 주당가치를 실계산한다."""
    if mid_opm_target is None:
        return None
    R_base = dcf_engine_mod.계산(g_obj, "기준")
    cur_tv_opm = _f(R_base["요약"].get("영구기간영업이익률"))
    cur_pps = {sc: round(_f(dcf_engine_mod.계산(g_obj, sc)["요약"].get("주당가치")), 2) for sc in ("비관", "기준", "낙관")}
    dm = float(mid_opm_target) - cur_tv_opm

    g_alt = copy.deepcopy(g_obj)
    assump = g_alt.get("가정") or {}
    gr_map = g_alt.get("근거") or {}
    adjusted = False
    for ck in ("80", "84", "116"):
        if ck in assump and isinstance(assump[ck], dict) and isinstance(assump[ck].get("기준"), dict):
            if (gr_map.get(ck) or [""])[0] != "미사용" and assump[ck]["기준"].get("TV") is not None:
                for sc in ("비관", "기준", "낙관"):
                    if isinstance(assump[ck].get(sc), dict) and assump[ck][sc].get("TV") is not None:
                        assump[ck][sc]["TV"] = round(max(0.005, min(0.95, _f(assump[ck][sc]["TV"]) - dm)), 5)
                adjusted = True
                break
    if not adjusted and "712" in assump and isinstance(assump["712"].get("기준"), dict):
        for sc in ("비관", "기준", "낙관"):
            if isinstance(assump["712"].get(sc), dict) and "TV" in assump["712"][sc]:
                assump["712"][sc]["TV"] = round(_f(assump["712"][sc]["TV"]) - dm, 5)

    alt_pps: dict[str, float] = {}
    alt_tv_opm = cur_tv_opm
    for sc in ("비관", "기준", "낙관"):
        R_s = dcf_engine_mod.계산(g_alt, sc)
        alt_pps[sc] = round(_f(R_s["요약"].get("주당가치")), 2)
        if sc == "기준":
            alt_tv_opm = _f(R_s["요약"].get("영구기간영업이익률"))

    gap_pct = round((alt_pps["기준"] - cur_pps["기준"]) / max(1e-6, abs(cur_pps["기준"])) * 100.0, 2)
    return {
        "중립목표영업이익률_pct": round(float(mid_opm_target) * 100.0, 2),
        "기준모델영구영업이익률_pct": round(cur_tv_opm * 100.0, 2),
        "영구마진차이_pp": round((cur_tv_opm - float(mid_opm_target)) * 100.0, 2),
        "대안영구영업이익률_실현_pct": round(alt_tv_opm * 100.0, 2),
        "기준모델_주당가치": cur_pps,
        "사이클중립대안_주당가치": alt_pps,
        "중립대안_기준변동률_pct": gap_pct,
    }


def compute_us_rd_capitalization_shadow(g_obj: dict, dcf_engine_mod, amort_life: int = 4) -> dict[str, Any] | None:
    """US-GAAP(ASC 730 전액 당기비용화) 기업에 대해 다모다란 연구자산 자본화(내용연수 직선상각) 그림자 진단을 수행한다.
    미상각 연구자산(Research Asset), 조정 영업이익률, 조정 투하자본수익률(ROIC) 및 잉여현금흐름 항등 관계를 정량 산출한다.
    """
    meta = g_obj.get("메타") or {}
    if meta.get("회계기준") != "US-GAAP":
        return None
    from 기간축 import 기간축
    ax = 기간축(g_obj)
    h_ids = [ax.ID[i] for i in ax.실적]
    if not h_ids:
        return None
    p_last = h_ids[-1]
    src = g_obj.get("원천") or {}
    rev_last = max(1.0, _f((src.get("62") or {}).get(p_last)))

    rd_hist: list[float] = []
    for p in h_ids:
        rd_p = _f((src.get("536") or {}).get(p))
        if rd_p <= 0:
            rd_p = _f((src.get("575") or {}).get(p)) + _f((src.get("535") or {}).get(p))
        rd_hist.append(max(0.0, rd_p))
    rd_curr = rd_hist[-1]
    if rd_curr / rev_last < 0.015:
        return None

    # Reconstruct 4-year cohort series [t, t-1, t-2, t-3, t-4] using disclosed 3-yr history + geometric back-cast for t-3, t-4
    g_back = (rd_hist[0] / max(1.0, rd_hist[-1])) ** (1.0 / max(1, len(rd_hist) - 1)) if len(rd_hist) >= 2 and rd_hist[-1] > 0 else 0.85
    cohorts = [rd_curr]
    for lag in range(1, amort_life + 1):
        idx = len(rd_hist) - 1 - lag
        if idx >= 0:
            cohorts.append(rd_hist[idx])
        else:
            cohorts.append(round(rd_hist[0] * (g_back ** (-idx)), 2))

    # Unamortized research asset = sum_{k=0..L-1} R&D_{t-k} * (L - k) / L; Current-year amortization = sum_{k=1..L} R&D_{t-k} / L
    research_asset = sum(cohorts[k] * (amort_life - k) / float(amort_life) for k in range(amort_life))
    rd_amort = sum(cohorts[k] / float(amort_life) for k in range(1, amort_life + 1))

    ebit_rep = _f((src.get("66") or {}).get(p_last))
    ebit_adj = ebit_rep + rd_curr - rd_amort
    opm_rep = ebit_rep / rev_last
    opm_adj = ebit_adj / rev_last

    R_b = dcf_engine_mod.계산(g_obj, "기준")
    yb = R_b["요약"]
    tax_r = _f(((g_obj.get("WACC") or {}).get("예측기간") or {}).get("한계세율"), 0.21)
    # Invested capital base = PPE + Intangibles + Clean NWC
    ic_rep = max(
        1.0,
        _f((src.get("17") or {}).get(p_last))
        + _f((src.get("18") or {}).get(p_last))
        + _f((src.get("10") or {}).get(p_last))
        + _f((src.get("11") or {}).get(p_last))
        - _f((src.get("34") or {}).get(p_last)),
    )
    roic_rep_curr = (ebit_rep * (1.0 - tax_r)) / ic_rep
    roic_adj_curr = (ebit_adj * (1.0 - tax_r)) / (ic_rep + research_asset)

    # Pre-tax FCFF difference = (EBIT + R&D - Amort) + Amort - (CAPEX + R&D) - (EBIT - CAPEX) = 0 (exact cash flow invariance; only tax shield timing differs if tax law amortizes Sec.174)
    fcff_delta_pretax = round((ebit_adj + rd_amort - rd_curr) - ebit_rep, 4)

    return {
        "회계기준": "US-GAAP (ASC 730 전액 당기비용 처리)",
        "상각내용연수_년": amort_life,
        "직전연도_연구개발비": round(rd_curr, 2),
        "미상각_연구자산": round(research_asset, 2),
        "당기_연구자산상각비": round(rd_amort, 2),
        "보고_영업이익": round(ebit_rep, 2),
        "자본화조정_영업이익": round(ebit_adj, 2),
        "보고_영업이익률_pct": round(opm_rep * 100.0, 2),
        "자본화조정_영업이익률_pct": round(opm_adj * 100.0, 2),
        "보고_투하자본수익률_pct": round(roic_rep_curr * 100.0, 2),
        "자본화조정_투하자본수익률_pct": round(roic_adj_curr * 100.0, 2),
        "세전FCFF불변검산차이": fcff_delta_pretax,
        "기준주당가치": round(_f(yb.get("주당가치")), 2),
    }


def compute_intrinsic_de_wacc_shadow(g_obj: dict, dcf_engine_mod) -> dict[str, Any] | None:
    """시가총액과 모델 내재 지분가치의 괴리가 큰 기업(|내재가치/시가총액 - 1| >= 35%)에 대해
    시가총액 가중치 순환성을 제거한 내재 지분가치 목표 자본구조(D / (D + E_intrinsic)) 반복 수렴 WACC 및 대안 주당가치를 산출한다.
    """
    from 기간축 import 기간축
    ax = 기간축(g_obj)
    h_ids = [ax.ID[i] for i in ax.실적]
    p_last = h_ids[-1]
    src = g_obj.get("원천") or {}
    mkt_p = _f((src.get("99") or {}).get(p_last))
    if mkt_p <= 0:
        return None
    R0 = dcf_engine_mod.계산(g_obj, "기준")
    pps0 = _f(R0["요약"].get("주당가치"))
    if pps0 <= 0 or abs(pps0 / mkt_p - 1.0) < 0.35:
        return None

    # Fixed-point iteration: substitute closing price H-99 with intrinsic PPS in a shadow copy to converge WACC D/E weights
    g_iter = copy.deepcopy(g_obj)
    pps_curr = pps0
    for _ in range(6):
        g_iter["원천"]["99"][p_last] = round(max(1.0, pps_curr), 4)
        R_it = dcf_engine_mod.계산(g_iter, "기준")
        pps_next = _f(R_it["요약"].get("주당가치"))
        if abs(pps_next - pps_curr) / max(1.0, pps_curr) < 0.002:
            pps_curr = pps_next
            break
        pps_curr = 0.5 * pps_curr + 0.5 * pps_next

    R_fin = dcf_engine_mod.계산(g_iter, "기준")
    wacc_mkt = round(_f(R0["요약"].get("영구기간WACC")) * 100.0, 2)
    wacc_intr = round(_f(R_fin["요약"].get("영구기간WACC")) * 100.0, 2)
    pps_intr = round(_f(R_fin["요약"].get("주당가치")), 2)
    return {
        "시가총액기준_영구WACC_pct": wacc_mkt,
        "내재자본구조수렴_영구WACC_pct": wacc_intr,
        "시가총액가중_기준주당가치": round(pps0, 2),
        "내재자본구조수렴_기준주당가치": pps_intr,
        "변동률_pct": round((pps_intr - pps0) / pps0 * 100.0, 2),
    }


def margin_rows(g_obj: dict) -> list[str]:
    """이익률을 옮길 때 움직일 원가율 줄. 원래 가정에서 한 번 고르고, 사본을 거듭 옮길 때도 같은 줄을 쓴다(칸마다 줄이 바뀌면 격자가 이어지지 않는다)."""
    keep = (g_obj.get("관측") or {}).get("_이익률지렛대줄")
    if keep:
        return keep
    assump, gr_map = g_obj.get("가정") or {}, g_obj.get("근거") or {}
    for ck in ("80", "84", "116"):
        if ck in assump and (gr_map.get(ck) or [""])[0] != "미사용" and isinstance(assump[ck].get("기준"), dict):
            vals = [v for v in assump[ck]["기준"].values() if isinstance(v, (int, float))]
            if vals and max(vals) > 0.045:
                return [ck]
    return []


def shift_growth_and_margin(g_obj: dict, dg: float, dm: float, ramp: bool = False) -> dict:
    """기준 시나리오의 매출 동인에 연 dg, 영업이익률에 dm 을 건 가정 사본을 낸다(원본은 그대로).

    dg 는 지렛대 크기다. 실제 매출 연평균 성장률을 정확히 dg 만큼 옮기려면 growth_lever 가 낸 값을 넣는다.
    저량 경로(점포 · 수주잔고)는 유입만 키우면 매출이 거의 안 움직이므로, 저량 자체가 (1 + dg)^t 로 커지게 하는 유입을 되짚어 넣는다.
    """
    from 기간축 import 기간축
    ax = 기간축(g_obj)
    f_ids = [ax.ID[i] for i in ax.예측]
    g2 = copy.deepcopy(g_obj)
    assump = g2.get("가정") or {}
    gr_map = g2.get("근거") or {}
    for rk in ("30", "38", "46", "54", "62", "70"):
        if rk in assump and (gr_map.get(rk) or [""])[0] != "미사용" and isinstance(assump[rk].get("기준"), dict):
            for col in f_ids:
                if col in assump[rk]["기준"] and assump[rk]["기준"][col] is not None:
                    assump[rk]["기준"][col] = max(-0.45, _f(assump[rk]["기준"][col]) + dg)
    for s_no in range(1, 6):
        rk_in, rk_out = str(570 + s_no), str(575 + s_no)
        if dg and rk_in in assump and rk_out in assump and isinstance(assump[rk_in].get("기준"), dict):
            k_row = (g2.get("원천") or {}).get(str(600 + s_no)) or {}
            p_last = ax.ID[ax.실적[-1]]
            opening = (g2.get("시점가정") or {}).get(str(590 + s_no))
            stock = _f(k_row.get(p_last)) or _f(opening.get("기준") if isinstance(opening, dict) else opening)
            prev_new, t_acc = stock, 0.0
            for i_col in ax.예측:
                col, yr = ax.ID[i_col], max(1e-9, float(ax.열[i_col].년))
                r_out = _f((assump[rk_out].get("기준") or {}).get(col))
                t_acc += yr
                stock = stock + (_f(assump[rk_in]["기준"].get(col)) - stock * r_out) * yr
                cur_new = stock * (1.0 + dg) ** t_acc
                assump[rk_in]["기준"][col] = (cur_new - prev_new) / yr + prev_new * r_out
                prev_new = cur_new
        for rk_lvl in (str(600 + 10 * s_no), str(600 + 10 * s_no + 1)):
            if rk_lvl in assump and isinstance(assump[rk_lvl].get("기준"), dict):
                for idx_c, col in enumerate(f_ids, start=1):
                    if col in assump[rk_lvl]["기준"] and assump[rk_lvl]["기준"][col] is not None:
                        assump[rk_lvl]["기준"][col] = max(0.0, _f(assump[rk_lvl]["기준"][col]) * ((1.0 + dg) ** idx_c))
    # ramp: 고정비 부담의 변화처럼 해마다 쌓이는 효과를 되돌릴 때는 폭도 첫해부터 차례로 키운다(영구기간은 전부)
    step = {c: (j / len(f_ids) if ramp else 1.0) for j, c in enumerate(f_ids, start=1)}
    rows_m = margin_rows(g_obj)
    g2.setdefault("관측", {})["_이익률지렛대줄"] = rows_m
    for ck in rows_m:
        for col in list(assump[ck]["기준"].keys()):
            if assump[ck]["기준"][col] is not None:
                # 역산용 지렛대. 원가율 한 줄에 전체 이익률 변화를 싣기 때문에 0~1 밖으로 나가는 해도 있다(그 줄의 전망이 아니다)
                assump[ck]["기준"][col] = _f(assump[ck]["기준"][col]) - dm * step.get(col, 1.0)
    shifted_cost = bool(rows_m)
    if not shifted_cost and "712" in assump and isinstance(assump["712"].get("기준"), dict):
        for col in list(assump["712"]["기준"].keys()):
            if assump["712"]["기준"][col] is not None:
                assump["712"]["기준"][col] = _f(assump["712"]["기준"][col]) - dm * 0.5
    return g2


def add_growth_capex(g_from: dict, g_to: dict, dcf_engine_mod) -> dict:
    """성장규칙이 없는 회사(증설을 프로젝트로만 적은 회사)의 성장률을 옮길 때, 달라진 매출 순증만큼 증설 투자도 함께 옮긴다.

    배율은 설계도의 투자설계.성장재투자배율(매출 순증 ÷ 투자)이다. 성장규칙이 있는 회사는 엔진이 스스로 셈하므로 손대지 않는다.
    """
    k = _f((g_from.get("관측") or {}).get("성장재투자배율"))
    row = ((g_to.get("가정") or {}).get("861") or {}).get("기준")
    if k <= 0 or not isinstance(row, dict) or (((g_from.get("구조") or {}).get("투자") or {}).get("성장규칙", "없음") != "없음"):
        return g_to
    from 기간축 import 기간축
    ax = 기간축(g_from)
    a, b = (dcf_engine_mod.계산(x, "기준")["2.DCF"]["11"] for x in (g_from, g_to))
    prev = 0.0
    for i in ax.예측:
        col = ax.ID[i]
        gap = _f(b.get(col)) - _f(a.get(col))
        row[col] = max(0.0, _f(row.get(col)) + (gap - prev) / k)
        prev = gap
    return g_to


def 성장밑(g_obj: dict, ax) -> tuple[float, float]:
    """매출 연평균 성장률의 밑. (마지막 회계연도 실적 매출, 그 뒤 예측 마지막 해까지의 햇수).
    재무기준일이 분기 · 반기면 마지막 실적 열은 누계(9M26A)라 한 해 매출이 아니다. 밑은 직전 회계연도(FY2025A)이고 햇수는 누계 + 예측 열의 년 합이다.
    회계연도 말이면 마지막 실적 열과 예측 열의 년 합 그대로다."""
    fy = ax.FY실적[-1] if ax.FY실적 else ax.실적[-1]
    rev0 = max(1e-9, _f(((g_obj.get("원천") or {}).get("62") or {}).get(ax.ID[fy])))
    n_yrs = sum(ax.열[i].년 for i in ax.예측) + (ax.열[ax.누계].년 if ax.누계 is not None else 0.0)
    return rev0, max(1.0, n_yrs)


def growth_lever(g_obj: dict, dg: float, dcf_engine_mod) -> float:
    """예측 마지막 해까지의 매출 연평균 성장률이 기준보다 정확히 dg 만큼 달라지는 지렛대 크기를 할선법으로 찾는다."""
    if abs(dg) < 1e-12:
        return 0.0
    from 기간축 import 기간축
    ax = 기간축(g_obj)
    f_last = ax.ID[ax.예측[-1]]
    rev0, n_yrs = 성장밑(g_obj, ax)

    def _cagr(x: float) -> float:
        g2 = shift_growth_and_margin(g_obj, x, 0.0) if x else g_obj
        rev = _f((dcf_engine_mod.계산(g2, "기준")["2.DCF"].get("11") or {}).get(f_last))
        return (max(1e-9, rev) / rev0) ** (1.0 / n_yrs) - 1.0

    target = _cagr(0.0) + dg
    x0, f0, x1 = 0.0, -dg, dg
    for _ in range(12):
        f1 = _cagr(x1) - target
        if abs(f1) < 1e-5 or abs(f1 - f0) < 1e-12:
            break
        x0, f0, x1 = x1, f1, max(-0.6, min(1.5, x1 - f1 * (x1 - x0) / (f1 - f0)))
    if abs(_cagr(x1) - target) > 5e-4:
        raise ValueError(f"매출 성장률을 {target * 100:.2f}%로 맞추는 지렛대를 찾지 못했습니다")
    return x1


def margin_lever(g_obj: dict, dm: float, dcf_engine_mod, target: float | None = None, ramp: bool = False) -> float:
    """영구기간 영업이익률이 기준보다 정확히 dm 만큼 달라지는 지렛대 크기를 낸다(성과급이 이익에 연동되면 원가율 1%p가 이익률 1%p보다 작게 돌아온다)."""
    if abs(dm) < 1e-12 and target is None:
        return 0.0

    def _opm(x: float) -> float:
        return _f(dcf_engine_mod.계산(shift_growth_and_margin(g_obj, 0.0, x, ramp) if x else g_obj, "기준")["요약"].get("영구기간영업이익률"))

    base = _opm(0.0)
    goal = base + dm if target is None else target
    x0, f0 = 0.0, base - goal
    if abs(f0) < 1e-7:
        return 0.0
    x1 = goal - base
    for _ in range(14):
        f1 = _opm(x1) - goal
        if abs(f1) < 1e-6:
            return x1
        if abs(f1 - f0) < 1e-12:
            break
        x0, f0, x1 = x1, f1, x1 - f1 * (x1 - x0) / (f1 - f0)
    raise ValueError(f"영구 영업이익률을 {goal * 100:.2f}%로 맞추는 지렛대를 찾지 못했습니다")


def shift_exact(g_obj: dict, dg: float, dm: float, dcf_engine_mod, lever: float | None = None) -> dict:
    """매출 연평균 성장률을 정확히 dg, 영구 영업이익률을 정확히 dm 만큼 옮긴 가정 사본을 낸다.

    성장률만 옮기면 고정비 부담이 달라져 이익률도 함께 움직인다. 두 축을 따로 읽을 수 있도록 성장률을 옮긴 뒤 이익률을 목표에 다시 맞춘다.
    """
    if abs(dg) < 1e-12 and abs(dm) < 1e-12:
        return copy.deepcopy(g_obj)
    base_opm = _f(dcf_engine_mod.계산(g_obj, "기준")["요약"].get("영구기간영업이익률"))
    g1 = g_obj
    if abs(dg) >= 1e-12:
        g1 = shift_growth_and_margin(g_obj, growth_lever(g_obj, dg, dcf_engine_mod) if lever is None else lever, 0.0)
        g1 = add_growth_capex(g_obj, g1, dcf_engine_mod)
        g1 = shift_growth_and_margin(g1, 0.0, margin_lever(g1, 0.0, dcf_engine_mod, target=base_opm, ramp=True), ramp=True)
    return shift_growth_and_margin(g1, 0.0, margin_lever(g1, 0.0, dcf_engine_mod, target=base_opm + dm))


def shift_terminal_growth(g_obj: dict, dt: float, scenario: str = "기준") -> dict:
    """영구성장률을 dt 만큼 옮긴 사본. 영구기간의 물량 · 물가연동 원가 · 임금처럼 영구성장률을 따르는 줄도 함께 옮긴다."""
    import importlib
    sens = importlib.import_module("엔진.민감도")
    return sens.움직이기(g_obj, sens.손잡이풀기("영구성장률", g_obj), dt, scenario) if dt else copy.deepcopy(g_obj)


def compute_2d_market_breakeven_frontier(g_obj: dict, dcf_engine_mod) -> dict:
    """시장 종가가 요구하는 2차원 (매출 연평균 성장률 x 영구 영업이익률) 손익분기 프런티어를 정밀 엔진 5x5 격자 및 이분법으로 역산한다."""
    from 기간축 import 기간축
    ax = 기간축(g_obj)
    h_ids = [ax.ID[i] for i in ax.실적]
    f_ids = [ax.ID[i] for i in ax.예측]
    p_last = h_ids[-1]
    f_last = f_ids[-1]

    R0 = dcf_engine_mod.계산(g_obj, "기준")
    y0 = R0["요약"]
    s2_0 = R0["2.DCF"]
    base_pps = _f(y0.get("주당가치"))
    mkt_p = _f(((g_obj.get("원천") or {}).get("99") or {}).get(p_last))
    base_rev_0, n_yrs = 성장밑(g_obj, ax)
    base_rev_0 = max(1.0, base_rev_0)
    base_rev_end = max(1.0, _f((s2_0.get("11") or {}).get(f_last)))
    base_opm_tv = _f(y0.get("영구기간영업이익률"))
    base_cagr = (base_rev_end / base_rev_0) ** (1.0 / n_yrs) - 1.0

    g_shifts = [-0.04, -0.02, 0.0, 0.02, 0.04]
    m_shifts = [-0.04, -0.02, 0.0, 0.02, 0.04]

    lever_cache: dict[float, float] = {}

    def _run_gm(dg: float, dm: float) -> tuple[float, float, float]:
        if dg not in lever_cache:
            lever_cache[dg] = growth_lever(g_obj, dg, dcf_engine_mod)
        R = dcf_engine_mod.계산(shift_exact(g_obj, dg, dm, dcf_engine_mod, lever_cache[dg]), "기준")
        return (
            round(_f((R["2.DCF"].get("11") or {}).get(f_last), base_rev_end), 1),
            round(_f(R["요약"].get("영구기간영업이익률"), base_opm_tv) * 100.0, 2),
            round(_f(R["요약"].get("주당가치"), base_pps), 2),
        )

    grid_rows = []
    breakeven_pairs = []
    for dg in g_shifts:
        row_cells = []
        pts = []
        for dm in m_shifts:
            rev_e, opm_pct, pps_e = _run_gm(dg, dm)
            cagr_e = ((rev_e / base_rev_0) ** (1.0 / n_yrs) - 1.0) * 100.0 if rev_e > 0 else 0.0
            cell = {"dg_pp": round(dg * 100, 1), "dm_pp": round(dm * 100, 1), "end_rev": rev_e, "cagr_pct": round(cagr_e, 1), "tv_opm_pct": opm_pct, "pps": pps_e}
            row_cells.append(cell)
            pts.append(cell)
        grid_rows.append(row_cells)
        if mkt_p > 0:
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                if (a["pps"] <= mkt_p <= b["pps"]) or (b["pps"] <= mkt_p <= a["pps"]):
                    span = (b["pps"] - a["pps"]) or 1.0
                    w = (mkt_p - a["pps"]) / span
                    imp_opm = a["tv_opm_pct"] + w * (b["tv_opm_pct"] - a["tv_opm_pct"])
                    breakeven_pairs.append({
                        "매출CAGR_pct": a["cagr_pct"],
                        "최종연도매출": round(a["end_rev"], 0),
                        "요구영구영업이익률_pct": round(imp_opm, 2),
                    })
                    break

    mid_pts = grid_rows[2]
    implied_opm_at_base_g = None
    if mkt_p > 0:
        for i in range(len(mid_pts) - 1):
            a, b = mid_pts[i], mid_pts[i + 1]
            if (a["pps"] <= mkt_p <= b["pps"]) or (b["pps"] <= mkt_p <= a["pps"]):
                span = (b["pps"] - a["pps"]) or 1.0
                implied_opm_at_base_g = round(a["tv_opm_pct"] + (mkt_p - a["pps"]) / span * (b["tv_opm_pct"] - a["tv_opm_pct"]), 2)
                break
        if implied_opm_at_base_g is None:
            lo_m, hi_m = -0.25, 0.35
            _, opm_lo, p_lo = _run_gm(0.0, lo_m)
            _, opm_hi, p_hi = _run_gm(0.0, hi_m)
            if (p_lo <= mkt_p <= p_hi) or (p_hi <= mkt_p <= p_lo):
                for _ in range(14):
                    mid_m = 0.5 * (lo_m + hi_m)
                    _, opm_mid, p_mid = _run_gm(0.0, mid_m)
                    if (p_lo <= mkt_p <= p_mid) or (p_mid <= mkt_p <= p_lo):
                        hi_m, opm_hi, p_hi = mid_m, opm_mid, p_mid
                    else:
                        lo_m, opm_lo, p_lo = mid_m, opm_mid, p_mid
                implied_opm_at_base_g = round(0.5 * (opm_lo + opm_hi), 2)

    col_pts = [grid_rows[r_idx][2] for r_idx in range(len(g_shifts))]
    implied_cagr_at_base_m = None
    if mkt_p > 0:
        for i in range(len(col_pts) - 1):
            a, b = col_pts[i], col_pts[i + 1]
            if (a["pps"] <= mkt_p <= b["pps"]) or (b["pps"] <= mkt_p <= a["pps"]):
                span = (b["pps"] - a["pps"]) or 1.0
                implied_cagr_at_base_m = round(a["cagr_pct"] + (mkt_p - a["pps"]) / span * (b["cagr_pct"] - a["cagr_pct"]), 2)
                break
        if implied_cagr_at_base_m is None:
            lo_g, hi_g = -0.20, 0.35
            rev_lo, _, p_lo = _run_gm(lo_g, 0.0)
            rev_hi, _, p_hi = _run_gm(hi_g, 0.0)
            if (p_lo <= mkt_p <= p_hi) or (p_hi <= mkt_p <= p_lo):
                for _ in range(14):
                    mid_g = 0.5 * (lo_g + hi_g)
                    rev_mid, _, p_mid = _run_gm(mid_g, 0.0)
                    if (p_lo <= mkt_p <= p_mid) or (p_mid <= mkt_p <= p_lo):
                        hi_g, rev_hi, p_hi = mid_g, rev_mid, p_mid
                    else:
                        lo_g, rev_lo, p_lo = mid_g, rev_mid, p_mid
                rev_sol = 0.5 * (rev_lo + rev_hi)
                if rev_sol > 0:
                    implied_cagr_at_base_m = round(((rev_sol / base_rev_0) ** (1.0 / n_yrs) - 1.0) * 100.0, 2)

    return {
        "최종예측연도": f_last,
        "예측기간연수": round(n_yrs, 1),
        "기준_매출CAGR_pct": round(base_cagr * 100.0, 2),
        "기준_최종연도매출": round(base_rev_end, 1),
        "기준_영구영업이익률_pct": round(base_opm_tv * 100.0, 2),
        "기준가_고정성장시_내재영업이익률_pct": implied_opm_at_base_g,
        "기준가_고정마진시_내재매출CAGR_pct": implied_cagr_at_base_m,
        "격자_하단경계": grid_rows[0][0],
        "격자_상단경계": grid_rows[-1][-1],
        "손익분기_등가곡선": breakeven_pairs,
        "격자_5x5": grid_rows,
    }


def 무형투입비율(assump: dict, ax, rev_last_ann: float) -> float:
    """H-01 의 첫 예측 열 무형 취득(160 기준) ÷ 한 해 매출. 160 은 열 금액이라 잔여 열(4Q26E · 2H26E)에는 그 기간 몫이 들어 있다.
    분자를 그 열의 기간(년)으로 나눠 한 해로 맞춘 뒤 연환산 매출로 나눈다. 회계연도 말이면 기간(년) 1 이라 값이 그대로다."""
    i0 = ax.예측[0]
    v = _f((((assump.get("160") or {}).get("기준")) or {}).get(ax.ID[i0]), 0.0)
    return v / max(1e-9, float(ax.열[i0].년)) / max(1.0, rev_last_ann)


def evaluate_18_rationality_gates(g_obj: dict, ont: dict, hz: dict, shadow_5y: dict, frontier_2d: dict, dcf_engine_mod) -> dict:
    """실무 평가 판단 규준과 기업가치평가 내러티브 합리성에 따른 18대 검증 게이트(H-01~H-18) 전수 동적 판정.
    잔여 차이 메우기(plug) 전 원천 괴리율, 첫 예측연도 상각 연속성, 비순환 +3.0%p 마진 천장, 영구성장률 Rf 초과 실패,
    5x5 격자 20쌍 전수 단조성, 명목 수주단위 이중 물가가산 차단까지 엄격하게 검사한다.
    """
    from 기간축 import 기간축
    ax = 기간축(g_obj)
    h_ids = [ax.ID[i] for i in ax.실적]
    f_ids = [ax.ID[i] for i in ax.예측]
    p_last = h_ids[-1]
    src = g_obj.get("원천") or {}
    sobi = g_obj.get("소비처") or {}
    sw = g_obj.get("스위치") or {}
    st = g_obj.get("구조") or {}
    sg = g_obj.get("시점가정") or {}
    assump = g_obj.get("가정") or {}
    tbls = g_obj.get("표") or {}
    ont_meta = g_obj.get("온톨로지_메타") or {}
    raw_plugs = ont_meta.get("원천정합지표") or {}

    R_bear = dcf_engine_mod.계산(g_obj, "비관")
    R_base = dcf_engine_mod.계산(g_obj, "기준")
    R_bull = dcf_engine_mod.계산(g_obj, "낙관")
    yb = R_base["요약"]
    s2 = R_base["2.DCF"]

    rev_last = max(1.0, _f((src.get("62") or {}).get(p_last)))
    # 한 해 금액(가정의 연간 칸 · 예측 마지막 해)과 견줄 때는 마지막 실적을 연환산한다(누계 열이면 12 ÷ 개월, 회계연도 말이면 1)
    rev_last_ann = rev_last * 12.0 / float(ax.열[ax.실적[-1]].개월)
    rev_end = max(1.0, _f((s2.get("11") or {}).get(f_ids[-1])))
    tv_wacc = _f(yb.get("영구기간WACC"))
    fc_wacc = _f(yb.get("예측기간WACC"))
    tv_g = _f(yb.get("영구성장률"))
    tv_roic = _f(yb.get("영구ROIC"))
    tv_opm = _f(yb.get("영구기간영업이익률"))
    rf_tv = _가정rf((g_obj.get("WACC") or {}).get("영구기간"))
    spread_bp = round((tv_roic - tv_wacc) * 10000)
    moat_band = ont["해자스프레드기준"]

    gates: list[dict[str, str]] = []
    review_dispositions: dict[str, str] = {}
    declared_disp = ont_meta.get("게이트소명") or {}

    def _dispose(code: str, measured: str) -> None:
        """검토 사유는 측정된 사실만 적고, 회사 고유 사유는 설계도가 근거와 함께 선언한 경우에만 덧붙인다."""
        own = str(declared_disp.get(code) or "").strip()
        review_dispositions[code] = f"{measured} {own}".strip()

    def _verdict(ok_cond: bool, warn_cond: bool = False) -> str:
        if ok_cond:
            return "통과"
        if warn_cond:
            return "검토"
        return "실패"

    # H-01: R&D 지출 보존 및 US-GAAP R&D 자본화 그림자 진단
    hist_rd_plus_int = [
        (_f((src.get("575") or {}).get(p)) + _f((src.get("535") or {}).get(p)) + _f((src.get("81") or {}).get(p))) / max(1.0, _f((src.get("62") or {}).get(p)))
        for p in h_ids
    ]
    hist_rd_med = _median(hist_rd_plus_int, 0.0)
    r112_b = _f((((assump.get("112") or {}).get("기준")) or {}).get(f_ids[0]), 0.0)
    r138_b = _f((((assump.get("138") or {}).get("기준")) or {}).get(f_ids[0]), 0.0)
    pay_ratio_approx = _f((src.get("531") or {}).get(p_last)) / rev_last
    int_acq_b = 무형투입비율(assump, ax, rev_last_ann)
    fc_rd_intensity = r112_b + pay_ratio_approx * r138_b + int_acq_b
    h01_ok = (hist_rd_med < 0.01) or (fc_rd_intensity >= hist_rd_med * 0.55)
    gates.append({
        "코드": "H-01",
        "항목": "연구개발·무형투입 총지출 연속성 검증",
        "판정": _verdict(h01_ok, hist_rd_med >= 0.01 and fc_rd_intensity >= hist_rd_med * 0.35),
        "측정치": f"실적 R&D+무형취득 중앙값 {hist_rd_med*100:.2f}% vs 첫예측 {fc_rd_intensity*100:.2f}%",
        "근거": "과거 공시 연구개발비(인건비 포함) 및 무형자산 취득 집약도 대비 예측기간 연구개발 총투입이 임의 단절 없이 유지되는지 검산했습니다.",
    })

    # H-02: 성격별 영업비용 대 손익계산서 영업비용(SBC 포함) 대사 및 차이 메우기(c7 plug) 비율 검증
    pl_opex_last = _f((src.get("63") or {}).get(p_last)) + _f((src.get("65") or {}).get(p_last))
    nat_opex_last = (
        sum(_f((src.get(str(r)) or {}).get(p_last)) for r in range(571, 578))
        + _f((src.get("531") or {}).get(p_last))
        + _f((src.get("77") or {}).get(p_last))
        + _f((src.get("78") or {}).get(p_last))
    )
    opex_gap = abs(pl_opex_last - nat_opex_last)
    c7_plug_ratio = _f(raw_plugs.get("영업비용_원천차이비율"), 0.0)
    h02_ok = (opex_gap <= max(1.0, pl_opex_last * 0.002)) and (c7_plug_ratio <= 0.005)
    gates.append({
        "코드": "H-02",
        "항목": "주식보상비용(SBC) 포함 영업비용 대사 및 잔차 비율 검증",
        "판정": _verdict(h02_ok, opex_gap <= pl_opex_last * 0.01 and c7_plug_ratio <= 0.015),
        "측정치": f"손익 영업비용 {pl_opex_last:,.1f} vs 성격별 {nat_opex_last:,.1f} (잔차보정률 {c7_plug_ratio*100:.3f}%)",
        "근거": "주식보상비용을 제거하지 않고 손익계산서 영업비용과 성격별 원가·인건비·상각비 합계 및 잔차 보정 폭(0.5% 이하)을 함께 검산했습니다.",
    })

    # H-03: 리스부채 브리지 차감 대 사용권자산·리스료 상호배타 검증
    l_inc = sw.get("리스부채포함", "포함")
    l_amt = _f((src.get("39") or {}).get(p_last)) + _f((src.get("47") or {}).get(p_last))
    debt_bridge = _f(s2.get("61"))
    non_lease_debt = sum(_f((src.get(str(r)) or {}).get(p_last)) for r in (37, 38, 45, 46, 110, 111))
    if l_inc == "포함":
        h03_ok = (sobi.get("19") == "영업자산(사용권)") and ("39" not in sobi) and ("47" not in sobi) and (abs(debt_bridge - (non_lease_debt + l_amt)) <= 1.0)
    else:
        h03_ok = (sobi.get("19") == "명시적 제외") and (sobi.get("39") == "명시적 제외") and (sobi.get("47") == "명시적 제외") and (abs(debt_bridge - non_lease_debt) <= 1.0)
    gates.append({
        "코드": "H-03",
        "항목": "리스부채·사용권자산 상호배타 대사",
        "판정": _verdict(h03_ok, False),
        "측정치": f"모드={l_inc} · 리스부채 {l_amt:,.1f} · 브리지차입금 {debt_bridge:,.1f}",
        "근거": "리스부채의 순차입금 포함 여부와 사용권자산(19)·유동/비유동리스부채(39·47) 소비처 및 2번 시트 차입금 합계가 정확히 일치하는지 검증했습니다.",
    })

    # H-04: 전환형·상환형 부채(110) 차감 대 희석주식수(956) 이중반영 차단 검증
    mez_amt = _f((src.get("110") or {}).get(p_last))
    diluted_sh = _f(sg.get("956"))
    h04_ok = (mez_amt >= 0) and (diluted_sh >= 0) and not (mez_amt > 0 and diluted_sh > 0)
    gates.append({
        "코드": "H-04",
        "항목": "전환·상환형 금융부채와 희석주식 이중반영 차단",
        "판정": _verdict(h04_ok, False),
        "측정치": f"전환금융부채(110) {mez_amt:,.1f} · 희석주식수(956) {diluted_sh:,.0f}주",
        "근거": "전환형 금융부채를 이자부부채로 차감하면서 동시에 전환주식을 희석주식수에 중복 합산하지 않았는지 검산했습니다.",
    })

    # H-05: 현금성자산 브리지 일치 및 최소영업현금 진단
    cash_src = _f((src.get("7") or {}).get(p_last)) + _f((src.get("8") or {}).get(p_last)) + _f((src.get("9") or {}).get(p_last))
    tot_cash = _f(s2.get("60"))
    cash_opex_last = max(1.0, pl_opex_last - _f((src.get("77") or {}).get(p_last)) - _f((src.get("78") or {}).get(p_last)))
    min_op_cash = round(cash_opex_last / 12.0, 1)
    h05_ok = (tot_cash >= 0.0) and (abs(tot_cash - cash_src) <= 1.0)
    gates.append({
        "코드": "H-05",
        "항목": "현금성자산 원천 대사 및 최소영업현금 진단",
        "판정": _verdict(h05_ok, False),
        "측정치": f"브리지현금 {tot_cash:,.1f} (원천합 {cash_src:,.1f}) · 1개월 현금비용 {min_op_cash:,.1f}",
        "근거": "현금·단기금융상품·단기투자자산(7~9행) 합계가 브리지 가산 현금(60행)과 일치하고 최소 영업현금 대비 초과유동성이 식별되는지 확인했습니다.",
    })

    # H-06: 비영업 투자지분(20·23·27·28) 투시 시가·장부 반영 및 처분 세효과율 검증
    eq_stakes = (st.get("가치조정") or {}).get("지분") or []
    nonop_bridge = _f(s2.get("59"))
    tax_217 = _f((sg.get("217") or {}).get("기준") if isinstance(sg.get("217"), dict) else sg.get("217"), 0.0)
    assoc_share = _f((ont.get("재무지문") or {}).get("관계기업_총자산비율"), 0.0)     # 메타 없이 들어온 가정(재무지문 없음)도 멈추지 않는다
    stakes_ok = True
    if assoc_share >= 0.15 and len(eq_stakes) == 0:
        stakes_ok = False
    for idx_eq in range(1, len(eq_stakes) + 1):
        b_eq = 970 + 10 * (idx_eq - 1)
        if _f(sg.get(str(b_eq + 0)), -1.0) <= 0 or not (0.10 <= _f(sg.get(str(b_eq + 6)), -1.0) <= 0.45):
            stakes_ok = False
    h06_ok = (nonop_bridge >= 0.0) and (0.10 <= tax_217 <= 0.40) and stakes_ok
    gates.append({
        "코드": "H-06",
        "항목": "비영업 투자지분 투시 평가 및 처분 세효과율 정합성",
        "판정": _verdict(h06_ok, nonop_bridge >= 0.0 and (0.10 <= tax_217 <= 0.40)),
        "측정치": f"비영업자산 브리지 {nonop_bridge:,.1f} · 별도지분 {len(eq_stakes)}건 · 세효과율 {tax_217*100:.1f}%",
        "근거": "중요 관계기업 지분(총자산 15% 이상)의 별도 평가 분리 여부, 비영업자산 양(+)의 반영액 및 처분 법인세율 유효 범위를 검산했습니다.",
    })

    # H-07: 비지배지분(NCI) 시나리오 배율 정합성 검증
    nci_bk = _f((src.get("57") or {}).get(p_last))
    nci_bridge = _f(s2.get("63"))
    nci_m = sg.get("220")
    if nci_bk > 0:
        m_bear = _f(nci_m.get("비관")) if isinstance(nci_m, dict) else 0.0
        m_base = _f(nci_m.get("기준")) if isinstance(nci_m, dict) else 0.0
        m_bull = _f(nci_m.get("낙관")) if isinstance(nci_m, dict) else 0.0
        h07_ok = (nci_bridge > 0) and (0.3 <= m_bear <= m_base <= m_bull <= 3.0)
    else:
        h07_ok = abs(nci_bridge) <= 0.5
    gates.append({
        "코드": "H-07",
        "항목": "비지배지분(NCI) 시나리오 연동 차감 검증",
        "판정": _verdict(h07_ok, False),
        "측정치": f"원천 비지배지분 {nci_bk:,.1f} · 브리지 차감 {nci_bridge:,.1f}",
        "근거": "연결 비지배지분이 존재할 때 시나리오별 단조 배율(비관<=기준<=낙관)로 차감되고, 없을 때 0으로 일치하는지 검산했습니다.",
    })

    # H-08: 경기순환 10년 중립마진 수렴(±3.0%p) 및 비순환 실적 최고치 +3.0%p 초과 마진 브리지 검증
    f_opms = [_f((s2.get("15") or {}).get(p)) / max(1.0, _f((s2.get("11") or {}).get(p))) for p in f_ids]
    hist_opms = [_f((src.get("66") or {}).get(p)) / max(1.0, _f((src.get("62") or {}).get(p))) for p in h_ids]
    cyc_stats = ont.get("과거사이클통계")
    alt_mid_opm = ont_meta.get("대안정상화영업이익률")
    if "M1_경기순환" in ont["보조표지"]:
        if cyc_stats is not None:
            mid_ref = float(cyc_stats["정상조업_누적풀링영업이익률"])
            mid_src_lbl = f"{cyc_stats['표본연수']}개년 공시 사이클 풀링"
        elif isinstance(alt_mid_opm, (int, float)):
            mid_ref = float(alt_mid_opm)
            mid_src_lbl = "공시 사이클 중립"
        else:
            mid_ref = _mean(hist_opms, tv_opm)
            mid_src_lbl = "3개년 실적 평균"
        gap_from_mid = tv_opm - mid_ref
        has_inflection = (len(f_opms) >= 3) and (min(f_opms[1:]) < max(f_opms) - 0.005)
        h08_ok = (-0.04 <= gap_from_mid <= 0.030) and (has_inflection or tv_opm <= max(hist_opms) + 0.02)
        h08_warn = (-0.06 <= gap_from_mid <= 0.045)
        if not h08_ok and h08_warn:
            _dispose("H-08", f"영구 영업이익률 {tv_opm*100:.2f}%는 {mid_src_lbl} {mid_ref*100:.2f}%와 {gap_from_mid*100:+.2f}%p 차이가 있어 중립 마진을 그대로 쓴 대안 주당가치를 함께 봐야 합니다.")
        gates.append({
            "코드": "H-08",
            "항목": "경기순환 정점 외삽 차단 및 10년 중립 마진 수렴 검증",
            "판정": _verdict(h08_ok, h08_warn),
            "측정치": f"영구 OPM {tv_opm*100:.2f}% vs {mid_src_lbl} {mid_ref*100:.2f}% (차이 {gap_from_mid*100:+.2f}%p)",
            "근거": "경기순환 기업의 영구 영업이익률을 장기 공시 사이클 실적에서 직접 산출한 중립 마진과 대조해 +3.0%p 이내 수렴 여부를 검산했습니다.",
        })
    else:
        hist_max_opm = max(hist_opms) if hist_opms else tv_opm
        opm_lift = tv_opm - hist_max_opm
        h08_ok = (-0.02 <= tv_opm) and (opm_lift <= 0.030)
        h08_warn = (-0.02 <= tv_opm) and (opm_lift <= 0.055)
        if not h08_ok and h08_warn:
            _dispose("H-08", f"영구 영업이익률 {tv_opm*100:.1f}%는 최근 3개년 최고치 {hist_max_opm*100:.1f}%보다 {opm_lift*100:.1f}%p 높은 가정입니다.")
        gates.append({
            "코드": "H-08",
            "항목": "비순환 업종 영구 영업이익률 확장 한도(+3.0%p) 검증",
            "판정": _verdict(h08_ok, h08_warn),
            "측정치": f"실적 OPM 최고 {hist_max_opm*100:.1f}% · 영구 OPM {tv_opm*100:.1f}% (변동 {opm_lift*100:+.1f}%p)",
            "근거": "비순환 업종의 영구 영업이익률이 직전 3개년 실적 최고치 대비 +3.0%p를 초과하면 검토 경보를 발령하고 +5.5%p 초과 시 실패로 차단합니다.",
        })

    # H-09: 전방 유효시장(TAM) 점유율 상한 검증 (숨은 1.25배 완화 제거: 낙관 초과 시 정직하게 '검토' 표기)
    tam_info = ont_meta.get("시장상한") or {}
    tam_end = _f(tam_info.get("최종연도TAM"), 0.0)
    rev_end_bull = max(1.0, _f((R_bull["2.DCF"].get("11") or {}).get(f_ids[-1])))
    if tam_end > 0:
        cap_pct = _f(tam_info.get("합리적점유율상한_pct"), 45.0)
        base_sh = rev_end / tam_end * 100.0
        bull_sh = rev_end_bull / tam_end * 100.0
        h09_ok = (base_sh <= cap_pct) and (bull_sh <= cap_pct)
        h09_warn = (base_sh <= cap_pct) and (bull_sh <= cap_pct * 1.15)
        if not h09_ok and h09_warn:
            _dispose("H-09", f"낙관 시나리오는 최종연도 시장점유율 {bull_sh:.1f}%를 전제해 설정한 상한 {cap_pct:.1f}%를 넘습니다. 기준 시나리오는 {base_sh:.1f}%입니다.")
        gates.append({
            "코드": "H-09",
            "항목": "전방 시장(TAM) 점유율 천장 검증",
            "판정": _verdict(h09_ok, h09_warn),
            "측정치": f"최종연도 점유율 기준 {base_sh:.1f}% · 낙관 {bull_sh:.1f}% (상한 {cap_pct:.1f}%)",
            "근거": f"기준·낙관 모두 전방 유효시장({tam_info.get('출처','산업 TAM')}) 점유율 상한 이내일 때만 통과시키며, 낙관이 상한~1.15배 구간이면 검토로 분류합니다.",
        })
    else:
        mult_rev = rev_end / rev_last_ann
        gates.append({
            "코드": "H-09",
            "항목": "최종연도 외형 배율 상한 검증",
            "판정": _verdict(mult_rev <= 3.5, mult_rev <= 5.0),
            "측정치": f"최종연도 매출 / 직전실적 = {mult_rev:.2f}배",
            "근거": "전방 TAM 미지정 시 외형 확장 배율이 물리적 상한 이내인지 검산했습니다.",
        })

    # H-10: 다중 매출 스트림 분해 및 차이 메우기 전 원천 부문합계 대사 검증
    segs_decl = st.get("매출구분") or []
    seg_hist_gaps = []
    for p in h_ids:
        s_sum = sum(_f((src.get("91" if int(s["번호"]) == 6 else str(85 + int(s["번호"]))) or {}).get(p)) for s in segs_decl)
        seg_hist_gaps.append(abs(s_sum - _f((src.get("62") or {}).get(p))))
    max_seg_gap = max(seg_hist_gaps) if seg_hist_gaps else 0.0
    seg_raw_gap_ratio = _f(raw_plugs.get("부문매출_원천차이비율"), 0.0)
    has_decomposed_primary = any(s.get("경로") in ("수준", "증가율") and int(s.get("번호", 6)) < 6 for s in segs_decl)
    h10_ok = (len(segs_decl) >= 2) and (max_seg_gap <= 1.0) and (seg_raw_gap_ratio <= 0.005) and has_decomposed_primary
    gates.append({
        "코드": "H-10",
        "항목": "다중 매출 스트림 분해 및 원천 부문합계 완전 대사",
        "판정": _verdict(h10_ok, len(segs_decl) >= 2 and max_seg_gap <= 5.0 and seg_raw_gap_ratio <= 0.02),
        "측정치": f"스트림 {len(segs_decl)}개 · 부문합 오차 {max_seg_gap:.3f} (원천보정률 {seg_raw_gap_ratio*100:.3f}%)",
        "근거": "2개 이상의 사업 스트림 분해 여부와 잔여 보정 전 공시 부문합계의 손익계산서 매출액 일치성을 동시에 검증했습니다.",
    })

    # H-11: 성장은 공짜가 아니다 — 누적 CAPEX/상각비 + 첫 예측연도 상각비율 연속성(상각 단절 차단) + 영구 재투자율 검증
    reinv_tv = _f(yb.get("재투자율")) * 100.0
    capex_sum = sum(abs(_f((s2.get("21") or {}).get(p))) for p in f_ids)
    da_sum = sum(abs(_f((s2.get("20") or {}).get(p))) for p in f_ids)
    capex_da_ratio = capex_sum / max(1.0, da_sum)
    hist_da_ratio = (_f((src.get("77") or {}).get(p_last)) + _f((src.get("78") or {}).get(p_last))) / rev_last
    yr1_da_ratio = abs(_f((s2.get("20") or {}).get(f_ids[0]))) / max(1.0, _f((s2.get("11") or {}).get(f_ids[0])))
    da_continuity_ok = (hist_da_ratio < 0.005) or (0.62 <= (yr1_da_ratio / hist_da_ratio) <= 1.75)
    rev0_fc, n_yrs_fc = 성장밑(g_obj, ax)
    rev_cagr_fc = (rev_end / max(1.0, rev0_fc)) ** (1.0 / n_yrs_fc) - 1.0
    stc_decl = _f((((assump.get("859") or {}).get("기준")) or {}).get(f_ids[0]), 0.0) if (st.get("투자") or {}).get("성장규칙") == "매출자본비율" else 0.0
    # 회전율은 한 해 매출 ÷ 잔액이다. 누계 열 매출은 연환산(12 ÷ 개월, 회계연도 열은 1). 사전컴파일 설비회전실적과 같은 뜻
    ann_h = {ax.ID[i]: 12.0 / float(ax.열[i].개월) for i in ax.실적}
    turn_all = [_f((src.get("62") or {}).get(p)) * ann_h[p] / max(1e-9, _f((src.get("17") or {}).get(p)) + _f((src.get("18") or {}).get(p))) for p in h_ids]
    turn_tan = [_f((src.get("62") or {}).get(p)) * ann_h[p] / max(1e-9, _f((src.get("17") or {}).get(p))) for p in h_ids]
    stc_lo, stc_hi = min(turn_all) * 0.5, max(turn_tan) * 2.0
    stc_ok = (stc_decl <= 0.0) or (stc_lo <= stc_decl <= stc_hi)
    stc_note = f" · 매출/설비 {stc_decl:.1f}배(실적 유무형 {turn_all[-1]:.1f}배)" if stc_decl > 0 else ""
    h11_ok = stc_ok and (reinv_tv > 0.0) and da_continuity_ok and (capex_da_ratio >= (0.98 if rev_cagr_fc > tv_g + 0.01 else 0.80))
    gates.append({
        "코드": "H-11",
        "항목": "설비·영구 재투자 정합성 및 첫 예측연도 상각 연속성 검증",
        "판정": _verdict(h11_ok, da_continuity_ok and capex_da_ratio >= 0.85 and reinv_tv > 0.0),
        "측정치": f"누적 CAPEX/상각 {capex_da_ratio:.2f}배 · 상각률(실적 {hist_da_ratio*100:.1f}% / 첫예측 {yr1_da_ratio*100:.1f}%) · 영구재투자 {reinv_tv:.1f}%{stc_note}",
        "근거": "누적 자본적지출의 상각 보전 비율, 직전 실적 대비 첫 예측연도 상각비율 연속성(상각 단절 방지), 양(+)의 영구 재투자율, 성장 설비 1단위당 매출이 공시 실적 회전율 범위(하단 0.5배~상단 2배) 안인지 검산했습니다.",
    })

    # H-12: 해자 등급별 영구 RONIC - WACC 초과수익 스프레드 상한 검증
    h12_ok = (-50 <= spread_bp <= moat_band["권장상한_bp"])
    h12_warn = (-100 <= spread_bp <= moat_band["경보상한_bp"])
    gates.append({
        "코드": "H-12",
        "항목": "해자 등급별 영구 초과수익(RONIC - WACC) 상한 검증",
        "판정": _verdict(h12_ok, h12_warn),
        "측정치": f"{ont['해자등급']} · 스프레드 {spread_bp:+d}bp (권장상한 {moat_band['권장상한_bp']}bp / 경보상한 {moat_band['경보상한_bp']}bp)",
        "근거": "영구 신규투자수익률(RONIC)과 영구 WACC의 스프레드가 해자 등급별 권장 경쟁수렴 상한 이내인지 검산했습니다.",
    })

    # H-13: 영구성장률(g) 무위험이자율(Rf) 초과 시 즉시 '실패' 판정
    g_bull = _f((sg.get("212") or {}).get("낙관") if isinstance(sg.get("212"), dict) else tv_g)
    h13_ok = (tv_g <= rf_tv) and (g_bull <= rf_tv + 0.004) and ((tv_wacc - g_bull) >= 0.025)
    h13_warn = (tv_g <= rf_tv + 0.001) and (g_bull <= rf_tv + 0.006) and ((tv_wacc - g_bull) >= 0.020)
    gates.append({
        "코드": "H-13",
        "항목": "영구성장률(g) 무위험이자율 천장 및 할인율 안전마진",
        "판정": _verdict(h13_ok, h13_warn),
        "측정치": f"기준 g {tv_g*100:.2f}% · 낙관 g {g_bull*100:.2f}% · Rf {rf_tv*100:.2f}% · 영구WACC {tv_wacc*100:.2f}%",
        "근거": "기준 영구성장률이 무위험이자율(Rf)을 초과하거나 영구 WACC와의 안전마진이 2.0%p 미만이면 즉시 실패로 차단합니다.",
    })

    # H-14: 자본비용 서열(Ke > 세전 Kd > 세후 Kd) 및 성숙기 WACC 수렴 검증
    w3 = R_base["3.WACC"]
    ke_v = _f((w3.get("16") or {}).get("예측값"))
    kd_pre = _f((w3.get("19") or {}).get("예측값"))
    kd_aft = _f((w3.get("20") or {}).get("예측값"))
    wacc_conv_ok = (not hz["연도별WACC사용"]) or (abs(fc_wacc - tv_wacc) >= 0.0005)
    h14_ok = (ke_v > kd_pre >= kd_aft > 0.0) and wacc_conv_ok
    gates.append({
        "코드": "H-14",
        "항목": "자본비용 서열(Ke > Kd) 및 성숙기 WACC 수렴 작동 검증",
        "판정": _verdict(h14_ok, False),
        "측정치": f"Ke {ke_v*100:.2f}% > 세전Kd {kd_pre*100:.2f}% · 예측WACC {fc_wacc*100:.2f}% · 영구WACC {tv_wacc*100:.2f}%",
        "근거": "자기자본비용이 타인자본비용보다 높고 수렴 구간 설정 시 예측 WACC가 성숙기 영구 WACC로 실제 수렴하는지 검산했습니다.",
    })

    # H-15: 전 시트 인과 배선(물량가중치 합 1.0 · 인원탄력성 · 매출비율 CPI 이중가산 및 명목잔고 물량단위원가 이중가산 차단)
    need_191 = any("물량단위원가" in (cl.get("산식"), cl.get("보조산식", "없음")) for cl in (st.get("원가줄") or []))
    need_193 = ((st.get("인건비") or {}).get("산정방식") == "인원" and (st.get("인건비") or {}).get("인원경로") == "물량연동")
    w_cost_sum = sum(_f((tbls.get(str(600 + 10 * sno + 7)) or {}).get("원가가중")) for sno in range(1, 6))
    w_emp_sum = sum(_f((tbls.get(str(600 + 10 * sno + 7)) or {}).get("인원가중")) for sno in range(1, 6))
    no_cpi_double = not any(
        cl.get("산식") == "매출액비율" and cl.get("연동기준", "매출액") == "매출액" and cl.get("가격지수") == "소비자물가"
        for cl in (st.get("원가줄") or [])
    )
    has_currency_unit_vol = any(
        s.get("경로") == "수준" and any(u in str(s.get("판매량단위", "")) for u in ("원", "달러", "USD", "KRW"))
        for s in segs_decl
    )
    no_nominal_vol_unitcost = not (has_currency_unit_vol and need_191)
    elast_ok = (not need_193) or (0.05 <= _f(sg.get("521"), 0.0) <= 1.0)
    c_w_ok = (not need_191) or (abs(w_cost_sum - 1.0) <= 0.005)
    e_w_ok = (not need_193) or (abs(w_emp_sum - 1.0) <= 0.005)
    h15_ok = no_cpi_double and no_nominal_vol_unitcost and elast_ok and c_w_ok and e_w_ok
    c_lbl = f"{w_cost_sum:.3f}" if need_191 else "미사용(매출연동)"
    e_lbl = f"{w_emp_sum:.3f}" if need_193 else "미사용(직접증가율)"
    gates.append({
        "코드": "H-15",
        "항목": "매출-원가-인건비 시트 간 물량가중치·명목이중가산 차단 검증",
        "판정": _verdict(h15_ok, False),
        "측정치": f"원가가중={c_lbl} · 인원가중={e_lbl} · 이중물가차단={no_cpi_double and no_nominal_vol_unitcost}",
        "근거": "물량가중치 합계(1.000), 인원 탄력성(0.05~1.00), 매출액비율 CPI 이중가산 차단, 화폐단위 저량 스트림의 물량단위원가 이중가산 차단을 전수 검산했습니다.",
    })

    # H-16: 5x5 격자 20쌍 전수 단조성(모든 행·열 인접 셀 엄격 증가) 및 역산 해 검증
    g5x5 = frontier_2d.get("격자_5x5") or []
    full_grid_monotonic, growth_consistent, rev_cols = False, False, []
    if len(g5x5) == 5 and all(len(row_r) == 5 for row_r in g5x5):
        horiz_ok = all(_f(g5x5[r][c + 1].get("pps")) > _f(g5x5[r][c].get("pps")) for r in range(5) for c in range(4))
        vert_ok = all(_f(g5x5[r + 1][c].get("pps")) > _f(g5x5[r][c].get("pps")) for r in range(4) for c in range(5))
        full_grid_monotonic = horiz_ok and vert_ok
        # 이익률이 낮으면 성장에 드는 투자가 버는 돈보다 커서 성장이 값을 깎는다(투하자본이익률 < 자본비용). 이때도 성장의 효과는 이익률이 높을수록 커져야 한다.
        eff = [[_f(g5x5[r + 1][c].get("pps")) - _f(g5x5[r][c].get("pps")) for c in range(5)] for r in range(4)]
        rev_cols = [c for c in range(5) if any(e[c] <= 0 for e in eff)]
        # 검토로 두는 조건: 기준 이익률 이상에서는 성장이 값을 올리고, 값을 깎는 열은 모든 구간에서 깎으며, 하단 < 기준 < 상단이다. 하나라도 어긋나면 실패다.
        growth_consistent = (
            horiz_ok
            and all(e[c + 1] > e[c] for e in eff for c in range(4))
            and all(c < 2 for c in rev_cols)
            and all(e[c] < 0 for e in eff for c in rev_cols)
            and _f(g5x5[0][0].get("pps")) < _f(g5x5[2][2].get("pps")) < _f(g5x5[4][4].get("pps"))
        )
    mkt_p = _f((src.get("99") or {}).get(p_last))
    imp_m = frontier_2d.get("기준가_고정성장시_내재영업이익률_pct")
    imp_g = frontier_2d.get("기준가_고정마진시_내재매출CAGR_pct")
    has_rev_info = (mkt_p <= 0) or (imp_m is not None) or (imp_g is not None)
    h16_ok = full_grid_monotonic and has_rev_info
    lo_pps = _f(g5x5[0][0].get("pps")) if len(g5x5) == 5 else 0.0
    mid_pps = _f(g5x5[2][2].get("pps")) if len(g5x5) == 5 else 0.0
    hi_pps = _f(g5x5[4][4].get("pps")) if len(g5x5) == 5 else 0.0
    if not full_grid_monotonic and growth_consistent and rev_cols:
        _dispose("H-16", f"장기 이익률이 {_f(g5x5[2][max(rev_cols)].get('tv_opm_pct')):.1f}% 이하로 떨어지면 매출이 더 빨리 늘수록 주당가치가 오히려 내려갑니다. 성장에 드는 투자가 벌어들이는 돈보다 크기 때문입니다.")
    gates.append({
        "코드": "H-16",
        "항목": "시장 내재 5x5 격자 전수(20쌍) 단조성 및 역산 검증",
        "판정": _verdict(h16_ok, full_grid_monotonic or (growth_consistent and has_rev_info)),
        "측정치": f"전수단조={full_grid_monotonic} · 성장이 값을 깎는 이익률 열 {len(rev_cols)}개 · 하단 {lo_pps:,.2f} < 기준 {mid_pps:,.2f} < 상단 {hi_pps:,.2f}",
        "근거": "5x5 엔진 역산 격자의 모든 행(마진 축 20쌍)과 모든 열(성장 축 20쌍)이 단조 증가하고 기준일 종가 역산 해가 산출되는지 검산했습니다. 기준보다 낮은 이익률 열에서만, 그 열의 모든 구간에서 성장이 값을 깎으면 검토로 두고 그 밖의 역전은 실패로 둡니다.",
    })

    # H-17: 3P 시나리오 단조성·양(+)의 비관 주당가치·과도한 스팬(<=10배) 검증
    p_bear = _f(R_bear["요약"].get("주당가치"))
    p_base = _f(yb.get("주당가치"))
    p_bull = _f(R_bull["요약"].get("주당가치"))
    has_3p_block = all(k in ((g_obj.get("3P") or {}).get("시나리오") or {}) for k in ("비관", "기준", "낙관"))
    span_mult = p_bull / max(1e-6, p_bear) if p_bear > 0 else 999.0
    band_decl = ont_meta.get("영구마진대역") or {}
    band_miss = []
    for sc_b, R_b in (("비관", R_bear), ("기준", R_base), ("낙관", R_bull)):
        bd = band_decl.get(sc_b)
        if isinstance(bd, (list, tuple)) and len(bd) == 2:
            opm_b = _f(R_b["요약"].get("영구기간영업이익률"))
            if not (_f(bd[0]) - 5e-4 <= opm_b <= _f(bd[1]) + 5e-4):
                band_miss.append(f"{sc_b} {opm_b*100:.1f}%(서사 {_f(bd[0])*100:.1f}~{_f(bd[1])*100:.1f}%)")
    h17_ok = (0.0 < p_bear < p_base < p_bull) and has_3p_block and (1.15 <= span_mult <= 10.0) and not band_miss
    h17_warn = (0.0 < p_bear < p_base < p_bull) and has_3p_block and (1.15 <= span_mult <= 25.0) and not band_miss
    if not h17_ok and (h17_warn or (0.0 < p_bear < p_base < p_bull and span_mult > 25.0)):
        _dispose("H-17", f"낙관 주당가치가 비관의 {span_mult:.1f}배여서 기준값 하나보다 범위 전체를 봐야 합니다.")
    gates.append({
        "코드": "H-17",
        "항목": "3P 시나리오 단조성·계속기업 양수·스팬 적정성 검증",
        "판정": _verdict(h17_ok, h17_warn),
        "측정치": f"비관 {p_bear:,.2f} < 기준 {p_base:,.2f} < 낙관 {p_bull:,.2f} (배율 {span_mult:.2f}배)" + (f" · 서사와 다른 영구마진: {', '.join(band_miss)}" if band_miss else ""),
        "근거": "엄격 단조 순서(0 < 비관 < 기준 < 낙관), 3P 개연성 판정 완비 및 시나리오 배율 적정성(1.15~10.0배 통과, 10~25배 검토)을 검산했습니다.",
    })

    # H-18: 재무상태표 대차잔차(보정 전 원천 괴리 포함)·운전자본 세금배제·법인세 결손금/국세 세액공제한도율 실검산
    bs_gaps = []
    for p in h_ids:
        a_sum = sum(_f((src.get(str(r)) or {}).get(p)) for r in list(range(7, 16)) + list(range(17, 32)))
        l_sum = sum(_f((src.get(str(r)) or {}).get(p)) for r in list(range(34, 44)) + [45, 46, 110, 111, 47, 48, 49, 50, 51, 52, 53])
        e_sum = _f((src.get("56") or {}).get(p)) + _f((src.get("57") or {}).get(p))
        bs_gaps.append(abs(a_sum - l_sum - e_sum))
    max_bs_gap = max(bs_gaps) if bs_gaps else 0.0
    bs_raw_plug_ratio = _f(raw_plugs.get("대차_원천차이비율"), 0.0)

    r178_tv = _f((((assump.get("178") or {}).get("기준")) or {}).get("TV"), -1.0)
    r190_tv = _f((((assump.get("190") or {}).get("기준")) or {}).get("TV"), 0.0)
    r190_f0 = _f((((assump.get("190") or {}).get("기준")) or {}).get(f_ids[0]), 0.0)
    wc_ok = (sobi.get("12") == "명시적 제외") and (sobi.get("41") == "명시적 제외") and (0.5 <= r178_tv <= 260.0) and (abs(r190_tv - r190_f0) <= 0.005)
    # 당기법인세 순부채(41 - 12)는 운전자본에서 빠진 만큼 브리지(218)에서 정확히 한 번 정산되어야 한다.
    net_ctax = _f((src.get("41") or {}).get(p_last)) - _f((src.get("12") or {}).get(p_last))
    ctax_expect = -(
        _f(ont_meta.get("설비미지급금분리액")) + _f(ont_meta.get("미지급배당금분리액")) + _f(ont_meta.get("이용자예수금분리액"))
        + _f(ont_meta.get("차입성청구권차감액")) + net_ctax
    )
    v218 = sg.get("218")
    v218_all = [_f(v218.get(sc)) for sc in ("비관", "기준", "낙관")] if isinstance(v218, dict) else [_f(v218)] * 3
    ctax_ok = (not ont_meta.get("기타조정218_직접지정")) and all(abs(x - ctax_expect) <= 1.0 for x in v218_all) and abs(_f(s2.get("65")) - ctax_expect) <= 1.0

    r196_tv = _f((((assump.get("196") or {}).get("기준")) or {}).get("TV"), 0.0)
    nol_info = ((g_obj.get("관측") or {}).get("이월결손금")) or {}
    nol_init = _f(nol_info.get("기초잔액"), 0.0)
    nol_cap = _f(nol_info.get("공제한도율"), 0.80)
    r204_base = ((assump.get("204") or {}).get("기준")) or {}
    ebit_s10 = ((R_base.get("10.Tax") or {}).get("10")) or {}
    nol_ok = abs(_f(r204_base.get("TV"), 0.0)) <= 1e-6
    if nol_init > 0:
        used_sum = 0.0
        for col in f_ids:
            sh_c = _f(r204_base.get(col), 0.0)
            max_sh_c = max(0.0, _f(ebit_s10.get(col), 0.0)) * nol_cap * r196_tv + 1.0
            if sh_c < -1e-6 or sh_c > max_sh_c:
                nol_ok = False
            if r196_tv > 0:
                used_sum += sh_c / r196_tv
        if used_sum > nol_init + 2.0 or used_sum <= 0.0:
            nol_ok = False
    else:
        if any(abs(_f(r204_base.get(col))) > 1e-4 for col in f_ids):
            nol_ok = False

    # Verify national corporate tax credit ceiling rate (208): for KRW large firms, 208 <= (tax_rate / 1.1) - 0.17 + 0.002 (no local surtax mixing!)
    curr_code = str((g_obj.get("메타") or {}).get("표시통화", "KRW")).upper()
    is_sme_flag = (nol_info.get("중소기업") == "예")
    cap_208 = _f(sg.get("208"), 0.0)
    if curr_code == "KRW" and not is_sme_flag and r196_tv >= 0.22:
        max_legal_208 = (r196_tv / 1.1) - 0.17 + 0.002
        credit_unit_ok = (0.01 <= cap_208 <= max_legal_208)
    else:
        credit_unit_ok = (0.01 <= cap_208 <= r196_tv)

    credit_on = ((st.get("법인세") or {}).get("세액공제이월") == "예")
    credit_ok = credit_unit_ok and ((not credit_on) or (_f(s2.get("132"), 0.0) >= 0.0))
    tax_ok = (0.15 <= r196_tv <= 0.35) and nol_ok and credit_ok

    # 공시 합계 대사: 잔여 행이 빠진 금액을 흡수하므로 대차일치만으로는 누락이 안 보인다. 따로 적은 공시 값과 견준다.
    tie = ont_meta.get("공시합계대사") or {}
    tie_bad = [f"{k} 차이 {_f(v) * 100:.1f}%" for k, v in tie.items() if abs(_f(v)) > 0.01]
    base_onwc = (sum(_f((src.get(r) or {}).get(p_last)) for r in ("14", "15")) - sum(_f((src.get(r) or {}).get(p_last)) for r in ("35", "36", "40", "43")))
    wc_decl = ont_meta.get("기준일_기타운전자본")
    wc_def_ok = wc_decl is None or abs(base_onwc - _f(wc_decl)) <= 1.0
    if not tie:
        _dispose("H-18", "영업이익과 부채총계를 공시 합계와 따로 대사하지 않았습니다.")
    ctax_ok = ctax_ok and wc_def_ok and not tie_bad
    h18_ok = bool(tie) and (max_bs_gap <= 0.5) and (bs_raw_plug_ratio <= 0.08) and wc_ok and tax_ok and ctax_ok
    gates.append({
        "코드": "H-18",
        "항목": "대차잔차·운전자본 세금배제·국세 세액공제한도율·결손금 실검산",
        "판정": _verdict(h18_ok, max_bs_gap <= 1.0 and bs_raw_plug_ratio <= 0.15 and tax_ok and ctax_ok),
        "측정치": f"BS오차 {max_bs_gap:.3f}(보정률 {bs_raw_plug_ratio*100:.2f}%) · 세율 {r196_tv*100:.2f}% · 세액공제한도 {cap_208*100:.2f}% · 당기법인세 순부채 {net_ctax:,.1f}(브리지 정산 {'확인' if ctax_ok else '누락'}) · 공시 합계 대사 {', '.join(tie_bad) or (f'{len(tie)}건 일치' if tie else '없음')} · 기초 운전자본 정의 {'일치' if wc_def_ok else '불일치'}",
        "근거": "대차일치 및 잔여계정 보정률, 당기법인세(12·41)의 운전자본 제외와 브리지 1회 정산, 지방소득세를 제외한 국세 기준 최저한세 세액공제한도율(208), 결손금 한도(80%)를 전수 실검산했습니다.",
    })

    pass_cnt = sum(1 for x in gates if x["판정"] == "통과")
    warn_cnt = sum(1 for x in gates if x["판정"] == "검토")
    fail_cnt = sum(1 for x in gates if x["판정"] == "실패")

    cyc_target = (
        float(cyc_stats["정상조업_누적풀링영업이익률"])
        if ("M1_경기순환" in ont["보조표지"] and cyc_stats is not None)
        else (float(alt_mid_opm) if ("M1_경기순환" in ont["보조표지"] and isinstance(alt_mid_opm, (int, float))) else None)
    )
    alt_cyc = compute_midcycle_normalized_shadow_pps(g_obj, cyc_target, dcf_engine_mod) if cyc_target is not None else None
    rd_shadow = compute_us_rd_capitalization_shadow(g_obj, dcf_engine_mod)
    wacc_de_shadow = compute_intrinsic_de_wacc_shadow(g_obj, dcf_engine_mod)

    return {
        "온톨로지분류": ont,
        "예측기간판정": hz,
        "연장전후대조_5년기준": shadow_5y,
        "사이클중립마진_대안가치": alt_cyc,
        "미국R&D자본화_그림자진단": rd_shadow,
        "내재자본구조_WACC민감도": wacc_de_shadow,
        "시장내재_2차원프런티어": frontier_2d,
        "합리성게이트_18": gates,
        "게이트": gates,
        "검토소명": review_dispositions,
        "통과수": pass_cnt,
        "검토수": warn_cnt,
        "실패수": fail_cnt,
        "전체게이트수": len(gates),
    }


def verify_gates_are_falsifiable(g_valid: dict, ont: dict, hz: dict, shadow_5y: dict, frontier_2d: dict, dcf_engine_mod) -> dict[str, str]:
    """18개 전 게이트(H-01~H-18) 각각에 대해 결함을 주입하고 18개 모두가 실제로 '실패' 또는 '검토'로 전환되는지 전수 검증한다."""
    from 기간축 import 기간축
    ax = 기간축(g_valid)
    h_ids = [ax.ID[i] for i in ax.실적]
    f_ids = [ax.ID[i] for i in ax.예측]
    p0 = h_ids[-1]
    f0 = f_ids[0]

    def _gate_verdict(g_mut: dict, code: str, hz_mut: dict | None = None, fr_mut: dict | None = None) -> str:
        rep = evaluate_18_rationality_gates(g_mut, ont, hz_mut or hz, shadow_5y, fr_mut or frontier_2d, dcf_engine_mod)
        return next(x["판정"] for x in rep["게이트"] if x["코드"] == code)

    results: dict[str, str] = {}

    # H-01: Inject historical R&D = 15% of rev while zeroing forecast R&D & intangible capex
    m = copy.deepcopy(g_valid)
    rev0 = max(100.0, _f(m["원천"]["62"][p0]))
    for hp in h_ids:
        m["원천"].setdefault("575", {})[hp] = rev0 * 0.15
    # 연구개발 인건비 배분(138)을 0으로 만들 때는 그 몫을 판매관리 배분(142)으로 옮겨 합계 100%를 지킨다(합계가 깨지면 게이트가 아니라 엔진이 먼저 멈춘다).
    moved_pay = _f(((m["가정"].get("138") or {}).get("기준") or {}).get(f0))
    if moved_pay and isinstance((m["가정"].get("142") or {}).get("기준"), dict):
        m["가정"]["142"]["기준"][f0] = _f(m["가정"]["142"]["기준"].get(f0)) + moved_pay
    for rk_rd in ("112", "138", "160"):
        if rk_rd in m["가정"] and isinstance(m["가정"][rk_rd].get("기준"), dict):
            m["가정"][rk_rd]["기준"][f0] = 0.0
    results["H-01"] = _gate_verdict(m, "H-01")

    # H-02: Inject >5% c7 raw opex plug ratio
    m = copy.deepcopy(g_valid)
    m.setdefault("온톨로지_메타", {}).setdefault("원천정합지표", {})["영업비용_원천차이비율"] = 0.08
    results["H-02"] = _gate_verdict(m, "H-02")

    # H-03: Corrupt lease sobi
    m = copy.deepcopy(g_valid)
    m.setdefault("소비처", {})["19"] = "오류주입"
    results["H-03"] = _gate_verdict(m, "H-03")

    # H-04: Inject simultaneous convertible debt (110) and diluted shares (956)
    m = copy.deepcopy(g_valid)
    m["원천"].setdefault("110", {hp: 0.0 for hp in h_ids})[p0] = 500.0
    m["시점가정"]["956"] = 1000000
    results["H-04"] = _gate_verdict(m, "H-04")

    # H-05: Make cash row negative so source cash != bridge/valid cash
    m = copy.deepcopy(g_valid)
    m["원천"]["7"][p0] = -999999.0
    results["H-05"] = _gate_verdict(m, "H-05")

    # H-06: Corrupt non-op disposal tax rate 217 outside [10%, 40%]
    m = copy.deepcopy(g_valid)
    m["시점가정"]["217"] = {"비관": 0.85, "기준": 0.85, "낙관": 0.85}
    results["H-06"] = _gate_verdict(m, "H-06")

    # H-07: Inject positive NCI book value with inverted multiplier (Bear > Bull)
    m = copy.deepcopy(g_valid)
    m["원천"].setdefault("57", {hp: 0.0 for hp in h_ids})[p0] = 500.0
    m["시점가정"]["220"] = {"비관": 2.0, "기준": 1.0, "낙관": 0.5}
    results["H-07"] = _gate_verdict(m, "H-07")

    # H-08: Collapse active TV cost ratios to 0.1% so terminal OPM balloons unrealistically
    m = copy.deepcopy(g_valid)
    for ck in ("80", "84", "116"):
        if ck in m["가정"] and isinstance(m["가정"][ck].get("기준"), dict) and m["가정"][ck]["기준"].get("TV") is not None:
            m["가정"][ck]["기준"]["TV"] = 0.0001
    if "712" in m["가정"] and isinstance(m["가정"]["712"].get("기준"), dict):
        for col_k in m["가정"]["712"]["기준"]:
            m["가정"]["712"]["기준"][col_k] = -0.35
    results["H-08"] = _gate_verdict(m, "H-08")

    # H-09: Set tiny TAM share ceiling (0.1%)
    m = copy.deepcopy(g_valid)
    m.setdefault("온톨로지_메타", {})["시장상한"] = {"최종연도TAM": 10000.0, "합리적점유율상한_pct": 0.1, "출처": "반증테스트"}
    results["H-09"] = _gate_verdict(m, "H-09")

    # H-10: Inject >5% raw segment reconciliation discrepancy
    m = copy.deepcopy(g_valid)
    m.setdefault("온톨로지_메타", {}).setdefault("원천정합지표", {})["부문매출_원천차이비율"] = 0.09
    results["H-10"] = _gate_verdict(m, "H-10")

    # H-11: Break Year-1 depreciation rate (drop 156 to 0.1%) while historical D&A is material
    m = copy.deepcopy(g_valid)
    m["원천"]["77"][p0] = rev0 * 0.10
    if "156" in m["가정"] and isinstance(m["가정"]["156"].get("기준"), dict):
        m["가정"]["156"]["기준"][f0] = 0.001
    results["H-11"] = _gate_verdict(m, "H-11")

    # H-12: Push perpetual RONIC (219) to 48% above moat ceiling
    m = copy.deepcopy(g_valid)
    m["시점가정"]["219"] = {"비관": 0.40, "기준": 0.48, "낙관": 0.55}
    results["H-12"] = _gate_verdict(m, "H-12")

    # H-13: Set perpetual growth g above risk-free rate Rf -> must return '실패'
    m = copy.deepcopy(g_valid)
    rf_curr = _가정rf((m.get("WACC") or {}).get("영구기간"), 0.035)
    m["시점가정"]["212"] = {"비관": rf_curr + 0.01, "기준": rf_curr + 0.015, "낙관": rf_curr + 0.018}
    results["H-13"] = _gate_verdict(m, "H-13")

    # H-14: Invert Ke < Kd by setting beta_u = 0 and spread = 0.15
    m = copy.deepcopy(g_valid)
    for wk in (("예측기간", "영구기간") if ((m.get("구조") or {}).get("할인") or {}).get("영구WACC") == "예측과같음" else ("예측기간",)):
        if isinstance(m["WACC"].get(wk), dict):  # 두 기간이 같다고 선언한 회사는 둘 다 바꿔야 엔진이 받는다
            m["WACC"][wk]["베타u"] = 0.0
            m["WACC"][wk]["스프레드"] = 0.18
    results["H-14"] = _gate_verdict(m, "H-14")

    # H-15: Inject CPI double-counting on an active 매출액비율 cost line
    m = copy.deepcopy(g_valid)
    injected_15 = False
    for cl_item in m["구조"]["원가줄"]:
        if cl_item.get("산식") == "매출액비율" and cl_item.get("연동기준", "매출액") == "매출액":
            cl_item["가격지수"] = "소비자물가"
            injected_15 = True
            break
    if not injected_15:
        m["시점가정"]["521"] = 2.5
    results["H-15"] = _gate_verdict(m, "H-15")

    # H-16: Invert one interior cell of the 5x5 grid so 20-pair monotonicity check catches non-diagonal break
    fr_bad = copy.deepcopy(frontier_2d)
    if len(fr_bad.get("격자_5x5") or []) == 5:
        fr_bad["격자_5x5"][1][3]["pps"] = fr_bad["격자_5x5"][1][1]["pps"] - 10.0
    results["H-16"] = _gate_verdict(g_valid, "H-16", fr_mut=fr_bad)

    # H-17: Remove 3P block
    m = copy.deepcopy(g_valid)
    m["3P"] = {"시나리오": {}}
    results["H-17"] = _gate_verdict(m, "H-17")

    # H-18: Corrupt 208 tax-credit ceiling by mixing local surtax (e.g. 0.25 > national net limit) & BS plug
    m = copy.deepcopy(g_valid)
    m["원천"]["7"][p0] += 50000.0
    results["H-18"] = _gate_verdict(m, "H-18")

    still_passing = [k for k, v in results.items() if v == "통과"]
    if len(results) != 18 or still_passing:
        raise AssertionError(f"18대 게이트 전수 반증성 테스트 실패 (통과 잔존={still_passing}): {results}")
    if results["H-13"] != "실패":
        raise AssertionError(f"H-13(g > Rf)은 반드시 '실패'여야 하나 '{results['H-13']}'가 반환됨")
    return results


def verify_added_checks_are_falsifiable(g_valid: dict, ont: dict, hz: dict, shadow_5y: dict, frontier_2d: dict, dcf_engine_mod) -> dict[str, dict]:
    """당기법인세 누락, 서사와 다른 영구마진, 비현실 설비회전율, 시나리오별 시가 선언의 네 결함을 주입해 감지 여부를 낸다."""
    from 기간축 import 기간축
    from 엔진 import noa as _noa
    ax = 기간축(g_valid)
    f_ids = [ax.ID[i] for i in ax.예측]
    p0 = ax.ID[ax.실적[-1]]

    def _v(g_mut: dict, code: str) -> str:
        rep = evaluate_18_rationality_gates(g_mut, ont, hz, shadow_5y, frontier_2d, dcf_engine_mod)
        return next(x["판정"] for x in rep["게이트"] if x["코드"] == code)

    out: dict[str, dict] = {}
    m = copy.deepcopy(g_valid)
    m["원천"]["41"][p0] = _f(m["원천"]["41"].get(p0)) + 5000.0
    m["원천"]["56"][p0] = _f(m["원천"]["56"].get(p0)) - 5000.0
    out["당기법인세 정산 누락"] = {"게이트": "H-18", "전": _v(g_valid, "H-18"), "후": _v(m, "H-18")}

    m = copy.deepcopy(g_valid)
    m.setdefault("온톨로지_메타", {})["영구마진대역"] = {"기준": [0.90, 0.95]}
    out["서사와 다른 영구마진"] = {"게이트": "H-17", "전": _v(g_valid, "H-17"), "후": _v(m, "H-17")}

    if (g_valid["구조"].get("투자") or {}).get("성장규칙") == "매출자본비율":  # 증설 프로젝트로 투자를 세운 회사에는 이 비율이 없다
        m = copy.deepcopy(g_valid)
        m["가정"]["859"] = {sc: {c: 500.0 for c in f_ids} for sc in ("비관", "기준", "낙관")}
        out["비현실 설비회전율"] = {"게이트": "H-11", "전": _v(g_valid, "H-11"), "후": _v(m, "H-11")}

    m = copy.deepcopy(g_valid)
    m["구조"].setdefault("가치조정", {})["지분"] = [{"번호": 1, "이름": "반증시험", "원천": 20, "방식": "시가", "세효과": "이익만"}]
    for k_sg in [k for k in m["시점가정"] if str(k).isdigit() and 970 <= int(k) <= 999]:
        m["시점가정"].pop(k_sg)
    m["시점가정"].update({"970": 100.0, "971": {"비관": 80.0, "기준": 100.0, "낙관": 120.0}})
    gu = copy.deepcopy(m["구조"])
    gu["가치조정"].setdefault("이연법인세", "아니오")
    errs = _noa.구조확인(gu, m)
    out["공통 칸에 시나리오별 시가"] = {"게이트": "엔진 구조확인", "전": "통과", "후": "실패" if any("공통 한 칸" in e for e in errs) else "통과"}
    return out
