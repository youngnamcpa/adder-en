# -*- coding: utf-8 -*-
"""듀엣투자자: 개인투자자용 듀엣 문서(묻고 답하는 HTML 한 장)를 가정 JSON 과 엔진 결과만으로 짓고 검사한다.

    python -X utf8 스크립트/듀엣투자자.py 가정.json [-o 듀엣_투자자.html]
    python -X utf8 스크립트/듀엣투자자.py 가정.json --검사 듀엣_투자자.html      # 이미 지은 문서를 다시 검사만

무엇을 쓰나
    세 시나리오 주당가치가 왜 이렇게 나왔는지를 묻는 이와 답하는 이의 대화로 푼다. 주제는 일곱이다.
    매출 동인 · 종가가 기대하는 것(역산) · 시나리오를 나누는 손잡이 셋 · 할인율 · 영구가치 비중 · 위험 신호 · 사람 판단이 남은 자리.
    주제마다 이론 카드(공개된 교과서 개념을 짧게 풀어 쓴 글과 실제 서지)를 붙이고, 끝에 투자 권유가 아님 · 한계 · 사람 판단 고지를 붙인다.

숫자 규칙
    문서의 숫자는 모두 장부(`<출력>.장부.json`)에 키로 적힌다. 키는 엔진 결과 · 가정 칸 · 엔진 손잡이(엔진/민감도.py) · 역산(역산.py) ·
    자체검사 · 넘긴몫 장부를 가리킨다. 이 파일은 숫자를 만들지 않고 키를 풀어 찍기만 한다. 고정 글(설정 파일)에는 숫자가 없다.
    종가(원천 99)가 없으면 역산 주제를 비우고 그렇다고 적는다. 예시 가격을 만들지 않는다.

검사(쓰기 전에 돌고 `--검사` 로 따로도 돈다)
    ① 장부의 키를 같은 가정으로 엔진을 새로 돌려 다시 풀고 값(상대 1e-9) · 찍은 글이 같은가, 그 글이 문서에 있는가
    ② 문서의 보이는 글에서 장부 글을 뺀 뒤 숫자가 하나도 남지 않는가(서지 줄은 설정의 서지와 글자까지 같아야 하고 숫자 검사에서 뺀다)
    ⑤ 같은 가정 · 엔진으로 다시 지은 판과 글자까지 같은가(자리 차례와 머리말 포함). 스타일 content · 제목 · 속성 글에 숫자 · 권유가 없는가
    ③ 문체: 문체검사규칙.json 의 끝맺음(H1) · 길이(H2) · 금칙과 권유(H7) · 맞춤법(H30)은 오류, 숫자 수(H3) · 대체어(H12) · 「값」 홀로(H18) · 「약」(H21)은 경보.
       em-dash · 화살표 · 이모지 · 레터인터랙티브 금지어 · 내부어는 오류
    ④ 장부의 가정 해시 = 지금 가정 파일
    하나라도 오류면 파일을 쓰지 않고 종료 코드 1. 입력을 못 읽으면 2.

이 파일에는 회사 · 업종 이름과 판단값이 없다. 판단값은 가정 JSON 에만 있다.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import html
import importlib
import io
import json
import math
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                            # noqa: BLE001
    pass

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)

import dcf엔진  # noqa: E402
import 레터  # noqa: E402
import 레터이야기  # noqa: E402
import 역산 as _역산  # noqa: E402
from 기간축 import 기간축  # noqa: E402

민 = importlib.import_module("엔진.민감도")

try:
    from 종료코드 import 통과, 발견, 입력오류  # noqa: E402
except Exception:                                            # noqa: BLE001
    통과, 발견, 입력오류 = 0, 1, 2

형식 = "듀엣투자자 1"
설정경로 = os.path.join(여기, "듀엣투자자설정.json")
문체규칙경로 = os.path.join(여기, "문체검사규칙.json")
시나리오들 = ("비관", "기준", "낙관")
구분금액줄 = {1: "13", 2: "21", 3: "27", 4: "33", 5: "39", 6: "44"}
수말 = {1: "한", 2: "두", 3: "세", 4: "네", 5: "다섯", 6: "여섯", 7: "일곱", 8: "여덟", 9: "아홉", 10: "열"}
_이모지 = re.compile("[\\U0001F300-\\U0001FAFF\\u2600-\\u27BF\\uFE0F]")


def _금지어():
    try:
        return tuple(importlib.import_module("레터인터랙티브").금지어)
    except Exception:                                        # noqa: BLE001
        return ("적정가치", "적정 가치", "목표주가", "목표 주가", "저평가", "고평가", "매수", "매도", "상승 여력", "상승여력")


def _n(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return float(v) if math.isfinite(v) else None


def 설정읽기():
    return json.load(io.open(설정경로, encoding="utf-8"))


# ══════════════════════════════════════════════════════════════════ 이름 다듬기(가정에서 온 글: 장부의 「글」 키로 다시 푼다)

_날짜꼴 = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_해꼴 = re.compile(r"^\d{4}(?:년| 회계연도)$")
# 이름 칸에서 막는 숫자: 단위 · 배수 · 기간이 붙은 값 꼴(1라인 · HBM3E · 5G 같은 식별자 숫자는 그대로 둔다)
_값꼴숫자 = re.compile(r"\d[\d,.]*\s?(?:%|퍼센트|원|달러|엔|유로|배|년|개월|조|억|만|천)")


def 이름다듬기(s, 괄호뺌=True):
    s = "%s" % (s or "")
    if 괄호뺌:
        s = re.sub(r"\s*\([^()]*\)", "", s)
    s = re.sub("\\s*[\u2014\u2013\u2192]\\s*", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _받침(말):
    for ch in reversed(re.sub(r"<[^>]+>", "", "%s" % 말)):
        코 = ord(ch) - 0xAC00
        if 0 <= 코 <= 11171:
            return 코 % 28
        if ch.isalpha():
            return 0 if ch.lower() in "aeiouy" else 1
        if ch.isdigit():
            return 0 if ch in "2459" else 1
    return 0


def 을(말):
    return 말 + ("을" if _받침(말) else "를")


def 은(말):
    return 말 + ("은" if _받침(말) else "는")


def 이가(말):
    return 말 + ("이" if _받침(말) else "가")


def 와(말):
    return 말 + ("과" if _받침(말) else "와")


def 해말(기간ID, 결산월):
    n = "".join(c for c in "%s" % 기간ID if c.isdigit())[:4]
    if len(n) != 4:
        return "%s" % 기간ID
    return "%s년" % n if 결산월 == 12 else "%s 회계연도" % n


# ══════════════════════════════════════════════════════════════════ 셈터: 장부 키를 푼다(짓기와 검사가 같은 함수를 새 사본으로 부른다)

class 셈터:
    def __init__(self, 가정, 가정경로):
        self.g = 가정
        self.p = os.path.abspath(가정경로)
        self.메타 = 가정.get("메타") or {}
        self.구 = 가정.get("구조") or {}
        self._R, self._홀로, self._움 = {}, {}, {}
        self._역산 = None
        self._검사 = None
        self._표1 = None
        self.경보 = []
        ax = 기간축(가정)
        self.실적 = [ax.ID[i] for i in ax.실적]
        self.예측 = [ax.ID[i] for i in ax.예측]
        self.결산월 = int(_n((가정.get("기간") or {}).get("결산월")) or 12)
        연간 = [x for x in self.실적 if re.match(r"^FY\d{4}A$", "%s" % x)]
        self.실적연 = 연간 or list(self.실적)
        self.예측연 = [x for x in self.예측 if re.match(r"^FY\d{4}E$", "%s" % x)] or list(self.예측)

    def R(self, 시):
        if 시 not in self._R:
            self._R[시] = dcf엔진.계산(self.g, 시)
        return self._R[시]

    def 표1(self):
        """엔진 민감도 표 Ⅰ(WACC × 영구성장률 · 기준 시나리오). 레터 1절 민감도 표 · 첫 화면 할인율 줄과 같은 함수(`엔진.민감도.표다섯`)다."""
        if self._표1 is None:
            self._표1 = 민.표다섯(self.g, "기준").get("표1") or {}
        return self._표1

    def 종가열(self):
        return self.실적[-1]

    def 종가(self):
        return _n(((self.g.get("원천") or {}).get("99") or {}).get(self.종가열()))

    def 역산결과(self):
        if self._역산 is None:
            self._역산 = _역산.풀기(copy.deepcopy(self.g), self.종가())
        return self._역산

    def 검사결과(self):
        if self._검사 is None:
            검 = importlib.import_module("자체검사")
            self._검사 = 검.검사결과(self.g, None, 복사=True, 가정경로=self.p)
        return self._검사

    def 보정(self):
        """매출 성장 답(Q2)의 기저율 보정 네 줄(`기저율보정.레터요약` · 엔진을 다시 돌려 센다). 사람 답이 없으면 None."""
        if not hasattr(self, "_보정"):
            import 기저율보정 as _보                          # noqa: PLC0415
            self._보정 = _보.레터요약(self.g, self.p)
        return self._보정

    def 답적용(self, 키):
        """질문 답 칸 하나가 이번 값에 쓰였나(`판단모형.답적용` · 질문 화면 · 레터와 같은 함수 · 판단 기록의 적용 상태)."""
        import 판단모형 as _판모                               # noqa: PLC0415
        return _판모.답적용(self.p, 키)

    def 정한것(self):
        """「ADDER 가 정한 것」 요약(`판단모형.정한것요약` · 레터와 같은 함수). 장부가 없으면 None."""
        if not hasattr(self, "_정한것"):
            try:
                import 판단모형 as _판모                       # noqa: PLC0415
                self._정한것 = _판모.정한것요약(self.g, self.p)
            except Exception:                                # noqa: BLE001
                self._정한것 = None
        return self._정한것

    def 넘긴몫(self):
        q = os.path.join(os.path.dirname(self.p), "_raw", "넘긴몫.json")
        if not os.path.isfile(q):
            return None
        try:
            return json.load(io.open(q, encoding="utf-8"))
        except Exception:                                    # noqa: BLE001
            return None

    def 판단번호(self):
        """근거 첫 칸이 「[판단]」 으로 시작하는 가정 번호(차례대로)."""
        낸 = []
        for k, v in (self.g.get("근거") or {}).items():
            첫 = v[0] if isinstance(v, list) and v else v
            if isinstance(첫, str) and 첫.strip().startswith("[판단]"):
                낸.append("%s" % k)
        return sorted(낸, key=lambda x: (len(x), x))

    def 가정이름(self, 번):
        return 이름다듬기(레터.가정이름(번, self.구) or "")

    def 풀기(self, 키):
        종 = 키[0]
        if 종 == "요약":
            return _n(self.R(키[1])["요약"].get(키[2]))
        if 종 == "줄":
            return _n(((self.R(키[1]).get(키[2]) or {}).get(키[3]) or {}).get(키[4]))
        if 종 == "WACC":
            return _n(((self.R(키[1]).get("WACC") or {}).get(키[2]) or {}).get(키[3]))
        if 종 == "원천":
            return _n(((self.g.get("원천") or {}).get(키[1]) or {}).get(키[2]))
        if 종 == "상수":
            return float(키[1])
        if 종 == "÷":
            a, b = self.풀기(키[1]), self.풀기(키[2])
            return None if a is None or not b else a / b
        if 종 == "−":
            a, b = self.풀기(키[1]), self.풀기(키[2])
            return None if a is None or b is None else a - b
        if 종 == "절댓값":
            a = self.풀기(키[1])
            return None if a is None else abs(a)
        if 종 == "증가":                                     # 연평균 증가율: (끝 ÷ 처음) ^ (1 ÷ 해 수) − 1
            a, b = self.풀기(키[1]), self.풀기(키[2])
            return None if not a or not b or a / b <= 0 else (a / b) ** (1.0 / float(키[3])) - 1.0
        if 종 == "최소" or 종 == "최대":
            vs = [self.풀기(k) for k in 키[1]]
            vs = [v for v in vs if v is not None]
            return (min(vs) if 종 == "최소" else max(vs)) if vs else None
        if 종 == "홀로":                                     # 번들만 그 시나리오 값으로 옮긴 기준 판의 주당가치(레터와 같은 함수)
            k = (키[1], tuple(키[2]))
            if k not in self._홀로:
                self._홀로[k] = _n(dcf엔진.계산(레터이야기.홀로가정(self.g, list(키[2]), 키[1]), "기준")["요약"]["주당가치"])
            return self._홀로[k]
        if 종 == "민표1":                                    # ("민표1", "값", i, j) · ("민표1", "가로값", j). 엔진 민감도 표 Ⅰ 의 칸
            t = self.표1()
            try:
                return _n(t["값"][int(키[2])][int(키[3])]) if 키[1] == "값" else _n(t[키[1]][int(키[2])])
            except (KeyError, IndexError, TypeError):
                return None
        if 종 == "손잡이폭":
            return _n(민.손잡이풀기(키[1], self.g).get("폭"))
        if 종 == "움직임":                                   # 엔진 손잡이를 폭 × 배만큼 옮긴 기준 판의 요약 칸
            k = (키[1], 키[2])
            if k not in self._움:
                h = 민.손잡이풀기(키[1], self.g)
                self._움[k] = dcf엔진.계산(민.움직이기(self.g, h, h["폭"] * float(키[2]), "기준"), "기준")["요약"]
            return _n(self._움[k].get(키[3]))
        if 종 == "역산":
            for a in self.역산결과()["축"]:
                if a.get("이름") == 키[1]:
                    return _n(a.get(키[2]))
            return None
        if 종 == "검사":
            return float(self.검사결과()[키[1]])
        if 종 == "판단수":
            return float(len(self.판단번호()))
        if 종 == "넘긴몫":
            n = self.넘긴몫() or {}
            return float(((n.get("요약") or {}).get(키[1])) or 0)
        if 종 == "보정":
            return _n((self.보정() or {}).get(키[1]))
        if 종 == "정한것":                                     # ("정한것", 카드, 칸) · ("정한것", "기준") = 기준 주당가치
            import 판단모형 as _판모                           # noqa: PLC0415
            if 키[1] == "기준":
                return _n((self.정한것() or {}).get("주당가치"))
            return _n(_판모.정한것줄(self.정한것(), 키[1])[키[2]])
        if 종 == "글":
            return self.글(키[1:])
        raise KeyError("모르는 장부 키: %r" % (키,))

    def 글(self, 키):
        """가정에서 온 자유글을 문서에 싣는 꼴로. 날짜는 YYYY-MM-DD 꼴만. 이름 칸은 그대로 싣는다(1라인 · HBM3E 같은 식별자).
        이름에 값 꼴 숫자(단위 · 배수가 붙은 수)가 들면 검사가 오류로 막는다."""
        종 = 키[0]
        v = self._글원(키)
        if 종 == "평가기준일":
            return v if _날짜꼴.match(v) else "확인 불가"
        if 종 == "종가일":
            return v if _날짜꼴.match(v) else self.글(("평가기준일",))
        if 종 == "해":
            return v
        return v or "이름 확인 불가"

    def _글원(self, 키):
        종 = 키[0]
        if 종 == "회사":
            return 이름다듬기(self.메타.get("회사명"), 괄호뺌=False)
        if 종 == "평가기준일":
            return "%s" % (self.메타.get("평가기준일") or "")
        if 종 == "종가일":
            근 = ((self.g.get("원천근거") or {}).get("99") or [None, ""])
            return ("%s" % (근[1] if len(근) > 1 and 근[1] else "")).strip() or "%s" % (self.메타.get("평가기준일") or "")
        if 종 == "해":
            return 해말(키[1], self.결산월)
        if 종 == "구분":
            x = next((x for x in self.구.get("매출구분") or [] if "%s" % x.get("번호") == "%s" % 키[1]), {})
            return 이름다듬기(x.get(키[2]) or "", 괄호뺌=(키[2] != "이름"))
        if 종 == "가정이름":
            return self.가정이름(키[1])
        if 종 == "역산축":
            return 이름다듬기(키[1])
        if 종 == "보정글":
            return "%s" % ((self.보정() or {}).get(키[1]) or "")
        if 종 == "정한것글":                                   # ("정한것글", 카드, 칸) 칸 = 이름 · 번호 · 강도 · 갈래 · 문구
            import 판단모형 as _판모                           # noqa: PLC0415
            x = _판모.정한것줄(self.정한것(), 키[1])
            if 키[2] == "문구":                               # 규칙표 틀 + 문구값으로 다시 짓는다(`판단모형.정한것요약` 이 지금 가정으로 규칙을 다시 돌린 문구값)
                import 용어                                    # noqa: PLC0415
                return 용어.화면글(_판모.문구짓기(x.get("틀") or "", x.get("문구값") or {}))   # 틀의 내부말도 화면말로(워크북 18번 시트 · 레터와 같은 말)
            if 키[2] == "경보":                               # 권장을 가정에 옮기지 못한 까닭(레터 부록 E 와 같은 글)
                import 용어                                    # noqa: PLC0415
                return " ".join(용어.화면글(w) for w in x.get("경보") or [])
            v = "%s" % (x.get(키[2]) or "")
            if 키[2] == "갈래" and v in ("정하지 못함", "멈춤", "확인 실패"):      # 레터 부록 E 와 같은 한 꼴
                return {"정하지 못함": "규칙이 권장만 내 보류", "멈춤": "자료가 없어 보류", "확인 실패": "확인하지 못해 보류"}[v]
            if 키[2] in ("이름", "갈래"):                      # 쉬운 말: 카드 이름 · 판정 갈래를 화면말로(내부 값은 장부 요약에 그대로)
                import 용어                                    # noqa: PLC0415
                v = 용어.화면값(v)
            return v
        raise KeyError("모르는 글 키: %r" % (키,))

    def 꼴글(self, v, 꼴):
        if 꼴 == "글":
            return "%s" % v
        if v is None:
            raise ValueError("값이 없다")
        if 꼴 == "주당":
            u = ("%s" % (self.메타.get("주당단위") or "원")).strip()
            return ("%s%s" % (format(v, ",.0f"), u)) if u in ("원", "엔", "KRW", "JPY") else ("%s%s" % (format(v, ",.2f"), u))
        if 꼴 == "금액":
            return 금액글(v, ("%s" % (self.메타.get("금액단위") or "")).strip())
        if 꼴 == "퍼0":
            return "%.0f%%" % (v * 100)
        if 꼴 == "퍼1":
            return "%.1f%%" % (v * 100)
        if 꼴 == "퍼2":
            return "%.2f%%" % (v * 100)
        if 꼴 == "증1":
            return "%+.1f%%" % (v * 100)
        if 꼴 == "폭":
            return ("%.2f" % (v * 100)).rstrip("0").rstrip(".") + "%p"
        if 꼴 == "수2":
            return "%.2f" % v
        if 꼴 == "배2":
            return "%.2f배" % v
        if 꼴 == "해1":
            return "%+.1f년" % v
        if 꼴 == "건":
            return "%d건" % int(round(v))
        if 꼴 == "개":
            return "%d개" % int(round(v))
        raise ValueError("모르는 꼴: %s" % 꼴)


def 금액글(v, 단위):
    s, a = ("-" if v < 0 else ""), abs(v)
    억 = {"백만원": a / 100.0, "억원": a, "천원": a / 1e5, "원": a / 1e8}.get(단위)
    if 억 is not None:
        if 억 >= 10000:
            return "%s%s조 원" % (s, format(억 / 10000, ",.1f"))
        if 억 >= 1:
            return "%s%s억 원" % (s, format(억, ",.0f"))
        return "%s%s만 원" % (s, format(억 * 10000, ",.0f"))
    if 단위 == "백만달러":
        return "%s%s억 달러" % (s, format(a / 100.0, ",.1f" if a < 10000 else ",.0f"))
    return "%s%s%s" % (s, format(a, ",.0f"), 단위)


# ══════════════════════════════════════════════════════════════════ 장부: 짓는 쪽이 숫자를 찍는 유일한 길

class 장부:
    def __init__(self, 셈):
        self.셈 = 셈
        self.줄 = []

    def 수(self, 키, 꼴):
        v = self.셈.풀기(키)
        글 = self.셈.꼴글(v, 꼴)
        self.줄.append({"키": list(키), "꼴": 꼴, "값": v, "글": 글})
        return '<span data-k="%d">%s</span>' % (len(self.줄) - 1, html.escape(글))

    def 글(self, *키):
        return self.수(("글",) + tuple(키), "글")


# ══════════════════════════════════════════════════════════════════ 짓기

def _말(화자, 글들):
    몸 = "".join("<p>%s</p>" % g for g in 글들 if g)
    이름 = "묻는 이" if 화자 == "묻" else "답하는 이"
    return '<div class="말 %s"><span class="화자">%s</span>%s</div>' % ("묻" if 화자 == "묻" else "답", 이름, 몸)


def _카드(설정, 키, 쓴서지):
    c = 설정["이론"][키]
    for s in c["참고"]:
        if s not in 쓴서지:
            쓴서지.append(s)
    참 = ", ".join(설정["서지"][s].split(" (")[0] for s in c["참고"])
    return ('<aside class="카드"><div class="카드머리">참고 이론</div><h4>%s</h4>%s<p class="참고">참고 문헌: %s</p></aside>'
            % (html.escape(c["제목"]), "".join("<p>%s</p>" % html.escape(t) for t in c["글"]), html.escape(참)))


def _표(머리, 줄들):
    th = "".join("<th>%s</th>" % h for h in 머리)
    tr = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in 줄들)
    return '<div class="표틀"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, tr)


def _문장들(글):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", "%s" % (글 or "")) if s.strip()]


def 서사문장(셈, 칸들, 최대, 문체):
    """가정의 Narrative 글에서 숫자 · 자리표가 없고 문체 오류가 없는 문장만 고른다(작가 글을 고치지 않는다)."""
    낸 = []
    n = 셈.g.get("Narrative") or {}
    for 칸 in 칸들:
        for s in _문장들(n.get(칸) if isinstance(n.get(칸), str) else ""):
            if re.search(r"\d|\{|\}", s) or 문장오류(s, 문체) or 문장경보(s, 문체) or _자유글걸림(s):
                continue
            낸.append(s)
            if len(낸) >= 최대:
                return 낸
    return 낸


def 짓기(가정, 가정경로, 설정=None):
    설정 = 설정 or 설정읽기()
    문체 = 문체규칙()
    셈 = 셈터(가정, 가정경로)
    장 = 장부(셈)
    e = html.escape
    쓴서지 = []
    주제 = []
    시 = 시나리오들
    끝실 = 셈.실적연[-1]
    끝예 = 셈.예측연[-1]
    첫예 = 셈.예측연[0]
    해수 = int(끝예[2:6]) - int(끝실[2:6]) if re.match(r"FY\d{4}", 끝실) and re.match(r"FY\d{4}", 끝예) else max(1, len(셈.예측연))
    pps = {s: ("요약", s, "주당가치") for s in 시}
    종가 = 셈.종가()

    # ── 머리
    머리칸 = "".join('<div class="값칸%s"><div class="값이름">%s 시나리오</div><div class="값수">%s</div></div>'
                    % (" 기준칸" if s == "기준" else "", s, 장.수(pps[s], "주당")) for s in 시)
    if 종가:
        머리칸 += '<div class="값칸 종가칸"><div class="값이름">종가 %s</div><div class="값수">%s</div></div>' % (장.글("종가일"), 장.수(("원천", "99", 셈.종가열()), "주당"))

    할인율한줄 = ""                                           # 첫 화면 민감도 한 줄(레터 첫 화면 결론 표와 같은 칸 · 새로 셈하지 않는다)
    if 설정.get("할인율한줄"):
        import 레터1부 as _P1                                 # noqa: PLC0415
        자 = _P1.할인율폭자리(셈.표1())
        if 자:
            i0, 열 = 자
            값키 = [("민표1", "값", i0, j) for j in 열]
            할인율한줄 = ('<p class="민감도한줄">할인율 가정 하나만 %s~%s로 바꿔도 기준 시나리오 주당가치는 %s~%s 사이를 움직입니다. '
                       '다른 가정은 그대로 두고 계산했습니다.</p>'
                       % (장.수(("민표1", "가로값", 열[0]), "퍼2"), 장.수(("민표1", "가로값", 열[-1]), "퍼2"),
                          장.수(("최소", 값키), "주당"), 장.수(("최대", 값키), "주당")))
        else:
            셈.경보.append("첫 화면 할인율 한 줄: 엔진 민감도 표 Ⅰ 의 기준 줄에 셈이 선 칸이 둘 미만이라 싣지 않았다")

    # ── 1. 매출 동인
    구분들 = [x for x in 셈.구.get("매출구분") or [] if isinstance(x, dict) and not x.get("상위")]
    줄들 = []
    for x in 구분들:
        s번 = int(x.get("번호") or 0)
        줄 = 구분금액줄.get(s번)
        몫 = 셈.풀기(("÷", ("줄", "기준", "4.Sales", 줄, 끝실), ("줄", "기준", "2.DCF", "11", 끝실))) if 줄 else None
        이름 = 장.글("구분", s번, "이름")
        if x.get("경로") == "수준":
            량글 = 장.글("구분", s번, "판매량명칭") if 셈.글(("구분", s번, "판매량명칭")) else "판매량"
            가글 = 장.글("구분", s번, "판매단가명칭") if 셈.글(("구분", s번, "판매단가명칭")) else "판매단가"
            설명 = "%s에 %s 곱해 매출을 세웁니다." % (량글, 을(가글))
            if x.get("단가경로") == "수렴":
                설명 += " 판매단가는 정한 해까지 유지된 뒤 정상 수준으로 돌아간다고 봅니다."
        elif s번 == 6:
            설명 = "증가율 하나로 해마다 늘려 갑니다."
        else:
            설명 = "판매량 증가율과 판매단가 변동률을 해마다 정해 매출을 늘려 갑니다."
        몫글 = ("%s 매출의 %s를 차지했습니다. " % (장.글("해", 끝실), 장.수(("÷", ("줄", "기준", "4.Sales", 줄, 끝실), ("줄", "기준", "2.DCF", "11", 끝실)), "퍼1"))
               if 몫 is not None and 몫 > 0 else "")
        줄들.append("<li><strong>%s</strong> %s%s</li>" % (이름, 몫글, 설명))
    매출0 = ("줄", "기준", "2.DCF", "11", 끝실)
    매출N = ("줄", "기준", "2.DCF", "11", 끝예)
    률0 = ("÷", ("줄", "기준", "2.DCF", "15", 끝실), 매출0)
    답 = ["%s의 매출은 %s 구분으로 나눠 추정했습니다." % (장.글("회사"), 수말.get(len(구분들), "여러")) if len(구분들) > 1 else "%s의 매출은 한 구분으로 추정했습니다." % 장.글("회사")]
    답2 = ["기준 시나리오에서 매출은 %s %s에서 %s %s까지 바뀝니다." % (장.글("해", 끝실), 장.수(매출0, "금액"), 장.글("해", 끝예), 장.수(매출N, "금액")),
          "연평균으로 보면 %s입니다." % 장.수(("증가", 매출N, 매출0, 해수), "퍼1"),
          "영업이익률은 %s %s였고, 영구기간에는 %s입니다." % (장.글("해", 끝실), 장.수(률0, "퍼1"), 장.수(("요약", "기준", "영구기간영업이익률"), "퍼1"))]
    이야기 = 서사문장(셈, ("정체성", "우위"), 3, 문체)
    표1 = _표(["시나리오", "%s 매출" % 장.글("해", 끝예), "영구기간 영업이익률"],
             [[s, 장.수(("줄", s, "2.DCF", "11", 끝예), "금액"), 장.수(("요약", s, "영구기간영업이익률"), "퍼1")] for s in 시])
    몸 = (_말("묻", ["이 회사는 무엇으로 돈을 법니까?"])
         + _말("답", 답) + '<ul class="구분">%s</ul>' % "".join(줄들)
         + _말("답", 답2)
         + (_말("답", ["평가자는 회사를 이렇게 설명했습니다."] + [e(s) for s in 이야기]) if 이야기 else "")
         + _말("묻", ["세 시나리오의 매출은 얼마나 다릅니까?"])
         + _말("답", ["마지막 예측 해의 매출과 영구기간 영업이익률을 시나리오별로 놓았습니다.", "매출은 물량과 가격의 곱입니다. 어느 쪽이 움직이는지가 시나리오를 나눕니다."]) + 표1)
    보 = 셈.보정()
    if 보 and 보.get("사람값") is not None:                 # 매출 성장 답(Q2)과 기저율 보정(설계 2-3 네 줄)
        보답 = ["매출 성장 답은 연 %s입니다." % 장.수(("보정", "사람값"), "퍼1"),
              "%s에서 다섯 해 매출 성장의 중앙은 %s입니다." % (장.글("보정글", "부류말"), 장.수(("보정", "q50"), "퍼1"))]
        적 = 셈.답적용("매출성장")                           # 「답을 썼다」 는 판단 기록의 적용 상태가 「씀」 일 때만(질문 화면 · 레터와 같은 출처)
        if 적["씀"]:
            if 보.get("선택") == "미적용":
                보답.append("모형은 답을 그대로 썼습니다. 중앙값 쪽으로 당겼다면 연 %s입니다." % 장.수(("보정", "보정값"), "퍼1"))
            else:
                보답.append("모형은 답과 중앙값 사이의 연 %s를 썼습니다." % 장.수(("보정", "보정값"), "퍼1"))
            보답.append("첫 두 해는 회사 가이던스나 최근 세 분기 추세로 잡았습니다.")
            보답.append("주당가치는 모형 값 %s, 답 그대로 %s, 보정 %s입니다." % (장.수(("보정", "V엔진"), "주당"), 장.수(("보정", "V사람"), "주당"),
                                                             장.수(("보정", "V보정"), "주당")))
            묻글 = "매출 성장 답은 모형에 어떻게 들어갔습니까?"
        else:
            보답.append("이 답은 이번 값에 쓰이지 않았습니다." if 적["기록"] else
                      "이 답이 이번 값에 쓰였는지는 판단 기록이 없어 적지 못했습니다.")
            보답.append("주당가치는 모형 값 %s입니다. 답을 그대로 넣었다면 %s, 중앙값 쪽으로 당겨 넣었다면 %s입니다." % (
                장.수(("보정", "V엔진"), "주당"), 장.수(("보정", "V사람"), "주당"), 장.수(("보정", "V보정"), "주당")))
            묻글 = "매출 성장 답은 이번 값에 쓰였습니까?"
        몸 += _말("묻", [묻글]) + _말("답", 보답)
    주제.append(("돈을 버는 방식", 몸, 설정["주제이론"]["매출"]))

    # ── 2. 역산
    if 종가:
        p = ("원천", "99", 셈.종가열())
        v = {s: 셈.풀기(pps[s]) for s in 시}
        if 종가 < v["비관"]:
            위치 = "종가는 비관 시나리오보다 낮습니다. 시장이 이 계산의 비관보다 더 나쁜 경우를 걱정할 수도 있고, 계산이 놓친 약점이 있을 수도 있습니다."
        elif 종가 < v["기준"]:
            위치 = "종가는 비관과 기준 사이에 있습니다. 기준 시나리오보다 낮은 성장이나 이익률을 넣어야 나오는 가격입니다."
        elif 종가 <= v["낙관"]:
            위치 = "종가는 기준과 낙관 사이에 있습니다. 기준 시나리오보다 높은 성장이나 이익률을 넣어야 나오는 가격입니다."
        else:
            위치 = "종가는 낙관 시나리오보다 높습니다. 시장이 더 큰 성장을 기대할 수도 있고, 이 계산의 가정이 회사와 맞지 않을 수도 있습니다."
        차 = 셈.풀기(("−", ("÷", pps["기준"], p), ("상수", 1)))
        답 = ["%s 종가는 %s입니다." % (장.글("종가일"), 장.수(p, "주당")),
             "비관 시나리오는 %s입니다." % 장.수(pps["비관"], "주당"),
             "기준은 %s, 낙관은 %s입니다." % (장.수(pps["기준"], "주당"), 장.수(pps["낙관"], "주당")), 위치]
        if 차 is not None and abs(차) >= 0.005:
            답.append("모형의 기준 주당가치와 종가의 차이는 종가의 %s 크기입니다." % 장.수(("절댓값", ("−", ("÷", pps["기준"], p), ("상수", 1))), "퍼0"))
            답.append("이 차이는 주가가 움직일 방향이나 폭에 대한 예측이 아닙니다. 이 계산의 가정과 시장의 가정이 다르다는 뜻입니다.")
        r = 셈.역산결과()
        축줄 = []
        표준 = {"영구기간 영업이익률": ("영구기간 영업이익률", "퍼1"), "가중평균자본비용 (WACC)": ("할인율(WACC)", "퍼2"),
               "예측기간 매출 증가율 (연 가감)": ("평가기준일 연환산 매출부터의 연평균 매출 증가율" if 셈.실적[-1] != 셈.실적연[-1] else "예측기간 연평균 매출 증가율", "퍼1")}
        for a in r["축"]:
            이름 = a.get("이름")
            if a.get("값") is None:
                continue
            if 이름 in 표준:
                글이름, 꼴 = 표준[이름]
                지금키 = ("역산", 이름, "지금")
                값키 = ("역산", 이름, "값")
                if 이름 == "예측기간 매출 증가율 (연 가감)":
                    지금키, 값키 = ("역산", 이름, "지금"), ("역산", 이름, "내재매출CAGR")
                축줄.append([글이름, 장.수(지금키, 꼴), 장.수(값키, 꼴)])
            elif a.get("유형기본"):
                if a.get("방식") == "배율" and _n(a.get("지금")):
                    축줄.append([장.글("역산축", 이름), "지금 수준", "지금의 %s" % 장.수(("÷", ("역산", 이름, "값"), ("역산", 이름, "지금")), "배2")])
                elif "연도" in 이름 or "(연)" in 이름:
                    축줄.append([장.글("역산축", 이름), "지금 가정", "%s 옮김" % 장.수(("역산", 이름, "가감"), "해1")])
                elif "이익률" in 이름 or "증가율" in 이름:
                    축줄.append([장.글("역산축", 이름), 장.수(("역산", 이름, "지금"), "퍼1"), 장.수(("역산", 이름, "값"), "퍼1")])
        답2 = ["역산은 종가에서 출발해 거꾸로 푸는 방법입니다.", "다른 가정은 기준 시나리오대로 두고 하나만 바꿔 종가가 나오는 지점을 평가 모형으로 찾았습니다."]
        실률 = [("÷", ("줄", "기준", "2.DCF", "15", x), ("줄", "기준", "2.DCF", "11", x)) for x in 셈.실적연]
        답3 = ["%s부터 %s까지 실제 영업이익률은 %s에서 %s 사이였습니다." % (장.글("해", 셈.실적연[0]), 장.글("해", 끝실), 장.수(("최소", 실률), "퍼1"), 장.수(("최대", 실률), "퍼1")),
              "종가가 요구하는 수준과 기준 시나리오 값의 차이는 시장 가격에 필요한 값과 이 평가 가정의 거리입니다.", "이 거리만으로 주가가 맞는지 정하지 않습니다."] if len(셈.실적연) > 1 else []
        몸 = (_말("묻", ["지금 주가는 무엇을 기대하고 있습니까?"]) + _말("답", 답)
             + _말("묻", ["그 가격이 맞으려면 무엇이 필요합니까?"]) + _말("답", 답2)
             + (_표(["바꾸는 가정", "기준 시나리오", "종가가 요구하는 수준"], 축줄) if 축줄 else _말("답", ["가정 하나만 바꿔서는 종가가 나오지 않았습니다."]))
             + (_말("답", 답3) if 답3 else ""))
    else:
        몸 = (_말("묻", ["지금 주가는 무엇을 기대하고 있습니까?"])
             + _말("답", ["가정 파일에 평가기준일 종가가 없어 역산을 하지 않았습니다.", "예시 가격을 만들어 넣지 않았습니다."]))
    주제.append(("주가가 기대하는 것", 몸, 설정["주제이론"]["역산"]))

    # ── 3. 손잡이 셋
    묶음 = 레터.폭포묶음(가정)
    폭 = []
    for 이름, 번들 in 묶음:
        a, b = 셈.풀기(("홀로", "비관", list(번들))), 셈.풀기(("홀로", "낙관", list(번들)))
        if a is not None and b is not None:
            폭.append((abs(b - a), 이름, list(번들)))
    폭.sort(key=lambda t: -t[0])
    셋 = [t for t in 폭 if t[0] > 0][:3]
    갈래말 = {"매출": "매출", "비용": "비용", "재투자": "재투자", "세금": "세금", "영구": "영구기간", "주주가치": "주주가치"}
    몸 = _말("묻", ["비관, 기준, 낙관은 어떤 가정에서 나뉩니까?"])
    같음 = len({round(셈.풀기(pps[s]), 6) for s in 시}) == 1
    if 같음:
        몸 += _말("답", ["세 시나리오의 주당가치가 %s로 모두 같습니다." % 장.수(pps["기준"], "주당"),
                        "이 가정 파일은 시나리오마다 다른 가정을 두지 않았습니다.", "아래 같은 폭 흔들기 표에서 가정의 무게를 볼 수 있습니다."])
    elif 셋:
        줄들 = []
        for _w, 이름, 번들 in 셋:
            nm = 장.글("가정이름", 번들[0]) if 셈.가정이름(번들[0]) else e(이름다듬기(이름))
            갈 = 갈래말.get(레터이야기.절가정(번들[0]) or "", "기타")
            줄들.append([nm, 갈, 장.수(("홀로", "비관", 번들), "주당"), 장.수(("홀로", "낙관", 번들), "주당")])
        첫 = 장.글("가정이름", 셋[0][2][0]) if 셈.가정이름(셋[0][2][0]) else e(이름다듬기(셋[0][1]))
        답 = ["시나리오마다 다르게 둔 가정 가운데 주당가치를 크게 움직이는 것을 골랐습니다.",
             "다른 가정은 기준대로 두고 그 가정 하나만 비관 값이나 낙관 값으로 옮겨 계산했습니다.",
             "주당가치를 가장 크게 움직이는 가정은 %s입니다." % 첫]
        몸 += _말("답", 답) + _표(["가정", "분야", "비관 값으로 옮기면", "낙관 값으로 옮기면"], 줄들)
        몸 += _말("답", ["기준 시나리오 주당가치는 %s입니다." % 장.수(pps["기준"], "주당"), "표의 두 칸 차이가 클수록 그 가정의 근거를 먼저 보아야 합니다."])
    else:
        몸 += _말("답", ["시나리오마다 다르게 둔 가정 가운데 주당가치를 따로 움직이는 가정을 찾지 못했습니다.", "아래 같은 폭 흔들기 표에서 가정의 무게를 볼 수 있습니다."])
    흔 = []
    for 축, 글이름 in (("영구이익률", "영구기간 영업이익률"), ("WACC", "할인율(WACC)"), ("영구성장률", "영구성장률")):
        try:
            셈.풀기(("움직임", 축, -1, "주당가치"))
        except Exception:                                    # noqa: BLE001: 그 손잡이가 서지 않는 가정
            continue
        흔.append(["%s %s" % (글이름, 장.수(("손잡이폭", 축), "폭")), 장.수(("움직임", 축, -1, "주당가치"), "주당"), 장.수(("움직임", 축, 1, "주당가치"), "주당")])
    if 흔:
        몸 += (_말("묻", ["같은 폭으로 흔들면 어느 가정이 더 무겁습니까?"])
              + _말("답", ["시나리오와 별개로 세 가정을 정해진 폭만큼 내리고 올려 계산했습니다."])
              + _표(["가정과 폭", "내릴 때", "올릴 때"], 흔))
    주제.append(("시나리오를 나누는 큰 가정", 몸, 설정["주제이론"]["손잡이"] + ([설정["사이클카드"]] if _사이클(셈, 설정) else [])))

    # ── 4. 할인율
    w = lambda k: ("WACC", "기준", "예측기간", k)            # noqa: E731
    줄들 = [["무위험이자율", 장.수(w("Rf"), "퍼2")], ["시장위험 프리미엄", 장.수(w("ERP"), "퍼2")],
          ["무차입 베타", 장.수(w("베타u"), "수2")], ["차입 반영 베타", 장.수(w("베타l"), "수2")],
          ["자기자본비용", 장.수(w("Ke"), "퍼2")], ["세전 타인자본비용", 장.수(w("Kd"), "퍼2")],
          ["세후 타인자본비용", 장.수(w("Kd세후"), "퍼2")], ["자기자본 비중", 장.수(w("자기자본비중"), "퍼1")],
          ["예측기간 할인율", 장.수(w("WACC"), "퍼2")], ["영구기간 할인율", 장.수(("WACC", "기준", "영구기간", "WACC"), "퍼2")]]
    몸 = (_말("묻", ["할인율은 무엇이고, 왜 이 숫자입니까?"])
         + _말("답", ["할인율은 미래의 돈을 오늘 가치로 바꾸는 비율입니다.",
                     "회사에 돈을 댄 주주와 채권자가 바라는 수익률을 자본 비중으로 평균해 만듭니다.",
                     "기준 시나리오의 예측기간 할인율은 %s입니다." % 장.수(w("WACC"), "퍼2")])
         + _표(["항목", "기준 시나리오"], 줄들)
         + _말("답", ["주주가 바라는 수익률은 %s입니다." % 장.수(w("Ke"), "퍼2"),
                     "무위험이자율 %s에 회사의 시장 위험을 더해 정합니다." % 장.수(w("Rf"), "퍼2"),
                     "베타 %s 이 회사 주가가 시장보다 얼마나 크게 움직이는지를 나타냅니다." % 은(장.수(w("베타l"), "수2")),
                     "할인율이 오르면 먼 미래의 현금이 더 작아지므로 주당가치가 내려갑니다."]))
    주제.append(("할인율", 몸, 설정["주제이론"]["할인율"]))

    # ── 5. 영구가치 비중
    y = lambda k: ("요약", "기준", k)                        # noqa: E731
    비중 = 셈.풀기(y("영구가치비중")) or 0.0
    ron, wac = 셈.풀기(y("영구ROIC")), 셈.풀기(y("영구기간WACC"))
    if ron is not None and wac is not None and abs(ron - wac) < 1e-9:
        성장말 = "영구기간의 새 투자 수익률을 할인율과 같게 두었습니다. 그래서 영구성장률을 바꿔도 주당가치가 늘지 않습니다."
    elif ron is not None and wac is not None and ron > wac:
        성장말 = "영구기간의 새 투자 수익률이 할인율보다 높습니다. 그래서 성장이 주당가치를 더합니다. 그 우위가 오래 이어질 근거가 있어야 합니다."
    else:
        성장말 = "영구기간의 새 투자 수익률이 할인율보다 낮습니다. 이때는 성장할수록 주당가치가 줄어듭니다."
    몸 = (_말("묻", ["영구가치 비중은 무슨 뜻입니까?"])
         + _말("답", ["추정기간이 끝난 뒤의 현금흐름을 한 번에 묶은 것이 영구가치입니다.",
                     "기준 시나리오 영업가치의 %s가 %s 뒤에서 나옵니다." % (장.수(y("영구가치비중"), "퍼1"), 장.글("해", 끝예)),
                     "비중이 클수록 먼 미래를 조금만 다르게 봐도 결과가 크게 바뀝니다."])
         + _말("묻", ["먼 미래는 어떻게 가정했습니까?"])
         + _말("답", ["영구성장률은 %s, 영구기간 할인율은 %s입니다." % (장.수(y("영구성장률"), "퍼2"), 장.수(y("영구기간WACC"), "퍼2")),
                     "새 투자의 수익률은 %s, 재투자율은 %s입니다." % (장.수(y("영구ROIC"), "퍼2"), 장.수(y("재투자율"), "퍼1")),
                     성장말]))
    주제.append(("영구가치 비중", 몸, 설정["주제이론"]["영구"]))

    # ── 6. 위험 신호
    r = 셈.검사결과()
    본 = []
    for 규, _원문 in 경보풀기(r, 설정):
        if 규 not in 본:
            본.append(규)
    목록 = "".join("<li><strong>%s.</strong> %s</li>" % (e(규["제목"]), e(규["뜻"])) for 규 in 본)
    반대 = 서사문장(셈, ("그러나",), 3, 문체)
    덧 = []
    if 셈.풀기(pps["비관"]) is not None and 셈.풀기(pps["비관"]) <= 0:
        덧.append("비관 시나리오에서는 주주 몫이 영 이하로 계산됩니다.")
    if 비중 >= 설정["영구비중경보"]:
        덧.append("영구가치 비중이 높아 먼 미래 가정에 크게 기대는 계산입니다.")
    몸 = (_말("묻", ["이 계산에서 조심해서 볼 신호가 있습니까?"])
         + _말("답", ["평가 도구의 자체 점검은 오류 %s, 경보 %s을 냈습니다." % (장.수(("검사", "오류수"), "건"), 장.수(("검사", "경보수"), "건")),
                     "오류가 남은 계산은 참고로만 읽는 것이 좋습니다." if r["오류수"] else "계산 오류는 없습니다. 계산이 맞다는 뜻이지 가정이 맞다는 뜻은 아닙니다.",
                     "경보 가운데 투자자가 알면 좋은 것을 풀어 적었습니다." if 본 else "경보 가운데 투자자에게 따로 알릴 것은 없습니다."] + 덧)
         + ('<ul class="신호">%s</ul>' % 목록 if 목록 else "")
         + (_말("답", ["평가자가 스스로 적은 반대 이야기는 이렇습니다."] + [e(s) for s in 반대]) if 반대 else ""))
    주제.append(("위험 신호", 몸, 설정["주제이론"]["위험"] + ([설정["사이클카드"]] if ({규["기호"] for 규 in 본} & set(설정["사이클경보기호"])) and not _사이클(셈, 설정) else [])))

    # ── 7. 사람 판단
    판단 = 셈.판단번호()
    중요 = []
    틀림 = [("%s" % b) for b in (((가정.get("Narrative") or {}).get("틀림") or {}).get("가정") or [])]
    손 = [b for t in 셋 for b in t[2]]
    for b in 틀림 + 손 + 판단:
        if b in 판단 and b not in 중요 and 셈.가정이름(b):
            중요.append(b)
    중요 = 중요[:5]
    답 = ["가정 근거에 판단으로 표시된 칸은 %s입니다." % 장.수(("판단수",), "개")]
    if 중요:
        답.append("그 가운데 주당가치를 크게 움직이거나 평가자가 틀릴 수 있다고 적은 칸은 아래와 같습니다.")
    n = 셈.넘긴몫()
    if n and (n.get("요약") or {}).get("미결"):
        답.append("아직 사람이 정하지 않은 항목은 %s입니다." % 장.수(("넘긴몫", "미결"), "건"))
    틀림글 = [s for s in _문장들(((가정.get("Narrative") or {}).get("틀림") or {}).get("길") or "") if not re.search(r"\d|\{|\}", s) and not 문장오류(s, 문체) and not 문장경보(s, 문체) and not _자유글걸림(s)][:3]
    판표 = _표(["판단으로 정한 가정", "분야"], [[장.글("가정이름", b), 갈래말.get(레터이야기.절가정(b) or "", "기타")] for b in 중요]) if 중요 else ""
    점검 = [["매출", 장.수(("줄", "기준", "2.DCF", "11", 끝실), "금액")] + [장.수(("줄", s, "2.DCF", "11", 첫예), "금액") for s in 시],
          ["영업이익률", 장.수(률0, "퍼1")] + [장.수(("÷", ("줄", s, "2.DCF", "15", 첫예), ("줄", s, "2.DCF", "11", 첫예)), "퍼1") for s in 시]]
    몸 = (_말("묻", ["사람이 판단으로 정한 자리는 어디입니까?"]) + _말("답", 답)
         + 판표
         + (_말("답", ["평가자는 결과가 틀릴 수 있는 길을 이렇게 적었습니다."] + [e(s) for s in 틀림글]) if 틀림글 else "")
         + _말("묻", ["그럼 저는 무엇을 확인하면 됩니까?"])
         + _말("답", ["%s 연간 실적이 나오면 아래 표와 맞춰 보면 됩니다." % 장.글("해", 첫예),
                     "실제 숫자가 어느 시나리오에 가까운지 가늠할 수 있습니다.",
                     "한 해 실적만으로 장기 이익률까지 확인되지는 않습니다."])
         + _표(["확인할 숫자", "%s 실제" % 장.글("해", 끝실), "비관", "기준", "낙관"], 점검))
    요 = 셈.정한것()
    if 요:                                                  # 「ADDER 가 정한 것」 표(레터 부록 E 와 같은 요약 · 근거 약 · 없음이 위)
        정 = [x for x in 요["줄"] if x["갈래"] in ("정함", "사람")]
        못 = [x for x in 요["줄"] if x["갈래"] not in ("정함", "사람")]
        정표 = _표(["판단", "근거 확실성", "정한 값", "값 영향", "바꾸는 법"],      # 규칙 번호는 싣지 않는다(레터 부록 끝 「확인용 번호」)
                  [[장.글("정한것글", x["번호"], "이름"), 장.글("정한것글", x["번호"], "강도"), 장.글("정한것글", x["번호"], "문구"),
                    장.수(("정한것", x["번호"], "비"), "증1") if x["비"] is not None else "-",
                    "이 판단의 값을 직접 고침" if x["덮어쓰기"] else "고칠 값 없음"] for x in 정]) if 정 else ""
        못표 = _표(["판단", "근거 확실성", "까닭", "권장"],
                  [[장.글("정한것글", x["번호"], "이름"), 장.글("정한것글", x["번호"], "강도"), 장.글("정한것글", x["번호"], "갈래"),
                    장.글("정한것글", x["번호"], "문구")] for x in 못]) if 못 else ""
        몸 += (_말("묻", ["사람에게 묻지 않고 ADDER 가 정한 것은 무엇입니까?"])
              + _말("답", ["사람에게 묻지 않고 정해 둔 규칙으로 정한 판단입니다. 근거가 약하거나 없는 규칙을 위에 두었습니다.",
                          "값 영향은 그 규칙이 정한 값만 규칙 전 값으로 돌렸을 때 기준 주당가치가 바뀌는 정도입니다.",
                          "지금 기준 주당가치는 %s입니다. 값을 바꾸고 싶으면 표의 판단 이름과 원하는 값, 그 까닭을 알려 주면 됩니다." % 장.수(("정한것", "기준"), "주당")])
              + 정표
              + (_말("묻", ["ADDER 가 정하지 못한 것은 무엇입니까?"])
                 + _말("답", ["규칙이 권장만 내거나 자료가 없어 보류한 판단입니다. 묻지 않았고 값도 정하지 않았습니다."]) + 못표
                 + "".join(_말("답", ["%s 판단: %s" % (장.글("정한것글", x["번호"], "이름"), 장.글("정한것글", x["번호"], "경보"))])
                           for x in 못 if x.get("경보")) if 못 else ""))
    주제.append(("사람 판단이 남은 자리", 몸, 설정["주제이론"]["사람"]))

    # ── 엮기
    절들 = []
    for 제목, 몸, 카드키 in 주제:
        카 = "".join(_카드(설정, k, 쓴서지) for k in 카드키)
        절들.append('<section class="주제"><h2>%s</h2>%s%s</section>' % (e(제목), 몸, 카))
    고지 = ['이 문서는 교육과 정보 제공을 위한 것입니다. 특정 주식의 거래를 권하지 않습니다.',
           '모든 숫자는 평가 가정 파일과 평가 모형의 계산 결과에서 옮겼습니다. 문서를 만든 뒤 평가 모형을 다시 돌려 숫자를 하나씩 대조했습니다.',
           '가정이 바뀌면 결과도 바뀝니다. 세 시나리오는 가능한 범위를 보여 줄 뿐 일어날 확률을 말하지 않습니다.',
           '평가기준일 뒤의 정보는 반영하지 않았습니다. 종가는 평가기준일 무렵의 가격이라 오늘 주가와 다를 수 있습니다.',
           '참고 이론은 널리 알려진 개념을 짧게 풀어 쓴 것입니다. 원문을 대신하지 않습니다.',
           '문서의 권유 표현 검사는 정해 둔 낱말과 꼴만 잡습니다. 그 밖의 표현까지 모두 걸러 낸다고 보장하지 않습니다.',
           '가정의 선택, 시나리오의 무게, 거래 여부는 읽는 사람이 정합니다.']
    서지 = "".join('<li class="서지" data-id="%s">%s</li>' % (k, e(설정["서지"][k])) for k in 쓴서지)
    본문 = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>투자자 묻고 답하기</title><style>%s</style></head><body><main>
<header><div class="머리띠">개인투자자를 위한 묻고 답하기</div><h1>%s 주당가치 풀이</h1>
<p class="부제">평가기준일은 %s입니다. 세 시나리오 주당가치가 왜 이렇게 나왔는지 대화로 풉니다.</p>
<div class="값줄">%s</div>
%s<p class="고지짧게">교육과 정보 제공을 위한 문서입니다. 특정 주식의 거래를 권하지 않습니다.</p></header>
%s
<section class="주제 고지"><h2>읽기 전에 알아 둘 것</h2><ul>%s</ul></section>
<section class="주제"><h2>참고 문헌</h2><ul class="서지목록">%s</ul></section>
</main></body></html>
""" % (_CSS, 장.글("회사"), 장.글("평가기준일"), 머리칸, 할인율한줄, "".join(절들), "".join("<li>%s</li>" % e(t) for t in 고지), 서지)
    장부글 = {"형식": 형식, "가정해시": _해시(가정경로), "숫자": 장.줄, "서지": 쓴서지}
    본문 = 풀이붙이기(본문)                                   # 재무 용어 · 개념 이름의 첫 등장에 짧은 풀이(용어표 「첫풀이」)
    return 본문, 장부글


