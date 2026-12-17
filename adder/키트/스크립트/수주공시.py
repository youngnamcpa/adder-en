# -*- coding: utf-8 -*-
"""수주공시: 단일판매 · 공급계약 공시의 본문을 읽어 계약 장부를 만들고, 계약기간에 비례해 분기 · 연도별 인도 예정액을 나눈다.

왜 만들었나
  `수시공시.py` 는 단일판매 · 공급계약 공시를 제목으로만 가른다(투자가 아니므로 본문을 받지 않는다 · `원문필요`). 그래서 수주 산업의
  「이미 받은 주문에서 앞으로 나올 매출」 을 공시로 셀 길이 없었다. 이 도구는 그 본문(계약금액 · 계약기간 시작 · 종료 · 계약상대 · 최근 매출액 대비)을
  읽어 `_raw/수주공시.json` 에 계약 장부로 남기고, 계약기간 일수에 비례해 나눈 인도 예정표를 낸다.
  `수시공시.py` 의 동작은 바꾸지 않는다(그 산출을 읽는 투자 도구의 값이 그대로다). 원문은 같은 폴더 `_raw/수시공시원문/` 에 받아 함께 쓴다.

공시 서식(원문 확인)
  체결: 1. 판매 · 공급계약 구분 · 체결계약명 / 2. 계약내역(계약금액(원) · 최근매출액(원) · 매출액대비(%) · 대규모법인여부) / 3. 계약상대 /
        4. 판매 · 공급지역 / 5. 계약기간(시작일 · 종료일) / 6. 주요 계약조건 / 7. 계약(수주)일자 / 8. 공시유보 / 9. 기타 투자판단 관련 중요사항(글)
  해지: 해지계약명 · 해지금액 · 계약기간 · 해지 주요사유 · 해지일자 · 관련공시(원 체결 공시일들)
  정정: 머리 표(정정일자 · 정정관련 공시서류제출일 · 정정사유 · 정정전 / 정정후) 뒤에 고친 서식 전체가 다시 온다
  외화 계약: 9 절 글에 「상기 계약금액은 YYYY-MM-DD 일자 매매기준환율인 1USD = n원을 적용」 꼴로 적는다. 환산 기준일은 공시일이 아니라
  그 글에 적힌 날이다(계약일 무렵. 계약일 앞 영업일인 경우도 있다). 도구는 그 환율 · 기준일 · 외화 금액(원 ÷ 환율)을 장부에 남기고, 안분은 공시된 원화 금액 그대로 한다(다시 환산하지 않는다)

안분(근사)
  계약금액 × (구간 안 일수 ÷ 계약기간 일수). 진행률 인식은 원가 투입 기준이라 기간 비례는 근사다. S 곡선 비율은 근거 없는 고정이라 두지 않는다.
  정정은 평가기준일까지 공시된 것만 그 시점 값에 반영한다. 해지는 해지일자(공시일)가 평가기준일 이하면 해지일 뒤 몫을 뺀다(일부 해지는 해지금액만큼 비율로).
  공시 기준 미만 계약 · 공시하지 않은 종속회사 계약 · 수리 · 기타 매출은 빠진다. 그래서 이 표는 매출의 바닥이지 매출 추정이 아니다.

명령
  python 스크립트/수주공시.py 받기 --회사 <고유번호> --기준일 YYYY-MM-DD [--raw _raw] [--해수 6] [--조회일 YYYY-MM-DD]
  python 스크립트/수주공시.py 짓기 --기준일 YYYY-MM-DD [--raw _raw]                                   # 네트워크 0
  python 스크립트/수주공시.py 안분 --기준일 T --재무기준일 F [--raw _raw] [--결산월 12] [--까지 2030]     # 네트워크 0 · 표를 찍는다
낸 것: `_raw/dart_수주공시목록.json`(list.json 응답 중 계약 공시 · 원천) · `_raw/수시공시원문/<접수번호>.xml`(원천) · `_raw/수주공시.json`(「수주공시/1」).
값에 잇지 않는다. 자체검사 87 이 「공시된 계약으로 본 앞으로 n년 인도 예정액 대 ADDER 매출 추정」 대조 줄을 낸다(경보). 설정 `수주공시설정.json`.
빈 곳(값 불변): 계약기간이 빈칸이거나 정정으로 종료일이 미정이 된 계약은 인도 예정에 못 넣는다. 그 건수 · 계약 금액 합(`안분` 의 「기간없음」)과
  공시가 매출을 덮는 비율(`덮음`: 다음 회계연도 공시 인도 예정 ÷ 재무기준일까지 최근 네 분기 매출, 문턱 `덮음문턱`)을 87 목록 · 갭해석 · 레터 시나리오 절에
  한 줄로 싣는다. 기간 없는 계약은 평가기준일이 든 해를 포함한 최근 `기간없음해수` 해에 공시된 것만 센다.
종료 코드 0 통과 · 1 발견(한도 초과로 멈춤) · 2 입력오류. 키는 환경변수에서만 읽고 찍지 않는다. 회사 · 업종 이름은 이 도구에 없다.
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
import 수시공시 as 수시                              # noqa: E402
from 종료코드 import 통과, 발견, 입력오류             # noqa: E402

형식 = "수주공시/1"
목록파일 = "dart_수주공시목록.json"
출력파일 = "수주공시.json"
설정파일 = os.path.join(여기, "수주공시설정.json")


def 설정읽기(p=None):
    with io.open(p or 설정파일, encoding="utf-8") as f:
        return json.load(f)


def _날(s):
    return datetime.date.fromisoformat(s) if s else None


# ══════════════════════════════════════════════════════════ 본문 읽기

_환율꼴 = re.compile(r"(\d{4}\s*[-.]\s*\d{1,2}\s*[-.]\s*\d{1,2})\s*일?\s*자?\s*의?\s*([가-힣]*환율)\s*인?\s*\(?\s*1\s*([A-Z]{3})\s*=\s*([\d,]+(?:\.\d+)?)\s*원")


def 환율읽기(글):
    """9 절 글의 환산 기준: {통화 · 환율 · 기준일 · 종류} | None. 「YYYY-MM-DD일자 매매기준환율인 1USD = 1,194.30원」 꼴."""
    m = _환율꼴.search(re.sub(r"\s+", " ", 글 or ""))
    if not m:
        return None
    v = 수시.수(m.group(4))
    if not v:
        return None
    return {"통화": m.group(3), "환율": v, "기준일": 수시.날짜(m.group(1)), "종류": m.group(2)}


def 문서읽기(html):
    """계약 공시 본문 하나: 칸 사전. 못 읽은 칸은 None. 정정 머리 표는 칸에서 빼고 `정정` 에 따로 둔다."""
    kv = [x for _, 격 in 수시.표들(html) if not 수시._정정표인가(격) for x in 수시.칸값들(격)]
    글 = 수시._글(html)

    def 찾(꼴, 제외=None):
        return 수시._찾기(kv, 꼴, 제외)[1]

    금 = 찾(r"확정계약금액|계약금액|해지금액", 제외=r"최근|대비|자기자본")
    낸 = {
        "구분": 찾(r"계약\s*구분|해지\s*구분"),
        "계약명": 찾(r"체결계약명|해지계약명|계약명|세부\s*내용"),
        "금액원": 수시.수(금),
        "최근매출액원": 수시.수(찾(r"최근\s*매출액", 제외=r"대비")),
        "매출액대비": None,
        "상대": 찾(r"계약\s*상대"),
        "지역": 찾(r"공급\s*지역"),
        "시작": 수시.날짜(찾(r"계약\s*기간.*시작|^시작일")),
        "끝": 수시.날짜(찾(r"계약\s*기간.*종료|^종료일")),
        "계약일": 수시.날짜(찾(r"계약\s*\(?\s*수주\s*\)?\s*일(?:자)?$|수주일자|계약일자")),
        "해지일": 수시.날짜(찾(r"해지\s*일자")),
        "해지사유": 찾(r"해지\s*주요\s*사유"),
        "관련공시일": sorted({d for d in (수시.날짜(x) for x in re.findall(r"20\d\d-\d\d-\d\d", 찾(r"관련\s*공시") or "")) if d}),
        "환산": 환율읽기(글),
        "정정": 수시.정정읽기(html),
    }
    대 = 수시.수(찾(r"매출액\s*대비"))
    if 대 is not None:
        낸["매출액대비"] = round(대 / 100.0, 6)
    for k in ("구분", "계약명", "상대", "지역", "해지사유"):
        if 낸[k]:
            낸[k] = re.sub(r"\s+", " ", 낸[k]).strip()[:120]
    if 낸["환산"] and 낸["금액원"]:
        낸["환산"]["외화금액"] = round(낸["금액원"] / 낸["환산"]["환율"], 2)
    return 낸


# ══════════════════════════════════════════════════════════ 장부 짓기

def 종류(제목, 설정):
    t = 수시.제목정리(제목)
    if not re.search(설정["제목꼴"], t):
        return None
    return "해지" if re.search(설정["해지꼴"], t) else "체결"


def _같은계약(a, b):
    """정정 · 첨부추가가 원 계약과 같은가. 계약일 · 계약명 · 상대 · 시작 가운데 둘이 같으면 같다고 본다."""
    셈 = 0
    for k in ("계약일", "계약명", "상대", "시작"):
        if a.get(k) and b.get(k) and a[k] == b[k]:
            셈 += 1
    return 셈 >= 2


_칸들 = ("계약명", "구분", "금액원", "최근매출액원", "매출액대비", "상대", "지역", "시작", "끝", "계약일", "환산")


def _지금값(c):
    """원 계약에 이미 붙은 정정을 차례로 덮은 값(정정전 값과 맞댈 때 쓴다)."""
    v = {k: c.get(k) for k in _칸들}
    for 정 in sorted(c.get("정정") or [], key=lambda z: (z.get("공시일") or "", z.get("접수번호") or "")):
        for k in _칸들:
            if 정.get(k) not in (None, ""):
                v[k] = 정[k]
        if 정.get("끝미정"):
            v["끝"] = None
    return v


def _정정전맞음(c, 정):
    """정정 머리 표의 정정전 값(종료일 · 시작일 · 금액)이 후보 c 의 지금 값과 맞는가. 비교할 칸이 없으면 None."""
    v = _지금값(c)
    본, 맞 = 0, True
    for 항, 전, _후 in 정.get("바뀐") or []:
        h = re.sub(r"\s+", "", 항 or "")
        if re.search(r"종료", h):
            k, 값 = "끝", 수시.날짜(전)
        elif re.search(r"시작", h):
            k, 값 = "시작", 수시.날짜(전)
        elif re.search(r"계약금액", h) and not re.search(r"최근|대비", h):
            m = re.match(r"\s*([\d,]+(?:\.\d+)?)", 전 or "")         # 「1,013,700,000,000 12.1」 처럼 대비(%)가 붙어 온다
            k, 값 = "금액원", 수시.수(m.group(1)) if m else None
        else:
            continue
        if 값 is None:
            continue
        본 += 1
        if v.get(k) is None or (abs(v[k] - 값) > 0.5 if k == "금액원" else v[k] != 값):
            맞 = False
    return 맞 if 본 else None


def _서식맞음셈(c, 정):
    """정정 공시에 다시 온 서식 전체의 끝 · 시작 · 금액 · 계약명이 후보 c 의 지금 값과 몇 칸 같은가."""
    v = _지금값(c)
    return sum(1 for k in ("끝", "시작", "금액원", "계약명") if 정.get(k) is not None and v.get(k) == 정.get(k))


def _끝미정(바뀐):
    """정정후 종료일이 날짜가 아니면(「-」 · 「미정」) True."""
    for 항, _전, 후 in 바뀐 or []:
        if re.search(r"종료", re.sub(r"\s+", "", 항 or "")) and not 수시.날짜(후):
            return True
    return False


def 짓기(raw, 기준일, 설정=None):
    설정 = 설정 or 설정읽기()
    목 = 수시._읽기(os.path.join(raw, 목록파일))
    if not isinstance(목, dict) or not isinstance(목.get("목록"), list):
        raise ValueError("계약 공시 목록이 없다. `수주공시.py 받기` 로 받는다(%s)" % os.path.join(raw, 목록파일))
    계약, 해지들, 정정들, 확인불가 = [], [], [], []
    for it in sorted(목["목록"], key=lambda z: z.get("rcept_no") or ""):
        제목 = (it.get("report_nm") or "").strip()
        k = 종류(제목, 설정)
        if not k:
            continue
        접수 = it.get("rcept_no")
        공시일 = 수시.날짜(it.get("rcept_dt") or (접수 or "")[:8])
        html, 파일 = 수시.원문읽기(raw, 접수)
        if not html:
            확인불가.append({"접수번호": 접수, "공시일": 공시일, "제목": 수시.제목정리(제목), "원인": "원문을 받지 않았다(금액 · 기간 빈칸)"})
            continue
        읽 = 문서읽기(html)
        줄 = {"접수번호": 접수, "공시일": 공시일, "제목": 수시.제목정리(제목), "출처": "DART 접수 %s" % 접수, "기준일뒤": bool(공시일 and 공시일 > 기준일)}
        줄.update({c: 읽.get(c) for c in _칸들})
        if k == "해지":
            줄.update({"해지일": 읽.get("해지일") or 공시일, "해지사유": 읽.get("해지사유"), "관련공시일": 읽.get("관련공시일") or []})
            해지들.append(줄)
            continue
        if 수시.정정인가(제목) or re.match(r"^\s*\[첨부(?:추가|정정)\]", 제목):
            줄["원공시일"] = (읽.get("정정") or {}).get("원공시일")
            줄["정정사유"] = (읽.get("정정") or {}).get("정정사유")
            줄["바뀐"] = [list(x) for x in ((읽.get("정정") or {}).get("바뀐") or [])][:20]
            줄["끝미정"] = _끝미정(줄["바뀐"])
            if 줄["끝미정"]:
                줄["끝"] = None
            정정들.append(줄)
            continue
        줄.update({"정정": [], "해지": None})
        계약.append(줄)
    # 정정 사슬. 원공시일이 같은 계약 가운데 같은 계약(계약일 · 계약명 · 상대 · 시작 중 둘)을 고른다. 원공시일이 없으면(첨부추가) 같은 계약 가운데 가장 늦은 앞 공시.
    # 같은 날 같은 조건의 쌍둥이 계약이면 정정 머리 표의 정정전 값(종료일 · 시작일 · 금액)이 지금 값과 맞는 쪽 하나만 고른다. 못 가르면 확인불가
    이은 = {}                                                # 정정 접수번호: 원 계약(정정의 정정은 원공시일이 앞 정정의 공시일이다)
    for 정 in 정정들:
        후보 = [c for c in 계약 if 정.get("원공시일") and c["공시일"] == 정["원공시일"]]
        후보 += [이은[z["접수번호"]] for z in 정정들 if z["접수번호"] in 이은 and 정.get("원공시일") and z["공시일"] == 정["원공시일"]]
        후보 = list({id(c): c for c in 후보}.values())
        같은 = [c for c in 후보 if _같은계약(c, 정)] or (후보 if len(후보) == 1 else [])
        if not 같은:
            같은 = [c for c in reversed(계약) if (c["공시일"] or "") <= (정["공시일"] or "") and _같은계약(c, 정)][:1]
        if len(같은) > 1:
            맞음 = [c for c in 같은 if _정정전맞음(c, 정)]
            if len(맞음) != 1:                                # 정정전 값이 같으면 서식 전체(바뀌지 않은 칸)로 다시 가른다
                셈 = {id(c): _서식맞음셈(c, 정) for c in (맞음 or 같은)}
                큰 = max(셈.values())
                맞음 = [c for c in (맞음 or 같은) if 셈[id(c)] == 큰]
            if len(맞음) != 1:
                확인불가.append({"접수번호": 정["접수번호"], "공시일": 정["공시일"], "제목": 정["제목"],
                             "원인": "같은 조건의 계약 %d건 가운데 정정전 값으로 원 계약을 가르지 못했다" % len(같은)})
                continue
            같은 = 맞음
        머리 = 같은[0] if 같은 else None
        if not 머리:
            확인불가.append({"접수번호": 정["접수번호"], "공시일": 정["공시일"], "제목": 정["제목"],
                         "원인": "원 계약을 못 찾았다(원공시일 %s)" % (정.get("원공시일") or "없음")})
            continue
        머리["정정"].append({k: 정.get(k) for k in ("접수번호", "공시일", "원공시일", "정정사유", "기준일뒤", "바뀐", "끝미정") + _칸들})
        이은[정["접수번호"]] = 머리
    # 해지: 관련공시일 · 계약상대 · 계약기간 시작으로 원 계약을 찾는다
    for h in 해지들:
        후보 = [c for c in 계약 if c["공시일"] in (h.get("관련공시일") or [])] or list(계약)
        머리 = next((c for c in 후보 if c.get("상대") == h.get("상대") and c.get("시작") == h.get("시작")), None) \
            or next((c for c in 후보 if c.get("계약명") == h.get("계약명") and c.get("상대") == h.get("상대")), None)
        if not 머리 or 머리.get("해지"):
            확인불가.append({"접수번호": h["접수번호"], "공시일": h["공시일"], "제목": h["제목"], "원인": "해지한 원 계약을 못 찾았다"})
            continue
        머리["해지"] = {k: h.get(k) for k in ("접수번호", "공시일", "해지일", "금액원", "해지사유", "기준일뒤")}
    계약.sort(key=lambda c: (c["공시일"] or "", c["접수번호"] or ""))
    return {"형식": 형식, "회사": 목.get("회사"), "고유번호": 목.get("고유번호"), "평가기준일": 기준일, "조회일": 목.get("조회일"),
            "목록범위": 목.get("범위"), "출처": "OpenDART list.json(pblntf_ty=I) · document.xml",
            "환산": "공시된 원화 금액 그대로(공시 9 절에 적힌 날의 매매기준환율). 외화 금액은 원 ÷ 그 환율",
            "안분방식": "계약기간 일수 비례(근사 · 진행률 인식은 원가 투입 기준)",
            "계약": 계약, "확인불가": 확인불가,
            "셈": {"계약": len(계약), "정정": len(정정들), "해지": len(해지들), "기준일뒤": sum(1 for c in 계약 if c["기준일뒤"])}}


# ══════════════════════════════════════════════════════════ 시점 값 · 안분

def 시점값(c, T):
    """계약 하나의 평가기준일 T 시점 값: T 까지 공시된 정정만 덮고, T 까지 공시된 해지면 해지 표지. T 뒤 공시 계약은 None."""
    if not c.get("공시일") or c["공시일"] > T:
        return None
    v = {k: c.get(k) for k in _칸들}
    v["접수번호"], v["공시일"] = c["접수번호"], c["공시일"]
    v["정정반영"] = []
    for 정 in sorted(c.get("정정") or [], key=lambda z: z.get("공시일") or ""):
        if not 정.get("공시일") or 정["공시일"] > T:
            continue
        for k in _칸들:
            if 정.get(k) not in (None, ""):
                v[k] = 정[k]
        if 정.get("끝미정"):
            v["끝"] = None
            v["끝미정"] = True
        elif 정.get("끝"):
            v["끝미정"] = False
        v["정정반영"].append(정["접수번호"])
    h = c.get("해지")
    v["해지"] = None
    if h and h.get("공시일") and h["공시일"] <= T:
        v["해지"] = {"해지일": h.get("해지일") or h["공시일"], "금액원": h.get("금액원")}
    return v


def _분기(d):
    return "%dQ%d" % (d.year, (d.month - 1) // 3 + 1)


def _회계연도(d, 결산월):
    return d.year if d.month <= 결산월 else d.year + 1


def 안분(장부, T, C, 결산월=12, 까지=None, 설정=None):
    """T 까지 공시된 계약만으로 C(재무기준일) 다음 날부터의 인도 예정액을 분기 · 회계연도로 나눈다: {분기 · 연 · 계약줄 · 빠짐 · 합계}.
    한 계약의 하루 몫 = 금액 ÷ 계약기간 일수(시작 · 종료 포함). 해지는 해지일 뒤 몫을 (해지금액 ÷ 계약금액) 비율로 뺀다(해지금액이 없으면 전부)."""
    t0 = _날(C)
    분기, 연, 줄들, 빠짐 = {}, {}, [], []
    for c in 장부.get("계약") or []:
        v = 시점값(c, T)
        if v is None:
            continue
        s, e, 금 = _날(v.get("시작")), _날(v.get("끝")), v.get("금액원")
        if v.get("끝미정"):
            빠짐.append({"접수번호": v["접수번호"], "까닭": "정정 공시가 종료일을 미정으로 바꿨다", "종류": "끝미정", "금액원": 금,
                       "공시일": v["공시일"]})
            continue
        if not (s and e and 금 and e >= s):
            종 = "금액빈칸" if not 금 else ("기간빈칸" if not (s and e) else "기간뒤바뀜")
            빠짐.append({"접수번호": v["접수번호"], "까닭": "금액 · 계약기간 빈칸 또는 종료일이 시작일보다 앞", "종류": 종, "금액원": 금,
                       "공시일": v["공시일"]})
            continue
        if e <= t0:
            continue
        일 = (e - s).days + 1
        하루 = 금 / 일
        해 = v.get("해지")
        해일 = _날(해["해지일"]) if 해 else None
        해비 = 1.0
        if 해:
            해비 = 1.0 - min(1.0, (해.get("금액원") / 금)) if 해.get("금액원") else 0.0
        a = max(s, t0 + datetime.timedelta(days=1))
        if 까지:
            e = min(e, datetime.date(int(까지), 12, 31))
        남 = 0.0
        d = a
        while d <= e:
            q_end = datetime.date(d.year, ((d.month - 1) // 3 + 1) * 3, 1)
            q_end = (q_end.replace(day=28) + datetime.timedelta(days=4))
            q_end = q_end - datetime.timedelta(days=q_end.day)                 # 분기 끝 날
            끝 = min(e, q_end)
            n = (끝 - d).days + 1
            몫 = 하루 * n
            if 해일 and 끝 > 해일:
                뒤 = (끝 - max(d, 해일 + datetime.timedelta(days=1))).days + 1
                몫 -= 하루 * 뒤 * (1.0 - 해비)
            분기[_분기(d)] = 분기.get(_분기(d), 0.0) + 몫
            fy = _회계연도(d, 결산월)
            연[fy] = 연.get(fy, 0.0) + 몫
            남 += 몫
            d = 끝 + datetime.timedelta(days=1)
        줄들.append({"접수번호": v["접수번호"], "공시일": v["공시일"], "계약명": v.get("계약명"), "금액원": 금, "시작": v.get("시작"), "끝": v.get("끝"),
                   "남은몫원": round(남, 0), "해지": bool(해), "정정반영": v["정정반영"]})
    해수 = int((설정 or 설정읽기())["기간없음해수"])
    첫해, 끝해 = int(T[:4]) - 해수 + 1, int(T[:4])
    없 = [z for z in 빠짐 if z["종류"] in 기간없는종류 and 첫해 <= int(("%s" % z.get("공시일"))[:4] or 0) <= 끝해]
    return {"평가기준일": T, "재무기준일": C, "결산월": 결산월, "분기": dict(sorted(분기.items())), "연": dict(sorted(연.items())),
            "계약줄": 줄들, "빠짐": 빠짐, "합계": round(sum(연.values()), 0),
            "기간없음": {"건수": len(없), "금액원": round(sum(z["금액원"] or 0.0 for z in 없), 0), "첫해": 첫해, "끝해": 끝해}}


기간없는종류 = ("기간빈칸", "끝미정")                     # 계약기간(시작 · 종료)이 공시에 없거나 정정으로 미정이 된 계약: 인도 예정에 넣지 못한다


def 최근4분기(가정, 가정경로=None, R=None):
    """재무기준일까지 최근 네 분기 매출(원) — 덮는 비율의 분모(문턱을 고른 측정과 같은 꼴).
    = 마지막 회계연도 실적 + 재무기준일 누계 실적 - 전년 같은 기간 누계(`잔여기간.전년동기재료`). 누계 열이 없으면(재무기준일이 회계연도 끝) 그 해 실적.
    금액은 평가 모형 4번 54(모델 금액 단위) × 메타.환산배율(없으면 1e6). 돌려줌: {"원", "끝", "출처"} 또는 (재료가 하나라도 없으면) None."""
    import 기간축 as _축                                       # noqa: PLC0415
    축 = _축.기간축(가정)
    if R is None:
        from 엔진.계산 import 계산                            # noqa: PLC0415
        R = 계산(가정, "기준")
    m = (R.get("4.Sales") or {}).get("54") or {}
    if not 축.FY실적:
        return None
    fy = m.get(축.ID[축.FY실적[-1]])
    배 = float(((가정.get("메타") or {}).get("환산배율")) or 1e6)
    끝 = "%s" % _축._두날짜(가정)[1]
    if fy is None:
        return None
    if 축.누계 is None:
        return {"원": fy * 배, "끝": 끝, "출처": "%s 실적" % 축.ID[축.FY실적[-1]]}
    import 잔여기간 as _잔                                     # noqa: PLC0415
    누 = m.get(축.ID[축.누계])
    전 = _잔.전년동기재료(가정, 가정경로)
    if 누 is None or 전.get("합계") is None:
        return None
    return {"원": (fy + 누 - 전["합계"]) * 배, "끝": 끝,
            "출처": "%s + %s - 전년 같은 기간(%s)" % (축.ID[축.FY실적[-1]], 축.ID[축.누계], 전.get("출처") or "")}


def 덮음(안, 분모, 설정=None):
    """공시가 매출을 얼마나 덮나: 재무기준일 다음 회계연도의 공시 인도 예정 ÷ 재무기준일까지 최근 네 분기 매출(`최근4분기`).
    → {"회계연도", "인도예정원", "분모원", "분모끝", "비율", "문턱", "낮음"}. 분모가 없으면 비율 None · 낮음 False(줄을 내지 않는다).
    측정(15곳 56줄 · 같은 분모): 이 비율이 0.8 이상인 줄만 수주 잇기 오차가 작았다(중앙 12%, 그 밖 49~93%). 문턱은 설정 `덮음문턱`."""
    설정 = 설정 or 설정읽기()
    y = _회계연도(_날(안["재무기준일"]), 안.get("결산월") or 12) + 1
    인 = (안.get("연") or {}).get(y, (안.get("연") or {}).get("%d" % y)) or 0.0
    매 = (분모 or {}).get("원")
    비 = (인 / 매) if 매 else None
    문 = float(설정["덮음문턱"])
    return {"회계연도": y, "인도예정원": round(인, 0), "분모원": 매, "분모끝": (분모 or {}).get("끝"), "비율": None if 비 is None else round(비, 4),
            "문턱": 문, "낮음": 비 is not None and 비 < 문}


def 억글(원):
    """원 금액을 레터와 같은 꼴로(「1.01조 원」 · 「416억 원」 — `레터.금액글`)."""
    try:
        import 레터                                         # noqa: PLC0415
        return 레터.금액글(원 or 0.0, {"표시통화": "KRW"})
    except Exception:                                      # noqa: BLE001
        v = 원 or 0.0
        return "%s조 원" % "{:,.2f}".format(v / 1e12) if abs(v) >= 1e12 else "{:,.0f}억 원".format(v / 1e8)


def 빈곳줄(안, 덮):
    """자체검사 87 목록 · 안분 출력에 싣는 쉬운 말 줄(값 불변 · 참고). 최근 몇 해에 공시된 기간 없는 계약 건수 · 금액,
    공시가 매출을 덮는 비율과 문턱 아래 한 줄. 최근 네 분기 매출이 없으면 덮는 비율 줄은 내지 않는다(안내 한 줄)."""
    L = []
    없 = 안.get("기간없음") or {}
    if 없.get("건수"):
        L.append("%d~%d년에 공시된 계약 가운데 기간이 없어 인도 예정표에 넣지 못한 계약 %d건(계약 금액 합계 %s)" % (
            없["첫해"], 없["끝해"], 없["건수"], 억글(없.get("금액원"))))
    if 덮 and 덮.get("비율") is not None:
        L.append("공시가 매출을 덮는 비율: FY%d 공시 인도 예정 %s ÷ %s까지 최근 네 분기 매출 %s = %.1f%%(%.0f%% 밑이면 대조 뜻이 약함)" % (
            덮["회계연도"], 억글(덮["인도예정원"]), 덮["분모끝"], 억글(덮["분모원"]), 덮["비율"] * 100, 덮["문턱"] * 100))
        if 덮["낮음"]:
            L.append("공시가 매출의 일부만 덮어 대조 뜻이 약합니다")
    elif 덮 is not None:
        L.append("최근 네 분기 매출 자료가 없어 공시가 매출을 덮는 비율은 세지 않았습니다")
    return L


def 대조(안, 매출연, 설정=None, 단위배율=1.0):
    """안분 결과 · ADDER 회계연도 매출(같은 통화 · 단위배율로 원 단위로 맞춘 값): (줄들, 경보 글들, 참고 글들).
    재무기준일이 든 회계연도 다음 해부터 `대조연수` 해. 비율 = 공시 인도 예정 ÷ 매출 추정."""
    설정 = 설정 or 설정읽기()
    C = _날(안["재무기준일"])
    y0 = _회계연도(C, 안.get("결산월") or 12) + 1
    줄들, 경보, 참고 = [], [], []
    for y in range(y0, y0 + int(설정["대조연수"])):
        인 = (안.get("연") or {}).get(y, (안.get("연") or {}).get("%d" % y))
        매 = 매출연.get(y)
        if 매 is None or not 매:
            continue
        매원 = 매 * 단위배율
        비 = (인 or 0.0) / 매원
        줄들.append({"회계연도": y, "공시인도예정원": round(인 or 0.0, 0), "ADDER매출원": round(매원, 0), "비율": round(비, 4)})
        if 비 > float(설정["경보비율"]):
            경보.append("FY%d 공시된 계약만으로 본 인도 예정액이 ADDER 기준 매출 추정의 %.0f%% 입니다(상한 %.0f%%). 공시 계약은 매출의 바닥이라 "
                       "추정이 바닥보다 낮습니다. 매출 경로나 계약 해지 · 인도 지연 근거를 적습니다" % (y, 비 * 100, float(설정["경보비율"]) * 100))
        elif 비 < float(설정["참고비율하한"]):
            참고.append("FY%d 공시된 계약으로 확인되는 몫은 매출 추정의 %.0f%% 입니다(공시 밖 몫이 큽니다)" % (y, 비 * 100))
    return 줄들, 경보, 참고


# ══════════════════════════════════════════════════════════ 받기 (OpenDART)

def 받기(고유, 기준일, raw, 해수=None, 조회일=None, 설정=None):
    """list.json(거래소 공시 I) 가운데 계약 공시만 골라 목록을 남기고 그 원문을 `_raw/수시공시원문/` 에 받는다. 한도 초과(020)면 멈춘다."""
    import dart_fetch as DF                                 # noqa: PLC0415
    설정 = 설정 or 설정읽기()
    if not DF.KEY:
        raise ValueError("OPENDART_API_KEY 가 환경변수에 없다")
    해수 = int(해수 or 설정["받기해수"])
    기 = datetime.date.fromisoformat(기준일)
    try:
        시작 = 기.replace(year=기.year - 해수)
    except ValueError:                                       # 2월 29일
        시작 = 기.replace(year=기.year - 해수, day=28)
    끝 = datetime.date.fromisoformat(조회일) if 조회일 else datetime.date.today()
    셈 = {"호출": 0, "오류": []}
    목록, 멈춤 = [], None
    y = 시작
    while y <= 끝 and not 멈춤:                              # list.json 은 기간이 길면 거절한다: 세 해씩
        z = min(끝, y.replace(year=y.year + 3) - datetime.timedelta(days=1))
        try:
            목록 += 수시._목록받기(DF, 고유, y.strftime("%Y%m%d"), z.strftime("%Y%m%d"), "I", 셈)
        except 수시.한도초과 as e:
            멈춤 = str(e)
        y = z + datetime.timedelta(days=1)
    고른 = [it for it in 목록 if 종류(it.get("report_nm"), 설정)]
    개 = 수시._읽기(os.path.join(raw, "dart_기업개황.json")) or {}
    판 = {"형식": "수주공시목록 1", "고유번호": 고유, "회사": 개.get("corp_name"), "평가기준일": 기준일, "조회일": 끝.isoformat(),
         "범위": {"시작": 시작.isoformat(), "끝": 끝.isoformat(), "종류": ["I"]}, "목록": 고른, "한도초과": 멈춤}
    수시._쓰기(os.path.join(raw, 목록파일), 판)
    받은 = 0
    for it in 고른:
        if 멈춤:
            break
        if 수시.원문읽기(raw, it["rcept_no"])[0]:
            continue
        try:
            낸 = 수시._원문받기(DF, it["rcept_no"], os.path.join(raw, 수시.원문폴더))
            셈["호출"] += 1
            if 낸:
                받은 += 1
            else:
                셈["오류"].append("원문 %s 받지 못함" % it["rcept_no"])
        except DF.한도초과 as e:
            멈춤 = str(e)
    if 멈춤:
        판["한도초과"] = 멈춤
        수시._쓰기(os.path.join(raw, 목록파일), 판)
    return {"목록": len(고른), "원문받음": 받은, "호출": 셈["호출"], "오류": 셈["오류"], "한도초과": 멈춤}


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="단일판매 · 공급계약 공시 장부와 인도 예정 안분")
    sp = ap.add_subparsers(dest="명령")
    p = sp.add_parser("받기", allow_abbrev=False)
    p.add_argument("--회사", required=True, help="고유번호(8자리)")
    p.add_argument("--기준일", required=True)
    p.add_argument("--raw", default="_raw")
    p.add_argument("--해수", type=int, default=None)
    p.add_argument("--조회일")
    p = sp.add_parser("짓기", allow_abbrev=False)
    p.add_argument("--기준일", required=True, help="평가기준일 T")
    p.add_argument("--raw", default="_raw")
    p.add_argument("-o", "--출력")
    p = sp.add_parser("안분", allow_abbrev=False)
    p.add_argument("--기준일", required=True, help="평가기준일 T(이날까지 공시된 계약 · 정정 · 해지만)")
    p.add_argument("--재무기준일", required=True, help="재무기준일 F(이날 다음 날부터 나눈다)")
    p.add_argument("--raw", default="_raw")
    p.add_argument("--결산월", type=int, default=12)
    p.add_argument("--까지", type=int, default=None, help="이 해까지만(기본 계약 끝까지)")
    a = ap.parse_args(argv)
    try:
        if a.명령 == "받기":
            r = 받기(a.회사, a.기준일, a.raw, a.해수, a.조회일)
            print("수주공시 받기 %s: 계약 공시 %d · 원문 %d · 호출 %d%s" % (a.회사, r["목록"], r["원문받음"], r["호출"],
                                                                    (" · 한도 초과로 멈춤(%s)" % r["한도초과"]) if r["한도초과"] else ""))
            for x in r["오류"][:10]:
                print("  ※ %s" % x)
            return 발견 if r["한도초과"] else 통과
        if a.명령 == "짓기":
            낸 = 짓기(a.raw, a.기준일)
            out = a.출력 or os.path.join(a.raw, 출력파일)
            수시._쓰기(out, 낸)
            s = 낸["셈"]
            print("수주공시 %s: 계약 %d · 정정 %d · 해지 %d · 기준일 뒤 %d · 확인불가 %d 낸 곳 %s" % (
                낸.get("회사"), s["계약"], s["정정"], s["해지"], s["기준일뒤"], len(낸["확인불가"]), out))
            return 통과
        if a.명령 == "안분":
            장부 = 수시._읽기(os.path.join(a.raw, 출력파일))
            if not isinstance(장부, dict) or 장부.get("형식") != 형식:
                print("입력 오류: %s 가 없거나 형식이 다르다(짓기 먼저)" % os.path.join(a.raw, 출력파일))
                return 입력오류
            안 = 안분(장부, a.기준일, a.재무기준일, a.결산월, a.까지)
            print("공시 계약 인도 예정(T %s 까지 공시 · F %s 다음 날부터 · 계약 %d · 빠짐 %d · 단위 억원)" % (a.기준일, a.재무기준일, len(안["계약줄"]), len(안["빠짐"])))
            for k, v in 안["연"].items():
                print("  FY%s %12s" % (k, "{:,.0f}".format(v / 1e8)))
            for k, v in 안["분기"].items():
                print("  %s %12s" % (k, "{:,.0f}".format(v / 1e8)))
            for x in 빈곳줄(안, None):                       # 평가 모형 없이 도는 명령이라 덮는 비율(분모 = 최근 네 분기 매출)은 자체검사 87 이 센다
                print("  %s" % x)
            return 통과
    except ValueError as e:
        print("입력 오류: %s" % e)
        return 입력오류
    ap.print_help()
    return 입력오류


if __name__ == "__main__":
    sys.exit(main())
