# -*- coding: utf-8 -*-
"""[본체 승격 2026-09-10 · HWO-54] TSLA 회차의 `tsla_환율.py` 를 그대로 올렸다 —
원래부터 티커 인자만 받는 일반형이었고, 회차 전용은 이름뿐이었다. 외국 신고인
(20-F·IFRS)·다종류 주식 예외는 회차마다 나오므로 회차 스크립트로 다시 짜지 않는다.

평가기준일 환율. 표시통화가 USD 가 아닌 후보의 D/E · PBR 을 재려면 필요하다.

**공식 창구(한국은행 경제통계 731Y001 일별 매매기준율 · `시세창구.환율일별` · ECOS_API_KEY)에서 받는다(2026-12-05).**
종전 창구(네이버 환율 `api.stock.naver.com/marketindex` · 하나은행 고시)는 robots.txt 가 자동 접근을 금지해 끊었다(이력).
창구는 **원화 대비**만 준다. USD/JPY 같은 교차환율은 USDKRW ÷ JPYKRW 로 만든다. **JPYKRW 는 100엔당 값**이라 100으로 나눈다.
값과 고시일을 같이 남긴다. 만든 숫자가 아니라 받은 숫자임을 보이기 위해서다.

**통화 (2026-09-13 · L4a 요청 · MO 회차 BTI 실측).** 통화목록은 USD · JPY · EUR · CNY · GBP · HKD · CAD · CHF · TWD 다.
  · 공식 창구 모듈(`시세창구.환율항목`)에 항목 번호가 있는 통화만 받는다(지금 USD · JPY · EUR · CNY).
    항목이 없는 통화는 None 으로 두고 「받는 창구 없음」 을 적는다. 다른 출처로 채우지 않는다.
    대안은 그 통화의 기준일 환율을 사람이 출처(고시 기관 · 고시일)와 함께 `원화고시` 에 넣는 것이다
  · 고시 단위는 추측하지 않는다. 731Y001 은 엔만 100엔당이다(`시세창구.py` 머리말). 그 밖은 1단위로 둔다
  · **캐시가 있어도 없는 통화만 이어 받는다.** 옛 캐시의 값(종전 창구로 받은 것 포함)은 건드리지 않는다
  · 기준일 고시가 없으면 직전 거래일(표시)을 쓰고, 끝내 못 받으면 None. 지어내지 않는다

결과: _raw/peers/환율_{기준일}.json
"""
from __future__ import annotations
import argparse, datetime, io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEER = os.path.join(ROOT, "_raw", "peers")
# **JPY 만 100단위 고시다.** CNY 를 100으로 나누면 위안이 0.0015 USD 가 되어
# 중국 회사의 D/E 가 통째로 어긋난다(실측으로 잡았다).
단위100 = {"FX_JPYKRW"}
통화목록 = ["USD", "JPY", "EUR", "CNY", "GBP", "HKD", "CAD", "CHF", "TWD"]
출처글 = "한국은행 경제통계 731Y001 일별 매매기준율"


def 고시단위(코드):
    """(단위, 근거). 731Y001 은 엔만 100엔당이다."""
    if 코드 in 단위100:
        return 100, "%s 은 100엔당 값(시세창구.py 머리말)" % 출처글
    return 1, "%s 1단위" % 출처글


def 고시(코드, 기준일, 단위=None):
    """기준일(없으면 직전 거래일)의 원화 대비 환율 ÷ 단위. 돌려주는 것은 (값, 고시일). 못 받으면 (None, 까닭)."""
    import 시세창구 as _창                                       # noqa: PLC0415
    나눔 = float(단위 or (100 if 코드 in 단위100 else 1))
    통화 = 코드.replace("FX_", "").replace("KRW", "")
    if 통화 not in _창.환율항목:
        return None, "받는 창구 없음(공식 창구에 %s 항목이 없다. 다른 출처로 채우지 않는다. 사람이 출처와 함께 넣는다)" % 통화
    기 = 기준일.replace("-", "")[:8]
    d = datetime.date(int(기[:4]), int(기[4:6]), int(기[6:8]))
    try:
        rows = _창.환율일별(통화, (d - datetime.timedelta(days=20)).strftime("%Y%m%d"), 기)
    except _창.키없음 as e:
        return None, "%s" % e
    except _창.받기실패 as e:
        return None, "조회 실패(%s)" % e
    앞 = [x for x in rows if x[0] <= 기]
    if not 앞:
        return None, "기준일까지 못 닿음"
    날, v = 앞[-1]
    고시일 = "%s-%s-%s" % (날[:4], 날[4:6], 날[6:8])
    return v / 나눔, 고시일 + ("" if 날 == 기 else "(직전 거래일)")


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
    a = ap.parse_args()
    p = os.path.join(PEER, "환율_%s.json" % a.기준일.replace("-", ""))
    out = json.load(io.open(p, encoding="utf-8")) if os.path.exists(p) else {}
    원 = dict(out.get("원화고시") or {})
    원하는 = ["USD"] + [c.strip().upper() for c in a.통화.split(",") if c.strip() and c.strip().upper() != "USD"]
    빠진 = [c for c in 원하는 if "FX_%sKRW" % c not in 원 or (원["FX_%sKRW" % c] or {}).get("원화당") is None]
    if out and not 빠진:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    if out:
        print("캐시 %s 에 없는 통화만 이어 받는다: %s (있는 값은 그대로)" % (os.path.basename(p), ",".join(빠진)))
    for c in 빠진:
        코드 = "FX_%sKRW" % c
        단위, 근거 = 고시단위(코드)
        v, d = 고시(코드, a.기준일, 단위)
        원[코드] = {"원화당": v, "고시일": d, "고시단위": 단위, "단위근거": 근거}
        print("%-10s %s (%s) · 고시단위 %d" % (코드, v, d, 단위))
    교차 = 교차계산(원)
    out.update({"기준일": a.기준일, "출처": 출처글,
                "원화고시": 원, "USD환산계수(1통화당 USD)": 교차,
                "주의": "731Y001 은 엔만 100엔당 값이다. 공식 창구에 항목이 없는 통화는 None(받는 창구 없음). "
                        "기준일 고시가 없으면 직전 거래일(고시일 칸에 표시). 옛 캐시 값은 종전 창구(하나은행 고시)일 수 있다"})
    os.makedirs(PEER, exist_ok=True)
    json.dump(out, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n1통화당 USD:", {k: (round(v, 6) if v else None) for k, v in 교차.items()})


if __name__ == "__main__":
    main()
