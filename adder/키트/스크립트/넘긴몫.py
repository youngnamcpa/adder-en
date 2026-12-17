# -*- coding: utf-8 -*-
"""넘긴몫 — 판정을 다른 자리(15번 워크북 · 사람 · 검증 갈래)로 넘긴 몫을 한 장부에 모은다.

넘긴 몫이 흩어져 있으면 막는 길에 닿지 않는다 — 자체검사의 「→ 15번 … 가 판정」 줄은 목록(rc 무영향)이고, 거친 바퀴의 문항 · 범위 문항이
답을 받았는지, V1~V4 의 「사람이 볼 것」이 닫혔는지, 기본값으로 둔 판단이 사람 확인을 받았는지 읽는 기계가 없었다.
이 장부가 그 정본이고 **레터 게이트 ⑤ 와 8단계 「넘기기 전 점검」이 미결 0(또는 사유 적힘)을 요구한다.**

    python 스크립트/넘긴몫.py 가정.json                      # _raw/넘긴몫.json 을 (다시) 쓰고 요약을 찍는다 — 미결이 있으면 rc 1
    python 스크립트/넘긴몫.py 가정.json --사유 <키> "<사유>"   # 그 줄을 사유와 함께 닫는다(사람이 적는다 — 다시 써도 사유는 남는다)
    python 스크립트/넘긴몫.py 가정.json --보기                # 쓰지 않고 보기만

모으는 것(있는 것만 — 회사 · 업종 이름은 어디에도 없다)
  15번      자체검사의 「→ 15번 X-n 가 판정」 줄 — 워크북 마감 기록(「마감」이고 그 번호가 미완목록에 없음)이 있으면 닫힘, 없으면 미결.
            그 번호가 마감 기록의 사람대기목록에 있으면 아래 「15번 사람 판단 대기」 줄이 센다(두 번 세지 않는다)
  15번 대기  워크북 마감 기록의 사람대기목록. 15번 검토사항 가운데 의견이 보고 · 판단 대기인 것(사람 몫 줄 「15번 사람 판단 대기」).
            같은 번호를 묻는 다른 사람 몫 줄(V1~V4 사람이 볼 것 …)이 아직 미결이면 그 줄이 센다. 그 줄이 닫혔는데 15번 의견이 그대로면
            이 줄이 남는다(마감을 다시 돌려 의견이 요건을 채우면 사라진다). 에이전트 사유로 닫히지 않는다.
            투자자 모드의 마감은 의견이 모자란 검토사항을 모두 이 목록에 적는다(까닭 「투자자 모드」). 갈래는 검토 의견과 같이 가른다
  검토      자체검사의 검토 경보(「검토 R-n — `검토의견.R-n` 로 닫는다」) — 닫히지 않은 것
  멈춤      `_raw/멈춤기록.json` 의 마지막 멈춤 문항(값 문항 · 범위 문항) — 같은 대상 · 노드의 답(`답[]`)이 멈춤 시각 뒤에 없으면 미결
  지도      동인진단이 돈 회차인데 동인 지도가 없음 · 원가 노드의 성격확정(사람)이 없음
  기본값    가정의 근거 칸(근거 · 원천근거 · WACC근거)에 「[기본값]」 · 「[판단] 기본값」 딱지 — 사람 답 대신 둔 기본값(사람 확인 대기).
            `[기본값]` 은 정식 출처 딱지다(가정_스키마 「출처 딱지」) — 답이 없어 규칙의 기본으로 둔 칸은 근거 첫 칸을 `[기본값]` 으로 시작한다
  기본값 의심  판단 칸(동인 지도 · 거친 바퀴의 판단칸) · 멈춤 문항 대상인데 근거 첫 칸이 `[판단]` 이고 멈춤기록에 그 대상의 답이 없는 칸 —
            사람 답 없이 기본값을 두고 `[판단]` 으로 적었을 수 있다(`기본값의심` — 자체검사 ⑯ 도 같은 함수로 목록을 낸다)
  검증      `_raw/검증_V1~V4.md` 의 「사람이 볼 것」 절의 항목
  critical  `_raw/모순장부.json` 의 critical 가운데 해소 · 승격이 없는 것
닫는 법 — 원인을 고치고 다시 돌리거나(그 줄이 사라진다), 고치지 않을 까닭이 있으면 `--사유` 로 적는다.
닫은 쪽(`닫힘판정.py`): 줄마다 「닫은쪽」(사람 · 에이전트 · 도구)과 「근거종류」를 남긴다.
  사람 닫힘은 사람근거(회차 `_raw/사람답/` 의 사람 답 파일 · 해시)로만 서고 읽을 때마다 다시 잰다. 어긋나면 보고됨과 「사람근거 확인 실패」 경보.
  `--사유 <키> "<답>" --사람 --근거 _raw/사람답/<파일>` 이 사람근거를 남긴다. 키가 R-n 이면 가정 `검토의견.R-n` 에 적는다.
  `--사람` 은 이 대화에서 사람이 직접 답하거나 위임한 것을 옮길 때만 쓴다. 무인 · 과거 시점 회차에서는 쓰지 않는다.
  사람 몫(사람이 볼 것 · critical · 멈춤 · 범위 문항 · 기본값 · 성격 확정)은 에이전트 사유로 닫히지 않는다(보고됨).
투자자 모드(가정 `메타.모드` = 투자자): 네 질문 줄(키 Q1~Q4)을 더하고 판단 줄마다 갈래를 붙인다(`판단모형.갈래찾기 · 투자자판정`).
  상태: 모형 닫힘(닫은쪽 모형) · 정하지못함(미결 아님 · 레터에 싣는다) · 질문대기(그 질문 줄이 센다) · 미결(멈춤 · 확인 실패 · 사람 값 = 막음).
  카드 없는 넘긴 줄(검토 의견 · 워크북 15번 검토사항 · 멈춤 문항 · 범위 문항 · 사람이 볼 것 · 기본값 · 성격 확정)은 막지 않는다
  (개인투자자는 검토 의견을 쓰거나 이 줄을 닫을 수 없다). 정하지못함으로 두고 레터 「평가의 한계」 에 건수, 부록 E 에 목록을 싣는다.
  회계사 모드는 그대로 막는다(사람 답으로 닫는다).
  모순 장부 critical 가운데 사람이 주석으로 가를 배분 판단(`모순장부.투자자한계`)도 같은 길로 막지 않고 「평가의 한계」 · 부록 E 에 싣는다.
  자체검사 오류 가운데 사람 처분 오류(`자체검사.사람처분오류` — 조사 재료의 처분 · 원문 확인)도 같은 길이다(`정하지못함목록` 이 싣고
  게이트 ⑤ 가 오류 셈에서 뺀다). 이 둘은 「평가의 한계」 에 건수 말고 한 줄씩(무엇을 값에 넣지 않았나 · 기울 방향) 싣는다.
  네 질문은 `--사유 Q<n> "<답>" --사람 --근거 _raw/사람답/<파일>` 와 가정 `판단모형.사람답.<키>.근거` 가 같은 파일일 때만 닫힌다.
  투자자 모드에서 이 명령은 그 답과 근거 파일을 가정 `판단모형.사람답.<키>` 에 먼저 적고 줄을 닫는다(칸을 손으로 적지 않는다).
  「<답>」 이 질문의 답(표지 · 선택지 글 · 모름, Q2 는 「연 4%」 꼴)으로 읽힐 때만 칸을 쓰고, 아니면 칸을 그대로 둔다.
  칸의 옛 답과 같은 답이면 옛 덧칸을 두고, 다른 답이면 덧칸을 새로 쓴다(옛 꼴 답꼴 · 사람값 · 띠는 지운다).
  덧칸(Q1 합칠 · 나눌, Q2 까닭 · 한줄)은 `--덧 '<JSON 객체>'` 로 함께 적는다.
종료 코드 — 0 미결 0 · 1 미결 있음(보고됨 포함) · 2 입력 오류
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
import 닫힘판정 as _닫                                # noqa: E402

파일이름 = "넘긴몫.json"
기본값딱지 = re.compile(r"\[기본값\]|\[Default\]|\[판단\]\s*기본값|\[Judgment\]\s*default", re.I)
_15번 = re.compile(r"→\s*((?:15번\s+[ICR]-\d+\S*\s*(?:·\s*)?)+)\s*가 판정")
_번호들 = re.compile(r"([ICR]-\d+)")
_검토 = re.compile(r"\(검토 (R-\d+)")
_검토의견번호 = re.compile(r"검토의견\.(R-\d+)")
# 사람 몫. 에이전트는 어떤 딱지 · 글로도 닫지 못한다. 사람 답 파일(_raw/사람답/)의 사람근거로만 닫는다
십오번대기종류 = "15번 사람 판단 대기"
사람몫종류 = ("사람이 볼 것", "critical", "멈춤 문항", "범위 문항", "기본값 확인 대기", "기본값 의심", "성격 확정 대기", 십오번대기종류,
         "투자자 질문")
_보고됨검토의견 = re.compile(r"\[보고됨\(미결\)[^\n]*?검토의견\.(R-\d+)")


def _읽기(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _키(*조각):
    return hashlib.md5("|".join("%s" % x for x in 조각).encode("utf-8")).hexdigest()[:10]


def _첫줄(글):
    # 자른 뒤에도 끝 공백을 걷는다. 두 번 걸러도 같아야 한다(레터와 게이트가 첫 줄로 같은 줄인지 가린다 · 240자 자리에서 띄어쓰기로 끊기면 한쪽만 공백이 남았다)
    return re.sub(r"\*\*", "", ("%s" % 글).strip().split("\n")[0]).strip()[:240].rstrip()


def 마감기록(회차, 가정=None):
    """워크북 마감 기록을 (기록, 경로)로 낸다. 레터 게이트 ⑥ 과 같은 `실행기록.마감받기` 로 고른다.
    실행 기록(입력 가정 해시 = 지금 가정 · 결과 파일 해시 = 기록)이 확인되는 것만 받는다. 파일 수정 시각으로 가장 새 것을 고르지 않는다
    (더 새 가짜 `*마감*.json` 하나로 사람대기목록이 지워지던 틈). 회차 바로 아래 · _raw · 한 단계 아래 폴더(`짓기/` 따위)를 본다"""
    import 실행기록 as _기                                  # noqa: PLC0415
    d, p, _걸림 = _기.마감받기(회차, 가정)
    return d, p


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
    """판단 칸(동인 지도 노드의 판단칸 · 거친 바퀴의 판단칸) · 멈춤 문항 대상(거친 바퀴 표의 문항)인데 근거 첫 칸이 `[판단]` 이고
    (「기본값」 낱말 없음) 멈춤기록에 그 대상의 답이 없으면 「기본값 의심」 → [(번호, 근거 첫 칸, 출처)]. 본선이 답 없이 기본값을 두고 `[판단]` 으로
    적으면 기본값 딱지 장부가 0 건이 되던 틈(대행의 딱지에만 기대던 틈)을 메운다. 숫자 번호(가정 칸)만 본다 — 구조 선택 칸은 근거 칸이 없다."""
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
        if (첫.startswith("[판단]") or 첫.lower().startswith("[judgment]")) and not 기본값딱지.search(첫) and 번 not in 답:
            낸.append((번, 첫, 대상[번]))
    return 낸


def _자체검사(가정, 가정경로):
    import 자체검사 as _자                                 # noqa: PLC0415
    return _자.검사결과(가정, 복사=True, 가정경로=가정경로)


def 보고번호(경보들):
    """자체검사 경보 줄(글)들 가운데 보고됨(미결) 표지가 붙은 줄의 검토의견 번호 집합. 레터 게이트 ⑤ 가 센 결과에서 뽑아 넘긴다."""
    낸 = set()
    for x in 경보들 or []:
        낸 |= set(_보고됨검토의견.findall("%s" % x))
    return 낸


def _판모():
    import 판단모형 as _m                                  # noqa: PLC0415
    return _m


def 모으기(가정, 가정경로, 원천폴더=None, 자체검사포함=True, 자체검사보고=None, 마감=None, 모드=None):
    """→ [{"키", "출처", "종류", "글", "번호", "상태"("미결" · "닫힘"), "닫힘까닭"}].
    줄이 판단모형 규칙 카드에 닿고 회차에 판단모형 장부가 있으면 「모형」(다시 잰 확인 · 권장 문구)을 붙인다. 모드 「회계사」(기본)는
    상태를 바꾸지 않는다(사람 몫은 사람 답으로만 닫는다). 모드는 안 주면 가정 `메타.모드`(없으면 회계사).
    「투자자」 는 판단 줄(사람 몫 · 검토 의견)마다 `판단모형.갈래찾기 · 투자자판정` 으로 갈래를 붙이고 네 질문 줄(Q1~Q4)을 더한다.
    상태는 `사유잇기` 끝의 `투자자마무리` 가 정한다(모형 닫힘 · 정하지못함 · 질문대기 · 막음).
    `자체검사포함=False` 면 자체검사 몫(15번 판정 · 검토 경보)을 빼고 모은다 — 레터 게이트는 그 둘을 ⑤(자체검사 결과 파일 · 검토 의견)와
    ⑥(워크북 마감)에서 이미 보므로 같은 것을 다시 돌려 세지 않는다.
    `마감` = (기록, 경로) 를 주면 그 마감 기록을 쓴다(게이트 ⑥ 이 확인한 것과 같은 결과). 비우면 `마감기록` 으로 고른다."""
    회차 = os.path.dirname(os.path.abspath(가정경로))
    폴더 = 원천폴더 or os.path.join(회차, "_raw")
    줄 = []
    if 모드 is None:
        모드 = _판모().모드읽기(가정)
    투표 = _판모().규칙표읽기()[0] if 모드 == "투자자" else None

    def 넣기(출처, 종류, 글, 번호=None, 닫힘=None, 닫은쪽=None, 근거종류=None, 보고됨=False, 판=None):
        if 판 is not None:                                  # 닫힘판정 결과로 상태를 정한다(사람근거 · 사람 몫)
            닫은쪽, 근거종류, 보고됨 = 판["닫은쪽"], 판["근거종류"], not 판["닫힘"]
        상태 = "보고됨" if 보고됨 else ("닫힘" if 닫힘 else "미결")
        줄.append({"키": _키(출처, 종류, 번호, _첫줄(글)[:80]), "출처": 출처, "종류": 종류, "번호": 번호, "글": _첫줄(글),
                  "상태": 상태, "닫힘까닭": 닫힘, "닫은쪽": 닫은쪽 if (닫힘 or 보고됨) else None,
                  "근거종류": 근거종류 if (닫힘 or 보고됨) else None,
                  "판정까닭": (판 or {}).get("까닭") if (닫힘 or 보고됨) else None,
                  "근거실패": bool((판 or {}).get("근거실패"))})
        모 = _닫.모형근거찾기(번호, 종류, 회차, 출처) if 번호 else None
        if 모:                                              # 판단모형 카드에 닿는 줄. 글이 아니라 장부를 다시 재서 권장을 붙인다
            판2 = _닫.판정(글, None, 사람몫=종류 in 사람몫종류, 회차=회차, 모형근거=모, 모드="회계사")
            x = 줄[-1]
            x["모형"] = 판2.get("모형")
            x["모형근거실패"] = bool(판2.get("모형근거실패"))
        if 투표 is not None and (종류 in 사람몫종류 or 종류 == "검토 의견"):   # 투자자 모드: 어디로 가나(네 질문 · 카드 · 카드 없음)
            if 종류 == "critical" and 번호 in _모순한계():           # 사람이 주석으로 가를 배분 판단: 막지 않고 「평가의 한계」(검토 의견과 같은 길)
                줄[-1]["투자자"] = {"갈래": 한계갈래, "규칙": None, "이름": None, "권장": None, "가는곳": None, "어떻게": "모순장부.투자자한계",
                                 "까닭": "주석을 읽고 사람이 가를 배분 판단이다. 투자자 모드는 막지 않고 「평가의 한계」 에 싣는다"}
                return
            가, 어떻게 = _판모().갈래찾기(투표, 번호, 종류, 출처, 글)
            판3 = _판모().투자자판정(회차, 가, 투표)
            줄[-1]["투자자"] = dict(판3, 가는곳=가, 어떻게=어떻게)

    # ── 자체검사 — 15번으로 넘긴 줄 · 닫히지 않은 검토 경보
    마, 마곳 = 마감 if 마감 is not None else 마감기록(회차, 가정)
    미완 = {("%s" % (x.get("번호") or "")) for x in ((마 or {}).get("미완목록") or []) if isinstance(x, dict)}
    결 = None
    try:
        if 자체검사포함:
            결 = _자체검사(가정, 가정경로)
    except Exception as e:                                  # noqa: BLE001
        넣기("자체검사", "검사 못 돎", "자체검사를 돌리지 못했다 — %s: %s" % (type(e).__name__, e))
    대기 = [x for x in ((마 or {}).get("사람대기목록") or []) if isinstance(x, dict) and x.get("번호")]
    대기번호 = {"%s" % x["번호"] for x in 대기}
    for 검 in ((결 or {}).get("검사") or []):
        기호 = 검.get("기호") or ""
        for x in 검.get("목록") or []:
            m = _15번.search("%s" % x)
            if not m:
                continue
            번호들 = _번호들.findall(m.group(1))
            닫 = None
            if isinstance(마, dict) and set(번호들) <= 대기번호:
                닫 = "15번 %s 은 사람 판단 대기 줄이 센다(워크북 마감 %s)" % (" · ".join(번호들), os.path.basename(마곳))
            elif isinstance(마, dict) and 마.get("판정") == "마감" and not (set(번호들) & (미완 | 대기번호)):
                닫 = "워크북 마감(%s) — 15번 %s 통과" % (os.path.basename(마곳), " · ".join(번호들))
            넣기("자체검사 %s" % 기호, "15번 판정", x, " · ".join(번호들), 닫, "도구", "사실")
        for x in 검.get("경보") or []:
            if _닫.보고됨표지 in ("%s" % x):                # 에이전트가 보고 · 판단 대기로 적은 검토 의견이 닫지 못한 경보
                m = _검토의견번호.search("%s" % x[("%s" % x).find(_닫.보고됨표지):])
                넣기("자체검사 %s" % 기호, "검토 의견", "%s" % x, m.group(1) if m else None,
                    "검토의견(보고 · 판단 대기)", "에이전트", "보고", 보고됨=True)
                continue
            m = _검토.search("%s" % x)
            if m:
                넣기("자체검사 %s" % 기호, "검토 의견", x, m.group(1))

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
                판 = _닫.판정(a.get("답"), _닫.사람근거주장(a), 사람몫=True, 회차=회차) if a else None
                넣기("멈춤기록", 종류, "%s — %s" % (문.get("이름") or 문.get("대상"), (문.get("뼈대") or {}).get("원인") or ""),
                    "+".join("%s" % y for y in (문.get("대상") or [])) if isinstance(문.get("대상"), list) else None,
                    ("답(%s · 누가 %s) — %s" % (a.get("시각"), a.get("누가") or "적지 않음", ("%s" % a.get("답"))[:60])) if a else None,
                    판=판)

    # ── 동인 지도
    지도 = _읽기(os.path.join(폴더, "동인지도.json"))
    진단 = _읽기(os.path.join(폴더, "동인진단.json"))
    if 지도 is None and isinstance(진단, dict):
        넣기("동인 지도", "지도 없음", "동인진단이 돈 회차인데 동인 지도(_raw/동인지도.json)가 없다 — `동인지도짓기.py` 로 v0 를 짓는다")
    elif isinstance(지도, dict):
        for x in 지도.get("노드") or []:
            if isinstance(x, dict) and ("%s" % x.get("노드", "")).startswith("원가줄") and x.get("선택") != "해당 없음":
                확 = x.get("성격확정") if isinstance(x.get("성격확정"), dict) else {}
                판 = _닫.판정(None, _닫.사람근거주장(확), 사람몫=True, 회차=회차) if 확 else None
                넣기("동인 지도", "성격 확정 대기", "%s — 성격(변동 · 고정 · 준변동) 판정을 사람이 확정하지 않았다" % x.get("노드"),
                    x.get("노드"), ("%s(%s)" % (확.get("방식"), 확.get("시각"))) if 확 else None, 판=판)

    # ── 기본값 딱지 — 사람 답 대신 둔 기본값
    for 블록 in ("근거", "원천근거", "WACC근거"):
        for 번, v in ((가정.get(블록) or {}).items() if isinstance(가정.get(블록), dict) else ()):
            글 = json.dumps(v, ensure_ascii=False)
            if 기본값딱지.search(글):
                넣기("가정 %s" % 블록, "기본값 확인 대기", "%s.%s — 사람 답 대신 기본값을 두었다: %s" % (블록, 번, 글[:120]), "%s" % 번)

    # ── 기본값 의심 — 판단 칸 · 문항 대상인데 근거가 [판단] 이고 답이 없다(자체검사 몫이 아니다: 게이트 ⑤ 도 센다)
    for 번, 첫, 출 in 기본값의심(가정, 가정경로, 원천폴더):
        넣기("가정 근거", "기본값 의심", "근거.%s — %s인데 근거가 [판단] 이고 멈춤 답이 없다(사람 답 없이 둔 값이면 근거 첫 칸을 [기본값] 으로): %s"
            % (번, 출, 첫[:80]), 번)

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

    # ── 모순 장부 critical
    장 = _읽기(os.path.join(폴더, "모순장부.json"))
    if isinstance(장, dict):
        for x in 장.get("항목") or []:
            # 장부의 등급 칸은 「중요도」다(옛 「등급」 도 읽는다). 글은 독자 문장(없으면 충돌)
            if isinstance(x, dict) and ("%s" % (x.get("중요도") or x.get("등급") or "")).lower() == "critical" \
                    and x.get("상태") != "해소" and not ("%s" % (x.get("승격") or "")).strip():
                번 = x.get("ID") or x.get("id") or "?"
                넣기("모순 장부", "critical", x.get("독자") or "%s — %s" % (번, x.get("충돌") or x.get("내용") or x.get("요약") or ""), 번)

    # ── 15번 사람 판단 대기. 워크북 마감이 미완에서 뺀 검토사항(사람 몫). 같은 항목을 이미 세는 줄이 있으면 그 줄에 맡긴다
    if 대기:
        이미 = {x["번호"] for x in 줄 if x["종류"] == "검토 의견" and x.get("번호")}   # 자체검사 경보가 같은 번호를 보고됨으로 이미 셌다
        if 결 is None and 자체검사보고:                    # 자체검사를 여기서 돌리지 않은 셈(게이트 ⑤). ⑤ 가 실제로 센 보고됨 번호만 받는다(파일을 따로 읽지 않는다)
            이미 |= {"%s" % y for y in 자체검사보고}
        원의견 = 가정.get("검토의견") if isinstance(가정.get("검토의견"), dict) else {}
        for x in 대기:
            번 = "%s" % x["번호"]
            if 번 in 이미:
                continue
            원 = 원의견.get(번)
            글 = (원.get("의견") if isinstance(원, dict) else 원) or ""
            판 = _닫.판정(글, _닫.사람근거주장(원), 사람몫=True, 회차=회차)
            넣기("워크북 마감 15번", 십오번대기종류, "15번 %s %s: %s" % (번, x.get("이름") or "", x.get("글") or ""), 번,
                "검토의견.%s(사람근거)" % 번 if 판["닫힘"] else None, 판=판)
            줄[-1]["맡김"] = [k for k in (x.get("넘긴몫키") or []) if k]

    # ── 투자자 모드의 네 질문(Q1~Q4). `--사유 Q<n> "<답>" --사람 --근거 _raw/사람답/<파일>` 과 가정 `판단모형.사람답.<키>` 가 같은 파일일 때 닫힌다
    if 투표 is not None:
        사답 = ((가정.get("판단모형") or {}).get("사람답") or {}) if isinstance(가정.get("판단모형"), dict) else {}
        for q in _판모().질문들(투표):
            원 = 사답.get(q["키"]) if isinstance(사답, dict) else None
            근 = (원.get("근거") if isinstance(원, dict) else None)
            줄.append({"키": q["번호"], "출처": "투자자 질문", "종류": 투자자질문종류, "번호": q["번호"],
                      "글": "%s %s: %s" % (q["번호"], q["이름"], q["질문"]), "상태": "미결", "닫힘까닭": None, "닫은쪽": None,
                      "근거종류": None, "판정까닭": None, "근거실패": False,
                      "투자자질문": {"키": q["키"], "칸": q["가는칸"], "근거": 근, "답": (원.get("답") if isinstance(원, dict) else 원)}})
    return 줄


투자자질문종류 = "투자자 질문"
막는갈래 = ("멈춤", "카드 없음", "확인 실패", "사람 값")
한계갈래 = "카드 없음"                 # 넘긴 줄이 이 갈래면 투자자 모드에서 막지 않고 레터 「평가의 한계」 에 싣는다
# 투자자 갈래를 받는 넘긴 줄 전부: 자체검사 검토 경보 · 사람 몫 줄(멈춤 · 범위 문항 · 사람이 볼 것 · 기본값 · 성격 확정 · 워크북 15번 검토사항) ·
# 모순 장부 배분 판단(critical 은 투자자한계만 카드 없음 갈래. 나머지는 J32 멈춤이라 그대로 막는다)
# 자체검사 오류 가운데 사람 처분 오류(`자체검사.사람처분오류` — 조사 재료의 처분 · 원문 확인)도 투자자 모드에서 같은 길로 「평가의 한계」 에 싣는다
처분종류 = "사람 처분 오류"
# 「평가의 한계」 에 건수만이 아니라 한 줄씩(무엇을 값에 넣지 않았나 · 기울 방향) 싣는 종류: 사람 처분 오류 · 모순 장부 배분 판단(`모순장부.투자자한계`)
한계본문종류 = (처분종류, "critical")
한계종류 = ("검토 의견", 처분종류) + tuple(x for x in 사람몫종류 if x != "투자자 질문")


def _모순한계():
    import 모순장부 as _모                                 # noqa: PLC0415
    return tuple(getattr(_모, "투자자한계", ()))


def 한계인가(갈래, 종류="검토 의견"):
    """투자자 모드에서 막지 않고 「평가의 한계」 에 싣는 줄인가: 카드 없는 넘긴 줄 전부(`한계종류` · 자체검사 검토 경보 · 사람 몫 줄 ·
    워크북 15번 검토사항), 모순 장부 critical 가운데 배분 판단(`모순장부.투자자한계`. 넣을 때 카드 없음 갈래를 받는다. 나머지 critical 은 J32 멈춤)."""
    return 갈래 == 한계갈래 and 종류 in 한계종류


def 막는가(갈래, 종류="검토 의견"):
    """투자자 모드에서 이 갈래 · 종류의 줄이 막는가. 멈춤 · 확인 실패 · 사람 값과, `한계종류` 가 아닌 줄의 카드 없음."""
    return 갈래 in 막는갈래 and not 한계인가(갈래, 종류)


def 투자자마무리(줄, 회차=None):
    """투자자 모드 줄의 상태를 정한다(사유잇기 끝에서 부른다 · 다시 불러도 같다).
    네 질문 줄: 사람 사유(사람근거)로 닫혔고 가정 `판단모형.사람답.<키>.근거` 가 그 사람 답 파일과 같아야 닫힘. 아니면 보고됨 · 미결.
    판단 줄: 이미 닫힌 줄은 그대로. 갈래 모형이면 닫힘(닫은쪽 모형) · 정하지 못함이면 「정하지못함」(미결 아님 · 레터에 싣는다) ·
    Q<n> 이면 그 질문이 닫혔을 때 닫힘 · 아니면 「질문대기」(그 질문 줄이 센다) · 카드 없음(`한계인가`)이면 「정하지못함」 ·
    멈춤 · 확인 실패 · 사람 값이면 미결 그대로(막음)."""
    질문닫힘, 질문대리 = {}, {}
    for x in 줄:
        q = x.get("투자자질문")
        if not q:
            continue
        근 = x.get("사람근거") or {}
        if x["상태"] == "사유로닫힘" and x.get("닫은쪽") == "사람":
            파 = ("%s" % (근.get("파일") or "")).replace("\\", "/")
            if not q.get("근거"):
                x.update(상태="보고됨", 판정까닭="사람 사유는 섰으나 가정 %s 칸이 없다(답을 가정에 옮긴다)" % q["칸"])
            elif os.path.normpath(파) != os.path.normpath("%s" % q["근거"]):
                x.update(상태="보고됨", 판정까닭="가정 %s.근거(%s)가 사람 사유의 답 파일(%s)과 다르다" % (q["칸"], q["근거"], 파))
        질문닫힘[x["키"]] = x["상태"] in ("닫힘", "사유로닫힘")
        질문대리[x["키"]] = x.get("근거종류") == "AI 대리 답"
    for x in 줄:
        t = x.get("투자자")
        if not t or x.get("투자자질문"):
            continue
        t["막음"] = False
        if x["상태"] in ("닫힘", "사유로닫힘"):
            continue
        g = t.get("갈래")
        if g == "모형":
            x.update(상태="닫힘", 닫힘까닭="모형 닫힘(%s)" % t["규칙"], 닫은쪽="모형", 근거종류="규칙", 판정까닭=t.get("까닭"))
        elif g == "정하지 못함" or 한계인가(g, x["종류"]):
            x.update(상태="정하지못함", 닫힘까닭=None, 판정까닭=t.get("까닭"))
        elif g in _판모().질문번호:
            if 질문닫힘.get(g):
                x.update(상태="닫힘", 닫힘까닭="%s 답으로 닫힘%s" % (g, "(AI 대리 답)" if 질문대리.get(g) else ""), 닫은쪽="사람",
                         근거종류="투자자 질문(AI 대리 답)" if 질문대리.get(g) else "투자자 질문", 판정까닭=t.get("까닭"))
            else:
                x.update(상태="질문대기", 판정까닭="%s 로 묻는다(그 질문 줄이 센다)" % g)
        else:
            t["막음"] = True
    return 줄


def 투자자요약(줄):
    """투자자 모드 셈. 없으면 None. 갈래별은 판단 줄 전부(이미 사람이 닫은 줄 포함 · 「투자자 모드라면 어디로 가나」), 막음은 아직 열린 줄."""
    질문 = [x for x in 줄 if x.get("투자자질문")]
    판단 = [x for x in 줄 if x.get("투자자") and not x.get("투자자질문")]
    if not 질문 and not 판단:
        return None
    갈래별, 막음별 = {}, {}
    for x in 판단:
        g = x["투자자"].get("갈래")
        갈래별[g] = 갈래별.get(g, 0) + 1
        if 미결인가(x) and x["투자자"].get("막음"):
            막음별[g] = 막음별.get(g, 0) + 1
    return {"질문": {x["키"]: x["상태"] for x in 질문}, "질문미결": sum(1 for x in 질문 if 미결인가(x)),
            "갈래별": 갈래별, "막음별": 막음별, "막음": sum(막음별.values()),
            "정하지못함": sum(1 for x in 판단 if x["상태"] == "정하지못함"),
            "모형닫힘": sum(1 for x in 판단 if x["상태"] == "닫힘" and x.get("닫은쪽") == "모형")}


_정못칸 = {}


def 정하지못함목록(가정, 가정경로):
    """투자자 모드에서 「ADDER 가 정하지 못한 것」 으로 레터에 실을 줄: 넘긴 몫의 정하지못함 줄과 자체검사 경보 가운데 정하지 못함 갈래,
    그리고 막지 않는 카드 없는 넘긴 줄(`한계인가`) · 자체검사 사람 처분 오류(`처분줄로` — 카드 없음 갈래). 갈래가 카드 없음인 줄은 「평가의 한계」 가 건수를 적고 부록 E 「닫지 못한 검토 의견과 판단」 표에,
    나머지는 부록 E 「ADDER 가 정하지 못한 것」 에 싣는다.
    판단모형 장부가 없어도 낸다. 레터(장부 키 「정못:<id>」)와 레터 게이트 ⑤(실렸는지 대조)가 같은 함수를 부른다. 회계사 모드면 빈 목록.
    돌려줌: [{"id", "종류", "출처", "규칙", "이름", "글", "갈래"}]."""
    m = _판모()
    if m.모드읽기(가정) != "투자자":
        return []
    k = (os.path.abspath(가정경로), m.정규해시(가정))
    if k in _정못칸:
        return _정못칸[k]
    회차 = os.path.dirname(os.path.abspath(가정경로))
    줄 = 모으기(가정, 가정경로, 자체검사포함=False)
    사유잇기(줄, (_읽기(os.path.join(회차, "_raw", 파일이름)) or {}).get("줄"), 회차)
    낸 = [{"id": "넘" + x["키"], "종류": x["종류"], "출처": x["출처"], "규칙": x["투자자"].get("규칙"), "이름": x["투자자"].get("이름"),
          "글": _자료없음붙임(x["글"], x["투자자"]), "갈래": x["투자자"].get("갈래")} for x in 줄 if x["상태"] == "정하지못함"]
    try:
        import contextlib                                    # noqa: PLC0415
        import 자체검사 as _자                              # noqa: PLC0415
        with contextlib.redirect_stdout(io.StringIO()):
            r = _자.검사결과(가정, 복사=True, 가정경로=가정경로)
        경 = [x for c in r.get("검사") or [] for x in _자._셀경보(c.get("경보") or [])]
        처 = _자.사람처분줄(r)
    except Exception:                                        # noqa: BLE001
        경, 처 = [], []
    낸 += 처분줄로(처)
    본 = set()
    for 글, t in 경보가르기(경, 회차):
        if t["갈래"] != "정하지 못함" and not 한계인가(t["갈래"]):
            continue
        g = _첫줄(글)
        i = "경" + _키(g)
        if i in 본:
            continue
        본.add(i)
        낸.append({"id": i, "종류": "자체검사 경보", "출처": "자체검사", "규칙": t.get("규칙"), "이름": t.get("이름"), "글": _자료없음붙임(g, t),
                  "갈래": t["갈래"]})
    낸 += 목표바꿈줄(가정)
    _정못칸[k] = 낸
    return 낸


def 처분글(항):
    """사람 처분 오류 항목 하나의 독자 글: 무엇을 값에 넣지 않았나 · 주당가치가 어느 쪽으로 기울 수 있나(방향만). 레터(부록 E 표 · 「평가의 한계」)와
    게이트 ⑤ 가 같은 글로 맞댄다."""
    return "%s. %s." % (항["무엇"].rstrip(". "), 항["방향"].rstrip(". "))


def 처분줄로(처):
    """`자체검사.사람처분줄` 결과 → 정하지 못한 줄(투자자 모드 · 카드 없음 갈래라 「평가의 한계」 건수 · 부록 E 표에 실린다). 한 항목 한 줄."""
    낸, 본 = [], set()
    for d in 처 or []:
        for 항 in d.get("항목") or []:
            i = "처" + _키(d.get("기호"), 항["머리"])
            if i in 본:
                continue
            본.add(i)
            낸.append({"id": i, "종류": 처분종류, "출처": "자체검사 %s" % d.get("기호"), "규칙": None, "이름": None, "글": 처분글(항),
                      "갈래": 한계갈래})
    return 낸


# 다시맞춤이 순서 묶음 영구 적자 시나리오의 설계도 목표를 판단 모형 목표로 바꾼 사실(`사전컴파일._묶음적자닫기` · 관측.목표영업이익률.닫음.시나리오).
# 닫음.설계도근거 = 「판단글」 이면 설계도 목표의 근거가 판단 글뿐이었다고 적는다(그 밖은 근거 없음). 판단글은 `사전컴파일.닫을근거꼴` 이
# 근거 글에 공시 접수번호도 공시 · 관측 따위 딱지도 없음을 본 경우다
# 레터 「평가의 한계」 에 한 줄씩, 부록 E 에 같은 글을 싣는다. 값을 바꾼 줄이라 「평가의 한계」 의 정하지 못한 항목 건수(카드 없음 갈래)에 세지 않는다.
# 게이트 ⑤ 는 정하지 못한 것 줄과 같은 길(`정하지못함목록`)로 레터에 실렸는지 맞댄다
목표바꿈종류 = "판단 모형 목표로 바꾼 영업이익률"
목표바꿈갈래 = "판단 모형 목표"


def 목표바꿈줄(가정):
    """관측.목표영업이익률.닫음 에 「시나리오」 가 있으면(순서 묶음 영구 적자 닫기) 시나리오마다 한 줄. 숫자는 가정에 남은 값(설계도 목표 · 바꾼 목표 ·
    묶음 영구 영업이익률)이다. 레터는 장부 키 「정못:<id>」 로 싣는다."""
    m = ((가정.get("관측") or {}).get("목표영업이익률")) or {}
    닫 = m.get("닫음") if isinstance(m, dict) else None
    if not isinstance(닫, dict) or not isinstance(닫.get("시나리오"), list):
        return []
    낸 = []
    for s in 닫["시나리오"]:
        설, 목, 묶 = ((닫.get("설계도목표") or {}).get(s), (m.get("목표") or {}).get(s), (닫.get("묶음영구") or {}).get(s))
        if not all(isinstance(v, (int, float)) for v in (설, 목, 묶)):
            continue
        근거말 = ("설계도 목표의 근거는 공시 접수번호나 공시 · 관측 표지가 없는 판단 글뿐이었고" if 닫.get("설계도근거") == "판단글"
                 else "설계도 목표에는 근거가 없었고")
        글 = ("%s 시나리오의 장기 목표 영업이익률은 설계도의 %.1f%% 를 쓰지 않고 회사 지난 실적으로 셈한 %.1f%% 를 썼습니다. "
              "%s, 원가 순서를 지켜 맞추면 그 시나리오의 판가 · 물량 경로와 맞지 않아 "
              "영구 영업이익률이 %.2f%% 인 영구 적자가 되었기 때문입니다." % (s, 설 * 100, 목 * 100, 근거말, 묶 * 100))
        낸.append({"id": "목" + _키(s), "종류": 목표바꿈종류, "출처": "다시맞춤", "규칙": 닫.get("규칙"), "이름": None, "글": 글,
                  "갈래": 목표바꿈갈래})
    return 낸


def _자료없음붙임(글, 판):
    """구할 수 없는 자료로 카드가 멈춘 줄(`판단모형.투자자판정` 의 「자료없음」)은 무엇을 못 구했고 무엇을 그대로 두었는지를 글 앞에 둔다(부록 E).
    검사 글은 첫 줄 240자에서 잘리므로 앞에 둔다."""
    덧 = (판 or {}).get("자료없음")
    return "%s 검사가 남긴 글: %s" % (덧, 글) if 덧 else 글


def 경보가르기(경보줄들, 회차, 표=None):
    """레터 게이트 ⑤ 투자자 모드: 자체검사 경보 줄(검토 의견이 없는 경보)마다 갈래를 붙인다. 돌려줌: [(줄 글, 갈래 판정)].
    네 질문으로 가는 경보는 그 질문 줄이 세고, 모형 · 정하지 못함 · 카드 없는 줄(평가의 한계에 건수 · 부록 E 에 목록)은 막지 않는다. 멈춤 · 확인 실패 · 사람 값이 막는다."""
    m = _판모()
    표 = 표 if 표 is not None else m.규칙표읽기()[0]
    try:
        import 자체검사 as _자                              # noqa: PLC0415
        못닫음 = tuple(getattr(_자, "의견으로못닫음", ()))
    except Exception:                                        # noqa: BLE001
        못닫음 = ()
    낸 = []
    for 글 in 경보줄들 or []:
        글 = "%s" % 글
        if any(w in 글 for w in 못닫음):                     # 검토 의견으로도 닫지 못하는 경보는 모형도 닫지 못한다(선언 · 되돌림으로 고친다)
            낸.append((글, {"갈래": "멈춤", "규칙": None, "이름": None, "권장": None, "가는곳": None, "어떻게": "의견으로못닫음",
                          "까닭": "검토 의견으로도 닫지 못하는 경보다(선언하거나 되돌린다)"}))
            continue
        r = _검토.search(글) or _검토의견번호.search(글)
        번 = r.group(1) if r else None
        가, 어떻게 = m.갈래찾기(표, 번, "검토 의견", None, 글)
        낸.append((글, dict(m.투자자판정(회차, 가, 표), 가는곳=가, 어떻게=어떻게)))
    return 낸


def 사유잇기(줄, 옛줄, 회차=None):
    """옛 장부의 사유(와 사유쪽)를 지금 줄에 잇고 닫힘을 가른다. 사유쪽이 없는 옛 사유는 에이전트 사유다.
    사유가 닫으면 상태 「사유로닫힘」, 보고 · 판단 대기 사유거나 사람 몫을 사실 딱지 없이 닫았으면 「보고됨」."""
    옛 = {x["키"]: x for x in (옛줄 or []) if isinstance(x, dict) and x.get("키") and x.get("사유")}
    for x in 줄:
        o = 옛.get(x["키"])
        if o and not x.get("사유"):
            x["사유"], x["사유쪽"] = o["사유"], o.get("사유쪽") or "에이전트"
            if o.get("사람근거"):
                x["사람근거"] = o["사람근거"]
        if not x.get("사유") or x["상태"] == "닫힘":
            continue
        판 = _닫.판정(x["사유"], _닫.사람근거주장(x), 사람몫=x["종류"] in 사람몫종류, 회차=회차)   # 사람근거는 읽을 때마다 다시 잰다
        x.update(닫은쪽=판["닫은쪽"], 근거종류=판["근거종류"], 판정까닭=판["까닭"], 근거실패=판["근거실패"])
        x["상태"] = "사유로닫힘" if 판["닫힘"] else "보고됨"
    # 15번 사람 판단 대기 줄이 맡긴 사람 몫 줄(같은 번호를 묻는 V1~V4 사람이 볼 것 …)이 아직 미결이면 그 줄이 센다(한 항목 한 번)
    남은 = {x["키"] for x in 줄 if 미결인가(x) and x["종류"] != 십오번대기종류}
    for x in 줄:
        if x.get("맡김") and 미결인가(x) and set(x["맡김"]) & 남은:
            x.update(상태="닫힘", 닫힘까닭="같은 항목을 묻는 사람 몫 줄이 미결로 센다", 닫은쪽="도구", 근거종류="맡김", 판정까닭=None)
    if any(x.get("투자자") or x.get("투자자질문") for x in 줄):
        투자자마무리(줄, 회차)
    return 줄


def 미결인가(x):
    return x["상태"] in ("미결", "보고됨")


def 요약(줄):
    미결 = [x for x in 줄 if 미결인가(x)]
    return {"전체": len(줄), "미결": len(미결), "보고됨": sum(1 for x in 줄 if x["상태"] == "보고됨"),
            "사유로닫힘": sum(1 for x in 줄 if x["상태"] == "사유로닫힘"),
            "닫힘": sum(1 for x in 줄 if x["상태"] == "닫힘"),
            "사람근거확인실패": sum(1 for x in 줄 if x.get("근거실패")),
            "AI대리답": sum(1 for x in 줄 if x["상태"] in ("닫힘", "사유로닫힘") and "AI 대리 답" in ("%s" % (x.get("근거종류") or ""))),
            "닫은쪽별": {k: sum(1 for x in 줄 if x["상태"] in ("닫힘", "사유로닫힘") and (x.get("닫은쪽") or "?") == k)
                     for k in sorted({x.get("닫은쪽") or "?" for x in 줄 if x["상태"] in ("닫힘", "사유로닫힘")})},
            "종류별미결": {k: sum(1 for x in 미결 if x["종류"] == k) for k in sorted({x["종류"] for x in 미결})},
            **({"투자자": 투자자요약(줄)} if 투자자요약(줄) else {})}


def 장부쓰기(줄, 낼, 가정경로):
    옛 = _읽기(낼) if os.path.exists(낼) else None
    사유잇기(줄, (옛 or {}).get("줄"), _닫.회차곳(가정경로))
    장부 = {"판": "넘긴몫-3", "작성": datetime.datetime.now().isoformat(timespec="seconds"), "가정": os.path.basename(가정경로),
          "요약": 요약(줄), "줄": 줄}
    os.makedirs(os.path.dirname(os.path.abspath(낼)), exist_ok=True)
    io.open(낼, "w", encoding="utf-8").write(json.dumps(장부, ensure_ascii=False, indent=1))
    return 장부


def 미결수(가정, 가정경로, 원천폴더=None, 자체검사포함=True, 자체검사보고=None, 마감=None):
    """레터 게이트 ⑤ · 8단계가 부른다 — (미결 수, 미결 줄 목록). 장부 파일의 사유를 읽어 닫는다(쓰지 않는다)."""
    줄 = 모으기(가정, 가정경로, 원천폴더, 자체검사포함, 자체검사보고, 마감)
    낼 = os.path.join(원천폴더 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw"), 파일이름)
    사유잇기(줄, (_읽기(낼) or {}).get("줄"), _닫.회차곳(가정경로))
    미결 = [x for x in 줄 if 미결인가(x)]
    return len(미결), 미결


def 사람닫힘목록(가정, 가정경로, 원천폴더=None):
    """레터 부록 E 가 싣는다. 사람근거가 지금 확인되는 사람 닫힘을 목록으로 낸다. 꼴은 [{"종류", "번호", "파일", "해시", "받은시각"}].
    「파일」 은 회차 폴더 기준 상대 경로다. 레터는 이 경로를 싣지 않고 파일 이름 · 해시 앞자리만 싣는다.
    넘긴 몫 장부(자체검사 몫 뺌)와 가정 `검토의견` 의 사람 답을 함께 본다."""
    회차 = _닫.회차곳(가정경로)
    낸 = []

    def 받은시각(근거):
        try:
            m = re.search(r"^받은 시각:\s*(\S+)", io.open(os.path.join(회차, 근거["파일"]), encoding="utf-8").read(), re.M)
            return m.group(1) if m else ""
        except (OSError, KeyError):
            return ""
    def 답한이(근거):                                  # 사람 · AI 대리(사람 대신 AI 가 답한 것은 부록 E 에 따로 드러낸다)
        if _닫.대리인가(근거):
            return _닫.대리표지
        try:
            return _닫.답한이(os.path.join(회차, 근거["파일"]), 근거.get("답줄"))
        except (KeyError, TypeError):
            return "사람"
    줄 = 모으기(가정, 가정경로, 원천폴더, 자체검사포함=False)
    낼 = os.path.join(원천폴더 or os.path.join(회차, "_raw"), 파일이름)
    사유잇기(줄, (_읽기(낼) or {}).get("줄"), 회차)
    for x in 줄:
        if x["상태"] in ("닫힘", "사유로닫힘") and x.get("닫은쪽") == "사람":
            근 = x.get("사람근거") or {}
            if not 근:                                     # 멈춤 답 · 성격 확정은 원 기록의 사람근거
                continue
            낸.append({"종류": x["종류"], "번호": x.get("번호") or x["키"], "파일": 근.get("파일"), "해시": 근.get("해시"),
                       "받은시각": 받은시각(근), "글": x.get("글") or "", "답한이": 답한이(근)})      # 글: 레터가 번호 대신 읽는 이름을 짓는 재료
    for 번, 원 in sorted((가정.get("검토의견") or {}).items()):
        주장 = _닫.사람근거주장(원)
        if 주장 and _닫.사람근거확인(주장, 회차)[0]:
            낸.append({"종류": "검토 의견", "번호": 번, "파일": 주장.get("파일"), "해시": 주장.get("해시"),
                       "받은시각": 받은시각(주장), "답한이": 답한이(주장)})
    return 낸


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="넘긴 몫 장부")
    ap.add_argument("가정")
    ap.add_argument("--원천폴더", default=None)
    ap.add_argument("--보기", action="store_true", help="쓰지 않고 보기만")
    ap.add_argument("--배포지문", default=None, help="배포 지문 파일(설치 없이 돌릴 때. 회차실행 사슬 전체에 같은 값을 준다)")
    ap.add_argument("--사유", nargs=2, metavar=("키", "사유"), help="그 줄을 사유와 함께 닫는다(키가 R-n 이면 --사람 과 함께 검토의견에 적는다)")
    ap.add_argument("--사람", action="store_true", help="이 사유는 사람이 준 답이다(사람 닫힘 표식). 없으면 에이전트 사유. --근거 가 함께 있어야 한다")
    ap.add_argument("--근거", default=None, help="--사람 의 사람 답 파일. 회차 폴더 _raw/사람답/ 아래, 「받은 시각:」 줄과 「## 원문」 절을 갖춘 파일")
    ap.add_argument("--답줄", default=None, help="사람 답 파일 `## 원문` 에서 이 판단의 답 줄 머리 표지(기본: --사유 의 키). 그 줄만으로 닫힘을 잰다")
    ap.add_argument("--덧", default=None, help="키가 Q1~Q4 일 때 가정 답 칸에 함께 적는 덧칸(JSON 객체. Q1 합칠 · 나눌, Q2 까닭 · 한줄. 꼴은 `판단모형.py --멈춤문항` 의 「가정에 적는 꼴」)")
    a = ap.parse_args()
    if a.배포지문:
        import 판단모형 as _판모                            # noqa: PLC0415
        _판모.명시받기(a.배포지문)
    사람근거 = None
    회차 = _닫.회차곳(a.가정)
    if a.사람:
        if not a.근거:
            sys.stderr.write("--사람 은 --근거 _raw/사람답/<파일> 과 함께만 쓴다. 무인 · 과거 시점 회차에서는 쓰지 않는다\n")
            sys.exit(입력오류)
        사람근거, 까닭 = _닫.사람근거짓기(a.근거, 회차, [a.답줄, a.사유[0] if a.사유 else None])   # 그 판단의 답 줄만으로 닫힘을 잰다
        if not 사람근거:
            sys.stderr.write("--사람 을 받지 않았다: %s\n" % 까닭)
            sys.exit(입력오류)
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.stderr.write("가정을 못 읽었습니다: %s\n" % e)
        sys.exit(입력오류)
    낼 = os.path.join(a.원천폴더 or os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw"), 파일이름)
    if a.사유 and re.match(r"^R-\d+$", a.사유[0].strip()):
        if not a.사람:
            sys.stderr.write("검토의견 R-n 은 에이전트가 가정의 「검토의견」에 직접 적는다. 이 명령은 사람 답(--사람)만 적는다\n")
            sys.exit(입력오류)
        번 = a.사유[0].strip()
        검 = 가정.setdefault("검토의견", {})
        옛 = 검.get(번) if isinstance(검.get(번), dict) else ({"이전의견": 검.get(번)} if 검.get(번) else {})
        새 = dict(옛)
        if 옛.get("의견") and 옛.get("누가") != "사람":
            새["이전의견"] = 옛["의견"]
        새.update(의견=a.사유[1], 누가="사람", 사람근거=사람근거, 작성일=datetime.date.today().isoformat())
        검[번] = 새
        임시 = a.가정 + ".쓰는중"
        io.open(임시, "w", encoding="utf-8").write(json.dumps(가정, ensure_ascii=False, indent=1))
        os.replace(임시, a.가정)
        print("검토의견.%s 에 사람 답을 적었다" % 번)
        a.사유 = None
    import 판단모형 as _판본                                # noqa: PLC0415 (main 안의 _판모 는 지역 이름이다)
    질 = {q["번호"]: q for q in _판본.질문들()} if a.사유 else {}
    if a.사유 and a.사람 and a.사유[0].strip() in 질 and _판본.모드읽기(가정) == "투자자":
        # 네 질문(투자자 모드): 사람 답을 가정 `판단모형.사람답.<키>` 에 적고(근거 = 같은 사람 답 파일) 아래에서 그 줄을 닫는다
        q = 질[a.사유[0].strip()]
        덧 = {}
        if a.덧:
            try:
                덧 = json.loads(a.덧)
            except ValueError as e:
                sys.stderr.write("--덧 을 JSON 으로 읽지 못했다: %s\n" % e)
                sys.exit(입력오류)
            if not isinstance(덧, dict) or {"답", "근거"} & set(덧):
                sys.stderr.write("--덧 은 「답」 · 「근거」 를 뺀 JSON 객체다\n")
                sys.exit(입력오류)
        if q["키"] == "매출성장":                    # 답 글이 질문의 답으로 읽힐 때만 칸에 적는다(읽는 규칙은 판단모형 · 기저율보정과 같은 닫힘판정)
            읽힘 = _닫.매출성장답풀기({"답": a.사유[1]})[1] is None
        else:
            v = _닫.답풀기(q["키"], a.사유[1])
            읽힘 = v == "모름" or v in {x.get("값") for x in _닫.질문선택지(q["키"])}
        if not 읽힘:
            print("%s: 사유 「%s」 는 질문의 답(표지 · 선택지 글 · Q2 는 「연 4%%」)으로 읽히지 않아 가정 칸에 적지 않았다(칸은 그대로)" % (q["가는칸"], a.사유[1]))
        else:
            판 = 가정.get("판단모형") if isinstance(가정.get("판단모형"), dict) else {}
            가정["판단모형"] = 판
            사답 = 판.get("사람답") if isinstance(판.get("사람답"), dict) else {}
            판["사람답"] = 사답
            옛 = 사답.get(q["키"]) if isinstance(사답.get(q["키"]), dict) else {}
            남길 = {k: v for k, v in 옛.items() if k not in ("답", "근거", "답꼴", "사람값", "띠")} if 옛.get("답") == a.사유[1] else {}
            사답[q["키"]] = dict(남길, **덧, 답=a.사유[1], 근거=("%s" % 사람근거["파일"]).replace("\\", "/"))   # 같은 답이면 옛 덧칸을 두고 --덧 이 앞선다
            if not a.보기:
                임시 = a.가정 + ".쓰는중"
                io.open(임시, "w", encoding="utf-8").write(json.dumps(가정, ensure_ascii=False, indent=1))
                os.replace(임시, a.가정)
            print("%s 에 사람 답을 적었다%s" % (q["가는칸"], " (보기라 파일은 쓰지 않음)" if a.보기 else ""))
    줄 = 모으기(가정, a.가정, a.원천폴더)
    옛줄 = (_읽기(낼) or {}).get("줄") or []
    if a.사유:
        k, 글 = a.사유
        if not any(x["키"] == k for x in 줄):
            sys.stderr.write("키 %s 인 줄이 지금 장부에 없습니다\n" % k)
            sys.exit(입력오류)
        for x in 줄:
            if x["키"] == k:
                x["사유"] = "%s (%s)" % (글, datetime.date.today().isoformat())
                x["사유쪽"] = "사람" if a.사람 else "에이전트"
                if 사람근거:
                    x["사람근거"] = 사람근거
    if a.보기:                                       # 보기도 장부의 사유를 읽어 닫힌 줄을 미결로 세지 않는다
        사유잇기(줄, 옛줄, 회차)
        장부 = {"요약": 요약(줄), "줄": 줄}
    else:
        if a.사유:                                    # 새 사유를 먼저 앉히고 옛 사유를 잇는다(새 것이 앞선다)
            사유잇기(줄, 옛줄, 회차)
        장부 = 장부쓰기(줄, 낼, a.가정)
    요 = 장부["요약"]
    print("넘긴 몫 — 전체 %d · 미결 %d%s%s%s" % (요["전체"], 요["미결"], (" (보고됨 %d)" % 요["보고됨"]) if 요.get("보고됨") else "",
                                          (" · 사유로 닫힘 %d" % 요["사유로닫힘"]) if 요.get("사유로닫힘") else "",
                                          ("  → %s" % 낼) if not a.보기 else ""))
    if 요.get("닫은쪽별"):
        print("  닫은 쪽: %s" % " · ".join("%s %d" % kv for kv in 요["닫은쪽별"].items()))
    if 요.get("AI대리답"):
        print("  사람 닫힘 가운데 AI 대리 답 %d — 사람이 아니라 AI 가 사람을 대신해 답했다. 사람이 다시 본다" % 요["AI대리답"])
    모형줄 = [x for x in 장부["줄"] if x.get("모형")]
    투 = 요.get("투자자")
    if 모형줄 and not 투:
        print("  판단모형 카드에 닿는 줄 %d(확인 %d · 확인 실패 %d) · 회계사 모드라 권장만 붙인다" % (
            len(모형줄), sum(1 for x in 모형줄 if (x["모형"] or {}).get("확인")), sum(1 for x in 모형줄 if x.get("모형근거실패"))))
    if 투:
        print("  투자자 모드: 네 질문 %s · 미결 %d" % (" · ".join("%s %s" % kv for kv in 투["질문"].items()), 투["질문미결"]))
        print("  판단 줄 갈래(이미 닫힌 줄 포함): %s" % (" · ".join("%s %d" % kv for kv in 투["갈래별"].items()) or "없음"))
        print("  모형 닫힘 %d · ADDER 가 정하지 못함 %d · 막음 %d%s" % (투["모형닫힘"], 투["정하지못함"], 투["막음"],
                                                          (" (%s)" % " · ".join("%s %d" % kv for kv in 투["막음별"].items())) if 투["막음"] else ""))
        for x in [x for x in 장부["줄"] if x["상태"] == "정하지못함"][:20]:
            print("  정하지 못함 [%s] %s · %s %s: %s" % (x["키"], x["종류"], x["투자자"].get("규칙"), x["투자자"].get("이름") or "", (x["투자자"].get("까닭") or "")[:90]))
    for 종류, n in (요.get("종류별미결") or {}).items():
        print("  %s %d" % (종류, n))
    for x in [x for x in 장부["줄"] if x.get("근거실패")]:
        print("  경보 [%s] %s · %s: %s" % (x["키"], x["출처"], x["종류"], x.get("판정까닭")))
    for x in [x for x in 장부["줄"] if 미결인가(x)][:40]:
        print("  [%s] %s%s · %s — %s" % (x["키"], "보고됨 · " if x["상태"] == "보고됨" else "", x["출처"], x["종류"], x["글"][:150]))
    sys.exit(통과 if 요["미결"] == 0 else 발견)


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    main()
