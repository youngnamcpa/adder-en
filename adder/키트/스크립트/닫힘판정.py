# -*- coding: utf-8 -*-
"""닫힘판정: 넘긴 몫 · 검토 의견 · 본선넘김 판단 · 멈춤 답을 「누가 · 무엇으로」 닫았는지 가른다.

닫는 자리마다 이 파일의 함수를 부른다. 넘긴몫.py(사유 · 멈춤 답 · 성격 확정) · 자체검사.py(검토의견 · 15번 넘김) · 본선넘김.py(닫기 · 장부) ·
붓기.py(15번 의견 칸) · 워크북마감.py(의견 요건) · 레터게이트.py(⑤) · 레터.py(부록 E 사람 닫힘 목록)가 같은 셈을 쓴다.

사람 닫힘
  `사람근거` {"파일", "해시", "시각"} 하나로만 선다. 읽을 때마다 `사람근거확인` 으로 다시 잰다.
  파일은 회차 폴더의 `_raw/사람답/` 아래에 있어야 하고, 해시(sha256 앞 16자)가 기록과 같아야 하고, 사람 답 파일 꼴(`받은 시각:` 줄 ·
  `## 원문` 절)을 갖춰야 한다. 누가 칸의 글(「사람」 · 「사용자」)만으로는 서지 않는다. 확인에 실패하면 보고됨이고 「사람근거 확인 실패」 를 낸다.
  답 줄: 닫을 때 그 판단의 표지(본선넘김 번호 「A2-2」 · 질문 번호 「Q3」 · `--답줄`)로 시작하는 답 줄이 `## 원문` 에 있으면
  `사람근거` 에 {"답줄", "줄해시"} 를 더 적고, 다시 잴 때 파일 전체가 아니라 그 답 줄만 견준다. 같은 파일에 다른 판단의 답 줄을
  더해도 이미 닫힌 판단은 다시 열리지 않는다. 그 답 줄을 고치거나 지우면 확인 실패다. 답 줄이 없으면 파일 전체 해시로 잰다.
AI 대리 답
  사람 대신 AI 가 답한 것은 사람 답 파일 머리의 `답한 이: AI 대리` 줄(파일 전체) 또는 답 줄 앞 `[AI 대리]` 표지(그 줄만)로 적는다.
  닫힘은 사람 답과 같은 규칙으로 서되 근거종류가 「AI 대리 답」 이고, 넘긴 몫 · 레터 부록 E · 판단모형 근거에 「AI 대리 답」 으로 드러난다.
사람 몫(`사람몫` 참)
  V1~V4 사람이 볼 것 · critical · 멈춤 문항 · 범위 문항 · 기본값 · 성격 확정. 에이전트는 어떤 딱지 · 글로도 닫지 못한다(보고됨).
사람 몫이 아닌 줄(자체검사 검토 의견 · 본선넘김)
  보고      판단 대기 · 보고 말이 든 글. 보고됨(미결)
  사실      첫 칸이 `[원문 · <사실 종류>]` · `[도구 · <사실 종류>]` 딱지. 글에 적은 출처(파일 이름 · 「<n>번 <칸>」)를 실제로 확인한다.
            파일은 회차 폴더 안에 있어야 하고, 시트 칸은 회차 워크북에 그 시트 · 칸(값이 있는 칸)이 있어야 한다. 하나라도 없거나 확인할 출처가 없으면 보고됨
  설명      딱지 없는 에이전트 글. 모형 구조가 그 경보를 내는 까닭. 닫힌다
모형 닫힘(셋째 쪽)
  `모형근거` {"규칙": 카드 번호} 하나로만 선다. 글을 읽지 않는다. 읽을 때마다 `판단모형.다시재기` 로 다시 잰다(장부 줄 · 규칙표 해시가
  도구가 아는 판 · 장부의 규칙표 · 도구 해시 · 다시 모은 입력해시 · 다시 돌린 결과와 가정 칸). 덮어쓴 칸 · 사람 값 칸은 모형 닫힘이 아니다.
  모드 「투자자」 에서만 닫힘이 된다(닫은쪽 「모형」 · 근거종류 「규칙」). 모드 「회계사」(기본)는 닫지 않고 결과에 「모형」(권장 문구)만 붙인다.
  투자자 모드에서도 권장만 카드 · 보류 · 멈춤 결과 · 사람 값 칸은 닫지 않는다(`판단모형.투자자판정`. 넘긴 몫이 「정하지 못함」 · 멈춤으로 가른다).
  사람 몫은 회계사 모드에서 풀리지 않는다. 확인에 실패하면 「모형근거 확인 실패」 를 붙인다(투자자 모드는 보고됨).
한계: 사람 답 파일을 꾸며 내는 의도적 위조는 기계로 다 막지 못한다. 그래서 레터 부록 E 가 사람 닫힘 목록과 근거 파일을 싣고 사람이 다시 본다.
"""
import glob
import hashlib
import io
import os
import re

