# -*- coding: utf-8 -*-
"""DCF적합성 — 현금흐름할인(DCF)으로 값을 매기기 어려운 회사인가를 사실로 재고, 경보면 대응(예측기간 연장 대조 · 역산 · 배수 대조)과
독자에게 알릴 고지 재료를 낸다(2026-10-25 결정 · 설계/0_결정.md 「스스로 판단」 ③).

  python 스크립트/DCF적합성.py 가정.json                 # → 가정 곁 _raw/DCF적합성.json · 표를 찍는다
  python 스크립트/DCF적합성.py 가정.json --연장없이       # 경보여도 연장 대조를 계산하지 않는다(빠른 판)

**자체검사 ⓪(관문 — DCF 가 성립하나)과 다르다.** 관문은 「둘 이상 걸리면 멈춘다」 이고, 이 도구는 성립은 하되 값이 가정 몇 개에 매달리는 회사를
가려 독자에게 알린다. 값을 바꾸지 않는다 — 가정 · 엔진은 그대로이고, 경보면 고지 문단을 산출에 낸다.

항목 다섯(문턱은 `DCF적합성문턱.json` — 근거와 함께):
  ① 매출배수      EV ÷ 직전 회계연도 매출(없으면 시가총액 ÷ 매출) ≥ 절대 문턱, 또는 동종(C2 핵심) EV ÷ 매출 중앙값의 몇 배 이상 —
                  다만 EV ÷ 직전 영업이익(이익배수)이 문턱 미만이면 걸지 않는다(고마진 회사는 지금 이익이 값을 설명한다).
                  「강함」(하나로 경보) = 매출배수 강함 문턱 이상이면서 적자이거나 이익배수가 그 문턱의 두 배 이상
  ② 영구 몫       기준 시나리오 영업가치 가운데 Terminal Value 몫 > 엔진의 영구 비중 문턱(`부수.영구비중문턱` — 85% · 80%)
  ③ 이익 기반     직전 관측 영업이익률 ≤ 0(정상화.관측시계열 — 관문 ② 와 같은 재료)
  ④ 파이프라인    관측.기존제품매출 = 아니오, 또는 이름이 기술이전 · 라이선스 · 마일스톤 · 로열티 류인 매출 구분이 직전 회계연도 매출의 문턱 몫 이상
  ⑤ 역산          평가기준일 종가를 맞추는 예측기간 매출 연평균 증가율(엔진 역산 — 손잡이 「매출성장」)이 문턱 이상이거나, 풀이가 없거나, 뜻 범위 밖
  ⑥ 이력          감사받은 연간 재무의 해 수(`_raw/이력판정.json` — `이력판정.py` 가 정기 앵커 + 신고서재무로 센다 · 없으면 정기 앵커만)가 문턱 미만.
                  「강함」(하나로 경보) = 해 수가 강함 문턱 이하(2026-10-25 Y2 — 9절 설계 판단 4 「이력 3해 미만은 빼지 않고 젊은 회사 경로」)
판정: 경보(걸린 항목 ≥ 경보걸림수, 또는 ① 이 「매출배수강함」 · ⑥ 이 「이력해수강함」 이상) · 주의(하나) · 없음 · 재료 부족(① · ② 를 못 셈).
경보면 대응: ⑴ `연장.py` 로 예측기간을 문턱 연수(기본 10년)로 늘린 기준 시나리오 주당가치 · 전후 차 · 영구 몫(값에 쓰지 않는 대조) ⑵ 역산 ·
배수 대조(대안평가.py 의 EV/매출 — C2 재료가 있을 때) ⑶ 파이프라인 확률 가중 같은 방법은 키트 밖 — 「사람 확인」 으로 적는다.
산출 — `형식` · `판정` · `항목[]` · `재료` · `대응` · `고지글[]`(사람이 읽는 문장) · `신호[]`(신호파일 꼴 — 자체검사 51 이 읽는다).
종료 코드: 0 통과(경보 아님) · 1 발견(경보) · 2 입력오류. 회사 · 업종 이름은 이 도구에 한 글자도 없다.
"""
import argparse
import copy
import datetime
import hashlib
import io
import json
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류  # noqa: E402

형식 = "DCF적합성/1"
문턱파일 = os.path.join(여기, "DCF적합성문턱.json")


