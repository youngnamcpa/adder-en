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


def main():
    for f in (test_rules_compile, test_samples, test_keep_spans, test_plain_lines_unchanged, test_note_on_untranslated,
              test_filter_process, test_child_not_filtered, test_engine_same_values, test_selfcheck_same_exit_code):
        f()
    print("%d passed, %d failed" % (len(PASSED), len(FAILED)))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
