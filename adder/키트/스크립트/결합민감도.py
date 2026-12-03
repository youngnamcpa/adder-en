# -*- coding: utf-8 -*-
"""결합민감도 — 손잡이 여럿을 **근거 범위 안에서 함께** 흔들어 주당가치의 분포 · 분산 분해(주효과 · 상호작용) · 쌍 상호작용을 낸다 (2026-10-23 · 통계 기법 12).

    python 스크립트/결합민감도.py 가정.json                 # 거친 바퀴 한 표의 범위 있는 손잡이 전부 · 300판 → _raw/결합민감도.json
    python 스크립트/결합민감도.py 가정.json --판 600 --씨앗 7 --상위 8

왜 — 거친 바퀴(토네이도)는 **하나씩, 나머지 고정**이다. 손잡이가 서로 물려 있으면(가동률 × 수율 · 단가 × 원가 비율 · 성장 × 재투자) 하나씩 잰 폭의 합이 함께 흔든 폭과
  다르다 — 그 차가 「유기적 연동」의 크기다. 무디스(「Deep-learning the cash flow model」 2020)는 보험 부채 현금흐름 모형의 대리 함수를 학습해 수십억 시나리오를 돌렸다.
  우리 엔진은 한 판이 수십 ms 라 대리 함수가 필요 없다 — **엔진 자체를 수백 판 돌려** 같은 질문(여러 변수가 함께 움직일 때 결과의 분포와 어느 변수 · 어느 쌍이 분산을 만드나)에 답한다.
무엇 —
  표본   손잡이마다 근거 범위 양 끝(거친 바퀴 한 표 `하오프셋` · `상오프셋` — 범위 없는 손잡이는 뺀다 · `--참고폭` 이면 ±10% 참고 폭으로 넣는다) 안에서 균등 추출(라틴 하이퍼큐브)한
         조합 N 판을 엔진으로 돈다(손잡이는 `민감도.움직이기` 로 차례로 민다 — 거친 바퀴와 같은 식). 균등 추출은 확률 주장이 아니다 — 「범위 안 어디든 같은 무게」라는 가정일 뿐
  분포   주당가치의 분위(5 · 25 · 50 · 75 · 95) · 기준 주당가치 대비 위치 · 비대칭(중앙값 − 기준)
  분해   표준화 손잡이에 주당가치 변화율을 선형 회귀 → 주효과 R² · **상호작용 · 비선형 몫 = 1 − R²** · 손잡이별 몫(표준화 계수² ÷ 합) · 상위 손잡이끼리의 곱항을 더한 회귀로 **쌍 상호작용** 순위
  대조   하나씩 잰 폭(토네이도 — 한 표의 최대변화 합)과 함께 흔든 폭(5~95 분위 폭)의 비 — 1 에서 멀수록 연동이 크다
신호(값을 정하지 않는다) — 상호작용 · 비선형 몫 ≥ 20%(참고 — 토네이도가 못 보는 몫) · 결합 분포의 5% 분위가 0 이하(참고 — 범위 조합 안에 주주가치 0 이 든다) ·
  주효과 1위 쌍의 상호작용이 주효과의 20% 넘음(참고 — 둘을 같이 적어야 하는 축) · 엔진 실패 판 비율 > 10%(경보) · 손잡이 없음(참고).
2026-10-23 밤 기본값(연구/레터워크북_최적화_20261023/03 4-3 · 4-4) —
  · **WACC · 영구성장률을 근거 범위로 넣는다.** WACC = 가정 「자본비용.대안」(없으면 레터부록 — 2026-10-24 W12 · `자본비용옮기기.읽기`) 사양의 예측기간 WACC(채택 사양과의 차)의 최저~최고(또는 Narrative.동인.표의 「대안:」
    두 값), g = [0%, 2%](2026-10-24 결정 — 영구성장률 근거 범위 · `g범위` · 위 끝은 영구기간 WACC − 1%p 아래 · 영구기간 무위험이자율(상한)도 넘지 않는다) —
    지금 g 가 그 범위 밖이면 범위는 그대로 두고 알림(가정을 바꾸지 않는다).
    종전에는 둘 다 「축 아님」이라 한 회사도 안 들어가 결합 분포가 할인율 불확실성을 뺀 폭이었다
  · 참고폭은 손잡이 꼴로 가른다 — 배율(수준 · 금액) ±10% · 가산 · 누적(증가율 · 비율 · 마진) ±1%p(손잡이가 폭을 적었으면 그 폭). 종전 ±0.1 일률은 증가율 칸에
    ±10%p 를 줘 분포가 터졌다(P5~P95 가 기준의 0.2~2.5배). 참고폭 분포는 `참고폭분포` 에 따로 두고, 위의 분포 · 표본주당은 근거 범위 손잡이만이다
  · 판 수 = max(300, 25 × 손잡이 수) — 쌍 상호작용 회귀의 표본(McKay · Beckman · Conover 1979 LHS · 손잡이당 25판)
  · 쌍 상호작용 신호는 **절대 몫**도 본다 — 곱항의 분산 몫 ≥ 1% 그리고 두 손잡이 가운데 하나의 주효과 분산 몫 ≥ 5%(주효과 대비 20% 만 보면 0.001% 손잡이끼리의 비율이 떴다)
2026-10-25 레터 재구성 R3 — **시나리오가 가른 가정 · 지렛대를 손잡이로 넣는다.** 종전 손잡이는 거친 바퀴 한 표(판단 칸 범위)와 WACC · g 뿐이라 시나리오 driver(매출
    동인 · 원가율)가 빠져, 결론이 매출 동인을 「값을 가르는 가정」 이라 하는데 결합 분포는 회전일수 · 상각률 · g 로만 흔들렸다(회차 20261024 MO · NVDA). 이제
    · 시나리오가 가른 가정 묶음(`장부.폭포묶음`)마다 손잡이 하나 — 범위 = 비관 ~ 낙관 시나리오 값(보간 t ∈ [−1, 1] · `시나리오귀속.시나리오보간` — 열마다 선형,
      다른 손잡이가 같은 번호를 이미 덮으면 넣지 않는다)
    · 지렛대(`시나리오귀속.지렛대독립`)가 손잡이에 없으면 민감도 표 Ⅲ 의 범위(없으면 그 폭 — 참고)로 더한다
    · 손잡이 이름은 본편 가정 표의 이름이다(「A-182 재고자산 회전일수」 → 「재고자산 회전일수」 — 인터랙티브 판 화면에 내부 번호가 나가지 않게)
규칙 — 회사 · 업종 이름 없음 · 가정 불변 · 엔진 산식 불변. 종료 코드 — 0 · 1 경보 · 2 입력 오류.
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import math
import os
import random
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류           # noqa: E402

출처이름 = "결합민감도"
형식 = "결합민감도 1"
기본판 = 300
판당손잡이 = 25
쌍문턱 = {"주효과대비": 0.20, "곱항분산몫": 0.01, "주효과분산몫": 0.05}

g범위 = (0.0, 0.02)                                   # 영구성장률 근거 범위(2026-10-24 결정 — 0~2%)

# 레터 v27 P11(2026-11-10) — 손잡이 물리 범위 · 분포 터짐. 결과 전에 정한 값이다(회사 · 업종 무관)
#   정의역칸   — 그 칸의 값이 정의상 0~1 인 가정 번호(감가상각률 · 무형자산 상각률 · 법정세율). 손잡이 끝이 그 밖이면 뺀다
#   양수칸     — 정의상 0 이상인 번호(회전일수 셋 · Sales-to-Capital). 끝이 0 아래면 뺀다
#   비율배수   — 지금 값이 모두 |1| 이하(비율 꼴)인 칸에서 손잡이 끝이 |1| 을 넘고 지금 값 크기의 이 배수를 넘으면 뺀다(업종 값이 다른 정의에서 온 꼴)
#   터짐       — 분포 5분위가 −|기준| × 하단배 아래이거나 95분위가 |기준| × 상단배 위면 「터짐」 — 몫 문장 · 값폭을 싣지 않는다(`싣기가능: false`)
정의역칸 = {"156": (0.0, 1.0), "164": (0.0, 1.0), "196": (0.0, 1.0)}
양수칸 = {"178", "182", "186", "859"}
비율배수 = 5.0
터짐문턱 = {"하단배": 1.0, "상단배": 10.0}


def 판수(손잡이수, 판=None):
    """지정이 없으면 max(300, 25 × 손잡이 수)."""
    return 판 if 판 else max(기본판, 판당손잡이 * max(1, 손잡이수))


def 쌍신호인가(p):
    """쌍 상호작용 신호 조건 — 주효과 대비 20% · 곱항 분산 몫 1% · 두 손잡이 가운데 하나의 주효과 분산 몫 5%(셋 다)."""
    return (p["주효과대비"] >= 쌍문턱["주효과대비"] and p.get("곱항분산몫", 1) >= 쌍문턱["곱항분산몫"]
            and p.get("주효과분산몫", 1) >= 쌍문턱["주효과분산몫"])


def _참고폭(h):
    """근거 범위 없는 손잡이의 참고 폭 — 손잡이가 적은 폭 · 없으면 배율 ±10% · 가산 · 누적 ±1%p."""
    폭 = _수(h.get("폭"))
    if 폭:
        return 폭
    return 0.10 if (h.get("방식") or "가산") == "배율" else 0.01


def _수(v):
    try:
        return None if (v is None or isinstance(v, bool)) else float(v)
    except (TypeError, ValueError):
        return None


# ────────────────────────────────────────────────────────────── 손잡이 모으기

def _부록(가정경로):
    if not 가정경로:
        return {}
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "레터부록.json")
    try:
        return json.load(io.open(p, encoding="utf-8")) if os.path.exists(p) else {}
    except (OSError, ValueError):
        return {}


def 할인율손잡이(가정, 가정경로=None, 시나리오="기준"):
    """WACC · 영구성장률의 근거 범위 손잡이 → ([손잡이], [알림]). 근거가 없으면 그 손잡이는 넣지 않는다."""
    import importlib                                                 # noqa: PLC0415
    E = importlib.import_module("dcf엔진")
    M = importlib.import_module("엔진.민감도")
    낸, 알림 = [], []
    try:
        R0 = E.계산(가정, 시나리오)
    except Exception as e:                           # noqa: BLE001
        return [], ["기준 계산이 막혀 WACC · g 손잡이를 세우지 못했다(%s)" % type(e).__name__]
    W예 = _수(R0["요약"].get("예측기간WACC"))
    # WACC — 가정 「자본비용」 대안 사양(없으면 레터부록 — W12) · 동인 표 「대안:」
    import 자본비용옮기기 as _자본                                  # noqa: PLC0415
    블, _출처, 자알 = _자본.읽기(가정, _부록(가정경로))
    알림 += 자알
    값들 = []
    for x in ((블 or {}).get("대안") or []):
        v = _수(_자본.대안WACC(가정, x)[0])                       # 1.1.2(P21) — βU 로 댄 대안도 엔진이 WACC 를 셈해 넣는다
        if v is not None:
            값들.append(v)
    for x in (((가정.get("Narrative") or {}).get("동인") or {}).get("표") or []):
        for k in ("낮음", "높음"):
            q = ("%s" % (x.get(k) or "")).split(":")
            if len(q) >= 3 and q[0] == "대안" and _수(q[1]) is not None:
                값들.append(_수(q[1]))
    if 값들 and W예 is not None:
        d = [v - W예 for v in 값들]
        하, 상 = min(0.0, min(d)), max(0.0, max(d))
        if not 상 > 하:                                            # 11차 오뚜기 Q15. 대안 사양이 모두 채택 사양과 같으면 말없이 빠졌다
            알림.append("WACC 대안 사양 %d개가 모두 채택 사양의 예측기간 WACC 와 같아 범위가 서지 않는다. 결합 분포에 할인율을 넣지 않았다" % len(값들))
        if 상 > 하:
            낸.append({"이름": "가중평균자본비용 (WACC)", "손잡이": {"대상": list(M.WACC대상), "방식": "가산", "이름": "가중평균자본비용 (WACC)"},
                      "하": 하, "상": 상, "출처": "근거 범위 — 자본비용 대안 사양 %d개(%.2f%%~%.2f%%)" % (len(값들), min(값들) * 100, max(값들) * 100), "최대변화": None})
    else:
        알림.append("WACC 근거 범위 없음(가정 · 레터부록의 자본비용.대안 · 동인 표 「대안:」 모두 없음) — 결합 분포에 할인율을 넣지 않았다")
    # 영구성장률 — 근거 범위 [0%, 2%](2026-10-24 결정). 위 끝은 영구기간 WACC − 1%p(엔진이 g ≥ WACC 를 막는다) · 영구기간 무위험이자율(g ≤ Rf)을 넘지 않는다
    def g의(시):
        try:
            return _수(M._시점값(가정, M.g번호, 시))
        except Exception:                            # noqa: BLE001
            return None
    g0 = g의(시나리오)
    Rf = _수(((R0.get("WACC") or {}).get("영구기간") or {}).get("Rf"))
    W영 = _수(R0["요약"].get("영구기간WACC"))
    하, 상 = g범위
    중 = None
    try:                                                     # 1.1.4(R5) — 근거 범위를 그 관할의 g 기본값(국내 1.0% · 그 밖 영구기간 Rf − 근처폭) ± 1%p 로(옛 상수 0~2% 는 국내 기본값의 둘레였다)
        import 갭해석 as _G                                  # noqa: PLC0415
        폭 = float(((_G.설정().get("영구짝") or {}).get("근처폭")) or 0.005)
        중 = _수((_G.영구기본값(가정, {"Rf": Rf, "g짝": (Rf - 폭) if Rf is not None else None}) or {}).get("값"))
    except Exception:                                        # noqa: BLE001
        중 = None
    if 중 is not None:
        하, 상 = max(0.0, 중 - (g범위[1] - g범위[0]) / 2.0), 중 + (g범위[1] - g범위[0]) / 2.0
    if Rf is not None:
        상 = min(상, Rf)
    if W영 is not None:
        상 = min(상, W영 - 0.01)
    if g0 is None:
        알림.append("영구성장률 근거 범위 없음(지금 g 를 못 읽음)")
    elif 상 > 하 + 1e-9:
        낸.append({"이름": "영구성장률 (g)", "손잡이": {"대상": [M.g번호], "방식": "값", "이름": "영구성장률 (g)"}, "하": 하, "상": 상,
                  "출처": "근거 범위 — 영구성장률 %.1f%%~%.1f%%(g 기본값%s ± 1%%p%s)" % (
                      하 * 100, 상 * 100, (" %.2f%%" % (중 * 100)) if 중 is not None else "", (" · 위 끝은 영구기간 WACC · 무위험이자율 아래로" if (중 is not None and 상 < 중 + 0.01 - 1e-12) else "")), "최대변화": None})
        if not (하 - 1e-12 <= g0 <= 상 + 1e-12):
            알림.append("지금 영구성장률 %.2f%% 가 근거 범위 %.1f%%~%.1f%% 밖이다 — 가정은 바꾸지 않았다(사람이 확인)" % (g0 * 100, 하 * 100, 상 * 100))
    else:
        알림.append("영구성장률 근거 범위가 서지 않는다(영구기간 WACC 가 너무 낮다)")
    return 낸, 알림


def 뺄까닭(r):
    """한 표 줄을 결합에 넣지 않는 까닭(없으면 None). 순위 밖(척도 · 기저 오류 · 정의 다름)과 기저 모름 범위는 그 자가 엔진 칸과 같다는 근거가 없다
    (동인 지도를 읽게 되면서 들어온 판단 칸. 9차 결함 11 과 같은 잣대). 출처 약(표본 적은 동종이 끝)은 범위 그대로 넣는다."""
    if r.get("순위밖"):                  # 10차 결함 15. 거친 바퀴가 적은 낱낱의 까닭(척도 오류 · 기저 오류 · 정의 다름)
        까 = r.get("순위밖까닭")
        return "순위 밖, %s" % 까[:160] if 까 else "순위 밖(까닭 미기재: 척도 · 기저 오류 · 정의 다름 가운데 하나)"
    if r.get("기저모름"):
        return "범위가 한 점(한 해 값이거나 표본이 최소 창 미만)" if r.get("한점범위") else "범위의 기저 모름"
    return None


def 다시쓴범위(r):
    """판정 7회차 J7-3. 거친 바퀴가 다른자 줄을 엔진 자로 다시 잰 범위(`엔진자범위`)가 있으면 {하, 상, 근거}(하 · 상은 그 줄의 값). 없으면 None."""
    ez = r.get("엔진자범위")
    if not isinstance(ez, dict) or _수(ez.get("하오프셋")) is None or _수(ez.get("상오프셋")) is None or ez["하오프셋"] == ez["상오프셋"]:
        return None
    return {"하": ez.get("하"), "상": ez.get("상"), "근거": ez.get("근거")}


def 뺀글(r):
    """뺀 까닭(`뺄까닭`). 엔진 자로 다시 써 넣은 줄은 None. 다시 잴 수 없었던 다른자 줄은 그 까닭을 덧붙인다(판정 7회차 J7-3)."""
    까 = 뺄까닭(r)
    if not 까 or 다시쓴범위(r):
        return None
    return ("%s · 엔진 자로 다시 잴 수 없다: %s" % (까, r["엔진자범위없음"])) if r.get("엔진자범위없음") else 까


def 범위근거약(r):
    """판정 5회차 S5-1 · J5-1. 거친 바퀴 한 표 줄의 범위 근거가 약하다는 표지(`범위밖약` · `범위약`(범위 출처 약) · `순위내림`)를 한 글로 묶는다. 없으면 None.
    이 표지가 있는 손잡이의 범위 밖 경보는 「기준 주당가치는 이 범위 안 값이 아니다」 로 단정하지 않고 범위를 묻는다(`_범위밖신호`)."""
    까 = []
    if r.get("범위밖약") and not r.get("약표지"):         # 판정 7회차 J7-2. 약표지(사용권 상각 빠짐 등) 줄은 아래 범위약 글이 까닭이다
        까.append("범위의 자기 실적 몫이 3년 이동 평균 %s개" % r.get("범위표본약") if r.get("범위표본약") is not None else "범위의 자기 실적 몫이 적다")
    for x in [r.get("범위약")] + list(r.get("순위내림") or []):
        if not x:
            continue
        조 = ("%s" % x).split(". ")                     # 표지 글의 머리(「범위 출처 약. 운영 동종 표본 2곳 … 이 범위 끝을 정한다」)만 싣는다
        x = ". ".join(조[:2] if len(조[0]) <= 12 and len(조) > 1 else 조[:1])
        if x not in 까:
            까.append(x)
    return " · ".join(까) if 까 else None


def 손잡이모으기(가정, 가정경로=None, 시나리오="기준", 참고폭=False, 상위=None, 할인율=True, 한표범위=None, 안든=None, 덮인=None):
    """[{이름, 손잡이, 하, 상, 출처}]. 거친 바퀴 한 표(범위 있는 줄). 한 표를 못 세우거나 비면(그리고 참고폭) 기본 후보 ±10%.
    한표범위(목록)를 주면 이 판이 쓴 한 표의 줄 범위를 담는다(회차 거친 바퀴 산출과 견준다 · `범위대조`).
    안든(목록)을 주면 범위가 있는데 결합에 넣지 않은 한 표 줄을 까닭과 함께 담는다(11차 오뚜기 Q15 · 제일기획 21번. 손잡이 없음 ·
    축 아님 · 분해 칸 · 범위 양 끝이 같음. 종전에는 기록 없이 빠졌다).
    덮인(목록)을 주면 뒤의 시나리오 손잡이가 민 줄을 모두 덮어써 결합에서 뺀 손잡이를 담는다(판정 5회차 S5-1 · `덮여죽음`)."""
    한표범위 = 한표범위 if 한표범위 is not None else []
    안든 = 안든 if 안든 is not None else []
    덮인 = 덮인 if 덮인 is not None else []
    import 거친바퀴 as B                                 # noqa: PLC0415
    낸 = []
    try:
        줄이름, 종류 = B.줄표(가정경로) if 가정경로 else ({}, {})
        # 8차 남은 몫. 거친 바퀴 기본 실행과 같은 입력(동인 지도 · 웹조사 · 축배선 · 투자능력)으로 한 표를 부른다. 종전에는 이 재료 없이 불러
        # B1 근거 범위 · 판단 칸 대신 선언 손잡이 범위 · 엔진 자 실적이 들었다
        곁 = B.곁입력(가정경로) if 가정경로 else {}
        T = B.한표(가정, 시나리오, 줄이름=줄이름, 종류=종류, 가정경로=가정경로, **곁)
        한표범위[:] = [{"이름": r.get("이름"), "대상": ["%s" % d for d in (r.get("대상") or [])], "범위": r.get("범위"),
                     "하오프셋": r.get("하오프셋"), "상오프셋": r.get("상오프셋"), "범위출처": r.get("범위출처"), "뺀": 뺀글(r),
                     "최대변화": r.get("최대변화"), **({"다시쓴범위": 다시쓴범위(r)} if 다시쓴범위(r) else {}),
                     **({"약표지": r["약표지"], "범위약": 범위근거약(r), "범위밖": bool(r.get("범위밖"))} if r.get("약표지") else {})}
                    for r in T.get("표") or [] if isinstance(r.get("손잡이"), dict) and not r.get("축아님") and not r.get("분해칸")]
        for r in T.get("표") or []:
            h = r.get("손잡이")
            범 = r.get("범위") if isinstance(r.get("범위"), (list, tuple)) and len(r.get("범위")) == 2 else None
            안까 = None
            if not isinstance(h, dict):
                안까 = "손잡이 없음. 거친 바퀴가 이 줄을 미는 손잡이를 세우지 못했다"
            elif r.get("축아님"):
                안까 = "축 아님: %s" % ("%s" % r["축아님"])[:120]
            elif r.get("분해칸"):
                안까 = "분해 칸(매출성장 손잡이 하나로 흔든다)"
            if 안까:
                if 범 or r.get("최대변화") is not None:
                    안든.append({"이름": r.get("이름"), "까닭": 안까, "범위": list(범) if 범 else None, "최대변화": r.get("최대변화")})
                continue
            if 뺄까닭(r):
                다 = 다시쓴범위(r)                          # 판정 7회차 J7-3. 다른자 줄은 엔진 자로 다시 잰 범위가 있으면 그 범위로 넣는다
                if 다:
                    ez = r["엔진자범위"]
                    낸.append({"이름": r.get("이름") or h.get("이름"), "손잡이": h, "하": min(ez["하오프셋"], ez["상오프셋"]), "상": max(ez["하오프셋"], ez["상오프셋"]),
                              "출처": "엔진 자로 다시 쓴 범위(%s). 판단 칸 범위는 %s 라 쓰지 않았다" % (다["근거"], 뺄까닭(r)[:120]),
                              "최대변화": ez.get("최대변화"), "다시쓴범위": 다})
                continue
            하, 상 = _수(r.get("하오프셋")), _수(r.get("상오프셋"))
            if 하 is None or 상 is None or 하 == 상:
                if 범 or 하 is not None or 상 is not None:
                    안든.append({"이름": r.get("이름"), "까닭": "범위 양 끝이 같다(한 점)" if (하 is not None and 하 == 상) else "범위 양 끝 오프셋을 못 셌다",
                               "범위": list(범) if 범 else None, "최대변화": r.get("최대변화")})
                continue
            낸.append({"이름": r.get("이름") or h.get("이름"), "손잡이": h, "하": min(하, 상), "상": max(하, 상), "출처": r.get("폭출처") or "근거 범위", "최대변화": r.get("최대변화")})
            if 범위근거약(r):                              # 판정 5회차 S5-1 · J5-1. 거친 바퀴가 단 「범위 근거 약」 표지를 손잡이에 싣는다
                낸[-1]["범위약"] = 범위근거약(r)
            if r.get("약표지"):                            # 판정 7회차 J7-2. 근거 약의 까닭(사용권 상각 빠짐 등)
                낸[-1]["약표지"] = r["약표지"]
            if r.get("한점범위까닭"):                        # 판정 7회차 E6-2. 한 점에 가까운 범위 표지
                낸[-1]["한점범위"] = r["한점범위까닭"]
    except Exception as e:                           # noqa: BLE001
        낸 = []
        까닭 = "%s" % e
    else:
        까닭 = ""
    if 할인율:                                         # 2026-10-23 밤 — WACC · g 는 「축 아님」이라 한 표에서 빠진다. 근거 범위가 있으면 분포에는 넣는다
        있는 = {tuple("%s" % d for d in h["손잡이"]["대상"]) for h in 낸}
        할, 할알림 = 할인율손잡이(가정, 가정경로, 시나리오)
        낸 += [h for h in 할 if tuple("%s" % d for d in h["손잡이"]["대상"]) not in 있는]
        if 할알림:
            까닭 = " · ".join([x for x in (까닭,) if x] + 할알림)
    if 참고폭:                                        # 근거 범위 없는 손잡이도 ±폭(참고)으로 — 있는 것은 그대로
        있는 = {tuple("%s" % d for d in h["손잡이"]["대상"]) for h in 낸}
        for a in B.기본후보(가정, 시나리오):
            h = a["손잡이"]
            if tuple("%s" % d for d in h["대상"]) in 있는:
                continue
            폭 = _참고폭(h)
            낸.append({"이름": h.get("이름") or " · ".join("%s" % d for d in h["대상"]), "손잡이": h, "하": -폭, "상": 폭, "출처": "참고 폭 ±%.3g(근거 범위 없음)" % 폭, "최대변화": None,
                      "참고폭": True})
    낸 += 시나리오손잡이(가정, 낸)                          # 2026-10-25 R3 — 시나리오가 가른 가정(driver · 딸린행)도 저자가 정한 범위 안에서 함께
    지, 지알림 = 지렛대손잡이(가정, 낸, 가정경로)
    낸 += 지
    if 지알림:
        까닭 = " · ".join([x for x in (까닭,) if x] + 지알림)
    이름붙이기(가정, 낸)
    죽 = 덮여죽음(가정, 낸, 시나리오)                       # 판정 5회차 S5-1. 뒤의 시나리오 손잡이가 민 줄을 모두 덮어쓰는 손잡이는 분포를 움직이지 않는다
    if 죽:
        for h in 낸:
            if id(h) in 죽:
                덮인.append(dict(죽[id(h)], 원=h))
        낸 = [h for h in 낸 if id(h) not in 죽]
    if 상위 and len(낸) > 상위:
        낸.sort(key=lambda x: -(x.get("최대변화") or 0))
        낸 = 낸[:상위]
    return 낸, 까닭


def _구(가정):
    import importlib                                                 # noqa: PLC0415
    try:
        return importlib.import_module("엔진.스키마").검증전부(가정)[2] or {}
    except Exception:                                # noqa: BLE001
        return 가정.get("구조") or {}


def _덮은번호(낸):
    return {("%s" % d).replace("A-", "") for h in 낸 for d in (h.get("손잡이") or {}).get("대상") or []}


def _닿은줄(가, 나):
    """두 가정 사본에서 값이 다른 가정 · 시점가정 번호."""
    return sorted({k for 블 in ("가정", "시점가정") for k in set(가.get(블) or {}) | set(나.get(블) or {})
                   if (가.get(블) or {}).get(k) != (나.get(블) or {}).get(k)}, key=lambda x: (len(x), x))


def 덮여죽음(가정, 손들, 시나리오="기준"):
    """판정 5회차 S5-1. `돌리기` 는 손잡이를 차례로 민다. 시나리오 손잡이는 그 줄의 기준 칸을 보간 값으로 덮어쓴다(`시나리오보간`).
    앞 손잡이가 민 줄을 뒤의 시나리오 손잡이가 모두 덮어쓰면 앞 손잡이는 분포를 움직이지 않는다(예: 이름 대상 「매출성장」 이 판매량 증가율 줄을
    민 뒤 그 줄의 시나리오 손잡이가 덮는다. `_덮은번호` 는 대상 이름만 보아 이 겹침을 보지 못했다).
    대상 이름이 아니라 실제 가정을 견준다: 손잡이 양 끝으로 민 사본과 민지 않은 사본에 뒤의 시나리오 손잡이를 기준 자리(t = 0)로 차례로 덮는다.
    둘이 같으면 죽은 손잡이다. 덮이지 않은 줄이 남으면 엔진으로 남은 주당가치 변화를 재어, 그 손잡이 홀로의 최대변화(거친 바퀴)의
    판단값 `결합덮임남은몫`(자체검사문턱.json) 이하일 때만 덮인 손잡이로 본다. 견주지 못하거나 문턱이 없으면 산 것으로 둔다.
    돌려주는 것: {id(손잡이): {덮은손잡이, 줄(민 줄), 덮인줄, 남은변화}}"""
    import importlib                                                 # noqa: PLC0415
    try:
        M = importlib.import_module("엔진.민감도")
        E = importlib.import_module("dcf엔진")
        보간 = importlib.import_module("시나리오귀속").시나리오보간
    except Exception:                                # noqa: BLE001
        return {}
    문 = _설정파일("자체검사문턱.json").get("결합덮임남은몫")
    문 = 문.get("값") if isinstance(문, dict) else 문
    낸 = {}
    for j, h in enumerate(손들):
        손 = h.get("손잡이") or {}
        if (손.get("방식") or "") == "시나리오":
            continue
        뒤 = [g for g in 손들[j + 1:] if ((g.get("손잡이") or {}).get("방식") or "") == "시나리오"]
        끝들 = [x for x in (h.get("하"), h.get("상")) if isinstance(x, (int, float)) and x]
        if not 뒤 or not 끝들:
            continue
        뒤줄 = {("%s" % d).replace("A-", "") for g in 뒤 for d in g["손잡이"]["대상"]}

        def 덮기(a):
            for g in 뒤:
                a = 보간(가정, g["손잡이"]["대상"], 0.0, 바탕=a)
            return a
        try:
            민들 = [M.움직이기(가정, 손, x, 시나리오) for x in 끝들]
            줄 = sorted({k for a in 민들 for k in _닿은줄(a, 가정)}, key=lambda x: (len(x), x))
            덮인줄 = [k for k in 줄 if k in 뒤줄]
            if not 덮인줄:
                continue
            바탕 = 덮기(가정)
            덮인들 = [덮기(a) for a in 민들]
            남은 = 0.0
            if any(a != 바탕 for a in 덮인들):
                홀로 = h.get("최대변화")
                if not isinstance(문, (int, float)) or not isinstance(홀로, (int, float)) or 홀로 <= 0:
                    continue
                v0 = E.계산(바탕, 시나리오)["요약"]["주당가치"]
                남은 = max(abs(E.계산(a, 시나리오)["요약"]["주당가치"] / v0 - 1.0) for a in 덮인들)
                if 남은 > 문 * 홀로:
                    continue
        except Exception:                            # noqa: BLE001. 견주지 못하면 산 것으로 둔다
            continue
        덮은 = [g.get("이름") for g in 뒤 if {("%s" % d).replace("A-", "") for d in g["손잡이"]["대상"]} & set(덮인줄)]
        낸[id(h)] = {"덮은손잡이": 덮은, "줄": 줄, "덮인줄": 덮인줄, "남은변화": 남은}
    return 낸


def 시나리오손잡이(가정, 낸=()):
    """시나리오가 가른 가정 묶음(`장부.폭포묶음` — 비관 · 기준 · 낙관 값이 다른 가정)마다 손잡이 하나. 범위는 비관(−1) ~ 낙관(+1) 시나리오 값이고
    그 사이는 열마다 선형(`시나리오귀속.시나리오보간`). 다른 손잡이가 같은 번호를 덮고 있으면 넣지 않는다(판단 칸의 근거 범위가 먼저)."""
    try:
        import 장부 as _L                                            # noqa: PLC0415
        묶음 = _L.폭포묶음(가정, _구(가정))
    except Exception:                                # noqa: BLE001
        return []
    덮 = _덮은번호(낸)
    새 = []
    for 묶, 번들 in 묶음:
        if set(번들) & 덮:
            continue
        새.append({"이름": 묶, "손잡이": {"대상": list(번들), "방식": "시나리오", "이름": 묶}, "하": -1.0, "상": 1.0,
                  "출처": "비관 · 낙관 시나리오 값(저자가 근거로 정한 이야기의 양 끝 · 그 사이는 선형)", "최대변화": None, "시나리오": True,
                  "값범위": 시나리오값범위(가정, 번들)})
    return 새


def 시나리오값범위(가정, 번들):
    """9차 결함 19. 시나리오 손잡이의 하 · 상(-1 · +1)은 보간 t 다. 가정 줄의 단위로 읽히게 줄마다 비관 · 낙관 값(예측 열 평균, 한 값 가정은 그 값)을 적는다
    낸다: [{번호, 비관, 낙관, 자}]. 값이 없으면 빼고 읽는다."""
    try:
        열들 = set(_예측열(가정))
    except Exception:                                # noqa: BLE001
        열들 = set()
    낸 = []
    for 번 in 번들:
        벌 = (가정.get("가정") or {}).get("%s" % 번)
        시점 = (가정.get("시점가정") or {}).get("%s" % 번)
        한 = {"번호": "%s" % 번}
        for 쪽 in ("비관", "낙관"):
            v = (벌 or {}).get(쪽) if isinstance(벌, dict) else None
            if isinstance(v, dict):
                xs = [_수(x) for c, x in v.items() if (c in 열들 or not 열들) and c != "TV" and _수(x) is not None]
                한[쪽], 한["자"] = ((sum(xs) / len(xs)) if xs else None), "예측 열 평균"
            elif isinstance(시점, dict) and _수(시점.get(쪽)) is not None:
                한[쪽], 한["자"] = _수(시점[쪽]), "한 값"
        if 한.get("비관") is not None and 한.get("낙관") is not None:
            낸.append(한)
    return 낸


def 지렛대손잡이(가정, 낸=(), 가정경로=None):
    """지렛대(`시나리오귀속.지렛대독립`)가 손잡이에 없으면 더한다 → ([손잡이], [알림]). 시나리오 지렛대는 시나리오 손잡이(번호 전부), 민감도 표 Ⅲ 지렛대는
    그 줄의 범위(없으면 ± 폭 — 참고 폭)."""
    try:
        import 시나리오귀속 as N                                    # noqa: PLC0415
        d = N.지렛대독립(가정, 가정경로)
    except Exception as e:                           # noqa: BLE001
        return [], ["지렛대를 셈하지 못했다(%s) — 결합 분포에 지렛대가 들었는지 확인하지 못했다" % type(e).__name__]
    if not d:
        return [], []
    덮 = _덮은번호(낸)
    대 = [("%s" % x) for x in d.get("대상") or []]
    번 = [b for b in d.get("번호들") or [] if ("%s" % b).isdigit()]
    if (번 and set(번) <= 덮) or (대 and all(x.startswith("WACC") for x in 대) and any(x.startswith("WACC") for x in 덮)) or (대 and set(대) <= 덮):
        return [], []
    if d.get("잣대") == "시나리오":
        갈 = [b for b in 번 if N._변동(가정, b)]
        겹 = [b for b in 갈 if ("%s" % b) in 덮]                    # 다른 손잡이(근거 범위)가 덮은 번호를 두 번 흔들지 않는다(덮은 쪽이 먼저)
        갈 = [b for b in 갈 if ("%s" % b) not in 덮]
        if not 갈:
            return [], []
        return [{"이름": d.get("이름") or " · ".join(갈), "손잡이": {"대상": 갈, "방식": "시나리오", "이름": d.get("이름")}, "하": -1.0, "상": 1.0,
                 "출처": "비관 · 낙관 시나리오 값(지렛대, 레터 결론의 「값을 가르는 가정」)", "덮여뺀번호": ["%s" % x for x in 겹],
                 "최대변화": None, "시나리오": True, "지렛대": True,
                 "값범위": 시나리오값범위(가정, 갈)}], []
    i = d.get("표3")
    if i is None and d.get("잣대") == "대안":                 # 1.1.7 — 할인율 대안 사양 지렛대는 민감도 표 Ⅲ 의 WACC 줄로 옮긴다
        i = next((j for j, r in enumerate(N.표3손잡이(가정)) if r["대상"] and all(("%s" % x).startswith("WACC") for x in r["대상"])), None)
    if i is None:
        return [], ["지렛대(%s)를 손잡이로 옮길 범위가 없다 — 결합 분포에 넣지 않았다" % d.get("이름")]
    r = N.표3손잡이(가정)[i]
    h = {"대상": list(r["대상"]), "방식": r.get("방식") or "가산", "이름": d.get("이름")}
    if r.get("범위"):
        하, 상 = sorted(r["범위"])
        if h["방식"] == "값":
            기 = _수(r.get("기준값"))
            if 기 is None:
                return [], ["지렛대(%s)의 기준값을 읽지 못했다 — 결합 분포에 넣지 않았다" % d.get("이름")]
            하, 상, h["방식"] = 하 - 기, 상 - 기, "가산"
        return [{"이름": d.get("이름"), "손잡이": h, "하": 하, "상": 상, "출처": "근거 범위(민감도 표의 선언 범위 · 지렛대)", "최대변화": None, "지렛대": True}], []
    폭 = _수(r.get("폭")) or 0.0
    if h["방식"] == "값":
        h["방식"] = "가산"
    return [{"이름": d.get("이름"), "손잡이": h, "하": -폭, "상": 폭, "출처": "민감도 표의 폭 ±%.3g(근거 범위 아님 · 지렛대라 넣었다)" % 폭, "최대변화": None,
             "지렛대": True, "참고폭": True}], []


def _묶음들(h):
    import importlib                                                 # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    return {M.이야기묶음(d) for d in (h.get("손잡이") or {}).get("대상") or []}


def _번호들(v):
    """「712+722」 · 「A-712 · A-722」 · ["712", "722"] → 번호 집합(멈춤대조.대상집합과 같은 풀이)."""
    import 멈춤대조                                                 # noqa: PLC0415
    return {x for x in 멈춤대조.대상집합(v) if x.isdigit()}


def _대상(h):
    return {("%s" % d).replace("A-", "") for d in (h.get("손잡이") or {}).get("대상") or []}


def 짝묶기(손들, 가정경로=None, 가정=None):
    """3차 결함 1 · 4차 결함 3 — 판가 손잡이와 원가 손잡이의 짝. → ([경보 글], [참고 글]).
    짝을 적는 자리는 둘이다(사람이 적는다).
      ① 축배선 줄의 `짝`(「712+722」, `거친바퀴.py --짝`) — 그 축의 가정번호를 품은 손잡이와 짝 번호를 품은 손잡이
      ② 가정 `민감도.짝[]` — {"판가": 「643」, "원가": 「712+722」, "근거"} 는 판가 번호를 품은 손잡이와 원가 번호를 품은 손잡이,
         {"판가": 「643」, "따로": true, "근거"} 는 그 판가가 원가와 따로 움직인다는 판단(근거가 `판가범위.근거최소글자` 이상이면 경보를 닫는다)
    짝인 손잡이에 같은 `짝` 열쇠를 달아 함께 흔든다(같은 추출값). 짝도 따로 판단도 없는 판가 손잡이(정합설정 판가범위.짝묶음 의 앞 묶음)는 경보."""
    import 거친바퀴 as B                                             # noqa: PLC0415
    import importlib                                                 # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    설 = M.판가범위설정()
    앞, 뒤 = (설.get("짝묶음") or ["판매단가", "투입단가"])[:2]
    최소 = int(설.get("근거최소글자") or 20)
    경보, 참고 = [], []
    쌍 = []                                                        # (열쇠, 판가 번호, 원가 번호)
    배선 = B.축배선읽기(os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "축배선.json")) if 가정경로 else {}
    for 이름, 줄 in sorted(배선.items()):
        짝, 가 = _번호들(줄.get("짝")), _번호들(줄.get("가정번호"))
        if 짝 and 가:
            쌍.append(("축배선 「%s」" % 이름, 가, 짝))
    따로 = {}
    for i, x in enumerate(((가정 or {}).get("민감도") or {}).get("짝") or []):
        자리 = "민감도.짝[%d]" % i
        if not isinstance(x, dict):
            경보.append("%s 이 사전이 아니라 읽지 않았다" % 자리)
            continue
        판, 원, 근 = _번호들(x.get("판가")), _번호들(x.get("원가")), ("%s" % (x.get("근거") or "")).strip()
        if not 판:
            경보.append("%s 에 판가 가정 번호가 없어 읽지 않았다" % 자리)
        elif len(근) < 최소:
            경보.append("%s 의 근거가 %d자 미만이라 읽지 않았다(짝 · 따로 모두 근거를 적는다)" % (자리, 최소))
        elif x.get("따로") is True and not 원:
            for b in 판:
                따로[b] = "%s: %s" % (자리, 근)
        elif 원 and x.get("따로") is not True:
            쌍.append((자리, 판, 원))
        else:
            경보.append("%s 는 「원가」 와 「따로: true」 가운데 하나만 적는다" % 자리)
    for 열쇠, 가, 짝 in 쌍:
        같이 = [h for h in 손들 if not h.get("시나리오") and _대상(h) and (_대상(h) <= 가 or _대상(h) <= 짝)]
        # 7차 회차 6번. 판가가 시나리오가 가른 가정이면 그 손잡이는 시나리오 손잡이(비관 ~ 낙관 보간)로만 선다. 선언 손잡이가 없는 쪽은
        #   시나리오 손잡이를 짝에 넣는다(같은 추출값. 판가가 비관 쪽이면 원가도 아래 끝 쪽). 종전에는 시나리오 손잡이를 빼 짝이 서지 않았다
        for 쪽, 번 in ((앞, 가), (뒤, 짝)):
            if not any(쪽 in _묶음들(h) for h in 같이):
                같이 += [h for h in 손들 if h.get("시나리오") and _대상(h) and _대상(h) <= 번 and 쪽 in _묶음들(h)]
        if any(앞 in _묶음들(h) for h in 같이) and any(뒤 in _묶음들(h) for h in 같이):
            옛 = {h["짝"] for h in 같이 if h.get("짝")}                # 이미 다른 짝에 든 원가 손잡이를 함께 쓰면 그 무리에 합친다
            열쇠 = sorted(옛)[0] if 옛 else 열쇠
            for h in 손들:
                if any(h is x for x in 같이) or (h.get("짝") and h["짝"] in 옛):
                    h["짝"] = 열쇠
        else:
            # 7차 회차 6번. 사람이 적은 짝이 결합에서 서지 않으면 분포가 짝 없이 따로 흔든 값이다. 참고가 아니라 경보로 올린다
            빠진 = [("판가 %s" % "+".join(sorted(가))) if not any(앞 in _묶음들(h) for h in 같이) else None,
                  ("원가 %s" % "+".join(sorted(짝))) if not any(뒤 in _묶음들(h) for h in 같이) else None]
            경보.append("%s 의 짝(판가 %s · 원가 %s)을 결합에서 함께 흔들지 못했다. 결합 손잡이에 %s 이(가) 없다. 짝 없이 따로 흔든 분포다. "
                      "가정 `민감도.손잡이[]` 에 그 번호의 손잡이(대상 · 방식 · 범위 · 근거)를 세우거나, 시나리오가 그 번호를 가르게 적는다"
                      % (열쇠, "+".join(sorted(가)), "+".join(sorted(짝)), " · ".join(x for x in 빠진 if x)))
    남 = []
    for h in 손들:
        if 앞 not in _묶음들(h) or h.get("시나리오") or h.get("짝"):
            continue
        근 = [따로[b] for b in sorted(_대상(h)) if b in 따로]
        if _대상(h) and len(근) == len(_대상(h)):
            h["짝없음근거"] = 근[0]
            참고.append("%s 는 원가와 따로 흔든다(사람의 판단 · %s)" % (h["이름"], 근[0]))
        else:
            남.append(h)
    if 남:
        원가 = [h["이름"] for h in 손들 if 뒤 in _묶음들(h) and not h.get("짝")]
        경보.append("%s 손잡이 %d개(%s)가 %s 손잡이와 짝 없이 따로 흔들린다. %s만 오르고 원가는 그대로인 표본이 분포에 든다%s. 함께 움직인다는 근거가 있으면 "
                  "가정 `민감도.짝[]` 에 {\"판가\": 「%s」, \"원가\": 「원가 가정 번호」, \"근거\"} 를(축배선에 축이 있으면 `거친바퀴.py --짝` 도 된다), "
                  "따로 움직인다고 판단하면 {\"판가\": 「%s」, \"따로\": true, \"근거\"} 를 적는다"
                  % (앞, len(남), " · ".join(h["이름"] for h in 남[:4]), 뒤, 앞,
                     ("(%s 손잡이 %d개는 따로 뽑힘)" % (뒤, len(원가))) if 원가 else "(%s 손잡이 없음)" % 뒤,
                     "+".join(sorted(_대상(남[0]))), "+".join(sorted(_대상(남[0])))))
    return 경보, 참고


# ────────────────────────────────────────────────────────────── 짝 무리의 꼴 · 스프레드 · 범위 넘침(8차 회차 3번)
# 같은분위   지금 동작. 짝 무리의 손잡이마다 같은 u 를 그 손잡이의 범위 [하, 상] 에 편다. 범위가 서로 비대칭이면 끝에서 판가와 원가의
#            변동률이 갈라져 스프레드가 기준에서 벌어진다
# 같은변동률 짝 무리의 대상 줄을 같은 수준 변동률 r 로 함께 옮긴다(누적 줄 수준이동 · 연율 줄 첫 예측 열 수준이동 · 금액 줄 배율).
#            r 의 범위는 무리 범위의 겹침 [max 하, min 상]. 판가와 원가의 비가 기준에 머문다(스프레드를 기준에 묶은 꼴)
# 어느 꼴로 흔들지는 사람의 판단이다. 가정 `민감도.짝[i].꼴` 이 먼저, 없으면 정합설정 `판가범위.짝꼴`. 문턱은 자체검사문턱.json
짝꼴들 = ("같은분위", "같은변동률")


def _설정파일(이름):
    try:
        return json.load(io.open(os.path.join(여기, 이름), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def 짝판단값():
    """{음수판, 스프레드, 넘침허용, 꼴기본, 없음[]}. 문턱 셋은 자체검사문턱.json, 꼴 기본은 정합설정.json 판가범위.짝꼴. 없는 문턱은 None(그 판정을 건너뛰고 알린다)."""
    문 = _설정파일("자체검사문턱.json")
    낸, 없음 = {}, []
    for 키, 이름 in (("음수판", "결합음수판문턱"), ("스프레드", "짝스프레드문턱"), ("넘침허용", "짝범위넘침허용")):
        v = 문.get(이름)
        v = v.get("값") if isinstance(v, dict) else v
        낸[키] = float(v) if isinstance(v, (int, float)) else None
        if 낸[키] is None:
            없음.append(이름)
    꼴 = (_설정파일("정합설정.json").get("판가범위") or {}).get("짝꼴")
    꼴 = 꼴.get("값") if isinstance(꼴, dict) else 꼴
    낸["꼴기본"] = 꼴 if 꼴 in 짝꼴들 else "같은분위"
    낸["없음"] = 없음
    return 낸


def _예측열(가정):
    import importlib                                                 # noqa: PLC0415
    축 = importlib.import_module("엔진.읽개").축내기(가정)
    return [축.ID[i] for i in 축.예측]


def _줄꼴(가정, 번):
    """누적(기준기간 대비 누적 변동률 줄) · 연율(열마다의 연 변동률 줄) · None(값 그대로 수준으로 읽는 줄)."""
    import 거친바퀴 as B                                             # noqa: PLC0415
    try:
        return B._수준줄꼴(가정, [번])
    except Exception:                                # noqa: BLE001
        return None


def _수준길(가정, 번, 시나리오, 열들, 꼴):
    g = (가정.get("가정") or {}).get(번)
    if not isinstance(g, dict):
        return None
    벌 = g.get(시나리오) if isinstance(g.get(시나리오), dict) else g.get("공통")
    if not isinstance(벌, dict):
        return None
    값 = [_수(벌.get(c)) for c in 열들]
    if 꼴 == "누적":
        return [None if v is None else 1.0 + v for v in 값]
    if 꼴 == "연율":
        낸, 누 = [], 1.0
        for v in 값:
            if v is None:
                낸.append(None)
                continue
            누 *= 1.0 + v
            낸.append(누)
        return 낸
    return 값


def 수준변화(가정, h, x, 시나리오, 열들):
    """손잡이 h 를 x 로 민 가정에서 대상 줄의 수준이 기준 대비 바뀐 몫 {열: 변화}(대상이 여럿이면 평균). 누적 줄은 1 + 값, 연율 줄은 열 값의 누적곱,
    그 밖은 값 그대로를 수준으로 읽는다. 못 재면 None."""
    import importlib                                                 # noqa: PLC0415
    손 = h.get("손잡이") or {}
    if (손.get("방식") or "") == "시나리오":
        a = importlib.import_module("시나리오귀속").시나리오보간(가정, 손.get("대상") or [], x)
    else:
        a = importlib.import_module("엔진.민감도").움직이기(가정, 손, x, 시나리오)
    합 = {}
    for d in 손.get("대상") or []:
        번 = ("%s" % d).replace("A-", "")
        if not 번.isdigit():
            continue
        꼴 = _줄꼴(가정, 번)
        기, 새 = _수준길(가정, 번, 시나리오, 열들, 꼴), _수준길(a, 번, 시나리오, 열들, 꼴)
        if not 기 or not 새:
            continue
        for c, p, q in zip(열들, 기, 새):
            if p and q is not None:
                합.setdefault(c, []).append(q / p - 1.0)
    return {c: sum(v) / len(v) for c, v in 합.items()} or None


def _선언손잡이(가정, 대상):
    """가정 `민감도.손잡이[]` 가운데 대상이 같은 선언(방식 · 열 · 범위)."""
    want = {("%s" % d).replace("A-", "") for d in 대상 or []}
    for x in ((가정.get("민감도") or {}).get("손잡이") or []):
        if isinstance(x, dict) and {("%s" % d).replace("A-", "") for d in (x.get("대상") or [])} == want:
            return x
    return None


def 짝무리들(손들):
    """{짝 열쇠: [손잡이]}. 둘 이상이 함께 흔들리는 무리만."""
    무 = {}
    for h in 손들:
        if h.get("짝"):
            무.setdefault(h["짝"], []).append(h)
    return {k: v for k, v in 무.items() if len(v) > 1}


def 무리꼴(가정, 무리, 판단):
    """무리를 흔드는 꼴. 돌려주는 것은 (꼴, 출처, [경보 글], [민감도.짝 자리]). 가정 `민감도.짝[i].꼴`(무리의 번호와 겹치는 짝)이 먼저, 없으면 설정 기본."""
    대 = set().union(*[_대상(h) for h in 무리])
    자리, 꼴, 경 = [], set(), []
    for i, x in enumerate(((가정 or {}).get("민감도") or {}).get("짝") or []):
        if not isinstance(x, dict) or not ((_번호들(x.get("판가")) | _번호들(x.get("원가"))) & 대):
            continue
        자리.append("민감도.짝[%d]" % i)
        if x.get("꼴") is None:
            continue
        if x.get("꼴") in 짝꼴들:
            꼴.add(x["꼴"])
        else:
            경.append("민감도.짝[%d].꼴 「%s」 는 받지 않는 꼴이다(%s 가운데 하나)" % (i, x.get("꼴"), " · ".join(짝꼴들)))
    if len(꼴) == 1:
        return 꼴.pop(), "가정(사람)", 경, 자리
    if len(꼴) > 1:
        경.append("한 무리(%s)의 짝들이 꼴을 다르게 적었다(%s). 설정 기본 「%s」 으로 흔들었다" % (" · ".join(자리), " · ".join(sorted(꼴)), 판단["꼴기본"]))
    return 판단["꼴기본"], "설정 기본(정합설정 판가범위.짝꼴)", 경, 자리


def 같은변동률손(가정, 무리, 열들):
    """무리를 같은 수준 변동률로 옮기는 손잡이들. 돌려주는 것은 (새 손잡이 목록, None) 또는 (None, 못 하는 까닭)."""
    lo, hi = max(h["하"] for h in 무리), min(h["상"] for h in 무리)
    if not lo < hi:
        return None, "무리 범위의 겹침이 없다([%.4g, %.4g])" % (lo, hi)
    새 = []
    for h in 무리:
        손 = h.get("손잡이") or {}
        if h.get("시나리오") or (손.get("방식") or "") == "시나리오":
            return None, "%s 는 시나리오 손잡이라 수준 변동률로 옮기지 못한다" % h.get("이름")
        대 = ["%s" % d for d in 손.get("대상") or []]
        꼴들 = {_줄꼴(가정, d.replace("A-", "")) for d in 대}
        if 꼴들 == {"누적"}:
            새손 = {"대상": 대, "방식": "수준이동", "열": list(열들)}
        elif 꼴들 == {"연율"}:
            새손 = {"대상": 대, "방식": "수준이동", "열": list(열들[:1])}
        elif (손.get("방식") or "") == "배율":
            새손 = dict(손)
        else:
            return None, "%s 의 대상 줄 꼴을 몰라 수준 변동률로 옮기지 못한다" % h.get("이름")
        새.append(dict(h, 손잡이=새손, 하=lo, 상=hi, 짝꼴="같은변동률"))
    return 새, None


def 짝진단(가정, 무리, 시나리오, 열들, 판단):
    """무리를 끝(u = 0 · 1)으로 흔들 때 판가와 원가 수준 변동률의 차(스프레드 벌어짐)와 선언 범위를 넘는 끝. 값을 정하지 않는다."""
    import importlib                                                 # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    앞, 뒤 = (M.판가범위설정().get("짝묶음") or ["판매단가", "투입단가"])[:2]
    끝 = {}
    for 이름, u in (("아래끝", 0.0), ("위끝", 1.0)):
        끝[이름] = {}
        for h in 무리:
            try:
                끝[이름][id(h)] = 수준변화(가정, h, h["하"] + (h["상"] - h["하"]) * u, 시나리오, 열들) or {}
            except Exception:                        # noqa: BLE001
                끝[이름][id(h)] = {}
    판 = [h for h in 무리 if 앞 in _묶음들(h)]
    원 = [h for h in 무리 if 뒤 in _묶음들(h)]
    스프 = {}
    for 이름 in 끝:
        큰 = None
        for p in 판:
            for q in 원:
                rp, rq = 끝[이름][id(p)], 끝[이름][id(q)]
                for c in 열들:
                    if c in rp and c in rq:
                        d = rp[c] - rq[c]
                        if 큰 is None or abs(d) > abs(큰["차"]):
                            큰 = {"차": d, "판가": p["이름"], "원가": q["이름"], "열": c, "판가변화": rp[c], "원가변화": rq[c]}
        스프[이름] = 큰
    넘침 = []
    허 = 판단.get("넘침허용")
    for h in 무리:
        손 = h.get("손잡이") or {}
        선 = _선언손잡이(가정, 손.get("대상"))
        if 허 is None or not 선 or (선.get("방식") or "가산") not in ("수준이동", "배율"):
            continue                                  # 선언이 수준 변동률 꼴(수준이동 · 배율)일 때만 범위 끝을 수준 변동률로 읽는다
        다름 = (선.get("방식") != 손.get("방식")) or bool(선.get("열") and list(선["열"]) != list(손.get("열") or []))
        for 이름, 끝값, 부호 in (("위끝", h["상"], 1.0), ("아래끝", h["하"], -1.0)):
            r = 끝[이름][id(h)]
            if not r:
                continue
            c = max(r, key=lambda k: 부호 * (r[k] - 끝값))
            if 부호 * (r[c] - 끝값) > 허:
                넘침.append({"이름": h["이름"], "끝": 이름, "열": c, "수준변화": r[c], "범위끝": 끝값,
                           "선언": {"방식": 선.get("방식"), "열": 선.get("열")}, "결합": {"방식": 손.get("방식"), "열": 손.get("열")}, "꼴다름": 다름})
    자리 = {h["이름"]: ((-h["하"]) / (h["상"] - h["하"]) if h["상"] > h["하"] else None) for h in 무리}
    return {"이름들": [h["이름"] for h in 무리], "기준자리u": 자리, "스프레드": 스프, "넘침": 넘침}


def _분포요약(값):
    if not 값:
        return None
    return {"P5": 분위(값, 0.05), "P50": 분위(값, 0.5), "P95": 분위(값, 0.95), "음수몫": sum(1 for v in 값 if v <= 0) / len(값)}


def _쉼(v):
    return "{:,.0f}".format(v) if isinstance(v, (int, float)) else "-"


def 이름붙이기(가정, 낸):
    """손잡이 이름을 본편 가정 표의 이름으로(`시나리오귀속.손잡이본편이름`) — 같은 이름이 둘이면 뒤에 대상 수를 붙여 가른다(몫 문장이 이름으로 맞댄다)."""
    try:
        import 시나리오귀속 as N                                    # noqa: PLC0415
    except Exception:                                # noqa: BLE001
        return
    구 = _구(가정)
    본 = {}
    for h in 낸:
        이 = N.손잡이본편이름(구, (h.get("손잡이") or {}).get("대상") or [], h.get("이름")) or h.get("이름")
        if 이 in 본:
            본[이] += 1
            이 = "%s(%d)" % (이, 본[이])
        else:
            본[이] = 1
        h["이름"] = 이


# ────────────────────────────────────────────────────────────── 물리 범위 · 터짐(레터 v27 P11)

def _기준값들(가정, 번, 시나리오="기준", 열=None):
    """가정 번호의 지금 값들(그 시나리오 — 공통 벌이면 그것) — 시점가정은 값 하나, 열별 가정은 예측 · 영구 열(열 제한이 있으면 그 열만)."""
    s = (가정.get("시점가정") or {}).get(번)
    if s is not None:
        v = s.get(시나리오, s.get("공통")) if isinstance(s, dict) else s
        v = _수(v)
        return [v] if v is not None else []
    g = (가정.get("가정") or {}).get(번)
    if not isinstance(g, dict):
        return []
    벌 = g.get(시나리오) if isinstance(g.get(시나리오), dict) else g.get("공통")
    if not isinstance(벌, dict):
        return []
    return [_수(v) for k, v in 벌.items() if (열 is None or k in 열) and _수(v) is not None]


def _끝값(v, 방식, x):
    if 방식 == "값":
        return x
    if 방식 == "배율":
        return v * (1 + x)
    return v + x


def 물리점검(가정, h, 시나리오="기준"):
    """손잡이 하나의 물리 범위 점검 → None(괜찮다 · 판정 못 함) 또는 {까닭 · 대상 · 기준값범위 · 끝값범위 · 정의역}.
    시나리오 손잡이(비관 ~ 낙관 사이 — 저자가 정한 값의 사이라 정의역 안)와 숫자 칸이 아닌 대상(WACC · 매출성장 · g …)은 보지 않는다."""
    손 = h.get("손잡이") or {}
    방식 = 손.get("방식") or "가산"
    if 방식 in ("시나리오", "누적", "지수누적", "수준이동") or h.get("시나리오"):
        return None
    하, 상 = _수(h.get("하")), _수(h.get("상"))
    if 하 is None or 상 is None:
        return None
    for d in 손.get("대상") or []:
        번 = ("%s" % d).replace("A-", "")
        if not 번.isdigit():
            continue
        기들 = _기준값들(가정, 번, 시나리오, 손.get("열"))
        if not 기들:
            continue
        끝들 = [_끝값(v, 방식, x) for v in 기들 for x in (하, 상)]
        lo, hi = min(끝들), max(끝들)
        정 = 정의역칸.get(번)
        까닭 = None
        if 정 and (lo < 정[0] - 1e-12 or hi > 정[1] + 1e-12):
            까닭 = "A-%s 는 정의상 %.4g~%.4g 인 칸인데 손잡이 끝이 %.4g~%.4g 다" % (번, 정[0], 정[1], lo, hi)
        elif 번 in 양수칸 and lo < 0:
            까닭 = "A-%s 는 정의상 0 이상인 칸인데 손잡이 아래 끝이 %.4g 다" % (번, lo)
        else:
            크기 = max(abs(v) for v in 기들)
            if 크기 <= 1.0 and max(abs(lo), abs(hi)) > 1.0 and max(abs(lo), abs(hi)) > 비율배수 * max(크기, 0.01):
                까닭 = "A-%s 는 지금 값이 비율 꼴(최대 %.4g)인데 손잡이 끝(%.4g~%.4g)이 1 을 넘고 지금 값의 %.0f배를 넘는다(다른 정의의 값이 섞인 꼴)" % (
                    번, 크기, lo, hi, 비율배수)
        if 까닭:
            return {"까닭": 까닭, "대상": 번, "기준값범위": [min(기들), max(기들)], "끝값범위": [lo, hi], "정의역": list(정) if 정 else None}
    return None


def 물리거르개(가정, 손들, 시나리오="기준"):
    """(남은 손잡이, 뺀 손잡이 [{이름 · 대상 · 방식 · 하 · 상 · 출처 · 까닭 · …}]) — 물리 범위 밖 손잡이를 결합에서 뺀다(가정은 바꾸지 않는다)."""
    남, 뺀 = [], []
    for h in 손들:
        try:
            p = 물리점검(가정, h, 시나리오)
        except Exception:                            # noqa: BLE001 — 점검 못 하면 종전처럼 둔다
            p = None
        if p:
            뺀.append(dict({"이름": h.get("이름"), "대상": list((h.get("손잡이") or {}).get("대상") or []), "방식": (h.get("손잡이") or {}).get("방식"),
                            "하": h.get("하"), "상": h.get("상"), "출처": h.get("출처")}, **p))
        else:
            남.append(h)
    return 남, 뺀


def 터짐판정(분포, 기준):
    """분포가 터졌나 → (터짐 bool, [까닭]). 5분위 < −|기준| × 하단배 · 95분위 > |기준| × 상단배 · 기준 0 · 분위 없음."""
    까닭 = []
    if not 분포 or 분포.get("P5") is None or 기준 is None:
        return False, 까닭
    k = abs(기준)
    if k <= 0:
        return False, 까닭
    if 분포["P5"] < -k * 터짐문턱["하단배"]:
        까닭.append("5분위 주당가치 %.4g 가 −기준(%.4g)의 %.0f배보다 아래 — 범위 조합의 하단이 주주가치 0 아래로 크게 내려간다" % (분포["P5"], k, 터짐문턱["하단배"]))
    if 분포.get("P95") is not None and 분포["P95"] > k * 터짐문턱["상단배"]:
        까닭.append("95분위 주당가치 %.4g 가 기준(%.4g)의 %.0f배보다 위" % (분포["P95"], k, 터짐문턱["상단배"]))
    return bool(까닭), 까닭


# ────────────────────────────────────────────────────────────── 표본 · 엔진

def 라틴(n, k, rng):
    """라틴 하이퍼큐브 [0,1]^k — 축마다 n 칸을 섞어 하나씩."""
    열 = []
    for _ in range(k):
        칸 = list(range(n))
        rng.shuffle(칸)
        열.append([(c + rng.random()) / n for c in 칸])
    return [[열[j][i] for j in range(k)] for i in range(n)]


def 돌리기(가정, 손들, n, 시나리오, 씨앗):
    import importlib                                                 # noqa: PLC0415
    M = importlib.import_module("엔진.민감도")
    E = importlib.import_module("dcf엔진")
    보간 = importlib.import_module("시나리오귀속").시나리오보간
    rng = random.Random(씨앗)
    열쇠 = [h.get("짝") or ("#%d" % j) for j, h in enumerate(손들)]       # 3차 결함 1 — 짝 손잡이는 같은 추출값(함께 흔든다)
    칸 = list(dict.fromkeys(열쇠))
    U = [[g[칸.index(k)] for k in 열쇠] for g in 라틴(n, len(칸), rng)]
    기준 = E.계산(가정, 시나리오)["요약"]["주당가치"]
    표본, 실패 = [], 0
    옛 = sys.stderr
    for u in U:
        a = 가정
        x들 = []
        try:
            for j, h in enumerate(손들):
                x = h["하"] + (h["상"] - h["하"]) * u[j]
                x들.append(x)
                if (h["손잡이"].get("방식") or "") == "시나리오":         # 2026-10-25 R3 — 비관 · 기준 · 낙관 값 사이를 열마다 선형으로(기준 시나리오에서)
                    a = 보간(가정, h["손잡이"]["대상"], x, 바탕=a)
                else:
                    a = M.움직이기(a, h["손잡이"], x, 시나리오)
            sys.stderr = io.StringIO()
            try:
                v = E.계산(a, 시나리오)["요약"]["주당가치"]
            finally:
                sys.stderr = 옛
            if v is None or not math.isfinite(v):
                실패 += 1
                continue
            표본.append({"u": u, "x": x들, "주당": v})
        except Exception:                                            # noqa: BLE001 — 막힌 조합(가정오류)은 실패로 센다
            sys.stderr = 옛
            실패 += 1
    return 기준, 표본, 실패


# ────────────────────────────────────────────────────────────── 분해

def _회귀(X, y):
    """최소제곱 — X 는 상수항 포함 행렬. → (계수, R²) 또는 (None, None)."""
    n, k = len(X), len(X[0])
    XtX = [[sum(X[r][i] * X[r][j] for r in range(n)) for j in range(k)] for i in range(k)]
    Xty = [sum(X[r][i] * y[r] for r in range(n)) for i in range(k)]
    inv = _역행렬(XtX)
    if inv is None:
        return None, None
    β = [sum(inv[i][j] * Xty[j] for j in range(k)) for i in range(k)]
    ŷ = [sum(b * X[r][i] for i, b in enumerate(β)) for r in range(n)]
    ȳ = sum(y) / n
    sst = sum((v - ȳ) ** 2 for v in y)
    sse = sum((v - w) ** 2 for v, w in zip(y, ŷ))
    return β, (1 - sse / sst) if sst > 0 else None


def _역행렬(M):
    n = len(M)
    A = [list(map(float, r)) + [1.0 if i == j else 0.0 for j in range(n)] for i, r in enumerate(M)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        if abs(A[p][c]) < 1e-12:
            return None
        A[c], A[p] = A[p], A[c]
        피 = A[c][c]
        A[c] = [v / 피 for v in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    return [r[n:] for r in A]


def 짝이름들(무리):
    """4차 결함 4 — 함께 흔든 짝 손잡이 무리의 이름들(겹침 없이). 대상이 무리의 다른 손잡이(더 작은 대상)들의 합으로 덮이는 손잡이
    (「712 + 722」 묶음 손잡이와 712 · 722 낱 손잡이)의 이름은 빼고, 같은 이름은 한 번만 쓴다. 판매단가 손잡이를 앞에 둔다."""
    낸 = []
    for h in 무리:
        대 = _대상(h)
        작은 = [_대상(x) for x in 무리 if x is not h and _대상(x) < 대]
        if 작은 and set().union(*작은) >= 대:
            continue
        if h["이름"] not in 낸:
            낸.append(h["이름"])
    앞 = [x for x in 낸 if any(x == h["이름"] and "판매단가" in _묶음들(h) for h in 무리)]
    return 앞 + [x for x in 낸 if x not in 앞]


def 분해(손들, 표본, 기준):
    """주효과 회귀(표준화 u: −1~1) · 상호작용 몫 · 손잡이 몫 · 쌍 상호작용."""
    열쇠 = [h.get("짝") or ("#%d" % j) for j, h in enumerate(손들)]       # 3차 결함 1 — 함께 흔든 짝은 한 열(같은 추출값)로 묶어 잰다
    칸 = list(dict.fromkeys(열쇠))
    if len(칸) < len(손들):
        대표 = [열쇠.index(k) for k in 칸]
        손2 = []
        for i, k in zip(대표, 칸):
            무리 = [손들[j] for j in range(len(손들)) if 열쇠[j] == k]
            if len(무리) == 1:
                손2.append(무리[0])
                continue
            이름들 = 짝이름들(무리)
            합 = sorted(set().union(*[_대상(h) for h in 무리]), key=lambda b: (len(b), b))
            손2.append(dict(손들[i], 이름=" + ".join(이름들), 이름들=이름들, 대상=합))
        return 분해(손2, [dict(s, u=[s["u"][i] for i in 대표]) for s in 표본], 기준)
    if len(표본) < max(10, 3 * len(손들) + 3):
        return {"건너뜀": "표본 %d — 손잡이 %d개의 회귀에 모자란다" % (len(표본), len(손들))}
    y = [(s["주당"] - 기준) / abs(기준) if 기준 else s["주당"] for s in 표본]
    Z = [[2 * u - 1 for u in s["u"]] for s in 표본]
    X = [[1.0] + z for z in Z]
    β, R2 = _회귀(X, y)
    if β is None:
        return {"건너뜀": "회귀가 특이하다"}
    k = len(손들)
    몫 = [b * b for b in β[1:]]
    합 = sum(몫) or 1.0
    ȳ = sum(y) / len(y)
    vy = sum((v - ȳ) ** 2 for v in y) / len(y) or 1e-12        # 균등 z(−1~1)의 분산 1/3 · 독립 곱의 분산 1/9 — 절대 분산 몫(03 4-4)
    주효과 = sorted([dict({"이름": 손들[j]["이름"], "표준화계수": β[j + 1], "몫": 몫[j] / 합, "분산몫": 몫[j] / 3.0 / vy,
                          "범위": [손들[j]["하"], 손들[j]["상"]], "출처": 손들[j]["출처"], "쏠림": _쏠림(손들[j], β[j + 1])},
                         **({"이름들": 손들[j]["이름들"], "대상": 손들[j]["대상"]} if 손들[j].get("이름들") else {})) for j in range(k)],
                key=lambda t: -t["몫"])
    상위 = [손들.index(next(h for h in 손들 if h["이름"] == t["이름"])) for t in 주효과[:min(6, k)]]
    쌍 = []
    X2 = [x[:] for x in X]
    쌍이름 = []
    for a in range(len(상위)):
        for b in range(a + 1, len(상위)):
            i, j = 상위[a], 상위[b]
            for r in range(len(X2)):
                X2[r].append(Z[r][i] * Z[r][j])
            쌍이름.append((i, j))
    β2, R2b = (_회귀(X2, y) if 쌍이름 else (None, None))
    if β2 is not None:
        for m, (i, j) in enumerate(쌍이름):
            c = β2[1 + k + m]
            쌍.append({"쌍": [손들[i]["이름"], 손들[j]["이름"]], "계수": c, "주효과대비": abs(c) / max(abs(β2[1 + i]), abs(β2[1 + j]), 1e-12),
                      "곱항분산몫": c * c / 9.0 / vy, "주효과분산몫": max(β[1 + i] ** 2, β[1 + j] ** 2) / 3.0 / vy})
        쌍.sort(key=lambda t: -abs(t["계수"]))
    return {"주효과R2": R2, "상호작용비선형몫": (1 - R2) if R2 is not None else None, "쌍포함R2": R2b, "주효과": 주효과, "쌍": 쌍[:8], "표본": len(표본)}


def _쏠림(h, b):
    """12차 한섬 Q2. 이 손잡이가 분포를 기준에서 옮긴 몫(기준 주당가치 대비, 선형 근사). 표준화 z(-1~1)의 평균 0 과 지금 값(가감 0 · 배율 1)의 z
    = 2 × 자리 - 1 의 차에 회귀 계수를 곱한다: 쏠림 = b × (1 - 2 × 자리). 범위가 지금 값을 감싸 가운데면 0 에 가깝고, 범위 전체가 한쪽에 서면 커진다.
    분산 몫(폭을 나눈 것)과 다르다. 가산 · 배율이 아니면(시나리오 · 값) None."""
    방 = (h.get("손잡이") or {}).get("방식") or h.get("방식")
    a, c = h.get("하"), h.get("상")
    if 방 not in ("가산", "배율") or not isinstance(a, (int, float)) or not isinstance(c, (int, float)) or c <= a or not isinstance(b, (int, float)):
        return None
    return b * (1.0 - 2.0 * (0.0 - a) / (c - a))


def 쏠림손잡이(낸, 아래):
    """12차 한섬 Q2. 기준 자리 경보에서 분포를 기준 밖 한쪽으로 민 손잡이. 분해 주효과의 `쏠림` 부호가 분포가 간 쪽(아래 = 기준보다 낮은 판이 몰림)과 같고
    크기가 판단값 `거친범위.결합범위밖경보`(정합설정.json, 기준 주당가치 대비 몫) 이상인 것을 큰 차례로. 문턱이 없으면 0. 낸다: [{이름, 대상, 쏠림, 분산몫}]"""
    v = (_설정파일("정합설정.json").get("거친범위") or {}).get("결합범위밖경보")
    v = v.get("값") if isinstance(v, dict) else v
    문 = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0
    낸2 = []
    for x in ((낸.get("분해") or {}).get("주효과") or []):
        z = x.get("쏠림") if isinstance(x, dict) else None
        if not isinstance(z, (int, float)) or abs(z) < 문 or (z < 0) != 아래:
            continue
        낸2.append({"이름": x.get("이름"), "대상": x.get("대상"), "쏠림": z, "분산몫": x.get("분산몫")})
    낸2.sort(key=lambda t: -abs(t["쏠림"]))
    return 낸2


def 분위(xs, q):
    v = sorted(xs)
    if not v:
        return None
    i = (len(v) - 1) * q
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


def 짝신호(가정, 짝기록, 같은분위무리, 손들, n, 시나리오, 씨앗, 판단, 낸, 신):
    """8차 회차 3번. 짝 무리마다 (1) 선언 범위를 넘는 끝은 경보 (2) 끝의 스프레드 벌어짐이 문턱을 넘으면 꼴을 사람이 정하지 않았을 때 경보(물음 ·
    두 꼴의 분포를 함께 싣는다), 사람이 정했으면 참고."""
    for 기록 in 짝기록:
        열쇠 = 기록["열쇠"]
        for x in 기록.get("넘침") or []:
            신("짝 범위 넘침", x["이름"], x["수준변화"], x["범위끝"],
              "%s 무리의 「%s」 가 %s에서 %s 수준을 %+.1f%% 옮긴다. 손잡이 범위 끝은 %+.1f%% 다(허용 %.0f%%p, 판단값 `짝범위넘침허용`). %s"
              "근거 범위 밖 표본이 분포에 든다"
              % (열쇠, x["이름"], {"위끝": "위 끝", "아래끝": "아래 끝"}[x["끝"]], x["열"], x["수준변화"] * 100, x["범위끝"] * 100, (판단["넘침허용"] or 0) * 100,
                 ("가정 선언은 %s · 열 %s 인데 결합은 %s · 열 %s 로 민다. "
                  % (x["선언"]["방식"], "+".join(x["선언"]["열"] or []) or "모두", x["결합"]["방식"], "%d개" % len(x["결합"]["열"] or []) if x["결합"]["열"] else "모두"))
                 if x.get("꼴다름") else ""), "경보")
        스 = [(k, v) for k, v in (기록.get("스프레드") or {}).items() if v]
        if not 스 or 판단["스프레드"] is None:
            continue
        끝이름, 큰 = max(스, key=lambda t: abs(t[1]["차"]))
        기록["스프레드최대"] = abs(큰["차"])
        if abs(큰["차"]) <= 판단["스프레드"]:
            continue
        자 = [v for v in (기록.get("기준자리u") or {}).values() if v is not None]
        끝글 = " · ".join("%s %s: 판가 %+.1f%% · 원가 %+.1f%%" % ({"위끝": "위 끝", "아래끝": "아래 끝"}[k], v["열"], v["판가변화"] * 100, v["원가변화"] * 100)
                        for k, v in 스)
        자글 = (" 손잡이마다 기준 자리 u 가 %.2f~%.2f 로 달라 같은 u 가 판가와 원가를 다른 분위에 놓는다." % (min(자), max(자))) if len(자) > 1 and max(자) - min(자) > 0.05 else ""
        if 기록.get("꼴출처") == "가정(사람)":
            신("짝 스프레드", 열쇠, abs(큰["차"]), 판단["스프레드"],
              "%s 무리(꼴 %s · 사람)를 끝으로 흔들면 판가와 원가 수준 변동률이 기준에서 최대 %.1f%%p 갈린다(%s).%s" % (열쇠, 기록["꼴"], abs(큰["차"]) * 100, 끝글, 자글))
            continue
        선택 = []
        for 꼴 in 짝꼴들:
            if 꼴 == 기록["꼴"]:
                선택.append(dict({"꼴": 꼴, "지금": True}, **(_분포요약(낸.get("표본주당") or []) or {})))
                continue
            if 꼴 == "같은변동률":
                새, 못 = 같은변동률손(가정, 같은분위무리[열쇠], _예측열(가정))
            else:
                새, 못 = 같은분위무리[열쇠], None
            if not 새:
                선택.append({"꼴": 꼴, "못함": 못})
                continue
            짝손 = {id(h) for h in 손들 if h.get("짝") == 열쇠}
            손2 = [h for h in 손들 if id(h) not in 짝손] + list(새)
            try:
                _, 표2, _ = 돌리기(가정, 손2, n, 시나리오, 씨앗)
                선택.append(dict({"꼴": 꼴}, **(_분포요약([s["주당"] for s in 표2]) or {})))
            except Exception as e:                   # noqa: BLE001
                선택.append({"꼴": 꼴, "못함": "%s" % e})
        기록["선택지"] = 선택
        선글 = " / ".join(("%s%s: P5 %s · P50 %s · P95 %s · 음수 판 %.1f%%" % (s["꼴"], "(지금)" if s.get("지금") else "", _쉼(s.get("P5")), _쉼(s.get("P50")),
                                                                         _쉼(s.get("P95")), (s.get("음수몫") or 0) * 100))
                         if "P5" in s else "%s: 셈 못 함(%s)" % (s["꼴"], s.get("못함")) for s in 선택)
        신("짝 스프레드", 열쇠, abs(큰["차"]), 판단["스프레드"],
          "%s 무리를 끝으로 흔들면 판가와 원가 수준 변동률이 기준에서 최대 %.1f%%p 갈린다(%s). 문턱 %.0f%%p(판단값 `짝스프레드문턱`).%s "
          "어떤 꼴로 흔들지 사람이 정한다. %s. 가정 `%s` 에 \"꼴\": \"같은분위\" 또는 \"같은변동률\" 을 적는다"
          "(같은분위 = 손잡이마다 같은 u 를 각 범위에 편다 · 같은변동률 = 판가와 원가를 같은 수준 변동률로 옮겨 스프레드를 기준에 묶는다)"
          % (열쇠, abs(큰["차"]) * 100, 끝글, 판단["스프레드"] * 100, 자글, 선글, " · ".join(기록.get("자리") or [열쇠])), "경보")


def _한쪽몫글(낸, 위):
    """판정 4회차. 기준 자리 경보 글의 몫을 실제 판 수로 적는다(「대부분」 이 아니라 「모두」 · n판). 위 = 기준보다 높은 쪽."""
    기준, 값 = 낸.get("기준주당"), 낸.get("표본주당") or []
    말 = "높은" if 위 else "낮은"
    if not isinstance(기준, (int, float)) or not 값:
        return "%d판 가운데 기준보다 %s 판이 한쪽에 몰렸다" % (낸.get("성공") or 0, 말)
    n = sum(1 for v in 값 if (v > 기준 if 위 else v < 기준))
    if n == len(값):
        return "%d판 모두 기준보다 %s" % (n, "높다" if 위 else "낮다")
    return "%d판 가운데 %d판(%.1f%%)이 기준보다 %s" % (len(값), n, n / len(값) * 100, "높다" if 위 else "낮다")


def _기준자리신호(낸, 손들, 신):
    """10차 결함 15. 기준 주당가치의 자리(분포 안 몫)가 판단값 `결합기준위치띠`(자체검사문턱.json) 밖이면 결합 신호에 경보를 세운다.
    끝에 붙은 손잡이는 지금 값(가감 0)의 범위 안 자리가 같은 띠 밖인 손잡이다(한쪽으로만 열린 범위는 자리 0 이하 또는 1 이상)."""
    자 = (낸.get("분포") or {}).get("기준위치")
    v = _설정파일("자체검사문턱.json").get("결합기준위치띠")
    v = v.get("값") if isinstance(v, dict) else v
    if not isinstance(자, (int, float)):
        return
    if not (isinstance(v, (list, tuple)) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v)):
        신("기준 자리", "분포", 자, None, "자체검사문턱.json 에 결합기준위치띠 가 없어 기준 자리를 판정하지 않았다(자리 %.0f%%)" % (자 * 100))
        return
    lo, hi = float(v[0]), float(v[1])
    if lo <= 자 <= hi:
        return
    끝 = 끝손잡이(손들, lo, hi)
    낸["끝손잡이"] = 끝
    쏠 = 쏠림손잡이(낸, 자 > hi)                          # 12차 한섬 Q2. 분산 몫이 작아도 분포를 민 손잡이를 이름으로 적는다
    약이름 = {h.get("이름") for h in 손들 if h.get("범위약")}           # 판정 7회차 H7-4. 분포를 민 손잡이의 범위 근거 약 표지
    if 쏠:
        낸["쏠림손잡이"] = 쏠
    신("기준 자리", "분포", 자, [lo, hi],
      "기준 주당가치가 결합 분포의 %.0f%% 자리다(띠 %.0f~%.0f%%, 판단값 `결합기준위치띠`). %s. 기준값이 근거 범위 끝에 붙은 손잡이: %s%s"
      % (자 * 100, lo * 100, hi * 100, _한쪽몫글(낸, 자 < lo),
         " · ".join("%s(자리 %.3f%s)" % (x["이름"], x["자리"], ", 범위 근거 약" if x.get("범위약") else "") for x in 끝[:5]) or "없음(범위 폭의 비대칭을 본다)",
         (". 분포를 이쪽으로 민 손잡이(회귀 계수 × 지금 값과 범위 가운데의 차, 기준 주당가치 대비): %s. 분산 몫은 폭을 나눈 것이라 이 쏠림을 말하지 않는다"
          % " · ".join("%s %+.1f%%(분산 몫 %.1f%%%s)" % (x["이름"], x["쏠림"] * 100, (x.get("분산몫") or 0) * 100,
                                                     ", 범위 근거 약" if x["이름"] in 약이름 else "") for x in 쏠[:3])) if 쏠 else ""), "경보")


def _밖쪽(h):
    """가산 · 배율 손잡이의 지금 값(가감 0 · 배율 1)이 근거 범위 밖이면 범위가 놓인 쪽(「위」 · 「아래」), 아니면 None."""
    방 = (h.get("손잡이") or {}).get("방식") or h.get("방식")
    a, b = h.get("하"), h.get("상")
    if 방 not in ("가산", "배율") or not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or b <= a:
        return None
    허 = 1e-6 * max(1.0, abs(a), abs(b))              # 판정 3회차 R5. 부동소수 잡음(예: -7.49e-08)은 범위 끝과 같다고 본다(판단값이 아니라 계산 허용오차)
    허 = max(허, _끝허용() * (b - a))                  # 판정 6회차 J6-3. 범위 폭의 판단값 `결합범위끝허용` 몫 안이면 범위 끝에 붙은 것(범위 밖으로 세지 않는다)
    if a > 허 or b < -허:
        return "위" if a > 허 else "아래"
    return None


def _끝허용():
    """판단값 `결합범위끝허용`(자체검사문턱.json). 없으면 0(종전 동작)."""
    v = _설정파일("자체검사문턱.json").get("결합범위끝허용")
    v = v.get("값") if isinstance(v, dict) else v
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 else 0.0


def _끝붙음(손들):
    """판정 6회차 J6-3. 지금 값이 근거 범위 밖이지만 `결합범위끝허용` 안이라 범위 끝에 붙은 것으로 본 손잡이 [(손잡이, 자리)]."""
    낸 = []
    for h in 손들:
        방 = (h.get("손잡이") or {}).get("방식") or h.get("방식")
        a, b = h.get("하"), h.get("상")
        if 방 not in ("가산", "배율") or not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or b <= a:
            continue
        if (a > 1e-6 * max(1.0, abs(a), abs(b)) or b < -1e-6 * max(1.0, abs(a), abs(b))) and not _밖쪽(h):
            낸.append((h, (0.0 - a) / (b - a)))
    return 낸


def _덮인뺌(덮인, 신):
    """판정 5회차 S5-1. `덮여죽음` 이 뺀 손잡이를 뺀손잡이 줄로 옮긴다. 범위 밖 표지는 줄에 남긴다(결합 경보에서는 빠지지만 넘긴 몫이 범위 물음으로 읽는다).
    뺀 손잡이가 있으면 참고 신호 하나를 낸다."""
    낸 = []
    for x in 덮인:
        h = x["원"]
        남 = [k for k in x["줄"] if k not in x["덮인줄"]]
        줄 = {"이름": h.get("이름"),
              "까닭": "뒤의 시나리오 손잡이(%s)가 이 손잡이가 민 줄 %s 을 보간 값으로 덮어쓴다%s. 결합에서 뺐다"
                      % (" · ".join("%s" % n for n in x["덮은손잡이"]) or "-", " · ".join(x["덮인줄"]),
                         (". 덮이지 않은 줄 %s 이 남긴 주당가치 변화는 끝에서 %.2f%% 로 홀로 최대변화 %.1f%% 의 %.1f%% 다(판단값 `결합덮임남은몫`)"
                          % (" · ".join(남), x["남은변화"] * 100, (h.get("최대변화") or 0) * 100,
                             x["남은변화"] / h["최대변화"] * 100 if h.get("최대변화") else 0)) if 남 else "(분포를 움직이지 않는다)"),
              "덮은손잡이": x["덮은손잡이"], "줄": x["줄"], "덮인줄": x["덮인줄"], "남은변화": x["남은변화"],
              "대상": ["%s" % d for d in (h.get("손잡이") or {}).get("대상") or []],
              "하": h.get("하"), "상": h.get("상"), "출처": h.get("출처"), "최대변화": h.get("최대변화"), "범위약": h.get("범위약")}
        쪽 = _밖쪽(h)
        if 쪽:
            줄["범위밖"] = "지금 값이 근거 범위 %s쪽 밖(범위 전체가 지금 값의 %s)" % ("아래" if 쪽 == "위" else "위", 쪽)
        낸.append(줄)
    if 낸:
        신("덮인 손잡이 뺌", "손잡이", len(낸), None,
          "뒤의 시나리오 손잡이가 민 줄을 덮어써 분포를 (거의) 움직이지 않는 손잡이 %d개를 결합에서 뺐다: %s. 그 줄은 시나리오 손잡이의 범위로 흔든다%s"
          % (len(낸), " · ".join("%s(덮인 줄 %s, 덮은 손잡이 %s, 남은 변화 %.2f%%)" % (x["이름"], " · ".join(x["덮인줄"]),
                                                                            " · ".join("%s" % n for n in x["덮은손잡이"]) or "-", x["남은변화"] * 100) for x in 낸),
             ". 뺀 손잡이 가운데 지금 값이 근거 범위 밖인 것은 넘긴 몫이 범위 물음으로 싣는다" if any(x.get("범위밖") for x in 낸) else ""))
    return 낸


def _범위밖신호(낸, 손들, 신):
    """11차 제일기획 21번 · 오뚜기 Q15. 지금 값(가감 0 · 배율 1)이 근거 범위 밖인 가산 · 배율 손잡이(매출 증가율 손잡이 포함)는 결합 표본이
    모두 지금 값의 한쪽에 서 분포를 옮긴다. 손잡이에 `범위밖` 표지를 달고 신호를 낸다. 거친 바퀴 최대변화가 판단값 `거친범위.결합범위밖경보`
    (정합설정.json) 이상인 손잡이가 있으면 경보, 그 밖은 참고. 문턱이 파일에 없으면 참고로만 낸다.
    판정 5회차 S5-1 · J5-1. 범위 근거가 약하다는 표지(`범위약`, 거친 바퀴의 범위밖약 · 범위 출처 약 · 순위 내림)가 있는 손잡이는 이 경보에서 떼어
    「범위 근거 약 손잡이」 참고 신호로 낸다. 범위가 예측을 대표한다는 근거가 약한데 「기준 주당가치는 이 범위 안 값이 아니다」 라고 하면
    사람이 기준값을 범위 쪽으로 옮기게 된다. 그 자리의 물음은 넘긴 몫 「범위 물음」 이 싣는다(`넘긴몫.결합범위물음`)."""
    전부 = [(h, _밖쪽(h)) for h in 손들 if _밖쪽(h)]
    # 판정 7회차 K7-3 Q19. 범위 밖 손잡이를 모두 이름과 함께 한 키에 싣는다(경보 글은 앞 여섯만 적는다). 뺀 손잡이의 범위 밖 표지도 함께
    목 = [{"이름": h.get("이름"), "대상": ["%s" % t for t in ((h.get("손잡이") or {}).get("대상") or h.get("대상") or ())], "쪽": 쪽,
          "하": h.get("하"), "상": h.get("상"), "최대변화": h.get("최대변화"), "결합": "넣음", **({"범위약": h["범위약"]} if h.get("범위약") else {})}
         for h, 쪽 in 전부]
    목 += [{"이름": x.get("이름"), "대상": x.get("대상"), "쪽": None, "하": x.get("하"), "상": x.get("상"), "최대변화": x.get("최대변화"), "결합": "뺌",
           **({"범위약": x["범위약"]} if x.get("범위약") else {})} for x in (낸.get("뺀손잡이") or []) if isinstance(x, dict) and x.get("범위밖")]
    if 목:
        낸["범위밖손잡이"] = 목
    끝 = _끝붙음(손들)
    끝글 = ((". 범위 끝에 붙은 손잡이(범위 밖으로 세지 않음, 판단값 `결합범위끝허용` %.1f%%): %s" % (_끝허용() * 100, " · ".join(
        "%s(자리 %.4f)" % (h.get("이름"), z) for h, z in 끝[:6]))) if 끝 else "")
    if not 전부:
        if 끝:
            신("범위 끝 손잡이", "손잡이", len(끝), None, "지금 값이 근거 범위 끝에 붙은 손잡이 %d개%s" % (len(끝), 끝글))
        return
    v = (_설정파일("정합설정.json").get("거친범위") or {}).get("결합범위밖경보")
    v = v.get("값") if isinstance(v, dict) else v
    # 판정 7회차 E6-2. 한 점에 가까운 범위이고 홀로 흔든 변화가 경보 문턱 미만인 손잡이는 경보 목록에서 떼어 참고로 적는다
    점 = [(h, 쪽) for h, 쪽 in 전부 if h.get("한점범위") and isinstance(v, (int, float)) and isinstance(h.get("최대변화"), (int, float)) and h["최대변화"] < v]
    밖 = [(h, 쪽) for h, 쪽 in 전부 if not h.get("범위약") and (h, 쪽) not in 점]
    약 = [(h, 쪽) for h, 쪽 in 전부 if h.get("범위약") and (h, 쪽) not in 점]
    if 점:
        신("한 점 범위 손잡이", "손잡이", len(점), v,
          "지금 값이 근거 범위 밖이지만 범위가 한 점에 가깝고 홀로 흔든 주당 변화가 작은 손잡이 %d개: %s. 범위 밖 경보에서 뺐다(판단값 `거친범위.한점근접폭` · `거친범위.결합범위밖경보`)"
          % (len(점), " · ".join("%s(최대변화 %.2f%%, %s)" % (h.get("이름"), h["최대변화"] * 100, h["한점범위"]) for h, _쪽 in 점)))
    이름들 = {id(h): 쪽 for h, 쪽 in 전부}
    for 원h, 저h in zip(손들, 낸.get("손잡이") or []):
        if id(원h) in 이름들:
            저h["범위밖"] = "지금 값이 근거 범위 %s쪽 밖(범위 전체가 지금 값의 %s)" % ("아래" if 이름들[id(원h)] == "위" else "위", 이름들[id(원h)])
    b = 낸.get("분포") or {}
    자글 = ((" (기준 자리 %.0f%% · 중앙값 비대칭 %+.1f%%)" % (b["기준위치"] * 100, b["비대칭"] * 100))
          if isinstance(b.get("기준위치"), (int, float)) and isinstance(b.get("비대칭"), (int, float)) else "")
    if 약:
        신("범위 근거 약 손잡이", "손잡이", len(약), None,
          "지금 값이 근거 범위 밖인 손잡이 %d개는 범위 근거가 약하다: %s. 결합 표본은 이 손잡이에서 지금 값의 한쪽에 서 분포를 그쪽으로 옮긴다%s. "
          "범위가 예측을 대표한다는 근거가 약해 기준 주당가치가 틀렸다고 단정하지 않는다. 이 범위가 예측을 대표하는지 묻는다(넘긴 몫 「범위 물음」)"
          % (len(약), " · ".join("%s(범위가 지금 값의 %s, 표지: %s)" % (h.get("이름"), 쪽, h["범위약"]) for h, 쪽 in 약[:4]), 자글))
    if not 밖:
        return
    큰 = [h for h, _쪽 in 밖 if isinstance(v, (int, float)) and isinstance(h.get("최대변화"), (int, float)) and h["최대변화"] >= v]
    신("지금 값 범위 밖 손잡이", "손잡이", len(밖), v,
      "지금 값이 근거 범위 밖인 손잡이 %d개: %s. 결합 표본은 이 손잡이에서 모두 지금 값의 한쪽에 서 분포가 그쪽으로 옮겨진다%s. "
      "기준 주당가치는 이 범위 안 값이 아니다(판단값 `거친범위.결합범위밖경보`%s)%s"
      % (len(밖), " · ".join("%s(범위가 지금 값의 %s%s)" % (h.get("이름"), 쪽, ", 한 점에 가까운 범위" if h.get("한점범위") else "") for h, 쪽 in 밖[:6]), 자글,
         (" %s 이상 %d개" % (v, len(큰))) if isinstance(v, (int, float)) else " 없음", 끝글), "경보" if 큰 else "참고")


def 끝손잡이(손들, lo, hi):
    """가산 · 배율 손잡이 가운데 지금 값(가감 0)의 범위 [하, 상] 안 자리가 [lo, hi] 밖인 것. 돌려주는 꼴은 [{이름, 대상, 하, 상, 자리}] 자리가 끝에서 먼 차례."""
    낸 = []
    for h in 손들:
        방 = (h.get("손잡이") or {}).get("방식") or h.get("방식")
        a, b = h.get("하"), h.get("상")
        if 방 not in ("가산", "배율") or not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or b <= a:
            continue
        자 = (0.0 - a) / (b - a)
        if 자 < lo or 자 > hi:
            낸.append({"이름": h.get("이름"), "대상": ["%s" % t for t in ((h.get("손잡이") or {}).get("대상") or h.get("대상") or ())],
                     "하": a, "상": b, "자리": 자})
            if h.get("범위약"):                              # 판정 5회차 J5-1. 범위 근거가 약한 손잡이는 끝 목록에 표지를 단다
                낸[-1]["범위약"] = h["범위약"]
    낸.sort(key=lambda x: -max(lo - x["자리"], x["자리"] - hi))
    return 낸


def 분석(가정, 가정경로=None, 시나리오="기준", n=None, 씨앗=1, 참고폭=False, 상위=None):
    """분포 · 분해 · 표본주당은 근거 범위 손잡이(WACC · g 포함)만. 참고폭이면 범위 없는 손잡이를 더한 분포를 `참고폭분포` 에 따로 낸다."""
    쓴표, 안든, 덮인 = [], [], []
    손들, 까닭 = 손잡이모으기(가정, 가정경로, 시나리오, False, 상위, 한표범위=쓴표, 안든=안든, 덮인=덮인)
    n = 판수(len(손들), n)
    신호 = []

    def 신(종류, 대상, 값, 문턱, 글, 등급="참고"):
        신호.append({"출처": 출처이름, "종류": 종류, "대상": 대상, "값": 값, "문턱": 문턱, "글": 글, "등급": 등급})
    try:
        짝글, 짝참고 = 짝묶기(손들, 가정경로, 가정)
    except Exception as e:                           # noqa: BLE001 — 짝을 못 읽으면 따로 흔들고 알린다
        짝글, 짝참고 = ["판가 · 원가 짝을 읽지 못했다(%s). 손잡이를 따로 흔들었다" % e], []
    for 글 in 짝글:
        신("판가 원가 짝 없음", "판매단가 손잡이", None, None, 글, "경보")
    for 글 in 짝참고:
        신("판가 원가 짝", "판매단가 손잡이", None, None, 글)
    판단 = 짝판단값()                                 # 8차 회차 3번. 짝 무리의 꼴(사람 판단 · 설정 기본)을 적용하고 끝의 스프레드 · 범위 넘침을 잰다
    try:
        열들 = _예측열(가정)
    except Exception:                                # noqa: BLE001
        열들 = []
    짝기록, 같은분위무리 = [], {}
    for 열쇠, 무리 in 짝무리들(손들).items():
        꼴, 꼴출처, 꼴경, 자리 = 무리꼴(가정, 무리, 판단)
        for 글 in 꼴경:
            신("짝 꼴", 열쇠, None, None, 글, "경보")
        기록 = {"열쇠": 열쇠, "자리": 자리, "꼴": 꼴, "꼴출처": 꼴출처}
        같은분위무리[열쇠] = list(무리)
        if 꼴 == "같은변동률":
            새, 못 = 같은변동률손(가정, 무리, 열들)
            if 새:
                for 옛h, 새h in zip(무리, 새):
                    손들[next(i for i, h in enumerate(손들) if h is 옛h)] = 새h
                무리 = 새
            else:
                기록.update(꼴="같은분위", 못한까닭=못)
                신("짝 꼴", 열쇠, None, None, "%s 무리를 「같은변동률」 로 흔들지 못해 「같은분위」 로 흔들었다: %s" % (열쇠, 못), "경보")
        try:
            기록.update(짝진단(가정, 무리, 시나리오, 열들, 판단))
        except Exception as e:                       # noqa: BLE001
            기록["진단못함"] = "%s" % e
        짝기록.append(기록)
    낸 = {"형식": 형식, "만든날": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "시나리오": 시나리오, "판": n, "씨앗": 씨앗,
         "손잡이": [{k: v for k, v in h.items() if k != "손잡이"} | {"대상": list(h["손잡이"]["대상"]), "방식": h["손잡이"].get("방식")} for h in 손들], "신호": 신호}
    if not 손들:
        신("손잡이 없음", "한 표", None, None, "범위 있는 손잡이가 없다(%s) — 거친 바퀴 한 표의 근거 범위를 먼저 채우거나 --참고폭 으로 ±10%% 참고 폭을 쓴다" % (까닭 or "한 표가 비었다"))
        return 낸, ""
    기준, 표본, 실패 = 돌리기(가정, 손들, n, 시나리오, 씨앗)
    값 = [s["주당"] for s in 표본]
    낸.update({"기준주당": 기준, "성공": len(표본), "실패": 실패,
              "분포": {"P5": 분위(값, 0.05), "P25": 분위(값, 0.25), "P50": 분위(값, 0.5), "P75": 분위(값, 0.75), "P95": 분위(값, 0.95), "최소": min(값) if 값 else None, "최대": max(값) if 값 else None,
                     "기준위치": (sum(1 for v in 값 if v <= 기준) / len(값)) if 값 else None, "비대칭": ((분위(값, 0.5) - 기준) / abs(기준)) if (값 and 기준) else None}})
    낸["분해"] = 분해(손들, 표본, 기준)
    # 판마다의 주당가치(성공한 판 · 뽑은 차례) — 읽는 쪽이 분포를 쌓아 볼 수 있게 남긴다(값을 다시 셈하지 않는다 · 2026-10-23)
    낸["표본주당"] = [round(v, 4) for v in 값]
    토 = sum(h.get("최대변화") or 0 for h in 손들 if h.get("최대변화") is not None)
    함께 = ((낸["분포"]["P95"] - 낸["분포"]["P5"]) / abs(기준)) if (값 and 기준) else None
    낸["대조"] = {"토네이도_최대변화합": 토 or None, "함께_P5~P95폭": 함께, "비": (함께 / 토) if (토 and 함께 is not None) else None,
               "뜻": "하나씩 잰 폭의 합(토네이도)과 함께 흔든 5~95 분위 폭 — 1 에서 멀수록 손잡이가 서로 물려 있다(또는 범위가 치우쳐 있다)"}
    if n and 실패 / n > 0.10:
        신("엔진 실패 비율", "표본", 실패 / n, 0.10, "%d판 가운데 %d판이 막혔다(가정오류 — g ≥ WACC · ROIC ≤ 0 따위) — 범위 조합이 엔진의 정의역을 벗어난다. 범위를 좁히거나 막힌 쪽 끝을 본다" % (n, 실패), "경보")
    d = 낸["분해"]
    if isinstance(d.get("상호작용비선형몫"), float) and d["상호작용비선형몫"] >= 0.20:
        신("상호작용 · 비선형 몫", "분해", d["상호작용비선형몫"], 0.20,
          "주당가치 변동의 %.0f%% 가 주효과 선형으로 설명되지 않는다(상호작용 · 비선형) — 하나씩 흔드는 토네이도가 못 보는 몫. 상위 쌍 %s"
          % (d["상호작용비선형몫"] * 100, " · ".join("%s×%s" % tuple(p["쌍"]) for p in d.get("쌍", [])[:2]) or "—"))
    for p in d.get("쌍", [])[:3]:
        if 쌍신호인가(p):
            신("쌍 상호작용", " × ".join(p["쌍"]), p["계수"], "주효과의 20%",
              "%s 와 %s 의 곱항이 각자 주효과의 %.0f%% — 둘은 따로 적을 수 없다(driver 묶음 · 딸린행). 하나를 축으로 삼으면 다른 하나를 같이 선언한다" % (p["쌍"][0], p["쌍"][1], p["주효과대비"] * 100))
            break
    낸["음수몫"] = (sum(1 for v in 값 if v <= 0) / len(값)) if 값 else None
    if 값 and 낸["분포"]["P5"] is not None and 낸["분포"]["P5"] <= 0:
        # 8차 회차 3번(N-5). 음수 판 몫이 판단값 `결합음수판문턱` 을 넘으면 참고가 아니라 경보
        높음 = 판단["음수판"] is not None and 낸["음수몫"] > 판단["음수판"]
        신("결합 분포 하단 0 이하", "P5", 낸["분포"]["P5"], 판단["음수판"],
          "근거 범위 조합의 5%% 분위 주당가치가 %.4g. 주당가치 0 이하 판이 %.1f%% 다(문턱 %s, 판단값 `결합음수판문턱`). 범위 안 조합에 주주가치 0 이 든다"
          "(레버리지 · 넓은 범위 · 짝 무리의 스프레드)%s"
          % (낸["분포"]["P5"], 낸["음수몫"] * 100, ("%.0f%%" % (판단["음수판"] * 100)) if 판단["음수판"] is not None else "없음",
             ". 분포를 14번에 싣기 전에 범위 · 짝 꼴을 본다" if 높음 else ""), "경보" if 높음 else "참고")
    _기준자리신호(낸, 손들, 신)                          # 10차 결함 15. 기준 주당가치가 분포 끝이면 경보(자체검사 ⑱ 과 같은 띠)
    낸["범위대조"] = 범위대조(쓴표, 가정경로)                # 8차 남은 몫. 회차 거친 바퀴 산출과 이 판이 쓴 한 표의 범위가 다르면 적는다
    뺀 = [dict({"이름": r["이름"], "까닭": r["뺀"], "최대변화": r.get("최대변화")},
              # 판정 7회차 J7-2. 근거 약 표지가 붙은 뺀 손잡이는 범위 물음으로 읽히게 표지를 함께 싣는다(넘긴 몫 `결합범위물음`)
              **({"약표지": r["약표지"], "범위약": r.get("범위약"), "대상": r.get("대상"), "하": _수(r.get("하오프셋")), "상": _수(r.get("상오프셋")),
                  **({"범위밖": "지금 값이 근거 범위 밖(범위의 자가 엔진 자와 다를 수 있다)"} if r.get("범위밖") else {})} if r.get("약표지") else {}))
          for r in 쓴표 if r.get("뺀")]
    뺀 += [{"이름": x["이름"], "까닭": x["까닭"], "최대변화": x.get("최대변화")} for x in 안든]          # 11차 오뚜기 Q15 · 제일기획 21번. 범위가 있는데 넣지 않은 줄도 까닭과 함께
    # 12차 코웨이 M3 · 한섬 Q3. 거친 바퀴 최대변화(홀로 흔든 주당 변화)를 싣는다. 0번 · 14번이 큰 차례로 이름을 적는다
    뺀 += _덮인뺌(덮인, 신)                              # 판정 5회차 S5-1. 뒤의 시나리오 손잡이가 덮어써 분포를 움직이지 않는 손잡이
    if 뺀:
        낸["뺀손잡이"] = 뺀
    다 = [h for h in 손들 if h.get("다시쓴범위")]
    if 다:                                              # 판정 7회차 J7-3. 다른자 손잡이를 엔진 자 범위로 다시 넣었다
        신("다시 쓴 손잡이", "손잡이", len(다), None,
          "판단 칸 범위의 자가 엔진이 읽는 자와 달라(다른자) 엔진 자 실적으로 다시 잰 범위로 넣은 손잡이 %d개: %s. 판단 칸 범위 대신 이 범위로 흔들었다"
          % (len(다), " · ".join("%s(%.4g ~ %.4g, %s)" % (h.get("이름"), h["다시쓴범위"].get("하"), h["다시쓴범위"].get("상"), h["다시쓴범위"].get("근거"))
                                for h in 다)))
    _범위밖신호(낸, 손들, 신)                            # 11차 제일기획 21번. 지금 값이 근거 범위 밖인 손잡이는 분포를 한쪽으로 옮긴다
    # 판정 7회차 J7-2. 근거가 약해 단정 경보 대신 범위 물음으로 내린 손잡이(결합에 넣은 것과 뺀 것)를 까닭과 함께 한곳에 싣는다
    약 = [{"이름": h.get("이름"), "대상": h.get("대상"), "까닭": h.get("범위약"), "결합": "넣음", "범위밖": h.get("범위밖"),
          **({"약표지": h["약표지"]} if h.get("약표지") else {})}
         for h in 낸.get("손잡이") or [] if h.get("범위약") and (h.get("범위밖") or h.get("약표지"))]
    약 += [{"이름": x["이름"], "대상": x.get("대상"), "까닭": x.get("범위약"), "결합": "뺌", "범위밖": x.get("범위밖"), "약표지": x["약표지"]}
          for x in 뺀 if x.get("약표지")]
    if 약:
        낸["근거약"] = 약
    if 낸["범위대조"].get("다름"):
        신("범위 대조", "거친 바퀴 산출", len(낸["범위대조"]["다름"]), 0, 낸["범위대조"]["글"])
    if 짝기록:
        낸["짝무리"] = 짝기록
        짝신호(가정, 짝기록, 같은분위무리, 손들, n, 시나리오, 씨앗, 판단, 낸, 신)
    if 판단["없음"]:
        까닭 = " · ".join([x for x in (까닭,) if x] + ["자체검사문턱.json 에 %s 이(가) 없어 그 판정을 건너뛰었다" % " · ".join(판단["없음"])])
    낸["할인율포함"] = sorted({"WACC" if "WACC" in "".join(map(str, h["손잡이"]["대상"])) else "g" for h in 손들
                           if any(("%s" % t).startswith("WACC") or "%s" % t == "212" for t in h["손잡이"]["대상"])})
    if 까닭:
        낸["알림"] = 까닭
    if 참고폭:                                        # 범위 없는 손잡이까지 참고 폭으로 — 따로 낸다(워크북은 위 분포만 쓴다)
        손2, _ = 손잡이모으기(가정, 가정경로, 시나리오, True, 상위)
        n2 = 판수(len(손2))
        기2, 표2, 실2 = 돌리기(가정, 손2, n2, 시나리오, 씨앗)
        v2 = [x["주당"] for x in 표2]
        낸["참고폭분포"] = {"손잡이": len(손2), "참고폭손잡이": sum(1 for h in 손2 if h.get("참고폭")), "판": n2, "성공": len(표2), "실패": 실2,
                       "분포": {q: 분위(v2, p) for q, p in (("P5", 0.05), ("P25", 0.25), ("P50", 0.5), ("P75", 0.75), ("P95", 0.95))} if v2 else None,
                       "뜻": "근거 범위가 없는 손잡이에 참고 폭(배율 ±10% · 가산 ±1%p)을 더한 분포 — 「범위 없는 칸이 더하는 폭」으로만 읽는다(레터 · 인터랙티브 분포가 아니다)"}
    return 낸, ""


def 범위대조(쓴표, 가정경로=None):
    """8차 남은 몫. 이 판이 쓴 한 표(거친 바퀴와 같은 입력으로 지금 가정에서 부른 것)의 줄 범위를 회차 거친 바퀴 산출(`_raw/거친바퀴.json`)과 견준다.
    낸다: {쓴것, 회차산출, 같음, 다름[], 회차에만[], 여기에만[], 글}. 결합 분포는 늘 쓴 쪽(지금 가정 · 같은 입력)의 범위다."""
    낸 = {"쓴것": "거친 바퀴와 같은 입력(동인 지도 · 웹조사 · 축배선 · 투자능력)으로 지금 가정에서 다시 부른 한 표의 범위", "회차산출": None,
         "같음": 0, "다름": [], "회차에만": [], "여기에만": []}
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "거친바퀴.json") if 가정경로 else None
    try:
        j = json.load(io.open(p, encoding="utf-8")) if (p and os.path.exists(p)) else None
    except ValueError:
        j = None
    if not isinstance(j, dict):
        낸["글"] = "회차 거친 바퀴 산출(_raw/거친바퀴.json)이 없어 견주지 못했다. %s를 썼다" % 낸["쓴것"]
        return 낸
    낸["회차산출"] = "_raw/거친바퀴.json"

    def 키(r):
        return tuple("%s" % d for d in (r.get("대상") or []))

    def 범(r):
        b = r.get("범위")
        return [float(b[0]), float(b[1])] if isinstance(b, (list, tuple)) and len(b) == 2 and all(_수(x) is not None for x in b) else None
    회 = {키(r): r for r in (j.get("표") or []) if isinstance(r, dict) and isinstance(r.get("손잡이"), dict) and 범(r)
         and not r.get("축아님") and not r.get("분해칸")}
    여 = {키(r): r for r in 쓴표 if 범(r)}
    for k, r in 여.items():
        if k not in 회:
            낸["여기에만"].append({"이름": r.get("이름"), "범위": 범(r), "범위출처": r.get("범위출처")})
            continue
        a, b = 범(회[k]), 범(r)
        if all(abs(x - y) <= 1e-9 * max(1.0, abs(x)) for x, y in zip(a, b)):
            낸["같음"] += 1
        else:
            낸["다름"].append({"이름": r.get("이름"), "회차범위": a, "회차출처": 회[k].get("범위출처"), "쓴범위": b, "쓴출처": r.get("범위출처")})
    낸["회차에만"] = [{"이름": r.get("이름"), "범위": 범(r)} for k, r in 회.items() if k not in 여]
    if 낸["다름"] or 낸["여기에만"] or 낸["회차에만"]:
        낸["글"] = ("회차 거친 바퀴 산출과 범위가 다르다(같음 %d · 다름 %d · 이 판에만 %d · 산출에만 %d). 결합은 %s를 썼다. 다름: %s"
                   % (낸["같음"], len(낸["다름"]), len(낸["여기에만"]), len(낸["회차에만"]), 낸["쓴것"],
                      " · ".join("%s [%.4g, %.4g] 대신 [%.4g, %.4g]" % (x["이름"], x["회차범위"][0], x["회차범위"][1], x["쓴범위"][0], x["쓴범위"][1])
                                 for x in 낸["다름"][:3]) or "없음"))
    else:
        낸["글"] = "회차 거친 바퀴 산출과 범위가 같다(%d줄)" % 낸["같음"]
    return 낸


def 시나리오범위글(값범위):
    """9차 결함 19. 시나리오 손잡이의 범위 글(가정 줄 단위). 「비관 0.50% ~ 낙관 2.42%(A-30 예측 열 평균 · 외 1줄)」. 값범위가 없으면 빈 글."""
    if not 값범위:
        return ""
    x = 값범위[0]
    비율 = max(abs(x["비관"]), abs(x["낙관"])) <= 1
    f = (lambda v: "%.2f%%" % (v * 100)) if 비율 else (lambda v: "%.4g" % v)
    return "비관 %s ~ 낙관 %s(A-%s %s%s)" % (f(x["비관"]), f(x["낙관"]), x["번호"], x.get("자") or "",
                                       (" · 외 %d줄" % (len(값범위) - 1)) if len(값범위) > 1 else "")


def 쓰기(낸, 가정경로, 낼=None):
    p = 낼 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "결합민감도.json")
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(낸, f, ensure_ascii=False, indent=1, default=str)
    return p


def 표찍기(낸):
    if "분포" not in 낸:
        for s in 낸["신호"]:
            print("  [%s] %s — %s" % (s["등급"], s["종류"], s["글"]))
        return
    b, k = 낸["분포"], 낸["기준주당"]
    print("결합민감도 — 손잡이 %d · %d판(성공 %d · 실패 %d) · 기준 주당 %s" % (len(낸["손잡이"]), 낸["판"], 낸["성공"], 낸["실패"], "{:,.0f}".format(k) if k else k))
    print("  분포 P5 %s · P25 %s · P50 %s · P75 %s · P95 %s · 기준 위치 %.0f%% · 비대칭 %+.1f%%" % tuple(["{:,.0f}".format(b[q]) for q in ("P5", "P25", "P50", "P75", "P95")] + [b["기준위치"] * 100, b["비대칭"] * 100]))
    d = 낸["분해"]
    if "주효과R2" in d:
        print("  주효과 R² %.2f · 상호작용 · 비선형 몫 %.0f%% · 쌍 포함 R² %s" % (d["주효과R2"], d["상호작용비선형몫"] * 100, ("%.2f" % d["쌍포함R2"]) if d["쌍포함R2"] is not None else "-"))
        값범 = {h.get("이름"): h.get("값범위") for h in 낸.get("손잡이") or () if h.get("값범위")}
        # 판정 6회차 J6-1. 요약글 「그 차이의 n%」 는 분산 몫(주효과 분산 ÷ 주당가치 분산)이다. 주효과 사이 몫(계수 제곱의 몫)과 이름을 갈라 둘 다 적는다
        print("    (분산 몫 = 이 손잡이 주효과 분산 ÷ 주당가치 분산. 요약글이 쓰는 값. 주효과 사이 몫 = 계수 제곱 ÷ 계수 제곱 합)")
        for t in d["주효과"][:8]:
            범글 = 시나리오범위글(값범.get(t["이름"])) or "%s" % ["%.4g" % x for x in t["범위"]]
            print("    %-36s 분산 몫 %5.1f%%  주효과 사이 몫 %5.1f%%  계수 %+.3f  범위 %s" % (
                t["이름"][:36], (t.get("분산몫") or 0) * 100, t["몫"] * 100, t["표준화계수"], 범글))
        for p in d["쌍"][:3]:
            print("    쌍 %s × %s  계수 %+.4f (주효과 대비 %.0f%% · 곱항 분산 몫 %.2f%%)" % (p["쌍"][0][:18], p["쌍"][1][:18], p["계수"], p["주효과대비"] * 100, p.get("곱항분산몫", 0) * 100))
    else:
        print("  분해 — %s" % d.get("건너뜀"))
    c = 낸["대조"]
    print("  대조 — 토네이도 최대변화 합 %s · 함께 P5~P95 폭 %s · 비 %s" % (("%.0f%%" % (c["토네이도_최대변화합"] * 100)) if c["토네이도_최대변화합"] else "-",
                                                     ("%.0f%%" % (c["함께_P5~P95폭"] * 100)) if c["함께_P5~P95폭"] is not None else "-", ("%.2f" % c["비"]) if c["비"] else "-"))
    if 낸.get("참고폭분포") and 낸["참고폭분포"].get("분포"):
        r = 낸["참고폭분포"]
        print("  참고폭 분포(따로) — 손잡이 %d(참고폭 %d) · P5 %s · P50 %s · P95 %s" % (r["손잡이"], r["참고폭손잡이"], *["{:,.0f}".format(r["분포"][q]) for q in ("P5", "P50", "P95")]))
    if 낸.get("범위대조"):
        print("  범위 대조: %s" % 낸["범위대조"].get("글"))
    if 낸.get("알림"):
        print("  알림 — %s" % 낸["알림"])
    for s in 낸["신호"]:
        print("  [%s] %s — %s" % (s["등급"], s["종류"], s["글"]))


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description=__doc__.split("\n")[0])
    ap.add_argument("가정")
    ap.add_argument("--낼")
    ap.add_argument("--시나리오", default="기준")
    ap.add_argument("--판", type=int, default=None, help="판 수(기본 max(300, 25 × 손잡이 수))")
    ap.add_argument("--씨앗", type=int, default=1)
    ap.add_argument("--참고폭", action="store_true", help="근거 범위 없는 손잡이에 참고 폭(배율 ±10%% · 가산 ±1%%p)을 더한 분포를 참고폭분포 에 따로 낸다")
    ap.add_argument("--상위", type=int, help="거친 바퀴 최대변화 상위 몇 개 손잡이만")
    a = ap.parse_args()
    if not os.path.exists(a.가정):
        print("가정 파일이 없다: %s" % a.가정)
        return 입력오류
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except ValueError as e:
        print("가정 JSON 파손 — %s" % e)
        return 입력오류
    낸, _ = 분석(가정, a.가정, a.시나리오, a.판, a.씨앗, a.참고폭, a.상위)
    print("→ %s" % 쓰기(낸, a.가정, a.낼))
    표찍기(낸)
    return 발견 if any(s["등급"] == "경보" for s in 낸["신호"]) else 통과


if __name__ == "__main__":
    sys.exit(main())
