# -*- coding: utf-8 -*-
"""IR 묶음 — 재무기준일 분기의 **최신 실적 IR 자료 전문**과 **컨퍼런스콜 전사 전문**을 회차에 받아 두고, 읽었는지를 장부로 남긴다(1.1.11).

왜 있나. 정기보고서(10-Q · 분기보고서)만 받고 실적 발표 묶음(보도자료 · 주주서한 · 실적 발표자료)과 콜 전사를 전문으로 읽지 않은 채
가정을 세운 회차가 나왔다 — 웹조사 갈래가 콜 전사를 「못 봤다」로 넘기고 제3자 요약 몇 줄만 가져왔는데 어느 관문도 막지 않았다.
회사가 다음 분기 가이던스의 구성(유기 · 인수 몫), 매출총이익률이 오른 까닭, 새 투자 계획을 말하는 자리는 그 묶음과 콜이다.
그래서 (1) A1 바로 뒤에 묶음을 받고 (2) 콜 전사가 전문인지 기계로 판정하고 (3) 본선 · B1 이 읽었다는 표지가 없으면 자체검사 63 이 오류로 막는다.

    python 스크립트/IR묶음.py 받기 --가정 가정.json                 # 미국: SEC 8-K Item 2.02 첨부(EX-99) · 국내: DART 잠정실적 · 기업설명회 공시 목록
    python 스크립트/IR묶음.py 전사 --가정 가정.json --파일 <글.txt> --출처 <URL> [--분기 이번|직전]   # 콜 전사 글을 회차에 넣고 전문 · 요약 판정
    python 스크립트/IR묶음.py 전사 --가정 가정.json --출처 <URL> --글자수 N --화자수 K --질의응답 예     # 사본 없이 — 브라우저로 끝까지 읽고 잰 값
    python 스크립트/IR묶음.py 해당없음 --가정 가정.json --까닭 "…" [--분기 이번]                    # 콜이 없는 회사(까닭 10자 이상)
    python 스크립트/IR묶음.py 읽음 --가정 가정.json --누가 본선|B1 --메모 "…"                        # 묶음 · 전사를 처음부터 끝까지 읽었다
    python 스크립트/IR묶음.py 점검 --가정 가정.json                                                    # 종료 0 = 갖춤 · 1 = 모자람(목록)
    python 스크립트/IR묶음.py 웹받기 --가정 가정.json --주소 <회사 IR 페이지 또는 PDF 주소> [--분기 이번|직전]   # 국내 실적 발표자료 · 콜 자료(공개 IR 페이지)

산출: `_raw/IR묶음.json`(「IR묶음/1」) · 첨부 글은 `_raw/IR/<재무기준일>/`. 콜 전사는 도구가 웹에서 받지 않는다 — 전사 게시처가 자동 요청을
막거나(403) 요약 도구가 전문을 돌려주지 않기 때문이다 — 차단을 우회하는 자동 받기(헤드리스 브라우저 따위)는 쓰지 않는다. 게시처가 일반 받기를
허용하면 글 파일로(`--파일`), 아니면 본선이 브라우저로 전문을 끝까지 읽고 그 자리에서 잰 값으로(`--글자수 · --화자수 · --질의응답`) 넣는다 —
제3자 전사의 사본을 손으로 옮겨 두지 않는다.

웹받기(2026-12-03 넥센타이어 6차 14번: 국내는 DART 공시 목록만 받고 발표자료 PDF 는 B1 이 손으로 받았다). 회사가 자기 IR 페이지에 로그인 없이
거는 실적 발표자료 · 콜 자료 PDF 를 받는다. 주소는 사람이나 갈래가 준다(도구가 검색하지 않는다). 받기 전에 그 호스트의 robots.txt 를 읽어
이 도구의 사용자 에이전트에 금지면 받지 않고, robots 를 읽지 못해도(망 오류) 받지 않는다. 키트가 쓰지 않는 곳(네이버 · 야후 · DART 뷰어 ·
한경컨센서스)은 robots 와 무관하게 받지 않는다. 파일 하나 상한 `웹받기상한MB`, 페이지 하나에서 받는 PDF 상한 `웹받기최대`. 첫 바이트가 `%PDF`
가 아니면 버린다. PDF 주소면 그 파일을, HTML 페이지면 그 페이지의 PDF 고리 가운데 재무기준일 분기 표지(예: 2Q26 · 2026년 2분기)가 이름이나
고리 글에 든 것만 받는다. 표지 든 고리가 없으면 고리 목록만 찍고 받지 않는다. 받은 자료는 `웹자료[]`(출처 · robots 판정 · 해시)로 남고
`받기` 를 다시 돌려도 지워지지 않는다.
주소와 고리는 표준 방식으로 인코딩해 연다(한글 · 빈칸 · 대괄호 · 따옴표). 넘김(3xx)은 같은 호스트(하위 이름 포함, 포트 무관) 안에서만
따라가고 넘긴 곳마다 쓰지 않는 곳 · robots 를 다시 본다. 다른 호스트로 넘기면 받지 않고 그 주소를 직접 주게 한다(2026-12-03 에스원 9차 12번).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import html as _html
import io
import json
import os
import re
import sys
import time

여기 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 여기)

형식 = "IR묶음/1"
전문최소글자 = 12000          # 한 시간 남짓한 실적 콜의 전사는 3만 자 안팎 — 1만 2천 자 밑은 요약이나 발췌로 본다
사용자에이전트 = "DCF-research/1.0 (ADDER kit; IR material fetch)"
웹받기상한MB = 20            # 파일 하나 상한(키트 규칙: 큰 파일을 내려받지 않는다)
웹받기최대 = 3               # IR 페이지 하나에서 받는 PDF 수 상한
안쓰는곳 = ("naver.com", "naver.net", "yahoo.com", "dart.fss.or.kr", "consensus.hankyung.com", "nasdaq.com")   # 키트가 쓰지 않는 곳(리포트출처.md 「쓰지 않는 곳」 · 공통 규칙)
질의표지 = (r"\bOperator\b", r"question[- ]and[- ]answer", r"\bQ&A\b", r"\bAnalyst\b", r"질의응답", r"애널리스트", r"질문")
# 미국시험 9회 새 결함 4(McDonald's · Coca-Cola): `해당없음`(콜 없음)이 받아 둔 보도자료의 콜 문장과 맞대지 않아 「콜 없음」 거짓 기록이 남았다.
#   콜 문장 = 콜 낱말(콜꼴)과 행사 낱말(콜행사꼴)이 한 문장에 있고 부정(콜부정꼴)이 없는 문장. 「future investor conferences and earnings calls」 같은
#   안내 글은 행사 낱말이 없어 세지 않는다
콜꼴 = r"(?i)\b(?:conference\s+call|earnings\s+call|investor\s+call|analyst\s+call|web\s?cast)\b|컨퍼런스\s?콜|콘퍼런스\s?콜|웹캐스트|실적\s?발표회|기업\s?설명회"
# 미국 고침 13회(미국시험 13 새 5, Deere). 8-K Item 7.01 「made available a presentation … in connection with its investor earnings call」 과
#   EX-99.2 「4Q 2026 Earnings Call」 · 「earnings call is scheduled for 9:00 a.m.」 을 콜 문장으로 세지 않아 해당없음(콜 없음)이 받혔다.
#   a.m. · p.m. 뒤 낱말 경계(\b)가 마침표 뒤에서 맞지 않던 것을 고치고, 일정 · 동반 · 분기 이름 꼴을 행사 낱말에 넣는다
콜행사꼴 = (r"(?i)\b(?:host(?:s|ed|ing)?|hold(?:s|ing)?|held|broadcast(?:s|ing)?|live|listen|dial[\s-]?in|join|replay|today|tomorrow|"
         r"ET|CT|PT|EST|EDT|CST|CDT|scheduled|accompanying|conduct(?:s|ed|ing)?|in\s+connection\s+with|made\s+available|"
         r"[1-4]Q\s+(?:FY\s?)?\d{2,4}|Q[1-4]\s+(?:FY\s?)?\d{2,4})\b|\b(?:a\.m\.|p\.m\.)|개최|진행|예정|일시|시간")
콜부정꼴 = (r"(?i)\b(?:no|not|n't|without|neither|nor)\b[^.]{0,40}?(?:conference\s+call|earnings\s+call|call|web\s?cast)|"
         r"\b(?:call|web\s?cast)(?:\s+\w+){0,2}\s+(?:not|no\s+longer)\b|"
         r"(?:콜|웹캐스트|발표회|설명회)[^.。]{0,40}?(?:없|않|미개최|아니)")
# 미국 고침 11회. `해당없음 --콜있음` 까닭 글이 담아야 할 셋(무엇을 못 읽었나 · 전사를 찾은 출처 · 찾은 날짜). 하나라도 없으면 받지 않는다
콜있음못읽음꼴 = (r"(?i)\b(?:transcripts?|recordings?|replay|webcast|audio|prepared\s+remarks)\b|전사|녹취|녹음|다시\s?듣기|웹캐스트|발표\s?자료")
콜있음출처꼴 = (r"(?i)https?://|\bwww\.|\b(?:investor\s+relations|IR\s+(?:site|page|website|events?)|company\s+(?:website|site)|events?\s+(?:page|calendar)|"
          r"8-K|EX-99(?:\.\d)?|exhibit\s+99|press\s+release|earnings\s+release|webcast\s+(?:page|link|site|archive|portal))\b|"
          r"IR\s?(?:사이트|페이지|홈페이지|일정)|홈페이지|누리집|보도자료|공시|웹캐스트\s?(?:주소|페이지|링크)")
콜있음날짜꼴 = (r"(?i)\b\d{4}-\d{1,2}-\d{1,2}\b|\b\d{4}/\d{1,2}/\d{1,2}\b|\b\d{1,2}/\d{1,2}/\d{4}\b|"
          r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}\b|"
          r"\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{4}\b|\d{4}\s*년\s*\d{1,2}\s*월\s*\d{1,2}\s*일|\d{4}\.\s?\d{1,2}\.\s?\d{1,2}")
# 고침 45회. 콜 판정 꼴은 판단값이라 `IR묶음문턱.json` 에 {값, 뜻, 근거} 로 둔다. 위 꼴들은 파일이 없거나 칸의 꼴이 틀릴 때의 기본값이다
문턱파일 = os.path.join(여기, "IR묶음문턱.json")


def _문턱읽기(p=None):
    """`IR묶음문턱.json` 의 콜 판정 꼴. 빈 글이거나 정규식이 깨진 칸은 모듈 기본값으로 둔다(조용히 비지 않는다)."""
    낸 = {"콜꼴": 콜꼴, "콜행사꼴": 콜행사꼴, "콜부정꼴": 콜부정꼴, "콜있음못읽음꼴": 콜있음못읽음꼴, "콜있음출처꼴": 콜있음출처꼴, "콜있음날짜꼴": 콜있음날짜꼴}
    try:
        with io.open(p or 문턱파일, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return 낸
    for k in 낸:
        v = (d.get(k) or {}).get("값") if isinstance(d, dict) and isinstance(d.get(k), dict) else None
        try:
            if isinstance(v, str) and v and re.compile(v):
                낸[k] = v
        except re.error:
            pass
    return 낸


_문턱 = _문턱읽기()
콜꼴, 콜행사꼴, 콜부정꼴 = _문턱["콜꼴"], _문턱["콜행사꼴"], _문턱["콜부정꼴"]
콜있음못읽음꼴, 콜있음출처꼴, 콜있음날짜꼴 = _문턱["콜있음못읽음꼴"], _문턱["콜있음출처꼴"], _문턱["콜있음날짜꼴"]
콜문장최대 = 3            # 첨부 하나에서 적는 콜 문장 수
콜문장글자 = 220          # 콜 문장 하나를 적는 길이


def _읽기(p):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _쓰기(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def _글로(htm):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", htm)
    t = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>", "\n", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = _html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


def _해시(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()[:16]


def 날짜들(가정경로):
    import 기준일인자                                       # noqa: PLC0415
    F = 기준일인자.풀기(None, 가정경로, 기준일인자.재무, 인자="--기준일")
    T = 기준일인자.풀기(None, 가정경로, 기준일인자.평가, 인자="--평가기준일")
    return F, T or F


def 자리(가정경로):
    회차 = os.path.dirname(os.path.abspath(가정경로))
    return 회차, os.path.join(회차, "_raw", "IR묶음.json")


def 시장(회차):
    raw = os.path.join(회차, "_raw")
    if os.path.exists(os.path.join(raw, "submissions.json")):
        return "US"
    if os.path.exists(os.path.join(raw, "dart_기업개황.json")):
        return "KR"
    return None


def 콜문장들(글):
    """글에서 콜 문장[] 을 낸다(앞에서부터 `콜문장최대` 개, `콜문장글자` 자). 콜 낱말 · 행사 낱말이 한 문장에 있고 부정이 없는 문장."""
    낸, 문들 = [], []
    for 문 in re.split(r"(?<=[.!?。])\s+(?=[A-Z\u201c\"(])|\n+", 글 or ""):
        if 문들 and re.search(r"(?i)\b(?:jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec|inc|corp|co|ltd|no|st|mr|ms|dr|a\.m|p\.m|u\.s)\.$", 문들[-1]):
            문들[-1] += " " + 문                                    # 「today, Oct. 27」 · 「7:30 a.m. (Central Time)」 에서 끊지 않는다
        else:
            문들.append(문)
    for 문 in 문들:
        문 = re.sub(r"\s+", " ", 문).strip()
        if re.search(콜꼴, 문) and re.search(콜행사꼴, 문) and not re.search(콜부정꼴, 문) and 문[:콜문장글자] not in 낸:
            낸.append(문[:콜문장글자])
            if len(낸) >= 콜문장최대:
                break
    return 낸


def _파일글(회차, 파일):
    """회차 기준 상대 경로 파일의 글(보도자료 첨부는 곁의 `.txt`). 못 읽으면 None."""
    for q in ([파일 + ".txt", 파일] if not 파일.lower().endswith(".txt") else [파일]):
        p = os.path.join(회차 or "", q)
        if os.path.isfile(p):
            try:
                with io.open(p, encoding="utf-8", errors="ignore") as f:
                    s = f.read()
            except OSError:
                continue
            return s if q.lower().endswith(".txt") else _글로(s)
    return None


def 콜근거(판, 회차=None, 분기="이번", 까닭=None):
    """해당 분기에 콜이 있었다는 근거. 돌려줌 ([{"출처", "문장"}], 맞댄 문서 수). 받아 둔 실적 묶음 첨부(EX-99 · 첨부의 `콜문장`, 없으면 파일 글),
    같은 8-K 본문(`_raw/사이자본거래원문/US/<접수번호>/` 에 받아 둔 것), 웹자료 곁 글, 그리고 까닭 글 자체(「holds a quarterly earnings call」).
    네트워크 0. 회차가 None 이면 현재 폴더 기준 상대 경로로 본다."""
    낸, n = [], 0
    for c in (판 or {}).get("실적묶음") or []:
        if c.get("분기") != 분기:
            continue
        for a in c.get("첨부") or []:
            # 미국 고침 13회. 받을 때 적어 둔 `콜문장` 은 그때의 꼴로 센 것이다. 파일을 읽을 수 있으면 지금 꼴로 다시 센다(Deere EX-99.2)
            글 = _파일글(회차, a["파일"]) if a.get("파일") else None
            문들 = 콜문장들(글) if 글 is not None else a.get("콜문장")
            if 문들 is None:
                continue
            n += 1
            낸 += [{"출처": os.path.basename(a.get("파일") or ""), "문장": x} for x in 문들]
        acc = c.get("accession")
        d = os.path.join(회차 or "", "_raw", "사이자본거래원문", "US", acc) if acc else None
        if d and os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if not re.search(r"(?i)\.html?$", f) or any(os.path.basename(a.get("파일") or "").endswith(f) for a in c.get("첨부") or []):
                    continue
                글 = _파일글(d, f)
                if 글 is None:
                    continue
                n += 1
                낸 += [{"출처": "8-K %s %s" % (acc, f), "문장": x} for x in 콜문장들(글)]
    for w in (판 or {}).get("웹자료") or []:
        if w.get("분기") == 분기 and w.get("파일") and not w.get("분기어긋남"):
            글 = _파일글(회차, w["파일"] + ".txt") if not w["파일"].lower().endswith(".txt") else _파일글(회차, w["파일"])
            if 글 is not None:
                n += 1
                낸 += [{"출처": os.path.basename(w["파일"]), "문장": x} for x in 콜문장들(글)]
    if 까닭:
        낸 += [{"출처": "까닭 글", "문장": x} for x in 콜문장들(까닭)]
    return 낸, n


def _근거글(근거, k=2):
    return " / ".join("%s 「%s」" % (x["출처"], x["문장"]) for x in 근거[:k])


def 전사판정(글):
    """콜 전사 글 → {"상태": 전문|요약, "글자수", "질의응답표지", "화자수", "까닭"}. 전문 = 글자 수 문턱 이상 + 질의응답 표지 + 화자 셋 이상."""
    n = len(re.sub(r"\s", "", 글 or ""))
    표지 = any(re.search(p, 글 or "", re.I) for p in 질의표지)
    화자 = len(set(re.findall(r"(?m)^\s*([A-Z][A-Za-z.'\- ]{2,40}|[가-힣]{2,5})\s*[,:(]", 글 or "")))
    까닭 = []
    if n < 전문최소글자:
        까닭.append("글자 %d < %d" % (n, 전문최소글자))
    if not 표지:
        까닭.append("질의응답 표지 없음")
    if 화자 < 3:
        까닭.append("화자 %d < 3" % 화자)
    return {"상태": "전문" if not 까닭 else "요약", "글자수": n, "질의응답표지": 표지, "화자수": 화자, "까닭": " · ".join(까닭) or None}


# ── 미국: SEC 8-K Item 2.02(Results of Operations) 첨부 ─────────────────────────
def 실적8K고르기(sub, F, T):
    """submissions → 재무기준일 분기의 실적 8-K(이번)와 그 앞 분기의 실적 8-K(직전). Item 2.02 가 있는 8-K · 해외 발행사는 6-K(실적 첨부는 sec_fetch 가 고른다).
    이번 = 제출일이 F 뒤 ~ T 이하인 2.02 가운데 가장 늦은 것(없으면 F − 10일 ~ T) · 직전 = 이번보다 앞 2.02 가운데 가장 늦은 것."""
    r = (sub.get("filings") or {}).get("recent") or {}
    행 = []
    for i, form in enumerate(r.get("form") or []):
        items = (r.get("items") or [""] * len(r["form"]))[i] or ""
        if form in ("8-K", "8-K/A") and "2.02" in items:
            행.append({"양식": form, "제출일": r["filingDate"][i], "accession": r["accessionNumber"][i], "items": items,
                      "문서": r["primaryDocument"][i]})
    행.sort(key=lambda x: x["제출일"])
    f, t = datetime.date.fromisoformat(F), datetime.date.fromisoformat(T)
    이번후보 = [x for x in 행 if f < datetime.date.fromisoformat(x["제출일"]) <= t] or \
             [x for x in 행 if f - datetime.timedelta(days=10) <= datetime.date.fromisoformat(x["제출일"]) <= t]
    이번 = 이번후보[-1] if 이번후보 else None
    앞 = [x for x in 행 if (not 이번) or x["제출일"] < 이번["제출일"]]
    return 이번, (앞[-1] if 앞 else None)


def _첨부형식들(글):
    """접수 묶음의 `<접수번호>-index-headers.html` 글을 [(파일 이름, TYPE)] 로 읽는다. 못 읽으면 []. 사이자본거래.py 의 같은 이름 함수와 같은 읽기."""
    글 = _html.unescape(글 or "")
    낸 = []
    for 덩 in re.split(r"<DOCUMENT>", 글)[1:]:
        t = re.search(r"<TYPE>\s*([^\s<]+)", 덩)
        n = re.search(r"<FILENAME>\s*([^\s<]+)", 덩)
        if t and n:
            낸.append((n.group(1).strip(), t.group(1).strip()))
    return 낸


def _종류(이름, 글, 형식=None):
    """첨부 이름이 먼저 · 글은 그다음(보도자료가 주주서한을 언급해도 주주서한으로 가르지 않는다). 형식 = 첨부 TYPE(EX-99.1 따위)."""
    n = 이름.lower()
    if re.search(r"sharehold|letter", n):
        return "주주서한"
    if re.search(r"present|slide|deck", n):
        return "발표자료"
    s = 글[:4000].lower()
    if "dear fellow shareholders" in s or "dear shareholders" in s:
        return "주주서한"
    if re.search(r"ex\w{0,3}99[-_.]?0?1", n) or re.match(r"(?i)EX-99\.0?1$", 형식 or "") or re.search(r"reports? .{0,60}(quarter|results)", s):
        return "보도자료"
    return "기타"


def 미국받기(회차, F, T, 판):
    import sec_fetch as S                                     # noqa: PLC0415
    S._머리()
    raw = os.path.join(회차, "_raw")
    sub = _읽기(os.path.join(raw, "submissions.json"))
    if not sub:
        판["경보"].append("submissions.json 이 없다 — sec_fetch.py 를 먼저 돌린다")
        return
    cik = int(sub.get("cik") or 0)
    이번, 직전 = 실적8K고르기(sub, F, T)
    if not 이번:
        판["경보"].append("재무기준일 %s 뒤 ~ 평가기준일 %s 에 Item 2.02(실적) 8-K 가 없다 — 실적 발표가 10-Q 와 함께만 나왔거나 아직 없다. "
                         "회사 IR 사이트의 실적 자료를 본선이 받아 `읽음` 메모에 적는다" % (F, T))
    폴더 = os.path.join(raw, "IR", F)
    os.makedirs(폴더, exist_ok=True)
    for 역, 행 in (("이번", 이번), ("직전", 직전)):
        if not 행:
            continue
        acc = 행["accession"].replace("-", "")
        r = S.get("https://www.sec.gov/Archives/edgar/data/%d/%s/index.json" % (cik, acc), S.HEAD)
        time.sleep(0.3)
        칸 = {"분기": 역, "양식": 행["양식"], "제출일": 행["제출일"], "accession": 행["accession"], "items": 행["items"], "첨부": []}
        if r is None:
            칸["경보"] = "목록 못 받음"
            판["실적묶음"].append(칸)
            continue
        이름들 = [x.get("name") for x in ((r.json().get("directory") or {}).get("item") or [])]
        # 2026-12-05 미국시험 6회 새 결함 2(Starbucks EX-99.1 sbux-09272026xearningsrele.htm). 첨부 TYPE 으로 먼저 고르고 이름 꼴은 대체로 둔다
        r3 = S.get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s-index-headers.html" % (cik, acc, 행["accession"]), S.HEAD)
        time.sleep(0.3)
        형식 = dict(_첨부형식들(r3.text)) if r3 is not None else {}
        if not 형식:
            칸["경보"] = "첨부 TYPE 목록(index-headers)을 못 받아 파일 이름 꼴로만 골랐다"
        첨부 = [n for n in 이름들 if n and not re.match(r"\d{10}-\d{2}-\d{6}", n) and re.search(r"(?i)\.(htm|html|pdf|txt)$", n)
                and (re.match(r"(?i)EX-99", 형식.get(n) or "")
                     or re.search(r"(?i)ex[\w\-]{0,5}99|sharehold|letter|present|slide|deck", n))]   # 1.1.12: 「ex-991」 따위 하이픈 이름
        첨부.sort(key=lambda n: 0 if re.match(r"(?i)EX-99", 형식.get(n) or "") else 1)               # TYPE 이 맞는 것이 상한에서 잘리지 않게
        for n in 첨부[:6]:
            r2 = S.get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, acc, n), S.HEAD)
            time.sleep(0.3)
            if r2 is None:
                continue
            저장 = os.path.join(폴더, "%s_%s_%s" % (역, 행["제출일"].replace("-", ""), n))
            with io.open(저장, "wb") as f:
                f.write(r2.content)
            if n.lower().endswith(".pdf"):
                try:
                    import pymupdf                            # noqa: PLC0415
                    글 = "\n".join(p.get_text() for p in pymupdf.open(저장))
                except Exception:                             # noqa: BLE001
                    글 = ""
            else:
                글 = _글로(r2.text)
            with io.open(저장 + ".txt", "w", encoding="utf-8") as f:
                f.write(글)
            웹캐스트 = sorted(set(re.findall(r"https?://(?:ir|investor|investors)\.[A-Za-z0-9.\-/]+", 글)))[:3]
            칸["첨부"].append({"파일": os.path.relpath(저장, 회차).replace("\\", "/"), "종류": _종류(n, 글, 형식.get(n)), "글자수": len(글),
                             "해시": _해시(r2.content), "웹캐스트": 웹캐스트, "형식": 형식.get(n), "콜문장": 콜문장들(글)})
        판["실적묶음"].append(칸)


# ── 국내: DART 잠정실적 · 기업설명회 ────────────────────────────────────────
def 국내받기(회차, F, T, 판):
    raw = os.path.join(회차, "_raw")
    개 = _읽기(os.path.join(raw, "dart_기업개황.json")) or {}
    고유 = 개.get("corp_code")
    if not 고유:
        판["경보"].append("dart_기업개황.json 의 고유번호가 없다 — dart_fetch.py 를 먼저 돌린다")
        return
    import dart_fetch as DF                                    # noqa: PLC0415
    # 결함 36(다). 조회 창은 재무기준일 100일 앞과 평가기준일 1년 앞 가운데 이른 날부터. 1년에 기업설명회 · 잠정실적 공시가 0건이면
    #   그 자체가 「IR 행사 없음」 의 공시 근거다(KIND 공정공시 「기업설명회(IR)개최」 · 「영업(잠정)실적(공정공시)」 은 OpenDART 거래소공시 I 로 온다)
    시작일 = min(datetime.date.fromisoformat(F) - datetime.timedelta(days=100), datetime.date.fromisoformat(T) - datetime.timedelta(days=365))
    시작 = 시작일.strftime("%Y%m%d")
    끝 = datetime.date.fromisoformat(T).strftime("%Y%m%d")
    줄 = []
    조회 = {"시작": 시작일.isoformat(), "끝": T, "종류": ["I", "E"], "실패": [], "건수": 0, "출처": "OpenDART list.json"}
    for 종류 in ("I", "E"):
        try:
            j = DF._get("list.json", corp_code=고유, bgn_de=시작, end_de=끝, pblntf_ty=종류, page_no=1, page_count=100).json()
        except Exception as e:                                # noqa: BLE001
            판["경보"].append("DART list.json(%s) 실패 — %s" % (종류, e))
            조회["실패"].append(종류)
            continue
        if ("%s" % j.get("status", "000")) not in ("000", "013"):     # 013 = 조회된 자료 없음
            조회["실패"].append(종류)
            판["경보"].append("DART list.json(%s) 상태 %s %s" % (종류, j.get("status"), j.get("message", "")))
            continue
        if int(j.get("total_page") or 1) > 1:
            조회["실패"].append(종류)                          # 첫 쪽만 봤다. 0건 확인으로 쓰지 않는다
        for it in j.get("list") or []:
            nm = it.get("report_nm") or ""
            if re.search(r"잠정\)?실적|기업설명회|IR\)?\s*개최|실적발표", nm):
                줄.append({"보고서": nm.strip(), "접수일": it.get("rcept_dt"), "접수번호": it.get("rcept_no"),
                          "주소": "https://dart.fss.or.kr/dsaf001/main.do?rcpNo=%s" % it.get("rcept_no")})
    조회["건수"] = len(줄)
    판["IR공시조회"] = 조회
    줄.sort(key=lambda x: x["접수일"] or "")
    f = F.replace("-", "")
    이번 = [x for x in 줄 if (x["접수일"] or "") > f]
    # 12차 코웨이 M6. 조회 끝은 평가기준일이다. 평가기준일이 재무기준일 뒤가 아니면(F = T) 재무기준일 분기의 실적 발표는 늘 창 밖(평가기준일 뒤)이다.
    # 그때 「이번」 이 빈 것은 결함이 아니다. 경보 대신 「창밖」 표지를 단다(평가기준일에 알 수 없는 발표를 받으라고 하지 않는다)
    창밖 = T <= F
    판["실적묶음"].append(dict({"분기": "이번", "공시": 이번, "첨부": []},
                             **({"창밖": "평가기준일 %s 이 재무기준일 %s 뒤가 아니라 그 분기 실적 발표는 조회 창 밖(평가기준일 뒤)이다. 평가기준일에 알 수 없는 정보라 받지 않는다. "
                                        "평가기준일에 쓸 수 있는 최신 발표는 「직전」 묶음이다" % (T, F)} if 창밖 and not 이번 else {})))
    # 12차 코웨이 Q15. 「직전」 은 직전 분기 발표만(직전 분기말 뒤 ~ 재무기준일). 1년 창의 나머지는 「앞」 에 건수로만 둔다(0건 확인 근거는 IR공시조회)
    p = 직전분기말(F).replace("-", "")
    직전 = [x for x in 줄 if p < (x["접수일"] or "") <= f]
    앞 = [x for x in 줄 if (x["접수일"] or "") <= p]
    판["실적묶음"].append(dict({"분기": "직전", "공시": 직전, "첨부": []}, **({"앞건수": len(앞), "앞뜻": "직전 분기말 %s 이전 공시(조회 창 안, 직전 묶음에 넣지 않음)" % 직전분기말(F)} if 앞 else {})))
    if not 줄 and not 조회["실패"]:
        판["안내"].append("%s ~ %s OpenDART 거래소 · 기타공시에 잠정실적 · 기업설명회 공시가 0건이다. 컨퍼런스콜 · IR 행사가 없는 회사면 "
                         "`해당없음 --까닭` 에 이 조회(기간 · 0건)를 출처로 적는다" % (시작일.isoformat(), T))
    if 창밖 and not 이번:
        판["안내"].append("재무기준일 = 평가기준일(%s)이라 이번 분기 실적 발표는 평가기준일 뒤다(창 밖). 직전 분기 발표 %d건이 평가기준일에 쓸 수 있는 최신 IR 이다" % (F, len(직전)))
    elif not 이번 and (줄 or 조회["실패"]):
        판["경보"].append("재무기준일 뒤 잠정실적 · 기업설명회 공시가 없다 — 회사 IR 페이지 · KIND 의 실적 발표자료를 본선이 받아 `읽음` 메모에 적는다")
    판["안내"].append("국내 실적 발표자료(기업설명회 첨부 PDF)는 KIND · 회사 IR 페이지에 있다. 회사 IR 페이지 주소로 "
                     "`IR묶음.py 웹받기 --주소 <IR 페이지 또는 PDF>` 를 돌리면 robots 를 확인하고 `_raw/IR/<재무기준일>/` 에 받는다. 읽고 `읽음` 으로 적는다")


def 받기(가정경로):
    F, T = 날짜들(가정경로)
    회차, p = 자리(가정경로)
    옛 = _읽기(p) or {}
    판 = {"형식": 형식, "시장": 시장(회차), "재무기준일": F, "평가기준일": T, "조회일": datetime.date.today().isoformat(),
         "실적묶음": [], "콜전사": 옛.get("콜전사") or [], "읽음": 옛.get("읽음") or [], "웹자료": 옛.get("웹자료") or [], "경보": [], "안내": []}
    if 판["시장"] == "US":
        미국받기(회차, F, T, 판)
    elif 판["시장"] == "KR":
        국내받기(회차, F, T, 판)
    else:
        판["경보"].append("시장을 모른다 — sec_fetch.py(미국) · dart_fetch.py(국내)를 먼저 돌린다")
    if not any(c.get("분기") == "이번" for c in 판["콜전사"]):
        판["안내"].append("콜 전사는 도구가 받지 않는다 — 본선이 브라우저로 이번 · 직전 분기 전사 전문을 열어 글로 저장하고 "
                         "`IR묶음.py 전사 --파일 … --출처 …` 로 넣는다(요약 · 기사 · 검색 요약은 전문이 아니다). 콜이 없으면 `해당없음 --까닭`")
    _쓰기(p, 판)
    return 판


def 분기표지(F):
    """재무기준일에서 그 분기 발표자료 이름에 흔히 붙는 표지 정규식(2Q26 · 2Q 2026 · 2026년 2분기 · 26년 2분기 · 1H26 · 2026 반기)."""
    d = datetime.date.fromisoformat(F)
    y, q = d.year, (d.month - 1) // 3 + 1
    yy = y % 100
    # 11차 제일 11번: 「1Q26_IR.pdf」 처럼 밑줄이 붙으면 \b 가 서지 않아 표지를 못 물었다. 뒤에 숫자만 없으면 된다
    조각 = [r"%dQ\s*'?(%d|%02d)(?!\d)" % (q, y, yy), r"(%d|%02d)\s*[.\-_]?\s*%dQ" % (y, yy, q), r"(%d|%02d)\s*년\s*%d\s*분기" % (y, yy, q),
           r"Q%d\s*'?(%d|%02d)" % (q, y, yy)]
    if q == 2:
        조각 += [r"1H\s*'?(%d|%02d)(?!\d)" % (y, yy), r"(%d|%02d)\s*년?\s*(상)?반기" % (y, yy)]
    if q == 4:
        조각 += [r"4Q\s*'?(%d|%02d)" % (y, yy), r"FY\s*'?(%d|%02d)" % (y, yy), r"(%d|%02d)\s*년\s*(연간|결산)" % (y, yy)]
    return re.compile("|".join("(?:%s)" % x for x in 조각), re.I)


def 직전분기말(F):
    """재무기준일 F 의 바로 앞 분기말(2026-06-30 이면 2026-03-31)."""
    d = datetime.date.fromisoformat(F)
    q = (d.month - 1) // 3 + 1
    y, q = (d.year, q - 1) if q > 1 else (d.year - 1, 4)
    끝 = datetime.date(y, q * 3, 1)
    다음 = datetime.date(y + (끝.month == 12), 끝.month % 12 + 1, 1)
    return (다음 - datetime.timedelta(days=1)).isoformat()


def 파일분기(F, 이름, 본문=""):
    """받은 자료가 어느 분기 것인가. 돌려주는 것: 「이번」 · 「직전」 · 「모름」. 파일 이름 · 고리 글의 분기 표지를 먼저 보고, 없으면 본문 앞쪽에서
    두 분기 표지가 걸린 수를 견준다(2026-12-03 제일기획 11차 11번: `--분기 직전` 으로 이번 분기 발표자료를 받아 「직전」 딱지가 붙었다)."""
    이번, 직전 = 분기표지(F), 분기표지(직전분기말(F))
    a, b = bool(이번.search(이름 or "")), bool(직전.search(이름 or ""))
    if a != b:
        return "이번" if a else "직전"
    앞 = (본문 or "")[:3000]
    na, nb = len(이번.findall(앞)), len(직전.findall(앞))
    if na != nb:
        return "이번" if na > nb else "직전"
    return "모름"


def _안쓰는곳인가(호스트):
    h = (호스트 or "").lower()
    return next((x for x in 안쓰는곳 if h == x or h.endswith("." + x)), None)


def _주소다듬기(주소):
    """주소를 표준 꼴로 인코딩한다(2026-12-03 에스원 9차 12번: IR 페이지의 PDF 고리에 한글 · 빈칸 · 대괄호 · 따옴표가 그대로 있어 InvalidURL).
    경로 · 질의의 예약 밖 글자만 %인코딩하고 이미 인코딩된 %XX 는 그대로 둔다. 한글 호스트는 IDNA 로. 조각(#)은 버린다."""
    import urllib.parse as up                                  # noqa: PLC0415
    u = up.urlsplit((주소 or "").strip())
    호스트 = u.hostname or ""
    try:
        호스트.encode("ascii")
    except UnicodeEncodeError:
        호스트 = 호스트.encode("idna").decode("ascii")
    if ":" in 호스트:
        호스트 = "[%s]" % 호스트
    넷 = 호스트 + (":%d" % u.port if u.port else "")

    def _q(x, 안전):
        y = up.quote(x, safe=안전)
        return re.sub(r"%(?![0-9A-Fa-f]{2})", "%25", y)
    경로 = _q(u.path, "/%:@!$&()*+,;=-._~")
    질의 = _q(u.query, "=&%/:@!$()*+,;?-._~")
    return up.urlunsplit((u.scheme, 넷, 경로, 질의, ""))


def _같은호스트(갑, 을):
    """넘김을 따라가도 되는 호스트인가. 포트는 보지 않는다. 같은 호스트이거나 한쪽이 다른 쪽(앞 www. 뗀 것)의 하위 이름이면 같다
    (예: s1.co.kr 에서 invest.s1.co.kr:1447). 그 밖의 호스트로 넘기면 따라가지 않고 그 주소를 --주소 로 직접 주게 한다."""
    a = (갑 or "").lower().rstrip(".")
    b = (을 or "").lower().rstrip(".")
    a = a[4:] if a.startswith("www.") else a
    b = b[4:] if b.startswith("www.") else b
    return bool(a and b) and (a == b or a.endswith("." + b) or b.endswith("." + a))


def _열기(주소, timeout):
    """한 번 연다. 넘김(3xx)은 따라가지 않고 HTTPError 로 돌려준다(넘김마다 호스트 · robots 를 다시 보기 위해). 시험에서 이 함수를 바꿔 끼운다."""
    import urllib.request as ur                                # noqa: PLC0415

    class 안넘김(ur.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):                   # noqa: ANN002, ANN003
            return None
    return ur.build_opener(안넘김).open(ur.Request(주소, headers={"User-Agent": 사용자에이전트}), timeout=timeout)


넘김최대 = 5                  # 넘김(3xx)을 따라가는 횟수 상한


def _넘김주소(e, 지금):
    """3xx 응답의 Location 을 절대 주소로 바꿔 인코딩한다. 헤더가 latin-1 로 풀린 UTF-8 이면 되돌린다."""
    import urllib.parse as up                                  # noqa: PLC0415
    loc = (e.headers.get("Location") or e.headers.get("URI") or "") if e.headers is not None else ""
    try:
        loc = loc.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return _주소다듬기(up.urljoin(지금, loc)) if loc else ""


def robots판정(주소):
    """돌려주는 것: (허용 bool, 글). robots.txt 를 읽어 이 도구의 사용자 에이전트로 그 경로를 받아도 되는지. 401 · 403 은 전부 금지, 그 밖의 4xx(없음)는 허용,
    망 오류 · 5xx 는 「확인 못 함」 으로 받지 않는다. robots.txt 자체의 넘김은 같은 호스트 안에서만 따라간다."""
    import urllib.parse as up                                  # noqa: PLC0415
    import urllib.error as ue                                  # noqa: PLC0415
    from urllib import robotparser                             # noqa: PLC0415
    주소 = _주소다듬기(주소)
    u = up.urlsplit(주소)
    로봇 = "%s://%s/robots.txt" % (u.scheme, u.netloc)
    rp = robotparser.RobotFileParser()
    try:
        for _ in range(넘김최대 + 1):
            try:
                r = _열기(로봇, 20)
                break
            except ue.HTTPError as e:
                if e.code in (301, 302, 303, 307, 308):
                    다음 = _넘김주소(e, 로봇)
                    if not 다음 or not _같은호스트(u.hostname, up.urlsplit(다음).hostname):
                        return False, "robots.txt 가 다른 호스트로 넘김(%s · 받지 않음)" % (다음 or "주소 없음")
                    로봇 = 다음
                    continue
                raise
        else:
            return False, "robots.txt 넘김이 %d번을 넘음(받지 않음)" % 넘김최대
        rp.parse(r.read().decode("utf-8", "ignore").splitlines())
    except ue.HTTPError as e:
        if e.code in (401, 403):
            return False, "robots.txt %d(전부 금지로 읽음)" % e.code
        if 400 <= e.code < 500:
            return True, "robots.txt 없음(%d) · 금지 없음" % e.code
        return False, "robots.txt 응답 %d(확인 못 함 · 받지 않음)" % e.code
    except Exception as e:                                     # noqa: BLE001
        return False, "robots.txt 를 읽지 못함(%s · 받지 않음)" % type(e).__name__
    ok = rp.can_fetch(사용자에이전트, 주소)
    return ok, "robots.txt %s" % ("금지 없음" if ok else "이 경로 금지")


def _받기한번(주소, 상한MB, 로봇글=None):
    """돌려주는 것: (바이트, 내용종류, 마지막 주소, robots 글). 상한을 넘으면 멈춘다. 주소는 인코딩해 연다.
    넘김(3xx)은 넘김최대 번까지 따라가되 넘긴 곳마다 쓰지 않는 곳 · 같은 호스트 · robots 를 다시 본다(2026-12-03 에스원 9차 12번:
    s1.co.kr 이 invest.s1.co.kr:1447 로 302). 어기면 ValueError."""
    import urllib.parse as up                                  # noqa: PLC0415
    import urllib.error as ue                                  # noqa: PLC0415
    지금 = _주소다듬기(주소)
    처음호스트 = up.urlsplit(지금).hostname
    for _ in range(넘김최대 + 1):
        try:
            r = _열기(지금, 60)
            break
        except ue.HTTPError as e:
            if e.code not in (301, 302, 303, 307, 308):
                raise
            다음 = _넘김주소(e, 지금)
            nu = up.urlsplit(다음) if 다음 else None
            if not nu or nu.scheme not in ("http", "https") or not nu.netloc:
                raise ValueError("넘김 주소가 http(s) 가 아님(%s)" % (다음 or "없음"))
            if _안쓰는곳인가(nu.hostname):
                raise ValueError("넘김 곳이 키트가 쓰지 않는 곳(%s)" % 다음)
            if not _같은호스트(처음호스트, nu.hostname):
                raise ValueError("다른 호스트로 넘김(%s). 그 주소를 --주소 로 직접 준다" % 다음)
            ok, 글 = robots판정(다음)
            if not ok:
                raise ValueError("넘김 곳 %s (%s)" % (글, 다음))
            로봇글 = "%s · 넘김 %s %s" % (로봇글, nu.netloc, 글) if 로봇글 else 글
            지금 = 다음
    else:
        raise ValueError("넘김이 %d번을 넘음" % 넘김최대)
    길이 = r.headers.get("Content-Length")
    if 길이 and 길이.isdigit() and int(길이) > 상한MB * 1024 * 1024:
        raise ValueError("파일 %.1fMB > 상한 %dMB" % (int(길이) / 1048576, 상한MB))
    b = r.read(상한MB * 1024 * 1024 + 1)
    if len(b) > 상한MB * 1024 * 1024:
        raise ValueError("파일이 상한 %dMB 를 넘음" % 상한MB)
    return b, (r.headers.get("Content-Type") or "").lower(), 지금, 로봇글


def 웹받기(가정경로, 주소, 분기="이번", 상한MB=웹받기상한MB, 최대=웹받기최대):
    """회사 공개 IR 페이지(또는 PDF 주소)에서 실적 발표자료 PDF 를 받는다. 돌려주는 것: (받은 칸 목록, 알림 목록)."""
    import urllib.parse as up                                  # noqa: PLC0415
    F, _ = 날짜들(가정경로)
    회차, p = 자리(가정경로)
    판 = _읽기(p) or 받기(가정경로)
    알림, 받은 = [], []
    u = up.urlsplit(주소)
    if u.scheme not in ("http", "https") or not u.netloc:
        return [], ["주소가 http(s) 가 아니다: %s" % 주소]
    걸린 = _안쓰는곳인가(u.hostname)
    if 걸린:
        return [], ["%s 는 키트가 쓰지 않는 곳이다(%s). 회사 자체 IR 페이지 주소를 준다" % (u.hostname, 걸린)]
    ok, 글 = robots판정(주소)
    if not ok:
        return [], ["받지 않음: %s (%s)" % (글, 주소)]
    try:
        b, 종류, 주소, 글 = _받기한번(주소, 상한MB, 글)
    except Exception as e:                                     # noqa: BLE001
        return [], ["받기 실패(%s%s): %s" % (type(e).__name__, (" · %s" % e) if isinstance(e, ValueError) else "", 주소)]
    u = up.urlsplit(주소)                                     # 넘김 뒤 주소(고리를 이 주소 기준으로 푼다)
    고리들 = []
    if b[:4] == b"%PDF":
        고리들 = [(주소, os.path.basename(up.unquote(u.path)) or "자료.pdf", b, 글)]
    else:
        본문 = b.decode("utf-8", "ignore")
        표지 = 분기표지(F if 분기 == "이번" else 직전분기말(F))      # 11차 제일 11번: 직전이면 직전 분기 표지로 고리를 고른다
        후보 = []
        for m in re.finditer(r'(?is)<a\b[^>]*?href\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s>]+))[^>]*>(.*?)</a>', 본문):   # 따옴표 종류별(고리 안의 다른 따옴표를 끝으로 읽지 않게)
            href, 고리글 = (m.group(1) or m.group(2) or m.group(3) or "").strip(), _글로(m.group(4))
            절대 = _주소다듬기(up.urljoin(주소, _html.unescape(href)))
            if not re.search(r"(?i)\.pdf(\?|$)|download|file", 절대):
                continue
            후보.append((절대, 고리글))
        맞음 = [(x, t) for x, t in 후보 if 표지.search(t) or 표지.search(up.unquote(x))]
        if not 맞음:
            return [], ["PDF 를 받지 않음: 페이지의 고리 %d개 가운데 재무기준일 분기 표지(%s)가 든 것이 없다. 받을 PDF 주소를 --주소 로 준다. 고리: %s"
                        % (len(후보), F, " / ".join("%s(%s)" % (t[:30], x) for x, t in 후보[:8]) or "없음")]
        for x, t in 맞음[:최대]:
            xu = up.urlsplit(x)
            if _안쓰는곳인가(xu.hostname):
                알림.append("건너뜀(쓰지 않는 곳): %s" % x)
                continue
            ok2, 글2 = robots판정(x)                         # 고리마다 그 경로로 다시 본다(같은 호스트여도 경로 금지가 있을 수 있다)
            if not ok2:
                알림.append("받지 않음: %s (%s)" % (글2, x))
                continue
            try:
                b2, _, x, 글2 = _받기한번(x, 상한MB, 글2)
            except Exception as e:                             # noqa: BLE001
                알림.append("받기 실패(%s%s): %s" % (type(e).__name__, (" · %s" % e) if isinstance(e, ValueError) else "", x))
                continue
            if b2[:4] != b"%PDF":
                알림.append("PDF 가 아니라 버림(첫 바이트): %s" % x)
                continue
            고리들.append((x, (t or os.path.basename(up.unquote(xu.path)))[:60], b2, 글2))
            time.sleep(1.0)
        if len(맞음) > 최대:
            알림.append("표지 든 고리 %d개 가운데 %d개만 받음(상한 웹받기최대)" % (len(맞음), 최대))
    폴더 = os.path.join(회차, "_raw", "IR", F)
    os.makedirs(폴더, exist_ok=True)
    for x, 이름, 바, 로봇글 in 고리들:
        해 = _해시(바)
        안전 = re.sub(r"[^0-9A-Za-z가-힣._\-]+", "_", 이름)[:60] or "자료"
        if not 안전.lower().endswith(".pdf"):
            안전 += ".pdf"
        저장 = os.path.join(폴더, "%s_웹_%s_%s" % (분기, 해[:8], 안전))
        with io.open(저장, "wb") as f:
            f.write(바)
        try:
            import pdf글                                        # noqa: PLC0415
            _뽑 = pdf글.뽑기(저장)
            본, 판정글 = _뽑.get("글") or "", _뽑.get("판정") or "본문 못 읽음"
        except Exception:                                      # noqa: BLE001
            본, 판정글 = "", "본문 못 읽음"
        with io.open(저장 + ".txt", "w", encoding="utf-8") as f:
            f.write(본 or "")
        칸 = {"분기": 분기, "파일": os.path.relpath(저장, 회차).replace("\\", "/"), "출처": x, "받은날": datetime.date.today().isoformat(),
             "robots": 로봇글, "해시": 해, "글자수": len(본 or ""), "글판정": 판정글, "종류": _종류(os.path.basename(x), 본 or "")}
        # 딱지(--분기)를 파일의 분기 표지와 대조한다. 어긋나면 딱지는 사람이 준 그대로 두고 표지를 단다(점검이 경보로 올린다)
        칸["파일분기"] = 파일분기(F, "%s %s" % (이름, up.unquote(x)), 본 or "")
        if 칸["파일분기"] not in ("모름", 분기):
            칸["분기어긋남"] = "딱지 「%s」 인데 파일의 분기 표지는 「%s」 분기다(재무기준일 %s)" % (분기, 칸["파일분기"], F)
            알림.append("경보. %s: %s. 딱지가 맞는지 보고 `--분기` 를 바로 주어 다시 받는다" % (os.path.basename(저장), 칸["분기어긋남"]))
        판["웹자료"] = [c for c in 판.get("웹자료") or [] if c.get("해시") != 해] + [칸]
        받은.append(칸)
    _쓰기(p, 판)
    return 받은, 알림


def 전사넣기(가정경로, 파일, 출처, 분기="이번"):
    F, _ = 날짜들(가정경로)
    회차, p = 자리(가정경로)
    판 = _읽기(p) or 받기(가정경로)
    with io.open(파일, encoding="utf-8", errors="ignore") as f:
        글 = f.read()
    폴더 = os.path.join(회차, "_raw", "IR", F)
    os.makedirs(폴더, exist_ok=True)
    저장 = os.path.join(폴더, "콜전사_%s.txt" % 분기)
    if os.path.abspath(저장) != os.path.abspath(파일):
        with io.open(저장, "w", encoding="utf-8") as f:
            f.write(글)
    판정 = 전사판정(글)
    칸 = {"분기": 분기, "파일": os.path.relpath(저장, 회차).replace("\\", "/"), "출처": 출처, "넣은날": datetime.date.today().isoformat(),
         "해시": _해시(글), **판정}
    판["콜전사"] = [c for c in 판.get("콜전사") or [] if c.get("분기") != 분기] + [칸]
    _쓰기(p, 판)
    return 칸


def 전사측정넣기(가정경로, 출처, 글자수, 화자수, 질의응답, 분기="이번"):
    """사본을 두지 않는 등록 — 게시처가 자동 받기를 막거나(403) 재배포가 안 되는 전사는 본선이 브라우저로 전문을 끝까지 읽고,
    그 자리에서 잰 값(공백 뺀 글자 수 · 화자 수 · 질의응답 표지)과 주소만 장부에 남긴다. 판정 문턱은 글 파일과 같다."""
    _, p = 자리(가정경로)
    판 = _읽기(p) or 받기(가정경로)
    까닭 = []
    if 글자수 < 전문최소글자:
        까닭.append("글자 %d < %d" % (글자수, 전문최소글자))
    if not 질의응답:
        까닭.append("질의응답 표지 없음")
    if 화자수 < 3:
        까닭.append("화자 %d < 3" % 화자수)
    칸 = {"분기": 분기, "파일": None, "출처": 출처, "넣은날": datetime.date.today().isoformat(), "방식": "브라우저 열람 측정(사본 없음)",
         "상태": "전문" if not 까닭 else "요약", "글자수": 글자수, "질의응답표지": bool(질의응답), "화자수": 화자수, "까닭": " · ".join(까닭) or None}
    판["콜전사"] = [c for c in 판.get("콜전사") or [] if c.get("분기") != 분기] + [칸]
    _쓰기(p, 판)
    return 칸


def 콜있음까닭빠짐(까닭):
    """미국 고침 11회. `해당없음 --콜있음` 까닭 글에서 빠진 것 [(한국어 이름, 영어 이름)]. 판단 꼴은 `IR묶음문턱.json` 의
    콜있음못읽음꼴(무엇을 못 읽었나) · 콜있음출처꼴(전사를 찾은 출처) · 콜있음날짜꼴(찾은 날짜)."""
    글 = "%s" % (까닭 or "")
    return [(k, e) for 꼴, k, e in ((콜있음못읽음꼴, "무엇을 못 읽었나(전사 · 녹취 · 웹캐스트 다시 듣기)", "what was not read (transcript, recording, webcast replay)"),
                                   (콜있음출처꼴, "전사를 찾은 출처(회사 IR 페이지 · 웹캐스트 주소 · 8-K EX-99 · 보도자료)",
                                    "where the transcript was sought (company IR page, webcast URL, 8-K EX-99, press release)"),
                                   (콜있음날짜꼴, "찾은 날짜(2026-12-04 꼴)", "the date it was sought (e.g. 2026-12-04)"))
            if not re.search(꼴, 글)]


def 해당없음(가정경로, 까닭, 분기="이번", 콜있음=False):
    """콜 전사 해당없음. 받아 둔 보도자료 · 8-K 본문 · 까닭 글에 콜 문장(`콜근거`)이 있으면 「콜 없음」 으로 받지 않는다(미국시험 9회 새 결함 4).
    콜이 있었는데 전사를 받을 길이 없으면 `콜있음` 으로 적는다: 상태는 해당없음이되 「콜 있음 · 전사 못 읽음」 표지(콜있음 · 콜근거)가 남고
    `점검` 이 경보를 세운다(검토의견 R-190). 돌려줌 기록 칸."""
    회차, p = 자리(가정경로)
    판 = _읽기(p) or 받기(가정경로)
    if len((까닭 or "").strip()) < 10:
        raise SystemExit("까닭은 10자 이상 — 무엇을 확인했고 왜 콜이 없나(회사 IR 일정 · 공시)")
    if 콜있음:
        빠 = 콜있음까닭빠짐(까닭)
        if 빠:
            raise SystemExit("해당없음 --콜있음 을 적지 않았다: 까닭에 %s 이(가) 없다. 콜 있음 · 전사 못 읽음은 까닭이 Letter 와 검토에 그대로 실리므로 "
                             "무엇을 못 읽었나 · 어디서 찾았나 · 언제 찾았나를 함께 적는다. 예: --까닭 \"Transcript not posted on the company IR events page "
                             "(webcast replay behind registration), checked 2026-12-04\"\nNot recorded: the --콜있음 reason lacks %s. State what was not read, "
                             "where it was sought and when, e.g. --까닭 \"Transcript not posted on the company IR events page (webcast replay behind "
                             "registration), checked 2026-12-04\""
                             % (" · ".join(k for k, _ in 빠), "; ".join(e for _, e in 빠)))
    근거, n = 콜근거(판, 회차, 분기, 까닭)
    if 근거 and not 콜있음:
        raise SystemExit("해당없음(콜 없음)을 적지 않았다: %s 분기에 콜이 있었다는 문장이 있다. %s. 전사를 받아 `IR묶음.py 전사` 로 넣는다. "
                         "전사를 받을 길이 없으면 `해당없음 --콜있음 --까닭 \"<왜 못 읽었나>\"` 로 적는다(「콜 있음 · 전사 못 읽음」 으로 남고 점검 경보, "
                         "검토의견 R-190)\nNot recorded as no call: a filed document or the reason text shows the %s quarter had a call (%s). Record the full transcript with "
                         "`IR묶음.py 전사`, or if it cannot be obtained run `해당없음 --콜있음 --까닭 \"<why it was not read>\"` (recorded as call held, "
                         "transcript not read; the check raises a warning)"
                         % (분기, _근거글(근거), "current" if 분기 == "이번" else "previous", " / ".join("%s: %s" % (x["출처"], x["문장"]) for x in 근거[:2])))
    칸 = {"분기": 분기, "상태": "해당없음", "까닭": 까닭.strip(), "맞댄문서": n}
    if 콜있음 or 근거:
        칸.update(콜있음=True, 콜근거=근거[:콜문장최대])
    판["콜전사"] = [c for c in 판.get("콜전사") or [] if c.get("분기") != 분기] + [칸]
    _쓰기(p, 판)
    return 칸


def 읽음(가정경로, 누가, 메모):
    _, p = 자리(가정경로)
    판 = _읽기(p) or 받기(가정경로)
    파일들 = [a["파일"] for c in 판.get("실적묶음") or [] for a in c.get("첨부") or []] + \
           [c["파일"] for c in 판.get("콜전사") or [] if c.get("파일")] + [c["파일"] for c in 판.get("웹자료") or [] if c.get("파일")]
    판["읽음"] = [x for x in 판.get("읽음") or [] if x.get("누가") != 누가] + \
               [{"누가": 누가, "날": datetime.date.today().isoformat(), "메모": 메모, "파일": 파일들}]
    _쓰기(p, 판)


def 행사없음확인(판):
    """국내 회사의 IR 행사가 없다는 것을 공시로 확인했나. 받기가 1년 창의 OpenDART 거래소 · 기타공시를 실패 없이 다 보았고
    잠정실적 · 기업설명회 공시가 0건이며, 이번 분기 콜 전사가 해당없음(까닭)으로 적혔으면 참. 그때는 실적 묶음 경보를 세우지 않는다."""
    조 = (판 or {}).get("IR공시조회") or {}
    if 판.get("시장") != "KR" or not 조 or 조.get("실패") or 조.get("건수") != 0:
        return False
    if any(c.get("공시") for c in 판.get("실적묶음") or []):
        return False
    c = {x.get("분기"): x for x in 판.get("콜전사") or []}.get("이번") or {}
    return c.get("상태") == "해당없음" and len(("%s" % (c.get("까닭") or "")).strip()) >= 10


def 점검(판, 회차=None):
    """→ (오류 목록, 경보 목록). 자체검사 63 · 회차실행이 같은 함수를 쓴다."""
    # 회차(없으면 현재 폴더)는 해당없음을 받아 둔 보도자료 · 8-K 본문과 맞댈 때만 쓴다(미국시험 9회 새 결함 4)
    오류, 경보 = [], []
    if not 판:
        return ["최신 실적 IR 묶음을 받지 않았다 — `python 스크립트/IR묶음.py 받기 --가정 <가정>`"], []
    이번 = [c for c in 판.get("실적묶음") or [] if c.get("분기") == "이번"]
    if 판.get("시장") == "US":
        if not 이번 or not any(a.get("글자수", 0) > 0 for c in 이번 for a in c.get("첨부") or []):
            (오류 if not any("Item 2.02" in x for x in 판.get("경보") or []) else 경보).append(
                "재무기준일 분기의 실적 발표 묶음(보도자료 · 주주서한 · 발표자료) 원문이 회차에 없다")
    elif 판.get("시장") == "KR" and not (이번 and (이번[0].get("공시") or 이번[0].get("창밖"))) and not 행사없음확인(판) \
            and not any(c.get("분기") == "이번" and c.get("글자수", 0) > 0 and not c.get("분기어긋남") for c in 판.get("웹자료") or []):
        경보.append("재무기준일 뒤 잠정실적 · 기업설명회 공시를 찾지 못했다 — 회사 IR 자료를 받아 `읽음` 메모에 적는다. "
                    "평가기준일 앞에 받을 길이 없으면(재무기준일 = 평가기준일이면 그 분기 발표는 평가기준일 뒤다) 검토의견.R-190 에 "
                    "받지 못한 까닭, 대신 읽은 원문(분기 · 반기보고서 본문), 직전 IR 공시의 접수번호를 적어 닫는다")
    for w in 판.get("웹자료") or []:
        if w.get("분기어긋남"):
            경보.append("웹자료 %s: %s" % (os.path.basename(w.get("파일") or ""), w["분기어긋남"]))
    콜 = {c.get("분기"): c for c in 판.get("콜전사") or []}
    c = 콜.get("이번")
    if not c:
        오류.append("이번 분기 컨퍼런스콜 전사가 없다 — 전문을 받아 `IR묶음.py 전사` 로 넣거나, 콜이 없으면 `해당없음 --까닭`")
    elif c.get("상태") == "요약":
        오류.append("이번 분기 콜 전사가 전문이 아니다(%s) — 요약 · 발췌는 「봤다」가 아니다" % (c.get("까닭") or "판정 요약"))
    for 분 in ("이번", "직전"):
        x = 콜.get(분)
        if not x or x.get("상태") != "해당없음":
            continue
        if x.get("콜있음"):
            경보.append("%s 분기 콜이 있었는데 전사를 읽지 않았다(해당없음 · 콜 있음: %s). 「콜 없음」 이 아니다. 가정 · Letter 에 콜 전사를 읽지 않았다고 "
                        "적는다(transcript not read). The %s quarter had an earnings call but the transcript was not read"
                        % (분, _근거글(x.get("콜근거") or []) or x.get("까닭") or "", "current" if 분 == "이번" else "previous"))
            continue
        근거, _n = 콜근거(판, 회차, 분, x.get("까닭"))
        if 근거:
            (오류 if 분 == "이번" else 경보).append(
                "%s 분기 콜 전사를 해당없음(콜 없음)으로 적었는데 콜 문장이 있다: %s. 「콜 없음」 기록이 원문과 맞지 않는다. 전사를 넣거나 "
                "`IR묶음.py 해당없음 --콜있음 --까닭 …` 으로 다시 적는다. The %s quarter is recorded as no call, but a filed document or the reason text shows a call"
                % (분, _근거글(근거), "current" if 분 == "이번" else "previous"))
    if "직전" not in 콜:
        경보.append("직전 분기 콜 전사가 없다 — 두 회 사이에 회사가 고쳐 말한 칸(가이던스 표현 · 투자 계획)을 대 보려면 직전도 넣는다")
    elif 콜["직전"].get("상태") == "요약":
        경보.append("직전 분기 콜 전사가 전문이 아니다(%s)" % (콜["직전"].get("까닭") or ""))
    누 = {x.get("누가") for x in 판.get("읽음") or []}
    if "본선" not in 누:
        오류.append("본선이 IR 묶음과 콜 전사를 처음부터 끝까지 읽었다는 표지가 없다 — 읽고 `IR묶음.py 읽음 --누가 본선 --메모 …`(가정에 닿은 것)")
    return 오류, 경보


def main(argv=None):
    ap = argparse.ArgumentParser(description="최신 실적 IR 묶음 · 콜 전사 전문 — 받기 · 전사 · 해당없음 · 읽음 · 점검")
    ap.add_argument("명령", choices=["받기", "전사", "해당없음", "읽음", "점검", "웹받기"])
    ap.add_argument("--주소", help="웹받기: 회사 공개 IR 페이지 또는 PDF 주소(사람 · 갈래가 준다)")
    ap.add_argument("--상한MB", type=int, default=웹받기상한MB, help="웹받기: 파일 하나 상한(MB)")
    ap.add_argument("--가정", required=True)
    ap.add_argument("--파일")
    ap.add_argument("--출처")
    ap.add_argument("--분기", default="이번", choices=["이번", "직전"])
    ap.add_argument("--까닭")
    ap.add_argument("--누가", choices=["본선", "B1", "B2"])
    ap.add_argument("--메모", default="")
    ap.add_argument("--글자수", type=int, help="전사 — 브라우저 열람 측정: 공백 뺀 글자 수(사본 없이 넣을 때)")
    ap.add_argument("--화자수", type=int, default=0)
    ap.add_argument("--질의응답", choices=["예", "아니오"], default="아니오")
    ap.add_argument("--콜있음", action="store_true", help="해당없음: 콜은 있었는데 전사를 받을 길이 없다(「콜 없음」 이 아니라 「전사 못 읽음」 으로 적는다)")
    a = ap.parse_args(argv)
    if a.명령 == "받기":
        판 = 받기(a.가정)
        for c in 판["실적묶음"]:
            print("%s %s 제출 %s · 첨부 %d · %s" % (c.get("분기"), c.get("양식", "공시"), c.get("제출일", "-"), len(c.get("첨부") or c.get("공시") or []),
                                              " · ".join("%s(%s %d자)" % (x["파일"].split("/")[-1], x["종류"], x["글자수"]) for x in c.get("첨부") or [])))
        for x in 판["경보"] + 판["안내"]:
            print("※ " + x)
        return 0
    if a.명령 == "전사":
        if not a.출처 or not (a.파일 or a.글자수):
            ap.error("전사 — --출처 와 함께 --파일(글) 또는 --글자수 · --화자수 · --질의응답(브라우저 열람 측정)이 필요하다")
        칸 = 전사넣기(a.가정, a.파일, a.출처, a.분기) if a.파일 else             전사측정넣기(a.가정, a.출처, a.글자수, a.화자수, a.질의응답 == "예", a.분기)
        print("콜 전사 %s — %s · 글자 %d · 질의응답 %s · 화자 %d%s" % (a.분기, 칸["상태"], 칸["글자수"], "있음" if 칸["질의응답표지"] else "없음",
                                                        칸["화자수"], (" · " + 칸["까닭"]) if 칸.get("까닭") else ""))
        return 0 if 칸["상태"] == "전문" else 1
    if a.명령 == "웹받기":
        if not a.주소:
            ap.error("웹받기: --주소(회사 IR 페이지 또는 PDF)가 필요하다")
        받은, 알림 = 웹받기(a.가정, a.주소, a.분기, a.상한MB)
        for c in 받은:
            print("받음 %s · %s · %d자 · %s · %s" % (c["파일"], c["종류"], c["글자수"], c["글판정"], c["robots"]))
        for x in 알림:
            print("※ " + x)
        return 0 if 받은 else 1
    if a.명령 == "해당없음":
        if len(("%s" % (a.까닭 or "")).strip()) < 10:
            ap.error("해당없음: --까닭 이 필요하다(10자 이상 · 무엇을 봤나: IR 일정 화면 · 기업설명회 공시 목록 · 기간). 예: 해당없음 --가정 가정.json --까닭 \"…\" [--분기 이번|직전]")
        칸 = 해당없음(a.가정, a.까닭, a.분기, a.콜있음)
        print("콜 전사 %s \u2014 해당없음 적음%s" % (a.분기, " · 콜 있음(전사 못 읽음), 점검이 경보를 세운다" if 칸.get("콜있음") else ""))
        return 0
    if a.명령 == "읽음":
        if not a.누가 or len(a.메모.strip()) < 10:
            ap.error("읽음 — --누가 와 --메모(10자 이상 — 읽고 가정에 닿은 것)가 필요하다")
        읽음(a.가정, a.누가, a.메모)
        print("읽음 — %s" % a.누가)
        return 0
    회차, p = 자리(a.가정)
    오류, 경보 = 점검(_읽기(p), 회차)
    for x in 오류:
        print("오류 — " + x)
    for x in 경보:
        print("경보 — " + x)
    if not (오류 or 경보):
        print("IR 묶음 · 콜 전사 · 읽음 — 갖춤")
    return 1 if 오류 else 0


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    sys.exit(main())
