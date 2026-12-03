# -*- coding: utf-8 -*-
"""**공시표뽑기**: 대상 사업 · 반기보고서 원문 XML 의 「II. 사업의 내용」 표를 종류별로 뽑아 JSON 으로 낸다(네트워크 0회).

왜 있나 (2026-12-03 넥센타이어 6차 14번)
    B1 이 제품 가격변동추이 · 생산실적 · 매출실적(매출 형태) 표를 원문 txt 에서 grep 으로 손으로 옮겼다. txt 는 병합 칸이 풀려 줄이 밀린다.
    원문 XML 은 회차에 그대로 있다. 이 도구는 `공시표.py`(XML 격자 읽기, 동인원천 · 주요제품확인과 같은 읽기)로 II장 표를 읽고,
    표 앞 제목 글에서 가장 늦게 나온 표제 낱말로 종류를 붙인다. 값은 원문 칸 글 그대로 두고 수로 읽히는 칸만 `수` 에 곁들인다.
    값을 고르거나 고치지 않는다. 어느 표를 쓸지는 갈래가 정한다.

종류(표 앞 글의 표제 낱말. 여럿이 걸리면 가장 뒤에 나온 것)
    주요제품 · 제품가격변동 · 원재료 · 원재료가격변동 · 매입처 · 생산능력 · 생산실적 · 가동률 · 설비투자 · 매출실적 · 판매경로 · 수주 ·
    부문별요약 · 연구개발비. 어디에도 안 걸리면 「기타」(`--모두` 일 때만 낸다)

고르는 보고서
    회차 `_raw/**` · `_dartcache/**` 의 14자리 접수번호 XML 가운데 제출인 고유번호(XML 표지 AREGCIK)가 대상(`_raw/dart_기업개황.json`)인 것.
    기본은 가장 늦은 사업보고서와, 그보다 늦은 반기 · 분기보고서 하나. `--보고서 접수번호` 로 고른다(여럿 가능). 남의 회사 원문은 읽지 않는다.

쓰는 법
    python 스크립트/공시표뽑기.py                                    # 산출 _raw/공시표_II.json
    python 스크립트/공시표뽑기.py --종류 제품가격변동,생산실적,매출실적
    python 스크립트/공시표뽑기.py --찾기 "판매\\s*단가" --모두
    python 스크립트/공시표뽑기.py --보고서 20260814003268 --출력 _raw/공시표_반기.json

내는 꼴
    {"도구", "만든시각", "대상고유번호", "보고서": [{"접수", "문서이름", "기간", "파일"}],
     "표": [{"종류", "접수", "문서이름", "표번호", "제목경로", "앞글", "단위", "열이름", "줄": [{"이름", "칸": [글 …], "수": [수 또는 null …]}],
             "가격단위"(단가 표만, 「천원/M/T」), "가동률줄"(가동률 · 가동율 줄 이름), "오타"([{줄, 칸번호, 원문, 후보}] 쉼표 소수 꼴),
             "열기간"(열이름마다 {기간, 개월, 꼴} 또는 null), 생산능력 표에 반기 · 분기 열이 있으면 "기간표지" · 줄마다 "연환산"}],
     "종류별": {종류: 표 수}, "빠진종류": [기본 종류 가운데 어느 보고서에서도 못 찾은 것(못 찾음)],
     "해당없음종류" · "공시생략종류": [{종류, 까닭, 근거글, 접수}](9차 13번. 사업보고서 II장에 절이 없거나 해당 없음 · 기재 생략을 적은 것),
     "꼴안맞음": [{접수, 표번호, 표제종류, 까닭, 열이름}](표제 낱말은 걸렸으나 숫자 열 꼴이 그 종류가 아니라 「기타」 로 둔 표),
     "정의변경": [{접수, 표번호, 종류, 각주[]}](표 뒤 각주가 기준 · 정의 변경을 적은 표. 표마다 `정의변경각주` · `정의변경_주의`),
     "기간대조": {"보고서", "같은칸", "다른칸": [...], "오타대조": [...]}}

같은 기간 칸 대조 (2026-12-03 대한유화 8차 15번)
    B1 이 보고서마다 같은 기간 칸(2024 판가 · 2022 생산 합계)이 다른 것을 손으로 찾았다. 열 이름의 「제 N기」 와 보고서 기간으로
    열마다 기간(「연간:2025-12」 · 「누적:2026-01-01~2026-06-30」)을 붙이고, 같은 종류 · 같은 줄 이름 · 같은 열 꼴(수량 · 금액) · 같은 기간 칸을
    보고서끼리 맞댄다. 값이 다르면 `기간대조.다른칸` 에 싣고 「경보. 같은 기간 칸이 보고서마다 다르다」 표를 찍는다. 뒤 보고서(접수번호가 늦은 것)
    값을 `정정후보` 로 표지할 뿐 값을 고르지 않는다. 기본은 회차의 대상 원문 XML 전부를 대조에만 읽는다(`--대조 고른` 은 고른 보고서끼리, `끔` 은 하지 않음).

반기 · 분기 생산능력 (8차 15번)
    반기보고서 생산능력 표의 「제58기 반기」 칸은 6개월 능력이다(연 3,341,000 M/T 의 절반). 원문 값은 그대로 두고, 표에 `기간표지`
    (열 · 기간 · 개월 · 연환산배수)를, 줄마다 `연환산`(칸과 같은 자리, 반기 · 분기 칸만 값 × 12 ÷ 개월)을 더한다. 월 능력 표(「월 생산능력」)는
    열에 기간이 없어 손대지 않는다.
"""
from __future__ import annotations

import argparse
import datetime
import glob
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
sys.path.insert(0, 여기)
import 공시표                                         # noqa: E402

# 표제 낱말(원문 꼴의 규칙, 판단값 아님). 차례는 출력 차례다
# 2026-12-03 11차 Q9 · 제일 5: 「주요 제품군의 가격 변동」 · 「주요원재료 등 가격변동추이」 · 「지역별 매출」 ·
# 「영업수익 증감표」 를 못 물어 가격 표가 「해당 없음」, 매출 표가 절 머리 「4. 매출 및 수주상황」 의 「수주」 를 물려받았다.
# 「수주」 는 「매출 및 수주상황」 처럼 「및」 뒤에 붙은 절 머리 낱말이면 걸지 않는다(그 절의 수주 소제목만 건다)
종류표 = [
    ("주요제품", r"주요\s*제품\s*(등의|및\s*서비스의)?\s*현황"),
    ("제품가격변동", r"제품\s*(군|등)?\s*(의\s*)?가격\s*변동"),
    ("원재료", r"원\s*재료\s*(등의\s*)?현황"),
    ("원재료가격변동", r"원\s*재료\s*(등\s*)?(의\s*)?가격\s*변동"),
    ("매입처", r"매입처"),
    ("생산능력", r"생산\s*능력"),
    ("생산실적", r"생산\s*실적"),
    ("가동률", r"가동\s*[률율]"),
    ("설비투자", r"신설\s*[ㆍ·]?\s*매입\s*계획|투자\s*현황"),
    ("매출실적", r"매출\s*(실적|현황|형태|유형별|에\s*관한\s*사항)|(지역|품목|제품|국가)\s*별\s*(매출|영업\s*수익)|영업\s*수익\s*(실적|현황|증감)"),
    ("판매경로", r"판매\s*(경로|방법|조직|전략)"),
    ("수주", r"(?<![및ㆍ·,]\s)(?<![및ㆍ·,])수주\s*(상황|현황)"),
    ("부문별요약", r"사업\s*부문별"),
    ("연구개발비", r"연구\s*개발\s*비용"),
    # 「마. 생산설비의 현황」(장부금액 표)이 바로 앞 가동률 표의 표제를 물려받지 않게 막는 표제. 종류는 「기타」 다
    ("기타", r"생산\s*설비의?\s*현황"),
]
기본종류 = ("제품가격변동", "생산능력", "생산실적", "가동률", "매출실적", "원재료가격변동")


