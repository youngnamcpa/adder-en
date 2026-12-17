# -*- coding: utf-8 -*-
"""갭해석 — 평가기준일 종가와 이 평가의 값이 벌어진 자리를 값을 바꾸지 않고 가른다(1.1.3).

    python 스크립트/갭해석.py <가정.json> [--낼 _raw/갭해석.json] [--자리 <회차 폴더>]
    python 스크립트/갭해석.py 지수받기 <가정.json> [--자리 <회차 폴더>]      # 레터_지수.csv(대표 지수 일봉 · F 앞 ~ T) — 네트워크
    python 스크립트/갭해석.py 배수띠받기 <가정.json> [--자리 <회차 폴더>]    # _raw/자기배수.json(월봉 종가 × 공시 이익 · 지난 10해) — 네트워크

**기준 · 비관 · 낙관 시나리오의 값을 바꾸지 않는다.** 엔진(엔진.계산)이 낸 값만 읽고, 보조 판은 엔진으로 따로 셈해 곁에 적는다.
설정은 `스크립트/갭해석설정.json` 한 곳이다(문턱 · 할인 몫 · 분위 · 지수). 회사 · 업종 이름은 이 도구에 없다.

  ① 위치(범위 밖 신호)   종가가 비관 ~ 낙관 주당가치 밖이면 「범위 밖」(아래 · 위). 로그 위치 = ln(종가 ÷ 비관) ÷ ln(낙관 ÷ 비관) — 0 비관 · 1 낙관
  ② 시장변동(날짜 둘)    재무 자료 기준일 F 종가 기준 갭 ln(F 종가 ÷ (기준 주당 ÷ 이월계수)) · 평가기준일 T 종가 기준 갭 ln(T 종가 ÷ 기준 주당) ·
                         같은 기간 대표 지수(표시통화 시장 — 국내 KOSPI · 미국 S&P 500)의 로그 변동. 지수가 문턱(로그 ±15%)을 넘게 움직였으면
                         「T 시장 자료(내재 ERP · CRP · 국채)를 평가기준일 판으로 다시 받았는지」 경보. 지수는 회차 폴더의 `레터_지수.csv`(date,close)
  ③ 지주(보조 시나리오)  지분성 비영업 순평가(관계기업 · 장기투자 · 지분 줄) ÷ 주주가치 ≥ 문턱(20%) 이거나 원고 `관측.종속기업` 에 상장 회사가 있으면
                         할인 판(30% · 50%) · 상장 지분 시가 대조(SOTP 한 줄) · 비지배 대칭 대안(그 부문을 더한 배수와 같은 배수로 비지배를 뺀다).
                         브리지는 선형이라 판마다 Δ주당 = −Δ주주가치(재무기준일) × 이월계수 × 환산배율 ÷ 적용주식수 — 평가 차손에는 세효과가 없다(엔진과 같다)
  ④ 배수 대조            모델 값 · 종가가 뜻하는 EV/EBIT(내년 · 실적) · PER(내년 — 근사)와 동종(유사기업 βU 재료의 회사) 실적 EV/EBIT · PER 분포.
                         모델 값의 실적 EV/EBIT 가 동종 사분위 밖이면 「압축」 표시(동종 셋 미만이면 표시하지 않는다). 동종 내년 배수는 컨센서스 없이 비운다
  ⑤ 시나리오 폭          비관 · 낙관의 매출 연평균 증가율 · 마지막 해 영업이익률을 과거 실적 분포(실적 열 + 원고 `관측.실측분포`)의 10 ~ 90 분위와 견준다.
                         폭이 좁으면 경보 · 현재 마진 외삽 판(영구기간 영업이익률 = 최근 실적 열) · 범위 밖이면 「시장 판」(종가 쪽 시나리오의 영구 영업이익률을
                         과거 실적 분위 끝으로) · 이름표 「○○년 수준」 과 그 해 실적 · 이름표의 방향 말과 가정 값의 방향 대조
  ⑥ 영구성장률 짝        `엔진/민감도.g짝판` — ERP 출처의 끝 성장 · g 상한(영구기간 무위험이자율) · 영구 ROIC > 영구 WACC 면 「g = 무위험 근처」 판
  ⑦ 첫 두 해 폭          첫 두 연간 예측 해의 비관 ~ 낙관 폭(매출 증가율 · 영업이익률)을 회사 과거 1년 변화 분포(10 ~ 90 분위 폭)와 회사 매출 전망 실현
                         오차(`관측.가이던스실현` · `_raw/가이던스실현.json`)에 견준다. 좁으면 경보 글(자체검사 89). 폭은 바꾸지 않는다
  ⑧ 시장 기대의 자리      종가에서 역산한 예측기간 매출 연평균 증가율 · 영구기간 영업이익률이 국내 공시 분위표(`기저율표_KR.json` — 원화 회사)의 같은
                         크기 회사 분포에서 어디인가(「100곳 가운데 상위 n곳」). 미국 · 원화 밖 회사는 표가 없어 해당 없음
  ⑨ 영구가치 점검표      영구가치 비중 · g 대 물가(J09 목표) · 명목 성장(영구기간 무위험이자율) · 다시 투자하는 몫 × 새 투자 수익률 = g · 마지막 예측 해
                         영업이익률이 회사 과거 범위 안인가 · 마지막 예측 해 설비투자 대 감가상각(자체검사 90)
  ⑩ 자기 과거 배수 띠     `_raw/자기배수.json`(`배수띠받기` — 월봉 종가 × 공시 이익) 지난 해들의 연말 PER · EV/EBIT 띠와 기준 주당가치 · 종가가 뜻하는
                         같은 정의의 배수의 자리
  ⑪ 비교 대상 수          배수 대조의 비교 대상 가운데 핵심 유사기업이 한 곳뿐이면 경보 글(자체검사 91)

산출 가정 곁 `_raw/갭해석.json` — 「갭해석/1」: 형식 · 만든날 · 가정해시 · 평가기준일 · 위치 · 시장변동 · 지주 · 배수 · 시나리오폭 · 영구짝 ·
근거리폭 · 시장기대 · 영구점검 · 자기배수 · 동종수 · 신호[] ·
값을바꿈: false. 레터는 장부 키 「파일:갭해석:…」 로 숫자를 부른다(게이트가 해시로 같은 파일인지 본다).
종료 코드 — 0 통과 · 2 입력오류(가정 파일 없음 · JSON 깨짐 · 엔진 계산 실패).
"""
from __future__ import annotations

import argparse
import csv
import datetime
import glob
import hashlib
import io
import json
import math
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 입력오류  # noqa: E402

형식 = "갭해석/1"
산출이름 = "갭해석.json"
설정파일 = os.path.join(여기, "갭해석설정.json")
지분성격줄 = ("8", "105", "111", "112", "113")          # 11번 — 관계기업(원천 20) · 장기투자자산(23) · 지분 줄(110 + v) — `엔진/noa.지분성격줄` 과 같은 자리


def 설정():
    try:
        with io.open(설정파일, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _n(x):
    if x is None or isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) or math.isinf(v) else v


def _ln(a, b):
    a, b = _n(a), _n(b)
    return math.log(a / b) if (a and b and a > 0 and b > 0) else None


def 분위(xs, q):
    """선형 보간 분위(0 ~ 1). 비면 None."""
    xs = sorted(x for x in xs if _n(x) is not None)
    if not xs:
        return None
    if len(xs) == 1:
        return xs[0]
    k = (len(xs) - 1) * q
    lo, hi = int(math.floor(k)), int(math.ceil(k))
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def 관할(가정):
    m = (가정.get("메타") or {}) if isinstance(가정, dict) else {}
    k = ("%s" % (m.get("관할") or "")).strip().upper()
    if k:
        return k
    return {"KRW": "KR", "USD": "US"}.get(("%s" % (m.get("표시통화") or "KRW")).strip().upper(), "기타")


def _요(R):
    return R.get("요약") or {}


def 주당계수(가정, R):
    """재무기준일 주주가치 1(금액 단위)이 평가기준일 주당가치를 얼마나 움직이나 — 이월계수(이월 판 · 적용일 때) × 환산배율 ÷ 적용주식수."""
    요 = _요(R)
    배 = float(((가정.get("메타") or {}).get("환산배율")) or 1)
    주 = _n(요.get("적용주식수"))
    이 = _n(요.get("이월계수")) if 요.get("이월적용", True) and _n(요.get("이월계수")) else 1.0
    return (이 * 배 / 주) if 주 else None


def 재무기준일주주(R):
    요 = _요(R)
    v = _n(요.get("재무기준일주주가치"))
    return v if v is not None else _n(요.get("주주가치"))


# ══════════════════════════════════════════════════════════════════ ① 위치
def 위치(R들, 종가):
    비, 기, 낙 = (_n(_요(R들[s]).get("주당가치")) for s in ("비관", "기준", "낙관"))
    p = _n(종가)
    out = {"비관": 비, "기준": 기, "낙관": 낙, "종가": p, "로그위치": None, "범위": None}
    if p is None or 비 is None or 낙 is None:
        out["까닭"] = "종가 또는 시나리오 주당가치가 없다"
        return out
    lo, hi = min(비, 낙), max(비, 낙)
    out["범위"] = "아래" if p < lo else ("위" if p > hi else "안")
    if 비 > 0 and 낙 > 0 and p > 0 and abs(math.log(낙 / 비)) > 1e-12:
        out["로그위치"] = math.log(p / 비) / math.log(낙 / 비)
    out["기준갭"] = _ln(p, 기)
    return out


# ══════════════════════════════════════════════════════════════════ ② 시장변동(날짜 둘)
def _csv줄(p):
    try:
        import 레터궤적 as _궤                              # noqa: PLC0415 — 레터_주가.csv 와 같은 꼴(「#」 주석 · date,close)
        return _궤.읽기(p)
    except Exception:                                    # noqa: BLE001
        return None


def _그날앞(줄, 날):
    """날짜 차례 [[날, 값]] 에서 그날(없으면 그 앞 마지막 거래일)의 (날, 값)."""
    앞 = [(d, v) for d, v in (줄 or []) if ("%s" % d)[:10] <= 날]
    return 앞[-1] if 앞 else (None, None)


def 시장변동(가정, R, 자리, 설=None, 종가=None):
    설 = 설 or 설정()
    s = 설.get("시장변동") or {}
    import 기준일 as _기                                    # noqa: PLC0415
    경 = _기.자료경계(가정)
    if not 경.get("이월"):
        return {"날짜둘": False}
    F, T = 경["F"], 경["T"]
    out = {"날짜둘": True, "F": F, "T": T, "문턱로그": float(s.get("문턱로그") or 0.15), "경보": []}
    기주 = _n(_요(R).get("주당가치"))
    이 = _n(R.get("2.DCF", {}).get("164")) or _n(_요(R).get("이월계수")) or 1.0
    VF = (기주 / 이) if 기주 is not None and 이 else None
    주 = _csv줄(os.path.join(자리, "레터_주가.csv")) or {}
    Fd, F종 = _그날앞(주.get("줄"), F)
    Td, T종 = _그날앞(주.get("줄"), T)
    if _n(종가) is not None:
        T종 = _n(종가)
    out.update({"F주당": VF, "T주당": 기주, "F종가": F종, "F종가일": Fd, "T종가": T종, "이월계수": 이,
                "F갭": _ln(F종, VF), "T갭": _ln(T종, 기주), "주가로그": _ln(T종, F종), "주가출처": 주.get("출처")})
    if out["F갭"] is not None and out["T갭"] is not None:
        out["갭변동"] = out["T갭"] - out["F갭"]
    if F종 is None:
        out["경보"].append("재무 자료 기준일 종가를 못 읽었다(레터_주가.csv 가 없거나 그 날 앞 거래일이 없다) — F 갭을 셈하지 않았다")
    관 = 관할(가정)
    지설 = (s.get("지수") or {}).get(관) or {}
    out["지수이름"] = 지설.get("이름")
    지 = _csv줄(os.path.join(자리, s.get("파일") or "레터_지수.csv")) or {}
    if 지.get("줄"):
        a, av = _그날앞(지["줄"], F)
        b, bv = _그날앞(지["줄"], T)
        out.update({"지수F": av, "지수F일": a, "지수T": bv, "지수T일": b, "지수로그": _ln(bv, av), "지수출처": 지.get("출처") or 지설.get("출처")})
        if out["지수로그"] is not None and out.get("주가로그") is not None:
            out["지수밖로그"] = out["주가로그"] - out["지수로그"]
    else:
        out["지수로그"] = None
        out["경보"].append("대표 지수(%s) 일봉을 못 읽었다 — `python 스크립트/갭해석.py 지수받기 <가정>` 이 회차 폴더에 %s 를 쓴다"
                         % (지설.get("이름") or 관, s.get("파일") or "레터_지수.csv"))
    if out.get("지수로그") is not None and abs(out["지수로그"]) > out["문턱로그"]:
        근 = json.dumps(가정.get("WACC근거") or {}, ensure_ascii=False)
        out["T판표지"] = T in 근
        out["경보"].append("재무 자료 기준일과 평가기준일 사이 %s 지수가 로그 %+.1f%% 움직였다(문턱 ±%.0f%%) — T 시장 자료(내재 ERP · CRP · 국채)를 "
                         "평가기준일 판으로 다시 받았는지 본다%s" % (out.get("지수이름") or "대표", 100 * out["지수로그"], 100 * out["문턱로그"],
                                                         "" if out["T판표지"] else " — WACC 근거에 평가기준일(%s) 표지가 없다" % T))
    return out


