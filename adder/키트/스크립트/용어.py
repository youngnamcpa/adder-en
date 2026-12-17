# -*- coding: utf-8 -*-
"""용어 — 용어표(`용어표.json`)를 읽는 한 곳 (L2).

레터 · 레터 게이트 · 조사 함수가 이 파일로 용어표를 읽는다.

  표()                    용어 목록(용어표의 「용어」 — 병기 꼴을 더해서)
  받침(말)                말 끝이 용어표의 영어 낱말이면 그 읽는 소리의 받침 — "있음" · "없음" · "ㄹ" · "미정", 아니면 None
  병기꼴(용어)            「가중평균자본비용(WACC)」 · 「Terminal Value(영구가치)」
  병기(글, 보호=())       문서 첫 등장에 「우리말(영어)」, 그 뒤로는 우리말만 쓴다 → (새 글, 고친 자리 [(시작, 끝, 옛 조각, 새 조각)])
                          머리줄(#) · 코드 · 보호 구간(엔진 글 따위)은 건드리지 않는다. 고친 자리 뒤의 조사는 새 꼴의 받침으로 다시 고른다
  옛말목록() · 옛말로(글, 보호=())  용어표 「옛말」(걷어 낸 옛 이름 → 지금 말) — 레터 전체(머리줄 · 표 · 부록까지)를 바꾼다.
                          코드 블록 · 「> 원문」 인용 · 그림 표지 · 보호 글은 그대로. 뒤의 조사는 지금 말의 받침으로 다시 고른다
  화면말목록() · 화면말로(글, 보호=()) · 화면값(값) · 화면글(글)  용어표 「화면말」(키트 내부말을 쉬운 말로). 화면에 찍는
                          글만 바꾸는 표시층. 내부 키 · 해시 대상 문자열은 이 함수를 지나지 않는다
  표빈칸(글)              마크다운 표에서 「—」 만 든 칸을 「-」 로(문체 규칙 em-dash 금지와 빈칸 관례를 한 가지로). 코드 블록은 그대로
  쉬운말점검(글)          사용자 글에 남은 내부말 · 내부 표기(가정 번호 · 점검 번호 · 파일 이름 · 해시)를 센다
  내부어풀기(글, 섞인글=False)  키트가 지은 글(자체검사 · 모델 점검 항목 이름 · 판단규칙표 규칙글)이 독자 글(레터 · 워크북)로 나갈 때
                          작업 내부어 「엔진」 을 「평가 모형」 으로(레터 정하지 못한 줄 · 정한 것 문구 · 판단규칙표 공개 문구와 같은 말).
                          회사명 · 평가자 글 · 공시 근거 · 원문 인용에는 쓰지 않는다. 그런 글이 섞이는 도구 진단 글은 `섞인글=True`
                          (도구가 쓰는 낱말 목록 `도구엔진말` 자리만 바꾼다)
  점검(글)                게이트 ⑬ 의 용어 항목 → [(등급, 줄 번호, 항목, 조각)] — 등급 「오류」 · 「경보」
                          오류: 영어로 쓰기로 한 자리를 우리말로만 썼다 · 병기 꼴이 용어표와 다르다 · 영어 꼴 용어의 금지 풀이 · 한국어 꼴 용어의 금지 영어
                          경보: 첫 등장에 병기가 없다 · 두 번째부터 병기했다

    python 스크립트/용어.py --점검          용어표의 꼴을 본다(필수 칸 · 겹치는 이름)
    python 스크립트/용어.py <글.md>         그 글의 용어 점검 결과
    python 스크립트/용어.py --쉬운말 <글.md …>             사용자에게 보낼 글에 남은 내부말 · 내부 표기를 센다(있으면 rc 1)
                                           고쳐 다시 세기는 글마다 2회까지(`발동장부.쉬운말고리`). 상한이면 그대로 보내고 남은 말을 _raw/다시돌기.jsonl 에 남긴다
    python 스크립트/용어.py --쉬운말고치기 <글.md> [--낼 <새 파일>]   내부말을 화면말로 바꿔 쓰고 남은 것을 센다
    python 스크립트/용어.py --고치기 <가정.json | 레터부록.json | 레터_가격성립.json> [--낼 <새 파일>]
                                           저자 글의 우리말 풀이를 영어 용어로(「무차입 베타」 → 「Unlevered Beta」 · 「고대역폭 메모리」 → 「HBM」 —
                                           뒤의 조사도 고른다). 가정 파일은 독자층 글 키만(서사 · 서사연결 · 서술 · 시나리오이야기 · 독자근거 · 검토의견 ·
                                           관측 · Narrative · 신호 · 3P), 레터 입력 둘은 모든 글. 고친 곳을 찍는다(근거 칸 · 구조 이름은 건드리지 않는다)
                                           옛말(용어표 「옛말」)도 지금 말로 바꾼다
"""
from __future__ import annotations

import io
import json
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
표파일 = os.path.join(여기, "용어표.json")
꼴들 = ("병기", "영어", "한국어")
받침들 = ("있음", "없음", "ㄹ", "미정")
_캐시 = {}

# 조사 짝 — (받침 있을 때, 없을 때). 긴 것부터 본다. 뒤에 한글이 바로 와도 되는 꼴(이다 · 이고 …)과 안 되는 꼴(은 · 이 …)을 가른다.
조사짝 = (("으로", "로"), ("이다", "다"), ("이고", "고"), ("이며", "며"), ("이라", "라"), ("이나", "나"),
        ("은", "는"), ("이", "가"), ("을", "를"), ("과", "와"))
_뒤한글허용 = {"으로", "로", "이다", "다", "이고", "고", "이며", "며", "이라", "라", "이나", "나"}


def 표():
    """용어표의 용어 목록. 각 항목에 「병기꼴」을 더한다(꼴이 병기일 때)."""
    if "표" not in _캐시:
        with io.open(표파일, encoding="utf-8") as f:
            d = json.load(f)
        목록 = []
        for x in d.get("용어") or []:
            y = dict(x)
            if y.get("꼴") == "병기":
                y["병기꼴"] = 병기꼴(y)
            목록.append(y)
        _캐시["표"] = 목록
        _캐시["기호괄호"] = list(d.get("기호괄호") or [])
    return _캐시["표"]


def 기호괄호():
    표()
    return _캐시["기호괄호"]


def 병기꼴(x):
    """용어(항목 또는 이름) → 병기 꼴. 약어는 「우리말(영어)」, 그 밖은 「영어(우리말)」."""
    if isinstance(x, str):
        x = next((y for y in 표() if y["용어"] == x), None)
        if x is None:
            raise KeyError("용어표에 없다: %s" % x)
    if x.get("순서") == "우리말먼저":
        return "%s(%s)" % (x["우리말"], x["용어"])
    return "%s(%s)" % (x["용어"], x["우리말"])


def 항목(용어):
    return next((y for y in 표() if y["용어"] == 용어), None)


def _영어끝(말):
    """말 끝에 붙은 용어표의 영어 낱말(가장 긴 것) — 항목 또는 None."""
    for x in sorted((y for y in 표() if y.get("꼴") in ("병기", "영어") and y.get("받침")), key=lambda y: -len(y["용어"])):
        e = x["용어"]
        if 말.endswith(e) and (len(말) == len(e) or not re.match(r"[A-Za-z0-9]", 말[-len(e) - 1])):
            return x
    return None


def 받침(말):
    """말 끝이 용어표의 영어 낱말이면 그 받침(있음 · 없음 · ㄹ · 미정), 아니면 None."""
    x = _영어끝(("%s" % (말 or "")).rstrip())
    return x.get("받침") if x else None


def 영단어받침(말):
    """말 끝의 영문 낱말이 소문자가 섞인 낱말(iPhone · Azure · Lumentum)이면 읽는 소리의 받침(있음 · 없음 · ㄹ), 대문자 약어(AMD · NAND)면 None
    (약어는 글자 이름으로 읽는다 — 부르는 쪽의 L · M · N · R 규칙). 1.1.10 — 「iPhone는」(아이폰 — ㄴ 받침)을 막는다.
    끝 소리: ng · n · m → 있음 · l → ㄹ · 자음 + e(묵음): ne · me → 있음, le → ㄹ, 그 밖(Azure · Nike) → 없음 · 그 밖의 자음 · 모음 → 없음(Microsoft · Docker · Meta)."""
    m = re.search(r"[A-Za-z]+$", ("%s" % (말 or "")).rstrip())
    if not m:
        return None
    w = m.group(0)
    if len(w) < 3 or not any(c.islower() for c in w):
        return None
    w = w.lower()
    if w.endswith(("ng", "n", "m")):
        return "있음"
    if w.endswith("l"):
        return "ㄹ"
    if len(w) >= 4 and w[-1] == "e" and w[-2] not in "aeiouy":
        return {"n": "있음", "m": "있음", "l": "ㄹ"}.get(w[-2], "없음")
    return "없음"


def 조사고르기(받, 있, 없):
    """받침 갈래 → 조사. ㄹ 받침 뒤 「으로」 는 「로」. 미정은 받침 있는 꼴(조사를 붙이지 않게 틀을 짠다 — 게이트 ⑬ 이 잡는다)."""
    if 받 == "없음":
        return 없
    if 받 == "ㄹ" and 있.startswith("으로"):
        return 없
    return 있


# ══════════════════════════════════════════════════════════════════ 병기 — 문서 첫 등장에 우리말(영어), 그 뒤로는 우리말

