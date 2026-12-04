# -*- coding: utf-8 -*-
"""시세창구 — 자동 접근을 허용하는 공식 창구에서 일별 시세를 받는다(개인이 무료로 받는 키만 쓴다).

왜 만들었나
  종전 도구는 네이버 금융(`api.finance.naver.com` · `m.stock.naver.com`)과 야후(`query1.finance.yahoo.com`)에서 시세를 받았다.
  세 곳 모두 robots.txt 가 자동 접근을 전부 금지한다(`Disallow: /` — 2026-11-29 직접 확인). 이 모듈이 그 자리를 대신한다.

창구 넷(받는 것 · 키 · 조건 — 조건은 키를 받아 쓰는 사람이 확인한다)
  국내 종목   공공데이터포털 「금융위원회_주식시세정보」(`apis.data.go.kr/1160100/…/getStockPriceInfo`) · `DATA_GO_KR_KEY`
              무료 · 하루 10,000회 · 영업일 다음 날 오후에 올라온다(당일 종가는 없다) · 수정주가를 주지 않는다 · 이용 조건에 상업적 이용 금지가 붙는다
  국내 지수   한국은행 경제통계 `ecos.bok.or.kr/api` 의 802Y001(KOSPI · KOSDAQ 일별) · `ECOS_API_KEY` · 무료 · 출처 표시
  원화 환율   같은 창구의 731Y001(일별 매매기준율)
  미국 종목   Alpha Vantage `TIME_SERIES_WEEKLY`(미조정 주봉 · 1999년부터) · `TIME_SERIES_DAILY`(미조정 일봉 · 무료 키는 최근 100거래일만)
              · `SPLITS`(분할 내역) · `ALPHAVANTAGE_API_KEY` — 무료 키는 하루 25회 · 1초에 한 번 · 종목 하나에 두 번 부른다 ·
              이용 조건은 개인 · 비상업 · 지수는 주지 않는다 · 평가기준일이 100거래일보다 앞이면 그날의 일별 종가는 받지 못한다

수정주가 — 무료 창구는 미조정 종가를 준다. 분할을 조정하지 않으면 그 주의 수익률이 가짜가 되어 베타가 틀어진다
  국내  거래소의 「대비」(vs)는 기준가격 대비다. 기준가격(= 종가 − 대비)이 앞 날 종가와 어긋난 날을 권리 사건으로 보고 그 비율로 앞 구간을 고친다.
        배당락은 기준가격을 고치지 않으므로 잡히지 않는다(가격 수익률 그대로). **이 방법은 키 없이 검증하지 못했다** — 잡힌 사건을 `사건[]` 으로 내니
        분할이 있던 종목 하나로 맞는지 확인한 뒤 쓴다. 틀리면 `--조정안함` 으로 끄고 그 주를 뺀다.
  미국  `SPLITS` 의 분할 계수로 앞 구간을 나눈다(공개 시험 키로 응답 꼴을 확인했다).

쓰는 법
    python 스크립트/시세창구.py 국내 005930 --부터 20210701 --까지 20260630 [--주봉]
    python 스크립트/시세창구.py 지수 KOSPI --부터 20210701 --까지 20260630
    python 스크립트/시세창구.py 미국 AAPL --부터 20210701 --까지 20260630 [--주봉]
    python 스크립트/시세창구.py 환율 USD --부터 20260601 --까지 20260630
돌려주는 꼴 — 종전 도구와 같다: [(YYYYMMDD, 종가)] 오름차순. 주봉의 날짜는 그 주의 마지막 거래일이다(금요일 라벨이 아니다).
키가 없으면 값을 만들지 않고 멈춘다 — 금지된 창구로 돌아가지 않는다. 키는 `python 스크립트/준비점검.py --설치` 로 넣는다.
값을 적지 않는다 — 키는 화면 · 로그 · 캐시 파일 이름 어디에도 쓰지 않는다. 예외 글(키가 든 주소를 담을 수 있다)은 찍지 않고 종류만 적는다.
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass

머리 = {"User-Agent": "DCF-research/1.0", "Accept": "application/json"}
포털주소 = "https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V2/getStockPriceInfo_V2"
ECOS주소 = "https://ecos.bok.or.kr/api/StatisticSearch/%s/json/kr/%d/%d/%s/D/%s/%s/%s"
AV주소 = "https://www.alphavantage.co/query"
지수항목 = {"KOSPI": "0001000", "KS11": "0001000", ".KS11": "0001000", "코스피": "0001000",
          "KOSDAQ": "0089000", "KQ11": "0089000", ".KQ11": "0089000", "코스닥": "0089000"}
환율항목 = {"USD": "0000001", "JPY": "0000002", "EUR": "0000003", "CNY": "0000053"}       # 731Y001 의 항목 — 엔은 100엔당
키이름 = {"국내": "DATA_GO_KR_KEY", "지수": "ECOS_API_KEY", "환율": "ECOS_API_KEY", "미국": "ALPHAVANTAGE_API_KEY"}
사건문턱 = 0.005        # 기준가격이 앞 날 종가와 이 비율 넘게 어긋나면 권리 사건으로 본다(판단값)


곁꼬리 = ".사건.json"      # 시세 캐시 곁 권리 사건 기록의 꼬리(2026-12-03 넥센 6차 12번). 캐시를 고르는 glob 은 이 꼬리를 거른다


def 곁파일인가(경로):
    """시세 캐시 곁 권리 사건 기록(`….json.사건.json`)인가. 캐시가 아니다(시세 줄이 없다)."""
    return str(경로).endswith(곁꼬리)


def 캐시고르기(패턴):
    """glob 패턴에 걸린 시세 캐시 가운데 곁 기록을 뺀 것(이름순). 2026-12-03 대한유화 7차 15번: 주봉 glob `sise_<코드>_week_*.json` 이
    곁 기록 `….json.사건.json` 까지 잡아 조립기가 ValueError 로 멈췄다. 캐시를 고르는 자리는 이 함수를 쓴다."""
    import glob as _glob                                 # noqa: PLC0415
    return sorted(p for p in _glob.glob(패턴) if not 곁파일인가(p))


class 키없음(RuntimeError):
    """그 창구의 인증키가 환경에 없다."""


class 받기실패(RuntimeError):
    """창구가 응답하지 않았거나 값이 없다(글에 키 · 주소를 담지 않는다)."""


def _키(갈래):
    이 = 키이름[갈래]
    v = (os.environ.get(이) or "").strip()
    if 갈래 == "국내" and "%" in v:                          # 포털은 같은 키를 인코딩 꼴과 디코딩 꼴 둘로 준다 — 인코딩 꼴을 넣었으면 푼다(두 번 인코딩 방지)
        import urllib.parse                                   # noqa: PLC0415
        v = urllib.parse.unquote(v)
    if not v:
        raise 키없음("%s 가 없다 — `python 스크립트/준비점검.py --저장 %s` 로 넣는다(받는 법: 시작하기_인증키.md)" % (이, 이))
    return v


def _받기(주소, 인자, 시도=3, 쉼=1.5):
    import requests                                           # noqa: PLC0415
    끝 = "응답 없음"
    for i in range(시도):
        try:
            r = requests.get(주소, params=인자, headers=머리, timeout=60)
            if r.status_code == 200:
                return r.json()
            끝 = "HTTP %d" % r.status_code
        except Exception as e:                                # noqa: BLE001 — 예외 글에 키가 든 주소가 실릴 수 있다
            끝 = type(e).__name__
        time.sleep(쉼 * (i + 1))
    raise 받기실패(끝)


def _날(v):
    return ("%s" % v).replace("-", "")[:8]


def _다음날(v):
    d = _날(v)
    return (datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8])) + datetime.timedelta(days=1)).strftime("%Y%m%d")


def _수(v):
    try:
        return float(("%s" % v).replace(",", ""))
    except (TypeError, ValueError):
        return None


# ────────────────────────────────────────────────── 국내 종목

def 국내원본(code, 부터, 까지):
    """공공데이터포털 주식시세 → [{"날", "종가", "대비", "주식수", "시장"}] 오름차순(미조정)."""
    키 = _키("국내")
    out, 쪽 = [], 1
    while True:
        j = _받기(포털주소, {"serviceKey": 키, "resultType": "json", "numOfRows": 1000, "pageNo": 쪽,
                         "likeSrtnCd": str(code).zfill(6), "beginBasDt": _날(부터), "endBasDt": _다음날(까지)})   # endBasDt 는 그날을 빼고 준다(실측 2026-11-29)
        몸 = ((j.get("response") or {}).get("body") or {})
        줄 = ((몸.get("items") or {}).get("item")) or []
        if isinstance(줄, dict):
            줄 = [줄]
        for x in 줄:
            if ("%s" % x.get("srtnCd")).zfill(6)[-6:] != str(code).zfill(6):
                continue
            종 = _수(x.get("clpr"))
            if 종 is None:
                continue
            out.append({"날": _날(x.get("basDt")), "종가": 종, "대비": _수(x.get("vs")), "주식수": _수(x.get("lstgStCnt")),
                        "거래량": _수(x.get("trqu")), "시장": x.get("mrktCtg")})
        전체 = int(_수(몸.get("totalCount")) or 0)
        if not 줄 or 쪽 * 1000 >= 전체:
            break
        쪽 += 1
    return sorted(out, key=lambda r: r["날"])


def 권리조정(원본):
    """미조정 일별을 권리 사건(분할 · 병합 · 무상증자 · 권리락)만큼 고친다 → (rows[(날, 조정 종가)], 사건[{날, 계수, 앞종가, 기준가격, 주식수변화}]).
    기준가격 = 종가 − 대비. 앞 날 종가와 `사건문턱` 넘게 어긋나면 계수 = 기준가격 ÷ 앞 날 종가 로 그 앞 구간 전부에 곱한다."""
    사건, 계수들 = [], []
    for i in range(1, len(원본)):
        앞, 지 = 원본[i - 1], 원본[i]
        if 지["대비"] is None or not 앞["종가"]:
            continue
        기준 = 지["종가"] - 지["대비"]
        if 기준 <= 0 or abs(기준 / 앞["종가"] - 1) <= 사건문턱:
            continue
        계 = 기준 / 앞["종가"]
        주 = (지["주식수"] / 앞["주식수"] - 1) if (지["주식수"] and 앞["주식수"]) else None
        if 주 is not None and abs(계 * (1 + 주) - 1) < 0.01:      # 분할 · 병합 — 기준가격은 호가 단위로 맞춰져 있다. 주식수 비율이 같은 사건을 말하면 그 비율을 쓴다
            계 = 1.0 / (1 + 주)
        사건.append({"날": 지["날"], "계수": 계, "앞종가": 앞["종가"], "기준가격": 기준, "주식수변화": 주})
        계수들.append((i, 계))
    곱 = [1.0] * len(원본)
    for i, 계 in 계수들:
        for k in range(i):
            곱[k] *= 계
    return [(r["날"], r["종가"] * 곱[k]) for k, r in enumerate(원본)], 사건


def _사건남기기(code, 사건, 곳=None, 창=None, 캐시=None):
    """조정한 권리 사건을 회차의 `_raw/peers/권리사건.json` 에 종목마다 남긴다(주봉 캐시에는 조정된 값만 남아 무엇을 고쳤는지 보이지 않았다 — 2026-11-29 회차 시험).
    사건이 없어도 종목 열쇠를 남긴다(봤는데 없었다). `곳` 을 주면 그 폴더(사슬의 `_raw/peers`), `창` 을 주면 `_창` 에 받은 창을 적는다
    (2026-12-03 넥센타이어 5차 18번: 사슬이 주봉 캐시를 쓸 때는 이 기록을 거치지 않아 대상만 남았다). 쓰지 못하면 조용히 넘어간다."""
    try:
        곳 = 곳 or os.path.join(os.environ.get("DCF_RUN_ROOT") or os.getcwd(), "_raw", "peers")
        os.makedirs(곳, exist_ok=True)
        p = os.path.join(곳, "권리사건.json")
        d = {}
        if os.path.exists(p):
            with io.open(p, encoding="utf-8") as f:
                d = json.load(f)
        알던 = {e["날"]: e for e in d.get(str(code), [])}
        for e in 사건:
            알던[e["날"]] = e
        d[str(code)] = [알던[k] for k in sorted(알던)]
        if 창:
            본창 = d.setdefault("_창", {}).setdefault(str(code), [])
            if 창 not in 본창:
                본창.append(창)
        with io.open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        if 캐시:                                         # 2026-12-03 넥센 6차 12번: 시세 캐시 곁에 사건을 둔다(캐시 적중 때 다시 옮겨 적는다)
            with io.open(캐시 + 곁꼬리, "w", encoding="utf-8") as f:
                json.dump({"종목": str(code), "창": 창, "사건": list(사건)}, f, ensure_ascii=False, indent=1)
    except Exception:                                    # noqa: BLE001
        pass


def 캐시사건남기기(code, 캐시, 곳=None, 창=None):
    """시세 캐시를 그대로 쓸 때(캐시 적중) 권리 사건 기록을 남긴다(2026-12-03 넥센타이어 6차 12번: 캐시 적중이면 `권리사건.json` 이 생기지 않았다).
    캐시 곁 `….사건.json` 이 있으면 그 사건을 옮겨 적는다. 없으면(옛 캐시 · 다른 회차에서 복사한 캐시) 종목 열쇠를 「봤고 없었다」 로 적지 않고
    `_캐시적중` 에 「조정 내역 모름」 으로 적는다. 사람이 그 종목을 다시 받을지 정한다. 쓰지 못하면 조용히 넘어간다. 돌려주는 것: 「곁 기록」 · 「모름」 · 「실패」."""
    try:
        곳 = 곳 or os.path.join(os.environ.get("DCF_RUN_ROOT") or os.getcwd(), "_raw", "peers")
        곁 = 캐시 + 곁꼬리
        if os.path.exists(곁):
            with io.open(곁, encoding="utf-8") as f:
                _사건남기기(code, json.load(f).get("사건") or [], 곳=곳, 창=창)
            상태 = "곁 기록"
        else:
            상태 = "모름"
        p = os.path.join(곳, "권리사건.json")
        d = {}
        if os.path.exists(p):
            with io.open(p, encoding="utf-8") as f:
                d = json.load(f)
        줄 = {"창": 창, "캐시": os.path.basename(캐시),
              "사건기록": "캐시 곁 기록을 옮김" if 상태 == "곁 기록" else "조정 내역 모름(곁 기록 없는 캐시). 사건 0 으로 읽지 않는다. 다시 받으면 남는다"}
        본 = d.setdefault("_캐시적중", {}).setdefault(str(code), [])
        if 줄 not in 본:
            본.append(줄)
        with io.open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        return 상태
    except Exception:                                    # noqa: BLE001
        return "실패"


def 국내일별(code, 부터, 까지, 조정=True):
    """국내 종목의 일별 종가 → (rows, 사건, 시장). 조정 = False 면 미조정 종가(평가기준일 당일 종가는 이쪽을 쓴다)."""
    원 = 국내원본(code, 부터, 까지)
    if not 원:
        # 2026-12-03 아세아시멘트 1차 2번 · 2차 5번 — 빈 까닭을 캐시(KIND 현재 상장사 · corpCode)로 가른다. 망을 타지 않는다.
        # 상장폐지와 코드 오류를 가를 재료가 없으면 「판정 못 함」 으로 두 경우가 다 가능하다고 적는다
        try:
            import 상장명부 as _명부                                  # noqa: PLC0415
            판 = _명부.코드판정(code, 부터, 까지, os.environ.get("DCF_RUN_ROOT") or os.getcwd())
            if 판["판정"] == "판정 못 함":
                덧 = "상장폐지인지 코드 오류인지 가르지 못했다(둘 다 가능 — %s)" % 판["까닭"]
            else:
                덧 = "%s%s: %s" % (판["판정"], (" · " + 판["회사명"]) if 판.get("회사명") else "", 판["까닭"])
        except Exception as e:                                       # noqa: BLE001
            덧 = "상장폐지인지 코드 오류인지 가르지 못했다(둘 다 가능 — 판정 도구 오류 %s)" % type(e).__name__
        raise 받기실패("그 기간의 시세가 없다. %s" % 덧)
    시장 = next((r["시장"] for r in reversed(원) if r.get("시장")), None)
    if not 조정:
        return [(r["날"], r["종가"]) for r in 원], [], 시장
    rows, 사건 = 권리조정(원)
    _사건남기기(code, 사건)
    return rows, 사건, 시장


# ────────────────────────────────────────────────── 한국은행(지수 · 환율)

def _ecos(통계, 항목, 부터, 까지, 쪽=1000):
    키 = _키("지수")
    out, 시작 = [], 1
    while True:
        j = _받기(ECOS주소 % (키, 시작, 시작 + 쪽 - 1, 통계, _날(부터), _날(까지), 항목), None)
        if isinstance(j.get("RESULT"), dict):               # 창구의 오류 응답(키 꼴 · 한도 · 값 없음) — 코드만 적는다
            raise 받기실패("한국은행 창구 응답 %s" % j["RESULT"].get("CODE"))
        몸 = j.get("StatisticSearch") or {}
        줄 = 몸.get("row") or []
        for x in 줄:
            v = _수(x.get("DATA_VALUE"))
            if v is not None:
                out.append((_날(x.get("TIME")), v))
        if not 줄 or 시작 + 쪽 - 1 >= int(_수(몸.get("list_total_count")) or 0):
            break
        시작 += 쪽
    if not out:
        raise 받기실패("그 기간의 값이 없다")
    return sorted(out)


def 지수일별(이름, 부터, 까지):
    """KOSPI · KOSDAQ 일별 지수(한국은행 802Y001) → rows."""
    항 = 지수항목.get(("%s" % 이름).upper()) or 지수항목.get("%s" % 이름)
    if not 항:
        raise 받기실패("모르는 지수 이름(%s) — KOSPI · KOSDAQ 만 받는다" % 이름)
    return _ecos("802Y001", 항, 부터, 까지)


def 환율일별(통화, 부터, 까지):
    """원화 대비 일별 매매기준율(한국은행 731Y001) → rows. 엔은 100엔당이다."""
    항 = 환율항목.get(("%s" % 통화).upper())
    if not 항:
        raise 받기실패("모르는 통화(%s) — %s 만 받는다" % (통화, " · ".join(sorted(환율항목))))
    return _ecos("731Y001", 항, 부터, 까지)


# ────────────────────────────────────────────────── 미국 종목

_av끝 = [0.0]


def _av(인자):
    """Alpha Vantage 한 번 — 무료 키는 1초에 한 번이다. 앞 요청과 1.5초를 띄운다."""
    기다림 = 1.5 - (time.time() - _av끝[0])
    if 기다림 > 0:
        time.sleep(기다림)
    try:
        return _받기(AV주소, dict(인자, apikey=_키("미국")))
    finally:
        _av끝[0] = time.time()


def _분할(티커):
    s = _av({"function": "SPLITS", "symbol": 티커})
    자료 = s.get("data")
    if not isinstance(자료, list):
        raise 받기실패("분할 내역 응답 꼴이 다르다(하루 한도일 수 있다) — 조정하지 않은 값을 내지 않는다")
    out = []
    for x in 자료:
        계 = _수(x.get("split_factor"))
        if 계 and 계 > 0 and abs(계 - 1) > 1e-9:
            out.append({"날": _날(x.get("effective_date")), "계수": 1.0 / 계})
    return out


def _av계열(j, 이름, 칸):
    계열 = j.get(이름)
    if not isinstance(계열, dict):
        글 = ("%s" % (j.get("Information") or j.get("Note") or ""))
        raise 받기실패("시세 응답에 계열이 없다(%s)" % ("유료 기능" if "premium feature" in 글 else "요청이 너무 잦다(무료 키는 1초에 한 번) — 잠시 뒤 다시" if "per second" in 글 and "25 requests per day" not in 글.split("per second")[0]
                                       else "하루 한도(무료 키 25회)" if 글 else "모르는 종목 또는 응답 꼴"))
    rows = sorted((_날(d), _수(v.get(칸))) for d, v in 계열.items())
    return [r for r in rows if r[1] is not None]


def 미국주별(티커, 부터, 까지, 조정=True):
    """미국 상장 종목의 주별 종가(Alpha Vantage `TIME_SERIES_WEEKLY` — 1999년부터 · 날짜는 그 주의 마지막 거래일) → (rows, 사건).
    조정 = True 면 분할만큼 앞 구간을 고친다(배당은 조정하지 않는다). 베타 회귀의 회귀 창은 이 함수로 받는다."""
    rows = _av계열(_av({"function": "TIME_SERIES_WEEKLY", "symbol": 티커}), "Weekly Time Series", "4. close")
    사건 = []
    if 조정:
        사건 = _분할(티커)
        rows = [(d, c * _곱(d, 사건)) for d, c in rows]
    return [r for r in rows if _날(부터) <= r[0] <= _날(까지)], [e for e in 사건 if _날(부터) <= e["날"] <= _날(까지)]


def 미국일별(티커, 부터, 까지, 조정=True):
    """미국 상장 종목의 일별 종가(Alpha Vantage `TIME_SERIES_DAILY`) → (rows, 사건). **무료 키는 최근 100거래일만 준다**(전 기간은 유료 기능 — 실측 2026-11-29).
    `까지` 가 그 100거래일보다 앞이면 값을 만들지 않고 멈춘다. `부터` 가 앞이면 받은 데서부터 준다(앞이 잘린다)."""
    rows = _av계열(_av({"function": "TIME_SERIES_DAILY", "symbol": 티커}), "Time Series (Daily)", "4. close")
    if not rows or _날(까지) < rows[0][0]:
        raise 받기실패("무료 키의 일별 시세는 최근 100거래일(%s 부터)뿐이다 — %s 의 일별 종가는 받지 못한다" % (rows[0][0] if rows else "?", _날(까지)))
    사건 = []
    if 조정:
        사건 = _분할(티커)
        rows = [(d, c * _곱(d, 사건)) for d, c in rows]
    return [r for r in rows if _날(부터) <= r[0] <= _날(까지)], [e for e in 사건 if _날(부터) <= e["날"] <= _날(까지)]


def _곱(날, 사건):
    m = 1.0
    for e in 사건:
        if 날 < e["날"]:
            m *= e["계수"]
    return m


# ────────────────────────────────────────────────── 공통

def 주봉(rows, 라벨="마지막거래일"):
    """일별 rows → 주별 rows(그 주 마지막 거래일의 종가). 주는 월요일부터 일요일이다.
    라벨 = 「마지막거래일」(기본) 또는 「월요일」(그 주 월요일 날짜 — 종전 미국 주봉 캐시의 라벨)."""
    out = {}
    for d, c in rows:
        t = datetime.date(int(d[:4]), int(d[4:6]), int(d[6:8]))
        월 = (t - datetime.timedelta(days=t.weekday())).strftime("%Y%m%d")
        out[t.isocalendar()[:2]] = (월 if 라벨 == "월요일" else d, c)
    return [out[k] for k in sorted(out)]


지수대신 = {"^GSPC": ("SPY", "S&P 500 을 따르는 상장지수펀드(SPY)의 가격 — 지수 자체를 주는 무료 공식 창구가 없어 대신 쓴다")}


def 미국주별총수익(티커, 부터, 까지):
    """배당과 분할을 조정한 주별 종가(Alpha Vantage `TIME_SERIES_WEEKLY_ADJUSTED` 의 adjusted close) → rows(마지막 거래일 라벨)."""
    rows = _av계열(_av({"function": "TIME_SERIES_WEEKLY_ADJUSTED", "symbol": 티커}), "Weekly Adjusted Time Series", "5. adjusted close")
    return [r for r in rows if _날(부터) <= r[0] <= _날(까지)]


def main(argv=None):
    ap = argparse.ArgumentParser(description="공식 창구의 일별 시세(국내 종목 · 국내 지수 · 원화 환율 · 미국 종목)")
    ap.add_argument("갈래", choices=("국내", "지수", "환율", "미국"))
    ap.add_argument("코드")
    ap.add_argument("--부터", required=True)
    ap.add_argument("--까지", required=True)
    ap.add_argument("--주봉", action="store_true")
    ap.add_argument("--조정안함", action="store_true", help="미조정 종가 그대로(평가기준일 당일 종가)")
    ap.add_argument("--낼", default=None, help="JSON 으로 낼 곳")
    a = ap.parse_args(argv)
    사건, 시장 = [], None
    try:
        if a.갈래 == "국내":
            rows, 사건, 시장 = 국내일별(a.코드, a.부터, a.까지, not a.조정안함)
        elif a.갈래 == "지수":
            rows = 지수일별(a.코드, a.부터, a.까지)
        elif a.갈래 == "환율":
            rows = 환율일별(a.코드, a.부터, a.까지)
        elif a.주봉:
            rows, 사건 = 미국주별(a.코드, a.부터, a.까지, not a.조정안함)
        else:
            rows, 사건 = 미국일별(a.코드, a.부터, a.까지, not a.조정안함)
    except (키없음, 받기실패) as e:
        print("시세창구 — %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 2
    if a.주봉 and a.갈래 != "미국":
        rows = 주봉(rows)
    print("%s %s %s %d개 (%s ~ %s)%s" % (a.갈래, a.코드, "주봉" if a.주봉 else "일봉", len(rows), rows[0][0], rows[-1][0],
                                      (" · 시장 %s" % 시장) if 시장 else ""))
    for e in 사건:
        print("  조정 사건 %s · 계수 %.6f%s" % (e["날"], e["계수"],
                                         (" · 주식수 %+.1f%%" % (e["주식수변화"] * 100)) if e.get("주식수변화") is not None else ""))
    if a.낼:
        os.makedirs(os.path.dirname(os.path.abspath(a.낼)) or ".", exist_ok=True)
        with io.open(a.낼, "w", encoding="utf-8") as f:
            json.dump({"갈래": a.갈래, "코드": a.코드, "주봉": a.주봉, "조정": not a.조정안함, "rows": rows, "사건": 사건, "시장": 시장,
                       "조회일": datetime.date.today().isoformat()}, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
