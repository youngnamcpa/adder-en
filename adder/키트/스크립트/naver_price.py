# -*- coding: utf-8 -*-
"""국내 시세 받기. 결과는 _raw/peers/ 에 캐시한다(파일 이름은 옛 것을 둔다. 부르는 쪽과 문서가 이 이름을 쓴다).

- **공식 창구(`시세창구.py`)에서 받는다(2026-11-29).** 국내 종목은 공공데이터포털 주식시세(권리 사건 조정),
  국내 지수(KOSPI · KOSDAQ)는 한국은행 경제통계다. 종전 창구(네이버 `api.finance.naver.com` · `api.stock.naver.com`)는
  robots.txt 가 자동 접근을 금지해 쓰지 않는다(이력. 2026-12-05 에 남은 네이버 길을 끊었다).
- **회귀 창 사양은 5년 주간이다(2026-10-16 결정, `--창년` 으로 바꾼다).**
  기대 주 수 = 52 × 창년 + 1(5년 261주). `--부터` 를 비우면 창의 끝(`--까지`, 없으면 오늘)에서 창년만큼 앞부터 받는다.
- 주봉의 날짜는 그 주의 마지막 거래일이다. 값은 권리 사건(분할 · 무상증자)을 조정한 종가다.
- **미국 · 해외 종목의 주봉은 이 도구가 받지 않는다.** `sec_주봉.py`(공식 창구 Alpha Vantage)를 쓴다.
  `--일봉` 을 `--domestic` 없이 주면 미국 종목 일봉을 같은 공식 창구에서 받는다(무료 키는 최근 100거래일. 미조정 종가).
  해외 지수와 미국 밖 종목은 무료 공식 창구가 없다. 시세 파일을 사람이 넣는다.
- 캐시가 있으면 재조회하지 않는다. 다시 받으려면 캐시 파일을 지운다.

사용:
    python 스크립트/naver_price.py --ticker 005930 --domestic   # 국내 종목 주봉(오늘까지 창년)
    python 스크립트/naver_price.py --ticker KOSPI --domestic --index  # 국내 지수 (KOSPI · KOSDAQ)
    python 스크립트/naver_price.py --ticker 011230 --domestic --부터 20230601 --까지 20260703
    python 스크립트/naver_price.py --ticker 011230 --domestic --부터 20260620 --까지 20260701 --일봉
    python 스크립트/naver_price.py --ticker MO --일봉 --날짜 20260630    # 미국 일봉. 기준일(또는 그 앞 마지막 거래일) 종가

- **날짜 둘(2026-10-25 · `기준일.py`). 시장 쪽 도구다.** `--날짜`(종가) · `--까지`(회귀 창 끝)는 **평가기준일 T**(분석일)다.
  재무기준일(최근 공시 분기말)로 자르지 않는다. `--가정` 을 주면 비운 `--날짜`(일봉) · `--까지`(기간 지정)를 가정의 평가기준일로 채운다.
- **미국 일봉(2026-10-23 · 창구는 2026-12-05 에 공식 창구로 옮겼다).** 평가기준일 종가를 받는 용도다.
  `--부터/--까지` 는 받은 뒤 잘라 쓴다.
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEERDIR = os.path.join(ROOT, "_raw", "peers")
os.makedirs(PEERDIR, exist_ok=True)
안쓰는출처 = ("이 출처(네이버 금융 시세 창구)는 쓰지 않는다. 대안: 국내는 `naver_price.py --domestic`(공식 창구), "
          "미국 주봉은 `sec_주봉.py`, 미국 평가기준일 종가는 `peer_기준일종가.py`. 공식 창구가 없는 시장은 시세 파일을 사람이 넣는다")


def resolve_code(tic: str):
    """옛 해외 종목코드 해석(네이버 reutersCode). 그 창구를 쓰지 않으므로 받지 않고 멈춘다. 미국 종목은 티커 그대로 공식 창구에 넣는다."""
    raise RuntimeError(안쓰는출처)


def _창년앞(까지: str, 창년: int) -> str:
    d = datetime.date(int(까지[:4]), int(까지[4:6]), int(까지[6:8]))
    try:
        앞 = d.replace(year=d.year - 창년)
    except ValueError:                                   # 2월 29일
        앞 = d.replace(year=d.year - 창년, day=28)
    return (앞 - datetime.timedelta(days=7)).strftime("%Y%m%d")


def weekly(code: str, domestic: bool = False, index: bool = False, 창년: int = 5, 까지: str | None = None):
    """주봉 (날짜, 종가) 목록. 국내만 공식 창구에서 받는다(`국내기간`). 해외는 받지 않고 대안을 적는다."""
    if not domestic:
        return None, "해외 주봉은 이 도구가 받지 않는다. " + 안쓰는출처
    까지 = (까지 or datetime.date.today().strftime("%Y%m%d")).replace("-", "")
    return 국내기간(code, _창년앞(까지, 창년), 까지, "week")


def 해외일봉(code: str, count: int = 400):
    """미국 종목 일봉 (YYYYMMDD, 종가). 공식 창구(`시세창구.미국일별` · Alpha Vantage · 미조정 종가 · 무료 키는 최근 100거래일).
    캐시가 있으면 그것을 쓴다. 지수와 미국 밖 종목은 무료 공식 창구가 없어 받지 않는다. `count` 는 옛 인자라 읽지 않는다."""
    p = os.path.join(PEERDIR, "dk_%s.json" % code.replace(".", "_"))
    if os.path.exists(p):
        return json.load(io.open(p, encoding="utf-8")), "캐시"
    if code.startswith(".") or code.startswith("^"):
        return None, "지수 %s 의 일봉을 주는 무료 공식 창구가 없다. 지수 시세 파일을 사람이 넣는다" % code
    import 시세창구 as _창                                       # noqa: PLC0415
    try:
        rows, _사건 = _창.미국일별(code, "19990101", datetime.date.today().strftime("%Y%m%d"), 조정=False)
    except _창.키없음 as e:
        return None, "%s" % e
    except _창.받기실패 as e:
        return None, "조회 실패(%s)" % e
    rows = [[d, c] for d, c in rows]
    if rows:
        json.dump(rows, io.open(p, "w", encoding="utf-8"))
        return rows, "신규"
    return None, "조회 실패"


def 국내기간(code: str, 부터: str, 까지: str, 봉: str = "week"):
    """국내 종목 · 지수의 기간 지정 시세(공식 창구). 주봉의 날짜는 그 주의 마지막 거래일이다.
    평가기준일이 주 중간이어도 기준일 뒤 날짜는 들지 않는다(`까지` 에서 끊는다)."""
    key = "%s_%s_%s_%s" % (code.replace(".", "_"), 봉, 부터, 까지)
    p = os.path.join(PEERDIR, "sise_%s.json" % key)
    if os.path.exists(p):
        return json.load(io.open(p, encoding="utf-8")), "캐시"
    # 2026-11-29 — 종전 창구(api.finance.naver.com)는 robots.txt 가 자동 접근을 금지한다. 공식 창구(`시세창구.py`)에서 받는다:
    # 종목 = 공공데이터포털 주식시세(권리 사건 조정) · 지수(KOSPI · KOSDAQ) = 한국은행 경제통계. 주봉의 날짜는 그 주의 마지막 거래일이다.
    import 시세창구 as _창                                       # noqa: PLC0415
    try:
        if code.upper().lstrip(".") in ("KOSPI", "KOSDAQ", "KS11", "KQ11"):
            rows = _창.지수일별(code, 부터, 까지)
        else:
            rows, _사건, _시장 = _창.국내일별(code, 부터, 까지)
    except _창.키없음 as e:
        return None, "%s" % e
    except _창.받기실패 as e:
        return None, "조회 실패(%s)" % e
    if 봉 == "week":
        rows = _창.주봉(rows)
    rows = [[d, c] for d, c in rows]
    if rows:
        json.dump(rows, io.open(p, "w", encoding="utf-8"))
        return rows, "신규"
    return None, "조회 실패"


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="국내 시세(공식 창구 · 시세창구.py) · 미국 일봉(Alpha Vantage)")
    ap.add_argument("--ticker", required=True)
    ap.add_argument("--domestic", action="store_true", help="국내 종목 (6자리 코드)")
    ap.add_argument("--index", action="store_true", help="국내 지수 (KOSPI · KOSDAQ)")
    ap.add_argument("--부터", help="YYYYMMDD. 비우면 창의 끝에서 창년만큼 앞(국내 전용)")
    ap.add_argument("--까지", help="YYYYMMDD. 창의 끝 = 평가기준일 T(재무기준일이 아니다)")
    ap.add_argument("--일봉", action="store_true", help="기간 지정 창구를 일봉으로")
    ap.add_argument("--창년", type=int, default=5, help="회귀 창 사양 해 수(기본 5). 표본 부족 경보의 기준")
    ap.add_argument("--날짜", "--평가기준일", dest="날짜", help="YYYYMMDD. 그날(없으면 그 앞 마지막 거래일)의 종가를 한 줄로 찍는다(평가기준일 T 종가)")
    ap.add_argument("--가정", default=None, help="가정 파일. 비운 --날짜(일봉) · --까지(기간 지정)를 기준일.py 의 평가기준일 T 로")
    a = ap.parse_args()
    if a.가정:
        import 기준일인자 as _기인                              # noqa: PLC0415 — 날짜 둘(2026-10-25): 시장 쪽은 T
        if a.일봉 and not a.날짜:
            a.날짜 = _기인.풀기(None, a.가정, _기인.평가, 모양="ymd")
        if (a.부터 or a.domestic) and not a.까지:
            a.까지 = _기인.풀기(None, a.가정, _기인.평가, 모양="ymd")
    if a.날짜:
        a.날짜 = a.날짜.replace("-", "")                       # 「2026-10-23」 꼴도 받는다(일봉 날짜는 YYYYMMDD)
    기대 = 52 * a.창년 + 1

    if a.일봉 and not a.domestic:                      # 미국 일봉. 받은 뒤 기간을 자른다
        rows, how = 해외일봉(a.ticker)
        if rows is None:
            raise SystemExit("실패: %s. 비슷한 값으로 메우지 말고 보고한다" % how)
        rows = [r for r in rows if (not a.부터 or r[0] >= a.부터) and (not a.까지 or r[0] <= a.까지)]
        if not rows:
            raise SystemExit("받은 일봉에 그 기간이 없다. 무료 키의 일별 시세는 최근 100거래일뿐이다. 비슷한 값으로 메우지 말고 보고한다")
        print("%s 일봉 %d개 (%s ~ %s) [%s] 저장: _raw/peers/dk_%s.json" % (a.ticker, len(rows), rows[0][0], rows[-1][0], how, a.ticker.replace(".", "_")))
        if a.날짜:
            앞 = [r for r in rows if r[0] <= a.날짜]
            if not 앞:
                raise SystemExit("%s 이전 일봉이 없다. 비슷한 값으로 메우지 말고 보고한다" % a.날짜)
            print("종가 %s %s%s" % (앞[-1][0], 앞[-1][1], "" if 앞[-1][0] == a.날짜 else "(그날 거래가 없어 앞 마지막 거래일)"))
        return
    if not a.domestic:
        raise SystemExit("해외 주봉은 이 도구가 받지 않는다. " + 안쓰는출처)
    if a.까지:
        a.까지 = a.까지.replace("-", "")
    if not a.부터:
        a.까지 = a.까지 or datetime.date.today().strftime("%Y%m%d")
        a.부터 = _창년앞(a.까지, a.창년)
    rows, how = 국내기간(a.ticker, a.부터, a.까지 or a.부터,
                      "day" if a.일봉 else "week")
    if rows is None:
        raise SystemExit("실패: %s. 비슷한 값으로 메우지 말고 보고한다" % how)
    print("%s %s %d개 (%s ~ %s) [%s]"
          % (a.ticker, "일봉" if a.일봉 else "주봉", len(rows),
             rows[0][0], rows[-1][0], how))
    if not a.일봉 and len(rows) < 기대 - 7:
        print("표본 %d주 < 사양 %d주(%d년). 기간 · 상장 이력을 확인하고 실제 표본 수를 근거 칸에 적는다"
              % (len(rows), 기대, a.창년))


if __name__ == "__main__":
    main()
