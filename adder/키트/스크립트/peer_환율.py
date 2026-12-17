# -*- coding: utf-8 -*-
"""평가 한 건의 스크립트를 본체로 올렸다 —
티커 인자만 받는 일반형이다. 외국 신고인
(20-F·IFRS)·다종류 주식 예외는 회차마다 나오므로 회차 스크립트로 다시 짜지 않는다.

평가기준일 환율 — 표시통화가 USD 가 아닌 후보의 D/E·PBR 을 재려면 필요하다.

국내 플랫폼사 환율 창구(하나은행 고시)는 **원화 대비**만 준다. USD/JPY 같은 교차환율은
USDKRW ÷ JPYKRW 로 만든다. **JPYKRW 는 100단위 고시**라 100으로 나눈다.
값과 고시일을 같이 남긴다 — 만든 숫자가 아니라 받은 숫자임을 보이기 위해서다.

**통화 추가.** GBP·HKD·CAD·CHF·TWD 가 없어 해외 상장사(GBP)의
D 가 확인 불가로 떨어졌다. 같은 창구(하나은행 고시)에서만 받는다 — 다른 출처로 채우지 않는다.
  · **고시 단위는 추측하지 않는다.** 창구의 종목 정보(`marketindex/exchange/{코드}`)의 fullName 이
    「일본 JPY 100」처럼 100 으로 끝나는 통화만 100단위다. 종목 정보를 못 받으면 알려진 목록(JPY)으로 두고 그 사실을 적는다
  · **캐시가 있어도 없는 통화만 이어 받는다** — 옛 캐시(USD·JPY·EUR·CNY)의 값은 건드리지 않는다
  · 기준일 고시가 없으면 직전 거래일(표시)을 쓰고, 끝내 못 받으면 None — 지어내지 않는다

**출처 하나로.** C1 이 시중은행 고시를, C2 가 한국은행 매매기준율을 쓰면
같은 회차 안에서 대상 USD 매출 · 시가총액이 둘로 갈린다. 이제 기본 출처는 한국은행 ECOS 통계 731Y001
(주요국 통화의 대원화환율, 매매기준율 · 일)이다. 인증키는 환경변수 ECOS_API_KEY, 없으면 ECOS 공개 시험 키(sample)로 받는다.
  · 고시 단위는 ECOS 항목 이름의 「(100…)」 으로 읽는다(일본엔 100엔)
  · 기준일 값이 없으면 기준일 앞 27일 안의 직전 영업일 값을 쓰고 고시일 칸에 표시한다
  · ECOS 를 못 받으면 None 이다. 하나은행 고시는 `--대체 하나은행` 을 줄 때만 쓰고 출처 칸에 「대체」 를 적는다
  · 캐시의 출처가 ECOS 가 아니면(옛 하나은행 캐시) 다시 받고 옛 값은 「옛출처값」 에 남긴다

결과: _raw/peers/환율_{기준일}.json
"""
from __future__ import annotations
import argparse, io, json, os, sys, time
import requests
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEER = os.path.join(ROOT, "_raw", "peers")
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
# **JPY 만 100단위 고시다.** CNY 를 100으로 나누면 위안이 0.0015 USD 가 되어
# 중국 회사의 D/E 가 통째로 어긋난다. 종목 정보로 매번 다시 확인한다.
단위100 = {"FX_JPYKRW"}
통화목록 = ["USD", "JPY", "EUR", "CNY", "GBP", "HKD", "CAD", "CHF", "TWD"]


def 고시단위(코드):
    """(단위, 근거) — 창구 종목 정보의 fullName 끝이 100 이면 100단위."""
    try:
        r = requests.get("https://api.stock.naver.com/marketindex/exchange/%s" % 코드, headers=H, timeout=30)
        j = r.json() if r.status_code == 200 else {}
        info = j.get("exchangeInfo") or j
        full = (info.get("fullName") or "").strip()
        if info.get("name") or full:
            단위 = 100 if full.endswith(" 100") else 1
            return 단위, "종목 정보 fullName=%r name=%r" % (full or None, info.get("name"))
    except (requests.RequestException, ValueError):
        pass
    return (100 if 코드 in 단위100 else 1), "종목 정보 못 받음 — 알려진 100단위 목록(%s)으로 둠" % ",".join(sorted(단위100))


def 고시(코드, 기준일, 단위=None):
    나눔 = float(단위 or (100 if 코드 in 단위100 else 1))
    for page in range(1, 20):
        r = requests.get("https://api.stock.naver.com/marketindex/exchange/%s/prices"
                         "?page=%d&pageSize=20" % (코드, page), headers=H, timeout=30)
        if r.status_code != 200:
            return None, "조회 실패 %d" % r.status_code
        rows = r.json()
        if not rows:
            break
        for x in rows:
            if x["localTradedAt"] == 기준일:
                v = float(x["closePrice"].replace(",", ""))
                return v / 나눔, x["localTradedAt"]
        # 기준일보다 과거로 넘어갔으면 직전 거래일을 쓴다
        앞 = [x for x in rows if x["localTradedAt"] <= 기준일]
        if 앞:
            x = 앞[0]
            v = float(x["closePrice"].replace(",", ""))
            return v / 나눔, x["localTradedAt"] + "(직전 거래일)"
        time.sleep(0.2)
    return None, "기준일까지 못 닿음"


# ECOS 731Y001 항목 코드. 통화를 더하면 여기 한 줄을 더한다
ECOS항목 = {"USD": "0000001", "JPY": "0000002", "EUR": "0000003", "CNY": "0000053", "GBP": "0000012",
          "HKD": "0000015", "CAD": "0000013", "CHF": "0000014", "TWD": "0000031"}
