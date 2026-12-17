# -*- coding: utf-8 -*-
"""기저율보정: 사람이 답한 매출 성장(Q2)을 기준 부류 기저율 쪽으로 당기고, 그 값을 매출 구분 줄로 옮긴다.

  python -X utf8 스크립트/기저율보정.py 가정.json              # 보기. 세 선택지(미적용 · 셋째해부터 · 전구간)의 목표와 주당가치를 찍는다
  python -X utf8 스크립트/기저율보정.py 가정.json --낼        # 위 결과를 가정 곁 `_raw/기저율보정.json` 에도 쓴다(결과 요약)

판단값은 `판단규칙표.json` 의 카드 `Q2-보정` · `J03-R` · `J09` 에만 있다. 이 파일은 셈법만 가진다.
가정 파일은 쓰지 않는다. 가정 칸을 쓰는 것은 `판단모형.py --적용` 이다(카드 Q2-보정이 이 파일의 `셈` 을 부른다).

무엇을 하나
  1. 사람 답 읽기: 가정 `판단모형.사람답.매출성장` {답꼴: 띠 · 숫자 · 무응답, 띠, 사람값, 까닭, 한줄, 근거}.
     근거는 회차 `_raw/사람답/` 아래 파일이어야 하고 그 파일이 있어야 한다. 없으면 답이 없는 것으로 본다(멈춤).
     띠는 기준 부류 분위(규칙표 `띠분위`)로 값이 된다. 분위가 없으면(책 값) 「중간」 만 값이 선다.
     무응답이면 기준 부류 5년 중앙값이 사람값이다(설계 1-1 「답이 없을 때 기본」).
     블록이 없으면 아무 일도 하지 않는다(옛 동작).
  2. 기준 부류: 가정 곁 `_raw/기저율.json`(키트 `기저율.py` 산출)의 5년 창 분위표. 같은 규모 집단이 최소관측 이상이면 그 집단, 아니면 전체.
     그 파일이 없거나 쓸 줄이 없으면 규칙표 문턱 `국내표` 의 통화(KRW) 회사는 키트에 실린 국내 공시 분위표(`기저율표_KR.json`, `기저율표.py` 로 읽음)에서
     평가기준일에 맞는 판의 같은 규모(모자라면 전체) 5년 · 3년 창 줄을 쓴다(출처 「국내표」).
     패널이 없거나 「해당 없음」 이면 규칙표 `대체자료`(The Base Rate Book 실질 중앙값)를 J09 물가 목표로 명목 환산한다.
  3. k: 지평마다 따로. h 째 예측 해의 k_h = 그 지평의 매출 성장 순위상관 r_h 를 k하한 · k상한으로 묶은 값.
     r_h 는 패널(규칙표 `지평상관.패널파일` · 지금 `_raw/지속성.json` 매출성장률 전체 집단)에서, 없으면 KRW 회사는 키트 국내 공시 분위표(평가기준일 판의
     같은 집단 「그해」 값), 그것도 없으면 규칙표 `지평상관.대체`(The Base Rate Book)에서 온다.
     없는 지평은 직선 보간, 끝 밖은 끝 값. 1년 상관을 거듭제곱하지 않는다. 패널을 읽는 자리는 `지평상관()` 한 곳이다.
  4. 닻(첫 두 해, J03-R 닻순서): 관측.가이던스(그 해 매출 증가율 범위 가운데, 공표일이 평가기준일 이하) · 관측.수주잔고(그 해 증가율 또는 매출)
     · 추세 B(자체검사 근거리추세: 관측 · 누계 열 · companyfacts). 추세 B 는 잰 회계연도(관측.근거리추세.해 · 없으면 기준일 열의 해)가
     첫 예측 해와 같을 때만 그 해에 쓰고 둘째 해는 추세 B 와 그 선택지의 셋째 해 이후 값 사이(J03-R 감쇠). 잰 해가 앞 회계연도면 쓰지 않는다.
     사이클 판정 「예」 면 쓰지 않는다(J03-R 「사이클이면추세B」). 재료가 없는 해는 J03-R 선택지 「첫두해자료없음」 이 정한다:
     보정값(기본)은 그 해의 보정(미적용이면 사람값), 엔진값그대로는 지금 엔진의 그 해 증가율(배율 1 · 보정도 대지 않음).
     옛 키 「닻없음처리」(현행유지 · Q2값)는 읽기만 한다.
  5. 목표: 선택지(Q2-보정.적용)별
       미적용     첫 두 해 = J03-R 값(재료 없으면 사람값) · 셋째 해부터 연평균 = 사람값(엔진 해마다 모양은 둔다)
       셋째해부터 첫 두 해 = J03-R 값(재료 없으면 그 해 보정) · 셋째 해부터 해마다 = 그 해 보정
       전구간     첫 두 해 = 연 기저 + k_t × (J03-R 재료 값 - 연 기저) · 셋째 해부터 해마다 = 그 해 보정
     재료가 없는 해(엔진값그대로 · 보정값)에는 전구간도 첫 두 해 보정을 거듭 대지 않는다. 두 해 모두 재료가 없으면 전구간 = 셋째해부터(선택지가 사실상 둘).
     t 째 해 보정 = 기저 + k_t × (사람값 - 기저). 공개하는 보정값은 셋째 해부터 끝까지 해마다 보정의 기하평균이고, k(공개)는 (보정값 - 기저) ÷ (사람값 - 기저)다.
  6. 배선: 해마다 배율 m 을 찾아 세 시나리오의 매출 구분 줄에 곱한다. 증가율 경로 구분은 물량 증가율 줄(30 + 8(s-1) · 기타 70)을
     (1 + g) × m - 1 로, 수준 경로 판매량 직접 구분은 물량 줄(6s0 · 6s1)을 누적 배율로(물량에 묶인 원가 · 인원이 따라온다),
     수준 경로 기타(6)는 매출 조정 계수 줄(6s4 · 비면 1)을 누적 배율로 곱한다(영구 열은 끝 누적 배율).
     능력 · 저량 구분이 하나라도 있으면 배선하지 않는다(원가 · 능력 · 투자가 따라오게 옮기는 셈이 없다).
     배선한 판의 영구기간 영업이익률이 지금보다 규칙표 「이익률급변폭」 넘게 움직이면 그 선택지는 오류(쓰지 않음).
     m 은 기준 시나리오 엔진 매출(4번 54 의 회계연도 합)이 목표 증가율 · 연평균에 닿을 때까지 되풀이해 고친다. 잔여 열은 건드리지 않는다.
     합계 경로(상위) 구분은 하위 구분 합이라 건드리지 않는다.
  7. 두 값: 고른 선택지의 주당가치(엔진 값)와 사람 답 그대로(미적용) · 보정(고른 선택지, 미적용이면 셋째해부터)의 주당가치를 엔진으로 따로 센다.

한계
  - 능력 · 저량 구분은 배선하지 않는다. 고정비가 있으면 매출만큼 이익률이 움직인다(급변폭 안이면 받는다)
  - 세 시나리오에 같은 배율을 곱한다. 시나리오 폭(J01)은 이 판에서 그대로 둔다
종료 코드: 0 통과 · 2 입력 오류
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import hashlib
import io
import json
import math
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 입력오류  # noqa: E402

규칙표경로 = os.path.join(여기, "판단규칙표.json")
시나리오들 = ("비관", "기준", "낙관")
선택값들 = ("미적용", "셋째해부터", "전구간")
결과이름 = "기저율보정.json"
결과형식 = "기저율보정/1"
허용 = 1e-12                                          # 배율 되풀이를 멈추는 증가율 차(셈 정밀도. 판단값이 아니다)
최대바퀴 = 40
# Q2 「답」 이 JSON 숫자일 때 이보다 크면(연 50% 넘는 성장) 퍼센트를 그대로 적은 것인지 묻는 경보. 값은 바꾸지 않는 입력 꼴 점검이다
_숫자답경보 = 0.5


def _n(x):
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x) if math.isfinite(x) else None
    return None


def 규칙표읽기(경로=None):
    return json.load(io.open(경로 or 규칙표경로, encoding="utf-8"))


def 카드(표, 번호):
    return next((c for c in 표["카드"] if c["번호"] == 번호), None)


def 파일해시(p):
    try:
        with io.open(p, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:16]
    except OSError:
        return None


def _읽기(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None


# ── 엔진 · 회계연도 축 ──────────────────────────────────

def 엔진셈(가정):
    """세 시나리오 결과. 엔진 경보는 화면에 내지 않는다. 못 돌면 예외."""
    import dcf엔진 as e                               # noqa: PLC0415
    g = copy.deepcopy(가정)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        e.검증하고죽기(g, 경보출력=False)
        return e.세시나리오(g)


def 연간축(결과):
    """돌려줌: {"해": [Y0, Y1..YN], "열": {Y: 연간예측 열 ID}, "예측열": [...], "영구": 열 ID}. 연간 예측 열이 없으면 None."""
    속 = 결과["기간"]["속성"]
    연간 = [c for c, a in 속.items() if a.get("종류") == "연간예측"]
    if not 연간:
        return None
    해 = [int(속[c]["회계연도"]) for c in 연간]
    return {"해": [해[0] - 1] + 해, "열": dict(zip(해, 연간)),
            "예측열": [c for c, a in 속.items() if a.get("구분") == "예측"],
            "영구": 결과["기간"]["자리"].get("영구")}


def 해매출(결과):
    """{회계연도: 매출 합}. 4번 54 를 영구 열을 빼고 회계연도로 더한다."""
    줄 = (결과.get("4.Sales") or {}).get("54") or {}
    합 = {}
    for c, a in 결과["기간"]["속성"].items():
        if a.get("구분") == "영구기간" or a.get("회계연도") is None:
            continue
        합[int(a["회계연도"])] = 합.get(int(a["회계연도"]), 0.0) + (_n(줄.get(c)) or 0.0)
    return 합


def 성장(결과, a, b):
    """연간 축의 a 번째 해에서 b 번째 해까지 매출 연평균 증가율(0 = 앞 회계연도 · 「끝」 = 마지막 예측 해). 못 세면 None."""
    축 = 연간축(결과)
    if not 축:
        return None
    N = len(축["해"]) - 1
    a = N if a == "끝" else int(a)
    b = N if b == "끝" else int(b)
    if not (0 <= a < b <= N):
        return None
    해 = 해매출(결과)
    x, y = 해.get(축["해"][a]), 해.get(축["해"][b])
    if not x or y is None or x <= 0 or y <= 0:
        return None
    return (y / x) ** (1.0 / (b - a)) - 1.0


# ── 기준 부류 · k ──────────────────────────────────────

def 나라(가정, 표):
    j09 = 카드(표, "J09")
    통 = ("%s" % ((가정.get("메타") or {}).get("표시통화") or "")).upper()
    return (j09["문턱"]["통화나라"].get(통) if j09 else None), (j09["문턱"]["목표"] if j09 else {})


def 국내표말(집단):
    """국내표 줄의 쉬운 말. 같은 규모 줄이면 「비슷한 크기」, 모자라 전체로 내려갔으면 「전체」 라고 말한다."""
    if ("%s" % (집단 or "")).startswith("같은 규모"):
        return "비슷한 크기 국내 상장사들이 실제로 낸 성적"
    return "국내 상장사 전체가 실제로 낸 성적(비슷한 크기 회사가 적어 전체로 봄)"


def 국내표부류(가정, 문, 까닭, 원료):
    """회차 패널 산출이 없을 때 키트에 실린 국내 공시 분위표(규칙표 문턱 `국내표`)로 기준 부류를 세운다. 못 세면 None(책 값으로 간다)."""
    설 = 문.get("국내표") or {}
    통 = ("%s" % ((가정.get("메타") or {}).get("표시통화") or "")).upper()
    if not 설.get("파일") or 통 != ("%s" % 설.get("통화") or "").upper():
        return None
    import 기저율표 as 표모듈                                 # noqa: PLC0415
    p = os.path.join(여기, 설["파일"])
    t = 표모듈.표읽기(p)
    상한, 판 = 표모듈.고르기(t, (가정.get("메타") or {}).get("평가기준일"))
    if 판 is None:
        return None
    규모, 원, 해 = 표모듈.규모찾기(가정, t)
    최소 = int(문["최소관측"])
    r5 = 표모듈.성장줄(판, int(문["창년"]), 규모, 최소)
    if not r5:
        return None
    r첫 = 표모듈.성장줄(판, int(문["첫두해기저창"]["패널"]), 규모 if r5["집단"] != "전체" else None, 최소)
    if r첫 and r첫["집단"] != r5["집단"]:
        r첫 = None
    q = {k: _n(r5.get(k)) for k in ("q10", "q25", "q50", "q75", "q90")}
    출 = t.get("출처") or {}
    return {"출처": "국내표", "이름": "%s(%d년 창)" % (r5["집단"], r5["창(년)"]), "관측수": r5.get("관측수"),
            "q": q, "기저": q["q50"], "연기저": _n(r첫["q50"]) if r첫 else q["q50"],
            "연기저창": "%s년 창" % (r첫["창(년)"] if r첫 else r5["창(년)"]),
            "상태": "국내 상장사 공시 %s~%s 사업연도 가운데 %d 까지(받은날 %s) · 명목" % (
                (출.get("사업연도") or ["?"])[0], (출.get("사업연도") or ["?", "?"])[-1], 상한, 출.get("받은날")),
            "물가": None, "규모": 규모, "규모매출": 원, "규모해": 해, "사업연도상한": 상한,
            "근거글": "%s(키트에 실린 공시 요약 표, %d 사업연도까지)" % (국내표말(r5["집단"]), 상한),
            "원료": dict(원료, **{설["파일"]: 파일해시(p) or "없음"})}


def 기준부류(가정, 회차, 표):
    """돌려줌: {출처, 이름, 관측수, q(5년 분위 · 없으면 q50 만), 연기저(첫 두 해 기저), 연기저창, 상태, 물가, 근거글, 원료}."""
    카 = 카드(표, "Q2-보정")
    문 = 카["문턱"]
    p = os.path.join(회차, "_raw", "기저율.json")
    j = _읽기(p)
    원료 = {"_raw/기저율.json": 파일해시(p) or "없음"}
    까닭 = "기저율.json 없음"
    if isinstance(j, dict) and not j.get("해당없음"):
        줄들 = [r for r in (j.get("분위표") or []) if isinstance(r, dict)]
        최소 = int(문["최소관측"])

        def 고르기(창):
            후 = [r for r in 줄들 if r.get("창(년)") == 창 and _n(r.get("q50")) is not None and (r.get("관측수") or 0) >= 최소]
            규 = [r for r in 후 if ("%s" % r.get("집단")).startswith("같은 규모")]
            return (규 or [r for r in 후 if r.get("집단") == "전체"] or [None])[0]
        r5 = 고르기(int(문["창년"]))
        if r5:
            r첫 = next((r for r in 줄들 if r.get("창(년)") == int(문["첫두해기저창"]["패널"]) and r.get("집단") == r5.get("집단")
                       and _n(r.get("q50")) is not None and (r.get("관측수") or 0) >= 최소), None)
            q = {k: _n(r5.get(k)) for k in ("q10", "q25", "q50", "q75", "q90")}
            return {"출처": "패널", "이름": "%s(%d년 창)" % (r5.get("집단"), r5.get("창(년)")), "관측수": r5.get("관측수"),
                    "q": q, "기저": q["q50"], "연기저": _n(r첫["q50"]) if r첫 else q["q50"],
                    "연기저창": "%s년 창" % (r첫["창(년)"] if r첫 else r5.get("창(년)")), "상태": "키트 기저율.py 패널 산출(명목)",
                    "물가": None, "근거글": "가정 곁 _raw/기저율.json 분위표", "원료": 원료}
        까닭 = "기저율.json 에 관측 %d 이상인 5년 창 집단이 없다" % 최소
    elif isinstance(j, dict):
        까닭 = "기저율.json 해당 없음(%s)" % ("%s" % j.get("해당없음"))[:80]
    표부류 = 국내표부류(가정, 문, 까닭, 원료)
    if 표부류:
        return 표부류
    대 = 문["대체자료"]
    나, 목표들 = 나라(가정, 표)
    π = _n(목표들.get(나)) if 나 else None
    if π is None:
        return {"출처": "없음", "이름": None, "관측수": None, "q": {}, "기저": None, "연기저": None, "연기저창": None,
                "상태": "표시통화 나라의 물가 목표치가 없어 책 값을 명목으로 옮기지 못했다", "물가": None, "근거글": 까닭, "원료": 원료}
    실 = 대["실질중앙"]
    명 = {k: (1 + float(v)) * (1 + π) - 1 for k, v in 실.items()}
    창 = "%d" % int(문["창년"])
    첫창 = "%s" % 문["첫두해기저창"]["책"]
    return {"출처": "책", "이름": 대["짧은이름"], "책이름": 대["이름"], "관측수": None, "q": {"q50": 명[창]}, "기저": 명[창], "연기저": 명[첫창],
            "연기저창": "%s년" % 첫창, "상태": "%s · 실질 값 + 물가 %s 로 명목 환산(%s)" % (대["확인"], "%.1f%%" % (π * 100), 대["명목환산"]),
            "물가": π, "근거글": "패널 없음(%s). 같은 크기 회사 패널 없음, 책 값 사용" % 까닭, "원료": 원료}


def 지평상관(회차, 표, 가정=None):
    """매출 성장 지평별 순위상관 {h: r}. 패널을 읽는 자리는 이 함수 하나다(패널 파일 꼴이 바뀌면 여기만 고친다).
    차례: 회차 지속성 산출, 키트 국내 공시 분위표(가정이 주어지고 표시통화가 문턱 `국내표.통화` 일 때. 평가기준일에 이미 나와 있었을
    사업연도까지의 판, 같은 집단 「그해」 값, 관측 최소관측 이상만), 대체 값.
    돌려줌: ({h(정수): r}, 출처 「패널」 · 「국내표」 · 「대체」, 글, 원료 {상대경로: 해시})."""
    설 = 카드(표, "Q2-보정")["문턱"]["지평상관"]
    상대 = 설["패널파일"]
    p = os.path.join(회차, *상대.split("/"))
    j = _읽기(p)
    원료 = {상대: 파일해시(p) or "없음"}
    if isinstance(j, dict):
        변 = next((x for x in (j.get("변수") or []) if isinstance(x, dict) and x.get("이름") == 설["패널변수"]), None)
        전 = next((g for g in ((변 or {}).get("집단") or []) if isinstance(g, dict) and g.get("집단") == 설["패널집단"]), None)
        rc = {}
        for h, v in ((전 or {}).get("순위상관") or {}).items():
            if _n(v) is not None and "%s" % h and ("%s" % h).isdigit():
                rc[int(h)] = _n(v)
        if rc:
            return rc, "패널", "%s %s %s 집단 지평별 순위상관(%s)" % (상대, 설["패널변수"], 설["패널집단"],
                                                          " · ".join("%d년 %.4f" % (h, rc[h]) for h in sorted(rc))), 원료
    국 = 국내표상관(가정, 카드(표, "Q2-보정")["문턱"], 설["패널집단"]) if 가정 is not None else None
    if 국:
        rc, 상한, 파일, 해시 = 국
        원료[파일] = 해시
        return rc, "국내표", "국내 상장사들에서 올해 매출 성장이 몇 해 뒤 성장을 얼마나 알려 주었나(%d 사업연도까지, %s 집단, %s)" % (
            상한, 설["패널집단"], " · ".join("%d년 %.4f" % (h, rc[h]) for h in sorted(rc))), 원료
    대 = {int(h): float(v) for h, v in 설["대체"].items()}
    return 대, "대체", "패널 지평 상관 없음. 대체 값 %s(%s)" % (" · ".join("%d년 %.2f" % (h, 대[h]) for h in sorted(대)), 설["대체출처"]), 원료


def 국내표상관(가정, 문, 집단):
    """키트 국내 공시 분위표에서 평가기준일 판의 지평별 「그해」 순위상관. 못 읽으면 None. 돌려줌: ({h: r}, 사업연도 상한, 파일 이름, 해시)."""
    설 = 문.get("국내표") or {}
    통 = ("%s" % ((가정.get("메타") or {}).get("표시통화") or "")).upper()
    if not 설.get("파일") or 통 != ("%s" % 설.get("통화") or "").upper():
        return None
    import 기저율표 as 표모듈                                 # noqa: PLC0415
    p = os.path.join(여기, 설["파일"])
    상한, 판 = 표모듈.고르기(표모듈.표읽기(p), (가정.get("메타") or {}).get("평가기준일"))
    if 판 is None:
        return None
    rc = {}
    for h in range(1, int(문["창년"]) + 1):
        r, n = 표모듈.순위상관(판, h, 집단)
        if _n(r) is not None and (n or 0) >= int(문["최소관측"]):
            rc[h] = _n(r)
    return (rc, 상한, 설["파일"], 파일해시(p) or "없음") if rc else None


def _보간(rc, h):
    지 = sorted(rc)
    if h <= 지[0]:
        return rc[지[0]]
    if h >= 지[-1]:
        return rc[지[-1]]
    lo = max(x for x in 지 if x <= h)
    hi = min(x for x in 지 if x >= h)
    return rc[lo] if lo == hi else rc[lo] + (rc[hi] - rc[lo]) * (h - lo) / (hi - lo)


def k지평(회차, 표, N, 가정=None):
    """지평 1..N 의 k_h. 돌려줌: ({h: k_h}, 글, 원료). N 이 없으면 창년까지. 가정을 주면 국내 공시 분위표도 본다(지평상관)."""
    문 = 카드(표, "Q2-보정")["문턱"]
    rc, 출, 글, 원료 = 지평상관(회차, 표, 가정)
    N = int(N or 문["창년"])
    k = {h: min(float(문["k상한"]), max(float(문["k하한"]), _보간(rc, h))) for h in range(1, N + 1)}
    return k, "%s. 해마다 [%s, %s] 로 묶음(%s)" % (글, 문["k하한"], 문["k상한"], 출), 원료


def 해보정(기저, 사람값, k):
    """{h: 기저 + k_h × (사람값 - 기저)}."""
    return {h: 기저 + kh * (사람값 - 기저) for h, kh in k.items()}


def 뒤평균(보, N):
    """셋째 해부터 N 째 해까지 해마다 보정의 기하평균(공개 보정값). N < 3 이면 셋째 해 값."""
    hs = [h for h in range(3, N + 1) if h in 보] or [min(3, max(보))]
    곱 = 1.0
    for h in hs:
        곱 *= 1.0 + 보[h]
    return 곱 ** (1.0 / len(hs)) - 1.0


# ── 사람 답 ─────────────────────────────────────────────

def _근거확인(회차, 근거, 자리, 키=None):
    """돌려줌: (참거짓, 까닭, {상대경로: 해시}). 키(사람답 칸 · 「매출성장」)의 질문 번호(「Q2」)로 시작하는 답 줄이 `## 원문` 에 있으면
    파일 전체가 아니라 그 답 줄의 해시를 적는다({상대경로#Q2: 줄해시}) — 같은 파일에 다른 답 줄을 더해도 모형 닫힘이 다시 열리지 않는다."""
    상대 = ("%s" % (근거 or "")).strip().replace("\\", "/")
    if not 상대:
        return False, "근거 파일이 적히지 않았다", {}
    if not 상대.startswith(자리) or ".." in 상대.split("/"):
        return False, "근거가 %s 아래가 아니다(%s)" % (자리, 상대), {}
    p = os.path.join(회차, *상대.split("/"))
    h = 파일해시(p)
    if not h:
        return False, "근거 파일이 없다(%s)" % 상대, {상대: "없음"}
    if 키:
        import 닫힘판정 as _닫                              # noqa: PLC0415
        try:
            글 = io.open(p, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            글 = ""
        for 표 in (_닫.질문번호(키), 키):
            줄 = _닫.답줄찾기(글, 표) if 표 else None
            if 줄:
                return True, "근거 답 줄 있음(%s)" % 표, {"%s#%s" % (상대, 표): _닫.줄해시(줄)}
    return True, "근거 파일 있음", {상대: h}


def 사람답(가정, 회차, 표, 부류):
    """매출성장 답. 돌려줌: {있음, 답꼴, 사람값, 까닭, 한줄, 근거, 판정, 멈춤, 원료, 경보}. 블록이 없으면 있음 = False."""
    카 = 카드(표, "Q2-보정")
    문 = 카["문턱"]
    답 = ((가정.get("판단모형") or {}).get("사람답") or {}).get("매출성장")
    낸 = {"있음": False, "답꼴": None, "사람값": None, "까닭": [], "한줄": "", "근거": None, "판정": "답 없음(옛 동작)", "멈춤": False,
          "원료": {}, "경보": []}
    if 답 is None:
        return 낸
    낸["있음"] = True
    if not isinstance(답, dict):
        낸.update(판정="답 꼴이 사전이 아니다", 멈춤=True)
        return 낸
    import 닫힘판정 as _닫                                  # noqa: PLC0415
    원사람답 = 답
    답, 못푼 = _닫.매출성장답풀기(답)                  # 한 가지 답 꼴 {"답": 「연 4%」 · 「(다)」 · 0.04 …}을 옛 꼴로. 옛 꼴은 그대로
    됨, 까, 원 = _근거확인(회차, 답.get("근거"), 문["근거자리"], "매출성장")
    낸.update(근거=답.get("근거"), 원료=원, 답꼴=답.get("답꼴"), 한줄="%s" % (답.get("한줄") or ""))
    if 못푼:
        낸.update(판정=못푼, 멈춤=True)
        return 낸
    원답 = (원사람답 or {}).get("답") if isinstance(원사람답, dict) else None
    if isinstance(원답, (int, float)) and not isinstance(원답, bool) and abs(원답) > _숫자답경보:
        낸["경보"].append("「답」 숫자 %s 는 연 %s%% 로 읽었다. 연 4%% 를 뜻했다면 0.04 나 「연 4%%」 로 적는다" % (원답, "{:g}".format(원답 * 100)))
    까닭들 = 답.get("까닭") or []
    까닭들 = 까닭들 if isinstance(까닭들, list) else [까닭들]
    낸["까닭"] = ["%s" % x for x in 까닭들]
    if not 됨:
        낸.update(판정="사람 답 근거 확인 실패: %s" % 까, 멈춤=True)
        return 낸
    밖 = [x for x in 낸["까닭"] if x not in 문["까닭목록"]]
    if 밖:
        낸["경보"].append("까닭 목록 밖의 낱말: %s" % " · ".join(밖))
    if "인수" in 낸["까닭"]:
        낸["경보"].append("인수 몫은 유기 성장이 아니라 기저율 비교에서 뺀다")
    꼴 = 답.get("답꼴")
    if 꼴 == "숫자":
        v = _n(답.get("사람값"))
        lo, hi = 문["값범위"]
        if v is None or not (float(lo) <= v <= float(hi)):
            낸.update(판정="사람값이 연 비율 꼴이 아니다(12%% 는 0.12 · 범위 %s ~ %s)" % (lo, hi), 멈춤=True)
            return 낸
        낸.update(사람값=v, 판정="숫자 답")
    elif 꼴 == "띠":
        띠 = ("%s" % (답.get("띠") or "")).strip() or None
        띠 = (문.get("띠별칭") or {}).get(띠, 띠)          # 쉬운 말: 투자자 화면의 말(아래쪽 · 가운데 · 위쪽)을 키(하위 · 중간 · 상위)로
        q키 = 문["띠분위"].get(띠)
        if not q키:
            낸.update(판정="띠 이름이 규칙표 띠분위에 없다(%s)" % 띠, 멈춤=True)
            return 낸
        v = (부류.get("q") or {}).get(q키)
        if v is None:
            낸.update(판정="기준 부류에 %s 분위가 없어 띠 「%s」 의 값이 서지 않는다. 숫자로 답을 받는다" % (q키, 띠), 멈춤=True)
            return 낸
        낸.update(사람값=v, 판정="띠 「%s」 = 기준 부류 %s" % (띠, q키))
    elif 꼴 == "무응답":
        if 부류.get("기저") is None:
            낸.update(판정="무응답인데 기준 부류 중앙값이 없다", 멈춤=True)
            return 낸
        낸.update(사람값=부류["기저"], 판정="무응답. 기준 부류 5년 중앙값을 기본으로 씀")
    else:
        낸.update(판정="답꼴이 띠 · 숫자 · 무응답이 아니다(%s)" % 꼴, 멈춤=True)
        return 낸
    q90 = (부류.get("q") or {}).get(문["개연성낮음분위"])
    if q90 is not None and 낸["사람값"] >= q90:
        낸["경보"].append("가능하나 개연성 낮음. 그런 회사는 같은 크기에서 열에 하나 이하")
    return 낸


def 매출구분답(가정, 회차, 표):
    """Q1. 돌려줌: {있음, 답, 판정, 멈춤, 원료, 구분수}. 이 판은 구조를 바꾸지 않고 맞는지만 본다."""
    카 = 카드(표, "Q1-구분")
    문 = 카["문턱"]
    구분 = [x for x in ((가정.get("구조") or {}).get("매출구분") or []) if isinstance(x, dict)]
    번호들 = {int(x.get("번호") or 0) for x in 구분}
    답 = ((가정.get("판단모형") or {}).get("사람답") or {}).get("매출구분")
    낸 = {"있음": 답 is not None, "답": 문["기본"], "판정": "답 없음. 기본(%s)" % 문["기본"], "멈춤": False, "원료": {}, "구분수": len(구분)}
    if 답 is None:
        return 낸
    if not isinstance(답, dict):
        낸.update(판정="답 꼴이 사전이 아니다", 멈춤=True)
        return 낸
    됨, 까, 원 = _근거확인(회차, 답.get("근거"), 문["근거자리"], "매출구분")
    낸["원료"] = 원
    if not 됨:
        낸.update(판정="사람 답 근거 확인 실패: %s" % 까, 멈춤=True)
        return 낸
    import 닫힘판정 as _닫                                  # noqa: PLC0415
    a = _닫.답풀기("매출구분", 답.get("답"))             # 표지 「(가)」 · 선택지 글도 읽는다
    if a not in 문["답들"]:
        낸.update(판정="답이 %s 가운데가 아니다(%s)" % (" · ".join(문["답들"]), a), 멈춤=True)
        return 낸
    낸["답"] = a
    if a == "이대로":
        낸["판정"] = "공시 갈래 그대로. 지금 구조와 같음"
    elif a == "합친다":
        묶 = 답.get("합칠") or []
        틀 = [x for 무리 in 묶 for x in (무리 if isinstance(무리, list) else [무리]) if int(x) not in 번호들]
        if not 묶 or 틀:
            낸.update(판정="합칠 갈래 번호가 지금 구조에 없다(%s)" % 틀, 멈춤=True)
        else:
            낸["판정"] = "구조 변경 필요(합침 %s). 매출구분초안.py 로 구조를 다시 짓는다" % 묶
    else:
        나눌 = 답.get("나눌") or []
        틀 = [x.get("번호") for x in 나눌 if not isinstance(x, dict) or int(x.get("번호") or 0) not in 번호들]
        새 = sum(len(x.get("새이름") or []) for x in 나눌 if isinstance(x, dict))
        if not 나눌 or 틀:
            낸.update(판정="나눌 갈래 번호가 지금 구조에 없다(%s)" % 틀, 멈춤=True)
        elif len(번호들) - len(나눌) + 새 > int(문["갈래상한"]):
            낸.update(판정="나눈 뒤 갈래가 %d 개를 넘는다" % int(문["갈래상한"]), 멈춤=True)
        else:
            낸["판정"] = "구조 변경 필요(나눔). 비중은 모형이 공시 · 리포트에서 찾는다. 매출구분초안.py 로 구조를 다시 짓는다"
    return 낸


# ── 닻(J03-R) ──────────────────────────────────────────

def _추세B(가정, 가정경로):
    관 = ((가정.get("관측") or {}).get("근거리추세") or {})
    if isinstance(관, dict) and _n(관.get("추세B")) is not None:
        return _n(관["추세B"]), "관측.근거리추세.추세B(%s)" % (관.get("출처") or "출처 미기재")
    try:
        import 자체검사 as 검                          # noqa: PLC0415
        옛 = 검._가정곳
        검._가정곳 = 가정경로
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return 검.근거리추세(copy.deepcopy(가정))
        finally:
            검._가정곳 = 옛
    except Exception as e:                               # noqa: BLE001
        return None, "추세 B 를 못 셌다(%s)" % type(e).__name__


def _해이름(v):
    s = "%s" % (v or "")
    d = "".join(ch for ch in s if ch.isdigit())
    return int(d[:4]) if len(d) >= 4 else None


def 추세B해(가정, R기준):
    """추세 B 가 잰 회계연도. 관측.근거리추세.해가 있으면 그 해, 없으면 엔진 기준일 열(재무기준일이 든 열)의 회계연도."""
    관 = ((가정.get("관측") or {}).get("근거리추세") or {})
    if isinstance(관, dict) and _해이름(관.get("해")):
        return _해이름(관["해"])
    c = R기준["기간"]["자리"].get("기준일")
    a = R기준["기간"]["속성"].get(c) or {}
    return int(a["회계연도"]) if a.get("회계연도") is not None else None


def 사이클인가(가정, 가정경로):
    """사람 사이클 답(사람 답 파일이 선 것)이 있으면 그 답, 없으면 `정상화.사이클판정`. 돌려줌: 참 · 거짓 · None.
    사람 칸은 판단모형 `_사이클` 과 같은 규칙(`닫힘판정.사람칸읽기`)으로 읽는다. 근거 없는 옛 문자열은 받지 않는다."""
    import 닫힘판정 as _닫                                  # noqa: PLC0415
    원 = ((가정.get("판단모형") or {}).get("사람답") or {}).get("사이클")
    회차 = os.path.dirname(os.path.abspath(가정경로)) if 가정경로 else None
    사람 = _닫.사람칸읽기(원, 회차, "사이클")[0]
    if 사람 in ("예", "아니오"):
        return 사람 == "예"
    try:
        import 정상화 as _정                               # noqa: PLC0415
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return _정.사이클판정(copy.deepcopy(가정), 가정경로).get("사이클")
    except Exception:                                    # noqa: BLE001
        return None


종류_고친답 = "고친 답"            # 재료 없는 해의 종류 글(J03-R 공개 문구로 간다). 사람이 준 값과 고친 값을 가른다
종류_답그대로 = "투자자 답 그대로"
자료없는종류 = ("현행", 종류_고친답, 종류_답그대로)


def 자료없음처리(가정, 카):
    """J03-R 선택지. 새 키(첫두해자료없음)가 먼저, 없으면 옛 키(닻없음처리)를 옛값 표로 옮겨 읽는다. 둘 다 없거나 모르는 값이면 기본."""
    s = 카["선택지"]
    고 = ((가정.get("판단모형") or {}).get("선택") or {})
    v = 고.get("J03-R.%s" % s["키"])
    if v in s["값들"]:
        return v
    v = (s.get("옛값") or {}).get(고.get("J03-R.%s" % s.get("옛키")))
    return v if v in s["값들"] else s["기본"]


def _해값(뒤값, t):
    return 뒤값.get(t) if isinstance(뒤값, dict) else 뒤값


def 닻들(가정, 가정경로, 표, 축, 해매, 뒤값, R기준=None):
    """첫 두 해의 닻. 돌려줌: {1: {값, 종류, 출처}, 2: {...}, "추세B": (값, 출처), "추세B해", "추세B쓰임"}. 재료가 없는 해는 종류 「사람값」(값 = 뒤값).
    뒤값 = 그 선택지의 해마다 값(미적용은 사람값 한 값, 보정이면 {t: 그 해 보정}). 추세 B 는 잰 해가 첫 예측 해와 같을 때만 그 해에 쓰고(둘째 해는 추세 B 와 뒤값의
    감쇠 가운데), 잰 해가 둘째 예측 해면 그 해에만 쓴다. 잰 해가 앞 회계연도(잔여 열이 든 해)면 쓰지 않는다(그 해 성장이 평가 모형에 이미 들어 있다).
    사이클 판정이 「예」 이고 규칙표 「사이클이면추세B」 가 「안씀」 이면 쓰지 않는다."""
    카 = 카드(표, "J03-R")
    문 = 카["문턱"]
    s = 카["선택지"]
    없음처리 = 자료없음처리(가정, 카)
    평가 = "%s" % ((가정.get("메타") or {}).get("평가기준일") or "")
    관 = 가정.get("관측") or {}
    tB, tB출 = _추세B(가정, 가정경로)
    원tB = tB
    tY = 추세B해(가정, R기준) if R기준 is not None else None
    쓰임 = "재료 없음"
    if tB is not None:
        if not 축 or tY not in 축["해"][1:3]:
            쓰임 = "잰 해 %s 가 첫 두 예측 해가 아니라 쓰지 않음(그 해 성장은 평가 모형에 이미 들어 있다)" % tY
            tB = None
        elif 문.get("사이클이면추세B") == "안씀" and 사이클인가(가정, 가정경로):
            쓰임 = "사이클 판정 예라 쓰지 않음"
            tB = None
        else:
            쓰임 = "잰 해 %s 에 씀" % tY
    낸 = {"추세B": (원tB, tB출), "추세B해": tY, "추세B쓰임": 쓰임}
    for t in (1, 2):
        if not 축 or t >= len(축["해"]):
            continue
        Y = 축["해"][t]
        고 = None
        for 닻 in 문["닻순서"]:
            if 닻 == "가이던스":
                for x in 관.get("가이던스") or []:
                    if not isinstance(x, dict) or _해이름(x.get("기간")) != Y:
                        continue
                    if 평가 and "%s" % (x.get("공표일") or "9999") > 평가:
                        continue
                    lo, hi = _n(x.get("하한")), _n(x.get("상한"))
                    if lo is not None and hi is not None:
                        고 = {"값": (lo + hi) / 2.0, "종류": "가이던스", "출처": "%s" % (x.get("출처") or "출처 미기재")}
                        break
            elif 닻 == "수주잔고":
                for x in 관.get("수주잔고") or []:
                    if not isinstance(x, dict) or _해이름(x.get("기간")) != Y:
                        continue
                    v = _n(x.get("증가율"))
                    앞 = 해매.get(축["해"][t - 1]) if t == 1 else None
                    if v is None and _n(x.get("매출")) is not None and 앞:
                        v = _n(x.get("매출")) / 앞 - 1
                    if v is not None:
                        고 = {"값": v, "종류": "수주잔고", "출처": "%s" % (x.get("출처") or "출처 미기재")}
                        break
            elif 닻 == "추세B" and tB is not None:
                if Y == tY:
                    고 = {"값": tB, "종류": "추세B", "출처": tB출}
                elif t == 2 and 축["해"][1] == tY and _해값(뒤값, 2) is not None:
                    고 = {"값": tB + float(문["감쇠"]) * (_해값(뒤값, 2) - tB), "종류": "추세B 감쇠", "출처": tB출}
            if 고:
                break
        if not 고 and 없음처리 == "엔진값그대로":
            앞, 지금 = 해매.get(축["해"][t - 1]), 해매.get(Y)
            고 = {"값": (지금 / 앞 - 1.0) if 앞 and 지금 is not None else None, "종류": "현행",
                 "출처": "회사 전망 · 받아 둔 주문 · 최근 추세 없음. 지금 엔진의 그 해 증가율(배율 1)"}
        고친 = isinstance(뒤값, dict)                        # 보정 선택지면 그 해 고친 값, 미적용이면 투자자 답 그대로
        낸[t] = 고 or {"값": _해값(뒤값, t), "종류": 종류_고친답 if 고친 else 종류_답그대로,
                     "출처": "회사 전망 · 받아 둔 주문 · 최근 추세 없음. %s" % ("투자자 답을 비슷한 회사 실적 쪽으로 고친 그 해 값" if 고친 else "투자자 답 그대로")}
    return 낸


# ── 목표 · 배선 ─────────────────────────────────────────

def 목표(선택, 사람값, 보정값, 닻, 연기저, k, 해마다=None):
    """돌려줌: {1: g, 2: g, "뒤": g} 와 보정 선택지면 셋째 해부터 {t: g}. 값이 None 인 해는 빠진다.
    k = {t: k_t}(한 값이면 모든 해 같은 값). 해마다 = {t: 그 해 보정}(셋째 해부터 해마다 목표). 없으면 「뒤」 연평균만."""
    낸 = {}
    for t in (1, 2):
        a = (닻.get(t) or {}).get("값")
        if a is None:
            continue
        자료없음 = (닻.get(t) or {}).get("종류") in 자료없는종류    # 재료 없는 해: 엔진 값 그대로이거나 이미 그 해 성장 답 값(보정을 거듭 대지 않는다)
        kt = k.get(t) if isinstance(k, dict) else k
        낸[t] = (연기저 + kt * (a - 연기저)) if (선택 == "전구간" and 연기저 is not None and not 자료없음 and kt is not None) else a
    뒤 = 사람값 if 선택 == "미적용" else 보정값
    if 뒤 is not None:
        낸["뒤"] = 뒤
    if 선택 != "미적용" and 해마다:
        for t, g in 해마다.items():
            if t >= 3 and g is not None:
                낸[t] = g
    return 낸


def 옮길줄(가정):
    """[(구분 번호, 종류 「증가율」 · 「수준」, 줄 번호)]. 합계 경로(상위)는 뺀다."""
    낸 = []
    for x in ((가정.get("구조") or {}).get("매출구분") or []):
        if not isinstance(x, dict):
            continue
        s = int(x.get("번호") or 0)
        경 = x.get("경로") or "증가율"
        if 경 == "증가율":
            낸.append((s, "증가율", "70" if s == 6 else "%d" % (30 + 8 * (s - 1))))
        elif 경 == "수준":
            량 = ["%d" % (600 + 10 * s), "%d" % (600 + 10 * s + 1)]
            if s == 6:
                낸.append((s, "수준", "%d" % (600 + 10 * s + 4)))   # 기타(수준): 매출 조정 계수(비면 1). 물량이 없다
            elif (x.get("판매량산정") or "직접") == "직접" and _행칸(가정, 량[0]):
                낸.append((s, "물량", 량[0]))                # 판매량 직접: 물량 줄(기간 평균 · 기말)을 누적 배율로. 물량에 묶인 원가가 따라온다
                if _행칸(가정, 량[1]):
                    낸.append((s, "물량", 량[1]))
            else:
                낸.append((s, "못옮김", x.get("판매량산정") or "직접"))   # 능력 · 저량: 원가 · 능력 · 투자가 따라오게 옮기는 셈이 없다
    return 낸


def _행칸(가정, 줄):
    """줄의 시나리오별 칸 사전 묶음 [(시나리오 키, 사전)]. 공통이면 [("공통", …)]. 줄이 없으면 []."""
    원 = (가정.get("가정") or {}).get(줄)
    if not isinstance(원, dict):
        return []
    if "공통" in 원 and isinstance(원["공통"], dict):
        return [("공통", 원["공통"])]
    return [(s, 원[s]) for s in 시나리오들 if isinstance(원.get(s), dict)]


def 곱하기(가정, m, 축, 줄들, 원래=None):
    """배율 m {t: 배율}을 곱한 사본과 쓴 칸 [[자리, 값]]. 원래 = 배율을 곱할 밑 가정(없으면 가정)."""
    밑 = 원래 if 원래 is not None else 가정
    g = copy.deepcopy(밑)
    칸 = []
    t열 = {축["열"][Y]: t for t, Y in enumerate(축["해"]) if t >= 1}
    누적, 끝누적 = {}, 1.0
    c누 = 1.0
    for c in 축["예측열"]:
        if c in t열:
            c누 *= m.get(t열[c], 1.0)
        누적[c] = c누
    끝누적 = c누
    for s, 종, 줄 in 줄들:
        if 종 == "증가율":
            묶 = _행칸(g, 줄)
            for 시, 칸들 in 묶:
                for c, t in t열.items():
                    v = _n(칸들.get(c))
                    if v is None:
                        continue
                    새 = (1.0 + v) * m.get(t, 1.0) - 1.0
                    칸들[c] = 새
                    칸.append([["가정", 줄, 시, c], 새])
        elif 종 == "물량":
            for 시, 칸들 in _행칸(g, 줄):
                for c in list(칸들):
                    v = _n(칸들.get(c))
                    if v is None or (c not in 누적 and c != 축["영구"]):
                        continue
                    새 = v * (끝누적 if c == 축["영구"] else 누적[c])
                    칸들[c] = 새
                    칸.append([["가정", 줄, 시, c], 새])
        else:
            묶 = _행칸(g, 줄)
            if not 묶:                                   # 줄이 없으면(비면 1) 시나리오마다 새로 짓는다
                g.setdefault("가정", {})[줄] = {시: {} for 시 in 시나리오들}
                묶 = _행칸(g, 줄)
            열들 = list(축["예측열"]) + ([축["영구"]] if 축["영구"] else [])
            for 시, 칸들 in 묶:
                for c in 열들:
                    밑값 = _n(칸들.get(c))
                    밑값 = 1.0 if 밑값 is None else 밑값
                    새 = 밑값 * (끝누적 if c == 축["영구"] else 누적.get(c, 1.0))
                    칸들[c] = 새
                    칸.append([["가정", 줄, 시, c], 새])
    return g, 칸


def 배선(가정, 목, 엔진=엔진셈):
    """목표에 닿는 배율을 찾는다. 돌려줌: (새 가정, 쓴 칸, 달성 {1, 2, 뒤}, 바퀴, 오류 글)."""
    try:
        R = 엔진(가정)["기준"]
    except Exception as e:                               # noqa: BLE001
        return None, [], {}, 0, "엔진이 돌지 않는다(%s)" % type(e).__name__
    축 = 연간축(R)
    if not 축:
        return None, [], {}, 0, "연간 예측 열이 없다"
    N = len(축["해"]) - 1
    줄들 = 옮길줄(가정)
    못 = ["%d(%s)" % (s, 줄) for s, 종, 줄 in 줄들 if 종 == "못옮김"]
    if 못:
        return None, [], {}, 0, "능력 · 저량 구분 %s 은 물량 · 능력 줄로 옮기는 셈이 없어 배선하지 않는다" % " · ".join(못)
    if not 줄들:
        return None, [], {}, 0, "옮길 매출 구분 줄이 없다"
    m = {t: 1.0 for t in range(1, N + 1)}
    달 = {}
    바퀴 = 0
    for 바퀴 in range(1, 최대바퀴 + 1):
        g, 칸 = 곱하기(가정, m, 축, 줄들)
        try:
            R2 = 엔진(g)["기준"]
        except Exception as e:                           # noqa: BLE001
            return None, [], {}, 바퀴, "배율을 곱한 가정으로 엔진이 돌지 않는다(%s)" % type(e).__name__
        해 = 해매출(R2)
        Y = 축["해"]
        달 = {}
        다 = True
        해목 = [t for t in 목 if isinstance(t, int) and 1 <= t <= N]
        for t in sorted(해목):
            a = 해[Y[t]] / 해[Y[t - 1]] - 1.0
            달[t] = a
            if abs(a - 목[t]) > 허용:
                m[t] *= (1.0 + 목[t]) / (1.0 + a)
                다 = False
        if "뒤" in 목 and N >= 3:
            n = N - 2
            a = (해[Y[N]] / 해[Y[2]]) ** (1.0 / n) - 1.0
            달["뒤"] = a
            if any(t >= 3 for t in 해목):              # 셋째 해부터 해마다 목표치가 있으면 연평균은 따라온다(기록만)
                pass
            elif abs(a - 목["뒤"]) > 허용:
                f = (1.0 + 목["뒤"]) / (1.0 + a)
                for t in range(3, N + 1):
                    m[t] *= f
                다 = False
        if 다:
            if all(abs(v - 1.0) <= 허용 for v in m.values()):      # 이미 닿아 있으면 칸을 그대로 둔다(고정점)
                g, 칸 = 곱하기(가정, {}, 축, 줄들)
            return g, 칸, 달, 바퀴, ""
    return None, [], 달, 바퀴, "배율이 %d 바퀴 안에 목표에 닿지 않았다" % 최대바퀴


# ── 한 번에 ─────────────────────────────────────────────

def 닻만(가정, 가정경로, 표, R):
    """고른 선택지의 첫 두 해 닻(J03-R 보기). R = 지금 가정의 세 시나리오 결과."""
    회차 = os.path.dirname(os.path.abspath(가정경로))
    s = 카드(표, "Q2-보정")["선택지"]
    고름 = ((가정.get("판단모형") or {}).get("선택") or {}).get("Q2-보정.%s" % s["키"])
    고름 = 고름 if 고름 in s["값들"] else s["기본"]
    부류 = 기준부류(가정, 회차, 표)
    축 = 연간축(R["기준"])
    N = (len(축["해"]) - 1) if 축 else None
    k, _, k원 = k지평(회차, 표, N, 가정)
    사 = 사람답(가정, 회차, 표, 부류)
    보 = None if (사["사람값"] is None or 부류.get("기저") is None) else 해보정(부류["기저"], 사["사람값"], k)
    뒤값 = 사["사람값"] if (고름 == "미적용" or 보 is None) else 보
    닻 = 닻들(가정, 가정경로, 표, 축, 해매출(R["기준"]), 뒤값, R["기준"])
    return 닻, dict(부류["원료"], **k원, **사["원료"])


def 셈(가정, 가정경로, 표=None, 엔진=엔진셈, 셀변형=True):
    """돌려줌: 요약 사전. 사람 답이 없으면 {"사람": {"있음": False}, …, "선택칸": []}.
    셀변형 = 참이면 세 선택지를 모두 배선해 주당가치를 센다(보기 · 결과 요약 · 레터 · 듀엣). 거짓이면 고른 선택지만."""
    표 = 표 or 규칙표읽기()
    회차 = os.path.dirname(os.path.abspath(가정경로))
    카 = 카드(표, "Q2-보정")
    s = 카["선택지"]
    고름 = ((가정.get("판단모형") or {}).get("선택") or {}).get("Q2-보정.%s" % s["키"])
    고름 = 고름 if 고름 in s["값들"] else s["기본"]
    부류 = 기준부류(가정, 회차, 표)
    사 = 사람답(가정, 회차, 표, 부류)
    낸 = {"형식": 결과형식, "선택": 고름, "부류": 부류, "k": None, "k지평": {}, "k글": "", "사람": 사, "원료": dict(부류["원료"], **사["원료"]),
          "보정값": None, "해보정": {}, "닻": {}, "변형": {}, "선택칸": [], "오류": "", "엔진": {}}
    try:
        R = 엔진(가정)
    except Exception as e:                               # noqa: BLE001
        k, k글, k원 = k지평(회차, 표, None, 가정)
        낸.update(k지평=k, k글=k글, k=k.get(3), 원료=dict(낸["원료"], **k원))
        낸["오류"] = "엔진이 돌지 않는다(%s)" % type(e).__name__
        return 낸
    축0 = 연간축(R["기준"])
    N = (len(축0["해"]) - 1) if 축0 else None
    k, k글, k원 = k지평(회차, 표, N, 가정)
    낸.update(k지평=k, k글=k글, k=k.get(3) if 3 in k else k.get(max(k)), 원료=dict(낸["원료"], **k원))
    낸["엔진"] = {"주당가치": {x: _n(R[x]["요약"].get("주당가치")) for x in 시나리오들},
                "첫해": 성장(R["기준"], 0, 1), "뒤": 성장(R["기준"], 2, "끝")}
    if not 사["있음"] or 사["멈춤"] or 사["사람값"] is None:
        return 낸
    기 = 부류.get("기저")
    if 기 is not None:
        보 = 해보정(기, 사["사람값"], k)
        낸["해보정"] = 보
        낸["보정값"] = 뒤평균(보, N or int(카["문턱"]["창년"]))
        if abs(사["사람값"] - 기) > 1e-12:
            낸["k"] = (낸["보정값"] - 기) / (사["사람값"] - 기)
    축 = 연간축(R["기준"])
    해매 = 해매출(R["기준"])
    문 = 카드(표, "Q2-보정")["문턱"]
    닻모음 = {}
    대상 = 선택값들 if 셀변형 else (고름,)
    for 선 in dict.fromkeys(대상 + (고름,)):
        뒤값 = 사["사람값"] if (선 == "미적용" or 낸["보정값"] is None) else 낸["해보정"]
        닻모음[선] = 닻들(가정, 가정경로, 표, 축, 해매, 뒤값, R["기준"])
    낸["닻"] = 닻모음[고름]
    for 선 in 대상:
        목 = 목표(선, 사["사람값"], 낸["보정값"], 닻모음[선], 부류.get("연기저"), k, 낸["해보정"])
        if 선 != "미적용" and 낸["보정값"] is None:
            낸["변형"][선] = {"목표": 목, "오류": "기준 부류가 없어 보정값이 서지 않는다"}
            continue
        g, 칸, 달, 바퀴, 오류 = 배선(가정, 목, 엔진)
        한 = {"목표": 목, "달성": 달, "바퀴": 바퀴, "오류": 오류, "주당가치": {}}
        if g is not None:
            try:
                R2 = 엔진(g)
                한["주당가치"] = {x: _n(R2[x]["요약"].get("주당가치")) for x in 시나리오들}
                이 = (_n(R["기준"]["요약"].get("영구기간영업이익률")), _n(R2["기준"]["요약"].get("영구기간영업이익률")))
                한["영구이익률"] = 이
                if 이[0] is not None and 이[1] is not None and abs(이[1] - 이[0]) > float(문["이익률급변폭"]):
                    한["오류"] = "이익률 급변: 배선이 영구기간 영업이익률을 %.1f%% 에서 %.1f%% 로 옮긴다(급변폭 %.1f%%p 넘음)" % (
                        이[0] * 100, 이[1] * 100, float(문["이익률급변폭"]) * 100)
            except Exception as e:                       # noqa: BLE001
                한["오류"] = "엔진이 돌지 않는다(%s)" % type(e).__name__
        낸["변형"][선] = 한
        if 선 == 고름:
            낸["선택칸"] = 칸 if (g is not None and not 한["오류"]) else []
    return 낸


def 두값(요):
    """레터 · 듀엣이 싣는 두 주당가치(기준 시나리오). 돌려줌: {"보정": (선택지, 값), "사람": 값, "엔진": 값}."""
    변 = 요.get("변형") or {}
    보선 = 요["선택"] if 요["선택"] != "미적용" else "셋째해부터"

    def v(선):                                            # 멈춘 선택지(능력 · 저량 · 이익률 급변)의 값은 싣지 않는다
        한 = 변.get(선) or {}
        return None if 한.get("오류") else (한.get("주당가치") or {}).get("기준")
    return {"보정": (보선, v(보선)),
            "사람": v("미적용"),
            "엔진": (요.get("엔진") or {}).get("주당가치", {}).get("기준")}


def 네줄(요):
    """설계 2-3 의 네 줄(숫자를 담은 사전). 사람 답이 없으면 None."""
    사 = 요["사람"]
    if not 사.get("있음") or 사.get("사람값") is None:
        return None
    부 = 요["부류"]
    두 = 두값(요)
    if 두["보정"][1] is None or 두["사람"] is None:
        return None
    return {"사람값": 사["사람값"], "까닭": " · ".join(사["까닭"]) or "적지 않음", "답꼴": 사["답꼴"],
            "부류": 부.get("이름"), "부류말": (국내표말(부.get("이름")) if 부.get("출처") == "국내표" else
                                             {"패널": "같은 규모 상장사 패널", "책": "The Base Rate Book 전체 표본"}.get(부.get("출처"), "확인 불가")),
            "관측수": 부.get("관측수"), "q50": (부.get("q") or {}).get("q50"),
            "q75": (부.get("q") or {}).get("q75"), "q90": (부.get("q") or {}).get("q90"), "부류상태": 부.get("상태"),
            "보정값": 요["보정값"], "k": 요["k"], "보정선택": 두["보정"][0], "V보정": 두["보정"][1], "V사람": 두["사람"], "V엔진": 두["엔진"],
            "선택": 요["선택"]}


def 레터요약(가정, 경로):
    """레터 · 듀엣이 같은 함수로 부른다. 경로 = 가정 파일 또는 회차 폴더. 사람 답이 없거나 못 세면 None."""
    if ((가정.get("판단모형") or {}).get("사람답") or {}).get("매출성장") is None or not 경로:
        return None
    p = os.path.join(경로, "가정.json") if os.path.isdir(경로) else 경로
    try:
        return 네줄(셈(가정, p))
    except Exception:                                    # noqa: BLE001
        return None


def _퍼(v):
    return "확인 불가" if v is None else "%.1f%%" % (v * 100)


def _주(v):
    return "확인 불가" if v is None else "{:,.2f}".format(v)


def 찍기(요):
    사, 부 = 요["사람"], 요["부류"]
    print("기준 부류: %s(%s) · 5년 중앙 %s · 첫 두 해 기저 %s(%s)" % (부.get("이름") or "없음", 부.get("출처"), _퍼(부.get("기저")),
                                                     _퍼(부.get("연기저")), 부.get("연기저창") or "-"))
    print("  상태: %s" % 부.get("상태"))
    print("k 지평별 %s (%s)" % (" · ".join("%d년 %.2f" % (h, v) for h, v in sorted((요.get("k지평") or {}).items())), 요["k글"]))
    if 요.get("k") is not None:
        print("k 공개(보정값 - 기저) ÷ (사람값 - 기저) %.3f" % 요["k"])
    print("사람 답: %s · %s · 값 %s" % ("있음" if 사["있음"] else "없음", 사["판정"], _퍼(사["사람값"])))
    for w in 사["경보"]:
        print("  경보 %s" % w)
    if 요["오류"]:
        print("오류 %s" % 요["오류"])
    print("엔진 지금: 첫 해 %s · 셋째 해 이후 연평균 %s · 주당가치 기준 %s" % (_퍼(요["엔진"].get("첫해")), _퍼(요["엔진"].get("뒤")),
                                                       _주((요["엔진"].get("주당가치") or {}).get("기준"))))
    if 요["보정값"] is not None:
        print("보정값 %s(선택 %s)" % (_퍼(요["보정값"]), 요["선택"]))
    for t in (1, 2):
        d = 요["닻"].get(t)
        if d:
            print("닻 %d 해: %s %s(%s)" % (t, d["종류"], _퍼(d["값"]), d["출처"]))
    for 선, 한 in 요["변형"].items():
        목 = 한.get("목표") or {}
        print("%-6s 목표 첫 %s · 둘째 %s · 뒤 연평균 %s · 주당가치 %s %s" % (
            선, _퍼(목.get(1)), _퍼(목.get(2)), _퍼(목.get("뒤")),
            " · ".join(_주((한.get("주당가치") or {}).get(x)) for x in 시나리오들), 한.get("오류") or ""))
    변 = 요["변형"]
    if "전구간" in 변 and "셋째해부터" in 변 and (변["전구간"].get("목표") or {}) == (변["셋째해부터"].get("목표") or {}):
        print("알림 첫 두 해에 보정을 댈 재료(회사 전망 · 받아 둔 주문 · 최근 추세) 또는 연 기저가 없어 전구간이 셋째해부터와 같은 값이다(선택지가 사실상 둘)")


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="매출 성장 답의 기저율 보정과 구분 줄 배선(보기)")
    ap.add_argument("가정")
    ap.add_argument("--낼", action="store_true", help="가정 곁 _raw/기저율보정.json 에도 쓴다(결과 요약)")
    a = ap.parse_args(argv)
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
        표 = 규칙표읽기()
    except (OSError, ValueError) as e:
        sys.stderr.write("가정 · 규칙표를 못 읽었다: %s\n" % e)
        return 입력오류
    요 = 셈(가정, a.가정, 표)
    찍기(요)
    if a.낼:
        p = os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw", 결과이름)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        낼 = {k: v for k, v in 요.items() if k != "선택칸"}
        낼["네줄"] = 네줄(요)
        낼["가정"] = os.path.basename(a.가정)
        io.open(p, "w", encoding="utf-8").write(json.dumps(낼, ensure_ascii=False, indent=1, default=str))
        print("씀 %s" % p)
    return 통과


if __name__ == "__main__":
    sys.exit(main())
