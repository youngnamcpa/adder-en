# -*- coding: utf-8 -*-
"""시나리오이야기초안. 멈춤 답(시나리오 축)에서 `시나리오이야기.<쪽>.driver` 를, 실제로 갈린 줄에서 `딸린행` 후보를, 시나리오 전파에서
`그대로` 자리를 옮겨 **사람이 고치는 초안**을 낸다(6차 회차 결함 10 · 5차 같은 자리).

    python 스크립트/시나리오이야기초안.py 가정.json              # 가정 곁 _raw/시나리오이야기_초안.json · 화면 요약
    python 스크립트/시나리오이야기초안.py 가정.json --넣기       # 초안의 driver · 딸린행을 가정에 넣는다(빈 칸만. 한줄 · 그대로 까닭 · 멈춤기록 없음 후보는 넣지 않는다)
    python 스크립트/시나리오이야기초안.py 가정.json --넣기 --덮기  # 이미 적힌 driver · 딸린행도 초안으로 바꾼다
    python 스크립트/시나리오이야기초안.py 가정.json --전파없이   # 그대로 자리(시나리오 전파 · 엔진 세 번)를 건너뛴다
    python 스크립트/시나리오이야기초안.py 가정.json --축기록     # 멈춤기록에 축 답이 없고 검토의견(멈춤-축)에만 있으면 그 답을 멈춤기록 답[] 에 옮겨 적는다(본선)

왜. 시나리오 축은 멈춤에서 사람이 답한다(`_raw/멈춤기록.json` 의 답 「시나리오 축」). 그 답을 가정의 `시나리오이야기` 로 옮기는 일을
  W 가 손으로 했다(5차 · 6차). 옮기는 일은 기계가 하고, 판단(한줄 · 그대로의 까닭 · 선언 밖 갈림을 딸린행으로 볼지 되돌릴지)은 사람에게 남긴다.

무엇을 옮기나(쪽마다 비관 · 낙관)
  driver   멈춤 답 가운데 노드가 「시나리오 축」 이거나 물음이 시나리오 축 · driver 를 묻는 것의 가장 늦은 답. 답 글에 「driver 298 · 323」
           처럼 따로 적었으면 그 번호, 아니면 `대상` 의 가정 번호.
           멈춤 답이 없으면(멈춤 없이 끝난 회차, 9차 회차 16번) 축 선언에서 후보를 낸다. 가정 `방향선언` 의 방향 있는 줄(비관낮음 · 비관높음)과
           결합 손잡이 방식 「시나리오」 의 대상 줄 가운데 그 쪽에서 기준과 갈린 줄. 차례는 결합 몫(`_raw/결합민감도.json` 분해.주효과)이 큰 묶음부터.
           초안에 `멈춤기록없음` 과 쪽마다 `근거.멈춤기록 = 없음` 을 표지한다. 축을 2~3개로 줄이는 일은 사람이 한다.
           답의 노드 · 물음에 비관 · 낙관이 적혀 있으면 그 쪽만. 가정에 없는 번호는 빼고 주의에 적는다
  딸린행   ① 같은 답 글의 「딸린행 348 · 633」, 없으면 「딸린」 이 든 문장의 괄호 번호(「운반비(752) · 기타 매출(70)은 딸린 행」) ② 그 쪽에서 기준과 값이 갈린 줄
           (엔진 `민감도.시나리오갈림`) 가운데 driver 와 이야기 묶음(`민감도.이야기묶음`)이 같은 줄. 할인 · 영구성장 묶음은 넣지 않는다
           (자체검사 ㉕ 가 따로 운다)
  물음     갈렸는데 driver 와 다른 묶음이고 답 글에도 없는 줄. 딸린행으로 볼지 기준으로 되돌릴지 사람이 정한다(초안에 넣지 않는다)
  그대로   시나리오 전파(`시나리오전파.짓기`, 초안 driver · 딸린행을 얹은 가정)가 「닿음 · 안 움직임」 · 「따라가야 · 안 닿음」 으로 본 시트.
           이미 적힌 그대로는 그대로 둔다. 새 자리의 `까닭` 은 빈 글이다. 까닭은 사람이 적는다(빈 까닭은 자체검사 52 가 계속 운다)
  한줄     옮기지 않는다. 가정에 적힌 글을 초안에 그대로 보인다(W 가 쓴다)
㉕ 셈. 초안 driver · 딸린행으로 자체검사 ㉕ 와 같은 셈(갈린 줄에서 딸린행을 빼고 이야기 묶음 수, driver · 딸린행 밖 묶음)을 미리 찍는다.
  방향선언으로 민 줄은 기준과 값이 갈리므로 갈린 줄에 이미 든다.
가정의 값 칸은 바꾸지 않는다(--넣기 도 `시나리오이야기.<쪽>.driver` · `딸린행` 만 쓴다). 같은 가정 · 같은 멈춤 기록이면 같은 초안(만든날 빼고)이다.
축 답의 원천은 멈춤기록 하나다(8차 회차 6번). 검토의견 `멈춤-축`(의견이 「시나리오 축」 으로 시작하는 멈춤 의견)은 읽어서 driver 로 쓰지 않는다.
  멈춤기록에 축 답이 없고 검토의견에만 있으면 주의로 그 자리를 알린다. 멈춤 답을 적는 본선이 `--축기록` 을 주면 그 글을 노드 「시나리오 축」 ·
  대상 · 축(번호 목록) · 옮김(검토의견 키)으로 멈춤기록 답[] 에 한 줄 더하고 그 답으로 초안을 짓는다. 자체검사 ㊶ 이 같은 줄의 축이 driver 에 옮겨졌는지 본다.
종료 코드. 0 초안을 냈다 · 1 시나리오 축 답이 없다(초안 driver 없음) · 2 입력 오류.
"""
from __future__ import annotations