# 7차 결함 12: 가격 표는 단위가 「(단위 : 천원,M/T)」 · 「($,M/T)」(돈, 물량) 꼴이거나 「단위」 열 칸이 「원/톤」 · 「$/톤」 · 「원/Kwh」 꼴이다.
# 단위 줄의 첫 단위만 읽으면 「천원」 금액 표로 보인다. 원문 꼴의 규칙이고 판단값이 아니다
_돈re = r"(?:천원|백만원|원|\$|US\$|USD|달러|EUR|€|JPY|엔|CNY|위안)"
_물량re = r"(?:M\s*/\s*T|MT|톤|TON|kg|Kg|KG|ℓ|L|kWh|Kwh|KWh|MWh|Gcal|㎥|m3|개|대|EA|ea|bbl|BBL|배럴)"
_가격단위re = re.compile(r"(%s)\s*[,/]\s*(%s)" % (_돈re, _물량re))


def 가격단위(표):
    """표가 단가 표이면 「천원/M/T」 꼴 단위 글, 아니면 None. 앞글의 단위 줄과 「단위」 열 칸을 본다."""
    칸단위 = sorted({re.sub(r"[\d,.\s()]+", "", c) for r in 표["격자"][표["머리줄수"]:] for c in r if c and _단가칸re.fullmatch(c)})
    if 칸단위:
        return "칸마다 붙은 단위(%s)" % " · ".join(칸단위[:4])     # 11차 Q9: 「$1,296/TON」 · 「\\940/KG」 처럼 칸이 제 단위를 단 꼴
    for x in reversed(표.get("앞글") or []):
        m = re.search(r"단위\s*[:：]?\s*([^)）]*)", x or "")
        if m:
            g = _가격단위re.search(m.group(1))
            if g:
                return "%s/%s" % (g.group(1), re.sub(r"\s+", "", g.group(2)))
            break
    열 = [j for j, x in enumerate(표.get("열이름") or []) if re.fullmatch(r"\s*단\s*위\s*", x or "")]
    if 열:
        칸 = [r[열[0]] for r in 표["격자"][표["머리줄수"]:] if 열[0] < len(r) and r[열[0]]]
        if 칸 and sum(1 for c in 칸 if _가격단위re.search(c)) * 2 >= len(칸):
            return "열 「단위」(%s)" % " · ".join(sorted(set(칸))[:4])
    이름들 = [r[0] for r in 표["격자"][표["머리줄수"]:] if r and r[0]]
    붙은 = [m.group(0) for x in 이름들 for m in [_가격단위re.search(x)] if m]
    if 이름들 and len(붙은) * 2 >= len(이름들):
        return "줄 이름(%s)" % " · ".join(sorted(set(붙은))[:4])     # 「정제소금 (원/kg)」 처럼 단위를 줄 이름에 붙인 꼴
    return None


# 2026-12-03 11차 Q9: 단가 칸에 돈 기호와 물량 단위가 붙은 꼴(「$1,296/TON」 · 「\\940/KG」)은 공시표.수 가 수로 읽지 못해 원재료 가격 표가
# 「글 표」 로 빠지고 줄 이름에 값이 섞였다. 그런 칸은 가운데 수만 읽는다(원문 칸 글은 그대로 둔다). 원문 꼴의 규칙이고 판단값이 아니다
_단가칸re = re.compile(r"\s*(?:US\$|\$|\\|₩|￦|USD|KRW)?\s*\(?\s*([\d,]+(?:\.\d+)?)\s*\)?\s*(?:원|달러|USD|KRW)?\s*/\s*%s\s*" % _물량re, re.I)


# 2026-12-04 12차 한섬 Q7: 생산실적 · 생산능력 표의 단위 줄이 「(단위 : 천PCS/백만원)」 처럼 물량과 돈 두 단위를 적으면 공시표 단위는 돈(백만원)만 잡는다.
# 그러면 물량 열(「제39기 연간 PCS」 4,310)이 백만원 금액으로 읽혀 금액 Q 후보가 된다. 단위 줄의 두 단위를 열 이름으로 나눠 `열단위` 에 싣는다.
# 원문 꼴의 규칙이고 판단값이 아니다. `단위` 값은 그대로 두고(읽는 쪽이 그대로 쓰므로) `단위섞임` 표지를 단다
_수량단위re = re.compile(r"(?:천|백만|만)?\s*(PCS|pcs|EA|ea|SET|set|개|대|톤|TON|M\s*/\s*T|MT|kg|KG|㎥|장|벌|켤레|족|본|㎘|kL|bbl|BBL|배럴)")
_수량열re = re.compile(r"PCS|EA|SET|수\s*량|물\s*량|생산량|판매량|출하량|톤|TON|M\s*/\s*T", re.I)
_금액열re = re.compile(r"금\s*액|매출액|생산액|판매액|원\)?$")


def 단위섞임(표):
    """단위 줄이 물량과 돈 두 단위(「천PCS/백만원」)면 (물량단위, 돈단위, 열마다 단위 목록). 아니면 None."""
    for x in reversed(표.get("앞글") or []):
        m = re.search(r"단위\s*[:：]?\s*([^)）]*)", x or "")
        if not m:
            continue
        조각 = [y.strip() for y in re.split(r"[/,，]", m.group(1)) if y.strip()]
        돈 = [y for y in 조각 if re.fullmatch(_돈re, y)]
        량 = [y for y in 조각 if _수량단위re.fullmatch(y)]
        if len(돈) != 1 or len(량) != 1:
            return None
        열 = []
        for j, 이름 in enumerate(표.get("열이름") or []):
            이름 = 이름 or ""
            if _수량열re.search(이름):
                열.append(량[0])
            elif _금액열re.search(이름.strip()):
                열.append(돈[0])
            else:
                열.append(None)
        if 량[0] not in 열:
            return None
        return 량[0], 돈[0], 열
    return None


def 칸수(c):
    """칸 글을 수로. 공시표.수 가 못 읽는 단가 칸(「$1,296/TON」)은 가운데 수를 읽는다."""
    v = 공시표.수(c)
    if v is None and c:
        m = _단가칸re.fullmatch(c)
        if m:
            v = 공시표.수(m.group(1))
    return v