def _보호구간(글, 보호=()):
    """건드리지 않는 구간 — 머리줄(#) · 코드 블록 · 보호 글(엔진 글 따위)이 나온 자리."""
    구간 = []
    코드 = False
    i = 0
    for 줄 in 글.split("\n"):
        t = 줄.strip()
        끝 = i + len(줄)
        if t.startswith("```"):
            구간.append((i, 끝))
            코드 = not 코드
        elif 코드 or t.startswith("#") or t.startswith(">") or t.startswith("<!--") or re.match(r"^- \[[^\]]+\]\(#[^)]+\)$", t):
            구간.append((i, 끝))                                  # 머리줄 · 인용(견본 띠) · 그림 표지 · 목차 줄(R1b)은 병기 · 점검 밖
        i = 끝 + 1
    for g in 보호 or ():
        if g and len(g) >= 2:
            for m in re.finditer(re.escape(g), 글):
                구간.append((m.start(), m.end()))
    return 구간


def _안(구간, s, e):
    return any(a <= s and e <= b for a, b in 구간)


def _겹침(구간, s, e):
    return any(s < b and a < e for a, b in 구간)


_풀이꼬리 = r"(?:, [^()\n]{1,80})?"                              # 병기 꼴 괄호 안에 단 첫 풀이(「가중평균자본비용(WACC, 풀이)」 · 용어.첫풀이)


def 병기자리(글):
    """글 속 병기 꼴(첫 풀이를 단 꼴 포함)의 자리 [(시작, 끝)]."""
    낸 = []
    for y in 표():
        if y.get("꼴") != "병기":
            continue
        앞, 뒤 = (y["우리말"], y["용어"]) if y.get("순서") == "우리말먼저" else (y["용어"], y["우리말"])
        낸 += [(m.start(), m.end()) for m in re.finditer(r"%s\(%s%s\)" % (re.escape(앞), re.escape(뒤), _풀이꼬리), 글)]
    return 낸


def _영어패턴(e):
    return re.compile(r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(e))


def _자리들(글, x, 막은):
    """용어 x 의 등장 — [(시작, 끝, 갈래)] 갈래 = 「병기」(표의 병기 꼴) · 「영어」. 막은 구간(긴 용어가 먼저 차지한 자리)은 뺀다."""
    낸 = []
    # 이미 펼친 꼴 — 표의 병기 꼴과 괄호 앞에 띄어쓰기를 둔 꼴(「가중평균자본비용 (WACC)」 · 엔진 · 도구 이름)을 같은 등장으로 본다.
    # 띈 꼴을 영어 등장으로 세면 괄호 안 영어에 병기가 또 걸려 「가중평균자본비용 (가중평균자본비용(WACC))」 겹괄호가 된다
    앞, 뒤 = (x["우리말"], x["용어"]) if x.get("순서") == "우리말먼저" else (x["용어"], x["우리말"])
    for m in re.finditer(r"%s[ \t]*\(%s%s\)" % (re.escape(앞), re.escape(뒤), _풀이꼬리), 글):      # 첫 풀이를 단 꼴(「…(WACC, 풀이)」)도 병기 등장
        if not _겹침(막은, m.start(), m.end()):
            낸.append((m.start(), m.end(), "병기"))
    for m in re.finditer(r"(?<![A-Za-z0-9])%s[ \t]*\(%s\)" % (re.escape(뒤), re.escape(앞)), 글):     # 옛 순서(「Terminal Value(영구가치)」)도 병기 등장 — 새 꼴로 고친다
        if not _겹침(막은, m.start(), m.end()) and not any(a <= m.start() < b for a, b, _g in 낸):
            낸.append((m.start(), m.end(), "병기"))
    for m in re.finditer(r"(?<=[가-힣])[ \t]?\(%s%s\)" % (re.escape(x["용어"]), _풀이꼬리), 글):     # 다른 우리말 이름 뒤 괄호(「가중평균자본비용(WACC)」)
        if not _겹침(막은, m.start(), m.end()) and not any(a <= m.start() < b for a, b, _g in 낸):         # 는 그 이름이 이미 우리말이다 — 새 우리말을 끼우지 않는다(겹 괄호)
            낸.append((m.start(), m.end(), "괄호"))
    for m in _영어패턴(x["용어"]).finditer(글):
        if _겹침(막은, m.start(), m.end()) or any(a <= m.start() < b for a, b, _g in 낸):
            continue
        낸.append((m.start(), m.end(), "영어"))
    return sorted(낸)


def _조사다시(글, 끝, 새말):
    """끝 자리 바로 뒤에 붙은 조사를 새말의 받침으로 다시 고른다 → (조사 길이, 새 조사) 또는 None."""
    import 레터                                                    # noqa: PLC0415 — 조사 규칙은 레터.조사 한 곳
    뒤 = 글[끝:끝 + 4]
    for 있, 없 in 조사짝:
        for 붙 in (있, 없):
            if 뒤.startswith(붙):
                다음 = 뒤[len(붙):len(붙) + 1]
                if 다음 and "가" <= 다음 <= "힣" and 붙 not in _뒤한글허용:
                    continue
                return len(붙), 레터.조사(새말, 있, 없)
    return None


def _조사다시띄움(글, 끝, 새말):
    """바꾼 말 바로 뒤에 빈칸 없이 붙은 조사만 다시 고른다 → (걷을 길이, 새 조사) 또는 None. 굵은 글자 끝(「**」) 뒤에 붙은 조사도 받는다.
    빈칸 뒤 글은 다음 낱말의 머리일 수 있어(「다섯」 · 「다음」 · 「이번」 · 「은행」) 손대지 않는다."""
    조 = _조사다시(글, 끝, 새말)
    if 조:
        return 조
    if 글[끝:끝 + 2] == "**":
        조 = _조사다시(글, 끝 + 2, 새말)
        if 조:
            return 조[0] + 2, "**" + 조[1]
    return None


def 병기(글, 보호=()):
    """문서 첫 등장에 「우리말(영어)」, 그 뒤로는 우리말만(옛 규칙은 그 뒤로 영어만).
    → (새 글, 고친 자리 [(시작, 끝, 옛 조각, 새 조각)] — 시작 · 끝은 옛 글의 자리).
    등장 = 영어 꼴(「WACC」) 또는 표의 병기 꼴(「가중평균자본비용(WACC)」). 우리말만 쓴 자리는 고치지 않는다(게이트가 잡는다)."""
    구간 = _보호구간(글, 보호)
    막은 = []
    고침 = []
    def 괄호안(i):                                            # 그 자리가 같은 줄의 괄호 안인가(괄호 안에서는 병기 괄호를 겹쳐 달지 않는다)
        줄시작 = 글.rfind("\n", 0, i) + 1
        d = 0
        for ch in 글[줄시작:i]:
            d += 1 if ch == "(" else (-1 if ch == ")" and d else 0)
        return d > 0
    for x in sorted((y for y in 표() if y.get("꼴") == "병기"), key=lambda y: -len(y["용어"])):
        자리 = [(s, e, g) for s, e, g in _자리들(글, x, 막은) if not _안(구간, s, e)]
        첫 = next((i for i, (s, e, g) in enumerate(자리) if g != "영어" or not 괄호안(s)), 0)
        for k, (s, e, g) in enumerate(자리):
            막은.append((s, e))
            새 = x["병기꼴"] if k == 첫 else x["우리말"]         # 첫 등장만 「우리말(영어)」, 그 뒤로는 우리말(괄호 안 등장은 우리말만)
            k = 0 if k == 첫 else 1
            옛 = 글[s:e]
            if g == "괄호":                                  # 앞 우리말 이름에 단 영어 괄호 — 첫 등장이면 그대로, 뒤면 괄호를 걷는다
                if k:
                    고침.append((s, e, 옛, ""))
                continue
            if 옛 == 새:
                continue
            조 = _조사다시띄움(글, e, 새)
            if 조:
                n, 새조 = 조
                고침.append((s, e + n, 글[s:e + n], 새 + 새조))
            else:
                고침.append((s, e, 옛, 새))
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


def 영어를우리말(글):
    """글 속 병기 용어의 영어를 모두 우리말로(괄호 병기 없이 · 조사 다시 고름). 옛 편집 목록 · 옛 원고처럼 영어로 적어 둔 글을
    지금 레터의 말과 맞댈 때 쓴다. 이미 「우리말(영어)」 꼴인 자리는 그대로 둔다."""
    t = "%s" % (글 or "")
    if not t:
        return t
    for x in sorted((y for y in 표() if y.get("꼴") == "병기"), key=lambda y: -len(y["용어"])):      # 옛 병기 꼴(「Reverse DCF(역산 DCF)」 · 「가중평균자본비용(WACC)」)은 영어 하나로 접고 바꾼다
        e = re.escape(x["용어"])
        t = re.sub(r"(?<![A-Za-z0-9])%s\s?\([^()]{1,40}\)" % e, x["용어"], t)
        t = re.sub(r"(?<![가-힣])[가-힣][가-힣 ]{0,20}\(%s\)" % e, x["용어"], t)
    return "\n".join(머리줄우리말("# " + 줄)[0][2:] for 줄 in t.split("\n"))


