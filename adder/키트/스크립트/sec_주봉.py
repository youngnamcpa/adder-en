# -*- coding: utf-8 -*-
"""미국·해외 주봉을 회귀 창 전체(`--창년`, 기본 5년)로 받는다 (HWO-53) — 110개 상한을 푼다.

**회귀 창 기본 5년 주간(2026-10-16 결정).** 옛 기본은 3년(365×3+14일)이었다. 창년은 인자다.
기대 주 수 = 52 × 창년 + 1(5년이면 261주). 그보다 적으면 상장 이력 · 창구 결손이다 — 표본 수를 그대로 적는다.

**병목 실측:** 종전 창구(naver 해외 주봉)는 **110개 상한**이라 3년(157주)도 못 채웠다.
표본 110이면 잔차상관 잡음 문턱이 2/√110 = 0.191 로 올라가 컷이 무뎌지고,
베타 회귀도 국내(160주)보다 짧은 창에서 돌았다 — 속도가 아니라 **표본의 병목**이다.

**처방(2026-11-29 부터):** 공식 창구(`시세창구.py` · Alpha Vantage `TIME_SERIES_WEEKLY` · 분할 조정)가 1999년부터의 주봉을 준다.
종전 처방(Yahoo chart API)은 robots.txt 가 자동 접근을 금지해 뺐다(이력). 미국 밖 상장 종목과 지수는 무료 공식 창구가 없다.
S&P 500(^GSPC)은 그것을 따르는 상장지수펀드(SPY)로 대신 받는다. **가격 수익률이 기본이다(2026-10-17 S7-16. 「로그 · 가격 수익률로
통일(배당 미포함)」).** 지수(^GSPC · 그 나라 넓은 지수)는 가격 지수라 종목도 가격(분할만 조정된 `close`)으로 맞춘다 — 종목만 배당 포함
수정주가(adjclose)를 쓰면 종목은 총수익 · 지수는 가격이라 베타가 배당만큼 어긋난다. 총수익으로 맞추려면 `--총수익`(종목 adjclose) 과
총수익 지수(예: ^SP500TR)를 함께 쓰고 근거에 적는다. 2026-10-17 전 캐시는 adjclose 다 — 같은 회차에서 섞지 않게 `--새로` 로 다시 받는다.

산출은 `peer_조립_us.py` 가 읽는 `_raw/peers/wk_{티커}.json` 형식 그대로다:
    [["YYYYMMDD", 종가], ...]
평가기준일이 주어지면 그 **당일까지의 주만** 담는다 — 기준일 뒤의 주가 섞이면
회귀 창이 평가기준일을 넘는다.

사용:
    python 스크립트/sec_주봉.py --tickers TSLA,GM,VLVLY --기준일 2026-06-30
    python 스크립트/sec_주봉.py --tickers ^GSPC --키 _INX --기준일 2026-06-30

실패하면 그 티커를 실패로 적는다. 다른 출처(네이버 · 야후)로 물러서지 않는다.
대안은 시세 파일을 사람이 넣는 것이다. **표본 수를 그대로 보고**한다.

**한 회차 안에서 두 라벨을 섞지 않는다.** 주 라벨 관행이 다르다. 옛 naver 캐시와 국내 주봉은 주의 끝 날,
이 도구의 캐시는 월요일 시작일이다. 섞으면 종목·지수의 주 키가 하나도 안 겹쳐 회귀 표본이
0 이 된다(시끄럽게 죽으니 그나마 다행이지만, 지수만 폴백으로 받는 실수가 그 자리다).
품질 대조 실측(GM, ISO 주 기준 101주 겹침): 수익률 부호 일치 100/100 ·
최대 수익률 차 1.4%p — 배당 조정(adjclose) 차이다. 지수와 같은 정의(가격)로 맞추는 것이 먼저다(S7-16).

**캐시는 기준일 창일 때만 재사용한다 (2026-09-13 · 세일즈포스 회차 C2 실측).** 옛 판은 파일이
있으면 창을 안 보고 재사용했다 — 세일즈포스 폴더(기준일 2026-07-31)에 다른 회차의 `wk__INX`
(2026-06-30 창)가 남아 있어 C2 가 `--새로` 로 손으로 갱신했다. 그대로 갔으면 지수 수익률이 한 달
짧은 창으로 회귀에 들어갔다. 이제 캐시가 아래 셋 중 하나면 **다시 받는다**:
  · 마지막 주 라벨이 기준일 뒤다(더 늦은 기준일 창)
  · 마지막 주 라벨이 기준일보다 7일 이상 이르다(기준일이 든 주가 없다 — 옛 기준일 창)
  · 라벨이 월요일이 아니다(naver 금요일 라벨 — 창구가 섞인다)
상장폐지·거래정지로 기준일 주가 원래 없는 종목은 매번 다시 받게 되지만, 받은 결과도 창 밖이면
그 사실을 경보로 적는다(조용히 옛 값을 쓰지 않는다).

**창년이 늘었을 때(3년 → 5년)** 옛 창 캐시는 끝이 맞아도 앞이 짧다. 첫 주가 「기준일 − k년」(k < 창년) 경계 ±21일
안이면 옛 창으로 잘린 캐시로 보고 다시 받는다. 상장이 짧아 앞이 짧은 종목은 경계와 무관하므로 그대로 쓴다
(마침 경계 근처에 상장한 종목은 한 번 더 받을 뿐이다).
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
PEER = os.environ.get("DCF_PEER_CACHE") or os.path.join(os.getcwd(), "_raw", "peers")      # main() 이 --캐시 로 바꿀 수 있다 · 사슬은 환경변수로(손개입 개선 1)
머리 = {"User-Agent": "DCF-research/1.0"}
창년 = 5                                                # main() 이 --창년 으로 바꾼다


def 기대주수(n=None):
    return 52 * (n or 창년) + 1


def 캐시창(줄, 기준일, 창=None):
    """(재사용해도 되는가, 사유). 이 도구의 주 라벨(월요일 시작) 기준으로 기준일이 든 주로 끝나는가.
    `창`(해 수)을 주면 앞도 본다 — 첫 주가 더 짧은 옛 창의 경계에서 잘렸으면 다시 받는다."""
    if not 줄:
        return False, "빈 캐시"
    try:
        날들 = [datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) for d, _ in 줄]
    except Exception:
        return False, "라벨 읽기 실패"
    끝 = 날들[-1]
    if 끝 > 기준일:
        return False, "마지막 주 %s 가 기준일 %s 뒤 — 다른 기준일 창" % (끝, 기준일)
    # 2026-11-29 — 공식 창구의 주봉은 다 끝난 주만 준다(기준일이 든 주가 덜 끝났으면 그 앞 주가 마지막이다 · 기준일 뒤의 종가를 섞지 않는다).
    # 그래서 마지막 주의 월요일은 기준일보다 많게는 열흘 남짓 앞이다. 종전 문턱 7일을 14일로 넓힌다
    if (기준일 - 끝).days >= 14:
        return False, "마지막 주 %s 가 기준일 %s 보다 %d일 이르다 — 옛 기준일 창" % (끝, 기준일, (기준일 - 끝).days)
    뒤 = 날들[-8:]
    if sum(1 for d in 뒤 if d.weekday() == 0) <= len(뒤) / 2:
        return False, "주 라벨이 월요일이 아니다 — naver 창구 캐시(섞으면 표본 0)"
    if 창:
        첫 = 날들[0]
        for k in range(1, 창):
            try:
                경계 = 기준일.replace(year=기준일.year - k)
            except ValueError:                                  # 2월 29일
                경계 = 기준일.replace(year=기준일.year - k, day=28)
            if abs((첫 - 경계).days) <= 21:
                return False, "첫 주 %s 가 %d년 창 경계(%s) — 옛 창 캐시, %d년 창으로 다시 받음" % (첫, k, 경계, 창)
    return True, ""


총수익 = False          # S7-16 — 기본 가격 수익률(close). --총수익 이면 adjclose(배당 포함) — 지수도 총수익 지수로 맞춘다


def 야후주봉(티커, 기준일, 창=None):
    # 2026-11-29 — 종전 창구(query1.finance.yahoo.com)는 robots.txt 가 자동 접근을 금지한다. 공식 창구(`시세창구.py` — Alpha Vantage)에서 받는다.
    # 함수 이름은 부르는 쪽 때문에 그대로 둔다. 주 라벨은 종전처럼 그 주 월요일이다(캐시 판정 `캐시창` 이 본다).
    # 지수는 무료 공식 창구가 없다 — S&P 500(^GSPC)은 그것을 따르는 상장지수펀드로 대신하고 그 사실을 통화 칸 곁에 적는다. 그 밖의 지수 · 미국 밖 종목은 받지 못한다.
    import 시세창구 as _창                                       # noqa: PLC0415
    시작 = 기준일 - datetime.timedelta(days=365 * (창 or 창년) + 14)
    부, 까 = 시작.strftime("%Y%m%d"), 기준일.strftime("%Y%m%d")
    받는 = 티커
    if 티커.startswith("^"):
        if 티커.upper() not in _창.지수대신:
            raise _창.받기실패("지수 %s 를 주는 공식 창구가 없다" % 티커)
        받는 = _창.지수대신[티커.upper()][0]
    if 총수익:
        rows, 꼴 = _창.미국주별총수익(받는, 부, 까), "adjclose"
        rows = _창.주봉(rows, 라벨="월요일")
    else:
        주, _사건 = _창.미국주별(받는, 부, 까)                  # 무료 키의 일봉은 최근 100거래일뿐이라 주봉 계열을 받는다
        rows, 꼴 = _창.주봉(주, 라벨="월요일"), "close"
    줄 = [[d, round(float(c), 6)] for d, c in rows if d <= 까]
    return 줄, "USD", 꼴


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="회귀 창(기본 5년) 주봉을 공식 창구(Alpha Vantage)에서 받아 _raw/peers/wk_{키}.json 에 쓴다")
    ap.add_argument("--tickers", required=True, help="쉼표 구분 (지수는 ^GSPC 등)")
    ap.add_argument("--기준일", required=True, help="YYYY-MM-DD — 이 날까지의 주만 담는다")
    ap.add_argument("--키", default=None, help="저장 키를 티커 대신 지정 (지수 _INX 등, 티커 1개일 때)")
    ap.add_argument("--새로", action="store_true", help="캐시가 기준일 창이어도 다시 받는다")
    ap.add_argument("--캐시", default=None, help="_raw/peers 대신(시험용)")
    ap.add_argument("--창년", type=int, default=5, help="회귀 창 해 수(기본 5 — 주간)")
    ap.add_argument("--총수익", action="store_true", help="종목을 배당 포함 수정주가(adjclose)로 — 지수도 총수익 지수로 맞춰야 한다(S7-16)")
    a = ap.parse_args()
    global PEER, 창년, 총수익
    창년 = a.창년
    총수익 = a.총수익
    if a.캐시:
        PEER = os.path.abspath(a.캐시)
    os.makedirs(PEER, exist_ok=True)
    기준일 = datetime.date.fromisoformat(a.기준일)
    티커들 = [t.strip() for t in a.tickers.split(",") if t.strip()]
    if a.키 and len(티커들) != 1:
        sys.exit("--키 는 티커가 하나일 때만 씁니다")
    실패 = []
    for i, t in enumerate(티커들):
        키 = a.키 or t.upper().replace("^", "").replace(".", "_")
        경로 = os.path.join(PEER, "wk_%s.json" % 키)
        if os.path.exists(경로) and not a.새로:
            try:
                기존 = json.load(io.open(경로, encoding="utf-8"))
            except Exception:
                기존 = []
            됨, 사유 = 캐시창(기존, 기준일, 창년)
            if 됨:
                print("  %-8s 캐시 %d주(마지막 %s) — 기준일 창이라 재사용" % (t, len(기존), 기존[-1][0]))
                continue
            print("  %-8s 캐시를 버리고 다시 받음 — %s" % (t, 사유))
        if i:
            time.sleep(0.3)
        try:
            줄, 통화, 기준 = 야후주봉(t, 기준일)
        except Exception as e:
            실패.append(t)
            print("  %-8s 실패: %s" % (t, str(e)[:70]))
            continue
        io.open(경로, "w", encoding="utf-8").write(json.dumps(줄, ensure_ascii=False))
        됨, 사유 = 캐시창(줄, 기준일)
        if not 됨:
            print("           경보: 받은 주봉도 기준일 창이 아니다(%s) — 상장폐지·거래정지·창구 결손을 확인하십시오" % 사유)
        print("  %-8s 주봉 %d개 (%s~%s · %s · %s) → wk_%s.json"
              % (t, len(줄), 줄[0][0] if 줄 else "-", 줄[-1][0] if 줄 else "-", 통화, 기준, 키))
        if len(줄) < 기대주수() - 7:
            print("           주의: %d년 %d주를 못 채웠습니다(%d) — 상장 이력이 짧거나 창구 결손. 표본 수를 그대로 적으십시오"
                  % (창년, 기대주수(), len(줄)))
    if 실패:
        print("실패 %d곳: %s. 다른 출처(네이버 · 야후)로 물러서지 않는다. 키 · 한도를 확인하고 다시 돌리거나 시세 파일을 사람이 넣고, 표본 수를 그대로 보고하십시오"
              % (len(실패), ",".join(실패)))


if __name__ == "__main__":
    main()
