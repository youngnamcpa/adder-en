# -*- coding: utf-8 -*-
"""짝기저율 — 변수 짝이 실제 회사들에서 어떻게 함께 움직였나(정합 검사의 실증 기준).

왜 만들었나
  정합 경로표(`정합경로.py`)의 문턱은 모두 판단값이었다(성장하면 CAPEX 가 상각을 넘는가 · 늘어난 매출이 매출총이익률보다 많이 남지 않는가 …).
  문헌은 방향만 주고 수를 주지 않는다. 이 도구는 전 상장사 패널에서 **같은 성장대의 실제 회사들이 그 짝에서 어디에 있었나**를 재어 분위로 낸다.
  정합 경로표가 이 산출을 읽으면 「이 조합은 같은 성장대 회사 n곳 가운데 아래에서 몇 %」 를 적고, 드문 쪽 끝(기본 10%)을 문턱으로 쓴다.
  값을 정하지 않는다. 드물다는 것은 틀렸다는 뜻이 아니라 근거를 적어야 하는 자리라는 뜻이다.

무엇을 재나 — 창 = 바탕 해 T0 에서 k 해 뒤(k = 5 · 3). 창마다 매출 연 성장으로 성장대를 가른다(축소 · 정체 · 성장 · 고성장 — 경계는 설정)
  상각대비투자      창 안 CAPEX 합 ÷ 감가상각비 합(현금흐름표에 감가상각비를 따로 적은 회사만 — 적다)
  상각대비투자_추정  창 안 CAPEX 합 ÷ (CAPEX 합 − 유형자산 증가) — 처분 · 손상 · 환산을 닳은 몫으로 본 추정
  투자율배수        창 안 CAPEX ÷ 매출 을 바탕 해까지 세 해의 CAPEX ÷ 매출 로 나눈 값
  회전율배수        매출 ÷ 유형자산 의 끝 해 값 ÷ 바탕 해 값
  증분이익률초과    (Δ영업이익 ÷ Δ매출) − 바탕 해까지 세 해의 매출총이익률 최고(매출이 는 창만)
  이익률변화        영업이익률 끝 해 − 바탕 해(포인트)
  판관비율변화      (매출 − 매출원가 − 영업이익) ÷ 매출 의 끝 해 − 바탕 해(포인트)
  운전자본증분      Δ(매출채권 + 재고자산 − 매입채무) ÷ Δ매출
  운전자본율변화    (매출채권 + 재고자산 − 매입채무) ÷ 매출 의 끝 해 − 바탕 해(포인트)
  그리고 한 해 사이의 줄 변동(성장대와 무관): 회전일 셋 · 매출원가율 · 판관비율의 전년 대비 상대 변동 크기

읽는 것 — `{공용}/기저율/일괄/상세_{연도}.csv`(`dart_일괄패널.py` 가 전자공시 「재무정보 일괄다운로드」 로 지은 국내 전 상장사 패널 · 비금융 · 연결 우선)
  또는 `--받기표본` 이 지은 표본 패널(`{공용}/기저율/일괄_표본/`).
  **키트에 실린 `짝기저율_KR.json` 은 표본판이다** — 씨앗 20261129 로 고른 600곳 가운데 자료가 있던 410곳 · 2019~2025(그 앞 해는 이 API 가 거의 주지 않았다) ·
  5해 창 599개 · 3해 창 1,256개. 사용자가 공용 캐시에 더 큰 패널로 지은 것이 있으면 그것을 먼저 읽는다.
  규칙 빈도(`규칙_…`) — 정합 경로표의 「이 회사의 실적 범위」 규칙을 바탕 해까지 세 해를 실적으로 보고 실제 회사에 대 보았을 때 선 몫.
내는 것 — `{공용}/기저율/짝기저율_KR.json` : {형식 · 만든날 · 패널(해 · 회사 수) · 설정 · 창{k: {성장대: {지표: {n · 분위}}}} · 한해변동{지표: {n · 분위}}}
사용
    python 스크립트/짝기저율.py --받기표본 600 --짓기              # 표본 패널을 받아(OpenDART 인증키) 공용 캐시에 짓는다
    python 스크립트/짝기저율.py --짓기 [--자리 <폴더>] [--낼 경로.json]
    python 스크립트/짝기저율.py --보기 [--창 5]
종료 코드 — 0 통과 · 2 입력오류(패널 없음). 표준 라이브러리만 쓴다. 회사 · 업종 이름은 이 도구에 없다.

한계 — 국내 상장사만이다(미국 패널은 없다). 살아남아 그 해들에 공시한 회사만 잡힌다(생존 편향). 창이 겹친다(같은 회사가 여러 창에 든다 — 분위는 독립 표본의 것이 아니다).
  인원과 무형자산은 이 패널에 없다. 금융업은 뺐다. 업종을 가르지 않았다(표본이 얇아진다).
"""
from __future__ import annotations