def 줄들(표):
    """공시표.줄들 과 같되, 단가 칸이 있는 표는 단가 칸 앞까지만 이름 열로 본다."""
    본 = 공시표.줄들(표)
    if not any(_단가칸re.fullmatch(c or "") for r in 표["격자"][표["머리줄수"]:] for c in r):
        return 본
    낸 = []
    for 이름, 칸들, i in 본:
        r = 표["격자"][i]
        k = 0
        while k < len(r) - 1 and 칸수(r[k]) is None:
            k += 1
        k = max(k, 1)
        낸.append((" ".join(dict.fromkeys(c for c in r[:k] if c)), r[k:], i))
    return 낸


# 9차 회차 13번: 표제 낱말만으로 종류를 붙이면 「가격변동추이 … 기재하지 않았습니다」 뒤의 사업장 소재지 표가 「제품가격변동」 이 됐다.
# 수를 싣는 종류는 표의 숫자 열 꼴도 본다. 수 칸이 하나도 없으면 그 종류가 아니다. 가격 표는 돈 단위(단가 단위 · 돈 단위 · 가격 · 단가 낱말)도 있어야 한다.
# 원문 꼴의 규칙이고 판단값이 아니다
_수종류 = ("제품가격변동", "원재료가격변동", "생산능력", "생산실적", "가동률", "매출실적")
_가격낱말re = re.compile(r"가격|단가|판가|price", re.I)


def 숫자꼴(표, 종류):
    """표제 낱말이 붙인 종류가 표의 숫자 열 꼴과 맞으면 None, 아니면 까닭 글."""
    if 종류 not in _수종류:
        return None
    수칸 = sum(1 for _이름, 칸들, _i in 줄들(표) for c in 칸들 if 칸수(c) is not None)
    if 수칸 == 0:
        return "수 칸이 없다(글 표)"
    if 종류 in ("제품가격변동", "원재료가격변동"):
        돈 = 가격단위(표) or re.search(_돈re, 표.get("단위") or "") or any(_가격낱말re.search(x or "") for x in 표.get("열이름") or []) or \
            any(_가격낱말re.search(이름 or "") or re.search(_돈re, 이름 or "") for 이름, _칸, _i in 줄들(표)) or \
            any(_단가칸re.fullmatch(c or "") for _이름, 칸들, _i in 줄들(표) for c in 칸들)
        if not 돈:
            return "가격 표의 돈 단위 · 가격 낱말이 없다(수량 표)"
    return None


# 9차 회차 13번: 못 찾은 종류를 「해당 없음」 과 가른다. 사업보고서 II장에 그 절의 표제 낱말이 아예 없거나, 표제 뒤 글이 해당 없음을 적으면 「해당 없음」.
# 표제 뒤 글이 기재를 생략했다고 적으면 「공시생략」. 둘 다 아니면 「못 찾음」(종전 빠진종류). 원문 문장 꼴의 규칙이다
_해당없음글re = re.compile(r"해당\s*사항\s*(이\s*)?없|해당\s*없음|존재하지\s*않|갖추고\s*있지\s*않|보유하고\s*있지\s*않|영위하지\s*않")
_절머리re = re.compile(r"\s(\d{1,2}\)|\d{1,2}\.\s|[가-하]\.\s|\(\d{1,2}\))")
_생략글re = re.compile(r"기재하지\s*않|기재를\s*생략|생략합니다|생략하였|기재\s*생략")


def 없음가르기(고른, 빠진):
    """빠진 종류를 (해당없음[], 공시생략[], 못찾음[])으로 가른다. 고른 보고서 가운데 사업보고서의 II장 글과 표 제목만 본다(반기 · 분기는 절을 생략하는 서식이 있다)."""
    사업 = [(p, 문) for p, 문 in 고른 if re.search(r"사업보고서", 문.get("문서이름") or "")]
    if not 사업 or not 빠진:
        return [], [], list(빠진)
    p, 문 = 사업[-1] if len(사업) == 1 else max(사업, key=lambda x: os.path.basename(x[0])[:14])
    접 = os.path.basename(p)[:14]
    글들 = [s for 경, s in 문.get("글") or [] if any(re.match(r"\s*II\.", x or "") for x in 경)]
    글들 += [x for 표 in 문["표"] if II장인가(표) for x in 표["제목경로"][-1:]]
    해당없음, 생략, 못 = [], [], []
    식 = dict(종류표)
    for k in 빠진:
        걸린 = [(i, m) for i, s in enumerate(글들) for m in re.finditer(식[k], s)]
        if not 걸린 and k in ("제품가격변동", "원재료가격변동") and any(II장인가(표) and 가격단위(표) for 표 in 문["표"]):
            못.append(k)                                  # 2026-12-03 11차 Q9: 표제 낱말은 못 물었으나 II장에 단가 단위 표가 있다. 「해당 없음」 으로 닫지 않는다
            continue
        if not 걸린:
            해당없음.append({"종류": k, "까닭": "사업보고서 II장에 그 절(표제 낱말)이 없다", "접수": 접})
            continue
        창들 = []
        for i, m in 걸린:
            w = 글들[i][m.start():m.start() + 250]
            끊 = _절머리re.search(w, 5)                   # 같은 문단 안 다음 절 머리(「3. 원재료 …」 · 「1) …」)에서 끊는다
            w = w[:끊.start()] if 끊 else w
            if len(w) - (m.end() - m.start()) < 15 and i + 1 < len(글들):
                w += " " + 글들[i + 1][:200]               # 표제만 있는 문단이면 다음 문단을 본다
            창들.append(w)
        창 = " ".join(창들)
        a, b = _해당없음글re.search(창), _생략글re.search(창)
        if a and b and b.start() < a.start():
            a = None
        if a:
            해당없음.append({"종류": k, "까닭": "표제 뒤 글이 해당 없음을 적었다", "근거글": 창[max(0, a.start() - 60):a.end() + 20].strip(), "접수": 접})
        elif b:
            생략.append({"종류": k, "까닭": "표제 뒤 글이 기재를 생략했다고 적었다", "근거글": 창[max(0, b.start() - 60):b.end() + 20].strip(), "접수": 접})
        else:
            못.append(k)
    return 해당없음, 생략, 못


def 가동률줄(표):
    """줄 이름이 「가동률 · 가동율」인 줄의 이름 목록(생산실적 표 안에 가동률 줄을 두는 꼴)."""
    return [이름 for 이름, _칸, _i in 공시표.줄들(표) if re.search(r"가동\s*[률율]", 이름 or "")]


def 종류붙이기(표, 앞글수=4):
    """표 앞 글(제목 + 앞 문단)에서 가장 뒤에 나온 표제 낱말의 종류. 없으면 「기타」."""
    글 = 공시표.맥락(표, 앞글수)
    고른, 자리 = "기타", -1
    for 이름, 식 in 종류표:
        for m in re.finditer(식, 글):
            if m.start() >= 자리:
                고른, 자리 = 이름, m.start()
    return 고른


