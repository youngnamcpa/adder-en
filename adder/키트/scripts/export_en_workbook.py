# -*- coding: utf-8 -*-
"""Convert an ADDER DCF workbook (.xlsx) into an American English workbook, then check the result.

The check (`self_check`) runs after every export and its verdict is the exit code (0 pass, 1 fail, 2 could not
recalculate):
  * Korean left in text or formula cells that the kit wrote (must be 0). Cells that carry the author's own
    Korean text from the assumptions file, unfilled template guidance, titles quoted from a Korean filing, or only kit
    file names, flags and setting keys are listed by address instead (in the result and in `notes`, which the close
    record keeps).
  * Korean in sheet names, defined names, font and cell style names, comments (text and author), data validation,
    document and custom properties (must be 0; hidden names in the bundle's `kept_names` are listed instead).
  * Hyperlinks, formulas and defined names that name a sheet the workbook does not have (must be 0).
  * Both workbooks recalculated (LibreOffice, or Excel on Windows): every number, boolean, error and blank must
    match, 15. Checks included.
Formula string constants and the text cells they read are translated together (`Translator`), so `LEFT(x,n)`
lengths, `LEFT(x,{n1,n2})={"a","b"}` arrays and `SEARCH("text",…)` keep working."""
from __future__ import annotations
import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLE_PATH = os.path.join(HERE, "en_workbook_bundle.json")
# English for the assumption templates' own guidance (a row left as the template wrote it). First-user test (MSFT):
# 42 cells of untouched template guidance, some naming Korean sources, failed the Korean-text check
TEMPLATE_GUIDANCE_PATH = os.path.join(HERE, "en_template_guidance.json")

KO_RE = re.compile(r"[가-힣「」『』]")
# Kit file names and command flags are Korean identifiers in both editions (`스크립트/회차실행.py --종가`): they are
# names a reader types, not prose. The self-check does not count them as Korean text.
# A kit setting key in backticks (`거친범위.비현금편입문턱`, a key of the kit's settings JSON) is the same kind of name.
IDENT_RE = re.compile(r"(?:[\w가-힣./-]*[가-힣][\w가-힣./-]*\.(?:py|json|md|txt|xlsx|csv)\b|스크립트/|--[가-힣][\w가-힣]*"
                      r"|`[\w가-힣]*[가-힣][\w가-힣]*(?:\.[\w가-힣]+)+`)")
# a Korean word left in a cell (the check counts it); KO_RE also matches the corner brackets
HANGUL_RE = re.compile(r"[가-힣ㄱ-ㆎ]")
# the kind of a counted cell, shown in the check list so that a reader knows where the Korean came from
KIND_TAG = {"author": " [text the author wrote in the assumptions file]",
            "template": " [assumption-template guidance left in place]",
            "quote": " [quoted from a Korean source]"}
ROMAN_RE = re.compile(r"^([IVXLCDM]+)\.\s+(.+)$")

VAR_CODE_MAP = {
    "매출채권비율": "receivables days",
    "매출채권회전일수": "receivables days",
    "재고자산비율": "inventory days",
    "재고자산회전일수": "inventory days",
    "재고회전일수_원가": "inventory days (COGS)",
    "매입채무비율": "payables days",
    "매입채무회전일수": "payables days",
    "기타순운전자본비율": "other NWC ratio",
    "상각률_기초순액": "depreciation rate (opening net PP&E)",
    "상각매출비율": "D&A to revenue",
    "매출원가율": "COGS ratio",
    "영업이익률_연차": "annual operating margin",
    "영업이익률": "operating margin",
    "매출성장률": "revenue growth",
    "연구개발비율": "R&D ratio",
    "판관비율": "SG&A ratio",
    "산업고용증가율": "industry employment growth",
    "산업임금증가율": "industry wage growth",
}

NODE_KEY_MAP = {
    "감가상각": "depreciation",
    "법인세": "income tax",
    "성장CAPEX": "growth CAPEX",
    "유지CAPEX": "maintenance CAPEX",
    "연구개발": "R&D",
    "인건비": "payroll",
    "운전자본": "working capital",
    "운전자본.매출채권": "working capital (receivables)",
    "운전자본.재고자산": "working capital (inventory)",
    "운전자본.매입채무": "working capital (payables)",
    "운전자본.기타": "working capital (other)",
    "운전자본.선수금": "working capital (deferred revenue)",
    "운전자본.미지급비용": "working capital (accrued expenses)",
}


def _tr_var_code(v: str) -> str:
    v = v.strip()
    if v in VAR_CODE_MAP:
        return VAR_CODE_MAP[v]
    m = re.match(r"^(유효세율|실효세율)_(\d+)(?:년|해)$", v)
    if m:
        return f"{m.group(2)}-yr effective tax rate"
    return v.replace("_연차", " (annual)")


def _repl_80_interval(m):
    rng = m.group(1).strip().replace("~", "to")
    k = m.group(2).strip()
    grp = "matched peers" if "비슷한" in m.group(3) else "full peer group"
    var_en = _tr_var_code(m.group(4))
    cal = "backtest-calibrated" if "백테스트" in m.group(5) else "uncalibrated"
    yr_lbl = "1-yr ahead" if k == "1" else f"{k}-yr ahead"
    return f"80% interval {rng} ({yr_lbl}, {grp}, {var_en}, {cal})"


def _repl_peer_pct(m):
    grp_raw, p1, t1, p2, t2 = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    if grp_raw == "전체":
        grp = "All firms"
    elif grp_raw.startswith("같은 규모"):
        inner = grp_raw[len("같은 규모"):].strip("()")
        inner = re.sub(r"([0-9,]+(?:\.[0-9]+)?)\s*억\s*달러", _eok_usd_repl, inner).replace("이상", "or above")
        grp = f"Same-size peers ({inner})"
    else:
        grp = grp_raw
    t1_en = " (lower tail)" if t1 == "아래 꼬리" else (" (upper tail)" if t1 == "위 꼬리" else "")
    t2_en = " (lower tail)" if t2 == "아래 꼬리" else (" (upper tail)" if t2 == "위 꼬리" else "")
    return f"{grp}: start {p1}{t1_en}, end {p2}{t2_en}"


# Sheet 17 N, wage line 504 (`동인진단.py` 범위출처): `범위 끝 = <item> · <item> ...` with optional ` / 대조: <items>`,
# ` / <left-out note>` and the reason that follows it. The rule above keeps its one-line English when the macro wage leads;
# this one covers every other mix (no macro wage series: floor inflation with actuarial, trend or same-scope items).
# A parenthetical that still holds Korean is left out rather than shown half translated.
_WAGE_ITEM_HEADS = [
    ("거시", "macro nominal wage growth"),
    ("하한 물가", "CPI inflation floor"),
    ("계리 가정 연결", "actuarial salary increase, consolidated"),
    ("계리 가정 별도", "actuarial salary increase, parent"),
    ("엔진자 1인당 급여 추세", "pay-per-employee trend"),
    ("1인당 급여 추세(급여 · 인원 범위 다름)", "pay-per-employee trend (payroll and headcount scopes differ)"),
    ("같은 범위 1인당 증가율 중앙값", "median same-scope pay-per-employee growth"),
]
_WAGE_PAREN_SUBS = [
    (re.compile(r"\s*(?:\u2014|,)\s*실질 임금 0, R-43"), "; real wage 0, R-43"),
    (re.compile(r"\s*(?:\u2014|,)\s*승급 포함 개인 경로:\s*1인당 평균의 위 끝"), "; includes promotions, the top end of the per-employee average"),
    (re.compile(r",\s*물가 아래라 대조만, R-43"), "; below inflation, cross-check only, R-43"),
    (re.compile(r"가정 (\d+) 기준 (\S+?)(?=[;,)]|$)"), r"assumption \1, \2 basis"),
    (re.compile(r"543 직원 현황"), "543 employee disclosure"),
    (re.compile(r"547 ÷ 본사 인원"), "547 ÷ parent headcount"),
    (re.compile(r"(\d+)해"), r"\1 yrs"),
    (re.compile(r"시장데이터 평균임금 상승률"), "market data average wage growth"),
    (re.compile(r"시장데이터 소비자물가"), "market data CPI"),
    (re.compile(r"~"), " to "),
    (re.compile(r" · "), "; "),
]
_WAGE_LEFT_OUT = {
    "같은 범위 1인당 증가율은 넣지 않았다(성과급이 섞였다)":
        "same-scope pay-per-employee growth left out (bonuses are mixed in)",
    "같은 범위 1인당 증가율은 넣지 않았다(±20% 를 넘는 해가 있다 · 셋 미만)":
        "same-scope pay-per-employee growth left out (a year moves more than ±20%, or fewer than three)",
}
_WAGE_REASON_EN = ("nominal wages, not held flat. The range is set from the model's own measures (this company's pay-per-employee "
                   "trend, macro nominal wages, floor inflation), with actuarial assumptions (including promotions, the top end of the "
                   "per-employee average) and parent-scope pay per employee kept as cross-checks. Year-to-year growth of "
                   "consolidated payroll ÷ parent headcount is not used, because scope differences and bonuses are mixed in. The "
                   "terminal column is g")


def _wage_paren_en(inner: str) -> str:
    for rx, rep in _WAGE_PAREN_SUBS:
        inner = rx.sub(rep, inner)
    inner = inner.strip()
    return "" if (not inner or KO_RE.search(inner)) else f" ({inner})"


def _wage_items(s: str, i: int):
    """Read `<head> <value>(<paren>)` items joined by ` · ` from s[i:]. Returns (English items, end index) or None."""
    out = []
    while True:
        head = next(((ko, en) for ko, en in sorted(_WAGE_ITEM_HEADS, key=lambda x: -len(x[0])) if s.startswith(ko, i)), None)
        if head is None:
            return None
        m = re.compile(r"\s*([+-]?[\d.]+%)").match(s, i + len(head[0]))
        if not m:
            return None
        j = m.end()
        paren = ""
        if j < len(s) and s[j] == "(":
            depth, k = 0, j
            while k < len(s):
                depth += {"(": 1, ")": -1}.get(s[k], 0)
                if depth == 0:
                    break
                k += 1
            if depth:
                return None
            paren = _wage_paren_en(s[j + 1:k])
            j = k + 1
        out.append(f"{head[1]} {m.group(1)}{paren}")
        if s.startswith(" · ", j):
            i = j + 3
            continue
        return out, j


def _tr_wage_range(s: str):
    if not s.startswith("범위 끝 = "):
        return None
    got = _wage_items(s, len("범위 끝 = "))
    if got is None:
        return None
    items, j = got
    parts = ["Nominal wage growth bounds: " + "; ".join(items)]
    if s.startswith(" / 대조: ", j):
        cross = _wage_items(s, j + len(" / 대조: "))
        if cross is None:
            return None
        parts.append("cross-checks: " + "; ".join(cross[0]))
        j = cross[1]
    rest = s[j:]
    if rest.startswith(" / "):
        note = next((ko for ko in _WAGE_LEFT_OUT if rest.startswith(ko, 3)), None)
        if note is None:
            return None
        parts.append(_WAGE_LEFT_OUT[note])
        rest = rest[3 + len(note):]
    rest = rest.lstrip(" ,.\u2014")
    if rest:
        if not rest.startswith("명목 임금"):
            return None
        parts.append(_WAGE_REASON_EN[:1].upper() + _WAGE_REASON_EN[1:])
    out = ". ".join(parts)
    return None if KO_RE.search(out) else out


# Structured regex translators for auto-generated strings across Sheets 1, 13, 14, 16, 17
STRUCTURED_REGEXES = [
    # Sheet 1 & Sheet 14 terminal growth / WACC / Monte Carlo / sensitivity strings
    (re.compile(r"^예측\s*([\d.]+%)\s*[·;]\s*영구\s*([\d.]+%)$"), r"Forecast \1, terminal \2"),
    (re.compile(r"^무위험이자율\s*([\d.]+%)보다 낮음$"), r"Below risk-free rate (\1)"),
    (re.compile(r"^영구성장률 상한\(무위험이자율\s*([\d.]+%)\)\s*초과\s*[—:-]\s*지금 현금흐름이 정상 상태가 아니다$"),
     r"Exceeds terminal growth cap (Rf \1): current cash flow is not steady-state"),
    (re.compile(r"^(.+?)\s*[·;]\s*결합 몫\s*([\d.]+%)$"),
     lambda m: f"{_TR(m.group(1).replace('영구기간 ROIC(2)', 'Terminal ROIC (RONIC)').replace('영구기간 ROIC', 'Terminal ROIC').strip())}; joint share {m.group(2)}"),
    (re.compile(r"^(\d+)판\(실패\s*(\d+)\)\s*[·;]\s*주효과 R²\s*([\d.]+%)\s*[·;]\s*상호작용\s*[·;]\s*비선형 몫\s*([\d.]+%)$"),
     r"\1 runs (\2 failed); main-effect R² \3; interaction & nonlinear share \4"),
    (re.compile(r"^기준 주당가치\s*(-?[\d,.]+)\s*[—:-]\s*판 가운데\s*(\d+%)\s*자리\s*[·;]\s*종가\s*(-?[\d,.]+)\s*[—:-]\s*(\d+%)\s*자리$"),
     r"Base value/sh \1 (\2 of runs); close \3 (\4)"),
    (re.compile(r"^기준 주당가치\s*(-?[\d,.]+)\s*[—:-]\s*판 가운데\s*(\d+%)\s*자리\s*[·;]\s*종가 없음$"),
     r"Base value/sh \1 (\2 of runs); no close"),
    (re.compile(r"^근거 범위\s*[—:-]\s*자본비용 대안 사양\s*(\d+)개\(([^)]+)\)$"),
     r"Evidence range: \1 alternative WACC specs (\2)"),
    (re.compile(r"^근거 범위\s*[—:-]\s*영구성장률\s*([^(]+)\(g 기본값\s*([\d.]+%)\s*±\s*([\d.]+)%p.*?\)$"),
     r"Evidence range: terminal g \1 (default \2 +/- \3 pp; capped below WACC & Rf)"),
    (re.compile(r"^통계 제안\s*[—:-]\s*계수사전\(\[계산\s*[—:-]\s*패널 산업 사전\s*(SIC\s*\d+)\((\d+)곳\)\s*[·;]\s*Vasicek w\s*([\d.]+).*?\]?\)$"),
     r"Statistical prior: industry panel \1 (\2 firms); Vasicek w \3"),
    (re.compile(r"^통계 제안\s*[—:-]\s*수축\(\[계산\s*[—:-]\s*경험적 베이즈 수축\(동종\s*(\S+)\s*(\d+)곳\s*[·;]\s*수축률\s*([\d.]+)\)\]\)(?:\s*[·;]\s*국면\(.*\))?$"),
     lambda m: f"Statistical prior: empirical Bayes shrinkage (peer {_tr_var_code(m.group(1))}, {m.group(2)} firms, shrinkage {m.group(3)})"),
    (re.compile(r"^민감도 표의 폭\s*([^\(]+)\(근거 범위 아님\s*[·;]\s*지렛대라 넣었다\)$"),
     r"Sensitivity grid width \1 (reference width; included as high-leverage driver)"),
    (re.compile(r"^엔진 자 실적\((.+)\)\s*([A-Za-z0-9~]+)\((\d+)해\)$"),
     lambda m: f"Reported series ({_tr_engine_basis(m.group(1))}) {m.group(2)} ({m.group(3)} yrs)"),
    (re.compile(r"^전사 매출 실적\s*[—:-]\s*(\d+~\d+)\s*연 증가율\s*(\d+)개.*$"),
     r"Consolidated reported revenue: \2 annual growth obs. (\1, excl. structural-break years)"),
    (re.compile(r"^외부 제약 경로\s*[—:-]\s*미국 법인세\s*[—:-]\s*(.+)$"),
     r"External statutory constraint (US corporate tax): OBBBA / CAMT & Pillar Two safe-harbor path"),
    (re.compile(r"^외부 제약 경로\s*[—:-]\s*미국 수입 관세\(([^)]+)\).*$"),
     r"External statutory constraint (US import tariffs — Sections 232/301)"),
    (re.compile(r"^선언 손잡이 범위\((.+)\)$"),
     r"Declared driver range (\1)"),

    # Sheet 17 R5 summary
    (re.compile(r"동인지도 노드\s*(\d+)"), r"Driver map \1 nodes"),
    (re.compile(r"변수카드\s*(\d+)장\(([^)]+)\)"), r"variable cards \1 (\2)"),
    (re.compile(r"결합민감도\s*(\d+)판\(([^)]+)\)"), r"joint sensitivity \1 runs (\2)"),
    (re.compile(r"(동인지도|변수카드|결합민감도)\s*없음\(([^)]+)\)"),
     lambda m: f"{ {'동인지도':'Driver map','변수카드':'variable cards','결합민감도':'joint sensitivity'}[m.group(1)] } missing ({m.group(2)})"),

    # Sheet 17 Col C node labels
    (re.compile(r"^매출구분(\d+)\s*P\s*[·;]\s*(.+?)\s*[—:-]\s*판매단가.*$"),
     r"Segment \1 P (\2): unit price / ARPU / take rate"),
    (re.compile(r"^매출구분(\d+)\s*Q\s*[·;]\s*(.+?)\s*[—:-]\s*물량.*$"),
     r"Segment \1 Q (\2): volume / capacity / unit economics"),
    (re.compile(r"^매출구분(\d+)\s*[·;]\s*(.+)$"),
     r"Segment \1: \2"),

    # Sheet 17 Col O & Q statistical interval, peer percentile & shrinkage labels
    (re.compile(r"^((?:A-\d+\s+)?)80% 구간\s*[—:-]\s*정의가 다름\(([^)]+)\)$"),
     lambda m: f"{m.group(1)}80% interval: definition differs ({_tr_var_code(m.group(2))})"),
    (re.compile(r"80% 구간\s*([^\(]+)\((\d+)(?:년|해|\s*yrs)\s*뒤\s*[·;]\s*(비슷한 자리|같은 집단 전체)\s*[·;]\s*([^·;\)]+)\s*[·;]\s*(백테스트 보정|보정 없음)\)"),
     _repl_80_interval),
    (re.compile(r"(SIC\s*\d+|전체|같은 규모\([^)]+\))\s*첫\s*(\d+%)(?:\((아래 꼬리|위 꼬리)\))?\s*[·;]\s*끝\s*(\d+%)(?:\((아래 꼬리|위 꼬리)\))?"),
     _repl_peer_pct),
    (re.compile(r"^계수사전\s+(.+)$"), r"Prior \1"),
    (re.compile(r"^수축\s+(.+)$"), r"Shrinkage \1"),

    # Sheet 17 Col J (`동인지도짓기.py` + `동인진단.py` auto-generated diagnostic basis strings)
    (re.compile(r"^\[판단\]\s*동인진단에\s*원가줄(\d+)\s*항목이 없다.*$"),
     r"[Judgment] No driver-test item for cost line \1; selection carried over from model structure"),
    (re.compile(r"^\[판단\]\s*동인진단\s*(\S+)\s*[—:-]\s*확인 불가.*선택은 가정 구조를 옮겼다$"),
     lambda m: f"[Judgment] Driver test ({NODE_KEY_MAP.get(m.group(1), m.group(1))}): unverifiable; selection carried over from model structure"),
    (re.compile(r"^\[도구\]\s*동인진단\s*(\S+)\s*[—:-]\s*해당 없음$"),
     lambda m: f"[Tool] Driver test ({NODE_KEY_MAP.get(m.group(1), m.group(1))}): N/A"),
    (re.compile(r"^\[도구\]\s*동인진단\s*원가줄(\d+)\s*[—:-]\s*(.+)$", re.S),
     lambda m: _tr_cost_diag(m.group(1), m.group(2))),
    (re.compile(r"^\[도구\]\s*동인진단\s*연구개발\s*[—:-]\s*기능별 R&D.*원가 줄\s*(\d+).*$", re.S),
     r"[Tool] Driver test (R&D): functional R&D modeled as cost line \1 (default inflation-indexed + level adjustment)"),
    (re.compile(r"^\[도구\]\s*동인진단\s*인건비\s*[—:-]\s*산정방식\s*=\s*미분리.*$", re.S),
     r"[Tool] Driver test (payroll): method = combined (functional presentation includes payroll & SBC; functional cost lines indexed to workforce)"),
    (re.compile(r"^\[도구\]\s*동인진단\s*인건비\s*[—:-]\s*산정방식\s*=\s*인원.*$", re.S),
     r"[Tool] Driver test (payroll): method = headcount x pay per employee (headcount path = growth rate)"),
    (re.compile(r"^\[도구\]\s*동인진단\s*유지CAPEX\s*[—:-]\s*(.+)$", re.S),
     lambda m: "[Tool] Driver test (maintenance CAPEX): " + (
         "asset-light profile; maintenance CAPEX linked to revenue" if "자산 경량" in m.group(1)
         else "measured from cash PP&E additions vs. D&A / opening net PP&E")),
    (re.compile(r"^\[도구\]\s*동인진단\s*성장CAPEX\s*[—:-]\s*(.+)$", re.S),
     lambda m: "[Tool] Driver test (growth CAPEX): " + (
         "explicit CAPEX projects modeled (F); residual segments use sales-to-capital if applicable" if "가정에 프로젝트" in m.group(1)
         else "asset-light; revenue-linked maintenance CAPEX covers reinvestment" if ("자산 경량 —" in m.group(1))
         else "sales-to-capital rule (Δrevenue ÷ A-859) paired with D&A-linked maintenance CAPEX")),
    (re.compile(r"^\[도구\]\s*동인진단\s*감가상각\s*[—:-]\s*(.+)$", re.S),
     lambda m: "[Tool] Driver test (depreciation): " + (
         "PP&E depreciation ÷ opening net PP&E; additions >30% of opening net PP&E (vintage noted, rate method used)" if "넘는다" in m.group(1)
         else "observed PP&E depreciation rate applied to opening net PP&E")),
    (re.compile(r"^\[도구\]\s*동인진단\s*(운전자본\.\S+)\s*[—:-]\s*(.+)$", re.S),
     lambda m: f"[Tool] Driver test ({NODE_KEY_MAP.get(m.group(1), m.group(1))}): selected from historical reported turnover/ratio range"),
    (re.compile(r"^\[도구\]\s*동인진단\s*법인세\s*[—:-]\s*(.+)$", re.S),
     lambda m: "[Tool] Driver test (income tax): " + (
         "SEC companyfacts tax-credit & effective-tax-rate series extracted" if "공제 자료 있음" in m.group(1)
         else "no XBRL tax-credit tags in companyfacts (verify in 10-K rate reconciliation); effective tax rate series extracted")),
    (re.compile(r"^\[도구\]\s*합류 매출구분판정\s*[—:-]\s*(.+)$", re.S),
     lambda m: _tr_seg_verdict(m.group(1))),

    # Sheet 17 Col N (`동인진단.py` range-source templates)
    (re.compile(r"^(FY\S+)\s*이연법인세자산\s*([\d,.]+)\s*÷\s*납부 평균\s*([\d,.]+)\s*=\s*([\d.]+)(?:년|해)\(±(\d+%)\).*$", re.S),
     r"\1 deferred tax assets \2 ÷ avg. cash tax paid \3 = \4 yrs (±\5): DTA depletion pace for tax convergence"),
    (re.compile(r"^(FY\S+)\s*이월결손금\s*([\d,.]+)\s*[—:-]\s*결손금 금액 행과 세율 수렴 근사 가운데 하나만.*$", re.S),
     r"\1 NOL carryforward \2: model via either explicit NOL row or tax-rate convergence (no double counting)"),
    (re.compile(r"^(?:(\d+)(?:년|해) 구간|순환 회사\s*[—:-]\s*정점 구간의 마지막 회계연도끼리)\s*Δ매출\s*÷\s*Δ유형자산.*$", re.S),
     r"Historical multi-year Δrevenue ÷ Δnet PP&E (sales-to-capital reinvestment benchmark; paired with D&A-linked maintenance CAPEX)"),
    (re.compile(r"^(?:유형 몫 상각|가정 원천|\d[\d,.]*\(감가상각).*?÷\s*기초.*—\s*(FY.+?)\s*—\s*156\s*은 관측 상각률을 넣는다.*$"),
     r"Observed PP&E depreciation ÷ opening net PP&E (\1); A-156 uses observed depreciation rate"),
    (re.compile(r"^계수 시계열의\s*(국면별\s*[·;]\s*)?최저\s*[·;]\s*최고\(([^)]+)\).*$"),
     lambda m: f"Historical coefficient min–max{' by regime' if m.group(1) else ''} ({m.group(2)}): scenarios selected within historical range"),
    (re.compile(r"^구조 선택\(값 아님\)\s*[—:-]\s*기능별 총액.*$"),
     r"Structural choice (not a numeric cell): functional cost totals already include payroll & SBC; separate headcount modeling requires re-baselining cost lines"),
    (re.compile(r"^구조 선택\(값 아님\)\s*[—:-]\s*(.+?)\s*을\(를\)\s*합류에서 매출 구분 판매량으로 세우면.*$"),
     r"Structural choice: if operational volume metric is modeled on a revenue segment, cost lines link directly to that metric"),
    (re.compile(r"^구조값\s*[—:-]\s*(FY\S+)\s*총액\s*([\d,.]+)\s*−\s*상각 몫\s*([\d,.]+).*$"),
     r"Structural base (\1): functional total \2 less allocated D&A share \3 (D&A modeled separately via A-168/172)"),
    (re.compile(r"^금액의 로그 추세 잔차\s*[—:-]\s*해마다.*?\((FY[^)]+)\).*$"),
     lambda m: f"Detrended log-level residual min–max ({m.group(1).replace('추세 연', 'annual trend')}): normalizes base-year level while inflation/unit-cost index carries trend"),
    (re.compile(r"^매출 탄력성\s*([^\s]+)\s*신뢰구간.*$"),
     r"Revenue elasticity \1 confidence interval (fixed vs. variable split judgment)"),
    (re.compile(r"^성격 사전\s*±\s*([^\(]+)\(자료 부족\).*$"),
     r"Cost-behavior prior ±\1 (limited sample; fixed vs. variable split judgment)"),
    (re.compile(r"^무형 취득\s*÷\s*매출 강건 중심\s*([^\(]+)\(([^)]+)\).*$"),
     r"Intangible additions ÷ revenue robust center \1 (\2); modeled separately via A-852"),
    (re.compile(r"^물가\s*([^~]+)~\s*그 줄 계수의 로그 추세 연율.*$"),
     r"Inflation floor to historical log-trend rate: own level index used when cost trend exceeds CPI"),
    (re.compile(r"^범위 끝\s*=\s*거시\s*([\d.%+-]+).*?하한 물가\s*([\d.%+-]+).*$"),
     r"Nominal wage growth bounds: BLS macro wage growth (\1) and CPI inflation floor (\2)"),
    (re.compile(r"^범위 끝\s*=\s*(?!거시).+$", re.S),
     lambda m: _tr_wage_range(m.group(0)) or m.group(0)),
    (re.compile(r"^실적\s*(\S+)\s*국면별\s*[·;]\s*전체\(([^)]+)\)\s*[—:-]\s*사이클 회사.*$"),
     lambda m: f"Reported {_tr_var_code(m.group(1))} by cycle regime & overall ({m.group(2).replace('해', ' yrs').replace(' · ', ', ')}): cyclical company; scenarios vary by regime"),
    (re.compile(r"^실적\s*(\S+)\s*몇 개년\(([^)]+)\)\s*[—:-]\s*사이클이 아니다.*$"),
     lambda m: f"Multi-year reported {_tr_var_code(m.group(1))} ({m.group(2).replace('해', ' yrs').replace(' · ', ', ')}): non-cyclical; scenarios anchored to multi-year range"),
    (re.compile(r"^실효세율 최근\s*(\d+)해.*$"),
     r"Recent \1-yr effective tax rate converging toward statutory marginal rate in terminal period"),
    (re.compile(r"^(?:여러 해의|증설이 작은 해의|증설이 작은 해가 둘 미만\s*[\u2014:,-])\s*현금 유형 CAPEX\s*÷\s*매출.*$"),
     lambda m: ("Historical cash PP&E CAPEX ÷ revenue benchmark (asset-light revenue-linked maintenance CAPEX; intangibles "
                + (f"separately through {n.group(1)})" if (n := re.search(r"무형 취득은 (\d+) 으로 따로", m.group(0)))
                   else "separate via A-852)"))),
    (re.compile(r"^확인 불가\s*[—:-]\s*(?:최근 해\()?(FY\S+?)\)?\s*에 상각.*$"),
     r"Not verifiable: no depreciation in \1 to strip from functional cost totals (avoid double-counting D&A)"),
    (re.compile(r"^확인 불가\s*[—:-]\s*(?:\d+(?:년|해) 구간 하나뿐|유형자산 순장부가 늘고 매출도 는).*$", re.S),
     r"Not verifiable: insufficient positive Δrevenue / ΔPP&E intervals; benchmark against Damodaran Sales-to-Capital"),
    (re.compile(r"^확인 불가\s*[—:-]\s*계수\s*(\d+)해.*$"),
     r"Not verifiable: only \1 yr(s) of observations (fewer than 4); base-year amount kept at 1.0x and indexed to inflation"),
    (re.compile(r"^확인 불가\s*[—:-]\s*근거가 하나뿐이거나 없어 범위를 내지 않는다.*$"),
     r"Not verifiable: single/insufficient wage series; anchor nominal wage growth to company pay trend, macro wages, and CPI floor"),
    (re.compile(r"^확인 불가\s*[—:-]\s*기능별 상각 배분 각주 없음.*?\((FY\S+)\s*\S+\s*몫\s*([\d.]+%)\).*$"),
     r"Not verifiable: no functional D&A allocation footnote; D&A stripped pro rata to functional cost (\1 share \2)"),
    (re.compile(r"^확인 불가\s*[—:-]\s*직원 수\s*(\d+)해.*$"),
     r"Not verifiable: only \1 yr(s) of headcount disclosures; range derived from historical median revenue growth x headcount elasticity [0, 1]"),
]


# 거친바퀴.py 엔진자실적: what the reported series of an assumption line measures (the measure the engine reads)
ENGINE_BASIS_EN = {
    "원가 줄 금액 ÷ 매출액": "cost line ÷ revenue",
    "9번 회전일수": "sheet 9 turnover days",
    "기타 순운전자본 ÷ 매출액": "other NWC ÷ revenue",
    "(579 - 78) ÷ (기초 유형 + 사용권 순장부 + 취득 · 대체의 절반)":
        "(579 - 78) ÷ (opening PP&E and right-of-use net book value + half of additions and transfers)",
    "유형 상각 ÷ (기초 순장부 + 취득 · 대체의 절반)": "PP&E depreciation ÷ (opening net book value + half of additions and transfers)",
    "7번 급여 대비": "vs salaries on sheet 7",
    "7번 인건비 ÷ 매출액": "sheet 7 personnel cost ÷ revenue",
    "7번 성과급 지급률": "sheet 7 bonus payout rate",
    "7번 기능별 배분율": "sheet 7 functional allocation rate",
    "7번 1인당 급여 상승률": "sheet 7 pay rise per head",
}


def _tr_engine_basis(s: str) -> str:
    s = s.strip()
    if s in ENGINE_BASIS_EN:
        return ENGINE_BASIS_EN[s]
    m = re.fullmatch(r"\(원가 줄 금액 \+ 재고 변동 몫\) ÷ 매출액\. 구조\.원가\.재고변동반영 = 예 · 701 = (\S+) 라 예측의 이 줄은 "
                     r"재고 변동의 (\d+)% 를 품는다\. 매입액 ÷ 매출액이 아니다", s)
    if m:
        return (f"(cost line + inventory change share) ÷ revenue. With 구조.원가.재고변동반영 = 예 and 701 = {m.group(1)}, the "
                f"forecast of this line carries {m.group(2)}% of the inventory change. Not purchases ÷ revenue")
    return s.replace("기타 순운전자본", "other NWC").replace("원가 줄 금액", "cost line").replace("매출액", "revenue")