import argparse
import datetime
import importlib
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
import 정상화                                        # noqa: E402

형식 = "시나리오이야기초안/1"
쪽목록 = ("비관", "낙관")
수따로 = ("할인", "영구성장")                         # 자체검사 ㉕ 가 따로 세는 묶음(시나리오 축에 넣지 않는다)
축물음 = re.compile(r"시나리오\s*(축|driver)|driver", re.I)


def _번호들(글):
    return [m for m in re.findall(r"(?<![\d.])(\d{2,4})(?![\d.%])", "%s" % (글 or ""))]


def _있는번호(가정, n):
    return any(isinstance((가정.get(블) or {}).get(n), dict) for 블 in ("가정", "시점가정", "표"))


def 축답(멈춤):
    """멈춤 기록에서 {쪽: 답}. 시나리오 축 답의 가장 늦은 것(쪽 표기가 없으면 두 쪽 모두)."""
    낸 = {}
    for x in sorted([x for x in ((멈춤 or {}).get("답") or []) if isinstance(x, dict)], key=lambda x: "%s" % x.get("시각") or ""):
        글 = "%s %s" % (x.get("노드") or "", x.get("물음") or "")
        if not (re.search(r"시나리오\s*축", "%s" % (x.get("노드") or "")) or 축물음.search("%s" % (x.get("물음") or ""))):
            continue
        쪽들 = [s for s in 쪽목록 if s in 글] or list(쪽목록)
        for s in 쪽들:
            낸[s] = x
    return 낸


def 의견축(가정):
    """검토의견에 적힌 멈춤 시나리오 축 답 (키, 의견 사전). 키가 「멈춤-축」 이거나 「멈춤」 으로 시작하고 의견이 「시나리오 축」 으로 시작하며
    번호가 든 것. 없으면 (None, None). 멈춤기록에 축 답이 없을 때 알리고 옮길 재료다(driver 원천은 아니다)."""
    for k, o in ((가정.get("검토의견") or {}).items() if isinstance(가정.get("검토의견"), dict) else []):
        if not isinstance(o, dict):
            continue
        글 = "%s" % (o.get("의견") or "")
        if (k == "멈춤-축" or (("%s" % k).startswith("멈춤") and re.match(r"\s*시나리오\s*축", 글))) and _번호들(글):
            return k, o
    return None, None