사람답폴더 = os.path.join("_raw", "사람답")
사실종류 = ("값 차이", "라벨 불일치", "검사식 결함", "표기 차이", "단위 차이", "산술 일치", "중복 계상")
사실딱지 = re.compile(r"^\s*\[(원문|도구)\s*[·:]\s*(%s)\s*\]" % "|".join(re.escape(x) for x in 사실종류))
파일말 = re.compile(r"([\w가-힣./-]+\.(?:json|py|xlsx|md|txt|csv|htm|html|pdf))\b")
칸말 = re.compile(r"(\d{1,2})번\s*(?:시트\s*)?([A-Z]{1,3})(\d{1,5})\b")
# 보고 · 대기 말(사람 몫이 아닌 줄에서만 쓴다). 「보고서」는 보고 말이 아니다
보고말 = re.compile(
    r"(사람|사용자|회계사)\s*(의\s*)?(판단|확정|결정|답|확인|검토)\s*(을|를|이|가)?\s*(대기|필요|기다|몫|요함|요한다|남)"
    r"|판단은\s*사람|사람이\s*(정|확정|판단|고르|고른|골라|볼|본다|답|결정)"
    r"|(판단|확정|결정|답|확인)\s*대기"
    r"|남은\s*경보로|경보로\s*남(기|겨|긴|김)"
    r"|보고(?!서)\s*(한다|함|됨|했다|합니다|드림|대기)"
    r"|(로|으로|에게|에)\s*보고(?!서)"
    r"|사람에게\s*넘|(으로|로)\s*넘겨\s*(사람|판단)"
    r"|보류|추후\s*(판단|확인|결정)|다음\s*회차(에|로)\s*(판단|확인|결정|미룬)"
    r"|(판단|결정|확정|선택|확인)(은|는|이|가)?\s*(사람|사용자|회계사)"
    r"|(사람|사용자|회계사)\s*(의\s*)?몫|(판단|확인|검토|결정|확정)\s*(이\s*)?(필요|요망|요청)|의사\s*결정"
)
보고됨표지 = "[보고됨(미결)"
근거실패머리 = "사람근거 확인 실패"


# ── 사람근거 ─────────────────────────────────────────────

def 파일해시(p):
    with io.open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


대리표지 = "AI 대리"
대리머리 = re.compile(r"^답한\s*이\s*[:：]\s*AI\s*대리", re.M)
대리줄표지 = re.compile(r"^\s*(?:[-*]\s*)?\[\s*AI\s*대리\s*\]")
_줄머리 = r"^\s*(?:[-*]\s*)?(?:\[\s*AI\s*대리\s*\]\s*)?(?:덧\s*)?"
# 다른 판단의 답 줄 머리(Q3 · J21 · A2-2 · R-25 · M-목표마진 꼴). 이어진 줄은 여기서 끊는다
판단표지줄 = re.compile(_줄머리 + r"(?:[A-Z]{1,3}\d*-[0-9A-Za-z가-힣]+|[A-Z]{1,3}\d+)(?=[\s:：.)·]|$)")


def _원문(글):
    m = re.search(r"^##\s*원문\s*\n(.*)", 글, re.M | re.S)
    return m.group(1) if m else ""


