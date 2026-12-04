# -*- coding: utf-8 -*-
"""거시전망 — 물가 · 임금 · 실질 성장의 공개 전망을 한 번에 받아 가정(106 · 504 · 212)과 나란히 놓는다.

    python 스크립트/거시전망.py --date 2026-06-30 --country US
    python 스크립트/거시전망.py --가정 가정.json --country KR            # 날짜는 가정의 평가기준일, 끝에 정합 대조표
    python 스크립트/거시전망.py --date 2026-06-30 --country KR --오프라인   # 받아 둔 파일만 읽는다

왜 — `market_data.py` 의 거시지표는 물가 · 임금의 **직전 실적 한 값**만 받는다. 예측기간의 물가 · 임금 경로와 영구기간 값은 실적 한 값으로
  서지 않는다. 이 도구는 키 없이 열리는 공개 전망을 받아 연도별로 담고, 서로 묶인 가정 셋이 같은 세계를 말하는지 볼 재료를 낸다.

받는 것(모두 키 · 로그인 없이 열리는 주소. 2026-11-29 실측)
  IMF 세계경제전망(WEO)   소비자물가 상승률 · 실질 GDP 성장률 — 다섯 해 앞까지(한 판에서 두 나라가 같은 정의)
  OECD Economic Outlook   소비자물가 상승률 · 1인당 보상(수준에서 증가율을 셈한다) · 노동생산성(지수에서 증가율) · 잠재성장률 — 두 해 앞까지
  미국 재무부(US 만)      평가기준일 앞 마지막 영업일의 명목 10년 · 물가연동 10년 수익률 — 차이가 무위험이자율에 담긴 기대 물가다
산출 — `_raw/거시전망_{국가}_{평가기준일}.json`. 변수마다 연도별 값 · 장기값 · 출처 · 판 · 조회일 · 확인상태(「참고(공개 전망)」).
  **값을 가정에 넣지 않는다.** 가정을 정하는 것은 본선과 사람이다. 이 도구는 재료와 대조표까지다.

전망이 없을 때 — 전망을 받지 못했거나 판이 평가기준일 뒤면, **과거 평균이 앞으로도 유지된다**고 보는 값을 함께 낸다(`대체`). 평가기준일 앞 해까지의
  5년 평균이 기본이고 10년 평균을 곁에 둔다(한두 해의 급등락이 5년 평균을 끌면 둘이 벌어진다 — 그때는 벌어진 까닭을 근거에 적고 고른다).
  확인상태는 「참고(과거 평균 유지 가정)」 이다. 실적은 뒤 판에서 받아도 기준일 앞의 사실이라 쓴다. 전망이 있는 변수에도 과거 평균을 나란히 싣는다 —
  전망이 과거와 크게 다르면 그 까닭을 근거에 적을 재료다.
판(발간 시점) — IMF · OECD 는 최신 판만 준다. 판의 갱신일이 평가기준일보다 뒤면 확인상태가 「기준일 뒤 판」 이 되고 대조표에 그 사실이 실린다
  (기준일에는 없던 정보다 — 근거로 쓰지 않고 방향만 본다). OECD 는 판 이름만 주고 발간일을 주지 않는다 — 「발간일 미확인」 으로 남긴다.

정합 대조표(`--가정`) — 문턱으로 판정하지 않는다. 차이만 낸다(판정은 자체검사와 사람).
  ① 물가(106 영구 열)  대  IMF 장기값 · 무위험이자율에 담긴 기대 물가(US: 명목 − 물가연동 · KR: 받는 길이 없어 비운다)
  ② 임금(504)          =  물가(106) + 실질임금. 실질임금 몫을 노동생산성 전망과 견준다. 영구 열은 504 − 106
  ③ 영구성장률(212)    =  물가(106 영구 열) + 실질 성장. 내재 실질 성장을 IMF 장기 실질 성장 · OECD 잠재성장률과 견준다
  ④ 무위험이자율 − 106 영구 열 = 내재 실질금리. 실질 성장 전망과 견준다(장기로 둘은 가까워진다)
정의를 섞지 않는다 — 소비자물가(CPI)와 GDP 디플레이터 · 연준 목표의 PCE, 1인당 보상과 시간당 임금은 서로 다른 자다. 출처마다 정의를 적는다.
종료 코드 — 0 통과 / 2 입력 오류. 받지 못한 출처는 「확인 불가」 로 남기고 멈추지 않는다.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
try:
    from 종료코드 import 통과, 입력오류  # noqa: E402
except Exception:                                     # noqa: BLE001
    통과, 입력오류 = 0, 2

ISO3 = {"KR": "KOR", "US": "USA", "JP": "JPN", "CN": "CHN", "TW": "TWN", "DE": "DEU", "GB": "GBR", "FR": "FRA", "IN": "IND"}
IMF주소 = "https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.RES/WEO/+/%s.PCPIPCH+NGDP_RPCH.A"
IMF판주소 = "https://www.imf.org/external/datamapper/api/v1/indicators"
OECD주소 = ("https://sdmx.oecd.org/public/rest/data/OECD.ECO.MAD,DSD_EO@DF_EO,/%s.CPI_YTYPCT+WSST+PDTY+GDPVTR_ANNPCT.A"
          "?startPeriod=%d&format=csvfilewithlabels")
OECD판주소 = "https://sdmx.oecd.org/public/rest/dataflow/OECD.ECO.MAD/DSD_EO@DF_EO/latest"
재무부주소 = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/%d/all"
          "?type=%s&field_tdr_date_value=%d&page&_format=csv")
참고 = "참고(공개 전망)"
참고평균 = "참고(과거 평균 유지 가정)"
평균창 = (5, 10)          # 과거 평균의 창(해) — 앞이 기본, 뒤는 곁에 두는 대조


def 과거평균(연도별, T):
    """평가기준일이 든 해의 앞 해까지 n 해 평균 → {"5년": 값, "10년": 값, "끝해": "2025"}. 해가 모자라면 그 창은 싣지 않는다."""
    y0 = int(T[:4])
    낸 = {"끝해": str(y0 - 1)}
    for n in 평균창:
        값 = [연도별.get(str(y)) for y in range(y0 - n, y0)]
        if all(isinstance(v, (int, float)) for v in 값):
            낸["%d년" % n] = round(sum(값) / n, 6)
    return 낸


def 대체값(d, T):
    """변수 하나 → 가정의 재료로 먼저 볼 값. 기준일 앞 판의 전망이 있으면 그 장기값, 없거나 기준일 뒤 판이면 과거 5년 평균(없으면 10년)."""
    평 = d.get("과거평균") or {}
    if d.get("장기") is not None and (d.get("확인상태") or "").startswith(참고):
        return {"값": d["장기"], "방법": "공개 전망의 장기값(%s)" % (d.get("장기연도") or ""), "확인상태": d["확인상태"]}
    for n in 평균창:
        if 평.get("%d년" % n) is not None:
            return {"값": 평["%d년" % n], "방법": "과거 %d년 평균(%d~%s)이 유지된다고 본다" % (n, int(평["끝해"]) - n + 1, 평["끝해"]), "확인상태": 참고평균}
    return {"값": None, "방법": "전망도 과거 실적도 받지 못했다", "확인상태": "확인 불가"}


def _get(url, **kw):
    import requests                                    # noqa: PLC0415 — 오프라인이면 부르지 않는다
    r = requests.get(url, timeout=kw.pop("timeout", 60), **kw)
    r.raise_for_status()
    return r


def _못받음(출처, 까닭):
    return {"연도별": {}, "장기": None, "출처": 출처, "확인상태": "확인 불가", "비고": ("%s" % 까닭)[:160]}


def _판상태(갱신일, T):
    """판의 갱신일이 평가기준일 뒤면 「기준일 뒤 판」."""
    if not 갱신일:
        # 발간일을 주지 않는 출처 — 평가기준일이 조회일보다 반년 넘게 앞이면 지금 판은 기준일 뒤에 나왔을 수 있다(전망 판은 반년마다 바뀐다)
        if (dt.date.today() - dt.date.fromisoformat(T[:10])).days > 183:
            return "기준일 뒤 판일 수 있음(발간일 미확인 · 평가기준일이 조회일보다 반년 넘게 앞이다 — 근거로 쓰지 않는다)"
        return 참고 + " · 발간일 미확인"
    return 참고 if 갱신일 <= T else "기준일 뒤 판(%s 갱신 — 기준일에는 없던 정보다. 근거로 쓰지 않는다)" % 갱신일


def imf(iso3, T):
    """IMF WEO — {"물가": {...}, "실질성장": {...}}. 값은 소수(0.02 = 2%)."""
    j = _get(IMF주소 % iso3, headers={"Accept": "application/json"}).json()["data"]
    구 = j["structures"][0]
    지표 = [v.get("id") for v in next(d for d in 구["dimensions"]["series"] if d["id"] == "INDICATOR")["values"]]
    해 = [v.get("value") or v.get("id") for v in 구["dimensions"]["observation"][0]["values"]]
    자리 = [d["id"] for d in 구["dimensions"]["series"]].index("INDICATOR")
    판, 갱신 = "", ""
    try:
        p = _get(IMF판주소).json()["indicators"]["PCPIPCH"]
        판, 갱신 = p.get("source") or "", (p.get("last-modified") or "")[:10]
    except Exception:                                  # noqa: BLE001
        pass
    y0 = int(T[:4])
    낸 = {}
    for 키, 줄 in j["dataSets"][0]["series"].items():
        이름 = {"PCPIPCH": "물가", "NGDP_RPCH": "실질성장"}.get(지표[int(키.split(":")[자리])])
        if not 이름:
            continue
        값 = {}
        for i, v in 줄["observations"].items():
            try:
                y, x = int(해[int(i)]), float(v[0]) / 100.0
            except (TypeError, ValueError, IndexError):
                continue
            if y0 - 11 <= y:
                값[str(y)] = round(x, 6)
        끝 = max(값) if 값 else None
        낸[이름] = {"연도별": 값, "장기": 값.get(끝), "장기연도": 끝, "과거평균": 과거평균(값, T),
                  "출처": "IMF World Economic Outlook — %s" % ("소비자물가 상승률(기간 평균)" if 이름 == "물가" else "실질 GDP 성장률"),
                  "판": 판, "판갱신일": 갱신, "확인상태": _판상태(갱신, T), "정의": "CPI 기간 평균" if 이름 == "물가" else "실질 GDP"}
    return 낸


def _증가율(수준):
    해 = sorted(수준)
    return {y: round(수준[y] / 수준[p] - 1.0, 6) for p, y in zip(해, 해[1:]) if 수준[p]}


def oecd(iso3, T):
    """OECD Economic Outlook — 물가 · 1인당 보상 증가율 · 노동생산성 증가율 · 잠재성장률."""
    y0 = int(T[:4])
    글 = _get(OECD주소 % (iso3, y0 - 12)).text
    판 = ""
    try:
        m = re.search(r"<common:Name[^>]*>([^<]+)", _get(OECD판주소).text)
        판 = m.group(1) if m else ""
    except Exception:                                  # noqa: BLE001
        pass
    모 = {}
    for r in csv.DictReader(io.StringIO(글)):
        try:
            모.setdefault(r["MEASURE"], {})[r["TIME_PERIOD"]] = float(r["OBS_VALUE"])
        except (KeyError, ValueError):
            continue
    꼴 = {"CPI_YTYPCT": ("물가", lambda d: {y: round(v / 100.0, 6) for y, v in d.items()}, "CPI(전년 대비)"),
         "WSST": ("보상", _증가율, "1인당 보상(수준에서 셈한 증가율 — 시간당 임금과 다른 자다)"),
         "PDTY": ("노동생산성", _증가율, "노동생산성 지수에서 셈한 증가율"),
         "GDPVTR_ANNPCT": ("잠재성장", lambda d: {y: round(v / 100.0, 6) for y, v in d.items()}, "잠재 GDP 성장률(실질)")}
    낸 = {}
    for 코드, (이름, 셈, 정의) in 꼴.items():
        값 = 셈(모.get(코드) or {})
        끝 = max(값) if 값 else None
        낸[이름] = {"연도별": 값, "장기": 값.get(끝), "장기연도": 끝, "과거평균": 과거평균(값, T), "출처": "OECD Economic Outlook — %s" % 코드, "판": 판, "판갱신일": "",
                  "확인상태": _판상태("", T), "정의": 정의} if 값 else _못받음("OECD Economic Outlook — %s" % 코드, "값 없음")
    return 낸


def _재무부(T, 종류):
    """평가기준일 앞 마지막 영업일의 10년 수익률 → (값, 날짜). 연초라 그 해 행이 없으면 전년 파일."""
    날 = dt.date.fromisoformat(T[:10])
    for y in (날.year, 날.year - 1):
        글 = _get(재무부주소 % (y, 종류, y)).text
        좋은 = None
        for r in csv.DictReader(io.StringIO(글)):
            try:
                d = dt.datetime.strptime(r["Date"], "%m/%d/%Y").date()
                v = float(r.get("10 YR") or r.get("10 Yr") or "")
            except (KeyError, ValueError):
                continue
            if d <= 날 and (좋은 is None or d > 좋은[1]):
                좋은 = (v / 100.0, d)
        if 좋은 and (날 - 좋은[1]).days <= 7:
            return round(좋은[0], 6), 좋은[1].isoformat()
    raise ValueError("평가기준일 앞 7일 안의 행이 없다")


def 내재물가(T):
    """미 재무부 명목 10년 − 물가연동 10년(손익분기 물가)."""
    명, 날1 = _재무부(T, "daily_treasury_yield_curve")
    실, 날2 = _재무부(T, "daily_treasury_real_yield_curve")
    return {"값": round((1 + 명) / (1 + 실) - 1, 6), "명목10년": 명, "물가연동10년": 실, "기준일": min(날1, 날2),
            "출처": "미국 재무부 일별 수익률 곡선(명목 · 물가연동 10년)", "확인상태": "확인완료(시장 관측)",
            "정의": "(1 + 명목) ÷ (1 + 실질) − 1 — 유동성 · 물가위험 프리미엄이 섞여 있다. 설문 기대값과 다를 수 있다"}


def 받기(country, T, 오프라인=False):
    iso3 = ISO3.get(country.upper())
    if not iso3:
        raise ValueError("이 도구가 아는 나라가 아니다: %s (%s)" % (country, " · ".join(sorted(ISO3))))
    낸 = {"국가": country.upper(), "평가기준일": T, "조회일": dt.date.today().isoformat(),
         "소유": "거시전망.py — 공개 전망의 재료다. 가정 값이 아니다(가정은 본선과 사람이 정한다)"}
    for 이름, 부름 in (("IMF", lambda: imf(iso3, T)), ("OECD", lambda: oecd(iso3, T))):
        try:
            if 오프라인:
                raise RuntimeError("오프라인 지정")
            낸[이름] = 부름()
        except Exception as e:                         # noqa: BLE001
            낸[이름] = {"_못받음": _못받음(이름, e)}
    if country.upper() == "US":
        try:
            if 오프라인:
                raise RuntimeError("오프라인 지정")
            낸["무위험이자율_내재물가"] = 내재물가(T)
        except Exception as e:                         # noqa: BLE001
            낸["무위험이자율_내재물가"] = {"값": None, "확인상태": "확인 불가", "비고": ("%s" % e)[:160]}
    else:
        낸["무위험이자율_내재물가"] = {"값": None, "확인상태": "확인 불가",
                              "비고": "물가연동국고채 수익률을 키 · 로그인 없이 받는 길을 찾지 못했다(2026-11-29) — 사람이 채운다"}
    낸["대체"] = {"%s %s" % (출, 이름): 대체값(d, T) for 출 in ("IMF", "OECD") for 이름, d in (낸.get(출) or {}).items() if not 이름.startswith("_")}
    return 낸


# ── 정합 대조 ────────────────────────────────────────────────────────────────────────────────────────────────

def _n(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _가정줄(가정, 번호, 시="기준"):
    v = ((가정.get("가정") or {}).get(번호) or {}).get(시)
    return v if isinstance(v, dict) else {}


def _시점(가정, 번호, 시="기준"):
    v = (가정.get("시점가정") or {}).get(번호)
    return _n(v.get(시)) if isinstance(v, dict) else _n(v)


def _집(d, *키):
    for k in 키:
        d = d.get(k) if isinstance(d, dict) else None
    return d


def 대조(가정, 재료):
    """가정(106 · 504 · 212 · Rf)과 받은 전망을 나란히 → [(이름, 가정 값, 견줄 값, 차, 풀이)]. 판정하지 않는다."""
    물 = _가정줄(가정, "106")
    임 = _가정줄(가정, "504")
    g = _시점(가정, "212")
    rf = _n(_집(가정.get("WACC") or {}, "영구기간", "Rf"))
    물TV, 임TV = _n(물.get("TV")), _n(임.get("TV"))
    예 = [c for c in 물 if c != "TV"]
    평 = lambda d: (sum(_n(d.get(c)) or 0.0 for c in 예 if _n(d.get(c)) is not None) /                     # noqa: E731
                   max(1, sum(1 for c in 예 if _n(d.get(c)) is not None))) if 예 else None
    줄 = []

    def 더(이름, a, b, 풀이):
        줄.append((이름, a, b, (a - b) if (a is not None and b is not None) else None, 풀이))
    imf물, imf성 = _집(재료, "IMF", "물가") or {}, _집(재료, "IMF", "실질성장") or {}
    o생, o잠, o보 = _집(재료, "OECD", "노동생산성") or {}, _집(재료, "OECD", "잠재성장") or {}, _집(재료, "OECD", "보상") or {}
    내 = _n(_집(재료, "무위험이자율_내재물가", "값"))
    더("① 물가 영구 열(106) 대 IMF 장기 물가(%s)" % (imf물.get("장기연도") or "—"), 물TV, _n(imf물.get("장기")),
      "영구 열의 물가는 그 통화의 장기 기대 물가다. " + (imf물.get("확인상태") or ""))
    for n in 평균창:
        더("① 물가 영구 열(106) 대 과거 %d년 평균 물가(~%s)" % (n, (imf물.get("과거평균") or {}).get("끝해") or "—"), 물TV, _n((imf물.get("과거평균") or {}).get("%d년" % n)),
          "전망이 없거나 기준일 뒤 판이면 과거 평균이 유지된다고 본다. 5년과 10년이 크게 벌어지면 급등락한 해가 평균을 끈 것이다")
    더("① 물가 영구 열(106) 대 무위험이자율에 담긴 기대 물가", 물TV, 내,
      "현금흐름의 물가와 할인율의 물가는 같은 값이어야 한다(명목 대 명목)" if 내 is not None else "받지 못했다 — 사람이 채운다")
    if 임:
        실예 = (평(임) - 평(물)) if (평(임) is not None and 평(물) is not None) else None
        더("② 예측기간 실질임금 상승(504 평균 − 106 평균) 대 OECD 노동생산성 증가율(%s)" % (o생.get("장기연도") or "—"), 실예, _n(o생.get("장기")),
          "임금 = 물가 + 실질임금. 실질임금이 생산성보다 오래 빨리 오르면 인건비율이 한 방향으로만 간다")
        더("② 예측기간 임금(504 평균) 대 OECD 1인당 보상 증가율(%s)" % (o보.get("장기연도") or "—"), 평(임), _n(o보.get("장기")),
          "1인당 보상은 경제 전체의 평균이다. 회사 · 산업의 차는 근거에 적는다")
        더("② 영구 열 실질임금 상승(504 − 106)", (임TV - 물TV) if (임TV is not None and 물TV is not None) else None, 0.0,
          "영구기간에 임금이 물가보다 빨리 오르면 그만큼의 인당 생산성 향상(인원 증가 < 물량 증가)이 가정에 있어야 한다")
    실g = ((1 + g) / (1 + 물TV) - 1) if (g is not None and 물TV is not None) else None
    더("③ 영구성장률(212)에 담긴 실질 성장 대 IMF 장기 실질 성장(%s)" % (imf성.get("장기연도") or "—"), 실g, _n(imf성.get("장기")),
      "영구성장률 = 물가 + 실질 성장. 실질이 음수면 영구히 줄어드는 회사를 뜻한다 — 근거에 그렇게 적혀 있어야 한다")
    더("③ 영구성장률(212)에 담긴 실질 성장 대 OECD 잠재성장률(%s)" % (o잠.get("장기연도") or "—"), 실g, _n(o잠.get("장기")),
      "한 회사가 경제 전체보다 영구히 빨리 자랄 수 없다")
    실r = ((1 + rf) / (1 + 물TV) - 1) if (rf is not None and 물TV is not None) else None
    더("④ 내재 실질금리(영구기간 Rf − 106 영구 열) 대 IMF 장기 실질 성장", 실r, _n(imf성.get("장기")),
      "장기로 실질금리와 실질 성장은 가까워진다. 크게 벌어지면 Rf 와 106 이 다른 물가를 말하고 있을 수 있다")
    return 줄


def _퍼(v):
    return "—" if v is None else "%.2f%%" % (v * 100)


def 화면(재료, 대조줄=None):
    L = ["거시 전망 — %s · 평가기준일 %s · 조회 %s" % (재료["국가"], 재료["평가기준일"], 재료["조회일"])]
    for 출 in ("IMF", "OECD"):
        for 이름, d in (재료.get(출) or {}).items():
            if 이름.startswith("_"):
                L.append("  %s — 확인 불가: %s" % (출, d.get("비고")))
                continue
            해 = sorted(d.get("연도별") or {})
            L.append("  %s %-6s %s  [%s · %s]" % (출, 이름, " · ".join("%s %s" % (y, _퍼(d["연도별"][y])) for y in 해[-7:]),
                                               d.get("판") or "판 미확인", d.get("확인상태")))
            평 = d.get("과거평균") or {}
            대 = (재료.get("대체") or {}).get("%s %s" % (출, 이름)) or {}
            L.append("      과거 평균(~%s) %s · 먼저 볼 값 %s — %s" % (평.get("끝해") or "—", " · ".join("%s %s" % (k, _퍼(평[k])) for k in ("5년", "10년") if k in 평) or "해가 모자람",
                                                      _퍼(대.get("값")), 대.get("방법") or ""))
    내 = 재료.get("무위험이자율_내재물가") or {}
    if 내.get("값") is not None:
        L.append("  무위험이자율에 담긴 기대 물가 %s (명목 10년 %s − 물가연동 10년 %s · %s)" % (_퍼(내["값"]), _퍼(내["명목10년"]), _퍼(내["물가연동10년"]), 내["기준일"]))
    else:
        L.append("  무위험이자율에 담긴 기대 물가 — %s" % (내.get("비고") or "확인 불가"))
    if 대조줄:
        L.append("정합 대조(차이만 낸다 — 판정은 자체검사와 사람)")
        for 이름, a, b, 차, 풀이 in 대조줄:
            L.append("  %s: 가정 %s · 견줄 값 %s · 차 %s" % (이름, _퍼(a), _퍼(b), "—" if 차 is None else "%+.2f%%p" % (차 * 100)))
            L.append("      %s" % 풀이)
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="물가 · 임금 · 실질 성장의 공개 전망과 가정 대조")
    ap.add_argument("--date", "--평가기준일", dest="date", default=None)
    ap.add_argument("--country", required=True, help="KR · US · …(ISO 두 글자)")
    ap.add_argument("--가정", default=None, help="가정 JSON — 날짜를 비우면 메타.평가기준일을 쓰고, 끝에 정합 대조표를 낸다")
    ap.add_argument("--out", default=None, help="기본: (가정 곁 또는 작업 폴더의) _raw/거시전망_{국가}_{평가기준일}.json")
    ap.add_argument("--refresh", action="store_true", help="받아 둔 파일이 있어도 다시 받는다")
    ap.add_argument("--오프라인", action="store_true")
    a = ap.parse_args(argv)
    가정 = None
    try:
        if a.가정:
            with io.open(a.가정, encoding="utf-8") as f:
                가정 = json.load(f)
        T = a.date or ((가정 or {}).get("메타") or {}).get("평가기준일")
        if not T:
            raise ValueError("평가기준일이 없다(--date 또는 --가정)")
        dt.date.fromisoformat(T[:10])
        if a.country.upper() not in ISO3:
            raise ValueError("이 도구가 아는 나라가 아니다: %s" % a.country)
    except (OSError, ValueError) as e:
        sys.stderr.write("거시전망 입력 오류 — %s\n" % e)
        return 입력오류
    곁 = os.path.join(os.path.dirname(os.path.abspath(a.가정)) if a.가정 else os.getcwd(), "_raw")
    곳 = a.out or os.path.join(곁, "거시전망_%s_%s.json" % (a.country.upper(), T[:10]))
    if os.path.exists(곳) and not a.refresh:
        with io.open(곳, encoding="utf-8") as f:
            재료 = json.load(f)
        print("받아 둔 파일을 읽었다(다시 받으려면 --refresh): %s" % 곳)
    else:
        재료 = 받기(a.country, T[:10], a.오프라인)
        os.makedirs(os.path.dirname(os.path.abspath(곳)) or ".", exist_ok=True)
        with io.open(곳, "w", encoding="utf-8", newline="\n") as f:
            json.dump(재료, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("쓴 곳: %s" % 곳)
    print(화면(재료, 대조(가정, 재료) if 가정 else None))
    return 통과


if __name__ == "__main__":
    sys.exit(main())
