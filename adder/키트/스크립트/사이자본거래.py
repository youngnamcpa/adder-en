# -*- coding: utf-8 -*-
"""사이자본거래 — 재무기준일 F 와 평가기준일 T 사이((F, T])의 자본거래를 공시에서 모아 `_raw/사이자본거래.json`(「사이자본거래/1」)으로 낸다
(2026-10-25 날짜 둘 · K2 · 계약 `연구/평가기준일_날짜둘_20261025/01_계약.md` 0-4).

왜 — 평가기준일이 분석일(T)이고 재무는 최근 공시 분기말(F)이면 주주가치를 F 에서 셈해 T 로 이월한다(엔진 · K1). 그 다리의 둘째 항이
  Σ(F, T] 자본거래 현금(증자 유입 + · 자기주식 취득 − · 배당 지급 − · 전환 · 행사 유입 +)과 주식수 변동이다. F 의 재무상태표에는 그 사이의
  증자 · 자기주식 · 배당이 없다 — 공시를 읽어야 한다. 값은 원문 표에서만 받는다(눈으로 옮기지 않는다 — 키트 `공시표.py` 격자).

국내(OpenDART) — `list.json`(기업 고유번호 · F − 120일 ~ T, 모든 공시 종류)을 한 번 받고(쪽마다 100건), 제목으로 종류를 가른다.
  F 다음 날 ~ T 에 제출된 것   증권발행실적보고서 · 유상증자(주식관련사채) 발행결과 · 자기주식 취득 · 처분 결과보고서 · 신탁계약 해지결과 ·
                               현금 · 현물배당결정 · 전환 · 교환청구권 행사 · 신주인수권 · 주식매수선택권 행사 — 실행이고 값을 읽는다.
                               유상증자 · 자기주식 취득 · 처분 결정 · 주식소각결정 · 무상증자 · 주식분할 · 감자 결정 — 기록(결정은 실행이 아니다)
  F 앞 120일에 제출된 배당결정  결정일 ≤ F 인데 지급이 F 뒤(또는 지급일 미기재)면 **F 재무상태표의 미지급배당금**이다 — 이월 다리에서 빼지 않는다고 표지한다
  원문 — `document.xml`(ZIP) → `_raw/사이자본거래원문/<접수번호>/` · 목록 → `_raw/사이자본거래원문/목록_<고유번호>_<시작>_<끝>.json`. 있으면 다시 받지 않는다
  (두 번째 돌기는 OpenDART 0 콜 · 같은 산출). 일일 한도(status 020)면 그 자리에서 멈추고 `남은받기` 에 적는다(종료 1).
미국(SEC) — 10-Q · 10-K 는 T 뒤에 나오는 일이 많아 8-K(배당 선언 · Item 3.02 미등록 지분 매각)에서 되는 만큼 읽고, 자기주식 매입(10-Q Part II
  Item 2 월별 표) · 주식 보상 행사 · 전환은 「사람이 적는다」 줄로 남긴다. 배당 총액은 8-K 에 없어 주당 × 표지 주식수(참고)다.
  재무기준일 분기 10-Q · 10-K 가 (F, T] 에 제출됐으면 그 배당 선언 문단과 후속사건(Subsequent Events) 주석도 읽는다(같은 배당은 8-K 와 하나로).
  8-K 첨부는 「ex」 뒤 다섯 글자 안에 「99」 가 오는 이름(「ex_99…htm」 포함 · IR묶음.py 와 같다)로 고른다. 사건 꼴 글(배당 · 매입 · 분할 · 발행 · 전환)이 (F, T] 를
  가리키는데 금액을 못 세웠거나 원문을 못 읽었으면 확인 불가로 남긴다(완전 false · 조용히 0 이 되지 않는다).
  배당을 8-K 로 내지 않는 회사(보도자료만): companyfacts 에 정기 배당 이력(분기 주당 선언 · 지급)이 있는데 (F, T] 선언을 공시에서 못 찾으면
  배당 확인 불가로 남긴다(133 빈칸). 직전 분기 주당 · 재무기준일 미지급배당은 추정 안내일 뿐 값을 대신 넣지 않는다(문턱 `정기배당…`).
  자기주식 매입: companyfacts 에 정기 매입 이력(분기 매입 현금, 누계는 차로 분기 값)이 있거나 (F, T] 표지 주식수가 재무기준일 발행주식수보다
  줄었는데 (F, T] 매입을 세우지 못하면 자기주식취득 확인 불가로 남긴다(132 · 135 빈칸, 문턱 `정기매입…` · `표지감소몫`).
  주식 발행도 같다: 정기 발행 이력(행사 · ESPP · 자기주식 재발행 현금) 또는 표지 주식수 증가가 있으면 행사 확인 불가(131 · 134 빈칸,
  문턱 `정기발행…` · `표지증가몫`). 근거가 없으면 0 이되 `찾지않은칸` 에 「찾지 않음」 까닭을 남긴다(공시채움이 근거에 적는다).
  확인 불가가 닿은 칸은 사람이 값과 「사람 확인」 · 「없음 확인」 으로 닫을 때까지 열려 있다(`열린칸`, 공시채움 ⑦ · 자체검사 · 넘긴몫이 같이 쓴다).
  국가를 주지 않으면 가정 메타.국가, --회사 · --ticker 중 하나만 있으면 그쪽, 메타.표시통화 USD 면 US, 그 밖은 KR 이다.

판정 규칙(회사 · 업종 이름 없음)
  ① 결과(실행)만 다리에 든다 — 결정은 `반영: false`(참고). 결과가 없는데 결정 기간이 (F, T] 를 걸치면 **확인 불가**(실행분 미공시)로 이름을 남긴다
  ② 자기주식 결과보고서는 일자별 줄을 (F, T] 로 가른다 — F 이하 줄은 F 재무상태표 · T 뒤 줄은 평가기준일 후 사건
  ③ 처분 목적 · 상대방이 보수 · 보상 · 임직원(주식 보상)이면 현금 유입 0(처분가액은 보상 평가액) — 주식수만 늘린다(사람 확인 표지)
  ④ 배당 — 결정일 ≤ F 면 반영 안 함(F 미지급배당금 또는 F 전 지급). F < 결정일 ≤ T 면 지급일이 T 이하(또는 지급일 미기재 · 배당기준일 T 이하 —
     T 주가는 배당락 뒤이고 T 에 미지급배당금이 부채로 선다)면 반영 · 배당기준일이 T 뒤면 반영 안 함(T 주가가 배당 권리를 품는다). 현물배당은 확인 필요
  ⑤ 소각 — 이미 자기주식인 주식(또는 취득 예정 자기주식)의 소각은 유통주식수를 바꾸지 않는다(기록만 · 13번 135 에 넣지 않는다)
  ⑥ 전환 · 교환 — 현금이 아니라 사채가 주식으로 바뀐다. 주식수는 134 로 · 청구금액은 `부채감소` 로 두고 재무기준일 이자부부채에 그 사채가 들었는지
     사람이 보고 131 에 더한다(도구가 더하지 않는다)
  ⑦ 못 읽은 사건은 **0 으로 메우지 않는다** — `확인상태: 확인 불가 — 까닭` · `반영: null` · `확인불가[]` 에 이름
  ⑧ 같은 사건의 정정 · 자율공시 대조는 하나로 — 늦은 정정을 쓰고, 증권발행실적보고서와 발행결과(자율공시)는 수량 · 날짜가 맞으면 「대조 일치」

13번(02_줄번호 3절) — 131 유입 현금(증자 · 행사 · 자기주식 처분) · 132 자기주식 취득 현금 · 133 배당 지급 현금(양수) · 134 주식수 증가 · 135 주식수 감소.
`줄합계(산출)` 가 그 다섯 칸과 사건 목록(`관측.사이자본거래[]` 꼴)을 낸다 — `공시채움.py` ⑦ 이 가정에 옮긴다.

    python 스크립트/사이자본거래.py --회사 00164779 --재무기준일 2026-06-30 --평가기준일 2026-10-23 [--raw _raw]
    python 스크립트/사이자본거래.py --가정 가정.json --회사 00164779                # 날짜는 기준일.py 로(F 가 없으면 F = T — 사건 0)
    python 스크립트/사이자본거래.py --국가 US --ticker NVDA --재무기준일 … --평가기준일 …   # 8-K 에서 되는 만큼 + 사람이 적는다
    python 스크립트/사이자본거래.py … --오프라인                                     # 받아 둔 목록 · 원문만(네트워크 0)

인증키(OPENDART_API_KEY) · 연락처(SEC_CONTACT_EMAIL)는 환경변수에서만 읽고 찍지 않는다. 종료 코드 — 0 통과 · 1 발견(확인 불가 사건 · 한도 초과) · 2 입력오류.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import html as _html
import io
import json
import os
import re
import sys
import time
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                                # noqa: BLE001
    pass
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류                            # noqa: E402
import 공시표                                                    # noqa: E402
import 기준일 as _기                                              # noqa: E402
import 기준일인자 as _기인                                         # noqa: E402

형식 = "사이자본거래/1"
출력파일 = "사이자본거래.json"
원문폴더 = "사이자본거래원문"
앞창일 = 120               # F 앞 배당결정을 훑는 창 — 결정일 ≤ F · 지급 > F(미지급배당금) 판정
쪽상한 = 20                # list.json 쪽(100건) 상한
도구표지 = "사이자본거래.py"

# 13번 칸(02_줄번호 3절) — 종류 → (현금 칸, 주식수 칸)
유입종류 = ("증자", "행사", "자기주식처분")          # 131 · 134
주식만종류 = ("전환", "교환")                       # 134 만(현금 0 — 부채감소는 사람이 131 에)
칸 = {"유입현금": "131", "취득현금": "132", "배당현금": "133", "주식증가": "134", "주식감소": "135"}

# ── 제목 → (종류, 역할). 차례가 중요하다(위가 먼저). None 종류 = 다리 밖(기록도 안 한다)
제목규칙 = [
    (r"종속회사의주요경영사항|\(종속회사", None, None),
    (r"주주명부폐쇄", None, None),
    (r"증권발행실적보고서", "증자", "결과"),
    (r"(유상증자|주식관련사채).*발행결과", "증자", "결과대조"),
    (r"무상증자결정", "무상증자", "결정"),
    (r"유상증자결정", "증자", "결정"),
    (r"자기주식취득신탁계약.*해지결과|신탁계약해지결과보고서", "자기주식취득", "신탁결과"),
    (r"자기주식취득신탁계약.*체결|신탁계약체결결정", "자기주식취득", "신탁결정"),
    (r"자기주식취득결과보고서", "자기주식취득", "결과"),
    (r"자기주식처분결과보고서", "자기주식처분", "결과"),
    (r"자기주식취득결정", "자기주식취득", "결정"),
    (r"자기주식처분결정", "자기주식처분", "결정"),
    (r"현금ㆍ?현물배당결정|현금ㆍ?현물배당결정|현금배당결정|현물배당결정|^배당결정|분기배당결정|중간배당결정", "배당", "결정"),
    (r"전환청구권행사", "전환", "결과"),
    (r"교환청구권행사", "교환", "결과"),
    (r"신주인수권행사", "행사", "결과"),
    (r"주식매수선택권행사", "행사", "결과"),
    (r"주식소각결정", "소각", "결정"),
    (r"(주식분할|주식병합)결정", "주식분할", "결정"),
    (r"감자결정", "감자", "결정"),
]
보상꼴 = re.compile(r"보수|보상|상여|성과|임직원|직원|이사|우리사주|ESOP|주식매수선택권|스톡옵션|양도제한|RSU|PSU|복지")
매도꼴 = re.compile(r"시간외|장내|장외|블록|대량매매|매도|교환사채|해외|예탁")


class 한도초과(Exception):
    """OpenDART 일일 한도(status 020)."""


# ════════════════════════════════════════ 작은 도구
def _표준(s):
    return re.sub(r"[\s 　]+", "", "%s" % (s or ""))


def 제목정리(제목):
    """「[기재정정]주요사항보고서(자기주식 취득 결정)」 → 「주요사항보고서(자기주식취득결정)」(대괄호 머리 · 빈칸 뗌)."""
    return _표준(re.sub(r"\[[^\]]*\]", "", "%s" % (제목 or "")))


def 정정인가(제목):
    return bool(re.search(r"\[(기재정정|첨부정정|첨부추가|발행조건확정|정정)\]", "%s" % (제목 or "")))


def 종류가르기(제목):
    """공시 제목 → (종류, 역할) | (None, None). 규칙표(`제목규칙`) 차례로."""
    t = 제목정리(제목)
    for 꼴, 종, 역 in 제목규칙:
        if re.search(꼴, t):
            return 종, 역
    return None, None


def 날짜(s):
    """「2026-08-31」 · 「2026.08.08」 · 「2026년 08월 20일」 · 「20260831」 → ISO | None."""
    s = "%s" % (s or "")
    m = re.search(r"((?:19|20)\d\d)\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})", s) or re.fullmatch(r"\s*((?:19|20)\d\d)(\d\d)(\d\d)\s*", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return None


def 수(s):
    """칸 글 → 수(공시표.수 — 쉼표 · 괄호 음수 · 「-」 = 0). 「-」 한 글자는 0 이 아니라 None 으로 읽는다(값 없음 — 0 으로 메우지 않는다)."""
    c = ("%s" % (s or "")).strip()
    if c in ("", "-", "－", "—", "–"):
        return None
    c = re.sub(r"[원주株$₩]|\s", "", c)
    return 공시표.수(c)


def _값꼴(c):
    c = (c or "").strip()
    return c in ("-", "－", "—") or 수(c) is not None or 날짜(c) is not None


def 칸들(문):
    """공시 문서의 표 → 칸 목록 [{"라벨": [...], "라벨글": 붙인 글, "값": [...], "표": 번호, "줄": 줄}] — 「1. 배당구분 | 분기배당」 꼴(열 병합 복사는 한 번).
    값 꼴(수 · 날짜 · 「-」)이 처음 나오는 칸부터가 값, 그 앞이 라벨이다. 값 꼴이 없으면 첫 칸이 라벨 · 나머지가 값."""
    낸 = []
    for 표 in (문 or {}).get("표") or []:
        for i, 줄 in enumerate(표.get("격자") or []):
            d = []
            for c in 줄:
                c = (c or "").strip()
                if c and (not d or d[-1] != c):
                    d.append(c)
            if len(d) < 2:
                continue
            k = next((j for j, c in enumerate(d) if j > 0 and _값꼴(c)), None)
            라, 값 = (d[:1], d[1:]) if k is None else (d[:k], d[k:])
            낸.append({"라벨": 라, "라벨글": _표준(" ".join(라)), "값": 값, "표": 표.get("번호"), "줄": i})
    return 낸


def 값(kv, 라벨꼴, 차례=0, 제외=None):
    """칸 목록에서 라벨이 꼴에 맞는 첫 칸의 값(글) | None."""
    for x in kv:
        if re.search(라벨꼴, x["라벨글"]) and not (제외 and re.search(제외, x["라벨글"])):
            v = x["값"]
            return v[차례] if len(v) > 차례 else None
    return None


def 열(표, 꼴, 제외=None):
    for j, n in enumerate(표.get("열이름") or []):
        t = _표준(n)
        if re.search(꼴, t) and not (제외 and re.search(제외, t)):
            return j
    return None


def 날짜줄들(문, 수량꼴, 총액꼴=None, 단가꼴=None, 대상꼴=None, 일자꼴=r"^일자|일자$|^청구일|청구일자|행사일|처분일|취득일|교환일|^일자"):
    """일자 열이 있는 표의 줄 → [{"일자", "수량", "총액", "단가", "대상", "표", "줄"}] — 「계」 · 날짜가 아닌 줄은 뺀다."""
    낸 = []
    for 표 in (문 or {}).get("표") or []:
        j일 = 열(표, 일자꼴)
        if j일 is None:
            continue
        j수 = 열(표, 수량꼴)
        if j수 is None:
            continue
        j총 = 열(표, 총액꼴) if 총액꼴 else None
        j단 = 열(표, 단가꼴) if 단가꼴 else None
        j대 = 열(표, 대상꼴) if 대상꼴 else None
        for i, 줄 in enumerate((표.get("격자") or [])[표.get("머리줄수") or 0:]):
            d = 날짜(줄[j일] if j일 < len(줄) else "")
            if not d:
                continue
            g = lambda j: (줄[j] if j is not None and j < len(줄) else None)   # noqa: E731
            낸.append({"일자": d, "수량": 수(g(j수)), "총액": 수(g(j총)), "단가": 수(g(j단)), "대상": g(j대), "표": 표.get("번호"), "줄": i})
    return 낸


def 표열값(문, 표꼴, 열꼴, 줄꼴=None, 열제외=None):
    """앞글 · 제목 · 머리에 표꼴이 있는 표에서 열꼴 열의 값(줄꼴이 맞는 줄 · 없으면 머리 아래 첫 줄) → 글 | None."""
    for 표 in (문 or {}).get("표") or []:
        글 = _표준(" ".join(list(표.get("제목경로") or []) + list(표.get("앞글") or []) + list(표.get("열이름") or [])))
        if not re.search(표꼴, 글):
            continue
        j = 열(표, 열꼴, 열제외)
        if j is None:
            continue
        for 줄 in (표.get("격자") or [])[표.get("머리줄수") or 0:]:
            if 줄꼴 and not re.search(줄꼴, _표준(" ".join(줄))):
                continue
            if j < len(줄) and 줄[j].strip() not in ("", "-"):
                return 줄[j]
    return None


def _사이(d, F, T):
    """d ∈ (F, T] — 글 날짜 셋."""
    return bool(d and F < d <= T)


# ════════════════════════════════════════ 판정(순수 — 시험이 직접 부른다)
def 배당판정(결정일, 기준일, 지급일, F, T):
    """→ (반영 True/False/None, 판정 날짜, 표지 글). 모두 ISO 글 · 없으면 None. 규칙 ④."""
    if not 결정일:
        return None, 지급일 or 기준일, "확인 불가 — 이사회결의일(결정일)을 원문에서 못 읽었다"
    if 결정일 <= F:
        if 지급일 and 지급일 <= F:
            return False, 지급일, "재무기준일 전에 지급 — F 현금에 이미 빠져 있다"
        if 지급일:
            return False, 지급일, "결정일 %s ≤ 재무기준일 · 지급 %s 는 F 뒤 — F 재무상태표의 미지급배당금이다(이월 다리에서 빼지 않는다)" % (결정일, 지급일)
        return False, 기준일, ("결정일 %s ≤ 재무기준일 · 지급 예정일 미기재 — 지급이 F 뒤여도 F 재무상태표의 미지급배당금이다(이월 다리에서 빼지 않는다)" % 결정일)
    if 결정일 > T:
        return False, 결정일, "결정이 평가기준일 뒤 — 평가기준일 후 사건"
    if 지급일 and 지급일 <= T:
        return True, 지급일, "(F, T] 결정 · 지급 %s" % 지급일
    if 기준일:
        if 기준일 <= T:
            return True, 기준일, ("(F, T] 결정 · %s · 배당기준일 %s ≤ T — T 주가는 배당락 뒤이고 T 에 미지급배당금이 부채로 선다(뺀다)"
                              % ("지급 %s 는 T 뒤" % 지급일 if 지급일 else "지급 예정일 미기재(배당기준일로 판정)", 기준일))
        return False, 기준일, "배당기준일 %s 이 평가기준일 뒤 — T 주가가 배당 권리를 품는다(빼지 않는다)" % 기준일
    if 지급일:
        return False, 지급일, "지급 %s 이 평가기준일 뒤 · 배당기준일 미기재 — 평가기준일 후 사건" % 지급일
    return None, None, "확인 불가 — 지급 예정일 · 배당기준일을 둘 다 원문에서 못 읽었다"


def 기간가르기(줄들, F, T):
    """일자별 줄 → (안 (F, T], 앞 ≤ F, 뒤 > T)."""
    안 = [x for x in 줄들 if _사이(x["일자"], F, T)]
    앞 = [x for x in 줄들 if x["일자"] <= F]
    뒤 = [x for x in 줄들 if x["일자"] > T]
    return 안, 앞, 뒤


def _합(xs, 키):
    v = [x.get(키) for x in xs]
    return None if (not v or any(a is None for a in v)) else float(sum(v))


def _사건(종류, 역할, 행, **kw):
    s = {"날짜": None, "종류": 종류, "역할": 역할, "현금": None, "주식수": None, "부채감소": None, "반영": None, "확인상태": None,
         "표지": [], "근거": {}, "접수번호": 행.get("rcept_no"), "공시일": 날짜(행.get("rcept_dt")), "제목": (행.get("report_nm") or "").strip(),
         "정정": 정정인가(행.get("report_nm"))}
    s.update(kw)
    return s


# ════════════════════════════════════════ 종류별 읽기(문 = 공시표.읽기 · 행 = list.json 항목)
def 읽기_증자결과(문, 행, F, T):
    kv = 칸들(문)
    주 = 수(값(kv, r"실제발행주식수")) or 수(표열값(문, r"자금조달|실제조달", r"수량", r"총계|^계|합계")) or 수(표열값(문, r"청약및배정|배정현황", r"최종배정.*수량", r"계"))
    금 = 수(값(kv, r"실제발행금액")) or 수(표열값(문, r"자금조달|실제조달", r"발행총액", r"총계|^계|합계")) or 수(표열값(문, r"발행개요", r"발행총액"))
    가 = 수(표열값(문, r"자금조달|실제조달", r"발행가액", r"총계|^계|합계"))
    납 = 날짜(값(kv, r"납입일")) or 날짜(표열값(문, r"납입일정|청약및납입", r"납입기일"))
    근 = {"실제발행주식수": 주, "실제발행금액": 금, "발행가액": 가, "납입일": 납, "발행방법": 값(kv, r"발행방법")}
    s = _사건("증자", "결과" if 행.get("_역할") != "결과대조" else "결과대조", 행, 날짜=납, 근거=근)
    if 주 is None or 금 is None or not 납:
        빠 = [k for k, v in (("주식수", 주), ("발행금액", 금), ("납입일", 납)) if v in (None, "")]
        s["확인상태"] = "확인 불가 — 원문 표에서 %s 을(를) 못 읽었다" % " · ".join(빠)
        return [s]
    s.update(현금=금, 주식수=주)
    if not _사이(납, F, T):
        s.update(반영=False, 확인상태="확인완료(원문 표)")
        s["표지"].append("납입일 %s 이 (F, T] 밖 — %s" % (납, "F 재무상태표에 있다" if 납 <= F else "평가기준일 후 사건"))
        return [s]
    s.update(반영=True, 확인상태="확인완료(원문 표)")
    s["표지"].append("발행 총액(발행비용 차감 전) — 순액은 다음 정기보고서")
    return [s]


def 읽기_자기주식결과(문, 행, F, T, 종류):
    """자기주식 취득 · 처분 결과보고서 — 일자별 줄을 (F, T] 로 가른다."""
    부호 = -1.0 if 종류 == "자기주식취득" else 1.0
    동 = "취득" if 종류 == "자기주식취득" else "처분"
    줄 = 날짜줄들(문, r"%s수량|^수량%s수량" % (동, 동), r"%s가액총액|총액" % 동, r"1주당%s가액|1주당|단가" % 동, r"%s대상|대상|상대방|취득방법|처분방법" % 동)
    if not 줄:
        줄 = 날짜줄들(문, r"수량", r"총액", r"1주당|단가", r"대상|상대방|방법")
    kv = 칸들(문)
    목적 = " ".join(x for x in [값(kv, r"%s목적" % 동), 값(kv, r"%s상대방|%s대상" % (동, 동))] if x) or " ".join(sorted({(x.get("대상") or "") for x in 줄}))
    if not 줄:
        s = _사건(종류, "결과", 행, 확인상태="확인 불가 — 결과보고서에서 일자별 %s 내역 표를 못 읽었다" % 동)
        return [s]
    안, 앞, 뒤 = 기간가르기(줄, F, T)
    낸 = []
    if 안:
        주, 금 = _합(안, "수량"), _합(안, "총액")
        s = _사건(종류, "결과", 행, 날짜=max(x["일자"] for x in 안), 근거={"일자별": [{k: x[k] for k in ("일자", "수량", "단가", "총액", "대상")} for x in 안],
                                                                       "목적 · 상대방": 목적 or None})
        if 주 is None or (금 is None and 종류 == "자기주식취득"):
            s["확인상태"] = "확인 불가 — (F, T] 줄의 %s 을(를) 못 읽었다" % ("수량" if 주 is None else "총액")
        elif 종류 == "자기주식처분" and 보상꼴.search(목적 or "") and not 매도꼴.search(목적 or ""):
            s.update(현금=0.0, 주식수=주, 반영=True, 확인상태="확인완료(원문 표) · 확인 필요 — 보상 지급 처분")
            s["표지"].append("처분 목적 · 상대방이 보수 · 보상(%s) — 현금 유입 없음(처분가액 총액 %s 원은 보상 평가액). 유통주식수만 늘린다"
                           % (목적, "{:,.0f}".format(금) if 금 is not None else "?"))
        elif 금 is None:
            s["확인상태"] = "확인 불가 — (F, T] 처분 줄의 처분가액 총액을 못 읽었다"
        else:
            s.update(현금=부호 * 금, 주식수=부호 * 주, 반영=True, 확인상태="확인완료(원문 표)")
        낸.append(s)
    if 앞:
        s = _사건(종류, "결과", 행, 날짜=max(x["일자"] for x in 앞), 반영=False, 확인상태="확인완료(원문 표)",
                현금=(부호 * _합(앞, "총액")) if _합(앞, "총액") is not None else None, 주식수=(부호 * _합(앞, "수량")) if _합(앞, "수량") is not None else None)
        s["표지"].append("일자 %s ≤ 재무기준일 — F 재무상태표(자기주식)에 있다 · 이월 다리에서 빼지 않는다" % " · ".join(sorted({x["일자"] for x in 앞})))
        낸.append(s)
    if 뒤:
        s = _사건(종류, "결과", 행, 날짜=min(x["일자"] for x in 뒤), 반영=False, 확인상태="확인완료(원문 표)",
                현금=(부호 * _합(뒤, "총액")) if _합(뒤, "총액") is not None else None, 주식수=(부호 * _합(뒤, "수량")) if _합(뒤, "수량") is not None else None)
        s["표지"].append("일자가 평가기준일 뒤 — 평가기준일 후 사건")
        낸.append(s)
    return 낸


def 읽기_자기주식결정(문, 행, F, T, 종류):
    kv = 칸들(문)
    동 = "취득" if 종류 == "자기주식취득" else "처분"
    주 = 수(값(kv, r"%s예정주식.*보통" % 동)) or 수(값(kv, r"%s예정주식" % 동))
    금 = 수(값(kv, r"%s예정금액.*보통" % 동)) or 수(값(kv, r"%s예정금액|계약금액" % 동))
    시 = 날짜(값(kv, r"%s(예상|예정)기간.*시작|계약기간.*시작" % 동))
    끝 = 날짜(값(kv, r"%s(예상|예정)기간.*종료|계약기간.*종료" % 동))
    결 = 날짜(값(kv, r"%s결정일|이사회결의일|결정일" % 동)) or 날짜(행.get("rcept_dt"))
    근 = {"예정주식수": 주, "예정금액": 금, "기간시작": 시, "기간종료": 끝, "결정일": 결, "목적": 값(kv, r"%s목적" % 동),
         "방법": 값(kv, r"%s방법" % 동), "상대방": 값(kv, r"%s상대방" % 동)}
    s = _사건(종류, 행.get("_역할") or "결정", 행, 날짜=결, 반영=False, 확인상태="참고(결정 — 실행 아님)", 근거=근)
    s["표지"].append("결정은 실행이 아니다 — 다리에는 결과보고서의 일자별 실행분만 든다")
    return [s]


def 읽기_배당(문, 행, F, T):
    kv = 칸들(문)
    총 = 수(값(kv, r"배당금총액"))
    주당 = 수(값(kv, r"1주당배당금.*보통")) or 수(값(kv, r"1주당배당금"))
    기 = 날짜(값(kv, r"배당기준일"))
    지 = 날짜(값(kv, r"배당금지급예정일|지급예정일|지급일"))
    결 = 날짜(값(kv, r"이사회결의일|결정일"))
    종 = 값(kv, r"배당종류") or ""
    근 = {"배당구분": 값(kv, r"배당구분"), "배당종류": 종 or None, "1주당배당금(보통)": 주당, "배당금총액": 총, "배당기준일": 기, "지급예정일": 지, "결정일": 결}
    반, 날, 표 = 배당판정(결, 기, 지, F, T)
    s = _사건("배당", "결정", 행, 날짜=날, 근거=근)
    s["표지"].append(표)
    if 반 is None:
        s["확인상태"] = 표
        return [s]
    if "현물" in 종 and "현금" not in 종:
        s.update(확인상태="확인 필요 — 현물배당(현금이 아니다 — 자산 유출을 사람이 적는다)", 반영=None)
        return [s]
    if 총 is None:
        s.update(확인상태="확인 불가 — 배당금총액을 원문 표에서 못 읽었다", 반영=None if 반 else False)
        return [s]
    s.update(현금=-총, 주식수=0.0, 반영=반,
             확인상태="확인완료(원문 표)" + ("" if (지 or not 반) else " · 지급 예정일 미기재(배당기준일로 판정)"))
    return [s]


def 읽기_전환행사(문, 행, F, T, 종류):
    """전환 · 교환청구권 · 신주인수권 · 주식매수선택권 행사 — 일자별 줄(청구일 · 행사일)을 (F, T] 로."""
    if 종류 in ("전환", "교환"):
        줄 = 날짜줄들(문, r"(전환|교환|발행|교부)주식수|주식수", r"청구금액|사채금액|권면", r"(전환|교환)가액|가액")
    else:
        줄 = 날짜줄들(문, r"(행사|발행|교부)주식수|주식수", r"행사금액|납입금액|금액", r"행사가(액|격)|가(액|격)")
    if not 줄:
        return [_사건(종류, "결과", 행, 확인상태="확인 불가 — 일자별 %s 내역 표(청구 · 행사일 · 주식수)를 못 읽었다" % 종류)]
    안, 앞, 뒤 = 기간가르기(줄, F, T)
    낸 = []
    if 안:
        주 = _합(안, "수량")
        금 = _합(안, "총액")
        if 금 is None and all(x.get("단가") is not None and x.get("수량") is not None for x in 안):
            금 = float(sum(x["단가"] * x["수량"] for x in 안))
        s = _사건(종류, "결과", 행, 날짜=max(x["일자"] for x in 안), 근거={"일자별": [{k: x[k] for k in ("일자", "수량", "단가", "총액")} for x in 안]})
        if 주 is None:
            s["확인상태"] = "확인 불가 — (F, T] 줄의 주식수를 못 읽었다"
        elif 종류 in ("전환", "교환"):
            s.update(현금=0.0, 주식수=주, 부채감소=금, 반영=True, 확인상태="확인완료(원문 표) · 확인 필요 — 사채가 주식으로")
            s["표지"].append("현금 유입이 아니다 — 청구금액(%s)은 사채 감소다. 재무기준일 이자부부채에 그 사채가 들었으면 사람이 131 에 더한다"
                           % ("{:,.0f}".format(금) if 금 is not None else "못 읽음"))
        elif 금 is None:
            s["확인상태"] = "확인 불가 — (F, T] 행사 금액(행사가 × 주식수)을 못 읽었다"
        else:
            s.update(현금=금, 주식수=주, 반영=True, 확인상태="확인완료(원문 표)")
            if 종류 == "행사" and re.search(r"자기주식", " ".join(_표준(" ".join(x.get("앞글") or [])) for x in (문 or {}).get("표") or [])):
                s["표지"].append("자기주식 교부 행사일 수 있다 — 유통주식수는 같게 늘고 발행주식수는 그대로")
        낸.append(s)
    for 쪽, 무리 in (("앞", 앞), ("뒤", 뒤)):
        if 무리:
            s = _사건(종류, "결과", 행, 날짜=(max if 쪽 == "앞" else min)(x["일자"] for x in 무리), 반영=False, 확인상태="확인완료(원문 표)",
                    주식수=_합(무리, "수량"))
            s["표지"].append("일자 ≤ 재무기준일 — F 재무상태표에 있다" if 쪽 == "앞" else "일자가 평가기준일 뒤 — 평가기준일 후 사건")
            낸.append(s)
    return 낸


def 읽기_소각(문, 행, F, T):
    kv = 칸들(문)
    주 = 수(값(kv, r"소각할주식의종류와수.*보통")) or 수(값(kv, r"소각할주식"))
    취득연계 = bool(값(kv, r"소각을위한자기주식취득예정기간.*시작|취득예정기간"))
    근 = {"소각주식수": 주, "소각예정일": 날짜(값(kv, r"소각예정일")), "발행주식총수": 수(값(kv, r"발행주식총수.*보통")),
         "결정일": 날짜(값(kv, r"이사회결의일|결정일")), "취득연계": 취득연계}
    s = _사건("소각", "결정", 행, 날짜=근["결정일"] or 날짜(행.get("rcept_dt")), 주식수=0.0, 현금=0.0, 반영=False, 확인상태="확인완료(원문 표)", 근거=근)
    s["표지"].append("자기주식의 소각은 유통주식수를 바꾸지 않는다(발행주식수와 자기주식수가 같이 준다) — 기록만(13번 135 에 넣지 않는다)" +
                   (" · 소각 대상은 같은 결정의 취득 예정 자기주식 — 유통주식수 변동은 그 취득(결과보고서)에서 센다" if 취득연계 else ""))
    return [s]


def 읽기_기타결정(문, 행, F, T, 종류):
    kv = 칸들(문)
    if 종류 == "증자":
        납 = 날짜(값(kv, r"납입일"))
        s = _사건("증자", "결정", 행, 날짜=날짜(값(kv, r"이사회결의일|결정일")) or 날짜(행.get("rcept_dt")), 반영=False, 확인상태="참고(결정 — 실행 아님)",
                근거={"신주의수": 수(값(kv, r"신주의종류와수.*보통")) or 수(값(kv, r"신주의종류와수")), "납입일": 납, "증자방식": 값(kv, r"증자방식")})
        s["표지"].append("유상증자 결정 — 실행은 증권발행실적보고서 · 발행결과에서 센다")
        return [s]
    s = _사건(종류, "결정", 행, 날짜=날짜(값(kv, r"이사회결의일|결정일")) or 날짜(행.get("rcept_dt")), 반영=None,
            확인상태="확인 필요 — %s 은(는) 주식수 기준을 바꾼다(사람이 적는다)" % 종류,
            근거={"신주의수": 수(값(kv, r"신주의종류와수.*보통|신주의수")), "기준일": 날짜(값(kv, r"신주배정기준일|기준일"))})
    return [s]


# ════════════════════════════════════════ 모으기(네트워크 0 — 목록 · 원문 읽기 함수를 받는다)
def 모으기(목록, 원문, F, T, 앞창=앞창일):
    """목록(list.json 항목들) · 원문(접수번호 → 문 | None) · F · T(ISO) → (사건[], 확인불가[], 경보[], 셈{})."""
    시작앞 = (datetime.date.fromisoformat(F) - datetime.timedelta(days=앞창)).isoformat()
    사건, 확인불가, 경보 = [], [], []
    셈 = {"목록": len(목록 or []), "관련": 0, "원문": 0}
    for 행 in sorted(목록 or [], key=lambda x: (x.get("rcept_dt") or "", x.get("rcept_no") or "")):
        종, 역 = 종류가르기(행.get("report_nm"))
        if not 종:
            continue
        접일 = 날짜(행.get("rcept_dt"))
        if not 접일 or 접일 > T:
            continue
        if 접일 <= F and not (종 == "배당" and 접일 >= 시작앞):
            continue                                                  # F 이하 제출 — 배당결정만 미지급 판정용으로 본다
        셈["관련"] += 1
        행 = dict(행, _역할=역)
        문 = 원문(행.get("rcept_no"))
        if 문 is None:
            s = _사건(종, 역, 행, 날짜=접일, 확인상태="확인 불가 — 원문을 받지 못했다(받기 실패 · 오프라인 · 한도)")
            사건.append(s)
            continue
        셈["원문"] += 1
        try:
            if 종 == "증자" and 역 in ("결과", "결과대조"):
                낸 = 읽기_증자결과(문, 행, F, T)
            elif 종 in ("자기주식취득", "자기주식처분") and 역 in ("결과", "신탁결과"):
                낸 = 읽기_자기주식결과(문, 행, F, T, 종)
            elif 종 in ("자기주식취득", "자기주식처분"):
                낸 = 읽기_자기주식결정(문, 행, F, T, 종)
            elif 종 == "배당":
                낸 = 읽기_배당(문, 행, F, T)
            elif 종 in ("전환", "교환", "행사"):
                낸 = 읽기_전환행사(문, 행, F, T, 종)
            elif 종 == "소각":
                낸 = 읽기_소각(문, 행, F, T)
            else:
                낸 = 읽기_기타결정(문, 행, F, T, 종)
        except Exception as e:                                           # noqa: BLE001 — 한 공시를 못 읽어도 나머지는 간다
            낸 = [_사건(종, 역, 행, 날짜=접일, 확인상태="확인 불가 — 원문 읽기 오류 %s: %s" % (type(e).__name__, str(e)[:120]))]
        if 종 == "배당" and 접일 <= F:                                  # F 앞 결정 가운데 F 전에 지급까지 끝난 것은 다리와 무관 — 싣지 않는다
            낸 = [s for s in 낸 if "재무기준일 전에 지급" not in " ".join(s["표지"])]
        사건 += 낸
    사건 = _정정묶기(사건)
    사건 = _대조묶기(사건, 경보)
    _결정잇기(사건, F, T, 확인불가)
    for s in 사건:
        if (s.get("확인상태") or "").startswith("확인 불가") or ((s.get("확인상태") or "").startswith("확인 필요") and s.get("반영") is None):
            확인불가.append({"접수번호": s.get("접수번호"), "제목": s.get("제목"), "종류": s.get("종류"), "까닭": s.get("확인상태")})
    사건.sort(key=lambda s: (s.get("날짜") or "9999", s.get("접수번호") or "", s.get("종류")))
    return 사건, 확인불가, 경보, 셈


def _열쇠(s):
    k = s.get("근거") or {}
    return (s["종류"], s["역할"], k.get("납입일") or k.get("배당기준일") or k.get("기간시작") or k.get("소각주식수") or s.get("날짜"),
            (s.get("표지") or [""])[0][:12] if s["역할"] == "결과" else "")


def _정정묶기(사건):
    """같은 사건(종류 · 역할 · 핵심 날짜)의 원본과 정정 — 늦은 접수번호 하나만 남기고 앞 것은 `정정이력` 에."""
    무리 = {}
    for s in 사건:
        무리.setdefault(_열쇠(s), []).append(s)
    낸 = []
    for k, xs in 무리.items():
        if len(xs) == 1 or not any(x.get("정정") for x in xs):
            낸 += xs
            continue
        xs = sorted(xs, key=lambda x: x.get("접수번호") or "")
        끝 = dict(xs[-1])
        끝["정정이력"] = [x.get("접수번호") for x in xs[:-1]]
        낸.append(끝)
    return 낸


def _대조묶기(사건, 경보):
    """증권발행실적보고서(결과) ↔ 발행결과 자율공시(결과대조) — 납입일 · 주식수가 맞으면 하나로(대조 일치), 다르면 둘 다 두고 경보."""
    주 = [s for s in 사건 if s["종류"] == "증자" and s["역할"] == "결과"]
    대 = [s for s in 사건 if s["종류"] == "증자" and s["역할"] == "결과대조"]
    뺄 = set()
    for d in 대:
        짝 = next((p for p in 주 if p.get("날짜") == d.get("날짜") and p.get("주식수") == d.get("주식수")), None)
        if 짝:
            짝.setdefault("대조", []).append({"접수번호": d.get("접수번호"), "제목": d.get("제목"), "일치": 짝.get("현금") == d.get("현금"),
                                           "현금": d.get("현금")})
            if 짝.get("현금") != d.get("현금"):
                경보.append("증자 %s — 실적보고서 금액 %s ≠ 자율공시 %s(실적보고서 값을 쓴다)" % (짝.get("날짜"), 짝.get("현금"), d.get("현금")))
            뺄.add(id(d))
        elif 주:
            경보.append("증자 발행결과(자율공시 %s)에 짝이 되는 증권발행실적보고서가 없다 — 둘 다 남긴다" % d.get("접수번호"))
        else:
            d["역할"] = "결과"                                         # 실적보고서가 없으면 자율공시가 결과다
    return [s for s in 사건 if id(s) not in 뺄]


def _결정잇기(사건, F, T, 확인불가):
    """자기주식 · 증자 결정이 (F, T] 를 걸치는데 그 기간의 결과가 없으면 확인 불가(실행분 미공시)."""
    for s in 사건:
        if s["역할"] not in ("결정", "신탁결정") or s["종류"] not in ("자기주식취득", "자기주식처분", "증자"):
            continue
        k = s.get("근거") or {}
        if s["종류"] == "증자":
            납 = k.get("납입일")
            결과 = [x for x in 사건 if x["종류"] == "증자" and x["역할"] == "결과" and (not 납 or x.get("날짜") == 납)]
            if 결과:
                s["연결"] = [x.get("접수번호") for x in 결과]
            elif 납 and 납 <= T and 납 > F:
                s["표지"].append("납입일 %s 이 (F, T] 인데 증권발행실적보고서 · 발행결과가 목록에 없다" % 납)
                확인불가.append({"접수번호": s.get("접수번호"), "제목": s.get("제목"), "종류": "증자",
                             "까닭": "확인 불가 — 유상증자 납입(%s)의 결과 공시가 평가기준일까지 없다(사람이 원문으로)" % 납})
            continue
        시, 끝 = k.get("기간시작"), k.get("기간종료")
        if not 시:
            continue
        결과 = [x for x in 사건 if x["종류"] == s["종류"] and x["역할"] in ("결과", "신탁결과") and x.get("날짜") and 시 <= x["날짜"] <= (끝 or "9999")]
        if 결과:
            s["연결"] = sorted({x.get("접수번호") for x in 결과})
            continue
        if 시 <= T and (끝 or 시) > F:
            진행 = bool(끝 and 끝 > T)
            까 = ("확인 불가 — %s 결정(기간 %s ~ %s · 예정 %s주 · %s원)의 (F, T] 실행분이 공시되지 않았다%s" % (
                s["종류"], 시, 끝 or "?", _글수(k.get("예정주식수")), _글수(k.get("예정금액")),
                " — 기간이 평가기준일 뒤에 끝나 결과보고서가 T 뒤에 나온다(사람이 거래소 공시 · 다음 정기보고서로 적는다)" if 진행 else " — 결과보고서가 목록에 없다"))
            s["표지"].append(까)
            확인불가.append({"접수번호": s.get("접수번호"), "제목": s.get("제목"), "종류": s["종류"], "까닭": 까})


def _글수(v):
    return "{:,.0f}".format(v) if isinstance(v, (int, float)) else "?"


# ════════════════════════════════════════ 13번 줄 합계(02_줄번호 3절) — 공시채움 ⑦ 이 부른다
def 줄합계(산출):
    """「사이자본거래/1」 → {"칸": {"131": 원, …, "135": 주}, "건": {칸: 접수번호[]}, "빈칸까닭": {칸: 글}, "관측": [...], "사람확인": [...]}.
    반영 = true 인 사건만 더한다. 칸에 든 사건이 하나도 없는데 그 칸의 확인 불가 사건이 있으면 그 칸은 값 대신 까닭(0 으로 메우지 않는다)."""
    합 = {k: 0.0 for k in 칸.values()}
    건 = {k: [] for k in 칸.values()}
    관측, 사람 = [], []
    for s in (산출 or {}).get("사건") or []:
        if s.get("반영") is not True:
            continue
        종, 현, 주 = s.get("종류"), s.get("현금"), s.get("주식수")
        if 종 in 유입종류:
            if 현:
                합[칸["유입현금"]] += abs(현)
                건[칸["유입현금"]].append(s.get("접수번호"))
            if 주:
                합[칸["주식증가"]] += abs(주)
                건[칸["주식증가"]].append(s.get("접수번호"))
        elif 종 in 주식만종류:
            if 주:
                합[칸["주식증가"]] += abs(주)
                건[칸["주식증가"]].append(s.get("접수번호"))
            if s.get("부채감소"):
                사람.append("%s %s — 사채 %s 원이 주식으로(재무기준일 이자부부채에 들었으면 131 에 더한다)" % (s.get("날짜"), 종, _글수(s.get("부채감소"))))
        elif 종 == "자기주식취득":
            if 현:
                합[칸["취득현금"]] += abs(현)
                건[칸["취득현금"]].append(s.get("접수번호"))
            if 주:
                합[칸["주식감소"]] += abs(주)
                건[칸["주식감소"]].append(s.get("접수번호"))
        elif 종 == "배당":
            if 현:
                합[칸["배당현금"]] += abs(현)
                건[칸["배당현금"]].append(s.get("접수번호"))
        else:
            continue
        관측.append({"날짜": s.get("날짜"), "종류": "전환" if 종 == "교환" else 종,      # 02_줄번호 3절 종류표(교환 = 전환 줄 · 131/134)
                   "현금": abs(현) if 현 else 0.0, "주식수": abs(주) if 주 else 0.0,
                   "출처": "DART %s" % s.get("접수번호") if (산출 or {}).get("국가") != "US" else "SEC %s" % s.get("접수번호"),
                   "설명": "%s" % (s.get("제목") or 종),                   # 2026-10-26 — 독자층(사이 표의 내용 칸) · 확인 상태는 따로
                   "확인상태": s.get("확인상태") or ""})
    빈 = {}
    칸종류 = {"131": 유입종류, "132": ("자기주식취득",), "133": ("배당",), "134": 유입종류 + 주식만종류, "135": ("자기주식취득",)}
    for x in (산출 or {}).get("확인불가") or []:
        for k, 종들 in 칸종류.items():
            if x.get("종류") in 종들 or x.get("종류") is None:          # 종류 None = 원천(목록 · 원문)을 못 읽었다: 어느 칸도 0 으로 메우지 않는다
                빈.setdefault(k, []).append("%s %s" % (x.get("접수번호") or "", x.get("까닭") or ""))
    return {"칸": {k: (v if (건[k] or k not in 빈) else None) for k, v in 합.items()}, "건": 건,
            "빈칸까닭": {k: " / ".join(v) for k, v in 빈.items()}, "관측": 관측, "사람확인": 사람}


# ════════════════════════════════════════ 열린 확인 불가. 공시채움 ⑦ · 자체검사 · 넘긴몫이 같은 판정을 쓴다
칸이름 = {"131": "유입 현금", "132": "자기주식 취득 현금", "133": "배당 지급 현금", "134": "주식수 증가", "135": "주식수 감소"}


def 사람닫음(가정, 번호, 열):
    """13번 번호의 기준일 열에 수가 있고 원천근거 셋째 칸(확인상태)이 문턱 `사람닫음꼴`(「사람 확인」 · 「없음 확인」)로 시작하면 사람이 닫은 칸이다.
    시작만 본다: 도구가 적는 확인 불가 글(「확인 불가: … 닫는 길: … 「사람 확인: 출처」 …」)은 안내 속에 그 낱말을 품는다.
    표지 뒤 출처가 비었거나 공백 · 구두점뿐이면 닫지 않는다(us4: 「Human confirmed:」 만 적어도 닫혔다)."""
    원 = ((가정 or {}).get("원천") or {}).get(번호)
    v = 원.get(열) if isinstance(원, dict) else None
    근 = ((가정 or {}).get("원천근거") or {}).get(번호)
    확 = 근[2] if isinstance(근, list) and len(근) > 2 else None
    if not (isinstance(v, (int, float)) and not isinstance(v, bool) and isinstance(확, str)):
        return False
    m = re.match(r"\s*(?:%s)" % 문턱["사람닫음꼴"], 확)
    return bool(m and 출처있음(확[m.end():]))


def 출처있음(글):
    """닫는 표지 뒤 출처 글에 글자 · 숫자가 하나라도 있는가(공백 · 구두점 · 기호만이면 아니다)."""
    return bool(re.search(r"[^\W_]", "%s" % (글 or "")))


def 닫는길(번호, 열):
    """열린 칸을 닫는 길 하나(안내 글)."""
    return ("13번 %s 기준일 열(%s)에 회사 발표 · 다음 10-Q 의 값을 적고(사건이 없으면 0) 원천근거.%s 셋째 칸을 「사람 확인: 출처」"
            "(사건이 없으면 「없음 확인: 출처」)로 적는다. 출처가 비면 닫히지 않는다" % (번호, 열, 번호))


def 열린칸(가정, 산출):
    """확인 불가 사건이 닿은 13번 131~135 가운데 사람이 닫지 않은 칸을 [{"번호", "이름", "열", "값", "까닭", "닫는길"}] 으로 낸다. 네트워크 0.
    이월 판(F ≠ T)이고 산출 날짜가 가정과 같을 때만 센다. 값이 있어도(일부 사건만 더한 값 · 도구가 적은 0) 사람이 닫지 않았으면 열려 있다."""
    if not isinstance(산출, dict) or 산출.get("형식") != 형식:
        return []
    try:
        F, T = _기.재무기준일(가정).isoformat(), _기.평가기준일(가정).isoformat()
        from 기간축 import 기간축                                    # noqa: PLC0415
        축 = 기간축(가정)
        열 = 축.ID[축.기준일]
    except Exception:                                                # noqa: BLE001
        return []
    if F == T or 산출.get("재무기준일") != F or 산출.get("평가기준일") != T:
        return []
    낸 = []
    for 번호, 까닭 in sorted(줄합계(산출)["빈칸까닭"].items()):
        if 사람닫음(가정, 번호, 열):
            continue
        원 = ((가정.get("원천") or {}).get(번호))
        낸.append({"번호": 번호, "이름": 칸이름.get(번호, 번호), "열": 열, "값": 원.get(열) if isinstance(원, dict) else None,
                   "까닭": 까닭.strip(), "닫는길": 닫는길(번호, 열)})
    return 낸


# ════════════════════════════════════════ 국내 받기(OpenDART — dart_fetch._get 의 안전 속도 · 재시도)
def _DF():
    import dart_fetch                                                    # noqa: PLC0415
    return dart_fetch


def 목록받기(고유, 시작, 끝, raw, 오프라인=False, 기록=None):
    """list.json(모든 종류 · 쪽마다 100건) → 항목[]. 캐시 `<raw>/사이자본거래원문/목록_<고유>_<시작>_<끝>.json` 이 있으면 그대로."""
    p = os.path.join(raw, 원문폴더, "목록_%s_%s_%s.json" % (고유, 시작.replace("-", ""), 끝.replace("-", "")))
    if os.path.exists(p):
        return json.load(io.open(p, encoding="utf-8")).get("list") or []
    if 오프라인:
        raise FileNotFoundError("목록 캐시가 없다(오프라인) — %s" % os.path.basename(p))
    DF = _DF()
    if not DF.KEY:
        raise RuntimeError("OPENDART_API_KEY 가 환경변수에 없다(값은 화면에 적지 않는다)")
    낸, 쪽수 = [], 1
    for 쪽 in range(1, 쪽상한 + 1):
        j = DF._get("list.json", corp_code=고유, bgn_de=시작.replace("-", ""), end_de=끝.replace("-", ""), page_no=쪽, page_count=100).json()
        if 기록 is not None:
            기록["호출"] = 기록.get("호출", 0) + 1
        st = j.get("status")
        if st == "020":
            raise 한도초과("list.json %s 쪽 %d" % (고유, 쪽))
        if st == "013":
            break
        if st not in (None, "000"):
            raise RuntimeError("OpenDART list.json status %s %s" % (st, j.get("message")))
        낸 += j.get("list") or []
        쪽수 = int(j.get("total_page") or 1)
        if 쪽 >= 쪽수:
            break
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump({"고유번호": 고유, "시작": 시작, "끝": 끝, "조회일": datetime.date.today().isoformat(), "쪽수": 쪽수, "list": 낸}, f, ensure_ascii=False, indent=1)
    return 낸


def 원문받기(접수, raw, 오프라인=False, 기록=None):
    """document.xml(ZIP) → `<raw>/사이자본거래원문/<접수>/` 의 본문 XML 경로 | None. 있으면 다시 받지 않는다."""
    d = os.path.join(raw, 원문폴더, 접수)
    있 = sorted(glob.glob(os.path.join(d, "*.xml")))
    if 있:
        본 = [p for p in 있 if os.path.basename(p).startswith(접수)]
        return (본 or 있)[0]
    if 오프라인:
        return None
    DF = _DF()
    r = DF._get("document.xml", rcept_no=접수)
    if 기록 is not None:
        기록["호출"] = 기록.get("호출", 0) + 1
    if r.content[:2] != b"PK":
        try:
            if (json.loads(r.content.decode("utf-8", "ignore")) or {}).get("status") == "020":
                raise 한도초과("document.xml %s" % 접수)
        except ValueError:
            pass
        return None
    os.makedirs(d, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        for n in z.namelist():
            with open(os.path.join(d, os.path.basename(n)), "wb") as f:
                f.write(z.read(n))
    있 = sorted(glob.glob(os.path.join(d, "*.xml")))
    본 = [p for p in 있 if os.path.basename(p).startswith(접수)]
    return (본 or 있 or [None])[0]


def 국내(고유, F, T, raw, 오프라인=False):
    """→ 산출 dict(「사이자본거래/1」 · 국내). 한도 초과면 그 자리에서 멈추고 `한도초과` · `남은받기` 를 적는다."""
    기록 = {"호출": 0}
    시작 = (datetime.date.fromisoformat(F) - datetime.timedelta(days=앞창일)).isoformat()
    낸 = _머리("KR", {"고유번호": 고유}, F, T)
    낸["창"] = {"목록시작": 시작, "사이시작": (datetime.date.fromisoformat(F) + datetime.timedelta(days=1)).isoformat(), "끝": T,
               "까닭": "F 앞 %d일은 배당결정의 미지급 판정용(결정일 ≤ F) — 그 밖 종류는 F 다음 날부터" % 앞창일}
    try:
        목 = 목록받기(고유, 시작, T, raw, 오프라인, 기록)
    except 한도초과 as e:
        낸.update(한도초과=str(e), 남은받기=["목록 %s ~ %s" % (시작, T)])
        return 낸
    except (FileNotFoundError, RuntimeError) as e:
        낸["경보"].append("목록을 받지 못했다 — %s" % e)
        낸["확인불가"].append({"접수번호": None, "제목": "공시 목록", "종류": None, "까닭": "확인 불가 — %s" % e})
        return 낸
    남은 = []
    문들 = {}

    def 원문(접수):
        if 접수 in 문들:
            return 문들[접수]
        if 남은:
            남은.append(접수)
            return None
        try:
            p = 원문받기(접수, raw, 오프라인, 기록)
        except 한도초과 as e:
            낸["한도초과"] = str(e)
            남은.append(접수)
            return None
        문들[접수] = 공시표.읽기(p) if p else None
        return 문들[접수]
    사건, 확인불가, 경보, 셈 = 모으기(목, 원문, F, T)
    if 남은:
        낸["남은받기"] = ["원문 %s" % x for x in 남은]
    셈["호출"] = 기록["호출"]
    낸.update(사건=사건, 확인불가=확인불가, 셈=셈)
    낸["경보"] += 경보
    return 낸


# ════════════════════════════════════════ 미국(SEC) — 8-K 에서 되는 만큼
_월 = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"], 1)}


def 영문날짜(s):
    m = re.search(r"([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})", s or "")
    if not m:
        return None
    mo = next((v for k, v in _월.items() if k.startswith(m.group(1).lower()[:3])), None)
    try:
        return datetime.date(int(m.group(3)), mo, int(m.group(2))).isoformat() if mo else None
    except ValueError:
        return None


def 미국배당읽기(글, 공시일):
    """8-K · EX-99 글 → [{"주당", "지급일", "기준일", "결정일", "문장"}] — 「declared a … dividend of $X per share … payable on D to … of record (on|as of) D」."""
    글 = re.sub(r"\s+", " ", 글 or "")
    낸 = []
    for m in re.finditer(r"([^.]{0,200}?declared[^.]{0,120}?dividends?\s+(?:[^.$]{0,60}?\s)?of\s+\$\s?([0-9]+(?:\.[0-9]+)?)\s+per\s+(?:common\s+|ordinary\s+)?share[^.]{0,300})", 글, re.I):
        문장 = m.group(1)
        # 1.1.10 — 지급일 · 기준일이 다음 문장에 오는 꼴(「… per share of the Company’s common stock. The dividend is payable on …」 ·
        #   「… This dividend will be paid to stockholders of record as of the close of business on D, with a payment date of D」)도 읽는다.
        #   다음 선언(declared) 앞까지 400자만 본다. us4 Costco: 「The dividend was declared on D, and is payable D, to … of record …」 는
        #   같은 배당의 날짜 문장이다(「declared on <날짜>」 는 새 선언이 아니다). 거기서 자르면 지급일 · 기준일을 놓친다
        뒤 = 글[m.end(1):m.end(1) + 400]
        _날 = r"([A-Za-z]{3,9}\.?\s+\d{1,2},?\s+\d{4})"
        k = re.search(r"declared(?!\s+(?:on|as\s+of)\s+" + _날 + r")", 뒤, re.I)
        볼 = 문장 + (뒤[:k.start()] if k else 뒤)
        # 「to be paid in cash on D」(10-Q 주석 꼴)도 지급일이다
        지 = (re.search(r"payable\s+(?:in\s+cash\s+)?(?:on\s+)?" + _날, 볼, re.I) or re.search(r"payment\s+date\s+(?:of|is|will\s+be)\s+" + _날, 볼, re.I)
             or re.search(r"(?:will\s+be\s+)?paid\s+(?:in\s+cash\s+)?on\s+" + _날, 볼, re.I))
        기 = re.search(r"of\s+record\s+(?:(?:at|as\s+of)\s+the\s+close\s+of\s+business\s+)?(?:on|as\s+of)?\s*" + _날, 볼, re.I)
        문장 = 볼.strip()
        # 결정일 — 「On <날짜>, … declared」. 회사 이름의 「Inc.」 · 「Corp.」 마침표가 문장을 끊으므로 선언 앞 300자를 따로 본다
        #   금액 앞까지 본다(「Dividends Declared On D, … declared」 처럼 제목의 Declared 가 먼저 오면 날짜를 놓친다)
        앞 = 글[max(0, m.start(1) - 300):m.start(2)]
        결 = None
        for 결 in re.finditer(r"\b[Oo]n\s+([A-Za-z]{3,9}\.?\s+\d{1,2},?\s+\d{4})", 앞):
            pass
        결일 = 영문날짜(결.group(1)) if 결 else None
        선 = re.search(r"declared\s+(?:on|as\s+of)\s+" + _날, 볼, re.I)          # us4 Costco 「The dividend was declared on D」: 선언일을 적은 문장이 먼저다
        if 선:
            결일 = 영문날짜(선.group(1)) or 결일
        달만 = None
        if not 결일:
            for 달만 in re.finditer(r"\b[Ii]n\s+([A-Za-z]{3,9})\s+(\d{4})\b", 앞):
                pass
            if 달만:
                결일 = 영문날짜("%s 1, %s" % (달만.group(1), 달만.group(2)))      # 「In October 2026, we declared」: 그 달 1일로 본다(표지)
        낸.append({"주당": float(m.group(2)), "지급일": 영문날짜(지.group(1)) if 지 else None, "기준일": 영문날짜(기.group(1)) if 기 else None,
                  "결정일": 결일 or 공시일, "결정일달만": bool(결일 and 달만), "문장": 문장[:300]})
    return 낸


# 미국 판단값: `사이자본거래문턱.json`(최상위 키 하나에 {값, 뜻, 근거}). 파일이 없거나 키의 꼴이 틀리면 그 키만 아래 기본값으로 돌아간다
문턱파일 = os.path.join(여기, "사이자본거래문턱.json")
_기본문턱 = {
    # 사건 꼴 글: 금액을 세우지 못한 채 지나가면 조용히 0 이 된다. 문장에 이 꼴이 있고 (F, T] 를 가리키면 이름을 남긴다
    "사건꼴": [["배당", r"dividend|distribution\s+of\s+\$"],
              ["자기주식취득", r"repurchas|buy\s?back|tender\s+offer"],
              ["주식분할", r"stock\s+split|share\s+split|reverse\s+split|split[\s\-]+adjusted|\b(?:a|one[\s\-]time|special)\s+stock\s+dividend|stock\s+dividend\s+of\s+(?:one|\d)"],
              ["증자", r"public\s+offering|private\s+placement|issued\s+and\s+sold|issuance\s+of\s+(?:\S+\s+){0,4}(?:common\s+)?(?:shares|stock)|sold\s+(?:\S+\s+){0,3}shares"],
              ["전환", r"convert(?:ed|sion)\s+(?:\S+\s+){0,6}(?:into|to)\s+(?:\S+\s+){0,3}(?:shares|common)"]],
    "매입한도꼴": r"remaining\s+authori|remain(?:ed|s)?\s+available|may\s+yet\s+be\s+purchased|yet\s+to\s+be\s+purchased",
    "빚꼴": r"\b(?:notes?|debentures?|bonds?|debt|term\s+loan|commercial\s+paper)\b",
    "지분꼴": r"\bcommon\s+stock\b|\bordinary\s+shares\b|\bshares\s+of\b|\bshare\s+repurchase|\bstock\s+repurchase|\bequity\s+offering",
    "뒤꼴": r"subsequent\s+to\s+(?:the\s+)?(?:end\s+of\s+)?(?:the\s+)?(?:quarter|period|fiscal|year|balance\s+sheet)|after\s+(?:the\s+)?(?:quarter|period)[\s\-]+end",
    "예측진술꼴": r"forward[\s\-]looking",
    "문장최소글자": 20,
    "문장최대글자": 450,
    "후속사건최대글자": 3000,
    "결산주차여유일": 7,
    "표지주식수최대경과일": 400,
    "같은배당날짜": ["지급일", "기준일", "결정일"],
    "첨부꼴": r"ex[\w\-]{0,5}99",
    "정기배당태그": ["CommonStockDividendsPerShareDeclared", "CommonStockDividendsPerShareCashPaid"],
    "미지급배당태그": ["DividendsPayableCurrent", "DividendsPayableCurrentAndNoncurrent"],
    "분기기간일": [75, 105],
    "정기배당이력일": 400,
    "정기배당최소분기": 3,
    "정기배당기대최소일": 0,
    "정기매입태그": ["PaymentsForRepurchaseOfCommonStock"],
    "정기매입이력일": 400,
    "정기매입최소분기": 3,
    "정기매입기대최소일": 0,
    "표지감소몫": 0.002,
    "정기발행태그": ["ProceedsFromStockOptionsExercised", "ProceedsFromStockPlans", "ProceedsFromIssuanceOrSaleOfEquity",
                 "ProceedsFromSaleOfTreasuryStock", "ProceedsFromIssuanceOfCommonStock"],
    "정기발행이력일": 400,
    "정기발행최소분기": 3,
    "정기발행기대최소일": 0,
    "표지증가몫": 0.002,
    "사람닫음꼴": r"사람 확인|없음 확인|(?i:human confirmed|confirmed none)",
    "자본부채8K항목": [["1.01", "중요 계약 체결(인수 · 대출 · 사채 계약)", ""], ["1.02", "중요 계약 종료", ""],
                   ["2.01", "인수 · 처분 완료", ""], ["2.03", "직접 금융 채무 · 부외 약정 발생", ""], ["2.04", "채무 가속 · 증가 사건", ""],
                   ["3.03", "주주 권리 중요 변경", ""], ["5.03", "정관 · 내규 변경(수권주식 · 주식분할 · 결산월)", ""],
                   ["8.01", "기타 사건(자본 · 부채 글)", "글꼴"]],
    "자본부채글꼴": r"\b(?:notes?\s+due|senior\s+notes|debentures?|term\s+loan|credit\s+(?:agreement|facility)|commercial\s+paper|indenture|"
                r"acquisition|merger|business\s+combination|accelerated\s+share\s+repurchase|tender\s+offer)\b",
    "공모양식꼴": r"^424B\d",
    "등록양식꼴": r"^(?:S-1|S-3|S-3ASR|S-4|F-1|F-3|F-4)(?:/A)?$",
    "공모지분꼴": r"\bshares\s+of\s+(?:our\s+|its\s+)?(?:class\s+[a-z]\s+)?(?:common|ordinary)\s+(?:stock|shares)|\bordinary\s+shares\b|"
                r"\bdepositary\s+shares\b|\bconvertible\b|\bexchangeable\b|\bwarrants?\s+to\s+purchase",
    "공모머리글자": 8000,
    "공모받기최대": 10,
    "공모받기바이트": 600000,
}


def _문턱맞나(키, v):
    d = _기본문턱[키]
    try:
        if isinstance(d, str):
            return isinstance(v, str) and bool(v) and re.compile(v) is not None
        if isinstance(d, float):
            return isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v < 1
        if isinstance(d, int):
            return isinstance(v, int) and not isinstance(v, bool) and v >= 0
        if 키 == "사건꼴":
            return bool(v) and all(isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) and y for y in x) and re.compile(x[1]) for x in v)
        if 키 == "자본부채8K항목":
            return bool(v) and all(isinstance(x, list) and len(x) == 3 and all(isinstance(y, str) for y in x)
                                   and re.fullmatch(r"\d\.\d\d", x[0]) and x[2] in ("", "글꼴") for x in v)
        if 키 == "같은배당날짜":
            return bool(v) and all(x in ("지급일", "기준일", "결정일") for x in v)
        if 키 in ("정기배당태그", "미지급배당태그", "정기매입태그", "정기발행태그"):
            return isinstance(v, list) and bool(v) and all(isinstance(x, str) and x for x in v)
        if 키 == "분기기간일":
            return (isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in v)
                    and v[0] <= v[1])
    except (re.error, TypeError):
        return False
    return False


def 문턱읽기(p=None):
    """`사이자본거래문턱.json` 을 {키: 값} 으로 읽는다. 파일이 없거나 깨졌거나 키의 꼴이 틀리면 그 키는 기본값(`_기본문턱`)이다(조용히 비지 않는다)."""
    낸 = {k: (list(v) if isinstance(v, list) else v) for k, v in _기본문턱.items()}
    try:
        with io.open(p or 문턱파일, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return 낸
    if not isinstance(d, dict):
        return 낸
    for k in _기본문턱:
        x = d.get(k)
        v = x.get("값") if isinstance(x, dict) else None
        if v is not None and _문턱맞나(k, v):
            낸[k] = v
    return 낸


문턱 = 문턱읽기()
_사건꼴 = [tuple(x) for x in 문턱["사건꼴"]]
# 매입 권한의 남은 한도 · 과거 분기 서술은 사건이 아니다(같은 문장에 이 꼴이면 매입 꼴로 세지 않는다)
_매입한도꼴 = 문턱["매입한도꼴"]
_빚꼴 = 문턱["빚꼴"]
_지분꼴 = 문턱["지분꼴"]
_뒤꼴 = 문턱["뒤꼴"]


def _달구간(s):
    """「October 2026」 · 「October 13, 2026」 을 [(시작, 끝)] (ISO) 로 바꾼다. 날이 있으면 시작 = 끝."""
    낸 = []
    for m in re.finditer(r"\b([A-Za-z]{3,9})\.?\s+(?:(\d{1,2}),?\s+)?(\d{4})\b", s or ""):
        mo = next((v for k, v in _월.items() if len(m.group(1)) >= 3 and k.startswith(m.group(1).lower()[:3]) and k.startswith(m.group(1).lower())), None)
        if not mo:
            continue
        y = int(m.group(3))
        try:
            if m.group(2):
                d = datetime.date(y, mo, int(m.group(2))).isoformat()
                낸.append((d, d))
            else:
                끝 = (datetime.date(y + (mo == 12), mo % 12 + 1, 1) - datetime.timedelta(days=1)).isoformat()
                낸.append((datetime.date(y, mo, 1).isoformat(), 끝))
        except ValueError:
            continue
    return 낸


def 사건꼴훑기(글, F, T, 다사이=False):
    """글에서 [{"종류", "문장"}] 을 뽑는다: 사건 꼴 낱말이 있고 (F, T] 를 가리키는 문장(날짜 · 달이 (F, T] 와 겹치거나 「subsequent to quarter end」 꼴).
    다사이 = True(후속사건 주석 안)면 문장이 이미 (F, T] 를 가리킨다고 본다. 네트워크 0 · 순수."""
    낸 = []
    for 문장 in re.split(r"(?<=[.;])\s+(?=[A-Z(])", re.sub(r"\s+", " ", 글 or "")):
        if len(문장) < 문턱["문장최소글자"] or len(문장) > 문턱["문장최대글자"] or re.search(문턱["예측진술꼴"], 문장, re.I):
            continue                                                      # 표 덩어리(마침표 없는 긴 글) · 예측 진술 머리글은 사건 서술이 아니다
        사이 = 다사이 or bool(re.search(_뒤꼴, 문장, re.I)) or any(a <= T and b > F for a, b in _달구간(문장))
        if not 사이:
            continue
        for 종, 꼴 in _사건꼴:
            if not re.search(꼴, 문장, re.I):
                continue
            if 종 == "자기주식취득" and re.search(_매입한도꼴, 문장, re.I):
                continue
            if 종 in ("자기주식취득", "증자") and re.search(_빚꼴, 문장, re.I) and not re.search(_지분꼴, 문장, re.I):
                continue                                                  # 사채 매입 · 사채 공모는 지분 거래가 아니다
            낸.append({"종류": 종, "문장": 문장[:300]})
    return 낸


def 후속사건절(글):
    """정기보고서 글에서 후속사건(Subsequent Events) 주석 글 | None 을 뽑는다. 제목 뒤 다음 주석 · ITEM 머리까지(최대 글자는 문턱 `후속사건최대글자`)."""
    글 = re.sub(r"\s+", " ", 글 or "")
    m = None
    for m in re.finditer(r"(?:\(\d{1,2}\)|\b\d{1,2}\.|Note\s+\d{1,2}\s*[:.\-]?)\s*Subsequent\s+Events?\b", 글, re.I):
        pass
    if m is None:
        m = re.search(r"\bSubsequent\s+Events?\s+(?=[A-Z])", 글)
        if m is None:
            return None
    뒤 = 글[m.end():m.end() + 문턱["후속사건최대글자"]]
    k = re.search(r"\(\d{1,2}\)\s+[A-Z][a-z]|\bITEM\s+\d|\bNote\s+\d{1,2}\s*[:.\-]\s+[A-Z]|Table\s+of\s+Contents", 뒤)
    return 뒤[:k.start()] if k else 뒤


def 표지주식수(cf, T):
    """companyfacts dei:EntityCommonStockSharesOutstanding 가운데 end ≤ T · filed ≤ T 의 가장 늦은 것 → (주식수, end, accn) | (None, …)."""
    u = (((cf or {}).get("facts") or {}).get("dei") or {}).get("EntityCommonStockSharesOutstanding") or {}
    xs = [x for v in (u.get("units") or {}).values() for x in v if (x.get("end") or "") <= T and (x.get("filed") or "") <= T]
    if not xs:
        return None, None, None
    끝 = max(x["end"] for x in xs)
    합 = sum(float(x["val"]) for x in xs if x["end"] == 끝 and x.get("filed") == max(y.get("filed") for y in xs if y["end"] == 끝))
    return 합, 끝, next((x.get("accn") for x in xs if x["end"] == 끝), None)


def 인라인표지주식수(h, T):
    """10-Q · 10-K 인라인 XBRL 원문(html) 의 dei:EntityCommonStockSharesOutstanding 가운데 기준일 ≤ T 의 가장 늦은 날 값의 합(여러 종류 주식은 더한다)
    을 (주식수, 날짜) | (None, None) 로 낸다. us4 NIKE: companyfacts dei 에는 2015 값뿐이고 10-Q 표지에 A · B 두 종류가 있다. 네트워크 0 · 순수."""
    h = h or ""
    맥 = {}
    for m in re.finditer(r"<(?:xbrli:)?context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</(?:xbrli:)?context>", h, re.S | re.I):
        i = re.search(r"<(?:xbrli:)?instant>\s*(\d{4}-\d{2}-\d{2})\s*<", m.group(2), re.I)
        if i:
            맥[m.group(1)] = i.group(1)
    값들 = {}
    for m in re.finditer(r"<ix:nonFraction\b([^>]*\bname=\"dei:EntityCommonStockSharesOutstanding\"[^>]*)>(.*?)</ix:nonFraction>", h, re.S | re.I):
        속, 글 = m.group(1), re.sub(r"<[^>]+>", "", m.group(2))
        c = re.search(r"\bcontextRef=\"([^\"]+)\"", 속)
        d = 맥.get(c.group(1)) if c else None
        n = re.sub(r"[^0-9.]", "", 글)
        if not d or d > T or not n:
            continue
        try:
            v = float(n) * (10 ** int((re.search(r"\bscale=\"(-?\d+)\"", 속) or [None, "0"])[1]))
        except ValueError:
            continue
        값들.setdefault(d, []).append(-v if re.search(r"\bsign=\"-\"", 속) else v)
    if not 값들:
        return None, None
    d = max(값들)
    return float(sum(값들[d])), d


def 인라인재무주식수(h, F):
    """정기보고서 인라인 XBRL 의 us-gaap:CommonStockSharesOutstanding 가운데 기준일이 F 앞뒤 결산주차여유일 안인 값을 (주식수, 날짜) | (None, None)
    으로 낸다. 차원 없는 값이 있으면 그것, 없으면 주식 종류 차원(StatementClassOfStockAxis)만 붙은 값의 합이다(다른 차원 · 같은 맥락 거듭은 뺀다).
    us4 NIKE: companyfacts us-gaap 에는 종류별 값이 없어 재무기준일 발행주식수를 못 읽었다. 네트워크 0 · 순수."""
    h = h or ""
    Fd = datetime.date.fromisoformat(F)
    아래 = (Fd - datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()
    위 = (Fd + datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()
    맥 = {}
    for m in re.finditer(r"<(?:xbrli:)?context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</(?:xbrli:)?context>", h, re.S | re.I):
        i = re.search(r"<(?:xbrli:)?instant>\s*(\d{4}-\d{2}-\d{2})\s*<", m.group(2), re.I)
        축 = re.findall(r"dimension=\"([^\"]+)\"", m.group(2))
        if i and 아래 <= i.group(1) <= 위:
            맥[m.group(1)] = (i.group(1), tuple(축))
    값 = {}
    for m in re.finditer(r"<ix:nonFraction\b([^>]*\bname=\"us-gaap:CommonStockSharesOutstanding\"[^>]*)>(.*?)</ix:nonFraction>", h, re.S | re.I):
        속 = m.group(1)
        c = re.search(r"\bcontextRef=\"([^\"]+)\"", 속)
        if not c or c.group(1) not in 맥 or c.group(1) in 값:
            continue
        n = re.sub(r"[^0-9.]", "", re.sub(r"<[^>]+>", "", m.group(2)))
        try:
            값[c.group(1)] = float(n) * (10 ** int((re.search(r"\bscale=\"(-?\d+)\"", 속) or [None, "0"])[1]))
        except ValueError:
            continue
    날별 = {}
    for k, v in 값.items():
        d, 축 = 맥[k]
        if not 축:
            날별.setdefault(d, {})["전체"] = v
        elif all(x.endswith("StatementClassOfStockAxis") for x in 축):
            날별.setdefault(d, {}).setdefault("종류", []).append(v)
    if not 날별:
        return None, None
    d = max(날별, key=lambda x: (abs((datetime.date.fromisoformat(x) - Fd).days) * -1, x))
    x = 날별[d]
    return (x["전체"] if "전체" in x else float(sum(x["종류"]))), d


def 재무주식수(cf, T):
    """companyfacts us-gaap CommonStockSharesOutstanding(재무상태표 발행주식수) 가운데 end ≤ T · filed ≤ T 의 가장 늦은 것을 (주식수, end, accn) | (None, …) 로 낸다.
    표지 주식수(dei · 인라인 표지)를 못 읽을 때 배당 총액 참고에 쓰는 마지막 자리(us4 NIKE)."""
    u = (((cf or {}).get("facts") or {}).get("us-gaap") or {}).get("CommonStockSharesOutstanding") or {}
    xs = [x for v in (u.get("units") or {}).values() for x in v
          if (x.get("end") or "") <= T and (x.get("filed") or "") <= T and isinstance(x.get("val"), (int, float))]
    if not xs:
        return None, None, None
    끝 = max(x["end"] for x in xs)
    늦 = max(x.get("filed") or "" for x in xs if x["end"] == 끝)
    x = next(x for x in xs if x["end"] == 끝 and (x.get("filed") or "") == 늦)
    return float(x["val"]), 끝, x.get("accn")


def 정기배당이력(cf, F):
    """companyfacts us-gaap 정기 배당 이력을 읽어 {"분기수", "분기끝"[], "주당", "주당끝", "태그", "미지급", "미지급끝", "미지급태그"} | None. 네트워크 0 · 순수.
    문턱 `정기배당태그` 의 주당 값 가운데 기간이 `분기기간일` 안이고 끝이 F(+결산주차여유일) 이하 · F − `정기배당이력일` 이후이며 값 > 0 인 것의
    서로 다른 분기끝이 `정기배당최소분기` 이상이면 정기로 본다(이력이 모자라면 None). 미지급은 `미지급배당태그` 의 F 앞뒤 결산주차여유일 안 값(참고)."""
    g = (((cf or {}).get("facts") or {}).get("us-gaap") or {})
    Fd = datetime.date.fromisoformat(F)
    위 = (Fd + datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()
    아래 = (Fd - datetime.timedelta(days=문턱["정기배당이력일"])).isoformat()
    짧, 긺 = 문턱["분기기간일"]
    for 태그 in 문턱["정기배당태그"]:
        xs = []
        for u, v in ((g.get(태그) or {}).get("units") or {}).items():
            if not u.upper().startswith("USD"):
                continue
            for x in v:
                try:
                    길이 = (datetime.date.fromisoformat(x["end"]) - datetime.date.fromisoformat(x["start"])).days
                    값 = float(x["val"])
                except (KeyError, TypeError, ValueError):
                    continue
                if 짧 <= 길이 <= 긺 and 아래 <= x["end"] <= 위 and 값 > 0:
                    xs.append((x["end"], x.get("filed") or "", 값))
        끝들 = sorted({x[0] for x in xs})
        if len(끝들) < 문턱["정기배당최소분기"]:
            continue
        마 = max(xs)                                                      # 가장 늦은 분기끝 · 그 가운데 늦게 제출된 값
        낸 = {"분기수": len(끝들), "분기끝": 끝들, "주당": 마[2], "주당끝": 마[0], "태그": 태그, "미지급": None, "미지급끝": None, "미지급태그": None}
        F아래 = (Fd - datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()
        for 미태그 in 문턱["미지급배당태그"]:
            ys = [(y["end"], y.get("filed") or "", float(y["val"])) for vv in ((g.get(미태그) or {}).get("units") or {}).values() for y in vv
                  if F아래 <= (y.get("end") or "") <= 위 and isinstance(y.get("val"), (int, float))]
            if ys:
                m = max(ys)
                낸.update(미지급=m[2], 미지급끝=m[0], 미지급태그=미태그)
                break
        return 낸
    return None


def _분기값들(xs):
    """[(시작, 끝, 제출, 값)] 을 {분기끝: 분기 값} 으로. 기간이 `분기기간일` 안이면 그 값, 같은 시작의 누계(반기 · 9개월 · 연)는 앞 누계와의 차.
    같은 (시작, 끝) 은 늦게 제출된 값. 10-Q 현금흐름표는 누계라 1분기 뒤 분기 값은 차로만 선다."""
    늦 = {}
    for s, e, f, v in xs:
        if (s, e) not in 늦 or f > 늦[(s, e)][0]:
            늦[(s, e)] = (f, v)
    짧, 긺 = 문턱["분기기간일"]
    낸, 시작별 = {}, {}
    for (s, e), (_f, v) in 늦.items():
        시작별.setdefault(s, []).append((e, v))
        if 짧 <= (datetime.date.fromisoformat(e) - datetime.date.fromisoformat(s)).days <= 긺:
            낸[e] = v
    for s, 줄 in 시작별.items():
        줄.sort()
        for (e0, v0), (e1, v1) in zip(줄, 줄[1:]):
            if e1 not in 낸 and 짧 <= (datetime.date.fromisoformat(e1) - datetime.date.fromisoformat(e0)).days <= 긺:
                낸[e1] = v1 - v0
    return 낸


def _정기이력(cf, F, 태그들, 이력일, 최소분기):
    """companyfacts us-gaap 현금 태그들의 분기 이력을 {"분기수", "분기끝"[], "최근끝", "최근값", "태그"} | None 으로 낸다.
    F − 이력일 ~ F + `결산주차여유일` 에 끝난 분기 가운데 값 > 0 인 분기가 최소분기 이상인 첫 태그. 네트워크 0 · 순수."""
    g = (((cf or {}).get("facts") or {}).get("us-gaap") or {})
    Fd = datetime.date.fromisoformat(F)
    위 = (Fd + datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()
    아래 = (Fd - datetime.timedelta(days=이력일)).isoformat()
    for 태그 in 태그들:
        xs = []
        for u, v in ((g.get(태그) or {}).get("units") or {}).items():
            if not u.upper().startswith("USD"):
                continue
            for x in v:
                try:
                    datetime.date.fromisoformat(x["start"]), datetime.date.fromisoformat(x["end"])
                    xs.append((x["start"], x["end"], x.get("filed") or "", float(x["val"])))
                except (KeyError, TypeError, ValueError):
                    continue
        분 = {e: v for e, v in _분기값들(xs).items() if 아래 <= e <= 위 and v > 0}
        if len(분) < 최소분기:
            continue
        끝 = max(분)
        return {"분기수": len(분), "분기끝": sorted(분), "최근끝": 끝, "최근값": 분[끝], "태그": 태그}
    return None


def 정기매입이력(cf, F):
    """자기주식 매입 현금(문턱 `정기매입태그`)의 정기 이력(`정기매입이력일` · `정기매입최소분기`) | None."""
    return _정기이력(cf, F, 문턱["정기매입태그"], 문턱["정기매입이력일"], 문턱["정기매입최소분기"])


def 정기발행이력(cf, F):
    """주식 보상 행사 · ESPP · 자기주식 재발행 같은 주식 발행 현금(문턱 `정기발행태그`)의 정기 이력(`정기발행이력일` · `정기발행최소분기`) | None."""
    return _정기이력(cf, F, 문턱["정기발행태그"], 문턱["정기발행이력일"], 문턱["정기발행최소분기"])


def 표지변화(cf, F, T, 인라인=None, F인라인=None):
    """10-Q · 10-K 표지 주식수(F < 기준일 ≤ T 의 가장 늦은 것)와 재무기준일 발행주식수(us-gaap CommonStockSharesOutstanding,
    F 앞뒤 결산주차여유일 안)를 견준다. 표지는 dei(filed ≤ T)와 정기보고서 인라인 표지(인라인 = [(주식수, 날짜, 출처)], 종류별 합 · 7a84675 와 같은
    읽기) 가운데 날짜가 늦은 것이다(같은 날이면 dei). 문턱 `표지감소몫` 넘게 줄었으면 방향 「감소」, `표지증가몫` 넘게 늘었으면 「증가」 로
    {"표지", "표지끝", "표지출처", "F주식수", "F끝", "방향"} | None 을 낸다. (F, T] 매입 · 발행의 근거. 네트워크 0 · 순수.
    재무기준일 발행주식수가 companyfacts 에 없으면 F인라인 = (주식수, 날짜, 출처)(정기보고서 인라인 재무상태표 · `인라인재무주식수`)를 쓴다.
    us4 NIKE: dei 에 (F, T] 값이 없고 us-gaap 발행주식수가 종류별로만 있어 표지 비교가 서지 않았다."""
    f = ((cf or {}).get("facts") or {})
    u = ((f.get("dei") or {}).get("EntityCommonStockSharesOutstanding") or {})
    xs = [x for v in (u.get("units") or {}).values() for x in v if F < (x.get("end") or "") <= T and (x.get("filed") or "") <= T]
    후보 = []
    if xs:
        끝 = max(x["end"] for x in xs)
        늦 = max(x.get("filed") or "" for x in xs if x["end"] == 끝)
        후보.append((끝, 1, sum(float(x["val"]) for x in xs if x["end"] == 끝 and (x.get("filed") or "") == 늦), "companyfacts dei 표지"))
    for v, d, 출 in 인라인 or []:
        if v and d and F < d <= T:
            후보.append((d, 0, float(v), 출))
    if not 후보:
        return None
    끝, _순, 표, 표출 = max(후보)
    Fd = datetime.date.fromisoformat(F)
    아래 = (Fd - datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()
    위 = (Fd + datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()
    ys = [(y["end"], y.get("filed") or "", float(y["val"])) for vv in (((f.get("us-gaap") or {}).get("CommonStockSharesOutstanding") or {}).get("units") or {}).values()
          for y in vv if 아래 <= (y.get("end") or "") <= 위 and isinstance(y.get("val"), (int, float))]
    if not ys and F인라인 and F인라인[0]:
        ys = [(F인라인[1], "", float(F인라인[0]))]
    if not ys:
        return None
    e, _f, 주 = max(ys)
    if 주 > 0 and 표 < 주 * (1 - 문턱["표지감소몫"]):
        return {"표지": 표, "표지끝": 끝, "표지출처": 표출, "F주식수": 주, "F끝": e, "방향": "감소"}
    if 주 > 0 and 표 > 주 * (1 + 문턱["표지증가몫"]):
        return {"표지": 표, "표지끝": 끝, "표지출처": 표출, "F주식수": 주, "F끝": e, "방향": "증가"}
    return None


def _표지출처글(r):
    """표지가 dei 가 아니면(인라인 표지) 근거 글 끝에 출처를 붙인다. dei 는 옛 글 그대로."""
    출 = (r or {}).get("표지출처") or ""
    return "" if (not 출 or 출.startswith("companyfacts dei")) else ": 표지는 %s" % 출


def 표지감소(cf, F, T, 인라인=None, F인라인=None):
    r = 표지변화(cf, F, T, 인라인, F인라인)
    return r if r and r["방향"] == "감소" else None


def 표지증가(cf, F, T, 인라인=None, F인라인=None):
    r = 표지변화(cf, F, T, 인라인, F인라인)
    return r if r and r["방향"] == "증가" else None


def _미국배당사건(d, 행, F, T, 주식수):
    반, 날, 표 = 배당판정(d.get("결정일"), d.get("기준일"), d.get("지급일"), F, T)
    s = _사건("배당", "결정", 행, 날짜=날, 근거={"주당": d["주당"], "지급일": d.get("지급일"), "기준일": d.get("기준일"),
                                           "결정일": d.get("결정일"), "문장": d["문장"]})
    s["표지"].append(표)
    if d.get("결정일달만"):
        s["표지"].append("선언일은 원문에 달만 있다(%s): 그 달 1일로 판정했다" % d.get("결정일"))
    if 반 is None:
        s["확인상태"] = 표
    elif 주식수:
        출 = 주식수[2] if len(주식수) > 2 and 주식수[2] else "dei 표지"
        s.update(현금=-d["주당"] * 주식수[0], 주식수=0.0, 반영=반,
                 확인상태="참고(주당 × 표지 주식수 %s · %s · %s: 총액은 다음 10-Q 현금흐름표)" % (_글수(주식수[0]), 주식수[1], 출))
        s["근거"]["표지주식수"] = {"값": 주식수[0], "날짜": 주식수[1], "출처": 출}
    else:
        s.update(반영=None if 반 else False,
                 확인상태="확인 불가: 표지 주식수 못 읽음. 주당 %s 달러는 읽었으나 companyfacts dei · 정기보고서 인라인 표지 · us-gaap 발행주식수에서 "
                         "쓸 만한 주식수를 못 찾아 총액을 못 셈(사람이 기준일 주식수로 133 을 적는다)" % d["주당"])
    return s


def _같은배당(a, b):
    """주당이 같고 지급일 · 기준일 · 결정일 가운데 하나라도 같으면(둘 다 있을 때) 같은 배당이다."""
    x, y = a.get("근거") or {}, b.get("근거") or {}
    if x.get("주당") is None or x.get("주당") != y.get("주당"):
        return False
    return any(x.get(k) and x.get(k) == y.get(k) for k in 문턱["같은배당날짜"])


def _요약글(글, 항=None):
    """자본 · 부채 사건 글에서 사람이 볼 한 토막(자본부채글꼴이 처음 맞는 문장, 없으면 Item 머리 뒤)을 200자로."""
    글 = re.sub(r"\s+", " ", 글 or "")
    m = re.search(문턱["자본부채글꼴"], 글, re.I)
    if m:
        a = 글.rfind(". ", 0, m.start())
        if a < 0 or m.start() - a > 160:                                    # 문장 머리가 멀면 낱말 경계에서 자른다
            a = 글.rfind(" ", 0, max(0, m.start() - 120))
        return 글[a + 1:a + 201].strip(" .")
    i = 글.find("Item %s" % 항) if 항 else -1
    return 글[i:i + 200].strip() if i >= 0 else 글[:200].strip()


def _항목본문(글, 항):
    """8-K 글에서 「Item <항>」 머리 뒤 다음 Item 머리 · SIGNATURE 앞까지(여럿이면 이어 붙인다). 머리가 없으면 예측 진술 문장을 뺀 글 전체.
    us4 Costco: 배당 보도자료(EX-99) 끝의 예측 진술 주의문이 「debt levels · acquisition」 을 늘어놓아 Item 8.01 이 사채 · 인수 사건으로 오를 뻔했다."""
    글 = re.sub(r"\s+", " ", 글 or "")
    조각 = []
    for m in re.finditer(r"\bItem\s+%s\b\.?" % re.escape(항), 글, re.I):
        뒤 = 글[m.end():m.end() + 문턱["후속사건최대글자"]]
        k = re.search(r"\bItem\s+\d{1,2}\.\d\d\b|\bSIGNATURES?\b", 뒤)
        조각.append(뒤[:k.start()] if k else 뒤)
    if 조각:
        return " ".join(조각)
    return " ".join(x for x in re.split(r"(?<=[.;])\s+(?=[A-Z(])", 글) if not re.search(문턱["예측진술꼴"], x, re.I))


def 자본부채사건(팔K들, 공모들, F, T):
    """(F, T] 의 8-K 자본 · 부채 항목(문턱 `자본부채8K항목`)과 공모 · 등록 서류(`공모양식꼴` · `등록양식꼴`)를 사건으로 낸다. 네트워크 0 · 순수.
    값(13번 131~135)에 닿을 수 있는 것(지분 공모 꼴 424B, 종류를 못 가리거나 원문을 못 읽은 424B)은 확인 불가 「증자」, 나머지는 사람이 볼
    참고 사건(종류 「자본부채」 · 반영 false)이다. us4 Texas Instruments: 20억 달러 사채(424B5 둘 · 8-K Item 8.01)가 목록에 없었다."""
    낸 = []
    for k in sorted(팔K들 or [], key=lambda x: (x.get("제출일") or "", x.get("accession") or "")):
        제 = k.get("제출일") or ""
        if not (F < 제 <= T):
            continue
        행 = {"rcept_no": k.get("accession"), "rcept_dt": 제, "report_nm": "8-K %s" % (k.get("항목") or "")}
        for 항, 뜻, 조건 in 문턱["자본부채8K항목"]:
            if not re.search(r"(?<![\d.])%s(?![\d])" % re.escape(항), k.get("항목") or ""):
                continue
            본 = _항목본문(k.get("글"), 항)
            if 조건 == "글꼴" and not re.search(문턱["자본부채글꼴"], 본, re.I):
                continue
            s = _사건("자본부채", "참고", 행, 날짜=제, 반영=False,
                    확인상태="참고(사람이 볼 사건: 8-K Item %s %s. 13번 131~135 에 닿지 않으면 그대로 둔다): 「%s」" % (항, 뜻, _요약글(본, 항)),
                    근거={"항목": 항, "뜻": 뜻})
            낸.append(s)
    for k in sorted(공모들 or [], key=lambda x: (x.get("제출일") or "", x.get("accession") or "")):
        제, 양 = k.get("제출일") or "", k.get("양식") or ""
        if not (F < 제 <= T):
            continue
        행 = {"rcept_no": k.get("accession"), "rcept_dt": 제, "report_nm": 양}
        if re.search(문턱["등록양식꼴"], 양):
            낸.append(_사건("자본부채", "참고", 행, 날짜=제, 반영=False, 근거={"양식": 양},
                          확인상태="참고(사람이 볼 사건: 등록 서류 %s. 발행은 424B 공모 서류 · 8-K 로 센다)" % 양))
            continue
        머리 = (k.get("글") or "")[:문턱["공모머리글자"]]
        if k.get("못읽음") or not 머리.strip():
            낸.append(_사건("증자", "결과", 행, 날짜=제, 근거={"양식": 양},
                          확인상태="확인 불가: %s 공모 서류 원문을 읽지 못했다(%s). 지분 공모인지 사채 공모인지 사람이 보고 131 · 134 를 적는다"
                                  % (양, k.get("못읽음") or "글 없음")))
        elif re.search(문턱["공모지분꼴"], 머리, re.I):
            낸.append(_사건("증자", "결과", 행, 날짜=제, 근거={"양식": 양},
                          확인상태="확인 불가: %s 공모 서류 첫 장이 지분 · 전환 공모 꼴이다(납입이 (F, T] 면 131 · 134 에 닿는다): 「%s」"
                                  % (양, (re.search(r"[^.]{0,120}(?:%s)[^.]{0,80}" % 문턱["공모지분꼴"], 머리, re.I) or [머리[:200]])[0].strip()[:200])))
        elif re.search(_빚꼴, 머리, re.I):
            낸.append(_사건("자본부채", "참고", 행, 날짜=제, 반영=False, 근거={"양식": 양},
                          확인상태="참고(사람이 볼 사건: %s 사채 공모. 현금과 부채가 함께 늘어 13번 131~135 에 닿지 않는다): 「%s」" % (양, _요약글(머리))))
        else:
            낸.append(_사건("증자", "결과", 행, 날짜=제, 근거={"양식": 양},
                          확인상태="확인 불가: %s 공모 서류 첫 장에서 지분 · 사채를 가리지 못했다. 사람이 보고 131 · 134 를 적는다" % 양))
    return 낸


def 미국모으기(팔K들, F, T, 주식수=None, 앞창=앞창일, 정기들=None, 배당이력=None, 매입이력=None, 표지줄음=None, 발행이력=None, 표지늘음=None,
            공모들=None):
    """팔K들 = [{"accession", "제출일", "글", "항목", "못읽음"}] · 정기들 = [{"accession", "제출일", "양식", "글", "못읽음"}]
    (재무기준일 분기 10-Q · 10-K 가운데 (F, T] 에 제출된 것: 배당 선언 문단 · 후속사건 주석) 을 읽어 (사건[], 확인불가[], 사람이적는다[]) 를 낸다. 네트워크 0.
    사건 꼴 글(배당 · 매입 · 분할 · 발행 · 전환)이 (F, T] 를 가리키는데 금액을 세운 사건이 없으면 확인 불가로 남긴다(조용히 0 이 되지 않게).
    배당이력(`정기배당이력`)이 있는데 (F, T] 배당 선언 · 배당 확인 불가가 하나도 없으면 배당 확인 불가를 남긴다(8-K 로 배당을 안 내는 회사)."""
    시작앞 = (datetime.date.fromisoformat(F) - datetime.timedelta(days=앞창)).isoformat()
    사건, 확인불가, 꼴들 = [], [], []
    사람이적는다추가 = None
    for k in sorted(팔K들 or [], key=lambda x: (x.get("제출일") or "", x.get("accession") or "")):
        제 = k.get("제출일") or ""
        if not 제 or 제 > T or 제 < 시작앞:
            continue
        행 = {"rcept_no": k.get("accession"), "rcept_dt": 제, "report_nm": "8-K %s" % (k.get("항목") or "")}
        if 제 > F and (k.get("못읽음") or not (k.get("글") or "").strip()):
            사건.append(_사건(None, "결과", 행, 날짜=제, 확인상태="확인 불가: 8-K 원문을 읽지 못했다(%s)" % (k.get("못읽음") or "글 없음")))
        for d in 미국배당읽기(k.get("글"), 제):
            if 제 <= F and not (d.get("지급일") and d["지급일"] > F):
                continue
            사건.append(_미국배당사건(d, 행, F, T, 주식수))
        if 제 > F and re.search(r"\b3\.02\b", k.get("항목") or ""):
            s = _사건("증자", "결과", 행, 날짜=제, 확인상태="확인 불가 — 8-K Item 3.02(미등록 지분 매각) — 수량 · 금액을 사람이 원문으로 적는다")
            사건.append(s)
        if 제 > F:
            꼴들 += [dict(x, 행=행) for x in 사건꼴훑기(k.get("글"), F, T)]
    for k in sorted(정기들 or [], key=lambda x: (x.get("제출일") or "", x.get("accession") or "")):
        제 = k.get("제출일") or ""
        if not 제 or 제 <= F or 제 > T:
            continue
        행 = {"rcept_no": k.get("accession"), "rcept_dt": 제, "report_nm": "%s (재무기준일 분기 · 배당 선언 문단 · 후속사건 주석)" % (k.get("양식") or "10-Q")}
        글 = k.get("글") or ""
        if k.get("못읽음") or not 글.strip():
            사건.append(_사건(None, "결과", 행, 날짜=제, 확인상태="확인 불가: %s 원문을 읽지 못했다(%s): 후속사건 주석 · 배당 선언을 사람이 본다"
                                                             % (k.get("양식") or "정기보고서", k.get("못읽음") or "글 없음")))
            continue
        for d in 미국배당읽기(글, None):                                   # 공시일로 결정일을 메우지 않는다(정기보고서 제출일은 선언일이 아니다)
            if not d.get("결정일"):
                if not any(x and x > F for x in (d.get("지급일"), d.get("기준일"))):
                    continue                                              # 날짜 없는 지난 분기 서술
            elif d["결정일"] <= F:
                continue                                                  # F 재무상태표에 있다(미지급배당금 또는 지급 끝)
            사건.append(_미국배당사건(d, 행, F, T, 주식수))
        후 = 후속사건절(글)
        F보고 = max(F, k.get("기간끝") or F)                             # 52/53주 결산: 보고서 기간끝이 F 뒤 며칠이면 그날까지는 그 분기 서술이다
        꼴들 += [dict(x, 행=행) for x in 사건꼴훑기(글, F보고, T)]
        if 후:
            꼴들 += [dict(x, 행=행, 후속=True) for x in 사건꼴훑기(후, F보고, T, 다사이=True)]
    # 같은 배당(주당 · 기준일)이 8-K 와 10-Q 에 함께 나오면 하나로: 먼저 낸 것을 두고 나머지는 대조에
    남, 본 = [], []
    for s in 사건:
        if s.get("종류") == "배당":
            앞 = next((x for x in 본 if _같은배당(x, s)), None)
            if 앞 is not None and 앞.get("반영") is None and s.get("반영") is not None and not 앞.get("대조"):
                # us4 Costco: 본문은 날짜를 못 읽고(확인 불가) 첨부는 읽었다. 날짜를 읽은 쪽을 두고 못 읽은 쪽은 대조에 남긴다
                s.setdefault("대조", []).append({"접수번호": 앞.get("접수번호"), "제목": 앞.get("제목"), "일치": None,
                                              "까닭": "같은 배당의 다른 문서가 날짜를 못 읽었다: %s" % (앞.get("확인상태") or "")[:120]})
                본[본.index(앞)] = s
                남[next(i for i, x in enumerate(남) if x is 앞)] = s
                continue
            if 앞 is not None:
                같음 = 앞.get("반영") == s.get("반영") and 앞.get("현금") == s.get("현금")
                앞.setdefault("대조", []).append({"접수번호": s.get("접수번호"), "제목": s.get("제목"), "일치": 같음})
                if not 같음 and not (앞.get("확인상태") or "").startswith("확인 불가"):
                    앞["확인상태"] = "확인 불가: 같은 배당을 %s 와 %s 가 다르게 적었다(사람이 원문으로)" % (앞.get("접수번호"), s.get("접수번호"))
                    앞["반영"] = None
                continue
            본.append(s)
        남.append(s)
    사건 = 남
    # 사건 꼴 글이 (F, T] 를 가리키는데 금액을 세운 사건이 없다: 이름을 남긴다
    선언 = [s for s in 사건 if s.get("종류") == "배당" and ((s.get("근거") or {}).get("결정일") or "") > F]
    낸꼴 = set()
    for x in 꼴들:
        if x["종류"] == "배당" and 선언:
            continue                                                      # (F, T] 선언을 읽어 세웠다(확인 불가면 그 사건이 이미 경보)
        열 = (x["종류"], x["행"].get("rcept_no"), x["문장"][:80])
        if 열 in 낸꼴:
            continue
        낸꼴.add(열)
        s = _사건(x["종류"], "결과", x["행"], 날짜=x["행"].get("rcept_dt"),
                확인상태="확인 불가: %s 꼴 글이 (F, T] 를 가리키는데 금액 · 주식수를 세우지 못했다%s: 「%s」"
                        % (x["종류"], "(후속사건 주석)" if x.get("후속") else "", x["문장"][:200]))
        사건.append(s)
    # 정기 배당 이력이 있는데 (F, T] 선언을 공시에서 못 찾았다: 0 이 아니라 확인 불가(값은 사람이 회사 발표로 적는다)
    if 배당이력 and not 선언 and not any(s.get("종류") == "배당" and (s.get("반영") is True or (s.get("확인상태") or "").startswith("확인 불가")) for s in 사건):
        추정 = "직전 분기 주당 %s USD(%s · %s 분기)" % (배당이력["주당"], 배당이력["태그"], 배당이력["주당끝"])
        if 배당이력.get("미지급"):
            추정 += " · 재무기준일 미지급배당 %s USD(%s · %s: 직전 선언 1회 총액에 가깝다)" % (_글수(배당이력["미지급"]), 배당이력["미지급태그"], 배당이력["미지급끝"])
        if 주식수:
            추정 += " · 표지 주식수 %s주(%s · %s)" % (_글수(주식수[0]), 주식수[1], 주식수[2] if len(주식수) > 2 else "dei 표지")
        글 = ("확인 불가: XBRL 에 정기 배당 이력(분기 %d 번, 끝 %s)이 있는데 (F, T] 배당 선언을 8-K · 정기보고서에서 찾지 못했다"
              "(보도자료로만 낼 수 있다). 사람이 회사 발표로 선언일 · 기준일 · 지급일 · 총액을 적는다. 추정(참고, 값으로 넣지 않음): %s"
              % (배당이력["분기수"], 배당이력["분기끝"][-1], 추정))
        if (datetime.date.fromisoformat(T) - datetime.date.fromisoformat(F)).days >= 문턱["정기배당기대최소일"]:
            사건.append(_사건("배당", "결과", {"rcept_no": None, "rcept_dt": T, "report_nm": "XBRL 정기 배당 이력(companyfacts)"},
                            날짜=T, 확인상태=글, 근거=dict(배당이력)))
        else:
            사람이적는다추가 = 글
    # 정기 자기주식 매입 이력(분기 매입 현금) 또는 표지 주식수 감소가 있는데 (F, T] 매입을 세우지 못했다: 0 이 아니라 확인 불가(132 · 135 빈칸)
    매입추가 = None
    if (매입이력 or 표지줄음) and not any(s.get("종류") == "자기주식취득" and (s.get("반영") is True or (s.get("확인상태") or "").startswith("확인 불가")) for s in 사건):
        근 = []
        if 매입이력:
            근.append("XBRL %s 분기 매입 %d번(끝 %s, 직전 분기 %s USD)" % (매입이력["태그"], 매입이력["분기수"], 매입이력["최근끝"], _글수(매입이력["최근값"])))
        if 표지줄음:
            근.append("표지 주식수가 재무기준일 발행주식수보다 적다(%s, %s 대 %s, %s)" % (_글수(표지줄음["표지"]), 표지줄음["표지끝"], _글수(표지줄음["F주식수"]), 표지줄음["F끝"]) + _표지출처글(표지줄음))
        글 = ("확인 불가: 자기주식 매입이 (F, T] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 못했다. 근거: %s. "
              "사람이 회사 발표 · 다음 10-Q Part II Item 2 월별 매입 표로 132 · 135 를 적는다(직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)" % " · ".join(근))
        if (datetime.date.fromisoformat(T) - datetime.date.fromisoformat(F)).days >= 문턱["정기매입기대최소일"]:
            사건.append(_사건("자기주식취득", "결과", {"rcept_no": None, "rcept_dt": T, "report_nm": "XBRL 정기 매입 이력 · 표지 주식수(companyfacts)"},
                            날짜=T, 확인상태=글, 근거={"매입이력": 매입이력, "표지줄음": 표지줄음}))
        else:
            매입추가 = 글
    # 정기 주식 발행 이력(행사 · ESPP · 자기주식 재발행 현금) 또는 표지 주식수 증가가 있는데 (F, T] 발행을 세우지 못했다: 131 · 134 빈칸
    발행추가 = None
    발행종류 = 유입종류 + 주식만종류
    if (발행이력 or 표지늘음) and not any(s.get("종류") in 발행종류 + (None,) and (s.get("확인상태") or "").startswith("확인 불가") for s in 사건):
        근 = []
        if 발행이력:
            근.append("XBRL %s 분기 유입 %d번(끝 %s, 직전 분기 %s USD)" % (발행이력["태그"], 발행이력["분기수"], 발행이력["최근끝"], _글수(발행이력["최근값"])))
        if 표지늘음:
            근.append("표지 주식수가 재무기준일 발행주식수보다 많다(%s, %s 대 %s, %s)" % (
                _글수(표지늘음["표지"]), 표지늘음["표지끝"], _글수(표지늘음["F주식수"]), 표지늘음["F끝"]) + _표지출처글(표지늘음))
        글 = ("확인 불가: 주식 보상 행사 · ESPP · 자기주식 재발행 같은 주식 발행이 (F, T] 에도 이어졌을 수 있는데 금액 · 주식수를 공시에서 세우지 못했다. "
              "근거: %s. 사람이 다음 10-Q 현금흐름표 · 자본변동표(또는 Form 4)로 131 · 134 를 적는다(현금 없는 RSU 가득은 134 만, "
              "직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)" % " · ".join(근))
        if (datetime.date.fromisoformat(T) - datetime.date.fromisoformat(F)).days >= 문턱["정기발행기대최소일"]:
            사건.append(_사건("행사", "결과", {"rcept_no": None, "rcept_dt": T, "report_nm": "XBRL 정기 발행 이력 · 표지 주식수(companyfacts)"},
                            날짜=T, 확인상태=글, 근거={"발행이력": 발행이력, "표지늘음": 표지늘음}))
        else:
            발행추가 = 글
    # us4 Texas Instruments. 자본 · 부채에 닿는 8-K 항목과 424B 공모 서류: 값에 닿을 수 있으면 확인 불가, 나머지는 사람이 볼 목록
    사건 += 자본부채사건(팔K들, 공모들, F, T)
    for s in 사건:
        if (s.get("확인상태") or "").startswith("확인 불가"):
            확인불가.append({"접수번호": s.get("접수번호"), "제목": s.get("제목"), "종류": s.get("종류"), "까닭": s.get("확인상태")})
    사람 = ["자기주식 매입 — (F, T] 분기의 10-Q Part II Item 2 월별 매입 표는 대개 평가기준일 뒤에 제출된다(사람이 회사 발표 · 다음 10-Q 로 132 · 135 를 적는다)",
          "주식 보상 행사 · ESPP · 전환사채 전환 — 8-K 에 수량이 오지 않는다(사람이 Form 4 · 다음 10-Q 로 131 · 134 를 적는다)",
          "등록 공모(424B · S-3) 신주 발행 — 납입이 (F, T] 면 사람이 공모 결과로 131 · 134 를 적는다"]
    for s in 사건:
        if s.get("종류") == "자본부채":
            글 = re.sub(r"^참고\(사람이 볼 사건: ", "", s.get("확인상태") or "")
            글 = 글.replace("): 「", ": 「", 1) if "): 「" in 글 else re.sub(r"\)$", "", 글)
            사람.append("자본 · 부채 사건 %s %s: %s" % (s.get("날짜"), s.get("접수번호"), 글))
    if 사람이적는다추가:
        사람.append("배당: (F, T] 가 문턱 정기배당기대최소일보다 짧아 확인 불가로 세우지 않았다. " + 사람이적는다추가[len("확인 불가: "):])
    if 매입추가:
        사람.append("자기주식 매입: (F, T] 가 문턱 정기매입기대최소일보다 짧아 확인 불가로 세우지 않았다. " + 매입추가[len("확인 불가: "):])
    if 발행추가:
        사람.append("주식 발행: (F, T] 가 문턱 정기발행기대최소일보다 짧아 확인 불가로 세우지 않았다. " + 발행추가[len("확인 불가: "):])
    사건.sort(key=lambda s: (s.get("날짜") or "9999", s.get("접수번호") or ""))
    return 사건, 확인불가, 사람


def _글로(h):
    h = re.sub(r"(?is)<(script|style|ix:header)[^>]*>.*?</\1>", " ", h or "")
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", _html.unescape(h)).strip()


_첨부꼴 = re.compile(문턱["첨부꼴"], re.I)            # 「ex-99.1」 · 「ex991」 · 「ex_99109302026…htm」(IR묶음.py 와 같은 꼴)


def 미국(티커, F, T, raw, 오프라인=False):
    낸 = _머리("US", {"티커": (티커 or "").upper()}, F, T)
    sub = None
    p = os.path.join(raw, "submissions.json")
    if os.path.exists(p):
        sub = json.load(io.open(p, encoding="utf-8"))
    연락 = os.environ.get("SEC_CONTACT_EMAIL")
    H = {"User-Agent": "DCF-research %s" % 연락, "Accept-Encoding": "gzip, deflate"} if 연락 else None
    if sub is None and not 오프라인:
        if not H:
            낸["확인불가"].append({"접수번호": None, "제목": "submissions", "종류": None, "까닭": "확인 불가 — SEC_CONTACT_EMAIL 이 없고 _raw/submissions.json 도 없다"})
            return 낸
        import requests                                                   # noqa: PLC0415
        r = requests.get("https://www.sec.gov/files/company_tickers.json", headers=dict(H, Host="www.sec.gov"), timeout=60)
        cik = next((int(v["cik_str"]) for v in r.json().values() if v["ticker"].upper() == 낸["회사"]["티커"]), None) if r.status_code == 200 else None
        if cik:
            r = requests.get("https://data.sec.gov/submissions/CIK%010d.json" % cik, headers=dict(H, Host="data.sec.gov"), timeout=60)
            sub = r.json() if r.status_code == 200 else None
    if sub is None:
        낸["확인불가"].append({"접수번호": None, "제목": "submissions", "종류": None, "까닭": "확인 불가 — submissions 를 못 읽었다"})
        return 낸
    cik = int(sub.get("cik") or 0)
    낸["회사"].update(CIK="%010d" % cik, 이름=sub.get("name"))
    rec = (sub.get("filings") or {}).get("recent") or {}
    시작앞 = (datetime.date.fromisoformat(F) - datetime.timedelta(days=앞창일)).isoformat()
    셈 = {"8-K": 0, "정기보고서": 0, "호출": 0}

    def 받기(url):
        import requests                                                   # noqa: PLC0415
        셈["호출"] += 1
        r = requests.get(url, headers=dict(H, Host="www.sec.gov"), timeout=60)
        time.sleep(0.3)                                                   # SEC 간격(초당 10건 아래)
        return r

    항목들 = rec.get("items") or [""] * len(rec.get("form") or [])
    팔K = []
    for i, f in enumerate(rec.get("form") or []):
        제 = rec["filingDate"][i]
        if f not in ("8-K", "8-K/A") or not (시작앞 <= 제 <= T):
            continue
        acc = rec["accessionNumber"][i]
        d = os.path.join(raw, 원문폴더, "US", acc)
        표 = os.path.join(d, "_고른.json")                                 # 첨부 고르기를 마친 표지: 없으면 옛 받기(첨부 빠졌을 수 있다)
        있 = sorted(glob.glob(os.path.join(d, "*.htm*")))
        못 = None
        if (not 있 or not os.path.exists(표)) and not 오프라인 and H:
            기 = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (cik, acc.replace("-", ""))
            r = 받기(기 + "index.json")
            이름들 = [x.get("name") for x in ((r.json().get("directory") or {}).get("item") or [])] if r.status_code == 200 else []
            고른 = [n for n in 이름들 if n and re.search(r"\.htm", n, re.I) and (n == rec["primaryDocument"][i] or _첨부꼴.search(n))]
            os.makedirs(d, exist_ok=True)
            받은 = []
            for n in 고른[:4]:
                if os.path.exists(os.path.join(d, n)):
                    받은.append(n)
                    continue
                r2 = 받기(기 + n)
                if r2.status_code == 200:
                    io.open(os.path.join(d, n), "w", encoding="utf-8", errors="ignore").write(r2.text)
                    받은.append(n)
            if r.status_code == 200 and len(받은) == len(고른[:4]):
                with io.open(표, "w", encoding="utf-8") as fo:
                    json.dump({"고른": 고른[:4], "꼴": _첨부꼴.pattern}, fo, ensure_ascii=False)
            else:
                못 = "목록 · 첨부 받기 실패(index %s)" % r.status_code
            있 = sorted(glob.glob(os.path.join(d, "*.htm*")))
        elif 있 and not os.path.exists(표) and 제 > F and re.search(r"\b(2\.02|7\.01|8\.01)\b", 항목들[i] or "") \
                and not any(_첨부꼴.search(os.path.basename(q)) for q in 있):
            못 = "본문만 받아 두었고 첨부(EX-99)는 없다(옛 받기): 온라인으로 다시 돌린다"
        글들 = [_글로(io.open(q, encoding="utf-8", errors="ignore").read()) for q in 있]
        팔K.append({"accession": acc, "제출일": 제, "항목": 항목들[i], "글": " ".join(글들), "못읽음": 못 or (None if 글들 else "받아 둔 원문 없음")})
    # us4 Texas Instruments. (F, T] 공모 서류(424B)는 첫 장만 받아(문턱 공모받기바이트 · 공모받기최대) 지분 · 사채를 가린다. 등록 서류(S-3 따위)는 목록만
    공모 = []
    받은공모 = 0
    for i, f in enumerate(rec.get("form") or []):
        제 = rec["filingDate"][i]
        if not (F < 제 <= T) or not (re.search(문턱["공모양식꼴"], f) or re.search(문턱["등록양식꼴"], f)):
            continue
        acc = rec["accessionNumber"][i]
        if re.search(문턱["등록양식꼴"], f):
            공모.append({"accession": acc, "제출일": 제, "양식": f, "글": "", "못읽음": None})
            continue
        q = os.path.join(raw, 원문폴더, "US", acc, "머리_" + os.path.basename(rec["primaryDocument"][i] or "doc.htm"))
        못 = None
        if not os.path.exists(q) and not 오프라인 and H:
            if 받은공모 >= 문턱["공모받기최대"]:
                못 = "문턱 공모받기최대 %d 건을 넘어 받지 않았다" % 문턱["공모받기최대"]
            else:
                import requests                                           # noqa: PLC0415
                받은공모 += 1
                셈["호출"] += 1
                try:
                    with requests.get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, acc.replace("-", ""), rec["primaryDocument"][i]),
                                      headers=dict(H, Host="www.sec.gov"), timeout=60, stream=True) as r:
                        if r.status_code == 200:
                            b = b""
                            for 덩 in r.iter_content(65536):
                                b += 덩
                                if len(b) >= 문턱["공모받기바이트"]:
                                    break
                            os.makedirs(os.path.dirname(q), exist_ok=True)
                            io.open(q, "w", encoding="utf-8").write(b[:문턱["공모받기바이트"]].decode("utf-8", "ignore"))
                        else:
                            못 = "받기 실패 %s" % r.status_code
                except Exception as e:                                    # noqa: BLE001
                    못 = "받기 실패 %s" % type(e).__name__
                time.sleep(0.3)                                           # SEC 간격(초당 10건 아래)
        글 = _글로(io.open(q, encoding="utf-8", errors="ignore").read())[:문턱["공모머리글자"]] if os.path.exists(q) else ""
        공모.append({"accession": acc, "제출일": 제, "양식": f, "글": 글, "못읽음": 못 or (None if 글 else "받아 둔 원문 없음(오프라인 · 연락처 없음)")})
    # 재무기준일 분기 정기보고서(10-Q · 10-K)가 (F, T] 에 제출됐으면 배당 선언 문단 · 후속사건 주석을 읽는다
    고른표 = {}
    gp = os.path.join(raw, "sec_공시고르기.json")
    if os.path.exists(gp):
        try:
            고른표 = {x.get("accession"): x.get("파일") for x in (json.load(io.open(gp, encoding="utf-8")).get("고른") or []) if x.get("파일")}
        except (ValueError, OSError):
            고른표 = {}
    F앞 = (datetime.date.fromisoformat(F) - datetime.timedelta(days=문턱["결산주차여유일"])).isoformat()   # 52/53주 결산
    정기 = []
    표지원문 = []                                                        # (제출일, 경로): 인라인 표지 주식수를 읽을 정기보고서 원문(us4 NIKE)
    try:
        for x in (json.load(io.open(gp, encoding="utf-8")).get("고른") or []) if os.path.exists(gp) else []:
            q = os.path.join(raw, x.get("파일") or "")
            if x.get("파일") and (x.get("제출일") or "") <= T and os.path.exists(q):
                표지원문.append((x.get("제출일") or "", q))
    except (ValueError, OSError):
        pass
    for i, f in enumerate(rec.get("form") or []):
        제 = rec["filingDate"][i]
        rd = rec.get("reportDate") or []
        if f not in ("10-Q", "10-K", "10-Q/A", "10-K/A") or not (F < 제 <= T) or (rd[i] if i < len(rd) else "") < F앞:
            continue
        acc = rec["accessionNumber"][i]
        주문서 = rec["primaryDocument"][i]
        후보 = [os.path.join(raw, 고른표[acc])] if 고른표.get(acc) else []
        후보.append(os.path.join(raw, 원문폴더, "US", acc, 주문서))
        p = next((q for q in 후보 if os.path.exists(q)), None)
        못 = None
        if p is None and not 오프라인 and H:
            r = 받기("https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, acc.replace("-", ""), 주문서))
            if r.status_code == 200:
                p = 후보[-1]
                os.makedirs(os.path.dirname(p), exist_ok=True)
                io.open(p, "w", encoding="utf-8", errors="ignore").write(r.text)
            else:
                못 = "받기 실패 %s" % r.status_code
        if p:
            표지원문.append((제, p))
        글 = _글로(io.open(p, encoding="utf-8", errors="ignore").read()) if p else ""
        정기.append({"accession": acc, "제출일": 제, "양식": f, "글": 글, "기간끝": (rd[i] if i < len(rd) else None) or None, "못읽음": 못 or (None if 글 else "받아 둔 원문 없음(오프라인 · 연락처 없음)")})
    if not 정기:
        낸["경보"].append("재무기준일 %s 분기의 10-Q · 10-K 가 평가기준일까지 제출되지 않았다: 8-K 만 읽었다(후속사건 주석 없음)" % F)
    cf = None
    cp = os.path.join(raw, "companyfacts.json")
    if os.path.exists(cp):
        cf = json.load(io.open(cp, encoding="utf-8"))
    주, 끝, accn = 표지주식수(cf, T)
    오래 = (datetime.date.fromisoformat(F) - datetime.timedelta(days=문턱["표지주식수최대경과일"])).isoformat()
    출 = "companyfacts dei 표지(%s)" % (accn or "?")
    if 주 and 끝 and 끝 < 오래:
        낸["경보"].append("표지 주식수(dei)가 %s 것뿐이다(문턱 표지주식수최대경과일): 정기보고서 인라인 표지 · us-gaap 발행주식수로 대신한다" % 끝)
        주 = None
    F인라인 = None
    인라인 = []                                                          # 정기보고서 첫 장(인라인 XBRL 표지)의 종류별 합: 배당 총액 참고 · 표지변화가 같이 쓴다
    for 제, q in sorted(set(표지원문)):
        try:
            v, d = 인라인표지주식수(io.open(q, encoding="utf-8", errors="ignore").read(), T)
        except OSError:
            continue
        if v and d:
            인라인.append((v, d, "정기보고서 인라인 표지 %s(제출 %s)" % (os.path.basename(q), 제)))
        if F인라인 is None:
            try:
                v, d = 인라인재무주식수(io.open(q, encoding="utf-8", errors="ignore").read(), F)
            except OSError:
                v = d = None
            if v and d:
                F인라인 = (v, d, "정기보고서 인라인 재무상태표 %s" % os.path.basename(q))
    if not 주:
        # us4 NIKE. 가장 늦은 기준일의 인라인 표지를 쓴다
        고 = None
        for v, d, 출x in 인라인:
            if d >= 오래 and (고 is None or d > 고[1]):
                고 = (v, d, 출x)
        if 고:
            주, 끝, 출 = 고
        else:
            v, d, a = 재무주식수(cf, T)
            if v and d and d >= 오래:
                주, 끝, 출 = v, d, "companyfacts us-gaap CommonStockSharesOutstanding(%s, 재무상태표 발행주식수)" % (a or "?")
    if 주:
        낸["표지주식수"] = {"값": 주, "날짜": 끝, "출처": 출}
    else:
        낸["표지주식수"] = {"값": None, "날짜": None, "출처": "표지 주식수 못 읽음(companyfacts dei · 정기보고서 인라인 표지 · us-gaap 발행주식수)"}
    사건, 확인불가, 사람 = 미국모으기(팔K, F, T, (주, 끝, 출) if 주 else None, 정기들=정기, 배당이력=정기배당이력(cf, F),
                               매입이력=정기매입이력(cf, F), 표지줄음=표지감소(cf, F, T, 인라인, F인라인),
                               발행이력=정기발행이력(cf, F), 표지늘음=표지증가(cf, F, T, 인라인, F인라인), 공모들=공모)
    셈.update({"8-K": len(팔K), "정기보고서": len(정기), "공모 · 등록": len(공모)})
    낸["사람볼사건"] = [{"날짜": s.get("날짜"), "접수번호": s.get("접수번호"), "제목": s.get("제목"), "글": s.get("확인상태")}
                    for s in 사건 if s.get("종류") == "자본부채"]
    # 미국 경로가 금액을 찾지 않는 칸(8-K 사건 꼴 · XBRL 이력 · 표지 주식수만 본다). 공시채움 ⑦ 이 0 의 근거를 「찾지 않음」 으로 적는다
    #   (「확인한 사건 없음」 과 가르려고. 133 배당은 8-K · 정기보고서 선언 문단을 읽는다)
    안찾음 = {"131": "주식 보상 행사 · ESPP · 공모 발행 금액은 공시에서 찾지 않는다(8-K 사건 꼴 · XBRL 정기 발행 이력 · 표지 주식수 증가 근거 없음)",
             "132": "자기주식 매입 금액은 공시에서 찾지 않는다(8-K 사건 꼴 · XBRL 정기 매입 이력 · 표지 주식수 감소 근거 없음)"}
    낸["찾지않은칸"] = {"131": 안찾음["131"], "134": 안찾음["131"], "132": 안찾음["132"], "135": 안찾음["132"]}
    낸.update(사건=사건, 확인불가=확인불가, 사람이적는다=사람, 셈=셈)
    return 낸


# ════════════════════════════════════════ 머리 · 저장 · main
def _머리(국가, 회사, F, T):
    return {"형식": 형식, "국가": 국가, "회사": 회사, "재무기준일": F, "평가기준일": T,
            "이월연수": (datetime.date.fromisoformat(T) - datetime.date.fromisoformat(F)).days / 365.0,
            "조회일": datetime.date.today().isoformat(), "도구": 도구표지, "창": {"끝": T},
            "사건": [], "확인불가": [], "사람이적는다": [], "경보": [], "한도초과": None, "남은받기": [], "셈": {},
            "읽는법": "현금 = 원(달러) · + 유입 · − 유출 / 주식수 = 유통주식 + 증가 · − 감소 / 반영 = 이월 다리에 드는가(true) · 참고(false) · 확인 불가(null). "
                     "13번 131~135 는 `줄합계` 가 반영 사건만 더한다(공시채움 ⑦)"}


def 마무리(낸):
    낸["합계"] = 줄합계(낸)
    낸["합계"]["완전"] = not 낸.get("확인불가") and not 낸.get("한도초과")
    return 낸


def 저장(낸, raw, 출력=None):
    p = 출력 or os.path.join(raw, 출력파일)
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with io.open(p + ".쓰는중", "w", encoding="utf-8") as f:
        json.dump(낸, f, ensure_ascii=False, indent=1)
    os.replace(p + ".쓰는중", p)
    return p


def 국가풀기(주어진, 가정, 티커=None, 회사=None):
    """차례: --국가, 가정 메타.국가, --회사 만 있으면 KR, --ticker 만 있으면 US, 메타.표시통화 USD 면 US, 그 밖은 KR. 돌려줌 (국가 | None, 까닭)."""
    if 주어진:
        return 주어진.upper(), "인자"
    메 = {}
    if 가정:
        try:
            메 = (_기인.가정읽기(가정) or {}).get("메타") or {}
        except (OSError, ValueError):
            메 = {}
    국 = ("%s" % (메.get("국가") or "")).strip().upper()
    if 국:
        return (국, "메타.국가") if 국 in ("KR", "US") else (None, "메타.국가 %s 는 이 도구가 다루지 않는다(KR · US): --국가 로 준다" % 국)
    if 회사 and not 티커:
        return "KR", "--회사"
    if 티커 and not 회사:
        return "US", "--ticker"
    통 = ("%s" % (메.get("표시통화") or "")).strip().upper()
    if 통 == "USD":
        return "US", "메타.표시통화 USD"
    return "KR", "기본"


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="(F, T] 자본거래 — 공시에서 모아 「사이자본거래/1」")
    ap.add_argument("--국가", default=None, choices=("KR", "US", "kr", "us"),
                    help="기본 차례: 가정 메타.국가, --회사 만 있으면 KR, --ticker 만 있으면 US, 메타.표시통화 USD 면 US, 그 밖은 KR")
    ap.add_argument("--회사", default=None, help="국내 고유번호(8자리)")
    ap.add_argument("--ticker", default=None, help="미국 티커")
    ap.add_argument("--재무기준일", "--기준일", dest="재무기준일", default=None, help=_기인.도움말[_기인.재무])
    ap.add_argument("--평가기준일", default=None, help=_기인.도움말[_기인.평가])
    ap.add_argument("--가정", default=None, help=_기인.가정도움말)
    ap.add_argument("--raw", default=os.path.join(os.path.dirname(여기), "_raw"), help="회차 `_raw`(기본: 키트의 _raw)")
    ap.add_argument("-o", "--출력", default=None, help="기본 <raw>/사이자본거래.json")
    ap.add_argument("--조회일", default=None, help="산출 머리의 조회일(시험 · 재현용)")
    ap.add_argument("--오프라인", action="store_true", help="받아 둔 목록 · 원문만(네트워크 0)")
    a = ap.parse_args(argv)
    F = _기인.풀기(a.재무기준일, a.가정, _기인.재무, 인자="--재무기준일")
    T = _기인.풀기(a.평가기준일, a.가정, _기인.평가, 인자="--평가기준일")
    try:
        F = _기인.꼴(_기인.날짜(F)) if F else None
        T = _기인.꼴(_기인.날짜(T)) if T else None
    except _기.기준일오류 as e:
        print("입력 오류 — %s" % e)
        return 입력오류
    if not F or not T:
        print("입력 오류 — 재무기준일 · 평가기준일(또는 --가정)이 있어야 합니다")
        return 입력오류
    if F > T:
        print("입력 오류 — 재무기준일 %s 이 평가기준일 %s 보다 늦습니다" % (F, T))
        return 입력오류
    국가, 까 = 국가풀기(a.국가, a.가정, a.ticker, a.회사)
    if 국가 is None:
        print("입력 오류: %s" % 까)
        return 입력오류
    if 국가 == "US" and not a.ticker and a.가정:
        a.ticker = ((_기인.가정읽기(a.가정) or {}).get("메타") or {}).get("종목코드") or None
    if 국가 == "KR" and not a.회사:
        print("입력 오류 — 국내는 --회사(고유번호)가 있어야 합니다")
        return 입력오류
    if 국가 == "US" and not a.ticker:
        print("입력 오류 — 미국은 --ticker 가 있어야 합니다")
        return 입력오류
    if F != T and not a.오프라인 and os.path.abspath(a.raw) == os.path.abspath(os.path.join(os.path.dirname(여기), "_raw")):
        import 본체가드                                                  # noqa: PLC0415 — 기본 _raw(키트 뿌리)로 받으려면 본체가 아니어야 한다
        본체가드.본체면멈춘다(os.path.dirname(여기))
    if F == T:
        낸 = _머리(국가, {"고유번호": a.회사} if 국가 == "KR" else {"티커": (a.ticker or "").upper()}, F, T)
        낸["경보"].append("재무기준일 = 평가기준일 — 사이 기간이 없다(옛 판 · 이월 0). 받지 않았다")
    elif 국가 == "KR":
        낸 = 국내(a.회사, F, T, a.raw, a.오프라인)
    else:
        낸 = 미국(a.ticker, F, T, a.raw, a.오프라인)
    if a.조회일:
        낸["조회일"] = a.조회일
    마무리(낸)
    p = 저장(낸, a.raw, a.출력)
    합 = 낸["합계"]["칸"]
    print("사이자본거래 %s — (%s, %s] · 사건 %d(반영 %d) · 확인 불가 %d · 호출 %s → %s" % (
        국가, F, T, len(낸["사건"]), sum(1 for s in 낸["사건"] if s.get("반영") is True), len(낸["확인불가"]), (낸.get("셈") or {}).get("호출", 0), p))
    for s in 낸["사건"]:
        print("  %s %-6s %-6s 현금 %18s · 주식 %14s · 반영 %-5s · %s · %s" % (
            s.get("날짜") or "?", s["종류"], s["역할"], _글수(s.get("현금")) if s.get("현금") is not None else "—",
            _글수(s.get("주식수")) if s.get("주식수") is not None else "—", s.get("반영"), s.get("접수번호"), (s.get("확인상태") or "")[:60]))
    print("  13번 — " + " · ".join("%s %s" % (k, _글수(v) if v is not None else "빈칸(확인 불가)") for k, v in sorted(합.items())))
    for x in 낸["확인불가"]:
        print("  확인 불가 %s — %s" % (x.get("접수번호"), (x.get("까닭") or "")[:150]))
    for x in 낸.get("사람이적는다") or []:
        print("  사람이 적는다 — %s" % x)
    for x in 낸["경보"]:
        print("  경보 — %s" % x)
    if 낸.get("한도초과"):
        print("  [멈춤] 일일 한도 초과(020) — %s · 남은 받기 %d" % (낸["한도초과"], len(낸.get("남은받기") or [])))
        return 발견
    return 발견 if 낸["확인불가"] else 통과


if __name__ == "__main__":
    sys.exit(main())