def 답줄찾기(글, 표지):
    """사람 답 파일 글의 `## 원문` 에서 그 판단의 답 줄(표지로 시작하는 줄과 그 뒤 이어진 줄)을 찾는다. 없으면 None.
    표지 뒤에는 빈칸 · 쌍점 · 마침표 · 닫는 괄호가 와야 한다(「Q3」 이 「Q30」 에, 「A2-2」 가 「A2-23」 에 닿지 않는다).
    이어진 줄은 빈 줄 · 다음 목록 줄(「- 」 · 「* 」) · 제목 줄 · 다른 판단 표지로 시작하는 줄 앞까지다
    (빈 줄 없이 붙은 「Q1 …」 「Q3 …」 는 따로 답 줄이고, 파일 끝에 붙여 쓴 「덧 J21 …」 도 앞 답 줄에 붙지 않는다)."""
    표지 = ("%s" % (표지 or "")).strip()
    if not 표지:
        return None
    줄들 = _원문(글).split("\n")
    머 = re.compile(_줄머리 + re.escape(표지) + r"(?=[\s:：.)·]|$)")
    for i, 줄 in enumerate(줄들):
        if 머.match(줄):
            낸 = [줄.rstrip()]
            for 뒤 in 줄들[i + 1:]:
                if not 뒤.strip() or re.match(r"^\s*(?:[-*]\s|#)", 뒤) or 판단표지줄.match(뒤):
                    break
                낸.append(뒤.rstrip())
            return "\n".join(낸)
    return None


def 줄해시(글):
    return hashlib.sha256(("%s" % 글).encode("utf-8")).hexdigest()[:16]


def 답한이(p, 표지=None):
    """사람 답 파일(과 그 답 줄)을 누가 답했나 → 「AI 대리」 · 「사람」. 머리 `답한 이: AI 대리` 줄이면 파일 전체,
    답 줄 앞 `[AI 대리]` 표지면 그 줄만 AI 대리다. 표지를 주지 않으면 파일에 AI 대리 표지가 하나라도 있을 때 AI 대리로 본다."""
    try:
        글 = io.open(p, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError):
        return "사람"
    머리 = 글.split("## 원문", 1)[0]
    if 대리머리.search(머리):
        return 대리표지
    if 표지:
        줄 = 답줄찾기(글, 표지)
        return 대리표지 if (줄 and 대리줄표지.match(줄)) else "사람"
    return 대리표지 if any(대리줄표지.match(x) for x in _원문(글).split("\n")) else "사람"


def 대리인가(근거):
    """기록된 사람근거가 AI 대리 답인가(근거 dict 의 「답한이」)."""
    return isinstance(근거, dict) and 근거.get("답한이") == 대리표지