_기간꼴 = ((re.compile(r"(?<![A-Za-z0-9-])FY(\d{4})E(?![A-Za-z0-9])"), r"\1년(예상)", r"\1 회계연도(예상)"),
          (re.compile(r"(?<![A-Za-z0-9-])FY(\d{4})A(?![A-Za-z0-9])"), r"\1년(실적)", r"\1 회계연도(실적)"),
          (re.compile(r"(?<![A-Za-z0-9-])FY(\d{4})(?![A-Za-z0-9])"), r"\1년", r"\1 회계연도"),
          (re.compile(r"(?<![A-Za-z0-9-])([1-4])Q(\d{2})E(?![A-Za-z0-9])"), r"20\2년 \1분기(예상)", r"20\2 회계연도 \1분기(예상)"),   # 분기 · 반기 · 누계
          (re.compile(r"(?<![A-Za-z0-9-])([1-4])Q(\d{2})A?(?![A-Za-z0-9])"), r"20\2년 \1분기", r"20\2 회계연도 \1분기"),
          (re.compile(r"(?<![A-Za-z0-9-])1H(\d{2})E(?![A-Za-z0-9])"), r"20\1년 상반기(예상)", r"20\1 회계연도 상반기(예상)"),
          (re.compile(r"(?<![A-Za-z0-9-])2H(\d{2})E(?![A-Za-z0-9])"), r"20\1년 하반기(예상)", r"20\1 회계연도 하반기(예상)"),
          (re.compile(r"(?<![A-Za-z0-9-])1H(\d{2})A?(?![A-Za-z0-9])"), r"20\1년 상반기", r"20\1 회계연도 상반기"),
          (re.compile(r"(?<![A-Za-z0-9-])2H(\d{2})A?(?![A-Za-z0-9])"), r"20\1년 하반기", r"20\1 회계연도 하반기"),
          (re.compile(r"(?<![A-Za-z0-9-])9M(\d{2})A?(?![A-Za-z0-9])"), r"20\1년 1~9월", r"20\1 회계연도 첫 9개월"))


def 기간말로(글, 보호=(), 결산월=12):
    """레터 화면의 기간 표기를 말로 → (새 글, 고친 자리).
    12월 결산이면 달력 말(「FY2027E」 → 「2027년(예상)」 · 「4Q26」 → 「2026년 4분기」 · 「9M26」 → 「2026년 1~9월」),
    다른 결산월이면 회계연도 말(「2027 회계연도(예상)」 · 「2026 회계연도 4분기」 · 「2026 회계연도 첫 9개월」 — 달력 달로 옮기면 틀린 날짜가 된다).
    코드 · 그림 표지 · 보호 글(엔진 글)은 그대로."""
    try:
        달 = int(결산월 or 12)
    except (TypeError, ValueError):
        달 = 12
    구간 = [(a, b) for a, b in _보호구간(글, 보호) if not 글[a:b].lstrip().startswith(("#", "- ["))]
    고침 = []
    for 패, 달력, 회계 in _기간꼴:
        새 = 달력 if 달 == 12 else 회계
        for m in 패.finditer(글):
            if _안(구간, m.start(), m.end()) or _겹침([(a, b) for a, b, _o, _n in 고침], m.start(), m.end()):
                continue
            n말 = m.expand(새)
            조 = _조사다시띄움(글, m.end(), n말)
            if 조:
                고침.append((m.start(), m.end() + 조[0], 글[m.start():m.end() + 조[0]], n말 + 조[1]))
            else:
                고침.append((m.start(), m.end(), m.group(0), n말))
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


def 화면말맞춤(글, 결산월=12):
    """옛 편집 목록 · 옛 원고의 글을 지금 레터 화면 말로 — 영어 용어는 우리말(`영어를우리말`), 기간 표기는 `기간말로`(결산월을 따른다)."""
    return 기간말로(영어를우리말(글), 결산월=결산월)[0]


def 머리말(제목):
    """절 제목 한 줄의 병기 용어 영어를 우리말로(「법인세와 FCFF」 → 「법인세와 회사에 남는 현금흐름」). 절을 제목으로 찾는 곳이 레터의 머리줄과 같은 말로 견주게 한다."""
    t = "%s" % (제목 or "")
    if not t:
        return t
    return 머리줄우리말("# " + t)[0][2:]


def 머리줄우리말(글, 보호=()):
    """머리줄(#) · 표 밖 그림 제목의 병기 용어 영어를 우리말로(괄호 병기 없이) → (새 글, 고친 자리).
    코드 블록 · 보호 글은 건드리지 않는다. 구조 표지(「## 3분 레터」 · 「# 본편」)는 영어가 없어 그대로다."""
    고침 = []
    i = 0
    코드 = False
    병 = sorted((y for y in 표() if y.get("꼴") == "병기"), key=lambda y: -len(y["용어"]))
    보 = _보호구간(글, 보호)
    for 줄 in 글.split("\n"):
        t = 줄.strip()
        if t.startswith("```"):
            코드 = not 코드
        elif not 코드 and (t.startswith("#") or re.match(r"^- \[[^\]]+\]\(#[^)]+\)$", t)):        # 머리줄 · 목차 줄
            막은 = []
            for x in 병:
                for m in _영어패턴(x["용어"]).finditer(줄):
                    s, e = i + m.start(), i + m.end()
                    if _겹침(막은, s, e) or any(a <= s and e <= b and not 글[a:b].lstrip().startswith(("#", "- [")) for a, b in 보):
                        continue
                    막은.append((s, e))
                    조 = _조사다시띄움(글, e, x["우리말"])
                    if 조:
                        고침.append((s, e + 조[0], 글[s:e + 조[0]], x["우리말"] + 조[1]))
                    else:
                        고침.append((s, e, 글[s:e], x["우리말"]))
        i += len(줄) + 1
    고침.sort()
    낸, j = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[j:s])
        낸.append(새)
        j = e
    낸.append(글[j:])
    return "".join(낸), 고침


# ══════════════════════════════════════════════════════════════════ 독자 층 — 병기 · 영어 용어를 쉬운 말로(통독 v3)
# 독자 층(`## 3분 레터` 부터 `# 깊이 층` 앞까지)도 실무 표준 용어(영어 · 약어 포함)를 쓰고 문서 첫 등장에
# 병기한다. 조어(용어표 「조어」)는 표준 용어로 바꾸고(`조어로`) 남으면 게이트 오류(`독자점검`). 「독자」 칸이 있는 용어만 쉬운 말로(지금 없음).

def 독자말(x):
    """용어 항목 → 독자 층의 말(바꾸지 않으면 None). 독자 층도 실무 표준 용어를 쓰고 첫 등장에 병기한다:
    「독자」 칸에 말을 적은 것만 바꾼다(지금 용어표는 모두 null — 바꾸는 것 없음)."""
    return x.get("독자") or None


def 조어목록():
    """용어표 「조어」 — [{조어, 표준, 풀이?}] (쉬운 말로 풀려다 만든 조어 → 실무 표준 용어)."""
    if "조어" not in _캐시:
        with io.open(표파일, encoding="utf-8") as f:
            _캐시["조어"] = [x for x in (json.load(f).get("조어") or []) if x.get("조어") and x.get("표준")]
    return _캐시["조어"]


def 조어로(글, 보호=()):
    """독자 층의 조어를 표준 용어로(「한 주 값」 → 「주당가치」 · 「주주의 몫」 → 「주주가치」 …) → (새 글, 고친 자리).
    풀이가 있으면 독자 층 첫 자리에 「표준(풀이)」. 머리줄 · 보호 글은 건드리지 않는다(머리줄은 생성기가 표준 용어로 쓴다 — 게이트가 본다).
    뒤의 조사는 표준 용어의 받침으로 다시 고른다."""
    범 = 독자구간(글)
    if not 범:
        return 글, []
    구간 = _보호구간(글, 보호)
    고침, 막은 = [], []
    for x in sorted(조어목록(), key=lambda y: -len(y["조어"])):
        첫 = True
        for m in re.finditer(re.escape(x["조어"]), 글):
            s, e = m.start(), m.end()
            if not (범[0] <= s and e <= 범[1]) or _안(구간, s, e) or _겹침(막은, s, e):
                continue
            막은.append((s, e))
            새 = x["표준"]
            if 첫 and x.get("풀이") and not 글[e:e + 1] == "(":
                새 = "%s(%s)" % (새, x["풀이"])
            첫 = False
            조 = _조사다시(글, e, 새)
            if 조:
                n, 새조 = 조
                고침.append((s, e + n, 글[s:e + n], 새 + 새조))
            else:
                고침.append((s, e, 글[s:e], 새))
    if not 고침:
        return 글, []
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


def 옛말목록():
    """용어표 「옛말」 — [{옛말, 지금말, 패턴, 조사, 까닭}] (걷어 낸 레터 말). 패턴이 없으면 옛말 글자 그대로."""
    if "옛말" not in _캐시:
        with io.open(표파일, encoding="utf-8") as f:
            목 = [x for x in (json.load(f).get("옛말") or []) if x.get("옛말") and x.get("지금말")]
        _캐시["옛말"] = [dict(x, 패턴=x.get("패턴") or re.escape(x["옛말"])) for x in 목]
    return _캐시["옛말"]


def _옛말막을곳(글, 보호=()):
    """옛말로 가 건드리지 않는 구간 — 코드 블록 · 원문 인용 줄(「> 원문」) · 그림 표지(<!-- -->) · 보호 글(엔진 글 따위). 머리줄 · 표 · 부록은 바꾼다."""
    구간, 코드, i = [], False, 0
    for 줄 in 글.split("\n"):
        t = 줄.strip()
        끝 = i + len(줄)
        if t.startswith("```"):
            구간.append((i, 끝))
            코드 = not 코드
        elif 코드 or t.startswith("> 원문") or t.startswith("<!--"):
            구간.append((i, 끝))
        i = 끝 + 1
    for g in 보호 or ():
        if g and len(g) >= 2:
            for m in re.finditer(re.escape(g), 글):
                구간.append((m.start(), m.end()))
    return 구간


