# -*- coding: utf-8 -*-
"""Table of Korean screen message forms and their English text (English edition).

Read by `en_messages.py`. Rules run in order on one screen line at a time. In a
pattern, `M` stands for one protected span (code in backticks, quoted text 「…」,
a [key], a path, a flag, a dotted JSON key or a file name); protected spans are
put back unchanged after the rules ran, except the quoted forms in QUOTES.

Write a rule for a whole sentence or a long phrase, never for a short word
alone: Korean words carry their particles, and a short form bites other words.
Keep the order: full-line forms, sentences, then phrases.
"""
import re

M = "\\d+"          # one protected span
MG = "(\\d+)"       # the same, as a group
N = r"(-?[\d,]+(?:\.\d+)?)"     # a number
COL = r"(\w+)"                  # a column ID such as 9M26A
SP = "\ue000\\d+\ue001"           # one protected span with its marks (put it in a group to keep it)

# quoted text that has an English form the kit also accepts, or a status word
QUOTES = {
    "「사람 확인: 출처」": "「Human confirmed: <source>」",
    "「없음 확인: 출처」": "「Confirmed none: <source>」",
    "「사람 확인: 」": "「Human confirmed: 」",
    "「없음 확인: 」": "「Confirmed none: 」",
    "「F 태그 없음」": "「no tag at F」",
    "「F 잔액 없음」": "「no balance at F」",
    "「미완」": "「unfinished」",
    "「마감」": "「closed」",
    "「추정」": "「estimate」",
    "「초안」": "「draft」",
    "「확정」": "「confirmed」 (확정)",
    "「그대로」": "「그대로」 (keep as is)",
    "「답」": "「답」 (answer)",
    "「통지무응답」": "「통지무응답」 (no reply to the notice)",
    "「방식」": "「방식」 (method)",
    "「볼것」": "「볼것」 (to review)",
    "「검토의견」": "「검토의견」 (review comments)",
    "「콜 없음」": "「no call」",
    "「상태」": "「상태」 (status)",
    "「변동」": "「변동」 (variable)",
    "「고정」": "「고정」 (fixed)",
    "「준변동」": "「준변동」 (semi-variable)",
}

# names used in several messages
EVENT = {"배당": "dividend", "자기주식취득": "share repurchase", "자기주식처분": "treasury share sale",
         "행사": "exercise", "유상증자": "share issue", "전환": "conversion", "무상증자": "bonus issue",
         "주식분할": "stock split", "소각": "share cancellation"}

INTERIM_LINE = {"유입 현금": "cash from share issues", "자기주식 취득 현금": "cash for share repurchases",
                "배당 지급 현금": "dividends paid", "주식수 증가": "shares added", "주식수 감소": "shares removed"}

KIND = {
    "확인 불가": "unverifiable", "성격 확정 대기": "cost behavior awaiting confirmation",
    "다른 자 범위": "range on another basis", "편입 크기 모름": "acquisition size unknown",
    "기본값 의심": "suspected default", "기본값 확인 대기": "default awaiting confirmation",
    "자체검사 경보": "self-check warning", "자체검사 오류": "self-check error", "검토 의견": "review comment",
    "15번 판정": "sheet 15 check", "원천 물음": "source question", "미배선 축": "unwired axis",
    "멈춤 답 대기": "stop answer awaiting", "모순": "contradiction",
    "닫힘값 경보": "closed-value warning", "사이닫힘값": "closed between-dates value",
}

SOURCE = {
    "동인원천": "driver source (A3)", "동인 지도": "driver map", "동인 진단": "driver diagnosis (E)",
    "거친 바퀴": "rough sensitivity", "사이자본거래": "between-dates capital transactions",
    "가정 원천근거": "assumptions source evidence", "원천 조립": "source assembly (A2)",
    "모순 장부": "contradiction ledger", "결합 민감도": "combined sensitivity", "투자능력": "capacity (F)",
    "멈춤 기록": "stop record", "축 배선": "axis wiring", "워크북 마감": "workbook close",
}

STAGE = {
    "원천": "sources", "사이": "between", "사이채움": "between-fill", "IR": "IR", "동인원천": "driver source",
    "투자능력": "capacity", "합류": "merge", "동인진단": "driver diagnosis", "동인지도": "driver map",
    "엔진": "engine", "짓기": "build", "영어짓기": "English build", "신호앞": "signals (first)",
    "거친바퀴": "rough sensitivity", "역산": "reverse", "주가": "price", "지수": "index",
    "결합": "combined", "신호": "signals", "기법재료": "technique material", "기법검토": "technique review",
    "모순앞": "contradictions (first)", "자체검사": "self-check", "요약글": "summary text",
    "영어요약글": "English summary text", "붓기": "fill", "영어붓기": "English fill", "마감": "close",
    "영어마감": "English close", "대조": "cross-check", "영어대조": "English cross-check",
    "모순장부": "contradictions", "넘긴몫": "hand-off ledger", "요약검사": "summary check",
    "영어요약검사": "English summary check", "재계산본": "recalculated copy", "덤프": "dump",
    "납품관문": "delivery gate", "원천넣기": "source cache", "조사넣기": "research cache", "꾸러미": "data package",
    "판단모형": "judgment model", "다시맞춤": "refit", "넣기": "manuscript in", "배수띠": "multiple band",
    "격자": "grid", "신호뒤": "signals (after)", "판단장부": "judgment ledger", "원고요건": "manuscript check",
    "초안": "letter draft", "교열": "copyedit", "편집": "edit list", "게이트": "letter gate",
    "인터랙티브": "interactive", "모션": "motion", "PDF": "PDF",
}

# one line of `회차실행.py 목록` (1.3.0 stages): the stage description in English
STAGE_DESC = {
    "IR": "latest earnings material (8-K Item 2.02 exhibits, call); right after the A1 download, with branches B1, C1 and D",
    "원천": "[alias A2] source assembly (`sec_원천`); a corrected copy is protected",
    "동인원천": "[alias A3] driver sources; output a branch corrected is protected",
    "합류": "revenue segment draft; protected once the main line edited it",
    "동인진단": "[alias E] driver diagnosis; output a branch corrected is protected",
    "동인지도": "driver map build (--덮기; corrections, stops and confirmed cost behavior carry over)",
    "판단모형": "judgment model rule cards (--적용; override and person-value cells are kept)",
    "다시맞춤": "refit target operating margin and remaining period (after the judgment model changed cost cells)",
    "넣기": "letter manuscript into the assumptions text cells (Korean letter; not used in this edition)",
    "엔진": "calculation engine (`dcf엔진`); reads assumption values only",
    "주가": "[on request] daily price file (`레터_주가.csv`)",
    "지수": "index daily prices (`레터_지수.csv`; market move between the two dates)",
    "배수띠": "the company's past year-end multiples (last 10 years, to `_raw/자기배수.json`)",
    "신호": "signal and statistics tools (after the engine, before the build)",
    "격자": "[alias `재료`] sensitivity grid",
    "결합": "[alias `재료`] combined sensitivity",
    "거친바퀴": "rough sensitivity (input ranking, written back to the driver map)",
    "신호뒤": "signal tools that read the rough sensitivity, grid and combined output",
    "모순앞": "contradiction ledger (before the build, so close and self-check read the current ledger)",
    "판단장부": "judgment-model ledger re-measured (does not write the assumptions)",
    "짓기": "[Excel lock] scaffold build (generator) from the periods and structure",
    "붓기": "[Excel lock] fill the scaffold from the assumptions",
    "마감": "[Excel lock] [alias `재계산`] workbook close (recalculation, checks, tool entries, format) and the English copy",
    "자체검사": "self-check",
    "대조": "[Excel lock] workbook and engine cross-check",
    "모순장부": "contradiction ledger (again after the cross-check)",
    "넘긴몫": "hand-off ledger (open items are reported); the last stage this edition runs",
    "역산": "[on request] reverse DCF (Korean letter stage; this edition uses scripts/build_en_letter.py)",
    "원고요건": "Korean letter manuscript check (not used in this edition)",
    "초안": "Korean letter draft (not used in this edition)",
    "교열": "Korean letter copyedit record (not used in this edition)",
    "편집": "Korean letter edit list (not used in this edition)",
    "게이트": "Korean letter gate (not used in this edition)",
    "인터랙티브": "Korean interactive letter (not used in this edition)",
    "모션": "[on request] Korean letter motion (not used in this edition)",
    "PDF": "Korean letter PDF (not used in this edition)",
    "원천넣기": "[on request] filing sources into the shared cache",
    "조사넣기": "[on request] research branch output into the shared cache",
    "꾸러미": "[on request] quarterly data package (not built; exit code 3)",
}

STATUS = {"통과": "passed", "발견": "found", "실패": "failed", "해당없음": "n/a", "건너뜀": "skipped",
          "시간초과": "timeout", "멈춤": "stopped", "돎": "ran", "문제": "problem", "보호": "protected",
          "돈다": "would run", "미구현": "not built"}
# Status words that can follow a stage name on a chain row: every STATUS word (회차실행 rows and the 상태 table) and the
# hand-off ledger states (넘긴몫). A row that starts with one of these keeps its own result; the stage description never covers it.
RUN_STATUS_WORDS = tuple(STATUS) + ("미결", "보고됨", "닫힘", "사유로닫힘", "정하지못함")

CHECK = {
    "⓪-가": "Engine run: can the engine compute these assumptions",
    "⓪": "Gate: does a discounted cash flow valuation hold (R-51)",
    "①": "Direction check (sheet 15 R-35)", "②": "Same value across scenarios",
    "③": "Explicit 0 in balance-linked rows", "④": "Valid switch values",
    "⑤": "Timing assumption evidence (A-1, A-2)", "⑥": "Terminal margin comparison (A-3, R-52)",
    "⑦": "Terminal margin lever (A-4)", "⑧": "Observation window (B, R-55)",
    "⑨": "Capacity ceiling (C): utilization, utilization x yield <= 1, industry ceiling, implied share",
    "⑪": "Loss carryforward use (D)", "⑫": "Kind mismatch: ratio or level (R-57)",
    "⑬": "Terminal value at a loss (Gordon premise)", "⑭": "Statutory tax rate blank",
    "⑮": "Revenue resolution: split enough (R-58)", "⑯": "Source kind: where the value came from (C-54, R-154)",
    "⑰": "Research wiring: did the gathered material reach a value (C-52, R-73)",
    "⑱": "Scenario span: where the three sit in the company's actual range (R-59)",
    "⑲": "Cost of capital order: equity not cheaper than debt",
    "⑳": "Value bridge: nothing leaks from operating value to value per share",
    "㉑": "Working capital: actuals continue into the forecast",
    "㉒": "Terminal weight: four-line report", "㉓": "Revenue weight: concentrated lines split (R-60)",
    "㉔": "Cost and SG&A stack: not lumped in one cell (R-61)",
    "㉕": "Scenario fit: is the bear case a story or a wipeout (R-62)",
    "㉖": "Volume wiring: what follows when volume grows (I-55, R-65, R-153)",
    "㉗": "Actual to forecast boundary: first forecast year continues the last actual",
    "㉘": "Depreciation rate: no inverse of useful life (R-64)", "㉙": "Depreciation split: depreciation reaches the P&L",
    "㉛": "Dilution: shares grow but the denominator stays (R-66)", "㉜": "Segment sum: revenue equals the segment total",
    "㉝": "Terminal cliff and window: last forecast year continues into the terminal (R-67)",
    "㉞": "Going concern fit: terminal assumptions pay interest and growth creates value (R-68)",
    "㉟": "Contradiction ledger and external limits (I-56, C-53, R-69)",
    "㊲": "Cycle terminal: peak margin not made perpetual (R-71)",
    "㊳": "Order-backlog working capital: contract assets and liabilities not tied to one rate (R-72)",
    "㊴": "Weight of judgment knobs: does a judged value split value per share (R-152)",
    "㊵": "Out-of-sample backtest: do coefficients fitted to the prior fiscal year predict recent actuals (R-151)",
    "㊶": "Driver map completeness: each node has a choice, basis and strength, map equals structure (R-155)",
    "㊷": "Capacity and investment pair: capacity added and growth projects match in value (R-156)",
    "㊸": "Unit cost path: forecast cash cost per unit within the actual trend (R-157)",
    "㊹": "Capital productivity path: revenue to fixed assets and capex to revenue within actuals (R-158)",
    "㊺": "Working capital and scenarios: turnover days not fixed at a peak or one quarter (R-159)",
    "㊻": "Driver and scenario driver: nodes that read Q move with Q (R-160)",
    "㊼": "Operating peer band: last forecast year operating metrics within the peer range (R-161)",
    "㊽": "Document and code key names: no key dropped in v13 left in kit documents (R-162)",
    "㊾": "Auxiliary scenario fit (R-163)",
    "㊿": "Evidence outside observations, 3P draft, fading advantage (R-164)",
    "51": "Base rate and anomaly signals: assumptions off the peer group, own past or guidance carry a basis (R-167)",
    "52": "Scenario propagation: lines the driver reaches move across scenarios, or a reason is written (M1)",
    "53": "One lease method: US GAAP operating leases not taken out twice (R-168)",
    "54": "Terminal cost of capital: terminal beta and leverage moved to the mature industry average (R-169)",
    "55": "Reinvestment direction: last-year reinvestment vs g / RONIC recorded in the judgment log (R-170)",
    "56": "Extension trigger: large growth drop and excess return with the default forecast length (R-171)",
    "57": "Stock compensation path: not a fixed share of revenue into the terminal (R-172)",
    "58": "Loss-making segments: a disclosed loss segment does not stay at a perpetual loss (R-173)",
    "59": "R&D measurement: what the terminal RONIC was measured on (measurement aid, value unchanged)",
    "60": "RONIC definition: terminal RONIC uses the forecast invested capital definition (R-174)",
    "61": "Regime probability: regime values from the model, judged probabilities carry a basis (R-175)",
    "62": "Customer path: customers x revenue per customer matches segment revenue (R-176)",
    "63": "Latest IR in full: earnings material and call transcripts read in full (1.1.11)",
    "64": "Scenario attribution monotone (R-177)",
    "65": "Material after column move (1.1.20)",
    "66": "Research reading: reports read in full, no deep queue left (R-178, R-179, R-180)",
    "68": "One inflation world: inflation, wages, terminal growth and risk-free rate agree (R-181)",
    "69": "One direction: revenue, headcount, costs, investment, working capital and returns move one way (R-182)",
    "70": "Collection method: search log, question ledger, independent sources, rebuttal, value chain (R-183)",
    "71": "Beta cash adjustment overlap (R-184)",
    "72": "Technique review: recommended proposals reached the assumptions (R-185)",
}


def _d(table):
    """Alternation of dictionary keys, longest first."""
    return "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))


def _map(table, group=1):
    return lambda m: m.group(0).replace(m.group(group), table[m.group(group)])


def _event_list(m):
    s = m.group(1)
    return "(" + re.sub(r"(%s) (\d+)" % _d(EVENT), lambda x: "%s %s" % (EVENT[x.group(1)], x.group(2)), s) + ")"


def _stage_row(m):
    ind, name, sp, st, rest = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)
    en = STAGE.get(name, name)
    return "%s`%s` (%s)%s%s%s" % (ind, name, en, sp, STATUS.get(st, st), rest)


def _check_head(m):
    sym, rest = m.group(1), m.group(3)
    title = CHECK.get(sym)
    if not title:
        return m.group(0)
    rest = (rest.replace(" \u2014 목록 ", ": list ").replace(" \u2014 경보 ", ": warnings ")
            .replace(" \u2014 오류 ", ": errors ").replace(" \u2014 해당 없음", ": n/a").replace(" \u2014 참고 ", ": notes ")
            .replace(" \u2014 OK", ": OK"))
    return "%s %s%s" % (sym, title, rest)


_HIST_KIND = {"정기": "annual", "신고서": "reg. stmt", "분할회사 주석": "spin-off"}


def _hist_row(m):
    kind = _HIST_KIND[m.group(2)]
    pad = " " * max(1, len(m.group(2)) + len(m.group(3)) - len(kind))
    return "%s%s%s%s months  revenue %s · operating income %s · " % (m.group(1), kind, pad, m.group(4), m.group(5), m.group(6))


# Protected spans shown in English when the whole span matches (item name before an XBRL tag).
ANCHOR_ITEM = {"매출": "revenue", "매출원가": "COGS", "판관비": "SG&A", "총영업비용": "total opex", "영업이익": "operating income"}
SPANS = [
    (r"(%s)/([A-Za-z]\w*)" % "|".join(sorted(ANCHOR_ITEM, key=len, reverse=True)),
     lambda m: "%s/%s" % (ANCHOR_ITEM[m.group(1)], m.group(2))),
]


BETWEEN_LINE = {"주식 발행 · 전환 · 행사 · 자기주식 처분 유입 현금": "cash from share issues, conversions, exercises and treasury share sales",
                "자기주식 취득 현금": "cash for share repurchases", "배당 지급 현금": "dividends paid",
                "주식수 증가(발행 · 전환 · 행사 · 자기주식 처분)": "shares added (issues, conversions, exercises, treasury share sales)",
                "주식수 감소(자기주식 취득)": "shares removed (repurchases)"}
SCEN = {"비관": "Bear", "기준": "Base", "낙관": "Bull"}
FORMULA = {"매출액비율": "ratio to revenue", "물가연동": "inflation-linked", "설비계수": "capacity factor",
           "물량단위원가": "unit cost per volume", "지표계수": "indicator factor", "증가율": "growth rate"}
WC_ITEM = {"기타수취채권": "other receivables", "기타유동자산": "other current assets", "기타지급채무": "other payables",
           "미지급금": "accounts payable, other", "충당부채": "provisions", "기타유동부채(계약부채 포함)": "other current liabilities (incl. contract liabilities)"}


def _wc_items(s):
    return re.sub(r"(\d+) (%s) " % _d(WC_ITEM), lambda m: "%s %s " % (m.group(1), WC_ITEM[m.group(2)]), s)


_CHECK_SYMS = _d(CHECK)

