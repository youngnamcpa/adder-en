# -*- coding: utf-8 -*-
"""산업분포 — 다모다란 누리집의 산업별 대표값(마진 · 투하자본수익률 · 매출 ÷ 투하자본 · 재투자율 · 운전자본 · 세율 · 자본비용)을 받아 가정 곁에 놓는다.

    python 스크립트/산업분포.py --산업 "Semiconductor" --지역 EM --date 2026-06-30
    python 스크립트/산업분포.py --대상 KOSE:A000660 --가정 가정.json          # 줄과 지역은 매핑표가 정한다. 끝에 가정과의 대조표
    python 스크립트/산업분포.py --산업 "Semiconductor" --지역 US --가정 가정.json --오프라인   # 받아 둔 파일만

왜 — 가정을 견줄 관측은 가까운 것부터 댄다(`.claude/갈래/추정방법.md` 「닻의 층」): 회사 실적 → 좁힌 동종 → 같은 집단의 분포(`기저율.py`) →
  **산업 전체의 대표값** → 과거 평균. 넷째 층을 받는 도구가 없어, 동종 표본이 셋에 못 미치고 기저율 패널도 없는 회차는 종착 마진 · 영구 ROIC ·
  자본비용이 견줄 것 없이 지나갔다. 이 도구는 그 층을 채운다.

받는 것 — 자료 페이지(datacurrent.html)의 링크에서 고른 주소로만 받는다(`산업베타.받기` · 주소를 박지 않는다). 지역마다 여덟 파일:
  margin  세전 영업이익률(무조정) · 매출총이익률          EVA      투하자본수익률(ROC) · 자본비용 · 그 차(초과수익)
  capex   매출 ÷ 투하자본 · 순설비투자 ÷ 매출 · 설비투자 ÷ 상각     fundgrEB 재투자율
  wcdata  비현금 운전자본 ÷ 매출                          taxrate  유효세율(집계)
  wacc    자본비용(달러 · 현지 통화)                      histgr   매출 5년 연평균 증가율(회사별 평균)
  대상 지역(매핑표의 Broad Group → US · EM · JAPAN · 그 밖은 GLOBAL)과 **GLOBAL 을 늘 함께** 낸다. 한국 회사는 EM(신흥국) 줄에 든다 —
  그 줄은 중국 · 인도 회사가 다수라 세계 줄을 곁에 둔다. 그 지역 전체 줄(금융을 뺀 「Total Market (without financials)」 · 없으면 「Total Market」)도 싣는다.

읽는 법 — **값이 아니라 자리다.** 가정 칸에 넣지 않는다. 회사 실적 · 동종 · 기저율이 먼저이고 이 표는 그다음 대조다.
  · 값은 **집계값**(합 ÷ 합)이다 — 큰 회사 쪽으로 쏠린다. 몇 회사가 이익을 다 가져가는 산업에서는 집계값이 중앙값보다 훨씬 높다.
    작은 회사의 마진을 집계값에 대지 않는다. 분위는 `기저율.py` 가 낸다(자국 · 산업 · 규모대)
  · 마진 · 수익률은 **무조정 열만** 읽는다. 리스 · 연구개발을 조정한 열은 미국 회계 전제라 K-IFRS 회사에 대면 이중 조정이 된다
  · 자본비용은 달러 기준이고 그 판의 무위험이자율 위에 선 값이다 — 다른 통화 · 다른 시점의 WACC 와 그대로 견주지 않는다(차이만 보고 까닭을 적는다)
  · 산업 줄은 매핑표가 정한 넓은 업종이다(사업 접점을 확인하지 않은 회사 수십 ~ 수백 곳). 운영 동종의 자가 아니다

판(자료의 해) — 그의 산업 파일은 한 해 한 번(1월 초) 나오고 전년 말까지의 자료다(회계 자료는 3분기까지의 최근 12개월). 평가기준일보다 뒤의 자료를 쓰지 않는다:
  자료의 해 = 평가기준일이 12월 31일이면 그 해, 아니면 앞 해. 현행 파일이 그 해면 현행을, 그보다 뒤면 보관판 `archives/<파일><YY>.xls`(YY = 자료의 해)를 받는다.
  보관판이 없으면 「확인 불가」 다 — 다른 해 판으로 내려가지 않는다. 현행 파일이 평가기준일의 자료 해보다 앞이면(새 판이 아직 안 나왔다) 현행을 쓰고 알린다.
산출 — `_raw/산업분포_{지역}_{자료의 해}.json`. 변수마다 값 · 출처 파일 · 정의 · 확인상태 「참고(산업 집계값)」. 종료 코드 0 통과 / 2 입력 오류.
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
import 산업베타 as _베  # noqa: E402 — 받기 · 표읽기 · 머리찾기 · 대상줄 · 캐시 자리를 함께 쓴다
try:
    from 종료코드 import 통과, 입력오류  # noqa: E402
except Exception:                                     # noqa: BLE001
    통과, 입력오류 = 0, 2

접미 = {"US": "", "EM": "emerg", "GLOBAL": "Global", "JAPAN": "Japan"}
# (파일 바탕, 머리 칸의 앞 글자, 이름, 정의) — 머리 칸은 앞 글자로 찾는다(해마다 뒤 문구가 조금씩 바뀐다). 조정 열은 읽지 않는다
변수 = (
    ("margin", "Pre-tax Unadjusted Operating", "영업이익률", "세전 영업이익 ÷ 매출(무조정 · 집계)"),
    ("margin", "Gross Margin", "매출총이익률", "매출총이익 ÷ 매출(집계)"),
    ("EVA", "ROC", "투하자본수익률", "세후 영업이익 ÷ 투하자본 장부(집계 · 최근 12개월 이익 — 적자 · 원자재 산업은 한 해 값이 튄다)"),
    ("EVA", "(ROC - WACC)", "초과수익", "투하자본수익률 − 자본비용"),
    ("capex", "Sales/ Invested Capital", "매출대비투하자본", "매출 ÷ (자기자본 + 부채 − 현금) — 키트의 매출 ÷ 유형 · 무형자산과 정의가 다르다"),
    ("capex", "Net Cap Ex/Sales", "순설비투자율", "(설비투자 − 상각) ÷ 매출"),
    ("capex", "Cap Ex/Deprecn", "설비투자대상각", "설비투자 ÷ 상각"),
    ("fundgrEB", "Reinvestment Rate", "재투자율", "(순설비투자 + 인수 + 연구개발 + 운전자본 증가) ÷ 세후 영업이익"),
    ("wcdata", "Non-cash WC/ Sales", "운전자본율", "비현금 운전자본 ÷ 매출"),
    ("taxrate", "Aggregate tax rate", "유효세율", "납부 세액 합 ÷ 과세소득 합(집계)"),
    ("wacc", "Cost of Capital", "자본비용_달러", "달러 기준 · 그 판의 무위험이자율 위"),
    ("wacc", "Cost of Capital (Local", "자본비용_현지통화", "그 지역 통화의 기대 물가로 옮긴 값(지역 전체에 물가 한 값을 쓴 근사)"),
    ("histgr", "CAGR in Revenues", "매출5년증가율", "회사별 5년 매출 연평균 증가율의 평균(지나온 값이다 — 앞으로의 근거가 아니다)"),
)
전체줄 = ("Total Market (without financials)", "Total Market")     # 금융을 뺀 줄이 있으면 그 줄(금융이 섞이면 운전자본 · 부채 비율이 뜻을 잃는다)
참고 = "참고(산업 집계값)"


def 자료해(T):
    """평가기준일 → 그날까지 닫힌 자료의 해(12월 31일이면 그 해, 아니면 앞 해)."""
    d = dt.date.fromisoformat(T[:10])
    return d.year if (d.month, d.day) == (12, 31) else d.year - 1


def _갱신해(p):
    """파일의 「Date updated」 → (갱신일, 자료의 해). 못 읽으면 (None, None)."""
    v = (_베.판정보(p) or {}).get("파일갱신일")
    if not v:
        return None, None
    return v, int(v[:4]) - 1


def _보관받기(현행이름, yy, 오프라인=False):
    """보관판 `<바탕><YY>.xls` 를 캐시에 받는다 — 주소는 현행 파일 주소의 datasets 를 archives 로 바꿔 얻는다(자료 페이지에서 고른 주소가 밑이다)."""
    바, 확 = os.path.splitext(현행이름)
    이름 = "%s%02d%s" % (바, yy % 100, 확)
    p = os.path.join(_베.캐시, 이름)
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        return p, None
    if 오프라인:
        return None, "오프라인 — 보관판 %s 가 캐시에 없다" % 이름
    import market_data as md                              # noqa: PLC0415
    주소, 까닭 = md.다모다란주소(현행이름)
    if not 주소 or "/datasets/" not in 주소:
        return None, "보관판 주소를 얻지 못했다(%s)" % (까닭 or "현행 주소에 datasets 없음")
    보관 = 주소.replace("/datasets/", "/archives/").rsplit("/", 1)[0] + "/" + 이름
    import urllib.request                                 # noqa: PLC0415
    import urllib.error                                   # noqa: PLC0415
    try:
        with urllib.request.urlopen(urllib.request.Request(보관, headers=_베.머리), timeout=180) as r:
            데이터 = r.read()
    except urllib.error.HTTPError as e:
        return None, "보관판 %s 가 없다(HTTP %s) — 다른 해 판으로 내려가지 않는다" % (이름, e.code)
    except Exception as e:                                 # noqa: BLE001
        return None, "보관판 %s 를 받지 못했다(%s)" % (이름, type(e).__name__)
    if len(데이터) < 1000 or 데이터[:2] not in (b"\xd0\xcf", b"PK"):
        return None, "보관판 %s 가 엑셀 파일이 아니다" % 이름
    os.makedirs(_베.캐시, exist_ok=True)
    io.open(p, "wb").write(데이터)
    json.dump({"URL": 보관, "받은날": dt.date.today().isoformat()}, io.open(p + ".meta.json", "w", encoding="utf-8"), ensure_ascii=False)
    return p, None


def 판파일(바탕, 지역, T, 오프라인=False):
    """평가기준일에 맞는 판의 파일 → (경로, {파일, 갱신일, 자료의해, 알림}) · 못 얻으면 (None, {…, 알림})."""
    이름 = "%s%s.xls" % (바탕, 접미[지역])
    필요 = 자료해(T)
    낸 = {"파일": 이름, "갱신일": None, "자료의해": None, "알림": None}
    try:
        if 오프라인 and not os.path.exists(os.path.join(_베.캐시, 이름)):
            raise RuntimeError("오프라인 — 캐시에 없다")
        p = _베.받기(이름, 조용=True)
    except (SystemExit, Exception) as e:                   # noqa: BLE001 — 받기는 링크가 없으면 SystemExit 로 멈춘다
        낸["알림"] = "현행 %s 를 받지 못했다 — %s" % (이름, ("%s" % e)[:140])
        return None, 낸
    갱신, 해 = _갱신해(p)
    if 해 is None:
        낸["알림"] = "현행 %s 의 갱신일을 읽지 못했다 — 판을 가릴 수 없어 쓰지 않는다(xlrd 설치 여부를 본다)" % 이름
        return None, 낸
    if 해 <= 필요:
        낸.update({"갱신일": 갱신, "자료의해": 해})
        if 해 < 필요:
            낸["알림"] = "현행 판의 자료는 %d년 말까지다 — 평가기준일의 자료 해(%d)의 판이 아직 없다. 현행을 쓴다" % (해, 필요)
        return p, 낸
    q, 까닭 = _보관받기(이름, 필요, 오프라인)
    if not q:
        낸["알림"] = "현행 판(자료 %d년)은 평가기준일 뒤다 · %s" % (해, 까닭)
        return None, 낸
    갱신2, 해2 = _갱신해(q)
    낸.update({"파일": os.path.basename(q), "갱신일": 갱신2, "자료의해": 해2})
    if 해2 != 필요:
        낸["알림"] = "보관판 %s 의 자료 해(%s)가 기대(%d)와 다르다 — 쓰지 않는다" % (os.path.basename(q), 해2, 필요)
        return None, 낸
    return q, 낸


def _줄값(p, 줄이름, 칸앞):
    """파일의 그 산업 줄에서 머리 칸이 `칸앞` 으로 시작하는 첫 칸 → (값, 회사 수). 줄이 없으면 (None, None)."""
    행들 = _베.표읽기(p)
    h = _베.머리찾기(행들)
    머 = [str(x).strip().lower() for x in 행들[h]]
    # 「Cost of Capital」 과 「Cost of Capital (Local …」 처럼 앞이 겹치는 칸은 정확히 같은 칸을 먼저, 없으면 앞 글자가 같은 첫 칸
    앞 = 칸앞.strip().lower()
    자리 = next((i for i, k in enumerate(머) if k == 앞), None)
    if 자리 is None:
        자리 = next((i for i, k in enumerate(머) if k.startswith(앞)), None)
    수자리 = next((i for i, k in enumerate(머) if k.startswith("number of firms")), None)
    for 줄 in 행들[h + 1:]:
        if 줄 and str(줄[0]).strip().lower() == 줄이름.strip().lower():
            v = 줄[자리] if (자리 is not None and 자리 < len(줄)) else None
            n = 줄[수자리] if (수자리 is not None and 수자리 < len(줄)) else None
            return (float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None,
                    int(n) if isinstance(n, (int, float)) else None)
    return None, None


def 받기(줄이름, 지역, T, 오프라인=False):
    """한 산업 줄 · 한 지역의 변수 전부 → {"지역", "줄", "회사수", "판", "변수": {이름: {값, 전체시장, 파일, 정의, 확인상태}}, "알림": […]}."""
    낸 = {"지역": 지역, "줄": 줄이름, "회사수": None, "판": {}, "변수": {}, "알림": []}
    열린 = {}
    for 바탕, 칸앞, 이름, 정의 in 변수:
        if 바탕 not in 열린:
            열린[바탕] = 판파일(바탕, 지역, T, 오프라인)
            p, 판 = 열린[바탕]
            낸["판"][바탕] = 판
            if 판.get("알림"):
                낸["알림"].append("%s: %s" % (바탕, 판["알림"]))
        p, 판 = 열린[바탕]
        if not p:
            낸["변수"][이름] = {"값": None, "전체시장": None, "파일": 판["파일"], "정의": 정의, "확인상태": "확인 불가"}
            continue
        try:
            v, n = _줄값(p, 줄이름, 칸앞)
            전 = None
            for 전이름 in 전체줄:
                전, _n = _줄값(p, 전이름, 칸앞)
                if 전 is not None:
                    break
        except Exception as e:                             # noqa: BLE001
            낸["변수"][이름] = {"값": None, "전체시장": None, "파일": 판["파일"], "정의": 정의, "확인상태": "확인 불가",
                              "비고": "표를 읽지 못했다(%s)" % type(e).__name__}
            continue
        if n and not 낸["회사수"]:
            낸["회사수"] = n
        낸["변수"][이름] = {"값": v, "전체시장": 전, "파일": 판["파일"], "자료의해": 판["자료의해"], "정의": 정의,
                          "확인상태": 참고 if v is not None else "확인 불가"}
        if v is None and "비고" not in 낸["변수"][이름]:
            낸["변수"][이름]["비고"] = "그 줄 또는 그 칸이 표에 없다"
    if any(p for p, _판 in 열린.values()) and all(x.get("값") is None for x in 낸["변수"].values()):
        낸["알림"].append("줄 「%s」 가 어느 파일에도 없다 — 매핑표의 Industry Group 이름 그대로 적는다(`python 스크립트/산업베타.py --지역 %s --목록` 으로 줄 이름을 본다)"
                        % (줄이름, 지역))
    return 낸


# ── 가정과의 대조 ───────────────────────────────────────────────────────────────────────────────────────────

def 대조(가정, 지역들):
    """가정의 영구 영업이익률 · 영구 ROIC · 영구 WACC · 영구 열 세율을 산업 대표값과 나란히 → [(이름, 가정 값, {지역: 값}, 풀이)]. 판정하지 않는다."""
    from 엔진.계산 import 계산                               # noqa: PLC0415
    요 = 계산(가정, "기준")["요약"]
    세 = ((가정.get("가정") or {}).get("196") or {}).get("기준") or {}

    def 줄(이름, a, 키, 풀이):
        return 이름, a, {d["지역"]: (d["변수"].get(키) or {}).get("값") for d in 지역들}, 풀이
    return [
        줄("영구기간 영업이익률", 요.get("영구기간영업이익률"), "영업이익률",
          "산업 값은 집계값이다. 몇 회사가 이익을 다 가져가는 산업이면 중앙값보다 훨씬 높다 — 분위는 기저율로 본다"),
        줄("영구기간 ROIC(219)", 요.get("영구ROIC"), "투하자본수익률",
          "산업의 수익률이 자본비용 근처인데 영구 ROIC 를 그 위에 두면 오래가는 경쟁우위의 근거가 있어야 한다"),
        줄("영구기간 WACC", 요.get("영구기간WACC"), "자본비용_달러",
          "산업 값은 달러 기준이고 그 판의 무위험이자율 위다 — 통화와 시점이 다르면 그만큼 다르다. 차이의 까닭을 적는다"),
        줄("영구 열 세율(196)", 세.get("TV"), "유효세율",
          "산업 값은 유효세율이다. 영구 열은 한계세율이므로 대개 그보다 높다"),
    ]


def _퍼(v):
    return "—" if v is None else "%.1f%%" % (v * 100)


def _수(v):
    return "—" if v is None else "%.2f" % v


def 화면(낸, 대조줄=None):
    L = ["산업 대표값 — 줄 「%s」 · 평가기준일 %s(자료의 해 %d) · 조회 %s" % (낸["줄"], 낸["평가기준일"], 낸["자료의해"], 낸["조회일"])]
    지 = [d["지역"] for d in 낸["지역별"]]
    L.append("  %-22s %s" % ("", "  ".join("%-18s" % ("%s(%s곳)" % (d["지역"], d["회사수"] if d["회사수"] else "?")) for d in 낸["지역별"])))
    for _바, _칸, 이름, _정 in 변수:
        꼴 = _수 if 이름 in ("매출대비투하자본", "설비투자대상각") else _퍼
        칸들 = []
        for d in 낸["지역별"]:
            x = d["변수"].get(이름) or {}
            칸들.append("%-18s" % ("%s (전체 %s)" % (꼴(x.get("값")), 꼴(x.get("전체시장")))))
        L.append("  %-22s %s" % (이름, "  ".join(칸들)))
    for d in 낸["지역별"]:
        for g in d["알림"]:
            L.append("  ⚠ %s — %s" % (d["지역"], g))
    L.append("  읽는 법 — 집계값이다(큰 회사 쪽으로 쏠린다) · 가정에 넣지 않는다 · 회사 실적 · 동종 · 기저율 다음의 대조다 · 운영 동종의 자가 아니다")
    if 대조줄:
        L.append("가정과의 대조(차이만 낸다)")
        for 이름, a, 값들, 풀이 in 대조줄:
            L.append("  %s: 가정 %s · %s" % (이름, _퍼(a), " · ".join("%s %s" % (k, _퍼(값들.get(k))) for k in 지)))
            L.append("      %s" % 풀이)
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="다모다란 산업별 대표값과 가정 대조")
    ap.add_argument("--산업", default=None, help="산업 줄 이름(매핑표의 Industry Group 그대로) — --대상 을 주면 매핑표가 정한다")
    ap.add_argument("--대상", nargs="*", default=None, help="거래소:티커(예: KOSE:A000660) — 매핑표에서 줄과 지역을 찾는다")
    ap.add_argument("--지역", default=None, choices=sorted(접미), help="US · EM · JAPAN · GLOBAL — 비우면 매핑표의 지역(없으면 GLOBAL)")
    ap.add_argument("--date", "--평가기준일", dest="date", default=None)
    ap.add_argument("--가정", default=None, help="가정 JSON — 날짜를 비우면 메타.평가기준일을 쓰고 끝에 대조표를 낸다")
    ap.add_argument("--out", default=None)
    ap.add_argument("--오프라인", action="store_true", help="캐시(~/.dcf캐시)에 받아 둔 파일만 읽는다")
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
        줄, 지역 = a.산업, a.지역
        if a.대상:
            줄2, 지역2, 사유 = _베.대상줄(a.대상)
            if not 줄2:
                raise ValueError("%s" % 사유)
            줄, 지역 = 줄 or 줄2, 지역 or 지역2
        if not 줄:
            raise ValueError("산업 줄이 없다(--산업 또는 --대상)")
    except (OSError, ValueError) as e:
        sys.stderr.write("산업분포 입력 오류 — %s\n" % e)
        return 입력오류
    지역 = (지역 or "GLOBAL").upper()
    지역들 = [지역] + ([] if 지역 == "GLOBAL" else ["GLOBAL"])
    낸 = {"줄": 줄, "평가기준일": T[:10], "자료의해": 자료해(T), "조회일": dt.date.today().isoformat(),
         "소유": "산업분포.py — 산업 전체의 대표값(집계값)이다. 가정 값이 아니다. 운영 동종의 자가 아니다",
         "출처": "Aswath Damodaran, pages.stern.nyu.edu/~adamodar — 산업별 자료 파일(해마다 1월 갱신 · 전년 말 자료)",
         "지역별": [받기(줄, g, T[:10], a.오프라인) for g in 지역들]}
    곁 = os.path.join(os.path.dirname(os.path.abspath(a.가정)) if a.가정 else os.getcwd(), "_raw")
    곳 = a.out or os.path.join(곁, "산업분포_%s_%d.json" % (지역, 낸["자료의해"]))
    os.makedirs(os.path.dirname(os.path.abspath(곳)) or ".", exist_ok=True)
    with io.open(곳, "w", encoding="utf-8", newline="\n") as f:
        json.dump(낸, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("쓴 곳: %s" % 곳)
    print(화면(낸, 대조(가정, 낸["지역별"]) if 가정 else None))
    return 통과


if __name__ == "__main__":
    sys.exit(main())
