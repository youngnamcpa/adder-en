# -*- coding: utf-8 -*-
"""판단모형: 규칙표(`판단규칙표.json`)의 카드를 가정 · 원천 · 도구 산출에 결정론으로 대어 값을 내고 장부에 적는다.

  python 스크립트/판단모형.py 가정.json            # 보기. 카드별 결과표를 찍고 아무것도 쓰지 않는다
  python 스크립트/판단모형.py 가정.json --적용     # 덮어쓰기 · 사람 값이 없는 칸만 가정에 쓰고 _raw/판단모형장부.json 을 쓴다
  python 스크립트/판단모형.py 가정.json --장부만   # 가정은 쓰지 않고 장부만 지금 가정 · 재료로 다시 잰다(적용전은 앞 장부에서 잇는다)
  python 스크립트/판단모형.py 가정.json --대사     # 공개 문구를 틀로 다시 짓고, 문구 속 숫자를 엔진 · 가정 값과 맞댄다
  python 스크립트/판단모형.py 가정.json --낼 표.json  # 보기 결과를 파일로도 낸다

판단값은 규칙표에만 있다. 이 파일은 규칙 이름에 붙은 셈법만 가진다(문턱 · 배율 · 선택지 기본은 규칙표에서 읽는다).
쓰는 칸
  카드의 `쓰기` 가 「가정칸」 인 카드만 쓴다. 가정 `판단모형.덮어쓰기.<번호>` 가 있으면 쓰지 않는다(덮어씀).
  칸의 근거 글이 사람 답(「사람 답」 · 「멈춤 답」 · `_raw/사람답/`)을 가리키면 그 칸은 쓰지 않는다(사람 값 우선). 둘 다 차이를 경보한다.
  쓰기는 고정점까지 되풀이한다(앞 카드가 쓴 값이 뒤 카드의 입력이 되므로). 장부는 마지막 바퀴(쓸 것이 없는 바퀴)에서 짓는다.
  한 판단 두 칸: 구조 선언이 두 구간을 같게 두라고 하면(`같음선언` — `구조.할인.영구WACC = 예측과같음`) 앞 구간 칸을 쓸 때 짝 구간 칸에도
  같은 값을 쓴다. 규칙 값이면 짝 칸도 맡은 칸이 되고, 덮어쓰기 · 사람 값이면 앞 칸의 사람 값을 짝 칸에 옮긴다. 「따로」 면 앞 칸만 쓴다.
  βU 현금보정 표식: J21 은 `구조.할인.베타현금보정` 칸을 쓰지 않는다. βU 를 쓰면 βU 표 재료의 그 경로 `현금보정`(후 · 전)을 근거 10 의
  지금 값 글에 기계 표식(`[현금보정: 후]`)으로 단다. 표식의 뜻은 엔진 `구조.현금보정판정` 이 βU 의 출처로 그때그때 정한다(규칙이 쓴 βU 면
  이 기계 표식, 사람 · 설계도가 정한 βU 면 적힌 칸). 그래서 사람이 뒤에 βU 를 정해도 규칙 표식이 남지 않고 실행 순서와 무관하다.
장부(`판단모형장부/1`) 줄 하나
  규칙 · 규칙표판 · 규칙표해시 · 도구판 · 입력(규칙이 읽은 키와 값 · `_raw` 파일 해시) · 입력해시 · 결과(판정 · 값 · 맡은칸) · 적용 ·
  사람칸 · 차이 · 문구값 · 문구 · 근거강도 · 시각.
모형 닫힘 확인(`다시재기`) 은 읽을 때마다 다시 잰다. 규칙표 판 · 해시가 키트 사본 밖 배포 지문(adder 플러그인 뿌리의 `배포지문.json`.
  찾는 순서는 `배포지문` 함수 설명)과 같고, 장부의 규칙표 · 도구 해시가 지금 파일과 같고,
  지금 재료로 다시 모은 입력해시가 같고, 규칙을 다시 돌린 결과가 장부 결과 · 가정 칸 값과 같아야 한다(상대오차 1e-9). 덮어쓴 칸 · 사람 값
  칸 · 재료 없음 · 확인 불가 멈춤 결과는 모형 닫힘이 아니다. `닫힘판정.py` 가 부른다.
재료 지문: 카드 `재료지문` 의 _raw 파일은 발동장부의 갈래 종료 지문과 같을 때만 입력으로 받는다(꾸민 재료로 모형 닫힘을 세우는 길을 막는다).
  J21 은 C2 요약이 없으면 C2 조립기 산출 `_raw/peers/βU_*.json` 을 같은 지문 규칙으로 받는다(발동장부설정 「덧지문」 이 C2 종료 때 지문을 남긴다).
사람 값: 근거 글의 사람 답 표시 · 멈춤기록 사람 답 대상 · 넘긴 몫 장부의 사람 사유 · 사람근거 · 카드에 닿는 검토 의견의 사람 닫힘을 모두 본다.
  규칙이 칸을 쓰면 그 줄의 근거 글도 규칙 문구로 바꾼다(근거와 값이 어긋나지 않게).
해자 · 사이클(Q3 · Q4): 가정 `판단모형.사람답.해자 · 사이클` = {"답", "근거": "_raw/사람답/<파일>"}. 칸이 있을 때만 M-목표마진이 목표 영업이익률
  경로를 셈한다(칸이 없으면 보이기만 · 옛 동작). 이 판의 카드 쓰기는 권장만이다. 답은 사람 답 파일로만 받고 파일 해시를 입력에 적는다.
투자자 모드(가정 `메타.모드`): `갈래찾기` 가 넘긴 몫 줄 · 경보를 카드나 네 질문으로 보내고(카드 닿는칸 · 닿는검토, 다음 규칙표
  `투자자.문항갈래`), `투자자판정` 이 모형 · 정하지 못함 · 멈춤 · 사람 값 · 확인 실패 · 카드 없음으로 가른다. `--멈춤문항` 이 네 질문을 찍는다.
「ADDER 가 정한 것」(`정한것요약` · `--정한것`): 장부 줄마다 누가 정했나와 값 영향. `--적용` 이 줄마다 `적용전`(규칙을 대기 전 값)을 남기고
  값 영향은 그 카드의 칸만 적용전으로 돌린 엔진 기준 주당가치와 지금 값의 차다. 레터 부록 E · 투자자 듀엣 · 워크북 18번이 같은 함수를 부른다.
  문구 · 문구값 · 판정 · 경보는 장부 글이 아니라 지금 가정으로 규칙을 다시 돌린 것이다(엔진 결과가 든 글이 장부를 쓴 때의 값에 머물지 않게.
  레터 게이트 ⑦ 이 같은 함수로 다시 풀어 레터 글과 맞댄다).
`--장부만`: 사슬의 「판단장부」 단계가 다시맞춤 · 넣기 · 신호 · 모순앞 뒤에 부른다. 판단모형 적용(B2 차례 맨 앞) 뒤에 가정과 재료가 바뀌어도
  장부의 입력해시 · 결과 · 문구가 최종 가정과 같게 한다. 이 가정의 장부가 없으면 쓰지 않는다.
도구판은 이 파일과 규칙이 셈을 빌리는 정상화.py · 엔진/민감도.py · 닫힘판정.py 의 해시다.
`--대사` 는 (1) 장부 문구를 규칙표 틀과 장부 문구값으로 다시 지어 글자 그대로 같은지 (2) 문구 속 숫자가 카드 `대사` 원천(엔진 결과 · 가정)과
  표시 자릿수 안에서 같은지 본다. 레터 · 듀엣 · 워크북에 실린 문구 대조는 이 판에 없다.
한계: 로컬 파일은 모두 꾸밀 수 있다. 마지막 확인은 부록 E 의 규칙표 해시를 공개 배포 지문(저장소 배포 판 기록)과 사람이 대조하는 것이다.
종료 코드: 0 통과 · 1 대사 어긋남 · 2 입력 오류
"""
import argparse
import contextlib
import copy
import datetime
import glob
import hashlib
import io
import json
import math
import os
import re
import statistics
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류                # noqa: E402

규칙표경로 = os.path.join(여기, "판단규칙표.json")
경보문턱경로 = os.path.join(여기, "판단경보문턱.json")
장부이름 = "판단모형장부.json"
장부형식 = "판단모형장부/1"
배포지문이름 = "배포지문.json"
시나리오들 = ("비관", "기준", "낙관")
허용 = 1e-9
_사람말 = re.compile(r"사람 답|멈춤 답|사람답/")


# ── 해시 · 경로 ──────────────────────────────────────────

def 정규해시(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)
                          .encode("utf-8")).hexdigest()[:16]


def 규칙표읽기(경로=None):
    p = 경로 or 규칙표경로
    표 = json.load(io.open(p, encoding="utf-8"))
    return 표, 정규해시(표)


도구파일 = ("판단모형.py", "정상화.py", os.path.join("엔진", "민감도.py"), "닫힘판정.py")   # 규칙이 셈을 빌리는 파일. 하나라도 바뀌면 모형 닫힘이 깨진다


def 도구해시():
    h = hashlib.sha256()
    for 이름 in 도구파일:
        with io.open(os.path.join(여기, 이름), "rb") as f:
            h.update(이름.encode("utf-8") + b"\0" + f.read().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


명시배포지문 = None   # 개발 · 회귀 전용. `--배포지문 <경로>` 로만 선다(협업/회귀.py 가 준다)


def 명시받기(경로):
    """다른 도구(레터 · 레터게이트 · 넘긴몫 · 회차실행)가 받은 `--배포지문` 을 이 모듈에 넘긴다(같은 프로세스의 모형 닫힘 · ㉒ 가 쓴다)."""
    global 명시배포지문
    if 경로:
        명시배포지문 = 경로


def 설치기록곳들():
    """Claude Code 의 플러그인 설치 기록 파일 후보. CLAUDE_CONFIG_DIR 이 있으면 그 아래, 없으면 ~/.claude 아래의
    plugins/installed_plugins.json · 옛 plugins/installed_plugins_v2.json."""
    뿌리 = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return [os.path.join(뿌리, "plugins", n) for n in ("installed_plugins.json", "installed_plugins_v2.json")]


def _설치항목들(d):
    """설치 기록에서 (키, 항목) 을 꺼낸다. 최상위 꼴을 모를 때도 방어적으로 읽는다.
    꼴: {"plugins": {"adder@마켓": [항목 …] 또는 항목}} · {"adder@마켓": …} · [항목(키는 name · plugin · id)]. 항목 칸 installPath · lastUpdated · version · scope."""
    낸 = []
    if isinstance(d, dict) and isinstance(d.get("plugins"), (dict, list)):
        d = d["plugins"]
    if isinstance(d, dict):
        for 키, v in d.items():
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, dict):
                    낸.append(("%s" % 키, x))
    elif isinstance(d, list):
        for x in d:
            if isinstance(x, dict):
                낸.append(("%s" % (x.get("plugin") or x.get("name") or x.get("id") or ""), x))
    return 낸


def 설치뿌리():
    """설치 기록에 적힌 adder 플러그인 설치 경로 하나(키 `adder@<마켓>`). 여럿이면 lastUpdated · version 이 가장 늦은 것. 돌려줌: (경로 · None, 까닭)."""
    판들, 본 = [], []
    for p in 설치기록곳들():
        try:
            d = json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        본.append(p)
        for 키, x in _설치항목들(d):
            if 키.split("@")[0] != "adder" or not isinstance(x.get("installPath"), str):
                continue
            판들.append(("%s" % (x.get("lastUpdated") or x.get("installedAt") or ""), "%s" % (x.get("version") or ""), x["installPath"]))
    if not 본:
        return None, "설치 기록 %s 이 없다" % " · ".join(설치기록곳들())
    if not 판들:
        return None, "설치 기록에 adder 가 없다"
    return sorted(판들)[-1][2], "설치 기록"


찾는스크립트곳 = None   # 시험 전용. 스크립트 자리를 바꿔 본다(없으면 이 파일의 자리)


def _adder뿌리(뿌리):
    """뿌리가 adder 플러그인 뿌리(`.claude-plugin/plugin.json` 의 name 이 adder)이고 `배포지문.json` 이 있는가."""
    return bool(뿌리) and _플러그인이름판(뿌리)[0] == "adder" and os.path.isfile(os.path.join(뿌리, 배포지문이름))


def 배포뿌리(스크립트곳=None):
    """명시 인자가 없을 때 adder 플러그인 뿌리를 찾는다. 돌려줌: (뿌리 · None, 갈래, 본 자리 목록).
    순서 (1) 플러그인 뿌리 환경변수 CLAUDE_PLUGIN_ROOT (2) 스크립트 자리: 키트가 펴진 사본이 아니면(키트에 `키트펴기.json` 없음) 키트의 부모
    (설치본 · `--plugin-dir`) (3) 평가 폴더 사본: 펴진 사본이면 `키트펴기.json` 「원본」(펴 온 플러그인 키트)의 부모 (4) Claude Code 설치 기록.
    (2) 와 (3) 은 함께 서지 않는다. 펴진 사본의 부모 폴더는 보지 않는다."""
    키트곳 = os.path.dirname(os.path.abspath(스크립트곳 or 찾는스크립트곳 or 여기))
    본 = []
    v = os.environ.get("CLAUDE_PLUGIN_ROOT")
    if v:
        본.append("플러그인 뿌리 환경변수")
        if _adder뿌리(v):
            return os.path.abspath(v), "플러그인 뿌리 환경변수", 본
    펴기기록 = os.path.join(키트곳, "키트펴기.json")
    if not os.path.isfile(펴기기록):
        본.append("스크립트 자리")
        if _adder뿌리(os.path.dirname(키트곳)):
            return os.path.dirname(키트곳), "스크립트 자리", 본
    else:
        본.append("평가 폴더 사본(키트펴기 원본)")
        try:
            원 = json.load(io.open(펴기기록, encoding="utf-8")).get("원본")
        except (OSError, ValueError, AttributeError):
            원 = None
        if isinstance(원, str) and _adder뿌리(os.path.dirname(os.path.abspath(원))):
            return os.path.dirname(os.path.abspath(원)), "평가 폴더 사본", 본
    뿌리, 까닭 = 설치뿌리()
    본.append("설치 기록")
    if 뿌리:
        return 뿌리, "설치 기록", 본
    본[-1] = "설치 기록(%s)" % 까닭
    return None, None, 본


def 배포지문(회차=None):
    """키트 사본 밖 배포 지문. 돌려줌: (지문 dict · None, 출처 글, 표시 글).
    찾는 순서. (가) 명시 인자 `--배포지문 <경로>`(개발 · 회귀) (나) 그 밖은 `배포뿌리` 가 찾은 adder 플러그인 뿌리의 `배포지문.json`
    (플러그인 뿌리 환경변수 · 스크립트 자리 · 평가 폴더 사본의 원본 · 설치 기록 차례).
    회차 폴더 안의 파일은 받지 않는다. 한계: 로컬 파일은 모두 꾸밀 수 있다. 마지막 확인은 부록 E 의 규칙표 해시를 공개 배포 지문과 사람이 대조하는 것이다."""
    if 명시배포지문:
        q, 갈래, 표시 = os.path.abspath(명시배포지문), "명시 인자", "명시 인자"
    else:
        뿌리, 갈래, 본 = 배포뿌리()
        if not 뿌리:
            return None, ("배포 지문 확인 못 함(본 자리: %s). 플러그인을 설치(/plugin install adder)하거나 /adder:키트갱신 으로 키트를 새 판으로 편 뒤 "
                          "판단모형.py --적용 을 다시 돌린다" % " · ".join(본)), None
        q = os.path.join(뿌리, 배포지문이름)
        _, 판 = _플러그인이름판(뿌리)
        표시 = "%s · adder %s" % ("설치 기록" if 갈래 == "설치 기록" else "플러그인 뿌리", 판 or "판 모름")
    회 = os.path.realpath(회차) if 회차 else None
    rq = os.path.realpath(q)
    if 회 and rq.startswith(회 + os.sep):
        return None, "배포 지문 확인 못 함(%s 가 회차 안이다)" % 갈래, None
    try:
        d = json.load(io.open(q, encoding="utf-8"))
    except (OSError, ValueError):
        return None, ("배포 지문 확인 못 함(%s 의 %s 를 못 읽었다). /adder:키트갱신 · 플러그인 갱신 뒤 다시 돌린다" % (갈래, 배포지문이름)), None
    if not (isinstance(d, dict) and isinstance(d.get("판단규칙표"), dict)):
        return None, "배포 지문 확인 못 함(%s 의 꼴이 다르다)" % 갈래, None
    return d, "%s(%s)" % (갈래, q), 표시