def 사람답꼴(p):
    """사람 답 파일 꼴 → 모자란 까닭(갖췄으면 None). 꼴: `받은 시각: <ISO 시각>` 줄 · `## 원문` 절(사람이 남긴 말을 그대로 옮긴다)."""
    try:
        글 = io.open(p, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        return "읽지 못했다(%s)" % type(e).__name__
    if not re.search(r"^받은 시각:\s*\d{4}-\d{2}-\d{2}", 글, re.M):
        return "「받은 시각: YYYY-MM-DD…」 줄이 없다"
    m = re.search(r"^##\s*원문\s*\n(.*)", 글, re.M | re.S)
    if not m or len(m.group(1).strip()) < 2:
        return "「## 원문」 절이 없거나 비었다"
    return None


def 사람근거짓기(파일, 회차, 답줄=None):
    """명령이 사람 답 파일을 받을 때 → (사람근거 dict, 까닭). 파일이 `_raw/사람답/` 아래가 아니거나 꼴이 모자라면 (None, 까닭).
    답줄(판단 표지 · 여럿이면 첫 맞음)을 주고 `## 원문` 에 그 답 줄이 있으면 {"답줄", "줄해시"} 를 더 적는다(다시 잴 때 그 줄만 견준다).
    누가 답했나(「사람」 · 「AI 대리」)를 「답한이」 에 적는다."""
    p = os.path.abspath(파일)
    폴더 = os.path.abspath(os.path.join(회차, 사람답폴더))
    if not p.startswith(폴더 + os.sep):
        return None, "사람 답 파일은 회차 폴더의 %s/ 아래에 둔다(%s)" % (사람답폴더, 파일)
    if not os.path.isfile(p):
        return None, "사람 답 파일이 없다(%s)" % 파일
    꼴 = 사람답꼴(p)
    if 꼴:
        return None, "사람 답 파일 꼴: %s(%s)" % (꼴, 파일)
    import datetime                                      # noqa: PLC0415
    근거 = {"파일": os.path.relpath(p, os.path.abspath(회차)), "해시": 파일해시(p),
          "시각": datetime.datetime.now().isoformat(timespec="seconds")}
    글 = io.open(p, encoding="utf-8").read()
    표지들 = [답줄] if isinstance(답줄, str) else [x for x in (답줄 or []) if x]
    for 표 in 표지들:
        줄 = 답줄찾기(글, 표)
        if 줄:
            근거.update(답줄=("%s" % 표).strip(), 줄해시=줄해시(줄))
            break
    근거["답한이"] = 답한이(p, 근거.get("답줄"))
    return 근거, ""


사람칸선택 = {"해자": ("없음", "좁음", "넓음"), "사이클": ("예", "아니오")}

# ── 네 질문 답의 한 꼴 ──────────────────────────────────────────────────────
# 네 질문 모두 `판단모형.사람답.<키>` = {"답": <질문의 표지 「(가)」 · 선택지 글 · 내부 값 · Q2 는 「연 4%」 꼴 숫자도>, "근거": "_raw/사람답/<파일>", 덧칸}.
# 표지 · 글과 내부 값의 대응은 규칙표 `투자자.질문[].선택지` 한 곳이다. 옛 꼴(Q3 · Q4 내부 값, Q2 {답꼴, 사람값 · 띠})도 그대로 읽는다(뒤로 맞음).
_무응답말 = ("모름", "모르겠다", "모르겠음", "무응답")


def _말고름(t):
    return re.sub(r"[\s.·,()（）\[\]「」:：]", "", "%s" % (t or ""))


def 질문선택지(키):
    """규칙표 `투자자.질문` 의 그 키 질문 `선택지` 목록 [{"표", "글", "값"}]. 규칙표를 못 읽으면 []."""
    try:
        q = next((x for x in _판단모형().질문들() if x.get("키") == 키), None)
    except Exception:                                      # noqa: BLE001
        q = None
    return [x for x in ((q or {}).get("선택지") or []) if isinstance(x, dict)]


def _표지글(키, 표):
    """질문 `답꼴` 에서 그 표지 뒤 글(다음 표지 앞까지). 「(가) 거의 없다. 경쟁자가 곧 따라온다 (나) …」 의 (가) 몫."""
    try:
        q = next((x for x in _판단모형().질문들() if x.get("키") == 키), None)
    except Exception:                                      # noqa: BLE001
        q = None
    글 = "%s" % ((q or {}).get("답꼴") or "")
    m = re.search(re.escape(표) + r"\s*(.*?)(?=\([가-힣]\)|$)", 글)
    return m.group(1) if m else ""


def 답풀기(키, 답):
    """사람 답의 「답」 칸 하나를 내부 값으로. 받는 것만(앞뒤 일치는 받지 않는다):
    표지 하나(「(나)」 · 「나」 · 「나)」), 표지 뒤에 그 선택지 글이나 질문 답꼴의 그 표지 몫 글만 붙은 것, 선택지 글 · 답꼴 몫 글과 완전히 같은 것, 내부 값.
    모름 · 빈칸은 「모름」. 표지가 둘 이상이거나 다른 말이 붙으면(「그렇다고 보기 어렵다」) 받은 글 그대로 돌려 부르는 쪽이 선택지 밖으로 막는다."""
    if 답 is None or (isinstance(답, str) and not 답.strip()):
        return "모름"
    if not isinstance(답, str):
        return None
    t = 답.strip()
    if t in _무응답말:
        return "모름"
    선 = 질문선택지(키)
    if len(re.findall(r"\(\s*[가-힣]\s*\)", t)) > 1:
        return t                                            # 표지 둘 이상: 못 읽음
    k = _말고름(t)
    for x in 선:
        표 = _말고름(x.get("표"))
        글들 = {_말고름(x.get("글")), _말고름(_표지글(키, x.get("표") or ""))} - {""}
        if k == 표 or k in {표 + g for g in 글들} or k in 글들 or k == _말고름(x.get("값")):
            return x.get("값")
    return t                                                # 선택지 밖 글은 그대로 돌려 부르는 쪽이 「선택지 밖」 으로 막는다


def 매출성장답풀기(원):
    """Q2 답을 옛 꼴 dict(답꼴 · 사람값 · 띠)로 맞춘다. 이미 `답꼴` 이 있으면 그대로(옛 꼴). 돌려줌: (dict, 못 푼 까닭 · None).
    「답」 칸: JSON 숫자는 연 비율(0.04), 글은 「4%」 · 「연 4%」 · 「-2.5%」 처럼 % 를 붙인다, 선택지 표지 · 글(다섯 구간), 모름."""
    if not isinstance(원, dict) or 원.get("답꼴") is not None:
        return 원, None
    d = dict(원)
    a = 원.get("답")
    if isinstance(a, bool):
        return d, "답이 참거짓이다"
    if isinstance(a, (int, float)):
        d.update(답꼴="숫자", 사람값=float(a))
        return d, None
    m = re.fullmatch(r"\s*(?:연\s*(?:평균\s*)?)?([-+]?\d+(?:\.\d+)?)\s*%\s*", "%s" % (a or ""))
    if m:
        d.update(답꼴="숫자", 사람값=float(m.group(1)) / 100.0)
        return d, None
    v = 답풀기("매출성장", a)
    if v == "모름":
        d["답꼴"] = "무응답"
        return d, None
    if v and v in {x.get("값") for x in 질문선택지("매출성장")}:
        d.update(답꼴="띠", 띠=v)
        return d, None
    return d, "답 「%s」 을 읽지 못했다(선택지 표지 · 글이나 「연 4%%」 꼴 숫자)" % a


def 질문번호(키):
    """판단모형 사람답 칸 키(「해자」) → 질문 번호(「Q3」). 규칙표를 못 읽거나 없으면 None."""
    try:
        q = next((x for x in _판단모형().질문들() if x.get("키") == 키), None)
    except Exception:                                      # noqa: BLE001
        q = None
    return (q or {}).get("번호")


def 사람칸읽기(원, 회차, 키):
    """`판단모형.사람답.<키>` 칸 하나를 읽는 한 규칙(판단모형 · 기저율보정이 같이 쓴다).
    꼴은 {"답", "근거": "_raw/사람답/<파일>"}. 「답」 은 질문의 표지(「(나)」) · 선택지 글 · 내부 값 가운데 무엇이든 된다(`답풀기`).
    근거 없는 옛 문자열 꼴(「예」 따위)은 받지 않는다(사람 몫은 사람 답 파일로만).
    돌려줌: (답 · None, 사람근거 dict · None, 상태 「칸 없음」 · 「무응답」 · 「받음」, 경보 글 · None)."""
    if 원 is None:
        return None, None, "칸 없음", None
    답 = 원.get("답") if isinstance(원, dict) else 원
    근 = 원.get("근거") if isinstance(원, dict) else None
    if isinstance(원, dict):                              # 한 가지 답 꼴: 표지 「(나)」 · 선택지 글도 내부 값으로 읽는다
        답 = 답풀기(키, 답)
    if 답 in (None, "", "모름", "모르겠다"):
        return None, None, "무응답", None
    선택 = 사람칸선택.get(키) or ()
    if 답 not in 선택:
        return None, None, "무응답", "%s 답 「%s」 은 선택지(%s) 밖이다. 기본을 쓴다" % (키, 답, " · ".join(선택))
    if not 근:
        return None, None, "무응답", "%s 답에 사람 답 파일(근거 `_raw/사람답/…`)이 없다. 기본을 쓴다" % 키
    근거, 까닭 = 사람근거짓기(os.path.join(회차, "%s" % 근), 회차, [질문번호(키), 키]) if 회차 else (None, "회차 폴더를 모른다")
    if not 근거:
        return None, None, "못 받음", "%s 답을 받지 않았다: %s. 기본을 쓴다" % (키, 까닭)
    return 답, 근거, "받음", None


def 사람근거확인(근거, 회차):
    """기록된 사람근거를 지금 다시 잰다 → (참거짓, 까닭)."""
    if not isinstance(근거, dict) or not 근거.get("파일") or not 근거.get("해시"):
        return False, "%s(사람근거 없음 · 누가 칸의 글만으로는 사람 닫힘이 아니다)" % 근거실패머리
    if not 회차:
        return False, "%s(회차 폴더를 모른다)" % 근거실패머리
    p = os.path.abspath(os.path.join(회차, 근거["파일"]))
    폴더 = os.path.abspath(os.path.join(회차, 사람답폴더))
    if not p.startswith(폴더 + os.sep):
        return False, "%s(%s 가 %s/ 아래가 아니다)" % (근거실패머리, 근거["파일"], 사람답폴더)
    if not os.path.isfile(p):
        return False, "%s(%s 가 없다)" % (근거실패머리, 근거["파일"])
    꼴 = 사람답꼴(p)
    if 근거.get("답줄") and 근거.get("줄해시"):              # 그 판단의 답 줄만 견준다(다른 판단의 답 줄을 더해도 다시 열리지 않는다)
        줄 = 답줄찾기(io.open(p, encoding="utf-8").read(), 근거["답줄"])
        if 줄 is None:
            return False, "%s(%s 에 답 줄 「%s」 이 없다)" % (근거실패머리, 근거["파일"], 근거["답줄"])
        if 줄해시(줄) != 근거["줄해시"]:
            return False, "%s(%s 의 답 줄 「%s」 이 기록과 다르다)" % (근거실패머리, 근거["파일"], 근거["답줄"])
    elif 파일해시(p) != 근거["해시"]:
        return False, "%s(%s 의 해시가 기록과 다르다)" % (근거실패머리, 근거["파일"])
    if 꼴:
        return False, "%s(%s: %s)" % (근거실패머리, 근거["파일"], 꼴)
    if 대리인가(근거) or 답한이(p, 근거.get("답줄")) == 대리표지:     # 닫을 때 적은 표지를 지워도 AI 대리 답으로 남는다
        return True, "AI 대리 답 파일 %s" % 근거["파일"]
    return True, "사람 답 파일 %s" % 근거["파일"]


# ── 사실 출처 확인 ───────────────────────────────────────

_워크북칸 = {}


def _워크북(회차):
    """회차 워크북(짓기/ · 회차 바로 아래의 *.xlsx 가운데 가장 최근) → {시트 번호: 시트} · 없으면 {}."""
    if 회차 in _워크북칸:
        return _워크북칸[회차]
    후보 = sorted(glob.glob(os.path.join(회차, "짓기", "*.xlsx")) + glob.glob(os.path.join(회차, "*.xlsx")),
                key=lambda p: -os.path.getmtime(p))
    후보 = [p for p in 후보 if "스캐폴드" not in os.path.basename(p)]
    표 = {}
    if 후보:
        try:
            import openpyxl                                  # noqa: PLC0415
            wb = openpyxl.load_workbook(후보[0], read_only=True, data_only=False)
            for ws in wb.worksheets:
                m = re.match(r"^\s*(\d{1,2})", ws.title)
                if m:
                    표.setdefault(int(m.group(1)), ws)
        except Exception:                                    # noqa: BLE001
            표 = {}
    _워크북칸[회차] = 표
    return 표


def 출처확인(글, 회차):
    """사실 닫힘 글의 출처를 실제로 잰다 → (참거짓, 까닭). 확인할 출처가 하나도 없으면 거짓."""
    if not 회차 or not os.path.isdir(회차):
        return False, "회차 폴더를 몰라 출처를 확인하지 못했다"
    파일들 = [f for f in 파일말.findall(글) if not f.endswith(".py")]   # 도구 이름(.py)은 출처가 아니다
    칸들 = 칸말.findall(글)
    if not 파일들 and not 칸들:
        return False, "확인할 출처(회차 폴더의 파일 이름 · 「<n>번 <칸>」)가 없다"
    for f in 파일들:
        있음 = os.path.isfile(os.path.join(회차, f)) or bool(glob.glob(os.path.join(회차, "**", os.path.basename(f)), recursive=True))
        if not 있음:
            return False, "출처 파일 %s 가 회차 폴더에 없다" % f
    if 칸들:
        표 = _워크북(회차)
        if not 표:
            return False, "시트 칸을 확인할 워크북이 회차 폴더에 없다"
        for 번, 열, 행 in 칸들:
            ws = 표.get(int(번))
            if ws is None:
                return False, "워크북에 %s번 시트가 없다" % 번
            try:
                v = ws["%s%s" % (열, 행)].value
            except Exception:                                # noqa: BLE001
                v = None
            if v in (None, ""):
                return False, "워크북 %s번 %s%s 칸이 없거나 비었다" % (번, 열, 행)
    return True, ""


# ── 모형근거 ─────────────────────────────────────────────

모형근거실패머리 = "모형근거 확인 실패"
모드들 = ("회계사", "투자자")


def _판단모형():
    import importlib                                      # noqa: PLC0415
    return importlib.import_module("판단모형")


def 모형근거찾기(번호, 종류=None, 회차=None, 출처=None):
    """넘긴 몫 · 검토 의견 줄이 규칙 카드에 닿고 회차에 판단모형 장부가 있으면 {"규칙": 카드 번호} · 아니면 None.
    critical · 도구 결함 줄은 닿지 않는다(모형도 닫지 못한다)."""
    if not 회차 or 종류 in ("critical", "검사 못 돎", "15번 판정"):
        return None
    m = _판단모형()
    if not os.path.isfile(m.장부경로(회차)):
        return None
    try:
        표, _ = m.규칙표읽기()
    except (OSError, ValueError):
        return None
    카 = m.카드찾기(표, 번호, 종류, 출처)
    return {"규칙": 카["번호"]} if 카 else None


def 모형근거확인(근거, 회차):
    """돌려줌: (참거짓, 까닭, 권장 문구). 장부 · 해시 · 입력 · 결과를 지금 다시 잰다."""
    if not isinstance(근거, dict) or not 근거.get("규칙"):
        return False, "%s(모형근거 없음)" % 모형근거실패머리, None
    if not 회차:
        return False, "%s(회차 폴더를 모른다)" % 모형근거실패머리, None
    참, 까닭, 문구 = _판단모형().다시재기(회차, 근거["규칙"])
    return (True, 까닭, 문구) if 참 else (False, "%s(%s: %s)" % (모형근거실패머리, 근거["규칙"], 까닭), None)


# ── 판정 ────────────────────────────────────────────────

def 판정(글, 사람근거=None, 사람몫=False, 회차=None, 모형근거=None, 모드="회계사"):
    """닫는 글 하나에서 {"닫은쪽", "근거종류", "닫힘", "까닭", "근거실패"} 를 낸다(모형근거를 주면 「모형」 · 「모형근거실패」 가 붙는다).
    사람근거가 먼저다. 모형근거는 모드 「투자자」 에서만 닫는다. 「회계사」(기본)는 권장만 붙이고 아래 판정을 그대로 낸다."""
    if 모드 not in 모드들:
        raise ValueError("모드는 %s" % " · ".join(모드들))
    if 모형근거 is None:
        return _판정(글, 사람근거, 사람몫, 회차)
    if 사람근거 is not None:
        r = _판정(글, 사람근거, 사람몫, 회차)
        if r["닫힘"]:
            return r
    참, 까닭, 문구 = 모형근거확인(모형근거, 회차)
    모형 = {"규칙": 모형근거.get("규칙") if isinstance(모형근거, dict) else None, "확인": 참, "까닭": 까닭, "권장": 문구}
    if 모드 == "투자자":
        if 참:                                            # 권장만 · 보류 카드는 다시 셈이 맞아도 닫지 않는다(「ADDER 가 정하지 못한 것」)
            판 = _판단모형().투자자판정(회차, 모형["규칙"])
            if 판["갈래"] != "모형":
                return {"닫은쪽": "에이전트", "근거종류": "보고", "닫힘": False, "까닭": 판["까닭"], "근거실패": False,
                        "모형근거실패": False, "모형": dict(모형, 투자자=판["갈래"])}
            return {"닫은쪽": "모형", "근거종류": "규칙", "닫힘": True, "까닭": 까닭, "근거실패": False,
                    "모형근거실패": False, "모형": 모형}
        return {"닫은쪽": "에이전트", "근거종류": "보고", "닫힘": False, "까닭": 까닭, "근거실패": False,
                "모형근거실패": True, "모형": 모형}
    r = _판정(글, 사람근거, 사람몫, 회차)
    r["모형"] = 모형
    r["모형근거실패"] = not 참
    return r


def _판정(글, 사람근거=None, 사람몫=False, 회차=None):
    """닫는 글 하나 → {"닫은쪽", "근거종류", "닫힘", "까닭", "근거실패"}."""
    글 = ("%s" % (글 or "")).strip()
    if 사람근거 is not None:
        참, 까닭 = 사람근거확인(사람근거, 회차)
        if 참:
            return {"닫은쪽": "사람", "근거종류": "AI 대리 답" if 까닭.startswith("AI 대리") else "사람답", "닫힘": True,
                    "까닭": 까닭, "근거실패": False}
        return {"닫은쪽": "에이전트", "근거종류": "보고", "닫힘": False, "까닭": 까닭, "근거실패": True}
    if 사람몫:
        return {"닫은쪽": "에이전트", "근거종류": "보고", "닫힘": False, "근거실패": False,
                "까닭": "사람 몫은 에이전트가 닫지 못한다(사람 답 파일로만 닫는다)"}
    m = 보고말.search(글)
    if m:
        return {"닫은쪽": "에이전트", "근거종류": "보고", "닫힘": False, "근거실패": False,
                "까닭": "에이전트가 보고 · 판단 대기로 적었다(「%s」)" % m.group(0)}
    if 사실딱지.search(글):
        참, 까닭 = 출처확인(글, 회차)
        if 참:
            return {"닫은쪽": "에이전트", "근거종류": "사실", "닫힘": True, "까닭": "원문 · 도구로 확정한 사실(출처 확인)", "근거실패": False}
        return {"닫은쪽": "에이전트", "근거종류": "보고", "닫힘": False, "까닭": "사실 딱지의 출처 확인 실패(%s)" % 까닭, "근거실패": False}
    return {"닫은쪽": "에이전트", "근거종류": "설명", "닫힘": True, "까닭": "모형 구조 설명", "근거실패": False}


def 사람근거주장(원):
    """닫힘 기록(검토의견 한 건 · 멈춤 답 · 성격확정 · 본선넘김 닫힘 · 장부 줄)에서 사람 닫힘을 주장하는 근거를 꺼낸다.
    `사람근거` 가 있으면 그것, 누가 칸만 「사람」 · 「사용자」 · 「회계사」면 {}(주장은 있으나 근거 없음 · 확인 실패), 둘 다 없으면 None."""
    if not isinstance(원, dict):
        return None
    if 원.get("사람근거") is not None:
        return 원["사람근거"]
    누가 = ("%s" % (원.get("누가") or 원.get("사유쪽") or "")).strip()
    if re.match(r"^(사람|사용자|회계사)", 누가) and not re.search(r"아님|아니|없음|백테스트|대신|대행", 누가):
        return {}
    return None


def 회차곳(가정경로):
    return os.path.dirname(os.path.abspath(가정경로)) if 가정경로 else None


def 보고됨글(번호, 판):
    """자체검사 경보 줄 끝에 붙이는 표지. 레터 게이트 ⑤ · 넘긴몫 이 이 표지로 센다."""
    return "  %s · %s: 검토의견.%s 을 %s. 사람 답(`python 스크립트/넘긴몫.py 가정.json --사유 %s \"<답>\" --사람 --근거 _raw/사람답/<파일>`)이나 " \
           "[원문 · 사실 종류] 사실 근거(확인되는 출처)로 닫는다]" % (보고됨표지, 판.get("닫은쪽"), 번호, 판.get("까닭"), 번호)