def 옛말로(글, 보호=()):
    """레터 전체의 옛말을 지금 말로(용어표 「옛말」) → (새 글, 고친 자리 [(시작, 끝, 옛 조각, 새 조각)]).
    긴 옛말이 먼저 자리를 차지한다. 뒤의 조사는 지금 말의 받침으로 다시 고른다(`_조사다시` — 「문턱을」 → 「임계치를」 · 「3P test로는」 → 「3P 기준으로는」)."""
    구간 = _옛말막을곳(글, 보호)
    고침, 막은 = [], []
    for x in sorted(옛말목록(), key=lambda y: -len(y["옛말"])):
        for m in re.finditer(x["패턴"], 글):
            s, e = m.start(), m.end()
            if s == e or _겹침(구간, s, e) or _겹침(막은, s, e):
                continue
            막은.append((s, e))
            새 = x["지금말"]
            조 = _조사다시(글, e, 새) if x.get("조사", True) else None
            if 조:
                n, 새조 = 조
                고침.append((s, e + n, 글[s:e + n], 새 + 새조))
            else:
                고침.append((s, e, 글[s:e], 새))
    if not 고침:
        return 글, []
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


def 화면말목록():
    """용어표 「화면말」: [{내부말, 화면말, 패턴, 조사, 값}] (AI 가 지어낸 말을 평가 전체에서 쓰지 않는다).
    패턴이 없으면 내부말 글자 그대로. 값 = True 인 줄은 글 전체가 그 말일 때만 쓴다(판정 값)."""
    if "화면말" not in _캐시:
        with io.open(표파일, encoding="utf-8") as f:
            목 = [x for x in (json.load(f).get("화면말") or []) if x.get("내부말") and x.get("화면말")]
        _캐시["화면말"] = [dict(x, 패턴=x.get("패턴") or re.escape(x["내부말"])) for x in 목]
    return _캐시["화면말"]


def 화면값(값):
    """판정 값 하나(「멈춤」 · 「현행」 · 「카드 없음」 따위)를 화면 말로. 표에 없으면 그대로. 글이 아니면 그대로."""
    if not isinstance(값, str):
        return 값
    t = 값.strip()
    for x in 화면말목록():
        if x.get("값") and t == x["내부말"]:
            return x["화면말"]
    return 화면말로(값)[0]


def 인용구간(글):
    """원문을 옮긴 구간: 인용 줄(「> 」 로 시작하는 줄 전부) · 낫표 안(「…」 · 『…』). 공시 · 회사 발표 인용 · 회사명 · 사용자가 쓴 문장이 여기에 든다.
    화면말 치환(`화면말로`)과 레터의 내부어 치환(`인용밖바꿈`)이 건드리지 않는다."""
    구간, i = [], 0
    for 줄 in 글.split("\n"):
        if 줄.lstrip().startswith(">"):
            구간.append((i, i + len(줄)))
        i += len(줄) + 1
    for m in re.finditer(r"「[^「」\n]*」|『[^『』\n]*』", 글):
        구간.append((m.start(), m.end()))
    return 구간


def 인용밖바꿈(글, 패턴, 새):
    """인용 줄 · 낫표 안(`인용구간`)을 뺀 자리에서만 `re.sub(패턴, 새, 글)`. 앞에 글자가 붙은 말(「한화엔진」)은 패턴이 스스로 막는다."""
    if not isinstance(글, str) or not 글:
        return 글
    구간 = 인용구간(글)
    return re.sub(패턴, lambda m: m.group(0) if _겹침(구간, m.start(), m.end()) else m.expand(새), 글)


def _화면말막을곳(글, 보호=()):
    """화면말로 가 건드리지 않는 구간. 옛말과 같은 자리(코드 블록 · 원문 인용 · 그림 표지 · 보호 글)에 코드 조각(`…`)과
    인용 줄 · 낫표 안(`인용구간` · 공시 · 회사 발표 인용 · 회사명 · 사용자 입력 문장)을 더한다."""
    구간 = _옛말막을곳(글, 보호) + 인용구간(글)
    for m in re.finditer(r"`[^`\n]*`|(?<![\w])(?:[\w가-힣-]+/)*[\w가-힣-]+\.(?:json|jsonl|py|md|txt|csv|xlsx|html)(?![\w])|_raw/[^\s,·)」]*", 글):
        구간.append((m.start(), m.end()))     # 코드 조각 · 파일 이름 · 회차 경로는 이름 그대로(「거친바퀴.py」 를 바꾸지 않는다)
    for m in re.finditer(r"(?m)^#{1,6}\s*원문[^\n]*\n(?:(?!#{1,6}\s)[^\n]*\n?)*", 글):
        구간.append((m.start(), m.end()))     # 「## 원문」 절(사람이 한 말을 옮긴 자리)은 통째로 그대로
    return 구간


# 낱말 경계. 내부말이 더 긴 낱말 · 키 이름 안에 든 자리(「시나리오권고끝」 · 「갈래개정안」)는 바꾸지 않는다.
# 앞 글자가 한글 · 영문 · 숫자면 막고, 뒤 글자가 한글이면 조사 · 어미로 시작할 때만 받는다. 줄에 「경계」 = false 면 보지 않는다(패턴이 스스로 경계를 정한 줄)
_뒤조사 = re.compile(r"(?:으로|에서|에게|까지|부터|처럼|보다|이다|이고|이며|이나|이라|입니다|이었|였|과의|와의|은|는|이|가|을|를|과|와|로|의|에|도|만|다|별|인|일|임)")   # 인 · 일 · 임: 「국면일」 · 「시기인」 처럼 이다의 꼴


def _경계맞나(글, s, e):
    if s > 0 and re.match(r"[가-힣A-Za-z0-9_]", 글[s - 1]):
        return False
    if e < len(글) and re.match(r"[가-힣]", 글[e]):
        return bool(_뒤조사.match(글, e))
    return True


def 화면말로(글, 보호=()):
    """화면에 찍는 글의 키트 내부말을 쉬운 말로(용어표 「화면말」). 돌려줌: (새 글, 고친 자리 [(시작, 끝, 옛 조각, 새 조각)]).
    표시층 한 곳이다. 넘긴 몫 키 · 규칙표 키 · 가정 키 · 회귀가 맞대는 값은 이 함수를 지나지 않는다(그 값을 만든 뒤 화면에 찍을 때만 부른다).
    글 전체가 판정 값이면(값 = true 줄) 그 값을 바꾼다. 긴 말이 먼저 자리를 차지하고, 뒤 조사는 새 말의 받침으로 다시 고른다."""
    if not isinstance(글, str) or not 글:
        return 글, []
    t = 글.strip()
    for x in 화면말목록():
        if x.get("값") and t == x["내부말"]:
            s = 글.index(t)
            return 글[:s] + x["화면말"] + 글[s + len(t):], [(s, s + len(t), t, x["화면말"])]
    구간 = _화면말막을곳(글, 보호)
    고침, 막은 = [], []
    for x in sorted((y for y in 화면말목록() if not y.get("값")), key=lambda y: -len(y["내부말"])):
        for m in re.finditer(x["패턴"], 글):
            s, e = m.start(), m.end()
            if s == e or _겹침(구간, s, e) or _겹침(막은, s, e):
                continue
            if x.get("경계", True) and not _경계맞나(글, s, e):
                continue
            새 = x["화면말"]
            if re.match(r"[인일임](?![가-힣])|[인일임]\s", 글[e:e + 2]) and re.search(r"(?:음|함|됨|김|짐|힘|림|봄)$", 새):
                continue                                         # 「미결인 줄」 이 「…정하지 않음인 줄」 이 되지 않게. 명사로 끝나는 화면말만 이다 꼴을 받는다
            막은.append((s, e))
            괄 = e + (1 if 글[e:e + 2] == " (" else 0)               # 「손잡이 (누적)가」: 괄호 앞에 빈칸이 하나 있어도 같은 괄호로 본다
            if x.get("조사", True) and 글[괄:괄 + 1] == "(":         # 「손잡이(누적)가」: 괄호 뒤 조사도 새 말의 받침으로 다시 고른다
                닫 = 글.find(")", 괄, 괄 + 60)
                if 닫 > 0 and "(" not in 글[괄 + 1:닫]:
                    조괄 = _조사다시(글, 닫 + 1, 새)
                    if 조괄 and not _겹침(구간, 닫 + 1, 닫 + 1 + 조괄[0]):
                        막은.append((닫 + 1, 닫 + 1 + 조괄[0]))
                        고침.append((닫 + 1, 닫 + 1 + 조괄[0], 글[닫 + 1:닫 + 1 + 조괄[0]], 조괄[1]))
            조 = _조사다시(글, e, 새) if x.get("조사", True) else None
            if 조:
                n, 새조 = 조
                고침.append((s, e + n, 글[s:e + n], 새 + 새조))
            else:
                고침.append((s, e, 글[s:e], 새))
    if not 고침:
        return 글, []
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


빈칸글 = "-"                                         # 표 빈칸 표시 한 가지(문서서식 · 엑셀 0 표시와 같은 꼴). 까닭이 정해진 칸은 생성기가 글(「공시 전」)로 쓴다
_표빈칸칸 = re.compile(r"(?<=\|)([ \t]*)—([ \t]*)(?=\|)")