def _플러그인이름판(뿌리):
    try:
        d = json.load(io.open(os.path.join(뿌리, ".claude-plugin", "plugin.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None, None
    return (d.get("name"), d.get("version")) if isinstance(d, dict) else (None, None)


def 규칙표배포확인(표, 표해시, 회차=None):
    """지금 규칙표 판 · 해시가 배포 지문과 같은가. 돌려줌: (참거짓, 까닭)."""
    d, 출처, _ = 배포지문(회차)
    if not d:
        return False, 출처
    기 = d["판단규칙표"]
    if 기.get("판") != 표.get("판") or 기.get("해시") != 표해시:
        return False, "규칙표 판 %s · 해시 %s 가 배포 지문 판 %s · 해시 %s 와 다르다(%s)" % (
            표.get("판"), 표해시, 기.get("판"), 기.get("해시"), 출처)
    return True, 출처


def 규칙표문장(판, 해시, 같음, 회차=None):
    """레터 부록 E 에 싣고 레터 게이트 ㉒ 가 찾는 문장. 지문을 찾은 길(명시 인자 · 설치 기록과 플러그인 판)을 함께 싣는다. 로컬 경로는 싣지 않는다."""
    표시 = 배포지문(회차)[2] or "확인 못 함"
    return "판단 규칙표 판 %s · 확인 번호 %s이고, 공개된 배포 기록(%s)과 %s." % (판, 해시[:12], 표시, "같습니다" if 같음 else "다릅니다")   # 쉬운 말


def 한계문장(판):
    """부록 E 의 한계 문장과 사람이 대조할 공개 위치."""
    try:
        저장소 = json.load(io.open(os.path.join(os.path.dirname(여기), "버전.json"), encoding="utf-8")).get("저장소") or "확인 불가"
    except (OSError, ValueError):
        저장소 = "확인 불가"
    return ("내 컴퓨터의 파일은 누구든 고칠 수 있습니다. 마지막 확인은 위 규칙표 확인 번호를 공개된 배포 기록과 사람이 견주어 보는 것입니다. "
            "견줄 곳은 깃허브 %s 저장소의 배포 기록(규칙표 판 %s 이 실린 판의 adder/배포지문.json)입니다." % (저장소, 판))


def 파일해시(p):
    try:
        with io.open(p, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:16]
    except OSError:
        return None


class _없음:
    def __repr__(self):
        return "없음"


없음 = _없음()


def 얻기(d, 자리):
    for k in 자리:
        if isinstance(d, dict) and k in d:
            d = d[k]
        else:
            return 없음
    return d


def 놓기(d, 자리, v):
    for k in 자리[:-1]:
        d = d.setdefault(k, {})
    d[자리[-1]] = v


# 한 판단을 두 칸에 같이 쓰는 구조 선언(종류 전체). (선언 칸, 같다는 값, 선언이 없을 때의 값(엔진 구조 기본), 앞 구간, 짝 구간).
# 선언 값이 「같다는 값」 이면 앞 구간의 칸을 쓸 때 짝 구간의 같은 이름 칸에도 같은 값을 쓴다(엔진 `구조확인` 이 두 구간이 같기를 요구한다)
같음선언 = ((("구조", "할인", "영구WACC"), "예측과같음", "예측과같음", ("WACC", "예측기간"), ("WACC", "영구기간")),)


def 짝칸(가정, 자리):
    """앞 구간 칸 자리 → 같은 값을 받아야 할 짝 칸 자리 목록. 선언이 「따로」 거나 짝 구간 블록이 없으면 빈 목록."""
    자리 = list(자리)
    낸 = []
    for 선언, 같음값, 기본값, 앞, 짝 in 같음선언:
        if len(자리) != len(앞) + 1 or tuple(자리[:len(앞)]) != 앞:
            continue
        값 = 얻기(가정, 선언)
        if (기본값 if 값 is 없음 or 값 in (None, "") else 값) != 같음값:
            continue
        if isinstance(얻기(가정, 짝), dict):
            낸.append(list(짝) + [자리[-1]])
    return 낸


def 수(x):
    if isinstance(x, bool) or x is None or x is 없음:
        return None
    if isinstance(x, (int, float)):
        return float(x) if math.isfinite(x) else None
    return None


def 같은가(a, b):
    """규칙 결과 · 가정 칸 비교. 숫자는 상대오차 1e-9, 나머지는 그대로."""
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(같은가(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(같은가(x, y) for x, y in zip(a, b))
    na, nb = 수(a), 수(b)
    if na is not None and nb is not None:
        return math.isclose(na, nb, rel_tol=허용, abs_tol=1e-12)
    if a is 없음 or b is 없음:
        return a is b
    return a == b


# ── 문구 ────────────────────────────────────────────────

_자리표 = re.compile(r"\{([^{}:]+):([^{}]+)\}")


def 꼴(v, 형):
    if 형 == "글":                                     # 글 자리는 화면말로(「추세B」 · 「현행」 같은 내부 값은 문구값에 그대로 남는다)
        return "확인 불가" if v is None or v is 없음 else _화면값("%s" % v)
    n = 수(v)
    if n is None:
        return "확인 불가"
    if 형 in ("증감1", "증감2"):                         # 증가율을 일상어로(괄호 음수 대신 「3.0% 줄어듦」)
        t = "%.*f%%" % (int(형[2]), abs(n) * 100)
        if t.strip("0.%") == "":
            return "%s 그대로" % t
        return "%s %s" % (t, "줄어듦" if n < 0 else "늘어남")
    if 형 in ("%1", "%2"):
        t = "%.*f%%" % (int(형[1]), abs(n) * 100)
    elif 형 in ("f1", "f2", "f3"):
        t = "%.*f" % (int(형[1]), abs(n))
    elif 형 == "n0":
        t = "{:,.0f}".format(abs(n))
    elif 형 == "정수":
        t = "%d" % int(round(abs(n)))
    else:
        raise ValueError("모르는 꼴 %s" % 형)
    음 = n < 0 and t.strip("0.,%") != ""
    return "(%s)" % t if 음 else t


def _화면값(t):
    """공개 문구의 글 자리를 사용자 화면 말로(`용어.화면값`). 용어표를 못 읽으면 그대로."""
    try:
        import 용어                                    # noqa: PLC0415
        return 용어.화면값(t)
    except Exception:                                  # noqa: BLE001
        return t


def 문구짓기(틀, 값들):
    return _자리표.sub(lambda m: 꼴((값들 or {}).get(m.group(1)), m.group(2)), 틀)


def 문구조각(틀):
    """틀을 [(앞 글, 자리 이름 · None, 꼴 · None)] 로 가른다(듀엣이 숫자를 장부 키로 찍을 때 쓴다). 다시 이으면 문구짓기와 같다."""
    낸, 끝 = [], 0
    for m in _자리표.finditer(틀):
        낸.append((틀[끝:m.start()], m.group(1), m.group(2)))
        끝 = m.end()
    낸.append((틀[끝:], None, None))
    return 낸


def 문구풀기(틀, 문구):
    """문구에서 자리표마다 실린 글을 되찾는다. 돌려줌: {이름: 글} · 꼴이 틀과 안 맞으면 None."""
    조각, 이름들, 끝 = [], [], 0
    for m in _자리표.finditer(틀):
        조각.append(re.escape(틀[끝:m.start()]))
        조각.append("(.*?)")
        이름들.append(m.group(1))
        끝 = m.end()
    조각.append(re.escape(틀[끝:]))
    m = re.fullmatch("".join(조각), 문구, re.S)
    return dict(zip(이름들, m.groups())) if m else None


# ── 맥락: 가정 · 엔진 · _raw 를 읽고 읽은 것을 입력으로 적는다 ──

def _엔진모듈():
    import dcf엔진                                    # noqa: PLC0415
    return dcf엔진


def _보정():
    import 기저율보정                                  # noqa: PLC0415
    return 기저율보정


class 맥락:
    def __init__(self, 가정, 가정경로, 표=None, 표해시=None):
        self.가정 = 가정
        self.가정경로 = os.path.abspath(가정경로)
        self.회차 = os.path.dirname(self.가정경로)
        self.raw = os.path.join(self.회차, "_raw")
        if 표 is None:
            표, 표해시 = 규칙표읽기()
        self.표, self.표해시 = 표, 표해시 or 정규해시(표)
        self._엔진 = {}

    def 엔진(self, 가정=None):
        """돌려줌: (세 시나리오 결과 · None, 오류 글). 가정 값이 같으면 다시 셈하지 않는다. `가정` 을 주면 그 사본으로 셈한다."""
        원 = self.가정 if 가정 is None else 가정
        k = 정규해시(원)
        if k not in self._엔진:
            e = _엔진모듈()
            g = copy.deepcopy(원)
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    e.검증하고죽기(g, 경보출력=False)
                    전부 = e.세시나리오(g)
                self._엔진[k] = (전부, "")
            except Exception as x:                       # noqa: BLE001
                self._엔진[k] = (None, "%s: %s" % (type(x).__name__, ("%s" % x).split("\n")[0][:160]))
        return self._엔진[k]

    def 비우기(self):
        self._엔진 = {}

    def 열(self):
        """엔진 기간 축. 돌려줌: {"자리", "속성", "열"} · 엔진이 안 돌면 None."""
        전부, _ = self.엔진()
        if not 전부:
            return None
        return 전부["기준"]["기간"]

    def 원천값(self, 원천):
        """`대사` 원천 글의 값(기록하지 않는다). 「엔진:<시나리오>:<경로…>」 · 「가정:<경로…>」. 엔진이 안 돌면 (None, "엔진")."""
        종, _, 나머지 = 원천.partition(":")
        if 종 == "가정":
            v = 얻기(self.가정, 나머지.split(":"))
            return (None if v is 없음 else v), ""
        if 종 == "엔진":
            전부, 오류 = self.엔진()
            if not 전부:
                return None, "엔진"
            시, _, 길 = 나머지.partition(":")
            return 엔진값(전부[시], 길.split(":")), ""
        if 종 == "매출성장":                              # 「매출성장:<시나리오>:<a>:<b>」 연간 축 a 번째 해에서 b 번째 해까지 매출 연평균(0 = 앞 회계연도 · 끝)
            전부, 오류 = self.엔진()
            if not 전부:
                return None, "엔진"
            시, a, b = 나머지.split(":")
            return _보정().성장(전부[시], a, b), ""
        raise ValueError("모르는 원천 %s" % 원천)


def 엔진값(결과, 자리):
    """엔진 한 시나리오 결과에서 값 하나. 마지막 조각이 첫예측 · 끝예측 · 합예측 · 기준일이면 열 줄에서 고른다."""
    자 = 결과["기간"]["자리"]
    속성 = 결과["기간"]["속성"]
    끝 = 자리[-1]
    if 끝 in ("첫예측", "끝예측", "합예측", "기준일"):
        줄 = 얻기(결과, 자리[:-1])
        if not isinstance(줄, dict):
            return None
        if 끝 == "합예측":
            값들 = [수(줄.get(c)) for c, a in 속성.items() if a.get("구분") == "예측"]
            return sum(x for x in 값들 if x is not None) if any(x is not None for x in 값들) else None
        c = {"첫예측": 자.get("예측.첫"), "끝예측": 자.get("예측.끝"), "기준일": 자.get("기준일")}[끝]
        v = 줄.get(c) if c else None
        return None if v is 없음 else v
    v = 얻기(결과, 자리)
    return None if v is 없음 else v


class 기록:
    """규칙 하나가 읽은 것. 입력해시가 이것으로 선다."""

    def __init__(self, 맥):
        self.맥 = 맥
        self.입력 = {}

    def 가(self, *자리):
        v = 얻기(self.맥.가정, 자리)
        v = None if v is 없음 else copy.deepcopy(v)
        self.입력["가정:" + ":".join(자리)] = v
        return v

    def 엔(self, 시, *자리):
        전부, 오류 = self.맥.엔진()
        if not 전부:
            self.입력["엔진"] = "못 돎(%s)" % 오류
            return None
        v = 엔진값(전부[시], list(자리))
        self.입력["엔진:%s:%s" % (시, ":".join(자리))] = v
        return v

    def 엔진됨(self):
        전부, 오류 = self.맥.엔진()
        self.입력["엔진"] = "돎" if 전부 else "못 돎(%s)" % 오류
        return 전부 is not None

    def 열(self):
        e = self.맥.열()
        if e is None:
            return None
        self.입력["엔진:기간자리"] = e["자리"]
        return e

    def 원(self, 이름, 지문검사=False):
        p = os.path.join(self.맥.raw, 이름)
        h = 파일해시(p)
        self.입력["원료:" + 이름] = h or "없음"
        if not h:
            return None
        if 지문검사:
            됨, 까닭 = 재료인정(self.맥.raw, 이름)
            self.입력["원료인정:" + 이름] = 까닭
            if not 됨:
                return None
        try:
            return json.load(io.open(p, encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def 무늬(self, 무늬):
        낸 = sorted(os.path.relpath(p, self.맥.raw) for p in glob.glob(os.path.join(self.맥.raw, 무늬)))
        self.입력["원료무늬:" + 무늬] = 낸
        return 낸

    def 값(self, 이름, v):
        self.입력["셈:" + 이름] = v
        return v


def 재료인정(raw, 이름):
    """갈래 산출 재료가 발동장부의 갈래 종료 지문(또는 갈래 에이전트가 남긴 변경 지문)과 같은가. 돌려줌: (참거짓, 까닭).
    장부가 없거나 사슬 · 사본이 어긋나면 받지 않는다."""
    try:
        import 발동장부 as _발                               # noqa: PLC0415
        설정 = _발.설정읽기()
        줄들 = _발.장부읽기(raw, 설정)
        if 줄들 is None:
            return False, "발동장부 없음"
        막 = _발.무결성(raw, 설정)
        if 막:
            return False, "발동장부 무결성: %s" % 막[0]
        현 = _발.지문(os.path.join(raw, 이름))
    except Exception as e:                                   # noqa: BLE001
        return False, "발동장부를 못 읽었다(%s)" % type(e).__name__
    for x in 줄들:
        if x.get("사건") == "종료" and ((x.get("산출지문") or {}).get(이름) or {}).get("지문") == 현:
            return True, "갈래 종료 지문과 같음"
        if x.get("사건") == "변경" and x.get("에이전트") and ((x.get("바뀜") or {}).get(이름) or {}).get("지문") == 현:
            return True, "갈래 에이전트 변경 지문과 같음"
    return False, "발동장부에 이 내용의 갈래 지문이 없다"


# ── 규칙 셈 도우미 ───────────────────────────────────────

def _선택(맥, 카드):
    s = 카드.get("선택지")
    if not s:
        return None
    고름 = 얻기(맥.가정, ("판단모형", "선택", "%s.%s" % (카드["번호"], s["키"])))
    return 고름 if 고름 in s["값들"] else s["기본"]


def _실적FY(입):
    e = 입.열()
    if not e:
        return []
    return [c for c in e["열"] if e["속성"][c].get("종류") == "FY실적"]


def _예측열(입, 영구=False):
    e = 입.열()
    if not e:
        return []
    return [c for c, a in e["속성"].items() if a.get("구분") == "예측" or (영구 and a.get("구분") == "영구기간")]


def _줄칸(맥, 줄, 시나리오=None, 열=None):
    """가정 열별 줄의 칸 자리들. 있는 키에만 쓴다(열 · 줄을 새로 만들지 않는다). 공통 줄은 세 시나리오 모두일 때만."""
    원 = 얻기(맥.가정, ("가정", 줄))
    if not isinstance(원, dict):
        return []
    시 = list(시나리오 or 시나리오들)
    낸 = []
    if "공통" in 원:
        if set(시) != set(시나리오들):
            return []
        묶 = [("공통", 원["공통"])]
    else:
        묶 = [(s, 원[s]) for s in 시 if isinstance(원.get(s), dict)]
    for s, 칸 in 묶:
        for c in (칸 if isinstance(칸, dict) else {}):
            if 열 is None or c in 열:
                낸.append(["가정", 줄, s, c])
    return 낸


def _시점칸(맥, 번):
    원 = 얻기(맥.가정, ("시점가정", 번))
    if 원 is 없음:
        return []
    if isinstance(원, dict):
        return [["시점가정", 번, s] for s in 시나리오들 if s in 원]
    return [["시점가정", 번]]


def _첫값(맥, 줄, 열=None):
    원 = 얻기(맥.가정, ("가정", 줄))
    if not isinstance(원, dict):
        return None
    칸 = 원.get("공통") if "공통" in 원 else 원.get("기준")
    if not isinstance(칸, dict):
        return None
    if 열 and 열 in 칸:
        return 칸[열]
    for c, v in 칸.items():
        if c != "TV":
            return v
    return None


def _중앙(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def _결과(판정, 값=None, 쓸칸=None, 경보=None, 문구값=None, 멈춤=False, 칸=None, 자료없음=None):
    """멈춤 = 참이면 재료가 없거나 확인 불가 멈춤인 결과다. 모형 닫힘이 서지 않는다.
    칸 = 규칙이 값을 내지 못해도 이 카드가 맡는 가정 칸 자리(덮어쓰기 · 사람 답이 가는 칸). 구조 선언의 짝 칸 맞추기만 읽는다.
    자료없음 = 멈춤 가운데 구할 수 없는 자료 때문에 멈춘 것(`자료없음멈춤` 부류)의 독자 글: 무엇을 못 구했고 그래서 어떤 값을 그대로 두었나.
    투자자 모드는 이 멈춤으로 막지 않고 「ADDER 가 정하지 못한 것」 에 이 글을 싣는다(`투자자판정`). 값 · 사람 판단이 빠진 멈춤은 비워 둔다"""
    낸 = {"판정": 판정, "값": 값 or {}, "쓸칸": 쓸칸 or [], "경보": 경보 or [], "문구값": 문구값 or {}, "멈춤": 멈춤, "칸": 칸 or []}
    if 멈춤 and 자료없음:
        낸["자료없음"] = 자료없음
    return 낸


def _딱지확인(근거, 딱지들):
    첫 = ("%s" % (근거[0] if isinstance(근거, list) and 근거 else (근거 or ""))).strip()
    return any(첫.startswith(d) for d in 딱지들)


# ── 규칙들(결정규칙 이름과 셈법) ─────────────────────────

def _추세B읽기(맥, 입):
    """J29 · J03-R 이 같이 쓰는 최근 세 분기 흐름(추세 B). `기저율보정._추세B` 한 곳에서 센다:
    관측.근거리추세.추세B 가 있으면 그 값, 없으면 자체검사 근거리추세(누계 열 · companyfacts). 돌려줌: (값, 출처)."""
    입.가("관측", "근거리추세")
    tB, 출 = _보정()._추세B(맥.가정, 맥.가정경로)
    tB = 수(tB)
    입.값("추세B원천", [tB, 출])
    return tB, 출


잔고사람몫 = "옮길 칸이 없음. 사람이 볼 것: 받아 둔 주문을 더 빨리 매출로 바꾸는 것인가, 새 주문이 느는 것인가"


def _을를(말):
    """말 뒤 목적격 조사(을 · 를). 키트의 조사 함수(`레터.조사`: 한글 받침 · 숫자 읽는 소리 · 영문 음가 · 용어표 받침)를 쓴다."""
    try:
        import 레터                                    # noqa: PLC0415
        return 레터.조사(말, "을", "를")
    except Exception:                                  # noqa: BLE001
        끝 = ("%s" % 말).rstrip()[-1:]
        return "를" if ("가" <= 끝 <= "힣" and (ord(끝) - 0xAC00) % 28 == 0) else "을"


def 옮김경보(무엇, 오류, 볼해="첫 해"):
    """권장 값을 가정에 옮기지 못했을 때 독자에게 닿는 경보 한 줄(합쇼체 · 쉬운 말 점검을 지나는 말). 내부 까닭 글은 값.못옮긴까닭 에만 둔다.
    무엇 = 「첫 해 매출 하한」(J29) · 「첫 두 해 매출 근거」(J03-R). 볼해 = 사람이 확인할 해(「첫 해」 · 「첫 두 해」). 조사는 받침에 맞춘다."""
    대상 = 무엇 + _을를(무엇)
    if 오류 == 잔고사람몫:
        return ("이 회사는 받아 둔 주문을 줄여 가며 매출을 냅니다. 그래서 규칙이 %s 가정에 옮기지 않았습니다. "
                "직접 확인할 것: 받아 둔 주문을 더 빨리 매출로 바꾸는 것인지, 새 주문이 느는 것인지 봅니다." % 대상)
    return ("규칙이 %s 가정에 옮기지 못했습니다. 매출 짜임이 규칙이 고칠 수 있는 꼴이 아니거나 고친 값으로 평가 모형이 서지 않았습니다. "
            "직접 확인할 것: %s 매출이 얼마나 늘지 봅니다." % (대상, 볼해))


잔고사람몫경보 = 옮김경보("첫 해 매출 하한", 잔고사람몫)


def _첫두해칸(맥, 목):
    """첫 두 해 증가율 목표 {t: g}(t = 연간 예측 해 차례, 1 = 첫 연간 예측 해)에 닿는 가정 칸. 가정 파일은 쓰지 않는다.
    매출 구분 줄에 해마다 배율을 곱한다(`기저율보정.배선` 과 같은 셈. 기준 시나리오로 찾고 세 시나리오에 같이 쓴다).
    받아 둔 주문을 줄여 가며 매출을 내는 구분(판매량산정 저량 · 판매량꼴 유량)이 있으면 칸을 내지 않는다(사람 몫):
    그 해 매출만 옮기는 칸은 소진율뿐인데, 소진율을 올리면 잔고를 앞당겨 빼서 둘째 해부터 매출과 주당가치가 내려간다.
    첫 해 하한의 뜻(너무 느린 첫 해를 올림)과 반대로 가므로 규칙이 정하지 않는다.
    능력 · 저량 구분도 배선이 옮기지 않는다(Q2-보정과 같음).
    돌려줌: (쓸칸 [[자리, 값]] · 값이 바뀌는 칸만, 달성 {t: 증가율}, 못 옮긴 까닭 글)."""
    for x in ((맥.가정.get("구조") or {}).get("매출구분") or []):
        if isinstance(x, dict) and x.get("경로") == "수준" and x.get("판매량산정") == "저량" and (x.get("판매량꼴") or "유량") == "유량":
            return [], {}, 잔고사람몫
    g, 칸, 달, _, 오류 = _보정().배선(맥.가정, 목, _엔진부름(맥))
    if g is None:
        return [], 달, 오류
    return [[자리, v] for 자리, v in 칸 if not 같은가(v, 얻기(맥.가정, 자리))], 달, ""


def 규칙_근거리진입(맥, 카, 입):
    문 = 카["문턱"]
    tB, tB출 = _추세B읽기(맥, 입)
    입.가("구조", "매출구분")
    g1 = None
    e = 입.열()
    if e:
        줄 = 입.엔("기준", "4.Sales", "54") or {}
        해 = {}
        for c, a in e["속성"].items():
            if a.get("구분") == "영구기간" or a.get("회계연도") is None:
                continue
            해[int(a["회계연도"])] = 해.get(int(a["회계연도"]), 0.0) + (수(줄.get(c)) or 0.0)
        연간 = [c for c, a in e["속성"].items() if a.get("종류") == "연간예측"]
        if 연간:
            Y1 = int(e["속성"][연간[0]]["회계연도"])
            if 해.get(Y1 - 1):
                g1 = 해[Y1] / 해[Y1 - 1] - 1
    if tB is None:
        판 = "추세 B 재료 없음. 기준 증가율 그대로"
    elif tB <= 0:
        판 = "추세 B 가 0 이하라 규칙을 두지 않는다"
    elif g1 is None:
        판 = "첫 해 증가율을 못 셌다(평가 모형)"
    elif g1 < 문["비율"] * tB:
        판 = "하한 권고 %s" % 꼴(문["비율"] * tB, "%1")
    else:
        판 = "통과"
    값 = {"추세B": tB, "추세B출처": tB출, "첫해": g1}
    쓸, 경보 = [], []
    공판 = 판
    if 판.startswith("하한"):
        쓸, 달, 오류 = _첫두해칸(맥, {1: 문["비율"] * tB})
        값.update(권장칸=쓸, 권장달성=달.get(1), 못옮긴까닭=오류)   # 칸 수 · 까닭은 값에 둔다(판정은 공개 문구로 간다)
        공판 = "첫 해 매출이 적어도 %s 는 늘 것으로 보길 권함" % 꼴(문["비율"] * tB, "%1")   # 개인투자자 말(판정 키는 그대로)
        경보 = [카["덮어쓸때경고"]]
        if 오류:                                       # 못 옮긴 까닭을 경보 한 줄로(사람에게 닿게)
            경보.append(옮김경보("첫 해 매출 하한", 오류))
            값["사람경보"] = [경보[-1]]                   # 정한것요약 · 레터 부록 E 가 싣는다
    return _결과(판, 값, 쓸, 문구값={"비율": 문["비율"], "추세": tB, "첫해": g1, "판정": 공판}, 경보=경보)


def 규칙_운전자본분류(맥, 카, 입):
    사전 = 카["문턱"]["라벨사전"]
    조 = 입.원("원천_조립.json")
    if not isinstance(조, dict):
        return _결과("재료 없음(_raw/원천_조립.json). 운전자본 기타 그대로", 문구값={"기타": None, "투자": None, "이자": None, "못함": None})
    라벨 = []
    for v in (조.get("태그") or {}).values():
        for t in (v if isinstance(v, list) else [v]):
            m = re.search(r"\(([^()]+)\)\s*$", "%s" % t)
            라벨.append(m.group(1) if m else "%s" % t)
    셈 = {"운전자본 기타": 0, "투자": 0, "이자부부채": 0}
    못 = 0
    for l in 라벨:
        걸림 = None
        for 류 in ("이자부부채", "투자", "운전자본 기타"):          # 좁은 낱말부터 본다
            if any(w in l for w in 사전[류]):
                걸림 = 류
                break
        if 걸림:
            셈[걸림] += 1
        elif "부채" in l or "미지급" in l:
            못 += 1
    판 = "분류 못 함 %d줄 공개" % 못 if 못 else "모두 분류"
    return _결과(판, dict(셈, 못함=못), 문구값={"기타": 셈["운전자본 기타"], "투자": 셈["투자"], "이자": 셈["이자부부채"], "못함": 못})


def 규칙_정상수준(맥, 카, 입):
    문 = 카["문턱"]
    if 해자사이클칸있나(맥.가정):                            # 해자 · 사이클 답 칸이 있으면 정상 이익과 영구 이익률은 목표 이익률 카드와 같은 셈
        return _정상수준_해자사이클(맥, 카, 입)
    해들 = _실적FY(입)
    마 = []
    매합 = 영합 = 0.0
    for c in 해들:
        m, o = 수((입.엔("기준", "2.DCF", "11") or {}).get(c)), 수((입.엔("기준", "2.DCF", "15") or {}).get(c))
        if m and o is not None:
            마.append(o / m)
            매합 += m
            영합 += o
    영구 = {s: 수(입.엔(s, "요약", "영구기간영업이익률")) for s in ("비관", "기준")}
    문구값 = {"해수": len(마), "정상": (영합 / 매합) if 매합 else None, "최저": min(마) if 마 else None,
           "최고": max(마) if 마 else None, "영구비관": 영구["비관"], "영구기준": 영구["기준"]}
    경 = []
    if 영구["비관"] is not None and 영구["비관"] < 문["영구하한"]:
        경.append("비관 영구 영업이익률이 하한 아래다. 원인 규칙(J11 폐기)을 먼저 대고 그래도 음수면 하한")
    if len(마) < 문["관측최소년"]:
        return _결과("관측 %d해가 %d해보다 적다. 이 판에는 운영 동종 · 업종 분포 재료가 없어 쓰지 않는다" % (len(마), 문["관측최소년"]),
                   {"관측해수": len(마)}, 경보=경, 문구값=문구값)
    정 = 영합 / 매합
    w = 문["블록하나_비관가중"]
    값 = {"비관": max(문["영구하한"], 정 - (정 - min(마)) * w), "기준": max(문["영구하한"], 정), "낙관": 정 + (max(마) - 정) * w}
    쓸 = []
    for 자리 in _시점칸(맥, "213"):
        쓸.append([자리, 값[자리[2]] if len(자리) == 3 else 값["기준"]])
    return _결과("관측 매출가중 정상 이익", 값, 쓸, 경, 문구값)


def _정상수준_해자사이클(맥, 카, 입):
    """해자 · 사이클 답 칸이 있을 때. 목표 이익률 카드와 같은 셈의 영구 목표를 213(대조 기준값)에 둔다.
    목표 이익률 카드가 가정 칸을 쓰는 판(`쓰기` = 가정칸)이고 그 결과가 멈춤이 아니며 업종 기저가 있을 때만 쓴다. 아니면 권장만."""
    목카 = next(c for c in 맥.표["카드"] if c["결정규칙"] == "목표이익률")
    r = 규칙_목표이익률(맥, 목카, 입, 맞춤=False)
    값 = r["값"]
    영구 = {s: 수(입.엔(s, "요약", "영구기간영업이익률")) if 입.엔진됨() else None for s in ("비관", "기준")}
    문구값 = {"해수": 값.get("해수"), "정상": 값.get("정상"), "최저": 값.get("최저"), "최고": 값.get("최고"),
           "영구비관": 영구["비관"], "영구기준": 영구["기준"]}
    목표 = 값.get("목표")
    if not 목표 or r.get("멈춤"):
        return _결과("정상 이익 · 영구 목표를 쓰지 않는다(%s)" % r["판정"], 경보=r["경보"], 문구값=문구값, 멈춤=True,
                   자료없음=r.get("자료없음"))
    if 목카["쓰기"] != "가정칸" or 값.get("기저") is None:
        return _결과("권장만. 영구 목표 기준 %s" % 꼴(목표["기준"], "%1"), 목표, 문구값=문구값)
    쓸 = [[자리, 목표[자리[2]] if len(자리) == 3 else 목표["기준"]] for 자리 in _시점칸(맥, "213")]
    return _결과("해자 · 사이클 답의 영구 목표 이익률(정상 이익 %s)" % 꼴(값["정상"], "%1"), 목표, 쓸, 문구값=문구값)


def 정상폐기율(c, n):
    """Jennergren(2011) 정상상태: 코호트가 해마다 c 로 늘고 수명 n 년이면 폐기 ÷ 전년 총 취득원가 = (1+c)^-(n-1) ÷ Σ_{v=0}^{n-1}(1+c)^-v."""
    n = int(n)
    F = sum((1.0 + c) ** -v for v in range(n))
    return (1.0 + c) ** -(n - 1) / F


def 수명풀기(c, r, 범위):
    """정상폐기율(c, n) 이 r 에 가장 가까운 정수 n(같으면 짧은 쪽)."""
    lo, hi = int(범위[0]), int(범위[1])
    return min(range(lo, hi + 1), key=lambda n: (abs(정상폐기율(c, n) - r), n))


def _원천열(맥, 번):
    v = 얻기(맥.가정, ("원천", "%s" % 번))
    return v if isinstance(v, dict) else {}


def 폐기실적(맥, 입, g, 문):
    """기준 자산군 g 의 실적 폐기 관측. 돌려줌: (관측 [{해, 기간, 기초, 기말, 상각, 폐기, 율, 뺌}], 재료 글).
    1) 가정 관측.설비폐기.관측[](공시 원문에서 옮긴 줄) 2) 가정 원천 56g · 56(g+3) · 59(g+6)(누계 = 취득원가 - 순장부, 처분 장부 0).
    폐기(총액 기준) = 기초 누계 + 상각 - 기말 누계 + 처분 장부금액. 처분 · 폐기 줄이 없으면 처분 장부 0(다 상각한 설비는 장부 0 으로 나간다)."""
    관 = 입.가("관측", "설비폐기")
    줄들 = []
    if isinstance(관, dict) and isinstance(관.get("관측"), list) and 관["관측"]:
        재료 = "공시 설비 표"
        입.값("폐기재료자리", "관측.설비폐기(%s)" % (관.get("출처") or "출처 미기재"))
        for x in 관["관측"]:
            if not isinstance(x, dict):
                continue
            G0, G1 = 수(x.get("기초취득원가")), 수(x.get("기말취득원가"))
            A0, A1, 상 = 수(x.get("기초누계")), 수(x.get("기말누계")), 수(x.get("상각"))
            y = 수(x.get("기간")) or 1.0
            폐 = 수(x.get("폐기"))
            if 폐 is None and None not in (A0, A1, 상):
                폐 = A0 + 상 - A1 + (수(x.get("처분장부")) or 0.0)
            줄들.append({"해": "%s" % x.get("해"), "기간": y, "기초": G0, "기말": G1, "상각": 상, "폐기": 폐,
                       "사업결합": 수(x.get("사업결합")) or 0.0, "출처": x.get("출처") or 관.get("출처")})
    else:
        재료 = "회사 재무제표의 설비 총액 · 장부가 · 상각"
        입.값("폐기재료자리", "원천 %d · %d · %d(누계 = 취득원가 - 순장부, 처분 장부 0)" % (560 + g, 563 + g, 596 + g))
        총, 순, 상 = _원천열(맥, 560 + g), _원천열(맥, 563 + g), _원천열(맥, 596 + g)
        입.값("원천폐기재료", {"총": 총, "순": 순, "상": 상})
        e = 입.열()
        속 = e["속성"] if e else {}
        실 = [c for c in (e["열"] if e else []) if 속[c].get("구분") == "실적"]
        for 앞, 지 in zip(실, 실[1:]):
            if 속[앞].get("종료일") is None or 속[지].get("시작일") is None:
                continue
            이어짐 = datetime.date.fromisoformat(속[앞]["종료일"]) + datetime.timedelta(days=1) == datetime.date.fromisoformat(속[지]["시작일"])
            G0, G1, N0, N1, D = 수(총.get(앞)), 수(총.get(지)), 수(순.get(앞)), 수(순.get(지)), 수(상.get(지))
            if not 이어짐 or G0 is None:
                continue
            폐 = (G0 - N0) + D - (G1 - N1) if None not in (G1, N0, N1, D) else None
            줄들.append({"해": 지, "기간": float(속[지].get("년") or 1.0), "기초": G0, "기말": G1, "상각": D, "폐기": 폐, "사업결합": 0.0,
                       "출처": "원천"})
    for x in 줄들:
        G0 = x["기초"]
        x["율"] = (x["폐기"] / G0 / x["기간"]) if (x["폐기"] is not None and G0) else None
        x["뺌"] = ""
        if x["율"] is None:
            x["뺌"] = "누계 · 상각 실적이 없다"
        elif G0 and x["사업결합"] / G0 > float(문["사업결합제외비"]):
            x["뺌"] = "사업결합 편입이 기초 취득원가의 %.1f%%" % (x["사업결합"] / G0 * 100)
        elif x["율"] < 0 and 문["음수실적"] == "뺌":
            x["뺌"] = "음수(환율 · 손상 되돌림 잡음)"
    return 줄들, 재료


def 폐기율경로(맥, 입, g, 문, 예측, 속):
    """돌려줌: ({시나리오: {열: 율}}, 문구값 조각, 글) · 재료가 없으면 (None, 조각, 까닭)."""
    줄들, 재료 = 폐기실적(맥, 입, g, 문)
    쓸 = [x for x in 줄들 if not x["뺌"]][-int(문["실적해수"]):]
    입.값("폐기관측", [{k: x[k] for k in ("해", "기간", "율", "뺌")} for x in 줄들])
    성 = 입.가("시점가정", "212")
    gs = {s: 수(성.get(s)) if isinstance(성, dict) else 수(성) for s in 시나리오들}
    if any(v is None for v in gs.values()):
        return None, {}, "영구성장률(시점가정 212)이 없다"
    범 = 문["수명범위"]
    조 = {"실적율": None, "실적글": "", "수명": None, "정상율": None}
    if 쓸:
        r0 = _중앙([x["율"] for x in 쓸]) if 문["실적모음"] == "중앙" else sum(x["율"] for x in 쓸) / len(쓸)
        곱, 년 = 1.0, 0.0
        for x in 쓸:
            if x["기말"] and x["기초"]:
                곱 *= x["기말"] / x["기초"]
                년 += x["기간"]
        c = 곱 ** (1.0 / 년) - 1.0 if 년 > 0 else 0.0
        n = 수명풀기(c, r0, 범)
        조.update(실적율=r0, 실적글="%s 최근 %d해%s: %s" % (재료, len(쓸), " 가운데 값" if len(쓸) > 1 else "", " · ".join("%s %.2f%%" % (x["해"], x["율"] * 100) for x in 쓸)),
                 수명=n, 실적증가=c)
        길 = "실적에서 정상상태로"
    else:
        후 = [x for x in 줄들 if x["기초"] and x["상각"]]
        if not 후:
            return None, 조, "폐기 실적도 취득원가 · 상각 실적도 없다(%s)" % 재료
        x = 후[-1]
        n = max(int(범[0]), min(int(범[1]), int(round(x["기초"] / (x["상각"] / x["기간"])))))
        r0 = None
        조.update(실적글="버린 실적 없음. 수명은 %s %s 의 설비 총액 ÷ 해마다 상각" % (재료, x["해"]), 수명=n)
        길 = "정상상태만"
    경로 = {}
    m = len(예측) - 1
    for s in 시나리오들:
        rS = 정상폐기율(gs[s], n)
        경로[s] = {c: (rS if r0 is None else (r0 if m == 0 else r0 + (rS - r0) * i / m)) for i, c in enumerate(예측)}
    조["정상율"] = 정상폐기율(gs["기준"], n)
    return 경로, 조, 길


def _규칙이쓴(맥, 줄, 번호):
    근 = 얻기(맥.가정, ("근거", 줄))
    return 규칙근거인가(근, 번호)


def 규칙_폐기(맥, 카, 입):
    문 = 카["문턱"]
    투 = 입.가("구조", "투자") or {}
    경 = []
    옛 = 얻기(맥.가정, ("판단모형", "선택", "J11.폐기적용"))
    if 옛 is not 없음:
        경.append("옛 선택 J11.폐기적용(%s)은 더 읽지 않는다. 폐기 규칙은 세 시나리오 공통이다" % 옛)
    g = int(투.get("유지기준자산군") or 1)
    줄, 편입줄, 기초줄 = "82%d" % g, "3%d4" % g, "3%d1" % g
    전부, _ = 맥.엔진()
    현 = {k: (수(엔진값(전부["기준"], ["8.CapEx", 번, "첫예측"])) if 전부 else None) for k, 번 in (("기준첫폐기", "3%d5" % g), ("기준첫편입", 편입줄))}
    빈 = dict({"길": "", "실적율": None, "실적글": "없음", "수명": None, "정상율": None}, **현)
    if 투.get("유지규칙") != "취득원가비율":
        return _결과("해당 없음(유지규칙 %s)" % (투.get("유지규칙") or "없음"), 경보=경,
                   문구값=dict(빈, 길="해당 없음(이 모형은 설비 총액으로 유지 투자를 세지 않는다)"))
    지금 = 얻기(맥.가정, ("가정", 줄))
    값있음 = isinstance(지금, dict) and any(수(v) for 칸 in 지금.values() if isinstance(칸, dict) for v in 칸.values())
    if 값있음 and not 사람값인가(맥, ["가정", 줄]) and not _규칙이쓴(맥, 줄, 카["번호"]):
        return _결과("폐기액이 이미 있다(빈칸 아님). 규칙을 대지 않는다", {"줄": 줄}, 경보=경, 문구값=dict(빈, 길="모형에 적힌 폐기 금액을 그대로 씀"))
    if not 입.엔진됨():
        return _결과("엔진이 안 돌아 고정점을 못 셌다", 경보=경, 문구값=dict(빈, 길="확인 불가(모형이 돌지 않음)"))
    e = 입.열()
    예측 = [c for c, a in e["속성"].items() if a.get("구분") == "예측"]
    경로, 조, 길 = 폐기율경로(맥, 입, g, 문, 예측, e["속성"])
    문구값 = dict(빈, **{k: v for k, v in 조.items() if k in 빈})
    if 경로 is None:
        경.append("폐기 재료가 없어 폐기를 0 으로 둔다. %s" % 카["덮어쓸때경고"])
        return _결과("재료 없음: %s" % 길, {"줄": 줄}, 경보=경, 문구값=dict(문구값, 길="자료 없음(설비 총액 · 상각 실적이 없어 버리는 몫을 0 으로 둠)"))
    문구값["길"] = "세 시나리오 같음, %s" % ("최근 실적에서 설비 수명에 맞는 속도로 옮겨 감" if 길 == "실적에서 정상상태로" else "최근 실적이 없어 설비 수명에 맞는 속도만 씀")
    입.값("폐기율경로", 경로)
    밑 = copy.deepcopy(맥.가정)
    밑.setdefault("가정", {}).pop(줄, None)
    입.값("밑가정해시", 정규해시(밑))
    eng = _엔진모듈()
    시험 = copy.deepcopy(밑)
    시험["가정"][줄] = {s: {c: 0.0 for c in 예측} for s in 시나리오들}
    년 = {c: float(e["속성"][c].get("년") or 1.0) for c in 예측}
    수렴 = False
    for _ in range(int(문["고정점최대"])):
        바뀜 = 0.0
        for s in 시나리오들:
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    r = eng.계산(copy.deepcopy(시험), s)
            except Exception as x:                       # noqa: BLE001
                return _결과("고정점 셈 중 엔진 오류(%s)" % type(x).__name__, 경보=경, 문구값=dict(문구값, 길="확인 불가(모형 오류)", **현))
            기 = r["8.CapEx"].get(기초줄) or {}
            for c in 예측:
                새 = 경로[s][c] * (수(기.get(c)) or 0.0) * 년[c]
                옛값 = 시험["가정"][줄][s][c]
                바뀜 = max(바뀜, abs(새 - 옛값) / max(1.0, abs(새)))
                시험["가정"][줄][s][c] = 새
        if 바뀜 <= 문["고정점허용"]:
            수렴 = True
            break
    if not 수렴:
        return _결과("고정점이 맞지 않아 쓰지 않는다", 경보=경, 문구값=dict(문구값, 길="쓰지 않음(셈이 한 값으로 모이지 않음)", **현))
    값 = 시험["가정"][줄]
    쓸 = []
    if isinstance(지금, dict) and "공통" not in 지금 and all(isinstance(지금.get(s), dict) for s in 시나리오들):
        for s in 시나리오들:
            for c in 예측:
                쓸.append([["가정", 줄, s, c], 값[s][c]])
    else:
        쓸.append([["가정", 줄], 값])                       # 빈칸이거나 공통 줄이면 줄을 통째로 둔다(첫 예측 열부터)
    첫 = 예측[0] if 예측 else None
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            r = eng.계산(copy.deepcopy(시험), "기준")
        문구값.update(기준첫폐기=수((r["8.CapEx"].get("3%d5" % g) or {}).get(첫)), 기준첫편입=수((r["8.CapEx"].get(편입줄) or {}).get(첫)))
    except Exception:                                    # noqa: BLE001
        pass
    return _결과("폐기율 %s(세 시나리오 공통 · %s부터)" % (길, 첫), {"줄": 줄, "율": 경로, "수명": 조.get("수명"), "실적율": 조.get("실적율")},
               쓸, 경, 문구값)


def 규칙_원가성격(맥, 카, 입):
    문 = 카["문턱"]
    진 = 입.원("동인진단.json")
    줄들 = 입.가("구조", "원가줄") or []
    성격들, 셈 = [], {"가름": 0, "초안": 0, "기본": 0}
    값 = {}
    항목 = {x.get("노드"): x for x in ((진 or {}).get("항목") or []) if isinstance(x, dict)}
    초안 = {x.get("노드"): x.get("초안") for x in ((진 or {}).get("성격확인") or []) if isinstance(x, dict)}
    for 줄 in 줄들:
        노드 = "원가줄%s" % 줄.get("번호")
        성 = None
        for 후 in ((항목.get(노드) or {}).get("후보") or []):
            t = 후.get("탄력성") if 후.get("동인") == "매출액" else None
            if not isinstance(t, dict) or not isinstance(t.get("신뢰구간"), list):
                continue
            lo, hi = t["신뢰구간"]
            if (t.get("쌍수") or 0) < 문["최소쌍"] or hi - lo > 문["구간폭상한"]:
                continue
            if lo >= 문["변동하한"]:
                성 = "변동"
            elif hi <= 문["고정상한"]:
                성 = "고정"
            elif lo >= 문["고정상한"] and hi <= 문["변동하한"]:
                성 = "준변동"
        if 성:
            셈["가름"] += 1
            길 = "탄력성"
        elif 초안.get(노드):
            성 = 초안[노드]
            셈["초안"] += 1
            길 = "초안"
        else:
            성 = 카["실패시보수기본"]["값"]
            셈["기본"] += 1
            길 = "기본"
        값[노드] = 성
        성격들.append("%s %s(%s)" % (노드, 성, 길))
    return _결과("원가 줄 %d개 성격 권장" % len(줄들), 값,
               문구값=dict(셈, 성격들=" · ".join(성격들) if 성격들 else "원가 줄 없음"))


def 규칙_원가이음(맥, 카, 입):
    문 = 카["문턱"]
    e = 입.열()
    if not e:
        return _결과("엔진이 안 돌아 못 셌다", 문구값={"허용": 문["이음허용"]})
    def 율(c):
        m = 수((입.엔("기준", "2.DCF", "11") or {}).get(c))
        o = 수((입.엔("기준", "2.DCF", "15") or {}).get(c))
        return (1 - o / m) if m and o is not None else None
    실, 첫 = 율(e["자리"].get("기준일")), 율(e["자리"].get("예측.첫"))
    차 = (첫 - 실) if 실 is not None and 첫 is not None else None
    판 = "이음 허용 밖" if 차 is not None and abs(차) > 문["이음허용"] else ("이음" if 차 is not None else "못 셈")
    return _결과(판, {"차": 차}, 경보=[카["덮어쓸때경고"]] if 판 == "이음 허용 밖" else [],
               문구값={"실적원가율": 실, "첫원가율": 첫, "차": 차, "허용": 문["이음허용"]})


def _엔진부름(맥):
    """기저율보정 모듈에 넘길 엔진 함수(맥락 캐시를 쓴다). 못 돌면 예외."""
    def f(g):
        전부, 오류 = 맥.엔진(g)
        if 전부 is None:
            raise RuntimeError(오류)
        return 전부
    return f


def _보정입력(맥, 입):
    """기저율보정 카드 둘(J03-R · Q2-보정)이 읽는 가정 칸을 입력에 적는다."""
    for 자리 in (("판단모형", "사람답", "매출성장"), ("판단모형", "선택"), ("관측", "가이던스"), ("관측", "수주잔고"),
               ("관측", "근거리추세"), ("구조", "매출구분")):
        입.가(*자리)


def 규칙_근거리닻(맥, 카, 입):
    보 = _보정()
    _보정입력(맥, 입)
    if not 입.엔진됨():
        return _결과("평가 모형이 돌지 않아 첫 두 해 근거를 못 셌다", 멈춤=True, 문구값={"닻1": "확인 불가", "닻2": "확인 불가"})
    닻, 원료 = 보.닻만(맥.가정, 맥.가정경로, 맥.표, 맥.엔진()[0])
    for k, v in 원료.items():
        입.입력["원료:" + k] = v
    입.값("추세B", list(닻["추세B"]) + [닻["추세B해"], 닻["추세B쓰임"]])
    값 = {"%d" % t: 닻.get(t) for t in (1, 2)}
    엔진둘째 = 보.성장(맥.엔진()[0]["기준"], 1, 2)
    if (값["1"] or {}).get("종류") == "추세B" and (값["2"] or {}).get("값") is None and 엔진둘째 is not None:
        # 실패시보수기본: 둘째 해 보정값(Q2 답)이 없으면 평가 모형의 그 해 증가율 쪽으로 감쇠한다(재료 없는 해의 뜻과 같다)
        tB = 값["1"]["값"]
        값["2"] = {"값": tB + float(카["문턱"]["감쇠"]) * (엔진둘째 - tB), "종류": "추세B 감쇠",
                  "출처": "%s · 둘째 해 투자자 답이 없어 평가 모형의 그 해 증가율 쪽으로" % 값["1"]["출처"]}
    입.값("닻", 값)
    종 = [(값["%d" % t] or {}).get("종류") for t in (1, 2)]
    판 = "첫 두 해 재료 없음" if all(x is None or x in 보.자료없는종류 for x in 종) else "첫 해 %s · 둘째 해 %s" % (종[0] or "없음", 종[1] or "없음")
    목 = {t: 값["%d" % t]["값"] for t in (1, 2)
         if (값["%d" % t] or {}).get("값") is not None and 값["%d" % t].get("종류") not in 보.자료없는종류}
    쓸, 오류 = [], ""
    if 목:
        쓸, 달, 오류 = _첫두해칸(맥, 목)
    경보 = [옮김경보("첫 두 해 매출 근거", 오류, "첫 두 해")] if 오류 else []    # J29 와 같은 까닭 한 줄(잔고 소진 회사 · 옮기지 못함)
    return _결과(판, {"닻": 값, "추세B": 닻["추세B"][0], "권장목표": {"%d" % t: v for t, v in 목.items()}, "권장칸": 쓸, "못옮긴까닭": 오류,
                    "사람경보": 경보}, 쓸, 경보=경보,
               문구값={"닻1": (값["1"] or {}).get("종류") or "확인 불가", "g1": (값["1"] or {}).get("값"),
                     "닻2": (값["2"] or {}).get("종류") or "확인 불가", "g2": (값["2"] or {}).get("값"), "추세B": 닻["추세B"][0],
                     "쓰임": 닻["추세B쓰임"]})


def 규칙_매출구분답(맥, 카, 입):
    입.가("판단모형", "사람답", "매출구분")
    입.가("구조", "매출구분")
    r = _보정().매출구분답(맥.가정, 맥.회차, 맥.표)
    for k, v in r["원료"].items():
        입.입력["원료:" + k] = v
    return _결과(r["판정"], {"답": r["답"]}, 멈춤=r["멈춤"], 경보=[카["덮어쓸때경고"]] if r["답"] != 카["문턱"]["기본"] else [],
               문구값={"답": r["답"], "구분수": r["구분수"], "판정": r["판정"]})


def 규칙_연구개발분리(맥, 카, 입):
    낱 = 카["문턱"]["낱말"]
    줄들 = [x for x in (입.가("구조", "원가줄") or []) if any(w in ("%s" % x.get("이름", "")) for w in 낱)]
    자본화 = (입.가("구조", "투자") or {}).get("연구개발자본화") or "아니오"
    if not 줄들:
        판 = "연구개발 줄 없음"
    else:
        판 = "앵커 항등 재료가 없어 판관비 묶음 권장"
    경 = ["자본화 스위치는 끈다"] if 자본화 == "예" else []
    return _결과(판, {"줄수": len(줄들), "자본화": 자본화}, 경보=경, 문구값={"줄": len(줄들), "자본화": 자본화, "판정": 판})


def 규칙_상각률(맥, 카, 입):
    투 = 입.가("구조", "투자") or {}
    if (투.get("상각방식") or "상각률") != "상각률":
        return _결과("해당 없음(상각방식 %s)" % 투.get("상각방식"), 문구값={"적용": None})
    비 = []
    for c in _실적FY(입):
        기초 = 수((입.엔("기준", "8.CapEx", "16") or {}).get(c))
        상 = 수((입.엔("기준", "8.CapEx", "19") or {}).get(c))
        if 기초 and 기초 > 0 and 상 is not None:
            비.append(상 / 기초)
    n = int(카["문턱"]["년"])
    쓸비 = 비[-n:]
    규 = _중앙(쓸비)
    e = 입.열()
    적용 = _첫값(맥, "156", e["자리"].get("예측.첫") if e else None)
    if 규 is None:
        return _결과("실적 상각률을 못 세웠다. 지금 값 그대로", 문구값={"해수": len(쓸비), "규칙": None, "적용": 적용})
    쓸 = [[자리, 규] for 자리 in _줄칸(맥, "156")]
    return _결과("상각률 실적 중앙", {"상각률": 규}, 쓸, 문구값={"해수": len(쓸비), "규칙": 규, "적용": 적용})


def 규칙_리스(맥, 카, 입):
    지금 = 입.가("스위치", "리스부채포함")
    규 = 카["문턱"]["포함값"]
    쓸 = [[["스위치", "리스부채포함"], 규]] if 지금 is not None else []
    return _결과("리스부채 %s" % 규, {"리스부채포함": 규}, 쓸, 문구값={"규칙": 규, "지금": 지금})


def 규칙_세율(맥, 카, 입):
    문 = 카["문턱"]
    법 = 입.가("구조", "법인세") or {}
    한계 = 수(입.가("WACC", "예측기간", "한계세율"))
    e = 입.열()
    쓸, 경, 판 = [], [], []
    실적 = None
    if e:
        fy = _실적FY(입)
        실적 = 수((입.엔("기준", "10.Tax", "21") or {}).get(fy[-1])) if fy else None
    lo, hi = 문["유효세율범위"]
    if 실적 is not None and not (lo <= 실적 <= hi):
        실적 = None
    if (법.get("세율방식") or "단일") != "단일":
        판.append("196 해당 없음(세율방식 %s)" % 법.get("세율방식"))
    elif 한계 is None:
        판.append("196 못 셈(한계세율 없음)")
    else:
        쓸 += [[자리, 한계] for 자리 in _줄칸(맥, "196")]
        판.append("196 한계세율 %s" % 꼴(한계, "%1"))
        if 실적 is not None and abs(실적 - 한계) > 문["경보차"]:
            경.append(카["덮어쓸때경고"])
    근200 = 입.가("근거", "200")
    if _줄칸(맥, "200"):
        if _딱지확인(근200, 문["확인딱지"]):
            공 = "원문 확인 그대로"
        else:
            공 = "원문 미확인이라 0"
            쓸 += [[자리, 0] for 자리 in _줄칸(맥, "200")]
    else:
        공 = "해당 없음"
    판.append("200 %s" % 공)
    적용끝 = _첫값(맥, "196", e["자리"].get("예측.끝")) if e else None
    return _결과(" · ".join(판), {"실적": 실적, "한계": 한계}, 쓸, 경,
               {"실적": 실적, "끝": 한계, "적용끝": 적용끝, "공제": 공})


def 규칙_결손금(맥, 카, 입):
    문 = 카["문턱"]
    근 = 입.가("근거", "204")
    이연 = ((입.가("구조", "가치조정") or {}).get("이연법인세")) or "아니오"
    칸 = _줄칸(맥, "204")
    확인 = _딱지확인(근, 문["확인딱지"])
    쓸 = [] if 확인 else [[자리, 0] for 자리 in 칸]
    판 = "해당 없음(204 줄 없음)" if not 칸 else ("공시 확인 그대로" if 확인 else "확인 안 됨이라 0")
    e = 입.열()
    합 = None
    if 칸 and e:
        예측 = [c for c, a in e["속성"].items() if a.get("구분") == "예측"]
        원 = 얻기(맥.가정, ("가정", "204"))
        줄 = 원.get("공통") if "공통" in 원 else 원.get("기준")
        합 = sum(수((줄 or {}).get(c)) or 0.0 for c in 예측)
    경 = ["이연법인세 자산 · 부채는 브리지에 넣지 않는다(지금 넣음)"] if 이연 == "예" else []
    return _결과(판, {"확인": 확인}, 쓸, 경, {"판정": 판, "합": 합, "이연": "넣음" if 이연 == "예" else "넣지 않음"})


def 규칙_이자부부채(맥, 카, 입):
    차 = 수(입.엔("기준", "2.DCF", "61")) if 입.엔진됨() else None
    return _결과("키트 판정 규칙 결과", {"차감": 차}, 문구값={"차감": 차})


def 규칙_사이자본거래(맥, 카, 입):
    원 = 입.가("관측", "사이자본거래")
    목 = 원 if isinstance(원, list) else ((원 or {}).get("사건") if isinstance(원, dict) else None) or []
    목 = [x for x in 목 if isinstance(x, dict)]
    확 = sum(1 for x in 목 if any(("결과" in k) and x.get(k) for k in x))
    일 = sum(1 for x in 목 if "자기주식" in json.dumps(x, ensure_ascii=False) and not any(("결과" in k) and x.get(k) for k in x))
    return _결과("사건 %d건" % len(목), {"건수": len(목)}, 문구값={"건수": len(목), "확인": 확, "일할": 일})


def 규칙_시나리오축(맥, 카, 입):
    이 = 입.가("시나리오이야기") or {}
    축 = []
    for s in 시나리오들:
        for d in ((이.get(s) or {}).get("driver") or []) if isinstance(이.get(s), dict) else []:
            if d not in 축:
                축.append(d)
    값 = {s: (수(입.엔(s, "요약", "주당가치")) if 입.엔진됨() else None) for s in 시나리오들}
    return _결과("축 칸 %d개" % len(축), {"축": 축}, 문구값=dict(값, 축=" · ".join("%s" % x for x in 축) or "없음"))


def 규칙_성과급(맥, 카, 입):
    인 = 입.가("구조", "인건비") or {}
    율 = [k for k in 카["문턱"]["율키"] if 인.get(k) not in (None, "", "없음")]
    판 = "성과급 분리" if 율 else "실적 인건비율에 성과급을 품은 채 둔다"
    return _결과(판, {"분리": bool(율)}, 문구값={"산정": 인.get("산정방식") or "확인 불가", "성과급": "분리" if 율 else "품음"})


def 규칙_물가임금(맥, 카, 입):
    문 = 카["문턱"]
    통 = 입.가("메타", "표시통화")
    나 = 문["통화나라"].get(통)
    e = 입.열()
    첫 = e["자리"].get("예측.첫") if e else None
    문구값 = {"나라": 나 or "모름", "적용물가": _첫값(맥, "106", 첫), "적용임금": _첫값(맥, "504", 첫)}
    if not 나:
        return _결과("해당 없음(표시통화 %s)" % 통, 문구값=문구값)
    목 = 문["목표"][나]
    문구값.update(물가=목, 임금=목)
    경 = []
    파일나라 = {re.sub(r"^시장데이터_([A-Z]+)_.*$", r"\1", os.path.basename(p)) for p in 입.무늬("시장데이터_*_*.json")}
    if 파일나라 and 나 not in 파일나라:
        경.append(카["덮어쓸때경고"])
    쓸 = []
    for 줄 in ("106", "504"):
        쓸 += [[자리, 목] for 자리 in _줄칸(맥, 줄) if 자리[3] != "TV"]
    return _결과("물가 · 임금 %s 목표" % 나, {"물가": 목, "임금": 목}, 쓸, 경, 문구값)


def _순투자비(입, 열들):
    낸 = []
    앞 = None
    for c in 열들:
        m = 수((입.엔("기준", "2.DCF", "11") or {}).get(c))
        capex = 수((입.엔("기준", "8.CapEx", "31") or {}).get(c))
        상 = 수((입.엔("기준", "8.CapEx", "34") or {}).get(c))
        if 앞 is not None and m is not None and capex is not None and 상 is not None and capex - 상 > 0:
            낸.append((m - 앞) / (capex - 상))
        앞 = m
    return 낸


def 규칙_성장투자(맥, 카, 입):
    투 = 입.가("구조", "투자") or {}
    e = 입.열()
    적용 = _첫값(맥, "859", e["자리"].get("예측.첫") if e else None)
    if 투.get("프로젝트"):
        return _결과("프로젝트 CAPEX", 문구값={"방식": "프로젝트 CAPEX", "규칙": None, "적용": 적용})
    if 투.get("성장규칙") != "매출자본비율":
        return _결과("해당 없음(성장규칙 %s)" % (투.get("성장규칙") or "없음"), 문구값={"방식": "해당 없음", "규칙": None, "적용": 적용})
    비 = _순투자비(입, _실적FY(입))[-int(카["문턱"]["년"]):]
    규 = _중앙(비)
    if 규 is None:
        return _결과("실적 매출자본비율을 못 세웠다(업종 재료 없음)", 문구값={"방식": "매출자본비율", "규칙": None, "적용": 적용})
    쓸 = [[자리, 규] for 자리 in _줄칸(맥, "859") if 자리[3] != "TV"]
    return _결과("매출자본비율 실적 중앙", {"859": 규}, 쓸, 문구값={"방식": "매출자본비율", "규칙": 규, "적용": 적용})


def 규칙_자본생산성(맥, 카, 입):
    실 = _순투자비(입, _실적FY(입))[-int(카["문턱"]["구간"]):]
    e = 입.열()
    연간 = [c for c, a in e["속성"].items() if a.get("종류") == "연간예측"] if e else []
    예 = _순투자비(입, 연간)
    a, b = (max(실) if 실 else None), (max(예) if 예 else None)
    판 = "못 셈" if a is None or b is None else ("실적 최대로 묶기 권고" if b > a else "통과")
    return _결과(판, {"실적최대": a, "예측최대": b}, 경보=[카["덮어쓸때경고"]] if 판.startswith("실적 최대") else [],
               문구값={"실적최대": a, "예측최대": b, "판정": 판})


# ── 사람 답 Q3 해자 · Q4 사이클 ───────────────────────────
_재료파일 = ("dart_앵커시계열.json", "앵커_시계열.json", "동인원천.json", "변화점.json", "국면.json")


def 해자사이클칸있나(가정):
    """가정 `판단모형.사람답` 에 해자 · 사이클 칸이 하나라도 있나. 없으면 해자 · 사이클 규칙은 권장만 한다(옛 동작)."""
    import 닫힘판정 as _닫                                   # noqa: PLC0415
    d = 얻기(가정, ("판단모형", "사람답"))
    return isinstance(d, dict) and any(k in d for k in _닫.사람칸선택)


def _사람답(맥, 입, 키):
    """`판단모형.사람답.<키>` = {"답", "근거": "_raw/사람답/<파일>"}. 돌려줌: (답 · None, 출처 글, 경보 목록).
    답이 「모름」 · 비었거나 선택지 밖이거나 사람 답 파일이 꼴을 못 갖추면 None(기본을 쓴다). 읽는 규칙은 `닫힘판정.사람칸읽기` 하나다."""
    import 닫힘판정 as _닫                                   # noqa: PLC0415
    원 = 입.가("판단모형", "사람답", 키)
    답, 근거, 상태, 경 = _닫.사람칸읽기(원, 맥.회차, 키)
    if 상태 == "못 받음":
        입.값("사람답근거:" + 키, "못 받음")
    if 답 is None:
        return None, ("칸 없음" if 상태 == "칸 없음" else "무응답"), ([경] if 경 else [])
    if 근거.get("줄해시"):                                 # 그 질문의 답 줄만 입력으로 센다(같은 파일에 다른 답 줄을 더해도 모형 닫힘이 다시 열리지 않는다)
        입.값("사람답근거:" + 키, {"파일": 근거["파일"], "답줄": 근거["답줄"], "줄해시": 근거["줄해시"]})
    else:
        입.값("사람답근거:" + 키, {"파일": 근거["파일"], "해시": 근거["해시"]})
    누가 = "AI 대리 답" if _닫.대리인가(근거) else "사람 답"
    if _닫.대리인가(근거):
        입.값("사람답대리:" + 키, _닫.대리표지)
    return 답, "%s %s" % (누가, os.path.basename(근거["파일"])), []


def _해자(맥, 입, 기본):
    답, 출처, 경 = _사람답(맥, 입, "해자")
    if 답 is None:
        return 입.값("해자", 기본), "기본값", 경
    return 입.값("해자", 답), 출처, 경


def 규칙_예측창(맥, 카, 입):
    문 = 카["문턱"]
    해자, _출, 경 = _해자(맥, 입, 문["해자기본"])
    권 = max(문["기본"], 문["해자소멸"].get(해자, 문["기본"]))
    상, 렴 = 입.가("기간", "상세추정연수"), 입.가("기간", "수렴연수")
    지금 = (수(상) or 0) + (수(렴) or 0)
    판 = "권장 %d년 · 지금 %d년" % (권, 지금)
    return _결과(판, {"권장": 권}, 경보=경 + ([] if 지금 >= 권 else ["예측 창이 권장보다 짧다(연장은 `연장.py`)"]),
               문구값={"권장": 권, "상세": 상, "수렴": 렴})


def _도구사이클(맥, 입):
    try:
        import 정상화 as _정                                 # noqa: PLC0415
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            r = _정.사이클판정(copy.deepcopy(맥.가정), 맥.가정경로)
        v = r.get("사이클")
    except Exception:                                        # noqa: BLE001
        v = None
    for p in _재료파일:
        입.입력["원료:" + p] = 파일해시(os.path.join(맥.raw, p)) or "없음"
    return 입.값("도구사이클", v)


def _사이클(맥, 입, 출처=False):
    """사람 사이클 답(사람 답 파일이 선 것)이 있으면 그 답, 없으면 `정상화.사이클판정`. 돌려줌: 참 · 거짓 · None(재료 없음).
    `출처` 가 참이면 (값, 출처 글, 경보, 도구 판정)."""
    답, 출처글, 경 = _사람답(맥, 입, "사이클")
    도구 = _도구사이클(맥, 입)
    if 답 is not None:
        v = 입.값("사이클", 답 == "예")
    else:
        v = 입.값("사이클", 도구)
        출처글 = "도구 판정" if 도구 is not None else "도구 판정 재료 없음"
    return (v, 출처글, 경, 도구) if 출처 else v


def _정상재료(맥, 입, 문, 사이클):
    """회사 정상 이익 · 관측 창 · 업종 기저. 정상화.py 표를 읽는다(네트워크 없음). 돌려줌: dict(못 세우면 정상 None)."""
    for k in (("관측", "대상영업이익률"), ("관측", "구조블록시작연도"), ("관측", "운영동종"), ("메타", "생애주기"),
              ("원천", "62"), ("원천", "66")):
        입.가(*k)
    for p in _재료파일:
        입.입력["원료:" + p] = 파일해시(os.path.join(맥.raw, p)) or "없음"
    try:
        import 정상화 as _정                                 # noqa: PLC0415
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            t = _정.정상화표(copy.deepcopy(맥.가정), 맥.가정경로)
    except Exception as x:                                   # noqa: BLE001
        return {"정상": None, "정상법": "정상화 표를 못 셌다(%s)" % type(x).__name__, "해수": 0}
    동곳 = t.get("운영동종출처")
    if 동곳 and 동곳 != "관측.운영동종":                       # 폴더의 운영 동종 파일을 이었으면 그 파일도 입력 지문에 남긴다
        try:
            이름 = os.path.relpath(동곳, 맥.raw).replace("\\", "/")
        except ValueError:                                   # 다른 드라이브(윈도)
            이름 = os.path.basename(동곳)
        입.입력["원료:" + 이름] = 파일해시(동곳) or "없음"
    시작 = t.get("구조블록시작연도")
    해들 = sorted((x for x in t["시계열"]["해"] if x.get("해") and 수(x.get("영업이익률")) is not None
                 and (not 시작 or x["해"] >= 시작)), key=lambda x: x["해"])
    n = int(문["관측최소년"])

    def 평균(창):
        if all(수(x.get("매출")) for x in 창):
            합 = sum(x["매출"] for x in 창)
            if 합 > 0:
                return sum(x["매출"] * x["영업이익률"] for x in 창) / 합, "매출가중"
        return sum(x["영업이익률"] for x in 창) / len(창), "산술"
    낸 = {"정상": None, "정상법": "확인 불가", "창": [], "블록평균": []}
    완결 = [b["매출가중영업이익률"] for b in t.get("블록") or [] if b.get("완결") and 수(b.get("매출가중영업이익률")) is not None]
    if 사이클 and t.get("사이클평균") is not None:
        낸.update(정상=t["사이클평균"], 정상법="사이클 평균(완결 블록 %d개)" % len(완결), 창=해들, 블록평균=완결)
    elif len(해들) >= n:
        창 = 해들 if 사이클 else 해들[-n:]
        v, 법 = 평균(창)
        낸.update(정상=v, 정상법="%s %d해 %s" % ("관측 전 해" if 사이클 else "최근", len(창), 법), 창=창)
    elif t.get("운영동종정상마진") is not None:
        낸.update(정상=t["운영동종정상마진"], 정상법="운영 동종 정상 영업이익률 중앙(%d곳)" % t.get("운영동종수", 0), 창=해들)
    mm = [x["영업이익률"] for x in 낸["창"]]
    낸["최저"], 낸["최고"] = (min(mm), max(mm)) if mm else (None, None)
    낸["해수"] = len(mm)
    곳 = "%s" % ((t.get("시계열") or {}).get("출처") or "")
    if "이음" in 곳 and 낸["정상"] is not None:              # 관측 키 앞 해를 다른 원천으로 이었으면 정상 이익 근거에 드러낸다
        m = re.search(r"앞 해 (\d+)개 이음", 곳)             # 공개 문구는 쉬운 말. 원천 키 · 파일 이름은 가정 근거 칸(정상화.py)에 남는다
        낸["정상법"] += (". 관측 해 일부%s를 다른 공시 실적 자료에서 이어 붙임. 기준(연결 · 별도)과 계정 범위가 같은지 확인"
                       % ("(앞 해 %s개)" % m.group(1) if m else ""))
    if t.get("운영동종정상마진") is not None:
        낸["기저"], 낸["기저법"] = t["운영동종정상마진"], "운영 동종 정상 영업이익률 중앙(%d곳)" % t.get("운영동종수", 0)
        낸["기저수"] = int(t.get("운영동종수") or 0)
    else:                                                    # 회사 자기 관측은 기저율이 아니다. 대용을 만들지 않는다
        낸["기저"], 낸["기저법"] = None, "업종 기저율 확인 불가"
        못씀 = t.get("운영동종못씀") or []
        if 못씀:                                             # 재료가 폴더에 있는데 안 썼으면 까닭을 근거에 남긴다
            낸["운영동종못씀"] = 못씀
            낸["기저법"] += (". 운영 동종 파일 %d개가 있으나 쓰지 않음(%s). 하나를 골라 `관측.운영동종` 에 옮겨 적는다"
                          % (len(못씀), " · ".join("%s: %s" % (x["파일"], x["까닭"]) for x in 못씀[:4])))
    입.값("정상재료", {k: 낸.get(k) for k in ("정상", "정상법", "최저", "최고", "해수", "기저", "기저법", "블록평균")})
    return 낸


def _원가비율칸(가정):
    from 엔진.민감도 import _원가비율줄들                    # noqa: PLC0415
    return _원가비율줄들(가정)


def _마진들(eng, g, 시, 열들):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        r = eng.계산(copy.deepcopy(g), 시)
    d = r["2.DCF"]
    낸 = {}
    for c in 열들:
        m, o = 수(d["11"].get(c)), 수(d["15"].get(c))
        낸[c] = (o / m) if m and o is not None else None
    return 낸


def _맞추기(맥, 목표경로, 문):
    """원가 비율 줄(매출액비율 · 설비 계수 · 지표 계수)을 열마다 한 배율로 맞춰 영업이익률이 목표 경로가 되게 한다(엔진으로 뉴턴).
    돌려줌: ({(줄, 시, 열): 값}, 공통줄 집합, 못 맞춘 까닭 · None). 판단값을 만들지 않는다. 경로는 규칙이 정했고 이것은 칸 옮기기다."""
    eng = _엔진모듈()
    g = copy.deepcopy(맥.가정)
    줄들 = _원가비율칸(g)
    if not 줄들:
        return {}, set(), "원가 비율 줄(매출액비율 · 설비 계수 · 지표 계수)이 없다"
    공통 = set()
    for r in 줄들:
        if "공통" in g["가정"][r]:
            공통.add(r)
            g["가정"][r] = {s: copy.deepcopy(g["가정"][r]["공통"]) for s in 시나리오들}
    낸 = {}
    for s, 경 in 목표경로.items():
        열들 = list(경)
        칸 = {c: [r for r in 줄들 if 수((g["가정"][r].get(s) or {}).get(c))] for c in 열들}
        없는 = [c for c in 열들 if not 칸[c]]
        if 없는:
            return {}, 공통, "%s %s 열에 원가 비율 값이 없다" % (s, 없는[0])
        for _ in range(int(문["맞춤최대"])):
            지금 = _마진들(eng, g, s, 열들)
            if any(지금[c] is None for c in 열들):
                return {}, 공통, "%s 엔진 영업이익률을 못 셌다" % s
            차 = {c: 경[c] - 지금[c] for c in 열들}
            if max(abs(x) for x in 차.values()) <= 문["맞춤허용"]:
                break
            h = 1e-4
            시험 = copy.deepcopy(g)
            for c in 열들:
                for r in 칸[c]:
                    시험["가정"][r][s][c] *= (1 + h)
            옮 = _마진들(eng, 시험, s, 열들)
            for c in 열들:
                기울 = (옮[c] - 지금[c]) / h if 옮[c] is not None else None
                if not 기울 or 기울 >= 0:
                    return {}, 공통, "%s %s 열 영업이익률이 원가 비율에 반응하지 않는다" % (s, c)
                f = 1 + 차[c] / 기울
                if f <= 0:
                    return {}, 공통, "%s %s 열 목표 이익률 %s 에 원가 비율 줄만으로 닿지 못한다" % (s, c, 꼴(경[c], "%1"))
                for r in 칸[c]:
                    g["가정"][r][s][c] *= f
        else:
            return {}, 공통, "%s 맞춤이 수렴하지 않았다" % s
        for c in 열들:
            for r in 칸[c]:
                낸[(r, s, c)] = g["가정"][r][s][c]
    return 낸, 공통, None


다시맞춤적용 = "씀(다시맞춤)"


def 다시맞춤닫음(가정, 번호, 목표=None):
    """사전컴파일 `--다시맞춤` 이 이 카드의 목표로 영구기간 영업이익률을 닫았나(`관측.목표영업이익률.닫음`).
    목표를 주면 남은 맞춤 목표가 그 값과 같을 때만 참이다(답이 바뀌어 규칙 목표가 달라졌으면 닫힘이 아니다).
    닫음에 「시나리오」 가 있으면(순서 묶음 영구 적자 시나리오만 닫음) 그 시나리오만 맞댄다."""
    m = 얻기(가정, ("관측", "목표영업이익률"))
    닫 = m.get("닫음") if isinstance(m, dict) else None
    if not isinstance(닫, dict) or 닫.get("규칙") != 번호:
        return False
    if 목표 is None:
        return True
    남 = m.get("목표") or {}
    return all(isinstance(남.get(s), (int, float)) and 목표.get(s) is not None and abs(float(남[s]) - float(목표[s])) <= 1e-9
               for s in 닫음시나리오(닫))


def 닫음시나리오(닫):
    """다시맞춤이 판단 모형 목표로 닫은 시나리오. 「시나리오」 칸이 없으면 세 시나리오 모두(설계도 목표에 맞춤 줄이 닿지 못해 닫은 경우)."""
    시 = (닫 or {}).get("시나리오") if isinstance(닫, dict) else None
    return [x for x in 시나리오들 if x in 시] if isinstance(시, list) and 시 else list(시나리오들)


def 규칙_목표이익률(맥, 카, 입, 맞춤=True):
    """`_목표이익률셈` 의 결과에 공개 문구의 적용 표기(`적용글`)를 붙이고, 비슷한 회사 기준의 회사 수가 분위표 공개 문턱(`공개문턱.회사`)에 못 미치면 문구의 그 숫자를 「확인 불가」 로 둔다.
    값 · 경로 · 멈춤은 셈 그대로다(문구값만 고친다)."""
    r = _목표이익률셈(맥, 카, 입, 맞춤)
    v = r["문구값"]
    if v:
        수_, 최소 = v.pop("_기저수", None), _기저최소관측(맥)
        if v.get("기저") is not None and 수_ is not None and 최소 is not None and 수_ < 최소:
            v["기저"] = None
            v["기저법"] = "운영 동종 %d곳뿐이라 싣지 않음. 비슷한 회사 통계는 %d곳 이상일 때만 싣는다" % (수_, 최소)
        v["적용글"] = _목표적용글(맥, v)
    return r


def _기저최소관측(맥):
    """비슷한 회사 통계를 공개 문구에 싣는 최소 회사 수 — 키트 분위표(`기저율표_KR.json`)에 이미 있는 `공개문턱.회사`
    (새 문턱을 만들지 않는다). 표를 못 읽으면 None(숨기지 않음)."""
    import 기저율표 as T                                     # noqa: PLC0415
    n = 수(((T.표읽기() or {}).get("공개문턱") or {}).get("회사"))
    return int(n) if n is not None else None


def _목표적용글(맥, v):
    """M-목표마진 공개 문구의 적용 표기. 이번 값에 쓰지 않았으면(권장만 · 멈춤 · 못 맞춤) 답이 반영되지 않았다고 적고,
    다시맞춤이 닫았으면 설계도 목표 셋을 이 목표로 바꾼 사실을 적는다. 답이 없으면(기본값 · 무응답) 빈 글."""
    적 = "%s" % (v.get("적용") or "")
    if 적 == 다시맞춤적용:
        닫 = 얻기(맥.가정, ("관측", "목표영업이익률", "닫음"))
        설 = ((닫 or {}).get("설계도목표") if isinstance(닫, dict) else None) or {}
        설 = 설 if isinstance(설, dict) else {}
        닫시 = 닫음시나리오(닫)
        if len(닫시) < len(시나리오들) and all(수(설.get(s)) is not None for s in 닫시):
            return (" 설계도 목표 영업이익률 %s 는 원가 순서를 지키면 영구 적자라 이 목표로 바꿨고, 나머지 시나리오는 설계도 목표를 그대로 두었습니다."
                    % " · ".join("%s %s" % (s, 꼴(설[s], "%1")) for s in 닫시))
        if all(수(설.get(s)) is not None for s in 시나리오들):
            return (" 설계도 목표 영업이익률 비관 %s · 기준 %s · 낙관 %s 를 세 시나리오 모두 이 목표로 바꿨습니다."
                    % tuple(꼴(설[s], "%1") for s in 시나리오들))
        return " 설계도 목표 영업이익률을 세 시나리오 모두 이 목표로 바꿨습니다."
    if 적 == "씀":
        return ""
    답있음 = any("%s" % (v.get(k) or "").startswith(("사람 답", "AI 대리 답")) for k in ("해자출처", "사이클출처"))
    return " 해자 · 사이클 답은 이번 값에 반영되지 않았습니다." if 답있음 else ""


def _재료없음뿐(재):
    """`_정상재료` 결과가 재료가 없어서만 비었나. 운영 동종 파일이 있는데 못 쓴 경우(읽기 실패 · 날짜 다름 · 사람이 고를 파일 여럿)와
    정상화 표 예외(도구 실패)는 자료 부족이 아니다. 그 멈춤에는 「자료없음」 을 달지 않아 투자자 모드에서도 그대로 막는다."""
    return not 재.get("운영동종못씀") and not ("%s" % (재.get("정상법") or "")).startswith("정상화 표를 못 셌다")


def _목표이익률셈(맥, 카, 입, 맞춤=True):
    """해자 · 사이클 답이 목표 영업이익률 · 수렴 속도 · 비관 바닥을 정하고, 원가 비율 줄을 그 경로에 맞춘다.
    가정에 `판단모형.사람답` 의 해자 · 사이클 칸이 없으면 값을 보이기만 한다(옛 동작).
    `맞춤` = False 면 경로까지만, 「측정」 이면 업종 기저가 없어도(기저 = 회사 정상) 맞춘 칸을 낸다(사후 대조 셈 전용. 가정에 쓰지 않는다)."""
    문 = 카["문턱"]
    켜짐 = 입.값("해자사이클칸", 해자사이클칸있나(맥.가정))
    창카 = next((c for c in 맥.표["카드"] if c["번호"] == 문["소멸카드"]), None)
    해자, 해출, 경 = _해자(맥, 입, 창카["문턱"]["해자기본"] if 창카 else 문["해자기본"])
    사, 사출, 경2, 도구 = _사이클(맥, 입, 출처=True)
    경 = 경 + 경2
    사 = bool(사)
    if 사출 == "도구 판정 재료 없음":
        경.append("사이클 판정 재료가 없어 사이클 아님으로 본다")
    소멸 = 창카["문턱"]["해자소멸"].get(해자) if 창카 else None
    재 = _정상재료(맥, 입, 문, 사)
    영구 = {s: (수(입.엔(s, "요약", "영구기간영업이익률")) if 입.엔진됨() else None) for s in 시나리오들}
    문구값 = {"해자": 해자, "해자출처": 해출, "사이클": "예" if 사 else "아니오", "사이클출처": 사출,
           "정상": 재.get("정상"), "정상법": 재.get("정상법"), "기저": 재.get("기저"), "기저법": 재.get("기저법"),
           "목표비관": None, "목표기준": None, "목표낙관": None, "로": None, "소멸": 소멸, "바닥": None,
           "적용": ("씀" if 카["쓰기"] == "가정칸" else "권장만") if 켜짐 else "권장만(가정에 해자 · 사이클 답 칸이 없다)",
           "영구비관": 영구["비관"], "영구기준": 영구["기준"], "영구낙관": 영구["낙관"], "_기저수": 재.get("기저수")}
    if 사출.startswith("사람") and not 사 and 도구:              # 도구는 사이클인데 사람은 아니라 했다. 경보로 넘기지 않고 사람 재확인을 받는다
        return _결과("멈춤: 지난 실적은 사이클 모양이다(도구 판정 사이클). 사람 답 「아니오」 를 다시 확인받는다(사람 재확인)",
                   {"해자": 해자, "사이클": 사, "도구사이클": 도구}, 경보=경, 문구값=dict(문구값, 적용="멈춤(사람 재확인)"), 멈춤=True)
    if 재.get("운영동종못씀"):
        경.append(재["기저법"])
    if 재.get("정상") is None:
        return _결과("회사 정상 이익을 못 세웠다(관측 %s해 · %s)" % (재.get("해수", 0), "운영 동종 파일 %d개 안 씀. 까닭은 경보" % len(재["운영동종못씀"])
                                                         if 재.get("운영동종못씀") else "운영 동종 없음"),
                   {"해자": 해자, "사이클": 사}, 경보=경, 문구값=문구값, 멈춤=켜짐,
                   자료없음=_재료없음뿐(재) and "구하지 못한 자료: 회사 정상 이익률을 세울 만큼의 지난 실적(관측 %s해)과 비슷한 회사 영업 자료. "
                          "그래서 영구기간 목표 영업이익률은 규칙으로 정하지 않았고 가정에 적힌 이익률 경로를 그대로 두었습니다." % 재.get("해수", 0))
    정, 기 = 재["정상"], 재["기저"]
    기저없음 = 기 is None
    if 기저없음:
        경.append("업종 기저율(업종 이익률 분포 중앙) 확인 불가. 대용을 만들지 않는다. 목표 이익률은 보이기만 하고 가정 칸을 쓰지 않는다")
    경.append("업종 상한(q90) 재료 없음. 목표 이익률 상한을 두지 않았다")
    if 사:                                                   # 사이클 회사의 기준은 정상 이익(완결 사이클 평균). 해자 감액을 겹치지 않는다
        목 = 정
    else:
        밑 = 정 if 기저없음 else 기
        if 정 < 밑:
            목 = 정 + 문["하한가중"] * (밑 - 정)
            if 해자 == "넓음":
                경.append("해자 답과 실적이 맞지 않는다(넓음인데 회사 정상 이익률이 기저 아래)")
        else:
            목 = 밑 + 문["해자가중"][해자] * (정 - 밑)
    블 = 재.get("블록평균") or []                             # 비관 · 낙관 폭은 정상 이익에 앵커(설계 4절)
    if len(블) >= 2:
        비, 낙 = min(블), max(블)
    else:
        비 = 정 - (정 - 재["최저"]) * 문["비관가중"] if 재.get("최저") is not None else 정
        낙 = 정 + (재["최고"] - 정) * 문["비관가중"] if 재.get("최고") is not None else 정
    날목표 = {"비관": min(비, 목), "기준": 목, "낙관": max(낙, 목)}
    목표 = {s: max(문["영구하한"], v) for s, v in 날목표.items()}
    if 사:
        로 = 문["사이클로"]
    else:
        덧 = 얻기(맥.가정, ("메타", "생애주기", "덧표지"))
        덧 = ["%s" % x for x in 덧] if isinstance(덧, list) else []
        형 = next((문["덧표지형"][x] for x in 덧 if x in 문["덧표지형"]), "그밖")
        로 = 문["로형"][형]
        if 해자 == "없음":
            로 = min(로, 문["없음로상한"])
    문구값.update(목표비관=목표["비관"], 목표기준=목표["기준"], 목표낙관=목표["낙관"], 로=로)
    if 켜짐 and 다시맞춤닫음(맥.가정, 카["번호"], 목표):      # 사전컴파일 다시맞춤이 이 목표로 영구 이익률을 닫았다(관측.목표영업이익률.닫음)
        문구값["적용"] = 다시맞춤적용
    if not 입.엔진됨():
        return _결과("엔진이 안 돌아 경로를 못 셌다", {"목표": 목표}, 경보=경, 문구값=문구값, 멈춤=켜짐)
    e = 입.열()
    속 = e["속성"]
    끝실 = e["자리"].get("FY실적.끝")
    o0 = 수((입.엔("기준", "2.DCF", "15") or {}).get(끝실))
    매0 = 수((입.엔("기준", "2.DCF", "11") or {}).get(끝실))
    if not 매0 or o0 is None:
        return _결과("마지막 실적 회계연도 영업이익률을 못 셌다", {"목표": 목표}, 경보=경, 문구값=문구값, 멈춤=켜짐)
    m0 = o0 / 매0
    t0 = 속[끝실]["시작"] + 속[끝실]["년"]
    예측 = [c for c in e["열"] if 속[c].get("구분") == "예측"]
    τ = {c: 속[c]["시작"] + 속[c]["년"] - t0 for c in 예측}
    근거리 = [c for c in 예측 if τ[c] <= 문["근거리년"] + 1e-9]   # 첫 두 해는 실적 · 추세(기존 칸)에서 잇는다. 쓰지 않는다
    뒤 = [c for c in 예측 if c not in 근거리]
    상세 = [c for c in 뒤 if 속[c].get("구간") != "수렴"]
    수렴 = [c for c in 뒤 if 속[c].get("구간") == "수렴"]
    영구열 = e["자리"].get("영구")
    바닥열 = 상세[0] if 사 and 상세 and 재.get("최저") is not None else None   # 사이클 비관 저점은 근거리 창 뒤 첫 해(한 해)
    경로, 출발 = {}, {}
    for s in 시나리오들:
        T = 목표[s]
        if 근거리:
            c0 = 근거리[-1]
            o, m = 수((입.엔(s, "2.DCF", "15") or {}).get(c0)), 수((입.엔(s, "2.DCF", "11") or {}).get(c0))
            ms, τs = ((o / m) if m and o is not None else m0), τ[c0]
        else:
            ms, τs = m0, 0.0
        출발[s] = ms
        p = {}
        for c in 상세:
            if 바닥열 and s == "비관" and τ[c] >= τ[바닥열]:
                p[c] = T + (재["최저"] - T) * 로 ** (τ[c] - τ[바닥열])
            else:
                p[c] = T + (ms - T) * 로 ** (τ[c] - τs)
        끝 = p[상세[-1]] if 상세 else ms
        for i, c in enumerate(수렴, 1):
            p[c] = 끝 + (T - 끝) * i / len(수렴)
        if 영구열:
            p[영구열] = T
        경로[s] = p
    if 바닥열:
        문구값["바닥"] = 재["최저"]
    값 = {"해자": 해자, "사이클": 사, "정상": 정, "기저": 기, "출발": m0, "근거리끝": 출발, "목표": 목표, "로": 로, "소멸": 소멸,
         "경로": 경로, "최저": 재.get("최저"), "최고": 재.get("최고"), "해수": 재.get("해수")}
    창 = (수(입.가("기간", "상세추정연수")) or 0) + (수(입.가("기간", "수렴연수")) or 0)
    if 소멸 and 창 < 소멸:
        경.append("예측 창 %d년이 해자 소멸 기간 %d년보다 짧다(창 연장은 J14 · `연장.py`)" % (창, 소멸))
    if not 켜짐:
        return _결과("권장만. 목표 이익률 기준 %s(해자 %s · %s)" % (꼴(목, "%1"), 해자, 해출), 값, 경보=경, 문구값=문구값)
    if m0 > 0 and any(v <= 문["영구하한"] for v in 날목표.values()):   # 이익 나는 계속기업에 영구 이익률 0 을 두지 않는다
        return _결과("멈춤: 마지막 실적 이익률 %s 인데 영구기간 목표 이익률이 하한(%s) 이하다. 구조 단절이면 단절 뒤 관측만 쓴다(관측.구조블록시작연도)"
                   % (꼴(m0, "%1"), 꼴(min(날목표.values()), "%1")), 값, 경보=경, 문구값=dict(문구값, 적용="멈춤"), 멈춤=True)
    if not 맞춤:
        return _결과("권장만. 목표 이익률 기준 %s(해자 %s · %s)" % (꼴(목, "%1"), 해자, 해출), 값, 경보=경, 문구값=문구값)
    if 기저없음 and 맞춤 != "측정":
        # 다시맞춤이 순서 묶음 영구 적자 시나리오만 이 목표로 닫았으면(`다시맞춤닫음` · 닫음 「시나리오」) 적용과 자료없음 글이 그 사실을 적는다
        닫시 = 닫음시나리오(얻기(맥.가정, ("관측", "목표영업이익률", "닫음"))) if 문구값["적용"] == 다시맞춤적용 else []
        return _결과("권장만. 업종 기저율 확인 불가(목표 기준 %s 는 기저 = 회사 정상으로 본 값)" % 꼴(목, "%1"), 값, 경보=경,
                   문구값=dict(문구값, 적용=다시맞춤적용 if 닫시 else "권장만(업종 기저율 확인 불가)"), 멈춤=True,
                   자료없음=_재료없음뿐(재) and "구하지 못한 자료: 같은 업종 회사들의 영업이익률 분포. " + (
                       "그래서 목표 영업이익률은 권장만 냈고, 원가 순서를 지키면 영구 적자가 되는 %s 시나리오만 이 목표(지난 실적으로 셈한 값)로 맞췄습니다. "
                       "나머지 시나리오는 가정에 적힌 이익률 경로를 그대로 두었습니다." % " · ".join(닫시) if 닫시 else
                       "그래서 목표 영업이익률은 권장만 냈고 가정에 적힌 이익률 경로를 그대로 두었습니다."))
    칸값, 공통, 못 = _맞추기(맥, {s: {c: v for c, v in p.items()} for s, p in 경로.items()}, 문)
    if 못:
        return _결과("못 맞춤: %s. 쓰지 않는다" % 못, 값, 경보=경 + [못], 문구값=dict(문구값, 적용="못 맞춤"), 멈춤=True)
    시험 = copy.deepcopy(맥.가정)
    쓸 = []
    for r in sorted({k[0] for k in 칸값}):
        if r in 공통:
            줄 = {s: dict(얻기(맥.가정, ("가정", r, "공통"))) for s in 시나리오들}
            for (rr, s, c), v in 칸값.items():
                if rr == r:
                    줄[s][c] = v
            쓸.append([["가정", r], 줄])
        else:
            쓸 += [[["가정", r, s, c], v] for (rr, s, c), v in sorted(칸값.items()) if rr == r]
    for 자리, v in 쓸:
        놓기(시험, 자리, copy.deepcopy(v))
    전부, _오 = 맥.엔진(시험)
    주 = {s: 수(전부[s]["요약"]["주당가치"]) for s in 시나리오들} if 전부 else {}
    값["맞춘주당가치"] = 주
    if m0 > 0 and any(v is not None and v < 0 for v in 주.values()):
        return _결과("멈춤: 이익 나는 계속기업인데 맞춘 경로의 주당가치가 음수다(%s)" % " · ".join(
            "%s %s" % (s, 꼴(주[s], "n0")) for s in 시나리오들 if 주.get(s) is not None),
            값, 경보=경, 문구값=dict(문구값, 적용="멈춤"), 멈춤=True)
    return _결과("목표 이익률 경로에 원가 비율 줄을 맞춤(%d칸)" % len(칸값), 값, 쓸, 경, 문구값)


def 규칙_회전일수(맥, 카, 입):
    n = int(카["문턱"]["년"])
    해들 = _실적FY(입)[-n:]
    e = 입.열()
    사 = _사이클(맥, 입)
    사글 = {True: "사이클", False: "사이클 아님", None: "재료 없음"}[사]
    쓸, 값, 문구값 = [], {}, {"해수": len(해들), "사이클": 사글}
    첫 = e["자리"].get("예측.첫") if e else None
    기준일 = e["자리"].get("기준일") if e else None
    예측 = [c for c in e["열"] if e["속성"][c].get("구분") == "예측"] if e else []
    for 가줄, 엔줄 in (("178", "21"), ("182", "22"), ("186", "23")):
        행 = 입.엔("기준", "9.WC", 엔줄) or {}
        규 = _중앙([수(행.get(c)) for c in 해들])
        시작 = 수(행.get(기준일)) if 기준일 else None
        값[가줄] = {"중앙": 규, "실적끝": 시작}
        문구값["규칙" + 가줄] = 규
        문구값["적용" + 가줄] = _첫값(맥, 가줄, 첫)
        if 규 is None or 사 is not False or 시작 is None or not 예측:
            continue
        m = len(예측)
        경로 = {c: (시작 + (규 - 시작) * i / (m - 1)) if m > 1 else 시작 for i, c in enumerate(예측)}
        경로["TV"] = 규
        쓸 += [[자리, 경로[자리[3]]] for 자리 in _줄칸(맥, 가줄) if 자리[3] in 경로]
    if 사 is not False:
        판 = "%s라 권장만(국면 권고 값을 시나리오에 옮기는 일은 사람 · 다른 규칙)" % 사글
    else:
        판 = "실적 %d해 중앙 · 첫 열 실적 이음" % len(해들) if 해들 else "실적 재료 없음"
    return _결과(판, 값, 쓸, 문구값=문구값)


def 규칙_비지배(맥, 카, 입):
    배 = 카["문턱"]["배율"]
    e = 입.열()
    원 = 입.가("원천", "57") or {}
    기 = e["자리"].get("기준일") if e else None
    장 = 수(원.get(기)) if isinstance(원, dict) and 기 else None
    if not 장:
        return _결과("해당 없음(비지배 장부 0 · 없음)", 문구값={"장부": 장, "배율": None, "차감": 0.0 if e else None})
    지금 = 얻기(맥.가정, ("시점가정", "220"))
    지 = 지금.get("기준") if isinstance(지금, dict) else (None if 지금 is 없음 else 지금)
    지배 = 1.0 if 지 is None else 수(지)
    쓸 = [[자리, 배] for 자리 in _시점칸(맥, "220")]
    return _결과("장부 × %s 차감" % 배, {"배율": 배}, 쓸,
               문구값={"장부": 장, "배율": 지배, "차감": (장 * 지배) if 지배 is not None else None})


def 규칙_전환증권(맥, 카, 입):
    목 = 입.가("관측", "전환증권") or []
    목 = [x for x in (목 if isinstance(목, list) else []) if isinstance(x, dict)]
    if not 목:
        return _결과("해당 없음", 문구값={"건수": 0, "판정": "해당 없음"})
    경 = 카["문턱"]["경계"]
    판들 = []
    for x in 목:
        종, 전 = 수(x.get("평가기준일종가")), 수(x.get("전환가"))
        if not 종 or not 전:
            판들.append(카["실패시보수기본"]["값"])
            continue
        m = 종 / 전 - 1
        판들.append("전환" if m > 경 else ("부채" if m < -경 else "두 값 공개 · 낮은 값"))
    return _결과(" · ".join(판들), {"판정": 판들}, 문구값={"건수": len(목), "판정": " · ".join(판들)})


def 규칙_비영업지분(맥, 카, 입):
    원 = 입.가("관측", "종속기업")
    목 = [x for x in (원 if isinstance(원, list) else []) if isinstance(x, dict)]
    시 = sum(1 for x in 목 if x.get("상장") and 수(x.get("시가총액")) is not None)
    판 = "해당 없음" if not 목 else "상장 시가 %d건 · 나머지 장부" % 시
    return _결과(판, {"시가": 시}, 문구값={"건수": len(목), "시가": 시, "장부": len(목) - 시, "할인": 카["문턱"]["지주할인"]})


def _k범위(k지평, 문=None):
    """셋째 해부터 k_h 의 범위 글(「0.20」 · 「0.20 ~ 0.35」). 없으면 확인 불가. 모든 해가 문턱 하한 · 상한에 걸렸으면 그 사실을 붙인다(「0.20(정한 하한)」)."""
    vs = [v for h, v in sorted((k지평 or {}).items()) if int(h) >= 3]
    if not vs:
        return "확인 불가"
    lo, hi = min(vs), max(vs)
    글 = "%.2f" % lo if abs(hi - lo) < 0.005 else "%.2f ~ %.2f" % (lo, hi)
    걸 = _k문턱걸림(k지평, 문)
    return 글 + ("(정한 하한)" if 걸 == "k하한" else "(정한 상한)" if 걸 == "k상한" else "")


def _k문턱걸림(k지평, 문):
    """셋째 해부터 k_h 가 모두 문턱 「k하한」 또는 「k상한」 에 걸렸으면 그 문턱 이름(값을 자료가 아니라 문턱이 정했다). 아니면 None."""
    vs = [v for h, v in sorted((k지평 or {}).items()) if int(h) >= 3]
    if not vs or not isinstance(문, dict):
        return None
    for 이름 in ("k하한", "k상한"):
        t = 수(문.get(이름))
        if t is not None and all(abs(v - t) < 1e-12 for v in vs):
            return 이름
    return None


def 문턱강도(카, 이름):
    """값을 정한 문턱(「k하한」 따위)의 근거 강도 — 카드 출처 가운데 그 문턱을 적은 줄의 확인 상태로 낮춘다(새 문턱 · 새 판정 없음).
    원문 · 초록 확인이면 카드 강도 그대로, 그 밖(확인 못 함 · 근거 없음(정한 값) …)이면 「약」. 그 문턱을 적은 출처 줄이 없으면 카드 강도."""
    머 = re.sub(r"\s+", "", "%s" % 이름)
    줄 = next((x for x in 카.get("출처") or [] if isinstance(x, dict) and re.sub(r"\s+", "", "%s" % x.get("글")).startswith(머)), None)
    if 줄 is None:
        return 카["근거강도"]
    return 카["근거강도"] if "%s" % 줄.get("확인") in ("원문 확인", "초록 확인") else "약"


def _답출처글(맥, 키, 근거경로):
    """투자자 질문 답 파일의 답한 이(「AI 대리 답」 · 「사람 답」). 근거가 없으면 「근거 없음」."""
    if not 근거경로:
        return "근거 없음"
    import 닫힘판정 as _닫                                   # noqa: PLC0415
    누 = _닫.답한이(os.path.join(맥.회차, "%s" % 근거경로), _닫.질문번호(키))
    return "AI 대리 답" if 누 == _닫.대리표지 else "사람 답"


def 규칙_기저율보정(맥, 카, 입):
    """사람 매출 성장 답을 기저율 쪽으로 당기고 구분 줄로 옮긴다(셈은 `기저율보정.py`). 답이 없으면 칸을 쓰지 않는다(옛 동작)."""
    보 = _보정()
    고름 = 입.값("선택", _선택(맥, 카))
    _보정입력(맥, 입)
    if not 입.엔진됨():
        return _결과("엔진이 돌지 않아 보정을 못 셌다", 멈춤=True, 문구값={"적용": 고름})
    요 = 보.셈(맥.가정, 맥.가정경로, 맥.표, 엔진=_엔진부름(맥))
    for k, v in 요["원료"].items():
        입.입력["원료:" + k] = v
    사, 부 = 요["사람"], 요["부류"]
    입.값("부류", {k: 부.get(k) for k in ("출처", "이름", "관측수", "q", "기저", "연기저")})
    입.값("k", 요["k"])
    입.값("k지평", {"%d" % h: v for h, v in sorted((요.get("k지평") or {}).items())})
    입.값("사람값", 사["사람값"])
    입.값("닻", {"%d" % t: 요["닻"].get(t) for t in (1, 2)})
    두 = 보.두값(요)
    문구값 = {"적용": 고름, "사람": 사["사람값"], "답꼴": 사["답꼴"] or "답 없음", "부류": 부.get("이름"), "기저": 부.get("기저"),
            "k": 요["k"], "k범위": _k범위(요.get("k지평"), 카["문턱"]), "보정": 요["보정값"], "엔진첫": 요["엔진"].get("첫해"), "엔진뒤": 요["엔진"].get("뒤"),
            "V엔진": 두["엔진"], "V보정": 두["보정"][1], "V사람": 두["사람"],
            "답출처": _답출처글(맥, "매출성장", 사.get("근거")) if 사["있음"] else "답 없음",
            "적용글": " 이 답은 이번 값에 반영되지 않았습니다." if 사["있음"] and 카["쓰기"] != "가정칸" else ""}
    경보 = list(사["경보"])
    if not 사["있음"]:
        return _결과("사람 답 없음. 칸을 쓰지 않는다(옛 동작)", {"적용": 고름}, 문구값=문구값)
    if 사["멈춤"] or 사["사람값"] is None:
        return _결과(사["판정"], {"적용": 고름}, 멈춤=True, 경보=경보, 문구값=문구값)
    한 = 요["변형"].get(고름) or {}
    if 한.get("오류"):
        return _결과("%s 배선 실패: %s" % (고름, 한["오류"]), {"적용": 고름}, 멈춤=True, 경보=경보, 문구값=문구값)
    if 고름 != "미적용" and 요["보정값"] is not None and abs(사["사람값"] - 부["기저"]) > 0:
        쪽 = "높게" if 사["사람값"] > 부["기저"] else "낮게"
        경보.append("보정값이 사람 답보다 기저 쪽이다. 사람 답을 기저보다 %s 잡았다. 보정값 %s · 사람 답 %s · 기저 %s"
                  % (쪽, 꼴(요["보정값"], "%1"), 꼴(사["사람값"], "%1"), 꼴(부["기저"], "%1")))
    if 고름 == "미적용" and 요["보정값"] is not None and abs(사["사람값"] - 부["기저"]) > 0:
        경보.append(카["덮어쓸때경고"].replace("높게(낮게)", "높게" if 사["사람값"] > 부["기저"] else "낮게")
                  .replace("낙관(비관)", "낙관" if 사["사람값"] > 부["기저"] else "비관"))
    값 = {"적용": 고름, "목표": {("%s" % k): v for k, v in (한.get("목표") or {}).items()}, "사람값": 사["사람값"], "보정값": 요["보정값"],
         "k": 요["k"], "k지평": {"%d" % h: v for h, v in sorted((요.get("k지평") or {}).items())}, "기저": 부.get("기저"), "주당가치": {"엔진": 두["엔진"], "보정": 두["보정"][1], "사람": 두["사람"]},
         "값정한문턱": _k문턱걸림(요.get("k지평"), 카["문턱"])}
    return _결과("%s · 사람 답 %s · 보정값 %s" % (고름, 꼴(사["사람값"], "%1"), 꼴(요["보정값"], "%1")), 값,
               쓸칸=요["선택칸"], 경보=경보, 문구값=문구값)


_등급 = re.compile(r"(?<![A-Za-z])(AAA|AA[+\-0]?|A[+\-0]?|BBB[+\-0]?|BB[+\-0]?|B[+\-0]?|CCC)(?![A-Za-z])")


def 규칙_Kd등급(맥, 카, 입):
    공 = 입.가("관측", "신용등급")
    글 = " ".join("%s" % x for x in (입.가("WACC근거", "21") or []))
    m = _등급.search(json.dumps(공, ensure_ascii=False) if 공 else 글)
    if 공:
        경로 = "공시"
    elif m and re.search(r"공시|신용평가|평가사", 글):
        경로 = "공시(근거 글)"
    else:
        경로 = "합성"
    W = 입.가("WACC", "예측기간") or {}
    세전 = 수(W.get("회사채수익률"))
    if 세전 is None:
        rf = 수(W.get("Rf"))
        if rf is None and 수(W.get("국채수익률")) is not None:
            rf = 수(W.get("국채수익률")) - (수(W.get("부도스프레드")) or 0.0)
        세전 = (rf + 수(W.get("스프레드"))) if rf is not None and 수(W.get("스프레드")) is not None else None
    t = 수(W.get("한계세율"))
    kd = 세전 * (1 - t) if 세전 is not None and t is not None else None
    return _결과("%s 경로" % 경로, {"경로": 경로, "등급": m.group(1) if m else None},
               문구값={"경로": 경로, "등급": m.group(1) if m else "확인 불가", "kd": kd})


def _βU행키(z):
    return "%s" % (z.get("종목코드") or z.get("티커") or z.get("회사명") or "")


def βU표요약(이름, d):
    """C2 βU 표 하나(`_raw/peers/βU_*.json`)를 C2 요약(`C2_CP2_βU요약.json`)과 같은 꼴로 줄인다. 꼴이 아니면 None.
    본값 표본은 조립기 `대체순서` 가 받은 행과 같다(구분이 있으면 핵심 행, 본값에서 빠지지 않고 βU_본 이 선 회사).
    업종 · 대상 자체 후보는 그 파일 `본값.순서.후보` 를 그대로 쓴다. J21 의 둘째 자리와 `βU요약.py`(C2 가 요약을 짓는 도구)가 함께 쓴다.
    돌려줌: (요약 dict(+ `_출처`) 또는 None, 표의 핵심 행 키 집합, 이 표가 병합 입력으로 삼은 파일 이름 집합)."""
    if not isinstance(d, dict) or not isinstance(d.get("본값"), dict):
        return None, set(), set()
    표 = [z for z in d.get("표") or [] if isinstance(z, dict)]
    핵 = [z for z in 표 if z.get("핵심")] if any(z.get("구분") for z in 표) else 표
    본 = [z for z in 핵 if not z.get("본값제외") and isinstance(z.get("βU_본"), (int, float))]
    r2 = [z["R2"] for z in 본 if isinstance(z.get("R2"), (int, float))]
    순 = d["본값"].get("순서") or {}
    후 = 순.get("후보") or {}
    업, 대 = 후.get("업종") or {}, 후.get("대상자체") or {}
    # 경로별 현금보정 상태(조립기가 후보마다 단 칸, 없으면 순서 전체의 칸). J21 이 βU 를 쓸 때 근거 10 에 기계 표식으로 단다
    현 = {경: (후.get(키) or {}).get("현금보정") or 순.get("현금보정") for 경, 키 in (("본값", "본값"), ("업종", "업종"), ("대상회귀", "대상자체"))}
    대캡 = (d["본값"].get("대상자체") or {}).get("시가총액") if isinstance(d["본값"].get("대상자체"), dict) else None
    머 = d.get("머리") if isinstance(d.get("머리"), dict) else {}
    # 동종 규모 재료는 대상 시가총액의 통화로 맞춘다(βU본값.동종규모 와 같은 환산 · 표 머리의 평가기준일 환율). 통화가 다른데 환율이 없으면 None
    import βU본값 as _B
    규 = _B.동종규모(본, d["본값"].get("대상자체"), None, 머.get("환율")) if 대캡 else None
    _대통 = 규.get("대상통화") if 규 else None
    동캡 = [z.get("시가총액") if (not 규 or _B.시총통화(z) == _대통) else ((x * 대캡) if isinstance(x, (int, float)) else None)
          for z, x in zip(본, 규["비들"] if 규 else [None] * len(본))]
    입력 = {os.path.basename("%s" % x.get("파일")) for x in 머.get("입력") or [] if isinstance(x, dict) and x.get("파일")}
    return ({"핵심": {"표본수": len(본), "βU": statistics.median(z["βU_본"] for z in 본) if 본 else None,
                     "R2중앙": statistics.median(r2) if r2 else None},
             "축소기본값": {"업종": 업.get("값"), "업종판일": 업.get("판")},
             "대상자체": {"βU_본": 대.get("값") if 대.get("쓸수있나", True) else None},
             # 동종 규모 재료(같은 βU 표의 시가총액 칸 · 대상 통화로 맞춘 값). 대상 시가총액이 없으면 규모를 보지 않는다
             "규모": dict({"대상시가총액": 대캡, "동종시가총액": 동캡}, **({"환산": 규["환산"]} if 규 and 규.get("환산") else {})),
             "현금보정": 현,
             "_출처": 이름}, {_βU행키(z) for z in 표 if z.get("핵심")}, 입력)


def βU표정본(받은, 명단):
    """C2 βU 표 여럿 가운데 정본 하나를 고른다. βU 표 정본을 정하는 곳은 여기 하나다(J21 둘째 자리 · `βU요약.py` 가 함께 쓴다).
    받은: [(요약, 핵심 행 키 집합, 병합 입력 이름 집합)] (`βU표요약`). 명단: C1 `peers/핵심표본.json` 핵심[] 회사 키 집합(없으면 빈 집합).
    차례: (1) 명단이 있으면 핵심 행이 명단과 같은 표만 남긴다. 명단이 없으면 받은 표 전부.
    (2) 남은 표 가운데 다른 남은 표(`peer_병합.py` 산출)가 머리 `입력` 으로 삼은 표는 뺀다. 병합 표가 그 입력을 한 표로 합친 정본이다(C2 지시서 「한 βU 표와 본값」).
    (3) 그래도 둘 이상이고 본값 · 결정계수 · 후보가 서로 갈리면 확인 불가.
    돌려줌: (요약 또는 None, 까닭 글 또는 None)."""
    if not 받은:
        return None, None
    if 명단:
        고를 = [x for x in 받은 if x[1] == 명단]
        if not 고를:
            return None, "C1 핵심 표본(%d곳)과 핵심 행이 같은 βU 표가 없다(%s)" % (len(명단), " · ".join(x[0]["_출처"] for x in 받은))
    else:
        고를 = list(받은)
    병합입력 = set().union(*(x[2] for x in 고를))
    남 = [x for x in 고를 if os.path.basename(x[0]["_출처"]) not in 병합입력]
    고를 = 남 or 고를

    def 뜻(x):
        return json.dumps({k: x[0][k] for k in ("핵심", "축소기본값", "대상자체")}, sort_keys=True, default=str)
    if len({뜻(x) for x in 고를}) > 1:
        return None, "βU 표 %d개가 서로 갈린다(%s). C2 가 정한 핵심 표본 파일을 가릴 근거가 없다" % (len(고를), " · ".join(x[0]["_출처"] for x in 고를))
    return 고를[0][0], None


def _βU표재료(입):
    """J21 재료의 둘째 자리. C2 요약(`C2_CP2_βU요약.json`)이 없을 때 C2 조립기 산출 `_raw/peers/βU_*.json` 을 읽는다.
    발동장부 지문이 맞는 파일만 받는다(`입.원(…, 지문검사=True)` · C2 요약과 같은 규칙). 표 하나의 요약은 `βU표요약`,
    정본 고르기는 `βU표정본`(C1 핵심 명단과 핵심 행이 같은 표 · 병합 표가 입력으로 삼은 표는 빼고 · 그래도 갈리면 확인 불가).
    돌려줌: (C2 요약과 같은 꼴의 dict(+ `_출처`) 또는 None, 까닭 글)."""
    받은 = []
    for 이름 in 입.무늬(os.path.join("peers", "βU_*.json")):
        이름 = 이름.replace(os.sep, "/")
        x = βU표요약(이름, 입.원(이름, 지문검사=True))
        if x[0] is not None:
            받은.append(x)
    if not 받은:
        return None, None
    c1 = 입.원(os.path.join("peers", "핵심표본.json").replace(os.sep, "/"), 지문검사=True)
    명단 = {_βU행키(z) for z in (c1 or {}).get("핵심") or [] if isinstance(z, dict)} if isinstance(c1, dict) else set()
    명단.discard("")
    return βU표정본(받은, 명단)


def 규칙_예측베타(맥, 카, 입):
    문 = 카["문턱"]
    lo, hi = 문["띠"]
    적용 = 수(입.가("WACC", "예측기간", "베타u"))
    맡칸 = [["WACC", "예측기간", "베타u"]] if 적용 is not None else []     # 멈춤이어도 덮어쓰기 · 사람 답이 가는 칸
    요 = None
    for 이름 in 카.get("재료지문") or []:
        요 = 입.원(이름, 지문검사=True)
    표까닭 = None
    if not isinstance(요, dict):
        요, 표까닭 = _βU표재료(입)
    if not isinstance(요, dict):
        인정 = next((v for k, v in 입.입력.items() if k.startswith("원료인정:")), None)
        까닭 = 표까닭 or 인정 or "파일 없음"
        # 재료 파일이 아예 없을 때만 「구할 수 없는 자료」 부류다. 지문 불일치(인정 안 됨) · βU 표가 서로 갈림은 확인 실패라 그대로 막는다
        없음글 = None if (표까닭 or 인정) else (
            "구하지 못한 자료: 비슷한 회사들의 주가로 잰 빚 영향을 뺀 베타 표. 그래서 예측기간 빚 영향을 뺀 베타는 규칙으로 고르지 않았고 %s"
            % ("가정에 적힌 값 %s를 그대로 두었습니다." % 꼴(적용, "f3") if 적용 is not None else "가정 칸도 비어 있습니다."))
        return _결과("재료 없음 · 인정 안 됨(%s). 확인 불가 멈춤" % 까닭, 문구값={"경로": "재료 없음", "규칙": None, "적용": 적용},
                   경보=[] if 적용 is None or lo <= 적용 <= hi else ["지금 βU 가 띠 밖이다"], 멈춤=True, 칸=맡칸, 자료없음=없음글)
    T = "%s" % (입.가("메타", "평가기준일") or "")
    def 업종():
        판일 = None
        for 키 in 문["업종판키"]:
            판일 = 판일 or (요.get("축소기본값") or {}).get(키) or 요.get(키)
        if not 판일 or not T or "%s" % 판일 > T:
            return None, "업종 βU 판 시점 확인 불가" if not 판일 else "업종 βU 판이 평가기준일 뒤"
        return 수((요.get("축소기본값") or {}).get("업종")), ""
    핵 = 요.get("핵심") or {}
    # 표본 설명력: 본값 표본의 회귀 결정계수 중앙값(C2 요약 `핵심.R2중앙`)이 문턱 밑이면 본값 경로를 건너뛴다(βU본값.대체순서 와 같은 규칙)
    r2중, r2문 = 수(핵.get("R2중앙")), 문.get("본값결정계수중앙")
    설명력낮음 = r2중 is not None and r2문 is not None and r2중 < r2문
    입.값("본값R2중앙", r2중)
    # 동종 규모: 본값 표본의 시가총액 ÷ 대상 시가총액이 규모비 밑인 곳이 소형다수비를 넘으면(과반) 본값 경로를 건너뛴다(βU본값.동종규모 와 같은 규칙).
    # 재료는 C2 요약의 `규모`(또는 `핵심.규모`) · βU 표의 시가총액 칸을 대상 통화로 맞춘 값(`βU표요약`). 대상 시가총액이 없으면 규모를 보지 않는다
    규재 = 요.get("규모") if isinstance(요.get("규모"), dict) else (핵.get("규모") if isinstance(핵.get("규모"), dict) else {})
    대캡 = 수(규재.get("대상시가총액"))
    동캡 = [수(c) for c in (규재.get("동종시가총액") or [])]
    규비, 다비 = 문.get("규모비"), 문.get("소형다수비")
    소형다수, 규모글, 작은 = False, None, 0
    if 대캡 and 대캡 > 0 and 동캡 and 규비 is not None and 다비 is not None:
        작은 = sum(1 for c in 동캡 if c is not None and c > 0 and c / 대캡 < 규비)
        소형다수 = 작은 / len(동캡) > 다비
        규모글 = "동종 다수가 대상보다 훨씬 작음(본값 표본 %d곳 가운데 %d곳이 대상 시가총액의 %s배 미만)" % (len(동캡), 작은, 꼴(규비, "f2"))
    입.값("동종규모", {"대상": 대캡, "동종": 동캡})

    def 본값():
        if (핵.get("표본수") or 0) < 문["본값최소"]:
            return None, "본값 표본 부족"
        if 설명력낮음:
            return None, "표본 설명력 낮음: 결정계수 중앙값 %s < %s" % (꼴(r2중, "f2"), 꼴(r2문, "f2"))
        if 소형다수:
            return None, 규모글
        return 수(핵.get("βU")), ""
    길들 = {"본값": 본값,
          "업종": 업종,
          "대상회귀": lambda: (수((요.get("대상자체") or {}).get("βU_본")), "")}
    후보 = {"본값": 수(핵.get("βU")), "업종": 업종()[0], "대상회귀": 길들["대상회귀"]()[0]}
    재출 = 요.get("_출처") or 카["재료지문"][0]
    # 동종 벌어짐: 본값 중앙값이 대상 자체 회귀 · 업종 βU 와 벌어짐폭 넘게 다르면 경로는 그대로 두고 경보 · 사람경보에 남긴다
    폭 = 문.get("벌어짐폭")
    벌어짐 = [{"이름": 말, "값": 후보[k], "차": 후보[k] - 후보["본값"]} for k, 말 in (("대상회귀", "대상 자체 회귀"), ("업종", "업종"))
           if 폭 is not None and 후보["본값"] is not None and 후보[k] is not None and abs(후보[k] - 후보["본값"]) > 폭]
    벌어짐글 = ("동종 βU 와 대상 · 업종 βU 가 크게 다름(동종 본값 중앙값 %s · %s · 폭 %s)" % (
        꼴(후보["본값"], "f3"), " · ".join("%s %s" % (x["이름"], 꼴(x["값"], "f3")) for x in 벌어짐), 꼴(폭, "f2"))) if 벌어짐 else None
    덧값 = {"소형다수": 소형다수, "규모글": 규모글, "벌어짐": 벌어짐, "벌어짐글": 벌어짐글}
    건넘 = []
    경보 = []
    for 이름 in 문["경로순서"]:
        v, 왜 = 길들[이름]()
        if v is not None and lo <= v <= hi:
            쓸 = [[["WACC", "예측기간", "베타u"], v]] if 적용 is not None else []     # 영구기간 칸은 `실행` 이 구조 선언(같음선언)으로 붙인다
            if 이름 == "본값" and r2중 is None and r2문 is not None:
                경보.append("본값 표본의 결정계수 중앙값이 재료에 없어 표본 설명력을 확인하지 못했다(C2 요약 `핵심.R2중앙`)")
            if 설명력낮음:
                경보.append("표본 설명력 낮음: 동종 본값 결정계수 중앙값(%s)이 문턱(%s)보다 낮아 %s 경로로 갔다"
                          % (꼴(r2중, "f2"), 꼴(r2문, "f2"), 이름))
            사람경보 = []
            # 독자에게 닿는 경보(레터 부록 E · 듀엣). 합쇼체 · 쉬운 말. 「」 안의 이름은 근거 · 경보와 같은 낱말이다
            if 소형다수:
                사람경보.append("「동종 다수가 대상보다 훨씬 작음」 비슷한 회사 %d곳 가운데 %d곳이 이 회사 시가총액의 %s배에 못 미칩니다. "
                            "그 회사들의 베타 중앙값(%s) 대신 %s(%s)%s 썼습니다."
                            % (len(동캡), 작은, 꼴(규비, "f2"), 꼴(후보["본값"], "f3"), _베타경로말.get(이름, 이름), 꼴(v, "f3"),
                               _을를(_베타경로말.get(이름, 이름))))
            if 벌어짐글:
                사람경보.append("「동종 βU 와 대상 · 업종 βU 가 크게 다름」 비슷한 회사들로 잰 베타(%s)와 %s 사이의 차가 %s 보다 큽니다. "
                            "지금 %s(%s)%s 썼습니다."
                            % (꼴(후보["본값"], "f3"), " · ".join("%s %s" % ({"대상 자체 회귀": "이 회사 자신의 주가로 잰 값", "업종": "업종 평균"}[x["이름"]],
                                                                   꼴(x["값"], "f3")) for x in 벌어짐), 꼴(폭, "f2"),
                               _베타경로말.get(이름, 이름), 꼴(v, "f3"), _을를(_베타경로말.get(이름, 이름))))
            경보 += 사람경보
            현 = 요.get("현금보정")                               # 그 경로 βU 의 현금보정 상태(후 · 전). 재료에 없으면 None(옛 동작)
            현 = 현.get(이름) if isinstance(현, dict) else 현
            return _결과("%s %s" % (이름, 꼴(v, "f3")), dict({"βU": v, "경로": 이름, "건넘": 건넘, "설명력낮음": 설명력낮음, "R2중앙": r2중,
                                                          "후보": 후보, "재료": 재출, "사람경보": 사람경보,
                                                          "현금보정": 현 if 현 in 현금보정표식 else None}, **덧값), 쓸,
                       경보=경보, 문구값={"경로": 이름, "규칙": v, "적용": 적용})
        건넘.append("%s(%s)" % (이름, 왜 or ("값 없음" if v is None else "띠 밖")))
    return _결과("모든 경로가 띠 밖이거나 비었다(%s). 확인 불가 멈춤" % " · ".join(건넘), dict({"건넘": 건넘, "설명력낮음": 설명력낮음, "R2중앙": r2중,
                                                                            "후보": 후보, "재료": 재출}, **덧값),
               문구값={"경로": "확인 불가", "규칙": None, "적용": 적용}, 멈춤=True, 칸=맡칸)


def 규칙_영구베타(맥, 카, 입):
    β = 카["문턱"]["β"]
    적용 = 수(입.가("WACC", "영구기간", "베타u"))
    w = 수(입.엔("기준", "요약", "영구기간WACC")) if 입.엔진됨() else None
    따로 = ((입.가("구조", "할인") or {}).get("영구WACC") or "예측과같음") == "따로"
    if not 따로:
        ke = 수(입.엔("기준", "3.WACC", "16", "영구값")) if 입.엔진됨() else None
        return _결과("해당 없음(영구 WACC 를 예측과 같게 선언)", {"βU": None}, 문구값={"규칙": None, "적용": 적용, "영구WACC": w, "영구Ke": ke},
                   경보=[] if 적용 is None or abs(적용 - β) <= 카["문턱"]["경보거리"] else [카["덮어쓸때경고"]])
    쓸 = [[["WACC", "영구기간", "베타u"], β]] if 적용 is not None else []
    ke = 수(입.엔("기준", "3.WACC", "16", "영구값")) if 입.엔진됨() else None
    return _결과("영구 βU %s" % 꼴(β, "f3"), {"βU": β}, 쓸, 문구값={"규칙": β, "적용": 적용, "영구WACC": w, "영구Ke": ke})


def 규칙_영구RONIC(맥, 카, 입):
    가산 = 카["문턱"]["가산"]
    w = 수(입.엔("기준", "요약", "영구기간WACC")) if 입.엔진됨() else None
    값 = None if 가산 == 0 else (w + 가산 if w is not None else None)
    if 가산 != 0 and 값 is None:
        return _결과("영구 WACC 를 못 셌다", 문구값={"가산": 가산, "적용": None, "영구WACC": None})
    쓸 = [[자리, 값] for 자리 in _시점칸(맥, "219")]
    지금 = 얻기(맥.가정, ("시점가정", "219"))
    지 = 지금.get("기준") if isinstance(지금, dict) else (None if 지금 is 없음 else 지금)
    적용 = 수(지) if 지 is not None else w
    return _결과("영구 RONIC = 영구 WACC + %s" % 꼴(가산, "%1"), {"219": 값}, 쓸, 문구값={"가산": 가산, "적용": 적용, "영구WACC": w})


_판글 = re.compile(r"(20\d{2})년\s*(\d{1,2})월\s*판")


def 규칙_자료시점(맥, 카, 입):
    T = "%s" % (입.가("메타", "평가기준일") or "")
    판들 = set()
    for 블록 in ("WACC근거", "근거", "원천근거"):
        for m in _판글.finditer(json.dumps(입.가(블록) or {}, ensure_ascii=False)):
            판들.add((int(m.group(1)), int(m.group(2))))
    try:
        ty, tm = int(T[:4]), int(T[5:7])
    except ValueError:
        return _결과("평가기준일을 못 읽었다", 문구값={"판수": len(판들), "위반": None})
    위 = sorted(p for p in 판들 if p > (ty, tm))
    return _결과("위반 %d" % len(위), {"위반": ["%d-%02d" % p for p in 위]}, 경보=["평가기준일 뒤 판을 썼다"] if 위 else [],
               문구값={"판수": len(판들), "위반": len(위)}, 멈춤=bool(위))


def 규칙_기록칸(맥, 카, 입):
    근 = 입.가("근거") or {}
    번들 = sorted(set(list((입.가("가정") or {}).keys()) + list((입.가("시점가정") or {}).keys())))
    빈 = [b for b in 번들 if not 근.get(b) or not ("%s" % (근[b][0] if isinstance(근[b], list) else 근[b])).strip()]
    return _결과("빈칸 %d" % len(빈), {"빈칸": 빈}, 문구값={"줄수": len(번들), "빈칸": len(빈)})


def 규칙_도구결함(맥, 카, 입):
    장 = 입.원("모순장부.json") or {}
    n = sum(1 for x in (장.get("항목") or []) if isinstance(x, dict) and ("%s" % x.get("등급", "")).lower() == "critical"
            and x.get("상태") != "해소" and not x.get("승격"))
    판 = "도구 결함 멈춤" if n else "없음"
    return _결과(판, {"건수": n}, 문구값={"건수": n, "판정": 판}, 멈춤=bool(n))


def 규칙_열람기록(맥, 카, 입):
    파 = []
    for 무 in 카["문턱"]["파일무늬"]:
        파 += 입.무늬(무)
    return _결과("파일 %d" % len(파), {"파일": 파}, 문구값={"파일수": len(파)})


def 규칙_원문확인대기(맥, 카, 입):
    낱 = 카["문턱"]["낱말"]
    n = 0
    for 블록 in ("근거", "WACC근거", "원천근거"):
        for v in (입.가(블록) or {}).values():
            if 낱 in json.dumps(v, ensure_ascii=False):
                n += 1
    return _결과("확인 불가 %d건" % n, {"건수": n}, 문구값={"건수": n})


규칙함수 = {
    "근거리진입": 규칙_근거리진입, "운전자본분류": 규칙_운전자본분류, "정상수준": 규칙_정상수준, "폐기": 규칙_폐기,
    "원가성격": 규칙_원가성격, "원가이음": 규칙_원가이음, "근거리닻": 규칙_근거리닻, "연구개발분리": 규칙_연구개발분리,
    "상각률": 규칙_상각률, "리스": 규칙_리스, "세율": 규칙_세율, "결손금": 규칙_결손금, "이자부부채": 규칙_이자부부채,
    "사이자본거래": 규칙_사이자본거래, "시나리오축": 규칙_시나리오축, "성과급": 규칙_성과급, "물가임금": 규칙_물가임금,
    "성장투자": 규칙_성장투자, "자본생산성": 규칙_자본생산성, "예측창": 규칙_예측창, "회전일수": 규칙_회전일수,
    "비지배": 규칙_비지배, "전환증권": 규칙_전환증권, "비영업지분": 규칙_비영업지분, "기저율보정": 규칙_기저율보정,
    "매출구분답": 규칙_매출구분답,
    "Kd등급": 규칙_Kd등급, "예측베타": 규칙_예측베타, "영구베타": 규칙_영구베타, "영구RONIC": 규칙_영구RONIC, "목표이익률": 규칙_목표이익률,
    "자료시점": 규칙_자료시점, "기록칸": 규칙_기록칸, "도구결함": 규칙_도구결함, "열람기록": 규칙_열람기록,
    "원문확인대기": 규칙_원문확인대기,
}


# ── 한 카드 돌리기 ──────────────────────────────────────

def _근거키(자리):
    """쓸 칸 자리의 근거 칸. 돌려줌: (근거 블록, 키) · 없으면 None."""
    if 자리[0] in ("가정", "시점가정") and len(자리) >= 2:
        return ("근거", 자리[1])
    if 자리[0] == "WACC" and 자리[-1] == "베타u":
        return ("WACC근거", "10")
    return None


_사람누가 = re.compile(r"^(사람|사용자|회계사)")


def _쪼갬(번호):
    return {x.replace("A-", "").strip() for x in re.split(r"[+·,\s]+", "%s" % (번호 or "")) if x.strip()}


def 사람표(맥):
    """사람 답이 닿은 번호(가정 칸 · WACC근거 번호)와 검토 의견 번호. 돌려줌: (번호 집합, R-n 집합).
    멈춤기록 답(누가가 사람 · 사용자 · 회계사이거나 사람근거) · 넘긴 몫 장부의 사람 사유 · 사람근거 · 가정 검토의견의 사람근거 · 누가 사람.
    주장만 있고 근거 파일이 확인되지 않아도 사람 값으로 본다(쓰지 않는 쪽이 보수다)."""
    def 읽(이름):
        try:
            return json.load(io.open(os.path.join(맥.raw, 이름), encoding="utf-8"))
        except (OSError, ValueError):
            return None
    번, 검 = set(), set()
    기 = 읽("멈춤기록.json")
    for a in ((기 or {}).get("답") or []) if isinstance(기, dict) else []:
        if isinstance(a, dict) and (a.get("사람근거") or _사람누가.match("%s" % (a.get("누가") or ""))):
            대 = a.get("대상")
            번 |= set().union(*[_쪼갬(y) for y in (대 if isinstance(대, list) else [대])]) if 대 else set()
    넘 = 읽("넘긴몫.json")
    for x in ((넘 or {}).get("줄") or []) if isinstance(넘, dict) else []:
        if isinstance(x, dict) and (x.get("사람근거") or x.get("사유쪽") == "사람"):
            번 |= _쪼갬(x.get("번호"))
    for k, v in (맥.가정.get("검토의견") or {}).items() if isinstance(맥.가정.get("검토의견"), dict) else []:
        if isinstance(v, dict) and (v.get("사람근거") or _사람누가.match("%s" % (v.get("누가") or ""))):
            검.add(k)
    return 번, 검


def 사람값인가(맥, 자리, 표=None):
    k = _근거키(자리)
    if not k:
        return False
    번, _ = 표 if 표 is not None else 사람표(맥)
    if k[1] in 번:
        return True
    v = 얻기(맥.가정, k)
    return v is not 없음 and bool(_사람말.search(json.dumps(v, ensure_ascii=False)))


# 규칙 근거의 머리 글은 엔진 `구조` 와 한 벌이다(엔진이 근거 10 의 지금 값 글에서 βU 현금보정 표식의 뜻을 읽는다 · `현금보정판정`)
from 엔진.구조 import (규칙근거머리, 규칙전근거머리 as 원래근거머리, 옛규칙전근거머리 as _옛원래근거머리,  # noqa: E402
                     쓴값머리, 현금보정표식, 근거현금보정표식, 근거지금글, 규칙근거인가)


def _값짧게(v):
    """근거 글에 싣는 값 한 토막. 수는 소수 셋째 자리까지, 시나리오 벌은 기준(없으면 첫 값)의 첫 열."""
    if isinstance(v, dict):
        for k in ("기준", "공통"):
            if k in v:
                return _값짧게(v[k])
        return _값짧게(next(iter(v.values()))) if v else "확인 불가"
    n = 수(v)
    return ("%.3f" % n).rstrip("0").rstrip(".") if n is not None else ("%s" % v)


def _현금보정말하나(줄):
    """이 규칙 결과가 βU 의 현금보정 상태를 스스로 말하는가(결과 값에 `현금보정` 칸이 있다 · J21). 말하지 않는 규칙(J22 영구 목표 βU)은
    근거 10 을 다시 쓸 때 앞 규칙 근거의 기계 표식을 잇는다."""
    v = (((줄 or {}).get("결과") or {}).get("값") or {})
    return isinstance(v, dict) and "현금보정" in v


def _규칙현금보정(줄, 옛=None):
    """규칙 근거에 실을 βU 현금보정 상태(「후」 · 「전」 · None). J21 은 βU 표 재료의 그 경로 `현금보정`(결과 값)을 싣는다.
    현금보정을 말하지 않는 규칙은 옛 근거가 규칙 근거이면 그 지금 값 글의 기계 표식을 잇는다(표식은 구조 전체 한 칸 · 근거 10 도 두 구간
    βU 에 한 칸이라, 영구 βU 를 쓴 규칙이 덮어도 예측 βU 를 쓴 규칙의 표식이 남는다. 순서 · 되풀이와 무관)."""
    if _현금보정말하나(줄):
        s = 줄["결과"]["값"].get("현금보정")
        return s if s in 현금보정표식 else None
    if 규칙근거인가(옛):
        return 근거현금보정표식(근거지금글(옛))
    return None


def 규칙딱지(카, 줄=None, 칸=None):
    """규칙 근거 첫 칸 맨 앞에 다는 출처 딱지(「[계산] 」 꼴 · 자체검사 ⑯ 의 딱지 목록 안). 규칙표 카드 `출처딱지` 가 정한다.
    글 하나면 그 딱지, 객체면 결과 경로(`경로`) · 근거 칸 번호(`칸`) · `기본` 차례로 고른다. 카드에 없으면 빈 글."""
    d = 카.get("출처딱지")
    if isinstance(d, dict):
        경 = (((줄 or {}).get("결과") or {}).get("값") or {}).get("경로")
        번 = "%s" % 칸[1] if isinstance(칸, (list, tuple)) and len(칸) > 1 else None
        d = (d.get("경로") or {}).get(경) or (d.get("칸") or {}).get(번) or d.get("기본")
    return "[%s] " % d if d else ""


def 규칙근거(맥, 카, 옛=None, 새값=없음, 옛값=없음, 줄=None, 칸=None):
    """규칙이 쓴 칸의 근거 글(근거와 값이 어긋나지 않게). 첫 칸 = 출처 딱지(`규칙딱지`) · 규칙 머리 · 카드. 넷째 칸 = 규칙글 · 쓴 값 · 판정 · 사람경보,
    끝에 규칙 전 근거(그 칸에 먼저 있던 글과 값)를 「지금 값의 근거가 아니다」 머리와 함께 남긴다. 이미 규칙 근거면 그 안의 규칙 전 근거를 잇는다
    (겹쳐 쌓지 않는다). 시각 없이 짓는다(다시 돌려도 같다). 칸 = 근거 자리(블록, 번호)."""
    원래 = ""
    if isinstance(옛, list) and 옛:
        if 규칙근거인가(옛):
            끝 = "%s" % (옛[3] if len(옛) > 3 else "")
            for 머 in (원래근거머리,) + _옛원래근거머리:
                if 머 in 끝:
                    원래 = 끝.split(머, 1)[1]
                    break
        else:
            원래 = " | ".join("%s" % x for x in 옛 if "%s" % x)
            if 옛값 is not 없음 and 옛값 is not None:
                원래 = "값 %s. %s" % (_값짧게(옛값), 원래)
    elif 옛 not in (None, "", 없음):
        원래 = "%s" % 옛
    덧 = ""
    if 새값 is not 없음:
        덧 += "%s%s" % (쓴값머리, _값짧게(새값))
    결 = (줄 or {}).get("결과") or {}
    if 결.get("판정"):
        덧 += " · 판정 %s" % 결["판정"]
    표 = _규칙현금보정(줄, 옛)
    if 표:                                                  # βU 의 현금보정 상태(재료 후 · 전). 엔진이 표식의 뜻으로 읽는다(`현금보정판정`)
        덧 += " · 현금보정 %s %s" % (표, 현금보정표식[표])
    사경 = [w for w in ((결.get("값") or {}).get("사람경보") or []) if isinstance(w, str) and w]
    if 사경:
        덧 += " · 경보: %s" % " / ".join(사경)
    return ["%s%s %s %s" % (규칙딱지(카, 줄, 칸), 규칙근거머리, 카["번호"], 카["이름"]), "%s" % (얻기(맥.가정, ("메타", "평가기준일")) or ""),
            "규칙표 판 %s" % 맥.표["판"], 카["규칙글"] + 덧 + ((원래근거머리 + 원래) if 원래 else "")]


# 판단모형이 가정 칸을 쓰면 그 칸을 풀어 쓴 독자 글(레터 · 16번 시트)도 값과 맞춘다. 블록 이름은 가정 스키마의 독자층 글이다.
# 숫자만 갈아 끼우면 앞 글이 말하던 출처(예: 동종 상향식)에 다른 출처의 값(예: 업종 평균)이 붙는다. 그래서 글을 규칙이 정한 값과 출처로 다시 짓는다
독자글블록 = ("독자근거", "서사연결")
독자글덧 = "판단 모형이 「%s」 항목으로 정한 값입니다"


def _독자글키(자리):
    """쓴 칸 자리의 독자 글 키(가정 · 시점가정 번호, WACC 칸은 「WACC」). 없으면 None."""
    if 자리[0] in ("가정", "시점가정") and len(자리) >= 2:
        return "%s" % 자리[1]
    if 자리[0] == "WACC":
        return "WACC"
    return None


def _수잎(v, 길=()):
    """값의 수 잎 {경로: 수}. 시나리오 벌 · 열 dict 를 따라 내려간다."""
    if isinstance(v, dict):
        낸 = {}
        for k, x in v.items():
            낸.update(_수잎(x, 길 + (k,)))
        return 낸
    n = 수(v)
    return {길: n} if n is not None and not isinstance(v, bool) else {}


def _표기들(n):
    """수 하나를 글에 적는 꼴들 [(무늬, 꼴 이름)]. 비율은 %, 그 밖은 소수 둘 · 셋째 자리."""
    return [("%.3f" % n, "f3"), ("%.2f" % n, "f2"), ("%.2f%%" % (100 * n), "%2"), ("%.1f%%" % (100 * n), "%1")]


def _표기있음(글, 무, 형):
    뒤 = r"(?![\d%])" if not 형.startswith("%") else r"(?!\d)"
    return re.search(r"(?<![\d.])" + re.escape(무) + 뒤, 글) is not None


def _바뀐잎(옛값, 새값):
    """[(길, 옛 수, 새 수)] 값이 바뀐 수 잎."""
    옛잎, 새잎 = _수잎(옛값), _수잎(새값)
    return [(길, o, 새잎[길]) for 길, o in 옛잎.items() if 새잎.get(길) is not None and abs(새잎[길] - o) >= 1e-12]


def _독자글끝(카, 줄):
    판 = ((줄 or {}).get("결과") or {}).get("판정")
    return (독자글덧 % 카["이름"]) + (("(%s)." % 꼴(판, "글")) if 판 else ".")


def _WACC독자글(맥, 카, 줄, 옛글, 서사):
    """WACC 독자 글을 지금 WACC 칸 값과 βU 출처로 다시 짓는다. 출처는 βU 규칙의 경로(본값 · 업종 · 대상회귀),
    경로가 없는 규칙이면 앞 글의 출처 말(「…무차입베타」 앞)을 잇고, 그것도 없으면 판단 모형이 정했다고만 적는다."""
    W = 맥.가정.get("WACC") or {}
    예, 영 = W.get("예측기간") or {}, W.get("영구기간") or {}
    βf, βt, sp = 수(예.get("베타u")), 수(영.get("베타u")), 수(예.get("스프레드"))
    경로 = ((((줄 or {}).get("결과") or {}).get("값")) or {}).get("경로")
    if 경로 in _베타경로말:
        출처 = "%s 경로의 무차입베타" % _베타경로말[경로]
    elif "무차입베타(" in 옛글:
        출처 = 옛글.split("무차입베타(", 1)[0].strip() + " 무차입베타"
    else:
        출처 = "판단 모형이 정한 무차입베타"
    글 = "%s(%s)" % (출처, "%.2f" % βf if βf is not None else "확인 불가")
    if βt is not None and βf is not None and "%.2f" % βt != "%.2f" % βf:
        글 += ", 영구기간 무차입베타(%.2f)" % βt
    글 += "에 평가기준일 자본구조" + (("와 신용스프레드(%.2f%%p)" % (100 * sp)) if sp is not None else "")
    글 += "를 반영합니다." if 서사 else "를 반영해 산출했습니다."
    return 글 + " " + _독자글끝(카, 줄)


def 독자글맞추기(맥, 카, 자리, 옛값, 새값, 줄=None):
    """쓴 칸의 독자 글(`독자글블록` 의 같은 키)이 옛 값을 말하면 그 글을 규칙이 정한 값과 출처로 다시 짓는다. 숫자만 바꾸지 않는다.
    WACC 글은 βU 를 말하는 글(옛 값 표기 또는 베타 · βU 낱말)이면 `_WACC독자글` 틀로, 다른 칸 글은 바뀐 값의 표기(옛 글과 같은 꼴)와
    규칙 한 줄로 갈아 쓴다. 옛 값을 말하지 않는 글은 두지 않는다. 앞 값의 근거는 근거 칸 「규칙 전 근거」 에 남는다. 돌려줌: 고친 [(블록, 키)]."""
    키 = _독자글키(자리)
    if 키 is None:
        return []
    바뀐 = _바뀐잎(옛값, 새값)
    if not 바뀐:
        return []
    고친 = []
    for 블 in 독자글블록:
        d = 맥.가정.get(블)
        if not isinstance(d, dict) or not isinstance(d.get(키), str):
            continue
        옛글 = d[키]
        말함 = [(길, nv, 형) for 길, o, nv in 바뀐 for 무, 형 in _표기들(o) if _표기있음(옛글, 무, 형)]
        if 키 == "WACC":
            베타글 = 자리[-1] == "베타u" and ("베타" in 옛글 or "βU" in 옛글 or "βu" in 옛글)
            if not 말함 and not 베타글:
                continue
            글 = _WACC독자글(맥, 카, 줄, 옛글, 블 == "서사연결")
        else:
            if not 말함:
                continue
            본 = []
            for 길, nv, 형 in 말함:
                t = ("%s " % " ".join("%s" % x for x in 길) if 길 else "") + dict((f, m) for m, f in _표기들(nv))[형]
                if t not in 본:
                    본.append(t)
            글 = "값 %s. %s" % (" · ".join(본), _독자글끝(카, 줄))
        if 글 != 옛글:
            d[키] = 글
            고친.append((블, 키))
    return 고친


def 실행(맥, 카):
    입 = 기록(맥)
    함 = 규칙함수[카["결정규칙"]]
    r = 함(맥, 카, 입)
    사표 = 사람표(맥)
    카사람 = bool(set(카.get("닿는검토") or []) & 사표[1])        # 이 카드에 닿는 검토 의견을 사람이 닫았다
    덮 = 얻기(맥.가정, ("판단모형", "덮어쓰기", 카["번호"]))
    덮 = None if 덮 is 없음 else 덮
    맡은, 사람칸, 차이 = [], [], []
    쓸칸 = [[list(자리), v] for 자리, v in r["쓸칸"]]
    for 자리, v in list(쓸칸):                         # 한 판단 두 칸: 구조 선언이 같게 두라는 짝 칸에도 같은 값(규칙이 이미 적은 짝은 그대로)
        for 짝 in 짝칸(맥.가정, 자리):
            if not any(x[0] == 짝 for x in 쓸칸):
                쓸칸.append([짝, v])
    for 자리, v in 쓸칸:
        지금 = 얻기(맥.가정, 자리)
        지금 = None if 지금 is 없음 else 지금
        다름 = not 같은가(v, 지금)
        if 카["쓰기"] != "가정칸":
            continue
        if 덮 is not None or 카사람 or 사람값인가(맥, 자리, 사표):
            사람칸.append(자리)
            if 다름:
                차이.append({"자리": 자리, "규칙값": v, "지금값": 지금})
            continue
        맡은.append([자리, v])
        if 다름:
            차이.append({"자리": 자리, "규칙값": v, "지금값": 지금})
    보류 = None
    바꿀 = [(자리, v) for 자리, v in 맡은 if not 같은가(v, 얻기(맥.가정, 자리))]
    if 바꿀 and 맥.엔진()[0] is not None:            # 쓰면 엔진이 서지 않는 값은 쓰지 않는다(지금 엔진이 설 때만 본다)
        시험 = copy.deepcopy(맥.가정)
        for 자리, v in 바꿀:
            놓기(시험, 자리, copy.deepcopy(v))
        됨, 오류 = 맥.엔진(시험)
        if 됨 is None:
            보류 = 오류
            맡은 = []
    if 카["쓰기"] != "가정칸":
        적용 = "권장만" if 카["쓰기"] == "권장만" else "없음"
    elif 보류:
        적용 = "보류"
    elif 덮 is not None:
        적용 = "덮어씀"
    elif 사람칸 and not 맡은:
        적용 = "사람 값 우선"
    elif 사람칸:
        적용 = "일부 사람 값 우선"
    elif 맡은:
        적용 = "씀"
    else:
        적용 = "쓸 칸 없음"
    경보 = list(r["경보"])
    if 사람칸 and 차이:
        경보.append("사람 값과 규칙 값이 다르다(%d칸). %s" % (len(차이), 카["덮어쓸때경고"]))
    if 보류:
        경보.append("규칙 값을 쓰면 엔진이 서지 않아 쓰지 않았다(%s)" % 보류)
    # 한 판단 두 칸의 앞 칸: 규칙이 쓸 칸 · 사람 값 칸, 그리고 규칙이 멈췄어도 덮어쓰기 · 사람 값이 든 이 카드의 칸
    짝원천 = [list(x) for x, _ in 맡은] + [list(x) for x in 사람칸]
    if 카["쓰기"] == "가정칸":
        짝원천 += [list(x) for x in r.get("칸") or [] if list(x) not in 짝원천
                 and (덮 is not None or 카사람 or 사람값인가(맥, x, 사표))]
    결과 = {"판정": r["판정"], "값": r["값"], "맡은칸": 맡은, "멈춤": bool(r.get("멈춤"))}
    if r.get("자료없음"):                                    # 구할 수 없는 자료로 멈춤(`_결과` 설명). 투자자 모드 판정이 읽는다
        결과["자료없음"] = r["자료없음"]
    return {"규칙": 카["번호"], "이름": 카["이름"], "규칙표판": 맥.표["판"], "규칙표해시": 맥.표해시, "도구판": 도구해시(),
            "입력": 입.입력, "입력해시": 정규해시(입.입력), "결과": 결과, "적용": 적용, "사람칸": 사람칸,
            "덮어쓰기": 덮, "차이": 차이, "경보": 경보, "문구값": r["문구값"], "짝원천": 짝원천,
            "문구": 문구짓기(카["공개문구틀"], r["문구값"]),
            "근거강도": 문턱강도(카, (r.get("값") or {}).get("값정한문턱")) if (r.get("값") or {}).get("값정한문턱") else 카["근거강도"]}


def 카드들(표):
    차례 = {k: i for i, k in enumerate(표.get("묶음순서") or [])}
    return sorted(표["카드"], key=lambda c: 차례.get(c["근거강도"], 99))


def 카드찾기(표, 번호=None, 종류=None, 출처=None):
    """넘긴 몫 줄 번호(「219」 · 「R-64」 · 「178+182」) · 종류 · 출처가 닿는 카드(없으면 None)."""
    조각 = [x.replace("A-", "").strip() for x in re.split(r"[+·,\s]+", "%s" % (번호 or "")) if x.strip()]
    for 카 in 표["카드"]:
        if 카.get("닫지못함"):
            continue
        if 종류 and 종류 in (카.get("닿는종류") or []):
            return 카
        if 출처 and "WACC근거" in 출처:
            if set(조각) & set(카.get("닿는WACC근거") or []):
                return 카
            continue
        if set(조각) & set(카.get("닿는칸") or []) or set(조각) & set(카.get("닿는검토") or []):
            return 카
    return None


def 돌리기(맥):
    return [실행(맥, 카) for 카 in 카드들(맥.표)]


def 적용하기(맥, 최대=6):
    """고정점까지 쓴다. 돌려줌: (마지막 바퀴 줄들, 쓴 칸 수). 가정은 맥.가정 에서 바뀐다."""
    쓴 = 0
    for _ in range(최대):
        바뀜 = 0
        for 카 in 카드들(맥.표):
            줄 = 실행(맥, 카)
            for 자리, v in 줄["결과"]["맡은칸"]:
                지금 = 얻기(맥.가정, 자리)
                k = _근거키(자리)
                if k and 지금 is not 없음 and 같은가(v, 지금):
                    # 값은 같은데 근거의 βU 현금보정 표식이 이 카드가 실을 것과 다르면(앞 판 근거 · 재료 갈림) 근거만 다시 쓴다.
                    # 이 카드가 쓴 근거, 또는 이 카드가 현금보정을 스스로 말하고(J21) 근거가 다른 규칙 근거(J22 가 이은 표식)일 때
                    옛근 = 얻기(맥.가정, k)
                    if (규칙근거인가(옛근)
                            and (규칙근거인가(옛근, 카["번호"]) or _현금보정말하나(줄))
                            and 근거현금보정표식(근거지금글(옛근)) != _규칙현금보정(줄, 옛근)):
                        맥.가정.setdefault(k[0], {})[k[1]] = 규칙근거(맥, 카, 옛근, v, 없음, 줄, k)
                        바뀜 += 1
                if 지금 is 없음 or not 같은가(v, 지금):
                    옛값 = 지금 if 지금 is 없음 else copy.deepcopy(지금)
                    놓기(맥.가정, 자리, copy.deepcopy(v))
                    # 값과 글이 어긋나지 않게 그 칸의 근거 글을 다시 쓰고(쓴 값 · 판정 · 경보 · 규칙 전 근거) 독자 글의 옛 값 표기를 새 값으로
                    if k:
                        블 = 맥.가정.setdefault(k[0], {})
                        블[k[1]] = 규칙근거(맥, 카, 블.get(k[1]), v, 옛값, 줄, k)
                    독자글맞추기(맥, 카, 자리, 옛값, v, 줄)
                    바뀜 += 1
                else:                                    # 값은 같아도 이미 규칙이 쓴 근거 글이면 지금 규칙표의 글로 맞춘다(규칙글 · 판이 바뀐 뒤 낡은 글이 남지 않게)
                    k = _근거키(자리)
                    블 = 맥.가정.get(k[0]) if k else None
                    옛근 = 블.get(k[1]) if isinstance(블, dict) else None
                    if 규칙근거인가(옛근):
                        새근 = 규칙근거(맥, 카, 옛근, v, 지금, 줄, k)
                        if 새근 != 옛근:
                            블[k[1]] = 새근
            # 한 판단 두 칸: 덮어쓰기 · 사람 값 칸이면 규칙은 쓰지 않지만, 구조 선언이 같게 두라는 짝 칸은 앞 칸의 그 값을 받는다
            for 자리 in 줄["짝원천"]:
                앞값 = 얻기(맥.가정, 자리)
                if 앞값 is 없음:
                    continue
                for 짝 in 짝칸(맥.가정, 자리):
                    if 얻기(맥.가정, 짝) != 앞값:
                        놓기(맥.가정, 짝, copy.deepcopy(앞값))
                        바뀜 += 1
        쓴 += 바뀜
        if not 바뀜:
            break
    else:
        raise RuntimeError("고정점에 닿지 못했다")
    return 돌리기(맥), 쓴


def 장부경로(회차):
    return os.path.join(회차, "_raw", 장부이름)


def 장부쓰기(맥, 줄들, 모드="회계사"):
    시각 = datetime.datetime.now().isoformat(timespec="seconds")
    for x in 줄들:
        x["시각"] = 시각
    장부 = {"형식": 장부형식, "규칙표판": 맥.표["판"], "규칙표해시": 맥.표해시, "도구판": 도구해시(),
          "가정": os.path.basename(맥.가정경로), "모드": 모드, "작성": 시각, "줄": 줄들}
    p = 장부경로(맥.회차)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    임시 = p + ".쓰는중"
    io.open(임시, "w", encoding="utf-8").write(json.dumps(장부, ensure_ascii=False, indent=1, default=str))
    os.replace(임시, p)
    return p


def 장부읽기(회차):
    try:
        d = json.load(io.open(장부경로(회차), encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and d.get("형식") == 장부형식 else None


# ── 모형 닫힘 확인(닫힘판정.py 가 부른다) ─────────────────

_다시잰것 = {}


def 다시재기(회차, 규칙):
    """돌려줌: (참거짓, 까닭, 장부 문구). 넷을 모두 지나야 참: 장부 줄 · 해시 셋 · 입력해시 · 다시 돈 결과와 가정 칸."""
    장부 = 장부읽기(회차)
    if not 장부:
        return False, "판단모형 장부가 없다", None
    줄 = [x for x in (장부.get("줄") or []) if isinstance(x, dict) and x.get("규칙") == 규칙]
    if not 줄:
        return False, "장부에 %s 줄이 없다" % 규칙, None
    줄 = 줄[-1]
    try:
        표, 표해시 = 규칙표읽기()
    except (OSError, ValueError) as e:
        return False, "규칙표를 못 읽었다(%s)" % type(e).__name__, None
    배, 배까닭 = 규칙표배포확인(표, 표해시, 회차)
    if not 배:
        return False, "규칙표가 배포 지문과 다르다(%s)" % 배까닭, None
    if 줄.get("규칙표해시") != 표해시 or 줄.get("도구판") != 도구해시():
        return False, "장부의 규칙표 · 도구 해시가 지금 파일과 다르다", None
    가정경로 = os.path.join(회차, "%s" % 장부.get("가정"))
    try:
        가정 = json.load(io.open(가정경로, encoding="utf-8"))
    except (OSError, ValueError):
        return False, "장부가 가리킨 가정 파일을 못 읽었다", None
    k = (os.path.abspath(회차), 규칙, 정규해시(가정), 표해시, 정규해시(줄))
    if k in _다시잰것:
        return _다시잰것[k]
    카 = next((c for c in 표["카드"] if c["번호"] == 규칙), None)
    if 카 is None:
        return False, "규칙표에 %s 카드가 없다" % 규칙, None
    맥 = 맥락(가정, 가정경로, 표, 표해시)
    지금 = 실행(맥, 카)
    if 지금["입력해시"] != 줄.get("입력해시"):
        낸 = (False, "입력해시가 장부와 다르다(재료가 바뀌었다)", None)
    elif not 같은가(지금["결과"], 줄.get("결과")):
        낸 = (False, "규칙을 다시 돌린 결과가 장부와 다르다", None)
    elif 지금["적용"] in ("덮어씀", "사람 값 우선", "일부 사람 값 우선"):
        낸 = (False, "덮어쓴 칸 · 사람 값 칸은 모형 닫힘이 아니다", None)
    elif 지금["결과"].get("멈춤"):
        낸 = (False, "재료 없음 · 확인 불가 멈춤인 결과는 모형 닫힘이 아니다", None)
    elif 지금["결과"]["맡은칸"] and ("적용전" not in 줄 or "적용전해시" not in 줄):
        낸 = (False, "맡은 칸이 있는 줄에 적용전 · 적용전해시가 없다(지웠거나 옛 장부다. --적용 을 다시 돌린다)", None)
    elif "적용전" in 줄 and 적용전해시(줄) != 줄.get("적용전해시"):
        낸 = (False, "적용전 값이 장부 줄 해시와 다르다(손으로 고쳤다)", None)
    elif 지금["적용"] == "보류":
        낸 = (False, "규칙 값을 쓰지 못한 카드(보류)는 모형 닫힘이 아니다", None)
    elif any(not 같은가(v, 얻기(가정, 자리)) for 자리, v in 지금["결과"]["맡은칸"]):
        낸 = (False, "가정 칸 값이 규칙 결과와 다르다", None)
    else:
        낸 = (True, "규칙 %s 다시 셈 일치(규칙표 %s)" % (규칙, 표["판"]), 지금["문구"])
    _다시잰것[k] = 낸
    return 낸


# ── 투자자 모드 ─────────────────────────────

모드들 = ("회계사", "투자자")
사람값적용 = ("덮어씀", "사람 값 우선", "일부 사람 값 우선")
질문번호 = ("Q1", "Q2", "Q3", "Q4")


def 모드읽기(가정):
    """가정 `메타.모드` ∈ {투자자, 회계사}. 없으면 회계사(지금 동작). 모르는 값은 ValueError."""
    메 = (가정 or {}).get("메타") if isinstance((가정 or {}).get("메타"), dict) else {}
    v = 메.get("모드")
    if v in (None, ""):
        return "회계사"
    if v not in 모드들:
        raise ValueError("메타.모드 는 %s 가운데 하나다(받은 값 %r)" % (" · ".join(모드들), v))
    return v


def 투자자표(표=None):
    return ((표 if 표 is not None else 규칙표읽기()[0]).get("투자자")) or {}


def 질문들(표=None):
    return list(투자자표(표).get("질문") or [])


def 갈래찾기(표, 번호=None, 종류=None, 출처=None, 글=None):
    """넘긴 몫 줄 하나가 어디로 가나. 돌려줌: (가는곳, 어떻게). 가는곳 = 카드 번호 · Q1~Q4 · None(카드 없음).
    차례: critical 은 J32 · 카드 닿는칸 · 닿는검토 · 닿는종류(회계사 모드 권장과 같은 셈) · 규칙표 `투자자.문항갈래`(첫 맞음)."""
    if 종류 == "critical":
        return "J32", "critical"
    카 = 카드찾기(표, 번호, 종류, 출처)
    if 카:
        return 카["번호"], "카드 닿는칸"
    조각 = sorted(_쪼갬(번호) | set(re.findall(r"A-0*(\d+)", "%s" % (글 or ""))))   # 줄 글 속 가정 번호(A-030)도 번호 조각이다
    for g in 투자자표(표).get("문항갈래") or []:
        if any(re.search(m, c) for m in g.get("무늬") or [] for c in 조각):
            return g["가는곳"], "번호 무늬"
        if 글 and any(re.search(m, "%s" % 글) for m in g.get("낱말") or []):
            return g["가는곳"], "낱말"
    return None, "닿는 카드 없음"


def _장부줄(회차, 규칙):
    장 = 장부읽기(회차)
    줄 = [x for x in ((장 or {}).get("줄") or []) if isinstance(x, dict) and x.get("규칙") == 규칙]
    return 줄[-1] if 줄 else None


def 투자자판정(회차, 가는곳, 표=None, 줄판정=True):
    """가는곳 하나의 투자자 모드 판정. 돌려줌: {"갈래", "규칙", "이름", "까닭", "권장"}.
    갈래: 모형(다시 잰 모형 닫힘) · 정하지 못함(권장만 카드 · 보류 · 구할 수 없는 자료로 멈춘 결과. 이때 「자료없음」 칸에 독자 글) · 멈춤(그 밖의 멈춤 결과 · 닫지못함 카드) · 사람 값(덮어씀 · 사람 값 칸) ·
    확인 실패(장부 · 해시 · 배포 지문 · 다시 셈이 어긋남) · 카드 없음 · Q1~Q4(그 질문 답으로 닫힌다)."""
    표 = 표 if 표 is not None else 규칙표읽기()[0]
    if 가는곳 is None:
        return {"갈래": "카드 없음", "규칙": None, "이름": None, "까닭": "닿는 카드도 네 질문도 없다", "권장": None}
    if 가는곳 in 질문번호:
        q = next((x for x in 질문들(표) if x["번호"] == 가는곳), {})
        return {"갈래": 가는곳, "규칙": 가는곳, "이름": q.get("이름"), "까닭": "%s 답으로 닫힌다" % 가는곳, "권장": None}
    카 = next((c for c in 표["카드"] if c["번호"] == 가는곳), None)
    if 카 is None:
        return {"갈래": "카드 없음", "규칙": 가는곳, "이름": None, "까닭": "규칙표에 %s 카드가 없다" % 가는곳, "권장": None}
    낸 = {"규칙": 카["번호"], "이름": 카["이름"], "권장": None}
    if 카.get("닫지못함"):
        return dict(낸, 갈래="멈춤", 까닭="%s 는 모형도 닫지 못한다(원인을 고친다)" % 카["번호"])
    줄 = _장부줄(회차, 카["번호"]) if 회차 else None
    if 줄:
        낸["권장"] = 줄.get("문구")
    if 카["쓰기"] == "없음" and 줄판정:                     # 사실 · 기록 카드는 낱말로 들어온 줄을 닫지 못한다(카드 결과가 그 줄을 잡지 않는다). 막는다
        return dict(낸, 갈래="카드 없음", 까닭="%s 는 사실 · 기록 카드라 이 줄을 정하지 못한다(원인을 고치거나 카드를 더한다)" % 카["번호"])
    if 카["쓰기"] == "없음":
        pass                                              # 장부 표(정한것요약): 사실 카드 자신의 결과는 다시 재어 정함으로 센다
    elif 카["쓰기"] not in (투자자표(표).get("닫는쓰기") or ("가정칸",)):
        return dict(낸, 갈래="정하지 못함", 까닭="%s 카드는 권장만 낸다(가정 칸을 쓰지 않는다)" % 카["번호"])
    if 줄 and (줄.get("결과") or {}).get("멈춤") and (줄.get("결과") or {}).get("자료없음"):
        # 구할 수 없는 자료로 생긴 멈춤은 막지 않는다. 가정 값을 그대로 두고 레터 「ADDER 가 정하지 못한 것」 에 무엇을 못 구했는지 싣는다
        return dict(낸, 갈래="정하지 못함", 자료없음=줄["결과"]["자료없음"],
                    까닭="%s 자료를 구하지 못해 규칙 값을 내지 못했다(%s)" % (카["번호"], 줄["결과"].get("판정")))
    if 줄 and (줄.get("결과") or {}).get("멈춤"):
        return dict(낸, 갈래="멈춤", 까닭="%s 결과가 재료 없음 · 확인 불가 멈춤이다(%s)" % (카["번호"], (줄.get("결과") or {}).get("판정")))
    if 줄 and 줄.get("적용") == "보류":
        return dict(낸, 갈래="정하지 못함", 까닭="%s 규칙 값을 쓰면 엔진이 서지 않아 쓰지 않았다" % 카["번호"])
    if 줄 and 줄.get("적용") in 사람값적용:
        return dict(낸, 갈래="사람 값", 까닭="%s 칸에 사람 값(덮어쓰기 · 사람 답)이 있다" % 카["번호"])
    참, 까닭, 문구 = 다시재기(회차, 카["번호"]) if 회차 else (False, "회차 폴더를 모른다", None)
    if 참:
        return dict(낸, 갈래="모형", 까닭=까닭, 권장=문구)
    return dict(낸, 갈래="확인 실패", 까닭="모형근거 확인 실패(%s)" % 까닭)


# ── 「ADDER 가 정한 것」 표(레터 · 듀엣 · 18번 시트가 같은 함수로 부른다) ──

갈래차례 = ("정함", "사람", "정하지 못함", "멈춤", "확인 실패")


def _주당(전부):
    try:
        v = 전부["기준"]["요약"].get("주당가치")
        return float(v) if v is not None and math.isfinite(float(v)) else None
    except (TypeError, ValueError, KeyError):
        return None


def 적용전해시(줄):
    """적용전 값을 그 장부 줄의 규칙 · 입력해시 · 결과 · 규칙표 · 도구 해시에 묶는다. 손으로 고친 적용전은 다시 재기에서 확인 실패다."""
    return 정규해시({"규칙": 줄.get("규칙"), "입력해시": 줄.get("입력해시"), "결과": 줄.get("결과"), "규칙표해시": 줄.get("규칙표해시"),
                  "도구판": 줄.get("도구판"), "적용전": 줄.get("적용전")})


def 적용전짓기(원가정, 줄들, 옛장부=None):
    """`--적용` 이 쓴 칸의 규칙을 대기 전 값. 다시 적용해 지금 값이 이미 규칙 값이면 옛 장부의 적용전을 잇는다.
    돌려줌: 줄마다 `적용전` = [[자리, 값, 있음]] (값 영향 셈이 그 카드만 이 값으로 돌린다)."""
    옛 = {}
    for x in ((옛장부 or {}).get("줄") or []):
        for 자리, v, 있 in (x.get("적용전") or []) if isinstance(x, dict) else []:
            옛[(x.get("규칙"), tuple(자리))] = (v, 있)
    for 줄 in 줄들:
        낸 = []
        for 자리, v in (줄.get("결과") or {}).get("맡은칸") or []:
            원 = 얻기(원가정, 자리)
            있 = 원 is not 없음
            if 있 and 같은가(원, v) and (줄["규칙"], tuple(자리)) in 옛:
                원, 있 = 옛[(줄["규칙"], tuple(자리))]
            낸.append([list(자리), copy.deepcopy(원) if 있 else None, 있])
        줄["적용전"] = 낸
        줄["적용전해시"] = 적용전해시(줄)
    return 줄들


def _되돌린가정(가정, 적용전, 규칙=None):
    """그 카드의 칸만 적용전 값으로 돌린 사본(값 영향 셈). 규칙(현금보정을 스스로 말하는 카드)을 주면 칸의 규칙 근거도 규칙 전 글로 돌린다
    (규칙 근거의 βU 현금보정 기계 표식이 돌린 βU 에 붙지 않게 · 엔진 `현금보정판정`)."""
    g = copy.deepcopy(가정)
    for 자리, v, 있 in 적용전:
        k = _근거키(자리) if 규칙 else None
        근 = 얻기(g, k) if k else 없음
        if 규칙근거인가(근):     # 이 카드 근거 · 이 카드 표식을 이은 다른 규칙 근거(J22)
            끝 = "%s" % (근[3] if len(근) > 3 else "")
            원래 = next((끝.split(머, 1)[1] for 머 in (원래근거머리,) + _옛원래근거머리 if 머 in 끝), "")
            놓기(g, k, [원래] if 원래 else [])
        if 있:
            놓기(g, 자리, copy.deepcopy(v))
        else:
            d = 얻기(g, 자리[:-1])
            if isinstance(d, dict):
                d.pop(자리[-1], None)
    return g


_정한것칸 = {}


def 정한것요약(가정, 경로):
    """장부 줄마다 「누가 정했나」 · 값 영향. 장부가 없거나 다른 가정의 장부면 None.
    값 영향 = 지금 기준 주당가치 - 그 카드가 쓴 칸만 규칙을 대기 전 값(장부 `적용전`)으로 돌린 기준 주당가치. 둘 다 엔진으로 센다.
    돌려줌: {"모드", "규칙표판", "주당가치", "장부줄수", "줄": [{번호, 이름, 강도, 갈래, 적용, 문구, 판정, V돌림, 차, 비, 덮어쓰기, 까닭, 경보}]}. 경보 = 독자에게 닿을 경보(결과 값.사람경보).
    줄 차례: 정함 · 사람 · 정하지 못함 · 멈춤 · 확인 실패 묶음 안에서 근거 없음 · 약 · 중 · 강 · 해당 없음, 같은 강도는 값 영향 절댓값이 큰 순서."""
    p = os.path.join(경로, "가정.json") if os.path.isdir(경로) else 경로
    회차 = os.path.dirname(os.path.abspath(p))
    장 = 장부읽기(회차)
    if not 장 or 장.get("가정") != os.path.basename(p):
        return None
    표, 해시 = 규칙표읽기()
    k = (os.path.abspath(p), 정규해시(가정), 정규해시(장), 해시)
    if k in _정한것칸:
        return _정한것칸[k]
    맥 = 맥락(가정, p, 표, 해시)
    전부, 오류 = 맥.엔진()
    V = _주당(전부) if 전부 else None
    표카 = {c["번호"]: c for c in 표["카드"]}
    강차례 = {s: i for i, s in enumerate(표.get("묶음순서") or [])}
    줄들 = []
    for r in 장.get("줄") or []:
        if not isinstance(r, dict):
            continue
        카 = 표카.get(r.get("규칙"))
        판 = 투자자판정(회차, r.get("규칙"), 표, 줄판정=False)
        if 카 is not None:                                   # 글은 지금 가정으로 다시 돌린 규칙에서(장부 글은 장부를 쓴 때의 엔진 값이다)
            지금 = 실행(맥, 카)
            r = dict(r, 문구=지금["문구"], 문구값=지금["문구값"], 근거강도=지금["근거강도"],
                     결과=dict(r.get("결과") or {}, 판정=지금["결과"]["판정"], 값=지금["결과"]["값"]))
        if 카 is None:
            갈 = "확인 실패"
        elif 카.get("닫지못함") and not (r.get("결과") or {}).get("멈춤"):   # 도구 결함 카드가 결함 0 을 냈다(사실 줄)
            갈 = "정함"
            판 = dict(판, 까닭="결함 없음")
        elif 판["갈래"] == "모형":
            갈 = "정함"
        elif 판["갈래"] == "사람 값":
            갈 = "사람"
        elif 판.get("자료없음"):
            갈 = "멈춤"                                      # 구할 수 없는 자료로 멈춘 줄. 막지는 않지만 표에서는 「자료가 없어 보류」 묶음이다
        elif 판["갈래"] == "정하지 못함" and (r.get("문구값") or {}).get("적용") == 다시맞춤적용:
            갈 = "정함"                                      # 권장만 카드지만 다시맞춤이 그 목표로 값을 닫았다(적용 칸이 지금 가정으로 다시 잰 판)
            판 = dict(판, 까닭="다시맞춤이 이 규칙의 목표 영업이익률로 영구기간 이익률을 닫았다(관측.목표영업이익률.닫음)")
        else:
            갈 = 판["갈래"]
        닫힘 = 갈 == "정함" and (r.get("문구값") or {}).get("적용") == 다시맞춤적용
        x = {"번호": r.get("규칙"), "이름": r.get("이름") or (카 or {}).get("이름"), "강도": r.get("근거강도") or (카 or {}).get("근거강도"),
             "갈래": 갈, "적용": r.get("적용"), "문구": r.get("문구") or "", "판정": (r.get("결과") or {}).get("판정"),
             "V돌림": None, "차": None, "비": None, "까닭": 판["까닭"],
             "덮어쓰기": ("판단모형.덮어쓰기.%s" % r.get("규칙")) if (카 or {}).get("쓰기") == "가정칸"
                         else ("설계도 동인가정.목표영업이익률" if 닫힘 else None),
             "틀": (카 or {}).get("공개문구틀") or "", "문구값": r.get("문구값") or {},
             "경보": [w for w in (((r.get("결과") or {}).get("값") or {}).get("사람경보") or []) if isinstance(w, str) and w]}   # 독자에게 닿을 경보(레터 부록 E · 듀엣)
        되 = [t for t in (r.get("적용전") or []) if isinstance(t, list) and len(t) == 3]
        if 갈 == "정함" and V is not None and 되 and any(not t[2] or not 같은가(t[1], 얻기(가정, t[0])) for t in 되):
            # 근거도 돌리는 것은 현금보정을 스스로 말하는 규칙(J21)뿐. 이은 표식은 앞 규칙 몫이라 그대로 둔다
            돌, 오 = 맥.엔진(_되돌린가정(가정, 되, r.get("규칙") if _현금보정말하나(r) else None))
            v2 = _주당(돌) if 돌 else None
            if v2 is not None:
                x.update(V돌림=v2, 차=V - v2, 비=((V - v2) / abs(v2)) if v2 else None)
        elif 갈 == "정함" and V is not None and (r.get("결과") or {}).get("맡은칸") and not 되:
            x.update(갈래="확인 실패", 까닭="맡은 칸이 있는데 적용전이 없어 값 영향을 셀 수 없다")
        elif 갈 == "정함" and V is not None and not 닫힘:     # 다시맞춤 닫힘은 규칙 전 값(설계도 목표)에 엔진이 닿지 못해 값 영향을 세지 않는다
            x.update(V돌림=V, 차=0.0, 비=0.0)
        줄들.append(x)
    줄들.sort(key=lambda x: (갈래차례.index(x["갈래"]) if x["갈래"] in 갈래차례 else 9, 강차례.get(x["강도"], 9),
                           -abs(x["비"] or 0.0), "%s" % x["번호"]))
    낸 = {"모드": 장.get("모드") or 모드읽기(가정), "규칙표판": 표["판"], "주당가치": V, "엔진오류": 오류 or None,
          "장부줄수": len([r for r in 장.get("줄") or [] if isinstance(r, dict)]), "줄": 줄들}
    _정한것칸[k] = 낸
    return 낸


def 정한것줄(요, 번호):
    for x in (요 or {}).get("줄") or []:
        if x["번호"] == 번호:
            return x
    raise KeyError(번호)


def 규칙근거있나(가정):
    """가정 근거 칸에 규칙 근거 표지가 하나라도 있나(판단모형이 쓴 칸)."""
    for 블록 in ("근거", "원천근거", "WACC근거"):
        for v in ((가정 or {}).get(블록) or {}).values() if isinstance((가정 or {}).get(블록), dict) else []:
            if 규칙근거머리 in json.dumps(v, ensure_ascii=False):
                return True
    return False


def 게이트검사(회차, 편, 가정=None):
    """레터 게이트 ㉒. 돌려줌: (막힘 목록, 말). 장부가 없고 가정에 규칙 근거 표지도 없는 옛 회차만 ([], None).
    `가정` 을 안 주면 회차의 가정*.json 을 모두 본다."""
    장 = 장부읽기(회차)
    if 장 is None:
        가정들 = [가정] if 가정 is not None else []
        if 가정 is None:
            for q in glob.glob(os.path.join(회차, "가정*.json")):
                try:
                    가정들.append(json.load(io.open(q, encoding="utf-8")))
                except (OSError, ValueError):
                    pass
        if any(규칙근거있나(g) for g in 가정들):
            return ["가정 근거에 「%s」 표지가 있는데 판단모형 장부가 없다(장부를 지웠다). 판단모형.py --적용 을 다시 돌린다" % 규칙근거머리], "장부 없음"
        return [], None
    막 = []
    표, 해시 = 규칙표읽기()
    됨, 까닭 = 규칙표배포확인(표, 해시, 회차)
    if not 됨:
        막.append(까닭)
    if 장.get("규칙표해시") != 해시 or any(x.get("규칙표해시") != 해시 for x in 장.get("줄") or []):
        막.append("판단모형 장부의 규칙표 해시가 지금 규칙표와 다르다(--적용 을 다시 돌린다)")
    if 규칙표문장(표["판"], 해시, True, 회차) not in (편 or ""):
        막.append("부록 E 에 판단 규칙표 판 · 해시 문장(배포 지문과 같음)이 없다(초안을 다시 낸다)")
    return 막, "판 %s" % 표["판"]


# ── 대사 ────────────────────────────────────────────────

def 대사(맥, 장부=None):
    """돌려줌: (어긋남 목록, 못 맞댄 목록)."""
    어긋, 못 = [], []
    배, 배까닭 = 규칙표배포확인(맥.표, 맥.표해시, 맥.회차)
    if not 배:
        어긋.append("규칙표가 배포 지문과 다르다: %s(규칙표를 고쳤으면 판을 올리고 플러그인 뿌리 `배포지문.json` 도 고친다)" % 배까닭)
    try:
        경문 = json.load(io.open(경보문턱경로, encoding="utf-8"))
        카 = {c["번호"]: c for c in 맥.표["카드"]}
        짝 = [("J21", "띠", "βU띠"), ("J21", "본값최소", "βU본값최소곳"), ("J21", "본값결정계수중앙", "βU본값결정계수중앙"),
             ("J21", "벌어짐폭", "βU벌어짐폭"), ("J21", "규모비", "βU규모비"), ("J21", "소형다수비", "βU소형다수비"), ("J29", "비율", "속도비문턱")]
        for 번, k, 경k in 짝:
            if 카[번]["문턱"][k] != 경문[경k]["값"]:
                어긋.append("%s.%s 가 판단경보문턱.%s 와 다르다" % (번, k, 경k))
    except (OSError, ValueError, KeyError) as e:
        못.append("판단경보문턱 짝을 못 맞댔다(%s)" % type(e).__name__)
    if 장부 is not None and 장부.get("가정") != os.path.basename(맥.가정경로):
        장부 = None
    줄들 = 장부["줄"] if 장부 else 돌리기(맥)
    표카 = {c["번호"]: c for c in 맥.표["카드"]}
    for 줄 in 줄들:
        카 = 표카.get(줄.get("규칙"))
        if 카 is None:
            어긋.append("%s: 규칙표에 없는 카드" % 줄.get("규칙"))
            continue
        다시 = 문구짓기(카["공개문구틀"], 줄.get("문구값"))
        if 다시 != 줄.get("문구"):
            어긋.append("%s: 문구가 틀과 문구값으로 다시 지은 것과 다르다" % 카["번호"])
            continue
        조각 = 문구풀기(카["공개문구틀"], 줄["문구"])
        if 조각 is None:
            어긋.append("%s: 문구를 틀로 풀지 못했다" % 카["번호"])
            continue
        꼴들 = {m.group(1): m.group(2) for m in _자리표.finditer(카["공개문구틀"])}
        for 이름, 원천 in (카.get("대사") or {}).items():
            v, 왜 = 맥.원천값(원천)
            if 왜 == "엔진":
                못.append("%s.%s: 엔진이 안 돌아 못 맞댔다" % (카["번호"], 이름))
                continue
            기대 = 꼴(v, 꼴들[이름])
            if 조각.get(이름) != 기대:
                어긋.append("%s.%s: 문구 「%s」 대 %s 「%s」" % (카["번호"], 이름, 조각.get(이름), 원천, 기대))
    return 어긋, 못


# ── 보기 ────────────────────────────────────────────────

def 표찍기(줄들):
    print("%-8s %-4s %-14s %-4s %s" % ("카드", "강도", "적용", "차이", "판정 / 문구"))
    for x in 줄들:
        print("%-8s %-4s %-14s %-4d %s" % (x["규칙"], x["근거강도"], x["적용"], len(x["차이"]), x["결과"]["판정"]))
        print("%s  %s" % (" " * 8, x["문구"]))
        for d in x["차이"][:3]:
            print("%s  차이 %s 규칙 %s · 지금 %s" % (" " * 8, ":".join(d["자리"]), _짧게(d["규칙값"]), _짧게(d["지금값"])))
        if len(x["차이"]) > 3:
            print("%s  차이 외 %d칸" % (" " * 8, len(x["차이"]) - 3))
        for w in x["경보"]:
            print("%s  경보 %s" % (" " * 8, w))


def 정한것찍기(요):
    print("모드 %s · 규칙표 판 %s · 기준 주당가치 %s · 장부 줄 %d" % (요["모드"], 요["규칙표판"], _짧게(요["주당가치"]), 요["장부줄수"]))
    print("%-8s %-4s %-10s %-12s %s" % ("카드", "강도", "갈래", "값 영향", "이름 / 문구"))
    for x in 요["줄"]:
        영 = "-" if x["비"] is None else "%+.2f%%" % (x["비"] * 100)
        print("%-8s %-4s %-10s %-12s %s" % (x["번호"], x["강도"], x["갈래"], 영, x["이름"]))
        print("%s  %s" % (" " * 8, x["문구"]))
        if x["갈래"] not in ("정함",):
            print("%s  까닭 %s" % (" " * 8, x["까닭"]))
    셈 = {}
    for x in 요["줄"]:
        셈[x["갈래"]] = 셈.get(x["갈래"], 0) + 1
    print("갈래별 %s" % " · ".join("%s %d" % kv for kv in 셈.items()))


_베타경로말 = {"본값": "동종 본값 중앙값", "업종": "업종 평균", "대상회귀": "이 회사 자신의 주가 회귀"}


AI몫머리 = "  [AI 몫 · 안내에 넣지 않음] "            # 답을 적을 때 AI 가 보는 줄(가정 칸 · 적는 꼴 · 적는 명령). 사용자 안내 파일에는 쓰지 않는다


def 멈춤문항글(표, 맥=None):
    """투자자 모드 확인 질문 안내. 돌려줌: [(줄, 사용자 글인가)].
    사용자 글 줄은 쉬운 말(`용어.py --쉬운말` 0)이고, AI 몫 줄(가정 칸 키 · 적는 꼴 · 적는 명령)은 `AI몫머리` 를 달아 화면에만 찍는다."""
    낸 = [("# 확인 질문 안내", True), ("", True),
          ("투자자 모드라 네 가지만 여쭙니다. 나머지는 ADDER 의 자동 판단 규칙이 정합니다.", True)]
    for q in 질문들(표):
        낸 += [("", True), ("%s %s" % (q["번호"], q["이름"]), True), ("  질문: %s" % q["질문"], True),
               ("  답: %s" % q["답꼴"], True), ("  답하지 않으면: %s" % q["무응답"], True)]
        낸 += [(줄, True) for 줄 in _질문표(맥, q) + _답닿음(맥, q)]
        낸.append((AI몫머리 + "답이 가는 칸: %s (사람 답 파일 `_raw/사람답/` 근거)" % q["가는칸"], False))
        if q.get("적는꼴"):
            낸.append((AI몫머리 + "가정에 적는 꼴: %s" % q["적는꼴"], False))
        낸.append((AI몫머리 + "적는 명령: python3 스크립트/넘긴몫.py 가정.json --사유 %s \"<답>\" --사람 --근거 _raw/사람답/<파일>"
                   " (가정 칸에 답과 근거를 적고 이 줄을 닫는다. 덧칸은 --덧 '<JSON 객체>')" % q["번호"], False))
    return 낸


def 멈춤문항찍기(표, 모드, 맥=None, 낼=None):
    """화면에는 사용자 글과 AI 몫 줄을 모두 찍는다. `낼` 을 주면 그 파일(확인 질문 안내 `_raw/멈춤_문항통지.md`)에 사용자 글 줄만 쓴다."""
    if 모드 != "투자자":
        print("회계사 모드다. 멈춤 문항은 지금처럼 거친 바퀴 한 표 · 기본 셋 · 뼈대 판단으로 낸다(넘긴 몫 줄에 모형 권장이 붙는다)")
        return
    줄들 = 멈춤문항글(표, 맥)
    for 줄, _ in 줄들:
        print(줄)
    if 낼:
        with io.open(낼, "w", encoding="utf-8", newline=chr(10)) as f:
            f.write("\n".join(줄 for 줄, 사용자 in 줄들 if 사용자) + "\n")
        print("")
        print("확인 질문 안내(사용자 글 줄만)를 썼다: %s" % 낼)


# ── 멈춤 문항 화면: 질문이 가리키는 표 · 답이 값에 쓰이는지(판단 기록에서 읽는다. 새 판정 없음) ─────

_적용말 = {"씀": "값에 씀", "일부 사람 값 우선": "값에 씀(일부 칸은 사람이 적은 값이 앞섬)",
          "덮어씀": "직접 고친 값이 앞섬(이 답으로 쓰지 않음)", "사람 값 우선": "사람이 적은 값이 앞섬(이 답으로 쓰지 않음)",
          "보류": "쓰면 평가 모형이 서지 않아 쓰지 않음", "쓸 칸 없음": "값에 쓰는 규칙이지만 지금은 쓴 칸 없음",
          "권장만": "참고로 보이기만 함(값에 쓰지 않음)", "없음": "기록만 함(값에 쓰지 않음)"}
_값에쓴적용 = ("씀", "일부 사람 값 우선")


def 답적용(가정경로, 키):
    """질문 답 칸 하나(`판단모형.사람답.<키>`)가 이번 값에 쓰였나. 질문 화면 · 듀엣 · 레터가 같이 부르는 한 곳이다.
    판단 기록(`_raw/판단모형장부.json`) 줄 가운데 입력에 그 답 칸(`가정:판단모형:사람답:<키>`)이 있는 규칙과 그 규칙의 적용 상태를 그대로 옮긴다(새 판정 없음).
    돌려줌: {"기록": 이 가정의 판단 기록이 있나, "때", "씀", "다시맞춤", "줄": [(규칙, 이름, 적용말)]}. 기록이 없으면 씀 = False 이고 기록 = False."""
    p = os.path.abspath(가정경로)
    if os.path.isdir(p):
        p = os.path.join(p, "가정.json")
    장 = 장부읽기(os.path.dirname(p))
    낸 = {"기록": False, "때": None, "씀": False, "다시맞춤": False, "줄": []}
    if not 장 or 장.get("가정") != os.path.basename(p):
        return 낸
    낸.update(기록=True, 때=장.get("작성") or "때 모름")
    칸 = "가정:판단모형:사람답:%s" % 키
    for x in 장.get("줄") or []:
        if not isinstance(x, dict) or 칸 not in (x.get("입력") or {}):
            continue
        적 = "%s" % (x.get("적용") or "")
        if (x.get("문구값") or {}).get("적용") == 다시맞춤적용:
            말 = "값에 씀(다시 맞춤 단계가 이 규칙의 영업이익률 경로를 씀)"
            낸.update(씀=True, 다시맞춤=True)
        else:
            말 = _적용말.get(적, 적 or "적용 상태 없음")
            if 적 in _값에쓴적용:
                낸["씀"] = True
        낸["줄"].append((x.get("규칙"), x.get("이름") or x.get("규칙"), 말))
    return 낸


def _답닿음(맥, q):
    """질문 답이 이번 값에 쓰이는지(`답적용` 을 글로). 기록이 없거나 다른 가정의 기록이면 적지 못했다고 쓴다."""
    if 맥 is None:
        return []
    d = 답적용(맥.가정경로, q.get("키"))
    if not d["기록"]:
        return ["  이 답이 이번 값에 쓰이나: 아직 이 가정의 판단 기록이 없어 적지 못했습니다(자동 판단 규칙을 적용한 뒤 다시 찍으면 적힙니다)"]
    if not d["줄"]:
        return ["  이 답이 이번 값에 쓰이나: 쓰이지 않음. 지금 판단 기록(%s)에 이 답을 읽는 규칙이 없습니다" % d["때"]]
    머리 = ("  이 답이 이번 값에 쓰이나: 씀. 지금 판단 기록(%s)에서 아래 규칙이 이 답을 읽어 값에 썼습니다" % d["때"] if d["씀"] else
           "  이 답이 이번 값에 쓰이나: 쓰이지 않음. 지금 판단 기록(%s)에서 이 답을 읽는 규칙은 값에 쓰지 않았습니다. 답은 참고로 보이기만 합니다" % d["때"])
    return [머리] + ["    - %s: %s" % (_화면값(이름), 말) for _규, 이름, 말 in d["줄"]]


def _해말(k):
    m = re.fullmatch(r"FY(\d{4})A?", "%s" % k)
    if m:
        return "%s년" % m.group(1)
    m = re.fullmatch(r"(\d{1,2})M(\d{2})A?", "%s" % k)
    return "20%s년 %s개월 누계" % (m.group(2), m.group(1)) if m else "%s" % k


def _질문표(맥, q):
    """질문문이 「아래」 라고 가리키는 자료(Q1 매출 구분과 비중 · Q2 다섯 구간 · Q4 지난 실적)를 표로. 판단 모형이 그 답을 읽을 때 쓰는 같은 자료다."""
    if 맥 is None or q.get("번호") not in ("Q1", "Q2", "Q4"):
        return []
    try:
        return {"Q1": _표매출구분, "Q2": _표다섯구간, "Q4": _표지난실적}[q["번호"]](맥, q)
    except Exception as e:                                   # noqa: BLE001
        return ["  (아래 표를 만들지 못했습니다: %s)" % ("%s" % e).split("\n")[0][:120]]


def _표매출구분(맥, q):
    try:
        from 엔진 import 매출 as M                           # noqa: PLC0415
        원천번호 = {s + 1: M.매출구분[s][0] for s in range(len(M.매출구분))}
    except Exception:                                        # noqa: BLE001
        원천번호 = {1: 86, 2: 87, 3: 88, 4: 89, 5: 90, 6: 91}
    원천 = 맥.가정.get("원천") or {}
    구분 = [x for x in ((맥.가정.get("구조") or {}).get("매출구분") or []) if isinstance(x, dict) and x.get("번호") and not x.get("상위")]
    무 = re.compile(r"^(FY\d{4}A?|\d{1,2}M\d{2}A?)$")
    줄 = []
    for x in 구분:
        행 = 원천.get("%d" % 원천번호.get(int(x["번호"]), 0)) or {}
        줄.append((int(x["번호"]), "%s" % (x.get("이름") or "구분 %s" % x["번호"]), {k: 수(v) for k, v in 행.items() if 무.match("%s" % k)} if isinstance(행, dict) else {}))
    열 = []
    for _, _, v in 줄:
        열 += [k for k in v if k not in 열]
    열 = 열[-3:]
    if not 줄 or not 열:
        return ["  아래 표: 공시 매출 구분 금액이 아직 가정에 없습니다(매출 구분이 정해진 뒤 찍힙니다)"]
    단 = (맥.가정.get("메타") or {}).get("금액단위") or ""
    낸 = ["  아래 표: 공시에 나온 매출 구분과 비중(금액 단위 %s)" % 단 if 단 else "  아래 표: 공시에 나온 매출 구분과 비중",
          "    %-4s %-18s %s" % ("번호", "구분", "   ".join("%s 금액(비중)" % _해말(k) for k in 열))]
    합 = {k: sum(v.get(k) or 0.0 for _, _, v in 줄 if v.get(k) is not None) for k in 열}
    for n, 이름, v in 줄:
        칸 = []
        for k in 열:
            a = v.get(k)
            칸.append("자료 없음" if a is None else "%s(%.1f%%)" % (format(a, ",.0f"), a / 합[k] * 100) if 합[k] else format(a, ",.0f"))
        낸.append("    %-4s %-18s %s" % (n, 이름, "   ".join(칸)))
    return 낸


def _표다섯구간(맥, q):
    카 = next((c for c in 맥.표["카드"] if c["번호"] == "Q2-보정"), None)
    if 카 is None:
        return ["  아래 표: 규칙표에 매출 성장 카드가 없어 다섯 구간을 찍지 못했습니다"]
    부 = _보정().기준부류(맥.가정, 맥.회차, 맥.표)
    띠 = 카["문턱"].get("띠분위") or {}
    값들 = 부.get("q") or {}
    낸 = ["  아래 표: 비슷한 크기 회사들이 실제로 보인 5년 매출 성장(연 평균) 다섯 구간",
          "    비교 집단: %s%s" % (부.get("이름") or "없음", " · 회사 %s곳" % 부["관측수"] if 부.get("관측수") else "")]
    for c in q.get("선택지") or []:
        k = 띠.get(c.get("값"))
        if not k:
            continue
        v = 수(값들.get(k))
        낸.append("    %s %-10s %s" % (c.get("표"), c.get("글"), "자료 없음" if v is None else "연 %+.1f%%" % (v * 100)))
    return 낸


def _표지난실적(맥, q):
    import 정상화 as _정                                     # noqa: PLC0415
    해들 = [x for x in (_정.관측시계열(맥.가정, 맥.가정경로).get("해") or []) if isinstance(x, dict) and x.get("해")]
    해들 = 해들[-10:]
    if not 해들:
        return ["  아래 표: 지난 실적이 아직 없습니다"]
    낸 = ["  아래 표: 지난 실적(자동 판단 규칙이 오르내림을 볼 때 쓰는 같은 실적)",
          "    %-6s %-14s %s" % ("해", "매출 증감", "영업이익률")]
    앞 = None
    for x in 해들:
        m, o = 수(x.get("매출")), 수(x.get("영업이익률"))
        증 = "-" if not (m and 앞) else "%+.1f%%" % ((m / 앞 - 1) * 100)
        낸.append("    %-6s %-14s %s" % (x["해"], 증, "자료 없음" if o is None else "%.1f%%" % (o * 100)))
        앞 = m
    return 낸


def _짧게(v):
    if isinstance(v, float):
        return "%.6g" % v
    t = json.dumps(v, ensure_ascii=False, default=str)
    return t if len(t) <= 60 else t[:57] + "..."


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="판단 모형 규칙 카드")
    ap.add_argument("가정")
    ap.add_argument("--적용", action="store_true", help="덮어쓰기 · 사람 값이 없는 칸만 가정에 쓰고 장부를 쓴다")
    ap.add_argument("--대사", action="store_true", help="공개 문구 숫자와 엔진 · 가정 값을 맞댄다")
    ap.add_argument("--낼", default=None, help="보기 · 적용 결과 줄을 이 파일에도 쓴다. --멈춤문항 과 함께면 확인 질문 안내(사용자 글 줄만)를 이 파일에 쓴다")
    ap.add_argument("--모드", default=None, choices=["회계사", "투자자"], help="장부에 적는 모드. 안 주면 가정 `메타.모드`(없으면 회계사). 메타와 다르면 입력 오류")
    ap.add_argument("--장부만", action="store_true", help="가정은 쓰지 않고 장부만 지금 가정 · 재료로 다시 잰다(적용전은 앞 장부에서 잇는다)")
    ap.add_argument("--정한것", action="store_true", help="「ADDER 가 정한 것」 표(장부 줄마다 누가 정했나 · 값 영향)를 찍는다. 쓰지 않는다")
    ap.add_argument("--멈춤문항", action="store_true", help="투자자 모드 멈춤 통지의 네 질문(쉬운 말 질문문 · 답 꼴 · 무응답 기본)을 찍는다")
    ap.add_argument("--배포지문", default=None, help="배포 지문 파일을 명시로 준다(개발 · 회귀 전용. 안 주면 플러그인 뿌리 환경변수 · 스크립트 자리 · 평가 폴더 사본 원본 · 설치 기록 차례로 찾는다)")
    ap.add_argument("--지문", action="store_true", help="지금 규칙표 판 · 해시와 배포 지문을 찍는다(개발용)")
    a = ap.parse_args(argv)
    명시받기(a.배포지문)
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
        표, 표해시 = 규칙표읽기()
    except (OSError, ValueError) as e:
        sys.stderr.write("가정 · 규칙표를 못 읽었다: %s\n" % e)
        return 입력오류
    try:
        모드 = 모드읽기(가정)
    except ValueError as e:
        sys.stderr.write("%s\n" % e)
        return 입력오류
    if a.모드 and a.모드 != 모드:
        sys.stderr.write("--모드 %s 가 가정 메타.모드(%s)와 다르다. 모드는 가정 `메타.모드` 에 적는다\n" % (a.모드, 모드))
        return 입력오류
    맥 = 맥락(가정, a.가정, 표, 표해시)
    if a.멈춤문항:
        멈춤문항찍기(표, 모드, 맥, a.낼)
        return 통과
    if a.정한것:
        요 = 정한것요약(가정, a.가정)
        if 요 is None:
            sys.stderr.write("이 가정의 판단모형 장부가 없다(--적용 을 먼저 돌린다)\n")
            return 입력오류
        정한것찍기(요)
        return 통과
    if a.지문:
        됨, 까닭 = 규칙표배포확인(표, 표해시, 맥.회차)
        print("규칙표 판 %s · 해시 %s · 배포 지문 %s(%s)" % (표["판"], 표해시, "같음" if 됨 else "다름", 까닭))
        return 통과 if 됨 else 발견
    if a.대사:
        어긋, 못 = 대사(맥, 장부읽기(맥.회차))
        for x in 못:
            print("못 맞댐 %s" % x)
        for x in 어긋:
            print("어긋남 %s" % x)
        print("대사 어긋남 %d · 못 맞댐 %d" % (len(어긋), len(못)))
        return 발견 if 어긋 else 통과
    if a.장부만:
        if a.적용:
            sys.stderr.write("--장부만 과 --적용 은 함께 쓰지 않는다\n")
            return 입력오류
        옛장부 = 장부읽기(맥.회차)
        if not 옛장부 or 옛장부.get("가정") != os.path.basename(a.가정):
            print("장부만: 이 가정의 판단모형 장부가 없어 다시 재지 않았다(--적용 이 장부를 쓴다)")
            return 통과
        줄들 = 돌리기(맥)
        적용전짓기(맥.가정, 줄들, 옛장부)
        p = 장부쓰기(맥, 줄들, 모드)
        print("장부만: 가정은 쓰지 않고 장부를 지금 가정 · 재료로 다시 쟀다 · 장부 %s" % p)
    elif a.적용:
        원 = copy.deepcopy(가정)
        옛장부 = 장부읽기(맥.회차)
        줄들, 쓴 = 적용하기(맥)
        적용전짓기(원, 줄들, 옛장부 if (옛장부 or {}).get("가정") == os.path.basename(a.가정) else None)
        if not 같은가(원, 맥.가정):
            임시 = a.가정 + ".쓰는중"
            io.open(임시, "w", encoding="utf-8").write(json.dumps(맥.가정, ensure_ascii=False, indent=1))
            os.replace(임시, a.가정)
        p = 장부쓰기(맥, 줄들, 모드)
        print("적용: 가정 칸 %d개를 썼다 · 장부 %s" % (쓴, p))
    else:
        줄들 = 돌리기(맥)
    표찍기(줄들)
    if a.낼:
        io.open(a.낼, "w", encoding="utf-8").write(json.dumps(줄들, ensure_ascii=False, indent=1, default=str))
    return 통과


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    sys.exit(main())
