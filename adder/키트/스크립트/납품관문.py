# -*- coding: utf-8 -*-
"""납품관문. 워크북을 내보내기 전에 납품 조건을 한곳에서 본다. 막기만 하고 값은 고치지 않는다.

    python 스크립트/납품관문.py 가정.json                 # 지은 언어를 모두 본다(한국어판은 늘 본다)
    python 스크립트/납품관문.py 가정.json --언어 둘다      # 영어판도 지었어야 통과
    python 스크립트/납품관문.py 가정.json --보기          # 쓰지 않고 화면에만

결과물은 워크북이다(한국어판, 영어판). 옛 배포 관문의 「동결 조건」과 「워크북 마감」이 보던 것을 워크북 쪽에서 본다.
판정 기준은 그 둘과 같다: 입력을 못 찾으면 통과가 아니라 「확인 못 함」으로 미통과다.

조건(회차에 하나)
  자체검사     오류 0 · 검토 의견으로 닫히지 않은 경보 0. 지금 가정으로 자체검사를 다시 돌린다(`--자체검사 결과.txt` 를 주면 그 파일의 요약 줄)
  모순 장부    승격 없는 critical 0(`_raw/모순장부.json`: 상태가 「해소」가 아니고 「승격」이 빈 critical)
  넘긴 몫      미결 0(`넘긴몫.미결수`: 멈춤 문항 · 범위 문항 · 성격 확정 · 기본값 · 검증 갈래의 「사람이 볼 것」 · critical.
               자체검사 몫(15번 판정 · 검토 경보)은 위의 자체검사와 아래의 워크북 마감이 본다)
  사이 자본거래  이월 판(재무기준일 ≠ 평가기준일)이면 `_raw/사이자본거래.json` 이 있고 날짜 둘이 가정과 같다(F = T 면 이 조건이 없다).
               미국 판은 지금 키트 판이어야 한다(판단값 미국산출필수키: F앞값 · 사이문서 따위. 옛 판이면 사이자본거래를 다시 돌린다)
조건(지은 언어마다)
  워크북 마감  마감 기록이 있고 판정이 「마감」 · 마감본 파일이 그 기록의 파일 해시와 같다
  지금 가정    마감 기록의 가정 해시 = 지금 가정(글 블록만 바뀌어도 미통과: 0번 · 15번 · 16번 글이 옛 판이다) ·
               마감 기록의 엔진 값(주당가치 · 영업가치 · 주주가치 x 세 시나리오) = 지금 엔진
  엔진 대조    대조 결과의 「어긋난 자리」 0곳 · 그 대조가 지금 마감본을 대조한 것이다(대조 결과의 워크북 파일 해시 = 마감본)
  요약 글      요약 글 파일이 있고, 지금 가정과 재료로 다시 지은 글의 관문(`요약글.관문보기`)에 불통 0 ·
               디스크의 글 = 지금 지은 글 · 요약 글의 가정 해시 = 지금 가정
  영문 점검    마감 기록의 「영문점검」 판정이 「통과」 또는 「해당 없음」(영어로 지은 판 · 변환을 끈 판). 「미통과」(남은 한글 ·
               표와 다른 번역 · 이름 · 속성 한글 · 끊긴 링크 · 재계산 값 다름)와 점검 결과 없음(옛 마감 기록 · 변환 오류)은 막는다.
               다른 것은 깨끗한데 재계산 대조만 못 했으면 막지 않고 경보로 싣는다
  붓기 보고    붓기 보고에 「빠짐」 · 「남음」 · 「수식 길이 초과」 · 「지문 미확인」 0 · 「요약 글 옛 가정」 · 「요약 글 언어」 ·
               「요약 글 못 읽음」 · 「요약 글 못 부음」 0 · 0번 요약에 실은 글의 지문 = 지금 디스크의 요약 글 ·
               붓기가 낸 워크북 = 마감이 읽은 워크북(마감 기록의 원본 해시)
경보(막지 않는다)
  옛 키트 판   회차실행이 보호로 건너뛴 판단 산출이 옛 키트 판(또는 판 미상)이면 진행판의 그 판정 글을 「[경보]」 로 싣는다. 사람 확정판(상태가 초안이 아님)은 「[참고]」(판정 6회차 E6-1)

파일의 자리(회차실행이 쓰는 자리와 같다. 가정 파일 곁)
  한국어판  짓기/워크북마감.json · 짓기/붓기보고.txt · _raw/대조.txt · _raw/요약글.json
  영어판    짓기/en/워크북마감.json · 짓기/en/붓기보고.txt · _raw/대조.en.txt · _raw/요약글.en.json
  마감본    마감 기록의 「워크북.마감본」(폴더를 옮겼으면 짓기/ 아래 같은 이름)

산출  `_raw/납품관문.json`(꼴은 가정_스키마.md 「납품관문」) · `_raw/납품관문.txt`(사람이 읽는 글. 화면에도 찍는다)
종료 코드  0 통과 · 1 미통과 · 2 입력오류(가정을 못 읽음)
회사 · 업종 이름은 이 도구에 없다.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import io
import json
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

try:
    from 종료코드 import 통과, 발견, 입력오류  # noqa: E402
except ImportError:                                           # pragma: no cover
    통과, 발견, 입력오류 = 0, 1, 2

형식 = "납품관문 1"
언어들 = ("ko", "en")
# 고침 46회: 영문판 키트(버전.json edition en)의 ko 워크북은 마감에서 영문으로 바뀐다. 관문 줄도 사슬 화면(회차실행 언어말)과 같게 적는다
try:
    with io.open(os.path.join(여기, os.pardir, "버전.json"), encoding="utf-8") as _f:
        _판 = json.load(_f).get("edition")
except (OSError, ValueError, AttributeError):
    _판 = None
언어말 = {"ko": "영문 변환 본판" if _판 == "en" else "한국어판", "en": "영어판"}
시나리오들 = ("비관", "기준", "낙관")
엔진키 = ("주당가치", "영업가치", "주주가치")
붓기치명 = ("빠짐", "남음", "수식 길이 초과", "지문 미확인")
붓기요약막음 = ("요약 글 옛 가정", "요약 글 언어", "요약 글 못 읽음", "요약 글 못 부음")
돌기말 = "python 스크립트/회차실행.py 돌기 --가정 %s%s --단계 %s"


def _읽기(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def _파일해시(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for 조각 in iter(lambda: f.read(1 << 20), b""):
            h.update(조각)
    return h.hexdigest()


def 가정해시(가정):
    """워크북마감의 가정 해시와 같은 셈(정렬한 키 · 공백 없는 JSON 의 sha256. 「_경로」로 시작하는 키는 뺀다)."""
    깨끗 = {k: v for k, v in 가정.items() if not ("%s" % k).startswith("_경로")}
    return hashlib.sha256(json.dumps(깨끗, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def 판자리(회차, 언어):
    """그 언어 워크북의 파일 자리(회차실행의 단계 선언과 같다)."""
    영 = 언어 == "en"
    곳 = os.path.join(회차, "짓기", "en") if 영 else os.path.join(회차, "짓기")
    꼬리 = ".en" if 영 else ""
    return {"곳": 곳, "마감": os.path.join(곳, "워크북마감.json"), "붓기보고": os.path.join(곳, "붓기보고.txt"),
            "부음": os.path.join(곳, "부음.xlsx"), "대조": os.path.join(회차, "_raw", "대조%s.txt" % 꼬리),
            "요약글": os.path.join(회차, "_raw", "요약글%s.json" % 꼬리)}


def 지었나(회차, 언어):
    자 = 판자리(회차, 언어)
    return any(os.path.isfile(자[k]) for k in ("마감", "부음", "요약글"))


def _상대(p, 회차):
    try:
        return os.path.relpath(p, 회차).replace(os.sep, "/")
    except ValueError:
        return p


# ───────────────────────────── 회차에 하나인 조건 ─────────────────────────────
def 자체검사확인(가정, 가정경로, 파일=None):
    """돌려주는 것: (오류 수, 경보 수, 출처 글, 오류 줄 몇 개). 못 보면 (None, None, 까닭, [])."""
    if 파일:
        try:
            글 = io.open(파일, encoding="utf-8", errors="ignore").read()
        except OSError as e:
            return None, None, "자체검사 결과 파일을 못 읽었다(%s)" % e, []
        m = re.findall(r"자체 검사 요약 — 오류 (\d+)건 · 경보 (\d+)건", 글)
        if not m:
            return None, None, "자체검사 결과 파일에 「자체 검사 요약 — 오류 N건 · 경보 N건」 줄이 없다: %s" % 파일, []
        return int(m[-1][0]), int(m[-1][1]), "자체검사 결과 파일 %s" % os.path.basename(파일), []
    try:
        import 자체검사 as _자                                   # noqa: PLC0415
        r = _자.검사결과(가정, None, 복사=True, 가정경로=가정경로)
    except Exception as e:                                    # noqa: BLE001
        return None, None, "자체검사 실행 실패(%s: %s)" % (type(e).__name__, str(e)[:160]), []
    줄 = ["%s: %s" % (("%s" % 칸.get("이름"))[:40], re.sub(r"\s+", " ", "%s" % x).strip()[:200]) for 칸 in r.get("검사") or [] for x in 칸.get("오류") or []]
    # 미국시험 16회: 경보는 수만 세어 「차입 누락」(DCF적합성 금융 비대칭, 비금융 차입이 이자부부채에서 빠짐)이 관문 글에 보이지 않았다. 그 경보 줄은 머리를 싣는다
    줄 += ["경보 %s: %s" % (("%s" % 칸.get("이름"))[:40], re.sub(r"\s+", " ", "%s" % x).strip()[:240]) for 칸 in r.get("검사") or [] for x in 칸.get("경보") or []
          if "차입 누락" in ("%s" % x)][:2]
    return int(r["오류수"]), int(r["경보수"]), "자체검사 실행", 줄


def 모순확인(p):
    """돌려주는 것: (승격 없는 critical 수, 글). 못 보면 (None, 까닭)."""
    if not os.path.isfile(p):
        return None, "모순 장부(_raw/모순장부.json)를 못 찾았다"
    try:
        항목 = _읽기(p).get("항목")
    except Exception as e:                                    # noqa: BLE001
        return None, "모순 장부를 못 읽었다(%s: %s)" % (type(e).__name__, e)
    if not isinstance(항목, list):
        return None, "모순 장부의 「항목」이 목록이 아니다"
    try:                                                     # 미국시험 16회: 사람이 영어 「resolved」 로 적은 상태도 해소(모순장부 상태정규)
        from 모순장부 import 상태정규 as _정규                    # noqa: PLC0415
    except Exception:                                        # noqa: BLE001
        def _정규(s):
            return ("%s" % (s or "")).strip()
    걸 = [x for x in 항목 if isinstance(x, dict) and _정규(x.get("상태")) != "해소" and x.get("중요도") == "critical"
         and not ("%s" % (x.get("승격") or "")).strip()]
    return len(걸), " · ".join("%s" % (x.get("ID") or x.get("id") or "?") for x in 걸[:8])


def 겹침글(가정경로):
    """판정 8회차 N8-3. 이 관문의 넘긴 몫 조건은 자체검사 몫(15번 판정 · 검토 의견 · 자체검사 경보)을 빼고 센다(자체검사 조건이 따로 본다).
    장부 파일(`_raw/넘긴몫.json`)의 미결 가운데 출처가 자체검사인 줄 수를 읽어 「자체검사 조건과 겹치는 N건 빼고」 글로 돌려준다.
    장부가 없으면 그 뜻만 적는다."""
    try:
        장 = _읽기(os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "넘긴몫.json"))
        미 = [x for x in 장.get("줄") or [] if isinstance(x, dict) and ((x.get("상태") == "미결" and not x.get("사유"))
                                                                or ("%s" % (x.get("상태") or "")).startswith("다시 열림"))]   # 판정 11회차 H11-4
        n = sum(1 for x in 미 if ("%s" % x.get("출처") or "").startswith("자체검사"))
        return "자체검사 조건과 겹치는 %d건 빼고. 장부 _raw/넘긴몫.json 요약은 미결 %d건" % (n, len(미))
    except (OSError, ValueError, AttributeError):
        return "자체검사 조건과 겹치는 자체검사 몫은 빼고 셈"


def 넘긴몫확인(가정, 가정경로):
    """돌려주는 것: (미결 수, 글). 못 보면 (None, 까닭)."""
    넘긴몫확인.경보, 넘긴몫확인.안닿음, 넘긴몫확인.분류칸, 넘긴몫확인.사이 = [], [], [], []
    넘긴몫확인.닫힘값 = []
    try:
        import 넘긴몫 as _넘                                     # noqa: PLC0415
        n, 미결 = _넘.미결수(가정, 가정경로, 자체검사포함=False)
        넘긴몫확인.경보 = list(getattr(_넘, "마지막까닭경보", None) or [])      # 고침 32회. 확인 값과 까닭 글이 엇갈린 닫힌 줄(막지 않는다)
        넘긴몫확인.안닿음 = [("%s(%s)" % (x.get("번호"), x["칸"])) if x.get("칸") else "%s" % x.get("번호") for x in 미결 if x.get("엔진안닿음") is True]
        넘긴몫확인.분류칸 = list(dict.fromkeys("%s" % x.get("번호") for x in 미결 if x.get("분류칸글") is True))   # 고침 33회. 분류칸글 · 분류칸키 줄
        넘긴몫확인.사이 = [x for x in 미결 if ("%s" % x.get("키") or "").startswith(("사이확인불가:", "사이미실행"))]   # us3 · us4. 사이 자본거래 줄(사유로 닫지 않음)
        넘긴몫확인.닫힘값 = [x for x in 미결 if ("%s" % x.get("키") or "").startswith("사이닫힘값:")]   # 고침 48회 Y34-3. 사람 닫음 값 경보 줄(사유로 닫음)
    except Exception as e:                                    # noqa: BLE001
        return None, "넘긴 몫을 모으지 못했다(%s: %s)" % (type(e).__name__, str(e)[:160])
    return n, " · ".join("%s %s" % (x["종류"], (x.get("번호") or x["글"][:30])) for x in 미결[:6])


def _사이안내(줄):
    """us3. 사이 자본거래 확인 불가 줄(키 `사이확인불가:<번호>`)의 관문 안내. 사유 · 확인으로 닫지 않으니 「--사유」 대신 닫는 길을 말한다."""
    if not 줄:
        return ""
    if any(x.get("키") == "사이미실행" for x in 줄):                 # us4. 사이 파일이 없거나 낡았다. 닫는 길은 도구를 돌리는 명령
        return "사이미실행 줄은 --사유 · --확인 으로 닫지 않는다. 닫는 길: %s" % next(x.get("닫는길") for x in 줄 if x.get("키") == "사이미실행")
    return ("사이 자본거래 확인 불가 줄(13번 %s)은 --사유 · --확인 으로 닫지 않는다. 닫는 길: %s. 그 뒤 공시채움 · 자체검사 · 넘긴몫을 다시 돌린다"
            % (" · ".join("%s" % x.get("번호") for x in 줄), " / ".join(dict.fromkeys("%s" % (x.get("닫는길") or "") for x in 줄 if x.get("닫는길")))))


# ───────────────────────────── 언어마다 보는 조건 ─────────────────────────────
def 마감읽기(자, 회차):
    """돌려주는 것: (마감 기록 또는 None, 마감본 경로 또는 None)."""
    try:
        마 = _읽기(자["마감"])
    except (OSError, ValueError):
        return None, None
    if not (isinstance(마, dict) and "판정" in 마 and "가정" in 마):
        return None, None
    적힌 = ((마.get("워크북") or {}).get("마감본")) or ""
    후보 = [적힌, os.path.join(회차, "짓기", os.path.basename(적힌)), os.path.join(자["곳"], os.path.basename(적힌))] if 적힌 else []
    return 마, next((p for p in 후보 if os.path.isfile(p)), None)


def 마감확인(마, 마감본, 자, 회차):
    if 마 is None:
        return ["워크북 마감 기록을 못 찾았다(%s)" % _상대(자["마감"], 회차)], ""
    걸 = []
    if 마.get("판정") != "마감":
        미 = 마.get("미완목록") or []
        걸.append("마감 판정이 「%s」: 미완 %d건(%s)" % (마.get("판정"), len(미), " · ".join(
            "%s" % (x.get("번호") if isinstance(x, dict) else x) for x in 미[:10])))
    기록 = (마.get("워크북") or {}).get("파일해시")
    if 마감본 is None:
        걸.append("마감본 파일을 못 찾았다(%s)" % os.path.basename((마.get("워크북") or {}).get("마감본") or "마감 기록에 경로 없음"))
    elif not 기록:
        걸.append("마감 기록에 마감본의 파일 해시가 없다(옛 마감 기록)")
    elif _파일해시(마감본) != 기록:
        걸.append("마감본 파일 %s 이 마감 기록의 것과 다르다(마감 뒤에 고쳐졌다)" % os.path.basename(마감본))
    return 걸, "판정 %s · 마감본 %s" % (마.get("판정"), os.path.basename(마감본) if 마감본 else "없음")


def 영문점검확인(마):
    """마감 기록의 「영문점검」(워크북마감이 영문 변환 뒤 export_en_workbook 자체 점검 결과를 싣는다).
    돌려주는 것: (막는 까닭 목록, 경보 글 또는 None, 본 것). 막는 것: 미통과(남은 한글 · 표와 다른 번역 · 이름 · 속성 한글 ·
    끊긴 링크 · 재계산 값 다름) · 점검 결과가 없음(옛 마감 기록 · 변환 오류). 경보만: 다른 것은 깨끗한데 재계산 대조를 못 함."""
    if 마 is None:
        return [], None, ""
    e = 마.get("영문점검")
    if not isinstance(e, dict):
        return ["마감 기록에 영문 점검 결과가 없다(옛 마감 기록). 마감을 다시 돌려 영문 변환과 점검을 함께 한다"], None, ""
    판, 까 = e.get("판정"), e.get("까닭") or ""
    본 = "%s%s" % (판, (" · %s" % 까) if 까 else "")
    if 판 in ("통과", "해당 없음"):
        return [], None, 본
    if 판 == "미통과":
        return ["영문 점검 미통과: %s" % 까] + ["  %s" % x for x in (e.get("보기") or [])[:6]], None, 본
    if 판 == "확인 못 함" and isinstance(e.get("셈"), dict) and not any(e["셈"].values()):
        return [], "영문 점검: 재계산 대조를 못 했다(%s). 남은 한글 · 오역 · 링크는 0. 재계산 엔진(LibreOffice 또는 Excel)이 있는 곳에서 마감을 다시 돌려 확인한다" % 까, 본
    return ["영문 점검 확인 못 함: %s" % (까 or 판)], None, 본


def 가정확인(마, 가정, 지금):
    if 마 is None:
        return ["워크북 마감 기록이 없어 어느 가정으로 지었는지 확인 못 함"], ""
    걸 = []
    적힌 = (마.get("가정") or {}).get("해시")
    if 적힌 != 지금:
        글만 = ""
        try:
            import 가정해시 as _가해                              # noqa: PLC0415
            if (마.get("가정") or {}).get("값해시") == _가해.값(가정):
                글만 = ". 값은 같고 글 블록만 바뀌었다(워크북의 0번 · 15번 · 16번 글이 옛 판이다)"
        except Exception:                                     # noqa: BLE001
            pass
        걸.append("마감 기록의 가정 해시(%s…)가 지금 가정(%s…)과 다르다%s" % (("%s" % 적힌)[:12], 지금[:12], 글만))
    try:
        import dcf엔진                                          # noqa: PLC0415
        엔 = 마.get("엔진") or {}
        for 시 in 시나리오들:
            요 = dcf엔진.계산(json.loads(json.dumps(가정)), 시)["요약"]
            for k in 엔진키:
                w, l = (엔.get(시) or {}).get(k), 요.get(k)
                if not isinstance(w, (int, float)) or not isinstance(l, (int, float)) or abs(w - l) > max(1e-6, 1e-9 * abs(w)):
                    걸.append("%s %s: 마감 기록 %s · 지금 엔진 %s" % (시, k, w, l))
    except Exception as e:                                    # noqa: BLE001
        걸.append("엔진 값을 확인 못 함(%s: %s)" % (type(e).__name__, str(e)[:120]))
    return 걸, "가정 해시 %s…" % 지금[:12]


def 대조확인(자, 마감본, 회차, 지정=None):
    p = 지정 or 자["대조"]
    if not os.path.isfile(p):
        return ["대조 결과를 못 찾았다(%s)" % _상대(p, 회차)], ""
    글 = io.open(p, encoding="utf-8", errors="ignore").read()
    m = re.findall(r"어긋난 자리 (\d+)곳", 글)
    if not m:
        return ["대조 결과에 「어긋난 자리 N곳」 줄이 없다(%s). 대조 본체가 돌지 않았다" % _상대(p, 회차)], ""
    걸 = []
    n = int(m[-1])
    if n:
        자리 = []
        for x in re.findall(r"^\s*어긋남 (.+)$", 글, re.M):
            x = x.strip()[:110]
            if x not in 자리:
                자리.append(x)
        걸.append("대조 어긋남 %d곳(%s)%s" % (n, _상대(p, 회차), "".join("\n      " + x for x in 자리[:5])))
    h = re.findall(r"대조한 워크북: .*? · 파일 해시 ([0-9a-f]{64})", 글)
    if not h:
        걸.append("대조 결과에 대조한 워크북의 파일 해시가 없다(옛 대조). 지금 마감본을 대조한 것인지 확인 못 함")
    elif 마감본 is None:
        걸.append("마감본이 없어 대조가 어느 워크북의 것인지 확인 못 함")
    elif h[-1] != _파일해시(마감본):
        걸.append("대조가 지금 마감본의 것이 아니다(대조한 워크북 %s… · 마감본 %s…). 마감 뒤에 대조를 다시 돌리지 않았다"
                 % (h[-1][:12], _파일해시(마감본)[:12]))
    return 걸, "어긋난 자리 %d곳" % n


def 요약글확인(가정경로, 언어, 자, 회차):
    if not os.path.isfile(자["요약글"]):
        return ["요약 글 파일이 없다(%s)" % _상대(자["요약글"], 회차)], ""
    try:
        import 요약글 as _요                                     # noqa: PLC0415
        r = _요.관문보기(가정경로, 언어)
    except Exception as e:                                    # noqa: BLE001
        return ["요약 글 관문을 돌리지 못했다(%s: %s)" % (type(e).__name__, str(e)[:160])], ""
    if r.get("입력오류"):
        return ["요약 글을 지어 보지 못했다: " + " / ".join(x.strip() for x in r["입력오류"][:4])], ""
    걸 = ["불통: %s" % t for t in r["불통"]]
    if r["디스크"] != "같음":
        걸.append("디스크의 요약 글이 지금 가정과 재료로 지은 글과 다르다(%s)" % r["디스크"])
    try:
        적힌 = _읽기(자["요약글"]).get("가정해시")
    except (OSError, ValueError, AttributeError):
        적힌 = None
    if 적힌 != r["가정해시"]:
        걸.append("요약 글의 가정 해시(%s…)가 지금 가정(%s…)과 다르다" % (("%s" % 적힌)[:12], ("%s" % r["가정해시"])[:12]))
    return 걸, "불통 %d · 경보 %d · 빠짐 %d" % (len(r["불통"]), len(r["경보"]), len(r["빠짐"]))


def 영어판낡음(회차):
    """판정 9회차 H9-2. 영어판 산출(요약 글 · 마감 기록)이 한국어판 같은 산출보다 오래되었으면 그 까닭 글, 아니면 None.
    인자 없이 돌면 ko 만 짓고 영어판이 지난 판으로 남는다. 그때 관문이 「저자 글을 고치고」 로 처방하지 않게 한다."""
    ko, en = 판자리(회차, "ko"), 판자리(회차, "en")
    for k in ("요약글", "마감"):
        if os.path.isfile(ko[k]) and os.path.isfile(en[k]) and os.path.getmtime(en[k]) + 1 < os.path.getmtime(ko[k]):
            return "영어판 %s(%s)이 한국어판(%s)보다 오래되었다. 이번 실행이 영어판을 다시 짓지 않았다" % (
                {"요약글": "요약 글", "마감": "마감 기록"}[k], _상대(en[k], 회차), _상대(ko[k], 회차))
    return None


def 붓기확인(자, 마, 회차, 지정=None):
    p = 지정 or 자["붓기보고"]
    if not os.path.isfile(p):
        return ["붓기 보고를 못 찾았다(%s). 붓기를 `--보고` 와 함께 돌린다(회차실행의 붓기 단계가 그렇게 돈다)" % _상대(p, 회차)], ""
    줄 = io.open(p, encoding="utf-8", errors="ignore").read().splitlines()
    걸 = []
    for 머 in 붓기치명 + 붓기요약막음:
        해당 = [x for x in 줄 if x.startswith(머)]
        if 해당:
            걸.append("%s %d건: %s" % (머, len(해당), 해당[0][:160]))
    실은 = [x for x in 줄 if x.startswith("요약 글: ") and "실었습니다" in x and "글 지문" in x]
    if not 실은:
        없 = next((x for x in 줄 if x.startswith("요약 글: ")), None)
        걸.append("0번 요약에 요약 글이 실리지 않았다%s" % (": " + 없[:140] if 없 else "(붓기 보고에 「요약 글: 」 줄이 없다. 0번 요약이 없는 옛 스캐폴드이거나 옛 붓기)"))
    else:
        지문 = re.search(r"글 지문 ([0-9a-f]{16})", 실은[-1])
        지금 = _파일해시(자["요약글"])[:16] if os.path.isfile(자["요약글"]) else None
        if not 지문 or 지문.group(1) != 지금:
            걸.append("워크북에 실린 요약 글이 지금 디스크의 요약 글과 다르다(실린 글 %s · 디스크 %s). 요약 글을 다시 지은 뒤 붓지 않았다"
                     % (지문.group(1) if 지문 else "지문 없음", 지금 or "파일 없음"))
    부은 = re.findall(r"^부은 워크북 파일 해시 ([0-9a-f]{64})", "\n".join(줄), re.M)
    원본 = ((마 or {}).get("워크북") or {}).get("원본해시")
    if not 부은:
        걸.append("붓기 보고에 부은 워크북의 파일 해시가 없다(옛 붓기). 마감이 읽은 워크북인지 확인 못 함")
    elif 마 is None:
        걸.append("워크북 마감 기록이 없어 이 붓기의 워크북을 마감했는지 확인 못 함")
    elif not 원본:
        걸.append("마감 기록에 마감이 읽은 워크북의 해시(원본해시)가 없다(옛 마감 기록)")
    elif 부은[-1] != 원본:
        걸.append("마감이 읽은 워크북이 이 붓기의 것이 아니다(붓기 %s… · 마감 %s…). 붓기 뒤에 마감을 다시 돌리지 않았다" % (부은[-1][:12], 원본[:12]))
    return 걸, "보고 %d줄" % len(줄)


# ───────────────────────────── 모으기 ─────────────────────────────
def 보기(가정경로, 언어=None, 자체검사파일=None, 대조파일=None, 붓기보고파일=None, 모순파일=None):
    """돌려주는 것: 납품관문 dict(쓰지 않는다). `언어` 는 None(지은 언어) · "ko" · "en" · "둘다"."""
    가정경로 = os.path.abspath(가정경로)
    회차 = os.path.dirname(가정경로)
    가정 = _읽기(가정경로)
    if not isinstance(가정, dict):
        raise ValueError("가정 파일은 객체여야 합니다")
    지금 = 가정해시(가정)
    청한 = {"둘다": ["ko", "en"], "ko": ["ko"], "en": ["en"]}.get(언어 or "", ["ko"])
    볼언어 = [언 for 언 in 언어들 if 언 in 청한 or 지었나(회차, 언)]
    가정말 = os.path.basename(가정경로)
    조건 = []

    def 넣기(id_, 이름, 걸, 고칠, 본="", 언=None):
        조건.append({"id": id_ + ("." + 언 if 언 else ""), "이름": 이름, "언어": 언, "판정": "미통과" if 걸 else "통과",
                   "까닭": list(걸), "고칠자리": 고칠 if 걸 else "", "본것": 본})

    오, 경, 출처, 오류줄 = 자체검사확인(가정, 가정경로, 자체검사파일)
    if 오 is None:
        걸 = ["확인 못 함: %s" % 출처]
    else:
        걸 = (["자체검사 오류 %d건 · 검토 의견 없는 경보 %d건(%s)" % (오, 경, 출처)] + ["  " + x for x in 오류줄[:6]]) if (오 or 경) else []
    넣기("자체검사", "자체검사 오류 0 · 검토 의견 없는 경보 0", 걸,
       "오류는 가정을 고치고 경보는 가정의 「검토의견」에 답을 적는다. 목록: python 스크립트/자체검사.py %s" % 가정말,
       "" if 오 is None else "오류 %d · 경보 %d(%s)" % (오, 경, 출처))
    cn, 말 = 모순확인(모순파일 or os.path.join(회차, "_raw", "모순장부.json"))
    넣기("모순", "승격 없는 critical 모순 0", ["확인 못 함: %s" % 말] if cn is None else (["승격 없는 critical %d건: %s" % (cn, 말)] if cn else []),
       ("장부를 짓는다: python 스크립트/모순장부.py %s" % 가정말) if cn is None else
       "_raw/모순장부.json 의 그 줄을 풀어 상태를 「해소」로 적거나 「승격」을 적는다. 목록: python 스크립트/모순장부.py %s --보기" % 가정말,
       "" if cn is None else "승격 없는 critical %d건" % cn)
    nn, 말 = 넘긴몫확인(가정, 가정경로)
    겹 = 겹침글(가정경로) if nn is not None else ""
    경 = (getattr(넘긴몫확인, "경보", None) or []) if nn is not None else []
    if 경:          # 고침 32회(판정 18회차 E-까닭). 닫는 조건은 아니다. 관문을 막을지는 사람이 정한다
        겹 += " · 까닭경보 %d줄(확인 값과 까닭 글이 엇갈림. 막지 않음: %s)" % (len(경), " · ".join(경[:6]))
    넣기("넘긴몫", "넘긴 몫 미결 0", ["확인 못 함: %s" % 말] if nn is None else (["넘긴 몫 미결 %d건(%s): %s" % (nn, 겹, 말)] if nn else []),
       (_사이안내(getattr(넘긴몫확인, "사이", None) or []) if (nn and len(getattr(넘긴몫확인, "사이", None) or []) == nn) else
        "원인을 고치거나 까닭을 적어 닫는다: python 스크립트/넘긴몫.py %s (닫기는 --사유 <키> \"<사유>\". 분류 · 스위치 · 가정 키 숫자 · 원가 줄 대응 줄은 "
       "--확인 <지금 값> 을 함께 적고, 음수는 --확인=-0.03 꼴로 붙여 적는다)%s" % (가정말, (
           ". 엔진안닿음 줄(13번 %s)은 사유 · 확인으로 닫지 않는다. 괄호 안 칸(분류를 적은 칸)을 기본 분류로 되돌리거나 그 칸을 비우고"
           "(소비처 칸은 빈 글로 두지 않고 키째 지운다. 빈 글은 원천근거 넷째 칸을 가려 분류칸글 줄이 선다) 다시 돌린다. "
           "스위치 · 구조 값이 갈래를 정하는 행(리스 스위치 행 따위)은 칸을 비우면 워크북 13번에 스캐폴드 기본이 남으니 줄 글이 적은 분류를 그 칸에 적는다"
           % " · ".join(getattr(넘긴몫확인, "안닿음", None) or [])) if (nn and getattr(넘긴몫확인, "안닿음", None)) else "") + ((
           ". 분류칸글 줄(13번 %s)도 사유 · 확인으로 닫지 않는다. 그 행의 분류 칸(가정 `소비처`, 그 키가 없으면 `원천근거` 넷째 칸)에 분류 이름 하나만 적고"
           "(까닭 · 메모는 칸에 적지 않고 `--사유` 로), 키는 앞 0 없는 행 번호로 적고 다시 돌린다"
           % " · ".join(getattr(넘긴몫확인, "분류칸", None) or [])) if (nn and getattr(넘긴몫확인, "분류칸", None)) else "") + (
           ". " + _사이안내(getattr(넘긴몫확인, "사이", None) or []) if (nn and getattr(넘긴몫확인, "사이", None)) else "") + (
           # 고침 48회 Y34-3. 사람이 닫은 사이 자본거래 값이 F 전 누계 · 재무기준일까지의 기간으로 읽히는 줄(사이자본거래.닫힘값경보)
           ". 사이닫힘값 줄(13번 %s)은 사람이 닫은 값이 (재무기준일, 평가기준일] 값이 아닐 수 있다는 경보다. 기준일 열 값을 그 사이 값으로 고치거나, "
           "그 값이 맞으면 --사유 <키> 에 출처와 그 기간을 적어 닫는다(자체검사 ⑳ 경보도 그 사유로 목록으로 내려간다)"
           % " · ".join("%s" % x.get("번호") for x in getattr(넘긴몫확인, "닫힘값", None) or []) if (nn and getattr(넘긴몫확인, "닫힘값", None)) else "")),
       "" if nn is None else "미결 %d건(%s)" % (nn, 겹))

    # 미국시험 4회차 새 결함 1. 이월 판(재무기준일 ≠ 평가기준일)이면 사이 자본거래 파일이 지금 날짜 둘로 지어졌는지 본다(F = T 면 이 조건이 없다)
    try:
        import 넘긴몫 as _넘                                     # noqa: PLC0415
        import 기준일 as _기                                     # noqa: PLC0415
        이월 = _기.재무기준일(가정) != _기.평가기준일(가정)
        사까 = _넘.사이미실행까닭(가정, os.path.join(회차, "_raw")) if 이월 else None
    except Exception as e:                                    # noqa: BLE001
        이월, 사까 = True, "확인 못 함(%s: %s)" % (type(e).__name__, str(e)[:120])
    if 이월:
        # 미국 고침 16회(미국시험 16 새 2). 사이미실행까닭은 미국 산출이 옛 키트 판(F앞값 · 사이문서 없음)이어도 까닭을 낸다(그때도 막는다)
        넣기("사이", "사이 자본거래 파일이 지금 날짜 둘(재무기준일 · 평가기준일)의 판이고 미국 판은 지금 키트 판(F앞값 · 사이문서)", [사까] if 사까 else [],
           "사이 단계를 돌린다: python 스크립트/회차실행.py 돌기 --가정 %s --단계 사이,사이채움 (그 뒤 자체검사 · 넘긴몫 · 관문을 다시)" % 가정말,
           "" if 사까 else "_raw/사이자본거래.json 날짜 둘 = 가정")

    영경보 = []
    for 언 in 볼언어:
        자 = 판자리(회차, 언)
        말 = 언어말[언]
        깃 = "" if 언 == "ko" else " --언어 %s" % 언
        마, 마감본 = 마감읽기(자, 회차)
        걸, 본 = 마감확인(마, 마감본, 자, 회차)
        넣기("마감", "%s 워크북 마감(판정 「마감」 · 마감본 = 마감 기록)" % 말, 걸,
           "미완 항목(입력 빈칸 · 검토 의견)을 가정에서 채운 뒤 " + 돌기말 % (가정말, 깃, "붓기,마감,대조"), 본, 언)
        걸, 영경, 본 = 영문점검확인(마)
        if 마 is not None:
            넣기("영문점검", "%s 마감본의 영문 변환 점검(남은 한글 · 표와 다른 번역 · 이름 · 속성 한글 · 끊긴 링크 0 · 재계산 값 같음)" % 말, 걸,
               "export_en_workbook 점검 글의 칸을 고친다(도구 글이면 scripts/en_workbook_bundle.json · export_en_workbook.py 의 번역, "
               "저자 글이면 가정의 글). 고친 뒤 " + 돌기말 % (가정말, 깃, "마감,대조"), 본, 언)
        if 영경:
            영경보.append({"단계": "마감", "종류": "영문점검", "글": "%s %s" % (말, 영경)})
        걸, 본 = 가정확인(마, 가정, 지금)
        넣기("가정", "%s 워크북이 지금 가정으로 지어졌다(가정 해시 · 엔진 값)" % 말, 걸,
           돌기말 % (가정말, 깃, "엔진,짓기,요약글,붓기,마감,대조"), 본, 언)
        걸, 본 = 대조확인(자, 마감본, 회차, 대조파일 if 언 == "ko" else None)
        넣기("대조", "%s 엔진 대조 어긋남 0(지금 마감본)" % 말, 걸,
           "어긋난 칸은 대조 결과(%s)에 있다. 고친 뒤 " % _상대(자["대조"], 회차) + 돌기말 % (가정말, 깃, "붓기,마감,대조"), 본, 언)
        걸, 본 = 요약글확인(가정경로, 언, 자, 회차)
        낡음 = 영어판낡음(회차) if 언 == "en" else None
        if 걸 and 낡음:                                  # 판정 9회차 H9-2. 까닭이 저자 글이 아니라 영어판을 다시 짓지 않은 것
            걸 = 걸 + [낡음]
            고칠 = "영어판을 다시 짓는다(`--언어 둘다`): " + 돌기말 % (가정말, " --언어 둘다", "요약글,붓기,마감,대조")
        else:
            고칠 = "저자 글(가정의 Narrative%s)을 고치고 " % ("" if 언 == "ko" else " · _raw/요약원고.en.json") + 돌기말 % (가정말, 깃, "요약글,붓기,마감,대조")
        넣기("요약글", "%s 요약 글 관문(불통 0 · 디스크의 글 = 지금 지은 글)" % 말, 걸, 고칠, 본, 언)
        걸, 본 = 붓기확인(자, 마, 회차, 붓기보고파일 if 언 == "ko" else None)
        넣기("붓기", "%s 붓기 보고(빠짐 · 남음 0 · 요약 글이 지금 가정 · 그 언어의 것 · 실린 글 = 디스크의 글)" % 말, 걸,
           돌기말 % (가정말, 깃, "요약글,붓기,마감,대조"), 본, 언)
    미 = [c for c in 조건 if c["판정"] != "통과"]
    # 판정 6회차 E6-1. 회차실행이 보호로 건너뛴 판단 산출 가운데 옛 키트 판(또는 판 미상)인 것. 막지 않고 경보로만 싣는다
    # (갈래 · 사람 판을 일부러 남길 수 있다). 진행판(회차실행이 가정 곁에 쓰는 진행판.json)의 보호 판정에 실린 것을 읽는다
    try:
        판 = _읽기(os.path.join(회차, "진행판.json"))
    except (OSError, ValueError):
        판 = None
    옛경보 = []
    for 단, r in ((판 or {}).get("단계") or {}).items() if isinstance(판, dict) else []:
        x = (r.get("마지막판정") if isinstance(r.get("마지막판정"), dict) else r) if isinstance(r, dict) else {}
        if x.get("상태") == "보호" and isinstance(x.get("옛판"), dict) and x["옛판"].get("글"):
            옛경보.append({"단계": 단, "종류": x["옛판"].get("종류"), "글": x["옛판"]["글"]})
    옛경보 += 영경보
    return {"형식": 형식, "만든때": datetime.datetime.now().replace(microsecond=0).isoformat(), "판정": "미통과" if 미 else "통과",
            "가정": {"파일": 가정말, "해시": 지금}, "언어": 볼언어, "조건수": len(조건), "미통과수": len(미), "조건": 조건, "경보": 옛경보}


def 본말(언어):
    """머리 줄의 본 판. 영문판 키트의 ko 워크북은 마감에서 영문으로 바뀌므로 「본 언어 ko」 대신 판 이름을 적는다."""
    if _판 == "en":
        return "본 판 %s" % " · ".join(언어말.get(x, x) for x in 언어)
    return "본 언어 %s" % " · ".join(언어)


def 글(결):
    L = ["납품 관문: %s (조건 %d 가운데 미통과 %d)" % (결["판정"], 결["조건수"], 결["미통과수"]),
         "  가정 %s (해시 %s…) · %s · %s" % (결["가정"]["파일"], 결["가정"]["해시"][:12], 본말(결["언어"]), 결["만든때"])]
    for c in 결["조건"]:
        L.append("[%s] %s%s" % (c["판정"], c["이름"], ("  (%s)" % c["본것"]) if c["본것"] and c["판정"] == "통과" else ""))
        for x in c["까닭"]:
            L.append("    까닭: %s" % x)
        if c["고칠자리"]:
            L.append("    고칠 자리: %s" % c["고칠자리"])
    for x in 결.get("경보") or []:                                   # 판정 6회차 E6-1. 막지 않는 경보(옛 키트 판 판단 산출)
        L.append("[%s] %s" % ("참고" if x.get("종류") == "사람확정" else "경보", x["글"]))
    L.append("판정: %s%s" % (결["판정"], "" if 결["판정"] == "통과" else ". 이 관문은 막기만 한다. 값은 고치지 않는다"))
    return "\n".join(L)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(allow_abbrev=False, description="납품 관문: 워크북을 내보내기 전에 납품 조건을 한곳에서 본다")
    ap.add_argument("가정")
    ap.add_argument("--언어", default=None, choices=("ko", "en", "둘다"), help="꼭 볼 언어. 비우면 한국어판과, 지은 흔적이 있는 언어")
    ap.add_argument("--자체검사", default=None, help="자체검사 결과 파일(주면 다시 돌리지 않고 그 요약 줄을 읽는다)")
    ap.add_argument("--대조", default=None, help="한국어판 대조 결과 파일(기본 _raw/대조.txt)")
    ap.add_argument("--붓기보고", default=None, help="한국어판 붓기 보고 파일(기본 짓기/붓기보고.txt)")
    ap.add_argument("--모순", default=None, help="모순 장부(기본 _raw/모순장부.json)")
    ap.add_argument("--출력", default=None, help="산출 JSON(기본 가정 곁 _raw/납품관문.json. 글은 같은 이름의 .txt)")
    ap.add_argument("--보기", action="store_true", help="쓰지 않고 화면에만")
    a = ap.parse_args(argv)
    try:
        결 = 보기(a.가정, a.언어, a.자체검사, a.대조, a.붓기보고, a.모순)
    except (OSError, ValueError) as e:
        print("입력 오류: 가정을 못 읽었습니다: %s" % e)
        return 입력오류
    낸글 = 글(결)
    print(낸글)
    if not a.보기:
        곳 = a.출력 or os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw", "납품관문.json")
        os.makedirs(os.path.dirname(os.path.abspath(곳)), exist_ok=True)
        with io.open(곳, "w", encoding="utf-8", newline="\n") as f:
            json.dump(결, f, ensure_ascii=False, indent=1)
            f.write("\n")
        with io.open(os.path.splitext(곳)[0] + ".txt", "w", encoding="utf-8", newline="\n") as f:
            f.write(낸글 + "\n")
    return 통과 if 결["판정"] == "통과" else 발견


if __name__ == "__main__":
    sys.exit(main())