def II장인가(표):
    return any(re.match(r"\s*II\.", x or "") for x in 표.get("제목경로") or [])


def 대상고유번호(폴더):
    try:
        c = ("%s" % (json.load(io.open(os.path.join(폴더, "_raw", "dart_기업개황.json"), encoding="utf-8")).get("corp_code") or "")).strip()
        return c if re.fullmatch(r"\d{8}", c) else None
    except (OSError, ValueError):
        return None


def 원문XML들(폴더, 고유=None):
    """대상의 공시 원문 XML 목록(접수번호 늦은 것 먼저). 고유번호를 모르면 거르지 않는다."""
    본, 낸 = set(), []
    for 뿌 in ("_raw", "_dartcache"):
        for p in glob.glob(os.path.join(폴더, 뿌, "**", "*.xml"), recursive=True):
            이름 = os.path.basename(p)
            if not re.fullmatch(r"\d{14}\.xml", 이름) or 이름 in 본:
                continue
            if 고유:
                try:
                    with open(p, "rb") as f:
                        m = re.search(rb'AREGCIK="(\d{8})"', f.read(4000))
                except OSError:
                    continue
                if not m or m.group(1).decode() != 고유:
                    continue
            본.add(이름)
            낸.append(p)
    return sorted(낸, key=os.path.basename, reverse=True)


def 보고서고르기(xml들, 접수들=None):
    """기본: 가장 늦은 사업보고서 + 그보다 늦은 반기 · 분기보고서 하나. 접수들을 주면 그것만. 돌려주는 것: [(경로, 문)]"""
    읽은 = []
    for p in xml들:
        if 접수들 and os.path.basename(p)[:14] not in 접수들:
            continue
        try:
            문 = 공시표.읽기(p)
        except Exception:                                # noqa: BLE001
            continue
        if 문 and 문.get("표"):
            읽은.append((p, 문))
    if 접수들:
        return 읽은
    사업 = [x for x in 읽은 if "사업보고서" in (x[1].get("문서이름") or "")]
    낸 = 사업[:1]
    중간 = [x for x in 읽은 if re.search(r"반기|분기", x[1].get("문서이름") or "")]
    if 중간 and (not 낸 or os.path.basename(중간[0][0]) > os.path.basename(낸[0][0])):
        낸.append(중간[0])
    return 낸 or 읽은[:1]


def _날(x):
    try:
        return datetime.date.fromisoformat(x)
    except (TypeError, ValueError):
        return None


def _해빼기(d, n):
    try:
        return d.replace(year=d.year - n)
    except ValueError:                                   # 2월 29일
        return d.replace(year=d.year - n, day=28)


def 보고서기간(문):
    """돌려주는 것: (시작, 끝, 개월, 중간보고서인가). 기간을 모르면 (None, None, None, False)."""
    기 = 문.get("기간") or {}
    시, 끝 = _날(기.get("시작")), _날(기.get("끝"))
    if not 시 or not 끝:
        return None, None, None, False
    개월 = (끝.year - 시.year) * 12 + 끝.month - 시.month + 1
    중간 = bool(re.search(r"반기|분기", 문.get("문서이름") or "")) and 개월 < 12
    return 시, 끝, 개월, 중간


# 「제 57기」 · 「63기」(넥센 2020 사업보고서는 「제」 를 뺐다). 2026-12-03 11차 Q10: 「제56(당)반기」 · 「제55(전)기」 처럼 기수 뒤 괄호 표지와
# 「반」 이 끼는 꼴도 문다(못 물어 반기 생산능력 6개월 칸에 기간표지 · 연환산이 서지 않았다)
_기re = re.compile(r"(?:제\s*)?(?<!\d)(\d{1,3})\s*(?:\(\s*(?:당|전|전전)\s*\)\s*)?(?:반\s*)?기(?!간|준|말|초|업)")
_부분re = re.compile(r"반\s*기|[1-3]\s*분\s*기|분\s*기")


# 판정 4회차 Q19(오뚜기). 가격 표 열 머리가 「2025년 1~6월」 처럼 해와 달 구간으로 적혀 「제 N기」 가 없다. 기간을 읽지 못해
# 요약 글이 반기 값을 「2025년」 연간 값으로 읽었다. 해 · 달 구간(「1~6월」) · 상하반기 · 분기 머리를 기간으로 읽는다(원문 꼴의 규칙, 판단값 아님)
_달구간re = re.compile(r"((?:19|20)\d{2})\s*[년.]?\s*(\d{1,2})\s*월?\s*[~∼\-]\s*(\d{1,2})\s*월")
_반기머리re = re.compile(r"((?:19|20)\d{2})\s*년?\s*(상|하)\s*반\s*기")
_분기머리re = re.compile(r"((?:19|20)\d{2})\s*년?\s*([1-4])\s*분\s*기")


def _말일(y, m):
    return (datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)).isoformat()


def 머리기간(이름):
    """열 머리 글 하나에 해 · 달 구간이 적혀 있으면 {"기간", "개월", "꼴"}, 아니면 None.
    1~12월은 「연간:YYYY-12」, 1월에서 시작하면 「누적:시작~끝」, 그 밖은 「구간:시작~끝」 이다."""
    x = 이름 or ""
    mo = _달구간re.search(x)
    if mo:
        y, a, b = int(mo.group(1)), int(mo.group(2)), int(mo.group(3))
    elif _반기머리re.search(x):
        mo = _반기머리re.search(x)
        y, (a, b) = int(mo.group(1)), ((1, 6) if mo.group(2) == "상" else (7, 12))
    elif _분기머리re.search(x):
        mo = _분기머리re.search(x)
        y, q = int(mo.group(1)), int(mo.group(2))
        a, b = 3 * q - 2, 3 * q
    else:
        return None
    if not (1 <= a <= b <= 12):
        return None
    개월 = b - a + 1
    if 개월 == 12:
        기 = "연간:%04d-12" % y
    else:
        기 = "%s:%04d-%02d-01~%s" % ("누적" if a == 1 else "구간", y, a, _말일(y, b))
    return {"기간": 기, "개월": 개월, "꼴": 열꼴(x)}


def 열꼴(이름):
    """열 이름에서 기간 표지를 뺀 나머지(「수량」 · 「금액」 · 「」)."""
    x = _달구간re.sub(" ", 이름 or "")
    x = _반기머리re.sub(" ", x)
    x = _분기머리re.sub(" ", x)
    x = _기re.sub(" ", x)
    x = _부분re.sub(" ", x)
    x = re.sub(r"(?:19|20)\d{2}\s*년?", " ", x)
    return re.sub(r"\s+", "", x)


