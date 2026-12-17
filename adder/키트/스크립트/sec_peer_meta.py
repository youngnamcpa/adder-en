# -*- coding: utf-8 -*-
"""후보 티커의 CIK·SIC·거래소·최근 제출 서류를 받아 _raw/peers/sub_{TICKER}.json 에 캐시한다.

싼~중간 층 사이의 도구다. 티커→CIK 는 company_tickers.json(캐시)에서 역조회하고,
CIK→SIC·거래소·회계연도말은 submissions 에서 읽는다. 캐시가 있으면 재조회하지 않는다.

사용:  python 스크립트/sec_peer_meta.py --tickers MARA,RIOT,CLSK [--기준일 2025-12-01]

시점 자료(과거 시점 평가). 메타에 「접수일표」(최근 제출의 접수번호와 접수일)와 「첫제출」(옛 쪽 목록 filings.files 의
가장 이른 제출까지 본 첫 제출일)을 함께 남긴다. 후보표가 frames 값의 접수번호를 평가기준일 T 와 대 보고, T 뒤 첫 제출 회사(T 에 상장 전)를 가린다.
「상장추정」 은 상장 · 정기 공시 양식(8-A12B · 424B4 · 10-Q · 10-K · 20-F 따위)의 첫 제출일이다(철회한 옛 S-1 만 있는 회사를 가린다).
`--기준일`(T)을 주면 이 칸들이 없는 옛 캐시를 다시 받고, 상장추정이 T 뒤인 회사를 화면에 적는다. 없으면 옛 동작 그대로다.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
import time

import requests

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEER = os.environ.get("DCF_PEER_CACHE") or os.path.join(ROOT, "_raw", "peers")   # 사슬 `--캐시` 가 환경변수로 닿는다(종전에는 하위 도구가 키트 _raw/peers 에 썼다)
os.makedirs(PEER, exist_ok=True)

contact = os.environ.get("SEC_CONTACT_EMAIL")
if not contact:
    sys.exit("환경변수 SEC_CONTACT_EMAIL 이 없습니다.")
H = {"User-Agent": "DCF-research %s" % contact, "Accept-Encoding": "gzip, deflate"}


def get(url, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers=H, timeout=60)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(1.0 * (i + 1))
    return None


def 티커표():
    p = os.path.join(PEER, "company_tickers.json")
    if os.path.exists(p):
        m = json.load(io.open(p, encoding="utf-8"))
    else:
        r = get("https://www.sec.gov/files/company_tickers.json")
        if r is None:
            sys.exit("company_tickers.json 조회 실패")
        m = {}
        for _, v in r.json().items():
            m.setdefault(str(int(v["cik_str"])), []).append(v["ticker"])
        json.dump(m, io.open(p, "w", encoding="utf-8"), ensure_ascii=False)
    rev = {}
    for cik, ts in m.items():
        for t in ts:
            rev[t.upper()] = int(cik)
    return rev


상장추정판 = 4                # 옛 쪽 목록까지 양식을 본 판. 이 값이 다른 캐시는 --기준일 회차에서 다시 받는다
EDGAR하한 = "1997-01-01"       # 이 날 앞 첫 접수는 EDGAR 이전 상장일 수 있다(상장경과년은 하한)
EDGAR하한_외국 = "2003-01-01"  # 외국 발행인 전자 제출 의무(2002-11) 무렵. 20-F · 40-F 를 내는 회사는 이 날로 본다
상장양식 = ("8-A12B", "8-A12G", "424B1", "424B4", "10-Q", "10-K", "10-KT", "20-F", "40-F")


def meta(tic, rev, 시점=False):
    p = os.path.join(PEER, "sub_%s.json" % tic)
    옛 = None
    if os.path.exists(p):
        d = json.load(io.open(p, encoding="utf-8"))
        # 상장추정판이 다른 옛 캐시는 기준일 없이도 다시 받는다(후보표 상장경과년이 그 칸을 쓴다)
        if (d.get("상장추정판") == 상장추정판 and (not 시점 or "접수일표" in d)) or d.get("실패"):
            return d, "캐시"
        옛 = d
    cik = rev.get(tic) or (옛 or {}).get("cik")
    if cik is None:
        return {"ticker": tic, "실패": "company_tickers.json 에 티커 없음"}, "실패"
    r = get("https://data.sec.gov/submissions/CIK%010d.json" % cik)
    if r is None:
        if 옛 is not None:
            # 다시 받기에 실패하면(오프라인) 옛 캐시로 물러난다. 파일은 그대로 두고 표식만 단다.
            # 상장추정 칸이 없으니 후보표 상장경과년은 확인 불가로 선다(sec_peer_사슬._상장경과)
            return dict(옛, 다시받기실패="submissions 조회 실패: 옛 캐시(상장추정판 %s)로 물러남" % 옛.get("상장추정판")), "캐시"
        return {"ticker": tic, "cik": cik, "실패": "submissions 조회 실패"}, "실패"
    s = r.json()
    rec = s["filings"]["recent"]
    폼 = {}
    for i in range(len(rec["form"])):
        f = rec["form"][i]
        if f in ("10-K", "20-F", "40-F", "10-Q") and f not in 폼:
            폼[f] = {"reportDate": rec["reportDate"][i], "filingDate": rec["filingDate"][i]}
    d = {"ticker": tic, "cik": cik, "name": s.get("name"),
         "sic": s.get("sic"), "sicDescription": s.get("sicDescription"),
         "exchanges": s.get("exchanges"), "tickers": s.get("tickers"),
         "fiscalYearEnd": s.get("fiscalYearEnd"),
         "stateOfIncorporation": s.get("stateOfIncorporation"),
         "최근서류": 폼,
         "제출건수": len(rec["form"]),
         "최초제출": min(rec["filingDate"]) if rec["filingDate"] else None}
    # 시점 자료 칸 둘: 최초제출(최근 목록만 본 값)은 옛 뜻 그대로 두고 따로 적는다
    옛쪽 = [x.get("filingFrom") for x in (s["filings"].get("files") or []) if x.get("filingFrom")]
    d["첫제출"] = min([x for x in 옛쪽 + [d["최초제출"]] if x]) if (옛쪽 or d["최초제출"]) else None
    d["접수일표"] = {rec["accessionNumber"][i]: rec["filingDate"][i] for i in range(len(rec["form"]))}
    # 상장추정: 상장 · 정기 공시 양식의 첫 제출일. 첫 제출만 보면 철회한 옛 신고서(S-1)가 있는 회사가 오래 상장한 회사로 읽힌다(YSWY 2021 S-1 · 2026 상장)
    상장 = [(rec["filingDate"][i], rec["form"][i]) for i in range(len(rec["form"])) if rec["form"][i] in 상장양식]
    # 최근 목록은 약 1,000건에서 끊긴다. 오래 상장한 회사는 그 안의 첫 정기 공시가 몇 해 전이다.
    # 옛 쪽 목록(filings.files)을 받아 양식까지 보고 첫 상장양식 접수를 찾는다
    옛실패 = []
    for x in (s["filings"].get("files") or []):
        이름 = x.get("name")
        if not 이름:
            continue
        rr = get("https://data.sec.gov/submissions/%s" % 이름)
        if rr is None:
            옛실패.append(이름)
            continue
        o = rr.json()
        상장 += [(o["filingDate"][i], o["form"][i]) for i in range(len(o.get("form") or [])) if o["form"][i] in 상장양식]
        time.sleep(0.15)
    첫 = min(상장) if 상장 else (None, None)
    if 상장 and not 옛실패:
        d["상장추정"], d["상장추정근거"] = 첫[0], "상장양식"
    elif 옛쪽:
        # 옛 쪽 목록을 못 받았다. 옛 쪽 첫 날을 쓰되 「옛쪽추정」 표식을 단다(양식을 모른다 · 철회 S-1 · Form D 만 있던 시절일 수 있다)
        d["상장추정"], d["상장추정근거"] = min(옛쪽 + [x[0] for x in 상장]), "옛쪽추정"
    elif 상장:
        d["상장추정"], d["상장추정근거"] = 첫[0], "상장양식"
    else:
        d["상장추정"], d["상장추정근거"] = None, "없음"
    # EDGAR 전자 제출 의무는 국내 발행인 1993~1996 년, 외국 발행인(20-F · 40-F) 2002 년에 들어왔다. 그 무렵 첫 접수는 상장일이 아니라 하한이다
    d["상장추정양식"] = 첫[1] if d["상장추정근거"] == "상장양식" else None
    외국 = any(f in ("20-F", "40-F") for _, f in 상장)          # 20-F · 40-F 를 내는 외국 발행인
    하한 = EDGAR하한_외국 if 외국 else EDGAR하한
    d["상장추정하한"] = bool(d["상장추정"] and d["상장추정"] < 하한)
    d["상장추정판"] = 상장추정판
    json.dump(d, io.open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return d, "신규"


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--tickers", required=True)
    ap.add_argument("--기준일", "--평가기준일", dest="기준일", default=None,
                    help="평가기준일 T YYYY-MM-DD: 접수일표 · 상장추정 칸이 없는 캐시를 다시 받고 T 에 상장 전인 회사를 적는다(없으면 옛 동작)")
    a = ap.parse_args()
    상장전, 옛판 = [], []
    rev = 티커표()
    캐, 신, 실 = 0, 0, []
    print("%-7s %-6s %-34s %-30s %-10s %-6s %s"
          % ("티커", "SIC", "SIC설명", "회사명", "거래소", "FY말", "최근 연차보고"))
    for t in [x.strip().upper() for x in a.tickers.split(",") if x.strip()]:
        d, how = meta(t, rev, 시점=bool(a.기준일))
        if how == "캐시":
            캐 += 1
        elif how == "신규":
            신 += 1
            time.sleep(0.2)
        if d.get("실패"):
            실.append((t, d["실패"]))
            print("%-7s %s" % (t, "*** 실패: " + d["실패"]))
            continue
        if d.get("다시받기실패"):
            옛판.append(t)
        elif a.기준일 and (d.get("상장추정") or "9999") > a.기준일:
            상장전.append((t, d.get("상장추정") or "없음"))
        연차 = d["최근서류"].get("10-K") or d["최근서류"].get("20-F") or d["최근서류"].get("40-F") or {}
        폼명 = ("10-K" if "10-K" in d["최근서류"] else
              "20-F" if "20-F" in d["최근서류"] else
              "40-F" if "40-F" in d["최근서류"] else "-")
        print("%-7s %-6s %-34s %-30s %-10s %-6s %s %s"
              % (t, d.get("sic"), str(d.get("sicDescription"))[:34],
                 str(d.get("name"))[:30],
                 # exchanges 안에 null 이 섞인 제출인이 있다(예: 한 곳에서
                 # TypeError 로 전체 루프가 죽어 뒤 후보가 통째로 안 받아졌다).
                 ",".join(x for x in (d.get("exchanges") or []) if x)[:10],
                 d.get("fiscalYearEnd"), 폼명, 연차.get("reportDate", "-")))
    print("\n캐시 %d · 신규 %d · 실패 %d" % (캐, 신, len(실)))
    if 상장전:
        print("평가기준일 %s 뒤 첫 제출(T 에 상장 전) %d곳: %s" % (a.기준일, len(상장전), " · ".join("%s(%s)" % x for x in 상장전)))
    if 옛판:
        print("다시 받기 실패로 옛 캐시를 쓴 %d곳(상장경과년 · 상장 전 판정 확인 불가): %s" % (len(옛판), " · ".join(옛판)))
    for t, why in 실:
        print("  실패 %s: %s" % (t, why))


if __name__ == "__main__":
    main()