RULES = [
    # ── research gate (조사관문, 1.3.0)
    (r"^조사관문 통과$", "Research gate passed"),
    (r"^(\S+) 산출 꼴 점검 통과$", r"\1 output form check passed"),
    (r"^(\S+) 산출 꼴 점검 고칠 것 (\d+)건\. 고친 뒤 다시 돌립니다$", r"\1 output form check: \2 items to fix. Fix them and run it again"),
    (r"^(\s+)고칠 것: ", r"\1To fix: "),
    (r"^(\s+)알림: ", r"\1Note: "),
    (r"^(\s+)재무기준일 (\d{4}-\d{2}-\d{2}) \(", r"\1financial data date \2 ("),
    (r"^(\s+)안내: 재무기준일을 가정 · 설계도 · 진행판에서 찾지 못해 평가기준일과 같다고 봅니다\. .*$",
     r"\1Note: the financial data date was not found in the assumptions, blueprint or progress board, so it is taken to equal "
     r"the valuation date. If the statements end on another date, write `메타.재무기준일` in the assumptions or pass --재무기준일 YYYY-MM-DD"),
    # ── investor-mode stop questions, dynamic lines (판단모형.py --멈춤문항)
    (r"^(\s+)아래 표: 공시에 나온 매출 구분과 비중(?:\(금액 단위 (.+)\))?$", lambda m: "%sTable below: revenue segments in the filings and their shares%s" % (m.group(1),
        " (amounts in %s)" % {"백만달러": "USD millions", "달러": "USD", "천달러": "USD thousands", "백만원": "KRW millions", "원": "KRW", "억원": "KRW 100 millions"}.get(m.group(2), m.group(2)) if m.group(2) else "")),
    (r"^(\s+)번호(\s+)구분(\s+)(.*)$", lambda m: "%sNo. %sSegment%s%s" % (m.group(1), m.group(2), m.group(3),
        re.sub(r"(\d{4})년 금액\(비중\)", r"FY\1 amount (share)", re.sub(r"(\S+) 금액\(비중\)", r"\1 amount (share)", m.group(4))) if "년 금액" not in m.group(4) else re.sub(r"(\d{4})년 금액\(비중\)", r"FY\1 amount (share)", m.group(4)))),
    (r"^(\s+)비교 집단: (.*?)(?: · 회사 (\d+)곳)?$", lambda m: "%sComparison group: %s%s" % (m.group(1),
        m.group(2).replace("같은 규모", "same size").replace("(5년 창)", " (5-year window)").replace("천억", "00 billion KRW").replace("조", " trillion KRW").replace("없음", "none"),
        " · %s companies" % m.group(3) if m.group(3) else "")),
    (r"^(\s+)\((가|나|다|라|마|바)\) (줄어든다|아래쪽|가운데|위쪽|아주 빠름|모르겠다)(\s+)(?:연 ([+-]?\d+\.\d)%|자료 없음)$",
     lambda m: "%s(%s) %-10s%s%s" % (m.group(1), "ABCDEF"["가나다라마바".index(m.group(2))],
        {"줄어든다": "shrinks", "아래쪽": "lower", "가운데": "middle", "위쪽": "upper", "아주 빠름": "very fast", "모르겠다": "don't know"}[m.group(3)],
        m.group(4), ("%s%% a year" % m.group(5)) if m.group(5) else "no data")),
    (r"^(\s+)해(\s+)매출 증감(\s+)영업이익률$", r"\1Year\2Revenue change\3Operating margin"),
    (r"^(\s+)이 답이 이번 값에 쓰이나: 쓰이지 않음\. 지금 판단 기록\((.+?)\)에 이 답을 읽는 규칙이 없습니다$",
     r"\1Is this answer used in this value: no. The current judgment record (\2) has no rule that reads this answer"),
    (r"^(\s+)이 답이 이번 값에 쓰이나: 씀\. 지금 판단 기록\((.+?)\)에서 아래 규칙이 이 답을 읽어 값에 썼습니다$",
     r"\1Is this answer used in this value: yes. In the current judgment record (\2) the rules below read this answer and used it in the value"),
    (r"^(\s+)이 답이 이번 값에 쓰이나: 쓰이지 않음\. 지금 판단 기록\((.+?)\)에서 이 답을 읽는 규칙은 값에 쓰지 않았습니다\. 답은 참고로 보이기만 합니다$",
     r"\1Is this answer used in this value: no. In the current judgment record (\2) the rules that read this answer did not use it in the value. The answer is shown for reference only"),
    (r"^(\s+)\(아래 표를 만들지 못했습니다: (.*)\)$", r"\1(the table below could not be made: \2)"),
    (r"자료 없음", "no data"),
    # research gate messages (조사관문.py), branch labels first
    (r"\b(A2) 재무제표 · 주석\b", r"\1 statements and notes"), (r"\b(B1) 매출\b", r"\1 revenue"),
    (r"\b(A3) 원가 · 설비 · 운전자본\b", r"\1 costs, capacity and working capital"), (r"\b(C1) 유사기업\b", r"\1 peers"),
    (r"\b(D) 외부 제약\b", r"\1 external limits"), (r"\b(B2) 매출 심화\b", r"\1 revenue deep dive"),
    (r"\b(C2) 유사기업 재료\b", r"\1 peer material"), (r"\b(E) 비용 동인\b", r"\1 cost drivers"), (r"\b(F) 투자 능력\b", r"\1 investment capacity"),
    (r": 산출 파일이 없습니다", ": the output file is missing"), (r": 산출 파일이 JSON 이 아닙니다", ": the output file is not JSON"),
    (r": 산출 파일이 비어 있습니다", ": the output file is empty"), (r": 산출 파일을 읽을 수 없습니다", ": the output file cannot be read"),
    (r": 조사 파일이 없습니다", ": the research file is missing"), (r": 조사 파일을 읽을 수 없습니다", ": the research file cannot be read"),
    (r": 조사 파일이 비어 있습니다", ": the research file is empty"),
    (r": 원천 값이 없습니다", ": no source values"), (r": 재무제표 기준일이 적혀 있지 않습니다", ": the statement date is not written"),
    (r": 조사한 재무제표는 (\S+)인데 이번 재무기준일은 (\S+)입니다", r": the statements researched are as of \1 but this run's financial data date is \2"),
    (r": 끝나지 않았습니다 \(상태: ", ": not finished (status: "),
    (r": 조사의 평가기준일은 (\S+)인데 이번은 (\S+)입니다", r": the research valuation date is \1 but this run's is \2"),
    (r": 일부만 끝났습니다\. ", ": only partly finished. "), (r": 일부만 끝났는데 사유가 없습니다 \(상태: ", ": only partly finished and no reason given (status: "),
    (r": 다른 회사의 조사로 보입니다 \(조사 대상: (.*?), 이번 회사: ", r": looks like research on another company (researched: \1, this company: "),
    (r": 출처 주소가 (\d+)개뿐입니다 \(최소 (\d+)개\)", r": only \1 source URLs (at least \2)"), (r": 관측치가 없습니다", ": no observations"),
    (r": 확정한 유사기업이 없습니다", ": no confirmed peers"), (r": 확정한 유사기업이 (\d+)곳입니다 \((\d+)곳 미만\)", r": \1 confirmed peers (under \2)"),
    (r": 제약 조사 내용이 없습니다", ": no external limit findings"),
    (r": 산출 머리에 (.+?) 칸이 없습니다", r": the output head has no \1 field"),
    (r"재무자료가 오래됐습니다: 재무기준일 (\S+), 평가기준일 (\S+) \((\d+)일 차이, 한도 (\d+)일\)",
     r"The financial data is too old: financial data date \1, valuation date \2 (\3 days apart, limit \4 days)"),
    (r"재무기준일 (\S+)이 평가기준일 (\S+)보다 뒤입니다", r"The financial data date \1 is after the valuation date \2"),
    (r"평가기준일 (\S+)이 오늘 (\S+)보다 뒤입니다", r"The valuation date \1 is after today \2"),
    (r"재무기준일이 비어 있어 평가기준일 (\S+)과 같다고 봅니다", r"The financial data date is blank, so it is taken to equal the valuation date \1"),
    (r"^(\s*)다섯 갈래 조사 결과 점검$", r"\1Check of the five research branches"),
    (r"(\S+) 자기 점검 다시 돌기 (\d+)/(\d+)회\(기록 ", r"\1 self-check rerun \2 of \3 (record "),
    (r"조사관문에서 막혔습니다 \((\d+)건\)\. 주당가치를 내지 않습니다\.", r"Stopped at the research gate (\1 items). No value per share is computed."),
    (r"갈래 발동 갈래 발동 장부\((" + SP + r")\)가 없습니다\. 갈래를 서브에이전트로 발동하지 않았거나 ADDER 플러그인 훅이 꺼져 있습니다\. 훅이 꺼져 있었다면: ",
     r"branch launch: the branch launch ledger (\1) is missing. The branches were not launched as subagents, or the ADDER plugin hook is off. If the hook was off: "),
    (r"ADDER 플러그인 훅이 꺼져 있습니다\. 클로드코드에서 (" + SP + r") 와 (" + SP + r") 로 플러그인을 설치하고\(설치했으면 (" + SP + r") 에서 adder 를 켜고, 옛 판이면 (" + SP + r")\) 클로드코드를 다시 연 뒤 (" + SP + r") 부터 다시 돌립니다\. 갈래 발동 장부는 이 훅만 적습니다",
     r"The ADDER plugin hook is off. In Claude Code install the plugin with \1 and \2 (if installed, turn adder on in \3; for an older version run \4), reopen Claude Code and start again from \5. Only this hook writes the branch launch ledger"),
    (r"\. 훅을 켠 뒤 갈래를 다시 발동해야 장부가 생깁니다\. 장부 도입 전의 옛 회차면 (" + SP + r") <사유> 를 줍니다",
     r". The ledger appears only when the branches are launched again after the hook is on. For an older run made before the ledger existed, pass \1 <reason>"),
    (r"^다섯 갈래 조사\((" + SP + r")\)를 서브에이전트로 먼저 끝내십시오\. 본선이 갈래 산출을 대신 쓰지 않습니다\. 조사 폴더: ",
     r"Finish the five research branches (\1) as subagents first. The main line does not write branch output in their place. Research folder: "),
    (r"(\S+) 갈래 재개\((" + SP + r"|SendMessage)\) · 재발동 (\d+)/(\d+)회\(기록 ", r"\1 branch resume (SendMessage) or relaunch \3 of \4 (record "),
    (r"(\S+) 갈래 재개\((" + SP + r"|SendMessage)\) · 재발동 상한 (\d+)/(\d+)회에 닿았습니다\. 더 다시 돌지 않고 ",
     r"\1 branch resume (SendMessage) or relaunch reached the limit, \3 of \4. No more reruns; "),
    (r"(\S+) 자기 점검 다시 돌기 상한 (\d+)/(\d+)회에 닿았습니다\. 더 다시 돌지 않고 ",
     r"\1 self-check rerun reached the limit, \2 of \3. No more reruns; "),
    (r"이 막음\(조사관문\)으로 끝납니다\. 시도한 것\(", "it ends with this stop (research gate). Tried ("),
    (r"지금 산출을 (" + SP + r") 와 (" + SP + r")\(남은 위반\)로 남기고 끝냅니다\(관문 · 본선이 그 막음으로 받습니다\)\. 시도한 것\(",
     r"the current output is left as \1 with \2 (the remaining violations) and the branch ends (the gate and the main line take that stop). Tried ("),
    (r"\): 처음: ", "): first: "), (r"( |: )(\d+)회 뒤: ", r"\1after \2: "),
    # ── 사전컴파일 --일괄: the duet documents are optional
    (r"^\[참고\] 듀엣 문서\((.+?)\)를 만들지 못했습니다\. 듀엣은 없어도 되는 문서입니다(\. 워크북과 레터는 그대로 만들어졌습니다)?$",
     lambda m: "[Note] The duet document (%s) was not built. The duet is optional%s" % (
         m.group(1).replace("회계사용 듀엣", "accountant duet").replace("투자자용 듀엣", "investor duet"),
         ". The workbook and the letter were built as usual" if m.group(2) else "")),
    # ── run chain (회차실행)
    (r"^(%s)(\s{2,})(?!\s)(?!(?:%s)\b)(?=.*[가-힣])(.+)$" % ("|".join(re.escape(k) for k in sorted(STAGE_DESC, key=len, reverse=True)),
                                                       "|".join(re.escape(k) for k in sorted(RUN_STATUS_WORDS, key=len, reverse=True))),
     lambda m: "`%s` (%s)%s%s" % (m.group(1), STAGE[m.group(1)], m.group(2), STAGE_DESC[m.group(1)])),
    (r"^회차실행 \u2014 (.+?) · (US|KR) · T (\S+) · F (\S+) · 결산월 (\d+) · 단계 (\d+)$",
     r"Run chain: \1 · \2 · T \3 · F \4 · fiscal year end month \5 · stages \6"),
    (r"^진행판 \u2014 (.+?) · (US|KR) · T (\S+) · F (\S+) · 결산월 (\d+)$",
     r"Progress board: \1 · \2 · T \3 · F \4 · fiscal year end month \5"),
    (r"^진행판 회사 칸에서 읽음\(인자 · 가정에 없어서\): ",
     "Read from the progress board company record (not in the arguments or assumptions): "),
    (r"종목 (\S+) · 종가 (\S+)", r"ticker \1 · close \2"),
    (r"^(\s*)(%s)(\s+)(%s)(\s+rc=.*)$" % (_d(STAGE), _d(STATUS)), _stage_row),
    (r"(?<=rc=\d)(\s+)(\d+(?:\.\d+)?)초", r"\1\2s"),
    (r"(?<=rc=시간초과)(\s+)(\d+(?:\.\d+)?)초", r"\1\2s"),
    (r"^멈춤 \u2014 (\S+) \(rc (\S+)\) · 로그 " + MG, r"Stopped at stage `\1` (rc \2) · log \3 (Korean text)"),
    (r"(?<=\s)저장: ", "saved: "),
    (r"요약: 반영 사건 (\d+) · 확인 불가 (\d+)(\([^)]*\))? · 사람이 볼 사건 · 적을 것 (\d+) · 일반 안내 (\d+)줄\(공시에서 찾은 사건 아님\)",
     lambda m: "summary: events applied %s · unverifiable %s%s · events for a person to review or enter %s · general notes %s lines (not events found in filings)"
     % (m.group(1), m.group(2), (" " + _event_list(re.match(r"\((.*)\)", m.group(3)))) if m.group(3) else "", m.group(4), m.group(5))),
    (r"사이채움: 채움 (\d+) · 못 채움 (\d+)", r"between-fill: filled \1 · not filled \2"),
    # ── first screens of a new user (가정열맞춤, sec_fetch, 공시채움)
    (r"^가정열맞춤 \u2014 새 열: ", "Column alignment: new columns: "),
    (r"^(\s*)옮긴 열: (.*)$", lambda m: "%smoved columns: %s" % (m.group(1), m.group(2).replace(" \u2192 ", " to "))),
    (r"^CIK 확인: ", "CIK found: "),
    (r"^최근 제출 서류 \(form " + M + r" 기준일 " + M + r" 접수일 " + M + r" accession " + M + r" 문서\)$",
     "Recent filings (form, period, filed, accession, document)"),
    (r"^us-gaap 태그 수: (\d+) " + M + r" ifrs-full 태그 수: (\d+) " + M + r" dei 태그 수: (\d+) \u2014 태그는 가정하지 말고 훑어서 고른다$",
     r"tags: us-gaap \1, ifrs-full \2, dei \3 (do not assume tags; scan them and choose)"),
    (r"^기준일분기 (\S+)\s+기간 끝 (\S+) · 제출 (\S+) \u2192 ", r"Report for F's quarter: \1, period end \2, filed \3, saved as "),
    (r"^직전 (\S+)\s+기간 끝 (\S+) · 제출 (\S+) \u2192 ", r"Last annual report: \1, period end \2, filed \3, saved as "),
    (r"^공시채움 \u2014 채움 (\d+) · 못 채움 (\d+)$", r"Filing fill: filled \1 · not filled \2"),
    (r"^적었습니다 \u2014 (" + M + r") · 기록 ", r"written: \1 · record "),
    (r"^(\s*)채움 원천 (\d+) (\S+) = ", r"\1filled: source line \2 \3 = "),
    (r"^(\s*)못 채움 원천 (\S+)\s+\u2014 ", r"\1not filled: source lines \2: "),
    # ── first-user fixes (사이채움 kept values, fiscal month stop, anchor step, extension tag acquisition, type hold)
    (r"^(\s*)못 채움 원천 (\d+) (\S*) \u2014 ", r"\1not filled: source line \2 \3: "),
    (r"사람이 적은 값\(([^)]*)\) · 글을 그대로 둔다\(지우지 않는다\)\. ",
     lambda m: "the value a person wrote (%s) and the text are kept (not erased). "
     % ("blank" if m.group(1) == "빈칸" else m.group(1))),
    (r"적은 표지를 받지 않았다: ", "the mark written was not accepted: "),
    (r"셋째 칸에 닫는 표지\(" + MG + r" · " + MG + r"\)가 없다", r"the third entry has no closing mark (\1 or \2)"),
    (r"\.? ?배당 선언은 없음 주장이 아니라 사건 있음이다\. 그 배당 가운데 \(F, T\] 에 지급한 현금을 기준일 열에 값으로 적고, "
     r"셋째 칸은 " + MG + r" 뒤에 지급 사실과 문서\(지급일 · 10-Q · 8-K · 접수번호\)를 적는다\(선언 · 결의 문구는 넣지 않는다\)\. "
     r"지급일이 평가기준일 뒤라 \(F, T\] 지급이 없으면 값 0 에 " + MG + r" 뒤 지급일과 문서를 적는다\. "
     r"F 에 이미 선언된 몫은 F 재무상태표의 미지급배당\(기타유동부채 안일 수 있다\)이므로 133 에 다시 넣지 않는다",
     r". A dividend declaration is an event, not a no-event claim. Enter in the valuation-date column the cash of that "
     r"dividend paid in (F, T], and in the third entry write after \1 the payment and the document (payment date, 10-Q, "
     r"8-K, accession number), not the declaration wording. If the payment date is after the valuation date and nothing "
     r"was paid in (F, T], enter 0 and write after \2 the payment date and the document. The amount already declared at F "
     r"is dividends payable on the F balance sheet (possibly inside other current liabilities), so it is not entered "
     r"again on line 133"),
    (r"표지 뒤 출처 " + MG + r" 가 없음 주장과 함께 사건 " + MG + r" 이 있다고 적어 출처로 받지 않는다",
     r"the source \1 after the mark says the event \2 took place next to the no-event claim, so it is not accepted"),
    (r"표지 뒤 출처 " + MG + r" 가 사건 " + MG + r" 이 있다고 적어 출처로 받지 않는다\(사건이 없으면 없음을, 값이면 그 값의 출처를 적는다\)",
     r"the source \1 after the mark says the event \2 was decided or took place, so it is not accepted (write the no-event "
     r"claim if there was no event, or the source of the value)"),
    (r"^(\s*※ )?결산월 어긋남: " + MG + r" 의 " + MG + r" (\d+) 인데 회사 회계연도 끝은 (\d+)월이다\(([^)]*)\)\. "
     r"열 ID 가 회사 분기와 어긋나게 선다\. 고칠 명령: ",
     lambda m: "%sFiscal month mismatch: %s %s is %s but the company's fiscal year ends in month %s (%s). The column IDs "
     "would not match the company's quarters. Command to fix: " % (m.group(1) or "", m.group(2), m.group(3), m.group(4),
                                                                    m.group(5), m.group(6))),
    (r"^가정열맞춤: 멈춤\. " + MG + r" (\d+) 인데 회사 회계연도 끝은 (\d+)월이다\(([^)]*)\)\. 이대로면 열 ID 가 회사 분기와 어긋난다\. "
     r"파일은 고치지 않았다\. 고칠 명령: ",
     r"Column alignment stopped: \1 is \2 but the company's fiscal year ends in month \3 (\4). As is, the column IDs would "
     r"not match the company's quarters. The file was not changed. Command to fix: "),
    (r"^(\S+) (\d+) 은 1 ~ 12 가 아니다", r"\1 \2 is not between 1 and 12"),
    (r"기간\.결산월 을 이 달로 적고 열을 다시 단다\(회사 회계연도 끝 달\. 6월 결산이면 6\)",
     "writes 기간.결산월 as this month and relabels the columns (the company's fiscal year-end month; 6 for a June year end)"),
    (r"이력: 재료 없음\. 이력판정이 정기 앵커 없이 돌아 해 수가 0 으로 적혔다\(감사받은 연간 재무가 0해라는 뜻이 아니다\)\. "
     r"앵커 단계를 먼저 돌린다: " + MG + r" 뒤 " + MG + r", 그 뒤 이 도구를 다시",
     r"history: no material. The history check ran without the periodic anchors, so it recorded 0 years (this does not "
     r"mean 0 years of audited annual statements). Run the anchor step first: \1, then \2, then this tool again"),
    (r"이력: 재료 없음\. 이력판정이 정기 앵커가 생기기 전에 돌아 해 수가 0 으로 적혔다\. " + MG + r" 로 다시 센 뒤 이 도구를 다시",
     r"history: no material. The history check ran before the periodic anchors existed, so it recorded 0 years. Count "
     r"again with \1, then run this tool again"),
    (r"이력: 재료 없음\(" + MG + r" · 정기 앵커 모두 없다\. 앵커 단계\(미국 " + MG + r" · 국내 " + MG + r"\) 뒤 " + MG + r" 를 먼저\)",
     r"history: no material (neither \1 nor the periodic anchors exist; run the anchor step (US \2, Korea \3) and then \4 first)"),
    (r"(\*\*)?인수 현금이 회사 확장 태그에만 있습니다: (.*?)\.(\*\*)? 표준 사업결합 태그\(([^)]*)\)에 없어 사업결합 · 편입 판단이 이 값을 "
     r"보지 못했습니다\. 값은 고치지 않았습니다",
     lambda m: "%sAcquisition cash is only in a company extension tag: %s.%s The standard business combination tags (%s) do "
     "not carry it, so the business combination and acquisition checks did not see this value. The values were not changed"
     % (m.group(1) or "", m.group(2), m.group(3) or "", m.group(4).replace(" · ", ", "))),
    (r"회사 확장 태그의 인수 현금\(편입 후보\)", "acquisition cash in a company extension tag (acquisition candidate)"),
    (r"받아 둔 인스턴스의 회사 확장 태그에 연간 인수 현금이 있습니다: (.*?)\. 확장 태그 이름에 무형자산 · 기타 자산 매입이 함께 든 꼴이면 "
     r"그 몫을 가릅니다\. 10-K 사업결합 주석에서 피취득 회사, 취득일, 대가, 취득일 뒤 매출을 찾아 편입인지 정하고, 편입이면 그 해 매출 증가율 근거 · "
     r"거친바퀴 편입 크기에 적습니다\. 편입이 아니면 그 까닭을 사유로 적어 닫습니다",
     r"A company extension tag in the saved instance carries annual acquisition cash: \1. If the tag name also holds "
     r"intangible or other asset purchases, split that part off. Find the acquired company, acquisition date, consideration "
     r"and post-acquisition revenue in the 10-K business combination note to decide whether it is an acquisition; if it is, "
     r"record it in that year's revenue growth basis and the rough sensitivity acquisition size. If it is not, close the "
     r"question with the reason"),
    (r"물음: 유형 낱말 점수가 모두 0 이라 재무 지문 후보 " + MG + r" 를 확정하지 않았다\. 사람이 Item 1 · segment 주석으로 유형을 정한다\(보류후보 참고\)",
     r"question: every company type word score is 0, so the financial fingerprint candidate \1 was not confirmed. A person "
     r"sets the type from Item 1 and the segment note (see the held candidates)"),
    (r"미지급배당 자리 " + MG + r": F 재무상태표에 미지급배당 태그가 없으나 (\S+)\(기간 끝 (\S+), (\S+)\) 주석이 " + MG + r" 라고 적는다\. "
     r"F 잔액은 0 이 아니다\(기타 유동부채 안\)\. 그 금액\(같은 주석의 선언 배당 표\)을 13번 브리지 차감 행\(([^)]*)\)으로 가를지, "
     r"운전자본에 남기고 133 에 F 뒤 지급 현금\(F 앞 선언 몫 포함\)을 적을지 사람이 정한다",
     lambda m: "Placement of the dividends payable %s: the F balance sheet has no dividends payable tag, but the %s note "
     "(period ended %s, accession %s) says %s. The balance at F is not 0 (it sits in other current liabilities). A person "
     "decides whether to move that amount (from the declared dividend table of the same note) to a sheet 13 bridge "
     "deduction line (%s) or to leave it in working capital and enter on line 133 the cash paid after F (including "
     "dividends declared before F)" % (m.group(1), m.group(2), m.group(3), m.group(4), m.group(5),
                                       m.group(6).replace(" · ", ", "))),
    (r"환경변수 (\S+) 이 없습니다\. 값은 화면에 적지 마십시오\.", r"Environment variable \1 is not set. Do not print its value on screen."),
    (r"자체 검사 요약 \u2014 오류 (\d+)건 · 경보 (\d+)건 · 목록 (\d+)건 \(오류·경보가 rc에 반영됩니다\)",
     r"Self-check summary: errors \1 · warnings \2 · list \3 (errors and warnings set the exit code)"),
    (r"종료 코드 (\d) \(0 통과 (" + M + r") 1 발견 (" + M + r") 2 입력오류\)", r"exit code \1 (0 pass \2 1 found \3 2 input error)"),
    (r"영문판 키트라 본판 워크북이 마감에서 영문으로 바뀐다\. 따로 짓는 영어판" + MG + r"은 없다",
     r"English edition kit: the main workbook is turned into English at close. There is no separate English build \1"),
    (r"영문판 키트라 본판 워크북이 마감에서 영문으로 바뀐다\. 따로 짓는 영어판\(" + MG + r"\)은 없다",
     r"English edition kit: the main workbook is turned into English at close. There is no separate English build (\1)"),
    (r"판정: 통과\(경보 (\d+) · 알림 (\d+) · 빠짐 (\d+)\)", r"verdict: passed (warnings \1 · notes \2 · missing \3)"),
    (r"판정: 불통\(", "verdict: failed ("),
    (r"요약 \u2014 돎 (\d+) · 돎\(경보\) (\d+) · 건너뜀 (\d+) · 실패 (\d+)",
     r"summary: ran \1 · ran with warning \2 · skipped \3 · failed \4"),
    (r"영문 점검(\s+)통과 \(", r"English check\1passed ("),
    (r"영문 점검(\s+)실패 \(", r"English check\1FAILED ("),
    (r"S 갈래를 돌리지 않았다\((" + M + r") 없음\)", r"branch S was not run (no \1)"),
    (r"기법검토 재료: 기법 (\d+) · 돌았음 (\d+) · 건너뜀 (\d+) · 폴백 (\d+) · 산출 없음 (\d+) · 제안 (\d+) · 표지 (\d+) 저장 ",
     r"technique review material: techniques \1 · ran \2 · skipped \3 · fallback \4 · no output \5 · proposals \6 · marks \7 saved "),
    (r"주가를 받지 못했다 \u2014 시세 응답에 계열이 없다\(하루 한도\(무료 키 25회\)\) \(비슷한 값으로 메우지 않는다\)",
     "No closing prices received: the quote reply has no series (daily limit of the free key, 25 requests). No similar value is filled in"),
    (r"지수를 받지 못했다 \u2014 지수 일봉을 받지 못했다\(시세 응답에 계열이 없다\(하루 한도\(무료 키 25회\)\)\) \u2014 비슷한 값으로 메우지 않는다",
     "No index received: no daily index series (the quote reply has no series: daily limit of the free key, 25 requests). No similar value is filled in"),
    (r"\(오늘 (\S+ \S+) 같은 입력으로 이미 한도에 걸려 다시 부르지 않았다\. 날이 바뀌거나 입력이 바뀌면 다시 부른다\. 오늘 다시 부르려면 " + MG + r" 를 치운다\)",
     r"(today \1 the same inputs already hit the limit, so it was not called again. A new day or changed inputs call it again. To call it again today, move \2 away)"),
    (r"성격확정은 비웠습니다 \u2014 사람이 멈춤 통지의 성격 확인 목록을 보고 적습니다\. 자체검사 ㊶ 이 그 전까지 경보합니다",
     "Behavior confirmation left blank: a person writes it after reading the behavior list in the stop notice. Self-check ㊶ warns until then"),
    (r"본선이 채울 것: 구분\[\]\.판정 · 방법 · 매출구분 \u2014 그 뒤 " + MG + r" 를 " + MG + r"으로\(자체검사 ⑮ 가 방법과 구조를 대 본다\)",
     r"For the main session to fill: `구분[].판정`, `방법`, `매출구분`; then set \1 to \2 (self-check ⑮ compares the method with the structure)"),
    (r"해당 없음 능력매출상한 \u2014 숫자 대조 (\w+) \u2014 문턱 넘음 없음\(잰 비율 (\d+)\) \u2014 능력이 매출 상한이 아니다",
     r"n/a capacity revenue ceiling: number check \1, no threshold crossed (\2 ratios measured); capacity is not a revenue ceiling"),
    (r"en 글: (\d+)칸 옮김 · 틀 꼴이 없는 문장 (\d+)\(그 칸은 한국어로 남는다\. " + MG + r" " + MG + r" 에 꼴을 더한다\. 목록은 JSON " + MG + r"\)",
     r"English text: \1 cells moved · \2 sentences without a template form (those cells stay Korean; add forms to \4 in \3; the list is JSON \5)"),
    (r"주의 (\d+) (\w+) \u2014 반기 · 분기 보고서에 직원 현황이 없어 (\w+) 직원 수를 기준일 인원 후보로 냈다\(근거 확인상태 " + MG + r" \u2014 사람 확인\)",
     r"caution \1 \2: the quarterly report has no employee data, so the \3 employee count is the candidate headcount at the financial data date (basis status \4; a person confirms)"),
    (r"(\S+) 8-K 제출 (\S+) · 첨부 (\d+) · ", lambda m: "%s 8-K filed %s · exhibits %s · " % ({"직전": "previous", "이번": "current"}.get(m.group(1), m.group(1)), m.group(2), m.group(3))),
    (r"\(보도자료 (\d+)자\)", r"(press release \1 characters)"),
    (r"다음: python ", "next: python "),

    # ── long history (sec_앵커, 이력판정) and the gate ② material they share with DCF적합성
    (r"^(FY\d{4})  매출 ", r"\1  revenue "),
    (r"(?<=\d|-)(\s+)매출원가 (?=\s*[\d-])", r"\1COGS "),
    (r"(?<=\d|-)(\s+)총영업비용 (?=\s*[\d-])", r"\1total opex "),
    (r"(?<=\d|-)(\s+)영업이익 (?=\s*[\d-])", r"\1operating income "),
    (r"  \u2190 계산\(매출\u2212총비용\)", "  (calculated: revenue less total costs)"),
    (r"  \u2190 계산\(매출\u2212원가\u2212판관(\d+)계열\)", r"  (calculated: revenue less COGS less \1 SG&A series)"),
    (r"  \[기준단절\]", "  [basis break]"),
    (r"^부호 전환 (\d+) 회: (.*?) \| 멈춤: ", r"sign changes: \1 \2 | stopped: "),
    (r"(?<=stopped: )전환 2회 도달", "two sign changes reached"),
    (r"(?<=stopped: )상한", "year limit reached"),
    (r"(?<=stopped: )자료 소진 \(후보 태그를 다 훑었다\)", "data exhausted (all candidate tags scanned)"),
    (r"\*\*연간 보고서가 없다\*\* \u2014 companyfacts 에 (.+?) 만 있고 10-K·20-F 가 하나도 없다\. 태그 문제가 아니다\. "
     r"이 CIK 가 연간 보고를 안 내는 것이니\(지주회사 재편·상장 직후·법인 변경\) \*\*보고 법인을 다시 찾으십시오\*\*",
     r"**no annual report**: companyfacts holds only \1 and no 10-K or 20-F. This is not a tag problem: this CIK files no "
     r"annual report (holding company reorganization, just listed, or a changed entity). **Find the reporting entity again**"),
    (r"\*\*연간 duration 을 못 잡았다\*\* \u2014 (.+?) 는 있는데 결산월 (\d+)월 말에 끝나는 330~400일 구간이 없다\. "
     r"결산월 감지가 틀렸을 수 있으니 " + MG + r" 로 지정해 보십시오",
     r"**no annual duration found**: \1 exists, but no 330 to 400 day period ends at the end of month \2. The fiscal "
     r"year end month may be detected wrongly; set it with \3"),
    (r" \u2014 \*\*기준 단절로 옛 사슬을 끊었다\*\*\((.*?)\)\. 이었다면 (\d+)해 · 부호 전환 (\d+)회 \u2014 " + MG +
     r" 으로 표식을 달고 이을 수 있다\(기준이 바뀐 해를 섞는 판단은 사람이 한다\)",
     r"; **the old chain was cut at a basis break** (\1). Joined, it would be \2 years with \3 sign changes; \4 joins it "
     r"with a mark (a person decides whether to mix years reported under a changed standard)"),
    (r" \u2014 끊긴 옛 사슬을 " + MG + r" 표식을 달고 이었다\((\d+)건\)", r"; the cut old chain was joined with the \1 mark (\2)"),
    (r" \u2014 ★6개 사업연도에 못 미친다", "; ★ fewer than six fiscal years"),
    (r"^관문 ② 재료: ", "Gate ② material: "),
    (r"전부 흑자\(전환 0회\) \u2014 관문 ② 에 안 걸린다\. ?", "all years profitable (0 sign changes), so gate ② does not apply. "),
    (r"사이클 진폭은 이익률 재료가 없어 못 쟀다", "Cycle amplitude not measured: no margin data"),
    (r"영업이익률 ([\d.\-]+)%~([\d.\-]+)%\(최고 ÷ 최저 ([\d.]+)배 < (\d+)배\) \u2014 평상시 구간이 넓다",
     r"Operating margin \1% to \2% (high ÷ low \3 times < \4 times): a normal range"),
    (r"\*\*다만 흑자 속 사이클이다\*\* \u2014 영업이익률 ([\d.\-]+)%~([\d.\-]+)%\(최고 ÷ 최저 ([\d.]+)배 ≥ (\d+)배, 오르내림\)\. "
     r"관측 창이 한 국면에만 걸쳤는지 보고\(정상 이익률 · 상하한 · 국면 범위가 정점이나 바닥에 묶이지 않게\), ",
     r"**But this is a cycle within profits**: operating margin \1% to \2% (high ÷ low \3 times ≥ \4 times, up and down). "
     r"Check whether the observation window covers only one phase (so that the normal margin, the bounds and the phase "
     r"range are not tied to a peak or a trough); "),
    (r"\*\*다만 이익률이 한 방향\((상승|하락)\)으로 크게 옮겨 갔다\*\* \u2014 영업이익률 ([\d.\-]+)%~([\d.\-]+)%\(최고 ÷ 최저 ([\d.]+)배 ≥ (\d+)배\)\. "
     r"규모의 경제 · 구조 변화로 옮겨 간 것이면 옛 구간을 평상시에 섞지 말고 최근 구간이 앞으로의 평상시에 가까운지 본다\. 사이클의 한쪽 국면이면 ",
     lambda m: ("**But the margin moved far in one direction (%s)**: operating margin %s%% to %s%% (high ÷ low %s times ≥ %s times). "
                "If scale economies or a structural change moved it, do not mix the old range into the normal range; check "
                "whether the recent range is close to the normal range ahead. If it is one phase of a cycle, "
                % ({"상승": "up", "하락": "down"}[m.group(1)], m.group(2), m.group(3), m.group(4), m.group(5)))),
    (r"영업이익률 ([\d.\-]+)%~([\d.\-]+)%\(최저 이익률 0 \u2014 최고 ÷ 최저 배수를 잴 수 없다\)\. 손익분기 언저리의 해가 있으니 "
     r"관측 창이 한 국면에만 걸쳤는지 사람이 보고, ",
     r"Operating margin \1% to \2% (lowest margin 0, so the high ÷ low ratio cannot be measured). Some years are near "
     r"break-even, so a person checks whether the observation window covers only one phase; "),
    (r"모자라면 " + MG + r" 를 늘리거나 기준 단절로 끊은 옛 사슬\(" + MG + r"\)을 본다",
     r"if it falls short, raise \1 or look at the old chain cut at the basis break (\2)"),
    (r"전부 적자\(전환 0회\) \u2014 최근이 단조 개선이면 T4\(전환 미완\)의 예고, 아니면 관문 ② 에 걸린다\(자체검사 ⓪ 이 이익률로 가른다\)",
     "all years loss-making (0 sign changes): if recent years improve steadily this foreshadows T4 (turnaround not "
     "complete), otherwise gate ② applies (self-check ⓪ decides by margin)"),
    (r"부호 전환 (\d+)회 \u2014 한 번 꺾여 돌아오지 않은 것인지, 진폭이 사이클인지 한 번의 사건인지 관문 ② 를 판정하십시오",
     r"\1 sign changes: judge gate ② (a single break that did not come back, or an amplitude that is a cycle or a one-off event)"),
    (r" ?\(참고: 기준 단절로 끊은 옛 사슬을 이었다면 (\d+)해 · 부호 전환 (\d+)회 \u2014 기준 개정 차이면 그 해들도 관문 ② 의 관측으로 볼지 사람이 정한다\)",
     r" (note: joined with the old chain cut at the basis break, \1 years and \2 sign changes; if the difference is a "
     r"change in the standard, a person decides whether those years count as gate ② observations)"),
    (r"(?<=Gate ② material: )재료 없음$", "no material"),
    (r"^  ※ 옛 사슬을 끊었다 \u2014 " + MG + r" \(최신 (\S+) 와 (\S+) 에서 ([\d.]+)% 차\) · 끊긴 해 (\S+)$",
     lambda m: "  ※ old chain cut: %s (differs from the latest %s by %s%% in %s) · years cut %s"
     % (m.group(1), m.group(2), m.group(4), m.group(3), "none" if m.group(5) == "없음" else m.group(5).replace("~", " to "))),
    (r"^  ⚠ 판관비 칸이 잔여\(총영업비용\)와 벌어진 해 (\d+) 개 \u2014 태그가 판관비의 일부만 잡은 것입니다\.$",
     r"  ⚠ The SG&A cell differs from the residual (total opex) in \1 years: the tag caught only part of SG&A."),
    (r"^(\s+)(FY\d{4})  매출 대비 ([+\-][\d.]+)%p$", r"\1\2  \3%p of revenue"),
    (r"^(\s+)\*\*판관비 칸을 그대로 읽지 마십시오\. 총영업비용\(잔여\)이 정본입니다\.\*\*$",
     r"\1**Do not read the SG&A cell as is. Total opex (the residual) is the reference.**"),
    (r"^" + MG + r" 이 없습니다\. " + MG + r" 를 먼저 돌리십시오\.$", r"\1 not found. Run \2 first."),
    (r"^이력판정 (?:저장|saved): ", "History check saved: "),
    (r"^  시장 (\S+) · 해 수 (\d+) · 경로 (평소|젊은 회사|범위 밖)$",
     lambda m: "  market %s · years %s · path: %s" % (m.group(1), m.group(2),
                                                     {"평소": "normal", "젊은 회사": "young company", "범위 밖": "out of scope"}[m.group(3)])),
    (r"(?<=\d{4}) 정기(?=\(| ·|\)| )", " annual"),
    (r"(?<=\d{4}) 신고서(?=\(| ·|\)| )", " registration statement"),
    (r"(?<=\d{4}) 분할회사 주석(?=\(| ·|\)| )", " spin-off note"),
    (r"(?<=annual|tement|e note)\((\d+)개월\)", r" (\1 months)"),
    (r"^  감사받은 연간 (\d+)해\((.*)\) \u2014 (\d+)해 이상이라 평소 경로$",
     r"  audited annual years: \1 (\2); \3 or more, so the normal path"),
    (r"^  감사받은 연간 (\d+)해\((.*)\) \u2014 (\d+)해 미만이라 젊은 회사 경로\(시장 규모 · 단위경제성 쪽\)$",
     r"  audited annual years: \1 (\2); under \3, so the young-company path (market size and unit economics)"),
    (r"^  감사받은 연간 재무가 없다\(정기 앵커 · 신고서재무 모두\) \u2014 범위 밖$",
     "  no audited annual financials (neither annual anchors nor registration statement financials): out of scope"),
    (r"^  감사받은 연간 (\d+)해 가운데 최근 구조 블록\((\d+)년부터\) 안의 해는 (\d+)해 \u2014 경계 앞 (\d+)해는 보고실체가 달라 해 수에서 뺐다$",
     r"  of \1 audited annual years, \3 fall in the latest structure block (from \2); the \4 years before the boundary "
     r"have a different reporting entity and are not counted"),
    (r"^(    \d{4} \S+\s+)(정기|신고서|분할회사 주석)(\s+)(\d+)개월 매출 (\S+) · 영업이익 (\S+) · ", _hist_row),
    (r"^  참고 이력 (\d+) · 제외 (\d+) · 겹침 (\d+)\(다름 (\d+)\)$",
     r"  reference history \1 · excluded \2 · overlaps \3 (different \4)"),
    (r"^  관문 ② \u2014 부호 (\[[^\]]*\]) · 전환 (\d+)회 · ", r"  gate ②: signs \1 · sign changes \2 · "),
    (r"^  앵커 보탬 \u2014 (.*?) · 보탠 해 (.*?) · (바뀜|같음\(쓰지 않음\)) · 사업연도수 (\S+) · 부호전환 (\S+) · 보존 (.*)$",
     lambda m: "  anchors added: %s · years added %s · %s · fiscal years %s · sign changes %s · kept %s" % (
         m.group(1), m.group(2), "changed" if m.group(3) == "바뀜" else "same (not written)", m.group(4), m.group(5), m.group(6))),
    (r"^  주의: 지은 때 가정 지문을 적지 못했다\(닫힘검사는 이 산출을 기억 · 시각으로 본다\)$",
     "  caution: the assumptions fingerprint at build time was not written (the close check reads this output by memory and time)"),
    (r"^원천 폴더가 없습니다: ", "Source folder not found: "),
    (r"^입력 오류 \u2014 ", "Input error: "),
    (r"^  경계 (\d+) (원천 바뀜|소급|분할|합병|인수|결합) \u2014 ", lambda m: "  boundary %s %s: " % (
        m.group(1), {"원천 바뀜": "source change", "소급": "restated", "분할": "spin-off", "합병": "merger",
                     "인수": "acquisition", "결합": "combination"}[m.group(2)])),

    # ── self-check headers and summary
    (r"^── 가정 JSON 자체 검사 \(워크북 없이 JSON만으로\) ──$", "── Assumptions JSON self-check (JSON only, no workbook) ──"),
    (r"^(%s)( .+?)((?: \u2014 (?:목록|경보|오류|참고) \d+| \u2014 OK| \u2014 해당 없음.*)?)$" % _CHECK_SYMS, _check_head),
    (r"^\s*기간 축 (\d+)열 \u2014 실적 (\d+)\((.*?)\) · 예측 (\d+)\((.*?)\) · 영구기간 TV$",
     r"  period axis \1 columns: actuals \2 (\3) · forecast \4 (\5) · terminal TV"),

    # ── hand-off ledger (넘긴몫) heads
    (r"^넘긴 몫: 전체 (\d+) · 미결 (\d+) · 사유로 닫힘 (\d+) · 묶음 (\d+)",
     r"Hand-off ledger: total \1 · open \2 · closed by reason \3 · groups \4"),
    (r" · 까닭경보 (\d+)\(확인 값과 까닭 글이 엇갈림\)", r" · reason warnings \1 (confirmed value and reason text disagree)"),
    (r"^먼저 볼 것\(묶음마다 맨 위 한 줄\. 무게 = 값 영향 또는 사람 몫 바닥, 판단값 " + MG + r"\):",
     r"Look first (top line of each group; weight = value impact, or the floor for a person's call; setting \1):"),
    (r"^묶음별 미결\(무게 순\):", "Open items by group (by weight):"),
    (r"^종류별 미결: ", "Open items by kind: "),
    (r"^확인 값과 까닭 글이 엇갈림\(닫힌 줄 (\d+)\. 결정은 확인 값이 받았다\. 까닭 글이 다른 결정이면 가정 칸을 고치고 다시 돌린다\):",
     r"Confirmed value and reason text disagree (closed lines: \1. The decision follows the confirmed value. If the reason text states another decision, fix the assumptions cell and run again):"),
    (r"^넘긴 몫: 미결 0", "Hand-off ledger: open 0"),

    # ── between-dates lines (사이 자본거래)
    (r"사이 자본거래 확인 불가가 닫히지 않았다: ", "an unverifiable between-dates capital transaction is not closed: "),
    (r"사람이 닫은 사이 자본거래 값이 \(재무기준일, 평가기준일\] 값이 아닐 수 있다: ",
     "a between-dates value a person closed may not belong to (financial data date, valuation date]: "),
    (r"사람이 바꾼 사이 자본거래 값이 사람닫음 표지로 닫히지 않았다: ",
     "a between-dates value a person changed is not closed with a hand-close mark: "),
    (r"13번 (\d+) (%s)\(기준일 열 %s, 지금 빈칸\)" % (_d(INTERIM_LINE), COL),
     lambda m: "line %s %s (valuation-date column %s, now blank)" % (m.group(1), INTERIM_LINE[m.group(2)], m.group(3))),
    (r"13번 (\d+) (%s)\(기준일 열 %s, 값 %s\)" % (_d(INTERIM_LINE), COL, N),
     lambda m: "line %s %s (valuation-date column %s, value %s)" % (m.group(1), INTERIM_LINE[m.group(2)], m.group(3), m.group(4))),
    (r"엔진은 빈칸을 0 으로 읽어 이월 다리에서 이 거래가 빠진다", "The engine reads the blank as 0, so the roll-forward bridge leaves this transaction out"),
    (r"닫는 길: ", "To close: "),
    (r"13번 (\d+) 기준일 열\(%s\)에 회사 발표 · 다음 10-Q 의 값을 적고\(사건이 없으면 0\)" % COL,
     r"enter the company announcement or next 10-Q value in the valuation-date column (\2) of line \1 (0 if there was no event)"),
    (r"13번 (\d+) 기준일 열\(%s\)에 회사 발표 · 다음 10-Q 의 값을 적고\(사건이 없으면" % COL,
     r"enter the company announcement or next 10-Q value in the valuation-date column (\2) of line \1 (0 if there was no event"),
    (MG + r" 셋째 칸을 " + MG + r"\(사건이 없으면 " + MG + r"\)로 적는다",
     r"and start the third entry of \1 with \2 (\3 if there was no event)"),
    (r"\(예: 사람 확인: (.+?)\)", r"(for example Human confirmed: \1)"),
    (r"출처는 문서 종류 · 날짜 · 쪽 · 접수번호 · 공시 이름 가운데 하나를 담는다",
     "The source names a document type, date, page, accession number or filing name"),
    (r"출처가 비었거나 자리표시\(미확인 · 추후 · (?:N/A|" + M + r") · TBD 따위\) · 미결 낱말\(예정 · 검토 중 · pending 따위\)이면 닫히지 않는다",
     "An empty source, a placeholder (unconfirmed, later, N/A, TBD) or a pending word (planned, under review, pending) does not close it"),
    (r"그 뒤 공시채움 · 자체검사 · 넘긴몫을 다시 돌린다", "Then run `공시채움.py`, `자체검사.py` and `넘긴몫.py` again"),
    (r"사이 자본거래 확인 불가 줄\(13번 ([\d ·]+)\)은 " + MG + r" · " + MG + r" 으로 닫지 않는다",
     r"Unverifiable between-dates lines (lines \1) are not closed with \2 or \3"),
    (r"^닫힘 견줌: 경보 (\d+)", r"Closed-value comparison: warnings \1"),
    (r"^닫힘 경보: ", "Closed-value warning: "),
    (r"닫힘은 그대로 둔다\. \((\S+), (\S+)\] 값인지 사람이 다시 본다",
     r"The line stays closed. A person checks again that the value belongs to (\1, \2]"),

    # ── --사유 refusals (넘긴몫)
    (r"^키 (\S+) 인 줄\((.+?)\)을 닫지 않았습니다: ", r"Line \1 (\2) was not closed: "),
    (r"^키 (\S+) 인 줄이 지금 장부에 없습니다", r"No line with key \1 in the current ledger"),
    (r"이 줄은 사유나 확인으로 닫지 않는다", "this line is not closed by a reason or a confirmed value"),
    (r"사유가 예정 · 미루기 · 미확정 · 검토만 말한 꼴\(판단값 " + MG + r" · " + MG + r", 예: 예정 · 나중에 · 가닥 · 확정은 회의 뒤 · 확인 중 · 검토 후 유지 · 보류\)입니다",
     r"the reason only says the decision is planned, deferred, unsettled or under review (settings \1, \2; for example planned, later, tentative, decided after the meeting, being checked, kept after review, on hold)"),
    (r"사유가 (\d+)자\(공백 · 부호 뺌\)로 판단값 " + MG + r" (\d+)자 아래입니다",
     r"the reason has \1 characters (without spaces and marks), below the minimum \3 (setting \2)"),
    (r"영어 사유에 결정 말\(keep · kept · left · set · use · follow · same as · treat as · move to 따위, 판단값 " + MG + r"\)이 없습니다",
     r"the English reason has no decision word (keep, kept, left, set, use, follow, same as, treat as, move to; setting \1)"),
    (r"이 줄의 결정 칸을 못 찾았다\(분류를 묻는 줄인데 뿌리에 13번 행이 없어 어느 행 분류인지 못 세움\)",
     "the decision cell of this line was not found (the line asks for a classification, but its root has no sheet 13 row, so the row cannot be named)"),
    (r"사유 글에서 결정을 읽지 않는다", "The decision is not read from the reason text"),
    (r"결정을 바꾸려면 가정 " + MG + r" 를 고치고 다시 돌린다", r"To change the decision, edit \1 in the assumptions file and run again"),
    (r"지금 값을 그대로 둘 때는 " + MG + r" 로 닫는다", r"To keep the current value, close the line with \1"),
    (r"까닭이 붙어도 받지 않는 미루기 말 " + MG + r" 이 있습니다\(판단값 " + MG + r"\)",
     r"The reason holds the deferral word \1, which is refused even with a reason (setting \2)"),
    (r"지금 그 값을 무엇으로 두었는지 적고, 아직 정하지 않았으면 줄을 열어 둡니다",
     "Write what the value is set to now; if it is not decided yet, leave the line open"),
    (r"그 값을 둔 까닭\(어느 실적 · 원문 · 판단\)을 적습니다", "Write why the value was set (which actuals, filing text or judgment)"),
    (r"무엇으로 두었는지와 그 출처를 적습니다\(예: (.+?)\)", r"Write what it was set to and its source (for example \1)"),
    (r"이 줄은 원가 줄 성격을 묻는다", "this line asks for the cost behavior of a cost line"),
    (r"동인 지도 " + MG + r" 성격 칸\(" + MG + r" · " + MG + r"\)이 비어 확인 값으로 닫지 않는다",
     r"The behavior cells (\2, \3) of \1 in the driver map are empty, so a confirmed value does not close it"),
    (r"성격은 사람이 정한다", "A person decides the behavior"),
    (r"사람이 정한 성격을 동인 지도\(" + MG + r"\) " + MG + r" 노드 성격 칸\(" + MG + r" · " + MG + r"\)에 적고 다시 돌린다",
     r"Write the behavior a person decided in the behavior cells (\3, \4) of node \2 in the driver map (\1) and run again"),
    (r"사람이 확정했으면 " + MG + r" (\{.*?\}) 을 적는다\(줄이 닫힌다\)", r"When a person confirmed it, write \1 \2 (the line closes)"),
    (MG + r" 은 " + MG + r" 또는 " + MG + r" 이다", r"\1 is \2 or \3"),
    (MG + r" 이면 사람 답 원문을 " + MG + r" 의 " + MG + r" 에 (\{.*?\}) 로 함께 적고, " + MG + r" 이면 그 노드를 실은 " + MG + r" (\{.*?\}) 가 확정 시각 앞에 있어야 한다",
     r"With \1, also write the person's answer text in \3 of \2 as \4; with \5, a \6 entry \7 carrying the node must come before the confirmation time"),
    (r"기록이 없거나 다른 값이면 자체검사 ㊶ 이 경보를 낸다", "Without that record, or with another value, self-check ㊶ raises a warning"),
    (r"도구가 " + MG + r" 을 단 노드\(사전과 갈림 · 분리 필요 · 근거 추정\)는 " + MG + r" 으로만 확정한다",
     r"A node the tool marked \1 (differs from the dictionary, needs a split, estimated basis) is confirmed only with \2"),

    # ── delivery gate (납품관문)
    (r"^납품 관문: 미통과 \(조건 (\d+) 가운데 미통과 (\d+)\)", r"Delivery gate: NOT PASSED (\2 of \1 conditions not passed)"),
    (r"^납품 관문: 통과 \(조건 (\d+)\)", r"Delivery gate: PASSED (\1 conditions)"),
    (r"^납품 관문: 통과", "Delivery gate: PASSED"),
    (r"^(\s*)가정 " + MG + r" \(해시 (\S+)\) · 본 판 (.+?) · (\S+)$", r"\1assumptions \2 (hash \3) · checked: \4 · \5"),
    (r"\[미통과\]", "[NOT PASSED]"),
    (r"\[통과\]", "[PASSED]"),
    (r" · 본 판 영문 변환 본판 · ", " · checked: English export · "),
    (r"영문 변환 본판(?= ·)", "English export"),
    (r"영문 변환 본판 ", "English export: "),
    (r"자체검사 오류 0 · 검토 의견 없는 경보 0", "self-check errors 0 and warnings without a review comment 0"),
    (r"승격 없는 critical 모순 0  \(승격 없는 critical (\d+)건\)", r"critical contradictions without promotion 0  (critical without promotion: \1)"),
    (r"승격 없는 critical 모순 0", "critical contradictions without promotion 0"),
    (r"넘긴 몫 미결 0", "hand-off ledger open items 0"),
    (r"사이 자본거래 파일이 지금 날짜 둘\(재무기준일 · 평가기준일\)의 판", "the between-dates file matches the current two dates (financial data date, valuation date)"),
    (r"\(" + MG + r" 날짜 둘 = 가정\)", r"(\1 dates = assumptions)"),
    (r"워크북 마감\(판정 " + MG + r" · 마감본 = 마감 기록\)", r"workbook closed (verdict \1, closed file = close record)"),
    (r"\(판정 마감 · 마감본 " + MG + r"\)", r"(verdict closed, closed file \1)"),
    (r"마감본의 영문 변환 점검\(남은 한글 · 표와 다른 번역 · 이름 · 속성 한글 · 끊긴 링크 0 · 재계산 값 같음\)",
     "English export check of the closed workbook (Korean left, translations off the table, Korean in names or properties, broken links 0; recalculated values equal)"),
    (r"통과 · 남은 한글 (\d+)칸 · 표와 다른 번역 (\d+)칸 · 이름 · 속성 한글 (\d+) · 끊긴 링크 (\d+) · 재계산 대조 같음",
     r"passed · Korean left \1 cells · translations off the table \2 cells · Korean in names or properties \3 · broken links \4 · recalculation match equal"),
    (r"남은 한글 (\d+)칸 · 표와 다른 번역 (\d+)칸 · 이름 · 속성 한글 (\d+) · 끊긴 링크 (\d+) · 재계산 대조 같음",
     r"Korean left \1 cells · translations off the table \2 cells · Korean in names or properties \3 · broken links \4 · recalculation match equal"),
    (r"워크북이 지금 가정으로 지어졌다\(가정 해시 · 엔진 값\)", "workbook built from the current assumptions (assumptions hash, engine values)"),
    (r"\(가정 해시 (\S+)\)", r"(assumptions hash \1)"),
    (r"엔진 대조 어긋남 0\(지금 마감본\)", "engine cross-check mismatches 0 (current closed file)"),
    (r"\(어긋난 자리 (\d+)곳\)", r"(\1 mismatched cells)"),
    (r"요약 글 관문\(불통 0 · 디스크의 글 = 지금 지은 글\)", "summary text gate (failures 0, text on disk = text built now)"),
    (r"\(불통 (\d+) · 경보 (\d+) · 빠짐 (\d+)\)", r"(failures \1 · warnings \2 · missing \3)"),
    (r"붓기 보고\(빠짐 · 남음 0 · 요약 글이 지금 가정 · 그 언어의 것 · 실린 글 = 디스크의 글\)",
     "fill report (missing and left over 0, summary text from the current assumptions and language, text in the workbook = text on disk)"),
    (r"\(보고 (\d+)줄\)", r"(report \1 lines)"),
    (r"^판정: 미통과\. 이 관문은 막기만 한다\. 값은 고치지 않는다", "Verdict: NOT PASSED. This gate only blocks. It does not change values"),
    (r"^판정: 통과\. 이 관문은 막기만 한다\. 값은 고치지 않는다", "Verdict: PASSED. This gate only blocks. It does not change values"),
    (r"(?<=^    )까닭: ", "Why: "),
    (r"^(\s*)까닭:(\s+)", r"\1Why:\2"),
    (r"^(\s*)고칠 자리: ", r"\1Fix: "),
    (r"자체검사 오류 (\d+)건 · 검토 의견 없는 경보 (\d+)건\(자체검사 실행\)", r"self-check errors \1 · warnings without a review comment \2 (self-check run)"),
    (r"오류는 가정을 고치고 경보는 가정의 " + MG + r"에 답을 적는다", r"fix the assumptions for errors and answer warnings in \1 of the assumptions file"),
    (r"(?<=\. )목록: ", "List: "),
    (r"넘긴 몫 미결 (\d+)건\(자체검사 조건과 겹치는 (\d+)건 빼고\. 장부 " + MG + r" 요약은 미결 (\d+)건",
     r"hand-off ledger open \1 (not counting \2 that overlap the self-check condition; ledger \3 summary: open \4"),
    (r" · 까닭경보 (\d+)줄\(확인 값과 까닭 글이 엇갈림\. 막지 않음: ", r" · reason warnings \1 lines (confirmed value and reason text disagree; not blocking: "),
    (r"원인을 고치거나 까닭을 적어 닫는다: ", "fix the cause, or close it with a reason: "),
    (r"\(닫기는 " + MG + r" <키> \"<사유>\"\. 분류 · 스위치 · 가정 키 숫자 · 원가 줄 대응 줄은 " + MG + r" <지금 값> 을 함께 적고, 음수는 " + MG + r"(\S*) 꼴로 붙여 적는다\)",
     r'(close with \1 <key> "<reason>". For a classification, switch, assumption key number or cost line mapping line add \2 <current value>; write a negative number joined, as \3\4)'),
    (r"마감 판정이 " + MG + r": 미완 (\d+)건\(", r"the close verdict is \1: \2 items unfinished ("),
    (r"미완 항목\(입력 빈칸 · 검토 의견\)을 가정에서 채운 뒤 ", "fill the unfinished items (blank inputs, review comments) in the assumptions file, then run "),

    # ── IR (IR묶음 점검)
    (r"^경보 \u2014 (이번|직전) 분기 콜이 있었는데 전사를 읽지 않았다\(해당없음 · 콜 있음: ",
     lambda m: "Warning: the %s quarter had an earnings call but the transcript was not read (no-call record, call held: " % ("current" if m.group(1) == "이번" else "previous")),
    (r"(이번|직전) 분기 콜이 있었는데 전사를 읽지 않았다\(해당없음 · 콜 있음: ",
     lambda m: "the %s quarter had an earnings call but the transcript was not read (no-call record, call held: " % ("current" if m.group(1) == "이번" else "previous")),
    (r"\)\. " + MG + r" 이 아니다", r"). It is not \1"),
    (r"가정 · Letter 에 콜 전사를 읽지 않았다고 적는다\(transcript not read\)\.?", "The assumptions and the Letter state that the call transcript was not read (transcript not read)."),

    # ── hand-off ledger notices (stderr) and line bodies
    (r"^경보: 가정 파일 곁 _raw\(" + MG + r"\)에 남은 가정 지문이 지금 가정과 다릅니다\(" + MG + r" 에 적힌 가정 지문 (\w+) 대 지금 가정 파일 지문 (\w+)\)\. ",
     r"Warning: the assumptions fingerprint left in _raw next to the assumptions file (\1) differs from the current assumptions (fingerprint \3 written in \2, current assumptions file \4). "),
    (r"가정을 고친 뒤 닫힘검사를 다시 돌리지 않았으면 줄 수와 먼저 볼 것 차례가 고치기 전 가정 기준입니다\. ",
     "If `닫힘검사.py` was not run again after the assumptions changed, the line count and the look-first order still follow the earlier assumptions. "),
    (r"가정을 고쳤으면 닫힘검사를 다시 돌린 뒤 부르고, 다른 가정을 넣었으면 회차 폴더의 가정 파일로 다시 부릅니다",
     "After changing the assumptions, run `닫힘검사.py` again before calling this; if you passed another assumptions file, call it again with the run folder's assumptions file"),
    (r"^경보: 가정 파일\(" + MG + r"\) 곁에 _raw 폴더가 없어 회차 폴더를 잡지 못했습니다\. 자체검사 몫 줄이 빠지거나 먼저 볼 것 차례가 바뀔 수 있습니다",
     r"Warning: no _raw folder next to the assumptions file (\1), so the run folder was not found. Self-check lines can be missing and the look-first order can change"),
    (r"^가정을 못 읽었습니다: ", "Could not read the assumptions file: "),
    (r"이 줄은 가정 값을 묻습니다\(지금 가정 " + MG + r" ([^)]*)\)", r"this line asks for an assumption value (now \1 = \2)"),
    (r"지금 값을 그대로 둘 때는 " + MG + r" 으로 닫는다", r"To keep the current value, close the line with \1"),
    (r"바꾸려면 가정 칸을 고치고 다시 돌린다", "To change it, edit the assumptions cell and run again"),
    (r"결정을 바꾸려면 가정 " + MG + r" · " + MG + r" 를 고치고 다시 돌린다", r"To change the decision, edit \1 and \2 in the assumptions file and run again"),
    (r"사람 답 대신 기본값을 두었다: ", "a default stands in for a person's answer: "),
    (r"미국\. companyfacts 에 이 줄의 표준 태그가 없다\(10-K 주석에서 사람이 옮긴다\)",
     "US filer. companyfacts has no standard tag for this line (a person copies it from the 10-K notes)"),
    (r"companyfacts 에서 이 줄의 태그를 찾지 못했다\(10-K 주석에서 사람이 옮긴다\)",
     "no tag for this line was found in companyfacts (a person copies it from the 10-K notes)"),
    (r"companyfacts 에 자산 종류별 취득원가 태그가 없다\. 10-K 주석 Property, Plant and Equipment 표에서 사람이 옮긴다",
     "companyfacts has no cost tag by asset class. A person copies it from the Property, Plant and Equipment table in the 10-K notes"),
    (r"companyfacts 에 (\w+) 없음", r"\1 is not in companyfacts"),
    (r"companyfacts 에 기능별 (판매및마케팅|일반관리) 태그\(([^)]*)\)가 없다\. 10-K 손익계산서에서 사람이 옮긴다",
     lambda m: "companyfacts has no functional %s tag (%s). A person copies it from the 10-K income statement"
     % ({"판매및마케팅": "sales and marketing", "일반관리": "general and administrative"}[m.group(1)], m.group(2))),
    (r"사업지표\(유형 판정 보류\): 유형을 정하지 못해 해당 여부를 가르지 않은 지표: (.*?)\. 본선이 유형을 정한 뒤 가른다",
     lambda m: "business metrics (company type pending): metrics not sorted because the type is not decided: %s. The main session sorts them after deciding the type"
     % m.group(1).replace("매장수", "stores").replace("면적", "floor area").replace("사용자수", "users").replace("가입자수", "subscribers")
     .replace("좌석수", "seats").replace("객실수", "rooms").replace("테이크레이트", "take rate").replace("거래액", "gross merchandise value").replace("주문건수", "orders")),
    (r"(\d{4}) 편입 크기 모름: (\d{4}) 편입: 피취득 회사 매출\(사업결합 주석 기여매출 · MD&A 인수 몫\)은 찾지 못함",
     r"\1 acquisition size unknown: \2 acquisition: the acquired company's revenue (business combination note contribution, MD&A acquisition share) was not found"),
    (r"그 해 찾은 사업결합 태그: (\w+) ([\d,.]+)백만달러", r"business combination tag found that year: \1 USD \2 million"),
    (r"그 해 매출은 전년의 ([\d.]+)배", r"revenue that year was \1 times the year before"),
    (r"(?<=[·:] )편입 (\d{4})", r"acquisition \1"),
    (r"(?<=group )편입 (\d{4})", r"acquisition \1"),
    (r"출처 딱지 없음 (\d+)행", r"no source tag on \1 rows"),
    (r"근거 S칸 맨 앞에 (.+?) 중 하나를 답니다", r"Start the basis cell S with one of \1"),
    (r"근거강도가 " + MG + r"뿐이다\(판단 칸이면 멈춤 문항 후보, 거친 민감도 상위 3 ∩ ±5%\)",
     r"the basis strength is only \1 (a judgment cell is a stop question candidate when it is in the rough sensitivity top 3 and moves value by 5% or more)"),
    (r"원가 줄 노드의 성격 판정이 사람 확정 전이다", "the behavior of the cost line nodes is not confirmed by a person yet"),
    (r"도구\(E\)의 판정은 초안이다", "The tool (E) gives a draft"),
    (r"멈춤 통지의 성격 확인 목록을 사람이 보고 지도 노드에 " + MG + r" (\{.*?\}) 을 적는다",
     r"A person reads the behavior list in the stop notice and writes \1 \2 on the map node"),
    (r"(?<=: )(비관|기준|낙관)\. ", lambda m: {"비관": "bear. ", "기준": "base. ", "낙관": "bull. "}[m.group(1)]),
    (r"사이클 회사인데 종착 마진\(([\d.]+%)\)이 마지막 예측 해\(([\d.]+%)\)와 같고, 그 해가 창 안의 정점 부근입니다\(창 최고 ([\d.]+%)\)",
     r"a cyclical company whose terminal margin (\1) equals the last forecast year (\2), and that year is near the peak of the window (window high \3)"),
    (r"정점 부근 마진의 영구화는 순환주기 기업 평가에서 피하는 자리입니다", "Valuing a cyclical company avoids making a near-peak margin perpetual"),
    (r"세 시나리오 · 전 열이 (\S+) 한 값이고 사이클 회사\(A3 국면, 매출 · 영업이익률이 두 번 넘게 방향을 바꿨다\)인데 세 시나리오 · 전 열이 한 값",
     r"all three scenarios and all columns hold one value (\1) in a cyclical company (A3 phases: revenue and operating margin changed direction more than twice)"),
    (r" · 정점 국면의 값과 같다", ", equal to the peak phase value"),
    (r"비관 · 골 경로는 저점 국면 쪽, 낙관은 정점 쪽 범위에서 시나리오 · 연도별로 고른다", "Choose by scenario and year: bear and trough paths from the trough phase range, bull from the peak side"),
    (r"(?<=[ (])(매출채권|재고자산|매입채무)\((\d+)\)", lambda m: "%s (%s)" % ({"매출채권": "receivables", "재고자산": "inventory", "매입채무": "payables"}[m.group(1)], m.group(2))),
    (r"기타 순운전자본\(선수금 · 계약부채 · 미지급 비용 포함\)\((\d+)\)", r"other net working capital (incl. advances, contract liabilities, accrued expenses) (\1)"),
    (r"뜻: 이 줄만 실적에서 움직여 본 적 없는 폭으로 꺾인다", "Meaning: this line alone turns by more than it ever moved in the actuals"),
    (r"(?<=[.)] )뜻: ", "Meaning: "),
    (r"정당한 예외: ", "Valid exceptions: "),
    (r"가정 파일이 이 신호보다 새것이다\(가정이 바뀐 뒤 다시 돌리지 않았다\)", "the assumptions file is newer than this signal (not run again after the assumptions changed)"),
    (r"(" + M + r") 을 다시 돌린다", r"run \1 again"),
    (r"닫힘검사 결과가 지금 가정과 다름\(닫힘검사 뒤 가정이 바뀜\. 옛 신호 (\d+)개는 싣지 않았다\)",
     r"the `닫힘검사.py` result does not match the current assumptions (the assumptions changed after it; \1 old signals left out)"),
    (r"다시 돌릴 것: ", "run again: "),
    (r"\(검토 의견 (R-\d+) 은 이 경보를 닫지 않았다\. ", r"(review comment \1 did not close this warning. "),
    (r"마지막 예측 해의 재투자가 영구와 갈립니다", "reinvestment in the last forecast year differs from the terminal"),
    (r"마지막 해 재투자가 영구보다 가볍다", "Last-year reinvestment is lighter than the terminal"),
    (r"마지막 해 재투자가 영구보다 무겁다", "Last-year reinvestment is heavier than the terminal"),
    (r"어느 쪽을 고칠지 판단대장에 " + MG + r" 줄로 적습니다", r"Record which side to fix in the judgment log as a \1 line"),
    (r"영구 RONIC 과 예측기간의 투하자본 정의가 갈립니다", "terminal RONIC and the forecast use different invested capital definitions"),
    (r"인건비를 따로 세우지 않았습니다\(" + MG + r" = 미분리\)", r"payroll is not built separately (\1 = 미분리)"),
    (r"(?<= )에서 15번 (R-\d+)\((\w+)\) 가 판정", r"; sheet 15 \1 (\2) checks it"),
    (r"선언한 이야기와 실제로 민 칸이 다릅니다", "the declared story and the cells actually moved differ"),
    (r"이야기가 안 미는 칸을 밀었으면 그 칸은 기준으로 되돌리십시오", "If a cell the story does not move was moved, set it back to the base case"),
    (r"희석이 연 3% 를 넘습니다", "dilution exceeds 3% a year"),
    (r"이 규모면 시나리오 축 하나만큼 값을 가릅니다", "At this size it splits value as much as a scenario axis"),
    (r"매출 조사 산출\(" + MG + r"\)이 없거나 읽히지 않는다", r"the revenue research output (\1) is missing or unreadable"),
    (r"회사 밖 자료\(리포트 · 콜 · 업계 자료\)를 보지 않고 세운 가정이다", "the assumptions were set without outside material (reports, calls, industry data)"),
    (r"합류 판정 파일이 확정되지 않았습니다\(" + MG + r" · 상태 " + MG + r" · 구분 (\d+)줄\)", r"the merge decision file is not confirmed (\1 · status \2 · \3 segment lines)"),
    (r"판정의 방법과 구조의 선언을 대 보지 못했습니다", "The decided method could not be compared with the declared structure"),
    (r"매출 해상도 미달\. 공시가 (\d+)갈래까지 나눠 주는데 모델은 (\d+)갈래를 씁니다\(스캐폴드 상한 (\d+)에는 여유가 있습니다\): 합칠 이유가 있으면 적고, 없으면 쪼개십시오",
     r"revenue resolution too low. Filings split revenue into \1 parts but the model uses \2 (the scaffold allows \3): write the reason for merging, or split"),
    (r"영구 OPM ([\d.]+%) 가 Normalization 띠\((\d+) · (\d+), ([\d.]+%) ~ ([\d.]+%)\) 밖입니다\(R-106 과 같은 자\)\. 띠 근거와 함께 보십시오",
     r"terminal operating margin \1 is outside the normalization band (\2, \3: \4 to \5; the same measure as R-106). Review it with the band basis"),
    (r"상각률 판인데 신규 투자가 기초 유형자산의 30% 를 넘는 열이 있습니다", "rate-based depreciation, but a column has new investment above 30% of opening fixed assets"),
    (r"상각률을 내리면 내용연수가 길어진다", "A lower depreciation rate means a longer useful life"),

    # ── self-check list lines seen most
    (r"검토 의견\((R-\d+)\)으로 닫음 \u2014 ", r"closed by review comment (\1): "),
    (r"\(참고\) \[변수카드\] 근거 없는 축 \u2014 ", "(note) [variable card] axis without a basis: "),
    (r"조정 없음 \u2014 (\d+)번 (\d+)행 " + MG + r"이\(가\) 세 시나리오 전부 0입니다 \u2014 " + MG + r"이라는 기본값으로 보고 근거를 요구하지 않습니다",
     r"no adjustment: sheet \1 row \2 \3 is 0 in all three scenarios; read as the default \4, so no basis is required"),
    (r"비움이 곧 가정 \u2014 (\d+)번 (\d+)행 " + MG + r"이\(가\) 비어 있습니다: ", r"blank is the assumption: sheet \1 row \2 \3 is blank: "),
    (r"동일값 \u2014 (\d+)번 (\d+)행 : ", r"same value: sheet \1 row \2: "),
    (r"세 시나리오가 (\d+)개 열에서 전부 같습니다 \u2014 축으로 고른 가정이면 축이 죽은 것입니다",
     r"the three scenarios are equal in all \1 columns; if this is a chosen axis, the axis is dead"),
    (r"세 시나리오가 (\d+)개 열에서 전부 같습니다 \(방향 미선언\)", r"the three scenarios are equal in all \1 columns (direction not declared)"),
    (r"세 시나리오가 같은 머리 행 (\d+)개 \u2014 구조상 시나리오와 무관한 행도 있으므로 막지 않고 목록만 냅니다 \(무방향 선언 행 · 공통 벌로 적은 행은 뺐습니다\)",
     r"\1 head rows equal in all three scenarios; some rows do not depend on the scenario, so this only lists them (rows declared without direction and rows written as common are left out)"),
    (r"(\d+)행  \u2014 근거는 적혀 있는데 출처 딱지가 없습니다", r"\1 rows: the basis is written but has no source tag"),
    (r"시나리오별로 갈렸거나 민감도 ±5% 넘는 칸인데 근거 칸에 출처 딱지가 없다\(값 · 출처 · 날짜가 한 몸이어야 한다\)",
     "a cell that differs by scenario or moves value by more than 5% has no source tag in its basis (value, source and date belong together)"),
    (r" · 근거 등급 판단 · 참고 \u2014 엔진 기본 폭\(근거 범위 아님\)", " · basis grade judgment · note: engine default width (not a basis range)"),
    (r" · 근거 등급 딱지 없음 · 참고 \u2014 엔진 기본 폭\(근거 범위 아님\)", " · basis grade no tag · note: engine default width (not a basis range)"),
    (r"(?<=\s)범위 없음(?= )", "no range"),
    (r"(?<=\s)근거 범위 (?=\[)", "basis range "),
    (r"주당가치 \u2192 ", "value per share "),
    (r"\(참고\) \[변화점\] 변화점 후보를 받아들일지 정할 자리 \u2014 ", "(note) [change point] decide whether to accept the change point candidate: "),
    (r"거친 바퀴는 변화점만으로 과거 해를 빼지 않는다", "The rough sensitivity does not drop past years on a change point alone"),
    (r"\(참고\) \[수축\] 표본 부족 \u2014 ", "(note) [shrinkage] sample too small: "),
    (r"이 변동분은 전액 \*\*일시적 현금 유출입\*\*으로 계상되고", "this change is booked in full as a **one-time cash flow**"),
    (r"손익계산서에는 반영되지 않습니다", "and does not reach the income statement"),
    (r"운전자본의 계절성이나 구조 변화가 원인이면 그 사실을 적고,", "If working capital seasonality or a structural change causes it, write that;"),
    (r"아니면 회전기간을 실적과 연속하도록 조정하십시오", "otherwise adjust the turnover days to continue the actuals"),
    (r"실적과 추정치의 경계에서 순운전자본이 (\S+ USD) 변동합니다 \(실적 (\S+ USD) 에서 추정 (\S+ USD),?",
     r"net working capital moves \1 at the boundary of actuals and forecast (actual \2, forecast \3,"),
    (r"^(\s*)(OK|경보|오류|목록) \u2014 ", lambda m: m.group(1) + {"OK": "OK", "경보": "warning", "오류": "error", "목록": "list"}[m.group(2)] + ": "),
    (r"재료 없음 \u2014 ", "no material: "),
    (r"해당 없음 \u2014 ", "n/a: "),

    # ── source questions and checks added in integration 51
    (r"차입 누락: 이자부부채 (\S+) 가 비금융 차입 바닥 (\S+)\(표면 차입 줄 합 (\S+) − 따로 둔 차입 (\S+), 13번 (.+?) 의 명시적 제외 · 부채성차감 값\)에 (\S+) 모자란다\. ",
     r"missing debt: interest-bearing debt \1 is \6 below the non-finance debt floor \2 (sum of face debt lines \3 less debt set apart \4; explicit exclusions and liability deductions on line \5). "),
    (r"부문 축 차입이 없어 따로 둔 행을 금융 차입으로 보고 잰 바닥이다\. 금융 차입 · 금융채권을 짝으로 빼면서 비금융 차입 일부도 같이 빠진 길이다\. ",
     "With no segment axis debt, the rows set apart are read as finance debt for this floor. Taking finance debt and finance receivables out as a pair also took out part of the non-finance debt. "),
    (r"문턱 (\S+)\(" + MG + r" 차입누락몫\)", r"threshold \1 (\2 차입누락몫)"),
    (r"차입 누락\(금융 차입 · 금융채권 비대칭\)", "missing debt (finance debt and finance receivables asymmetry)"),
    (r"금융 차입 · 금융채권 비대칭", "finance debt and finance receivables asymmetry"),
    (r"\*\*할부 · 대출 · 금융채권 꼴 잔액이 있고 금융 부문 축이 없습니다\*\*\((.*?)\)\. 소비처 물음으로 올렸습니다",
     r"**installment, loan or finance receivable balances exist and there is no finance segment axis** (\1). Raised as a use question"),
    (r"기준일 열에 할부 · 대출 · 금융채권 꼴 잔액이 있습니다\((.*?)\)\. 금융 부문 축이 없어 금융 비대칭 검사가 서지 않습니다\. ",
     r"The financial data date column has installment, loan or finance receivable balances (\1). With no finance segment axis the finance asymmetry check does not run. "),
    (r"매출채권 행에 두면 운전자본 회전일에 할부 판매 금융이 섞이고, 기타자산 행의 기본 소비처\(비영업자산\)로 두면 주주가치에 더해집니다\. ",
     "In the receivables row, installment financing mixes into working capital turnover days; under the default use of the other assets row (non-operating assets) it is added to equity value. "),
    (r"값 물음입니다\(소비처\)\. 원문 주석\(할부 · 대출채권, 유동화\)으로 운전자본 · 금융 짝\(유동화 차입과 함께\) · 비영업 가운데 어느 쪽인지 정해 13번 행과 소비처, 까닭을 금액과 함께 적습니다",
     "This is a value question (use). From the filing notes (installment and loan receivables, securitization) decide between working capital, a finance pair (with the securitization debt) and non-operating, and write the sheet 13 row, the use and the reason with the amount"),
    (r"\(분류 · 소비처는 사람 몫, 판단값 " + MG + r" 금융채권꼴 · 미배분항목물음몫\)", r"(classification and use are a person's call; settings \1 금융채권꼴, 미배분항목물음몫)"),
    (r"금융채권 소비처 ", "finance receivables use "),
    (r"열마다 넓은 태그 상쇄 (\d+) ", r"wide tag offset across columns, line \1 "),
    (r"\*\*(\d+) (\S+) 은 열마다 넓이가 다른 태그로 찼고 소계 차로 설명되지 않는 남는 몫이 있습니다\*\*\((.*?)\)\. 원천 물음으로 올렸습니다",
     r"**line \1 \2 is filled with tags of different width in each column, and a remainder is left that the subtotal difference does not explain** (\3). Raised as a source question"),
    (r"소계 차가 작은 것은 다른 행의 두 번 셈이 이 빠짐을 가렸을 수 있습니다\(소계 대조만으로는 보이지 않는 상쇄\)\. 값 물음입니다\. ",
     "A small subtotal difference can hide this gap behind a double count in another row (an offset the subtotal check alone does not show). This is a value question. "),
    (r"열마다 그 날 재무상태표 표면 줄로 이 행과 같은 구획 행을 다시 세어 빠진 줄은 넣고 두 번 센 줄은 빼고, 고친 값과 출처를 근거에 적거나 지금 값이 맞는 까닭을 금액과 함께 사유로 적습니다",
     "For each column, rebuild this row and the rows of the same block from that date's balance sheet face lines: add what is missing, take out double counts, and write the corrected value and source in the evidence, or give the reason the current value is right, with the amount"),
    (r"\(값은 고치지 않았습니다, 판단값 " + MG + r" (\w+)\)", r"(values not changed; setting \1 \2)"),
    (r"지금 값이 맞으면 그 까닭을 사유로 적습니다\. ", "If the current value is right, write that as the reason. "),
    (r"행 값과 근거를 옮기는 것만으로는 닫히지 않습니다", "Moving the row value and its evidence alone does not close it"),
    (r"사이 자본거래 파일이 지금 날짜 둘\(재무기준일 · 평가기준일\)의 판이고 미국 판은 지금 키트 판\(F앞값 · 사이문서\)",
     "the between-dates file matches the current two dates (financial data date, valuation date) and, for the US, the current kit version (F앞값, 사이문서)"),

    # ── engine (`dcf엔진`) assumption errors a new user meets first, and chain rows
    (r"(?:^|(?<=error: )|(?<=오류 \u2014 ))(\s*- )?" + MG + MG + r"\.실적 = 공시 인데 " + MG + r"\(원가 줄 (\d+) 의 실적\)이 비었습니다\. 실적 열이 0 으로 읽힙니다\. "
     r"공시 실적을 " + MG + r" 에 붓거나, 공시가 없으면 실적 = 잔여 로 바꿉니다",
     lambda m: "%s`%s%s.실적 = 공시` (filed), but %s (actuals of cost line %s) is empty. The actual columns read as 0. Copy the "
     "filed actuals to %s, or, with no filing, set `실적 = 잔여` (residual)" % (m.group(1) or "", m.group(2), m.group(3), m.group(4), m.group(5), m.group(6))),
    (r"(?:^|(?<=error: )|(?<=오류 \u2014 ))(\s*- )?" + MG + r"\(원가 줄 (\d+) 의 기준 금액\)이 비었습니다 \u2014 산식 (\S+) 이 읽습니다",
     lambda m: "%s%s (base amount of cost line %s) is empty; formula %s reads it" % (
         m.group(1) or "", m.group(2), m.group(3), {"물가연동": "`물가연동` (inflation-linked)", "설비계수": "`설비계수` (capacity factor)",
                                                    "물량단위원가": "`물량단위원가` (unit cost per volume)"}.get(m.group(4), "`%s`" % m.group(4)))),
    (r"(?:^|(?<=error: )|(?<=오류 \u2014 ))(\s*- )?" + MG + r" = 부도스프레드차감 인데 " + MG + r" 이 없습니다",
     r"\1\2 = `부도스프레드차감` (default spread deducted), but \3 is missing"),
    (r"(?:^|(?<=error: )|(?<=오류 \u2014 ))(\s*- )?" + MG + r" = (\S+) 인데 " + MG + r" 이 없습니다$", r"\1\2 = `\3`, but \4 is missing"),
    (r"^(\s*- )?인건비 배분율\(" + MG + r" · (\d+) · (\d+)\)의 합이 100% 가 아닙니다 \u2014 ",
     r"\1labor cost allocation rates (\2, \3, \4) do not add up to 100%: "),
    (r"(?:^|(?<=error: )|(?<=오류 \u2014 ))(\s*- )?" + MG + r" = 인원 \u2014 " + MG + r" \(1인당 평균급여 기준 수준\)이 없습니다",
     r"\1\2 = `인원` (headcount), but \3 (base level of average pay per person) is missing"),
    (r"^엔진을 돌리지 못했다 \u2014 가정 JSON 오류 (\d+)건$", r"The engine could not run: \1 errors in the assumptions JSON"),
    (r"^(\s*)(%s)(\s+)(해당없음|건너뜀|보호|돈다) \u2014 " % _d(STAGE),
     lambda m: "%s`%s` (%s)%s%s: " % (m.group(1), m.group(2), STAGE[m.group(2)], m.group(3), STATUS[m.group(4)])),
    (r"(?<=would run: )\(내부\)", "(internal)"), (r"(?<=would run: )(.*) \[엑셀 잠금\]$", r"\1 [Excel lock]"),
    (r"같은 입력\((\w+) · ([\dT:\-]+)\)", r"same inputs (\1 · \2)"),
    (r" · 둘째 돌기$", " · second pass"),
    (r"대조한 워크북: ", "workbook cross-checked: "),
    (r" · 파일 해시 ", " · file hash "),
    (r"English export: 재계산본, ", "English export: recalculated copy, "),
    (r"\(수식 칸 (\d+) · 값이 빈 칸 (\d+) · 오류 칸 (\d+)\)", r"(formula cells \1 · cells without a value \2 · error cells \3)"),
    (r"지난 덤프 (\d+) 파일을 " + MG + r" 로 옮김", r"moved the last dump (\1 files) to \2"),
    (r"판정: 미통과\. 이 관문은 막기만 한다\. 값은 고치지 않는다", "verdict: not passed. This gate only blocks; it changes no value"),
    (r"판정: 통과\. 이 관문은 막기만 한다\. 값은 고치지 않는다", "verdict: passed. This gate only blocks; it changes no value"),
    (r"(?<=rc=\d)(\s+[\d.]+s\s+)미결 (\d+) · 먼저 볼 것 (\d+)번 ", r"\1open \2 · first to review: no. \3 "),
    (r"※ 콜 전사는 도구가 받지 않는다 \u2014 본선이 브라우저로 이번 · 직전 분기 전사 전문을 열어 글로 저장하고 " + MG +
     r" 로 넣는다\(요약 · 기사 · 검색 요약은 전문이 아니다\)\. 콜이 없으면 " + MG,
     r"※ No tool downloads the call transcript: the main session opens the full transcripts of this and the previous quarter "
     r"in a browser, saves them as text and adds them with \1 (summaries, articles and search snippets are not the full text). "
     r"Without a call, \2"),
    (r"확인 불가 프로젝트 \u2014 공시 투자계획 표 · 투자 결정 · 발화가 없다 \u2014 F 갈래 CP1 손\(증권신고서 · IR\) · CP2",
     "unverifiable projects: no disclosed investment plan table, investment decision or management statement; "
     "branch F CP1 by hand (registration statement, IR) · CP2"),

    # ── self-check ㉑ working capital and ㉔ cost stack prose
    (r"^  \*\*(비관|기준|낙관) \u2014 실적과 추정치의 경계에서 순운전자본이 (.+?) 변동합니다\*\* \(실적 (.+?) \u2192 추정 (.+?),",
     lambda m: "  **%s: net working capital moves %s at the boundary between actuals and forecast** (actual %s to forecast %s,"
     % (SCEN[m.group(1)], m.group(2), m.group(3), m.group(4))),
    (r"^    첫 추정 열 연환산 매출의 ([\d.\-]+)%(?:, 열 길이 ([\d.]+)년이라 문턱 ([\d.]+)%\. 기준일이 반기 · 분기 말이면 그 잔액과 연말 잔액의 계절 차가 이 낙차에 들었는지 본다)?\)\. ",
     lambda m: "    %s%% of the annualized revenue of the first forecast column%s). " % (m.group(1), "" if not m.group(2) else (
         ", column length %s years, so the threshold is %s%%. If F is a half-year or quarter end, check whether the seasonal "
         "gap between that balance and the year-end balance is in this step" % (m.group(2), m.group(3))))),
    (r"^    기타 순운전자본\(9번 13\) (.+?) 에서 (.+?) 로 (.+?)\(연환산 매출의 ([\d.\-]+)%\)가 따로 문턱을 넘습니다$",
     r"    Other net working capital (sheet 9 row 13) goes from \1 to \2, a change of \3 (\4% of annualized revenue), and crosses the threshold on its own"),
    (r"^  \*\*회전일수가 빈 항목 (\d+)개\*\* \u2014 실적에는 잔액이 있는데 예측에서 0 이 됩니다$",
     r"  **\1 items with blank turnover days**: the actuals have a balance but the forecast becomes 0"),
    (r"^      · (재고자산|매입채무|매출채권|기타 운전자본\(미지급·계약부채 등\)) \u2014 실적 (.+?) 인데 (\d+)행이 비어 예측에서 0 이 됩니다$",
     lambda m: "      · %s: actual %s, but row %s is blank, so the forecast is 0" % (
         {"재고자산": "inventories", "매입채무": "trade payables", "매출채권": "trade receivables",
          "기타 운전자본(미지급·계약부채 등)": "other working capital (accrued, contract liabilities and so on)"}[m.group(1)], m.group(2), m.group(3))),
    (r"^  (비관|기준|낙관) 경계 낙차 (.+?) \(첫 추정 열 연환산 매출의 ([\d.\-]+)%\. 문턱 ([\d.]+)%(?: = 판단값 경계낙차몫 x 열 길이 ([\d.]+)년)?\)$",
     lambda m: "  %s boundary step %s (%s%% of the annualized revenue of the first forecast column; threshold %s%%%s)" % (
         SCEN[m.group(1)], m.group(2), m.group(3), m.group(4), "" if not m.group(5) else " = setting `경계낙차몫` x column length %s years" % m.group(5))),
    (r"^  미지급 항목 \u2014 첫 예측 열 증감\(2번 111\) (.+?) · 잔액\(9번 293\) (.+?) \u2192 (.+?)$",
     r"  accrued items: change in the first forecast column (sheet 2 row 111) \1 · balance (sheet 9 row 293) \2 to \3"),
    (r"^  기타 = 사용 \u2014 기준일 기타 운전자본 (.+?)\((.*)\)은 9번 13 으로 선다$",
     lambda m: "  other = used: other working capital at F %s (%s) stands in sheet 9 row 13" % (m.group(1), _wc_items(m.group(2)))),
    (r"^  ⑤ 보존: 기준일 순자산 (.+?) = 계산 시트가 읽은 몫의 합\(운전자본 (.+?) · 영업자산 (.+?) · 가치 조정 (.+?) · 명시적 제외 (.+?)\)$",
     r"  ⑤ conservation: net assets at F \1 = the sum the calculation sheets read (working capital \2 · operating assets \3 · value adjustments \4 · explicit exclusions \5)"),
    (r"\s*\u2192 15번 (R-\d+)\((S15R\d+)\) 가 판정", r"  (sheet 15 \1 (\2) decides)"),
    (r"^  원가 스택\(5번 원가 줄 · (\w+)\) \u2014 ", r"  cost stack (sheet 5 cost lines · \1): "),
    (r"(?<=\)) 100\.0% · 노무비 ", " 100.0% · labor "),
    (r" · 감가상각비 (?=\S+ [A-Z]{3}$)", " · depreciation "),
    (r"^  \*\*원가가 " + MG + r"\(원가 줄 (\d+) \u2014 (\S+)\) 한 칸에 ([\d.]+)% 몰려 있습니다\(R-61\)\.\*\*$",
     lambda m: "  **Cost sits %s%% in one cell, %s (cost line %s, %s) (R-61).**" % (m.group(4), m.group(1), m.group(2), FORMULA.get(m.group(3), m.group(3)))),
    (r"^  \*\*판관비가 " + MG + r"\(원가 줄 (\d+) \u2014 (\S+)\) 한 칸에 ([\d.]+)% 몰려 있습니다\(R-61\)\.\*\*$",
     lambda m: "  **SG&A sits %s%% in one cell, %s (cost line %s, %s) (R-61).**" % (m.group(4), m.group(1), m.group(2), FORMULA.get(m.group(3), m.group(3)))),
    (r"^  \*\*인건비를 따로 세우지 않았습니다\(" + MG + r" = 미분리\)\*\* \u2014 5번 노무비\(11\)·6번 인건비\(10 · 11\)가 0 입니다\.",
     r"  **Payroll is not built separately (\1 = `미분리`)**: sheet 5 labor (11) and sheet 6 payroll (10, 11) are 0."),
    (r"^  \*\*사유가 안 적혀 있습니다\*\* \u2014 15번 (R-\d+) 의 검토 의견\(가정의 " + MG + r"\)에 적습니다$",
     r"  **No reason is written**: write it in the review comment for sheet 15 \1 (\2 in the assumptions)"),

    (r"\(" + MG + r" = 미분리\)", r"(\1 = `미분리`)"),
    (r"\*\* \u2014 5번 노무비\(11\)·6번 인건비\(10 · 11\)가 0 입니다\.", "**: sheet 5 labor (11) and sheet 6 payroll (10, 11) are 0."),
    (r"\*\*사유가 안 적혀 있습니다\*\* \u2014 15번 (R-\d+) 의 (?:검토 의견|review comment) ?\(가정의 " + MG + r"\)에 적습니다",
     r"**No reason is written**: write it in the review comment for sheet 15 \1 (\2 in the assumptions)"),
    (r"^  판관 스택\(6번 원가 줄\) \u2014 ", "  SG&A stack (sheet 6 cost lines): "),
    (r"(?<=[\w)])\((%s)\)(?= [\d.]+%%)" % _d(FORMULA), lambda m: " (%s)" % FORMULA[m.group(1)]),
    (r" · 인건비 (?=\S+ [A-Z]{3} · )", " · payroll "),
    (r"^  고정비 비중 \u2014 첫 예측 열 영업비용\(상각 뺀\) 가운데 매출 · 물량에 비례하지 않는 몫 ([\d.]+)% \(",
     r"  fixed cost share: share of first forecast column operating costs (excl. D&A) not proportional to revenue or volume \1% ("),
    (r"(?<=\)) (%s) (?=[\d.]+%%)" % _d(FORMULA), lambda m: " %s " % FORMULA[m.group(1)]),
    (r"^  영업이익 탄력성\(DOL\) \u2014 판매량 \+10% 판 ([\d.\-]+)배 · 실적 DOL 중앙값 ([\d.\-]+)배\((\d+)쌍 \u2014 단가 · 믹스가 섞인 값\)",
     r"  operating income elasticity (DOL): volume +10% case \1 times · actual DOL median \2 times (\3 pairs; unit price and mix are mixed in)"),

    (r"^(\s*)엔진을 못 돌려 운전자본을 못 읽었습니다 \u2014 가정 JSON 오류 (\d+)건$", r"\1The engine did not run, so working capital was not read: \2 errors in the assumptions JSON"),
    (r"^(\s*)엔진을 못 돌렸다 \u2014 가정 JSON 오류 (\d+)건$", r"\1The engine did not run: \2 errors in the assumptions JSON"),
    (r"^(\s*)안정 성장 점검을 못 했다 \u2014 가정 JSON 오류 (\d+)건$", r"\1Stable growth check not run: \2 errors in the assumptions JSON"),
    (r"^    첫 추정 열 연환산 매출이 실적 열 연환산의 ([\d.]+)배다 \u2014 실적 자의 회전일수를 첫 열에 그대로 두면 잔액이 매출 변화만큼 뛴다\. "
     r"첫 열은 기준일 잔액과 잇는 일수\(매출채권이면 기준일 잔액 ÷ 첫 열 연환산 매출 × 365 = ([\d.]+)일 \u2014 최근 분기 연환산으로 잰 값이 대개 그 근처다\)로 두고 "
     r"국면 · 중앙값 규칙은 다음 열부터 건다\(" + MG + r"\)$",
     r"    The annualized revenue of the first forecast column is \1 times that of the actual column: turnover days measured on "
     r"actuals, kept in the first column, make the balance jump with revenue. Set the first column to the days that join the "
     r"balance at F (for receivables: balance at F ÷ annualized first-column revenue x 365 = \2 days; a value measured on the "
     r"latest annualized quarter is usually close) and apply the phase or median rule from the next column (\3)"),

    # ── delivery gate reasons and fixes (납품관문), commands kept copyable
    (r"^(\s*Why:\s+)(%s) ([^:]*[가-힣][^:]*?)(?=: )" % _CHECK_SYMS,
     lambda m: "%s%s %s" % (m.group(1), m.group(2), CHECK[m.group(2)])),
    (r"(?<=: )가정 JSON 오류 \u2014 ", "assumptions JSON error: "),
    (r"^(\s*Why: )확인 못 함: (?:모순|contradiction) 장부\(" + MG + r"\)를 못 찾았다$", r"\1not checked: contradiction ledger \2 not found"),
    (r"^(\s*Fix: )장부를 짓는다: ", r"\1build the ledger: "),
    (r"^(\s*Why: )넘긴 몫 미결 (\d+)건\(자체검사 조건과 겹치는 자체검사 몫은 빼고 셈\): ",
     r"\1hand-off ledger open \2 (not counting self-check items that overlap the self-check condition): "),
    (r"\)이고 미국 판은 지금 키트 판\(F앞값 · 사이문서\)", ") and the US file is the current kit version (values before F, between-dates documents)"),
    (r"^(\s*Why: )워크북 마감 기록을 못 찾았다\(" + MG + r"\)$", r"\1workbook close record not found (\2)"),
    (r"^(\s*Why: )워크북 마감 기록이 없어 어느 가정으로 지었는지 확인 못 함$", r"\1no workbook close record, so the assumptions it was built from cannot be checked"),
    (r"^(\s*Why: )대조 결과를 못 찾았다\(" + MG + r"\)$", r"\1cross-check result not found (\2)"),
    (r"^(\s*Fix: )어긋난 칸은 대조 결과\(" + MG + r"\)에 있다\. 고친 뒤 ", r"\1the mismatched cells are in the cross-check result (\2). After fixing, run "),
    (r"^(\s*Why: )요약 글 파일이 없다\(" + MG + r"\)$", r"\1summary text file not found (\2)"),
    (r"^(\s*Fix: )저자 글\(가정의 Narrative\)을 고치고 ", r"\1fix the author text (Narrative in the assumptions), then run "),
    (r"^(\s*Why: )붓기 보고를 못 찾았다\(" + MG + r"\)\. 붓기를 " + MG + r" 와 함께 돌린다\(회차실행의 붓기 단계가 그렇게 돈다\)$",
     r"\1fill report not found (\2). Run the fill with \3 (the chain's fill stage does)"),
    (r"(?:(?<=: )|(?<=run )|(?<=List: ))(python " + M + r"(?: [^()\n]*?)?)(?=$| \(close with)", r"`\1`"),

    # ── filing fill (공시채움) and between-dates not-filled bodies
    (r"(주식 발행 · 전환 · 행사 · 자기주식 처분 유입 현금|자기주식 취득 현금|배당 지급 현금|주식수 증가\(발행 · 전환 · 행사 · 자기주식 처분\)|주식수 감소\(자기주식 취득\)): "
     r"\(F, T\] 사건이 확인 불가라 비운다\(0 으로 메우지 않는다\)\. ?",
     lambda m: "%s: the (F, T] event is unverifiable, so the cell is left blank (not filled with 0). " % BETWEEN_LINE[m.group(1)]),
    (r"확인 불가: 주식 보상 행사 · ESPP · 자기주식 재발행 같은 주식 발행이 \(F, T\] 에도 이어졌을 수 있는데 금액 · 주식수를 공시에서 세우지 못했다\. ",
     "unverifiable: share issues such as stock compensation exercises, ESPP or treasury share reissues may have continued into (F, T], "
     "but the amount and share count could not be set from filings. "),
    (r"확인 불가: 자기주식 매입이 \(F, T\] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 못했다\. ",
     "unverifiable: share repurchases may have continued into (F, T], but the amount and share count could not be set from filings. "),
    (r"확인 불가: (자기주식취득|배당) 꼴 글이 \(F, T\] 를 가리키는데 금액 · 주식수를 세우지 못했다",
     lambda m: "unverifiable: %s wording points to (F, T], but the amount and share count could not be set" % {"자기주식취득": "repurchase", "배당": "dividend"}[m.group(1)]),
    (r"(?<=[\s(])근거: ", "basis: "),
    (r"XBRL (\w+) 분기 (유입|매입) (\d+)번\(끝 (\S+), 직전 분기 ([^)]+)\)",
     lambda m: "XBRL %s quarterly %s %s times (last %s, previous quarter %s)" % (m.group(1), {"유입": "inflows", "매입": "repurchases"}[m.group(2)], m.group(3), m.group(4), m.group(5))),
    (r"XBRL 누계 (\w+) ", r"XBRL year-to-date \1 "),
    (r"(?<=\d) ([\d,]+)주(?=[.,)\s(]|$)", r" \1 shares"),
    (r"(XBRL (?:year-to-date )?\w+ )(\d{4}-\d\d-\d\d) ~ (\d{4}-\d\d-\d\d)", r"\1\2 to \3"),
    (r"10-Q (\S+) 매입 표 F 직전 줄 ", r"10-Q \1 repurchase table, line before F "),
    (r"사람이 다음 10-Q 현금흐름표 · 자본변동표\(또는 Form 4\)로 131 · 134 를 적는다\(현금 없는 RSU 가득은 134 만, 직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다\)\. ?",
     "A person enters 131 and 134 from the next 10-Q cash flow statement and statement of equity (or Form 4) (a cashless RSU vesting goes "
     "to 134 only; the previous quarter value is an estimate for reference, not a value to enter). "),
    (r"사람이 회사 발표 · 다음 10-Q Part II Item 2 월별 매입 표로 132 · 135 를 적는다\(직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다\)\. ?",
     "A person enters 132 and 135 from the company announcement or the monthly repurchase table in Part II Item 2 of the next 10-Q (the "
     "previous quarter value is an estimate for reference, not a value to enter). "),
    (r"미지급배당 자리 " + MG + r": F 재무상태표에 미지급배당이 없다\((\S+) 가 F 에 없거나 0\)\. 133 에는 F 뒤 선언 몫의 지급 현금만 적는다",
     r"Placement of the dividends payable \1: the F balance sheet has no dividends payable (\2 absent at F or 0). Line 133 takes only the cash paid for dividends declared after F"),
    (r"미지급배당 자리 " + MG + r": F 재무상태표에 미지급배당 태그가 없으나 앞 공시 (\w+) (\S+) 에 ([\d,]+) 이 있다\(분기에는 기타 유동부채 안에 두는 회사로 보인다\)\. "
     r"F 잔액은 0 이 아니다\. 그 몫을 13번 브리지 차감 행\(42 · 52\)으로 가를지, 운전자본에 남기고 133 에 F 뒤 지급 현금\(F 앞 선언 몫 포함\)을 적을지 사람이 정한다",
     r"Placement of the dividends payable \1: the F balance sheet has no dividends payable tag, but an earlier filing has \2 \3 of \4 (the "
     r"company seems to keep it in other current liabilities in quarters). The balance at F is not 0. A person decides whether to move "
     r"that amount to a sheet 13 bridge deduction line (42, 52), or to leave it in working capital and enter on 133 the cash paid after F "
     r"(including amounts declared before F)"),
    (r"확인 불가: XBRL 에 정기 배당 이력\(분기 (\d+) 번, 끝 (\S+)\)이 있는데 \(F, T\] 배당 선언을 8-K · 정기보고서에서 찾지 못했다\(보도자료로만 낼 수 있다\)\. "
     r"사람이 회사 발표로 선언일 · 기준일 · 지급일 · 총액을 적는다\. ",
     r"unverifiable: XBRL has a regular dividend history (\1 quarters, last \2), but no (F, T] dividend declaration was found in 8-K or "
     r"periodic reports (it may be announced by press release only). A person enters the declaration date, record date, payment date "
     r"and total from the company announcement. "),
    (r"추정\(참고, 값으로 넣지 않음\): 직전 분기 주당 (\S+ [A-Z]{3})\((\w+) · (\S+) 분기\) · 표지 주식수 ",
     r"estimate (reference, not entered as a value): previous quarter per share \1 (\2 · quarter \3) · cover share count "),
    (r"후보\(참고, 값으로 넣지 않음\): ", "candidates (reference, not entered as values): "),
    (r"(?:못 채움 원천|not filled: source lines) 131~135 (\w+) \u2014 사람이 볼 자본 · 부채 사건\((?:13번|line) 131~135 에 닿지 않으면 그대로 둔다\): ",
     r"not filled: source lines 131 to 135 \1: capital and debt events for a person to review (left as is when they do not reach lines 131 to 135): "),
    (r" · 참고\(사람이 볼 사건: ", " · note (event for a person to review: "),
    (r"(\S+) 사채 공모(\(표지 증권 Notes · 통화 \$\))?\. 현금과 부채가 함께 늘어 (?:13번|line) 131~135 에 닿지 않는다\)",
     lambda m: "%s note offering%s. Cash and debt rise together, so it does not reach lines 131 to 135)" % (m.group(1), " (cover securities Notes, currency $)" if m.group(2) else "")),
    (r"8-K Item 8\.01 기타 사건\(자본 · 부채 글\)\. (?:13번|line) 131~135 에 닿지 않으면 그대로 둔다\)",
     "8-K Item 8.01 other events (capital or debt wording). Left as is when it does not reach lines 131 to 135)"),
    (r"8-K Item 5\.03 정관 · 내규 변경\(수권주식 · 주식분할 · 결산월\)\. (?:13번|line) 131~135 에 닿지 않으면 그대로 둔다\)",
     "8-K Item 5.03 amendments to articles or bylaws (authorized shares, stock split, fiscal year). Left as is when it does not reach lines 131 to 135)"),
    (r"등록 서류 S-4\. 발행은 424B 공모 서류 · 8-K 로 센다\)", "registration statement S-4. Issues are counted from 424B offering documents and 8-K)"),
    (r"A2 77 이 상각 총액\((\w+)\)인데 무형 상각을 가를 재료가 없다 \u2014 companyfacts 무형 상각 태그에 (\w+) 값이 없다\(10-K 무형자산 주석의 상각액을 사람이 78 에 옮긴다 \u2014 공시에 있으나 API 에 없음\)",
     r"A2 row 77 is total depreciation and amortization (\1) and nothing splits out amortization of intangibles: the companyfacts "
     r"amortization tags have no \2 value (a person copies the amortization from the 10-K intangible assets note to 78; it is in the filing but not in the API)"),
    (r"매출 구분이 (\d+)개 \u2014 부문 주석의 구분별 매출은 본선이 옮긴다\(한 줄이 아니다\)",
     r"\1 revenue segments: the main session copies revenue by segment from the segment note (not a single line)"),
    (r"\[공시\] ", "[Filing] "),
    (r"A2 97 유통주식수 ([\d,]+) 를 발행으로 둠 ", r"A2 97 shares outstanding \1 taken as issued "),
    (r"A2 95 발행주식총수 ([\d,]+) ", r"A2 95 shares issued \1 "),
    (r"자기주식수 0\(A2 에 발행 · 자기주식 줄이 없어 유통주식수를 발행으로 둠\)",
     "treasury shares 0 (A2 has no issued or treasury share line, so shares outstanding are taken as issued)"),
    (r"A2 96 자기주식수 ([\d,]+) 계산: 95 발행 - 97 유통\(같은 날 재무상태표 (\S+) · (\S+)\. 자기주식 주식수 태그 없음\)",
     r"A2 96 treasury shares \1 calculated: 95 issued - 97 outstanding (same-date balance sheet \2 · \3; no treasury share count tag)"),
    (r"\(재무상태표\)", " (balance sheet)"),
    (r"\((10-[KQ]) · 접수 (\S+) · (\S+) 기준\)", r"(\1 · filed \2 · as of \3)"),
    (r"^(\s*)채움 시점가정 (\d+) 시점 = ", r"\1filled: timing assumption \2 = "),
    (r"비지배지분 없음\((?:line|13번) (\d+) 줄 없음\)", r"no non-controlling interests (line \1 absent)"),
    (r"이월 판\(재무기준일 (\S+) · 평가기준일 (\S+)\)인데 " + MG + r" 이 없다 \u2014 " + MG + r" 를 먼저",
     r"roll-forward run (financial data date \1 · valuation date \2) but \3 is missing: run \4 first"),

    # ── self-check 51 signal lines seen most
    (r"^(\s*)읽은 신호 파일 \u2014 ", r"\1signal files read: "),
    (r"(" + M + r")\(경보 (\d+) · 참고 (\d+) · ([\d\- :]+)\)", r"\1(warnings \2 · notes \3 · \4)"),
    (r"근거 없는 축 \u2014 (A-\d+): ", r"axis without a basis: \1: "),
    (r"매출 구분 (\d+) 판매량 증가율(?=\(A-)", r"revenue segment \1 volume growth"),
    (r"매출 구분 (\d+) 판매단가 증가율(?=\(A-)", r"revenue segment \1 unit price growth"),
    (r"경비 (\d+) \(매출액 대비\)(?=\(A-)", r"expense \1 (ratio to revenue)"),
    (r"(?<= · )5번 노무비\(11\)·6번 인건비\(10 · 11\)가 0 입니다\.|(?<=\. )5번 노무비\(11\)·6번 인건비\(10 · 11\)가 0 입니다\.", "sheet 5 labor (11) and sheet 6 payroll (10, 11) are 0."),
    (r"근거 없는 축 \u2014 (A-\d+): (.+?)\((A-\d+)\) \u2014 시나리오별로 갈렸거나 민감도 ±5% 넘는 칸인데 근거 칸에 출처 딱지가 없다\(값 · 출처 · 날짜가 한 몸이어야 한다\)",
     r"axis without a basis: \1: \2 (\3): a cell that differs by scenario or moves value by more than 5% has no source tag in its basis (value, source and date belong together)"),
    (r"표본 부족 \u2014 (.+?): 동종 (\S+) 탄력성 사전이 없다\(C2 운영 지표 재료가 없거나 셋 미만 · 패널 산업 사전도 없다\) \u2014 기존 규칙\(E 의 성격 사전 · 기능별 앵커\)을 그대로 쓴다",
     r"sample too small: \1: no peer \2 elasticity prior (C2 operating metrics missing or fewer than three, and no panel industry prior); the existing rule (E behavior prior, functional anchor) stays"),
    (r"표본 부족 \u2014 (.+?): 동종 (\S+) 사전이 없다\((\d+)곳 \u2014 최소 (\d+)\) \u2014 기존 규칙\(실적 범위\)을 그대로 쓴다",
     r"sample too small: \1: no peer \2 prior (\3 peers, at least \4); the existing rule (actual range) stays"),
    (r"변화점 후보를 받아들일지 정할 자리 \u2014 (\d{4}): 거친 바퀴는 변화점만으로 과거 해를 빼지 않는다\. (\d{4}) 에서 과거 창을 자를지 정해 " + MG +
     r" 에 적는다\(비워 두면 자르지 않는다\)\. 자르면 매출 증가율 근거 범위가 어떻게 바뀌는지는 거친 바퀴 한 표의 비고 " + MG +
     r" 가 나란히 싣는다\. 확률 ([\d.]+) 는 재검출 비율이고 거짓 양성을 거르지 못한다",
     r"decide whether to accept the change point candidate: \1: the rough sensitivity does not drop past years on a change point "
     r"alone. Decide whether to cut the history window at \2 and write it in \3 (blank means no cut). The rough sensitivity table "
     r"note \4 shows how the revenue growth evidence range changes if cut. The probability \5 is a redetection rate and does not filter false positives"),
    (r"경로상 손잡이가 딸린행 밖 \u2014 (bear|base|bull|비관|기준|낙관) driver (A-\d+): (?:bear|base|bull|비관|기준|낙관) 의 축 (.+?) 가 지나는 엣지의 손잡이 (A-\d+)\((.+?)\) 가 시나리오별로 갈렸는데 "
     r"driver · 딸린행 선언에 없다 \u2014 축을 따라 같이 움직인 칸이면 딸린행으로 적는다\(㉕\)",
     r"knob on the path outside the dependent rows: \1 driver \2: knob \4 (\5) on an edge that the \1 axis \3 passes differs by scenario "
     r"but is not declared as driver or dependent row; if it moved with the axis, declare it as a dependent row (㉕)"),
    (r"시장 변동 \u2014 (\d+)건\(([^)]*)\): 재무 자료 기준일 종가를 못 읽었다\(" + MG + r" 가 없거나 그 날 앞 거래일이 없다\) \u2014 F 갭을 셈하지 않았다",
     r"market move: \1 (\2): the close at the financial data date was not read (\3 missing or no trading day before it); the F gap was not computed"),
    (r"재료 없음 \u2014 가정 곁 " + MG + r" 에 기저율 · 이례 신호 파일이 없다\(",
     r"no material: no base rate or anomaly signal files in \1 next to the assumptions ("),
    (r"(?<=: )재료 없음 \u2014 라인\(" + MG + r"\)도 프로젝트\(" + MG + r"\)도 없다\. 기존 규칙\(㊷ 의 글자 일치 · " + MG + r" 칸\)을 그대로 쓴다\(능력 구분이 없으면 ㊷ 는 " + MG + r"\)",
     r"no material: neither lines (\1) nor projects (\2). The existing rule (㊷ name match, \3 field) stays (without capacity segments ㊷ is \4)"),
    (r"^(\s*)… (\S+\.json) 의 참고 신호 (\d+)개 더$", r"\1… \3 more notes in \2"),
    (r"^(\s*)\(참고\) ", r"\1(note) "),

    # ── engine (`dcf엔진`) errors
    (r"^가정 JSON 오류 (\d+)건$", r"Assumptions JSON errors: \1"),
    (r"^가정 JSON 오류 \u2014 (\S+) 를 읽지 못했습니다: ", r"Assumptions JSON error: could not read \1: "),
    (r"^가정 JSON 경보 \u2014 … 그 밖 (\d+)건", r"Assumptions JSON warning: … \1 more"),
    (r"^가정 JSON 경보 \u2014 ", "Assumptions JSON warning: "),
    (r"^(\s*- )?" + MG + r" \u2014 TV 칸이 비었습니다\(([^)]*)\)\. 엔진은 영구기간 열에서 TV 칸을 곱하므로 빈칸이면 영구기간 값이 0 입니다 \u2014 정상 수준의 값을 적습니다\(0 이 뜻이면 0\)\. 넣을 곳: " + MG + r"\(영구기간 값\. 보통 마지막 예측 열 (\w+) 의 값이나 정상 수준\)\. 템플릿이 이 줄을 다른 산식으로 두어 비워 둔 경우 산식을 바꿨다면 TV 키를 더하고 미사용에서 (A-\d+) 를 뺍니다\(가정_스키마 " + MG + r"\)",
     r"\1\2: the TV cell is blank (\3). The engine multiplies by the TV cell in the terminal column, so a blank makes the terminal value 0. Enter the normal level (0 if 0 is meant) at \4 (the terminal value; usually the value of the last forecast column \5 or a normal level). If the template left this line blank under another formula and you changed the formula, add the TV key and remove \6 from 미사용 (가정_스키마 \7)"),
    (r"원천 (\d+)\(발행주식총수\) 기준일 열 (\w+) 이 비었습니다\. 주당가치의 분모\(2번 67 = 95 − 96\)가 0 으로 읽혀 주당가치를 낼 수 없어 멈춥니다\. 95 를 공시 발행주식수로 채웁니다\(97 만 적었으면 95 · 96 으로 옮깁니다\)",
     r"source line \1 (shares issued) is blank in the financial data date column \2. The value-per-share denominator (sheet 2 row 67 = 95 - 96) reads as 0, so the engine stops. Fill 95 with the filed shares issued (if you entered only 97, move it to 95 and 96)"),
    (r"^시나리오(\s+)주당가치(\s+)주주가치(\s+)영업가치(\s+)TV비중$", r"Scenario\1Per share\2Equity value\3Operating value\4TV share"),
    (r"^단조\(비관≤기준≤낙관\): OK", "Monotone (bear <= base <= bull): OK"),
    (r"^(비관|기준|낙관)(\s+-?\d)", lambda m: {"비관": "Bear", "기준": "Base", "낙관": "Bull"}[m.group(1)] + m.group(2)),
    (r"^저장: ", "saved: "),

    # ── self-check value bridge (⑳)
    (r"^(\s*)\(\+\) 비영업자산 (.+?)  ·  \(\+\) 현금성 (.+)$", r"\1(+) non-operating assets \2  ·  (+) cash and equivalents \3"),
    (r"^(\s*)\(−\) 이자부부채 (.+?)   \u2192 순부채\(이자부부채 − 현금성\) (.+?)  \(셋 다 같습니다\)$",
     r"\1(-) interest-bearing debt \2   net debt (debt - cash) \3  (same in all three)"),
    (r"\*\*" + MG + r"가 (부채|자산) 쪽으로 (.+?) 쏠려 있습니다 = 주당 ([\d.,]+) 달러 \u2014 주주가치를 (키우|줄이)는 방향입니다\.\*\*",
     lambda m: "**%s leans %s to the %s side = USD %s per share, the direction that %s equity value.**"
     % (m.group(1), m.group(3), {"부채": "liability", "자산": "asset"}[m.group(2)], m.group(4), {"키우": "raises", "줄이": "lowers"}[m.group(5)])),
    (r"^(\s*)(부채|자산) 쪽: ", lambda m: "%s%s side: " % (m.group(1), {"부채": "liability", "자산": "asset"}[m.group(2)])),
    (r"(?<=[\s·:])(\d+)행 (?=[\d.]+(?:bn|m)? USD)", r"row \1 "),
    (r"검토 의견은 지금 제외 행 · 금액의 지문을 적어야 닫힙니다\(제외가 바뀌면 다시 엽니다\) \(의견에 적을 수: 제외지문 (\w+)\)",
     r"The review comment closes this only when it quotes the fingerprint of the current excluded rows and amounts (a change in the exclusions reopens it) (can be written in the review comment: Exclusion fingerprint \1)"),
    (r"까닭: 확인 불가: ", "Why: unverifiable: "),

    # ── --help (argparse) for the tools a user runs
    (r"^\s*넘긴 몫 장부$", "Hand-off ledger"),
    (r"(\s{2,})쓰지 않고 보기만$", r"\1view only, write nothing"),
    (r"(\s{2,})그 줄을 사유와 함께 닫는다$", r"\1close that line with a reason"),
    (r"(\s{2,})분류 · 스위치 · 가정 키 숫자 · 원가 줄 대응 줄을 닫을 때 그 줄의 지금 값\(사람이 적는다\)\. 예:$",
     r"\1the line's current value when closing a classification, switch, assumption key number or cost line mapping line (a person writes it). Example:"),
    (r"(\s{2,})운전자본 · 포함 · 0\.03 · 35=운전자본,37=이자부부채\. 음수는 (\S+) 꼴$", r"\1운전자본 · 포함 · 0.03 · 35=운전자본,37=이자부부채. A negative number as \2"),
    (r"(\s{2,})12번 B열 라벨을 읽을 워크북/스캐폴드 \(선택\)$", r"\1workbook or scaffold to read sheet 12 column B labels from (optional)"),
    (r"(\s{2,})경보만 있으면 rc=0$", r"\1exit code 0 when there are only warnings"),
    (r"^납품 관문: 워크북을 내보내기 전에 납품 조건을 한곳에서 본다$", "Delivery gate: checks the delivery conditions in one place before the workbook goes out"),
    (r"(\s{2,})꼭 볼 언어\. 비우면 한국어판과, 지은 흔적이 있는 언어$", r"\1language to check. Blank: the main workbook and any language that was built"),
    (r"(\s{2,})자체검사 결과 파일\(주면 다시 돌리지 않고 그 요약 줄을 읽는다\)$", r"\1self-check result file (when given, its summary line is read instead of running again)"),
    (r"(\s{2,})한국어판 대조 결과 파일\(기본 (\S+)\)$", r"\1cross-check result file (default \2)"),
    (r"(\s{2,})한국어판 붓기 보고 파일\(기본 (\S+)\)$", r"\1fill report file (default \2)"),
    (r"(\s{2,})모순 장부\(기본 (\S+)\)$", r"\1contradiction ledger (default \2)"),
    (r"(\s{2,})산출 JSON\(기본 가정 곁 (\S+)\. 글은 같은 이름의 \.txt\)$", r"\1output JSON (default \2 next to the assumptions; text in the .txt of the same name)"),
    (r"(\s{2,})쓰지 않고 화면에만$", r"\1screen only, write nothing"),
    (r"^회차실행 \u2014 결정적 사슬을 단계 이름으로 고르거나 차례로 돈다$", "Run chain: runs the deterministic chain in order, or the stages you name"),
    (r"(\s{2,})회사 폴더\(키트가 펴진 곳 · 기본 지금 폴더\)$", r"\1company folder (where the kit was unpacked; default: current folder)"),
    (r"(\s{2,})--국가 US 와 같다$", r"\1same as --국가 US"),
    (r"(\s{2,})평가기준일 T YYYY-MM-DD \u2014 비우면 가정$", r"\1valuation date T YYYY-MM-DD (blank: from the assumptions)"),
    (r"(\s{2,})재무기준일 F YYYY-MM-DD \u2014 비우면 가정\(없으면 F = T\)$", r"\1financial data date F YYYY-MM-DD (blank: from the assumptions; F = T when absent)"),
    (r"(\s{2,})A2 실적 회계연도 열 수 \u2014 비우면 가정의 기간\.실적연도수$", r"\1number of A2 actual fiscal year columns (blank: 기간.실적연도수 in the assumptions)"),
    (r"(\s{2,})파일 이름의 회사 표기 \u2014 비우면 가정의 메타\.회사명$", r"\1company name in file names (blank: 메타.회사명 in the assumptions)"),
    (r"(\s{2,})국내 6자리 · 미국 티커\(주가 · 캐시 넣기\)$", r"\1Korean 6-digit code or US ticker (price stage and cache)"),

    # ── shared phrases (after the sentence forms above)
    (r"(?<=[ (])(%s)\(" % _d(KIND), lambda m: KIND[m.group(1)] + " ("),
    (r"(?<=Why: )(비관|기준|낙관) (주당가치|주주가치|영업가치): 마감 기록 (\S+) · 지금 엔진 (\S+)",
     lambda m: "%s %s: close record %s · current engine %s" % ({"비관": "bear", "기준": "base", "낙관": "bull"}[m.group(1)],
     {"주당가치": "value per share", "주주가치": "equity value", "영업가치": "operating value"}[m.group(2)], m.group(3), m.group(4))),
    (r"(?<=\[)기본값\] (주식 발행 · 전환 · 행사 · 자기주식 처분 유입 현금|주식수 증가\(발행 · 전환 · 행사 · 자기주식 처분\)|주식수 감소\(자기주식 취득 · 소각\)|자기주식 취득 현금|배당 지급 현금): \(F, T\] (\S+) ~ (\S+) 금액 찾지 않음",
     lambda m: "Default] %s: (F, T] %s to %s amount not searched" % ({"주식 발행 · 전환 · 행사 · 자기주식 처분 유입 현금": "cash from share issues, conversions, exercises and treasury share sales",
      "주식수 증가(발행 · 전환 · 행사 · 자기주식 처분)": "shares added (issues, conversions, exercises, treasury share sales)",
      "주식수 감소(자기주식 취득 · 소각)": "shares removed (repurchases, cancellations)", "자기주식 취득 현금": "cash for share repurchases",
      "배당 지급 현금": "dividends paid"}[m.group(1)], m.group(2), m.group(3))),
    (r"그 해 매출은 전년의 (\S+)", r"revenue that year was \1 times the year before"),
    (r"\(검토 (R-\d+) \u2014 " + MG + r" 로 닫는다\)", r"(review \1, close it with \2)"),
    (r"(?<=[\]] )무게: ", "weight: "),
    (r"(?<=[\]] )무게 없음", "no weight"),
    (r"(?<=[\]] )무게 ([\d.]+%)\(결합 최대변화 (A-\w+)\)", r"weight \1 (largest combined change \2)"),
    (r"(?<= · )무게: ", "weight: "),
    (r"(?<= · )무게 ([\d.]+%)\(결합 최대변화 (A-\w+)\)", r"weight \1 (largest combined change \2)"),
    (r"사람 몫\((%s)\)" % _d(KIND), lambda m: "person's call (%s)" % KIND[m.group(1)]),
    (r"사람 몫\(결합이 뺀 까닭 ", "person's call (reason the combined sensitivity left it out "),
    (r"(?<= · )묶음 (?=\S)", "group "),
    (r"(?<=\[)묶음 (?=\S)", "group "),
    (r"\((\d+)줄, 사유로 닫힘 (\d+)줄 더, 모두 (\d+)줄\)", r"(\1 lines, \2 more closed by reason, \3 in all)"),
    (r"\(같은 묶음 (\d+)줄 사유로 닫힘, 모두 (\d+)줄\)", r"(\1 more in the group closed by reason, \2 in all)"),
    (r"(?<=\()(\d+)줄(?=[),])", lambda m: m.group(1) + (" line" if m.group(1) == "1" else " lines")),
    (r"(?<=[\]\ue001] )(\d+)줄(?=[ ·(])", lambda m: m.group(1) + (" line" if m.group(1) == "1" else " lines")),
    (r"(?<= · )(%s)(?=: )" % _d(KIND), _map(KIND)),
    (r"(?<= · )(%s)(?= · |: )" % _d(KIND), _map(KIND)),
    (r"(?<=[\]] )(%s)(?= · )" % _d(SOURCE), _map(SOURCE)),
    (r"(?<= · )(%s)(?= · )" % _d(SOURCE), _map(SOURCE)),
    (r"(?<= · )(%s)(?= · )" % _d(KIND), _map(KIND)),
    (r"(?<=[\]] )(%s)(?= · 확인 )" % _d(KIND), _map(KIND)),
    (r"(?<=: )(%s) (\d+)(?= · |$)" % _d(KIND), lambda m: "%s %s" % (KIND[m.group(1)], m.group(2))),
    (r"(?<= · )(%s) (\d+)(?= · |$)" % _d(KIND), lambda m: "%s %s" % (KIND[m.group(1)], m.group(2))),
    (r" · 확인 (" + M + r") · 까닭 (" + M + r"): ", r" · confirmed \1 · reason \2: "),
    (r"(?:(?<=[(:·] )|(?<=\())(%s)(?=[(, ]|$)" % _d(KIND), _map(KIND)),
    (r"(?<=[ ·] )(%s)(?=\(| · )" % _d(SOURCE), _map(SOURCE)),
    (r"(?<=, )무게: ", "weight: "),
    (r"(?<=, )무게 없음", "no weight"),
    (r"성격\(변동 · 고정 · 준변동\) 판정을 사람이 확정하지 않았다", "a person has not confirmed the behavior (variable, fixed, semi-variable)"),
    (r"영어 까닭 글에 결정 말\(판단값 " + MG + r"\)이 없음", r"the English reason text has no decision word (setting \1)"),
    (r"(?<=: )숫자 (" + M + r")", r"number \1"),
    (r"(?<= · )숫자 (" + M + r")", r"number \1"),
    (r"(?<=[:·] )값 (" + M + r")\(지금 ([^)]*)\)", r"value \1 (now \2)"),
    (r"(?<=[:·] )값 (" + M + r")\(견줄 지금 값 없음\)", r"value \1 (no current value to compare)"),
    (r"출처에서 읽지 못한 수 (" + M + r")", r"number not found in the source \1"),
    (r"결정 말 (" + M + r")\(대상이 지금 값으로 읽히지 않음\)", r"decision word \1 (its object does not read as the current value)"),
    (r"자체검사 (%s) " % _CHECK_SYMS, lambda m: "self-check %s " % m.group(1)),
    (r"(?<= · )13번 (\d+)\((\d+) lines\)", r"line \1 (\2 lines)"),
    (r"\(검토 (R-\d+), " + MG + r" 로 닫는다\)", r"(review \1, close it with \2)"),
    (r"(\d+)번 (\d+)행", r"sheet \1 row \2"),
    (r"(?<!\w)13번 (\d+)\(", r"line \1 ("),
    (r"(?<!\w)13번 (\d+)", r"line \1"),
    (r"원가줄(\d)", r"cost line \1"),
    (r"(?<![\w가-힣])비관(?=[ .,·:)])", "bear"),
    (r"(?<![\w가-힣])기준(?=[.:])", "base"),
    (r"(?<![\w가-힣])낙관(?=[ .,·:)])", "bull"),
    (r"self-check (%s) (?:[^·]+? · )+?(?=review comment|self-check warning|self-check error|sheet 15 check|[a-z])" % _CHECK_SYMS, lambda m: "self-check %s %s · " % (m.group(1), CHECK[m.group(1)].split(":")[0].split(" (")[0])),
]

