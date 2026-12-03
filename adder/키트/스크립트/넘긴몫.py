# -*- coding: utf-8 -*-
"""넘긴몫 — 판정을 다른 자리(15번 워크북 · 사람 · 검증 갈래)로 넘긴 몫을 한 장부에 모은다(S10-02 · 2026-10-18).

넘긴 몫이 흩어져 있으면 막는 길에 닿지 않는다 — 자체검사의 「→ 15번 … 가 판정」 줄은 목록(rc 무영향)이고, 거친 바퀴의 문항 · 범위 문항이
답을 받았는지, V1~V4 의 「사람이 볼 것」이 닫혔는지, 기본값으로 둔 판단이 사람 확인을 받았는지 읽는 기계가 없었다(S10 리뷰 실측: 예측 매출 0 ·
인건비 0 이 목록으로만 지나갔다). 이 장부가 그 정본이고 **납품관문과 8단계 「넘기기 전 점검」이 미결 0(또는 사유 적힘)을 요구한다.**

    python 스크립트/넘긴몫.py 가정.json                      # _raw/넘긴몫.json 을 (다시) 쓰고 요약을 찍는다 — 미결이 있으면 rc 1
    python 스크립트/넘긴몫.py 가정.json --사유 <키> "<사유>"   # 그 줄을 사유와 함께 닫는다(사람이 적는다 — 다시 써도 사유는 남는다)
    python 스크립트/넘긴몫.py 가정.json --보기                # 쓰지 않고 보기만

모으는 것(있는 것만 — 회사 · 업종 이름은 어디에도 없다)
  15번      자체검사의 「→ 15번 X-n 가 판정」 줄 — 워크북 마감 기록(「마감」이고 그 번호가 미완목록에 없음)이 있으면 닫힘, 없으면 미결
  검토      자체검사의 검토 경보(「검토 R-n — `검토의견.R-n` 로 닫는다」) — 닫히지 않은 것
  멈춤      `_raw/멈춤기록.json` 의 마지막 멈춤 문항(값 문항 · 범위 문항) — 같은 대상 · 노드의 답(`답[]`)이 멈춤 시각 뒤에 없으면 미결
  지도      동인진단이 돈 회차인데 동인 지도가 없음 · 원가 노드의 성격확정(사람)이 없음
  기본값    가정의 근거 칸(근거 · 원천근거 · WACC근거)에 「[기본값]」 · 「[판단] 기본값」 딱지 — 사람 답 대신 둔 기본값(사람 확인 대기).
            `[기본값]` 은 정식 출처 딱지다(가정_스키마 「출처 딱지」 · S10R1-N3) — 답이 없어 규칙의 기본으로 둔 칸은 근거 첫 칸을 `[기본값]` 으로 시작한다
  기본값 의심  판단 칸(동인 지도 · 거친 바퀴의 판단칸) · 멈춤 문항 대상인데 근거 첫 칸이 `[판단]` 이고 멈춤기록에 그 대상의 답이 없는 칸 —
            사람 답 없이 기본값을 두고 `[판단]` 으로 적었을 수 있다(`기본값의심` — 자체검사 ⑯ 도 같은 함수로 목록을 낸다)
  검증      `_raw/검증_V1~V4.md` 의 「사람이 볼 것」 절의 항목
  critical  `_raw/모순장부.json` 의 critical 가운데 해소 · 승격이 없는 것
  원천 물음  `_raw/원천_조립.json` 의 「물음」(dart_원천 이 낸 판단 행 · 사람이 가를 물음, 넥센 6차 결함 2). 가정 `소비처` 에 분류 낱말을 적으면
            (기본 분류가 있는 줄은 기본과 다르게 적거나 `--사유`) 닫힌다. 원천 칸 물음(98 따위)은 그 칸에 값과 근거가 서면 닫힌다.
            번호 없는 물음(구조 단절 따위)도 싣는다. `--사유` 로 닫고, 구조 단절은 `관측.구조블록시작연도` 를 적으면 닫힌다(11차)
            구조 단절 물음에는 편입 회사 크기 칸(`편입크기` 따위. 물음 칸 또는 `_raw/거친바퀴.json` 머리)이 있으면 끝에 붙인다(판정 4회차)
  매출 정의  손익계산서에 총액 매출과 다른 수익 지표(`거친바퀴.매출정의물음`, 판단값 `거친범위.순액지표낱말`)가 있으면 어느 분모 위에
            세울지 묻는다. `--사유` 로 닫는다(11차 제일기획 3절). 근거 파일은 연결 재무 파일을 먼저 적는다(판정 4회차)
  미배선 축  `_raw/매출스트림_웹조사.json` 의 축(B1 `scenario_axes[]` · B2 `축추가[]`) 가운데 `_raw/축배선.json` 으로 가정 줄에 잇지 않은 것
            (`거친바퀴.미배선축`. 한 표의 `B1축_미배선` · `B2축_미배선` 과 같은 셈). 축을 배선하면 줄이 사라지고, 축배선 줄이나 축 항목의
            `안담은사유`(20자 넘게)를 적으면 닫힌다
  확인 불가  `_raw/동인원천.json` 의 `확인불가[]`(동인원천이 읽지 못한 칸 · 사업지표 보류). 원천 칸 번호면 가정 원천에 값과 근거가
            서면 닫히고, 그 밖은 `--사유` 로 닫는다(판정 3회차 C3)
닫는 법 — 원인을 고치고 다시 돌리거나(그 줄이 사라진다), 고치지 않을 까닭이 있으면 `--사유` 로 적는다(사유가 있는 줄은 미결로 세지 않는다).
종료 코드 — 0 미결 0 · 1 미결 있음 · 2 입력 오류
"""
import argparse
import datetime
import glob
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
from 종료코드 import 통과, 발견, 입력오류                # noqa: E402

파일이름 = "넘긴몫.json"
기본값딱지 = re.compile(r"\[기본값\]|\[Default\]|\[판단\]\s*기본값|\[Judgment\]\s*default", re.I)
_15번 = re.compile(r"→\s*((?:15번\s+[ICR]-\d+\S*\s*(?:·\s*)?)+)\s*가 판정")
_번호들 = re.compile(r"([ICR]-\d+)")
_검토 = re.compile(r"\(검토 (R-\d+)")


_시나리오re = re.compile(r"\[?(비관|기준|낙관)\]?")
_같은물음넘김 = re.compile(r"같은 물음: 넘긴 몫 원천 물음")


def _시나리오빼기(머리):
    """판정7 S7-1. 경보 머리에서 시나리오 낱말(비관 · 기준 · 낙관)을 뺀 글. 시나리오만 다른 같은 경보를 한 줄로 묶는 키."""
    return re.sub(r"\s+", " ", _시나리오re.sub("", 머리, count=1)).strip()[:80]


def _펴기(글):
    """판정7 S7-1 · O7-3. 여러 줄 경보를 한 줄로 편다(줄 사이 「 / 」). 장부는 첫 줄만 실어 뒤 줄(손잡이 · 행 이름)을 잃었다."""
    return " / ".join(l.strip() for l in ("%s" % 글).replace("PLACE_N", "\n").split("\n") if l.strip())


