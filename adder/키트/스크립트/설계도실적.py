# -*- coding: utf-8 -*-
"""설계도실적: A2 갈래가 원문으로 보정한 `_raw/원천_조립.json` 을 설계도(`설계도.json`) 「실적」 칸으로 옮긴다.

본선이 손으로 짓던 일(원 단위를 설계도 금액단위로, A2 열 이름을 설계도 기간 ID 로, 13번 원천 번호를 설계도 칸 이름으로)을 규칙으로 한다.
값을 짓지 않는다. 사전컴파일이 설계도 칸을 13번 원천 번호로 옮기는 짝(`사전컴파일.py` 의 put13)과 거꾸로 같은 대응을 쓴다.

    python3 스크립트/설계도실적.py --설계도 설계도.json                     # 빈 칸만 채운다. 다른 값이 있으면 덮지 않고 종료 1
    python3 스크립트/설계도실적.py --설계도 설계도.json --확인              # 쓰지 않고 옮길 칸 · 차이만 보인다
    python3 스크립트/설계도실적.py --설계도 설계도.json --덮기              # 설계도에 적힌 값과 달라도 A2 로 덮는다
    python3 스크립트/설계도실적.py --설계도 설계도.json --원천 <A2 파일>    # 기본: 설계도 곁 _raw/원천_조립.json

옮기는 칸
  재무상태표 · 손익계산서 · 현금흐름표의 13번 원천 줄(아래 `대응`), 소계(유동자산합계 · 비유동자산합계 · 자산총계 · 유동부채합계 ·
  비유동부채합계)는 A2 공시 소계(`검산행` · 원천 33 · `소계대조`)가 있을 때만. 매출 구분 실적(13번 86~91)과 주식 줄(95 · 96 · 99)은
  A2 에 있으면 A2 에서, A2 에 없는 열은 이미 받아 둔 공시 원천에서 빈칸만 옮긴다(`공시원천값`: 연결 주석 「품목별 구분」 표 ·
  주식총수현황 캐시(그 기간 표가 비면 그 기간 보고서 원문 XML 자본금 주석 「주식에 대한 공시」 당기 말 표) · 일봉 파일. 받지 않는다). 그 칸의 출처 글(매출구분실적출처 · 주식출처 · 자기주식출처 · 종가출처)은 비어 있을 때만 접수번호로 적는다.
  못 옮긴 칸은 비워 두고 「근거 없음」 까닭을 찍고 실적.실적근거없음 에 적는다. 이미 값이 있는 칸은 공시 원천과 견주지 않는다.
  성격별 비용 · 동인가정 · 할인율은 건드리지 않는다(다른 갈래 · 본선 몫).
  A2 값이 null 인 칸은 옮기지 않는다(없는 값을 0 으로 짓지 않는다).
열 · 단위
  설계도 회사 칸(평가기준일 · 재무기준일 · 결산월)으로 기간 축을 세워 A2 열을 맞춘다(`공시채움.A2열대응` · 원천붓기와 같은 규칙).
  A2 재무기준일이 설계도 재무기준일과 다르면 멈춘다. 단위는 원천붓기의 `A2단위` · `배율들` 그대로(통화가 다르면 멈춘다).
기간
  설계도 「실적.기간」 이 없으면 기간 축의 실적 열로 적는다. 있고 다르면 멈춘다(`--덮기` 면 바꾼다).
종료 코드: 0 옮김(또는 옮길 것 없음) · 1 덮지 않은 차이 남음, --확인에서 바뀔 것 있음 · 2 입력 오류(파일, 날짜, 단위, 열)
"""
import argparse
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
from 종료코드 import 통과, 발견, 입력오류                # noqa: E402
import 공시채움 as 채                                   # noqa: E402
import 원천붓기 as 붓                                   # noqa: E402

