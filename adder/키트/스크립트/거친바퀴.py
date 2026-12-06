# -*- coding: utf-8 -*-
"""거친 바퀴 — 가정 하나씩 흔들어 주당가치가 얼마나 움직이는지 순위를 낸다 (집대성 3-1 · 4단계).

**한 표 · 한 잣대(2026-10-17 S9-01 · 02 · 10 · 11 · 14 — `한표`)** — 축 후보(값이 든 가정 줄 · 212 · 219 · 7k5/7k3 · 선언 손잡이 · B1 · B2 축) ·
이름 손잡이(정상수준 · 고점구간 · 도달연도 — 수렴 구분 · RONIC) · 분해 파라미터(기준 배분 53s) · 판단 칸(동인 지도 · 없으면 동인진단)을 한 표에 싣고
모두 **근거가 허용하는 범위의 양 끝**으로 민다(범위 출처 차례는 `한표` 머리 · 키트 CLAUDE.md 「모델링 요청을 받으면」). 범위가 없는 손잡이는
「범위 없음」 목록(참고 — 엔진 기본 폭)으로 내리고 순위 · 문항에서 뺀다. 같은 대상의 줄은 한 줄, 같은 구분의 가동률 · 수율은 한 손잡이 ·
율 줄 정의역(가동률 × 수율 ≤ 1) · 축 아님 표지(WACC · 영구성장률 · 결과인 영구 마진) · 결정 3 한 번 · 위치 · 쏠림 · 문항마다 네 요소 뼈대와
선택지 값(`문항재료`). 옛 잣대(일률 폭 순위)는 `--일률폭`(대조용). `--시나리오값` 은 묶음마다 그 줄의 비관 · 낙관 값으로 뒤집은 실제 값 민감도(±5%).
**매출 동인 · 이름 손잡이의 근거(2026-10-18 S9R2 — `매출근거`)** — 증가율 매출 줄 · 판매량 수준 줄 · 매출성장 · 정상수준 · 고점구간 · 도달연도 · 가동률도
같은 잣대의 출처(엔진 4번 실적 · A3 공시 · 관측 시계열 · Narrative 근거 표 · 사이클 연수)를 쓴다. 범위 없이 참고 폭으로 ±5% 넘는 상위 3 은
범위 자체를 묻는 문항(`범위문항`)이다. 가정 곁 `_raw/` 의 매출구분판정 · 동인원천 · 앵커를 읽는다(`재료읽기` — `--` 없이 가정 경로로 찾는다).
**2026-10-18 S10R1** — 매출 근거의 구조 해는 A2 `앵커.구조단절후보` 와 사업결합 모름 · 매출 2배 해도 뺀다(N2 · `_구조해`). 범위 끝 판정의 허용폭은
`범위끝허용` 하나(범위 폭 5% · 소수 눈금이면 표시 4자리 한 단위 — 범위 밖 · 범위 확인 · 자체검사 ㊿ 이 같이 쓴다 · N4 · 연도 · 정수 눈금은 단위 항 없음 S10R2-N1).
반기 · 분기 기준일에서 잔여 기간 열 매출이 0 이하이거나
연환산비가 0.5~2.0 밖이면 「잔여 기간 매출을 어떻게 잡나」 문항(`잔여기간문항` — `잔여기간.문항` · 순위 밖)을 싣는다(N1).
**2026-12-01 변화점은 나란히** 변화점 후보(`_raw/변화점.json`)만으로는 매출 근거에서 해를 빼지 않는다. 범위 · 순위 · 문항은 종전 규칙으로 서고,
후보를 받아들이면(`관측.구조블록시작연도` 에 그 해를 적으면) 범위가 어떻게 되는지를 그 줄의 비고와 JSON `변화점곁` 에 나란히 싣는다(`_구조해` ⑥ · `_변화점곁`).
아래는 손잡이 꼴 · 축 적는 법 · 옛 잣대의 기본 후보 설명이다(한 표도 같은 손잡이를 쓴다).

흔드는 것도 계산도 엔진이 한다 — 축 하나가 엔진의 손잡이(`엔진/민감도.py` 의 `{이름, 대상, 방식, 폭}`) 하나다.
여기서는 후보를 고르고(값이 든 가정 줄 · 가정 파일이 선언한 손잡이 · 기본 손잡이) 손잡이마다 하 · 상 주당가치를 내어
순위를 매긴다. 회차마다 스크립트를 따로 짜다가 같은 돈을 두 번 넣은 일(펄어비스 — 영구 마진을 제 손으로 다시 냈다)이 있어
본체 도구로 둔다.

**영구기간 영업이익률은 결과다**(영구기간 열의 매출 · 원가 · 급여 · 상각). 흔든 판마다 영구 마진을 따로 다시 내지 않는다 —
흔든 줄이 영구기간 열에 닿으면 엔진이 그대로 영구가치까지 잇는다. 영구기간 영업이익률 자체를 흔들려면 `영구이익률` 축을 준다
(영구이익기준 = 입력인 이전본이면 A-213, 영구열이면 엔진 전용 가감 — `민감도.손잡이풀기("영구이익률")` 과 같다).

  python 스크립트/거친바퀴.py 가정.json                              # 기본 후보 전부 · 기준 시나리오
  python 스크립트/거친바퀴.py 가정.json --축 130 616+626:가산:0.05 212:가산:0.005 WACC WACC.베타u:배율:0.1
  python 스크립트/거친바퀴.py 가정.json --시나리오 비관 --폭 0.15 --출력 _raw/거친바퀴.txt --json _raw/거친바퀴.json
  python 스크립트/거친바퀴.py 가정.json --대안 구조나.json 구조다.json   # 멈춤 선택지 값 — 같은 엔진으로 값만

축 적는 법 — `대상[:방식[:폭]]`
  대상  가정 번호 — 열별 가정(`가정`)이면 그 시나리오의 예측 · 영구기간 열 전부, 한 값(`시점가정`)이면 그 값을 민다.
        `616+626` 처럼 + 로 이으면 한 손잡이로 함께 민다(묶음 손잡이).
        `WACC` 두 구간의 WACC 에 같은 폭을 직접 더한다(엔진 전용 — 워크북 식은 그대로) · `WACC.예측기간` · `WACC.영구기간`
        `WACC.<키>` 두 구간의 입력 하나(`WACC.베타u` · `WACC.국채수익률`) · `WACC.<구간>.<키>` 한 구간의 입력 하나
        `영구이익률` 영구기간 영업이익률 · 가정 파일 `민감도.손잡이` 의 이름(그 손잡이의 대상 · 방식 · 폭)
  방식  `가산`(값 ± 폭) / `배율`(값 × (1 ± 폭)) — 옛 이름 `배수` 도 받는다. 생략하면 비율 줄(좌표 지도의 단위 종류 —
        지도에 없는 줄은 값이 −1~1 안이면 비율로 본다) · 212 · WACC · 영구이익률은 가산, 나머지는 배율
  폭    숫자 하나면 대칭(±), `하,상` 두 개면 비대칭 오프셋(예: `850:가산:-0.02,0.01` · `213:가산:-0.03,0.01`)
기본 후보 — 그 시나리오에 숫자가 든 열별 가정 줄 전부(배분율 줄 134 · 138 · 142 · 168 · 172 · 702 는 뺀다 — 둘이 합해
  1 이라 하나만 밀면 비용이 시트 사이를 옮겨 갈 뿐이다) · A-212 · A-219(차 있으면) · 영구이익률 · WACC · 가정 파일의
  `민감도.손잡이`. 그 밖의 한 값 가정(연도 · 환율 · 지수 …)은 `--축` 으로 준다.
줄 이름 — `--워크북` 이나 가정 곁의 스캐폴드(`DCF_워크북_스캐폴드.xlsx` — 스캐폴드짓기가 회차 폴더에 낸다)의 12번 줄 이름을
  좌표 지도로 읽는다(`A-030 DRAM 판매량 증가율`). 없으면 번호만 적는다.
주당이 움직이지 않는 줄은 「이 판의 계산이 안 읽는 줄」이다 — 그 줄을 쓰지 않는 구조(빈티지 상각의 A-156 · 수준 경로 구분의
  증가율 줄 …)를 알려 준다.

동인 지도의 판단 칸(2026-10-16) — `--동인지도 _raw/동인지도.json`(없으면 가정 곁 `_raw/동인지도.json` 을 찾는다)이면 노드마다
  `판단칸[]`(번호 · 값 · 범위)을 범위 양 끝으로 밀어 주당가치 변동(`민감도` — 최대 변화율)을 재고, 근거 강도가 「추정」인 판단 칸 가운데
  **민감도 상위 3개이면서 ±5% 이상**만 `문항: true` 로 적는다(키트 CLAUDE.md 「모델링 요청을 받으면」). 값이 null 이면(E 는 범위만 낸다)
  가정 파일의 지금 값을 바탕으로, 그것도 없으면 범위 가운데를 잠정 값으로 두고 그 사실을 `비고` 에 적는다. 번호가 가정 번호가 아니면
  민감도 null · 비고. 결과는 동인 지도 파일의 판단 칸(민감도 · 문항)과 `--json` 의 `판단칸` 에 함께 적는다. 표의 줄에도 `민감도`(= 최대 변화)와
  `문항`(순위 3 안 ∩ ±5% 이상)을 단다.
  **범위 확인(S3R1-N2 · S3R2-N1 · 2026-10-17)** — 범위가 지금 값을 사이에 두지 않거나 지금 값의 ±50% 를 넘으면 `범위확인` 비고를 단다. **순위는 그대로다** —
  지금 값이 실적 범위 밖인 칸은 저자 가정이 실적을 벗어난 칸이라 가장 물어야 할 칸이다(결정 3). 문항이면 문항 문장 맨 앞에 「지금 값이 실적 범위 밖」을 싣는다.
  순위에서 빼는 것은 **척도 오류**뿐이다 — 칸의 `척도`(E 가 적는다 — 비율 · 배수 · 증가율 · 일수 · 금액 · 계수 · 비중 · 탄력성)가 그 가정 칸의 척도(`가정칸척도`)와
  다를 때. 판단 칸 글(통지)은 범위 확인 칸을 맨 앞에 싣는다.
  **구조 판단 칸(S3R2-N3)** — 칸에 `구조변경`(`{"원가줄": k, "수준지수": "자체"}`)과 `기본값` 이 있으면 그 구조로 바꾼 판에 그 번호를 기본값으로 채우고
  범위 양 끝으로 민다(물가로만 자라는 고정비 줄을 제 추세로 자라게 했을 때의 주당가치 변동 — 거친 바퀴의 기본 후보가 된다).

B1 축 후보(2026-10-16, S1 리뷰 — 결정 2 · 3 의 실행 품질) — `--웹조사 _raw/매출스트림_웹조사.json`(없으면 가정 곁 `_raw/` 의 것)을 읽어
  `scenario_axes[]` 가운데 **`가정번호`(본선이 3-1 배선 때 적는 칸 — `"034"` · `"616+626"`)가 있는 축**을 후보에 더한다(같은 대상의 기본 후보를 대신한다).
  축에 **`근거범위`**(`{"최저", "최고", "단위", "출처"}` — 관측치이지 시나리오 값이 아니다)가 있고 가정 줄과 같은 단위로 읽히면 **그 양 끝으로**
  밀고(한 표는 지금 값을 감싸지 않아도 그 값 그대로 — 범위 밖), 없으면 한 표에서는 범위 없음(참고 · 범위 문항 후보)이고 옛 잣대(`--일률폭`)만 일률 폭으로 민다(`폭출처`). **문항 여부는 거친 민감도(순위 3 안 ∩ ±5%)로만 정한다 — 신뢰도로 빼지 않는다.**
  신뢰도는 문항 문장에 싣는다(`문항문장` — 「근거 약 — 범위를 넓게 묻고 B2 보강을 이 문항에 묶는다」). 병합 합본이면 축의 `보강_B2`
  (B2 가 CP2 에서 채운 신뢰도 · 근거범위)도 문항 문장에 붙인다 — 같은 축의 보강이지 축 추가가 아니다(2026-10-16, S1 재리뷰). `가정번호` 가 없는 축은 순위에 못 들어간
  것이므로 `B1축_미배선[]` 에 이름 · 신뢰도와 함께 적는다(본선이 배선한다 — 조용히 빠지지 않게).

축 배선 파일(2026-10-16, S2-10 — 소유 하나) — **본선은 B1 합본에 `가정번호` 를 쓰지 않는다.** 합본은 B1 원본에서 다시 합치는 산출물이라
  병합을 다시 돌리면 본선이 적은 칸이 지워진다(실측: CRM 합본 축에 「034」 를 적고 재병합 → None). 배선은 본선 소유 `_raw/축배선.json`
  (`{"축": [{"이름", "가정번호", "국면": B1 · B2, "배선일", "근거"}]}`)에 적고, 이 도구가 합본의 축(`scenario_axes[]` — B1 · 보강_B2)과 B2 의
  새 축(`축추가[]` — 대상 · 근거 · 출처 · 신뢰도)을 이름으로 그 파일에 대어 읽는다. 파일의 번호가 합본의 `가정번호` 보다 먼저다(옛 회차의 합본
  `가정번호` 는 읽되 「축배선.json 으로 옮기라」고 적는다). `--배선 "축 이름=034" …` 이 그 파일에 적는다(덮지 않고 이름으로 갈아 끼운다).
  B2 새 축이 배선되지 않았으면 `B2축_미배선[]` 에 적는다.
  축의 근거 범위가 가정 줄과 정의가 다르면(축 단위의 꼴이 율 · 금액 · 물량으로 갈리거나, 축배선 줄에 `정의: 다름`, `--정의다름 "이름=까닭"`)
  범위 밖 판정 · 범위 끝으로 밀기를 하지 않고 「정의가 달라 견주지 않음」 목록(`견줌없음`)에 적는다(결함 34. 시간 기준 가동률 대 물량 기준 가동률).
  수준 범위(예: 천원/MT · USD/MT)를 누적 변동률 줄(6s3)이나 연율 줄(7k2)에 대려면 `--정의수준 "이름=까닭"`(7차 결함 4). 기준기간 수준 L0 로 나눠
  변동률 [최저 ÷ L0 − 1, 최고 ÷ L0 − 1] 로 바꾸고 수준이동으로 민다. L0 는 A3 계열(판가공시 · 원재료단가공시)의 기준 열 값이고, 못 찾으면
  `--기준수준 "이름=값"` 으로 사람이 적는다.

**자리 섞인 축(8차 결함 4)** 축 이름의 자리 조각(괄호 안, 없으면 이름을 · , / 「 및 」 으로 가른 것)이 매출 구분 이름 · 라인 이름에 대어 둘 이상의
  구분으로 갈리면, 이은 줄의 구분과 같은 자리의 원천 계열(`근거범위` · `근거범위_보조` · `근거범위들` 가운데 `이름` · `출처` 에 그 자리만 든 것)만 범위로 쓴다.
  못 가리면 범위를 대지 않고 `자리물음` 으로 올린다(정의 다름 축은 건너뛴다). `--배선` 때도 자리 섞인 축이면 경보한다.
**상각률 자 대조(8차 결함 16)** 156 이 범위 밖이면 엔진 자(상각 ÷ (기초 순장부 + 취득 · 대체의 절반))와 기말 잔액 자(상각 ÷ 기말 순장부)로
  실적을 다시 세어 비고 · 문항 문장에 싣는다(`자대조`). 값은 바꾸지 않는다.

종료 코드는 `종료코드.py` 규약 (0 통과 / 2 입력오류). 순위는 판정이 아니라 재료다 — 고르지 않는다.
"""

import argparse
import copy
import importlib
import io
import json
import os
import re
import sys
import time

_시작때 = time.time()                                  # 판정 6회차 O6-2. 이 실행보다 먼저 만든 뒤 단계 신호 파일을 가린다(기저율자리)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                     # noqa: BLE001
    pass
import dcf엔진 as E  # noqa: E402

try:
    from 종료코드 import 통과, 입력오류  # noqa: E402
except Exception:                                     # noqa: BLE001
    통과, 입력오류 = 0, 2

민 = importlib.import_module("엔진.민감도")             # 손잡이 — 움직이기 · 손잡이풀기 · 적용값 (같은 이름의 함수가 꾸러미를 가린다)
계 = importlib.import_module("엔진.계산")
시나리오목록 = E.시나리오목록
WACC구간 = E.WACC구간

# 기본 후보에서 빼는 줄 — 배분율(둘이 합해 1: 인건비 134 · 138 · 142 · 감가상각비 168 · 172 · 재료비 및 경비 702)
기본제외 = {"134", "138", "142", "168", "172", "702"}
가산폭기본 = {"212": 0.005}                              # 영구성장률은 ±0.5%p(엔진 기본 손잡이와 같다)
# 원가 줄의 금액을 정하는 가정 — 산식이 달라도 폭을 「그 줄 금액의 ±10%」로 맞춘다(S3-08 · 2026-10-17). 매출액비율 줄의 비율(80 · 84 · 88 · 92 ·
# 112 · 116 · 120)을 비율 줄이라고 가산 ±1%p 로 밀면 4.5% 줄이 ±22% 움직여 순위 위쪽을 매출액비율 줄이 차지하고, 물가연동 줄은 기준 금액(7k5 —
# 한 값)이라 기본 후보에 들지도 못했다. 설비 계수 7k1 · 지표 계수 7k8 · 기준 금액 7k5 도 배율로
원가배율 = ({"80", "84", "88", "92", "112", "116", "120"} | {"7%d%d" % (k, j) for k in range(1, 8) for j in (1, 5, 8)})
_옛방식 = {"배수": "배율"}


def _숫자(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


# ────────────────────────────────────────────────────────────── 줄 이름 · 단위 종류

def 줄표(가정경로=None, 워크북=None):
    """{가정 번호: 줄 이름} 과 {가정 번호: 단위 종류} — 회차의 스캐폴드(또는 주어진 워크북)의 12번을 좌표 지도로 읽는다.
    워크북이 없으면 이름은 비고, 단위 종류는 키트 견본 지도의 것(있으면)."""
    import 좌표                                                  # noqa: PLC0415
    이름, 종류 = {}, {}
    경로 = 워크북
    if 경로 is None and 가정경로:
        곁 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), 좌표.스캐폴드이름)
        경로 = 곁 if os.path.exists(곁) else None
    try:
        지 = 좌표.지도찾기(경로) if 경로 else 좌표.지도찾기()
        종류 = {int(k): v for k, v in (지.단위종류("12")[0] or {}).items()}
    except Exception:                                            # noqa: BLE001 — 지도가 없으면 값으로 가린다
        return 이름, 종류
    if 경로:
        try:
            import openpyxl                                      # noqa: PLC0415
            wb = openpyxl.load_workbook(경로, data_only=True)
            장 = 지.장(wb, "12")
            열 = 지.이름열ID("12")
            for 번, _행 in 장.줄들():
                v = 장.값(열, 번)
                if isinstance(v, str) and v.strip():
                    이름[번] = v.strip()
        except Exception:                                        # noqa: BLE001 — 이름이 없어도 순위는 낸다
            pass
    return 이름, 종류


def _이름(대상, 줄이름):
    """손잡이 대상 → 화면 이름. 번호면 「A-030 줄 이름」."""
    낸 = []
    for x in 대상:
        x = "%s" % x
        if x.isdigit():
            n = 줄이름.get(int(x))
            낸.append(("A-%03d %s" % (int(x), n)) if n else "A-%03d" % int(x))
        else:
            낸.append(x)
    return " + ".join(낸)


# ────────────────────────────────────────────────────────────── 축 → 손잡이

def _시점값(가정, 번호, 시나리오):
    벌 = (가정.get("시점가정") or {}).get(번호)
    if isinstance(벌, dict):
        return 벌.get(시나리오, 벌.get("공통"))
    return 벌


def _열값들(가정, 번호, 시나리오):
    """열별 가정의 그 시나리오 숫자 칸(실적 열 빼고) — 없으면 []."""
    벌 = (가정.get("가정") or {}).get(번호)
    if not isinstance(벌, dict):
        return []
    한 = 벌.get(시나리오, 벌.get("공통"))
    if not isinstance(한, dict):
        return []
    return [v for k, v in 한.items() if _숫자(v) and not str(k).endswith("A")]


def _비율인가(가정, 번호, 시나리오, 종류):
    if 번호 in ("212", "213"):
        return True
    if int(번호) in 종류:
        return 종류[int(번호)] == "비율"
    값들 = _열값들(가정, 번호, 시나리오) or [v for v in [_시점값(가정, 번호, 시나리오)] if _숫자(v)]
    return bool(값들) and all(-1 < v < 1 for v in 값들)


def 축읽기(글, 가정, 시나리오="기준", 폭=0.10, 가산폭=0.01, 종류=None):
    """`대상[:방식[:폭]]` → {"손잡이": 엔진 손잡이, "하", "상"} (하 · 상은 오프셋)."""
    종류 = 종류 or {}
    조각 = str(글).split(":")
    대상글 = 조각[0].strip()
    if not 대상글:
        raise ValueError("축 이름이 비었습니다: %r" % 글)
    방식 = _옛방식.get(조각[1].strip(), 조각[1].strip()) if len(조각) > 1 and 조각[1].strip() else None
    if 방식 not in (None, "가산", "배율"):
        raise ValueError("축 %s 의 방식 「%s」 는 가산 · 배율 가운데 하나여야 합니다" % (대상글, 방식))
    선언 = {h.get("이름"): h for h in ((가정.get("민감도") or {}).get("손잡이") or []) if isinstance(h, dict)}
    if 대상글 in 선언:
        h = 민.손잡이풀기(선언[대상글], 가정)
    elif 대상글 in ("WACC", "영구이익률", "영구성장률") or 대상글.lstrip("0") == "212":
        h = 민.손잡이풀기("영구성장률" if 대상글.lstrip("0") == "212" else 대상글, 가정)
    elif 민.이름손잡이(대상글, 가정) is not None:                 # S9-02 — 이름 손잡이(정상수준 · 고점구간 · 도달연도 · 유지종료연도 · RONIC · 가동률 · 유지율)
        h = 민.이름손잡이(대상글, 가정)
        if not h.get("대상"):
            raise ValueError("축 %s — 이 가정의 구조에는 그 이름 손잡이의 대상이 없습니다(수렴 구분 · 능력 구분 따위)" % 대상글)
    elif 대상글 in ("WACC.예측기간", "WACC.영구기간"):
        h = {"이름": "%s WACC" % 대상글.split(".")[1], "대상": [대상글], "방식": "가산", "폭": 0.005}
    elif 대상글.startswith("WACC."):
        쪽 = 대상글.split(".")
        키 = 쪽[-1]
        # 그 키가 숫자로 적힌 구간만 민다(없는 칸을 None 으로 채우지 않는다)
        구간들 = [g for g in ([쪽[1]] if len(쪽) == 3 else WACC구간)
                if _숫자(((가정.get("WACC") or {}).get(g) or {}).get(키))]
        if len(쪽) not in (2, 3) or not 구간들:
            raise ValueError("축 %s — WACC 에 그 입력(숫자)이 없습니다(WACC.<키> · WACC.<구간>.<키>)" % 대상글)
        h = {"이름": "WACC %s" % 키 if len(쪽) == 2 else "WACC %s %s" % (쪽[1], 키),
             "대상": ["WACC.%s.%s" % (g, 키) for g in 구간들], "방식": "배율"}
    else:
        번호들 = [x.strip() for x in 대상글.split("+") if x.strip()]
        if not all(x.isdigit() for x in 번호들):
            raise ValueError("축 「%s」 를 모릅니다 — 가정 번호(616+626) · WACC · WACC.<키> · WACC.<구간>.<키> · 영구이익률 · "
                             "민감도.손잡이 의 이름 가운데 하나입니다" % 대상글)
        번호들 = ["%d" % int(x) for x in 번호들]
        없는 = [x for x in 번호들 if x not in (가정.get("가정") or {}) and x not in (가정.get("시점가정") or {})]
        if 없는:
            raise ValueError("축 %s — 가정 파일에 없는 번호입니다(가정 · 시점가정): %s" % (대상글, " · ".join(없는)))
        같은 = [d for d in 선언.values() if ["%s" % x for x in (d.get("대상") or [])] == 번호들]
        if 같은:                                    # 선언한 손잡이와 대상이 같으면 그 손잡이(이름 · 방식 · 폭)
            h = 민.손잡이풀기(같은[0], 가정)
        else:
            h = {"이름": None, "대상": 번호들,
                 "방식": "배율" if 번호들[0] in 원가배율 else ("가산" if _비율인가(가정, 번호들[0], 시나리오, 종류) else "배율")}
    h = dict(h)
    if 방식:
        h["방식"] = 방식
    첫 = "%s" % h["대상"][0]
    # 화면의 폭을 %p 로 적을 손잡이 — 비율 줄(단위 종류). 지도가 모르는 한 값 가정(지수 · 연도 …)은 값으로 짐작하지 않는다
    비율 = (첫 in ("212", "213", "영구이익률가감") or 첫 in ("WACC.예측기간", "WACC.영구기간")
          or (첫.isdigit() and (종류.get(int(첫)) == "비율" if int(첫) in 종류
                               else (첫 in (가정.get("가정") or {}) and _비율인가(가정, 첫, 시나리오, 종류)))))
    if h.get("방식") == "값":                       # 값 목록 손잡이(역산 · 표2) — 거친 바퀴는 지금 값에서 민다
        h["방식"] = "가산"
    if len(조각) > 2 and 조각[2].strip():
        값 = [float(x) for x in 조각[2].split(",")]
        하, 상 = (-abs(값[0]), abs(값[0])) if len(값) == 1 else (값[0], 값[1])
    else:
        d = h.get("폭") if (h.get("폭") and 방식 in (None, h.get("방식"))) else None
        if d is None:
            d = 가산폭기본.get(h["대상"][0], 가산폭) if h["방식"] == "가산" else 폭
        하, 상 = -abs(d), abs(d)
    return {"손잡이": h, "하": 하, "상": 상, "글": 대상글, "비율": 비율}


def 축배선읽기(곳):
    """본선 소유 `_raw/축배선.json` → {축 이름: 항목}. 없으면 빈 사전."""
    if not 곳 or not os.path.exists(곳):
        return {}
    j = json.load(io.open(곳, "r", encoding="utf-8"))
    return {("%s" % x.get("이름")).strip(): x for x in (j.get("축") or []) if isinstance(x, dict) and x.get("이름")}


def 축배선적기(곳, 쌍들, 국면="B1"):
    """`--배선 "이름=034"` — 축배선 파일에 이름으로 갈아 끼운다(다른 축은 그대로). 국면은 이름이 합본의 `축추가[]` 에 있으면 B2."""
    import datetime
    j = json.load(io.open(곳, "r", encoding="utf-8")) if os.path.exists(곳) else {}
    j.setdefault("소유", "본선(3-1 배선) — 병합이 다시 돌아도 지워지지 않는다. 합본에 가정번호를 쓰지 않는다")
    축 = [x for x in (j.get("축") or []) if isinstance(x, dict)]
    for 쌍 in 쌍들:
        if "=" not in 쌍:
            raise ValueError("--배선 은 「축 이름=가정번호」 꼴입니다: %s" % 쌍)
        이름, 번 = [x.strip() for x in 쌍.rsplit("=", 1)]
        축 = [x for x in 축 if ("%s" % x.get("이름")).strip() != 이름]
        축.append({"이름": 이름, "가정번호": 번, "국면": 국면.get(이름, "B1") if isinstance(국면, dict) else 국면,
                  "배선일": datetime.date.today().isoformat()})
    j["축"] = 축
    os.makedirs(os.path.dirname(os.path.abspath(곳)), exist_ok=True)
    with io.open(곳, "w", encoding="utf-8", newline="\n") as f:
        json.dump(j, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return j


def 정의다름적기(곳, 쌍들, 값="다름"):
    """`--정의다름 "이름=까닭"`. 축배선 파일의 그 축 줄에 `정의: 다름` · `정의까닭` 을 적는다(줄이 없으면 오류. 먼저 `--배선`).
    `--정의환산 "이름=까닭"` 은 `정의: 환산` 을 적는다(2차 결함 20. 연 변동률 축을 누적 수준 줄에 지수누적으로 환산해 댄다. 사람의 판단).
    `--정의수준 "이름=까닭"` 은 `정의: 수준` 을 적는다(7차 결함 4. 수준 범위를 기준기간 수준 대비 변동률로 바꿔 댄다. 사람의 판단)."""
    j = json.load(io.open(곳, "r", encoding="utf-8")) if os.path.exists(곳) else {}
    축 = [x for x in (j.get("축") or []) if isinstance(x, dict)]
    for 쌍 in 쌍들:
        if "=" not in 쌍:
            raise ValueError("--정의%s 은 「축 이름=까닭」 꼴입니다: %s" % (값, 쌍))
        이름, 까닭 = [x.strip() for x in 쌍.split("=", 1)]
        줄 = [x for x in 축 if ("%s" % x.get("이름")).strip() == 이름]
        if not 줄:
            raise ValueError("축배선에 「%s」 줄이 없습니다. 먼저 --배선 으로 적습니다" % 이름)
        줄[0]["정의"], 줄[0]["정의까닭"] = 값, 까닭
    j["축"] = 축
    with io.open(곳, "w", encoding="utf-8", newline="\n") as f:
        json.dump(j, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return j


def 축배선칸적기(곳, 쌍들, 칸):
    """3차 결함 1 — `--환산꼴 "이름=수준이동|연율지속"` · `--짝 "이름=712+722"`. 축배선 파일의 그 축 줄에 `환산꼴` · `짝` 을 적는다(사람의 판단.
    줄이 없으면 오류. 먼저 `--배선`). 환산꼴은 정의 = 환산 인 줄에서만 읽힌다. 짝은 결합 민감도가 그 축과 함께 흔들 원가 가정 번호다."""
    j = json.load(io.open(곳, "r", encoding="utf-8")) if os.path.exists(곳) else {}
    축 = [x for x in (j.get("축") or []) if isinstance(x, dict)]
    for 쌍 in 쌍들:
        if "=" not in 쌍:
            raise ValueError("--%s 은 「축 이름=값」 꼴입니다: %s" % (칸, 쌍))
        이름, 값 = [x.strip() for x in 쌍.split("=", 1)]
        if 칸 == "환산꼴" and 값 not in 민.환산꼴들:
            raise ValueError("--환산꼴 의 값은 %s 가운데 하나입니다: %s" % (" · ".join(민.환산꼴들), 쌍))
        if 칸 == "기준수준":                                      # 7차 결함 4. 수준 축의 기준기간 수준(사람의 값)
            try:
                값 = float(값.replace(",", ""))
            except ValueError:
                raise ValueError("--기준수준 의 값은 숫자입니다(예: 폴리머 판가=2104): %s" % 쌍)
            if 값 <= 0:
                raise ValueError("--기준수준 의 값은 0 보다 커야 합니다: %s" % 쌍)
        if 칸 == "짝":
            번 = [x.strip() for x in 값.replace("A-", "").split("+") if x.strip()]
            if not 번 or not all(x.isdigit() for x in 번):
                raise ValueError("--짝 의 값은 「712+722」 꼴 가정 번호입니다: %s" % 쌍)
            값 = "+".join(번)
        줄 = [x for x in 축 if ("%s" % x.get("이름")).strip() == 이름]
        if not 줄:
            raise ValueError("축배선에 「%s」 줄이 없습니다. 먼저 --배선 으로 적습니다" % 이름)
        줄[0][칸] = 값
    j["축"] = 축
    with io.open(곳, "w", encoding="utf-8", newline="\n") as f:
        json.dump(j, f, ensure_ascii=False, indent=1)
        f.write("\n")
    return j


def B2축들(웹조사):
    """합본의 B2 새 축(`축추가[]` — 대상 · 근거 · 출처 · 신뢰도)을 축 후보 꼴로."""
    낸 = []
    for x in ((웹조사 or {}).get("축추가") or []):
        if isinstance(x, dict) and (x.get("대상") or x.get("name") or x.get("이름")):
            낸.append({"name": x.get("대상") or x.get("name") or x.get("이름"), "신뢰도": x.get("신뢰도"), "maps_to": x.get("maps_to"),
                      "근거범위": x.get("근거범위"), "_국면": "B2", "evidence": x.get("근거")})
    return 낸


def _단위꼴(단위):
    """근거 범위 · 축의 단위 글을 율 · 금액 · 물량 · None(모름)으로 가른다. 「원/톤」 처럼 금액과 물량이 함께 있으면 금액(단가)이다."""
    s = "%s" % (단위 or "")
    if not s.strip():
        return None
    if re.search(r"%|퍼센트|percent|비율|배\b|율", s, re.I):
        return "율"
    if re.search(r"원|달러|\$|USD|KRW|EUR|JPY|CNY|엔|위안|유로", s, re.I):
        return "금액"
    if re.search(r"톤|㎥|m3|m³|kg|MW|GW|kWh|MWh|GWh|배럴|대|개|명|건|장|척|세대", s, re.I):
        return "물량"
    return None


def _축자(ax):
    """판정 4회차 E30. B1 · B2 축이 잰 것(금액 · 물량 · 단가)을 축 이름 · 근거범위 이름 · 단위의 낱말(판단값 `거친범위.축자낱말`)로 가른다.
    한 갈래 낱말만 맞으면 그 갈래, 둘 이상이거나 없으면 None(가르지 않는다)."""
    낱 = 거친범위설정().get("축자낱말") or {}
    if not isinstance(낱, dict):
        return None
    범 = ax.get("근거범위") if isinstance(ax.get("근거범위"), dict) else {}
    글 = " ".join("%s" % x for x in (ax.get("name"), ax.get("이름"), 범.get("이름"), ax.get("unit"), 범.get("단위")) if x).lower()
    맞 = sorted(k for k, ws in 낱.items() if isinstance(ws, list) and any(isinstance(w, str) and w and w.lower() in 글 for w in ws))
    return 맞[0] if len(맞) == 1 else None


def _줄자(가정, 첫번):
    """판정 4회차 E30. 가정 매출 줄이 잰 것. 30 꼴(구분 s 의 증가율 줄)은 같은 구분의 34 꼴(판매단가 변동률) 줄이 0 아닌 값을 가지거나
    구조.매출구분[s].단가경로 = 수렴 이면 물량, 아니면 금액. 34 꼴 · 6s3 은 단가, 6s0 은 물량, 70 은 금액. 그 밖은 None."""
    n = "%s" % 첫번
    if n in 단가변동줄:
        return "단가"
    if n in 수준물량줄:
        return "물량"
    if n not in 증가율매출줄:
        return None
    s = 증가율매출줄[n]
    if s > 5:
        return "금액"
    단 = (가정.get("가정") or {}).get("%d" % (34 + 8 * (s - 1)))
    값 = []
    for v in ((단 or {}).values() if isinstance(단, dict) else []):
        값 += [x for x in ((v or {}).values() if isinstance(v, dict) else [v]) if _숫자(x)]
    구 = next((x for x in (((가정.get("구조") or {}).get("매출구분")) or []) if isinstance(x, dict) and "%s" % x.get("번호") == "%d" % s), {})
    return "물량" if (any(x != 0 for x in 값) or 구.get("단가경로") == "수렴") else "금액"


def 축정의다름(ax, 배선줄, a, 첫번, 가정=None):
    """B1 · B2 축의 근거 범위와 배선한 가정 줄이 같은 것을 잰 수라는 근거가 없는가. 돌려주는 것은 까닭 글(없으면 빈 글). 결함 34(2026-12-03 아세아시멘트).
    정의가 다르면 범위 밖 판정 · 범위 끝으로 밀기를 하지 않고 「정의 다름」 목록(`견줌없음`)으로 내린다. 판단 칸의 `정의다름` 과 같은 관례.
      ① 축배선 줄의 `정의` 가 「다름」 이다(본선이 적는다. `--정의다름 "축 이름=까닭"`. 가동률 시간 기준 대 물량 기준처럼 단위가 같아도 정의가 다른 둘)
      ② 축의 단위(`근거범위.단위` · 없으면 `unit`)의 꼴이 가정 줄의 꼴과 다르다. 율 줄(비율) 대 금액 · 물량 범위, 물량 줄 대 금액 범위"""
    줄 = 배선줄 if isinstance(배선줄, dict) else {}
    if ("%s" % (줄.get("정의") or "")).strip() == "다름":
        return "축배선 줄이 정의 다름으로 적음: %s" % (("%s" % (줄.get("정의까닭") or "")).strip() or "까닭 미기재")
    if ("%s" % (줄.get("정의") or "")).strip() in ("환산", "수준"):      # 2차 결함 20 · 7차 결함 4. 사람이 환산 · 수준 환산을 골랐다(B1축읽기가 댄다)
        return ""
    범 = ax.get("근거범위") if isinstance(ax.get("근거범위"), dict) else {}
    단위 = 범.get("단위") or ax.get("unit")
    if 축정의(ax) == "부분기간변동률":                     # 12차 한섬 Q15. 월간 · 분기 변동률 범위는 연 단위 가정 줄과 같은 자가 아니다
        return ("축 단위 「%s」 는 월간 · 분기 같은 부분 기간의 변동률이다. 가정 줄 A-%s 는 연 단위 줄이다(같은 자가 아니다). "
                "연간으로 잰 범위(근거범위_보조 · 근거범위들)를 대표 근거범위로 옮길지 사람이 정한다" % (단위, 첫번))
    축꼴 = _단위꼴(단위)
    줄꼴 = "율" if a.get("비율") else ("물량" if 첫번 in 수준물량줄 else None)
    if 축꼴 and 줄꼴 and ((줄꼴 == "율" and 축꼴 in ("금액", "물량")) or (줄꼴 == "물량" and 축꼴 == "금액")):
        return "축 단위 「%s」(%s) 대 가정 줄 A-%s(%s). 꼴이 다르다(같은 정의 · 단위의 범위가 아니다)" % (단위, 축꼴, 첫번, 줄꼴)
    # ③ 11차 제일기획 12번. 단위가 둘 다 율이어도 축이 총액 매출과 다른 수익 지표(영업총이익 따위) 위의 수이고 이은 줄이 매출 줄이면 정의가 다르다.
    #   낱말은 판단값 `거친범위.순액지표낱말`(정합설정.json)
    낱 = [w for w in (거친범위설정().get("순액지표낱말") or []) if isinstance(w, str) and w.strip()]
    if 낱 and ("%s" % 첫번 in 증가율매출줄 or "%s" % 첫번 in 단가변동줄 or "%s" % 첫번 in 수준물량줄 or "%s" % 첫번 == "매출성장"):
        글 = " ".join("%s" % x for x in (ax.get("name"), ax.get("이름"), ax.get("unit"), 범.get("단위")) if x)
        맞 = [w for w in 낱 if w.lower() in 글.lower()]
        if 맞:
            return ("축 「%s」 은 %s 위의 수다. 가정 줄 A-%s 는 매출(총액) 줄이다. 정의가 다르다(판단값 `거친범위.순액지표낱말`). "
                    "같은 정의로 환산한 범위가 있으면 `--정의환산` 으로 잇는다" % (ax.get("name") or ax.get("이름") or "이름 없음", 맞[0], 첫번))
    # ④ 판정 4회차 E30. 축이 잰 것(금액 · 물량 · 단가)과 가정 줄이 잰 것이 다르다. 금액 증가율 범위를 단가 줄이 따로 있는 물량 줄에 대면
    #   단가를 두 번 센다. 표지(`a["축정의다름"]`)와 물음을 달고 견줌없음으로 내린다(기준 위치 · 범위 밖 판정에 쓰지 않는다)
    if 가정 is not None:
        축자, 줄자 = _축자(ax), _줄자(가정, 첫번)
        if 축자 and 줄자 and 축자 != 줄자:
            물음 = ("축 「%s」 의 범위는 %s 증가율이고 가정 줄 A-%s 은 %s 줄이다%s. 이 범위를 그대로 대면 %s. "
                    "같은 것을 잰 범위로 바꿔 댈지(예: 금액 증가율에서 단가 몫을 뺀 범위), 축을 다른 줄에 이을지 사람이 정한다"
                    % (ax.get("name") or ax.get("이름") or "이름 없음", 축자, 첫번, 줄자,
                       "(같은 구분의 판매단가 줄이 값을 가진다)" if 줄자 == "물량" and "%s" % 첫번 in 증가율매출줄 else "",
                       "단가를 두 번 센다" if (축자, 줄자) == ("금액", "물량") else "잰 것이 달라 견줄 수 없다"))
            a["축정의다름"] = {"축자": 축자, "줄자": 줄자, "물음": 물음}
            return "축이 잰 것과 줄이 잰 것이 다르다(판단값 `거친범위.축자낱말`). " + 물음
    return ""


def 매출정의물음(가정경로):
    """11차 제일기획 3절. 손익계산서(OpenDART 재무 파일 `_raw/dart_재무_*.json`)에 총액 매출과 다른 수익 지표(판단값 `거친범위.순액지표낱말`.
    예: 영업총이익)가 있으면 물음을 낸다. 엔진 매출은 영업수익 총액이고 회사 · 업계의 외형 지표는 그 지표일 수 있다. 어느 분모 위에 축 · 원가율 ·
    회전일수 · 유사기업 비교를 세울지는 사람이 정한다(도구는 고르지 않는다). 낸다: [{이름, 계정, 태그, 파일, 물음}]. 넘긴몫이 원천 물음으로 싣는다."""
    낱 = [w for w in (거친범위설정().get("순액지표낱말") or []) if isinstance(w, str) and w.strip()]
    if not 낱 or not 가정경로:
        return []
    import glob as _glob                                              # noqa: PLC0415
    곁 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw")
    본 = {}
    for p in sorted(_glob.glob(os.path.join(곁, "dart_재무_*.json"))):
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for r in (d.get("list") or []) if isinstance(d, dict) else []:
            if not isinstance(r, dict) or r.get("sj_div") not in ("IS", "CIS"):
                continue
            이름 = ("%s" % (r.get("account_nm") or "")).strip()
            if 이름 and 이름 not in 본 and any(w.lower() in 이름.lower() for w in 낱):
                본[이름] = {"계정": 이름, "태그": r.get("account_id"), "파일": os.path.basename(p), "접수": r.get("rcept_no")}
    낸 = []
    for x in 본.values():
        x["이름"] = "매출 정의(총액 대 %s)" % x["계정"]
        x["물음"] = ("손익계산서에 「%s」(%s, 접수 %s)이 있다. 엔진 매출은 영업수익 총액이다. 매출 축 · 원가율 · 회전일수 · 유사기업 비교를 "
                   "총액과 이 지표 가운데 어느 위에 세울지 정한다(판단값 `거친범위.순액지표낱말`)" % (x["계정"], x.get("태그") or "태그 없음", x.get("접수") or "모름"))
        낸.append(x)
    return 낸


def 단가줄정의(가정, 번호):
    """2차 결함 20 — 가정 줄의 정의. 판매단가 변동률 6s3 은 구조.매출구분[s].단가입력 이 전년대비면 「연변동률」, 기준기간대비(기본)면 「누적」.
    증가율 경로의 34 꼴은 「연변동률」. 그 밖은 None(견주지 않는다)."""
    n = "%s" % 번호
    s = 단가변동줄.get(n)
    if s is None:
        return None
    if n == "%d" % (34 + 8 * (s - 1)):
        return "연변동률"
    구분 = next((x for x in (((가정.get("구조") or {}).get("매출구분")) or []) if isinstance(x, dict) and x.get("번호") == s), {}) or {}
    return "연변동률" if 구분.get("단가입력") == "전년대비" else "누적"


def _수준줄꼴(가정, 대상들):
    """7차 결함 4. 수준 범위를 받을 수 있는 줄의 꼴. 모두 기준기간 대비 누적 변동률 줄(6s3)이면 「누적」,
    모두 열마다의 연 변동률 줄(단위원가 변동률 7k2 · 34 꼴 · 전년대비 6s3)이면 「연율」, 그 밖은 None."""
    꼴 = set()
    for y in 대상들:
        n = "%s" % y
        정 = 단가줄정의(가정, n)
        if 정 == "누적":
            꼴.add("누적")
        elif 정 == "연변동률" or re.fullmatch(r"7[1-7]2", n):
            꼴.add("연율")
        else:
            return None
    return 꼴.pop() if len(꼴) == 1 else None


def _실적열들(가정):
    try:
        축 = importlib.import_module("엔진.읽개").축내기(가정)
        return [축.ID[i] for i in 축.실적]
    except Exception:                                             # noqa: BLE001
        return []


def _기준열(가정, s):
    """매출 구분 s 의 기준기간이 가리키는 실적 열 ID(누계는 마지막 실적 열, 직전회계연도는 마지막 FY…A). 그 밖은 None(사람이 --기준수준)."""
    실 = _실적열들(가정)
    if not 실:
        return None
    구 = next((x for x in (((가정.get("구조") or {}).get("매출구분")) or []) if isinstance(x, dict) and x.get("번호") == s), {}) or {}
    기 = 구.get("기준기간") or "직전회계연도"
    if 기 == "누계":
        return 실[-1]
    if 기 == "직전회계연도":
        fy = [c for c in 실 if re.fullmatch(r"FY\d{4}A", "%s" % c)]
        return fy[-1] if fy else None
    return None


def _열개월(열):
    """12차 한섬 Q16. 실적 열 ID 가 부분 기간(1H26A · 9M26A · 3Q26A 꼴)이면 누계 개월 수, 연 열(FY2025A)이나 모르는 꼴이면 None. 열 ID 꼴 규칙이다."""
    t = "%s" % (열 or "")
    if not t or re.fullmatch(r"FY\d{4}A?", t):
        return None
    m = re.match(r"(\d{1,2})M", t)
    if m:
        return int(m.group(1))
    if re.match(r"1H", t):
        return 6
    m = re.match(r"([1-4])Q", t)
    if m:
        return 3 * int(m.group(1))
    return None


def 수준환산(ax, 배선줄, a, 가정, 시나리오, 재료, lo, hi):
    """7차 결함 4. 수준 범위 [lo, hi](예: 천원/MT · USD/MT)를 기준기간 수준 L0 대비 누적 변동률 [lo ÷ L0 − 1, hi ÷ L0 − 1] 로 바꾼다.
    미는 방식은 수준이동(한 번 옮긴 수준을 잇는다). 누적 줄(6s3)은 예측 열 모두에, 연율 줄(7k2)은 첫 예측 열에만 걸어
    예측 끝의 누적 수준이 범위 끝에 닿게 한다. x = (1 + 범위 끝) ÷ (1 + 지금 누적) − 1.
    L0 차례: 축배선 줄 `기준수준`(사람), 근거범위 `기준수준`, A3 계열(누적 줄은 매출구분판정 P지표의 판가공시, 연율 줄은 축 이름과 같은
    원재료단가공시 · 판가공시)의 기준 열 값. 못 찾으면 까닭 글을 돌려준다(견주지 않음)."""
    대 = ["%s" % y for y in a["손잡이"]["대상"]]
    꼴 = _수준줄꼴(가정, 대)
    if 꼴 is None:
        return "축배선 정의 = 수준이나 가정 줄 A-%s 이 기준기간 대비 누적 변동률(6s3)이나 연 변동률(7k2) 줄이 아니라 수준 범위를 옮길 길이 없다" % " + A-".join(대)
    범 = ax.get("근거범위") if isinstance(ax.get("근거범위"), dict) else {}
    L0, 출처, 기준열 = None, None, None
    for 곳, 글 in ((배선줄 or {}, "축배선 기준수준(사람)"), (범, "근거범위 기준수준")):
        if _숫자(곳.get("기준수준")) and 곳["기준수준"] > 0:
            L0, 출처, 기준열 = float(곳["기준수준"]), 글, 곳.get("기준열") or "기준기간"
            break
    if L0 is None:
        A3 = (재료 or {}).get("A3") or {}
        판 = (재료 or {}).get("판정") or {}
        후보 = []
        if 꼴 == "누적":
            s = 단가변동줄.get(대[0])
            기준열 = _기준열(가정, s)
            P이름 = next((("%s" % x.get("P지표")).strip() for x in (판.get("구분") or [])
                        if isinstance(x, dict) and "%s" % x.get("매출구분") == "%s" % s and x.get("P지표")), None)
            목 = [x for x in (A3.get("판가공시") or []) if isinstance(x, dict)]
            if P이름:
                맞, _가 = 계열이름맞춤(P이름, [("%s" % (x.get("공시이름") or "")).strip() for x in 목])
                후보 = [x for x in 목 if ("%s" % (x.get("공시이름") or "")).strip() == 맞] if 맞 else []
            찾은글 = "A3 판가공시(매출구분판정 P지표 「%s」)" % P이름
        else:
            실 = _실적열들(가정)
            기준열 = 실[-1] if 실 else None
            목 = [x for x in (A3.get("원재료단가공시") or []) + (A3.get("판가공시") or []) if isinstance(x, dict)]
            이 = ax.get("name") or ax.get("이름") or ""
            맞, _가 = 계열이름맞춤(이, [("%s" % (x.get("공시이름") or "")).strip() for x in 목])
            후보 = [x for x in 목 if ("%s" % (x.get("공시이름") or "")).strip() == 맞] if 맞 else []
            찾은글 = "A3 원재료단가공시 · 판가공시(축 이름 「%s」)" % 이
        for x in 후보:
            v = (x.get("값") or {}).get(기준열) if 기준열 else None
            if _숫자(v) and v > 0:
                L0, 출처 = float(v), "A3 「%s」 %s" % (x.get("공시이름"), 기준열)
                if x.get("판가단절"):                              # 12차(src-20 알림). 판가 표 단절 표지(키가 없으면 건너뜀)
                    단 = x["판가단절"]
                    출처 += " · 판가 표 단절(%s)" % (단 if isinstance(단, str) else json.dumps(단, ensure_ascii=False)[:120])
                break
        if L0 is None:
            return ("축배선 정의 = 수준인데 기준기간 수준을 찾지 못함(%s · 기준 열 %s). `거친바퀴.py 가정.json --기준수준 \"%s=값\"` 으로 적는다"
                    % (찾은글, 기준열 or "모름", ax.get("name") or ax.get("이름")))
    c = (lo / L0 - 1.0, hi / L0 - 1.0)
    예측열 = list(민._예측누적년(가정)[0])
    if not 예측열:
        return "예측 열이 없어 수준 범위를 옮기지 못함"
    지금들 = []
    for n in 대:
        벌 = (가정.get("가정") or {}).get(n)
        한 = 벌.get(시나리오, 벌.get(민.공통키)) if isinstance(벌, dict) else None
        if not isinstance(한, dict):
            return "가정 줄 A-%s 의 %s 열 값이 없어 지금 누적 수준을 내지 못함" % (n, 시나리오)
        if 꼴 == "누적":
            끝 = [k for k in 예측열 if _숫자(한.get(k))]
            if not 끝:
                return "가정 줄 A-%s 에 예측 열 값이 없음" % n
            지금들.append(float(한[끝[-1]]))
        else:
            곱 = 1.0
            for k in 예측열:
                if _숫자(한.get(k)):
                    곱 *= 1.0 + float(한[k])
            지금들.append(곱 - 1.0)
    지금 = sum(지금들) / len(지금들)
    if 1.0 + 지금 <= 0:
        return "지금 누적 수준이 0 이하라 수준이동 x 를 낼 수 없음"
    열 = 예측열 if 꼴 == "누적" else 예측열[:1]
    글 = ("근거 범위 %s~%s%s(%s) · 기준기간 수준 %s(%s) 대비 변동률 %.4f~%.4f 로 바꿔 %s(축배선 정의: 수준)"
          % (lo, hi, (" " + 범["단위"]) if 범.get("단위") else "", 범.get("출처") or "출처 미기재", _짧게(L0), 출처, c[0], c[1],
             "예측 열 모두에 한 번 옮긴 수준으로 댐" if 꼴 == "누적" else "첫 예측 열에 걸어 예측 끝 누적 수준이 범위 끝에 닿게 댐"))
    개월 = _열개월(기준열) if 출처 and 출처.startswith("A3") else None
    if 개월 and 개월 < 12:
        글 += (" · 기준 열 %s 은 누계 %d개월 열이다. 연 단위로 잰 범위와 기간이 같은지(수준 값이면 무관, 기간 합계면 연환산 필요) 사람이 본다"
              % (기준열, 개월))
    return {"범위": c, "지금": 지금, "열": 열, "꼴": 꼴, "기준수준": L0, "기준열": 기준열, "기준개월": 개월, "글": 글}


def _범위끝글(lo, hi, 범, 비율):
    """10차 결함 14. 근거 범위 양 끝의 글. 비율 줄이고 단위가 % 이면 퍼센트로 적는다(소수 0.0255 에 % 를 붙여 「0.0255~0.06 %」 로 적지 않는다)."""
    단 = "%s" % ((범 or {}).get("단위") or "")
    if 비율 and _숫자(lo) and _숫자(hi) and re.search(r"%|퍼센트|percent", 단, re.I) and "%p" not in 단 and max(abs(lo), abs(hi)) <= 1:
        return "%.2f%%~%.2f%%" % (lo * 100, hi * 100)
    return "%s~%s%s" % (lo, hi, (" " + 단) if 단 else "")


def 축정의(ax):
    """B1 · B2 축 근거 범위의 정의 → 「연변동률」 · 「수준」 · 「누적」 · None. `근거범위.단위종류` 가 먼저, 없으면 단위 글(전년 · YoY · 연 증가 · 누적)."""
    범 = ax.get("근거범위") if isinstance(ax.get("근거범위"), dict) else {}
    종 = ("%s" % (범.get("단위종류") or "")).strip()
    if 종 in ("연증가율", "연변동률"):
        return "연변동률"
    if 종 in ("수준", "누적"):
        return 종
    글 = "%s %s" % (범.get("단위") or "", ax.get("unit") or "")
    if re.search(r"누적|기준\s*기간\s*대비|cumulative", 글, re.I):
        return "누적"
    # 12차 한섬 Q15. 「전년동월비(월간)」 · 「전년동기비(분기)」 는 해가 아니라 달 · 분기 같은 부분 기간의 변동률이다(연 변동률로 읽지 않는다)
    if re.search(r"월간|동월|전월|월별|분기|동기\s*비|monthly|month-on-month|MoM|quarter|QoQ", 글, re.I) \
            and re.search(r"전년|동월\s*비|동기\s*비|증감|변동|YoY|y/y|growth|change", 글, re.I) and not re.search(r"연간|annual", 글, re.I):
        return "부분기간변동률"
    if re.search(r"전년|YoY|y/y|연\s*증가|연\s*변동|연간\s*변동|annual", 글, re.I):
        return "연변동률"
    return None


# ── 8차 결함 4. 축 이름에 자리(사업장 · 공장 · 라인)가 둘 이상 섞인 축
#   「가동률(온산 NCC · 울산 폴리머)」 축을 울산 라인 줄(273)에 이었더니 대표 근거범위(온산 계열)를 댔다. 축 이름의 자리 조각을
#   가정의 매출 구분(이름 · 라인 이름)에 대어 둘 이상의 구분으로 갈리면 「자리 섞인 축」이다. 그때는 이은 줄의 구분과 같은 자리의
#   원천 계열(근거범위 · 근거범위_보조 · 근거범위들)만 범위 후보로 쓰고, 가릴 수 없으면 범위를 대지 않고 물음(`자리물음`)으로 올린다.
def _자리낱말(글):
    """자리 조각을 낱말로(두 글자 이상). 「및」 은 이음말이라 뺀다."""
    return [w for w in re.split(r"[\s·,/()（）\[\]・:]+", "%s" % (글 or "")) if len(w) >= 2 and w != "및"]


def 축자리조각(이름):
    """축 이름의 괄호 안(없으면 이름 전체)을 · , / 「 및 」 으로 가른 조각. 둘 미만이면 빈 목록."""
    m = re.search(r"[(（]([^()（）]*)[)）]", "%s" % (이름 or ""))
    속 = m.group(1) if m else "%s" % (이름 or "")
    조각 = [x.strip() for x in re.split(r"\s*[·,/・]\s*|\s+및\s+", 속) if x.strip()]
    return 조각 if len(조각) >= 2 else []


def _구분자리글(가정):
    """{구분 번호: 구분 이름 + 라인 이름들}."""
    낸 = {}
    for x in (((가정.get("구조") or {}).get("매출구분")) or []):
        if isinstance(x, dict) and x.get("번호") is not None:
            글 = [("%s" % (x.get("이름") or ""))] + [("%s" % (l.get("이름") or "")) for l in (x.get("라인") or []) if isinstance(l, dict)]
            낸[x["번호"]] = " ".join(글)
    return 낸


def _구분이름(가정, s):
    return next((("%s" % (x.get("이름") or "")) for x in (((가정.get("구조") or {}).get("매출구분")) or []) if isinstance(x, dict) and x.get("번호") == s), "")


def _줄구분(가정, 번호):
    """가정 줄 번호가 속한 매출 구분 s(모르면 None). 가동률 · 수율 · 증가율 · 판가 · 판매량(6s0~6s9) · 라인 능력(668+2j · 669+2j)."""
    n = "%s" % 번호
    for 표 in (가동률줄, 증가율매출줄, 단가변동줄, 수준물량줄):
        if n in 표:
            return 표[n]
    if n.isdigit():
        v = int(n)
        if 277 <= v <= 377 and (v - 277) % 25 == 0:
            return (v - 277) // 25 + 1
        if 610 <= v <= 659:
            return (v - 600) // 10
        if v >= 668 and v <= 699:
            j = (v - 668) // 2 + 1
            for x in (((가정.get("구조") or {}).get("매출구분")) or []):
                if isinstance(x, dict) and any(isinstance(l, dict) and l.get("번호") == j for l in (x.get("라인") or [])):
                    return x.get("번호")
    return None


def _조각구분(조각, 구분글):
    """자리 조각 하나를 받아 그 조각의 낱말이 가장 많이 든 구분 번호(하나일 때만, 아니면 None)."""
    낱 = _자리낱말(조각)
    점 = {s: sum(1 for w in 낱 if w in 글) for s, 글 in 구분글.items()}
    큰 = max(점.values()) if 점 else 0
    고른 = [s for s, v in 점.items() if v == 큰 and v > 0]
    return 고른[0] if len(고른) == 1 else None


def _범위후보들(ax):
    """축의 원천 범위 계열 후보 [(칸, 범위 dict)]. 대표 `근거범위` 와 `근거범위_보조` · `근거범위들`(dict 또는 목록)."""
    낸 = []
    for 키 in ("근거범위", "근거범위_보조", "근거범위들"):
        v = ax.get(키)
        for x in (v if isinstance(v, list) else [v]):
            if isinstance(x, dict) and _숫자(x.get("최저")) and _숫자(x.get("최고")):
                낸.append((키, x))
    return 낸


def 축자리(ax, 가정, 대상):
    """자리 섞인 축이면 {조각, 조각구분, 줄구분, 고른, 후보, 까닭} · 아니면 None.
    고른 = 이은 줄의 구분과 같은 자리 하나에만 닿는 원천 계열(범위 dict) · 못 가리면 None(까닭에 왜)."""
    이름 = ax.get("name") or ax.get("이름") or ""
    조각 = 축자리조각(이름)
    if not 조각:
        return None
    구분글 = _구분자리글(가정)
    조구 = [_조각구분(c, 구분글) for c in 조각]
    if len({s for s in 조구 if s is not None}) < 2:            # 조각이 모두 한 구분(제품 이름 · HDPE · PP)이거나 구분에 대지 못함. 자리 섞인 축이 아니다
        return None
    줄들 = {_줄구분(가정, y) for y in 대상}
    줄s = next(iter(줄들)) if len(줄들) == 1 else None
    낱 = [set(_자리낱말(c)) for c in 조각]
    가름 = [w - set().union(*[낱[j] for j in range(len(낱)) if j != i]) for i, w in enumerate(낱)]   # 다른 조각에 없는 낱말만
    후보 = []
    for 칸, 범 in _범위후보들(ax):
        글 = " ".join("%s" % (범.get(k) or "") for k in ("이름", "출처", "공시이름", "자리"))
        닿은 = [i for i in range(len(조각)) if any(w in 글 for w in 가름[i])]
        자 = 조구[닿은[0]] if len(닿은) == 1 else None
        후보.append({"칸": 칸, "범위": 범, "조각": [조각[i] for i in 닿은], "구분": 자})
    낸 = {"축": 이름, "조각": 조각, "조각구분": 조구, "대상": ["%s" % y for y in 대상], "줄구분": 줄s,
         "후보": [{"칸": h["칸"], "최저": h["범위"].get("최저"), "최고": h["범위"].get("최고"), "조각": h["조각"], "구분": h["구분"]} for h in 후보],
         "고른": None, "까닭": ""}
    if 줄s is None:
        낸["까닭"] = "이은 줄 A-%s 이 어느 매출 구분(자리)의 줄인지 가리지 못함" % " + A-".join(낸["대상"])
        return 낸
    맞 = [h for h in 후보 if h["구분"] == 줄s]
    if len(맞) == 1:
        h = 맞[0]
        낸["고른"] = dict(h["범위"], 출처=h["범위"].get("출처") or "축 「%s」 의 %s(%s)" % (이름, h["칸"], h["범위"].get("이름") or " · ".join(h["조각"])))
        낸["고른칸"] = h["칸"]
        낸["까닭"] = "이은 줄은 구분 %s(%s) · 같은 자리의 원천 계열 %s %s~%s 를 씀" % (
            줄s, _구분이름(가정, 줄s), h["칸"], h["범위"].get("최저"), h["범위"].get("최고"))
        return 낸
    낸["까닭"] = ("이은 줄은 구분 %s(%s)인데 같은 자리의 원천 계열이 %s. 축 이름의 자리 %s 가운데 어느 계열을 댈지 사람이 정한다"
               "(그 자리 계열을 근거범위_보조 · 근거범위들 에 「이름」 과 함께 적거나, 축을 자리마다 나눠 배선한다)" % (
                   줄s, _구분이름(가정, 줄s), "없음" if not 맞 else "%d개로 갈림" % len(맞), " · ".join(조각)))
    return 낸


_환율축꼴 = re.compile(r"환율|exchange\s*rate|\bFX\b|원\s*/\s*[가-힣A-Z]|[A-Z]{3}\s*/\s*[A-Z]{3}", re.I)
_환산축꼴 = re.compile(r"원화|KRW|환산|reporting\s*currency|translated", re.I)


def 축겹침(웹조사, 배선=None, 가정=None):
    """12차 코웨이 Q16. 표시 통화로 환산한 매출 증가율 축(단위 · 이름에 원화 · KRW · 환산)은 환율 변동을 이미 품는다. 같은 합본에 환율 축이 있으면
    둘을 함께 배선할 때 환율 효과를 두 번 센다. 짝마다 {원화축, 환율축, 둘다배선, 물음}. 값 · 범위는 바꾸지 않는다(사람이 하나를 고르거나 원화 축을
    현지 통화 증가율로 바꾼다). 글 꼴 규칙이다(판단값 아님)."""
    배선 = 배선 or {}
    축들 = [x for x in ((웹조사 or {}).get("scenario_axes") or []) + B2축들(웹조사) if isinstance(x, dict)]

    def 글(x):
        범 = x.get("근거범위") if isinstance(x.get("근거범위"), dict) else {}
        return " ".join("%s" % v for v in (x.get("name"), x.get("이름"), x.get("unit"), 범.get("단위")) if v)

    def 이름(x):
        return ("%s" % (x.get("name") or x.get("이름") or "")).strip()

    def 배선됨(x):
        줄 = 배선.get(이름(x)) or {}
        return bool(("%s" % (줄.get("가정번호") or x.get("가정번호") or "")).strip())
    환 = [x for x in 축들 if _환율축꼴.search(글(x))]
    원 = [x for x in 축들 if x not in 환 and _환산축꼴.search(글(x))]
    표 = 거친범위설정().get("통화지역") or {}

    def 통화(x):                                              # 판정 7회차 K7-3. 축 이름 · 단위 낱말로 가른 통화 집합(판단값 `거친범위.통화지역`)
        t = 글(x).lower()
        return {c for c, 낱 in 표.items() if isinstance(낱, list) and any(isinstance(w, str) and w and w.lower() in t for w in 낱)}
    낸 = []
    for a in 원:
        for b in 환:
            ca, cb = 통화(a), 통화(b)
            if ca and cb and not (ca & cb):                    # 통화 · 지역이 다른 축끼리는 짝짓지 않는다(어느 한쪽을 못 가르면 종전대로 짝짓는다)
                continue
            둘 = 배선됨(a) and 배선됨(b)
            낸.append({"원화축": 이름(a), "환율축": 이름(b), "둘다배선": 둘,
                       "물음": "축 「%s」 은 표시 통화로 환산한 증가율이라 환율 변동을 품는다. 축 「%s」 와 %s 환율 효과를 두 번 센다. "
                               "같은 지역 · 통화인지 보고, 하나만 쓰거나 원화 축을 현지 통화 증가율로 바꿀지 사람이 정한다"
                               % (이름(a), 이름(b), "함께 배선돼" if 둘 else "함께 배선하면")})
    return 낸


def 배선자리경보(웹조사, 가정, 쌍들):
    """`--배선` 단계 경보. 축 이름에 둘 이상 자리가 섞인 축을 한 줄에 이으면 알린다. 돌려주는 것은 글 목록."""
    원 = {}
    for x in ((웹조사 or {}).get("scenario_axes") or []) + B2축들(웹조사):
        if isinstance(x, dict):
            원.setdefault(("%s" % (x.get("name") or x.get("이름") or "")).strip(), x)
    L = []
    for 쌍 in 쌍들 or []:
        if "=" not in 쌍:
            continue
        이름, 번 = [x.strip() for x in 쌍.rsplit("=", 1)]
        번호들 = [x.strip() for x in 번.replace("A-", "").split("+") if x.strip().isdigit()]
        자 = 축자리(원.get(이름) or {"name": 이름}, 가정, 번호들)
        if 자:
            L.append("경보(축 자리 섞임) 「%s」 = A-%s. 축 이름에 자리 %s 가 섞였다. %s" % (
                이름, " + A-".join(번호들), " · ".join(자["조각"]), 자["까닭"] + ("" if 자.get("고른") else ". 범위를 대지 않고 물음으로 올린다")))
    return L


def B1축읽기(웹조사, 가정, 시나리오="기준", 폭=0.10, 가산폭=0.01, 종류=None, 배선=None, 재료=None):
    """B1(합본) 축 후보 · B2 새 축 → (축 목록, 미배선 [{이름, 신뢰도, maps_to, 국면}]). 가정 번호가 있는 축만 축이 된다 — 번호는 본선 소유
    `_raw/축배선.json`(배선)이 먼저, 없으면 합본 축의 옛 `가정번호` 칸(S2-10).
    근거범위가 있고 단위가 맞으면(비율 줄 = |값| ≤ 1 인 비율, 그 밖 = 같은 수준의 값) 범위 양 끝으로 민다 — 오프셋 = 끝 − 지금 값."""
    축, 미배선 = [], []
    배선 = 배선 or {}
    for ax in [dict(x, _국면="B1") for x in ((웹조사 or {}).get("scenario_axes") or []) if isinstance(x, dict)] + B2축들(웹조사):
        이름 = ax.get("name") or ax.get("이름") or "(이름 없음)"
        줄 = 배선.get(("%s" % 이름).strip())
        옛칸 = bool(ax.get("가정번호")) and not 줄
        번 = ("%s" % ((줄 or {}).get("가정번호") or ax.get("가정번호") or "")).replace("A-", "").strip()
        번호들 = [x.strip() for x in 번.split("+") if x.strip().isdigit()]
        보 = ax.get("보강_B2") if isinstance(ax.get("보강_B2"), dict) else {}
        정보 = {"이름": 이름, "신뢰도": ax.get("신뢰도"), "maps_to": ax.get("maps_to"), "근거범위": ax.get("근거범위"), "국면": ax.get("_국면")}
        if 옛칸:
            정보["배선출처"] = "합본의 가정번호 칸(옛 꼴) — 재병합에 지워지니 _raw/축배선.json 으로 옮기십시오(--배선)"
        if 보.get("신뢰도") or 보.get("근거범위"):              # B2 보강(병합 합본의 `보강_B2`) — 사람이 본 B1 값은 그대로, 보강은 문장에 싣는다
            정보["B2보강"] = {k: 보.get(k) for k in ("신뢰도", "근거범위") if 보.get(k)}
        if not 번호들 or any(x not in (가정.get("가정") or {}) and x not in (가정.get("시점가정") or {})
                           for x in ["%d" % int(y) for y in 번호들]):
            미배선.append(정보)
            continue
        try:
            a = 축읽기("+".join(번호들), 가정, 시나리오, 폭, 가산폭, 종류)
        except ValueError as e:
            미배선.append(dict(정보, 까닭="%s" % e))
            continue
        # 8차 결함 4. 자리 섞인 축은 이은 줄과 같은 자리의 계열만 범위 후보. 정의 다름으로 적은 축은 범위를 쓰지 않으니 건너뛴다
        자 = 축자리(ax, 가정, a["손잡이"]["대상"]) if ("%s" % ((줄 or {}).get("정의") or "")).strip() != "다름" else None
        if 자:
            정보["자리"] = 자
            정보["근거범위"] = 자.get("고른")
            ax = dict(ax, 근거범위=자.get("고른"))
            if not 자.get("고른"):
                a["자리물음"] = 자["까닭"]
        범 = ax.get("근거범위") if isinstance(ax.get("근거범위"), dict) else {}
        lo, hi = 범.get("최저"), 범.get("최고")
        # 비율 줄인데 근거 범위가 퍼센트로 적힌 축(「단위: %」 · −5.0~−4.0)은 소수로 바꿔 견준다(2026-10-23 실측 — 단위가 다르다고 「범위 없음」 이 됐다)
        if a.get("비율") and _숫자(lo) and _숫자(hi) and re.search(r"%|퍼센트|percent", "%s" % (범.get("단위") or ""), re.I) \
                and "%p" not in ("%s" % 범.get("단위")) and max(abs(lo), abs(hi)) > 1:
            lo, hi = lo / 100.0, hi / 100.0
        지금 = _지금값(가정, a["손잡이"]["대상"][0], 시나리오)
        a["폭출처"] = "일률 폭(근거 범위 없음)"
        다름글 = 축정의다름(ax, 줄, a, "%s" % a["손잡이"]["대상"][0], 가정) if (_숫자(lo) and _숫자(hi)) else ""
        # 2차 결함 20 — 축 정의(연 변동률 · 수준 · 누적)와 가정 줄 정의를 견준다. 연 변동률 축을 기준기간 대비 누적 변동률 줄(6s3)에 그대로 대지 않는다
        축정 = 축정의(ax)
        줄정 = {단가줄정의(가정, y) for y in a["손잡이"]["대상"]}
        if not 다름글 and _숫자(lo) and _숫자(hi) and 축정 == "연변동률" and 줄정 == {"누적"}:
            if ("%s" % ((줄 or {}).get("정의") or "")).strip() == "환산":
                r0 = 민.지수연율(가정, a["손잡이"]["대상"], 시나리오)
                if r0 is None:
                    다름글 = "연 변동률 축인데 가정 줄의 예측 경로에서 연 변동률(지금)을 내지 못해 환산하지 못함"
                else:
                    꼴, 꼴출처 = 환산꼴({이름: 줄}, a["손잡이"]["대상"])      # 3차 결함 1 — 수준이동(기본 · 보수) · 연율지속
                    방 = _환산방식(꼴)
                    a["손잡이"] = dict(a["손잡이"], 방식=방, 열=list(민._예측누적년(가정)[0]))
                    a["하"], a["상"] = 민.절대에서(방, lo, r0), 민.절대에서(방, hi, r0)
                    a["B1환산"] = {"지금": r0, "범위": (lo, hi), "방식": 방, "환산꼴": 꼴}
                    a["근거범위값"] = (lo, hi, "근거 범위 %s(%s) · 연 변동률을 누적 수준 줄에 %s(축배선 정의: 환산, %s %s)" % (
                        _범위끝글(lo, hi, 범, a.get("비율")), 범.get("출처") or "출처 미기재",
                        "첫 예측 열에서 한 번 옮긴 수준으로 댐" if 꼴 == "수준이동" else "예측기간 내내 이어지는 연율로 댐", 꼴출처, 꼴), "연증가율")
                    a["폭출처"] = a["근거범위값"][2]
                    a["B1"] = dict(정보, 환산=방, 환산꼴=꼴, 지금=r0)
                    축.append(a)
                    continue
            else:
                다름글 = ("축은 연 변동률(%s)이고 가정 줄 A-%s 은 기준기간 대비 누적 변동률(수준)이다. 환산해 대려면 "
                        "`거친바퀴.py 가정.json --정의환산 \"%s=까닭\"`(기본은 첫 예측 열에서 한 번 옮긴 수준, 예측기간 내내 잇는 연율이면 --환산꼴 연율지속), 다른 것을 잰 축이면 --정의다름"
                        % (범.get("단위") or ax.get("unit") or "단위 글", " + A-".join("%s" % y for y in a["손잡이"]["대상"]), 이름))
        # 7차 결함 4. 축배선 정의 = 수준: 수준 범위(천원/MT · USD/MT)를 기준기간 수준 대비 변동률로 바꿔 댄다(사람의 판단 · --정의수준)
        if not 다름글 and _숫자(lo) and _숫자(hi) and ("%s" % ((줄 or {}).get("정의") or "")).strip() == "수준":
            환 = 수준환산(ax, 줄, a, 가정, 시나리오, 재료, lo, hi)
            if isinstance(환, str):
                다름글 = 환
            else:
                a["손잡이"] = dict(a["손잡이"], 방식="수준이동", 열=환["열"])
                a["하"], a["상"] = 민.절대에서("수준이동", 환["범위"][0], 환["지금"]), 민.절대에서("수준이동", 환["범위"][1], 환["지금"])
                a["B1환산"] = {"지금": 환["지금"], "범위": 환["범위"], "방식": "수준이동", "환산꼴": "수준이동", "열": 환["열"],
                             "원꼴": "B1 수준 환산(기준기간 %s 대비 · %s)" % (환["기준열"], 환["꼴"])}
                a["근거범위값"] = (환["범위"][0], 환["범위"][1], 환["글"], "누적")
                a["폭출처"] = 환["글"]
                a["B1"] = dict(정보, 수준환산=환["꼴"], 기준수준=환["기준수준"], 기준열=환["기준열"], 지금=환["지금"])
                축.append(a)
                continue
        elif 다름글 and _단위꼴(범.get("단위") or ax.get("unit")) == "금액" and _수준줄꼴(가정, a["손잡이"]["대상"]):
            다름글 += (". 수준 범위를 기준기간 수준 대비 변동률로 바꿔 대려면 `거친바퀴.py 가정.json --정의수준 \"%s=까닭\"`"
                    "(기준기간 수준은 A3 계열에서 찾고, 없으면 --기준수준 \"%s=값\")" % (이름, 이름))
        if 다름글:                                            # 결함 34. 정의가 다르면 견주지 않는다(범위 밖 판정 · 범위 끝으로 밀기 없음)
            a["견줌없음"] = 다름글
            a["폭출처"] = "정의가 달라 견주지 않음: %s" % 다름글
            a["B1"] = dict(정보, 견줌없음=다름글, 범위=[lo, hi], 지금=지금)
            축.append(a)
            continue
        if _숫자(lo) and _숫자(hi) and lo <= hi and 지금 is not None:
            맞음 = (abs(lo) <= 1 and abs(hi) <= 1) if a.get("비율") else True
            단위종류 = 범.get("단위종류")
            첫번 = "%s" % a["손잡이"]["대상"][0]
            if 첫번 in 수준물량줄:                # S9R2-N1 — 수준 물량 줄: 범위가 수준인가 연 증가율인가(`근거범위.단위종류` — 없으면 값으로 가린다)
                수 = _지금값(가정, 첫번, 시나리오, "영구")
                if 단위종류 not in ("수준", "연증가율"):
                    if 수 and 0.2 * abs(수) <= abs(lo) and abs(hi) <= 5 * abs(수):
                        단위종류 = "수준"
                    elif 수 and abs(수) > 5 and max(abs(lo), abs(hi)) <= 1:
                        단위종류 = "연증가율"
                    else:
                        단위종류 = None
                맞음 = 단위종류 in ("수준", "연증가율")
                if not 맞음:
                    a["폭출처"] = "근거 범위 %s~%s 의 단위가 줄(수준 %s)과 맞지 않는다 — `근거범위.단위종류`(수준 · 연증가율)를 적는다" % (lo, hi, 수)
            if 맞음:                                 # S9R2 — 한 표는 범위의 값(양 끝) 그대로 쓴다(지금 값을 감싸지 않으면 「범위 밖」 — 가장 물어야 할 칸)
                a["근거범위값"] = (lo, hi, "근거 범위 %s(%s)" % (_범위끝글(lo, hi, 범, a.get("비율")), 범.get("출처") or "출처 미기재"),
                               단위종류)
            if 맞음 and lo - 지금 <= 0 <= hi - 지금:
                a["손잡이"] = dict(a["손잡이"], 방식="가산")
                a["하"], a["상"] = lo - 지금, hi - 지금
                a["폭출처"] = "근거 범위 %s(%s)" % (_범위끝글(lo, hi, 범, a.get("비율")), 범.get("출처") or "출처 미기재")
            else:
                a["폭출처"] = "일률 폭(근거 범위 %s 가 지금 값 %s 을 감싸지 않거나 단위가 다르다)" % (_범위끝글(lo, hi, 범, a.get("비율")), 지금)
        if a.get("자리물음"):
            a["폭출처"] = "자리 섞인 축이라 범위를 대지 않음(물음): %s" % a["자리물음"]
        a["B1"] = 정보
        축.append(a)
    return 축, 미배선


def Ⅲ덧축(가정, 가정경로, 시나리오="기준"):
    """3차 결함 1 — 엔진 표 Ⅲ 에 잇는 근거 범위 축(선언 손잡이가 없어도 줄이 남게). 가정 곁 `_raw/매출스트림_웹조사.json` 의 B1 · B2 축 가운데
    축배선으로 가정 번호가 붙고 근거 범위가 이 줄과 견줄 수 있는 것(정의 다름 · 단위 다름 · 수준 물량 줄은 뺀다)을 엔진 손잡이 꼴로.
    → [{이름, 대상, 방식, 열?, 범위(엔진 x · 가감), 범위꼴: 가감, 근거, 출처}]. 파일이 없으면 빈 목록. 표 Ⅲ 이 선언 손잡이가 덮은 대상은 뺀다."""
    if not 가정경로:
        return []
    곁 = os.path.join(가정경로 if os.path.isdir(가정경로) else os.path.dirname(os.path.abspath(가정경로)), "_raw")
    웹곳 = os.path.join(곁, "매출스트림_웹조사.json")
    if not os.path.exists(웹곳):
        return []
    웹 = json.load(io.open(웹곳, "r", encoding="utf-8"))
    재 = {}
    for 키, 파일 in (("A3", "동인원천.json"), ("판정", "매출구분판정.json")):
        try:
            재[키] = json.load(io.open(os.path.join(곁, 파일), "r", encoding="utf-8"))
        except (OSError, ValueError):
            재[키] = None
    축, _미 = B1축읽기(웹, 가정, 시나리오, 배선=축배선읽기(os.path.join(곁, "축배선.json")), 재료=재)
    낸, 본 = [], set()
    for a in 축:
        h = a["손잡이"]
        대 = tuple("%s" % d for d in h["대상"])
        if a.get("견줌없음") or not a.get("근거범위값") or 대 in 본:
            continue
        lo, hi = a["근거범위값"][:2]
        이름 = (a.get("B1") or {}).get("이름") or " + ".join(대)
        if a.get("B1환산"):
            k = {"대상": list(대), "방식": h["방식"], "열": list(h.get("열") or []), "범위": [a["하"], a["상"]]}
        elif 대[0] in 수준물량줄:
            continue
        else:
            지금 = _지금값(가정, 대[0], 시나리오)
            if not (_숫자(lo) and _숫자(hi) and _숫자(지금)):
                continue
            k = {"대상": list(대), "방식": "가산", "범위": [lo - 지금, hi - 지금]}
            if len(대) == 1 and _g규약줄(대[0]):
                k["열"] = list(민._예측누적년(가정)[0])
        본.add(대)
        낸.append(dict(k, 이름=이름, 범위꼴="가감", 근거=a["근거범위값"][2], 출처="근거 범위 축(축배선 · 선언 손잡이 없음)"))
    return 낸


축사유칸 = ("본선반영", "안담은사유", "사유")       # 자체검사 ⑰ 이 축 항목에서 받는 칸과 같다
축사유최소 = 20                                  # ⑰ 의 「20자 넘게」 와 같은 길이


def 축사유(축항목=None, 배선줄=None):
    """축을 값으로 담지 않은 까닭(축사유최소 글자 이상). 본선 소유 축배선 줄의 `안담은사유` 가 먼저이고, 없으면 합본 축 항목의 칸을 읽는다.
    합본은 재병합이 다시 지으므로 오래 남길 까닭은 축배선 줄에 적는다. 없으면 빈 글."""
    for 곳, 칸들 in ((배선줄, ("안담은사유",)), (축항목, 축사유칸)):
        if not isinstance(곳, dict):
            continue
        for k in 칸들:
            글 = ("%s" % (곳.get(k) or "")).strip()
            if len(글) >= 축사유최소:
                return 글
    return ""


def 미배선축(웹조사, 가정, 배선=None):
    """가정 줄에 잇지 않은 조사 축(B1 `scenario_axes[]` · B2 `축추가[]`)을 [{이름, 국면, 신뢰도, maps_to, 까닭, 안담은사유}] 로 돌려준다.
    셈은 `B1축읽기` 의 미배선과 같다(한 표의 `B1축_미배선` · `B2축_미배선`). `안담은사유` 가 있는 줄은 까닭을 적어 닫은 축이다.
    넘긴 몫 장부와 자체검사 ⑰ 이 같은 함수를 쓴다."""
    배선 = 배선 or {}
    _축, 미 = B1축읽기(웹조사, 가정, 배선=배선)
    원 = {}
    for x in ((웹조사 or {}).get("scenario_axes") or []):
        if isinstance(x, dict):
            원.setdefault(("%s" % (x.get("name") or x.get("이름") or "(이름 없음)")).strip(), x)
    for x in ((웹조사 or {}).get("축추가") or []):
        if isinstance(x, dict):
            원.setdefault(("%s" % (x.get("대상") or x.get("name") or x.get("이름") or "(이름 없음)")).strip(), x)
    낸 = []
    for x in 미:
        이름 = ("%s" % x.get("이름")).strip()
        낸.append(dict(x, 안담은사유=축사유(원.get(이름), 배선.get(이름))))
    return 낸


def 문항문장(r):
    """문항으로 오른 줄의 문장 조각 — 신뢰도와 폭의 출처(B1 축이면)."""
    b = r.get("B1") or {}
    조각 = []
    if b.get("신뢰도") == "약":
        조각.append("근거 약 — 범위를 넓게 묻고 B2 보강(CP2)을 이 문항에 묶는다")
    elif b.get("신뢰도"):
        조각.append("근거 %s" % b["신뢰도"])
    보 = b.get("B2보강") or {}
    if 보:                                       # B2 가 CP2 에서 근거를 채웠으면 그 문항에 붙인다(축 추가가 아니다 — 같은 축의 보강)
        범 = 보.get("근거범위") if isinstance(보.get("근거범위"), dict) else {}
        조각.append("B2 보강%s%s — 4단계 범위에 반영" % (
            (" 신뢰도 %s" % 보["신뢰도"]) if 보.get("신뢰도") else "",
            (" 범위 %s~%s%s" % (범.get("최저"), 범.get("최고"), (" " + 범["단위"]) if 범.get("단위") else "")) if 범 else ""))
    if r.get("폭출처", "").startswith("일률"):
        조각.append("근거 범위 없이 일률 폭으로 밀어 낸 순위다")
    elif r.get("폭출처"):
        조각.append(r["폭출처"])
    return " · ".join(조각)


def 기본후보(가정, 시나리오="기준", 폭=0.10, 가산폭=0.01, 종류=None):
    """값이 든 열별 가정 줄 전부(배분율 빼고) + 212 · 219(차 있으면) + 영구이익률 · WACC + 선언한 손잡이."""
    축 = []
    for 번호 in sorted((가정.get("가정") or {}).keys(), key=lambda x: int(x) if str(x).isdigit() else 9999):
        if 번호 in 기본제외 or not str(번호).isdigit():
            continue
        if any(v != 0 for v in _열값들(가정, 번호, 시나리오)):
            축.append(축읽기(번호, 가정, 시나리오, 폭, 가산폭, 종류))
    for 번호 in ("212", "219"):
        if _숫자(_시점값(가정, 번호, 시나리오)):
            축.append(축읽기(번호, 가정, 시나리오, 폭, 가산폭, 종류))
    # 물가연동 · 물량단위원가 원가 줄의 수준 — 기준 금액(7k5, 한 값)을 ±10%(S3-08). 수준 조정(7k3)은 7k5 와 곱이라 같은 손잡이다 —
    # 7k5 가 없을 때만 7k3 을 민다. 그 줄의 「정상 수준」 판단은 E 판단 칸(7k3 범위)이 판단칸 민감도로 따로 잰다
    for x in ((가정.get("구조") or {}).get("원가줄") or []):
        k = x.get("번호")
        if not isinstance(k, int) or x.get("옛식") == "예":
            continue
        if not ({x.get("산식"), x.get("보조산식")} & {"물가연동", "물량단위원가"}):
            continue
        for 번호 in ("7%d5" % k, "7%d3" % k):
            if _숫자(_시점값(가정, 번호, 시나리오)):
                if not any(list(a["손잡이"]["대상"]) == [번호] for a in 축):
                    축.append(축읽기("%s:배율" % 번호, 가정, 시나리오, 폭, 가산폭, 종류))
                break
    축.append(축읽기("영구이익률", 가정, 시나리오, 폭, 가산폭, 종류))
    축.append(축읽기("WACC", 가정, 시나리오, 폭, 가산폭, 종류))
    for h in ((가정.get("민감도") or {}).get("손잡이") or []):
        if isinstance(h, dict) and h.get("이름") and h.get("대상"):
            if not any(list(a["손잡이"]["대상"]) == ["%s" % x for x in h["대상"]] for a in 축):
                축.append(축읽기(h["이름"], 가정, 시나리오, 폭, 가산폭, 종류))
    return 축


# ────────────────────────────────────────────────────────────── 값 내기

def _조용히(f, *a, **k):
    """엔진이 stderr 에 뿌리는 경보를 표 밖으로 치운다."""
    원 = sys.stderr
    sys.stderr = io.StringIO()
    try:
        return f(*a, **k)
    finally:
        sys.stderr = 원


def 한판(가정, 손잡이, 오프셋, 시나리오):
    """손잡이를 오프셋만큼 민 판의 (주당가치, 민 뒤의 적용값)."""
    a = 민.움직이기(가정, 손잡이, 오프셋, 시나리오)
    R = _조용히(계.계산, a, 시나리오)
    try:
        값 = 민.적용값(a, 손잡이, 시나리오, R)
    except Exception:                                             # noqa: BLE001 — 표에 적을 값만 못 낸다
        값 = None
    return R["요약"]["주당가치"], 값


def 거친바퀴(가정, 축=None, 시나리오="기준", 폭=0.10, 가산폭=0.01, 줄이름=None, 종류=None, 웹조사=None, 배선=None,
          지도=None, 진단=None, F=None, 일률=False, 가정경로=None):
    """축별 하·상 주당가치와 변화율을 순위로 낸다. 가정은 건드리지 않는다. 웹조사(B1 합본)가 있으면 배선된 축을 후보에 더한다.
    **기본은 한 표 · 한 잣대(`한표` — 근거 범위의 양 끝, S9-01).** 일률 = 참이면 옛 잣대(일률 폭 순위 — 대조용 · `--일률폭`)."""
    if 일률:
        return 거친바퀴_일률(가정, 축, 시나리오, 폭, 가산폭, 줄이름, 종류, 웹조사, 배선)
    return 한표(가정, 시나리오, 지도=지도, 진단=진단, 웹조사=웹조사, 배선=배선, F=F, 줄이름=줄이름, 종류=종류, 축=축, 폭=폭, 가산폭=가산폭,
              가정경로=가정경로)


def 거친바퀴_일률(가정, 축=None, 시나리오="기준", 폭=0.10, 가산폭=0.01, 줄이름=None, 종류=None, 웹조사=None, 배선=None):
    """옛 잣대 — 기본 후보를 일률 폭(배율 ±10% · 가산 ±1%p)으로 민 순위(S9-01 전). 순위가 폭 관례를 재므로 멈춤 문항에 쓰지 않는다 — 대조용."""
    가정 = copy.deepcopy(가정)
    오류, _경보 = E.검증(가정)
    if 오류:
        raise E.가정오류("가정이 스키마를 어깁니다 — " + " / ".join(오류[:5]))
    줄이름 = 줄이름 or {}
    축목록 = [축읽기(x, 가정, 시나리오, 폭, 가산폭, 종류) if isinstance(x, str) else x for x in (축 or [])] \
        or 기본후보(가정, 시나리오, 폭, 가산폭, 종류)
    B1축, 미배선 = B1축읽기(웹조사, 가정, 시나리오, 폭, 가산폭, 종류, 배선) if (웹조사 and not 축) else ([], [])
    if B1축:                                      # 같은 대상의 기본 후보는 B1 축(근거 범위 · 신뢰도가 붙은 것)이 대신한다
        잡은 = [list(a["손잡이"]["대상"]) for a in B1축]
        축목록 = [a for a in 축목록 if list(a["손잡이"]["대상"]) not in 잡은] + B1축
    R0 = _조용히(계.계산, 가정, 시나리오)
    기준주당 = R0["요약"]["주당가치"]
    줄 = []
    for a in 축목록:
        h = a["손잡이"]
        행 = {"대상": list(h["대상"]), "이름": h.get("이름") or _이름(h["대상"], 줄이름), "방식": h.get("방식", "가산"),
             "하오프셋": a["하"], "상오프셋": a["상"], "비율": a.get("비율", False), "비고": []}
        if a.get("B1"):
            행["B1"], 행["폭출처"] = a["B1"], a.get("폭출처", "")
            행["이름"] = "%s (B1 축 「%s」)" % (_이름(h["대상"], 줄이름), a["B1"]["이름"])
        if h.get("이름") and all(("%s" % x).isdigit() for x in h["대상"]):
            행["이름"] = "%s (%s)" % (h["이름"], _이름(h["대상"], 줄이름))
        try:
            행["기준값"] = 민.적용값(가정, h, 시나리오, R0)
        except Exception:                                         # noqa: BLE001
            행["기준값"] = None
        for 라벨, 오프셋 in (("하", a["하"]), ("상", a["상"])):
            try:
                행[라벨], 행[라벨 + "값"] = 한판(가정, h, 오프셋, 시나리오)
            except Exception as e:                                # noqa: BLE001
                행[라벨] = None
                행["비고"].append("%s 계산 불가: %s" % (라벨, e))
        변화 = [abs(행[k] - 기준주당) / abs(기준주당) for k in ("하", "상") if 행.get(k) is not None and 기준주당]
        행["하변화"] = ((행["하"] - 기준주당) / abs(기준주당)) if (행.get("하") is not None and 기준주당) else None
        행["상변화"] = ((행["상"] - 기준주당) / abs(기준주당)) if (행.get("상") is not None and 기준주당) else None
        행["최대변화"] = max(변화) if 변화 else None
        if 행["최대변화"] == 0 and not 행["비고"]:
            행["비고"].append("주당 불변 — 이 판의 계산이 안 읽는 줄(그 줄을 쓰지 않는 구조)")
        줄.append(행)
    줄.sort(key=lambda r: -(r["최대변화"] if r["최대변화"] is not None else -1))
    for k, r in enumerate(줄, start=1):
        r["민감도"] = r["최대변화"]
        r["문항"] = bool(k <= 3 and (r["최대변화"] or 0) >= 0.05)      # 거친 민감도로만 — 신뢰도로 빼지 않는다(결정 2 · 3)
        if r["문항"] and (r.get("B1") or r.get("폭출처")):
            r["문항문장"] = 문항문장(r)
    return {"시나리오": 시나리오, "기준주당": 기준주당, "영구이익기준": ((가정.get("구조") or {}).get("영구가치") or {}).get("영구이익기준", "입력"),
            "영구기간영업이익률": R0["요약"].get("영구기간영업이익률"), "예측기간WACC": R0["요약"].get("예측기간WACC"), "표": 줄,
            "B1축_미배선": [x for x in 미배선 if x.get("국면") != "B2"],
            "B2축_미배선": [x for x in 미배선 if x.get("국면") == "B2"]}


def _예측열값(가정, 번호, 시나리오):
    """열별 가정의 그 시나리오 → ([(열, 값)] — 실적 열(…A) · 영구기간 열(TV) 빼고 적힌 차례, TV 칸 값)."""
    벌 = (가정.get("가정") or {}).get("%s" % 번호)
    한 = 벌.get(시나리오, 벌.get("공통")) if isinstance(벌, dict) else None
    if not isinstance(한, dict):
        return [], None
    return [(c, v) for c, v in 한.items() if _숫자(v) and not str(c).endswith("A") and str(c) != "TV"], 한.get("TV")


def _지금값(가정, 번호, 시나리오, 자="예측"):
    """S10-10 — 「지금」 한 함수(한 표 · 판단 칸 · B1 · ㊶ · 멈춤대조가 같이 쓴다). 한 값(시점가정)이면 그 값.
    열별이면 자 = 예측(근거 범위가 예측 열의 자 — E 판단 칸 · 엔진 자 실적 · 매출 근거 · B1)이면 예측 열 평균(증가율 척도 줄은 기하평균),
    영구(RONIC · 영구 마진 — 영구 열의 자)면 영구기간 열(없으면 끝 예측 열), 첫열이면 첫 예측 열(옛 꼴). 없으면 None.
    옛 판(S9 까지)은 판단 칸이 첫 예측 열, 한 표가 영구 열을 「지금」으로 써서 같은 칸이 두 값이었다(S10-10 — 임금상승률이 예측 3.4% · 영구 2.0% 라
    E 범위 [2.1%, 3.4%] 안인데 「범위 밖 — 가장 물어야 할 칸」이 됐다)."""
    v = _시점값(가정, "%s" % 번호, 시나리오)
    if _숫자(v):
        return v
    열, tv = _예측열값(가정, 번호, 시나리오)
    if 자 == "영구":
        return tv if _숫자(tv) else (열[-1][1] if 열 else None)
    if not 열:
        return tv if _숫자(tv) else None
    if 자 == "첫열":
        return 열[0][1]
    vs = [x for _c, x in 열]
    if _증가율척도(번호):
        곱 = 1.0
        for x in vs:
            곱 *= 1 + x
        if 곱 > 0:
            return 곱 ** (1.0 / len(vs)) - 1
    return sum(vs) / len(vs)


def _증가율척도(번호):
    n = _번호꼴(번호)
    return 가정칸척도(n) == "증가율" or n in 증가율매출줄 or n in 단가변동줄


def _g규약줄(번호):
    """S10-10 — 영구기간 열이 g(또는 0) 규약인 율 줄(판매량 · 기타 매출 증가율 · 판매단가 변동률 · 물가 · 임금 · 인원 증가율 · 원가 줄 수준
    변동률 7k2). 예측 열의 자로 잰 범위는 **예측 열만** 민다 — 영구기간 열의 성장은 g 가 정한다(축 아님)."""
    n = _번호꼴(번호)
    return (n in 민.g따름줄 or n in 단가변동줄 or n in 증가율매출줄 or n == "501"
            or (len(n) == 3 and n[0] == "7" and n[2] == "2" and n[1] in "1234567"))


def _예측손잡이(가정, 번호, 손잡이=None):
    """판단 칸 · 한 표가 예측 열의 자 범위로 미는 손잡이 — g 규약 줄은 예측 열만(열 = 예측 열), 그 밖은 모든 열(가산)."""
    h = dict(손잡이 or {"이름": None, "대상": ["%s" % 번호]})
    h["방식"] = "가산"
    if _g규약줄(번호) and "%s" % _번호꼴(번호) in (가정.get("가정") or {}):
        h["열"] = list(민._예측누적년(가정)[0])
    return h


def 지금자글(자, 번호=None):
    """「지금」 이 무엇인지 사람 말로(문항 · 답틀에 싣는다)."""
    return {"예측": "예측 열 평균(증가율은 기하평균)", "영구": "영구기간 열", "첫열": "첫 예측 열", "누적": "예측 첫 열 → 끝 열 연평균 증가율",
            "한값": "그 값", "이름": "이름 손잡이의 표 값"}.get(자, 자 or "-")


끝허용폭 = 0.05            # S10R1-N4 — 범위 끝 판정의 허용폭: 범위 폭의 이만큼과 표시 유효숫자 한 단위 가운데 큰 쪽(한 잣대 — 거친 바퀴 · 범위 확인 · ㊿)
값영향문턱 = 0.05          # S10R2-N4(2026-10-18 결정) — ㊿ 관측 밖 driver 의 값 영향(원가율 줄 = 끝 차 ÷ 영업이익률 · 그 밖 = 끝값으로 옮긴 주당가치 차)이 이 밑이면 경보 · 3P 강등 대신 목록
끝표시유효 = 4             # 범위 끝을 사람이 적을 때의 유효숫자(%.4g) — 그 한 단위 안은 반올림 차다(소수 눈금만 — S10R2-N1)
정수눈금종류 = ("연도", "연수", "시점", "개월", "인원", "개수", "정수")              # S10R2-N1 — 눈금이 한 칸(1)씩인 척도: 반올림해 적은 끝값이 없다
소수눈금종류 = ("비율", "비중", "계수", "증가율", "연증가율", "탄력성", "배수", "소수")   # 소수로 적는 척도 — 표시 4자리 한 단위가 반올림 차다
원가율줄 = {"80", "84", "88", "92", "112", "116", "120"}     # 원가 줄 k 의 매출액 대비 비율(엔진 `원가.비율가정`) — 영업이익률 대비 몇 %p 인지 함께 적는다


def 눈금종류(lo, hi, 종류=None, 값=None):
    """S10R2-N1 — 범위의 눈금 → 「정수」 · 「소수」. 손잡이 · 칸이 적은 척도(근거범위.단위종류 · 판단 칸 척도 · `가정칸척도` · 이름 손잡이의 `눈금`)가
    먼저다 — 정수눈금종류(연도 · 연수 · 시점 · 개월 · 인원 · 개수)면 정수, 소수눈금종류(비율 · 계수 · 증가율 · 배수 …)면 소수. 척도를 모르거나
    수준 · 금액 · 일수처럼 어느 쪽도 아니면 값으로 가린다 — 범위 양 끝과 지금 값(들)이 모두 정수이고 1 이상이면 정수다. 줄 · 업종 이름으로 가르지 않는다."""
    if 종류 in 정수눈금종류:
        return "정수"
    if 종류 in 소수눈금종류:
        return "소수"
    수 = [lo, hi] + (list(값) if isinstance(값, (list, tuple)) else ([] if 값 is None else [값]))
    수 = [float(x) for x in 수 if isinstance(x, (int, float)) and not isinstance(x, bool)]
    if 수 and all(x.is_integer() for x in 수) and max(abs(x) for x in 수) >= 1:
        return "정수"
    return "소수"


def 범위끝허용(lo, hi, 종류=None, 값=None):
    """S10R1-N4 — 범위 [lo, hi] 의 끝 판정 허용폭 = max(범위 폭 × 5%, 표시 유효숫자 4자리의 한 단위). 거친 바퀴의 범위 밖 · 범위 확인 · 자체검사 ㊿ 의
    끝 근처가 이 함수 하나를 쓴다(같은 E 범위를 두 도구가 다른 자로 읽지 않는다 — S9-01 한 잣대). 값 수준의 상대 폭(원가율 0.8 이면 ±4%p)을 쓰지 않는다 —
    영업이익률 몇 % 회사에서 원가율 1~2%p 는 이익률을 절반 넘게 바꾸는 폭이다.
    S10R2-N1 — 표시 4자리 한 단위는 **소수 눈금에만** 쓴다(반올림해 적은 끝값을 거르는 항). 연도 · 연수 · 개월 · 인원 같은 정수 눈금(`눈금종류`)은
    반올림 차가 없어 범위 폭의 5% 만 쓴다 — 네 자리 연도에 한 단위(1년)를 주면 「범위 끝 + 1년」이 범위 안이 된다."""
    import math                                                       # noqa: PLC0415
    lo, hi = min(lo, hi), max(lo, hi)
    큰 = max(abs(lo), abs(hi))
    단위 = (10.0 ** (math.floor(math.log10(큰)) - (끝표시유효 - 1))) * (1 + 1e-9) if 큰 > 0 else 0.0
    if 눈금종류(lo, hi, 종류, 값) == "정수":
        단위 = 0.0
    return max((hi - lo) * 끝허용폭, 단위, 1e-12)


def 범위안(v, lo, hi, 종류=None):
    """v 가 범위 [lo, hi] 안인가 — 끝에서 `범위끝허용` 안은 안으로 본다(반올림해 적은 끝값 · 부동소수 꼬리). 종류 = 그 칸의 척도(`눈금종류`)."""
    lo, hi = min(lo, hi), max(lo, hi)
    t = 범위끝허용(lo, hi, 종류, v)
    return lo - t <= v <= hi + t


def 원가율글(번호, 차, 영업이익률):
    """원가율 줄이면 범위 끝과의 차(매출액 대비 비율의 차 = %p)를 영업이익률 대비로 → 「1.60%p — 영업이익률 2.8% 의 57%」. 아니면 빈 글."""
    if ("%s" % 번호).lstrip("0") not in 원가율줄 or not isinstance(차, (int, float)):
        return ""
    p = abs(차) * 100
    p글 = ("%.2f%%p" % p) if p >= 0.1 else ("%.3f%%p" % p)
    if isinstance(영업이익률, (int, float)) and abs(영업이익률) > 1e-9:
        r = abs(차) / abs(영업이익률) * 100
        return "%s — 영업이익률 %.1f%% 의 %s" % (p글, 영업이익률 * 100, ("%.0f%%" % r) if r >= 1 else ("%.1f%%" % r))
    return "%s(매출액 대비)" % p글


범위확인폭 = 0.5          # 판단 칸 범위 끝이 지금 값에서 이 비율(최소 범위확인바닥)보다 멀면 「범위 확인」(S3R1-N2)
범위확인바닥 = 0.10
_비율줄 = {"80", "84", "88", "92", "112", "116", "120", "190", "134", "138", "142", "168", "172", "510", "520", "702",
         "156", "164", "850", "851"}                     # S5 — 감가상각률 · 무형상각률 · 유지율 · 유지 CAPEX ÷ 매출
_척도같음 = {"비중": "비율"}         # 같은 척도의 다른 이름


def 가정칸척도(번호):
    """가정 번호 → 그 칸의 척도(가정_스키마.md 12번 표) — 모르는 번호는 None(그때는 척도로 거르지 않는다)."""
    번호 = ("%s" % 번호).lstrip("0") or "0"
    if 번호 in _비율줄:
        return "비율"
    if 번호 in ("178", "182", "186"):
        return "일수"
    if 번호 in ("98", "102", "106", "501", "504"):
        return "증가율"
    if 번호 == "503":
        return "금액"
    if 번호 == "521":
        return "탄력성"
    if 번호 == "859":                                   # S5-12 — Sales-to-Capital(매출 증가 ÷ 성장 투자)
        return "배수"
    if 번호 in ("801", "802", "803"):                    # S5-17 — 자산군 내용연수
        return "연수"
    if len(번호) == 3 and 번호[0] == "7" and 번호[1] in "1234567":
        return {"1": "계수", "2": "증가율", "3": "배수", "4": "비율", "5": "금액", "6": "비율", "7": "시점", "8": "계수"}.get(번호[2])
    return None


def 척도오류(칸, 번호):
    """판단 칸 범위의 척도(E 의 `척도`)가 그 가정 칸의 척도와 다른가 → (참 · 거짓, 글). 어느 한쪽을 모르면 거짓."""
    a = 칸.get("척도")
    b = 가정칸척도(번호)
    if not a or not b or a == "구조":
        return False, ""
    a, b2 = _척도같음.get(a, a), _척도같음.get(b, b)
    if a == b2:
        return False, ""
    return True, "범위의 척도 「%s」가 가정 칸의 척도 「%s」와 다르다" % (칸.get("척도"), b)


기저들 = ("엔진자", "다른범위", "다른정의", "다른자", "모름")          # 다른자: 12차 drv-20 산출 키(원천 검산과 어긋난 자. 까닭은 `기저근거`)


def 기저오류(칸):
    """판단 칸 범위의 기저(E 의 `기저`)가 엔진자가 아닌가 → (참 · 거짓, 글) (S4R1-N1).
    엔진자 = 엔진이 그 칸을 읽는 정의 · 범위 그대로 잰 범위. 다른범위(예: 별도 단가 ÷ 본사 인원으로 연결 인건비를 다시 세움) ·
    다른정의(예: 성과급 구조가 차감후인데 성과급 든 1인당 급여)는 범위 끝을 고르면 값이 정의 오류만큼 움직인다 — 판단 폭이 아니다.
    `기저` 가 없으면(옛 진단 · 사람이 적은 칸) 엔진자로 본다. 「모름」(E 가 잴 수 없었다 — S5-02)은 오류가 아니다 — 순위에 남기고 비고만 단다(`기저모름`)."""
    b = 칸.get("기저")
    if not b or b in ("엔진자", "모름"):
        return False, ""
    return True, "범위의 기저 「%s」가 엔진이 이 칸을 읽는 자(엔진자)가 아니다%s%s" % (
        b, "" if b in 기저들 else "(알 수 없는 기저. 엔진자 · 다른범위 · 다른정의 · 다른자 가운데 하나)",
        ("(%s)" % ("%s" % 칸["기저근거"])[:120]) if b == "다른자" and 칸.get("기저근거") else "")


def 칸약표지(칸):
    """판정 7회차 J7-2. 판단 칸 범위의 근거가 약하다는 표지 [{표지, 까닭}]. 없으면 빈 목록.
    사용권상각빠짐: 동인진단 판단칸 `사용권상각빠짐: true`(drv-21 산출 키). 키가 없으면 `기저근거` 글에 판단값 `거친범위.사용권상각빠짐낱말` 이 있는지 본다.
    분자에 사용권 상각이 빠지고 밑에 사용권이 든 범위는 낮게 잡힌다. 그 범위 밖이라고 지금 값이 틀렸다고 단정하지 않는다(범위를 묻는다)."""
    if not isinstance(칸, dict):
        return []
    낸 = []
    글 = "%s" % (칸.get("기저근거") or "")
    낱 = [w for w in (거친범위설정().get("사용권상각빠짐낱말") or []) if isinstance(w, str) and w]
    if 칸.get("사용권상각빠짐") is True or any(w in 글 for w in 낱):
        낸.append({"표지": "사용권상각빠짐",
                   "까닭": "분자에 사용권 상각이 빠지고 밑에 사용권이 든 범위라 낮게 잡힌다(동인진단 %s)"
                           % ("판단칸 사용권상각빠짐" if 칸.get("사용권상각빠짐") is True else "기저근거 글")})
    어 = [x for x in (칸.get("원천어긋남") or []) if isinstance(x, dict) and x.get("줄")] if isinstance(칸.get("원천어긋남"), list) else []
    if 어:                                                       # 판정 7회차 H7-4. drv-21 산출 키 원천어긋남: [{줄, 가정값, 원천값}]
        낸.append({"표지": "원천어긋남", "줄": 어, "까닭": 원천어긋남글(어, "동인진단 판단칸 원천어긋남")})
    return 낸


def _큰수(v):
    return "{:,.0f}".format(v) if _숫자(v) else "%s" % v


def 원천어긋남글(어, 출):
    """판정 7회차 H7-4. [{줄, 가정값, 원천값, 해?}] 를 범위약 마디 글로(마침표 없음)."""
    return "범위를 잰 가정 원천이 새 동인원천과 다르다(%s, %s) · 어느 값이 맞는지 확인한 뒤 범위를 다시 잰다" % (
        " · ".join("줄 %s%s 가정 %s, 동인원천 %s" % (x.get("줄"), (" %s" % (x.get("해") or x.get("열"))) if (x.get("해") or x.get("열")) else "", _큰수(x.get("가정값")), _큰수(x.get("원천값")))
                   for x in 어[:4]), 출)


def 원천어긋남줄(가정, R0, 번호, 시나리오, A3):
    """판정 7회차 H7-4. 엔진 자 실적으로 선 범위가 옛 가정 원천으로 쟀는지 본다(동인진단 키가 없을 때 스스로 보는 표지).
    가정 원천 줄 가운데 동인원천(A3 `원천행`)과 같은 회계연도 값이 판단값 `거친범위.원천어긋남문턱` 넘게 다른 줄을 동인원천 값으로 바꿔
    엔진을 다시 셈해 이 줄의 엔진 자 실적이 같은 문턱 넘게 움직이면, 움직이게 한 줄 [{줄, 해, 가정값, 원천값}] 을 낸다. 아니면 빈 목록.
    어느 쪽이 맞는지는 가리지 않는다(사람 몫). 문턱이 없으면 걸지 않는다."""
    문 = 거친범위설정().get("원천어긋남문턱")
    if not _숫자(문) or not isinstance(A3, dict) or not isinstance(A3.get("원천행"), dict):
        return []
    원 = 가정.get("원천") or {}

    def 상대(a, b):
        return abs(a - b) / max(abs(a), abs(b), 1e-12)
    다른 = {}
    for k, v in A3["원천행"].items():
        if not isinstance(v, dict) or not isinstance(원.get(k), dict):
            continue
        for c, x in v.items():
            y = 원[k].get(c)
            if re.fullmatch(r"FY\d{4}A", "%s" % c) and _숫자(x) and _숫자(y) and 상대(x, y) > 문:
                다른.setdefault(k, {})[c] = (y, x)
    if not 다른:
        return []
    try:
        실0, _ = 엔진자실적(가정, R0, 번호)
    except Exception:                                             # noqa: BLE001
        return []

    def 움직임(줄들):
        g = copy.deepcopy(가정)
        for k in 줄들:
            for c, (_y, x) in 다른[k].items():
                g["원천"][k][c] = x
        try:
            실, _ = 엔진자실적(g, _조용히(계.계산, g, 시나리오), 번호)
        except Exception:                                         # noqa: BLE001
            return False
        return any(_숫자(실0.get(c)) and _숫자(실.get(c)) and 상대(실0[c], 실[c]) > 문 for c in 실0)
    if not 움직임(list(다른)):
        return []
    낱 = [k for k in sorted(다른) if 움직임([k])] or sorted(다른)
    return [{"줄": k, "해": max(다른[k]), "가정값": 다른[k][max(다른[k])][0], "원천값": 다른[k][max(다른[k])][1]} for k in 낱]


def _엔진자다시(행, 가정, R0, 번호, 시나리오, 지금, hh, 선언풀이, 기준주당):
    """판정 7회차 J7-3. 판단 칸 범위의 기저가 「다른자」 라 순위 · 결합에서 빠진 줄을 엔진이 읽는 자로 다시 잰다(값 · 순위는 그대로).
    가정 줄의 실적 열(회계연도 셋 이상)이 먼저, 없으면 엔진 자 실적(`엔진자실적`). 다른 자 · 정의 다름 실적, 근거 약 표지(약표지)가 붙은 줄,
    가산 꼴이 아닌 손잡이는 다시 쓰지 않고 `엔진자범위없음` 에 까닭을 적는다. 다시 잰 범위는 `엔진자범위` {하, 상, 근거, 하오프셋, 상오프셋, 최대변화}
    에 싣는다. 결합민감도가 이 범위로 손잡이를 다시 넣고 `다시쓴범위` 를 단다."""
    if 행.get("약표지"):
        행["엔진자범위없음"] = "범위 근거 약 표지(%s)가 있어 엔진 자 실적도 같은 자로 잰다고 볼 수 없다" % " · ".join(t["표지"] for t in 행["약표지"])
        return
    if (hh or {}).get("방식") != "가산" or 선언풀이 is not None or not _숫자(지금):
        행["엔진자범위없음"] = "가산 꼴 손잡이가 아니라 엔진 자 범위를 오프셋으로 옮길 수 없다"
        return
    실, 글 = _FY(_실적값들(가정, 번호, 시나리오)), "가정 줄의 실적 열"
    if len(실) < 최소실적해:
        try:
            실, 글 = 엔진자실적(가정, R0, 번호)
        except Exception as e:                                    # noqa: BLE001
            실, 글 = {}, "엔진 자 실적 계산 불가(%s)" % ("%s" % e)[:60]
    if 글 and 글.startswith(("다른 자", "정의 다름")):
        행["엔진자범위없음"] = ("%s" % 글)[:120]
        return
    if not 실 or len(실) < 최소실적해:
        행["엔진자범위없음"] = "엔진 자 실적이 회계연도 %d해 미만(%s)" % (최소실적해, 글 or "이 줄의 엔진 자 실적 정의 없음")
        return
    lo, hi = min(실.values()), max(실.values())
    d = {"하": lo, "상": hi, "근거": "%s %s~%s(%d해)" % (글, min(실), max(실), len(실)), "하오프셋": lo - 지금, "상오프셋": hi - 지금}
    try:
        주 = [한판(가정, hh, d[k], 시나리오)[0] for k in ("하오프셋", "상오프셋")]
        d["최대변화"] = max(abs(x - 기준주당) / abs(기준주당) for x in 주) if 기준주당 else None
    except Exception:                                             # noqa: BLE001
        d["최대변화"] = None
    행["엔진자범위"] = d
    행["비고"].append("엔진 자로 다시 잰 범위 [%s, %s](%s). 판단 칸 범위는 다른 자라 순위에서 뺐고, 결합민감도는 이 범위로 흔든다"
                    % (_짧게(lo), _짧게(hi), d["근거"]))


def 약표지글(표):
    """약표지 목록을 범위약 글 하나로(결합민감도 `범위근거약` 이 머리 두 마디를 읽는다. 마디 안에 마침표를 쓰지 않는다)."""
    return ("범위 근거 약. %s" % " · ".join(x["까닭"] for x in 표)) if 표 else None


def 진단약표지(진단, 가정경로=None):
    """{번호: [약표지]}. 동인 지도가 옛 판이어도 drv 산출 키를 읽게 동인진단(인자 또는 가정 곁 `_raw/동인진단.json`)의 판단칸을 직접 본다."""
    if not isinstance(진단, dict) and 가정경로:
        p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "동인진단.json")
        try:
            진단 = json.load(io.open(p, encoding="utf-8")) if os.path.exists(p) else None
        except ValueError:
            진단 = None
    낸 = {}
    for x in ((진단 or {}).get("항목") or []) if isinstance(진단, dict) else []:
        if not isinstance(x, dict) or not isinstance(x.get("판정"), dict):
            continue
        for 칸 in x["판정"].get("판단칸") or []:
            표 = 칸약표지(칸)
            if 표 and isinstance(칸, dict):
                번 = _번호꼴(칸.get("번호", ""))
                m = re.fullmatch(r"원가줄(\d)", "%s" % x.get("노드"))
                if not 번.isdigit() and m:                            # 판정 7회차 H7-4. 번호 없는 원가 줄 노드 칸의 원천 어긋남은 그 원가 줄 비율 칸에
                    번 = {"1": "80", "2": "84", "3": "88", "4": "92", "5": "112", "6": "116", "7": "120"}.get(m.group(1), 번)
                    표 = [t for t in 표 if t["표지"] == "원천어긋남"]
                if 표:
                    낸.setdefault(번, []).extend(표)
    return 낸


def 자배율어긋남(지금, 범위, 척도=None):
    """에스원 오픈 판정 2번. 기저 표지가 엔진자(또는 없음)인데 범위 전체가 지금 값의 한쪽에 있고 가까운 끝과 지금 값이 배율 문턱 넘게 벌어졌는가. 돌려주는 값은 (참 · 거짓, 글).
    예: 지금 2 · 범위 [32.79, 241.1] 은 16배다. 범위를 다른 자(분모가 거의 0 인 구간 비)로 잰 것으로 보고 결합 · 문항 순위에서 뺀다(156 따위 기저 오류와 같은 자리).
    문턱 · 대상 척도는 정합설정.json 「거친범위」.「자배율」(판단값). 지금 값 · 범위 끝이 0 이거나 부호가 다르면 걸지 않는다."""
    설 = 거친범위설정()
    배 = 설.get("자배율")
    대상 = 설.get("자배율척도") or ()
    if not _숫자(배) or 배 <= 1 or not _숫자(지금) or 지금 == 0 or 척도 not in 대상:
        return False, ""
    if not (isinstance(범위, (list, tuple)) and len(범위) == 2 and all(_숫자(x) for x in 범위)):
        return False, ""
    lo, hi = min(범위), max(범위)
    가까운 = lo if 지금 < lo else hi if 지금 > hi else None
    if 가까운 is None or 가까운 == 0 or (가까운 > 0) != (지금 > 0):
        return False, ""
    비 = max(abs(가까운 / 지금), abs(지금 / 가까운))
    if 비 < 배:
        return False, ""
    return True, ("지금 값 %s 와 범위 [%s, %s] 의 가까운 끝이 %.1f배 벌어져 있다(판단값 `거친범위.자배율` %s배 · 척도 %s). 기저 표지는 엔진자지만 "
                  "범위가 엔진이 읽는 자 위에서 잰 것이라는 근거가 약하다" % (_짧게(float(지금)), _짧게(float(lo)), _짧게(float(hi)), 비, _짧게(배), 척도))


견줌자릿수 = 100.0      # 판단값(도구 문턱) — 지금 값과 범위 끝의 크기가 이 배수(두 자릿수) 넘게 벌어지면 단위가 다른 둘(비율 대 금액)로 보고 견주지 않는다


원가비율번호 = {"80", "84", "88", "92", "112", "116", "120"}          # 원가 줄 k 의 매출액 대비 비율 칸(5번 · 6번)


def _가정원가줄(가정, 노드이름):
    """노드 이름 「원가줄k」 → 가정 `구조.원가줄` 의 번호 k 줄(없으면 None)."""
    글 = "%s" % (노드이름 or "")
    if not 글.startswith("원가줄") or not 글[3:].isdigit():
        return None
    k = int(글[3:])
    for x in (((가정 or {}).get("구조") or {}).get("원가줄") or []):
        if isinstance(x, dict) and ("%s" % x.get("번호", "")).isdigit() and int("%s" % x["번호"]) == k:
            return x
    return None


def 정의다름(가정, 노드, 칸, 지금=None):
    """판단 칸의 범위와 가정 칸이 같은 것을 잰 수라는 근거가 없는가 → (참 · 거짓, 글) (2026-11-30 — 회차 시험 결함 45 · 46).
    참이면 견주지 않는다 — 범위 밖 판정 · 범위 끝으로 밀기 · 문항 후보에서 모두 뺀다(틀린 문항을 내느니 문항을 내지 않는다). 번호가 같다는 것은 근거가 아니다.
      ① 원가 줄 노드(「원가줄k」)의 칸인데 E 가 기저를 엔진자로 세우지 못했고(`기저` = 모름 · 다른정의) 가정의 `구조.원가줄` k 가 공시 실적 줄이 아니다(실적 = 잔여 · 옛식 = 예).
         동인진단은 공시 줄만 가정의 정의로 잰다 — 그 밖에는 성격 분류기의 원가 줄(성격 항목 몇 개의 합)을 재므로, 다른 줄을 뺀 나머지인 가정의 줄과 번호만 같다.
         `기저` 가 엔진자이거나 없으면(사람이 적은 칸) 그대로 견준다.
      ② 지금 값과 범위의 자릿수가 다르다 — |지금| ≥ 범위 끝 가운데 큰 쪽 × `견줌자릿수`, 또는 범위가 1 이상인 수(금액 · 일수 꼴)이고 작은 쪽 끝 ≥ |지금| × `견줌자릿수`.
         매출 대비 비율로 낸 범위와 열마다 금액으로 적는 칸처럼 단위가 다른 둘이다. 0 에 가까운 증가율(지금) 대 소수 범위는 걸지 않는다(범위 끝이 1 미만)."""
    노드이름 = 노드.get("노드") if isinstance(노드, dict) else 노드
    if 칸.get("기저") in ("모름", "다른정의"):
        줄 = _가정원가줄(가정, 노드이름)
        if 줄 is not None and (줄.get("실적", "공시") != "공시" or 줄.get("옛식", "아니오") == "예"):
            return True, ("가정의 원가 줄 %s(%s)은 %s 줄이다 — E 의 「%s」 범위는 성격 분류기의 원가 줄에서 쟀고 번호만 같다(같은 정의라는 근거 없음 · 기저 %s)"
                          % (줄.get("번호"), 줄.get("이름") or "이름 없음", "실적 = %s" % 줄.get("실적") if 줄.get("실적", "공시") != "공시" else "옛식", 노드이름, 칸.get("기저")))
    # ③ 5차 결함 20: E 가 칸에 단 범위의 줄 구성(`정의항목` · 성격 항목)과 가정 원가 줄 k 의 이름이 부르는 항목이 다르다.
    #    넥센타이어 116: 범위는 운반비 + 광고비를 묶은 원가 줄 6 에서 쟀는데 가정 줄 6 은 광고선전비다. 줄 이름이 항목을 부르지 않으면 걸지 않는다
    항 = 칸.get("정의항목")
    줄 = _가정원가줄(가정, 노드이름)
    if isinstance(항, list) and 항 and 줄 is not None and 줄.get("이름"):
        import 성격별비용                                            # noqa: PLC0415
        분 = 성격별비용.분류("%s" % 줄["이름"])
        if 분 and 분[1].startswith("원가") and set(항) != {분[0]}:
            return True, ("가정의 원가 줄 %s(%s)은 「%s」 항목인데 E 의 범위는 %s(%s)로 잰 것이다. 줄 정의가 달라 범위를 내지 않는다"
                          % (줄.get("번호"), 줄["이름"], 분[0], " · ".join(항), " · ".join("%s" % y for y in (칸.get("정의구성") or [])[:6])))
    # ④ 7차 결함 5: 원가 줄 k 의 매출액 대비 비율 칸(80 꼴 · 112 꼴)인데 가정 줄이 연동기준 = 판매량이면 칸은 불변가격 매출(4번 092) 대비다.
    #    E 의 범위는 경상가격 매출 대비로 잰 계수라 같은 정의라는 근거가 없다(E 가 `분모` 를 「불변가격」 으로 적은 칸은 그대로 견준다)
    if 줄 is not None and 줄.get("연동기준") == "판매량" and "%s" % 칸.get("번호") in 원가비율번호 \
            and "불변" not in ("%s" % (칸.get("분모") or "")):
        return True, ("가정의 원가 줄 %s(%s)는 연동기준 = 판매량이라 A-%s 은 불변가격 매출(4번 092) 대비 비율이다. E 의 범위는 경상가격 매출 대비로 잰 것이라 "
                      "정의가 달라 범위를 내지 않는다" % (줄.get("번호"), 줄.get("이름") or "이름 없음", 칸.get("번호")))
    범 = 칸.get("범위")
    if _숫자(지금) and isinstance(범, (list, tuple)) and len(범) == 2 and all(_숫자(x) for x in 범):
        큰, 작은 = max(abs(범[0]), abs(범[1])), (0.0 if min(범) <= 0 <= max(범) else min(abs(범[0]), abs(범[1])))
        if (큰 > 0 and abs(지금) >= 큰 * 견줌자릿수) or (지금 != 0 and 작은 >= 1 and 작은 >= abs(지금) * 견줌자릿수):
            return True, ("지금 값 %s 와 범위 [%s, %s] 의 자릿수가 다르다(%.0f배 넘게 — 단위가 다른 둘: 비율 대 금액 꼴)"
                          % (_짧게(float(지금)), _짧게(float(min(범))), _짧게(float(max(범))), 견줌자릿수))
    return False, ""


def 범위확인(지금, 범위, 종류=None):
    """판단 칸 범위가 지금 값을 사이에 두지 않거나 지금 값의 ±50%(작은 값은 ±0.10)를 넘으면 → (까닭 목록, 밖) — 비고만 단다(S3R1-N2 · S3R2-N1).
    밖 = 지금 값이 실적 범위 밖 — 저자 가정이 실적을 벗어난 칸이다(공격적 가정). 순위에서 빼지 않고 문항이면 문장 맨 앞에 적는다.
    순위에서 빼는 것은 척도 오류(`척도오류`)와 기저 오류(`기저오류` — 엔진과 다른 정의 · 범위의 범위, S4R1-N1)뿐이다. ±50% 만 넘는 칸도 비고만 단다(사이클 업종의 회전일수처럼 실적 범위가 넓은 칸이 있다).
    예: 성과급이 섞인 1인당 인건비 증가율 [0.39, 0.50] 대 지금 값 0.054(밖) · 명목 금액 ÷ 마지막 해로 낸 수준 배수 [0.01, 1.0] 대 1(±50% 넘음)."""
    lo, hi = min(범위), max(범위)
    왜 = []
    밖 = not 범위안(지금, lo, hi, 종류)                            # S10R1-N4 — 끝에서 허용폭 안(반올림 · 부동소수 꼬리)은 안이다 · 종류 = 눈금(S10R2-N1)
    if 밖:
        왜.append("지금 값 %s 가 범위 [%s, %s] 밖" % (_짧게(지금), _짧게(lo), _짧게(hi)))
    폭 = max(abs(lo - 지금), abs(hi - 지금))
    문 = max(범위확인폭 * abs(지금), 범위확인바닥)
    if 폭 > 문:
        왜.append("범위 끝이 지금 값에서 %s 떨어진다(문턱 %s — 지금 값의 ±%.0f%% · 최소 %s)" % (_짧게(폭), _짧게(문), 범위확인폭 * 100, _짧게(범위확인바닥)))
    return 왜, 밖


def _짧게(x):
    return ("%.4g" % x) if isinstance(x, float) else ("%s" % x)


def _실적영업이익률(가정):
    """마지막 회계연도 실적의 영업이익률(원천 66 ÷ 62) — 원가율 줄의 차를 이익률 대비로 읽는 자. 없으면 None."""
    원 = 가정.get("원천") or {}
    o, m = 원.get("66") or {}, 원.get("62") or {}
    열 = sorted(c for c in m if ("%s" % c).startswith("FY") and ("%s" % c).endswith("A"))
    for c in reversed(열):
        if _숫자(m.get(c)) and m[c] and _숫자(o.get(c)):
            return o[c] / m[c]
    return None


def _구조판(가정, 칸, 번호, 시나리오):
    """S3R2-N3 — 칸의 `구조변경`(원가 줄의 수준지수 등)을 건 가정 사본과 그 판의 지금 값(`기본값`). 못 걸면 (None, 글)."""
    변 = 칸.get("구조변경")
    if not isinstance(변, dict) or not _숫자(칸.get("기본값")):
        return None, "구조변경 · 기본값 없음"
    a = copy.deepcopy(가정)
    k = 변.get("원가줄")
    줄 = next((x for x in ((a.get("구조") or {}).get("원가줄") or []) if x.get("번호") == k), None)
    if 줄 is None:
        return None, "구조에 원가 줄 %s 이 없다" % k
    for 키, 값 in 변.items():
        if 키 != "원가줄":
            줄[키] = 값
    열 = None
    for 벌 in (a.get("가정") or {}).values():
        한 = 벌.get(시나리오, 벌.get("공통")) if isinstance(벌, dict) else None
        if isinstance(한, dict) and any(str(c).endswith("E") for c in 한):
            열 = [c for c in 한 if str(c).endswith("E")]
            break
    if not 열:
        return None, "예측 열을 못 찾았다"
    a.setdefault("가정", {})[번호] = {s: {c: float(칸["기본값"]) for c in 열} for s in 시나리오목록}
    return a, "구조 %s 로 바꾼 판(%s = %s 로 채움)" % (", ".join("%s = %s" % kv for kv in 변.items() if kv[0] != "원가줄"), 번호, 칸["기본값"])


def _예측합(가정, 번호, 시나리오):
    """열별 가정의 예측 열 합(실적 열 · 영구기간 열 빼고) — 프로젝트 CAPEX 처럼 예측 열에만 서는 금액."""
    벌 = (가정.get("가정") or {}).get(번호)
    한 = 벌.get(시나리오, 벌.get("공통")) if isinstance(벌, dict) else None
    if not isinstance(한, dict):
        return 0.0
    return sum(v for k, v in 한.items() if _숫자(v) and not str(k).endswith("A") and str(k) != "TV")


def _기집행(가정, 프, 짝):
    """S6R1-N6 — 프로젝트의 기집행(평가기준일까지 쓴 몫) → (금액, 글). 차례: F 프로젝트의 `기집행`(수) → 가정 표 T12(1600 + 라인 —
    자산군별 기집행 합) → 없음(0 으로 보고 그렇게 적는다)."""
    if isinstance(짝, dict) and _숫자(짝.get("기집행")):
        return float(짝["기집행"]), "F 기집행"
    라인 = 프.get("라인") if isinstance(프, dict) else None
    if isinstance(라인, int):
        표 = ((가정.get("표") or {}).get("%d" % (1600 + 라인)))
        벌 = 표.get("기준", 표.get("공통", 표)) if isinstance(표, dict) else None
        if isinstance(벌, dict):
            값 = [v for v in 벌.values() if _숫자(v)]
            if 값:
                return float(sum(값)), "표 T12 라인 %d 기집행" % 라인
    return 0.0, "기집행 자료 없음 — 0 으로 봄"


def 프로젝트판단칸(가정, 시나리오, 기준주당, F=None):
    """S6-16(S5-19) — 프로젝트마다 판단 칸 둘을 잰다(가정 `구조.투자.프로젝트[]` — F `_raw/투자능력.json` 이 있으면 그 근거로).
      총액     A-86p(프로젝트 p 의 열별 CAPEX)를 함께 민다. 범위 = [예측 열 합, F 의 같은 이름 프로젝트 총액 − 기집행(남은 지출)] 을 감싸는 폭 —
               F 총액(공시 향후투자 · 회사 발화)은 이미 쓴 몫을 품으므로 앞으로 쓸 몫끼리 견준다(S6R1-N6). F 짝이 없으면 ±20%(판단 · 기저 모름).
               기저 엔진자(엔진이 그 줄을 그대로 읽는다)
      리드타임 구조.투자.프로젝트[p].리드타임 ±1년(0 아래로는 안 민다) — 구조를 바꾼 판에서 주당가치를 잰다
    → [(칸, 행)] — 판단칸민감도의 목록과 같은 꼴(근거강도 「추정」 — 문항 순위에 함께 든다). 행은 `독립`(한 표에서 따로 한 줄)."""
    낸 = []
    프들 = [x for x in (((가정.get("구조") or {}).get("투자") or {}).get("프로젝트") or []) if isinstance(x, dict)]
    F프 = {("%s" % (x.get("이름") or "")).strip(): x for x in ((F or {}).get("프로젝트") or []) if isinstance(x, dict)}
    for x in 프들:
        b = x.get("번호")
        if not isinstance(b, int):
            continue
        번호 = "%d" % (860 + b)
        이름 = ("%s" % (x.get("이름") or "프로젝트 %d" % b)).strip()
        지금 = _예측합(가정, 번호, 시나리오)
        행 = {"노드": "성장CAPEX", "번호": 번호, "이름": "프로젝트 총액 — %s" % 이름, "근거강도": "추정", "민감도": None, "비고": [], "독립": True,
             "손잡이방식": "배율"}
        칸 = {"번호": 번호, "이름": 행["이름"], "근거강도": "추정", "기저": "엔진자", "문항": False}
        if 지금 > 0:
            짝 = F프.get(이름) or next((y for n, y in F프.items() if n and (n in 이름 or 이름 in n)), None)
            총 = 짝.get("총액") if isinstance(짝, dict) and isinstance(짝.get("총액"), (int, float)) else None
            집, 집글 = _기집행(가정, x, 짝)
            남은 = (총 - 집) if 총 else None
            if 남은 and 남은 > 0:
                lo, hi = min(지금, 남은) / 지금, max(지금, 남은) / 지금
                if hi - lo < 0.2:
                    lo, hi = min(lo, 0.9), max(hi, 1.1)
                행["비고"].append("범위 = 예측 열 합 %s · F 총액 %s − 기집행 %s(%s) = 남은 지출 %s 을 감싸는 폭(%s)" % (
                    "{:,.0f}".format(지금), "{:,.0f}".format(총), "{:,.0f}".format(집), 집글, "{:,.0f}".format(남은), (짝.get("출처") or "")[:40]))
                칸["기저근거"] = "F 투자능력 프로젝트 총액 − 기집행(%s)" % (짝.get("태그") or "")
            else:
                lo, hi = 0.8, 1.2
                칸["기저"] = "모름"
                행["비고"].append(("F 총액 %s 이 기집행 %s 이하 — 남은 지출이 없다(총액 · 기집행 확인) · ±20%%(판단) · 기저 모름" % (
                    "{:,.0f}".format(총), "{:,.0f}".format(집))) if 총 else "F 총액 짝 없음 — ±20%(판단) · 기저 모름")
            try:
                h = {"이름": 행["이름"], "대상": [번호], "방식": "배율"}
                변 = []
                for 라벨, 배 in (("하주당", lo), ("상주당", hi)):
                    주, _ = 한판(가정, h, 배 - 1.0, 시나리오)
                    행[라벨] = 주
                    if 기준주당:
                        변.append(abs(주 - 기준주당) / abs(기준주당))
                행["민감도"] = max(변) if 변 else None
                칸["범위"] = [round(지금 * lo, 6), round(지금 * hi, 6)]
                행["지금"], 행["범위"] = 지금, list(칸["범위"])
            except Exception as e:                                # noqa: BLE001
                행["비고"].append("계산 불가: %s" % e)
            칸["민감도"] = 행["민감도"]
            낸.append((칸, 행))
        # 리드타임 ±1년
        행2 = {"노드": "성장CAPEX", "번호": "구조.투자.프로젝트[%d].리드타임" % b, "이름": "리드타임 — %s" % 이름, "근거강도": "추정", "민감도": None,
              "비고": [], "독립": True, "손잡이방식": "구조"}
        칸2 = {"번호": 행2["번호"], "이름": 행2["이름"], "근거강도": "추정", "기저": "엔진자", "문항": False}
        l0 = x.get("리드타임") or 0
        변 = []
        for dl in (-1, 1):
            if l0 + dl < 0:
                행2["하주당"] = 기준주당
                continue
            a = copy.deepcopy(가정)
            for y in a["구조"]["투자"]["프로젝트"]:
                if y.get("번호") == b:
                    y["리드타임"] = l0 + dl
            try:
                R = _조용히(계.계산, a, 시나리오)
                행2["하주당" if dl < 0 else "상주당"] = R["요약"]["주당가치"]
                if 기준주당:
                    변.append(abs(R["요약"]["주당가치"] - 기준주당) / abs(기준주당))
            except Exception as e:                                # noqa: BLE001
                행2["비고"].append("리드타임 %d 계산 불가: %s" % (l0 + dl, ("%s" % e)[:80]))
        행2["민감도"] = max(변) if 변 else None
        칸2["범위"] = [max(0, l0 - 1), l0 + 1]
        행2["지금"], 행2["범위"] = l0, list(칸2["범위"])
        칸2["민감도"] = 행2["민감도"]
        행2["비고"].append("지금 %s년 ±1년(0 아래는 안 민다)" % l0)
        낸.append((칸2, 행2))
    return 낸


def _판단출처(판행):
    """판단 칸 범위의 출처 글. 판정 6회차 O6-1. 범위가 편입 해를 가로지르면(`편입전해`) 「편입 전 해 포함」 을 붙여 사람이 보게 한다.
    값 · 순위 · 범위는 바꾸지 않는다(원인을 편입으로 단정하지 않는 D5-3 설계 그대로)."""
    글 = "판단 칸(%s · 근거 %s)" % (판행.get("노드"), 판행.get("근거강도") or "-")
    if 판행.get("편입전해"):
        글 += " · 편입 전 해 포함(%s)" % " · ".join(판행["편입전해"])
    return 글


def _편입섞임(칸, 편입, 섞밖=None):
    """판정 4회차 불편. 판단 칸 범위가 편입 전 해를 품는가. 편입 = {FY열: 글}(동인진단 `편입해`). 칸의 해는 `국면구간` 의 열과 `실적값` 의 열이다.
    실적값 이름에 「n년」 이 있으면 그 열은 n년 구간(끝 해 - n ~ 끝 해)이라 편입 해를 가로지르면 섞인 것이다. 그 밖의 열은 편입 해보다 앞이면 섞인 것이다.
    낸다: 글 또는 None. 칸에 이미 `구조단절`(156 꼴)이 있으면 None. 섞밖(목록)을 주면 섞인 열을 거기에 더한다(판정 6회차 O6-1. 범위 출처 글)."""
    if not 편입 or not isinstance(칸, dict) or 칸.get("구조단절"):
        return None
    편해 = sorted(y for y in (_해키(c) for c in 편입) if y)
    if not 편해:
        return None
    p = 편해[-1]
    열들 = []                                                     # (열, 구간 연수 또는 0)
    for v in ((칸.get("국면구간") or {}).values() if isinstance(칸.get("국면구간"), dict) else []):
        열들 += [("%s" % c, 0) for c in (v if isinstance(v, (list, tuple)) else [])]
    for 이름, d in ((칸.get("실적값") or {}).items() if isinstance(칸.get("실적값"), dict) else []):
        m = re.search(r"(\d+)\s*년", "%s" % 이름)
        열들 += [("%s" % c, int(m.group(1)) if m else 0) for c in ((d or {}) if isinstance(d, dict) else {})]
    섞 = []
    for c, n in 열들:
        y = _해키(c)
        if y is None:
            continue
        if (n and y - n < p <= y) or (not n and y < p):
            섞.append(c if not n else "%s(%d년 구간)" % (c, n))
    if not 섞:
        return None
    if isinstance(섞밖, list):
        섞밖 += sorted(set(섞))
    키 = next(c for c in 편입 if _해키(c) == p)
    # 판정 5회차 D5-3. 칸의 자(분모 구성)가 편입 해 앞뒤로 바뀌었는지는 원천에서 보지 못한다. 가로지른다는 사실만 적고 원인을 편입으로 단정하지 않는다.
    # 범위에서 해를 빼지 않는다(자가 바뀌었다는 근거가 있는 칸은 동인진단이 `구조단절` 로 따로 적는다. 156 꼴)
    return ("편입 해를 가로지름. 범위에 편입(%s: %s) 앞 해 %s 가 든다. 편입이 이 칸의 자(분모 구성)를 바꿨는지는 원천에서 보지 못해 범위에 둔다. "
            "범위 밖이어도 그 원인을 편입으로 단정하지 않는다"
            % (키, ("%s" % 편입[키])[:120], " · ".join(sorted(set(섞)))))


def 판단칸민감도(가정, 지도, 시나리오="기준", 문턱=0.05, 몇=3, F=None, 편입=None):
    """동인 지도 노드마다 판단 칸을 범위 양 끝으로 민 주당가치 변동 — 지도를 고쳐(민감도 · 문항) 돌려주고 판단 칸 목록도 낸다.
    범위가 지금 값을 사이에 두지 않거나 지금 값의 ±50% 를 넘는 칸은 `범위확인` = 참 · 비고 「범위 확인」 — **순위는 그대로다**(S3R2-N1).
    지금 값이 범위 밖인 칸(저자 가정이 실적을 벗어난 칸)이 문항이면 문항 문장 맨 앞에 「지금 값이 실적 범위 밖」을 싣는다.
    순위에서 빼는 것은 칸의 척도가 가정 칸의 척도와 다른 칸(`척도오류`)과 범위의 기저가 엔진자가 아닌 칸(`기저오류` — S4R1-N1)뿐이다.
    칸에 `구조변경` · `기본값` 이 있으면 그 구조로 바꾼 판에서 민다."""
    가정 = copy.deepcopy(가정)
    R0 = _조용히(계.계산, 가정, 시나리오)
    기준주당 = R0["요약"]["주당가치"]
    목록 = []
    for 노드 in (지도.get("노드") or []):
        if not isinstance(노드, dict):
            continue
        for 칸 in (노드.get("판단칸") or []):
            if not isinstance(칸, dict):
                continue
            번호 = _번호꼴(칸.get("번호", ""))          # S10-06 — 「080」(옛 E · 사람) = 가정 키 「80」 — 줄근거범위 · ㊿ 과 같은 꼴
            범위 = 칸.get("범위") if isinstance(칸.get("범위"), (list, tuple)) and len(칸.get("범위")) == 2 else None
            행 = {"노드": 노드.get("노드"), "번호": 번호, "이름": 칸.get("이름"), "근거강도": 칸.get("근거강도") or 노드.get("근거강도"),
                 "민감도": None, "비고": []}
            if 칸.get("기저"):                                        # 판정 7회차 J7-3. 한 표가 다른자 줄을 엔진 자로 다시 잴지 가린다
                행["기저"] = 칸["기저"]
            if 칸약표지(칸):                                          # 판정 7회차 J7-2. 범위 근거 약 표지(사용권 상각 빠짐)
                행["약표지"] = 칸약표지(칸)
            칸["민감도"], 칸["문항"] = None, False
            칸.pop("범위확인", None)
            if not 번호.isdigit() or not 범위 or not all(_숫자(x) for x in 범위):
                행["비고"].append("가정 번호 · 범위가 아니라 잴 수 없다")
                목록.append((칸, 행))
                continue
            판 = 가정
            지금 = _지금값(가정, 번호, 시나리오)
            if 지금 is None and 칸.get("구조변경"):
                판, 말 = _구조판(가정, 칸, 번호, 시나리오)
                if 판 is None:
                    행["비고"].append("구조 판단 칸 — %s · 잴 수 없다" % 말)
                    목록.append((칸, 행))
                    continue
                지금 = float(칸["기본값"])
                행["비고"].append(말)
            if 지금 is None:
                행["비고"].append("가정 파일에 이 번호의 값이 없다 — 잴 수 없다")
                목록.append((칸, 행))
                continue
            if 칸.get("값") is None:
                행["비고"].append("값 null — 가정 파일의 지금 값(%s)을 바탕으로 범위 양 끝을 민다" % 지금)
            다름, 다름글 = 정의다름(가정, 노드, 칸, 지금)
            if 다름:                                              # 견주지 않는다 — 범위 밖 판정도 범위 끝으로 밀기도 하지 않는다(문항 후보 밖)
                행["순위밖"] = True
                행["순위밖까닭"] = "정의 다름: %s" % 다름글       # 10차 결함 15. 결합에서 뺀 까닭을 낱낱이
                행["견줌없음"] = 다름글
                칸["범위확인"] = 행["범위확인"] = True
                행["지금"], 행["범위"] = 지금, [min(범위), max(범위)]
                행["비고"].append("정의가 달라 견주지 않음 — %s · 순위 · 문항에서 뺐다(가정 칸과 같은 정의 · 단위로 범위를 다시 낸다)" % 다름글)
                목록.append((칸, 행))
                continue
            확, 밖 = 범위확인(지금, 범위, 칸.get("척도") or 가정칸척도(번호))      # S10R2-N1 — 눈금은 칸의 척도에서
            척틀, 척글 = 척도오류(칸, 번호)
            if 확:
                칸["범위확인"] = 행["범위확인"] = True
                행["범위밖"] = 밖
                행["지금"], 행["범위"] = 지금, list(범위)
                행["비고"].append("범위 확인 — %s" % " · ".join(확))
                if 밖 and 번호 == "156":                        # 8차 결함 16. 범위 밖의 까닭이 자(분모)일 수 있다. 엔진 자로 다시 센 실적을 싣는다
                    자글 = 상각률자대조(가정, R0, 지금, 범위)
                    if 자글:
                        행["비고"].append(자글)
                        행["자대조"] = 자글
            if 척틀:
                행["순위밖"] = True
                행["순위밖까닭"] = "척도 오류: %s" % 척글
                칸["범위확인"] = 행["범위확인"] = True
                행["비고"].append("척도 오류 — %s · 문항 순위에서 뺐다(범위부터 고친다)" % 척글)
            if 칸.get("기저") == "모름":
                물음 = 거친범위설정()["기저모름"] == "물음"                  # 9차 결함 11. 자를 모르는 범위는 순위를 내리고 범위의 자를 묻는다(판단값)
                if 물음:
                    행["기저모름"] = True
                행["비고"].append("기저 모름. 범위가 엔진이 읽는 자 위에서 쟀는지 E 가 가리지 못했다(%s) · %s" % (
                    ("%s" % 칸.get("기저근거"))[:80] if 칸.get("기저근거") else "근거 없음",
                    "순위를 내리고 범위의 자를 묻는다(판단값 `거친범위.기저모름`)" if 물음 else "순위에는 남긴다"))
            if 칸.get("한점범위"):                                     # 판정 3회차 R3. 한 표 ① · 줄근거범위가 이 표지로 엔진 자 실적에 물러선다
                행["한점"] = True
            if 칸.get("구조단절"):                                     # 판정 3회차 R2. 편입 전 구조로 잰 범위
                행["비고"].append("구조 단절. %s" % ((칸["구조단절"] or {}).get("글") or "범위가 편입 전 구조로 잰 값이다"))
            else:                                                      # 판정 4회차 불편 · 판정 5회차 D5-3. 회전일수 · 배수 범위가 편입 해를 가로지르는 칸(표지만)
                섞열 = []
                섞글 = _편입섞임(칸, 편입, 섞열)
                if 섞글:
                    행["편입가로지름"] = True                              # 판정 5회차 D5-3. 원인 단정이 아니라 사실 표지(종전 `구조단절`)
                    행["편입전해"] = 섞열                                  # 판정 6회차 O6-1. 범위 출처 글에 「편입 전 해 포함」 으로 싣는다(값 · 순위 그대로)
                    행["비고"].append(섞글)
            if 칸.get("한점범위") or 칸.get("표본부족"):              # 11차 오뚜기 Q1. 한 해 값 · 최소 창 미만 표본으로 선 범위
                표부 = 칸.get("표본부족") if isinstance(칸.get("표본부족"), dict) else {}
                표글 = ("표본 %s해(최소 창 %s해 미만)" % (표부.get("표본해"), 표부.get("최소창"))) if 표부 else ""
                if 칸.get("한점범위") and 거친범위설정()["한점범위"] == "물음":
                    행["기저모름"] = True                                    # 순위를 내리고 범위를 묻는다(기저 모름과 같은 길)
                    행["한점범위"] = True
                    행["비고"].append("한 점 범위. 양 끝이 같다(%s). 정상 수준의 폭이 아니다 · 순위를 내리고 범위를 묻는다(판단값 `거친범위.한점범위`)"
                                    % (표글 or "한 해 값"))
                else:
                    행["비고"].append("범위 표지. %s%s" % (표글, " · 양 끝이 같은 한 점" if 칸.get("한점범위") else ""))
            기틀, 기글 = 기저오류(칸)
            if 기틀:
                행["순위밖"] = True
                행["순위밖까닭"] = "기저 오류: %s" % 기글
                칸["범위확인"] = 행["범위확인"] = True
                행["비고"].append("기저 오류 — %s · 문항 순위에서 뺐다(엔진자 위에서 범위를 다시 낸다)" % 기글)
            elif not 척틀:
                자틀, 자글 = 자배율어긋남(지금, 범위, 칸.get("척도") or 가정칸척도(번호))
                if 자틀:                                          # 에스원 오픈 판정 2번. 기저 표지가 엔진자여도 지금 값과 범위가 배율로 벌어지면 다른 자로 보고 뺀다
                    행["순위밖"] = True
                    행["순위밖까닭"] = "자 불일치: %s" % 자글
                    칸["범위확인"] = 행["범위확인"] = True
                    행["비고"].append("자 불일치. %s · 문항 순위에서 뺐다(엔진이 읽는 자 위에서 범위를 다시 낸다)" % 자글)
            if 판 is not 가정:
                행["구조판"] = True                                # 구조를 바꾼 판 — 한 표에서 따로 한 줄(S9-01)
                행["손잡이방식"] = "구조"
            try:
                h = _예측손잡이(판, 번호, {"이름": 칸.get("이름") or 번호, "대상": [번호]})      # S10-10 — g 규약 줄은 예측 열만
                행["척도"] = 칸.get("척도")
                행["지금자"] = "예측"
                변 = []
                lo, hi = min(범위), max(범위)
                for 라벨, 끝 in (("하주당", lo), ("상주당", hi)):
                    주, _ = 한판(판, h, 끝 - 지금, 시나리오)
                    행[라벨] = 주
                    if 기준주당:
                        변.append(abs(주 - 기준주당) / abs(기준주당))
                행["민감도"] = max(변) if 변 else None
                행["지금"], 행["범위"] = 지금, [lo, hi]
            except Exception as e:                                # noqa: BLE001
                행["비고"].append("계산 불가: %s" % e)
            칸["민감도"] = 행["민감도"]
            행["칸id"] = id(칸)
            목록.append((칸, 행))
    목록 += 프로젝트판단칸(가정, 시나리오, 기준주당, F)            # S6-16 — 프로젝트 총액 · 리드타임(설비 집약 회사의 가장 큰 손잡이)
    추정 = sorted([x for x in 목록 if x[1]["근거강도"] == "추정" and x[1]["민감도"] is not None and not x[1].get("순위밖") and not x[1].get("기저모름")],
                key=lambda x: -x[1]["민감도"])
    for k, (칸, 행) in enumerate(추정, start=1):
        if k <= 몇 and 행["민감도"] >= 문턱:
            칸["문항"] = True
    for 칸, 행 in 목록:
        행["문항"] = 칸["문항"]
        if 칸["문항"] and 행.get("범위밖"):
            칸["문항문장"] = 행["문항문장"] = ("지금 값이 실적 범위 밖 — 지금 %s · 범위 [%s, %s] · 민감도 %.1f%%. 저자 가정이 실적을 벗어난 칸이다 — 값을 그대로 둘지 "
                                         "범위 안으로 옮길지 묻는다" % (_짧게(행["지금"]), _짧게(min(행["범위"])), _짧게(max(행["범위"])), 행["민감도"] * 100))
            if 행.get("자대조"):
                칸["문항문장"] = 행["문항문장"] = 행["문항문장"] + " · " + 행["자대조"]
    # 통지 차례 — 범위 확인 칸(척도 · 기저 오류 · 지금 값이 범위 밖)을 맨 앞에(S3R1-N2 · 집대성 3단계 통지)
    차례 = sorted(목록, key=lambda x: (0 if x[1].get("순위밖") else (1 if x[1].get("범위밖") else (2 if x[1].get("범위확인") else 3))))
    return 지도, [행 for _, 행 in 차례]


def 대안값(가정, 대안들, 시나리오="기준"):
    """멈춤 선택지 값 — 대안 가정마다 같은 엔진으로 주당가치 · 영구기간 영업이익률(결과) · 예측기간 WACC 를 낸다."""
    out = []
    for 이름, 대안 in [("기준 가정", 가정)] + list(대안들):
        try:
            오류, _ = E.검증(대안)
            if 오류:
                raise E.가정오류(" / ".join(오류[:3]))
            R = _조용히(계.계산, 대안, 시나리오)
            out.append({"이름": 이름, "주당": R["요약"]["주당가치"], "영구기간영업이익률": R["요약"].get("영구기간영업이익률"),
                        "WACC": R["요약"].get("예측기간WACC")})
        except Exception as e:                                    # noqa: BLE001
            out.append({"이름": 이름, "오류": str(e)})
    return {"시나리오": 시나리오, "대안": out}


# ══════════════════════════════════════════════════════════════ 한 표 · 한 잣대 (S9-01 · 02 · 10 · 11 · 2026-10-17)
#
# 거친 바퀴는 모든 손잡이를 「근거가 허용하는 범위의 양 끝」으로 민다 — 일률 폭(배율 ±10% · 가산 ±1%p)으로 순위를 내지 않는다.
# 일률 폭으로 매긴 순위는 사업이 아니라 폭 관례를 잰다(실측: 영업이익률 3% 인 판에서 원가율 ±10% 가 ±181% — 관측된 원가율 폭은 대개 ±1%p 안팎).
# 범위의 출처 차례(먼저 찾은 것을 쓴다)
#   ① 판단 칸 `범위`(E — 동인 지도 · 없으면 동인진단의 판단 칸)        ② B1 · B2 축의 `근거범위`(축배선)
#   ③ `--축 번호:방식:하,상` 으로 사람이 준 폭 · 선언 손잡이의 `범위` + `근거`
#   ④ 엔진 자 실적 — 그 가정 줄의 실적 열(엔진이 같은 줄을 읽는다) · 엔진이 같은 정의로 낸 실적 열의 비율(원가 줄 비율 · 회전일수 · 상각률 ·
#      인건비율 · 배분율 · 임금상승률 — `엔진자실적`)
#   ⑤ 운영 동종 띠(`관측.운영동종`) · 대상 영업이익률 실적(`관측.대상영업이익률`) · 성숙 동종(`관측.성숙동종`)
#   ⑥ 외부 제약 경로(가정 `제약.원가[]` 의 `적용행` · `경로`)
#   ⑦ RONIC — 우위가 사라지는 끝 = 영구기간 WACC ~ 지금 값
# 범위가 없는 손잡이는 「범위 없음」 목록에 두고 **순위 · 문항에서 뺀다**(통지 — 범위를 먼저 세운다). 그 목록의 값은 참고(엔진 기본 폭)이다.
# 같은 대상의 줄은 하나로 합친다(축 후보 · 판단 칸 · 선언 손잡이). 같은 이야기의 줄(같은 매출 구분의 가동률 · 수율)은 한 손잡이로 묶는다.
# 율 줄은 정의역을 건다 — 가동률 · 수율 · 배분율 · 비중은 [0, 1], 가동률 × 수율 ≤ 1(상한에 닿은 줄은 감산만), 비율 · 일수는 0 밑으로 안 민다.
# 시나리오 축이 될 수 없는 손잡이(WACC · 영구성장률 · 결과인 영구기간 영업이익률)는 순위에 남기되 「축 아님 — 민감도로 본다」 · 문항에서 뺀다.
# 결정 3 의 문턱(상위 3 ∩ ±5%)은 이 한 표에 한 번 적용한다. 판단 칸만인 줄은 근거 강도 「추정」일 때만 문항 후보다(실측 근거 칸은 묻지 않는다).
# 칸마다 지금 값의 위치(범위 안 %)와, 값을 올리는 쪽 끝 기준의 위치(유리쪽위치)를 싣는다 — 순위 줄이 모두 같은 쪽 끝이면 「습관 신호」.
# 문항마다 멈춤 문장의 네 요소 뼈대(원인 · 문제 여부 · 선택지 값 · 안 고르면)와 선택지 값(잠정 값 · 하 · 상의 주당가치)을 낸다(집대성 3-1 · S9-10).

상한하나 = ({b + 25 * (s - 1) for s in range(1, 6) for b in (273, 277)}            # 가동률 · 수율
          | {134, 138, 142, 168, 172, 702}                                         # 배분율
          | {700 + 10 * k + 4 for k in range(1, 8)}                                # 보조 산식 비중
          | {1000 + 100 * s + j for s in range(1, 6) for j in range(1, 16)})       # 라인 배분율
축아님대상 = {"212": "영구성장률 — 무위험이자율에 묶인다", "WACC.예측기간": "할인율", "WACC.영구기간": "할인율",
            "영구이익률가감": "영구기간 영업이익률은 결과다(영구열)"}
운영동종지표 = {"178": "매출채권회전일수", "182": "재고자산회전일수", "186": "매입채무회전일수", "851": "매출대비CAPEX"}
참고폭글 = "참고 — 엔진 기본 폭(근거 범위 아님)"
관측최근해 = 7            # 대상 영업이익률 실적은 최근 일곱 해 — 사이클 한 번을 담고 창업기 · 옛 구조는 덜어낸다(「가장 최근 구조 블록」)
최소실적해 = 3            # 엔진 자 실적 범위는 회계연도 셋 이상(둘이면 범위가 아니라 두 점이다)


def _실적값들(가정, 번호, 시나리오):
    """그 가정 줄의 실적 열 값(기간 ID 가 A 로 끝나는 칸) — {열: 값}."""
    벌 = (가정.get("가정") or {}).get("%s" % 번호)
    if not isinstance(벌, dict):
        return {}
    한 = 벌.get(시나리오, 벌.get("공통"))
    if not isinstance(한, dict):
        return {}
    return {k: v for k, v in 한.items() if str(k).endswith("A") and _숫자(v)}


def _FY(열들):
    """회계연도 실적 열(FY…A)만 — 반기 · 분기 실적과 예측 열은 뺀다. 0 은 자료 없음으로 본다(실적 비율 · 일수가 꼭 0 인 해는 드물다 — 원천 빈칸이 0 으로 흐른 자리)."""
    return {k: v for k, v in 열들.items() if str(k).startswith("FY") and str(k).endswith("A") and _숫자(v) and v != 0}


def 엔진자실적(가정, R, 번호):
    """S9-01 ④ — 엔진이 그 가정 줄과 같은 정의로 낸 실적 열(회계연도 FY…A 만) → ({열: 값}, 글). 모르는 줄은 ({}, None).
    원가 줄 비율(80 꼴 = 원가 줄 금액 ÷ 매출액) · 회전일수(9번 21~23) · 기타 순운전자본 ÷ 매출(9번 13 ÷ 4번 54) · 상각률(8번 상각 ÷ 기초 순장부 + 취득 · 대체의 절반) ·
    퇴직급여율(7번 32 ÷ 31) · 복리후생비율(7번 33 ÷ 31) · 인건비율(7번 44) · 성과급 지급률(7번 42) · 인건비 배분율(7번 19 · 20 · 21) · 임금상승률(7번 15)."""
    n = "%s" % 번호

    def 줄(시트, r):
        return (R.get(시트) or {}).get(r) or {}

    def 나눔(a, b):
        return {c: a[c] / b[c] for c in a if c in b and _숫자(a[c]) and _숫자(b[c]) and b[c]}

    매 = _FY(줄("4.Sales", "54"))
    비율 = {"80": ("5.COGS", "10"), "84": ("5.COGS", "13"), "88": ("5.COGS", "14"), "92": ("5.COGS", "15"),
          "112": ("6.SG&A", "12"), "116": ("6.SG&A", "14"), "120": ("6.SG&A", "15")}
    if n in 비율:
        # 5차 결함 20: 가정의 원가 줄 k 가 실적 = 잔여 줄이면 엔진의 그 줄 실적은 합계에서 다른 줄을 뺀 나머지라 인건비 · 상각이 들어 있다.
        # 예측의 그 줄(인건비 · 상각을 뺀 나머지)과 정의가 달라 범위를 내지 않는다(넥센타이어 88)
        k = {"80": 1, "84": 2, "88": 3, "92": 4, "112": 5, "116": 6, "120": 7}[n]
        가줄 = _가정원가줄(가정, "원가줄%d" % k)
        if 가줄 is not None and 가줄.get("실적") == "잔여":
            return {}, ("정의 다름. 가정의 원가 줄 %d(%s)는 실적 = 잔여 줄이다. 엔진의 그 줄 실적에는 인건비 · 상각이 들어 있어 예측 정의와 달라 "
                        "실적 범위를 내지 않았다" % (k, 가줄.get("이름") or "이름 없음"))
        if 가줄 is not None and 가줄.get("연동기준") == "판매량":        # 7차 결함 5. 칸은 불변가격 매출(4번 092) 대비, 실적은 경상가격 매출 대비
            return {}, ("정의 다름. 가정의 원가 줄 %d(%s)는 연동기준 = 판매량이라 비율이 불변가격 매출(4번 092) 대비다. 엔진 실적(원가 줄 금액 ÷ 매출액)은 "
                        "경상가격 매출 대비라 실적 범위를 내지 않았다. 불변가격 매출 대비로 잰 범위를 선언 손잡이(범위꼴 절대)에 적는다"
                        % (k, 가줄.get("이름") or "이름 없음"))
        # 판정 4회차 O-N1. 구조.원가.재고변동반영 = 예 이면 실적 5번 줄은 매입액이고 재고 변동은 5번 153 에 따로 선다. 예측은 153 = 재고 증가 × 701 이라
        #   701 이 1 보다 작으면 예측의 원가 줄 금액은 그만큼 소비액 쪽이다. 같은 자의 실적 = (줄 금액 - 153 × (1 - 701)) ÷ 매출액.
        #   재고 변동이 어느 줄 몫인지 이름(판단값 `거친범위.재고줄낱말`)으로 한 줄을 못 가르면 범위를 「다른 자」 로 낸다(한 표가 순위 밖 · 결합에서 뺀다)
        구원 = (((가정 or {}).get("구조") or {}).get("원가") or {})
        if 구원.get("재고변동반영") == "예" and 가줄 is not None and k <= 4:
            반 = _시점값(가정, "701", "기준")
            반 = float(반) if _숫자(반) else 0.0
            if 반 < 1.0 - 1e-9:
                낱 = [w for w in (거친범위설정().get("재고줄낱말") or []) if isinstance(w, str) and w]
                재줄 = [x for x in (((가정.get("구조") or {}).get("원가줄")) or []) if isinstance(x, dict) and ("%s" % x.get("번호", "")).isdigit()
                      and int("%s" % x["번호"]) <= 4 and x.get("실적", "공시") == "공시" and any(w in ("%s" % (x.get("이름") or "")) for w in 낱)]
                재153 = {c: v for c, v in 줄("5.COGS", "153").items() if str(c).startswith("FY") and str(c).endswith("A") and _숫자(v)}
                금 = _FY(줄(*비율[n]))
                if len(재줄) == 1 and int("%s" % 재줄[0]["번호"]) == k:
                    return ({c: (금[c] - 재153.get(c, 0.0) * (1.0 - 반)) / 매[c] for c in 금 if c in 매 and 매[c]},
                            "엔진 자 실적((원가 줄 금액 + 재고 변동 몫) ÷ 매출액. 구조.원가.재고변동반영 = 예 · 701 = %g 라 예측의 이 줄은 재고 변동의 %.0f%% 를 품는다. 매입액 ÷ 매출액이 아니다)"
                            % (반, (1.0 - 반) * 100))
                if len(재줄) != 1:
                    return 나눔(금, 매), ("다른 자. 구조.원가.재고변동반영 = 예 · 701 = %g 라 예측의 원가 줄은 재고 변동 몫을 품는데 그 몫이 어느 줄 것인지 "
                                       "줄 이름으로 가르지 못했다(판단값 `거친범위.재고줄낱말` 에 맞는 줄 %d개). 실적(매입액 ÷ 매출액)은 다른 자다. "
                                       "재고 변동을 품는 줄 이름을 적거나 범위를 사람이 정한다" % (반, len(재줄)))
        return 나눔(_FY(줄(*비율[n])), 매), "엔진 자 실적(원가 줄 금액 ÷ 매출액)"
    if n in ("178", "182", "186"):
        return _FY(줄("9.WC", {"178": "21", "182": "22", "186": "23"}[n])), "엔진 자 실적(9번 회전일수)"
    if n == "190":
        return 나눔(_FY(줄("9.WC", "13")), 매), "엔진 자 실적(기타 순운전자본 ÷ 매출액)"
    if n == "156":
        상, 기, 취, 대 = (_FY(줄("8.CapEx", r)) for r in ("19", "16", "17", "18"))
        # 판정 3회차 R1. 리스부채포함 = 포함이면 엔진 밑(8번 16)에 사용권이 들고 예측 상각이 사용권 상각까지 맡는다. 실적 8번 19(원천 77)는
        # 유형 몫만이라 분자를 원천 579 - 78(성격별 상각 합에서 무형 상각을 뺀 값, 동인진단 156 과 같은 분자)로 바꾼다. 579 가 없는 해는 8번 19 그대로
        원 = 가정.get("원천") or {}
        포함 = (((가정.get("스위치") or {}).get("리스부채포함")) or "포함") != "제외"
        바꾼 = 0
        if 포함:
            상 = dict(상)
            for c in list(상):
                t, m = (원.get("579") or {}).get(c), (원.get("78") or {}).get(c)
                if _숫자(t) and t > 0:
                    상[c] = t - (m if _숫자(m) else 0.0)
                    바꾼 += 1
        낸 = {}
        for c in 상:
            밑 = (기.get(c) or 0.0) + ((취.get(c) or 0.0) + (대.get(c) or 0.0)) / 2
            if 밑 and c in 기:
                낸[c] = 상[c] / 밑
        return 낸, ("엔진 자 실적((579 - 78) ÷ (기초 유형 + 사용권 순장부 + 취득 · 대체의 절반))" if 바꾼 else
                   "엔진 자 실적(유형 상각 ÷ (기초 순장부 + 취득 · 대체의 절반))")
    if n in ("511", "512"):
        return 나눔(_FY(줄("7.Payroll", "32" if n == "511" else "33")), _FY(줄("7.Payroll", "31"))), "엔진 자 실적(7번 급여 대비)"
    if n == "520":
        return _FY(줄("7.Payroll", "44")), "엔진 자 실적(7번 인건비 ÷ 매출액)"
    if n == "510":
        return _FY(줄("7.Payroll", "42")), "엔진 자 실적(7번 성과급 지급률)"
    if n in ("134", "138", "142"):
        return _FY(줄("7.Payroll", {"134": "19", "138": "20", "142": "21"}[n])), "엔진 자 실적(7번 기능별 배분율)"
    if n == "504":
        return _FY(줄("7.Payroll", "15")), "엔진 자 실적(7번 1인당 급여 상승률)"
    return {}, None


def 상각률자대조(가정, R, 지금, 범위=None):
    """8차 결함 16. 상각률 156 이 범위 밖일 때 자를 견준다. 엔진 자(유형 상각 ÷ (기초 순장부 + 취득 · 대체의 절반))와
    기말 잔액 자(유형 상각 ÷ 기말 순장부)로 실적을 다시 세어 지금 값이 어느 자에 가까운지 적는다. 값은 바꾸지 않는다(사람 몫).
    돌려주는 것은 글(못 세면 빈 글)."""
    try:
        엔, _글 = 엔진자실적(가정, R, "156")
        상, 말 = (_FY(((R.get("8.CapEx") or {}).get(r)) or {}) for r in ("19", "21"))
    except Exception:                                             # noqa: BLE001
        return ""
    기 = {c: 상[c] / 말[c] for c in 상 if c in 말 and _숫자(말[c]) and 말[c]}
    if not 엔 or not _숫자(지금):
        return ""

    def 줄(d):
        return " · ".join("%s %.1f%%" % (c.replace("A", ""), d[c] * 100) for c in sorted(d))

    글 = "자 대조(156): %s %s" % (("엔진 자 = (579 - 78) ÷ (기초 순장부 + 취득 · 대체의 절반)" if _글 and "579" in _글 else
                                   "엔진 자 = 유형 상각 ÷ (기초 순장부 + 취득 · 대체의 절반)"), 줄(엔))
    if 기:
        글 += ". 기말 잔액 자 = 유형 상각 ÷ 기말 순장부 %s" % 줄(기)
        끝 = max(set(엔) & set(기)) if set(엔) & set(기) else None
        if 끝:
            가엔, 가기 = abs(지금 - 엔[끝]), abs(지금 - 기[끝])
            if 가기 < 가엔:
                글 += (". 지금 값 %.1f%% 는 %s 기말 잔액 자(%.1f%%)에 더 가깝다. 근거가 기말 잔액으로 셌으면 엔진 자로 다시 센 값(%.1f%%)과 견준다"
                      % (지금 * 100, 끝.replace("A", ""), 기[끝] * 100, 엔[끝] * 100))
            else:
                글 += ". 지금 값 %.1f%% 는 %s 엔진 자(%.1f%%)에 더 가깝다" % (지금 * 100, 끝.replace("A", ""), 엔[끝] * 100)
    허 = 5e-4 * max(abs(x) for x in 범위) if 범위 and all(_숫자(x) for x in 범위) else 0.0       # 판정 3회차 R1. 범위는 유효숫자 넷으로 둥글린 값이다(계산 허용오차)
    if 범위 and all(_숫자(x) for x in 범위) and not any(min(범위) - 허 <= v <= max(범위) + 허 for v in 엔.values()):
        글 += ". 범위 [%.1f%%, %.1f%%] 도 엔진 자 실적과 겹치지 않아 범위의 자를 함께 본다" % (min(범위) * 100, max(범위) * 100)
    return 글 + ". 값은 사람이 정한다"


통계제안파일 = ("코호트.json", "수축.json", "국면.json", "상태공간.json", "계절추세.json", "계수사전.json")   # 2026-10-21 — 제안[].근거범위 를 가진 통계 도구(계수사전 2026-10-23 P4)


def 통계범위(가정경로, 번호):
    """2026-10-21 — 통계 도구 산출(`통계제안파일`)의 `제안[]` 가운데 `자리` 에 이 가정 번호(「A-576」 꼴)가 든 것의 `근거범위` →
    ((lo, hi), 글) 또는 (None, None). 근거범위가 열별 dict 면 전부 둘러싼다. 폴백 산출 · 파일 없음이면 (None, None) — 종전 차례 그대로다.
    한 표(④-0)와 `줄근거범위`(자체검사 ㊿)가 같은 자리에서 부른다 — 둘이 다른 범위를 보지 않게."""
    if not 가정경로:
        return None, None
    import 정상화                                                    # noqa: PLC0415
    n = _번호꼴(번호)
    값들, 출 = [], []
    for 이름 in 통계제안파일:
        d, _p = 정상화.파일찾기(이름, 가정경로)
        if not isinstance(d, dict) or d.get("폴백") or d.get("해당없음"):
            continue
        for x in d.get("제안") or []:
            if not isinstance(x, dict):
                continue
            자리글 = "%s" % x.get("자리")
            자리 = {_번호꼴(m) for m in re.findall(r"A-([0-9]+[a-z]?[0-9]*)", 자리글)}
            자리 |= {_번호꼴(m) for m in re.findall(r"판단칸\s*([0-9]+)", 자리글)}       # 수축.py 꼴 「판단칸 178」
            if n not in 자리:
                continue
            범 = x.get("근거범위")
            쌍 = list(범.values()) if isinstance(범, dict) else [범]
            수 = [v for p in 쌍 if isinstance(p, (list, tuple)) for v in p if _숫자(v)]
            if len(수) >= 2 and max(수) - min(수) > 1e-9 * max(1.0, abs(max(수))):   # 폭 0 범위는 손잡이를 0 으로 민다 — 건너뛴다(2026-10-21 시운전)
                값들 += 수
                출.append("%s(%s)" % (이름.replace(".json", ""), ("%s" % (x.get("딱지") or ""))[:50]))
    if len(값들) < 2:
        return None, None
    return (min(값들), max(값들)), "통계 제안 — " + " · ".join(출)


def 같은집단띠(가정경로, 번호):
    """2026-10-23 밤 W8 — 지속성.json 칸 「띠」(같은 집단 80% 띠 · 사후대조 보정)를 한 표 비고 한 줄로 → (글, 값) 또는 (None, None).
    **근거 범위의 차례에는 들지 않는다**(참고) — 1년 뒤 띠(회사의 지금 자리를 보는 지속성 띠가 먼저 · 없으면 기저율 띠)의 보정 전 → 보정 뒤와 q 를 적는다.
    칸 단위로 옮길 수 없는 칸(정의가 다른 변수 — 딱지 [유추])은 그 변수 이름을 붙여 단위가 다름을 밝힌다. 파일 · 칸 · 띠가 없으면 (None, None)."""
    if not 가정경로:
        return None, None
    import 정상화                                                    # noqa: PLC0415
    d, _p = 정상화.파일찾기("지속성.json", 가정경로)
    if not isinstance(d, dict):
        return None, None
    n = _번호꼴(번호)
    칸 = next((c for c in (d.get("칸") or []) if _번호꼴(c.get("번호")) == n and c.get("띠")), None)
    if not 칸:
        return None, None
    t = next((x for x in 칸["띠"] if x.get("k") == 1), 칸["띠"][0])
    종 = "지속성" if t.get("지속성") else "기저율"
    v = t.get(종)
    if not v:
        return None, None
    전, 뒤, 보 = v.get("보정전"), v.get("보정뒤"), v.get("보정") or {}
    단위말 = "" if t.get("칸단위") else " — [유추] %s 단위(칸과 정의가 다르다)" % t.get("변수")
    글 = "같은 집단 80%% 띠(%d년 뒤 · %s · %s · n %s) %s~%s%s%s" % (
        t.get("k"), 종, v.get("띠집단"), v.get("n"), _짧게(전[0]), _짧게(전[1]),
        (" → 사후대조 보정 %s~%s(%s · %s %s)" % (_짧게(뒤[0]), _짧게(뒤[1]), _q말(보), 보.get("가족"), 보.get("집단"))) if 뒤 else " · 보정 없음",
        단위말)
    return 글, {"k": t.get("k"), "띠종류": 종, "변수": t.get("변수"), "칸단위": t.get("칸단위"), "띠집단": v.get("띠집단"),
               "보정전": 전, "보정뒤": 뒤, "보정계수": 보.get("보정계수"), "보정계수_아래": 보.get("아래"), "보정계수_위": 보.get("위"),
               "보정방식": 보.get("방식"), "보정집단": ("%s %s" % (보.get("가족"), 보.get("집단"))) if 보 else None}


def _q말(보):
    """W9 — 꼬리별 q 가 다르면 「q 아래 a · 위 b」, 같으면(대칭 · 옛 지속성.json) 「q s」."""
    a, w, s = 보.get("아래"), 보.get("위"), 보.get("보정계수")
    if isinstance(a, (int, float)) and isinstance(w, (int, float)) and abs(a - w) > 1e-9:
        return "q 아래 %.2f · 위 %.2f" % (a, w)
    s = s if isinstance(s, (int, float)) else a
    return ("q %.2f" % s) if isinstance(s, (int, float)) else "q —"


def 줄근거범위(가정, 번호, R0, 시나리오="기준", 판단칸=None, 가정경로=None):
    """S9-01 · S9-08 — 가정 줄 하나의 근거 범위(거친 바퀴 한 표와 같은 차례에서 축 밖 재료만): 판단 칸(E — 범위가 있고 척도 · 기저 오류가 없는 칸) →
    통계 제안(2026-10-21 — `통계범위`, 가정경로를 줄 때만) → 가정 줄의 실적 열 · 엔진 자 실적(회계연도 셋 이상) → 관측 블록 → 외부 제약 경로.
    → ((lo, hi), 출처) 또는 (None, None). 자체검사 ㊿ 이 같은 함수를 쓴다."""
    n = _번호꼴(번호)
    for 노드, 칸 in (판단칸 or []):
        if _번호꼴(칸.get("번호")) == n and isinstance(칸.get("범위"), (list, tuple)) and len(칸["범위"]) == 2                 and all(_숫자(x) for x in 칸["범위"]) and not 척도오류(칸, n)[0] and not 기저오류(칸)[0] \
                and not 정의다름(가정, 노드, 칸, _지금값(가정, n, 시나리오))[0] and not 칸.get("한점범위"):
            # 판정 3회차 R3. 한 점 범위(한 해 값)는 근거 범위가 아니다. 아래 차례(엔진 자 실적)로 물러선다
            return (min(칸["범위"]), max(칸["범위"])), "판단 칸(%s)" % (노드.get("노드") if isinstance(노드, dict) else "-")
    r, 글 = 통계범위(가정경로, n)
    if r:
        return r, 글
    실 = _FY(_실적값들(가정, n, 시나리오))
    글 = "가정 줄의 실적 열"
    if len(실) < 최소실적해:
        실, 글 = 엔진자실적(가정, R0, n)
        if 글 and 글.startswith("다른 자"):                       # 판정 4회차 O-N1. 다른 자의 실적은 근거 범위로 쓰지 않는다
            실 = {}
    if 실 and len(실) >= 최소실적해:
        return (min(실.values()), max(실.values())), "%s %s~%s(%d해)" % (글, min(실), max(실), len(실))
    r, 글 = _관측범위(가정, n)
    if r:
        return r, 글
    지금 = _지금값(가정, n, 시나리오)
    if 지금 is not None:
        r, 글 = _제약범위(가정, n, 지금)
        if r:
            return r, 글
    return None, None


def _관측범위(가정, 대상):
    """S9-01 ⑤ — 관측 블록에서 그 손잡이의 범위 → ((lo, hi), 글) 또는 (None, None)."""
    관 = 가정.get("관측") or {}
    if 대상 == "영구이익률가감" or 대상 == "213":
        대 = [x.get("값") for x in (관.get("대상영업이익률") or []) if isinstance(x, dict) and _숫자(x.get("값"))][-관측최근해:]
        if len(대) >= 3:
            return (min(대), max(대)), "관측.대상영업이익률(최근 %d해 실적)" % len(대)
        지 = (((관.get("운영동종") or {}).get("지표") or {}).get("정상영업이익률") or {})
        동 = [x.get("값") for x in (지.get("값") or []) if isinstance(x, dict) and _숫자(x.get("값"))]
        if len(동) >= 2:
            return (min(동), max(동)), "관측.운영동종 정상영업이익률(%d곳)" % len(동)
        성 = [x.get("영업이익률") for x in (관.get("성숙동종") or []) if isinstance(x, dict) and _숫자(x.get("영업이익률"))]
        if len(성) >= 2:
            return (min(성), max(성)), "관측.성숙동종 영업이익률(%d곳)" % len(성)
        return None, None
    지표 = 운영동종지표.get("%s" % 대상)
    if 지표:
        지 = (((관.get("운영동종") or {}).get("지표") or {}).get(지표) or {})
        동 = [x.get("값") for x in (지.get("값") or []) if isinstance(x, dict) and _숫자(x.get("값"))]
        if len(동) >= 2:
            return (min(동), max(동)), "관측.운영동종 %s(%d곳)" % (지표, len(동))
    return None, None


def _실적영업이익률들(가정):
    """{FY…A: 영업이익률}(원천 66 ÷ 62). 12차 코웨이 M3 의 자사 관측 병기."""
    원 = 가정.get("원천") or {}
    o, m = 원.get("66") or {}, 원.get("62") or {}
    return {c: o[c] / m[c] for c in sorted(m) if re.fullmatch(r"FY\d{4}A", "%s" % c) and _숫자(m.get(c)) and m[c] and _숫자(o.get(c))}


def _성숙동종약(가정, 가정경로, lo, hi):
    """12차 코웨이 M3. 영구 영업이익률 범위가 관측.성숙동종 만으로 섰을 때 (근거약 글 또는 None, 병기 글). 동종이 모두 규모대 밴드 밖이거나
    자사 실적 영업이익률이 범위 밖이면 근거약 글을 낸다(값 · 범위는 그대로, 순위를 내린다). 병기 글은 자사 실적 범위다. 꼴 규칙이다(판단값 아님)."""
    이름들 = ["%s" % x.get("회사") for x in ((가정.get("관측") or {}).get("성숙동종") or []) if isinstance(x, dict) and x.get("회사")]
    표지 = _동종표지(os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "peers")) if 가정경로 else {}
    밖 = [n for n in 이름들 if any("밴드 밖" in t for t in (표지.get(n) or {}).get("뺌", []) + (표지.get(n) or {}).get("표시", []))]
    실 = _실적영업이익률들(가정)
    병기 = ("자사 실적 영업이익률 %.1f%%~%.1f%%(%s~%s, %d해)" % (min(실.values()) * 100, max(실.values()) * 100, min(실), max(실), len(실))) if 실 else None
    약 = []
    if 이름들 and len(밖) == len(이름들):
        약.append("범위가 규모대 밴드 밖 성숙 동종 %d곳(%s)으로만 섬" % (len(밖), " · ".join(밖)))
    if 실 and (max(실.values()) < lo or min(실.values()) > hi):
        약.append("자사 실적 영업이익률(%.1f%%~%.1f%%)이 범위 밖" % (min(실.values()) * 100, max(실.values()) * 100))
    return (" · ".join(약) or None), 병기


def _제약범위(가정, 대상, 지금):
    """S9-01 ⑥ — 가정 `제약.원가[]` 가운데 `적용행` 이 그 번호인 항목의 `경로` → ((lo, hi), 글). 지금 값을 함께 감싼다(경로는 앞으로의 값이다)."""
    for x in ((가정.get("제약") or {}).get("원가") or []):
        if not isinstance(x, dict) or ("%s" % x.get("적용행") or "").strip() not in ("%s" % 대상, "A-%s" % 대상):
            continue
        값 = [v for v in (x.get("경로") or {}).values() if _숫자(v)]
        if 값:
            return (min(값 + [지금]), max(값 + [지금])), "외부 제약 경로 — %s(%s)" % (x.get("이름") or "", x.get("조문") or "조문 미기재")
    return None, None


def _판단칸모음(지도, 진단):
    """동인 지도의 판단 칸(없으면 동인진단 `항목[].판정.판단칸`) → [(노드, 칸)]."""
    낸 = []
    for 노드 in ((지도 or {}).get("노드") or []):
        if isinstance(노드, dict):
            for 칸 in (노드.get("판단칸") or []):
                if isinstance(칸, dict):
                    낸.append((노드, 칸))
    if 낸 or not 진단:
        return 낸
    for x in (진단.get("항목") or []):
        판 = x.get("판정") if isinstance(x, dict) else None
        if isinstance(판, dict):
            노 = {"노드": x.get("노드"), "근거강도": 판.get("근거강도")}
            for 칸 in (판.get("판단칸") or []):
                if isinstance(칸, dict):
                    낸.append((노, 칸))
    return 낸


def _키(대상):
    """손잡이 대상 → 같은 대상이면 같은 열쇠(묶음 손잡이는 차례와 무관 — 636 + 626 = 626 + 636)."""
    return tuple(sorted("%s" % x for x in 대상))


def _번호꼴(x):
    x = ("%s" % x).replace("A-", "").strip()
    return ("%d" % int(x)) if x.isdigit() else x


def _정의역(대상, 척도, lo, hi, 지금, 가정, 시나리오):
    """S9-02 — 율 줄 정의역. → (lo, hi, 비고 목록)."""
    비고 = []
    n = int(대상) if ("%s" % 대상).isdigit() else None
    if n is not None and n in 상한하나:
        if hi > 1:
            비고.append("상한 1 — %.4g → 1" % hi)
            hi = 1.0
        if lo < 0:
            lo = 0.0
    if n is not None and any(n == 273 + 25 * (s - 1) for s in range(1, 6)):        # 가동률 × 수율 ≤ 1
        s = (n - 273) // 25 + 1
        수율 = _지금값(가정, "%d" % (277 + 25 * (s - 1)), 시나리오)
        if _숫자(수율) and 수율 > 0 and hi * 수율 > 1 + 1e-12:
            hi = max(지금, 1.0 / 수율)
            비고.append("가동률 × 수율 ≤ 1")
    if 척도 in ("비율", "비중", "일수", "배수", "계수") and lo < 0 and 지금 >= 0 and n != 190:      # 190(기타 순운전자본 ÷ 매출)은 음수가 뜻이 있다
        lo = 0.0
    if lo > hi:
        lo = hi
    if 비고 and hi <= 지금 + 1e-15 and lo < 지금:
        비고.append("상한 — 감산만")
    return lo, hi, 비고


def 이름손잡이후보(가정):
    """S9-02 — 구조가 허용하는 이름 손잡이(엔진 `민감도.이름손잡이`). 수렴 구분 → 정상수준 · 고점구간 · 도달연도, RONIC 은 늘.
    가동률(감산)은 매출 구분마다 가동률 줄(273 꼴)로 따로 서고(수율과 묶음), 유지율은 850 줄로 선다 — 같은 대상을 두 번 세지 않는다."""
    낸 = []
    if 민._수렴구분(가정):
        for k in ("정상수준", "고점구간", "도달연도"):
            h = 민.이름손잡이(k, 가정)
            if h and h.get("대상"):
                낸.append((k, h))
    elif 민._손잡이선나("매출성장", 가정):          # S9R2 — 매출 이야기 한 손잡이(전사 매출 실적이 범위를 댄다). 수렴 판가 회사는 위 셋이 맡는다
        낸.append(("매출성장", 민.이름손잡이("매출성장", 가정)))
    낸.append(("RONIC", 민.이름손잡이("RONIC", 가정)))
    return 낸


def _분해후보(가정):
    """S9-02 「분해 파라미터도 흔든다」 — 기준 배분(530+s · 한 값). 연동 배율(540+s)은 열별 가정 줄이라 기본 후보에 이미 든다."""
    return ["%d" % (530 + s) for s in range(1, 6) if "%d" % (530 + s) in (가정.get("시점가정") or {})]


def _묶음대상(가정):
    """S9-02 — 같은 이야기의 줄 묶음: 같은 매출 구분의 가동률(273 꼴) · 수율(277 꼴) → {가동률 번호: 수율 번호}."""
    낸 = {}
    A = 가정.get("가정") or {}
    for s in range(1, 6):
        a, b = "%d" % (273 + 25 * (s - 1)), "%d" % (277 + 25 * (s - 1))
        if a in A and b in A:
            낸[a] = b
    return 낸


# ══════════════════════════════════════════════════════════════ 매출 동인 · 이름 손잡이의 근거 범위 (S9R2 — S9-02 · S9R1-N1 · 2026-10-18)
#
# 근거 범위가 관측이 쌓인 원가 · 운전자본 줄에만 서면, 값을 가장 크게 가르는 미래 동인(매출 증가율 · 판매단가 · 정상 수준 · 고점 구간)이 거꾸로
# 순위 밖으로 밀린다(역선택). 그래서 매출 줄과 이름 손잡이에도 같은 잣대의 출처를 둔다 — 회사 · 업종 이름이 아니라 구조(매출 경로 ·
# 판매량 산정 · 단가 경로)로 가른다.
#   증가율 줄(판매량 증가율 30 꼴 · 기타 70 · 판매단가 변동률 34 꼴 · 6s3)
#       근거 = 실적 연 증가율의 이동 평균(창 = 예측 연수와 「관측 증가율 수 − 2」 가운데 작은 것 · 기하평균)의 최저 · 최고. 「지금」 = 그 줄
#       예측 열의 기하평균. **예측 열만** 같은 폭으로 민다 — 영구기간 열의 성장은 g 가 정한다(축 아님). 한 해 극단값을 예측기간 평균에 대지
#       않는다 — 평균은 평균과 견준다. 재료 차례: 엔진 4번 실적(구분 금액 · 판매량 1s1 · 판매단가 지수 1s5 — 회계연도) → A3 공시
#       (`_raw/매출구분판정.json` 의 구분[].Q지표 · P지표 → `_raw/동인원천.json` 판매량공시 · 사업지표 · 판가공시). 구분 매출로 물량 줄을 잴 때
#       그 구분의 판매단가 변동률이 0 이 아니면 (1 + 매출 증가율) ÷ (1 + 단가) − 1 로 옮긴다
#   수준 물량 줄(판매량 6s0 — 기말 6s1 을 함께 민다)  같은 근거 · 「지금」 = 예측 첫 열 → 끝 열 연평균 증가율 · 방식 누적(× (1 + x)^누적 연수)
#   매출성장(이름 — 수렴 판가 구분이 없는 회사)  전사 매출 실적(관측 시계열 · 엔진 4번 54)의 이동 평균 · 「지금」 = 예측기간 매출 CAGR.
#       수렴 판가 회사는 전사 매출의 굴곡이 판가 사이클이라 물량 · 능력 손잡이의 자가 아니다 — 정상수준 · 고점구간 · 도달연도가 그 이야기를 맡는다
#   정상수준(이름)  `Narrative.정상수준.방법[]` 의 아래 · 위(그 블록의 `가정` 이 손잡이 대상과 겹칠 때) — 가장 낮은 아래 ~ 가장 높은 위. 배율로 민다
#   도달연도(이름)  두 잣대(2026-10-26) — 기간: 과거 하강의 연수 · 유지 종료 연도 + 그 연수(1년 밑으로는 안 민다). 깊이: 고점 구간 수준(유지 종료 연도의
#       판매단가 지수) → 정상 수준(도달 연도의 지수)의 로그 거리 ÷ 과거 하강의 연평균 로그 하락 속도 = 걸리는 햇수. 범위는 두 잣대의 가장 이른 끝 ~
#       가장 늦은 끝이다(정상수준과 같은 원칙). 재료는 `Narrative.하강[]`(판가를 직접 잰 과거 하강) → 없으면 관측 매출의 고점 → 저점 연수 · 하강폭
#       (`정상화.사이클연수` — 판가 하강의 대리). 기간만 재면 고점 구간이 높을수록 과거보다 가파른 하락을 「근거 안」으로 읽는다(`_도달연도근거`)
#   고점구간(이름)      관측 매출의 저점 → 고점 연수 · 마지막 저점 + 그 연수(마지막 저점 뒤 아직 고점이 없을 때 — 이번 상승이 끝나는 해). 평가 연도 앞으로는 안 민다
#       연수 관측이 한 번뿐이면 그 한 번과 지금 값 사이를 범위로 둔다(「관측 한 번」 이라고 적는다)
#   가동률(273 꼴)  A3 가동률공시(품목이 하나이거나 공시 이름이 그 구분 이름과 같을 때 — 회계연도 셋 이상)의 최저 · 최고
# 어디서도 범위가 안 서면 「범위 없음」이고, 참고 폭으로 ±5% 넘는 것(상위 3)은 범위를 묻는 문항(`범위문항`)으로 오른다 — 결정 3 이
# 「근거 범위가 없어 묻지 않음」으로 끝나지 않게.

_매출엔진 = importlib.import_module("엔진.매출")
증가율매출줄 = dict([("%d" % (30 + 8 * (s - 1)), s) for s in range(1, 6)] + [("70", 6)])          # 판매량(매출) 증가율
단가변동줄 = dict([("%d" % (34 + 8 * (s - 1)), s) for s in range(1, 6)] + [("%d" % (600 + 10 * s + 3), s) for s in range(1, 6)])
수준물량줄 = {"%d" % (600 + 10 * s): s for s in range(1, 6)}                                      # 판매량(기간 평균) — 기말 6s1 을 함께
가동률줄 = {"%d" % (273 + 25 * (s - 1)): s for s in range(1, 6)}
매출근거이름 = ("매출성장", "정상수준", "도달연도", "고점구간")


def _해키(c):
    c = "%s" % c
    return int(c[2:6]) if c.startswith("FY") and c.endswith("A") and c[2:6].isdigit() else None


def _FY수준(열들):
    """{기간 ID: 값} → {회계연도: 값} — FY…A 의 양수만."""
    낸 = {}
    for c, v in (열들 or {}).items():
        y = _해키(c)
        if y and _숫자(v) and v > 0:
            낸[y] = float(v)
    return 낸


def _연이은(수준):
    """가장 긴 연이은 회계연도 조각."""
    best, cur = [], []
    for y in sorted(수준):
        cur = cur + [y] if (cur and y == cur[-1] + 1) else [y]
        if len(cur) > len(best):
            best = list(cur)
    return {y: 수준[y] for y in best}


사업결합문턱 = 0.05       # 사업결합 취득 현금이 전년 매출의 이만큼 넘는 해의 연 증가율은 구조 변화다(S10-03 — 인수 해를 성장으로 읽지 않는다)
모름배수 = 2.0            # 사업결합 취득을 모르는 해(A3 가 재지 못함)는 매출이 전년의 이 배수를 넘거나 그 역수 밑이면 구조 변화로 본다(S10R1-N2)
시작창 = 3              # 출발 증가율 = 관측 연 증가율의 3년 이동 평균(한 해 극단값을 쓰지 않는다 — S9R2-N5)


def _감쇠평균(s, g, T):
    """출발 증가율 s 가 예측 연수 T 동안 영구성장률 g 로 곧게 줄어드는 길(1년 차 s → T년 차 g)의 연평균(기하).
    다모다란 — 규모가 커지면 성장은 줄어든다. 과거 평균을 예측기간 평균으로 그대로 옮기지 않는다(S10-03)."""
    n = max(1, int(round(T or 1)))
    if g is None or n == 1:
        return s
    길 = [s + (g - s) * i / (n - 1) for i in range(n)]
    곱 = 1.0
    for x in 길:
        곱 *= 1 + x
    return (곱 ** (1.0 / n) - 1) if 곱 > 0 else sum(길) / n


_거친범위기본 = {"동종최소곳수": 3, "기저모름": "물음", "자배율": None, "자배율척도": [],
              "한점범위": "남김", "증가율표본최소": None, "비현금편입문턱": None, "편입크기문턱": None, "순액지표낱말": [],
              "동종거름": [], "출발저점폭": None, "재고줄낱말": [], "축자낱말": {}, "통화지역": {}, "한점근접폭": None,
              "사용권상각빠짐낱말": [], "원천어긋남문턱": None}                                           # 11차 판단값(파일에 없으면 종전 동작)


def 거친범위설정():
    """9차 결함 11. 정합설정.json 「거친범위」 에서 {동종최소곳수, 기저모름, 자배율, 자배율척도} 값만(판단값). 파일 · 키가 없으면 같은 기본값(자배율 없음 = 걸지 않음)."""
    낸 = dict(_거친범위기본)
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "정합설정.json"), encoding="utf-8")).get("거친범위") or {}
    except (OSError, ValueError):
        d = {}
    for k in 낸:
        v = d.get(k)
        if isinstance(v, dict) and "값" in v:
            낸[k] = v["값"]
    return 낸


def 증가율근거(수준, 연수, g=None, 빼는해=(), 앵커=(), 표지=None):
    """S10-03 · S9R2-N5 — {회계연도: 수준} → ((lo, hi), 글) 또는 (None, 까닭).
    ① 연이은 회계연도의 연 증가율 가운데 구조 변화 해(`빼는해` — 구조 블록 앞 · 사업결합 해)를 뺀다
    ② 셋 이상이면 3년 이동 평균(기하)들 = 출발 증가율 후보
    ③ 출발 증가율마다 예측 연수 동안 영구성장률 g 로 곧게 줄어드는 길의 연평균(감쇠) — 그 최저 · 최고
    ④ 바깥 자(운영 동종 매출 CAGR · 시장 성장 — `앵커`)가 있으면 범위를 그 값까지 넓힌다(아래 끝 = 시장 · 동종과 견준 값).
    과거 고성장의 이동 평균을 그대로 「근거 아래 끝」으로 내밀지 않는다. 이동 평균이 하나뿐이고 바깥 자도 없으면 범위가 아니라 한 점이다(범위 문항).
    9차 결함 11. 운영 동종 매출 CAGR(앵커 넷째 칸 = 곳수)은 과거 연평균이다. 자기 실적과 같게 예측 연수 동안 g 로 감쇠한 연평균으로 댄다.
    곳수가 판단값 `거친범위.동종최소곳수` 미만이고 그 값이 범위 끝을 정하면 `표지["약"]` 에 까닭을 적는다(부르는 쪽이 순위를 내린다)."""
    수 = {y: v for y, v in (수준 or {}).items() if _숫자(v) and v > 0}
    해 = sorted(수)
    쌍 = [(b, 수[b] / 수[a] - 1) for a, b in zip(해, 해[1:]) if b == a + 1]
    뺀 = [y for y, _x in 쌍 if y in (빼는해 or ())]
    gl = [x for y, x in 쌍 if y not in (빼는해 or ())]
    앵 = [(x[0], x[1], x[2], (x[3] if len(x) > 3 else None)) for x in (앵커 or ()) if len(x) >= 3 and _숫자(x[1])]
    머리 = "%s~%s 연 증가율 %d개%s" % (해[0] if 해 else "-", 해[-1] if 해 else "-", len(gl),
                                 (" · 구조 변화 해 %s 뺌" % " · ".join("%d" % y for y in 뺀)) if 뺀 else "")
    출발 = []
    if len(gl) >= 시작창:
        for i in range(len(gl) - 시작창 + 1):
            곱 = 1.0
            for x in gl[i:i + 시작창]:
                곱 *= 1 + x
            출발.append((곱 ** (1.0 / 시작창) - 1) if 곱 > 0 else -1.0)
    if not 출발 and len(앵) < 2:
        return None, "%s(3년 이동 평균을 낼 수 없다. 셋 미만%s)" % (머리, " · 바깥 자 %d개" % len(앵) if 앵 else "")
    끝들 = [_감쇠평균(x, g, 연수) for x in 출발]
    글 = [머리]
    if 출발:
        글.append("3년 이동 평균 %d개 [%s, %s], %s" % (
            len(출발), _퍼(min(출발)), _퍼(max(출발)),
            ("예측 %.1f년 동안 g %s 로 감쇠한 연평균 [%s, %s]" % (연수 or 0, _퍼(g), _퍼(min(끝들)), _퍼(max(끝들)))) if g is not None
            else "감쇠 없음(영구성장률 212 없음)"))
    약끝 = []                                                     # 9차 결함 11. 표본이 문턱보다 적은 동종 값
    문턱곳 = int(거친범위설정()["동종최소곳수"])
    for n, v, 출, 곳 in 앵:
        if 곳 is not None and g is not None:                     # 동종 과거 연평균을 예측 연수 동안 g 로 감쇠한 연평균(자기 실적과 같은 자)
            v2 = _감쇠평균(v, g, 연수)
            글.append("%s %s, 예측 %.1f년 동안 g %s 로 감쇠한 연평균 %s(%s)" % (n, _퍼(v), 연수 or 0, _퍼(g), _퍼(v2), 출))
        else:
            v2 = v
            글.append("%s %s(%s)" % (n, _퍼(v), 출))
        끝들.append(v2)
        if 곳 is not None and 곳 < 문턱곳:
            약끝.append((v2, "운영 동종 표본 %d곳(문턱 %d곳, 판단값 `거친범위.동종최소곳수`)" % (곳, 문턱곳)))
    if len(끝들) < 2 or max(끝들) - min(끝들) < 1e-9:
        return None, "%s. 범위가 아니라 한 점(이동 평균 하나 · 바깥 자 없음)" % " · ".join(글)
    # 판정 4회차 J1. 바깥 자(운영 동종)가 업종 저점 해에서 출발했으면(`_성장앵커` 다섯째 칸) 자기 실적 이동 평균이 그 반등 해를 품는지도 적는다
    저점들 = sorted({int(x[4]["저점해"]) for x in (앵커 or ()) if len(x) > 4 and isinstance(x[4], dict) and _숫자(x[4].get("저점해"))})
    창해 = [y for y, _x in 쌍 if y not in (빼는해 or ())]
    for 저 in 저점들:
        if 출발 and any(저 + 1 in 창해[i:i + 시작창] for i in range(len(출발))):
            글.append("자기 실적 이동 평균도 업종 저점 %d 다음 해(%d)의 반등을 품는다" % (저, 저 + 1))
    lo, hi = min(끝들), max(끝들)
    자기 = 끝들[:len(출발)]
    약 = [글2 for v2, 글2 in 약끝 if (abs(v2 - lo) < 1e-12 or abs(v2 - hi) < 1e-12)
         and not any(abs(v2 - x) < 1e-12 for x in 자기)]
    if 약:
        글.append("범위 출처 약: %s 이 범위 끝을 정한다" % " · ".join(약))
        if 표지 is not None:
            표지["약"] = "범위 출처 약. %s 이 범위 끝을 정한다" % " · ".join(약)
    # 11차 제일기획 13번. 구조 변화 해를 빼고 이동 평균이 하나만 남으면 자기 실적 쪽 끝은 한 구간의 값이다(바깥 자와 둘이서 범위를 세운다).
    # 경보 글을 달고 출처를 약으로 표지한다(순위를 내린다 · 값 · 범위는 그대로). 개수 문턱은 판단값 `거친범위.증가율표본최소`
    최소 = 거친범위설정().get("증가율표본최소")
    if _숫자(최소) and len(출발) < 최소:
        표본글 = ("경보. 자기 실적의 3년 이동 평균이 %d개다(판단값 `거친범위.증가율표본최소` %d개 미만%s). 범위는 한 구간의 값과 바깥 자로 섰다"
                % (len(출발), int(최소), (". 구조 변화 해 %s 뺌" % " · ".join("%d" % y for y in 뺀)) if 뺀 else ""))
        글.append(표본글)
        if 표지 is not None:
            표지["약"] = ("%s. %s" % (표지["약"], 표본글)) if 표지.get("약") else 표본글
            표지["표본약"] = len(출발)                                # 판정 4회차 J1. 한 표가 「범위 밖」 경보를 근거가 약하다는 물음으로 낮춘다
    return (lo, hi), " · ".join(글)


def _중앙(xs):
    v = sorted(xs)
    n = len(v)
    return (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0) if n else None


def 판가연율근거(수준, 연수, g=None, 빼는해=(), 지속=False):
    """3차 결함 1 — 판매단가 지수 {회계연도: 수준} → ((lo, hi), 글) 또는 (None, 까닭). 판가 연 변동률의 근거 범위.
    ① 연이은 회계연도의 연 변동률에서 구조 변화 해(`빼는해`)를 뺀다
    ② 중앙값에서 `판가범위.극단폭`(정합설정 · 판단값)보다 먼 해를 뺀다(원가 급등 전가 같은 인상기 · 급락기. 뺀 해를 글에 적는다)
    ③ 남은 해가 `판가범위.최소해` 미만이면 범위를 세우지 않는다(범위 문항)
    ④ 범위 = 남은 연 변동률의 최저 ~ 최고. 그 변동이 예측기간 내내 이어지는 꼴(지속 — 34 꼴 줄 · 6s3 연율지속)이면 끝마다 g 로 곧게 줄어드는
       길의 연평균(`_감쇠평균`)으로 바꾼다. 한 번 옮겨 가는 꼴(6s3 수준이동)은 한 해 변동 그대로 둔다.
    3년 이동 평균을 쓰지 않는다. 인상기 두 해가 이동 평균 셋에 들어 범위 끝을 끌었다(3차 회차 [0.5%, 16.4%])."""
    설 = 민.판가범위설정()
    수 = {y: v for y, v in (수준 or {}).items() if _숫자(v) and v > 0}
    해 = sorted(수)
    쌍 = [(b, 수[b] / 수[a] - 1) for a, b in zip(해, 해[1:]) if b == a + 1]
    구조뺀 = [y for y, _x in 쌍 if y in (빼는해 or ())]
    남 = [(y, x) for y, x in 쌍 if y not in (빼는해 or ())]
    머리 = "%s~%s 판가 연 변동률 %d개%s" % (해[0] if 해 else "-", 해[-1] if 해 else "-", len(남),
                                    ("(구조 변화 해 %s 뺌)" % ", ".join("%d" % y for y in 구조뺀)) if 구조뺀 else "")
    if not 남:
        return None, "%s(연이은 해가 없다)" % 머리
    중 = _중앙([x for _y, x in 남])
    폭 = float(설["극단폭"])
    극 = [(y, x) for y, x in 남 if abs(x - 중) > 폭 + 1e-12]
    쓴 = [(y, x) for y, x in 남 if abs(x - 중) <= 폭 + 1e-12]
    글 = [머리, "중앙값 %s" % _퍼(중)]
    if 극:
        글.append("중앙값에서 %s 넘게 먼 해 %s 뺌(정합설정 판가범위.극단폭)" % (_퍼(폭), ", ".join("%d %s" % (y, _퍼(x)) for y, x in 극)))
    if len(쓴) < int(설["최소해"]):
        return None, "%s. 남은 해 %d개(최소 %d개)라 범위를 세우지 않음" % (", ".join(글), len(쓴), int(설["최소해"]))
    lo, hi = min(x for _y, x in 쓴), max(x for _y, x in 쓴)
    글.append("남은 %d해 최저 %s, 최고 %s" % (len(쓴), _퍼(lo), _퍼(hi)))
    if 지속 and g is not None:
        lo, hi = _감쇠평균(lo, g, 연수), _감쇠평균(hi, g, 연수)
        글.append("예측 %.1f년 내내 잇는 꼴이라 g %s 로 감쇠한 연평균 [%s, %s]" % (연수 or 0, _퍼(g), _퍼(lo), _퍼(hi)))
    else:
        글.append("한 해 변동(한 번 옮겨 가는 꼴)")
    if hi - lo < 1e-9:
        return None, "%s. 범위가 아니라 한 점" % ", ".join(글)
    return (lo, hi), ", ".join(글)


def 환산꼴(배선, 번호들):
    """3차 결함 1 — 연 변동률 범위를 기준기간 대비 누적 줄(6s3)에 대는 꼴 → (꼴, 출처 글). 꼴은 수준이동 · 연율지속.
    번호들을 가정번호로 품은 축배선 줄(정의 = 환산)의 `환산꼴` 이 먼저, 없으면 정합설정 `판가범위.환산꼴기본`(보수 쪽 — 수준이동)."""
    번 = {"%s" % b for b in 번호들}
    for 이름, 줄 in sorted((배선 or {}).items()):
        if not isinstance(줄, dict) or ("%s" % (줄.get("정의") or "")).strip() != "환산":
            continue
        가 = {x.strip() for x in ("%s" % (줄.get("가정번호") or "")).replace("A-", "").split("+") if x.strip()}
        꼴 = ("%s" % (줄.get("환산꼴") or "")).strip()
        if 번 and 번 <= 가 and 꼴:
            if 꼴 not in 민.환산꼴들:
                raise ValueError("축배선 「%s」 의 환산꼴 「%s」 는 %s 가운데 하나여야 합니다" % (이름, 꼴, " · ".join(민.환산꼴들)))
            return 꼴, "축배선 「%s」 환산꼴" % 이름
    return 민.판가범위설정()["환산꼴기본"], "정합설정 판가범위.환산꼴기본"


def _환산방식(꼴):
    return "지수누적" if 꼴 == "연율지속" else "수준이동"


def _구조해(가정, A3, A2=None, 변화=None, 변화문턱=0.5, 대조=None, 곁=None):
    """S10-03 · S9R2-N5 · S10R1-N2 — 매출 증가율 근거에서 뺄 해(그 해의 연 증가율은 구조 변화다) → (해 집합, 글 목록):
    ① `관측.구조블록시작연도` 까지의 해
    ② 사업결합 취득(A3 `재무시계열` 의 `사업결합취득` — 종속기업 · 사업 취득 현금)이 전년 매출의 5% 이상인 해
    ③ A2 `앵커.구조단절후보`(매출이 전년의 3배 초과 · 1/3 미만 — 분할 · 합병 · 부분 연도 · 연결 범위 변화)의 해와 그 앞 해 —
       앞 해가 부분 연도(설립 · 분할 직후)면 그 해로 들어온 증가율도 같은 단절이다
    ④ 사업결합 취득을 **모르는** 해(A3 가 그 해를 재지 못함 — None)는 「모름」으로 두고, 매출이 전년의 2배를 넘거나 절반 밑이면 구조 변화로 본다
       (관측이 긴 회사일수록 A3 가 사업결합을 잰 몇 해 밖의 오래된 인수 해가 범위를 끌었다 — 실측 9해 앵커 [−5.1%, 51.7%]).
       사업결합이 0 으로 잰 해(유기 성장)는 배수가 커도 빼지 않는다 — 출시 · 수주 몰림의 성장이다
    ⑤ **구조 변화 해의 다음 해도 뺀다**(S10R2-N6-a — 2026-10-18). 기중 인수 · 분할이면 그 해는 부분 연도만 연결되고 다음 해가 첫 온전한 해라
       다음 해의 연 증가율에도 연결 기간 차가 남는다(실측 9해 앵커: 4분기 인수의 다음 해 +32.4% 가 범위 위 끝 1.0% 를 끌었다 → 약 0.2%).
       ①(구조 블록 시작)은 그 해까지만 — 블록 시작 다음 해는 온전한 첫 해다
    ⑥ 변화점(`변화`, `대조`. 2026-12-01 고침): 변화점만으로는 빼지 않는다. 고정 배수 자가 같은 해를 짚은 「구조 변화 후보」 만 앞 구간을 빼고,
       변화점만 짚은 후보는 `곁`(목록을 주면)에 담아 돌려준다. 아래 ⑥ 주석과 `_변화점곁`"""
    빼, 글 = set(), []
    다음해 = set()                                               # ⑤ 구조 변화 해(② ③ ④)의 다음 해 — 끝에 한꺼번에 더한다
    시작 = (가정.get("관측") or {}).get("구조블록시작연도")
    if _숫자(시작):
        빼 |= set(range(1900, int(시작) + 1))
        글.append("관측.구조블록시작연도 %d 까지" % int(시작))
    재 = (A3 or {}).get("재무시계열") or {}
    매 = {}
    for c, d in 재.items():
        y = _해키(c)
        if y and isinstance(d, dict) and _숫자(d.get("매출")):
            매[y] = d["매출"]
    앵 = ((A2 or {}).get("앵커") or {}) if isinstance(A2, dict) else {}
    앵매 = {int(r["사업연도"]): float(r["매출"]) for r in (앵.get("시계열") or [])
           if isinstance(r, dict) and r.get("사업연도") and _숫자(r.get("매출")) and r["매출"] > 0}
    결해 = {}
    전매 = dict(앵매)                                             # 전년 매출 — A3 재무시계열이 짧으면 A2 앵커(사업보고서 연간)로(손개입 개선 1)
    전매.update(매)
    for c, d in 재.items():
        y = _해키(c)
        결 = d.get("사업결합취득") if isinstance(d, dict) else None
        if y:
            결해[y] = 결
        if y and _숫자(결) and 전매.get(y - 1) and 결 >= 사업결합문턱 * 전매[y - 1]:
            빼.add(y)
            다음해.add(y + 1)
            글.append("%d 사업결합 취득 %s(전년 매출의 %.0f%%)" % (y, "{:,.0f}".format(결), 결 / 전매[y - 1] * 100))
    # ②-2 11차 오뚜기 Q16. 합병 · 주식 교환처럼 현금 없이 편입한 해. 유형자산 변동표의 사업결합 편입액이 전년 매출의 판단값
    #   `거친범위.비현금편입문턱` 이상이면 구조 변화 해다(동인진단 `편입해` 와 같은 잣대 · 문턱이 파일에 없으면 걸지 않는다)
    if _숫자(거친범위설정().get("비현금편입문턱")) and isinstance(A3, dict):
        try:
            편 = importlib.import_module("동인진단").편입해(A3)
        except Exception:                                         # noqa: BLE001
            편 = {}
        for c, 편글 in sorted(편.items()):
            y = _해키(c)
            if y and y not in 빼:
                빼.add(y)
                다음해.add(y + 1)
                글.append("%d 편입(%s)" % (y, 편글))
    for x in 앵.get("구조단절후보") or []:
        if not isinstance(x, dict):
            continue
        쌍 = ("%s" % x.get("해") or "").replace(" ", "").split("→")
        if len(쌍) == 2 and 쌍[0].isdigit() and 쌍[1].isdigit():
            a, b = int(쌍[0]), int(쌍[1])
            if x.get("앞해뺌") is False:                        # 7차 회차 8번: 연결 범위 변동 신호로 잡은 후보는 편입 해와 그다음 해만 뺀다(앞 해는 온전한 해)
                # 판정 5회차 J5-1. 편입 크기(기여매출 ÷ 전년 매출, 없으면 매출배수 - 1)가 판단값 `거친범위.편입크기문턱` 아래면 해를 빼지 않는다.
                # 크기를 못 재면 종전대로 빼고 「크기 미확인」 을 적는다. 문턱이 파일에 없으면 종전 동작(크기만 적는다)
                # 12차 코웨이 Q3. 기여매출이 없고 매출배수 - 1 만 있으면 크기가 아니라 상한이다(`크기모름`). 상한이 문턱 아래면 크기도 문턱 아래라 빼지 않는다.
                # 상한이 문턱 이상이면 크기를 모르는 해라 종전대로 빼되 「크기 모름, 상한 X%」 로 적는다(뺄지는 사람 몫. 넘긴 몫이 물음으로 싣는다)
                크 = _편입크기재기(가정, A3, A2, b)
                문 = 거친범위설정().get("편입크기문턱")
                잰 = 크["크기"] if 크["크기"] is not None else 크.get("상한")
                if _숫자(문) and 잰 is not None and 잰 < 문 and b not in 빼:
                    글.append("%s %d(편입 크기 %s, %s. 판단값 `거친범위.편입크기문턱` %s 미만. %s)" % (
                        작은편입머리, b, ("상한 " if 크["크기"] is None else "") + _퍼2(잰), 크["크기자"], _퍼2(문), 크["글"]))
                    continue
                빼.add(b)
                다음해.add(b + 1)
                글.append("A2 구조 단절 후보 %s(매출 %s배. %s · 편입 크기 %s · 그 해를 뺌%s)" % (
                    x.get("해"), x.get("매출배수"), x.get("의심") or "연결 범위 변동",
                    ("%s %s" % (크["크기자"], _퍼2(크["크기"]))) if 크["크기"] is not None
                    else ("모름, 상한 %s(매출배수 - 1. 유기 성장을 품어 크기가 아니다)" % _퍼2(크["상한"])) if 크.get("상한") is not None
                    else "미확인", ". 뺄지는 사람이 정한다" if 크.get("크기모름") else ""))
                continue
            빼 |= {a, b}
            다음해.add(b + 1)
            글.append("A2 구조 단절 후보 %d→%d(매출 %s배 — %s · 그 해와 앞 해를 뺌)" % (a, b, x.get("매출배수"), x.get("의심") or "분할 · 합병 · 부분 연도"))
    수 = dict(매)
    수.update(앵매)                                              # 앵커(사업보고서 연간 손익)가 더 길다 — 겹치면 앵커
    for y in sorted(수):
        if y in 빼 or (y - 1) not in 수 or not 수[y - 1]:
            continue
        결 = 결해.get(y)
        if _숫자(결):
            continue                                              # 사업결합을 잰 해 — ② 가 이미 봤다(0 이면 유기 성장)
        배 = 수[y] / 수[y - 1]
        if 배 > 모름배수 or 배 < 1.0 / 모름배수:
            빼.add(y)
            다음해.add(y + 1)
            글.append("%d 사업결합 모름 · 매출 %.2f배(%s) — 구조 변화로 봄" % (y, 배, "A2 앵커" if y in 앵매 else "A3 재무시계열"))
    더 = sorted(y for y in 다음해 if y not in 빼 and y in 수)           # ⑤ — 관측에 있는 다음 해만(글에 남긴다)
    if 더:
        빼 |= set(더)
        글.append("다음 해 %s 도 뺌(기중 인수 · 분할의 첫 온전한 해 — 연결 기간 차 · S10R2-N6-a)" % " · ".join("%d" % y for y in 더))
    # ⑥ 변화점(2026-10-21 · 2026-12-01 고침. `_raw/변화점.json` 이 있을 때만). **변화점만으로는 해를 빼지 않는다**(키트 CLAUDE.md 「통계 기법 규칙」:
    #    기법은 후보만 내고 고르는 것은 사람이다. 합성 감사 2026-11-30: 변화가 없는 짧은 자료와 완만한 추세에도 거짓 변화점이 서고, 확률(재검출 비율)은
    #    이를 거르지 못한다). 「구조 변화 후보」 이고 확률이 문턱 이상인 변화점 가운데
    #    · 고정 배수 자(한해배수 · 누적배수. 변화점.json `휴리스틱대조` 의 그 해 줄)가 같은 해를 짚은 것만 종전처럼 **앞 구간**(연도 - 1 까지)을 뺀다
    #    · 변화점만 짚은 것은 빼지 않고 `곁` 목록에 싣는다(`재료읽기` 가 「받아들이면」 범위를 나란히 낸다). 자르는 자리는 `관측.구조블록시작연도` 다
    #    「국면 전환」 으로 분류된 변화점은 후보가 아니다(사이클 회사의 정점 · 저점은 근거 범위다)
    고정자 = {int(d["연도"]) for d in (대조 or []) if isinstance(d, dict) and _숫자(d.get("연도")) and (d.get("한해배수") or d.get("누적배수"))}
    for x in (변화 or []):
        if not isinstance(x, dict) or x.get("분류") != "구조 변화 후보" or not _숫자(x.get("연도")):
            continue
        if not _숫자(x.get("확률")) or x["확률"] < 변화문턱:
            continue
        앞 = set(range(1900, int(x["연도"])))
        if not (앞 & set(수)) - 빼:
            continue
        변수글 = x.get("변수")
        변수글 = (" · ".join("%s" % v for v in 변수글) if isinstance(변수글, (list, tuple)) else ("%s" % 변수글 if 변수글 else "")) or "변수 미기재"
        if int(x["연도"]) not in 고정자:
            if 곁 is not None:
                곁.append({"연도": int(x["연도"]), "확률": float(x["확률"]), "변수": 변수글})
            continue
        빼 |= 앞
        글.append("변화점 %d(확률 %.2f · %s) 앞 구간을 뺌(고정 배수 자도 같은 해를 짚었다. `_raw/변화점.json`)" % (int(x["연도"]), x["확률"], 변수글))
    return 빼, 글


def _퍼2(x):
    return "-" if x is None else "%.2f%%" % (x * 100)


작은편입머리 = "작은 편입, 뺌 안 함"                   # 판정 5회차 J5-1. 범위 출처 글의 머리(매출근거 `잼` 이 이 머리로 골라 붙인다)


def _편입크기재기(가정, A3, A2, y, 사업결합=None):
    """판정 5회차 D5-1 · J5-1. y 해 편입의 크기. 낸다: {해, 크기, 크기자, 기여매출, 기여매출비, 매출배수, 사업결합순현금, 글}.
    크기는 ① A2 `앵커.구조단절후보` 의 그 해 사업결합 신호 `기여매출`(피취득 회사의 취득일 뒤 매출) ÷ 전년 매출(A2 앵커, 같은 통화 단위)
    ② 없으면 크기는 모른다(`크기모름`). 매출배수 - 1(그 해 전사 매출 ÷ 전년 매출 - 1)은 유기 성장을 품은 상한이라 `상한` 에만 싣는다(12차 코웨이 Q3).
       매출이 줄었으면 상한이 아니라 쓰지 않는다
    ③ 둘 다 없으면 None(크기 미확인). A3 `사업결합취득`(순현금 유출) · `사업결합유입` 은 지급 현금에서 피취득 회사 현금을 뺀 순액이라
    취득대가도 크기도 아니다. 글 끝에 참고로만 적는다.
    `사업결합` 은 원천 조립(sec_원천) `사업결합` 칸(미국. {"해": {"YYYY": {태그: 값}}}). 미국 회사가 피취득 회사 매출을 못 찾으면 그 해에 찾은 태그 값을 글에 적는다."""
    재 = (A3 or {}).get("재무시계열") or {}
    매 = {}                                                       # A3 재무시계열 매출
    for c, d in 재.items():
        k = _해키(c)
        if k and isinstance(d, dict) and _숫자(d.get("매출")) and d["매출"] > 0 and "%s" % c == "FY%dA" % k:
            매[k] = float(d["매출"])
    앵 = ((A2 or {}).get("앵커") or {}) if isinstance(A2, dict) else {}
    매2 = {}                                                      # A2 앵커 매출(원천 통화 단위. 기여매출과 같은 단위)
    for r in (앵.get("시계열") or []):
        if isinstance(r, dict) and r.get("사업연도") and _숫자(r.get("매출")) and r["매출"] > 0:
            매2[int(r["사업연도"])] = float(r["매출"])
    기여, 있음 = 0.0, False
    연, 연있음, 개월들 = 0.0, False, []                           # 12차(src-20 알림). 원천 신호의 `기여매출_연환산` · `기여매출_개월`(없으면 건너뜀)
    for x in (앵.get("구조단절후보") or []):
        if not isinstance(x, dict):
            continue
        쌍 = ("%s" % (x.get("해") or "")).replace(" ", "").split("\u2192")
        if len(쌍) == 2 and 쌍[1].isdigit() and int(쌍[1]) == y:
            for 신 in (x.get("신호") or []):
                if isinstance(신, dict) and _숫자(신.get("기여매출")) and 신["기여매출"] > 0:
                    기여 += float(신["기여매출"])
                    있음 = True
                    if _숫자(신.get("기여매출_개월")):
                        개월들.append(신["기여매출_개월"])
                if isinstance(신, dict) and _숫자(신.get("기여매출_연환산")) and 신["기여매출_연환산"] > 0:
                    연 += float(신["기여매출_연환산"])
                    연있음 = True
    기여비 = (기여 / 매2[y - 1]) if 있음 and 매2.get(y - 1) else None
    연비 = (연 / 매2[y - 1]) if 연있음 and 매2.get(y - 1) else None
    배 = (매[y] / 매[y - 1]) if 매.get(y) and 매.get(y - 1) else ((매2[y] / 매2[y - 1]) if 매2.get(y) and 매2.get(y - 1) else None)
    상한 = None                                                   # 12차 코웨이 Q3. 기여매출 없이 매출배수 - 1 만이면 크기가 아니라 상한이다(크기 모름)
    if 기여비 is not None:
        크기, 자 = 기여비, "기여매출 ÷ 전년 매출"
    elif 연비 is not None:                                        # 그 해 몫은 없고 연환산만 있으면 연환산으로 잰다(그 해 몫보다 클 수 있다)
        크기, 자 = 연비, "기여매출 연환산 ÷ 전년 매출(그 해 몫보다 클 수 있다)"
    elif 배 is not None and 배 >= 1.0:
        크기, 자, 상한 = None, "모름(매출배수 - 1 상한만. 유기 성장을 품는다)", 배 - 1.0
    else:
        크기, 자 = None, None
    출 = 입 = None                                                # 사업결합 현금 유출 · 유입(A3 단위)
    for c, d in 재.items():
        if _해키(c) == y and "%s" % c == "FY%dA" % y and isinstance(d, dict):
            출 = float(d["사업결합취득"]) if _숫자(d.get("사업결합취득")) and d["사업결합취득"] else None
            입 = float(d["사업결합유입"]) if _숫자(d.get("사업결합유입")) and d["사업결합유입"] else None
    현 = ((출 or 0.0) - (입 or 0.0)) if (출 or 입) else None      # 순현금 유출(+) · 순유입(-)
    메 = ((가정 or {}).get("메타") or {})
    통 = ("%s" % (메.get("표시통화") or "KRW")).upper()
    단 = "원" if 통 == "KRW" else 통
    조각 = []
    if 기여비 is not None:
        조각.append("피취득 회사 기여매출 %s백만%s(취득일 뒤 몫%s, A2 사업결합 주석)은 전년 매출의 %s" % (
            "{:,.0f}".format(기여 / 1e6), 단, (" %g개월" % sum(개월들)) if len(개월들) == 1 else "", _퍼2(기여비)))
        if 연비 is not None and abs(연비 - 기여비) > 1e-9:
            조각.append("연환산 %s(다음 해 증가율에 남은 몫이 든다)" % _퍼2(연비))
    elif 연비 is not None:
        조각.append("피취득 회사 기여매출 연환산은 전년 매출의 %s(그 해 몫은 원천에 없다)" % _퍼2(연비))
    elif 통 == "KRW":
        조각.append("피취득 회사 매출은 원천에 없다")
    else:
        # 미국시험 11회 새 5(HD): MD&A 에 인수 몫(6.3bn)이 있는데 「원천에 없다」 고 적었다. 찾지 못했다고 적고 그 해에 찾은 사업결합 태그 값을 붙인다
        환배 = float(메.get("환산배율") or 1.0) if _숫자(메.get("환산배율")) else 1.0
        찾 = ((사업결합 or {}).get("해") or {}).get("%d" % y) if isinstance(사업결합, dict) else None
        조각.append("피취득 회사 매출(사업결합 주석 기여매출 · MD&A 인수 몫)은 찾지 못함. %s" % (
            ("그 해 찾은 사업결합 태그: %s" % " · ".join("%s %s%s" % (t, "{:,.0f}".format(v / 환배), 메.get("금액단위") or 통)
                                               for t, v in sorted(찾.items()) if _숫자(v)))
            if isinstance(찾, dict) and 찾 else "그 해 사업결합 태그(sec_원천문턱.json 사업결합태그)도 찾지 못함"))
    if 배 is not None:
        조각.append("그 해 매출은 전년의 %.3f배" % 배)
    if 상한 is not None:
        조각.append("크기 모름, 상한 %s(매출배수 - 1. 유기 성장을 품어 편입 크기가 아니다). 이 해를 뺄지는 사람이 정한다" % _퍼2(상한))
    elif 크기 is None:
        조각.append("편입 크기 미확인")
    if 현 is not None:
        # 미국시험 10회 처리 2(HD 「17,644원」): 미국은 A3 단위 칸이 「원」 으로 남아도 값은 가정 금액 단위다. 원화가 아니면 가정 금액 단위(없으면 통화)로 적는다
        단3 = ((A3 or {}).get("단위") or "") if 통 == "KRW" else (메.get("금액단위") or 통)
        조각.append("사업결합 현금은 순%s %s%s%s(지급 현금 - 피취득 회사 현금. 취득대가가 아니다. 참고)" % (
            "유출" if 현 > 0 else "유입", "{:,.0f}".format(abs(현)), 단3,
            (", 유출 줄 %s · 유입 줄 %s" % ("{:,.0f}".format(출), "{:,.0f}".format(입))) if 출 and 입 else ""))
    낸 = {"해": y, "크기": 크기, "크기자": 자, "기여매출": 기여 if 있음 else None, "기여매출비": 기여비, "기여매출연환산비": 연비, "매출배수": 배,
          "사업결합순현금": 현, "글": "%d 편입: %s" % (y, ". ".join(조각))}
    if 크기 is None:                                              # 갈래 사이 산출 키(12차). gate 가 읽어 물음을 세운다
        낸["크기모름"] = True
        낸["상한"] = 상한
    return 낸


def _편입크기(가정, A3, A2, 빼는해, 이례=None, 사업결합=None):
    """판정 4회차 J1 · 판정 5회차 D5-1. 매출 증가율 근거에서 편입(사업결합 현금 · A2 연결 범위 편입 후보 · 비현금 편입)으로 뺀 해마다 편입의 크기를 낸다:
    [{해, 크기, 크기자, 기여매출, 기여매출비, 매출배수, 사업결합순현금, 근거, 글}]. 재는 법은 `_편입크기재기`(기여매출 먼저, 다음 매출배수, 현금은 참고).
    넘긴 몫이 「뺀 해를 되살릴지」 물음에 싣는 재료다. 사람이 읽는 꼴은 `글` 이다. 값 · 범위는 바꾸지 않는다."""
    재 = (A3 or {}).get("재무시계열") or {}
    앵 = ((A2 or {}).get("앵커") or {}) if isinstance(A2, dict) else {}
    근 = {}
    for c, d in 재.items():
        y = _해키(c)
        if y and isinstance(d, dict) and ((_숫자(d.get("사업결합취득")) and d["사업결합취득"] > 0)
                                          or (_숫자(d.get("사업결합유입")) and d["사업결합유입"] > 0)):
            근.setdefault(y, []).append("사업결합 현금흐름")
    for x in (앵.get("구조단절후보") or []):
        쌍 = ("%s" % (x.get("해") if isinstance(x, dict) else "") or "").replace(" ", "").split("\u2192")
        if len(쌍) == 2 and 쌍[1].isdigit() and (x.get("앞해뺌") is False or x.get("종류") == "편입"):
            근.setdefault(int(쌍[1]), []).append(("%s" % (x.get("의심") or "연결 범위 편입"))[:160])
    if isinstance(A3, dict) and _숫자(거친범위설정().get("비현금편입문턱")):
        try:
            for c, 편글 in (importlib.import_module("동인진단").편입해(A3) or {}).items():
                y = _해키(c)
                if y:
                    근.setdefault(y, []).append(("%s" % 편글)[:160])
        except Exception:                                         # noqa: BLE001
            pass
    낸 = []
    for y in sorted(근):
        if y not in (빼는해 or ()):
            continue
        크 = _편입크기재기(가정, A3, A2, y, 사업결합=사업결합)
        크["근거"] = 근[y]
        낸.append(크)
    낸 += _이례편입의심(가정, A3, A2, 빼는해, 근, 이례)
    return 낸


def _이례편입의심(가정, A3, A2, 빼는해, 근, 이례):
    """12차 한섬(대장 7절 2017 양수). 편입 신호(사업결합 현금 · 연결 범위 편입)가 없어 크기를 못 잰 해인데, 이례표시가 그 해 앵커 매출 증가율을
    일회성 후보로 짚었고(`신호` 대상 「앵커 매출성장률 YYYY」) 증가율이 판단값 `거친범위.편입크기문턱` 이상이며 그 해가 매출 증가율 범위에 든다.
    영업양수 · 합병처럼 현금흐름표 사업결합 줄에 안 잡히는 편입일 수 있다. 크기는 모른다(`크기모름`, 상한 = 그 해 증가율). 값 · 범위는 바꾸지 않는다.
    낸다: 편입크기 행 꼴 [{해, 크기 None, 크기모름, 상한, 범위에듦, 근거, 글}]. 이례표시 산출이 없거나 문턱이 없으면 []."""
    문 = 거친범위설정().get("편입크기문턱")
    if not _숫자(문) or not isinstance(이례, dict):
        return []
    낸 = []
    for s in 이례.get("신호") or []:
        if not isinstance(s, dict) or "%s" % s.get("종류") != "일회성 후보":
            continue
        mo = re.match(r"\s*앵커 매출성장률\s+(\d{4})\s*$", "%s" % (s.get("대상") or ""))
        v = s.get("값")
        if not mo or not _숫자(v) or v < 문:
            continue
        y = int(mo.group(1))
        if y in (빼는해 or ()) or y in (근 or {}) or any(x["해"] == y for x in 낸):
            continue
        크 = _편입크기재기(가정, A3, A2, y)
        상 = float(v)
        낸.append({"해": y, "크기": None, "크기자": "모름(편입 신호 없음. 이례 증가율이 상한)", "기여매출": None, "기여매출비": None,
                   "매출배수": 크.get("매출배수"), "사업결합순현금": 크.get("사업결합순현금"), "크기모름": True, "상한": 상, "범위에듦": True,
                   "근거": ["이례표시 %s" % ("%s" % s.get("대상"))[:60]],
                   "글": "%d 편입 의심: 앵커 매출 증가율 %s 가 이례(이례표시 일회성 후보)인데 사업결합 현금 · 연결 범위 편입 신호가 없다. "
                         "영업양수 · 합병이면 편입이다. 크기 모름, 상한 %s(그 해 증가율. 유기 성장을 품는다). 이 해는 매출 증가율 범위에 들었다. "
                         "뺄지는 사람이 정한다(`관측.구조블록시작연도` 또는 그 해 원문 확인)" % (y, _퍼2(상), _퍼2(상))})
    return 낸


def _변화점곁(가정, A3, A2, 변, 빼는해):
    """(2026-12-01) 변화점만 짚은 「구조 변화 후보」(고정 배수 자는 못 잡음)를 받아들이면 구조 해가 어떻게 되는지. 없으면 None.
    받아들인다는 것은 사람이 `관측.구조블록시작연도` 에 그 해를 적는 것이다. 그래서 그 해를 적은 가정으로 `_구조해` 를 다시 돌린 집합을 낸다
    (적었을 때 실제로 잘리는 창과 같다. ① 은 그 해까지를 뺀다). 후보가 여럿이면 가장 최근 해(변화점.py 의 `구조블록시작연도_제안` 과 같은 해)다.
    **근거 범위 · 순위 · 문항은 이 집합을 쓰지 않는다.** `매출근거` 가 종전 범위 곁에 나란히 적을 뿐이다."""
    곁 = []
    변화, 문턱 = 변.get("변화점"), float(((변.get("설정") or {}).get("확률문턱")) or 0.5)
    대조 = (변.get("휴리스틱대조") or {}).get("대조")
    _구조해(가정, A3, A2, 변화=변화, 변화문턱=문턱, 대조=대조, 곁=곁)
    if not 곁 or not isinstance(가정.get("관측") or {}, dict):
        return None
    후 = max(곁, key=lambda x: x["연도"])
    새 = copy.deepcopy(가정)
    새["관측"] = dict(새.get("관측") or {})
    적힌 = 새["관측"].get("구조블록시작연도")
    새["관측"]["구조블록시작연도"] = 후["연도"]
    빼2, _글 = _구조해(새, A3, A2, 변화=변화, 변화문턱=문턱, 대조=대조)
    짧 = 변.get("짧은자료") if isinstance(변.get("짧은자료"), dict) else {}
    return {"연도": 후["연도"], "확률": 후["확률"], "변수": 후["변수"], "구조해": 빼2 | set(빼는해 or ()),
            "적힌시작": int(적힌) if _숫자(적힌) else None, "짧은자료": 짧.get("글") if 짧.get("표지") else None,
            "다른후보": sorted(x["연도"] for x in 곁 if x["연도"] != 후["연도"])}


def _A2읽기(가정경로, 가정=None):
    """가정 곁 `_raw/원천_조립*.json`(A2) 가운데 앵커가 있는 가장 새 것 — 없으면 None.
    N6-b — `가정` 을 주면 A2 `기준일` 이 가정의 재무기준일(2026-10-25 날짜 둘 — `메타.재무기준일`, 없으면 `메타.평가기준일`)과 다른 파일은
    건너뛴다(다른 기준일의 응답을 근거로 쓰지 않는다 — A2 원천은 재무 자료라 기준일이 F 다)."""
    import glob as _glob                                              # noqa: PLC0415
    if not 가정경로:
        return None
    곁 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw")
    메 = ((가정 or {}).get("메타") or {})
    기준일 = ("%s" % (메.get("재무기준일") or 메.get("평가기준일") or "")).strip()
    for p in sorted(_glob.glob(os.path.join(곁, "원천_조립*.json")), key=lambda q: -os.path.getmtime(q)):
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not (isinstance(d, dict) and isinstance(d.get("앵커"), dict)):
            continue
        a2기준 = ("%s" % (d.get("기준일") or "")).strip()
        if 기준일 and a2기준 and a2기준 != 기준일:
            continue
        return d
    return None


def _A2사업결합(가정경로, 가정=None):
    """미국시험 11회 새 5. 가정 곁 `_raw/원천_조립.json`(sec_원천) 의 `사업결합` 칸({"해": {"YYYY": {태그: 값}}, "기준일누계"}). 앵커가 없어도 읽는다(미국 A2 는
    앵커가 없다). 기준일이 가정 재무기준일과 다르면 쓰지 않는다. 없으면 None."""
    if not 가정경로:
        return None
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "원천_조립.json")
    try:
        d = json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict) or not isinstance(d.get("사업결합"), dict):
        return None
    메 = ((가정 or {}).get("메타") or {})
    기준일 = ("%s" % (메.get("재무기준일") or 메.get("평가기준일") or "")).strip()
    a2기준 = ("%s" % (d.get("재무기준일") or d.get("기준일") or "")).strip()
    if 기준일 and a2기준 and a2기준 != 기준일:
        return None
    return d["사업결합"]


def _동종표지(곳):
    """판정 4회차 J1. 운영 동종 회사의 표지를 낸다: {종목코드 · 회사명: {"뺌": [까닭], "표시": [까닭]}}. 재료는 C2 `_raw/peers/C2_CP1_규모대.json`
    (행의 밴드밖 · 같은사업남김 · 사업접점 · 매출정의, 머리의 매출정의.다름)과 `접점_확인.json`(종목코드: 유 · 무. 행의 사업접점보다 먼저).
    뺌 = 판단값 `거친범위.동종거름` 에 든 표지(밴드밖 · 접점무 · 접점미확인 · 매출정의다름). 표시 = 남기되 범위 출처에 적는 표지: 규모대 밴드 밖이나 같은 사업으로
    남긴 곳, 매출 정의 다름 경보가 섰으나 총이익이 대상 순액 지표와 같은 태그인 곳(같은 꼴일 수 있다. 판정은 사람). 파일이 없으면 {}."""
    거름 = set(거친범위설정().get("동종거름") or [])
    try:
        규 = json.load(io.open(os.path.join(곳, "C2_CP1_규모대.json"), encoding="utf-8"))
    except (OSError, ValueError):
        규 = {}
    try:
        접 = json.load(io.open(os.path.join(곳, "접점_확인.json"), encoding="utf-8"))
    except (OSError, ValueError):
        접 = {}
    규 = 규 if isinstance(규, dict) else {}
    접 = 접 if isinstance(접, dict) else {}
    정의다름 = {"%s" % x.get("회사명"): x for x in (((규.get("매출정의") or {}).get("다름")) or []) if isinstance(x, dict)}
    낸 = {}
    for r in (규.get("행") or []):
        if not isinstance(r, dict) or not r.get("종목코드"):
            continue
        뺌, 표시 = [], []
        배 = r.get("대상대비배")
        if r.get("밴드밖"):
            글 = "규모대 밴드 밖(시가총액 %s배)" % (("%.3g" % 배) if _숫자(배) else "-")
            if r.get("같은사업남김"):
                표시.append(글 + ", 같은 사업으로 남김")
            else:
                (뺌 if "밴드밖" in 거름 else 표시).append(글)
        닿 = 접.get("%s" % r["종목코드"]) or r.get("사업접점")
        if isinstance(닿, dict):                                  # 부문별 접점(예: {부문: 유, *: 무}). 한 부문이라도 유면 남기고 표시
            유곳 = [k for k, v in 닿.items() if "%s" % v == "유" and k != "*"]
            if 유곳:
                표시.append("사업접점 일부(%s)" % " · ".join(유곳))
            else:
                (뺌 if "접점무" in 거름 else 표시).append("사업접점 무")
        elif 닿 and "%s" % 닿 != "유":
            닿 = "%s" % 닿
            종 = "" if 닿.startswith("유") else ("접점무" if 닿.startswith("무") else "접점미확인")
            (뺌 if 종 and 종 in 거름 else 표시).append("사업접점 %s" % 닿)
        이름 = "%s" % (r.get("회사명") or "")
        if r.get("매출정의") == "다름" or 이름 in 정의다름:
            if (정의다름.get(이름) or {}).get("총이익같은태그"):
                표시.append("매출 정의 다름 경보(총이익이 대상 순액 지표와 같은 태그. 같은 꼴일 수 있다)")
            else:
                (뺌 if "매출정의다름" in 거름 else 표시).append("매출 정의 다름 경보")
        t = {"뺌": 뺌, "표시": 표시}
        낸["%s" % r["종목코드"]] = t
        if 이름:
            낸[이름] = t
    return 낸


def _출발저점(매들, 연증):
    """판정 4회차 J1. 운영 동종의 첫 해 매출 증가율 중앙값이 그 뒤 해들의 증가율 중앙값보다 판단값 `거친범위.출발저점폭` 넘게 높으면 출발 해를
    업종 저점으로 본다. 낸다: (저점 해, 글) 또는 None. 글에 한 해 늦춰 잰 CAGR 중앙값을 참고로 적는다(범위 값은 바꾸지 않는다)."""
    import statistics as _st                                          # noqa: PLC0415
    폭 = 거친범위설정().get("출발저점폭")
    연증 = [d for d in 연증 if d]
    if not _숫자(폭) or len(연증) < 2:
        return None
    첫해 = min(min(d) for d in 연증)
    첫 = [d[첫해] for d in 연증 if 첫해 in d]
    뒤 = [v for d in 연증 for y, v in d.items() if y != 첫해]
    if len(첫) < 2 or not 뒤:
        return None
    a, b = _st.median(첫), _st.median(뒤)
    if a - b <= float(폭):
        return None
    늦 = []
    for 매 in 매들:
        끝 = max(매)
        if 첫해 in 매 and 끝 - 첫해 >= 2:
            늦.append((매[끝] / 매[첫해]) ** (1.0 / (끝 - 첫해)) - 1)
    return 첫해 - 1, ("출발 해 %d 은 업종 저점으로 보인다: 동종 %d 증가율 중앙값 %s 이 그 뒤 해들 중앙값 %s 보다 %s 높다(판단값 `거친범위.출발저점폭` %s). "
                    "CAGR 이 반등 한 해를 품는다%s" % (첫해 - 1, 첫해, _퍼(a), _퍼(b), _퍼(a - b), _퍼(float(폭)),
                                                ("(참고: %d 출발 CAGR 중앙값 %s)" % (첫해, _퍼(_st.median(늦)))) if 늦 else ""))


def _성장앵커(가정, 가정경로, 알림=None):
    """S10-03 — 매출 증가율 근거의 바깥 자 → [(이름, 값, 출처)]:
    `관측.시장성장` {"값", "출처"}(시장 규모의 연 증가율 — B1 · 사람) · 운영 동종의 매출 연평균 증가율(C2 `_raw/peers/운영지표_*.json` 의 재료 매출액 —
    목적에 운영동종이 든 회사, 셋 해 이상, 중앙값).
    판정 4회차 J1. 규모대 밴드 밖 · 사업접점 미확인 · 매출 정의 다름 경보가 선 동종은 판단값 `거친범위.동종거름` 에 따라 빼거나 출처에 따로 적는다(`_동종표지`).
    출발 해가 업종 저점이면 출처에 적고(`_출발저점`) 다섯째 칸 {"저점해"} 로 넘긴다. 동종을 모두 빼 값이 없으면 `알림`(목록)에 까닭을 싣는다."""
    import glob as _glob                                              # noqa: PLC0415
    import statistics as _st                                          # noqa: PLC0415
    낸 = []
    시장 = (가정.get("관측") or {}).get("시장성장")
    if isinstance(시장, dict) and _숫자(시장.get("값")):
        낸.append(("시장 성장", float(시장["값"]), 시장.get("출처") or "관측.시장성장"))
    if not 가정경로:
        return 낸
    곳 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "peers")
    for p in sorted(_glob.glob(os.path.join(곳, "운영지표_*.json"))):
        try:
            j = json.load(io.open(p, encoding="utf-8"))
        except Exception:                                             # noqa: BLE001
            continue
        증 = []
        표지 = _동종표지(곳)
        뺀, 표, 매들, 연증 = [], [], [], []
        for c in (j.get("회사") or []):
            if not isinstance(c, dict) or "운영동종" not in (c.get("목적") or ["운영동종"]):
                continue
            매 = {}
            for k, d in ((c.get("재료") or {}).items()):
                k = "%s" % k
                y = int(k[2:6]) if k.startswith("FY") and k[2:6].isdigit() else None
                if y and isinstance(d, dict) and _숫자(d.get("매출액")) and d["매출액"] > 0:
                    매[y] = d["매출액"]
            if len(매) >= 3:
                t = 표지.get("%s" % c.get("코드")) or 표지.get("%s" % c.get("이름")) or {}
                if t.get("뺌"):
                    뺀.append("%s(%s)" % (c.get("이름") or c.get("코드"), " · ".join(t["뺌"])))
                    continue
                if t.get("표시"):
                    표.append("%s(%s)" % (c.get("이름") or c.get("코드"), " · ".join(t["표시"])))
                a, b = min(매), max(매)
                증.append((매[b] / 매[a]) ** (1.0 / (b - a)) - 1)
                매들.append(매)
                연증.append({y: 매[y] / 매[y - 1] - 1 for y in 매 if (y - 1) in 매})
        if 증 or 뺀:
            덧 = []
            if 뺀:
                덧.append("뺀 동종 %d곳: %s(판단값 `거친범위.동종거름`)" % (len(뺀), " · ".join(뺀)))
            if 표:
                덧.append("남긴 동종의 표지: %s" % " · ".join(표))
            저 = _출발저점(매들, 연증)
            if 저:
                덧.append(저[1])
            출 = os.path.basename(p) + ((". " + ". ".join(덧)) if 덧 else "")
            if 증:
                낸.append(("운영 동종 매출 CAGR 중앙값(%d곳)" % len(증), _st.median(증), 출, len(증), {"저점해": 저[0] if 저 else None}))   # 넷째 = 곳수(9차 결함 11)
            elif 알림 is not None:
                알림.append("운영 동종 매출 CAGR 을 바깥 자로 쓰지 않았다(남은 동종 없음). %s" % 출)
            break
    return 낸


def _벌(가정, 번호, 시나리오):
    벌 = (가정.get("가정") or {}).get("%s" % 번호)
    한 = 벌.get(시나리오, 벌.get("공통")) if isinstance(벌, dict) else None
    return 한 if isinstance(한, dict) else {}


def _예측평균(가정, 번호, 시나리오, 예측열):
    """증가율 줄의 예측 열 기하평균(영구기간 열 빼고). 값이 없으면 None."""
    한 = _벌(가정, 번호, 시나리오)
    v = [한[c] for c in 예측열 if _숫자(한.get(c))]
    if not v:
        return None
    곱 = 1.0
    for x in v:
        곱 *= 1 + x
    return (곱 ** (1.0 / len(v)) - 1) if 곱 > 0 else sum(v) / len(v)


def _수준CAGR(가정, 번호, 시나리오, 누적):
    """수준 줄의 예측 첫 열 → 끝 열 연평균 증가율(누적 연수로)."""
    한 = _벌(가정, 번호, 시나리오)
    열 = [c for c in 누적 if _숫자(한.get(c)) and 한[c] > 0]
    if len(열) < 2:
        return None
    t = 누적[열[-1]] - 누적[열[0]]
    return ((한[열[-1]] / 한[열[0]]) ** (1.0 / t) - 1) if t > 0 else None


def _금액줄(s):
    return _매출엔진.매출구분[s - 1][4] if 1 <= s <= 6 else None


def 재료읽기(가정경로, 가정):
    """S9R2 — 매출 · 이름 손잡이의 근거 재료(갈래 산출물 — 가정 곁 `_raw/`). 없으면 가정 파일 안의 관측 · 원천만."""
    import 정상화                                                    # noqa: PLC0415
    try:
        시 = 정상화.관측시계열(가정, 가정경로)
    except Exception:                                                # noqa: BLE001
        시 = {"해": [], "출처": None}
    판정 = A3 = 변 = 이례 = None
    if 가정경로:
        판정, _p = 정상화.파일찾기("매출구분판정.json", 가정경로)
        A3, _p = 정상화.파일찾기("동인원천.json", 가정경로)
        변, _p = 정상화.파일찾기("변화점.json", 가정경로)          # 2026-10-21 — 있을 때만(변화점.py)
        이례, _p = 정상화.파일찾기("이례표시.json", 가정경로)       # 12차 한섬. 편입 신호 없는 이례 증가율 해(`_이례편입의심`)
    변 = 변 if isinstance(변, dict) and not 변.get("폴백") else {}
    구조시작 = (가정.get("관측") or {}).get("구조블록시작연도")
    A2 = _A2읽기(가정경로, 가정)
    빼는해, 빼는글 = _구조해(가정, A3 if isinstance(A3, dict) else None, A2,
                       변화=변.get("변화점"), 변화문턱=float(((변.get("설정") or {}).get("확률문턱")) or 0.5),
                       대조=(변.get("휴리스틱대조") or {}).get("대조"))
    앵알림 = []
    return {"시계열": 시, "판정": 판정 if isinstance(판정, dict) else None, "A3": A3 if isinstance(A3, dict) else None,
            "사이클": 정상화.사이클연수(시.get("해") or [], int(구조시작) if _숫자(구조시작) else None),
            "구조해": 빼는해, "구조해글": 빼는글, "성장앵커": _성장앵커(가정, 가정경로, 앵알림), "성장앵커알림": 앵알림,
            "편입크기": _편입크기(가정, A3 if isinstance(A3, dict) else None, A2, 빼는해, 이례=이례,     # 판정 4회차 J1. 넘긴 몫 물음의 재료
                                 사업결합=_A2사업결합(가정경로, 가정)),
            "변화점곁": _변화점곁(가정, A3 if isinstance(A3, dict) else None, A2, 변, 빼는해)}   # 2026-12-01. 나란히 적을 재료(범위 · 순위에 안 쓴다)


def _A3계열(재료, s, 쪽, 가정=None):
    """판정 파일의 구분[](매출구분 = s)의 Q지표 · P지표 → A3 판매량공시 · 사업지표 · 판가공시의 그 이름 계열 → ({해: 값}, 글)."""
    판, A3 = 재료.get("판정") or {}, 재료.get("A3") or {}
    칸 = "Q지표" if 쪽 == "Q" else "P지표"
    이름 = next((("%s" % x.get(칸)).strip() for x in (판.get("구분") or [])
               if isinstance(x, dict) and "%s" % x.get("매출구분") == "%s" % s and x.get(칸)), None)
    if not 이름:
        return {}, None
    목록 = A3.get("판매량공시" if 쪽 == "Q" else "판가공시")
    후보 = []                                                     # (자리, 원래 이름, 값)
    if isinstance(목록, list):
        후보 += [("판매량공시" if 쪽 == "Q" else "판가공시", ("%s" % x.get("공시이름") or "").strip(), x.get("값"))
               for x in 목록 if isinstance(x, dict)]
    if 쪽 == "Q":
        후보 += [("사업지표", "%s" % k, v.get("값")) for k, v in ((A3.get("사업지표") or {}).items()) if isinstance(v, dict)]
    맞은, 가까운 = 계열이름맞춤(이름, [n for _자, n, _v in 후보])
    if 맞은 is not None:
        자리, n, v = next(c for c in 후보 if c[1] == 맞은)
        return _FY수준(v), "A3 %s 「%s」" % (자리, n)
    # 2차 결함 16 — 이름이 안 맞으면 조용히 「근거 재료 없음」 이 되지 않게 까닭과 가까운 이름 후보를 남긴다(자동으로 잇지 않는다)
    재료.setdefault("_A3이름못찾음", {})["%s:%s" % (s, 쪽)] = (
        "매출구분판정 %s 「%s」 와 같은 이름의 A3 계열이 없다(띄어쓰기 · 괄호를 풀어도). %s. 판정 파일의 %s 를 A3 계열 이름 그대로 적는다"
        % (칸, 이름, ("가까운 이름: " + " · ".join("「%s」" % n for n in 가까운)) if 가까운 else
                   ("가까운 이름 없음. 있는 계열: " + " · ".join("「%s」" % n for _자, n, _v in 후보[:6]) + (" 외 %d개" % (len(후보) - 6) if len(후보) > 6 else ""))
                   if 후보 else "A3 에 이 쪽 계열이 하나도 없음", 칸))
    return {}, None


_괄호표 = str.maketrans({"（": "(", "）": ")", "［": "[", "］": "]", "〔": "(", "〕": ")", "｛": "{", "｝": "}"})


def 계열이름정규(이름):
    """계열 이름 맞춤의 정규형: NFC, 전각 괄호를 반각으로, 띄어쓰기를 모두 뺀다. 그 밖의 글자는 그대로(퍼지 맞춤 아님)."""
    import unicodedata                                            # noqa: PLC0415
    return "".join(unicodedata.normalize("NFC", "%s" % 이름).translate(_괄호표).split())


계열꼬리낱말 = ("판매단가", "판매가격", "판매량", "생산실적", "판가", "단가", "가격", "물량")     # 쪽 낱말(지표의 뜻. 판단값 아님)


def _꼬리떼기(키):
    for w in 계열꼬리낱말:
        if 키.endswith(w) and len(키) > len(w):
            return 키[:-len(w)]
    return None


def 계열이름맞춤(이름, 후보들, 몇=3):
    """2차 결함 16 — 판정 파일의 지표 이름 → (A3 계열의 원래 이름 또는 None, 가까운 이름 후보[]). 정규형(`계열이름정규`)이 같을 때만 잇는다.
    가까운 후보는 알림용이다(difflib 유사도 0.6 이상, 몇 개까지). 엉뚱한 계열을 자동으로 잇지 않는다."""
    import difflib                                                # noqa: PLC0415
    키 = 계열이름정규(이름)
    for n in 후보들:
        if 계열이름정규(n) == 키:
            return n, []
    # 7차 결함 4. 판정 파일이 계열 이름 뒤에 쪽 낱말(판가 · 단가 · 가격 · 판매량 · 생산실적)을 붙여 적으면 정규형이 갈렸다
    # (「폴리머(HDPE, PP) 판가」 대 A3 「폴리머(HDPE, PP)」). 그 꼬리를 뗀 정규형이 꼭 같을 때만 잇는다(하나일 때만. 퍼지 맞춤 아님)
    뗀 = [k for k in (_꼬리떼기(키),) if k and k != 키]
    if 뗀:
        같은 = [n for n in 후보들 if n and 계열이름정규(n) == 뗀[0]]
        if len(같은) == 1:
            return 같은[0], []
    정 = {계열이름정규(n): n for n in 후보들 if n}
    return None, [정[k] for k in difflib.get_close_matches(키, list(정), n=몇, cutoff=0.6)]


def _전사매출(재료, R0):
    """전사 매출 {해: 값} — 관측 시계열(관측 · 앵커 · A3 · 원천)과 엔진 4번 54. 겹치는 해가 5% 넘게 갈리면(단위 · 범위가 다르다) 섞지 않고 긴 쪽만."""
    시 = {x["해"]: float(x["매출"]) for x in ((재료.get("시계열") or {}).get("해") or [])
         if isinstance(x, dict) and x.get("해") and _숫자(x.get("매출")) and x["매출"] > 0}
    엔 = _FY수준(((R0.get("4.Sales") or {}).get("54")))
    겹 = set(시) & set(엔)
    if any(abs(시[y] / 엔[y] - 1) > 0.05 for y in 겹):
        return 시 if len(시) >= len(엔) else 엔
    낸 = dict(엔)
    낸.update(시)
    return 낸


def _가동률계열(재료, 가정, s):
    공 = (재료.get("A3") or {}).get("가동률공시")
    if not isinstance(공, list):
        return {}, None
    줄들 = [x for x in 공 if isinstance(x, dict)]
    이름 = next((("%s" % x.get("이름") or "").strip() for x in (((가정.get("구조") or {}).get("매출구분")) or [])
               if isinstance(x, dict) and x.get("번호") == s), "")
    고른 = 줄들[0] if len(줄들) == 1 else next((x for x in 줄들 if 이름 and ("%s" % x.get("공시이름") or "").strip() == 이름), None)
    if not 고른:
        return {}, None
    값 = {}
    for c, v in (고른.get("값") or {}).items():
        y = _해키(c)
        if y and _숫자(v):
            값[y] = v / 100.0 if v > 1.5 else float(v)
    return 값, "A3 가동률공시 「%s」" % (고른.get("공시이름") or "?")


def _열해(c):
    """기간 ID → 해(FY2027E · FY2025A → 2027 · 2025, 2H26E → 2026). 모르면 None."""
    m = re.match(r"^FY(\d{4})[AE]$", "%s" % c)
    if m:
        return int(m.group(1))
    m = re.match(r"^\dH(\d{2})[AE]$", "%s" % c)
    return 2000 + int(m.group(1)) if m else None


def _해열값(줄, 해):
    """{기간 ID: 값} 에서 그 해의 값 — 연간 열(FY…)을 먼저, 없으면 그 해의 마지막 반기 열."""
    if not isinstance(줄, dict):
        return None
    연 = [c for c in 줄 if ("%s" % c).startswith("FY") and _열해(c) == 해 and _숫자(줄[c])]
    if 연:
        return float(줄[연[-1]])
    반 = sorted(c for c in 줄 if not ("%s" % c).startswith("FY") and _열해(c) == 해 and _숫자(줄[c]))
    return float(줄[반[-1]]) if 반 else None


def _하강재료(가정, 재료, s):
    """구분 s 의 과거 하강 → ([(연수, 하강폭 · None)], 글). `Narrative.하강[]` 가운데 그 구분의 블록(「가정」 에 6s6 · 6s8 · 6s9 가 있거나
    「구분」 = s)이 먼저다 — 판가를 직접 잰 조사 자료. 없으면 관측 매출의 고점 → 저점(판가 하강의 대리)."""
    N = (가정.get("Narrative") or {}).get("하강")
    블록 = N if isinstance(N, list) else ([N] if isinstance(N, dict) else [])
    번호 = {"%d" % (600 + 10 * s + k) for k in (6, 8, 9)}
    for x in 블록:
        if not isinstance(x, dict) or not ({"%s" % v for v in (x.get("가정") or [])} & 번호 or "%s" % x.get("구분") == "%s" % s):
            continue
        관 = [(float(o["연수"]), float(o["폭"]) if _숫자(o.get("폭")) else None) for o in (x.get("관측") or [])
             if isinstance(o, dict) and _숫자(o.get("연수")) and o["연수"] > 0]
        if 관:
            return 관, "Narrative.하강(%s%s)" % (x.get("자") or "판가", " · %s" % x["출처"] if x.get("출처") else "")
    사 = 재료.get("사이클") or {}
    D, P = 사.get("하강") or [], 사.get("하강폭") or []
    return [(float(d), P[i] if i < len(P) and _숫자(P[i]) else None) for i, d in enumerate(D)], "관측 매출 고점 → 저점(판가 하강의 대리)"


def _도달연도근거(가정, R0, 키, 재료, 시나리오, 예측열, 낸):
    """도달연도 이름 손잡이의 근거 범위 — 대상의 구분마다 기간 · 깊이 두 잣대를 재고, 지금 값 대비 가감으로 합친다(위 머리글).
    유지 종료 다음 해 밑 · 최종 예측 연도 위로는 밀지 않는다(엔진 I-74 · I-112 — 유지 종료 < 도달 ≤ 최종 예측 연도)."""
    import math                                                       # noqa: PLC0415
    S = R0.get("4.Sales") or {}
    구분 = []
    for v in 키:
        if ("%s" % v).isdigit() and 600 < int(v) < 660 and int(v) // 10 - 60 not in 구분:
            구분.append(int(v) // 10 - 60)
    끝해 = max([y for y in (_열해(c) for c in 예측열) if y] or [0]) or None
    이름 = {x.get("번호"): x.get("이름") for x in (((가정.get("구조") or {}).get("매출구분")) or []) if isinstance(x, dict)}
    가감, 글들, 아래막, 위막, 첫도달, 못 = [], [], [], [], None, []

    def 퍼(x):
        return "%.1f%%" % (x * 100)
    for s in 구분:
        유지 = _지금값(가정, "%d" % (600 + 10 * s + 8), 시나리오)
        도달 = _지금값(가정, "%d" % (600 + 10 * s + 9), 시나리오)
        if not (_숫자(유지) and _숫자(도달)):
            continue
        유지, 도달 = int(유지), int(도달)
        if 첫도달 is None:
            첫도달 = 도달
        관, 재글 = _하강재료(가정, 재료, s)
        머리 = ("%s — " % 이름[s]) if len(구분) > 1 and 이름.get(s) else ""
        if not 관:
            못.append("%s과거 하강이 한 번도 없다" % 머리)
            continue
        D = [d for d, _p in 관]
        lo, hi, 말 = (min(D), max(D), "%d번" % len(D)) if len(D) >= 2 else (
            D[0] - 1, D[0] + 1, "1번 — 그 관측 ±1년(가정값은 범위 출처가 아니다 — S9R2-N4)")
        if hi - lo < 1e-9:
            lo, hi, 말 = lo - 1, hi + 1, 말 + " · 모두 같은 길이라 ±1년"
        lo = max(int(round(lo)), 1)
        hi = max(int(round(hi)), lo)
        끝들 = [(유지 + lo, 유지 + hi)]
        조각 = "%s기간 %s %s년(%s) · 유지 종료 %d + 그 연수 → %d~%d년" % (
            머리, 재글, "~".join(sorted({"%g" % x for x in D})), 말, 유지, 유지 + lo, 유지 + hi)
        줄 = S.get("%d" % (100 + 10 * s + 5))
        P0, P1 = _해열값(줄, 유지), _해열값(줄, 도달)
        속 = [-math.log(1 + p) / d for d, p in 관 if p is not None and -1 < p < 0]
        if not 속:
            조각 += " · 깊이 — 하강 폭이 적힌 관측이 없어 재지 않음"
        elif not (P0 and P1 and P0 > 0 and P1 > 0):
            조각 += " · 깊이 — 유지 종료 · 도달 연도의 판매단가 지수(4번 1%d5)를 못 읽어 재지 않음" % s
        elif P0 <= P1 * (1 + 1e-9):
            조각 += " · 깊이 — 정상 수준이 고점 구간 수준과 같거나 위라 하강 속도를 대지 않음"
        else:
            n = sorted(math.log(P0 / P1) / v for v in 속)
            a, z = 유지 + max(1, int(math.floor(n[0] + 0.5))), 유지 + max(1, int(math.floor(n[-1] + 0.5)))
            끝들.append((a, z))
            조각 += " · 깊이 — 고점 구간 수준 %s → 정상 수준 %s(%s) ÷ 과거 연평균 하락 %s~%s = %.1f~%.1f년 → %d~%d년" % (
                _짧게(P0), _짧게(P1), 퍼(P1 / P0 - 1), 퍼(1 - math.exp(-min(속))), 퍼(1 - math.exp(-max(속))), n[0], n[-1], a, z)
        가감.append((min(x[0] for x in 끝들) - 도달, max(x[1] for x in 끝들) - 도달))
        아래막.append(유지 + 1 - 도달)
        if 끝해:
            위막.append(끝해 - 도달)
        글들.append(조각)
    낸["지금"] = 첫도달
    if 첫도달 is None:
        낸["까닭"] = "유지 종료 · 도달 연도 값이 없다"
        return 낸
    if not 가감:
        낸["까닭"] = "%s(관측 시계열 · 앵커 · A3 를 늘리거나 `Narrative.하강[]` 에 판가의 과거 하강을 적으면 선다)" % (
            " · ".join(못) or "관측 매출에 고점 → 저점이 한 번도 없다")
        return 낸
    lo, hi = min(x[0] for x in 가감), max(x[1] for x in 가감)
    덧 = []
    if lo < max(아래막):
        lo = max(아래막)
        덧.append("유지 종료 다음 해 밑으로는 밀지 않음")
    if 위막 and hi > min(위막):
        덧.append("늦은 끝 %d년을 최종 예측 연도 %d년에서 자름(엔진 I-112 — 도달 ≤ 최종 예측 연도)" % (첫도달 + hi, 첫도달 + min(위막)))
        hi = min(위막)
    hi = max(hi, lo)
    낸.update({"범위": (첫도달 + lo, 첫도달 + hi), "눈금": "연도",
              "출처": " / ".join(글들) + " · 두 잣대의 가장 이른 끝 ~ 가장 늦은 끝" + "".join(" · " + x for x in 덧)})
    return 낸


def _곁글(곁재, r, r2, 글2):
    """(2026-12-01) 변화점 후보를 받아들이면 범위가 어떻게 되는지 한 줄. 내는 것: {"연도", "확률", "종전범위", "받으면범위", "같음", "글"}."""
    def 범(x):
        return "[%s, %s]" % (_퍼(x[0]), _퍼(x[1])) if x else "범위 없음"
    같음 = (r is None and r2 is None) or (r is not None and r2 is not None and max(abs(r[0] - r2[0]), abs(r[1] - r2[1])) < 1e-9)
    y = 곁재["연도"]
    적힌 = 곁재.get("적힌시작")
    글 = ("변화점 후보 %d(PELT 만. 고정 배수 자는 못 잡음 · 확률 %.2f 는 재검출 비율이고 거짓 양성을 거르지 못한다 · %s%s): "
         "지금은 빼지 않았다(%s). 이 해에서 과거 창을 자를지 정해 `관측.구조블록시작연도` 에 적는다. 자르면(%d 적음) 근거 범위는 지금 %s, 자른 뒤 %s 이다(%s)%s") % (
        y, 곁재["확률"], 곁재["변수"], (" · " + 곁재["짧은자료"]) if 곁재.get("짧은자료") else "",
        ("`관측.구조블록시작연도` 는 %d 로 적혀 있다" % 적힌) if 적힌 is not None else "`관측.구조블록시작연도` 가 비었다",
        y, 범(r), 범(r2), "같다" if 같음 else "바뀐다",
        ("(자른 쪽: %s)" % 글2[:160]) if (r2 is None and r is not None) else "")
    return {"연도": y, "확률": 곁재["확률"], "종전범위": list(r) if r else None, "받으면범위": list(r2) if r2 else None, "같음": 같음, "글": 글}


def 매출근거(가정, R0, 키, 재료, 시나리오="기준", 이름손잡이=None):
    """S9R2 — 매출 줄 · 이름 손잡이의 근거 범위(위 머리글의 차례). → {"범위": (lo, hi) · None, "지금": 값 · None, "출처": 글, "밀기": 손잡이 덧 · None,
    "까닭": 글} — 매출 줄 · 매출 이름 손잡이가 아니면 None. 「밀기」 는 범위 끝으로 미는 손잡이의 꼴(방식 · 대상 · 열)이고 참고 폭에도 쓴다."""
    재료 = 재료 or {}
    누적, _TV = 민._예측누적년(가정)
    예측열 = list(누적)
    연수 = max(누적.values()) if 누적 else 5.0
    A = 가정.get("가정") or {}
    n = 키[0] if len(키) == 1 else None
    낸 = {"범위": None, "지금": None, "출처": None, "밀기": None, "까닭": None}
    S = R0.get("4.Sales") or {}

    g영 = _시점값(가정, "212", 시나리오)
    빼는해 = 재료.get("구조해") or set()

    곁재 = 재료.get("변화점곁") if isinstance(재료.get("변화점곁"), dict) else None

    def 잼(수준, 글머리, 앵커쓰기=False):
        # 바깥 자(운영 동종 · 시장 성장)는 전사 매출의 자다 — 구분 줄에는 대지 않는다
        표지 = {}
        r, 글 = 증가율근거(수준, 연수, g영 if _숫자(g영) else None, 빼는해, (재료.get("성장앵커") or []) if 앵커쓰기 else [], 표지)
        if r and 표지.get("약"):                                          # 9차 결함 11. 표본 적은 동종 값이 범위 끝(한 표가 순위를 내린다)
            낸["약"] = 표지["약"]
        if r and 표지.get("표본약") is not None:                         # 판정 4회차 J1. 자기 실적 이동 평균 개수(범위 밖 경보를 물음으로 낮춘다)
            낸["표본약"] = 표지["표본약"]
        if 앵커쓰기 and 재료.get("성장앵커알림"):                        # 판정 4회차 J1. 동종을 모두 뺀 까닭
            글 = "%s · %s" % (글, " · ".join(재료["성장앵커알림"]))
        if 곁재:                                                          # 2026-12-01. 변화점 후보를 받아들인 범위를 곁에(이 줄의 범위 r 은 바꾸지 않는다)
            r2, 글2 = 증가율근거(수준, 연수, g영 if _숫자(g영) else None, 곁재["구조해"], (재료.get("성장앵커") or []) if 앵커쓰기 else [])
            if r or r2:                                                   # 둘 다 범위가 없으면 나란히 적을 것이 없다
                낸["변화점곁"] = _곁글(곁재, r, r2, 글2)
        뺀글 = [x for x in (재료.get("구조해글") or []) if not x.startswith(작은편입머리)]
        if "구조 변화 해" in 글 and 뺀글:                                # S10R1-N2. 어느 근거로 뺐는지(사업결합 · A2 구조 단절 후보 · 모름 배수)
            글 = 글.replace(" 뺌", " 뺌(%s)" % " · ".join(뺀글[:4]), 1)
        안뺀 = [x for x in (재료.get("구조해글") or []) if x.startswith(작은편입머리)]
        if 안뺀:                                                          # 판정 5회차 J5-1. 크기 문턱 아래라 빼지 않은 편입 해
            글 = "%s · %s" % (글, " · ".join(안뺀))
        return (r, "%s: %s" % (글머리, 글)) if r else (None, "%s %s" % (글머리, 글))

    def 물량근거(매수준, s, p, 머리):
        """S9R2-N5 — 구분 매출로 물량 줄을 잰다. 판매단가가 움직이는 구분(예측 판가 변동 ≠ 0)은 같은 해의 실적 판가 지수(4번 1s5 · A3 판가공시)로만
        물량을 내고, 그 지수가 없으면 물량 근거로 쓰지 않는다 — 매출은 물량 + 판가다(그 이야기는 매출성장의 근거). 예측 판가 평균으로 실적 매출을
        나누면 실적과 무관한 물량 범위가 된다(판가 하락 국면 · 인상 국면)."""
        if not p:
            return 잼(매수준, 머리 + " — 판매단가 변동 0(매출 증가 = 물량 증가)")
        지수 = _FY수준(S.get("%d" % (100 + 10 * s + 5))) if s < 6 else {}
        출 = "엔진 4번 1%d5" % s
        if len(지수) < 4:
            지수, 출 = _A3계열(재료, s, "P")
        겹 = {y: 매수준[y] / 지수[y] for y in 매수준 if y in (지수 or {}) and 지수[y]}
        if len(겹) >= 4:
            return 잼(겹, 머리 + " ÷ 같은 해 실적 판가 지수(%s) = 물량" % 출)
        return None, ("%s 는 물량 + 판가다 — 같은 해 실적 판가 지수(1%d5 · A3 판가공시)가 없어 물량으로 옮기지 않는다(예측 판가 평균 %s 로 "
                      "실적을 나누지 않는다 — 그 매출 이야기는 매출성장의 근거 · S9R2-N5)" % (머리, s, _짧게(p)))
    if 이름손잡이 == "매출성장":
        낸["지금"] = 민.매출CAGR(R0)
        if 민._수렴구분(가정):
            낸["까닭"] = "수렴 판가 회사 — 전사 매출의 굴곡은 판가 사이클이라 매출성장(물량 · 능력)의 자가 아니다(정상수준 · 고점구간 · 도달연도가 맡는다)"
            return 낸
        r, 글 = 잼(_전사매출(재료, R0), "전사 매출 실적", True)
        낸["범위"], 낸["출처" if r else "까닭"] = r, 글 + (" · 예측기간 매출 CAGR 과 견준다" if r else "")
        return 낸
    if 이름손잡이 == "정상수준":
        N = (가정.get("Narrative") or {}).get("정상수준") or {}
        가정번호 = ["%s" % b for b in (N.get("가정") or [])]
        방법 = [m for m in (N.get("방법") or []) if isinstance(m, dict) and _숫자(m.get("아래")) and _숫자(m.get("위"))]
        기준번호 = next((b for b in 가정번호 if b in 키), None) or (키[0] if (not 가정번호 and len(키) == 1) else None)
        지금 = _지금값(가정, 기준번호, 시나리오) if 기준번호 else None
        if not 방법 or 기준번호 is None or not _숫자(지금) or 지금 <= 0:
            낸["까닭"] = "Narrative.정상수준.방법(아래 · 위)이 없거나 그 가정 번호가 손잡이 대상과 겹치지 않는다"
            return 낸
        lo, hi = min(m["아래"] for m in 방법), max(m["위"] for m in 방법)
        기준글 = ""
        기준값 = N.get("기준값")
        if _숫자(기준값) and 기준값 > 0:                     # S9R2-N6 — 범위가 잰 지수(예: 혼합)와 줄의 지수(예: 범용)가 다르면 그 비로 옮긴다
            배 = 지금 / 기준값
            lo, hi = lo * 배, hi * 배
            기준글 = " · 기준값 %s(범위가 잰 지수의 채택값) → 줄 값 %s 의 자로 옮김(×%.4g)" % (_짧게(기준값), _짧게(지금), 배)
        elif _숫자(N.get("채택")) and abs(N["채택"] - 지금) > 1e-6 * max(1.0, abs(지금)):
            낸["까닭"] = ("Narrative.정상수준 의 채택 %s 와 줄 값 %s 가 다르다 — 범위가 잰 지수의 자가 줄과 다를 수 있다. `Narrative.정상수준.기준값`"
                        "(범위가 잰 지수의 채택값)을 적으면 그 비로 옮긴다(S9R2-N6)" % (_짧게(N["채택"]), _짧게(지금)))
            return 낸
        else:
            기준글 = " · 기준값 없음 — 범위가 줄 값과 같은 지수라고 본다(다르면 `Narrative.정상수준.기준값` 을 적는다 — S9R2-N6)"
        if not (0.2 * 지금 <= lo <= hi <= 5 * 지금):
            낸["까닭"] = "Narrative.정상수준 범위 [%s, %s] 가 지금 값 %s 와 단위가 다르다(지수가 아니다)" % (lo, hi, _짧게(지금))
            return 낸
        낸.update({"범위": (lo, hi), "지금": 지금, "밀기": {"방식": "배율"},
                  "출처": "Narrative.정상수준 방법 %d개(%s) — 가장 낮은 아래 ~ 가장 높은 위 · A-%s 기준 배율로 함께 민다%s" % (
                      len(방법), " · ".join(("%s" % m.get("이름") or "-")[:14] for m in 방법), 기준번호, 기준글)})
        return 낸
    if 이름손잡이 in ("도달연도", "고점구간"):
        사 = 재료.get("사이클") or {}
        s = next((int(b) // 10 - 60 for b in 키 if ("%s" % b).isdigit() and 600 < int(b) < 660), None)
        유지 = _지금값(가정, "%d" % (600 + 10 * s + 8), 시나리오) if s else None
        도달 = _지금값(가정, "%d" % (600 + 10 * s + 9), 시나리오) if s else None
        if not (_숫자(유지) and _숫자(도달)):
            낸["까닭"] = "유지 종료 · 도달 연도 값이 없다"
            return 낸
        if 이름손잡이 == "도달연도":
            return _도달연도근거(가정, R0, 키, 재료, 시나리오, 예측열, 낸)
        U, T = 사.get("상승") or [], 사.get("마지막저점")
        낸["지금"] = 유지
        if T is None or not U:
            낸["까닭"] = ("관측 매출에 저점 → 고점이 한 번도 끝나지 않았다" if not U else "관측 마지막이 저점 뒤 상승 구간이 아니다") + "(관측 시계열을 늘리면 선다)"
            return 낸
        지u = 유지 - T
        lo, hi, 말 = (min(U), max(U), "관측 %d번" % len(U)) if len(U) >= 2 else (
            max(1, U[0] - 1), U[0] + 1, "관측 1번 — 그 관측 ±1년(가정값은 범위 출처가 아니다 — S9R2-N4)")
        if hi - lo < 1e-9:
            lo, hi, 말 = max(1, lo - 1), hi + 1, 말 + " · 관측이 모두 같은 길이라 ±1년"
        기준해 = _해(((가정.get("메타") or {}).get("평가기준일")))
        lo_y = max(T + lo, 기준해 or (T + lo))
        낸.update({"범위": (lo_y, max(T + hi, lo_y)), "눈금": "연도", "출처": "관측 매출 저점 %d → 고점 %d~%d년(%s) — 이번 상승이 끝나는 해" % (T, lo, hi, 말)})
        return 낸
    if n in 가동률줄:
        s = 가동률줄[n]
        값, 글 = _가동률계열(재료, 가정, s)
        if len(값) >= 최소실적해:
            낸.update({"범위": (min(값.values()), max(값.values())), "출처": "%s %d~%d(%d해)" % (글, min(값), max(값), len(값))})
        else:
            낸["까닭"] = "A3 가동률공시 %s" % (("%d해(셋 미만)" % len(값)) if 글 else "없음 · 구분 대응 미확인")
        return 낸
    if n in 증가율매출줄 or n in 단가변동줄:
        s = 증가율매출줄.get(n) or 단가변동줄.get(n)
        낸["지금"] = _예측평균(가정, n, 시나리오, 예측열)
        낸["밀기"] = {"방식": "가산", "열": 예측열}
        누적줄 = n in 단가변동줄 and 단가줄정의(가정, n) == "누적"
        꼴, 꼴출처 = (환산꼴(재료.get("_축배선"), [n]) if 누적줄 else ("연율지속", ""))
        if 누적줄:                                    # 2차 결함 20 — 근거(연 증가율)와 줄(기준기간 대비 누적)의 자를 맞춘다: 지금 = 경로의 연 변동률
            낸["지금"] = 민.지수연율(가정, [n], 시나리오)   # 3차 결함 1 — 미는 꼴은 환산꼴(수준이동 = 한 번 · 연율지속 = 지수누적)
            낸["밀기"] = {"방식": _환산방식(꼴), "열": 예측열}

        def 판잼(수준, 글머리):                        # 3차 결함 1 — 판가 줄은 극단 해를 뺀 한 해 변동 범위(지속 꼴이면 g 로 감쇠)
            r, 글 = 판가연율근거(수준, 연수, g영 if _숫자(g영) else None, 빼는해, 지속=(꼴 == "연율지속"))
            return (r, "%s: %s" % (글머리, 글)) if r else (None, "%s %s" % (글머리, 글))
        구분 = next((x for x in (((가정.get("구조") or {}).get("매출구분")) or []) if isinstance(x, dict) and x.get("번호") == s), {}) or {}
        까닭 = []
        if n in 증가율매출줄:
            r = 글 = None
            if (구분.get("경로", "증가율") == "증가율" or s == 6) and _금액줄(s):
                단 = "%d" % (34 + 8 * (s - 1)) if s < 6 else None
                r, 글 = 물량근거(_FY수준(S.get(_금액줄(s))), s, _예측평균(가정, 단, 시나리오, 예측열) if (단 and 단 in A) else None,
                               "구분 %d 매출 실적(엔진 4번 %s)" % (s, _금액줄(s)))
                if r is None:
                    까닭.append(글)
            if r is None:
                수, 이름 = _A3계열(재료, s, "Q")
                if 이름:
                    r, 글 = 잼(수, 이름)
                    if not r:
                        까닭.append(글)
                else:
                    까닭.append((재료.get("_A3이름못찾음") or {}).get("%s:Q" % s) or "A3 물량 계열 없음(매출구분판정 Q지표 미대응)")
        else:
            r, 글 = 판잼(_FY수준(S.get("%d" % (100 + 10 * s + 5))), "구분 %d 판매단가 지수 실적(엔진 4번 1%d5)" % (s, s)) if s < 6 else (None, None)
            if r is None:
                if 글:
                    까닭.append(글)
                수, 이름 = _A3계열(재료, s, "P")
                if 이름:
                    r, 글 = 판잼(수, 이름)
                    if not r:
                        까닭.append(글)
                else:
                    까닭.append((재료.get("_A3이름못찾음") or {}).get("%s:P" % s) or "A3 판가 계열 없음(매출구분판정 P지표 미대응)")
        if r and 누적줄 and 낸["지금"] is None:
            낸["까닭"] = "근거는 연 변동률인데 기준기간 대비 누적 줄의 예측 경로에서 연 변동률을 내지 못함"
        elif r:
            낸["범위"], 낸["출처"] = r, 글 + ((" · 지금 = 누적 경로의 연 변동률, %s(%s)" % (
                {"수준이동": "첫 예측 열에서 한 번 옮긴 수준을 잇는다", "연율지속": "예측기간 내내 그 연율로 쌓는다"}[꼴], 꼴출처)) if 누적줄
                                          else " · 지금 = 예측 열 평균(영구기간 열은 g)")
            if 누적줄:
                낸["환산꼴"] = 꼴
        else:
            낸["까닭"] = " · ".join(x for x in 까닭 if x)
        return 낸
    if n in 수준물량줄:
        s = 수준물량줄[n]
        기말 = "%d" % (600 + 10 * s + 1)
        낸["지금"] = _수준CAGR(가정, n, 시나리오, 누적)
        낸["밀기"] = {"방식": "누적", "대상": [n] + ([기말] if 기말 in A else [])}
        까닭 = []
        r, 글 = 잼(_FY수준(S.get("%d" % (100 + 10 * s + 1))), "구분 %d 판매량 실적(엔진 4번 1%d1)" % (s, s))
        if r is None:
            까닭.append(글)
            수, 이름 = _A3계열(재료, s, "Q")
            if 이름:
                r, 글 = 잼(수, 이름)
                if not r:
                    까닭.append(글)
        if r is None and _금액줄(s):
            r, 글 = 물량근거(_FY수준(S.get(_금액줄(s))), s, _예측평균(가정, "%d" % (600 + 10 * s + 3), 시나리오, 예측열),
                          "구분 %d 매출 실적(엔진 4번 %s — 판매량의 대리)" % (s, _금액줄(s)))
            if r is None:
                까닭.append(글)
        if r and 낸["지금"] is not None:
            낸["범위"], 낸["출처"] = r, 글 + " · 지금 = 예측 첫 열 → 끝 열 연평균 증가율(× (1 + x)^누적 연수로 민다)"
        else:
            낸["까닭"] = " · ".join(x for x in 까닭 if x) or "예측 열 판매량이 둘 미만"
        return 낸
    return None


def _해(글):
    import re                                                         # noqa: PLC0415
    m = re.search(r"(19|20)\d{2}", "%s" % (글 or ""))
    return int(m.group(0)) if m else None


def _민손잡이(h, 밀기):
    """범위 끝으로 미는 손잡이 — 밀기(방식 · 대상 · 열)가 있으면 그 꼴, 없으면 가산."""
    hh = dict(h, 방식="가산")
    if 밀기:
        hh["방식"] = 밀기.get("방식") or "가산"
        if 밀기.get("대상"):
            hh["대상"] = list(밀기["대상"])
        if 밀기.get("열"):
            hh["열"] = list(밀기["열"])
    return hh


def _오프셋(방식, 끝, 지금):
    if 방식 in ("지수누적", "수준이동"):                          # 2차 결함 20 · 3차 결함 1
        return 민.절대에서(방식, 끝, 지금)
    return (끝 / 지금 - 1.0) if (방식 == "배율" and 지금) else (끝 - 지금)


def _공급처(r):
    """범위 없는 손잡이의 범위를 댈 수 있는 자리(문항 문장 — 누가 무엇으로 세우나)."""
    대 = r.get("대상") or []
    첫 = "%s" % (대[0] if 대 else "")
    이름 = r.get("이름손잡이")
    if 이름 == "정상수준":
        return "Narrative.정상수준.방법[](이름 · 아래 · 위 · 까닭 — 정상 수준의 근거 표)"
    if 이름 in ("고점구간", "도달연도"):
        return "관측 매출 시계열(고점 · 저점이 보이는 길이 — 앵커 · A3 동인원천 · 관측.대상영업이익률 의 매출 칸)"
    if 이름 == "매출성장" or 첫 in 증가율매출줄 or 첫 in 수준물량줄:
        return "B1 근거범위(축배선) · A3 판매량 · 사업지표(매출구분판정 Q지표) · 회계연도 넷 이상의 매출 실적"
    if 첫 in 단가변동줄:
        return "B1 근거범위(축배선) · A3 판가공시(매출구분판정 P지표)"
    if 첫 == "영구ROIC":
        # 7차 결함 28. 꼴을 빼고 RONIC 값 [0, 0.09] 를 적으면 지금 값에 더하는 폭(가감)으로 읽혀 9~18% 가 됐다. 칸의 값이면 범위꼴 절대를 함께 적게 한다
        return "민감도.손잡이[]{이름, 손잡이: RONIC, 방식: 가산, 범위: [아래, 위], 범위꼴: 절대, 근거}(RONIC 값 그대로면 범위꼴 절대. 빼면 지금 값에 더하는 폭으로 읽는다. 우위가 남는 근거)"
    if 첫 in 가동률줄:
        return "A3 가동률공시 · 관측.생산능력"
    return "E 판단 칸(동인진단) · 회계연도 셋 이상의 실적 · 민감도.손잡이[]{대상, 범위, 근거}"


def 답틀(r):
    """S9R2-N2 — 사람의 답을 `민감도.손잡이[]` 에 적는 꼴. 화면의 범위 · 잠정 값은 **절대값**이고, 손잡이의 `범위` 는 방식이 값이 아니면 **가감**이다
    (엔진 표 Ⅲ · 거친 바퀴가 같이 읽는다). 그래서 틀에 지금 값과 옮기는 식을 함께 싣는다 — 사람이 고른 절대값 [아래, 위] 를 `범위` 에는
    [아래 − 지금, 위 − 지금](배율이면 [아래 ÷ 지금 − 1, 위 ÷ 지금 − 1])로 적는다. 칸의 값 [아래, 위] 를 그대로 적으려면 `범위꼴: 절대` 를 함께 적는다
    (엔진 `민감도.범위풀기` 한 곳이 예측 열 평균 대비로 옮기고, 엔진 표 Ⅲ · 거친 바퀴 · 결합 민감도 · 요약 글이 같은 풀이를 쓴다. 결함 19).
    꼴을 적지 않은 범위는 가감으로 읽는다. 가감 범위가 0 을 감싸지 않으면서 지금 값을 감싸면 비고로 경보한다. 수준 물량 줄은 연 증가율(누적)로 옮긴다."""
    손 = r.get("손잡이") or {"대상": r.get("대상"), "방식": r.get("손잡이방식") or "가산"}
    방식 = 손.get("방식") or "가산"
    지 = r.get("지금")
    틀 = {"대상": [("%s" % y) for y in (r.get("대상") or [])], "방식": 방식,
         "범위": ("[아래 ÷ %s − 1, 위 ÷ %s − 1]" % (_짧게(지), _짧게(지))) if 방식 == "배율" else ("[아래 − %s, 위 − %s]" % (_짧게(지), _짧게(지))),
         "근거": "<출처 · 기준일 · 그 범위를 고른 까닭>", "지금": 지, "지금자": 지금자글(r.get("지금자"))}
    if r.get("이름손잡이"):
        틀["손잡이"] = r["이름손잡이"]
    if 손.get("열"):
        틀["열"] = list(손["열"])
    if r.get("지금자") == "누적":
        틀["단위종류"] = "연증가율"
        틀["옮기는법"] = "연 증가율(예측 첫 열 → 끝 열 연평균) — 가정의 예측 열 판매량을 × (1 + x − 지금)^(첫 예측 열부터 누적 연수)로 고친다"
    elif 손.get("열"):
        틀["옮기는법"] = "예측 열 평균 — 예측 열마다 같은 폭(답 − 지금)을 더한다(영구기간 열은 g 규약 그대로)"
    if 방식 in ("가산", "배율") and r.get("지금자") != "누적":
        틀["또는"] = "칸의 값 [아래, 위] 를 그대로 「범위」 에 적고 「범위꼴」: 「절대」 를 더한다"
    return 틀


def 범위문항재료(r, 기준주당):
    """S9R1-N1 ④ — 범위 없는 손잡이가 참고 폭으로도 ±5% 를 넘으면 범위 자체를 묻는다(네 요소 뼈대 — 집대성 3-1)."""
    lo, hi = (r.get("참고범위") or [None, None])[:2]
    선택지 = [{"이름": "잠정 값", "값": r.get("지금"), "주당": 기준주당},
            {"이름": "참고 폭 아래", "값": lo, "주당": r.get("하주당")},
            {"이름": "참고 폭 위", "값": hi, "주당": r.get("상주당")}]
    약 = 축신뢰도약(r)                                             # 7차 결함 28
    약글 = ("근거 약(B1 축 %s 신뢰도 약). 범위를 넓게 묻고 B2 보강(CP2)을 이 문항에 묶는다. " % " · ".join("「%s」" % x for x in 약)) if 약 else ""
    낸 = {"종류": "범위", "대상": r.get("대상"), "잠정값": r.get("지금"), "지금자": r.get("지금자"), "지금자글": 지금자글(r.get("지금자")),
            "범위": None, "참고범위": [lo, hi], "범위출처": 참고폭글, "답틀": 답틀(r), "근거약": 약 or None,
            "선택지": 선택지, "공급처": _공급처(r),
            "안고르면": "답이 없으면 잠정 값 %s 로 가고, 이 손잡이는 「근거 범위 없음」 으로 통지에 남는다(순위 밖)" % (
                _짧게(r.get("지금")) if r.get("지금") is not None else "-"),
            "뼈대": {"원인": "%s 에 근거 범위가 없다 — 참고 폭(%s)으로도 주당가치를 %s 움직인다" % (r.get("이름"), r.get("참고폭") or "-", _퍼(r.get("최대변화"))),
                    "문제여부": "범위가 없는 손잡이는 순위에 들지 못한다 — 불확실한 미래 동인일수록 실적이 없어 순위 밖으로 밀린다(역선택). "
                            "범위를 정하거나 재료를 댄다: %s" % _공급처(r),
                    "선택지값": "참고 아래 %s → 주당 %s · 참고 위 %s → 주당 %s(참고 폭 — 근거 범위 아님)" % (
                        _짧게(lo) if lo is not None else "-", _원(r.get("하주당")), _짧게(hi) if hi is not None else "-", _원(r.get("상주당"))),
                    "안고르면": "답이 없으면 잠정 값으로 가고 범위 없음으로 남는다(그 칸의 근거 첫 칸을 `[기본값]` 으로 시작한다 — 넘긴 몫 장부가 센다). 답(범위 · 근거)은 `민감도.손잡이[]` 에 적으면 다음 바퀴에서 ③ 출처로 순위에 든다"}}
    낸["뼈대"]["문제여부"] = 약글 + 낸["뼈대"]["문제여부"]
    return 낸


def 한표(가정, 시나리오="기준", 지도=None, 진단=None, 웹조사=None, 배선=None, F=None, 줄이름=None, 종류=None, 축=None,
       폭=0.10, 가산폭=0.01, 문턱=0.05, 몇=3, 재료=None, 가정경로=None):
    """S9-01 · 02 · 10 · 11 — 축 후보 · 이름 손잡이 · 분해 파라미터 · 판단 칸을 한 표 · 한 잣대(근거 범위의 양 끝)로.
    → {"표"(범위가 있는 줄 — 순위), "범위없음"(참고 값 — 순위 밖), "문항"(결정 3 — 한 번), "범위문항"(범위 없이 ±5% 넘는 손잡이 — 범위를 묻는다),
       "쏠림", "판단칸"(지도의 칸 결과), "B1축_미배선", "B2축_미배선", "B1근거범위없음", …}
    재료 = 매출 · 이름 손잡이의 근거 재료(`재료읽기` — 관측 시계열 · 매출구분판정 · A3 동인원천 · 사이클 연수). 없으면 가정경로(가정 곁 `_raw/`)에서 읽는다."""
    가정 = copy.deepcopy(가정)
    오류, _경보 = E.검증(가정)
    if 오류:
        raise E.가정오류("가정이 스키마를 어깁니다 — " + " / ".join(오류[:5]))
    줄이름, 종류 = 줄이름 or {}, 종류 or {}
    재료 = 재료 if 재료 is not None else 재료읽기(가정경로, 가정)
    if 배선 is None and 가정경로:                               # 3차 결함 1 — 결합 민감도처럼 배선 없이 부르면 곁의 축배선(환산꼴)을 읽는다
        배선 = 축배선읽기(os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "축배선.json"))
    재료 = dict(재료 or {}, _축배선=배선 or {})
    R0 = _조용히(계.계산, 가정, 시나리오)
    기준주당 = R0["요약"]["주당가치"]
    영구WACC = R0["요약"].get("영구기간WACC")

    # ── 후보(손잡이) — 대상(튜플)이 열쇠
    후보 = {}

    def 넣기(a, 출처종류, 덧=None):
        h = a["손잡이"]
        키 = _키(h["대상"])
        if 키 in 후보:
            if 덧:
                후보[키].update({k: v for k, v in 덧.items() if k not in 후보[키]})
            return 후보[키]
        x = {"축": a, "손잡이": h, "대상": list(키), "종류": 출처종류}
        x.update(덧 or {})
        후보[키] = x
        return x

    사람축 = []
    if 축:
        for x in 축:
            a = 축읽기(x, 가정, 시나리오, 폭, 가산폭, 종류) if isinstance(x, str) else x
            사람축.append(a)
            덧 = {"지정폭": bool(isinstance(x, str) and len(str(x).split(":")) > 2 and str(x).split(":")[2].strip())}
            이름글 = 민.이름바로(str(x).split(":")[0].strip()) if isinstance(x, str) else None     # 옛 이름(고원)도 지금 이름으로
            if 이름글 in 매출근거이름 + ("RONIC",):                # 이름으로 준 손잡이도 같은 근거 출처를 쓴다(S9R2)
                덧["이름손잡이"] = 이름글
            넣기(a, "지정", 덧)
    else:
        for a in 기본후보(가정, 시나리오, 폭, 가산폭, 종류):
            넣기(a, "기본")
        for 이름, h in 이름손잡이후보(가정):
            if h and h.get("대상"):
                넣기({"손잡이": dict(h), "하": -abs(h.get("폭") or 0), "상": abs(h.get("폭") or 0), "비율": 이름 == "RONIC"}, "이름", {"이름손잡이": 이름})
        for 번 in _분해후보(가정):
            try:
                넣기(축읽기(번, 가정, 시나리오, 폭, 가산폭, 종류), "분해")
            except ValueError:
                pass
    # 212 · 219 의 기본 후보는 이름 손잡이(RONIC)와 같은 이야기 — 219 줄은 RONIC 에 합친다
    if ("219",) in 후보 and ("영구ROIC",) in 후보:
        후보.pop(("219",))
    # 같은 이야기 묶음 — 가동률 줄이 수율 줄을 품는다(수율은 따로 순위에 오르지 않는다)
    묶음 = _묶음대상(가정)
    묶인 = {}
    for a, b in 묶음.items():
        if (a,) in 후보 and (b,) in 후보:
            후보.pop((b,))
            묶인[a] = b
    # S9R2 — 같은 구분의 판매량(기간 평균 6s0)과 기말 판매량(6s1)은 한 이야기 — 함께 민다(매출근거의 밀기 대상 둘)
    같이 = {}
    for s in range(1, 6):
        a, b = "%d" % (600 + 10 * s), "%d" % (600 + 10 * s + 1)
        if (a,) in 후보 and (b,) in 후보:
            후보.pop((b,))
            같이[a] = b

    # ── 범위 재료
    B1축, 미배선 = B1축읽기(웹조사, 가정, 시나리오, 폭, 가산폭, 종류, 배선, 재료=재료) if (웹조사 and not 축) else ([], [])
    B1범위, B1견줌 = {}, []
    for a in B1축:
        키 = _키(a["손잡이"]["대상"])
        if 키 not in 후보:
            넣기(a, "B1")
        후보[키].setdefault("B1들", []).append(a.get("B1"))         # 같은 대상을 가리킨 축은 한 줄로 합친다(이름은 모두 싣는다)
        if a.get("견줌없음"):                                     # 결함 34. 정의 다름 축은 범위로 쓰지 않고 목록으로
            B1견줌.append({"노드": "B1 축 「%s」" % (a.get("B1") or {}).get("이름"), "번호": "+".join("%s" % x for x in a["손잡이"]["대상"]),
                         "이름": a.get("글") or "+".join("%s" % x for x in a["손잡이"]["대상"]), "지금": (a.get("B1") or {}).get("지금"),
                         "범위": (a.get("B1") or {}).get("범위"), "까닭": a["견줌없음"]})
        if a.get("B1환산"):                                      # 2차 결함 20 — 연 변동률 축의 지수누적 환산(한 표 ② 가 읽는다)
            후보[키]["B1환산"] = a["B1환산"]
        if a.get("근거범위값") and 키 not in B1범위:              # S9R2 — 범위의 값 그대로(지금 값을 안 감싸도 — 그때는 범위 밖으로 순위에 남는다)
            B1범위[키] = a["근거범위값"]
            후보[키]["B1"] = a.get("B1")
        else:
            후보[키].setdefault("B1", a.get("B1"))
            후보[키].setdefault("B1폭출처", a.get("폭출처"))
    판단 = []                                                   # 판단칸민감도의 행(검사 · 척도 · 기저 · 구조판 · 프로젝트)
    if 지도 or 진단:
        if 지도:
            임지도 = 지도
        else:                                                # 동인 지도가 없으면 동인진단의 판단 칸(사본 — 진단 파일은 고치지 않는다)
            임지도 = {"노드": [{"노드": x.get("노드"), "근거강도": x["판정"].get("근거강도"),
                                "판단칸": copy.deepcopy(x["판정"].get("판단칸") or [])}
                               for x in (진단.get("항목") or []) if isinstance(x, dict) and isinstance(x.get("판정"), dict)]}
        try:                                                     # 판정 4회차 불편. 편입 해(동인진단 `편입해` 와 같은 잣대)
            _편 = importlib.import_module("동인진단").편입해(재료.get("A3")) if isinstance(재료.get("A3"), dict) \
                and _숫자(거친범위설정().get("비현금편입문턱")) else {}
        except Exception:                                        # noqa: BLE001
            _편 = {}
        _지, 판단 = 판단칸민감도(가정, 임지도, 시나리오, 문턱, 몇, F=F, 편입=_편)
    elif F:
        판단 = [행 for _칸, 행 in 프로젝트판단칸(가정, 시나리오, 기준주당, F)]
    진약 = 진단약표지(진단, 가정경로)                            # 판정 7회차 J7-2. 동인 지도가 옛 판이어도 동인진단의 약 표지를 읽는다
    판단번호 = {}
    견줌없음 = {}                                               # 정의 · 단위가 달라 견주지 않은 판단 칸(번호 → 행) — 그 줄은 다음 차례의 근거로 내려간다
    for 행 in 판단:
        번 = _번호꼴(행.get("번호"))
        if 행.get("견줌없음"):
            견줌없음.setdefault(번, 행)
        if 번.isdigit() and 행.get("민감도") is not None and 행.get("하주당") is not None and not 행.get("구조판") and not 행.get("독립"):
            판단번호.setdefault(번, 행)
        if 행.get("독립") and 번.isdigit():                   # 프로젝트 총액(예측 열 합의 판단 칸)이 그 줄의 손잡이를 대신한다
            후보.pop((번,), None)

    선언 = {}
    for h in ((가정.get("민감도") or {}).get("손잡이") or []):      # 이름으로 적은 손잡이({손잡이: 고점구간, 범위, 근거})도 대상으로 풀어 잇는다(S9R2 — 범위 문항의 답)
        if isinstance(h, dict) and (h.get("대상") or h.get("손잡이")):
            try:
                hh = 민.손잡이풀기(h, 가정)
            except Exception:                                    # noqa: BLE001
                continue
            if hh.get("대상"):
                선언.setdefault(_키(hh["대상"]), hh)

    # ── 줄마다 범위를 정하고 민다
    # S10-10 — 「지금」은 한 함수(`_지금값`)이고 범위의 자가 정한다: 예측 열의 자(판단 칸 · B1 · 엔진 자 실적 · 매출 근거 · 운영 동종 · 제약)면 예측 열 평균,
    #   영구 열의 자(RONIC · 영구 마진 관측)면 영구기간 열. g 규약 줄(영구 열 = g · 0)은 예측 열만 민다.
    # S9R2-N1 — 수준 물량 줄은 범위의 단위를 들고 다닌다: 수준 꼴 범위(판단 칸 · B1 수준 · `--축` 지정 · 선언 · 실적 열)는 옛 꼴(지금 = 그 줄의 수준 ·
    #   가산 · 배율), 연 증가율 꼴(매출 근거 · B1 연증가율 · 선언 누적)은 예측 연평균 증가율 · 누적으로 민다
    예측열목록 = list(민._예측누적년(가정)[0])
    표, 범위없음 = [], []
    쓴판단 = set()
    for 키, x in 후보.items():
        h, a = x["손잡이"], x["축"]
        첫 = 키[0]
        try:
            지금영구 = 민.적용값(가정, h, 시나리오, R0)
        except Exception:                                         # noqa: BLE001
            지금영구 = None
        if 첫 == "영구ROIC":
            지금영구 = R0["요약"].get("영구ROIC")
        elif 첫 in ("WACC.예측기간", "WACC.영구기간"):
            지금영구 = R0["요약"].get("예측기간WACC")
        열별 = len(키) == 1 and 첫 in (가정.get("가정") or {})
        지금예측 = _지금값(가정, 첫, 시나리오, "예측") if 열별 else 지금영구
        이름 = h.get("이름") or _이름(h["대상"], 줄이름)
        if h.get("이름") and all(("%s" % y).isdigit() for y in h["대상"]):
            이름 = "%s (%s)" % (h["이름"], _이름(h["대상"], 줄이름))
        if x.get("B1"):
            이름 = "%s (B1 축 「%s」)" % (_이름(h["대상"], 줄이름), " · ".join(b["이름"] for b in (x.get("B1들") or [x["B1"]])))
        if 첫 in 묶인:
            이름 += " · 묶음: 수율 A-%s(곱으로 민다)" % 묶인[첫]
        if 첫 in 같이:
            이름 += " · 묶음: 기말 판매량 A-%s(함께 민다)" % 같이[첫]
        # S9R2 — 매출 줄 · 매출 이름 손잡이의 근거(지금 값의 뜻 · 미는 꼴이 줄의 종류로 정해진다 — 증가율 줄은 예측 열 평균 · 예측 열만)
        매근 = (매출근거(가정, R0, 키, 재료, 시나리오, x.get("이름손잡이"))
              if (x.get("이름손잡이") in 매출근거이름 or (len(키) == 1 and (첫 in 증가율매출줄 or 첫 in 단가변동줄 or 첫 in 수준물량줄 or 첫 in 가동률줄)))
              else None)
        매밀기 = (매근 or {}).get("밀기")
        매지금 = (매근 or {}).get("지금")
        수준줄 = 첫 in 수준물량줄 and len(키) == 1
        지금 = 매지금 if 매지금 is not None else (지금예측 if 열별 else 지금영구)
        자 = ("누적" if 수준줄 else "예측") if 매지금 is not None else ("예측" if 열별 else ("한값" if 첫.isdigit() else "이름"))
        행 = {"대상": list(키), "이름": 이름, "방식": "가산", "종류": x["종류"], "지금": 지금, "비율": a.get("비율", False), "비고": [],
             "축아님": 축아님대상.get(첫), "안고르면": 지금}
        if x.get("B1"):
            행["B1"] = x["B1"]
            행["B1들"] = x.get("B1들") or [x["B1"]]
            자물 = [b["자리"]["까닭"] for b in 행["B1들"] if isinstance(b, dict) and b.get("자리") and not b["자리"].get("고른")]
            if 자물:                                              # 8차 결함 4. 자리 섞인 축의 계열을 못 가림. 범위를 대지 않고 묻는다
                행["자리물음"] = 자물[0]
        if x.get("이름손잡이"):
            행["이름손잡이"] = x["이름손잡이"]
        범, 출처, 판행, 단위 = None, None, None, None
        선언풀이 = None                                          # 결함 19 · 20 — 엔진 꼴로 푼 손잡이(선언 범위 · B1 환산)
        눈종 = None                                             # S10R2-N1 — 범위의 눈금 척도(출처가 적은 것 — 없으면 가정칸척도 · 값으로 가린다)
        # ① 판단 칸. 판정 3회차 R3. 범위가 한 점(한 해 값)인 칸은 근거 범위로 쓰지 않고 아래 차례(엔진 자 실적 등)로 물러선다
        if len(키) == 1 and 첫 in 판단번호 and 판단번호[첫].get("한점"):
            쓴판단.add(id(판단번호[첫]))
            행["비고"].append("판단 칸(%s) 범위 [%s, %s] 는 한 점(한 해 값)이라 근거 범위로 쓰지 않았다. 아래 차례(엔진 자 실적 등)로 물러선다" % (
                판단번호[첫].get("노드"), _짧게(min(판단번호[첫]["범위"])), _짧게(max(판단번호[첫]["범위"]))))
        elif len(키) == 1 and 첫 in 판단번호:
            판행 = 판단번호[첫]
            쓴판단.add(id(판행))
            행["칸id"] = 판행.get("칸id")
            if 판행.get("순위밖"):
                행["순위밖"] = True
                if 판행.get("순위밖까닭"):
                    행["순위밖까닭"] = 판행["순위밖까닭"]
            범 = tuple(판행["범위"]) if 판행.get("범위") else None
            출처 = _판단출처(판행)
            행["근거강도"] = 판행.get("근거강도")
            행["비고"] += list(판행.get("비고") or [])
            for k in ("범위확인", "범위밖", "기저모름", "한점범위"):
                if 판행.get(k):
                    행[k] = 판행[k]
            단위 = "연증가율" if 판행.get("척도") == "증가율" else "수준"
            눈종 = 판행.get("척도")
        elif len(키) == 1 and 첫 in 견줌없음:
            행["비고"].append("판단 칸(%s) 범위 [%s, %s] 는 정의가 달라 견주지 않음 — %s" % (
                견줌없음[첫].get("노드"), _짧게(견줌없음[첫]["범위"][0]), _짧게(견줌없음[첫]["범위"][1]), 견줌없음[첫]["견줌없음"]))
        # ② B1 · B2(범위의 값 그대로 — S9R2)
        if 범 is None and 키 in B1범위:
            lo1, hi1, 글 = B1범위[키][:3]
            범, 출처 = (lo1, hi1), 글
            단위 = B1범위[키][3] if len(B1범위[키]) > 3 else None
            눈종 = 단위
            if x.get("B1환산"):                                   # 2차 결함 20 — 연 변동률 축을 지수누적으로(엔진 같은 손잡이 · 같은 x)
                hb = x["B1환산"]
                선언풀이 = {"대상": list(키), "방식": hb.get("방식") or "수준이동", "열": list(hb.get("열") or 예측열목록), "범위기준점": hb["지금"],
                        "범위원꼴": hb.get("원꼴") or "B1 환산(연 변동률 · %s)" % (hb.get("환산꼴") or "수준이동")}
                단위 = None
        elif x.get("B1폭출처"):
            행["비고"].append(x["B1폭출처"])
        # ③ 사람이 준 폭 · 선언 손잡이의 범위 + 근거
        if 범 is None and x.get("지정폭"):
            기 = 지금영구 if 수준줄 else 지금
            if 기 is not None:
                if h.get("방식") == "배율":
                    범 = (기 * (1 + a["하"]), 기 * (1 + a["상"]))
                else:
                    범 = (기 + a["하"], 기 + a["상"])
                출처, 단위 = "--축 지정 폭(사람)", "수준"
        if 범 is None and 키 in 선언 and 선언[키].get("범위") and 선언[키].get("근거"):
            # 결함 19 — 범위꼴은 엔진 `민감도.범위풀기` 한 곳에서 푼다(지원하지 않는 꼴은 ValueError 로 멈춘다). 가산 · 배율 · 값 손잡이는
            # 엔진 표 Ⅲ 와 같은 손잡이 · 같은 x 로 민다. 누적(연 증가율) 손잡이는 옛 길(수준 물량 줄의 연평균 증가율 자)
            d = 민.범위풀기(가정, 선언[키], 시나리오, R0)
            if d.get("범위경고"):
                행["비고"].append(d["범위경고"])
            if d.get("범위절대") is not None and _숫자(d.get("범위기준점")):
                범, 선언풀이 = tuple(d["범위절대"]), d
                단위 = "수준" if 수준줄 else None
                눈종 = d.get("단위종류") or 단위
            elif d.get("방식") in ("수준이동", "지수누적") or (d.get("방식") == "누적" and not 수준줄):
                # 8차 결함(rough10 추가). 칸의 값으로 못 옮기는 선언 꼴(수준이동 · 지수누적 · 수준 줄 밖의 누적)은 범위를 x 그대로 두고
                # 선언한 방식 · 열을 지킨다. 가산 · 예측 열 모두로 바꾸면 한 번 옮길 수준이 해마다 쌓인다(712 수준이동 · 열 2H26E)
                범 = (float(d["범위"][0]), float(d["범위"][1]))
                선언풀이 = dict(d, 범위기준점=0.0, 범위원꼴="선언 손잡이 x(%s · 기준 0)" % d.get("방식"))
                단위, 눈종 = None, None
            else:
                단위 = "연증가율" if (d.get("방식") == "누적" or d.get("단위종류") == "연증가율") else ("수준" if 수준줄 else None)
                눈종 = d.get("단위종류") or 단위
                기 = (매지금 if 단위 == "연증가율" else 지금영구) if 수준줄 else 지금
                lo, hi = d["범위"]
                if 기 is not None:
                    범 = (기 + lo, 기 + hi)
            if 범 is not None:
                출처 = "선언 손잡이 범위(%s)" % ("%s" % d["근거"])[:60]
        # ④-0 통계 제안(2026-10-21 — `_raw/` 의 코호트 · 수축 · 국면 · 상태공간 · 계절추세 제안 근거범위, 파일이 있을 때만)
        if 범 is None and len(키) == 1 and 첫.isdigit():
            r, 글 = 통계범위(가정경로, 첫)
            if r:
                범, 출처, 단위 = r, 글, "수준"
        # ④ 엔진 자 실적
        if 범 is None and len(키) == 1 and 첫.isdigit():
            실 = _FY(_실적값들(가정, 첫, 시나리오))
            글 = "가정 줄의 실적 열"
            if len(실) < 최소실적해:
                실, 글 = 엔진자실적(가정, R0, 첫)
                if not 실 and 글 and 글.startswith("정의 다름"):
                    행["비고"].append(글)
            if 실 and len(실) >= 최소실적해:
                vs = list(실.values())
                범, 출처 = (min(vs), max(vs)), "%s %s~%s(%d해)" % (글, min(실), max(실), len(실))
                단위 = "수준"
                if 글 and 글.startswith("다른 자"):                   # 판정 4회차 O-N1. 범위는 싣되 순위 · 결합에서 뺀다(결합민감도 `뺄까닭` 이 까닭을 적는다)
                    행["순위밖"] = True
                    행["순위밖까닭"] = 글
                    행["비고"].append(글)
        # ④-b 매출 실적 · 이름 손잡이의 근거(S9R2 — 머리글 「매출 동인 · 이름 손잡이의 근거 범위」)
        if 범 is None and 매근 and 매근.get("범위"):
            범, 출처 = 매근["범위"], 매근["출처"]
            if 매근.get("약"):                                     # 9차 결함 11. 표본 적은 동종 값이 끝을 정한 범위(값 · 범위는 그대로, 순위를 내린다)
                행["범위약"] = 매근["약"]
            if 매근.get("표본약") is not None:                      # 판정 4회차 J1
                행["범위표본약"] = 매근["표본약"]
            if 재료.get("편입크기") and 행.get("이름손잡이") == "매출성장":
                행["편입크기"] = 재료["편입크기"]
                든 = [x for x in 재료["편입크기"] if isinstance(x, dict) and x.get("범위에듦")]
                if 든:                                             # 12차 한섬. 크기 모르는 편입 의심 해가 범위에 들었다(값 · 범위는 그대로)
                    출처 = "%s · 편입 의심 해가 범위에 듦 %s" % (출처, " · ".join(
                        "%d(크기 모름, 상한 %s)" % (x["해"], _퍼2(x["상한"])) for x in 든))
                    행["비고"] += [x["글"] for x in 든]
            단위 = "연증가율" if 수준줄 else 단위
            눈종 = 매근.get("눈금") or ("연증가율" if 수준줄 else None)
            if 매근.get("변화점곁"):                               # 2026-12-01. 변화점 후보를 받아들인 범위를 곁에(순위 · 문항은 위 범위로 선다)
                행["변화점곁"] = 매근["변화점곁"]
                행["비고"].append(매근["변화점곁"]["글"])
        elif 범 is None and 매근 and 매근.get("까닭"):
            행["비고"].append("근거 재료 없음 — %s" % 매근["까닭"])
            if 매근.get("변화점곁"):
                행["변화점곁"] = 매근["변화점곁"]
                행["비고"].append(매근["변화점곁"]["글"])
        # ⑤ 관측
        if 범 is None and len(키) == 1:
            r, 글 = _관측범위(가정, 첫)
            if r:
                범, 출처 = r, 글
                if 첫 in ("213", "영구이익률가감"):
                    자 = "영구"
                    if 글.startswith("관측.성숙동종"):                    # 12차 코웨이 M3. 성숙 동종만으로 선 영구 이익률 범위(값 · 범위는 그대로)
                        약, 병기 = _성숙동종약(가정, 가정경로, r[0], r[1])
                        if 병기:
                            출처 = "%s · %s" % (출처, 병기)
                        if 약:
                            행["범위약"] = 약
                            행["비고"].append("범위 약: " + 약)
        # ⑥ 외부 제약
        if 범 is None and len(키) == 1 and 첫.isdigit() and 지금 is not None:
            r, 글 = _제약범위(가정, 첫, 지금)
            if r:
                범, 출처 = r, 글
        # ⑦ RONIC — 우위 소멸 끝 = 영구 WACC
        if 범 is None and 첫 == "영구ROIC" and _숫자(지금) and _숫자(영구WACC):
            if 지금 > 영구WACC + 1e-6:
                범, 출처 = (영구WACC, 지금), "우위가 사라지는 끝 = 영구기간 WACC ~ 지금 값"
                자 = "영구"
            else:
                행["비고"].append("RONIC = 영구기간 WACC(219 비움 = 초과수익 0) — 영구성장률은 값을 움직이지 않는다")
        # 「지금」과 미는 꼴을 범위의 자 · 단위로 정한다
        밀기 = 매밀기
        if 선언풀이 is not None:                                  # 결함 19 — 선언 범위(엔진 꼴로 푼 것)는 엔진의 기준점 · 손잡이 그대로
            지금, 밀기, 자 = 선언풀이["범위기준점"], None, ("예측" if 열별 else ("한값" if 첫.isdigit() else "이름"))
        elif 수준줄 and 범 is not None and 단위 != "연증가율":
            if 단위 == "수준" and 지금영구 is not None:            # S9R2-N1 — 수준 꼴 범위는 옛 꼴로 민다(사람이 준 폭의 뜻을 바꾸지 않는다)
                지금, 밀기, 자 = 지금영구, None, "영구"
            else:
                행["비고"].append("범위의 단위가 수준 줄과 맞지 않는다(수준도 연 증가율도 아니다) — 범위 없음으로 내린다(S9R2-N1)")
                범, 출처 = None, None
        elif 수준줄 and 범 is not None and 매지금 is None:
            행["비고"].append("연 증가율 꼴 범위인데 예측 열 판매량이 둘 미만이라 연평균 증가율(지금)을 낼 수 없다 — 범위 없음으로 내린다")
            범, 출처 = None, None
        elif 자 == "영구" and 열별 and 매지금 is None:
            지금 = 지금영구
        if 범 is not None and 밀기 is None and 열별 and 자 == "예측" and _g규약줄(첫):
            밀기 = {"방식": "가산", "열": list(예측열목록)}                 # S10-10 — g 규약 줄은 예측 열만(영구 열의 성장은 g)
        행["지금"], 행["안고르면"], 행["지금자"] = 지금, 지금, 자
        행["범위출처"] = 출처
        if len(키) == 1 and 첫.isdigit():                       # 2026-10-23 밤 W8 — 같은 집단 80% 띠 · 사후대조 보정 q(참고 — 범위 차례 밖)
            띠글, 띠값 = 같은집단띠(가정경로, 첫)
            if 띠글:
                행["같은집단띠"] = 띠값
                행["비고"].append(띠글)
        if 범 is None or 지금 is None:
            # 범위 없음 — 참고 값(엔진 기본 폭) · 순위 밖. 참고 폭도 정의역을 지킨다(가동률 1.0 을 1.1 로 밀지 않는다)
            행["범위출처"] = 참고폭글
            hr = h
            하, 상 = a["하"], a["상"]
            참밀기 = 매밀기 if 매밀기 else 밀기
            if 수준줄 and 매지금 is not None:
                지금 = 매지금
                행["지금"], 행["안고르면"], 행["지금자"] = 지금, 지금, "누적"
            if 참밀기 and 참밀기.get("방식") in ("가산", "누적") and (참밀기.get("열") or 참밀기.get("대상")):
                hr = _민손잡이(h, 참밀기)                         # 증가율 줄은 예측 열만(영구 성장은 g) · 수준 물량 줄은 연 증가율 ±가산폭
                if h.get("방식", "가산") != hr["방식"]:            # 폭의 단위가 바뀐 손잡이(수준 줄 배율 → 누적)만 가산폭 — 선언 · 지정 폭은 그대로
                    하, 상 = -abs(가산폭), abs(가산폭)
            하, 상 = _참고정의역(첫, hr, 하, 상, 지금, 가정, 시나리오, 행)
            행["손잡이"] = {k: hr[k] for k in ("대상", "방식", "열") if hr.get(k) is not None}
            행["손잡이방식"] = hr.get("방식", "가산")
            try:
                행["하주당"], _ = 한판(가정, hr, 하, 시나리오)
                행["상주당"], _ = 한판(가정, hr, 상, 시나리오)
                행["참고폭"] = _폭말({"방식": hr.get("방식", "가산"), "하오프셋": 하, "상오프셋": 상, "비율": a.get("비율") or hr.get("방식") == "누적"})
                if _숫자(지금):
                    끝 = (lambda v: 지금 * (1 + v)) if hr.get("방식") == "배율" else (lambda v: 지금 + v)
                    행["참고범위"] = [끝(하), 끝(상)]
            except Exception as e:                                # noqa: BLE001
                행["비고"].append("계산 불가: %s" % ("%s" % e)[:80])
            _변화(행, 기준주당)
            범위없음.append(행)
            continue
        # 판정 7회차 J7-2. 판단 칸 · 엔진 자 실적으로 선 범위에 근거 약 표지(동인진단 판단칸의 사용권 상각 빠짐)를 단다.
        # 범위약은 아래 순위 차례에서 근거약 · 순위 내림, 결합민감도는 범위 밖 경보 대신 범위 물음으로 내린다
        if len(키) == 1 and ((판행 is not None and 출처 == _판단출처(판행)) or ("%s" % (출처 or "")).startswith("엔진 자 실적")):
            약표 = list((판행 or {}).get("약표지") or []) or list(진약.get(첫) or [])
            if 약표:
                행["약표지"] = 약표
                행["범위약"] = " · ".join(x for x in (행.get("범위약"), 약표지글(약표)) if x)
        lo, hi = min(범), max(범)
        척 = 가정칸척도(첫) if 첫.isdigit() else None
        lo, hi, 역비고 = _정의역(첫, 척, lo, hi, 지금, 가정, 시나리오)
        행["비고"] += 역비고
        행["범위"] = [lo, hi]
        행["위치"] = ((지금 - lo) / (hi - lo)) if hi > lo else None
        근폭 = 거친범위설정().get("한점근접폭")
        if _숫자(근폭) and hi > lo and not 행.get("한점범위") and (hi - lo) / max(abs(lo), abs(hi), 1e-12) < 근폭:
            # 판정 7회차 E6-2. 양 끝이 거의 같은 범위(한 점에 가까움)는 정상 수준의 폭이 아니다. 표지와 까닭만 단다(값 · 순위는 그대로)
            행["한점범위"] = True
            행["한점범위까닭"] = "범위 [%s, %s] 의 폭이 끝 값의 %.2f%%(판단값 `거친범위.한점근접폭` %.2f%% 미만)라 한 점에 가깝다. 정상 수준의 폭이 아니다" % (
                _짧게(lo), _짧게(hi), (hi - lo) / max(abs(lo), abs(hi), 1e-12) * 100, 근폭 * 100)
            행["비고"].append("한 점 범위. %s" % 행["한점범위까닭"])
        if not 범위안(지금, lo, hi, 눈종 or 척):                    # S10R1-N4 — 허용폭은 `범위끝허용` 하나(범위 폭 5% · 소수 눈금만 표시 4자리 — S10R2-N1)
            행["범위밖"] = True
            _차 = (지금 - hi) if 지금 > hi else (지금 - lo)
            _원 = 원가율글(첫, _차, _실적영업이익률(가정)) if 첫.isdigit() else ""
            행["비고"].append("지금 값이 근거 범위 밖 — 저자 가정이 근거를 벗어났다(가장 물어야 할 칸 — 결정 3)%s" % ((" · 끝에서 " + _원) if _원 else ""))
            if 행.get("범위표본약") is not None:                    # 판정 4회차 J1. 이동 평균이 적어 범위 자체가 약하다. 저자 가정을 탓하지 않고 범위를 묻는다
                행["범위밖약"] = True
                행["비고"][-1] = ("지금 값이 근거 범위 밖이다. 다만 범위의 자기 실적 몫이 3년 이동 평균 %d개(한 구간)라 근거가 약하다. "
                                "저자 가정이 근거를 벗어났다고 보지 않는다. 이 범위가 예측 증가율을 대표하는지부터 묻는다%s"
                                % (행["범위표본약"], (" · 끝에서 " + _원) if _원 else ""))
            if ("%s" % (출처 or "")).startswith("엔진 자 실적") and not any(t["표지"] == "원천어긋남" for t in 행.get("약표지") or []):
                어 = 원천어긋남줄(가정, R0, 첫, 시나리오, 재료.get("A3"))       # 판정 7회차 H7-4. 엔진 자 실적이 옛 가정 원천으로 선 범위인가(스스로 보는 표지)
                if 어:
                    t = {"표지": "원천어긋남", "줄": 어, "까닭": 원천어긋남글(어, "거친 바퀴가 가정 원천과 동인원천을 견줌")}
                    행["약표지"] = list(행.get("약표지") or []) + [t]
                    행["범위약"] = ("%s · %s" % (행["범위약"], t["까닭"])) if ("%s" % (행.get("범위약") or "")).startswith("범위 근거 약. ") \
                        else " · ".join(x for x in (행.get("범위약"), 약표지글([t])) if x)
            if 행.get("약표지"):                                    # 판정 7회차 J7-2. 범위의 자가 엔진 자와 다르다는 표지. 저자 가정을 탓하지 않고 범위를 묻는다
                행["범위밖약"] = True
                행["비고"][-1] = ("지금 값이 근거 범위 밖이다. 다만 %s. 저자 가정이 근거를 벗어났다고 보지 않는다. 범위를 엔진이 읽는 자로 다시 잰 뒤 견준다%s"
                                % (" · ".join(x["까닭"] for x in 행["약표지"]), (" · 끝에서 " + _원) if _원 else ""))
            if 첫 == "156":                                       # 8차 결함 16. 자가 다를 수 있다(엔진 자로 다시 센 실적)
                자글 = 상각률자대조(가정, R0, 지금, (lo, hi))
                if 자글:
                    행["자대조"] = 자글
                    if 자글 not in 행["비고"]:
                        행["비고"].append(자글)
            if 키 in B1범위 and 범 == B1범위[키][:2]:          # 결함 34. B1 축 범위가 가정 줄과 다른 정의(시간 기준 대 물량 기준)면 범위 밖이 아니다
                행["비고"].append("B1 축 범위가 이 줄과 다른 정의로 잰 수이면 `거친바퀴.py 가정.json --정의다름 \"축 이름=까닭\"` 으로 축배선 줄에 적는다"
                                "(정의 다름 목록으로 내린다)")
        elif 행.get("범위밖") and 판행 is not None:
            행.pop("범위밖", None)                                  # S10-10 — 판단 칸이 옛 「지금」(첫 열)으로 단 범위 밖은 한 표의 「지금」으로 다시 본다
        행["하오프셋"], 행["상오프셋"], 행["폭출처"] = lo - 지금, hi - 지금, 출처      # 옛 꼴(옛 판이 읽던 이름)
        hh = _민손잡이(h, 밀기)                                # S9R2 — 미는 꼴(가산 · 배율 · 누적 · 예측 열만)이 줄의 종류로 정해진다
        if hh["방식"] in ("지수누적", "수준이동") and 선언풀이 is None:  # 3차 결함 1 — 결합 민감도가 오프셋을 x 로 민다(끝 − 지금 이 아니라 그 방식의 x)
            행["하오프셋"], 행["상오프셋"] = _오프셋(hh["방식"], lo, 지금), _오프셋(hh["방식"], hi, 지금)
            행["환산꼴"] = (매근 or {}).get("환산꼴")
        if 선언풀이 is not None:                                 # 결함 19 — 엔진 표 Ⅲ 와 같은 손잡이 · 같은 x(오프셋은 그 방식의 x — 결합 민감도가 그대로 민다)
            hh = {k: 선언풀이[k] for k in ("대상", "방식", "열", "이름") if 선언풀이.get(k) is not None}
            행["하오프셋"] = 민.절대에서(hh["방식"], lo, 지금)
            행["상오프셋"] = 민.절대에서(hh["방식"], hi, 지금)
            행["범위원꼴"] = 선언풀이.get("범위원꼴")
        행["손잡이"] = {k: hh[k] for k in ("대상", "방식", "열") if hh.get(k) is not None}
        행["손잡이방식"] = hh["방식"]
        if 행.get("범위밖") and 행.get("비율") and _숫자(지금) and 출처 and 선언풀이 is None and hh["방식"] == "가산":
            # 10차 결함 14. 범위가 지금 값을 감싸지 않으면 14번의 가감(지금 대비)과 범위 끝(값)이 다른 수로 읽힌다. 둘을 잇는 글을 붙인다
            행["범위출처"] = 행["폭출처"] = "%s · %s %.2f%% 대비 %+.2f%%p ~ %+.2f%%p(범위가 지금 값을 감싸지 않음)" % (
                출처, "지금(예측 열 평균)" if 행.get("지금자") == "예측" else "지금", 지금 * 100, (lo - 지금) * 100, (hi - 지금) * 100)
        if 선언풀이 is not None:
            for 라벨, x in (("하주당", 행["하오프셋"]), ("상주당", 행["상오프셋"])):
                try:
                    행[라벨], _ = 한판(가정, hh, x, 시나리오)
                except Exception as e:                            # noqa: BLE001
                    행[라벨] = None
                    행["비고"].append("%s 계산 불가: %s" % (라벨[:1], ("%s" % e)[:80]))
        elif 판행 is not None and 판행.get("범위") and [lo, hi] == sorted(판행["범위"]) and 판행.get("하주당") is not None \
                and (밀기 is None or 밀기.get("열") == list(예측열목록)) and 판행.get("지금") == 지금:
            행["하주당"], 행["상주당"] = 판행["하주당"], 판행["상주당"]
        else:
            for 라벨, 끝 in (("하주당", lo), ("상주당", hi)):
                try:
                    행[라벨], _ = 한판(가정, hh, _오프셋(hh["방식"], 끝, 지금), 시나리오)
                except Exception as e:                            # noqa: BLE001
                    행[라벨] = None
                    행["비고"].append("%s 계산 불가: %s" % (라벨[:1], ("%s" % e)[:80]))
        _변화(행, 기준주당)
        if 행.get("순위밖") and 판행 is not None and 판행.get("기저") == "다른자" and len(키) == 1 and 첫.isdigit():
            _엔진자다시(행, 가정, R0, 첫, 시나리오, 지금, hh, 선언풀이, 기준주당)
            # 판정8 K8-2. 다른 자 범위 밖은 저자 가정이 근거를 벗어났다는 뜻이 아니다. 「가장 물어야 할 칸」 비고를 다른 자 글로 바꾼다
            행["비고"] = [("지금 값이 판단 칸 범위 밖이다. 다만 그 범위는 다른 자로 잰 값이라 저자 가정이 근거를 벗어났다고 보지 않는다"
                         "(엔진 자로 다시 잰 범위로 견준다)") if "가장 물어야 할 칸" in x else x for x in 행["비고"]]
        표.append(행)
    # 후보에 없는 판단 칸(구조 판 · 프로젝트 · 가정에 없는 번호)은 그대로 한 줄
    for 판행 in 판단:
        if id(판행) in 쓴판단 or 판행.get("민감도") is None:
            continue
        번 = _번호꼴(판행.get("번호"))
        if 번.isdigit() and 판행.get("하주당") is not None and not 판행.get("구조판") and (번,) in 후보:
            continue
        행 = {"대상": [번], "이름": "%s (판단 칸 %s)" % (판행.get("이름") or 번, 판행.get("노드")), "방식": "가산", "종류": "판단칸",
             "지금": 판행.get("지금"), "범위": 판행.get("범위"), "범위출처": _판단출처(판행),
             "근거강도": 판행.get("근거강도"), "비고": list(판행.get("비고") or []), "하주당": 판행.get("하주당"), "상주당": 판행.get("상주당"),
             "최대변화": 판행.get("민감도"), "안고르면": 판행.get("지금"), "칸id": 판행.get("칸id"),
             "손잡이방식": 판행.get("손잡이방식", "가산")}
        for k in ("순위밖", "순위밖까닭", "범위확인", "범위밖", "기저모름", "한점범위"):
            if 판행.get(k):
                행[k] = 판행[k]
        표7 = list(판행.get("약표지") or []) or list(진약.get(번) or [])       # 판정 7회차 J7-2
        if 표7:
            행["약표지"], 행["범위약"] = 표7, 약표지글(표7)
        if 행["하주당"] is not None:
            _변화(행, 기준주당)
        if _숫자(행["지금"]) and isinstance(행["범위"], (list, tuple)) and len(행["범위"]) == 2 and max(행["범위"]) > min(행["범위"]):
            행["위치"] = (행["지금"] - min(행["범위"])) / (max(행["범위"]) - min(행["범위"]))
        표.append(행)

    # ── S9R2-N3 — 매출성장과 구분 줄(물량 · 판가)은 같은 매출 이야기다: 구분 줄에 근거 범위가 서면 매출성장은 「분해의 합」(축 아님),
    #    안 서면 구분 줄이 매출성장의 분해 칸(범위 문항에서 뺀다). 결정 3 은 이야기 하나에 한 문항이다
    매줄 = [r for r in 표 + 범위없음 if r.get("이름손잡이") == "매출성장"]
    구줄 = [r for r in 표 + 범위없음 if len(r.get("대상") or []) == 1 and ("%s" % r["대상"][0]) in set(증가율매출줄) | set(단가변동줄) | set(수준물량줄)]
    if 매줄 and 구줄:
        if any(r in 표 for r in 구줄):
            for r in 매줄:
                r["축아님"] = "분해의 합 — 구분 줄(물량 · 판가)이 근거 범위를 가졌다(같은 매출 이야기는 구분 줄로 묻는다 — S9R2-N3)"
        else:
            for r in 구줄:
                r["분해칸"] = True
                r["비고"].append("매출성장의 분해 칸 — 같은 매출 이야기는 매출성장 한 문항으로 묻는다(S9R2-N3)")

    # ── 순위 · 결정 3(한 번) · 쏠림
    # 9차 결함 11. 출처가 약한 범위(표본 적은 동종이 끝 · 기저 모름)는 순위를 내린다(번호는 달되 근거가 선 줄 뒤에, 문항 후보 밖)
    for r in 표:
        내림 = [x for x in (r.get("범위약"), ("범위가 한 점(한 해 값)" if r.get("한점범위") else "범위의 기저 모름(엔진이 읽는 자인지 모른다)")
                            if r.get("기저모름") else None) if x]
        if 내림:                                                       # 판정 5회차 J5-1 · S5-1. 근거가 약한 까닭 글(결합 · 자체검사 · 넘긴 몫이 읽는다)
            r["근거약"] = " · ".join(내림)
            if r.get("범위밖"):
                r["범위밖약"] = True
        if 내림 and not r.get("순위밖"):
            r["순위내림"] = 내림
            r["비고"].append("순위 내림: %s" % " · ".join(내림))
    표.sort(key=lambda r: (1 if r.get("순위밖") else 0, 1 if r.get("순위내림") else 0, -(r["최대변화"] if r.get("최대변화") is not None else -1)))
    범위없음.sort(key=lambda r: -(r["최대변화"] if r.get("최대변화") is not None else -1))
    후보순 = [r for r in 표 if r.get("최대변화") is not None and not r.get("순위밖") and not r.get("축아님") and not r.get("순위내림")
           and (r["종류"] != "판단칸" or r.get("근거강도") == "추정")
           and not (r.get("근거강도") and r.get("근거강도") != "추정" and r["범위출처"].startswith("판단 칸") and not r.get("B1"))]
    k = 0
    for r in 표:                                                     # S10-19 — 순위 밖(척도 · 기저 오류) 줄은 번호를 달지 않는다(읽는 사람이 1위로 읽는다)
        if r.get("순위밖"):
            r["순위"] = None
        else:
            k += 1
            r["순위"] = k
        r["문항"] = False
        r["민감도"] = r.get("최대변화")
    for k, r in enumerate(후보순, start=1):
        if k <= 몇 and r["최대변화"] >= 문턱:
            r["문항"] = True
            r["문항재료"] = 문항재료(r, 기준주당)
            r["문항문장"] = 문항문장(dict(r, 폭출처=r.get("범위출처") or ""))
            if r.get("범위밖"):
                r["문항문장"] = "지금 값이 실적 범위 밖 — 저자 가정이 실적을 벗어난 칸이다 · " + r["문항문장"]
            if r.get("범위밖") and r.get("자대조"):
                r["문항문장"] += " · " + r["자대조"]
    # 9차 결함 11. 기저 모름 범위는 값 문항 대신 범위의 자를 묻는다(민감도 상위 몇 · 문턱 이상만. 기저 모름 사이의 차례)
    기저순 = sorted([r for r in 표 if r.get("기저모름") and r.get("순위내림") and r.get("최대변화") is not None and not r.get("축아님")],
                 key=lambda r: -r["최대변화"])
    for k, r in enumerate(기저순, start=1):
        if k <= 몇 and r["최대변화"] >= 문턱:
            r["범위문항"] = True
            m = 문항재료(r, 기준주당)
            m["종류"] = "범위"
            m["뼈대"]["원인"] = "%s 의 범위 [%s, %s](%s)는 기저가 「모름」 이다. 엔진이 이 칸을 읽는 자 위에서 잰 범위인지 모른다. 끝으로 밀면 주당가치가 %s 움직인다" % (
                r.get("이름"), _짧게(min(r["범위"])), _짧게(max(r["범위"])), r.get("범위출처") or "-", _퍼(r.get("최대변화")))
            if r.get("한점범위"):                                     # 11차 오뚜기 Q1. 한 해 값은 자가 아니라 표본이 문제다
                m["뼈대"]["원인"] = "%s 의 범위 [%s, %s](%s)는 양 끝이 같은 한 점이다. 정상 수준의 폭이 아니다. 그 값으로 밀면 주당가치가 %s 움직인다" % (
                    r.get("이름"), _짧게(min(r["범위"])), _짧게(max(r["범위"])), r.get("범위출처") or "-", _퍼(r.get("최대변화")))
            m["뼈대"]["문제여부"] = "자가 다른 범위는 값의 불확실성이 아니라 정의의 차이를 잰다. 순위를 내렸다. 엔진 자 위의 범위(또는 범위의 자)를 정하면 다음 바퀴에서 순위에 든다"
            r["문항재료"] = m
            r["문항문장"] = ("범위를 묻는다(한 점 범위). " if r.get("한점범위") else "범위의 자를 묻는다(기저 모름). ") + m["뼈대"]["원인"]
    for r in 표:
        if r.get("축아님"):
            r["비고"].append("축 아님 — 민감도로 본다(%s)" % r["축아님"])
    쏠림 = 쏠림판정(표)
    # 판단 칸(지도) — 한 표의 결정을 칸에 되적는다(민감도 · 문항 — 결정 3 은 한 번)
    if 지도 is not None:
        줄칸 = {r.get("칸id"): r for r in 표 if r.get("칸id") is not None}
        for 노드, 칸 in _판단칸모음(지도, None):
            r = 줄칸.get(id(칸))
            칸["문항"] = bool(r and r.get("문항"))
            if r is not None:
                칸["민감도"] = r.get("최대변화")
    for r in 표 + 범위없음:
        r.pop("칸id", None)
    for 행 in 판단:
        행.pop("칸id", None)
    범위없음무거운 = [r for r in 범위없음 if (r.get("최대변화") or 0) >= 문턱 and not r.get("축아님") and not r.get("분해칸")]
    # S9R1-N1 ④ — 범위 없이 참고 폭으로도 ±5% 넘는 손잡이(상위 몇 개)는 범위 자체를 묻는다(결정 3 이 「근거 범위가 없어 묻지 않음」으로 끝나지 않게)
    for r in 범위없음:
        r["범위문항"] = False
    for r in 범위없음무거운[:몇]:
        r["범위문항"] = True
        r["문항재료"] = 범위문항재료(r, 기준주당)
    B1빈 = sorted({(b or {}).get("이름") for r in 표 + 범위없음 for b in (r.get("B1들") or [])
                  if isinstance(b, dict) and not b.get("근거범위") and not ((b.get("B2보강") or {}).get("근거범위")) and not b.get("자리")} - {None})
    축자리목록 = [(a.get("B1") or {}).get("자리") for a in B1축 if (a.get("B1") or {}).get("자리")]
    # S10R1-N1 — 반기 · 분기 기준일 회차에서 누계 실적이 연간 기준을 넘었거나(잔여 열 매출 ≤ 0) 연환산비가 0.5~2.0 밖이면
    # 「잔여 기간 매출을 어떻게 잡나」(전년 동기 · 누계 연장 · 금액)를 순위와 따로 묻는다 — 값을 무의미하게 하는 자리라 문턱(상위 3 · ±5%)을 타지 않는다
    try:
        import 잔여기간 as _잔                                   # noqa: PLC0415
        잔여문항 = _잔.문항(가정, 가정경로, {시나리오: R0}, 기준주당)
    except Exception as e:                                   # noqa: BLE001
        잔여문항 = {"이름": "잔여 기간 열 — 셈 못 함", "까닭": "%s: %s" % (type(e).__name__, e), "선택지": []}
    return {"시나리오": 시나리오, "기준주당": 기준주당, "잣대": "근거 범위 양 끝(한 표 · S9-01)", "잔여기간문항": 잔여문항,
            "범위문항": [r["이름"] for r in 범위없음 + 표 if r.get("범위문항")], "B1근거범위없음": B1빈,
            "순위내림": [{"이름": r["이름"], "순위": r.get("순위"), "까닭": r["순위내림"]} for r in 표 if r.get("순위내림")],
            "영구이익기준": ((가정.get("구조") or {}).get("영구가치") or {}).get("영구이익기준", "입력"),
            "영구기간영업이익률": R0["요약"].get("영구기간영업이익률"), "예측기간WACC": R0["요약"].get("예측기간WACC"),
            "표": 표, "범위없음": 범위없음, "범위없음무거운": [r["이름"] for r in 범위없음무거운],
            "문항": [r["이름"] for r in 표 if r.get("문항")], "쏠림": 쏠림, "판단칸": 판단,
            "견줌없음": [{"노드": 행.get("노드"), "번호": 행.get("번호"), "이름": _이름([행.get("번호")], 줄이름), "지금": 행.get("지금"),
                      "범위": 행.get("범위"), "까닭": 행.get("견줌없음")} for 행 in 판단 if 행.get("견줌없음")] + B1견줌,
            "B1축_미배선": [x for x in 미배선 if x.get("국면") != "B2"], "B2축_미배선": [x for x in 미배선 if x.get("국면") == "B2"],
            "축자리": 축자리목록, "자리물음": [x for x in 축자리목록 if not x.get("고른")],
            "축겹침": 축겹침(웹조사, 배선, 가정) if 웹조사 else [],     # 12차 코웨이 Q16. 원화 환산 축과 환율 축의 겹침(물음 재료)
            "편입크기": (재료 or {}).get("편입크기") or []}             # 판정 4회차 J1. 매출 증가율 근거에서 편입으로 뺀 해의 크기(넘긴 몫 물음 재료)


def _참고정의역(첫, h, 하, 상, 지금, 가정, 시나리오, 행):
    """범위 없음 줄의 참고 폭 — 율 줄 정의역을 지킨다(상한 1 · 가동률 × 수율 ≤ 1). → (하, 상) 오프셋(손잡이 방식대로)."""
    if not ("%s" % 첫).isdigit() or not _숫자(지금) or 지금 == 0:
        return 하, 상
    방식 = h.get("방식", "가산")
    끝 = (lambda x: 지금 * (1 + x)) if 방식 == "배율" else (lambda x: 지금 + x)
    lo, hi = sorted((끝(하), 끝(상)))
    lo2, hi2, 비고 = _정의역("%s" % 첫, 가정칸척도(첫), lo, hi, 지금, 가정, 시나리오)
    if (lo2, hi2) == (lo, hi):
        return 하, 상
    행["비고"] += 비고
    되 = (lambda v: v / 지금 - 1) if 방식 == "배율" else (lambda v: v - 지금)
    return 되(lo2), 되(hi2)


def _변화(행, 기준주당):
    for 라벨 in ("하", "상"):
        v = 행.get(라벨 + "주당")
        행[라벨] = v
        행[라벨 + "변화"] = ((v - 기준주당) / abs(기준주당)) if (_숫자(v) and 기준주당) else None
    변 = [abs(행[k]) for k in ("하변화", "상변화") if 행.get(k) is not None]
    행["최대변화"] = max(변) if 변 else None
    if 행["최대변화"] == 0 and not 행["비고"]:
        행["비고"].append("주당 불변 — 이 판의 계산이 안 읽는 줄(그 줄을 쓰지 않는 구조) · 다른 가정이 막고 있는지 본다")
    # 유리쪽 위치 — 값을 올리는 쪽 끝을 1 로(0 = 가장 보수적 끝)
    p = 행.get("위치")
    if p is not None and _숫자(행.get("하주당")) and _숫자(행.get("상주당")) and 행["하주당"] != 행["상주당"]:
        행["유리쪽위치"] = p if 행["상주당"] > 행["하주당"] else 1 - p


def 쏠림판정(표, 끝=0.25, 최소=3):
    """순위 줄(축 아님 · 순위 밖 빼고) 셋 이상이 모두 같은 쪽 끝(유리쪽위치 ≥ 75% 또는 ≤ 25%)이면 습관 신호."""
    p = [r.get("유리쪽위치") for r in 표 if r.get("유리쪽위치") is not None and not r.get("축아님") and not r.get("순위밖")]
    if len(p) < 최소:
        return {"신호": None, "수": len(p), "글": "위치를 잴 줄이 %d개 — 쏠림을 판정하지 않는다(셋 이상)" % len(p)}
    if all(x >= 1 - 끝 for x in p):
        return {"신호": "낙관 쪽 끝", "수": len(p), "글": "근거 범위가 있는 줄 %d개가 모두 값을 올리는 쪽 끝(상위 25%%)에 있다 — 판단이 아니라 습관이다" % len(p)}
    if all(x <= 끝 for x in p):
        return {"신호": "보수 쪽 끝", "수": len(p), "글": "근거 범위가 있는 줄 %d개가 모두 값을 낮추는 쪽 끝(하위 25%%)에 있다 — 판단이 아니라 습관이다" % len(p)}
    return {"신호": None, "수": len(p), "글": "쏠림 없음 — %d줄의 위치가 갈린다" % len(p)}


def 축신뢰도약(r):
    """7차 결함 28. 문항 줄이 기댄 B1 축(B1 · B1들) 가운데 신뢰도 「약」 인 축 이름들. 멈춤 문항에 「근거 약」 을 싣는다."""
    b들 = [r.get("B1")] + list(r.get("B1들") or [])
    return sorted({("%s" % (b.get("이름") or "")).strip() for b in b들 if isinstance(b, dict) and b.get("신뢰도") == "약"} - {""})


def 문항재료(r, 기준주당):
    """S9-10 — 멈춤 문항의 네 요소 뼈대(집대성 3-1: ① 원인 ② 문제 여부 ③ 선택지마다 값 ④ 안 고르면)와 선택지 값."""
    lo, hi = (r.get("범위") or [None, None])[:2]
    약 = 축신뢰도약(r)
    약글 = ("근거 약(B1 축 %s 신뢰도 약). 범위를 넓게 묻고 B2 보강(CP2)을 이 문항에 묶는다. " % " · ".join("「%s」" % x for x in 약)) if 약 else ""
    선택지 = [{"이름": "잠정 값", "값": r.get("지금"), "주당": 기준주당},
            {"이름": "범위 아래 끝", "값": lo, "주당": r.get("하주당")},
            {"이름": "범위 위 끝", "값": hi, "주당": r.get("상주당")}]
    낸 = {"대상": r.get("대상"), "잠정값": r.get("지금"), "지금자": r.get("지금자"), "지금자글": 지금자글(r.get("지금자")),
            "범위": r.get("범위"), "범위출처": r.get("범위출처"), "답틀": 답틀(r), "근거약": 약 or None,
            "선택지": 선택지, "안고르면": "답이 없으면 잠정 값 %s 로 간다(주당 %s)" % (_짧게(r.get("지금")) if r.get("지금") is not None else "-", _원(기준주당)),
            "뼈대": {"원인": "%s 가 근거 범위 [%s, %s](%s) 안에서 어디에 서느냐가 주당가치를 %s 움직인다" % (
                        r.get("이름"), _짧게(lo), _짧게(hi), r.get("범위출처") or "-", _퍼(r.get("최대변화"))),
                    "문제여부": ("지금 값이 범위 밖이다 — 저자 가정이 근거를 벗어났다" if r.get("범위밖") else
                             "범위 안의 판단 — 근거가 한 값을 정하지 않는다(근거 강도 %s)" % (r.get("근거강도") or "-")),
                    "선택지값": "아래 끝 %s → 주당 %s · 위 끝 %s → 주당 %s" % (_짧게(lo), _원(r.get("하주당")), _짧게(hi), _원(r.get("상주당"))),
                    "안고르면": "답이 없으면 잠정 값으로 간다 — 그 칸의 근거 첫 칸을 `[기본값]` 으로 시작한다(넘긴 몫 장부가 사람 확인 대기로 센다)"}}
    낸["뼈대"]["문제여부"] = 약글 + 낸["뼈대"]["문제여부"]
    return 낸


def 시나리오값민감도(가정, 시나리오="기준", 문턱=0.05):
    """S9-14 · 집대성 4단계 — 「한 묶음씩 그 줄의 비관 · 낙관 값으로 뒤집어」 주당가치가 몇 % 움직이나(나머지는 기준 그대로).
    묶음은 이야기 묶음(엔진 `민감도.이야기묶음` — 매출 물량 · 단가 · 능력 · 원가 · 인건비 · 투자 · 운전자본 · 법인세 · 영구 · 할인).
    ±문턱 안 묶음은 「축에서 뺀다」. → [{묶음, 줄, 비관변화, 낙관변화, 최대, 판정}]"""
    가정 = copy.deepcopy(가정)
    R0 = _조용히(계.계산, 가정, 시나리오)
    기준주당 = R0["요약"]["주당가치"]
    묶음들 = 민.시나리오갈림(가정)
    낸 = []
    for 묶, 줄들 in sorted(묶음들.items()):
        한 = {"묶음": 묶, "줄": sorted(줄들, key=lambda x: (len(x), x))}
        for 쪽 in ("비관", "낙관"):
            try:
                a = 민.시나리오값덮기(가정, 줄들, 쪽, 시나리오)
                v = _조용히(계.계산, a, 시나리오)["요약"]["주당가치"]
                한[쪽 + "주당"] = v
                한[쪽 + "변화"] = (v / 기준주당 - 1) if 기준주당 else None
            except Exception as e:                                # noqa: BLE001
                한[쪽 + "변화"] = None
                한.setdefault("비고", []).append("%s 계산 불가: %s" % (쪽, ("%s" % e)[:80]))
        변 = [abs(한[k]) for k in ("비관변화", "낙관변화") if 한.get(k) is not None]
        한["최대"] = max(변) if 변 else None
        한["판정"] = ("±%.0f%% 안 — 시나리오로 가르지 않는다(축에 종속된 제약이면 남긴다)" % (문턱 * 100)) if (한["최대"] is not None and 한["최대"] < 문턱) else "축 후보"
        낸.append(한)
    낸.sort(key=lambda x: -(x["최대"] or -1))
    return {"시나리오": 시나리오, "기준주당": 기준주당, "묶음": 낸}


# ────────────────────────────────────────────────────────────── 글

def _원(x):
    return "-" if x is None else "{:,.0f}".format(x)


def _퍼(x, 부호=False):
    return "-" if x is None else (("%+.1f%%" if 부호 else "%.1f%%") % (x * 100))


def _폭말(r):
    if r["방식"] == "배율":
        return "×(1%+.0f%%/1%+.0f%%)" % (r["하오프셋"] * 100, r["상오프셋"] * 100)
    if r.get("비율"):
        return "%+.2f%%p/%+.2f%%p" % (r["하오프셋"] * 100, r["상오프셋"] * 100)
    return "%+g/%+g" % (r["하오프셋"], r["상오프셋"])


def 표글(결과, 파일=""):
    L = []
    L.append("거친 바퀴 — %s · %s 시나리오" % (파일 or "가정", 결과["시나리오"]))
    L.append("기준 주당 %s · 영구기간 영업이익률 %s(%s) · 예측기간 WACC %s"
             % (_원(결과["기준주당"]), _퍼(결과.get("영구기간영업이익률")),
                "결과 — 영구기간 열" if 결과.get("영구이익기준") == "영구열" else "입력 A-213", _퍼(결과.get("예측기간WACC"))))
    L.append("")
    L.append("%3s  %-40s %-22s %12s %12s %8s %8s %8s  %s" % ("순위", "축", "방식·폭", "하 주당", "상 주당",
                                                        "하 Δ", "상 Δ", "최대", "비고"))
    for k, r in enumerate(결과["표"], start=1):
        별 = " ★" if (r["최대변화"] or 0) >= 0.05 else ""
        L.append("%3d  %-40s %-22s %12s %12s %8s %8s %8s%s  %s"
                 % (k, r["이름"][:40], _폭말(r), _원(r.get("하")), _원(r.get("상")),
                    _퍼(r.get("하변화"), True), _퍼(r.get("상변화"), True), _퍼(r.get("최대변화")), 별,
                    " · ".join(dict.fromkeys(r["비고"]))))
    for r in 결과["표"]:
        if r.get("문항문장"):
            L.append("     문항 「%s」 — %s" % (r["이름"][:40], r["문항문장"]))
    for 키, 머리 in (("B1축_미배선", "B1 축"), ("B2축_미배선", "B2 새 축(축추가)")):
        if 결과.get(키):
            L.append("")
            L.append("%s 가운데 가정 번호가 없어 순위에 못 넣은 것(본선이 `--배선 \"이름=번호\"` 로 _raw/축배선.json 에 적는다 — 조용히 빠지지 않게):" % 머리)
            for x in 결과[키]:
                L.append("     %s — 신뢰도 %s · maps_to %s%s" % (x["이름"], x.get("신뢰도") or "-", x.get("maps_to") or "-",
                                                             (" · " + x["까닭"]) if x.get("까닭") else ""))
    옛 = [r.get("B1", {}).get("이름") for r in 결과.get("표", []) if (r.get("B1") or {}).get("배선출처")]
    if 옛:
        L.append("")
        L.append("합본의 옛 가정번호 칸으로 배선된 축 %d개 — 재병합에 지워지니 _raw/축배선.json 으로 옮기십시오: %s" % (len(옛), " · ".join(옛[:6])))
    L.append("")
    L.append("★ = 최대 변화 5% 이상. 순위는 재료다 — 축을 고르는 것은 사람이다. WACC 축은 두 구간의 WACC 에 직접 더한 값이다.")
    return "\n".join(L)


def 표글한표(결과, 파일=""):
    """S9-01 — 한 표(근거 범위의 양 끝) · 범위 없음(참고) · 문항 뼈대 · 쏠림."""
    L = []
    L.append("거친 바퀴 — %s · %s 시나리오 · 잣대: 근거 범위의 양 끝(한 표 — S9-01)" % (파일 or "가정", 결과["시나리오"]))
    L.append("기준 주당 %s · 영구기간 영업이익률 %s(%s) · 예측기간 WACC %s"
             % (_원(결과["기준주당"]), _퍼(결과.get("영구기간영업이익률")),
                "결과 — 영구기간 열" if 결과.get("영구이익기준") == "영구열" else "입력 A-213", _퍼(결과.get("예측기간WACC"))))
    L.append("")
    L.append("%3s  %-44s %-22s %9s %6s %12s %12s %8s %8s %8s  %s" % ("순위", "축 · 판단 칸", "근거 범위", "지금", "위치", "하 주당", "상 주당",
                                                                "하 Δ", "상 Δ", "최대", "범위 출처 · 비고"))
    for r in 결과["표"]:
        별 = " ★문항" if r.get("문항") else (" ★범위문항" if r.get("범위문항") else (" ★" if (r.get("최대변화") or 0) >= 0.05 else ""))
        if r.get("순위내림"):                                          # 9차 결함 11
            별 += " (내림)"
        범 = r.get("범위") or [None, None]
        L.append("%3s  %-44s %-22s %9s %6s %12s %12s %8s %8s %8s%s  %s" % (
            r.get("순위") if r.get("순위") is not None else "밖", (r.get("이름") or "")[:44], "[%s, %s]" % (_짧게(범[0]), _짧게(범[1])) if 범[0] is not None else "-",
            _짧게(r.get("지금")) if r.get("지금") is not None else "-",
            ("밖" if r.get("범위밖") else "%.0f%%" % (min(max(r["위치"], 0.0), 1.0) * 100)) if r.get("위치") is not None else "-",   # S10R1-N4 — 허용폭 안은 끝(0% · 100%)
            _원(r.get("하주당")), _원(r.get("상주당")), _퍼(r.get("하변화"), True), _퍼(r.get("상변화"), True), _퍼(r.get("최대변화")), 별,
            " · ".join(dict.fromkeys([r.get("범위출처") or ""] + list(r.get("비고") or [])))))
    for r in 결과["표"]:
        if r.get("문항") or r.get("범위문항"):
            m = r.get("문항재료") or {}
            뼈 = m.get("뼈대") or {}
            L.append("     문항 「%s」" % (r.get("이름") or "")[:60])
            for k, 머리 in (("원인", "①"), ("문제여부", "②"), ("선택지값", "③"), ("안고르면", "④")):
                if 뼈.get(k):
                    L.append("        %s %s" % (머리, 뼈[k]))
            if r.get("문항문장"):
                L.append("        · %s" % r["문항문장"])
    잔문 = 결과.get("잔여기간문항")
    if 잔문:
        뼈 = 잔문.get("뼈대") or {}
        L.append("")
        L.append("★문항(잔여 기간 — S10R1-N1 · 순위 밖에서 따로 묻는다) 「%s」" % 잔문.get("이름"))
        for k, 머리 in (("원인", "①"), ("문제여부", "②"), ("선택지값", "③"), ("안고르면", "④")):
            if 뼈.get(k):
                L.append("        %s %s" % (머리, 뼈[k]))
        if 잔문.get("까닭"):
            L.append("        까닭: %s" % 잔문["까닭"])
    쏠 = 결과.get("쏠림") or {}
    L.append("")
    L.append("쏠림 — %s" % (쏠.get("글") or "-"))
    if 결과.get("견줌없음"):
        L.append("")
        L.append("정의가 달라 견주지 않음 — 판단 칸의 범위와 가정 칸이 같은 것을 잰 수라는 근거가 없다(순위 · 문항 밖 · 범위 밖 판정 없음). 가정 칸과 같은 정의 · 단위로 범위를 다시 낸다:")
        for x in 결과["견줌없음"]:
            범 = x.get("범위") or [None, None]
            L.append("     %s (%s) — 범위 [%s, %s] · 가정의 지금 값 %s · %s" % (
                x.get("이름") or x.get("번호"), x.get("노드") if ("%s" % x.get("노드")).startswith("B1 축") else "판단 칸 %s" % x.get("노드"),
                _짧게(범[0]), _짧게(범[1]), _짧게(x.get("지금")), x.get("까닭")))
    if 결과.get("범위없음"):
        L.append("")
        L.append("범위 없음 — 순위 · 문항 밖(통지: E · B1 · C2 가 근거 범위를 세운 뒤 다시 돈다). 값은 엔진 기본 폭의 참고다:")
        for r in 결과["범위없음"]:
            L.append("     %-44s %-22s %12s %12s %8s%s  %s" % ((r.get("이름") or "")[:44], r.get("참고폭") or "-", _원(r.get("하주당")), _원(r.get("상주당")),
                                                         _퍼(r.get("최대변화")), " ★" if (r.get("최대변화") or 0) >= 0.05 else "",
                                                         " · ".join(dict.fromkeys(r.get("비고") or []))))
        if 결과.get("범위없음무거운"):
            L.append("     ★ 범위 없이 참고 폭으로도 ±5%% 를 넘는 손잡이 %d개 — 근거 범위를 먼저 세운다(통지): %s"
                     % (len(결과["범위없음무거운"]), " · ".join(x[:30] for x in 결과["범위없음무거운"][:6])))
        for r in 결과["범위없음"]:
            if r.get("범위문항"):
                m = r.get("문항재료") or {}
                뼈 = m.get("뼈대") or {}
                L.append("     범위 문항 「%s」 — 범위를 묻는다(S9R2)" % (r.get("이름") or "")[:60])
                for k, 머리 in (("원인", "①"), ("문제여부", "②"), ("선택지값", "③"), ("안고르면", "④")):
                    if 뼈.get(k):
                        L.append("        %s %s" % (머리, 뼈[k]))
    if 결과.get("축자리"):
        L.append("")
        L.append("경보(축 자리 섞임) 축 이름에 자리가 둘 이상 섞인 축 %d개. 이은 줄과 같은 자리의 원천 계열만 범위로 쓴다(8차 결함 4):" % len(결과["축자리"]))
        for x in 결과["축자리"]:
            L.append("     %s「%s」 = A-%s · 자리 %s · %s" % ("★물음 " if not x.get("고른") else "", x.get("축"), " + A-".join(x.get("대상") or []),
                                                  " · ".join(x.get("조각") or []), x.get("까닭")))
    if 결과.get("B1근거범위없음"):
        L.append("")
        L.append("B1 축 가운데 근거범위(관측 최저 · 최고)가 없는 것 %d개 — B1 · 병합 단계에서 채운다(스트림병합 경보): %s"
                 % (len(결과["B1근거범위없음"]), " · ".join(x[:24] for x in 결과["B1근거범위없음"][:6])))
    for 키, 머리 in (("B1축_미배선", "B1 축"), ("B2축_미배선", "B2 새 축(축추가)")):
        if 결과.get(키):
            L.append("")
            L.append("%s 가운데 가정 번호가 없어 순위에 못 넣은 것(본선이 `--배선 \"이름=번호\"` 로 _raw/축배선.json 에 적는다 — 조용히 빠지지 않게):" % 머리)
            for x in 결과[키]:
                L.append("     %s — 신뢰도 %s · maps_to %s%s" % (x["이름"], x.get("신뢰도") or "-", x.get("maps_to") or "-",
                                                             (" · " + x["까닭"]) if x.get("까닭") else ""))
    if 결과.get("축겹침"):
        L.append("")
        L.append("원화 환산 축과 환율 축의 겹침 %d쌍(값 · 범위는 그대로. 둘 다 쓰면 환율 효과를 두 번 센다):" % len(결과["축겹침"]))
        for x in 결과["축겹침"]:
            L.append("     %s · %s%s" % (x["원화축"][:40], x["환율축"][:40], " · 둘 다 배선됨" if x.get("둘다배선") else ""))
    L.append("")
    L.append("★문항 = 결정 3(상위 3 ∩ ±5% — 축 아님 · 순위 밖 · 실측 판단 칸 빼고) — 한 표에 한 번. 범위 문항 = 범위 없이 참고 폭으로 ±5% 넘는 상위 3 — "
             "값이 아니라 범위를 묻는다. 순위는 재료다 — 축을 고르는 것은 사람이다.")
    return "\n".join(L)


def 기저율자리(곁):
    """2026-10-21 — 멈춤 문항의 근거 칸에 병기할 「기저율 자리」(집대성 3-1 · 4단계). 가정 곁 `_raw/` 의 신호 파일(`신호파일.목록`)을
    읽어 (줄 목록, 요약 dict)를 낸다. 파일이 없으면 ([], None) — 표에도 순위에도 넣지 않는다(축 · 범위를 바꾸지 않는다).
    문항을 낼 때 이 줄을 근거 칸에 그대로 옮긴다: 「이 시나리오 값이 같은 집단 · 자기 과거 · 말과 실현에서 어디에 서나」."""
    import 신호파일                                                    # noqa: PLC0415
    파일들 = 신호파일.읽기(곁)
    if not 파일들:
        return [], None
    L = ["", "기저율 자리 — 멈춤 문항의 근거 칸에 병기한다(값 · 순위 · 범위는 바꾸지 않는다 · 자체검사 51 · 모순장부 M-10 과 같은 신호)"]
    요 = {"파일": [], "경보": 0, "참고": 0}
    # 판정 6회차 O5-3 · D6-3 · O6-2. 신호단계 「뒤」 · 「끝」 산출(결합민감도 따위)은 사슬에서 거친 바퀴 뒤에 선다. 이 실행보다 먼저 만든 파일은
    # 앞 회차(앞 돌기)의 거친 바퀴 산출로 지은 것이라 이번 순위와 맞지 않는다. 그 줄은 「앞 회차 산출(낡음)」 으로 적고 신호를 싣지 않는다(사슬 차례는 그대로)
    try:
        뒤것 = {x["산출"] for x in 신호파일.단계읽기()["도구"] if x.get("단계") in ("뒤", "끝")}
    except Exception:                                                 # noqa: BLE001
        뒤것 = set()
    for 파 in 파일들:
        if 파["문제"]:
            L.append("  %s — %s" % (파["이름"], 파["문제"]))
            continue
        경 = [s for s in 파["신호"] if s.get("등급") == "경보"]
        참 = [s for s in 파["신호"] if s.get("등급") != "경보"]
        try:
            앞것 = 파["이름"] in 뒤것 and os.path.getmtime(파["경로"]) < _시작때
        except OSError:
            앞것 = False
        if 앞것:
            요.setdefault("낡음", []).append(파["이름"])
            L.append("  %s: 앞 회차 산출(낡음 · %s). 사슬에서 거친 바퀴 뒤에 다시 선다. 경보 %d · 참고 %d 는 이번 순위와 맞지 않아 여기 싣지 않는다"
                     % (파["이름"], (파["내용"] or {}).get("만든날") or "날짜 없음", len(경), len(참)))
            continue
        요["파일"].append(파["이름"])
        요["경보"] += len(경)
        요["참고"] += len(참)
        L.append("  %s — 경보 %d · 참고 %d (%s)" % (파["이름"], len(경), len(참), (파["내용"] or {}).get("만든날") or "날짜 없음"))
        for s in 경[:6]:
            L.append("     ★ " + 신호파일.한줄(s, 파["도구"]))
        if len(경) > 6:
            L.append("     … 경보 %d개 더" % (len(경) - 6))
    return L, 요


def 시나리오값글(결과, 파일=""):
    L = ["실제 값 민감도 — %s · %s 시나리오(묶음마다 그 줄의 비관 · 낙관 값으로 뒤집고 나머지는 그대로 — 집대성 4단계 · ±5%%)" % (파일 or "가정", 결과["시나리오"])]
    for x in 결과["묶음"]:
        L.append("  %-10s 비관 %8s · 낙관 %8s · 최대 %8s  %s  (%s)" % (x["묶음"], _퍼(x.get("비관변화"), True), _퍼(x.get("낙관변화"), True), _퍼(x.get("최대")),
                                                                x["판정"], " · ".join(x["줄"][:8]) + (" …" if len(x["줄"]) > 8 else "")))
    return "\n".join(L)


def _멈춤중(지도곳):
    """S9-10 — 멈춤 기록에 답이 아직 없는 문항이 있으면(멈춤 중) 그 시각 — 그때는 동인 지도를 다시 쓰지 않는다(불변식)."""
    곳 = os.path.join(os.path.dirname(os.path.abspath(지도곳)), "멈춤기록.json")
    if not os.path.exists(곳):
        return None
    try:
        j = json.load(io.open(곳, "r", encoding="utf-8"))
    except Exception:                                             # noqa: BLE001
        return None
    from 멈춤대조 import 답맞나                                    # noqa: PLC0415 — 2차 결함 18. 멈춤대조와 같은 맞춤(「712+722」 = 「712 + 722」)
    문항 = [x for x in (j.get("문항") or []) if isinstance(x, dict)]
    답 = [x for x in (j.get("답") or []) if isinstance(x, dict)]
    열린 = [x for x in 문항 if not any(답맞나(x, y) for y in 답)]
    return (열린[0].get("시각") or "시각 없음") if 열린 else None


def _열린문항(지도곳):
    """5차 결함 21: 멈춤 기록에서 답이 아직 없는 문항 목록(답 적는 꼴을 보일 때 쓴다)."""
    곳 = os.path.join(os.path.dirname(os.path.abspath(지도곳)), "멈춤기록.json")
    try:
        j = json.load(io.open(곳, "r", encoding="utf-8"))
    except Exception:                                             # noqa: BLE001
        return []
    from 멈춤대조 import 답맞나                                    # noqa: PLC0415
    답 = [x for x in (j.get("답") or []) if isinstance(x, dict)]
    return [x for x in (j.get("문항") or []) if isinstance(x, dict) and not any(답맞나(x, y) for y in 답)]


def 답꼴글(열린, 곳="_raw/멈춤기록.json"):
    """5차 결함 21: 멈춤 답을 적는 꼴(대상 · 노드 · 물음 · 답 · 누가 · 값)을 열린 문항으로 미리 채워 보인다. 답 · 누가 · 값은 비워 둔다(사람이 적는다)."""
    L = ["",
         "멈춤 답 적는 법: %s 의 「답」 목록에 문항마다 한 줄을 더한다(문항 · 멈춤 묶음은 고치지 않는다)." % 곳,
         "  칸: 시각(답한 때) · 대상(문항의 대상 번호나 이름 손잡이) · 노드(동인 지도 노드) · 물음(무엇을 물었나) · 답(고른 것과 까닭) · 누가(사람 · 본선) · 값(고른 수치가 있으면)",
         "  답이 닿는 기준: 대상이 문항 대상과 겹치거나, 노드가 문항 이름과 같거나, 물음에 문항 이름이 들면 그 문항은 닫힌다(멈춤대조.답맞나).",
         "  다 적은 뒤 이 명령을 다시 돌리면 동인 지도의 판단 칸에 민감도 · 문항을 적는다. 값이 바뀌었으면 `python 스크립트/멈춤대조.py <가정>` 으로 통지 정정을 본다.",
         "  기록 파일이 없으면 먼저 `python 스크립트/멈춤대조.py <가정> --적기` 로 문항을 적는다."]
    for x in 열린[:12]:
        대 = x.get("대상")
        대 = " + ".join("%s" % y for y in 대) if isinstance(대, list) else ("%s" % (대 if 대 is not None else ""))
        줄 = {"시각": "YYYY-MM-DDTHH:MM", "대상": 대, "노드": x.get("이름") or "", "물음": "멈춤 %s 문항 「%s」" % (x.get("시각") or "", x.get("이름") or 대),
             "답": "", "누가": "", "값": None}
        L.append("  " + json.dumps(줄, ensure_ascii=False))
    if len(열린) > 12:
        L.append("  … 열린 문항 %d개 가운데 12개만 보였다" % len(열린))
    return "\n".join(L)


def 곁입력(가정경로):
    """8차 남은 몫(결합 입력). 한 표를 부르는 다른 도구(결합민감도)가 이 도구의 기본 입력과 같은 재료를 쓰게 한다.
    {지도, 진단, 웹조사, 배선, F}. 가정 곁 `_raw/` 의 동인지도(없으면 동인진단) · 투자능력 · 매출스트림_웹조사 · 축배선을 읽기만 한다(main 의 기본 경로와 같다)."""
    곁 = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw")

    def 읽(이름):
        p = os.path.join(곁, 이름)
        try:
            return json.load(io.open(p, "r", encoding="utf-8")) if os.path.exists(p) else None
        except ValueError:
            return None
    지도 = 읽("동인지도.json")
    return {"지도": 지도, "진단": None if 지도 is not None else 읽("동인진단.json"), "웹조사": 읽("매출스트림_웹조사.json"),
            "배선": 축배선읽기(os.path.join(곁, "축배선.json")), "F": 읽("투자능력.json")}


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="거친 바퀴 — 축 후보 · 판단 칸을 근거 범위의 양 끝으로 민 한 표")
    ap.add_argument("가정")
    ap.add_argument("--시나리오", default="기준", choices=시나리오목록)
    ap.add_argument("--축", nargs="*", default=None)
    ap.add_argument("--폭", type=float, default=0.10, help="참고 폭 · --일률폭 의 배율 폭 (기본 0.10 = ±10%%)")
    ap.add_argument("--가산폭", type=float, default=0.01, help="참고 폭 · --일률폭 의 가산 폭 (기본 0.01 = ±1%%p, 212 는 ±0.5%%p)")
    ap.add_argument("--일률폭", action="store_true", help="옛 잣대(기본 후보를 일률 폭으로 민 순위 — 대조용. 멈춤 문항에 쓰지 않는다)")
    ap.add_argument("--시나리오값", action="store_true", help="실제 값 민감도 — 묶음마다 그 줄의 비관 · 낙관 값으로 뒤집는다(집대성 4단계 · ±5%% 축 제외)")
    ap.add_argument("--워크북", default=None, help="줄 이름을 읽을 워크북(회차 스캐폴드 · 부은 워크북) — 안 주면 가정 곁의 스캐폴드")
    ap.add_argument("--대안", nargs="*", default=None, help="멈춤 선택지 가정 JSON — 같은 엔진으로 값만 낸다")
    ap.add_argument("--출력", default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--동인지도", default=None, help="판단 칸의 범위 · 문항(기본: 가정 곁 _raw/동인지도.json — 없으면 _raw/동인진단.json 의 판단 칸)")
    ap.add_argument("--지도안씀", action="store_true", help="동인 지도에 민감도 · 문항을 되적지 않는다")
    ap.add_argument("--웹조사", default=None, help="B1 축 후보(기본: 가정 곁 _raw/매출스트림_웹조사.json — 있으면). 가정 번호가 배선된 축만 후보가 된다")
    ap.add_argument("--축배선", default=None, help="본선 소유 축 배선(기본: 가정 곁 _raw/축배선.json — 있으면). 합본의 가정번호보다 먼저다")
    ap.add_argument("--배선", nargs="*", default=None, help="「축 이름=가정번호」 — 축배선 파일에 적고(이름으로 갈아 끼움) 바퀴를 돈다")
    ap.add_argument("--정의다름", nargs="*", default=None,
                    help="「축 이름=까닭」. 배선한 축의 근거 범위가 가정 줄과 정의가 다르다고 축배선 줄에 적는다(범위 밖 판정 대신 정의 다름 목록 · 결함 34)")
    ap.add_argument("--정의환산", nargs="*", default=None,
                    help="「축 이름=까닭」. 연 변동률 축을 기준기간 대비 누적 줄(6s3)에 환산해 댄다고 축배선 줄에 적는다(사람의 판단 · 2차 결함 20)")
    ap.add_argument("--정의수준", nargs="*", default=None,
                    help="「축 이름=까닭」. 수준 범위(예: 천원/MT · USD/MT)를 기준기간 수준 대비 변동률로 바꿔 누적 줄(6s3) · 연율 줄(7k2)에 댄다고 축배선 줄에 적는다(사람의 판단 · 7차 결함 4)")
    ap.add_argument("--기준수준", nargs="*", default=None,
                    help="「축 이름=값」. 정의 = 수준 축의 기준기간 수준. A3 계열에서 찾지 못할 때 사람이 적는다(7차 결함 4)")
    ap.add_argument("--환산꼴", nargs="*", default=None,
                    help="「축 이름=수준이동|연율지속」. 환산 축을 첫 예측 열에서 한 번 옮긴 수준으로(수준이동 · 기본) 댈지, 예측기간 내내 잇는 연율로(연율지속) 댈지(사람의 판단 · 3차 결함 1)")
    ap.add_argument("--짝", nargs="*", default=None,
                    help="「축 이름=712+722」. 결합 민감도가 그 축과 함께 흔들 원가 가정 번호(사람의 판단 · 3차 결함 1)")
    a = ap.parse_args()
    곁 = os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw")
    try:
        가정 = json.load(io.open(a.가정, "r", encoding="utf-8"))
        if a.대안 is not None:
            대안들 = [(os.path.basename(p), json.load(io.open(p, "r", encoding="utf-8"))) for p in a.대안]
            결과 = 대안값(가정, 대안들, a.시나리오)
            글 = ["멈춤 선택지 값 — %s 시나리오" % a.시나리오]
            for x in 결과["대안"]:
                글.append("  %-30s %s" % (x["이름"], ("오류: " + x["오류"]) if "오류" in x else
                                          "주당 %s · 영구기간 영업이익률 %s · WACC %s"
                                          % (_원(x["주당"]), _퍼(x["영구기간영업이익률"]), _퍼(x["WACC"]))))
            글 = "\n".join(글)
        elif a.시나리오값:
            결과 = 시나리오값민감도(가정, a.시나리오)
            글 = 시나리오값글(결과, os.path.basename(a.가정))
        else:
            이름, 종류 = 줄표(a.가정, a.워크북)
            웹곳 = a.웹조사 or os.path.join(곁, "매출스트림_웹조사.json")
            웹 = json.load(io.open(웹곳, "r", encoding="utf-8")) if os.path.exists(웹곳) else None
            if a.웹조사 and 웹 is None:
                raise IOError("웹조사 파일이 없습니다: %s" % a.웹조사)
            배선곳 = a.축배선 or os.path.join(곁, "축배선.json")
            배선경보 = []
            if a.배선:
                b2이름 = {("%s" % x["name"]).strip(): "B2" for x in B2축들(웹)}
                축배선적기(배선곳, a.배선, b2이름 or "B1")
                배선경보 = 배선자리경보(웹, 가정, a.배선)      # 8차 결함 4. 자리 섞인 축을 한 줄에 이을 때 알린다
                for x in 배선경보:
                    sys.stderr.write(x + "\n")
            if a.정의다름:
                정의다름적기(배선곳, a.정의다름)
            if a.정의환산:
                정의다름적기(배선곳, a.정의환산, 값="환산")
            if a.정의수준:
                정의다름적기(배선곳, a.정의수준, 값="수준")
            if a.기준수준:
                축배선칸적기(배선곳, a.기준수준, "기준수준")
            if a.환산꼴:
                축배선칸적기(배선곳, a.환산꼴, "환산꼴")
            if a.짝:
                축배선칸적기(배선곳, a.짝, "짝")
            지도곳 = a.동인지도 or os.path.join(곁, "동인지도.json")
            if a.동인지도 and not os.path.exists(지도곳):
                raise IOError("동인 지도 파일이 없습니다: %s" % a.동인지도)
            지도 = json.load(io.open(지도곳, "r", encoding="utf-8")) if os.path.exists(지도곳) else None
            옛지도 = json.dumps(지도, ensure_ascii=False, sort_keys=True) if 지도 is not None else None
            진단곳 = os.path.join(os.path.dirname(os.path.abspath(지도곳)), "동인진단.json")
            진단 = json.load(io.open(진단곳, "r", encoding="utf-8")) if (지도 is None and os.path.exists(진단곳)) else None
            F곳 = os.path.join(os.path.dirname(os.path.abspath(지도곳)), "투자능력.json")
            F = json.load(io.open(F곳, "r", encoding="utf-8")) if os.path.exists(F곳) else None
            if a.일률폭:
                결과 = 거친바퀴_일률(가정, a.축, a.시나리오, a.폭, a.가산폭, 이름, 종류, 웹, 축배선읽기(배선곳))
                글 = 표글(결과, os.path.basename(a.가정))
            else:
                결과 = 거친바퀴(가정, a.축, a.시나리오, a.폭, a.가산폭, 이름, 종류, 웹, 축배선읽기(배선곳), 지도=지도, 진단=진단, F=F,
                            가정경로=a.가정)
                글 = 표글한표(결과, os.path.basename(a.가정))
                if 배선경보:
                    글 = "\n".join(배선경보) + "\n\n" + 글
                _기줄, _기요 = 기저율자리(곁)
                if _기줄:
                    글 += "\n".join(_기줄)
                    결과["기저율자리"] = _기요
                _매물 = 매출정의물음(a.가정)                     # 11차 제일기획 3절. 총액 매출과 다른 수익 지표가 공시에 있으면 물음(넘긴몫이 싣는다)
                if _매물:
                    결과["매출정의물음"] = _매물
                    글 += "\n\n매출 정의 물음 %d건(넘긴 몫에 실린다):\n%s" % (len(_매물), "\n".join("  %s" % x["물음"] for x in _매물))
                if 지도 is None and 진단 is not None:
                    글 += "\n(판단 칸은 동인 지도가 없어 _raw/동인진단.json 의 판단 칸에서 읽었다 — 동인 지도에는 적지 않았다)"
                if 지도 is not None and not a.지도안씀:
                    새지도 = json.dumps(지도, ensure_ascii=False, sort_keys=True)
                    멈 = _멈춤중(지도곳)
                    if 새지도 == 옛지도:
                        글 += "\n동인 지도 %s — 바뀐 칸 없음(다시 쓰지 않았다)" % os.path.basename(지도곳)
                    elif 멈:
                        글 += ("\n동인 지도 %s — 멈춤 중(%s 문항에 답이 없다)이라 다시 쓰지 않았다(불변식 — 사람이 본 지도와 저장 파일이 같아야 한다). "
                              "바뀐 값은 `python 스크립트/멈춤대조.py` 로 통지 정정을 낸다" % (os.path.basename(지도곳), 멈))
                        글 += 답꼴글(_열린문항(지도곳))
                    else:
                        with io.open(지도곳, "w", encoding="utf-8", newline="\n") as f:
                            json.dump(지도, f, ensure_ascii=False, indent=1)
                            f.write("\n")
                        글 += "\n동인 지도 %s 의 판단 칸에 민감도 · 문항을 적었다(결정 3 — 한 표에서 한 번)" % os.path.basename(지도곳)
                # 5차 결함 21. 첫 바퀴(멈춤 기록이 아직 없음)에도 답 적는 꼴을 보인다. 문항은 이 표에서 멈춤 문항으로 선 줄이다
                if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(지도곳)), "멈춤기록.json")):
                    첫 = [{"대상": r.get("대상"), "이름": r.get("이름"), "시각": "(멈춤 전)"}
                         for r in (결과.get("표") or []) + (결과.get("범위없음") or []) if r.get("문항") or r.get("범위문항") or r.get("자리물음")]
                    if 첫:
                        글 += ("\n\n멈춤 기록(_raw/멈춤기록.json)이 아직 없다. 멈춤을 낼 때 `python 스크립트/멈춤대조.py %s --적기` 로 문항 %d개를 적고, "
                              "답은 아래 꼴로 「답」 목록에 더한다." % (os.path.basename(a.가정), len(첫)))
                        글 += 답꼴글(첫)
    except (E.가정오류, ValueError, IOError, OSError, KeyError) as e:
        sys.stderr.write("거친 바퀴 입력 오류 — %s\n" % e)
        sys.exit(입력오류)
    print(글)
    import 산출물                       # 회차 규약 — 남의 산출물을 조용히 안 덮는다
    if a.출력:
        _, 말 = 산출물.안전쓰기(a.출력, 글 + "\n")
        for x in 말:
            print(x)
    if a.json:
        _, 말 = 산출물.안전쓰기(a.json, json.dumps(결과, ensure_ascii=False, indent=1, default=str))
        for x in 말:
            print(x)
    sys.exit(통과)


if __name__ == "__main__":
    main()