def _문체셈(본문):
    """문단 · 목록 줄 문장의 문체 오류 · 경보 수와 보이는 글의 금칙 수(검사 ③ 과 같은 잣대) — 첫 풀이를 붙여도 늘지 않는지 본다."""
    문 = 문체규칙()
    오, 경 = 0, 0
    for m in re.finditer(r"(?is)<(p|li)\b([^>]*)>(.*?)</\1>", 본문):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</?span\b[^>]*>", "", m.group(3))))).strip()
        for s1 in _문장들(t):
            오 += len(문장오류(s1, 문))
            경 += len(문장경보(s1, 문))
    보 = _보이는글(본문)
    오 += sum(len(문[k].findall(보)) for k in ("기호", "금칙", "권유", "내부어")) + sum(1 for w in 문["금지어"] if w in 보)
    오 += len(_한글수.findall(보)) + len(_권유넓게.findall(보))
    return 오, 경


def 풀이붙이기(본문):
    """용어.첫풀이HTML 로 첫 풀이를 붙이되 문체 오류 · 경보가 느는 자리는 건너뛴다. 용어표를 못 읽으면 그대로."""
    try:
        import 용어                                        # noqa: PLC0415
        기준 = _문체셈(본문)
        return 용어.첫풀이HTML(본문, lambda 새: all(a <= b for a, b in zip(_문체셈(새), 기준)))[0]
    except (OSError, ValueError, KeyError):
        return 본문