# 13번 원천 번호 → (설계도 실적 표, 칸 이름). `사전컴파일.py` put13 의 거꾸로다(한쪽을 고치면 다른 쪽도 고친다)
대응 = {
    7: ("재무상태표", "현금및현금성자산"), 8: ("재무상태표", "단기금융상품"), 9: ("재무상태표", "단기투자자산"),
    10: ("재무상태표", "매출채권"), 11: ("재무상태표", "재고자산"), 12: ("재무상태표", "당기법인세자산"),
    13: ("재무상태표", "기타유동금융자산"), 14: ("재무상태표", "기타수취채권"), 15: ("재무상태표", "기타유동자산"),
    17: ("재무상태표", "유형자산"), 18: ("재무상태표", "무형자산"), 19: ("재무상태표", "사용권자산"),
    20: ("재무상태표", "관계기업투자"), 21: ("재무상태표", "투자부동산"), 22: ("재무상태표", "장기금융상품"),
    23: ("재무상태표", "장기투자자산"), 24: ("재무상태표", "영업권"), 25: ("재무상태표", "순확정급여자산"),
    26: ("재무상태표", "이연법인세자산"), 27: ("재무상태표", "FVOCI금융자산"), 28: ("재무상태표", "FVTPL금융자산"),
    29: ("재무상태표", "기타비유동금융자산"), 30: ("재무상태표", "장기수취채권"), 31: ("재무상태표", "기타비유동자산"),
    34: ("재무상태표", "매입채무"), 35: ("재무상태표", "기타지급채무"), 36: ("재무상태표", "미지급금"),
    37: ("재무상태표", "단기차입금"), 38: ("재무상태표", "유동성장기부채"), 39: ("재무상태표", "유동리스부채"),
    40: ("재무상태표", "유동충당부채"), 41: ("재무상태표", "당기법인세부채"), 42: ("재무상태표", "기타유동금융부채"),
    43: ("재무상태표", "기타유동부채"), 45: ("재무상태표", "사채"), 46: ("재무상태표", "장기차입금"),
    110: ("재무상태표", "전환금융부채"), 111: ("재무상태표", "기타이자부부채"), 47: ("재무상태표", "비유동리스부채"),
    48: ("재무상태표", "순확정급여부채"), 49: ("재무상태표", "이연법인세부채"), 50: ("재무상태표", "장기지급채무"),
    51: ("재무상태표", "장기미지급금"), 52: ("재무상태표", "기타비유동금융부채"), 53: ("재무상태표", "기타비유동부채"),
    56: ("재무상태표", "지배주주지분"), 57: ("재무상태표", "비지배지분"), 567: ("재무상태표", "건설중인자산"),
    62: ("손익계산서", "매출액"), 63: ("손익계산서", "매출원가"), 65: ("손익계산서", "판매비와관리비"),
    67: ("손익계산서", "금융수익"), 68: ("손익계산서", "금융비용"), 69: ("손익계산서", "지분법손익"),
    71: ("손익계산서", "세전이익"), 72: ("손익계산서", "법인세비용"), 74: ("손익계산서", "지배주주순이익"),
    75: ("손익계산서", "이자비용"),
    77: ("현금흐름표", "유형감가상각비"), 78: ("현금흐름표", "무형자산상각비"), 79: ("현금흐름표", "영업활동현금흐름"),
    80: ("현금흐름표", "유형자산취득"), 81: ("현금흐름표", "무형자산취득"), 82: ("현금흐름표", "투자활동현금흐름"),
    83: ("현금흐름표", "재무활동현금흐름"),
    86: ("매출구분실적", "1"), 87: ("매출구분실적", "2"), 88: ("매출구분실적", "3"), 89: ("매출구분실적", "4"),
    90: ("매출구분실적", "5"), 91: ("매출구분실적", "6"),
    95: ("주식및주가", "발행주식수"), 96: ("주식및주가", "자기주식수"), 99: ("주식및주가", "기말종가"),
}
# 공시 소계 번호 → 설계도 칸. 사전컴파일은 이 소계로 기타 줄(15 · 31 · 53)을 잔여로 맞춘다
소계칸 = {16: "유동자산합계", 32: "비유동자산합계", 33: "자산총계", 44: "유동부채합계", 54: "비유동부채합계"}
필수칸 = (("재무상태표", "지배주주지분"), ("손익계산서", "매출액"), ("손익계산서", "매출원가"), ("손익계산서", "판매비와관리비"),
        ("손익계산서", "세전이익"), ("손익계산서", "법인세비용"), ("현금흐름표", "영업활동현금흐름"), ("현금흐름표", "유형자산취득"),
        ("현금흐름표", "투자활동현금흐름"), ("현금흐름표", "재무활동현금흐름"))


class 멈춤(Exception):
    pass


