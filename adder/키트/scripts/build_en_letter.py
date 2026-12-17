# -*- coding: utf-8 -*-
"""Generate a 100% American English Valuation Memorandum (.md & .html) from verified ADDER outputs.

Replaces the Korean-only `레터.py` / `레터게이트.py` pipeline in ADDER (English Edition) so
every valuation produces both:
  1) An 18-sheet English Excel workbook (`<Company>_DCF.xlsx`), and
  2) A clean, non-advisory English Valuation Memorandum (`Letter_<TICKER>.md` & `.html`)
     tied directly to the engine's exact Bear / Base / Bull calculations.
"""
from __future__ import annotations
import argparse
import datetime
import html
import importlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
KO_SCRIPTS = os.path.join(KIT, "스크립트")
KO_RE = re.compile(r"[가-힣]")


def _gate_names() -> dict:
    """English names of the delivery gate conditions (`gate_conditions` in en_workbook_bundle.json)."""
    try:
        with io.open(os.path.join(HERE, "en_workbook_bundle.json"), encoding="utf-8") as f:
            names = json.load(f).get("gate_conditions") or {}
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in names.items() if k != "뜻"}


def _gate_name(cid: str, names: dict) -> str:
    """`영문점검.ko` -> `English workbook check`; `.en` adds `(English-built workbook)`."""
    base, _, lang = (cid or "").partition(".")
    en = names.get(base) or ("condition %s" % cid if KO_RE.search(cid or "") else cid)
    return en + (" (English-built workbook)" if lang == "en" else "")
if KO_SCRIPTS not in sys.path:
    sys.path.insert(0, KO_SCRIPTS)


def _fmt_num(x, decimals=2, prefix=""):
    if x is None or isinstance(x, bool):
        return "—"
    try:
        v = float(x)
        return f"{prefix}{v:,.{decimals}f}"
    except (TypeError, ValueError):
        return str(x)


def _fmt_pct(x, decimals=1):
    if x is None or isinstance(x, bool):
        return "—"
    try:
        return f"{float(x) * 100.0:.{decimals}f}%"
    except (TypeError, ValueError):
        return str(x)


class _Sections:
    """Section headings numbered in the order they are written (an optional section leaves no gap)."""

    def __init__(self):
        self.n = 0

    def head(self, title: str) -> str:
        self.n += 1
        return f"## {self.n}. {title}"


def _anchor_text(P: dict) -> str:
    """The reported period the forecast starts from. With a year-to-date column at the financial data date (`9M26A`) that
    column is the anchor and the last full fiscal year is named beside it; otherwise the last full fiscal year."""
    at = P.get("자리") or {}
    fy_last = at.get("FY실적.끝") or ""
    ytd = at.get("누계") or ""
    if ytd and ytd != fy_last:
        return f"`{ytd}` reported year-to-date anchor (last full fiscal year `{fy_last}`)"
    return f"`{fy_last}` reported anchor"


def _close_price(A: dict, P: dict, val_date: str):
    """(closing price, label for its column) from source line 99 at the valuation-date column, or (None, val_date).
    The label names a trading date only when the evidence (원천근거 99) says the price matched a price file
    (`회차실행.py --종가`: `<file> <date> 종가와 같음`); a price given with `--종가` and no price file is labelled as entered."""
    col = (P.get("자리") or {}).get("기준일")
    line = (A.get("원천") or {}).get("99") if isinstance(A.get("원천"), dict) else None
    v = line.get(col) if isinstance(line, dict) and col else None
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return None, val_date
    ev = (A.get("원천근거") or {}).get("99") if isinstance(A.get("원천근거"), dict) else None
    first = ev[0] if isinstance(ev, list) and ev and isinstance(ev[0], str) else ""
    m = re.search(r"\((\S+\.(?:csv|json)) (\d{4}-\d{2}-\d{2}) 종가와 같음\)", first)
    if m:
        return float(v), f"{m.group(2)} close"
    if "시세 파일 대조 없음" in first:
        return float(v), f"as entered for {val_date}; date not checked against a price file"
    return float(v), val_date


# ── run status, workbook, scenario cell and the between-dates bridge (the memo says what the run is) ──
SCAFFOLD_SCENARIO = ("12. 가정_시나리오", 12, "D")       # 붓기.py writes the active scenario to D12 of the scaffold
TEST_ONLY_MARK = "TEST ONLY"
CLOSED_MARKS = (("human confirmed:", "confirmed by hand"), ("사람 확인:", "confirmed by hand"),
                ("confirmed none:", "confirmed none by hand"), ("없음 확인:", "confirmed none by hand"))
INTERIM_LINES = (("133", "dividends paid"), ("132", "share repurchases"), ("131", "cash from share issues"),
                 ("134", "shares added"), ("135", "shares removed"))