def 축기록(멈춤, 멈춤경로, 가정, 시각=None):
    """검토의견의 멈춤 축 답을 멈춤기록 답[] 에 한 줄로 옮긴다(이미 축 답이 있으면 하지 않는다). 더한 줄 또는 None."""
    if not 멈춤경로 or not isinstance(멈춤, dict) or 축답(멈춤):
        return None
    k, o = 의견축(가정)
    if not k:
        return None
    번 = list(dict.fromkeys(_번호들(o.get("의견"))))
    줄 = {"시각": 시각 or datetime.datetime.now().strftime("%Y-%m-%dT%H:%M"), "대상": " + ".join(번), "노드": "시나리오 축",
         "물음": "시나리오 축", "답": "%s" % o.get("의견"), "누가": "검토의견.%s 에서 옮김(답한 이는 그 의견의 근거를 본다)" % k,
         "축": 번, "옮김": "검토의견.%s" % k}
    멈춤["답"] = [x for x in (멈춤.get("답") or [])] + [줄]
    with io.open(멈춤경로, "w", encoding="utf-8") as f:
        f.write(json.dumps(멈춤, ensure_ascii=False, indent=1))
    return 줄


_목록 = r"(\d{2,4}(?:\s*[·,]\s*\d{2,4})*)"


def 적은목록(답글, 이름):
    """답 글에 「driver 298 · 323」, 「딸린행 348 · 633」 처럼 이름 뒤에 번호를 줄지어 적었으면 그 번호(없으면 빈 목록)."""
    낸 = []
    for m in re.finditer(이름 + r"\s*:?\s*" + _목록, "%s" % (답글 or ""), re.I):
        낸 += [n for n in _번호들(m.group(1)) if n not in 낸]
    return 낸


def 딸린글(답글):
    """답 글의 딸린 줄. 「딸린행 348 · 633」 처럼 줄지어 적었으면 그것, 아니면 「딸린」 이 든 문장의 괄호 번호."""
    낸 = 적은목록(답글, r"딸린\s*행")
    if 낸:
        return 낸
    for 문 in re.split(r"(?<=[.。])\s+|\n", "%s" % (답글 or "")):
        if "딸린" in 문:
            for 괄 in re.findall(r"\(([^()]*)\)", 문):
                낸 += [n for n in _번호들(괄) if n not in 낸]
    return 낸


def 선언축(가정, 가정경로):
    """멈춤 답이 없을 때의 driver 후보 재료(9차 회차 16번). 반환 ({줄: 결합 몫 | None}, 결합 파일 경로 | None).

    축 선언은 둘이다. 가정 `방향선언` 에서 방향이 있는 줄(비관낮음 · 비관높음, 무방향은 축이 아니다)과
    결합 민감도 손잡이 가운데 방식이 「시나리오」 인 것의 대상 줄(비관 · 낙관 값이 양 끝인 축). 결합 몫은 `_raw/결합민감도.json`
    분해.주효과 의 「몫」 을 손잡이 이름으로 이어 줄에 붙인다(한 손잡이가 여러 줄을 대상으로 하면 같은 몫)."""
    줄 = {}
    for n, d in ((가정.get("방향선언") or {}).items() if isinstance(가정.get("방향선언"), dict) else []):
        if d in ("비관낮음", "비관높음") and ("%s" % n).isdigit():
            줄.setdefault("%s" % n, None)
    결, 결경로 = 정상화.파일찾기("결합민감도.json", 가정경로)
    몫 = {}
    if isinstance(결, dict):
        주 = {"%s" % x.get("이름"): x.get("몫") for x in (((결.get("분해") or {}).get("주효과")) or []) if isinstance(x, dict)}
        for 손 in (결.get("손잡이") or []):
            if not isinstance(손, dict):
                continue
            m = 주.get("%s" % 손.get("이름"))
            for n in (손.get("대상") or []):
                n = "%s" % n
                if not n.isdigit():
                    continue
                if 손.get("방식") == "시나리오":
                    줄.setdefault(n, None)
                if isinstance(m, (int, float)) and not isinstance(m, bool):
                    몫[n] = max(몫.get(n, 0.0), float(m))
    return {n: 몫.get(n) for n in 줄}, 결경로


안닿음까닭 = "구조.영구가치.영구이익기준 = 영구열. 영구기간 이익은 영구기간 열에서 읽고 213(영구 이익률 가감)을 더하지 않는다(엔진/가치.py)"


