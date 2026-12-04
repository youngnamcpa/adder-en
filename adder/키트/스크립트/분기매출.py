# -*- coding: utf-8 -*-
"""분기매출: 정기보고서 원문의 매출 주석 표에서 분기 매출을 뽑는다. 표현 추출(B2 갈래의 `표현추출.json`)이 없어도 돈다.

왜 있나
  계절추세.py(잔여 기간 길 4)와 상태공간.py 는 분기 매출을 `_raw/표현실현.json` 의 실현매출에서만 얻었다. 표현실현.py 는
  회사가 가격과 물량을 말로 설명한 표현 행이 있어야 돈다. 그래서 가격을 말로 설명하지 않는 회사는 분기, 반기 보고서에
  매출 표가 있어도 분기 매출이 들어오지 않았다. 이 도구는 표현 대조와 상관없이 분기 매출만 뽑아 `_raw/분기매출.json` 에 둔다.
  표현실현.json 이 있으면 계절추세와 상태공간은 종전대로 그쪽을 먼저 읽는다. 이 파일은 그쪽에 실현매출이 없을 때의 재료다.

무엇을 하나
  1. `_raw/dart_제출이력.json` 에서 정기보고서(1분기, 반기, 3분기, 사업)를 고른다(같은 기간의 정정본은 늦게 낸 것).
     가정을 주면 재무기준일 뒤에 끝나는 기간의 보고서는 읽지 않는다.
  2. 보고서 원문(`_raw/**/<접수번호>.txt`. dart_fetch `원문` 이 남긴 꼴)에서 매출 주석 표를 찾는다.
     찾는 법: 표 앞 글귀(`표글귀`. 예: 「고객과의 계약에서 생기는 수익의 구분」 「매출액의 내역」) 뒤에서
     「이름 숫자…」 줄이 이어지다 「합계」 줄로 끝나고, 열마다 줄의 합이 합계와 같은 첫 표. 품목 이름을 미리 받지 않는다.
     글귀 표도 XML 표도 없으면 꼴로 찾는다(에스원 9차 14번: 「매출실적」 「매출 현황」 「영업실적」 처럼 제목이 다른 표). 닻 낱말(매출 · 영업실적 · 수익)
     뒤에서 머리의 기간 열(제N기 · 당기 · 2026년) 수가 금액 열 수와 같고, 열마다 줄의 합(부문 소계 줄은 뺀다)이 합계와 같고, 당기 합계가 같은 원문의
     매출액과 맞는(상태공간설정.json 분기매출.꼴매출대조허용) 첫 표. 「△」 는 음수로 읽는다.
  3. 표의 열을 읽는다. 반기, 3분기 보고서에 「3개월」 과 「누적」 이 같이 있으면 3개월 값을 그대로 쓴다.
     누적만 있으면 앞 보고서의 누적을 빼서 3개월 값을 만든다(2분기 = 반기 누적 - 1분기, 3분기 = 3분기 누적 - 반기 누적).
     4분기 = 사업보고서 연간 - 3분기 누적.
  4. 표의 단위(원, 천원, 백만원 등)를 읽어 백만 단위로 맞춘다. 보고서마다 단위가 달라도 빼기가 맞는다.
  5. 재료가 모자라면 무엇이 모자란지 적는다(`모자람`). 어느 보고서 원문이 없는지와 받는 명령을 같이 적는다.

값을 정하지 않는다. 가정 파일은 날짜(재무기준일, 결산월)만 읽고 고치지 않는다. 회사, 업종, 품목 이름은 이 도구에 없다.

사용
    python 스크립트/분기매출.py 가정.json                 # 가정 곁 _raw 의 원문만 읽는다(네트워크 없음)
    python 스크립트/분기매출.py 가정.json --받기           # 없는 원문을 OpenDART 로 받는다(dart_fetch 원문. 회차 폴더에서만)
    python 스크립트/분기매출.py 가정.json --분기수 16      # 받기와 모자람 판정의 목표 분기 수(기본: 계절추세 지표최소분기)
    python 스크립트/분기매출.py --뿌리 회차폴더            # 가정 없이(시험, 사본)
    python 스크립트/분기매출.py 가정.json --글귀 "부문별 매출"   # 표 앞 글귀를 더한다(쉼표로 여럿)

읽는 것: 가정 곁 `_raw/`(또는 --뿌리)
    dart_제출이력.json     dart_fetch 의 list.json 응답
    dart_기업개황.json     결산월(acc_mt). 없으면 가정의 기간.결산월, 그것도 없으면 12
    **/<접수번호>.txt      원문 텍스트
    스크립트/상태공간설정.json 의 계절추세.최소분기, 지표최소분기(모자람 판정과 받기 목표. 이 도구가 새로 정한 문턱은 없다)
내는 것: `_raw/분기매출.json`
    {"형식": "분기매출 1", "만든날", "설정": {결산월, 단위, 통화, 표글귀, 기준분기, 최소분기, 목표분기수},
     "입력": {"보고서": [{기간, 접수, 보고서, 원문, 표, 열, 표단위, 줄}]},
     "실현매출": [{"분기", "값": {품목: 값}, "합계", "접수", "만든법", "합계차", "누적대조차"}],     표현실현.json 의 실현매출과 같은 꼴
      "실현매출_검산": [글], "이어진분기": {"끝", "수", "처음"}, "모자람": null 또는 {"글", "없는원문": [...], "명령": [...]}, "신호": []}
    품목은 표의 줄 이름에서 빈칸을 떼고 끝의 「액」 을 뗀 글로 보고서끼리 잇는다(「제품매출」 과 「제품매출액」, 「합 계」 와 「합계」 를 같은 줄로 본다).
    산출에 적는 품목 이름은 가장 늦은 보고서의 표에 적힌 글 그대로다.
    누적대조차 = 3개월 열과 (누적 - 앞 보고서 누적)의 차이(백만). 둘 다 있을 때만 적는다. 재작성이나 단위 반올림의 크기를 보는 관측이다.
종료 코드: 0 통과(분기가 0개여도 산출과 모자람을 적었으면 통과) . 2 입력오류(제출이력 없음, 꼴 깨짐)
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
except Exception:                                            # noqa: BLE001
    pass

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 입력오류  # noqa: E402
import 표현실현 as X  # noqa: E402

형식 = "분기매출 1"
산출이름 = "분기매출.json"
받는딱지 = "분기매출"
# 표 앞 글귀: 회계 주석에서 매출 구성 표 바로 앞에 오는 일반 문구다(회사 이름이 아니다). 빈칸을 뗀 글에 대 본다.
표글귀 = (r"고객과의계약에서생기는수익의(?:품목별|유형별|종류별)?구분", r"수익의구분", r"매출액?의?구성내역", r"매출액?의내역",
       r"매출액?의?구성은", r"품목별매출", r"제품별매출", r"매출유형별")
합계말 = ("합계", "총계", "계", "매출액합계", "수익합계")
소계말 = ("소계", "부문계", "부문소계", "부문합계", "사업부문계")       # 다단 표(부문 · 유형 · 품목)의 부문 소계 줄. 합계와 함께 더하지 않는다
# 꼴 찾기(2026-12-03 에스원 9차 14번): 표 앞 글귀가 없을 때(「매출실적」 「매출 현황」 「영업실적」 「부문별 매출」 처럼 제목이 회사마다 다르다)
# 닻 낱말 뒤에서 「기간 열 머리 + 금액 열 + 합계 줄」 꼴의 표를 찾는다. 닻은 일반 회계 낱말이다(업종 이름이 아니다). 머리의 기간 열 수가 금액 열 수와
# 맞아야 하고(3개월 · 누적 짝이면 두 배), 열마다 줄의 합이 합계와 같아야 한다.
꼴닻 = (r"매출", r"영업실적", r"수익")
_기간열 = re.compile(r"제\s*\d+\s*(?:\(\s*[당전]\s*\)\s*)?기|(?<![가-힣])(?:당|전|전전)\s*(?:반기|분기|기)(?:말)?(?![가-힣])|"
                  r"(?:19|20)\d{2}\s*년(?:도)?(?!\s*\d{1,2}\s*월)|\bFY\s*'?\d{2,4}\b")
단위배 = {"": 1.0, "천": 1e3, "만": 1e4, "백만": 1e6, "억": 1e8, "십억": 1e9, "조": 1e12}
통화말 = {"원": "원", "KRW": "원", "USD": "USD", "달러": "USD", "US$": "USD", "미달러": "USD", "엔": "JPY", "JPY": "JPY",
        "위안": "CNY", "CNY": "CNY", "유로": "EUR", "EUR": "EUR"}
창 = 2500                                                      # 글귀 뒤에서 표를 읽는 글자 수
머리창 = 400                                                   # 표의 첫 줄은 글귀 뒤 이 글자 안에서 시작해야 한다(멀리 있는 다른 표를 집지 않게. 표 머리 길이의 여유값)
_수토큰 = re.compile(r"^\(?[-△]?\d[\d,]*\)?$")                 # △ 는 음수(국내 공시 관례)
_단위 = re.compile(r"단위\s*[:：]?\s*([^\s)]+)")
# 표 머리 낱말: 첫 줄 이름 앞에 붙어 오는 것을 뗀다
_머리말 = re.compile(r"^(?:구|분|구분|과목|내역|금액|장부금액|공시금액|당기|전기|당분기|전분기|당반기|전반기|당기말|전기말|3개월|누적|누계|"
                   r"제|기|분기|반기|\(당\)|\(전\)|[:：]|.*\)|\(.*|\d+|제\d+기)$")


# ═════════════════════════════════════ 표 하나

def 품목키(이름):
    """표의 줄 이름. 돌려줌: 보고서끼리 잇는 열쇠. 빈칸을 떼고 끝의 「액」 을 뗀다."""
    s = re.sub(r"\s+", "", 이름 or "")
    return s[:-1] if len(s) > 2 and s.endswith("액") else s


def 단위읽기(글):
    """「단위 : 천원」 꼴. 돌려줌: (배수, 통화, 적힌 글) 또는 None."""
    m = None
    for m in _단위.finditer(글):
        pass
    if not m:
        return None
    u = m.group(1).strip(" ,.")
    for 통 in sorted(통화말, key=len, reverse=True):
        if u.upper().endswith(통.upper()):
            앞 = u[:len(u) - len(통)]
            if 앞 in 단위배:
                return 단위배[앞], 통화말[통], u
    return None


def _줄들(글):
    """빈칸으로 가른 글. 돌려줌: [(이름 낱말들, [수], 시작 자리)]. 수 = 「1,234」 「(1,234)」. 숫자 줄에 낀 「-」 는 0 으로 읽는다."""
    토 = [(m.group(0), m.start()) for m in re.finditer(r"\S+", 글)]
    줄, 이름, 수, 자리 = [], [], [], None
    i = 0
    while i < len(토):
        t, p = 토[i]
        수꼴 = bool(_수토큰.match(t))
        if not 수꼴 and t in ("-", "－") and 수:                 # 숫자 줄 안의 빈 칸
            수꼴, t = True, "0"
        if not 수꼴 and t == "△" and i + 1 < len(토) and _수토큰.match(토[i + 1][0]):   # 「△ 18,061」 처럼 띄어 쓴 음수
            i += 1
            수꼴, t = True, "△" + 토[i][0].lstrip("△-")
        if 수꼴:
            수.append(X._숫자(t.replace("△", "-")) if t != "0" else 0)
        else:
            if 수:
                줄.append((이름, 수, 자리))
                이름, 수, 자리 = [], [], None
            if 자리 is None:
                자리 = p
            이름.append(t)
        i += 1
    if 수:
        줄.append((이름, 수, 자리))
    return 줄


def _첫이름(낱말들):
    """표의 첫 줄 이름에는 표 머리(구분, 당기, 전기, 3개월, 누적, 단위)가 앞에 붙어 온다. 마지막 머리 낱말 뒤만 남긴다."""
    끝 = -1
    for i, w in enumerate(낱말들):
        if _머리말.match(w):
            끝 = i
    뒤 = 낱말들[끝 + 1:]
    return 뒤 if 뒤 else 낱말들[-1:]


def 표후보들(글, 글귀=표글귀):
    """원문 글에서 매출 구성 표 후보를 글 차례대로 낸다.
    후보 {"줄": [(품목, [수])], "합계": [수], "열수", "머리": 표 앞 글, "단위": (배수, 통화, 적힌 글) 또는 None, "글귀", "이름": {열쇠: 적힌 이름}}.
    글귀가 나오는 자리마다 그 뒤 `머리창` 글자 안에서 시작하는 표를 보고, 열마다 줄의 합이 합계와 같을 때만 후보다
    (천원, 백만원 표의 끝자리 반올림 차는 줄 수만큼까지 받는다. 차이는 산출의 「합계차」 에 남는다)."""
    t = X.정규(글)
    무, 자리표 = [], []                                         # 빈칸 뗀 글과 원래 자리
    for i, c in enumerate(t):
        if c != " ":
            무.append(c)
            자리표.append(i)
    무 = "".join(무)
    시작들 = sorted({(자리표[m.end() - 1] + 1, g) for g in 글귀 for m in re.finditer(g, 무)})
    for 시작, g in 시작들:
        조각 = t[시작:시작 + 창]
        줄 = _줄들(조각)
        for k, (이름, 수, _p) in enumerate(줄):
            if re.sub(r"\s+", "", "".join(이름)) not in 합계말:
                continue
            열 = len(수)
            몸 = []
            for 이름2, 수2, p2 in reversed(줄[:k]):
                if len(수2) != 열:
                    break
                몸.append((이름2, 수2, p2))
            몸.reverse()
            찾음 = None
            for 앞 in range(len(몸)):                           # 앞에 붙은 머리 숫자 줄(「제 26 (당) 분기」)을 하나씩 떼며 합을 본다
                쓸 = 몸[앞:]
                for 고른 in (쓸, [r for r in 쓸 if not _소계인가(r[0])]):
                    if 고른 and all(abs(sum(r[1][c] for r in 고른) - 수[c]) <= len(고른) for c in range(열)):   # 줄 수만큼의 끝자리 반올림 차는 받는다
                        찾음 = 고른
                        break
                if 찾음:
                    break
            if 찾음 and 찾음[0][2] is not None and 찾음[0][2] <= 머리창:
                첫 = 찾음[0]
                머리 = 조각[:첫[2]] + " " + " ".join(첫[0][:max(0, len(첫[0]) - len(_첫이름(첫[0])))])
                이름들 = [" ".join(_첫이름(첫[0]))] + [" ".join(r[0]) for r in 찾음[1:]]
                단 = 단위읽기(t[max(0, 시작 - 400):시작] + " " + 머리)
                yield {"줄": [(품목키(n), r[1]) for n, r in zip(이름들, 찾음)], "합계": 수, "열수": 열,
                       "머리": 머리.strip(), "단위": 단, "글귀": g, "이름": {품목키(n): n for n in 이름들},
                       "기간열": [m.group(0) for m in _기간열.finditer(머리)]}
            break                                              # 이 글귀 뒤 첫 합계 줄만 본다


def _소계인가(낱말들):
    """줄 이름(낱말들)이 소계인가. 「소계」 「부문 계」 처럼 이름 끝이 소계말이다. 다단 표는 앞에 부문 이름이 붙어 온다(「기 타 부문 계」)."""
    s = re.sub(r"\s+", "", "".join(낱말들))
    return s in 소계말 or any(s.endswith(x) for x in 소계말)


_매출줄 = re.compile(r"(?:^|\s)(?:[IⅠ1]\.\s*)?(?:매출액|매출|수익\s*\(\s*매출액?\s*\)|영업수익)\s+(\(?[-△]?\s?\d[\d,]*\)?)(?=\s)")


def _꼴허용():
    try:
        return float(json.load(io.open(os.path.join(여기, "상태공간설정.json"), encoding="utf-8"))["분기매출"]["꼴매출대조허용"]["값"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0.005


def _매출과맞나(합, 매출값들, 허용):
    """표 합계가 원문의 매출액 가운데 하나와 1000 단위 배수를 맞춰 허용 안에서 같은가."""
    import math                                                # noqa: PLC0415
    if not 합:
        return False
    for c in 매출값들:
        if c <= 0:
            continue
        r = c / abs(합)
        k = round(math.log10(r) / 3) * 3
        if abs(r / 10 ** k - 1) <= 허용:
            return True
    return False


def 꼴표찾기(글, 종류=None):
    """표 앞 글귀가 없을 때. 닻 낱말 뒤에서 기간 열 머리가 금액 열 수와 맞는 매출 표를 찾는다(에스원 9차 14번).
    돌려줌: 표찾기 와 같은 꼴의 (표, 열 뜻) 또는 (None, None). 표에 "꼴": True 를 단다.
    닻 낱말이 계정 이름(외상매출금 · 미수수익)에도 들어 있으므로, 당기 합계가 같은 원문의 매출액(손익계산서 · 요약재무정보)과 맞는 표만 받는다
    (허용 상대 차: 상태공간설정.json 분기매출.꼴매출대조허용, 판단값)."""
    매출값들 = {abs(X._숫자(m.group(1).replace("△", "-").replace(" ", ""))) for m in _매출줄.finditer(X.정규(글))}
    허용 = _꼴허용()
    본 = set()
    for 표 in 표후보들(글, 꼴닻):
        열쇠 = (tuple(표["합계"]), 표["머리"][-80:])
        if 열쇠 in 본:
            continue
        본.add(열쇠)
        n = len(표["기간열"])
        석 = "3개월" in re.sub(r"\s+", "", 표["머리"])
        if n < 1 or not (n == 표["열수"] or (석 and 2 * n == 표["열수"])):
            continue
        표 = dict(표, 꼴=True, 글귀="꼴(기간 열 %d · 금액 열 %d · 합계 · 매출액 대조)" % (n, 표["열수"]))
        자 = 열읽기(표, 종류 or "FY")
        if not 자 or not _매출과맞나(표["합계"][자["누"]], 매출값들, 허용):
            continue
        return 표, (자 if 종류 else None)
    return None, None


def 표찾기(글, 글귀=표글귀, 종류=None):
    """첫 후보(연결 주석이 별도 주석보다 앞에 온다). 종류(1Q | H | 3Q | FY)를 주면 열 뜻을 읽을 수 있는 첫 후보.
    돌려줌 (표, 열 뜻) 또는 (열 뜻을 못 읽은 첫 후보, None) 또는 (None, None)."""
    첫 = None
    for 표 in 표후보들(글, 글귀):
        if 종류 is None:
            return 표, None
        자 = 열읽기(표, 종류)
        if 자:
            return 표, 자
        첫 = 첫 or 표
    return 첫, None


def _XML표하나(G, D, t, 세표, 누표):
    r = D.부문열표(t)
    배 = G.단위배수(t.get("단위"))
    if not r or 배 is None:
        return 세표, 누표
    if "3개월" in G.표준(" ".join(t.get("앞글") or [])[-40:]):
        return 세표 or (t, r, 배), 누표
    return 세표, 누표 or (t, r, 배)


def XML표찾기(txt경로, 종류=None):
    """글 표를 못 찾았을 때만 쓴다(7차 회차 19번). 원문 txt 곁 XML 의 연결 주석에서 부문을 열 묶음으로 둔 「수익의 구분」 표를 읽는다
    (dart_원천.부문열표. 머리 줄이 부문 이름이고 몸에 「고객과의 계약에서 생기는 수익」 줄이 있는 꼴). 앞글에 「3개월」 이 있는 표는 3개월 열,
    없는 표는 누적 열로 본다. 돌려줌: 표찾기 와 같은 꼴의 (표, 열 뜻) 또는 (None, None)."""
    try:
        import 공시표 as G                                   # noqa: PLC0415
        import dart_원천 as D                                # noqa: PLC0415
    except Exception:                                        # noqa: BLE001
        return None, None
    xml = G.곁XML(txt경로)
    # 본문에 연결 주석이 없는 해(첨부 감사보고서에만 있다)는 첨부 연결 감사보고서(…_00761, DART 첨부 번호 관례 · dart_원천 과 같다)를 본다
    첨부 = re.sub(r"\.xml$", "_00761.xml", xml) if xml else None
    세표, 누표 = None, None
    for 길, 붙음 in ((xml, False), (첨부 if 첨부 and os.path.exists(첨부) else None, True)):
        문 = G.읽기(길) if 길 else None
        if not 문 or 누표:
            continue
        있음 = any(t["연결"] is True for t in 문["표"])
        if not 붙음 and not 있음:
            continue
        for t in 문["표"]:
            if (not 붙음 and t["연결"] is not True) or not D._당기표인가(t) or not re.search(D._부문열표글, G.맥락(t)):
                continue
            세표, 누표 = _XML표하나(G, D, t, 세표, 누표)
    if not 누표:
        return None, None
    t, r, 배 = 누표
    이름들 = [n for n, _v in r["부문"]]
    쌍 = 세표 if (세표 and [n for n, _v in 세표[1]["부문"]] == 이름들 and 세표[2] == 배) else None
    단글 = (t.get("단위") or "").replace(" ", "")
    통 = next((통화말[c] for c in sorted(통화말, key=len, reverse=True) if 단글.upper().endswith(c.upper())), "원")
    줄 = [(품목키(n), ([dict(쌍[1]["부문"])[n]] if 쌍 else []) + [v]) for n, v in r["부문"]]
    합 = [sum(v[c] for _n, v in 줄) for c in range(2 if 쌍 else 1)]
    if r["총"] is not None:
        합[-1] = r["총"]
    if 쌍 and 쌍[1]["총"] is not None:
        합[0] = 쌍[1]["총"]
    표 = {"줄": 줄, "합계": 합, "열수": len(합), "머리": "3개월 누적" if 쌍 else "누적",
         "단위": (배, 통, 단글), "글귀": "XML 부문 열 표(%s)" % (t["제목경로"][-1] if t.get("제목경로") else "수익의 구분"),
         "이름": {품목키(n): n for n in 이름들}, "판정": r["판정"]}
    return 표, (열읽기(표, 종류) if 종류 else None)


def _당기열(기간열):
    """기간 열 머리들에서 당기 열 번호. 「제50기 · 제49기」 와 해(2026년 · 2025년)는 가장 큰 수, 「당 · 전」 은 당. 못 가리면 None."""
    수 = []
    for x in 기간열:
        m = re.search(r"\d+", x)
        수.append(int(m.group(0)) if m else None)
    if all(v is not None for v in 수) and len(set(수)) == len(수):
        return 수.index(max(수))
    당 = [i for i, x in enumerate(기간열) if re.match(r"당", re.sub(r"\s+", "", x))]
    return 당[0] if len(당) == 1 else None


def 열읽기(표, 종류):
    """표의 열 뜻. 돌려줌: {"세": 3개월 열 번호 또는 None, "누": 누적 열 번호, "꼴"} 또는 None(열 뜻을 모른다).
    종류 = 1Q | H | 3Q | FY. 1분기와 사업보고서는 당기 열 하나가 3개월(또는 연간)이자 누적이다."""
    열 = 표["열수"]
    머 = re.sub(r"\s+", "", 표["머리"])
    석 = "3개월" in 머
    if 표.get("꼴") and not 석 and len(표.get("기간열") or []) == 열 and 열 >= 1:
        당 = _당기열(표["기간열"])                              # 꼴 표만: 기간 열 머리가 열마다 하나(당기 · 전기 · 전전기)면 당기 열이 누적(1분기 · 사업은 당기)이다
        if 당 is None:
            return None
        return {"세": None, "누": 당, "꼴": ("당기 열" if 종류 in ("1Q", "FY") else "누적뿐") + "(기간 열 %d개)" % 열}
    if 종류 in ("1Q", "FY"):
        if 열 in (1, 2) or (열 == 4 and 석):
            return {"세": None, "누": 0, "꼴": "당기 열"}
        return None
    if 석 and 열 in (2, 4):
        return {"세": 0, "누": 1, "꼴": "3개월 · 누적"}
    if not 석 and 열 in (1, 2):
        return {"세": None, "누": 0, "꼴": "누적뿐"}
    return None


# ═════════════════════════════════════ 보고서들에서 분기로

def 보고서읽기(보고, 읽기, 글귀=표글귀, 경로=None):
    """{(해, 종류): 제출이력 행}. 돌려줌: ({(해, 종류): {"세", "누", "합세", "합누", "접수", …}}, 입력 줄들, 검산 줄들).
    값은 백만 단위다."""
    낸, 입력, 검 = {}, [], []
    for k in sorted(보고):
        r = 보고[k]
        한 = {"기간": "%d %s" % k, "접수": r.get("rcept_no"), "보고서": r.get("report_nm"), "원문": False, "표": None}
        입력.append(한)
        글 = 읽기(r.get("rcept_no"))
        if 글 is None:
            continue
        한["원문"] = True
        표, 자 = 표찾기(글, 글귀, k[1])
        if 표 is None and 경로:                                # 7차 회차 19번: 글 표가 없으면 곁 XML 의 부문 열 표
            표, 자 = XML표찾기(경로(r.get("rcept_no")), k[1])
        if 표 is None:                                         # 9차 회차 14번: 글귀도 XML 표도 없으면 꼴(기간 열 + 금액 열 + 합계)로
            표, 자 = 꼴표찾기(글, k[1])
        if 표 is None:
            한["표"] = "못 찾음"
            검.append("%s %s 매출 구성 표를 못 찾았다(표 앞 글귀가 없거나 줄의 합이 합계와 다르다. --글귀 로 글귀를 더할 수 있다)" % (한["기간"], 한["접수"]))
            continue
        한.update(표=표["글귀"], 줄=[n for n, _ in 표["줄"]], 열=자["꼴"] if 자 else "열 %d개(뜻 모름)" % 표["열수"],
                 표단위=None if not 표["단위"] else 표["단위"][2])
        if 자 is None:
            검.append("%s %s 표의 열 %d개가 무엇인지 모른다(3개월, 누적 머리가 없다). 쓰지 않았다" % (한["기간"], 한["접수"], 표["열수"]))
            continue
        if 표["단위"] is None:
            검.append("%s %s 표의 단위를 못 읽었다. 쓰지 않았다" % (한["기간"], 한["접수"]))
            continue
        배 = 표["단위"][0] / 1e6

        def 열값(c):
            d = {}
            for n, 수 in 표["줄"]:
                d[n] = d.get(n, 0) + 수[c] * 배
            return d
        누 = 열값(자["누"])
        세 = None if 자["세"] is None else 열값(자["세"])
        합누 = 표["합계"][자["누"]] * 배
        합세 = None if 자["세"] is None else 표["합계"][자["세"]] * 배
        if 합세 is not None and 합누 > 0 and 합세 > 합누 * (1 + 1e-9):
            검.append("%s %s 3개월 합계가 누적 합계보다 크다. 열 뜻이 다른 표로 보고 쓰지 않았다" % (한["기간"], 한["접수"]))
            한["열"] += "(쓰지 않음)"
            continue
        낸[k] = {"세": 세, "누": 누, "합세": 합세, "합누": 합누, "접수": r.get("rcept_no"), "통화": 표["단위"][1], "꼴": 자["꼴"], "이름": 표["이름"]}
    # 통화가 섞였으면 가장 늦은 보고서의 통화만
    if 낸:
        통 = 낸[max(낸, key=lambda k: 낸[k]["접수"] or "")]["통화"]
        for k in [k for k in 낸 if 낸[k]["통화"] != 통]:
            검.append("%d %s %s 표의 통화(%s)가 가장 늦은 보고서(%s)와 달라 쓰지 않았다" % (k[0], k[1], 낸[k]["접수"], 낸[k]["통화"], 통))
            del 낸[k]
    return 낸, 입력, 검


def _빼기(a, b):
    return {n: a[n] - b[n] for n in a if n in b}


def _둥(x):
    return None if x is None else round(x, 6)


def 분기짓기(표들):
    """보고서별 표. 돌려줌: [{"분기", "값", "합계", "접수", "만든법", "합계차", "누적대조차"}], 검산 줄들."""
    낸, 검 = [], []
    적힌 = {}                                                   # 열쇠마다 가장 늦은 보고서의 표에 적힌 이름
    for k in sorted(표들, key=lambda k: 표들[k]["접수"] or ""):
        적힌.update(표들[k].get("이름") or {})
    for y in sorted({k[0] for k in 표들}):
        일, 반, 삼, 연 = (표들.get((y, s)) for s in ("1Q", "H", "3Q", "FY"))

        def 넣기(n, 값, 합, 접수, 법, 대조=None):
            낸.append({"분기": "%dQ%d" % (y, n), "값": {적힌.get(a, a): _둥(b) for a, b in 값.items()}, "합계": _둥(합), "접수": 접수, "만든법": 법,
                      "합계차": _둥(sum(값.values()) - 합), "누적대조차": _둥(대조)})
        if 일:
            넣기(1, 일["누"], 일["합누"], 일["접수"], "1분기보고서 당분기")
        for n, 지금, 앞, 이름 in ((2, 반, 일, "반기보고서"), (3, 삼, 반, "3분기보고서")):
            if not 지금:
                continue
            뺀 = None if not 앞 else 지금["합누"] - 앞["합누"]
            if 지금["세"] is not None:
                넣기(n, 지금["세"], 지금["합세"], 지금["접수"], "%s 3개월" % 이름, None if 뺀 is None else 지금["합세"] - 뺀)
            elif 앞:
                넣기(n, _빼기(지금["누"], 앞["누"]), 뺀, "%s - %s" % (지금["접수"], 앞["접수"]),
                   "%s 누적 - %s 누적" % (이름, "1분기보고서" if n == 2 else "반기보고서"))
            else:
                검.append("%dQ%d %s 표가 누적뿐인데 앞 보고서(%s)의 누적이 없어 3개월 값을 못 만들었다"
                         % (y, n, 지금["접수"], "1분기보고서" if n == 2 else "반기보고서"))
        if 연 and 삼:
            넣기(4, _빼기(연["누"], 삼["누"]), 연["합누"] - 삼["합누"], "%s - %s" % (연["접수"], 삼["접수"]), "사업보고서 연간 - 3분기 누적")
        elif 연:
            검.append("%dQ4 사업보고서(%s)는 있으나 3분기보고서 누적이 없어 4분기 값을 못 만들었다" % (y, 연["접수"]))
    return 낸, 검


# ═════════════════════════════════════ 모자람

def _분기빼기(q, n):
    y, k = int(q[:4]), int(q[-1])
    i = y * 4 + (k - 1) - n
    return "%dQ%d" % (i // 4, i % 4 + 1)


def 필요보고서(끝q, 수):
    """끝 분기에서 거슬러 「수」 개 분기를 만드는 데 드는 보고서 {(해, 종류)}. 4분기는 사업보고서와 3분기보고서 둘이 든다."""
    낸 = set()
    for i in range(수):
        q = _분기빼기(끝q, i)
        y, n = int(q[:4]), int(q[-1])
        낸 |= {(y, "1Q")} if n == 1 else {(y, "H")} if n == 2 else {(y, "3Q")} if n == 3 else {(y, "FY"), (y, "3Q")}
    return 낸


def 이어진(실현, 끝q):
    """끝 분기에서 거슬러 끊기지 않고 이어진 분기 수와 처음 분기."""
    있 = {v["분기"] for v in 실현 if v.get("합계") and v["합계"] > 0}
    n, q = 0, 끝q
    while q in 있:
        n += 1
        q = _분기빼기(q, 1)
    return n, (_분기빼기(끝q, n - 1) if n else None)


_종류글 = {"1Q": "1분기보고서", "H": "반기보고서", "3Q": "3분기보고서", "FY": "사업보고서"}


def 모자람짓기(실현, 끝q, 보고, 입력, 최소, 목표, 가정글="가정.json"):
    """이어진 분기가 최소보다 적으면 무엇이 모자란지 적는다. 돌려줌: (dict 또는 None, 이어진 분기 수, 처음 분기)."""
    수, 처음 = 이어진(실현, 끝q) if 끝q else (0, None)
    if 끝q and 수 >= 최소:
        return None, 수, 처음
    if not 끝q:
        return {"글": "기준 분기를 정하지 못했다. 제출이력에 정기보고서가 없거나 재무기준일 앞의 보고서가 없다", "없는원문": [], "명령": []}, 0, None
    줄 = {(int(x["기간"][:4]), x["기간"][5:]): x for x in 입력}
    필 = 필요보고서(끝q, 최소)
    있는 = [k for k in 필 if (줄.get(k) or {}).get("원문")]
    없는원문 = [{"기간": "%d %s" % k, "접수": 보고[k].get("rcept_no"), "보고서": 보고[k].get("report_nm")} for k in sorted(필) if k in 보고 and not 줄[k]["원문"]]
    이력밖 = ["%d년 %s" % (k[0], _종류글[k[1]]) for k in sorted(필) if k not in 보고]
    표없음 = ["%s(%s)" % (줄[k]["기간"], 줄[k]["접수"]) for k in sorted(필) if k in 줄 and 줄[k]["원문"] and 줄[k].get("표") == "못 찾음"]
    글 = ["기준 분기 %s 까지 이어진 분기 매출이 %d개다(계절추세 최소 %d분기)." % (끝q, 수, 최소),
         "그 %d분기를 만드는 데 드는 정기보고서 원문 %d편 가운데 %d편만 있다." % (최소, len(필), len(있는))]
    if 없는원문:
        글.append("원문이 없는 보고서: %s." % ", ".join("%s %s" % (x["기간"], x["접수"]) for x in 없는원문))
    if 이력밖:
        글.append("제출이력에 없는 보고서: %s(dart_제출이력.json 의 기간을 넓혀 다시 받는다)." % ", ".join(이력밖))
    if 표없음:
        글.append("원문은 있으나 매출 구성 표를 못 찾은 보고서: %s." % ", ".join(표없음))
    명령 = []
    if 없는원문:
        명령.append("python 스크립트/분기매출.py %s --받기" % 가정글)
        명령 += ["python 스크립트/dart_fetch.py --원문 %s %s" % (x["접수"], 받는딱지) for x in 없는원문]
        글.append("받는 법: `%s`(없는 원문을 OpenDART 로 한꺼번에 받는다. 인증키 OPENDART_API_KEY 필요) 또는 보고서마다 `python 스크립트/dart_fetch.py --원문 <접수번호> %s`."
                 % (명령[0], 받는딱지))
    return {"글": " ".join(글), "없는원문": 없는원문, "제출이력밖": 이력밖, "표못찾음": 표없음, "명령": 명령}, 수, 처음


# ═════════════════════════════════════ 실행

def _설정문턱():
    try:
        s = json.load(io.open(os.path.join(여기, "상태공간설정.json"), encoding="utf-8"))["계절추세"]
        return int(s.get("최소분기", 8)), int(s.get("지표최소분기", 12))
    except (OSError, ValueError, KeyError):
        return 8, 12


def _재무기준일(가정):
    글 = ("%s" % ((가정.get("메타") or {}).get("평가기준일") or "")).strip()
    try:
        import 기준일 as _기                                  # noqa: PLC0415
        r = _기.기준일들(가정)
        if not r.get("오류"):
            글 = r["재무기준일"]
    except Exception:                                        # noqa: BLE001
        pass
    return 글 if re.fullmatch(r"\d{4}-\d{2}-\d{2}", 글 or "") else None


def _끝달(k, 결산월):
    """(회계연도, 종류). 돌려줌: 그 기간이 끝나는 달력 (해, 달)."""
    return X.분기달("%dQ%d" % (k[0], {"1Q": 1, "H": 2, "3Q": 3, "FY": 4}[k[1]]), 결산월)[-1]


def 실행(뿌리, 가정=None, 받기=False, 분기수=None, 글귀=None, 가정글="가정.json"):
    raw = os.path.join(뿌리, "_raw")
    제출 = os.path.join(raw, "dart_제출이력.json")
    if not os.path.exists(제출):
        raise FileNotFoundError("dart_제출이력.json 이 없습니다: %s (dart_fetch.py 로 먼저 받는다)" % 제출)
    j = json.load(io.open(제출, encoding="utf-8"))
    목록 = j.get("list") if isinstance(j, dict) else j
    if not isinstance(목록, list):
        raise ValueError("dart_제출이력.json 에 보고서 목록(list)이 없습니다")
    개황 = {}
    try:
        개황 = json.load(io.open(os.path.join(raw, "dart_기업개황.json"), encoding="utf-8"))
    except (OSError, ValueError):
        pass
    결산월 = int(개황.get("acc_mt") or ((가정 or {}).get("기간") or {}).get("결산월") or 12)
    최소, 지표최소 = _설정문턱()
    목표 = int(분기수 or 지표최소)
    글귀 = tuple(표글귀) + tuple(re.escape(re.sub(r"\s+", "", g)) for g in (글귀 or []) if g.strip())
    보고 = X.보고서고르기(목록, 결산월)
    기준일 = _재무기준일(가정) if 가정 else None
    if 기준일:
        끝 = (int(기준일[:4]), int(기준일[5:7]))
        보고 = {k: v for k, v in 보고.items() if _끝달(k, 결산월) <= 끝}
    끝q = None
    if 보고:
        k = max(보고, key=lambda k: _끝달(k, 결산월))
        끝q = "%dQ%d" % (k[0], {"1Q": 1, "H": 2, "3Q": 3, "FY": 4}[k[1]])
    뿌리들 = [raw]
    try:
        import dart_fetch                                    # noqa: PLC0415
        뿌리들.append(dart_fetch.RAW)
    except Exception:                                        # noqa: BLE001
        pass
    받을 = 필요보고서(끝q, 목표) if (받기 and 끝q) else set()
    글캐시 = {}
    접수종류 = {v.get("rcept_no"): k for k, v in 보고.items()}

    def 읽기(접수):
        if 접수 in 글캐시:
            return 글캐시[접수]
        p = X.원문경로(접수, 뿌리들)
        if p is None and 접수종류.get(접수) in 받을:
            try:
                # 공식 창구(OpenDART document.xml)로만 받는다. 그 창구가 막히면 공시뷰어 경로로 넘어가지 않고 실패로 남긴다.
                import dart_fetch                            # noqa: PLC0415
                옛우회 = dart_fetch._뷰어우회

                def _우회안함(접수번호, 딱지):
                    raise RuntimeError("document.xml 이 막혔다. 공시뷰어 경로는 쓰지 않는다. 나중에 다시 받는다")
                dart_fetch._뷰어우회 = _우회안함
                try:
                    X.원문받기(접수, 받는딱지)
                finally:
                    dart_fetch._뷰어우회 = 옛우회
                p = X.원문경로(접수, 뿌리들)
            except SystemExit:
                raise
            except Exception as e:                           # noqa: BLE001
                sys.stderr.write("원문 %s 받기 실패: %s\n" % (접수, e))
        글캐시[접수] = None if p is None else io.open(p, encoding="utf-8", errors="replace").read()
        return 글캐시[접수]

    표들, 입력, 검1 = 보고서읽기(보고, 읽기, 글귀, 경로=lambda 접수: X.원문경로(접수, 뿌리들) if 읽기(접수) is not None else None)
    실현, 검2 = 분기짓기(표들)
    통화 = next((v["통화"] for v in 표들.values()), None)
    모, 수, 처음 = 모자람짓기(실현, 끝q, 보고, 입력, 최소, 목표, 가정글)
    신호 = []
    if 모:
        신호.append({"출처": "분기매출", "종류": "원문 모자람", "대상": "분기 매출", "값": 수, "문턱": 최소, "글": 모["글"], "등급": "참고"})
    결과 = {"형식": 형식, "만든날": datetime.date.today().isoformat(),
          "설정": {"결산월": 결산월, "단위": None if not 통화 else "백만" + 통화, "통화": 통화, "표글귀": list(글귀), "재무기준일": 기준일,
                 "기준분기": 끝q, "최소분기": 최소, "목표분기수": 목표,
                 "_뜻": "최소분기, 목표분기수는 상태공간설정.json 의 계절추세.최소분기, 지표최소분기를 읽은 것이다. 이 도구가 정한 문턱이 아니다"},
          "입력": {"제출이력": 제출, "보고서": 입력},
          "실현매출": 실현, "실현매출_검산": 검1 + 검2, "이어진분기": {"끝": 끝q, "수": 수, "처음": 처음},
          "모자람": 모, "신호": 신호}
    return 결과


def 쓰기(결과, 뿌리, 낼=None):
    p = 낼 or os.path.join(뿌리, "_raw", 산출이름)
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps(결과, ensure_ascii=False, indent=1))
    return p


def 분기매출읽기(가정경로):
    """가정 곁 `_raw/분기매출.json`. 돌려줌: (dict 또는 None, 경로). 계절추세, 상태공간이 부른다."""
    try:
        import 정상화                                         # noqa: PLC0415
        d, p = 정상화.파일찾기(산출이름, 가정경로)
    except Exception:                                        # noqa: BLE001
        p = os.path.join(os.path.dirname(os.path.abspath(가정경로 or ".")), "_raw", 산출이름)
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            d = None
    return (d if isinstance(d, dict) else None), p


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="분기매출: 정기보고서 원문의 매출 주석 표에서 분기 매출을 뽑는다")
    ap.add_argument("가정", nargs="?")
    ap.add_argument("--뿌리", help="회차 폴더(가정 없이 돌릴 때)")
    ap.add_argument("--받기", action="store_true", help="없는 원문을 OpenDART 로 받는다(dart_fetch 원문. 본체에서는 멈춘다)")
    ap.add_argument("--분기수", type=int, help="받기와 모자람 판정의 목표 분기 수(기본: 계절추세 지표최소분기)")
    ap.add_argument("--글귀", help="표 앞 글귀를 더한다(쉼표로 여럿)")
    ap.add_argument("--낼")
    a = ap.parse_args(argv)
    가정 = None
    if a.가정:
        if not os.path.exists(a.가정):
            print("가정 파일이 없습니다: %s" % a.가정)
            return 입력오류
        try:
            가정 = json.load(io.open(a.가정, encoding="utf-8"))
        except (OSError, ValueError) as e:
            print("분기매출 입력 오류: 가정을 못 읽었다(%s)" % e)
            return 입력오류
        뿌리 = os.path.dirname(os.path.abspath(a.가정))
    elif a.뿌리:
        뿌리 = os.path.abspath(a.뿌리)
    else:
        ap.print_help()
        return 입력오류
    try:
        결과 = 실행(뿌리, 가정, a.받기, a.분기수, (a.글귀 or "").split(","), os.path.basename(a.가정) if a.가정 else "가정.json")
    except (FileNotFoundError, ValueError) as e:
        print("분기매출 입력 오류: %s" % e)
        return 입력오류
    p = 쓰기(결과, 뿌리, a.낼)
    실 = 결과["실현매출"]
    이 = 결과["이어진분기"]
    읽은 = [x for x in 결과["입력"]["보고서"] if x["원문"]]
    대 = [abs(v["누적대조차"]) for v in 실 if v.get("누적대조차") is not None]
    print("산출: %s" % p)
    for g in 결과["실현매출_검산"][:12]:
        print("  검산: %s" % g)
    if 결과["모자람"]:
        print("  모자람: %s" % 결과["모자람"]["글"])
    print("분기매출: 보고서 %d편 가운데 원문 %d편, 분기 %d개(%s ~ %s), 기준 분기 %s 까지 이어진 %d개, 단위 %s%s" % (
        len(결과["입력"]["보고서"]), len(읽은), len(실), 실[0]["분기"] if 실 else "-", 실[-1]["분기"] if 실 else "-", 이["끝"] or "-", 이["수"],
        결과["설정"]["단위"] or "-", (", 3개월 값과 누적 차의 대조 %d건(최대 차 %.3f)" % (len(대), max(대))) if 대 else ""))
    return 통과


if __name__ == "__main__":
    sys.exit(main())