def 표빈칸(글):
    """마크다운 표 줄(「|」 로 시작)에서 「—」 만 든 칸을 `빈칸글` 로 바꾼다. 숫자 · 다른 글 · 코드 블록은 건드리지 않는다.
    레터 게이트가 최종 레터(마크다운 · HTML 원천)를 쓸 때 부른다. 초안 · 편집본은 「—」 그대로라 게이트 구조 검사(「—」 만 있는 행)는 그대로 돈다."""
    if not isinstance(글, str) or "—" not in 글:
        return 글
    낸, 코드 = [], False
    for 줄 in 글.split("\n"):
        s = 줄.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            코드 = not 코드
        elif not 코드 and s.startswith("|"):
            while True:                                 # 이웃한 빈칸 둘이 「|」 를 나눠 쓰므로 바뀔 것이 없을 때까지
                새 = _표빈칸칸.sub(lambda m: m.group(1) + 빈칸글 + m.group(2), 줄)
                if 새 == 줄:
                    break
                줄 = 새
        낸.append(줄)
    return "\n".join(낸)


def 화면글(글):
    """화면말로 의 글만(고친 자리 없이). 표 칸 · 한 줄 글에 쓴다."""
    return 화면말로(글)[0] if isinstance(글, str) else 글


# ══════════════════════════════════════════════════════════════════ 첫 풀이 — 재무 용어 · 개념 이름에 문서 첫 등장 한 번

def 첫풀이목록():
    """용어표 「첫풀이」 — [{말, 풀이, 패턴, 병기(용어표 병기 항목 또는 None)}]. 긴 말이 먼저 자리를 차지한다."""
    if "첫풀이" not in _캐시:
        with io.open(표파일, encoding="utf-8") as f:
            목 = [x for x in (json.load(f).get("첫풀이") or []) if x.get("말") and x.get("풀이")]
        병 = {y["용어"]: y for y in 표() if y.get("꼴") == "병기"}
        병.update({y["우리말"]: y for y in 표() if y.get("꼴") == "병기" and y["우리말"] not in 병})   # 우리말 이름(「할인율」)으로도 병기 항목을 찾는다
        _캐시["첫풀이"] = sorted((dict(x, 패턴=x.get("패턴") or re.escape(x["말"]), 병기=병.get(x["말"])) for x in 목),
                              key=lambda x: -len(x["말"]))
    return _캐시["첫풀이"]


def _풀이막을곳(글, 보호=()):
    """첫 풀이를 붙이지 않는 구간 — 병기의 보호 구간(머리줄 · 코드 · 인용 · 그림 표지 · 목차 · 보호 글)에 표 줄 · 그림 제목 줄 ·
    낫표 · 코드 조각 · 괄호 안 · 링크 · 자리표시를 더한다."""
    구간 = _보호구간(글, 보호)
    i = 0
    for 줄 in 글.split("\n"):
        t = 줄.strip()
        if t.startswith("|") or (t.startswith("**") and t.endswith("**")) or t.startswith("<"):
            구간.append((i, i + len(줄)))
        i += len(줄) + 1
    for m in re.finditer(r"「[^」\n]*」|`[^`\n]*`|\([^()\n]*\)|\[[^\]\n]*\]\([^)\n]*\)|\{[^{}\n]*\}", 글):
        구간.append((m.start(), m.end()))
    return 구간


def _문장길이(글, s, e, 덧):
    """s~e 자리를 품은 문장(같은 줄 · 마침표 뒤 빈칸에서 자른다)의 길이 + 덧 글자 수."""
    줄시작 = 글.rfind("\n", 0, s) + 1
    줄끝 = 글.find("\n", e)
    줄끝 = len(글) if 줄끝 < 0 else 줄끝
    앞 = max([줄시작] + [줄시작 + m.end() for m in re.finditer(r"[.?!]\s+", 글[줄시작:s])])
    m = re.search(r"[.?!](?:\s|$)", 글[e:줄끝])
    뒤 = e + m.end() if m else 줄끝
    return len(글[앞:뒤].replace("**", "").strip()) + 덧


def 첫풀이(글, 보호=(), 목록=None, 문장상한=100):
    """문서에서 처음 나오는 줄글 자리의 재무 용어 · 개념 이름에 짧은 풀이를 붙인다(용어표 「첫풀이」) → (새 글, 고친 자리 [(시작, 끝, 옛, 새)]).
    「운전자본」 → 「운전자본(받을 돈과 재고에서 …)」. 병기 용어는 병기 꼴 괄호 안에(「가중평균자본비용(WACC, 풀이)」), 영어만 쓴 자리면 「WACC(풀이)」.
    머리줄 · 표 줄 · 그림 제목 · 코드 · 인용 · 낫표 · 괄호 안 · 보호 글에는 붙이지 않는다. 이미 괄호가 바로 뒤에 붙은 자리는 건너뛴다.
    풀이 뒤 조사는 그대로다(괄호 앞 말의 받침을 따른다). 레터 조립의 맨 끝(병기 뒤)에 한 번 댄다."""
    if not isinstance(글, str) or not 글:
        return 글, []
    구간 = _풀이막을곳(글, 보호)
    고침, 막은 = [], []
    단병 = set()                                              # 같은 병기 항목에 풀이를 두 번 달지 않는다(「WACC」 · 「할인율」 이 한 항목)
    for x in (첫풀이목록() if 목록 is None else 목록):
        병 = x.get("병기")
        후보 = []
        if 병:
            if 병["용어"] in 단병:
                continue
            앞, 뒤 = (병["우리말"], 병["용어"]) if 병.get("순서") == "우리말먼저" else (병["용어"], 병["우리말"])
            for m in re.finditer(r"%s\(%s\)" % (re.escape(앞), re.escape(뒤)), 글):
                후보.append((m.start(), m.end(), "병기"))
            for m in re.finditer(r"(?<=[가-힣])[ \t]?\(%s\)" % re.escape(뒤), 글):     # 다른 우리말 이름에 단 괄호(「가중평균자본비용(WACC)」) — 괄호 안에 풀이
                if not any(a <= m.start() < b for a, b, _g in 후보):
                    후보.append((m.start(), m.end(), "괄호"))
            for m in _영어패턴(병["용어"]).finditer(글):
                if not any(a <= m.start() < b for a, b, _g in 후보):
                    후보.append((m.start(), m.end(), "말"))
            for m in re.finditer(x["패턴"], 글):                # 본문은 우리말로 쓰므로 우리말 자리도 첫 등장 후보다
                if m.start() < m.end() and not any(a <= m.start() < b for a, b, _g in 후보):
                    후보.append((m.start(), m.end(), "말"))
        else:
            for m in re.finditer(x["패턴"], 글):
                if m.start() < m.end():
                    후보.append((m.start(), m.end(), "말"))
        된 = []
        for s, e, g in sorted(후보):
            if g == "괄호":
                if _겹침(구간, s - 1, s) or _겹침(막은, s, e):           # 괄호 자신은 「괄호 안」 이라 막힌 곳이다 — 앞 이름 자리로 본다
                    continue
            elif g == "병기":
                if _겹침(구간, s, s + len(앞)) or _겹침(막은, s, e):
                    continue
            else:
                if _겹침(구간, s, e) or _겹침(막은, s, e) or 글[e:e + 1] == "(" or 글[e:e + 2] == " (":
                    continue
                if s > 0 and re.match(r"[가-힣A-Za-z0-9_]", 글[s - 1]):
                    continue
                if e < len(글) and re.match(r"[가-힣A-Za-z0-9]", 글[e]) and not (re.match(r"[가-힣]", 글[e]) and _뒤조사.match(글, e)):
                    continue
            된.append((s, e, g))
        if not 된:
            continue
        # 검토 — 풀이는 늘 첫 등장 자리에(3분 레터 포함). 문장 길이는 게이트가 풀이를 걷고 잰다
        s, e, g = 된[0]
        막은.append((s, e))
        if 병:
            단병.add(병["용어"])
        if g in ("병기", "괄호"):
            고침.append((e - 1, e - 1, "", ", " + x["풀이"]))
        else:
            고침.append((e, e, "", "(%s)" % x["풀이"]))
    if not 고침:
        return 글, []
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


_HTML건너뜀 = ("script", "style", "head", "title", "table", "h1", "h2", "h3", "h4", "h5", "h6", "code", "pre", "template",
            "button", "label", "select", "option", "summary", "caption", "svg")
_HTML이름칸 = re.compile(r"""class\s*=\s*["'][^"']*(?:title|label|lab|lbl|kpi|pill|badge|btn|chip|tag|meta|head|cap)""", re.I)      # 카드 제목 · 단추 · 꼬리표 같은 짧은 이름 칸


def 첫풀이HTML(본문, 맞나=None):
    """HTML 문서의 보이는 글에 첫 풀이를 붙인다(듀엣) → (새 본문, 붙인 말 목록).
    스크립트 · 스타일 · 표 · 제목 · 코드 안, 자리 표시(data-k) 안의 글은 건드리지 않는다. 말마다 차례로 보이는 글 조각을 보며 처음 붙일 수 있는 자리에
    붙인다. 맞나(새 본문) 가 거짓이면(문장이 길어져 문체 검사에 걸리는 따위) 그 자리를 버리고 다음 자리를 본다."""
    조각 = re.split(r"(<[^>]+>)", 본문 or "")
    되는 = []
    막힘 = []
    for i, t in enumerate(조각):
        if i % 2:
            m = re.match(r"<\s*(/)?\s*([A-Za-z][A-Za-z0-9]*)([^>]*)>", t)
            if m:
                이름 = m.group(2).lower()
                if m.group(1):
                    if 막힘 and 막힘[-1] == 이름:
                        막힘.pop()
                elif not m.group(3).rstrip().endswith("/") and (이름 in _HTML건너뜀 or "data-k" in m.group(3) or _HTML이름칸.search(m.group(3)) or 막힘):
                    if 이름 not in ("br", "img", "meta", "link", "input", "hr"):
                        막힘.append(이름)
        elif t.strip() and not 막힘:
            되는.append(i)
    붙인 = []
    for x in 첫풀이목록():
        for i in 되는:
            새, 고침 = 첫풀이(조각[i], 목록=[x])
            if not 고침:
                continue
            후 = 조각[:i] + [새] + 조각[i + 1:]
            if 맞나 is None or 맞나("".join(후)):
                조각 = 후
                붙인.append(x["말"])
                break
    return "".join(조각), 붙인