def 열기간들(표, 문):
    """열이름마다 {"기간", "개월", "꼴"} 또는 None. 「제 N기」 의 가장 큰 N 이 그 보고서의 당기다.
    중간보고서의 당기 열은 누적 기간(시작~끝), 그 앞 기는 보고서 시작 하루 전에 끝나는 연간이다."""
    시, 끝, 개월, 중간 = 보고서기간(문)
    이름들 = 표.get("열이름") or []
    수들 = [int(m.group(1)) if m else None for m in (_기re.search(x or "") for x in 이름들)]
    # 판정 4회차 Q19. 「2025년 1~6월」 처럼 해와 달로 적은 머리는 그대로 기간이다(「제 N기」 보다 먼저 읽는다)
    낸 = [머리기간(x) for x in 이름들]
    수들 = [None if 낸[j] else n for j, n in enumerate(수들)]
    if not 끝 or not any(n is not None for n in 수들):
        return 낸
    큰 = max(n for n in 수들 if n is not None)
    for j, (x, n) in enumerate(zip(이름들, 수들)):
        if n is None:
            continue
        꼴 = 열꼴(x)
        부분 = bool(_부분re.search(x or ""))
        if 중간 and 부분:
            # 「제68기 반기」 처럼 앞 기에도 반기 표지가 있으면 전년 같은 누적 기간이다(넥센 6차 반기 연구개발비 표)
            차 = 큰 - n
            낸[j] = {"기간": "누적:%s~%s" % (_해빼기(시, 차).isoformat(), _해빼기(끝, 차).isoformat()), "개월": 개월, "꼴": 꼴}
            continue
        if 중간 and n == 큰:
            # 중간보고서 당기 열인데 반기 · 분기 표지가 없다(아세아 4차 반기 생산능력 「제14기」 는 연 능력과 같은 값). 길이를 정하지 않는다
            낸[j] = {"기간": "당기:%s~%s" % (시.isoformat(), 끝.isoformat()), "개월": None, "꼴": 꼴,
                     "길이": "열 이름에 반기 · 분기 표지가 없다. 연 기준 값인지 그 기간 값인지 원문 주석으로 정한다"}
            continue
        if 중간:
            밑 = 시 - datetime.timedelta(days=1)
            차 = 큰 - n - 1
        else:
            밑, 차 = 끝, 큰 - n
        e = _해빼기(밑, 차)
        낸[j] = {"기간": "연간:%04d-%02d" % (e.year, e.month), "개월": 12, "꼴": 꼴}
    return 낸


def 칸열(표, 칸들):
    """줄의 칸(이름 열 뒤)이 표의 몇 번째 열에서 시작하는지."""
    return max(0, (표.get("열수") or len(표.get("열이름") or [])) - len(칸들))


# 2026-12-03 11차 Q17: 표 바로 뒤 각주가 측정 정의를 바꿨다고 적으면(「26년부터 수량 기준에서 금액 기준으로 변경」) 열끼리 같은 자로 견줄 수 없다.
# 각주를 버리면 정의 바뀜이 추세로 읽힌다. 뒤 글 첫 두 문단(다음 절 머리 앞까지)에서 기준 · 정의 · 방식이 바뀌었다는 꼴을 찾아 표에 표지한다.
# 원문 문장 꼴의 규칙이고 판단값이 아니다
_정의변경re = re.compile(r"(기준|정의|방식|산정|집계|범위|단위)[^.。]{0,25}(변경|바뀌|달라|재분류|조정하였)|에서\s*[^.。]{1,20}(으로|로)\s*(변경|전환)")
_뒷절머리re = re.compile(r"^\s*(\d{1,2}\)|\d{1,2}\.\s|[가-하]\.\s|\(\d{1,2}\)|[IVX]+\.)")


def 정의변경각주(표):
    """표 뒤 각주가 정의 · 기준 변경을 적었으면 그 글 조각 목록, 없으면 []."""
    낸 = []
    for x in (표.get("뒷글") or [])[:2]:
        if not x or _뒷절머리re.match(x):
            break
        for m in _정의변경re.finditer(x):
            a = max(0, x.rfind("*", 0, m.start()), x.rfind(".", 0, m.start()) + 1)
            낸.append(x[a:m.end() + 15].strip(" *"))
    return 낸


# 2026-12-04 12차 한섬 Q16: 판가 표의 같은 줄 단가가 한 해에 크게 끊기면(상품 FY2018 305,442 에서 FY2019 93,793) 품목 구성이 바뀐 단절일 수 있는데
# 각주도 경보도 없었다. 이웃한 연간 열의 변화가 판단값(dart_원천문턱.json `판가단절`) 이상이면 표지를 단다. 값은 바꾸지 않는다
def _판가단절몫():
    try:
        with io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json"), encoding="utf-8") as f:
            return float(json.load(f)["판가단절"]["값"])
    except Exception:
        return None


def 판가단절(표, 줄, 열기):
    몫 = _판가단절몫()
    if not 몫:
        return []
    낸 = []
    for 줄1, (_이름, 칸들, _i) in zip(줄, 줄들(표)):
        시작 = 칸열(표, 칸들)
        연 = sorted((열기[시작 + k]["기간"], 표["열이름"][시작 + k], v) for k, v in enumerate(줄1["수"])
                   if v and v > 0 and 시작 + k < len(열기) and 열기[시작 + k] and 열기[시작 + k]["기간"].startswith("연간:"))
        for (기1, 열1, v1), (기2, 열2, v2) in zip(연, 연[1:]):
            변 = v2 / v1 - 1
            if abs(변) >= 몫:
                낸.append({"줄": 줄1["이름"], "앞열": 열1, "뒤열": 열2, "앞값": v1, "뒤값": v2, "변화": round(변, 4)})
    return 낸


