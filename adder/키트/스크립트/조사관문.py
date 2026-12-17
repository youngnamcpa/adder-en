# -*- coding: utf-8 -*-
"""조사관문. 다섯 갈래 조사 결과가 없으면 주당가치를 내지 않는다.

빠른 빌드(`사전컴파일.py`)가 조사 없이 사람이나 에이전트가 적은 가정만으로 값을 낸 일이 있어 넣었다.
파일이 있는지만 보지 않고 상태 · 회사 · 평가기준일 · 출처 · 재무자료의 나이를 함께 본다.
갈래가 서브에이전트로 실제 발동했고 그 산출을 그 갈래가 썼는지는 하네스가 적은 발동 장부(`_raw/_발동장부.jsonl`)로 본다(`발동장부.py`).
본선이 산출 파일을 손으로 써도 파일 · 회사 · 날짜 · 상태는 맞출 수 있어서다. 장부가 없고 폴더 판 · 산출 시각이 장부 도입 전인 옛 회차만
`--옛회차 <사유>` 로 넘기고, 넘긴 사실은 `_raw/_발동장부_옛회차.json` 에 남아 레터 「평가의 한계」 에 한 줄로 실린다.
한계. 의도적 위조(깊이만 채운 빈 갈래, 평가 폴더 밖 장부 사본까지 고치기 등)는 기계로 다 막지 못한다. 갈래별 발동 요약을 레터 부록에 싣고 사람이 본다.

    python -X utf8 스크립트/조사관문.py --조사폴더 _raw --회사 가상전자 --평가기준일 2026-12-11 --재무기준일 2026-09-30 [--옛회차 사유]
    python -X utf8 스크립트/조사관문.py --갈래 C1 --조사폴더 _raw --회사 가상전자 --평가기준일 2026-12-11   # 갈래가 끝내기 전 제 산출 꼴만

`--재무기준일` 을 주지 않으면 회차가 이미 적은 재무기준일을 읽는다. 차례는 `--가정` 으로 준 가정의 `메타.재무기준일`,
조사 폴더 옆 `가정.json` 의 `메타.재무기준일`, `설계도.json` 의 `회사.재무기준일`, `진행판.json` 의 `회사.재무기준일`,
그다음 회사 이름을 붙인 `가정_*.json`(`메타`) · `설계도_*.json`(`회사`) 가운데 회사가 같은 것이다(예시 · 템플릿 뺌).
그 파일의 평가기준일이 이번 평가기준일과 다르면 그 파일은 건너뛴다(다른 회차의 날짜를 쓰지 않는다).
어디에도 없을 때만 평가기준일과 같다고 보고, 날짜 둘 회차라면 무엇을 적으면 되는지 알린다.
C2 는 관문 갈래가 아니다. 다만 `--갈래 C2` 로 제 상태 파일(`peers/C2_상태.json`)의 꼴과 `본선넘김[]` 꼴을 스스로 점검하고,
관문은 그 파일이 있으면 같은 꼴을 보고 틀린 것을 알린다(막지 않는다).

종료코드 0 = 통과, 1 = 막힘.
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import re
import sys

갈래표 = (
    ("A2 재무제표 · 주석", "원천_조립.json"),
    ("B1 매출", "매출스트림_웹조사.json"),
    ("A3 원가 · 설비 · 운전자본", "동인원천.json"),
    ("C1 유사기업", os.path.join("peers", "핵심표본.json")),
    ("D 외부 제약", "외부제약.json"),
)
# 관문이 반드시 요구하지는 않지만 있으면 꼴을 보는 갈래 산출. C2 는 판단 문항을 제 상태 파일의 `본선넘김[]` 에 적는다
덧갈래표 = (
    ("B2 매출 심화", "매출스트림_심화.json"),
    ("C2 유사기업 재료", os.path.join("peers", "C2_상태.json")),
)
# 갈래 자기 점검(--갈래)만 받는 갈래 산출. 관문 전체 점검은 읽지 않는다(지시서 「출력 파일과 스키마」 의 고정 자리)
자기점검갈래표 = (
    ("E 비용 동인", "동인진단.json"),
    ("F 투자 능력", "투자능력.json"),
)
재무자료_최대일수 = 135   # 분기 90일 + 공시 기한 45일
평가기준일_최대일수 = 120
매출조사_최소출처 = 3
핵심표본_최소 = 1    # 0곳이면 막는다
핵심표본_권장 = 3    # 3곳 미만은 알림(키트 CLAUDE.md 유사기업 통지의 ★ 기준)


class 조사관문막힘(RuntimeError):
    """조사가 갖춰지지 않아 값을 내지 않는다."""


def _이름(s) -> str:
    s = re.sub(r"\(.*?\)|㈜|주식회사|,?\s*(Inc|Corp|Co|Ltd)\b\.?|Corporation|Company", "", str(s or ""), flags=re.I)
    return re.sub(r"[\s.,·_\-]", "", s).lower()


_코드꼴 = re.compile(r"\d{6}|[A-Z]{1,5}([.-][A-Z])?")   # 국내 종목코드 또는 미국 티커


def _같은회사(대상: str, 회사: str) -> bool:
    a, b = _이름(대상), _이름(회사)
    if not a or not b:
        return False
    짧은, 긴 = sorted((a, b), key=len)
    return a == b or (len(짧은) >= 4 and 짧은 in 긴)


def _날(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        return None


def _출처수(j) -> int:
    return len(set(re.findall(r"https?://[^\s\"'<>)\]]+", json.dumps(j, ensure_ascii=False))))


def _꼴점검(갈래: str, 파일: str, j: dict, 회사: str, T, F, 종목코드: set) -> tuple[list[str], list[str]]:
    """갈래 산출 하나의 꼴(상태 · 사유 · 회사 · 평가기준일 · 갈래별 최소 내용). 관문과 갈래 끝내기 전 점검(--갈래)이 함께 쓴다."""
    막힘, 알림 = [], []
    상태 = str(j.get("status") or "").strip()
    if 파일 == "원천_조립.json":
        if not j.get("원천"):
            막힘.append(f"{갈래}: 원천 값이 없습니다")
        날 = _날(j.get("기준일") or max([str(x) for x in (j.get("잔액일") or [])] or [""]))
        if 날 and 날 != F:
            막힘.append(f"{갈래}: 조사한 재무제표는 {날}인데 이번 재무기준일은 {F}입니다")
        elif not 날:
            막힘.append(f"{갈래}: 재무제표 기준일이 적혀 있지 않습니다")
        if 상태 and not 상태.startswith("완료"):
            막힘.append(f"{갈래}: 끝나지 않았습니다 (상태: {상태})")
        if j.get("평가기준일") and _날(j.get("평가기준일")) != T:
            막힘.append(f"{갈래}: 조사의 평가기준일은 {j.get('평가기준일')}인데 이번은 {T}입니다")
        return 막힘, 알림   # 도구 산출물이라 회사 칸이 없다

    if 상태.startswith("완료"):
        if 상태 != "완료":
            알림.append(f"{갈래}: {상태}")
    elif 상태.startswith("부분") and "진행중" not in str(j.get("사유") or "").replace(" ", ""):
        사유 = j.get("사유") or j.get("status_사유") or j.get("완화")   # 예산실측은 사유가 아니다
        if 사유:
            알림.append(f"{갈래}: 일부만 끝났습니다. {str(사유)[:200]}")
        else:
            막힘.append(f"{갈래}: 일부만 끝났는데 사유가 없습니다 (상태: {상태})")
    else:
        막힘.append(f"{갈래}: 끝나지 않았습니다 (상태: {상태 or '없음'}. {str(j.get('사유') or '')[:120]})")

    대상 = j.get("회사") or j.get("대상")
    대상 = " ".join(str(v) for v in 대상.values()) if isinstance(대상, dict) else str(대상 or "")
    if _코드꼴.fullmatch(대상):
        if 대상 not in 종목코드:
            막힘.append(f"{갈래}: 조사 대상 종목코드 {대상}이 이번 회사({회사}, 확인된 종목코드 {sorted(종목코드) or '없음'})와 맞지 않습니다")
    elif not _같은회사(대상, 회사):
        막힘.append(f"{갈래}: 다른 회사의 조사로 보입니다 (조사 대상: {대상 or '없음'}, 이번 회사: {회사})")
    if _날(j.get("평가기준일")) != T:
        막힘.append(f"{갈래}: 조사의 평가기준일은 {j.get('평가기준일')}인데 이번은 {T}입니다")

    if 파일 == "매출스트림_웹조사.json":
        if _출처수(j) < 매출조사_최소출처:
            막힘.append(f"{갈래}: 출처 주소가 {_출처수(j)}개뿐입니다 (최소 {매출조사_최소출처}개)")
        if not j.get("관측치"):
            막힘.append(f"{갈래}: 관측치가 없습니다")
    if 파일.endswith("핵심표본.json"):
        n = len(j.get("핵심") or [])
        if n < 핵심표본_최소:
            막힘.append(f"{갈래}: 확정한 유사기업이 없습니다")
        elif n < 핵심표본_권장:
            알림.append(f"{갈래}: 확정한 유사기업이 {n}곳입니다 ({핵심표본_권장}곳 미만)")
    if 파일 == "외부제약.json" and not j.get("제약"):
        막힘.append(f"{갈래}: 제약 조사 내용이 없습니다")
    return 막힘, 알림


def _넘김꼴(갈래: str, 파일: str, j: dict) -> list[str]:
    """산출의 `본선넘김[]` 꼴. 본선넘김.py 가 읽는 자리인지와 건마다의 꼴(`본선넘김.꼴검사`)을 본다. 손으로 적어 번호가 빈 건도 걸린다."""
    if "본선넘김" not in j:
        return []
    import 본선넘김 as _넘                                   # noqa: PLC0415  같은 스크립트 폴더
    상 = 파일.replace(os.sep, "/")
    if 상 not in _넘.갈래파일:
        return [f"{갈래}: 본선넘김 을 적었지만 이 파일({상})은 본선넘김.py 가 읽는 자리가 아닙니다"]
    줄들 = j.get("본선넘김")
    if not isinstance(줄들, list):
        return [f"{갈래}: 본선넘김 이 목록이 아닙니다"]
    _기본, 받는 = _넘.갈래파일[상]
    낸 = []
    for i, x in enumerate(줄들, 1):
        틀 = _넘.꼴검사(x, 받는)
        if 틀:
            낸.append(f"{갈래}: 본선넘김 {i}번째 건 꼴이 틀립니다 ({' · '.join(틀)}). "
                     f"`python 스크립트/본선넘김.py 넣기 --파일 _raw/{상}` 로 넣으면 번호를 매기고 꼴을 잽니다")
    return 낸


def 점검(조사폴더: str, 회사: str, 평가기준일: str, 재무기준일: str | None = None,
       과거시점사유: str = "", 오늘: dt.date | None = None, 옛회차사유: str = "") -> tuple[list[str], list[str]]:
    """(막는 까닭, 알림)을 돌려준다. 막는 까닭이 하나라도 있으면 값을 내지 않는다."""
    막힘, 알림 = [], []
    T, F = _날(평가기준일), _날(재무기준일 or 평가기준일)
    오늘 = 오늘 or dt.date.today()
    if not T or not F:
        return ["평가기준일 또는 재무기준일을 읽을 수 없습니다"], 알림
    if not 재무기준일:
        알림.append(f"재무기준일이 비어 있어 평가기준일 {T}과 같다고 봅니다")
    if F > T:
        막힘.append(f"재무기준일 {F}이 평가기준일 {T}보다 뒤입니다")
    if (T - F).days > 재무자료_최대일수:
        막힘.append(f"재무자료가 오래됐습니다: 재무기준일 {F}, 평가기준일 {T} ({(T - F).days}일 차이, 한도 {재무자료_최대일수}일)")
    if T > 오늘:
        막힘.append(f"평가기준일 {T}이 오늘 {오늘}보다 뒤입니다")
    if (오늘 - T).days > 평가기준일_최대일수:
        if str(과거시점사유).strip():
            알림.append(f"과거 시점 평가입니다({T}). 사유: {과거시점사유}. 현재 가치로 쓰지 않습니다")
        else:
            막힘.append(f"평가기준일 {T}이 오늘보다 {(오늘 - T).days}일 앞섭니다. 과거 시점 평가라면 --과거시점평가에 사유를 적습니다")

    읽음 = []
    for 갈래, 파일 in 갈래표:
        p = os.path.join(조사폴더, 파일)
        if not os.path.isfile(p):
            막힘.append(f"{갈래}: 조사 파일이 없습니다 ({파일})")
            continue
        try:
            with io.open(p, encoding="utf-8-sig") as f:
                j = json.load(f)
        except (OSError, ValueError) as e:
            막힘.append(f"{갈래}: 조사 파일을 읽을 수 없습니다 ({e})")
            continue
        if not isinstance(j, dict) or not j:
            막힘.append(f"{갈래}: 조사 파일이 비어 있습니다")
            continue
        읽음.append((갈래, 파일, j))

    종목코드 = {str(회사)} if _코드꼴.fullmatch(str(회사)) else set()
    for _, _, j in 읽음:
        if _같은회사(j.get("회사") or "", 회사):
            for 칸 in ("종목코드", "티커", "ticker"):
                if _코드꼴.fullmatch(str(j.get(칸) or "")):
                    종목코드.add(str(j[칸]))

    for 갈래, 파일, j in 읽음:
        막, 알 = _꼴점검(갈래, 파일, j, 회사, T, F, 종목코드)
        막힘 += 막
        알림 += 알 + _넘김꼴(갈래, 파일, j)                     # 넘김 꼴은 본선넘김 붓기가 막는다. 관문은 알린다

    for 갈래, 파일 in 덧갈래표:                               # 있으면 본다(없다고 막지 않는다)
        p = os.path.join(조사폴더, 파일)
        if not os.path.isfile(p):
            continue
        try:
            with io.open(p, encoding="utf-8-sig") as f:
                j = json.load(f)
        except (OSError, ValueError) as e:
            알림.append(f"{갈래}: 산출 파일을 읽을 수 없습니다 ({e})")
            continue
        if isinstance(j, dict) and j:                         # 관문 갈래가 아니다. 꼴 틀림은 막지 않고 알린다(자기 점검 --갈래 C2 는 막는다)
            막, 알 = _꼴점검(갈래, 파일, j, 회사, T, F, 종목코드)
            알림 += 막 + 알 + _넘김꼴(갈래, 파일, j)

    import 발동장부                                        # noqa: PLC0415  같은 스크립트 폴더
    발막, 발알 = 발동장부.점검(조사폴더, 옛회차사유)
    막힘 += ["갈래 발동 " + x for x in 발막]
    알림 += ["갈래 발동 " + x for x in 발알]
    return 막힘, 알림


# 갈래가 끝내기 전에 스스로 돌리는 점검(--갈래). 관문 꼴 점검에 머리 칸 규칙을 더한다.
# 관문은 다섯 산출을 함께 읽어 종목코드를 모으지만, 갈래 혼자서는 제 머리만 본다. 그래서 머리에 회사 이름과 (C1 은) 종목코드를 함께 적게 한다
머리필수 = {
    "A3": ("회사", "평가기준일", "status"),
    "B1": ("회사", "평가기준일", "status"),
    "C1": ("회사", "종목코드|티커", "평가기준일", "status"),
    "D": ("회사", "평가기준일", "status"),
    "C2": ("회사", "종목코드|티커", "평가기준일", "status"),
}


def 갈래점검(조사폴더: str, 표식: str, 회사: str, 평가기준일: str, 재무기준일: str | None = None) -> tuple[list[str], list[str]]:
    """갈래 하나의 산출 꼴만 본다(발동 장부는 보지 않는다. 갈래가 아직 끝나지 않았으므로)."""
    표 = 갈래표 + 덧갈래표 + 자기점검갈래표
    짝 = [(g, f) for g, f in 표 if g.split()[0] == 표식]
    if not 짝:
        return [f"갈래표식 {표식} 은 조사관문 갈래 표에 없습니다({', '.join(g.split()[0] for g, _ in 표)})"], []
    갈래, 파일 = 짝[0]
    T, F = _날(평가기준일), _날(재무기준일 or 평가기준일)
    if not T or not F:
        return ["평가기준일 또는 재무기준일을 읽을 수 없습니다"], []
    p = os.path.join(조사폴더, 파일)
    try:
        with io.open(p, encoding="utf-8-sig") as f:
            j = json.load(f)
    except OSError:
        return [f"{갈래}: 산출 파일이 없습니다 ({p})"], []
    except ValueError as e:
        return [f"{갈래}: 산출 파일이 JSON 이 아닙니다 ({e})"], []
    if not isinstance(j, dict) or not j:
        return [f"{갈래}: 산출 파일이 비어 있습니다"], []
    막힘 = []
    for 칸 in 머리필수.get(표식, ()):
        if not any(str(j.get(k) or "").strip() for k in 칸.split("|")):
            막힘.append(f"{갈래}: 산출 머리에 {칸.replace('|', ' 또는 ')} 칸이 없습니다")
    종목코드 = {str(회사)} if _코드꼴.fullmatch(str(회사)) else set()
    for 칸 in ("종목코드", "티커", "ticker"):
        if _코드꼴.fullmatch(str(j.get(칸) or "")):
            종목코드.add(str(j[칸]))
    막, 알 = _꼴점검(갈래, 파일, j, 회사, T, F, 종목코드)
    return 막힘 + 막 + _넘김꼴(갈래, 파일, j), 알


def 자기점검안내(조사폴더: str, 표식: str, 막힘: list[str]) -> str:
    """갈래 자기 점검(`--갈래`)이 고칠 것을 낼 때마다 회차 기록에 한 줄 · 횟수 한 줄(상한 `발동장부.다시돌기상한`. 모든 실행을 센다).
    갈래의 시도(첫 발동 · 재개)마다 따로 센다. 상한에 닿으면 더 고쳐 돌지 않고 산출을 막음 상태(`status: 실패` · 사유)로 넘기고 끝낸다."""
    import 발동장부                                        # noqa: PLC0415  같은 스크립트 폴더
    시도 = 발동장부.갈래시도수(조사폴더, 표식)
    회, 줄들 = 발동장부.다시돌기적기(조사폴더, "갈래점검:%s:%s" % (표식, 시도 or 0), " · ".join(막힘)[:300])
    return 발동장부.다시돌기글(f"{표식} 자기 점검 다시 돌기", 회, 줄들, 발동장부.갈래고리끝)


def 재무기준일찾기(조사폴더: str, 평가기준일: str, 가정경로: str | None = None, 회사: str | None = None) -> tuple[str | None, str]:
    """회차가 이미 적은 재무기준일. 낸다: (날짜 글 또는 None, 출처). 평가기준일이 이번과 다른 파일은 건너뛴다.
    정한 이름(`가정.json` · `설계도.json` · `진행판.json`) 다음에 회사 이름을 붙인 `가정_*.json` · `설계도_*.json`(예시 · 템플릿 · 스키마 뺌.
    빠른 가이드가 권하는 이름)을 본다. 회사를 주면 그 이름 붙은 파일은 회사가 같은 것만 읽는다."""
    import glob                                               # noqa: PLC0415
    T = _날(평가기준일)
    뿌 = os.path.dirname(os.path.abspath(조사폴더))
    후보 = []
    if 가정경로:
        후보.append((가정경로, "메타"))
    후보 += [(os.path.join(뿌, "가정.json"), "메타"), (os.path.join(뿌, "설계도.json"), "회사"), (os.path.join(뿌, "진행판.json"), "회사")]
    이름붙은 = set()
    for 머리, 칸 in (("가정_", "메타"), ("설계도_", "회사")):
        for p in sorted(glob.glob(os.path.join(뿌, 머리 + "*.json"))):
            if not re.search(r"_(예시|템플릿|스키마)", os.path.basename(p)):
                후보.append((p, 칸))
                이름붙은.add(os.path.abspath(p))
    본 = set()
    for p, 칸 in 후보:
        p = os.path.abspath(p)
        if p in 본 or not os.path.isfile(p):
            continue
        본.add(p)
        try:
            with io.open(p, encoding="utf-8-sig") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        m = d.get(칸) if isinstance(d, dict) else None
        if not isinstance(m, dict):
            continue
        if 회사 and p in 이름붙은 and not (_같은회사(str(회사), str(m.get("회사명") or "")) or str(회사) == str(m.get("종목코드") or "")):
            continue
        F = _날(m.get("재무기준일") or "")
        if not F:
            continue
        t = _날(m.get("평가기준일") or "")
        if t and T and t != T:
            continue
        return F.isoformat(), f"{os.path.basename(p)} 의 {칸}.재무기준일"
    return None, ""


def 막기(조사폴더, 회사, 평가기준일, 재무기준일=None, 과거시점사유="", 옛회차사유="") -> list[str]:
    """통과하면 알림 목록을 돌려주고, 아니면 조사관문막힘을 낸다."""
    막힘, 알림 = 점검(조사폴더, 회사, 평가기준일, 재무기준일, 과거시점사유, 옛회차사유=옛회차사유)
    if not 막힘 and str(옛회차사유 or "").strip():
        import 발동장부                                    # noqa: PLC0415
        if 발동장부.장부읽기(조사폴더, 발동장부.설정읽기()) is None:
            발동장부.옛회차기록(조사폴더, 옛회차사유)
    if 막힘:
        재개 = 재개안내(조사폴더, 막힘)
        raise 조사관문막힘(f"조사관문에서 막혔습니다 ({len(막힘)}건). 주당가치를 내지 않습니다.\n"
                     + "\n".join("  - " + x for x in 막힘)
                     + "\n다섯 갈래 조사(.claude/갈래/)를 서브에이전트로 먼저 끝내십시오. 본선이 갈래 산출을 대신 쓰지 않습니다. 조사 폴더: "
                     + os.path.abspath(조사폴더)
                     + "".join("\n  " + x for x in 재개))
    return 알림


_갈래머리 = re.compile(r"^(?:갈래 발동 )?(A2|A3|B1|B2|C1|C2|D)[\s:]")


def 재개안내(조사폴더: str, 막힘: list[str]) -> list[str]:
    """막힌 갈래마다 재개 횟수 한 줄(상한 `발동장부.다시돌기상한`). 횟수는 발동 장부가 센 그 갈래의 첫 막음 뒤 재발동 · 재개 수다(막음 뒤 모든 시도).
    장부가 없으면 관문 막힘마다 센다. 상한에 닿으면 더 재개하지 않고 이 막음으로 끝난다는 글과 시도한 것을 낸다. 새 점검이 아니다."""
    import 발동장부                                        # noqa: PLC0415  같은 스크립트 폴더
    갈래별 = {}
    for x in 막힘:
        m = _갈래머리.match(x)
        if m:
            갈래별.setdefault(m.group(1), []).append(x)
    낸 = []
    for g, 줄 in 갈래별.items():
        앞 = 발동장부.다시돌기줄(조사폴더, "갈래재개:" + g)       # 첫 막음의 시각 뒤 재발동 · 재개만 센다(막음 없던 발동은 다시 하기가 아니다)
        t0 = (앞[0].get("시각") if 앞 else None) or 발동장부._지금()
        시도 = 발동장부.갈래시도수(조사폴더, g, 이후=t0)         # 장부가 없으면 None: 관문 막힘마다 센다(장부가 있는 셈과 줄을 섞지 않는다)
        회, 줄들 = 발동장부.다시돌기적기(조사폴더, "갈래재개:" + g + ("" if 시도 is not None else ":장부없음"), " · ".join(줄)[:300], 시도)
        낸.append(발동장부.다시돌기글(f"{g} 갈래 재개(SendMessage) · 재발동", 회, 줄들, "이 막음(조사관문)으로 끝납니다"))
    return 낸


def main():
    ap = argparse.ArgumentParser(description="다섯 갈래 조사 결과 점검")
    ap.add_argument("--조사폴더", default="_raw")
    ap.add_argument("--회사", required=True)
    ap.add_argument("--평가기준일", required=True)
    ap.add_argument("--재무기준일", default=None, help="주지 않으면 가정 · 설계도 · 진행판에 적힌 재무기준일을 읽는다")
    ap.add_argument("--가정", default=None, help="재무기준일을 읽을 가정 파일(주지 않으면 조사 폴더 옆 가정.json)")
    ap.add_argument("--과거시점평가", default="", metavar="사유")
    ap.add_argument("--옛회차", default="", metavar="사유", help="발동 장부가 생기기 전의 회차. 발동 기록 없음을 알림으로 넘긴다")
    ap.add_argument("--갈래", default="", metavar="표식", help="갈래가 끝내기 전에 제 산출 꼴만 점검한다(A2 · A3 · B1 · B2 · C1 · C2 · D · E · F). 발동 장부는 보지 않는다")
    a = ap.parse_args()
    if not a.재무기준일:
        a.재무기준일, 출처 = 재무기준일찾기(a.조사폴더, a.평가기준일, a.가정, a.회사)
        if a.재무기준일:
            print(f"  재무기준일 {a.재무기준일} ({출처})")
        else:
            print("  안내: 재무기준일을 가정 · 설계도 · 진행판에서 찾지 못해 평가기준일과 같다고 봅니다. "
                  "재무제표 기준일이 평가기준일과 다른 회차면 가정 메타.재무기준일을 적거나 --재무기준일 YYYY-MM-DD 를 줍니다")
    if a.갈래:
        막힘, 알림 = 갈래점검(a.조사폴더, a.갈래, a.회사, a.평가기준일, a.재무기준일)
        for x in 막힘:
            print("  고칠 것: " + x)
        for x in 알림:
            print("  알림: " + x)
        print(f"{a.갈래} 산출 꼴 점검 " + (f"고칠 것 {len(막힘)}건. 고친 뒤 다시 돌립니다" if 막힘 else "통과"))
        if 막힘:
            print("  " + 자기점검안내(a.조사폴더, a.갈래, 막힘))
        sys.exit(1 if 막힘 else 0)
    try:
        알림 = 막기(a.조사폴더, a.회사, a.평가기준일, a.재무기준일, a.과거시점평가, a.옛회차)
    except 조사관문막힘 as e:
        print(e)
        sys.exit(1)
    print("조사관문 통과")
    for x in 알림:
        print("  알림: " + x)


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    main()