def 지수받기(가정, 자리, 설=None):
    """레터_지수.csv — 표시통화 시장의 대표 지수 일봉(F 앞 30일 ~ T). 국내 KOSPI(국내 플랫폼사 지수 창구) · 미국 S&P 500(야후 ^GSPC). → (경로, 줄 수)."""
    import urllib.request                                   # noqa: PLC0415
    import urllib.parse                                     # noqa: PLC0415
    import 기준일 as _기                                    # noqa: PLC0415
    설 = 설 or 설정()
    s = 설.get("시장변동") or {}
    관 = 관할(가정)
    지설 = (s.get("지수") or {}).get(관)
    if not 지설:
        raise ValueError("관할 %s 의 대표 지수가 설정에 없다(갭해석설정.json 「시장변동.지수」)" % 관)
    F, T = _기.재무기준일(가정), _기.평가기준일(가정)
    시작 = F - datetime.timedelta(days=30)
    줄 = []
    if 관 == "KR":
        u = ("https://api.finance.naver.com/siseJson.naver?symbol=%s&requestType=1&startTime=%s&endTime=%s&timeframe=day"
             % (지설["코드"], 시작.strftime("%Y%m%d"), T.strftime("%Y%m%d")))
        글 = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "ignore")
        for 행 in 글.splitlines():
            칸 = [c.strip().strip("'\"[] ") for c in 행.split(",")]
            if len(칸) >= 5 and 칸[0].isdigit() and len(칸[0]) == 8:
                줄.append(("%s-%s-%s" % (칸[0][:4], 칸[0][4:6], 칸[0][6:]), float(칸[4])))
    else:
        p1 = int(datetime.datetime(시작.year, 시작.month, 시작.day, tzinfo=datetime.timezone.utc).timestamp())
        p2 = int(datetime.datetime(T.year, T.month, T.day, tzinfo=datetime.timezone.utc).timestamp()) + 86400
        u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1d" % (urllib.parse.quote(지설["코드"]), p1, p2)
        d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8"))
        r = ((d.get("chart") or {}).get("result") or [None])[0] or {}
        ts, cl = r.get("timestamp") or [], (((r.get("indicators") or {}).get("quote") or [{}])[0].get("close") or [])
        for t, c in zip(ts, cl):
            if c is not None:
                줄.append((datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date().isoformat(), float(c)))
    줄 = sorted(x for x in 줄 if x[0] <= T.isoformat())
    if not 줄:
        raise ValueError("지수 일봉을 받지 못했다 — 비슷한 값으로 메우지 않는다")
    p = os.path.join(자리, s.get("파일") or "레터_지수.csv")
    with io.open(p, "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("# %s 일별 지수. 출처 %s. 조회일 %s\n" % (지설.get("이름"), 지설.get("출처"), datetime.date.today().isoformat()))
        f.write("date,close\n")
        for d, c in 줄:
            f.write("%s,%s\n" % (d, c))
    return p, len(줄)


# ══════════════════════════════════════════════════════════════════ ③ 지주
def _비영업H(R, 키):
    비 = ((R.get("NOA") or {}).get("비영업")) or {}
    v = 비.get(키, 비.get(int(키)) if 키.isdigit() else None)
    return _n((v or {}).get("H")) if isinstance(v, dict) else None


def 종속표(가정):
    """원고 `관측.종속기업` [{이름, 종류(종속 · 관계 · 지분), 지분율, 상장, 시가총액, 장부, 순자산, 비지배장부, 배수, 출처, 기준일}] — 꼴이 맞는 줄만."""
    v = (가정.get("관측") or {}).get("종속기업")
    if isinstance(v, dict):
        v = v.get("표") or v.get("줄") or []
    return [x for x in (v or []) if isinstance(x, dict) and ("%s" % (x.get("이름") or "")).strip()]


def 지주(가정, R, 설=None):
    설 = 설 or 설정()
    s = 설.get("지주") or {}
    요 = _요(R)
    주F = 재무기준일주주(R)
    지분 = sum(v for v in (_비영업H(R, k) for k in 지분성격줄) if v)
    비지배 = _n((R.get("NOA") or {}).get("H35")) or 0.0
    몫 = (지분 / 주F) if 주F and 주F > 0 else None
    비몫 = (비지배 / 주F) if 주F and 주F > 0 else None
    표 = 종속표(가정)
    상장 = [x for x in 표 if x.get("상장") is True]
    문, 비문 = float(s.get("지분몫문턱") or 0.20), float(s.get("비지배몫문턱") or 0.05)
    계 = 주당계수(가정, R)
    기주 = _n(요.get("주당가치"))
    out = {"지분성": 지분, "주주가치F": 주F, "지분몫": 몫, "비지배": 비지배, "비지배몫": 비몫, "문턱": 문, "비지배문턱": 비문,
           "종속기업수": len(표), "상장수": len(상장), "주당계수": 계, "기준주당": 기주}
    out["발동"] = bool((몫 is not None and 몫 >= 문) or 상장)
    out["표요건"] = bool((몫 is not None and 몫 >= 문) or (비몫 is not None and 비몫 >= 비문))
    까 = []
    if 몫 is not None and 몫 >= 문:
        까.append("지분성 비영업이 주주가치의 %.0f%%(문턱 %.0f%%)" % (100 * 몫, 100 * 문))
    if 상장:
        까.append("상장 종속 · 관계기업 %d곳" % len(상장))
    out["발동까닭"] = 까
    if not out["발동"] or 계 is None or 기주 is None:
        return out
    out["할인판"] = [{"할인": d, "주당": 기주 - d * 지분 * 계, "변화": (-d * 지분 * 계 / 기주) if 기주 else None}
                  for d in (s.get("할인") or [0.30, 0.50])]
    원57 = None
    try:
        from 엔진.읽개 import _기준일값, 축내기                # noqa: PLC0415
        원57 = _n(_기준일값(가정, 57, 축내기(가정)))
    except Exception:                                        # noqa: BLE001
        원57 = None
    조정률 = (비지배 / 원57) if 원57 else 1.0
    out["비지배조정률"] = 조정률
    관계차, 비지배차, 대칭차, 줄 = 0.0, 0.0, 0.0, []
    for x in 표:
        종 = ("%s" % (x.get("종류") or "종속")).strip()
        율, 시총 = _n(x.get("지분율")), _n(x.get("시가총액"))
        if 율 is not None and 율 > 1:
            율 = 율 / 100.0
        장부, 비장 = _n(x.get("장부")), _n(x.get("비지배장부"))
        한 = {"이름": "%s" % x.get("이름"), "종류": 종, "지분율": 율, "상장": x.get("상장") is True, "시가총액": 시총, "장부": 장부, "비지배장부": 비장}
        if 한["상장"] and 시총 is not None and 율 is not None:
            if 종 == "종속":
                if 비장 is not None:
                    한["비지배시가"] = 시총 * (1 - 율)
                    비지배차 += 한["비지배시가"] - 비장 * 조정률
            elif 장부 is not None:
                한["지분시가"] = 시총 * 율
                관계차 += 한["지분시가"] - 장부
        배 = _n(x.get("배수"))
        if 배 is None and 종 == "종속" and 시총 is not None and _n(x.get("순자산")):
            배 = 시총 / _n(x.get("순자산"))
        if 배 is not None and 비장 is not None and 종 == "종속":
            한["배수"] = 배
            대칭차 += 비장 * (배 - 조정률)
        줄.append(한)
    out["표"] = 줄
    if any(r.get("지분시가") is not None or r.get("비지배시가") is not None for r in 줄):
        out["시가대조"] = {"관계차": 관계차, "비지배차": 비지배차, "주당": 기주 + (관계차 - 비지배차) * 계,
                       "식": "기준 주당 + (상장 관계 · 지분의 시가 지분 − 장부 − (상장 종속의 비지배 시가 − 비지배 장부 × 조정률)) × 주당계수"}
    if any(r.get("배수") is not None for r in 줄):
        out["대칭"] = {"차": 대칭차, "주당": 기주 - 대칭차 * 계,
                     "식": "비지배는 그 부문을 더한 배수로 뺀다 — 기준 주당 − Σ 비지배 장부 × (배수 − 조정률) × 주당계수"}
    return out


def 배제문장(글, 설=None):
    """「차이는 지주 · 비영업 몫이 아니다」 꼴의 배제 결론 문장 → [문장]. 게이트가 지주 셈 절 없이 이 문장이 서면 막는다."""
    s = ((설 or 설정()).get("지주") or {})
    말, 대 = s.get("배제말") or [], s.get("배제대상말") or []
    낸 = []
    for 문 in [x.strip() for x in ("%s" % 글).replace("\n", " ").split(".") if x.strip()]:
        if any(m in 문 for m in 말) and any(d in 문 for d in 대):
            낸.append(문[:160])
    return 낸


# ══════════════════════════════════════════════════════════════════ ④ 배수 대조
def 내년열(R):
    속 = (R.get("기간") or {}).get("속성") or {}
    for c in ((R.get("기간") or {}).get("묶음") or {}).get("예측") or []:
        if (속.get(c) or {}).get("개월") == 12:
            return c
    return None


def βU재료경로(자리, 가정):
    """1.1.4 — 레터와 같은 고르기(`피어경로.βU재료고르기` — 창 끝 날짜)."""
    import 피어경로                                         # noqa: PLC0415
    r = 피어경로.βU재료고르기(자리, 가정)
    return r["경로"] if r else None


def _재료csv(자리, βU경로):
    """βU 재료 이름과 짝인 `유사기업_재료_<표본>.csv`(βU_핵심예비_T ↔ 유사기업_재료_핵심예비_T) → {종목코드: 행}. 짝이 없으면 빈 사전 —
    1.1.4: 다른 표본(옛 창 · 오염 판)의 csv 를 섞지 않는다(종전에는 가장 짧은 이름을 골랐다)."""
    import 피어경로                                         # noqa: PLC0415
    고 = 피어경로.βU짝csv(자리, βU경로)
    if not 고:
        return {}
    낸 = {}
    try:
        with io.open(고, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                k = ("%s" % (r.get("종목코드") or r.get("티커") or "")).strip()
                if k:
                    낸[k] = r
    except (OSError, ValueError):
        return {}
    return 낸


def _최근해(r, 머리):
    해 = sorted({int(k.rsplit("_", 1)[1]) for k in r if k.startswith(머리 + "_") and k.rsplit("_", 1)[1].isdigit() and _n(r.get(k)) is not None})
    return (_n(r["%s_%d" % (머리, 해[-1])]), 해[-1]) if 해 else (None, None)


def _전체재무(자리):
    """국내 유사기업 조립의 전체 재무(`전체재무_추출.csv` — 고유번호 · 연도 · 보고서 · 영업이익 · 당기순이익) → {고유번호: 최근 사업보고서(11011) 행}."""
    후 = [p for p in (os.path.join(자리, "_raw", "peers", "전체재무_추출.csv"), os.path.join(자리, "전체재무_추출.csv")) if os.path.exists(p)]   # 새 자리 먼저
    낸 = {}
    if not 후:
        return 낸
    try:
        with io.open(후[0], encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if ("%s" % r.get("보고서")).strip() != "11011" or _n(r.get("영업이익")) is None:
                    continue
                k = ("%s" % r.get("고유번호")).strip()
                if k not in 낸 or ("%s" % r.get("연도")) > ("%s" % 낸[k].get("연도")):
                    낸[k] = r
    except (OSError, ValueError):
        return {}
    return 낸


def 동종배수(자리, 가정):
    """유사기업 βU 재료의 회사(대상 제외)마다 실적 EV/EBIT · PER. 미국 행은 재무 칸(매출 × 영업이익률 · 순이익), 국내 행은 짝 csv 의 최근 해 칸."""
    p = βU재료경로(자리, 가정)
    if not p:
        return [], None
    try:
        d = json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return [], p
    표 = [z for z in (d.get("표") or []) if isinstance(z, dict)]
    c = _재료csv(자리, p)
    재무 = (_전체재무(자리),)
    낸 = []
    for z in 표:
        이름 = "%s" % (z.get("회사명") or z.get("티커") or "")
        if "(대상)" in 이름 or z.get("구분") == "대상":
            continue
        시총, D, 현 = _n(z.get("시가총액")), _n(z.get("D")) or 0.0, _n(z.get("현금·단기투자")) or 0.0
        ebit = ni = None
        해 = None
        재 = z.get("재무") if isinstance(z.get("재무"), dict) else None
        if 재:
            매 = 재.get("매출_최근FY")
            매 = _n(매[1]) if isinstance(매, list) and len(매) > 1 else None
            if 매 is not None and _n(재.get("영업이익률")) is not None:
                ebit = 매 * _n(재["영업이익률"])
            순 = 재.get("순이익_최근FY")
            ni = _n(순[1]) if isinstance(순, list) and len(순) > 1 else None
            해 = (매 and isinstance(재.get("매출_최근FY"), list)) and ("%s" % 재["매출_최근FY"][0])[:4]
        else:
            r = c.get(("%s" % (z.get("종목코드") or z.get("티커") or "")).strip())
            if r:
                ebit, 해 = _최근해(r, "영업이익")
                ni, _h = _최근해(r, "순이익")
                if ebit is None:                              # 재료 csv 의 연도 칸이 비면 같은 조립의 전체 재무(사업보고서 11011 — 고유번호)에서
                    f = 재무[0].get(("%s" % (r.get("고유번호") or "")).strip()) if 재무 is not None else None
                    if f:
                        ebit, ni, 해 = _n(f.get("영업이익")), _n(f.get("당기순이익")), f.get("연도")
                if 시총 is None:
                    시총 = _n(r.get("시가총액"))
                if not D:
                    D = _n(r.get("차입금")) or 0.0
                if not 현:
                    현 = _n(r.get("현금·단기투자")) or 0.0
        ev = (시총 + D - 현) if 시총 is not None else None
        낸.append({"이름": 이름.strip(), "티커": z.get("티커") or z.get("종목코드"), "핵심": z.get("핵심"), "시가총액": 시총, "EV": ev,
                  "EBIT": ebit, "순이익": ni, "실적해": 해,
                  "EV/EBIT": (ev / ebit) if (ev is not None and ebit and ebit > 0) else None,
                  "PER": (시총 / ni) if (시총 and ni and ni > 0) else None})
    return 낸, p


def 배수(가정, R, 종가, 자리, 설=None):
    설 = 설 or 설정()
    s = 설.get("범위밖") or {}
    D = R.get("2.DCF") or {}
    요 = _요(R)
    배율 = float(((가정.get("메타") or {}).get("환산배율")) or 1)
    열, 실열 = 내년열(R), (((R.get("기간") or {}).get("자리") or {}).get("FY실적.끝"))
    EBIT내, EBIT실 = _n((D.get("15") or {}).get(열)) if 열 else None, _n((D.get("15") or {}).get(실열)) if 실열 else None
    EV = _n(요.get("영업가치"))
    주F = 재무기준일주주(R)
    브 = (주F - EV) if (주F is not None and EV is not None) else None
    t = _n((D.get("29") or {}).get(열)) if 열 else None
    Kd = _n(((R.get("WACC") or {}).get("예측기간") or {}).get("Kd"))
    이자부 = _n((R.get("NOA") or {}).get("H30")) or 0.0
    순근 = ((EBIT내 - (Kd or 0.0) * 이자부) * (1 - (t or 0.0))) if EBIT내 is not None else None
    out = {"내년열": 열, "실적열": 실열, "EBIT내년": EBIT내, "EBIT실적": EBIT실, "모델EV": EV, "모델주주F": 주F, "브리지": 브, "순이익내년근사": 순근,
           "PER식": "내년 순이익 근사 = (내년 EBIT − 세전 Kd × 이자부부채) × (1 − 그 열 한계세율)"}

    def 배(a, b):
        return (a / b) if (a is not None and b and b > 0) else None
    out["모델"] = {"EV/EBIT내년": 배(EV, EBIT내), "EV/EBIT실적": 배(EV, EBIT실), "PER내년": 배(주F, 순근)}
    p = _n(종가)
    주 = _n(요.get("적용주식수"))
    if p is not None and 주:
        이 = _n(요.get("이월계수")) if 요.get("이월적용", True) and _n(요.get("이월계수")) else 1.0
        시총F = p * 주 / 배율 / 이
        evp = (시총F - 브) if 브 is not None else None
        out["종가EV"], out["종가시총F"] = evp, 시총F
        out["종가"] = {"EV/EBIT내년": (evp / EBIT내) if (evp is not None and EBIT내 and EBIT내 > 0) else None,
                     "EV/EBIT실적": (evp / EBIT실) if (evp is not None and EBIT실 and EBIT실 > 0) else None, "PER내년": 배(시총F, 순근)}
    동, 경 = 동종배수(자리, 가정)
    out["동종"] = 동
    out["동종재료"] = os.path.relpath(경, 자리) if 경 else None
    q1, q3 = (s.get("사분위") or [0.25, 0.75])
    최소 = int(s.get("최소동종") or 3)
    분 = {}
    for k in ("EV/EBIT", "PER"):
        xs = [x[k] for x in 동 if _n(x.get(k)) is not None]
        분[k] = {"수": len(xs), "하": 분위(xs, q1), "중앙": 분위(xs, 0.5), "상": 분위(xs, q3), "최소": min(xs) if xs else None, "최대": max(xs) if xs else None}
    out["분포"] = 분
    m = out["모델"]["EV/EBIT실적"]
    e = 분["EV/EBIT"]
    if e["수"] >= 최소 and m is not None and e["하"] is not None:
        out["압축"] = "아래" if m < e["하"] else ("위" if m > e["상"] else "안")
    else:
        out["압축"] = None
        out["압축까닭"] = "동종 실적 EV/EBIT 가 %d곳 — %d곳 미만이거나 모델 실적 배수가 없다" % (e["수"], 최소)
    return out


# ══════════════════════════════════════════════════════════════════ ⑤ 시나리오 폭
def _열말(R, c):
    속 = ((R.get("기간") or {}).get("속성") or {}).get(c) or {}
    return 속


def 과거분포(가정, R):
    """과거 실적 분포 — 실적 열의 영업이익률(2번 15 ÷ 11) · 회계연도 매출 증가율(FY 실적 열 사이) + 원고 `관측.실측분포` {영업이익률 · 매출성장률: {값 [...], 출처}}."""
    D = R.get("2.DCF") or {}
    묶 = (R.get("기간") or {}).get("묶음") or {}
    마, 성 = [], []
    for c in 묶.get("실적") or []:
        a, b = _n((D.get("15") or {}).get(c)), _n((D.get("11") or {}).get(c))
        if a is not None and b:
            마.append(a / b)
    fy = 묶.get("FY실적") or []
    for x, y in zip(fy, fy[1:]):
        a, b = _n((D.get("11") or {}).get(x)), _n((D.get("11") or {}).get(y))
        if a and b and a > 0:
            성.append(b / a - 1)
    출 = {"영업이익률": "실적 열 %d개(2번 15 ÷ 11)" % len(마), "매출성장률": "회계연도 실적 %d개 사이" % len(성)}
    덧 = (가정.get("관측") or {}).get("실측분포")
    if isinstance(덧, dict):
        for k, 목 in (("영업이익률", 마), ("매출성장률", 성)):
            x = 덧.get(k)
            if isinstance(x, dict) and isinstance(x.get("값"), list):
                vs = [_n(v) for v in x["값"] if _n(v) is not None]
                목 += vs
                출[k] += " + 원고 관측.실측분포 %d개(%s)" % (len(vs), x.get("출처") or "출처 없음")
    return {"영업이익률": 마, "매출성장률": 성, "출처": 출}


def _사이클(가정):
    m = ((가정.get("메타") or {}).get("생애주기") or {})
    덧 = m.get("덧표지") or []
    if any("경기" in ("%s" % x) or "순환" in ("%s" % x) or "원자재" in ("%s" % x) for x in 덧):
        return True
    사 = (가정.get("관측") or {}).get("과거사이클")
    return isinstance(사, list) and bool(사)


def _영구이익률판(가정, v, 시나리오):
    from 엔진.계산 import 계산                                # noqa: PLC0415
    import importlib                                          # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    a = M.놓기값(가정, M.손잡이풀기("영구이익률", 가정), v, 시나리오)
    return _n(_요(계산(a, 시나리오)).get("주당가치"))


def _해실적마진(R, 해):
    D = R.get("2.DCF") or {}
    for c in ((R.get("기간") or {}).get("묶음") or {}).get("FY실적") or []:
        if "%s" % (_열말(R, c).get("회계연도")) == "%s" % 해:
            a, b = _n((D.get("15") or {}).get(c)), _n((D.get("11") or {}).get(c))
            return (a / b) if (a is not None and b) else None
    return None


_합성꼬리 = "율률기폭세"          # 방향 말 바로 뒤에 붙어 이름씨를 만드는 글자(증가율 · 하강기 · 하락폭 · 증가세) — 방향을 말하지 않는다
_이름씨토씨 = "이가은는을를의도"   # 두 글자 이상 방향 말 바로 뒤의 주격 · 목적격 · 관형격 토씨 — 뒤 서술어(「하락이 뒤로 밀립니다」)가 방향을 정하므로 가리지 않는다


def _방향말(뒤, 방):
    """주체 말 뒤 글에서 가장 먼저 나온 방향 말(말, 부호, 자리). 합성 이름씨의 일부는 건너뛰고, 이름씨로 쓰인 두 글자 방향 말을 만나면 판정하지 않는다(None)."""
    찾 = []
    for 부호, 키 in ((1, "올림"), (-1, "내림")):
        for w in 방.get(키) or []:
            i = 뒤.find(w)
            while i >= 0:
                찾.append((i, -len(w), w, 부호))
                i = 뒤.find(w, i + 1)
    for i, _l, w, 부호 in sorted(찾):
        다음 = 뒤[i + len(w): i + len(w) + 1]
        if len(w) >= 2 and 다음 and 다음 in _합성꼬리:     # 한 글자 줄기(늘 · 줄)의 「늘기」 는 이름씨 꼴 씨끝이라 방향 그대로
            continue
        if len(w) >= 2 and 다음 and 다음 in _이름씨토씨:
            return None, 0, -1
        return w, 부호, i
    return None, 0, -1


def _어절끝까지(글, 처음, 끝):
    """인용을 어절 경계에서 자른다 — 글자 수로 자르면 「매출 증가율이 2」 처럼 숫자 한가운데에서 끊긴다. 앞도 어절 처음까지(「판매가격이」 의 「가격」 에서 시작하지 않는다)."""
    while 처음 > 0 and not 글[처음 - 1].isspace() and 글[처음 - 1] not in ",.;·「(":
        처음 -= 1
    while 끝 < len(글) and not 글[끝].isspace() and 글[끝] not in ",.;·」)":
        끝 += 1
    return 글[처음: 끝].strip()


def 이름표대조(가정, R들, 설=None):
    """시나리오 이름표(시나리오이야기.<비관 · 낙관>.한줄 · 이름)의 「○○년 수준」 과 그 해 실적 영업이익률, 방향 말과 값의 방향."""
    import re                                                 # noqa: PLC0415
    import importlib                                          # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    s = ((설 or 설정()).get("시나리오폭") or {})
    허 = float(s.get("수준허용") or 0.002)
    방 = s.get("방향말") or {}
    주 = s.get("주체말") or {}
    기 = R들["기준"]
    낸 = []
    for 쪽 in ("비관", "낙관"):
        이 = (가정.get("시나리오이야기") or {}).get(쪽) or {}
        글 = " ".join("%s" % 이.get(k) for k in ("이름", "한줄") if isinstance(이.get(k), str))
        if not 글.strip():
            continue
        R = R들[쪽]
        끝 = _n(_요(R).get("마지막해영업이익률"))
        for m in re.finditer(r"((?:19|20)\d{2})(?:\s*[~∼\-–]\s*((?:19|20)?\d{2,4}))?\s*년\s*(?:의\s*)?수준", 글):
            a = int(m.group(1))
            b = m.group(2)
            b = int(b) if b and len(b) == 4 else (int(m.group(1)[:2] + b) if b else a)
            값 = [(y, _해실적마진(기, y)) for y in range(min(a, b), max(a, b) + 1)]
            있 = [v for _y, v in 값 if v is not None]
            한 = {"쪽": 쪽, "종류": "수준", "글": m.group(0), "해들": [y for y, _v in 값], "실적": 값, "시나리오끝마진": 끝}
            if not 있 or 끝 is None:
                한["판정"] = "확인 불가"
                한["까닭"] = "그 해 실적 열이 이 모델에 없다" if not 있 else "시나리오 끝 해 영업이익률이 없다"
            else:
                한["판정"] = "같음" if (min(있) - 허 <= 끝 <= max(있) + 허) else "어긋남"
            낸.append(한)
        # 방향 — 주체 말 바로 뒤(12자 안)의 방향 말
        for 주체, 말들 in 주.items():
            for w in 말들:
                for m in re.finditer(re.escape(w), 글):
                    뒤 = 글[m.end(): m.end() + 12]
                    말, 부호, 자리 = _방향말(뒤, 방)
                    if not 말:
                        continue
                    if re.search(r"[가-힣]만(?:\s|$)", 뒤[:자리]):    # 「정체 속도로만 늘어」 — 보조사 「만」 이 방향을 한정한다(기준보다 덜 느는 것도 「늘어」) — 판정하지 않는다
                        continue
                    꼬 = 뒤[자리 + len(말): 자리 + len(말) + 5]
                    if any(x in 꼬 for x in ("않", "못", "없")):  # 「늘지 않고」 · 「오르지 못하고」 — 부정이면 방향을 뒤집는다
                        부호 = -부호
                    if 주체 == "원가":                        # 원가의 「개선 · 회복 · 악화 · 부진」 은 좋고 나쁨(마진 같은 쪽), 「상승 · 증가 · 하락 · 감소」 는 양(마진 반대 쪽)
                        질 = 말 in 질말
                        기대 = 부호 if 질 else -부호
                        잣대 = "마지막해영업이익률"
                    elif 주체 == "마진":
                        기대 = 부호
                        잣대 = "마지막해영업이익률"
                    else:
                        기대 = 부호
                        잣대 = "매출CAGR"
                    if 잣대 == "매출CAGR":
                        v, b0 = M.매출CAGR(R), M.매출CAGR(기)
                    else:
                        v, b0 = _n(_요(R).get(잣대)), _n(_요(기).get(잣대))
                    if v is None or b0 is None:
                        continue
                    차 = v - b0
                    판 = "같음" if (abs(차) < 1e-4 or (차 > 0) == (기대 > 0)) else "어긋남"
                    낸.append({"쪽": 쪽, "종류": "방향", "글": _어절끝까지(글, m.start(), m.end() + 자리 + len(말)), "주체": 주체, "기대": 기대,
                              "잣대": 잣대, "시나리오값": v, "기준값": b0, "판정": 판})
                    break
    # 같은 쪽 · 같은 주체는 한 번만
    본, 낸2 = set(), []
    for x in 낸:
        k = (x["쪽"], x["종류"], x.get("주체") or x.get("글"))
        if k not in 본:
            본.add(k)
            낸2.append(x)
    return 낸2


def 시나리오폭(가정, R들, 위치값, 설=None):
    import importlib                                          # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    설 = 설 or 설정()
    s = 설.get("시나리오폭") or {}
    q1, q9 = (s.get("분위") or [0.10, 0.90])
    최소 = int(s.get("최소관측") or 3)
    실 = 과거분포(가정, R들["기준"])
    out = {"분위": [q1, q9], "실측출처": 실["출처"], "사이클": _사이클(가정), "축": [], "경보": []}
    for 이름, 잣, 값셈 in (("영업이익률", "마지막해영업이익률", lambda R: _n(_요(R).get("마지막해영업이익률"))),
                        ("매출성장률", "매출CAGR", M.매출CAGR)):
        xs = 실[이름]
        시 = {k: 값셈(R들[k]) for k in ("비관", "기준", "낙관")}
        한 = {"이름": 이름, "잣대": 잣, "관측수": len(xs), "실측": sorted(xs), "시나리오": 시}
        if len(xs) >= 최소:
            한["하"], 한["상"] = 분위(xs, q1), 분위(xs, q9)
            lo, hi = min(v for v in 시.values() if v is not None), max(v for v in 시.values() if v is not None)
            한["좁음"] = (hi - lo) < (한["상"] - 한["하"]) - 1e-9
            if 한["좁음"]:
                out["경보"].append("%s — 시나리오 폭 %.1f%% ~ %.1f%% 가 과거 실적 %d ~ %d 분위 %.1f%% ~ %.1f%%(관측 %d)보다 좁다"
                                 % (이름, 100 * lo, 100 * hi, round(100 * q1), round(100 * q9), 100 * 한["하"], 100 * 한["상"], len(xs)))
        else:
            한["좁음"] = None
            한["까닭"] = "과거 실적 관측 %d개 — %d개 미만이라 분위를 내지 않는다(원고 `관측.실측분포` 로 과거 사이클 값을 더한다)" % (len(xs), 최소)
        out["축"].append(한)
    D = R들["기준"].get("2.DCF") or {}
    실열 = ((R들["기준"].get("기간") or {}).get("묶음") or {}).get("실적") or []
    최근 = None
    for c in reversed(실열):
        a, b = _n((D.get("15") or {}).get(c)), _n((D.get("11") or {}).get(c))
        if a is not None and b:
            최근 = (c, a / b)
            break
    if 최근:
        try:
            out["현재마진판"] = {"열": 최근[0], "영구이익률": 최근[1], "주당": _영구이익률판(가정, 최근[1], "기준"),
                              "뜻": "영구기간 영업이익률을 최근 실적 열의 영업이익률로 둔 판(최근 실적을 그대로 잇는 시장의 셈)"}
        except Exception as e:                               # noqa: BLE001
            out["현재마진판"] = {"열": 최근[0], "영구이익률": 최근[1], "주당": None, "까닭": "%s" % e}
    범 = (위치값 or {}).get("범위")
    if 범 in ("아래", "위"):
        쪽 = "낙관" if 범 == "위" else "비관"
        mx = next((x for x in out["축"] if x["이름"] == "영업이익률"), {})
        끝 = mx.get("상") if 범 == "위" else mx.get("하")
        지금 = _n(_요(R들[쪽]).get("영구기간영업이익률"))
        후 = [v for v in (끝, (out.get("현재마진판") or {}).get("영구이익률")) if v is not None]
        v = (max(후) if 범 == "위" else min(후)) if 후 else None
        if v is not None and 지금 is not None and ((범 == "위" and v > 지금) or (범 == "아래" and v < 지금)):
            try:
                주 = _영구이익률판(가정, v, 쪽)
            except Exception:                                # noqa: BLE001
                주 = None
            out["시장판"] = {"바탕": 쪽, "영구이익률": v, "바탕영구이익률": 지금, "주당": 주,
                          "닿음": (주 is not None and 위치값.get("종가") is not None and ((범 == "위" and 주 >= 위치값["종가"]) or (범 == "아래" and 주 <= 위치값["종가"]))),
                          "뜻": "종가 쪽 시나리오(%s)의 영구기간 영업이익률을 과거 실적 분위 끝 · 현재 마진 가운데 그 쪽 끝으로 옮긴 판" % 쪽}
        else:
            out["시장판"] = {"바탕": 쪽, "주당": None, "까닭": "과거 실적 분위 끝 · 현재 마진이 그 시나리오의 영구기간 영업이익률보다 종가 쪽에 있지 않다"}
    out["이름표"] = 이름표대조(가정, R들, 설)
    for x in out["이름표"]:
        if x["판정"] == "어긋남":
            if x["종류"] == "수준":
                out["경보"].append("%s 이름표 「%s」 — 그 해 실적 영업이익률(%s)과 시나리오 끝 해 %.1f%% 가 %.1f%%p 넘게 다르다" % (
                    x["쪽"], x["글"], " · ".join("%s년 %.1f%%" % (y, 100 * v) for y, v in x["실적"] if v is not None), 100 * x["시나리오끝마진"], 100 * 허(설)))
            else:
                out["경보"].append("%s 이름표 「%s」 의 방향과 가정 값의 방향이 반대다(%s %.2f%% · 기준 %.2f%%)" % (
                    x["쪽"], x["글"], x["잣대"], 100 * x["시나리오값"], 100 * x["기준값"]))
    return out


질말 = ("개선", "회복", "호조", "반등", "악화", "부진", "침체")       # 원가 · 마진의 좋고 나쁨을 말하는 낱말(양을 말하는 낱말과 원가에서 방향이 갈린다)


def 허(설):
    return float(((설 or {}).get("시나리오폭") or {}).get("수준허용") or 0.002)


# ══════════════════════════════════════════════════════════════════ ⑦ 첫 두 해 폭(근거리 창)
def _해합(R, 줄들=("11", "15")):
    """회계연도마다 2번 줄(매출 11 · 영업이익 15)의 합 — 실적 · 예측 열(영구 열 제외). 돌려줌: ({해: {줄: 값}}, {해: 모두 예측인가})."""
    속 = (R.get("기간") or {}).get("속성") or {}
    D = R.get("2.DCF") or {}
    합, 예측만 = {}, {}
    for c in (R.get("기간") or {}).get("열") or []:
        a = 속.get(c) or {}
        if a.get("구분") not in ("실적", "예측") or a.get("회계연도") is None:
            continue
        y = int(a["회계연도"])
        칸 = 합.setdefault(y, {k: 0.0 for k in 줄들})
        for k in 줄들:
            v = _n((D.get(k) or {}).get(c))
            칸[k] = None if (칸[k] is None or v is None) else 칸[k] + v
        예측만[y] = 예측만.get(y, True) and a.get("구분") == "예측" and a.get("종류") == "연간예측"
    return 합, 예측만


def 과거해(가정, R, 자리=None):
    """회사의 과거 회계연도 매출 · 영업이익 → {"해": {Y: (매출, 영업이익)}, "출처"}. 엔진 FY 실적 열과 A3 동인원천 `재무시계열`(FY 칸) 가운데
    해가 많은 쪽 하나만 쓴다(두 출처의 단위를 섞지 않는다). 재무기준일 뒤 해는 없다(실적 열 · 원천이 이미 그렇다)."""
    D = R.get("2.DCF") or {}
    속 = (R.get("기간") or {}).get("속성") or {}
    엔 = {}
    for c in ((R.get("기간") or {}).get("묶음") or {}).get("FY실적") or []:
        a, b = _n((D.get("11") or {}).get(c)), _n((D.get("15") or {}).get(c))
        if a is not None and b is not None and (속.get(c) or {}).get("회계연도") is not None:
            엔[int(속[c]["회계연도"])] = (a, b)
    동 = {}
    p = os.path.join(자리 or "", "_raw", "동인원천.json") if 자리 else None
    if p and os.path.exists(p):
        try:
            시 = (json.load(io.open(p, encoding="utf-8")).get("재무시계열") or {})
        except (OSError, ValueError):
            시 = {}
        for k, v in 시.items() if isinstance(시, dict) else []:
            m = re.match(r"^FY(\d{4})A$", "%s" % k)
            if m and isinstance(v, dict) and _n(v.get("매출")) is not None and _n(v.get("영업이익")) is not None:
                동[int(m.group(1))] = (_n(v["매출"]), _n(v["영업이익"]))
    if len(동) > len(엔):
        return {"해": 동, "출처": "회사 사업보고서에서 모은 연간 매출 · 영업이익 %d해" % len(동), "출처키": "동인원천.재무시계열"}
    return {"해": 엔, "출처": "평가 모형의 연간 실적 열 %d해" % len(엔), "출처키": "엔진 FY 실적 열"}


def _변화(해):
    ys = sorted(해)
    성, 마 = [], []
    for a, b in zip(ys, ys[1:]):
        if b != a + 1:
            continue
        (r0, e0), (r1, e1) = 해[a], 해[b]
        if r0 and r0 > 0 and r1 is not None:
            성.append(r1 / r0 - 1)
        if r0 and r1 and r0 > 0 and r1 > 0:
            마.append(e1 / r1 - e0 / r0)
    return 성, 마


def 전망실현(가정, 자리=None):
    """회사가 낸 매출 전망(가이던스)과 실제의 오차 → [오차]. 재료 · 가정 `관측.가이던스실현` 또는 `_raw/가이던스실현.json`(「줄」)의
    [{"대상", "공표일", "하", "상", "실적", "출처"}] — 공표일이 평가기준일 이하이고 실적이 있는 줄만. 오차 = 실적 ÷ 전망 가운데 − 1."""
    import 기준일 as _기                                    # noqa: PLC0415
    줄 = (가정.get("관측") or {}).get("가이던스실현")
    출 = "가정 관측.가이던스실현"
    if not isinstance(줄, list) and 자리:
        p = os.path.join(자리, "_raw", "가이던스실현.json")
        if os.path.exists(p):
            try:
                줄, 출 = (json.load(io.open(p, encoding="utf-8")) or {}).get("줄"), "가이던스실현.json"
            except (OSError, ValueError):
                줄 = None
    if not isinstance(줄, list):
        return {"오차": [], "출처": None, "까닭": "회사 전망과 실제를 맞댄 기록이 없다"}
    try:
        T = _기.평가기준일(가정).isoformat()
    except Exception:                                        # noqa: BLE001
        T = None
    오 = []
    for x in 줄:
        if not isinstance(x, dict):
            continue
        하, 상, 실 = _n(x.get("하")), _n(x.get("상")), _n(x.get("실적"))
        가 = ((하 + 상) / 2) if (하 is not None and 상 is not None) else (하 if 상 is None else 상)
        if not 가 or 실 is None or (T and ("%s" % (x.get("공표일") or "")) > T):
            continue
        오.append(실 / 가 - 1)
    return {"오차": 오, "출처": 출, "까닭": None if 오 else "기록에 평가기준일 전에 공표되고 실적이 나온 줄이 없다"}


def 근거리폭(가정, R들, 자리=None, 설=None):
    """⑦ 첫 두 연간 예측 해의 비관 ~ 낙관 폭(매출 증가율 · 영업이익률)을 회사 자신의 과거 1년 변화(매출 증가율 분포 · 영업이익률 한 해 변화 분포의
    10 ~ 90 분위 폭)와 회사 전망 실현 오차의 분위 폭에 견준다. 폭이 좁으면 경보 글. 값은 바꾸지 않는다(폭을 넓히는 것은 사람 결정이다)."""
    설 = 설 or 설정()
    s = 설.get("근거리폭") or {}
    q1, q9 = s.get("분위") or [0.10, 0.90]
    최소 = int(s.get("최소관측") or 3)
    해수 = int(s.get("해수") or 2)
    합 = {k: _해합(R들[k]) for k in ("비관", "기준", "낙관")}
    예측만 = 합["기준"][1]
    연 = sorted(y for y, v in 예측만.items() if v)[:해수]
    out = {"분위": [q1, q9], "해": 연, "줄": [], "좁음": [], "경보": []}
    과 = 과거해(가정, R들["기준"], 자리)
    성, 마 = _변화(과["해"])
    out["과거"] = {"출처": 과["출처"], "출처키": 과["출처키"], "해수": len(과["해"]), "매출변화": 성, "이익률변화": 마}
    for 이름, xs in (("매출", 성), ("이익률", 마)):
        if len(xs) >= 최소:
            out["과거"][이름 + "하"], out["과거"][이름 + "상"] = 분위(xs, q1), 분위(xs, q9)
            out["과거"][이름 + "폭"] = out["과거"][이름 + "상"] - out["과거"][이름 + "하"]
        else:
            out["과거"][이름 + "폭"] = None
    실 = 전망실현(가정, 자리)
    out["전망실현"] = {"출처": 실["출처"], "관측수": len(실["오차"]), "까닭": 실["까닭"]}
    if len(실["오차"]) >= 최소:
        out["전망실현"]["하"], out["전망실현"]["상"] = 분위(실["오차"], q1), 분위(실["오차"], q9)
        out["전망실현"]["폭"] = out["전망실현"]["상"] - out["전망실현"]["하"]
    elif 실["오차"]:
        out["전망실현"]["까닭"] = "기록 %d줄 — %d줄 미만이라 분위를 내지 않는다" % (len(실["오차"]), 최소)
    for y in 연:
        g, m = {}, {}
        for k in ("비관", "기준", "낙관"):
            h = 합[k][0]
            a, b = (h.get(y - 1) or {}).get("11"), (h.get(y) or {}).get("11")
            g[k] = (b / a - 1) if (a and a > 0 and b is not None) else None
            e = (h.get(y) or {}).get("15")
            m[k] = (e / b) if (b and b > 0 and e is not None) else None
        한 = {"해": y, "매출증가율": g, "이익률": m}
        for 이름, d in (("매출", g), ("이익률", m)):
            vs = [v for v in d.values() if v is not None]
            한[이름 + "폭"] = (max(vs) - min(vs)) if len(vs) == 3 else None
        out["줄"].append(한)
        i = len(out["줄"]) - 1
        for 이름, 자말, 잣 in (("매출", "매출 증가율", out["과거"].get("매출폭")), ("이익률", "영업이익률", out["과거"].get("이익률폭"))):
            w = 한[이름 + "폭"]
            if w is not None and 잣 is not None and w < 잣 - 1e-12:
                out["좁음"].append({"줄": i, "해": y, "무엇": 이름, "견줌": "과거", "폭": w, "잣대": 잣})
        전 = out["전망실현"].get("폭")
        if 한["매출폭"] is not None and 전 is not None and 한["매출폭"] < 전 - 1e-12:
            out["좁음"].append({"줄": i, "해": y, "무엇": "매출", "견줌": "전망실현", "폭": 한["매출폭"], "잣대": 전})
    for z in out["좁음"]:
        말 = {"매출": "매출액 증가율", "이익률": "영업이익률"}[z["무엇"]]      # 「매출 증가」 는 투자자 모드 네 질문(Q2)으로 가는 낱말 — 시나리오 폭(J01)으로 가게 「매출액」
        잣말 = (("과거 연간 매출액 증가율의 %d ~ %d 분위 폭" if z["무엇"] == "매출" else "과거 영업이익률 한 해 변화의 %d ~ %d 분위 폭") % (round(100 * q1), round(100 * q9))
               if z["견줌"] == "과거" else "회사 매출 전망과 실제의 오차 %d ~ %d 분위 폭" % (round(100 * q1), round(100 * q9)))
        out["경보"].append("FY%dE %s 시나리오 폭 %.1f%%p 가 %s %.1f%%p 보다 좁다" % (z["해"], 말, 100 * z["폭"], 잣말, 100 * z["잣대"]))
    return out


# ══════════════════════════════════════════════════════════════════ ⑧ 시장 기대의 자리
def _분위자리(v, q):
    """분위값 {q10 · q25 · q50 · q75 · q90} 위에서 v 의 자리(0 ~ 1). q10 아래면 ("아래", None) · q90 위면 ("위", None) · 안이면 ("안", p)."""
    점 = [(0.10, _n(q.get("q10"))), (0.25, _n(q.get("q25"))), (0.50, _n(q.get("q50"))), (0.75, _n(q.get("q75"))), (0.90, _n(q.get("q90")))]
    점 = [(p, x) for p, x in 점 if x is not None]
    if v is None or len(점) < 2:
        return None, None
    if v < 점[0][1]:
        return "아래", None
    if v > 점[-1][1]:
        return "위", None
    for (p0, x0), (p1, x1) in zip(점, 점[1:]):
        if x0 <= v <= x1:
            return "안", (p0 + (p1 - p0) * ((v - x0) / (x1 - x0) if x1 > x0 else 0.5))
    return None, None


def _자리말(자, p, 무엇):
    """「비슷한 크기 회사 100곳 가운데 상위 n곳 수준」 꼴의 수(상위 · 하위 몇 곳)."""
    if 자 == "위":
        return {"쪽": "상위밖", "곳": 10}
    if 자 == "아래":
        return {"쪽": "하위밖", "곳": 10}
    if p is None:
        return None
    if p >= 0.5:
        return {"쪽": "상위", "곳": max(1, int(round(100 * (1 - p))))}
    return {"쪽": "하위", "곳": max(1, int(round(100 * p)))}


def 시장기대(가정, R들, 종가, 설=None):
    """⑧ 평가기준일 종가에서 역산한 예측기간 매출 연평균 증가율 · 영구기간 영업이익률이 국내 공시 분위표(`기저율표_KR.json` — 원화 회사)의
    같은 크기 회사 분포에서 어디인지. 기준 시나리오 값의 자리도 함께. 판단하지 않는다. 미국 · 원화 밖 회사는 표가 없어 「해당 없음」 과 까닭."""
    import importlib                                          # noqa: PLC0415
    import 기저율표 as T                                     # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    통 = ("%s" % ((가정.get("메타") or {}).get("표시통화") or "")).upper()
    if 통 != "KRW" or 관할(가정) != "KR":
        return {"해당": False, "까닭": "국내 상장사 분위표는 원화로 공시하는 국내 회사만 담는다. 이 회사(%s · %s)에 맞는 표가 키트에 없어 싣지 않는다" % (관할(가정), 통 or "통화 없음")}
    if _n(종가) is None:
        return {"해당": False, "까닭": "평가기준일 종가가 없다"}
    t = T.표읽기()
    상한, 판 = T.고르기(t, (가정.get("메타") or {}).get("평가기준일"))
    if 판 is None:
        return {"해당": False, "까닭": "평가기준일에 맞는 분위표 판이 없다"}
    규모, 원, 규모해 = T.규모찾기(가정, t)
    최소 = int((t.get("공개문턱") or {}).get("관측") or t.get("최소관측") or 30)
    R = R들["기준"]
    연 = sum(((R["기간"]["속성"].get(c) or {}).get("년") or 0.0) for c in R["기간"]["열"] if (R["기간"]["속성"].get(c) or {}).get("구분") == "예측")
    창들 = sorted({r.get("창(년)") for r in 판.get("매출성장분위") or [] if r.get("창(년)")})
    아래창 = [w for w in 창들 if w <= 연 + 1e-9]
    창 = (아래창[-1] if 아래창 else (창들[0] if 창들 else None))
    out = {"해당": True, "판": 상한, "규모": 규모, "규모해": 규모해, "예측연수": 연, "창": 창, "축": []}
    성줄 = T.성장줄(판, 창, 규모, 최소) if 창 else None
    이줄 = None
    for 이름 in (("같은 규모(%s)" % 규모) if 규모 else None, "전체"):
        r = T.이익률줄(판, 이름) if 이름 else None
        if r and _n(r.get("q50")) is not None and (r.get("관측수") or 0) >= 최소:
            이줄 = r
            break
    for 키, 손, 줄, 값키 in (("성장", "매출성장", 성줄, "값"), ("이익률", "영구이익률", 이줄, "내재영구이익률")):
        한 = {"키": 키, "집단": (줄 or {}).get("집단"), "관측수": (줄 or {}).get("관측수"), "회사수": (줄 or {}).get("회사수")}
        if not 줄:
            한["까닭"] = "분위표에 쓸 줄이 없다(관측 %d 미만)" % 최소
            out["축"].append(한)
            continue
        한["q"] = {k: _n(줄.get(k)) for k in ("q10", "q25", "q50", "q75", "q90")}
        try:
            r = M.역산(가정, _n(종가), "기준", 손)
        except Exception as e:                               # noqa: BLE001
            r = {"까닭": "계산실패", "결과": "%s" % e}
        시장 = _n(r.get(값키)) if r.get("까닭") is None else None
        if 키 == "이익률" and 시장 is None and r.get("까닭") is None:
            시장 = _n(r.get("값"))
        기준 = M.매출CAGR(R) if 키 == "성장" else _n(_요(R).get("영구기간영업이익률"))
        한["시장"], 한["기준"] = 시장, 기준
        if 시장 is None:
            한["까닭"] = "종가에서 역산하지 못했다(%s)" % (r.get("결과") or r.get("까닭") or "풀이 없음")
        범 = ((설 or 설정()).get("시장기대") or {}).get("현실범위", {}).get(키) or [None, None]
        if 시장 is not None and ((_n(범[0]) is not None and 시장 < _n(범[0])) or (_n(범[1]) is not None and 시장 > _n(범[1]))):
            한["현실밖"] = True                               # 다른 가정을 고정하고 이 값 하나로 종가에 맞춘 풀이가 계속기업의 범위를 벗어났다 — 자리를 매기지 않는다
            한["현실범위"] = 범
        for 쪽, v in (("시장", None if 한.get("현실밖") else 시장), ("기준", 기준)):
            자, p = _분위자리(v, 한["q"])
            한[쪽 + "자리"] = 자
            한[쪽 + "분위"] = p
            말 = _자리말(자, p, 키)
            if 말:
                한[쪽 + "쪽"], 한[쪽 + "곳"] = 말["쪽"], 말["곳"]
        out["축"].append(한)
    return out


# ══════════════════════════════════════════════════════════════════ ⑨ 영구가치 점검표
def 물가목표(가정):
    """판단규칙표 J09 「목표」(표시통화의 나라) — (값, 나라) 또는 (None, None)."""
    try:
        import 판단모형 as _판                                # noqa: PLC0415
        표 = _판.규칙표읽기()[0]
        카 = next((c for c in 표.get("카드") or [] if c.get("번호") == "J09"), None)
        통 = ("%s" % ((가정.get("메타") or {}).get("표시통화") or "")).upper()
        나 = ((카 or {}).get("문턱") or {}).get("통화나라", {}).get(통)
        return (_n(((카 or {}).get("문턱") or {}).get("목표", {}).get(나)), 나) if 나 else (None, None)
    except Exception:                                        # noqa: BLE001
        return None, None


def 영구점검(가정, R들, 자리=None, 설=None, 짝=None):
    """⑨ 영구가치 점검표 — 영구가치 비중 · 영구성장률 대 물가 · 명목 성장(영구기간 무위험이자율로 대신) · 다시 투자하는 몫과 성장 ·
    신규투자수익률의 앞뒤 · 마지막 예측 해 영업이익률이 회사 과거 범위(10 ~ 90 분위) 안인가 · 마지막 예측 해 설비투자 대 감가상각.
    「살펴볼 것」 이 선 줄은 자체검사 90 이 경보한다. 값은 바꾸지 않는다."""
    import importlib                                          # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    설 = 설 or 설정()
    s = 설.get("근거리폭") or {}
    q1, q9 = s.get("분위") or [0.10, 0.90]
    최소 = int(s.get("최소관측") or 3)
    R = R들["기준"]
    요 = _요(R)
    D = R.get("2.DCF") or {}
    끝 = 요.get("마지막예측열")
    if 짝 is None:
        try:
            짝 = M.g짝판(가정, "기준", R, 설.get("영구짝"))
        except Exception:                                    # noqa: BLE001
            짝 = {}
    g, ronic, 재, W = (_n(요.get(k)) for k in ("영구성장률", "영구ROIC", "재투자율", "영구기간WACC"))
    π, 나 = 물가목표(가정)
    Rf = _n((짝 or {}).get("Rf"))
    줄 = []
    줄.append({"키": "비중", "값": _n(요.get("영구가치비중")), "판정": "참고"})
    판 = "참고"
    if g is not None and Rf is not None:
        판 = "맞음" if g <= Rf + 1e-12 else "살펴볼 것"
    줄.append({"키": "성장", "g": g, "물가": π, "물가나라": 나, "Rf": Rf, "판정": 판,
              "물가대": None if (g is None or π is None) else ("같음" if abs(g - π) < 5e-5 else ("높음" if g > π else "낮음"))})
    곱 = (재 * ronic) if (재 is not None and ronic is not None) else None
    판 = "참고" if 곱 is None or g is None else ("맞음" if abs(곱 - g) <= 1e-6 else "살펴볼 것")
    줄.append({"키": "재투자", "재투자율": 재, "RONIC": ronic, "WACC": W, "곱": 곱, "g": g, "판정": 판,
              "RONIC대WACC": None if (ronic is None or W is None) else ("같음" if abs(ronic - W) < 5e-5 else ("높음" if ronic > W else "낮음"))})
    끝마 = _n(요.get("마지막해영업이익률"))
    과 = 과거해(가정, R, 자리)
    마들 = [e / r for r, e in 과["해"].values() if r and r > 0 and e is not None]
    한 = {"키": "끝마진", "값": 끝마, "열": 끝, "영구": _n(요.get("영구기간영업이익률")), "정상": _n(요.get("Normalization영업이익률")),
         "과거수": len(마들), "과거출처": 과["출처"], "판정": "참고"}
    if len(마들) >= 최소 and 끝마 is not None:
        한["하"], 한["상"] = 분위(마들, q1), 분위(마들, q9)
        한["판정"] = "맞음" if 한["하"] - 1e-12 <= 끝마 <= 한["상"] + 1e-12 else "살펴볼 것"
    줄.append(한)
    cap, 상 = (_n((D.get(k) or {}).get(끝)) if 끝 else None for k in ("21", "16"))
    판 = "참고"
    if cap is not None and 상 is not None and g is not None:
        판 = "살펴볼 것" if (g > 0 and cap < 상 - 1e-9) else "맞음"
    줄.append({"키": "설비", "열": 끝, "설비투자": cap, "상각": 상, "비": (cap / 상) if (cap is not None and 상) else None, "g": g, "판정": 판})
    경 = []
    for x in 줄:
        if x["판정"] != "살펴볼 것":
            continue
        if x["키"] == "재투자":
            경.append("영구기간 다시 투자하는 몫 %.2f%% × 새 투자 수익률 %.2f%% = %.2f%% 가 영구성장률 %.2f%% 와 다르다" % (100 * 재, 100 * ronic, 100 * 곱, 100 * g))
        elif x["키"] == "끝마진":
            경.append("마지막 예측 해(%s) 영업이익률 %.1f%% 가 회사 과거 %d해 영업이익률의 %d ~ %d 분위 %.1f%% ~ %.1f%% 밖이다" % (
                x["열"], 100 * x["값"], x["과거수"], round(100 * q1), round(100 * q9), 100 * x["하"], 100 * x["상"]))
        elif x["키"] == "설비":
            경.append("마지막 예측 해(%s) 설비투자 %s 가 감가상각 %s 보다 작은데 영구성장률이 %.2f%% 다" % (
                x["열"], "{:,.0f}".format(x["설비투자"]), "{:,.0f}".format(x["상각"]), 100 * x["g"]))
    return {"줄": 줄, "경보": 경}


# ══════════════════════════════════════════════════════════════════ ⑩ 자기 과거 배수 띠
자기배수이름 = "자기배수.json"


def _종목(가정, 자리):
    """국내 6자리 종목코드 · 미국 티커 — `_raw/dart_기업개황.json` 의 stock_code, 없으면 `레터_주가.csv` 머리(「# <종목> 일별 시세」)."""
    p = os.path.join(자리, "_raw", "dart_기업개황.json")
    if os.path.exists(p):
        try:
            c = ("%s" % (json.load(io.open(p, encoding="utf-8")).get("stock_code") or "")).strip()
            if c:
                return c
        except (OSError, ValueError):
            pass
    p = os.path.join(자리, "레터_주가.csv")
    if os.path.exists(p):
        with io.open(p, encoding="utf-8-sig") as f:
            머 = f.readline()
        m = re.match(r"^#\s*(\S+)\s", 머)
        if m:
            return m.group(1)
    return None


def _결산월(가정):
    try:
        return int(((가정.get("기간") or {}).get("결산월")) or 12)
    except (TypeError, ValueError):
        return 12


def _국내이익(자리):
    """`_raw/dart_앵커시계열.json`(사업보고서 연결 · 사업연도별 전체 재무제표) → {해: {EPS, 순이익, 영업이익, 차입, 현금}}. 당기 칸과 가장 이른 해의 전기 칸."""
    p = os.path.join(자리, "_raw", "dart_앵커시계열.json")
    d = json.load(io.open(p, encoding="utf-8"))
    낸 = {}

    def 칸(y):
        return 낸.setdefault(y, {"EPS": None, "순이익": None, "영업이익": None, "차입": 0.0, "현금": 0.0, "차입본": False})

    def 수(x):
        try:
            return float(("%s" % x).replace(",", ""))
        except (TypeError, ValueError):
            return None
    for h in d.get("해") or []:
        y = int(h.get("사업연도"))
        for 몫, 해 in (("thstrm_amount", y), ("frmtrm_amount", y - 1)):
            if 몫 == "frmtrm_amount" and 해 in {int(z.get("사업연도")) for z in d.get("해") or []}:
                continue
            c = 칸(해)
            for x in h.get("list") or []:
                i, n, v = x.get("account_id") or "", x.get("account_nm") or "", 수(x.get(몫))
                if v is None:
                    continue
                if x.get("sj_div") in ("IS", "CIS"):
                    if i == "ifrs-full_BasicEarningsLossPerShare" and c["EPS"] is None:
                        c["EPS"] = v
                    elif i == "ifrs-full_ProfitLossAttributableToOwnersOfParent" and c["순이익"] is None:
                        c["순이익"] = v
                    elif i == "dart_OperatingIncomeLoss" and c["영업이익"] is None:
                        c["영업이익"] = v
                elif x.get("sj_div") == "BS" and 몫 == "thstrm_amount":
                    if "차입금" in n or n.endswith("사채") or "리스부채" in n:
                        c["차입"] += v
                        c["차입본"] = True
                    elif i == "ifrs-full_CashAndCashEquivalents" or "ShortTermDeposits" in i or "ShorttermDeposits" in i:
                        c["현금"] += v
    return 낸


def _naver월(종목, 시작, 끝):
    import urllib.request                                   # noqa: PLC0415
    u = ("https://api.finance.naver.com/siseJson.naver?symbol=%s&requestType=1&startTime=%s&endTime=%s&timeframe=month"
         % (종목, 시작.strftime("%Y%m%d"), 끝.strftime("%Y%m%d")))
    글 = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "ignore")
    줄 = []
    for 행 in 글.splitlines():
        칸 = [c.strip().strip("'\"[] ") for c in 행.split(",")]
        if len(칸) >= 5 and 칸[0].isdigit() and len(칸[0]) == 8:
            줄.append(("%s-%s-%s" % (칸[0][:4], 칸[0][4:6], 칸[0][6:]), float(칸[4])))
    return 줄, "api.finance.naver.com/siseJson.naver?symbol=%s (월봉 · 수정주가)" % 종목


def _yahoo월(종목, 시작, 끝):
    import urllib.parse                                     # noqa: PLC0415
    import urllib.request                                   # noqa: PLC0415
    p1 = int(datetime.datetime(시작.year, 시작.month, 시작.day, tzinfo=datetime.timezone.utc).timestamp())
    p2 = int(datetime.datetime(끝.year, 끝.month, 끝.day, tzinfo=datetime.timezone.utc).timestamp()) + 86400
    u = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=%d&period2=%d&interval=1mo" % (urllib.parse.quote(종목), p1, p2)
    d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8"))
    r = ((d.get("chart") or {}).get("result") or [None])[0] or {}
    ts, cl = r.get("timestamp") or [], (((r.get("indicators") or {}).get("quote") or [{}])[0].get("close") or [])
    return ([(datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date().isoformat(), float(c)) for t, c in zip(ts, cl) if c is not None],
            "query1.finance.yahoo.com/v8/finance/chart/%s (월봉 · 분할 반영 종가)" % 종목)


def _미국이익(자리):
    """`_raw/companyfacts.json` → {해: {EPS, 순이익, 영업이익}} — 10-K 의 회계연도(FY) 값. 순차입은 모으지 않는다(EV/EBIT 는 비운다)."""
    d = json.load(io.open(os.path.join(자리, "_raw", "companyfacts.json"), encoding="utf-8"))
    g = (d.get("facts") or {}).get("us-gaap") or {}
    낸 = {}
    for 키, 태그들, 단위 in (("EPS", ("EarningsPerShareBasic",), "USD/shares"), ("순이익", ("NetIncomeLoss",), "USD"),
                         ("영업이익", ("OperatingIncomeLoss",), "USD")):
        for t in 태그들:
            for x in ((g.get(t) or {}).get("units") or {}).get(단위) or []:
                if x.get("form") != "10-K" or x.get("fp") != "FY" or not x.get("end") or not x.get("start"):
                    continue
                s, e = datetime.date.fromisoformat(x["start"]), datetime.date.fromisoformat(x["end"])
                if not 330 <= (e - s).days <= 380:
                    continue
                c = 낸.setdefault(e.isoformat(), {"EPS": None, "순이익": None, "영업이익": None, "차입본": False})
                if c[키] is None:
                    c[키] = _n(x.get("val"))
    return 낸


def 배수띠받기(가정, 자리, 설=None):
    """⑩ 재료 — 회사 자신의 과거 연말 배수(주가수익비율 · 기업가치 대 영업이익). 월봉 종가(국내 플랫폼사 · 미국 야후 창구)와 공시 이익
    (국내 `dart_앵커시계열.json` 사업보고서 · 미국 `companyfacts.json` 10-K)을 맞대 `_raw/자기배수.json` 을 쓴다. 네트워크(작은 호출 한 번).
    결산월 종가 ÷ 그 해 기본 주당이익. 주식 수(지배 순이익 ÷ 주당이익)가 마지막 해와 설정 「주식수변화허용」 밖이면 분할 · 병합이 섞인 해라 뺀다.
    EV ≈ 시가총액 + 차입금 · 사채 · 리스부채 − 현금 · 단기금융상품(국내만 · 근사). → (경로, 해 수)."""
    import 기준일 as _기                                    # noqa: PLC0415
    설 = 설 or 설정()
    s = 설.get("자기배수") or {}
    관 = 관할(가정)
    종 = _종목(가정, 자리)
    if not 종:
        raise ValueError("종목코드 · 티커를 못 찾았다(_raw/dart_기업개황.json · 레터_주가.csv)")
    F, T = _기.재무기준일(가정), _기.평가기준일(가정)
    해수 = int(s.get("해수상한") or 10)
    시작 = datetime.date(F.year - 해수 - 1, 1, 1)
    if 관 == "KR":
        이익 = _국내이익(자리)
        값, 출 = _naver월(종, 시작, T)
        해들 = {"%d-%02d" % (y, _결산월(가정)): y for y in 이익}
        이익 = {"%d-%02d" % (y, _결산월(가정)): v for y, v in 이익.items()}
    elif 관 == "US":
        이익 = _미국이익(자리)
        값, 출 = _yahoo월(종, 시작, T)
        해들 = {e[:7]: int(e[:4]) for e in 이익}
        이익 = {e[:7]: v for e, v in 이익.items()}
    else:
        raise ValueError("관할 %s 는 아직 받지 않는다" % 관)
    월 = {}
    for 날, c in 값:
        if 날 <= T.isoformat():
            월[날[:7]] = c
    줄 = []
    for 달, v in sorted(이익.items()):
        y = 해들[달]
        if "%s-28" % 달 > F.isoformat():                       # 재무기준일 뒤에 끝난 해는 없다
            continue
        c = 월.get(달)
        eps, ni, eb = _n(v.get("EPS")), _n(v.get("순이익")), _n(v.get("영업이익"))
        주 = (ni / eps) if (ni is not None and eps) else None
        시총 = (c * 주) if (c is not None and 주 and 주 > 0) else None
        순차입 = ((v.get("차입") or 0.0) - (v.get("현금") or 0.0)) if v.get("차입본") else None
        ev = (시총 + 순차입) if (시총 is not None and 순차입 is not None) else None
        줄.append({"해": y, "결산달": 달, "종가": c, "EPS": eps, "순이익": ni, "영업이익": eb, "주식수": 주, "시가총액": 시총, "순차입": 순차입, "EV": ev,
                  "PER": (c / eps) if (c is not None and eps and eps > 0) else None,
                  "EV/EBIT": (ev / eb) if (ev is not None and eb and eb > 0) else None})
    낸 = {"형식": "자기배수/1", "만든날": datetime.date.today().isoformat(), "종목": 종, "관할": 관, "결산월": _결산월(가정),
         "출처": {"주가": 출, "이익": "dart_앵커시계열.json(사업보고서 · 연결)" if 관 == "KR" else "companyfacts.json(10-K)"},
         "평가기준일": T.isoformat(), "재무기준일": F.isoformat(), "줄": 줄}
    p = os.path.join(자리, "_raw", 자기배수이름)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(낸, f, ensure_ascii=False, indent=1)
    return p, len(줄)


def _기준해이익(가정, R):
    """평가기준일이 든 회계연도(기준일 열의 해)의 영업이익 — 그 해 실적 열과 잔여 예측 열의 2번 15 합(원 단위로 · 메타.환산배율).
    돌려줌: {"해", "영업이익", "실적개월", "추정개월"} 또는 None."""
    기 = R.get("기간") or {}
    속 = 기.get("속성") or {}
    c0 = (기.get("자리") or {}).get("기준일")
    if not c0 or (속.get(c0) or {}).get("회계연도") is None:
        return None
    y = int(속[c0]["회계연도"])
    D = R.get("2.DCF") or {}
    배율 = float(((가정.get("메타") or {}).get("환산배율")) or 1)
    합, 실, 추 = 0.0, 0.0, 0.0
    for c in 기.get("열") or []:
        a = 속.get(c) or {}
        if a.get("회계연도") is None or int(a["회계연도"]) != y or a.get("구분") not in ("실적", "예측"):
            continue
        v = _n((D.get("15") or {}).get(c))
        if v is None:
            return None
        합 += v
        if a.get("구분") == "실적":
            실 += _n(a.get("개월")) or 0.0
        else:
            추 += _n(a.get("개월")) or 0.0
    return {"해": y, "영업이익": 합 * 배율, "실적개월": 실, "추정개월": 추}


def 자기배수(가정, R, 종가, 자리, 설=None):
    """⑩ `_raw/자기배수.json` 의 지난 해들(최대 설정 「해수상한」) 연말 PER · EV/EBIT 띠(최저 · 가운데 · 최고)와 이 평가의 기준 주당가치 · 종가가
    뜻하는 배수의 자리. 띠는 「그 해 결산월 종가 ÷ 그 해 이익」 이므로 짝도 같은 정의로 — 평가기준일이 든 회계연도의 영업이익(그 해 실적 열 +
    잔여 예측 열, `_기준해이익`)으로 나눈다. EV 는 띠와 같은 근사(주당 × 주식 수 + 순차입, 주식 수 · 순차입은 자료의 마지막 해). 그 해 주당이익은
    공시 전이고 엔진에 지배 순이익이 없어 PER 은 띠만 싣고 짝을 견주지 않는다. 파일이 없거나 다른 평가기준일의 파일이면 「해당 없음」 과 까닭."""
    설 = 설 or 설정()
    s = 설.get("자기배수") or {}
    p = os.path.join(자리 or "", "_raw", 자기배수이름)
    if not 자리 or not os.path.exists(p):
        return {"해당": False, "까닭": "회사 과거 주가와 이익을 맞댄 자료(`배수띠` 단계)가 없다"}
    try:
        d = json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return {"해당": False, "까닭": "자기배수 자료를 읽지 못했다"}
    try:
        import 기준일 as _기                                # noqa: PLC0415
        T = _기.평가기준일(가정).isoformat()
    except Exception:                                        # noqa: BLE001
        T = None
    if T and d.get("평가기준일") and d["평가기준일"] != T:
        return {"해당": False, "까닭": "자기배수 자료의 평가기준일(%s)이 이 가정(%s)과 다르다 — 지난 회차 자료" % (d["평가기준일"], T)}
    해수 = int(s.get("해수상한") or 10)
    최소 = int(s.get("최소해") or 3)
    하배, 상배 = s.get("주식수변화허용") or [0.5, 2.0]
    줄 = sorted((x for x in d.get("줄") or [] if isinstance(x, dict)), key=lambda x: x["해"])[-해수:]
    if not 줄:
        return {"해당": False, "까닭": "자기배수 자료에 해가 없다"}
    끝 = 줄[-1]
    뺀 = []
    if _n(끝.get("주식수")):
        for x in 줄:
            r = (_n(x.get("주식수")) or 0) / 끝["주식수"]
            if x is not 끝 and _n(x.get("주식수")) and not (하배 <= r <= 상배):
                뺀.append(x["해"])
    쓸 = [x for x in 줄 if x["해"] not in 뺀]
    기해 = _기준해이익(가정, R)
    out = {"해당": True, "출처": d.get("출처"), "결산월": d.get("결산월"), "끝해": 끝["해"], "뺀해": 뺀, "배": [], "기준해": 기해}
    주당 = _n(_요(R).get("주당가치"))
    p0 = _n(종가)
    for 키 in ("PER", "EV/EBIT"):
        xs = [x[키] for x in 쓸 if _n(x.get(키)) is not None]
        한 = {"키": 키, "수": len(xs), "해들": [x["해"] for x in 쓸 if _n(x.get(키)) is not None]}
        if len(xs) < 최소:
            한["까닭"] = "이익이 양수인 해가 %d해 — %d해 미만이라 띠를 내지 않는다" % (len(xs), 최소)
            out["배"].append(한)
            continue
        한.update({"최저": min(xs), "가운데": 분위(xs, 0.5), "최고": max(xs)})
        if 키 == "PER":
            한["짝까닭"] = "평가기준일이 든 해의 주당이익은 아직 공시되지 않았고 평가 모형에 지배 순이익 줄이 없어 견주지 않는다"
            out["배"].append(한)
            continue
        주 = _n(끝.get("주식수"))
        eb = (기해 or {}).get("영업이익")
        for 쪽, v in (("모델", 주당), ("종가", p0)):
            if v is None:
                continue
            m = ((v * 주 + 끝["순차입"]) / eb) if (주 and _n(끝.get("순차입")) is not None and eb and eb > 0) else None
            한[쪽] = m
            if m is not None:
                한[쪽 + "아래해"] = sum(1 for x in xs if x < m)
        out["배"].append(한)
    return out


# ══════════════════════════════════════════════════════════════════ ⑪ 비교 대상 수
def 동종수(배수값):
    """배수 대조의 비교 대상 회사 가운데 핵심으로 고른 곳의 수. 핵심이 한 곳이거나 비교 대상 전체가 한 곳이면 경보 글."""
    동 = (배수값 or {}).get("동종") or []
    핵 = [x for x in 동 if x.get("핵심")]
    표시 = any("핵심" in x for x in 동)
    out = {"전체": len(동), "핵심": len(핵), "핵심이름": [x.get("이름") for x in 핵], "표시있음": 표시,
           "실적배수": sum(1 for x in 동 if _n(x.get("EV/EBIT")) is not None), "경보": []}
    if 표시 and len(핵) == 1:
        out["경보"].append("핵심 유사기업이 %s 한 곳뿐이다(비교 대상 %d곳 가운데). 한 회사의 사정이 베타와 배수 대조를 좌우한다" % (핵[0].get("이름"), len(동)))
        out["한곳"] = 핵[0].get("이름")
    elif len(동) == 1:
        out["경보"].append("유사기업이 %s 한 곳뿐이다. 한 회사의 사정이 베타와 배수 대조를 좌우한다" % 동[0].get("이름"))
        out["한곳"] = 동[0].get("이름")
    return out


# ══════════════════════════════════════════════════════════════════ 한데 모아
def 셈(가정, 자리, R들=None, 설=None):
    import importlib                                          # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    from 엔진.계산 import 계산                                # noqa: PLC0415
    설 = 설 or 설정()
    R들 = R들 or {s: 계산(가정, s) for s in ("비관", "기준", "낙관")}
    종 = _n(M.종가(가정))
    낸 = {"형식": 형식, "만든날": datetime.date.today().isoformat(), "평가기준일": (가정.get("메타") or {}).get("평가기준일"),
         "값을바꿈": False, "신호": []}
    위 = 위치(R들, 종)
    낸["위치"] = 위
    낸["시장변동"] = 시장변동(가정, R들["기준"], 자리, 설, 종)
    낸["지주"] = 지주(가정, R들["기준"], 설)
    import 피어경로                                         # noqa: PLC0415 — 1.1.4: 쓴 βU 재료 · 창 끝 · 고른 까닭을 산출에 찍는다(레터 · 모델밖가치 · 이례표시가 같은 판)
    고 = 피어경로.βU재료고르기(자리, 가정)
    낸["유사기업재료"] = {k: 고[k] for k in ("상대", "창끝", "까닭", "후보수")} if 고 else None
    낸["배수"] = 배수(가정, R들["기준"], 종, 자리, 설)
    낸["베타서열"] = 베타서열(가정, R들["기준"], 고)
    낸["시나리오폭"] = 시나리오폭(가정, R들, 위, 설)
    try:
        낸["영구짝"] = M.g짝판(가정, "기준", R들["기준"], 설.get("영구짝"))
    except Exception as e:                                   # noqa: BLE001
        낸["영구짝"] = {"까닭": "셈 실패 — %s" % e}
    낸["영구짝"]["ERP출처"] = ERP출처(가정, 설)
    낸["영구짝"]["기본값"] = 영구기본값(가정, 낸["영구짝"], 설)
    if 위.get("범위") in ("아래", "위"):
        낸["신호"].append({"출처": "갭해석", "종류": "범위 밖", "대상": "기준", "값": 위.get("로그위치"), "등급": "참고",
                         "글": "평가기준일 종가가 비관 ~ 낙관 시나리오 범위 %s에 있다(로그 위치 %s)" % (
                             {"아래": "아래", "위": "위"}[위["범위"]], ("%.2f" % 위["로그위치"]) if 위.get("로그위치") is not None else "—")})
    for g in 낸["시장변동"].get("경보") or []:
        낸["신호"].append({"출처": "갭해석", "종류": "시장 변동", "대상": "기준", "값": 낸["시장변동"].get("지수로그"), "등급": "경보", "글": g})
    if 낸["배수"].get("압축") in ("아래", "위"):
        낸["신호"].append({"출처": "갭해석", "종류": "배수 압축", "대상": "기준", "값": 낸["배수"]["모델"]["EV/EBIT실적"], "등급": "참고",
                         "글": "모델 값의 실적 EV/EBIT 가 동종 사분위 %s에 있다" % 낸["배수"]["압축"]})
    for g in 낸["시나리오폭"].get("경보") or []:
        낸["신호"].append({"출처": "갭해석", "종류": "시나리오 폭", "대상": "비관 · 낙관", "값": None, "등급": "경보", "글": g})
    if 낸["지주"].get("발동"):
        낸["신호"].append({"출처": "갭해석", "종류": "지주 관문", "대상": "기준", "값": 낸["지주"].get("지분몫"), "등급": "참고",
                         "글": "지주 할인 보조 시나리오가 선다(%s)" % " · ".join(낸["지주"].get("발동까닭") or [])})
    서 = 낸.get("베타서열") or {}
    if 서.get("경보"):
        낸["신호"].append({"출처": "갭해석", "종류": "베타 서열", "대상": "기준", "값": 서.get("Ke"), "문턱": 서.get("Kd"), "등급": "경보",
                         "글": "βU 가중 결과 %.3f 의 자기자본비용 %.2f%% 가 세전 타인자본비용 %.2f%% + %.1f%%p 보다 낮다 — 문턱까지 올린 βU 는 %.3f 다" % (
                             서["βU"], 서["Ke"] * 100, 서["Kd"] * 100, 서["문턱"] * 100, 서["하한βU"])})
    낸["근거리폭"] = 근거리폭(가정, R들, 자리, 설)
    for g in 낸["근거리폭"].get("경보") or []:              # 경보는 자체검사 89 가 낸다(여기서는 참고 — 두 번 세지 않는다)
        낸["신호"].append({"출처": "갭해석", "종류": "첫 두 해 폭", "대상": "비관 · 낙관", "값": None, "등급": "참고", "글": g})
    try:
        낸["시장기대"] = 시장기대(가정, R들, 종, 설)
    except Exception as e:                                   # noqa: BLE001
        낸["시장기대"] = {"해당": False, "까닭": "셈 실패 — %s" % e}
    낸["영구점검"] = 영구점검(가정, R들, 자리, 설, 낸["영구짝"])
    for g in 낸["영구점검"].get("경보") or []:              # 경보는 자체검사 90 이 낸다
        낸["신호"].append({"출처": "갭해석", "종류": "영구가치 점검", "대상": "기준", "값": None, "등급": "참고", "글": g})
    낸["수주공시"] = 수주공시빈곳(가정, 자리, R들["기준"])
    낸["자기배수"] = 자기배수(가정, R들["기준"], 종, 자리, 설)
    낸["동종수"] = 동종수(낸["배수"])
    for g in 낸["동종수"].get("경보") or []:                # 경보는 자체검사 91 이 낸다
        낸["신호"].append({"출처": "갭해석", "종류": "핵심 유사기업 수", "대상": "기준", "값": 낸["동종수"]["핵심"], "등급": "참고", "글": g})
    짝 = 낸["영구짝"]
    if 짝.get("상한넘음"):
        낸["신호"].append({"출처": "갭해석", "종류": "영구성장률 상한", "대상": "기준", "값": 짝.get("g"), "등급": "참고",     # 경보는 자체검사 ⑲-⑧ 이 낸다
                         "글": "영구성장률 %.2f%% 가 영구기간 무위험이자율 %.2f%% 보다 높다" % (100 * 짝["g"], 100 * 짝["Rf"])})
    return 낸


def 수주공시빈곳(가정, 자리, R=None):
    """`_raw/수주공시.json` 이 있으면 레터 한 줄 재료: 최근 몇 해(설정 `기간없음해수`)에 공시된 계약 가운데
    기간이 없어 인도 예정표에 넣지 못한 계약 건수 · 금액과 그 공시 해 범위, 공시가 매출을 덮는 비율(다음 회계연도 공시 인도 예정 ÷ 재무기준일까지
    최근 네 분기 매출)과 문턱 아래 여부. 최근 네 분기 매출이 없으면 덮는 비율은 None. 금액은 모델 금액 단위(`레터.단위배`).
    값에 잇지 않는다. 장부가 없거나 원화가 아니면 {"해당": False}."""
    p = os.path.join(자리 or "", "_raw", "수주공시.json")
    메 = 가정.get("메타") or {}
    if not 자리 or not os.path.exists(p):
        return {"해당": False, "까닭": "수주 공시 장부 없음"}
    if (메.get("표시통화") or "KRW") != "KRW":
        return {"해당": False, "까닭": "표시통화가 원이 아니다(공시 금액은 원)"}
    try:
        import 수주공시 as _수주                              # noqa: PLC0415
        import 기간축 as _축                                   # noqa: PLC0415
        import 레터 as _레                                     # noqa: PLC0415
        장 = json.load(io.open(p, encoding="utf-8"))
        평가, 재무 = _축._두날짜(가정)
        안 = _수주.안분(장, "%s" % 평가, "%s" % 재무, int(((가정.get("기간") or {}).get("결산월")) or 12))
        덮 = _수주.덮음(안, _수주.최근4분기(가정, os.path.join(자리, "가정.json"), R))
        배 = _레.단위배(메)
    except Exception as e:                                   # noqa: BLE001
        return {"해당": False, "까닭": "셈 실패 — %s" % e}
    없 = 안.get("기간없음") or {}
    return {"해당": True, "기간없음건수": 없.get("건수") or 0, "기간없음금액": (없.get("금액원") or 0.0) / 배,
            "기간없음첫해": 없.get("첫해"), "기간없음끝해": 없.get("끝해"),
            "덮는비율": 덮.get("비율"), "덮음문턱": 덮["문턱"], "덮음낮음": bool(덮.get("낮음")), "회계연도": 덮["회계연도"]}


def 베타서열(가정, R, 고=None):
    """1.1.4 — βU 재료의 정밀도 가중 결과(사후)와 이 평가가 채택한 βU 의 서열(Ke ≥ 세전 Kd + 문턱 — `βU본값.서열하한`).
    → {"βU"(사후), "Ke", "Kd", "차", "문턱", "경보", "하한βU", "올린값", "채택": {…}} 또는 None(재료 · 축소 없음)."""
    import βU본값 as _본                                     # noqa: PLC0415
    W = (R.get("WACC") or {}).get("예측기간") or {}
    s = _본._축소설정()
    문 = float(s.get("서열문턱", 0.01))
    축 = None
    if 고:
        try:
            d = json.load(io.open(고["경로"], encoding="utf-8"))
            b = d.get("본값") or {}
            축 = b.get("축소") if isinstance(b.get("축소"), dict) else ((b.get("세겹") or {}).get("축소규칙"))
        except (OSError, ValueError):
            축 = None
    if not isinstance(축, dict) or not 축.get("적용") or _n(축.get("사후")) is None:
        return None
    서 = _본.서열하한(_n(축["사후"]), W, 문)
    if not 서:
        return None
    채 = _n(W.get("베타u"))
    if 채 is not None:
        서["채택"] = _본.서열하한(채, W, 문)
    return 서


def ERP출처(가정, 설=None):
    """성숙시장 ERP(3번 103)의 근거 글이 내재 ERP 를 가리키나 → {"내재": bool, "글": 근거 앞부분}. 근거 칸이 없으면 내재 = None."""
    s = ((설 or 설정()).get("영구짝") or {})
    근 = (가정.get("WACC근거") or {}).get("103")
    글 = json.dumps(근, ensure_ascii=False) if 근 is not None else ""
    if not 글:
        return {"내재": None, "글": None}
    말 = list(s.get("내재ERP말") or ["Implied", "implied", "내재"])
    return {"내재": any(w in 글 for w in 말), "글": 글[:240], "끝성장": s.get("내재ERP끝성장") or "무위험이자율", "확인": s.get("확인")}


def 영구기본값(가정, 짝, 설=None):
    """g 의 기본 상한 · 기본값(1.1.3 B3) — 상한 = 영구기간 무위험이자율. 기본값 = 그 나라 설정(국가기본)이 있으면 그 값, 없으면 내재 ERP 짝(Rf − 근처폭)."""
    s = ((설 or 설정()).get("영구짝") or {})
    국 = (s.get("국가기본") or {}).get(관할(가정))
    if isinstance(국, dict) and _n(국.get("값")) is not None:
        return {"값": min(_n(국["값"]), _n(짝.get("Rf")) or 1.0), "상한": 짝.get("Rf"), "출처": "국가기본(%s)" % 관할(가정), "근거": 국.get("근거")}
    return {"값": 짝.get("g짝"), "상한": 짝.get("Rf"), "출처": "내재 ERP 짝(영구기간 무위험이자율 − 근처폭)", "근거": s.get("확인")}


def _가정해시(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def 쓰기(낸, 가정경로, 낼=None):
    p = 낼 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", 산출이름)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(낸, f, ensure_ascii=False, indent=1)
    return p


def 화면(낸):
    위 = 낸["위치"]
    줄 = ["갭 해석 — 종가 %s · 비관 %.6g · 기준 %.6g · 낙관 %.6g · 범위 %s%s" % (
        위.get("종가"), 위.get("비관") or 0, 위.get("기준") or 0, 위.get("낙관") or 0, 위.get("범위"),
        (" (로그 위치 %.2f)" % 위["로그위치"]) if 위.get("로그위치") is not None else "")]
    m = 낸["시장변동"]
    if m.get("날짜둘"):
        줄.append("  시장 변동 %s → %s — F 갭 %s · T 갭 %s · 주가 로그 %s · %s 로그 %s" % (
            m["F"], m["T"], _p(m.get("F갭")), _p(m.get("T갭")), _p(m.get("주가로그")), m.get("지수이름") or "지수", _p(m.get("지수로그"))))
    j = 낸["지주"]
    줄.append("  지주 — 지분성 몫 %s · 비지배 몫 %s · 발동 %s%s" % (_p(j.get("지분몫")), _p(j.get("비지배몫")), j.get("발동"),
                                                   (" · 할인판 " + " · ".join("%d%% %.6g" % (100 * x["할인"], x["주당"]) for x in j.get("할인판") or [])) if j.get("할인판") else ""))
    b = 낸["배수"]
    줄.append("  배수 — 모델 EV/EBIT 내년 %s · 실적 %s · 종가 내년 %s · 동종 실적 EV/EBIT 중앙 %s(%d곳) · 압축 %s" % (
        _x(b["모델"].get("EV/EBIT내년")), _x(b["모델"].get("EV/EBIT실적")), _x((b.get("종가") or {}).get("EV/EBIT내년")),
        _x(b["분포"]["EV/EBIT"].get("중앙")), b["분포"]["EV/EBIT"]["수"], b.get("압축")))
    for g in 낸["시나리오폭"].get("경보") or []:
        줄.append("  ! " + g)
    짝 = 낸.get("영구짝") or {}
    if 짝.get("주당") is not None:
        줄.append("  g 짝 — g %.2f%% · Rf %.2f%% · g 짝 %.2f%% → 주당 %.6g(%+.1f%%) · 필요 %s" % (
            100 * 짝["g"], 100 * 짝["Rf"], 100 * 짝["g짝"], 짝["주당"], 100 * (짝.get("변화") or 0), 짝.get("필요")))
    return "\n".join(줄)


def _p(x):
    return ("%+.1f%%" % (100 * x)) if _n(x) is not None else "—"


def _x(x):
    return ("%.1f배" % x) if _n(x) is not None else "—"


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:                                        # noqa: BLE001
        pass
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "지수받기":
        ap = argparse.ArgumentParser(description="대표 지수 일봉 → 레터_지수.csv")
        ap.add_argument("가정")
        ap.add_argument("--자리")
        a = ap.parse_args(argv[1:])
        try:
            가정 = json.load(io.open(a.가정, encoding="utf-8"))
            p, n = 지수받기(가정, a.자리 or os.path.dirname(os.path.abspath(a.가정)))
        except (OSError, ValueError) as e:
            print("입력오류 — %s" % e)
            return 입력오류
        print("레터_지수.csv — %d일 → %s" % (n, p))
        return 통과
    if argv and argv[0] == "배수띠받기":
        ap = argparse.ArgumentParser(description="회사 과거 연말 배수(주가 월봉 × 공시 이익) → _raw/자기배수.json")
        ap.add_argument("가정")
        ap.add_argument("--자리")
        a = ap.parse_args(argv[1:])
        try:
            가정 = json.load(io.open(a.가정, encoding="utf-8"))
            p, n = 배수띠받기(가정, a.자리 or os.path.dirname(os.path.abspath(a.가정)))
        except (OSError, ValueError, KeyError) as e:
            print("입력오류 — %s" % e)
            return 입력오류
        print("자기배수 — %d해 → %s" % (n, p))
        return 통과
    ap = argparse.ArgumentParser(description="갭 해석 — 범위 밖 신호 · 시장 변동 · 지주 · 배수 · 시나리오 폭 · g 짝(값을 바꾸지 않는다)")
    ap.add_argument("가정")
    ap.add_argument("--낼")
    ap.add_argument("--자리", help="회차 폴더(기본: 가정 곁)")
    a = ap.parse_args(argv)
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
        낸 = 셈(가정, a.자리 or os.path.dirname(os.path.abspath(a.가정)))
    except (OSError, ValueError, KeyError) as e:
        print("입력오류 — %s" % e)
        return 입력오류
    낸["가정해시"] = _가정해시(a.가정)
    p = 쓰기(낸, a.가정, a.낼)
    print(화면(낸))
    print("→ %s" % p)
    return 통과


if __name__ == "__main__":
    sys.exit(main())