GRADE_EN = {"추정": "estimated", "유추": "inferred", "실측": "measured", "명문": "explicit"}
NWC_EXTRA = {"재고회전기준": "inventory turnover basis:", "매입채무회전기준": "payables turnover basis:",
             "기타 사용": "other: used", "기타 미사용": "other: not used"}


def _tr_extra(x: str) -> str:
    x = x.strip()
    for ko, en in NWC_EXTRA.items():
        if x.startswith(ko):
            rest = x[len(ko):].strip()
            return (en + (" " + _TR(rest) if rest else "")).strip()
    return _TR(x)


def _table_exact(x: str):
    """The kit tables' own English for `x` as a whole (values, units, cells, kit labels), or None."""
    B = _CURRENT_B or {}
    for key in ("values", "units", "cells", "kit_labels"):
        hit = (B.get(key) or {}).get(x)
        if hit is not None:
            return hit
    return None


def _TR(x: str) -> str:
    """translate_text with the bundle, for regex callbacks (set by convert_workbook)."""
    return translate_text(x, _CURRENT_B) if _CURRENT_B else x


_CURRENT_B: dict = {}

# 잔여기간.py `--경로` choices named in the remaining-period note
REMAINING_PATH_EN = {"전년동기": "prior-year same-period path", "누계연장": "year-to-date extension path",
                     "금액": "amount path", "연간": "annual path"}


def _repl_remaining_note(m):
    cols = ", ".join(x.strip() for x in re.split(r"\s*[·,]\s*", m.group(1)))
    path = m.group(2).strip()
    return (f"the remaining-period column ({cols}) holds the fiscal-year growth rate converted with `관측.잔여기간` "
            f"({REMAINING_PATH_EN.get(path) or _TR(path)}" + (f", segment {m.group(3)}" if m.group(3) else "") + "; 잔여기간.py)")


def _repl_remaining_note_fixed(m):
    cols = ", ".join(x.strip() for x in re.split(r"\s*[·,]\s*", m.group(1)))
    path = m.group(2).strip()
    return (f"the remaining-period column ({cols}) holds the fiscal-year growth rate converted with `관측.잔여기간` "
            f"({REMAINING_PATH_EN.get(path) or _TR(path)}" + (f", segment {m.group(3)}" if m.group(3) else "") + ")")

STRUCTURED_REGEXES += [
    # Sheet 14
    (re.compile(r"^가감 %p:\s*(.+)$"), r"Shift (pp): \1"),
    (re.compile(r"^비관\s+(\S+)\s*~\s*낙관\s+(\S+?)\((A-\d+)\)$"), r"Bear \1 to Bull \2 (\3)"),
    (re.compile(r"^판단 칸\((.+?)\s*[·;]\s*근거\s*(추정|유추|실측|명문)\)$"),
     lambda m: f"Judgment cell ({NODE_KEY_MAP.get(m.group(1), _TR(m.group(1)))}; evidence {GRADE_EN[m.group(2)]})"),
    (re.compile(r"^(.+?)\(뒤의 시나리오 손잡이\((.+)\)가 이 손잡이가 민 줄\s*(\d+)\s*을 보간 값으로 덮어쓴다\(분포를 움직이지 않는다\)\.\s*결합에서 뺐다,\s*홀로\s*([\d.]+%)\)$"),
     lambda m: (f"{_TR(m.group(1))} (a later scenario driver ({_TR(m.group(2))}) overwrites line {m.group(3)} that this "
                f"driver moves with interpolated values, so the distribution does not move; left out of the joint run, alone {m.group(4)})")),
    # sec_원천.py A2 tag notes (`_raw/원천_조립.json` 태그) that travel into 원천근거 when the author moves the assembled
    # values onto sheet 13. Inside a longer note, so these patterns are not anchored
    (re.compile(r"([+\u2212-])\s*([A-Za-z][\w:]*(?:\s*\u2212\s*\d+행)*)\(소계 대조\)"),
     lambda m: "%s %s (subtotal tie-out)" % (m.group(1), re.sub(r"\s*\u2212\s*(\d+)행", " \u2212 line \\1", m.group(2)))),
    (re.compile(r"계산: CommonStockSharesIssued - CommonStockSharesOutstanding\(같은 날\)"),
     "computed: CommonStockSharesIssued - CommonStockSharesOutstanding (same date)"),
    (re.compile(r"계산: 매출 \u2212 매출원가 \u2212 판관비"), "computed: revenue \u2212 cost of revenue \u2212 SG&A"),
    (re.compile(r"계산: 매출 \u2212 총비용\(CostsAndExpenses\) \+ 이자\(폴백 2단\)"),
     "computed: revenue \u2212 total costs (CostsAndExpenses) + interest (fallback step 2)"),
    (re.compile(r"계산: 자산총계 \u2212 자본총계\(비지배 포함\)"),
     "computed: total assets \u2212 total equity (incl. non-controlling interests)"),
    (re.compile(r"계산: 주식 클래스별 기말 유통주식수의 합\(받아 둔 XBRL 인스턴스의 CommonStockSharesOutstanding · 주식 클래스 축 · "
                r"재무상태표 반올림 단위 그대로\)"),
     "computed: sum of period-end shares outstanding by share class (CommonStockSharesOutstanding in the downloaded XBRL "
     "instance, share class axis, balance sheet rounding kept)"),
    (re.compile(r"계산: dei:EntityCommonStockSharesOutstanding\(표지 기재\)"),
     "computed: dei:EntityCommonStockSharesOutstanding (cover page)"),
    (re.compile(r"계산: \*\*가중평균 기본\*\* 주식수\(기본이 없는 열만 희석\)\. 클래스별로 갈려 기말 유통주식수를 못 잡았습니다\. "
                r"기말 수와 다르니 표지에서 확인하십시오\. 기본과 희석은 더하지 않았습니다"),
     "computed: **weighted average basic** shares (diluted only in columns without basic). Shares are split by class, so "
     "period-end shares outstanding could not be read. They differ from the period-end count, so check the cover page. "
     "Basic and diluted were not added together"),
    (re.compile(r"계산: 67 이자수익 \u2212 이자 순액\(([^()]*), 수익이 양수인 순액\)"),
     lambda m: f"computed: line 67 interest income \u2212 net interest ({m.group(1).replace(' · ', ', ')}, net with income positive)"),
    # 리스판정.py --고치기: the finance lease amounts moved between paired lines, added to the first evidence cell
    # The column token is the assumptions column name (FY2024A, 9M26A, 1H26A, FY2027E, 4Q27E) or a sheet letter
    (re.compile(r"\[계산\] 리스판정 --고치기: 금융리스 몫 (빼고|더함) ((?:[A-Za-z0-9]+ [+-][\d.e+-]+)(?: · [A-Za-z0-9]+ [+-][\d.e+-]+)*)"
                r"\(원천 조립 리스구분 · (\d+) 행과 맞바꿈\)"),
     lambda m: (f"[Calculated] 리스판정.py --고치기: finance lease amount {'taken out' if m.group(1) == '빼고' else 'added'} "
                f"({m.group(2).replace(' · ', ', ')}; lease split in the source assembly, swapped with line {m.group(3)})")),
    # 잔여기간.py `_근거덧`: the note added to the third evidence cell of a growth rate line when the remaining-period column
    # holds the converted fiscal-year rate. The column names, the path and the segment number vary; the separator before
    # `잔여기간.py` is an em-dash in the assumptions file and `, ` or `: ` once the kit has dropped the dash
    (re.compile(r"잔여 기간 열\(([A-Za-z0-9]+(?:\s*[·,]\s*[A-Za-z0-9]+)*)\)은 관측\.잔여기간\(([^(),:\u2014]+?)(?:,\s*구분 (\d+))?"
                r"(?:\s*\u2014\s*|,\s*|:\s*|\s+-\s+)잔여기간\.py\)으로 환산한 회계연도 전년 대비 율"),
     lambda m: _repl_remaining_note(m)),
    # the fixed form the kit writes now: `(경로 <path>[, 구분 <n>])`, no dash and no tool name. The old form
    # above stays so that assumptions files written by an older kit still read
    (re.compile(r"잔여 기간 열\(([A-Za-z0-9]+(?:\s*[·,]\s*[A-Za-z0-9]+)*)\)은 관측\.잔여기간\(경로 ([^(),:\u2014]+?)(?:,\s*구분 (\d+))?\)"
                r"으로 환산한 회계연도 전년 대비 율"),
     lambda m: _repl_remaining_note_fixed(m)),
    # 잔여기간.원래근거머리: the first evidence cell when 잔여기간.py --적기 starts the evidence of a growth rate line
    (re.compile(r"^\[판단\] 잔여 기간 열(?:\s*\u2014\s*|:\s*|\s+-\s+)관측\.잔여기간$"),
     "[Judgment] Remaining-period column: `관측.잔여기간`"),
    # 잔여기간.py: the source of the prior-year same-period amount (`관측.잔여기간.출처`). A US A2 is now named
    # in SEC terms; the Korean half-year report field stays for Korean filers
    (re.compile(r"A2 (\S+) 전년동기\.원천\.62\((10-Q 전년 같은 기간 누계 · SEC XBRL companyfacts|반기보고서 frmtrm_add_amount)\) "
                r"÷ 환산배율 (\S+)"),
     lambda m: (f"A2 {m.group(1)} prior-year same period line 62 ("
                + ("10-Q prior-year year-to-date, SEC XBRL companyfacts" if m.group(2).startswith("10-Q")
                   else "half-year report frmtrm_add_amount") + f") / conversion factor {m.group(3)}")),
    (re.compile(r"10-Q 전년 같은 기간 누계 · SEC XBRL companyfacts"), "10-Q prior-year year-to-date, SEC XBRL companyfacts"),
    (re.compile(r"보정: OperatingExpenses\(잔여와 일치\)"), "adjusted: OperatingExpenses (matches the residual)"),
    (re.compile(r"보정: 합산 ([^()]+?)\(잔여와 일치\)"), r"adjusted: sum \1 (matches the residual)"),
    # an R&D tag inside SG&A taken out of the line 65 sum, `- <tag>(SG&A 안)`
    (re.compile(r"보정: 합산 ((?:[^()]|\(SG&A 안\))+?)\(잔여와 일치\)"),
     lambda m: "adjusted: sum %s (matches the residual)" % m.group(1).replace("(SG&A 안)", " (inside SG&A)")),
    # Sheet 17 column F (동인지도짓기.py): `<assumption path> · A-n(<line label>)`. The label is a kit label (`기타 매출액
    # 증가율`, the 기본형 template's segment 6) or `<segment name> <kit suffix>`, so it goes through the tables whole
    (re.compile(r"^(구조\.[^\s·(]+)\s*·\s*(A-\d+)\((.+)\)$"),
     lambda m: (lambda en: m.group(0) if en is None else f"{_TR(m.group(1))}; {m.group(2)}({en})")(_table_exact(m.group(3)))),
    # Sheet 17 judgment / tool basis strings
    (re.compile(r"^\[판단\]\s*매출구분판정에 이 구분의 대응(?:\([^)]*\))?이 없다,\s*가정 구조를 옮겼다(?:\(.*\))?$"),
     r"[Judgment] The segment revenue verdict has no entry for this segment; model structure carried over"),
    (re.compile(r"^\[도구\]\s*가정 구조,\s*영구가치 규칙\s*[·;]\s*안정성장 넷\(([^)]*)\)이 값을 본다$"),
     r"[Tool] Model structure: terminal value rule; four stable-growth checks (\1) read the value"),
    (re.compile(r"^확인 불가,\s*종업원급여 총액 미공시,.*$"),
     r"Not verifiable: total employee compensation not disclosed; look for evidence in the 10-K Human Capital section, the proxy (DEF 14A) CEO pay ratio median employee pay, and peer pay levels"),
    (re.compile(r"^(?:유형 몫 상각|가정 원천|\d[\d,.]*\(감가상각).*?÷\s*\(?기초.*?[.—,]\s*(FY\S+\s+[\d.]+%)\s*[,—]\s*156\s*은 관측 상각률을 넣는다.*$"),
     r"Observed PP&E depreciation ÷ opening net PP&E (\1); A-156 uses observed depreciation rate"),
    (re.compile(r"^실적 범위\s*(A-\d+)((?:\s*[·;]\s*.+)*)$"),
     lambda m: "Reported range " + m.group(1) + "".join("; " + _tr_extra(x) for x in re.split(r"\s*[·;]\s*", m.group(2)) if x.strip())),
    (re.compile(r"^(A-\d+)\s*안\((.+)\)$"), lambda m: f"Within {m.group(1)} ({_tr_extra(m.group(2))})"),
    # 동인지도짓기.py: the working capital turnover choice when the assumptions file names one basis only
    # `기타 사용` alone when the assumptions file names only the other-NWC choice
    (re.compile(r"^(?:(?:재고회전기준|매입채무회전기준) \S.*|기타 미?사용(?:\s*·\s*\S.*)?)$"),
     lambda m: (lambda t: t[:1].upper() + t[1:])("; ".join(_tr_extra(x) for x in re.split(r"\s*·\s*", m.group(0)) if x.strip()))),
    # Sheet 13 notes that kit tools write into the assumptions file (공시채움.py, 사이자본거래.py, 회차실행.py)
    (re.compile(r"^\[공시\]\s*(.+?):\s*\(F, T\] 공시 목록\s*(\S+)\s*~\s*(\S+)\s*[·;]\s*(.+)$"),
     lambda m: f"[Filing] {INTERIM_ITEMS.get(m.group(1), _TR(m.group(1)))}: (F, T] filings {m.group(2)} to {m.group(3)}; "
               + "; ".join(x.strip() for x in re.split(r"\s*[·;]\s*", m.group(4)))),
    (re.compile(r"^\[공시\]\s*손익계산서 매출액\(13번\s*(\d+)\)\s*[·;]\s*(.+)$"),
     r"[Filing] Income statement revenue (sheet 13 line \1); \2"),
    # 회차실행.py 종가채우기: `--종가` without a price file. The date next to it is the valuation date, not a checked trading date
    # (`[관측]` from an older kit; `[판단]` from newer kits, since the value is the one a person entered)
    (re.compile(r"^\[(관측|판단)\]\s*평가기준일 종가\s*([\d.,]+)\(시세 파일 대조 없음\(조회처\s*[·;]\s*조회일을 근거 첫 칸에 더한다\)\)\s*[·;]\s*(.+)$"),
     lambda m: (f"[{'Observed' if m.group(1) == '관측' else 'Judgment'}] Closing price {m.group(2)} as entered for the valuation "
                f"date, not matched to a price file, so its trading date is not checked (add the source and the date to the "
                f"first evidence cell); {m.group(3)}")),
    # 회차실행.py 종가채우기: the price file has no row for the valuation date, so the close is that of the last trading day before it
    (re.compile(r"^\[관측\]\s*평가기준일 (\d{4}-\d{2}-\d{2}) 앞 마지막 거래일 (\d{4}-\d{2}-\d{2}) 종가\(시세 파일에 평가기준일 행 없음\)\s*"
                r"([\d.,]+)\((\S+\.(?:csv|json)) (\d{4}-\d{2}-\d{2}) 종가와 같음\)\s*[·;]\s*(.+)$"),
     r"[Observed] Closing price on \2, the last trading day before the valuation date \1 (the price file has no row for the "
     r"valuation date), \3 (same as the \5 close in \4); \6"),
    (re.compile(r"^도구 채움\s*[·;]\s*(--\S+) 인자를 13번\s*(\d+)\s*(\S+) 열에 옮김\. 평가기준일이 거래일이면 그 날 종가로 바꾼다$"),
     r"Auto-populated; \1 argument copied to sheet 13 line \2, column \3. If the valuation date is a trading day, replace it "
     r"with that day's close"),
    # 회차실행.py 종가채우기: `--종가` matched to the last row on or before the valuation date of a price file
    (re.compile(r"^\[관측\]\s*평가기준일 종가\s*([\d.,]+)\((\S+\.(?:csv|json)) (\d{4}-\d{2}-\d{2}) 종가와 같음\)\s*[·;]\s*(.+)$"),
     r"[Observed] Closing price for the valuation date \1 (same as the \3 close in \2); \4"),
    (re.compile(r"^\[관측\]\s*평가기준일 종가\s*([\d.,]+)\((.+?)\)\s*[·;]\s*(.+)$"),
     lambda m: f"[Observed] Closing price on the valuation date {m.group(1)} ({_TR(m.group(2))}); {m.group(3)}"),
    (re.compile(r"^도구 채움\s*[·;]\s*\(F, T\] 공시 목록에 해당 사건 없음$"),
     r"Auto-populated; no matching event in the (F, T] filings"),
    (re.compile(r"^도구 채움\s*[·;]\s*(--\S+) 인자를 13번\s*(\d+)\s*(\S+) 열에 옮김$"),
     r"Auto-populated; \1 argument copied to sheet 13 line \2, column \3"),
    (re.compile(r"^도구 채움\s*[·;]\s*매출 구분이 상위 하나\((.+)\)라 구분 1 매출 = 손익 매출\(합류 .매출이 한 줄.\)$"),
     r"Auto-populated; one top-level segment (\1), so segment 1 revenue = income statement revenue (merge verdict: single revenue line)"),
    (re.compile(r"^도구 채움\s*[·;]\s*(.+)$"), lambda m: "Auto-populated; " + _TR(m.group(1))),
    # Korean-company paths (KOFIA yields, DART share counts) and joint-sensitivity notes
    (re.compile(r"^\[공시\]\s*금융투자협회 국고채\s*(\d+)(?:년|해)\s*\(([^)]*\.py)\)\s*([\d.]+%)$"),
     r"[Filing] KOFIA \1-yr Korea Treasury Bond yield (\2) \3"),
    (re.compile(r"^\[공시\]\s*금융투자협회 시가평가수익률 무보증 공모\s*(\S+)\s*(\d+)(?:년|해)\s*([\d.]+%)\(([^)]*\.py)\)\.\s*회사채 신용등급\s*(\S+?)(\(.*\))?$"),
     lambda m: f"[Filing] KOFIA mark-to-market yield, unsecured public bonds rated {m.group(1)}, {m.group(2)}-yr {m.group(3)} ({m.group(4)}). Corporate bond rating {m.group(5)}" + (f" {m.group(6)}" if m.group(6) else "")),
    (re.compile(r"^\[공시\]\s*(발행주식총수|자기주식수)\((보통주|우선주)\)\s*([\d,]+)\((.+)\)\s*[·;]\s*(\S+\.py)$"),
     lambda m: f"[Filing] {'Total shares issued' if m.group(1) == '발행주식총수' else 'Treasury shares'} ({'common' if m.group(2) == '보통주' else 'preferred'}) {m.group(3)} ({m.group(4)}); {m.group(5)}"),
    (re.compile(r"^도구 채움\s*[·;]\s*주식의 총수 현황 표\s*[·;]\s*단위 주\(환산배율로 나누지 않음\)$"),
     r"Auto-populated; share count table; unit: shares (not divided by the conversion factor)"),
    (re.compile(r"^(A-\d+)\s*\((B\d+) 축\s*「(.+)」\)\s*[·;]\s*결합 몫\s*([\d.]+%)\s*\((.+?)\s*함께\)$"),
     lambda m: f'{m.group(1)} (axis {m.group(2)} "{m.group(3)}"); joint share {m.group(4)} (moved together: {", ".join(re.split(r"[ ·;]+", m.group(5).strip()))})'),
    (re.compile(r"^(-?[\d.]+%)\s*~\s*(-?[\d.]+%)\s*\(적용 값 밖\)$"), r"\1 to \2 (applied value outside)"),
    (re.compile(r"^(\S+)\s*이연법인세자산\s*([\d,.]+)\s*÷\s*납부 평균\s*([\d,.]+)\s*=\s*([\d.]+)(?:년|해)\(±(\d+%)\).*$", re.S),
     r"\1 deferred tax assets \2 ÷ avg. cash tax paid \3 = \4 yrs (±\5): DTA depletion pace for tax convergence"),
    (re.compile(r"^(\d+)번\s*(\d+(?:\s*[·;]\s*\d+)*)\((.+)\)$"),
     lambda m: "Sheet %s lines %s (%s)" % (m.group(1), ", ".join(re.split(r"\s*[·;]\s*", m.group(2))), _TR(m.group(3)))),
]

INTERIM_ITEMS = {
    "배당 지급 현금": "Dividends paid in cash",
    "자기주식 취득 현금": "Cash paid for share repurchases",
    "주식 발행 · 전환 · 행사 · 자기주식 처분 유입 현금": "Cash received from share issues, conversions, exercises and treasury share sales",
    "주식수 감소(자기주식 취득)": "Decrease in shares (repurchases)",
    "주식수 증가(발행 · 전환 · 행사 · 자기주식 처분)": "Increase in shares (issues, conversions, exercises, treasury share sales)",
}

# ── text the kit's tools write in Korean (공시채움 ⑥ ⑦, 결합 민감도 · 거친 바퀴 on sheet 14, 동인진단 on sheet 17) ──
BASIS_EN = {"다른자": "different measure", "다른범위": "different range", "다른정의": "different definition",
            "엔진자": "engine measure", "모름": "unknown"}
SEG_VERDICT_EN = [
    ("맞음(조정 포함)", "ties (with reconciling items)"),
    ("참고(부문 손익 합 ≠ 연결, 미배분 · 조정)", "reference only (segment profit sum ≠ consolidated: unallocated, reconciling items)"),
    ("참고(부문 손익 합 ≠ 연결 — 미배분 · 조정)", "reference only (segment profit sum ≠ consolidated: unallocated, reconciling items)"),
    ("검산 없음", "no check"),
    ("어긋남", "does not tie"),
    ("맞음", "ties"),
]


def _split_top(s: str, sep: str) -> list:
    """`s` split on `sep` outside brackets."""
    out, depth, i, last = [], 0, 0, 0
    while i < len(s):
        ch = s[i]
        if ch in "([{「":
            depth += 1
        elif ch in ")]}」":
            depth = max(0, depth - 1)
        elif depth == 0 and s.startswith(sep, i):
            out.append(s[last:i])
            i += len(sep)
            last = i
            continue
        i += 1
    out.append(s[last:])
    return out


def _tr_seg_check(body: str) -> str:
    """`FY2024A 맞음(조정 포함) · 1Q27A 어긋남` (공시채움 ⑥ segment sum check, one verdict per column)."""
    parts = []
    for item in _split_top(body.strip(), " · "):
        item = item.strip()
        if not KO_RE.search(item):
            parts.append(item)                       # a note appended after the verdicts (author text in English)
            continue
        m = re.match(r"^(\S+)\s+(.+)$", item)
        col, verdict = (m.group(1), m.group(2)) if m else ("", item)
        if any(item == ko for ko, _e in SEG_VERDICT_EN):
            col, verdict = "", item                  # a verdict with no column name (`맞음(조정 포함)` has a space inside)
        en = None
        for ko, e in SEG_VERDICT_EN:
            if verdict == ko:
                en = e
                break
        if en is None:
            m2 = re.match(r"^맞음\(총 개념 차\s*(?:—|,|:)\s*(\S+)\s+(-?[\d,.]+)\)$", verdict)
            en = f"ties (difference from the total concept: {m2.group(1)} {m2.group(2)})" if m2 else _TR(verdict)
        parts.append(f"{col} {en}".strip())
    return "segment sum check " + "; ".join(parts)


def _tr_knob_name(name: str) -> str:
    """A driver name on sheet 14: a kit label, `A-156 감가상각률`, or `<name> (판단 칸 <node>)`."""
    name = name.strip()
    m = re.match(r"^(.*?)\s*\(판단 칸 ([^()]+)\)$", name)
    if m:
        node = m.group(2).strip()
        return f"{_tr_knob_name(m.group(1))} (judgment cell: {NODE_KEY_MAP.get(node, _TR(node))})"
    m = re.match(r"^(A-\d+)\s+(.+)$", name)
    if m:
        return f"{m.group(1)} {_TR(m.group(2))}"
    return _TR(name)


LEFT_OUT_REASONS = [
    (re.compile(r"^손잡이 없음\. 거친 바퀴가 이 줄을 미는 손잡이를 세우지 못했다$"),
     "no driver: the rough sweep could not set up a driver that moves this line"),
    (re.compile(r"^분해 칸\(매출성장 손잡이 하나로 흔든다\)$"), "decomposition cell (moved by the one revenue growth driver)"),
    (re.compile(r"^범위 양 끝이 같다\(한 점\)$"), "both ends of the range are the same (a single point)"),
    (re.compile(r"^범위 양 끝 오프셋을 못 셌다$"), "the offsets of the range ends could not be computed"),
    (re.compile(r"^범위가 한 점\(한 해 값이거나 표본이 최소 창 미만\)$"),
     "the range is a single point (one year's value, or a sample below the minimum window)"),
    (re.compile(r"^범위의 기저 모름$"), "basis of the range unknown"),
    (re.compile(r"^까닭 미기재$"), "reason not recorded"),
    (re.compile(r"^순위 밖\(까닭 미기재: 척도 · 기저 오류 · 정의 다름 가운데 하나\)$"),
     "out of ranking (reason not recorded: scale, basis error or different definition)"),
    (re.compile(r"^축 아님: (.+)$", re.S), lambda m: "not an axis: " + _TR(m.group(1))),
]


OVERWRITE_HEAD = "뒤의 시나리오 손잡이("
OVERWRITE_MID = ")가 이 손잡이가 민 줄 "
OVERWRITE_VERB = "을 보간 값으로 덮어쓴다"
# 결합민감도.py `_덮인뺌`: the tail after the verb when some lines the driver moves are not overwritten
OVERWRITE_LEFT_RE = re.compile(r"^\. 덮이지 않은 줄 (.+?) 이 남긴 주당가치 변화는 끝에서 (-?[\d.]+)% 로 홀로 최대변화 (-?[\d.]+)% 의 "
                               r"(-?[\d.]+)% 다\(판단값 `결합덮임남은몫`\)(.*)$", re.S)


def _tr_overwritten(r: str):
    """`결합민감도.py` `_덮인뺌` reason: `뒤의 시나리오 손잡이(<names>)가 이 손잡이가 민 줄 <lines> 을 보간 값으로 덮어쓴다<tail>.
    결합에서 뺐다`, cut at 100 characters on sheet 14. The cut can fall anywhere: inside the names, the lines, before,
    inside or after the verb. None if `r` is not this reason."""
    if not r.startswith(OVERWRITE_HEAD):
        return None
    body = r[len(OVERWRITE_HEAD):]
    i = body.find(OVERWRITE_MID)
    if i < 0:
        names, cut_in_names = body, True
        for j in range(len(body) - 1, -1, -1):
            if body[j] == ")" and OVERWRITE_MID.startswith(body[j:].rstrip()):
                names, cut_in_names = body[:j], False
                break
        names_en = ", ".join(_TR(x.strip()) for x in re.split(r"\s*·\s*", names) if x.strip())
        return (f"a later scenario driver ({names_en}{'...' if cut_in_names else ''}) overwrites the lines this driver moves; "
                f"left out of the joint run (text cut short)")
    names_en = ", ".join(_TR(x.strip()) for x in re.split(r"\s*·\s*", body[:i]) if x.strip())
    m = re.match(r"^([\d\s·]*\d)?\s*(.*)$", body[i + len(OVERWRITE_MID):], re.S)
    lines = re.sub(r"\s*·\s*", ", ", (m.group(1) or "").strip())
    after = m.group(2)
    if after.startswith(OVERWRITE_VERB):
        tail = after[len(OVERWRITE_VERB):]
        cut = "" if "결합에서 뺐다" in tail else " (text cut short)"
        if tail.startswith("(분포를 움직이지 않는다)"):
            rest = "; the distribution does not move"
        else:
            ml = OVERWRITE_LEFT_RE.match(tail)
            if ml:
                left = re.sub(r"\s*·\s*", ", ", ml.group(1))
                rest = (f"; the lines it does not overwrite ({left}) still change value per share by {ml.group(2)}% at the "
                        f"range ends, {ml.group(4)}% of its {ml.group(3)}% largest change alone (setting "
                        f"`자체검사문턱.결합덮임남은몫`)")
            elif tail.startswith(". 덮이지 않은 줄"):
                rest, cut = "; the lines it does not overwrite still move value", " (text cut short)"
            else:
                rest = "; lines it does not overwrite still move value (detail not translated)" if tail.strip(" .") else ""
    elif not after.strip() or OVERWRITE_VERB.startswith(after.strip()):
        rest, cut = "", " (text cut short)"
        lines += "" if after.strip() else "..."          # cut inside the line list
    else:
        return None
    return (f"a later scenario driver ({names_en}) overwrites line {lines or '...'} that this driver moves "
            f"with interpolated values{rest}; left out of the joint run{cut}")


def _tr_left_out_reason(r: str) -> str:
    """Why a driver was left out of the joint sensitivity (`결합민감도.py`, cut at 100 characters on sheet 14)."""
    r = r.strip()
    for rx, rep in LEFT_OUT_REASONS:
        m = rx.match(r)
        if m:
            return rep(m) if callable(rep) else rep
    over = _tr_overwritten(r)
    if over is not None:
        return over
    m = re.match(r"^순위 밖, (척도 오류|기저 오류|정의 다름|자 불일치): (.*)$", r, re.S)
    if m:
        kind = {"척도 오류": "scale error", "기저 오류": "basis error", "정의 다름": "different definition",
                "자 불일치": "measure mismatch"}[m.group(1)]
        body = m.group(2)
        mb = re.match(r"^범위의 기저 「([^」]+)」가 엔진이 이 칸을 읽는 자\(엔진자\)가 아니다(.*)$", body, re.S)
        if mb:
            b = mb.group(1)
            more = " (detail not translated)" if mb.group(2).strip() else ""
            return (f'out of ranking, {kind}: the range basis "{BASIS_EN.get(b, b)}" is not the measure the engine reads '
                    f"for this cell{more}")
        ms = re.match(r"^범위의 척도 「([^」]+)」가 가정 칸의 척도 「([^」]+)」와 다르다(.*)$", body, re.S)
        if ms:
            return (f'out of ranking, {kind}: the range scale "{_TR(ms.group(1))}" differs from the assumption cell scale '
                    f'"{_TR(ms.group(2))}"' + (" (detail not translated)" if ms.group(3).strip() else ""))
        en = _TR(body)
        return f"out of ranking, {kind}" + (": " + en if not KO_RE.search(en) else " (detail not translated)")
    return _TR(r)


def _tr_left_out(s: str):
    """14. Sensitivity, drivers left out of the joint run: `이름(까닭, 홀로 p%) / …` (설계시트 `_결합뺀글`). None if `s`
    does not have that form."""
    items = []
    # a reason cut at 100 characters can leave a bracket open, so split items after each `, 홀로 p%)` first
    for item in [x for part in re.split(r"(?<=%\)) / (?=\S)", s) for x in _split_top(part, " / ")]:
        item = item.strip()
        if not item.endswith(")"):
            return None
        # the reason is cut at 100 characters, so its brackets may not close: try each `(` outside brackets in the
        # name, last first, and keep the first split whose reason the tables know
        opens, depth = [], 0
        for i, ch in enumerate(item[:-1]):
            if ch == "(":
                if depth == 0 and i > 0:
                    opens.append(i)
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
        if not opens:
            return None
        best = None
        for i in reversed(opens):
            m = re.match(r"^(.*?)(?:, 홀로 (-?[\d.]+)%)?$", item[i + 1:-1], re.S)
            reason_en = _tr_left_out_reason(m.group(1))
            cand = (item[:i], reason_en, m.group(2))
            if best is None:
                best = cand
            if not KO_RE.search(reason_en):
                best = cand
                break
        name, reason_en, alone = best
        items.append(f"{_tr_knob_name(name)} ({reason_en}" + (f", {alone}% alone)" if alone else ")"))
    return " / ".join(items)


