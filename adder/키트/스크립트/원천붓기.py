# -*- coding: utf-8 -*-
"""원천붓기: A2 갈래가 원문으로 보정한 `_raw/원천_조립.json` 을 가정 JSON 의 13번(원천 · 원천근거 · 소비처)으로 옮긴다.

본선이 손으로 옮기던 일(원 단위를 백만원으로, A2 열 이름을 가정 기간 ID 로)을 규칙으로 한다. 값을 짓지 않는다.

    python 스크립트/원천붓기.py --가정 가정.json                        # 옮기고 소계 대조를 다시 돈다
    python 스크립트/원천붓기.py --가정 가정.json --확인                 # 쓰지 않고 차이만 보인다
    python 스크립트/원천붓기.py --가정 가정.json --원천 <A2 파일> --덮기 # 사람이 적은 값과 달라도 A2 로 덮는다

열 맞춤
  A2 열은 가정의 기간 축(`기간축.py` · 재무기준일 `기준일.py`)에 맞춘다. 국내는 열이름(FY2024 · 당기), 미국은 잔액일 끝날로 맞춘다
  (`공시채움.A2열대응` 과 같은 규칙). A2 의 재무기준일이 가정의 재무기준일과 다르면 멈춘다.
단위
  A2 단위는 파일의 `단위`, 없으면 `통화`(sec_원천: 금액은 그 통화 단위), 없으면 `원본` 파일(DART API 응답) 항목의 `currency` 로 안다.
  어느 것도 없거나 읽을 수 없는 단위면 멈춘다(추정하지 않는다). 가정 쪽은 메타.금액단위 · 주당단위 · 환산배율이다.
  통화가 다르면 멈춘다(환율로 옮기지 않는다). 환산배율이 금액단위와 주당단위의 비와 다르면 멈춘다.
  줄의 단위는 좌표 지도(`DCF_워크북_좌표지도.json` 「단위」 S13)가 정한다. 금액 줄은 금액단위로, 주식수 줄(주)은 그대로,
  종가 99 는 주당단위로 옮긴다. 지도에 없는 줄은 멈춘다.
옮기는 줄
  A2 `원천` 의 번호 줄. 스캐폴드 수식 줄(dart_원천.수식칸 · 33 자산총계 · 55 부채총계)은 옮기지 않는다(소계 대조에만 쓴다).
  A2 값이 null 인 칸은 옮기지 않는다(없는 값을 0 으로 짓지 않는다). `원천근거` · `소비처` 는 A2 에 있는 번호만 옮긴다.
덮지 않는다
  가정에 이미 값이 있고 A2 와 다르면 그 칸은 그대로 두고 차이 목록에 적는다(종료 코드 1). `--덮기` 를 줄 때만 덮는다.
  빈칸은 null, 빈 글, 키트 가정 템플릿에 적힌 자리표시 글(원천근거 「(출처) …」, 소비처 기본값)이다.
소비처(계정 분류) 표준화
  A2 의 `소비처` 와 `원천근거` 넷째 칸(소비처 자리)은 붓기 전에 표준 분류와 맞댄다. 표준 분류는 워크북이 읽는 말뿐이다:
  현금성 · 운전자본 · 비영업자산 · 영업자산 · 영업자산(사용권) · 이자부부채 · 부채성차감 · 명시적 제외 · 손익 줄의 시트 이름(「4. Sales」 꼴).
  - 표준 분류 뒤에 괄호 글이 붙은 것(「이자부부채(리스 스위치)」)은 표준 분류만 남기고 괄호 글은 알린다
  - 표준 분류로 시작하지 않는 글(「본선 판단(…)」)은 붓지 않고 멈춘다(종료 코드 2). 판단이 남았으면 본선넘김으로 넘기고 소비처에는 표준 분류 하나를 적는다
  - 키트 규칙이 분류를 정하는 줄(당기법인세 12 · 41, 영업권 24, 비이자 장기 채무 42 · 50~53, 25 · 29, 리스 스위치에 따른 19 · 39 · 47 —
    사전컴파일이 가정을 지을 때 쓰는 규칙 하나)은 그 분류로 고치고 알린다
  - 그 밖에 스캐폴드 13번 계정 분류 칸(또는 15번 I-28 식)에 기본 분류가 있는 줄은 그 분류여야 한다(워크북 계산 시트가 그 줄을 그 분류로
    읽는다 · 정합성 I-02 · I-03 · I-28). 다르면 멈춘다. A2 산출은 A2 갈래가 고친다(본선은 갈래 산출을 쓰지 않는다)
  - `원천근거` 넷째 칸이 분류가 아닌 메모면 출처 칸 끝으로 옮기고 넷째 칸은 비운다(그 줄의 분류는 `소비처` · 스캐폴드 기본이 정한다)
소계 대조
  옮긴 뒤 가정 13번 줄로 소계(16 · 32 · 44 · 54 · 33 · 55 · 58 · 59)를 다시 더해 A2 공시 소계(`검산행`, 원천 33 · 55, `소계대조` 공시 값)와 맞댄다.
  66 = 62 − 63 − 65 도 본다. 어긋나면 알린다(종료 코드 1).
종료 코드: 0 옮김(또는 옮길 것 없음) · 1 차이 남음, 소계 어긋남, --확인에서 바뀔 것 있음 · 2 입력 오류(파일, 날짜, 단위)
"""
import argparse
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
import 공시채움 as 채                                   # noqa: E402
import 도착점가드 as 가드                               # noqa: E402
import dart_원천 as 국내원천                            # noqa: E402