def 표꼴(표, 종류, p, 문):
    줄, 오타 = [], []
    for 이름, 칸들, _i in 줄들(표):
        수들 = [칸수(c) for c in 칸들]
        줄.append({"이름": 이름, "칸": list(칸들), "수": 수들})
        # 7차 결함 12: 「90,95%」 처럼 쉼표를 소수점으로 쓴 칸은 수로 읽지 않고(null) 오타 후보로 짚는다. 고친 값은 후보일 뿐이다
        for j, c in enumerate(칸들):
            if 수들[j] is None and 공시표.쉼표소수(c) is not None:
                오타.append({"줄": 이름, "칸번호": j, "원문": c, "후보": 공시표.쉼표소수(c)})
    d = {"종류": 종류, "접수": os.path.basename(p)[:14], "문서이름": 문.get("문서이름"), "표번호": 표["번호"],
         "제목경로": [x for x in 표["제목경로"] if x and x.strip() != "목 차"], "앞글": 표["앞글"][-2:],
         "단위": 표.get("단위"), "열이름": 표["열이름"], "줄": 줄}
    열기 = 열기간들(표, 문)
    if any(열기):
        d["열기간"] = 열기
    # 8차 15번: 반기 · 분기 생산능력 칸은 그 기간 능력이다. 값은 그대로 두고 기간 표지와 연환산 칸을 더한다
    모름 = [(j, x) for j, x in enumerate(열기) if x and x["기간"].startswith("당기:")]
    if 종류 == "생산능력" and 모름:
        d["기간표지"] = [{"열": 표["열이름"][j], "기간": x["기간"][3:], "개월": None, "연환산배수": None, "길이": x["길이"]} for j, x in 모름]
    부분 = [(j, x) for j, x in enumerate(열기) if x and x["기간"].startswith("누적:") and x["개월"] and x["개월"] < 12]
    if 종류 == "생산능력" and 부분:
        d["기간표지"] = (d.get("기간표지") or []) + [
            {"열": 표["열이름"][j], "기간": x["기간"][3:], "개월": x["개월"], "연환산배수": round(12.0 / x["개월"], 6)} for j, x in 부분]
        d["연환산_주의"] = "반기 · 분기 칸은 그 기간(%s개월) 능력이다. 연 능력과 견줄 때는 `연환산` 칸(값 × 12 ÷ 개월)을 쓴다. 원문 값은 바꾸지 않았다" % (
            " · ".join(sorted({"%d" % x["개월"] for _j, x in 부분})))
        부분열 = {j: x for j, x in 부분}
        for 줄1, (_이름, 칸들, _i) in zip(줄, 줄들(표)):
            시작 = 칸열(표, 칸들)
            연 = [None] * len(칸들)
            for k, v in enumerate(줄1["수"]):
                x = 부분열.get(시작 + k)
                if x and v is not None:
                    연[k] = round(v * 12.0 / x["개월"], 6)
            if any(v is not None for v in 연):
                줄1["연환산"] = 연
    가 = 가격단위(표)
    if 가:
        d["가격단위"] = 가
    섞 = None if 가 else 단위섞임(표)
    if 섞:
        d["열단위"] = 섞[2]
        d["단위섞임"] = ("단위 줄이 물량(%s)과 금액(%s) 두 단위다. 표 `단위`(%s)는 한 단위만 잡았다. 열마다 `열단위` 를 본다. "
                       "물량 열 값을 금액(금액 Q)으로 쓰지 않는다" % (섞[0], 섞[1], 표.get("단위") or "-"))
    가줄 = 가동률줄(표)
    if 가줄:
        d["가동률줄"] = 가줄
    if 오타:
        d["오타"] = 오타
    각주 = 정의변경각주(표)
    if 각주:
        d["정의변경각주"] = 각주
        d["정의변경_주의"] = "표 뒤 각주가 기준 · 정의 변경을 적었다. 변경 앞뒤 열은 같은 자가 아닐 수 있다. 추세로 읽기 전에 원문 각주로 자를 맞춘다"
    단 = 판가단절(표, 줄, 열기) if 종류 == "제품가격변동" and any(열기) else []
    if 단:
        d["판가단절"] = 단
        d["판가단절_주의"] = ("같은 줄 단가가 이웃한 해 사이에 %d%% 넘게 바뀌었다(%s). 품목 구성 · 집계 기준이 바뀐 단절일 수 있다. "
                         "앞뒤 열을 한 계열로 이어 판가 추세 · P 경로에 쓰기 전에 원문으로 자를 맞춘다. 단절인지는 사람이 정한다"
                         % (round(_판가단절몫() * 100), "표 뒤 각주 있음" if 각주 else "표 뒤 각주 없음"))
    return d


def _줄키(이름):
    return re.sub(r"[\s·ㆍ,./()%]+", "", 이름 or "")


def _표묶기(표들):
    """같은 종류 표를 줄 이름이 겹치는 것끼리 묶는다(보고서마다 표 번호가 달라서). 겹침 = 줄 이름 교집합 ÷ 작은 쪽 ≥ 절반."""
    묶 = []                                               # [(종류, 줄이름 집합, [표 …])]
    for t in 표들:
        이름 = {_줄키(r["이름"]) for r in t["줄"] if r.get("이름")}
        if not 이름:
            continue
        best, 점 = None, 0.0
        for g in 묶:
            if g[0] != t["종류"]:
                continue
            겹 = len(이름 & g[1]) / float(min(len(이름), len(g[1])) or 1)
            if 겹 > 점:
                best, 점 = g, 겹
        if best is not None and 점 >= 0.5:
            best[1].update(이름)
            best[2].append(t)
        else:
            묶.append((t["종류"], set(이름), [t]))
    return 묶


def 기간대조(표들):
    """보고서가 다른 표끼리 같은 줄 · 같은 열 꼴 · 같은 기간 칸을 맞댄다. 돌려주는 것: {"같은칸", "다른칸", "오타대조"}."""
    다른, 오타, 같은 = [], [], 0
    for 종류, _이름, 무리 in _표묶기(표들):
        if len({t["접수"] for t in 무리}) < 2:
            continue
        칸 = {}                                           # 열쇠 (줄키, 순번, 꼴, 기간), 값 [{…}]
        for t in 무리:
            열기 = t.get("열기간") or [None] * len(t["열이름"])
            본 = {}
            for r in t["줄"]:
                k0 = _줄키(r["이름"])
                본[k0] = 본.get(k0, 0) + 1
                시작 = max(0, len(t["열이름"]) - len(r["칸"]))
                for k, 글 in enumerate(r["칸"]):
                    j = 시작 + k
                    x = 열기[j] if j < len(열기) else None
                    if not x:
                        continue
                    칸.setdefault((k0, 본[k0], x["꼴"], x["기간"]), []).append(
                        {"접수": t["접수"], "문서이름": t["문서이름"], "표번호": t["표번호"], "줄": r["이름"], "열": t["열이름"][j],
                         "칸": 글, "수": r["수"][k], "표단위": t.get("가격단위") or t.get("단위")})
        for (k0, _n, 꼴, 기간), 값들 in 칸.items():
            접들 = {v["접수"] for v in 값들}
            if len(접들) < 2:
                continue
            수있음 = [v for v in 값들 if v["수"] is not None]
            if len({v["수"] for v in 수있음}) <= 1:
                같은 += 1
                # 한쪽이 쉼표 소수 오타(수 없음)면 다른 보고서의 같은 칸 값과 오타 후보를 맞대 둔다
                for v in 값들:
                    if v["수"] is None and 공시표.쉼표소수(v["칸"]) is not None and 수있음:
                        오타.append({"종류": 종류, "줄": v["줄"], "기간": 기간, "꼴": 꼴, "오타칸": v["칸"], "오타후보": 공시표.쉼표소수(v["칸"]),
                                    "오타접수": v["접수"], "다른보고서값": 수있음[0]["수"], "다른보고서접수": 수있음[0]["접수"],
                                    "맞음": abs(공시표.쉼표소수(v["칸"]) - 수있음[0]["수"]) < 1e-9})
                continue
            값들 = sorted(값들, key=lambda v: v["접수"])
            뒤 = 값들[-1]
            수들 = sorted({v["수"] for v in 수있음})
            # 표시 단위 끝자리 하나 차이(백만원 표의 1)는 반올림을 다시 한 꼴이다. 싣되 경보 표에는 올리지 않는다(문턱이 아니라 표시 단위다)
            끝자리 = len(수들) == 2 and abs(수들[1] - 수들[0]) <= 1.0 and all(float(x).is_integer() for x in 수들)
            값별 = [{"수": x, "접수": [v["접수"] for v in 값들 if v["수"] == x]} for x in 수들]
            다른.append({"종류": 종류, "줄": 뒤["줄"], "꼴": 꼴, "기간": 기간, "판정": "끝자리" if 끝자리 else "다름", "값들": 값들, "값별": 값별,
                         "정정후보": {"접수": 뒤["접수"], "문서이름": 뒤["문서이름"], "표번호": 뒤["표번호"], "칸": 뒤["칸"], "수": 뒤["수"]},
                         "표단위다름": len({v["표단위"] for v in 값들}) > 1,
                         "글": "같은 기간 칸을 보고서마다 다르게 적었다. 뒤 보고서(접수 %s) 값을 정정 후보로 표지한다. 값은 고르지 않았다"
                               "(원문의 정정 사유 · 합계 검산을 보고 정한다)" % 뒤["접수"]})
    다른.sort(key=lambda x: (x["종류"], x["기간"], x["줄"]))
    return {"같은칸": 같은, "다른칸": 다른, "오타대조": 오타}


