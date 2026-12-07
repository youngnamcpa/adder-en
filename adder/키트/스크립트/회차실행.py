# -*- coding: utf-8 -*-
"""회차실행 — 회사 폴더 하나에서 결정적 사슬(도구만 도는 단계)을 단계 이름으로 고르거나 차례로 돈다.

판단 구간(A2 보정 · 조사 갈래 · 가정 판단 · 요약 원고 · 검토 의견)은 사람 · 에이전트가 한다. 이 실행기는 그 사이를 잇는 도구 단계만
돌리고, 단계마다 무엇을 넣어 무엇이 나왔는지를 회사 폴더의 `진행판.json` 에 적는다. 이 실행기는 값을 정하지 않는다 — 키트 도구를 부를 뿐이다.

    python -X utf8 스크립트/회차실행.py                       # 기본 사슬을 차례로(끝난 단계는 건너뛴다)
    python -X utf8 스크립트/회차실행.py --단계 엔진,짓기,붓기   # 고른 단계만(사슬 차례로)
    python -X utf8 스크립트/회차실행.py --부터 마감 --까지 납품관문
    python -X utf8 스크립트/회차실행.py --다시 원천             # 판단 산출(A2 보정본 따위)을 알고 덮는다. 이 이름을 준 단계만(덮기 전에 .보존.json 으로 남긴다)
    python -X utf8 스크립트/회차실행.py --새로                  # 같은 입력이어도 다시 돈다(판단 산출은 여전히 덮지 않는다)
    python -X utf8 스크립트/회차실행.py --보기                  # 돌지 않고 무엇을 할지만
    python -X utf8 스크립트/회차실행.py 목록 | 상태
    python -X utf8 스크립트/회차실행.py 기록 --단계 가정 --토큰 120000 --호출 4 --초 900 --기록자 본선
    python -X utf8 스크립트/회차실행.py --기록 요약원고 --토큰 … --호출 … --초 … --기록자 …   # 같은 일(깃발 꼴)
    python -X utf8 스크립트/회차실행.py --꾸러미                # 꾸러미 내보내기 자리(미구현 — 종료 코드 3)
    python -X utf8 스크립트/회차실행.py --언어 둘다             # 한국어판과 영어판 워크북을 한 번에(기본 ko · en 은 영어판만)

결과물은 워크북이다(2026-11-30). 기본 사슬은 워크북 길이고 납품관문에서 끝난다. 레터는 내지 않는다.
  워크북 길   엔진 · 짓기 · 거친바퀴 · 결합 · 신호 · 모순앞 · 자체검사 · 요약글 · 붓기 · 마감 · 대조 · 모순장부 · 넘긴몫 ·
              (둘째 돌기) 요약글 · 붓기 · 마감 · 대조 · 요약검사 · 납품관문
  재료 먼저   워크북 14번 결합 구획 · 17번이 읽는 재료(결합민감도 · 변수카드 · 동인지도)와 0번 요약의 「한계」가 읽는 자체검사는 붓기 앞에 선다.
              갭해석 · 모델밖가치가 읽는 일봉 둘(레터_주가.csv · 레터_지수.csv. 파일 이름은 옛 회차와 맞춘 것이다)은 「주가」 · 「지수」 단계가 받는다.
              「주가」 는 `--종목` 이 있어야 해서 고를 때만 돈다(`--단계 주가,지수,신호`).
  첫 차례     A1(dart_fetch · sec_fetch, 몇 분)은 이 실행기 밖에서 본선이 먼저 끝낸다. 그 뒤에 갈래 B1 · C1 · D 를 던진다(6차 회차 1번).
              하네스가 한 응답의 도구 호출을 차례로 돌리고 Agent 호출이 갈래가 끝날 때까지 막으면, 같은 응답에 넣은 A1 은 갈래 뒤에 돈다.
              원천 · 동인원천을 고른 실행에서 A1 산출이 없으면 이 차례를 화면에 알린다.
  사이        원천 뒤에 「사이」(사이자본거래.py: (재무기준일, 평가기준일] 자본거래 공시)와 「사이채움」(공시채움 ⑦: 13번 131~135 ·
              관측.사이자본거래)이 돈다(미국시험 4회차 새 결함 1). 재무기준일 = 평가기준일이면 둘 다 해당없음이다. 사람이 「사람 확인」 ·
              「없음 확인」 으로 닫은 칸은 덮지 않는다. 키가 없거나 외부 호출이 막혀 사이 파일을 못 지으면 멈추지 않고 「사이 확인 못함」 을
              적고 발견으로 지나간다. 그때 자체검사 · 넘긴몫(`사이미실행`) · 납품관문이 막는다.
  투자능력    동인원천 뒤에 F 도구 판(`투자능력.py --공시만`, 외부 호출 없음)이 돈다(6차 회차 8번). F 갈래가 쓴 판이면 보호한다.
  재계산본    요약검사 뒤에 V 갈래가 읽을 재계산본(LibreOffice 로 다시 저장한 사본)을 `_회차실행/재계산/` 에 짓는다(6차 회차 15번).
              못 지으면 `재계산본.json` 에 상태 「없음」 을 적고 발견으로 끝낸다. 그때 V 는 워크북 값 판정을 하지 않는다.
  덤프        재계산본 뒤에 시트별 덤프를 `_raw/덤프/<번호>__<시트 이름>.txt` 로 한 번 뜨고 색인 `_raw/덤프/덤프.json` 을 둔다(7차 회차 27번).
              V1 · V2 · V4 는 이 덤프를 읽는다. 지난 덤프는 `_raw/덤프/_옛/<시각>/` 으로 옮긴다. 영어판은 `_raw/덤프/en/`.
  역산        기본 사슬에 있다. `--종가` 를 주면 거친바퀴 뒤에 돌고, 없으면 해당없음으로 적는다(5차 결함 28).
              `--종가` 는 가정 13번 99(평가기준일 종가) 기준일 열이 비었으면 돌기 전에 거기에도 넣는다(9차 결함 8). 다른 값이 있으면 덮지 않고 경보.
  둘째 돌기   넘긴 몫 장부는 마감 기록을 읽고 0번 요약의 「한계」는 넘긴 몫 장부를 읽는다. 그래서 넘긴몫 뒤에 요약글 · 붓기 · 마감 · 대조가
              한 번 더 선다. 요약 글이 첫 번과 같으면 「같은 입력」으로 건너뛴다. `--새로` · `--다시` 는 첫 번에만 듣는다.
  영어판      `--언어 en|둘다`. 영어 단계(영어짓기 · 영어요약글 · 영어붓기 · 영어마감 · 영어대조 · 영어요약검사)는 한국어 단계의 이름을
              별명으로 가진다(`--단계 붓기` 는 두 언어의 붓기를 고른다). 영어 원고(`_raw/요약원고.en.json`)가 없으면 영어 단계는 해당없음이다.
              영어판 파일: `짓기/<표기>_DCF.en.xlsx` · `짓기/en/`(스캐폴드 · 부음 · 마감 기록 · 붓기 보고) · `_raw/요약글.en.json` · `_raw/대조.en.txt`

인자 — 날짜는 박지 않는다. 평가기준일 T · 재무기준일 F · 결산월은 `--평가기준일` · `--재무기준일` · `--결산월` 이 먼저이고, 없으면 가정 파일
(`기준일.py` — 메타.평가기준일 · 메타.재무기준일(없으면 F = T) · 기간.결산월)에서 읽는다. 인자와 가정이 다르면 인자를 쓰고 경보한다.
관할은 `--국가 KR|US`(또는 `--미국`)가 먼저이고, 없으면 가정의 메타.표시통화(KRW → KR · USD → US), 그다음 `_raw/companyfacts.json` 유무.
가정 파일은 `--가정` 이 먼저이고, 없으면 폴더의 `가정_*.json` 하나(예시 · 템플릿은 뺀다). 여럿이면 `--가정` 을 묻는다.

규칙
  · 건너뛰기 — 같은 입력 해시로 끝난(통과 · 허용된 발견) 단계는 산출이 남아 있으면 다시 돌지 않는다. 입력 해시는 입력 파일 · 도구 파일 ·
    (도구 파일은 그 도구가 가져오는 모듈 · 꾸러미 폴더 · 이름을 적은 설정 JSON 까지 묶어 잰다) ·
    키트 판(`버전.json`) · 명령 인자를 묶는다. 가정 파일은 단계마다 「값」(엔진이 읽는 값만 — `가정해시.값`) 또는 「전체」로 잰다.
    `_raw/` 를 통째로 읽는 단계는 `_raw/` 맨 위 파일을 모두 재되, 이 단계와 뒤 단계가 쓰는 파일(선언 · 지난 실행에서 실측한 부산출)은 뺀다.
  · 멈춤 — 단계의 종료 코드가 허용 밖이면 그 자리에서 멈추고 그 코드를 돌려준다. 검사 도구의 「발견」(1)은 단계마다 허용을 정했다
    (자체검사 · 대조 · 넘긴 몫처럼 납품관문이 다시 보는 것). `--엄격` 이면 0 만 허용한다.
  · 덮기 금지 — 판단 산출(A2 보정본 · 동인 원천 · 매출 구분 판정 · 동인 진단)은 이 실행기가 지은 그대로가 아니면
    (기록이 없거나 해시가 바뀌었으면) 돌지 않고 「보호」로 적는다. 덮으려면 `--다시 <단계>` 를 준다. 가정 파일 · 영어 요약 원고는
    어느 단계의 산출도 아니다(시작할 때 점검한다).
    보호할 때 그 산출이 지금 도구 지문과 다른 판으로 만들어졌거나 판을 모르면 경보를 세운다. 판은 산출 파일 안의 판 표지
    (`회차실행판`: 보호 단계를 돌 때 이 실행기가 찍는다)로 보고, 표지가 없는 옛 산출만 진행판에 적힌 지은 때의 `도구지문` 으로 본다(판정 7회차 H7-6).
    보호 판정에 싣고, 돌기 끝 요약과 납품관문이 그 경보를 다시 보인다(판정 6회차 E6-1). 사람 확정판(「상태」 가 초안이 아님)은 덮으라고 이르지 않는다.
    `--다시 <단계>` 는 덮기 전에 지금 산출을 `<이름>.<옛 지문 또는 시각>.보존.json` 으로 남기고 `_회차실행/보존.json` 에
    [{단계, 원래, 보존}] 로 싣는다. 되살리려면 보존 파일을 원래 이름으로 되돌린다(판정 7회차 O7-2 · K7-2).
    사람 확정판(「상태」 가 초안이 아님)은 `--다시` 로도 덮지 않는다. 도구가 도는 동안 비켜 두었다 되돌리고, 새 산출은 `<이름>.새판.json` 으로 내어
    맞대 보라는 경보를 보호 판정에 싣는다.
  · 잠금 — 엑셀 · 워크북 파일을 쓰는 단계(짓기 · 붓기 · 마감 · 대조)는 기계 하나에서 한 번에 하나만 돈다(잠금 파일 — `DCF_회차잠금` 폴더 ·
    없으면 공용 캐시 · 없으면 사용자 임시 폴더). 같은 회사 폴더에서 실행기 둘이 함께 돌지 않는다.
  · 생성기 판 — 짓기를 고르면 먼저 생성기를 본다(`생성기점검`). 생성기 폴더의 표지 `_본체판.json`(본체에서 갈아 끼운 도구가 남김)의
    본체와 코드 지문이 다르거나, 생성기와 키트가 이 가정에서 낸 구조 지문이 다르면 경보한다(짓기가 rc 1 로 멈출 자리를 미리 알린다).
  · 판단 구간 계측 —`진행판.json` 의 `판단구간[]` 에 단계 · 토큰 · 호출 · 초 · 기록자를 바깥(본선 · 워크플로)이 `기록` 으로 적는다.

종료 코드 — 0 통과 · 1 발견(허용 밖) · 2 입력 오류 · 3 미구현. 멈춘 단계의 종료 코드를 그대로 돌려준다.
회사 · 업종 이름은 이 도구에 없다(범용).
"""
from __future__ import annotations

import argparse
import datetime
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import unicodedata
import sys
import tempfile
import time

try:
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)   # 1.1.10 — 줄마다 내보낸다(백그라운드 로그가 버퍼에 쌓여 사슬이 멈춘 듯 보였다)
    sys.stderr.reconfigure(encoding="utf-8", line_buffering=True)
except Exception:                                    # noqa: BLE001
    pass

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

형식 = "회차실행 진행판 1"
판이름 = "진행판.json"
작업곳 = "_회차실행"
통과, 발견, 입력오류, 미구현 = 0, 1, 2, 3
끝난상태 = ("통과", "발견")
이력상한 = 500
잠금파일 = "ADDER_엑셀.lock"


# ══════════════════════════════════════════════════════════ 작은 도구

def _지금():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def _쓰기(p, d):
    """JSON 을 임시 파일에 쓴 뒤 바꿔 넣는다(반쯤 쓴 파일이 남지 않게)."""
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    t = p + ".쓰는중"
    with io.open(t, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1, default=str)
    os.replace(t, p)


def _읽기(p, 기본=None):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return 기본


def _sha(b):
    return hashlib.sha256(b).hexdigest()


_해시기억 = {}


def 파일해시(p):
    """파일 sha256(없으면 None). 폴더면 그 안 파일(상대 경로 · 해시)의 해시. 같은 실행 안에서는 (크기 · 시각)이 같으면 다시 재지 않는다."""
    if os.path.isdir(p):
        줄 = []
        for 뿌리, _d, fs in os.walk(p):
            for f in sorted(fs):
                q = os.path.join(뿌리, f)
                줄.append("%s=%s" % (os.path.relpath(q, p).replace("\\", "/"), 파일해시(q)))
        return _sha("\n".join(sorted(줄)).encode("utf-8"))
    try:
        st = os.stat(p)
    except OSError:
        return None
    열쇠 = (os.path.abspath(p), st.st_size, st.st_mtime_ns)
    if 열쇠 in _해시기억:
        return _해시기억[열쇠]
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for 조각 in iter(lambda: f.read(1 << 20), b""):
            h.update(조각)
    _해시기억[열쇠] = h.hexdigest()
    return _해시기억[열쇠]


_도구지문기억 = {}
_가져옴꼴 = re.compile(r"^[ \t]*(?:from[ \t]+(\w+)|import[ \t]+(\w+(?:[ \t]*,[ \t]*\w+)*))|import_module\(\s*[\"'](\w+)", re.M)
_json이름꼴 = re.compile(r"(?<![\w.])(\w+\.json)(?!\w)")
_py이름꼴 = re.compile(r"(?<![\w.])(\w+\.py)(?!\w)")