def _repl_dep_source(m):
    """동인진단 156 range source: `가정 원천 (579 - 78) ÷ (기초(17 + 19) + 80 ÷ 2). FY… x% · FY… y%, <reason>`."""
    obs = "; ".join(x.strip() for x in re.split(r"\s*·\s*", m.group(6)))
    tail = m.group(7).strip()
    tail_en = (" " + _TR(tail)) if tail else ""
    reason = m.group(8).strip()
    reason_en = _tr_dep_reason(reason)
    return (f"Assumptions source ({m.group(1)} - {m.group(2)}) ÷ (opening ({m.group(3)} + {m.group(4)}) + {m.group(5)} ÷ 2). "
            f"{obs}{tail_en}. {reason_en}")


# 동인진단 156 range source measured on the PP&E note or on line 579, and the base it divides by
DEP_NUMERATOR_EN = {
    "유형 몫 상각": ("Depreciation of property and equipment (by class in the PP&E note; US us-gaap:Depreciation, excluding "
                 "right-of-use and intangible amortization)"),
    "579": ("Line 579 (depreciation, right-of-use and intangible amortization combined; the property and equipment share "
            "could not be split out)"),
}
DEP_BASE_EN = {
    "(기초 순장부 + 취득 ÷ 2)": "(opening net book value + additions ÷ 2)",
    "기초 순장부(취득을 몰라 엔진 밑의 취득 ÷ 2 를 못 더했다)":
        "opening net book value (additions unknown, so the engine base's additions ÷ 2 was not added)",
}
_DEP_SEP = r"(?:\s*\u2014|,|:)"
DEP_SOURCE_RE = re.compile(
    r"^(유형 몫 상각)\(유형자산 주석 종류별 상각 · 미국 us-gaap:Depreciation" + _DEP_SEP + r" 사용권 · 무형 상각 뺀\)"
    r"|^(579)\(감가상각 · 사용권 · 무형 상각 합" + _DEP_SEP + r" 유형 몫을 못 갈랐다\)")
DEP_SOURCE_REST_RE = re.compile(
    r"^ ÷ (\(기초 순장부 \+ 취득 ÷ 2\)|기초 순장부\(취득을 몰라 엔진 밑의 취득 ÷ 2 를 못 더했다\))\.\s*"
    r"((?:\S+ -?[\d.]+%)(?:\s*·\s*\S+ -?[\d.]+%)*)\s*[,.]\s*(156 은 관측 상각률을 넣는다.*)$", re.S)


# 동인진단 `_단절글`: the 156 range measured on the pre-acquisition structure. 설계시트 adds it to the sheet 17 source cell
# as `구조 단절. <text>` (거친바퀴 writes the same head into its notes). The item in brackets is `<FY> 사업결합(…)` or a column
BREAK_HEAD_RE = re.compile(r"^(.*?)(?:\s*\u2014|,|:)?\s*구조 단절\.\s*(.+)$", re.S)
BREAK_TEXT_RE = re.compile(
    r"^범위는 편입 전 구조로 잰 값이다\((.+)\)\.\s*편입 뒤 기초 순장부에 편입 자산이 들어 상각률의 자가 바뀌었다"
    r"(?:\s*·\s*편입 뒤 ([A-Za-z0-9]+) 연환산 (-?[\d.]+)%)?\.\s*범위 밖이어도 지금 값이 틀렸다는 뜻이 아니다"
    r"(?:\.\s*다만 (.+?) 은 579 - 78 이 소유 유형자산 상각\(유형자산 주석 종류별 합\)과 거의 같아 분자에 사용권 상각이 빠졌다\.\s*"
    r"밑에는 사용권\(19\)이 들어 있어 이 범위는 낮게 잡힌다\.\s*리스 주석의 사용권 상각을 분자에 더해 다시 잰다)?\.?$", re.S)


# 동인진단 감가상각 `기저근거` when the base is 「다른범위」 because right-of-use assets are large. When the range also left out an
# acquisition year, 동인진단 keeps this text as the structural break note (`구조단절.글`), so sheet 17 shows it after `구조 단절.`
ROU_BASE_TAIL = (r"(?:\s*\u2014|,|:)?\s*엔진 156 의 밑은 유형 \+ 사용권\(리스부채포함 = 포함\)이다\.\s*"
                 r"사용권 상각 · 잔액을 더해 다시 잰다\.?$")
ROU_BASE_TAIL_EN = ("The engine's base for 156 is PP&E plus right-of-use assets (the lease liability switch is Include). "
                    "Add right-of-use depreciation and balances and measure again")
ROU_BASE_NEW_RE = re.compile(r"^사용권 신규가 유형 상각의 (-?[\d.]+)%\(([A-Za-z0-9]+)\)" + ROU_BASE_TAIL, re.S)
ROU_BASE_BAL_RE = re.compile(r"^([A-Za-z0-9]+) 사용권 신규를 모르나 사용권 잔액\(원천 19\)이 유형 잔액\(원천 17\)의 (-?[\d.]+)%다"
                             r"\(판단값 (`[^`]+`) (-?[\d.]+)%\)\." + ROU_BASE_TAIL, re.S)


def _tr_rou_base_text(text: str):
    """동인진단 감가상각 `기저근거` for a right-of-use share above the setting (기저 「다른범위」) in English, or None."""
    m = ROU_BASE_NEW_RE.match(text)
    if m:
        return (f"New right-of-use assets are {m.group(1)}% of PP&E depreciation ({m.group(2)}). " + ROU_BASE_TAIL_EN)
    m = ROU_BASE_BAL_RE.match(text)
    if m:
        return (f"New right-of-use assets for {m.group(1)} are not known, but the right-of-use balance (source line 19) is "
                f"{m.group(2)}% of the PP&E balance (source line 17) (setting {m.group(3)} {m.group(4)}%). " + ROU_BASE_TAIL_EN)
    return None


def _tr_break_text(text: str):
    """The structural break note (동인진단 `_단절글`, 거친바퀴 default) in English, or None. 동인진단 keeps the
    right-of-use base note (`기저근거`, 기저 「다른범위」) as the break note when the base was already 「다른범위」."""
    text = text.strip()
    if re.fullmatch(r"범위가 편입 전 구조로 잰 값이다\.?", text):
        return "The range was measured on the pre-acquisition structure"
    rou = _tr_rou_base_text(text)
    if rou is not None:
        return rou
    m = BREAK_TEXT_RE.match(text)
    if not m:
        return None
    item = m.group(1).strip()
    item_en = item if re.fullmatch(r"[A-Za-z0-9]+", item) else _tr_acq_item(item)
    if item_en is None:
        return None
    out = (f"The range was measured on the pre-acquisition structure ({item_en}). After the acquisition the opening net book "
           f"value includes the acquired assets, so the base of the depreciation rate changed")
    if m.group(2):
        out += f"; after the acquisition {m.group(2)} annualized {m.group(3)}%"
    out += ". A value outside the range does not by itself mean the current value is wrong"
    if m.group(4):
        cols = ", ".join(x.strip() for x in re.split(r"\s*·\s*", m.group(4)))
        out += (f". However, for {cols} line 579 - 78 is close to owned PP&E depreciation (the sum by class in the PP&E note), "
                f"so the numerator leaves out right-of-use depreciation while the base includes right-of-use assets (19); "
                f"this range is understated. Add right-of-use depreciation from the lease note to the numerator and measure again")
    return out


def _tr_with_break(reason: str, tr):
    """`<reason>, 구조 단절. <break text>`: the reason through `tr`, the break note through `_tr_break_text`. None if no break."""
    m = BREAK_HEAD_RE.match(reason)
    if not m:
        return None
    br = _tr_break_text(m.group(2))
    if br is None:
        return None
    head = m.group(1).strip()
    return (f"{tr(head)}. " if head else "") + f"Structural break. {br}"


def _tr_dep_reason(reason: str) -> str:
    """The reason sentence after a 156 range source. The kit table holds it with an em-dash; the cell may carry `, ` or `: ` instead.
    A structural break note (`, 구조 단절. …`) after it is translated on its own."""
    if "구조 단절" in reason:
        both = _tr_with_break(reason, _tr_dep_reason)
        if both is not None:
            return both
    en = _TR(reason)
    if KO_RE.search(en):
        for sep in (", ", ": "):
            i = reason.rfind(sep)
            if i > 0:
                alt = _TR(reason[:i] + " \u2014 " + reason[i + 2:])
                if not KO_RE.search(alt):
                    return alt
    return en


def _tr_dep_source(s: str):
    """`유형 몫 상각(…) ÷ (기초 순장부 + 취득 ÷ 2). FY… x% · FY… y%, 156 은 …` in English, or None."""
    m = DEP_SOURCE_RE.match(s)
    if not m:
        return None
    r = DEP_SOURCE_REST_RE.match(s[m.end():])
    if not r:
        return None
    obs = "; ".join(x.strip() for x in re.split(r"\s*·\s*", r.group(2)))
    return f"{DEP_NUMERATOR_EN[m.group(1) or m.group(2)]} ÷ {DEP_BASE_EN[r.group(1)]}: {obs}. {_tr_dep_reason(r.group(3).strip())}"


# 붓기._역산까닭글: why the reverse solve has no answer, with the range end it reaches (sheet 1 notes, sheet 14 line 52)
REVERSE_WHY_EN = {"값 중립(RONIC = WACC)": "Value-neutral (RONIC = WACC)", "막힘": "Blocked", "범위 밖": "Out of range",
                  "계산 실패": "Calculation failed", "범위 안에 없음": "Not within range"}
REVERSE_WHY_RE = re.compile(r"^(값 중립\(RONIC = WACC\)|막힘|범위 밖|계산 실패|범위 안에 없음)\s*(?:\u2014|,|:)\s*"
                            r"닿는 끝 (\S+?)\(주당 (-?[\d,.]+)\)$")


def _repl_reverse_why(m):
    return f"{REVERSE_WHY_EN[m.group(1)]}; the range end {m.group(2)} gives value per share {m.group(3)}"


EARLY_REGEXES = [
    (REVERSE_WHY_RE, _repl_reverse_why),
    (re.compile(r"^구조 단절\.\s*(.+)$", re.S), lambda m: (lambda en: m.group(0) if en is None else "Structural break. " + en)(
        _tr_break_text(m.group(1)))),
    (re.compile(r"^(?:유형 몫 상각|579)\(.*156 은 관측 상각률을 넣는다.*$", re.S), lambda m: _tr_dep_source(m.group(0)) or m.group(0)),
    # 13. Source_financials, 공시채움 ⑦ (사이자본거래): `[공시] 배당 지급 현금: SEC <acc> · 사이자본거래.py · 공시채움.py`
    (re.compile(r"^\[공시\]\s*(.+?)\s*(?:—|:|,)\s*((?:SEC|DART) \S+(?:\s*·\s*(?:SEC|DART) \S+)*)\s*·\s*(\S+\.py)\s*·\s*(\S+\.py)$"),
     lambda m: f"[Filing] {INTERIM_ITEMS.get(m.group(1), _TR(m.group(1)))}: {m.group(2).replace(' · ', '; ')}; {m.group(3)}; {m.group(4)}"),
    (re.compile(r"확인완료\(원문 표\)"), "confirmed (filing table)"),
    (re.compile(r"확인 필요\s*(?:\u2014|,|:)\s*보상 지급 처분"), "needs review: treasury shares disposed of as compensation"),
    (re.compile(r"확인 필요\s*(?:\u2014|,|:)\s*사채가 주식으로"), "needs review: bonds converted into shares"),
    (re.compile(r"지급 예정일 미기재\(배당기준일로 판정\)"), "payment date not stated (judged by the record date)"),
    (re.compile(r"원문 표 (\d+)건"), lambda m: f"{m.group(1)} event{'s' if m.group(1) != '1' else ''} read from filing tables"),
    (re.compile(r"(?<=\S) · 일부 확인 불가\s*(?:\u2014|,|:)\s*"), "; partly unverifiable: "),
    (re.compile(r"(?<=\S) · 확인 필요\s*(?:\u2014|,|:)\s*"), "; needs review: "),
    # 13. Source_financials, 공시채움 ⑥ (segment revenue): first and third evidence cells
    (re.compile(r"\[공시\]\s*(.+?)\s+XBRL 부문 차원 사실\s+(.+?)\s*·\s*부문 = (.+?):\s*(\S+\.py)"),
     lambda m: (f"[Filing] {m.group(1).replace(' · ', ', ')} XBRL segment-dimension facts {m.group(2).replace(' · ', ', ')}; "
                f"segment = {m.group(3)}: {m.group(4)}")),
    (re.compile(r"\[공시\]\s*(.+?)\s+XBRL 손익 매출 줄 사실\s+(.+?)\s*·\s*매출줄 = (.+?):\s*(\S+\.py)"),
     lambda m: (f"[Filing] {m.group(1).replace(' · ', ', ')} XBRL income statement revenue line facts "
                f"{m.group(2).replace(' · ', ', ')}; revenue lines = {m.group(3)}: {m.group(4)}")),
    (re.compile(r"\s*·\s*이름만 바뀐 같은 부문의 공시 멤버 이름 (.+?)\(부문매출\.json 이음\)"),
     lambda m: f"; filed member names of the same renamed segment: {m.group(1).replace(' · ', ', ')} (부문매출.json link)"),
    (re.compile(r"\[공시\]\s*(.+?)\s+원문 표\s+(.+?)\s*·\s*부문 = (.+?):\s*(\S+\.py)"),
     lambda m: (f"[Filing] {_TR(m.group(1).replace(' · ', ', '))} filing table {m.group(2).replace(' · ', ', ')}; "
                f"segment = {_TR(m.group(3))}: {m.group(4)}")),
    (re.compile(r"미감사 중간\(분기 보고서\)"), "unaudited interim (quarterly report)"),
    (re.compile(r"감사\(연차 보고서\)"), "audited (annual report)"),
    (re.compile(r"국내 원문 표\(([^)]*)\)"), r"domestic filing table (\1)"),
    (re.compile(r"부문 합 검산 (.+)$"), lambda m: _tr_seg_check(m.group(1))),
    (re.compile(r"매출줄 검산 ((?:\S+ 매출줄 합 = 총매출\(sec_부문 매출줄\))(?: · \S+ 매출줄 합 = 총매출\(sec_부문 매출줄\))*)$"),
     lambda m: "revenue line check " + "; ".join(
         re.sub(r"^(\S+) 매출줄 합 = 총매출\(sec_부문 매출줄\)$", r"\1 revenue lines sum = total revenue (revenue lines from sec_부문.py)", x)
         for x in m.group(1).split(" · "))),
    # 14. Sensitivity, declared range and the range that does not contain the current value (설계시트, 거친바퀴)
    (re.compile(r"^비관\s+(\S+)\s*~\s*낙관\s+(\S+?)\((A-\d+)(?: 외 (\d+)줄)?\)$"),
     lambda m: f"Bear {m.group(1)} to Bull {m.group(2)} ({m.group(3)}" + (f" +{m.group(4)} rows)" if m.group(4) else ")")),
    (re.compile(r"^비관 ~ 낙관 시나리오 값$"), "Bear to bull scenario values"),
    (re.compile(r"^(.+?)\s*·\s*지금(\(예측 열 평균\))?\s*(-?[\d.]+%)\s*대비\s*([+-]?[\d.]+)%p\s*~\s*([+-]?[\d.]+)%p\(범위가 지금 값을 감싸지 않음\)$"),
     lambda m: (f"{_TR(m.group(1))}; current value{' (forecast-column average)' if m.group(2) else ''} {m.group(3)}, range "
                f"{m.group(4)} pp to {m.group(5)} pp from it (the range does not contain the current value)")),
    # 17. Driver_map_and_evidence, 156 range source (동인진단)
    (re.compile(r"^가정 원천 \((\d+) - (\d+)\) ÷ \(기초\((\d+) \+ (\d+)\) \+ (\d+) ÷ 2\)\.\s*"
                r"((?:\S+ -?[\d.]+%)(?:\s*·\s*\S+ -?[\d.]+%)*)(.*?)[,.]\s*(156 은 관측 상각률을 넣는다.*)$", re.S),
     _repl_dep_source),
]
STRUCTURED_REGEXES = EARLY_REGEXES + STRUCTURED_REGEXES

# The kit's generated text dropped the em-dash separator (`A — B` became `A, B`); accept both in the patterns above.
STRUCTURED_REGEXES = [
    (re.compile(rx.pattern.replace(r"\s*[—:-]\s*", r"\s*(?:[—:-]|,)\s*"), rx.flags), rep)
    for rx, rep in STRUCTURED_REGEXES
]


# ── 13. Source_financials: between-dates capital transactions left open (공시채움 ⑦ with 사이자본거래.py) ──────────
# A reason the tool could not verify is written into the third evidence cell of lines 131 to 135, cut at 300
# characters. Each reason is read as a run of fragments: a literal ("L", Korean, English), a value ("V", regex,
# English format or function) or an optional group ("O", [fragments]). A reason the cut ends inside is translated up
# to the cut and ends with "...". A reason that matches no template stays Korean, so the check reports it.
_DATE = r"\d{4}-\d{2}-\d{2}"
_NUM = r"-?\d(?:[\d,]*\d)?(?:\.\d+)?|\?"
_TAG = r"[A-Za-z][\w:-]*"
_EVENT_KIND_EN = {"배당": "dividend", "자기주식취득": "share repurchase", "주식분할": "stock split", "증자": "share issue",
                  "전환": "conversion", "행사": "exercise", "교환": "exchange"}


def _L(ko, en):
    return ("L", ko, en)


def _V(rx, en="{}"):
    return ("V", re.compile(rx), en)


def _O(*frags):
    return ("O", list(frags), None)


# 사이자본거래.py: where a cover share count came from (dei cover, inline cover of a periodic report, us-gaap balance sheet)
_COVER_SRC = (r"companyfacts dei 표지\([^)]*\)|dei 표지|정기보고서 인라인 표지 \S+?\(제출 \d{4}-\d{2}-\d{2}\)|"
              r"정기보고서 인라인 재무상태표 \S+|companyfacts us-gaap \w+\([^,)]*, 재무상태표 발행주식수\)")


def _tr_cover_src(s: str) -> str:
    m = re.fullmatch(r"companyfacts dei 표지\(([^)]*)\)", s)
    if m:
        return f"companyfacts dei cover ({m.group(1)})"
    if s == "dei 표지":
        return "dei cover"
    m = re.fullmatch(r"정기보고서 인라인 표지 (\S+?)\(제출 (\S+)\)", s)
    if m:
        return f"inline cover of periodic report {m.group(1)} (filed {m.group(2)})"
    m = re.fullmatch(r"정기보고서 인라인 재무상태표 (\S+)", s)
    if m:
        return f"inline balance sheet of periodic report {m.group(1)}"
    m = re.fullmatch(r"companyfacts us-gaap (\w+)\(([^,)]*), 재무상태표 발행주식수\)", s)
    if m:
        return f"companyfacts us-gaap {m.group(1)} ({m.group(2)}, balance sheet shares outstanding)"
    return s


_COVER_FROM = _O(_L(": 표지는 ", "; cover from "), _V(_COVER_SRC, _tr_cover_src))

# 사이자본거래.py: why a 424B offering document did not settle the line
_OFFER_UNREAD = {"글 없음": "no text", "받아 둔 원문 없음(오프라인 · 연락처 없음)": "no saved original (offline or no contact)"}


def _tr_offer_unread(s: str) -> str:
    if s in _OFFER_UNREAD:
        return _OFFER_UNREAD[s]
    m = re.fullmatch(r"문턱 공모받기최대 (\d+) 건을 넘어 받지 않았다", s)
    if m:
        return f"not downloaded, over the limit of {m.group(1)} in `사이자본거래문턱.공모받기최대`"
    m = re.fullmatch(r"받기 실패 (\S+)", s)
    if m:
        return f"download failed: {m.group(1)}"
    return s


def _form_en(x: str) -> str:
    return "periodic report" if x == "정기보고서" else x


_BASIS_BUY = [
    # the last row before F of the repurchase table in the financial date's periodic report,
    # put first so that the 300-character cut keeps it
    _O(_V(r"\S+", _form_en), _L(" ", " "), _V(r"\S+"), _L(" 매입 표 F 직전 줄 「", ' repurchase table, last row before F: "'),
       _V(r"[^」]*"), _L("」", '"'),
       _O(_L(" · XBRL 누계 ", "; XBRL year to date "), _V(_TAG), _L(" ", " "), _V(_DATE), _L(" ~ ", " to "), _V(_DATE),
          _L(" ", ", "), _V(_NUM), _L(" USD", " USD"))),
    _O(_L(" · ", "; ")),
    _O(_L("XBRL ", "XBRL "), _V(_TAG, "{}: repurchases in "), _L(" 분기 매입 ", ""), _V(r"\d+", "{} quarters"),
       _L("번(끝 ", " (last "), _V(_DATE), _L(", 직전 분기 ", ", latest quarter "), _V(_NUM), _L(" USD)", " USD)")),
    _O(_L(" · ", "; ")),
    _O(_L("표지 주식수가 재무기준일 발행주식수보다 적다(", "cover share count below the shares outstanding at the financial date ("),
       _V(_NUM), _L(", ", " at "), _V(_DATE), _L(" 대 ", " vs "), _V(_NUM), _L(", ", " at "), _V(_DATE), _L(")", ")")),
    _COVER_FROM,
]
_BASIS_ISSUE = [
    # an at-the-market equity sales program read in the financial date's periodic report,
    # put first as an issue event candidate
    _O(_L("발행 사건 후보 ATM(at-the-market) 지분 판매 프로그램(",
          "issue event candidate: an ATM (at-the-market) equity sales program ("), _V(r"\S+", _form_en), _L(" ", " "),
       _V(r"[^,)\s]+"),
       _O(_L(", 남은 한도 ", ", remaining capacity "), _V(_NUM), _L(" USD", " USD"),
          _O(_L(" · ", " as of "), _V(_DATE), _L(" 기준", ""))),
       _O(_L(", 남은 한도 못 읽음", ", remaining capacity not read")),
       _L(")", ")"), _L(": 「", ': "'), _V(r"[^」]*"), _L("」", '"')),
    _O(_L(" · ", "; ")),
    _O(_L("XBRL ", "XBRL "), _V(_TAG, "{}: inflows in "), _L(" 분기 유입 ", ""), _V(r"\d+", "{} quarters"),
       _L("번(끝 ", " (last "), _V(_DATE), _L(", 직전 분기 ", ", latest quarter "), _V(_NUM), _L(" USD)", " USD)")),
    _O(_L(" · ", "; ")),
    # 사이자본거래.베스팅이력: shares vested or exercised under stock awards (no cash for RSU vesting), with the same season a year earlier
    _O(_L("XBRL ", "XBRL "), _V(_TAG, "{}: "), _L(" ", ""), _V(_DATE), _L(" ~ ", " to "), _V(_DATE), _L(" ", ", "),
       _V(_NUM, "{} shares"), _L("주", ""),
       _O(_L(", 1년 전 같은 철(", "; same season a year earlier ("), _V(r"\d{4}-\d{2}-\d{2}(?:/\d{4}-\d{2}-\d{2})*",
                                                                     lambda x: x.replace("/", ", ")),
          _L(") ", ") "), _V(_NUM, "{} shares"), _L("주", "")),
       _O(_L(", 같은 철 원천징수 납부 ", "; tax withheld and paid in the same season "), _V(_NUM), _L(" USD(", " USD ("), _V(_TAG),
          _L(", 132 쪽 유출일 수 있다)", ", may be an outflow on line 132)"))),
    _O(_L(" · ", "; ")),
    _O(_L("표지 주식수가 재무기준일 발행주식수보다 많다(", "cover share count above the shares outstanding at the financial date ("),
       _V(_NUM), _L(", ", " at "), _V(_DATE), _L(" 대 ", " vs "), _V(_NUM), _L(", ", " at "), _V(_DATE), _L(")", ")")),
    _COVER_FROM,
]

# 사이자본거래.배당판정 (US path): whether the F balance sheet carries a dividend declared on or before F
_F_PAYABLE = [
    _O(_L("F 재무상태표 미지급배당을 읽지 못했다(companyfacts 없음)",
          "the dividends payable on the F balance sheet could not be read (no companyfacts)")),
    _O(_L("F 미지급배당 ", "dividends payable at F "), _V(_NUM), _L("(", " ("), _V(_TAG), _L(" · ", ", "), _V(_DATE), _L(")", ")")),
    # no tag at F but a value in the prior filing
    _O(_L("F 재무상태표에 미지급배당 태그가 없다. 앞 공시 ", "no dividends payable tag on the F balance sheet; the earlier filing "),
       _V(_TAG), _L(" ", " at "), _V(_DATE), _L(" 에 미지급배당 ", " carries dividends payable of "), _V(_NUM),
       _L(" 이 있어 분기에는 기타 유동부채 · 미지급비용 안에 두는 회사로 보인다(F 잔액이 0 이 아니다. 운전자본에 남으면 F 앞 선언 몫의 지급 현금도 (F, T] 에 빠질 몫이다)",
          ", so the company appears to keep it in other current liabilities or accrued expenses in quarters (the balance at "
          "F is not 0; if it stays in working capital, the cash paid for dividends declared before F also leaves in (F, T])")),
    _O(_L("F 재무상태표에 미지급배당이 없다(문턱 미지급배당태그 ", "no dividends payable on the F balance sheet (threshold tags "),
       _V(r"[\w/]+", lambda x: x.replace("/", ", ")), _L(" 가 F 에 없거나 0)", " absent at F or 0)")),
    _O(_L(": 선언 총액을 못 세워 견주지 못했다", ": the declared total could not be set, so it was not compared")),
    _O(_L(": 선언 총액 ", ": below the declared total "), _V(_NUM), _L(" 보다 작다", "")),
]
# 사이자본거래.가정자리 · _딴행글: account classes (noa.계정분류) named in the placement sentences
_ACCT_BLANK = {"비어 있음": "blank", "비어 있음, 9번 운전자본이 읽는다": "blank, read by sheet 9 working capital",
               "비어 있음, 스캐폴드 기본": "blank, scaffold default"}
_ASM_ROW = r"13번 \d+ 기준일 열\([^()]+\) (?:빈칸|-?\d[\d,]*(?:\.\d+)?)\(계정 분류 [^()]*\)"
# the evidence cell keeps the first 300 characters of the reasons (공시채움 사이채움), so the last item may be cut
_OTHER_ROW = r"\d+(?:\([^()]*\)?)?"


def _acct_class_en(x: str, cut: bool = False) -> str:
    x = x.strip()
    if x in _ACCT_BLANK:
        return _ACCT_BLANK[x]
    if cut:
        # a class name cut at the 300-character limit: the English of the shortest known name it starts
        known = sorted([k for k in _ACCT_BLANK if k.startswith(x)], key=len)
        if known:
            return _ACCT_BLANK[known[0]]
    t = _TR(x)
    return t[:1].lower() + t[1:] if t != x else t


def _tr_asm_rows(s: str) -> str:
    """`13번 42 기준일 열(FY2026A) 718,200,000(계정 분류 부채성차감) · …` in English."""
    out = []
    for p in s.split(" · "):
        m = re.fullmatch(r"13번 (\d+) 기준일 열\(([^()]+)\) (\S+)\(계정 분류 (.*?)(: 브리지에서 빼지 않는 분류)?\)", p)
        if not m:
            return s
        out.append(f"line {m.group(1)} valuation-date column ({m.group(2)}) {'blank' if m.group(3) == '빈칸' else m.group(3)} "
                   f"(account class {_acct_class_en(m.group(4))}" + (", a class the bridge does not deduct" if m.group(5) else "") + ")")
    return " and ".join(out)


def _tr_other_rows(s: str) -> str:
    """`35(계정 분류 비어 있음, 9번 운전자본이 읽는다) · 43` in English."""
    out = []
    for p in s.rstrip(" ·").split(" · "):
        m = re.fullmatch(r"(\d+)(?:\((.*?)(\))?)?", p)
        if not m:
            return s
        inner, closed = m.group(2), bool(m.group(3))
        if inner is None:
            out.append(m.group(1))
        elif inner.startswith("계정 분류 "):
            out.append(f"{m.group(1)} (account class {_acct_class_en(inner[6:], not closed)}" + (")" if closed else ""))
        elif "계정 분류 ".startswith(inner) or not inner:
            out.append(f"{m.group(1)} (account class")
        else:
            return s
    return ", ".join(out)


_OTHER_ROWS = _O(_L(". 원천근거에 미지급배당 말이 있는 다른 행: ", ". Other lines whose source evidence mentions dividends payable: "),
                 _V(_OTHER_ROW + r"(?: · " + _OTHER_ROW + r")*(?: (?:· ?)?$)?", lambda x: _tr_other_rows(x)))


# 사이자본거래.미지급배당자리: which sheet 13 line carries the F dividends payable (only lines 42 and 52 leave the bridge)
def _div_place(cap: bool):
    """The placement sentence options; `cap` starts each English sentence with a capital (after a full stop)."""
    def _c(frag):
        kind, ko, en = frag
        return (kind, ko, en[:1].upper() + en[1:]) if cap and kind == "L" and isinstance(en, str) else frag
    return [(kind, [_c(x) if i == 0 else x for i, x in enumerate(sub)], en) for kind, sub, en in _DIV_PLACE]