def 풀이걷기(글):
    """첫풀이 가 붙인 풀이를 걷은 글(게이트의 괄호 세기 · 결론 대조 · 3분 레터와 본편 견줌이 풀이 없이 잰다)."""
    if not isinstance(글, str) or not 글:
        return 글
    for x in 첫풀이목록():
        글 = 글.replace(", %s)" % x["풀이"], ")").replace("(%s)" % x["풀이"], "")
    return 글


# 사용자 글에 새면 안 되는 내부 표기(쉬운 말 조사 6-1). 쉬운말점검이 센다(바꾸지는 않는다. 글쓴이가 이름으로 고쳐 쓴다)
내부표기 = (("가정 번호(A-613)", r"(?<![A-Za-z])A-\d{3}\b"),
          ("점검 번호(R- · I- · C-)", r"(?<![A-Za-z])[RIC]-\d{1,3}\b"),
          ("규칙 번호(J01)", r"(?<![A-Za-z])J\d{2}\b"),
          ("작업 기호(A2 · C2 · CP2 · V1)", r"(?<![A-Za-z0-9])(?:A[123]|B[12]|C[12]|CP[123]|V[1-5]|L2)(?![0-9A-Za-z])"),
          ("파일 · 키 이름", r"(?<![\w])[\w가-힣]+\.(?:json|py)\b|_raw/"),
          ("가정 칸 키", r"판단모형\.[가-힣]+|메타\.모드|민감도\.손잡이"),
          ("해시 조각", r"\b[0-9a-f]{10,16}\b"))


def 쉬운말점검(글):
    """사용자에게 보이는 글(확인 질문 안내 · 고침 안내 · 답안지 · 듀엣 · 정한 것 표)에 남은 키트 내부말과 내부 표기를 센다.
    돌려줌: [(줄 번호, 갈래 「내부말」 · 「내부 표기」, 낱말, 줄 앞 80자)]. 코드 조각 · 그림 표지 · 원문 인용은 보지 않는다."""
    걸린 = []
    for n, 줄 in enumerate((글 or "").split("\n"), 1):
        t = 줄.strip()
        if not t or t.startswith(("<!--", "> 원문", "```")):
            continue
        밖 = re.sub(r"`[^`]*`", " ", 줄)
        if 화면말로(밖)[1]:
            for _s, _e, 옛, _새 in 화면말로(밖)[1]:
                걸린.append((n, "내부말", 옛.strip(), t[:80]))
        for 이름, 패 in 내부표기:
            for m in re.finditer(패, 밖):
                걸린.append((n, "내부 표기 · " + 이름, m.group(0), t[:80]))
    return 걸린


def 독자구간(글):
    """(시작, 끝) 글자 자리 — `## 3분 레터` 줄부터 `# 본편`(옛 `# 깊이 층`) · `# 부록` 줄 앞까지. 없으면 None."""
    m = re.search(r"(?m)^## 3분 레터\s*$", 글)
    if not m:
        return None
    n = re.search(r"(?m)^# (?:본편\s*$|깊이 층|부록)", 글[m.end():])
    return m.start(), (m.end() + n.start()) if n else len(글)


def 독자로(글, 보호=()):
    """독자 층의 병기 · 영어 용어를 독자 말로 → (새 글, 고친 자리 [(시작, 끝, 옛 조각, 새 조각)] — `병기` 와 같은 꼴).
    머리줄 · 그림 표지 · 목차 · 보호 글은 건드리지 않는다. 뒤의 조사는 새 말의 받침으로 다시 고르고, 읽는 소리 미정(WACC) 뒤에 붙인 「 값」 은 걷는다."""
    범 = 독자구간(글)
    if not 범:
        return 글, []
    구간 = _보호구간(글, 보호)
    고침, 막은 = [], []
    for x in sorted(표(), key=lambda y: -len(y["용어"])):
        새말 = 독자말(x)
        if not 새말 or x.get("꼴") not in ("병기", "영어"):
            continue
        자리 = []
        if x.get("꼴") == "병기":
            자리 += [(m.start(), m.end()) for m in re.finditer(re.escape(x["병기꼴"]), 글)]
        for m in _영어패턴(x["용어"]).finditer(글):
            if not any(a <= m.start() < b for a, b in 자리):
                자리.append((m.start(), m.end()))
        for s, e in sorted(자리):
            if not (범[0] <= s and e <= 범[1]) or _안(구간, s, e) or _겹침(막은, s, e):
                continue
            막은.append((s, e))
            if x.get("받침") == "미정" and 글[e:e + 2] == " 값":
                e += 2
            조 = _조사다시(글, e, 새말)
            if 조:
                n, 새조 = 조
                고침.append((s, e + n, 글[s:e + n], 새말 + 새조))
            else:
                고침.append((s, e, 글[s:e], 새말))
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


def _판정어들():
    """정합설정 「판정어.말」 — 독자 글(본편 · 부록 포함)에서 우리말로 바꾸는 영문 판정어(1.1.2)."""
    try:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "정합설정.json")
        return list(((json.load(io.open(p, encoding="utf-8")).get("판정어") or {}).get("말")) or [])
    except (OSError, ValueError):
        return []


def 판정어로(글, 보호=()):
    """1.1.2 — 영문 판정어(Possible · Plausible · Probable · shift · change · break)를 레터 전체(3분 레터 · 본편 · 부록)에서 용어표 「독자」 말로
    → (새 글, 고친 자리). 병기 꼴(「shift(세부 조정)」)은 우리말 하나로 접는다. 머리줄 · 코드 블록 · 인용 · 보호 글은 그대로."""
    말 = set(_판정어들())
    if not 말:
        return 글, []
    구간 = _보호구간(글, 보호)
    고침, 막은 = [], []
    for x in sorted(표(), key=lambda y: -len(y["용어"])):
        새말 = 독자말(x)
        if x.get("용어") not in 말 or not 새말:
            continue
        자리 = []
        if x.get("병기꼴"):
            자리 += [(m.start(), m.end()) for m in re.finditer(re.escape(x["병기꼴"]), 글)]
        for m in _영어패턴(x["용어"]).finditer(글):
            if not any(a <= m.start() < b for a, b in 자리):
                자리.append((m.start(), m.end()))
        for s, e in sorted(자리):
            if _안(구간, s, e) or _겹침(막은, s, e):
                continue
            막은.append((s, e))
            조 = _조사다시(글, e, 새말)
            if 조:
                n, 새조 = 조
                고침.append((s, e + n, 글[s:e + n], 새말 + 새조))
            else:
                고침.append((s, e, 글[s:e], 새말))
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


def 관할로(글, 보호=(), 관할="KR"):
    """1.1.2 — 대상회사 관할에 맞지 않는 제도 용어를 정합설정 「관할.<관할>.치환」 으로 → (새 글, 고친 자리). 보호 구간은 그대로."""
    try:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "정합설정.json")
        표_ = ((((json.load(io.open(p, encoding="utf-8")).get("관할") or {}).get(관할)) or {}).get("치환")) or []
    except (OSError, ValueError):
        표_ = []
    if not 표_:
        return 글, []
    구간, 코드, i = [], False, 0                              # 머리줄은 바꾼다(제도 용어는 제목에서도 틀린다) — 코드 · 인용 · 표지 · 보호 글만 그대로
    for 줄 in 글.split(chr(10)):
        t = 줄.strip()
        if t.startswith("```"):
            코드 = not 코드
            구간.append((i, i + len(줄)))
        elif 코드 or t.startswith((">", "<!--")):
            구간.append((i, i + len(줄)))
        i += len(줄) + 1
    for g in 보호 or ():
        if g and len(g) >= 2:
            구간 += [(m.start(), m.end()) for m in re.finditer(re.escape(g), 글)]
    고침, 막은 = [], []
    for a, b in sorted(표_, key=lambda t: -len(t[0])):
        for m in re.finditer(re.escape(a), 글):
            s, e = m.start(), m.end()
            if _겹침(막은, s, e) or _겹침(구간, s, e):
                continue
            막은.append((s, e))
            고침.append((s, e, a, b))
    고침.sort()
    낸, i = [], 0
    for s, e, _옛, 새 in 고침:
        낸.append(글[i:s])
        낸.append(새)
        i = e
    낸.append(글[i:])
    return "".join(낸), 고침