def 도구지문(곳, 첫):
    """단계 도구의 코드 지문(대한유화 오픈 판정 C). 도구 파일 하나가 아니라 그 도구가 읽는 도구 폴더의 파일 묶음을 잰다.
    묶음은 도구 파일에서 시작해 가져오는 모듈(`import` · `from` · `import_module("…")`), 꾸러미 폴더(예: `엔진/`)의 모든 .py,
    .py 글에 이름이 적힌 같은 폴더의 .json(설정 파일 · 재기만 한다)을 차례로 따라간다. 도구 파일 자신이 이름을 적은 .json 에 이름이 적힌
    .py(예: 신호돌리기가 부르는 `신호단계.json` 의 도구)는 그 도구가 따로 돌리는 도구로 보고 따라간다. .py 글에 적힌 .py 이름(안내 글)은 따라가지 않는다.
    엔진 폴더의 계산 파일만 바뀌어도 엔진 단계가 「같은 입력」 으로 건너뛰지 않게 한다. 도구 파일이 없으면 None."""
    열쇠 = (os.path.abspath(곳), 첫)
    if 열쇠 in _도구지문기억:
        return _도구지문기억[열쇠]
    if not os.path.isfile(os.path.join(곳, 첫)):
        return None
    본, 할 = {}, [첫]
    try:
        첫글 = io.open(os.path.join(곳, 첫), encoding="utf-8", errors="ignore").read()
    except OSError:
        첫글 = ""
    for j in _json이름꼴.findall(첫글):
        try:
            할 += [x for x in _py이름꼴.findall(io.open(os.path.join(곳, j), encoding="utf-8", errors="ignore").read()) if os.path.isfile(os.path.join(곳, x))]
        except OSError:
            pass
    while 할:
        n = unicodedata.normalize("NFC", 할.pop())          # 디스크의 한글 이름은 NFD 일 수 있다(같은 파일을 두 번 세지 않게)
        q = os.path.join(곳, n)
        if n in 본 or not os.path.isfile(q):
            continue
        본[n] = 파일해시(q)
        try:
            글 = io.open(q, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        이름들 = []
        for m in _가져옴꼴.finditer(글):
            이름들 += [x.strip() for x in (m.group(1) or m.group(2) or m.group(3) or "").split(",") if x.strip()]
        for x in 이름들:
            if os.path.isfile(os.path.join(곳, x + ".py")):
                할.append(x + ".py")
            elif os.path.isfile(os.path.join(곳, x, "__init__.py")):
                for 뿌리, 폴더들, 파일들 in os.walk(os.path.join(곳, x)):
                    폴더들[:] = [d for d in 폴더들 if d != "__pycache__"]
                    할 += [os.path.relpath(os.path.join(뿌리, f), 곳).replace("\\", "/") for f in 파일들 if f.endswith(".py")]
        if n.endswith(".py"):
            할 += [x for x in _json이름꼴.findall(글) if os.path.isfile(os.path.join(곳, x))]
    h = _sha("\n".join("%s=%s" % (k, 본[k]) for k in sorted(본)).encode("utf-8"))
    _도구지문기억[열쇠] = h
    return h


def 가정해시(p, 모드):
    """가정 파일 해시 — 「값」 은 엔진이 읽지 않는 글 블록을 뺀 해시(`가정해시.값`), 「전체」 는 파일 전부."""
    g = _읽기(p)
    if g is None:
        return 파일해시(p)
    if 모드 in ("값", "값검토"):
        try:
            import 가정해시 as _가                                     # noqa: PLC0415
            h = "값:" + _가.값(g)
            if 모드 == "값검토":                                       # 1.1.4(P-08) — 붓기 · 마감은 검토의견을 15번에 싣는다: 의견만 고쳐도 다시 돈다
                h += "|검토:" + _sha(json.dumps(g.get("검토의견"), sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
            return h
        except ImportError:                                            # 옛 키트 사본 — 값 해시가 없으면 전체로(더 자주 돌 뿐 틀리지 않는다)
            pass
    return "전체:" + _sha(json.dumps(g, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def 끝줄(글):
    줄 = [x for x in 글.splitlines() if x.strip()]
    return (줄[-1].strip() if 줄 else "")[:220]


def 안전이름(s):
    return re.sub(r'[\\/:*?"<>|\s]+', "_", ("%s" % s).strip()) or "회사"


# ══════════════════════════════════════════════════════════ 잠금

class 잠금시간초과(Exception):
    pass


class 잠금:
    """파일 잠금 — 운영체제의 바이트 잠금이라 잡은 프로세스가 죽으면 저절로 풀린다(낡은 잠금 파일을 지울 일이 없다).
    잡은 쪽의 설명은 곁의 `.누구` 파일에 적는다(기다리는 쪽이 누구를 기다리는지 알린다)."""

    def __init__(self, 경로, 대기초=3600.0, 누구="", 쉼=0.25):
        self.경로, self.대기초, self.누구, self.쉼 = 경로, float(대기초), 누구, 쉼
        self.fd = None

    def _잡기(self):
        if os.name == "nt":
            import msvcrt                                               # noqa: PLC0415
            os.lseek(self.fd, 0, 0)
            msvcrt.locking(self.fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl                                                # noqa: PLC0415
            fcntl.flock(self.fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _풀기(self):
        if os.name == "nt":
            import msvcrt                                               # noqa: PLC0415
            os.lseek(self.fd, 0, 0)
            msvcrt.locking(self.fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl                                                # noqa: PLC0415
            fcntl.flock(self.fd, fcntl.LOCK_UN)

    def __enter__(self):
        os.makedirs(os.path.dirname(os.path.abspath(self.경로)), exist_ok=True)
        self.fd = os.open(self.경로, os.O_RDWR | os.O_CREAT)
        끝 = time.time() + self.대기초
        알림 = False
        while True:
            try:
                self._잡기()
                break
            except OSError:
                if time.time() >= 끝:
                    os.close(self.fd)
                    self.fd = None
                    raise 잠금시간초과("%s — %.0f초 기다렸다(잡은 쪽: %s)" % (self.경로, self.대기초, self.잡은쪽()))
                if not 알림 and self.대기초 > 1:
                    print("  잠금 기다림 — %s" % self.잡은쪽(), flush=True)
                    알림 = True
                time.sleep(self.쉼)
        try:
            with io.open(self.경로 + ".누구", "w", encoding="utf-8") as f:
                f.write("%s · pid %d · %s" % (self.누구, os.getpid(), _지금()))
        except OSError:
            pass
        return self

    def 잡은쪽(self):
        try:
            return io.open(self.경로 + ".누구", encoding="utf-8").read().strip() or "?"
        except OSError:
            return "?"

    def __exit__(self, *e):
        if self.fd is not None:
            try:
                self._풀기()
            except OSError:
                pass
            os.close(self.fd)
            self.fd = None
        return False


def 엑셀잠금곳(지정=None):
    """엑셀 잠금 파일 — 지정 > 환경변수 DCF_회차잠금(폴더) > 공용 캐시(DCF_공용캐시 · DCF_SHARED_CACHE · 있으면 ~/.dcf캐시) > 사용자 임시 폴더."""
    for d in (지정, os.environ.get("DCF_회차잠금"), os.environ.get("DCF_공용캐시"), os.environ.get("DCF_SHARED_CACHE")):
        if d:
            return os.path.join(d, 잠금파일)
    집 = os.path.join(os.path.expanduser("~"), ".dcf캐시")
    if os.path.isdir(집):
        return os.path.join(집, 잠금파일)
    return os.path.join(tempfile.gettempdir(), 잠금파일)


# ══════════════════════════════════════════════════════════ 판(이 회차의 맥락)

class 판:
    """회사 폴더 하나의 맥락 — 경로 · 관할 · 날짜 둘 · 결산월 · 표기 · 옵션."""

    def __init__(self, 폴더, 가정=None, 국가=None, 평가기준일=None, 재무기준일=None, 결산월=None, 표기=None, 종목=None, 종가=None,
                 해수=None, 도구=None, 기록=None, **옵션):
        """기록: 진행판의 회사 칸(dict). 판정 8회차 J8-3. 인자와 가정에서 못 얻은 칸만 이 기록으로 채운다(`기록에서` 에 무엇을 읽었는지 남긴다)."""
        self.폴더 = os.path.abspath(폴더)
        self.도구 = os.path.abspath(도구) if 도구 else os.path.join(self.폴더, "스크립트")
        self.경보 = []
        기록 = 기록 if isinstance(기록, dict) else {}
        self.기록에서 = []
        self.가정 = 가정찾기(self.폴더, 가정, 기록.get("가정"))
        if not 가정 and self.가정 and self.가정 == 기록.get("가정"):
            self.기록에서.append("가정 %s" % self.가정)
        self.가정자료 = _읽기(self.상(self.가정), {}) if self.가정 else {}
        메타 = self.가정자료.get("메타") if isinstance(self.가정자료.get("메타"), dict) else {}
        기간 = self.가정자료.get("기간") if isinstance(self.가정자료.get("기간"), dict) else {}
        self.국가 = (국가 or "").upper() or None
        if not self.국가:
            통화 = (메타.get("표시통화") or "").upper()
            self.국가 = {"KRW": "KR", "USD": "US"}.get(통화)
        if not self.국가 and os.path.isfile(self.상("_raw/companyfacts.json")):
            self.국가 = "US"
        if not self.국가 and 기록.get("국가") in ("KR", "US"):
            self.국가 = 기록["국가"]
            self.기록에서.append("국가 %s" % self.국가)
        gT = gF = None
        if self.가정자료:
            try:
                import 기준일 as _기                                    # noqa: PLC0415 — 날짜의 정본
                gT = _기.평가기준일(self.가정자료).isoformat()
                gF = _기.재무기준일(self.가정자료).isoformat()
            except ImportError:                                        # 날짜 둘 이전의 옛 키트 사본 — 메타 두 칸을 그대로(F 가 없으면 F = T)
                gT = 메타.get("평가기준일") or None
                gF = 메타.get("재무기준일") or gT
                self.경보.append("기준일.py 가 없는 옛 키트다 — 메타의 날짜 칸을 그대로 읽었다")
            except Exception:                                          # noqa: BLE001
                gT = gF = None
        self.T = 평가기준일 or gT
        if not self.T and 기록.get("평가기준일"):
            self.T = 기록["평가기준일"]
            self.기록에서.append("평가기준일 %s" % self.T)
        self.F = 재무기준일 or gF or 기록.get("재무기준일") or self.T
        if not (재무기준일 or gF) and 기록.get("재무기준일"):
            self.기록에서.append("재무기준일 %s" % self.F)
        for 이름, 인, 가 in (("평가기준일", 평가기준일, gT), ("재무기준일", 재무기준일, gF)):
            if 인 and 가 and 인 != 가:
                self.경보.append("--%s %s 이(가) 가정의 %s 와 다르다 — 인자를 쓴다" % (이름, 인, 가))
        g결산 = 기간.get("결산월")
        self.결산월 = int(결산월) if 결산월 else (int(g결산) if g결산 else None)
        if self.결산월 is None and 기록.get("결산월"):
            self.결산월 = int(기록["결산월"])
            self.기록에서.append("결산월 %s" % self.결산월)
        if 결산월 and g결산 and int(결산월) != int(g결산):
            self.경보.append("--결산월 %s 이(가) 가정의 기간.결산월 %s 와 다르다 — 인자를 쓴다" % (결산월, g결산))
        self.해수 = int(해수) if 해수 else (int(기간["실적연도수"]) if 기간.get("실적연도수") else None)
        self.표기 = 안전이름(표기 or 메타.get("회사명") or 기록.get("표기") or os.path.basename(self.폴더))
        self.금액단위 = 메타.get("금액단위")
        self.종목 = 종목 or 기록.get("종목")
        if not 종목 and self.종목:
            self.기록에서.append("종목 %s" % self.종목)
        self.종가 = 종가
        self.종가출처 = "인자" if 종가 is not None else None              # 판정 9회차. 회사 칸에 함께 적는다(역산 명령에서 읽은 값을 가린다)
        self.역산에서 = []
        if 종가 is None and isinstance(기록.get("종가"), (int, float)) and not isinstance(기록.get("종가"), bool):
            self.종가 = float(기록["종가"])
            self.종가출처 = 기록.get("종가출처")
            if self.종가출처 == 역산출처:
                self.역산에서.append("종가 %s" % 기록["종가"])
            else:
                self.기록에서.append("종가 %s%s" % (기록["종가"], " (지난 역산 명령의 --주가 와 같음)" if 기록.get("_역산같음") else ""))
        if not 옵션.get("언어") and 기록.get("언어") in ("ko", "en", "둘다"):  # 판정 9회차 S9-4 · H9-2. 지난 실행의 --언어 를 잇는다
            옵션["언어"] = 기록["언어"]
            self.기록에서.append("언어 %s" % 기록["언어"])
        self.언어고름 = None
        if not 옵션.get("언어") and 기록.get("언어") is None:          # 판정 10회차 O10-3. 언어 기록이 없으면(키트 갱신 뒤 첫 실행) 지난 영어판 산출로 고른다
            영 = self.자리("en")
            있는 = [p for p in (영["마감"], 영["워크북"]) if self.있나(p)]
            if 있는:
                옵션["언어"] = "둘다"
                self.언어고름 = "언어 둘다(진행판에 언어 기록이 없어 지난 영어판 산출 %s 이 있는 것으로 고름. 한국어판만이면 --언어 ko)" % " · ".join(있는)
        self.옵션 = 옵션
        self.원가줄, self.원가줄출처 = 원가줄인자(self, 기록)           # 판정 11회차 H11-2. 손으로 준 동인원천 --원가줄 을 잇는다
        if self.원가줄출처 == "기록":
            self.기록에서.append("원가줄 %s" % self.원가줄)

    def 상(self, p):
        return p if os.path.isabs(p) else os.path.join(self.폴더, p)

    def 있나(self, p):
        return os.path.exists(self.상(p))

    @property
    def 워크북(self):
        return "짓기/%s_DCF.xlsx" % self.표기

    @property
    def 언어들(self):
        """이 실행이 짓는 워크북의 언어(`--언어` ko · en · 둘다. 기본 ko)."""
        return {"en": ("en",), "둘다": ("ko", "en")}.get(self.옵션.get("언어") or "ko", ("ko",))

    def 자리(self, 언어="ko"):
        """그 언어 워크북의 파일 자리(납품관문.판자리 와 같다). 한국어판의 이름과 자리는 종전 그대로이고 영어판은 겹치지 않는 이름을 쓴다."""
        영 = 언어 == "en"
        곳 = "짓기/en" if 영 else "짓기"
        꼬 = ".en" if 영 else ""
        return {"곳": 곳, "틀": 곳 + "/DCF_워크북_스캐폴드.xlsx", "지도": 곳 + "/DCF_워크북_좌표지도.json", "부음": 곳 + "/부음.xlsx",
                "보고": 곳 + "/붓기보고.txt", "워크북": "짓기/%s_DCF%s.xlsx" % (self.표기, 꼬), "마감": 곳 + "/워크북마감.json",
                "마감글": 곳 + "/워크북마감.txt", "대조": "_raw/대조%s.txt" % 꼬, "요약글": "_raw/요약글%s.json" % 꼬}

    def 키트판(self):
        v = _읽기(os.path.join(self.폴더, "버전.json")) or _읽기(os.path.join(os.path.dirname(self.도구), "버전.json")) or {}
        return {k: v[k] for k in sorted(v) if not k.startswith("_")}


def 가정찾기(폴더, 지정=None, 기록=None):
    """가정 파일(폴더 상대). 지정이 먼저, 그다음 진행판 회사 칸에 적힌 가정(파일이 있을 때), 없으면 `가정_*.json` 하나
    (예시 · 템플릿 · 스키마는 뺀다), 그것도 없으면 `가정.json`(판정 8회차 J8-3). `가정_*.json` 이 여럿이면 입력 오류."""
    if 지정:
        return os.path.relpath(os.path.abspath(지정), 폴더) if os.path.isabs(지정) else 지정
    if 기록 and os.path.isfile(os.path.join(폴더, 기록)):
        return 기록
    후보 = [os.path.basename(p) for p in glob.glob(os.path.join(폴더, "가정_*.json"))
          if not re.match(r"가정_(예시|템플릿|스키마)", os.path.basename(p))]
    if len(후보) > 1:
        raise 입력문제("가정 파일이 여럿이다(%s) — --가정 으로 하나를 고른다" % " · ".join(sorted(후보)))
    if 후보:
        return 후보[0]
    return "가정.json" if os.path.isfile(os.path.join(폴더, "가정.json")) else None


def 진행판회사(폴더):
    """판정 8회차 J8-3. 회사 폴더 진행판의 회사 칸(인자 없이 돌 때 기본값). 종가가 없으면 마지막 역산 기록의 `--주가` 를 읽는다."""
    d = _읽기(os.path.join(폴더, 판이름))
    if not isinstance(d, dict):
        return {}
    회 = dict(d.get("회사") or {}) if isinstance(d.get("회사"), dict) else {}
    명 = (((d.get("단계") or {}).get("역산") or {}).get("명령") or []) if isinstance(d.get("단계"), dict) else []
    역값 = None
    if isinstance(명, list) and "--주가" in 명 and 명.index("--주가") + 1 < len(명):
        try:
            역값 = float(명[명.index("--주가") + 1])
        except (TypeError, ValueError):
            pass
    if 회.get("종가") is None and 역값 is not None:
        회["종가"], 회["종가출처"] = 역값, 역산출처                  # 판정 9회차. 화면에 「지난 역산 명령에서 읽음」 으로 적는다
    elif 회.get("종가출처") is None and 역값 is not None and 회.get("종가") == 역값:
        회["_역산같음"] = True                                        # 출처를 적기 전의 옛 회사 칸. 어느 쪽에서 왔는지 모르니 같다는 것만 적는다
    return 회


역산출처 = "지난 역산 명령"     # 진행판 회사 칸 「종가출처」. 종가를 역산 단계 명령의 --주가 에서 읽었다
동인원천산출 = "_raw/동인원천.json"


def _원가줄차(가정, 구):
    """판정 11회차 H11-2. 동인원천 산출 `구조.원가줄` 의 대응이 `--원가줄` 없이 가정만으로 낼 대응(`동인원천.구조읽기` 와 같은 규칙)과
    다르면 그 대응을 다시 낼 `--원가줄` 글, 같으면 "", 읽을 수 없는 꼴이면 None. 가정에 원가줄이 있으면 가정의 공시 줄만 본다
    (옛 판 산출에 남은 잔여 줄 · 가정에서 뺀 줄을 되살리지 않는다)."""
    g = (가정 or {}).get("구조") or {}
    줄 = [x for x in (g.get("원가줄") or []) if isinstance(x, dict) and x.get("번호") is not None
         and x.get("실적", "공시") == "공시" and x.get("옛식", "아니오") != "예"]
    try:
        if 줄:
            기본 = {int(x["번호"]): (x["_대응"] if x.get("_대응") in ("나머지", "성격") else ("나머지" if len(줄) == 1 else "성격")) for x in 줄}
            이름 = {int(x["번호"]): (x.get("이름") or "").strip() for x in 줄}
        else:
            기본, 이름 = ({5: "성격", 6: "성격", 7: "나머지"} if 구.get("단일표시") else {1: "나머지"}), {}
        산 = {int(x["번호"]): (x.get("대응"), (x.get("이름") or "").strip()) for x in 구["원가줄"]}
    except (KeyError, TypeError, ValueError):
        return None
    if 줄:                                                             # 가정에 없는 줄(잔여로 둔 줄 · 뺀 줄)은 잇지 않는다. 가정이 줄을 정한다
        산 = {n: v for n, v in 산.items() if n in 기본}
    if not 산 or any(v[0] not in ("성격", "나머지") for v in 산.values()):
        return None
    if set(산) == set(기본) and all(산[k][0] == 기본[k] for k in 산):
        return ""
    조각 = []
    for k in sorted(산):
        대, 붙은이름 = 산[k]
        if 대 == "성격" and not 이름.get(k) and 붙은이름 and not re.fullmatch(r"원가 줄 \d+", 붙은이름):
            조각.append("%d=%s" % (k, ",".join(c.strip() for c in 붙은이름.split("+") if c.strip())))   # 이름 목록 꼴(「5=운반비」)
        else:
            조각.append("%d=%s" % (k, 대))
    return ";".join(조각)


def 원가줄인자(판, 기록):
    """판정 11회차 H11-2. 동인원천을 다시 돌릴 때 넘길 `--원가줄` 글과 출처(산출 · 기록). 낸다: (글 | "" | None, 출처 | None).
    사람이 처방대로 `동인원천.py --원가줄 "…"` 를 손으로 돌린 산출을 `--다시 동인원천` 이 기본 대응으로 되돌리지 않게 한다.
    산출 `구조.원가줄` 이 먼저다(가정만으로 낼 대응과 같으면 "": 넘길 것 없음). 산출이 없으면 진행판 회사 칸 `원가줄` 을 쓴다."""
    산 = _읽기(판.상(동인원천산출)) if 판.있나(동인원천산출) else None
    구 = 산.get("구조") if isinstance(산, dict) else None
    if isinstance(구, dict) and isinstance(구.get("원가줄"), list):
        x = _원가줄차(판.가정자료, 구)
        if x is not None:
            return x, ("산출" if x else None)
    x = (기록 or {}).get("원가줄")
    return (x, "기록") if isinstance(x, str) and x else (None, None)


class 입력문제(Exception):
    pass


# ══════════════════════════════════════════════════════════ 단계

class 단계:
    """단계 하나의 선언.

    명령(판) → [도구 파일 이름, 인자 …](도구 폴더 상대) | None        내부(판, 쓰기) → rc  — 명령 대신 실행기 안에서 하는 일
    입력(판) → [(경로, 모드, 필수)]  모드: 파일 · 값 · 전체(가정 파일)   산출 · 보호 · 부산출(판) → [경로]
    해당(판) → None | 까닭(해당없음)   다시필요(판) → None | 까닭(--다시 를 줘야 돈다)   보호표지(판, 경로) → 까닭 | None
    보호어긋남(판, 경로): 까닭 | None. 보호할 산출이 가정과 어긋나면 보호하지 않고 멈춘다(--다시 를 이른다)
    앞(판) — 돌기 직전(지난 산출 치우기)   뒤(판, rc, 쓰기) → rc — 돈 뒤(짝 파일 · 요건 대조)
    """

    def __init__(self, 이름, 설명, 명령=None, 내부=None, 입력=None, 산출=None, 보호=None, 부산출=None, 허용=(0,), 엑셀=False,
                 raw전체=False, 해당=None, 다시필요=None, 보호표지=None, 앞=None, 뒤=None, 기본=True, 별명=(), 보호어긋남=None, 끝줄=None,
                 시험출력=None, 시험뺄=()):
        self.이름, self.설명 = 이름, 설명
        # 판정 11회차 H11-2. 명령에 출력 이름 자리가 없는 도구의 새 판 시험: 시험출력(출력 깃발)을 덧붙여 시험 이름으로 낸다.
        # 시험뺄: 돌 때마다 바뀌는 칸(걸린 시간)의 경로(칸 이름 튜플). 맞대기 전에 양쪽에서 뺀다
        self.시험출력, self.시험뺄 = 시험출력, tuple(시험뺄)
        self._끝줄 = 끝줄                                              # (판, 로그 글) 을 받아 끝줄 글 | None 을 낸다. 없으면 로그 마지막 줄
        self._명령, self._내부 = 명령, 내부
        self._입력 = 입력 or (lambda 판: [])
        self._산출 = 산출 or (lambda 판: [])
        self._보호 = 보호 or (lambda 판: [])
        self.보호선언 = 보호 is not None                                # 판정 7회차 H7-6. 보호 단계 산출에는 판 표지를 찍는다
        self._부산출 = 부산출 or (lambda 판: [])
        self.허용 = tuple(허용)
        self.엑셀, self.raw전체, self.기본, self.별명 = 엑셀, raw전체, 기본, tuple(별명)
        self._해당, self._다시필요, self._보호표지 = 해당, 다시필요, 보호표지
        self._보호어긋남 = 보호어긋남
        self._앞, self._뒤 = 앞, 뒤

    def 명령(self, 판):
        return self._명령(판) if self._명령 else None

    def 입력(self, 판):
        return list(self._입력(판))

    def 산출(self, 판):
        return list(self._산출(판))

    def 보호(self, 판):
        return list(self._보호(판))

    def 부산출(self, 판):
        return list(self._부산출(판))

    def 해당(self, 판):
        return self._해당(판) if self._해당 else None

    def 다시필요(self, 판):
        return self._다시필요(판) if self._다시필요 else None

    def 보호표지(self, 판, p):
        return self._보호표지(판, p) if self._보호표지 else None

    def 보호어긋남(self, 판, p):
        return self._보호어긋남(판, p) if self._보호어긋남 else None

    def 끝줄글(self, 판, 글):
        try:
            x = self._끝줄(판, 글) if self._끝줄 else None
        except Exception:                                              # noqa: BLE001, 끝줄을 못 지으면 로그 마지막 줄
            x = None
        return (x or 끝줄(글))[:220]


def _가(판, 모드="전체"):
    return [(판.가정, 모드, True)] if 판.가정 else [("가정 파일", 모드, True)]


def _자체검사입력(판):
    """5차 회차 22번. 자체검사의 입력 지문. 가정 파일 전부(검토의견 칸이 든다 · 「전체」)에 더해, 자체검사가 읽는데 뒤 단계(모순장부)가 다시 써서
    `_raw/*` 해시에서 빠지는 판단 파일을 따로 잰다. 사람이 장부의 상태 · 처리나 검토 의견만 고친 뒤에도 자체검사가 「같은 입력」 으로 건너뛰지 않게."""
    return _가(판) + [("_raw/모순장부.json", "파일", False)]


A2사람칸 = ("갈래", "보정", "보정_주의닫음", "확인불가")   # 판정 8회차 O8-3. 원천 도구(dart · sec · tw 원천)가 쓰지 않고 A2 갈래만 쓰는 칸


def _A2보정표지(판, p):
    """판정 8회차 O8-3. A2 표지는 갈래만 쓰는 사람 칸(A2사람칸)이 있을 때만. 「원천근거」 는 도구 산출에도 늘 있어 표지로 보지 않는다."""
    d = _읽기(판.상(p))
    if isinstance(d, dict) and any(k in d for k in A2사람칸):
        찬 = [k for k in A2사람칸 if k in d and not _빈값(d[k])]           # 판정 9회차 S9-5. 빈 칸(「보정 0」)은 표지 글에 세지 않는다
        return "A2 보정본(%s)" % ("%s 칸" % " · ".join(찬) if 찬 else "사람 칸은 있으나 모두 빔")
    if 판.있나("_raw/도구원본/원천_조립.json") and not (isinstance(d, dict) and isinstance(d.get(판표지키), dict)):
        # 이 실행기가 판 표지를 찍어 지은 도구 산출이면 도구원본 폴더가 남아 있어도 보정본이 아니다(고쳤으면 「지은 뒤 고쳐졌다」 로 막는다)
        return "도구 원본을 `_raw/도구원본/` 으로 옮긴 보정본"
    return None


def _넘긴몫끝줄(판, _글):
    """판정 9회차 K9-3. 넘긴몫 단계의 끝줄은 로그 마지막 줄이 아니라 `_raw/넘긴몫.json` 「먼저볼것」 1번이다. 없으면 None(로그 마지막 줄)."""
    d = _읽기(판.상("_raw/넘긴몫.json"))
    먼 = d.get("먼저볼것") if isinstance(d, dict) else None
    x = 먼[0] if isinstance(먼, list) and 먼 and isinstance(먼[0], dict) else None
    if not x:
        return None
    머 = " · ".join("%s" % v for v in (x.get("묶음"), x.get("무게까닭")) if v)
    요 = d.get("요약") if isinstance(d.get("요약"), dict) else {}
    앞 = ("미결 %s · " % 요["미결"]) if 요.get("미결") is not None else ""
    return 앞 + "먼저 볼 것 1번%s%s: %s" % ((" [%s]" % x["키"]) if x.get("키") else "", (" %s" % 머) if 머 else "", ("%s" % (x.get("글") or "")).strip())


def _신호앞기억(판):
    """판정 9회차 D9-4. 「신호」 단계(뒤 · 끝)가 돌기 직전, 지금 `_raw/신호돌리기.json` 의 앞 단계 줄을 기억한다.
    신호돌리기는 지난 요약의 앞 줄을 이월하지만 요약의 가정 경로가 지금과 다르면(옮겨 온 회차 폴더) 잇지 않는다.
    그때 신호앞이 「같은 입력」 으로 건너뛰면 앞 줄이 빠져 기법재료가 「산출 없음」 을 낸다."""
    d = _읽기(판.상("_raw/신호돌리기.json"))
    줄 = [x for x in (d.get("도구") or []) if isinstance(x, dict) and x.get("단계") == "앞"] if isinstance(d, dict) else []
    판.신호앞줄 = (d.get("가정"), d.get("만든날"), 줄) if 줄 else None


def _신호앞잇기(판, rc, 쓰기):
    """판정 9회차 D9-4. 「신호」 단계가 낸 요약에 앞 줄이 빠졌으면(이름으로) 기억한 앞 줄을 「이월」 표시로 이어 싣고 요약 수를 다시 센다.
    기억한 요약의 가정 파일 이름이 지금 가정과 다르면 잇지 않는다."""
    기 = getattr(판, "신호앞줄", None)
    판.신호앞줄 = None
    p = 판.상("_raw/신호돌리기.json")
    d = _읽기(p)
    if not 기 or not isinstance(d, dict) or not isinstance(d.get("도구"), list):
        return rc
    if 판.가정 and os.path.basename("%s" % (기[0] or "")) != os.path.basename(판.가정):
        return rc
    있는 = {x.get("이름") for x in d["도구"] if isinstance(x, dict) and x.get("단계") == "앞"}
    빠진 = [dict(x, 이월=x.get("이월") or 기[1] or "지난 실행") for x in 기[2] if x.get("이름") not in 있는]
    if not 빠진:
        return rc
    d["도구"] = 빠진 + d["도구"]
    if isinstance(d.get("요약"), dict):
        d["요약"] = {k: sum(1 for x in d["도구"] if isinstance(x, dict) and x.get("판정") == k) for k in d["요약"]}
    with io.open(p, "w", encoding="utf-8") as f:                       # 신호돌리기.쓰기 와 같은 꼴
        json.dump(d, f, ensure_ascii=False, indent=1)
    쓰기("신호앞 줄 %d개를 지난 요약(%s)에서 이월로 이어 실었다(신호돌리기가 가정 경로가 달라 잇지 않았다): %s"
         % (len(빠진), 기[1], " · ".join("%s" % x.get("이름") for x in 빠진[:12])))
    if isinstance(d.get("요약"), dict):                                  # 끝줄은 이어 실은 뒤의 요약(신호돌리기 표찍기와 같은 꼴)
        쓰기("  요약(이월 %d 포함): %s" % (len(빠진), " · ".join("%s %d" % kv for kv in d["요약"].items())))
    return rc


def _원천명령(판):
    if 판.국가 == "US":
        a = ["sec_원천.py", "--기준일", 판.F, "--평가기준일", 판.T, "--출력", "_raw/원천_조립.json"]
        if 판.결산월:
            a += ["--결산월", "%d" % 판.결산월]
            if int(판.F[5:7]) != 판.결산월:
                a += ["--반기"]
        if 판.해수:                                     # 미국시험 1회: US 도 실적 회계연도 열 수를 가정에 맞춘다(FY2023A 빈 열)
            a += ["--해수", "%d" % 판.해수]
        return a
    a = ["dart_원천.py", "--기준일", 판.F, "--평가기준일", 판.T, "--출력", "_raw/원천_조립.json"]
    if 판.해수:
        a += ["--해수", "%d" % 판.해수]
    return a


def _원천앞(판):
    """미국 고침 2회: US 원천 조립 앞에 sec_부문 을 돌린다. sec_부문 은 정기 공시 XBRL 인스턴스를 `_raw/xbrl` 에 받고(받아 둔 것은 다시 받지 않는다)
    `_raw/부문매출.json` 을 낸다. sec_원천 은 그 인스턴스로 이중 주식의 클래스별 기말 주식수를 더해 97 을 채운다.
    sec_부문 이 발견(1)이나 실패로 끝나도 원천 조립은 이어 돈다(97 은 가중평균 기본으로 대신하고 주의를 낸다). 출력은 원천 단계 로그에 잇는다.
    국내(KR)는 아무것도 하지 않는다."""
    if 판.국가 != "US" or not 판.F:
        return
    인자 = ["sec_부문.py", "--기준일", 판.F]
    if not os.path.isfile(os.path.join(판.도구, 인자[0])):
        return
    로그 = os.path.join(판.폴더, 작업곳, "로그", "원천.txt")
    if os.path.isfile(로그):
        with io.open(로그, "a", encoding="utf-8") as f:
            f.write("# 앞: %s\n" % " ".join(인자))
    r = 도구돌기(판, 인자, 로그=로그 if os.path.isfile(로그) else None)
    if os.path.isfile(로그):
        with io.open(로그, "a", encoding="utf-8") as f:
            f.write("# 앞 끝: sec_부문 rc %s. 원천 조립을 이어 돈다\n# 원천: %s\n" % (r["rc"], " ".join(_원천명령(판))))


def _원천해당(판):
    if 판.국가 not in ("KR", "US"):
        return "관할을 모른다 — --국가 KR|US"
    if not (판.F and 판.T):
        return "날짜를 모른다 — 가정 파일 또는 --평가기준일 · --재무기준일"
    return None


def _사이해당(판):
    """미국시험 4회차 새 결함 1. 사이 단계 둘(사이 · 사이채움)은 이월 판(재무기준일 < 평가기준일)에서만 돈다."""
    x = _원천해당(판)
    if x:
        return x
    if 판.F >= 판.T:
        return "재무기준일 = 평가기준일: 사이 기간이 없다(이월 0)"
    return None


def _사이고유번호(판):
    """국내 사이자본거래의 --회사(고유번호 8자리). 가정 메타.고유번호, 없으면 `_raw/dart_기업개황.json` 의 corp_code. 모르면 None."""
    메타 = (판.가정자료.get("메타") or {}) if isinstance(판.가정자료, dict) else {}
    개황 = _읽기(판.상("_raw/dart_기업개황.json"))
    for v in (메타.get("고유번호"), 개황.get("corp_code") if isinstance(개황, dict) else None):
        v = ("%s" % (v or "")).strip()
        if len(v) == 8 and v.isdigit():
            return v
    return None


def _사이명령(판):
    a = ["사이자본거래.py", "--국가", 판.국가, "--재무기준일", 판.F, "--평가기준일", 판.T, "--raw", "_raw"]
    if 판.국가 == "US":
        t = 판.종목 or ((판.가정자료.get("메타") or {}) if isinstance(판.가정자료, dict) else {}).get("종목코드")
        if t:
            a += ["--ticker", "%s" % t]
        if 판.가정:                                                    # us7: 미지급배당 자리 판단이 가정의 차감 행 · 원천근거 · 소비처를 읽는다
            a += ["--가정", 판.가정]
    else:
        c = _사이고유번호(판)
        if c:
            a += ["--회사", c]
    return a


def _사이입력(판):
    """사이 단계 입력 지문. 산출을 입력으로도 잰다(날짜가 같아도 파일이 바뀌었거나 지워졌으면 다시 돈다). 미국은 가정 가운데 미지급배당 자리 판단이
    읽는 칸(`사이자본거래.자리입력`: 차감 행 원천 · 원천근거 · 소비처, 금액단위, 기간)만 따로 잰다. us7 Starbucks: 42 를 고쳐도 「같은 입력」 으로 건너뛰어 글이 낡았다.
    가정 전부를 재면 사이채움(131~135)이 쓸 때마다 SEC 를 다시 부른다."""
    낸 = [("_raw/사이자본거래.json", "파일", False)]
    if 판.국가 == "US" and 판.가정:
        def 자리지문(p):
            if 판.도구 not in sys.path:
                sys.path.insert(0, 판.도구)
            try:
                import 사이자본거래 as _사                                # noqa: PLC0415
                return "사이자리:" + _sha(json.dumps(_사.자리입력(_읽기(p)), sort_keys=True, ensure_ascii=False,
                                                    separators=(",", ":")).encode("utf-8"))
            except Exception:                                          # noqa: BLE001. 옛 키트 사본(자리입력 없음)
                return "사이자리:모름"
        낸.append((판.가정, 자리지문, False))
    return 낸


def _사이파일맞나(판):
    """`_raw/사이자본거래.json` 이 지금 날짜 둘(F · T)의 판이면 None, 아니면 까닭."""
    d = _읽기(판.상("_raw/사이자본거래.json"))
    if not isinstance(d, dict) or d.get("형식") != "사이자본거래/1":
        return "`_raw/사이자본거래.json` 이 없다"
    if d.get("재무기준일") != 판.F or d.get("평가기준일") != 판.T:
        return "`_raw/사이자본거래.json` 의 날짜(%s · %s)가 지금(%s · %s)과 다르다" % (d.get("재무기준일"), d.get("평가기준일"), 판.F, 판.T)
    return None


def _사이내부(판, 쓰기):
    """미국시험 4회차 새 결함 1. 사이자본거래.py 를 돌린다(국가에 맞는 갈래). 키가 없거나 외부 호출이 막혀 파일을 못 지으면 사슬을 멈추지 않고
    「사이 확인 못함」 을 적고 발견(1)으로 끝낸다. 그 회차는 자체검사 경보 · 넘긴몫 `사이미실행` 줄 · 납품관문이 막는다."""
    명령 = _사이명령(판)
    다시 = "`python 스크립트/회차실행.py 돌기 --가정 %s --단계 사이,사이채움`" % (판.가정 or "<가정>")
    if 판.국가 == "KR" and "--회사" not in 명령:
        쓰기("사이 확인 못함: 국내 고유번호를 모른다(가정 메타.고유번호 · `_raw/dart_기업개황.json` 없음). 고유번호를 적고 %s" % 다시)
        return 발견
    r = 도구돌기(판, 명령)
    쓰기((r.get("글") or "").rstrip())
    까 = _사이파일맞나(판)
    if 까:
        쓰기("사이 확인 못함: 사이자본거래.py rc %s, %s. 키(OPENDART_API_KEY · SEC_CONTACT_EMAIL)와 외부 호출을 확인하고 %s 로 다시 돈다. "
             "그 전에는 자체검사 · 넘긴몫(사이미실행) · 납품관문이 막는다" % (r.get("rc"), 까, 다시))
        return 발견
    return r["rc"] if r.get("rc") in (통과, 발견) else 발견


def _사이채움내부(판, 쓰기):
    """미국시험 4회차 새 결함 1. 공시채움 ⑦(`공시채움.사이채울것`)만 돌려 13번 131~135 기준일 열 · 관측.사이자본거래 를 가정에 적는다.
    공시채움의 다른 칸(①~⑥ · ⑧ · ⑨)은 건드리지 않는다. 빈칸 · 도구가 적은 칸만 채우고, 사람이 「사람 확인」 · 「없음 확인」 으로 닫은 칸은 그대로 둔다.
    기록은 `_raw/사이채움.json`. 못 채운 칸(확인 불가 · 파일 없음)이 있으면 발견(1)."""
    if 판.도구 not in sys.path:
        sys.path.insert(0, 판.도구)
    import 공시채움 as _공                                              # noqa: PLC0415
    p = 판.상(판.가정)
    g = _읽기(p)
    if not isinstance(g, dict):
        쓰기("가정 파일을 못 읽었다: %s" % 판.가정)
        return 입력오류
    배 = _공._수((g.get("메타") or {}).get("환산배율")) or 1.0
    채움, 못 = _공.사이채울것(g, 판.상("_raw"), 배)
    for x in 채움:
        쓰기("채움 %s %s = %s %s %s" % (x["칸"], x["열"], ("%d건" % len(x["값"])) if isinstance(x["값"], list) else x["값"], x["딱지"], x["출처"]))
    for x in 못:
        쓰기("못 채움 %s %s: %s" % (x["칸"], x.get("열", ""), x["까닭"]))
    if 채움:
        _공.적기(g, 채움)
        _쓰기(p, g)
        판.가정자료 = g
    _쓰기(판.상("_raw/사이채움.json"), {"도구": "공시채움.py ⑦(회차실행 사이채움)", "시각": _지금(), "가정": os.path.basename(p),
                                     "채움": [{k: v for k, v in x.items() if k not in ("근거", "잇기")} for x in 채움], "못채움": 못})
    쓰기("사이채움: 채움 %d · 못 채움 %d" % (len(채움), len(못)))
    return 발견 if 못 else 통과


def _투자능력해당(판):
    """6차 회차 8번. F 도구 판은 A3 산출(_raw/동인원천.json)을 읽는다. 없으면 돌 수 없다."""
    if not 판.있나("_raw/동인원천.json"):
        return "_raw/동인원천.json 이 없다(동인원천 단계 뒤에 돈다)"
    return None


def _F갈래산출(판):
    """`_raw/투자능력.json` 이 F 갈래가 쓴 판(도구판 「갈래」 · CP1 밖 체크포인트)이면 그 까닭, 도구 판이거나 없으면 None."""
    d = _읽기(판.상("_raw/투자능력.json"))
    if not isinstance(d, dict):
        return None
    if d.get("도구판") == "갈래" or (d.get("체크포인트") not in (None, "", "CP1")):
        return "F 갈래 산출(도구판 %s · 체크포인트 %s)" % (d.get("도구판"), d.get("체크포인트"))
    return None


def _A1안내(판):
    """6차 회차 1번. A1(공시 원본 받기) 산출이 없으면 차례 안내 줄[]. 있으면 []."""
    표지 = "_raw/companyfacts.json" if 판.국가 == "US" else "_raw/dart_제출이력.json"
    if 판.있나(표지):
        return []
    도구 = "sec_fetch.py --기준일 <재무기준일>" if 판.국가 == "US" else "dart_fetch.py --회사 <고유번호> --가정 <가정>"
    return ["A1 산출(%s)이 없다. 공시 원본 받기가 먼저다: `python 스크립트/%s`." % (표지, 도구),
            "  차례: A1 을 먼저 끝낸다(셸을 백그라운드로 걸 수 있으면 걸어 두고 끝난 알림을 기다린다). 그 뒤에 갈래 B1 · C1 · D 를 던진다. "
            "갈래를 백그라운드로 던질 수 있으면(run_in_background) 그렇게 하고, 안 되면 한 응답에 함께 던져 끝날 때까지 기다린다.",
            "  한 응답에 Agent 호출과 A1 을 함께 넣지 않는다. 하네스가 한 응답의 호출을 차례로 돌리고 Agent 가 끝날 때까지 막으면 "
            "갈래가 공시 없이 끝난다(5차 · 6차 회차 1번)."]


def _재계산본내부(판, 쓰기):
    """6차 회차 15번. V 갈래가 읽을 재계산본을 `_회차실행/재계산/` 에 둔다. 워크북마감은 맥에서 계산값 없는 파일을 내므로
    (openpyxl 저장) 검증 갈래가 data_only 로 읽으면 수식 칸이 빈다. LibreOffice 로 다시 저장한 사본은 계산값을 싣는다(맥 · 윈도 같다).
    재계산본을 못 지으면 `재계산본.json` 에 상태 「없음」 과 까닭을 적고 발견(1)으로 끝낸다. 그때 V 는 값 판정을 하지 않는다."""
    import shutil                                                 # noqa: PLC0415
    import 리브레재계산 as _리                                       # noqa: PLC0415
    곳 = os.path.join(작업곳, "재계산")
    os.makedirs(판.상(곳), exist_ok=True)
    기록 = {"형식": "재계산본 1", "만든때": _지금(), "언어": {}}
    rc = 통과
    for 언어 in 판.언어들:
        원 = 판.자리(언어)["워크북"]
        낼 = os.path.join(곳, os.path.basename(원))
        줄 = {"원본": 원, "원본해시": 파일해시(판.상(원)) if 판.있나(원) else None, "재계산본": 낼.replace("\\", "/")}
        if not 판.있나(원):
            줄.update(상태="없음", 까닭="워크북이 없다(마감 전)")
        else:
            임시 = None
            try:
                with tempfile.TemporaryDirectory(prefix="dcf_re_") as 틀:
                    사본 = _리.다시저장(판.상(원), os.path.join(틀, "copy.xlsx"))
                    낸, 임시 = _리.재계산(사본)
                    shutil.copy(낸, 판.상(낼))
                import openpyxl                                   # noqa: PLC0415
                식책, 책 = openpyxl.load_workbook(판.상(낼)), _리.값책(판.상(낼))
                try:
                    식칸, 빈 = 0, 0                              # 수식 칸 가운데 계산값이 빈 칸(재계산이 안 된 칸)
                    for ws in 식책.worksheets:
                        vs = 책[ws.title]
                        for 행 in ws.iter_rows():
                            for c in 행:
                                if isinstance(c.value, str) and c.value.startswith("="):
                                    식칸 += 1
                                    if vs[c.coordinate].value is None:
                                        빈 += 1
                    오 = _리.오류칸(책)[0]
                finally:
                    책.close()
                    식책.close()
                줄.update(상태="됨" if 식칸 and 빈 < 식칸 else "없음", 방식="LibreOffice", 실행=_리.찾기(), 수식칸=식칸, 빈값칸=빈, 오류칸=오,
                         재계산본해시=파일해시(판.상(낼)))
                if 줄["상태"] != "됨":
                    줄["까닭"] = "재계산본의 수식 칸 %d 가 모두 값이 비었다" % 식칸
            except Exception as e:                                # noqa: BLE001, 못 지으면 V 가 값 판정을 하지 않게 적는다
                if 판.있나(낼):
                    os.remove(판.상(낼))
                줄.update(상태="없음", 까닭="%s: %s" % (type(e).__name__, ("%s" % e)[:300]))
            finally:
                if 임시:
                    shutil.rmtree(임시, ignore_errors=True)
        기록["언어"][언어] = 줄
        if 줄["상태"] == "됨":
            쓰기("%s 재계산본, %s (수식 칸 %s · 값이 빈 칸 %s · 오류 칸 %s)" % (언어말[언어], 줄["재계산본"], 줄.get("수식칸"), 줄.get("빈값칸"),
                                                                   줄.get("오류칸")))
        else:
            rc = 발견
            쓰기("%s 재계산본 없음, %s. V 갈래는 워크북 값 판정을 하지 않는다" % (언어말[언어], 줄.get("까닭")))
    _쓰기(판.상(os.path.join(곳, "재계산본.json")), 기록)
    return rc


덤프곳 = os.path.join("_raw", "덤프")


def _시트파일이름(번호, 이름):
    """덤프 파일 이름 `<번호>__<시트 이름 정리>.txt`. 회차마다 같은 꼴이다(7차 회차 27번). 이름 앞의 「번호.」 는 뗀다."""
    정리 = re.sub(r"^\s*%s\s*[.)]?\s*" % re.escape(번호), "", 이름 or "")
    정리 = re.sub(r"[^0-9A-Za-z가-힣]+", "_", 정리).strip("_") or "시트"
    return "%s__%s.txt" % (번호, 정리)


def _덤프내부(판, 쓰기):
    """7차 회차 27번. V1 · V2 · V4 가 읽을 시트별 덤프를 한 번 떠 둔다. 갈래마다 따로 뜨면 이름과 회차가 섞였다.
    `_회차실행/재계산/재계산본.json` 의 그 언어 상태가 「됨」 이고 원본해시가 지금 워크북과 같으면 재계산본에서 뜬다.
    아니면 원본 워크북에서 뜨고 `덤프.json` 에 값판정 false 를 적는다(발견). 지난 덤프는 `_raw/덤프/_옛/<시각>/` 로 옮긴다.
    한국어판은 `_raw/덤프/`, 영어판은 `_raw/덤프/en/` 에 둔다. 색인은 `_raw/덤프/덤프.json`."""
    import shutil                                                 # noqa: PLC0415
    import 덤프 as _덤                                            # noqa: PLC0415
    import 산출물 as _산                                          # noqa: PLC0415
    import 좌표 as _좌                                            # noqa: PLC0415
    if not (os.environ.get("DCF_회차") or os.environ.get("DCF_ROUND") or "").strip():
        os.environ["DCF_회차"] = os.path.basename(판.폴더)       # 덤프 표식의 회차는 이 회사 폴더다
    재기록 = _읽기(판.상(os.path.join(작업곳, "재계산", "재계산본.json")), {}) or {}
    뿌리 = 판.상(덤프곳)
    os.makedirs(뿌리, exist_ok=True)
    시각 = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    옛곳, 옮김, n = os.path.join(뿌리, "_옛", 시각), 0, 2
    while os.path.exists(옛곳):                                   # 같은 초에 두 번 돌면 지난 것을 덮지 않게
        옛곳, n = os.path.join(뿌리, "_옛", "%s_%d" % (시각, n)), n + 1
    for 언어 in 판.언어들:                                        # 지난 덤프 치우기(지우지 않고 옮긴다)
        곳 = 뿌리 if 언어 == "ko" else os.path.join(뿌리, 언어)
        if not os.path.isdir(곳):
            continue
        for n in sorted(os.listdir(곳)):
            p = os.path.join(곳, n)
            if os.path.isfile(p) and (n.endswith(".txt") or n.endswith(".표식.json") or n == "덤프.json"):
                os.makedirs(os.path.join(옛곳, "" if 언어 == "ko" else 언어), exist_ok=True)
                shutil.move(p, os.path.join(옛곳, "" if 언어 == "ko" else 언어, n))
                옮김 += 1
    색인 = {"형식": "덤프 1", "만든때": _지금(), "회차": os.environ.get("DCF_회차") or os.environ.get("DCF_ROUND"),
          "옛덤프": os.path.relpath(옛곳, 판.폴더).replace("\\", "/") if 옮김 else None, "언어": {}}
    rc = 통과
    for 언어 in 판.언어들:
        원 = 판.자리(언어)["워크북"]
        if not 판.있나(원):
            색인["언어"][언어] = {"상태": "없음", "까닭": "워크북이 없다"}
            continue
        줄 = (재기록.get("언어") or {}).get(언어) or {}
        재 = 줄.get("재계산본")
        됨 = (줄.get("상태") == "됨" and 재 and 판.있나(재) and 줄.get("원본해시") == 파일해시(판.상(원)))
        읽을 = 재 if 됨 else 원
        까닭 = None if 됨 else (줄.get("까닭") or ("재계산본이 지금 워크북과 다르다(원본해시)" if 줄.get("상태") == "됨" else "재계산본 없음"))
        곳 = 덤프곳 if 언어 == "ko" else os.path.join(덤프곳, 언어)
        os.makedirs(판.상(곳), exist_ok=True)
        r_, L = _덤.뜨기(_덤.덤프인자(판.상(읽을), 검증용=True))
        if r_ or L is None:
            색인["언어"][언어] = {"상태": "없음", "까닭": "덤프 실패(rc %s)" % r_, "읽은": 읽을}
            rc = 발견
            쓰기("%s 덤프 실패, rc %s" % (언어말[언어], r_))
            continue
        try:
            지 = _좌.지도찾기(판.상(읽을))
        except _좌.좌표오류:
            지 = None
        조각, 지금 = [], None                                      # 시트 머리 줄로 자른다
        for x in L:
            m = re.match(r"^#{16} (.+?)  \(rows=", x)
            if m:
                지금 = [m.group(1), []]
                조각.append(지금)
            if 지금 is not None:
                지금[1].append(x)
        시트들 = []
        for i, (이름, 줄들) in enumerate(조각, 1):
            번호 = None
            if 지 is not None:
                try:
                    번호 = 지.시트번호(이름)
                except Exception:                                  # noqa: BLE001, 지도에 없는 시트(0번 요약 따위)
                    번호 = None
            앞 = re.match(r"^\s*(\d+)\s*[.)]?\s", 이름)                # 지도에 없으면 이름 앞 번호, 그것도 없으면 차례 번호
            번호 = 번호 or (앞.group(1) if 앞 else "%d" % i)
            p = os.path.join(곳, _시트파일이름(번호, 이름))
            실제, 말 = _산.안전쓰기(판.상(p), "\n".join([""] + 줄들))
            for x in 말:
                쓰기(x)
            시트들.append({"번호": 번호, "이름": 이름, "파일": os.path.relpath(실제, 판.폴더).replace("\\", "/"), "줄수": len(줄들)})
        색인["언어"][언어] = {"상태": "됨", "읽은": 읽을.replace("\\", "/"), "읽은해시": 파일해시(판.상(읽을)),
                            "재계산본": bool(됨), "값판정": bool(됨), "까닭": 까닭, "시트": 시트들}
        if 됨:
            쓰기("%s 덤프 %d 시트, %s (재계산본)" % (언어말[언어], len(시트들), 곳))
        else:
            rc = 발견
            쓰기("%s 덤프 %d 시트, %s (원본에서 뜸. %s. V 는 값 판정을 하지 않는다)" % (언어말[언어], len(시트들), 곳, 까닭))
    if 옮김:
        쓰기("지난 덤프 %d 파일을 %s 로 옮김" % (옮김, 색인["옛덤프"]))
    _쓰기(판.상(os.path.join(덤프곳, "덤프.json")), 색인)
    return rc


def _동인원천어긋남(판, p):
    """8차 회차 2번: 보호할 `_raw/동인원천.json` 이 가정의 원가줄 정의와 어긋나면 그 까닭(`동인원천.원가줄어긋남`), 아니면 None.
    가정 원가줄이 서기 전에 돈 A3 판(571 = 원재료 + 기타)을 보호만 하고 알리지 않았다. 도구 판에 그 함수가 없으면 None(옛 동작)."""
    if not 판.가정:
        return None
    try:
        if 판.도구 not in sys.path:
            sys.path.insert(0, 판.도구)
        import 동인원천 as _동                                        # noqa: PLC0415
    except Exception:                                                  # noqa: BLE001
        return None
    f = getattr(_동, "원가줄어긋남", None)
    return f(_읽기(판.상(판.가정), {}), _읽기(판.상(p), {})) if f else None


def _기록판(끝난, 지금, h):
    """진행판 기록으로 본 판(파일 안에 판 표지가 없는 옛 산출). 낸다: None(같은 판) 또는 (종류, 까닭)."""
    if 끝난 is None:
        return "판미상", "이 실행기가 지은 기록이 없다"
    if 끝난.get("도구지문"):
        if 끝난["도구지문"] == 지금:
            return None
        return "옛판", "지은 때 도구 지문 %s · 지금 %s" % (끝난["도구지문"][:10], (지금 or "-")[:10])
    if h in (끝난.get("입력해시"), 끝난.get("끝입력해시")):
        return None
    return "판미상", "옛 기록에 도구 지문이 없고 입력 해시가 지금과 다르다"


def _판표지찍기(판, s, 지문, 경로들):
    """판정 7회차 H7-6. 보호 단계가 지은 산출(JSON dict) 안에 판 표지를 찍는다. 찍은 경로 목록을 낸다."""
    찍은 = []
    for p in 경로들:
        d = _읽기(판.상(p)) if 판.있나(p) else None
        if not isinstance(d, dict):
            continue
        d[판표지키] = {"단계": s.이름, "도구지문": 지문, "키트판": 판.키트판(), "지은때": _지금()}
        _쓰기(판.상(p), d)
        찍은.append(p)
    return 찍은


def _옛판(판, s, rec, 명령, h, 막):
    """판정 6회차 E6-1. 보호로 건너뛰는 단계의 산출이 지금 도구 지문과 다른 판으로 만들어졌는지 가린다. 낸다: 경보 dict 또는 None.
    판정 7회차 H7-6. 판은 산출 파일 안의 판 표지(`회차실행판.도구지문`, 이 실행기가 지을 때 찍는다)로 본다. 표지가 지금 지문과 다르면 「옛판」.
    표지가 없는데 마지막 끝난 기록이 표지를 찍었다고 적었으면, 지은 뒤 파일이 통째로 바뀐 것(옛 갈래판을 되돌림 따위)이라 「판미상」.
    표지를 찍기 전의 옛 산출은 진행판의 마지막 끝난 기록(통과 · 발견)으로 본다. 그 기록의 `도구지문` 이 지금 지문과 다르면 「옛판」,
    기록이 없으면 「판미상」. 도구지문을 적기 전의 옛 기록은 그때의 입력 해시가 지금과 같으면 같은 판으로 보고, 다르면 「판미상」.
    산출이 사람 확정판(최상위 「상태」 가 「초안」 이 아닌 값)이면 덮으라고 이르지 않는다(「사람확정」). 산출을 고치지 않는다."""
    지금 = 도구지문(판.도구, 명령[0]) if 명령 else None
    끝난 = rec if (rec and rec.get("상태") in 끝난상태) else None
    판들 = []
    for p in s.보호(판):
        if not 판.있나(p):
            continue
        d = _읽기(판.상(p))
        표 = d.get(판표지키) if isinstance(d, dict) and isinstance(d.get(판표지키), dict) else None
        if 표 and 표.get("도구지문"):
            if 표["도구지문"] != 지금:
                판들.append(("옛판", "%s 안 판 표지의 도구 지문 %s · 지금 %s" % (p, str(표["도구지문"])[:10], (지금 or "-")[:10])))
        elif 끝난 and 끝난.get("판표지"):
            판들.append(("판미상", ("사람 확정판 %s 에는 판 표지를 찍지 않았다" if _사람확정(d) else
                                  "%s 안에 판 표지가 없다. 이 실행기가 표지를 찍어 지은 뒤 파일이 통째로 바뀌었다") % p))
        else:
            x = _기록판(끝난, 지금, h)
            if x:
                판들.append(x)
    if not 판들:
        return None
    종류 = "옛판" if any(k == "옛판" for k, _c in 판들) else "판미상"
    까닭 = " / ".join(dict.fromkeys(c for _k, c in 판들))
    확정 = []
    갈래 = []
    for p in s.보호(판):
        d = _읽기(판.상(p)) if 판.있나(p) else None
        if _사람확정(d):
            확정.append("%s(상태 %s)" % (p, d.get("상태")))
        elif s.보호표지(판, p) or (isinstance(d, dict) and d.get("도구판") == "갈래"):
            갈래.append(p)
    머리 = ("%s 산출이 옛 키트 판으로 만들어졌다(%s)" if 종류 == "옛판" else "%s 산출이 옛 키트 판으로 만들어졌을 수 있다(판 미상: %s)") % (s.이름, 까닭)
    if 확정:
        종류2 = "사람확정"
        새 = ["%s.새판.json" % os.path.splitext(p)[0] for p in s.보호(판)]  # 판정 7회차 O7-2. --다시 가 실제로 내는 이름
        있는새 = [q for q in 새 if 판.있나(q)]
        글 = "%s. 사람 확정판이라 덮지 않는다: %s. --다시 %s 에서도 이 파일은 그대로 두고 이번 판 도구 산출을 %s 로 낸다. 두 파일을 맞대 본다%s" % (
            머리, " · ".join(확정), s.이름, " · ".join(새), "(지금 있는 새판: %s)" % " · ".join(있는새) if 있는새 else "")
    else:
        종류2 = 종류
        끝 = ord(s.이름[-1]) - 0xAC00 if s.이름 else -1               # 조사 로 · 으로(받침 없음 · ㄹ 받침은 「로」)
        조사 = "으로" if 0 <= 끝 <= 11171 and 끝 % 28 not in (0, 8) else "로"
        보존꼴 = " · ".join("%s.<지문 또는 시각>.보존.json" % os.path.splitext(p)[0] for p in s.보호(판))
        글 = "%s. --다시 %s %s 이번 판 산출을 만든다. 덮기 전에 지금 산출을 보존본(%s)으로 남기고 %s/%s 에 싣는다%s" % (
            머리, s.이름, 조사, 보존꼴, 작업곳, 보존목록,
            ". 갈래가 고친 몫(%s)은 도구가 옮기지 않는다. 사람이 그 보존본에서 새 산출로 옮긴다(--다시 뒤 보존본에만 있는 칸은 %s/%s 의 "
            "`옮길칸` 과 화면에 적는다)" % (" · ".join(갈래), 작업곳, 보존목록) if 갈래 else "")
    return {"종류": 종류2, "판": 종류, "글": 글, "지금지문": 지금, "막": list(막)}


# ── 판정 9회차 D9-1 · J9-2. 보호된 판단 산출이 옛 판일 때 새 판 도구를 덮지 않는 이름으로 시험해 새 신호를 본다
시험곳 = os.path.join(작업곳, "시험")
새신호파일 = os.path.join(작업곳, "새신호.json")     # [{단계, 칸, 요약, 값영향, 자리, 층, 크기?}]. hand 갈래(넘긴몫)가 사람 몫 줄로 싣는다(층 「글」 은 기록 층)
_출력깃발 = ("--출력", "-o", "--json")
# 시험 실행이 밖으로 나가려 했다는 표지(도구 출력 글). 외부 호출이 필요하면 시험은 「못 함」 이다
_외부꼴 = re.compile(r"API_KEY 없음|호출 실패|URLError|ProxyError|ConnectionRefused|Connection refused|Tunnel connection failed|Max retries exceeded")
# 새 칸의 값 영향을 셀 수 있는 칸: {칸: 가정 원천 줄(장부)}. 자체검사 R-165(투자부동산 공정가치 · 13번 21)와 같은 대응
새신호장부줄 = {"투자부동산공정가치": "21"}
_단위배 = {"원": 1.0, "천원": 1e3, "백만원": 1e6, "억원": 1e8, "십억원": 1e9, "달러": 1.0, "천달러": 1e3, "백만달러": 1e6}
# 판정 10회차 D10-3 · O10-1 · S10-5 · K10-2. 새신호 줄 꼴 {단계, 칸, 요약, 값영향, 자리, 층, 크기}. 자리 · 세율 자리 · 견줄 줄은 판단값(설정 파일)
설정파일 = "회차실행설정.json"
_없음 = object()
_끊을곳 = " ,.·/()[]{}「」『』<>:;!?=|"   # 판정 11회차 K11-3. 글을 줄일 때 끊어도 되는 경계 글자(공백과 함께)
_낱말꼬리 = 4                       # 판정 11회차 K11-3. 끊는 자리 뒤 낱말 꼬리가 이 자 수 이하면 앞으로 물리지 않고 낱말 끝까지 싣는다
_화살 = "\u2192"            # 원천 글에 든 화살표(앵커 「해」 칸). 새신호 요약에는 「-」 로 옮겨 적는다(S10-6)


def _표지뺌(d):
    return {k: v for k, v in d.items() if k != 판표지키} if isinstance(d, dict) else d


def _시험뺌(d, 경로들):
    """판정 11회차 H11-2. 돌 때마다 바뀌는 칸(경로: 칸 이름 튜플)을 뺀 사본. 원본은 고치지 않는다."""
    if not isinstance(d, dict) or not 경로들:
        return d
    d = json.loads(json.dumps(d, ensure_ascii=False))
    for 경 in 경로들:
        x = d
        for k in 경[:-1]:
            x = x.get(k) if isinstance(x, dict) else None
        if isinstance(x, dict):
            x.pop(경[-1], None)
    return d


def _수(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _설정(판, 키, 기본):
    """`스크립트/회차실행설정.json` 의 판단값(그 칸의 「값」). 파일이나 칸이 없으면 기본."""
    d = _읽기(os.path.join(판.도구, 설정파일)) or _읽기(os.path.join(os.path.dirname(os.path.abspath(__file__)), 설정파일)) or {}
    x = d.get(키) if isinstance(d, dict) else None
    return x["값"] if isinstance(x, dict) and "값" in x else 기본


def _자름(s, n):
    """글을 n 자 안팎에서 끊는다. 숫자 가운데서는 끊지 않는다(O10-1). 끊었으면 「(줄임)」 을 붙인다."""
    s = ("%s" % s).replace(_화살, "-")
    if len(s) <= n:
        return s
    i = n
    수꼴 = lambda c: c.isdigit() or c in ",."                          # noqa: E731
    while i < len(s) and 수꼴(s[i - 1]) and 수꼴(s[i]):
        i += 1
    # 판정 11회차 K11-3. 낱말 가운데서도 끊지 않는다(「렌탈자 (줄임)」). 낱말 꼬리가 짧으면 낱말 끝까지, 아니면 앞쪽 가장 가까운
    # 공백 · 구두점 경계로 물린다. n 의 절반 안에 경계가 없으면(아주 긴 낱말) 뒤쪽 경계까지 간다
    경계 = lambda c: c.isspace() or c in _끊을곳                         # noqa: E731

    def 끊어도(k):                                                     # s[k-1] 과 s[k] 사이에서 끊어도 되나(수 안의 쉼표 · 점은 경계가 아니다)
        a, b = s[k - 1], s[k]
        if (a.isdigit() and b.isdigit()) or (a.isdigit() and b in ",." and k + 1 < len(s) and s[k + 1].isdigit()) \
                or (a in ",." and b.isdigit() and k >= 2 and s[k - 2].isdigit()):
            return False
        return 경계(a) or 경계(b)
    if i < len(s) and not 끊어도(i):
        앞 = i
        while 앞 < len(s) and not 끊어도(앞):
            앞 += 1
        j = i
        while j > n // 2 and not 끊어도(j):
            j -= 1
        i = 앞 if (앞 - i <= _낱말꼬리 or j <= n // 2) else j          # 낱말 꼬리가 짧으면(「…원」 · 「렌탈자산」) 끝까지 싣는다
    if i >= len(s):
        return s
    return s[:i].rstrip(" ,.·/") + " (줄임)"


def _수글(x):
    return "{:,.0f}".format(x) if abs(x) >= 1000 or x == int(x) else ("%.4f" % x).rstrip("0").rstrip(".")


_항목칸 = ("종류", "이름", "열", "줄", "원이름", "뒤이름", "금액", "값", "단위")


def _값글(v, 길이=60):
    """잎 값 하나를 사람 글로. 원시 dict 를 찍지 않는다."""
    if v is _없음 or v is None:
        return "없음"
    if isinstance(v, bool):
        return "%s" % v
    if _수(v) is not None:
        return _수글(_수(v))
    if isinstance(v, str):
        return "「%s」" % _자름(v, 길이)
    if isinstance(v, list):
        if all(not isinstance(x, (list, dict)) for x in v):
            return _자름(" ".join(_값글(x, 30) for x in v), 길이 + 20) if v else "빈 목록"
        return "목록 %d개(첫 항목 %s)" % (len(v), _항목글(v[0], 길이))
    return _항목글(v, 길이)


def _항목글(d, 길이=80):
    """dict 하나를 사람 글로: {열: {값, 줄}} 꼴이면 열마다 값, 아니면 이름 칸(종류 · 이름 · 열 · 금액 …), 그것도 없으면 앞 칸 셋."""
    if not isinstance(d, dict):
        return _값글(d, 길이)
    열 = d.get("열")
    if isinstance(열, dict) and 열 and all(isinstance(x, dict) for x in 열.values()):
        return _자름(" · ".join("%s%s %s" % (c, (" %s" % _자름(x["줄"], 30)) if x.get("줄") else "", _값글(x.get("값")))
                                for c, x in 열.items()), 길이 + 80)
    고른 = [k for k in _항목칸 if k in d and not isinstance(d[k], (list, dict)) and d[k] not in (None, "")]
    if len(고른) < 3:                                                   # 이름 칸이 적으면 남은 칸을 앞에서부터 더한다(「열 당기」 만 남지 않게)
        고른 += [k for k in d if k not in 고른 and not _빈값(d[k])][:3 - len(고른)]
    if not 고른:
        return "빈 칸"
    return _자름(" · ".join("%s %s" % (k, _자름(d[k], 40) if isinstance(d[k], str) else _값글(d[k], 50)) for k in 고른), 길이 + 60)


def _신호요약(v):
    """새 칸 값의 짧은 요약 글(원시 dict 를 찍지 않고 숫자 중간에서 자르지 않는다)."""
    if isinstance(v, dict) and _수(v.get("값")) is not None:
        return "값 %s%s%s%s" % ("{:,.0f}".format(v["값"]), (" %s" % v["단위"]) if v.get("단위") else "", (" (%s 열)" % v["열"]) if v.get("열") else "",
                                (". 근거 %s" % _자름(v["근거"], 100)) if v.get("근거") else "")
    if isinstance(v, list):
        return "목록 %d개: %s%s" % (len(v), " / ".join(_항목글(x, 60) for x in v[:2]), (" 외 %d" % (len(v) - 2)) if len(v) > 2 else "")
    if isinstance(v, dict):
        return "칸 %d개: %s" % (len(v), _항목글(v, 100))
    return _자름(v, 160)


def _항목이름(x, i):
    """목록 항목의 이름(열 · 종류 · 이름 · 해 · 번호). 없으면 n번째."""
    if isinstance(x, dict):
        for k in ("열", "종류", "이름", "해", "번호"):
            if isinstance(x.get(k), (str, int)) and not isinstance(x.get(k), bool) and ("%s" % x[k]).strip():
                return ("%s" % x[k]).replace(_화살, "-")
    return "%d번째" % (i + 1)


def _덤프(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, default=str)


def _잎차(옛, 새, 길=()):
    """옛과 새를 잎 단위로 맞댄다. 낸다: [(길, 옛값, 새값)]. 없는 쪽은 _없음. 길은 (꼴, 이름)의 튜플: 칸 · 열(「열」 칸으로 짝지은 항목) ·
    항목(같은 길이 목록의 같은 자리) · 새항목 · 빠진항목(길이가 다른 목록에서 같은 항목이 없는 것, 통째로 낸다)."""
    if 옛 is not _없음 and 새 is not _없음 and 옛 == 새:
        return []
    if isinstance(옛, dict) and isinstance(새, dict):
        낸 = []
        for k in list(옛) + [k for k in 새 if k not in 옛]:
            낸 += _잎차(옛.get(k, _없음), 새.get(k, _없음), 길 + (("칸", k),))
        return 낸
    if isinstance(옛, list) and isinstance(새, list):
        열옛 = [x.get("열") if isinstance(x, dict) else None for x in 옛]
        열새 = [x.get("열") if isinstance(x, dict) else None for x in 새]
        if 옛 and 새 and all(isinstance(c, str) for c in 열옛 + 열새) and len(set(열옛)) == len(옛) and len(set(열새)) == len(새):
            낸 = []
            for x, c in zip(새, 열새):
                낸 += _잎차(옛[열옛.index(c)] if c in 열옛 else _없음, x, 길 + (("열", c),))
            for y, c in zip(옛, 열옛):
                if c not in 열새:
                    낸 += _잎차(y, _없음, 길 + (("열", c),))
            return 낸
        if len(옛) == len(새):
            낸 = []
            for i, (y, x) in enumerate(zip(옛, 새)):
                낸 += _잎차(y, x, 길 + (("항목", _항목이름(x, i)),))
            return 낸
        옛글, 새글 = {_덤프(x) for x in 옛}, {_덤프(x) for x in 새}
        return ([(길 + (("새항목", _항목이름(x, i)),), _없음, x) for i, x in enumerate(새) if _덤프(x) not in 옛글]
                + [(길 + (("빠진항목", _항목이름(y, i)),), y, _없음) for i, y in enumerate(옛) if _덤프(y) not in 새글])
    return [(길, 옛, 새)]


def _글잎(잎, 글칸=(), 글길이=20):
    """글만 다른 잎인가(원천근거 문장 · 메모 · 출처 글). 두 쪽 모두 글이거나 없고, 목록에 항목이 늘거나 준 것이 아니며, 그 칸 이름이
    글칸(설정 `새신호글칸`)이거나 글이 문장 길이(설정 `새신호글길이` 자 이상)다. 짧은 글(「비영업자산」 같은 분류 · 「어긋남」 같은 판정 ·
    날짜)은 값이다(D10-3. 소비처 분류가 바뀐 것을 「글」 로 내리지 않는다)."""
    길, 옛, 새 = 잎
    if 길 and 길[-1][0] in ("새항목", "빠진항목"):
        return False
    빈 = lambda x: x is _없음 or x is None                             # noqa: E731
    if not (all(빈(x) or isinstance(x, str) for x in (옛, 새)) and not (빈(옛) and 빈(새))):
        return False
    이름 = [("%s" % n) for 꼴, n in 길 if 꼴 == "칸"]
    return bool(이름 and 이름[-1] in 글칸) or all(len(x) >= 글길이 for x in (옛, 새) if isinstance(x, str))


def _키꼴(k):
    return re.sub(r"\s+", "", "%s" % k)


def _꼴맞춤(x):
    """키의 빈칸을 뺀 꼴(도구가 「금융기관차입금(사채제외)」, 사람이 「금융기관 차입금(사채 제외)」 로 적은 것을 같게 본다)."""
    if isinstance(x, dict):
        return {_키꼴(k): _꼴맞춤(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_꼴맞춤(v) for v in x]
    return x


def _보정따라(보, 길):
    """보정본에서 길을 따라간다. 낸다: (닿은 값 또는 _없음, 가장 깊이 닿은 노드, 그 깊이)."""
    노드, 깊은, 깊이 = 보, 보, 0
    for 꼴, 이름 in 길:
        다음 = _없음
        if 꼴 == "칸" and isinstance(노드, dict):
            맞 = [노드[이름]] if 이름 in 노드 else [v for k, v in 노드.items() if _키꼴(k) == _키꼴(이름)]
            다음 = 맞[0] if len(맞) == 1 else _없음
        elif 꼴 in ("열", "항목") and isinstance(노드, list):
            if 꼴 == "열":
                맞 = [x for x in 노드 if isinstance(x, dict) and x.get("열") == 이름]
            else:
                맞 = [x for i, x in enumerate(노드) if _항목이름(x, i) == 이름]
            다음 = 맞[0] if len(맞) == 1 else _없음
        if 다음 is _없음:
            return _없음, 깊은, 깊이
        노드 = 깊은 = 다음
        깊이 += 1
    return 노드, 깊은, 깊이


def _수들(x):
    if _수(x) is not None:
        return [_수(x)]
    if isinstance(x, dict):
        return [n for v in x.values() for n in _수들(v)]
    if isinstance(x, list):
        return [n for v in x for n in _수들(v)]
    return []


def _보정에있나(보, 잎):
    """잎(도구원본과 새 판 시험의 차)이 A2 보정본에 이미 들었나(O10-1). 같은 자리 같은 값, 둘 다 없음, 또는 새 수가 모두 보정본의
    같은 항목 안에 있음(사람이 다른 이름으로 옮겨 적은 것: 오뚜기 공급자수령과 「공급자가이미받은부분」)."""
    길, 옛, 새 = 잎
    if 길 and 길[-1][0] in ("새항목", "빠진항목"):
        목록, _d, _n = _보정따라(보, 길[:-1])
        if not isinstance(목록, list):
            return False
        있음 = _덤프(_꼴맞춤(새 if 새 is not _없음 else 옛)) in {_덤프(_꼴맞춤(x)) for x in 목록}
        return 있음 if 길[-1][0] == "새항목" else not 있음
    닿음, 깊은, 깊이 = _보정따라(보, 길)
    if 새 is _없음:
        return 닿음 is _없음
    if 닿음 is not _없음:
        return _꼴맞춤(닿음) == _꼴맞춤(새)
    수, 보수 = _수들(새), _수들(깊은)
    return bool(수) and 깊이 >= 2 and all(any(abs(a - b) <= 0.5 for b in 보수) for a in 수)


def _길글(길):
    낸 = []
    for 꼴, 이름 in 길:
        낸.append(("새 항목 %s" if 꼴 == "새항목" else "빠진 항목 %s" if 꼴 == "빠진항목" else "%s") % ("%s" % 이름).replace(_화살, "-"))
    return " ".join(낸)


def _잎글(잎):
    """잎 하나의 사람 글: 무엇이 얼마에서 얼마로 바뀌었는지."""
    길, 옛, 새 = 잎
    곳 = _길글(길[1:]) or "칸 전체"
    if 길 and 길[-1][0] == "새항목":
        return "%s: %s" % (곳, _항목글(새, 60))
    if 길 and 길[-1][0] == "빠진항목":
        return 곳
    if 옛 is _없음:
        return "%s 새로 %s" % (곳, _값글(새))
    if 새 is _없음:
        return "%s 빠짐(전 %s)" % (곳, _값글(옛))
    if isinstance(옛, str) and isinstance(새, str) and 새.startswith(옛) and len(새) > len(옛):
        return "%s 뒤에 덧붙음 %s" % (곳, _값글(새[len(옛):].lstrip(" /·")))
    return "%s %s 에서 %s 로" % (곳, _값글(옛), _값글(새))


def _줄요약(종류, 잎들, 새값, 개수, 글칸=(), 글길이=20):
    """새신호 한 줄의 (층, 요약). 층: 새 칸 · 빠진 칸 · 값이 다른 잎이 있으면 「값」, 글만 다르면 「글」."""
    if 종류 == "새 칸":
        return "값", "새 칸. %s" % _신호요약(새값)
    if 종류 == "빠진 칸":
        return "값", "빠진 칸. 새 판 산출에 없다"
    글들 = [e for e in 잎들 if _글잎(e, 글칸, 글길이)]
    값잎 = sorted([e for e in 잎들 if e not in 글들], key=lambda e: 0 if _수(e[2]) is not None else 1)
    글잎 = 글들
    고른 = (값잎 + 글잎)[:개수]
    남 = len(잎들) - len(고른)
    글 = "%s. %s%s" % ("값 다름" if 값잎 else "글만 다름", " / ".join(_잎글(e) for e in 고른), (" 외 %d곳" % 남) if 남 > 0 else "")
    if 값잎 and 글잎:
        글 += ". 글만 다른 곳 %d" % len(글잎)
    return ("값" if 값잎 else "글"), 글


def _열장부(판, 원, 열):
    """가정 원천 줄 원({기간 ID: 값})에서 열(FY2025 · 당기)과 같은 시점 칸. 낸다: (값, ID, 같은 시점인가). 같은 시점이 없으면 마지막 칸."""
    try:
        from 기간축 import 기간축 as _축                                       # noqa: PLC0415
        ids = _축(판.가정자료).ID
    except Exception:                                                      # noqa: BLE001
        ids = list(원)
    있는 = [(i, _수(원.get(i))) for i in ids if _수(원.get(i)) is not None]
    if not 있는:
        return None, None, False
    if 열:
        같 = [(i, v) for i, v in 있는 if i == 열 or re.sub(r"[AEF]$", "", i) == 열]
        if not 같 and 열 == "당기" and not 있는[-1][0].startswith("FY"):
            같 = [있는[-1]]
        if 같:
            return 같[0][1], 같[0][0], True
    return 있는[-1][1], 있는[-1][0], False


def _값영향(판, 칸, v):
    """새신호장부줄에 있는 칸이면 「값 - 같은 시점 가정 원천 장부」 와 엔진 기준 주주가치 대비 비중(세전). 모르면 None.
    판정 10회차 D10-2: 공정가치 열(FY2025)과 같은 시점 장부로 뺀다. 같은 시점 칸이 없으면 마지막 칸으로 빼고 「시점 다름」 을 적는다."""
    줄 = 새신호장부줄.get(칸)
    값 = _수(v.get("값")) if isinstance(v, dict) else _수(v)
    if not 줄 or 값 is None:
        return None
    단 = 판.금액단위
    배값, 배모 = _단위배.get((v.get("단위") if isinstance(v, dict) else None) or "원"), _단위배.get(단 or "")
    원 = (판.가정자료.get("원천") or {}).get(줄) if isinstance(판.가정자료.get("원천"), dict) else None
    열 = ("%s" % v["열"]) if isinstance(v, dict) and v.get("열") else None
    장부, 장id, 같은 = _열장부(판, 원, 열) if isinstance(원, dict) else (None, None, False)
    if not (배값 and 배모) or 장부 is None:
        return "장부(가정 원천 %s)나 단위를 몰라 값 영향을 세지 못했다" % 줄
    차 = 값 * 배값 / 배모 - 장부
    주 = _수((((_읽기(판.상("_raw/엔진_결과.json")) or {}).get("기준") or {}).get("주주가치")))
    이름 = "공정가치" if "공정가치" in 칸 else "값"
    시점 = "" if 같은 else ". 시점 다름: %s %s 말, 장부 %s" % (이름, 열 or "열 모름", re.sub(r"A$", "", 장id))
    세율 = (_설정(판, "새신호세율자리", {}) or {}).get(칸)
    return "값 - 장부(가정 원천 %s %s 칸 %s) = %s %s%s%s. 세전%s" % (
        줄, re.sub(r"A$", "", 장id), "{:,.0f}".format(장부), "{:+,.0f}".format(차), 단,
        ". 기준 주주가치 %s 의 %+.2f%%" % ("{:,.0f}".format(주), 차 / 주 * 100) if 주 else "", 시점,
        (". %s 세율을 함께 정한다" % 세율) if 세율 else "")


def _크기(판, 칸, v):
    """판정 10회차 K10-2. 값영향을 셀 수 없는 새 칸의 금액을 같은 해 가정 원천 줄과 견준 글(설정 `새신호견줄`). 모르면 None. 값영향이 아니다."""
    견 = (_설정(판, "새신호견줄", {}) or {}).get(칸)
    열들 = v.get("열") if isinstance(v, dict) else None
    if not (isinstance(견, dict) and 견.get("줄") and isinstance(열들, dict)):
        return None
    원 = (판.가정자료.get("원천") or {}).get(견["줄"]) if isinstance(판.가정자료.get("원천"), dict) else None
    배값, 배모 = _단위배.get(v.get("단위") or "원"), _단위배.get(판.금액단위 or "")
    if not (isinstance(원, dict) and 배값 and 배모):
        return None
    for c in [c for c in reversed(list(열들)) if c != "당기"] + (["당기"] if "당기" in 열들 else []):
        x = 열들.get(c)
        값 = _수(x.get("값")) if isinstance(x, dict) else None
        if 값 is None:
            continue
        장부, 장id, 같은 = _열장부(판, 원, c)
        if 장부 and 같은:
            금 = 값 * 배값 / 배모
            return "%s %s %s %s, %s %s 칸 %s 의 %.0f%%" % (
                ("%s" % (x.get("줄") or 칸)).replace(_화살, "-"), c, _수글(금), 판.금액단위, 견.get("이름") or "13번 %s" % 견["줄"],
                re.sub(r"A$", "", 장id), _수글(장부), abs(금) / abs(장부) * 100)
    return None


def _값영향없음까닭(판, 칸):
    """판정 11회차 D11-3. 값 층 새신호 줄에 값영향이 없는 까닭(설정 `새신호값영향없음까닭`). 칸이 표에 없으면 「_기본」, 시험을 못 했으면 「_시험못함」."""
    표 = _설정(판, "새신호값영향없음까닭", {}) or {}
    return 표.get(칸 if 칸 else "_시험못함") or 표.get("_기본") or "값영향을 세는 규칙이 없다"


def _줄번호자리(판, 단계이름, 잎들, 새값, 옛값):
    """판정 11회차 S11-3. 자리표에 없는 새신호 칸의 자리를 칸 안의 13번 줄 번호로 읽는다(「13번 n」). 칸 이름이 아니라 꼴로 읽는다.
    꼴 하나: 칸 값이 열쇠가 모두 숫자인 사전(소비처 · 원천근거처럼 13번 줄 번호를 열쇠로 둔 칸)이면 바뀐 잎의 첫 열쇠.
    꼴 둘: 칸 값이 항목 목록이면 바뀐 항목의 번호 칸(설정 `새신호줄번호자리` 의 항목칸: 번호 · 행).
    설정의 단계(13번 원천을 내는 단계)에서만 읽는다. 번호가 설정 최대보다 많으면 [](넓은 변화는 한 묶음으로 끌어오지 않는다)."""
    표 = _설정(판, "새신호줄번호자리", {}) or {}
    if 단계이름 not in (표.get("단계") or []):
        return []
    항목칸 = tuple(표.get("항목칸") or ())
    머리 = 표.get("머리") or "13번"
    숫 = lambda x: isinstance(x, (str, int)) and not isinstance(x, bool) and re.fullmatch(r"\d+", ("%s" % x).strip()) is not None   # noqa: E731
    숫사전 = lambda v: isinstance(v, dict) and v and all(숫(k) for k in v)                                                    # noqa: E731
    def 항목번호(항):
        return [("%s" % 항[c]).strip() for c in 항목칸 if isinstance(항, dict) and 숫(항.get(c))][:1]
    번 = []
    for 길, 옛, 새 in 잎들:
        if len(길) < 2:
            continue
        꼴, 이름 = 길[1]
        if 꼴 == "칸" and 숫(이름) and (숫사전(새값) or 숫사전(옛값)):
            번.append(("%s" % 이름).strip())
        elif 꼴 == "새항목":
            번 += 항목번호(새)
        elif 꼴 == "빠진항목":
            번 += 항목번호(옛)
        elif 꼴 in ("항목", "열") and isinstance(새값, list):
            for i, 항 in enumerate(새값):
                if (꼴 == "열" and isinstance(항, dict) and 항.get("열") == 이름) or (꼴 == "항목" and _항목이름(항, i) == 이름):
                    번 += 항목번호(항)
    번 = sorted(set(번), key=int)
    if not 번 or len(번) > int(표.get("최대") or 12):
        return []
    return ["%s %s" % (머리, n) for n in 번]


def 새신호싣기(판, 단계이름, 줄들):
    """`_회차실행/새신호.json` 에서 그 단계 줄을 줄들로 바꾼다(None · [] 이면 지운다). 파일이 비면 [] 로 둔다(돌았다는 표지)."""
    p = 판.상(새신호파일)
    옛 = _읽기(p, [])
    옛 = 옛 if isinstance(옛, list) else []
    새 = [x for x in 옛 if not (isinstance(x, dict) and x.get("단계") == 단계이름)] + list(줄들 or [])
    if 새 != 옛 or (줄들 is not None and not os.path.exists(p)):
        _쓰기(p, 새)


def 새신호값영향다시(판):
    """고침 33회(판정 19회차 한섬 N19-5). 새 판 시험은 원천 단계(엔진 앞)에서 돌아 값영향의 기준 주주가치를 지난 엔진 결과로 쟀다.
    가정을 바꿨다 되돌리면 바꾼 판의 주주가치로 잰 값영향(30.61%, 원래 29.96%)이 남았다. 엔진이 새로 돈 뒤 `값영향재료` 가 있는 줄을
    지금 엔진 결과 · 가정 원천으로 다시 잰다. 바뀐 것이 없으면 쓰지 않는다."""
    p = 판.상(새신호파일)
    옛 = _읽기(p, [])
    if not isinstance(옛, list):
        return
    새, 바꿈 = [], []
    for x in 옛:
        재 = x.get("값영향재료") if isinstance(x, dict) else None
        if isinstance(재, dict) and 재.get("칸"):
            영 = _값영향(판, 재["칸"], 재.get("값"))
            if 영 and 영 != x.get("값영향"):
                if x.get("값영향"):
                    바꿈.append((x.get("단계"), x["값영향"], 영))
                x = dict(x, 값영향=영)
        새.append(x)
    if 새 != 옛:
        _쓰기(p, 새)
    if 바꿈:
        def 고침(d):                                                   # 그 단계 보호 판정의 옛 판 글(넘긴몫 「옛 판 산출」 줄이 싣는다)에 든 옛 값영향도 바꾼다
            for 단, 옛글, 새글 in 바꿈:
                r = (d.get("단계") or {}).get(단) if isinstance(d.get("단계"), dict) else None
                for y in ((r, r.get("마지막판정")) if isinstance(r, dict) else ()):
                    o = y.get("옛판") if isinstance(y, dict) else None
                    if isinstance(o, dict) and isinstance(o.get("글"), str) and 옛글 in o["글"]:
                        o["글"] = o["글"].replace(옛글, 새글)
        판고치기(판, 고침)


def _신호비교(새, 기준, 새칸만, 보=None):
    """새 판 시험 산출과 기준을 맞댄다. 낸다: ([{칸, 종류, 잎}], 사람이 이미 고친 칸). 종류: 새 칸 · 값 다름 · 빠진 칸.
    보(A2 보정본)가 있으면 보정본에 이미 든 잎은 뺀다. 남는 잎이 없는 칸은 「사람이 이미 고침」 이다(O10-1)."""
    낸, 고침 = [], []
    for k in list(새) + [k for k in 기준 if k not in 새]:
        if k in 새 and k in 기준:
            if 새칸만 or 기준[k] == 새[k]:
                continue
            종류 = "값 다름"
        elif k in 새:
            if _빈값(새[k]):
                continue
            종류 = "새 칸"
        else:
            if 새칸만 or _빈값(기준[k]):
                continue
            종류 = "빠진 칸"
        잎들 = _잎차(기준.get(k, _없음), 새.get(k, _없음), (("칸", k),))
        if 보 is not None:
            남은 = [e for e in 잎들 if not _보정에있나(보, e)]
            if not 남은:
                고침.append(k)
                continue
            잎들 = 남은
        낸.append({"칸": k, "종류": 종류, "잎": 잎들})
    return sorted(낸, key=lambda x: ("새 칸", "값 다름", "빠진 칸").index(x["종류"])), 고침        # 새 칸을 먼저


def 새판시험(판, s, 명령, h):
    """보호 산출이 옛 판일 때 그 단계 도구를 출력 이름만 바꿔(`_회차실행/시험/<단계>/<이름>.새판시험.json`) 돌리고 지금 산출과 맞댄다.
    보호 산출은 읽기만 한다. 외부 호출은 막는다(OPENDART 키를 비우고 프록시를 닿지 않는 곳으로). 낸다: {결과 같음 · 다름 · 못함, 글, 산출, 기준, 신호}.
    기준: 보호 산출에 A2 사람 칸이 없으면 보호 산출 자신(도구 산출), 있으면 `_raw/도구원본/` 의 같은 이름(갈래가 옮긴 도구 원본),
    그것도 없으면 보호 산출에서 새 칸만 본다(보정본과 값을 맞대면 사람 고침이 섞인다).
    결과 같음: 판 표지 말고 기준(또는 도구원본)과 같다. 옛 판 경보를 내지 않는다(J9-2). 다름: 새 칸 · 다른 칸을 `새신호.json` 에 싣는다."""
    보 = s.보호(판)
    낸 = {"결과": "못함", "산출": None, "기준": None, "신호": []}
    def 못(까닭):
        낸["글"] = "시험 못 함(%s). 옛 판 산출의 새 신호를 모른다" % 까닭
        새신호싣기(판, s.이름, [{"단계": s.이름, "칸": None, "요약": 낸["글"], "값영향": None, "자리": [], "층": "값",
                               "값영향없음까닭": _값영향없음까닭(판, None)}])
        return 낸
    if len(보) != 1 or not 명령:
        return 못("보호 산출이 하나가 아니거나 도구 명령이 없다")
    p = 보[0]
    깃 = [i for i, a in enumerate(명령[:-1]) if a in _출력깃발 and _norm(명령[i + 1]) == _norm(p)]
    if not 깃 and s.시험출력 and not any(a in _출력깃발 for a in 명령):   # 판정 11회차 H11-2. 출력 자리가 없는 도구는 출력 깃발을 덧붙인다
        명령 = list(명령) + [s.시험출력, p]
        깃 = [len(명령) - 2]
    if not 깃:
        return 못("도구 명령에 출력 이름 자리가 없다")
    곳 = os.path.join(시험곳, 안전이름(s.이름))
    낼 = os.path.join(곳, os.path.basename(os.path.splitext(p)[0]) + ".새판시험.json").replace("\\", "/")
    낸["산출"] = 낼
    원본 = os.path.join(os.path.dirname(p), "도구원본", os.path.basename(p))
    보해, 원해 = 파일해시(판.상(p)), 파일해시(판.상(원본))
    기록곳 = 판.상(os.path.join(곳, "시험.json"))
    옛기록 = _읽기(기록곳)
    # 같은 입력이면 도구는 다시 돌리지 않고 지난 시험 산출을 쓴다. 맞대기(줄 꼴 · 보정본 견주기)는 늘 이번 판 코드로 다시 한다
    같은입력 = (isinstance(옛기록, dict) and 옛기록.get("입력해시") == h and 옛기록.get("보호해시") == 보해 and 옛기록.get("원본해시") == 원해
              and 판.있나(낼) and 옛기록.get("시험해시") == 파일해시(판.상(낼)))
    if not 같은입력:
        os.makedirs(판.상(곳), exist_ok=True)
        if 판.있나(낼):
            os.remove(판.상(낼))
        시명 = list(명령)
        시명[깃[0] + 1] = 낼
        막망 = "http://127.0.0.1:9"                                          # 닿지 않는 프록시. 시험이 밖으로 나가지 못하게
        더 = {"OPENDART_API_KEY": "", "HTTP_PROXY": 막망, "HTTPS_PROXY": 막망, "http_proxy": 막망, "https_proxy": 막망, "NO_PROXY": "", "no_proxy": ""}
        앞목록 = _raw목록(판)
        로그 = 판.상(os.path.join(곳, "시험.txt"))
        io.open(로그, "w", encoding="utf-8").write("# %s 새 판 시험 · %s · %s\n" % (s.이름, _지금(), " ".join(시명)))
        r = 바깥돌기(판, [sys.executable, "-X", "utf8", os.path.join(판.도구, 시명[0])] + 시명[1:], 로그=로그, 더환경=더)
        _해시기억.clear()
        바뀐 = sorted(k for k, v in _raw목록(판).items() if 앞목록.get(k) != v)
        if 바뀐:
            io.open(로그, "a", encoding="utf-8").write("\n경보: 시험이 _raw 맨 위 파일을 고쳤다: %s\n" % " · ".join(바뀐))
        if 파일해시(판.상(p)) != 보해:                                        # 보호 산출은 절대 덮지 않는다. 바뀌었으면 크게 알린다
            return 못("시험 뒤 보호 산출 %s 의 해시가 바뀌었다. 보존본이나 도구원본에서 되살린다" % p)
        m = _외부꼴.search(r["글"] or "")
        if m:
            return 못("외부 호출이 필요했다: %s. 로그 %s" % (m.group(0), os.path.relpath(로그, 판.폴더)))
        새 = _읽기(판.상(낼))
        if not isinstance(새, dict):
            return 못("시험 산출이 없다(rc %s · %s). 로그 %s" % (r["rc"], 끝줄(r["글"] or "")[:80], os.path.relpath(로그, 판.폴더)))
    새 = _시험뺌(_표지뺌(_읽기(판.상(낼))), s.시험뺄)
    보d, 원d = _시험뺌(_표지뺌(_읽기(판.상(p))), s.시험뺄), _시험뺌(_표지뺌(_읽기(판.상(원본))), s.시험뺄)
    사람 = isinstance(보d, dict) and any(k in 보d for k in A2사람칸)
    if not 사람 and isinstance(보d, dict):
        기준, 기이름, 새칸만 = 보d, p, False
    elif isinstance(원d, dict):
        기준, 기이름, 새칸만 = 원d, 원본, False
    else:
        기준, 기이름, 새칸만 = (보d if isinstance(보d, dict) else {}), p, True
    # 판정 10회차 O10-1. 기준이 도구원본이면 A2 보정본과도 맞대어, 보정본에 이미 든 몫(사람이 이미 고침)은 신호에서 뺀다
    보정 = 보d if (사람 and isinstance(보d, dict) and 기이름 == 원본) else None
    낸["기준"] = 기이름 + (" (새 칸만 맞댐)" if 새칸만 else "") + (" · 보정본 %s 과도 맞댐" % p if 보정 is not None else "")
    차들, 고침 = ([], []) if 새 == 기준 else _신호비교(새, 기준, 새칸만, 보정)
    고침글 = (". 보정본에 이미 든 칸 %d(사람이 이미 고침, 신호에서 뺌): %s" % (len(고침), " · ".join(고침))) if 고침 else ""
    if 새 == 기준 or (isinstance(원d, dict) and 새 == 원d) or not 차들 and 고침:
        낸["결과"] = "같음"
        낸["글"] = ("같음. 이번 판 도구 산출(%s)이 판 표지 말고 %s 와 같다. 보호는 그대로, 옛 판 경보는 내지 않는다" % (낼, 기이름 if 새 == 기준 else 원본)
                   if not 고침 else "같음. 이번 판 도구 산출(%s)이 %s 와 다른 몫은 모두 보정본 %s 에 이미 들었다. 보호는 그대로, 옛 판 경보는 내지 않는다" % (
                       낼, 기이름, p)) + 고침글
        새신호싣기(판, s.이름, None)
    else:
        개수 = int(_설정(판, "새신호요약항목수", 6) or 6)
        자리표 = _설정(판, "새신호자리", {}) or {}
        물음견줄 = _설정(판, "새신호물음견줄", {}) or {}
        줄들 = []
        for x in 차들:
            k = x["칸"]
            층, 요약 = _줄요약(x["종류"], x["잎"], 새.get(k), 개수, tuple(_설정(판, "새신호글칸", []) or []), int(_설정(판, "새신호글길이", 20) or 20))
            영 = _값영향(판, k, 새.get(k)) if x["종류"] == "새 칸" else None
            자리 = list(자리표.get(k) or []) or (_줄번호자리(판, s.이름, x["잎"], 새.get(k), 기준.get(k)) if 층 == "값" else [])   # S11-3. 표에 없으면 칸 안의 13번 줄 번호(값 층만)
            줄 = {"단계": s.이름, "칸": k, "요약": 요약, "값영향": 영, "자리": 자리, "층": 층}
            if 영:                                                          # 고침 33회(한섬 N19-5). 엔진을 다시 돈 뒤 같은 재료로 다시 잰다
                줄["값영향재료"] = {"칸": k, "값": 새.get(k)}
            if not 영 and 층 == "값":
                크 = _크기(판, k, 새.get(k))
                if not 크 and isinstance(새.get(k), list):                  # 새 물음 종류는 대응하는 새 칸의 크기를 빌린다(K10-2)
                    종들 = {"%s" % e[2].get("종류") for e in x["잎"] if isinstance(e[2], dict) and e[2].get("종류")}
                    크 = " · ".join("물음 %s: %s" % (종, c) for 종 in sorted(종들) if 물음견줄.get(종)
                                   for c in [_크기(판, 물음견줄[종], 새.get(물음견줄[종]))] if c) or None
                if 크:
                    줄["크기"] = 크
            if 층 == "값" and not 영:                                       # 판정 11회차 D11-3. 값 층인데 값영향이 없으면 그 까닭
                줄["값영향없음까닭"] = _값영향없음까닭(판, k)
            줄들.append(줄)
        낸["결과"] = "다름"
        낸["신호"] = 줄들
        낸["글"] = ("다름. 이번 판 도구 산출 %s 를 %s 와 맞대니 새 산출에만 있거나 값이 다른 칸 %d(글만 다른 칸 %d): %s. 사람이 옮길지 정한다(목록 %s)" % (
            낼, 기이름, len(줄들), sum(1 for x in 줄들 if x["층"] == "글"),
            " · ".join("%s(%s)" % (x["칸"], x["요약"].split(".")[0]) for x in 줄들[:8]) or "없음", 새신호파일)
            if 줄들 else "다름. 이번 판 도구 산출 %s 가 %s 와 다르나 새 칸은 없다(보정본과는 새 칸만 맞댔다)" % (낼, 기이름)) + 고침글
        for x in 줄들:
            if x.get("값영향"):
                낸["글"] += ". %s: %s" % (x["칸"], x["값영향"])
        새신호싣기(판, s.이름, 줄들)
    if 같은입력:
        낸["글"] += " (같은 입력, 지난 시험 산출을 씀)"
    _쓰기(기록곳, {"때": _지금(), "입력해시": h, "보호해시": 보해, "원본해시": 원해, "시험해시": 파일해시(판.상(낼)),
                 "낸": dict(낸, 신호줄=낸["신호"])})
    return 낸


보존목록 = "보존.json"          # 판정 7회차 O7-2 · K7-2. `_회차실행/보존.json`: [{단계, 원래, 보존}]. --다시 가 덮기 전에 남긴 판단 산출
판표지키 = "회차실행판"        # 판정 7회차 H7-6. 보호 단계 산출 안에 이 실행기가 찍는 판 표지 {단계, 도구지문, 키트판, 지은때}


def _사람확정(d):
    """산출 dict 의 최상위 「상태」 가 「초안」 이 아닌 값이면 사람 확정판(합류의 매출구분판정 「확정」 따위)."""
    return isinstance(d, dict) and d.get("상태") not in (None, "", "초안")


def _막까닭(판, s, rec, p):
    """보호할 산출 p 를 덮으면 안 되는 까닭(없으면 None). 보호 표지 · 지은 기록 없음 · 지은 뒤 고쳐짐 · 사람 확정판."""
    if not 판.있나(p):
        return None
    표지 = s.보호표지(판, p)
    지난 = ((rec or {}).get("산출") or {}).get(_norm(p))
    if 표지:
        return 표지
    if 지난 is None:
        return "이 실행기가 지은 기록이 없다"
    if 지난 != 파일해시(판.상(p)):
        return "지은 뒤 고쳐졌다"
    d = _읽기(판.상(p))
    if _사람확정(d):                                                    # 지은 그대로여도 사람이 확정한 판은 덮지 않는다
        return "사람 확정판(상태 %s)" % d.get("상태")
    return None


def _보존이름(판, rec, p):
    """`<이름>.<옛 지문 또는 시각>.보존.json`. 지문은 파일 안 판 표지, 아니면 이 파일을 지은 기록의 도구 지문, 둘 다 없으면 시각."""
    d = _읽기(판.상(p))
    표 = d.get(판표지키) if isinstance(d, dict) and isinstance(d.get(판표지키), dict) else {}
    지난 = ((rec or {}).get("산출") or {}).get(_norm(p))
    표지문 = 표.get("도구지문") or ((rec or {}).get("도구지문") if 지난 and 지난 == 파일해시(판.상(p)) else None)
    꼬리 = 표지문[:10] if 표지문 else datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    뿌리 = os.path.splitext(p)[0]
    낼 = "%s.%s.보존.json" % (뿌리, 꼬리)
    if 판.있나(낼) and 파일해시(판.상(낼)) != 파일해시(판.상(p)):
        낼 = "%s.%s_%s.보존.json" % (뿌리, 꼬리, datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    return 낼


def 보존하기(판, s, rec, p, 까닭):
    """판정 7회차 O7-2 · K7-2. --다시 로 보호 산출 p 를 덮기 전에 지금 파일을 보존 이름으로 복사하고 `_회차실행/보존.json` 에 싣는다.
    같은 내용을 이미 남겼으면 다시 복사하지 않는다. 낸다: 보존 경로(판 폴더 기준)."""
    목록곳 = os.path.join(판.폴더, 작업곳, 보존목록)
    목록 = _읽기(목록곳, [])
    목록 = 목록 if isinstance(목록, list) else []
    h = 파일해시(판.상(p))
    for x in 목록:
        if isinstance(x, dict) and x.get("원래") == p and x.get("해시") == h and x.get("보존") and 판.있나(x["보존"]) \
                and 파일해시(판.상(x["보존"])) == h:
            return x["보존"]
    낼 = _보존이름(판, rec, p)
    shutil.copy2(판.상(p), 판.상(낼))
    목록.append({"단계": s.이름, "원래": p, "보존": 낼, "때": _지금(), "까닭": 까닭, "해시": h})
    _쓰기(목록곳, 목록)
    return 낼


def 옮길칸(판, 보존, 원래):
    """판정 8회차 N8-1 · O8-2. --다시 로 덮은 뒤 보존본에만 있고 새 산출에 없는 최상위 칸. 낸다: [{키, 개수}]. 사람이 옮길 후보 목록이다(도구는 옮기지 않는다).
    개수는 그 칸이 목록 · 사전이면 길이, 아니면 1. 이 실행기의 판 표지 칸은 뺀다."""
    옛 = _읽기(판.상(보존)) if 판.있나(보존) else None
    새 = _읽기(판.상(원래)) if 판.있나(원래) else None
    if not (isinstance(옛, dict) and isinstance(새, dict)):
        return []
    # 판정 9회차 K9-4 · S9-5. 사람 칸만, 비지 않은 것만. 도구가 다시 내는 칸(`*_도구`: 주의_도구 · 소계대조_도구 · 소비처_도구)과
    # 빈 칸(「확인불가 0」 · 「보정 0」)은 옮길 것이 없다
    낸 = [{"키": k, "개수": len(v) if isinstance(v, (list, dict)) else 1, "까닭": "보존본에만 있다"} for k, v in 옛.items()
          if k not in 새 and k != 판표지키 and not k.endswith(도구칸꼬리) and not _빈값(v)]
    # 판정 10회차 O10-1. 새 산출에도 있는 칸이라도 사람이 고친 칸(도구원본과 보존본이 다르다)이 새 산출과 다르면 싣는다.
    # 값 칸이 아닌 글 · 목록 칸(공급자금융 지급기일)도 싣는다. 도구원본이 없으면 사람이 고친 칸을 가리지 못해 종전대로 둔다
    원 = _읽기(판.상(os.path.join(os.path.dirname(원래), "도구원본", os.path.basename(원래))))
    if isinstance(원, dict):
        for k, v in 옛.items():
            if (k in 새 and k in 원 and k != 판표지키 and not k.endswith(도구칸꼬리) and not _빈값(v)
                    and 원[k] != v and 새[k] != v):
                하위 = _옮길하위(k, 원[k], v, 새[k])                       # 판정 11회차 O11-2. 무엇이 다른지 하위 칸 경로와 전후 값
                수 = int(_설정(판, "옮길칸하위수", 6) or 6) if 판 is not None else 6
                낸.append(dict({"키": k, "개수": len(v) if isinstance(v, (list, dict)) else 1,
                               "까닭": "사람이 고친 칸(도구원본과 보존본이 다르다)이 새 산출과 다르다"},
                              **({"하위": 하위[:수], "하위수": len(하위)} if 하위 else {})))
    return 낸


def _경로글(길):
    """잎 길을 「칸.칸[열].칸」 꼴 글로."""
    글 = ""
    for 꼴, 이름 in 길:
        이름 = ("%s" % 이름).replace(_화살, "-")
        if 꼴 == "칸":
            글 += ("." if 글 else "") + 이름
        else:
            글 += "[%s%s]" % ({"새항목": "새 항목 ", "빠진항목": "빠진 항목 "}.get(꼴, ""), 이름)
    return 글


def _옮길하위(k, 원, 사람, 새):
    """판정 11회차 O11-2. 사람이 고친 칸(도구원본 원 · 보존본 사람)에서 사람이 바꾼 하위 칸 가운데 새 산출과 다른 것.
    낸다: [{길, 보존본, 새산출}]. 길은 칸 이름 다음 첫 하위 칸까지(목록이면 열 · 항목을 붙인다)로 묶는다. 키 빈칸 차이는 같게 본다."""
    뿌리 = (("칸", k),)
    낸, 본 = [], set()
    def 글(v):
        if isinstance(v, list) and all(not isinstance(x, (list, dict)) for x in v):
            return "[%s]" % _값글(v, 40)
        return _값글(v, 40)
    for 길, 옛잎, 사잎 in _잎차(_꼴맞춤(원), _꼴맞춤(사람), 뿌리):
        묶 = list(뿌리)
        for 마디 in 길[1:]:
            묶.append(마디)
            if 마디[0] in ("칸", "새항목", "빠진항목"):
                break
        묶 = tuple(묶)
        if 묶 in 본:
            continue
        본.add(묶)
        if 묶[-1][0] in ("새항목", "빠진항목"):
            목 = _보정따라({k: _꼴맞춤(새)}, 묶[:-1])[0]
            항 = 사잎 if 묶[-1][0] == "새항목" else 옛잎
            있음 = isinstance(목, list) and _덤프(항) in {_덤프(x) for x in 목}
            if (묶[-1][0] == "새항목") == 있음:
                continue
            낸.append({"길": _경로글(묶), "보존본": 글(항) if 묶[-1][0] == "새항목" else "없음(사람이 뺌)",
                      "새산출": "없음" if 묶[-1][0] == "새항목" else 글(항)})
            continue
        사값 = _보정따라({k: 사람}, 묶)[0]
        새값 = _보정따라({k: 새}, 묶)[0]
        if 사값 is not _없음 and 새값 is not _없음 and _꼴맞춤(사값) == _꼴맞춤(새값):
            continue
        낸.append({"길": _경로글(묶), "보존본": 글(사값), "새산출": 글(새값)})
    return 낸


도구칸꼬리 = "_도구"        # 판정 9회차 K9-4. 갈래가 도구 산출 칸을 옮겨 둔 이름(주의_도구 · 소계대조_도구 · 소비처_도구). 사람 칸이 아니다


def _빈값(v):
    """None · 빈 글 · 빈 목록 · 빈 사전."""
    return v is None or (isinstance(v, (str, list, dict, tuple)) and len(v) == 0)


def 옮길칸싣기(판, 보존, 칸):
    """보존 목록(`_회차실행/보존.json`)에서 그 보존본 줄에 `옮길칸` 을 싣는다."""
    목록곳 = os.path.join(판.폴더, 작업곳, 보존목록)
    목록 = _읽기(목록곳, [])
    if not isinstance(목록, list):
        return
    for x in 목록:
        if isinstance(x, dict) and x.get("보존") == 보존:
            x["옮길칸"] = 칸
    _쓰기(목록곳, 목록)


def 옛판경보들(d, 때=False):
    """진행판 dict 에서 [(단계, 옛판 dict)] 를 낸다. 보호 판정(그 단계의 기록 또는 끝난 기록에 덧붙인 `마지막판정`)에 실린 것만.
    때가 참이면 [(단계, 옛판 dict, 그 판정의 시작 때)]."""
    낸 = []
    for 이름, r in ((d or {}).get("단계") or {}).items():
        if not isinstance(r, dict):
            continue
        x = r.get("마지막판정") if isinstance(r.get("마지막판정"), dict) else r
        if x.get("상태") == "보호" and isinstance(x.get("옛판"), dict):
            낸.append((이름, x["옛판"], x.get("시작") or x.get("끝")) if 때 else (이름, x["옛판"]))
    return 낸


def _동인원천명령(판):
    if 판.국가 == "US":
        a = ["동인원천.py", "--미국", "_raw/companyfacts.json", "--가정", 판.가정]
        if 판.금액단위 in ("달러", "천달러", "백만달러"):
            a += ["--원천통화단위", 판.금액단위]
    else:
        a = ["동인원천.py", "--가정", 판.가정]
    if getattr(판, "원가줄", None):                                   # 판정 11회차 H11-2. 손으로 준 --원가줄 을 다시 돌릴 때 넘긴다
        a += ["--원가줄", 판.원가줄]
    return a


def _붓기앞(판):
    """2026-12-03 결함대장 26. 템플릿 견본(근거 · 원천근거 · 방향선언)이 남은 채 붓는지 키 이름으로 알린다(붓기는 그대로 돈다)."""
    try:
        import 가정열맞춤 as _열                                   # noqa: PLC0415
        남 = _열.견본남음(_읽기(판.상(판.가정), {}) if 판.가정 else None, 판.폴더)
    except Exception:                                            # noqa: BLE001
        return
    if 남:
        print("  [붓기 앞 경보] 템플릿 견본이 남은 키 %d개. 회사 근거로 바꾸거나 쓰지 않는 줄이면 지운다"
              "(13번에 「(출처)」 자리표시가 찍히고 붓기 잔여로 남는다 · `가정열맞춤.py <가정> --견본`)" % len(남))
        for x in _열.견본글(남):
            print("    " + x)


def _마감앞(판, 언어="ko"):
    자 = 판.자리(언어)
    for p in (자["마감"], 자["마감글"], 자["워크북"], 자["워크북"] + ".좌표지도.json"):   # 짝 지도도 — 구조를 바꾼 뒤 옛 지도가 남지 않게(N5)
        if 판.있나(p):
            os.remove(판.상(p))


def _마감뒤(판, rc, 쓰기, 언어="ko"):
    자 = 판.자리(언어)
    짝 = 판.상(자["워크북"] + ".좌표지도.json")
    원 = 판.상(자["부음"] + ".좌표지도.json")
    if 판.있나(자["워크북"]) and not os.path.exists(짝) and os.path.exists(원):
        with open(원, "rb") as f:
            b = f.read()
        with open(짝, "wb") as f:
            f.write(b)
        쓰기("짝 좌표 지도를 워크북 곁에 두었다 — %s" % os.path.basename(짝))
    return rc


# ── 내부 단계

def _주가내부(판, 쓰기):
    if 판.국가 == "US":
        return _미국주가(판, 쓰기)
    if 판.국가 != "KR":
        쓰기("미구현 — 관할 %s 의 일봉을 받는 길이 없다. 레터_주가.csv(「#」 주석 · date,close)를 따로 둔다" % 판.국가)
        return 미구현
    if not 판.종목:
        쓰기("--종목(국내 6자리)이 없다")
        return 입력오류
    기 = datetime.date.fromisoformat(판.T)
    시작 = (기 - datetime.timedelta(days=int(판.옵션.get("주가일수") or 430))).strftime("%Y%m%d")
    # 1.1.2(P5) — 창 끝은 평가기준일(T)이다. 오늘로 받으면 T 뒤 거래일이 레터_주가.csv 에 섞여 평가기준일 뒤 정보가 재료에 든다.
    #   T 뒤 주가가 필요한 회차(평가기준일 뒤의 주가 경로를 일부러 보는 판)만 `--옵션 주가뒤포함=1`
    뒤포함 = ("%s" % (판.옵션.get("주가뒤포함") or "")).strip() not in ("", "0", "아니오", "false")
    끝 = (datetime.date.today() if 뒤포함 else min(datetime.date.today(), 기)).strftime("%Y%m%d")
    r = 도구돌기(판, ["naver_price.py", "--ticker", 판.종목, "--domestic", "--일봉", "--부터", 시작, "--까지", 끝], 담기=True)
    쓰기(r["글"].rstrip()[-400:])
    p = 판.상(os.path.join("_raw", "peers", "sise_%s_day_%s_%s.json" % (판.종목, 시작, 끝)))
    줄 = _읽기(p)
    if 줄 and not 뒤포함:
        T8 = 기.strftime("%Y%m%d")
        줄 = [x for x in 줄 if ("%s" % x[0]).replace("-", "")[:8] <= T8]
    if not 줄:
        쓰기("주가를 받지 못했다 — 비슷한 값으로 메우지 않는다")
        return 발견
    with io.open(판.상("레터_주가.csv"), "w", encoding="utf-8-sig") as f:
        f.write("# %s 일별 시세. 출처 공공데이터포털 금융위원회 주식시세정보 %s (일봉 · 권리 사건 조정). 조회일 %s\n"
                % (판.종목, 판.종목, datetime.date.today().isoformat()))
        f.write("date,close\n")
        for d, c in 줄:
            f.write("%s,%s\n" % (d, c))
    쓰기("레터_주가.csv — %d일 (%s ~ %s)" % (len(줄), 줄[0][0], 줄[-1][0]))
    return 통과


def _지수해당(판):
    if not (판.F and 판.T) or 판.F >= 판.T:
        return "날짜 하나 판(재무기준일 = 평가기준일) — 시장 변동을 견줄 사이 기간이 없다"
    if 판.국가 not in ("KR", "US"):
        return "관할을 모른다 — --국가 KR|US"
    return None


def _미국주가(판, 쓰기):
    """1.1.11. 미국 종목 일봉(공식 창구 Alpha Vantage · 대표 지수 대신 SPY 와 같은 창구 · `갭해석.지수받기`)을 레터_주가.csv 에. 창은 평가기준일 앞 430일부터 평가기준일까지
    (T 뒤 거래일은 싣지 않는다 — `주가뒤포함=1` 이면 오늘까지). 이 파일로 평가 종가가 평가기준일 앞 마지막 거래일의 값인지 볼 수 있다
    (실측: 실적 발표 다음 날을 평가기준일로 둔 회차가 전날 종가를 「평가기준일 종가」로 찍었다). 받지 못하면 발견(비슷한 값으로 메우지 않는다)."""
    import urllib.parse                                         # noqa: PLC0415
    import urllib.request                                       # noqa: PLC0415
    if not 판.종목:
        쓰기("--종목(미국 티커)이 없다")
        return 입력오류
    기 = datetime.date.fromisoformat(판.T)
    시작 = 기 - datetime.timedelta(days=int(판.옵션.get("주가일수") or 430))
    뒤포함 = ("%s" % (판.옵션.get("주가뒤포함") or "")).strip() not in ("", "0", "아니오", "false")
    끝 = datetime.date.today() if 뒤포함 else min(datetime.date.today(), 기)
    # 2026-11-29 — 공식 창구(`시세창구.py` — Alpha Vantage 일봉 · 분할 조정). 종전 야후 창구는 robots.txt 가 자동 접근을 금지한다
    import 시세창구 as _창                                       # noqa: PLC0415
    try:
        rows, _사건 = _창.미국일별(판.종목, 시작.strftime("%Y%m%d"), 끝.strftime("%Y%m%d"))
    except (_창.키없음, _창.받기실패) as e:
        쓰기("주가를 받지 못했다 — %s (비슷한 값으로 메우지 않는다)" % e)
        return 발견
    줄 = [("%s-%s-%s" % (d[:4], d[4:6], d[6:]), float(c)) for d, c in rows]
    if not 줄:
        쓰기("주가를 받지 못했다 — 빈 응답(비슷한 값으로 메우지 않는다)")
        return 발견
    with io.open(판.상("레터_주가.csv"), "w", encoding="utf-8-sig", newline="\n") as f:
        f.write("# %s 일별 시세. 출처 Alpha Vantage TIME_SERIES_DAILY %s (일봉 · 분할 조정). 조회일 %s\n"
                % (판.종목, 판.종목, datetime.date.today().isoformat()))
        f.write("date,close\n")
        for 날, 값 in 줄:
            f.write("%s,%s\n" % (날, 값))
    쓰기("레터_주가.csv — %d일 · 마지막 %s %s" % (len(줄), 줄[-1][0], 줄[-1][1]))
    return 통과


# 미국시험 9회 8회차 처리 9. 지수 단계는 한도 실패(무료 키 하루 25회)를 기억하지 않아 사슬을 돌 때마다 다시 불러 매번 한도로 실패했다
#   (KO · MCD · PG c2~c6). 같은 날 같은 입력으로 한도에 걸렸으면 다시 부르지 않고 그 실패를 그대로 적는다. 날이 바뀌거나 입력이 바뀌면 다시 부른다.
#   기록은 `_raw/` 맨 위가 아니라 아래 폴더에 둔다(맨 위 파일은 다른 단계의 `_raw/*` 입력 해시에 든다)
지수실패기록 = "_raw/지수받기/한도실패.json"
# 미국시험 15회 새 9. 성공도 기억하지 않아 같은 날 같은 입력으로 사슬마다 Alpha Vantage 를 다시 불러 무료 한도를 먼저 써 버렸다(CAT c2 · c3 성공 뒤 c4 한도).
#   같은 날 같은 입력으로 받았고 그때 쓴 파일이 같은 줄 수로 남아 있으면 다시 부르지 않는다. 날 · 입력이 바뀌거나 파일이 없어지면 다시 부른다
지수성공기록 = "_raw/지수받기/성공.json"
_지수한도꼴 = r"하루 한도|25 requests per day|(?i:rate limit|daily limit|API call frequency)"   # 판단값은 회차실행설정.json 지수한도실패꼴. 이것은 파일에 없을 때 기본값


def _지수입력(판, 가):
    """지수 받기의 입력(관할 · 재무기준일 · 평가기준일 · 지수 설정). 같은 날 이것이 같으면 같은 요청이다."""
    import 갭해석 as _G                                         # noqa: PLC0415
    import 기준일 as _기                                        # noqa: PLC0415
    관 = _G.관할(가)
    설 = ((_G.설정().get("시장변동") or {}).get("지수") or {}).get(관)
    return {"관할": 관, "재무기준일": _기.재무기준일(가).isoformat(), "평가기준일": _기.평가기준일(가).isoformat(),
            "지수설정": 설 if isinstance(설, dict) else None}


def _지수내부(판, 쓰기):
    """1.1.3(A1) — 표시통화 시장의 대표 지수 일봉(국내 KOSPI · 미국 S&P 500 — 갭해석설정.json)을 회사 폴더의 레터_지수.csv 에. 받지 못하면 발견(비슷한 값으로 메우지 않는다)."""
    # 한도 실패(판단값 `지수한도실패꼴`)는 `지수실패기록` 에 날 · 입력과 함께 남기고, 같은 날 같은 입력이면 다시 부르지 않는다
    오늘 = datetime.date.today().isoformat()
    기록p = 판.상(지수실패기록)
    입력 = None
    try:
        import 갭해석 as _G                                     # noqa: PLC0415
        with io.open(판.상(판.가정), encoding="utf-8") as f:
            가 = json.load(f)
        입력 = _지수입력(판, 가)
        앞 = _읽기(기록p, {})
        if isinstance(앞, dict) and 앞.get("날") == 오늘 and 앞.get("입력") == 입력:
            쓰기("지수를 받지 못했다 \u2014 %s(오늘 %s 같은 입력으로 이미 한도에 걸려 다시 부르지 않았다. 날이 바뀌거나 입력이 바뀌면 다시 부른다. "
               "오늘 다시 부르려면 %s 를 치운다)" % (앞.get("까닭") or "한도", 앞.get("시각") or 오늘, 지수실패기록))
            return 발견
        성 = _읽기(판.상(지수성공기록), {})
        if isinstance(성, dict) and 성.get("날") == 오늘 and 성.get("입력") == 입력 and 성.get("파일"):
            try:
                with io.open(판.상(성["파일"]), encoding="utf-8-sig") as f:
                    남은 = sum(1 for z in f if z.strip() and not z.startswith("#")) - 1        # 머리 date,close 를 뺀 줄 수
            except OSError:
                남은 = None
            if 남은 is not None and 남은 == 성.get("줄"):
                쓰기("레터_지수.csv: %d일(오늘 %s 같은 입력으로 이미 받아 다시 부르지 않았다. 날이 바뀌거나 입력이 바뀌면 다시 부른다. "
                   "오늘 다시 받으려면 %s 를 치운다)" % (남은, 성.get("시각") or 오늘, 지수성공기록))
                return 통과
        p, n = _G.지수받기(가, 판.상("."))
        try:
            os.makedirs(os.path.dirname(판.상(지수성공기록)), exist_ok=True)
            with io.open(판.상(지수성공기록), "w", encoding="utf-8") as f:
                json.dump({"날": 오늘, "시각": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "입력": 입력,
                           "파일": os.path.relpath(p, 판.상(".")), "줄": n}, f, ensure_ascii=False, indent=1)
        except OSError:
            pass
    except Exception as e:                                       # noqa: BLE001
        글 = "%s" % e
        if 입력 is not None and re.search(_설정(판, "지수한도실패꼴", _지수한도꼴), 글):
            os.makedirs(os.path.dirname(기록p), exist_ok=True)
            with io.open(기록p, "w", encoding="utf-8") as f:
                json.dump({"날": 오늘, "시각": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "입력": 입력, "까닭": 글}, f, ensure_ascii=False, indent=1)
        쓰기("지수를 받지 못했다 \u2014 %s" % 글)
        return 발견
    쓰기("레터_지수.csv \u2014 %d일 \u2192 %s" % (n, p))
    return 통과


def _꾸러미내부(판, 쓰기):
    쓰기("지금 쓸 수 있는 것: 원천넣기(원천축적.py 넣기) · 조사넣기(조사축적.py 넣기) 단계가 공용 캐시에 쌓는다.")
    쓰기("미구현 — 꾸러미 내보내기(회사 × 기준일 단위 · 원천 · 조사 갈래 산출 · 시장 자료 · 매크로 · 리포트 축 · 목록.json)는 규격 v0 만 섰다(종료 코드 3)")
    return 미구현


def _종목필요(판):
    if not 판.종목:
        return "--종목(국내 6자리 · 미국 티커)이 없다"
    if 판.국가 not in ("KR", "US"):
        return "관할을 모른다 — --국가 KR|US"
    return None


요약원고 = {"en": "_raw/요약원고.en.json"}      # 영어 저자 글(갈래 W_요약원고 가 쓴다). 없으면 영어판을 짓지 않는다
영문판키트 = (_읽기(os.path.join(여기, os.pardir, "버전.json")) or {}).get("edition") == "en"   # us10 · us11: 영문판 키트의 ko 워크북은 마감에서 영문으로 바뀐다
언어말 = {"ko": "영문 변환 본판" if 영문판키트 else "한국어판", "en": "영어판"}


def _언해당(판, 언어):
    """그 언어의 워크북 단계가 이 실행에서 도나. 돌면 None, 아니면 까닭(해당없음)."""
    if 언어 not in 판.언어들:
        if 영문판키트 and 언어 == "en":
            # us11: 영문판 키트에서 「영어판을 짓지 않는다(--언어 ko)」 는 영어 워크북이 없다는 말로 읽혔다. 본판이 영문으로 바뀌는 것을 함께 적는다
            # 「--언어 ko」 표기가 영어 워크북을 한국어판으로 읽게 했다. 표기를 빼고 본판이 영문이라는 것을 먼저 적는다
            return "영문판 키트라 본판 워크북이 마감에서 영문으로 바뀐다. 따로 짓는 영어판(짓기/en/)은 없다"
        return "이 실행은 %s을 짓지 않는다(--언어 %s)" % (언어말[언어], 판.옵션.get("언어") or "ko")
    if 언어 in 요약원고 and not 판.있나(요약원고[언어]):
        return "영어 원고(%s)가 없다. 영어 요약 글을 지을 수 없어 영어판을 짓지 않는다(원고는 갈래 W_요약원고 가 쓴다)" % 요약원고[언어]
    return None


def _키트파일(판, *길):
    """키트가 싣는 파일(도구 폴더의 부모 아래)의 경로. 회사 폴더에 키트가 펴져 있으면 폴더 상대 경로와 같다."""
    return os.path.join(os.path.dirname(판.도구), *길)


def _요약입력(판, 언어):
    """요약글.py 가 읽는 것: 「한계」 구획의 재료 · 판단값 · 언어별 문장 틀 · 영어 원고. 영어판은 한국어판도 지어 맞대므로 한국어 틀도 읽는다."""
    낸 = [("_raw/%s" % x, "파일", False) for x in ("자체검사.txt", "넘긴몫.json", "모순장부.json", "기법검토.json", "정합경로.json")]
    낸 += [(os.path.join(판.도구, x), "파일", False) for x in ("요약글설정.json", "요약시트설정.json")]
    낸 += [(_키트파일(판, "templates", 언, "요약글.json"), "파일", False) for 언 in sorted({"ko", 언어})]
    if 언어 in 요약원고:
        낸.append((요약원고[언어], "파일", False))
    return 낸


def _붓기입력(판, 언어):
    """붓기가 읽는 것: 스캐폴드 짝 · 0번 요약의 글과 설정 · 14번 결합 구획과 17번의 재료. 요약 글이나 재료를 다시 지으면 붓기도 다시 돈다."""
    자 = 판.자리(언어)
    낸 = [(자["틀"], "파일", True), (자["지도"], "파일", True), (자["요약글"], "파일", False)]
    낸 += [(os.path.join(판.도구, x), "파일", False) for x in ("요약시트설정.json", "요약글설정.json")]
    낸 += [(_키트파일(판, "templates", 언어, x), "파일", False) for x in ("요약시트.json", "요약글.json")]
    if 언어 != "ko":                                   # 영어판 붓기는 시트라벨 사전으로 도구 글을 옮기고, 16번 글은 영어 원고에서 읽는다
        낸 += [(_키트파일(판, "templates", 언어, "시트라벨.json"), "파일", False)]
    낸 += [("_raw/%s" % x, "파일", False) for x in ("동인지도.json", "변수카드.json", "결합민감도.json")]
    return 낸


def _워크북단계(언어):
    """언어 하나의 워크북 단계: {짓기, 요약글, 붓기, 마감, 대조, 요약검사}. 영어 단계는 이름 앞에 「영어」가 붙고 한국어 단계의 이름을 별명으로 가진다."""
    영 = 언어 != "ko"
    머, 꼬 = ("영어", " · 영어판") if 영 else ("", "")
    깃 = ["--언어", 언어] if 영 else []
    J = lambda 판: 판.자리(언어)                                        # noqa: E731
    해 = lambda 판: _언해당(판, 언어)                                    # noqa: E731
    별 = lambda 이름, *더: ((이름,) if 영 else ()) + tuple(더)            # noqa: E731
    return {
        "짓기": 단계(머 + "짓기", "스캐폴드 짓기(생성기) — 가정의 기간 · 구조로" + 꼬, 엑셀=True, 해당=해, 별명=별("짓기"),
                   명령=lambda 판: ["스캐폴드짓기.py", 판.가정, J(판)["곳"]] + 깃,
                   # 대한유화 8차 갈래 wb10: 생성기가 입히는 언어 사전(시트라벨 · 요약시트)을 바꾸면 영어판 스캐폴드도 다시 짓는다
                   # 판정 2회차 2번: 한국어판 짓기도 templates/ko/요약시트.json 을 읽는다(배치_납품.언어입히기). 각 언어 짓기는 그 언어 폴더만 잰다
                   입력=lambda 판: _가(판, "값") + [(_키트파일(판, "templates", 언어, x), "파일", False) for x in ("시트라벨.json", "요약시트.json")],
                   산출=lambda 판: [J(판)["틀"], J(판)["지도"]]),
        "요약글": 단계(머 + "요약글", "0번 요약에 실을 글 짓기(요약글.py · 불통은 납품관문이 막는다)" + 꼬, 허용=(0, 1), raw전체=True, 해당=해,
                    별명=별("요약글"), 명령=lambda 판: ["요약글.py", 판.가정] + 깃,
                    입력=lambda 판: _가(판) + _요약입력(판, 언어), 산출=lambda 판: [J(판)["요약글"]]),
        "붓기": 단계(머 + "붓기", "가정 · 요약 글 · 재료를 스캐폴드에 붓기" + 꼬, 엑셀=True, 허용=(0, 1), 해당=해, 별명=별("붓기"),
                   명령=lambda 판: ["붓기.py", J(판)["틀"], 판.가정, J(판)["부음"], "--보고", J(판)["보고"]]
                   + (["--경보무시"] if 판.옵션.get("붓기경보무시") else []),
                   입력=lambda 판: _가(판) + _붓기입력(판, 언어),
                   산출=lambda 판: [J(판)["부음"], J(판)["보고"]], 부산출=lambda 판: [J(판)["부음"] + ".좌표지도.json"],
                   앞=None if 영 else _붓기앞),
        "마감": 단계(머 + "마감", "워크북 마감(재계산 · 판정 · 도구 기입 · 서식) → 평가 모델 파일" + 꼬, 엑셀=True, 허용=(0, 1), 해당=해,
                   별명=별("마감", "재계산") if 영 else ("재계산",),
                   명령=lambda 판: ["워크북마감.py", J(판)["부음"], 판.가정, "--낼", J(판)["워크북"], "--출력", J(판)["마감글"]],
                   입력=lambda 판: _가(판) + [(J(판)["부음"], "파일", True)],
                   산출=lambda 판: [J(판)["워크북"], J(판)["마감"], J(판)["마감글"]], 부산출=lambda 판: [J(판)["워크북"] + ".좌표지도.json"],
                   앞=lambda 판: _마감앞(판, 언어), 뒤=lambda 판, rc, 쓰기: _마감뒤(판, rc, 쓰기, 언어)),
        "대조": 단계(머 + "대조", "워크북 ↔ 엔진 대조" + 꼬, 엑셀=True, 허용=(0, 1), raw전체=True, 해당=해, 별명=별("대조"),
                   명령=lambda 판: ["대조.py", J(판)["워크북"], 판.가정, "--출력", J(판)["대조"]],
                   입력=lambda 판: _가(판) + [(J(판)["워크북"], "파일", True)], 산출=lambda 판: [J(판)["대조"]]),
        "요약검사": 단계(머 + "요약검사", "요약 글 관문(요약글.py --검사 · 쓰지 않는다 · 불통은 납품관문이 막는다)" + 꼬, 허용=(0, 1), raw전체=True,
                     해당=해, 별명=별("요약검사"), 명령=lambda 판: ["요약글.py", 판.가정] + 깃 + ["--검사"],
                     입력=lambda 판: _가(판) + _요약입력(판, 언어) + [(J(판)["요약글"], "파일", True)]),
    }


def _관문입력(판):
    낸 = _가(판)
    for 언어 in ("ko", "en"):
        자 = 판.자리(언어)
        낸 += [(자[k], "파일", False) for k in ("워크북", "마감", "보고")]
    return 낸


def 단계표():
    """사슬의 단계 — 이 차례가 정본이다(고른 단계도 이 차례로 돈다). 워크북 길이 기본이고 납품관문에서 끝난다.

    같은 단계가 두 번 서는 자리(둘째 돌기: 요약글 · 붓기 · 마감 · 대조)는 같은 단계 객체다. 진행판의 기록도 하나라, 첫 번 뒤에 입력(요약 글)이
    바뀌지 않았으면 「같은 입력」으로 건너뛴다."""
    한, 영 = _워크북단계("ko"), _워크북단계("en")
    둘 = lambda k: [한[k], 영[k]]                                       # noqa: E731
    둘째 = 둘("요약글") + 둘("붓기") + 둘("마감") + 둘("대조")
    return [
        단계("원천", "A2 원천 조립 도구(dart_원천 · sec_원천) — 보정본이 있으면 보호",
             명령=_원천명령, 해당=_원천해당, raw전체=True, 앞=_원천앞,
             입력=lambda 판: ([("_raw/companyfacts.json", "파일", True)] if 판.국가 == "US" else []),
             산출=lambda 판: ["_raw/원천_조립.json"], 보호=lambda 판: ["_raw/원천_조립.json"], 보호표지=_A2보정표지, 별명=("A2",)),
        # 미국시험 4회차 새 결함 1. 이월 판(F < T)이면 (F, T] 자본거래를 기본 사슬에서 받고 13번 131~135 에 옮긴다. 전에는 사슬 밖이라
        # 파일이 없으면 배당 · 주식수 변동이 이월 다리에서 조용히 빠졌다(NKE 77.39 대 76.86, COST 특별배당 30달러)
        단계("사이", "사이 자본거래((재무기준일, 평가기준일] 공시. 사이자본거래.py). 재무기준일 = 평가기준일이면 해당없음. 못 받으면 「사이 확인 못함」",
             명령=_사이명령, 내부=_사이내부, 해당=_사이해당, 허용=(0, 1), 별명=("사이자본거래",),
             입력=_사이입력, 산출=lambda 판: ["_raw/사이자본거래.json"]),
        단계("사이채움", "공시채움 ⑦(13번 131~135 · 관측.사이자본거래. 빈칸 · 도구 칸만, 사람이 닫은 칸은 두고)", 내부=_사이채움내부, 해당=_사이해당,
             허용=(0, 1), 입력=lambda 판: _가(판) + [("_raw/사이자본거래.json", "파일", False)], 산출=lambda 판: ["_raw/사이채움.json"]),
        단계("IR", "최신 실적 IR 묶음 받기(IR묶음 — 미국 8-K 2.02 첨부 · 국내 잠정실적 · 기업설명회) — 콜 전사 · 읽음 표지는 이어 적는다(1.1.11)",
             명령=lambda 판: ["IR묶음.py", "받기", "--가정", 판.가정], raw전체=True, 입력=lambda 판: _가(판),
             산출=lambda 판: ["_raw/IR묶음.json"], 별명=("IR묶음",)),
        단계("동인원천", "A3 동인 원천 도구 — 갈래가 고친 산출이면 보호",
             명령=_동인원천명령, 해당=_원천해당, raw전체=True, 입력=lambda 판: _가(판),
             산출=lambda 판: ["_raw/동인원천.json"], 보호=lambda 판: ["_raw/동인원천.json"], 보호어긋남=_동인원천어긋남, 별명=("A3",),
             시험출력="-o", 시험뺄=(("기록", "걸린 시간(초)"),)),
        # 6차 회차 8번. F 도구 판(공시만 · 외부 호출 없음)을 A3 바로 뒤, 동인 지도 앞에 둔다. 깊이 1 에서 F 갈래를 빼도 _raw/투자능력.json 이 선다.
        # F 갈래가 쓴 판(도구판 「갈래」 · CP2)이면 덮지 않는다
        단계("투자능력", "F 도구 판(투자능력 --공시만 · 동인원천과 곁 공시만 읽는다), F 갈래 산출이면 보호",
             명령=lambda 판: ["투자능력.py", "--공시만", "--동인원천", "_raw/동인원천.json", "--가정", 판.가정, "-o", "_raw/투자능력.json"],
             해당=_투자능력해당, raw전체=True, 입력=lambda 판: _가(판, "값"), 산출=lambda 판: ["_raw/투자능력.json"],
             보호=lambda 판: ["_raw/투자능력.json"] if _F갈래산출(판) else [], 보호표지=lambda 판, p: _F갈래산출(판), 별명=("F",)),
        단계("합류", "매출 구분 판정 초안(매출구분초안) — 본선이 고쳤으면 보호",
             명령=lambda 판: ["매출구분초안.py", "--가정", 판.가정], raw전체=True, 입력=lambda 판: _가(판),
             산출=lambda 판: ["_raw/매출구분판정.json"], 보호=lambda 판: ["_raw/매출구분판정.json"]),
        단계("동인진단", "E 동인 진단 도구 — 갈래가 고친 산출이면 보호",
             명령=lambda 판: ["동인진단.py", "--가정", 판.가정, "--매출구분판정", "_raw/매출구분판정.json"], raw전체=True,
             입력=lambda 판: _가(판), 산출=lambda 판: ["_raw/동인진단.json"], 보호=lambda 판: ["_raw/동인진단.json"], 별명=("E",)),
        단계("동인지도", "동인 지도 짓기(--덮기 — 정정 · 멈춤 · 성격 확정은 잇는다)",
             명령=lambda 판: ["동인지도짓기.py", 판.가정, "--덮기"], raw전체=True, 입력=lambda 판: _가(판),
             산출=lambda 판: ["_raw/동인지도.json"]),
        단계("엔진", "계산 엔진(dcf엔진) — 가정 값만 읽는다",
             명령=lambda 판: ["dcf엔진.py", 판.가정, "_raw/엔진_결과.json"], 입력=lambda 판: _가(판, "값"),
             산출=lambda 판: ["_raw/엔진_결과.json"]),
        한["짓기"], 영["짓기"],
        # 신호 도구는 둘로 나눠 돈다(2026-11-30). 앞 단계 산출(변화점, 국면, 수축, 진실발견, 이례표시 등)은 거친 바퀴(통계범위, 구조 해), 자체검사 51, 모순장부 M-09, M-10 이 읽는다.
        # 뒤, 끝 단계(정보가치, 변수카드 등)는 거꾸로 거친 바퀴와 결합 산출을 읽는다. 그래서 앞은 거친 바퀴보다 먼저, 뒤와 끝은 결합 뒤(아래 「신호」)에 돈다.
        단계("신호앞", "신호 · 통계 도구 앞 단계(신호돌리기 --단계 앞: 거친 바퀴 · 자체검사 · 모순 장부가 읽을 산출을 먼저 낸다)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["신호돌리기.py", 판.가정, "--단계", "앞"],
             입력=lambda 판: _가(판, "값"), 산출=lambda 판: ["_raw/신호돌리기.json"]),
        # ── 재료: 워크북(14번 결합 구획 · 17번)과 0번 요약의 「한계」가 읽는 것을 붓기 앞에 짓는다. 워크북 파일을 읽는 단계는 여기에 없다
        단계("거친바퀴", "거친 바퀴(민감도 순위 — 동인 지도에 되적는다 · 17번의 재료)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["거친바퀴.py", 판.가정, "--json", "_raw/거친바퀴.json"], 입력=lambda 판: _가(판),
             산출=lambda 판: ["_raw/거친바퀴.json"], 부산출=lambda 판: ["_raw/동인지도.json"]),
        # 5차 결함 28: 기본 사슬에 넣는다. `--종가` 가 있으면 돌고, 없으면 해당없음으로 적는다(설명과 같게)
        단계("역산", "역산(그 가격이 성립하려면). --종가 를 줄 때만", raw전체=True,
             명령=lambda 판: ["역산.py", 판.가정, "--주가", "%s" % 판.종가, "--날짜", 판.T],
             해당=lambda 판: None if 판.종가 else "--종가 가 없다", 입력=lambda 판: _가(판),
             산출=lambda 판: ["_raw/역산_독자.json"]),
        단계("주가", "종목 일봉(레터_주가.csv — 국내 · 미국 일봉 · 갭해석 · 모델밖가치의 재료 · --종목 을 줄 때만 · 1.1.11)", 기본=False,
             내부=_주가내부, 해당=_종목필요, 입력=lambda 판: [], 산출=lambda 판: ["레터_주가.csv"]),
        단계("지수", "대표 지수 일봉(레터_지수.csv — 날짜 둘 회차의 시장 변동 · 1.1.3)", 내부=_지수내부, 해당=_지수해당, 허용=(0, 1),
             입력=lambda 판: _가(판, "값"), 산출=lambda 판: ["레터_지수.csv"], 부산출=lambda 판: [지수실패기록]),
        단계("결합", "결합 민감도(14번 결합 구획 · 17번 결합 몫 · 변수 카드의 재료)", 허용=(0, 1), raw전체=True, 별명=("재료",),
             명령=lambda 판: ["결합민감도.py", 판.가정], 입력=lambda 판: _가(판), 산출=lambda 판: ["_raw/결합민감도.json"]),
        단계("신호", "신호 · 통계 도구 뒤 · 끝(신호돌리기: 거친 바퀴 · 결합 뒤. 앞 단계는 「신호앞」. 변수 카드가 17번의 재료)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["신호돌리기.py", 판.가정, "--단계", "뒤,끝", "--앞다시", "동인그래프", "--건너뛰기", "결합민감도"],
             앞=_신호앞기억, 뒤=_신호앞잇기,
             입력=lambda 판: _가(판, "값") + [("레터_주가.csv", "파일", False), ("레터_지수.csv", "파일", False)],
             산출=lambda 판: ["_raw/신호돌리기.json"]),
        # 기법 검토(2026-11-30). 「기법재료」 가 신호 산출을 기법마다 한 줄로 모으고, 본선이 S 갈래(.claude/갈래/S_기법검토.md)를 던져
        # _raw/기법검토.json 을 받은 뒤 「기법검토」 가 재료와 맞대어 본다. 갈래를 돌리지 않은 회차는 「기법검토」 를 건너뛴다.
        # 자체검사 72 와 0번 요약의 「한계」 가 그 판정을 읽으므로 둘보다 앞에 선다.
        # 9차 회차 17번. 재료는 제안이 닿는 가정 칸의 값과 근거를 싣는다. 근거만 고쳐도 다시 짓게 가정 전체를 입력으로 잰다
        단계("기법재료", "기법 검토 재료(기법마다 돌았나 · 까닭 · 제안과 닿는 가정 칸)", 허용=(0,), raw전체=True,
             명령=lambda 판: ["기법검토.py", 판.가정], 입력=lambda 판: _가(판),
             산출=lambda 판: ["_raw/기법검토_재료.json"]),
        단계("기법검토", "기법 검토 대조(S 갈래가 적은 판정을 재료와 맞댄다)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["기법검토.py", 판.가정, "--대조"], 입력=lambda 판: _가(판),
             해당=lambda 판: None if os.path.exists(os.path.join(판.폴더, "_raw", "기법검토.json"))
             else "S 갈래를 돌리지 않았다(_raw/기법검토.json 없음)",
             산출=lambda 판: ["_raw/기법검토_대조.json"]),
        단계("모순앞", "모순 장부(신호 뒤 · 자체검사가 지금 장부를 읽게 먼저)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["모순장부.py", 판.가정], 입력=lambda 판: _가(판), 산출=lambda 판: ["_raw/모순장부.json"]),
        단계("자체검사", "자체 검사(0번 요약의 「한계」가 이 결과를 읽는다)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["자체검사.py", 판.가정, "--출력", "_raw/자체검사.txt"], 입력=_자체검사입력,
             산출=lambda 판: ["_raw/자체검사.txt"]),
        # ── 워크북: 요약 글, 붓기, 마감, 대조의 차례(언어마다)
        한["요약글"], 영["요약글"], 한["붓기"], 영["붓기"], 한["마감"], 영["마감"], 한["대조"], 영["대조"],
        단계("모순장부", "모순 장부(대조 뒤 다시)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["모순장부.py", 판.가정], 입력=lambda 판: _가(판), 산출=lambda 판: ["_raw/모순장부.json"]),
        단계("넘긴몫", "넘긴 몫 장부(마감 기록을 읽는다 · 미결이 있으면 발견. 납품관문이 다시 본다)", 허용=(0, 1), raw전체=True,
             명령=lambda 판: ["넘긴몫.py", 판.가정], 입력=lambda 판: _가(판) + [("짓기/워크북마감.json", "파일", False)],
             산출=lambda 판: ["_raw/넘긴몫.json"], 끝줄=_넘긴몫끝줄),
        # ── 둘째 돌기: 넘긴 몫 · 모순 장부가 선 뒤의 요약 글. 첫 번과 같으면 넷 다 「같은 입력」으로 건너뛴다
        *둘째,
        한["요약검사"], 영["요약검사"],
        # 6차 회차 15번. V 갈래가 읽을 계산값 든 사본(LibreOffice 로 다시 저장). 못 지으면 발견으로 적고 V 는 값 판정을 하지 않는다
        단계("재계산본", "V 갈래용 재계산본(LibreOffice 로 다시 저장한 워크북 사본 · _회차실행/재계산/)", 내부=_재계산본내부, 엑셀=True, 허용=(0, 1),
             해당=lambda 판: None if any(판.있나(판.자리(언)["워크북"]) for 언 in 판.언어들) else "워크북이 없다(마감 전)",
             입력=lambda 판: [(판.자리(언)["워크북"], "파일", False) for 언 in 판.언어들],
             산출=lambda 판: [os.path.join(작업곳, "재계산", "재계산본.json")]),
        # 7차 회차 27번. V1 · V2 · V4 가 같은 덤프를 읽게 재계산본에서 시트별 덤프를 한 번 뜬다(_raw/덤프/ · 덤프.json)
        단계("덤프", "V 갈래용 시트별 덤프(재계산본에서. _raw/덤프/ · 덤프.json)", 내부=_덤프내부, 허용=(0, 1),
             해당=lambda 판: None if any(판.있나(판.자리(언)["워크북"]) for 언 in 판.언어들) else "워크북이 없다(마감 전)",
             입력=lambda 판: ([(os.path.join(작업곳, "재계산", "재계산본.json"), "파일", False)]
                             + [(판.자리(언)["워크북"], "파일", False) for 언 in 판.언어들]),
             산출=lambda 판: [os.path.join(덤프곳, "덤프.json")]),
        단계("납품관문", "납품 관문(자체검사 · 모순 · 넘긴 몫 · 마감 · 지금 가정 · 대조 · 요약 글 · 붓기 보고. 막기만 한다)", raw전체=True,
             명령=lambda 판: ["납품관문.py", 판.가정] + (["--언어", 판.옵션["언어"]] if 판.옵션.get("언어") in ("en", "둘다") else []),
             입력=_관문입력, 산출=lambda 판: ["_raw/납품관문.json", "_raw/납품관문.txt"]),
        단계("원천넣기", "공시 원천을 공용 캐시에(원천축적 넣기)", 기본=False, 해당=_종목필요, raw전체=True, 허용=(0, 1),
             명령=lambda 판: ["원천축적.py", "넣기", "--국가", 판.국가, "--종목", 판.종목, "--raw", "_raw"]),
        단계("조사넣기", "조사 갈래 산출을 공용 캐시에(조사축적 넣기)", 기본=False, 해당=_종목필요, raw전체=True, 허용=(0, 1),
             명령=lambda 판: ["조사축적.py", "넣기", "--국가", 판.국가, "--종목", 판.종목, "--raw", "_raw"]),
        단계("꾸러미", "분기 데이터 꾸러미 내보내기(미구현 — 종료 코드 3)", 기본=False, 내부=_꾸러미내부),
    ]


def 판단산출(판):
    """어느 단계도 산출로 쓰면 안 되는 판단 파일(보호로 선언한 자리는 예외)."""
    낸 = sorted(요약원고.values())                    # 영어 요약 원고(갈래 W_요약원고 가 쓴다)
    if 판.가정:
        낸.append(판.가정)
    return 낸


def 산출점검(단계들, 판):
    """단계 선언이 판단 파일을 산출로 적지 않았나 → 걸린 것[]."""
    금 = [os.path.normcase(os.path.normpath(판.상(p))) for p in 판단산출(판)]
    걸림 = []
    for s in 단계들:
        try:
            쓰는 = s.산출(판) + s.부산출(판)
        except Exception:                                              # noqa: BLE001 — 맥락이 모자라 선언을 못 푸는 단계는 넘긴다
            continue
        for p in 쓰는:
            q = os.path.normcase(os.path.normpath(판.상(p)))
            if any(q == g or q.startswith(g + os.sep) for g in 금):
                걸림.append("%s — %s" % (s.이름, p))
    return 걸림


def 고르기(단계들, 이름들=None, 부터=None, 까지=None):
    """이름(별명 포함) → 사슬 차례의 단계 목록. 모르는 이름은 입력문제."""
    색 = {}
    for s in 단계들:
        색.setdefault(s.이름, []).append(s)
        for b in s.별명:
            색.setdefault(b, []).append(s)
    def 찾(n):
        if n not in 색:
            raise 입력문제("모르는 단계: %s (있는 단계: %s)" % (n, " · ".join(s.이름 for s in 단계들)))
        return 색[n]
    if 이름들:
        고른 = set()
        for n in 이름들:
            고른.update(id(s) for s in 찾(n))
        return [s for s in 단계들 if id(s) in 고른]
    차례 = [s for s in 단계들 if s.기본]
    for n in (부터, 까지):
        if n and not any(x in 차례 for x in 찾(n)):
            raise 입력문제("--부터 · --까지 는 기본 사슬의 단계만 받는다: %s" % n)
    i = min(차례.index(x) for x in 찾(부터) if x in 차례) if 부터 else 0
    j = max(차례.index(x) for x in 찾(까지) if x in 차례) if 까지 else len(차례) - 1
    if i > j:
        raise 입력문제("--부터 %s 가 --까지 %s 보다 뒤다" % (부터, 까지))
    return 차례[i:j + 1]


# ══════════════════════════════════════════════════════════ 진행판

def 판경로(판):
    return os.path.join(판.폴더, 판이름)


def 판읽기(판):
    d = _읽기(판경로(판))
    if not isinstance(d, dict):
        d = {"형식": 형식, "만든때": _지금()}
    d.setdefault("단계", {})
    d.setdefault("이력", [])
    d.setdefault("판단구간", [])
    return d


def 판고치기(판, 고침):
    """진행판을 잠그고 다시 읽어 고친 뒤 쓴다(바깥의 `기록` 과 함께 돌아도 서로 덮지 않는다)."""
    with 잠금(os.path.join(판.폴더, 작업곳, "진행판.lock"), 대기초=120, 누구="진행판"):
        d = 판읽기(판)
        고침(d)
        d["형식"] = 형식
        d["고친때"] = _지금()
        옛회사 = d.get("회사") if isinstance(d.get("회사"), dict) else {}  # 판정 8회차 J8-3. 모르는 칸(None)으로 지난 기록을 덮지 않는다
        새회사 = {"표기": 판.표기, "국가": 판.국가, "평가기준일": 판.T, "재무기준일": 판.F, "결산월": 판.결산월,
                "가정": 판.가정, "종목": 판.종목, "종가": 판.종가, "종가출처": 판.종가출처, "언어": 판.옵션.get("언어")}
        d["회사"] = dict(옛회사, **{k: v for k, v in 새회사.items() if v is not None})
        if getattr(판, "원가줄", None):                               # 판정 11회차 H11-2. 동인원천 --원가줄 기억(산출이 기본 대응이면 지운다)
            d["회사"]["원가줄"] = 판.원가줄
        elif getattr(판, "원가줄", None) == "":
            d["회사"].pop("원가줄", None)
        d["이력"] = d["이력"][-이력상한:]
        _쓰기(판경로(판), d)
        return d


# ══════════════════════════════════════════════════════════ 돌기

def 바깥돌기(판, 명령, 로그=None, 담기=False, 상한초=None, 더환경=None):
    """명령을 회사 폴더에서 돌린다. 낸다: {rc, 글}. 로그가 있으면 출력 전문을 거기에. 더환경은 환경변수를 덧씌운다."""
    환 = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    환.update(더환경 or {})
    if 판.옵션.get("생성기"):
        환["DCF_GENERATOR"] = os.path.abspath(판.옵션["생성기"])
    상한 = 상한초 or float(판.옵션.get("상한초") or 3600)
    try:
        r = subprocess.run(명령, cwd=판.폴더, capture_output=True, text=True, encoding="utf-8", errors="replace", env=환, timeout=상한)
        rc, 글 = r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired as e:
        앞글 = e.stdout or ""
        if isinstance(앞글, bytes):
            앞글 = 앞글.decode("utf-8", "replace")
        rc, 글 = "시간초과", 앞글 + "\n시간초과 — %.0f초" % 상한
    if 로그:
        with io.open(로그, "a", encoding="utf-8") as f:
            f.write(글)
    return {"rc": rc, "글": 글}


def 도구돌기(판, 인자, 로그=None, 담기=False):
    도 = os.path.join(판.도구, 인자[0])
    return 바깥돌기(판, [sys.executable, "-X", "utf8", 도] + list(인자[1:]), 로그=로그, 담기=담기)


def _raw목록(판):
    """_raw 맨 위 파일 → {상대 경로: (크기, 시각)}."""
    d = 판.상("_raw")
    낸 = {}
    if os.path.isdir(d):
        for f in os.listdir(d):
            p = os.path.join(d, f)
            if os.path.isfile(p) and not f.endswith(".쓰는중"):
                st = os.stat(p)
                낸["_raw/" + f] = (st.st_size, st.st_mtime_ns)
    return 낸


def _norm(p):
    return p.replace("\\", "/").lstrip("./")


def 입력해시(판, s, 단계들, 기록판, 명령, 덤뺄=()):
    """→ (해시, {경로: 해시}, raw 파일 수, 빠진 필수[]). 덤뺄 — 방금 돈 단계가 새로 쓴 부산출(기록 전이라 기록판에 아직 없다)."""
    줄, 쪽, 빠짐 = [], {}, []
    for p, 모드, 필수 in s.입력(판):
        if not 판.있나(p):
            if 필수:
                빠짐.append(p)
            쪽[_norm(p)] = None
            continue
        if callable(모드):                                               # 단계가 고른 칸만 재는 지문(사이: `_사이입력`)
            h = 모드(판.상(p))
        else:
            h = 가정해시(판.상(p), 모드) if 모드 in ("값", "값검토", "전체") else 파일해시(판.상(p))
        쪽[_norm(p)] = h
    nraw = 0
    if s.raw전체:
        뺄 = set()
        i = [x.이름 for x in 단계들].index(s.이름)
        for x in 단계들[i:]:
            try:
                뺄.update(_norm(p) for p in x.산출(판) + x.부산출(판))
            except Exception:                                          # noqa: BLE001
                pass
            뺄.update(_norm(p) for p in ((기록판.get("단계") or {}).get(x.이름) or {}).get("자동산출") or [])
        뺄.update(_norm(p) for p, _m, _f in s.입력(판))
        뺄.update(_norm(p) for p in 덤뺄)
        raw줄 = []
        for p in sorted(_raw목록(판)):
            if p in 뺄:
                continue
            raw줄.append("%s=%s" % (p, 파일해시(판.상(p))))
        nraw = len(raw줄)
        쪽["_raw/*"] = _sha("\n".join(raw줄).encode("utf-8"))
    줄.append("도구=%s" % (도구지문(판.도구, 명령[0]) if 명령 else "내부:%s" % s.이름))     # 대한유화 오픈 판정 C. 도구가 읽는 키트 파일 묶음
    줄.append("명령=%s" % json.dumps(명령 or [], ensure_ascii=False))
    줄.append("판=%s" % json.dumps(판.키트판(), sort_keys=True, ensure_ascii=False))
    if s.이름.endswith("짓기"):                                   # 스캐폴드는 생성기 줄 명세로 짓는다. 명세가 바뀌면 다시 지어야 대조가 명세 지문으로 멈추지 않는다
        줄.append("생성기=%s" % 생성기지문(생성기곳(판)))
    for k in sorted(쪽):
        줄.append("%s=%s" % (k, 쪽[k]))
    return _sha("\n".join(줄).encode("utf-8")), 쪽, nraw, 빠짐


def 산출해시(판, s):
    return {_norm(p): 파일해시(판.상(p)) for p in s.산출(판)}


# ══════════════════════════════════════════════════════════ 생성기 판

생성기표지 = "_본체판.json"          # 생성기를 본체에서 갈아 끼운 도구가 남기는 표지 — {"본체": 경로, "지문": 코드 지문, "적은때"}
_생성기뺄곳 = ("산출", "__pycache__")


def 생성기지문(곳):
    """생성기 폴더의 코드 지문 — 산출 · 캐시 · 표지를 뺀 모든 파일(상대 경로 + 내용)의 sha1 앞 16자. 폴더가 없으면 None."""
    if not 곳 or not os.path.isdir(곳):
        return None
    h = hashlib.sha1()
    for 뿌, 폴더들, 파일들 in os.walk(곳):
        폴더들[:] = sorted(d for d in 폴더들 if d not in _생성기뺄곳)
        for f in sorted(파일들):
            if f == 생성기표지 or f.endswith(".pyc"):
                continue
            p = os.path.join(뿌, f)
            h.update(os.path.relpath(p, 곳).replace("\\", "/").encode("utf-8") + b"\x00")
            with open(p, "rb") as g:
                h.update(hashlib.sha1(g.read()).digest())
    return h.hexdigest()[:16]


def 생성기곳(판):
    """짓기가 쓸 생성기 폴더 — 스캐폴드짓기와 같은 차례(--생성기 · 환경 변수 · 키트 안 · 키트 곁). 못 찾으면 None."""
    후보 = [판.옵션.get("생성기"), os.environ.get("DCF_생성기"), os.environ.get("DCF_GENERATOR"),
          os.path.join(판.폴더, "생성기"), os.path.join(os.path.dirname(판.폴더), "생성기")]
    for c in 후보:
        if c and os.path.isfile(os.path.join(c, "키트에넣기.py")):
            return os.path.abspath(c)
    return None


def 생성기점검(판):
    """짓기 앞 — 생성기 판을 본다 → 경보 글 목록(막지 않는다 · 짓기가 구조 지문으로 다시 막는다).

    ① 표지(`_본체판.json`)가 있으면 지금 코드 지문을 본체의 지금 지문(본체 폴더가 있을 때)이나 적힌 지문과 견준다 — 다르면 판이 다르다.
    ② 생성기와 키트가 이 가정에서 낸 구조 지문을 견준다 — 다르면 짓기가 「두 쪽의 셈이 갈렸습니다」(rc 1)로 멈춘다."""
    곳 = 생성기곳(판)
    if not 곳:
        return []
    경 = []
    표 = _읽기(os.path.join(곳, 생성기표지)) or {}
    지금 = 생성기지문(곳)
    본체 = 표.get("본체")
    if 본체 and os.path.isfile(os.path.join(본체, "키트에넣기.py")) and os.path.abspath(본체) != 곳:
        본지문 = 생성기지문(본체)
        if 본지문 != 지금:
            경.append("생성기 판이 본체와 다르다 — %s(%s) ≠ 본체 %s(%s) · 본체에서 다시 갈아 끼우거나 --생성기 로 본체를 준다"
                     % (곳, 지금, 본체, 본지문))
    elif 표.get("지문") and 표["지문"] != 지금:
        경.append("생성기가 본체에서 갈아 끼운 뒤 고쳐졌다 — %s(%s ≠ 적힌 %s)" % (곳, 지금, 표["지문"]))
    if 판.가정자료:
        경 += _구조지문견주기(판, 곳)
    return 경


def _구조지문견주기(판, 곳):
    """생성기의 `좌표지도.가정구조지문` 과 키트의 `좌표.가정구조지문` 을 같은 가정 · 같은 좌표 지도 자료로 견준다 → 경보 목록."""
    지도p = os.path.join(판.폴더, "DCF_워크북_좌표지도.json")
    if not os.path.isfile(지도p) or not os.path.isfile(os.path.join(곳, "좌표지도.py")):
        return []
    sys.path.insert(0, 판.도구)
    try:
        import 좌표 as _좌                                              # noqa: PLC0415
        import 스캐폴드짓기 as _짓                                       # noqa: PLC0415
        온 = _짓._새꼴(판.가정자료)
        if 온 is None:
            return []
        키트쪽 = _좌.가정구조지문(온, _읽기(지도p) or {})
    except Exception as e:                                             # noqa: BLE001 — 점검은 막지 않는다
        return ["생성기 구조 지문 점검을 못 했다(키트 쪽) — %s: %s" % (type(e).__name__, str(e)[:120])]
    finally:
        try:
            sys.path.remove(판.도구)
        except ValueError:
            pass
    with tempfile.TemporaryDirectory() as d:
        gp = os.path.join(d, "가정.json")
        with io.open(gp, "w", encoding="utf-8") as f:
            json.dump(온, f, ensure_ascii=False)
        코드 = ("import json,sys; sys.path.insert(0, sys.argv[1]); import 좌표지도; "
              "print(좌표지도.가정구조지문(json.load(open(sys.argv[2], encoding='utf-8')), json.load(open(sys.argv[3], encoding='utf-8'))))")
        환 = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        if not 환.get("기간축곳") and os.path.isfile(os.path.join(판.도구, "기간축.py")):
            환["기간축곳"] = os.path.abspath(os.path.join(판.도구, "기간축.py"))   # 생성기가 이 키트의 기간축으로 열을 짓게
        try:
            r = subprocess.run([sys.executable, "-X", "utf8", "-c", 코드, 곳, gp, 지도p], cwd=곳, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=120, env=환)
        except subprocess.TimeoutExpired:
            return ["생성기 구조 지문 점검이 120초 안에 끝나지 않았다"]
    낸 = (r.stdout or "").strip().splitlines()
    if r.returncode != 0 or not 낸:
        return ["생성기가 구조 지문을 내지 못했다(옛 판일 수 있다) — %s" % 끝줄((r.stderr or r.stdout or "").strip())[:160]]
    if 낸[-1].strip() != 키트쪽:
        return ["생성기와 키트의 구조 지문 셈이 갈린다 — 생성기 %s ≠ 키트 %s · 이대로 짓기는 rc 1 로 멈춘다(생성기 판이 키트와 다르다)"
                % (낸[-1].strip(), 키트쪽)]
    return []


def 실행(판, 단계들, 고른, 다시=(), 새로=False, 엄격=False, 보기=False, 잠금곳=None, 잠금대기=3600.0, 알림=print):
    """고른 단계를 사슬 차례로 돈다 → 종료 코드(멈춘 단계의 코드 · 다 돌았으면 0)."""
    다시 = set(다시 or ())
    if any(s.이름 == "짓기" for s in 고른) and not 판.옵션.get("생성기점검끔"):
        판.경보 += [w for w in 생성기점검(판) if w not in 판.경보]
    for w in 판.경보:
        알림("경보 — " + w)
    걸림 = 산출점검(단계들, 판)
    if 걸림:
        알림("입력 오류 — 판단 파일을 산출로 적은 단계 선언: " + " · ".join(걸림))
        return 입력오류
    로그곳 = os.path.join(판.폴더, 작업곳, "로그")
    if 보기:                                                          # 보기는 회사 폴더에 아무것도 쓰지 않는다
        채운, 어긋 = 종가채우기(판, 보기=True)
        for x in 채운 + ["경보: " + y for y in 어긋]:
            알림(x)
        return _실행(판, 단계들, 고른, 다시, 새로, 엄격, 보기, 잠금곳, 잠금대기, 알림, 로그곳)
    os.makedirs(로그곳, exist_ok=True)
    os.makedirs(판.상("_raw"), exist_ok=True)                        # 원천 단계 없이 엔진부터 도는 폴더(예시 가정)에도 산출 자리가 있게
    try:
        폴더잠금 = 잠금(os.path.join(판.폴더, 작업곳, "실행.lock"), 대기초=0, 누구="회차실행 %s" % 판.표기)
        폴더잠금.__enter__()
    except 잠금시간초과 as e:
        알림("입력 오류 — 이 회사 폴더에서 다른 회차실행이 돈다(%s)" % e)
        return 입력오류
    try:
        남 = 남의표식(판, 고른)                                       # 1.1.15 — 폴더 잠금을 잡은 뒤라 같은 폴더의 다른 회차실행은 없다
        if 남 and not 판.옵션.get("표식인수"):
            알림("입력 오류 — 돌 단계의 산출에 다른 회차의 표식이 있다(%s). 도구는 그 파일을 피해 다른 이름으로 쓰고 사슬은 옛 파일을 읽게 된다. "
                 "다른 폴더에서 복사해 온 회차면 `--표식인수` 로 이 회차의 산출로 받고, 아니면 그 파일을 `_기록/` 로 옮긴 뒤 돈다"
                 % " · ".join("%s(회차 %s)" % (p, r) for p, r in 남[:6]))
            return 입력오류
        if 남:
            표식인수(판, 남)
            알림("표식 인수 — %d개를 이 회차(%s)의 산출로 받았다: %s" % (len(남), 이회차(판), " · ".join(p for p, _r in 남[:6])))
        판고치기(판, lambda d: None)                                   # 판정 9회차 S9-4. 모든 단계를 건너뛰어도 회사 칸(언어 따위)을 남긴다
        채운, 어긋 = 종가채우기(판)                                      # 9차 회차 8번. 99 를 채운 뒤 돈다(엔진 · 자체검사가 같은 가정을 읽게)
        for x in 채운:
            알림(x)
        for x in 어긋:
            알림("경보: " + x)
        실행때 = _지금()
        rc = _실행(판, 단계들, 고른, 다시, 새로, 엄격, 보기, 잠금곳, 잠금대기, 알림, 로그곳)
        옛 = 옛판경보들(판읽기(판), 때=True)                           # 판정 6회차 E6-1. 돌기 끝 요약(납품관문도 같은 진행판을 읽어 싣는다)
        이번 = [x for x in 옛 if (x[2] or "") >= 실행때]
        지난 = [x for x in 옛 if (x[2] or "") < 실행때]
        if 이번:
            알림("옛 키트 판 판단 산출 %d단계(보호로 건너뜀. 납품관문에도 싣는다):" % len(이번))
            for 이름, x, _t in 이번:
                알림("  %s: %s" % ("참고" if x.get("종류") == "사람확정" else "경보", x.get("글")))
        if 지난:                                                      # 판정 9회차 J9-3. 이번 실행에서 돌지 않은 단계의 옛 글은 그때 판정이라 표지를 단다
            알림("지난 실행의 보호 판정 %d단계(이번 실행에서 돌지 않았다. 지금 판으로 보려면 그 단계를 고른다):" % len(지난))
            for 이름, x, t in 지난:
                알림("  지난 실행(%s) %s: %s" % (t or "때 모름", 이름, ("%s" % x.get("글"))[:160]))
        return rc
    finally:
        폴더잠금.__exit__()


def _시세행(판):
    """`_raw/종가_*.json`(시세창구 산출 · rows [[YYYYMMDD, 값]])과 `레터_주가.csv`(「주가」 단계 산출 · date,close) 가운데 평가기준일 T 이하 마지막 행.
    반환 (파일 이름, 날 YYYY-MM-DD, 값) | None. 미국시험 2회차 새 결함 7: 레터_주가.csv 가 있는데 「시세 파일 대조 없음」 으로 적고 근거 날짜를 T 로 둬
    요약이 T 를 종가일로 찍었다(실제는 T 앞 거래일 종가)."""
    낸 = _시세행json(판)
    try:
        if 판.도구 not in sys.path:
            sys.path.insert(0, 판.도구)
        import 장부                                                     # noqa: PLC0415
        d = 장부.주가읽기(판.상("레터_주가.csv")) if 판.있나("레터_주가.csv") else None
    except Exception:                                                  # noqa: BLE001
        d = None
    T = ("%s" % (판.T or ""))[:10]
    행 = [r for r in ((d or {}).get("줄") or []) if len(T) == 10 and "%s" % r[0] <= T]
    if 행:
        r = max(행, key=lambda r: "%s" % r[0])
        if 낸 is None or "%s" % r[0] > 낸[1]:
            낸 = ("레터_주가.csv", "%s" % r[0], float(r[1]))
    return 낸


def _시세행json(판):
    """`_raw/종가_*.json`(시세창구 산출 · rows [[YYYYMMDD, 값]]) 가운데 평가기준일 T 이하 마지막 행. 반환 (파일 이름, 날 YYYY-MM-DD, 값) | None."""
    T = ("%s" % (판.T or "")).replace("-", "")
    if len(T) != 8:
        return None
    낸 = None
    for p in sorted(glob.glob(판.상(os.path.join("_raw", "종가_*.json")))):
        if 판.종목 and 판.종목 not in os.path.basename(p):
            continue
        d = _읽기(p)
        행 = [r for r in ((d or {}).get("rows") or []) if isinstance(r, (list, tuple)) and len(r) >= 2 and "%s" % r[0] <= T
             and isinstance(r[1], (int, float)) and not isinstance(r[1], bool)]
        if 행:
            r = max(행, key=lambda r: "%s" % r[0])
            if 낸 is None or "%s" % r[0] > 낸[1].replace("-", ""):
                s = "%s" % r[0]
                낸 = (os.path.basename(p), "%s-%s-%s" % (s[:4], s[4:6], s[6:8]), float(r[1]))
    return 낸


def 종가채우기(판, 보기=False):
    """9차 회차 8번(8차와 같음). `--종가` 를 주면 가정 13번 99(평가기준일 종가)의 기준일 열을 채운다. 반환 (알림 줄, 경보 줄).

    전에는 `--종가` 가 역산에만 가고 99 는 비어 자체검사 ⑲ 오류(D/E 0 · 리레버 사라짐)가 났다. 빈칸만 채운다. 이미 다른 값이 있으면
    덮지 않고 어긋남을 알린다. `_raw/종가_*.json`(시세창구)이 있으면 평가기준일 이하 마지막 행과 맞대고, 다르면 채우지 않고 알린다.
    근거 칸은 [관측] 딱지(시세 파일과 맞대지 못했으면 사람이 넣은 값이라 [판단]) · 둘째 칸 날짜(시세 파일의 행 날짜, 없으면 T 와 「대조 없음 · 거래일 미확인」 표시)로 적는다(자체검사 「날짜의 자리」 가 이 날을 읽는다)."""
    if not 판.종가 or not 판.가정 or not 판.있나(판.가정):
        return [], []
    p = 판.상(판.가정)
    g = _읽기(p)
    if not isinstance(g, dict):
        return [], ["--종가 를 99 에 넣지 못했다(가정 파일을 못 읽음)"]
    try:
        if 판.도구 not in sys.path:
            sys.path.insert(0, 판.도구)
        from 기간축 import 기간축                                        # noqa: PLC0415
        축 = 기간축(g)
        열 = 축.ID[축.기준일]
    except Exception as e:                                             # noqa: BLE001
        return [], ["--종가 를 99 에 넣지 못했다(기간 축을 못 읽음 · %s). 13번 99 기준일 열에 손으로 적는다" % type(e).__name__]
    v = float(판.종가)
    줄 = (g.get("원천") or {}).get("99") if isinstance(g.get("원천"), dict) else None
    옛 = 줄.get(열) if isinstance(줄, dict) else None
    if isinstance(옛, (int, float)) and not isinstance(옛, bool):
        if abs(float(옛) - v) > 1e-9 * max(1.0, abs(v)):
            return [], ["--종가 %s 이(가) 가정 13번 99 %s 열 %s 와 다르다. 덮지 않았다(역산은 --종가 를 쓴다). 평가기준일 종가가 어느 쪽인지 확인한다"
                        % ("{:,.2f}".format(v), 열, "{:,.2f}".format(float(옛)))]
        return [], []
    시세 = _시세행(판)
    if 시세 and abs(시세[2] - v) > 1e-9 * max(1.0, abs(v)):
        return [], ["--종가 %s 이(가) %s 의 %s 종가 %s 와 다르다. 99 를 채우지 않았다. 어느 쪽이 평가기준일 종가인지 확인한다"
                    % ("{:,.2f}".format(v), 시세[0], 시세[1], "{:,.2f}".format(시세[2]))]
    # 미국시험 3회: 시세 파일이 없으면 T 는 대조하지 않은 날이다. 둘째 칸 앞 열 자리는 날짜(자체검사 「날짜의 자리」 가 앞 10자를 읽는다), 뒤에 미확인을 밝힌다
    날 = 시세[1] if 시세 else "%s(시세 파일 대조 없음, 평가기준일을 적음. 거래일 미확인)" % ("%s" % 판.T)[:10]
    출처 = ("%s %s 종가와 같음" % (시세[0], 시세[1])) if 시세 else "시세 파일 대조 없음(조회처 · 조회일을 근거 첫 칸에 더한다)"
    # 미국시험 3회차 결함 10. 시세 파일의 T 이하 마지막 행이 T 앞 날이면 그 날의 종가다. 「평가기준일 종가」 로 적지 않고 날을 밝힌다
    T글 = ("%s" % 판.T)[:10]
    앞날 = bool(시세) and 시세[1] < T글
    이름 = ("평가기준일 %s 앞 마지막 거래일 %s 종가(시세 파일에 평가기준일 행 없음)" % (T글, 시세[1])) if 앞날 else "평가기준일 종가"
    # 미국시험 7회 결함 6(MCD). 시세 파일과 맞대지 못한 값은 받은 값이 아니라 사람이 --종가 로 넣은 값이다. [관측] 대신 [판단] 으로 적는다(「대조 없음」 글은 그대로)
    딱 = "[관측]" if 시세 else "[판단]"
    근거 = ["%s %s %s(%s) · 회차실행.py --종가" % (딱, 이름, "{:,.2f}".format(v).rstrip("0").rstrip("."), 출처), 날,
          "도구 채움 · --종가 인자를 13번 99 %s 열에 옮김" % 열 + (". 평가기준일이 거래일이면 그 날 종가로 바꾼다" if 앞날 else ""), None]
    앞날경보 = (["--종가 %s 는 %s 의 %s 종가다(평가기준일 %s 행 없음). 99 근거에 그 날을 적었다. 평가기준일이 거래일이면 그 날 종가로 바꾼다"
              % ("{:,.2f}".format(v), 시세[0], 시세[1], T글)] if 앞날 else [])
    if 보기:
        return ["(보기) --종가 %s 를 가정 13번 99 %s 열에 넣는다" % ("{:,.2f}".format(v), 열)], 앞날경보
    원 = g.setdefault("원천", {})
    if not isinstance(원.get("99"), dict):
        원["99"] = {}
    원["99"][열] = v
    g.setdefault("원천근거", {})["99"] = 근거
    _쓰기(p, g)
    판.가정자료 = g
    return ["--종가 %s 를 가정 13번 99 %s 열에 넣었다(근거 %s · %s)" % ("{:,.2f}".format(v), 열, 딱, 출처)], 앞날경보


def 이회차(판):
    """하위 도구가 보는 회차 이름 — 도구는 회차 폴더에서 돌므로 `DCF_회차`(`DCF_ROUND`)가 없으면 회차 폴더 이름(`산출물.회차`)."""
    import 산출물                                              # noqa: PLC0415
    v = (os.environ.get("DCF_회차") or os.environ.get("DCF_ROUND") or "").strip()
    return 산출물._안전한이름(v or os.path.basename(os.path.abspath(판.폴더)) or "기본")


def 남의표식(판, 고른):
    """1.1.15 — 고른 단계의 산출 · 부산출 가운데 다른 회차의 표식(`<파일>.표식.json` — `산출물` 규약)이 붙은 파일 → [(상대 경로, 표식의 회차)].
    다른 폴더에서 복사해 온 회차에서 생긴다(실측: 붓기가 옛 표식을 보고 `부음__<회차>.xlsx` 로 피해 썼는데 마감은 옛 `짓기/부음.xlsx` 를 읽었다)."""
    import 산출물                                              # noqa: PLC0415
    나 = 이회차(판)
    낸, 본 = [], set()
    for s in 고른:
        for p in list(s.산출(판)) + list(s.부산출(판)):
            k = _norm(p)
            if k in 본 or not 판.있나(p):
                continue
            본.add(k)
            m = 산출물._표식읽기(판.상(p))
            if isinstance(m, dict) and m.get("회차") and m.get("회차") != 나:
                낸.append((p, m.get("회차")))
    return 낸


def 표식인수(판, 남):
    """다른 회차 표식을 이 회차 것으로 고쳐 쓴다(쓴 시각은 지금 — 이어 도는 도구 프로세스가 시작하기 전이라 그 도구의 것으로 읽힌다)."""
    import 산출물                                              # noqa: PLC0415
    for p, _r in 남:
        m = dict(산출물.나의표식(), 회차=이회차(판), 폴더=판.폴더, 인수=_r)
        with io.open(판.상(p) + 산출물.표식꼬리, "w", encoding="utf-8") as f:
            f.write(json.dumps(m, ensure_ascii=False))


def _실행(판, 단계들, 고른, 다시, 새로, 엄격, 보기, 잠금곳, 잠금대기, 알림, 로그곳):
    발견수 = 0
    첫문제 = []                                                       # 보기 — 문제를 적고 끝까지 훑은 뒤 첫 코드를 돌려준다
    지난이름 = set()                                                  # 이 실행에서 이미 지나간 단계(둘째 돌기를 가린다)

    def 멈(s, rc, 글):
        if 보기:
            알림("%-10s 문제 rc=%s — %s" % (s.이름, rc, 글))
            첫문제.append(rc)
            return None
        return _멈춤(판, s, rc, 글, 알림)

    for s in 고른:
        둘째 = s.이름 in 지난이름                                     # 둘째 돌기: --새로 · --다시 는 첫 번에만 듣는다(같은 입력이면 건너뛴다)
        지난이름.add(s.이름)
        기록판 = 판읽기(판)
        rec = (기록판.get("단계") or {}).get(s.이름)
        시작 = time.time()
        해당 = s.해당(판)
        if 해당:
            if 둘째:
                continue
            알림("%-10s 해당없음 — %s" % (s.이름, 해당))
            if not 보기:
                _기록(판, s, {"상태": "해당없음", "rc": 0, "끝줄": 해당, "시작": _지금(), "끝": _지금(), "초": 0.0})
            continue
        if s._명령 is None and s._내부 is None:
            알림("%-10s 해당없음 — 명령이 없다" % s.이름)
            continue
        try:
            명령 = s.명령(판)
        except Exception as e:                                         # noqa: BLE001
            명령, 문제 = None, "명령을 짓지 못했다: %s" % e
        else:
            문제 = None
            if 명령 and any(a is None for a in 명령):
                문제 = "명령에 빈 자리가 있다(가정 · 날짜 · 관할) — %s" % 명령
            elif 명령 and not os.path.isfile(os.path.join(판.도구, 명령[0])):
                문제 = "도구가 없다 — %s/%s" % (os.path.basename(판.도구), 명령[0])
            elif s.다시필요(판) and s.이름 not in 다시:
                문제 = "%s — 알고 덮으려면 --다시 %s" % (s.다시필요(판), s.이름)
        if 문제:
            r = 멈(s, 입력오류, 문제)
            if r is None:
                continue
            return r
        h, 쪽, nraw, 빠짐 = 입력해시(판, s, 단계들, 기록판, 명령)
        if 빠짐:
            r = 멈(s, 입력오류, "입력이 없다 — %s" % " · ".join(빠짐))
            if r is None:
                continue
            return r
        # 덮기 금지 — 판단 산출
        if s.이름 not in 다시:
            막 = ["%s(%s)" % (p, x) for p in s.보호(판) for x in [_막까닭(판, s, rec, p)] if x]
            # 8차 회차 2번: 보호할 산출이 가정과 어긋나면(동인원천 원가줄) 보호하고 지나가지 않고 멈춘다. 덮으면 갈래가 고친 몫이 사라지므로
            # 스스로 다시 돌리지 않는다. 사람이 갈래 판을 남기고 --다시 로 덮는다
            어긋 = ["%s(%s)" % (p, x) for p in s.보호(판) if 판.있나(p) for x in [s.보호어긋남(판, p)] if x] if 막 else []
            if 어긋:
                r = 멈(s, 입력오류, "보호된 판단 산출이 가정과 어긋난다: %s. --다시 %s 로 다시 돌린다(덮기 전에 지금 산출을 "
                      "`<이름>.<지문 또는 시각>.보존.json` 으로 남기고 _회차실행/보존.json 에 싣는다. 갈래가 고친 몫은 도구가 옮기지 않는다. "
                      "사람이 보존본에서 옮긴다. 보존본에만 있는 칸은 보존.json 의 `옮길칸` 에 적는다)"
                      % (" · ".join(어긋), s.이름))
                if r is None:
                    continue
                return r
            if 막:
                글 = "판단 산출이 있다 — 덮지 않는다: %s · 덮으려면 --다시 %s" % (" · ".join(막), s.이름)
                알림("%-10s 보호 — %s" % (s.이름, 글))
                옛 = _옛판(판, s, rec, 명령, h, 막)                     # 판정 6회차 E6-1. 옛 키트 판 산출을 쓰는지 가린다(돌기 끝 · 납품관문이 싣는다)
                시험 = None
                if 옛 and 옛["종류"] != "사람확정":                     # 판정 9회차 D9-1 · J9-2. 덮지 않는 이름으로 새 판 도구를 시험해 본다
                    if 보기:
                        알림("%-10s (보기) 새 판 시험: 도구를 %s 아래 시험 이름으로 돌려 새 신호를 본다" % (s.이름, 시험곳))
                    else:
                        시험 = 새판시험(판, s, 명령, h)
                        if 시험["결과"] == "같음":                       # 다름 · 못함은 아래 경보 글에 붙어 나간다
                            알림("%-10s 새 판 시험: %s" % (s.이름, 시험["글"]))
                            옛 = None
                        else:
                            옛 = dict(옛, 글="%s. 새 판 시험: %s" % (옛["글"], 시험["글"]), 시험=시험["결과"])
                if 옛:
                    알림("%-10s %s: %s" % (s.이름, "참고" if 옛["종류"] == "사람확정" else "경보", 옛["글"]))
                if not 보기:
                    if not 시험:
                        새신호싣기(판, s.이름, None)                      # 옛 판이 아니면 지난 시험 줄을 지운다
                    _기록(판, s, dict({"상태": "보호", "rc": 0, "끝줄": 글[:220], "시작": _지금(), "끝": _지금(), "초": 0.0,
                                     "입력해시": h, "보호산출": 산출해시(판, s)}, **({"옛판": 옛} if 옛 else {}),
                                     **({"시험": {k: 시험[k] for k in ("결과", "글", "산출", "기준")}} if 시험 else {})))
                continue
        # 건너뛰기 — 같은 입력으로 끝났고 산출이 남아 있다
        if ((둘째 or (not 새로 and s.이름 not in 다시)) and rec and rec.get("상태") in 끝난상태
                and not (엄격 and rec.get("rc") != 0)
                and h in (rec.get("입력해시"), rec.get("끝입력해시"))
                and all(판.있나(p) for p in s.산출(판))):
            알림("%-10s 건너뜀 — 같은 입력(%s · %s)%s" % (s.이름, h[:10], rec.get("끝"), " · 둘째 돌기" if 둘째 else ""))
            continue
        # 판정 7회차 O7-2 · K7-2. 여기까지 온 보호 산출(--다시 · 둘째 돌기)은 덮기 전에 남긴다. 사람 확정판은 덮지 않는다
        덮을 = [(p, x) for p in s.보호(판) for x in [_막까닭(판, s, rec, p)] if x]
        확정들 = [p for p, _x in 덮을 if _사람확정(_읽기(판.상(p)))]
        if 보기:
            알림("%-10s 돈다 — %s%s" % (s.이름, " ".join(명령) if 명령 else "(내부)", " [엑셀 잠금]" if s.엑셀 else ""))
            if [p for p, _x in 덮을 if p not in 확정들]:
                알림("%-10s 덮기 전에 보존: %s" % (s.이름, " · ".join(p for p, _x in 덮을 if p not in 확정들)))
            if 확정들:
                알림("%-10s 사람 확정판은 덮지 않고 새 산출을 .새판.json 으로: %s" % (s.이름, " · ".join(확정들)))
            continue
        # 돈다
        로그 = os.path.join(로그곳, "%s.txt" % s.이름)
        io.open(로그, "w", encoding="utf-8").write("# %s · %s · %s\n" % (s.이름, _지금(), " ".join(명령) if 명령 else "(내부)"))
        def 쓰기(t, 로그=로그):
            with io.open(로그, "a", encoding="utf-8") as f:
                f.write(t + "\n")
        보존들 = []
        for p, x in 덮을:
            if p in 확정들:
                continue
            q = 보존하기(판, s, rec, p, x)
            보존들.append({"원래": p, "보존": q})
            말 = "덮기 전에 남김: %s(%s). 보존본 %s. 되살리려면 보존본을 원래 이름 %s 으로 되돌린다(목록 %s/%s)" % (p, x, q, p, 작업곳, 보존목록)
            쓰기(말)
            알림("%-10s 보존: %s" % (s.이름, 말))
        잠시 = {}                                                       # 사람 확정판: 도구가 돌 동안 비켜 두고, 돈 뒤 새 산출은 .새판.json 으로 내고 되돌린다
        for p in 확정들:
            잠시[p] = "%s.확정잠시.json" % os.path.splitext(p)[0]
            os.replace(판.상(p), 판.상(잠시[p]))
            쓰기("사람 확정판 %s 를 도구가 도는 동안 %s 로 비켜 둔다" % (p, 잠시[p]))
        새판들 = []
        앞해시 = {p: (파일해시(판.상(p)), os.stat(판.상(p)).st_mtime_ns) for p in s.산출(판) if 판.있나(p)} if s.보호선언 else {}
        시작때 = _지금()
        앞목록 = _raw목록(판)
        기다림 = 0.0
        try:
            try:
                잠 = 잠금(엑셀잠금곳(잠금곳), 대기초=잠금대기, 누구="%s · %s" % (판.표기, s.이름)) if s.엑셀 else None
                if 잠:
                    기 = time.time()
                    잠.__enter__()
                    기다림 = time.time() - 기
                try:
                    시작 = time.time()
                    if s._앞:
                        s._앞(판)
                    if s._내부:
                        rc = s._내부(판, 쓰기)
                    else:
                        rc = 도구돌기(판, 명령, 로그=로그)["rc"]
                    if s._뒤 and isinstance(rc, int):
                        rc = s._뒤(판, rc, 쓰기)
                finally:
                    if 잠:
                        잠.__exit__()
            except 잠금시간초과 as e:
                return _멈춤(판, s, 입력오류, "엑셀 잠금을 잡지 못했다: %s" % e, 알림)
            except KeyboardInterrupt:
                _멈춤(판, s, 입력오류, "중단(사용자)", 알림)
                raise
            except Exception as e:                                         # noqa: BLE001. 실행기 안 단계(내부 · 앞 · 뒤)의 오류도 기록하고 멈춘다
                쓰기("%s: %s" % (type(e).__name__, e))
                return _멈춤(판, s, 입력오류, "단계 안에서 오류. %s: %s" % (type(e).__name__, str(e)[:160]), 알림)
        finally:
            for p, q in 잠시.items():
                if 판.있나(p) and 파일해시(판.상(p)) != 파일해시(판.상(q)):
                    새 = "%s.새판.json" % os.path.splitext(p)[0]
                    os.replace(판.상(p), 판.상(새))
                    새판들.append({"원래": p, "새판": 새})
                os.replace(판.상(q), 판.상(p))
                쓰기("사람 확정판 %s 를 되돌렸다%s" % (p, ". 이번 판 도구 산출은 %s" % 새판들[-1]["새판"] if 새판들 and 새판들[-1]["원래"] == p else ""))
        초 = time.time() - 시작
        뒤목록 = _raw목록(판)
        자동 = sorted(p for p, v in 뒤목록.items() if 앞목록.get(p) != v and _norm(p) not in {_norm(x) for x in s.산출(판)})
        _해시기억.clear()
        허용 = (0,) if 엄격 else s.허용
        찍은 = []
        if s.보호선언 and 명령:                                        # 판정 7회차 H7-6. 이번에 지은 보호 산출 안에 판 표지를 찍는다(사람 확정판은 건드리지 않는다)
            찍은 = _판표지찍기(판, s, 도구지문(판.도구, 명령[0]), [p for p in s.산출(판) if p not in 확정들 and 판.있나(p) and (
                rc in 허용 or (파일해시(판.상(p)), os.stat(판.상(p)).st_mtime_ns) != 앞해시.get(p))] + [x["새판"] for x in 새판들])
            _해시기억.clear()
        h끝, _쪽2, _n2, _b2 = 입력해시(판, s, 단계들, 판읽기(판), 명령, 덤뺄=자동)
        글 = io.open(로그, encoding="utf-8", errors="replace").read()
        상태 = ("통과" if rc == 0 else "발견") if rc in 허용 else ("시간초과" if rc == "시간초과" else ("미구현" if rc == 미구현 else "실패"))
        rec새 = {"상태": 상태, "rc": rc, "시작": 시작때, "끝": _지금(), "초": round(초, 1), "잠금기다림초": round(기다림, 1), "판": 판.키트판(),
                "도구지문": 도구지문(판.도구, 명령[0]) if 명령 else None,      # 판정 6회차 E6-1. 보호 산출이 어느 도구 판인지 뒤에 가린다
                "입력해시": h, "끝입력해시": h끝, "입력": 쪽, "raw파일수": nraw, "산출": 산출해시(판, s),
                "산출해시": _sha(json.dumps(산출해시(판, s), sort_keys=True).encode("utf-8")), "자동산출": 자동,
                "끝줄": s.끝줄글(판, 글) if rc in 허용 else 끝줄(글), "로그": os.path.relpath(로그, 판.폴더).replace("\\", "/"), "명령": 명령 or ["(내부)"]}
        for x in 보존들:                                               # 판정 8회차 N8-1 · O8-2. 보존본에만 있는 칸을 사람이 옮길 후보로 싣는다
            칸 = 옮길칸(판, x["보존"], x["원래"])
            x["옮길칸"] = 칸
            옮길칸싣기(판, x["보존"], 칸)
            if 칸:
                고친 = [c for c in 칸 if c.get("까닭") != "보존본에만 있다"]
                말 = ("보존본 %s 에만 있거나 사람이 고쳤는데 새 산출 %s 에서 도구값으로 돌아간 칸 %d개: %s%s. 도구는 옮기지 않는다. "
                      "사람이 보존본에서 새 산출로 옮기거나 옮기지 않을 까닭을 적는다(목록 %s/%s 의 옮길칸)" % (
                          x["보존"], x["원래"], len(칸), " · ".join("%s %d" % (c["키"], c["개수"]) for c in 칸),
                          (". 사람이 고친 칸(도구원본과 보존본이 다름): %s" % " · ".join(c["키"] for c in 고친)) if 고친 else "", 작업곳, 보존목록))
                하위글 = ["%s: 보존본 %s 새 산출 %s" % (h["길"], h["보존본"], h["새산출"]) for c in 고친 for h in (c.get("하위") or [])[:2]]
                if 하위글:                                             # 판정 11회차 O11-2. 무엇이 다른지(칸마다 앞 둘. 전부는 옮길칸 하위)
                    말 += ". 다른 곳 예: " + " / ".join(하위글)
                쓰기(말)
                알림("%-10s 경보: %s" % (s.이름, 말))
        if 보존들:
            rec새["보존"] = 보존들
        if 찍은:
            rec새["판표지"] = 찍은
        if 새판들:
            rec새["새판"] = 새판들
        _기록(판, s, rec새)
        if 상태 in 끝난상태 and "_raw/엔진_결과.json" in s.산출(판):      # 고침 33회(한섬 N19-5). 새 엔진 값으로 새신호 값영향을 다시 잰다
            새신호값영향다시(판)
        if s.보호선언 and 상태 in 끝난상태 and not 새판들:              # 이번 판 도구 산출이 섰다. 지난 새 판 시험 줄은 낡았다
            새신호싣기(판, s.이름, None)
        알림("%-10s %s rc=%s %6.1f초  %s" % (s.이름, 상태, rc, 초, rec새["끝줄"]))
        if 새판들:                                                      # 판정 7회차 O7-2. 사람 확정판은 그대로 두었다. 맞대 보라는 경보를 보호 판정으로 싣는다(납품관문이 읽는다)
            새글 = "%s: 사람 확정판은 --다시 로도 덮지 않았다(%s). 이번 판 도구 산출은 %s 로 냈다. 두 파일을 맞대 보고 옮길 것을 사람이 정한다" % (
                s.이름, " · ".join(x["원래"] for x in 새판들), " · ".join(x["새판"] for x in 새판들))
            알림("%-10s 경보: %s" % (s.이름, 새글))
        if 새판들 and 상태 in 끝난상태:
            _기록(판, s, {"상태": "보호", "rc": 0, "끝줄": 새글[:220], "시작": _지금(), "끝": _지금(), "초": 0.0, "입력해시": h,
                         "보호산출": 산출해시(판, s), "옛판": {"종류": "새판", "판": "새판", "글": 새글, "지금지문": rec새["도구지문"],
                                                          "막": [x["원래"] for x in 새판들], "새판": 새판들}})
        if rc not in 허용:
            알림("멈춤 — %s (rc %s) · 로그 %s" % (s.이름, rc, rec새["로그"]))
            return rc if isinstance(rc, int) else 발견
        if rc != 0:
            발견수 += 1
    if 첫문제:
        return 첫문제[0]
    if 발견수:
        알림("다 돌았다 — 허용된 발견 %d단계(납품관문이 다시 본다)" % 발견수)
    return 통과


def _기록(판, s, rec):
    def 고침(d):
        지난 = d["단계"].get(s.이름) or {}
        if rec.get("상태") in ("보호", "해당없음") and 지난.get("상태") in 끝난상태:
            지난 = dict(지난, 마지막판정=rec)                          # 끝난 기록은 두고 판정만 덧붙인다
            d["단계"][s.이름] = 지난
        else:
            d["단계"][s.이름] = rec
        d["이력"].append({"단계": s.이름, "상태": rec.get("상태"), "rc": rec.get("rc"), "시작": rec.get("시작"),
                        "초": rec.get("초"), "입력해시": (rec.get("입력해시") or "")[:16]})
    판고치기(판, 고침)


def _멈춤(판, s, rc, 글, 알림):
    알림("%-10s 실패 rc=%s — %s" % (s.이름, rc, 글))
    _기록(판, s, {"상태": "실패", "rc": rc, "끝줄": 글[:220], "시작": _지금(), "끝": _지금(), "초": 0.0})
    알림("멈춤 — %s (rc %s)" % (s.이름, rc))
    return rc


# ══════════════════════════════════════════════════════════ 기록 · 상태 · 목록

def 판단기록(판, 단계이름, 토큰, 호출, 초, 기록자, 모델=None, 메모=None):
    """판단 구간 한 줄을 진행판 `판단구간[]` 에 더한다 → 그 줄."""
    for 이름, v in (("토큰", 토큰), ("호출", 호출)):
        if v is None or int(v) < 0:
            raise 입력문제("%s 은(는) 0 이상의 정수다" % 이름)
    if 초 is None or float(초) < 0:
        raise 입력문제("초 는 0 이상의 수다")
    if not 단계이름 or not 기록자:
        raise 입력문제("단계 · 기록자 가 있어야 한다")
    줄 = {"단계": 단계이름, "토큰": int(토큰), "호출": int(호출), "초": round(float(초), 1), "기록자": 기록자, "때": _지금(),
         "키트판": 판.키트판().get("ADDER")}
    if 모델:
        줄["모델"] = 모델
    if 메모:
        줄["메모"] = 메모
    판고치기(판, lambda d: d["판단구간"].append(줄))
    return 줄


def 상태글(판, 단계들):
    d = 판읽기(판)
    L = ["진행판 — %s · %s · T %s · F %s · 결산월 %s" % (판.표기, 판.국가, 판.T, 판.F, 판.결산월)]
    본 = set()
    for s in 단계들:
        if s.이름 in 본:                                              # 둘째 돌기 자리: 기록은 하나다
            continue
        본.add(s.이름)
        r = d["단계"].get(s.이름)
        if not r:
            if s.기본:
                L.append("  %-10s -" % s.이름)
            continue
        L.append("  %-10s %-6s rc=%-4s %7s초  %s  %s" % (s.이름, r.get("상태"), r.get("rc"), r.get("초"), r.get("끝") or "", r.get("끝줄") or ""))
    합 = {}
    for x in d["판단구간"]:
        a = 합.setdefault(x["단계"], [0, 0, 0.0, 0])
        a[0] += x["토큰"]; a[1] += x["호출"]; a[2] += x["초"]; a[3] += 1
    if 합:
        L.append("판단 구간")
        for k, (t, c, sec, n) in 합.items():
            L.append("  %-10s 토큰 %s · 호출 %d · %.0f초 · %d줄" % (k, format(t, ","), c, sec, n))
    기 = sum(r.get("초") or 0 for r in d["단계"].values() if isinstance(r, dict))
    L.append("도구 구간 합 %.0f초 · 판단 구간 합 %.0f초" % (기, sum(x["초"] for x in d["판단구간"])))
    return "\n".join(L)


재실행차례 = (
    ("판 올리기", "`/adder:키트갱신`(또는 키트 사본 갈기) — 스크립트 · 생성기를 새 판으로. 회사 폴더의 가정 · _raw 는 그대로"),
    ("워크북 길", "결과물은 워크북이다(한국어판 · 영어판). 레터는 내지 않는다. 옛 회차의 레터 산출(레터_*.md · 레터_*.html · 레터_초안.장부.json · "
               "_raw/레터원고/ · _raw/편집목록.json · _raw/교열/ · 모션/)은 워크북 길이 읽지 않는다. 그대로 두거나 `_기록/` 으로 옮긴다. "
               "0번 요약의 저자 글은 가정의 Narrative 짧은 키에 쓴다(갈래 W_요약원고). 레터부록.json · 레터_가격성립.json · 레터_주가.csv · 레터_지수.csv 는 "
               "남는 도구가 읽으니 옮기지 않는다"),
    ("원천 리스구분(미국 · US GAAP)", "A2 보정본이 보호돼 원천 단계가 다시 돌지 않는다 — `sec_원천.py` 를 다른 출력으로 돌려 「리스구분」 칸만 보정본에 옮긴 뒤 `리스판정.py <가정> --고치기`"),
    ("βU 재료", "`βU다시셈.py 축소 <T 창 산출> --비교 <F 창 산출> --가정 <가정>`(창 이동 폭 · 서열 하한 · 미국 대상 자체) — 판단으로 받으면 가정 3번 10 · 근거에. "
               "βU 재료가 여럿이면 `구조.할인.유사기업파일` 에 쓴 판을 적는다(없으면 창 끝 날짜로 고른다)"),
    ("영구기간 자본비용 · 안정 성장 정합(1.1.5)", "`안정성장.py <가정>` 으로 영구기간 βU · D/E 세 판(업종 성숙 평균 · Levered Beta 1.0 · 수렴 없음)을 보고, 기본 규칙을 받으면 "
                                         "`--쓰기 업종성숙`(WACC 부터 전면 — 자체검사 54). 재투자 방향 요건이 서면 판단대장에 「재투자 방향」 줄(55), 연장 트리거 · 주식보상 · "
                                         "적자 부문 경보는 가정의 관측 또는 검토의견 R-171 ~ R-173(56 ~ 58)"),
    ("RONIC 정의 · 레짐 · 고객 경로(1.1.6)", "`안정성장.py <가정>` 의 ⑦ RONIC 정합이 경보면 판단대장에 「RONIC 기준」 줄(어느 투하자본 기준으로 정했나 — 60). "
                                        "레짐 기대값을 셈할 회차는 가정 `관측.레짐`(묶음 · 확률 규칙) → `레짐.py <가정>`(61). 고객 수 · 고객당 매출이 공시된 회차는 최상위 "
                                        "`고객경로` → `고객경로.py <가정> --쓰기`(원가가 판매량에 연동하면 `--원가 매출` · 가리키는 자리는 `--걷기` — 62) → 짓기부터"),
    ("레짐 기저율 밖(1.1.7)", "레짐 표를 선언한 회차는 `레짐.py <가정>` 을 다시(기저율 밖이면 확률 · 기대값 줄이 빠지고 사실만 · 구간 · 넓힌 집단)"),
    ("원천 조립 태그(1.1.8)", "원천 조립(국내 `dart_원천` · 미국 `sec_원천`)이 흔한 계정 태그 · 회계연도 말 재무기준일을 새로 안다 — A2 보정본은 보호되니 "
                           "그대로 두고, 원천부터 다시 도는 회차만 새 조립을 본다(미국 Other current assets 는 13 → 15 · 값 영향)"),
    ("52/53주 회계연도 · βU 재료(1.1.9)", "재무기준일이 월말이 아닌 52/53주 회사는 기간 축이 가장 가까운 월말로 선다 — 가정의 소수 개월 열 키(8.9M26A 따위)를 "
                                     "`가정열맞춤.py <가정> --옛ID` 로 새 ID(9M26A · 4Q26E)로 옮긴 뒤 `--새로 --부터 짓기`(결산월이 어긋나면 기간 축이 오류로 바른 결산월을 알린다). "
                                     "월말 재무기준일 회사는 축 · 값이 그대로다. "
                                     "1.1.20 — 열을 옮기면 엔진으로 셈해 둔 재료(`Narrative.자료` · 글이 「파일:」 로 부르는 `_raw/<이름>.json` — 대안 · 반대 논거의 "
                                     "주당가치 따위)는 옛 열 · 옛 엔진 값이다. 도구가 `_raw/열옮김.json` 에 낡음을 표시하니 지금 가정으로 다시 셈해 넣는다"
                                     "(그대로 두면 자체검사 65 가 막는다 · 열 · 엔진과 무관한 재료는 `--재료확인 <키>`)"),
    ("옛 판 빈 자리(1.1.19)", "앞 판 회차는 새 판이 읽는 칸이 비어 있을 수 있다 — `자본비용.채택` 의 근거 · `관측.외부범위` 줄의 「독립」 · "
                          "`WACC근거` 의 템플릿 자리표시 · 추정 근거표가 까닭을 묻는 줄의 근거 셋째 칸. 아래 「할 일」 이 자리만 알린다(값 · 글은 짓지 않는다 — "
                          "판단대장 · 조사 산출의 글을 옮겨 채운다)"),
    ("주가 · 지수", "날짜 둘 회차는 `--단계 주가,지수` 를 신호 앞에(갭해석의 재료 — `--종목` 이 있어야 주가를 받는다)"),
    ("짓기부터", "생성기 · 명세 지문이 바뀐 판이면 `--새로` 로 짓기부터(붓기 · 마감은 검토의견만 고쳐도 다시 돈다 — 1.1.4)"),
)


def 재실행안내(폴더, 가정경로=None):
    """1.1.4(R2 · R20 · P-08 · P-11) — 앞 판으로 완주한 회차를 새 판으로 다시 돌 때의 차례와, 이 폴더에서 걸릴 자리 → 글 줄 목록."""
    줄 = ["재실행 차례 — 앞 판으로 완주한 회차(판단 산출이 있는 폴더)"]
    for i, (이름, 글) in enumerate(재실행차례, 1):
        줄.append("  %d. %s — %s" % (i, 이름, 글))
    본 = []
    피 = glob.glob(os.path.join(폴더, "_raw", "peers", "βU_*.json"))
    if len(피) > 1:
        try:
            import 피어경로                                     # noqa: PLC0415
            g = _읽기(가정경로) if 가정경로 else None
            r = 피어경로.βU재료고르기(폴더, g if isinstance(g, dict) else None)
            본.append("βU 재료 %d판 — 갭해석이 고르는 판: %s(%s)" % (len(피), r["상대"] if r else "없음", r["까닭"] if r else "-"))
        except Exception:                                    # noqa: BLE001
            pass
    try:
        g = _읽기(가정경로) if 가정경로 else None
        if isinstance(g, dict) and (((g.get("구조") or {}).get("할인") or {}).get("영구WACC") or "예측과같음") == "예측과같음":
            본.append("영구기간 자본비용이 예측기간과 같다(수렴 없음) — 1.1.5 기본 규칙은 업종 성숙 평균(`안정성장.py <가정> --쓰기 업종성숙` · 자체검사 54)")
    except Exception:                                        # noqa: BLE001
        pass
    try:
        g = _읽기(가정경로) if 가정경로 else None
        if isinstance(g, dict):
            a = _읽기(os.path.join(폴더, "_raw", "안정성장.json")) or {}
            if (a.get("RONIC정합") or {}).get("경보"):
                본.append("영구 RONIC 과 예측기간의 투하자본 정의가 갈린다 — 판단대장 「RONIC 기준」 줄(1.1.6 · 자체검사 60)")
            import 고객경로 as _고                             # noqa: PLC0415
            for 선 in _고.선언들(g):
                x = _고._구분(g, int(선["구분"])) or {}
                if not (x.get("경로") == "수준" and x.get("판매량꼴") == "저량"):
                    본.append("고객경로 구분 %s 선언이 있는데 엔진 칸에 옮기지 않았다 — `고객경로.py <가정> --쓰기`(1.1.6 · 자체검사 62)" % 선["구분"])
    except Exception:                                        # noqa: BLE001
        pass
    try:                                                     # 1.1.20 — 열을 옮긴 뒤 다시 셈하지 않은 재료(`가정열맞춤` 의 낡음 표시)
        g = _읽기(가정경로) if 가정경로 else None
        import 가정열맞춤 as _열                               # noqa: PLC0415
        낡 = _열.낡은재료(g if isinstance(g, dict) else None, 폴더)
        if 낡:
            본.append("열을 옮긴 뒤 다시 셈하지 않은 재료 %d개를 글이 부른다 — %s. 옛 열 · 옛 엔진 값이니 지금 가정으로 다시 셈해 넣는다"
                      "(재료를 지은 스크립트를 다시 돈다). 열 · 엔진과 무관하면 "
                      "`가정열맞춤.py <가정> --재료확인 <키>`(자체검사 65)" % (len(낡), " · ".join(x["키"] for x in 낡[:8])))
    except Exception:                                        # noqa: BLE001
        pass
    try:
        g = _읽기(가정경로) if 가정경로 else None
        if isinstance(g, dict) and ((g.get("메타") or {}).get("재무기준일") not in (None, "", (g.get("메타") or {}).get("평가기준일"))) \
                and not os.path.exists(os.path.join(폴더, "레터_주가.csv")):
            본.append("날짜 둘 회차인데 레터_주가.csv 가 없다 — `--단계 주가` 를 신호 앞에(`--종목` 과 함께)")
    except Exception:                                        # noqa: BLE001
        pass
    if 본:
        줄.append("이 폴더에서 볼 것")
        줄 += ["  · " + x for x in 본]
    try:
        할 = 빈자리할일(폴더, 가정경로)
    except Exception as e:                                   # noqa: BLE001
        할 = ["빈 자리를 다 보지 못했다 — %s: %s" % (type(e).__name__, ("%s" % e)[:120])]
    if 할:
        줄.append("할 일 — 옛 판 회차의 빈 자리(값 · 글은 짓지 않는다 — 자리만 알린다)")
        줄 += ["  · " + x for x in 할]
    return 줄


# 자체검사 할인율 ⑬(1.1.15)과 같은 꼴 — 템플릿의 「(출처 — …)」 · 「(기준일 — …)」 · 「(비고)」
_틀자리꼴 = re.compile(r"\((?:출처|기준일)\s*—[^)]*\)|^\(비고(?:\s*—[^)]*)?\)$")


def 빈자리할일(폴더, 가정경로=None):
    """1.1.19 — 앞 판으로 완주한 회차에서 새 판이 읽는 칸이 빈 자리 → [글]. 값 · 글을 짓지 않고 자리만 알린다.
      ① `자본비용.채택` 의 근거(가정 · 레터부록.json 의 `자본비용` — 대안이 있으면 채택 사양과 근거 글을 적는다)
      ② `관측.외부범위` 줄의 「독립」(비우면 추정 근거표가 독립 대조로 센다)
      ③ `WACC근거` 의 템플릿 자리표시(Unlevered Beta 10 은 언제나 · 다른 줄은 사실 글과 섞였을 때 — 자체검사 ⑬ 과 같은 꼴)
      ④ 추정 근거표(`_raw/추정근거.json` — 지금 가정과 해시가 같을 때)의 무게 한 문단 이상인 줄 가운데 까닭이 빈 줄 ·
         근거 칸이 없는 규칙 줄 · 범위 판정을 하지 않은 줄(정의 다름 · 한 점) · 근거 칸 글 안의 숫자 알림. 해시가 다르거나 없으면 다시 지으라고 알린다"""
    g = _읽기(가정경로) if 가정경로 else None
    if not isinstance(g, dict):
        return []
    낸 = []
    # ① 자본비용 「채택」 근거
    자 = None
    if isinstance(g.get("자본비용"), dict):
        자 = (os.path.basename(가정경로), g["자본비용"])
    if 자 is None:
        try:
            import 자본비용옮기기 as _자                        # noqa: PLC0415
            부 = _자.부록읽기(가정경로).get("자본비용")
            if isinstance(부, dict):
                자 = ("레터부록.json", 부)
        except Exception:                                    # noqa: BLE001
            pass
    if 자 is not None:
        채 = 자[1].get("채택")
        if not (isinstance(채, dict) and ("%s" % (채.get("근거") or "")).strip()):
            낸.append("자본비용 「채택」 근거가 비었다(%s `자본비용.채택` %s) — 채택 사양 · 근거 글(판단대장의 자본비용 판단)을 적는다"
                     % (자[0], "없음" if not isinstance(채, dict) else "의 근거 빔"))
    # ② 외부 범위 「독립」
    없는 = []
    for n, d in [(os.path.basename(가정경로), g)]:
        for i, x in enumerate(((d.get("관측") or {}) if isinstance(d.get("관측"), dict) else {}).get("외부범위") or []):
            if isinstance(x, dict) and not isinstance(x.get("독립"), bool):
                없는.append("%s 관측.외부범위[%d] %s" % (n, i, ("%s" % (x.get("항목") or x.get("이름") or ""))[:30]))
    if 없는:
        낸.append("`관측.외부범위` 줄에 「독립」 이 없다 — 그 범위를 가정을 정하는 데 썼으면 거짓 · 따로 잰 대조면 참(%s)" % " · ".join(없는[:4]))
    # ③ WACC근거 템플릿 자리표시
    for 번, v in sorted(((g.get("WACC근거") or {}) if isinstance(g.get("WACC근거"), dict) else {}).items(), key=lambda kv: "%s" % kv[0]):
        칸 = [("%s" % x).strip() for x in (v if isinstance(v, (list, tuple)) else [v]) if x]
        걸 = [c for c in 칸 if _틀자리꼴.search(c)]
        섞임 = [c for c in 걸 if len(_틀자리꼴.sub("", c).strip(" /—-·")) > 0]
        if 걸 and ("%s" % 번 == "10" or 섞임):
            넷 = list(v) if isinstance(v, (list, tuple)) else [v]
            빈칸 = "" if len(넷) >= 3 and ("%s" % (넷[2] or "")).strip() else " · 셋째 칸(까닭) 빔"
            낸.append("`WACC근거.%s` 에 템플릿 자리표시 「%s」%s — 판단대장 · `자본비용.채택.근거` 의 글을 옮겨 근거 넷(관측 · 기준일 · 까닭 · 비고)을 "
                     "사실로 채운다(채우는 도구 없음 · 값은 그대로)" % (번, _틀자리꼴.search((섞임 or 걸)[0]).group(0)[:30], 빈칸))
    # ④ 추정 근거표
    낸 += _근거표할일(폴더, 가정경로, g)
    return 낸


def _근거표할일(폴더, 가정경로, g):
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "추정근거.json")
    근 = _읽기(p)
    다시 = "`추정근거.py %s` 를 다시 돌려 근거표의 빈 까닭 · 범위 판정 · 근거 칸 숫자 알림을 본다" % os.path.basename(가정경로)
    if not isinstance(근, dict):
        return ["추정 근거표(_raw/추정근거.json)가 없다 — " + 다시]
    try:
        import 장부 as _L                                     # noqa: PLC0415
        if 근.get("가정해시") != _L._해시(g):
            return ["추정 근거표가 지금 가정과 다르다(가정 해시) — " + 다시]
    except Exception:                                        # noqa: BLE001
        pass
    낸 = []
    빔, 규칙 = [], []
    for b in 근.get("블록") or []:
        for z in b.get("줄") or []:
            if (z.get("무게") or {}).get("표지") not in ("두문단", "한문단"):
                continue
            출 = z.get("까닭출처")
            if 출 is None:                                    # 1.1.19 전 근거표 — 빈자리 · 가정 종류로 가른다
                if z.get("까닭"):
                    출 = "근거 칸"
                else:
                    출 = "빔" if any(x.get("번호") and x.get("종류") != "규칙" for x in z.get("가정") or []) else "근거 칸 없음"
            if 출 == "빔":
                빔.append(z.get("id"))
            elif 출 == "근거 칸 없음":
                규칙.append(z.get("id"))
    if 빔:
        낸.append("무게가 한 문단 이상인 줄의 근거 셋째 칸(까닭)이 비었다 — %s(근거 칸에 까닭 글을 옮긴다)" % " · ".join(빔[:8]))
    if 규칙:
        낸.append("근거 칸이 없는 규칙 · 장부 줄이 무게 한 문단 이상으로 선다 — %s(규칙을 쓴 까닭을 적을 근거 칸 글이 없다)" % " · ".join(규칙[:8]))
    없음 = 근.get("범위판정없음") or []
    if 없음:
        낸.append("실적 범위를 판정하지 않은 줄 %d(정의 다름 · 한 점 — 「범위 밖」 을 쓰지 않는다): %s" % (
            len(없음), " · ".join("%s %s" % (x.get("줄"), x.get("대조")) for x in 없음[:6])))
    알 = 근.get("알림") or []
    if 알:
        낸.append("근거 칸 글 안의 숫자가 지금 값과 다른 자리 %d(값은 그대로 · 글은 자리표시 키로 부른다 — 근거 글을 고칠지 본다): %s" % (
            len(알), " / ".join(알[:3])))
    return 낸


def 목록글(단계들):
    L = []
    본 = set()
    for s in 단계들:
        if s.이름 in 본:
            L.append("%-10s [둘째 돌기: 같은 입력이면 건너뛴다]" % s.이름)
            continue
        본.add(s.이름)
        L.append("%-10s %s%s%s%s" % (s.이름, "" if s.기본 else "[고를 때만] ",
                                    "[엑셀 잠금] " if s.엑셀 else "", ("[별명 %s] " % "·".join(s.별명)) if s.별명 else "", s.설명))
    return "\n".join(L)


# ══════════════════════════════════════════════════════════ 명령줄

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--기록" in argv:                                               # 깃발 꼴 — `--기록 <단계>` = `기록 --단계 <단계>`
        i = argv.index("--기록")
        if i + 1 >= len(argv):
            print("입력 오류 — --기록 뒤에 단계 이름")
            return 입력오류
        argv = ["기록", "--단계", argv[i + 1]] + argv[:i] + argv[i + 2:]
    if "--꾸러미" in argv:
        argv = [x for x in argv if x != "--꾸러미"] + ["--단계", "꾸러미"]
    ap = argparse.ArgumentParser(allow_abbrev=False, description="회차실행 — 결정적 사슬을 단계 이름으로 고르거나 차례로 돈다")
    ap.add_argument("명령", nargs="?", default="돌기", choices=("돌기", "목록", "상태", "기록", "재실행"))
    ap.add_argument("--폴더", default=".", help="회사 폴더(키트가 펴진 곳 · 기본 지금 폴더)")
    ap.add_argument("--가정", default=None)
    ap.add_argument("--국가", default=None, type=str.upper, choices=("KR", "US"))
    ap.add_argument("--미국", action="store_true", help="--국가 US 와 같다")
    ap.add_argument("--평가기준일", default=None, help="평가기준일 T YYYY-MM-DD — 비우면 가정")
    ap.add_argument("--재무기준일", default=None, help="재무기준일 F YYYY-MM-DD — 비우면 가정(없으면 F = T)")
    ap.add_argument("--결산월", type=int, default=None)
    ap.add_argument("--해수", type=int, default=None, help="A2 실적 회계연도 열 수 — 비우면 가정의 기간.실적연도수")
    ap.add_argument("--표기", default=None, help="파일 이름의 회사 표기 — 비우면 가정의 메타.회사명")
    ap.add_argument("--종목", default=None, help="국내 6자리 · 미국 티커(주가 · 캐시 넣기)")
    ap.add_argument("--종가", type=float, default=None, help="평가기준일 종가. 역산 단계의 가격이고, 가정 13번 99 기준일 열이 비었으면 거기에도 넣는다")
    ap.add_argument("--단계", default=None, help="쉼표 — 고른 단계만(사슬 차례로)")
    ap.add_argument("--부터", default=None)
    ap.add_argument("--까지", default=None)
    # 판정 7회차 H7-6. --다시 를 거듭 주면(--다시 원천 --다시 투자능력) 모두 듣는다. --다시 원천 투자능력 꼴도 같다
    ap.add_argument("--다시", nargs="+", action="extend", default=[], help="판단 산출을 알고 덮는다. 이 단계들만(같은 입력이어도 돈다 · 거듭 줄 수 있다)")
    ap.add_argument("--새로", action="store_true", help="같은 입력이어도 다시 돈다(판단 산출은 덮지 않는다)")
    ap.add_argument("--엄격", action="store_true", help="발견(1)도 멈춘다")
    ap.add_argument("--보기", action="store_true", help="돌지 않고 할 일만")
    ap.add_argument("--붓기경보무시", action="store_true")
    ap.add_argument("--언어", default=None, choices=("ko", "en", "둘다"),
                    help="지을 워크북의 언어: ko · en(영어판만) · 둘다. 비우면 진행판 회사 칸에 적힌 지난 값, 그것도 없으면 ko. "
                         "영어판은 영어 원고(_raw/요약원고.en.json)가 있어야 짓는다")
    ap.add_argument("--생성기", default=None, help="스캐폴드 생성기 폴더(환경변수 DCF_GENERATOR 로 넘긴다)")
    ap.add_argument("--표식인수", action="store_true",
                    help="돌 단계의 산출에 다른 회차의 표식이 있으면(다른 폴더에서 복사해 온 회차) 그 표식을 이 회차 것으로 고쳐 쓰고 돈다")
    ap.add_argument("--잠금곳", default=None, help="엑셀 잠금 파일 폴더")
    ap.add_argument("--잠금대기", type=float, default=3600.0, help="엑셀 잠금 기다림(초)")
    ap.add_argument("--상한분", type=float, default=60.0, help="단계 하나의 벽시계 상한(분)")
    ap.add_argument("--도구", default=None, help="도구 폴더(기본 <폴더>/스크립트)")
    ap.add_argument("--토큰", type=int, default=None)
    ap.add_argument("--호출", type=int, default=None)
    ap.add_argument("--초", type=float, default=None)
    ap.add_argument("--기록자", default=None)
    ap.add_argument("--모델", default=None)
    ap.add_argument("--메모", default=None)
    a = ap.parse_args(argv)
    단계들 = 단계표()
    if a.명령 == "목록":
        print(목록글(단계들))
        return 통과
    폴더 = os.path.abspath(a.폴더)
    if a.명령 == "재실행":                                    # 1.1.4 — 앞 판 회차를 새 판으로 다시 돌 때의 차례(돌지 않는다)
        가 = a.가정 or next((p for p in sorted(glob.glob(os.path.join(폴더, "가정_*.json"))) if not re.search(r"예시|템플릿", os.path.basename(p))), None)
        print("\n".join(재실행안내(폴더, 가)))
        return 통과
    if os.path.isdir(os.path.join(폴더, "배포틀")) and os.path.isdir(os.path.join(폴더, "회귀기준선")):
        print("입력 오류 — 키트 본체에서는 돌지 않는다(회사 폴더에 키트를 펴고 거기서 돈다)")
        return 입력오류
    try:
        p = 판(폴더, 가정=a.가정, 국가=("US" if a.미국 else a.국가), 평가기준일=a.평가기준일, 재무기준일=a.재무기준일, 결산월=a.결산월,
              표기=a.표기, 종목=a.종목, 종가=a.종가, 해수=a.해수, 도구=a.도구,
              붓기경보무시=a.붓기경보무시, 생성기=a.생성기, 상한초=a.상한분 * 60,
              표식인수=a.표식인수, 언어=a.언어, 기록=진행판회사(폴더))
    except 입력문제 as e:
        print("입력 오류 — %s" % e)
        return 입력오류
    if a.명령 == "기록":
        try:
            줄 = 판단기록(p, a.단계, a.토큰, a.호출, a.초, a.기록자, a.모델, a.메모)
        except (입력문제, ValueError, TypeError) as e:
            print("입력 오류 — %s" % e)
            return 입력오류
        print("기록했다 — 판단구간 %s" % json.dumps(줄, ensure_ascii=False))
        return 통과
    if a.명령 == "상태":
        print(상태글(p, 단계들))
        return 통과
    if not os.path.isdir(p.도구):
        print("입력 오류 — 도구 폴더가 없다(회사 폴더에 키트가 펴져 있나): %s" % os.path.basename(p.도구))
        return 입력오류
    try:
        고른 = 고르기(단계들, [x.strip() for x in a.단계.split(",") if x.strip()] if a.단계 else None, a.부터, a.까지)
        모르는다시 = [x for x in a.다시 if x not in {s.이름 for s in 단계들}]
        if 모르는다시:
            raise 입력문제("--다시 의 모르는 단계: %s" % " · ".join(모르는다시))
    except 입력문제 as e:
        print("입력 오류 — %s" % e)
        return 입력오류
    for x in a.다시:                                                  # --다시 준 단계는 고른 것에 든다
        if x not in {s.이름 for s in 고른}:
            고른 = [s for s in 단계들 if s in 고른 or s.이름 == x]
    print("회차실행 — %s · %s · T %s · F %s · 결산월 %s · 단계 %d%s" % (p.표기, p.국가, p.T, p.F, p.결산월, len(고른), " (보기)" if a.보기 else ""))
    if p.기록에서:
        print("진행판 회사 칸에서 읽음(인자 · 가정에 없어서): %s" % " · ".join(p.기록에서))
    if p.역산에서:
        print("지난 역산 명령에서 읽음(인자 · 가정에 없어서): %s" % " · ".join(p.역산에서))
    if p.언어고름:
        print(p.언어고름)
    if p.원가줄 and any(s.이름 == "동인원천" for s in 고른):
        print("동인원천 원가줄 대응: --원가줄 \"%s\" (%s). 동인원천을 다시 돌릴 때 이 인자를 넘긴다. 가정 구조.원가줄 의 _대응 으로 적으면 이 인자가 필요 없다"
              % (p.원가줄, "지금 _raw/동인원천.json 의 구조에서 읽음" if p.원가줄출처 == "산출" else "진행판 회사 칸 기억"))
    if any(s.이름 in ("원천", "동인원천") for s in 고른):
        for x in _A1안내(p):
            print(x)
    return 실행(p, 단계들, 고른, 다시=a.다시, 새로=a.새로, 엄격=a.엄격, 보기=a.보기, 잠금곳=a.잠금곳, 잠금대기=a.잠금대기)


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    sys.exit(main())