_DIV_PLACE = [
    _O(_L("원천 조립(_raw/원천_조립.json)을 읽지 못해 미지급배당이 13번 어느 행에 있는지 모른다",
          "the source assembly (_raw/원천_조립.json) could not be read, so the sheet 13 line that carries the dividends payable "
          "is not known")),
    _O(_L("미지급배당이 13번 ", "the dividends payable sit on sheet 13 line "), _V(r"\d+"),
       _L(" 에 실렸는데 이 행은 문턱 미지급배당차감행(", ", outside the bridge deduction lines ("),
       _V(r"\d+(?: · \d+)*", lambda x: x.replace(" · ", ", ")),
       _L(") 밖이다: 운전자본으로 남으면 브리지에서 빠지지 않는다",
          "): if they stay in working capital, they are not deducted in the bridge")),
    _O(_L("미지급배당이 13번 어느 행에도 따로 실리지 않았다(원천 조립 태그). 미국 공시는 대개 미지급비용(35, 운전자본) 안에 둔다: "
          "그대로면 브리지 어디서도 빠지지 않는다",
          "the dividends payable are not carried separately on any sheet 13 line (source assembly tags). US filings usually "
          "keep them inside accrued expenses (line 35, working capital): as they stand, they are not deducted anywhere in "
          "the bridge")),
    _O(_L("미지급배당이 13번 브리지 차감 행에 따로 실렸는지 보지 못했다",
          "it was not checked whether the dividends payable are carried separately on a sheet 13 bridge deduction line")),
    # the source assembly carries the tag on a bridge deduction line
    _O(_L("미지급배당이 13번 ", "the dividends payable sit separately on sheet 13 line "), _V(r"\d+"),
       _L(" 에 따로 실렸다(문턱 미지급배당차감행)", " (a bridge deduction line in `사이자본거래문턱.미지급배당차감행`)")),
    # 사이자본거래.가정자리: a person moved the F dividends payable to a deduction line (42, 52) in the assumptions file
    _O(_L("가정 ", "the assumptions file shows the dividends payable moved to sheet 13 "),
       _V(_ASM_ROW + r"(?: · " + _ASM_ROW + r")*", lambda x: _tr_asm_rows(x)),
       _L(" 에 미지급배당을 옮긴 흔적(원천근거 · 원천 조립)이 있다", " (a trace in the source evidence or the source assembly)"),
       _O(_L(". 브리지에서 빠지는 몫 ", ". The amount deducted in the bridge, "), _V(_NUM),
          _L(" 이 F 미지급배당과 맞는다(사람이 옮긴 자리)", ", matches the dividends payable at F (placed by a person)")),
       _O(_L(". 그러나 브리지에서 빠지는 몫 ", ". However, the amount deducted in the bridge, "), _V(_NUM),
          _L(" 이 F 미지급배당 ", ", differs from the dividends payable at F, "), _V(_NUM), _L(" 와 ", ", by "), _V(_NUM),
          _L(" 차이 난다(", " ("),
          _O(_L("모자란 몫이 운전자본 행에 남으면 그만큼은 어디서도 빠지지 않는다",
                "a shortfall left on a working capital line is not deducted anywhere")),
          _O(_L("차감 행에 미지급배당 밖의 몫이 섞였는지 본다",
                "check whether the deduction line holds amounts other than the dividends payable")),
          _L(")", ")"), _OTHER_ROWS,
          _L(". 차감 행의 값 · 계정 분류를 고치거나 남은 몫의 지급 현금을 133 에 적는 것은 사람이 정한다",
             ". A person decides whether to correct the value or the account class of the deduction line, or to enter the cash "
             "paid for the remaining amount on line 133"))),
    # 사이자본거래._자리붙임: the assumptions file was read and shows no trace on the deduction lines
    _O(_L(". 가정 13번 ", ". The source evidence of sheet 13 lines "), _V(r"\d+(?: · \d+)*", lambda x: x.replace(" · ", ", ")),
       _L(" 원천근거에도 미지급배당을 옮긴 흔적이 없다", " in the assumptions file shows no trace of moved dividends payable either")),
    _OTHER_ROWS,
]
# the head of a dividend verdict (사이자본거래._T판정 머리)
_DIV_HEAD = [
    _O(_L("(F, T] 결정 ", "(F, T] declaration "), _V(_DATE)),
    _O(_L("결정일 ", "declared "), _V(_DATE), _L(" ≤ 재무기준일 이나 ", " on or before the financial date, but "), *_F_PAYABLE,
       _L(": (F, T] 에 빠질 몫", ": an amount that leaves in (F, T]")),
    _O(_L("결정일 미기재 · 공시일 ", "declaration date not stated, filed "), _V(_DATE),
       _L(" ≤ 재무기준일 이나 ", " on or before the financial date, but "), *_F_PAYABLE,
       _L(": (F, T] 에 빠질 몫", ": an amount that leaves in (F, T]")),
    _O(_L("결정일을 원문에서 못 읽었으나 ", "declaration date not read from the original, but "), *_F_PAYABLE,
       _L(": 선언이 언제든 F 재무상태표에 없다", ": whenever it was declared, it is not on the F balance sheet")),
]
# 사이자본거래._미국배당사건: the declared total added for reference
_DIV_TOTAL = _O(_L(" (선언 총액 참고: 주당 ", " (declared total for reference: "), _V(_NUM, "{} per share"), _L(" × 주식수 ", " × shares "),
                _V(_NUM), _L(" = ", " = "), _V(_NUM), _L(")", ")"))


def _tr_div_verdict(s: str) -> str:
    """A dividend verdict that reflects the dividend (사이자본거래._T판정), e.g. `(F, T] 결정 D · 지급 D ≤ T`."""
    out = []
    for p in s.split(" · "):
        m = re.fullmatch(r"\(F, T\] 결정 (\S+)", p)
        if m:
            out.append(f"(F, T] declaration {m.group(1)}")
            continue
        m = re.fullmatch(r"지급 (\S+) ≤ T", p)
        if m:
            out.append(f"payment {m.group(1)} on or before T")
            continue
        m = re.fullmatch(r"배당기준일 (\S+) ≤ T: T 주가는 배당락 뒤다\(뺀다\)", p)
        if m:
            out.append(f"record date {m.group(1)} on or before T: the T price is ex-dividend (deducted)")
            continue
        out.append(p)
    return "; ".join(out)
# 사이자본거래.매입요약: one summary piece put first in the line 132 and 135 reason
# when an (F, T] ASR settlement candidate and an unverifiable regular repurchase stand together
_SUM_ASR = [_L("ASR 정산 후보 ", "ASR settlement candidate "), _V(r".+?(?= 약 | 약$|\s?$)"), _L(" 약 ", ", about "), _V(_NUM, "{} shares"),
            _L("주(", " received ("), _V(r"\S+", _form_en), _L(" ", " "), _V(r"[^,\s]+"), _L(", 135 후보", ", line 135 candidate"),
            _O(_L(", 현금 없음", ", no cash in the sentence")), _O(_L(", 현금 ", ", settlement cash "), _V(_NUM), _L(" USD", " USD")),
            _L(")", ")")]
CAPTX_SUMMARY = [_L("요약: ", "Summary: ")] + _SUM_ASR + [_O(_L(" · ", "; "), *_SUM_ASR), _O(_L(" · ", "; "), *_SUM_ASR)] + [
    _L(" · 정기 매입 이어짐 후보(", "; regular repurchases may have continued ("),
    _O(_V(r"[^\s가-힣]+?(?= 표|\s?$)"), _L(" 표 F 직전 줄 「", ' repurchase table, last row before F: "'), _V(r"[^」]*"), _L("」", '"')),
    _O(_L(", ", ", ")),
    _O(_L("XBRL 분기 매입 ", "XBRL quarterly repurchases in "), _V(_NUM, "{} quarters"), _L("번, 직전 분기 ", ", last quarter "),
       _V(_NUM), _L(" USD", " USD")),
    _O(_L(", ", ", ")),
    _O(_L("표지 주식수 감소 ", "cover share count down: "), _V(_NUM), _L(" 대 ", " against "), _V(_NUM), _L("", " at F")),
    _L(")", ")"), _L(". 둘 다 132 · 135 에 사람이 확인해 적는다", ". A person checks both and enters lines 132 and 135")]

CAPTX_REASONS = [
    CAPTX_SUMMARY,
    # 사이자본거래.py 미국모으기: regular dividend history in XBRL, no (F, T] declaration found
    [_L("확인 불가: XBRL 에 정기 배당 이력(분기 ", "Unverifiable: XBRL shows a regular dividend history ("), _V(r"\d+", "{} quarters"),
     _L(" 번, 끝 ", ", last "), _V(_DATE),
     _L(")이 있는데 (F, T] 배당 선언을 8-K · 정기보고서에서 찾지 못했다(보도자료로만 낼 수 있다). ",
        ") but no (F, T] dividend declaration was found in 8-Ks or periodic reports (it may be announced by press release only). "),
     _L("사람이 회사 발표로 선언일 · 기준일 · 지급일 · 총액을 적는다.",
        "Enter the declaration, record and payment dates and the total from the company announcement."),
     _O(_L(" F 미지급배당 ", " The dividends payable at F, "), _V(_NUM), _L("(", " ("), _V(_TAG), _L(" · ", ", "), _V(_DATE),
        _L(")은 F 앞에 선언한 몫이다. ", "), were declared before F. "), *_div_place(True),
        _O(_L(": 브리지에서 빠지므로 133 에 다시 넣지 않는다(F 뒤 새 선언 몫만 133 에 적는다).",
              ": they are deducted in the bridge, so they are not entered again on line 133 (only a new declaration after F "
              "goes on line 133).")),
        _O(_L(". 그 몫을 13번 브리지 차감 행(", ". Either move that amount to a sheet 13 bridge deduction line ("),
           _V(r"\d+(?: · \d+)*", lambda x: x.replace(" · ", " or ")),
           _L(")으로 가르고 133 에 넣지 않거나, 운전자본에 남기면 그 지급 현금을 133 에 더한다(F 뒤 새 선언 몫과 따로, 사람이 정한다).",
              ") and leave it off line 133, or, if it stays in working capital, add the cash paid to line 133 (apart from any "
              "new declaration after F; a person decides)."))),
     _L(" ", " "),
     _L("추정(참고, 값으로 넣지 않음): ", "Estimate (reference only, not entered as a value): "),
     _L("직전 분기 주당 ", "latest quarter "), _V(_NUM), _L(" USD(", " USD per share ("), _V(_TAG), _L(" · ", ", quarter ended "),
     _V(_DATE), _L(" 분기)", ")"),
     _O(_L(" · 재무기준일 미지급배당 ", "; dividends payable at the financial date "), _V(_NUM), _L(" USD(", " USD ("), _V(_TAG),
        _L(" · ", ", "), _V(_DATE), _L(": 직전 선언 1회 총액에 가깝다)", "; close to one declared total)")),
     _O(_L(" · 표지 주식수 ", "; cover share count "), _V(_NUM), _L("주(", " shares ("), _V(_DATE), _L(" · ", ", "),
        _V(_COVER_SRC, _tr_cover_src), _L(")", ")"))],
    # regular share repurchases or a fall in the cover share count, no (F, T] repurchase established
    [_L("확인 불가: 자기주식 매입이 (F, T] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 못했다. 근거: ",
        "Unverifiable: share repurchases may have continued in (F, T], but the amount and the share count could not be "
        "established from filings. Basis: "),
     *_BASIS_BUY,
     _L(". 사람이 회사 발표 · 다음 10-Q Part II Item 2 월별 매입 표로 132 · 135 를 적는다(직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)",
        ". Enter lines 132 and 135 from the company announcement or the monthly repurchase table in Part II Item 2 of the "
        "next 10-Q (the latest quarter's value is a reference for an estimate only, not entered as a value)")],
    # regular share issues (exercises, ESPP, treasury reissues) or a rise in the cover share count
    [_L("확인 불가: 주식 보상 행사 · ESPP · 자기주식 재발행 같은 주식 발행이 (F, T] 에도 이어졌을 수 있는데 금액 · 주식수를 공시에서 세우지 못했다. 근거: ",
        "Unverifiable: share issues such as stock award exercises, ESPP purchases and treasury share reissues may have "
        "continued in (F, T], but the amount and the share count could not be established from filings. Basis: "),
     *_BASIS_ISSUE,
     _L(". 사람이 다음 10-Q 현금흐름표 · 자본변동표(또는 Form 4)로 131 · 134 를 적는다(현금 없는 RSU 가득은 134 만, "
        "직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)",
        ". Enter lines 131 and 134 from the cash flow statement and the statement of equity in the next 10-Q (or Form 4) "
        "(RSU vesting without cash goes to line 134 only; the latest quarter's value is a reference for an estimate only, "
        "not entered as a value)")],
    # the same reason when an ATM equity sales program was read (" · ATM 판매" in the list of issues)
    [_L("확인 불가: 주식 보상 행사 · ESPP · 자기주식 재발행 · ATM 판매 같은 주식 발행이 (F, T] 에도 이어졌을 수 있는데 금액 · 주식수를 공시에서 세우지 못했다. 근거: ",
        "Unverifiable: share issues such as stock award exercises, ESPP purchases, treasury share reissues and ATM sales may have "
        "continued in (F, T], but the amount and the share count could not be established from filings. Basis: "),
     *_BASIS_ISSUE,
     _L(". 사람이 다음 10-Q 현금흐름표 · 자본변동표(또는 Form 4)로 131 · 134 를 적는다(현금 없는 RSU 가득은 134 만, "
        "직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)",
        ". Enter lines 131 and 134 from the cash flow statement and the statement of equity in the next 10-Q (or Form 4) "
        "(RSU vesting without cash goes to line 134 only; the latest quarter's value is a reference for an estimate only, "
        "not entered as a value)")],
    # an ASR final settlement read in (F, T], put before the regular repurchase reason
    [_L("확인 불가: (F, T] ASR 정산 후보(", "Unverifiable: (F, T] ASR settlement candidate ("), _V(r"\S+", _form_en),
     _L(" ", " "), _V(r"[^,\s]+"), _L(", ", ", "), _V(r"[^)]+"),
     _L("): 약 ", "): about "), _V(_NUM, "{} shares"), _L("주 수령(135 후보), ", " received (line 135 candidate), "),
     _O(_L("문장의 정산 현금 ", "settlement cash in the sentence "), _V(_NUM), _L(" USD", " USD")),
     _O(_L("문장에 현금 없음(선지급이 F 전이면 132 밖)",
           "no cash in the sentence (a prepayment before F is outside line 132)")),
     _L(". 사람이 확인해 132 · 135 를 적는다: 「", '. A person checks it and enters lines 132 and 135: "'),
     _V(r"[^」]*"), _L("」", '"')],
    [_L("확인 불가: 8-K 원문을 읽지 못했다(", "Unverifiable: the 8-K original could not be read ("),
     _V(r"[^)]*", lambda x: "no text" if x == "글 없음" else x), _L(")", ")")],
    [_L("확인 불가: ", "Unverifiable: the "), _V(r"\S+", "{} original could not be read ("), _L(" 원문을 읽지 못했다(", ""),
     _V(r"[^)]*", lambda x: "no text" if x == "글 없음" else x),
     _L("): 후속사건 주석 · 배당 선언을 사람이 본다", "); review the subsequent-events note and dividend declarations by hand")],
    [_L("확인 불가: ", "Unverifiable: "), _V(r"[가-힣]+", lambda x: "%s-type text" % _EVENT_KIND_EN.get(x, x)),
     _L(" 꼴 글이 (F, T] 를 가리키는데 금액 · 주식수를 세우지 못했다",
        " points to (F, T] but the amount and the share count could not be established"),
     _O(_L("(후속사건 주석)", " (subsequent-events note)")),
     # an authorization used up after F gives a repurchase candidate as text only
     _O(_L(". 후보(참고, 값으로 넣지 않음): 한도 총액 ", ". Candidate (reference only, not entered as a value): an authorization of "),
        _V(_NUM), _L(" USD 를 ", " USD was used up in "), _V(r"[A-Za-z]+"), _L(" ", " "), _V(r"\d{4}"),
        _L(" 에 소진했다 · F 까지 누계 매입 ", "; repurchases up to F were "), _V(_NUM), _L(" USD(", " USD ("), _V(_TAG),
        _L(" ", ", "), _V(_DATE), _L(" ~ ", " to "), _V(_DATE), _L(")라 (F, T] 매입은 약 ", "), so (F, T] repurchases may be about "),
        _V(_NUM), _L(" USD 일 수 있다. ", " USD. "),
        _L("한도가 누계 시작 앞에 이미 쓰였으면 맞지 않는다. ",
           "This does not hold if part of the authorization was used before the year-to-date period began. "),
        _L("사람이 다음 10-Q · 매입 표로 132 · 135 를 적는다",
           "A person enters lines 132 and 135 from the next 10-Q and its repurchase table")),
     _L(": 「", ': "'), _V(r"[^」]*"), _L("」", '"')],
    [_L("확인 불가: 주당 ", "Unverifiable: "), _V(_NUM, "{} USD per share was read but there is no cover share count"),
     _L(" 달러는 읽었으나 표지 주식수가 없다(총액을 못 셈)", " (total not computed)")],
    [_L("확인 불가: 같은 배당을 ", "Unverifiable: "), _V(r"\S+"), _L(" 와 ", " and "), _V(r"\S+"),
     _L(" 가 다르게 적었다(사람이 원문으로)", " state the same dividend differently (check the originals by hand)")],
    [_L("확인 불가: 8-K Item 3.02(미등록 지분 매각): 수량 · 금액을 사람이 원문으로 적는다",
        "Unverifiable: 8-K Item 3.02 (unregistered sale of equity): enter the quantity and the amount from the original by hand")],
    [_L("확인 불가: SEC_CONTACT_EMAIL 이 없고 _raw/submissions.json 도 없다",
        "Unverifiable: no SEC_CONTACT_EMAIL and no _raw/submissions.json")],
    # dividend dates and fetch failures (사이자본거래.py, shared by the US and Korean paths)
    [_L("확인 불가: 지급 예정일 · 배당기준일을 둘 다 원문에서 못 읽었다",
        "Unverifiable: neither the payment date nor the record date could be read from the original")],
    [_L("확인 불가: 이사회결의일(결정일)을 원문에서 못 읽었다",
        "Unverifiable: the board resolution (declaration) date could not be read from the original")],
    [_L("확인 불가: 원문을 받지 못했다(받기 실패 · 오프라인 · 한도)",
        "Unverifiable: the original could not be downloaded (download failure, offline or rate limit)")],
    [_L("확인 불가: 원문 읽기 오류 ", "Unverifiable: error reading the original ("), _V(r"\w+", "{}"), _L(": ", "): "),
     _V(r".+", "{}")],
    [_L("확인 불가: submissions 를 못 읽었다", "Unverifiable: the SEC submissions list could not be read")],
    [_L("확인 불가: 배당금총액을 원문 표에서 못 읽었다", "Unverifiable: the total dividend could not be read from the filing table")],
    # per-share dividend with no usable share count (dei cover, inline cover and us-gaap shares outstanding all tried)
    [_L("확인 불가: 표지 주식수 못 읽음. 주당 ", "Unverifiable: no cover share count. "), _V(_NUM, "{} USD per share was read, but"),
     _L(" 달러는 읽었으나 companyfacts dei · 정기보고서 인라인 표지 · us-gaap 발행주식수에서 쓸 만한 주식수를 못 찾아 총액을 못 셈"
        "(사람이 기준일 주식수로 133 을 적는다)",
        " no usable share count was found in the companyfacts dei cover, the inline cover of periodic reports or the us-gaap "
        "shares outstanding, so the total was not computed (enter line 133 with the share count at the record date)")],
    # 424B offering documents filed in (F, T]
    [_L("확인 불가: ", "Unverifiable: the "), _V(r"\S+", "{} offering document could not be read ("),
     _L(" 공모 서류 원문을 읽지 못했다(", ""),
     _V(r"받아 둔 원문 없음\(오프라인 · 연락처 없음\)|[^)]*", _tr_offer_unread),
     _L("). 지분 공모인지 사채 공모인지 사람이 보고 131 · 134 를 적는다",
        "). Check by hand whether it is an equity or a debt offering and enter lines 131 and 134")],
    [_L("확인 불가: ", "Unverifiable: the first page of the "), _V(r"\S+", "{} offering document"),
     _L(" 공모 서류 첫 장이 지분 · 전환 공모 꼴이다(납입이 (F, T] 면 131 · 134 에 닿는다)",
        " reads as an equity or convertible offering (if it settled in (F, T], it reaches lines 131 and 134)"),
     _L(": 「", ': "'), _V(r"[^」]*"), _L("」", '"')],
    [_L("확인 불가: ", "Unverifiable: the first page of the "), _V(r"\S+", "{} offering document"),
     _L(" 공모 서류 첫 장에서 지분 · 사채를 가리지 못했다. 사람이 보고 131 · 134 를 적는다",
        " does not show whether it is an equity or a debt offering. Check by hand and enter lines 131 and 134")],
    # the 424B cover title and offering sentence name the security (equity stays unverifiable)
    [_L("확인 불가: ", "Unverifiable: the cover of the "), _V(r"\S+", "{} offering document"),
     _L(" 표지가 지분 · 전환 증권(", " offers equity or convertible securities ("),
     _V(r"[^()]*?(?= · 통화 |\)을 판다)|[^()]*$"),
     _O(_L(" · 통화 ", "; currency "), _V(r"[^()]*?(?=\)을 판다)|[^()]*$")),
     _L(")을 판다(납입이 (F, T] 면 131 · 134 에 닿는다)", ") (if it settled in (F, T], it reaches lines 131 and 134)"),
     _L(": 「", ': "'), _V(r"[^」]*"), _L("」", '"')],
    [_L("확인 불가: ", "Unverifiable: the cover of the "), _V(r"\S+", "{} offering document"),
     _L(" 표지에서 증권 종류(사채 · 지분)를 가리지 못했다. 사람이 보고 131 · 134 를 적는다",
        " does not show the kind of security (debt or equity). Check by hand and enter lines 131 and 134"),
     _L(": 「", ': "'), _V(r"[^」]*"), _L("」", '"')],
    # US dividend verdicts that read the F balance sheet dividends payable (사이자본거래.배당판정 with F미지급)
    [_L("확인 불가: ", "Unverifiable: "), *_DIV_HEAD,
     _L(" · 지급 ", "; payment "), _V(_DATE),
     _L(" 는 T 뒤인데 배당기준일을 원문에서 못 읽었다(기준일이 T 앞이면 T 주가는 배당락 뒤라 뺀다). 사람이 회사 발표로 배당기준일을 보고 133 을 적는다",
        " is after T, but the record date could not be read from the original (if the record date is before T, the T price is "
        "ex-dividend, so the dividend is deducted). Enter line 133 after checking the record date in the company announcement"),
     _DIV_TOTAL],
    [_L("확인 불가: ", "Unverifiable: "), *_DIV_HEAD,
     _L(" · 지급 예정일 · 배당기준일을 둘 다 원문에서 못 읽었다", "; neither the payment date nor the record date could be read from the original"),
     _DIV_TOTAL],
    [_L("확인 불가: ", "Unverifiable: "), _O(_L("결정일 ", "declared "), _V(_DATE)),
     _O(_L("결정일 미기재 · 공시일 ", "declaration date not stated, filed "), _V(_DATE)),
     _L(" ≤ 재무기준일 · 지급이 F 뒤 · ", " on or before the financial date; paid after F; "), *_F_PAYABLE,
     _L(". F 재무상태표가 이 배당을 품는지 판정하지 못했다(사람이 F 재무상태표 · 다음 10-Q 로 133 을 적는다)",
        ". Could not judge whether the F balance sheet carries this dividend (enter line 133 from the F balance sheet and the "
        "next 10-Q)"),
     _DIV_TOTAL],
    # the F dividends payable is not on a bridge deduction line (often inside accrued expenses, line 35)
    [_L("확인 불가: ", "Unverifiable: "), _O(_L("결정일 ", "declared "), _V(_DATE)),
     _O(_L("결정일 미기재 · 공시일 ", "declaration date not stated, filed "), _V(_DATE)),
     _L(" ≤ 재무기준일 · 지급이 F 뒤 · ", " on or before the financial date; paid after F; "), *_F_PAYABLE,
     _L(" 이나 ", ", but "), *_DIV_PLACE,
     _L(". 사람이 미지급배당 몫을 13번 브리지 차감 행(42 따위)으로 가르고 133 을 「없음 확인」 으로 닫거나, 운전자본에 남기면 133 에 지급 현금을 적는다",
        '. Move the dividends payable amount to a sheet 13 bridge deduction line (42 or similar) and close line 133 with '
        '"Confirmed none", or, if it stays in working capital, enter the cash paid on line 133'),
     _DIV_TOTAL],
    [_L("확인 불가: 결정일(선언일)을 원문에서 못 읽었다(공시일 ", "Unverifiable: the declaration date could not be read from the "
                                                       "original (the filing date "),
     _V(_DATE + r"|\?"), _L(" 는 선언일이 아니다) · ", " is not the declaration date); "), *_F_PAYABLE, _L(". ", ". "), *_div_place(True),
     _L(". 선언이 F 뒤면 (F, T] 판정이고, F 앞이어도 미지급배당 몫을 13번 브리지 차감 행(42 따위)으로 가르지 않으면 133 에 지급 현금을 적는다"
        "(사람이 회사 발표로 선언일을 본다)",
        ". If it was declared after F, it is judged for (F, T]; if declared before F, enter the cash paid on line 133 unless "
        "the dividends payable amount is moved to a sheet 13 bridge deduction line (42 or similar) (check the declaration "
        "date in the company announcement)"),
     _DIV_TOTAL],
    [_L("확인 불가: 결정일(선언일)을 원문에서 못 읽었다(공시일 ", "Unverifiable: the declaration date could not be read from the "
                                                       "original (the filing date "),
     _V(_DATE + r"|\?"), _L(" 는 선언일이 아니다) · ", " is not the declaration date); "), *_F_PAYABLE,
     _L(". 선언이 F 앞이면 F 미지급배당", ". If it was declared before F, it is an F dividend payable"),
     _O(_L("(", " ("), *_DIV_PLACE,
        _L(": 브리지에서 빠지므로 133 에 넣지 않는다)", ": it is deducted in the bridge, so it is not entered on line 133)")),
     _L(", F 뒤면 (F, T] 판정이다(사람이 회사 발표로 선언일을 보고 133 을 적는다)",
        "; if after F, it is judged for (F, T] (enter line 133 after checking the declaration date in the company announcement)"),
     _DIV_TOTAL],
    # a conditional dividend pre-announcement (사이자본거래._증액배당읽기, "contingent upon formal declaration")
    [_L("확인 불가: 조건부 예고다(정식 선언 예정 ", "Unverifiable: a conditional pre-announcement (formal declaration expected "),
     _V(r"\d{4}-\d{2}|\?"),
     _L(", 이사회 정식 선언을 공시에서 확인하지 못했다). 선언됐다면 ",
        "; the board's formal declaration was not found in filings). If declared: "),
     _V(r".+?(?=: 주당 )", _tr_div_verdict), _L(": 주당 ", ": "), _V(_NUM, "{} USD per share"), _L(" 달러", ""),
     _O(_L(" × 주식수 ", " × shares "), _V(_NUM), _L(" = ", " = "), _V(_NUM), _L("(참고)", " (reference)")),
     _L(". 사람이 회사 발표로 정식 선언을 보고 133 을 적는다",
        ". Enter line 133 after checking the formal declaration in the company announcement")],
    # US repurchase sentences in periodic reports and 8-Ks (사이자본거래._미국매입사건)
    [_L("확인 불가: 원문 문장은 ", "Unverifiable: the filing sentence states repurchases from "), _V(_DATE), _L(" ~ ", " to "),
     _V(_DATE), _L(" 매입 ", ": "), _V(_NUM, "{} shares"), _L("주 · ", ", "), _V(_NUM),
     _L(" USD 를 적었다(읽음). ", " USD (read). No repurchases after "), _V(_DATE),
     _L(" 뒤 평가기준일 ", " up to the valuation date "), _V(_DATE),
     _L(" 까지 매입은 공시에서 찾지 못했다. 사람이 회사 발표 · 다음 10-Q Part II Item 2 월별 표로 둘을 더해 132 · 135 를 적는다",
        " were found in filings. Add the two from the company announcement or the monthly table in Part II Item 2 of the next "
        "10-Q and enter lines 132 and 135"),
     _O(_L(" · 참고: XBRL ", "; reference: XBRL "), _V(_TAG), _L(" 직전 분기 ", " latest quarter "), _V(_NUM), _L(" USD", " USD")),
     _L(": 「", ': "'), _V(r"[^」]*"), _L("」", '"')],
    [_L("확인 불가: 매입 프로그램 누적 매입액 ", "Unverifiable: a cumulative repurchase program amount of "), _V(_NUM),
     _L(" USD(공시일 ", " USD (as of the filing date "), _V(_DATE),
     _L(" 기준)를 읽었다. (F, T] 매입은 이 누적에서 재무기준일 누적(직전 10-K · 10-Q Part II 매입 표의 남은 한도로 셈)을 뺀 값과 "
        "공시일 뒤 매입의 합이다. 사람이 그렇게 132 · 135 를 적는다",
        ") was read. (F, T] repurchases are this amount less the cumulative amount at the financial date (computed from the "
        "remaining authorization in the Part II repurchase table of the latest 10-K or 10-Q), plus repurchases after the "
        "filing date. Enter lines 132 and 135 that way"),
     _O(_L(" · 참고: XBRL ", "; reference: XBRL "), _V(_TAG), _L(" 직전 분기 ", " latest quarter "), _V(_NUM), _L(" USD", " USD")),
     _L(": 「", ': "'), _V(r"[^」]*"), _L("」", '"')],
]


# 사이자본거래.자리머리: the head the kit puts first in the line 133 blank reason (US runs), so that the placement of the
# dividends payable at F survives the 300-character cut of the evidence cell. One fixed form per placement state; the
# variable parts are amounts, a tag, a date and line numbers
def _rows_en(x: str) -> str:
    rows = x.split(" · ")
    return ("line " if len(rows) == 1 else "lines ") + (rows[0] if len(rows) == 1 else ", ".join(rows[:-1]) + " and " + rows[-1])


_ROWS = r"\d+(?: · \d+)*"
_HEAD_PAYABLE = [_L("F 미지급배당 ", "the dividends payable at F, "), _V(_NUM), _L("(", " ("), _V(_TAG), _L(" · ", ", "),
                 _V(_DATE), _L(")", ")")]
_HEAD_DECIDE = _L("차감 행으로 가를지 133 에 지급 현금을 더할지 사람이 정한다",
                  "A person decides whether to move them to a deduction line or to add the cash paid to line 133")


def _head(state_ko, state_en, *frags):
    return [_L("미지급배당 자리 「%s」: " % state_ko, 'Placement of the dividends payable "%s": ' % state_en), *frags]