def 표모으기(고른, a, 원하는, 찾기, 꼴안맞음=None):
    표들 = []
    꼴안맞음 = [] if 꼴안맞음 is None else 꼴안맞음
    for p, 문 in 고른:
        앞종류, 앞경로 = None, None
        for 표 in 문["표"]:
            if a.장 == "II" and not II장인가(표):
                continue
            종류 = 종류붙이기(표)
            # 가격 표가 부문별로 이어지면(「[산업용 가스 부문]」 머리만 있고 「가격변동추이」 제목은 첫 표 앞에만) 둘째 표부터 「기타」 가 됐다.
            # 단가 단위 표이고 같은 절의 바로 앞 표가 가격 표면 그 종류를 잇는다
            if 종류 == "기타" and 앞종류 in ("제품가격변동", "원재료가격변동") and 앞경로 == 표["제목경로"][-1:] and 가격단위(표):
                종류 = 앞종류
            앞종류, 앞경로 = 종류, 표["제목경로"][-1:]
            까닭 = 숫자꼴(표, 종류)
            if 까닭:
                꼴안맞음.append({"접수": os.path.basename(p)[:14], "표번호": 표["번호"], "표제종류": 종류, "까닭": 까닭,
                              "열이름": 표["열이름"][:6]})
                종류 = "기타"
            if 찾기 and 찾기.search(공시표.맥락(표, 4)):
                표들.append(표꼴(표, "찾기" if 종류 == "기타" else 종류, p, 문))
                continue
            if 원하는 and 종류 not in 원하는 and not ("가동률" in 원하는 and 가동률줄(표)):
                continue
            if 종류 == "기타" and not a.모두:
                continue
            표들.append(표꼴(표, 종류, p, 문))
    return 표들


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="대상 원문 II장 표를 종류별로 뽑아 JSON 으로(네트워크 0회)")
    ap.add_argument("--폴더", default=os.path.dirname(여기), help="회차 폴더(기본: 이 스크립트의 위 폴더)")
    ap.add_argument("--보고서", action="append", nargs="+", default=[], metavar="접수번호",
                    help="읽을 보고서 접수번호(14자리). 여럿은 빈칸 · 쉼표로 잇거나 인자를 되풀이한다")
    ap.add_argument("--종류", default="", help="쉼표로 고른 종류(기본: 기타를 뺀 전부). 이름은 머리말 「종류」")
    ap.add_argument("--찾기", default="", help="표 앞 글 · 제목에 걸 정규식 하나 더(종류와 무관하게 낸다, 종류 「찾기」)")
    ap.add_argument("--모두", action="store_true", help="종류 「기타」 표도 낸다")
    ap.add_argument("--장", default="II", choices=["II", "전체"], help="II(사업의 내용, 기본) 또는 전체")
    ap.add_argument("--대조", default="모두", choices=["모두", "고른", "끔"],
                    help="같은 기간 칸 대조. 모두(기본, 회차의 대상 사업 · 반기 · 분기 원문 전부를 대조에만 읽는다) · 고른(고른 보고서끼리) · 끔")
    ap.add_argument("-o", "--출력", default=None, help="기본 {폴더}/_raw/공시표_II.json")
    a = ap.parse_args(argv)
    # 7차 결함 12: 「--보고서 A,B」 는 한 값 「A,B」 로 남아 아무 보고서도 고르지 못했고, 「--보고서 A B」 는 인자 오류였다. 펴서 14자리마다 나눈다
    a.보고서 = [x for 묶 in a.보고서 for 값 in 묶 for x in re.split(r"[,\s]+", 값) if x]
    틀린 = [x for x in a.보고서 if not re.fullmatch(r"\d{14}", x)]
    if 틀린:
        print("접수번호는 14자리 수입니다: %s" % ", ".join(틀린))
        return 2
    폴더 = os.path.abspath(a.폴더)
    고유 = 대상고유번호(폴더)
    xml들 = 원문XML들(폴더, 고유)
    if not xml들:
        print("대상 공시 원문 XML 이 없습니다(%s). dart_fetch.py 로 사업 · 반기보고서 원문을 먼저 받으십시오" % os.path.join(폴더, "_raw"))
        return 2
    고른 = 보고서고르기(xml들, set(a.보고서) if a.보고서 else None)
    if not 고른:
        print("고른 보고서를 읽지 못했습니다(접수번호 %s)" % ", ".join(a.보고서))
        return 2
    못읽은 = sorted(set(a.보고서) - {os.path.basename(p)[:14] for p, _ in 고른})
    if 못읽은:
        print("경보. 고른 접수번호 가운데 대상 원문 XML 이 없거나 읽지 못한 것: %s(남의 회사 원문은 읽지 않는다)" % ", ".join(못읽은))
    원하는 = {x.strip() for x in a.종류.split(",") if x.strip()}
    모르는 = 원하는 - {n for n, _ in 종류표} - {"기타"}
    if 모르는:
        print("모르는 종류: %s. 쓸 수 있는 것: %s" % (", ".join(sorted(모르는)), " · ".join(n for n, _ in 종류표)))
        return 2
    찾기 = re.compile(a.찾기) if a.찾기 else None
    꼴안맞음 = []
    표들 = 표모으기(고른, a, 원하는, 찾기, 꼴안맞음)
    # 8차 15번: 같은 기간 칸을 보고서끼리 맞댄다. 기본은 회차의 대상 원문 전부(대조에만 읽고 표는 내지 않는다)
    대조 = None
    if a.대조 != "끔":
        더 = []
        if a.대조 == "모두":
            고른접 = {os.path.basename(p)[:14] for p, _ in 고른}
            남은 = [x for x in xml들 if os.path.basename(x)[:14] not in 고른접]
            더 = [x for x in 보고서고르기(남은, {os.path.basename(x)[:14] for x in 남은})
                 if re.search(r"사업보고서|반기|분기", x[1].get("문서이름") or "")] if 남은 else []
        대조표 = 표들 + (표모으기(더, a, 원하는, 찾기) if 더 else [])
        대조 = 기간대조(대조표)
        대조["보고서"] = sorted({t["접수"] for t in 대조표})
    종류별 = {}
    for t in 표들:
        종류별[t["종류"]] = 종류별.get(t["종류"], 0) + 1
        if t.get("가동률줄") and t["종류"] != "가동률":
            종류별["가동률"] = 종류별.get("가동률", 0) + 1          # 생산실적 표 안의 가동률 줄도 가동률 표로 센다(「빠진종류」 오보 방지)
    빠진 = [k for k in 기본종류 if (not 원하는 or k in 원하는) and k not in 종류별]
    해당없음, 생략, 빠진 = 없음가르기(고른, 빠진)
    out = {"도구": "공시표뽑기.py", "만든시각": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "대상고유번호": 고유,
           "보고서": [{"접수": os.path.basename(p)[:14], "문서이름": 문.get("문서이름"), "기간": 문.get("기간"),
                     "파일": os.path.relpath(p, 폴더)} for p, 문 in 고른],
           "표": 표들, "종류별": 종류별, "빠진종류": 빠진}
    if 해당없음 or 생략:
        out["해당없음종류"], out["공시생략종류"] = 해당없음, 생략
    if 꼴안맞음:
        out["꼴안맞음"] = 꼴안맞음
    정의변경 = [{"접수": t["접수"], "표번호": t["표번호"], "종류": t["종류"], "각주": t["정의변경각주"]} for t in 표들 if t.get("정의변경각주")]
    if 정의변경:
        out["정의변경"] = 정의변경
    if 대조 is not None:
        out["기간대조"] = 대조
    q = a.출력 or os.path.join(폴더, "_raw", "공시표_II.json")
    if not os.path.isabs(q):
        q = os.path.join(폴더, q)
    os.makedirs(os.path.dirname(q), exist_ok=True)
    with io.open(q, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("보고서: %s" % " · ".join("%s %s" % (x["문서이름"], x["접수"]) for x in out["보고서"]))
    for t in 표들:
        print("  %-8s %s 표%-4s %-28s 열 %d · 줄 %d · 단위 %s%s%s" % (t["종류"], t["접수"], t["표번호"], " > ".join(t["제목경로"][-2:])[:28],
                                                        len(t["열이름"]), len(t["줄"]), t.get("가격단위") or t["단위"] or "-",
                                                        " · 가동률 줄 %d" % len(t["가동률줄"]) if t.get("가동률줄") else "",
                                                        " · 오타 후보 %d" % len(t["오타"]) if t.get("오타") else ""))
    for t in 표들:
        for x in t.get("오타") or []:
            print("경보. 원문 오타 후보. %s 표%s 「%s」 %s 칸 「%s」 는 쉼표를 소수점으로 쓴 꼴이다. 수로 읽지 않았다(후보 %s). 원문을 보고 정한다"
                  % (t["접수"], t["표번호"], x["줄"], "%d번째" % (x["칸번호"] + 1), x["원문"], x["후보"]))
    for t in 표들:
        for x in t.get("기간표지") or []:
            if x["개월"] is None:
                print("알림. %s 표%s 생산능력 「%s」 칸은 %s 당기 열인데 %s. 연환산하지 않았다" % (t["접수"], t["표번호"], x["열"], x["기간"], x["길이"]))
                continue
            print("알림. %s 표%s 생산능력 「%s」 칸은 %s %d개월 능력이다. 줄마다 `연환산`(× %.4g)을 곁에 두었다. 원문 값은 그대로다"
                  % (t["접수"], t["표번호"], x["열"], x["기간"], x["개월"], x["연환산배수"]))
    for t in 표들:
        for x in t.get("판가단절") or []:
            print("경보. %s 표%s 판가 「%s」 %s %s 에서 %s %s 로 %+.1f%%. 품목 구성 · 기준이 바뀐 단절일 수 있다(`판가단절`). 이어 쓰기 전에 원문을 본다"
                  % (t["접수"], t["표번호"], x["줄"], x["앞열"], "{:,.0f}".format(x["앞값"]), x["뒤열"], "{:,.0f}".format(x["뒤값"]), x["변화"] * 100))
    for t in 표들:
        if t.get("단위섞임"):
            량 = sorted({u for u in t["열단위"] if u and not re.fullmatch(_돈re, u)})
            print("경보. %s 표%s %s 단위 줄이 물량(%s) · 금액 두 단위인데 표 `단위` 는 %s 하나다. 열마다 `열단위` 를 본다. 물량 열을 금액 Q 로 쓰지 않는다"
                  % (t["접수"], t["표번호"], t["종류"], " · ".join(량), t.get("단위") or "-"))
    if 대조 is not None:
        큰 = [x for x in 대조["다른칸"] if x["판정"] == "다름"]
        끝 = [x for x in 대조["다른칸"] if x["판정"] == "끝자리"]
        print("같은 기간 칸 대조: 보고서 %d편 · 같은 칸 %d · 다른 칸 %d(끝자리 하나 차이 %d건은 `기간대조.다른칸` 에만 싣는다)"
              % (len(대조["보고서"]), 대조["같은칸"], len(큰), len(끝)))
        if 큰:
            print("경보. 같은 기간 칸이 보고서마다 다르다(뒤 보고서 값을 정정 후보로 표지 · 값은 고르지 않음)")
            print("  %-8s %-34s %-4s %-14s %s" % ("종류", "줄", "꼴", "기간", "값(접수 표)"))
            for x in 큰:
                print("  %-8s %-34s %-4s %-14s %s" % (x["종류"], x["줄"][:34], x["꼴"] or "-", x["기간"],
                                                  " / ".join("%s(%s 표%s)" % (v["칸"], v["접수"], v["표번호"]) for v in x["값들"])))
        for x in 대조["오타대조"]:
            print("  오타 후보 대조. %s 「%s」 %s 칸 「%s」 후보 %s · 다른 보고서(%s) 같은 칸 %s%s"
                  % (x["오타접수"], x["줄"], x["기간"], x["오타칸"], x["오타후보"], x["다른보고서접수"], x["다른보고서값"],
                     " · 같다" if x["맞음"] else " · 다르다"))
    for x in out.get("정의변경") or []:
        print("경보. %s 표%s(%s) 뒤 각주가 기준 · 정의 변경을 적었다. 변경 앞뒤 열을 같은 자로 견주지 않는다: 「%s」"
              % (x["접수"], x["표번호"], x["종류"], " / ".join(c[:70] for c in x["각주"])))
    for x in 꼴안맞음:
        print("알림. %s 표%s 는 표제 낱말로 「%s」 이지만 %s. 「기타」 로 두었다(열 %s)" % (
            x["접수"], x["표번호"], x["표제종류"], x["까닭"], " · ".join(x["열이름"])))
    for x in 해당없음:
        print("해당 없음: %s (%s%s)" % (x["종류"], x["까닭"], ". 「%s」" % x["근거글"][:80] if x.get("근거글") else ""))
    for x in 생략:
        print("공시 생략: %s (%s. 「%s」)" % (x["종류"], x["까닭"], x["근거글"][:80]))
    if 빠진:
        print("못 찾은 종류: %s (그 보고서에 표가 없거나 표제 낱말이 다르다. --찾기 로 다시 본다)" % " · ".join(빠진))
    print("결과: %s (표 %d)" % (q, len(표들)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