def _읽기(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _수(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def 축가정(bp, a2):
    """설계도 회사 칸으로 기간 축을 세울 최소 가정(메타 · 기간)."""
    회 = bp.get("회사") if isinstance(bp.get("회사"), dict) else {}
    for k in ("평가기준일", "금액단위", "주당단위", "환산배율"):
        if 회.get(k) in (None, ""):
            raise 멈춤("설계도 회사.%s 가 없다" % k)
    실 = (bp.get("실적") or {}).get("기간") if isinstance(bp.get("실적"), dict) else None
    if isinstance(실, list) and 실:
        n = sum(1 for p in 실 if ("%s" % p).startswith("FY") and ("%s" % p).endswith("A"))
    elif isinstance(a2.get("열이름"), list):
        n = sum(1 for x in a2["열이름"] if ("%s" % x).startswith("FY"))
    else:
        n = len(a2.get("잔액일") or [])
        F = ("%s" % (회.get("재무기준일") or "")).strip()
        if F and int(F[5:7]) != int(회.get("결산월", 12)):
            n -= 1
    if n < 1:
        raise 멈춤("A2 에 회계연도 실적 열이 없다(열이름 FY···· · 잔액일)")
    메 = {k: 회.get(k) for k in ("평가기준일", "재무기준일", "금액단위", "주당단위", "환산배율", "표시통화")}
    return {"메타": 메, "기간": {"결산월": int(회.get("결산월", 12)), "실적연도수": n,
                               "상세추정연수": int(bp.get("예측연수") or 5), "수렴연수": 0}}


def 모으기(bp, a2, a2경로):
    """→ (기간 ID 목록, {(표, 칸): {기간: 값}}, 알림 [글])."""
    from 기간축 import 기간축, 기간축오류                    # noqa: PLC0415
    g = 축가정(bp, a2)
    F = 채.재무날(g)
    a2날 = 채.A2기준(a2)
    if not a2날 or not F or a2날 != F:
        raise 멈춤("A2 재무기준일 %s 와 설계도 재무기준일 %s 가 다르다(또는 비었다)" % (a2날 or "없음", F or "없음"))
    try:
        축 = 기간축(g)
    except 기간축오류 as e:
        raise 멈춤("설계도 회사 칸으로 기간 축을 세우지 못했다: %s" % e)
    기간 = [축.ID[i] for i in 축.실적]
    열 = 채.A2열대응(g, a2)
    if not 열:
        raise 멈춤("A2 열을 설계도 기간 축(%s)에 하나도 맞추지 못했다(열이름 · 잔액일)" % " · ".join(기간))
    알림 = []
    빠진 = [p for p in 기간 if p not in 열]
    if 빠진:
        알림.append("A2 에 없는 실적 열: %s(그 열은 옮기지 않는다)" % " · ".join(빠진))
    단위글, 어디 = 붓.A2단위(a2, a2경로)
    배, 단위말 = 붓.배율들(g, 단위글)
    알림.append("단위: %s (%s)" % (단위말, 어디))
    원 = a2.get("원천") or {}
    낸 = {}

    def 넣기(표칸, p, v):
        낸.setdefault(표칸, {})[p] = round(v, 6)

    for 번호, 표칸 in 대응.items():
        벌 = 원.get("%d" % 번호)
        if not isinstance(벌, list):
            continue
        종 = "주" if 번호 in (95, 96) else "주당" if 번호 == 99 else "금액"
        for p, i in 열.items():
            v = _수(벌[i]) if i < len(벌) else None
            if v is not None:
                넣기(표칸, p, v * 배[종])
    for 번호, 칸 in 소계칸.items():
        for p, i in 열.items():
            v = 붓.공시소계(a2, 번호, i)
            if v is not None:
                넣기(("재무상태표", 칸), p, v * 배["금액"])
    빈필수 = ["%s.%s" % k for k in 필수칸 if not 낸.get(k)]
    if 빈필수:
        raise 멈춤("A2 에 사전컴파일이 꼭 읽는 줄이 없다: %s" % " · ".join(빈필수))
    return 기간, 낸, 알림


# ─────────────────────── A2 에 없는 매출 구분 실적 · 주식 줄 · 기말 종가를 이미 받아 둔 공시 원천에서(빈칸만)
# 매출 구분: 회차 `_raw/**/<접수번호>.txt`(dart_fetch 원문) 연결 주석 「품목별 구분」 표. 표 읽기는 `표현실현.품목표` 를 그대로 쓴다.
#   FY 열은 그해 사업보고서 당기 표, 없으면 다음 해 사업보고서 전기 표. 누계 열은 그 분기 · 반기 보고서 당기 누적 표.
#   표 합계가 그 열 손익 매출액(A2)과 같고 품목 합이 표 합계와 같은 표만 쓴다(별도 표 · 다른 표를 고르지 않는다)
# 주식 줄: `dart_shares.py` 캐시 `_raw/peers/shares/<고유번호>_<해>_<보고서>.json`(주식총수현황). 결산일(stlm_dt)이 열 끝날과 같은 응답만
# 기말 종가: `naver_price.py` 일봉 `_raw/시세 · _raw/peers` 의 sise_<종목코드>_day_<부터>_<까지>.json. 열 끝날 이하 마지막 거래일 종가
# 못 찾은 칸은 비워 두고 까닭을 「근거 없음」 으로 적는다. 받지 않는다(네트워크 없음)
보고서코드 = {3: "11013", 6: "11012", 9: "11014", 12: "11011"}


def _원문들(뿌리):
    """회차 `_raw` 아래 dart_fetch 원문. 돌려줌 {접수번호: txt 경로}(같은 접수번호면 큰 파일)."""
    import glob                                                   # noqa: PLC0415
    낸 = {}
    for p in glob.glob(os.path.join(뿌리, "**", "*.txt"), recursive=True):
        k = os.path.basename(p)[:-4].split("_")[0]
        if len(k) == 14 and k.isdigit() and (k not in 낸 or os.path.getsize(p) > os.path.getsize(낸[k])):
            낸[k] = p
    return 낸


def _보고서들(뿌리, 결산월):
    """`_raw/dart_제출이력.json` 의 정기보고서. 돌려줌 {(회계연도, 1Q|H|3Q|FY): [접수번호 …](늦은 것 먼저)}."""
    import 표현실현 as 표현                                       # noqa: PLC0415
    d = _읽기(os.path.join(뿌리, "dart_제출이력.json"))
    낸 = {}
    for r in (d.get("list") or []) if isinstance(d, dict) else []:
        k = 표현.보고종류(r.get("report_nm"), 결산월)
        if k and r.get("rcept_no"):
            낸.setdefault(k, []).append(r["rcept_no"])
    return {k: sorted(v, reverse=True) for k, v in 낸.items()}


def _품목표들(글, 이름들):
    """원문 글 안 품목별 표 후보. 돌려줌 [(앞 꼬리표, 단위 배(원), 꼴수, 표현실현.품목표 결과)]. 품목 합이 표 합계와 같은 것만."""
    import itertools                                              # noqa: PLC0415
    import re                                                     # noqa: PLC0415
    import 도착점가드 as 가드                                       # noqa: PLC0415
    import 표현실현 as 표현                                       # noqa: PLC0415
    t = 표현.정규(글)
    낸 = []
    차례들 = [list(이름들)] + ([list(x) for x in itertools.permutations(이름들)][1:] if len(이름들) <= 4 else [])
    for 차례 in 차례들:
        for m in re.finditer(r"\s+".join(re.escape(x) for x in 차례), t):
            앞 = t[max(0, m.start() - 160):m.start()]
            u = re.findall(r"단위\s*:\s*([^)\s]+)", 앞)
            풀 = 가드.단위풀기(u[-1]) if u else None
            if not 풀 or 풀[0] != "KRW":
                continue
            꼬 = re.findall(r"(당기|전기|당분기|전분기|당반기|전반기)", 앞)
            for 꼴수 in (1, 2):
                v = 표현.품목표(t[m.start():m.start() + 900], 차례, 꼴수)
                if v and v[5] == 0:
                    낸.append((꼬[-1] if 꼬 else "", 풀[1], 꼴수, v))
        if 낸:
            break
    return 낸


_주식표앞글 = re.compile(r"당\s*(?:분기|반기)?\s*말|당\s*기\s*말")


def _원문주식수(뿌리, c, 결산월):
    """그 기간(열 c) 정기보고서 원문 XML 의 자본금 주석 「주식에 대한 공시」 표에서 보통주 (발행주식수, 자기주식수, 근거 글).
    발행 = 「발행주식수」 줄, 자기주식 = 발행 − 「기말 유통주식수」 줄(13번 97 = 95 − 96 식). 당기 말 표만 읽는다(전기 말 표는 앞글로 거른다).
    연결 주석 표를 먼저 본다. 표 · 줄 · 보통주 열을 못 찾거나 수를 못 읽으면 None(값을 짓지 않는다)."""
    import 공시표                                                 # noqa: PLC0415
    종 = "FY" if c.종류 == "FY실적" else {3: "1Q", 6: "H", 9: "3Q"}.get(c.개월)
    if not 종:
        return None
    원문 = _원문들(뿌리)
    for 접수 in _보고서들(뿌리, 결산월).get((c.회계연도, 종)) or []:
        x = 공시표.곁XML(원문.get(접수))
        문 = 공시표.읽기(x) if x else None
        if not 문:
            continue
        표들 = sorted(공시표.찾기(문, r"주식에\s*대한\s*공시|자본금|주식"), key=lambda t: t["연결"] is not True)
        for 표 in 표들:
            if not _주식표앞글.search((표.get("앞글") or [""])[-1]):       # 표 바로 앞 글이 당기 말(당분기말 · 당반기말 · 당기말)
                continue
            열 = 공시표.열찾기(표, r"^보통주")
            if 열 is None:
                continue
            발 = 유 = None
            for 이름, _칸, i in 공시표.줄들(표, 1):
                이 = 공시표.표준(이름)
                if 발 is None and re.search(r"발행주식수", 이) and "발행할" not in 이:
                    발 = 공시표.수(표["격자"][i][열])
                elif 유 is None and re.search(r"기말\s*유통주식수", 이):
                    유 = 공시표.수(표["격자"][i][열])
            if 발 and 유 is not None and 0 <= 유 <= 발:
                return 발, 발 - 유, "접수 %s 원문 %s 주석 「주식에 대한 공시」 표(%s · 보통주 · 자기주식 = 발행 − 기말 유통)" % (
                    접수, "연결" if 표["연결"] else "별도", (표.get("앞글") or [""])[-1])
    return None


def 공시원천값(뿌리, 열들, 구분, 매출액원, 금액배, 주당배):
    """받아 둔 공시 원천에서 읽는다. 돌려줌 (값 {(표, 칸): {열: 값}}, 근거 {(표, 칸): {열: 글}}, 없음 {(표, 칸): {열: 까닭}}).
    뿌리 = 회차 `_raw` · 열들 = 기간축 실적 열 · 구분 = [(번호, 이름)] · 매출액원 = {열: 손익 매출액(원)} ·
    금액배 · 주당배 = 원을 금액단위 · 주당단위로 옮기는 배(원화가 아니면 None. 그 칸은 옮기지 않는다)."""
    import datetime                                               # noqa: PLC0415
    import glob                                                   # noqa: PLC0415
    import dart_shares                                            # noqa: PLC0415
    값, 근거, 없음 = {}, {}, {}

    def 둠(표칸, p, v, 글):
        값.setdefault(표칸, {})[p] = round(v, 6)
        근거.setdefault(표칸, {})[p] = 글

    def 못(표칸, p, 글):
        없음.setdefault(표칸, {})[p] = 글
    개황 = _읽기(os.path.join(뿌리, "dart_기업개황.json"))
    개황 = 개황 if isinstance(개황, dict) else {}
    try:
        결산월 = int(("%s" % (개황.get("acc_mt") or "12")).strip())
    except ValueError:
        결산월 = 12
    # ① 매출 구분
    if 구분 and 금액배:
        원문 = _원문들(뿌리)
        보고 = _보고서들(뿌리, 결산월)
        이름들 = [이름 for _, 이름 in 구분]
        읽은 = {}

        def 표들(접수):
            if 접수 not in 읽은:
                try:
                    읽은[접수] = _품목표들(io.open(원문[접수], encoding="utf-8").read(), 이름들) if 접수 in 원문 else []
                except (OSError, UnicodeDecodeError):
                    읽은[접수] = []
            return 읽은[접수]
        for c in 열들:
            p = c.ID
            칸들 = [("매출구분실적", "%d" % n) for n, _ in 구분]
            if c.종류 == "FY실적":
                찾기 = [((c.회계연도, "FY"), ("당기",), 1, "사업보고서 당기"), ((c.회계연도 + 1, "FY"), ("전기",), 1, "다음 해 사업보고서 전기")]
            else:
                종 = {3: "1Q", 6: "H", 9: "3Q"}.get(c.개월)
                찾기 = [((c.회계연도, 종), ("당분기", "당반기", "당기"), 1 if c.개월 == 3 else 2, "%d개월 보고서 당기 누적" % c.개월)] if 종 else []
            맞 = None
            매 = 매출액원.get(p)
            for k, 꼬들, 꼴수, 말 in 찾기:
                for 접수 in 보고.get(k) or []:
                    for 꼬, 배, n, v in 표들(접수):
                        합, 품 = (v[3], v[1]) if n == 2 else (v[2], v[0])
                        if 꼬 in 꼬들 and n == 꼴수 and 합 is not None and 품 and 매 is not None and abs(합 * 배 - 매) <= 배:
                            맞 = (접수, 배, 품, 말)
                            break
                    if 맞:
                        break
                if 맞:
                    break
            if not 맞:
                for 표칸 in 칸들:
                    못(표칸, p, "근거 없음(받아 둔 원문에서 합계가 손익 매출액과 같은 「품목별 구분」 표를 못 찾음)")
                continue
            접수, 배, 품, 말 = 맞
            for (n, 이름), 표칸 in zip(구분, 칸들):
                둠(표칸, p, 품[이름] * 배 * 금액배, "접수 %s %s" % (접수, 말))
    # ② 주식 줄
    corp = ("%s" % (개황.get("corp_code") or "")).strip()
    for c in 열들:
        p = c.ID
        끝 = c.종료일.isoformat() if isinstance(c.종료일, datetime.date) else ""
        r = 보고서코드.get(12 if c.종류 == "FY실적" else c.개월)
        행 = None
        if corp and r and 끝:
            for 해 in (c.종료일.year, c.종료일.year - 1):
                j = _읽기(os.path.join(뿌리, "peers", "shares", "%s_%s_%s.json" % (corp, 해, r)))
                row = dart_shares.보통주행(j) if isinstance(j, dict) else None
                if row and ("%s" % (row.get("stlm_dt") or ""))[:10] == 끝:
                    행 = row
                    break
        if not 행:
            원 = _원문주식수(뿌리, c, 결산월)                       # 주식총수현황이 비면(분기보고서에서 잦다) 그 기간 보고서 원문 주석 표
            if 원:
                for 칸, v in (("발행주식수", 원[0]), ("자기주식수", 원[1])):
                    둠(("주식및주가", 칸), p, float(v), 원[2])
                continue
            for 칸 in ("발행주식수", "자기주식수"):
                못(("주식및주가", 칸), p, "근거 없음(_raw/peers/shares 에 결산일 %s 주식총수현황 캐시가 없고 그 기간 보고서 원문 주석에서 "
                                           "「주식에 대한 공시」 표를 못 찾음)" % (끝 or "-"))
            continue
        for 칸, 키 in (("발행주식수", "istc_totqy"), ("자기주식수", "tesstk_co")):
            n = dart_shares._num(행.get(키))
            if n is None and ("%s" % 행.get(키)).strip() == "-":
                n = 0                                             # 자기주식이 없으면 「-」(dart_shares 와 같은 읽기)
            if n is None:
                못(("주식및주가", 칸), p, "근거 없음(주식총수현황 %s 칸을 못 읽음)" % 키)
            else:
                둠(("주식및주가", 칸), p, float(n), "접수 %s" % 행.get("rcept_no"))
    # ③ 기말 종가
    종목 = ("%s" % (개황.get("stock_code") or "")).strip()
    파일 = []
    if 종목 and 주당배:
        for f in glob.glob(os.path.join(뿌리, "시세", "sise_%s_day_*.json" % 종목)) + glob.glob(os.path.join(뿌리, "peers", "sise_%s_day_*.json" % 종목)):
            조 = os.path.basename(f)[:-5].split("_")
            if len(조) >= 5 and 조[-2].isdigit() and 조[-1].isdigit():
                파일.append((조[-2], 조[-1], f))
    for c in 열들:
        p = c.ID
        끝 = c.종료일.strftime("%Y%m%d") if isinstance(c.종료일, datetime.date) else ""
        맞 = None
        for 부터, 까지, f in sorted(파일, key=lambda x: x[1], reverse=True):
            if 끝 and 부터 <= 끝 <= 까지:
                줄 = [x for x in (_읽기(f) or []) if isinstance(x, list) and len(x) >= 2 and "%s" % x[0] <= 끝 and _수(x[1]) is not None]
                if 줄:
                    맞 = (줄[-1], f)
                    break
        if not 맞:
            if 주당배:
                못(("주식및주가", "기말종가"), p, "근거 없음(_raw/시세 · _raw/peers 에 %s 를 담은 일봉 파일이 없음)" % (끝 or "끝날"))
            continue
        (날, v), f = 맞[0][:2], 맞[1]
        둠(("주식및주가", "기말종가"), p, v * 주당배, "%s 일봉 %s" % (os.path.basename(f), 날))
    return 값, 근거, 없음


def 원화배(회):
    """설계도 회사 칸에서 (원을 금액단위로 옮기는 배, 원을 주당단위로 옮기는 배). 원화가 아니면 None."""
    import 도착점가드 as 가드                                       # noqa: PLC0415
    금 = 가드.단위풀기(회.get("금액단위"))
    주 = 가드.단위풀기(회.get("주당단위"))
    return (1.0 / 금[1] if 금 and 금[0] == "KRW" else None), (1.0 / 주[1] if 주 and 주[0] == "KRW" else None)


def 보충(bp, a2, a2경로, 기간, 낸):
    """A2 가 채우지 않은 매출 구분 · 주식 · 종가 칸을 공시 원천에서 찾는다. 돌려줌 (보충 {(표, 칸): {열: 값}}, 근거, 근거 없음). 낸 은 건드리지 않는다."""
    from 기간축 import 기간축                                      # noqa: PLC0415
    회 = bp.get("회사") if isinstance(bp.get("회사"), dict) else {}
    축 = 기간축(축가정(bp, a2))
    금액배, 주당배 = 원화배(회)
    매 = 낸.get(("손익계산서", "매출액")) or {}
    매출액원 = {p: _수(v) / 금액배 for p, v in 매.items() if 금액배 and _수(v) is not None}
    구분 = [(s["번호"], "%s" % s["이름"]) for s in (bp.get("매출구분") or [])
          if isinstance(s, dict) and isinstance(s.get("번호"), int) and s.get("이름")]
    뿌리 = os.path.dirname(os.path.abspath(a2경로))
    값, 근거, 없음 = 공시원천값(뿌리, [축.열[i] for i in 축.실적], 구분, 매출액원, 금액배, 주당배)
    보, 근, 없 = {}, {}, {}
    for 표칸, d in 값.items():
        for p, v in d.items():
            if p in 기간 and p not in (낸.get(표칸) or {}):
                보.setdefault(표칸, {})[p] = v
                근.setdefault(표칸, {})[p] = 근거[표칸][p]
    for 표칸, d in 없음.items():
        for p, 글 in d.items():
            if p in 기간 and p not in (낸.get(표칸) or {}):
                없.setdefault(표칸, {})[p] = 글
    return 보, 근, 없


def 합치기(bp, 기간, 낸, 덮기=False):
    """설계도 실적에 넣을 계획 → (바꿈 [(표, 칸, 기간, 옛, 새)], 차이 [...], 같음 수, 기간바꿈 글 · None)."""
    실 = bp.get("실적") if isinstance(bp.get("실적"), dict) else {}
    옛기간 = 실.get("기간")
    기간바꿈 = None
    if 옛기간 and list(옛기간) != list(기간):
        if not 덮기:
            raise 멈춤("설계도 실적.기간 %s 가 기간 축 %s 와 다르다. 회사 칸(재무기준일 · 결산월)을 보거나 --덮기" % (옛기간, 기간))
        기간바꿈 = "실적.기간 %s → %s" % (옛기간, 기간)
    elif not 옛기간:
        기간바꿈 = "실적.기간 → %s" % 기간
    바꿈, 차이, 같음 = [], [], 0
    for (표, 칸), 값 in sorted(낸.items()):
        있 = ((실.get(표) or {}).get(칸)) if isinstance(실.get(표), dict) else None
        있 = 있 if isinstance(있, dict) else {}
        for p, 새 in 값.items():
            옛 = _수(있.get(p))
            if 옛 is None:
                바꿈.append((표, 칸, p, 있.get(p), 새))
            elif abs(옛 - 새) <= max(1e-6, 1e-9 * max(abs(옛), abs(새))):
                같음 += 1
            else:
                차이.append((표, 칸, p, 옛, 새))
                if 덮기:
                    바꿈.append((표, 칸, p, 옛, 새))
    return 바꿈, 차이, 같음, 기간바꿈


def 보충칸(bp, 보):
    """보충 값 가운데 설계도에 값이 없는 칸만 [(표, 칸, 기간, 옛, 새)] 로 낸다. 값이 있는 칸은 건드리지 않고 견주지도 않는다."""
    실 = bp.get("실적") if isinstance(bp.get("실적"), dict) else {}
    낸 = []
    for (표, 칸), 값 in sorted(보.items()):
        있 = ((실.get(표) or {}).get(칸)) if isinstance(실.get(표), dict) else None
        있 = 있 if isinstance(있, dict) else {}
        for p, 새 in 값.items():
            if _수(있.get(p)) is None:
                낸.append((표, 칸, p, 있.get(p), 새))
    return 낸


# 보충 근거 글을 적는 칸: 사전컴파일이 13번 근거로 읽는 주식 출처 칸(`사전컴파일.py` sh_cite · tr_cite · px_cite)과 매출 구분 출처 글. 비어 있을 때만 적는다
출처칸 = {("주식및주가", "발행주식수"): (("주식및주가", "주식출처"), "주식총수현황 보통주 발행주식총수"),
        ("주식및주가", "자기주식수"): (("주식및주가", "자기주식출처"), "주식총수현황 보통주 자기주식수"),
        ("주식및주가", "기말종가"): (("주식및주가", "종가출처"), "기말 종가(열 끝날 이하 마지막 거래일)")}


def 적용(bp, 기간, 바꿈, a2경로, 보근거=None, 근거없음=None):
    실 = bp.setdefault("실적", {})
    실["기간"] = list(기간)
    for 표, 칸, p, _옛, 새 in 바꿈:
        실.setdefault(표, {}).setdefault(칸, {})[p] = 새
    실["실적출처"] = "A2 보정본 %s 을 설계도실적.py 로 옮김(원천 번호 대응 · 단위 환산)" % os.path.basename(a2경로)
    글들, 머리 = {}, {}
    for 표, 칸, p, _옛, _새 in 바꿈:
        글 = ((보근거 or {}).get((표, 칸)) or {}).get(p)
        자리, 말 = 출처칸.get((표, 칸), ((("실적", "매출구분실적출처"), "연결 주석 「품목별 구분」 표") if 표 == "매출구분실적" else (None, None)))
        if 글 and 자리:
            머리[자리] = 말
            줄 = "%s %s" % (p, 글)
            if 줄 not in 글들.setdefault(자리, []):
                글들[자리].append(줄)
    for 자리, 줄 in 글들.items():
        곳, 칸 = 자리
        d = 실 if 곳 == "실적" else 실.setdefault(곳, {})
        if not d.get(칸):
            d[칸] = "%s · %s" % (머리[자리], " · ".join(줄))
    남 = {}
    for (표, 칸), d in (근거없음 or {}).items():
        for p, 글 in d.items():
            if _수(((실.get(표) or {}).get(칸) or {}).get(p) if isinstance((실.get(표) or {}).get(칸), dict) else None) is None:
                남.setdefault("%s.%s" % (표, 칸), {})[p] = 글
    if 남:
        실["실적근거없음"] = 남
    elif "실적근거없음" in 실:
        del 실["실적근거없음"]


def 돌리기(설계도경로, 원천경로=None, 확인=False, 덮기=False, 쓰기=print):
    bp = _읽기(설계도경로)
    if not isinstance(bp, dict):
        쓰기("설계도를 못 읽었다: %s" % 설계도경로)
        return 입력오류
    원천경로 = 원천경로 or os.path.join(os.path.dirname(os.path.abspath(설계도경로)), "_raw", "원천_조립.json")
    a2 = _읽기(원천경로)
    if not isinstance(a2, dict) or not isinstance(a2.get("원천"), dict):
        쓰기("원천 조립을 못 읽었다: %s" % 원천경로)
        return 입력오류
    try:
        기간, 낸, 알림 = 모으기(bp, a2, 원천경로)
        바꿈, 차이, 같음, 기간바꿈 = 합치기(bp, 기간, 낸, 덮기)
        보, 보근거, 근거없음 = 보충(bp, a2, 원천경로, 기간, 낸)
        바꿈 += 보충칸(bp, 보)
    except (멈춤, 붓.멈춤) as e:
        쓰기("멈춤: %s" % e)
        return 입력오류
    쓰기("설계도실적: %s 에서 %s 의 실적 칸으로" % (원천경로, 설계도경로))
    쓰기("  기간: %s" % " · ".join(기간))
    for x in 알림:
        쓰기("  " + x)
    if 기간바꿈:
        쓰기("  " + 기간바꿈)
    셈 = {}
    for 표, *_ in 바꿈:
        셈[표] = 셈.get(표, 0) + 1
    쓰기("  옮길 칸: %s · 이미 같음 %d · 차이 %d" % (" · ".join("%s %d" % kv for kv in sorted(셈.items())) or "0", 같음, len(차이)))
    for 표, 칸, p, 옛, 새 in 차이:
        쓰기("  차이 %s.%s %s: 설계도 %s · A2 %s%s" % (표, 칸, p, 붓._쉼(옛), 붓._쉼(새), " (덮음)" if 덮기 else ""))
    보칸 = {(표, 칸, p) for 표, 칸, p, _옛, _새 in 바꿈 if p in (보.get((표, 칸)) or {})}
    for 표, 칸, p in sorted(보칸):
        쓰기("  공시 원천 %s.%s %s: %s" % (표, 칸, p, 보근거[(표, 칸)][p]))
    실 = bp.get("실적") if isinstance(bp.get("실적"), dict) else {}
    for (표, 칸), d in sorted(근거없음.items()):
        for p, 글 in sorted(d.items()):
            있 = ((실.get(표) or {}).get(칸)) if isinstance(실.get(표), dict) else None
            if _수((있 or {}).get(p) if isinstance(있, dict) else None) is None:
                쓰기("  빈칸 %s.%s %s: %s" % (표, 칸, p, 글))
    if 확인:
        쓰기("확인만 했다(쓰지 않음).")
        return 발견 if (바꿈 or 차이 or 기간바꿈) else 통과
    if 바꿈 or 기간바꿈:
        적용(bp, 기간, 바꿈, 원천경로, 보근거, 근거없음)
        임시 = 설계도경로 + ".쓰는중"
        io.open(임시, "w", encoding="utf-8").write(json.dumps(bp, ensure_ascii=False, indent=1))
        os.replace(임시, 설계도경로)
        쓰기("적었다: %s (%d칸)" % (설계도경로, len(바꿈)))
    else:
        쓰기("옮길 칸이 없다.")
    if 차이 and not 덮기:
        쓰기("차이 %d칸은 덮지 않았다. 원문으로 어느 쪽이 맞는지 보고, A2 가 맞으면 --덮기" % len(차이))
        return 발견
    return 통과


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="A2 원천 조립을 설계도 실적 칸으로 옮긴다")
    ap.add_argument("--설계도", required=True, help="설계도 JSON")
    ap.add_argument("--원천", default=None, help="A2 원천 조립(기본: 설계도 곁 _raw/원천_조립.json)")
    ap.add_argument("--확인", action="store_true", help="쓰지 않고 옮길 칸 · 차이만 보인다")
    ap.add_argument("--덮기", action="store_true", help="설계도에 적힌 값이 A2 와 달라도 A2 로 덮는다")
    a = ap.parse_args(argv)
    return 돌리기(a.설계도, a.원천, a.확인, a.덮기)


if __name__ == "__main__":
    sys.exit(main())