CAPTX_REASONS += [
    _head("모름", "unknown",
          _L("F 재무상태표 미지급배당을 읽지 못했다(companyfacts 없음). 133 은 사람이 F 재무상태표 · 다음 10-Q 로 정한다",
             "the dividends payable on the F balance sheet were not read (no companyfacts). A person sets line 133 from the "
             "F balance sheet and the next 10-Q")),
    # no dividends payable tag at F, but the prior annual report carried one
    _head("F 태그 없음", "no tag at F",
          _L("F 재무상태표에 미지급배당 태그가 없으나 앞 공시 ",
             "the F balance sheet has no dividends payable tag, but the earlier filing carries "), _V(_TAG), _L(" ", " at "),
          _V(_DATE), _L(" 에 ", ", "), _V(_NUM),
          _L(" 이 있다(분기에는 기타 유동부채 안에 두는 회사로 보인다). F 잔액은 0 이 아니다. 그 몫을 13번 브리지 차감 행(",
             " (the company appears to keep it in other current liabilities in quarters). The balance at F is not 0. A person "
             "decides whether to move it to a sheet 13 bridge deduction line ("),
          _V(_ROWS, lambda x: x.replace(" · ", ", ")),
          _L(")으로 가를지, 운전자본에 남기고 133 에 F 뒤 지급 현금(F 앞 선언 몫 포함)을 적을지 사람이 정한다",
             ") or to leave it in working capital and enter on line 133 the cash paid after F (including dividends declared "
             "before F)")),
    # no dividends payable tag at F and no earlier value, but the 10-Q note at F says the declared dividend sits in a
    # liability line (사이자본거래 `미지급배당원문꼴`)
    _head("F 태그 없음", "no tag at F",
          _L("F 재무상태표에 미지급배당 태그가 없으나 ", "the F balance sheet has no dividends payable tag, but the "),
          _V(r"[\w/-]+"), _L("(기간 끝 ", " note (period ended "), _V(_DATE + r"|None"), _L(", ", ", accession "),
          _V(r"\d{10}-\d{2}-\d{6}|None"), _L(") 주석이 「", ') says "'), _V(r"[^」가-힣]+"),
          _L("」 라고 적는다. F 잔액은 0 이 아니다(기타 유동부채 안). 그 금액(같은 주석의 선언 배당 표)을 13번 브리지 차감 행(",
             '". The balance at F is not 0 (it sits in other current liabilities). A person decides whether to move that '
             "amount (from the declared dividend table of the same note) to a sheet 13 bridge deduction line ("),
          _V(_ROWS, lambda x: x.replace(" · ", ", ")),
          _L(")으로 가를지, 운전자본에 남기고 133 에 F 뒤 지급 현금(F 앞 선언 몫 포함)을 적을지 사람이 정한다",
             ") or to leave it in working capital and enter on line 133 the cash paid after F (including dividends declared "
             "before F)")),
    _head("F 잔액 없음", "no balance at F",
          _L("F 재무상태표에 미지급배당이 없다(", "the F balance sheet carries no dividends payable ("),
          _V(r"[A-Za-z][\w:-]*(?:/[A-Za-z][\w:-]*)*", lambda x: x.replace("/", " or ")),
          _L(" 가 F 에 없거나 0). 133 에는 F 뒤 선언 몫의 지급 현금만 적는다",
             " absent at F or 0). Line 133 takes only the cash paid for dividends declared after F")),
    _head("차감 행에 있음", "on a deduction line", *_HEAD_PAYABLE,
          _L("이 13번 ", ", are deducted in the bridge on sheet 13 "), _V(_ROWS, _rows_en),
          _L(" 에서 브리지 차감된다. 133 에 다시 넣지 않는다(F 뒤 새 선언 몫만 적는다)",
             ". They are not entered again on line 133 (only a new declaration after F is entered)")),
    _head("모자람", "short", *_HEAD_PAYABLE,
          _L(" 가운데 13번 ", ": the amount deducted in the bridge on sheet 13 "), _V(_ROWS, _rows_en),
          _L(" 에서 브리지 차감되는 몫 ", " is "), _V(_NUM), _L(", 남는 몫 ", ", and the remaining "), _V(_NUM),
          _L(": 어디서도 빠지지 않을 수 있다. 차감 행을 고칠지 133 에 지급 현금을 더할지 사람이 정한다",
             " may not be deducted anywhere. A person decides whether to correct the deduction line or to add the cash paid "
             "to line 133")),
    _head("넘침", "over",
          _L("13번 ", "the amount deducted in the bridge on sheet 13 "), _V(_ROWS, _rows_en),
          _L(" 에서 브리지 차감되는 몫 ", " is "), _V(_NUM), _L(", ", ", above "), *_HEAD_PAYABLE,
          _L(" 보다 많은 몫 ", " by "), _V(_NUM),
          _L(": 차감 행에 다른 몫이 섞였는지 사람이 본다",
             ". A person checks whether the deduction line holds other amounts")),
    _head("차감 행 밖", "outside the deduction lines", *_HEAD_PAYABLE,
          _L("이 13번 ", ", sit on sheet 13 "), _V(_ROWS, _rows_en),
          _L(" 에 실렸다(차감 행 ", " (outside the deduction "), _V(_ROWS, _rows_en),
          _L(" 밖). 운전자본에 남으면 어디서도 빠지지 않는다. ",
             "). If they stay in working capital, they are not deducted anywhere. "), _HEAD_DECIDE),
    _head("흔적 없음", "no trace", *_HEAD_PAYABLE,
          _L("이 13번 차감 행(", ", are not on a sheet 13 deduction line ("), _V(_ROWS, lambda x: x.replace(" · ", ", ")),
          _L(")에 없다(원천 조립 태그", "; source assembly tags"), _O(_L(" · 가정 원천근거", " and the assumptions source evidence")),
          _L("). 운전자본에 남으면 어디서도 빠지지 않는다. ",
             "). If they stay in working capital, they are not deducted anywhere. "), _HEAD_DECIDE),
    _head("모름", "unknown", *_HEAD_PAYABLE,
          _L("이 13번 어느 행에 있는지 보지 못했다. ", ": the sheet 13 line that carries them was not checked. "), _HEAD_DECIDE),
]


# 사이자본거래._우선주배당사건 and the XBRL history check: a preferred dividend
# declared in the same sentence as the common dividend, or a quarterly preferred dividend history with no declaration read
_PREF_BRANCH_EN = {"없음": "none", "시가차감": "market-value deduction", "부채성": "debt-like", "지분동등": "equity-equivalent",
                   "모름": "unknown"}
_PREF_BRANCH = _V(r"없음|시가차감|부채성|지분동등|모름|[^)]+", lambda x: _PREF_BRANCH_EN.get(x, x))
_PREF_ENGINE = _L("엔진은 우선주 배당을 따로 빼지 않는다(이월 다리는 131 · 132 · 133 만 본다)",
                  "The engine does not deduct preferred dividends separately (the roll-forward bridge reads only lines 131, "
                  "132 and 133)")
_PREF_BRANCHES_DECIDE = _L("이면 98 · 이자부부채가 이 배당을 품는지 보고 ",
                           ", a person checks whether line 98 or the interest-bearing debt covers this dividend and ")


def _tr_pref_verdict(x: str) -> str:
    """The date verdict inside a preferred dividend reason: a reflecting verdict of the common dividend, or the text of a
    verdict the tool could not settle (kept as is when no English template knows it)."""
    if not x:
        return x
    # a verdict the tool could not settle is the reason text of a common dividend without its "확인 불가: " head
    en = _tr_captx_reason("확인 불가: " + x, False)
    if en and en.startswith("Unverifiable: "):
        return en[len("Unverifiable: "):]
    out = []
    got = _run_frags(_DIV_HEAD, x, 0, out)
    if got is not None and 0 < got[0] < len(x) and x.startswith(" · ", got[0]):
        return "".join(out) + "; " + _tr_div_verdict(x[got[0] + 3:])
    if got is not None and got[0] == len(x) and out:
        return "".join(out)
    return _tr_div_verdict(x)


def _tr_pref_verdict_cut(x: str) -> str:
    """The same verdict when the evidence cell cut ends inside it: whole parts in English, the cut part left out, then
    "..." (the template below ends at the cut, so the caller does not add it)."""
    parts = x.split(" · ")
    done = [_tr_pref_verdict(p) for p in parts[:-1]]
    last = _tr_pref_verdict(parts[-1])
    if not KO_RE.search(last):
        done.append(last)
    return "; ".join(done) + "..."


# a preferred dividend XBRL history shorter than the regular threshold (`우선주배당최소분기`) is still
# reported, marked as short
_PREF_SHORT = _O(_L(", 정기 문턱 ", "; fewer than the regular threshold of "), _V(r"\d+", "{} quarters"), _L(" 분기 미만", ""))
_PREF_SHORT_NOTE = _O(_L(", 정기 문턱 ", "; fewer than the regular threshold of "), _V(r"\d+", "{} quarters"),
                      _L(" 분기 미만: 새로 낸 우선주일 수 있다", ": the preferred stock may be newly issued"))

_PREF_HEAD = [
    _L("확인 불가: 우선주 배당. ", "Unverifiable: preferred dividend. "),
    _L("같은 선언 문장이 우선주에도 배당을 준다(주당 ",
       "The same declaration sentence also pays a dividend on preferred stock (sentence read as "), _V(_NUM, "{} USD per share"),
    _L(" 달러로 읽은 문장). 8-K 에 우선주 주식수가 없어 우선주 몫 총액을 세우지 못했다",
       "). The 8-K gives no preferred share count, so the preferred total could not be set"),
    _O(_L("(보통주 몫만 133 에 더했다)", " (only the common share amount was added to line 133)")),
    _O(_L("(보통주 배당이 아니라 133 에 더하지 않았다)", " (not a common dividend, so nothing was added to line 133)")),
    _L(". 날짜 판정: ", ". Date verdict: ")]

CAPTX_REASONS += [
    [*_PREF_HEAD,
     _V(r".+?(?=\. 참고\(값으로 넣지 않음\):)", _tr_pref_verdict),
     _L(". 참고(값으로 넣지 않음): ", ". Reference (not entered as a value): "),
     _O(_L("XBRL ", "XBRL "), _V(_TAG), _L(" 직전 분기 ", " latest quarter "), _V(_NUM), _L(" USD(", " USD (quarter ended "),
        _V(_DATE), _L(" 분기, 분기 ", ", "), _V(r"\d+", "{} quarters"), _L("번", ""), _PREF_SHORT_NOTE, _L(")", ")")),
     _O(_L("XBRL 우선주 배당 분기 이력 없음(문턱 우선주배당태그)",
           "no quarterly preferred dividend history in XBRL (none of the preferred dividend tags in the thresholds)")),
     _L(". ", ". "), _PREF_ENGINE,
     _L(". 가치조정.우선주 「지분동등」(보통주 환산 수를 956 에)이면 이 배당도 133 에 더한다. 「시가차감」 · 「부채성」 · 「없음」 ",
        ". If `구조.가치조정.우선주` is equity-equivalent (as-converted common shares on line 956), this dividend is also added to "
        "line 133. If it is market-value deduction, debt-like or none"),
     _PREF_BRANCHES_DECIDE,
     _L("133 에 더할지 사람이 정한다(지금 갈래: ", "decides whether to add it to line 133 (current branch: "), _PREF_BRANCH,
     _L(")", ")")],
    [_L("확인 불가: 우선주 배당. ", "Unverifiable: preferred dividend. "), _L("XBRL ", "XBRL "), _V(_TAG),
     _L(" 에 우선주 배당 분기 이력(분기 ", " shows a quarterly preferred dividend history ("), _V(r"\d+", "{} quarters"),
     _L("번, 직전 분기 ", ", latest quarter "), _V(_NUM), _L(" USD, 끝 ", " USD, last "), _V(_DATE), _PREF_SHORT,
     _L(")이 있는데 (F, T] 배당 선언 문장에서 우선주 몫을 읽지 못했다(8-K · 정기보고서). ",
        "), but no preferred amount was read from an (F, T] dividend declaration (8-Ks and periodic reports). "),
     _L("사람이 회사 발표로 우선주 배당의 선언일 · 기준일 · 지급일 · 총액을 본다. ",
        "A person reads the declaration, record and payment dates and the total of the preferred dividend from the company "
        "announcement. "), _PREF_ENGINE,
     _L(". 가치조정.우선주 「지분동등」 이면 133 에 더하고, 「시가차감」 · 「부채성」 · 「없음」 ",
        ". If `구조.가치조정.우선주` is equity-equivalent, it is added to line 133. If it is market-value deduction, debt-like "
        "or none"), _PREF_BRANCHES_DECIDE,
     _L("사람이 정한다(지금 갈래: ", "decides (current branch: "), _PREF_BRANCH,
     _L("). 직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다", "). The latest quarter amount is an estimate for reference only and is "
        "not entered as a value")],
    # the evidence cell cut (300 or 160 characters) ends inside the date verdict
    [*_PREF_HEAD, _V(r"(?:(?!\. 참고\(값으로 넣지 않음\):).)+$", _tr_pref_verdict_cut)],
]


# 사이자본거래.이력요약: the preferred dividend XBRL history of an unverifiable dividend, put as its own
# piece right after the placement head of the line 133 reason so that the 300-character cut keeps it
_HIST_ONE = [_V(_TAG), _L(" 직전 분기 ", " latest quarter "), _V(_NUM), _L(" USD(", " USD (quarter ended "), _V(_DATE),
             _L(", 분기 ", ", "), _V(r"\d+", "{} quarters"), _L("번", ""), _O(_L(", 짧은 이력", ", short history")), _L(")", ")")]
CAPTX_REASONS += [
    [_L("이력 참고(값으로 넣지 않음): 우선주 배당 XBRL ",
        "History for reference (not entered as a value): preferred dividend XBRL "),
     *_HIST_ONE, _O(_L(" · ", "; "), *_HIST_ONE), _O(_L(" · ", "; "), *_HIST_ONE)],
]


def _cut_tail(s: str, pos: int, out: list):
    """The 300-character cut can end inside a value (`(끝 20` of a date, `1,048,` of a number,
    an open bracket). When what is left of the text holds no Korean, it is the cut part of the value: it is kept as
    written and the reason ends there (the caller adds "..."). Returns (len(s), True), or None when Korean is left."""
    rest = s[pos:]
    if not rest.strip() or KO_RE.search(rest):
        return None
    out.append(rest.rstrip())
    return len(s), True


def _run_frags(frags, s: str, pos: int, out: list):
    """Match `frags` from `pos`. Returns (pos, cut): cut is True when `s` ended inside a fragment. None if no match."""
    for kind, ko, en in frags:
        if pos >= len(s) and kind != "O":
            return pos, True
        if kind == "L":
            if s.startswith(ko, pos):
                out.append(en)
                pos += len(ko)
            elif ko.startswith(s[pos:]):
                return len(s), True
            else:
                return _cut_tail(s, pos, out)
        elif kind == "V":
            m = ko.match(s, pos)
            if not m or m.end() == pos:
                return _cut_tail(s, pos, out)
            out.append(en(m.group(0)) if callable(en) else en.format(m.group(0)))
            pos = m.end()
        else:
            sub = []
            got = _run_frags(ko, s, pos, sub) if pos < len(s) else None
            if got is not None and got[0] > pos:
                out.extend(sub)
                pos = got[0]
                if got[1]:
                    return pos, True
    return pos, False


def _tr_captx_reason(piece: str, last: bool):
    """One unverified-event reason (`<accession> 확인 불가: …`) in English, or None."""
    piece = piece.strip()
    if last and re.fullmatch(r"\d[\d-]*", piece):
        return piece + "..."      # the evidence cell cut ends inside the accession number of the next reason
    # the accession number before the reason; the evidence cell cut may end inside "확인 불가" itself
    m = re.match(r"^(\S+)\s+(?=확인 불가|확(?:인(?: (?:불)?)?)?$)", piece)
    acc, body = (m.group(1), piece[m.end():]) if m else ("", piece)
    first = None
    for frags in CAPTX_REASONS:
        out = []
        got = _run_frags(frags, body, 0, out)
        if got is None or got[0] != len(body) or (got[1] and not last):
            continue
        en = "".join(out).rstrip() + ("..." if got[1] else "")
        en = (acc + " " + en) if acc else en
        # a cut piece can fit more than one template; take the first that leaves no Korean
        if not KO_RE.search(IDENT_RE.sub("", en)):
            return en
        first = first or en
    return first


def _tr_captx_reasons(s: str):
    """`reason / reason / …` (사이자본거래.줄합계 빈칸까닭) in English, or None when a reason is not known."""
    s = s.strip()
    cut_at_slash = bool(re.search(r"\s/$", s))     # the evidence cell cut ends right after a " / " separator
    if cut_at_slash:
        s = s[:-1].rstrip()
    pieces = [p for p in _split_top(s, " / ") if p.strip()]
    out = [_tr_captx_reason(p, i == len(pieces) - 1 and not cut_at_slash) for i, p in enumerate(pieces)]
    if not out or any(x is None for x in out):
        return None
    return " / ".join(out) + (" / ..." if cut_at_slash else "")


# 사이자본거래.닫는길: how a person closes an open line (the closing marks also accept "Human confirmed" / "Confirmed none")
CLOSE_PATH_RE = re.compile(r"13번 (\d+) 기준일 열\(([^)]+)\)에 회사 발표 · 다음 10-Q 의 값을 적고\(사건이 없으면 0\) 원천근거\.(\d+) 셋째 칸을 "
                           r"「사람 확인: 출처」\(사건이 없으면 「없음 확인: 출처」\)로 적는다(\. 출처가 비면 닫히지 않는다)?"
                           r"(?:\(예: 사람 확인: ([^)]*)\)\. (출처는 문서 종류 · 날짜 · 쪽 · 접수번호 · 공시 이름 가운데 하나를 담는다\. )?"
                           r"출처가 비었거나 자리표시\(미확인 · 추후 · N/A · TBD 따위\)( · 미결 낱말\(예정 · 검토 중 · pending 따위\)이)?면 "
                           r"닫히지 않는다)?")


def _tr_close_path(m) -> str:
    tail = ""
    if m.group(5) is not None:
        tail = (f', for example "Human confirmed: {m.group(5)}". '
                + ("The source names a document type, a date, a page, an accession number or a filing name. "
                   if m.group(6) else "")
                + "A mark with no source does not close the line, and neither does a placeholder source (unconfirmed, "
                + "later, N/A, TBD and the like)"
                + (" or a source with a pending word (expected, under review, pending and the like)" if m.group(7) else ""))
    elif m.group(4):
        tail = ". A mark with no source does not close the line"
    return (f"enter the value from the company announcement or the next 10-Q in the valuation-date column ({m.group(2)}) of "
            f"sheet 13 line {m.group(1)} (0 if there was no event) and start the third evidence entry for line {m.group(3)} in "
            f'the assumptions file with "Human confirmed: <source>" ("Confirmed none: <source>" if there was no event)'
            + tail)


def _repl_open_captx(m):
    reasons = _tr_captx_reasons(m.group(2)) if m.group(2).strip() else ""
    if reasons is None:
        return m.group(0)
    close = CLOSE_PATH_RE.fullmatch(m.group(1))
    if not close:
        return m.group(0)
    return (f"Unverifiable: left blank (the engine reads a blank as 0). To close: {_tr_close_path(close)}. "
            f"Reason: {reasons}")


def _repl_open_captx_reason_first(m):
    """The kit now writes the reason before the way to close, so the 300-character cut of the reason
    no longer hides it behind the long closing text."""
    reasons = _tr_captx_reasons(m.group(1)) if m.group(1).strip() else ""
    if reasons is None:
        return m.group(0)
    close = CLOSE_PATH_RE.fullmatch(m.group(2))
    if not close:
        return m.group(0)
    if reasons.endswith("..."):
        # the reason was cut at 300 characters: one "..." and no full stop before the closing text
        reasons, sep = reasons.rstrip(". ") + "...", " "
    else:
        sep = ". "
    return (f"Unverifiable: left blank (the engine reads a blank as 0). Reason: {reasons}{sep}"
            f"To close: {_tr_close_path(close)}")


# 사이자본거래.py: a 424B debt offering kept as a reference event (not on lines 131 to 135)
def _repl_debt_offer_ref(m):
    cover = ""
    if m.group(2) is not None:
        cover = f" (cover security {m.group(2)}" + (f"; currency {m.group(3)}" if m.group(3) else "") + ")"
    return (f"Reference (an event for a person to review: {m.group(1)} debt offering{cover}. Cash and debt rise together, so "
            f'it does not reach sheet 13 lines 131 to 135): "{m.group(4)}"')


# 사이자본거래.py 후속인수: a business combination completed in (F, T] with its cash, as a reference event
ACQ_REF_RE = re.compile(r"^참고\(사람이 볼 사건: \(F, T\] 사업결합 완료 (.+?), (\S+) (\S+)\. "
                        r"(?:인수 현금 (" + _NUM + r") USD 는 \(F, T\] 순차입 · 비영업 변화 후보다|"
                        r"인수 현금은 읽지 못했다\(순차입 · 비영업 변화 후보\))\. 13번 131~135 에 닿지 않는다\. "
                        r"재무기준일 순차입 · 비영업 자산과 가치에 넣을지 사람이 정한다\. 값으로 넣지 않는다\): "
                        r"「([^」]*)」(?: · 「([^」]*)」)?$", re.S)


def _repl_acq_ref(m):
    cash = (f"The acquisition cash of {m.group(4)} USD is a candidate (F, T] change in net debt or non-operating assets"
            if m.group(4) else "The acquisition cash was not read (a candidate (F, T] change in net debt or non-operating assets)")
    return (f"Reference (an event for a person to review: (F, T] business combination completed {m.group(1)}, "
            f"{_form_en(m.group(2))} {m.group(3)}. {cash}. It does not reach sheet 13 lines 131 to 135. A person decides "
            f"whether to bring it into net debt or non-operating assets at the financial date and into the value. Not "
            f'entered as a value): "{m.group(5)}"' + (f'; "{m.group(6)}"' if m.group(6) else ""))


def _repl_partly_unverifiable(m):
    reasons = _tr_captx_reasons(m.group(1))
    # a reason with no template stays Korean after the English head, so the check reports that cell
    return "; partly unverifiable: " + (m.group(1) if reasons is None else reasons)


NOT_SEARCHED_EN = {
    "주식 보상 행사 · ESPP · 공모 발행 금액은 공시에서 찾지 않는다(8-K 사건 꼴 · XBRL 정기 발행 이력 · 가득 주식수 이력 · 표지 주식수 증가 근거 없음)":
        "amounts of stock award exercises, ESPP purchases and public offerings are not searched in filings (no 8-K event "
        "text, no regular issue history in XBRL, no vesting share history, no rise in the cover share count)",
    "자기주식 매입 금액은 공시에서 찾지 않는다(8-K 사건 꼴 · 매입 문장 · XBRL 정기 매입 이력 · 표지 주식수 감소 근거 없음)":
        "share repurchase amounts are not searched in filings (no 8-K event text, no repurchase sentence, no regular "
        "repurchase history in XBRL, no fall in the cover share count)",
}
# the same sentences as earlier kits wrote them (assumptions files filled by an older kit)
NOT_SEARCHED_EN_OLD = {
    "주식 보상 행사 · ESPP · 공모 발행 금액은 공시에서 찾지 않는다(8-K 사건 꼴 · XBRL 정기 발행 이력 · 표지 주식수 증가 근거 없음)":
        "amounts of stock award exercises, ESPP purchases and public offerings are not searched in filings (no 8-K event "
        "text, no regular issue history in XBRL, no rise in the cover share count)",
    "자기주식 매입 금액은 공시에서 찾지 않는다(8-K 사건 꼴 · XBRL 정기 매입 이력 · 표지 주식수 감소 근거 없음)":
        "share repurchase amounts are not searched in filings (no 8-K event text, no regular repurchase history in XBRL, "
        "no fall in the cover share count)",
}

# 공시채움 ⑤-1: US share counts (sheet 13 lines 95 and 96) from the A2 source table of sec_원천.py
SHARE_HOW = [
    (re.compile(r"^us-gaap:(\w+)\(재무상태표\)$"), r"us-gaap:\1 (balance sheet)"),
    (re.compile(r"^주식 클래스별 기말 유통주식수의 합\(XBRL 인스턴스 · 주식 클래스 축\)$"),
     "sum of period-end shares outstanding by share class (XBRL instance, share class axis)"),
    (re.compile(r"^dei:(\w+)\(보고서 표지\)$"), r"dei:\1 (report cover)"),
    (re.compile(r"^가중평균 (기본|희석) 주식수\(기간 (\S+?)~(\S+?) · 기말 주식수가 아님\)$"),
     lambda m: f"weighted average {'basic' if m.group(1) == '기본' else 'diluted'} shares (period {m.group(2)} to "
               f"{m.group(3)}; not period-end shares)"),
    (re.compile(r"^주식수 행$"), "share rows"),
    # sec_원천.py: treasury shares (line 96) computed as 95 issued - 97 outstanding when no treasury share tag is filed
    (re.compile(r"^계산: 95 발행 - 97 유통\(같은 날 재무상태표 us-gaap:CommonStockSharesIssued · CommonStockSharesOutstanding\. "
                r"자기주식 주식수 태그 없음\)$"),
     "computed: 95 issued - 97 outstanding (us-gaap:CommonStockSharesIssued and CommonStockSharesOutstanding on the same "
     "balance sheet date; no treasury share count tag)"),
    (re.compile(r"^계산: CommonStockSharesIssued - CommonStockSharesOutstanding\(같은 날\)$"),
     "computed: CommonStockSharesIssued - CommonStockSharesOutstanding (same date)"),
]


def _tr_share_how(s: str) -> str:
    out = []
    for p in _split_top(s, " · "):
        p = p.strip()
        for rx, rep in SHARE_HOW:
            if rx.match(p):
                p = rx.sub(rep, p)
                break
        out.append(p)
    return "; ".join(out)


def _repl_share_first(m):
    label = "[Default]" if m.group(1) == "기본값" else "[Filing]"
    what = "Total shares issued" if m.group(2) == "발행주식총수" else "Treasury shares"
    cols = "; ".join(x.strip() for x in _split_top(m.group(4), " · "))
    return f"{label} {what}: A2 source table (sec_원천.py) {_tr_share_how(m.group(3))} / {cols} / {m.group(5)}"


def _repl_share_check(m):
    head = "Default; awaiting human review" if m.group(1).startswith("기본값") else "Auto-populated; for human review"
    tail = (". Weighted-average shares are not period-end shares; correct them with the 10-Q or 10-K cover share count"
            if m.group(3) else "")
    return (f"{head}; unit: shares (not divided by the conversion factor). Only blank cells were filled. If the count "
            f"differs, enter it directly on sheet 13 line {m.group(2)} (공시채움.py does not overwrite entered values){tail}")


US3_REGEXES = [
    # 공시채움 ⑦: an unverified line left blank, first and third evidence cells
    (re.compile(r"^\[미해결\]\s*(.+?):\s*\(F, T\] 사건 확인 불가로 비움\s*·\s*(\S+\.py)\s*·\s*(\S+\.py)$"),
     lambda m: f"[Unresolved] {INTERIM_ITEMS.get(m.group(1), _TR(m.group(1)))}: (F, T] events unverifiable, left blank; "
               f"{m.group(2)}; {m.group(3)}"),
    (re.compile(r"^확인 불가: 빈칸\(엔진은 0 으로 읽는다\)\. 닫는 길: (.+?)\. 까닭: (.*)$", re.S), _repl_open_captx),
    # the same cell with the reason first (newer kits); the closing text holds no "닫는 길:" of its own
    (re.compile(r"^확인 불가: 빈칸\(엔진은 0 으로 읽는다\)\. 까닭: (.*)\. 닫는 길: (.+)$", re.S), _repl_open_captx_reason_first),
    (re.compile(r"^참고\(사람이 볼 사건: (\S+) 사채 공모(?:\(표지 증권 ([^()]*?)(?: · 통화 ([^()]*))?\))?\. 현금과 부채가 함께 늘어 "
                r"13번 131~135 에 닿지 않는다\): 「([^」]*)」$", re.S), _repl_debt_offer_ref),
    # a business combination completed in (F, T], kept as a reference event
    (ACQ_REF_RE, _repl_acq_ref),
    # 공시채움 ⑦: what a 0 rests on, a search that found no event or a line the US path does not search
    (re.compile(r"^도구 채움\s*·\s*확인한 사건 없음: \(F, T\] 공시 목록에 해당 사건 없음$"),
     "Auto-populated; no event found: no matching event in the (F, T] filings"),
    (re.compile(r"^도구 채움\s*·\s*찾지 않음: (.+?)(\. 규칙의 기본 0\(사람이 회사 발표 · 다음 10-Q 로 확인하면 근거 첫 칸 딱지를 바꾼다\))?$"),
     lambda m: ("Auto-populated; not searched: " + {**NOT_SEARCHED_EN_OLD, **NOT_SEARCHED_EN}[m.group(1)]
                + (". The rule's default 0 (when a person confirms it with the company announcement or the next 10-Q, "
                   "change the label in the first evidence cell)" if m.group(2) else ""))
     if m.group(1) in NOT_SEARCHED_EN or m.group(1) in NOT_SEARCHED_EN_OLD else m.group(0)),
    (re.compile(r"^\[(공시|기본값)\]\s*(.+?):\s*\(F, T\]\s*(\S+)\s*~\s*(\S+)\s*금액 찾지 않음\s*·\s*(\S+\.py)\s*·\s*(\S+\.py)$"),
     lambda m: f"[{'Filing' if m.group(1) == '공시' else 'Default'}] {INTERIM_ITEMS.get(m.group(2), _TR(m.group(2)))}: (F, T] "
               f"{m.group(3)} to {m.group(4)}, amounts not searched; {m.group(5)}; {m.group(6)}"),
    (re.compile(r"(?<=\S) · 일부 확인 불가(?: \u2014|:) (.+)$", re.S), _repl_partly_unverifiable),
    # 회차실행.py 종가채우기 without a price file: the second evidence cell of line 99 keeps the valuation date unconfirmed
    (re.compile(r"^(\d{4}-\d{2}-\d{2})\(시세 파일 대조 없음, 평가기준일을 적음\. 거래일 미확인\)$"),
     r"\1 (valuation date entered; not matched to a price file, so the trading day is unconfirmed)"),
    # 공시채움 ⑤-1: US share counts from A2
    (re.compile(r"^\[(공시|기본값)\]\s*(발행주식총수|자기주식수):\s*A2 원천_조립\(sec_원천\)\s*(.+?)\s*/\s*(.+?)\s*/\s*(\S+\.py)$"),
     _repl_share_first),
    (re.compile(r"^(도구 채움 · 사람 확인|기본값 · 사람 확인 대기) · 단위 주\(환산배율로 나누지 않음\)\. 빈칸만 채웠다\. "
                r"다르면 사람이 13번 (\d+) 에 바로 적는다\(공시채움은 적힌 값을 덮지 않는다\)"
                r"(\. 가중평균 주식수는 기말 주식수가 아니다\. 10-Q · 10-K 표지 주식수로 고친다)?$"),
     _repl_share_check),
]
STRUCTURED_REGEXES = US3_REGEXES + STRUCTURED_REGEXES


# 공시채움 ⑤-1 filling an empty column of a line that already has evidence appends `/ <column>: <evidence>` instead of
# overwriting (lines 95 and 96). Each piece is one of the share count forms above
SHARE_JOIN_RE = re.compile(r" / ([A-Za-z][A-Za-z0-9]*): (?=\[(?:공시|기본값)\]|도구 채움 · 사람 확인|기본값 · 사람 확인 대기)")
SHARE_FORM_RES = [rx for rx, _ in US3_REGEXES[-2:]]
# the same cell with the earlier text taken out by hand starts with the column head
# (`FY2023A: [공시] 발행주식총수: ...`); it is read as an appended piece with nothing before it
SHARE_HEAD_RE = re.compile(SHARE_JOIN_RE.pattern.replace(" / ", "^", 1))


def _tr_share_joined(s: str, B: dict):
    """A share count evidence cell with appended column pieces in English, or None when it is not that form.
    The text before the first piece is either a share count form or the author's own earlier evidence (e.g.
    `[Filing] TEST ONLY: not disclosed / not used / FY2024A: [공시] 발행주식총수: ...`); the latter is translated as a
    text of its own, and then every appended piece must be a share count form."""
    headed = bool(SHARE_HEAD_RE.match(s))
    parts = SHARE_JOIN_RE.split(" / " + s if headed else s)
    if len(parts) < 3:
        return None
    if not any(rx.match(parts[0]) for rx in SHARE_FORM_RES) and \
            not all(any(rx.match(p) for rx in SHARE_FORM_RES) for p in parts[2::2]):
        return None
    out = [] if headed and not parts[0] else [translate_text(parts[0], B)]
    for col, piece in zip(parts[1::2], parts[2::2]):
        out.append(f"{col}: {translate_text(piece, B)}")
    return " / ".join(out)




# 공시채움 ④ (sheet 12 line 220, non-controlling interest adjustment rate), ③ (lease pair defaults on sheet 13 lines 47
# and 39) and ⑤ (share pair on lines 95 and 96). The tool writes the line 220 evidence as is (an em dash between the parts) and
# the sheet 13 evidence after `대시빼기` (the em dash becomes `: `), so both separators are read, and a comma or middle dot too.
_FS = r"\s*(?:\u2014|:|,|;|·)\s*"
_FS_SPLIT_RE = re.compile(r"\s*(?:\u2014|;|·)\s*|(?<!\d),\s*|:\s+")
_KIT_PY = r"(\S+\.py)"
NCI_PIECES = [
    (re.compile(r"^(\d+(?:\.\d+)?)\s*%\s*장부가\s*차감$"), lambda m: f"{m.group(1)}% of book value deducted"),
    (re.compile(r"^13번\s*57\s*(?:0|없음|값 없음)$"), lambda m: "sheet 13 line 57 is 0"),
    (re.compile(r"^13번\s*57\s*(?:줄 없음|줄이 없음|줄이 없다)$"), lambda m: "no sheet 13 line 57"),
    (re.compile(rf"^13번\s*57\s+([A-Za-z0-9]+)\s+({_NUM})$"), lambda m: f"sheet 13 line 57 {m.group(1)} {m.group(2)}"),
    (re.compile(r"^13번\s*57\s+([A-Za-z0-9]+)$"), lambda m: f"sheet 13 line 57 {m.group(1)}"),
    (re.compile(rf"^비지배지분\s*장부(?:가)?\s*({_NUM})$"), lambda m: f"non-controlling interest book value {m.group(1)}"),
    (re.compile(r"^비지배지분\s*(?:의\s*)?시가\s*(?:·|,|또는|이나)?\s*배수가 있으면\s*조정률을 바꾼다\.?$"),
     lambda m: "change the rate if a market value or a multiple for the non-controlling interest is available"),
    (re.compile(r"^(?:기본값|규칙의 기본)\s*(?:\u2014|:|·)?\s*사람 확인 대기$"), lambda m: "Default; awaiting human review"),
    (re.compile(r"^사람 확인 대기$"), lambda m: "awaiting human review"),
    (re.compile(r"^기본값$"), lambda m: "Default"),
    (re.compile(r"^빈칸\s*\(\s*조정 없음\s*\)$"), lambda m: "blank (no adjustment)"),
    (re.compile(r"^조정 없음$"), lambda m: "no adjustment"),
    (re.compile(r"^세 시나리오 같음$"), lambda m: "same in all three scenarios"),
]