import argparse
import csv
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
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
try:
    from 종료코드 import 통과, 입력오류  # noqa: E402
except Exception:                                    # noqa: BLE001
    통과, 입력오류 = 0, 2

형식 = "짝기저율/1"
# 결과를 보기 전에 정한 값이다. 바꾸면 산출의 `설정` 에 남는다
설정 = {
    "창": (5, 3),
    "성장대": (("축소", None, -0.02), ("정체", -0.02, 0.02), ("성장", 0.02, 0.10), ("고성장", 0.10, None)),
    "매출하한": 1e10,            # 바탕 해 매출이 이 값(원) 아래면 뺀다(작은 분모가 비율을 튀게 한다)
    "매출변화하한": 0.05,        # 증분 비율은 |Δ매출| 이 바탕 해 매출의 이 비율을 넘는 창만
    "분위": (5, 10, 25, 50, 75, 90, 95),
    "표본하한": 30,              # 칸의 표본이 이 수 아래면 분위를 내지 않는다
}
수열 = ("매출액", "매출원가", "영업이익", "유형자산", "매출채권", "재고자산", "매입채무", "CAPEX", "감가상각비")


def 공용자리():
    return os.environ.get("DCF_공용캐시") or os.environ.get("DCF_SHARED_CACHE") or os.path.join(os.path.expanduser("~"), ".dcf캐시")


def _수(v):
    try:
        s = ("%s" % v).replace(",", "").strip()
        return float(s) if s else None
    except (TypeError, ValueError):
        return None


