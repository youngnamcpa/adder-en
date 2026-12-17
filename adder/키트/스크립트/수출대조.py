# -*- coding: utf-8 -*-
"""수출대조 · 관세청 품목별 수출로 남은 분기 매출을 먼저 보고 ADDER 추정과 맞댄다.

무엇을 하나
  1. 후보 품목코드(HS): 사업보고서 「주요 제품 등의 현황」 표의 품목 이름을 읽고, 관세청 HS 품목명 표(4단위 · 6단위 한국어 이름)와 낱말로 맞춘다.
     사람이 회사와 HS 를 짝짓지 않는다. 품목 낱말과 HS 이름 낱말을 잇는 보조표는 `수출대조설정.json` 「낱말표」 에 있다(회사 이름 없음)
  2. 관문: 회사 분기 매출(연결 · OpenDART)과 후보 HS 의 분기 수출액(천 달러)을 전년 같은 분기 대비 로그 변화로 맞댄다.
        ln(매출_q ÷ 매출_q-4) = a + b × ln(수출_q ÷ 수출_q-4)
     한 해씩 빼고 맞추기(그 해 네 분기를 빼고 나머지로 a · b 를 잡아 뺀 해를 맞힌다)의 평균 절대 오차율이 설정 문턱 안이고,
     수출을 안 쓴 단순 판(남은 해 평균 변화)보다 작을 때만 통과한다. 분기 수 · 해 수가 모자라면 떨어뜨린다
  3. 대조: 평가기준일에 공표되어 있었을 달까지만 써서(설정 「공표일」) 재무기준일 뒤 분기의 매출을 먼저 보고,
     ADDER 엔진의 그 분기 열(예: 4Q26E · 4.Sales 54)과 차이율을 낸다. 값은 바꾸지 않는다. 경보는 자체검사가 낸다

환율: 따로 넣지 않는다. 전년 같은 분기 대비 변화로 맞추므로 환율 수준은 지워지고, 환율 변화는 오차에 남는다.
한계: 수출 통계는 국내에서 내보낸 물량만 센다(해외 공장 · 국내 판매 없음). HS 안에는 다른 회사 물량이 섞인다.
      재무기준일 뒤 분기는 공표된 달만 쓴다(한 달뿐이면 그 달의 전년 같은 달 대비로 본다). 12월 결산 회사만 다룬다.

사용
  python 스크립트/수출대조.py 가정.json [--낼 _raw/수출대조.json] [--오프라인] [--사후실적]
  python 스크립트/수출대조.py --회사 <고유번호> --기준일 YYYY-MM-DD --재무기준일 YYYY-MM-DD [--작업 폴더]   # 조사 모드(가정 없음 · 맞댐 생략)
  --hs 를 주면 자동 후보 곁에 더한다(근거 「지정」).
낸 것: 「수출대조/1」 {형식 · 판정(대조 | 생략) · 생략사유 · 원천 · 문턱 · 설정 · 입력 · 품목 · 후보[] · 고른후보 · 대조[] · 신호[]}
키: 관세청 경로는 키가 없다. OpenDART 키(OPENDART_API_KEY)는 환경변수에서만 읽고 찍지 않는다.
종료 코드 0 통과(생략 · 경보여도 · 받기 실패도 생략으로 적고 0) · 2 입력오류.
"""
from __future__ import annotations

import argparse
import datetime
import glob
import io
import json
import math
import os
import re
import sys
import time

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 입력오류  # noqa: E402

형식 = "수출대조/1"
설정기본 = os.path.join(여기, "수출대조설정.json")
매출계정 = re.compile(r"^\s*(매출액|수익\s*\(\s*매출액\s*\)|영업수익|매출|수익)\s*$")
보고서코드 = {1: "11013", 2: "11012", 3: "11014", 4: "11011"}


class 키없음(Exception):
    pass


def 설정읽기(p=None):
    with io.open(p or 설정기본, encoding="utf-8") as f:
        return json.load(f)


def _읽기(p, 기본=None):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return 기본


def _쓰기(p, 것):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with io.open(p + ".쓰는중", "w", encoding="utf-8") as f:
        json.dump(것, f, ensure_ascii=False, indent=1, default=str)
    os.replace(p + ".쓰는중", p)