def _tr_nci_pieces(s: str):
    """The parts of a 공시채움 ④ note in English, or None when a part is not a known form."""
    out = []
    for p in _FS_SPLIT_RE.split(s.strip()):
        p = p.strip()
        if not p:
            continue
        for rx, rep in NCI_PIECES:
            m = rx.match(p)
            if m:
                out.append(rep(m))
                break
        else:
            return None
    return "; ".join(out)


def _tr_nci_body(s: str):
    """`비지배지분 조정률 1(…)` / `비지배지분 없음(…)` / `비지배지분 장부 2,161(…)` in English, or None."""
    m = re.match(rf"^비지배지분\s*조정률\s*({_NUM})\s*\((.+)\)$", s.strip())
    if m:
        inner = _tr_nci_pieces(m.group(2))
        return None if inner is None else f"Non-controlling interest adjustment rate {m.group(1)} ({inner})"
    m = re.match(r"^비지배지분\s*없음\s*\((.+)\)$", s.strip())
    if m:
        inner = _tr_nci_pieces(m.group(1))
        return None if inner is None else f"No non-controlling interest ({inner})"
    m = re.match(rf"^비지배지분\s*장부(?:가)?\s*({_NUM})\s*\((.+)\)(?:{_FS}(.+))?$", s.strip())
    if m:
        inner = _tr_nci_pieces(m.group(2))
        tail = _tr_nci_pieces(m.group(3)) if m.group(3) else ""
        if inner is None or tail is None:
            return None
        return f"Non-controlling interest book value {m.group(1)} ({inner})" + (f"; {tail}" if tail else "")
    return None


def _repl_nci_first(m):
    body = _tr_nci_body(m.group(2))
    if body is None:
        return m.group(0)
    return f"[{'Default' if m.group(1) == '기본값' else 'Filing'}] {body}; {m.group(3)}"


def _repl_nci_note(m):
    tail = "change the rate if a market value or a multiple for the non-controlling interest is available"
    return f"Default; awaiting human review; {tail}" if m.group(1) else tail[:1].upper() + tail[1:]


def _repl_nci_source(m):
    en = _tr_nci_body(m.group(0))
    return m.group(0) if en is None else en


def _tr_lease_candidates(s: str) -> str:
    return " / ".join(_TR(x.strip()) for x in s.split(" / "))


US8_REGEXES = [
    # 공시채움 ④: first evidence cell of line 220, `[기본값] 비지배지분 조정률 1(100% 장부가 차감: 13번 57 9M26A 2,161): 공시채움.py`
    # or `[공시] 비지배지분 없음(13번 57 0): 공시채움.py`
    (re.compile(rf"^\[(기본값|공시)\]\s*(비지배지분.+?\)){_FS}{_KIT_PY}$"), _repl_nci_first),
    # 공시채움 ④: third evidence cell, `기본값: 사람 확인 대기 · 비지배지분의 시가 · 배수가 있으면 조정률을 바꾼다` or `빈칸(조정 없음)`
    (re.compile(r"^((?:기본값|규칙의 기본)\s*(?:\u2014|:|·)\s*사람 확인 대기\s*(?:·|,|;|:|\u2014)\s*)?"
                r"비지배지분\s*(?:의\s*)?시가\s*(?:·|,|또는|이나)?\s*배수가 있으면\s*조정률을 바꾼다\.?$"), _repl_nci_note),
    (re.compile(r"^빈칸\s*\(\s*조정 없음\s*\)$"), lambda m: "blank (no adjustment)"),
    # 공시채움 ④: the source note in the tool's list, `비지배지분 장부 2,161(13번 57 9M26A): 100% 장부가 차감`
    (re.compile(rf"^비지배지분\s*(?:장부(?:가)?\s*{_NUM}|없음)\s*\(.+$"), _repl_nci_source),
    # 공시채움 ③: lease pair defaults (sheet 13 lines 47 and 39), first and third evidence cells
    (re.compile(rf"^\[(기본값|공시)\]\s*리스부채\s*\(비유동\)\s*=\s*사용권자산\s*장부\s*\(13번 19\){_FS}{_KIT_PY}$"),
     lambda m: f"[{'Default' if m.group(1) == '기본값' else 'Filing'}] Lease liabilities (non-current) = right-of-use "
               f"asset book value (sheet 13 line 19); {m.group(2)}"),
    (re.compile(rf"^\[(기본값|공시)\]\s*리스부채\s*\(유동\)\s*0{_FS}비유동\s*\(47\)\s*에\s*전액{_FS}{_KIT_PY}$"),
     lambda m: f"[{'Default' if m.group(1) == '기본값' else 'Filing'}] Lease liabilities (current) 0; all of it in "
               f"non-current (line 47); {m.group(2)}"),
    (re.compile(r"^(?:기본값|규칙의 기본)\s*(?:\u2014|:|·)\s*사람 확인 대기\s*·\s*IFRS 16 최초 인식 등식의 근사\s*"
                r"\(\s*리스부채\s*≈\s*사용권자산\s*\)\s*(?:\u2014|:|·|,)\s*유동\s*·\s*비유동 미확인\s*·\s*"
                r"주석\s*[「\"']?리스[」\"']?\s*표로 고친다(?:\s*·\s*A2 기타 후보:\s*(.+))?$"),
     lambda m: ("Default; awaiting human review; approximation of the IFRS 16 initial recognition identity (lease "
                "liabilities ≈ right-of-use assets); current and non-current split unconfirmed; correct it from the "
                "lease note table" + (f"; other A2 candidates: {_tr_lease_candidates(m.group(1))}" if m.group(1) else ""))),
    (re.compile(r"^(?:기본값|규칙의 기본)\s*(?:\u2014|:|·)\s*사람 확인 대기\s*·\s*유동 몫은 주석\s*[「\"']?리스[」\"']?\s*의\s*"
                r"만기 표에서 가른다$"),
     lambda m: "Default; awaiting human review; split out the current portion from the maturity table in the lease note"),
    # 공시채움 ⑤: share pair (sheet 13 lines 95 and 96) when the A2 table gives issued and outstanding shares only
    (re.compile(rf"^\[(공시|기본값)\]\s*자기주식수\s*=\s*발행주식총수\s*\(95\)\s*[−-]\s*유통주식수\s*\(97\){_FS}{_KIT_PY}$"),
     lambda m: f"[{'Filing' if m.group(1) == '공시' else 'Default'}] Treasury shares = total shares issued (95) - shares "
               f"outstanding (97); {m.group(2)}"),
    (re.compile(r"^도구 채움\s*·\s*13번 97 = 95 [−-] 96 식의 되풀이\s*\(A2 가 발행\s*·\s*유통을 주고 자기주식 줄이 없는 서식\)$"),
     "Auto-populated; restates the sheet 13 formula 97 = 95 - 96 (the A2 table gives issued and outstanding shares and "
     "no treasury share line)"),
    (re.compile(rf"^\[(공시|기본값)\]\s*발행주식총수\s*=\s*보고서 표지 유통주식수\s*\(97\){_FS}{_KIT_PY}$"),
     lambda m: f"[{'Filing' if m.group(1) == '공시' else 'Default'}] Total shares issued = shares outstanding on the "
               f"report cover (97); {m.group(2)}"),
    (re.compile(r"^도구 채움\s*·\s*그 기준일에는 표지 유통주식수뿐이다\s*\(10-Q\s*·\s*분기 표지\)\s*(?:\u2014|:|·|,)\s*"
                r"자기주식 0 으로\s*\(96\)$"),
     "Auto-populated; on that date the cover gives shares outstanding only (10-Q or quarterly cover); treasury shares "
     "set to 0 (96)"),
    (re.compile(rf"^\[(공시|기본값)\]\s*자기주식수 0{_FS}표지 유통주식수를 발행으로 둠{_FS}{_KIT_PY}$"),
     lambda m: f"[{'Filing' if m.group(1) == '공시' else 'Default'}] Treasury shares 0; cover shares outstanding taken "
               f"as shares issued; {m.group(2)}"),
    (re.compile(r"^도구 채움\s*·\s*표지에는 자기주식 줄이 없다$"), "Auto-populated; the cover has no treasury share line"),
]
STRUCTURED_REGEXES = US8_REGEXES + STRUCTURED_REGEXES


def _tr_cost_diag(line_no: str, body: str) -> str:
    override = ""
    if "/ [판단]" in body:
        body, _ = body.split("/ [판단]", 1)
        override = "; [Judgment] model structure overrides initial E draft"
    m_b = re.search(r"탄력성\s*b\s*=\s*([-\d.]+)\(90%\s*구간\s*([-\d.]+)~([-\d.]+)\)", body)
    elas = f"; revenue/driver elasticity b = {m_b.group(1)} (90% CI {m_b.group(2)} to {m_b.group(3)})" if m_b else ""
    if "활동 동인 매출액" in body:
        m_oos = re.search(r"표본 밖\s*([\d.]+%)", body)
        oos = f" (out-of-sample error {m_oos.group(1)})" if m_oos else ""
        core = f"activity driver = revenue{oos}{elas}"
    elif "순장부" in body:
        m_oos = re.search(r"표본 밖\s*([\d.]+%)", body)
        oos = f" (out-of-sample error {m_oos.group(1)})" if m_oos else ""
        core = f"activity driver = opening net PP&E{oos}{elas}"
    elif "활동 동인 없음" in body:
        core = f"insufficient common-window physical drivers; anchored to functional cost prior{elas}"
    else:
        core = f"cost-behavior test from historical series{elas}"
    return f"[Tool] Driver test (cost line {line_no}): {core}{override}"


def _tr_seg_verdict(body: str) -> str:
    # Translate verdict codes while keeping English metric names intact
    verdict_map = [
        ("판정 부문별 매출만", "verdict: segment revenue only"),
        ("판정 매출이 한 줄", "verdict: single consolidated revenue line"),
        ("판정 매출 + 물량 절대치", "verdict: revenue + absolute volume"),
        ("판정 매출 + 단가 변동률만", "verdict: revenue + price change only"),
        ("판정 매출 + 단가 변동률", "verdict: revenue + price change"),
        ("판정 매출 + 증가 요인 문장", "verdict: revenue + qualitative MD&A drivers"),
        ("Q지표 공시 없음", "Q metric: not disclosed"),
        ("Q지표 미공시", "Q metric: not disclosed"),
        ("Q지표 없음", "Q metric: none"),
        ("P지표 공시 없음", "P metric: not disclosed"),
        ("P지표 미공시", "P metric: not disclosed"),
        ("P지표 없음", "P metric: none"),
        ("Q지표 ", "Q metric: "),
        ("P지표 ", "P metric: "),
    ]
    out = body
    for k, v in verdict_map:
        out = out.replace(k, v)
    # If Korean descriptive notes from a Korean run remain inside Q/P metric, summarize cleanly
    if KO_RE.search(out):
        parts = [p.strip() for p in out.split(" · ")]
        clean_parts = []
        for p in parts:
            if p.startswith("verdict:"):
                clean_parts.append(p)
            elif p.startswith("Q metric:"):
                clean_parts.append("Q metric: disclosed operational indicator" if KO_RE.search(p) else p)
            elif p.startswith("P metric:"):
                clean_parts.append("P metric: disclosed pricing/ASP indicator" if KO_RE.search(p) else p)
        if clean_parts:
            out = "; ".join(clean_parts)
    return f"[Tool] Segment revenue split verdict: {out.replace(' · ', '; ')}"


# Phrase-level dynamic substitutions (NO single-syllable Korean tokens that could collide inside words!)
DYNAMIC_SUBS = [
    ("[공시]", "[Filing]"),
    ("[관측]", "[Observed]"),
    ("[계산]", "[Calculated]"),
    ("[판단]", "[Judgment]"),
    ("[회사 주장]", "[Company claim]"),
    ("[회사주장]", "[Company claim]"),
    ("[외부 추정]", "[External estimate]"),
    ("[외부평가]", "[External estimate]"),
    ("[법령]", "[Statute]"),
    ("[기본값]", "[Default]"),
    ("[미해결]", "[Unresolved]"),
    ("[도구]", "[Tool]"),
    # Sheet 17 Col D / F / H / L structured tokens
    ("결손금처리 세율수렴_예측결손이월", "NOL treatment: converge_carry_losses"),
    ("결손금처리 세율수렴", "NOL treatment: converge"),
    ("결손금처리 결손금행", "NOL treatment: explicit NOL row"),
    ("공제구분 합산", "credits: combined"),
    ("공제구분 연구개발분리", "credits: separate R&D"),
    ("세액공제이월 아니오", "credit carryforward: No"),
    ("세액공제이월 예", "credit carryforward: Yes"),
    ("경로 증가율", "Path: growth rate"),
    ("경로 수준", "Path: level"),
    ("경로 물량단가", "Path: volume x price"),
    ("경로 도착점", "Path: target market share"),
    ("경로 설비", "Path: capacity-driven"),
    ("판매량산정 직접", "volume method: direct"),
    ("판매량산정 점유율", "volume method: market share"),
    ("판매량공시 예", "volume disclosed: Yes"),
    ("판매량공시 아니오", "volume disclosed: No"),
    ("판매량꼴 유량", "volume form: flow"),
    ("판매량꼴 저량", "volume form: stock"),
    ("밑값 실적", "base: actual"),
    ("단가경로 직접", "Price path: direct"),
    ("산식 매출액비율", "Formula: % of revenue"),
    ("산식 물량단위원가", "Formula: unit cost x volume"),
    ("산식 설비계수", "Formula: % of gross PP&E"),
    ("산식 물가연동", "Formula: inflation-indexed"),
    ("산식 지표계수", "Formula: metric coefficient"),
    ("보조산식 물가연동", "secondary formula: inflation-indexed"),
    ("보조산식 없음", "secondary formula: none"),
    ("수준지수 인력", "level index: workforce"),
    ("수준지수 자체", "level index: own"),
    ("수준지수 소비자물가", "level index: CPI"),
    ("연동기준 판매량", "linked to volume"),
    ("연동기준 매출액", "linked to revenue"),
    ("산정방식 미분리", "Method: combined"),
    ("산정방식 인원", "Method: headcount x pay"),
    ("산정방식 매출액비율", "Method: % of revenue"),
    ("인원경로 증가율", "headcount path: growth rate"),
    ("인원경로 물량연동", "headcount path: volume-linked"),
    ("성과급 차감후", "bonus: post-deduction"),
    ("성과급 차감전", "bonus: pre-deduction"),
    ("성장규칙 매출자본비율", "Growth rule: sales-to-capital"),
    ("성장규칙 프로젝트", "Growth rule: explicit projects"),
    ("성장규칙 없음", "Growth rule: none"),
    ("유지규칙 상각연동", "Maintenance rule: D&A-linked"),
    ("유지규칙 매출연동", "Maintenance rule: revenue-linked"),
    ("유지규칙 매출비율", "Maintenance rule: % of revenue"),
    ("유지규칙 판매량연동", "Maintenance rule: volume-linked"),
    ("유지규칙 취득원가비율", "Maintenance rule: % of gross PP&E"),
    ("유지규칙 설비비율", "Maintenance rule: % of PP&E"),
    ("유지규칙 직접", "Maintenance rule: direct"),
    ("상각방식 상각률", "D&A method: depreciation rate"),
    ("상각방식 내용연수", "D&A method: useful life"),
    ("상각방식 빈티지", "D&A method: vintage"),
    ("영구이익기준 영구열", "Terminal earnings: terminal column"),
    ("영구이익기준 정규화", "Terminal earnings: normalized"),
    ("영구상각 추세", "terminal D&A: trend"),
    ("영구상각 유지일치", "terminal D&A: = maintenance CAPEX"),
    ("초과상각조정 아니오", "excess-D&A adj.: No"),
    ("초과상각조정 예", "excess-D&A adj.: Yes"),
    ("정상화계단 예", "normalization step: Yes"),
    ("정상화계단 아니오", "normalization step: No"),
    ("매출 구분 Q(4번 54 · 191 · 1s1)", "Revenue segment Q (4. Sales rows 54, 191, 1s1)"),
    ("인건비(7번 11 인원 · 504)", "Payroll (7. Labor row 11 headcount, 504)"),
    ("투자 자산군(8번 3g1 · 3g7 · 16)", "CAPEX asset group (8. CAPEX rows 3g1, 3g7, 16)"),
    ("매출 구분 Q(인원의 동인)", "Revenue segment Q (headcount driver)"),
    ("영업이익(성과급)", "Operating income (bonus)"),
    ("원가 줄 5 또는 A-942(가름)", "Cost line 5 or A-942 (split)"),
    ("예측 끝 열 전부", "Entire final forecast column"),
    ("가정에 한시적 현금흐름 선언이 없다(법령 경로 · 계약 시한 — D · F 가 주면 선다)",
     "No temporary cash flows declared in assumptions"),
    ("동인원천이 「해당 없음」으로 적었다", "Marked N/A by driver-source extractor"),
    ("companyfacts 에 재고자산(InventoryNet)이 없다", "No InventoryNet tag in SEC companyfacts"),
    (".경로", ".path"),
    (".단가경로", ".price_path"),
    (".산정방식", ".method"),
    (".지표", ".metric"),
    (".유지규칙", ".maintenance_rule"),
    (".성장규칙", ".growth_rule"),
    (".상각방식", ".da_method"),
    (".프로젝트", ".projects"),
    ("판매량산정", "volume_method"),
    ("단가경로", "price_path"),
    ("구조.매출구분", "structure.segment"),
    ("구조.원가줄", "structure.cost_line"),
    ("구조.인건비", "structure.payroll"),
    ("구조.투자", "structure.capex"),
    ("구조.운전자본", "structure.nwc"),
    ("구조.법인세", "structure.tax"),
    ("구조.한시적현금흐름", "structure.temp_cf"),
    ("구조.영구가치", "structure.terminal"),
    ("라인[]", "lines[]"),
    ("(미분리)", "(combined)"),
    (".성과급", ".bonus"),
    ("판매량산정 능력", "volume method: capacity"),
    ("판매단가 증가율", "unit price growth rate"),
    ("기타 순운전자본", "other NWC"),
    (" 꼴", " form"),
    ("해당 없음", "N/A"),
    ("보정 없음", "uncalibrated"),
    ("종가 없음", "no close"),
    ("확인 불가 — 공시 항목 없음", "Unverifiable: item not disclosed"),
    ("확인 불가()", "not applicable"),
    ("확인 불가(확인 불가)", "not applicable"),
    ("확인 불가", "Unverifiable"),
    ("확인완료", "Confirmed"),
    ("도구 채움", "Auto-populated"),
    ("반영 사건 없음", "no interim events"),
    ("원문 확인", "verified against filing"),
    ("이월 다리", "roll-forward bridge"),
    ("영구기간 ROIC(2)", "Terminal ROIC (RONIC)"),
    ("영구기간 ROIC", "Terminal ROIC"),
    ("매출액 증가율", "revenue growth rate"),
    ("매출 증가율", "revenue growth rate"),
    ("판매량 증가율", "volume growth rate"),
    ("판매단가 변동률", "unit price change rate"),
    ("판가 변동률", "unit price change rate"),
    ("매출원가율", "COGS ratio"),
    ("영업이익률", "operating margin"),
    ("연구개발비율", "R&D ratio"),
    ("매출원가", "Cost of revenue"),
    ("연구개발비", "R&D"),
    ("판매관리비", "SG&A"),
    ("일반관리비", "G&A"),
    ("매출액", "revenue"),
    # SEC & general financial terms
    ("접수)", "filed)"),
    (" 접수", " filed"),
    ("(유동)", "(current)"),
    ("(비유동)", "(non-current)"),
    ("유동 · 선순위 무담보채", "current; senior unsecured notes"),
    ("비유동 · 선순위 무담보채", "non-current; senior unsecured notes"),
    ("(감가상각 포함형)", "(incl. depreciation)"),
    ("(감가상각 제외형)", "(ex-depreciation)"),
    ("(비지배지분 없음)", "(no non-controlling interest)"),
    ("연결재무상태표", "Consolidated Balance Sheets"),
    ("재무상태표", "Balance Sheet"),
    ("연결손익계산서", "Consolidated Statements of Income"),
    ("손익계산서", "Income Statement"),
    ("연결현금흐름표", "Consolidated Statements of Cash Flows"),
    ("현금흐름표", "Cash Flow Statement"),
    ("발행 · 유통 주식수", "issued & outstanding shares"),
    ("유통주식수", "shares outstanding"),
    ("발행주식총수", "total shares issued"),
    ("자기주식수", "treasury shares"),
    ("천 주 → 주", "thousand shares to shares"),
    ("백만 주 → 주", "million shares to shares"),
    ("천 주", " thousand shares"),
    ("백만 주", " million shares"),
    ("백만달러", "USD mn"),
    ("미국 재무부", "US Treasury"),
    ("일별 수익률", "daily par yield curve"),
    ("전년 동기 대비", "YoY"),
    ("전년 대비", "YoY"),
    ("유형 감가상각", "PP&E depreciation"),
    ("무형 상각", "intangible amortization"),
    ("이자부부채 없음", "no other interest-bearing debt"),
    ("기업어음", "commercial paper"),
    ("선순위 무담보채", "senior unsecured notes"),
    ("미지급 법인세", "income taxes payable"),
    ("리스부채", "lease liabilities"),
    ("선수수익", "deferred revenue"),
    ("무형자산", "intangible assets"),
    ("유형자산", "PP&E"),
    ("회계연도", "FY"),
]


def _kit_tables(bundle: dict) -> tuple:
    """Whole-cell English labels and label rules that the kit's generator ships in `templates/en/`.

    labels  {Korean text: English text} from `시트라벨.json` (글, which includes 식글), the 붓기 block (글, 고정말, 단위)
            and the 0. Summary frame of `요약시트.json`. Used only after the bundle's own maps, so bundle translations win.
            Formula string constants are translated with the same table (see `Translator.const`), so a label that a
            formula compares against changes on both sides together.
    rules   {번호이름, 머리꼴, 꼬리꼴}: the generator's own rules for numbered names and shared heads/tails
            (`생성기/배치_납품.라벨옮기기`)."""
    tdir = os.path.join(os.path.dirname(HERE), "templates")
    labels: dict = {}
    rules = {"번호이름": {}, "머리꼴": [], "꼬리꼴": []}
    try:
        with io.open(os.path.join(tdir, "en", "시트라벨.json"), encoding="utf-8") as f:
            lab = json.load(f)
        labels.update(lab.get("글") or {})
        labels.update(lab.get("식글") or {})
        pour = lab.get("붓기") or {}
        for key in ("글", "고정말", "단위"):
            for k, v in (pour.get(key) or {}).items():
                labels.setdefault(k, v)
        rules["번호이름"] = dict(lab.get("번호이름") or {})
        rules["머리꼴"] = [list(x) for x in (lab.get("머리꼴") or [])] + [list(x) for x in (pour.get("머리꼴") or [])]
        rules["꼬리꼴"] = [list(x) for x in (lab.get("꼬리꼴") or [])] + [list(x) for x in (pour.get("꼬리꼴") or [])]
    except (OSError, ValueError):
        pass
    try:
        with io.open(os.path.join(tdir, "ko", "요약시트.json"), encoding="utf-8") as f:
            ko_doc = json.load(f)
        with io.open(os.path.join(tdir, "en", "요약시트.json"), encoding="utf-8") as f:
            en_doc = json.load(f)
        ko, en = ko_doc.get("틀") or {}, en_doc.get("틀") or {}
        for rid, cols in ko.items():
            for col, txt in (cols or {}).items():
                tr = (en.get(rid) or {}).get(col)
                if isinstance(txt, str) and isinstance(tr, str) and txt != tr:
                    labels.setdefault(txt, tr)
        for k, v in (ko_doc.get("글") or {}).items():
            tr = (en_doc.get("글") or {}).get(k)
            if isinstance(v, str) and isinstance(tr, str):
                labels.setdefault(v, tr)
    except (OSError, ValueError):
        pass
    for k in list(labels):
        if k in bundle.get("values", {}) or not KO_RE.search(k) or not isinstance(labels[k], str) or KO_RE.search(labels[k]):
            del labels[k]
    return labels, rules


def _label_rules(rules: dict, s: str, tr):
    """The generator's rules (번호이름 · 머리꼴 · 꼬리꼴). `tr` translates the remainder. None if no rule fits."""
    for ko, en in (rules.get("번호이름") or {}).items():
        m = re.match(r"^%s (\d+)$" % re.escape(ko), s)
        if m:
            return "%s %s" % (en, m.group(1))
    for ko, en in rules.get("머리꼴") or ():
        if s.startswith(ko) and len(s) > len(ko):
            return en + tr(s[len(ko):])
    for ko, en in sorted(rules.get("꼬리꼴") or (), key=lambda x: -len(x[0])):
        if s.endswith(ko) and len(s) > len(ko):
            return tr(s[: -len(ko)]) + en
    return None


def _norm_key(s: str) -> str:
    """A label with punctuation and joiners taken out. The kit rewrites separators between releases
    (`A — B` to `A, B`, `X → Y` to `X에서 Y까지`); the words stay. Used only when no exact entry fits."""
    s = re.sub(r"에서\s*(\S+?)까지", r"\1", s)
    return re.sub(r"[^0-9A-Za-z가-힣%]+", "", s)


def _norm_index(*maps) -> dict:
    """{normalized Korean label: English} over the given maps, keeping only keys that normalize uniquely."""
    seen: dict = {}
    for m in maps:
        for k, v in m.items():
            if not isinstance(k, str) or not isinstance(v, str) or not KO_RE.search(k):
                continue
            n = _norm_key(k)
            if len(n) < 4:
                continue
            if n in seen and seen[n] != v:
                seen[n] = None
            else:
                seen.setdefault(n, v)
    return {k: v for k, v in seen.items() if v is not None}


def load_bundle():
    with io.open(BUNDLE_PATH, encoding="utf-8") as f:
        B = json.load(f)
    B["kit_labels"], B["kit_rules"] = _kit_tables(B)
    B["norm_index"] = _norm_index(B["cells"], B["kit_labels"])
    try:
        with io.open(TEMPLATE_GUIDANCE_PATH, encoding="utf-8") as f:
            B["template_guidance"] = json.load(f).get("map") or {}
    except (OSError, ValueError):
        B["template_guidance"] = {}
    return B


def _eok_usd_repl(m):
    raw = m.group(1).replace(",", "")
    try:
        val_b = float(raw) / 10.0
        if abs(val_b - round(val_b)) < 1e-9:
            return f"${int(round(val_b)):,}B"
        return f"${val_b:,.1f}B"
    except ValueError:
        return m.group(0)


def clean_units_and_punct(s: str) -> str:
    s = re.sub(r"([0-9,]+(?:\.[0-9]+)?)\s*억\s*달러", _eok_usd_repl, s)
    s = re.sub(r"프로젝트\s*(\d+)개?", r"projects: \1", s)
    s = re.sub(r"(\d+)개", r"\1", s)
    s = re.sub(r"(\d+)해", r"\1 yrs", s)
    s = re.sub(r"(\d+(?:\.\d+)?)년", r"\1 yrs", s)
    s = re.sub(r"([0-9,]+)\s*명\b", r"\1 employees", s)
    s = re.sub(r"([0-9,]+)\s*주\b", r"\1 shares", s)
    s = s.replace("「", '"').replace("」", '"').replace("『", '"').replace("』", '"')
    s = s.replace(" · ", "; ")
    return s


_DRV_PAIRS: list = []


def _driver_sentences() -> list:
    """[(Korean, English)] whole sentences of the kit's driver text frames (`templates/<lang>/동인글.json`: 지도, 설계,
    진단) that have no placeholders, longest first. The kit's tools write these sentences in Korean (동인진단 `까닭`)."""
    if not _DRV_PAIRS:
        tdir = os.path.join(os.path.dirname(HERE), "templates")
        ko, en = (_read_json(os.path.join(tdir, lang, "동인글.json")) or {} for lang in ("ko", "en"))
        pairs = {}
        for sec in ("지도", "설계", "진단"):
            for k, v in ((ko.get(sec) or {}) if isinstance(ko.get(sec), dict) else {}).items():
                e = (en.get(sec) or {}).get(k) if isinstance(en.get(sec), dict) else None
                if (isinstance(v, str) and isinstance(e, str) and len(v) >= 10 and "{" not in v and "{" not in e
                        and KO_RE.search(v) and not KO_RE.search(e)):
                    pairs[v] = e
        _DRV_PAIRS.extend(sorted(pairs.items(), key=lambda kv: -len(kv[0])) or [("", "")])
    return [p for p in _DRV_PAIRS if p[0]]


# ── acquisition-year clauses (동인진단 `_편입가름` · 사업결합 편입 해, 거친바퀴 `_판단출처`) ──────────────────────
ACQ_HEADS = [
    (re.compile(r"^편입 해와 그 앞 해 뺌\(편입 뒤 구조로 잼\):\s*(.+)$", re.S),
     lambda m, items: "acquisition year and the years before it left out (measured on the post-acquisition structure): " + items),
    (re.compile(r"^편입 해 못 뺌\(남는 해 (\d+)\):\s*(.+)$", re.S),
     lambda m, items: f"acquisition years not left out ({m.group(1)} years would remain): " + items),
    (re.compile(r"^편입 해 뺌:\s*(.+)$", re.S), lambda m, items: "acquisition years left out: " + items),
]


def _tr_acq_part(p: str):
    """One part of `<FY> 사업결합(<parts>)`: the cash paid, the PP&E added, or the threshold. None if not known."""
    p = p.strip()
    m = re.match(r"^현금 취득 (-?[\d,.]+)$", p)
    if m:
        return f"cash paid for acquisitions {m.group(1)}"
    m = re.match(r"^유형자산 사업결합 편입 (-?[\d,.]+)\(토지 · 건설중 뺀 종류 합(?:\. 변동표 합계 (-?[\d,.]+))?\)$", p)
    if m:
        return (f"PP&E added through business combinations {m.group(1)} (sum of asset classes excluding land and "
                f"construction in progress" + (f"; roll-forward total {m.group(2)})" if m.group(2) else ")"))
    m = re.match(r"^전년 매출의 (\d+)% 이상\. 판단값 (`[^`]+`)$", p)
    if m:
        return f"at least {m.group(1)}% of prior-year revenue; threshold {m.group(2)}"
    return None


def _tr_acq_item(item: str):
    """`FY2009A 사업결합(현금 취득 1,583, 전년 매출의 5% 이상. 판단값 `…`)` in English, or None."""
    m = re.match(r"^(FY\d{4}A) 사업결합\((.+)\)$", item.strip(), re.S)
    if not m:
        return None
    parts = []
    for chunk in _split_top(m.group(2), ", "):
        for p in _split_top(chunk, " · "):
            en = _tr_acq_part(p)
            if en is None:
                return None
            parts.append(en)
    return f"{m.group(1)} business combination ({'; '.join(parts)})"