# Whole lines (leading spaces kept) that carry no value: looked up before any rule runs.
PROSE = {
    # investor-mode stop questions (판단모형.py --멈춤문항, 1.3.0)
    "# 확인 질문 안내":
        "# Questions to confirm",
    "투자자 모드라 네 가지만 여쭙니다. 나머지는 ADDER 의 자동 판단 규칙이 정합니다.":
        "In investor mode we ask only four things. ADDER's automatic judgment rules decide the rest.",
    "회계사 모드다. 멈춤 문항은 지금처럼 거친 바퀴 한 표 · 기본 셋 · 뼈대 판단으로 낸다(넘긴 몫 줄에 모형 권장이 붙는다)":
        "Accountant mode. The stop questions come as before: one rough sensitivity table, the three basic questions and the frame judgments (the model's recommendation is added to the hand-off ledger lines)",
    "Q1 매출 구분":
        "Q1 Revenue segments",
    "질문: 이 회사는 무엇으로 돈을 법니까? 아래는 공시에 나온 매출 구분과 비중입니다. 이대로 보면 됩니까?":
        "Question: What does this company make its money from? Below are the revenue segments in the filings and their shares. Should we use them as they are?",
    "답: (가) 이대로 (나) 합친다(합칠 구분을 고릅니다) (다) 나눈다(나눌 구분과 새 이름. 비중은 평가 모형이 공시 · 리포트에서 찾습니다). 구분은 넷까지":
        "Answer: (A) as they are (B) merge (pick the segments to merge) (C) split (the segment to split and the new names; the valuation model finds the shares in filings and reports). Four segments at most",
    "답하지 않으면: 공시 매출 구분 그대로":
        "If you do not answer: the filed revenue segments as they are",
    "[AI 몫 · 안내에 넣지 않음] 답이 가는 칸: 판단모형.사람답.매출구분 (사람 답 파일 `_raw/사람답/` 근거)":
        "[for the AI · not in the notice] cell the answer goes to: `판단모형.사람답.매출구분` (basis: the person's answer file in `_raw/사람답/`)",
    "[AI 몫 · 안내에 넣지 않음] 가정에 적는 꼴: {\"답\": \"(가)\" 처럼 표지 하나, \"근거\": \"_raw/사람답/<파일>\"}. (나) 는 \"합칠\": [[번호, 번호]], (다) 는 \"나눌\": [{\"번호\", \"새이름\": [글]}] 을 함께 적는다. (가) = 이대로 · (나) = 합친다 · (다) = 나눈다":
        "[for the AI · not in the notice] form written into the assumptions: {`\"답\"`: one label such as `\"(가)\"`, `\"근거\"`: \"_raw/사람답/<file>\"}. With (B) also write `\"합칠\"`: [[no., no.]], with (C) `\"나눌\"`: [{`\"번호\"`, `\"새이름\"`: [text]}]. Labels to write: (A) = `(가)` as is · (B) = `(나)` merge · (C) = `(다)` split",
    "[AI 몫 · 안내에 넣지 않음] 적는 명령: python3 스크립트/넘긴몫.py 가정.json --사유 Q1 \"<답>\" --사람 --근거 _raw/사람답/<파일> (가정 칸에 답과 근거를 적고 이 줄을 닫는다. 덧칸은 --덧 '<JSON 객체>')":
        "[for the AI · not in the notice] command: `python3 스크립트/넘긴몫.py 가정.json --사유 Q1 \"<answer>\" --사람 --근거 _raw/사람답/<file>` (writes the answer and basis into the assumptions cell and closes this line; extra cells with --덧 '<JSON object>'). Write the Korean label, not the English letter",
    "Q2 매출 성장":
        "Q2 Revenue growth",
    "질문: 앞으로 5년, 이 회사 매출은 해마다 평균 얼마나 늘 것 같습니까? 아래 다섯 구간은 비슷한 크기 회사들이 실제로 보인 5년 성장입니다. 왜 그렇게 봅니까?":
        "Question: Over the next 5 years, how much do you think this company's revenue will grow each year on average? The five bands below are the 5-year growth that companies of similar size actually showed. Why do you see it that way?",
    "답: (가) 줄어든다 (나) 비슷한 크기 회사 가운데 아래쪽 (다) 가운데 (라) 위쪽 (마) 아주 빠름 (바) 모르겠다, 또는 연 % 숫자(예: 연 4%). 까닭은 시장이 커짐 · 점유율 · 값 올림 · 새 사업 · 인수 가운데 하나 이상과 한 줄 글":
        "Answer: (A) shrinks (B) lower among similar-size companies (C) middle (D) upper (E) very fast (F) don't know, or a yearly % figure (for example 4% a year). The reason: one or more of market growth, market share, price increases, new business, acquisitions, plus one line of text",
    "답하지 않으면: 비슷한 크기 회사들의 5년 성장 가운데 값":
        "If you do not answer: the middle of the 5-year growth of similar-size companies",
    "[AI 몫 · 안내에 넣지 않음] 답이 가는 칸: 판단모형.사람답.매출성장 (사람 답 파일 `_raw/사람답/` 근거)":
        "[for the AI · not in the notice] cell the answer goes to: `판단모형.사람답.매출성장` (basis: the person's answer file in `_raw/사람답/`)",
    "[AI 몫 · 안내에 넣지 않음] 가정에 적는 꼴: {\"답\": \"(다)\" 처럼 표지 하나 또는 \"연 4%\" 꼴 숫자 글(JSON 숫자면 연 비율 0.04), \"까닭\": [글], \"한줄\": 글, \"근거\": \"_raw/사람답/<파일>\"}. (가) = 줄어든다 · (나) = 하위 · (다) = 중간 · (라) = 상위 · (마) = 아주빠름 · (바) = 모름(무응답). 옛 꼴 {\"답꼴\", \"사람값\" · \"띠\"} 도 읽는다":
        "[for the AI · not in the notice] form written into the assumptions: {`\"답\"`: one label such as `\"(다)\"` or a text figure like `\"연 4%\"` (a JSON number is a yearly rate, 0.04), `\"까닭\"`: [text], `\"한줄\"`: text, `\"근거\"`: \"_raw/사람답/<file>\"}. Labels to write: (A) = `(가)` shrinks · (B) = `(나)` lower · (C) = `(다)` middle · (D) = `(라)` upper · (E) = `(마)` very fast · (F) = `(바)` unknown (no answer). The older form {`\"답꼴\"`, `\"사람값\"` · `\"띠\"`} is also read",
    "[AI 몫 · 안내에 넣지 않음] 적는 명령: python3 스크립트/넘긴몫.py 가정.json --사유 Q2 \"<답>\" --사람 --근거 _raw/사람답/<파일> (가정 칸에 답과 근거를 적고 이 줄을 닫는다. 덧칸은 --덧 '<JSON 객체>')":
        "[for the AI · not in the notice] command: `python3 스크립트/넘긴몫.py 가정.json --사유 Q2 \"<answer>\" --사람 --근거 _raw/사람답/<file>` (writes the answer and basis into the assumptions cell and closes this line; extra cells with --덧 '<JSON object>'). Write the Korean label, not the English letter",
    "Q3 경쟁 우위(해자)":
        "Q3 Competitive advantage (moat)",
    "질문: 이 회사가 남보다 높은 값을 받거나 더 적은 돈으로 만드는 힘이 있다면, 그 힘이 얼마나 오래 갈까요?":
        "Question: If this company has the power to charge more than others or to make things for less, how long will that power last?",
    "답: (가) 거의 없다. 경쟁자가 곧 따라온다 (나) 몇 년은 간다 (다) 10년 넘게 간다(까닭 하나 이상: 브랜드 · 바꾸기 어려움 · 네트워크 · 원가 우위 · 특허 · 규제 면허) (라) 모르겠다":
        "Answer: (A) hardly any; competitors catch up soon (B) a few years (C) more than 10 years (one or more reasons: brand, hard to switch, network, cost advantage, patents, regulatory license) (D) don't know",
    "답하지 않으면: 좁음(몇 년은 간다)":
        "If you do not answer: narrow (a few years)",
    "[AI 몫 · 안내에 넣지 않음] 답이 가는 칸: 판단모형.사람답.해자 (사람 답 파일 `_raw/사람답/` 근거)":
        "[for the AI · not in the notice] cell the answer goes to: `판단모형.사람답.해자` (basis: the person's answer file in `_raw/사람답/`)",
    "[AI 몫 · 안내에 넣지 않음] 가정에 적는 꼴: {\"답\": \"(나)\" 처럼 표지 하나, \"근거\": \"_raw/사람답/<파일>\"}. (가) = 없음 · (나) = 좁음 · (다) = 넓음 · (라) = 모름(무응답). 옛 꼴(내부 값 없음 · 좁음 · 넓음)도 읽는다":
        "[for the AI · not in the notice] form written into the assumptions: {`\"답\"`: one label such as `\"(나)\"`, `\"근거\"`: \"_raw/사람답/<file>\"}. Labels to write: (A) = `(가)` none · (B) = `(나)` narrow · (C) = `(다)` wide · (D) = `(라)` unknown (no answer). The older form (internal values `없음`, `좁음`, `넓음`) is also read",
    "[AI 몫 · 안내에 넣지 않음] 적는 명령: python3 스크립트/넘긴몫.py 가정.json --사유 Q3 \"<답>\" --사람 --근거 _raw/사람답/<파일> (가정 칸에 답과 근거를 적고 이 줄을 닫는다. 덧칸은 --덧 '<JSON 객체>')":
        "[for the AI · not in the notice] command: `python3 스크립트/넘긴몫.py 가정.json --사유 Q3 \"<answer>\" --사람 --근거 _raw/사람답/<file>` (writes the answer and basis into the assumptions cell and closes this line; extra cells with --덧 '<JSON object>'). Write the Korean label, not the English letter",
    "Q4 사이클 업종":
        "Q4 Cyclical industry",
    "질문: 이 회사의 매출과 이익이 경기나 제품 값에 따라 몇 년마다 크게 오르내립니까? 아래는 지난 실적입니다":
        "Question: Do this company's revenue and profit rise and fall sharply every few years with the economy or product prices? Below is the track record",
    "답: (가) 그렇다 (나) 아니다 (다) 모르겠다":
        "Answer: (A) yes (B) no (C) don't know",
    "답하지 않으면: 도구 판정(지난 실적으로 본 업황 반복 여부)":
        "If you do not answer: the tool's judgment (whether the business repeats a cycle in the track record)",
    "[AI 몫 · 안내에 넣지 않음] 답이 가는 칸: 판단모형.사람답.사이클 (사람 답 파일 `_raw/사람답/` 근거)":
        "[for the AI · not in the notice] cell the answer goes to: `판단모형.사람답.사이클` (basis: the person's answer file in `_raw/사람답/`)",
    "[AI 몫 · 안내에 넣지 않음] 가정에 적는 꼴: {\"답\": \"(가)\" 처럼 표지 하나, \"근거\": \"_raw/사람답/<파일>\"}. (가) = 예 · (나) = 아니오 · (다) = 모름(무응답). 옛 꼴(내부 값 예 · 아니오)도 읽는다":
        "[for the AI · not in the notice] form written into the assumptions: {`\"답\"`: one label such as `\"(가)\"`, `\"근거\"`: \"_raw/사람답/<file>\"}. Labels to write: (A) = `(가)` yes · (B) = `(나)` no · (C) = `(다)` unknown (no answer). The older form (internal values `예`, `아니오`) is also read",
    "[AI 몫 · 안내에 넣지 않음] 적는 명령: python3 스크립트/넘긴몫.py 가정.json --사유 Q4 \"<답>\" --사람 --근거 _raw/사람답/<파일> (가정 칸에 답과 근거를 적고 이 줄을 닫는다. 덧칸은 --덧 '<JSON 객체>')":
        "[for the AI · not in the notice] command: `python3 스크립트/넘긴몫.py 가정.json --사유 Q4 \"<answer>\" --사람 --근거 _raw/사람답/<file>` (writes the answer and basis into the assumptions cell and closes this line; extra cells with --덧 '<JSON object>'). Write the Korean label, not the English letter",
    "이 답이 이번 값에 쓰이나: 아직 이 가정의 판단 기록이 없어 적지 못했습니다(자동 판단 규칙을 적용한 뒤 다시 찍으면 적힙니다)":
        "Is this answer used in this value: not stated yet, because these assumptions have no judgment record (print again after the automatic judgment rules are applied)",
    "아래 표: 공시 매출 구분 금액이 아직 가정에 없습니다(매출 구분이 정해진 뒤 찍힙니다)":
        "Table below: the filed segment amounts are not in the assumptions yet (printed once the segments are set)",
    "아래 표: 비슷한 크기 회사들이 실제로 보인 5년 매출 성장(연 평균) 다섯 구간":
        "Table below: five bands of 5-year revenue growth (yearly average) that similar-size companies actually showed",
    "아래 표: 규칙표에 매출 성장 카드가 없어 다섯 구간을 찍지 못했습니다":
        "Table below: the rule table has no revenue growth card, so the five bands were not printed",
    "아래 표: 지난 실적(자동 판단 규칙이 오르내림을 볼 때 쓰는 같은 실적)":
        "Table below: track record (the same figures the automatic judgment rules use to see swings)",
    # ㉔ cost and SG&A stack
    "**고정비 비중이 0 입니다 \u2014 영업 레버리지가 없는 모형입니다.** 원가 줄 · 인건비가 전부 매출액비율 · 물량 연동이라":
        "**The fixed cost share is 0: this model has no operating leverage.** All cost lines and payroll are ratios to revenue or volume-linked, so",
    "매출이 15% 빠지면 비용도 정확히 15% 빠집니다. 비관이 실제보다 덜 나쁘고 낙관이 덜 좋습니다.":
        "when revenue falls 15%, costs fall exactly 15%. The bear case is less bad and the bull case less good than reality.",
    "고정 성격(임차 · 관리 · 연구개발 · 인건비)은 물가연동 · 설비계수 · 지표계수(인원 · 순장부) · 인원 × 단가로 세웁니다 \u2014":
        "Build fixed-behavior costs (rent, administration, R&D, payroll) with `물가연동` (inflation-linked), `설비계수` (capacity factor), `지표계수` (indicator factor: headcount, net book value) or headcount x unit cost;",
    "E(동인진단)의 성격 판정이 그 재료입니다. 정말 전부 매출을 따르는 회사면 근거를 검토 의견 R-61 에 적습니다":
        "the behavior judgment of E (driver diagnosis) is the material. If every cost of the company really follows revenue, write the basis in review comment R-61",
    "5번 매출원가는 **원가 동인별로** 쌓게 되어 있습니다(원가 줄 1~4 + 7번 인건비 + 8번 감가상각).":
        "Sheet 5 cost of sales is built **by cost driver** (cost lines 1 to 4 + sheet 7 payroll + sheet 8 depreciation).",
    "**한 칸에 넣어도 합계는 맞지만** 그 칸을 미는 것들을 **시나리오 축으로 가를 수 없습니다.**":
        "**One cell gets the total right**, but what drives that cell **cannot be split into scenario axes.**",
    "**쌓는 축은 「재료·노무·경비」가 아니라 「이 회사의 원가를 미는 것이":
        "**The stacking axis is not \"materials, labor, overhead\" but \"what drives this company's cost\".**",
    "무엇인가」입니다.** 제조업이면 재료(원자재가·환율)·외주(외주단가)·":
        "A manufacturer splits into materials (raw material prices, exchange rates), outsourcing (outsourcing unit prices) and",
    "인력(인원×임금)으로 갈리고, 소프트웨어·플랫폼이면 **인력 · 클라우드·호스팅":
        "people (headcount x wages); software and platforms split into **people, cloud and hosting",
    "(트래픽) · 결제 수수료(거래액) · 콘텐츠·라이선스**로 갈립니다.":
        "(traffic), payment fees (transaction value), content and licenses**.",
    "유통·물류면 매입원가(판매량)·운송비(중량·거리)·임차(면적)입니다.":
        "Retail and logistics: purchase cost (volume), freight (weight, distance), rent (floor area).",
    "**가르는 물음은 하나입니다 \u2014 이 칸을 미는 것이 매출인가, 물량인가,":
        "**One question splits them: is this cell driven by revenue, volume,",
    "단가인가, 인원인가, 설비인가.** 같은 것이 미는 비용은 묶고, 다른 것이 미는 비용은":
        "unit price, headcount or capacity?** Costs driven by the same thing go together; costs driven by different things",
    "가릅니다(산식 \u2014 물량단위원가 · 설비계수 · 물가연동). 갈래 수를 채우는 것이 목적이 아닙니다.":
        "are split (formulas `물량단위원가` unit cost per volume, `설비계수` capacity factor, `물가연동` inflation-linked). The aim is not a number of lines.",
    "제조업이면 **「비용의 성격별 분류」 주석**이 그 재료입니다.":
        "For a manufacturer the **note on expenses by nature** is the material.",
    "드라이버를 못 찾았으면 **그렇게 적으십시오** \u2014 아는 척하지 않습니다":
        "If you did not find the driver, **write that**; do not pretend to know",
    "6번 판매비와관리비도 원가와 같이 **동인별로** 쌓습니다 \u2014":
        "Sheet 6 SG&A is also built **by driver**, like cost of sales:",
    "인건비(7번 · 142) · 감가상각(8번 · 172) · 원가 줄 5~7(연구개발 · 매출·거래 연동분 · 고정·물가분).":
        "payroll (sheet 7, row 142), depreciation (sheet 8, row 172), cost lines 5 to 7 (R&D, revenue and transaction linked, fixed and inflation linked).",
    "가르는 물음은 원가와 같습니다 \u2014 **이 칸을 미는 것이 매출인가, 물가인가,":
        "The question is the same as for cost of sales: **is this cell driven by revenue, inflation",
    "인원인가.** 수수료·운반보관·판매수당은 **거래가 밀고**, 관리비·임차료·":
        "or headcount?** Fees, freight and storage, and sales commissions are **driven by transactions**; administration, rent and",
    "광고선전비는 **매출과 상관없이 물가로만 큽니다**":
        "advertising **grow with inflation only, whatever revenue does**",
    "그러면 인건비는 원가 줄 가운데 하나에 섞여 있는 것인데, **인원 × 1인당 급여로":
        "Payroll is then mixed into one of the cost lines and, **not built as headcount x pay per person,",
    "안 서므로 「매출이 주는데 인원이 는다」 같은 모순을 못 봅니다.**":
        "it cannot show a contradiction such as \"revenue falls while headcount grows\".**",
    "**인력이 원가의 큰 몫인 회사는 반드시 따로 세웁니다** \u2014 소프트웨어·서비스·조선·건설.":
        "**A company whose cost is largely people always builds payroll separately**: software, services, shipbuilding, construction.",
    "그 회사는 **인원이 곧 능력**이라 인원 없이는 아무것도 안 물립니다(산정방식 = 인원)":
        "There **headcount is capacity**, and nothing is tied without it (`산정방식 = 인원`, headcount method)",
    "가정 원천 대 동인원천(판단값 동인원천대조 줄 · 폭 2%): 어긋난 줄 없음":
        "assumption sources vs driver source (setting `동인원천대조` lines, band 2%): no line differs",
    # ㉑ working capital
    "손익계산서에는 반영되지 않습니다. 운전자본의 계절성이나 구조 변화가 원인이면 그 사실을 적고,":
        "does not reach the income statement. If seasonality or a structural change in working capital is the cause, write that;",
    "아니면 회전기간을 실적과 연속하도록 조정하십시오":
        "otherwise adjust the turnover days so that they continue from the actuals",
    "그 낙차가 첫 예측 열에 **한 번의 현금**으로 섭니다. 정말 0 이면 그렇게":
        "That step stands as **one-off cash** in the first forecast column. If it really is 0, write",
    "적고, 아니면 회전일수를 채우십시오":
        "that; otherwise fill in the turnover days",
    "순운전자본이 실적에서 추정으로 연속합니다": "Net working capital continues from actuals into the forecast",
    "매출의 20% 미만이라 수주업 운전자본 판정을 하지 않습니다":
        "Under 20% of revenue, so the order-backlog working capital test is not run",
}