def 패널읽기(자리):
    """{종목코드: {연도: {열: 값}}} · 해 목록. 통화가 원이 아닌 줄은 뺀다."""
    회사, 해들 = {}, []
    for p in sorted(glob.glob(os.path.join(자리, "상세_*.csv"))):
        m = re.search(r"상세_(\d{4})\.csv$", p)
        if not m:
            continue
        y = int(m.group(1))
        해들.append(y)
        with io.open(p, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                c = (r.get("종목코드") or "").strip().zfill(6)
                if not c.strip("0") or (r.get("통화") or "KRW").strip().upper() not in ("KRW", ""):
                    continue
                회사.setdefault(c, {})[y] = {k: _수(r.get(k)) for k in 수열}
    return 회사, sorted(해들)


def 분위(xs, ps=None):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return {}
    out = {}
    for p in (ps or 설정["분위"]):
        i = (len(xs) - 1) * p / 100.0
        a, b = int(i), min(int(i) + 1, len(xs) - 1)
        out["P%d" % p] = xs[a] + (xs[b] - xs[a]) * (i - a)
    return out


def 자리찾기(xs, v):
    """v 가 xs 에서 아래로부터 몇 분의 몇인가(0~1). xs 는 정렬된 목록."""
    import bisect
    return bisect.bisect_right(xs, v) / float(len(xs)) if xs else None


def _비(a, b):
    return (a / b) if (a is not None and b not in (None, 0)) else None


def _운전(r):
    if r is None or None in (r.get("매출채권"), r.get("재고자산"), r.get("매입채무")):
        return None
    return r["매출채권"] + r["재고자산"] - r["매입채무"]


def 성장대(g):
    for 이름, lo, hi in 설정["성장대"]:
        if (lo is None or g >= lo) and (hi is None or g < hi):
            return 이름
    return None


def 창지표(연도별, T0, k):
    """한 회사의 한 창 → (성장대, {지표: 값}) 또는 None."""
    a, b = 연도별.get(T0), 연도별.get(T0 + k)
    if not a or not b or not a.get("매출액") or not b.get("매출액") or a["매출액"] < 설정["매출하한"] or b["매출액"] <= 0:
        return None
    g = (b["매출액"] / a["매출액"]) ** (1.0 / k) - 1
    대 = 성장대(g)
    안 = [연도별.get(T0 + i) for i in range(1, k + 1)]
    앞 = [연도별.get(T0 - i) for i in (0, 1, 2)]
    v = {"매출연성장": g}
    if all(r and r.get("CAPEX") is not None for r in 안):
        capex = sum(abs(r["CAPEX"]) for r in 안)
        if all(r.get("감가상각비") for r in 안):
            상각 = sum(abs(r["감가상각비"]) for r in 안)
            if 상각 > 0:
                v["상각대비투자"] = capex / 상각
        # 현금흐름표에 감가상각비를 따로 적지 않는 회사가 많다(조정 항목을 묶어 적는다). 유형자산 잔액의 변화로 닳은 몫을 되짚는다:
        # 닳은 몫 = CAPEX 합 − 유형자산 증가(처분 · 손상 · 환산을 닳은 몫으로 본 추정이다)
        if a.get("유형자산") and b.get("유형자산") and capex > 0:
            닳 = capex - (b["유형자산"] - a["유형자산"])
            if 닳 > 0.05 * capex:
                v["상각대비투자_추정"] = capex / 닳
        매합 = sum(r["매출액"] or 0 for r in 안)
        앞율 = [abs(r["CAPEX"]) / r["매출액"] for r in 앞 if r and r.get("CAPEX") is not None and r.get("매출액")]
        if 매합 > 0 and 앞율 and sum(앞율) > 0:
            v["투자율배수"] = (capex / 매합) / (sum(앞율) / len(앞율))
    if a.get("유형자산") and b.get("유형자산"):
        v["회전율배수"] = (b["매출액"] / b["유형자산"]) / (a["매출액"] / a["유형자산"])
    d매 = b["매출액"] - a["매출액"]
    큰변화 = abs(d매) >= 설정["매출변화하한"] * a["매출액"]
    if a.get("영업이익") is not None and b.get("영업이익") is not None:
        v["이익률변화"] = b["영업이익"] / b["매출액"] - a["영업이익"] / a["매출액"]
        총 = [1 - r["매출원가"] / r["매출액"] for r in 앞 if r and r.get("매출원가") is not None and r.get("매출액")]
        if 큰변화 and d매 > 0 and 총:
            v["증분이익률초과"] = (b["영업이익"] - a["영업이익"]) / d매 - max(총)
        if a.get("매출원가") is not None and b.get("매출원가") is not None:
            v["판관비율변화"] = ((b["매출액"] - b["매출원가"] - b["영업이익"]) / b["매출액"]
                             - (a["매출액"] - a["매출원가"] - a["영업이익"]) / a["매출액"])
    na, nb = _운전(a), _운전(b)
    if na is not None and nb is not None:
        v["운전자본율변화"] = nb / b["매출액"] - na / a["매출액"]
        if 큰변화:
            v["운전자본증분"] = (nb - na) / d매
    # 정합 경로표의 「이 회사의 실적 범위」 규칙이 실제 회사에서 얼마나 자주 섰나(1 = 섰다 · 0 = 안 섰다) — 바탕 해까지 세 해를 실적으로 본다
    def 범(f):
        xs = []
        for r in 앞:
            try:
                x = f(r) if r else None
            except (TypeError, ZeroDivisionError):
                x = None
            if x is not None:
                xs.append(x)
        return (min(xs), max(xs)) if len(xs) >= 2 else None
    def 끝값(f):
        try:
            return f(b)
        except (TypeError, ZeroDivisionError):
            return None
    폭 = 0.15
    f회 = lambda r: r["매출액"] / r["유형자산"]                                          # noqa: E731
    f판 = lambda r: (r["매출액"] - r["매출원가"] - r["영업이익"]) / r["매출액"]              # noqa: E731
    f운 = lambda r: _운전(r) / r["매출액"]                                               # noqa: E731
    R, x = 범(f회), 끝값(f회)
    if R and x is not None:
        v["규칙_회전율이 실적 최고의 1.15배를 넘는다"] = 1.0 if x > R[1] * (1 + 폭) else 0.0
    R, x = 범(f판), 끝값(f판)
    if R and x is not None:
        v["규칙_판관비율이 실적 최저보다 0.5%p 넘게 낮다"] = 1.0 if x < R[0] - 0.005 else 0.0
        v["규칙_판관비율이 실적 최고보다 0.5%p 넘게 높다"] = 1.0 if x > R[1] + 0.005 else 0.0
    R, x = 범(f운), 끝값(f운)
    if R and x is not None:
        v["규칙_순운전자본율이 실적 범위를 15% 넘게 벗어난다"] = 1.0 if (x < R[0] - abs(R[0]) * 폭 or x > R[1] + abs(R[1]) * 폭) else 0.0
    if "증분이익률초과" in v:
        v["규칙_증분 영업이익률이 실적 매출총이익률 최고를 넘는다"] = 1.0 if v["증분이익률초과"] > 0 else 0.0
    if "운전자본증분" in v and d매 > 0:
        v["규칙_매출이 느는데 운전자본이 준다"] = 1.0 if v["운전자본증분"] < 0 else 0.0
    if "상각대비투자_추정" in v:
        v["규칙_CAPEX 가 상각(추정)의 1.02배에 못 미친다"] = 1.0 if v["상각대비투자_추정"] < 1.02 else 0.0
        v["규칙_CAPEX 가 상각(추정)의 0.95배에 못 미친다"] = 1.0 if v["상각대비투자_추정"] < 0.95 else 0.0
    return 대, v


def 한해변동(연도별):
    """한 회사의 전년 대비 줄 변동(상대 크기) → {지표: [값…]}."""
    out = {}
    for y in sorted(연도별):
        a, b = 연도별.get(y - 1), 연도별[y]
        if not a or not a.get("매출액") or not b.get("매출액") or a["매출액"] < 설정["매출하한"]:
            continue

        def 둘(f):
            try:
                x, z = f(a), f(b)
            except (TypeError, ZeroDivisionError):
                return None
            return abs(z / x - 1) if (x and x > 0 and z is not None and z > 0) else None
        for 이름, f in (("매출채권회전일", lambda r: r["매출채권"] / r["매출액"]),
                       ("재고자산회전일", lambda r: r["재고자산"] / r["매출원가"]),
                       ("매입채무회전일", lambda r: r["매입채무"] / r["매출원가"]),
                       ("매출원가율", lambda r: r["매출원가"] / r["매출액"]),
                       ("판관비율", lambda r: (r["매출액"] - r["매출원가"] - r["영업이익"]) / r["매출액"])):
            v = 둘(f)
            if v is not None:
                out.setdefault(이름, []).append(v)
    return out


def 표본받기(자리, 수, 씨앗=20261129, 부터=2015, 까지=None, 줄기=3):
    """OpenDART 의 단일회사 전체 재무제표(fnlttSinglAcntAll)로 상장사 표본의 사업보고서 본표 항목을 받아 `상세_{연도}.csv` 를 짓는다.
    전자공시 「재무정보 일괄다운로드」 가 스크립트 요청에 파일을 주지 않아(2026-11-29 실측) 둔 길이다. 인증키(`OPENDART_API_KEY`)를 쓴다.
    상장 이력이 있는 회사 목록에서 씨앗으로 섞어 앞에서 `수` 곳을 고른다(같은 씨앗이면 같은 표본). 세 해 잇달아 자료가 없는 회사는 건너뛴다.
    회사 · 해마다 받은 값은 `자리/원/` 에 남아 다시 돌리면 이어 받는다. 하루 한도(약 2만 건)에 닿으면 멈춘다. → 해별 행 수."""
    import random
    import time
    import zipfile
    import xml.etree.ElementTree as ET
    from concurrent.futures import ThreadPoolExecutor
    import requests                                           # noqa: PLC0415
    import dart_일괄패널 as P                                 # noqa: PLC0415 — 항목 코드 대응표와 CSV 머리를 함께 쓴다
    키 = (os.environ.get("OPENDART_API_KEY") or "").strip()
    if not 키:
        raise ValueError("OPENDART_API_KEY 가 없다 — `python 스크립트/준비점검.py --저장 OPENDART_API_KEY`")
    H = {"User-Agent": "DCF-research/1.0"}
    까지 = 까지 or datetime.date.today().year - 1
    os.makedirs(os.path.join(자리, "원"), exist_ok=True)
    명부 = os.path.join(자리, "corp.json")
    if not os.path.exists(명부):
        r = requests.get("https://opendart.fss.or.kr/api/corpCode.xml", params={"crtfc_key": 키}, headers=H, timeout=120)
        z = zipfile.ZipFile(io.BytesIO(r.content))
        L = [{"corp": e.findtext("corp_code"), "name": e.findtext("corp_name"), "stock": (e.findtext("stock_code") or "").strip()}
             for e in ET.fromstring(z.read(z.namelist()[0])).iter("list")]
        L = [x for x in L if len(x["stock"]) == 6 and x["stock"].isdigit()]
        with io.open(명부, "w", encoding="utf-8") as f:
            json.dump(L, f, ensure_ascii=False)
    with io.open(명부, encoding="utf-8") as f:
        L = json.load(f)
    random.Random(씨앗).shuffle(L)
    표본 = L[:수]
    표 = {"BS": ("BS",), "PL": ("IS", "CIS"), "CF": ("CF",)}
    멈춤 = []

    def 한(corp, y):
        q = os.path.join(자리, "원", "%s_%d.json" % (corp, y))
        if os.path.exists(q):
            with io.open(q, encoding="utf-8") as f:
                return json.load(f)
        if 멈춤:
            return {}
        out = {"구분": None}
        for fs in ("CFS", "OFS"):
            j = {"status": "err"}
            for i in range(3):
                try:
                    j = requests.get("https://opendart.fss.or.kr/api/fnlttSinglAcntAll.json", headers=H, timeout=40,
                                     params={"crtfc_key": 키, "corp_code": corp, "bsns_year": str(y), "reprt_code": "11011", "fs_div": fs}).json()
                    break
                except Exception:                            # noqa: BLE001 — 예외 글에 키가 든 주소가 실릴 수 있다
                    time.sleep(2 * (i + 1))
            if j.get("status") == "020":
                멈춤.append("하루 한도")
                return {}
            if j.get("status") != "000" or not j.get("list"):
                continue
            out["구분"] = "연결" if fs == "CFS" else "별도"
            out["통화"] = j["list"][0].get("currency") or "KRW"
            for 항, (후보, 어느) in P.항목코드.items():
                for c in 후보:
                    v = next((x.get("thstrm_amount") for x in j["list"] if x.get("account_id") == c and x.get("sj_div") in 표[어느]
                              and (x.get("thstrm_amount") or "").strip() not in ("", "-")), None)
                    if v is not None:
                        out[항], out[항 + "코드"] = v.replace(",", ""), c
                        break
            break
        with io.open(q, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False)
        return out

    def 회사(x):
        빈 = 0
        for y in range(까지, 부터 - 1, -1):
            d = 한(x["corp"], y)
            빈 = 빈 + 1 if not d.get("구분") else 0
            if 빈 >= 3 or 멈춤:
                break
    with ThreadPoolExecutor(줄기) as ex:
        list(ex.map(회사, 표본))
    행수 = {}
    for y in range(부터, 까지 + 1):
        with io.open(os.path.join(자리, "상세_%d.csv" % y), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=P.상세머리)
            w.writeheader()
            n = 0
            for x in 표본:
                q = os.path.join(자리, "원", "%s_%d.json" % (x["corp"], y))
                if not os.path.exists(q):
                    continue
                with io.open(q, encoding="utf-8") as g:
                    d = json.load(g)
                if not d.get("구분") or not d.get("매출액"):
                    continue
                r = {h: d.get(h, "") for h in P.상세머리}
                r.update({"종목코드": x["stock"], "회사명": x["name"], "재무제표구분": d["구분"], "통화": d.get("통화", "KRW")})
                w.writerow(r)
                n += 1
        행수[y] = n
    if 멈춤:
        print("  멈춤 — %s. 내일 같은 명령으로 이어 받는다" % 멈춤[0])
    return 행수


def 짓기(자리):
    회사, 해들 = 패널읽기(자리)
    if not 회사:
        raise ValueError("패널이 없다(%s 에 상세_{연도}.csv 가 없다) — `python 스크립트/dart_일괄패널.py --받기` 로 받는다" % 자리)
    낸 = {"형식": 형식, "만든날": datetime.date.today().isoformat(), "국가": "KR",
         "패널": {"해": 해들, "회사수": len(회사), "출처": "전자공시 재무정보 일괄다운로드(dart_일괄패널.py) — 비금융 · 연결 우선"},
         "설정": {k: (list(v) if isinstance(v, tuple) else v) for k, v in 설정.items()}, "창": {}, "한해변동": {},
         "한계": "국내 상장사 · 생존 편향 · 창이 겹친다 · 업종을 가르지 않았다 · 인원과 무형자산은 없다"}
    for k in 설정["창"]:
        모 = {}
        창수 = 0
        for c, 연도별 in 회사.items():
            for T0 in 해들:
                r = 창지표(연도별, T0, k)
                if not r or not r[0]:
                    continue
                창수 += 1
                for 이름, v in r[1].items():
                    모.setdefault(r[0], {}).setdefault(이름, []).append(v)
                    모.setdefault("전체", {}).setdefault(이름, []).append(v)
        낸["창"]["%d" % k] = {"창수": 창수, "성장대": {
            대: {이름: (dict(n=len(xs), 빈도=(sum(xs) / len(xs)) if len(xs) >= 설정["표본하한"] else None) if 이름.startswith("규칙_")
                      else dict(n=len(xs), **(분위(xs) if len(xs) >= 설정["표본하한"] else {}))) for 이름, xs in sorted(d.items())}
            for 대, d in 모.items()}}
    변 = {}
    for 연도별 in 회사.values():
        for 이름, xs in 한해변동(연도별).items():
            변.setdefault(이름, []).extend(xs)
    낸["한해변동"] = {이름: dict(n=len(xs), **분위(xs, (50, 75, 90, 95))) for 이름, xs in sorted(변.items())}
    return 낸


def 읽기(곳=None):
    """정합 경로표가 부르는 읽개 → 산출 사전 또는 None. 차례: 준 곳 → 공용 캐시에 사용자가 지은 것 → 키트에 실린 표본판(`짝기저율_KR.json`)."""
    for p in ([곳] if 곳 else [os.path.join(공용자리(), "기저율", "짝기저율_KR.json"), os.path.join(여기, "짝기저율_KR.json")]):
        try:
            with io.open(p, encoding="utf-8") as f:
                j = json.load(f)
            if j.get("형식") == 형식:
                return j
        except (OSError, ValueError):
            continue
    return None


def 자리(칸_, v):
    """값 v 가 그 칸의 분포에서 아래로부터 몇 분의 몇인가(분위 일곱 점을 곧게 이어 어림한다). 끝 밖은 0.03 · 0.97 로 둔다."""
    점 = sorted((int(k[1:]) / 100.0, x) for k, x in 칸_.items() if k.startswith("P"))
    if not 점 or v is None:
        return None
    if v <= 점[0][1]:
        return 0.03
    if v >= 점[-1][1]:
        return 0.97
    for (p0, x0), (p1, x1) in zip(점, 점[1:]):
        if x0 <= v <= x1:
            return p0 + (p1 - p0) * ((v - x0) / (x1 - x0) if x1 > x0 else 0.5)
    return None


def 칸(산출, k, 대, 지표):
    """그 창 · 성장대 · 지표의 분위 사전(표본이 얇으면 None)."""
    d = (((((산출 or {}).get("창") or {}).get("%d" % k) or {}).get("성장대") or {}).get(대) or {}).get(지표)
    return d if (d and "P10" in d) else None


def 화면(낸, k=5):
    L = ["짝기저율 — 국내 상장사 %d곳 · %d~%d · %d해 창 %d개" % (낸["패널"]["회사수"], 낸["패널"]["해"][0], 낸["패널"]["해"][-1], k,
                                                  낸["창"]["%d" % k]["창수"])]
    꼴 = {"상각대비투자": "배", "상각대비투자_추정": "배", "투자율배수": "배", "회전율배수": "배", "매출연성장": "율", "증분이익률초과": "율", "이익률변화": "율",
         "판관비율변화": "율", "운전자본증분": "율", "운전자본율변화": "율"}

    def 글(v, f):
        return ("%.2f" % v) if f == "배" else ("%+.1f%%" % (v * 100))
    for 대 in [x[0] for x in 설정["성장대"]] + ["전체"]:
        d = 낸["창"]["%d" % k]["성장대"].get(대) or {}
        L.append("")
        L.append("[%s]" % 대)
        for 이름 in ("상각대비투자", "상각대비투자_추정", "투자율배수", "회전율배수", "증분이익률초과", "이익률변화", "판관비율변화", "운전자본증분", "운전자본율변화"):
            x = d.get(이름)
            if not x or "P10" not in x:
                L.append("  %-12s 표본 %s — 얇다" % (이름, (x or {}).get("n", 0)))
                continue
            L.append("  %-13s n=%-5d P10 %s · P25 %s · P50 %s · P75 %s · P90 %s" % (
                이름, x["n"], 글(x["P10"], 꼴[이름]), 글(x["P25"], 꼴[이름]), 글(x["P50"], 꼴[이름]), 글(x["P75"], 꼴[이름]), 글(x["P90"], 꼴[이름])))
    L.append("")
    L.append("[정합 경로표의 규칙이 실제 회사에서 선 빈도 — 바탕 해까지 세 해를 실적으로 보았을 때]")
    대들 = [x[0] for x in 설정["성장대"]] + ["전체"]
    이름들 = sorted({n for 대 in 대들 for n in (낸["창"]["%d" % k]["성장대"].get(대) or {}) if n.startswith("규칙_")})
    for 이름 in 이름들:
        칸들 = []
        for 대 in 대들:
            x = (낸["창"]["%d" % k]["성장대"].get(대) or {}).get(이름) or {}
            칸들.append("%s %s" % (대, ("%.0f%%(n=%d)" % (x["빈도"] * 100, x["n"])) if x.get("빈도") is not None else "얇다"))
        L.append("  %s — %s" % (이름[3:], " · ".join(칸들)))
    L.append("")
    L.append("[한 해 사이의 줄 변동 — 전년 대비 상대 크기]")
    for 이름, x in 낸["한해변동"].items():
        L.append("  %-10s n=%-6d P50 %.1f%% · P75 %.1f%% · P90 %.1f%% · P95 %.1f%%" % (이름, x["n"], x["P50"] * 100, x["P75"] * 100, x["P90"] * 100, x["P95"] * 100))
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="짝기저율 — 변수 짝이 실제 회사들에서 어떻게 함께 움직였나")
    ap.add_argument("--받기표본", type=int, default=0, metavar="N", help="OpenDART API 로 상장사 표본 N 곳의 본표 항목을 받아 표본 패널을 짓는다(인증키 · 수십 분)")
    ap.add_argument("--짓기", action="store_true")
    ap.add_argument("--보기", action="store_true")
    ap.add_argument("--자리", default=None, help="상세_{연도}.csv 가 있는 폴더(기본: 공용 캐시의 기저율/일괄)")
    ap.add_argument("--낼", default=None)
    ap.add_argument("--창", type=int, default=5)
    a = ap.parse_args(argv)
    낼 = a.낼 or os.path.join(공용자리(), "기저율", "짝기저율_KR.json")
    if a.받기표본:
        자 = a.자리 or os.path.join(공용자리(), "기저율", "일괄_표본")
        try:
            행 = 표본받기(자, a.받기표본)
        except ValueError as e:
            print("짝기저율 입력 오류 — %s" % e, file=sys.stderr)
            return 입력오류
        print("표본 패널 — %s · 해별 회사 수 %s" % (자, " · ".join("%d: %d" % kv for kv in sorted(행.items()))))
        if not a.짓기:
            return 통과
        a.자리 = 자
    if a.짓기:
        try:
            낸 = 짓기(a.자리 or os.path.join(공용자리(), "기저율", "일괄"))
        except ValueError as e:
            print("짝기저율 입력 오류 — %s" % e, file=sys.stderr)
            return 입력오류
        os.makedirs(os.path.dirname(os.path.abspath(낼)), exist_ok=True)
        with io.open(낼, "w", encoding="utf-8", newline="\n") as f:
            json.dump(낸, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("쓴 곳: %s" % 낼)
    else:
        낸 = 읽기(낼)
        if not 낸:
            print("짝기저율 입력 오류 — 산출이 없다(%s). `--짓기` 를 먼저 돌린다" % 낼, file=sys.stderr)
            return 입력오류
    print(화면(낸, a.창))
    return 통과


if __name__ == "__main__":
    sys.exit(main())