def 값안닿는줄(가정):
    """12차 한섬 Q13. 이 가정의 구조에서 엔진이 읽지 않는 시나리오 줄. 영구이익기준 = 영구열이면 213. 없으면 빈 집합."""
    구 = (가정.get("구조") or {}) if isinstance(가정.get("구조"), dict) else {}
    영 = 구.get("영구가치") if isinstance(구.get("영구가치"), dict) else {}
    return {"213"} if 영.get("영구이익기준") == "영구열" else set()


def 짓기(가정, 가정경로, 전파=True):
    민엔 = importlib.import_module("엔진.민감도")
    멈춤, 멈춤경로 = 정상화.파일찾기("멈춤기록.json", 가정경로)
    답들 = 축답(멈춤)
    이야기 = 가정.get("시나리오이야기") if isinstance(가정.get("시나리오이야기"), dict) else {}
    낸쪽, 물음, 주의 = {}, [], []
    축후보, 결경로 = ({}, None) if 답들 else 선언축(가정, 가정경로)
    if not 멈춤경로:
        주의.append("_raw/멈춤기록.json 이 없다. driver 를 옮길 답이 없다%s" % (". 멈춤기록 없음으로 표지하고 축 선언(방향선언 · 결합 손잡이)에서 후보를 냈다" if 축후보 else ""))
    elif not 답들:
        주의.append("멈춤 기록에 시나리오 축 답(노드 「시나리오 축」 또는 물음 「시나리오 driver」)이 없다%s" % (". 축 선언에서 후보를 냈다" if 축후보 else ""))
        k, o = 의견축(가정)
        if k:
            주의.append("축 답이 검토의견.%s 「%s」 에만 있다. 원천은 멈춤기록 하나라 driver 로 쓰지 않았다. 멈춤 답을 적는 본선이 `--축기록` 으로 "
                      "멈춤기록 답[] 에 옮긴다" % (k, ("%s" % o.get("의견"))[:80]))
    for 쪽 in 쪽목록:
        옛 = 이야기.get(쪽) if isinstance(이야기.get(쪽), dict) else {}
        답 = 답들.get(쪽)
        drv, 빠진 = [], []
        if 답:
            후 = 적은목록(답.get("답"), "driver") or _번호들(답.get("대상"))   # 답 글이 driver 를 따로 적었으면 그것이 먼저다
            if not 후:                                       # 대상에 번호가 없으면 답 글의 「딸린」 앞 문장에서
                후 = [n for n in _번호들(re.split(r"딸린", "%s" % (답.get("답") or ""))[0])]
            for n in 후:
                (drv if _있는번호(가정, n) else 빠진).append(n)
            drv = list(dict.fromkeys(drv))
            if 빠진:
                주의.append("%s: 멈춤 답의 번호 %s 는 가정에 없다(driver 에서 뺐다)" % (쪽, " · ".join(빠진)))
        try:
            갈림 = 민엔.시나리오갈림(가정, (쪽,))
        except Exception as e:                               # noqa: BLE001
            갈림 = {}
            주의.append("%s: 갈린 줄을 못 셌다(%s)" % (쪽, ("%s" % e)[:120]))
        갈린줄 = {x for g, xs in 갈림.items() if g not in 수따로 for x in xs}
        안닿음 = 값안닿는줄(가정)                               # 12차 한섬 Q13. 영구이익기준 = 영구열이면 213 은 값에 안 닿는다
        if 안닿음 & (갈린줄 | set(drv)):
            주의.append("%s: %s 는 값에 안 닿는다(%s). driver · 딸린행 · ㉕ 셈에서 뺐다" % (
                쪽, " · ".join(sorted(안닿음 & (갈린줄 | set(drv)))), 안닿음까닭))
        갈린줄 -= 안닿음
        drv = [n for n in drv if n not in 안닿음]
        선언근거 = None
        if not 답 and 축후보:                                  # 9차 회차 16번. 멈춤 답이 없는 회차. 축 선언 가운데 이 쪽에서 실제로 갈린 줄을 결합 몫 차례로
            고른 = [n for n in 축후보 if n in 갈린줄 and _있는번호(가정, n) and 민엔.이야기묶음(n) not in 수따로]
            묶몫 = {}
            for n in 고른:
                g = 민엔.이야기묶음(n)
                묶몫[g] = max(묶몫.get(g, -1.0), 축후보[n] if 축후보[n] is not None else -1.0)
            drv = sorted(고른, key=lambda n: (-묶몫[민엔.이야기묶음(n)], 민엔.이야기묶음(n), len(n), n))
            안간 = sorted((n for n in 축후보 if n not in 갈린줄), key=lambda x: (len(x), x))
            선언근거 = {"출처": "축 선언(방향선언 · 결합 손잡이 「시나리오」) · 결합 몫", "멈춤기록": "없음",
                     "결합": os.path.relpath(결경로, os.path.dirname(os.path.abspath(가정경로))) if 결경로 else None,
                     "몫": {n: 축후보[n] for n in drv}, "선언했는데안갈림": 안간}
            if drv and not any(축후보[n] is not None for n in drv):
                주의.append("%s: 결합 몫이 없다(_raw/결합민감도.json 없음 또는 손잡이에 그 줄이 없음). driver 후보는 선언 차례가 아니라 번호 차례다" % 쪽)
        d묶 = {민엔.이야기묶음(x) for x in drv}
        딸 = []
        for n in 딸린글((답 or {}).get("답")):
            if n not in drv and _있는번호(가정, n):
                딸.append(n)
        for n in sorted(갈린줄, key=lambda x: (len(x), x)):
            if n in drv or n in 딸:
                continue
            if 민엔.이야기묶음(n) in d묶:
                딸.append(n)
            elif drv:                                        # driver 가 없으면 견줄 묶음이 없다(주의 한 줄로 둔다)
                물음.append({"쪽": 쪽, "줄": n, "묶음": 민엔.이야기묶음(n),
                           "물음": "%s 에서 %s 줄(묶음 %s)이 기준과 갈렸는데 driver 와 다른 묶음이다. 축이 물고 움직이는 줄이면 딸린행에 적고, 아니면 기준으로 "
                                 "되돌린다(사람이 정한다)" % (쪽, n, 민엔.이야기묶음(n))})
        안민 = [n for n in drv if n not in 갈린줄]
        if 안민:
            주의.append("%s: driver %s 가 기준과 갈리지 않았다(자체검사 ㉕ 「선언했는데 안 민 칸」)" % (쪽, " · ".join(안민)))
        낸쪽[쪽] = {"한줄": 옛.get("한줄") or "", "driver": drv, "딸린행": 딸,
                   "그대로": [dict(g) for g in (옛.get("그대로") or []) if isinstance(g, dict)],
                   "근거": ({"시각": 답.get("시각"), "대상": 답.get("대상"), "답": 답.get("답"), "누가": 답.get("누가")} if 답 else 선언근거),
                   "옛": {"driver": list(옛.get("driver") or []), "딸린행": list(옛.get("딸린행") or [])}}
        # ㉕ 와 같은 셈. 갈린 줄(할인 · 영구성장 뺌)에서 딸린행을 빼고 이야기 묶음으로 센다. 갈린 것이 없으면 driver 를 센다
        묶 = {}
        for x in 갈린줄 - set(딸):
            묶.setdefault(민엔.이야기묶음(x), []).append(x)
        if not 묶:
            for x in drv:
                묶.setdefault(민엔.이야기묶음(x), []).append(x)
        선 = d묶 | {민엔.이야기묶음(x) for x in 딸}
        낸쪽[쪽]["셈"] = {"묶음수": len(묶), "묶음": {k: sorted(v, key=lambda x: (len(x), x)) for k, v in sorted(묶.items())},
                       "선언밖": sorted(set(묶) - 선), "따로갈림": sorted(set(갈림) & set(수따로))}
    # 그대로 자리. 초안 driver · 딸린행을 얹은 가정으로 시나리오 전파를 돌린다
    if 전파 and any(낸쪽[s]["driver"] for s in 쪽목록):
        import copy                                          # noqa: PLC0415
        a = copy.deepcopy(가정)
        a.setdefault("시나리오이야기", {})
        for s in 쪽목록:
            블 = a["시나리오이야기"].setdefault(s, {}) if isinstance(a["시나리오이야기"].get(s, {}), dict) else {}
            블["driver"], 블["딸린행"] = list(낸쪽[s]["driver"]), list(낸쪽[s]["딸린행"])
        try:
            전 = importlib.import_module("시나리오전파")
            산, 까닭 = 전.짓기(a, 가정경로)
        except Exception as e:                               # noqa: BLE001
            산, 까닭 = None, "%s" % e
        if 까닭 or not 산:
            주의.append("시나리오 전파를 못 돌렸다(%s). 그대로 자리는 비었다" % ("%s" % 까닭)[:160])
        else:
            for s in 쪽목록:
                있는 = {"%s" % g.get("줄") for g in 낸쪽[s]["그대로"]}
                for r in ((산.get("쪽") or {}).get(s) or {}).get("표") or []:
                    if r.get("상태") in ("닿음 · 안 움직임", "따라가야 · 안 닿음") and r.get("경보") and r.get("시트") not in 있는:
                        낸쪽[s]["그대로"].append({"줄": r["시트"], "까닭": ""})
                        물음.append({"쪽": s, "줄": r["시트"], "묶음": "",
                                   "물음": "%s 에서 %s 시트가 「%s」. 이 이야기에서 왜 그대로인지 까닭을 적거나, 따라가야 하면 배선 · 딸린행으로 잇는다(사람이 정한다)"
                                         % (s, r["시트"], r["상태"])})
    낸 = {"형식": 형식, "만든날": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
         "가정": os.path.basename(가정경로), "멈춤기록": os.path.relpath(멈춤경로, os.path.dirname(os.path.abspath(가정경로))) if 멈춤경로 else None,
         "쪽": 낸쪽, "물음": 물음, "주의": 주의,
         "멈춤기록없음": bool(축후보) and not 답들,
         "안내": ("초안이다. 멈춤기록 없음. driver 는 축 선언(방향선언 · 결합 손잡이) 가운데 그 쪽에서 갈린 줄을 결합 몫 차례로 낸 후보다. "
                "축 2~3개로 줄이고 멈춤 답으로 확정하는 일은 사람이 한다" if (축후보 and not 답들) else
                "초안이다. driver 는 멈춤 답을 옮겼고 딸린행은 같은 이야기 묶음의 갈린 줄이다. 한줄 · 그대로의 까닭 · 물음은 사람이 정한다")}
    return 낸