def _읽기(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _키(*조각):
    return hashlib.md5("|".join("%s" % x for x in 조각).encode("utf-8")).hexdigest()[:10]


def _칸값(가정, 블록, 번):
    """근거 블록의 번호 칸이 가리키는 가정 값(3차 회차 6번 — 넘긴몫 키를 글이 아니라 칸과 값에 묶는다). 근거 → 가정 · 시점가정 · 표,
    원천근거 → 원천, WACC근거 → WACC. 못 찾으면 None(그때도 키는 칸에 묶인다)."""
    곳 = {"근거": ("가정", "시점가정", "표"), "원천근거": ("원천",), "WACC근거": ("WACC",), "소비처": ("소비처",)}.get(블록, ())
    for k in 곳:
        d = 가정.get(k)
        if isinstance(d, dict) and str(번) in d:
            return d[str(번)]
    return None


def 사유찾기(사유표, x):
    """줄 x 의 사유 — 지금 키, 없으면 옛 키(글 해시 키 — 3차 회차 6번 전 장부)로 찾는다. 옛 키는 글이 그대로일 때만 같다."""
    return 사유표.get(x["키"]) or (사유표.get(x["옛키"]) if x.get("옛키") else None)


def _첫줄(글, 길=240):
    return re.sub(r"\*\*", "", ("%s" % 글).strip().split("\n")[0]).strip()[:길]


def 마감기록(회차):
    # 회차 바로 아래 · _raw · 한 단계 아래 폴더(워크북을 짓는 폴더에 마감 기록을 두는 회차 — 회차 20261023 `짓기/`)
    후보 = sorted(set(glob.glob(os.path.join(회차, "*마감*.json")) + glob.glob(os.path.join(회차, "_raw", "*마감*.json"))
                    + glob.glob(os.path.join(회차, "*", "*마감*.json"))),
                key=lambda p: -os.path.getmtime(p))
    for p in 후보:
        d = _읽기(p)
        if isinstance(d, dict) and "판정" in d and "가정" in d:
            return d, p
    return None, None


def _멈춤답대상(기록):
    """멈춤기록의 답[] 이 가리킨 대상 번호 · 이름 집합(시각 무관 — 한 번이라도 답한 칸)."""
    낸 = set()
    for a in ((기록 or {}).get("답") or []) if isinstance(기록, dict) else []:
        if not isinstance(a, dict):
            continue
        대 = a.get("대상")
        for y in (대 if isinstance(대, list) else ("%s" % 대).split("+")) if 대 else ():
            낸.add(("%s" % y).replace("A-", "").strip())
        if a.get("노드"):
            낸.add(("%s" % a["노드"]).strip())
    return 낸


def 기본값의심(가정, 가정경로, 원천폴더=None):
    """S10R1-N3 — 판단 칸(동인 지도 노드의 판단칸 · 거친 바퀴의 판단칸) · 멈춤 문항 대상(거친 바퀴 표의 문항)인데 근거 첫 칸이 `[판단]` 이고
    (「기본값」 낱말 없음) 멈춤기록에 그 대상의 답이 없으면 「기본값 의심」 → [(번호, 근거 첫 칸, 출처)]. 본선이 답 없이 기본값을 두고 `[판단]` 으로
    적으면 기본값 딱지 장부가 0 건이 되던 틈(리뷰 대행의 딱지에만 기대던 틈)을 메운다. 숫자 번호(가정 칸)만 본다 — 구조 선택 칸은 근거 칸이 없다."""
    회차 = os.path.dirname(os.path.abspath(가정경로)) if 가정경로 else os.getcwd()
    폴더 = 원천폴더 or os.path.join(회차, "_raw")
    대상 = {}
    거 = _읽기(os.path.join(폴더, "거친바퀴.json"))
    if isinstance(거, dict):
        for x in 거.get("판단칸") or []:
            if isinstance(x, dict) and ("%s" % x.get("번호", "")).isdigit():
                대상.setdefault("%s" % x["번호"], "판단 칸(%s)" % (x.get("노드") or "-"))
        for r in 거.get("표") or []:
            if isinstance(r, dict) and r.get("문항"):
                for y in r.get("대상") or []:
                    y = ("%s" % y).replace("A-", "").strip()
                    if y.isdigit():
                        대상.setdefault(y, "멈춤 문항(%s)" % (r.get("이름") or y)[:30])
    지도 = _읽기(os.path.join(폴더, "동인지도.json"))
    if isinstance(지도, dict):
        for n in 지도.get("노드") or []:
            for 칸 in (n.get("판단칸") or []) if isinstance(n, dict) else []:
                if isinstance(칸, dict) and ("%s" % 칸.get("번호", "")).isdigit():
                    대상.setdefault("%s" % 칸["번호"], "판단 칸(%s)" % (n.get("노드") or "-"))
    답 = _멈춤답대상(_읽기(os.path.join(폴더, "멈춤기록.json")))
    낸 = []
    근거 = 가정.get("근거") if isinstance(가정.get("근거"), dict) else {}
    for 번 in sorted(대상, key=int):
        넷 = 근거.get(번)
        첫 = ("%s" % (넷[0] if isinstance(넷, list) and 넷 else (넷 or ""))).strip()
        if ((첫.startswith("[판단]") or 첫.lower().startswith("[judgment]")) or 첫.lower().startswith("[judgment]")) and not 기본값딱지.search(첫) and 번 not in 답:
            낸.append((번, 첫, 대상[번]))
    return 낸


편입크기칸 = ("편입크기", "편입회사크기", "편입규모")


def _크기수(k, x):
    """편입 크기 칸 하나를 사람이 읽는 꼴로. 배수 칸은 「배」, 비(比) 칸은 %, 큰 금액은 천 단위 쉼표, 목록은 빼고 적는다."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None if isinstance(x, (list, dict)) else "%s %s" % (k, x)
    if k.endswith("배수"):
        return "%s %.3f배" % (k, x)
    if k.endswith("비") or k.endswith("몫"):
        return "%s %.2f%%" % (k, x * 100)
    return "%s %s" % (k, "{:,.0f}".format(x) if abs(x) >= 1000 else ("%.4g" % x))


def _크기말(v):
    """판정 5회차 J5-2. 거친 바퀴가 지은 「글」 이 있으면 그것만 쓴다(칸 꼴이 바뀌어도 글이 정본이다). 없을 때만 칸을 사람이 읽는 꼴로 잇는다."""
    if isinstance(v, dict):
        if isinstance(v.get("글"), str) and v["글"].strip():
            return v["글"].strip()
        return " · ".join(t for t in (_크기수(k, x) for k, x in v.items() if x not in (None, "") and k not in ("해", "근거")) if t)
    if isinstance(v, (list, tuple)):
        return " / ".join(t for t in (_크기말(x) for x in v) if t)
    return ("%s" % v).strip() if v not in (None, "") else ""


def _편입크기글(q, 폴더):
    """판정 4회차(J1). 구조 단절 물음에 편입 회사 크기(매출 · 자산 · 연결 대비 몫)를 붙인다. 크기는 다른 도구(거친 바퀴)가 낼 칸이라
    아직 없을 수 있다. 물음 자체의 칸, 또는 `_raw/거친바퀴.json` 머리의 같은 이름 칸(해가 물음 이름의 해와 맞는 것)에 있으면 싣고, 없으면 빈 글."""
    for k in 편입크기칸:
        t = _크기말(q.get(k))
        if t:
            return " (편입 회사 크기: %s)" % t
    바 = _읽기(os.path.join(폴더, "거친바퀴.json"))
    해들 = set(re.findall(r"\d{4}", "%s" % (q.get("이름") or "")))
    for k in 편입크기칸:
        v = 바.get(k) if isinstance(바, dict) else None
        if isinstance(v, list):
            v = [x for x in v if not (isinstance(x, dict) and x.get("해") and not (set(re.findall(r"\d{4}", "%s" % x.get("해"))) & 해들))]
        t = _크기말(v)
        if t:
            return " (편입 회사 크기: %s)" % t
    t = _작은편입글(바, 해들)
    return (" (편입 회사 크기: %s)" % t) if t else ""


작은편입머리 = "작은 편입, 뺌 안 함"      # 거친바퀴.작은편입머리 와 같은 글이어야 한다(그쪽을 바꾸면 여기도 바꾼다)


def _작은편입글(바, 해들):
    """판정 6회차 J6-4. 거친 바퀴 머리 `편입크기` 는 범위에서 뺀 해만 싣는다. 편입 크기가 판단값 `거친범위.편입크기문턱` 아래라 빼지 않은 해는
    범위 출처 글에만 「작은 편입, 뺌 안 함 YYYY(…)」 로 남는다. 그 괄호 안 글을 찾아 「그 해를 범위에서 빼지 않음」 과 함께 돌려준다. 없으면 빈 글."""
    글들 = []

    def 훑기(o):
        if isinstance(o, str):
            if 작은편입머리 in o:
                글들.append(o)
        elif isinstance(o, dict):
            for v in o.values():
                훑기(v)
        elif isinstance(o, list):
            for v in o:
                훑기(v)
    훑기(바)
    for 글 in 글들:
        for mo in re.finditer(re.escape(작은편입머리) + r"\s*(\d{4})\(", 글):
            if mo.group(1) not in 해들:
                continue
            i, 깊이 = mo.end(), 1
            while i < len(글) and 깊이:
                깊이 += {"(": 1, ")": -1}.get(글[i], 0)
                i += 1
            if not 깊이:
                return "%s. 거친 바퀴가 이 해를 매출 증가율 범위에서 빼지 않았다(%s)" % (글[mo.end():i - 1], 작은편입머리)
    return ""


def _연결근거(폴더, x):
    """판정 4회차. 매출 정의 물음의 근거 파일을 연결 재무 파일로 댄다(엔진 매출은 연결이다). `거친바퀴.매출정의물음` 은 파일 이름 차례로
    별도 파일을 먼저 집는다. 같은 계정이 연결 파일(`dart_재무_연결_*.json`)의 손익계산서에 있으면 그 파일을, 없으면 물음이 집은 파일을 적는다.
    글 끝에 붙여 줄 키(글 앞 80자)는 바뀌지 않는다."""
    계정 = ("%s" % (x.get("계정") or "")).strip()
    for p in sorted(glob.glob(os.path.join(폴더, "dart_재무_연결_*.json"))):
        d = _읽기(p)
        for r in ((d or {}).get("list") or []) if isinstance(d, dict) else []:
            if isinstance(r, dict) and r.get("sj_div") in ("IS", "CIS") and ("%s" % (r.get("account_nm") or "")).strip() == 계정:
                return " (근거 _raw/%s, 연결)" % os.path.basename(p)
    f = x.get("파일")
    return (" (근거 _raw/%s%s)" % (f, ", 별도. 연결 파일에서 이 계정을 찾지 못했다" if "별도" in f else "")) if f else ""


다른자기저 = ("다른자", "다른정의")      # 「다른범위」(급여와 인원의 범위 차 · 묶음 태그)는 자체검사 ㊴ 목록에 표지만 단다


def _수들(v):
    """가정 칸 값(스칼라 · 시나리오 · 열 사전)의 숫자 잎 목록."""
    if isinstance(v, bool):
        return []
    if isinstance(v, (int, float)):
        return [float(v)]
    if isinstance(v, dict):
        return [y for k in v for y in _수들(v[k])]
    if isinstance(v, list):
        return [y for k in v for y in _수들(k)]
    return []


def _값글(값들):
    if not 값들:
        return "없음"
    a, b = min(값들), max(값들)
    return ("%.4g" % a) if abs(a - b) <= 1e-12 else "%.4g ~ %.4g" % (a, b)


def 엔진자범위(칸, 결합, 번):
    """판정7 S7-2 · J7-3. 다른 자 칸의 엔진 자 범위. 돌려주는 것은 {"글", "출처", "안"(값들이 범위 안인가)} 또는 None.
    ① 결합민감도 손잡이(`손잡이` · `뺀손잡이`)의 `다시쓴범위` {하, 상, 근거}(judge-21. 하 · 상은 그 줄의 값)
    ② 동인진단 판단 칸 `대조` 가운데 「가정 원천」 으로 「다시 잰」 값(회계연도 열만. 없으면 모든 열)의 최소 ~ 최대."""
    for h in (list((결합 or {}).get("손잡이") or []) + list((결합 or {}).get("뺀손잡이") or [])) if isinstance(결합, dict) else []:
        if not isinstance(h, dict) or not isinstance(h.get("다시쓴범위"), dict):
            continue
        if 번 not in {("%s" % y).replace("A-", "").strip() for y in (h.get("대상") or [])}:
            continue
        d = h["다시쓴범위"]
        a, b = d.get("하"), d.get("상")
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            lo, hi = min(a, b), max(a, b)                 # 결합 `다시쓴범위` 의 하 · 상은 그 줄의 값이다(오프셋이 아니다)
            폭 = max(abs(hi - lo) * 0.01, 1e-9)
            return {"글": "[%.4g, %.4g]" % (lo, hi), "출처": "결합 다시쓴범위%s" % ((". %s" % ("%s" % d["근거"])[:80]) if d.get("근거") else ""),
                    "안": (lambda 값들, lo=lo, hi=hi, 폭=폭: bool(값들) and all(lo - 폭 <= x <= hi + 폭 for x in 값들))}
    for k, v in ((칸.get("대조") or {}).items() if isinstance(칸.get("대조"), dict) else []):
        if "가정 원천" in k and "다시 잰" in k and isinstance(v, dict):
            쌍 = [(c, x) for c, x in v.items() if isinstance(x, (int, float)) and not isinstance(x, bool)]
            연 = [x for c, x in 쌍 if ("%s" % c).startswith("FY")] or [x for _c, x in 쌍]
            if not 연:
                continue
            lo, hi = min(연), max(연)
            폭 = max(abs(hi - lo) * 0.01, 1e-9)
            return {"글": "[%.4g, %.4g]" % (lo, hi), "출처": "동인진단 대조: %s" % k[:40],
                    "안": (lambda 값들, lo=lo, hi=hi, 폭=폭: bool(값들) and all(lo - 폭 <= x <= hi + 폭 for x in 값들))}
    return None


def _빈열(글):
    """판정7 한섬 Q8. 확인 불가 글이 짚은 빈 열(「뒤 열 FY2025A · 1H26A 을 찾지 못했다」) 목록. 못 읽으면 빈 목록."""
    m = re.search(r"뒤 열\s+(.+?)\s*(?:을|를)\s*찾지 못했다", "%s" % 글)
    return re.findall(r"(?:FY\d{4}A|\d[HQ]\d{2}A)", m.group(1)) if m else []


def 결합범위물음(결):
    """판정 5회차 S5-1 · J5-1. `_raw/결합민감도.json` 의 손잡이(`손잡이` · `뺀손잡이`) 가운데 `범위밖` 이면서 범위 근거가 약하다는 표지(`범위약`)가 있거나
    덮여 결합에서 뺀(`덮은손잡이`) 것의 물음 글 목록. 결합 경보는 이런 손잡이를 단정하지 않으므로 사람이 범위를 정하는 자리를 여기에 둔다."""
    낸 = []
    if not isinstance(결, dict):
        return 낸
    for h in list(결.get("손잡이") or []) + list(결.get("뺀손잡이") or []):
        if not isinstance(h, dict) or not h.get("범위밖") or not (h.get("범위약") or h.get("덮은손잡이")):
            continue
        a, b = h.get("하"), h.get("상")
        범 = ("지금 값 대비 [%+.4g, %+.4g]" % (a, b)) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else "범위 미상"
        약 = ("범위 근거가 약하다(%s). " % h["범위약"]) if h.get("범위약") else ""
        덮 = ("결합에서는 뺐다(뒤의 시나리오 손잡이가 그 줄을 덮는다: %s). " % " · ".join("%s" % n for n in h["덮은손잡이"])[:80]) if h.get("덮은손잡이") else ""
        낸.append("%s: 지금 값이 근거 범위 밖이다(%s, %s). %s%s기준 주당가치가 틀렸다고 단정하지 않는다. 이 범위가 예측을 대표하는지 정한다. "
                 "범위를 다시 세우거나 지금 값을 둔 까닭을 `--사유` 로 적는다" % (h.get("이름"), 범, h["범위밖"], 약, 덮))
    return 낸


def _자체검사(가정, 가정경로):
    import 자체검사 as _자                                 # noqa: PLC0415
    return _자.검사결과(가정, 복사=True, 가정경로=가정경로)


def 모으기(가정, 가정경로, 원천폴더=None, 자체검사포함=True):
    """→ [{"키", "출처", "종류", "글", "번호", "상태"("미결" · "닫힘"), "닫힘까닭"}].
    `자체검사포함=False` 면 자체검사 몫(15번 판정 · 검토 경보)을 빼고 모은다 — 부르는 쪽이 자체검사 결과와
    워크북 마감을 따로 볼 때 같은 것을 다시 세지 않게 한다."""
    회차 = os.path.dirname(os.path.abspath(가정경로))
    폴더 = 원천폴더 or os.path.join(회차, "_raw")
    줄 = []

    def 넣기(출처, 종류, 글, 번호=None, 닫힘=None, 칸=None, 길=240, 키글=None):
        """칸 = (블록, 번호) 면 키를 칸과 그 값에 묶는다(근거 글을 다듬어도 닫힘이 풀리지 않고, 값이 바뀌면 다시 열린다 — 3차 회차 6번).
        칸이 없는 줄(도구가 낸 글)은 종전대로 글에 묶는다. 길 = 장부에 남기는 글 길이(키는 글 앞 80자라 길이와 무관하다).
        키글 = 키를 셀 글(판정7 S7-1. 여러 줄 경보를 한 줄로 펴 실을 때 키는 종전처럼 첫 줄로 센다)."""
        옛키 = _키(출처, 종류, 번호, _첫줄(글 if 키글 is None else 키글)[:80])
        if 칸:
            값 = json.dumps(_칸값(가정, 칸[0], 칸[1]), ensure_ascii=False, sort_keys=True)
            키 = _키(출처, 종류, "칸", 칸[0], 칸[1], "값", 값)
        else:
            키 = 옛키
        줄.append({"키": 키, "출처": 출처, "종류": 종류, "번호": 번호, "글": _첫줄(글, 길),
                  "상태": "닫힘" if 닫힘 else "미결", "닫힘까닭": 닫힘})
        if 키 != 옛키:
            줄[-1]["옛키"] = 옛키

    # ── 자체검사 — 15번으로 넘긴 줄 · 닫히지 않은 검토 경보
    마, 마곳 = 마감기록(회차)
    미완 = {("%s" % (x.get("번호") or "")) for x in ((마 or {}).get("미완목록") or []) if isinstance(x, dict)}
    결 = None
    try:
        if 자체검사포함:
            결 = _자체검사(가정, 가정경로)
    except Exception as e:                                  # noqa: BLE001
        넣기("자체검사", "검사 못 돎", "자체검사를 돌리지 못했다 — %s: %s" % (type(e).__name__, e))
    for 검 in ((결 or {}).get("검사") or []):
        기호 = 검.get("기호") or ""
        for x in 검.get("목록") or []:
            m = _15번.search("%s" % x)
            if not m:
                continue
            번호들 = _번호들.findall(m.group(1))
            닫 = None
            if isinstance(마, dict) and 마.get("판정") == "마감" and not (set(번호들) & 미완):
                닫 = "워크북 마감(%s) — 15번 %s 통과" % (os.path.basename(마곳), " · ".join(번호들))
            넣기("자체검사 %s" % 기호, "15번 판정", x, " · ".join(번호들), 닫)
        # 판정7 S7-1. 「검토 R-n」 꼬리표가 없는 경보도 싣는다(㉖ 반기 금액 · 물량 역방향 · 스프레드 · 인건비율 따위가 장부에 닿지 않았다).
        # 키는 검사 기호와 글 머리. 시나리오 낱말만 다른 같은 글은 한 줄로 묶고 시나리오를 적는다(정보는 그대로 남는다).
        # 여러 줄 경보는 한 줄로 펴서 싣는다(판정7 O7-3. 첫 줄만 실어 뒤 줄의 손잡이가 장부에 닿지 않았다). 키는 종전처럼 첫 줄로 센다
        묶음 = {}
        for x in 검.get("경보") or []:
            x = "%s" % x
            if x.strip().startswith("방향 미선언 "):
                continue                                    # 자체검사도 세지 않는 줄
            m = _검토.search(x)
            if m:
                넣기("자체검사 %s" % 기호, "검토 의견", _펴기(x), m.group(1), 길=1200, 키글=x)
                continue
            m = _15번.search(x)
            if m:
                번호들 = _번호들.findall(m.group(1))
                닫 = None
                if isinstance(마, dict) and 마.get("판정") == "마감" and not (set(번호들) & 미완):
                    닫 = "워크북 마감(%s). 15번 %s 통과" % (os.path.basename(마곳), " · ".join(번호들))
                넣기("자체검사 %s" % 기호, "15번 판정", _펴기(x), " · ".join(번호들), 닫, 길=600, 키글=x)
                continue
            if _같은물음넘김.search(x):
                continue                                    # 같은 물음을 원천 물음 줄이 이미 싣는다(㉟ 공급자금융)
            머리 = _시나리오빼기(_첫줄(x))
            시 = _시나리오re.search(_첫줄(x))
            if 머리 in 묶음:
                if 시:
                    묶음[머리][1].append(시.group(1))
                continue
            묶음[머리] = (x, [시.group(1)] if 시 else [])
        for 머리, (x, 시들) in 묶음.items():
            덧 = (" (같은 경보: 시나리오 %s)" % " · ".join(시들)) if len(시들) > 1 else ""
            넣기("자체검사 %s" % 기호, "자체검사 경보", _펴기(x) + 덧, None, 길=1200 + len(덧), 키글=머리)

    # ── 멈춤 — 마지막 멈춤의 문항(값 · 범위)과 답
    기록 = _읽기(os.path.join(폴더, "멈춤기록.json"))
    if isinstance(기록, dict):
        멈 = [x for x in (기록.get("멈춤") or []) if isinstance(x, dict)]
        답들 = [x for x in (기록.get("답") or []) if isinstance(x, dict)]
        if 멈:
            끝 = 멈[-1]
            시각 = "%s" % 끝.get("시각", "")

            def 답있나(문):
                대 = {("%s" % y).replace("A-", "").strip() for y in (문.get("대상") or [])} if isinstance(문.get("대상"), list) else set()
                이름 = ("%s" % (문.get("이름") or "")).strip()
                for a in 답들:
                    if ("%s" % a.get("시각", "")) < 시각:
                        continue
                    a대 = a.get("대상")
                    a대 = {("%s" % y).replace("A-", "").strip() for y in (a대 if isinstance(a대, list) else ("%s" % a대).split("+"))} if a대 else set()
                    if (대 and a대 and 대 & a대) or (이름 and ("%s" % a.get("노드", "")).strip() == 이름) or (이름 and 이름 in ("%s" % a.get("물음", ""))):
                        return a
                return None
            for 문 in 끝.get("문항") or []:
                if not isinstance(문, dict):
                    continue
                a = 답있나(문)
                종류 = "범위 문항" if (문.get("종류") == "범위" or 문.get("범위") is None and 문.get("참고범위")) else "멈춤 문항"
                넣기("멈춤기록", 종류, "%s — %s" % (문.get("이름") or 문.get("대상"), (문.get("뼈대") or {}).get("원인") or ""),
                    "+".join("%s" % y for y in (문.get("대상") or [])) if isinstance(문.get("대상"), list) else None,
                    ("답(%s) — %s" % (a.get("시각"), ("%s" % a.get("답"))[:60])) if a else None)

    # ── 동인 지도
    지도 = _읽기(os.path.join(폴더, "동인지도.json"))
    진단 = _읽기(os.path.join(폴더, "동인진단.json"))
    if 지도 is None and isinstance(진단, dict):
        넣기("동인 지도", "지도 없음", "동인진단이 돈 회차인데 동인 지도(_raw/동인지도.json)가 없다 — `동인지도짓기.py` 로 v0 를 짓는다")
    elif isinstance(지도, dict):
        for x in 지도.get("노드") or []:
            if isinstance(x, dict) and ("%s" % x.get("노드", "")).startswith("원가줄") and x.get("선택") != "해당 없음":
                확 = x.get("성격확정") if isinstance(x.get("성격확정"), dict) else {}
                넣기("동인 지도", "성격 확정 대기", "%s — 성격(변동 · 고정 · 준변동) 판정을 사람이 확정하지 않았다" % x.get("노드"),
                    x.get("노드"), ("%s(%s)" % (확.get("방식"), 확.get("시각"))) if 확.get("누가") == "사람" else None)

    # ── 다른 갈래가 남긴 「모름」 표지(12차 gate-20). 키가 없는 회차는 건너뛴다.
    #    ① 동인진단 판단 칸의 기저 「다른자」(판정7: 「다른정의」 도. 엔진이 그 칸을 읽고 범위가 있을 때만): 그 범위는 엔진이 읽는 자와
    #       다른 자로 잰 것이다. 엔진 자 범위(결합 `다시쓴범위`, 없으면 동인진단 `대조` 의 가정 원천으로 다시 잰 값)를 함께 싣는다.
    #       판정7 S7-2. 근거 칸에 「다른 자」 라고만 적어서는 닫지 않는다. 지금 값이 엔진 자 범위 안이거나 `--사유` 가 있어야 닫힌다
    결합 = _읽기(os.path.join(폴더, "결합민감도.json"))
    for x in ((진단 or {}).get("항목") or []) if isinstance(진단, dict) else []:
        판 = (x.get("판정") if isinstance(x, dict) and isinstance(x.get("판정"), dict) else {}) or {}
        for 칸 in 판.get("판단칸") or []:
            if not (isinstance(칸, dict) and 칸.get("번호") is not None):
                continue
            번 = "%s" % 칸["번호"]
            if 칸.get("근거모름") is True:            # drv-21 표지. 모르는 값으로 잰 기저근거
                넣기("동인 진단", "근거 모름", "%s %s: 동인진단이 범위 근거의 한 값을 모른 채 쟀습니다(%s). 그 값을 원문에서 확인한 뒤 범위를 씁니다. "
                    "확인했거나 이 범위를 쓰지 않으면 `--사유` 로 적습니다" % (번, 칸.get("이름") or "", ("%s" % (칸.get("기저근거") or "기저근거 없음"))[:200]),
                    번, None, 길=400)
            기 = 칸.get("기저")
            범 = 칸.get("범위")
            범있음 = isinstance(범, list) and bool(범) and all(isinstance(v, (int, float)) for v in 범)
            if 기 not in 다른자기저 or (기 != "다른자" and (_칸값(가정, "근거", 번) is None or not 범있음)):
                continue
            엔 = 엔진자범위(칸, 결합, 번)
            값들 = _수들(_칸값(가정, "근거", 번))
            닫, 엔글 = None, "엔진 자 범위는 아직 없습니다"
            if 엔:
                엔글 = "엔진 자 범위 %s(%s)" % (엔["글"], 엔["출처"])
                if 엔["안"](값들):
                    닫 = "지금 값이 엔진 자 범위 %s 안" % 엔["글"]
            범글 = ("범위 [%s]" % ", ".join("%.4g" % v for v in 범)) if 범있음 else "범위"
            넣기("동인 진단", "다른 자 범위", "%s %s: 동인진단이 낸 %s 는 엔진이 읽는 자와 다른 자(기저 %s)로 잰 것입니다(%s). %s. 지금 값 %s. "
                "이 범위로 값을 고르지 않습니다. 엔진 자 범위 안 값을 고르거나 그 값을 둔 까닭을 `--사유` 로 적습니다(근거 칸에 「다른 자」 만 적어서는 닫히지 않습니다)"
                % (번, 칸.get("이름") or "", 범글, 기, ("%s" % (칸.get("기저근거") or "기저근거 없음"))[:160], 엔글, _값글(값들)),
                번, 닫, 칸=("근거", 번), 길=700)
    #    ③ 회차실행이 `--다시` 로 보호 단계를 덮기 전에 남긴 보존본(run-21 `_회차실행/보존.json`). 사람이 고친 판이었으면 고친 몫을 새 판에 옮겨야 한다
    보존 = _읽기(os.path.join(회차, "_회차실행", "보존.json"))
    for x in (보존 if isinstance(보존, list) else ((보존 or {}).get("보존") or []) if isinstance(보존, dict) else []):
        if isinstance(x, dict) and x.get("보존"):
            넣기("회차실행", "보존본", "%s 단계: `--다시` 로 덮기 전 산출 %s 를 %s 에 남겼습니다. 사람이나 갈래가 고친 판이었으면 두 판을 견주어 고친 몫을 새 판에 다시 "
                "옮깁니다. 옮겼거나 옮길 것이 없으면 `--사유` 로 적습니다%s" % (x.get("단계") or "?", x.get("원래") or "?", x.get("보존"),
                                                          (" (까닭: %s)" % x.get("까닭")) if x.get("까닭") else ""), None, None, 길=400)
    #    ② 거친 바퀴 편입크기 행의 「크기모름」: 편입 의심 해의 크기를 셈하지 못했다. 사람이 `관측.구조블록시작연도` 를 적으면 닫힌다
    바퀴 = _읽기(os.path.join(폴더, "거친바퀴.json"))
    본해 = set()
    for x in (바퀴.get("편입크기") or []) if isinstance(바퀴, dict) and isinstance(바퀴.get("편입크기"), list) else []:
        if not (isinstance(x, dict) and x.get("크기모름") is True) or x.get("해") in 본해:
            continue
        본해.add(x.get("해"))
        블 = (가정.get("관측") or {}).get("구조블록시작연도") if isinstance(가정.get("관측"), dict) else None
        닫 = ("관측.구조블록시작연도 %s" % 블) if (isinstance(블, (int, float)) and not isinstance(블, bool)) else None
        넣기("거친 바퀴", "편입 크기 모름", "%s 편입 크기 모름: %s" % (x.get("해"), _크기말(x) or "글 없음"), None, 닫, 길=600)

    # ── 원천 물음(넥센 6차 결함 2). 조립 도구(dart_원천)가 소비처 칸 대신 올린 판단 행 · 사람이 가를 물음. 분류(가정 `소비처`)를 정하면 닫힌다.
    #    기본 분류가 있는 줄(30 · 35 따위)은 기본과 다른 분류를 적거나 `--사유` 로 기본을 확인한다. 98 같은 원천 칸은 가정 원천에 값과 근거가 서면 닫힌다
    조립 = None
    for 곳 in (os.path.join(폴더, "원천_조립.json"), os.path.join(폴더, "도구원본", "원천_조립.json")):
        조립 = _읽기(곳)
        if isinstance(조립, dict) and isinstance(조립.get("물음"), list):
            break
    분류어 = ("현금성", "운전자본", "비영업자산", "영업자산", "이자부부채", "부채성차감", "명시적 제외")
    for q in ((조립 or {}).get("물음") or []) if isinstance(조립, dict) else []:
        if not isinstance(q, dict):
            continue
        if q.get("번호") is None:
            # 11차 제일기획 13번. 번호 없는 물음(구조 단절 따위)도 싣는다. 칸이 없어 글에 묶고 `--사유` 로 닫는다.
            # 구조 단절 물음은 사람이 `관측.구조블록시작연도` 를 적으면 닫힌다
            블 = (가정.get("관측") or {}).get("구조블록시작연도") if isinstance(가정.get("관측"), dict) else None
            닫 = ("관측.구조블록시작연도 %s" % 블) if (q.get("종류") == "구조단절" and isinstance(블, (int, float)) and not isinstance(블, bool)) else None
            넣기("원천 조립", "원천 물음", "%s: %s%s" % (q.get("이름") or q.get("종류") or "번호 없는 물음", q.get("물음") or "",
                                                  _편입크기글(q, 폴더) if q.get("종류") == "구조단절" else ""), None, 닫,
                길=600 if q.get("종류") == "구조단절" else 240)   # 판정 5회차 J5-2. 편입 크기 글이 잘리지 않게(키는 글 앞 80자)
            continue
        번 = "%s" % q["번호"]
        닫 = None
        if q.get("종류") == "소비처":
            v = ((가정.get("소비처") or {}).get(번) or "")
            v = v.strip() if isinstance(v, str) else ""
            if v.startswith(분류어) and v != (q.get("기본") or ""):
                닫 = "소비처 「%s」" % v[:30]
            칸 = ("소비처", 번)
        else:
            원 = (가정.get("원천") or {}).get(번)
            if isinstance(원, dict) and any(x is not None for x in 원.values()) and (가정.get("원천근거") or {}).get(번):
                닫 = "원천 %s 에 값과 근거가 섰다" % 번
            칸 = ("원천근거", 번)
        # 판정 3회차 C4(에스원). 공급자금융 분류는 모순 장부 M-06 · 투자능력 물음과 같은 판단이다. 이 줄 하나에서 정하게 글에 적는다
        같 = "(모순 장부 M-06 · 투자능력 물음과 같은 판단. 이 줄에서 정하면 자체검사 ㉟ 의 그 경보도 닫힌다) " if "공급자금융" in ("%s" % q.get("물음")) else ""
        넣기("원천 조립", "원천 물음", "13번 %s %s: %s%s" % (번, q.get("이름") or "", 같, q.get("물음") or ""), 번, 닫, 칸=칸)

    # ── 투자능력 공급자금융 물음(판정7 H7-2). 원천 조립이 약정 표를 못 찾아 물음을 내지 않은 회차에서 투자능력만 약정을 읽고 물었다.
    #    같은 물음이 원천 조립에 있으면 그 줄이 정본이라 싣지 않는다. `--사유` 로 닫는다(분류는 사람이 정한다)
    공원천 = any(isinstance(q, dict) and "공급자금융" in ("%s" % q.get("물음")) for q in ((조립 or {}).get("물음") or [])) if isinstance(조립, dict) else False
    능 = _읽기(os.path.join(폴더, "투자능력.json"))
    공 = 능.get("공급자금융") if isinstance(능, dict) and isinstance(능.get("공급자금융"), dict) else None    # drv-21 최상위 키. 약정이 없으면 null
    능물음 = ([dict(공, 재료=["%s %s %s(%s)" % (y.get("이름") or "", y.get("금액") if y.get("금액") is not None else "", y.get("통화") or "", y.get("기준일") or "")
                              for y in (공.get("약정") or []) if isinstance(y, dict)])] if 공 and 공.get("분류") is None
            else ([] if 공 else ((능 or {}).get("물음") or []) if isinstance(능, dict) else []))
    for q in (능물음 if not 공원천 else []):
        if not (isinstance(q, dict) and "공급자금융" in ("%s" % q.get("항목")) + ("%s" % q.get("물음"))):
            continue
        재 = q.get("재료") if isinstance(q.get("재료"), list) else ([q["재료"]] if q.get("재료") else [])
        넣기("투자능력", "원천 물음", "%s: %s. 후보 %s. 재료 %s. 원천 조립은 약정 표를 못 찾아 이 물음을 내지 않았다(모순 장부 M-06 과 같은 판단). "
            "분류를 정하면 가정 `소비처`(35 · 37 따위)에 적고 이 줄은 `--사유` 로 닫는다"
            % (q.get("항목") or "공급자금융약정", q.get("물음") or "", " / ".join("%s" % y for y in (q.get("후보") or [])) or "-",
               " / ".join(("%s" % y).strip()[:80] for y in 재[:3]) or "-"), None, None, 길=600)

    # ── 동인원천 확인 불가(판정 3회차 C3). 동인원천이 읽지 못한 칸(퇴직급여 538 · 사업지표 따위)은 로그에만 남았다. 원천 칸 번호면
    #    가정 원천에 값과 근거가 서면 닫히고, 번호가 아닌 항목은 `--사유` 로 닫는다
    동원 = _읽기(os.path.join(폴더, "동인원천.json"))
    for x in ((동원 or {}).get("확인불가") or []) if isinstance(동원, dict) else []:
        if not isinstance(x, dict):
            continue
        항 = ("%s" % (x.get("항목") or "")).strip()
        닫, 칸 = None, None
        if 항.isdigit():
            # 판정7 한섬 Q8. 옛 열에 값이 있다고 닫으면 「뒤 열을 찾지 못했다」 는 확인 불가가 스스로 닫힌다. 글이 짚은 빈 열(「뒤 열 X · Y」)에
            # 모두 값이 서야 닫는다. 빈 열을 글에서 못 읽으면 닫지 않는다(`--사유` 로 닫는다)
            원 = (가정.get("원천") or {}).get(항)
            빈열 = _빈열(x.get("원인") or x.get("까닭") or "")
            if (빈열 and isinstance(원, dict) and all(원.get(c) is not None for c in 빈열) and (가정.get("원천근거") or {}).get(항)):
                닫 = "원천 %s 의 빈 열(%s)에 값과 근거가 섰다" % (항, " · ".join(빈열))
            칸 = ("원천근거", 항)
        넣기("동인원천", "확인 불가", "%s: %s" % (항 or "항목 없음", x.get("원인") or x.get("까닭") or ""), 항 or None, 닫, 칸=칸)

    # ── 기본값 딱지 — 사람 답 대신 둔 기본값
    for 블록 in ("근거", "원천근거", "WACC근거"):
        for 번, v in ((가정.get(블록) or {}).items() if isinstance(가정.get(블록), dict) else ()):
            글 = json.dumps(v, ensure_ascii=False)
            if 기본값딱지.search(글):
                넣기("가정 %s" % 블록, "기본값 확인 대기", "%s.%s — 사람 답 대신 기본값을 두었다: %s" % (블록, 번, 글[:120]), "%s" % 번,
                    칸=(블록, "%s" % 번))

    # ── 기본값 의심 — 판단 칸 · 문항 대상인데 근거가 [판단] 이고 답이 없다(S10R1-N3 — 자체검사 몫이 아니다: 납품관문도 센다)
    for 번, 첫, 출 in 기본값의심(가정, 가정경로, 원천폴더):
        넣기("가정 근거", "기본값 의심", "근거.%s — %s인데 근거가 [판단] 이고 멈춤 답이 없다(사람 답 없이 둔 값이면 근거 첫 칸을 [기본값] 으로): %s"
            % (번, 출, 첫[:80]), 번, 칸=("근거", "%s" % 번))

    # ── 검증 갈래 V1~V4 — 「사람이 볼 것」
    for n in (1, 2, 3, 4):
        p = os.path.join(폴더, "검증_V%d.md" % n)
        if not os.path.exists(p):
            continue
        글 = io.open(p, encoding="utf-8", errors="replace").read()
        m = re.search(r"#+\s*사람이 볼 것[^\n]*\n(.*?)(?=\n#+\s|\Z)", 글, re.S)
        if not m:
            continue
        for l in m.group(1).split("\n"):
            l = l.strip()
            if re.match(r"^([-*]|\d+[.)])\s+", l):
                넣기("검증 V%d" % n, "사람이 볼 것", re.sub(r"^([-*]|\d+[.)])\s+", "", l))

    # ── 조사 축. 가정 줄에 잇지 않은 축(거친 바퀴 한 표의 하단에만 나오던 것을 장부에 올린다)
    웹 = _읽기(os.path.join(폴더, "매출스트림_웹조사.json"))
    if isinstance(웹, dict) and (웹.get("scenario_axes") or 웹.get("축추가")):
        try:
            import 거친바퀴 as _바퀴                              # noqa: PLC0415
            미 = _바퀴.미배선축(웹, 가정, _바퀴.축배선읽기(os.path.join(폴더, "축배선.json")))
        except Exception as e:                              # noqa: BLE001
            미 = []
            넣기("조사 축", "축 못 읽음", "조사 축의 배선을 읽지 못했다(%s: %s). 웹조사 파일과 축배선 파일의 꼴을 확인한다" % (type(e).__name__, ("%s" % e)[:120]))
        for x in 미:
            사 = x.get("안담은사유") or ""
            넣기("조사 축 %s" % (x.get("국면") or "B1"), "미배선 축",
                "%s: 가정 줄에 잇지 않았다(조사가 적은 자리: %s%s). `거친바퀴.py --배선 \"축 이름=가정번호\"` 로 잇거나, 담지 않을 축이면 "
                "축배선 줄이나 축 항목의 `안담은사유` 에 까닭을 20자 넘게 적는다"
                % (x.get("이름"), ("%s" % (x.get("maps_to") or "미기재"))[:60], (" · 배선 오류: %s" % ("%s" % x["까닭"])[:60]) if x.get("까닭") else ""),
                None, ("안담은사유: %s" % 사[:80]) if 사 else None)

    # ── 매출 정의 물음(11차 제일기획 3절). 손익계산서에 총액 매출과 다른 수익 지표가 있으면 어느 분모 위에 세울지 사람이 정한다. `--사유` 로 닫는다
    try:
        import 거친바퀴 as _바퀴2                                   # noqa: PLC0415
        매물 = _바퀴2.매출정의물음(가정경로)
    except Exception as e:                                  # noqa: BLE001
        매물 = []
        넣기("매출 정의", "물음 못 셈", "매출 정의 물음을 세지 못했다(%s: %s)" % (type(e).__name__, ("%s" % e)[:120]))
    for x in 매물:
        넣기("매출 정의", "원천 물음", "%s: %s%s" % (x.get("이름"), x.get("물음"), _연결근거(폴더, x)), None)

    # ── 결합 범위 물음(판정 5회차 S5-1 · J5-1). 지금 값이 근거 범위 밖인 손잡이 가운데 범위 근거가 약하다는 표지(`범위약`)가 있거나
    #    뒤의 시나리오 손잡이가 덮어 결합에서 뺀 것은 결합 경보가 「기준 주당가치는 이 범위 안 값이 아니다」 로 단정하지 않는다. 그 자리에 범위를 묻는다
    for x in 결합범위물음(_읽기(os.path.join(폴더, "결합민감도.json"))):
        넣기("결합민감도", "범위 물음", x, None, 길=400)

    # ── 모순 장부 critical. 장부의 칸 이름은 「중요도」 다(에스원 10차 5번: 「등급」 만 읽어 critical 이 한 줄도 안 실렸다)
    장 = _읽기(os.path.join(폴더, "모순장부.json"))
    if isinstance(장, dict):
        for x in 장.get("항목") or []:
            if isinstance(x, dict) and ("%s" % (x.get("중요도") or x.get("등급") or "")).lower() == "critical" and x.get("상태") != "해소" and not x.get("승격"):
                닿 = [("%s" % y) for y in (x.get("닿는_행") or [])]
                넣기("모순 장부", "critical", "%s: %s%s" % (x.get("ID") or x.get("id") or "?", x.get("내용") or x.get("요약") or x.get("충돌") or "",
                                                       (". 닿는 행 %s" % " · ".join(닿)) if 닿 else ""), x.get("ID") or x.get("id"))
    return 줄


def 장부쓰기(줄, 낼, 가정경로):
    옛 = _읽기(낼) if os.path.exists(낼) else None
    사유 = {x["키"]: x.get("사유") for x in ((옛 or {}).get("줄") or []) if isinstance(x, dict) and x.get("사유")}
    for x in 줄:
        if 사유찾기(사유, x):
            x["사유"] = 사유찾기(사유, x)
    미결 = [x for x in 줄 if x["상태"] == "미결" and not x.get("사유")]
    장부 = {"판": "넘긴몫-1", "작성": datetime.datetime.now().isoformat(timespec="seconds"), "가정": os.path.basename(가정경로),
          "요약": {"전체": len(줄), "미결": len(미결), "사유로닫힘": sum(1 for x in 줄 if x["상태"] == "미결" and x.get("사유")),
                 "닫힘": sum(1 for x in 줄 if x["상태"] == "닫힘"),
                 "종류별미결": {k: sum(1 for x in 미결 if x["종류"] == k) for k in sorted({x["종류"] for x in 미결})}},
          "줄": 줄}
    os.makedirs(os.path.dirname(os.path.abspath(낼)), exist_ok=True)
    io.open(낼, "w", encoding="utf-8").write(json.dumps(장부, ensure_ascii=False, indent=1))
    return 장부


def 미결수(가정, 가정경로, 원천폴더=None, 자체검사포함=True):
    """납품관문 · 8단계가 부른다 — (미결 수, 미결 줄 목록). 장부 파일의 사유를 읽어 닫는다(쓰지 않는다)."""
    줄 = 모으기(가정, 가정경로, 원천폴더, 자체검사포함)
    낼 = os.path.join(원천폴더 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw"), 파일이름)
    사유 = {x["키"]: x.get("사유") for x in (((_읽기(낼) or {}).get("줄")) or []) if isinstance(x, dict) and x.get("사유")}
    미결 = [x for x in 줄 if x["상태"] == "미결" and not 사유찾기(사유, x)]
    return len(미결), 미결


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="넘긴 몫 장부(S10-02)")
    ap.add_argument("가정")
    ap.add_argument("--원천폴더", default=None)
    ap.add_argument("--보기", action="store_true", help="쓰지 않고 보기만")
    ap.add_argument("--사유", nargs=2, metavar=("키", "사유"), help="그 줄을 사유와 함께 닫는다")
    a = ap.parse_args()
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.stderr.write("가정을 못 읽었습니다: %s\n" % e)
        sys.exit(입력오류)
    낼 = os.path.join(a.원천폴더 or os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw"), 파일이름)
    줄 = 모으기(가정, a.가정, a.원천폴더)
    if a.사유:
        k, 글 = a.사유
        if not any(k in (x["키"], x.get("옛키")) for x in 줄):
            sys.stderr.write("키 %s 인 줄이 지금 장부에 없습니다\n" % k)
            sys.exit(입력오류)
        옛 = _읽기(낼) or {"줄": []}
        for x in 줄:
            if k in (x["키"], x.get("옛키")):
                x["사유"] = "%s (%s)" % (글, datetime.date.today().isoformat())
        사유 = {x["키"]: x.get("사유") for x in (옛.get("줄") or []) if isinstance(x, dict) and x.get("사유")}
        for x in 줄:
            if k not in (x["키"], x.get("옛키")) and 사유찾기(사유, x):
                x["사유"] = 사유찾기(사유, x)
        io.open(낼, "w", encoding="utf-8").write(json.dumps({"줄": 줄}, ensure_ascii=False))
    if a.보기:                                       # S10R1-N3 — 보기도 장부의 사유를 읽어 닫힌 줄을 미결로 세지 않는다
        옛사유 = {x["키"]: x.get("사유") for x in (((_읽기(낼) or {}).get("줄")) or []) if isinstance(x, dict) and x.get("사유")}
        for x in 줄:
            if 사유찾기(옛사유, x):
                x["사유"] = 사유찾기(옛사유, x)
        미 = [x for x in 줄 if x["상태"] == "미결" and not x.get("사유")]
        장부 = {"요약": {"전체": len(줄), "미결": len(미), "사유로닫힘": sum(1 for x in 줄 if x["상태"] == "미결" and x.get("사유")),
                       "종류별미결": {k: sum(1 for x in 미 if x["종류"] == k) for k in sorted({x["종류"] for x in 미})}}, "줄": 줄}
    else:
        장부 = 장부쓰기(줄, 낼, a.가정)
    요 = 장부["요약"]
    print("넘긴 몫 — 전체 %d · 미결 %d%s%s" % (요["전체"], 요["미결"], (" · 사유로 닫힘 %d" % 요["사유로닫힘"]) if 요.get("사유로닫힘") else "",
                                        ("  → %s" % 낼) if not a.보기 else ""))
    for 종류, n in (요.get("종류별미결") or {}).items():
        print("  %s %d" % (종류, n))
    for x in [x for x in 장부["줄"] if x["상태"] == "미결" and not x.get("사유")][:40]:
        print("  [%s] %s · %s — %s" % (x["키"], x["출처"], x["종류"], x["글"][:150]))
    sys.exit(통과 if 요["미결"] == 0 else 발견)


if __name__ == "__main__":
    main()
