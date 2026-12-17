# -*- coding: utf-8 -*-
"""워크북마감 — 부은 워크북을 마감한다 (W6b · 설계 3_점검_마감 5절 · 6_산식_설계 10-4).

  python 스크립트/워크북마감.py <부은 워크북.xlsx> <가정.json> [--낼 <마감본.xlsx>] [--출력 <워크북마감.txt>]
                                [--지도 <좌표지도.json>] [--재계산 자동|엑셀|formulas]

  ① 판      좌표 지도 · 구조 선언과 워크북의 일치(I-151 — 구조 지문) · 굳힌 일정의 일치(I-152 — `일정전개.py --검산` 의 종료 코드)
  ② 엔진    세 시나리오의 주당가치 · 영업가치 · 주주가치
  ③ 기입    1번 「시나리오별 결과」 아홉 칸을 엔진 값으로 채운다(도구 기입 칸 — 사람이 옮겨 적지 않는다)
  ④ 서식    서식마감(생성기) — 안 쓰는 줄(미사용 선언 · 구조가 쓰지 않는 매출 구분 3~5 …)과 이 회차에 해당하지 않는 점검 줄을 접고,
            보이는 구획에만 로마 숫자를 다시 매기고, 주당 금액의 소수 자리를 표시 통화에 맞춘다
  ⑤ 재계산  따로 띄운 엑셀로 비관 · 기준 · 낙관을 다시 계산해 15번 검증 시트 · 순환 참조(I-153) · 오류 값 칸(I-51) ·
            엔진 = 워크북(I-53)을 읽는다. 납품 시나리오로 되돌려 다시 계산하고 쪽을 나눈 뒤(쪽나눔) 저장한다(캐시 값이 남는다)
  ⑥ 판정    15번의 Error 0 · 검토사항(Review)마다 요건을 채운 검토 의견 · 도구 점검 통과 · 「확인 필요」류의 옛 판정 글 0 이면 「마감」.
            검토사항 가운데 사람 판단 대기(가정 의견이 보고 · 판단 대기 · 같은 번호를 묻는 넘긴 몫 사람 몫 줄이 미결)인 것은 미완이 아니라
            「사람대기목록」 에 적는다. 넘긴몫.py 가 그 목록을 사람 몫 줄로 세고 레터 게이트 ⑤ 가 막는다(한 항목을 ⑤ · ⑥ 두 곳에서 세지 않는다).
            투자자 모드(가정 `메타.모드` = 투자자)는 의견을 적을 회계사가 없다. 의견이 요건을 못 채운 검토사항을 모두 같은 목록(까닭 「투자자 모드」)에
            적는다. 넘긴몫.py 가 그 줄을 투자자 갈래로 가르고, 카드 없는 줄은 막지 않고 레터 「평가의 한계」 건수 · 부록 E 목록에 싣는다(게이트 ⑤ 가 맞댄다).
            회계사 모드 · 모드 칸 없음 · 틀린 모드 값이면 종전대로 미완이다
  ⑦ 개인 정보  납품 워크북은 독자에게 나간다 — 저장 전에 문서 속성의 작성자 · 마지막으로 수정한 사람 · 회사 · 관리자 · 설명 · 키워드 ·
            주제 · 범주를 비우고(작성자는 「DCF 키트」) 사용자 지정 속성은 키트의 것(배치 지문 · 부음 표식)만 남기며 엑셀이 저장할 때
            개인 정보를 지우게 한다(RemovePersonalInformation). 저장한 마감본의 문서 속성에 이 PC 의 사용자 이름이 남으면 I-154 Error(W6d)
종료 코드: 0 마감 · 1 미완(미완 목록을 낸다) · 2 입력오류(파일 · JSON · 좌표 지도 · 엔진 · 엑셀과 formulas 모두 실패)

엑셀은 `DispatchEx` 로 따로 띄운 것만 쓰고 그것만 끝낸다(사용자의 엑셀에 닿지 않는다). 원본 워크북을 직접 열지 않는다 — 임시 사본에서
계산하고 마감본(--낼, 기본: 원본 곁의 「<이름>_마감.xlsx」)으로 저장한다. 엑셀을 띄우지 못하면 formulas 로 판정하고 그 사실을 적는다
(그때 마감본에는 계산값이 없다). 가정 점검(자체검사)은 이 판의 판정에 넣지 않는다 — W7a 가 잇는다.
"""
import argparse
import collections
import copy
import datetime
import hashlib
import importlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
import openpyxl  # noqa: E402

import 좌표  # noqa: E402
import 용어  # noqa: E402  (정한 것 표를 화면말로)
import 미사용  # noqa: E402
from 종료코드 import 통과, 발견, 입력오류  # noqa: E402

시나리오목록 = ("비관", "기준", "낙관")
적용시나리오칸 = ("12", "D12")         # 대조.py 와 같은 칸 — 재계산 전에 시나리오 이름을 쓴다
결과줄 = {"주당가치": 61, "영업가치": 62, "주주가치": 63}       # 1번 「시나리오별 결과」 줄
결과열 = {"비관": "값1", "기준": "값2", "낙관": "값3"}
계산줄 = {"주당가치": 68, "영업가치": 58, "주주가치": 66}       # 2번의 계산값 줄(단일 쓰임 — 값 칸 = 첫 시간축 열)
점검목록곳 = os.path.join(여기, "점검목록.json")
표시들 = ("OK", "Error", "Review", "N/A")
# 마감되지 않게 하는 옛 판정 글의 머리 — 「확인 필요 — …」 꼴의 글이 남은 워크북은 점검을 다 옮기지 못한 것이다
옛판정글 = re.compile(r"^\s*(확인 필요|확인 불가|검사 아님|신호 —|해당 없음 —|구조상 자동 성립)")
의견최소 = 15
의견한마디 = {"해당 없음", "확인함", "이상 없음", "상동", "-", "확인", "OK", "검토함", "문제 없음"}
호출거부 = -2147418111


중립작성자 = "DCF 키트"
키트속성 = (좌표.지문이름, 좌표.부음표식)           # 키트가 쓰는 사용자 지정 속성(배치 지문 · 부음 표식) — 개인 정보가 없다
걷을속성 = ("Author", "Last Author", "Manager", "Company", "Comments", "Keywords", "Subject", "Category", "Hyperlink base")
개인속성 = ("creator", "lastModifiedBy", "Company", "Manager", "description", "keywords", "subject", "category", "HyperlinkBase")


class 마감오류(Exception):
    """입력오류 — 종료 코드 2."""


def _속성비우기_엑셀(통합문서):
    """엑셀로 연 마감본의 문서 속성에서 개인 정보를 걷는다(저장 전 — W6d)."""
    try:
        통합문서.RemovePersonalInformation = True              # 저장할 때 작성자 · 마지막으로 수정한 사람 따위를 엑셀이 지운다
    except Exception:                                    # noqa: BLE001
        pass
    for 이름 in 걷을속성:
        try:
            통합문서.BuiltinDocumentProperties(이름).Value = 중립작성자 if 이름 == "Author" else ""
        except Exception:                                # noqa: BLE001 — 그 속성이 없는 판
            pass
    try:
        속 = 통합문서.CustomDocumentProperties
        for k in range(속.Count, 0, -1):
            if 속(k).Name not in 키트속성:
                속(k).Delete()
    except Exception:                                    # noqa: BLE001
        pass


def _속성비우기_openpyxl(wb):
    """openpyxl 로 저장하는 마감본(formulas 길)의 문서 속성에서 개인 정보를 걷는다(W6d)."""
    p = wb.properties
    p.creator = 중립작성자
    p.lastModifiedBy = None
    for 열쇠 in ("description", "keywords", "subject", "category"):
        setattr(p, 열쇠, None)
    try:
        for 이름 in list(wb.custom_doc_props.names):
            if 이름 not in 키트속성:
                del wb.custom_doc_props[이름]
    except Exception:                                    # noqa: BLE001
        pass


def 속성점검(경로, 이름들):
    """I-154 — 저장한 마감본의 문서 속성(docProps 의 core · app · custom)에 개인 정보가 남았는가 → (판정 0/1, 글).
    작성자 · 마지막으로 수정한 사람은 빈칸이거나 「DCF 키트」, 회사 · 관리자 · 설명 · 키워드 · 주제 · 범주는 빈칸,
    어느 속성에도 이 PC 의 사용자 이름(이름들)이 없어야 한다. 글에는 속성 이름만 적고 값(이름)은 적지 않는다."""
    import zipfile                                       # noqa: PLC0415
    걸린 = []
    with zipfile.ZipFile(경로) as z:
        for 부분 in ("docProps/core.xml", "docProps/app.xml", "docProps/custom.xml"):
            if 부분 not in z.namelist():
                continue
            글 = z.read(부분).decode("utf-8", "replace")
            if 부분.endswith("custom.xml"):
                for 이름, 값 in re.findall(r'<property[^>]*name="([^"]*)"[^>]*>.*?<vt:[a-z0-9]+[^>]*>([^<]*)</vt:', 글, re.S):
                    if 이름 not in 키트속성 or any(n and n.lower() in 값.lower() for n in 이름들):
                        걸린.append("사용자 지정 속성 %s" % ("(키트 밖)" if 이름 not in 키트속성 else 이름))
                continue
            for m in re.finditer(r"<(?:[A-Za-z]+:)?([A-Za-z]+)(?:\s[^>]*)?>([^<]*)</(?:[A-Za-z]+:)?\1>", 글):
                태그, 값 = m.group(1), m.group(2).strip()
                if not 값:
                    continue
                if 태그 in ("creator", "lastModifiedBy") and 값 != 중립작성자:
                    걸린.append(태그)
                elif 태그 in 개인속성 and 태그 not in ("creator", "lastModifiedBy"):
                    걸린.append(태그)
                elif any(n and len(n) >= 2 and n.lower() in 값.lower() for n in 이름들):
                    걸린.append(태그)
    if 걸린:
        return 1, "문서 속성에 개인 정보가 남았다 — %s(값은 적지 않는다)" % " · ".join(sorted(set(걸린)))
    return 0, "문서 속성에 개인 정보 없음(작성자 「%s」 · 사용자 지정 속성은 키트의 것만)" % 중립작성자


