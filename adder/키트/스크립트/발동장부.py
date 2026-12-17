# -*- coding: utf-8 -*-
"""발동장부. 갈래 서브에이전트가 실제로 발동해 그 산출을 냈는지를 하네스 훅이 적고, 관문이 그 장부를 읽는다.

얼굴 셋.
  훅    플러그인 훅(`hooks/hooks.json`)이 부른다. 표준입력의 훅 JSON 을 읽어 평가 폴더 `_raw/_발동장부.jsonl` 에 한 줄 덧붙이고,
        같은 줄을 평가 폴더 밖 사본(`~/.dcf캐시/발동장부/<장부번호>.jsonl`)에도 적는다. 줄마다 앞 줄의 사슬 해시를 잇는다.
        PreToolUse 에서는 본선(에이전트 번호 없음)이 Write · Edit 로 갈래 산출이나 장부를 겨누면 거부한다.
        서브에이전트가 제 갈래가 소유하지 않은 갈래 산출(조사관문 갈래 표)을 Write · Edit · 셸 쓰기 · 그 산출을 쓰는 단계의 도구(설정 「산출쓰기도구」)로
        겨누면 거부한다. 표식을 모르는 에이전트는 어느 갈래 산출도 쓰지 않는다. 재개 구간의 본선 변경은 「동시」 로 면제하지 않는다. Bash 는 명령 글에 갈래 산출 이름이
        보이고 키트 도구(python 스크립트/*.py)만 부르는 명령도, 읽기만 하는 명령(설정 「셸읽기」 · `_셸읽기만`)도 아니면 거부한다. 장부 이름이 보이는 Bash 와 장부를 겨누는 Write 는 누구든 거부한다.
        평가 폴더(키트가 펴진 폴더. `.claude/갈래/` 와 `스크립트/조사관문.py` 가 함께 있는 곳) 밖이면 아무것도 하지 않는다.
  점검  조사관문 · 레터게이트가 부른다. 다섯 갈래(A2 · A3 · B1 · C1 · D)마다 발동 기록, 산출 내용이 갈래 종료 때 적은 지문과 같은지,
        그 내용을 누가 처음 냈는지, 본선이 산출을 바꾼 기록, 깊이 하한, 장부 사슬과 사본 대조를 본다. 시각(발동 구간)은 보조다.
  요약  레터가 부록에 싣는 갈래별 발동 표.
  훅표지  훅이 켜져 있다는 표지. 준비점검(설정 「훅표지도구」)을 부르는 Bash 호출의 PreToolUse 에서 훅이 `~/.dcf캐시/발동장부/훅표지/<세션>.json` 에
        시각을 적는다. 준비점검 ⑱ 이 자기 실행 직전에 적힌 표지가 있는지 보고, 없으면 회차 시작 때 막는다(`훅켜짐`).

    python -X utf8 스크립트/발동장부.py 훅 < 훅입력.json
    python -X utf8 스크립트/발동장부.py 점검 --조사폴더 _raw [--옛회차 사유]
    python -X utf8 스크립트/발동장부.py 보기 --조사폴더 _raw

장부의 사건.
  개설  장부 첫 줄. 장부번호 · 폴더 · 키트판
  발동  PreToolUse(Agent · Task). 도구호출 번호, 종류, 설명, 프롬프트 해시, 갈래표식, 지시서 일치율, 그때의 산출 지문
  반환  PostToolUse(Agent · Task). 에이전트 번호, 상태, 도구 호출 수, 걸린 시간
  시작  SubagentStart.  종료  SubagentStop. 대화 기록에서 센 도구 호출 · 웹 열람 · 원문 읽기, 산출을 손댄 흔적, 산출 지문
        재개(SendMessage 로 같은 에이전트를 이어 쓴 판)도 시작 · 종료를 다시 적는다(종료에 재개: true). 점검은 마지막 종료 지문과 맞댄다
  변경  도구 호출 뒤 갈래 산출의 내용이 바뀐 것을 본 때. 그 호출의 에이전트 번호(없으면 본선), 부른 키트 도구, 동시(그 산출의 갈래가 도는 중)
  거부  훅이 막은 호출
  쓰기전  갈래 서브에이전트의 산출 쓰기 호출이 시작된 때(PreToolUse · 도구호출 번호). 병렬 변경 확인의 시각 근거.
        스크립트를 돌리는 셸 호출은 명령 글에 산출 이름이 없어도 제 갈래 산출을 겨눈 호출로 적는다(보조 스크립트 쓰기)
명령 글은 적지 않는다(인증값이 섞일 수 있다). 해시와 키트 도구 이름만 적는다.

한계. 이 장부는 하네스 훅이 쓰지만 의도적 위조를 기계로 다 막지 못한다. 깊이만 채우는 빈 갈래, 갈래가 도는 동안 이름을 숨긴 본선 쓰기,
평가 폴더 밖 사본까지 함께 고치는 일, 훅을 끈 채 산출 시각을 옛날로 돌린 옛 회차 위장이 그렇다. 그래서 갈래별 발동 요약을 레터 부록에 싣고 사람이 본다.
갈래표식은 갈래 지시서(`.claude/갈래/*.md`) 첫 줄의 `<!-- 갈래표식: B1 -->` 이다. 문턱은 `발동장부설정.json` 이다.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import glob
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import time
import uuid

여기 = os.path.dirname(os.path.abspath(__file__))
설정곳 = os.path.join(여기, "발동장부설정.json")
표식꼴 = re.compile(r"갈래표식\s*[:：]\s*([A-Z][A-Z0-9]{0,3})")
경로꼴 = re.compile(r"(?:[A-Za-z]:[\\/]|/)[^\s`'\"<>|*?(){}\[\],]+")
도구이름꼴 = re.compile(r"(?:스크립트[/\\])([\w가-힣βΒ\-]+\.py)\b")
키트도구명령 = re.compile(r"^\s*(?:[A-Za-z_]\w*=\S*\s+)*(?:\S*[/\\])?(?:python3?|py)(?:\.exe)?(?:\s+-[A-Za-z]+(?:\s+utf8)?)*\s+"
                        r"\"?(?:\S*[/\\])?스크립트[/\\][\w가-힣βΒ\-]+\.py\"?(?:\s|$)")
거르기명령 = re.compile(r"^\s*(?:tail|head|grep|wc|sort|cut|uniq|cat\s*$)\b")
에이전트도구 = ("Agent", "Task")
쓰기도구 = ("Write", "Edit", "MultiEdit", "NotebookEdit")
장부낱말 = "_발동장부"


def 설정읽기(경로: str | None = None) -> dict:
    with io.open(경로 or 설정곳, encoding="utf-8") as f:
        return json.load(f)


def _지금() -> float:
    return time.time()


def _iso(t) -> str:
    try:
        return dt.datetime.fromtimestamp(float(t)).astimezone().isoformat(timespec="seconds")
    except (TypeError, ValueError, OSError):
        return "-"


def _해시(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8", "surrogatepass")).hexdigest()


def 표식들(글: str) -> list[str]:
    본 = []
    for m in 표식꼴.finditer(글 or ""):
        if m.group(1) not in 본:
            본.append(m.group(1))
    return 본


def _판(s) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", str(s or ""))[:3]) or (0,)


# ── 평가 폴더 찾기 ──────────────────────────────────────────────

def _키트원본인가(p: str) -> bool:
    """플러그인 설치 폴더나 저장소의 키트 원본이면 평가 폴더가 아니다."""
    뿌리 = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if 뿌리:
        r = os.path.realpath(뿌리)
        if os.path.realpath(p) == r or os.path.realpath(p).startswith(r + os.sep):
            return True
    return os.path.isfile(os.path.join(os.path.dirname(p), ".claude-plugin", "plugin.json"))


def 평가폴더(시작: str | None, 깊이: int = 6) -> str | None:
    if not 시작:
        return None
    p = os.path.abspath(os.path.expanduser(시작))
    for _ in range(깊이):
        if (os.path.isdir(os.path.join(p, ".claude", "갈래"))
                and os.path.isfile(os.path.join(p, "스크립트", "조사관문.py"))):
            return None if _키트원본인가(p) else p
        q = os.path.dirname(p)
        if q == p:
            break
        p = q
    return None


def _글속폴더(글: str) -> str | None:
    본 = set()
    for m in 경로꼴.finditer(글 or ""):
        후 = m.group(0).rstrip(".:;")
        if 후 in 본:
            continue
        본.add(후)
        if len(본) > 40:
            break
        f = 평가폴더(후)
        if f:
            return f
    return None


def _가리킴곳(세션: str) -> str:
    return os.path.join(tempfile.gettempdir(), "adder_발동장부", re.sub(r"[^\w\-]", "_", 세션 or "세션없음") + ".json")


def _가리킴읽기(세션: str) -> list[str]:
    try:
        with io.open(_가리킴곳(세션), encoding="utf-8") as f:
            return [p for p in json.load(f).get("폴더", []) if os.path.isdir(p)]
    except (OSError, ValueError, AttributeError):
        return []


def _가리킴쓰기(세션: str, 폴더: str) -> None:
    목록 = _가리킴읽기(세션)
    if 폴더 in 목록:
        return
    p = _가리킴곳(세션)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump({"폴더": 목록 + [폴더]}, f, ensure_ascii=False)


# ── 훅 표지 (준비점검 ⑱ 이 훅이 켜졌는지 보는 근거) ─────────────────

설치안내 = ("ADDER 플러그인 훅이 꺼져 있습니다. 클로드코드에서 `/plugin marketplace add youngnamcpa/adder-en` 와 "      # 영문판: 영문판 마켓플레이스 · 영어 준비점검
        "`/plugin install adder@adder-en` 로 플러그인을 설치하고(설치했으면 `/plugin` 에서 adder 를 켜고, 옛 판이면 `/plugin marketplace update adder-en`) 클로드코드를 다시 연 뒤 "
        "`python3 -X utf8 scripts/preflight.py` 부터 다시 돌립니다. 갈래 발동 장부는 이 훅만 적습니다")


def 표지곳() -> str:
    return os.path.join(사본뿌리(), "훅표지")


def 표지이름(세션: str) -> str:
    return re.sub(r"[^\w\-]", "_", 세션 or "세션없음") + ".json"


def 표지쓰기(세션: str, 지금: float) -> None:
    os.makedirs(표지곳(), exist_ok=True)
    p = os.path.join(표지곳(), 표지이름(세션))
    with io.open(p, "w", encoding="utf-8") as f:
        json.dump({"시각": round(지금, 3), "때": _iso(지금), "세션": 세션,
                   "플러그인": os.environ.get("CLAUDE_PLUGIN_ROOT") or ""}, f, ensure_ascii=False)


def 훅켜짐(시작: float, 창_초: float, 세션: str, 곳: str | None = None) -> tuple[bool, str]:
    """(켜짐, 말). 이 세션(`세션` — 훅 입력의 session_id 와 같은 값)의 표지가 `시작`(준비점검 프로세스가 뜬 시각) 전 `창_초` 안에 있으면 켜짐.
    훅은 PreToolUse 에서 명령보다 먼저 돌므로 켜져 있으면 표지가 늘 그 창 안에 있다. 옛 표지와 다른 세션의 표지는 세지 않는다."""
    곳 = 곳 or 표지곳()
    최근 = None
    for p in [os.path.join(곳, 표지이름(세션))]:
        try:
            with io.open(p, encoding="utf-8") as f:
                d = json.load(f)
            t = float(d.get("시각"))
            if str(d.get("세션") or "") != 세션:
                continue
        except (OSError, ValueError, TypeError, AttributeError):
            continue
        if -2 <= 시작 - t <= 창_초 and (최근 is None or t > 최근):
            최근 = t
    if 최근 is not None:
        return True, "켜짐(이 점검 직전에 훅이 표지를 적었다)"
    return False, ("꺼짐(이 세션에서 이 점검을 부를 때 훅이 표지를 적지 않았다. 클로드가 Bash 도구로 부른 실행만 확인된다. "
                   "대화창 `!` 나 다른 셸로 돌렸으면 `/준비점검` 으로 다시 돌린다)")


# ── 장부 쓰기 · 읽기 (사슬 · 사본) ───────────────────────────────

def 장부곳(폴더: str, 설정: dict) -> str:
    return os.path.join(폴더, "_raw", 설정.get("장부이름", "_발동장부.jsonl"))


def 사본뿌리() -> str:
    return os.environ.get("DCF_LEDGER_MIRROR") or os.path.join(os.path.expanduser("~"), ".dcf캐시", "발동장부")


def _색인곳() -> str:
    return os.path.join(사본뿌리(), "폴더색인.json")


def _색인읽기() -> dict:
    try:
        with io.open(_색인곳(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _폴더키(폴더: str) -> str:
    return os.path.normcase(os.path.realpath(폴더))


class _잠금:
    """파일 하나로 잡는 잠금(윈도우 · 맥 같은 꼴). 5초 안에 못 잡으면 잠금 없이 간다."""

    def __init__(self, p):
        self.p, self.fd = p, None

    def __enter__(self):
        끝 = time.time() + 5
        while True:
            try:
                self.fd = os.open(self.p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                try:
                    if time.time() - os.path.getmtime(self.p) > 15:
                        os.remove(self.p)
                        continue
                except OSError:
                    pass
                if time.time() > 끝:
                    return self
                time.sleep(0.02)

    def __exit__(self, *a):
        if self.fd is not None:
            os.close(self.fd)
            try:
                os.remove(self.p)
            except OSError:
                pass


def _사슬(줄: dict) -> str:
    return _해시(json.dumps({k: v for k, v in 줄.items() if k != "사슬"}, ensure_ascii=False, sort_keys=True))


def _마지막줄(p: str) -> dict | None:
    try:
        with io.open(p, "rb") as f:
            f.seek(0, 2)
            n = f.tell()
            f.seek(max(0, n - 65536))
            끝 = f.read().decode("utf-8", "replace").rstrip("\n").split("\n")[-1]
        return json.loads(끝)
    except (OSError, ValueError, IndexError):
        return None


def 덧붙이기(폴더: str, 줄: dict, 설정: dict) -> None:
    p = 장부곳(폴더, 설정)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with _잠금(os.path.join(os.path.dirname(p), "." + 장부낱말 + ".잠금")):
        앞 = _마지막줄(p) if os.path.isfile(p) and os.path.getsize(p) else None
        줄들 = []
        if 앞 is None:
            번호 = uuid.uuid4().hex
            개설 = {"시각": round(_지금(), 3), "때": _iso(_지금()), "사건": "개설", "장부번호": 번호,
                  "폴더": _폴더키(폴더), "키트판": _키트판(폴더), "앞": ""}
            개설["사슬"] = _사슬(개설)
            줄들.append(개설)
            앞 = 개설
            try:
                색 = _색인읽기()
                색.setdefault(_폴더키(폴더), 번호)        # 처음 번호를 지킨다. 장부를 지우고 새로 열면 무결성이 잡는다
                os.makedirs(사본뿌리(), exist_ok=True)
                with io.open(_색인곳(), "w", encoding="utf-8") as f:
                    json.dump(색, f, ensure_ascii=False)
            except OSError:
                pass
        줄 = dict(줄, 앞=앞.get("사슬", ""))
        줄["사슬"] = _사슬(줄)
        줄들.append(줄)
        글 = "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in 줄들)
        with io.open(p, "a", encoding="utf-8") as f:
            f.write(글)
        번호 = (줄들[0] if 줄들[0].get("사건") == "개설" else (장부읽기(os.path.dirname(p), 설정) or [{}])[0]).get("장부번호")
        if 번호:
            try:
                os.makedirs(사본뿌리(), exist_ok=True)
                with io.open(os.path.join(사본뿌리(), 번호 + ".jsonl"), "a", encoding="utf-8") as f:
                    f.write(글)
            except OSError:
                pass


def 장부읽기(조사폴더: str, 설정: dict) -> list[dict] | None:
    p = os.path.join(조사폴더, 설정.get("장부이름", "_발동장부.jsonl"))
    if not os.path.isfile(p):
        return None
    줄들 = []
    with io.open(p, encoding="utf-8", errors="replace") as f:
        for s in f:
            try:
                d = json.loads(s)
            except ValueError:
                d = {"사건": "깨짐", "글": s[:80]}
            if isinstance(d, dict):
                줄들.append(d)
    return 줄들


def 무결성(조사폴더: str, 설정: dict) -> list[str]:
    """사슬 해시와 평가 폴더 밖 사본을 맞댄다. 고침 · 지움 · 끼움을 잡는다."""
    p = os.path.join(조사폴더, 설정.get("장부이름", "_발동장부.jsonl"))
    막힘 = []
    if not os.path.isfile(p):
        번호 = _색인읽기().get(_폴더키(os.path.dirname(os.path.abspath(조사폴더))))
        if 번호 and os.path.isfile(os.path.join(사본뿌리(), 번호 + ".jsonl")):
            막힘.append(f"장부가 지워졌습니다. 이 폴더의 장부 사본({번호[:8]})이 평가 폴더 밖에 남아 있습니다")
        return 막힘
    with io.open(p, encoding="utf-8", errors="replace") as f:
        글줄 = f.read().splitlines()
    앞 = ""
    for i, s in enumerate(글줄, 1):
        try:
            d = json.loads(s)
        except ValueError:
            막힘.append(f"장부 {i}번째 줄을 읽을 수 없습니다(고쳐졌습니다)")
            break
        if d.get("앞", "") != 앞 or d.get("사슬") != _사슬(d):
            막힘.append(f"장부 사슬이 {i}번째 줄에서 끊깁니다(줄을 고치거나 지우거나 끼웠습니다)")
            break
        앞 = d.get("사슬")
    번호 = (json.loads(글줄[0]).get("장부번호") if 글줄 and not 막힘 else None)
    처음 = _색인읽기().get(_폴더키(os.path.dirname(os.path.abspath(조사폴더))))
    if not 막힘 and 번호 and 처음 and 처음 != 번호 and os.path.isfile(os.path.join(사본뿌리(), 처음 + ".jsonl")):
        막힘.append(f"장부가 지워지고 새로 시작됐습니다(처음 장부 {처음[:8]} 의 사본이 평가 폴더 밖에 남아 있습니다). 새 회차는 새 폴더에서 엽니다")
    if not 막힘:
        if not 번호:
            막힘.append("장부 첫 줄(개설)에 장부번호가 없습니다")
        else:
            사 = os.path.join(사본뿌리(), 번호 + ".jsonl")
            if not os.path.isfile(사):
                막힘.append(f"장부 사본이 평가 폴더 밖에 없습니다({번호[:8]}). 다른 기기로 옮긴 회차면 사본(~/.dcf캐시/발동장부/{번호}.jsonl)도 함께 옮깁니다")
            else:
                with io.open(사, encoding="utf-8", errors="replace") as f:
                    사줄 = f.read().splitlines()
                if 사줄 != 글줄:
                    n = next((i for i, (a, b) in enumerate(zip(사줄, 글줄), 1) if a != b), min(len(사줄), len(글줄)) + 1)
                    막힘.append(f"장부와 평가 폴더 밖 사본이 {n}번째 줄부터 다릅니다(장부 {len(글줄)}줄 · 사본 {len(사줄)}줄)")
    return 막힘


# ── 지문 ────────────────────────────────────────────────────────

def 지문(p: str) -> str | None:
    """JSON 이면 키 차례를 고른 내용의 해시(들여쓰기가 달라도 같은 내용이면 같다), 아니면 바이트 해시."""
    try:
        with io.open(p, "rb") as f:
            b = f.read()
    except OSError:
        return None
    try:
        return _해시(json.dumps(json.loads(b.decode("utf-8-sig")), ensure_ascii=False, sort_keys=True))
    except ValueError:
        return hashlib.sha256(b).hexdigest()


def _감시이름(설정: dict) -> list[str]:
    본 = []
    for 목록 in 설정.get("산출", {}).values():
        본 += list(목록)
    본 += list(설정.get("보존본", {}).values())
    return 본


def _덧무늬(설정: dict) -> list[tuple[str, str]]:
    """설정 「덧지문」 의 (갈래, 무늬). 이름이 표본마다 갈리는 갈래 산출(C2 `peers/βU_*.json`)이다."""
    return [(g, 무.replace("\\", "/")) for g, 목록 in (설정.get("덧지문") or {}).items()
            if not g.startswith("_") and isinstance(목록, list) for 무 in 목록]


def _덧주인(설정: dict, 이름: str) -> set:
    """산출 이름(_raw 기준 상대 경로)이 덧지문 무늬에 맞으면 그 소유 갈래들. 무늬의 `*` 는 폴더 경계를 넘지 않는다."""
    n = 이름.replace("\\", "/")
    return {g for g, 무 in _덧무늬(설정)
            if os.path.dirname(n).lower() == os.path.dirname(무).lower()
            and fnmatch.fnmatchcase(os.path.basename(n).lower(), os.path.basename(무).lower())}      # 대소문자를 가리지 않는 파일 시스템


def _주인(설정: dict, 이름: str, 소유: dict | None = None) -> set:
    """산출 이름의 소유 갈래. 이름이 정해진 산출(소유표)이 먼저, 없으면 덧지문 무늬."""
    소유 = 소유표(설정) if 소유 is None else 소유
    return set(소유.get(이름.replace("\\", "/")) or ()) or _덧주인(설정, 이름)


def _명령속덧이름(설정: dict, 명령: str) -> list[str]:
    """셸 명령 글에 보이는 덧지문 산출 이름(무늬 폴더 + 파일 이름)."""
    본 = []
    for _, 무 in _덧무늬(설정):
        for 낱 in re.findall(r"[^\s'\"<>|;&=()]+", 명령):
            b = os.path.basename(낱.replace("\\", "/"))
            if fnmatch.fnmatchcase(b.lower(), os.path.basename(무).lower()):
                n = os.path.dirname(무) + "/" + b if os.path.dirname(무) else b
                if n not in 본:
                    본.append(n)
    return 본


def 소유표(설정: dict) -> dict:
    """산출 파일에서 소유 갈래로. 조사관문 갈래 표(다섯 갈래)가 정본이고, 설정 「산출」 이 나머지 갈래(B2 · C2 · E · F)를 더한다."""
    본 = {}
    for g, 목록 in (설정.get("산출") or {}).items():
        for n in 목록:
            본.setdefault(n.replace("\\", "/"), set()).add(g)
    for g, n in (설정.get("보존본") or {}).items():
        본.setdefault(n.replace("\\", "/"), set()).add(g)
    try:
        import 조사관문                                    # noqa: PLC0415  같은 스크립트 폴더
        for 갈래, 파일 in 조사관문.갈래표:
            본[파일.replace("\\", "/")] = {갈래.split()[0]}
    except Exception:                                       # noqa: BLE001  관문을 못 읽어도 설정 표로 간다
        pass
    return 본


def _에이전트표식(줄들: list[dict], 에이전트) -> set:
    """장부에서 그 에이전트가 맡은 갈래표식. 발동 줄(반환으로 이은 에이전트 번호)과 종료 줄의 표식."""
    a = _아이디(에이전트)
    if not a:
        return set()
    본 = set()
    for q in 발동목록(줄들):
        if q["에이전트"] == a:
            본 |= set(q["표식"])
    for x in 줄들:
        if x.get("사건") == "종료" and _아이디(x.get("에이전트")) == a:
            본 |= set(x.get("표식") or [])
    return 본


_쓰기꼴 = (r"(?<![<>=!0-9&])>{1,2}\s*[\"']?[^\s;&|\"']*{n}", r"\btee\b(?:\s+-a)?[^;&|]*{n}", r"\bsed\b[^;&|]*\s-i\b[^;&|]*{n}",
          r"\b(?:cp|mv|install|rsync|ln)\b[^;&|]*\s[\"']?[^\s;&|\"']*{n}[\"']?\s*(?:$|[;&|])",
          r"open\(\s*[^)]*{n}[^)]*?,\s*[\"'][wax]", r"{n}[\"']?\s*\)?\s*\.write_(?:text|bytes)\(", r"\b(?:rm|truncate)\b[^;&|]*{n}",
          r"(?:--출력|--output|(?<=\s)-o)(?:\s+|=)[\"']?[^\s;&|\"']*{n}")


def _셸쓰기(명령: str, 이름: str) -> bool:
    """셸 명령이 그 산출 파일을 쓰는 꼴인가(돌리기 · tee · sed -i · 복사 · 옮기기 · 지우기 · 파이썬 open 쓰기). 읽기는 막지 않는다."""
    n = re.escape(os.path.basename(이름))
    return any(re.search(p.replace("{n}", n), 명령) for p in _쓰기꼴)


_대입꼴 = re.compile(r"\b([A-Za-z_\w]+)\s*=\s*(?:Path\(\s*)?[\"']([^\"']+)[\"']")
_열기쓰기 = re.compile(r"open\(\s*([^,()]+?)\s*,\s*[\"'][wax]")
_경로쓰기 = re.compile(r"(?:Path\(\s*([^()]+?)\s*\)|\b([A-Za-z_]\w*))\s*\.write_(?:text|bytes)\(")
_돌림대상 = re.compile(r"(?<![<>=!0-9&])>{1,2}\s*[\"']?([^\s;&|\"']+)")


def _쓰기대상들(명령: str) -> list:
    """명령이 쓰는 대상 경로 글들. 인라인 파이썬의 open(…, 'w' · 'a' · 'x') · write_text · write_bytes 와 셸 돌리기 대상.
    대상이 변수면 같은 명령 안의 대입(p = '…')을 따라간다. 못 푼 대상은 None 으로 둔다."""
    대입 = {m.group(1): m.group(2) for m in _대입꼴.finditer(명령)}

    def 풀기(식):
        식 = (식 or "").strip()
        m = re.fullmatch(r"[\"']([^\"']+)[\"']", 식)
        if m:
            return m.group(1)
        m = re.fullmatch(r"(?:Path\(\s*)?([A-Za-z_]\w*)\)?", 식)
        if m:
            return 대입.get(m.group(1))
        return None
    본 = [풀기(m.group(1)) for m in _열기쓰기.finditer(명령)]
    본 += [풀기(m.group(1) or m.group(2)) for m in _경로쓰기.finditer(명령)]
    본 += [m.group(1) for m in _돌림대상.finditer(re.sub(r"\d?>&\d|\d>\s*/dev/null", " ", 명령))]
    return 본


def _확인쓰기(명령: str, 이름: str, 폴더: str) -> bool:
    """확인 기록용 쓰기 판정. 이 호출의 쓰기 대상이 모두 그 산출 자리(평가 폴더 _raw/<산출>)와 정확히 같아야 한다.
    쓰기 대상이 없거나, 못 푼 대상 · 다른 경로(이름만 비슷한 백업 따위)가 하나라도 섞이면 확인으로 보지 않는다. PreToolUse 거부에는 쓰지 않는다."""
    대상 = _쓰기대상들(명령)
    if not 대상:
        return False
    자리 = os.path.normcase(os.path.normpath(os.path.join(폴더, "_raw", 이름)))
    return all(t and os.path.normcase(os.path.normpath(t if os.path.isabs(t) else os.path.join(폴더, t))) == 자리 for t in 대상)


# 산출 이름을 명령 글에 적지 않고 파일을 쓸 수 있는 셸 호출(스크립트 실행). 갈래가 보조 스크립트로 제 산출을 쓰면 명령 글로는 겨눔이 안 보인다
스크립트실행 = re.compile(r"(?:^|[\s;&|(])(?:\S*[/\\])?(?:python3?(?:\.\d+)?|py|node|perl|ruby|bash|sh|zsh)(?:\.exe)?(?=\s|$)")


def _쓰기겨눔(설정: dict, 이름: str, inp: dict, 폴더: str, 줄들: list | None = None, 에이전트=None) -> set:
    """이 호출이 쓰는 갈래 산출(확인 기록 · 쓰기전 기록용). Write · Edit 의 대상, 셸 쓰기 대상이 모두 산출 자리인 것, 쓰는 단계의 산출 도구.
    갈래 서브에이전트(줄들 · 에이전트를 준 때)의 스크립트 실행 셸 호출은 제 갈래가 소유한 산출도 겨눈 것으로 본다(보조 스크립트 쓰기).
    이 기록은 확인(남의 훅이 먼저 「동시」 로 적은 변경을 제 쓰기로 잇기)의 시각 근거일 뿐이다. 거부 판정(`_미리판정`)에는 쓰지 않는다."""
    if 이름 in 쓰기도구:
        return set(_겨눈산출(설정, _대상경로(inp, 폴더), 폴더))
    명령 = str(inp.get("command") or "")
    본 = {n for n in _감시이름(설정) if os.path.basename(n) in 명령 and _확인쓰기(명령, n, 폴더)} | set(_도구쓴산출(설정, 명령))
    if 에이전트 and 줄들 and 스크립트실행.search(명령):
        내 = _에이전트표식(줄들, 에이전트)
        소유 = 소유표(설정)
        본 |= {n for n in _감시이름(설정) if _주인(설정, n, 소유) & 내}
    return 본


def _도구쓴산출(설정: dict, 명령: str) -> list[str]:
    """명령이 부른 키트 도구가 실제로 갈래 산출을 쓰는 단계 · 인자인가(설정 「산출쓰기도구」). 쓰는 산출 이름들.
    조건 글(정규식)이 비면 늘 쓴다. --출력 · -o 가 다른 자리를 가리키면 기본 자리에 쓰지 않는다. --help 는 쓰지 않는다."""
    if re.search(r"\s(?:--help|-h)\b", 명령):
        return []
    도구들 = set(도구이름꼴.findall(명령))
    출력 = re.search(r"(?:--출력|--output|(?<=\s)-o)(?:\s+|=)[\"']?([^\s;&|\"']+)", 명령)
    본 = []
    for g, 표 in (설정.get("산출쓰기도구") or {}).items():
        if g.startswith("_") or not isinstance(표, dict):
            continue
        for 도구, 조건 in 표.items():
            if 도구 not in 도구들 or (조건 and not re.search(조건, 명령)):
                continue
            for n in 설정.get("산출", {}).get(g, []):
                if 출력 and os.path.basename(n) not in 출력.group(1):
                    continue
                if n not in 본:
                    본.append(n)
    return 본


def _남의산출(설정: dict, 줄들: list[dict], 에이전트, 이름들: list[str]) -> tuple[set, list[str]]:
    """(내 표식, 이름들 가운데 내 갈래가 소유하지 않은 갈래 산출). 표식을 모르는 에이전트(갈래가 아닌 일꾼)는 어느 갈래 산출도 쓰지 않는다."""
    내 = _에이전트표식(줄들, 에이전트)
    소유 = 소유표(설정)
    return 내, [n for n in 이름들 if _주인(설정, n, 소유) and not (_주인(설정, n, 소유) & 내)]


def _갈래의(설정: dict, 이름: str) -> list[str]:
    return [g for g, 목록 in 설정.get("산출", {}).items() if 이름 in 목록] + \
           [g for g, 보 in 설정.get("보존본", {}).items() if 보 == 이름]


def _산출지문(폴더: str, 갈래들: list[str], 설정: dict) -> dict:
    본 = {}
    raw = os.path.join(폴더, "_raw")
    for g in 갈래들:
        for 이름 in list(설정.get("산출", {}).get(g, [])) + ([설정["보존본"][g]] if g in 설정.get("보존본", {}) else []):
            p = os.path.join(raw, 이름)
            if os.path.isfile(p):
                본[이름] = {"고친시각": os.path.getmtime(p), "크기": os.path.getsize(p), "지문": 지문(p)}
        # 덧지문: 이름이 표본마다 갈리는 갈래 산출(C2 `peers/βU_*.json`). 종료 지문을 남긴다. 소유 · 쓰기 막음은 `_주인` · `_겨눈산출` 이 무늬로 본다(변경 감시에는 넣지 않는다)
        for 무늬 in 설정.get("덧지문", {}).get(g, []):
            for p in sorted(glob.glob(os.path.join(raw, 무늬))):
                if os.path.isfile(p):
                    본[os.path.relpath(p, raw).replace(os.sep, "/")] = {"고친시각": os.path.getmtime(p), "크기": os.path.getsize(p), "지문": 지문(p)}
    return 본


def _키트판(폴더: str):
    try:
        with io.open(os.path.join(폴더, "버전.json"), encoding="utf-8") as f:
            return json.load(f).get("ADDER")
    except (OSError, ValueError):
        return None


# ── 지시서 일치율 ───────────────────────────────────────────────

def _지시서(폴더: str) -> dict:
    """갈래표식에서 지시서 경로로."""
    본 = {}
    for p in sorted(glob.glob(os.path.join(폴더, ".claude", "갈래", "*.md"))):
        try:
            with io.open(p, encoding="utf-8") as f:
                머리 = f.read(400)
        except OSError:
            continue
        for g in 표식들(머리.split("\n", 2)[0] if 머리 else ""):
            본.setdefault(g, p)
    return 본


def 일치율(지시서경로: str, 프롬프트: str) -> float:
    """지시서의 줄(자리표시 `{…}` 가 든 줄과 짧은 줄은 뺀다) 가운데 프롬프트에 그대로 든 줄의 몫."""
    try:
        with io.open(지시서경로, encoding="utf-8") as f:
            줄 = [x.strip() for x in f.read().splitlines()]
    except OSError:
        return 0.0
    줄 = [x for x in 줄 if len(x) >= 12 and "{" not in x and not x.startswith("<!--")]
    if not 줄:
        return 0.0
    p = re.sub(r"[ \t]+", " ", 프롬프트 or "")
    return round(sum(1 for x in 줄 if re.sub(r"[ \t]+", " ", x) in p) / len(줄), 3)


# ── 서브에이전트 대화 셈 ─────────────────────────────────────────

def _글(c) -> str:
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(str(b.get("text") or "") for b in c if isinstance(b, dict) and b.get("type") == "text")
    return ""


def 대화셈(경로: str, 설정: dict, 폴더: str | None = None, 시작줄: int = 0) -> dict:
    """서브에이전트 대화 기록을 센다. 시작줄을 주면 그 줄 앞의 도구 호출은 세지 않는다(재개 구간만 셀 때. 첫 프롬프트는 늘 읽는다)."""
    본 = {"도구호출": 0, "웹열람": 0, "원문읽기": 0, "쓴파일": [], "산출손댐": [], "첫프롬프트해시": None, "표식": [], "도구별": {}, "대화줄수": 0}
    try:
        f = io.open(os.path.expanduser(경로), encoding="utf-8", errors="replace")
    except (OSError, TypeError):
        본["읽기실패"] = True
        return 본
    원문 = re.compile(설정.get("원문꼴", r"$^"))
    자리 = 설정.get("원문자리", "_raw")
    웹 = set(설정.get("웹도구", ["WebFetch", "WebSearch"]))
    감시 = _감시이름(설정)
    산출도구 = 설정.get("산출도구") or {}
    쓴, 손댐 = [], set()
    with f:
        for 줄번호, s in enumerate(f):
            본["대화줄수"] = 줄번호 + 1
            try:
                d = json.loads(s)
            except ValueError:
                continue
            m = d.get("message") or {}
            c = m.get("content")
            if 본["첫프롬프트해시"] is None and d.get("type") == "user":
                t = _글(c)
                if t:
                    본["첫프롬프트해시"] = _해시(t)
                    본["표식"] = 표식들(t)
            if not isinstance(c, list) or 줄번호 < 시작줄:
                continue
            for b in c:
                if not (isinstance(b, dict) and b.get("type") == "tool_use"):
                    continue
                이름 = str(b.get("name") or "")
                if 이름 == "SubagentHandback":
                    continue
                본["도구호출"] += 1
                본["도구별"][이름] = 본["도구별"].get(이름, 0) + 1
                inp = b.get("input") or {}
                if 이름 in 웹:
                    본["웹열람"] += 1
                대상 = " ".join(str(inp.get(k) or "") for k in ("file_path", "path", "command", "pattern", "glob"))
                if 이름 in ("Read", "Grep", "Glob", "Bash") and 자리 in 대상 and 원문.search(대상):
                    본["원문읽기"] += 1
                if 이름 in 쓰기도구 and inp.get("file_path"):
                    fp = str(inp["file_path"])
                    if 폴더 and os.path.isabs(fp):
                        try:
                            fp = os.path.relpath(fp, 폴더)
                        except ValueError:
                            pass
                    if fp not in 쓴:
                        쓴.append(fp)
                    손댐.update(n for n in 감시 if fp.replace("\\", "/").endswith(n))
                if 이름 == "Bash":
                    명령 = str(inp.get("command") or "")
                    손댐.update(n for n in 감시 if os.path.basename(n) in 명령)
                    도구들 = set(도구이름꼴.findall(명령))
                    for g, 목록 in 산출도구.items():
                        if 도구들 & set(목록):
                            손댐.update(설정.get("산출", {}).get(g, []))
    본["쓴파일"] = 쓴[:60]
    본["산출손댐"] = sorted(손댐)
    return 본


# ── 훅 ──────────────────────────────────────────────────────────

def _대상경로(inp: dict, 폴더: str) -> str:
    fp = str(inp.get("file_path") or inp.get("notebook_path") or "")
    if not fp:
        return ""
    return os.path.normpath(fp if os.path.isabs(fp) else os.path.join(폴더, fp))


def _겨눈산출(설정: dict, 경로: str, 폴더: str) -> list[str]:
    raw = os.path.join(폴더, "_raw")
    본 = [n for n in _감시이름(설정) if os.path.normcase(os.path.normpath(os.path.join(raw, n))).lower() == os.path.normcase(경로).lower()]
    if 경로:
        상대 = os.path.relpath(os.path.normpath(경로), os.path.normpath(raw)).replace(os.sep, "/")
        if not 상대.startswith("..") and _덧주인(설정, 상대) and 상대 not in 본:
            본.append(상대)                                  # 덧지문 무늬(C2 βU 표)도 그 갈래 산출로 막는다
    return 본


def _장부겨눔(경로: str) -> bool:
    return 장부낱말 in os.path.basename(경로) or os.path.normcase(os.path.realpath(사본뿌리())) in os.path.normcase(os.path.realpath(경로 or "."))


앞cd꼴 = re.compile(r"^\s*cd\s+(?:\"([^\"$`\\]+)\"|'([^'$`\\]+)'|([^\s\"'$`\\;&|<>()]+))\s*&&(?!&)(.*)$", re.S)


def _앞cd떼기(명령: str, 폴더: str):
    """`cd <평가 폴더> && <뒤>` 꼴이면 뒤 명령을, 아니면 None. 앞머리 cd 하나만 본다. 경로는 따옴표 · 맨 글자 한 낱말이고
    (변수 · 명령 치환 · 역슬래시 없음) 실제 경로가 훅의 평가 폴더와 같아야 한다(`_raw` · 상위 폴더 · 다른 폴더는 아니다). 잇기는 `&&` 만."""
    if not 폴더:
        return None
    m = 앞cd꼴.match(명령)
    if not m:
        return None
    경로 = m.group(1) or m.group(2) or m.group(3) or ""
    if not 경로 or 경로.startswith("~") or "\n" in 경로:
        return None
    try:
        p = 경로 if os.path.isabs(경로) else os.path.join(폴더, 경로)
        if os.path.normcase(os.path.realpath(p)) != os.path.normcase(os.path.realpath(폴더)):
            return None
    except (OSError, ValueError):
        return None
    return m.group(4)


def _키트도구만(명령: str, 이름들: list[str], 폴더: str = "") -> bool:
    """산출 이름이 보이는 명령이 키트 도구(python3 스크립트/*.py)만 부르는가. 출력 돌리기(>)는 안 된다.
    앞머리 `cd <평가 폴더> &&` 하나는 받는다(뒤 첫 마디가 키트 도구여야 한다 · 나머지 규칙은 같다)."""
    뒤 = _앞cd떼기(명령, 폴더)
    if 뒤 is not None:
        첫 = re.split(r"&&|\|\||;|\||\n", 뒤, maxsplit=1)[0]
        if not 키트도구명령.match(첫) or re.match(r"^\s*cd\b", 첫):
            return False
        명령 = 뒤
    정리 = re.sub(r"\d?>&\d|\d>\s*/dev/null|\d>\s*nul\b", " ", 명령)
    if re.search(r"(?<![<>=!])>", 정리) or "<<" in 정리 or any(c in 정리 for c in ("$(", "`", "#", "<(")):
        return False                                         # 명령 치환 · 주석 꼬리(「#/스크립트/a.py」 로 키트 도구처럼 보이기)는 키트 도구 명령이 아니다
    if "&" in 정리.replace("&&", " "):
        return False                                         # 단일 「&」(뒤로 돌리고 다음 명령 잇기 · 「&&&」)는 마디 나누기를 비껴가므로 키트 도구 명령이 아니다
    for 마디 in re.split(r"&&|\|\||;|\||\n", 정리):
        if not 마디.strip():
            continue
        if 키트도구명령.match(마디):
            continue
        if 거르기명령.match(마디) and not any(os.path.basename(n) in 마디 for n in 이름들):
            continue
        return False
    return True


def _셸읽기만(설정: dict, 명령: str, 폴더: str = "") -> bool:
    """본선 셸 명령이 갈래 산출을 읽기만 하는가(흰목록). 갈래 산출 이름이 보이는 본선 셸 명령은 기본이 막음이고, 아래를 다 채울 때만 통과한다.
    · 셸 메타문자(설정 「셸읽기.메타문자」: 돌리기 · 명령 치환 · 이어 쓰기 · heredoc · 줄바꿈 따위)가 글자로 하나도 없다
    · 파이프(|)로 이은 마디마다 머리가 설정 「셸읽기.읽기명령」 의 순수 읽기 도구다(경로가 붙은 머리 · 변수 대입 머리는 안 된다)
    · 그 도구의 막는 옵션(설정 「셸읽기.막는옵션」)이 없다
    파이썬 · sed · cp 처럼 쓰기도 하는 도구는 흰목록에 없다. 읽기는 Read 도구나 키트 도구로 한다. 판정 중 예외는 거짓(막음)이다."""
    import shlex                                             # noqa: PLC0415
    try:
        판 = 설정.get("셸읽기") or {}
        읽기 = set(판.get("읽기명령") or [])
        if not 읽기 or not 명령.strip():
            return False
        if any(c in 명령 for c in 판.get("메타문자") or []) or "||" in 명령:
            return False
        막는 = 판.get("막는옵션") or {}
        lx = shlex.shlex(명령, posix=True, punctuation_chars="|")
        lx.whitespace_split = True
        lx.commenters = ""
        마디들, 낱 = [], []
        for t in list(lx) + ["|"]:                           # 따옴표 안의 | 는 낱말(jq 필터)로 남는다
            if t == "|":
                마디들.append(낱)
                낱 = []
            elif re.fullmatch(r"\|+", t):
                return False
            else:
                낱.append(t)
        for 낱 in 마디들:
            if not 낱 or 낱[0] not in 읽기:
                return False
            for t in 낱[1:]:
                if any(t == o or t.startswith(o) for o in 막는.get(낱[0]) or []):
                    return False
        return True
    except Exception:                                        # noqa: BLE001  확신할 수 없으면 막는다
        return False


def _갈래간거부(설정: dict, 내: set, 남: list[str]) -> str:
    소유 = 소유표(설정)
    주인 = sorted({g for n in 남 for g in _주인(설정, n, 소유)})
    return ("다른 갈래 산출(" + ", ".join(남) + " · 소유 " + ", ".join(주인) + ")은 그 갈래만 씁니다. 이 에이전트(" + (", ".join(sorted(내)) or "갈래 아님")
            + ")는 읽기만 합니다. 고칠 것이 있으면 내 산출의 본선넘김[] 이나 _raw/_오류수확.jsonl 에 적습니다")


def _거부(이유: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": 이유}}


def _미리판정(설정: dict, 이름: str, inp: dict, 폴더: str, 에이전트) -> tuple[str, list[str]] | None:
    """PreToolUse 의 Write · Edit · Bash. 막을 까닭과 겨눈 산출을 돌려준다(막지 않으면 None)."""
    if 이름 in 쓰기도구:
        경로 = _대상경로(inp, 폴더)
        if not 경로:
            return None
        if _장부겨눔(경로):
            return "발동 장부와 그 사본은 하네스 훅만 씁니다. 손으로 쓰거나 고치지 않습니다", [os.path.basename(경로)]
        겨눔 = _겨눈산출(설정, 경로, 폴더)
        if 겨눔 and not 에이전트:
            return ("갈래 산출(" + ", ".join(겨눔) + ")은 그 갈래 서브에이전트가 씁니다. 본선이 대신 쓰지 않습니다. "
                    "갈래 지시서(.claude/갈래/)를 프롬프트로 Agent 를 발동합니다", 겨눔)
        if 겨눔:
            내, 남 = _남의산출(설정, 장부읽기(os.path.join(폴더, "_raw"), 설정) or [], 에이전트, 겨눔)
            if 남:
                return _갈래간거부(설정, 내, 남), 남
        return None
    if 이름 == "Bash":
        명령 = str(inp.get("command") or "")
        if 장부낱말 in 명령 or "발동장부/" in 명령.replace("\\", "/") and ".dcf캐시" in 명령:
            return "발동 장부와 그 사본은 셸로 건드리지 않습니다. 보려면 python 스크립트/발동장부.py 보기 를 씁니다", []
        if 에이전트:
            쓴 = [n for n in _감시이름(설정) if os.path.basename(n) in 명령 and _셸쓰기(명령, n)]
            쓴 += [n for n in _명령속덧이름(설정, 명령) if _셸쓰기(명령, n) and n not in 쓴]
            쓴 += [n for n in _도구쓴산출(설정, 명령) if n not in 쓴]
            if 쓴:
                내, 남 = _남의산출(설정, 장부읽기(os.path.join(폴더, "_raw"), 설정) or [], 에이전트, 쓴)
                if 남:
                    return _갈래간거부(설정, 내, 남), 남
            return None
        낮 = 명령.lower()                                     # 파일 시스템이 대소문자를 가리지 않는다(원천_조립.JSON 도 같은 파일)
        이름들 = [n for n in _감시이름(설정) if os.path.basename(n).lower() in 낮] + _명령속덧이름(설정, 명령)
        if 이름들 and not _키트도구만(명령, 이름들, 폴더) and not _셸읽기만(설정, 명령, 폴더):
            return ("본선 셸 명령에 갈래 산출(" + ", ".join(이름들) + ") 이름이 보입니다. 본선은 갈래 산출을 셸로 쓰지 않습니다. "
                    "읽기는 Read 도구로, 다루기는 키트 도구(python 스크립트/…py)로 합니다", 이름들)
    return None


def _마지막지문(줄들: list[dict]) -> dict:
    """장부가 마지막으로 본 산출 상태 {이름: {고친시각, 크기, 지문}}."""
    본 = {}
    for x in 줄들:
        for k in ("산출지문", "바뀜"):
            for n, v in (x.get(k) or {}).items():
                if isinstance(v, dict):
                    본[n] = v
    return 본


def _도는갈래(줄들: list[dict]) -> set:
    """첫 판이 도는 갈래. 재개 구간은 넣지 않는다(재개 중 본선 변경을 「동시」 로 면제하지 않는다)."""
    판들 = 발동목록(줄들)
    return {g for q in 판들 if q["끝"] is None and not q.get("재개중") for g in q["표식"]}


def _변경보기(폴더: str, 설정: dict, 줄들: list[dict]) -> dict:
    raw = os.path.join(폴더, "_raw")
    전 = _마지막지문(줄들)
    바뀜 = {}
    for n in _감시이름(설정):
        p = os.path.join(raw, n)
        if not os.path.isfile(p):
            continue
        st = os.stat(p)
        옛 = 전.get(n) or {}
        if 옛 and 옛.get("고친시각") == st.st_mtime and 옛.get("크기") == st.st_size:
            continue
        지 = 지문(p)
        if 옛.get("지문") != 지:
            바뀜[n] = {"고친시각": st.st_mtime, "크기": st.st_size, "지문": 지}
    return 바뀜


def 훅(입력: dict, 설정: dict) -> dict | None:
    """훅 입력 하나를 장부에 적는다. 거부할 때는 훅 출력(JSON)을 돌려준다."""
    사건 = 입력.get("hook_event_name")
    세션 = str(입력.get("session_id") or "")
    이름 = str(입력.get("tool_name") or "")
    inp = 입력.get("tool_input") or {}
    if not isinstance(inp, dict):
        inp = {}
    폴더 = 평가폴더(입력.get("cwd")) or 평가폴더(os.environ.get("CLAUDE_PROJECT_DIR"))
    지금 = _지금()
    공통 = {"시각": round(지금, 3), "때": _iso(지금), "세션": 세션}
    에이전트 = 입력.get("agent_id")
    후보 = [폴더] if 폴더 else _가리킴읽기(세션)

    if 사건 == "PreToolUse" and 이름 == "Bash":
        명령 = str(inp.get("command") or "")
        if any(x in 명령 for x in 설정.get("훅표지도구") or ["준비점검.py"]):
            try:
                표지쓰기(세션, 지금)
            except OSError:
                pass

    if 사건 == "PreToolUse" and 이름 in 에이전트도구:
        프롬프트 = str(inp.get("prompt") or "")
        if not 폴더:
            폴더 = _글속폴더(프롬프트)
            if not 폴더:
                return None
            _가리킴쓰기(세션, 폴더)
        표 = 표식들(프롬프트)
        지시 = _지시서(폴더)
        덧붙이기(폴더, dict(공통, 사건="발동", 도구호출번호=입력.get("tool_use_id"), 종류=inp.get("subagent_type") or "general-purpose",
                          설명=str(inp.get("description") or "")[:200], 프롬프트해시=_해시(프롬프트), 프롬프트길이=len(프롬프트),
                          표식=표, 지시서일치={g: 일치율(지시[g], 프롬프트) for g in 표 if g in 지시},
                          배경=bool(inp.get("run_in_background")), 부른쪽=에이전트, 산출지문=_산출지문(폴더, 표, 설정)), 설정)
        return None

    if 사건 == "PreToolUse" and (이름 in 쓰기도구 or 이름 == "Bash"):
        for f in 후보:
            try:
                판 = _미리판정(설정, 이름, inp, f, 에이전트)
            except Exception as e:                          # noqa: BLE001  판정이 죽으면 막는다(fail-closed). 장부 쓰기 실패와 다르다
                판 = ("훅이 이 호출을 판정하지 못해 막습니다(%s). 갈래 산출은 Read 도구나 키트 도구로 다룹니다" % type(e).__name__, [])
            if 판:
                덧붙이기(f, dict(공통, 사건="거부", 에이전트=에이전트, 도구=이름, 파일=판[1], 까닭=판[0][:120],
                              명령해시=_해시(str(inp.get("command") or "")) if 이름 == "Bash" else None), 설정)
                return _거부(판[0])
            if 에이전트 and os.path.isfile(장부곳(f, 설정)):
                겨눔 = _쓰기겨눔(설정, 이름, inp, f, 장부읽기(os.path.join(f, "_raw"), 설정) if 이름 == "Bash" else None, 에이전트)
                if 겨눔:                                    # 갈래 쓰기 호출이 시작된 시각. 확인은 이 시각이 동시 변경보다 앞설 때만 선다
                    덧붙이기(f, dict(공통, 사건="쓰기전", 에이전트=에이전트, 도구=이름, 도구호출번호=입력.get("tool_use_id"),
                                  파일=sorted(겨눔)), 설정)
        return None

    if 사건 == "PostToolUse" and 이름 in 에이전트도구:
        r = 입력.get("tool_response")
        r = r if isinstance(r, dict) else {}
        번호 = 입력.get("tool_use_id")
        for f in 후보:
            줄들 = 장부읽기(os.path.join(f, "_raw"), 설정) or []
            if 폴더 or any(x.get("사건") == "발동" and x.get("도구호출번호") == 번호 for x in 줄들):
                덧붙이기(f, dict(공통, 사건="반환", 도구호출번호=번호, 에이전트=r.get("agentId"), 상태=r.get("status"),
                              도구호출=r.get("totalToolUseCount"), 걸린ms=r.get("totalDurationMs")), 설정)
                return None
        return None

    if 사건 == "SubagentStart":
        if 폴더:
            덧붙이기(폴더, dict(공통, 사건="시작", 에이전트=에이전트, 종류=입력.get("agent_type")), 설정)
        return None

    if 사건 == "SubagentStop":
        for f in 후보:
            셈 = 대화셈(입력.get("agent_transcript_path"), 설정, f)
            줄들 = 장부읽기(os.path.join(f, "_raw"), 설정) or []
            if 폴더 or any(x.get("사건") == "발동" and x.get("프롬프트해시") == 셈.get("첫프롬프트해시") for x in 줄들):
                바뀜 = _변경보기(f, 설정, 줄들)
                if 바뀜:
                    덧붙이기(f, dict(공통, 사건="변경", 에이전트=에이전트, 도구="종료", 키트도구=[], 바뀜=바뀜, 동시=[]), 설정)
                # 재개(SendMessage 로 같은 에이전트를 이어 쓴 판)의 종료도 같은 꼴로 적는다. 관문은 마지막 종료 지문과 맞댄다
                앞종료 = [x for x in 줄들 if x.get("사건") == "종료" and _아이디(x.get("에이전트")) == _아이디(에이전트)] if 에이전트 else []
                재개 = bool(앞종료)
                표 = 셈.get("표식") or sorted(_에이전트표식(줄들, 에이전트))
                덧 = {}
                if 재개:                                   # 산출손댐은 직전 종료 뒤 구간(이번 재개)만 센다. 깊이는 누적이다
                    구간 = 대화셈(입력.get("agent_transcript_path"), 설정, f, 시작줄=int(앞종료[-1].get("대화줄수") or 0))
                    덧 = {"산출손댐": 구간["산출손댐"], "산출손댐_누적": 셈["산출손댐"], "구간도구호출": 구간["도구호출"]}
                덧붙이기(f, dict(공통, 사건="종료", 에이전트=에이전트, 종류=입력.get("agent_type"), **dict(셈, 표식=표, **덧),
                              재개=재개, 산출지문=_산출지문(f, 표, 설정)), 설정)
                return None
        return None

    if 사건 == "PostToolUse" and (이름 in 쓰기도구 or 이름 == "Bash"):
        for f in 후보:
            if (이름 in 쓰기도구 and _장부겨눔(_대상경로(inp, f))) or (이름 == "Bash" and 장부낱말 in str(inp.get("command") or "")):
                덧붙이기(f, dict(공통, 사건="거부", 에이전트=에이전트, 도구=이름, 파일=[장부낱말], 까닭="장부를 겨눈 호출이 돌았습니다(훅이 막지 못함)",
                              명령해시=_해시(str(inp.get("command") or "")) if 이름 == "Bash" else None), 설정)
            줄들 = 장부읽기(os.path.join(f, "_raw"), 설정)
            if 줄들 is None and not any(os.path.isfile(os.path.join(f, "_raw", n)) for n in _감시이름(설정)):
                continue
            바뀜 = _변경보기(f, 설정, 줄들 or [])
            명령 = str(inp.get("command") or "")
            if 에이전트 and 줄들:
                # 병렬 갈래: 이 호출이 쓴 산출의 변경을 다른 에이전트의 훅이 먼저 「동시」 로 적었으면, 쓴 쪽이 같은 지문을 확인으로 남긴다
                # 확인은 이 호출이 그 산출을 쓰는 꼴일 때만 남긴다(Write · Edit, 셸 쓰기, 쓰는 단계의 산출 도구). 읽기로는 서지 않는다
                # 확인은 같은 호출(도구호출번호)의 쓰기전 시각이 동시 변경 시각보다 앞설 때만(남이 쓴 내용을 뒤에 같은 지문으로 다시 쓴 것은 확인이 아니다)
                내겨눔 = _쓰기겨눔(설정, 이름, inp, f, 줄들, 에이전트)
                앞 = next((x for x in reversed(줄들) if x.get("사건") == "쓰기전" and x.get("도구호출번호")
                          and x.get("도구호출번호") == 입력.get("tool_use_id") and _아이디(x.get("에이전트")) == _아이디(에이전트)), None)
                확인 = {}
                for n in (내겨눔 - set(바뀜)) if 앞 else ():
                    끝변 = next((x for x in reversed(줄들) if x.get("사건") == "변경" and n in (x.get("바뀜") or {})), None)
                    현 = 지문(os.path.join(f, "_raw", n)) if 끝변 else None
                    if 끝변 and n in (끝변.get("동시") or []) and _아이디(끝변.get("에이전트")) != _아이디(에이전트) \
                            and 끝변["바뀜"][n].get("지문") == 현 and 앞.get("시각", 0) <= 끝변.get("시각", 0):
                        확인[n] = 끝변["바뀜"][n]
                if 확인:
                    덧붙이기(f, dict(공통, 사건="변경", 에이전트=에이전트, 도구=이름, 바뀜=확인, 확인=True, 키트도구=[], 쓰기전시각=앞.get("시각"),
                                  도구호출번호=입력.get("tool_use_id"), 명령해시=_해시(명령) if 이름 == "Bash" else None, 동시=[]), 설정)
            if not 바뀜:
                continue
            도는 = _도는갈래(줄들 or [])
            겨눈 = set(_겨눈산출(설정, _대상경로(inp, f), f)) if 이름 in 쓰기도구 else {n for n in 바뀜 if os.path.basename(n) in 명령}
            if 이름 == "Bash":                             # 산출 이름을 적지 않고 기본 자리에 쓰는 산출 도구를 부른 호출도 겨눈 것이다
                겨눈 |= {n for n in _도구쓴산출(설정, 명령) if n in 바뀜}
            덧붙이기(f, dict(공통, 사건="변경", 에이전트=에이전트, 도구=이름, 바뀜=바뀜,
                          키트도구=sorted(set(도구이름꼴.findall(명령))) if 이름 == "Bash" else [],
                          명령해시=_해시(명령) if 이름 == "Bash" else None,
                          동시=sorted({n for n in 바뀜 if set(_갈래의(설정, n)) & 도는 and n not in 겨눈})), 설정)
            return None
        return None
    return None


def 훅실행() -> int:
    try:
        b = sys.stdin.buffer.read()
        입력 = json.loads(b.decode("utf-8", "replace") or "{}")
        if isinstance(입력, dict):
            나 = 훅(입력, 설정읽기())
            if 나:
                sys.stdout.write(json.dumps(나, ensure_ascii=False))
                sys.stdout.flush()
    except Exception as e:                                  # noqa: BLE001  훅이 죽어도 작업을 막지 않는다. 막는 것은 관문이다
        try:
            폴더 = 평가폴더(os.getcwd())
            if 폴더:
                with io.open(os.path.join(폴더, "_raw", "_발동장부_훅오류.txt"), "a", encoding="utf-8") as f:
                    f.write("%s %s: %s\n" % (_iso(_지금()), type(e).__name__, str(e)[:300]))
        except Exception:                                   # noqa: BLE001
            pass
    return 0


# ── 점검 ────────────────────────────────────────────────────────

def _아이디(x) -> str:
    return re.sub(r"^agent-", "", str(x or ""))


def 발동목록(줄들: list[dict]) -> list[dict]:
    """발동 줄마다 반환 · 종료를 붙인다.

    재개(같은 에이전트를 SendMessage 로 이어 쓰기)도 서브에이전트 구간이다. 첫 종료 뒤 같은 에이전트의 종료는 재개 종료로 묶는다.
    판의 「종료」 는 마지막 종료, 「종료들」 은 첫 종료부터 차례대로다. 재개 시작 뒤 아직 종료가 없으면 도는 중(끝 없음 · 재개중)이다.
    반환에 에이전트 번호가 없으면(앞에서 도는 발동) 발동 뒤 처음 시작한, 아직 짝 없는 에이전트를 그 발동의 에이전트로 본다.
    """
    반환 = {x.get("도구호출번호"): x for x in 줄들 if x.get("사건") == "반환" and x.get("도구호출번호")}
    종료들 = [x for x in 줄들 if x.get("사건") == "종료"]
    시작들 = [x for x in 줄들 if x.get("사건") == "시작"]
    짝 = {_아이디(r.get("에이전트")) for r in 반환.values() if r.get("에이전트")}
    본 = []
    쓴종료 = set()
    for x in 줄들:
        if x.get("사건") != "발동":
            continue
        r = 반환.get(x.get("도구호출번호")) or {}
        a = _아이디(r.get("에이전트"))
        if not a:
            for s in 시작들:
                b = _아이디(s.get("에이전트"))
                if b and b not in 짝 and s.get("시각", 0) >= x.get("시각", 0) - 1:
                    a = b
                    짝.add(b)
                    break
        끝 = None
        for i, s in enumerate(종료들):
            if i in 쓴종료:
                continue
            if (a and _아이디(s.get("에이전트")) == a) or (not a and s.get("첫프롬프트해시") and s.get("첫프롬프트해시") == x.get("프롬프트해시")
                                                         and s.get("시각", 0) >= x.get("시각", 0)):
                끝 = s
                쓴종료.add(i)
                break
        누구 = a or _아이디((끝 or {}).get("에이전트"))
        재개 = []
        if 끝 is not None and 누구:
            for i, s in enumerate(종료들):
                if i not in 쓴종료 and _아이디(s.get("에이전트")) == 누구 and s.get("시각", 0) >= 끝.get("시각", 0):
                    재개.append(s)
                    쓴종료.add(i)
        마지막 = 재개[-1] if 재개 else 끝
        끝시각 = (마지막 or {}).get("시각")
        if 끝시각 is None and r.get("상태") == "completed":
            끝시각 = r.get("시각")
        재개중 = False
        if 끝시각 is not None and 누구 and any(_아이디(s.get("에이전트")) == 누구 and s.get("시각", 0) > 끝시각 for s in 시작들):
            끝시각, 재개중 = None, True                      # 재개가 시작됐고 아직 끝나지 않았다
        본.append({"발동": x, "반환": r, "종료": 마지막, "첫종료": 끝, "종료들": ([끝] if 끝 else []) + 재개, "재개": len(재개),
                  "재개중": 재개중, "시작": x.get("시각"), "끝": 끝시각, "표식": list(x.get("표식") or []), "에이전트": 누구})
    return 본


def _재개구간(판: dict) -> list[tuple]:
    """첫 종료 뒤의 재개 구간들 [(앞 종료 시각, 그 재개의 종료 시각 또는 None)]."""
    종 = 판.get("종료들") or []
    본 = [(종[i - 1].get("시각", 0), 종[i].get("시각")) for i in range(1, len(종))]
    if 판.get("재개중") and 종:
        본.append((종[-1].get("시각", 0), None))
    return 본


def _깊이셈(판: dict) -> dict:
    끝 = 판.get("종료") or {}
    도구 = 끝.get("도구호출")
    if not 도구 and (판.get("반환") or {}).get("도구호출") is not None:
        도구 = 판["반환"]["도구호출"]
    return {"도구호출": 도구, "웹열람": 끝.get("웹열람"), "원문읽기": 끝.get("원문읽기"), "셈있음": bool(끝) and not 끝.get("읽기실패")}


def _url수(j) -> int:
    return len(set(re.findall(r"https?://[^\s\"'<>)\]]+", json.dumps(j, ensure_ascii=False))))


def 산출깊이(조사폴더: str, 설정: dict) -> list[str]:
    """산출 안의 실제 근거 수. 장부와 상관없이(옛 회차에도) 본다."""
    막힘 = []
    for g, 기준 in (설정.get("산출깊이") or {}).items():
        if g.startswith("_"):
            continue
        이름 = (설정.get("산출", {}).get(g) or [None])[0]
        보존 = 설정.get("보존본", {}).get(g)
        p = os.path.join(조사폴더, 보존) if 보존 and os.path.isfile(os.path.join(조사폴더, 보존)) else os.path.join(조사폴더, 이름 or "")
        if not 이름 or not os.path.isfile(p):
            continue
        try:
            with io.open(p, encoding="utf-8-sig") as f:
                j = json.load(f)
        except (OSError, ValueError):
            continue
        if not isinstance(j, dict):
            continue
        if "출처주소" in 기준 and _url수(j) < 기준["출처주소"]:
            막힘.append(f"{g} 깊이: 산출의 출처 주소가 {_url수(j)}개입니다 (하한 {기준['출처주소']}개)")
        합 = 기준.get("칸길이합")
        if 합:
            칸들 = [k for k in 합 if not k.startswith("_")]
            n = sum(len(j.get(k)) if isinstance(j.get(k), (list, dict)) else 0 for k in 칸들)
            if n < 합.get("_하한", 1):
                막힘.append(f"{g} 깊이: 산출의 {' + '.join(칸들)} 이 {n}건입니다 (하한 {합.get('_하한', 1)}건)")
    return 막힘


def _옛회차인가(조사폴더: str, 설정: dict) -> tuple[bool, str]:
    """장부가 없는 폴더가 장부 도입 전 회차인가. 폴더의 키트 판이 도입 판보다 앞서거나, 갈래 산출이 도입 시각보다 앞서 처음 쓰였을 때만."""
    폴더 = os.path.dirname(os.path.abspath(조사폴더))
    판 = _키트판(폴더)
    도입판 = 설정.get("도입판")
    if 판 and 도입판 and _판(판) < _판(도입판):
        return True, f"키트 판 {판}(장부 도입 {도입판} 전)"
    시각들 = [os.path.getmtime(os.path.join(조사폴더, (설정.get("산출", {}).get(g) or [""])[0]))
            for g in 설정.get("관문갈래") or [] if os.path.isfile(os.path.join(조사폴더, (설정.get("산출", {}).get(g) or [""])[0]))]
    try:
        도입시각 = dt.datetime.fromisoformat(설정.get("도입시각")).timestamp()
    except (TypeError, ValueError):
        도입시각 = None
    if 시각들 and 도입시각 and min(시각들) < 도입시각:
        return True, f"갈래 산출 첫 시각 {_iso(min(시각들))}(장부 도입 {설정.get('도입시각')} 전)"
    return False, f"키트 판 {판 or '없음'} · 갈래 산출이 장부 도입 뒤에 쓰였습니다"


def 점검(조사폴더: str, 옛회차사유: str = "", 설정: dict | None = None, 지금: float | None = None) -> tuple[list[str], list[str]]:
    """(막는 까닭, 알림). 다섯 갈래가 서브에이전트로 발동했고 지금 산출이 그 갈래가 낸 내용 그대로인지 본다."""
    설정 = 설정 or 설정읽기()
    지금 = 지금 or _지금()
    막힘, 알림 = [], []
    막힘 += 산출깊이(조사폴더, 설정)
    무 = 무결성(조사폴더, 설정)
    막힘 += 무
    줄들 = 장부읽기(조사폴더, 설정)
    관문 = list(설정.get("관문갈래") or [])
    if 줄들 is None:
        if 무:
            return 막힘, 알림
        옛, 말 = _옛회차인가(조사폴더, 설정)
        if str(옛회차사유 or "").strip() and 옛:
            알림.append(f"갈래 발동 기록 없음(옛 회차: {말}). 사유: {옛회차사유}. 갈래가 실제로 발동했는지 확인하지 못했습니다. 레터 「평가의 한계」 에 적힙니다")
        elif str(옛회차사유 or "").strip():
            막힘.append(f"--옛회차 를 받을 수 없습니다. {말}. 장부 도입 뒤의 회차는 갈래를 서브에이전트로 발동해 장부를 남깁니다")
        else:
            막힘.append("갈래 발동 장부(_raw/" + 설정.get("장부이름", "_발동장부.jsonl") + ")가 없습니다. "
                      "갈래를 서브에이전트로 발동하지 않았거나 ADDER 플러그인 훅이 꺼져 있습니다. "
                      "훅이 꺼져 있었다면: " + 설치안내 + ". 훅을 켠 뒤 갈래를 다시 발동해야 장부가 생깁니다. "
                      "장부 도입 전의 옛 회차면 --옛회차 <사유> 를 줍니다")
        return 막힘, 알림
    if str(옛회차사유 or "").strip():
        알림.append("장부가 있는 회차라 --옛회차 는 쓰지 않았습니다")

    틈 = float(설정.get("틈_초", 30))
    일치하한 = float(설정.get("지시서일치_하한", 0.6))
    판들 = 발동목록(줄들)
    변경들 = [x for x in 줄들 if x.get("사건") == "변경"]
    깊이표 = 설정.get("깊이") or {}
    묶음표 = 설정.get("묶음깊이") or {}
    for g in 관문:
        내판 = [p for p in 판들 if g in p["표식"]]
        이름 = (설정.get("산출", {}).get(g) or [None])[0]
        p = os.path.join(조사폴더, 이름) if 이름 else None
        있음 = bool(p and os.path.isfile(p))
        if not 내판:
            막힘.append(f"{g}: 발동 기록이 없습니다. 갈래를 서브에이전트로 발동하지 않고 본선이 채웠습니다"
                      f"(갈래표식 {g} 가 실린 Agent 호출이 장부에 없습니다)")
            continue
        허용 = set(설정.get("후속도구", {}).get(g, []))
        내변경 = [x for x in 변경들 if 이름 in (x.get("바뀜") or {})]
        첫시작 = min(q["시작"] for q in 내판)

        # 본선이 산출을 바꾼 기록(구간 안이든 밖이든). 그 산출 갈래의 첫 판이 도는 동안의 변경은 누가 했는지 모르므로 따로 본다.
        # 재개 구간 안의 본선 변경은 「동시」 로 면제하지 않는다(옛 장부가 재개 중 변경에 동시를 찍었어도)
        재개구간 = [k for q in 내판 for k in _재개구간(q)]

        def _재개안(t):
            return any(a - 틈 <= t <= (b if b is not None else 지금) + 틈 for a, b in 재개구간)
        본선바꿈 = [x for x in 내변경 if not x.get("에이전트") and x.get("시각", 0) >= 첫시작 - 틈
                  and (이름 not in (x.get("동시") or []) or _재개안(x.get("시각", 0))) and not (set(x.get("키트도구") or []) & 허용)]
        if 본선바꿈:
            x = 본선바꿈[-1]
            막힘.append(f"{g}: 본선이 산출 {이름} 을 바꿨습니다({x.get('때')} · {x.get('도구')}"
                      f"{' · 키트도구 ' + ', '.join(x.get('키트도구')) if x.get('키트도구') else ''}). 갈래 산출은 갈래가 씁니다")
            continue
        끝난판 = [q for q in 내판 if q["끝"] is not None]
        if not 끝난판:
            막힘.append(f"{g}: 발동은 {len(내판)}번 있으나 끝난 기록이 없습니다(아직 도는 중이거나 훅이 종료를 못 적었습니다)")
            continue
        if not 있음:
            continue                                      # 파일이 없는 것은 조사관문이 막는다

        현 = 지문(p)
        판정판, 길 = None, ""
        for q in reversed(끝난판):
            스냅 = ((q.get("종료") or {}).get("산출지문") or {}).get(이름) or {}
            if 스냅.get("지문") and 스냅["지문"] == 현:
                판정판, 길 = q, "같음"
                break
        if 판정판 is None:
            for q in reversed(끝난판):
                스냅 = ((q.get("종료") or {}).get("산출지문") or {}).get(이름) or {}
                if not 스냅.get("지문"):
                    continue
                뒤 = [x for x in 내변경 if x.get("시각", 0) >= (q["끝"] or 0) - 틈]
                # 후속도구는 보존본(갈래가 낸 그대로)에서 다시 쓰는 도구다. 누가 돌렸든(본선 · 다른 갈래 서브에이전트) 같은 입력이면 같은 산출이고,
                # 내용이 같은 재실행은 장부에 변경으로 남지 않는다. 그래서 돌린 쪽이 아니라 도구 · 보존본으로 가른다
                if 뒤 and (뒤[-1].get("바뀜") or {}).get(이름, {}).get("지문") == 현 \
                        and (set(뒤[-1].get("키트도구") or []) & 허용):
                    보존 = 설정.get("보존본", {}).get(g)
                    if 보존:
                        보p = os.path.join(조사폴더, 보존)
                        if not os.path.isfile(보p) or 지문(보p) != 스냅["지문"]:
                            break
                    판정판, 길 = q, "후속"
                    알림.append(f"{g}: 산출을 갈래 뒤에 키트 도구({', '.join(sorted(set(뒤[-1].get('키트도구')) & 허용))})가 다시 썼습니다"
                              + (f"(돌린 쪽 서브에이전트 {뒤[-1].get('에이전트')})" if 뒤[-1].get("에이전트") else "")
                              + (f". 보존본({보존})은 갈래가 낸 그대로입니다" if 보존 else ""))
                    break
        if 판정판 is None:
            막힘.append(f"{g}: 산출 {이름} 의 내용이 갈래 종료 때 장부에 적은 지문과 다릅니다. 갈래 뒤에 다른 손이 고쳤습니다")
            continue

        # 그 내용을 처음 낸 쪽. 구간 안에서 본선이 썼으면 막는다
        if 길 == "같음":
            스냅지문 = 현
            내에이전트 = {q["에이전트"] for q in 내판 if q["에이전트"]}
            # 이 내용을 낸 구간: 마지막 종료부터 거슬러 지문이 같은 종료가 이어지는 첫 종료의 구간(첫 판 또는 그 재개 하나)
            종들 = 판정판.get("종료들") or [판정판.get("종료") or {}]
            k = len(종들) - 1
            while k > 0 and (((종들[k - 1] or {}).get("산출지문") or {}).get(이름) or {}).get("지문") == 스냅지문:
                k -= 1
            낸종료 = 종들[k] or {}
            구간앞 = 판정판["시작"] if k == 0 else 종들[k - 1].get("시각", 0)
            구간끝 = 낸종료.get("시각") or 판정판["끝"] or 지금
            쓰기도구 = set((설정.get("산출쓰기도구") or {}).get(g) or {})

            def _확인됨(x):
                # 다른 에이전트 호출 뒤에 본 변경(동시)을 면제하는 것은 그 산출 갈래가 같은 지문을 곧 확인으로 남겼을 때만이다
                if set(x.get("키트도구") or []) & 쓰기도구:
                    return False
                return any(y.get("확인") and _아이디(y.get("에이전트")) in 내에이전트
                           and y.get("쓰기전시각") is not None and y["쓰기전시각"] <= x.get("시각", 0)
                           and (y.get("바뀜") or {}).get(이름, {}).get("지문") == 스냅지문
                           and x.get("시각", 0) <= y.get("시각", 0) <= x.get("시각", 0) + 틈 for y in 내변경)
            처음 = [x for x in 내변경 if (x.get("바뀜") or {}).get(이름, {}).get("지문") == 스냅지문
                  and 구간앞 - 틈 <= x.get("시각", 0) <= 구간끝 + 틈
                  and not (x.get("에이전트") and 이름 in (x.get("동시") or []) and _아이디(x.get("에이전트")) not in 내에이전트
                           and _확인됨(x))]
            if 처음:
                x = 처음[0]
                if not x.get("에이전트"):
                    if 이름 not in (x.get("동시") or []):
                        막힘.append(f"{g}: 갈래가 도는 동안 본선이 산출 {이름} 을 썼습니다({x.get('때')}). 갈래 산출은 갈래가 씁니다")
                        continue
                elif _아이디(x.get("에이전트")) != 판정판["에이전트"] and not any(
                        _아이디(x.get("에이전트")) == q["에이전트"] for q in 내판):
                    # 다른 에이전트 호출 뒤에 본 변경(동시)인데 갈래 쪽 쓰기전 기록이 없으면(옛 장부 · Pre 훅 실패) 확인을 가릴 근거가 없다. 막힘은 같고 문구만 가른다
                    쓰기전있음 = any(y.get("사건") == "쓰기전" and _아이디(y.get("에이전트")) in 내에이전트 and 이름 in (y.get("파일") or [])
                                    and 구간앞 - 틈 <= y.get("시각", 0) <= 구간끝 + 틈 for y in 줄들)
                    if 이름 in (x.get("동시") or []) and not 쓰기전있음:
                        막힘.append(f"{g}: 산출 {이름} 은 다른 에이전트({_아이디(x.get('에이전트'))[:10]}) 호출 뒤에 본 변경(동시)인데 "
                                  f"갈래 쪽 확인 근거(쓰기전) 없음. 옛 장부이거나 쓰기전 훅이 기록을 남기지 못했습니다. 갈래를 다시 돌려 확인을 남깁니다")
                    else:
                        막힘.append(f"{g}: 산출 {이름} 을 갈래 {g} 가 아닌 에이전트({_아이디(x.get('에이전트'))[:10]})가 썼습니다")
                    continue
            if not 처음 or not 처음[0].get("에이전트"):
                if 이름 not in (낸종료.get("산출손댐") or []):
                    막힘.append(f"{g}: 갈래 대화 기록에 산출 {이름} 을 쓴 흔적이 없습니다(Write · Edit · 그 이름의 셸 명령 · 산출 도구 없음)")
                    continue
            스냅 = ((판정판.get("종료") or {}).get("산출지문") or {}).get(이름) or {}
            고친 = os.path.getmtime(p)
            if not (판정판["시작"] - 틈 <= 고친 <= (판정판["끝"] or 지금) + 틈):
                알림.append(f"{g}: 산출 시각 {_iso(고친)} 은 발동 구간 밖이나 내용은 갈래 종료 지문과 같습니다")

        # 깊이
        셈 = _깊이셈(판정판)
        묶음 = sorted(x for x in 판정판["표식"] if x in 깊이표 or x in (설정.get("산출") or {}))
        if len(묶음) > 1:
            하한표 = 묶음표.get("+".join(묶음))
            if 하한표 is None:
                알림.append(f"{g} 깊이: 묶음 발동({'+'.join(묶음)})은 측정 하한이 없어 깊이를 보지 않았습니다")
        else:
            하한표 = 깊이표.get(g) or {}
        if 하한표 is not None:
            if not 셈["셈있음"] and 셈["도구호출"] is None:
                막힘.append(f"{g}: 갈래 대화 기록을 읽지 못해 깊이를 셀 수 없습니다(종료 기록 없음)")
            else:
                for 칸 in ("도구호출", "웹열람", "원문읽기"):
                    하한 = int(하한표.get(칸, 0) or 0)
                    값 = 셈.get(칸)
                    if 하한 and 값 is not None and 값 < 하한:
                        막힘.append(f"{g} 깊이: {칸} {값}회 (하한 {하한}회{', 묶음 ' + '+'.join(묶음) if len(묶음) > 1 else ''})")
                    elif 하한 and 값 is None:
                        알림.append(f"{g} 깊이: {칸} 를 세지 못했습니다")
        일 = (판정판["발동"].get("지시서일치") or {}).get(g)
        if 일 is None:
            막힘.append(f"{g}: 프롬프트에 갈래 지시서를 찾지 못했습니다(.claude/갈래/ 의 표식 {g} 지시서)")
        elif 일 < 일치하한:
            막힘.append(f"{g}: 프롬프트에 갈래 지시서가 실리지 않았습니다(지시서 줄 일치 {일:.0%}, 하한 {일치하한:.0%}). "
                      "지시서를 그대로 프롬프트로 씁니다")
    거부 = [x for x in 줄들 if x.get("사건") == "거부"]
    if 거부:
        알림.append(f"훅이 막은 호출 {len(거부)}건(본선의 갈래 산출 · 장부 쓰기 시도). 레터 부록의 발동 요약에 실립니다")
    return 막힘, 알림


# ── 레터 부록 요약 ──────────────────────────────────────────────

조사이름 = {"A2": "재무제표 · 주석 검산", "A3": "원가 · 설비 · 운전자본 원천", "B1": "매출 조사", "C1": "유사기업 후보", "D": "외부 제약"}


def 요약(조사폴더: str, 설정: dict | None = None) -> dict:
    """레터 부록 표의 재료. {"장부": 있음 여부, "줄": [[조사, 작업 번호, 시작, 도구, 웹, 원문, 산출 일치]], "거부": n, "무결성": [...]}"""
    설정 = 설정 or 설정읽기()
    줄들 = 장부읽기(조사폴더, 설정)
    if 줄들 is None:
        return {"장부": False, "줄": [], "거부": 0, "무결성": 무결성(조사폴더, 설정)}
    판들 = 발동목록(줄들)
    표 = []
    for g in 설정.get("관문갈래") or []:
        이름 = (설정.get("산출", {}).get(g) or [None])[0]
        현 = 지문(os.path.join(조사폴더, 이름)) if 이름 else None
        내판 = [q for q in 판들 if g in q["표식"]]
        if not 내판:
            표.append([조사이름.get(g, g), "기록 없음", "-", "-", "-", "-", "-"])
            continue
        for q in 내판[-2:]:
            셈 = _깊이셈(q)
            스냅 = ((q.get("종료") or {}).get("산출지문") or {}).get(이름) or {}
            일치 = "끝나지 않음" if q["끝"] is None else ("일치" if 스냅.get("지문") and 스냅["지문"] == 현 else "불일치")
            표.append([조사이름.get(g, g), (q["에이전트"] or "-")[:10], _iso(q["시작"])[:16].replace("T", " "),
                      "%s" % (셈["도구호출"] if 셈["도구호출"] is not None else "-"),
                      "%s" % (셈["웹열람"] if 셈["웹열람"] is not None else "-"),
                      "%s" % (셈["원문읽기"] if 셈["원문읽기"] is not None else "-"), 일치])
    return {"장부": True, "줄": 표, "거부": sum(1 for x in 줄들 if x.get("사건") == "거부"), "무결성": 무결성(조사폴더, 설정)}


옛회차기록이름 = "_발동장부_옛회차.json"


def 옛회차기록(조사폴더: str, 사유: str) -> None:
    with io.open(os.path.join(조사폴더, 옛회차기록이름), "w", encoding="utf-8") as f:
        json.dump({"사유": 사유, "때": _iso(_지금())}, f, ensure_ascii=False)


def 옛회차읽기(조사폴더: str) -> dict | None:
    try:
        with io.open(os.path.join(조사폴더, 옛회차기록이름), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        return None


옛회차한계문 = ("이 평가의 조사 자료는 조사 기록 장치를 도입하기 전에 만들었습니다. 조사를 따로 맡은 작업이 실제로 수행됐는지는 "
           "기계로 확인하지 못했습니다.")


# ── 다시 도는 길의 횟수 상한 ──────────────────────────────────────
# 이용자 실행에서 막음 · 멈춤 뒤 다시 도는 길(조사관문 막힘 뒤 갈래 재개 · 갈래 자기 점검 · 원고 누락 뒤 G 묶음 다시 띄우기 ·
# 넣기 멈춤 뒤 다시 넣기 · 교열 검사 거절 뒤 다시 검사 · 레터게이트 막힘 뒤 다시 돌기 · 보내기 전 쉬운 말 점검)은 이 상수 하나를 쓴다.
# 레터교열.회상한 · 사전컴파일.구조재작업상한 과 같은 수다. 모든 시도를 센다(같은 내용으로 다시 돈 것도 센다).
# 상한에 닿으면 더 돌지 않고 지금의 막음 · 멈춤으로 끝난다. 새 점검이 아니다(종료코드 · 막음은 그대로, 글 한 줄과 기록만 더한다).
# 세는 것은 실제로 다시 돈 회차의 실행뿐이다. 사본 폴더 · 시험 출력(-o 다른 파일 · 회차 밖)은 그 회차 기록에 적지 않는다(`회차안`).
다시돌기상한 = 2
다시돌기곳 = "다시돌기.jsonl"                     # _raw 아래 회차 기록. 줄마다 {형식, 길, 회, 때, 무엇}. 덧붙이기만 한다


def 다시돌기줄(raw: str, 길: str) -> list[dict]:
    """회차 기록에서 그 길의 줄들(적힌 차례)."""
    p = os.path.join(raw or "", 다시돌기곳)
    낸 = []
    try:
        with io.open(p, encoding="utf-8", errors="replace") as f:
            for s in f:
                try:
                    d = json.loads(s)
                except ValueError:
                    continue
                if isinstance(d, dict) and d.get("길") == 길:
                    낸.append(d)
    except OSError:
        pass
    return 낸


def 다시돌기적기(raw: str, 길: str, 무엇: str, 회: int | None = None) -> tuple[int, list[dict]]:
    """막음 · 멈춤 한 번을 회차 기록(`_raw/다시돌기.jsonl`)에 한 줄 덧붙인다. 돌려줌: (회, 그 길의 줄들).
    회는 그 막음까지 다시 돈 횟수다(첫 막음 0). 회를 주지 않으면 그 길의 앞 줄 수다(막음마다 센다. 내용이 같아도 센다).
    회를 주면(갈래 재개: 발동 장부가 센 시도 수) 앞 줄의 회보다 클 때만 새 줄을 적는다(같은 시도에 관문을 거듭 돌려도 한 번).
    raw 폴더가 없으면 적지 않고 (0, []) 이다(시험 · 견본 폴더를 더럽히지 않는다)."""
    if not raw or not os.path.isdir(raw):
        return 0, []
    줄들 = 다시돌기줄(raw, 길)
    if 회 is None:
        회 = len(줄들)
    elif 줄들 and int(줄들[-1].get("회") or 0) >= 회:
        return int(줄들[-1].get("회") or 0), 줄들
    x = {"형식": "다시돌기/1", "길": 길, "회": 회, "때": _iso(_지금()), "시각": _지금(), "무엇": str(무엇 or "")[:300]}
    try:
        with io.open(os.path.join(raw, 다시돌기곳), "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    except OSError:
        return 회, 줄들
    return 회, 줄들 + [x]


def 회차안(산출: str | None, 회차: str | None) -> bool:
    """산출(이번 실행이 쓰거나 고칠 파일)이 회차 폴더 안인가. 다시 돌기 기록은 실제로 다시 돈 회차의 것만 센다.
    회차 밖(사본 폴더 · 시험 출력)의 실행은 그 회차 `_raw/다시돌기.jsonl` 에 적지 않는다(갈래의 연습이 본선 셈을 먹지 않게).
    같은 자리의 다른 표기(상대 경로 · 링크 · NFC/NFD · 대소문자를 가리지 않는 파일 시스템의 대소문자)는 안으로 본다."""
    if not 산출 or not 회차:
        return False
    import unicodedata                                       # noqa: PLC0415
    s, h = (unicodedata.normalize("NFC", os.path.realpath(os.path.abspath(x))) for x in (산출, 회차))
    try:
        if os.path.commonpath([s, h]) == h:
            return True
    except ValueError:
        pass
    if not os.path.isdir(회차):                               # 파일 시스템이 같은 폴더로 보는지(대소문자 · 정규화 별칭)
        return False
    d = os.path.abspath(산출)
    while True:
        try:
            if os.path.exists(d) and os.path.samefile(d, 회차):
                return True
        except OSError:
            pass
        위 = os.path.dirname(d)
        if 위 == d:
            return False
        d = 위


def 다시돌기글(이름: str, 회: int, 줄들: list[dict], 끝: str) -> str:
    """안내 글 한 줄. 상한 전이면 「<이름> n/2회」, 상한이면 더 돌지 않고 끝(「이 막음으로 끝납니다」 꼴 마디)과 시도한 것."""
    if 회 >= 다시돌기상한:
        시도 = " / ".join(("처음" if not x.get("회") else "%s회 뒤" % x.get("회")) + ": " + (x.get("무엇") or "")[:120]
                        for x in 줄들[-(다시돌기상한 + 1):])
        return (f"{이름} 상한 {다시돌기상한}/{다시돌기상한}회에 닿았습니다. 더 다시 돌지 않고 {끝}. "
                f"시도한 것(_raw/{다시돌기곳}): {시도}")
    return f"{이름} {회}/{다시돌기상한}회(기록 _raw/{다시돌기곳})"


def 갈래시도수(조사폴더: str, 표식: str, 설정: dict | None = None, 이후: float | None = None) -> int | None:
    """발동 장부가 센 그 갈래의 시도 수. 장부가 없으면 None.
    이후(시각)를 주면 그 뒤의 재발동(발동 시각) · 재개(재개 종료 시각)만 센다. 막음 뒤의 다시 띄우기만 세는 자리(관문 재개 셈)다.
    막음이 없을 때 정상으로 다시 띄운 것(C1 표본이 바뀌어 C2 를 다시 돌림 따위)은 세지 않는다. 막음 뒤의 시도는 내용과 무관하게 모두 센다.
    이후가 없으면 첫 발동을 뺀 모든 시도 수다(갈래 안 고리의 셈을 시도마다 가르는 번호)."""
    try:
        줄들 = 장부읽기(조사폴더, 설정 or 설정읽기())
    except (OSError, ValueError):
        return None
    if 줄들 is None:
        return None
    판들 = [q for q in 발동목록(줄들) if 표식 in (q.get("표식") or [])]
    if 이후 is None:
        return max(sum(1 + int(q.get("재개") or 0) for q in 판들) - 1, 0)
    n = 0
    for q in 판들:
        n += 1 if float((q.get("발동") or {}).get("시각") or 0) > 이후 else 0
        n += sum(1 for e in (q.get("종료들") or [])[1:] if float((e or {}).get("시각") or 0) > 이후)
    return n


갈래고리끝 = "지금 산출을 `status: 실패` 와 `사유`(남은 위반)로 남기고 끝냅니다(관문 · 본선이 그 막음으로 받습니다)"


def raw찾기(경로: str) -> str | None:
    """경로가 든 회차의 `_raw` 폴더. 경로 위(여섯 칸까지)에 `_raw` 이름 폴더가 있으면 그것, 아니면 그 폴더 바로 곁의 `_raw`. 없으면 None."""
    p = os.path.abspath(경로 or ".")
    d0 = p if os.path.isdir(p) else os.path.dirname(p)
    d = d0
    for _ in range(6):
        if os.path.basename(d) == "_raw":
            return d
        위 = os.path.dirname(d)
        if 위 == d:
            break
        d = 위
    return os.path.join(d0, "_raw") if os.path.isdir(os.path.join(d0, "_raw")) else None


def 갈래고리(raw: str | None, 이름: str, 표식: str, 무엇: str) -> str:
    """갈래 지시서 안의 「도구가 1 을 내면 고쳐 다시 돌린다」 고리의 셈 한 줄(상한 다시돌기상한 · 막음마다 센다).
    갈래의 시도(첫 발동 · 재개)마다 따로 센다. 바깥 재개 셈이 시도 수를 묶는다. 상한이면 산출을 막음 상태(`status: 실패`)로 넘기고 끝낸다."""
    시도 = 갈래시도수(raw, 표식) if raw else None
    회, 줄들 = 다시돌기적기(raw, "갈래고리:%s:%s:%s" % (이름, 표식, 시도 or 0), 무엇)
    return 다시돌기글(f"{이름} 고쳐 다시 돌리기", 회, 줄들, 갈래고리끝)


# 본선의 쉬운 말 점검 고리(확인 질문 안내 · 고침 안내 · 답안지를 보내기 전 `용어.py --쉬운말` 이 0 이 될 때까지 고친다).
# 같은 상한 · 같은 기록을 쓴다. 상한이면 새 멈춤 없이 글을 그대로 보내고 남은 말을 회차 기록에 남긴다(보내고 남은 말 표시).
# 셈은 파일 이름 단위다. 새 글(통지 정정 · 답안지)은 새 파일 이름에 써서 0 부터 센다(키트 CLAUDE.md 「보내기 전에 센다」).
# 같은 파일에 쓴 다음 글은 앞 글이 0 으로 통과해 셈이 닫혔을 때만 0 부터다. 상한 뒤 다시 세어도 상한 그대로다(셈을 코드로 다시 열지 않는다).
쉬운말고리끝 = "글을 그대로 보내고 남은 말을 회차 기록에 남깁니다(새 멈춤이 아닙니다)"


def 쉬운말고리(raw: str | None, 글이름: str, 남은: list[str]) -> str | None:
    """`용어.py --쉬운말` 한 번의 셈. 남은이 비면 통과(그 글의 셈을 닫고 None). 남았으면 기록 한 줄과 안내 글 한 줄.
    상한이면 「남은 말: …」 을 회차 기록(길 `쉬운말남은말:<글>`)에 따로 한 줄 더 남긴다."""
    판 = len(다시돌기줄(raw, "쉬운말통과:" + 글이름)) if raw else 0
    길 = "쉬운말:%s:%d" % (글이름, 판)
    if not 남은:
        if raw and 다시돌기줄(raw, 길):
            다시돌기적기(raw, "쉬운말통과:" + 글이름, "남은 말 0")
        return None
    무엇 = "남은 말: " + " · ".join(dict.fromkeys(남은))
    회, 줄들 = 다시돌기적기(raw, 길, 무엇)
    if 회 >= 다시돌기상한:
        다시돌기적기(raw, "쉬운말남은말:" + 글이름, 무엇)
    return 다시돌기글("쉬운 말 고쳐 다시 세기", 회, 줄들, 쉬운말고리끝)


def 보기(조사폴더: str, 설정: dict) -> None:
    줄들 = 장부읽기(조사폴더, 설정)
    if 줄들 is None:
        print("장부 없음")
        return
    for q in 발동목록(줄들):
        x = q["발동"]
        셈 = _깊이셈(q)
        print("%s  %-8s %-18s 끝 %s%s  도구 %s · 웹 %s · 원문 %s  일치 %s  %s" % (
            x.get("때"), ",".join(q["표식"]) or "-", (x.get("종류") or "")[:18], _iso(q["끝"]) if q["끝"] else "없음",
            " (재개 %d)" % q["재개"] if q.get("재개") else "",
            셈["도구호출"], 셈["웹열람"], 셈["원문읽기"], x.get("지시서일치") or {}, (x.get("설명") or "")[:40]))
    print("본선이 갈래 산출을 바꾼 기록 %d건 · 훅이 막은 호출 %d건" % (
        sum(1 for x in 줄들 if x.get("사건") == "변경" and not x.get("에이전트")),
        sum(1 for x in 줄들 if x.get("사건") == "거부")))
    for x in 무결성(조사폴더, 설정):
        print("무결성: " + x)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="갈래 발동 장부(훅 · 점검 · 보기)")
    ap.add_argument("명령", choices=("훅", "점검", "보기"))
    ap.add_argument("--조사폴더", default="_raw")
    ap.add_argument("--옛회차", default="", metavar="사유", help="장부 도입 전 회차. 장부가 없고 폴더 판 · 산출 시각이 도입 전일 때만 받는다")
    a = ap.parse_args(argv)
    if a.명령 == "훅":
        return 훅실행()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    설정 = 설정읽기()
    if a.명령 == "보기":
        보기(a.조사폴더, 설정)
        return 0
    막힘, 알림 = 점검(a.조사폴더, a.옛회차, 설정)
    for x in 막힘:
        print("  막힘: " + x)
    for x in 알림:
        print("  알림: " + x)
    print("갈래 발동 점검 " + ("막힘 %d건" % len(막힘) if 막힘 else "통과"))
    return 1 if 막힘 else 0


if __name__ == "__main__":
    sys.exit(main())