def _read_json(path):
    try:
        with io.open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _assumptions_hash(A: dict) -> str:
    """The hash the delivery gate keeps (납품관문.가정해시: sorted keys, compact JSON, keys starting with `_경로` left out)."""
    import hashlib  # noqa: PLC0415
    clean = {k: v for k, v in A.items() if not ("%s" % k).startswith("_경로")}
    return hashlib.sha256(json.dumps(clean, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def _strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)
    elif isinstance(x, str):
        yield x


def _ir_config() -> dict:
    """`letter_ir` in en_workbook_bundle.json: the call pattern and the longest reason quoted."""
    try:
        with io.open(os.path.join(HERE, "en_workbook_bundle.json"), encoding="utf-8") as f:
            return json.load(f).get("letter_ir") or {}
    except (OSError, ValueError):
        return {}


def _release_call(ir: dict, root: str, pattern: str):
    """(exhibit name, matched words) of the first saved earnings release text of the financial data date's quarter that
    names a conference call, or None. Reads the `.txt` the IR tool writes next to each exhibit (tags stripped otherwise)."""
    if not pattern:
        return None
    rx = re.compile(pattern, re.I)
    for pack in ir.get("실적묶음") or []:
        if not isinstance(pack, dict) or pack.get("분기") != "이번":
            continue
        for att in pack.get("첨부") or []:
            rel = att.get("파일") if isinstance(att, dict) else None
            if not rel:
                continue
            path = os.path.join(root, *rel.split("/"))
            text = None
            for p, strip in ((path + ".txt", False), (path, True)):
                try:
                    with io.open(p, encoding="utf-8", errors="ignore") as f:
                        text = f.read()
                except OSError:
                    continue
                if strip:
                    text = re.sub(r"<[^>]+>", " ", text)
                break
            m = rx.search(re.sub(r"\s+", " ", text or ""))
            if m:
                name = " ".join(x for x in (att.get("형식"), pack.get("양식"), pack.get("accession"),
                                            ("filed %s" % pack["제출일"]) if pack.get("제출일") else None) if x)
                return (name if name and not KO_RE.search(name) else "earnings release"), m.group(0)
    return None


def _kit_call_evidence(ir: dict, root: str, reason):
    """The kit's own call check (IR묶음.콜근거): sentences that name a call being held in the saved
    exhibits (their stored `콜문장` first), the same 8-K body, saved web material and the no-call reason itself.
    Returns (module, evidence list) or None when the kit module is not available."""
    try:
        mod = importlib.import_module("IR묶음")
        found, _n = mod.콜근거(ir, root, "이번", reason)
    except Exception:  # noqa: BLE001 - an older kit without the check falls back to the release text pattern
        return None
    return mod, list(found or [])


def _call_source_name(ir: dict, src: str) -> str:
    """English name of a `콜근거` source: an exhibit of the quarter's earnings package, the 8-K body, the no-call reason."""
    for pack in ir.get("실적묶음") or []:
        if not isinstance(pack, dict) or pack.get("분기") != "이번":
            continue
        for att in pack.get("첨부") or []:
            rel = att.get("파일") if isinstance(att, dict) else None
            if rel and os.path.basename(rel) == src:
                name = " ".join(x for x in (att.get("형식"), pack.get("양식"), pack.get("accession"),
                                            ("filed %s" % pack["제출일"]) if pack.get("제출일") else None) if x)
                return name if name and not KO_RE.search(name) else "earnings release"
    if src == "까닭 글":
        return "the no-call reason itself"
    m = re.match(r"8-K (\S+) ", src or "")
    if m:
        return "8-K %s body" % m.group(1)
    return "saved earnings material"


def _ir_lines(root: str) -> list:
    """The earnings call line: whether the call transcript of the financial data date's quarter was read,
    from `_raw/IR묶음.json` (IR묶음.py). A no-call record (`해당없음`) or a summary is "transcript not read", and a no-call
    record is checked against the saved earnings release text, which may name a call."""
    head = "- **Earnings call**: "
    ir = _read_json(os.path.join(root, "_raw", "IR묶음.json"))
    if not isinstance(ir, dict):
        return [head + "earnings call transcript not read (no earnings material record in this folder; the IR stage has not run)."]
    cfg = _ir_config()
    calls = {c.get("분기"): c for c in ir.get("콜전사") or [] if isinstance(c, dict)}
    c = calls.get("이번")
    read = any(isinstance(x, dict) and x.get("누가") == "본선" for x in ir.get("읽음") or [])
    tail = "" if read else " The earnings material is not marked as read either."
    if not c:
        return [head + "earnings call transcript not read (none recorded for the financial data date's quarter)." + tail]
    state = c.get("상태")
    if state == "해당없음":
        why = ("%s" % (c.get("까닭") or "")).strip()
        cut = int(cfg.get("reason_max") or 200)
        quoted = (f' (reason given: "{why[:cut]}{"..." if len(why) > cut else ""}")' if why and not KO_RE.search(why)
                  else " (the reason is recorded in the IR bundle record, not in English)")
        txt = (head + "earnings call transcript not read. Self-check 63 was closed with a record that the company held no call "
               "for the quarter" + quoted + ".")
        if c.get("콜있음"):
            # IR묶음.py 해당없음 --콜있음: the call was held but no transcript could be obtained (not a no-call record)
            ev = [x for x in c.get("콜근거") or [] if isinstance(x, dict) and x.get("문장") and not KO_RE.search(x["문장"])]
            said = (f' The filing says: "{ev[0]["문장"]}" ({_call_source_name(ir, ev[0].get("출처") or "")}).' if ev else "")
            return [head + "earnings call held but the transcript was not read (recorded as call held, transcript not read"
                    + (f'; reason given: "{why[:cut]}{"..." if len(why) > cut else ""}"' if why and not KO_RE.search(why) else "")
                    + ")." + said + " Read the call transcript before relying on the values below." + tail]
        kit = _kit_call_evidence(ir, root, c.get("까닭"))
        hit = None
        if kit is not None:
            mod, ev = kit
            ev = [x for x in ev if isinstance(x, dict) and x.get("문장")]
            if ev:
                m = re.search(mod.콜꼴, ev[0]["문장"])
                hit = (_call_source_name(ir, ev[0].get("출처") or ""), m.group(0) if m else "call")
        else:
            hit = _release_call(ir, root, cfg.get("call_phrases") or "")
        art = "an" if hit and hit[1][:1].lower() in "aeiou" else "a"
        if hit and hit[0] == "the no-call reason itself":
            txt += (f' The no-call reason itself mentions {art} "{hit[1]}", so that record conflicts with its own reason. '
                    "Read the call transcript before relying on the values below.")
        elif hit:
            txt += (f' The saved earnings release ({hit[0]}) mentions {art} "{hit[1]}", so that record conflicts with the filing. '
                    "Read the call transcript before relying on the values below.")
        return [txt + tail]
    if state == "요약":
        return [head + "earnings call transcript not read in full (only a summary or excerpt was recorded"
                + (f": {c.get('까닭')}" if c.get("까닭") and not KO_RE.search("%s" % c.get("까닭")) else "") + ")." + tail]
    if state == "전문":
        return [head + "transcript read in full" + (f" ({c['출처']})" if c.get("출처") and not KO_RE.search("%s" % c["출처"]) else "")
                + "." + tail]
    return [head + "earnings call transcript status unknown in the IR bundle record, so treat it as not read." + tail]


NOT_FINISHED = "This memo is not a finished deliverable"


def _completion_line(A: dict, root: str, assump_path=None) -> str:
    """The completion line. 1.3.0 has no delivery gate (`납품관문`). A memo is finished on the conditions the Korean letter
    gate (`레터게이트.py`) reads from the chain's records: ⑥ a workbook close record verified for these assumptions
    (`실행기록.마감받기`) whose verdict is closed (`마감`), and ⑤ no open item in the hand-off ledger (`넘긴몫.미결수`, the
    same count the gate uses, with the same close record). A folder with neither record (the chain was not run there) is
    stated as not checked and not finished. Any record that fails, or a check that cannot run, marks the memo as not finished."""
    ledger_path = os.path.join(root, "_raw", "넘긴몫.json")
    why = []
    try:
        import 실행기록 as _rec  # noqa: PLC0415
        has_close = any(_rec._마감꼴(p) is not None for p in _rec.마감후보(root))
        if not has_close and not os.path.isfile(ledger_path):
            return ("- **Completion** (workbook close and hand-off ledger): not checked. This folder has no workbook close "
                    "record and no hand-off ledger; run the chain to the hand-off ledger (README step 9), then write this memo again. "
                    + NOT_FINISHED + ".")
        close, close_path, _set_aside = _rec.마감받기(root, A)
        if not isinstance(close, dict):
            why.append("no workbook close record matches these assumptions (close the workbook again)")
        elif close.get("판정") != "마감":
            why.append("the workbook close verdict is not closed (%d items open on sheet 15)" % len(close.get("미완목록") or []))
        if not os.path.isfile(ledger_path):
            why.append("no hand-off ledger (run the chain to the hand-off ledger)")
        elif assump_path:
            import 넘긴몫 as _ledger  # noqa: PLC0415
            n_open, _rows = _ledger.미결수(A, assump_path, 마감=(close, close_path))
            if n_open:
                why.append("%d open items in the hand-off ledger" % n_open)
        else:                                                   # no assumptions file path: the ledger's own count
            n_open = ((_read_json(ledger_path) or {}).get("요약") or {}).get("미결", 0)
            if n_open:
                why.append("%s open items in the hand-off ledger" % n_open)
    except Exception as e:                                      # noqa: BLE001: a check that cannot run is not a pass
        why.append("the check could not run (%s)" % type(e).__name__)
    if why:
        return "- **Completion** (workbook close and hand-off ledger): **NOT COMPLETE**: %s. %s." % ("; ".join(why), NOT_FINISHED)
    return ("- **Completion** (workbook close and hand-off ledger): complete. The workbook close record is closed for these "
            "assumptions and the hand-off ledger has no open item.")


def _status_lines(A: dict, root: str, assump_path=None) -> list:
    """Bullet lines on completion (workbook close and hand-off ledger), a 1.2.x delivery gate record if one is left in the
    folder, the hand-off ledger, TEST ONLY entries and defaults awaiting a person."""
    out = [_completion_line(A, root, assump_path)]
    gate = _read_json(os.path.join(root, "_raw", "납품관문.json"))   # 1.2.x folders only: 1.3.0 writes no gate record
    if isinstance(gate, dict):
        conds = [c for c in (gate.get("조건") or []) if isinstance(c, dict)]
        open_ids = [c.get("id") or "?" for c in conds if c.get("판정") != "통과"]
        total = gate.get("조건수") or len(conds)
        if gate.get("판정") == "통과":
            txt = f"passed (all {total} conditions, recorded {gate.get('만든때') or 'unknown time'})"
        else:
            n = gate.get("미통과수") if isinstance(gate.get("미통과수"), int) else len(open_ids)
            names = _gate_names()
            # the gate ids are Korean (납품관문.py 넣기 id), so the memo names the conditions in English only
            txt = (f"**NOT PASSED**: {n} of {total} conditions open"
                   + (f", that is: {'; '.join(_gate_name(i, names) for i in open_ids)}" if open_ids else "")
                   + f", recorded {gate.get('만든때') or 'unknown time'}. This memo is not a finished deliverable")
        rec = ((gate.get("가정") or {}).get("해시")) if isinstance(gate.get("가정"), dict) else None
        if rec and rec != _assumptions_hash(A):
            txt += ". The gate record was made for another version of the assumptions file, so run the gate again"
        out.append(f"- **Delivery gate** (gate record): {txt}.")
    ledger = _read_json(os.path.join(root, "_raw", "넘긴몫.json"))
    summ = (ledger.get("요약") or {}) if isinstance(ledger, dict) else None
    if summ is None:
        out.append("- **Open items** (hand-off ledger): no ledger found, so open items were not counted.")
    else:
        kinds = summ.get("종류별미결") or {}
        out.append(f"- **Open items** (hand-off ledger): {summ.get('미결', 0)} open, "
                   f"{summ.get('사유로닫힘', 0)} closed with a written reason.")
        dflt = sum(v for k, v in kinds.items() if k in ("기본값", "기본값 의심") and isinstance(v, int))
        if dflt:
            out.append(f"- **Defaults awaiting a person**: {dflt} judgment values hold a kit default or look like one "
                       "and have no answer from a person yet.")
    out.extend(_ir_lines(root))
    n_test = sum(1 for t in _strings(A) if TEST_ONLY_MARK in t)
    if n_test:
        out.append(f"- **{TEST_ONLY_MARK}**: {n_test} entries in the assumptions file are marked {TEST_ONLY_MARK} "
                   "(placed for a test run, not reviewed by a person). Do not read the values below as a valuation.")
    return out


def _find_workbook(workbook_path, root: str):
    """(path of the workbook, note). The path given is used when it exists, else the same name under `짓기/`; with no path
    the close record (`짓기/워크북마감.json`) names it. (None, note) when no workbook file is found."""
    tries = []
    if workbook_path:
        tries += [workbook_path, os.path.join(root, workbook_path), os.path.join(root, "짓기", os.path.basename(workbook_path))]
    else:
        rec = _read_json(os.path.join(root, "짓기", "워크북마감.json"))
        name = ((rec or {}).get("워크북") or {}).get("마감본") if isinstance(rec, dict) else None
        if name:
            tries.append(os.path.join(root, "짓기", os.path.basename(name)))
    for t in tries:
        if os.path.isfile(t):
            return t, ""
    if workbook_path:
        shown = os.path.basename(workbook_path) if os.path.isabs(workbook_path) else workbook_path   # no local folder names
        return None, f"not found at `{shown}`"
    return None, "not found (no `--workbook` given and no workbook close record in this folder)"


def _scenario_cell(workbook, root: str):
    """Address of the active-scenario cell on 12. Assumptions_scenarios, read from the workbook's coordinate map
    (`<workbook>.좌표지도.json`, else `짓기/DCF_워크북_좌표지도.json`). None when no map is found."""
    sheet, row, col = SCAFFOLD_SCENARIO
    for p in ([workbook + ".좌표지도.json"] if workbook else []) + [os.path.join(root, "짓기", "DCF_워크북_좌표지도.json")]:
        m = _read_json(p)
        if not isinstance(m, dict):
            continue
        new = (m.get("칸") or {}).get(f"{sheet}!B{row}")
        hit = re.match(r"^.+!B(\d+)$", new or "")
        if hit:
            return f"{col}{hit.group(1)}"
        r = (m.get("행") or {}).get("S12R%03d" % row)
        if isinstance(r, int):
            return f"{col}{r}"
    return None


def _line_status(ev) -> str:
    third = ev[2] if isinstance(ev, list) and len(ev) > 2 and isinstance(ev[2], str) else ""
    low = third.strip().lower()
    for mark, label in CLOSED_MARKS:
        if low.startswith(mark):
            return label
    if "찾지 않음" in third:
        return "not searched by the tool"
    if third.startswith("확인 불가"):
        return "unverifiable"
    if third.startswith("도구 채움"):
        return "filled from filings by the tool"
    return "source not stated" if not third else "see the evidence cells"


def _hand_close_refused(A: dict, line: str, col) -> str:
    """The kit's refusal (사이자본거래.사람닫음까닭) of the hand-close mark written for this line, "" when it is accepted
    or the check cannot be read: the memo must not call a refused line confirmed."""
    try:
        S = importlib.import_module("사이자본거래")
        why = S.사람닫음까닭(A, line, col)
    except Exception:                                       # noqa: BLE001: a note only
        return ""
    return why or ""


# 사이자본거래.사람닫음까닭: the Korean refusal reasons named in English
_REFUSAL_KINDS = (
    # a no-event claim on a nonzero value, worded without a none mark
    ("는 사건 없음을 적었는데 기준일 열 값이", "the source says there was no event but the valuation-date column holds a value: "
     "enter 0 when there was no event, or name the source of the value"),
    ("없음 표지","a none mark on a nonzero value: enter 0 when there was no event, or use Human confirmed with the source"),
    ("에 대한 것이 아니라", "the no-event claim does not name an event (repurchase, dividend, issue and the like)"),
    ("없음 주장과 함께 사건", "the no-event claim also says an event took place"),
    ("끝이 열림", "a clause of the source ends open"),
    # hand close closes only a no-event claim or a source that confirms the value
    ("가 사건 「", "the source says an event was decided or took place; write the no-event claim, or the source of the value"),
    ("에 전언 「", "the source is hearsay (what management or the company said), not a document"),
    ("에 끝나지 않은 확인 「", "the source says the check is not finished"),
    ("에 예외 · 앞날 「", "the source carries an exception or a future condition (other than, except, for now, expected)"),
    ("가 끝나지 않은 서술", "a clause of the source is unfinished"),
    ("기준일 열(", "no number in the valuation-date column"),
    ("출처가 비었다", "no source after the mark"),
    ("자리표시", "the source is a placeholder"),
    ("시험 표식", "the source negates the mark or carries a test mark"),
    ("미결", "the source holds a pending word or fragment"),
    ("양태 낱말", "the no-event claim is hedged"),
    ("출처 꼴", "the source names no document type, date, page, accession number or filing name"),
)


_DIVIDEND_DECLARED_EN = ("; a dividend declaration is an event, not a no-event claim: enter in the valuation-date column the "
                         "cash of that dividend paid in (F, T] and write after Human confirmed: the payment and the document "
                         "(payment date, 10-Q, 8-K, accession number), not the declaration wording; if the payment date is "
                         "after the valuation date, enter 0 with Confirmed none: and the payment date and document; the "
                         "amount already declared at F is dividends payable on the F balance sheet (possibly inside other "
                         "current liabilities) and is not entered again on line 133")


def _refusal_en(why: str) -> str:
    # 사이자본거래._배당선언안내: the guidance the kit appends when line 133 cites a dividend declaration
    tail = _DIVIDEND_DECLARED_EN if "배당 선언은 없음 주장이 아니라 사건 있음이다" in why else ""
    for ko, en in _REFUSAL_KINDS:
        if ko in why:
            return en + tail
    return "the source is not accepted" + tail


def _hand_changed_lines(A: dict, root: str) -> dict:
    """Lines 131 to 135 whose valuation-date value a person changed (value differs from the
    tool's between-dates output, a changed [Default] mark or a hand-close mark in the third entry) and that the kit's
    hand-close check does not accept (사이자본거래.열린칸 rows marked 손바뀜), each with the English reason when the kit
    opened it because a no-event claim does not answer the tool's own unverifiable event (key 없음어긋남),
    else "". Empty when the check cannot be read."""
    raw = _read_json(os.path.join(root, "_raw", "사이자본거래.json"))
    if not isinstance(raw, dict):
        return {}
    try:
        S = importlib.import_module("사이자본거래")
        out = {}
        for y in S.열린칸(A, raw) or []:
            if not isinstance(y, dict) or not y.get("손바뀜"):
                continue
            k = "%s" % y.get("번호")
            why = ""
            if y.get("없음어긋남"):
                try:
                    why = S.없음어긋남까닭(A, raw, k, y.get("열")) or ""
                except Exception:                           # noqa: BLE001: the generic wording below
                    why = ""
                why = _none_conflict_en(why, raw)
            out[k] = why
        return out
    except Exception:                                       # noqa: BLE001: a note only
        return {}


# 사이자본거래.없음어긋남까닭: a no-event claim against the tool's own unverifiable event, named in English
_EVENT_KIND_EN = {"배당": "dividend", "자기주식취득": "share repurchase", "자기주식처분": "treasury share sale",
                  "주식분할": "stock split", "증자": "share issue", "전환": "conversion", "행사": "exercise", "교환": "exchange"}
_NONE_FIX_EN = ("if there was no event, cite a source that covers the period after the financial data date (a range or month "
                "that starts after it, or an 8-K Item 7.01 or 8.01 filed after it on this line's subject that says there was "
                "no event; the date of an earnings release or an officer 8-K is not such a source); if there was, enter the "
                "value with Human confirmed: <source>")


# 사이자본거래._인용판정: a document a no-event claim cites, matched to the between-dates
# documents the tool saved (`사이문서`). Each Korean phrase is named in English; a fragment this table does not know is left out.
_TOPIC_EN = {"매입": "repurchase", "배당": "dividend", "발행": "share issue"}
_CITED_HEAD = re.compile(r"(?P<form>[\w/-]+) (?P<acc>\d{10}-\d{2}-\d{6})\(제출 (?P<filed>\d{4}-\d{2}-\d{2})"
                         r"(?:, 사건일 (?P<event>\d{4}-\d{2}-\d{2}))?(?:, Item (?P<item>[\d., ]+))?\)")
_CITED_WHY = (
    (re.compile(r"도구가 이 문서에서 이 칸의 확인 불가 사건을 세웠다"),
     lambda m: "the tool raised this line's unverifiable event from this document"),
    (re.compile(r"원문이 (\S+) 사건을 적었다\(「([^」]*)」\)"),
     lambda m: "the text records a %s event%s" % (_TOPIC_EN.get(m.group(1), "capital"),
                                                  (' ("%s%s")' % (m.group(2)[:120], "..." if len(m.group(2)) > 120 else "")) if m.group(2) and not KO_RE.search(m.group(2)) else "")),
    (re.compile(r"8-K 라고 적었으나 이 접수번호는 (\S+) 다"),
     lambda m: "cited as an 8-K, but this accession number is a %s" % (m.group(1) if not KO_RE.search(m.group(1)) else "another form")),
    (re.compile(r"재무기준일 (\d{4}-\d{2}-\d{2}) 앞에 낸 8-K 다"),
     lambda m: "an 8-K filed before the financial data date %s" % m.group(1)),
    (re.compile(r"받아 둔 원문이 없어 내용을 맞대지 못했다"), lambda m: "no saved text, so its content could not be matched"),
    (re.compile(r"실적 보도\(Item 2\.02\)는 재무기준일까지의 기간을 적는다\(원문 기간 끝 ([^)]*)\)"),
     lambda m: "an earnings release (Item 2.02) reports the period up to the financial data date (period end in the text: %s)"
     % (m.group(1) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", m.group(1)) else "not read")),
    (re.compile(r"Item 은 자본거래를 알리는 Item"),
     lambda m: "its Item is not one that announces a capital transaction (7.01 or 8.01)"),
    (re.compile(r"원문에 (\S+) 말이 없다"),
     lambda m: "the text has no %s words (an 8-K on another subject)" % _TOPIC_EN.get(m.group(1), "capital transaction")),
    (re.compile(r"8-K 사건일이 재무기준일 (\d{4}-\d{2}-\d{2}) 이하다"),
     lambda m: "the 8-K event date is on or before the financial data date %s" % m.group(1)),
    (re.compile(r"접수번호 (\d{10}-\d{2}-\d{6}) 를 제출 목록"),
     lambda m: "accession number %s is not in the filing list (from before the financial data date to the valuation date)" % m.group(1)),
    (re.compile(r"(\d{4}-\d{2}-\d{2}) 에 낸 8-K 가 제출 목록에 없다"),
     lambda m: "no 8-K filed on %s is in the filing list" % m.group(1)),
)


def _cited_docs_en(part: str) -> str:
    """The cited documents and why each one does or does not answer the line, joined with "; ". Empty when none reads."""
    out = []
    for item in part.split(" / "):
        h = _CITED_HEAD.search(item)
        head = ""
        if h:
            head = "%s %s (filed %s%s%s)" % (h.group("form") if not KO_RE.search(h.group("form")) else "filing", h.group("acc"),
                                             h.group("filed"), ", event date " + h.group("event") if h.group("event") else "",
                                             ", Item " + re.sub(r"\s*,\s*", ", ", h.group("item").strip()) if h.group("item") else "")
        for rx, en in _CITED_WHY:
            m = rx.search(item)
            if m:
                out.append((head + ": " if head else "") + en(m))
                break
    return "; ".join(out)


def _none_conflict_en(why: str, raw: dict) -> str:
    why = re.sub(r"\s+", " ", why or "").strip()
    m = re.match(r"없음\(0\)으로 닫았는데 도구가 \(F, T\] 사건을 읽어 이 칸에 넣었다\(\[공시\]\): (\d{4}-\d{2}-\d{2}) (\S+) "
                 r"(현금|주식수) ([\d,.]+)\(([^)]*)\)", why)
    if m:
        # the tool had entered this (F, T] event on the line ([Filing]) and a person set it to 0
        acc = m.group(5).strip()
        kind = _EVENT_KIND_EN.get(m.group(2), "capital transaction")
        return ("closed as none (0), but the tool had entered a between-dates event on this line from the filings: %s %s on %s, "
                "%s %s%s; if it is this line's value put it back, if not say why with Human confirmed: <source>"
                % ("an" if kind[0] in "aeiou" else "a", kind, m.group(1), "cash" if m.group(3) == "현금" else "shares",
                   m.group(4), (" (" + acc + ")") if acc and not KO_RE.search(acc) else ""))
    if why.startswith("없음 주장이 인용한 문서가 이 칸 사건을 적었다"):
        docs = _cited_docs_en(why.split(": ", 1)[1] if ": " in why else "")
        return ("a document the no-event claim cites records this line's event" + (" (" + docs + ")" if docs else "")
                + "; if it is a between-dates event enter the value with Human confirmed: <source>, if not say why with "
                "Human confirmed: <source>")
    if why.startswith("없음 주장이 인용한 8-K 가"):
        docs = _cited_docs_en(why.split(": ", 1)[1] if ": " in why else "")
        return ("an 8-K the no-event claim cites is not evidence that there was no event between the two dates"
                + (" (" + docs + ")" if docs else "")
                + "; an 8-K counts only when it is an Item 7.01 or 8.01 document on this line's subject whose text records no "
                "event. If there was no event, cite a source that covers the period after the financial data date (such an 8-K, "
                "or the company's confirmation with its date); if there was, enter the value with Human confirmed: <source>")
    m = re.match(r"없음\(0\)으로 닫았는데 도구가 \(F, T\] 사건을 읽었다: (\d{4}-\d{2}-\d{2}) (\S+) (현금|주식수) ([\d,.]+)\(([^)]*)\)", why)
    if m:
        acc = m.group(5).strip()
        return ("closed as none (0), but the tool read a between-dates event: %s %s on %s, %s %s%s; if it is this line's "
                "value enter it with Human confirmed: <source>, if not say why with Human confirmed: <source>"
                % ("a" if not _EVENT_KIND_EN.get(m.group(2), "event")[0] in "aeiou" else "an",
                   _EVENT_KIND_EN.get(m.group(2), "capital transaction"), m.group(1),
                   "cash" if m.group(3) == "현금" else "shares", m.group(4),
                   (" (" + acc + ")") if acc and not KO_RE.search(acc) else ""))
    if why.startswith("없음 주장이 도구가 세운 확인 불가 사건"):
        F = (raw or {}).get("재무기준일") or "the financial data date"
        return ("the no-event claim does not answer the unverifiable event the tool raised for this line, and nothing in it "
                "covers the period after the financial data date (a quarterly or annual report for %s covers only up to %s); "
                % (F, F) + _NONE_FIX_EN)
    return "the no-event claim does not answer the unverifiable event the tool raised for this line; " + _NONE_FIX_EN if why else ""


def _between_event_lines(A: dict, root: str) -> list:
    """(F, T] events the kit reads but does not enter as values, from `_raw/사이자본거래.json`:
    an ASR final settlement (a candidate for lines 132 and 135, 근거.사이후보), a completed business combination with its cash
    (a candidate change in net debt or non-operating assets), and hand-closed lines 131 to 135 whose value may not be an
    (F, T] value (사이자본거래.닫힘값경보). No line when there are none."""
    out = []
    raw = _read_json(os.path.join(root, "_raw", "사이자본거래.json"))
    if not isinstance(raw, dict):
        return out
    for e in raw.get("사건") or []:
        g = e.get("근거") if isinstance(e, dict) else None
        if not isinstance(g, dict) or not g.get("사이후보"):
            continue
        src = " ".join(x for x in ((e.get("제목") or "").split(" ")[0], e.get("접수번호") or "") if x)
        when = g.get("때") or e.get("날짜") or "date not read"
        if g.get("ASR"):
            sh = g.get("주식수")
            cash = g.get("금액")
            out.append(f"- **Between-dates ASR settlement** ({src}, {when}): about "
                       + (_fmt_num(sh, 0) + " shares received" if isinstance(sh, (int, float)) else "an unread number of shares received")
                       + (f", settlement cash {_fmt_num(cash / 1e6, 1)} USD mn in the sentence" if isinstance(cash, (int, float))
                          else ", no cash named in the sentence")
                       + ". The kit lists it as a candidate for lines 132 and 135 and enters no value; a person closes those lines.")
        elif g.get("사업결합"):
            cash = g.get("현금")
            name = re.sub(r"\s+", " ", "%s" % g.get("사업결합"))[:120]
            out.append(f"- **Between-dates acquisition** ({src}): business combination completed {when} ({name})"
                       + (f", cash {_fmt_num(cash / 1e6, 1)} USD mn as filed" if isinstance(cash, (int, float)) else ", cash not read")
                       + ". The kit keeps it as a reference event, a candidate change in net debt or non-operating assets at the "
                       "financial date. It is not in the value above; a person decides whether to bring it in.")
    try:
        S = importlib.import_module("사이자본거래")
        warn = S.닫힘값경보(A, raw)
    except Exception:                                       # noqa: BLE001: a note only
        warn = []
    for y in warn or []:
        why = "%s" % (y.get("까닭") or "")
        # 사이자본거래.닫힘값경보 까닭 (with the quarter that ends at F)
        kinds = (["it equals the year-to-date value that ends at the financial data date"] if "F 전 누계" in why else []) \
            + (["it equals the value of the quarter that ends at the financial data date, and the closing text has no "
                "between-dates date or declaration mark"] if "값 = F 분기 값" in why else []) \
            + (["the closing text names a three-month period that ends on or before the financial data date"]
               if "한 분기 기간 끝" in why else []) \
            + (["the closing text names a three-month period that starts before the financial data date (the quarter of the "
                "financial data date even when it ends after it)"] if re.search(r"한 분기 기간 「[^」]*」 이 재무기준일 \S+ 앞", why) else []) \
            + (["the closing text names the quarter of the financial data date"] if "분기 이름" in why else []) \
            + (["the closing text names a year-to-date period or a period that ends on or before the financial data date"]
               if re.search(r"기간 어긋남: 닫는 글(?:에 누계 기간 말|의 기간 끝)", why) else []) \
            + _before_f_value_en(why)
        reason = _closed_value_reason(root, y)
        if reason is not None:
            # the hand-off ledger line for this warning (넘긴몫 key 사이닫힘값:<line>:<value>) is closed with a written reason
            out.append(f"- **Hand-closed line {y.get('번호')}, between-dates value warning closed by reviewer**: the kit warned that "
                       + ("; ".join(kinds) or "the value may not belong to the period between the two dates")
                       + f". Closed by reviewer: {reason}.")
            continue
        refused = _closed_value_refused(root, y)
        out.append(f"- **Hand-closed line {y.get('번호')} may not be a between-dates value**: "
                   + ("; ".join(kinds) or "the kit's closed-value check warns")
                   + ". The line stays closed; a person checks that the value belongs to the period between the two dates."
                   + (f" A reason was written in the hand-off ledger but the kit refused it ({refused[0]})."
                      + (f" Refused reason{refused[2]}: {refused[1]}." if refused[1] else "") if refused else ""))
    return out


def _before_f_value_en(why: str) -> list:
    """사이자본거래 `F앞값`: the closed value equals a year-to-date or one-quarter value of a period that ended
    before the financial data date (`값 = F 앞 기간 값: …`)."""
    out = []
    for m in re.finditer(r"값 = F 앞 기간 값: ([^ ]+) 는 XBRL (\S+) (?:(\d{4}-\d{2}-\d{2}) ~ (\d{4}-\d{2}-\d{2}) 누계|"
                         r"(\d{4}-\d{2}-\d{2}) 에 끝난 분기 값) ([^ ]+) 와 같다", why or ""):
        tag = m.group(2) if not KO_RE.search(m.group(2)) else "the filed tag"
        per = (f"the year-to-date value from {m.group(3)} to {m.group(4)}" if m.group(3)
               else f"the value of the quarter that ended {m.group(5)}")
        out.append(f"it equals {per} ({tag}, {m.group(6)}), a period that ended before the financial data date")
    if not out and "값 = F 앞 기간 값" in (why or ""):
        out.append("it equals the value of a period that ended before the financial data date")
    return out


def _closed_value_key(y: dict) -> str:
    """The hand-off ledger key of one closed-value warning (넘긴몫.사이닫힘값키): line and value, so a changed value opens a
    new line."""
    try:
        return importlib.import_module("넘긴몫").사이닫힘값키(y)
    except Exception:                                       # noqa: BLE001: same format as the kit's function
        v = y.get("값")
        return "사이닫힘값:%s:%s" % (y.get("번호"), "{:.10g}".format(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v)


def _closed_value_reason(root: str, y: dict, cut: int = 160):
    """The written reason that closed this warning in the hand-off ledger (`_raw/넘긴몫.json`), quoted and cut to `cut`
    characters, or a plain note when the reason is not in English. None while the ledger line is open or missing
    (the same rule as 넘긴몫.미결상태 and the self-check ⑳ list)."""
    ledger = _read_json(os.path.join(root, "_raw", "넘긴몫.json"))
    if not isinstance(ledger, dict):
        return None
    key = _closed_value_key(y)
    for x in ledger.get("줄") or []:
        if not isinstance(x, dict) or x.get("키") != key or not x.get("사유"):
            continue
        if ("%s" % (x.get("상태") or "")).startswith("다시 열림"):      # reopened: open again
            continue
        why = re.sub(r"\s+", " ", "%s" % x["사유"]).strip()
        if KO_RE.search(why):
            return "the reason is written in the hand-off ledger (not in English)"
        return '"' + why[:cut] + ("..." if len(why) > cut else "") + '"'
    return None


def _closed_value_refused(root: str, y: dict, cut: int = 160):
    """Why the kit refused the reason written for this warning (`사유못닫음` in the hand-off
    ledger), or None when no reason was refused. The kit refuses a reason that names only periods ending on or before the
    financial data date (사이자본거래.닫힘사유까닭).

    Returns (refusal in English, refused reason quoted or a plain note, " (refused <time>)"
    or ""). The ledger keeps a `--사유` refusal as {사유, 까닭, 시각} on the line of the current value. A refusal made for an
    earlier value is stale and is not written: the line carries the old reason (`옛칸사유`, the kit reopened it after the
    value changed), or the refusal names another key or value (`키`, `값`) than this warning. Without a refusal for the
    current value the Letter keeps the open text."""
    ledger = _read_json(os.path.join(root, "_raw", "넘긴몫.json"))
    if not isinstance(ledger, dict):
        return None
    key = _closed_value_key(y)
    for x in ledger.get("줄") or []:
        if not isinstance(x, dict) or x.get("키") != key or x.get("사유"):
            continue
        bad = x.get("사유못닫음")
        if not isinstance(bad, dict):
            continue
        text = re.sub(r"\s+", " ", "%s" % (bad.get("사유") or "")).strip()
        if x.get("옛칸사유") is True:
            # the kit reopened the line after a value change and re-checked the reason written for the earlier value.
            # A reason written since then (another text, or one the refusal path timed) is the current refusal
            # (the kit quotes that old reason at the end of the line text, cut to 120 characters, and the reason may hold `]`)
            old_m = re.search(r"\[가정 바뀜 뒤 옛 사유: (.*)\]", "%s" % (x.get("글") or ""), re.S)
            old_text = old_m.group(1).strip() if old_m else None
            same = old_text is not None and bool(text) and (old_text.startswith(text[:120]) or text.startswith(old_text))
            if same or (old_text is None and not bad.get("시각")):
                continue
        if bad.get("키") not in (None, "", key):
            continue
        v, bv = y.get("값"), bad.get("값")
        if isinstance(v, (int, float)) and isinstance(bv, (int, float)) and not isinstance(bv, bool) and abs(bv - v) > 1e-9:
            continue
        why_en = _closed_value_refusal_en("%s" % (bad.get("까닭") or ""))
        if not text:
            quoted = ""
        elif KO_RE.search(text):
            quoted = "not in English (kept in the hand-off ledger)"
        else:
            quoted = '"' + text[:cut] + ("..." if len(text) > cut else "") + '"'
        t = re.match(r"(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2}))?", "%s" % (bad.get("시각") or ""))
        when = (" (refused " + t.group(1) + (" " + t.group(2) if t.group(2) else "") + ")") if t else ""
        return why_en, quoted, when
    return None


# The kit's refusal (`사유못닫음.까닭`) of a closed-value reason, read by its fixed phrases
# (사이자본거래.F이하기간 · 닫힘사유까닭 and 넘긴몫 사유붙이기). Each quoted fragment 「…」 is the reviewer's own English.
_CV_PERIOD_EN = [
    (re.compile(r"누계 기간 말 「([^」]*)」"), lambda m: f'the year-to-date phrase "{m.group(1)}"'),
    (re.compile(r"한 분기 기간 끝 「([^」]*)」"),
     lambda m: f'the three-month period "{m.group(1)}", which ends on or before the financial data date'),
    (re.compile(r"한 분기 기간 「([^」]*)」 이 재무기준일 \S+ 앞"),
     lambda m: f'the three-month period "{m.group(1)}", which starts before the financial data date'),
    (re.compile(r"(?<!분기 )기간 끝 「([^」]*)」"), lambda m: f'the period end "{m.group(1)}", on or before the financial data date'),
    (re.compile(r"분기 이름 「([^」]*)」"), lambda m: f'the quarter name "{m.group(1)}", which is not a between-dates mark'),
    (re.compile(r"범위 「([^」]*)」 가 재무기준일 이하에서 시작"),
     lambda m: f'the date range "{m.group(1)}", which starts on or before the financial data date'),
]
_CV_FIX_EN = ("name the (F, T] period or date (declaration, record or payment date, or a range that starts after the financial "
              "data date), or say that the earlier value stands in as a proxy or upper bound")


def _closed_value_refusal_en(why: str) -> str:
    """The refusal of one closed-value reason in English. A refusal the kit words in a way this table does not know is
    named as such (its Korean text stays in the hand-off ledger), never quoted in Korean."""
    why = re.sub(r"\s+", " ", why or "").strip()
    if why.startswith("다시 열림"):
        return "the line was reopened; write the reason again"
    if "가정 칸 값이 바뀐 뒤 옛 사유" in why:
        return ("the reason was written for an earlier value of this line; the value has changed, so write the reason "
                "again for the current value")
    found = []
    for rx, en in _CV_PERIOD_EN:
        for m in rx.finditer(why):
            s = en(m)
            if s not in found and not any(s in f or f in s for f in found):
                found.append(s)
    if "재무기준일" in why and ("이하 기간만" in why or "분기 이름" in why) and found and all(f.startswith("the date range") for f in found):
        # a date range that starts on or before F is not an (F, T] mark even when it ends after F
        return "the reason names only a date range that starts on or before the financial data date (" + "; ".join(found) + "); " + _CV_FIX_EN
    if "재무기준일" in why and ("이하 기간만" in why or "분기 이름" in why):
        return ("the reason names only a period that ends on or before the financial data date"
                + (" (" + "; ".join(found) + ")" if found else "") + "; " + _CV_FIX_EN)
    if found:
        return "the reason names " + "; ".join(found) + "; " + _CV_FIX_EN
    if re.search(r"기간[^.]{0,20}(?:없|적지 않)", why):
        return "the reason names no period for the value; " + _CV_FIX_EN
    if why and not KO_RE.search(why):
        return '"' + why[:200] + ("..." if len(why) > 200 else "") + '"'
    return ("the kit's reason check refused it for a reason this memo cannot word in English; the refusal is recorded in "
            "the hand-off ledger")


def _old_between_output(root: str) -> str:
    """사이자본거래.옛산출까닭: a US between-dates output built by an earlier kit lacks the values of
    periods before the financial data date and the between-dates document list, so the closed-value comparison and the check of
    8-Ks cited by no-event claims were not made; the kit raises an open item and the delivery gate stays closed. "" otherwise."""
    raw = _read_json(os.path.join(root, "_raw", "사이자본거래.json"))
    try:
        why = importlib.import_module("사이자본거래").옛산출까닭(raw)
    except Exception:                                       # noqa: BLE001: a note only
        return ""
    if not why:
        return ""
    m = re.search(r"조회일 (\d{4}-\d{2}-\d{2})", why)
    k = re.search(r"키 (.+?) 없음", why)
    keys = [x.strip() for x in k.group(1).split("·")] if k else []
    names = [_OLD_KEY_EN[x] for x in keys if x in _OLD_KEY_EN]
    lack = (", ".join(names[:-1]) + " and " + names[-1]) if len(names) > 1 else (names[0] if names else
                                                                                "values the current kit needs")
    return ("- **Between-dates output built by an earlier kit**: the between-dates output"
            + (f" (read {m.group(1)})" if m else "") + f" has no {lack}, so "
            + ("hand-closed lines 131 to 135 were not compared with the values of periods up to or before the financial "
               "data date" if any(x != "사이문서" for x in keys) or not keys else "")
            + (" and " if ("사이문서" in keys and (any(x != "사이문서" for x in keys) or not keys)) else "")
            + ("8-Ks cited by no-event claims were not matched to the filings" if "사이문서" in keys or not keys else "")
            + ". The hand-off ledger holds an open item and the delivery gate stays closed: run the kit's between-dates "
            "stage and its sheet 13 fill again with the current kit.")


_OLD_KEY_EN = {"F전누계": "year-to-date values up to the financial data date",
               "F분기값": "values of the quarter that ends at the financial data date",
               "F앞값": "values of periods that ended before the financial data date",
               "사이문서": "list of the documents filed between the two dates"}


def _check_lines(root: str, unit_en: str) -> list:
    """Two kit warnings that move the bridge or the cash flows, in English. DCF fit check 7
    (`_raw/DCF적합성.json`, 금융부문.비대칭.차입누락): interest-bearing debt leaves out part of the non-finance debt when finance debt and
    finance receivables are taken out of the bridge together. Self-check 28 (`_raw/자체검사.txt`): indefinite-lived intangible
    assets seem to sit in the amortisation base of line 18. No line when the kit raised neither."""
    out = []
    fit = _read_json(os.path.join(root, "_raw", "DCF적합성.json"))
    fin = (fit.get("금융부문") or {}) if isinstance(fit, dict) else {}
    cands = [fin] + list((fit.get("항목") or []) if isinstance(fit, dict) else [])
    for it in cands:
        b = it.get("비대칭") if isinstance(it, dict) else None
        if not isinstance(b, dict) or not isinstance(b.get("차입누락"), (int, float)) or not b.get("차입누락"):
            continue
        debt, short = b.get("이자부부채"), b["차입누락"]
        txt = "%s" % (b.get("누락글") or "")
        if isinstance(b.get("비금융바닥"), (int, float)):
            rows = re.search(r"13번 ([\d · ]+) 의 명시적 제외", txt)
            base = (f"the non-finance debt floor {_fmt_num(b['비금융바닥'], 0)} (surface debt lines {_fmt_num(b.get('표면차입'), 0)} "
                    f"less {_fmt_num(b.get('따로둔차입'), 0)} set apart"
                    + (" on sheet 13 line" + ("s " if "·" in rows.group(1) else " ") + rows.group(1).strip().replace(" · ", ", ")
                       if rows else "") + " as explicit exclusion or debt-like amounts)")
        elif "부문 축 금융 차입" in txt:
            base = (f"the non-finance debt (surface debt lines {_fmt_num(b.get('표면차입'), 0)} less segment finance debt "
                    f"{_fmt_num(b.get('금융차입'), 0)})")
        else:
            base = f"the surface debt lines {_fmt_num(b.get('표면차입'), 0)} (no segment axis separates finance and other debt)"
        out.append(f"- **Possible missing debt** (DCF fit check 7): interest-bearing debt {_fmt_num(debt, 0)} ({unit_en}) is "
                   f"{_fmt_num(short, 0)} short of {base}. Finance debt and finance receivables were taken out of the bridge "
                   "together and part of the non-finance debt may have gone with them; a person checks which debt the bridge "
                   "deducts.")
        break
    # DCF fit history check run without the periodic anchors (DCF적합성 이력 「앵커없음」): no years, not "0 audited years"
    hist = next((it for it in ((fit.get("항목") or []) if isinstance(fit, dict) else [])
                 if isinstance(it, dict) and it.get("이름") == "이력" and it.get("앵커없음")), None)
    if hist:
        glue = "%s" % (hist.get("글") or "")
        month = re.search(r"--결산월 (\d+)", glue)
        again = "정기 앵커가 생기기 전에" in glue
        out.append("- **History check not judged** (DCF fit check): the history check "
                   + ("ran before the periodic anchors existed" if again else "ran without the periodic anchors")
                   + ", so it recorded 0 years; this does not mean 0 years of audited annual statements. "
                   + ("Run the history check again, then the DCF fit check." if again else
                      "Run the anchor step first (the SEC anchor tool"
                      + (f" with fiscal year-end month {month.group(1)}" if month else "")
                      + "), then the history check, then the DCF fit check again.")
                   + " The commands are printed by the DCF fit check.")
    try:
        with open(os.path.join(root, "_raw", "자체검사.txt"), encoding="utf-8") as f:
            sc = f.read()
    except OSError:
        sc = ""
    m = re.search(r"무기한 무형자산이 상각 범위\(18 무형자산\)에 든 것으로 보입니다\*\*\. 기준일 (\d{4}-\d{2}-\d{2}) 의 ([A-Za-z][\w:-]*) "
                  r"([\d,.]+) 가 18 기준일 값 ([\d,.]+) 안에 있습니다\(유한 무형 순액 ([A-Za-z][\w:-]*)? ?([\d,.]+|없음)\)", sc)
    if m:
        fin = (f"finite-lived intangibles net {m.group(6)} ({m.group(5)})" if m.group(6) != "없음"
               else "no finite-lived intangibles net filed")
        out.append(f"- **Indefinite-lived intangibles in the amortisation base** (self-check 28): {m.group(2)} {m.group(3)} "
                   f"({unit_en}) at {m.group(1)} appears to sit inside line 18 intangible assets {m.group(4)} ({fin}). The "
                   "intangible amortisation rate then applies to assets that are not amortised (licenses, trademarks), which "
                   "changes amortisation, taxes and FCFF. Move them out of line 18 or out of the amortisation base, or record "
                   "why they stay in the review opinion with the amount.")
    elif "무기한 무형자산이 상각 범위" in sc:
        out.append("- **Indefinite-lived intangibles in the amortisation base** (self-check 28): the self-check warns that "
                   "indefinite-lived intangible assets appear to sit in the amortisation base of line 18.")
    return out


def _bridge_lines(A: dict, Ra: dict, root: str, unit_en: str) -> list:
    """One line on capital transactions between the financial data date (F) and the valuation date (T)."""
    meta = A.get("메타") or {}
    T = meta.get("평가기준일")
    F = meta.get("재무기준일") or T
    if not T or F == T:
        return ["- **Between-dates capital transactions**: none to bridge (the financial data date is the valuation date)."]
    col = ((Ra.get("기간") or {}).get("자리") or {}).get("기준일")
    src = A.get("원천") if isinstance(A.get("원천"), dict) else {}
    ev = A.get("원천근거") if isinstance(A.get("원천근거"), dict) else {}
    parts, status = [], {}
    changed = _hand_changed_lines(A, root)
    for k, name in INTERIM_LINES:
        v = (src.get(k) or {}).get(col) if isinstance(src.get(k), dict) and col else None
        unit = "shares" if k in ("134", "135") else unit_en
        parts.append(f"{name} " + ((_fmt_num(v, 0) + " shares" if unit == "shares" else _fmt_num(v, 1))
                                   if isinstance(v, (int, float)) and not isinstance(v, bool) else "blank"))
        st = "blank, read as 0" if not isinstance(v, (int, float)) else _line_status(ev.get(k))
        why = _hand_close_refused(A, k, col) if st.endswith("by hand") or k in changed else ""
        if st.endswith("by hand") and why:
            # the kit refuses a mark whose source negates it, is a test mark or hedges a no-event claim
            st = f"marked by hand but refused by the kit ({_refusal_en(why)}; see the hand-off ledger)"
        elif k in changed and changed[k]:
            # a no-event claim the kit accepts as a mark but opens because the tool read an event on this line
            st = f"closed as none by hand but reopened by the kit ({changed[k]}; see the hand-off ledger)"
        elif k in changed:
            # a value changed by hand is checked like a hand-closed line, whatever its first evidence mark
            st = ("changed by hand but not closed with a hand-close mark"
                  + (f" ({_refusal_en(why)})" if why else "") + "; see the hand-off ledger")
        status.setdefault(st, []).append(k)
    test = any(TEST_ONLY_MARK in t for k, _n in INTERIM_LINES for t in _strings(ev.get(k)))
    s = Ra.get("요약") or {}
    num = all(isinstance(s.get(k), (int, float)) for k in ("자본거래합", "주식수변동합"))
    net = (f" Net equity bridge {_fmt_num(s['자본거래합'], 1)} ({unit_en}), share count change "
           f"{_fmt_num(s['주식수변동합'], 0)}.") if s.get("이월적용") and num else ""
    have = os.path.isfile(os.path.join(root, "_raw", "사이자본거래.json"))
    lines = [f"- **Between-dates capital transactions** ({F} to {T}, sheet 13 lines 131 to 135 in {unit_en} unless "
             f"stated): {'; '.join(parts)}.{net} Line status: "
             + "; ".join(f"{', '.join(v)} {k}" for k, v in status.items()) + "."
             + (f" Some of these entries are marked {TEST_ONLY_MARK}." if test else "")]
    if have:
        old = _old_between_output(root)
        if old:
            lines.append(old)
        lines.extend(_between_event_lines(A, root))
    if not have:
        lines.append("- **Not checked**: `_raw/사이자본거래.json` is missing, so dividends, repurchases and share issues "
                     f"between {F} and {T} may be left out of the values above. Run `스크립트/사이자본거래.py` and then "
                     "`스크립트/공시채움.py --적기`.")
    return lines


# ── period notes: fiscal year names, 53-week years, an acquisition inside the year-to-date column ──
UNIT_SCALE = {"백만달러": 1e6, "천달러": 1e3, "달러": 1.0, "USD mn": 1e6, "USD thousands": 1e3, "USD": 1.0}
WEEK53_DAYS = 7 * 53                                   # a fiscal year that ends 371 days after the one before it has 53 weeks


def _col_year(col: str):
    m = re.match(r"^(?:FY|\d[QMH]|[1-4]Q|1H|9M)?(\d{2}|\d{4})[AE]$", col or "")
    if not m:
        return None
    y = int(m.group(1))
    return y if y >= 1000 else 2000 + y


def _facts_10k_ends(root: str, month: int | None):
    """10-K balance sheet dates (`Assets`, instant) in `_raw/companyfacts.json` that sit within 10 days of a month-end of
    the fiscal year-end month, each with the 10-K's own fiscal year number (`fy` of the filing whose latest balance date it
    is). Returns ({date: fiscal year or None}, sorted dates). Empty when there is no companyfacts file or no month."""
    cf = _read_json(os.path.join(root, "_raw", "companyfacts.json")) or {}
    if not isinstance(month, int) or isinstance(month, bool) or not 1 <= month <= 12 or not isinstance(cf, dict):
        return {}, []
    by_accn, ends = {}, set()
    for ns in ("us-gaap", "ifrs-full"):
        for arr in ((((cf.get("facts") or {}).get(ns) or {}).get("Assets") or {}).get("units") or {}).values():
            for x in arr if isinstance(arr, list) else []:
                if not (isinstance(x, dict) and (x.get("form") or "").startswith(("10-K", "20-F", "40-F"))
                        and x.get("end") and "start" not in x):
                    continue
                try:
                    d = datetime.date.fromisoformat(x["end"])
                except (TypeError, ValueError):
                    continue
                for y in (d.year, d.year - 1):
                    last = (datetime.date(y + (month == 12), month % 12 + 1, 1) - datetime.timedelta(days=1))
                    if abs((d - last).days) <= 10:
                        ends.add(d)
                        if x.get("accn"):
                            by_accn.setdefault(x["accn"], []).append((d, x.get("fy")))
    fy = {}
    for xs in by_accn.values():
        d, f = max(xs, key=lambda t: t[0])
        if isinstance(f, int) and not isinstance(f, bool):
            fy.setdefault(d, f)
    return {d: fy.get(d) for d in ends}, sorted(ends)


def _week53_record(root: str, A: dict, P: dict):
    """The 52/53-week record of the source assembly (`_raw/원천_조립.json` 오십삼주), else one made here with the kit's own
    rule (sec_원천.오십삼주) from `_raw/companyfacts.json`. Returns (record, why): why is None for the assembly's record,
    "absent" when the kit rule reads the facts as they are (an assembly made before the kit recorded the year), and
    "mixed" when only the latest run of year ends on one weekday (at least 3 years) reads as 52/53 weeks. Deere's facts
    before fiscal 2017 carry calendar month-ends (2015-10-31, 2016-10-31) next to Sunday year ends, so the weekdays differ;
    assemblies made by older kits record nothing, newer ones record the latest run."""
    src = _read_json(os.path.join(root, "_raw", "원천_조립.json")) or {}
    w = src.get("오십삼주") if isinstance(src, dict) else None
    if isinstance(w, dict):
        return w, None
    month = (A.get("기간") or {}).get("결산월") if isinstance(A, dict) else None
    _fy, ends = _facts_10k_ends(root, month)
    if len(ends) < 2:
        return None, None
    run = []
    for d in reversed(ends):
        if run and d.weekday() != run[-1].weekday():
            break
        run.append(d)
    attrs = P.get("속성") or {}
    cols = [x for x in ((attrs.get(c) or {}).get("실제종료일") for c in (P.get("묶음") or {}).get("FY실적") or [])
            if isinstance(x, str)]

    def facts(ds):
        return {"facts": {"us-gaap": {"Assets": {"units": {"USD": [{"form": "10-K", "end": d.isoformat()} for d in ds]}}}}}
    try:
        if KO_SCRIPTS not in sys.path:
            sys.path.insert(0, KO_SCRIPTS)
        src_mod = importlib.import_module("sec_원천")
        if len({d.weekday() for d in ends}) == 1:
            w = src_mod.오십삼주(facts(ends), month, cols)
            return (w, "absent") if isinstance(w, dict) else (None, None)
        if len(run) < 3:
            return None, None
        w = src_mod.오십삼주(facts(run), month, cols)     # newer kits read the latest run themselves; older kits need it
    except Exception:                                      # noqa: BLE001: a period note only, never blocks the memo
        return None, None
    return (w, "mixed") if isinstance(w, dict) else (None, None)


def _actual_end(col: str, P: dict, hist: list):
    """The 10-K year end of a reported full-year column: its period end when that is in the year-end history, else the
    history date within 10 days of it (the column is dated at the month-end when 가정 기간.회계연도말 is empty)."""
    end = ((P.get("속성") or {}).get(col) or {}).get("실제종료일")
    if not isinstance(end, str):
        return None
    if end in hist:
        return end
    try:
        e = datetime.date.fromisoformat(end)
        near = [h for h in hist if abs((datetime.date.fromisoformat(h) - e).days) <= 10]
    except ValueError:
        return None
    return near[0] if len(near) == 1 else None


def _fiscal_name_line(P: dict, root: str, A: dict | None = None):
    """The kit names a fiscal year column by the year in which that year ends. When the 10-K's own fiscal year number differs
    (sec_원천.py records `회계연도이름차` = column year - company fiscal year), one line maps the names. For a 52/53-week
    company whose last reported year ends off the month-end the column is dated at (Deere fiscal 2025 ended 2025-11-02,
    column FY2025A), one line says which company year the column is and when it ended. None otherwise."""
    src = _read_json(os.path.join(root, "_raw", "원천_조립.json")) or {}
    d = src.get("회계연도이름차")
    at = P.get("자리") or {}
    fy = at.get("FY실적.끝") or ""
    y = _col_year(fy)
    if y is None:
        return None
    ytd = at.get("누계") or ""
    yy = _col_year(ytd)
    if not isinstance(d, int) or isinstance(d, bool) or d == 0:
        w, _why = _week53_record(root, A or {}, P)
        hist = sorted(x for x in ((w or {}).get("이력") or []) if isinstance(x, str))
        end = _actual_end(fy, P, hist) if hist else None
        col_end = ((P.get("속성") or {}).get(fy) or {}).get("실제종료일")
        if not end:
            return None
        names, _ends = _facts_10k_ends(root, ((A or {}).get("기간") or {}).get("결산월"))
        try:
            f = names.get(datetime.date.fromisoformat(end))
        except ValueError:
            f = None
        if f != y:
            return None
        text = (f"- **Fiscal year names**: the model names each fiscal year by the calendar year in which it ends, and the "
                f"company's 10-K uses the same number. `{fy}` is the company's fiscal {f}, which ended {end}")
        if isinstance(col_end, str) and col_end != end:
            text += f" (the model dates the column {col_end})"
        if ytd and ytd != fy and yy is not None:
            text += f", and `{ytd}` falls in the company's fiscal {yy}"
        return text + f". A filing or call that says \"fiscal {f}\" refers to the `{fy}` column."
    text = (f"- **Fiscal year names**: the model names each fiscal year by the calendar year in which it ends, and the company's "
            f"10-K numbers its fiscal years {abs(d)} year{'s' if abs(d) != 1 else ''} {'earlier' if d > 0 else 'later'}. "
            f"`{fy}` is the company's fiscal {y - d}")
    if ytd and ytd != fy and yy is not None:
        text += f", and `{ytd}` falls in the company's fiscal {yy - d}"
    return text + f". A filing or call that says \"fiscal {y - d}\" refers to the `{fy}` column."


def _week53_line(P: dict, root: str, A: dict):
    """For a 52/53-week company (sec_원천.py `오십삼주`, else `_week53_record` here): the reported full years that had 53 weeks,
    from the 10-K year-end history, and the 53-week years the same year-end rule puts in the forecast. None when the company
    does not use a 52/53-week year."""
    w, why = _week53_record(root, A, P)
    if not isinstance(w, dict):
        return None
    hist = sorted(x for x in (w.get("이력") or []) if isinstance(x, str))
    if not hist:
        hist = sorted(x for x in ((A.get("기간") or {}).get("회계연도말") or []) if isinstance(x, str))
    found = []
    for col in (P.get("묶음") or {}).get("FY실적") or []:
        end = _actual_end(col, P, hist)
        if not end:
            continue
        i = hist.index(end)
        if i == 0:
            continue
        try:
            days = (datetime.date.fromisoformat(end) - datetime.date.fromisoformat(hist[i - 1])).days
        except ValueError:
            continue
        if days == WEEK53_DAYS:
            found.append(f"`{col}` (ended {end})")
    ahead = []
    rules = w.get("규칙") or []
    if len(rules) == 1:
        cols = set(P.get("열") or [])
        ahead = [f"`{x['회계연도']}E` (ends {x['끝']})" for x in (w.get("53주") or {}).get(rules[0]) or []
                 if isinstance(x, dict) and f"{x.get('회계연도')}E" in cols]
    if not found and not ahead:
        return None
    parts = []
    if found:
        parts.append(f"reported year{'s' if len(found) > 1 else ''} {', '.join(found)} had 53 weeks, so revenue and costs "
                     "include one extra week and growth into and out of that year is affected")
    if ahead:
        parts.append(f"under the same year-end rule {', '.join(ahead)} will have 53 weeks; the model counts every forecast year "
                     "as 12 months")
    elif not rules:
        parts.append("the 10-K year ends fit neither the nearest-weekday nor the last-weekday rule, so 53-week forecast years "
                     "are not listed; the model counts every forecast year as 12 months")
    if why == "mixed":
        parts.append(f"the source assembly did not record a 52/53-week year because older 10-K balance dates in the XBRL facts "
                     f"are calendar month-ends, so these year ends come from the 10-K balance dates since {hist[0]}")
    elif why == "absent":
        parts.append("the source assembly has no 52/53-week record, so these year ends come from the 10-K balance dates "
                     "in the XBRL facts")
    return "- **52/53-week fiscal year**: " + "; ".join(parts) + "."


def _ytd_acquisition_line(P: dict, root: str, unit_raw: str, unit_en: str):
    """Cash paid for business combinations inside the year-to-date column at the financial data date, as filed
    (`_raw/미국원천.json` 누계, else the year-to-date fact in `_raw/companyfacts.json` with the kit's tags in
    스크립트/미국약정태그.json `누계.사업결합취득`). Says whether the kit's acquisition checks list that column
    (`_raw/거친바퀴.json` 편입크기, a `편입` key of `_raw/원천_조립.json`). None when no such cash is filed."""
    at = P.get("자리") or {}
    ytd = at.get("누계") or ""
    if not ytd or ytd == at.get("FY실적.끝"):
        return None
    F = P.get("재무기준일")
    start = ((P.get("속성") or {}).get(ytd) or {}).get("시작일")
    if not F or not start:
        return None
    try:
        U = importlib.import_module("미국원천읽기")
    except Exception:                                       # noqa: BLE001: a note only
        return None
    near = getattr(U, "허용일", 7)

    def _close(a, b):
        da, db = U.날(a), U.날(b)
        return bool(da and db) and abs((da - db).days) <= near

    amount, basis = None, None
    src = _read_json(os.path.join(root, "_raw", "원천_조립.json")) or {}
    # the source assembly keeps the year-to-date business combination cash as an acquisition candidate
    # (`사업결합.기준일누계`: column, period, tag, value). Read it first; the other files are the fallback.
    cand = ((src.get("사업결합") or {}).get("기준일누계") if isinstance(src.get("사업결합"), dict) else None) or {}
    cv = cand.get("값") if isinstance(cand, dict) else None
    per = cand.get("기간") if isinstance(cand, dict) else None
    from_src = False
    # the source assembly names the column by its sheet letter (G), so the period is matched as well
    if (isinstance(cv, (int, float)) and not isinstance(cv, bool) and cv > 0 and isinstance(per, list) and len(per) == 2
            and (cand.get("열") == ytd or (_close(per[1], F) and _close(per[0], start)))):
        amount, from_src = float(cv), True
        basis = f"filing tag {('%s' % (cand.get('태그') or '?')).split(':')[-1]}, {per[0]} to {per[1]}"
    us = _read_json(os.path.join(root, "_raw", "미국원천.json")) or {}
    acc = us.get("누계") if isinstance(us.get("누계"), dict) else {}
    v = (acc.get("값") or {}).get("사업결합취득") if isinstance(acc.get("값"), dict) else None
    if (amount is None and isinstance(v, (int, float)) and not isinstance(v, bool) and _close(acc.get("끝"), F)
            and _close(acc.get("시작"), start)):
        amount, basis = float(v), "year-to-date cash flow statement"
    if amount is None:
        cf = _read_json(os.path.join(root, "_raw", "companyfacts.json"))
        tags = ((U.설정().get("누계") or {}).get("사업결합취득") or {}) if cf else {}
        for ns in ("us-gaap", "ifrs-full"):
            x = U.누계값(cf, ns, tags.get(ns) or [], F, "USD") if tags.get(ns) else None
            if x and _close(x.get("시작"), start) and isinstance(x.get("값"), (int, float)):
                amount = float(x["값"])
                basis = f"{x.get('양식') or 'filing'} tag {x['태그'].split(':')[-1]}, {x['시작']} to {x['끝']}"
                break
    if not amount or amount <= 0:
        return None
    scale = UNIT_SCALE.get(unit_raw) or UNIT_SCALE.get(unit_en)
    shown = f"{_fmt_num(amount / scale, 1)} {unit_en}" if scale else f"{_fmt_num(amount, 0)} USD"
    listed = False
    rough = _read_json(os.path.join(root, "_raw", "거친바퀴.json")) or {}
    yy = _col_year(ytd)
    for r in rough.get("편입크기") or []:
        if isinstance(r, dict) and (r.get("열") == ytd or ytd in _strings(r.get("근거"))
                                    or (yy is not None and r.get("해") == yy and yy > (_col_year(at.get("FY실적.끝")) or yy))):
            listed = True
    for k, v in src.items():
        if "편입" in ("%s" % k) and any(ytd in s for s in _strings(v)):
            listed = True
    asked = any(isinstance(q, dict) and q.get("편입후보") for q in (src.get("물음") or []))
    if listed:
        tail = "The kit's acquisition check lists this column; read its size note before using year-to-date growth."
    elif from_src:
        share = cand.get("전년매출몫")
        share_txt = (f", {_fmt_num(share * 100, 2)}% of the last full year's revenue"
                     if isinstance(share, (int, float)) and not isinstance(share, bool) else "")
        tail = (f"The kit marks this column as an acquisition candidate ({'a source note and a source question' if asked else 'a source note'}"
                f"{share_txt}) but does not size it. The reviewer decides from the 10-Q business combination note and MD&A "
                "whether it is an acquisition and how much revenue it adds before year-to-date growth is read as organic.")
    else:
        tail = ("The kit's acquisition check does not list this column, so year-to-date growth may include the acquired "
                "business; check the filing before reading it as organic.")
    return (f"- **Acquisition inside `{ytd}`**: cash paid for business combinations in the year-to-date period is {shown} "
            f"({basis}). {tail}")


def _extension_acquisition_line(root: str, unit_raw: str, unit_en: str):
    """Annual acquisition cash that the source assembly read only in a company extension tag of the saved instance
    (`_raw/원천_조립.json` 사업결합.확장태그: year, concept, value, accession). The standard business combination tags
    do not carry it, so the kit's acquisition checks did not see it; A2 raises a source question for the large ones.
    None when the assembly records none."""
    src = _read_json(os.path.join(root, "_raw", "원천_조립.json")) or {}
    rows = (src.get("사업결합") or {}).get("확장태그") if isinstance(src.get("사업결합"), dict) else None
    rows = [r for r in (rows or []) if isinstance(r, dict) and isinstance(r.get("값"), (int, float))
            and not isinstance(r.get("값"), bool)]
    if not rows:
        return None
    scale = UNIT_SCALE.get(unit_raw) or UNIT_SCALE.get(unit_en)
    parts = []
    for r in rows[:6]:
        amt = f"{_fmt_num(r['값'] / scale, 1)} {unit_en}" if scale else f"{_fmt_num(r['값'], 0)} USD"
        parts.append(f"FY{r.get('해')} {('%s' % (r.get('개념') or '?')).split(':')[-1]} {amt}"
                     + (f" ({r['접수번호']})" if r.get("접수번호") and not KO_RE.search("%s" % r["접수번호"]) else ""))
    asked = any(isinstance(q, dict) and q.get("편입후보") and "확장 태그" in ("%s" % q.get("이름") or "")
                for q in (src.get("물음") or []))
    return ("- **Acquisition cash in a company extension tag**: " + "; ".join(parts) + ". The standard business "
            "combination tags do not carry this cash, so the kit's acquisition checks did not see it; the values were not "
            "changed. " + ("A source question asks a person " if asked else "A person should ")
            + "to split off any intangible or other asset purchases the tag also holds, find the acquired company, "
            "acquisition date, consideration and post-acquisition revenue in the 10-K business combination note, and "
            "record the acquisition size for that year's growth, or close the question with the reason it is not an "
            "acquisition.")


def _period_lines(A: dict, P: dict, root: str, unit_raw: str, unit_en: str) -> list:
    out = []
    for line in (_fiscal_name_line(P, root, A), _week53_line(P, root, A), _ytd_acquisition_line(P, root, unit_raw, unit_en),
                 _extension_acquisition_line(root, unit_raw, unit_en)):
        if line:
            out.append(line)
    return out


class ValueFloorStop(Exception):
    """The value floor (`가치점검.하한`, self-check 92, letter gate ㉓) stopped the memo; `items` are its hits."""

    def __init__(self, items):
        super().__init__("value floor")
        self.items = items


_FLOOR_SCEN = {"비관": "Bear", "기준": "Base", "낙관": "Bull"}
_FLOOR_ITEM = {"영업가치": "operating value", "주주가치": "equity value", "주당가치": "value per share"}


def _floor_reason(items) -> str:
    """One English line naming what the value floor stopped."""
    parts = []
    for x in items:
        v = x.get("값")
        shown = "blank" if v is None else ("%.2f" % v if v == v and abs(v) != float("inf") else "not finite")
        parts.append("%s %s %s" % (_FLOOR_SCEN.get(x.get("시"), x.get("시")), _FLOOR_ITEM.get(x.get("항목"), x.get("항목")), shown))
    return ("value floor (self-check 92, letter gate ㉓): %s; a value at or below 0 or blank means the assumptions "
            "do not fit together" % "; ".join(parts))


def build_english_memo(assump_path: str, workbook_path: str | None = None, out_md: str | None = None) -> tuple[str, str]:
    with io.open(assump_path, encoding="utf-8") as f:
        A = json.load(f)

    calc = importlib.import_module("엔진.계산")
    scen_map = [("비관", "Bear"), ("기준", "Base"), ("낙관", "Bull")]
    R = {ko: calc.계산(A, ko) for ko, _ in scen_map}
    # value floor: the same check as self-check 92 and letter gate ㉓ (`가치점검.하한`); a hit stops the memo
    floor = importlib.import_module("가치점검").하한({ko: R[ko].get("요약") for ko, _ in scen_map}, A.get("메타") or {})
    if floor:
        raise ValueFloorStop(floor)

    meta = A.get("메타") or {}
    company = meta.get("회사명") or meta.get("종목명") or "Target Company"
    ticker = meta.get("종목코드") or meta.get("티커") or ""
    val_date = meta.get("평가기준일") or datetime.date.today().isoformat()
    fin_date = meta.get("재무기준일") or val_date
    currency = meta.get("표시통화") or meta.get("통화") or "USD"
    unit_raw = meta.get("금액단위") or meta.get("단위") or "USD mn"
    unit_map = {"백만달러": "USD mn", "천달러": "USD thousands", "달러": "USD", "원": "KRW", "백만원": "KRW mn"}
    unit_en = unit_map.get(unit_raw, unit_raw)
    sym = "$" if currency in ("USD", "달러", "$") else f"{currency} "

    active_ko = (A.get("스위치") or {}).get("적용시나리오") or "기준"
    active_en = dict(scen_map).get(active_ko, "Base")
    Ra = R[active_ko]
    P = Ra["기간"]
    fy_last = P["자리"].get("FY실적.끝") or ""
    fc_end = P["자리"].get("예측.끝") or ""

    # Close price at the valuation date: line 99 of the source block (13. Source_financials) in the valuation-date column,
    # else an older 관측 / 1.요약 entry. Its date is stated only when the evidence matched it to a price file.
    close_px, close_label = _close_price(A, P, val_date)
    if close_px is None:
        obs = A.get("관측") or {}
        for k_cand in ("종가", "평가기준일종가", "주가"):
            if isinstance(obs.get(k_cand), (int, float)):
                close_px = float(obs[k_cand])
                break
    if close_px is None:
        s13 = (Ra.get("1.요약") or {})
        if isinstance(s13.get("현재주가"), (int, float)):
            close_px = float(s13["현재주가"])

    # Narrative block (if written by Claude in English)
    narr = A.get("Narrative") if isinstance(A.get("Narrative"), dict) else {}
    root = os.path.dirname(os.path.abspath(assump_path))
    workbook, wb_note = _find_workbook(workbook_path, root)
    # the reader gets the workbook file, not the kit's folder layout (`짓기/` is the kit's build folder)
    wb_name = os.path.basename(workbook) if workbook else None
    scen_cell = _scenario_cell(workbook, root)

    lines = []
    title_ticker = f" ({ticker})" if ticker else ""
    lines.append(f"# DCF Valuation Memorandum — {company}{title_ticker}")
    lines.append("")
    lines.append(f"- **Valuation Date**: {val_date}  |  **Financial Data Date**: {fin_date}")
    lines.append(f"- **Active Scenario**: {active_en}  |  **Reporting Unit**: {unit_en} (per-share figures in {currency})")
    lines.append(f"- **Companion 18-Sheet Model**: `{wb_name}`" if wb_name else f"- **Companion 18-Sheet Model**: {wb_note}")
    lines.append("")
    lines.append("**Run status**")
    lines.append("")
    lines.extend(_status_lines(A, root, assump_path))
    lines.append("")

    # 1. Executive Summary Table
    sec = _Sections()
    lines.append(sec.head("Scenario Valuation Summary"))
    lines.append("")
    lines.append("| Metric | Bear Case | Base Case | Bull Case |")
    lines.append("|---|---:|---:|---:|")
    vps_row = [f"**{_fmt_num(R[ko]['요약'].get('주당가치'), 2, sym)}**" for ko, _ in scen_map]
    opv_row = [_fmt_num(R[ko]['요약'].get('영업가치'), 1) for ko, _ in scen_map]
    eqv_row = [_fmt_num(R[ko]['요약'].get('주주가치'), 1) for ko, _ in scen_map]
    wacc_row = [_fmt_pct(R[ko]['요약'].get('영구기간WACC'), 2) for ko, _ in scen_map]
    tg_row = [_fmt_pct(R[ko]['요약'].get('영구성장률'), 2) for ko, _ in scen_map]
    opm_row = [_fmt_pct(R[ko]['요약'].get('영구기간영업이익률'), 1) for ko, _ in scen_map]
    roic_row = [_fmt_pct(R[ko]['요약'].get('영구ROIC'), 1) for ko, _ in scen_map]

    lines.append(f"| **Fair Value per Share ({currency})** | {vps_row[0]} | {vps_row[1]} | {vps_row[2]} |")
    if close_px is not None:
        lines.append(f"| Market Close ({close_label}) | {_fmt_num(close_px, 2, sym)} | {_fmt_num(close_px, 2, sym)} | {_fmt_num(close_px, 2, sym)} |")
    lines.append(f"| Operating Value ({unit_en}) | {opv_row[0]} | {opv_row[1]} | {opv_row[2]} |")
    lines.append(f"| Equity Value ({unit_en}) | {eqv_row[0]} | {eqv_row[1]} | {eqv_row[2]} |")
    lines.append(f"| Terminal WACC | {wacc_row[0]} | {wacc_row[1]} | {wacc_row[2]} |")
    lines.append(f"| Terminal Growth Rate (*g*) | {tg_row[0]} | {tg_row[1]} | {tg_row[2]} |")
    lines.append(f"| Terminal Operating Margin | {opm_row[0]} | {opm_row[1]} | {opm_row[2]} |")
    lines.append(f"| Terminal ROIC | {roic_row[0]} | {roic_row[1]} | {roic_row[2]} |")
    lines.append("")

    # 2. Core Thesis & Narrative
    if any(isinstance(v, str) and v.strip() for v in narr.values()):
        lines.append(sec.head("Business Narrative & Key Drivers"))
        lines.append("")
        for key in ("정체성", "한줄", "우위", "그러나", "가격"):
            txt = (narr.get(key) or "").strip()
            if txt and "{" not in txt:
                lines.append(f"- {txt}")
        lines.append("")

    # 3. Value Bridge (Base / Active Case)
    lines.append(sec.head(f"Enterprise-to-Equity Value Bridge ({active_en} Case)"))
    lines.append("")
    s_sum = Ra.get("요약") or {}
    lines.append(f"- **Forecast Horizon**: {_anchor_text(P)} through `{fc_end}`, followed by steady-state terminal period.")
    lines.extend(_period_lines(A, P, root, unit_raw, unit_en))
    lines.append(f"- **Operating Value**: {_fmt_num(s_sum.get('영업가치'), 1)} ({unit_en})")
    lines.append(f"- **Equity Value at Valuation Date**: {_fmt_num(s_sum.get('주주가치'), 1)} ({unit_en})")
    lines.append(f"- **Implied Fair Value per Share**: **{_fmt_num(s_sum.get('주당가치'), 2, sym)}**")
    lines.extend(_bridge_lines(A, Ra, root, unit_en))
    lines.extend(_check_lines(root, unit_en))
    lines.append("")

    # 4. How to Inspect & Stress-Test the Workbook
    lines.append(sec.head("Auditing & Updating Assumptions in Excel"))
    lines.append("")
    if not wb_name:
        lines.append(f"No workbook was found ({wb_note}), so this memo describes no workbook. Build the workbook first, "
                     "then run this script again with `--workbook <path to Company_DCF.xlsx>`.")
        lines.append("")
    else:
        where = (f"Switch cell `{scen_cell}`" if scen_cell else
                 "Switch the `Active scenario` cell under `II. Scenario selection`")
        lines.append(f"Open `{wb_name}` in Microsoft Excel:")
        lines.append("1. **`1. Value_per_share`**: Review the scenario bridge, implied multiples, and key driver summary.")
        lines.append("2. **`12. Assumptions_scenarios`**: Every editable forecast input sits on this single sheet alongside its "
                     "`[Filing]` / `[Calculated]` / `[Observed]` / `[Judgment]` basis. "
                     f"{where} between `Bear`, `Base`, and `Bull` to watch the entire model recalculate.")
        lines.append("3. **`14. Sensitivity` & `15. Checks`**: Inspect two-way WACC/growth/margin grids, Reverse DCF market-implied expectations, and automated integrity/completeness checks.")
        lines.append("")
    lines.append("---")
    lines.append("*Disclaimer: Generated with ADDER (English Edition). This memorandum records how public SEC filings and explicit user assumptions map into discounted cash flows. It does not recommend buying, selling, or holding any security.*")
    lines.append("")

    md_content = "\n".join(lines)
    out_md_path = out_md or os.path.join(os.path.dirname(os.path.abspath(assump_path)), f"Letter_{ticker or company.replace(' ', '_')}.md")
    with io.open(out_md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_content)

    # Simple clean HTML companion
    out_html_path = os.path.splitext(out_md_path)[0] + ".html"
    html_body = (
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
        f"<title>DCF Valuation Memorandum — {html.escape(company)}</title>"
        "<style>body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Georgia,serif;"
        "max-width:860px;margin:40px auto;padding:0 24px;line-height:1.6;color:#1a1e29}"
        "h1,h2{color:#091e5a}table{border-collapse:collapse;width:100%;margin:16px 0}"
        "th{background:#091e5a;color:#fff;padding:8px 12px;text-align:right}"
        "th:first-child,td:first-child{text-align:left}"
        "td{border-bottom:1px solid #cbd5e8;padding:8px 12px;text-align:right}"
        "code{background:#f3f5f9;padding:2px 5px;border-radius:3px}</style></head><body><pre style='white-space:pre-wrap;font-family:inherit'>"
        + html.escape(md_content)
        + "</pre></body></html>\n"
    )
    with io.open(out_html_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(html_body)

    return out_md_path, out_html_path


def _no_value_memo(assump_path: str, out_md: str | None, err, floor=None) -> tuple[str, str]:
    """A short memo when the engine refuses the assumptions (the first pass before the forecast is set): it says that
    no value was computed, how many assumption errors the engine named and how to go on. No Korean text is copied."""
    with io.open(assump_path, encoding="utf-8") as f:
        A = json.load(f)
    meta = A.get("메타") or {}
    company = meta.get("회사명") or meta.get("종목명") or "Target Company"
    ticker = meta.get("종목코드") or meta.get("티커") or ""
    root = os.path.dirname(os.path.abspath(assump_path))
    n = len([ln for ln in ("%s" % err).splitlines() if ln.strip().startswith("- ")])
    try:
        status = [ln for ln in _status_lines(A, root, assump_path) if not KO_RE.search(ln)]
    except Exception:                                       # noqa: BLE001: a note only
        status = []
    if floor:
        what = ["%s %s" % (_FLOOR_SCEN.get(x.get("시"), x.get("시")), _FLOOR_ITEM.get(x.get("항목"), x.get("항목")))
                for x in floor]            # `가치점검.하한` lists them Bear, Base, Bull
        why = ("**No value shown.** The value floor (self-check 92, letter gate ㉓) found a value at or below 0, or blank: "
               + ", ".join(what) + ". Even the bad case should not put the company at zero or less; such a value means the "
               "assumptions do not fit together. So this memo holds no value per share, no scenarios and no workbook. Check "
               "that costs fall in the years revenue is cut, that capital spending moves with revenue, and that debt and the "
               "share count are entered correctly. Then run the chain again and write this memo after it. "
               + NOT_FINISHED + ".")
    else:
        why = ("**No value yet.** The calculation engine cannot compute these assumptions"
               + (f" ({n} assumption errors)" if n else "") + ", so this memo holds no value per share, no scenarios and "
               "no workbook. This is expected on the first pass of the run chain: the template leaves the forecast, the cost "
               "of capital inputs and the cost lines for a person to set. Fill them (README step 10), run the chain again "
               "and write this memo after it. " + NOT_FINISHED + ".")
    lines = [f"# DCF Valuation Memorandum: {company}" + (f" ({ticker})" if ticker else ""), "",
             f"- **Valuation Date**: {meta.get('평가기준일') or 'not set'}  |  **Financial Data Date**: "
             f"{meta.get('재무기준일') or meta.get('평가기준일') or 'not set'}", "",
             why, ""]
    if status:
        lines += ["**Run status**", ""] + status + [""]
    md_content = "\n".join(lines) + "\n"
    out_md_path = out_md or os.path.join(root, f"Letter_{ticker or company.replace(' ', '_')}.md")
    with io.open(out_md_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md_content)
    out_html_path = os.path.splitext(out_md_path)[0] + ".html"
    with io.open(out_html_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>DCF Valuation Memorandum</title></head>"
                "<body><pre style='white-space:pre-wrap'>" + html.escape(md_content) + "</pre></body></html>\n")
    return out_md_path, out_html_path


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Build a 100% English Valuation Memorandum (.md and .html).")
    ap.add_argument("assumptions", help="Path to 가정_<TICKER>.json")
    ap.add_argument("--workbook", default=None, help="Path to finished English .xlsx workbook")
    ap.add_argument("-o", "--out", default=None, help="Output markdown path (default: Letter_<TICKER>.md)")
    args = ap.parse_args(argv)

    try:
        md_p, html_p = build_english_memo(args.assumptions, args.workbook, args.out)
    except ValueFloorStop as e:
        md_p, html_p = _no_value_memo(args.assumptions, args.out, "", floor=e.items)
        print(f"Stopped: {_floor_reason(e.items)}. Memorandum written without values: {md_p} (HTML: {html_p})")
        return 1
    except Exception as e:                                   # noqa: BLE001: only the engine's assumptions error
        if type(e).__name__ != "가정오류":
            raise
        md_p, html_p = _no_value_memo(args.assumptions, args.out, e)
        print(f"English memorandum written without values (the engine cannot compute these assumptions yet): {md_p} "
              f"(HTML: {html_p})")
        return 1
    print(f"English valuation memorandum ready: {md_p} (HTML: {html_p})")
    with io.open(md_p, encoding="utf-8") as f:
        ko = [(i, ln) for i, ln in enumerate(f.read().splitlines(), 1) if KO_RE.search(ln)]
    if ko:      # gate ids, kit file names and the author's own Korean words; listed so a reader-facing memo is checked
        print(f"Korean left in the memo: {len(ko)} lines")
        for i, ln in ko[:12]:
            print(f"  line {i}: {ln[:110]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