def 독자점검(글):
    """게이트 ⑬ — 독자 층에 남은 조어(용어표 「조어」 — 머리줄 포함) · 「독자」 칸이 있는 영어 용어 → [(오류, 줄, 항목, 조각)].
    실무 표준 용어(영어 · 약어 포함)는 통과, 조어는 오류."""
    범 = 독자구간(글)
    if not 범:
        return []
    구간 = _보호구간(글)
    낸 = []
    for x in 조어목록():
        for m in re.finditer(re.escape(x["조어"]), 글, ):
            if 범[0] <= m.start() < 범[1]:
                줄시작 = 글.rfind(chr(10), 0, m.start()) + 1
                줄끝 = 글.find(chr(10), m.end())
                낸.append(("오류", _줄번호(글, m.start()), "용어:독자 층의 조어 「%s」 → 표준 용어 「%s」" % (x["조어"], x["표준"]),
                           글[줄시작:줄끝 if 줄끝 >= 0 else len(글)].strip()[:90]))
    for x in 표():
        if not 독자말(x) or x.get("꼴") not in ("병기", "영어"):
            continue
        for m in _영어패턴(x["용어"]).finditer(글, 범[0], 범[1]):
            if not _안(구간, m.start(), m.end()):
                줄시작 = 글.rfind("\n", 0, m.start()) + 1
                줄끝 = 글.find("\n", m.end())
                낸.append(("오류", _줄번호(글, m.start()), "용어:독자 층의 영어 「%s」 → 「%s」" % (x["용어"], 독자말(x)),
                           글[줄시작:줄끝 if 줄끝 >= 0 else len(글)].strip()[:90]))
    return 낸


def 조각옮기기(조각들, 옛글, 고침):
    """옛 글에 든 조각(원고 따위)이 병기로 바뀐 꼴 — 조각마다 옛 글의 자리를 찾아 그 안의 고침을 얹은 새 조각 목록(바뀐 것만)."""
    낸 = []
    for g in 조각들 or ():
        if not g:
            continue
        for m in re.finditer(re.escape(g), 옛글):
            s0, e0 = m.start(), m.end()
            안 = [(s, e, 새) for s, e, _옛, 새 in 고침 if s0 <= s and e <= e0]
            if not 안:
                continue
            조, i = [], s0
            for s, e, 새 in 안:
                조.append(옛글[i:s])
                조.append(새)
                i = e
            조.append(옛글[i:e0])
            새조각 = "".join(조)
            if 새조각 != g and 새조각 not in 낸:
                낸.append(새조각)
    return 낸


# ══════════════════════════════════════════════════════════════════ 점검 — 게이트 ⑬ 의 용어 항목

def _줄번호(글, i):
    return 글.count("\n", 0, i) + 1


def _우리말패턴(x):
    return re.compile(r"(?<![가-힣])" + re.escape(x["우리말"]))


def 점검(글):
    """→ [(등급, 줄, 항목, 조각)]. 머리줄 · 코드는 건너뛴다(머리줄은 영어 꼴 · 우리말 꼴을 보지 않는다 — 절 이름은 「Narrative」 그대로)."""
    구간0 = _보호구간(글)
    범 = 독자구간(글)
    구간 = 구간0 + ([범] if 범 else [])                       # 독자 층은 쉬운 말로 쓴다 — 병기 · 우리말 점검은 깊이 층부터(독자점검이 영어를 본다)
    낸 = 독자점검(글)
    막은 = []
    병전부 = 병기자리(글)

    def 조각(s, e):
        줄시작 = 글.rfind("\n", 0, s) + 1
        줄끝 = 글.find("\n", e)
        return 글[줄시작:줄끝 if 줄끝 >= 0 else len(글)].strip()[:90]
    for x in sorted(표(), key=lambda y: -len(y["용어"])):
        꼴 = x.get("꼴")
        if 꼴 == "병기":
            자리 = [(s, e, g) for s, e, g in _자리들(글, x, 막은) if not _안(구간, s, e)]
            for s, e, _g in 자리:
                막은.append((s, e))
            if 자리:
                s, e, g = 자리[0]
                if g != "병기":
                    낸.append(("경보", _줄번호(글, s), "용어:첫 등장에 병기가 없다 「%s」 → 「%s」" % (x["용어"], x["병기꼴"]), 조각(s, e)))
                for s, e, g in 자리[1:]:
                    if g == "병기":
                        낸.append(("경보", _줄번호(글, s), "용어:두 번째부터 병기했다 「%s」" % x["병기꼴"], 조각(s, e)))
            # 병기 꼴이 표와 다르다 — 순서가 뒤집혔거나 괄호 앞에 빈칸
            영, 우 = re.escape(x["용어"]), re.escape(x["우리말"])
            for 패 in (r"(?<![A-Za-z0-9])%s\s*\(\s*%s\s*\)" % (영, 우) if x.get("순서") == "우리말먼저" else r"%s\s*\(\s*%s\s*\)" % (우, 영),
                      (r"%s\s+\(\s*%s\s*\)" % (우, 영)) if x.get("순서") == "우리말먼저" else (r"(?<![A-Za-z0-9])%s\s+\(\s*%s\s*\)" % (영, 우))):
                for m in re.finditer(패, 글):
                    if not _안(구간, m.start(), m.end()):
                        낸.append(("오류", _줄번호(글, m.start()), "용어:병기 꼴이 용어표와 다르다 「%s」 → 「%s」" % (m.group(0), x["병기꼴"]),
                                   조각(m.start(), m.end())))
            for s, e, g in 자리[1:]:                    # 첫 등장 뒤에는 우리말로 쓴다(영어가 남으면 경보)
                if g == "영어":
                    낸.append(("경보", _줄번호(글, s), "용어:첫 등장 뒤에 영어가 남았다 「%s」 → 「%s」" % (x["용어"], x["우리말"]), 조각(s, e)))
        elif 꼴 == "영어":
            for 금 in x.get("금지") or []:
                for m in re.finditer(re.escape(금), 글):
                    if not _안(구간0, m.start(), m.end()):
                        낸.append(("오류", _줄번호(글, m.start()), "용어:「%s」 는 영어로만 쓴다(「%s」 금지)" % (x["용어"], 금),
                                   조각(m.start(), m.end())))
        elif 꼴 == "한국어":
            for 금 in x.get("금지") or []:
                for m in _영어패턴(금).finditer(글):
                    if not _안(구간0, m.start(), m.end()):
                        낸.append(("오류", _줄번호(글, m.start()), "용어:「%s」 는 우리말로 쓴다(「%s」 금지)" % (x["용어"], 금),
                                   조각(m.start(), m.end())))
    return sorted(set(낸), key=lambda t: (t[1], t[2]))


# 도구 진단 글(동인진단 · 거친바퀴 범위 출처)이 「엔진」 을 쓰는 꼴. 이 글에는 회사의 항목 이름 · 공시 인용이 섞이므로 이 꼴만 바꾼다.
# 앞에 글자가 붙은 말(「한화엔진」 · 「HD현대엔진」)과 다른 뒷말(「선박용 엔진 매출」 · 「엔진 부품」)은 건드리지 않는다
도구엔진말 = re.compile(r"(?<![가-힣A-Za-z0-9])엔진(?=\s?자(?![가-힣])| 자리가 있는|의 유지율| \d{1,2}번 )")


def 내부어풀기(글, 섞인글=False):
    """키트가 지은 이름 · 규칙 글을 독자 글에 실을 때 작업 내부어 「엔진」 을 「평가 모형」 으로 바꾼다(레터 `정못글` 과 같은 말).
    「엔진자」(엔진이 그 칸을 읽는 자)는 「평가 모형 자」 로 띄운다. 받침이 같아(진 · 형) 뒤의 조사는 그대로 맞다. 글이 아니면 그대로.
    회사명 · 평가자 글 · 공시 근거 · 원문 인용에는 쓰지 않는다(「한화엔진」 이 「한화평가 모형」 이 된다).
    `섞인글` 이면 그런 글이 섞인 도구 진단 글로 보고 `도구엔진말` 자리만 바꾼다."""
    if not isinstance(글, str) or "엔진" not in 글:
        return 글
    if 섞인글:
        return 도구엔진말.sub(lambda m: "평가 모형 " if 글[m.end():m.end() + 1] == "자" else "평가 모형", 글)
    return re.sub(r"엔진", "평가 모형", re.sub(r"엔진(?=자(?![가-힣]))", "평가 모형 ", 글))


def 영어로(글):
    """우리말 풀이(병기 용어의 우리말만 쓴 자리 · 영어 꼴 용어의 금지 풀이)를 영어 용어로 → (새 글, 고친 수). 병기 꼴 안은 건드리지 않는다.
    뒤에 붙은 조사는 영어 용어의 읽는 소리로 다시 고른다(용어.병기 와 같은 규칙)."""
    if not isinstance(글, str) or not 글:
        return 글, 0
    수 = 0
    병전부 = 병기자리(글)
    바꿀 = []
    for x in sorted(표(), key=lambda y: -len(y.get("우리말") or "")):
        말들 = []
        # 병기 용어의 우리말은 그대로 둔다(본문은 우리말 · 영어는 첫 등장 괄호에만)
        if x.get("꼴") == "영어":
            말들 += list(x.get("금지") or [])
        for 말 in 말들:
            for m in re.finditer(r"(?<![가-힣])" + re.escape(말) + r"(?:\s?\(" + re.escape(x["용어"]) + r"\))?", 글):
                s, e = m.start(), m.end()                    # 「고대역폭 메모리(HBM)」 처럼 영어를 괄호에 단 꼴은 괄호까지 걷는다
                if any(a <= s < b for a, b in 병전부) or any(not (e <= a or b <= s) for a, b, _x in 바꿀):
                    continue
                바꿀.append((s, e, x["용어"]))
    if not 바꿀:
        return _조사붙이기(글)
    낸, i = [], 0
    for s, e, 새 in sorted(바꿀):
        낸.append(글[i:s])
        조 = _조사다시(글, e, 새)
        if 조:
            낸.append(새 + 조[1])
            i = e + 조[0]
        else:
            낸.append(새)
            i = e
        수 += 1
    낸.append(글[i:])
    새글, n = _조사붙이기("".join(낸))
    return 새글, 수 + n