키트 = os.path.dirname(여기)
대조용줄 = {33, 55}                                     # A2 가 원천에 남기는 수식 줄(자산총계 · 부채총계). 13번에서는 수식이다


class 멈춤(Exception):
    pass


def _읽기(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _수(x):
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _같은수(a, b):
    return abs(a - b) <= max(1e-9 * max(abs(a), abs(b)), 1e-12)


def _쉼(v):
    return "null" if v is None else "{:,.6g}".format(v) if abs(v) < 1e6 else "{:,.1f}".format(v)


# ── 단위 ─────────────────────────────────────────────────────────────

def A2단위(a2, a2경로):
    """(단위 글, 어디서 알았나) 를 낸다. 모르면 멈춤."""
    for 키 in ("단위", "금액단위"):
        if isinstance(a2.get(키), str) and a2[키].strip():
            return a2[키].strip(), "A2 `%s`" % 키
    if isinstance(a2.get("통화"), str) and a2["통화"].strip():
        return a2["통화"].strip(), "A2 `통화`(sec_원천 금액은 그 통화 단위)"
    원본 = a2.get("원본")
    if isinstance(원본, str) and 원본:
        p = os.path.join(os.path.dirname(os.path.abspath(a2경로)), os.path.basename(원본))
        d = _읽기(p)
        목록 = d.get("list") if isinstance(d, dict) else None
        if isinstance(목록, list):
            통화들 = {("%s" % x.get("currency") or "").strip() for x in 목록 if isinstance(x, dict) and x.get("currency")}
            if len(통화들) == 1:
                return 통화들.pop(), "원본 %s 의 currency" % os.path.basename(원본)
            if len(통화들) > 1:
                raise 멈춤("원본 %s 에 통화가 둘 이상이다(%s)" % (os.path.basename(원본), " · ".join(sorted(통화들))))
    raise 멈춤("A2 단위를 모른다. `단위` · `통화` 가 없고 `원본` 파일의 currency 도 읽지 못했다. A2 파일에 \"단위\" 를 적고 다시 돌리십시오")


def 배율들(가정, 단위글):
    """({"금액": 배, "주당": 배, "주": 1.0}, 설명) 을 낸다. A2 값 × 배 = 가정 값."""
    메 = 가정.get("메타") or {}
    원 = 가드.단위풀기(단위글)
    if not 원:
        raise 멈춤("A2 단위 「%s」 를 읽지 못했다(원 · 달러 계열과 자릿수만 안다)" % 단위글)
    금 = 가드.단위풀기(메.get("금액단위"))
    if not 금:
        raise 멈춤("가정 메타.금액단위 「%s」 를 읽지 못했다" % 메.get("금액단위"))
    주 = 가드.단위풀기(메.get("주당단위")) or (금[0], 1.0)
    if 원[0] != 금[0]:
        raise 멈춤("통화가 다르다(A2 %s · 가정 금액단위 %s %s). 환율로 옮기지 않는다" % (원[0], 메.get("금액단위"), 금[0]))
    if 주[0] != 금[0]:
        raise 멈춤("가정 주당단위 %s 와 금액단위 %s 의 통화가 다르다" % (메.get("주당단위"), 메.get("금액단위")))
    표 = ("%s" % (메.get("표시통화") or "")).strip().upper()
    if 표 and 표 != 금[0]:
        raise 멈춤("가정 표시통화 %s 와 금액단위 %s 의 통화가 다르다" % (표, 메.get("금액단위")))
    환 = _수(메.get("환산배율"))
    if 환 is None or not _같은수(환, 금[1] / 주[1]):
        raise 멈춤("가정 메타.환산배율 %s 가 금액단위 %s ÷ 주당단위 %s 의 배(%s)와 다르다" % (메.get("환산배율"), 메.get("금액단위"), 메.get("주당단위"), "%g" % (금[1] / 주[1])))
    return ({"금액": 원[1] / 금[1], "주당": 원[1] / 주[1], "주": 1.0},
            "A2 %s(%s × %g) 를 금액단위 %s(× %g)로" % (단위글, 원[0], 원[1], 메.get("금액단위"), 금[1]))


def 줄단위표():
    지도 = _읽기(os.path.join(키트, "DCF_워크북_좌표지도.json")) or {}
    표 = ((지도.get("단위") or {}).get("S13")) or {}
    if not 표:
        raise 멈춤("좌표 지도(%s)의 「단위」 S13 을 읽지 못했다. 줄 단위를 모른다" % os.path.join(키트, "DCF_워크북_좌표지도.json"))
    return 표


def 줄종류(번호, 표):
    if 번호 == "99":
        return "주당"                                 # 종가. 지도 낱말은 금액이지만 값은 주당단위다
    u = 표.get(번호)
    if u == "금액":
        return "금액"
    if u == "주":
        return "주"
    return None


# ── 빈칸(템플릿 자리표시) ──────────────────────────────────────────────

def 틀값():
    """키트 가정 템플릿의 원천근거 · 소비처를 {구획: {번호: [값들]}} 로 낸다. 이 값과 같으면 사람이 적은 것이 아니다."""
    import glob                                       # noqa: PLC0415
    낸 = {"원천근거": {}, "소비처": {}}
    for p in glob.glob(os.path.join(키트, "가정_템플릿_*.json")):
        d = _읽기(p) or {}
        for 구 in 낸:
            for k, v in (d.get(구) or {}).items():
                낸[구].setdefault(k, []).append(v)
    return 낸


def _빈글(구, 번호, v, 틀):
    if v is None or (isinstance(v, str) and not v.strip()):
        return True
    if isinstance(v, list) and all(x is None or (isinstance(x, str) and not x.strip()) for x in v):
        return True
    return v in 틀[구].get(번호, [])


# ── 소비처 표준화 ─────────────────────────────────────────────────────
# 워크북 13번 계정 분류 칸이 받는 말. 15번 정합성 I-02 · I-03 · I-28 과 8 · 9 · 11번 계산 시트가 이 말의 앞머리로 줄을 가른다
표준분류 = ("영업자산(사용권)", "현금성", "운전자본", "비영업자산", "영업자산", "이자부부채", "부채성차감", "명시적 제외")
시트이름꼴 = re.compile(r"^\d{1,2}\.\s?\S")
리스줄 = ("19", "39", "47")


def 기본분류():
    """스캐폴드 13번 계정 분류 칸의 기본 분류 {번호: 분류}. 스캐폴드 · 지도를 못 읽으면 {}(그때는 말만 본다)."""
    try:
        import openpyxl                                   # noqa: PLC0415
        import 좌표                                         # noqa: PLC0415
        지 = 좌표.지도찾기(좌표.스캐폴드경로())
        wb = openpyxl.load_workbook(좌표.스캐폴드경로(), read_only=True)
        ws = next(w for w in wb.worksheets if w.title.startswith("13"))
        낸 = {}
        for 번호 in range(1, 120):
            try:
                칸 = 지.칸("13", "J", 번호)
            except Exception:                              # noqa: BLE001
                continue
            if 칸:
                v = ws[칸].value
                if isinstance(v, str) and v.strip() in 표준분류:
                    낸["%d" % 번호] = v.strip()
        wb.close()
    except Exception:                                      # noqa: BLE001
        낸 = {}
    for 번호, 분류 in I28기대().items():                    # 스캐폴드 칸이 빈 줄(사용권 · 기타금융자산 비유동 따위)은 I-28 식이 정한다
        낸.setdefault(번호, 분류)
    return 낸


def I28기대():
    """15번 I-28(계정 분류 = 읽는 계산 시트) 식이 줄마다 기대하는 분류 {번호: 분류}. 식 정본은 `생성기/납품시트/S15.jsonl`.
    리스 줄(식이 스위치로 가르는 줄)은 넣지 않는다. 파일이 없으면 {}."""
    p = os.path.join(키트, "생성기", "납품시트", "S15.jsonl")
    try:
        글 = io.open(p, encoding="utf-8").read()
        i = 글.index('"id": "S15R1028"')
        j = 글.index('{"id": ', i + 1)
    except (OSError, ValueError):
        return {}
    식 = re.sub(r'",\s*"', "", 글[i:j])
    return {"%d" % int(m.group(1)): m.group(2)
            for m in re.finditer(r'\[S13R0*(\d+)\]@\$소비처,\s*\d+\)<>\\"([^\\"]+)\\"', 식)}


def 분류풀기(v):
    """소비처 글 하나 → (표준 분류 · None, 떼어 낸 괄호 글). 표준 분류와 같으면 그대로, 표준 분류 + 괄호 글이면 표준 분류만."""
    t = ("%s" % (v or "")).strip()
    if t in 표준분류 or 시트이름꼴.match(t):
        return t, ""
    for w in 표준분류:
        if t.startswith(w) and not re.match(r"[가-힣A-Za-z0-9]", t[len(w):len(w) + 1]):   # 분류 말 바로 뒤가 빈칸 · 괄호 · 문장부호
            return w, t[len(w):].strip()
    return None, ""


def 키트고정분류(가정):
    """키트 규칙이 정하는 줄의 분류 {번호: 분류}(사전컴파일이 가정을 지을 때 쓰는 규칙 하나 · 리스 스위치에 따라 19 · 39 · 47).
    당기법인세(12 · 41)는 시점가정 218 에서 순액으로, 비이자 장기 채무(42 · 50~53)와 영업권(24)은 브리지 밖으로 둔다."""
    try:
        import 사전컴파일 as _사                          # noqa: PLC0415
        g = {"스위치": {"리스부채포함": (가정.get("스위치") or {}).get("리스부채포함", "포함")}}
        _사._ensure_sobi_and_unused(g)
        return {k: v for k, v in (g.get("소비처") or {}).items() if ("%s" % k).isdigit() and not 시트이름꼴.match("%s" % v)}
    except Exception:                                      # noqa: BLE001
        return {}


def 소비처표준화(a2, 가정, 기본=None, 고정=None):
    """A2 의 소비처 · 원천근거 넷째 칸을 표준 분류로 맞춘다. 돌려줌: (고친 A2 사본, 고침 [글], 막음 [글]).
    차례: 표준 분류 말인가(아니면 막음) · 키트 규칙이 정하는 줄이면 그 분류로(고침) · 워크북이 읽는 기본 분류와 같은가(아니면 막음)."""
    d = json.loads(json.dumps(a2))
    기본 = 기본분류() if 기본 is None else 기본
    고정 = 키트고정분류(가정) if 고정 is None else 고정
    리스제외 = ((가정.get("스위치") or {}).get("리스부채포함") == "제외")
    고침, 막음 = [], []
    소 = d.get("소비처") if isinstance(d.get("소비처"), dict) else {}
    for 번호, v in sorted(소.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 99999):
        if not 번호.isdigit() or v is None or (isinstance(v, str) and not v.strip()):
            continue
        표, 덧 = 분류풀기(v)
        if 표 is None:
            막음.append("소비처 %s 「%s」: 표준 분류가 아니다. A2 보정본 소비처 %s 의 값을 %s 가운데 하나로 고친다"
                      "(판단이 남았으면 본선넘김으로 넘기고 여기에는 분류 하나만 적는다)" % (번호, v, 번호, " · ".join(표준분류)))
            continue
        덧글 = (" · 괄호 글 「%s」 는 붓지 않았다" % 덧) if 덧 else ""
        if 번호 in 고정 and 표 != 고정[번호]:                 # 키트 규칙이 정하는 줄(당기법인세 · 비이자 장기 채무 · 리스 스위치)
            고침.append("소비처 %s 「%s」 → 「%s」 · 키트 규칙이 정하는 줄이다%s%s" % (
                번호, v, 고정[번호], "(리스 스위치 「제외」)" if (리스제외 and 번호 in 리스줄) else "", 덧글))
            소[번호] = 고정[번호]
            continue
        기 = None if 번호 in 고정 else 기본.get(번호)
        if 기 and not 표.startswith(기):
            막음.append("소비처 %s 「%s」: 워크북이 이 줄에서 읽는 분류는 「%s」 다(스캐폴드 13번 계정 분류 · 정합성 I-02 · I-03 · I-28). "
                      "원문으로 보고 A2 보정본 소비처 %s 의 값을 그 분류로 고치거나 이 줄을 빼고 붓는다" % (번호, v, 기, 번호))
            continue
        if 표 != v:
            소[번호] = 표
            고침.append("소비처 %s 「%s」 → 「%s」%s" % (번호, v, 표, 덧글))
    근 = d.get("원천근거") if isinstance(d.get("원천근거"), dict) else {}
    옮긴 = []
    for 번호, 넷 in 근.items():
        if not 번호.isdigit() or not isinstance(넷, list) or len(넷) < 4:
            continue
        v = 넷[3]
        if v is None or (isinstance(v, str) and not v.strip()):
            continue
        표, _덧 = 분류풀기(v)
        기 = 고정.get(번호) or 기본.get(번호)
        if 표 is not None and (not 기 or 표.startswith(기)):
            if 표 != v:
                넷[3] = 표
            continue
        머 = "%s" % (넷[0] or "")
        넷[0] = ("%s · %s" % (머, v)) if 머.strip() else "%s" % v
        넷[3] = None
        옮긴.append(번호)
    if 옮긴:
        고침.append("원천근거 넷째 칸(소비처 자리)이 분류가 아닌 메모인 줄 %d개는 메모를 출처 칸 끝으로 옮겼다(%s)" % (
            len(옮긴), " · ".join(sorted(옮긴, key=int))))
    return d, 고침, 막음


# ── 옮기기 ────────────────────────────────────────────────────────────

def 수식줄(a2):
    줄 = {int(x) for x in (a2.get("수식칸") or []) if isinstance(x, int) or ("%s" % x).isdigit()}
    return 줄 | set(국내원천.수식칸) | 대조용줄


def 붓기계획(가정, a2, 대응, 배, 단위표, 틀, 덮기=False):
    """(바꿈 [(구, 번호, 열, 옛, 새)], 차이 [...], 같음 수, 알림 [글]) 을 낸다."""
    빼 = 수식줄(a2)
    바꿈, 차이, 알림 = [], [], []
    같음 = 0
    원 = 가정.get("원천") or {}
    모름 = []
    for 번호, 벌 in sorted((a2.get("원천") or {}).items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 99999):
        if not 번호.isdigit() or int(번호) in 빼 or not isinstance(벌, list):
            continue
        if all(_수(x) is None for x in 벌):
            continue
        종 = 줄종류(번호, 단위표)
        if 종 is None:
            모름.append(번호)
            continue
        있 = 원.get(번호) if isinstance(원.get(번호), dict) else {}
        for 열, i in 대응.items():
            if i >= len(벌) or _수(벌[i]) is None:
                continue
            새 = _수(벌[i]) * 배[종]
            옛 = _수(있.get(열))
            if 옛 is None:
                바꿈.append(("원천", 번호, 열, 있.get(열), 새))
            elif _같은수(옛, 새):
                같음 += 1
            else:
                차이.append(("원천", 번호, 열, 옛, 새))
                if 덮기:
                    바꿈.append(("원천", 번호, 열, 옛, 새))
    if 모름:
        raise 멈춤("줄 단위를 모른다(좌표 지도 S13 에 금액 · 주 아님): 원천 %s" % " · ".join(모름))
    for 구 in ("원천근거", "소비처"):
        A = a2.get(구) or {}
        G = 가정.get(구) or {}
        for 번호, 새 in sorted(A.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 99999):
            if not 번호.isdigit() or int(번호) in 빼 or _빈글(구, 번호, 새, {"원천근거": {}, "소비처": {}}):
                continue
            옛 = G.get(번호)
            if 옛 == 새:
                같음 += 1
            elif _빈글(구, 번호, 옛, 틀):
                바꿈.append((구, 번호, None, 옛, 새))
            else:
                차이.append((구, 번호, None, 옛, 새))
                if 덮기:
                    바꿈.append((구, 번호, None, 옛, 새))
    return 바꿈, 차이, 같음, 알림


def 적용(가정, 바꿈):
    for 구, 번호, 열, _옛, 새 in 바꿈:
        if 구 == "원천":
            줄 = 가정.setdefault("원천", {}).get(번호)
            if not isinstance(줄, dict):
                줄 = 가정["원천"][번호] = {}
            줄[열] = 새
        else:
            가정.setdefault(구, {})[번호] = 새


# ── 소계 대조 ─────────────────────────────────────────────────────────

_미국소계 = {"유동자산": 16, "비유동자산": 32, "유동부채": 44, "비유동부채": 54}


def 공시소계(a2, 번호, i):
    """A2 가 낸 공시 소계(A2 단위) 또는 None."""
    벌 = (a2.get("검산행") or {}).get("%d" % 번호)
    if isinstance(벌, list) and i < len(벌) and _수(벌[i]) is not None:
        return _수(벌[i])
    if 번호 in 대조용줄:
        벌 = (a2.get("원천") or {}).get("%d" % 번호)
        if isinstance(벌, list) and i < len(벌) and _수(벌[i]) is not None:
            return _수(벌[i])
    이름들 = a2.get("열이름") if isinstance(a2.get("열이름"), list) else list("DEFGHIJKLM")
    열글 = 이름들[i] if i < len(이름들) else None
    for x in a2.get("소계대조") or []:
        if not isinstance(x, dict) or x.get("열") != 열글 or _수(x.get("공시")) is None:
            continue
        이름 = "%s" % x.get("소계") or ""
        if 이름.split(" ")[0] == "%d" % 번호 or _미국소계.get(이름) == 번호:
            return _수(x.get("공시"))
    return None


def 소계대조(가정, a2, 대응, 배금):
    원 = 가정.get("원천") or {}

    def v(r, c):
        return _수((원.get("%d" % r) or {}).get(c))

    def 합(구성, c):
        return sum((v(r, c) or 0.0) for r in 구성)

    구성 = {k: list(r) for k, r in 국내원천.소계구성.items()}
    식 = dict(구성)
    식[33] = 구성[16] + 구성[32]
    식[55] = 구성[44] + 구성[54]
    식[58] = [56, 57]
    식[59] = 구성[44] + 구성[54] + [56, 57]
    결과 = []
    for 열, i in sorted(대응.items(), key=lambda kv: kv[1]):
        for 번호 in (16, 32, 44, 54, 33, 55, 58, 59):
            공 = 공시소계(a2, 번호, i)
            if 공 is None:
                continue
            공 *= 배금
            행합 = 합(식[번호], 열)
            허용 = max(배금 * 1.0, 1e-9 * abs(공))
            결과.append({"열": 열, "소계": 번호, "공시": 공, "행합": 행합, "차": 공 - 행합, "결과": "일치" if abs(공 - 행합) <= 허용 else "불일치"})
        매, 가, 판, 영 = v(62, 열), v(63, 열), v(65, 열), v(66, 열)
        if None not in (매, 판, 영):
            좌 = 매 - (가 or 0.0) - 판
            허용 = max(배금 * 1.0, 1e-9 * abs(영))
            결과.append({"열": 열, "소계": "66 = 62 − 63 − 65", "공시": 영, "행합": 좌, "차": 영 - 좌, "결과": "일치" if abs(영 - 좌) <= 허용 else "불일치"})
    return 결과


# ── 본체 ──────────────────────────────────────────────────────────────

def 돌리기(가정경로, 원천경로=None, 확인=False, 덮기=False, 쓰기=print):
    가정 = _읽기(가정경로)
    if not isinstance(가정, dict):
        쓰기("가정을 못 읽었다: %s" % 가정경로)
        return 입력오류
    원천경로 = 원천경로 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "원천_조립.json")
    a2 = _읽기(원천경로)
    if not isinstance(a2, dict) or not isinstance(a2.get("원천"), dict):
        쓰기("원천 조립을 못 읽었다: %s" % 원천경로)
        return 입력오류
    try:
        F = 채.재무날(가정)
        a2날 = 채.A2기준(a2)
        if not a2날 or not F or a2날 != F:
            raise 멈춤("A2 재무기준일 %s 와 가정 재무기준일 %s 가 다르다(또는 비었다)" % (a2날 or "없음", F or "없음"))
        대응 = 채.A2열대응(가정, a2)
        if not 대응:
            raise 멈춤("A2 열을 가정 기간 축에 하나도 맞추지 못했다(열이름 · 잔액일)")
        단위글, 어디 = A2단위(a2, 원천경로)
        배, 단위말 = 배율들(가정, 단위글)
        틀 = 틀값()
        a2, 소고침, 소막음 = 소비처표준화(a2, 가정)
        if 소막음:
            쓰기("멈춤: A2 소비처(계정 분류)가 표준 분류가 아니다 — 붓지 않았다(%s)" % 원천경로)
            for x in 소막음:
                쓰기("  " + x)
            쓰기("  고칠 곳: A2 보정본(%s)의 「소비처」. A2 갈래가 고친다(본선은 갈래 산출을 쓰지 않는다). 남은 판단은 본선넘김으로 넘긴다. 고친 뒤 다시 붓는다" % 원천경로)
            return 입력오류
        바꿈, 차이, 같음, 알림 = 붓기계획(가정, a2, 대응, 배, 줄단위표(), 틀, 덮기)
        알림 = 소고침 + 알림
    except 멈춤 as e:
        쓰기("멈춤: %s" % e)
        return 입력오류
    실, _누, _열들 = 채.실적열들(가정)
    쓰기("원천붓기: %s 에서 %s 로" % (원천경로, 가정경로))
    쓰기("  단위: %s (%s)" % (단위말, 어디))
    쓰기("  열: %s" % " · ".join("A2 %d번째 열 = %s" % (i + 1, c) for c, i in sorted(대응.items(), key=lambda kv: kv[1])))
    안맞은 = [c for c in 실 if c not in 대응]
    if 안맞은:
        쓰기("  A2 에 없는 가정 실적 열: %s(옮기지 않음)" % " · ".join(안맞은))
    for x in 알림:
        쓰기("  " + x)
    셈 = {}
    for 구, *_ in 바꿈:
        셈[구] = 셈.get(구, 0) + 1
    쓰기("  옮길 칸: %s · 이미 같음 %d · 차이 %d" % (" · ".join("%s %d" % kv for kv in 셈.items()) or "0", 같음, len(차이)))
    for 구, 번호, 열, 옛, 새 in 차이:
        if 구 == "원천":
            쓰기("  차이 원천 %s %s: 가정 %s · A2 %s%s" % (번호, 열, _쉼(옛), _쉼(새), " (덮음)" if 덮기 else ""))
        else:
            쓰기("  차이 %s %s: 가정 %s · A2 %s%s" % (구, 번호, json.dumps(옛, ensure_ascii=False)[:120], json.dumps(새, ensure_ascii=False)[:120], " (덮음)" if 덮기 else ""))
    뒤 = json.loads(json.dumps(가정))
    적용(뒤, 바꿈)
    대 = 소계대조(뒤, a2, 대응, 배["금액"])
    어긋 = [x for x in 대 if x["결과"] != "일치"]
    쓰기("  소계 대조(%s): %d건 · 어긋남 %d건" % ("옮긴 뒤 가정" if not 확인 else "옮긴다면", len(대), len(어긋)))
    for x in 어긋:
        쓰기("    어긋남 %s %s: 공시 %s · 13번 줄 합 %s · 차 %s" % (x["열"], x["소계"], _쉼(x["공시"]), _쉼(x["행합"]), _쉼(x["차"])))
    if 확인:
        쓰기("확인만 했다(쓰지 않음).")
        return 발견 if (바꿈 or 차이 or 어긋) else 통과
    if 바꿈:
        io.open(가정경로, "w", encoding="utf-8").write(json.dumps(뒤, ensure_ascii=False, indent=1))
        쓰기("적었다: %s (%d칸)" % (가정경로, len(바꿈)))
    else:
        쓰기("옮길 칸이 없다.")
    if 차이 and not 덮기:
        쓰기("차이 %d칸은 덮지 않았다. 원문으로 어느 쪽이 맞는지 보고, A2 가 맞으면 --덮기" % len(차이))
        return 발견
    return 발견 if 어긋 else 통과


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="A2 원천 조립을 가정 13번(원천 · 원천근거 · 소비처)으로 옮긴다")
    ap.add_argument("--가정", required=True, help="가정 JSON")
    ap.add_argument("--원천", default=None, help="A2 원천 조립(기본: 가정 곁 _raw/원천_조립.json)")
    ap.add_argument("--확인", action="store_true", help="쓰지 않고 차이만 보인다")
    ap.add_argument("--덮기", action="store_true", help="가정에 적힌 값이 A2 와 달라도 A2 로 덮는다")
    a = ap.parse_args(argv)
    return 돌리기(a.가정, a.원천, a.확인, a.덮기)


if __name__ == "__main__":
    sys.exit(main())