def _tr_acq_clause(clause: str):
    """An acquisition-year clause (without its leading ` · `) in English, or None."""
    clause = clause.strip()
    m = re.match(r"^편입 전 해 포함\(([^()]+)\)$", clause)
    if m:
        return "range includes years before an acquisition (%s)" % ", ".join(x.strip() for x in m.group(1).split("·"))
    for rx, build in ACQ_HEADS:
        m = rx.match(clause)
        if m:
            items = [_tr_acq_item(x) for x in _split_top(m.group(m.lastindex), " · ")]
            if any(x is None for x in items):
                return None
            return build(m, "; ".join(items))
    return None


def _split_acq(s: str):
    """(text with the acquisition-year clause taken out, English clause) or None. The clause runs from ` · 편입` to the next
    `, ` outside brackets (동인진단 then goes on with the range reason) or to the end."""
    i = s.find(" · 편입 ")
    if i < 0:
        return None
    tail = s[i + 3:]
    pieces = _split_top(tail, ", ")
    clause, rest = pieces[0], ", ".join(pieces[1:])
    en = _tr_acq_clause(clause)
    if en is None:
        return None
    return s[:i] + ((", " + rest) if rest else ""), en


def translate_text(s: str, B: dict) -> str:
    if KO_RE.search(s) and " · 편입 " in s and s not in B["cells"]:
        cut = _split_acq(s)
        if cut is not None:
            head = translate_text(cut[0], B)
            if not KO_RE.search(IDENT_RE.sub("", head)):
                return f"{head}; {cut[1]}"
    if (" / " in s or SHARE_HEAD_RE.match(s)) and KO_RE.search(s):
        joined = _tr_share_joined(s, B)
        if joined is not None:
            return joined
    if s in B["values"]:
        return B["values"][s]
    if s in B["units"]:
        return B["units"][s]
    if s in B["cells"]:
        return B["cells"][s]
    if s in B.get("kit_labels", {}):
        return B["kit_labels"][s]
    tg = B.get("template_guidance") or {}
    if s in tg or s.strip() in tg:
        return tg.get(s) or tg[s.strip()]
    if s in B["sheets"]:
        return B["sheets"][s]
    if s in B.get("summary_pairs", {}):
        return B["summary_pairs"][s]

    m = ROMAN_RE.match(s)
    if m and m.group(2) in B["section_titles"]:
        return f"{m.group(1)}. {B['section_titles'][m.group(2)]}"
    if m:
        rest = translate_text(m.group(2), B)
        if not KO_RE.search(rest):
            return f"{m.group(1)}. {rest}"

    ruled = _label_rules(B.get("kit_rules") or {}, s, lambda x: translate_text(x, B))
    if ruled is not None and not KO_RE.search(ruled):
        return ruled
    hit = B.get("norm_index", {}).get(_norm_key(s))
    if hit is not None:
        return hit

    # Sheet 17 `원가줄N · <Name>` or `<NodeKey> · <Name>` compositional pattern
    m_cl = re.match(r"^원가줄(\d+)\s*[·;]\s*(.+)$", s)
    if m_cl:
        return f"Cost line {m_cl.group(1)}: {translate_text(m_cl.group(2).strip(), B)}"
    m_nk = re.match(r"^([가-힣A-Za-z.]+)\s*[·;]\s*(.+)$", s)
    if m_nk and m_nk.group(1) in NODE_KEY_MAP:
        nk_en = NODE_KEY_MAP[m_nk.group(1)]
        nm_en = translate_text(m_nk.group(2).strip(), B)
        return nk_en[:1].upper() + nk_en[1:] if nk_en.lower() == nm_en.lower() else f"{nk_en[:1].upper() + nk_en[1:]}: {nm_en}"

    # Sheet 14 cross-variable header `A × B`
    if " × " in s and KO_RE.search(s) and not s.startswith("["):
        parts = [translate_text(p.strip(), B) for p in s.split(" × ")]
        joined = " × ".join(parts)
        if not KO_RE.search(joined):
            return joined

    for ko_s, en_s in _driver_sentences():
        if s == ko_s:
            return en_s
    if re.search(r", 홀로 -?[\d.]+%\)", s):
        left_out = _tr_left_out(s)
        if left_out is not None:
            return left_out

    # Run structured multi-clause regexes BEFORE generic suffix stripping (so `[도구] ... 변동률` isn't split by ` 변동률`)
    if KO_RE.search(s):
        out = s
        for rx, rep in STRUCTURED_REGEXES:
            out = rx.sub(rep, out)
        if out != s and not KO_RE.search(out):
            return out.replace(" · ", "; ")

    # 1.3.0: sheet references `N번 <name>` (Korean kit 1.3.0 labels) and lists joined with ` · `, part by part
    m_ref = re.match(r"^(\d{1,2})번(?: (.+))?$", s)
    if m_ref:
        rest = m_ref.group(2)
        rest_en = translate_text(rest, B) if rest else ""
        if not KO_RE.search(rest_en):
            return f"Sheet {m_ref.group(1)}" + (f" {rest_en}" if rest_en else "")
    if " · " in s and KO_RE.search(s) and not s.startswith("["):
        parts = [translate_text(p.strip(), B) if KO_RE.search(p) else p.strip() for p in s.split(" · ")]
        if not any(KO_RE.search(p) for p in parts):
            return "; ".join(parts)

    for ko_suf, en_suf in B["suffix_rules"]:
        if s.endswith(ko_suf) and not s.startswith("["):
            stem = s[: -len(ko_suf)]
            if " · " in stem:
                stem_en = "; ".join(translate_text(x.strip(), B) for x in stem.split(" · "))
            else:
                stem_en = translate_text(stem, B)
            return stem_en + en_suf

    for ko_pre, en_pre in B["prefix_rules"]:
        if s.startswith(ko_pre) and not any(s.startswith(x) for x in ("실적 매출채권", "실적 재고자산", "실적 매입채무", "실적 기타순운전자본")):
            rest = s[len(ko_pre) :]
            return en_pre + translate_text(rest, B)

    if KO_RE.search(s):
        out = s
        for rx, rep in STRUCTURED_REGEXES:
            out = rx.sub(rep, out)
        if KO_RE.search(out):
            for ko_s, en_s in _driver_sentences():
                if ko_s in out:
                    out = out.replace(ko_s, en_s)
            for ko_tok, en_tok in DYNAMIC_SUBS:
                if ko_tok in out:
                    out = out.replace(ko_tok, en_tok)
            out = clean_units_and_punct(out)
        else:
            out = out.replace(" · ", "; ")
        return out
    return s


def replace_sheet_refs(formula: str, sheets_map: dict) -> str:
    for ko, en in sorted(sheets_map.items(), key=lambda kv: -len(kv[0])):
        if ko != en:
            formula = formula.replace(f"'{ko}'!", f"'{en}'!")
    return formula


STR_RE = re.compile(r'"((?:[^"]|"")*)"')
REF_RE = re.compile(r"(?:'((?:[^']|'')+)'!)?\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?(?![\w(])")
SHEET_REF_RE = re.compile(r"'((?:[^']|'')+)'!")
CMP_RE = re.compile(r'\s*(<>|=)\s*("(?:[^"]|"")*"|\{(?:"(?:[^"]|"")*"\s*[,;]?\s*)+\})')
SEARCH_FUNCS = ("SEARCH", "FIND", "SEARCHB", "FINDB")
DV_MESSAGES = {"입력 오류": "Input error", "목록에서 고르십시오: ": "Choose from the list: "}
CUSTOM_PROP_NAMES = {
    "DCF_좌표지도_지문": "DCF_coordinate_map_fingerprint",
    "DCF_부은_워크북": "DCF_filled_workbook",
}


def _string_mask(f: str) -> list:
    """True for every character inside a string constant (quotes included)."""
    mask = [False] * len(f)
    inq = False
    i = 0
    while i < len(f):
        ch = f[i]
        if inq:
            mask[i] = True
            if ch == '"':
                if i + 1 < len(f) and f[i + 1] == '"':
                    mask[i + 1] = True
                    i += 2
                    continue
                inq = False
        elif ch == '"':
            inq = True
            mask[i] = True
        i += 1
    return mask


def _call_args(f: str, mask: list, open_idx: int):
    """Top-level argument spans of the call whose '(' is at open_idx -> ([(start, end)], close_idx) or (None, None)."""
    depth = 0
    a0 = open_idx + 1
    args = []
    for i in range(open_idx + 1, len(f)):
        if mask[i]:
            continue
        ch = f[i]
        if ch in "({":
            depth += 1
        elif ch in ")}":
            if depth == 0 and ch == ")":
                args.append((a0, i))
                return args, i
            depth -= 1
        elif ch == "," and depth == 0:
            args.append((a0, i))
            a0 = i + 1
    return None, None


def _calls(f: str, mask: list, names) -> list:
    """(name, open_idx) for every call of a function in `names` outside string constants."""
    out = []
    for m in re.finditer(r"(?<![A-Za-z0-9_.])(%s)\(" % "|".join(names), f):
        if not mask[m.start()]:
            out.append((m.group(1), m.end() - 1))
    return out


def _unq(lit: str) -> str:
    return lit[1:-1].replace('""', '"')


def _q(s: str) -> str:
    return '"' + s.replace('"', '""') + '"'


def _ref_cells(expr: str, own_sheet: str, limit: int = 20000) -> set:
    """(sheet, coordinate) of every cell an expression refers to (Korean sheet names, as in the source workbook)."""
    from openpyxl.utils import column_index_from_string, get_column_letter
    out = set()
    mask = _string_mask(expr)
    for m in REF_RE.finditer(expr):
        if mask[m.start()]:
            continue
        sheet = m.group(1).replace("''", "'") if m.group(1) else own_sheet
        c1, r1 = column_index_from_string(m.group(2)), int(m.group(3))
        c2, r2 = (column_index_from_string(m.group(4)), int(m.group(5))) if m.group(4) else (c1, r1)
        if (abs(c2 - c1) + 1) * (abs(r2 - r1) + 1) > limit:
            continue
        for c in range(min(c1, c2), max(c1, c2) + 1):
            for r in range(min(r1, r2), max(r1, r2) + 1):
                out.add((sheet, f"{get_column_letter(c)}{r}"))
    return out


class Translator:
    """One translation for every Korean string, shared by text cells and formula string constants.

    A formula that compares a cell against a string constant (`=D35="제외"`, `LEFT(J10,6)="명시적 제외"`,
    `SEARCH("줄 없음",G10:G18)`) keeps working only if the constant and the cell text change together.
    `scan()` reads every formula first and records those constants and the cells they read; `cell()` then
    translates a text cell so that it still equals / starts with / contains the translated constant."""

    def __init__(self, B: dict, author: "AuthorText | None" = None):
        self.B = B
        self.author = author
        self.lit_map = dict(B["values"])
        self.lit_map.update(B["wildcards"])
        self.lit_map.update(B["fx_literals"])
        self.search_map = dict(B.get("search_literals") or {})
        self.consts: set = set()
        self.left_at: dict = {}     # (sheet, coord) -> {Korean prefix literal}
        self.search_at: dict = {}   # (sheet, coord) -> {Korean substring literal}
        self.notes: list = []

    def const(self, s: str) -> str:
        if not KO_RE.search(s):
            return s
        if s in self.lit_map:
            return self.lit_map[s]
        if s in self.search_map:
            return self.search_map[s]
        if s in self.B.get("kit_labels", {}):
            return self.B["kit_labels"][s]
        return translate_text(s, self.B)

    # ── pass 1 ──────────────────────────────────────────────────────────────
    def scan(self, f: str, own_sheet: str) -> None:
        if not isinstance(f, str) or not f.startswith("="):
            return
        for m in STR_RE.finditer(f):
            lit = m.group(1).replace('""', '"')
            if KO_RE.search(lit):
                self.consts.add(lit)
        mask = _string_mask(f)
        for name, op in _calls(f, mask, ("LEFT",)):
            args, close = _call_args(f, mask, op)
            if not args or len(args) != 2:
                continue
            cm = CMP_RE.match(f, close + 1)
            if not cm:
                continue
            lits = [_unq(x.group(0)) for x in STR_RE.finditer(cm.group(2))]
            lits = [x for x in lits if KO_RE.search(x)]
            if lits:
                for cell in _ref_cells(f[args[0][0]:args[0][1]], own_sheet):
                    self.left_at.setdefault(cell, set()).update(lits)
        for name, op in _calls(f, mask, SEARCH_FUNCS):
            args, close = _call_args(f, mask, op)
            if not args or len(args) < 2:
                continue
            needle = f[args[0][0]:args[0][1]].strip()
            if not (needle.startswith('"') and needle.endswith('"')):
                continue
            lit = _unq(needle)
            if KO_RE.search(lit):
                for cell in _ref_cells(f[args[1][0]:args[1][1]], own_sheet):
                    self.search_at.setdefault(cell, set()).add(lit)

    # ── text cells ──────────────────────────────────────────────────────────
    def cell(self, sheet: str, coord: str, v: str) -> str:
        if v in self.consts:
            return self.const(v)
        if self.author is not None and self.author.only(v):
            return v            # the author's own words: a partial word-swap would only garble them
        out = self._protected(v)
        for lit in sorted(self.left_at.get((sheet, coord), ()), key=len, reverse=True):
            if v.startswith(lit):
                en = self.const(lit)
                if not out.startswith(en):
                    rest = v[len(lit):]
                    rest_en = translate_text(rest.strip(), self.B) if rest.strip() else ""
                    out = en + ((" " if rest[:1] in "( " else " ") + rest_en if rest_en else "")
                break
        for lit in sorted(self.search_at.get((sheet, coord), ()), key=len, reverse=True):
            en = self.const(lit)
            had, has = lit.lower() in v.lower(), en.lower() in out.lower()
            if had and not has:
                out2 = translate_text(v.replace(lit, en), self.B)
                out = out2 if en.lower() in out2.lower() else f"{out}; {en}"
            elif has and not had:
                self.notes.append(f"{sheet}!{coord}: English text contains the formula's search text {en!r} that the Korean text did not")
        return out

    def _protected(self, v: str) -> str:
        """translate_text, with the author's English counterparts put in first (summary manuscript) and the
        author's other Korean strings (segment and cost-line names) held out of the word-swap."""
        pairs = self.B.get("summary_pairs") or {}
        w = v
        for k in sorted((k for k in pairs if len(k) >= 8 and k in w), key=len, reverse=True):
            w = w.replace(k, pairs[k])
        if w != v and not KO_RE.search(w):
            return w
        plain = translate_text(w, self.B) if KO_RE.search(w) else w
        if not KO_RE.search(plain) or self.author is None:
            return plain
        held = []
        for t in self.author.strings:
            if t in w:
                w = w.replace(t, "\uE000%d\uE001" % len(held))
                held.append(t)
        if not held:
            return plain
        out = translate_text(w, self.B) if KO_RE.search(w) else w
        for i, t in enumerate(held):
            out = out.replace("\uE000%d\uE001" % i, t)
        return out if self._kit_korean(out) <= self._kit_korean(plain) else plain

    def _kit_korean(self, text: str) -> int:
        """Korean characters left once the author's strings, quoted source titles and kit identifiers are taken out."""
        for t in self.author.strings if self.author is not None else ():
            if t in text:
                text = text.replace(t, " ")
        return len(KO_RE.findall(IDENT_RE.sub("", QUOTE_RE.sub("", text))))

    # ── formulas ────────────────────────────────────────────────────────────
    def formula(self, f: str, where: str | None = None) -> str:
        B = self.B
        if where and where in B["fx_cells"]:
            patch = B["fx_cells"][where]
            if patch["찾기"] in f:
                f = f.replace(patch["찾기"], patch["바꾸기"])
        # A string constant whose English depends on its neighbours in the formula (`"…비관의 "&TEXT(x)&"배"`). Translated
        # here as a phrase, so the bare constant (`배`, the unit cell `x`) keeps its own table entry.
        for rx, rep in B.get("fx_phrases") or ():
            f = re.sub(rx, rep, f)
        f = replace_sheet_refs(f, B["sheets"])
        f = self._fix_left(f)

        def lit_sub(m):
            s = m.group(1).replace('""', '"')
            if not KO_RE.search(s):
                return m.group(0)
            return _q(self.const(s))

        return STR_RE.sub(lit_sub, f)

    def _fix_left(self, f: str) -> str:
        """`LEFT(x,n)="글"` and `LEFT(x,{n1,n2})={"글1","글2"}`: translate the constants and set n to their new lengths."""
        mask = _string_mask(f)
        edits = []
        for name, op in _calls(f, mask, ("LEFT",)):
            args, close = _call_args(f, mask, op)
            if not args or len(args) != 2:
                continue
            cm = CMP_RE.match(f, close + 1)
            if not cm:
                continue
            lits = [_unq(x.group(0)) for x in STR_RE.finditer(cm.group(2))]
            if not any(KO_RE.search(x) for x in lits):
                continue
            en = [self.const(x) for x in lits]
            n_raw = f[args[1][0]:args[1][1]].strip()
            if cm.group(2).startswith("{"):
                n_new = "{" + ",".join(str(len(x)) for x in en) + "}"
                rhs = "{" + ",".join(_q(x) for x in en) + "}"
            else:
                n_new = str(len(en[0]))
                rhs = _q(en[0])
            if re.fullmatch(r'LEN\("(?:[^"]|"")*"\)', n_raw) and not cm.group(2).startswith("{"):
                continue            # LEFT(x,LEN("글"))="글": both constants are translated alike below
            if not (re.fullmatch(r"\d+", n_raw) or re.fullmatch(r"\{\s*\d+(\s*[,;]\s*\d+)*\s*\}", n_raw)):
                self.notes.append(f"LEFT length is not a number ({n_raw[:30]}); left as is")
                continue
            edits.append((args[1][0], args[1][1], n_new))
            edits.append((cm.start(2), cm.end(2), rhs))
        for a, b, txt in sorted(edits, reverse=True):
            f = f[:a] + txt + f[b:]
        return f


def _font_en(name, B: dict):
    """English font for a Korean font name (`fonts` in the bundle: `map`, then `default`)."""
    spec = B.get("fonts") or {}
    return (spec.get("map") or {}).get(name) or spec.get("default") or "Calibri"


def english_styles(wb, B: dict) -> dict:
    """Font names and cell style names the reader sees in Excel (Home > Font, Cell Styles) in English.

    The generator writes every font as `맑은 고딕` and names its cell styles in Korean (`값_입력`). Fonts are replaced in
    place in the workbook's font list, so every cell, named style and conditional format keeps its font index; only
    the name changes. Call this last, just before saving: openpyxl rebuilds the font index by value on the next lookup."""
    from copy import copy as _copy
    from openpyxl.utils.indexed_list import IndexedList
    n_fonts = n_styles = 0
    fonts = []
    for f in wb._fonts:
        if f is not None and KO_RE.search(f.name or ""):
            f = _copy(f)
            f.name = _font_en(f.name, B)
            n_fonts += 1
        fonts.append(f)
    wb._fonts = IndexedList(fonts)
    for d in (wb._differential_styles.styles or ()):
        if getattr(d, "font", None) is not None and KO_RE.search(d.font.name or ""):
            nf = _copy(d.font)
            nf.name = _font_en(d.font.name, B)
            d.font = nf
            n_fonts += 1
    names = B.get("named_styles") or {}
    taken = {ns.name for ns in wb._named_styles}
    for k, ns in enumerate(wb._named_styles):
        if ns.font is not None and KO_RE.search(ns.font.name or ""):
            nf = _copy(ns.font)
            nf.name = _font_en(ns.font.name, B)
            object.__setattr__(ns, "font", nf)      # not NamedStyle.__setattr__: that re-adds the font and moves its index
        if KO_RE.search(ns.name or ""):
            new = names.get(ns.name) or "ADDER_style_%d" % k
            while new in taken:
                new += "_"
            taken.add(new)
            ns.name = new
            n_styles += 1
    return {"fonts": n_fonts, "styles": n_styles}


def scrub_openpyxl_props(wb):
    wb.properties.creator = "ADDER Valuation Kit"
    wb.properties.lastModifiedBy = ""
    wb.properties.company = ""
    wb.properties.manager = ""
    wb.properties.description = ""
    wb.properties.keywords = ""
    wb.properties.subject = ""
    wb.properties.category = ""
    if KO_RE.search(wb.properties.title or ""):
        t = translate_text(wb.properties.title, _CURRENT_B) if _CURRENT_B else ""
        wb.properties.title = "" if KO_RE.search(t) else t


def recalc_with_excel(xlsx_path: str) -> bool:
    if os.name != "nt":
        return False
    try:
        import pythoncom
        import win32com.client
    except ImportError:
        return False

    abs_p = os.path.abspath(xlsx_path)
    pythoncom.CoInitialize()
    app = None
    try:
        app = win32com.client.DispatchEx("Excel.Application")
        app.Visible = False
        app.DisplayAlerts = False
        wb = app.Workbooks.Open(abs_p)
        try:
            wb.RemovePersonalInformation = True
        except Exception:
            pass
        for prop in ("Author", "Last Author", "Manager", "Company", "Comments", "Keywords", "Subject", "Category"):
            try:
                wb.BuiltinDocumentProperties(prop).Value = "ADDER Valuation Kit" if prop == "Author" else ""
            except Exception:
                pass
        app.CalculateFullRebuild()
        wb.Save()
        wb.Close(SaveChanges=False)
        return True
    except Exception:
        return False
    finally:
        if app is not None:
            try:
                app.Quit()
            except Exception:
                pass
        pythoncom.CoUninitialize()


KIT_SCRIPTS = os.path.join(os.path.dirname(HERE), "스크립트")
SKIP_ASSUMPTION_PREFIX = ("가정_예시", "가정_템플릿", "가정_스키마")


def _read_json(p):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _kit_root(src_path: str, assumptions: str | None = None):
    """The working folder of the run (the one holding `_raw/`): the workbook's folder or its parent (`짓기/`), else
    the folder of the assumptions file given with `--assumptions` (a workbook copied out of the run folder)."""
    d = os.path.dirname(os.path.abspath(src_path))
    cands = [d, os.path.dirname(d)]
    if assumptions:
        cands.append(os.path.dirname(os.path.abspath(assumptions)))
    for cand in cands:
        if os.path.isdir(os.path.join(cand, "_raw")):
            return cand
    return None


def _assumption_hashes(doc) -> set:
    if KIT_SCRIPTS not in sys.path:
        sys.path.insert(0, KIT_SCRIPTS)
    try:
        import 가정해시  # noqa: PLC0415
        return {가정해시.전체(doc), 가정해시.값(doc)}
    except Exception:  # noqa: BLE001
        return set()


def find_assumptions(root: str | None, want_hash: str | None = None):
    """The assumptions file of this run: the one whose hash the Korean summary record carries, else the path
    the last workbook close wrote, else the only `가정*.json` in the folder. None if it cannot be told."""
    if not root:
        return None
    cands = sorted(
        os.path.join(root, n) for n in os.listdir(root)
        if n.endswith(".json") and n.startswith("가정") and not n.startswith(SKIP_ASSUMPTION_PREFIX))
    if want_hash:
        for c in cands:
            doc = _read_json(c)
            if doc is not None and want_hash in _assumption_hashes(doc):
                return c
    close = _read_json(os.path.join(root, "짓기", "워크북마감.json")) or {}
    p = ((close.get("가정") or {}).get("경로")) if isinstance(close, dict) else None
    if p and os.path.isfile(p) and os.path.abspath(os.path.dirname(p)) == os.path.abspath(root):
        return p
    return cands[0] if len(cands) == 1 else None


def _build_en_summary(assumptions: str, root: str):
    """English summary record built by the kit's own `요약글.py --언어 en` into a temporary file (the run's
    `_raw/` is not touched). Lines that need an English manuscript (`_raw/요약원고.en.json`) stay out."""
    script = os.path.join(KIT_SCRIPTS, "요약글.py")
    if not os.path.isfile(script):
        return None, "요약글.py not found"
    tmp = tempfile.mkdtemp(prefix="adder_en_summary_")
    out = os.path.join(tmp, "요약글.en.json")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    try:
        r = subprocess.run([sys.executable, "-X", "utf8", script, assumptions, "--언어", "en", "--낼", out],
                           cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=600, env=env)
        doc = _read_json(out)
        if doc is None:
            return None, "요약글.py --언어 en wrote nothing (exit %s): %s" % (r.returncode, (r.stdout + r.stderr).strip()[-300:])
        return doc, None
    except (OSError, subprocess.SubprocessError) as e:
        return None, "요약글.py --언어 en failed: %s" % e
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def summary_pairs(src_path: str, B: dict, assumptions: str | None = None, summary_en: str | None = None):
    """{Korean 0. Summary text: English text}, paired line by line (section id, line id) between the Korean
    summary record the workbook was poured from (`_raw/요약글.json`) and an English record of the same
    assumptions: `summary_en`, else `_raw/요약글.en.json` when its assumptions hash matches, else one built
    now with `요약글.py --언어 en`. Returns (pairs, assumptions path, note)."""
    root = _kit_root(src_path, assumptions)
    ko = _read_json(os.path.join(root, "_raw", "요약글.json")) if root else None
    if not isinstance(ko, dict):
        return _summary_label_pairs(), assumptions, (
            "no Korean summary record (_raw/요약글.json) next to the workbook" + (
                "" if root else "; for a workbook copied out of the run folder, give the run's assumptions file "
                "with --assumptions so the record is read from that folder"))
    want = ko.get("가정해시")
    assumptions = assumptions or find_assumptions(root, want)
    en, note = None, None
    if summary_en:
        en = _read_json(summary_en)
        note = None if isinstance(en, dict) else "cannot read %s" % summary_en
    if en is None:
        disk = _read_json(os.path.join(root, "_raw", "요약글.en.json"))
        if isinstance(disk, dict) and disk.get("가정해시") == want:
            en = disk
    if en is None and assumptions:
        en, note = _build_en_summary(assumptions, root)
    if not isinstance(en, dict):
        return _summary_label_pairs(), assumptions, note or "no English summary record and no assumptions file to build one"
    sett = _read_json(os.path.join(KIT_SCRIPTS, "요약시트설정.json")) or {}
    words_ko = ((_read_json(os.path.join(os.path.dirname(HERE), "templates", "ko", "요약시트.json")) or {}).get("글") or {})
    words_en = ((_read_json(os.path.join(os.path.dirname(HERE), "templates", "en", "요약시트.json")) or {}).get("글") or {})
    pairs = {}

    def put(k, e):
        if isinstance(k, str) and isinstance(e, str) and KO_RE.search(k) and k.strip() and e.strip() and not KO_RE.search(e):
            pairs.setdefault(k.strip(), e.strip())

    put((ko.get("머리") or {}).get("안내"), (en.get("머리") or {}).get("안내"))
    en_secs = {g.get("id"): g for g in en.get("구획") or [] if isinstance(g, dict)}
    for g in ko.get("구획") or []:
        if not isinstance(g, dict):
            continue
        cfg = (sett.get("구획") or {}).get(g.get("id")) or {}
        en_lines = {d.get("id"): d for d in (en_secs.get(g.get("id")) or {}).get("줄") or [] if isinstance(d, dict)}
        for d in g.get("줄") or []:
            if not isinstance(d, dict):
                continue
            e = en_lines.get(d.get("id")) or {}
            val = lambda dd, kk: ("%s" % dd.get(kk)).strip() if dd.get(kk) not in (None, "") else ""  # noqa: E731
            for key in ("글", "머리", "이름", "지금"):
                k_txt, e_txt = val(d, key), val(e, key)
                if k_txt and not e_txt and not KO_RE.search(k_txt):
                    e_txt = k_txt
                put(k_txt, e_txt)
            if val(d, "이름"):              # scenario rows: `<head> · <name>` (붓기 이름잇기)
                head = d["id"]
                head_en = B["values"].get(head, head)
                joint = cfg.get("이름잇기", " · ")
                e_name = val(e, "이름") or ("" if KO_RE.search(val(d, "이름")) else val(d, "이름"))
                if e_name:
                    put(head + joint + val(d, "이름"), head_en + joint + e_name)
            pre = cfg.get("앞문단") or {}
            if pre and val(d, "글"):        # signal rows: `지금: …` paragraph, then `바뀌면: <글>`
                ko_parts = ["%s%s" % (words_ko.get(nm) or "", val(d, k)) for k, nm in pre.items() if val(d, k)]
                en_parts = ["%s%s" % (words_en.get(nm) or "", val(e, k)) for k, nm in pre.items() if val(e, k)]
                lead = cfg.get("글앞말") or ""
                if ko_parts and len(en_parts) == len(ko_parts) and val(e, "글"):
                    put("\n".join(ko_parts + [(words_ko.get(lead) or "") + val(d, "글")]),
                        "\n".join(en_parts + [(words_en.get(lead) or "") + val(e, "글")]))
    _manuscript_pairs(root, put)
    for k, e in _summary_label_pairs().items():
        put(k, e)
    return pairs, assumptions, note


SUMMARY_LABEL_KEYS = ("회사머리",)


def _summary_label_pairs() -> dict:
    """{Korean label: English label} for the company row heads of 0. Summary (`회사머리` in templates/ko and templates/en
    요약글.json, same keys). 요약글.py --언어 en leaves a company line out when there is no English manuscript
    (`_raw/요약원고.en.json`), so its head never pairs from the records; a run that wrote the company lines in English
    in the assumptions file kept 0. Summary C14 to C17 in Korean."""
    base = os.path.join(os.path.dirname(HERE), "templates")
    ko = _read_json(os.path.join(base, "ko", "요약글.json")) or {}
    en = _read_json(os.path.join(base, "en", "요약글.json")) or {}
    out = {}
    for key in SUMMARY_LABEL_KEYS:
        k_map, e_map = ko.get(key), en.get(key)
        if not (isinstance(k_map, dict) and isinstance(e_map, dict)):
            continue
        for k, v in k_map.items():
            e = e_map.get(k)
            if isinstance(v, str) and isinstance(e, str) and KO_RE.search(v) and e.strip() and not KO_RE.search(e):
                out.setdefault(v.strip(), e.strip())
    return out


def _manuscript_pairs(root: str | None, put) -> None:
    """The author's manuscripts `_raw/요약원고.ko.json` and `_raw/요약원고.en.json` (same keys): each Korean string
    and its English counterpart at the same place. 16. Narrative_and_numbers and 0. Summary carry these texts."""
    if not root:
        return
    ko = _read_json(os.path.join(root, "_raw", "요약원고.ko.json"))
    en = _read_json(os.path.join(root, "_raw", "요약원고.en.json"))

    def walk(a, b):
        if isinstance(a, dict) and isinstance(b, dict):
            for k, v in a.items():
                if k in b:
                    walk(v, b[k])
        elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
            for x, y in zip(a, b):
                walk(x, y)
        elif isinstance(a, str) and isinstance(b, str):
            put(a, b)
    walk(ko, en)


# ── self-check ──────────────────────────────────────────────────────────────
def _korean_strings(doc) -> set:
    out = set()

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str) and KO_RE.search(x):
            out.add(x.strip())
    walk(doc)
    return out


def _template_texts() -> set:
    """Korean strings in the kit's own assumption templates and examples (guidance the author is meant to replace)."""
    root = os.path.dirname(HERE)
    out = set()
    try:
        names = os.listdir(root)
    except OSError:
        return out
    for n in names:
        if n.endswith(".json") and n.startswith(("가정_템플릿", "가정_예시")):
            out |= _korean_strings(_read_json(os.path.join(root, n)))
    return out