def _조사붙이기(글):
    """영어 용어 뒤에 띄어 쓴 조사(「DRAM 과」 · 「ROIC 를」)를 붙이고 읽는 소리로 다시 고른다 → (새 글, 고친 수). 읽는 소리가 정해지지
    않은 말(WACC)은 「값」 을 넣는다(「WACC 를」 → 「WACC 값을」)."""
    import 레터                                                    # noqa: PLC0415
    수 = 0
    짝들 = "|".join(sorted({x for 짝 in 조사짝 for x in 짝}, key=len, reverse=True))
    for x in sorted((y for y in 표() if y.get("꼴") in ("병기", "영어") and y.get("받침")), key=lambda y: -len(y["용어"])):
        패 = re.compile(r"(?<![A-Za-z0-9])(%s) (%s)(?=[\s.,)」·:;!?]|$)" % (re.escape(x["용어"]), 짝들))

        def 바꿈(m):
            짝 = next(((있, 없) for 있, 없 in 조사짝 if m.group(2) in (있, 없)), None)
            if 짝 and m.group(2) == 짝[0] and 짝[0].startswith("이") and len(짝[0]) == 2 and x.get("받침") != "미정":
                return m.group(1) + m.group(2)                 # 서술격 조사의 온꼴(「NAND 이고」 → 「NAND이고」)은 그대로 붙인다
            return m.group(1) + 레터.조사(m.group(1), 짝[0], 짝[1]) if 짝 else m.group(0)
        글, n = 패.subn(바꿈, 글)
        수 += n
    return 글, 수


_고칠키 = ("서사", "서사연결", "서술", "시나리오이야기", "독자근거", "관측", "Narrative", "신호", "3P", "검토의견")
_자리표시 = re.compile(r"\{[^{}]*\}")


def _자리표시밖만(글):
    """영어로() 를 자리표시(「{R:기준:요약:영구가치비중}」 · 「{A:30:기준:FY2027E}」) 밖에만 — 키 안의 「영구가치」 를 고치면 자리표시가 깨진다.
    → (새 글, 고친 수)."""
    낸, 수, i = [], 0, 0
    for m in _자리표시.finditer(글):
        새, n = 영어로(글[i:m.start()])
        낸 += [새, m.group(0)]
        수 += n
        i = m.end()
    새, n = 영어로(글[i:])
    낸.append(새)
    return "".join(낸), 수 + n


def 고치기(d, 전부=False):
    """JSON 의 글을 영어로() — 가정 파일은 독자층 글 키만, 전부=True 면 모든 글. → (새 d, [(자리, 옛, 새)])."""
    고친 = []

    def 걷기(v, 자리):
        if isinstance(v, str):
            새, n = _자리표시밖만(v)
            새, 옛고침 = 옛말로(새)                        # 옛말도 지금 말로(용어표 「옛말」)
            if n or 옛고침:
                고친.append((자리, v, 새))
            return 새
        if isinstance(v, dict):
            return {k: 걷기(x, "%s.%s" % (자리, k) if 자리 else "%s" % k) for k, x in v.items()}
        if isinstance(v, list):
            return [걷기(x, "%s[%d]" % (자리, i)) for i, x in enumerate(v)]
        return v
    if 전부:
        return 걷기(d, ""), 고친
    d = dict(d)
    for k in _고칠키:
        if k in d:
            d[k] = 걷기(d[k], k)
    return d, 고친


def 표점검():
    """용어표의 꼴 — 필수 칸 · 목록 밖 값 · 겹치는 이름. → 걸린 목록."""
    걸린 = []
    본 = set()
    for x in 표():
        e = x.get("용어")
        if not e:
            걸린.append("용어 칸이 빈 항목 — %s" % x)
            continue
        if e in 본:
            걸린.append("겹친 용어 — %s" % e)
        본.add(e)
        if x.get("꼴") not in 꼴들:
            걸린.append("%s — 꼴은 %s 가운데 하나다" % (e, " · ".join(꼴들)))
        if x.get("꼴") == "병기" and (not x.get("우리말") or x.get("순서") not in ("우리말먼저", "영어먼저")):
            걸린.append("%s — 병기 용어에는 우리말 · 순서(우리말먼저 · 영어먼저)가 있어야 한다" % e)
        if x.get("꼴") in ("병기", "영어") and x.get("받침") not in 받침들:
            걸린.append("%s — 받침은 %s 가운데 하나다" % (e, " · ".join(받침들)))
    return 걸린


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    인자 = sys.argv[1:]
    if 인자 and 인자[0] in ("--쉬운말", "--쉬운말고치기"):
        # 사용자에게 보내는 글(확인 질문 안내 · 고침 안내 · 답안지)을 보내기 전에 센다 · 고친다
        고침 = 인자[0] == "--쉬운말고치기"
        파일들 = [x for x in 인자[1:] if not x.startswith("--")]
        if "--낼" in 인자:
            파일들 = [x for x in 파일들 if x != 인자[인자.index("--낼") + 1]]
        총 = 0
        사람답 = [p for p in 파일들 if "사람답" in os.path.abspath(p).replace("\\", "/").split("/")]
        if 고침 and 사람답:            # 사람 답 파일은 사람이 한 말을 그대로 옮긴 것이고 해시가 사람근거다. 고치지 않는다
            print("입력 오류: 사람 답 파일(_raw/사람답/)은 고치지 않는다. %s" % " · ".join(사람답))
            raise SystemExit(2)
        for p in 파일들:
            글 = io.open(p, encoding="utf-8").read()
            if 고침:
                인용 = [m.group(0) for m in re.finditer(r"「[^」\n]*」", 글)]     # 낫표 안은 사람 말 · 원문 · 키 이름일 수 있어 그대로
                새, 고친 = 화면말로(글, 인용)
                낼 = 인자[인자.index("--낼") + 1] if "--낼" in 인자 and len(파일들) == 1 else p
                with io.open(낼, "w", encoding="utf-8", newline=chr(10)) as f:
                    f.write(새)
                print("쉬운 말 고치기: %s · %d곳 · 낸 곳 %s" % (p, len(고친), 낼))
                글 = 새
            걸린 = 쉬운말점검(글)
            for n, 갈, 말, 줄 in 걸린:
                print("  %s:%d  %s 「%s」  %s" % (os.path.basename(p), n, 갈, 말, 줄))
            print("쉬운 말 점검: %s · 내부말 %d · 내부 표기 %d" % (
                p, sum(1 for x in 걸린 if x[1] == "내부말"), sum(1 for x in 걸린 if x[1] != "내부말")))
            import 발동장부 as _발                                  # noqa: PLC0415  고쳐 다시 세기 셈(상한 다시돌기상한)
            쓴곳 = 낼 if 고침 else p                                 # 센 글이 놓인 곳(--낼 이면 낸 파일). 회차 밖(사본 · 시험)이면 raw 가 없어 적지 않는다
            안내 = _발.쉬운말고리(_발.raw찾기(쓴곳), os.path.basename(p), [x[2] for x in 걸린])
            if 안내:
                print("  " + 안내)
            총 += len(걸린)
        raise SystemExit(1 if 총 else 0)
    if 인자 and 인자[0] == "--고치기":
        p = 인자[1]
        d = json.load(io.open(p, encoding="utf-8"))
        가정꼴 = isinstance(d, dict) and "스키마버전" in d
        새, 고친 = 고치기(d, 전부=not 가정꼴)
        for 자리, 옛, 새글 in 고친:
            print("  %s · %s → %s" % (자리, 옛[:100], 새글[:100]))
        낼 = 인자[인자.index("--낼") + 1] if "--낼" in 인자 else p
        with io.open(낼, "w", encoding="utf-8", newline=chr(10)) as f:
            json.dump(새, f, ensure_ascii=False, indent=1)
            f.write(chr(10))
        print("용어 고치기 — %d곳 → %s" % (len(고친), 낼))
        raise SystemExit(0)
    if not 인자 or 인자[0] == "--점검":
        걸린 = 표점검()
        for x in 걸린:
            print("  · %s" % x)
        print("용어표 — %d개 · 걸린 것 %d" % (len(표()), len(걸린)))
        raise SystemExit(1 if 걸린 else 0)
    글 = io.open(인자[0], encoding="utf-8").read()
    걸린 = 점검(글)
    for 등급, n, 항목, 조 in 걸린:
        print("%s  %4d행  %s  %s" % (등급, n, 항목, 조))
    print("용어 점검 — 오류 %d · 경보 %d" % (sum(1 for x in 걸린 if x[0] == "오류"), sum(1 for x in 걸린 if x[0] == "경보")))
    raise SystemExit(1 if any(x[0] == "오류" for x in 걸린) else 0)


if __name__ == "__main__":
    main()


# 1.1.9 — 권유어(매수 · 매도)가 회계 · 법령 용어 안에 든 자리. 권유어 · 금지어 검사 전에 걷는다(종전에는 「매도가능 채무증권」 ·
#   「주식매수청구권」 이 권유로 걸려 레터 · 인터랙티브 합본이 막혔다 — 유니버스 B 본진). 걷는 것은 이 용어뿐이다
회계용어속권유 = re.compile(r"매도\s?가능|(?:주식)?매수\s?(?:청구권|선택권)|매수\s?가격\s?조정")


def 권유어밖(글):
    """글에서 회계 · 법령 용어 안의 「매수 · 매도」 를 걷은 글(권유어 · 금지어 검사용 — 레터에 싣는 글이 아니다)."""
    return 회계용어속권유.sub(" ", 글 or "")