ECOS출처 = "한국은행 ECOS 731Y001 주요국 통화의 대원화환율(매매기준율 · 일)"
하나출처 = "국내 플랫폼사 환율(하나은행 고시) marketindex/exchange"


def ecos고시(통화, 기준일):
    """(1통화당 원, 고시일, 단위, 근거). 못 받으면 값 None."""
    import datetime as _dt
    코드 = ECOS항목.get(통화)
    if not 코드:
        return None, "ECOS 항목 코드 없음", 1, ""
    키 = os.environ.get("ECOS_API_KEY") or "sample"
    끝 = _dt.date.fromisoformat(기준일)
    rows = []
    # 시험 키는 한 번에 10줄만 준다. 9일 창(영업일 7일 이하)을 세 번까지 뒤로 민다
    for _ in range(3):
        시작 = 끝 - _dt.timedelta(days=8)
        url = "https://ecos.bok.or.kr/api/StatisticSearch/%s/json/kr/1/10/731Y001/D/%s/%s/%s" % (
            키, 시작.strftime("%Y%m%d"), 끝.strftime("%Y%m%d"), 코드)
        try:
            r = requests.get(url, timeout=30)
            rows = (((r.json() or {}).get("StatisticSearch") or {}).get("row") or []) if r.status_code == 200 else []
        except (requests.RequestException, ValueError):
            rows = []
        rows = [x for x in rows if x.get("DATA_VALUE") not in (None, "", "-")]
        if rows:
            break
        끝 = 시작 - _dt.timedelta(days=1)
    if not rows:
        return None, "ECOS 못 받음(%s 앞 27일 값 없음)" % 기준일, 1, ""
    x = max(rows, key=lambda y: y["TIME"])
    이름 = x.get("ITEM_NAME1") or ""
    단위 = 100 if "(100" in 이름 else 1
    일 = "%s-%s-%s" % (x["TIME"][:4], x["TIME"][4:6], x["TIME"][6:8])
    return float(x["DATA_VALUE"].replace(",", "")) / 단위, 일 if 일 == 기준일 else 일 + "(직전 영업일)", 단위, "ECOS 항목 이름 %r" % 이름


def 교차계산(원):
    """원화고시 → {통화: 1통화당 USD}. USD 가 없으면 전부 None."""
    usd = (원.get("FX_USDKRW") or {}).get("원화당")
    교차 = {}
    for 통화 in 통화목록:
        if 통화 == "USD":
            교차["USD"] = 1.0
            continue
        v = (원.get("FX_%sKRW" % 통화) or {}).get("원화당")
        교차[통화] = (v / usd) if (v and usd) else None      # 1 통화 = ? USD
    return 교차


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--기준일", "--평가기준일", dest="기준일", default="2026-06-30", help="평가기준일 T(분석일 · 시장 쪽 — 종가 · 시가총액 · 주식수 · 베타 창 끝 · 환율 · 법령 시행일) YYYY-MM-DD")
    ap.add_argument("--통화", default=",".join(통화목록), help="받을 통화(쉼표). USD 는 늘 받는다")
    ap.add_argument("--대체", choices=["하나은행"], default=None,
                    help="ECOS 를 못 받은 통화만 하나은행 고시로 채운다(출처 칸에 대체 표시). 기본은 쓰지 않는다")
    a = ap.parse_args()
    p = os.path.join(PEER, "환율_%s.json" % a.기준일.replace("-", ""))
    out = json.load(io.open(p, encoding="utf-8")) if os.path.exists(p) else {}
    if out and not str(out.get("출처") or "").startswith("한국은행 ECOS"):
        print("캐시 %s 의 출처가 ECOS 가 아니다(%s). 다시 받고 옛 값은 옛출처값에 남긴다" % (os.path.basename(p), out.get("출처")))
        out = {"옛출처값": {"출처": out.get("출처"), "원화고시": out.get("원화고시")}}
    원 = dict(out.get("원화고시") or {})
    원하는 = ["USD"] + [c.strip().upper() for c in a.통화.split(",") if c.strip() and c.strip().upper() != "USD"]
    빠진 = [c for c in 원하는 if "FX_%sKRW" % c not in 원 or (원["FX_%sKRW" % c] or {}).get("원화당") is None]
    if out and not 빠진:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    if out:
        print("캐시 %s 에 없는 통화만 이어 받는다: %s (있는 값은 그대로)" % (os.path.basename(p), ",".join(빠진)))
    대체 = []
    for c in 빠진:
        코드 = "FX_%sKRW" % c
        v, d, 단위, 근거 = ecos고시(c, a.기준일)
        출 = "ECOS"
        if v is None and a.대체 == "하나은행":
            단위, 근거 = 고시단위(코드)
            v, d = 고시(코드, a.기준일, 단위)
            출 = "하나은행 고시(대체)"
            if v is not None:
                대체.append(c)
        원[코드] = {"원화당": v, "고시일": d, "고시단위": 단위, "단위근거": 근거, "출처": 출}
        print("%-10s %s (%s) · 고시단위 %d · %s" % (코드, v, d, 단위, 출))
    교차 = 교차계산(원)
    출처 = ECOS출처 + ((" · 대체 하나은행 고시: %s" % ",".join(대체)) if 대체 else "")
    out.update({"기준일": a.기준일, "출처": 출처,
                "원화고시": 원, "USD환산계수(1통화당 USD)": 교차,
                "주의": "C1 · C2 는 이 파일 하나의 환율만 쓴다. 고시단위는 ECOS 항목 이름으로 읽었다(일본엔 100엔). "
                        "기준일 값이 없으면 직전 영업일(고시일 칸에 표시)"})
    os.makedirs(PEER, exist_ok=True)
    json.dump(out, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n1통화당 USD:", {k: (round(v, 6) if v else None) for k, v in 교차.items()})


if __name__ == "__main__":
    main()