def 경보풀기(검사결과, 설정):
    """자체검사 경보 한 줄마다 풀이 규칙을 고른다. 돌려주는 것: [(규칙, 경보 원문)].
    기호가 같고 무늬가 원문에 맞는 첫 규칙. 무늬가 빈 규칙은 그 기호의 중립 문구다. 기호가 목록에 없는 경보는 싣지 않는다."""
    낸 = []
    규칙들 = 설정["경보풀이"]
    for c in 검사결과.get("검사") or []:
        기 = ("%s" % (c.get("기호") or "")).split()[0] if c.get("기호") else ""
        for 원문 in c.get("경보") or []:
            for 규 in 규칙들:
                if 규["기호"] == 기 and (not 규["무늬"] or re.search(규["무늬"], "%s" % 원문)):
                    낸.append((규, 원문))
                    break
    return 낸


def _사이클(셈, 설정):
    return any(isinstance(x, dict) and x.get("단가경로") == "수렴" for x in 셈.구.get("매출구분") or [])


def _해시(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


_CSS = """
:root{--bg:#f7f7f5;--card:#ffffff;--txt:#1d1d1f;--txt2:#5b5b60;--line:#e2e2e6;--ask:#eef2ff;--ans:#ffffff;--accent:#3b5bdb;--theory:#fff8e6;--theory-line:#f0d58a}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121214;--card:#1c1c1f;--txt:#ececf1;--txt2:#a3a3ad;--line:#2e2e34;--ask:#1f2540;--ans:#1c1c1f;--accent:#8ea2ff;--theory:#2a2414;--theory-line:#6b5a25}}
:root[data-theme="dark"]{--bg:#121214;--card:#1c1c1f;--txt:#ececf1;--txt2:#a3a3ad;--line:#2e2e34;--ask:#1f2540;--ans:#1c1c1f;--accent:#8ea2ff;--theory:#2a2414;--theory-line:#6b5a25}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--txt);font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;line-height:1.7;word-break:keep-all}
main{max-width:820px;margin:0 auto;padding:24px 16px 64px}
header{padding:8px 0 16px}
.머리띠{font-size:13px;color:var(--accent);font-weight:700}
h1{font-size:26px;margin:4px 0 6px;letter-spacing:-.01em}
h2{font-size:19px;margin:0 0 12px}
h4{margin:2px 0 6px;font-size:15px}
.부제,.고지짧게{color:var(--txt2);font-size:14px;margin:4px 0}
.민감도한줄{font-size:15px;font-weight:600;margin:10px 0 4px}
.값줄{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}
.값칸{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.기준칸{border-color:var(--accent)}
.종가칸{border-style:dashed}
.값이름{font-size:13px;color:var(--txt2)}
.값수{font-size:21px;font-weight:800;font-variant-numeric:tabular-nums}
.주제{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 18px 12px;margin:16px 0}
.말{margin:10px 0;padding:10px 14px;border-radius:12px;max-width:92%}
.말 p{margin:4px 0;font-size:15px}
.말.묻{background:var(--ask);margin-left:auto}
.말.답{background:var(--ans);border:1px solid var(--line)}
.화자{display:block;font-size:12px;font-weight:700;color:var(--txt2)}
ul{padding-left:20px}
li{margin:6px 0;font-size:15px}
.표틀{overflow-x:auto;margin:10px 0}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
th{color:var(--txt2);font-weight:700}
th:first-child,td:first-child{text-align:left;white-space:normal}
.카드{background:var(--theory);border:1px solid var(--theory-line);border-radius:12px;padding:12px 14px;margin:14px 0 6px}
.카드 p{margin:4px 0;font-size:14px}
.카드머리{font-size:12px;font-weight:700;color:var(--txt2)}
.참고{color:var(--txt2);font-size:13px}
.서지목록 li{font-size:13px;color:var(--txt2)}
@media (max-width:640px){h1{font-size:22px}.말{max-width:100%}th,td{white-space:normal}}
"""


# ══════════════════════════════════════════════════════════════════ 검사

def 문체규칙():
    규 = json.load(io.open(문체규칙경로, encoding="utf-8"))
    설 = 설정읽기()["문체"]
    return {"끝": re.compile(규["H1"]["끝맺음"]), "길이오류": 규["H2"]["오류"], "길이경고": 규["H2"]["경고"], "숫자상한": 규["H3"]["상한"],
            "금칙": re.compile(규["H7"]["금칙"]), "권유": re.compile(규["H7"]["권유"]), "대체어": re.compile(규["H12"]["대체어"]),
            "값": re.compile(규["H18"]["값"]), "약": re.compile(r"(?:^|\s)" + 규["H21"]["약"] + r"\d"),
            "사이시옷": [(re.compile(a), b) for a, b in 규["H30"]["사이시옷"]],
            "기호": re.compile(설["금지기호"]), "내부어": re.compile(설["내부어"]), "금지어": _금지어()}


def 문장오류(s, 문):
    낸 = []
    if not 문["끝"].search(s.rstrip()):
        낸.append("끝맺음")
    if len(s) > 문["길이오류"]:
        낸.append("길이 %d자" % len(s))
    for k in ("금칙", "권유", "기호", "내부어"):
        if 문[k].search(s):
            낸.append(k)
    if _이모지.search(s):
        낸.append("이모지")
    if any(w in s for w in 문["금지어"]):
        낸.append("금지어")
    for a, b in 문["사이시옷"]:
        if a.search(s):
            낸.append("맞춤법 %s" % b)
    return 낸


def 문장경보(s, 문):
    낸 = []
    if len(s) > 문["길이경고"]:
        낸.append("길이 %d자" % len(s))
    if len(re.findall(r"\d[\d,]*(?:\.\d+)?", re.sub(r"\d{4}-\d{2}-\d{2}|\d{4}(?:년| 회계연도)", " ", s))) > 문["숫자상한"]:
        낸.append("숫자 수")
    for k, 이름 in (("대체어", "대체어"), ("값", "값 홀로"), ("약", "약")):
        if 문[k].search(s):
            낸.append(이름)
    return 낸


_칸 = re.compile(r'<span data-k="(\d+)">([^<]*)</span>')
_앞금지 = re.compile(r"(?:[0-9+\-\u2212]|\d[.,])$")
_뒤금지 = re.compile(r"^(?:[0-9%pP\u2030\u00d7x배원달엔억조만천백년점]|[.,]\d)")
_서지머리 = re.compile(r"(?is)<li\b[^>]*>")
_서지바른 = re.compile(r'(?is)<li class="서지" data-id="([^"<>]+)">([^<]*)</li>')
# 숫자 없는 권유 · 전망과 한글로 쓴 수. 레터 권유 규칙(H7)에 더해 본다
_권유넓게 = re.compile(r"매집|만한 (?:회사|주식|종목)|모아 두|사 모으|투자할 만|매력적인 (?:가격|주식|종목)|살 때|팔 때|사세요|파세요|사라\b|팔라|사야|팔아야|담으|담아|비중을 (?:늘|줄)|오를 (?:것|수)|내릴 것|떨어질 (?:것|수)|기회입니다|사 두|사둘|들어갈 때|챙기|수익을 (?:낼|볼) 수|벌 수 있")
_한글수 = re.compile(r"(?<![가-힣])(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|열|몇)\s?배|갑절|곱절|(?<![가-힣0-9,.])[일이삼사오육칠팔구십백천만억조]{1,6}\s?(?:원(?![가천칙인래문리형화금자료])|달러|엔(?![가-힣])|퍼센트|프로(?![가-힣]))")


def _자유글걸림(t):
    """가정에서 온 자유글(이름 · 서사)에 권유 · 전망 표현, 한글로 쓴 수, 금지어, 레터 금칙 · 권유가 있나."""
    규 = 문체규칙()
    return bool(_한글수.search(t) or _권유넓게.search(t) or any(w in t for w in _금지어())
                or 규["권유"].search(t) or 규["금칙"].search(t) or re.search(r"전망|예상 주가|목표 ?주가|목표가", t))


def _이웃글(조각):
    """자리 앞뒤 글. 글 안 꾸밈 태그는 지우고(붙어 읽힌다) 나머지 태그는 줄바꿈으로 둔다(칸이 갈린다)."""
    t = re.sub(r"(?i)</?(?:span|b|strong|em|i|a|u|small|sub|sup|mark|q|s)\b[^>]*>", "", 조각)
    t = re.sub(r"<[^>]*>?", "\n", t)
    return html.unescape(t)


def _보이는글(본문):
    t = re.sub(r"(?is)<(script|style|head|template)\b.*?</\1>", " ", 본문)
    t = re.sub(r"(?s)<!--.*?-->", " ", t)
    t = re.sub(r"(?s)<[^>]+>", "\n", t)
    return html.unescape(t)


_속성글 = re.compile(r'(?is)\s(?:title|alt|aria-[a-z-]+|placeholder|label|value|summary)\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))')


def _첫차이(a, b):
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return re.sub(r"\s+", " ", a[max(0, n - 40):n + 40]), re.sub(r"\s+", " ", b[max(0, n - 40):n + 40])


def 검사(본문, 장부글, 가정, 가정경로, 설정=None, 다시짓기=True):
    """돌려주는 것: (오류 목록, 경보 목록, 견준 숫자 수).
    숫자는 자리(span data-k = 장부 줄 번호)마다 그 줄을 엔진으로 다시 푼 글과 같아야 하고, 자리 앞뒤에 숫자 · 단위 꼬리가 붙으면 안 된다.
    자리 밖 보이는 글에는 숫자가 하나도 없어야 한다(바른 꼴의 서지 줄만 뺀다)."""
    설정 = 설정 or 설정읽기()
    문 = 문체규칙()
    오류, 경보 = [], []
    if 장부글.get("가정해시") != _해시(가정경로):
        오류.append("④ 장부의 가정 해시가 지금 가정 파일과 다르다")
    if re.search(r"(?i)<script\b|<iframe\b|<object\b|<embed\b|\bon[a-z]+\s*=", 본문):
        오류.append("② 문서에 스크립트나 이벤트 속성이 있다")
    # ⑤ 다시 짓기: 같은 가정 · 엔진으로 문서를 새로 지어 글자까지 맞댄다(자리 순서와 머리말, 장부째 바꾼 판도 여기서 걸린다)
    if 다시짓기:
        새본문, 새장부 = 짓기(가정, 가정경로, 설정)
        키열 = lambda 장: json.dumps([x.get("키") for x in 장.get("숫자") or []], ensure_ascii=False)   # noqa: E731
        if 키열(새장부) != 키열(장부글):
            오류.append("⑤ 장부의 키 차례가 새로 지은 판과 다르다")
        if re.findall(r'data-k="(\d+)"', 본문) != re.findall(r'data-k="(\d+)"', 새본문):
            오류.append("⑤ 문서의 자리 차례가 새로 지은 판과 다르다")
        if 본문 != 새본문:
            a, b = _첫차이(본문, 새본문)
            오류.append("⑤ 문서가 새로 지은 판과 다르다: 문서 「%s」 · 새 판 「%s」" % (a, b))
    # 보이지 않는 자리의 글: 스타일 content · 제목 · 속성 글
    for st in re.findall(r"(?is)<style\b[^>]*>(.*?)</style>", 본문):
        if re.search(r"(?i)\bcontent\s*:", st):
            오류.append("② 스타일에 content 글이 있다")
    숨은 = [html.unescape(m.group(2) or m.group(3) or m.group(4) or "") for m in _속성글.finditer(본문)]
    숨은 += [html.unescape(t) for t in re.findall(r"(?is)<title\b[^>]*>(.*?)</title>", 본문)]
    for t in 숨은:
        if re.search(r"\d", t) or _한글수.search(t) or _권유넓게.search(t) or any(w in t for w in _금지어()):
            오류.append("② 속성 · 제목 글에 숫자나 권유: 「%s」" % t[:40])
    셈 = 셈터(가정, 가정경로)                                 # 새 사본: 엔진을 다시 돌린다
    줄들 = 장부글.get("숫자") or []
    다시 = []
    for 줄 in 줄들:
        키 = 줄["키"]
        try:
            v = 셈.풀기(키)
            글 = 셈.꼴글(v, 줄["꼴"])
        except Exception as x:                               # noqa: BLE001
            오류.append("① %s 다시 풀지 못했다(%s)" % (json.dumps(키, ensure_ascii=False)[:80], x))
            다시.append(None)
            continue
        if 줄["꼴"] == "글":
            if v != 줄.get("값"):
                오류.append("① %s 장부 글과 다시 푼 글이 다르다" % json.dumps(키, ensure_ascii=False)[:80])
            종 = 키[1] if len(키) > 1 else ""
            바른날 = (종 in ("평가기준일", "종가일") and _날짜꼴.match(글)) or (종 == "해" and _해꼴.match(글))
            if 종 in ("평가기준일", "종가일", "해") and not 바른날:
                오류.append("① 날짜 자리의 꼴이 다르다: 「%s」" % 글[:40])
            elif 종 == "정한것글" and len(키) > 3 and 키[3] == "문구":
                pass                                          # 판단 규칙 문구: 틀 + 장부 문구값으로 다시 지은 글(숫자는 `판단모형.py --대사` 가 엔진 값과 맞댄다)
            elif 종 not in ("평가기준일", "종가일", "해") and _값꼴숫자.search(글):
                오류.append("① 가정 자유글 자리에 값 꼴 숫자: 「%s」" % 글[:40])
            if _자유글걸림(글):
                오류.append("① 가정 자유글 자리에 권유 · 한글 수 · 금지어: 「%s」" % 글[:40])
        else:
            기록 = _n(줄.get("값"))
            if 기록 is None or v is None or abs(v - 기록) > 1e-9 * max(1.0, abs(v)):
                오류.append("① %s 장부 %r · 다시 계산 %r" % (json.dumps(키, ensure_ascii=False)[:80], 기록, v))
        if 글 != 줄.get("글"):
            오류.append("① %s 찍은 글 「%s」 · 다시 찍은 글 「%s」" % (json.dumps(키, ensure_ascii=False)[:80], 줄.get("글"), 글))
        다시.append(글)
    # 자리 대조: 장부 줄마다 자리 하나, 자리 글 = 다시 푼 글, 앞뒤 꼬리 없음
    본 = {}
    for m in _칸.finditer(본문):
        i = int(m.group(1))
        본[i] = 본.get(i, 0) + 1
        글 = html.unescape(m.group(2))
        if i >= len(다시):
            오류.append("① 장부에 없는 자리 번호 %d" % i)
            continue
        if 다시[i] is not None and 글 != 다시[i]:
            오류.append("① 자리 %d 의 글 「%s」 · 엔진 글 「%s」" % (i, 글, 다시[i]))
        앞 = _이웃글(본문[max(0, m.start() - 80):m.start()])
        뒤 = _이웃글(본문[m.end():m.end() + 80])
        if _앞금지.search(앞) or _뒤금지.search(뒤):
            오류.append("① 자리 %d 「%s」 앞뒤에 숫자 · 단위가 붙었다(「%s」 · 「%s」)" % (i, 글, 앞[-3:], 뒤[:3]))
    for i in range(len(줄들)):
        if 본.get(i, 0) != 1:
            오류.append("① 장부 줄 %d 「%s」 의 자리가 %d개다(하나여야 한다)" % (i, 줄들[i].get("글"), 본.get(i, 0)))
    if len(re.findall(r"data-k", 본문)) != sum(본.values()):
        오류.append("① 바른 꼴이 아닌 자리 표시(data-k)가 있다")
    # 서지: 서지라고 적은 줄은 모두 바른 꼴이고 설정의 서지와 글자까지 같아야 한다
    바른 = list(_서지바른.finditer(본문))
    서지머리 = [m for m in _서지머리.finditer(본문) if "서지" in m.group(0)]
    if len(서지머리) != len(바른):
        오류.append("② 바른 꼴이 아닌 서지 줄이 있다")
    본서지 = set()
    for m in 바른:
        k, t = m.group(1), html.unescape(m.group(2))
        if 설정["서지"].get(k) != t:
            오류.append("② 서지 「%s」 가 설정의 서지와 다르다" % k)
        if k in 본서지:
            오류.append("② 서지 「%s」 가 두 번 있다" % k)
        본서지.add(k)
    if not 바른:
        오류.append("② 서지가 없다")
    for k in (설정.get("이론") or {}).values():
        for t in k["글"] + [k["제목"]]:
            if re.search(r"\d", t):
                오류.append("③ 이론 카드 고정 글에 숫자: %s" % t[:40])
    # 자리 밖 숫자: 검증한 자리와 바른 서지 줄을 뺀 보이는 글
    남본 = _칸.sub(" ", 본문)
    for m in 바른:
        if 설정["서지"].get(m.group(1)) == html.unescape(m.group(2)):
            남본 = 남본.replace(m.group(0), " ")
    남 = _보이는글(남본)
    for m in re.finditer(r"[^\n]{0,20}\d[^\n]{0,20}", 남):
        오류.append("② 장부에 없는 숫자: 「%s」" % m.group(0).strip())
    보 = _보이는글(본문)
    for m in _한글수.finditer(보):
        오류.append("② 한글로 쓴 수: 「%s」" % m.group(0))
    for m in _권유넓게.finditer(보):
        오류.append("③ 권유 · 전망 표현 「%s」" % m.group(0))
    # 문체: 문단 · 목록 줄의 문장(바른 서지 줄만 뺀다)
    문체본 = 본문
    for m in 바른:
        if 설정["서지"].get(m.group(1)) == html.unescape(m.group(2)):
            문체본 = 문체본.replace(m.group(0), " ")
    for m in re.finditer(r"(?is)<(p|li)\b([^>]*)>(.*?)</\1>", 문체본):
        t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)</?span\b[^>]*>", "", m.group(3))))
        t = re.sub(r"\s+", " ", t).strip()
        if not t or (t.startswith("참고 문헌:") and 'class="참고"' in m.group(2)):
            continue
        for s1 in _문장들(t):
            for x in 문장오류(s1, 문):
                오류.append("③ %s: %s" % (x, s1[:60]))
            for x in 문장경보(s1, 문):
                경보.append("③ %s: %s" % (x, s1[:60]))
    for k in ("기호", "금칙", "권유", "내부어"):
        for m in 문[k].finditer(보):
            오류.append("③ 보이는 글에 %s 「%s」" % (k, m.group(0)))
    if _이모지.search(보):
        오류.append("③ 보이는 글에 이모지")
    for w in 문["금지어"]:
        if w in 보:
            오류.append("③ 보이는 글에 금지어 「%s」" % w)
    경보 += ["① " + x for x in dict.fromkeys(셈.경보)]
    return 오류, 경보, sum(본.values())