def 넣기(가정, 초안, 덮기=False):
    """초안의 driver · 딸린행을 가정 `시나리오이야기` 에 넣는다(빈 칸만 · 덮기면 바꾼다). 한줄 · 그대로는 건드리지 않는다. 바꾼 칸 목록."""
    바꿈 = []
    이야기 = 가정.setdefault("시나리오이야기", {})
    for 쪽, v in (초안.get("쪽") or {}).items():
        if not v.get("driver"):
            continue
        if isinstance(v.get("근거"), dict) and v["근거"].get("멈춤기록") == "없음":   # 축 선언 후보는 사람이 멈춤 답으로 확정한 뒤 넣는다
            continue
        블 = 이야기.setdefault(쪽, {})
        if not isinstance(블, dict):
            continue
        for 키 in ("driver", "딸린행"):
            if 덮기 or not 블.get(키):
                새 = [int(x) if "%s" % x and ("%s" % x).isdigit() else x for x in v[키]]
                if [("%s" % x) for x in (블.get(키) or [])] != [("%s" % x) for x in 새]:
                    블[키] = 새
                    바꿈.append("%s.%s" % (쪽, 키))
    return 바꿈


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
            print("  주의 지은 때 가정 지문을 적지 못했다(닫힘검사는 이 산출을 기억 · 시각으로 본다)")
    except Exception:                                    # noqa: BLE001
        print("  주의 지은 때 가정 지문을 적지 못했다(닫힘검사는 이 산출을 기억 · 시각으로 본다)")


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="멈춤 답에서 시나리오이야기 driver · 딸린행 · 그대로 초안")
    ap.add_argument("가정")
    ap.add_argument("--낼", default=None, help="초안 경로(기본: 가정 곁 _raw/시나리오이야기_초안.json)")
    ap.add_argument("--넣기", action="store_true", help="초안 driver · 딸린행을 가정에 넣는다(빈 칸만)")
    ap.add_argument("--덮기", action="store_true", help="--넣기 와 함께. 이미 적힌 driver · 딸린행도 바꾼다")
    ap.add_argument("--전파없이", action="store_true", help="그대로 자리(시나리오 전파)를 건너뛴다")
    ap.add_argument("--축기록", action="store_true", help="멈춤기록에 축 답이 없고 검토의견(멈춤-축)에만 있으면 멈춤기록 답[] 에 옮긴다")
    a = ap.parse_args()
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("가정을 못 읽었다: %s" % e)
        return 입력오류
    if a.축기록:
        멈춤, 멈춤경로 = 정상화.파일찾기("멈춤기록.json", a.가정)
        줄 = 축기록(멈춤, 멈춤경로, 가정)
        print("축기록: %s" % (("멈춤기록 답[] 에 한 줄 더함(%s · 대상 %s)" % (줄["옮김"], 줄["대상"])) if 줄
                             else "옮기지 않음(멈춤기록이 없거나 이미 축 답이 있거나 검토의견에 멈춤 축 답이 없다)"))
    지문 = _지은지문(가정, "시나리오이야기_초안.json")      # 고침 40회 D26-6. 읽은 가정의 지문(짓기 전)
    초안 = 짓기(가정, a.가정, 전파=not a.전파없이)
    밖 = a.낼 or os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw", "시나리오이야기_초안.json")
    os.makedirs(os.path.dirname(밖), exist_ok=True)
    io.open(밖, "w", encoding="utf-8").write(json.dumps(초안, ensure_ascii=False, indent=1))
    _지은지문적기(밖, 지문)
    print("시나리오이야기 초안. %s" % 밖)
    for 쪽, v in 초안["쪽"].items():
        셈 = v["셈"]
        print("  %s  driver %s · 딸린행 %s · 그대로 %d(까닭 빈 %d) · ㉕ 묶음 %d개(%s)%s" % (
            쪽, " · ".join(v["driver"]) or "없음", " · ".join(v["딸린행"]) or "없음", len(v["그대로"]),
            sum(1 for g in v["그대로"] if len(("%s" % g.get("까닭") or "").strip()) < 10), 셈["묶음수"], " · ".join(셈["묶음"]) or "없음",
            (" · 선언 밖 %s" % " · ".join(셈["선언밖"])) if 셈["선언밖"] else ""))
        if v["driver"] and isinstance(v.get("근거"), dict) and v["근거"].get("멈춤기록") == "없음":
            print("    멈춤기록 없음. 축 선언 · 결합 몫 후보: %s" % " · ".join(
                "%s(%s)" % (n, ("몫 %.3f" % v["근거"]["몫"][n]) if v["근거"]["몫"].get(n) is not None else "몫 없음") for n in v["driver"]))
        if v["옛"]["driver"] and sorted("%s" % x for x in v["옛"]["driver"]) != sorted(v["driver"]):     # 차례만 다른 것은 같다
            print("    가정에 적힌 driver %s 와 다르다" % " · ".join("%s" % x for x in v["옛"]["driver"]))
    for q in 초안["물음"]:
        print("  물음 %s" % q["물음"])
    for x in 초안["주의"]:
        print("  주의 %s" % x)
    if a.넣기:
        바꿈 = 넣기(가정, 초안, a.덮기)
        if 바꿈:
            io.open(a.가정, "w", encoding="utf-8").write(json.dumps(가정, ensure_ascii=False, indent=1))
            _지은지문적기(밖, _지은지문(가정, "시나리오이야기_초안.json"))     # 이 도구가 초안대로 넣은 가정이 지은 때 값이다
        print("  넣기: %s" % (" · ".join(바꿈) if 바꿈 else ("바꾼 칸 없음(멈춤기록 없음 후보는 넣지 않는다. 멈춤 답으로 확정한 뒤 넣는다)"
                                                           if 초안.get("멈춤기록없음") else "바꾼 칸 없음(이미 적혀 있다. 바꾸려면 --덮기)")))
    return 통과 if any(v["driver"] for v in 초안["쪽"].values()) else 발견


if __name__ == "__main__":
    sys.exit(main())
