# -*- coding: utf-8 -*-
"""기법검토. 통계 기법 산출을 「기법 검토」 갈래(S)가 읽을 재료로 묶고, 갈래가 적은 검토를 그 재료와 맞댄다.

    python 스크립트/기법검토.py 가정.json            # 재료 짓기. 산출 _raw/기법검토_재료.json · _raw/기법검토_재료.md
    python 스크립트/기법검토.py 가정.json --대조     # _raw/기법검토.json(갈래 산출)을 재료와 맞댄다. 산출 _raw/기법검토_대조.json
    python 스크립트/기법검토.py 가정.json --의견초안 # 검토의견.R-185 초안(닫을 제안 id 와 지문). 산출 _raw/기법검토_의견초안.json(대조 통과 때도 낸다)

왜. 신호 단계(`신호돌리기.py`)는 기법 도구를 기계적으로 돌리고 산출은 자체검사 51 의 경보 목록에 쌓인다. 그 산출을 읽고
  「이 회사의 이 가정에 쓴다 · 쓰지 않는다」 를 적는 눈이 없었다. 그 눈이 S 갈래(`.claude/갈래/S_기법검토.md`)이고 이 도구는 갈래를 거든다.
재료 짓기. 기법 도구마다 한 줄이다. 상태(돌았음 · 건너뜀 · 폴백 · 산출 없음)와 도구가 적은 까닭, 까닭 분류(해당 없음 · 채울 수 있는 재료 ·
  표본 부족), 산출이 적어 둔 크기(목록 길이 · 모수), 제안과 경보 신호, 제안이 닿는 가정 칸과 그 칸의 지금 값, 산출에서 읽히는 사실만으로 다는
  주의 표지. 산출 꼴을 모르는 도구는 풀지 않고 상태와 요약만 싣는다.
재료 이력. 재료를 지을 때마다 재료해시와 기법 줄 해시를 `_raw/기법검토_재료이력.json` 에 남긴다. 검토가 본 재료해시가 지금과 다르면
  대조의 불통 글이 바뀐 기법 줄(산출 · 가정 칸만)과 다시 돌릴 것을 말한다(9차 회차 17번. S 가 본 뒤 가정을 고친 회차).
검토 대조. 재료의 기법마다 판정이 있나, 판정 값이 허용 목록 안인가, 까닭이 비지 않았나, 「반영 권고」 인 제안의 가정 칸이 가정 파일에 있고
  인용한 숫자가 재료와 같은가(지어낸 숫자 차단). 통과하면 반영 권고 자리의 지금 값을 대조 기록에 찍어 둔다(자체검사 72 가 「그대로인가」 를 볼 재료).
값을 정하지 않는다. 가정 파일은 읽기만 한다. 회사 · 업종 이름이 이 도구에 없다.
종료 코드. 0 통과 · 1 발견(대조 불통) · 2 입력오류(가정 · 재료 · 검토 파일 없음 · JSON 깨짐).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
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
from 종료코드 import 통과, 발견, 입력오류           # noqa: E402

재료형식 = "기법검토 재료 1"
검토형식 = "기법검토 1"
대조형식 = "기법검토 대조 1"
재료이름, 재료글이름, 검토이름, 대조이름 = "기법검토_재료.json", "기법검토_재료.md", "기법검토.json", "기법검토_대조.json"
이력이름 = "기법검토_재료이력.json"                  # 9차 회차 17번. 재료해시마다 기법 줄의 해시(대조 불통 때 바뀐 줄을 이름하려고)

판정허용 = ("쓴다", "참고만", "해당 없음", "재료 부족(되돌림)")
권고허용 = ("반영 권고", "미반영 권고", "사람이 정함")
상태허용 = ("돌았음", "건너뜀", "폴백", "산출 없음")

# 설정. 아래 값은 모두 판단값이다(결과를 보기 전에 정했다). 재료 파일의 「설정」 칸에 그대로 찍힌다
설정 = {
    # 검토 대상 기법 도구(신호단계.json 의 산출 이름. 확장자 뺌). 통계 기법이 아닌 조립 · 점검 도구(동인그래프 · 닫힘검사 · 변수카드 …)는 넣지 않는다
    "기법도구": ["상태공간", "코호트", "계절추세", "표현실현", "변화점", "국면", "수축", "계수사전", "이례표시", "기저율", "조합이례도",
             "지속성", "결합민감도", "진실발견", "개체연결", "문장비교", "조항후보", "서술유사도", "유사기업거리"],
    # 까닭 분류 낱말. 까닭 글의 머리(첫 「. 」 앞)에 있으면 그 분류, 없으면 글 전체에서 아래 차례로 찾는다
    "까닭낱말": {"해당 없음": ["해당 없음"],
              "채울 수 있는 재료": ["재료 없음", "없다", "없어", "비었다", "필요하다", "원문 없음", "네트워크", "--받기"],
              "표본 부족": ["표본 부족", "최소"]},
    # 제안의 「자리」 가 가정 칸 번호를 적지 않은 도구 자리 반환 닿는 가정 칸(키트의 칸 뜻. `정상화.py` ⑥ ⑦: 213 영구기간 영업이익률 대조 기준값 · 950 · 951 Normalization 띠)
    "자리이음": {"정상화.정점영구화금지": ["A-213", "A-950", "A-951"],
              "정상화.구조단절후보": ["관측.구조블록시작연도"]},
    "한점국면_점수": 1,            # 국면 하나에 속한 관측 점이 이 수 이하면 표지
    "모수대비_배수": 3.0,          # 관측 점 수가 모수 수의 이 배수 미만이면 표지
    "짧은자료_해": 10,             # 변화점 관측 해가 이 수 미만이면 표지
    "분포끝_자리": [0.1, 0.9],     # 결합민감도의 기준 위치가 이 띠 밖이면 표지
    "경보신호_최대": 12,           # 재료에 싣는 경보 신호 수(넘으면 수만 적는다)
    "글최대": 400,                 # 재료에 싣는 글 한 칸의 최대 글자
    "까닭최소글자": 10,            # 검토의 까닭 글 최소 길이(기본값. 기법검토설정.json 이 이긴다)
    "채울재료최소글자": 4,         # 되돌림.채울재료 최소 길이(기본값. 기법검토설정.json 이 이긴다)
    "수허용": 1e-9,                # 인용 숫자의 상대 허용
    "이력최대": 20,                # 재료이력에 남기는 재료해시 수(판단값 아님 · 보관 한도)
}


def _설정파일읽기():
    """기법검토설정.json 의 {값, 뜻, 근거} 를 설정에 얹는다(4차 회차 9번 — 글자 문턱은 설정 JSON 에 둔다). 못 읽으면 기본값 그대로."""
    try:
        with io.open(os.path.join(여기, "기법검토설정.json"), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return
    for k, v in (d.items() if isinstance(d, dict) else ()):
        if k in 설정 and isinstance(v, dict) and isinstance(v.get("값"), (int, float)):
            설정[k] = v["값"]


_설정파일읽기()


# ── 읽기 ─────────────────────────────────────────────────────────────────────────────────────────

def _읽기(p):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _쓰기(p, d):
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def _수(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _짧게(x, n=None):
    글 = "%s" % (x if x is not None else "")
    n = n or 설정["글최대"]
    return 글 if len(글) <= n else 글[:n] + " …"


def raw자리(가정경로):
    return os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw")


def 단계표():
    """신호단계.json 의 도구 줄 반환 {이름: 줄}. 못 읽으면 빈 dict(재료 짓기는 산출 파일만으로도 돈다)."""
    d = _읽기(os.path.join(여기, "신호단계.json")) or {}
    낸 = {}
    for x in d.get("도구") or ():
        if isinstance(x, dict) and x.get("산출"):
            낸[os.path.splitext(os.path.basename(x["산출"]))[0]] = x
    return 낸


# ── 가정 칸 ──────────────────────────────────────────────────────────────────────────────────────

def _열요약(v):
    """가정 칸의 값 반환 짧은 꼴. {시나리오: {기간: 값}} 은 시나리오마다 [첫 예측 열, 마지막 예측 열, 영구 열]."""
    if not isinstance(v, dict):
        return v
    낸 = {}
    for 시, 열 in v.items():
        if isinstance(열, dict):
            예 = [(k, x) for k, x in 열.items() if k != "TV"]
            낸[시] = {"첫": 예[0][1] if 예 else None, "끝": 예[-1][1] if 예 else None, "영구": 열.get("TV")}
        else:
            낸[시] = 열
    return 낸


def 칸읽기(가정, 칸):
    """가정 칸 하나의 지금 모습 반환 {"칸", "있음", "값", "근거"}.
    「A-n」 은 가정 · 시점가정의 번호 n 과 근거[n], 점 경로(「관측.구조블록시작연도」)는 가정 파일의 그 자리다. 경로의 부모가 있으면 「있음」 이다(빈 칸에 적을 수 있다)."""
    한 = {"칸": 칸, "있음": False, "값": None, "근거": None}
    m = re.fullmatch(r"A-0*(\d+)", "%s" % 칸)
    if m:
        n = m.group(1)
        for 블록 in ("가정", "시점가정"):
            b = 가정.get(블록)
            if isinstance(b, dict) and n in b:
                한["있음"], 한["값"], 한["블록"] = True, _열요약(b[n]), 블록
                break
        근 = (가정.get("근거") or {}).get(n) if isinstance(가정.get("근거"), dict) else None
        if 근 is not None:
            한["근거"] = 근
            한["있음"] = True
        return 한
    조각 = ("%s" % 칸).split(".")
    o = 가정
    for i, k in enumerate(조각):
        if not isinstance(o, dict):
            return 한
        if i == len(조각) - 1:
            한["있음"] = True
            한["값"] = o.get(k)
            return 한
        o = o.get(k)
    return 한


def _칸키(c):
    m = re.fullmatch(r"(?:A-)?0*(\d+)", ("%s" % c).strip())
    return ("A-%s" % m.group(1)) if m else ("%s" % c).strip()


def 칸찾기(자리, 가정):
    """제안 · 신호의 자리 글 반환 닿는 가정 칸 목록. 못 찾으면 [] (「칸 없음」)."""
    글 = "%s" % (자리 or "")
    낸 = []
    for 머리, 칸들 in 설정["자리이음"].items():
        if 글.startswith(머리):
            낸.extend(칸들)
    for n in re.findall(r"A-0*(\d+)", 글):
        낸.append("A-%s" % n)
    # 7차 결함 20. 수축 · 계수사전이 적는 「판단칸 178」 · 「판단 칸 182」 는 그 번호의 가정 칸이다
    for n in re.findall(r"판단\s*칸\s*0*(\d+)", 글):
        낸.append("A-%s" % n)
    # 「213 종착 마진 근거」 · 「851 근거」 처럼 번호 뒤에 근거 · 종착이 붙은 자리는 그 번호가 가정에 있을 때만 잇는다
    있는번 = set("%s" % k for k in list((가정.get("가정") or {})) + list((가정.get("시점가정") or {}))) if isinstance(가정, dict) else set()
    for n in re.findall(r"(?<![\dA-Za-z.\-])0*(\d{2,4})\s*(?:종착|근거)", 글):
        if n in 있는번:
            낸.append("A-%s" % n)
    m = re.match(r"([^\s·()]+(?:\.[^\s·()]+)+)", 글)
    if m and m.group(1).split(".")[0] in 가정 and not 낸:
        낸.append(m.group(1))
    본 = []
    for x in 낸:
        if x not in 본:
            본.append(x)
    return 본


# ── 상태 · 까닭 ──────────────────────────────────────────────────────────────────────────────────

def 까닭분류(글):
    글 = "%s" % (글 or "")
    if not 글.strip():
        return None
    머리 = 글.split(" — ")[0]
    for 범위 in (머리, 글):
        for 분류, 낱말 in 설정["까닭낱말"].items():
            if any(w in 범위 for w in 낱말):
                return 분류
    return "분류 못 함"


def _뿌리재료(이름, 표, raw, 본=None):
    """건너뛴 도구의 재료 선언(신호단계 「재료」 의 「파일:」)을 거슬러, 없는 파일 가운데 다른 도구의 산출이 아닌 것까지 내려간다 반환 [없는 파일 …]."""
    본 = 본 or set()
    if 이름 in 본:
        return []
    본.add(이름)
    산출이름 = {os.path.basename(x["산출"]): k for k, x in 표.items()}
    낸 = []
    for 재 in (표.get(이름) or {}).get("재료") or ():
        if not ("%s" % 재).startswith("파일:"):
            continue
        후보 = 재[3:].split("|")
        if any(os.path.exists(os.path.join(raw, c.replace("/", os.sep))) for c in 후보):
            continue
        for c in 후보:
            윗 = 산출이름.get(os.path.basename(c))
            아래 = _뿌리재료(윗, 표, raw, 본) if 윗 else []
            낸.extend(아래 or ["_raw/%s" % c])
    본2 = []
    for x in 낸:
        if x not in 본2:
            본2.append(x)
    return 본2


def 상태판정(이름, 돌린, 산출, raw, 표):
    """반환 {"상태", "까닭", "까닭분류", "없는것", "실행"}. 까닭은 도구 · 실행기가 적은 글 그대로다."""
    한 = {"상태": None, "까닭": None, "까닭분류": None, "없는것": None, "실행": None}
    판 = (돌린 or {}).get("판정")
    if 돌린:
        한["실행"] = {k: 돌린.get(k) for k in ("판정", "rc", "까닭", "끝줄") if 돌린.get(k) is not None}
    폴백 = 산출.get("폴백") if isinstance(산출, dict) else None
    if isinstance(산출, dict):
        if 폴백:
            한["상태"], 한["까닭"] = "폴백", "%s" % 폴백
        else:
            한["상태"] = "돌았음"
            if 판 == "건너뜀":
                한["까닭"] = "이번 신호 단계에서는 건너뜀(%s). 산출은 앞선 실행의 것" % (돌린.get("까닭") or "까닭 없음")
    elif 판 == "건너뜀":
        한["상태"], 한["까닭"] = "건너뜀", "%s" % (돌린.get("까닭") or 돌린.get("끝줄") or "")
    elif 판 == "실패":
        한["상태"], 한["까닭"] = "산출 없음", "실패(rc %s): %s" % (돌린.get("rc"), 돌린.get("끝줄") or "")
    else:
        한["상태"], 한["까닭"] = "산출 없음", ("신호 단계 기록에 이 도구가 없다" if not 돌린 else "돌았다고 적혔는데 산출 파일이 없다")
    if 한["상태"] in ("건너뜀", "폴백"):
        한["까닭분류"] = 까닭분류(한["까닭"])
        if 한["까닭분류"] == "채울 수 있는 재료":
            뿌리 = _뿌리재료(이름, 표, raw) if 한["상태"] == "건너뜀" else []
            글 = (한["까닭"].split(" — ", 1) + [""])[1] or 한["까닭"]
            한["없는것"] = {"글": 글, "파일": [p for p in 뿌리 if p != 글.strip()]}
    return 한


# ── 산출 풀기 ────────────────────────────────────────────────────────────────────────────────────

def _크기(산출):
    """산출이 적어 둔 크기. 최상위 목록의 길이와, 있으면 고른 모형의 모수."""
    낸 = {}
    for k, v in 산출.items():
        if isinstance(v, list) and k not in ("제안", "신호") and not k.startswith("_"):
            낸[k] = len(v)
    모 = 산출.get("모형")
    if isinstance(모, dict):
        고른 = 모.get("%s" % 산출.get("선택")) if 산출.get("선택") is not None else None
        if isinstance(고른, dict) and _수(고른.get("모수")) is not None:
            낸["모수"] = int(고른["모수"])
    return 낸


def _짧은해시(x, n):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:n]


def 제안지문(제):
    """제안의 내용 지문(자리 · 값 · 근거범위 · 확신 · 딱지 · 글). 검토 의견이 본 제안과 지금 제안이 같은지 자체검사 72 가 본다(3차 회차 3번)."""
    return _짧은해시({k: 제.get(k) for k in ("자리", "값", "근거범위", "확신", "딱지", "글")}, 8)


def _제안들(이름, 산출, 가정):
    """제안 목록. id 는 산출 안의 순번이 아니라 자리에서 나온 안정 키다(3차 회차 3번 — 앞에 새 제안이 끼면 순번이 밀려 검토 의견이 다른
    제안을 가리켰다). 같은 도구에서 자리가 겹치면 값을, 그래도 겹치면 겹친 것 안의 차례를 더한다. 재료가 같으면 id 도 같다."""
    낸, 열쇠들 = [], []
    for 제 in (산출.get("제안") or ()):
        if not isinstance(제, dict):
            continue
        칸 = 칸찾기(제.get("자리"), 가정)
        값 = 제.get("값") if "값" in 제 else 제.get("병합후보")
        낸.append({"자리": 제.get("자리"), "값": 값, "근거범위": 제.get("근거범위"), "확신": 제.get("확신"),
                  "딱지": 제.get("딱지") or 제.get("근거"), "글": _짧게(제.get("글") or 제.get("쓰는 법")),
                  "가정칸": 칸 or None, "칸없음": not 칸, "지금": [칸읽기(가정, c) for c in 칸]})
        열쇠들.append(["%s" % 제.get("자리")])
    자리셈 = {}
    for k in 열쇠들:
        자리셈[k[0]] = 자리셈.get(k[0], 0) + 1
    for k, z in zip(열쇠들, 낸):
        if 자리셈[k[0]] > 1:
            k.append(json.dumps(z["값"], ensure_ascii=False, sort_keys=True))
    본 = {}
    for k, z in zip(열쇠들, 낸):
        t = tuple(k)
        본[t] = 본.get(t, 0) + 1
        if 본[t] > 1:
            k.append("#%d" % 본[t])
        z["id"] = "%s-%s" % (이름, _짧은해시(k, 6))
        z["지문"] = 제안지문(z)
    return [dict([("id", z["id"])] + [(a, b) for a, b in z.items() if a != "id"]) for z in 낸]


def _신호들(산출, 가정):
    신 = [s for s in (산출.get("신호") or ()) if isinstance(s, dict)]
    경 = [s for s in 신 if s.get("등급") == "경보"]
    낸 = []
    for s in 경[:설정["경보신호_최대"]]:
        낸.append({"종류": s.get("종류"), "대상": s.get("대상"), "값": s.get("값"), "문턱": s.get("문턱"), "글": _짧게(s.get("글")),
                  "가정칸": 칸찾기(s.get("대상"), 가정) or None})
    종류 = {}
    for s in 신:
        if s.get("등급") != "경보":
            종류["%s" % s.get("종류")] = 종류.get("%s" % s.get("종류"), 0) + 1
    return {"경보수": len(경), "참고수": len(신) - len(경), "경보": 낸, "참고종류": 종류}


def _표지_공통(제안):
    낸 = []
    for 제 in 제안:
        if _수(제.get("확신")) is not None and float(제["확신"]) == 1.0:
            낸.append({"표지": "확률이 정확히 1.0", "무엇": 제["id"], "값": 1.0})
        범 = 제.get("근거범위")
        if isinstance(범, list) and len(범) == 2 and all(_수(x) is not None for x in 범) and 범[0] == 범[1]:
            낸.append({"표지": "구간 폭 0", "무엇": 제["id"], "값": 범[0]})
    return 낸


def _표지_국면(산):
    낸 = []
    해 = [x for x in (산.get("해") or ()) if isinstance(x, dict)]
    셈 = {}
    for x in 해:
        셈[x.get("가장그럴듯한")] = 셈.get(x.get("가장그럴듯한"), 0) + 1
    for 국 in (산.get("국면별") or {}):
        n = 셈.get(국, 0)
        if n <= 설정["한점국면_점수"]:
            낸.append({"표지": "국면 하나에 속한 점이 %d개" % n, "무엇": 국, "값": n, "문턱": 설정["한점국면_점수"]})
    모 = ((산.get("모형") or {}).get("%s" % 산.get("선택")) or {}).get("모수")
    점 = len(산.get("관측") or ())
    if _수(모) and 점 and 점 < 설정["모수대비_배수"] * 모:
        낸.append({"표지": "관측 점 수가 모수 수의 %.0f배 미만" % 설정["모수대비_배수"], "무엇": "관측 %d점(변수 %d) · 모수 %d" % (점, len(산.get("변수") or ()), 모),
                  "값": 점, "문턱": 설정["모수대비_배수"] * 모})
    사 = ((산.get("기존자대조") or {}).get("사이클신호") or {})
    if 사.get("사이클") is False and any(s.get("등급") == "경보" for s in (산.get("신호") or ()) if isinstance(s, dict)):
        낸.append({"표지": "기존 자의 사이클 판정은 「아님」 인데 국면 경보가 섰다", "무엇": _짧게(사.get("근거"), 160), "값": False})
    return 낸


def _표지_변화점(산):
    낸 = []
    해 = len(산.get("계열") or ())
    if 해 and 해 < 설정["짧은자료_해"]:
        낸.append({"표지": "관측 해가 %d해 미만" % 설정["짧은자료_해"], "무엇": "관측 %d해" % 해, "값": 해, "문턱": 설정["짧은자료_해"]})
    for x in 산.get("변화점") or ():
        if isinstance(x, dict):
            앞, 뒤 = x.get("앞구간") or [], x.get("뒤구간") or []
            if len(앞) == 2 and len(뒤) == 2:
                낸.append({"표지": "변화점 앞뒤 구간 길이", "무엇": "%s: 앞 %d해 · 뒤 %d해 · 지배 변수 %s · 분류 %s" % (
                    x.get("연도"), 앞[1] - 앞[0] + 1, 뒤[1] - 뒤[0] + 1, x.get("변수"), x.get("분류")), "값": x.get("연도")})
    for x in ((산.get("휴리스틱대조") or {}).get("대조") or ()):
        if isinstance(x, dict) and x.get("판정") == "PELT 만":
            낸.append({"표지": "고정 배수 자는 잡지 못한 변화점(PELT 만)", "무엇": "%s" % x.get("연도"), "값": x.get("연도")})
    return 낸


def _표지_이례표시(산):
    표 = [x for x in (산.get("표시") or ()) if isinstance(x, dict) and x.get("판정")]
    반 = [x for x in 표 if ("%s" % x.get("판정")).startswith("반복")]
    낸 = []
    if 반:
        낸.append({"표지": "「반복」 으로 내려간 표시 %d건" % len(반), "무엇": " · ".join("%s %s" % (x.get("항목"), x.get("대상")) for x in 반[:6]),
                  "값": len(반), "문턱": "반복창 %s 안 %s번 이상" % ((산.get("설정") or {}).get("반복창"), (산.get("설정") or {}).get("반복최소"))})
    부 = [x for x in (산.get("계열") or ()) if isinstance(x, dict) and x.get("상태") == "표본 부족"]
    if 부:
        낸.append({"표지": "표본 부족으로 재지 않은 계열 %d개" % len(부), "무엇": " · ".join("%s" % x.get("항목") for x in 부[:6]), "값": len(부)})
    return 낸


def _표지_진실발견(산):
    낸 = []
    출 = 산.get("출처신뢰도") or {}
    불 = [k for k, v in 출.items() if isinstance(v, dict) and v.get("유형") == "불명"]
    if 출 and 불:
        낸.append({"표지": "유형을 못 가른 출처 %d곳(전체 %d)" % (len(불), len(출)), "무엇": " · ".join(불[:8]), "값": len(불)})
    for d in 산.get("대상") or ():
        if not isinstance(d, dict) or _수(d.get("병합값")) is None:
            continue
        for v in d.get("값들") or ():
            if isinstance(v, dict) and v.get("유형") == "공시·법령" and _수(v.get("수치")) is not None and v["수치"] != d["병합값"]:
                낸.append({"표지": "공시 출처 값이 병합 후보와 다르다", "무엇": "%s: 공시 %s · 병합 후보 %s" % (d.get("대상"), v.get("값"), d.get("병합값")), "값": d.get("병합값")})
    return 낸


def _표지_결합민감도(산):
    자 = _수((산.get("분포") or {}).get("기준위치"))
    lo, hi = 설정["분포끝_자리"]
    if 자 is not None and not (lo <= 자 <= hi):
        return [{"표지": "기준 값이 결합 분포의 끝 쪽에 있다", "무엇": "기준 위치 %.3f(표본 %s)" % (자, (산.get("분해") or {}).get("표본") or 산.get("판")), "값": 자, "문턱": [lo, hi]}]
    return []


def _표지_조항후보(산):
    후 = 산.get("후보") or ()
    return [{"표지": "후보 문단 %d개(낱말 걸림: 원문으로 읽어야 한다)" % len(후), "무엇": json.dumps(산.get("종류별") or {}, ensure_ascii=False), "값": len(후)}] if 후 else []


def _표지_서술유사도(산):
    후 = [x for x in (산.get("후보") or ()) if isinstance(x, dict)]
    빈 = [x for x in 후 if _수(x.get("유사도")) is None]
    return [{"표지": "유사도를 못 잰 후보 %d곳(전체 %d)" % (len(빈), len(후)), "무엇": " · ".join("%s" % (x.get("상태") or "") for x in 빈[:3]), "값": len(빈)}] if 빈 else []


표지풀이 = {"서술유사도": _표지_서술유사도, "국면": _표지_국면, "변화점": _표지_변화점, "이례표시": _표지_이례표시, "진실발견": _표지_진실발견,
        "결합민감도": _표지_결합민감도, "조항후보": _표지_조항후보}


def _요약(이름, 산출, 돌린):
    조각 = []
    if isinstance(산출, dict):
        조각.append("형식 %s · 만든날 %s" % (산출.get("형식"), 산출.get("만든날")))
        if isinstance(산출.get("요약"), dict):
            조각.append("요약 " + json.dumps(산출["요약"], ensure_ascii=False))
    if 돌린 and 돌린.get("끝줄"):
        조각.append("끝줄: %s" % 돌린["끝줄"])
    return _짧게(" · ".join(조각))


# ── 재료 짓기 ────────────────────────────────────────────────────────────────────────────────────

# 해시에서 빼는 휘발 칸(2차 회차 24번). 산출의 내용이 같아도 실행마다 바뀌는 칸이다: 산출 만든날(결합민감도는 분까지),
# 그 만든날과 실행 끝줄을 품은 요약 글, 이번 신호 단계의 실행 기록(돎 · 건너뜀 · rc · 끝줄). 내용(상태 · 크기 · 제안 · 신호 · 표지 · 꼴)은 남긴다
휘발칸 = ("만든날", "요약", "실행")
앞선실행까닭 = "이번 신호 단계에서는 건너뜀"


def _해시재료(기법):
    낸 = []
    for x in 기법:
        if not isinstance(x, dict):
            낸.append(x)
            continue
        y = {k: v for k, v in x.items() if k not in 휘발칸 and v is not None}     # 빈 칸(None)과 없는 칸을 같게 본다
        if y.get("상태") == "돌았음" and ("%s" % (y.get("까닭") or "")).startswith(앞선실행까닭):
            y.pop("까닭", None)                                 # 산출은 같고 이번에 다시 돌았는지만 다르다
        낸.append(y)
    return 낸


def 재료해시(기법, 옛=False):
    """재료의 기법 목록 해시. 휘발 칸(`휘발칸` — 만든날 · 요약 글 · 실행 기록)을 뺀 내용. 검토가 본 재료와 지금 재료가 같은지 대조가 본다.
    옛 = True 면 2차 회차 24번 전의 정의(기법 목록 전체)로 센다. 그 정의로 적은 검토를 대조가 받아 주려고 남긴다."""
    return hashlib.sha256(json.dumps(기법 if 옛 else _해시재료(기법), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def 줄해시들(기법):
    """{도구: {"전체": 해시, "산출": 해시}}. 「산출」 은 제안이 닿는 가정 칸의 지금 모습(제안.지금)을 뺀 것이다.
    둘 다 바뀌었으면 기법 산출이 바뀐 것이고, 「전체」 만 바뀌었으면 가정 칸(값 · 근거)만 바뀐 것이다."""
    낸 = {}
    for x in _해시재료(기법):
        if not isinstance(x, dict):
            continue
        y = dict(x)
        y["제안"] = [{k: v for k, v in z.items() if k != "지금"} if isinstance(z, dict) else z for z in (x.get("제안") or [])]
        낸["%s" % x.get("도구")] = {"전체": _짧은해시(x, 10), "산출": _짧은해시(y, 10)}
    return 낸


def 이력적기(raw, 재):
    """재료를 지을 때 재료해시와 기법 줄 해시를 `_raw/기법검토_재료이력.json` 에 남긴다(최근 `이력최대` 개)."""
    p = os.path.join(raw, 이력이름)
    d = _읽기(p)
    줄 = d.get("재료") if isinstance(d, dict) and isinstance(d.get("재료"), dict) else {}
    줄[재["재료해시"]] = {"만든날": 재.get("만든날"), "줄": 줄해시들(재["기법"])}
    남길 = sorted(줄, key=lambda k: "%s" % (줄[k].get("만든날") or ""))[-int(설정["이력최대"]):]
    _쓰기(p, {"형식": "기법검토 재료이력 1", "_뜻": "재료해시마다 기법 줄의 해시. 검토가 본 재료와 지금 재료가 다를 때 대조가 바뀐 줄을 이름한다",
            "재료": {k: 줄[k] for k in 남길}})


def 바뀐줄(raw, 옛해시, 기법):
    """검토가 본 재료(옛해시)와 지금 재료의 기법 줄 차이. 반환 [(도구, 「산출」 · 「가정 칸만」 · 「새 줄」 · 「빠진 줄」)] | None(옛 재료의 기록이 없다)."""
    d = _읽기(os.path.join(raw, 이력이름))
    옛 = ((d or {}).get("재료") or {}).get("%s" % 옛해시) if isinstance(d, dict) else None
    if not isinstance(옛, dict) or not isinstance(옛.get("줄"), dict):
        return None
    지금 = 줄해시들(기법)
    낸 = []
    for 도구 in list(지금) + [k for k in 옛["줄"] if k not in 지금]:
        a, b = 옛["줄"].get(도구), 지금.get(도구)
        if a is None:
            낸.append((도구, "새 줄"))
        elif b is None:
            낸.append((도구, "빠진 줄"))
        elif a.get("산출") != b.get("산출"):
            낸.append((도구, "산출"))
        elif a.get("전체") != b.get("전체"):
            낸.append((도구, "가정 칸만"))
    return 낸


def 짓기(가정경로):
    가정 = _읽기(가정경로)
    if not isinstance(가정, dict):
        return None, "가정 파일을 못 읽었다: %s" % 가정경로
    raw = raw자리(가정경로)
    표 = 단계표()
    돌 = _읽기(os.path.join(raw, "신호돌리기.json"))
    돌린표 = {}
    for x in ((돌 or {}).get("도구") or ()):
        if isinstance(x, dict):
            돌린표[x.get("이름") or os.path.splitext(os.path.basename("%s" % x.get("산출")))[0]] = x
    기법 = []
    for 이름 in 설정["기법도구"]:
        줄 = 표.get(이름) or {}
        산출이름 = 줄.get("산출") or (이름 + ".json")
        산출 = _읽기(os.path.join(raw, 산출이름.replace("/", os.sep)))
        산출 = 산출 if isinstance(산출, dict) else None
        한 = {"도구": 이름, "도구글": 줄.get("도구글") or (이름 + ".py"), "산출": "_raw/%s" % 산출이름, "단계자리": 줄.get("집대성")}
        한.update(상태판정(이름, 돌린표.get(이름), 산출, raw, 표))
        한["요약"] = _요약(이름, 산출, 돌린표.get(이름))
        if 산출 is not None:
            한["만든날"] = 산출.get("만든날")
            한["크기"] = _크기(산출)
            한["제안"] = _제안들(이름, 산출, 가정)
            한["신호"] = _신호들(산출, 가정)
            표지 = _표지_공통(한["제안"])
            if 이름 in 표지풀이:
                try:
                    표지 += 표지풀이[이름](산출)
                    한["꼴"] = "앎"
                except Exception as e:                          # noqa: BLE001: 산출 꼴이 달라졌으면 억지로 풀지 않는다
                    한["꼴"] = "모름: 표지 풀이 실패(%s)" % type(e).__name__
            else:
                한["꼴"] = "모름: 상태 · 제안 · 신호만 실었다"
            한["표지"] = 표지
        else:
            한["제안"], 한["신호"], 한["표지"], 한["크기"] = [], {"경보수": 0, "참고수": 0, "경보": [], "참고종류": {}}, [], {}
        기법.append(한)
    메 = 가정.get("메타") or {}
    낸 = {"형식": 재료형식, "만든날": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "회사": 메.get("회사명"), "평가기준일": 메.get("평가기준일"),
         "재무기준일": 메.get("재무기준일") or 메.get("평가기준일"), "가정": os.path.basename(가정경로),
         "신호돌리기": ({"만든날": 돌.get("만든날"), "요약": 돌.get("요약"), "패널": (돌.get("패널") or {}).get("글") if not (돌.get("패널") or {}).get("있음") else "있음"}
                   if isinstance(돌, dict) else None),
         "설정": 설정, "_뜻": "표지는 산출에서 읽히는 사실이다. 판정이 아니다. 문턱은 설정의 판단값이다. 값을 정하지 않는다",
         "기법": 기법, "재료해시": 재료해시(기법),
         "요약": {s: sum(1 for x in 기법 if x["상태"] == s) for s in 상태허용}}
    낸["요약"]["제안"] = sum(len(x["제안"]) for x in 기법)
    낸["요약"]["표지"] = sum(len(x["표지"]) for x in 기법)
    return 낸, None


def _값글(v):
    if isinstance(v, float):
        return "%.6g" % v
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return "%s" % (v if v is not None else "비어 있음")


def 글짓기(재):
    줄 = ["# 기법 검토 재료: %s · 평가기준일 %s" % (재.get("회사"), 재.get("평가기준일")), "",
         "만든 곳: `기법검토.py` · %s · 재료해시 %s" % (재["만든날"], 재["재료해시"]),
         "표지는 산출에서 읽히는 사실이다. 판정이 아니다. 문턱은 재료 json 의 설정 칸에 있는 판단값이다.", "",
         "| 기법 | 상태 | 까닭 분류 | 제안 | 경보 | 표지 | 까닭 |", "|---|---|---|---|---|---|---|"]
    for x in 재["기법"]:
        줄.append("| %s | %s | %s | %d | %d | %d | %s |" % (x["도구"], x["상태"], x.get("까닭분류") or "", len(x["제안"]), x["신호"]["경보수"], len(x["표지"]),
                                                    _짧게(x.get("까닭") or "", 120).replace("|", "/")))
    for x in 재["기법"]:
        줄 += ["", "## %s (%s): %s" % (x["도구"], x["도구글"], x["상태"]), ""]
        if x.get("까닭"):
            줄.append("- 까닭: %s" % x["까닭"])
        if x.get("까닭분류"):
            줄.append("- 까닭 분류: %s" % x["까닭분류"])
        if x.get("없는것"):
            줄.append("- 없는 것: %s%s" % (x["없는것"]["글"], (" · 거슬러 간 파일 " + " · ".join(x["없는것"]["파일"])) if x["없는것"]["파일"] else ""))
        if x.get("크기"):
            줄.append("- 크기: %s" % " · ".join("%s %s" % (k, v) for k, v in x["크기"].items()))
        if x.get("꼴"):
            줄.append("- 산출 꼴: %s" % x["꼴"])
        if x.get("요약"):
            줄.append("- 요약: %s" % x["요약"])
        for t in x["표지"]:
            줄.append("- 표지: %s: %s" % (t["표지"], t.get("무엇")))
        for 제 in x["제안"]:
            줄.append("- 제안 %s: 자리 「%s」 · 값 %s · 근거범위 %s · 확신 %s · 가정 칸 %s" % (
                제["id"], 제.get("자리"), _값글(제.get("값")), _값글(제.get("근거범위")), _값글(제.get("확신")), " · ".join(제["가정칸"]) if 제.get("가정칸") else "칸 없음"))
            for c in 제["지금"]:
                줄.append("    - %s 지금: %s%s" % (c["칸"], _짧게(_값글(c["값"]), 200) if c["있음"] else "가정에 없는 칸",
                                               (" · 근거 「%s」" % _짧게(_값글(c["근거"]), 160)) if c.get("근거") else ""))
            if 제.get("글"):
                줄.append("    - 도구 글: %s" % 제["글"])
        for s in x["신호"]["경보"]:
            줄.append("- 경보: %s: %s: %s" % (s.get("종류"), s.get("대상"), s.get("글")))
        if x["신호"]["경보수"] > len(x["신호"]["경보"]):
            줄.append("- 경보 %d건 가운데 %d건만 실었다" % (x["신호"]["경보수"], len(x["신호"]["경보"])))
        if x["신호"]["참고종류"]:
            줄.append("- 참고 신호: %s" % " · ".join("%s %d" % (k, v) for k, v in x["신호"]["참고종류"].items()))
    return "\n".join(줄) + "\n"


# ── 검토 대조 ────────────────────────────────────────────────────────────────────────────────────

def _같은수(a, b):
    fa, fb = _수(a), _수(b)
    if fa is not None and fb is not None:
        return abs(fa - fb) <= 설정["수허용"] * max(1.0, abs(fa), abs(fb))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_같은수(x, y) for x, y in zip(a, b))
    if fa is None and fb is None:
        return ("%s" % a).strip() == ("%s" % b).strip() or a == b
    if (fa is None) != (fb is None):                       # 「2023」 과 2023 은 같은 수로 본다
        try:
            return abs(float("%s" % a) - float("%s" % b)) <= 설정["수허용"] * max(1.0, abs(float("%s" % a)))
        except (TypeError, ValueError):
            return False
    return False


def _글수(글):
    """글 속 숫자 반환 [(수, 소수 자리, 퍼센트인가)]. 한 자리 정수는 세지 않는다(개수 말)."""
    낸 = []
    for m in re.finditer(r"(?<![\w.-])(\d[\d,]*(?:\.\d+)?)(\s*%)?", "%s" % 글):
        t = m.group(1).replace(",", "")
        if "." not in t and len(t) < 2:
            continue
        낸.append((float(t), len(t.split(".")[1]) if "." in t else 0, bool(m.group(2))))
    return 낸


def _모든수(o, 낸=None):
    """재료 한 줄 안의 모든 숫자(글 속 숫자까지) 반환 set."""
    낸 = set() if 낸 is None else 낸
    if isinstance(o, bool) or o is None:
        return 낸
    if isinstance(o, (int, float)):
        낸.add(float(o))
    elif isinstance(o, str):
        for v, _자, _퍼 in _글수(o):
            낸.add(v)
        for m in re.finditer(r"-(\d+)", o):                   # 「A-213」 · 「R-167」 같은 번호
            낸.add(float(m.group(1)))
    elif isinstance(o, dict):
        for k, v in o.items():
            _모든수(k, 낸)
            _모든수(v, 낸)
    elif isinstance(o, (list, tuple)):
        for v in o:
            _모든수(v, 낸)
    return 낸


def _글수밖(글, 수들):
    """글 속 숫자 가운데 재료에 없는 것 반환 [글자]. 반올림 · 퍼센트 표기(0.434 와 43.4%)는 같은 수로 본다."""
    밖 = []
    for v, 자, 퍼 in _글수(글):
        후 = [v] + ([v / 100.0] if 퍼 else [v / 100.0, v * 100.0])
        맞 = False
        for 재 in 수들:
            for i, h in enumerate(후):
                자리 = 자 + (2 if (i == 1) else (-2 if i == 2 else 0))
                if abs(round(재, max(자리, 0)) - h) <= 0.5 * 10 ** (-max(자리, 0)) * 1e-6 + 1e-12 or abs(재 - h) <= 1e-9 * max(1.0, abs(h)):
                    맞 = True
                    break
            if 맞:
                break
        if not 맞:
            밖.append(("%g" % v) + ("%" if 퍼 else ""))
    return 밖


def _기준사진보존(raw, 찍음, 지금해시):
    """4차 회차 2번 — 반영 권고 자리의 기준 사진은 검토 시점의 모습이다. 반영한 뒤 대조를 다시 돌려도 덮지 않는다.
    앞 대조 기록에 같은 제안의 사진이 있고, 그 사진을 찍은 검토 줄(검토지문)과 재료의 제안(지문)이 지금과 같으면 앞 사진을 그대로 둔다.
    앞 기록이 검토지문을 적기 전 판이면(옛 대조) 재료해시가 같고 대조가 통과였을 때만 이어받는다. 검토나 제안이 바뀌면 새로 찍는다."""
    옛 = _읽기(os.path.join(raw, 대조이름))
    if not isinstance(옛, dict):
        return 찍음
    옛표 = {x.get("id"): x for x in (옛.get("반영권고_지금") or ()) if isinstance(x, dict)}
    옛통과 = 옛.get("판정") == "통과" and 옛.get("재료해시") == 지금해시
    낸 = []
    for x in 찍음:
        o = 옛표.get(x["id"])
        같음 = (o is not None and isinstance(o.get("자리"), list)
              and ((o.get("검토지문") == x["검토지문"] and o.get("지문") == x["지문"])
                   or (o.get("검토지문") is None and 옛통과)))
        if 같음:
            x = dict(x, 자리=o["자리"], 찍은때=o.get("찍은때") or 옛.get("만든날"), 기준사진="앞 대조에서 이어받음(검토 시점)")
        else:
            x = dict(x, 찍은때=datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), 기준사진="이번 대조에서 찍음")
        낸.append(x)
    return 낸


def 대조(가정경로, 검토경로=None):
    """반환 (기록 dict, 입력오류 글). 기록["불통"] 이 비면 통과다."""
    가정 = _읽기(가정경로)
    if not isinstance(가정, dict):
        return None, "가정 파일을 못 읽었다: %s" % 가정경로
    raw = raw자리(가정경로)
    재 = _읽기(os.path.join(raw, 재료이름))
    if not isinstance(재, dict) or not isinstance(재.get("기법"), list):
        return None, "재료가 없다: 먼저 `python 스크립트/기법검토.py %s` (_raw/%s)" % (가정경로, 재료이름)
    검p = 검토경로 or os.path.join(raw, 검토이름)
    검 = _읽기(검p)
    if not isinstance(검, dict) or not isinstance(검.get("기법"), list):
        return None, "검토 파일이 없거나 꼴이 다르다(최상위 「기법」 목록): %s" % 검p
    불통, 참고, 찍음 = [], [], []
    if 검.get("status") != "완료":
        불통.append("status 가 「완료」 가 아니다(%s): 끝낸 검토만 대조를 지난다" % 검.get("status"))
    지금해시 = 재료해시(재["기법"])
    if 검.get("재료해시") not in (지금해시, 재료해시(재["기법"], 옛=True)):
        # 9차 회차 17번. S 가 본 뒤 가정이나 기법 산출이 바뀐 경우다. 무엇을 다시 돌릴지 말한다
        바 = 바뀐줄(raw, 검.get("재료해시"), 재["기법"])
        if 바 is None:
            어디 = "검토가 본 재료의 기록이 없어(_raw/%s) 어느 기법 줄이 바뀌었는지 모른다. S 갈래가 재료 전체를 다시 읽는다" % 이력이름
        elif not 바:
            어디 = "기법 줄은 그대로다(재료 꼴만 다르다). S 갈래가 판정을 그대로 두고 재료해시만 고친다"
        else:
            칸 = [t for t, k in 바 if k == "가정 칸만"]
            어디 = "바뀐 기법 줄: %s. S 갈래가 이 줄만 다시 판정한다%s" % (
                " · ".join("%s(%s)" % (t, k) for t, k in 바),
                ". 가정 칸만 바뀐 줄은 제안이 닿는 칸의 값 · 근거가 바뀐 것이라 판정이 그대로인지 본다" if 칸 else "")
        불통.append("검토가 본 재료(재료해시 %s)와 지금 재료(%s)가 다르다. S 갈래가 본 뒤 가정이나 기법 산출이 바뀌었다. %s. "
                  "검토의 재료해시를 %s 로 고친 뒤 `회차실행.py 돌기 --단계 기법검토`(또는 `기법검토.py <가정> --대조`)를 다시 돌린다"
                  % (검.get("재료해시"), 지금해시, 어디, 지금해시))
    재표 = {x["도구"]: x for x in 재["기법"]}
    검표 = {}
    for x in 검["기법"]:
        if isinstance(x, dict):
            if x.get("도구") in 검표:
                불통.append("%s: 판정이 두 번 적혔다" % x.get("도구"))
            검표[x.get("도구")] = x
    for 이름 in 검표:
        if 이름 not in 재표:
            불통.append("%s: 재료에 없는 기법이다" % 이름)
    최소 = 설정["까닭최소글자"]
    for 이름, 재줄 in 재표.items():
        검줄 = 검표.get(이름)
        if 검줄 is None:
            불통.append("%s: 판정이 없다(재료의 기법마다 한 줄)" % 이름)
            continue
        판 = 검줄.get("판정")
        if 판 not in 판정허용:
            불통.append("%s: 판정 「%s」 이 허용 목록(%s) 밖이다" % (이름, 판, " · ".join(판정허용)))
        if len(("%s" % (검줄.get("까닭") or "")).strip()) < 최소:
            불통.append("%s: 판정의 까닭이 비었다(%d자 이상)" % (이름, 최소))
        if 판 == "쓴다" and 재줄["상태"] != "돌았음":
            불통.append("%s: 상태가 「%s」 인 기법을 「쓴다」 로 판정했다" % (이름, 재줄["상태"]))
        if 판 == "재료 부족(되돌림)":
            되 = 검줄.get("되돌림") if isinstance(검줄.get("되돌림"), dict) else {}
            if len(("%s" % (되.get("채울재료") or "")).strip()) < 설정["채울재료최소글자"]:
                불통.append("%s: 「재료 부족(되돌림)」 인데 되돌림.채울재료 가 비었거나 %d자 아래다(기법검토설정.json)" % (이름, 설정["채울재료최소글자"]))
        수들 = _모든수(재줄)
        수들 |= _모든수(재.get("평가기준일")) | _모든수(재.get("재무기준일"))
        # 7차 결함 20. 갈래가 사실대조에 문서와 자리를 댄 사실의 숫자는 원문 숫자다(재료에 없어도 지어낸 숫자가 아니다)
        for f in 검줄.get("사실대조") or ():
            if isinstance(f, dict) and all(("%s" % (f.get(k) or "")).strip() and "찾지 못함" not in ("%s" % f.get(k)) for k in ("문서", "자리")):
                _모든수(f.get("사실"), 수들)
        밖 = _글수밖(검줄.get("까닭"), 수들)
        if 밖:
            참고.append("%s: 판정 까닭 글의 숫자 %s 이(가) 재료의 이 기법 줄에 없다(원문 사실이면 사실대조에 자리를 댄다)" % (이름, " · ".join(밖[:8])))
        검제 = {}
        for z in 검줄.get("제안") or ():
            if isinstance(z, dict):
                검제[z.get("id")] = z
        재제 = {z["id"]: z for z in 재줄["제안"]}
        for i in 검제:
            if i not in 재제:
                불통.append("%s: 제안 %s 은 재료에 없다" % (이름, i))
        for i, 원 in 재제.items():
            z = 검제.get(i)
            if z is None:
                불통.append("%s: 제안 %s 에 권고가 없다(제안마다 한 줄)" % (이름, i))
                continue
            if z.get("지문") and z.get("지문") != 원.get("지문"):
                불통.append("%s: 제안 %s 의 지문 %s 이 재료의 %s 과 다르다(제안 내용이 바뀌었다. 다시 읽고 판정한다)" % (이름, i, z.get("지문"), 원.get("지문")))
            권 = z.get("권고")
            if 권 not in 권고허용:
                불통.append("%s: 제안 %s 의 권고 「%s」 이 허용 목록(%s) 밖이다" % (이름, i, 권, " · ".join(권고허용)))
            if len(("%s" % (z.get("까닭") or "")).strip()) < 최소:
                불통.append("%s: 제안 %s 의 까닭이 비었다(%d자 이상)" % (이름, i, 최소))
            인 = z.get("인용") if isinstance(z.get("인용"), dict) else {}
            for k, v in 인.items():
                if k not in ("값", "근거범위", "확신"):
                    불통.append("%s: 제안 %s 의 인용 칸 「%s」 은 모르는 칸이다(값 · 근거범위 · 확신)" % (이름, i, k))
                elif not _같은수(v, 원.get(k)):
                    불통.append("%s: 제안 %s 의 인용 %s %s 이(가) 재료의 %s 과 다르다" % (이름, i, k, _값글(v), _값글(원.get(k))))
            칸들 = z.get("가정칸") or []
            칸들 = 칸들 if isinstance(칸들, list) else [칸들]
            for c in 칸들:
                if not 칸읽기(가정, c)["있음"]:
                    불통.append("%s: 제안 %s 의 가정 칸 「%s」 이 가정 파일에 없다" % (이름, i, c))
                elif _칸키(c) not in [_칸키(y) for y in (원.get("가정칸") or [])]:      # 「186」 = 「A-186」
                    참고.append("%s: 제안 %s 의 가정 칸 「%s」 은 갈래가 더한 칸이다(재료의 칸: %s)" % (이름, i, c, " · ".join(원.get("가정칸") or []) or "칸 없음"))
            밖 = _글수밖(z.get("까닭"), 수들 | _모든수([칸읽기(가정, c) for c in 칸들]))
            if 밖:
                참고.append("%s: 제안 %s 까닭 글의 숫자 %s 이(가) 재료에 없다" % (이름, i, " · ".join(밖[:8])))
            if 권 == "반영 권고":
                if not 칸들:
                    불통.append("%s: 제안 %s 이 「반영 권고」 인데 가정칸 이 비었다" % (이름, i))
                if not any(k in 인 for k in ("값", "근거범위")):
                    불통.append("%s: 제안 %s 이 「반영 권고」 인데 인용(값 또는 근거범위)이 없다" % (이름, i))
                적 = ("%s" % (z.get("적을자리") or "")).strip()
                if not 적:
                    불통.append("%s: 제안 %s 이 「반영 권고」 인데 적을자리 가 비었다" % (이름, i))
                elif not 칸읽기(가정, 적)["있음"]:
                    불통.append("%s: 제안 %s 의 적을자리 「%s」 이 가정 파일에 없는 자리다" % (이름, i, 적))
                자리들 = []
                for c in ([적] if 적 else []) + list(칸들):
                    if c not in 자리들:
                        자리들.append(c)
                찍음.append({"id": i, "도구": 이름, "자리": [칸읽기(가정, c) for c in 자리들], "지문": 원.get("지문"),
                            "검토지문": _짧은해시({k: z.get(k) for k in ("권고", "적을자리", "가정칸", "인용", "지문")}, 8)})
    찍음 = _기준사진보존(raw, 찍음, 지금해시)
    기록 = {"형식": 대조형식, "만든날": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "검토": os.path.basename(검p), "재료해시": 지금해시,
          "판정": "통과" if not 불통 else "불통", "불통": 불통, "참고": 참고,
          "반영권고_지금": 찍음, "_반영권고_지금": "검토 시점의 가정 자리 모습(값 · 근거). 같은 검토 · 같은 제안이면 대조를 다시 돌려도 앞 사진을 이어받는다. 자체검사 72 가 그 뒤 달라졌는지 본다",
          "셈": {"기법": len(재표), "판정있음": sum(1 for k in 재표 if k in 검표), "제안": sum(len(x["제안"]) for x in 재["기법"]),
                "반영권고": len(찍음)}}
    return 기록, None


# ── 자체검사 72 가 부르는 것 ─────────────────────────────────────────────────────────────────────

def 검사재료(회차자리, 가정):
    """자체검사 72 의 재료 반환 {"있음", "문제", "그대로": [...], "반영됨": [...], "재료없음": [...], "재료생김": [...], "사람": [...], "셈"}. 값을 바꾸지 않는다.

    그대로 = 「반영 권고」 인데 대조한 때와 가정의 그 자리(값 · 근거)가 같다. 재료없음 = 「재료 부족(되돌림)」 인데 그 도구의 산출이 여전히 없거나 폴백이다."""
    raw = os.path.join(회차자리, "_raw") if 회차자리 else None
    낸 = {"있음": False, "문제": [], "그대로": [], "반영됨": [], "반영뒤바뀜": [], "재료없음": [], "재료생김": [], "확인못함": [], "사람": [], "셈": {}}
    검 = _읽기(os.path.join(raw, 검토이름)) if raw else None
    if not isinstance(검, dict):
        return 낸
    낸["있음"] = True
    기법 = [x for x in (검.get("기법") or ()) if isinstance(x, dict)]
    낸["셈"] = {p: sum(1 for x in 기법 if x.get("판정") == p) for p in 판정허용}
    기 = _읽기(os.path.join(raw, 대조이름))
    if not isinstance(기, dict):
        낸["문제"].append("대조 기록(_raw/%s)이 없다: `python 스크립트/기법검토.py <가정> --대조`" % 대조이름)
    elif 기.get("판정") != "통과":
        낸["문제"].append("대조가 불통이다(%d건): 검토를 고쳐 `기법검토.py --대조` 를 다시 돌린다" % len(기.get("불통") or ()))
    찍 = {x.get("id"): x for x in ((기 or {}).get("반영권고_지금") or ()) if isinstance(x, dict)}
    표 = 단계표()
    재료 = _읽기(os.path.join(raw, 재료이름)) or {}
    본상태 = {y.get("도구"): y.get("상태") for y in (재료.get("기법") or ()) if isinstance(y, dict)}
    지금지문 = {z.get("id"): z.get("지문") for y in (재료.get("기법") or ()) if isinstance(y, dict) for z in (y.get("제안") or ()) if isinstance(z, dict)}
    for x in 기법:
        이름 = x.get("도구")
        if x.get("판정") == "재료 부족(되돌림)":
            산이름 = (표.get(이름) or {}).get("산출") or ("%s.json" % 이름)
            산 = _읽기(os.path.join(raw, 산이름.replace("/", os.sep)))
            되 = x.get("되돌림") if isinstance(x.get("되돌림"), dict) else {}
            한 = {"도구": 이름, "채울재료": 되.get("채울재료"), "파일": 되.get("파일") or []}
            if 본상태.get(이름) == "돌았음":                     # 돌았는데 낸 것이 없어 되돌린 기법: 채워졌는지 산출 유무로는 가를 수 없다
                낸["확인못함"].append(한)
                continue
            if isinstance(산, dict) and not 산.get("폴백"):
                continue                                        # 재료가 채워져 도구가 돌았다
            파 = [p for p in (한["파일"] if isinstance(한["파일"], list) else [한["파일"]]) if p]
            있 = [p for p in 파 if os.path.exists(os.path.join(회차자리, ("%s" % p).replace("/", os.sep)))]
            (낸["재료생김"] if 파 and len(있) == len(파) else 낸["재료없음"]).append(한)
        for z in x.get("제안") or ():
            if not isinstance(z, dict):
                continue
            한 = {"도구": 이름, "id": z.get("id"), "적을자리": z.get("적을자리"), "까닭": z.get("까닭")}
            if z.get("권고") == "사람이 정함":
                낸["사람"].append(한)
            elif z.get("권고") == "반영 권고":
                전 = 찍.get(z.get("id"))
                if not 전:
                    continue                                    # 대조 기록이 없으면 위 「문제」 한 줄이 맡는다
                바뀜 = [c["칸"] for c in (전.get("자리") or ()) if isinstance(c, dict)
                       and json.dumps({k: 칸읽기(가정, c["칸"]).get(k) for k in ("값", "근거")}, ensure_ascii=False, sort_keys=True)
                       != json.dumps({k: c.get(k) for k in ("값", "근거")}, ensure_ascii=False, sort_keys=True)]
                한["바뀐자리"] = 바뀜
                if 바뀜 and 전.get("지문") and 지금지문.get(z.get("id")) not in (None, 전["지문"]):
                    한["지문"], 한["지금지문"] = 전["지문"], 지금지문.get(z.get("id"))
                    낸["반영뒤바뀜"].append(한)            # 4차 회차 2번 — 반영은 검토 시점(반영 전) 지문으로 닫는다. 그 뒤 제안이 바뀌면 다시 묻는다
                    continue
                (낸["반영됨"] if 바뀜 else 낸["그대로"]).append(한)
    return 낸


def 의견지문대조(회차자리, 의견들, 면제=()):
    """자체검사 72 가 부른다(3차 회차 3번). 72 를 닫는 검토 의견(`검토의견.R-185` · 검사 72 를 겨눈 의견)이 가리킨 제안이 지금 재료의 그 제안과
    같은가. 의견들 = [(키, 의견 원본)]. 의견의 `제안지문` = {제안 id: 지문}. 반환 [글]: 지문이 다르거나 · 그 제안이 재료에 없거나 ·
    의견 글이 제안을 번호로 가리키는데 지문이 없는 것. 재료가 없으면 빈 목록."""
    raw = os.path.join(회차자리, "_raw") if 회차자리 else None
    재 = _읽기(os.path.join(raw, 재료이름)) if raw else None
    if not isinstance(재, dict):
        return []
    지금 = {}
    for x in 재.get("기법") or ():
        for z in (x.get("제안") or ()) if isinstance(x, dict) else ():
            if isinstance(z, dict) and z.get("id"):
                지금[z["id"]] = z.get("지문") or 제안지문(z)
    도구들 = sorted({("%s" % x.get("도구")) for x in 재.get("기법") or () if isinstance(x, dict) and x.get("제안")}, key=len, reverse=True)
    낸 = []
    for 키, 원 in 의견들:
        원 = 원 if isinstance(원, dict) else {"의견": 원}
        지문들 = 원.get("제안지문") if isinstance(원.get("제안지문"), dict) else {}
        for i, f in 지문들.items():
            if i not in 지금:
                낸.append("검토 의견 %s 이 가리킨 제안 %s 이 지금 재료에 없다" % (키, i))
            elif ("%s" % f) != 지금[i]:
                낸.append("검토 의견 %s 이 본 뒤 제안 %s 의 내용이 바뀌었다(지문 %s, 지금 %s)" % (키, i, f, 지금[i]))
        if 도구들:
            글 = "%s %s" % (원.get("의견") or "", 원.get("근거") or "")
            가리킴 = sorted(set(re.findall(r"(?:%s)-[0-9A-Za-z]+" % "|".join(re.escape(t) for t in 도구들), 글)))
            빈 = [t for t in 가리킴 if t not in 지문들 and t not in 면제]     # 면제 = 반영해 닫힌 제안(검토 시점 지문은 대조 기준 사진에 있다)
            if 빈:
                낸.append("검토 의견 %s 이 제안을 번호로만 가리킨다(%s). 제안 지문이 없어 그 제안이 그대로인지 가르지 못한다"
                          % (키, " · ".join(빈[:8])))
    return 낸


의견초안이름 = "기법검토_의견초안.json"


def 의견초안(회차자리, 가정):
    """5차 회차 27번: 72 를 닫는 검토 의견(`검토의견.R-185`)의 초안. 반영으로 닫히지 않은 제안(반영 권고인데 그대로 · 미반영 권고 · 사람이 정함)의
    id 와 지금 재료의 지문을 `닫을` · `제안지문` 에 미리 넣는다. 가정에 이미 R-185 가 있으면 그 의견 · 근거 글을 두고, 글이 가리키는 id 의 지문도 넣는다.
    의견 · 근거 글은 채우지 않는다(본선 · 사람이 쓴다). 재료나 검토가 없으면 None.

    4차 회차 2번은 반영해 닫힌 제안을 지문 요구에서 뺐을 뿐 지문을 옮겨 주는 자리가 없었다. 그래서 반영하지 않은 제안을 id 만 적은 의견이
    다시 「지문이 맞지 않습니다」 로 막혔다(5차 27번). 이 초안이 그 자리다."""
    raw = os.path.join(회차자리, "_raw") if 회차자리 else None
    재 = _읽기(os.path.join(raw, 재료이름)) if raw else None
    검 = _읽기(os.path.join(raw, 검토이름)) if raw else None
    if not isinstance(재, dict) or not isinstance(검, dict):
        return None
    지금 = {}
    for x in 재.get("기법") or ():
        for z in (x.get("제안") or ()) if isinstance(x, dict) else ():
            if isinstance(z, dict) and z.get("id"):
                지금[z["id"]] = z.get("지문") or 제안지문(z)
    v = 검사재료(회차자리, 가정)
    반영 = {x.get("id") for x in v.get("반영됨") or ()}
    닫을 = []
    for x in 검.get("기법") or ():
        for z in (x.get("제안") or ()) if isinstance(x, dict) else ():
            i = z.get("id") if isinstance(z, dict) else None
            if i and i in 지금 and i not in 반영 and i not in 닫을:
                닫을.append(i)
    옛 = (가정.get("검토의견") or {}).get("R-185") if isinstance(가정.get("검토의견"), dict) else None
    옛 = 옛 if isinstance(옛, dict) else ({"의견": 옛} if 옛 else {})
    도구들 = sorted({("%s" % x.get("도구")) for x in 재.get("기법") or () if isinstance(x, dict) and x.get("제안")}, key=len, reverse=True)
    if 도구들:
        글 = "%s %s" % (옛.get("의견") or "", 옛.get("근거") or "")
        for t in re.findall(r"(?:%s)-[0-9A-Za-z]+" % "|".join(re.escape(t) for t in 도구들), 글):
            if t in 지금 and t not in 닫을 and t not in 반영:
                닫을.append(t)
    초 = {"의견": 옛.get("의견") or "", "근거": 옛.get("근거") or "", "검사": "72", "닫을": 닫을,
         "제안지문": {i: 지금[i] for i in 닫을}}
    return {"형식": "기법검토 의견초안 1", "만든날": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "설명": "가정의 `검토의견.R-185` 에 「R-185」 값을 옮기고 의견 · 근거를 채운다. 제안지문은 지금 재료의 지문이다(고치지 않는다). "
                    "반영해 닫힌 제안은 넣지 않았다. 의견 · 근거 글은 사람 · 본선이 쓴다",
            "반영됨": sorted(i for i in 반영 if i), "R-185": 초}


def 근거옛id(회차자리, 가정):
    """4차 회차 8번 — 가정 근거 칸(근거 · 원천근거 · WACC근거)의 글이 지금 재료에 없는 제안 id(옛 순번 · 사라진 제안)를 가리키나.
    반환 [(블록, 번호, [id])]. 도구 이름-영숫자 꼴만 본다. 재료가 없으면 빈 목록."""
    raw = os.path.join(회차자리, "_raw") if 회차자리 else None
    재 = _읽기(os.path.join(raw, 재료이름)) if raw else None
    if not isinstance(재, dict):
        return []
    있는 = {z.get("id") for x in 재.get("기법") or () if isinstance(x, dict) for z in (x.get("제안") or ()) if isinstance(z, dict)}
    도구들 = sorted({("%s" % x.get("도구")) for x in 재.get("기법") or () if isinstance(x, dict) and x.get("제안")}, key=len, reverse=True)
    if not 도구들:
        return []
    꼴 = re.compile(r"(?<![0-9A-Za-z가-힣])(?:%s)-[0-9A-Za-z]+" % "|".join(re.escape(t) for t in 도구들))
    낸 = []
    for 블록 in ("근거", "원천근거", "WACC근거"):
        for 번, v in ((가정.get(블록) or {}).items() if isinstance(가정.get(블록), dict) else ()):
            글 = json.dumps(v, ensure_ascii=False)
            옛 = sorted({t for t in 꼴.findall(글) if t not in 있는})
            if 옛:
                낸.append((블록, 번, 옛))
    return 낸


# ── 명령 ─────────────────────────────────────────────────────────────────────────────────────────

def _지은지문(가정, 이름):
    """닫힘검사 ⑦ 이 견줄 지은 때 가정 지문(고침 40회 D26-6). 못 내면 None(산출은 그대로 낸다)."""
    try:
        import 닫힘검사                                  # noqa: PLC0415
        return 닫힘검사.지은지문(가정, 이름)
    except Exception:                                    # noqa: BLE001
        return None


def _지은지문적기(산출경로, 지문):
    try:
        import 닫힘검사                                  # noqa: PLC0415
        if 닫힘검사.지은지문적기(산출경로, 지문) is None:
            print("주의: 지은 때 가정 지문을 적지 못했다(닫힘검사는 이 산출을 기억 · 시각으로 본다)")
    except Exception:                                    # noqa: BLE001
        print("주의: 지은 때 가정 지문을 적지 못했다(닫힘검사는 이 산출을 기억 · 시각으로 본다)")


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="기법 검토: 재료 짓기 · 검토 대조")
    ap.add_argument("가정")
    ap.add_argument("--대조", nargs="?", const="", default=None, help="갈래가 적은 _raw/기법검토.json(또는 준 경로)을 재료와 맞댄다")
    ap.add_argument("--의견초안", action="store_true",
                    help="검토의견.R-185 초안(닫을 제안 id 와 지금 지문을 넣은 꼴)을 _raw/%s 에 쓰고 보인다. 대조가 통과해도 함께 낸다" % 의견초안이름)
    a = ap.parse_args(argv)
    if not os.path.exists(a.가정):
        print("가정 파일이 없다: %s" % a.가정)
        return 입력오류
    raw = raw자리(a.가정)

    def _초안내기():
        try:
            with io.open(a.가정, encoding="utf-8") as f:
                가 = json.load(f)
        except (OSError, ValueError):
            return None
        지문 = _지은지문(가, 의견초안이름)                 # 고침 40회 D26-6. 읽은 가정의 지문(고치기 전)
        초 = 의견초안(os.path.dirname(raw), 가)
        if 초 is None:
            return None
        _쓰기(os.path.join(raw, 의견초안이름), 초)
        _지은지문적기(os.path.join(raw, 의견초안이름), 지문)
        print("검토의견 초안(R-185 · 제안지문 %d) 저장 %s" % (len(초["R-185"]["제안지문"]), os.path.join(raw, 의견초안이름)))
        print(json.dumps({"R-185": 초["R-185"]}, ensure_ascii=False, indent=1))
        return 초

    if a.의견초안 and a.대조 is None:
        return 통과 if _초안내기() is not None else 입력오류
    if a.대조 is not None:
        기록, 오류 = 대조(a.가정, a.대조 or None)
        if 오류:
            print(오류)
            return 입력오류
        _쓰기(os.path.join(raw, 대조이름), 기록)
        for x in 기록["불통"]:
            print("[불통] %s" % x)
        for x in 기록["참고"]:
            print("[참고] %s" % x)
        print("기법검토 대조: %s · 기법 %d(판정 %d) · 제안 %d · 반영 권고 %d · 불통 %d · 참고 %d 저장 %s" % (
            기록["판정"], 기록["셈"]["기법"], 기록["셈"]["판정있음"], 기록["셈"]["제안"], 기록["셈"]["반영권고"], len(기록["불통"]), len(기록["참고"]),
            os.path.join(raw, 대조이름)))
        if not 기록["불통"]:
            _초안내기()                                         # 5차 회차 27번: 의견을 적을 때 지문을 손으로 옮기지 않게
        return 통과 if not 기록["불통"] else 발견
    재, 오류 = 짓기(a.가정)
    if 오류:
        print(오류)
        return 입력오류
    os.makedirs(raw, exist_ok=True)
    _쓰기(os.path.join(raw, 재료이름), 재)
    이력적기(raw, 재)
    with io.open(os.path.join(raw, 재료글이름), "w", encoding="utf-8") as f:
        f.write(글짓기(재))
    for x in 재["기법"]:
        print("%-8s %-6s %s제안 %d · 경보 %d · 표지 %d%s" % (x["도구"], x["상태"], ("[%s] " % x["까닭분류"]) if x.get("까닭분류") else "",
                                                     len(x["제안"]), x["신호"]["경보수"], len(x["표지"]), (": %s" % _짧게(x["까닭"], 110)) if x.get("까닭") else ""))
    요 = 재["요약"]
    print("기법검토 재료: 기법 %d · 돌았음 %d · 건너뜀 %d · 폴백 %d · 산출 없음 %d · 제안 %d · 표지 %d 저장 %s" % (
        len(재["기법"]), 요["돌았음"], 요["건너뜀"], 요["폴백"], 요["산출 없음"], 요["제안"], 요["표지"], os.path.join(raw, 재료이름)))
    return 통과


if __name__ == "__main__":
    sys.exit(main())