AUTHOR_MIN = 4                # shorter assumptions strings (`기준`, `능력`) are too common to tell the author's words apart
# `sec_원천.py` A2 tag notes (`… (소계 대조)`, `계산: …`, `보정: …`) are tool text even when the author copied them into
# the assumptions file: the export translates them, and if it cannot they count as Korean
# the open-line note of 공시채움 ⑦ (`확인 불가: 빈칸(…)`) is tool text too; held as the author's words
# it went through the export in Korean and the check let it pass
TOOL_TEXT_RE = re.compile(r"도구 채움|\.py\b|^\d+번 \d+|^확인 불가: 빈칸\(엔진은 0 으로 읽는다\)|\(소계 대조\)|계산: (?:CommonStock|매출 \u2212|자산총계|주식 클래스별|dei:|"
                          r"\*\*가중평균|67 이자수익)|보정: (?:OperatingExpenses|합산 )|관측\.잔여기간\(경로 |리스판정 --고치기: 금융리스 몫")
QUOTE_RE = re.compile(r'"[^"]*"|「[^」]*」|『[^』]*』')


def _kit_vocabulary(B: dict) -> list:
    """Every Korean key the export's own tables know (bundle maps, kit labels, phrase and code tables)."""
    out = []
    for key in ("values", "units", "cells", "fx_literals", "section_titles", "kit_labels", "search_literals"):
        out += [k for k in (B.get(key) or {}) if isinstance(k, str)]
    for pair in list(B.get("suffix_rules") or []) + list(B.get("prefix_rules") or []):
        out.append(pair[0])
    out += [k for k, _ in DYNAMIC_SUBS] + list(NODE_KEY_MAP) + list(VAR_CODE_MAP)
    out += list(REMAINING_PATH_EN)        # 잔여기간.py path names also sit in the assumptions file (관측.잔여기간.경로)
    return out


class AuthorText:
    """Korean text the author wrote in the assumptions file (scenario stories, evidence notes, names), which the
    export cannot translate. Left out: strings a kit tool wrote there (`도구 채움 …`, `… · 공시채움.py`), strings the
    kit's tables translate in full (enum values such as `매출액비율`), and strings shorter than AUTHOR_MIN.
    Strings also found in the kit's own assumption templates are template guidance the author left in place."""

    def __init__(self, path: str | None, B: dict | None, extra=()):
        doc = _read_json(path) if path else None
        self.templates = _template_texts()
        self.all = _korean_strings(doc)
        for p in extra:                       # the author's Korean summary manuscript (`_raw/요약원고.ko.json`)
            self.all |= _korean_strings(_read_json(p))
        self.exact = set()
        for t in self.all:
            if TOOL_TEXT_RE.search(t):
                continue
            if B is not None and not KO_RE.search(translate_text(t, B)):
                continue
            self.exact.add(t)
        # kit vocabulary (enum values such as `물가연동`, labels such as `신용스프레드`) is translated, not held out
        vocab = "\n".join(_kit_vocabulary(B)) if B is not None else ""
        self.strings = sorted((t for t in self.exact if len(t) >= AUTHOR_MIN and t not in vocab and t not in self.templates),
                              key=len, reverse=True)

    def only(self, text: str) -> bool:
        """Every Korean character in `text` belongs to the author's strings (file names and flags aside)."""
        if not isinstance(text, str) or not KO_RE.search(text):
            return False
        if text.strip() in self.exact:
            return True
        rest, hit = text, False
        for t in self.strings:
            if t in rest:
                rest, hit = rest.replace(t, " "), True
        return hit and not KO_RE.search(IDENT_RE.sub("", rest))

    def kind(self, orig, en: str):
        """'template', 'author', 'quote' or None for a cell whose English text still has Korean."""
        o = orig.strip() if isinstance(orig, str) else ""
        if o and o in self.templates and o in self.all:
            return "template"
        if self.only(o) or self.only(en):
            return "author"
        if not KO_RE.search(IDENT_RE.sub("", QUOTE_RE.sub("", en))):
            return "quote"
        return None


SOFFICE_PLACES = (
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    "/opt/homebrew/bin/soffice",
    "/usr/local/bin/soffice",
    "/usr/bin/soffice",
    "/usr/bin/libreoffice",
    "/snap/bin/libreoffice",
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
)


def _find_soffice():
    """LibreOffice executable: DCF_SOFFICE, then soffice or libreoffice on PATH, then the usual install places. None if absent."""
    import shutil as _sh
    given = os.environ.get("DCF_SOFFICE")
    if given and os.path.isfile(given):
        return given
    for name in ("soffice", "libreoffice"):
        hit = _sh.which(name)
        if hit:
            return hit
    for place in SOFFICE_PLACES:
        if os.path.isfile(place):
            return place
    return None


def _recalc_copy(path: str, tmp: str, tag: str):
    """A recalculated copy of the workbook -> (path or None, engine or reason)."""
    import shutil as _sh
    plain = os.path.join(tmp, f"{tag}.xlsx")
    wb = openpyxl.load_workbook(path)
    wb.save(plain)                      # openpyxl drops cached values: every formula is computed afresh
    so = _find_soffice()
    if so:
        try:
            out_dir = os.path.join(tmp, f"{tag}_lo")
            os.makedirs(out_dir, exist_ok=True)
            prof = "-env:UserInstallation=file://" + os.path.join(tmp, f"{tag}_lo_prof").replace(os.sep, "/")
            subprocess.run([so, prof, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", out_dir, plain],
                           check=True, capture_output=True, timeout=300)
            out = os.path.join(out_dir, os.path.basename(plain))
            if not os.path.isfile(out):
                return None, "LibreOffice failed: no output file"
            dst = os.path.join(tmp, f"{tag}.recalc.xlsx")
            _sh.copy(out, dst)
            return dst, "LibreOffice"
        except Exception as e:  # noqa: BLE001
            return None, "LibreOffice failed: %s" % e
    if recalc_with_excel(plain):
        return plain, "Excel"
    return None, "no recalculation engine (LibreOffice or Excel) on this machine"


def _cell_state(v):
    if isinstance(v, bool):
        return ("b", v)
    if isinstance(v, (int, float)):
        return ("n", float(v))
    if isinstance(v, str) and (v.startswith("#") and v.rstrip("!?0/").upper() in (
            "#REF", "#NAME", "#VALUE", "#DIV", "#N/A", "#NUM", "#NULL") or v.startswith("Err:")):
        return ("e", v)
    if v is None or v == "":
        return ("0", None)
    return ("t", None)


def _compare_recalc(ko_path: str, en_path: str, limit: int = 40) -> dict:
    """Cell-by-cell parity of the computed values: numbers, booleans, errors, blanks. Text may differ (language)."""
    a = openpyxl.load_workbook(ko_path, data_only=True)
    b = openpyxl.load_workbook(en_path, data_only=True)
    diffs, n = [], 0
    checks = None
    for idx, (wa, wb_) in enumerate(zip(a.worksheets, b.worksheets)):
        if wb_.title.startswith("15."):
            checks = wb_.title
        for row in wa.iter_rows():
            for c in row:
                x, y = _cell_state(c.value), _cell_state(wb_[c.coordinate].value)
                same = x == y
                if x[0] == "n" and y[0] == "n":
                    same = abs(x[1] - y[1]) <= 1e-9 * max(1.0, abs(x[1]), abs(y[1]))
                elif {x[0], y[0]} <= {"t", "0"}:
                    same = True
                if not same:
                    n += 1
                    if len(diffs) < limit:
                        diffs.append(f"'{wb_.title}'!{c.coordinate}: Korean {c.value!r} / English {wb_[c.coordinate].value!r}")
    in_checks = sum(1 for d in diffs if checks and d.startswith(f"'{checks}'!"))
    return {"cells_differing": n, "shown": diffs, "checks_sheet_cells_differing_shown": in_checks}


def table_translation(text, B: dict | None):
    """The kit table's English for a whole Korean cell text (values, units, cells, kit labels), or None."""
    if B is None or not isinstance(text, str) or text.startswith("=") or not KO_RE.search(text):
        return None
    for key in ("values", "units", "cells", "kit_labels"):
        hit = (B.get(key) or {}).get(text)
        if isinstance(hit, str):
            return hit
    return None


def self_check(src_copy: str, dst_path: str, author: "AuthorText", recalc_check: bool = True, notes=(),
               B: dict | None = None, coupled=frozenset()) -> dict:
    """What the user receives, checked after the export:
    korean_cells    text or formula cells with a Korean word (Hangul) once kit file names, command flags and setting keys
                    are taken out (must be 0). This also counts the author's own Korean, template guidance
                    left in place and Korean quoted from a source too: the user receives an English workbook, and a kit
                    tool's note held as the author's words (the open-line note of lines 132 and 135, Caterpillar) went
                    through as "Korean cells left: 0". Each entry names the kind in brackets
    mistranslated   text cells whose Korean source has an entry in the kit tables (values, units, cells, kit labels)
                    but whose English is something else (must be 0). A formula fragment that wins over the table
                    (`배` as a unit becoming `x the bear value`) shows here. Cells a formula reads with LEFT or
                    SEARCH (`coupled`, {(Korean sheet name, coordinate)}) are left out: their text follows the formula.
    kept_author     no longer filled (kept for readers of older results): author text is in korean_cells
    kept_template_guidance  no longer filled: template guidance is in korean_cells
    kept_quoted_source      cells whose only non-English characters are corner brackets (「…」) with no Hangul inside
    kept_kit_names          cells whose only Korean is kit file names, command flags and setting keys (`공시채움.py`)
    notes                   the translator's notes, then one `Kept in Korean (…)` note per kind above with every address
    korean_other    Korean in sheet names, defined names (workbook and sheet scope), font and cell style names,
                    comments (text and author), data validation, document and custom properties
    kept_names      hidden defined names the bundle's `kept_names` allows (other kit tools look them up by name)
    broken_links    hyperlinks, formulas or defined names that name a sheet the workbook does not have
    recalc          both workbooks recalculated; every computed number, boolean, error and blank must match
                    (15. Checks included)"""
    wb = openpyxl.load_workbook(dst_path)
    src = openpyxl.load_workbook(src_copy)
    names = set(wb.sheetnames)
    ko_cells, kept, kept_tpl, kept_quote, kept_ident, other, broken, wrong = [], [], [], [], [], [], [], []
    for idx, ws in enumerate(wb.worksheets):
        sws = src.worksheets[idx] if idx < len(src.worksheets) else None
        if sws is not None and B is not None:
            for row in sws.iter_rows():
                for c in row:
                    want = table_translation(c.value, B)
                    if want is None or (sws.title, c.coordinate) in coupled:
                        continue
                    got = ws[c.coordinate].value
                    if isinstance(got, str) and got != want:
                        wrong.append(f"'{ws.title}'!{c.coordinate}: {c.value!r} became {got[:60]!r}, the kit table says {want!r}")
        if KO_RE.search(ws.title):
            other.append(f"sheet name {ws.title!r}")
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                addr = f"'{ws.title}'!{c.coordinate}"
                if isinstance(v, str):
                    rest = IDENT_RE.sub("", v)
                    if HANGUL_RE.search(rest) or (v.startswith("=") and KO_RE.search(rest)):
                        orig = sws[c.coordinate].value if sws is not None else None
                        kind = None if v.startswith("=") else author.kind(orig, v)
                        ko_cells.append(f"{addr}{KIND_TAG.get(kind, '')}: {v[:90]!r}")
                    elif KO_RE.search(rest):
                        kept_quote.append(addr)
                    elif KO_RE.search(v) and not v.startswith("="):
                        kept_ident.append(addr)
                    if v.startswith("="):
                        for m in SHEET_REF_RE.finditer(v):
                            sh = m.group(1).replace("''", "'")
                            if sh not in names:
                                broken.append(f"{addr}: formula refers to missing sheet {sh!r}")
                if c.hyperlink is not None:
                    for attr in ("location", "target"):
                        loc = getattr(c.hyperlink, attr, None) or ""
                        if attr == "target" and not loc.startswith("#"):
                            continue
                        loc = loc.lstrip("#")
                        if "!" in loc:
                            sh = loc.split("!")[0].strip("'").replace("''", "'")
                            if sh not in names:
                                broken.append(f"{addr}: hyperlink to missing sheet {sh!r}")
                if c.comment is not None and KO_RE.search(c.comment.text or ""):
                    other.append(f"{addr}: comment")
                if c.comment is not None and KO_RE.search(c.comment.author or ""):
                    other.append(f"{addr}: comment author")
        for dv in (ws.data_validations.dataValidation if ws.data_validations else ()):
            for attr in ("formula1", "formula2", "prompt", "error", "promptTitle", "errorTitle"):
                if KO_RE.search(str(getattr(dv, attr, None) or "")):
                    other.append(f"'{ws.title}'!{dv.sqref}: data validation {attr}")
    kept_names = []
    allowed = (B or {}).get("kept_names") or {}
    scopes = [("", wb.defined_names)] + [(f"'{ws.title}' ", ws.defined_names) for ws in wb.worksheets]
    for where, scope in scopes:                       # workbook names, then sheet-scoped names (localSheetId)
        for name, dn in (scope.items() if hasattr(scope, "items") else []):
            text = getattr(dn, "attr_text", "") or ""
            if KO_RE.search(name) or KO_RE.search(text):
                if name in allowed and not KO_RE.search(text):
                    kept_names.append(f"{where}defined name {name!r}")
                else:
                    other.append(f"{where}defined name {name!r}")
            for m in SHEET_REF_RE.finditer(text):
                if m.group(1).replace("''", "'") not in names:
                    broken.append(f"{where}defined name {name!r} refers to missing sheet {m.group(1)!r}")
    # what Excel shows as font and cell style names (Home > Font, Cell Styles), not cell text
    ko_fonts = sorted({f.name for f in wb._fonts if f is not None and KO_RE.search(f.name or "")}
                      | {d.font.name for d in (wb._differential_styles.styles or ())
                         if getattr(d, "font", None) is not None and KO_RE.search(d.font.name or "")})
    other += [f"font name {n!r}" for n in ko_fonts]
    other += [f"cell style name {ns.name!r}" for ns in wb._named_styles if KO_RE.search(ns.name or "")]
    for attr in ("title", "subject", "creator", "description", "keywords", "category", "lastModifiedBy", "identifier",
                 "language", "version", "contentStatus"):
        if KO_RE.search(str(getattr(wb.properties, attr, None) or "")):
            other.append(f"document property {attr!r}")
    try:
        for p in wb.custom_doc_props.props:
            if KO_RE.search(p.name or "") or KO_RE.search(str(p.value or "")):
                other.append(f"custom property {p.name!r}")
    except AttributeError:
        pass
    res = {"korean_cells": ko_cells, "mistranslated": wrong, "kept_author": kept, "kept_template_guidance": kept_tpl, "kept_quoted_source": kept_quote,
           "kept_kit_names": kept_ident, "korean_other": other, "broken_links": broken, "kept_names": kept_names,
           "notes": list(notes) + kept_notes(kept, kept_tpl, kept_quote, kept_ident)
           + ([f"{KEPT_NOTE_HEAD}hidden names other kit tools read by name): " + ", ".join(kept_names)] if kept_names else [])}
    if recalc_check:
        tmp = tempfile.mkdtemp(prefix="adder_en_check_")
        try:
            k, how_k = _recalc_copy(src_copy, tmp, "ko")
            e, how_e = _recalc_copy(dst_path, tmp, "en") if k else (None, how_k)
            if k and e:
                cmp_ = _compare_recalc(k, e)
                res["recalc"] = dict(cmp_, status="same" if cmp_["cells_differing"] == 0 else "different", engine=how_k)
            else:
                res["recalc"] = {"status": "skipped", "reason": how_e if k else how_k}
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    else:
        res["recalc"] = {"status": "skipped", "reason": "not requested"}
    res["ok"] = not (ko_cells or wrong or other or broken) and res["recalc"].get("status") == "same"
    return res


KEPT_KINDS = [
    ("kept_author", "text the author wrote in the assumptions file"),
    ("kept_template_guidance", "assumption-template guidance the author left in place"),
    ("kept_quoted_source", "corner brackets only, no Korean word"),
    ("kept_kit_names", "kit file names, command flags and setting keys only"),
]
KEPT_NOTE_HEAD = "Kept in Korean ("


def kept_notes(*lists) -> list:
    """The Korean the check allows, one note per kind with every cell address. The close record (`워크북마감` 영문점검
    결과) keeps `notes`, so the allowed Korean stays listed by cell address after the export."""
    out = []
    for (key, what), cells in zip(KEPT_KINDS, lists):
        if cells:
            out.append(f"{KEPT_NOTE_HEAD}{what}): {len(cells)} cells: " + ", ".join(cells))
    return out


def format_check(res: dict, limit: int = 25) -> list:
    L = []
    rc = res.get("recalc") or {}
    L.append("Self-check: %s" % ("PASS" if res.get("ok") else "FAIL"))
    L.append("  Korean cells left: %d" % len(res["korean_cells"]))
    L += ["    " + x for x in res["korean_cells"][:limit]]
    if len(res["korean_cells"]) > limit:
        L.append("    ... %d more" % (len(res["korean_cells"]) - limit))
    wrong = res.get("mistranslated") or []
    L.append("  Cells that differ from the kit table: %d" % len(wrong))
    L += ["    " + x for x in wrong[:limit]]
    if len(wrong) > limit:
        L.append("    ... %d more" % (len(wrong) - limit))
    if res["kept_author"]:
        L.append("  Kept in Korean (text the author wrote in the assumptions file): %d cells" % len(res["kept_author"]))
        L.append("    " + ", ".join(res["kept_author"][:limit]) + (" ..." if len(res["kept_author"]) > limit else ""))
    if res.get("kept_template_guidance"):
        g = res["kept_template_guidance"]
        L.append("  Kept in Korean (assumption-template guidance the author left in place): %d cells" % len(g))
        L.append("    " + ", ".join(g[:limit]) + (" ..." if len(g) > limit else ""))
    if res.get("kept_quoted_source"):
        g = res["kept_quoted_source"]
        L.append("  Kept in Korean (quoted from a Korean source document): %d cells" % len(g))
        L.append("    " + ", ".join(g[:limit]) + (" ..." if len(g) > limit else ""))
    if res.get("kept_kit_names"):
        g = res["kept_kit_names"]
        L.append("  Kept in Korean (kit file names, command flags and setting keys only): %d cells" % len(g))
        L.append("    " + ", ".join(g[:limit]) + (" ..." if len(g) > limit else ""))
    if res.get("kept_names"):
        L.append("  Kept in Korean (hidden names other kit tools read by name): " + ", ".join(res["kept_names"]))
    L.append("  Korean elsewhere (names, fonts, styles, comments, validation, properties): %d" % len(res["korean_other"]))
    L += ["    " + x for x in res["korean_other"][:limit]]
    L.append("  Broken links: %d" % len(res["broken_links"]))
    L += ["    " + x for x in res["broken_links"][:limit]]
    if rc.get("status") == "skipped":
        L.append("  Recalculation parity: not checked (%s)" % rc.get("reason"))
    else:
        L.append("  Recalculation parity (%s): %s, %d cells differ" % (rc.get("engine"), rc.get("status"), rc.get("cells_differing", 0)))
        L += ["    " + x for x in rc.get("shown", [])[:limit]]
    for n in res.get("notes") or ():
        if not n.startswith(KEPT_NOTE_HEAD):          # listed above (in full in the JSON result and the close record)
            L.append("  Note: " + n)
    return L


def _dv_message(val: str, T: "Translator") -> str:
    """Data validation title and message: `입력 오류` and `목록에서 고르십시오: 가, 나` (items as the list translates them)."""
    for ko, en in DV_MESSAGES.items():
        if val == ko:
            return en
        if val.startswith(ko) and ko.endswith(": "):
            return en + ", ".join(T.const(x.strip()) for x in val[len(ko):].split(","))
    return translate_text(val, T.B)


# ── 0. Summary after translation ────────────────────────────────────────────
# 회차실행.py 종가채우기 wrote the closing price from `--종가` without a price file to match: its date is the valuation date
UNMATCHED_CLOSE_RE = re.compile(r"^\[(?:관측|판단)\]\s*평가기준일 종가\s*[\d.,]+\(시세 파일 대조 없음")
SUMMARY_CLOSE_DATE_RE = re.compile(r"The closing price on ((?:January|February|March|April|May|June|July|August|September|October|"
                                   r"November|December) \d{1,2}, \d{4}), ")
# 요약글.py writes `the assumption on line A-30` when it has no English name for a driver (이름대체 · 이름대체여럿)
SUMMARY_LINE_RE = re.compile(r"\bthe assumptions? on lines? (A-\d+(?:(?:, | and )A-\d+)*)")


def _line_labels(ws12) -> dict:
    """{line number: English row label} from the translated 12. Assumptions sheet (column A `A-030`, column B label)."""
    out = {}
    if ws12 is None:
        return out
    for row in ws12.iter_rows(min_col=1, max_col=2):
        a, b = row[0].value, row[1].value
        if isinstance(a, str) and isinstance(b, str) and b.strip() and not KO_RE.search(b):
            m = re.fullmatch(r"A-0*(\d+)", a.strip())
            if m:
                out.setdefault(int(m.group(1)), b.strip())
    return out


def summary_fixups(wb, close_unmatched: bool) -> int:
    """0. Summary text from the English summary record, set right before the delivery:
    * a driver named by its line number (`the assumption on line A-30`) takes the row label of that line on
      12. Assumptions_scenarios, when every line in the phrase has an English label there;
    * `The closing price on <date>` says the date was not checked when the closing price came from `--종가` with no
      price file (the date is then the valuation date, not a trading date read from a file).
    Returns the number of cells changed."""
    s0 = next((ws for ws in wb.worksheets if ws.title.startswith("0.")), None)
    s12 = next((ws for ws in wb.worksheets if ws.title.startswith("12.")), None)
    if s0 is None:
        return 0
    labels = _line_labels(s12)

    def names(m):
        nums = [int(x) for x in re.findall(r"A-(\d+)", m.group(1))]
        got = [labels.get(n) for n in nums]
        if not nums or any(g is None for g in got):
            return m.group(0)
        return got[0] if len(got) == 1 else ", ".join(got[:-1]) + " and " + got[-1]

    n = 0
    for row in s0.iter_rows():
        for c in row:
            v = c.value
            if not isinstance(v, str) or v.startswith("="):
                continue
            nv = SUMMARY_LINE_RE.sub(names, v)
            if close_unmatched:
                nv = SUMMARY_CLOSE_DATE_RE.sub(
                    r"The closing price entered for the valuation date (\1; not matched to a price file), ", nv)
            if nv != v:
                c.value = nv
                n += 1
    return n


# ── conversion ──────────────────────────────────────────────────────────────
def convert_workbook(src_path: str, dst_path: str, recalc: bool = True, check: bool = True,
                     assumptions: str | None = None, summary_en: str | None = None) -> dict:
    B = load_bundle()
    assumptions = os.path.abspath(assumptions) if assumptions else None
    summary_en = os.path.abspath(summary_en) if summary_en else None
    tmp = tempfile.mkdtemp(prefix="adder_en_src_")
    src_copy = os.path.join(tmp, "source_ko.xlsx")
    shutil.copy2(src_path, src_copy)          # src and dst may be the same file (workbook close converts in place)
    try:
        B["summary_pairs"], assumptions, summary_note = summary_pairs(src_path, B, assumptions, summary_en)
        global _CURRENT_B
        _CURRENT_B = B
        root = _kit_root(src_path, assumptions)
        author = AuthorText(assumptions, B, [os.path.join(root, "_raw", "요약원고.ko.json")] if root else ())
        T = Translator(B, author)
        wb = openpyxl.load_workbook(src_copy)

        # pass 1: every formula, conditional format and validation formula, so text cells and constants move together
        close_unmatched = False
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if isinstance(c.value, str) and c.value.startswith("="):
                        T.scan(c.value, ws.title)
                    elif isinstance(c.value, str) and UNMATCHED_CLOSE_RE.match(c.value):
                        close_unmatched = True
            for cf in ws.conditional_formatting:
                for rule in cf.rules:
                    for x in rule.formula or ():
                        T.scan("=" + x, ws.title)
            if ws.data_validations and ws.data_validations.dataValidation:
                for dv in ws.data_validations.dataValidation:
                    for attr in ("formula1", "formula2"):
                        fval = getattr(dv, attr, None)
                        if isinstance(fval, str) and not fval.startswith('"'):
                            T.scan("=" + fval.lstrip("="), ws.title)

        n_cells = n_formulas = 0
        for ws in wb.worksheets:
            orig_sheet = ws.title
            for row in ws.iter_rows():
                for c in row:
                    v = c.value
                    if isinstance(v, str):
                        if v.startswith("="):
                            nv = T.formula(v, f"{orig_sheet}!{c.coordinate}")
                            if nv != v:
                                c.value = nv
                                n_formulas += 1
                        elif KO_RE.search(v):
                            nv = T.cell(orig_sheet, c.coordinate, v)
                            if nv != v:
                                c.value = nv
                                n_cells += 1
                    if c.hyperlink is not None:
                        hl = c.hyperlink
                        for attr in ("location", "target", "display", "tooltip"):
                            val = getattr(hl, attr, None)
                            if isinstance(val, str):
                                new = replace_sheet_refs(val, B["sheets"])
                                if attr in ("display", "tooltip") and KO_RE.search(new):
                                    new = translate_text(new, B)
                                if new != val:
                                    setattr(hl, attr, new)
                    if c.comment is not None and KO_RE.search(c.comment.text or ""):
                        c.comment.text = translate_text(c.comment.text, B)
                    if c.comment is not None and KO_RE.search(c.comment.author or ""):
                        au = translate_text(c.comment.author, B)
                        c.comment.author = "ADDER" if KO_RE.search(au) else au

            for cf in ws.conditional_formatting:
                for rule in cf.rules:
                    if rule.formula:
                        rule.formula = [T.formula("=" + x)[1:] if (KO_RE.search(x) or "'" in x) else x for x in rule.formula]

            if ws.data_validations and ws.data_validations.dataValidation:
                for dv in ws.data_validations.dataValidation:
                    for attr in ("formula1", "formula2"):
                        fval = getattr(dv, attr, None)
                        if not isinstance(fval, str):
                            continue
                        if fval.startswith('"') and fval.endswith('"'):
                            items = fval[1:-1].split(",")
                            setattr(dv, attr, '"' + ",".join(T.const(it.strip()) for it in items) + '"')
                        elif KO_RE.search(fval) or "'" in fval:
                            prefix = "=" if fval.startswith("=") else ""
                            body = fval[1:] if prefix else fval
                            setattr(dv, attr, prefix + T.formula("=" + body)[1:])
                    for attr in ("prompt", "error", "promptTitle", "errorTitle"):
                        val = getattr(dv, attr, None)
                        if isinstance(val, str) and KO_RE.search(val):
                            setattr(dv, attr, _dv_message(val, T))

        s12 = wb["12. 가정_시나리오"] if "12. 가정_시나리오" in wb.sheetnames else None
        curr = str(s12["D5"].value or "").upper() if s12 is not None else "USD"
        if curr in ("USD", "달러", "$", ""):
            fmt = B["cents_format"]["형식"]
            for spec in B["cents_format"]["범위"]:
                sh_ko, rng = spec.split("!")
                if sh_ko in wb.sheetnames:
                    cells_rng = wb[sh_ko][rng]
                    if isinstance(cells_rng, tuple):
                        for r_tup in cells_rng:
                            for cell in (r_tup if isinstance(r_tup, tuple) else (r_tup,)):
                                cell.number_format = fmt
                    else:
                        cells_rng.number_format = fmt

        summary_fixups(wb, close_unmatched)

        for ws in wb.worksheets:
            if ws.title in B["sheets"]:
                ws.title = B["sheets"][ws.title]

        # workbook names and sheet-scoped names (a name with localSheetId lives on the sheet in openpyxl)
        for scope in [wb.defined_names] + [ws.defined_names for ws in wb.worksheets]:
            for dn in (scope.values() if scope else ()):
                if dn.attr_text and ("'" in dn.attr_text or KO_RE.search(dn.attr_text)):
                    dn.attr_text = replace_sheet_refs(dn.attr_text, B["sheets"])

        for ws in wb.worksheets:
            for hdr_attr in ("oddHeader", "oddFooter", "evenHeader", "evenFooter", "firstHeader", "firstFooter"):
                hf = getattr(ws, hdr_attr, None)
                if hf is None:
                    continue
                for part in ("left", "center", "right"):
                    sub = getattr(hf, part, None)
                    if sub is not None and isinstance(sub.text, str) and KO_RE.search(sub.text):
                        sub.text = translate_text(sub.text, B)

        try:
            for p in wb.custom_doc_props.props:
                if p.name in CUSTOM_PROP_NAMES:
                    p.name = CUSTOM_PROP_NAMES[p.name]
                if isinstance(p.value, str) and KO_RE.search(p.value):
                    p.value = translate_text(p.value, B)
        except AttributeError:
            pass

        scrub_openpyxl_props(wb)
        restyled = english_styles(wb, B)
        os.makedirs(os.path.dirname(os.path.abspath(dst_path)) or ".", exist_ok=True)
        wb.save(dst_path)

        recalced = recalc_with_excel(dst_path) if recalc else False

        notes = list(T.notes)
        if summary_note:
            notes.append("0. Summary: " + summary_note)
        if check:
            coupled = frozenset(T.left_at) | frozenset(T.search_at)
            res = self_check(src_copy, dst_path, author, recalc_check=True, notes=notes, B=B, coupled=coupled)
        else:
            res = None
        rem_ko = 0
        for ws in openpyxl.load_workbook(dst_path).worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if isinstance(c.value, str) and KO_RE.search(c.value):
                        rem_ko += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    return {
        "translated_cells": n_cells,
        "translated_formulas": n_formulas,
        "english_fonts": restyled["fonts"],
        "english_style_names": restyled["styles"],
        "excel_recalculated": recalced,
        "remaining_korean_cells": rem_ko,
        "self_check": res,
        "self_check_ok": None if res is None else res["ok"],
        "assumptions": assumptions,
        "output": os.path.abspath(dst_path),
    }


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Convert an ADDER DCF workbook into American English and check the result.")
    ap.add_argument("src", help="Input .xlsx workbook (the Korean workbook, e.g. 짓기/_internal_ko.xlsx)")
    ap.add_argument("dst", nargs="?", default=None, help="Output .xlsx workbook (defaults to overwriting src)")
    ap.add_argument("--no-recalc", action="store_true", help="Skip Excel COM recalculation of the output (Windows)")
    ap.add_argument("--no-check", action="store_true", help="Skip the self-check (exit code then says nothing about the output)")
    ap.add_argument("--assumptions", default=None, help="Assumptions file of the run (found next to the workbook if omitted)")
    ap.add_argument("--summary-en", default=None, help="English summary record (요약글.en.json) to use for 0. Summary")
    ap.add_argument("--json", default=None, help="Write the self-check result to this JSON file")
    args = ap.parse_args(argv)

    dst = args.dst or args.src
    info = convert_workbook(args.src, dst, recalc=not args.no_recalc, check=not args.no_check,
                            assumptions=args.assumptions, summary_en=args.summary_en)
    print(
        f"English workbook ready: {info['output']} "
        f"(cells: {info['translated_cells']}, formulas: {info['translated_formulas']}, "
        f"recalc: {info['excel_recalculated']}, remaining Korean cells: {info['remaining_korean_cells']})"
    )
    res = info["self_check"]
    if res is None:
        return 0
    print("\n".join(format_check(res)))
    if args.json:
        with io.open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    if res["ok"]:
        return 0
    if not (res["korean_cells"] or res.get("mistranslated") or res["korean_other"] or res["broken_links"]) \
            and res["recalc"].get("status") == "skipped":
        return 2        # nothing wrong found, but the recalculation parity could not be checked
    return 1


if __name__ == "__main__":
    sys.exit(main())