# ══════════════════════════════════════════════════════════════════ 실행

def 기본출력(가정경로):
    import 산출물
    return 산출물.산출물경로(os.path.dirname(os.path.abspath(가정경로)), "듀엣_투자자.html")


def main(argv=None):
    ap = argparse.ArgumentParser(description="개인투자자용 듀엣 문서(HTML)를 짓고 숫자 · 문체를 검사한다")
    ap.add_argument("가정")
    ap.add_argument("-o", "--출력", default=None, help="HTML 경로(기본 _raw/<회차>/듀엣_투자자.html). 장부는 같은 자리에 .장부.json")
    ap.add_argument("--검사", default=None, help="이미 지은 HTML 을 검사만 한다(장부는 그 곁)")
    ap.add_argument("--배포지문", default=None, help="배포 지문 파일(설치 없이 돌릴 때). 「ADDER 가 정한 것」 의 모형 닫힘 확인이 쓴다")
    a = ap.parse_args(argv)
    if a.배포지문:
        importlib.import_module("판단모형").명시받기(a.배포지문)
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except Exception as x:                                   # noqa: BLE001
        print("입력 오류: 가정을 읽지 못했다(%s)" % x)
        return 입력오류
    if a.검사:
        try:
            본문 = io.open(a.검사, encoding="utf-8").read()
            장부글 = json.load(io.open(os.path.splitext(a.검사)[0] + ".장부.json", encoding="utf-8"))
        except Exception as x:                               # noqa: BLE001
            print("입력 오류: 문서나 장부를 읽지 못했다(%s)" % x)
            return 입력오류
    else:
        본문, 장부글 = 짓기(가정, a.가정)
    오류, 경보, n = 검사(본문, 장부글, 가정, a.가정)
    for x in 오류:
        print("[오류] " + x)
    for x in 경보:
        print("[경보] " + x)
    print("숫자 대조 %d개 · 오류 %d · 경보 %d" % (n, len(오류), len(경보)))
    if 오류:
        print("걸린 것이 있어 파일을 쓰지 않았다" if not a.검사 else "검사 미통과")
        return 발견
    if not a.검사:
        낼 = a.출력 or 기본출력(a.가정)
        os.makedirs(os.path.dirname(os.path.abspath(낼)), exist_ok=True)
        io.open(낼, "w", encoding="utf-8").write(본문)
        io.open(os.path.splitext(낼)[0] + ".장부.json", "w", encoding="utf-8").write(json.dumps(장부글, ensure_ascii=False, indent=1))
        print("낸 것: %s" % 낼)
    return 통과


if __name__ == "__main__":
    sys.exit(main())
