# -*- coding: utf-8 -*-
"""Tests for the English screen layer (en_messages.py, en_messages_table.py, 스크립트/en_screen.py).

    python -X utf8 scripts/test_en_messages.py

Checks that the table forms match real kit messages, that keys, paths and flags
come through unchanged, that the filter keeps exit codes and files, and that the
Korean text is still there with ADDER_SCREEN=ko.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
KO = os.path.join(KIT, "스크립트")
sys.path.insert(0, HERE)

import en_messages as E          # noqa: E402
import en_messages_table as T    # noqa: E402

PASSED = []
FAILED = []


def check(name, cond, detail=""):
    (PASSED if cond else FAILED).append(name)
    if not cond:
        print("FAIL %s %s" % (name, detail))


# Real screen lines (from 넘긴몫 --보기, --사유, 납품관문, 회차실행, 자체검사, dcf엔진) and their English.
SAMPLES = [
    ("가정열맞춤: 멈춤. 기간.결산월 12 인데 회사 회계연도 끝은 6월이다(SEC submissions fiscalYearEnd 0630). 이대로면 열 ID 가 회사 분기와 어긋난다. 파일은 고치지 않았다. 고칠 명령: python 스크립트/가정열맞춤.py 가정.json --결산월 6 --평가기준일 2026-12-05",
     "Column alignment stopped: 기간.결산월 is 12 but the company's fiscal year ends in month 6 (SEC submissions fiscalYearEnd 0630). As is, the column IDs would not match the company's quarters. The file was not changed. Command to fix: python 스크립트/가정열맞춤.py 가정.json --결산월 6 --평가기준일 2026-12-05"),
    ("※ 결산월 어긋남: 가정_MSFT.json 의 기간.결산월 12 인데 회사 회계연도 끝은 6월이다(SEC submissions fiscalYearEnd 0630). 열 ID 가 회사 분기와 어긋나게 선다. 고칠 명령: python 스크립트/가정열맞춤.py 가정_MSFT.json --결산월 6",
     "※ Fiscal month mismatch: 가정_MSFT.json 기간.결산월 is 12 but the company's fiscal year ends in month 6 (SEC submissions fiscalYearEnd 0630). The column IDs would not match the company's quarters. Command to fix: python 스크립트/가정열맞춤.py 가정_MSFT.json --결산월 6"),
    ("물음: 유형 낱말 점수가 모두 0 이라 재무 지문 후보 「설비 집약 제조」 를 확정하지 않았다. 사람이 Item 1 · segment 주석으로 유형을 정한다(보류후보 참고)",
     "question: every company type word score is 0, so the financial fingerprint candidate 「설비 집약 제조」 was not confirmed. A person sets the type from Item 1 and the segment note (see the held candidates)"),
    ("넘긴 몫: 전체 52 · 미결 4 · 사유로 닫힘 46 · 묶음 4 · 까닭경보 9(확인 값과 까닭 글이 엇갈림)",
     "Hand-off ledger: total 52 · open 4 · closed by reason 46 · groups 4 · reason warnings 9 (confirmed value and reason text disagree)"),
    ("먼저 볼 것(묶음마다 맨 위 한 줄. 무게 = 값 영향 또는 사람 몫 바닥, 판단값 `넘긴몫정렬`):",
     "Look first (top line of each group; weight = value impact, or the floor for a person's call; setting `넘긴몫정렬`):"),
    ("  1. [사이확인불가:131] 무게: critical · 묶음 A-131 · 13번 131(1줄) · critical: 사이 자본거래 확인 불가가 닫히지 않았다: "
     "13번 131 유입 현금(기준일 열 9M27A, 지금 빈칸). 엔진은 빈칸을 0 으로 읽어 이월 다리에서 이 거래가 빠진다.",
     "  1. [사이확인불가:131] weight: critical · group A-131 · line 131 (1 line) · critical: an unverifiable between-dates capital "
     "transaction is not closed: line 131 cash from share issues (valuation-date column 9M27A, now blank). The engine reads the "
     "blank as 0, so the roll-forward bridge leaves this transaction out."),
    ("키 42af775449 인 줄(자체검사 경보, 무게 없음)을 닫지 않았습니다: 사유가 3자(공백 · 부호 뺌)로 판단값 `넘긴몫사유.최소글자` 12자 아래입니다",
     "Line 42af775449 (self-check warning, no weight) was not closed: the reason has 3 characters (without spaces and marks), "
     "below the minimum 12 (setting `넘긴몫사유.최소글자`)"),
    ("키 사이확인불가:131 인 줄(critical, 무게: critical)을 닫지 않았습니다: 이 줄은 사유나 확인으로 닫지 않는다",
     "Line 사이확인불가:131 (critical, weight: critical) was not closed: this line is not closed by a reason or a confirmed value"),
    ("납품 관문: 미통과 (조건 10 가운데 미통과 2)", "Delivery gate: NOT PASSED (2 of 10 conditions not passed)"),
    ("[미통과] 넘긴 몫 미결 0", "[NOT PASSED] hand-off ledger open items 0"),
    ("판정: 미통과. 이 관문은 막기만 한다. 값은 고치지 않는다", "Verdict: NOT PASSED. This gate only blocks. It does not change values"),
    ("사이         발견 rc=1    9.6초  요약: 반영 사건 0 · 확인 불가 2(배당 1 · 행사 1) · 사람이 볼 사건 · 적을 것 0 · 일반 안내 3줄(공시에서 찾은 사건 아님)",
     "`사이` (between)         found rc=1    9.6s  summary: events applied 0 · unverifiable 2 (dividend 1 · exercise 1) · "
     "events for a person to review or enter 0 · general notes 3 lines (not events found in filings)"),
    ("멈춤 \u2014 엔진 (rc 2) · 로그 _회차실행/로그/엔진.txt", "Stopped at stage `엔진` (rc 2) · log _회차실행/로그/엔진.txt (Korean text)"),
    ("자체 검사 요약 \u2014 오류 0건 · 경보 3건 · 목록 323건 (오류·경보가 rc에 반영됩니다)",
     "Self-check summary: errors 0 · warnings 3 · list 323 (errors and warnings set the exit code)"),
    ("⑳ 가치 브리지 \u2014 영업가치에서 주당까지 새는 데 없나 \u2014 경보 3",
     "⑳ Value bridge: nothing leaks from operating value to value per share: warnings 3"),
    ("㉔ 원가·판관 스택 \u2014 한 칸에 뭉개지 않았나 (R-61) \u2014 목록 2", "㉔ Cost and SG&A stack: not lumped in one cell (R-61): list 2"),
    ("51 기저율 · 이례 신호 \u2014 같은 집단 · 자기 과거 · 말과 실현에서 벗어난 가정이 근거를 적었나 (R-167) \u2014 경보 1",
     "51 Base rate and anomaly signals: assumptions off the peer group, own past or guidance carry a basis (R-167): warnings 1"),
    ("가정 JSON 오류 3건", "Assumptions JSON errors: 3"),
]

# Lines from the long-history, fill, engine, gate and self-check screens (sec_앵커, 이력판정, 공시채움, dcf엔진, 납품관문, 자체검사 ㉑ ㉔).
SAMPLES += [
    ('FY2016  매출 91,154,000,000  매출원가 32,780,000,000  총영업비용 32,296,000,000  영업이익 26,078,000,000      28.6%  10-K',
     'FY2016  revenue 91,154,000,000  COGS 32,780,000,000  total opex 32,296,000,000  operating income 26,078,000,000      28.6%  10-K'),
    ('부호 전환 0 회: [] | 멈춤: 상한',
     'sign changes: 0 [] | stopped: year limit reached'),
    ('관문 ② 재료: 전부 흑자(전환 0회) \u2014 관문 ② 에 안 걸린다. 영업이익률 12.6%~15.3%(최고 ÷ 최저 1.2배 < 2배) \u2014 평상시 구간이 넓다',
     'Gate ② material: all years profitable (0 sign changes), so gate ② does not apply. Operating margin 12.6% to 15.3% (high ÷ low 1.2 times < 2 times): a normal range'),
    ('  ※ 옛 사슬을 끊었다 \u2014 매출원가/CostOfGoodsSold (최신 CostOfRevenue 와 2016·2017 에서 0.94% 차) · 끊긴 해 2007~2015',
     '  ※ old chain cut: COGS/CostOfGoodsSold (differs from the latest CostOfRevenue by 0.94% in 2016·2017) · years cut 2007 to 2015'),
    ('  감사받은 연간 12해(2015 정기 · 2016 정기 · 2017 정기 · 2018 정기 · 2019 정기 · 2020 정기 · 2021 정기 · 2022 정기 · 2023 정기 · 2024 정기 · 2025 정기 · 2026 정기) \u2014 3해 이상이라 평소 경로',
     '  audited annual years: 12 (2015 annual · 2016 annual · 2017 annual · 2018 annual · 2019 annual · 2020 annual · 2021 annual · 2022 annual · 2023 annual · 2024 annual · 2025 annual · 2026 annual); 3 or more, so the normal path'),
    ('    2016 FY2016A    정기       12개월 매출 91154 · 영업이익 26078 · 28.6%',
     '    2016 FY2016A    annual   12 months  revenue 91154 · operating income 26078 · 28.6%'),
    ('  - 구조.원가줄[1].실적 = 공시 인데 원천.571(원가 줄 1 의 실적)이 비었습니다. 실적 열이 0 으로 읽힙니다. 공시 실적을 원천.571 에 붓거나, 공시가 없으면 실적 = 잔여 로 바꿉니다',
     '  - `구조.원가줄[1].실적 = 공시` (filed), but 원천.571 (actuals of cost line 1) is empty. The actual columns read as 0. Copy the filed actuals to 원천.571, or, with no filing, set `실적 = 잔여` (residual)'),
    ('    고칠 자리: 미완 항목(입력 빈칸 · 검토 의견)을 가정에서 채운 뒤 python 스크립트/회차실행.py 돌기 --가정 가정_MSFT.json --단계 붓기,마감,대조',
     '    Fix: fill the unfinished items (blank inputs, review comments) in the assumptions file, then run `python 스크립트/회차실행.py 돌기 --가정 가정_MSFT.json --단계 붓기,마감,대조`'),
    ('  못 채움 원천 131 9M27A \u2014 주식 발행 · 전환 · 행사 · 자기주식 처분 유입 현금: (F, T] 사건이 확인 불가라 비운다(0 으로 메우지 않는다). 확인 불가: 주식 보상 행사 · ESPP · 자기주식 재발행 같은 주식 발행이 (F, T] 에도 이어졌을 수 있는데 금액 · 주식수를 공시에서 세우지 못했다. 근거: XBRL ProceedsFromIssuanceOfCommonStock 분기 유입 5번(끝 2026-11-01, 직전 분기 14,000,000 USD) · XBRL StockIssuedDuringPeriodSharesShareBasedCompensation 2026-02-02 ~ 2026-11-01 2,000,000주. 사람이 다음 10-Q 현금흐름표 · 자본변동표(또는 Form 4)로 131 · 134 를 적는다(현금 없는 RSU 가득은 134 만, 직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다). 닫는 길: 13번 131 기준일 열(9M27A)에 회사 발표 · 다음 10-Q 의 값을 적고(사건이 없으면 0) 원천근거.131 셋째 칸을 「사람 확인: 출처」(사건이 없으면 「없음 확인: 출처」)로 적는다(예: 사람 확인: 10-Q 2026-09-30 p.12). 출처는 문서 종류 · 날짜 · 쪽 · 접수번호 · 공시 이름 가운데 하나를 담는다. 출처가 비었거나 자리표시(미확인 · 추후 · N/A · TBD 따위) · 미결 낱말(예정 · 검토 중 · pending 따위)이면 닫히지 않는다',
     '  not filled: source line 131 9M27A: cash from share issues, conversions, exercises and treasury share sales: the (F, T] event is unverifiable, so the cell is left blank (not filled with 0). unverifiable: share issues such as stock compensation exercises, ESPP or treasury share reissues may have continued into (F, T], but the amount and share count could not be set from filings. basis: XBRL ProceedsFromIssuanceOfCommonStock quarterly inflows 5 times (last 2026-11-01, previous quarter 14,000,000 USD) · XBRL StockIssuedDuringPeriodSharesShareBasedCompensation 2026-02-02 to 2026-11-01 2,000,000 shares. A person enters 131 and 134 from the next 10-Q cash flow statement and statement of equity (or Form 4) (a cashless RSU vesting goes to 134 only; the previous quarter value is an estimate for reference, not a value to enter). To close: enter the company announcement or next 10-Q value in the valuation-date column (9M27A) of line 131 (0 if there was no event) and start the third entry of 원천근거.131 with 「Human confirmed: <source>」 (「Confirmed none: <source>」 if there was no event)(for example Human confirmed: 10-Q 2026-09-30 p.12). The source names a document type, date, page, accession number or filing name. An empty source, a placeholder (unconfirmed, later, N/A, TBD) or a pending word (planned, under review, pending) does not close it'),
    ('  **고정비 비중이 0 입니다 \u2014 영업 레버리지가 없는 모형입니다.** 원가 줄 · 인건비가 전부 매출액비율 · 물량 연동이라',
     '  **The fixed cost share is 0: this model has no operating leverage.** All cost lines and payroll are ratios to revenue or volume-linked, so'),
    ('  **비관 \u2014 실적과 추정치의 경계에서 순운전자본이 651.9m USD 변동합니다** (실적 14.57bn USD \u2192 추정 15.22bn USD,  (검토 R-22 \u2014 `검토의견.R-22` 로 닫는다)',
     '  **Bear: net working capital moves 651.9m USD at the boundary between actuals and forecast** (actual 14.57bn USD to forecast 15.22bn USD,  (review R-22, close it with `검토의견.R-22`)'),
    ('사이         건너뜀 \u2014 같은 입력(8d7ef5044b · 2026-12-07T16:31:46)',
     '`사이` (between)         skipped: same inputs (8d7ef5044b · 2026-12-07T16:31:46)'),
    ('[참고] 듀엣 문서(회계사용 듀엣 · 투자자용 듀엣)를 만들지 못했습니다. 듀엣은 없어도 되는 문서입니다. 워크북과 레터는 그대로 만들어졌습니다',
     '[Note] The duet document (accountant duet · investor duet) was not built. The duet is optional. The workbook and the letter were built as usual'),
    ('[참고] 듀엣 문서(투자자용 듀엣)를 만들지 못했습니다. 듀엣은 없어도 되는 문서입니다',
     '[Note] The duet document (investor duet) was not built. The duet is optional'),
]

# Spans that must come through byte for byte (keys, flags, paths, JSON keys).
KEEP = ["[사이확인불가:131]", "`넘긴몫정렬`", "_회차실행/로그/엔진.txt", "`넘긴몫사유.최소글자`", "사이확인불가:131"]


def test_rules_compile():
    for i, row in enumerate(T.RULES):
        try:
            re.compile(row[0])
            ok = True
        except re.error:
            ok = False
        check("rule %d compiles" % i, ok, row[0][:80])


def test_samples():
    for ko, en in SAMPLES:
        out = E.translate_text(ko)
        check("sample: %s" % ko[:40], out == en, "\n   got  %r\n   want %r" % (out, en))
        check("sample has no Korean left: %s" % ko[:40], not E.korean_left(out), out)


def test_keep_spans():
    for ko, _en in SAMPLES:
        out = E.translate_text(ko)
        for k in KEEP:
            if k in ko:
                check("kept %s" % k, k in out, out)


def test_plain_lines_unchanged():
    for line in ["rc=0", "Hand-off ledger", "{\"a\": 1}", "  12.5%  USD", ""]:
        check("plain line %r" % line, E.translate_line(line) == line)


def test_note_on_untranslated():
    st = E._State()
    a = E.translate_line("전혀 표에 없는 한국어 줄입니다", st)
    b = E.translate_line("또 다른 표에 없는 줄", st)
    check("first untranslated line gets the full note", a.endswith(E.NOTE_FULL), a)
    check("later untranslated lines get the short note", b.endswith(E.NOTE_SHORT), b)
    check("untranslated text kept", a.startswith("전혀 표에 없는 한국어 줄입니다"), a)


def _run(code, env_extra=None, cwd=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    env.pop("ADDER_EN_SCREEN_ACTIVE", None)
    env.pop("ADDER_SCREEN", None)
    env.update(env_extra or {})
    return subprocess.run([sys.executable, "-X", "utf8", "-c", code], capture_output=True, text=True,
                          encoding="utf-8", env=env, cwd=cwd)


def test_filter_process():
    code = ("import sys; sys.path.insert(0, %r); import en_screen; en_screen.on(); "
            "print('납품 관문: 미통과 (조건 10 가운데 미통과 2)'); "
            "sys.stderr.write('가정 JSON 오류 3건\\n'); sys.exit(2)") % KO
    r = _run(code)
    check("filter: exit code kept", r.returncode == 2, r.returncode)
    check("filter: stdout English", r.stdout.strip() == "Delivery gate: NOT PASSED (2 of 10 conditions not passed)", r.stdout)
    check("filter: stderr English", r.stderr.strip() == "Assumptions JSON errors: 3", r.stderr)
    r = _run(code, {"ADDER_SCREEN": "ko"})
    check("ADDER_SCREEN=ko keeps Korean", "납품 관문: 미통과" in r.stdout and r.returncode == 2, r.stdout)


def test_child_not_filtered():
    code = ("import sys, subprocess; sys.path.insert(0, %r); import en_screen; en_screen.on(); "
            "c = subprocess.run([sys.executable, '-X', 'utf8', '-c', \"import sys; sys.path.insert(0, %r); import en_screen; "
            "en_screen.on(); print('납품 관문: 미통과 (조건 10 가운데 미통과 2)')\"], capture_output=True, text=True, encoding='utf-8'); "
            "print('CHILD=' + repr(c.stdout.strip()))") % (KO, KO)
    r = _run(code)
    check("child output reaches the parent in Korean", "CHILD='납품 관문: 미통과 (조건 10 가운데 미통과 2)'" in r.stdout, r.stdout)


def _engine(env_extra):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "out.json")
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        env.pop("ADDER_EN_SCREEN_ACTIVE", None)
        env.pop("ADDER_SCREEN", None)
        env.update(env_extra)
        r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(KO, "dcf엔진.py"),
                            os.path.join(KIT, "가정_예시.json"), out], capture_output=True, text=True, encoding="utf-8",
                           env=env, cwd=d)
        data = open(out, "rb").read() if os.path.exists(out) else b""
        return r, data


def test_engine_same_values():
    en, en_bytes = _engine({})
    ko, ko_bytes = _engine({"ADDER_SCREEN": "ko"})
    check("engine: same exit code", en.returncode == ko.returncode, (en.returncode, ko.returncode))
    check("engine: same result file bytes", en_bytes == ko_bytes and len(en_bytes) > 0)
    check("engine: English summary head", "Per share" in en.stdout and "주당가치" in ko.stdout, en.stdout[:200])


def test_selfcheck_same_exit_code():
    rcs = []
    outs = []
    for extra in ({}, {"ADDER_SCREEN": "ko"}):
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        env.pop("ADDER_EN_SCREEN_ACTIVE", None)
        env.pop("ADDER_SCREEN", None)
        env.update(extra)
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(KO, "자체검사.py"), os.path.join(KIT, "가정_예시.json"),
                                "--출력", os.path.join(d, "r.json")], capture_output=True, text=True, encoding="utf-8", env=env, cwd=d)
            rcs.append(r.returncode)
            outs.append(r.stdout)
    check("self-check: same exit code", rcs[0] == rcs[1], rcs)
    check("self-check: same line count", len(outs[0].splitlines()) == len(outs[1].splitlines()))
    ko_lines = sum(1 for x in outs[1].splitlines() if E.HANGUL.search(x))
    left = sum(1 for x in outs[0].splitlines() if E.korean_left(x))
    check("self-check: fewer Korean lines on screen", left < ko_lines, (left, ko_lines))


def test_stage_rows_keep_result():
    """Chain stage rows in the 회차실행 formats keep the status, rc and reason; the stage description does not cover them."""
    rows = [("엔진", "%-10s %s rc=%s %6.1f초  %s" % ("엔진", "통과", 0, 1.2, ""), ["passed", "rc=0", "1.2s"]),
            ("넘긴몫", "%-10s %s rc=%s %6.1f초  %s" % ("넘긴몫", "발견", 1, 2.0, ""), ["found", "rc=1", "2.0s"]),
            ("원천", "%-10s 실패 rc=%s \u2014 %s" % ("원천", 2, "입력이 없다"), ["failed", "rc=2", "입력이 없다"]),
            ("원천", "%-10s 문제 rc=%s \u2014 %s" % ("원천", 2, "입력이 없다"), ["problem", "rc=2", "입력이 없다"]),
            ("원천", "%-10s 보호 \u2014 %s" % ("원천", "고친 사본"), ["protected", "고친 사본"]),
            ("마감", "  %-10s %-6s rc=%-4s %7s초  %s  %s" % ("마감", "발견", 1, 3.5, "2026-12-07T16:31:46", ""), ["found", "rc=1", "3.5s"]),
            # --보기 (dry run) rows and the rc=3 row
            ("원고요건", "%-10s 돈다 \u2014 %s" % ("원고요건", "python3 -X utf8 스크립트/원고요건.py 가정_DEMO.json"),
             ["would run", "스크립트/원고요건.py 가정_DEMO.json"]),
            ("마감", "%-10s 돈다 \u2014 %s [엑셀 잠금]" % ("마감", "python3 -X utf8 스크립트/워크북마감.py"),
             ["would run", "스크립트/워크북마감.py", "[Excel lock]"]),
            ("넘긴몫", "%-10s 돈다 \u2014 (내부)" % "넘긴몫", ["would run", "(internal)"]),
            ("꾸러미", "%-10s %s rc=%s %6.1f초  %s" % ("꾸러미", "미구현", 3, 0.0, ""), ["not built", "rc=3", "0.0s"]),
            ("꾸러미", "  %-10s %-6s rc=%-4s %7s초  %s  %s" % ("꾸러미", "미구현", 3, 0.0, "2026-12-07T16:31:46", ""),
             ["not built", "rc=3"]),
            ("엔진", "%-10s 건너뜀 \u2014 같은 입력(%s · %s)" % ("엔진", "abcdef1234", "2026-12-07T16:31:46"), ["skipped", "same inputs"]),
            ("엔진", "%-10s 해당없음 \u2014 명령이 없다" % "엔진", ["n/a"]),
            ("엔진", "%-10s %s rc=%s %6.1f초  %s" % ("엔진", "시간초과", "시간초과", 60.0, ""), ["timeout", "rc=시간초과", "60.0s"])]
    for name, ko, want in rows:
        out = E.translate_line(ko, E._State())
        check("stage row keeps result: %s" % ko.strip()[:30], all(w in out for w in want), out)
        check("stage row not replaced by description: %s" % ko.strip()[:30], T.STAGE_DESC[name] not in out, out)
    # every status word 회차실행 prints after a stage name is in the guard (read from the tool, not listed by hand)
    with open(os.path.join(KO, "회차실행.py"), encoding="utf-8") as f:
        src = f.read()
    m = re.search(r"통과, 발견, 입력오류, 미구현 = ", src)
    words = set(re.findall(r'알림\("%-10s ([가-힣]+) ', src))
    words |= set(re.findall(r'"([가-힣]+)" if rc', src)) | set(re.findall(r'else \("?([가-힣]+)"? if rc', src))
    words |= {"통과", "발견", "시간초과", "미구현", "실패"}
    check("회차실행 status words found", m is not None and {"돈다", "건너뜀", "보호", "문제", "해당없음"} <= words, sorted(words))
    for w in sorted(words):
        check("status word in guard: %s" % w, w in T.RUN_STATUS_WORDS, w)
        out = E.translate_line("%-10s %s \u2014 %s" % ("엔진", w, "사유 글"), E._State())
        check("status row not covered: %s" % w, T.STAGE_DESC["엔진"] not in out, out)


def main():
    for f in (test_rules_compile, test_samples, test_keep_spans, test_stage_rows_keep_result, test_plain_lines_unchanged, test_note_on_untranslated,
              test_filter_process, test_child_not_filtered, test_engine_same_values, test_selfcheck_same_exit_code):
        f()
    print("%d passed, %d failed" % (len(PASSED), len(FAILED)))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