def _해시(바이트):
    return hashlib.sha256(바이트).hexdigest()


def _가정해시(가정):
    return _해시(json.dumps(가정, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def _거듭(부름, 번=8, 쉼=2.0):
    for k in range(번):
        try:
            return 부름()
        except Exception as e:                                 # noqa: BLE001
            if getattr(e, "hresult", None) != 호출거부 or k == 번 - 1:
                raise
            time.sleep(쉼)


def 점검목록읽기():
    with io.open(점검목록곳, encoding="utf-8") as f:
        return json.load(f)


def 의견요건(글, 원=None, 회차=None):
    """검토 의견이 요건(15자 이상 · 한마디가 아님 · 보고됨이 아님)을 채우는가. 모자란 까닭 글(채우면 None).
    `원` = 가정 `검토의견.<번호>` 한 건(사람근거를 읽는다) · `회차` = 사람근거 · 출처를 잴 폴더. 에이전트가 판단 대기 · 보고로 적은 의견은 닫지 않는다(`닫힘판정.py`)."""
    글 = ("%s" % (글 or "")).strip()
    if not 글:
        return "검토 의견 없음"
    if 글 in 의견한마디:
        return "검토 의견이 한마디(「%s」)다" % 글
    if len(글) < 의견최소:
        return "검토 의견이 %d자다(%d자 이상)" % (len(글), 의견최소)
    _닫 = importlib.import_module("닫힘판정")
    판 = _닫.판정(글, _닫.사람근거주장(원), 회차=회차)
    if not 판["닫힘"]:
        return "검토 의견이 보고됨(미결)이다: %s. 사람 답(`넘긴몫.py 가정.json --사유 <번호> \"<답>\" --사람 --근거 _raw/사람답/<파일>`)이나 [원문 · 사실 종류] 사실 근거로 닫는다" % 판["까닭"]
    return None


투자자까닭 = "투자자 모드"                  # 사람대기목록 까닭: 투자자 모드라 의견을 적을 회계사가 없다(넘긴몫이 투자자 갈래로 가른다)


def 사람줄연결(가정, 가정경로):
    """15번 검토사항 번호별로 그 번호를 가리키는 넘긴 몫 사람 몫 미결 줄 목록(V1~V4 사람이 볼 것 · critical · 멈춤 문항 …).
    그 줄이 미결이면 같은 항목의 15번 의견은 사람 답을 기다린다. 마감 미완으로 다시 세지 않는다. 장부를 못 읽으면 빈 사전(종전대로 미완)."""
    try:
        넘 = importlib.import_module("넘긴몫")
        _n, 줄 = 넘.미결수(가정, 가정경로, 자체검사포함=False)
    except Exception:                                        # noqa: BLE001
        return {}
    낸 = {}
    for x in 줄:
        if x.get("종류") not in 넘.사람몫종류 or x.get("종류") == 넘.십오번대기종류:
            continue
        for r in set(re.findall(r"(?<![\w.-])(R-\d+)(?!\d)", "%s" % (x.get("글") or ""))):
            낸.setdefault(r, []).append(x)
    return 낸


def _수(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _금액글(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return "%s" % (v if v not in (None, "") else "—")
    return "{:,.0f}".format(v) if abs(v) >= 100 else ("%.4g" % v)


# ───────────────────────────── ③ · ④ openpyxl 단계 ─────────────────────────────
def _자리(지, 시트, 열, 번호):
    try:
        return 지.자리(시트, 열, 번호)
    except 좌표.좌표오류:
        return None, None


def 기입(wb, 지, 엔진값):
    """1번 시나리오별 결과 아홉 칸 → 쓴 칸 수."""
    n = 0
    for 키, 번 in 결과줄.items():
        for 시, 열 in 결과열.items():
            이름, 칸 = _자리(지, "1", 열, 번)
            if 칸 and 이름 in wb.sheetnames:
                wb[이름][칸].value = 엔진값[시][키]
                n += 1
    return n


정한것시트머리 = "ADDER 가 정한 것"


def 정한것쓰기(wb, 지, 가정, 가정경로):
    """18번 추정 방법 시트 끝에 「ADDER 가 정한 것」 · 「ADDER 가 정하지 못한 것」 표를 글로 붙인다(레터 부록 E 와 같은
    `판단모형.정한것요약`). 판단모형 장부가 없으면 쓰지 않는다. 값 영향은 엔진으로 센 기준 주당가치 차를 글(「+1.2%」)로 둔다(엔진 대조 밖 글 줄).
    돌려줌: 쓴 줄 수(표 줄만)."""
    try:
        import 판단모형 as _판모                              # noqa: PLC0415
        요 = _판모.정한것요약(가정, 가정경로)
    except Exception:                                        # noqa: BLE001
        return 0
    if not 요:
        return 0
    try:
        이름 = 지.시트("18")
    except (좌표.좌표오류, KeyError, ValueError):
        return 0
    if 이름 not in wb.sheetnames:
        return 0
    ws = wb[이름]
    r = ws.max_row + 2
    c0 = 2
    ws.cell(r, c0, 정한것시트머리)
    ws.cell(r + 1, c0, "사람에게 묻지 않고 정해 둔 규칙으로 정한 판단. 근거가 약하거나 없는 것이 위. 값 영향 = 그 규칙이 정한 값만 규칙 전 값으로 "
                       "돌렸을 때 기준 주당가치가 바뀌는 정도(평가 모형으로 계산). 바꾸려면 「판단」 칸의 이름으로 원하는 값과 까닭을 알린다. "
                       "맨 끝 「확인용 번호」 는 규칙표 · 레터 부록과 맞대 볼 때만 쓴다")
    머리 = ["판단", "근거 확실성", "정한 값", "값 영향", "누가", "바꾸는 법", "확인용 번호"]     # 규칙 번호는 끝 열 한 곳
    r += 2
    for j, h in enumerate(머리):
        ws.cell(r, c0 + j, h)
    n = 0
    정 = [x for x in 요["줄"] if x["갈래"] in ("정함", "사람")]
    무리 = {}                                                   # (갈래, 강도) 묶음 차례는 판단모형.정한것요약 의 차례 그대로
    for x in 정:
        무리.setdefault((x["갈래"], x["강도"]), len(무리))
    정.sort(key=lambda x: (무리[(x["갈래"], x["강도"])], -round(abs(x["비"] or 0.0), 3), "%s" % x["번호"]))   # 값 영향은 화면 자릿수(0.1%)로 견준다
    #                                                         셈 잡음으로 같은 0.0% 줄(J04 · J10)의 차례가 회차마다 바뀌지 않게
    못 = [x for x in 요["줄"] if x["갈래"] not in ("정함", "사람")]
    for x in 정:
        r += 1
        영 = "-" if x["비"] is None else "%+.1f%%" % (x["비"] * 100)
        for j, v in enumerate([용어.화면글(x["이름"]), x["강도"], 용어.화면글(x["문구"]), 영,
                               "규칙이 정함" if x["갈래"] == "정함" else "사용자가 직접 고침",
                               "이 판단의 값을 직접 고침" if x["덮어쓰기"] else "고칠 값 없음(사실 · 기록)", x["번호"]]):
            ws.cell(r, c0 + j, v)
        n += 1
    r += 2
    ws.cell(r, c0, "ADDER 가 정하지 못한 것")
    r += 1
    for j, h in enumerate(["판단", "근거 확실성", "까닭", "권장", "확인용 번호"]):
        ws.cell(r, c0 + j, h)
    못까닭 = {"정하지 못함": "규칙이 권장만 내 보류", "멈춤": "자료가 없어 보류", "확인 실패": "확인하지 못해 보류"}     # 레터 부록 E 와 같은 말(`레터._못까닭`)
    for x in 못:
        r += 1
        for j, v in enumerate([용어.화면글(x["이름"]), x["강도"], 못까닭.get(x["갈래"]) or 용어.화면값(x["갈래"]), 용어.화면글(x["문구"]), x["번호"]]):
            ws.cell(r, c0 + j, v)
        n += 1
    인쇄영역넓히기(ws, r, c0 + len(머리) - 1)
    return n


쉬운말열종류 = ("근거", "비고", "풀이", "소비처")      # 사람이 읽는 설명 칸. 이름 · 값 · 방향 · 15번 검증 칸은 건드리지 않는다(대조 · 줄이름지문 · 15번 대사)


def 쉬운말칸(wb, 지):
    """설명 칸(열 종류 근거 · 비고 · 풀이)의 글을 화면말로(`용어.화면말로`). 수식 · 수 · 15번 검증 시트는 그대로.
    가정 파일의 근거 글은 그대로 두고 납품 워크북에 찍힌 글만 바꾼다. 돌려줌: 바꾼 칸 수."""
    n = 0
    for sid, s in (getattr(지, "_시트", None) or {}).items():
        if sid == "S15" or s.get("새이름") not in wb.sheetnames:
            continue
        종류, 열ID = s.get("열종류") or {}, s.get("열ID") or {}
        자료 = getattr(지, "자료", None)
        대조시트 = (sid in (자료.get("대조줄") or {})) if isinstance(자료, dict) and 자료.get("대조줄") else int(sid[1:]) <= 13
        if 대조시트:
            열들 = [열ID[k] for k, v in 종류.items() if v in 쉬운말열종류 and 열ID.get(k)]
        else:                                   # 대조 밖 시트(14 · 16 · 17 · 18). 이름 열(줄이름지문)만 두고 글 칸 전부
            ws0 = wb[s["새이름"]]
            이름열 = {열ID[k] for k, v in 종류.items() if v == "이름" and 열ID.get(k)}
            from openpyxl.utils.cell import get_column_letter      # noqa: PLC0415
            열들 = [get_column_letter(c) for c in range(1, ws0.max_column + 1) if get_column_letter(c) not in 이름열]
        if not 열들:
            continue
        ws = wb[s["새이름"]]
        for 열 in 열들:
            for (칸,) in ws["%s1:%s%d" % (열, 열, ws.max_row)]:
                v = 칸.value
                if isinstance(v, str) and v and not v.startswith("="):
                    새 = 용어.화면글(v)
                    if 새 != v:
                        칸.value = 새
                        n += 1
    return n


방향표시꼴 = {"무방향": '0;-0;0;"방향 정하지 않음"'}       # 글 칸의 넷째 서식 구역 — 값은 그대로 두고 보이는 글만 바꾼다


def 방향표시(wb, 지):
    """12번 방향 칸의 내부 값(「무방향」)을 표시 서식으로만 쉬운 말로 보이게 한다(값을 바꾸면 15번 방향 점검 수식 · 목록 유효성이 깨진다).
    돌려줌: 서식을 단 칸 수."""
    try:
        s = 지._시트["S12"]
        열 = (s.get("열ID") or {}).get("방향")
        ws = wb[s["새이름"]]
    except (KeyError, AttributeError, TypeError):
        return 0
    if not 열:
        return 0
    n = 0
    for (칸,) in ws["%s1:%s%d" % (열, 열, ws.max_row)]:
        꼴 = 방향표시꼴.get(칸.value) if isinstance(칸.value, str) else None
        if 꼴:
            칸.number_format = 꼴
            n += 1
    return n


def 방향표시파일(경로, 지):
    """저장된 워크북 파일에 `방향표시` 를 대고 다시 저장한다 → 서식을 단 칸 수. 서식마감 뒤 · 재계산 앞에 부른다."""
    wb = openpyxl.load_workbook(경로)
    n = 방향표시(wb, 지)
    if n:
        wb.save(경로)
    return n


def 인쇄영역넓히기(ws, 끝행, 끝열):
    """시트 인쇄 영역이 있으면 (끝행, 끝열) 까지 덮게 넓힌다. 시작 칸은 그대로. 인쇄 영역이 없거나 못 읽으면 건드리지 않는다."""
    from openpyxl.utils.cell import range_boundaries, get_column_letter     # noqa: PLC0415
    영역 = ws.print_area
    if not 영역:
        return
    첫 = (영역[0] if isinstance(영역, (list, tuple)) else 영역).split(",")[0]
    try:
        c1, r1, c2, r2 = range_boundaries(첫.split("!")[-1].replace("$", ""))
    except (ValueError, TypeError):
        return
    if c1 is None or r1 is None or c2 is None or r2 is None or (r2 >= 끝행 and c2 >= 끝열):
        return
    ws.print_area = "%s%d:%s%d" % (get_column_letter(c1), r1, get_column_letter(max(c2, 끝열)), max(r2, 끝행))


def 점검줄들(wb, 지, 목록):
    """15번의 점검 줄 → [(점검, 행 번호, {열 ID: 칸 주소})]. 워크북에 없는 줄은 행 번호 None."""
    낸 = []
    for p in 목록["세운"]:
        번 = int(p["행"][4:])
        try:
            r = 지.행("15", 번)
        except 좌표.좌표오류:
            r = None
        칸 = {}
        if r is not None:
            for 열 in ("번호", "구분", "이름", "값A", "값B", "차이", "허용", "결과", "표시", "의견", "미결", "적용"):
                _이름, a = _자리(지, "15", 열, 번)
                칸[열] = a
        낸.append((p, r, 칸))
    return 낸


def 표지찾기(wb, 지):
    """워크북에 적힌 「미사용」 표지 — {(시트 번호, 번호)}(12번 근거 1 · 13번 · 3번 출처)."""
    낸 = set()
    for 시, 열 in (("12", "근거1"), ("13", "출처"), ("3", "출처")):
        try:
            장 = 지.장(wb, 시)
        except 좌표.좌표오류:
            continue
        for 번, _r in 장.줄들():
            try:
                if 장.값(열, 번) == 미사용.표지:
                    낸.add((시, 번))
            except 좌표.좌표오류:
                continue
    return 낸


원천구간 = [(7, 15), (17, 31), (34, 43), (45, 53), (56, 57), (62, 63), (65, 65), (67, 72), (74, 74), (77, 83), (86, 91), (95, 96), (98, 99)]
W입력줄 = (7, 101, 102, 103, 104, 10, 11, 13, 14, 21, 108)


def 빈칸자리(wb, 지, 가정=None):
    """완결성 미비의 자리 — {점검 번호: [「13번 현금및현금성자산(출처)」 …]}. 15번의 수식이 센 것을 도구가 다시 짚는다(13번 · 3번 · 12번 [기본값] · 17번 연동 빈칸)."""
    낸 = collections.defaultdict(list)
    기준일 = (지.기간().get("자리") or {}).get("기준일") or [c for c, 구 in zip(지.기간열(), 지.기간구분()) if 구 == "실적"][-1]
    try:
        장 = 지.장(wb, "13")
    except 좌표.좌표오류:
        장 = None
    for a, z in 원천구간 if 장 is not None else ():
        for 번 in range(a, z + 1):
            try:
                이름 = 장.값("이름", 번)
                값, 출처, 일 = 장.값(기준일, 번), 장.값("출처", 번), 장.값("기준일", 번)
            except 좌표.좌표오류:
                continue
            if 출처 == 미사용.표지:
                continue
            if 값 in (None, ""):
                낸["C-06"].append("13번 %s" % 이름)
            if 출처 in (None, ""):
                낸["C-07"].append("13번 %s(출처)" % 이름)
            if 일 in (None, ""):
                낸["C-07"].append("13번 %s(기준일)" % 이름)
    try:
        장 = 지.장(wb, "3")
    except 좌표.좌표오류:
        장 = None
    for 번 in W입력줄 if 장 is not None else ():
        try:
            이름, 값 = 장.값("이름", 번), 장.값("예측값", 번)
            if isinstance(값, str) and 값.startswith("="):
                continue
            for 열 in ("출처", "기준일"):
                if 장.값(열, 번) in (None, ""):
                    낸["C-05"].append("3번 %s(%s)" % (이름, 열))
        except 좌표.좌표오류:
            continue
    # C-109 · C-110 — [기본값] 딱지가 남은 12번 가정 줄 · 17번에서 「무엇에 연동」 이 빈 노드
    try:
        접 = set(미사용.접을줄(가정)) if isinstance(가정, dict) else set()     # 구조가 쓰지 않는 줄은 세지 않는다(붓기 17번 196 과 같은 셈)
    except Exception:                                                  # noqa: BLE001
        접 = set()
    try:
        장 = 지.장(wb, "12")
        for 번, _줄 in 장.지.가정묶음(장.번호, 장):
            if "S12R%03d" % 번 in 접:
                continue
            v = 장.값("근거1", 번)
            if isinstance(v, str) and (v.strip().startswith("[기본값]") or v.strip().lower().startswith("[default]")):   # 영문판 딱지도
                낸["C-109"].append("12번 %s %s" % (번, 장.값("이름", 번) or ""))
    except (좌표.좌표오류, KeyError, ValueError, TypeError):
        pass
    try:
        장 = 지.장(wb, "17")
        for 번 in range(101, 181):
            노 = 장.값("노드", 번)
            if 노 not in (None, "") and 장.값("연동", 번) in (None, ""):
                낸["C-110"].append("17번 %s" % 노)
    except (좌표.좌표오류, KeyError, ValueError, TypeError):
        pass
    return 낸


# ───────────────────────────── ⑤ 재계산 ─────────────────────────────
def _읽을칸(지, 줄들, 첫열):
    """재계산 뒤에 읽을 칸 → {열쇠: (시트 이름, 칸)}."""
    칸 = {}
    for p, r, 자리 in 줄들:
        if r is None:
            continue
        이름 = 지.시트("15")
        for 열 in ("값A", "값B", "결과", "표시", "의견", "미결", "적용"):
            if 자리.get(열):
                칸[(p["id"], 열)] = (이름, 자리[열])
    이름, a = _자리(지, "15", "결과", 8)
    if a:
        칸[("총괄", "결과")] = (이름, a)
    for 키, 번 in 계산줄.items():
        이름, a = _자리(지, "2", 첫열, 번)
        if a:
            칸[("계산", 키)] = (이름, a)
    return 칸


def _한번에읽기(통합문서, 읽을칸):
    """읽을 칸을 시트마다 한 번의 범위 읽기로 — 칸마다 부르면 COM 호출이 수천 번이다."""
    from openpyxl.utils.cell import coordinate_from_string, column_index_from_string     # noqa: PLC0415
    시트별 = collections.defaultdict(list)
    for 키, (이름, a) in 읽을칸.items():
        글자, r = coordinate_from_string(a.replace("$", ""))
        시트별[이름].append((키, r, column_index_from_string(글자)))
    값 = {}
    for 이름, 칸들 in 시트별.items():
        r1, r2 = min(x[1] for x in 칸들), max(x[1] for x in 칸들)
        c1, c2 = min(x[2] for x in 칸들), max(x[2] for x in 칸들)
        ws = 통합문서.Worksheets(이름)
        표 = _거듭(lambda: ws.Range(ws.Cells(r1, c1), ws.Cells(r2, c2)).Value)
        if not isinstance(표, tuple):
            표 = ((표,),)
        for 키, r, c in 칸들:
            값[키] = 표[r - r1][c - c1]
    return 값


def 엑셀재계산(사본, 낼곳, 지, 읽을칸, 납품시나리오, 쪽나누기=True):
    """→ {"시나리오": {시: {"값": {열쇠: 값}, "순환": [...], "오류칸": n, "오류보기": [...]}}, "쪽": {...}, "초": t}."""
    import pythoncom                    # noqa: PLC0415
    import win32com.client              # noqa: PLC0415
    시작 = time.time()
    시트명, 칸 = 지.자리(*적용시나리오칸)
    결과 = {"시나리오": collections.OrderedDict(), "쪽": {}}
    pythoncom.CoInitialize()
    엑셀 = win32com.client.DispatchEx("Excel.Application")      # 따로 띄운 엑셀 — 사용자의 엑셀에는 닿지 않는다
    통합문서 = None
    try:
        엑셀.Visible = False
        엑셀.DisplayAlerts = False
        엑셀.AskToUpdateLinks = False
        엑셀.EnableEvents = False
        엑셀.ScreenUpdating = False
        통합문서 = _거듭(lambda: 엑셀.Workbooks.Open(os.path.abspath(사본), UpdateLinks=0))
        결과["열기초"] = round(time.time() - 시작, 1)
        _거듭(lambda: setattr(엑셀, "Calculation", -4135))     # 수동 계산 — 시나리오 칸을 바꿀 때 저절로 다시 셈하지 않는다(W6d)
        for n, 시 in enumerate(시나리오목록):
            _거듭(lambda: setattr(통합문서.Worksheets(시트명).Range(칸), "Value", 시))
            t = time.time()
            _거듭(엑셀.CalculateFullRebuild if n == 0 else 엑셀.CalculateFull)   # 의존 관계는 처음 한 번만 다시 짓는다
            결과.setdefault("계산초", []).append(round(time.time() - t, 1))
            값 = _한번에읽기(통합문서, 읽을칸)
            순환, 오류칸, 보기 = [], 0, []
            for ws in 통합문서.Worksheets:
                try:
                    c = ws.CircularReference
                    if c is not None:
                        순환.append("%s!%s" % (ws.Name, str(c.Address).replace("$", "")))
                except Exception:                              # noqa: BLE001 — 순환이 없으면 예외가 난다
                    pass
                try:
                    오 = ws.UsedRange.SpecialCells(-4123, 16)    # xlCellTypeFormulas, xlErrors
                    오류칸 += 오.Count
                    if len(보기) < 6:
                        보기.append("%s!%s" % (ws.Name, str(오.Address).replace("$", "")[:60]))
                except Exception:                              # noqa: BLE001 — 오류 칸이 없으면 예외가 난다
                    pass
            결과["시나리오"][시] = {"값": 값, "순환": 순환, "오류칸": 오류칸, "오류보기": 보기}
        _거듭(lambda: setattr(통합문서.Worksheets(시트명).Range(칸), "Value", 납품시나리오))
        _거듭(엑셀.CalculateFull)
        _거듭(lambda: setattr(엑셀, "Calculation", -4105))     # 자동 계산으로 되돌려 저장한다(마감본을 여는 사람의 엑셀)
        결과["재계산초"] = round(time.time() - 시작, 1)
        t = time.time()
        if 쪽나누기:
            생 = _생성기()
            if 생 not in sys.path:
                sys.path.insert(0, 생)
            import 쪽나눔                    # noqa: PLC0415
            try:
                머리줄 = 쪽나눔.구획머리줄(사본) if hasattr(쪽나눔, "구획머리줄") else None     # 구획머리를 파일에서 한 번에(W6d)
                결과["쪽"] = 쪽나눔.맞추기(엑셀, 통합문서, 머리줄) if 머리줄 is not None else 쪽나눔.맞추기(엑셀, 통합문서)
            except Exception as e:                             # noqa: BLE001 — 쪽 나눔은 판정에 들지 않는다
                결과["쪽"] = {"오류": "%s" % e}
        결과["쪽초"] = round(time.time() - t, 1)
        if os.path.exists(낼곳):
            os.remove(낼곳)
        try:
            결과["사용자이름"] = "%s" % (엑셀.UserName or "")       # I-154 가 마감본에서 찾는 이름 — 화면 · 파일에 적지 않는다
        except Exception:                                  # noqa: BLE001
            결과["사용자이름"] = ""
        _속성비우기_엑셀(통합문서)
        _거듭(lambda: 통합문서.SaveAs(os.path.abspath(낼곳), FileFormat=51))
    finally:
        if 통합문서 is not None:
            try:
                통합문서.Close(SaveChanges=False)                     # 내가 연 것만 닫는다
            except Exception:                                  # noqa: BLE001
                pass
        try:
            엑셀.Quit()                                         # 내가 띄운 엑셀만 끝낸다
        except Exception:                                      # noqa: BLE001
            결과["끝내기"] = "띄운 엑셀을 끝내지 못했다 — 작업 관리자에서 확인한다"
        del 엑셀
        pythoncom.CoUninitialize()
    결과["초"] = round(time.time() - 시작, 1)
    return 결과



def _soffice경로():
    import shutil as _sh
    cand = _sh.which("soffice") or _sh.which("libreoffice")
    if cand:
        return cand
    for p in (
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
    ):
        if os.path.exists(p):
            return p
    return None


def _속성비우기_zip(경로):
    """openpyxl 재저장 없이(LibreOffice 가 남긴 수식 캐시값 <v> 보존!) xlsx ZIP 내부 docProps XML 에서 개인정보를 비운다(I-154)."""
    import zipfile as _zf
    tmp_z = 경로 + ".clean_tmp"
    core_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:creator>%s</dc:creator><cp:lastModifiedBy></cp:lastModifiedBy>'
        '</cp:coreProperties>'
    ) % 중립작성자
    with _zf.ZipFile(경로, "r") as zin, _zf.ZipFile(tmp_z, "w", _zf.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            raw = zin.read(info.filename)
            if info.filename == "docProps/core.xml":
                raw = core_xml.encode("utf-8")
            elif info.filename == "docProps/app.xml":
                txt = raw.decode("utf-8", "replace")
                for tg in ("Company", "Manager"):
                    txt = re.sub(r"<%s>.*?</%s>" % (tg, tg), "<%s></%s>" % (tg, tg), txt, flags=re.S)
                raw = txt.encode("utf-8")
            elif info.filename == "docProps/custom.xml":
                txt = raw.decode("utf-8", "replace")
                kept = []
                for m in re.finditer(r'(<property[^>]*name="([^"]*)"[^>]*>.*?</property>)', txt, flags=re.S):
                    if m.group(2) in 키트속성:
                        kept.append(m.group(1))
                for idx_p, kp in enumerate(kept, 2):
                    kp_fixed = re.sub(r'pid="\d+"', 'pid="%d"' % idx_p, kp)
                    kept[idx_p - 2] = kp_fixed
                txt = (
                    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/custom-properties" '
                    'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
                    + "".join(kept) + "</Properties>"
                )
                raw = txt.encode("utf-8")
            zout.writestr(info, raw)
    os.replace(tmp_z, 경로)


def libreoffice재계산(사본, 낼곳, 지, 읽을칸, 납품시나리오):
    """엑셀 COM 이 없을 때 LibreOffice Calc(--headless)로 세 시나리오를 실제 재계산하고 캐시값이 살아 있는 마감본을 저장한다."""
    so = _soffice경로()
    if not so:
        raise RuntimeError("LibreOffice(soffice) 없음")
    시작 = time.time()
    시트명, 칸 = 지.자리(*적용시나리오칸)
    결과 = {"시나리오": collections.OrderedDict(), "쪽": {}, "사용자이름": ""}
    임시 = tempfile.mkdtemp(prefix="워크북마감_lo_")
    try:
        prof = "-env:UserInstallation=file://" + os.path.join(임시, "lo_prof").replace(os.sep, "/")
        낼사본경로 = None
        for 시 in 시나리오목록:
            wb_in = openpyxl.load_workbook(사본)
            wb_in[시트명][칸].value = 시
            in_p = os.path.join(임시, "in_%s.xlsx" % 시)
            out_d = os.path.join(임시, "out_%s" % 시)
            os.makedirs(out_d, exist_ok=True)
            wb_in.save(in_p)
            wb_in.close()
            subprocess.run(
                [so, prof, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", out_d, in_p],
                check=True, capture_output=True, timeout=180,
            )
            calc_p = os.path.join(out_d, os.path.basename(in_p))
            wb_val = openpyxl.load_workbook(calc_p, data_only=True)
            값, 오류칸, 보기 = {}, 0, []
            for 키, (시트, a) in 읽을칸.items():
                addr = a.replace("$", "")
                v = wb_val[시트][addr].value if 시트 in wb_val.sheetnames else None
                if isinstance(v, str) and (v.startswith("#") or v.startswith("Err:")):
                    값[키] = None
                else:
                    값[키] = v
            for ws in wb_val.worksheets:
                for row in ws.iter_rows():
                    for cell in row:
                        cv = cell.value
                        if isinstance(cv, str) and (cv.startswith("#") or cv.startswith("Err:")):
                            오류칸 += 1
                            if len(보기) < 6:
                                보기.append("%s!%s=%s" % (ws.title, cell.coordinate, cv))
            wb_val.close()
            결과["시나리오"][시] = {"값": 값, "순환": [], "오류칸": 오류칸, "오류보기": 보기}
            if 시 == 납품시나리오:
                낼사본경로 = calc_p
        if 낼사본경로 is None:
            wb_in = openpyxl.load_workbook(사본)
            wb_in[시트명][칸].value = 납품시나리오
            in_p = os.path.join(임시, "in_deliv.xlsx")
            out_d = os.path.join(임시, "out_deliv")
            os.makedirs(out_d, exist_ok=True)
            wb_in.save(in_p)
            wb_in.close()
            subprocess.run([so, prof, "--headless", "--calc", "--convert-to", "xlsx", "--outdir", out_d, in_p], check=True, capture_output=True, timeout=180)
            낼사본경로 = os.path.join(out_d, os.path.basename(in_p))
        os.makedirs(os.path.dirname(os.path.abspath(낼곳)) or ".", exist_ok=True)
        shutil.copy2(낼사본경로, 낼곳)
        _속성비우기_zip(낼곳)
    finally:
        shutil.rmtree(임시, ignore_errors=True)
    결과["초"] = round(time.time() - 시작, 1)
    return 결과


def formulas재계산(사본, 낼곳, 지, 읽을칸, 납품시나리오):
    """엑셀이 없을 때 — formulas 로 세 시나리오를 계산해 읽는다. 마감본에는 계산값이 남지 않는다."""
    import formulas                     # noqa: PLC0415
    try:
        from schedula import EMPTY as _빈칸표       # noqa: PLC0415
    except Exception:                                # noqa: BLE001
        _빈칸표 = None
    시작 = time.time()
    시트명, 칸 = 지.자리(*적용시나리오칸)
    결과 = {"시나리오": collections.OrderedDict(), "쪽": {}}
    임시 = tempfile.mkdtemp(prefix="워크북마감_")
    try:
        for 시 in 시나리오목록:
            wb = openpyxl.load_workbook(사본)
            wb[시트명][칸].value = 시
            p = os.path.join(임시, "계산_%s.xlsx" % 시)
            wb.save(p)
            해 = formulas.ExcelModel().loads(p).finish().calculate()
            이름 = os.path.basename(p).upper()
            표 = {}
            for k, v in 해.items():
                m = re.match(r"^'\[(.+?)\](.+?)'!([A-Z]+\d+)$", str(k))
                if m:
                    vv = getattr(v, "value", v)
                    try:
                        vv = vv[0][0]
                    except Exception:                          # noqa: BLE001
                        pass
                    if _빈칸표 is not None and vv is _빈칸표:     # W8a — 빈 칸은 formulas 의 EMPTY(글로 「empty」)다. 빈칸으로 읽는다
                        vv = None
                    표[(m.group(2), m.group(3))] = vv
            값, 오류칸 = {}, 0
            for 키, (시트, a) in 읽을칸.items():
                v = 표.get((시트.upper(), a.replace("$", "")))
                값[키] = None if v is None or "XlError" in type(v).__name__ else v
            for v in 표.values():
                if "XlError" in type(v).__name__ or (isinstance(v, str) and v.startswith("#")):
                    오류칸 += 1
            결과["시나리오"][시] = {"값": 값, "순환": [], "오류칸": 오류칸, "오류보기": []}
        wb = openpyxl.load_workbook(사본)
        wb[시트명][칸].value = 납품시나리오
        _속성비우기_openpyxl(wb)
        wb.save(낼곳)
    finally:
        shutil.rmtree(임시, ignore_errors=True)
    결과["초"] = round(time.time() - 시작, 1)
    return 결과


def _생성기():
    import 스캐폴드짓기                 # noqa: PLC0415
    return 스캐폴드짓기.생성기곳()


# ───────────────────────────── 마감 ─────────────────────────────
def 곁지도쓰기(지, 낼곳):
    """마감본 곁의 「<마감본>.좌표지도.json」을 이 마감이 읽은 좌표 지도로 새로 쓴다 → 쓴 꼴의 글(같으면 「그대로」) · 못 쓰면 None.

    대조 · 자체검사는 워크북 곁의 짝 지도를 먼저 읽는다 — 구조를 바꿔 다시 지은 회차에서 옛 짝 지도가 남으면 「스캐폴드 지문이 다르다」(rc 2)로
    멈춘다(N5). 마감은 늘 지금 지도로 덮는다(마감본과 그 지도가 한 짝이다)."""
    원 = getattr(지, "경로", None)
    if not 원 or not os.path.isfile(원):
        return None
    짝 = os.path.abspath(낼곳) + 좌표.짝지도꼬리
    if os.path.abspath(원) == 짝:
        return "그대로(마감본의 짝 지도를 읽었다)"
    with open(원, "rb") as f:
        새 = f.read()
    옛 = None
    if os.path.isfile(짝):
        with open(짝, "rb") as f:
            옛 = f.read()
    if 옛 == 새:
        return "그대로"
    with open(짝, "wb") as f:
        f.write(새)
    return "새로 썼다(옛 짝 지도와 달랐다)" if 옛 is not None else "새로 썼다"


def 마감(워크북, 가정경로, 낼곳=None, 지도곳=None, 재계산="자동"):
    """→ (판정 사전, 화면 글 줄들, 종료 코드)."""
    시작 = time.time()
    if not os.path.exists(워크북):
        raise 마감오류("워크북이 없다: %s" % 워크북)
    try:
        with io.open(가정경로, encoding="utf-8") as f:
            가정 = json.load(f)
    except (OSError, ValueError) as e:
        raise 마감오류("가정 JSON 을 읽지 못했다: %s" % e)
    import 옛꼴다리                     # noqa: PLC0415
    새가정 = 옛꼴다리.새꼴가정(가정) if 옛꼴다리.옛판인가(가정) else 가정
    try:
        지 = 좌표.읽기(지도곳) if 지도곳 else 좌표.지도찾기(워크북)
    except 좌표.좌표오류 as e:
        raise 마감오류("%s" % e)
    목록 = 점검목록읽기()
    낼곳 = 낼곳 or os.path.splitext(워크북)[0] + "_마감.xlsx"
    도구 = collections.OrderedDict()        # 도구 점검 번호 → (판정 0/1/None, 글)

    # ① 판 — I-151 구조 선언 · I-152 굳힌 일정
    try:
        경 = 지.구조지문확인(새가정, 필수=True)
        도구["I-151"] = (0, "구조 지문 %s 일치" % (지.구조지문() or "?") + (" — %s" % 경 if 경 else ""))
    except 좌표.좌표오류 as e:
        도구["I-151"] = (1, "%s" % e)
    if isinstance(가정.get("일정"), dict):
        r = subprocess.run([sys.executable, os.path.join(여기, "일정전개.py"), 가정경로, "--검산"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        if r.returncode == 2:
            raise 마감오류("일정전개 --검산 이 입력 오류로 끝났다:\n%s" % ((r.stdout or "") + (r.stderr or ""))[-1500:])
        도구["I-152"] = (0 if r.returncode == 0 else 1, "일정전개 --검산 — %s(종료 코드 %d)"
                        % ("굳힌 값 = 일정" if r.returncode == 0 else "가정 파일의 굳힌 값 · 지문이 일정 구획과 어긋난다", r.returncode))
    else:
        도구["I-152"] = (None, "일정 구획 없음")

    # ② 엔진
    import dcf엔진                     # noqa: PLC0415
    엔진값 = collections.OrderedDict()
    엔진결과 = []                        # W4 — 세 시나리오의 엔진 결과(0 인 선택 기능 줄 · 안 쓰는 시트 몸통을 접는 데 쓴다)
    for 시 in 시나리오목록:
        try:
            결 = dcf엔진.계산(새가정, 시)
            요 = 결["요약"]
        except Exception as e:                                 # noqa: BLE001 — 엔진이 못 읽는 가정은 마감할 수 없다
            raise 마감오류("엔진이 %s 시나리오를 계산하지 못했다 — %s" % (시, e))
        엔진결과.append(결)
        엔진값[시] = collections.OrderedDict((k, 요[k]) for k in ("주당가치", "영업가치", "주주가치"))

    # ③ · ④ openpyxl — 기입 · 표지 · 접을 줄
    wb = openpyxl.load_workbook(워크북)
    try:
        지.워크북구조지문확인(wb, "워크북")
    except 좌표.좌표오류 as e:
        도구["I-151"] = (1, "%s" % e)
    줄들 = 점검줄들(wb, 지, 목록)
    n기입 = 기입(wb, 지, 엔진값)
    n정한것 = 정한것쓰기(wb, 지, 가정, 가정경로)
    쉬운말칸(wb, 지)                            # 설명 칸의 키트 내부말을 쉬운 말로(표시층)
    빈자리 = 빈칸자리(wb, 지, 새가정)
    # I-54 검증 시트 판 — 번호 · 점검 항목이 점검목록과 같은가
    판다른 = []
    for p, r, 자리 in 줄들:
        if r is None:
            판다른.append("%s 줄이 없다" % p["id"])
            continue
        이름 = 지.시트("15")
        번호값, 이름값 = wb[이름][자리["번호"]].value, wb[이름][자리["이름"]].value
        if 번호값 != p["id"] or 이름값 != p["이름"]:
            판다른.append("%s (워크북 %s · %s)" % (p["id"], 번호값, 이름값))
    # I-52 미사용 표지 — 워크북의 표지가 가정의 선언(구조가 쓰지 않는 매출 구분 포함)에서 나온 자리인가
    기대표지 = {(시, 번) for 시, 번, _열, _까닭, _글 in 미사용.표지자리(새가정)}
    적힌표지 = 표지찾기(wb, 지)
    손표지 = sorted(적힌표지 - 기대표지)
    도구["I-52"] = (1 if 손표지 else 0, ("가정 파일의 선언에 없는 「미사용」 표지 %d곳(%s)" % (len(손표지), " · ".join("%s번 %d" % x for x in 손표지[:6])))
                   if 손표지 else "표지 %d곳 = 선언" % len(적힌표지))
    # 접을 줄 — 표지가 적힌 매출 구분 · 미사용 줄, 이 회차에 해당하지 않는 점검 줄(구조 갈래로 적용 칸이 「=0」)
    접을 = []
    자리들, _오 = 미사용.풀기(새가정)
    for 갈래, 시, 번, _까닭 in 자리들:
        if 갈래 == "구분":
            if ("13", 85 + 번) in 적힌표지 or any(("12", h) in 적힌표지 for h in 미사용.매출구분머리(번)):
                접을 += 미사용.구분줄(번)
        elif (시, 번) in 적힌표지:
            접을 += (["S12R%03d" % n for n in range(번, 번 + 4)] if 시 == "12" else ["S%02dR%03d" % (int(시), 번)])
    구조접을 = [i for i, _까 in 미사용.구조접을줄(새가정, 엔진결과)]       # W4 — 엔진 값으로 접는 줄(매출명칭 구분의 0 인 단가 · 매출원가 없는 5번 몸통 · 0 인 선택 기능)
    접을 += [i for i in 구조접을 if i not in 접을]
    try:                                        # W4 — 17번 매출 · 비용 요인과 근거의 빈 항목 줄(동인 지도가 채우지 않은 자리)
        s17 = 지.장(wb, "17")
        접을 += ["S17R%03d" % n for n in range(101, 181) if s17.값("노드", n) in (None, "")]
    except (좌표.좌표오류, KeyError, ValueError):
        pass
    해당없음 = []
    for p, r, 자리 in 줄들:
        if r is not None and 자리.get("적용") and wb[지.시트("15")][자리["적용"]].value == "=0":
            해당없음.append(p["행"])
    주당줄 = [p["행"] for p in 목록["세운"] if p.get("단위") == "주당"]
    납품시나리오 = ((가정.get("스위치") or {}).get("적용시나리오") or "기준") if isinstance(가정.get("스위치"), dict) else "기준"
    임시 = tempfile.mkdtemp(prefix="워크북마감_")
    try:
        사본1 = os.path.join(임시, "기입.xlsx")
        wb.save(사본1)
        생 = _생성기()
        if 생 not in sys.path:
            sys.path.insert(0, 생)
        import 서식마감                  # noqa: PLC0415
        사본2 = os.path.join(임시, "서식.xlsx")
        서식 = 서식마감.마감(사본1, 지.경로, 사본2, 안쓰는줄=접을 + 해당없음, 주당줄=주당줄)
        방향표시파일(사본2, 지)            # 서식마감이 글 서식(@)을 다시 입히므로 그 뒤에 댄다(앞에 대면 납품 파일에서 사라진다)
        # ⑤ 재계산
        첫열 = 지.기간열()[0]
        읽을 = _읽을칸(지, 줄들, 첫열)
        방식, 계 = None, None
        if 재계산 in ("자동", "엑셀"):
            try:
                계 = 엑셀재계산(사본2, 낼곳, 지, 읽을, 납품시나리오)
                방식 = "엑셀"
            except Exception as e:                             # noqa: BLE001
                if 재계산 == "엑셀":
                    raise 마감오류("엑셀로 다시 계산하지 못했다 — %s" % e)
                방식 = "formulas (엑셀 실패: %s)" % ("%s" % e)[:80]
        if 계 is None and 재계산 in ("자동", "libreoffice", "리브레"):
            try:
                계 = libreoffice재계산(사본2, 낼곳, 지, 읽을, 납품시나리오)
                방식 = "libreoffice"
            except Exception as e_lo:                          # noqa: BLE001
                if 재계산 in ("libreoffice", "리브레"):
                    raise 마감오류("LibreOffice 로 다시 계산하지 못했다 — %s" % e_lo)
        if 계 is None:
            try:
                계 = formulas재계산(사본2, 낼곳, 지, 읽을, 납품시나리오)
                방식 = 방식 or "formulas"
            except Exception as e:                             # noqa: BLE001
                raise 마감오류("엑셀 · LibreOffice · formulas 모두 다시 계산하지 못했다 — %s" % e)
    finally:
        shutil.rmtree(임시, ignore_errors=True)

    # ⑥ 판정
    미완 = []
    사람대기 = []
    점검결과 = []
    셈 = collections.Counter()
    연결 = None
    try:                                   # 투자자 모드: 의견을 적을 회계사가 없다. 의견이 모자란 검토사항은 넘긴 몫으로 보낸다(레터 「평가의 한계」)
        모드 = importlib.import_module("판단모형").모드읽기(가정)
        모드글 = None
    except ValueError as e:                # 틀린 모드 값은 회계사 모드처럼 미완으로 둔다(게이트 ⑤ 가 모드 값을 따로 막는다)
        모드, 모드글 = None, "%s — 검토사항은 회계사 모드처럼 판정" % e
    for p, r, 자리 in 줄들:
        if r is None:
            continue
        판 = {}
        표 = {}
        for 시 in 시나리오목록:
            값 = 계["시나리오"][시]["값"]
            판[시] = 값.get((p["id"], "결과"))
            표[시] = 값.get((p["id"], "표시"))
        의견 = 계["시나리오"]["기준"]["값"].get((p["id"], "의견"))
        울린 = [시 for 시 in 시나리오목록 if 판[시] in (1, 1.0)]
        한 = collections.OrderedDict([("id", p["id"]), ("구분", p["구분"]), ("이름", p["이름"]),
                                     ("판정", {시: 판[시] for 시 in 시나리오목록}), ("표시", {시: 표[시] for 시 in 시나리오목록}),
                                     ("값A", 계["시나리오"]["기준"]["값"].get((p["id"], "값A"))),
                                     ("값B", 계["시나리오"]["기준"]["값"].get((p["id"], "값B"))), ("의견", 의견)])
        점검결과.append(한)
        틀린표시 = [시 for 시 in 시나리오목록 if 표[시] not in 표시들]
        틀린판정 = [시 for 시 in 시나리오목록 if 판[시] not in (0, 1, 0.0, 1.0)]
        if 틀린표시 or 틀린판정:
            미완.append(("정합성", p["id"], p["이름"], "판정 %s · 표시 %s — 판정은 0 또는 1, 표시는 OK · Error · Review · N/A 다"
                       % (판.get(시나리오목록[0]), 표.get(시나리오목록[0]))))
            셈["표시"] += 1
            continue
        if not 울린:
            continue
        if p["구분"] in ("정합성", "완결성"):
            셈[p["구분"]] += 1
            자리글 = ""
            if 빈자리.get(p["id"]):
                x = 빈자리[p["id"]]
                자리글 = " — 빈 칸: %s%s" % (" · ".join(x[:8]), " 외 %d" % (len(x) - 8) if len(x) > 8 else "")
            미완.append((p["구분"], p["id"], p["이름"], "%s — 값 A %s · 값 B %s%s" % (" · ".join(울린), _금액글(한["값A"]), _금액글(한["값B"]), 자리글)))
        else:
            셈["검토 신호"] += 1
            _원의견 = (가정.get("검토의견") or {}).get(p["id"])
            모자람 = 의견요건(의견, _원의견, os.path.dirname(os.path.abspath(가정경로)))
            if 모자람:
                # 사람 판단 대기. 의견이 보고 · 판단 대기(닫힘판정 보고됨)거나, 같은 번호를 묻는 넘긴 몫 사람 몫 줄이 미결이다.
                # 미완에 넣지 않고 사람대기목록에 적는다. 닫는 길은 넘긴몫 사람 몫 줄(사람 답 파일)뿐이다. 에이전트 글로 닫히지 않는다
                if 연결 is None:
                    연결 = 사람줄연결(가정, 가정경로)
                대기줄 = 연결.get(p["id"]) or []
                if 모자람.startswith("검토 의견이 보고됨") or 대기줄 or 모드 == "투자자":
                    셈["사람 판단 대기"] += 1
                    사람대기.append(collections.OrderedDict([
                        ("번호", p["id"]), ("이름", p["이름"]),
                        ("까닭", "넘긴몫" if 대기줄 else ("보고됨" if 모자람.startswith("검토 의견이 보고됨") else 투자자까닭)),
                        ("넘긴몫키", [x["키"] for x in 대기줄]),
                        ("글", "%s: %s" % (" · ".join(울린), ("같은 항목을 묻는 넘긴 몫 줄 미결: " + " · ".join(
                            "%s %s" % (x["종류"], (x.get("글") or "")[:40]) for x in 대기줄[:3])) if 대기줄 else 모자람))]))
                    continue
                셈["검토사항"] += 1
                미완.append(("검토사항", p["id"], p["이름"], "%s — %s. 가정 파일 「검토의견」의 %s 에 적는다" % (" · ".join(울린), 모자람, p["id"])))
            else:
                셈["의견 기재"] += 1
    # 도구 점검 — I-153 순환 · I-51 오류 값 칸 · I-53 엔진 = 워크북 · I-54 판 · C-51 의견 · 총괄 칸
    순환 = {시: 계["시나리오"][시]["순환"] for 시 in 시나리오목록 if 계["시나리오"][시]["순환"]}
    도구["I-153"] = (1 if 순환 else 0, ("순환 참조 — " + " · ".join("%s %s" % (시, ", ".join(x)) for 시, x in 순환.items())) if 순환
                    else ("순환 참조 없음" if 방식 == "엑셀" else "formulas — 값 없는 수식 칸으로 본다"))
    오류칸 = {시: 계["시나리오"][시]["오류칸"] for 시 in 시나리오목록}
    도구["I-51"] = (1 if any(오류칸.values()) else 0, "오류 값 칸 " + " · ".join("%s %d" % kv for kv in 오류칸.items())
                   + ("" if not any(오류칸.values()) else " (%s)" % " · ".join(계["시나리오"][시]["오류보기"][0] for 시 in 시나리오목록 if 계["시나리오"][시]["오류보기"])))
    다른값 = []
    for 시 in 시나리오목록:
        for 키 in 계산줄:
            w = 계["시나리오"][시]["값"].get(("계산", 키))
            e = 엔진값[시][키]
            문턱 = 1e-6 if 키 == "주당가치" else 1.0
            if not isinstance(w, (int, float)) or abs(w - e) > max(문턱, abs(e) * 1e-9):
                다른값.append("%s %s 엔진 %s · 워크북 %s" % (시, 키, _금액글(e), _금액글(w)))
    도구["I-53"] = (1 if 다른값 else 0, " · ".join(다른값[:4]) if 다른값 else "세 시나리오 × 주당가치 · 영업가치 · 주주가치 일치")
    도구["I-54"] = (1 if 판다른 else 0, ("15번 점검 줄이 점검목록과 다르다 — " + " · ".join(판다른[:5])) if 판다른 else "15번 점검 %d줄 = 점검목록" % len(목록["세운"]))
    # C-51 — 워크북의 의견 = 가정 파일의 의견(붓기가 옮긴 것). 워크북에 손으로 적은 의견은 다음 붓기 때 지워진다
    의견다른 = []
    가정의견 = {k: (v.get("의견") if isinstance(v, dict) else v) for k, v in (가정.get("검토의견") or {}).items()}
    for 한 in 점검결과:
        w = 좌표.납품글(("%s" % (한["의견"] or "")).strip())      # 붓기가 em-dash 를 바꿔 옮긴다. 같은 규칙으로 견준다
        if w.startswith("[보고됨(미결)] "):                     # 붓기가 단 보고됨 표지는 가정 의견에 없다
            w = w[len("[보고됨(미결)] "):].strip()
        g = 좌표.납품글(("%s" % (가정의견.get(한["id"]) or "")).strip())
        if w and g and w != g:
            의견다른.append(한["id"])
        elif w and not g and 한["id"] not in _사유옮긴것(가정):
            의견다른.append(한["id"])
    도구["C-51"] = (1 if 의견다른 else 0, ("워크북의 검토 의견이 가정 파일과 다르다 — %s" % " · ".join(의견다른[:6])) if 의견다른
                   else "검토 의견 = 가정 파일(요건은 점검마다 본다)")
    # I-154 개인 정보 — 저장한 마감본의 문서 속성에 이 PC 의 사용자 이름(윈도 사용자 · 엑셀 사용자 이름)이 남았는가(W6d)
    이름들 = [x for x in {("%s" % (계.get("사용자이름") or "")).strip(), (os.environ.get("USERNAME") or "").strip()} if x]
    도구["I-154"] = 속성점검(낼곳, 이름들)
    총괄다른 = []
    for 시 in 시나리오목록:
        도구셈 = sum(1 for 한 in 점검결과 if 한["판정"][시] in (1, 1.0) and (한["구분"] != "검토사항" or not (한["의견"] or "").strip()))
        w = 계["시나리오"][시]["값"].get(("총괄", "결과"))
        if w is None or int(w) != 도구셈:
            총괄다른.append("%s 워크북 %s · 도구 %d" % (시, w, 도구셈))
    if 총괄다른:
        도구["총괄"] = (1, "15번 총괄 칸의 미결 수가 점검 줄과 다르다 — " + " · ".join(총괄다른))
    for 번호, (판, 글) in 도구.items():
        if 판:
            셈["도구"] += 1
            미완.append(("도구", 번호, _도구이름(번호, 목록), 글))
    # 옛 판정 글 — 마감본(납품 시나리오의 계산값)에 「확인 필요 — …」 꼴의 글이 남았는가
    옛글 = []
    if 방식 == "엑셀":                     # 수식이 낸 글만 본다 — 근거 칸에 사람이 적은 「해당 없음 — …」 은 판정 글이 아니다
        wf = openpyxl.load_workbook(낼곳)
        wv = openpyxl.load_workbook(낼곳, data_only=True)
        for ws in wv.worksheets:
            식 = wf[ws.title]
            for 줄 in ws.iter_rows():
                for c in 줄:
                    수식 = 식[c.coordinate].value
                    if isinstance(c.value, str) and 옛판정글.match(c.value) and isinstance(수식, str) and 수식.startswith("="):
                        옛글.append("%s!%s 「%s」" % (ws.title, c.coordinate, c.value[:30]))
    if 옛글:
        셈["옛 판정 글"] += 1
        미완.append(("도구", "글", "옛 판정 글", "%d칸 — %s" % (len(옛글), " · ".join(옛글[:4]))))

    판정 = "마감" if not 미완 else "미완"
    걸린 = [k for k in ("정합성", "완결성", "검토사항", "도구") if any(x[0] == k for x in 미완)]
    머리 = "워크북 마감 — 마감" if 판정 == "마감" else "워크북 마감 — 미완 %d건 (%s)" % (
        len(미완), " · ".join("%s %d" % (k, sum(1 for x in 미완 if x[0] == k)) for k in 걸린))
    L = [머리,
         "  대상        %s · %s" % (os.path.basename(워크북), os.path.basename(가정경로)),
         "  재계산      %s (비관 · 기준 · 낙관, %.0f초)%s" % (방식, 계.get("초", 0),
                                                     " — 계산값을 마감본에 저장했다" if 방식 in ("엑셀", "libreoffice", "리브레") else " — 마감본에 계산값이 없다"),
         "  모델 점검    정합성 오류 %d건 · 완결성 미비 %d건 · 검토사항 %d건 (의견 기재 %d건 · 미결 %d건)"
         % (셈["정합성"], 셈["완결성"], 셈["검토 신호"], 셈["의견 기재"], 셈["검토사항"])
         + (" · 사람 판단 대기 %d건(마감 미완이 아니라 넘긴 몫이 센다 · 게이트 ⑤)" % len(사람대기) if 사람대기 else "")
         + ("(투자자 모드 — 카드 없는 줄은 레터 「평가의 한계」 에 싣는다)" if 모드 == "투자자" and 사람대기 else ""),
         "  도구 점검    " + " · ".join("%s %s" % (k, "N/A" if v[0] is None else ("OK" if v[0] == 0 else "Error")) for k, v in 도구.items()),
         "  주당가치     " + " · ".join("%s %s" % (시, "{:,.2f}".format(엔진값[시]["주당가치"])) for 시 in 시나리오목록)
         + " — 1번 시나리오별 결과 %d칸에 실었다" % n기입
         + (" · 18번에 「ADDER 가 정한 것」 %d줄" % n정한것 if n정한것 else ""),
         "  접은 줄      %d줄 (미사용 · 쓰지 않는 매출 구분 %d · 해당 없는 점검 %d) · 구획 번호 %d칸 · 주당 소수 %s"
         % (서식.get("접은 줄", 0), len(접을), len(해당없음), 서식.get("구획 번호", 0), 서식.get("주당 소수") or "아님(원 · 엔)"),
         "  가정 점검    판정에 넣지 않음(자체검사 — W7a)"]
    if 모드글:
        L.append("  모드        %s" % 모드글)
    for 갈래, 번호, 이름, 글 in 미완:
        L.append("  [%s] %s %s — %s" % (갈래, 번호, 이름, 글))
    for x in 사람대기:
        L.append("  [%s] %s %s: %s" % ("넘긴 몫 · 투자자 모드" if x["까닭"] == 투자자까닭 else "사람 판단 대기", x["번호"], x["이름"], x["글"]))
    L.append("  → %s" % 낼곳)
    짝 = 곁지도쓰기(지, 낼곳)
    if 짝:
        L.append("  곁 좌표 지도 %s" % 짝)
    with open(낼곳, "rb") as f:
        책해시 = _해시(f.read())
    영문본, 영문점검 = 영문본짓기(낼곳, 가정경로, 방식, L)        # 영문판: 한국어 마감본은 그대로 두고 곁에 영어 워크북을 짓는다
    결 = collections.OrderedDict([
        ("판정", 판정), ("일시", datetime.datetime.now().isoformat(timespec="seconds")),
        ("가정", {"경로": os.path.abspath(가정경로), "해시": _가정해시(가정), "값해시": __import__("가정해시").값(가정)}),   # 값해시 — 글 블록을 뺀 해시(게이트 ⑥)
        ("워크북", {"원본": os.path.abspath(워크북), "마감본": os.path.abspath(낼곳), "파일해시": 책해시}),
        ("재계산", {"방식": 방식, "초": 계.get("초"), "열기초": 계.get("열기초"), "계산초": 계.get("계산초"), "재계산초": 계.get("재계산초"),
                  "쪽초": 계.get("쪽초"), "쪽나눔": 계.get("쪽")}),
        ("엔진", 엔진값), ("도구점검", {k: {"판정": v[0], "글": v[1]} for k, v in 도구.items()}),
        ("모델점검", 점검결과), ("접은줄", {"미사용": 접을, "해당없음": 해당없음}),
        ("미완목록", [{"갈래": a, "번호": b, "이름": c, "글": d} for a, b, c, d in 미완]),
        ("사람대기목록", 사람대기),
        ("영문본", 영문본), ("영문점검", 영문점검),
        ("초", round(time.time() - 시작, 1))])
    return 결, L, (통과 if 판정 == "마감" else 발견)


def 영문본자리(낼곳):
    """영어 워크북의 자리: 한국어 마감본 곁 `<이름>_EN.xlsx`. 키트 도구(대조 · 레터 · 게이트)는 한국어 마감본을 그대로 읽는다."""
    머, 끝 = os.path.splitext(os.path.abspath(낼곳))
    return 머 + "_EN" + (끝 or ".xlsx")


def 영문본짓기(낼곳, 가정경로, 방식, L):
    """영문판(ADDER English Edition): 마감본을 `scripts/export_en_workbook.py` 로 미국 영어 워크북으로 옮겨 곁에 쓰고 그 점검을 싣는다.
    한국어 마감본 · 마감 기록의 파일해시는 바꾸지 않는다. ADDER_SKIP_EN_EXPORT=1 이면 짓지 않는다. → (영문본 경로 또는 None, 영문점검)"""
    if os.environ.get("ADDER_SKIP_EN_EXPORT") == "1":
        return None, collections.OrderedDict([("판정", "해당 없음"), ("까닭", "ADDER_SKIP_EN_EXPORT=1 (짓지 않음)")])
    영 = 영문본자리(낼곳)
    try:
        en_scripts = os.path.join(os.path.dirname(여기), "scripts")
        if not os.path.isfile(os.path.join(en_scripts, "export_en_workbook.py")):
            return None, collections.OrderedDict([("판정", "해당 없음"), ("까닭", "export_en_workbook.py 없음(한국어판 키트)")])
        if en_scripts not in sys.path:
            sys.path.insert(0, en_scripts)
        import export_en_workbook as _en_wb  # noqa: PLC0415
        정보 = _en_wb.convert_workbook(낼곳, 영, recalc=(방식 == "엑셀"), check=True, assumptions=가정경로)
        L.append("  영문 워크북  %s (%d칸 · 수식 %d칸 · 남은 한글 %d칸)" % (
            영, 정보["translated_cells"], 정보["translated_formulas"], 정보["remaining_korean_cells"]))
        점 = 영문점검기록(정보.get("self_check"))
        L.append("  영문 점검    %s (%s)" % (점["판정"], 점["까닭"]))
        for x in 점.get("보기") or []:
            L.append("    %s" % x)
        return 영, 점
    except Exception as e:  # noqa: BLE001
        L.append("  영문 워크북  경고 (%s)" % e)
        return None, collections.OrderedDict([("판정", "확인 못 함"), ("까닭", "영문 변환 오류: %s" % e)])


def 영문점검기록(res):
    """export_en_workbook 자체 점검 결과(dict)를 마감 기록 「영문점검」 꼴로.
    판정  통과 · 미통과(남은 한글 · 표와 다른 번역 · 이름 · 속성 한글 · 끊긴 링크 · 재계산 값 다름) ·
          확인 못 함(점검 결과 없음, 또는 다른 것은 깨끗한데 재계산 대조를 못 함)
    보기  걸린 칸 앞 12줄(영어. 칸 주소와 남은 글)"""
    if not isinstance(res, dict):
        return collections.OrderedDict([("판정", "확인 못 함"), ("까닭", "자체 점검 결과가 없다")])
    셈 = collections.OrderedDict([("남은한글", len(res.get("korean_cells") or [])), ("표와다른번역", len(res.get("mistranslated") or [])),
                                ("이름속성한글", len(res.get("korean_other") or [])), ("끊긴링크", len(res.get("broken_links") or []))])
    재 = res.get("recalc") or {}
    재글 = {"same": "같음", "different": "다름 %d칸" % (재.get("cells_differing") or 0)}.get(재.get("status"), "못 함(%s)" % 재.get("reason"))
    걸림 = any(셈.values()) or 재.get("status") == "different"
    판정 = "통과" if res.get("ok") else ("미통과" if 걸림 else "확인 못 함")
    까닭 = "남은 한글 %d칸 · 표와 다른 번역 %d칸 · 이름 · 속성 한글 %d · 끊긴 링크 %d · 재계산 대조 %s" % (
        셈["남은한글"], 셈["표와다른번역"], 셈["이름속성한글"], 셈["끊긴링크"], 재글)
    보기 = []
    if 판정 != "통과":
        for k in ("korean_cells", "mistranslated", "korean_other", "broken_links"):
            보기 += ["%s" % x for x in res.get(k) or []]
        보기 += ["%s" % x for x in 재.get("shown") or []]
        보기 = 보기[:12]
    return collections.OrderedDict([("판정", 판정), ("까닭", 까닭), ("셈", 셈), ("재계산", 재.get("status")), ("보기", 보기),
                                    ("결과", {k: res.get(k) for k in ("korean_cells", "mistranslated", "korean_other", "broken_links", "notes")})])


def _사유옮긴것(가정):
    """붓기가 옛 사유 칸에서 옮긴 의견의 점검 번호들 — 가정의 「검토의견」에 없어도 워크북에 의견이 있는 것이 맞다."""
    try:
        import 붓기                     # noqa: PLC0415
    except Exception:                                          # noqa: BLE001
        return set()
    return {붓기.사유점검.get(k) for k, v in (가정.get("사유") or {}).items() if v and ("%s" % v).strip() and 붓기.사유점검.get(k)}


def _도구이름(번호, 목록):
    for x in 목록.get("도구") or ():
        if x["id"] == 번호:
            return x["이름"]
    return {"총괄": "15번 총괄 칸"}.get(번호, 번호)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(allow_abbrev=False, description="부은 워크북을 마감한다(재계산 · 판정 · 도구 기입 · 서식 · 쪽 나눔)")
    ap.add_argument("워크북")
    ap.add_argument("가정")
    ap.add_argument("--낼", default=None)
    ap.add_argument("--출력", default=None)
    ap.add_argument("--지도", default=None)
    ap.add_argument("--재계산", default="자동", choices=("자동", "엑셀", "formulas"))
    ap.add_argument("--배포지문", default=None, help="배포 지문 파일(설치 없이 돌릴 때). 18번 「ADDER 가 정한 것」 의 모형 닫힘 확인이 쓴다")
    a = ap.parse_args()
    if a.배포지문:
        importlib.import_module("판단모형").명시받기(a.배포지문)
    try:
        결, L, rc = 마감(a.워크북, a.가정, 낼곳=a.낼, 지도곳=a.지도, 재계산=a.재계산)
    except 마감오류 as e:
        print("워크북 마감 — 입력오류\n  %s" % e)
        sys.exit(입력오류)
    글 = "\n".join(L)
    print(글)
    if a.출력:
        with io.open(a.출력, "w", encoding="utf-8") as f:
            f.write(글 + "\n")
        제이 = os.path.splitext(a.출력)[0] + ".json"
        # 마감본 칸은 마감 기록 곁에서 본 상대 경로로 적는다(사본 회차가 원 폴더 파일을 먼저 읽지 않게 · 해시 확인은 그대로)
        결적기 = copy.deepcopy(결)
        try:
            결적기["워크북"]["마감본"] = os.path.relpath(결["워크북"]["마감본"], os.path.dirname(os.path.abspath(제이)))
        except ValueError:                                 # 다른 드라이브(윈도)면 절대 경로 그대로
            pass
        with io.open(제이, "w", encoding="utf-8") as f:
            json.dump(결적기, f, ensure_ascii=False, indent=1, default=str)
        # 실행 기록: 입력(가정 · 원본 워크북) 해시와 결과(글 · JSON · 마감본) 해시. 게이트 ⑥ · 넘긴몫은 이 기록이 맞는 마감 기록만 받는다
        import 실행기록 as _기                                  # noqa: PLC0415
        with io.open(a.가정, encoding="utf-8") as f:
            _가 = json.load(f)
        _원 = a.워크북 if os.path.isfile(a.워크북) else None
        _기.남기기("워크북마감", [a.출력, 제이], _가, 입력={"원본해시": _기.파일해시(_원) if _원 else None},
                 요약={"판정": 결.get("판정"), "미완": len(결.get("미완목록") or []), "사람대기": len(결.get("사람대기목록") or []),
                     "마감본해시": (결.get("워크북") or {}).get("파일해시")},
                 곁없이=[(결.get("워크북") or {}).get("마감본")])
    sys.exit(rc)


if __name__ == "__main__":
    main()