def _수(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def 문턱읽기(p=None):
    """`DCF적합성문턱.json` → {이름: 값}(낱말 목록은 그대로). 파일이 깨지면 예외를 그대로 낸다(문턱이 조용히 비면 경보가 사라진다)."""
    with io.open(p or 문턱파일, encoding="utf-8") as f:
        j = json.load(f)
    낸 = {}
    for k, v in j.items():
        if k.startswith("_"):
            continue
        낸[k] = v.get("값") if isinstance(v, dict) else v
    return 낸


def _조용히(f, *a, **k):
    import contextlib                                         # noqa: PLC0415
    with contextlib.redirect_stdout(io.StringIO()):
        return f(*a, **k)


def _마지막연(가정):
    """원천의 마지막 회계연도 열(FY…)과 그 열의 매출(13번 62)."""
    원 = 가정.get("원천") or {}
    열들 = sorted({c for v in 원.values() if isinstance(v, dict) for c in v if ("%s" % c).startswith("FY")})
    if not 열들:
        return None, None
    열 = 열들[-1]
    v = (원.get("62") or {}).get(열)
    return 열, (v if _수(v) else None)


def _계약매출(가정, 열, 매출, 낱말):
    """이름이 계약 매출 낱말인 매출 구분 → (몫, [이름]). 구분 s 의 실적 매출 = 원천 85 + s(엔진 `매출.구분원천_`)."""
    if not (열 and _수(매출) and 매출 > 0):
        return None, []
    원 = 가정.get("원천") or {}
    합, 이름들 = 0.0, []
    for x in ((가정.get("구조") or {}).get("매출구분") or []):
        if not isinstance(x, dict) or not _수(x.get("번호")):
            continue
        이름 = "%s" % (x.get("이름") or "")
        소 = 이름.lower()
        if not any(w.lower() in 소 for w in 낱말):
            continue
        v = (원.get("%d" % (85 + int(x["번호"]))) or {}).get(열)
        if _수(v):
            합 += v
            이름들.append(이름)
    return (합 / 매출 if 이름들 else 0.0), 이름들


def _마지막영업이익률(가정, 가정경로):
    try:
        import 정상화 as _정                                       # noqa: PLC0415
        시 = _정.관측시계열(가정, 가정경로)
        해 = [x for x in 시.get("해") or [] if _수(x.get("영업이익률"))]
        if 해:
            return 해[-1]["영업이익률"], 해[-1].get("해"), 시.get("출처")
    except Exception:                                          # noqa: BLE001
        pass
    return None, None, None


def _동종EV매출(가정, 가정경로):
    try:
        import 대안평가 as _대                                      # noqa: PLC0415
        t = _조용히(_대.대안표, 가정, 가정경로, "핵심")
        통 = ((t.get("배수") or {}).get("EV/매출") or {}).get("동종")
        if 통 and _수(통.get("중앙값")):
            return 통["중앙값"], 통.get("수")
    except Exception:                                          # noqa: BLE001
        pass
    return None, None


def _역산(가정, 종가):
    """예측기간 매출 증가율 손잡이로 종가를 맞춘다 → {값(연 CAGR) · 결과 · 까닭 · 비고}."""
    import importlib                                          # noqa: PLC0415
    민 = importlib.import_module("엔진.민감도")
    if not (_수(종가) and 종가 > 0):
        return {"결과": "종가 없음", "까닭": "재료없음"}
    try:
        h = 민.손잡이풀기("매출성장", 가정)
        r = _조용히(민.역산, 가정, 종가, "기준", h)
    except Exception as e:                                     # noqa: BLE001
        return {"결과": "계산 실패 — %s" % e, "까닭": "계산실패"}
    낸 = {"손잡이": h.get("이름")}
    if isinstance(r, dict) and r.get("값") is not None:
        낸["CAGR"] = r.get("내재매출CAGR")
        낸["가감"] = r.get("가감")
        try:
            비 = 민.역산비고(h, r["값"], _조용히(__import__("dcf엔진").계산, 가정, "기준"))
        except Exception:                                      # noqa: BLE001
            비 = None
        if 비:
            낸["비고"] = 비
    else:
        낸["결과"] = (r or {}).get("결과") or "풀이 없음"
        낸["까닭"] = (r or {}).get("까닭")
    return 낸


def _민감도(가정):
    """주당가치를 가장 크게 흔드는 손잡이 하나(표 Ⅲ 손잡이 — 폭 그대로) → {이름 · 하 · 기준 · 상 · 폭비}."""
    import importlib                                          # noqa: PLC0415
    민 = importlib.import_module("엔진.민감도")
    try:
        표 = _조용히(민.민감도, 가정, "기준")
    except Exception:                                          # noqa: BLE001
        return None
    좋은 = None
    for r in 표:
        하, 상, 기 = r.get("하"), r.get("상"), r.get("기준")
        if not (_수(하) and _수(상) and _수(기) and 기):
            continue
        폭 = abs(상 - 하) / abs(기)
        if 좋은 is None or 폭 > 좋은["폭비"]:
            좋은 = {"이름": r.get("이름"), "하": 하, "기준": 기, "상": 상, "폭비": 폭, "손잡이폭": r.get("폭")}
    return 좋은


def _연장(가정, 연수):
    try:
        import 연장 as _연                                          # noqa: PLC0415
        표 = _조용히(_연.대조표, 가정, [int(연수)])
    except Exception as e:                                     # noqa: BLE001
        return {"연수": 연수, "오류": ("%s" % e)[:300]}
    밑 = (표.get("밑") or {}).get("기준") or {}
    낸 = {"연수": int(연수), "밑연수": 표.get("밑연수"), "밑주당": 밑.get("주당가치"), "밑영구몫": 밑.get("영구가치비중")}
    for 후 in 표.get("후보") or []:
        if 후.get("오류"):
            낸["오류"] = 후["오류"]
            continue
        b = (후.get("판") or {}).get("기준") or {}
        낸.update({"주당": b.get("주당가치"), "전후차": b.get("전후차"), "영구몫": b.get("영구가치비중")})
    낸["명령"] = "python 스크립트/연장.py <가정.json> --연수 8,9,10 --낼 _raw/연장"
    낸["뜻"] = "값에 쓰지 않는 대조 — 연수를 회차 가정에 옮길지는 예측기간 규칙 「길이 결정」 대로 사람이 정한다(상업화 · 램프업 · 특허 만료가 기간 안에 드는 해)"
    if 표.get("단서"):
        낸["단서"] = 표["단서"]
    return 낸


def _배(x):
    return "—" if not _수(x) else "%.1f배" % x


def _퍼(x, 자리=0):
    return "—" if not _수(x) else ("%." + "%d" % 자리 + "f%%") % (x * 100)


def _주(x, 단위=""):
    """주당 금액 — 원 · 엔(또는 100 이상)은 정수, 그 밖의 통화는 소수 둘째 자리(1.1.11 — 7.03달러가 「7달러」로 나가 본문과 어긋났다)."""
    if not _수(x):
        return "—"
    자리 = 0 if (("%s" % 단위).strip() in ("원", "엔", "KRW", "JPY") or abs(x) >= 100) else 2
    return ("{:,.%df}" % 자리).format(x) + (단위 or "")


def _배글(x):
    """배수 — 1배 아래는 퍼센트(「매출의 46%」 · 1.1.11), 그 위는 소수 한 자리 배."""
    return _퍼(x) if (_수(x) and abs(x) < 1) else _배(x)


def _이다(글):
    """마지막 한글 음절에 받침이 있으면 「이다」, 없으면 「다」(숫자로 끝나면 「이다」)."""
    끝 = (글 or "").strip()[-1:]
    if "가" <= 끝 <= "힣":
        return 글 + ("이다" if (ord(끝) - 0xAC00) % 28 else "다")
    return 글 + ("다" if 끝 == "%" else "이다")


def _입니다(글):
    """합쇼체 서술격(1.1.12) — 받침과 상관없이 「입니다」."""
    return (글 or "").strip() + "입니다"


def _이력(가정경로, 이력=None):
    """감사받은 연간 재무의 해 수 — `_raw/이력판정.json`(「이력판정/1」 — `이력판정.py`)이 있으면 그것, 없으면 정기 앵커의 해 수로 대신 센다
    (국내 `dart_앵커시계열.json` 의 해 · 미국 `앵커_시계열.json` 의 사업연도수). 둘 다 없으면 None. → (해수, 경로, 원천 글, 참고이력 수, 출처)."""
    if isinstance(이력, dict):
        j, 출 = 이력, "인자"
    else:
        j, 출 = None, None
        뿌 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw") if 가정경로 else None
        if 뿌 and os.path.exists(os.path.join(뿌, "이력판정.json")):
            try:
                j, 출 = json.load(io.open(os.path.join(뿌, "이력판정.json"), encoding="utf-8")), "_raw/이력판정.json"
            except ValueError:
                j = None
        if j is None and 뿌:
            for 이름, 키 in (("dart_앵커시계열.json", "해"), ("앵커_시계열.json", "표")):
                p = os.path.join(뿌, 이름)
                if os.path.exists(p):
                    try:
                        a = json.load(io.open(p, encoding="utf-8"))
                    except ValueError:
                        continue
                    n = len(a.get(키) or [])
                    return n, None, "정기 앵커 %d해(%s — 이력판정.json 없음)" % (n, 이름), 0, "_raw/" + 이름
            return None, None, None, 0, None
    if not isinstance(j, dict):
        return None, None, None, 0, None
    원 = {}
    for x in j.get("감사연간") or []:
        원[x.get("원천종류") or "?"] = 원.get(x.get("원천종류") or "?", 0) + 1
    글 = " · ".join("%s %d" % (k, v) for k, v in 원.items()) or "없음"
    return j.get("해수"), j.get("경로"), 글, len(j.get("참고이력") or []), 출


def _금융부문(가정, 가정경로, 문):
    """⑦ 금융 부문 비중. 가정 곁 `_raw/원천_조립.json` 의 `금융부문`(sec_원천 이 기준일 열 부문 자산 · 차원 차입 가운데 이름이 금융 꼴인 멤버를 적는다).
    금융 부문 자산 ÷ 자산총계가 `금융부문자산몫` 이상이거나 금융 부문 차입 ÷ 13번 차입 합이 `금융부문차입몫` 이상이면 걸림. 재료가 없으면 None
    (국내 조립 · 금융 멤버 없는 회사는 이 항목이 없다)."""
    if not 가정경로:
        return None
    try:
        조 = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "원천_조립.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None
    금 = 조.get("금융부문") if isinstance(조, dict) else None
    if not isinstance(금, dict):
        return None
    자 = {k: v for k, v in (금.get("자산") or {}).items() if _수(v)}
    차 = {k: v for k, v in (금.get("차입") or {}).items() if _수(v)}
    자총, 차총 = 금.get("자산총계"), 금.get("차입총계")
    자몫 = (sum(자.values()) / 자총) if (자 and _수(자총) and 자총 > 0) else None
    차몫 = (sum(차.values()) / 차총) if (차 and _수(차총) and 차총 > 0) else None
    자문, 차문 = 문.get("금융부문자산몫"), 문.get("금융부문차입몫")
    걸 = bool((_수(자몫) and _수(자문) and 자몫 >= 자문) or (_수(차몫) and _수(차문) and 차몫 >= 차문))
    배율 = float((가정.get("메타") or {}).get("환산배율") or 1) or 1.0

    def 금액(v):
        return "{:,.0f}".format(v / 배율)
    글 = ("금융 부문 비중: 기준일 %s 금융 부문 자산 %s(%s)%s · 차입 %s(%s)%s. 문턱 자산 %s · 차입 %s(원천_조립 금융부문)"
         % (금.get("날") or "?", 금액(sum(자.values())) if 자 else "?", " · ".join(m.split(":")[-1] for m in 자) or "없음",
            (", 자산총계 %s 의 %s" % (금액(자총), _퍼(자몫, 1))) if _수(자몫) else "",
            금액(sum(차.values())) if 차 else "?", " · ".join(m.split(":")[-1] for m in 차) or "없음",
            (", 13번 차입 합 %s 의 %s" % (금액(차총), _퍼(차몫, 1))) if _수(차몫) else "",
            _퍼(자문), _퍼(차문)))
    낸 = {"이름": "금융부문", "걸림": 걸, "자산몫": 자몫, "차입몫": 차몫, "자산": 자, "차입": 차, "자산총계": 자총, "차입총계": 차총,
          "문턱": {"자산": 자문, "차입": 차문}, "날": 금.get("날"), "글": 글}
    비 = _금융비대칭(가정, 금)
    if 비:
        낸["비대칭"] = 비
    return 낸


def _원천문턱(키, 기본):
    """`sec_원천문턱.json` 의 「키」.값 첫 수(금융 비대칭 문턱은 원천 조립 문턱과 한 곳에 둔다). 없거나 꼴이 틀리면 기본값."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sec_원천문턱.json"), encoding="utf-8"))
        v = (d.get(키) or {}).get("값")
        v = v[0] if isinstance(v, list) and v else v
        return float(v) if _수(v) else 기본
    except Exception:                                        # noqa: BLE001: 없으면 기본값
        return 기본


def _표면합(줄들):
    """표면 줄 금액 합. 같은 개념에 차원 없는 줄이 있으면 그 개념의 차원 줄은 더하지 않는다(합계 줄과 내역 줄을 두 번 세지 않게)."""
    총 = {z.get("개념") for z in 줄들 if isinstance(z, dict) and not z.get("차원")}
    return sum(float(z["값"]) for z in 줄들 if isinstance(z, dict) and _수(z.get("값")) and (not z.get("차원") or z.get("개념") not in 총))


def _금융비대칭(가정, 금):
    """금융 차입 · 금융채권 비대칭(2026-12-07 미국시험 13회 새 3, CAT · DE). 원천_조립 `금융부문` 의 `금융채권` · `표면차입`(sec_원천 이 기준일 열 표면 줄에서
    적는다)과 가정 13번 기준일 열의 분류로 잰다.
      · 금융 차입 가운데 이자부부채에 든 몫: 부문 축 금융 차입(`차입`)이 있으면 (이자부부채 합 − (표면 차입 합 − 금융 차입)) ÷ 금융 차입,
        없으면 이자부부채 합 ÷ 표면 차입 합(0 ~ 1)
      · 금융채권 가운데 브리지에 든 몫: 1 − (명시적 제외 자산 행 합 + 자산 행 합이 자산총계에 모자란 금액, 금융채권 합이 상한) ÷ 금융채권 합
    앞 몫 − 뒤 몫이 문턱(sec_원천문턱.json 금융비대칭몫) 이상이면 걸림. 금융채권을 모델 밖 · 명시적 제외로 두고 금융 차입만 이자부부채에 남긴 길이다.
    재료가 없으면 None. 분류 · 짝 처리는 정하지 않는다."""
    채, 차줄 = 금.get("금융채권"), 금.get("표면차입")
    if not isinstance(채, list) or not isinstance(차줄, list):
        return None
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        from 엔진.읽개 import 축내기, _기준일값                 # noqa: PLC0415
        축 = 축내기(가정)
    except Exception:                                        # noqa: BLE001: 엔진을 못 읽으면 이 항목을 건너뛴다
        return None
    배율 = float((가정.get("메타") or {}).get("환산배율") or 1) or 1.0
    R = _표면합(채) / 배율
    S = _표면합(차줄) / 배율
    if R <= 0 or S <= 0:
        return None

    def 갈래(r):
        L = noa.계정분류(가정, r)
        if L:
            return L
        for G, 지도 in noa.분류고정.items():
            if r in 지도:
                return G
        return "운전자본" if r in noa.구번고정 else ""

    def 값(r):
        try:
            v = _기준일값(가정, r, 축)
        except Exception:                                    # noqa: BLE001
            return 0.0
        return float(v) if _수(v) else 0.0
    원 = 가정.get("원천") or {}
    자행 = [r for r in list(range(7, 16)) + list(range(17, 32)) if "%d" % r in 원]
    부행 = [r for r in list(range(34, 44)) + list(range(45, 54)) + [110, 111] if "%d" % r in 원]
    이자 = sum(값(r) for r in 부행 if 갈래(r).startswith("이자부부채"))
    허 = _원천문턱("금융비대칭허용", 0.05)
    자총 = 값(33) if "33" in 원 else (float(금.get("자산총계") or 0) / 배율)
    모자람 = max(0.0, 자총 - sum(값(r) for r in 자행)) if 자총 else 0.0
    # 금융채권 줄마다 기준일 값이 같은 자산 행(그 행 분류로 브리지 안 · 밖)을 찾는다. 합 하나로 넣은 행도 본다. 같은 행이 없으면 자산 행 합이 자산총계에
    # 모자란 금액 안이면 행 밖으로, 그것도 아니면 가리지 못함(브리지 안으로 센다. 경보를 세우지 않는 쪽)
    짝 = {}
    for z in 채:
        if isinstance(z, dict) and _수(z.get("값")) and z["값"] > 0 and (not z.get("차원") or z.get("개념") not in {y.get("개념") for y in 채 if isinstance(y, dict) and not y.get("차원")}):
            짝[z.get("이름") or z.get("개념")] = float(z["값"]) / 배율

    def 맞는행(c):
        return next((r for r in 자행 if abs(값(r) - c) <= max(허 * c, 1.0)), None)
    밖채, 제외자산, 남모 = 0.0, 0.0, 모자람
    합행 = 맞는행(R) if len(짝) > 1 else None
    for _이름, c in (짝.items() if 합행 is None else [("합", R)]):
        r = 합행 if 합행 is not None else 맞는행(c)
        if r is not None:
            if 갈래(r).startswith("명시적 제외"):
                밖채 += c
                제외자산 += c
        elif 남모 >= c * (1 - 허):
            밖채 += c
            남모 -= c
    채몫 = max(0.0, 1.0 - 밖채 / R)
    금차 = sum(v for v in (금.get("차입") or {}).values() if _수(v)) / 배율
    if 금차 > 0:
        차몫 = max(0.0, min(1.0, (이자 - max(0.0, S - 금차)) / 금차))
        기준 = "부문 축 금융 차입 %s" % "{:,.0f}".format(금차)
    else:
        차몫 = max(0.0, min(1.0, 이자 / S))
        기준 = "표면 차입 줄 합 %s(부문 축 차입 없음)" % "{:,.0f}".format(S)
    문 = _원천문턱("금융비대칭몫", 0.3)
    걸 = (차몫 - 채몫) >= 문
    글 = ("금융 비대칭: 기준일 이자부부채 %s 가 %s 의 %s 를 품고, 금융채권 %s 가운데 브리지에 든 몫은 %s(명시적 제외 행에 든 금융채권 %s · 행 밖으로 본 금융채권 %s, 자산 행 합이 "
         "자산총계에 모자란 금액 %s). 차이 %s, 문턱 %s(sec_원천문턱.json 금융비대칭몫)"
         % ("{:,.0f}".format(이자), 기준, _퍼(차몫), "{:,.0f}".format(R), _퍼(채몫), "{:,.0f}".format(제외자산), "{:,.0f}".format(밖채 - 제외자산), "{:,.0f}".format(모자람),
            _퍼(차몫 - 채몫), _퍼(문)))
    return {"걸림": bool(걸), "차입몫": 차몫, "채권몫": 채몫, "이자부부채": 이자, "금융채권": R, "표면차입": S, "금융차입": 금차 or None,
            "제외금융채권": 제외자산, "밖금융채권": 밖채 - 제외자산, "자산모자람": 모자람, "문턱": 문, "글": 글}


def 재기(가정, 가정경로=None, 연장=True, 문턱=None, 이력=None):
    """→ 산출 dict(쓰지 않는다). `이력` — 「이력판정/1」 dict 를 직접 줄 때(시험) · 없으면 가정 곁 `_raw/이력판정.json` → 정기 앵커."""
    import dcf엔진 as E                                         # noqa: PLC0415
    from 엔진.부수 import 영구비중문턱                            # noqa: PLC0415
    from 엔진 import wacc as _w                                # noqa: PLC0415
    import importlib                                          # noqa: PLC0415
    민 = importlib.import_module("엔진.민감도")
    문 = dict(문턱읽기(), **(문턱 or {}))
    R = _조용히(E.계산, copy.deepcopy(가정), "기준")
    S, D = R["요약"], R["2.DCF"]
    배율 = float((가정.get("메타") or {}).get("환산배율") or 1)
    _T = "%s" % ((가정.get("메타") or {}).get("평가기준일") or "")
    종가말 = ("평가기준일 %d년 %d월 %d일 종가" % (int(_T[:4]), int(_T[5:7]), int(_T[8:10]))) if len(_T) >= 10 and _T[:4].isdigit() else "평가기준일 종가"   # 1.1.12 — ⑫ 날짜 있는 종가
    try:
        시총 = _w._시가총액(가정)
    except Exception:                                          # noqa: BLE001
        시총 = None
    종가 = 민.종가(가정)
    순차입 = sum((D.get(k) or 0.0) for k in ("61", "62", "63", "64")) - (D.get("60") or 0.0) - (D.get("59") or 0.0)
    if _수(D.get("165")):                                     # 날짜 둘 — 시가총액(T)에 이미 든 (F, T] 자본거래 현금(증자 유입 + · 취득 · 배당 −)을 순차입에서도 T 로 옮긴다
        순차입 = 순차입 - D["165"]                             # 2번 165 = 13번 131 − 132 − 133. 그 사이 영업 현금흐름은 옮기지 않는다(공시 없음 — 근사)
    열, 매출 = _마지막연(가정)
    영업 = ((가정.get("원천") or {}).get("66") or {}).get(열) if 열 else None
    영업 = 영업 if _수(영업) else None
    EV = (시총 + 순차입) if _수(시총) else None
    시총배 = (시총 / 매출) if (_수(시총) and _수(매출) and 매출 > 0) else None
    EV배 = (EV / 매출) if (_수(EV) and _수(매출) and 매출 > 0) else None
    동종배, 동종수 = _동종EV매출(가정, 가정경로)
    영몫, 영문 = S.get("영구가치비중"), 영구비중문턱(S.get("예측기간길이합"))
    마진, 마진해, 마진출처 = _마지막영업이익률(가정, 가정경로)
    계몫, 계이름 = _계약매출(가정, 열, 매출, 문.get("계약매출낱말") or [])
    기존 = ("%s" % (((가정.get("관측") or {}).get("기존제품매출")) or "")).strip()
    역 = _역산(가정, 종가)
    항목 = []

    # ① 매출배수
    배 = EV배 if _수(EV배) else 시총배
    배이름 = "EV ÷ 매출" if _수(EV배) else "시가총액 ÷ 매출"
    if not _수(배):
        항목.append({"이름": "매출배수", "걸림": None, "값": None, "문턱": 문["매출배수"],
                   "글": "매출배수 — 재료 없음(종가 · 주식수 · 직전 회계연도 매출 가운데 빈 것이 있다)"})
    else:
        상대 = (_수(동종배) and 동종배 > 0 and 배 >= 문["동종배수배"] * 동종배)
        분자 = EV if _수(EV) else 시총
        이배 = (분자 / 영업) if (_수(영업) and 영업 > 0) else None          # 이익배수 — 적자면 None(이익이 값을 설명하지 못한다)
        이익설명 = 이배 is not None and 이배 < 문["이익배수"]
        걸 = (배 >= 문["매출배수"] or 상대) and not 이익설명
        강함 = 배 >= 문["매출배수강함"] and (이배 is None or 이배 >= 2 * 문["이익배수"])
        항목.append({"이름": "매출배수", "걸림": bool(걸), "값": 배, "문턱": 문["매출배수"], "강함": bool(강함),
                   "동종중앙값": 동종배, "동종수": 동종수, "이익배수": 이배, "이익배수문턱": 문["이익배수"],
                   "글": "%s %s(%s 매출 기준)%s · 영업이익 대비 %s — 문턱 %s%s(영업이익 대비 %s 미만이면 걸지 않는다)" % (
                       배이름, _배(배), 열 or "—", (" · 동종 중앙값 %s(%s곳)" % (_배(동종배), 동종수)) if _수(동종배) else "",
                       _배(이배) if _수(이배) else "적자", _배(문["매출배수"]), (" 또는 동종의 %.0f배" % 문["동종배수배"]) if _수(동종배) else "",
                       _배(문["이익배수"]))})
    # ② 영구 몫
    if not _수(영몫):
        항목.append({"이름": "영구몫", "걸림": None, "값": None, "문턱": 영문, "글": "영구 몫 — 엔진 결과에 영구가치 비중이 없다"})
    else:
        항목.append({"이름": "영구몫", "걸림": 영몫 > 영문, "값": 영몫, "문턱": 영문,
                   "글": "영업가치 가운데 Terminal Value 몫 %s — 문턱 %s(예측 %.1f년)" % (_퍼(영몫), _퍼(영문), S.get("예측기간길이합") or 0)})
    # ③ 이익 기반
    if not _수(마진):
        항목.append({"이름": "이익기반", "걸림": None, "값": None, "문턱": 0.0, "글": "이익 기반 — 관측 영업이익률 재료 없음"})
    else:
        항목.append({"이름": "이익기반", "걸림": 마진 <= 0, "값": 마진, "문턱": 0.0, "해": 마진해, "출처": 마진출처,
                   "글": "직전 관측(%s) 영업이익률 %s%s" % (마진해 or "—", _퍼(마진, 1), " — 적자" if 마진 <= 0 else "")})
    # ④ 파이프라인
    파걸 = (기존 == "아니오") or (_수(계몫) and 계몫 >= 문["계약매출몫"])
    항목.append({"이름": "파이프라인", "걸림": bool(파걸), "값": 계몫, "문턱": 문["계약매출몫"], "구분": 계이름, "기존제품매출": 기존 or None,
               "글": "계약 매출(이름: %s) 몫 %s%s — 문턱 %s" % (" · ".join(계이름) or "없음", _퍼(계몫), " · 관측.기존제품매출 = 아니오" if 기존 == "아니오" else "",
                                                     _퍼(문["계약매출몫"]))})
    # ⑤ 역산
    if 역.get("까닭") in ("재료없음", "계산실패"):
        항목.append({"이름": "역산", "걸림": None, "값": None, "문턱": 문["역산성장"], "글": "역산 — %s" % 역.get("결과")})
    elif _수(역.get("CAGR")):
        걸 = 역["CAGR"] >= 문["역산성장"] or bool(역.get("비고"))
        항목.append({"이름": "역산", "걸림": 걸, "값": 역["CAGR"], "문턱": 문["역산성장"], "비고": 역.get("비고"),
                   "글": "%s를 맞추는 예측기간 매출 연평균 증가율 %s — 문턱 %s%s" % (종가말, _퍼(역["CAGR"], 1), _퍼(문["역산성장"]),
                                                                    (" · " + 역["비고"]) if 역.get("비고") else "")})
    else:
        항목.append({"이름": "역산", "걸림": True, "값": None, "문턱": 문["역산성장"], "결과": 역.get("결과"),
                   "글": "%s는 예측기간 매출 증가율을 바꿔서는 닿지 않습니다(%s)" % (종가말, 역.get("결과") or "풀이 없음")})

    # ⑥ 이력(2026-10-25 Y2)
    해수, 이경로, 이원천, 참고수, 이출처 = _이력(가정경로, 이력)
    if not _수(해수):
        항목.append({"이름": "이력", "걸림": None, "값": None, "문턱": 문["이력해수"],
                   "글": "이력 — 재료 없음(`_raw/이력판정.json` · 정기 앵커 모두 없다 — `이력판정.py` 를 먼저)"})
    else:
        이걸 = 해수 < 문["이력해수"]
        항목.append({"이름": "이력", "걸림": bool(이걸), "값": 해수, "문턱": 문["이력해수"], "강함": bool(해수 <= 문["이력해수강함"]),
                   "경로": 이경로, "원천": 이원천, "참고이력수": 참고수, "출처": 이출처,
                   "글": "감사받은 연간 재무 %d해(%s)%s%s — 문턱 %d해" % (
                       해수, 이원천, (" · 경로 " + 이경로) if 이경로 else "", (" · 참고 이력 %d개 기간(산정 밖)" % 참고수) if 참고수 else "",
                       문["이력해수"])})

    # ⑦ 금융 부문 비중(2026-12-06 미국시험 12회 새 2, CAT): 캡티브 금융 자회사를 둔 연결사는 금융채권 · 금융 차입이 연결 재무상태표에 섞인다.
    #   판정(경보 걸림 수)에는 넣지 않고 따로 신호(경보)로 묻는다. 금융 부문을 따로 평가할지(SOTP) · 소비처는 사람이 정한다
    금융 = _금융부문(가정, 가정경로, 문)
    걸린 = [x for x in 항목 if x["걸림"]]
    강함 = any(x.get("강함") for x in 항목 if x["이름"] == "매출배수") or any(x.get("강함") and x["걸림"] for x in 항목 if x["이름"] == "이력")
    재료없음 = all(x["걸림"] is None for x in 항목 if x["이름"] in ("매출배수", "영구몫"))
    if 재료없음:
        판정 = "재료 부족"
    elif 강함 or len(걸린) >= int(문["경보걸림수"]):
        판정 = "경보"
    elif 걸린:
        판정 = "주의"
    else:
        판정 = "없음"
    민감 = _민감도(가정) if 판정 == "경보" else None
    대응 = {}
    if 판정 == "경보":
        대응["연장"] = _연장(가정, 문["연장연수"]) if 연장 else {"연수": 문["연장연수"], "계산": "안 함(--연장없이)",
                                                                 "명령": "python 스크립트/연장.py <가정.json> --연수 8,9,10 --낼 _raw/연장"}
        대응["대조"] = [{"이름": "역산", "결과": 역},
                      {"이름": "배수 대조(EV ÷ 매출)", "동종중앙값": 동종배, "동종수": 동종수,
                       "명령": "python 스크립트/대안평가.py <가정.json> --표본 핵심", "뜻": "대안 평가 — DCF 값과 나란히, 결론은 사람이"}]
        대응["키트밖"] = ["파이프라인 확률 가중(임상 · 허가 단계별 성공 확률을 곱한 현금흐름) — 키트에 없는 방법이라 사람이 확인한다",
                       "상업화 시점 · 시장 규모의 외부 자료(허가 일정 · 경쟁 제품) — 근거 칸에 출처와 함께"]
        if any(x["걸림"] for x in 항목 if x["이름"] == "이력"):
            # 2026-10-25 Y3 — 도착점형이 키트에 생겼다(종전 「아직 키트에 없다」 문장을 바꿨다)
            대응["젊은회사"] = {"뜻": "젊은 회사 경로 — 사업 단위마다 도착 매출(시장 규모 × 점유율) · 목표 마진 · 두 구간 회전율을 가정 파일의 "
                                     "`도착점` 블록에 적고 엔진 칸으로 옮긴다(9절 설계 Y3). 도착점이 요구하는 성장 · 점유율 · 마진 · 한계 ROIC 는 패널 분위로 "
                                     "검사하고, 실패확률은 관측 표에서 온 값일 때만 확률 가중 대조를 낸다",
                              "명령": ["python 스크립트/도착점짓기.py <가정.json>", "python 스크립트/도착점가드.py <가정.json>",
                                     "python 스크립트/확률가중.py <가정.json>"],
                              "템플릿": "가정_템플릿_도착점형.json"}
        if 민감:
            대응["민감도"] = 민감
    재료 = {"매출열": 열, "매출": 매출, "시가총액": 시총, "순차입": 순차입, "EV": EV, "시총매출배수": 시총배, "EV매출배수": EV배,
          "동종EV매출중앙값": 동종배, "동종수": 동종수, "종가": 종가, "직전영업이익": 영업, "영구가치비중": 영몫, "영구비중문턱": 영문,
          "예측기간길이합": S.get("예측기간길이합"), "마지막영업이익률": 마진, "마지막영업이익률해": 마진해, "계약매출몫": 계몫,
          "계약매출구분": 계이름, "기존제품매출": 기존 or None, "역산": 역, "주당가치": S.get("주당가치"), "환산배율": 배율,
          "이력해수": 해수, "이력경로": 이경로, "이력원천": 이원천, "참고이력수": 참고수, "이력출처": 이출처,
          "주당단위": (가정.get("메타") or {}).get("주당단위") or ""}
    낸 = {"형식": 형식, "만든날": datetime.date.today().isoformat(), "평가기준일": (가정.get("메타") or {}).get("평가기준일"),
         "판정": 판정, "걸린수": len(걸린), "항목": 항목, "재료": 재료, "대응": 대응, "문턱": 문,
         "가정해시": hashlib.sha256(json.dumps(가정, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]}
    if (S.get("이월연수") or 0) > 0:                          # 2026-10-25 날짜 둘 — 시가 · 종가 · 역산은 평가기준일(T), 순차입 · 매출 · 영업이익은 재무기준일(F)
        낸["재무기준일"] = S.get("재무기준일") or (가정.get("메타") or {}).get("재무기준일")
        재료["날짜"] = "시가총액 · 종가 · 역산 = 평가기준일 %s · 순차입 · 매출 · 영업이익 = 재무기준일 %s" % (낸["평가기준일"], 낸["재무기준일"])
    if 금융:
        낸["금융부문"] = 금융
    낸["고지글"] = 고지글(낸)
    낸["신호"] = 신호(낸)
    return 낸


def 고지글(낸):
    """사람이 읽는 고지 문장(사실만 · 권유어 없음 · 「이 가정들에서 계산한 주당가치」). 경보가 아니면 빈 목록.
    같은 사실은 장부 키(「파일:DCF적합성:…」)로도 부른다."""
    if 낸.get("판정") != "경보":
        return []
    재, 대 = 낸["재료"], 낸.get("대응") or {}
    단 = 재.get("주당단위") or ""
    _T = "%s" % (낸.get("평가기준일") or "")
    종가말 = ("평가기준일 %d년 %d월 %d일 종가" % (int(_T[:4]), int(_T[5:7]), int(_T[8:10]))) if len(_T) >= 10 and _T[:4].isdigit() else "평가기준일 종가"   # 1.1.12 — ⑫
    문 = ["이 회사는 현금흐름할인법으로 가치를 평가하기 어려운 회사입니다. 아래 사실 때문입니다."]
    배 = 재.get("EV매출배수") if _수(재.get("EV매출배수")) else 재.get("시총매출배수")
    if _수(배):
        문.append("평가기준일 기업가치는 직전 회계연도 매출의 %s%s." % (_입니다(_배글(배)), ("(동종 중앙값 %s)" % _배글(재["동종EV매출중앙값"])) if _수(재.get("동종EV매출중앙값")) else ""))
    if _수(재.get("영구가치비중")) and 재["영구가치비중"] > (재.get("영구비중문턱") or 1):
        문.append("영업가치 가운데 %s는 예측기간 뒤의 가치(Terminal Value)입니다." % _퍼(재["영구가치비중"]))
    if 재.get("계약매출구분") and _수(재.get("계약매출몫")) and 재["계약매출몫"] > 0:
        문.append("직전 회계연도 매출의 %s는 기술이전 · 로열티 같은 계약 매출입니다." % _퍼(재["계약매출몫"]))
    if _수(재.get("마지막영업이익률")) and 재["마지막영업이익률"] <= 0:
        문.append("직전 회계연도 영업이익률은 %s." % _입니다(_퍼(재["마지막영업이익률"], 1)))
    if _수(재.get("이력해수")) and 재["이력해수"] < ((낸.get("문턱") or {}).get("이력해수") or 3):
        문.append("감사받은 연간 재무제표는 %d개 연도뿐입니다(%s)." % (재["이력해수"], 재.get("이력원천") or "—"))
    if 재.get("참고이력수"):
        문.append("감사받지 않은 부문 재무 %d개 기간은 참고로만 싣고 관측 범위 산정에서 뺐습니다." % 재["참고이력수"])
    역 = 재.get("역산") or {}
    if _수(역.get("CAGR")):
        문.append("%s에 맞추려면 예측기간 매출이 해마다 %s씩 늘어야 합니다." % (종가말, _퍼(역["CAGR"], 1)))
    elif 역.get("결과") and 역.get("까닭") not in ("재료없음", "계산실패"):
        문.append("%s는 예측기간의 매출 성장만으로는 설명되지 않습니다." % 종가말)
    민 = 대.get("민감도")
    if 민:
        문.append("%s 가정을 민감도 표의 범위 끝까지 바꾸면 주당가치는 %s에서 %s 사이로 달라집니다." % (민["이름"], _주(민["하"], 단), _주(민["상"], 단)))
    연 = 대.get("연장") or {}
    if _수(연.get("주당")):
        문.append("예측기간을 %d년으로 늘려 대조로 계산한 주당가치는 %s(평가 결과에는 쓰지 않았습니다)." % (연["연수"], _입니다(_주(연["주당"], 단))))
    문.append("따라서 이 평가의 주당가치는 위 가정에서 계산한 값이며, 몇몇 가정에 따라 크게 달라집니다.")
    return 문


def 신호(낸):
    """신호파일 꼴(자체검사 51 · 모순장부가 읽는다)."""
    걸 = [x for x in 낸["항목"] if x["걸림"]]
    금 = 낸.get("금융부문") or {}
    # ⑦ 금융 부문 비중(2026-12-06 미국시험 12회 새 2). 판정과 따로 경보로 싣는다(자체검사 51 · 검토의견.R-167 로 닫는다)
    금신 = [{"출처": "DCF적합성", "종류": "금융 부문 비중", "대상": "회사", "값": 금.get("자산몫") if _수(금.get("자산몫")) else 금.get("차입몫"),
            "문턱": 금.get("문턱"), "등급": "경보",
            "글": "%s. 금융 자회사의 채권과 차입이 연결 재무상태표에 섞여 있습니다. 금융 부문을 사업 부문과 따로 평가할지(SOTP, 금융 부문은 장부 · 배당 할인 따위)와 "
                  "금융채권 · 금융 차입의 13번 행 · 소비처를 정하고, 정한 방식과 까닭을 근거 칸에 적습니다(분류 · 평가 방식은 사람 몫)" % 금.get("글", "")}] if 금.get("걸림") else []
    # 금융 차입 · 금융채권 비대칭(2026-12-07 미국시험 13회 새 3). 금융채권은 모델 밖 · 명시적 제외인데 금융 차입은 이자부부채에 남은 길(판정 밖 경보, R-167)
    비 = 금.get("비대칭") or {}
    if 비.get("걸림"):
        금신.append({"출처": "DCF적합성", "종류": "금융 차입 · 금융채권 비대칭", "대상": "회사", "값": 비.get("차입몫", 0) - 비.get("채권몫", 0), "문턱": 비.get("문턱"),
                   "등급": "경보",
                   "글": "%s. 금융채권은 브리지 밖인데 금융 차입은 이자부부채로 주주가치에서 빠집니다. 금융채권과 금융 차입을 짝으로 함께 빼거나 함께 넣고, "
                         "정한 방식과 까닭을 근거 칸에 적습니다(분류 · 짝 처리는 사람 몫)" % 비.get("글", "")})
    if 낸["판정"] == "경보":
        return [{"출처": "DCF적합성", "종류": "DCF 적합성 경보", "대상": "회사", "값": len(걸), "문턱": 낸["문턱"].get("경보걸림수"),
                 "글": "DCF 적합성 경보 — %s. 예측기간 연장 대조 · 역산 · 배수 대조를 보고 레터 결론 · 3분 레터에 고지 문단이 선다"
                       % " · ".join(x["글"] for x in 걸), "등급": "경보"}] + 금신
    return [{"출처": "DCF적합성", "종류": "DCF 적합성 — %s" % x["이름"], "대상": "회사", "값": x.get("값"), "문턱": x.get("문턱"),
             "글": x["글"], "등급": "참고"} for x in 걸] + 금신


def 표글(낸):
    L = ["DCF 적합성 — 판정 %s(걸린 항목 %d)" % (낸["판정"], 낸["걸린수"])]
    for x in 낸["항목"]:
        표 = {True: "걸림", False: "  · ", None: "재료"}[x["걸림"]]
        L.append("  %-4s %-6s %s" % (표, x["이름"], x["글"]))
    금 = 낸.get("금융부문")
    if 금:
        L.append("  %-4s %-6s %s(판정 밖 · 따로 경보)" % ("걸림" if 금.get("걸림") else "  · ", 금["이름"], 금["글"]))
        if 금.get("비대칭"):
            L.append("  %-4s %-6s %s(판정 밖 · 따로 경보)" % ("걸림" if 금["비대칭"].get("걸림") else "  · ", "금융비대칭", 금["비대칭"]["글"]))
    연 = (낸.get("대응") or {}).get("연장")
    if 연:
        if _수(연.get("주당")):
            L.append("  연장 대조 — %d년: 기준 주당 %s(밑 %d년 %s · 전후 %s) · 영구 몫 %s" % (
                연["연수"], _주(연["주당"]), 연.get("밑연수") or 0, _주(연.get("밑주당")), _퍼(연.get("전후차"), 1), _퍼(연.get("영구몫"))))
        elif 연.get("오류"):
            L.append("  연장 대조 — 계산 못 함: %s" % 연["오류"][:160])
    for s in 낸.get("고지글") or []:
        L.append("  ▸ " + s)
    return "\n".join(L)


def 쓰기(낸, 가정경로, 곳=None):
    곳 = 곳 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "DCF적합성.json")
    os.makedirs(os.path.dirname(곳), exist_ok=True)
    with io.open(곳, "w", encoding="utf-8") as f:
        json.dump(낸, f, ensure_ascii=False, indent=1)
    return 곳


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(allow_abbrev=False, description="DCF 적합성 — 값이 가정 몇 개에 매달리는 회사를 가려 독자에게 알린다")
    ap.add_argument("가정")
    ap.add_argument("--낼", default=None)
    ap.add_argument("--연장없이", action="store_true", help="경보여도 연장 대조를 계산하지 않는다")
    a = ap.parse_args(argv)
    if not os.path.exists(a.가정):
        print("가정 파일이 없다: %s" % a.가정)
        return 입력오류
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except ValueError as e:
        print("가정 JSON 파손 — %s" % e)
        return 입력오류
    try:
        낸 = 재기(가정, a.가정, 연장=not a.연장없이)          # 이력은 가정 곁 _raw/이력판정.json → 정기 앵커
    except Exception as e:                                     # noqa: BLE001
        print("엔진을 돌리지 못했다 — %s" % e)
        return 입력오류
    print("→ %s" % 쓰기(낸, a.가정, a.낼))
    print(표글(낸))
    return 발견 if 낸["판정"] == "경보" else 통과


if __name__ == "__main__":
    sys.exit(main())