def _수(s):
    s = ("%s" % (s if s is not None else "")).replace(",", "").strip()
    if s in ("", "-"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


# ══════════════════════════════════════════════════════════ 날짜 · 분기

def 마지막공표달(기준일, 공표일):
    """평가기준일 T 에 공표되어 있었을 마지막 달 YYYY-MM. 날이 공표일 앞이면 두 달 전, 아니면 앞 달."""
    d = datetime.date.fromisoformat("%s" % 기준일)
    뒤로 = 2 if d.day < int(공표일) else 1
    y, m = d.year, d.month - 뒤로
    while m <= 0:
        y, m = y - 1, m + 12
    return "%04d-%02d" % (y, m)


def 분기(연월):
    y, m = int(연월[:4]), int(연월[5:7])
    return y, (m - 1) // 3 + 1


def 분기글(yq):
    return "%dQ%02d" % (yq[1], yq[0] % 100)


def 앞분기(yq, n=1):
    y, q = yq
    k = y * 4 + (q - 1) - n
    return k // 4, k % 4 + 1


def 분기수출(월값, 까지=None):
    """{연월(YYYY-MM): 금액}, 돌려줌 {(연, 분기): {"합", "달": [연월]}}. 까지(YYYY-MM) 뒤 달은 버린다."""
    낸 = {}
    for ym, v in 월값.items():
        if v is None or (까지 and ym > 까지):
            continue
        k = 분기(ym)
        d = 낸.setdefault(k, {"합": 0.0, "달": []})
        d["합"] += v
        d["달"].append(ym)
    for d in 낸.values():
        d["달"].sort()
    return 낸


# ══════════════════════════════════════════════════════════ 관문(한 해씩 빼고 맞추기)

def _적합(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 1e-12:
        return None
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return my - b * mx, b


def 짝만들기(매출, 수출):
    """매출 {(연,분기): 값} · 수출 {(연,분기): {"합","달"}}, 돌려줌 온전한 분기(석 달)만 [{분기, x, y, 앞매출, 매출}]."""
    낸 = []
    for k in sorted(매출):
        p = 앞분기(k, 4)
        e, ep = 수출.get(k), 수출.get(p)
        if p not in 매출 or not e or not ep or len(e["달"]) != 3 or len(ep["달"]) != 3:
            continue
        r, rp = 매출[k], 매출[p]
        if not (r and rp and r > 0 and rp > 0 and e["합"] > 0 and ep["합"] > 0):
            continue
        낸.append({"분기": k, "x": math.log(e["합"] / ep["합"]), "y": math.log(r / rp), "앞매출": rp, "매출": r})
    return 낸


def 한해씩빼기(짝들):
    """돌려줌: {"분기수", "해수", "오차"(MAPE), "단순오차", "방향일치율", "a", "b", "맞춤": [...] } | None(해가 둘 미만)."""
    해들 = sorted({z["분기"][0] for z in 짝들})
    if len(해들) < 2:
        return None
    오, 단, 같, 맞춤 = [], [], [], []
    for Y in 해들:
        안, 밖 = [z for z in 짝들 if z["분기"][0] != Y], [z for z in 짝들 if z["분기"][0] == Y]
        ab = _적합([z["x"] for z in 안], [z["y"] for z in 안])
        if ab is None or not 안:
            continue
        평 = sum(z["y"] for z in 안) / len(안)
        for z in 밖:
            예 = z["앞매출"] * math.exp(ab[0] + ab[1] * z["x"])
            순 = z["앞매출"] * math.exp(평)
            오.append(abs(예 / z["매출"] - 1))
            단.append(abs(순 / z["매출"] - 1))
            같.append((ab[0] + ab[1] * z["x"] >= 0) == (z["y"] >= 0))
            맞춤.append({"분기": 분기글(z["분기"]), "실적": z["매출"], "맞춘값": 예, "오차율": 예 / z["매출"] - 1})
    if not 오:
        return None
    전 = _적합([z["x"] for z in 짝들], [z["y"] for z in 짝들]) or (None, None)
    return {"분기수": len(짝들), "해수": len(해들), "오차": sum(오) / len(오), "단순오차": sum(단) / len(단),
            "방향일치율": sum(같) / len(같), "a": 전[0], "b": 전[1], "맞춤": 맞춤}


def 관문(검, 설정):
    """한해씩빼기 결과, 돌려줌 (통과, 까닭)."""
    g = 설정["관문"]
    if 검 is None:
        return False, "맞춘 분기가 없다(겹치는 해가 둘 미만)"
    if 검["분기수"] < int(g["최소분기수"]) or 검["해수"] < int(g["최소해수"]):
        return False, "표본이 작다(분기 %d · 해 %d, 최소 %s · %s)" % (검["분기수"], 검["해수"], g["최소분기수"], g["최소해수"])
    if 검["오차"] > float(g["LOOCV오차문턱"]):
        return False, "오차 %.1f%% 가 문턱 %.1f%% 밖" % (검["오차"] * 100, float(g["LOOCV오차문턱"]) * 100)
    if g.get("단순보다나아야") and not 검["오차"] < 검["단순오차"]:
        return False, "수출을 안 쓴 단순 판(%.1f%%)보다 낫지 않다(%.1f%%)" % (검["단순오차"] * 100, 검["오차"] * 100)
    return True, "통과(오차 %.1f%% · 단순 판 %.1f%%)" % (검["오차"] * 100, 검["단순오차"] * 100)


def 먼저보기(검, 매출, 수출월, 목표, 까지):
    """목표 분기의 매출을 공표된 달까지로 먼저 본다, 돌려줌 dict | None. 달이 없으면 None."""
    달 = [ym for ym in sorted(수출월) if 분기(ym) == 목표 and ym <= 까지 and 수출월[ym] is not None]
    p = 앞분기(목표, 4)
    if not 달 or p not in 매출 or 검.get("a") is None:
        return None
    앞달 = ["%04d-%s" % (int(ym[:4]) - 1, ym[5:7]) for ym in 달]
    if any(수출월.get(x) in (None, 0) for x in 앞달):
        return None
    x = math.log(sum(수출월[m] for m in 달) / sum(수출월[m] for m in 앞달))
    return {"분기": 분기글(목표), "수출로본매출": 매출[p] * math.exp(검["a"] + 검["b"] * x), "앞해같은분기매출": 매출[p],
            "수출변화": math.exp(x) - 1, "쓴달": 달, "쓴달수": len(달)}


# ══════════════════════════════════════════════════════════ 품목 이름 · HS 후보

def 품목읽기(html):
    """사업보고서 원문, 돌려줌 [{"품목", "매출액"}] · 「주요 제품 등의 현황」 뒤 표 가운데 머리에 「품목」 이 든 칸(「상표 및 품목」 포함)이 있는 표.
    매출액 칸이 머리에 없으면 품목 칸 오른쪽 첫 숫자 칸(당기)을 쓴다. 두 줄 머리(금액 · 비율)는 건너뛴다."""
    import 수시공시 as S                                     # noqa: PLC0415 · 표 격자 읽기 재사용
    for m in re.finditer(r"주요\s*제품\s*등\s*의\s*현황", html or ""):
        for _, 격 in S.표들(html[m.start():m.start() + 40000])[:4]:
            머, 품칸, 금칸 = None, None, None
            for i, 행 in enumerate(격):
                글 = [re.sub(r"\s+", "", c["글"]) for c in 행]
                if any("품목" in g for g in 글):
                    머 = i
                    품칸 = next(j for j, g in enumerate(글) if "품목" in g)
                    금칸 = next((j for j, g in enumerate(글) if g.startswith("매출액")), None)
                    break
            if 머 is None:
                continue
            낸 = []
            for 행 in 격[머 + 1:]:
                if 품칸 >= len(행) or 행[품칸] is 격[머][품칸]:
                    continue
                이름 = re.sub(r"\s+", " ", 행[품칸]["글"]).strip()
                이름 = re.sub(r"\b([A-Za-z]{2,}) ([A-Za-z]{1,2})\b", r"\1\2", 이름)     # 원문 줄바꿈으로 갈린 영문 낱말(「Flas h」)을 잇는다
                if not 이름 or re.fullmatch(r"(합\s*계|소\s*계|계|총\s*계|-)", 이름):
                    continue
                칸들 = [금칸] if 금칸 is not None else list(range(품칸 + 1, len(행)))
                금 = None
                for j in 칸들:
                    if j < len(행):
                        금 = _수(re.sub(r"\(.*", "", 행[j]["글"]))
                        if 금 is not None:
                            break
                낸.append({"품목": 이름, "매출액": 금})
            if 낸:
                return 낸
    return []


def 낱말들(글, 설정):
    버 = set(설정.get("버릴낱말") or [])
    t = re.split(r"[\s,·/()\[\]ㆍ、:]+", 글 or "")
    return [w for w in t if w and w not in 버 and len(w) >= 2]


def 맞출낱말(품목들, 설정):
    """품목들, 돌려줌 [{"무게"(매출 비중), "낱말": {품목 낱말: [HS 이름에서 찾을 낱말]}}]. 낱말표로 넓히고 품목 낱말 자체도 쓴다(끝 「용 · 의 · 에」 는 떼어 본다)."""
    표 = {k: v for k, v in (설정.get("낱말표") or {}).items() if not k.startswith("_")}
    합 = sum((p.get("매출액") or 0) for p in 품목들 if (p.get("매출액") or 0) > 0) or 0
    낸 = []
    for p in 품목들:
        w8 = (p["매출액"] / 합) if (합 and (p.get("매출액") or 0) > 0) else (0.0 if 합 else 1.0 / max(len(품목들), 1))
        낱 = {}
        for w in 낱말들(p["품목"], 설정):
            찾 = [w, re.sub(r"(용|의|에|용도)$", "", w)]
            for k, v in 표.items():
                if k.lower() in w.lower():
                    찾 += list(v)
            낱[w] = sorted({x for x in 찾 if x and len(x) >= 2})
        if 낱 and w8 > 0:
            낸.append({"무게": w8, "낱말": 낱})
    return 낸


def 낱말맞음(낱말, 이름소문자):
    """낱말 하나가 HS 이름(소문자)에 맞는가. 영문 · 숫자로만 된 낱말은 앞뒤가 영문 · 숫자가 아니어야 한다."""
    w = (낱말 or "").lower()
    if not w:
        return False
    if re.fullmatch(r"[a-z0-9 .\-]+", w):
        return re.search(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(w), 이름소문자) is not None
    return w in 이름소문자


def 이름점수(이름, 낱):
    """HS 이름 하나의 점수 = 품목마다 (맞은 품목 낱말 수 ÷ 그 품목 낱말 수) × 매출 비중의 합. 한 품목 낱말이 여러 HS 낱말로 맞아도 한 번.
    영문 낱말은 단어 경계로만 맞춘다(「flash」 가 「flashbulb」 에 맞지 않게). 한글 낱말은 들어 있으면 맞다."""
    점, 근 = 0.0, []
    이 = (이름 or "").lower()
    for p in 낱:
        맞 = 0
        for 원, 찾 in p["낱말"].items():
            f = next((x for x in 찾 if 낱말맞음(x, 이)), None)
            if f:
                맞 += 1
                근.append("%s(%s)" % (f, 원))
        점 += p["무게"] * 맞 / len(p["낱말"])
    return 점, sorted(set(근))


def _관세(구, 위, hs, 해="2024"):
    import requests                                          # noqa: PLC0415
    import 관세청수출입 as K                                 # noqa: PLC0415
    p = {"tradeKind": "ETS_MNK_1020000A", "priodKind": "YEAR", "priodFr": 해, "priodTo": 해, "statsBase": "acptDd", "ttwgTpcd": "1000",
         "showPagingLine": "3000", "sortColumn": "", "sortOrder": "", "hsSgnGrpCol": 구, "hsSgnWhrCol": 위, "hsSgn": hs}
    for i in range(3):
        try:
            r = requests.post(K.주소, headers=K.머리H, data=p, timeout=180)
            j = r.json()
            if isinstance(j.get("items"), list):
                return j["items"]
        except Exception:                                    # noqa: BLE001
            pass
        time.sleep(2.0 * (i + 1))
    return None


def HS이름표(캐시폴더, 자리=4, 오프라인=False):
    """HS 한국어 품목명 전체 {코드: 이름}(4단위 · 6단위). 코드 목록 한 번과 이름 150개씩(4단위 9번 · 6단위 40번 남짓) · 캐시 `<캐시폴더>/hs이름_<자리>_전체.json`."""
    p = os.path.join(캐시폴더, "hs이름_%d_전체.json" % 자리)
    d = _읽기(p)
    if isinstance(d, dict) and d:
        return d
    if 오프라인:
        return {}
    단 = {4: "HS4_SGN", 6: "HS6_SGN"}[자리]
    코드들 = []
    for i in range(1, 98, 10):                               # 한 응답은 3,000줄에서 잘린다(6단위 전체는 5천 줄 남짓) · 2단위 열 개씩
        목 = _관세(단, "HS2_SGN", ",".join("%02d" % j for j in range(i, min(i + 10, 98))))
        if 목 is None:
            return {}
        코드들 += [x["hsSgn"].strip() for x in 목 if (x.get("hsSgn") or "").strip()]
        time.sleep(0.4)
    낸 = {}
    for i in range(0, len(코드들), 150):
        r = _관세(단, 단, ",".join(코드들[i:i + 150])) or []
        for x in r:
            if (x.get("hsSgn") or "").strip():
                낸[x["hsSgn"].strip()] = (x.get("korePrlstNm") or "").strip()
        time.sleep(0.4)
    if 낸:
        _쓰기(p, 낸)
    return 낸


def 후보내기(품목들, 설정, 이름표4, 이름표6):
    """돌려줌: [{hs, 품목명, 근거낱말, 점수}] · 6단위 이름 점수 위 몇 개와 4단위(자기 이름 점수 · 맞은 6단위의 위 코드) 위 몇 개(설정 「후보수」).
    6단위 이름에 아래 품목명(「부분품」 같은 짧은 이름)만 있으면 4단위 이름을 앞에 붙여 맞춘다."""
    낱 = 맞출낱말(품목들, 설정)
    n4, n6 = int(설정["후보수"]["HS4"]), int(설정["후보수"]["HS6"])
    여섯 = []
    for k6, v6 in 이름표6.items():
        점, 근 = 이름점수(v6, 낱)
        if 점 > 0:
            여섯.append({"hs": k6, "품목명": v6, "근거낱말": 근, "점수": round(점, 4)})
    여섯.sort(key=lambda z: (-z["점수"], z["hs"]))
    여섯 = 여섯[:n6]
    넷 = {}
    for k4, v4 in 이름표4.items():
        점, 근 = 이름점수(v4, 낱)
        if 점 > 0:
            넷[k4] = {"hs": k4, "품목명": v4, "근거낱말": 근, "점수": round(점, 4)}
    for z in 여섯:
        k4 = z["hs"][:4]
        if k4 in 이름표4:
            옛 = 넷.get(k4) or {"hs": k4, "품목명": 이름표4[k4], "근거낱말": [], "점수": 0.0}
            옛["점수"] = round(max(옛["점수"], z["점수"]), 4)
            옛["근거낱말"] = sorted(set(옛["근거낱말"]) | {"아래 %s" % z["hs"]})
            넷[k4] = 옛
    넷 = sorted(넷.values(), key=lambda z: (-z["점수"], z["hs"]))[:n4]
    return 넷 + 여섯


# ══════════════════════════════════════════════════════════ OpenDART · 분기 매출 · 사업보고서

def _dart(path, **kw):
    import dart_fetch as DF                                  # noqa: PLC0415
    if not DF.KEY:
        raise 키없음("OPENDART_API_KEY 가 환경변수에 없다")
    try:
        return DF._get(path, **kw)
    except Exception as e:                                   # noqa: BLE001 · 오류 글에 키가 든 주소가 섞일 수 있어 종류만 낸다
        raise RuntimeError("OpenDART %s 못 받음(%s)" % (path, type(e).__name__)) from None


def 분기매출받기(고유, 해들, 캐시폴더, 오프라인=False):
    """돌려줌: {"YYYY-보고서코드": list.json 응답} 캐시(`분기매출_<고유>.json`). 없는 해만 받는다."""
    p = os.path.join(캐시폴더, "분기매출_%s.json" % 고유)
    캐 = _읽기(p, {}) or {}
    바뀜 = False
    for y in 해들:
        for 코 in 보고서코드.values():
            k = "%d-%s" % (y, 코)
            if k in 캐:
                continue
            if 오프라인:
                continue
            j = _dart("fnlttSinglAcnt.json", corp_code=고유, bsns_year=str(y), reprt_code=코).json()
            if (j or {}).get("status") == "020":
                raise RuntimeError("OpenDART 일일 한도 초과(020)")
            캐[k] = {"status": (j or {}).get("status"), "list": [x for x in (j or {}).get("list") or [] if 매출계정.match(x.get("account_nm") or "")]}
            바뀜 = True
    if 바뀜:
        _쓰기(p, 캐)
    return 캐


def 분기매출(캐, 기준일=None):
    """캐시, 돌려줌 ({(연,분기): 원}, {(연,분기): 공시일}). 4분기 = 연간 − 3분기 누계. 연결(CFS) 먼저, 없으면 별도. 공시일 > 기준일이면 뺀다."""
    def 줄(y, 코):
        xs = (캐.get("%d-%s" % (y, 코)) or {}).get("list") or []
        for fs in ("CFS", "OFS"):
            for x in xs:
                if x.get("fs_div") == fs:
                    return x
        return None
    해들 = sorted({int(k[:4]) for k in 캐})
    값, 날 = {}, {}
    for y in 해들:
        for q in (1, 2, 3, 4):
            x = 줄(y, 보고서코드[q])
            if not x:
                continue
            일 = "%s-%s-%s" % (x["rcept_no"][:4], x["rcept_no"][4:6], x["rcept_no"][6:8])
            if 기준일 and 일 > "%s" % 기준일:
                continue
            if q in (1, 2, 3):
                v = _수(x.get("thstrm_amount"))
            else:
                x3 = 줄(y, 보고서코드[3])
                a, c = _수(x.get("thstrm_amount")), _수((x3 or {}).get("thstrm_add_amount"))
                v = (a - c) if (a is not None and c is not None) else None
            if v is not None:
                값[(y, q)] = v
                날[(y, q)] = 일
    return 값, 날


def 사업보고서원문(작업, 고유, 기준일, 캐시폴더, 오프라인=False):
    """기준일 앞 마지막 사업보고서 본문, 돌려줌 (html, 출처). 작업 폴더 `_raw/사업20*/<접수번호>.xml` 을 먼저, 없으면 OpenDART 로 받는다."""
    후 = []
    for p in glob.glob(os.path.join(작업 or "", "_raw", "사업20*", "*.xml")):
        m = re.fullmatch(r"(\d{14})\.xml", os.path.basename(p))
        if m and "%s-%s-%s" % (m.group(1)[:4], m.group(1)[4:6], m.group(1)[6:8]) <= "%s" % 기준일:
            후.append((m.group(1), p))
    if 후:
        접, p = max(후)
        return io.open(p, encoding="utf-8", errors="ignore").read(), "작업 폴더 %s(접수 %s)" % (os.path.relpath(p, 작업), 접)
    if not 고유:
        return None, "사업보고서 원문 없음(작업 폴더에 없고 고유번호가 없다)"
    d = datetime.date.fromisoformat("%s" % 기준일)
    목p = os.path.join(캐시폴더, "사업보고서목록_%s_%s.json" % (고유, d.isoformat()))
    목 = _읽기(목p)
    if 목 is None:
        if 오프라인:
            return None, "사업보고서 목록 캐시 없음(오프라인)"
        j = _dart("list.json", corp_code=고유, bgn_de="%04d0101" % (d.year - 2), end_de=d.strftime("%Y%m%d"), pblntf_detail_ty="A001",
                  page_count=100).json()
        목 = [x for x in (j or {}).get("list") or [] if re.search(r"사업보고서", x.get("report_nm") or "")]
        _쓰기(목p, 목)
    if not 목:
        return None, "기준일 앞 2년 안에 사업보고서가 없다"
    접 = max(x["rcept_no"] for x in 목)
    p = os.path.join(캐시폴더, "사업보고서_%s.xml" % 접)
    if not os.path.exists(p):
        if 오프라인:
            return None, "사업보고서 원문 캐시 없음(오프라인)"
        import zipfile                                       # noqa: PLC0415
        r = _dart("document.xml", rcept_no=접)
        if r.content[:2] != b"PK":
            return None, "사업보고서 원문(접수 %s)을 받지 못했다" % 접
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            n = sorted(z.namelist(), key=lambda s: (len(s), s))[0]
            바 = z.read(n)
        for 인 in ("utf-8", "cp949", "euc-kr"):
            try:
                글 = 바.decode(인)
                break
            except UnicodeDecodeError:
                글 = None
        os.makedirs(캐시폴더, exist_ok=True)
        io.open(p, "w", encoding="utf-8").write(글 or "")
    return io.open(p, encoding="utf-8").read(), "OpenDART 사업보고서(접수 %s)" % 접


# ══════════════════════════════════════════════════════════ ADDER 의 그 분기 매출

def ADDER분기매출(가정, 가정경로, 분기라벨):
    """엔진 4.Sales 54 의 그 분기 열(「4Q26E」), 돌려줌 ({시나리오: 값}, 출처) | (None, 까닭). 엔진을 못 돌리면 가정 곁 `_raw/백테스트_결과.json`."""
    열 = 분기라벨 + "E"
    try:
        import dcf엔진 as E                                   # noqa: PLC0415
        낸 = {}
        for 시 in ("비관", "기준", "낙관"):
            R = E.계산(가정, 시)
            v = ((R.get("4.Sales") or {}).get("54") or {}).get(열)
            if v is None:
                return None, "엔진에 %s 열이 없다(재무기준일 뒤 열이 한 분기가 아니다)" % 열
            낸[시] = float(v)
        return 낸, "엔진 4.Sales 54 %s 열" % 열
    except Exception as e:                                   # noqa: BLE001
        까 = "엔진을 못 돌렸다(%s)" % type(e).__name__
    b = _읽기(os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "백테스트_결과.json"))
    if isinstance(b, dict):
        낸 = {s: ((b.get("예측") or {}).get(s) or {}).get(열, {}).get("매출") for s in ("비관", "기준", "낙관")}
        if all(v is not None for v in 낸.values()):
            return 낸, "_raw/백테스트_결과.json 예측 %s" % 열
    return None, 까


# ══════════════════════════════════════════════════════════ 한 번 돌리기

def 돌리기(설정, 작업, 고유, 기준일, 재무기준일, 가정=None, 가정경로=None, 지정hs=(), 오프라인=False, 사후실적=False, 캐시폴더=None):
    캐시폴더 = 캐시폴더 or os.path.join(작업, "_raw", "수출대조캐시")
    까지 = 마지막공표달(기준일, 설정["공표"]["공표일"])
    낸 = {"형식": 형식, "만든날": datetime.date.today().isoformat(), "판정": "생략", "생략사유": None,
          "원천": {"수출": "관세청 수출입무역통계 tradedata.go.kr 「수출입 실적(품목별)」 화면 내부 요청(키 없음 · 월 · 천 달러)",
                 "이용조건": 설정["원천"].get("이용조건") or "확인 불가(원문 미확인)",
                 "분기매출": "OpenDART fnlttSinglAcnt(연결 먼저 · 4분기 = 연간 − 3분기 누계 · 공시일이 평가기준일 이하인 것만)",
                 "품목": None},
          "문턱": {"LOOCV오차": 설정["관문"]["LOOCV오차문턱"], "경보차이율": 설정["경보차이율"], "최소분기수": 설정["관문"]["최소분기수"],
                 "최소해수": 설정["관문"]["최소해수"], "단순보다나아야": 설정["관문"].get("단순보다나아야")},
          "입력": {"고유번호": 고유, "평가기준일": 기준일, "재무기준일": 재무기준일, "쓴달까지": 까지, "공표일": 설정["공표"]["공표일"]},
          "품목": [], "후보": [], "고른후보": None, "대조": [], "신호": []}

    def 생략(까닭):
        낸["판정"], 낸["생략사유"] = "생략", 까닭
        낸["신호"].append({"출처": "수출대조", "종류": "대조 생략", "글": 까닭, "등급": "참고"})
        return 낸
    if 가정 and str(((가정.get("메타") or {}).get("결산월") or 12)) not in ("12", "12월"):
        return 생략("12월 결산이 아니다(분기 맞춤을 하지 않는다)")
    try:
        html, 출 = 사업보고서원문(작업, 고유, 기준일, 캐시폴더, 오프라인)
    except 키없음 as e:
        return 생략("%s · 사업보고서 품목을 읽지 못했다" % e)
    낸["원천"]["품목"] = 출
    품 = 품목읽기(html) if html else []
    낸["품목"] = 품
    if not 품 and not 지정hs:
        return 생략("사업보고서 「주요 제품 등의 현황」 표에서 품목을 읽지 못했다(%s)" % 출)
    이4 = HS이름표(캐시폴더, 4, 오프라인) if 품 else {}
    이6 = HS이름표(캐시폴더, 6, 오프라인) if 품 else {}
    후 = 후보내기(품, 설정, 이4, 이6) if (이4 or 이6) else []
    for h in 지정hs:
        if h not in [c["hs"] for c in 후]:
            후.append({"hs": h, "품목명": None, "근거낱말": ["지정"], "점수": None})
    if not 후:
        return 생략("품목 이름과 맞는 HS 품목명이 없다(낱말표를 본다)")
    부터 = 설정.get("부터") or "2015-01"
    try:
        캐 = 분기매출받기(고유, range(int(부터[:4]), int(기준일[:4]) + 1), 캐시폴더, 오프라인)
    except 키없음 as e:
        낸["후보"] = 후
        return 생략("%s · 분기 매출을 받을 수 없어 관문과 대조를 건너뛴다" % e)
    매출, 공시일 = 분기매출(캐, 기준일)
    if not 매출:
        낸["후보"] = 후
        return 생략("평가기준일 이하에 공시된 분기 매출이 없다")
    import 관세청수출입 as K                                 # noqa: PLC0415
    월 = {}
    for 자 in sorted({len(c["hs"]) for c in 후}):
        묶 = [c["hs"] for c in 후 if len(c["hs"]) == 자]
        for i in range(0, len(묶), 8):
            조 = 묶[i:i + 8]
            p = os.path.join(캐시폴더, "수출_%s_%s_%s.json" % ("_".join(조), 부터.replace("-", ""), 까지.replace("-", "")))
            items = _읽기(p)
            if items is None:
                if 오프라인:
                    continue
                items = K.받기(조, 부터, 까지)
                if items is None:
                    낸["신호"].append({"출처": "수출대조", "종류": "수출 못 받음", "글": "HS %s 응답을 못 받았다" % 조, "등급": "참고"})
                    continue
                _쓰기(p, items)
            for hs, d in K.품목묶기(items).items():
                월[hs] = {m["연월"].replace(".", "-"): m["금액_천달러"] for m in d["월"]}
    목표들 = []
    F = datetime.date.fromisoformat("%s" % 재무기준일)
    k = 분기("%04d-%02d" % (F.year, F.month))
    while True:
        k = 앞분기(k, -1)
        if "%04d-%02d" % (k[0], (k[1] - 1) * 3 + 1) > 까지:
            break
        목표들.append(k)
    for c in 후:
        mv = 월.get(c["hs"]) or {}
        수 = 분기수출(mv, 까지)
        학 = {kk: v for kk, v in 매출.items() if kk <= 분기("%04d-%02d" % (F.year, F.month))}
        검 = 한해씩빼기(짝만들기(학, 수)) if mv else None
        통, 까 = 관문(검, 설정) if mv else (False, "수출 자료 없음")
        c.update({"분기수": (검 or {}).get("분기수", 0), "해수": (검 or {}).get("해수", 0),
                  "LOOCV오차": round(검["오차"], 4) if 검 else None, "단순오차": round(검["단순오차"], 4) if 검 else None,
                  "방향일치율": round(검["방향일치율"], 3) if 검 else None, "a": 검 and 검["a"], "b": 검 and 검["b"], "통과": 통, "까닭": 까})
        c["_검"], c["_월"] = 검, mv
    통과 = sorted([c for c in 후 if c["통과"]], key=lambda c: c["LOOCV오차"])
    낸["후보"] = [{k2: v for k2, v in c.items() if not k2.startswith("_")} for c in 후]
    if not 통과:
        return 생략("관문을 지난 HS 가 없다(후보 %d · 가장 작은 오차 %s)" % (
            len(후), min(("%.1f%%" % (c["LOOCV오차"] * 100) for c in 후 if c["LOOCV오차"] is not None), default="없음")))
    고 = 통과[0]
    낸["고른후보"] = {"hs": 고["hs"], "품목명": 고["품목명"], "LOOCV오차": 고["LOOCV오차"], "a": 고["a"], "b": 고["b"]}
    if not 목표들:
        return 생략("재무기준일 뒤 분기에 공표된 달이 없다(쓴 달 %s 까지)" % 까지)
    배 = float(((가정 or {}).get("메타") or {}).get("환산배율") or 1e6)
    단위 = ((가정 or {}).get("메타") or {}).get("금액단위") or "백만원"
    맞댐 = 0
    for 목 in 목표들:
        r = 먼저보기(고["_검"], 매출, 고["_월"], 목, 까지)
        if not r:
            continue
        줄 = {"분기": r["분기"], "수출로본매출": r["수출로본매출"] / 배, "앞해같은분기매출": r["앞해같은분기매출"] / 배, "수출변화": round(r["수출변화"], 4),
             "쓴달까지": 까지, "쓴달": r["쓴달"], "쓴달수": r["쓴달수"], "단위": 단위, "hs": 고["hs"], "ADDER매출": None, "ADDER범위": None, "차이율": None}
        if 가정 is not None:
            A, 출A = ADDER분기매출(가정, 가정경로, r["분기"])
            줄["ADDER출처"] = 출A
            if A:
                줄["ADDER매출"], 줄["ADDER범위"] = A["기준"], [A["비관"], A["낙관"]]
                줄["차이율"] = round(줄["수출로본매출"] / A["기준"] - 1, 4)          # 수출로 본 매출 ÷ ADDER 기준 - 1(자체검사 88 과 같은 방향)
                줄["범위안"] = min(A.values()) <= 줄["수출로본매출"] <= max(A.values())
                맞댐 += 1
                if abs(줄["차이율"]) > float(설정["경보차이율"]) and r["쓴달수"] >= int(설정.get("경보최소달수") or 1):
                    낸["신호"].append({"출처": "수출대조", "종류": "수출로 본 매출과 ADDER 추정이 벌어짐", "대상": r["분기"], "값": 줄["차이율"],
                                     "문턱": 설정["경보차이율"], "등급": "경보",
                                     "글": "%s 매출을 수출(HS %s, %s 까지 %d달)로 보면 %s, ADDER 기준은 %s(차이 %+.1f%%)" % (
                                         r["분기"], 고["hs"], 까지, r["쓴달수"], "{:,.0f}".format(줄["수출로본매출"]), "{:,.0f}".format(A["기준"]), 줄["차이율"] * 100)})
        if 사후실적:
            전매출, 전일 = 분기매출(분기매출받기(고유, [목[0]], 캐시폴더, 오프라인), None)
            if 목 in 전매출:
                줄["사후실적"] = {"값": 전매출[목] / 배, "공시일": 전일[목], "기준일뒤": True,
                              "수출로본오차": round(줄["수출로본매출"] / (전매출[목] / 배) - 1, 4),
                              "ADDER오차": round(줄["ADDER매출"] / (전매출[목] / 배) - 1, 4) if 줄["ADDER매출"] else None}
        낸["대조"].append(줄)
    if not 낸["대조"]:
        return 생략("재무기준일 뒤 분기를 먼저 볼 재료가 없다(전년 같은 분기 매출 또는 달)")
    if 가정 is None:
        return 생략("가정이 없어 ADDER 매출과 맞대지 않았다(조사 모드 · 수출로 본 매출만 적음)")
    if not 맞댐:
        return 생략("ADDER 의 그 분기 매출을 읽지 못했다(%s)" % 낸["대조"][0].get("ADDER출처"))
    낸["판정"] = "대조"
    return 낸


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="관세청 품목별 수출로 남은 분기 매출을 먼저 보고 ADDER 추정과 맞댄다(값 불변)")
    ap.add_argument("가정", nargs="?")
    ap.add_argument("--회사", help="고유번호(없으면 가정 곁 _raw/dart_기업개황.json)")
    ap.add_argument("--기준일")
    ap.add_argument("--재무기준일")
    ap.add_argument("--작업", help="조사 모드 작업 폴더(기본 지금 폴더)")
    ap.add_argument("--hs", action="append", default=[], help="자동 후보 곁에 더할 HS(근거 「지정」)")
    ap.add_argument("--설정")
    ap.add_argument("--캐시", help="받은 것 캐시 폴더(기본 <작업>/_raw/수출대조캐시)")
    ap.add_argument("--오프라인", action="store_true", help="네트워크 없이 캐시만")
    ap.add_argument("--사후실적", action="store_true", help="평가기준일 뒤 공시된 그 분기 실적을 따로 적는다(과거 시점 평가용 · 값에 안 씀)")
    ap.add_argument("--낼")
    a = ap.parse_args(argv)
    try:
        설정 = 설정읽기(a.설정)
    except (OSError, ValueError) as e:
        print("입력오류 · 설정을 못 읽었다(%s)" % type(e).__name__)
        return 입력오류
    가정 = None
    if a.가정:
        try:
            가정 = json.load(io.open(a.가정, encoding="utf-8"))
        except (OSError, ValueError) as e:
            print("입력오류 · 가정을 못 읽었다(%s)" % type(e).__name__)
            return 입력오류
        작업 = os.path.dirname(os.path.abspath(a.가정))
        메 = 가정.get("메타") or {}
        T = a.기준일 or 메.get("평가기준일")
        F = a.재무기준일 or 메.get("재무기준일") or T
    else:
        작업 = os.path.abspath(a.작업 or os.getcwd())
        T, F = a.기준일, a.재무기준일 or a.기준일
    고유 = a.회사 or (_읽기(os.path.join(작업, "_raw", "dart_기업개황.json"), {}) or {}).get("corp_code")
    if not T or not 고유:
        print("입력오류 · 평가기준일과 고유번호가 있어야 한다")
        return 입력오류
    try:
        낸 = 돌리기(설정, 작업, 고유, T, F, 가정, a.가정, a.hs, a.오프라인, a.사후실적, a.캐시)
    except (RuntimeError, OSError, ValueError) as e:            # 네트워크 오류 · 한도 초과 · 응답 깨짐: 생략과 사유(종료코드 0)
        낸 = {"형식": 형식, "만든날": datetime.date.today().isoformat(), "판정": "생략", "생략사유": "받기 실패(%s: %s)" % (type(e).__name__, str(e)[:120]),
              "원천": {"이용조건": 설정["원천"].get("이용조건")}, "입력": {"고유번호": 고유, "평가기준일": T, "재무기준일": F, "쓴달까지": None},
              "품목": [], "후보": [], "고른후보": None, "대조": [], "신호": []}
    낸["설정"] = {k: v for k, v in 설정.items() if k in ("공표", "관문", "후보수", "경보차이율", "경보최소달수", "부터")}
    p = a.낼 or os.path.join(작업, "_raw", "수출대조.json")
    _쓰기(p, 낸)
    print("수출대조 %s · 판정 %s%s · 쓴 달 %s 까지" % (고유, 낸["판정"], (" (%s)" % 낸["생략사유"]) if 낸["생략사유"] else "", 낸["입력"]["쓴달까지"]))
    for p0 in 낸["품목"]:
        print("  품목 %s %s" % (p0["품목"], "" if p0.get("매출액") is None else "{:,.0f}".format(p0["매출액"])))
    for c in 낸["후보"]:
        print("  HS %-6s %-28s 분기 %2s · 오차 %s · 단순 %s · %s" % (c["hs"], (c.get("품목명") or "")[:28], c.get("분기수"),
              "-" if c.get("LOOCV오차") is None else "%.1f%%" % (c["LOOCV오차"] * 100),
              "-" if c.get("단순오차") is None else "%.1f%%" % (c["단순오차"] * 100), c.get("까닭")))
    for z in 낸["대조"]:
        print("  %s 수출로 본 매출 %s %s(달 %d)%s%s" % (z["분기"], "{:,.0f}".format(z["수출로본매출"]), z["단위"], z["쓴달수"],
              (" · ADDER 기준 %s · 차이 %+.1f%%" % ("{:,.0f}".format(z["ADDER매출"]), z["차이율"] * 100)) if z.get("차이율") is not None else "",
              (" · 사후 실적 %s(수출 오차 %+.1f%%)" % ("{:,.0f}".format(z["사후실적"]["값"]), z["사후실적"]["수출로본오차"] * 100)) if z.get("사후실적") else ""))
    for s in 낸["신호"]:
        print("  [%s] %s" % (s["등급"], s["글"]))
    print("  낸 곳 %s" % p)
    return 통과


if __name__ == "__main__":
    sys.exit(main())
