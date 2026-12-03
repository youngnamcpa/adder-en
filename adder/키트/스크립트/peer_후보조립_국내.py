# -*- coding: utf-8 -*-
"""C1 후보 조립(국내) — 경로 ①②④ 조인 · 싼 층 컷 · 슬롯 순위 · 핵심/예비 확정 초안.

왜 있는가 (펄어비스 회차 펄28)
    경로 조인·컷·순위를 할 본체 도구가 없어 회차가 1회성 스크립트(`_c1_펄어비스_조립.py`)로
    메웠다. 회차마다 같은 일을 손으로 다시 짜면 **컷 기준이 조용히 달라진다.** 회차 종속 값
    (대상 코드·키워드·지분 관계·접점 판정)은 전부 인자로 받고, 규칙은 여기 한 벌만 둔다.

읽는 것 (전부 앞 단계 캐시 — 네트워크 0회 · 회차 폴더에 없으면 공용 캐시 `~/.dcf캐시/C1/`(`DCF_공용캐시`) — 2026-10-18 저자 허락으로 전 상장사를 한 번 받아 둔다)
    {폴더}/_dartcache/상장명부_KIND.csv   상장명부.py          회사명·시장·업종·주요제품·상장일
    {폴더}/산업분류_전수.csv               상장명부.py --확정    종목코드 → 산업분류코드(기업개황)
    {폴더}/_raw/peers/싼층_{연도}.csv      dart_peer_screen.py  매출·영업이익률·자산·통화
        (없으면 {폴더}/상장사_주요계정_{연도}.csv 를 본다)

**업종코드 자리수 완화 규칙 (펄28 실측).** 국내 게임사 다수가 DART 에 `5821`(4자리)·`582`
(3자리)로만 등록돼 있어 대상의 세세분류 58211 버킷에는 **대상 1곳뿐**이었다.
    ① 대상 코드 자리수(보통 5)에서 시작한다. 이 자리수의 **정밀 일치**(등록 코드가 이 자리수
       이상이고 앞 L자리가 같다)만 센다
    ② 정밀 일치(대상 제외)가 `--최소`(기본 3 — 스킬 「셋 미만이면 넓힌다」) 미만이면
       한 자리 줄인다: 5 → 4 → 3 (`--최소자리`, 기본 3). **넓힌 단마다 `완화` 에 적는다**
    ③ 멈춘 자리수보다 **짧게 등록된 회사**(예: 4자리 단계에서 `582`)는 세분 판별이 안 되는
       「모호」다. `--모호키워드` 가 주요제품에 걸릴 때만 경로 ① 로 넣고 `분류=582(세분 미등록)`
       을 단다. 키워드가 없으면 넣지 않고 `모호_보류` 목록으로만 낸다 — 조용히 버리지 않는다
    ※ 자리수를 세는 정밀 일치 수에는 모호 편입분을 넣지 않는다 — 넣으면 키워드가 넓힘을 막는다

**컷은 싼 층 재료만으로 한다(스킬 C1).** 시가총액은 여기 없다 — CP1(`peer_규모대_국내.py`)의 일이다.
    목적·지분  이름에 「홀딩스」 또는 업종에 「지주」 → 지주회사 제외. `--지분` 의 `제외: true` → 하드 제외
               대상 원문의 최대주주 표 · 계열회사 현황(상세) 표에서 읽은 상장 모회사 · 계열회사는 설정 「원문지분관계」 대로 제외하거나 표시
               (2026-12-03 넥센 6차 11번 · `--지분` 이 먼저 · `--원문지분 끔` 으로 끈다)
    사업 단계  코넥스 제외 · 상장일이 (기준일 − `--상장경과년`) 뒤면 제외
    확인 불가  싼 층 행 없음 / 매출 칸 빈칸 → 「확인 불가」 — **매출 없음과 가른다**(스코넥 실측)
    사업 단계  매출 ≤ 0 → 「매출 없음」
    규모대     |ln(매출 ÷ 대상 매출)| > ln(`--규모배수`) → 규모 제외 — **단 사업 접점 「유」(원문 확인)는 자르지 않고 `규모차이` 를 적는다**
               (2026-10-25 · 위험 동종은 사업이 같은가가 첫째 · 규모는 순서 · 표시 · 얇은 거래는 C2 유동성 잣대가 막는다).
               경로 ② 사업 낱말로 잡혔는데 규모로 떨어진 후보는 `접점확인대상` 으로 따로 낸다(조용히 버리지 않는다). 옛 동작 `--규모컷전원`
               `--접점` 은 슬롯마다 줄 수 있다 — {"코드": {"슬롯이름": "유", "*": "무"}}(다부문 대상: 기판 회사는 기판 슬롯에서만 유)
    통화       표시통화가 원화가 아니면 `--환율 USD=1400` 이 있을 때만 환산해 잰다.
               없으면 **규모 판정 보류로 통과시키되 순위 맨 끝**에 두고 표시한다(고스트스튜디오 실측)

**경로 ② 는 낱말 단위로 맞춘다(2026-10-17, S7-13).** 종전 부분일치는 「마트」 가 「스마트」 에 걸려 IT 서비스 회사가 유통 대상의
핵심 표본에 들었다(실측 — βU 1.41 이 핵심 여섯 중 하나). KIND 주요제품을 쉼표 · 가운뎃점 · 괄호 · 빈칸으로 쪼갠 낱말이 키워드와
같거나 **키워드로 시작할 때만** 맞는다(「편의점업」 은 「편의점」 에 맞고 「스마트폰」 은 「마트」 에 안 맞는다). 옛 동작은
`--경로2일치 부분`. 경로 ② 로만 들어온 후보의 산업분류 대분류(앞 두 자리)가 대상과 다르면 `업종대분류다름` 을 달고 사업 접점을
「미확인」 으로 둔다(원문 확인 전).

**확정 신뢰도의 ★ 둘(S7-13 · S7-02)** — 핵심 중 사업 접점 미확인 비율이 50% 이상이면 「★ 접점 미확인 과반」(한 번이 아니라 비율로 센다).
**해외 동종 경로 ⑤** — 국내 컷 통과가 핵심 목표의 절반 미만이거나 `--수출비중` 이 0.5 이상이거나(S7R1-N3 — S9 이월) 완화를 두 단 이상 했거나
핵심의 사업 접점 미확인이 과반이면 「해외 경로 ⑤ 열림」 을
흔들린 자리에 적고, 대상의 다모다란 매핑 줄(`산업베타.py`)과 그 줄의 미국 상장 회사 후보 수를 `해외경로` 에 싣는다 — 후보의 규모대 ·
사업 접점은 미국 사슬의 C1 단계(`sec_peer_사슬.py --단계 싼층/후보표`)로 같은 규칙으로 건다.

**슬롯 안 순서 — 전부 값과 무관**: ① 사업 접점 유>미확인>무 → ② 매출 로그거리 → ③ 상장일 이른 순
→ ④ 자산 큰 순. 잔차상관·시가총액은 쓰지 않는다.

**못 채우면(컷 통과 < 핵심+예비)** 스킬 순서대로 한 단씩 넓히고 적는다:
규모대 한 단(배수 ×2) → 분류 한 자리 → 그래도 모자라면 **줄인다**(다른 슬롯에서 당겨오지 않는다).

**부문 비례 슬롯**(2026-10-16, S1 리뷰) — `--슬롯 "이름:비중:경로②키워드"` 를 여럿 주면 슬롯마다 경로 ② 키워드를 바꿔 같은 컷 ·
순서로 따로 고르고, 핵심 · 예비 수를 비중대로 나눈다(남는 한 자리는 비중이 큰 슬롯). 한 회사는 먼저 고른 슬롯에만 들어간다.
안 주면 종전처럼 단일 슬롯(`--슬롯이름` · `--경로2키워드`).
**산출 꼴은 `가정_스키마.md` 「갈래 산출물」의 `_raw/peers/핵심표본.json` 이 정본이다** — 회사마다 종목코드 · 고유번호 · 시장 · 슬롯 ·
목적(위험동종 · 운영동종 — `--목적`) · 경로 · 사업접점. 고유번호는 싼 층 · 명부에서 오고, 비면 corpCode 로 푼다(뒤 도구가 DART 를 부른다).

**사업 모형 일치**(2026-10-25 FX5-P — `모형반영`) — 대상 생산 모형(A3 유형: 위탁 생산 → 위탁 · 설비 집약 · 조립 · 합작 → 설비)과 후보 생산 모형
(`주요제품확인.py` 의 `_raw/peers/생산모형.json` · 사람 값 `--생산모형`)이 다르면 핵심에서 예비(대조)로 내린다. 고정 핵심은 두고 ★ · 모르면
「미확인」 표시만 · `--대상모형 끔` 이면 대조하지 않는다. 회사마다 `생산모형` · `생산모형근거` 칸, 산출 `사업모형일치`.

사용
    python 스크립트/peer_후보조립_국내.py --대상 263750 --연도 2025 --기준일 2026-06-30 \\
        --경로2키워드 게임 --모호키워드 게임,머그 --지분 지분관계.json --출력 _raw/peers/핵심표본_초안.json
    python 스크립트/peer_후보조립_국내.py --대상 035420 --연도 2025 --기준일 2026-06-30 \\
        --슬롯 "검색광고:0.4:검색,광고" --슬롯 "커머스:0.3:커머스,쇼핑" --슬롯 "콘텐츠:0.3:웹툰,콘텐츠"
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import statistics
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")


def _표(p, 키="종목코드"):
    if not os.path.exists(p):
        return None
    out = {}
    for r in csv.DictReader(io.open(p, encoding="utf-8-sig")):
        k = (r.get(키) or r.get("stock_code") or "").strip()
        if k:
            out[k.zfill(6)] = r
    return out


def _f(v):
    try:
        s = str(v).replace(",", "").strip()
        return float(s) if s not in ("", "None", "nan") else None
    except (TypeError, ValueError):
        return None


def _json인자(v):
    if not v:
        return {}
    if os.path.exists(v):
        return json.load(io.open(v, encoding="utf-8"))
    return json.loads(v)


def 지주업종설정():
    """`유사기업_사업확인설정.json` 「지주업종」(판단값): 후보의 등록 업종 · 산업분류가 지주 · 금융이면 목적·지분으로 뺀다.
    (2026-12-03 넥센타이어 5차 4번: 효성(지주)이 KIND 업종 「기타 금융업」 이라 이름 · 「지주」 낱말 규칙에 걸리지 않고 경로 ② 로 들어왔다)."""
    기 = {"업종낱말": ["지주"], "분류접두": []}
    q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "유사기업_사업확인설정.json")
    try:
        v = (json.load(io.open(q, encoding="utf-8")).get("지주업종") or {}).get("값") or {}
        return {"업종낱말": list(v.get("업종낱말") or 기["업종낱말"]), "분류접두": list(v.get("분류접두") or [])}
    except (OSError, ValueError, AttributeError):
        return 기


def 지주업종인가(업종, 분류, 설=None):
    """반환: 걸린 까닭 글 또는 None. 업종 글에 낱말이 들었거나 산업분류 코드가 접두로 시작하면."""
    설 = 설 or 지주업종설정()
    for w in 설["업종낱말"]:
        if w and w in (업종 or ""):
            return "등록 업종 「%s」" % 업종
    for x in 설["분류접두"]:
        if x and (분류 or "").startswith(x):
            return "산업분류 %s" % 분류
    return None


def 분류코드(행):
    return ((행 or {}).get("산업분류코드") or (행 or {}).get("induty_code") or "").strip()


_낱말가름 = None


def 낱말들(글):
    """KIND 주요제품 → 낱말 목록(쉼표 · 가운뎃점 · 빗금 · 괄호 · 빈칸으로 쪼갬)."""
    import re
    global _낱말가름
    if _낱말가름 is None:
        _낱말가름 = re.compile(r"[,，·/()（）\[\]{}<>「」『』;；:：・．\s]+")
    return [x for x in _낱말가름.split(글 or "") if x]


def 키워드맞나(글, 키워드들, 방식="낱말"):
    """경로 ② 일치 — 낱말(기본): 낱말이 키워드와 같거나 키워드로 시작 / 부분: 옛 부분일치."""
    if 방식 == "부분":
        return any(k in (글 or "") for k in 키워드들)
    낱 = 낱말들(글)
    # 2026-10-24 W17 — 세 글자 이상 키워드는 합성어 낱말 안에서도 잡는다(「전자제어시스템」 의 「제어시스템」 · 「열영상감시장비」 의 「감시장비」 —
    # LIG디펜스 조사: 괄호 안 합성어 낱말이 앞머리로만 맞춰 방산전자 동종이 빠졌다). 두 글자 이하는 종전처럼 같거나 앞머리만(「마트」 ⊄ 「스마트」)
    return any(w == k or w.startswith(k) or (len(k) >= 3 and k in w) for k in 키워드들 for w in 낱)


# 2026-10-24 W17 — 업종을 가리지 않는 일반 낱말. 경로 ② 가 이 낱말로만 걸렸고 업종 대분류가 대상과 다르면 후보로 넣지 않는다
# (알테오젠 조사 — 「플랫폼 · 라이선스」 가 소프트웨어 · 콘텐츠 21곳을 끌어와 업종제안까지 오탐)
일반낱말 = {"플랫폼", "솔루션", "서비스", "라이선스", "라이센스", "시스템", "기술", "제품", "부품", "소재", "장비", "콘텐츠", "컨텐츠",
         "소프트웨어", "사업", "제조", "판매", "개발", "유통", "모듈", "도매"}


def 모호낱말(k):
    """업종을 가리지 않거나 뜻이 갈리는 낱말 — 일반 낱말 · 영문 약어(다섯 자 이하 · 「GIS」 는 가스절연개폐장치이자 지리정보시스템).
    경로 ② 가 이 낱말로만 걸렸고 업종 대분류가 대상과 다르면 후보로 넣지 않는다(2026-10-24 W17 · LS ELECTRIC 조사)."""
    import re
    return k in 일반낱말 or bool(re.match(r"^[A-Za-z0-9&+.-]{1,5}$", k or ""))


def 맞은키워드(글, 키워드들, 방식="낱말"):
    """그 글에 걸린 경로 ② 키워드들."""
    return [k for k in 키워드들 if 키워드맞나(글, [k], 방식)]


def 관련도설정():
    """`유사기업_사업확인설정.json` 「관련도」(판단값) 돌려주는 것: {"경로①": 수, "쓴다": 참거짓}."""
    기 = {"경로①": 1.0, "쓴다": True}
    q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "유사기업_사업확인설정.json")
    try:
        v = (json.load(io.open(q, encoding="utf-8")).get("관련도") or {}).get("값") or {}
        return dict(기, **{k: v[k] for k in 기 if k in v})
    except (OSError, ValueError, AttributeError):
        return 기


def 관련도매기기(행들, 슬롯들, 방식="낱말", 설=None):
    """후보 행(사업한줄 또는 주요제품 · 경로)마다 사업 관련도(2026-12-03 대한유화 7차 14번). 슬롯들 = [(이름, 비중, [낱말…])].
    관련도 = max(슬롯 비중 × (맞은 사업 낱말마다 1 ÷ 그 낱말에 걸린 행 수 + 경로 ① 이면 설정 「경로①」)). 모호 낱말은 세지 않는다.
    돌려주는 것: {종목코드: {"점": 수, "낱말": [...], "슬롯": 이름}}. 행 차례를 바꾸지 않는다(부르는 쪽이 고른다)."""
    설 = 설 or 관련도설정()
    def 글(r):
        return "%s" % (r.get("사업한줄") or r.get("주요제품") or "")
    낱말수 = {}
    for r in 행들:
        for _n, _w, kw in 슬롯들:
            for k in 맞은키워드(글(r), kw, 방식):
                낱말수[k] = 낱말수.get(k, 0) + 1
    낸 = {}
    for r in 행들:
        c = r.get("종목코드")
        if not c:
            continue
        분 = 설["경로①"] if "①" in "%s" % (r.get("경로") or "") else 0.0
        제슬롯 = 슬롯맨이름(r.get("슬롯") or "")
        best = {"점": 0.0, "낱말": [], "슬롯": None}
        for 이름, w, kw in 슬롯들:
            맞 = [k for k in 맞은키워드(글(r), kw, 방식) if not 모호낱말(k)]
            제것 = bool(맞) or len(슬롯들) == 1 or (제슬롯 and 제슬롯 == 슬롯맨이름(이름 or ""))     # 업종 분류 일치는 그 행의 슬롯 몫
            점 = (w or 0) * (sum(1.0 / 낱말수[k] for k in 맞) + (분 if 제것 else 0.0))
            if 점 > best["점"]:
                best = {"점": round(점, 4), "낱말": 맞, "슬롯": 이름}
        낸[c] = best
    return 낸


_예전상장캐시 = {}


def 예전상장(고유번호, 상장일):
    """2026-10-24 W16 — KIND 상장일이 이전상장일(코스닥 → 유가증권)인 회사를 「상장 N년 미경과」 로 자르던 결함(유니버스 조사 물결 실측).
    공용 기저율 패널(상장사 주요계정 해마다 — 그해 상장사)에 상장일 해보다 앞선 해의 행이 있으면 그전부터 상장돼 있던 회사다 → True."""
    if not 고유번호 or not 상장일:
        return False
    try:
        y = int(("%s" % 상장일)[:4])
    except ValueError:
        return False
    if not _예전상장캐시:
        import csv as _csv, glob as _glob, re as _re
        뿌 = os.path.join(os.environ.get("DCF_공용캐시") or os.environ.get("DCF_SHARED_CACHE") or os.path.expanduser("~/.dcf캐시"), "기저율")
        for p in _glob.glob(os.path.join(뿌, "*주요계정_*.csv")):
            m = _re.search(r"주요계정_(\d{4})\.csv$", os.path.basename(p))
            if not m:
                continue
            해 = int(m.group(1))
            try:
                for r in _csv.DictReader(io.open(p, encoding="utf-8-sig")):
                    g = ("%s" % (r.get("고유번호") or "")).zfill(8)
                    if g.strip("0"):
                        _예전상장캐시[g] = min(해, _예전상장캐시.get(g, 9999))
            except (OSError, UnicodeDecodeError):
                continue
        _예전상장캐시.setdefault("_읽음", 0)
    첫 = _예전상장캐시.get(("%s" % 고유번호).zfill(8))
    return bool(첫 and 첫 < y)


def 대상상장종속(폴더):
    """대상의 상장 종속회사 {종목코드: 이름} — 회차 원천 `_raw/dart_수시공시목록.json`(수시공시.py 가 연결 대상 종속회사 표를 상장 명부에
    대 본 「상장종속」) 에서. 없으면 빈 dict(2026-10-25 FX4-P — C2 다시 셈 4-4: 대상의 상장 종속회사가 같은 업종 미확인으로 예비에 올랐다)."""
    q = os.path.join(폴더, "_raw", "dart_수시공시목록.json")
    if not os.path.exists(q):
        return {}
    try:
        d = json.load(io.open(q, encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    낸 = {}
    for 회 in (d.get("회사") or []) if isinstance(d, dict) else []:
        if 회.get("주체") != "상장종속":
            continue
        c = ("%s" % (회.get("종목코드") or "")).strip()
        if not c:
            c = next((("%s" % (x.get("stock_code") or "")).strip() for x in 회.get("목록") or [] if x.get("stock_code")), "")
        if c.isdigit():
            낸[c.zfill(6)] = 회.get("이름") or ""
    return 낸


def 원문지분설정():
    """`유사기업_사업확인설정.json` 「원문지분관계」(판단값): 원문에서 읽은 모회사 · 계열회사를 뺄지(「제외」) 적기만 할지(「표시」)."""
    기 = {"모회사": "제외", "계열회사": "제외"}
    q = os.path.join(os.path.dirname(os.path.abspath(__file__)), "유사기업_사업확인설정.json")
    try:
        v = (json.load(io.open(q, encoding="utf-8")).get("원문지분관계") or {}).get("값") or {}
        return {k: (v.get(k) if v.get(k) in ("제외", "표시") else 기[k]) for k in 기}
    except (OSError, ValueError, AttributeError):
        return 기


def _이름정규(s):
    import re as _re
    s = _re.sub(r"\(주\)|㈜|주식회사|\(유\)|유한회사|\s|\.|,", "", "%s" % (s or ""))
    return s.upper()


def _대상원문XML들(폴더, 대상고유):
    """회차의 공시 원문 XML(`_raw/**`, `_dartcache/**` 의 14자리 접수번호 이름) 가운데 제출인 고유번호(AREGCIK)가 대상인 것. 최근 접수 먼저.
    남의 회사 원문(수시공시가 받은 종속회사 보고서, C1 이 받은 후보 원문)은 고르지 않는다. 고유번호를 모르면 거르지 않는다."""
    import glob as _glob, re as _re
    본, 낸 = set(), []
    for 뿌 in ("_raw", "_dartcache"):
        for p in _glob.glob(os.path.join(폴더, 뿌, "**", "*.xml"), recursive=True):
            이름 = os.path.basename(p)
            if not _re.fullmatch(r"\d{14}\.xml", 이름) or 이름 in 본:
                continue
            if 대상고유:
                try:
                    with open(p, "rb") as f:
                        m = _re.search(rb'AREGCIK="(\d{8})"', f.read(4000))
                except OSError:
                    continue
                if not m or m.group(1).decode() != 대상고유:
                    continue
            본.add(이름)
            낸.append(p)
    return sorted(낸, key=os.path.basename, reverse=True)


def 원문지분관계(폴더, 대상종목, kind, 대상고유=None):
    """대상 사업 · 반기보고서 원문의 표에서 상장 모회사 · 계열회사를 읽는다(2026-12-03 넥센타이어 6차 11번: 모회사 넥센을 못 걸러 C1 이 `--지분` 을 손으로 썼다).
      모회사    「VII. 주주에 관한 사항」 최대주주 표에서 관계 칸이 「최대주주」 인 줄의 이름이 KIND 상장명부의 회사명과 같으면
      계열회사  「계열회사 현황(상세)」 표(XII. 상세표)에서 상장여부가 「상장」 인 기업명이 KIND 회사명과 같으면(대상 · 모회사 제외)
    이름 대조는 (주) · ㈜ · 주식회사 · 빈칸을 뗀 글이 같을 때만 한다. 표는 `공시표.py`(XML 격자)로 읽는다. 네트워크 0회.
    반환 ({종목코드: {"관계", "제외", "근거"}}, 출처 글 또는 까닭)."""
    import re as _re
    try:
        import 공시표                                              # noqa: PLC0415
    except ImportError:
        return {}, "공시표.py 를 불러오지 못함"
    xml들 = _대상원문XML들(폴더, 대상고유)
    if not xml들:
        return {}, "대상 공시 원문 XML 이 회차에 없음(dart_fetch 로 사업보고서 원문을 먼저 받으면 모회사 · 계열회사를 읽는다)"
    설 = 원문지분설정()
    이름표 = {}
    for code, r in (kind or {}).items():
        n = _이름정규(r.get("회사명"))
        if n:
            이름표.setdefault(n, code)
    T = 대상종목.zfill(6)
    낸, 읽은 = {}, []
    모, 계 = None, None
    for p in xml들:
        try:
            문 = 공시표.읽기(p)
        except Exception:                                        # noqa: BLE001
            continue
        if not 문 or not 문.get("표"):
            continue
        접수 = os.path.basename(p)[:14]
        보고서 = 문.get("문서이름") or ""
        if 모 is None:
            for 표 in 공시표.찾기(문, r"최대주주"):
                if not any(_re.match(r"\s*VII\.", x or "") for x in 표["제목경로"]):
                    continue
                j이름, j관계 = 공시표.열찾기(표, r"^성명"), 공시표.열찾기(표, r"^관계")
                if j이름 is None or j관계 is None:
                    continue
                for i in range(표["머리줄수"], 표["줄수"]):
                    r = 표["격자"][i]
                    if j관계 < len(r) and 공시표.표준(r[j관계]) == "최대주주":
                        모 = {"이름": r[j이름], "코드": 이름표.get(_이름정규(r[j이름])), "접수": 접수, "보고서": 보고서}
                        break
                if 모 is not None:
                    break
        if 계 is None:
            for 표 in 공시표.찾기(문, r"계열회사\s*현황"):
                j상장, j이름 = 공시표.열찾기(표, r"상장여부"), 공시표.열찾기(표, r"기업명|회사명")
                if j상장 is None or j이름 is None:
                    continue
                계 = {"상장": [표["격자"][i][j이름] for i in range(표["머리줄수"], 표["줄수"])
                             if j상장 < len(표["격자"][i]) and 공시표.표준(표["격자"][i][j상장]) == "상장"],
                     "접수": 접수, "보고서": 보고서}
                break
        if 모 is not None and 계 is not None:
            break
    if 모 and 모.get("코드") and 모["코드"] != T:
        낸[모["코드"]] = {"관계": "모회사(대상 최대주주 %s, %s 접수 %s 최대주주 표)" % (모["이름"], 모["보고서"], 모["접수"]),
                       "제외": 설["모회사"] == "제외", "근거": "원문"}
        읽은.append("최대주주 %s(%s)" % (모["이름"], 모["코드"]))
    elif 모:
        읽은.append("최대주주 %s(상장명부에 없음: 개인이거나 비상장)" % 모["이름"])
    if 계:
        for 이름 in 계["상장"]:
            c = 이름표.get(_이름정규(이름))
            if not c or c == T or c in 낸:
                continue
            낸[c] = {"관계": "계열회사(같은 기업집단 상장사 %s, %s 접수 %s 계열회사 현황)" % (이름, 계["보고서"], 계["접수"]),
                    "제외": 설["계열회사"] == "제외", "근거": "원문"}
        읽은.append("상장 계열 %d곳" % len(계["상장"]))
    if not 모 and not 계:
        return {}, "대상 원문 %d편에서 최대주주 · 계열회사 표를 못 찾음" % len(xml들)
    return 낸, " · ".join(읽은)


def 패널첫해(고유번호):
    """공용 기저율 패널(상장사 주요계정 해마다)에 그 회사가 처음 나온 해 — 상장명부에 없는 회사의 상장 경과 근사(없으면 None)."""
    if not 고유번호:
        return None
    예전상장(고유번호, "9999")                                   # 캐시를 채운다(첫 해 표)
    return _예전상장캐시.get(("%s" % 고유번호).zfill(8))


def 집슬롯(code, kind, 슬롯목록):
    """슬롯 없이 「유」 를 준 회사의 집 슬롯 — KIND 주요제품 낱말이 가장 많이 맞는 슬롯, 없으면 None(2026-10-25 FX4-P — C2 다시 셈 2조:
    슬롯 없는 「유」 가 먼저 도는 빈 슬롯으로 옮겨 사람 판단을 뒤집었다)."""
    글 = ((kind or {}).get(code) or {}).get("주요제품", "") or ""
    점 = [(len(맞은키워드(글, [x for x in (kw or "").split(",") if x])), w, n) for n, w, kw in 슬롯목록]
    if not 점:
        return None
    m, w, n = max(점)
    return n if m else None


def 분류일치(코드, 대상코드, 자리):
    """(정밀, 모호) — 정밀: 등록 코드가 자리 이상이고 앞 자리가 같다.
    모호: 등록 코드가 자리보다 짧고 대상 코드의 접두다(세분 판별 불가)."""
    if not 코드 or not 대상코드:
        return False, False
    if len(코드) >= 자리:
        return 코드[:자리] == 대상코드[:자리], False
    return False, 대상코드.startswith(코드)


def 자리수완화(census, 대상종목, 대상코드, 최소=3, 최소자리=3):
    """정밀 일치(대상 제외)가 최소 미만이면 한 자리씩 줄인다. (자리, 완화기록) 을 낸다."""
    기록 = []
    자리 = len(대상코드)
    while True:
        n = sum(1 for c, r in census.items()
                if c != 대상종목 and 분류일치(분류코드(r), 대상코드, 자리)[0])
        기록.append({"자리": 자리, "접두": 대상코드[:자리], "정밀일치_대상제외": n})
        if n >= 최소 or 자리 <= 최소자리:
            break
        자리 -= 1
    return 자리, 기록


def 슬롯맨이름(이름):
    """「현재사업-차량」 · 「미래사업-로봇」 → 「차량」 · 「로봇」(맨 이름). 붙지 않았으면 그대로."""
    s = (이름 or "").strip()
    for 머리 in ("현재사업-", "미래사업-"):
        if s.startswith(머리):
            return s[len(머리):]
    return s


def 슬롯표기(이름):
    """슬롯 이름 → 산출 표기 「현재사업-이름」. 이미 「현재사업-」 · 「미래사업-」 으로 시작하면 그대로(2026-10-25 FX3-a — `--슬롯 "현재사업-차량:…"` 을
    주면 「현재사업-현재사업-차량」 으로 두 번 붙었다 · C1 다시 돌리기 1조)."""
    s = (이름 or "").strip()
    return s if s.startswith(("현재사업-", "미래사업-")) else "현재사업-%s" % s


def 접점값(v, 슬롯이름=""):
    """`--접점` 값 하나 → 이 슬롯의 「유 · 미확인 · 무」. 글이면 그대로(모든 슬롯), dict 면 슬롯 이름 → 「*」 → 미확인 순(2026-10-25 C1 규모).
    슬롯 이름은 맨 이름 · 「현재사업-」 붙은 이름 어느 쪽으로 적어도 맞춘다(FX3-a)."""
    if isinstance(v, dict):
        if 슬롯이름:
            for k in dict.fromkeys((슬롯이름, 슬롯맨이름(슬롯이름), 슬롯표기(슬롯이름))):
                if v.get(k):
                    return v[k]
        else:
            if v.get(""):
                return v[""]
        return v.get("*") or "미확인"
    return v or "미확인"


def 확인모드인가(접점원, a=None):
    """`--접점` 에 원문으로 확인한 「유」 가 하나라도 있으면 확인 모드(2026-10-25 FX3-a — C1 다시 돌리기 4조 · 2조 · 3조-6).
    확인 모드에서는 핵심 · 예비를 접점 「유」 로만 채우고, 컷을 지난 「미확인」 은 `접점확인대상` 으로 낸다(넓히지 않는다) — 종전에는 슬롯 몫을
    채우려 분류 자리를 넓혀 다른 업종 미확인 후보를 넣었고, 「무」 를 줄 때마다 다음 미확인이 들어와 끝나지 않았다. 옛 동작은 `--미확인채움`."""
    if a is not None and getattr(a, "미확인채움", False):
        return False
    for v in (접점원 or {}).values():
        if v == "유" or (isinstance(v, dict) and "유" in v.values()):
            return True
    return False


def _규모(매출, 통화, 대상매출, 환율):
    """(로그거리, 비고). 원화가 아니고 환율이 없으면 (None, 보류 사유)."""
    if 통화 and 통화.upper() != "KRW":
        r = 환율.get(통화.upper())
        if not r:
            return None, "표시통화 %s — 환율 미지정이라 규모 판정 보류(순위 끝)" % 통화
        return abs(math.log(매출 * r / 대상매출)), "표시통화 %s × %.4g 로 환산해 잼" % (통화, r)
    return abs(math.log(매출 / 대상매출)), ""


def 공용캐시():
    """C1 전 상장사 캐시의 공용 자리(저자 허락 2026-10-18 — 한 번 받아 공용 캐시에) — `DCF_공용캐시`(또는 `DCF_SHARED_CACHE`) 아래 `C1/`, 기본 `~/.dcf캐시/C1/`."""
    d = os.environ.get("DCF_공용캐시") or os.environ.get("DCF_SHARED_CACHE") or os.path.join(os.path.expanduser("~"), ".dcf캐시")
    return os.path.join(d, "C1")


def _캐시경로(폴더, *조각):
    """회차 폴더에 없으면 공용 캐시(`공용캐시()`)에서 찾는다 → (경로, 어디). 둘 다 없으면 회차 경로."""
    p = os.path.join(폴더, *조각)
    if os.path.exists(p):
        return p, "회차"
    q = os.path.join(공용캐시(), 조각[-1])
    if os.path.exists(q):
        return q, "공용"
    return p, "없음"


def 먼저돌릴것(폴더, a, 빠짐, kind=None):
    """빠진 캐시마다 먼저 돌릴 명령(차례대로). 대상의 KIND 업종명 · 기업개황 산업분류코드를 알면 인자를 채워 준다."""
    T = ("%s" % (a.대상 or "")).zfill(6)
    업종 = ((((kind or {}).get(T) or {}).get("업종") or "").split(",")[0].strip()      # 상장명부 --버킷 은 쉼표로 가른다 — 첫 조각만
            or "<대상 KIND 업종명 낱말>")
    코드 = a.업종코드 or ""
    if not 코드:
        try:
            d = json.load(io.open(os.path.join(폴더, "_raw", "dart_기업개황.json"), encoding="utf-8"))
            코드 = (d.get("induty_code") or "").strip() if isinstance(d, dict) else ""
        except (OSError, ValueError):
            코드 = ""
    접두 = (코드[:3] if len(코드) >= 3 else "") or "<대상 산업분류코드 앞 3자리>"
    낸 = []
    if "상장명부_KIND.csv" in 빠짐 or "산업분류_전수.csv" in 빠짐:
        # 상장명부 --확정 이 KIND 명부를 받고, 버킷 회사의 세세분류를 기업개황으로 확정해 산업분류_전수.csv 에 쌓는다(대상 포함)
        낸.append('python 스크립트/상장명부.py --버킷 "%s" --세세분류 %s --확정    # KIND 명부 + 산업분류_전수.csv(대상 · 버킷 회사)' % (업종, 접두))
    if any(n.startswith("싼 층") for n in 빠짐):
        낸.append("python 스크립트/dart_peer_screen.py --year %s    # 상장사_주요계정_%s.csv(싼 층)" % (a.연도, a.연도))
    낸.append("그 뒤 이 명령을 다시 돌린다")
    return 낸


def 조립(폴더, a):
    kp, k어디 = _캐시경로(폴더, "_dartcache", "상장명부_KIND.csv")
    cp, c어디 = _캐시경로(폴더, "산업분류_전수.csv")
    kind = _표(kp)
    census = _표(cp)
    싼p = os.path.join(폴더, "_raw", "peers", "싼층_%s.csv" % a.연도)
    if not os.path.exists(싼p):
        싼p, _s어디 = _캐시경로(폴더, "상장사_주요계정_%s.csv" % a.연도)
    cheap = _표(싼p)
    if "공용" in (k어디, c어디, _s어디 if not os.path.exists(os.path.join(폴더, "_raw", "peers", "싼층_%s.csv" % a.연도)) else "회차"):
        print("공용 캐시(%s)에서 읽음 — %s" % (공용캐시(), " · ".join(n for n, w in (("상장명부_KIND.csv", k어디), ("산업분류_전수.csv", c어디)) if w == "공용")))
    빠짐 = [n for n, v in (("상장명부_KIND.csv", kind), ("산업분류_전수.csv", census),
                         ("싼 층 %s" % os.path.basename(싼p), cheap)) if v is None]
    if 빠짐:
        # 2026-12-03 아세아시멘트 2차 5번 · 1차 12번 — 무엇을 어떤 차례로 먼저 돌릴지 명령으로 적는다(종전: 「상장명부.py 를 먼저」 한 줄)
        raise SystemExit("캐시가 없습니다: %s\n먼저 돌릴 것(차례대로):\n%s"
                         % (", ".join(빠짐), "\n".join("  " + x for x in 먼저돌릴것(폴더, a, 빠짐, kind))))
    T = a.대상.zfill(6)
    if T not in cheap:
        raise SystemExit("대상 %s 가 싼 층에 없습니다 — 대상 매출이 없으면 규모대를 못 겁니다" % T)
    대상매출 = _f(cheap[T].get("매출액"))
    if not 대상매출 or 대상매출 <= 0:
        raise SystemExit("대상 매출이 비었거나 0 이하입니다 — 규모대 기준이 없습니다")
    대상코드 = a.업종코드 or 분류코드(census.get(T))
    if not 대상코드:
        raise SystemExit("대상의 산업분류코드를 census 에서 못 찾았습니다 — --업종코드 로 주십시오")
    # 2026-10-24 W16 — 대상의 등록 업종이 지주 · 금융(KSIC 64…)이면 경로 ① 이 다른 업종의 지주만 모은다(유니버스 조사 물결 실측).
    # 사람이 --업종코드 로 연결 매출 최대 부문의 업종을 주지 않았으면 경로 ① 을 끄고 경로 ② · ④ 로만 모은다(흔들린 자리에 적는다)
    지주대상 = (not a.업종코드) and 대상코드[:2] == "64"
    if 지주대상:
        print("※ 대상 등록 업종 %s 가 지주 · 금융(64…) — 경로 ① 을 끈다. 연결 매출 최대 부문의 업종코드를 `--업종코드` 로 주면 그 업종으로 건다" % 대상코드)
    대상낱말 = set(낱말들((kind.get(T) or {}).get("주요제품", "")))

    지분 = {k.zfill(6): v for k, v in _json인자(a.지분).items()}
    # 2026-12-03 넥센타이어 6차 11번: 대상 원문(최대주주 · 계열회사 표)에서 모회사 · 계열회사를 읽어 지분 관계에 더한다. `--지분` 이 먼저(사람 값)
    if getattr(a, "원문지분", "") == "끔":
        원지분, 원지분출처 = {}, "끔(--원문지분 끔)"
    else:
        _t고 = ("%s" % ((kind.get(T) or {}).get("고유번호") or "")).strip()
        if not _t고.strip("0"):
            try:
                _t고 = ("%s" % (json.load(io.open(os.path.join(폴더, "_raw", "dart_기업개황.json"), encoding="utf-8")).get("corp_code") or "")).strip()
            except (OSError, ValueError):
                _t고 = ""
        원지분, 원지분출처 = 원문지분관계(폴더, T, kind, _t고.zfill(8) if _t고.strip("0") else None)
    for k, v in 원지분.items():
        지분.setdefault(k, v)
    a._원문지분 = {"출처": 원지분출처, "관계": 원지분}
    print("원문 지분 관계: %s%s" % (원지분출처, (". " + " · ".join("%s %s(%s)" % (k, (kind.get(k) or {}).get("회사명", ""), "제외" if v["제외"] else "표시")
                                                              for k, v in 원지분.items())) if 원지분 else ""))
    # 2026-10-25 C1 규모 — 접점은 슬롯마다 다를 수 있다(다부문 대상: 기판 회사는 「패키지」 슬롯에서 유 · 「수동소자」 슬롯에서 무).
    # 값이 {"슬롯이름": "유|미확인|무", "*": 나머지 슬롯} 이면 이 슬롯 이름으로 고르고, 글이면 모든 슬롯에 같다(옛 꼴)
    접점원 = {k.zfill(6): v for k, v in _json인자(a.접점).items()}
    접점 = {k: 접점값(v, getattr(a, "슬롯이름", "")) for k, v in 접점원.items()}
    확인모드 = 확인모드인가(접점원, a)
    # 2026-10-25 FX4-P — 슬롯을 나눈 조립에서 슬롯 없는 「유」(글 값)는 집 슬롯(KIND 주요제품 낱말이 가장 많이 맞는 슬롯 · 없으면 비중 큰 슬롯)에만 —
    # 다른 슬롯에서는 「다른 슬롯」 으로 거른다(먼저 도는 빈 슬롯이 가져가 사람 판단을 뒤집던 결함 · C2 다시 셈 2조)
    try:
        _슬목 = 슬롯읽기(getattr(a, "슬롯", None) or []) if len(getattr(a, "슬롯", None) or []) > 1 else []
    except SystemExit:
        _슬목 = []
    if _슬목 and getattr(a, "슬롯이름", ""):
        _나 = 슬롯맨이름(a.슬롯이름)
        for k, v in 접점원.items():
            if isinstance(v, str) and v == "유":
                집 = 집슬롯(k, kind, _슬목) or max(_슬목, key=lambda x: x[1])[0]
                if 슬롯맨이름(집) != _나:
                    접점[k] = "다른슬롯:" + 슬롯맨이름(집)
    종속 = 대상상장종속(폴더)
    # 2026-10-25 FX3-a — 원문으로 이 슬롯에 「유」 를 확인한 회사는 경로 ① · ② · ④ 밖이어도 이 슬롯 후보로 모은다(경로 「확인」 — 업종 코드 ·
    # KIND 낱말로 안 걸리는 같은 사업: 대형 IDM · 엔지니어링 업종으로 등록된 플랜트 EPC · 경로 밖 고정 핵심이 슬롯 빈칸으로 남던 결함)
    접점유 = [k for k, v in 접점.items() if v == "유" and k != a.대상.zfill(6)]
    추가업종 = []
    for x in getattr(a, "추가업종", None) or []:
        슬, 같, 접두들 = x.partition("=")
        if 같 and 슬롯맨이름(슬.strip()) != 슬롯맨이름(getattr(a, "슬롯이름", "")):
            continue
        추가업종 += [p.strip() for p in (접두들 if 같 else 슬).split(",") if p.strip()]
    환율 = {}
    for x in (a.환율 or "").split(","):
        if "=" in x:
            k, v = x.split("=", 1)
            환율[k.strip().upper()] = float(v)
    경로2 = [x for x in (a.경로2키워드 or "").split(",") if x]
    모호kw = [x for x in (a.모호키워드 or "").split(",") if x]
    경로4 = [x.strip().zfill(6) for x in (a.경로4 or "").split(",") if x.strip()]
    기준일 = a.기준일
    경과컷 = "%04d%s" % (int(기준일[:4]) - a.상장경과년, 기준일[4:])

    일반만 = []

    def 수집(자리):
        cand, 보류 = {}, []
        del 일반만[:]
        for code, c in census.items():
            if code == T:
                continue
            ind = 분류코드(c)
            정밀, 모호 = 분류일치(ind, 대상코드, 자리) if not 지주대상 else (False, False)
            prod = (kind.get(code) or {}).get("주요제품", "")
            if not 정밀 and 추가업종 and ind and any(ind.startswith(p) for p in 추가업종):
                # 2026-10-25 FX3-a — `--추가업종` 접두(엔지니어링 서비스로 등록된 플랜트 EPC 처럼 대상과 업종 코드가 다른 같은 사업)
                cand.setdefault(code, {"경로": set(), "분류": ind + "(추가업종)"})["경로"].add("①")
                continue
            if 정밀:
                cand.setdefault(code, {"경로": set(), "분류": ind})["경로"].add("①")
            elif 모호:
                if 모호kw and any(k in prod for k in 모호kw):
                    cand.setdefault(code, {"경로": set(), "분류": ind + "(세분 미등록)"})["경로"].add("①")
                else:
                    보류.append({"종목코드": code, "회사명": (kind.get(code) or c).get("회사명", ""),
                               "분류": ind, "주요제품": prod,
                               "사유": "등록 코드가 %d자리라 %d자리 판별 불가 — %s"
                                     % (len(ind), 자리, "모호키워드 불일치" if 모호kw else "모호키워드 없음")})
        for code, k in kind.items():
            if code != T and 경로2:
                맞음 = 맞은키워드(k.get("주요제품", ""), 경로2, getattr(a, "경로2일치", "낱말"))
                if not 맞음:
                    continue
                분 = 분류코드(census.get(code)) or "미확정"
                if all(모호낱말(m) for m in 맞음) and 분[:2].isdigit() and 분[:2] != 대상코드[:2] and code not in cand:
                    일반만.append(code)
                    continue
                cand.setdefault(code, {"경로": set(), "분류": 분})["경로"].add("②")
        for code in 경로4:
            if code != T:
                cand.setdefault(code, {"경로": set(), "분류": 분류코드(census.get(code)) or "미확정"})["경로"].add("④")
        for code in 접점유:
            cand.setdefault(code, {"경로": set(), "분류": 분류코드(census.get(code)) or "미확정"})["경로"].add("확인")
        return cand, 보류

    def 컷(cand, 배수):
        rows = []
        for code, v in cand.items():
            k = kind.get(code) or {}
            ch = cheap.get(code)
            r = {"회사명": k.get("회사명") or (ch or {}).get("회사명", ""), "종목코드": code,
                 "고유번호": (ch or {}).get("고유번호") or k.get("고유번호", ""),
                 "시장": k.get("시장", ""), "경로": "".join(sorted(v["경로"])), "산업분류": v["분류"],
                 "사업한줄": (k.get("주요제품", "") or "").replace("\n", " ")[:60],
                 "업종": k.get("업종", ""), "상장일": k.get("상장일", ""),
                 "사업접점": 접점.get(code, "미확인"), "지분관계": "", "슬롯": "", "탈락사유": "", "컷메모": ""}
            # S7-13 — 경로 ② 로만 들어왔는데 산업분류 대분류(앞 두 자리)가 대상과 다르면 표시(원문 확인 전 접점 미확인)
            if v["경로"] == {"②"} and len(v["분류"] or "") >= 2 and v["분류"][:2].isdigit() and v["분류"][:2] != 대상코드[:2]:
                r["업종대분류다름"] = "%s ≠ 대상 %s" % (v["분류"][:2], 대상코드[:2])
                if code not in 접점:
                    r["사업접점"] = "미확인"
            # 2026-12-03 제일기획 11차 6번. 산업분류가 「미확정」 이거나 숫자가 아니면 위 대분류 견줌이 건너뛰어 다른 업종 후보가 조용히 남았다.
            # 거르지는 않고(분류를 모를 뿐 다른 업종이라는 근거는 없다) 표지를 달아 표본 판정에서 경보한다
            elif v["경로"] == {"②"} and not (v["분류"] or "")[:2].isdigit():
                r["업종미확정"] = ("산업분류 %s · 경로 ② 낱말로만 들어옴(업종 대분류를 견줄 수 없음). 접점 확인이 먼저다. 대분류가 다르게 확정돼도 접점 「유」 면 남는다"
                                % (v["분류"] or "빈칸"))
            # 2026-10-24 W16 — 경로 ① 로만 들어왔고 주요제품 낱말이 대상 주요제품 · 경로 ② 키워드와 하나도 안 겹치면(같은 업종코드 안 다른 공정 · 사업 —
            # 후공정 대상에 전공정 장비 · 발전 설비 대상에 공조 · 승강기) 「낱말무」 표지 — 정렬에서 업종대분류다름과 같이 뒤로(접점 「유」 면 그대로)
            if v["경로"] == {"①"} and 경로2:                # C1 이 사업 낱말(경로 ②)을 선언했을 때만 — 없으면 종전 순서
                후낱말 = set(낱말들(k.get("주요제품", "")))
                # 2026-12-03 오뚜기 11차 Q7. 일반 낱말(제조 · 판매 · 도매 …)만 겹친 것은 사업 낱말이 겹친 것이 아니다. 모호낱말은 빼고 견준다
                겹 = {w for w in 후낱말 & 대상낱말 if not 모호낱말(w)} or any(키워드맞나(k.get("주요제품", ""), [kw], "낱말") for kw in 경로2)
                if not 겹:
                    r["낱말무"] = "주요제품 낱말이 대상 · 경로 ② 키워드와 겹치지 않음"
            j = 지분.get(code)
            if j:
                r["지분관계"] = j.get("관계", "") if isinstance(j, dict) else str(j)
            if code in 종속 and not j:
                r["지분관계"] = "대상의 상장 종속회사(연결 · 수시공시 목록)"
            nm = r["회사명"]
            if ch is None:
                r.update({"탈락사유": "확인 불가 — %s 연결 싼 층 행 없음(조회 실패)" % a.연도,
                          "매출액_억": "확인 불가", "영업이익률": "확인 불가", "자산_억": "확인 불가"})
                rows.append(r)
                continue
            rev = _f(ch.get("매출액"))
            자산 = _f(ch.get("자산총계"))
            r["재무제표구분"] = ch.get("재무제표구분", "")
            r["표시통화"] = ch.get("표시통화", "")
            원화 = (r["표시통화"] or "KRW").upper() == "KRW"
            fx = 1.0 if 원화 else 환율.get((r["표시통화"] or "").upper())

            def 억칸(v):
                # 원화가 아니면 「억」 칸에 외화 금액을 억으로 나눠 싣지 않는다 — 0.8억처럼 틀린 규모로 읽힌다
                if v is None:
                    return "확인 불가"
                if 원화:
                    return round(v / 1e8, 1)
                if fx:
                    return "%s(%s %s × %g 환산)" % (round(v * fx / 1e8, 1), r["표시통화"], "{:,.0f}".format(v), fx)
                return "%s %s(환산 안 함)" % (r["표시통화"], "{:,.0f}".format(v))
            r["매출액_억"] = 억칸(rev)
            r["영업이익률"] = _f(ch.get("영업이익률")) if _f(ch.get("영업이익률")) is not None else "확인 불가"
            r["자산_억"] = 억칸(자산)
            r["_자산"] = (자산 or 0.0) * (1.0 if 원화 else 환율.get(r["표시통화"].upper(), 0.0))
            if isinstance(j, dict) and j.get("제외"):
                r["탈락사유"] = "목적·지분 — %s" % (j.get("관계") or "대상회사와 지분 관계")
            elif code in 종속 and not (isinstance(j, dict) and j.get("제외") is False):
                # 2026-10-25 FX4-P — 대상의 상장 종속회사는 동종이 아니다(대상 연결 안 — C2 다시 셈 4-4). `--지분` 에 「제외: false」 로 사람이 살릴 수 있다
                r["탈락사유"] = "목적·지분 — 대상의 상장 종속회사(연결 · %s)" % (종속[code] or code)
            elif str(r["사업접점"]).startswith("다른슬롯:"):
                r["탈락사유"] = "사업 접점 — 다른 슬롯(「유」 의 집 슬롯 %s)" % str(r["사업접점"]).split(":", 1)[1]
                r["사업접점"] = "유(다른 슬롯)"
            elif r["사업접점"] == "무":
                # 2026-10-25 C1 규모 — 원문으로 「무」 를 확인한 후보는 이 슬롯의 동종이 아니다(접점으로 자르기 — 원문 확인 뒤). 종전에는 정렬 끝에서
                # 못 채운 핵심을 메우고, 슬롯을 나누면 먼저 도는 슬롯에 묶여 제 슬롯(접점 유)에 못 들어갔다(유니버스 조사 — 다부문 대상)
                r["탈락사유"] = "사업 접점 — 무(원문 확인 · 이 슬롯의 사업 아님)"
            elif "홀딩스" in nm or "지주" in r["업종"]:
                r["탈락사유"] = "목적·지분 — 지주회사"
            elif not 지주대상 and 지주업종인가(r["업종"], v["분류"]):
                # 2026-12-03 넥센타이어 5차 4번: 이름 · 「지주」 낱말에 안 걸리는 지주(등록 업종 「기타 금융업」 · KSIC 649)
                r["탈락사유"] = "목적·지분: 지주 · 금융 등록(%s · 설정 「지주업종」). 같은 사업이면 `--고정핵심`" % 지주업종인가(r["업종"], v["분류"])
            elif r["시장"] == "코넥스":
                r["탈락사유"] = "사업 단계 — 코넥스(정규시장 아님)"
            elif r["상장일"] and r["상장일"] > 경과컷 and not 예전상장(r.get("고유번호"), r["상장일"]):
                r["탈락사유"] = "사업 단계 — 상장 %d년 미경과(%s)" % (a.상장경과년, r["상장일"])
            elif not r["상장일"] and code not in kind and (패널첫해(r.get("고유번호")) or 9999) > int(경과컷[:4]):
                # 2026-10-25 FX4-P — 상장명부(KIND 캐시)에 없는 회사(확인 경로 「유」 · 캐시 뒤 상장)는 상장일을 몰라 경과 컷을 건너뛰었다(4-3 —
                # 2025 상장사가 핵심에). 공시 패널 첫 해로 근사하고, 그것도 없으면 확인 불가로 뺀다(상장명부를 갱신하면 다시 선다)
                첫 = 패널첫해(r.get("고유번호"))
                r["탈락사유"] = ("사업 단계 — 상장일 모름(상장명부에 없음) · 공시 패널 첫 해 %d > 컷 %s" % (첫, 경과컷[:4])) if 첫 else \
                    "확인 불가 — 상장일 모름(상장명부에 없음 · 공시 패널에도 없음 — `상장명부.py` 로 명부를 갱신)"
            elif rev is None:
                r["탈락사유"] = "확인 불가 — 싼 층 매출 칸 빈칸"
            elif rev <= 0:
                r["탈락사유"] = "사업 단계 — %s 매출 없음" % a.연도
            else:
                d, memo = _규모(rev, r["표시통화"], 대상매출, 환율)
                r["컷메모"] = memo
                if d is None:
                    r["로그거리"] = None
                else:
                    r["로그거리"] = round(d, 3)
                    r["_d"] = d
                    if d > math.log(배수):
                        # 2026-10-25 C1 규모 — 위험 동종은 「사업이 같은가」 가 첫째다(C1 「위험 동종의 사업 순도」). 규모대는 관련성을 거르는
                        # 보조 잣대라, 원문으로 접점 「유」 를 확인한 후보는 규모대 밖이어도 남기고 규모 차이를 적는다(컷이 아니라 순서 · 표시).
                        # 대상이 국내 1위 대형사이면 같은 사업 국내 상장사가 전부 띠 밑으로 떨어지고, 그 자리를 업종이 다른 회사가 채웠다
                        # (유니버스 조사 — 대형 부품사 대상에 같은 사업 셋이 매출 규모대로 지워지고 패널 회사가 핵심에 들었다).
                        # 얇은 거래로 베타가 쏠리는 것은 유동성 잣대(βU본값 ⑦)가 막는다. 옛 동작(전원 규모 컷)은 `--규모컷전원`
                        배 = (rev * (fx or 1.0)) / 대상매출
                        if r["사업접점"] == "유" and not getattr(a, "규모컷전원", False):
                            r["규모차이"] = {"매출배": round(배, 4), "로그거리": round(d, 3), "규모대": "1/%g~%g배" % (배수, 배수),
                                         "처리": "남김 — 같은 사업(접점 유) · 규모는 순서 · 표시"}
                            r["컷메모"] = ((r["컷메모"] + " · ") if r["컷메모"] else "") + \
                                "규모대 밖(매출 %.3g배) · 같은 사업 — 남김" % 배
                        else:
                            r["탈락사유"] = "규모 — 매출 규모대(1/%g~%g배) 밖" % (배수, 배수)
                            # 경로 ② 사업 낱말로 잡힌 같은 업종 대분류 후보는 원문 대조로 접점 「유」 가 서면 살아난다 — 조용히 버리지 않고
                            # 「접점 확인 대상」 으로 따로 낸다(C1 이 사업보고서로 확인해 `--접점` 으로 다시 돌린다)
                            # 2026-10-25 FX3-a — 업종 대분류가 대상과 달라도(태양광 모듈사가 업종 26 · 28 로 등록 · 대상 20) 일반 낱말이 아닌
                            # 사업 낱말로 잡혔으면 확인 대상(C1 다시 돌리기 1조 — 같은 사업 셋이 조용히 규모 컷으로 버려졌다)
                            맞 = 맞은키워드(k.get("주요제품", ""), 경로2, getattr(a, "경로2일치", "낱말")) if "②" in v["경로"] else []
                            if 맞 and not all(모호낱말(m) for m in 맞):
                                r["접점확인대상"] = "규모대 밖(매출 %.3g배) · 경로 ② 사업 낱말(%s)%s — 원문으로 접점 「유」 면 남긴다" % (
                                    배, ", ".join(맞[:3]), " · 업종 대분류 다름" if r.get("업종대분류다름") else "")
            rows.append(r)
        return rows

    완화 = []
    자리, 자리기록 = 자리수완화(census, T, 대상코드, a.최소, a.최소자리)
    if len(자리기록) > 1:
        완화.append("분류 자리수 %d→%d (정밀 일치 %s) — 대상 코드 %s"
                  % (자리기록[0]["자리"], 자리, " → ".join(str(x["정밀일치_대상제외"]) for x in 자리기록), 대상코드))
    배수 = a.규모배수
    목표 = a.핵심 + a.예비
    while True:
        cand, 보류 = 수집(자리)
        rows = 컷(cand, 배수)
        passed = [r for r in rows if not r["탈락사유"]]
        if 확인모드:
            # 2026-10-25 FX3-a — 확인 모드는 넓히지 않는다(넓히면 다른 업종 미확인 후보만 늘고 핵심 · 예비에는 들지 않는다)
            n유 = sum(1 for r in passed if r["사업접점"] == "유")
            if n유 < 목표:
                완화.append("확인 모드 — 접점 「유」 %d곳 < 핵심+예비 %d · 넓히지 않고 줄인다(컷을 지난 미확인은 접점확인대상)" % (n유, 목표))
            break
        if len(passed) >= 목표:
            break
        if 배수 == a.규모배수:
            완화.append("못 채움(컷 통과 %d < %d) → 규모대 한 단 1/%g~%g배" % (len(passed), 목표, 배수 * 2, 배수 * 2))
            배수 = 배수 * 2
            continue
        if 자리 > a.최소자리:
            완화.append("못 채움(컷 통과 %d < %d) → 분류 자리수 %d→%d" % (len(passed), 목표, 자리, 자리 - 1))
            자리 -= 1
            continue
        완화.append("못 채움(컷 통과 %d < %d) — 더 넓히지 않고 표본을 줄인다" % (len(passed), 목표))
        break

    순 = {"유": 0, "미확인": 1, "무": 2}
    # 2026-10-24 W15 — 경로 ② 낱말 하나로만 들어왔고 업종 대분류가 대상과 다른 후보(사업 접점 「유」 가 아닌)는 맨 뒤로 — 핵심을 다른 후보로 채운 뒤에만
    # 남는 자리에 들어간다(삼성전기 시범: 「콘덴서」 낱말로 자동차 공조 응축기 회사가 핵심에 들어왔다)
    passed.sort(key=lambda r: ((bool(r.get("업종대분류다름")) or bool(r.get("낱말무"))) and r["사업접점"] != "유", 순.get(r["사업접점"], 1), r.get("_d") is None,
                               r.get("_d") if r.get("_d") is not None else 0.0,
                               r["상장일"] or "9999", -r.get("_자산", 0.0)))
    슬표 = 슬롯표기(a.슬롯이름)
    for i, r in enumerate(passed):
        r["순위"] = i + 1
        r["목적"] = getattr(a, "목적", None) or "위험동종,운영동종"
    for r in rows:
        r.pop("_d", None)
        r.pop("_자산", None)
    미확인통과 = []
    if 확인모드:
        # 2026-10-25 FX3-a — 확인 모드: 핵심은 접점 「유」 로만(βU 본값은 핵심이 만든다). 예비는 남은 「유」 다음에 같은 업종 대분류 · 사업 낱말이 있는
        # 「미확인」 만(원문을 못 연 후보는 빼지 않고 「접점 미확인」 으로 남긴다). 업종 대분류가 다르거나 낱말이 없는 미확인은 넣지 않는다.
        # 컷을 지난 「미확인」 은 모두 접점 확인 대상으로(원문 확인 뒤 `--접점`)
        유통 = [r for r in passed if r["사업접점"] == "유"]
        미확인통과 = [r for r in passed if r["사업접점"] != "유"]
        for r in 미확인통과:
            r["접점확인대상"] = r.get("접점확인대상") or "컷 통과 · 접점 미확인 — 확인 모드라 핵심에 넣지 않음(원문으로 확인해 `--접점`)"
        core = 유통[:a.핵심]
        # 2026-10-25 FX4-P — 원문으로 「유」 를 확인한 회사가 슬롯 몫(비중 비례)을 넘으면 예비 몫부터 채우고, 예비도 넘치면 핵심을 늘린다(확인 모드의 뜻 —
        # 「유」 는 비중 비례 몫보다 앞선다 · C2 다시 셈 2조 · 3-9 · 4-5). 옛 동작(넘치면 버림)은 `--몫넘는유 버림`
        남은유 = 유통[a.핵심:]
        예비유 = 남은유[:max(a.예비, 0)]
        넘친 = 남은유[len(예비유):]
        몫넘침 = getattr(a, "몫넘는유", "핵심") or "핵심"
        몫밖유 = []
        if 넘친 and 몫넘침 == "핵심":
            for r in 넘친:
                r["몫넘침"] = "슬롯 핵심 몫 %d 를 넘는 「유」 — 핵심을 늘림(확인 모드)" % a.핵심
            core = core + 넘친
        elif 넘친 and 몫넘침 == "예비":
            for r in 넘친:
                r["몫넘침"] = "슬롯 몫을 넘는 「유」 — 예비에 더함(확인 모드)"
            예비유 = 예비유 + 넘친
        elif 넘친:
            몫밖유 = 넘친
        미예 = [r for r in 미확인통과 if not r.get("업종대분류다름") and not r.get("낱말무") and r["사업접점"] != "무"]
        res = 예비유 + 미예[:max(0, a.예비 - len(예비유))]
    else:
        core, res = passed[:a.핵심], passed[a.핵심:목표]
        몫밖유 = []
    # 2026-10-24 W17 — 업종대분류다름 · 낱말무(접점 「유」 아님) 후보는 핵심에 두지 않는다 — 컷 통과가 적어 정렬 끝에서도 핵심에 들던 결함
    # (대한전선 조사 — 「케이블」 낱말로 케이블TV · 자동차 케이블 부품 셋이 핵심에). 예비 끝으로 옮기고 핵심은 줄인다(못 채우면 줄인다는 규칙)
    def _표지(r):
        return (bool(r.get("업종대분류다름")) or bool(r.get("낱말무"))) and r.get("사업접점") != "유"

    def _다른업종(r):
        return bool(r.get("업종대분류다름")) and r.get("사업접점") != "유"
    옮김 = [r for r in core if _표지(r)]
    if 옮김:
        core = [r for r in core if not _표지(r)]
        res = [r for r in res if not _표지(r)] + 옮김 + [r for r in res if _표지(r)]
        for r in 옮김:
            r["핵심제외"] = "업종 대분류 다름 · 사업 낱말 없음 — 핵심에서 예비 끝으로(접점 확인 전)"
    # 2026-10-25 FX3-a — 예비에도 업종 대분류가 다른 미확인 후보는 올리지 않는다(비워 두고 ★ — C1 다시 돌리기 2조: 방산 대상 예비 끝에
    # 디스플레이 필름 회사). `--예비 0` 이면 예비를 비운다(종전에는 핵심에서 내린 후보로 채웠다 — 3조-6 · 1조)
    내린 = [r for r in res if _다른업종(r)]
    res = [r for r in res if not _다른업종(r)]
    if a.예비 == 0:
        내린 += [r for r in res if r.get("사업접점") != "유" or not r.get("몫넘침")]
        res = [r for r in res if r.get("사업접점") == "유" and r.get("몫넘침")]
    for r in 내린:
        r["예비제외"] = "업종 대분류 다름(접점 확인 전)" if _다른업종(r) else "예비 몫 0(`--예비 0` · 슬롯 비중 배분)"
        if _다른업종(r) and not r.get("접점확인대상"):
            r["접점확인대상"] = "업종 대분류 다름 · 경로 ② 사업 낱말 — 원문으로 접점 「유」 면 남긴다"
    고른 = {id(r) for r in core + res if r not in 옮김}
    for r in passed:
        r["슬롯"] = 슬표 if id(r) in 고른 else ""
    m = sorted(r["영업이익률"] for r in core if isinstance(r["영업이익률"], float))
    탈락 = [r for r in rows if r["탈락사유"]]
    겹침 = sum(1 for r in rows if "①" in r["경로"] and "②" in r["경로"])
    흔들림 = []
    if len(완화) >= 2:
        흔들림.append("완화 %d단" % len(완화))
    if 경로2 and 겹침 == 0:
        흔들림.append("★ 경로 ①과 ②가 한 곳도 안 겹침")
    if 지주대상:
        흔들림.append("★ 대상 등록 업종 %s 가 지주 · 금융(64…) — 경로 ① 을 껐다. 연결 매출 최대 부문의 업종코드를 `--업종코드` 로 주어 다시 돌린다" % 대상코드)
    # 2026-10-24 W16 — 등록 업종코드가 실제 사업과 다를 때(유니버스 조사 물결 실측): 경로 ② 낱말이 가장 많이 걸린 업종(4자리)이
    # 대상 등록 업종과 다르면 제안하고 경보한다(자동으로 바꾸지 않는다 — 사람 · 본선이 `--업종코드` 로 정한다)
    업종제안 = None
    import collections as _co
    낱말업종 = _co.Counter((v["분류"] or "")[:4] for v in cand.values() if "②" in v["경로"] and (v["분류"] or "")[:4].isdigit())
    if 낱말업종:
        최다, 수 = 낱말업종.most_common(1)[0]
        if 수 >= 2 and 최다 != 대상코드[:4]:
            업종제안 = {"등록": 대상코드, "낱말최다": 최다, "곳": 수, "분포": dict(낱말업종.most_common(5))}
            흔들림.append("★ 등록 업종 %s 와 사업 낱말(경로 ②)이 가장 많이 걸린 업종 %s(%d곳)가 다르다 — `--업종코드 %s` 대안 실행을 나란히 본다"
                        % (대상코드, 최다, 수, 최다))
    흔들림 += 표본흔들림(core, res)
    # 2026-10-25 FX4-P — 후보끼리 모자 관계 의심(한 회사 이름이 다른 「유」 회사 이름의 앞머리 — 지주와 그 사업 자회사 · C2 다시 셈 3-8). 지분 자료가
    # 없어 빼지 않고 적는다 — 사람이 지분 관계를 보고 모회사를 `--뺄`
    _유이름 = [(r["회사명"], r["종목코드"]) for r in core + res if r.get("사업접점") == "유" and r.get("회사명")]
    중복의심 = [{"짧은": a1, "짧은코드": c1, "긴": a2, "긴코드": c2} for a1, c1 in _유이름 for a2, c2 in _유이름
              if c1 != c2 and len(a1) >= 2 and a2.startswith(a1) and len(a2) > len(a1)]
    if 중복의심:
        흔들림.append("★ 후보끼리 모자 관계 의심 %d쌍(%s) — 지주 · 모회사면 `--뺄`(같은 사업 자회사와 겹셈)" % (
            len(중복의심), ", ".join("%s ⊃ %s" % (x["긴"], x["짧은"]) for x in 중복의심[:4])))
    if 몫밖유:
        흔들림.append("★ 슬롯 몫을 넘는 「유」 %d곳을 표본에 넣지 않음(`--몫넘는유 버림`): %s" % (len(몫밖유), ", ".join(r["회사명"] for r in 몫밖유)))
    규모밖같은 = [r for r in passed if r.get("규모차이")]
    확인대상 = [r for r in 탈락 if r.get("접점확인대상")]
    _본확 = {r["종목코드"] for r in 확인대상}
    확인대상 += [r for r in 미확인통과 + 내린 if r.get("접점확인대상") and r["종목코드"] not in _본확]
    if 관련도설정().get("쓴다", True) and 확인대상:          # 2026-12-03 대한유화 7차 14번: 슬롯 안 관련도 순(드문 사업 낱말 · 업종 분류 일치가 앞)
        _점 = 관련도매기기(rows, [(getattr(a, "슬롯이름", None) or "단일", 1.0, 경로2)], getattr(a, "경로2일치", "낱말"))
        확인대상 = sorted(확인대상, key=lambda r: -(_점.get(r["종목코드"]) or {}).get("점", 0.0))
    if 규모밖같은:
        흔들림.append("규모대 밖 같은 사업(접점 유) %d곳을 남김 — %s(규모는 순서 · 표시 · 유동성은 C2 βU본값 ⑦)"
                    % (len(규모밖같은), ", ".join("%s %.3g배" % (r["회사명"], r["규모차이"]["매출배"]) for r in 규모밖같은)))
    if 확인대상:
        흔들림.append("★ 원문 확인 대상 %d곳(규모대로 떨어진 사업 낱말 후보 · 확인 모드의 컷 통과 미확인 · 예비에서 내린 다른 업종) — "
                    "사업보고서 주요 제품 매출로 접점을 확인해(`주요제품확인.py`) 「유」 면 `--접점` 으로 다시 돌린다: %s"
                    % (len(확인대상), ", ".join("%s(%s)" % (r["회사명"], r["종목코드"]) for r in 확인대상[:12])))
    if 확인모드:
        흔들림.append("확인 모드 — 핵심은 원문으로 확인한 접점 「유」 만 · 예비는 남은 「유」 다음 같은 업종 미확인(핵심 %d · 예비 %d — 예비 미확인 %d) · 옛 동작 `--미확인채움`" % (len(core), len(res), sum(1 for r in res if r.get("사업접점") != "유")))
    if 옮김:
        흔들림.append("업종 대분류 다름 · 사업 낱말 없음 %d곳을 핵심에서 예비 끝으로(%s)" % (len(옮김), ", ".join(r["회사명"] for r in 옮김)))
    if 내린 and a.예비 > 0:
        흔들림.append("★ 예비 %d곳 비움 — 업종 대분류가 다른 미확인 후보를 예비에 올리지 않음(%s)" % (len(내린), ", ".join(r["회사명"] for r in 내린)))
    if 일반만:
        흔들림.append("경로 ② 일반 낱말 · 영문 약어(%s)로만 걸린 다른 업종 %d곳은 넣지 않음" % (", ".join(sorted(k for k in set(경로2) if 모호낱말(k))) or "-", len(set(일반만))))
    미확인비 = (sum(1 for r in core if r["사업접점"] == "미확인") / len(core)) if core else 0.0
    # 해외 동종 경로 ⑤(S7-02) — 국내 컷 통과가 핵심 목표의 절반 미만이거나 수출 비중이 절반 이상
    해외 = {"열림": False, "사유": []}
    if len(passed) < a.핵심 / 2.0:
        해외["사유"].append("국내 컷 통과 %d < 핵심 목표 %d 의 절반" % (len(passed), a.핵심))
    elif len([r for r in core if r.get("시장") != "US"]) < a.핵심 / 2.0:
        # 2026-12-03 넥센타이어 5차 3번: 확인 모드(`--접점`)는 핵심을 「유」 로만 채워 컷 통과(5)보다 핵심(2)이 적다. 컷 통과 수만 보면
        # 핵심 2곳인데 ⑤ 가 닫혔다. 핵심으로 든 국내 회사 수로도 잰다
        해외["사유"].append("국내 핵심 %d < 핵심 목표 %d 의 절반(컷 통과 %d 가운데 핵심으로 든 곳)" % (
            len([r for r in core if r.get("시장") != "US"]), a.핵심, len(passed)))
    # S7R1-N3(S9 이월) — 완화 뒤의 통과 수만 보면 「규모는 맞고 사업은 다른」 국내 회사로 핵심이 채워지는 유형(예: 플랫폼 · 게임 · 유통 · 소비재)에서
    # ⑤ 가 닫힌 채 남는다. 완화를 두 단 이상 했거나 핵심의 사업 접점 미확인이 과반이면 연다(사람이 따로 지시하지 않아도)
    if len(완화) >= 2:
        해외["사유"].append("국내 표본을 채우려 완화 %d단(규모대 · 분류 자리) — 사업이 같은 국내 동종이 모자라다" % len(완화))
    if core and 미확인비 >= 0.5:
        해외["사유"].append("핵심 표본 사업 접점 미확인 과반(%.0f%%)" % (미확인비 * 100))
    if getattr(a, "수출비중", None) is not None and a.수출비중 >= 0.5:
        해외["사유"].append("수출 비중 %.0f%% ≥ 50%%" % (a.수출비중 * 100))
    if 해외["사유"]:
        해외["열림"] = True
        # 2026-10-24 W16 — 사업 접점 미확인 과반만으로 열렸으면 「약함」(유니버스 조사 물결 실측):
        # 원문 대조로 접점이 정해지면 닫힐 수 있는 열림이라 표지만 단다(후보는 SEC 로 닿는 회사만 · SEC 밖은 30곳까지 이름만)
        if all("미확인" in s for s in 해외["사유"]):
            해외["열림근거"] = "약함 — 사업 접점 미확인 과반만(원문 대조로 접점이 정해지면 다시 판정)"
        흔들림.append("해외 동종 경로 ⑤ 열림 — %s" % " · ".join(해외["사유"]))
    # 2026-12-03 아세아시멘트 2차 5번 — 「약함」 열림(사업 접점 미확인 과반만)은 접점 확인(`--접점`) 뒤 닫히는 일이 많다. 그때 다모다란 매핑표
    # (indname.xls 22MB)를 받으면 닫힌 경로 때문에 큰 파일을 받는다. 캐시에 없으면 받지 않고 접점 확인 뒤 다시 돌릴 때 판정한다
    _약함만 = 해외["열림"] and 해외.get("열림근거", "").startswith("약함")
    if _약함만 and not os.path.exists(os.path.join(os.path.dirname(공용캐시()), "indname.xls")):      # 산업베타.받기 가 쓰는 공용 캐시 뿌리
        해외["후보"] = []
        해외["매핑"] = "받지 않음 — 약한 열림(접점 미확인 과반만). `--접점` 으로 다시 돌려도 열리면 그때 다모다란 매핑표를 받는다"
    if 해외["열림"] and not 해외.get("매핑"):
        try:
            import 산업베타 as _ib                                   # noqa: PLC0415
            줄, 지역, 매핑행 = _ib.대상줄(_ib.국내티커(T, (kind.get(T) or {}).get("시장")))
            if 줄:
                # 전 세계 같은 줄 — SEC 로 닿는 회사(미국 상장 · ADR/20-F)를 앞에, B1 이 거론한 회사를 맨 앞에(2026-10-24 W15)
                _언급 = []
                try:
                    _b1 = json.load(io.open(os.path.join(폴더, "_raw", "매출스트림_웹조사.json"), encoding="utf-8"))
                    # 2026-10-24 W17 — B1 은 「회사」 · 「회사명」 칸으로도 적는다(LS ELECTRIC 조사 — Eaton 을 거론했는데 ETN 의 B1거론이 false)
                    _언급 = [(x.get("이름") or x.get("name") or x.get("회사") or x.get("회사명") or x.get("company") or x.get("티커"))
                            if isinstance(x, dict) else x if isinstance(x, str) else None
                            for x in (_b1.get("mentioned_peers") or _b1.get("언급동종") or [])]
                    _언급 = [x for x in _언급 if isinstance(x, str)]
                except (OSError, ValueError, AttributeError):
                    pass
                _명부 = _ib.sec명부읽기([_ib.sec명부받기(os.path.join(공용캐시(), "sec_company_tickers_exchange.json")),
                                       os.path.join(폴더, "_raw", "peers", "company_tickers.json")])
                # 2026-10-24 W16 — 다부문 회사(가전 · 공조 · 전장 / 메모리 · 파운드리 / 광섬유 · 케이블)는 매핑 줄 하나로는 동종이 안 나온다 —
                # `--해외산업 "줄;줄"` 로 부문마다 다모다란 산업 줄을 더하고, B1 이 거론한 회사가 어느 줄에도 없으면 SEC 명부에서 사명으로 찾아 더한다
                줄들 = [줄] + [x.strip() for x in (getattr(a, "해외산업", "") or "").replace("|", ";").split(";") if x.strip() and x.strip() != 줄]
                전부, 본티커 = [], set()
                for 한줄 in 줄들:
                    for x in _ib.세계후보(한줄, _명부, _언급):
                        if x["티커"] in 본티커:
                            continue
                        본티커.add(x["티커"])
                        전부.append(dict(x, 매핑줄=한줄))
                for 이름 in _언급:
                    열 = _ib.사명열쇠(이름)
                    if 열 and 열 in _명부:
                        t, 거 = _명부[열] if isinstance(_명부[열], tuple) else (_명부[열], "")
                        if t and t not in 본티커:
                            본티커.add(t)
                            전부.insert(0, {"티커": t, "거래소": 거, "현지티커": t, "회사명": 이름, "국가": None, "SIC": "", "경로": "④⑤",
                                          "SEC": "미국 상장" if 거 in ("NYSE", "Nasdaq") else "SEC 명부(장외 — 20-F 신고인이 아닐 수 있다)",
                                          "B1거론": True, "매핑줄": "B1 거론(매핑 줄 밖)"})
                # 2026-10-24 W18 — 대상 자신의 다른 증권(미국 ADR · 다른 시장 상장)은 동종이 아니다(유니버스 조사 — 대상 ADR 이 해외 후보 1순위에 들었다).
                # 사명 열쇠가 대상 매핑 줄의 사명과 같거나 현지 티커가 대상 종목코드면 뺀다
                대열 = _ib.사명열쇠(매핑행.get("Company Name")) if isinstance(매핑행, dict) else ""
                자기 = [x for x in 전부 if (대열 and _ib.사명열쇠(x.get("회사명")) == 대열) or T in ("%s" % (x.get("현지티커") or ""))]
                if 자기:
                    전부 = [x for x in 전부 if x not in 자기]
                    해외["자기증권뺌"] = [{k: x.get(k) for k in ("티커", "거래소", "현지티커", "회사명")} for x in 자기]
                후보 = [x for x in 전부 if x["SEC"] != "SEC 밖"]
                밖 = [x for x in 전부 if x["SEC"] == "SEC 밖"]
                해외.update({"SEC밖수": len(밖), "SEC밖": [{k: x[k] for k in ("회사명", "거래소", "현지티커", "국가", "B1거론")} for x in 밖[:30]],
                           "SEC밖_처리": "SEC 사슬로 못 받는다 — 위험 동종은 다모다란 지역 산업 βU(대상 줄 · 지역) 대용 표지로 · 운영 동종은 그 회사 공시 · IR 에서",
                           "SEC명부": "있음" if _명부 else SEC명부없음글()})
                if not _명부:
                    흔들림.append("★ 해외 경로 ⑤ 열림인데 SEC 명부 %s" % SEC명부없음글())
                # 2026-10-24 W18 — 후보를 통째로 60곳에서 자르면 둘째 · 셋째 매핑 줄(`--해외산업`)이 통째로 빠졌다(유니버스 조사 결함 13).
                # 매핑 줄마다 60곳까지(B1 거론 줄은 다 둔다) — 차례는 그대로
                줄셈, 남긴 = {}, []
                for x in 후보:
                    k = x.get("매핑줄") or ""
                    if x.get("B1거론") or 줄셈.get(k, 0) < 60:
                        남긴.append(x)
                        줄셈[k] = 줄셈.get(k, 0) + 1
                해외.update({"매핑줄": 줄, "매핑줄들": 줄들, "지역": 지역, "후보수": len(후보), "후보": 남긴, "후보_줄마다": 줄셈,
                           "다음": "sec_peer_사슬.py --단계 싼층 · 후보표(밴드는 대상 매출 기준 — 환산 환율을 적는다) → C1 이 같은 슬롯 순서로 "
                                 "해외 동종을 핵심에 채운다 → C2 가 국내 · 미국 두 사슬을 돌리고 peer_병합.py 로 한 βU 표"})
            else:
                해외["매핑줄"] = None
                해외["주의"] = 매핑행
        except SystemExit as e:
            해외["주의"] = "산업베타 매핑을 못 읽음 — %s" % e
        except Exception as e:                                       # noqa: BLE001
            해외["주의"] = "산업베타 매핑을 못 읽음 — %s" % type(e).__name__
    out = {"status": "완료", "도구": "peer_후보조립_국내.py", "끝난시각": time.strftime("%Y-%m-%d %H:%M:%S"),
           "대상": T, "평가기준일": 기준일, "싼층연도": a.연도, "싼층파일": os.path.relpath(싼p, 폴더),
           "대상_매출액_억": round(대상매출 / 1e8, 1), "대상_업종코드": 대상코드,
           "선언": {"규모배수_선언": a.규모배수, "규모배수_적용": 배수, "분류자리_적용": 자리,
                   "분류접두_적용": 대상코드[:자리], "최소": a.최소, "최소자리": a.최소자리,
                   "경로2키워드": 경로2, "모호키워드": 모호kw, "경로4": 경로4,
                   "상장경과년": a.상장경과년, "상장일컷": 경과컷, "핵심": a.핵심, "예비": a.예비,
                   "환율": 환율, "슬롯": "%s 단일" % 슬표, "확인모드": 확인모드, "추가업종": 추가업종,
                   "순서": "사업접점 → 매출 로그거리 → 상장일 이른 순 → 자산 큰 순 (값과 무관)"},
           "완화": 완화, "자리수기록": 자리기록,
           "계보": {"경로①": sum("①" in r["경로"] for r in rows), "경로②": sum("②" in r["경로"] for r in rows),
                  "경로④": sum("④" in r["경로"] for r in rows), "경로확인": sum("확인" in r["경로"] for r in rows),
                  "①②겹침": 겹침, "수집합": len(rows),
                  "컷통과": len(passed), "핵심": len(core), "예비": len(res), "탈락": len(탈락), "내린": len(내린)},
           "내린후보": [{"회사명": r["회사명"], "종목코드": r["종목코드"], "까닭": r.get("예비제외"), "사업접점": r.get("사업접점")} for r in 내린],
           "흔들린자리_도구판정": 흔들림, "해외경로": 해외, "업종제안": 업종제안, "지주대상": 지주대상,
           "규모밖_같은사업": [{"회사명": r["회사명"], "종목코드": r["종목코드"], "규모차이": r["규모차이"]} for r in 규모밖같은],
           "접점확인대상": [{"회사명": r["회사명"], "종목코드": r["종목코드"], "주요제품": r.get("사업한줄"), "까닭": r["접점확인대상"]}
                       for r in 확인대상],
           "핵심": core, "예비": res, "컷통과_전체": passed, "탈락": 탈락, "모호_보류": 보류,
           "몫밖_유": [{"회사명": r["회사명"], "종목코드": r["종목코드"]} for r in 몫밖유], "중복의심": 중복의심,
           "대상상장종속": 종속, "원문지분관계": getattr(a, "_원문지분", None),
           "성숙동종_영업이익률": {"표본수": len(m), "최소": m[0] if m else None, "최대": m[-1] if m else None,
                            "중앙값": statistics.median(m) if m else None}}
    return out


def SEC명부없음글():
    """SEC 명부(company_tickers_exchange.json)가 없을 때의 까닭과 순서(2026-12-03 넥센타이어 5차 3번: 종전 「사슬 싼층을 한 번 돌리면 생긴다」 는
    싼층도 SEC 연락처가 있어야 돈다는 것을 빠뜨렸다). 명부가 없으면 SEC 신고 외국 회사(ADR · 20-F)가 「SEC 밖」 으로 갈려 후보가 적게 보인다."""
    if not (os.environ.get("SEC_CONTACT_EMAIL") or "").strip():
        return ("없음: SEC_CONTACT_EMAIL 이 없어 명부를 받지 못했다(준비점검 ⑦). 이 판의 해외 후보는 미국 1차 상장만이고 ADR · 20-F 회사는 "
                "「SEC 밖」 으로 갈렸다. ⑦ 을 넣은 뒤 이 도구를 다시 돌린다(명부는 이 도구가 공용 캐시에 받는다)")
    return "없음: SEC 연락처는 있으나 명부 받기가 실패했다(망 · 403). 이 도구를 다시 돌리거나 `sec_peer_사슬.py --단계 싼층` 뒤에 다시 돌린다"


표본판정머리 = ("사업 접점 「미확인」", "★ 핵심 표본의 사업 접점", "경로 ② 키워드로만", "★ 핵심 표본 3곳 미만", "통화 미환산", "국내 핵심 ")


def 표본흔들림(core, res, 해외핵=0):
    """핵심 · 예비 표본 자체로 서는 흔들린 자리: 슬롯을 합친 뒤에는 합친 표본으로 다시 잰다(슬롯 하나의 표본으로 재면 「3곳 미만」 이 잘못 선다).
    `해외핵` 은 판단으로 넣은 해외 핵심 수(2026-12-03 넥센타이어 5차 4번: 국내 둘 + 해외 하나로 셋인데 「3곳 미만」 이 남았다)."""
    낸 = []
    if any(r.get("사업접점") == "미확인" for r in core):
        낸.append("사업 접점 「미확인」 후보가 핵심 표본에 들어옴")
    미확인 = sum(1 for r in core if r.get("사업접점") == "미확인")
    if core and 미확인 / len(core) >= 0.5:
        낸.append("★ 핵심 표본의 사업 접점 미확인 %d/%d(%.0f%%) — 과반이면 자동 확정을 믿을 근거가 없다(원문 대조 · 문항)"
                 % (미확인, len(core), 미확인 / len(core) * 100))
    다름 = [r.get("회사명") or r.get("종목코드") or "" for r in core + res if r.get("업종대분류다름")]
    if 다름:
        낸.append("경로 ② 키워드로만 들어온 업종 대분류가 다른 후보: %s" % ", ".join(다름))
    미정 = [r.get("회사명") or r.get("종목코드") or "" for r in core + res if r.get("업종미확정") and r.get("사업접점") != "유"]
    if 미정:
        # 코웨이 12차 M7: 종전 글은 업종을 확정해 대분류로 거르라는 뜻으로 읽혀, 따르면 같은 사업 동종(접점 미확인)까지 밀렸다.
        #   거름 차례를 글에 적는다. 접점 확인이 먼저이고, 대분류 거름은 접점 「유」 후보를 빼지 않는다(컷 정렬 · 핵심 표지 규칙 그대로)
        낸.append("★ 산업분류 미확정 후보가 경로 ② 낱말로만 들어와 업종 대분류를 견주지 못함(접점 미확인): %s. 업종을 확정하기 전에 원문으로 사업 접점을 "
                 "먼저 확인한다(`주요제품확인.py` 뒤 `--접점`). 대분류 거름은 접점 「유」 후보를 빼지 않는다. 대분류만 보고 빼면 같은 사업 동종이 빠질 수 있다"
                 % ", ".join(미정))
    if len(core) + 해외핵 < 3:
        낸.append("★ 핵심 표본 3곳 미만")
    elif len(core) < 3:
        낸.append("국내 핵심 %d곳 · 해외 판단 %d곳, 합쳐 %d곳(국내만으로는 3곳 미만 · 해외 βU 는 미국 사슬이 받는다)" % (len(core), 해외핵, len(core) + 해외핵))
    if any(r.get("로그거리") is None for r in core + res):
        낸.append("통화 미환산으로 규모 판정 보류된 후보가 핵심·예비에 들어옴")
    return 낸


def 슬롯읽기(글들):
    """「이름:비중:키워드,키워드」 목록 → [(이름, 비중, 키워드글)] — 비중은 합이 1 이 되게 나눈다."""
    낸 = []
    for g in 글들 or []:
        조 = g.split(":", 2)
        if len(조) < 2:
            raise SystemExit("--슬롯 꼴은 「이름:비중:경로②키워드」 입니다: %r" % g)
        낸.append((조[0].strip(), float(조[1]), 조[2].strip() if len(조) > 2 else ""))
    합 = sum(x[1] for x in 낸) or 1.0
    return [(n, w / 합, k) for n, w, k in 낸]


def 나누기(총, 비중들):
    """총 자리를 비중대로 — 내림한 뒤 남는 자리는 나머지가 큰 슬롯부터(같으면 비중이 큰 슬롯)."""
    몫 = [int(총 * w + 1e-9) for w in 비중들]
    for i in sorted(range(len(비중들)), key=lambda i: (-(총 * 비중들[i] - 몫[i]), -비중들[i]))[:총 - sum(몫)]:
        몫[i] += 1
    return 몫


def 슬롯조립(폴더, a):
    """슬롯마다 조립하고 합친다 — 한 회사는 먼저 고른 슬롯에만."""
    import copy                                                    # noqa: PLC0415
    슬롯 = 슬롯읽기(a.슬롯)
    핵몫, 예몫 = 나누기(a.핵심, [w for _, w, _ in 슬롯]), 나누기(a.예비, [w for _, w, _ in 슬롯])
    합본, 본, 슬행 = None, set(), {}
    for (이름, w, kw), 핵, 예 in zip(슬롯, 핵몫, 예몫):
        b = copy.copy(a)
        b.슬롯이름, b.경로2키워드, b.핵심, b.예비 = 이름, kw, max(핵, 1), 예
        o = 조립(폴더, b)
        고른 = [r for r in o["핵심"] + o["예비"] if r["종목코드"] not in 본]
        핵심 = [r for r in o["핵심"] if r in 고른]
        예비 = [r for r in o["예비"] if r in 고른]
        # 2026-12-03 오뚜기 11차 Q6. 앞 슬롯이 가져간 회사를 지우기만 하고 다음 순위로 채우지 않아 뒤 슬롯이 0곳인데 「완화: 없음」 이었다.
        # 겹쳐 지운 자리가 있으면 그 슬롯 안에서 다음 순위로 채운다. 핵심 빈자리는 이 슬롯 예비, 그다음 컷 통과 행(이 슬롯 낱말(경로 ②)에 걸린
        # 회사가 먼저) 차례로, 핵심에 둘 수 있던 꼴만(업종 대분류 다름 · 낱말무 표지 없고 접점 「무」 아님, 확인 모드면 접점 「유」 만) 올린다.
        # 예비 빈자리는 컷 통과 행으로(업종 대분류 다름만 뺀다). 그래도 모자라면 완화에 적는다. 겹침이 없는 슬롯은 종전 그대로다
        슬완화 = list(o["완화"])
        if len(고른) < len(o["핵심"]) + len(o["예비"]):
            확인 = bool((o.get("선언") or {}).get("확인모드"))
            있는 = {r["종목코드"] for r in 고른} | 본

            def _채울수(r, 핵자리):
                if r.get("탈락사유") or r.get("사업접점") == "무":
                    return False
                if r.get("사업접점") != "유" and (r.get("업종대분류다름") or (핵자리 and r.get("낱말무"))):
                    return False
                return r.get("사업접점") == "유" if (확인 and 핵자리) else True
            남은 = sorted((r for r in o.get("컷통과_전체") or [] if r["종목코드"] not in 있는),
                        key=lambda r: ("②" not in (r.get("경로") or ""), r.get("순위") or 9999))
            채운 = []
            for r in list(예비) + 남은:
                if len(핵심) >= 핵:
                    break
                if _채울수(r, True):
                    if r in 예비:
                        예비.remove(r)
                    핵심.append(r)
                    채운.append(r)
            for r in 남은:
                if len(예비) >= 예:
                    break
                if r not in 핵심 and _채울수(r, False):
                    예비.append(r)
                    채운.append(r)
            for r in 채운:
                r["슬롯"] = 슬롯표기(이름)
                r["슬롯채움"] = "앞 슬롯과 겹쳐 빈 자리를 이 슬롯 다음 순위로 채움"
            if 채운:
                슬완화.append("앞 슬롯과 겹친 자리를 다음 순위로 채움: %s" % ", ".join("%s(%s)" % (r["회사명"], r["종목코드"]) for r in 채운))
            if len(핵심) < 핵 or len(예비) < 예:
                슬완화.append("못 채움(핵심 %d/%d · 예비 %d/%d). 앞 슬롯과 겹치고 이 슬롯에 남은 컷 통과 후보가 모자람"
                           % (len(핵심), 핵, len(예비), 예))
        고른 = 핵심 + 예비
        본 |= {r["종목코드"] for r in 고른}
        if 합본 is None:
            합본 = o
            합본["핵심"], 합본["예비"], 합본["슬롯들"] = [], [], []
        # 2026-10-25 C1 규모 — 판단(`--고정핵심`)이 찾을 행을 슬롯마다 모은다(컷통과_전체 · 탈락은 첫 슬롯 것뿐이라, 다른 슬롯에서 접점 「유」 로
        # 통과한 회사가 첫 슬롯의 「무」 탈락 행으로 잡혀 슬롯 · 접점이 틀어졌다). 접점 「유」 로 통과한 행이 먼저, 슬롯 이름을 붙인다
        for r in o["컷통과_전체"]:
            c = r["종목코드"]
            if c not in 슬행 or (r.get("사업접점") == "유" and 슬행[c].get("사업접점") != "유"):
                슬행[c] = dict(r, 슬롯=r.get("슬롯") or 슬롯표기(이름))
        if 합본 is not o:                                           # 2026-10-25 C1 규모 — 슬롯마다의 규모 표시 · 접점 확인 대상도 모은다
            for 키 in ("몫밖_유", "중복의심"):                       # 2026-10-25 FX4-P
                합본[키] = (합본.get(키) or []) + [dict(x, 슬롯=이름) for x in o.get(키) or []]
            for 키 in ("규모밖_같은사업", "접점확인대상", "내린후보"):
                본키 = {x["종목코드"] for x in 합본.get(키, [])}
                합본[키] = 합본.get(키, []) + [dict(x, 슬롯=이름) for x in o.get(키, []) if x["종목코드"] not in 본키]
        else:
            for 키 in ("규모밖_같은사업", "접점확인대상", "내린후보"):
                합본[키] = [dict(x, 슬롯=이름) for x in o.get(키, [])]
        합본["핵심"] += 핵심
        합본["예비"] += 예비
        합본["슬롯들"].append({"이름": 이름, "비중": round(w, 4), "경로2키워드": kw, "핵심몫": 핵, "예비몫": 예,
                           "핵심": len(핵심), "예비": len(예비), "완화": 슬완화,
                           "흔들린자리": [x for x in o["흔들린자리_도구판정"] if not x.startswith(표본판정머리)]})
    합본["완화"] = ["[%s] %s" % (x["이름"], y) for x in 합본["슬롯들"] for y in x["완화"]]   # 2026-12-03 Q6. 첫 슬롯 것만 올라오던 것을 슬롯마다
    쓴 = {r["종목코드"] for r in 합본["핵심"] + 합본["예비"]}          # 다른 슬롯에서 핵심 · 예비에 든 회사는 확인 대상 · 내린 후보에서 뺀다
    for 키 in ("접점확인대상", "내린후보"):
        합본[키] = [x for x in 합본.get(키, []) if x["종목코드"] not in 쓴]
    합본["_슬롯행"] = 슬행                                       # 판단반영이 읽고 main 이 지운다(산출에 싣지 않는다)
    합본["선언"]["슬롯"] = " · ".join("%s %.0f%%" % (슬롯표기(n), w * 100) for n, w, _ in 슬롯)
    합본["계보"]["핵심"], 합본["계보"]["예비"] = len(합본["핵심"]), len(합본["예비"])
    # 최상위 흔들린 자리 — 표본 판정은 합친 표본으로 다시 재고, 슬롯마다의 판정(완화 · 경로 겹침 · 해외 경로)은 슬롯 이름을 붙여 올린다
    # (2026-10-23 — 첫 슬롯의 판정이 그대로 올라와 핵심이 다섯 곳인데 「★ 핵심 표본 3곳 미만」 이 섰다)
    합본["흔들린자리_도구판정"] = ["[%s] %s" % (s["이름"], x) for s in 합본["슬롯들"] for x in s["흔들린자리"]] + 표본흔들림(합본["핵심"], 합본["예비"])
    m = sorted(r["영업이익률"] for r in 합본["핵심"] if isinstance(r["영업이익률"], float))
    합본["성숙동종_영업이익률"] = {"표본수": len(m), "최소": m[0] if m else None, "최대": m[-1] if m else None,
                            "중앙값": statistics.median(m) if m else None}
    return 합본


def _판단코드(x):
    """종목코드(숫자 6자리로) · 해외 티커(대문자) — `--고정핵심 MU` 처럼 해외 티커도 받는다(2026-10-24 W18 · 결함 12)."""
    x = ("%s" % x).strip()
    return x.zfill(6) if x.isdigit() else x.upper()


def _판단목록(글):
    """`--고정핵심` · `--고정예비` 인자 → {코드: 까닭}(순서 유지). 「코드」 · 「코드:까닭」 을 쉼표 · 세미콜론으로 잇는다."""
    낸 = {}
    for x in ("%s" % (글 or "")).replace(";", ",").split(","):
        if x.strip():
            c, _, w = x.partition(":")
            낸[_판단코드(c)] = w.strip()
    return 낸


def _싼층재무(폴더, out, c):
    """수집 밖에서 판단으로 넣은 국내 회사의 재무 칸 — 조립이 읽은 싼 층 표에서(없으면 「확인 불가」 · 결함 4 · 7)."""
    p = os.path.join(폴더, out.get("싼층파일") or "")
    표 = _표(p) if out.get("싼층파일") and os.path.exists(p) else None
    if 표 is None and out.get("싼층연도"):
        try:
            p, _w = _캐시경로(폴더, "상장사_주요계정_%s.csv" % out["싼층연도"])
            표 = _표(p)
        except Exception:                                    # noqa: BLE001
            표 = None
    ch = (표 or {}).get(c)
    if not ch:
        return {"매출액_억": "확인 불가", "영업이익률": "확인 불가", "자산_억": "확인 불가",
                "재무출처": "싼 층 표에 행 없음 — 확인 불가"}
    원화 = (ch.get("표시통화") or "KRW").upper() == "KRW"
    rev, 자산 = _f(ch.get("매출액")), _f(ch.get("자산총계"))

    def 억(v):
        if v is None:
            return "확인 불가"
        return round(v / 1e8, 1) if 원화 else "%s %s(환산 안 함)" % (ch.get("표시통화"), "{:,.0f}".format(v))
    이익률 = _f(ch.get("영업이익률"))
    return {"매출액_억": 억(rev), "영업이익률": 이익률 if 이익률 is not None else "확인 불가",
            "자산_억": 억(자산), "고유번호": ch.get("고유번호") or "", "재무제표구분": ch.get("재무제표구분", ""),
            "표시통화": ch.get("표시통화", ""), "재무출처": "싼 층 %s" % os.path.basename(p)}


def 해외티커이름(폴더, 티커):
    """해외 티커로 (회사명, 찾은 곳)을 낸다. 망 없이 캐시만 본다. 차례: 앞 판 초안(`_raw/peers/핵심표본_초안*.json` 의 해외 경로 후보) · SEC 명부
    (공용 캐시 company_tickers_exchange.json · 회차 company_tickers.json). 못 찾으면 ("", "캐시에 없음")."""
    import glob as _glob                                     # noqa: PLC0415
    t = ("%s" % 티커).upper()
    for p in sorted(_glob.glob(os.path.join(폴더, "_raw", "peers", "핵심표본_초안*.json")), key=os.path.getmtime, reverse=True):
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for x in ((d.get("해외경로") or {}).get("후보") or []):
            if isinstance(x, dict) and ("%s" % (x.get("티커") or "")).upper() == t and x.get("회사명"):
                return x["회사명"], "앞 판 해외 경로 후보(%s)" % os.path.basename(p)
    for p in (os.path.join(공용캐시(), "sec_company_tickers_exchange.json"), os.path.join(폴더, "_raw", "peers", "company_tickers.json")):
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and isinstance(d.get("fields"), list):
            f = d["fields"]
            i이, i티 = (f.index("name") if "name" in f else 1), (f.index("ticker") if "ticker" in f else 2)
            for r in d.get("data") or []:
                if len(r) > max(i이, i티) and ("%s" % r[i티]).upper() == t:
                    return r[i이], "SEC 명부(%s)" % os.path.basename(p)
        else:
            for v in (d.values() if isinstance(d, dict) else d):
                if isinstance(v, dict) and ("%s" % v.get("ticker") or "").upper() == t and v.get("title"):
                    return v["title"], "SEC 명부(%s)" % os.path.basename(p)
    return "", "캐시에 없음"


def 판단반영(out, a, 폴더):
    """--고정핵심 · --고정예비 · --뺄 을 산출에 덧씌우고 「판단대장」 에 적는다(2026-10-24 W17 · LG이노텍 조사 — `--핵심` · `--예비` 는 개수라
    판단으로 정한 표본을 넣을 길이 없어 손 스크립트로 핵심표본.json 을 고쳤다). 행을 찾는 차례: 핵심 · 예비 · 컷 통과 · 탈락 · 상장명부.

    2026-10-24 W18(유니버스 조사 결함 4 · 7 · 10 · 12 · 15) — ① 해외 티커도 받는다(시장 US 줄 — 규모 · 재무 · βU 는 미국 사슬)
    ② 수집 밖 국내 회사는 싼 층 표에서 재무 칸을 채운다 ③ `--뺄` 로 빈 자리는 컷 통과 다음 순위로 채운다(예비 → 핵심 승격 · 컷 통과 → 예비 —
    업종 대분류 다름 · 낱말 없음으로 핵심에서 내린 후보는 핵심 승격 셈에서 뺀다) ④ 반영 뒤 성숙 동종 영업이익률 · 표본 흔들린 자리를 다시 잰다."""
    # 2026-12-03 아세아시멘트 2차 5번 — `--고정핵심 "코드:까닭;코드:까닭"` 처럼 까닭을 받는다(`--뺄` 과 같은 꼴). 코드만 주면 종전대로
    고핵까닭, 고예까닭 = _판단목록(getattr(a, "고정핵심", "")), _판단목록(getattr(a, "고정예비", ""))
    고핵, 고예 = list(고핵까닭), list(고예까닭)
    뺄 = {}
    for x in (getattr(a, "뺄", "") or "").replace(";", ",").split(","):
        if x.strip():
            c, _, w = x.partition(":")
            뺄[_판단코드(c)] = w.strip() or "판단으로 뺌"
    if not (고핵 or 고예 or 뺄):
        return
    대장 = out.setdefault("판단대장", [])

    def 열(r):
        return _판단코드(r.get("종목코드") or r.get("티커") or "")

    모든 = {}
    for 묶 in ("핵심", "예비"):
        for r in out.get(묶) or []:
            if isinstance(r, dict) and 열(r):
                모든.setdefault(열(r), r)
    for c, r in (out.get("_슬롯행") or {}).items():         # 2026-10-25 C1 규모 — 슬롯마다 통과한 행(접점 「유」 먼저 · 슬롯 이름 붙음)
        모든.setdefault(_판단코드(c), r)
    for 묶 in ("컷통과_전체", "탈락"):
        for r in out.get(묶) or []:
            if isinstance(r, dict) and 열(r):
                모든.setdefault(열(r), r)
    kind = {}
    try:
        kp, _w = _캐시경로(폴더, "_dartcache", "상장명부_KIND.csv")
        kind = _표(kp) or {}
    except Exception:                                        # noqa: BLE001
        kind = {}
    해외후보 = {("%s" % (x.get("티커") or "")).upper(): x for x in ((out.get("해외경로") or {}).get("후보") or []) if isinstance(x, dict)}

    def _판단접점(c):
        """2026-12-03 넥센타이어 5차 4번: 판단으로 넣은 회사의 사업 접점은 `--접점` 이 준 값만 쓴다. 없으면 「미확인」(원문 확인 전).
        종전에는 원문 확인 없이 「유」 로 적었다."""
        v = _접원.get(c)
        return v if v in ("유", "무", "미확인") else "미확인"

    def 행(c):
        r = 모든.get(c)
        if r is not None:
            return dict(r)
        if not c.isdigit():
            h = 해외후보.get(c) or {}
            이름, 이름곳 = (h.get("회사명"), "이 판 해외 경로 후보") if h.get("회사명") else 해외티커이름(폴더, c)
            return {"회사명": 이름 or "", "회사명출처": 이름곳, "티커": c, "종목코드": "", "시장": "US", "경로": "판단(해외)",
                    "산업분류": h.get("매핑줄", ""), "사업한줄": "", "상장일": "", "사업접점": _판단접점(c), "지분관계": "", "슬롯": "",
                    "탈락사유": "", "로그거리": "해외(미국 사슬)", "매출액_억": "해외 — 미국 사슬이 받는다", "영업이익률": "해외 — 미국 사슬",
                    "자산_억": "해외 — 미국 사슬", "컷메모": "해외 — 판단으로 넣음(규모 · 재무 · βU 는 미국 사슬 · 병합)"}
        k = kind.get(c) or {}
        r = {"회사명": k.get("회사명", ""), "종목코드": c, "시장": k.get("시장", ""), "경로": "판단", "산업분류": "",
             "사업한줄": (k.get("주요제품", "") or "")[:60], "상장일": k.get("상장일", ""), "사업접점": _판단접점(c),
             "지분관계": "", "슬롯": "", "탈락사유": "", "컷메모": "수집 밖 — 판단으로 넣음"}
        if kind and not k:
            # 2026-12-03 1차 2번 · 2차 5번 — KIND 현재 상장사에 없는 코드는 상장폐지인지 코드 오류인지 캐시로 가른다(망 0)
            try:
                import 상장명부 as _명부                               # noqa: PLC0415
                판 = _명부.코드판정(c, None, getattr(a, "기준일", None), 폴더)
            except Exception as e:                                  # noqa: BLE001
                판 = {"판정": "판정 못 함", "까닭": "판정 도구 오류 %s" % type(e).__name__, "회사명": None}
            r["상장상태"] = 판["판정"]
            r["회사명"] = r["회사명"] or (판.get("회사명") or "")
            r["컷메모"] += " · ★ KIND 현재 상장사에 없음 — %s(%s)%s" % (
                판["판정"], 판["까닭"], " · 상장폐지와 코드 오류 둘 다 가능" if 판["판정"] == "판정 못 함" else "")
        r.update(_싼층재무(폴더, out, c))
        return r

    # 2026-10-25 FX3-a — 고정 행의 슬롯(C1 다시 돌리기 1조 · 2조 · 4조): 경로 밖에서 판단으로 넣은 회사는 슬롯이 빈칸으로 남아 C2 부문 가중에서
    # 빠졌고, 슬롯마다 다른 접점({"코드": {"기초소재": "유", "*": "무"}})을 준 회사는 첫 슬롯의 「무」 탈락 행으로 잡혀 접점 「무」 로 앉았다.
    # 차례: ① `--접점` 이 「유」 를 준 슬롯(여럿이면 비중 큰 슬롯) ② 접점이 글 「유」 거나 없으면 KIND 주요제품 낱말이 가장 많이 맞는 슬롯
    # ③ 그래도 없으면 비중이 가장 큰 슬롯(「슬롯 추정 — 원문 확인」 표지). 한 슬롯 조립이면 그 슬롯
    try:
        _슬목 = 슬롯읽기(getattr(a, "슬롯", None) or [])
    except SystemExit:
        _슬목 = []
    _접원 = {}
    try:
        _접원 = {_판단코드(k): v for k, v in _json인자(getattr(a, "접점", "") or "").items()}
    except (ValueError, OSError):
        _접원 = {}
    _단일 = getattr(a, "슬롯이름", None)

    def 고정슬롯(c, r):
        """(슬롯 표기 · 접점 · 근거) — 정할 수 없으면 (None, None, None)."""
        v = _접원.get(c)
        if _슬목:
            유슬 = [(w, n) for n, w, _k in _슬목 if isinstance(v, dict) and 접점값(v, n) == "유"]
            if 유슬:
                return 슬롯표기(max(유슬)[1]), "유", "`--접점` 이 「유」 를 준 슬롯"
            if isinstance(v, dict):
                return None, None, None                         # 모든 슬롯 무 · 미확인 — 바꾸지 않는다
            글 = (kind.get(c) or {}).get("주요제품", "") or r.get("사업한줄", "") or ""
            점 = [(len(맞은키워드(글, [x for x in kw.split(",") if x])), w, n) for n, w, kw in _슬목]
            m, w, n = max(점)
            근 = ("주요제품 낱말 %d개" % m) if m else "슬롯 추정 — 비중이 가장 큰 슬롯(원문 확인)"
            return 슬롯표기(n), (v if isinstance(v, str) else r.get("사업접점") or "미확인"), 근
        if _단일:
            return 슬롯표기(_단일), (v if isinstance(v, str) else r.get("사업접점") or "미확인"), "한 슬롯 조립"
        return None, None, None

    def 슬롯붙이기(c, r):
        if r.get("슬롯") and r.get("사업접점") == "유" and not isinstance(_접원.get(c), dict):
            return
        n, 접, 근 = 고정슬롯(c, r)
        if not n:
            return
        r["슬롯"], r["슬롯근거"] = n, 근
        if 접:
            r["사업접점"] = 접
        if "추정" in 근:
            r["슬롯추정"] = True

    원핵수, 원예수 = len(out.get("핵심") or []), len(out.get("예비") or [])
    핵 = [r for r in out.get("핵심") or [] if 열(r) not in 뺄 and 열(r) not in 고예]
    예 = [r for r in out.get("예비") or [] if 열(r) not in 뺄 and 열(r) not in 고핵]
    있핵 = {열(r) for r in 핵}
    있예 = {열(r) for r in 예}
    for c in 고핵:
        if c in 있핵 and 고핵까닭.get(c):                       # 이미 핵심인 회사에 준 까닭도 대장에 남긴다
            r0 = next((r for r in 핵 if 열(r) == c), {})
            r0["판단까닭"] = 고핵까닭[c]
            대장.append({"자리": "C1 핵심", "종목코드": c, "회사명": r0.get("회사명"), "판단": "고정 핵심(도구도 핵심)", "까닭": 고핵까닭[c],
                       "슬롯": r0.get("슬롯") or "", "슬롯근거": ""})
        if c not in 있핵:
            r = 행(c)
            if r.get("탈락사유"):
                r["판단"] = "도구 탈락(%s) — 판단으로 핵심" % r["탈락사유"]
                r["탈락사유"] = ""
            r["고정"] = "핵심"
            if 고핵까닭.get(c):
                r["판단까닭"] = 고핵까닭[c]
            슬롯붙이기(c, r)
            핵.append(r)
            있핵.add(c)
            대장.append({"자리": "C1 핵심", "종목코드": c, "회사명": r.get("회사명"), "판단": "고정 핵심",
                       "까닭": "; ".join(x for x in (고핵까닭.get(c), r.get("판단")) if x) or "판단으로 넣음(까닭 미기재 — `--고정핵심 코드:까닭`)",
                       "슬롯": r.get("슬롯") or "", "슬롯근거": r.get("슬롯근거") or ""})
    for c in 고예:
        if c not in 있예:
            r = 행(c)
            if r.get("탈락사유"):
                r["판단"] = "도구 탈락(%s) — 판단으로 예비" % r["탈락사유"]
                r["탈락사유"] = ""
            r["고정"] = "예비"
            if 고예까닭.get(c):
                r["판단까닭"] = 고예까닭[c]
            슬롯붙이기(c, r)
            예.append(r)
            있예.add(c)
            대장.append({"자리": "C1 예비", "종목코드": c, "회사명": r.get("회사명"), "판단": "고정 예비",
                       "까닭": "; ".join(x for x in (고예까닭.get(c), r.get("판단")) if x) or "판단으로 넣음(까닭 미기재 — `--고정예비 코드:까닭`)",
                       "슬롯": r.get("슬롯") or "", "슬롯근거": r.get("슬롯근거") or ""})
    뺀핵 = 0
    for c, w in 뺄.items():
        if c in 모든 or c in 있핵 or c in 있예:
            대장.append({"자리": "C1", "종목코드": c, "회사명": (모든.get(c) or {}).get("회사명"), "판단": "뺌", "까닭": w})
        뺀핵 += sum(1 for r in out.get("핵심") or [] if 열(r) == c)

    # ③ 뺀 자리 충원 — 핵심이 원래 수보다 적어졌으면 예비(내림 표지 없는 것)를 차례로 올리고, 예비가 원래 수보다 적으면 컷 통과 다음 순위로
    def _내림(r):
        return bool(r.get("핵심제외")) or ((bool(r.get("업종대분류다름")) or bool(r.get("낱말무"))) and r.get("사업접점") != "유")
    if 뺀핵:
        while len(핵) < 원핵수:
            올 = next((r for r in 예 if not r.get("고정") and not _내림(r)), None)
            if 올 is None:
                break
            예.remove(올)
            있예.discard(열(올))
            핵.append(dict(올, 충원="예비에서 핵심으로(뺀 자리 · 순위 %s)" % 올.get("순위", "?")))
            있핵.add(열(올))
            대장.append({"자리": "C1 핵심", "종목코드": 열(올), "회사명": 올.get("회사명"), "판단": "충원",
                       "까닭": "`--뺄` 로 빈 핵심 자리 — 예비 1순위(순위 %s)를 올림" % 올.get("순위", "?")})
    if 뺄 and getattr(a, "예비", None) != 0:                     # `--예비 0` 이면 예비를 채우지 않는다(FX3-a)
        쓴 = 있핵 | 있예 | set(뺄)
        for r in out.get("컷통과_전체") or []:
            if len(예) >= 원예수:
                break
            if 열(r) in 쓴:
                continue
            예.append(dict(r, 충원="컷 통과 다음 순위(순위 %s)" % r.get("순위", "?")))
            쓴.add(열(r))
            대장.append({"자리": "C1 예비", "종목코드": 열(r), "회사명": r.get("회사명"), "판단": "충원",
                       "까닭": "`--뺄` · 승격으로 빈 예비 자리 — 컷 통과 순위 %s" % r.get("순위", "?")})
    out["핵심"], out["예비"] = 핵, 예
    g = out.get("계보")
    if not isinstance(g, dict):
        g = out["계보"] = {}
    g["핵심"], g["예비"] = len(핵), len(예)
    # ④ 반영 뒤 다시 잰다 — 성숙 동종 영업이익률(핵심의 국내 줄) · 표본 흔들린 자리(옛 표본 판정 줄은 걷고 새로)
    m = sorted(r["영업이익률"] for r in 핵 if isinstance(r.get("영업이익률"), float))
    out["성숙동종_영업이익률"] = {"표본수": len(m), "최소": m[0] if m else None, "최대": m[-1] if m else None,
                            "중앙값": statistics.median(m) if m else None, "기준": "판단 반영 뒤 핵심(국내 · 영업이익률이 있는 줄)"}
    옛 = [x for x in out.get("흔들린자리_도구판정") or []
         if not str(x).startswith(표본판정머리) and not str(x).split("] ", 1)[-1].startswith(표본판정머리)]
    out["흔들린자리_도구판정"] = 옛 + 표본흔들림([r for r in 핵 if r.get("시장") != "US"], [r for r in 예 if r.get("시장") != "US"],
                                         해외핵=sum(1 for r in 핵 if r.get("시장") == "US"))
    해 = [열(r) for r in 핵 + 예 if r.get("시장") == "US"]
    if 해:
        out["흔들린자리_도구판정"].append("해외 티커 %d곳(%s)을 판단으로 넣음 — 규모 · 재무 · βU 는 미국 사슬(sec_peer_사슬) · 병합(peer_병합)이 받는다"
                                    % (len(해), ", ".join(해)))
        빈이름 = [열(r) for r in 핵 + 예 if r.get("시장") == "US" and not r.get("회사명")]
        if 빈이름:
            out["흔들린자리_도구판정"].append("★ 해외 티커 %s 의 회사명을 캐시(이 판 해외 후보 · 앞 판 초안 · SEC 명부)에서 찾지 못함. 판단대장에 회사명이 빈다"
                                        % ", ".join(빈이름))
    미접 = [r.get("회사명") or 열(r) for r in 핵 + 예 if r.get("고정") and r.get("사업접점") != "유"]
    if 미접:
        out["흔들린자리_도구판정"].append("판단으로 넣은 %d곳(%s)의 사업 접점은 원문 확인 전(%s). 원문으로 확인하면 `--접점` 에 「유」 를 준다"
                                    % (len(미접), ", ".join(미접), "미확인"))
    충 = sum(1 for x in 대장 if x.get("판단") == "충원")
    print("판단 반영 — 고정 핵심 %d · 고정 예비 %d · 뺌 %d → 핵심 %d · 예비 %d%s" % (
        len(고핵), len(고예), len(뺄), len(핵), len(예), (" · 충원 %d" % 충) if 충 else ""))


# ══ 사업 모형 일치(2026-10-25 FX5-P — 총괄 결정 「스스로 판단」 ②) ═══════════════════════════════════════════
#   위탁 생산(팹리스) 대상의 핵심 동종은 같은 위탁 생산형만 — 자체 설비를 가진 회사(IDM)는 같은 제품을 팔아도 영업 레버리지 · 투자 주기가
#   달라 위험이 다르다. 반대도 같다. 합작(지분법) 생산은 설비 위험을 나눠 지므로 설비 쪽에 묶는다(기본값 — 설정으로 바꾼다). 대상의 생산
#   모형은 A3 `_raw/동인원천.json` 유형 판정, 후보의 생산 모형은 `주요제품확인.py` 가 원문으로 낸 `_raw/peers/생산모형.json`(사람 값은
#   `--생산모형`). 다르면 핵심에서 예비(대조)로 내린다 — 사람이 고정한 핵심은 두고 ★. 모르면 「미확인」 표시만.
모형묶음기본 = {"위탁 생산": "위탁", "합작 생산": "설비", "설비 집약 제조": "설비", "조립 · 경공업 제조": "설비"}


def 관련도붙이기(out, a):
    """접점확인대상 · 핵심 · 예비 · 내린후보 에 사업 관련도를 달고 접점확인대상을 관련도 순으로(2026-12-03 대한유화 7차 14번).
    주요제품확인.py 가 받는 차례와 「규모 차 표시」 차례가 이것을 따른다. 설정 「관련도.쓴다」 가 false 면 달기만 하고 차례는 그대로."""
    설 = 관련도설정()
    슬 = [(s["이름"], s.get("비중") or 0.0, [k.strip() for k in ("%s" % (s.get("경로2키워드") or "")).split(",") if k.strip()])
         for s in out.get("슬롯들") or []]
    if not 슬:
        kw = [k.strip() for k in (out.get("선언") or {}).get("경로2키워드") or [] if isinstance(k, str) and k.strip()]
        슬 = [(getattr(a, "슬롯이름", None) or "단일", 1.0, kw)]
    행 = {}
    for 키 in ("핵심", "예비", "탈락", "컷통과_전체"):
        for r in out.get(키) or []:
            if isinstance(r, dict) and r.get("종목코드"):
                행.setdefault(r["종목코드"], r)
    for 키 in ("접점확인대상", "내린후보"):
        for x in out.get(키) or []:
            if isinstance(x, dict) and x.get("종목코드") and x["종목코드"] not in 행:
                행[x["종목코드"]] = dict(x, 사업한줄=x.get("주요제품"))
    점 = 관련도매기기(list(행.values()), 슬, getattr(a, "경로2일치", "낱말"), 설)
    for 키 in ("접점확인대상", "내린후보", "핵심", "예비"):
        for x in out.get(키) or []:
            if isinstance(x, dict) and x.get("종목코드") in 점:
                x["관련도"] = 점[x["종목코드"]]
    if 설.get("쓴다", True) and out.get("접점확인대상"):
        out["접점확인대상"] = sorted(out["접점확인대상"], key=lambda x: -((x.get("관련도") or {}).get("점") or 0.0))
    return out


def 대상모형(폴더, a=None):
    """대상 생산 모형 → (묶음 위탁 | 설비 | None, 근거). `--대상모형`(위탁 · 설비 · 끔)이 먼저, 없으면 A3 유형 판정의 첫 제조 생산 유형."""
    v = ((getattr(a, "대상모형", "") or "") if a is not None else "").strip()
    if v:
        return (None, "`--대상모형 끔`") if v == "끔" else (v, "`--대상모형 %s`" % v)
    p = os.path.join(폴더, "_raw", "동인원천.json")
    if not os.path.exists(p):
        return None, "A3 `_raw/동인원천.json` 없음 — 사업 모형 대조를 하지 않음"
    try:
        d = json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None, "A3 `_raw/동인원천.json` 을 읽지 못함 — 사업 모형 대조를 하지 않음"
    판 = (d.get("유형") or {}).get("판정") or []
    판 = [판] if isinstance(판, str) else list(판)
    for x in 판:
        g = 모형묶음기본.get(str(x).strip())
        if g:
            return g, "A3 유형 「%s」" % x
    return None, "A3 유형 %s — 제조 생산 모형이 아니라 대조하지 않음" % (" · ".join(str(x) for x in 판) or "없음")


def 후보모형들(폴더, a=None):
    """종목 → {모형, 강도, 근거, 출처}. `_raw/peers/생산모형.json`(주요제품확인) 위에 `--생산모형`(사람 값 — JSON 파일 · 문자열)을 덮는다."""
    모 = {}
    p = os.path.join(폴더, "_raw", "peers", "생산모형.json")
    if os.path.exists(p):
        try:
            모.update({_판단코드(k): v for k, v in json.load(io.open(p, encoding="utf-8")).items() if isinstance(v, dict)})
        except (OSError, ValueError):
            pass
    인 = (getattr(a, "생산모형", "") or "") if a is not None else ""
    if 인:
        try:
            for k, v in _json인자(인).items():
                모[_판단코드(k)] = v if isinstance(v, dict) else {"모형": v, "출처": "사람", "근거": "`--생산모형`"}
        except (ValueError, OSError):
            pass
    return 모


def 모형반영(out, a, 폴더):
    """핵심 동종의 생산 모형이 대상과 다르면 예비(대조)로 내린다 — 판단 반영 뒤에 돈다. `out["사업모형일치"]` 에 대상 · 내린 · 고정 유지 · 미확인."""
    대, 대근 = 대상모형(폴더, a)
    모 = 후보모형들(폴더, a)
    기록 = {"대상모형": 대, "대상근거": 대근, "묶음": dict(모형묶음기본), "내린": [], "고정유지": [], "미확인": []}
    out["사업모형일치"] = 기록
    for r in (out.get("핵심") or []) + (out.get("예비") or []):
        m = 모.get(_판단코드(r.get("종목코드") or "")) or {}
        r["생산모형"] = m.get("모형") or "미확인"
        if m.get("근거"):
            r["생산모형근거"] = ("%s%s" % (m["근거"], " · 약함" if m.get("강도") == "약함" else ""))[:200]
    if not 대:
        return
    남, 내 = [], []
    for r in out.get("핵심") or []:
        cm = r.get("생산모형")
        if r.get("시장") == "US" or cm in (None, "", "미확인"):
            if r.get("시장") != "US":
                기록["미확인"].append(r.get("종목코드"))
            남.append(r)
            continue
        if cm == 대:
            남.append(r)
            continue
        줄 = {"종목코드": r.get("종목코드"), "회사명": r.get("회사명"), "후보모형": cm, "근거": r.get("생산모형근거")}
        if r.get("고정") == "핵심":
            r["모형다름"] = "★ 사업 모형 다름(대상 %s · 후보 %s) — 사람이 고정한 핵심이라 두었다(`--고정핵심` 에서 빼면 예비로 내린다)" % (대, cm)
            기록["고정유지"].append(줄)
            남.append(r)
        else:
            r["핵심제외"] = "사업 모형 다름 — 대상 %s · 후보 %s → 예비(대조)" % (대, cm)
            기록["내린"].append(줄)
            내.append(r)
    if 내:
        if getattr(a, "예비", 1) == 0:
            out.setdefault("내린후보", []).extend(dict(r, 예비제외="사업 모형 다름 · `--예비 0`") for r in 내)
        else:
            out["예비"] = 내 + list(out.get("예비") or [])
        out["핵심"] = 남
        g = out.get("계보") if isinstance(out.get("계보"), dict) else out.setdefault("계보", {})
        g["핵심"], g["예비"] = len(out["핵심"]), len(out.get("예비") or [])
        m = sorted(r["영업이익률"] for r in 남 if isinstance(r.get("영업이익률"), float))
        out["성숙동종_영업이익률"] = {"표본수": len(m), "최소": m[0] if m else None, "최대": m[-1] if m else None,
                                "중앙값": statistics.median(m) if m else None, "기준": "사업 모형 대조 뒤 핵심(국내 · 영업이익률이 있는 줄)"}
    흔 = out.setdefault("흔들린자리_도구판정", [])
    if 기록["내린"]:
        흔.append("사업 모형 다름 %d곳을 핵심에서 예비(대조)로 — 대상 %s(%s): %s" % (
            len(기록["내린"]), 대, 대근, ", ".join("%s(%s)" % (x["회사명"], x["후보모형"]) for x in 기록["내린"])))
    if 기록["고정유지"]:
        흔.append("★ 사업 모형이 다른 고정 핵심 %d곳(%s) — 사람이 고정한 판단이라 두었다(대상 %s)" % (
            len(기록["고정유지"]), ", ".join("%s(%s)" % (x["회사명"], x["후보모형"]) for x in 기록["고정유지"]), 대))
    if 기록["미확인"]:
        흔.append("생산 모형 미확인 핵심 %d곳 — `주요제품확인.py` 가 원문(요약재무 · 생산능력 표 · 위탁 문장)으로 가른다" % len(기록["미확인"]))


def 대조판경보(out, 판경로):
    """사람이 정한 옛 핵심표본과 새 산출의 핵심 · 예비 · 슬롯 차이 → 경보 글 목록(바꾸지 않는다 — 사람이 본다)."""
    if not os.path.exists(판경로):
        return ["대조판 없음: %s" % 판경로]
    try:
        옛 = json.load(io.open(판경로, encoding="utf-8"))
    except (OSError, ValueError):
        return ["대조판을 못 읽음: %s" % 판경로]

    def 표(o):
        return {("%s" % (r.get("종목코드") or r.get("티커") or "")): (묶, r.get("슬롯") or "") for 묶 in ("핵심", "예비") for r in (o.get(묶) or [])
                if isinstance(r, dict)}
    a0, b0 = 표(옛), 표(out)
    낸 = []
    for c, (묶, 슬) in a0.items():
        if c not in b0:
            낸.append("%s — 옛 판 %s(%s)인데 새 산출에 없음" % (c, 묶, 슬 or "-"))
        elif b0[c] != (묶, 슬):
            낸.append("%s — 옛 판 %s(%s) → 새 %s(%s)" % (c, 묶, 슬 or "-", b0[c][0], b0[c][1] or "-"))
    for c, (묶, 슬) in b0.items():
        if c not in a0:
            낸.append("%s — 새로 %s(%s)" % (c, 묶, 슬 or "-"))
    return 낸


def 고유번호채우기(폴더, out):
    """핵심 · 예비에 고유번호가 빈 회사를 corpCode 로 푼다 — 뒤 도구(사슬 · 운영지표)가 DART 를 부를 수 있게."""
    # 2026-12-03 넥센타이어 5차 4번: 해외 티커(시장 US · 종목코드 빈칸)는 DART 고유번호가 없다. 「못 푼 후보」 로 세지 않는다
    빈 = [r for r in out["핵심"] + out["예비"] if not r.get("고유번호") and r.get("시장") != "US" and ("%s" % (r.get("종목코드") or "")).isdigit()]
    if not 빈:
        return 0
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import dart_fetch                                          # noqa: PLC0415
        풀린 = dart_fetch.고유번호풀기([r["종목코드"] for r in 빈], os.path.join(폴더, "_dartcache"))
    except Exception:                                              # noqa: BLE001
        풀린 = {}
    for r in 빈:
        r["고유번호"] = 풀린.get(r["종목코드"], "")
    남 = [r["종목코드"] for r in 빈 if not r["고유번호"]]
    if 남:
        out.setdefault("흔들린자리_도구판정", []).append("고유번호를 못 푼 후보 %d곳 — 뒤 도구가 DART 를 못 부른다: %s"
                                                     % (len(남), ", ".join(남)))
    return len(빈) - len(남)


def main():
    ap = argparse.ArgumentParser(description="C1 후보 조립(국내) — 조인·컷·순위. 네트워크 0회", allow_abbrev=False)
    ap.add_argument("--폴더", default=os.getcwd(), help="회차 폴더(기본 현재 폴더)")
    ap.add_argument("--대상", required=True, help="대상 종목코드 6자리")
    ap.add_argument("--연도", required=True, help="싼 층 사업연도 (직전 연간)")
    ap.add_argument("--기준일", "--평가기준일", dest="기준일", required=True, help="평가기준일 T(분석일 · 시장 쪽 — 종가 · 시가총액 · 주식수 · 베타 창 끝 · 환율 · 법령 시행일) YYYY-MM-DD (상장 경과 컷)")
    ap.add_argument("--업종코드", default=None, help="대상 산업분류코드. 없으면 census 에서 읽는다")
    ap.add_argument("--최소", type=int, default=3, help="정밀 일치(대상 제외)가 이 수 미만이면 한 자리 넓힌다")
    ap.add_argument("--최소자리", type=int, default=3, help="넓힘 하한 자리수 (3=소분류, 2=중분류)")
    ap.add_argument("--경로2키워드", default="", help="경로 ② — KIND 주요제품 낱말 일치(쉼표 — S7-13)")
    ap.add_argument("--경로2일치", default="낱말", choices=["낱말", "부분"],
                    help="낱말(기본): 주요제품 낱말이 키워드와 같거나 키워드로 시작 / 부분: 옛 부분일치(「마트」 가 「스마트」 에 걸린다)")
    ap.add_argument("--수출비중", type=float, default=None,
                    help="대상 매출의 수출(해외) 비중 0~1 — 0.5 이상이면 해외 동종 경로 ⑤ 를 연다")
    ap.add_argument("--모호키워드", default="", help="짧게 등록된 회사를 ①로 넣을 주요제품 키워드(쉼표)")
    ap.add_argument("--경로4", default="", help="경로 ④ 종목코드(쉼표) — mentioned_peers")
    ap.add_argument("--해외산업", default="", help="해외 경로 ⑤ 에 더할 다모다란 산업 줄(세미콜론) — 다부문 회사의 부문마다(2026-10-24 W16)")
    ap.add_argument("--규모배수", type=float, default=5.0,
                    help="매출 규모대 배수 (5 → 1/5~5배 — 키트 「유사기업 수집 규칙」 · 미국 사슬과 같다. 2026-10-16 종전 10)")
    ap.add_argument("--상장경과년", type=int, default=3)
    ap.add_argument("--몫넘는유", default="핵심", choices=["핵심", "예비", "버림"],
                    help="확인 모드에서 슬롯 몫을 넘는 「유」 — 핵심을 늘림(기본) · 예비에 더함 · 버림(옛 동작) — 2026-10-25")
    ap.add_argument("--핵심", type=int, default=6)
    ap.add_argument("--예비", type=int, default=4)
    ap.add_argument("--고정핵심", default="", help="판단으로 정한 핵심 「코드:까닭」(쉼표 · 세미콜론 — 까닭은 생략 가능) — 규모대 밖 · 수집 밖이어도 넣고 "
                                                  "판단대장에 까닭과 함께 적는다(2026-10-24 W17 · 까닭 2026-12-03)")
    ap.add_argument("--고정예비", default="", help="판단으로 정한 예비 「코드:까닭」(쉼표 · 세미콜론)")
    ap.add_argument("--뺄", default="", help="뺄 종목코드와 까닭 「코드:까닭」(쉼표 · 세미콜론) — 판단대장에 적는다")
    ap.add_argument("--슬롯이름", default="단일")
    ap.add_argument("--슬롯", action="append", default=[], metavar="이름:비중:키워드",
                    help="부문 비례 슬롯(여럿) — 슬롯마다 경로 ② 키워드를 바꿔 고르고 핵심 · 예비를 비중대로 나눈다")
    ap.add_argument("--목적", default="위험동종,운영동종",
                    help="표본 회사의 목적(위험동종 · 운영동종 — 쉼표). 사슬은 「위험동종」이 없는 회사에 시세를 받지 않는다")
    ap.add_argument("--환율", default="", help="원화 아닌 표시통화 환산 예: USD=1400 (적용 환율·기준일은 보고에 적는다)")
    ap.add_argument("--지분", default="", help='JSON 파일/문자열 {"종목코드": {"관계": "…", "제외": false}}. 원문에서 읽은 모회사 · 계열회사 위에 덮는다(살릴 때 「제외: false」)')
    ap.add_argument("--원문지분", default="", choices=["", "끔"],
                    help="대상 원문(최대주주 · 계열회사 표)에서 모회사 · 계열회사를 읽어 거르는 것을 끈다(2026-12-03 넥센 6차 11번. 기본 켬, 처리는 설정 「원문지분관계」)")
    ap.add_argument("--접점", default="", help='JSON 파일/문자열 {"종목코드": "유|미확인|무"} 또는 슬롯마다 {"종목코드": {"슬롯이름": "유", "*": "무"}} — 원문 확인분만. '
                                             '「유」 는 매출 규모대 밖이어도 남는다(규모 차이 표시 — 2026-10-25)')
    ap.add_argument("--규모컷전원", action="store_true",
                    help="옛 동작 — 접점 「유」 도 매출 규모대 밖이면 자른다(2026-10-25 전). 기본은 「유」 를 남기고 규모 차이를 적는다")
    ap.add_argument("--미확인채움", action="store_true",
                    help="옛 동작 — `--접점` 에 「유」 가 있어도 핵심 · 예비를 컷 통과 「미확인」 으로 채운다(2026-10-25 FX3-a 전). "
                         "기본은 확인 모드: 「유」 가 하나라도 있으면 핵심 · 예비는 「유」 로만, 미확인은 접점확인대상")
    ap.add_argument("--추가업종", action="append", default=[], metavar="[슬롯=]접두,접두",
                    help="경로 ① 에 더할 산업분류 접두(대상과 업종 코드가 다른 같은 사업 — 예: 엔지니어링 서비스로 등록된 플랜트 EPC). "
                         "「슬롯이름=7212」 면 그 슬롯에만")
    ap.add_argument("--대상모형", default="", choices=["", "위탁", "설비", "끔"],
                    help="대상 생산 모형(사업 모형 일치 — 2026-10-25 FX5-P). 비우면 A3 `_raw/동인원천.json` 유형 판정에서 · 「끔」 이면 대조하지 않음")
    ap.add_argument("--생산모형", default="", help='후보 생산 모형 사람 값 JSON 파일/문자열 {"종목코드": "위탁|설비|미확인"} — `_raw/peers/생산모형.json`(주요제품확인) 위에 덮는다')
    ap.add_argument("--출력", default=None, help="기본 {폴더}/_raw/peers/핵심표본_초안.json")
    ap.add_argument("--대조판", default=None,
                    help="사람이 정한 옛 핵심표본(JSON) — 핵심 · 예비 · 슬롯이 그와 다르면 경보(확인 모드가 사람 판단을 뒤집었는지 · 2026-10-25)")
    a = ap.parse_args()
    폴더 = os.path.abspath(a.폴더)
    out = 슬롯조립(폴더, a) if a.슬롯 else 조립(폴더, a)
    판단반영(out, a, 폴더)
    모형반영(out, a, 폴더)                                     # 2026-10-25 FX5-P — 사업 모형 일치(판단 반영 뒤 — 고정 핵심은 두고 ★)
    out.pop("_슬롯행", None)
    관련도붙이기(out, a)
    for r in out["핵심"] + out["예비"]:
        r.setdefault("목적", a.목적)
    채운 = 고유번호채우기(폴더, out)
    if 채운:
        print("고유번호 %d곳을 corpCode 로 풀었다" % 채운)
    if a.대조판:                                             # 2026-10-25 FX4-P — 사람 판단 판과 다르면 경보(C2 다시 셈 2조 · 순서 뒤집기)
        out["대조판경보"] = 대조판경보(out, a.대조판 if os.path.isabs(a.대조판) else os.path.join(폴더, a.대조판))
        for x in out["대조판경보"]:
            print("  ※ 대조판 — " + x)
    p = a.출력 or os.path.join(폴더, "_raw", "peers", "핵심표본_초안.json")
    if not os.path.isabs(p):
        p = os.path.join(폴더, p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(out, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    g = out["계보"]
    print("→ %s" % p)
    print("수집 %d (① %d · ② %d · ④ %d · ①②겹침 %d) → 컷 통과 %d → 핵심 %d + 예비 %d · 탈락 %d"
          % (g["수집합"], g["경로①"], g["경로②"], g["경로④"], g["①②겹침"], g["컷통과"], g["핵심"], g["예비"], g["탈락"]))
    print("완화: %s" % (" / ".join(out["완화"]) or "없음"))
    for r in out["컷통과_전체"]:
        print("%3d %-12s %s %-3s %-16s %9s %8s %9s %s %s %s" % (
            r["순위"], r["회사명"][:12], r["종목코드"], r["경로"], r["산업분류"], r["매출액_억"], r["영업이익률"],
            r["자산_억"], r["상장일"], r["지분관계"], r["컷메모"]))
    규차 = [x for x in out.get("접점확인대상") or [] if "규모대 밖" in "%s" % (x.get("까닭") or "")]
    if 규차:                                   # 2026-12-03 대한유화 7차 14번: 사업 낱말이 맞는 띠 밖 후보를 탈락보다 먼저, 관련도 순으로
        print("-- 규모 차 표시 %d곳 (사업 낱말이 맞고 매출 규모대 밖 · 관련도 순: 원문으로 접점 「유」 면 남는다)" % len(규차))
        for x in 규차:
            print("    %-12s %s 관련도 %.3f %s" % ((x.get("회사명") or "")[:12], x["종목코드"], (x.get("관련도") or {}).get("점", 0.0), x.get("까닭")))
    _규차코드 = {x["종목코드"] for x in 규차}
    print("-- 탈락")
    for r in out["탈락"]:
        if r["종목코드"] in _규차코드:
            continue
        print("    %-12s %s %-3s %s %s" % (r["회사명"][:12], r["종목코드"], r["경로"], r.get("매출액_억"), r["탈락사유"]))
    if out["모호_보류"]:
        print("-- 모호 보류 %d곳 (경로 ① 미편입 — 조용히 버리지 않는다)" % len(out["모호_보류"]))
    print("성숙동종 영업이익률(핵심):", out["성숙동종_영업이익률"])
    print("흔들린 자리(도구 판정):", out["흔들린자리_도구판정"] or "없음")
    return 0


if __name__ == "__main__":
    sys.exit(main())
