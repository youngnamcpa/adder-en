# -*- coding: utf-8 -*-
"""처음 보는 독자를 위한 「주식 감각」 레이어.

같은 DCF 엔진으로 네 가지 질문에 답하는 자료를 만든다.
  1. 지금 종가는 세 시나리오 값의 어디쯤인가
  2. 이 종가가 맞으려면 매출과 이익률이 얼마나 되어야 하는가
  3. 내 생각(성장, 이익률, 요구수익률)을 넣으면 값이 얼마가 되는가
  4. 다음 연간 실적에서 어떤 숫자를 확인해야 하는가

모든 숫자는 엔진 산출값이다. 화면은 미리 계산한 격자 칸을 고를 뿐 새로 셈하거나 보간하지 않는다.
교육과 정보 제공 목적이며 거래 판단을 권하지 않는다.
"""
from __future__ import annotations

import copy
import html
import json
import math

시나리오 = ("비관", "기준", "낙관")


def _f(v, d=0.0) -> float:
    try:
        x = float(v)
        return x if math.isfinite(x) else d
    except (TypeError, ValueError):
        return d


def 주당표기(v, 단위: str) -> str:
    u = str(단위 or "원").strip()
    return f"{v:,.0f}{u}" if u in ("원", "엔", "KRW", "JPY") else f"{v:,.2f}{u}"


def 금액표기(v, 단위: str) -> str:
    """억원은 조 단위로, 백만달러는 억 달러로 읽기 쉽게 바꾼다."""
    u, s, a = str(단위 or "").strip(), ("-" if v < 0 else ""), abs(_f(v))
    if u == "억원":
        조, 억 = divmod(round(a), 10000)
        return s + (f"{조:,.0f}조 {억:,.0f}억원" if 조 and 억 else f"{조:,.0f}조원" if 조 else f"{억:,.0f}억원")
    if u == "백만달러":
        return f"{s}{a / 100:,.0f}억 달러" if a >= 1000 else f"{s}{a / 100:,.1f}억 달러"
    return f"{s}{a:,.0f}{u}"


def 로(말: str) -> str:
    """받침에 맞는 조사 「으로 · 로」를 붙인다(받침 없음과 ㄹ 받침은 「로」)."""
    코 = ord(말[-1]) - 0xAC00
    return 말 + ("으로" if 0 <= 코 <= 11171 and 코 % 28 not in (0, 8) else "로")


def 이(말: str) -> str:
    """받침에 맞는 조사 「이 · 가」를 붙인다."""
    코 = ord(말[-1]) - 0xAC00
    return 말 + ("이" if 0 <= 코 <= 11171 and 코 % 28 else "가")


def 해말(기간ID: str, 결산월: int) -> str:
    """FY2026E 를 「2026년」(12월 결산) 또는 「2026 회계연도」로 읽는다."""
    n = "".join(c for c in str(기간ID) if c.isdigit())[:4]
    return 기간ID if len(n) != 4 else f"{n}년" if 결산월 == 12 else f"{n} 회계연도"


def _올림(x: float, 단: float = 0.005) -> float:
    return math.ceil(round(x / 단, 6)) * 단


def 묶음짓기(g: dict, dcf엔진, 하네스, 역산: dict | None = None, 사이클통계: dict | None = None, 참고: list | None = None) -> dict:
    from 기간축 import 기간축
    ax = 기간축(g)
    실 = [ax.ID[i] for i in ax.실적]
    예 = [ax.ID[i] for i in ax.예측]
    년수 = max(1.0, sum(ax.열[i].년 for i in ax.예측))
    메타 = g.get("메타") or {}
    주단, 금단 = str(메타.get("주당단위") or "원").strip(), str(메타.get("금액단위") or "억원").strip()
    원 = g.get("원천") or {}
    끝 = 실[-1]
    # 분기 · 반기 재무기준일이면 마지막 실적 열은 누계(9M26A)다. 과거 기록(이익률 범위 · 성장률)은 회계연도 열끼리, 한 해 금액이
    # 필요한 자리는 연환산(12 ÷ 개월), 다음 연간 실적 견줌은 회계연도 합(누계 실적 + 잔여 예측)과 직전 회계연도로 한다
    실FY = [ax.ID[i] for i in ax.FY실적] or 실
    연환산 = 12.0 / float(ax.열[ax.실적[-1]].개월)
    종가 = _f((원.get("99") or {}).get(끝))
    if 종가 <= 0:
        raise ValueError("주식 감각 레이어에는 기준일 종가(원천 99행)가 필요합니다.")
    종가일 = str(((g.get("원천근거") or {}).get("99") or [None, ""])[1] or "").strip() or 메타.get("평가기준일")
    R = {s: dcf엔진.계산(g, s) for s in 시나리오}
    값 = {s: _f(R[s]["요약"].get("주당가치")) for s in 시나리오}
    y = R["기준"]["요약"]
    월 = int(_f((g.get("기간") or {}).get("결산월"), 12)) or 12
    첫열 = ax.열[ax.예측[0]]
    끝말, 첫말, 끝해말 = 해말(끝, 월), 해말("FY%dE" % 첫열.회계연도 if ax.잔여 is not None else 예[0], 월), 해말(예[-1], 월)
    역산 = 역산 or 하네스.compute_2d_market_breakeven_frontier(g, dcf엔진)

    매출 = [_f((원.get("62") or {}).get(p)) for p in 실FY]
    영업 = [_f((원.get("66") or {}).get(p)) for p in 실FY]
    이익률 = [a / b * 100 for a, b in zip(영업, 매출)]
    실성장 = ((매출[-1] / 매출[0]) ** (1 / (len(매출) - 1)) - 1) * 100 if len(매출) > 1 and 매출[0] > 0 else None
    끝매출, 끝영업 = _f((원.get("62") or {}).get(끝)), _f((원.get("66") or {}).get(끝))     # 마지막 실적 열(누계일 수 있다)
    성장밑매출, 성장햇수 = 하네스.성장밑(g, ax)
    기준성장, 기준률 = _f(역산.get("기준_매출CAGR_pct")), _f(y.get("영구기간영업이익률")) * 100
    요구률, 요구성장 = 역산.get("기준가_고정성장시_내재영업이익률_pct"), 역산.get("기준가_고정마진시_내재매출CAGR_pct")

    # 1) 위치
    종가차 = 값["기준"] / 종가 - 1
    if 종가 < 값["비관"]:
        위치, 위치말 = "비관보다 아래", "시장이 이 보고서의 비관보다 더 나쁜 상황을 걱정할 수도 있고, 보고서가 놓친 약점이 있을 수도 있습니다."
    elif 종가 < 값["기준"]:
        위치, 위치말 = "비관과 기준 사이", "이 보고서의 기준 시나리오보다 낮은 성장이나 이익률을 넣어야 나오는 가격입니다."
    elif 종가 <= 값["낙관"]:
        위치, 위치말 = "기준과 낙관 사이", "이 보고서의 기준 시나리오보다 높은 성장이나 이익률을 넣어야 나오는 가격입니다."
    else:
        위치, 위치말 = "낙관보다 위", "시장이 더 큰 성장을 기대할 수도 있고, 이 보고서의 할인율이나 추정기간이 이 회사에 맞지 않을 수도 있습니다."
    차이말 = ""
    if abs(종가차) > 0.3:
        기록말 = f"최근 {len(실FY)}년 실제 이익률은 {min(이익률):.1f}~{max(이익률):.1f}%" + (f", 매출 증가율은 연평균 {실성장:.1f}%" if 실성장 is not None else "") + "였습니다."
        차이말 = (f"기준 시나리오 값이 종가보다 {abs(종가차) * 100:.0f}% {'높습니다' if 종가차 > 0 else '낮습니다'}. 싸다, 비싸다는 뜻이 아니라 이 보고서의 가정과 시장의 가정이 크게 다르다는 뜻입니다. "
                 f"기준 시나리오는 장기 이익률 {기준률:.1f}%, 매출 성장률 연 {기준성장:.1f}%를 썼고, {기록말}")

    # 2) 매출과 이익률이 더 늘지 않을 때의 값(세후 영업이익 ÷ 할인율)
    세율블록 = g.get("WACC") or {}
    한계세율 = _f((세율블록.get("영구기간") or {}).get("한계세율"), _f((세율블록.get("예측기간") or {}).get("한계세율"), 0.25))
    할인 = _f(y.get("영구기간WACC"))
    # 금액단위 ÷ 주당단위. 엔진이 쓴 주식수와 환산배율이 그대로 들어 있다.
    주수 = _f(y.get("주주가치")) / 값["기준"] if 값["기준"] else 0.0
    중립 = _f((사이클통계 or {}).get("정상조업_누적풀링영업이익률"))
    브리지 = _f(y.get("주주가치")) - _f(y.get("영업가치"))

    def 무성장(률):
        v = (끝매출 * 연환산 * 률 * (1 - 한계세율) / 할인 + 브리지) / 주수 if 주수 and 할인 else None
        return None if v is None else {"률": round(률 * 100, 1), "값": round(v, 2), "비중": round(v / 종가 * 100)}

    유지 = [x for x in (무성장(끝영업 / 끝매출 if 끝매출 else 0.0), 무성장(중립) if 중립 > 0 else None) if x]
    순익 = _f((원.get("74") or {}).get(끝)) * 연환산
    주당익 = 순익 / 주수 if 주수 else 0.0

    # 3) 동인별 변화
    사본 = {}

    def 돌림(dg=0.0, dm=0.0, dr=0.0, dt=0.0):
        키 = (round(dg, 6), round(dm, 6))
        if 키 not in 사본:
            사본[키] = 하네스.shift_exact(g, dg, dm, dcf엔진)
        g2 = 하네스.shift_terminal_growth(사본[키], dt)
        for k in ("예측기간", "영구기간"):
            b = (g2.get("WACC") or {}).get(k)
            # 무위험이자율 키. 직접: Rf · 부도스프레드차감: 국채수익률(엔진 wacc.무위험이자율키와 같은 규칙)
            키rf = "국채수익률" if isinstance(b, dict) and "Rf" not in b and isinstance(b.get("국채수익률"), (int, float)) else "Rf"
            if isinstance(b, dict) and isinstance(b.get(키rf), (int, float)):
                b[키rf] = b[키rf] + dr
        r = dcf엔진.계산(g2, "기준")
        매끝 = _f((r["2.DCF"].get("11") or {}).get(예[-1]))
        return {
            "값": round(_f(r["요약"].get("주당가치")), 2),
            "성장": round(((매끝 / 성장밑매출) ** (1 / 성장햇수) - 1) * 100, 1) if 매끝 > 0 else None,
            "률": round(_f(r["요약"].get("영구기간영업이익률")) * 100, 1),
            "할인": round(_f(r["요약"].get("영구기간WACC")) * 100, 1),
        }

    b0 = 값["기준"]
    동인 = []
    for 이름, 짧, 인 in (
        ("장기 영업이익률 1%p", "영업이익률", {"dm": 0.01}),
        ("매출 성장률 연 1%p", "매출 성장률", {"dg": 0.01}),
        ("할인율 1%p", "할인율", {"dr": 0.01}),
        ("추정기간 뒤 성장률 0.5%p", "추정기간 뒤 성장률", {"dt": 0.005}),
    ):
        두값 = sorted([돌림(**인)["값"], 돌림(**{k: -v for k, v in 인.items()})["값"]])
        동인.append({"이름": 이름, "짧": 짧, "위": 두값[1], "아래": 두값[0], "위율": round((두값[1] / b0 - 1) * 100, 1), "아래율": round((두값[0] / b0 - 1) * 100, 1)})
    동인.sort(key=lambda t: -max(abs(t["위율"]), abs(t["아래율"])))
    if 차이말:
        칸 = 돌림(dm=-0.01 if 종가차 > 0 else 0.01)
        차이말 += f" 이익률만 1%p {'낮은' if 종가차 > 0 else '높은'} {칸['률']:.1f}%로 바꿔도 값은 {로(주당표기(칸['값'], 주단))} 달라집니다."

    # 4) 조작판 격자. 종가가 요구하는 값이 격자 안에 들도록 위아래 폭을 따로 정한다(이익률은 0 밑으로 내려가지 않게 한다).
    률차 = (_f(요구률) - 기준률) / 300 if 요구률 is not None else 0.0
    성차 = (_f(요구성장) - 기준성장) / 300 if 요구성장 is not None else 0.0
    기본률 = max(0.01, 기준률 / 1000)
    률위, 률아래 = min(0.12, max(기본률, 률차)), max(min(기본률, 기준률 / 400), -률차)
    성위, 성아래 = min(0.12, max(0.01, 성차)), min(0.07, max(0.01, -성차))
    률위, 률아래, 성위, 성아래 = (_올림(v, 0.001) for v in (률위, 률아래, 성위, 성아래))
    격자 = [[[돌림(i * (성위 if i > 0 else 성아래), j * (률위 if j > 0 else 률아래), r) for j in range(-3, 4)] for i in range(-3, 4)] for r in (-0.01, 0.0, 0.01)]
    if abs(격자[1][3][3]["값"] - b0) > 0.011:
        raise AssertionError("조작판 가운데 칸이 기준 시나리오 값과 다릅니다.")

    # 5) 다음 연간 실적에서 볼 숫자. 한 해끼리 견준다. 잔여 기간 열이 있으면 그 회계연도 = 누계 실적 + 잔여 예측, 실제 칸 = 직전 회계연도
    첫 = 예[0]
    실끝 = 실FY[-1]
    if ax.잔여 is not None:
        누 = ax.ID[ax.누계]
        덧 = {k: _f((원.get(k) or {}).get(누)) for k in ("62", "66")}
        덧투자 = sum(_f((원.get(k) or {}).get(누)) for k in ("80", "81"))
    else:
        덧, 덧투자 = {"62": 0.0, "66": 0.0}, 0.0
    점검끝말 = 해말(실끝, 월) if ax.잔여 is not None else 끝말

    def 해매출(r):
        return _f(r["2.DCF"]["11"][첫]) + 덧["62"]

    투자 = sum(_f((원.get(k) or {}).get(실끝)) for k in ("80", "81"))
    점검 = []
    for 이름, 실값, 뽑 in (
        ("매출액", 금액표기(매출[-1], 금단), lambda r: 금액표기(해매출(r), 금단)),
        ("매출 증가율", f"{(매출[-1] / 매출[-2] - 1) * 100:+.1f}%" if len(매출) > 1 and 매출[-2] else "-", lambda r: f"{(해매출(r) / 매출[-1] - 1) * 100:+.1f}%"),
        ("영업이익률", f"{이익률[-1]:.1f}%", lambda r: f"{(_f(r['2.DCF']['15'][첫]) + 덧['66']) / (해매출(r) or 1) * 100:.1f}%"),
        ("설비투자 ÷ 매출", f"{투자 / 매출[-1] * 100:.1f}%", lambda r: f"{(abs(_f(r['2.DCF']['21'][첫])) + 덧투자) / (해매출(r) or 1) * 100:.1f}%"),
    ):
        점검.append({"이름": 이름, "실적": 실값, **{s: 뽑(R[s]) for s in 시나리오}})

    최고, 최저 = max(이익률), min(이익률)
    요구문 = []
    률제목, 성제목 = "매출은 기준대로, 이익률만 다를 때 필요한 장기 이익률", f"이익률은 기준대로, 매출만 다를 때 필요한 성장률({년수:.0f}년 내내)"
    if 요구률 is not None:
        차 = _f(요구률)
        if 차 > 최고 + 0.05:
            견줌 = f"최근 {len(실FY)}년 실제 이익률 {최저:.1f}~{최고:.1f}%보다 높습니다"
        elif 차 < 최저 - 0.05:
            견줌 = f"최근 {len(실FY)}년 실제 이익률 {최저:.1f}~{최고:.1f}%보다 낮습니다"
        elif 중립 > 0:
            견줌 = f"한 해 최고는 {최고:.1f}%였지만 과거 업황 평균은 {중립 * 100:.1f}%입니다. 필요한 값은 한 해가 아니라 해마다 이어져야 하는 수준입니다"
        else:
            견줌 = f"최근 {len(실FY)}년 실제 이익률은 {최저:.1f}~{최고:.1f}%였습니다"
        요구문.append({"제목": 률제목, "값": f"{차:.1f}%", "기준": f"기준 시나리오 {기준률:.1f}%", "견줌": 견줌})
    else:
        다남 = 돌림(dm=1.0 - 기준률 / 100)["값"] if 종가 > b0 else None
        if 다남 is not None and 다남 < 종가:
            요구문.append({"제목": 률제목, "값": "100%로도 부족", "기준": f"기준 시나리오 {기준률:.1f}%", "견줌": "매출이 기준대로만 늘면 매출 전부가 이익이어도 이 종가에 못 미칩니다"})
        else:
            요구문.append({"제목": 률제목, "값": "찾지 못함", "기준": f"기준 시나리오 {기준률:.1f}%", "견줌": "이익률을 25%p 낮추거나 35%p 높이는 범위에서는 이 종가가 나오지 않습니다"})
    if 요구성장 is not None:
        요구문.append({"제목": 성제목, "값": f"연 {_f(요구성장):.1f}%", "기준": f"기준 시나리오 연 {기준성장:.1f}%",
                    "견줌": f"최근 {len(실FY) - 1}년 실제 매출 증가율은 연평균 {실성장:.1f}%였습니다" if 실성장 is not None else "비교할 과거 성장률이 없습니다"})
    else:
        요구문.append({"제목": 성제목, "값": f"연 {기준성장 + 35:.0f}%로도 부족" if 종가 > b0 else "찾지 못함", "기준": f"기준 시나리오 연 {기준성장:.1f}%",
                    "견줌": "성장률만 바꿔서는 이 종가가 나오지 않습니다"})
    이야기 = g.get("Narrative") or {}
    장면 = {s: str(((g.get("시나리오이야기") or {}).get(s) or {}).get("한줄") or "").strip() for s in ("비관", "낙관")}
    return {
        "회사": 메타.get("회사명"), "기준일": 메타.get("평가기준일"), "종가일": 종가일, "주당단위": 주단, "종가": 종가,
        "값": {s: round(v, 2) for s, v in 값.items()},
        "위치": 위치, "위치말": 위치말, "차이말": 차이말, "참고": [str(x) for x in (참고 or []) if x], "년수": round(년수), "끝해": 끝해말, "첫해": 첫말, "실적끝": 끝말, "점검끝": 점검끝말,
        "요구": 요구문,
        "유지": 유지,
        "주가수익비율": round(종가 / 주당익, 1) if 주당익 > 0 else None,
        "동인": 동인, "격자": 격자,
        "실적": {"성장": None if 실성장 is None else round(실성장, 1), "이익률최저": round(최저, 1), "이익률최고": round(최고, 1), "년": len(실FY)},
        "점검": 점검, "장면": 장면, "반론": str(이야기.get("그러나") or "").strip(), "다음점검": str(이야기.get("다음점검") or "").strip(),
        "영구비중": round(_f(y.get("영구가치비중")) * 100, 1),
    }


고지 = "교육과 정보 제공을 위한 계산입니다. DCF 값은 하나뿐인 정답이 아니라 가정에 따라 달라지는 결과이며, 특정 주식의 거래를 권하지 않습니다."


def _유지말(b: dict) -> str:
    주, 유지 = b["주당단위"], b["유지"]
    if not 유지:
        return ""
    말 = lambda u: "0 이하" if u["값"] <= 0 else f"{주당표기(u['값'], 주)}(종가의 {u['비중']}%)"
    글 = f"매출이 더 늘지 않고 {b['실적끝']} 이익률 {유지[0]['률']:.1f}%가 그대로 이어진다면 주당 {말(유지[0])}입니다."
    if len(유지) > 1:
        글 += f" 이익률이 과거 업황 평균 {유지[1]['률']:.1f}%로 돌아간다면 {말(유지[1])}입니다."
    if 유지[0]["값"] < b["종가"]:
        return 글 + " 종가와의 차이는 시장이 앞으로의 성장이나 이익률 상승에 매긴 몫으로 읽을 수 있습니다."
    return 글 + " 종가는 이보다 낮으므로 이익이 줄어들 가능성까지 담은 가격으로 읽을 수 있습니다."


def _영향말(b: dict) -> str:
    t = b["동인"][0]
    return f"아래 폭으로 바꾸면 {t['짧']} 쪽이 가장 크게 움직입니다. 기준 주당가치가 {abs(t['아래율']):.1f}% 줄거나 {abs(t['위율']):.1f}% 늘어납니다. 같은 1%p라도 회사마다 무게가 다르므로 순위보다 각 줄의 크기를 보십시오."


def 레터절(b: dict) -> list[str]:
    """평가 보고서(.md)에 넣는 「처음 읽는 분을 위한 주식 감각」 절."""
    주 = b["주당단위"]
    L = ["## 처음 읽는 분을 위한 주식 감각", "",
         고지, "",
         f"{b['종가일']} 종가 {주당표기(b['종가'], 주)}의 위치는 '{b['위치']}'입니다. {b['위치말']}", ""] + ([b["차이말"], ""] if b["차이말"] else []) + [_유지말(b), ""]
    L += ["| 이 종가가 맞으려면 | 필요한 값 | 기준 시나리오 | 실제 기록과 비교 |", "|---|---:|---:|---|"]
    L += [f"| {x['제목']} | {x['값']} | {x['기준'].replace('기준 시나리오 ', '')} | {x['견줌']} |" for x in b["요구"]]
    L += ["", _영향말(b), "", "| 바뀌는 것 | 값이 내려갈 때 | 값이 올라갈 때 |", "|---|---:|---:|"]
    L += [f"| {t['이름']} | {주당표기(t['아래'], 주)} ({t['아래율']:+.1f}%) | {주당표기(t['위'], 주)} ({t['위율']:+.1f}%) |" for t in b["동인"]]
    L += ["", f"{b['첫해']} 연간 실적이 나오면 아래 표와 맞춰 보십시오. 실제 숫자가 어느 시나리오에 가까운지 가늠할 수 있습니다.", "",
          f"| 확인할 숫자 | {b.get('점검끝', b['실적끝'])} 실제 | 비관 | 기준 | 낙관 |", "|---|---:|---:|---:|---:|"]
    L += [f"| {p['이름']} | {p['실적']} | {p['비관']} | {p['기준']} | {p['낙관']} |" for p in b["점검"]]
    L += ["", f"영업가치의 {b['영구비중']:.0f}%가 {이(b['끝해'])} 지난 뒤의 현금흐름에서 나오므로, 먼 미래를 어떻게 보느냐에 따라 이 계산은 크게 달라집니다.", ""]
    return L


_CSS = """
.ss{gap:18px}
.ss h2{font-size:18px;margin:0;font-weight:800;letter-spacing:-.01em}
.ss h3{font-size:15px;margin:0;font-weight:800}
.ss p{margin:0;font-size:14.5px;line-height:1.7;color:var(--txt-1);word-break:keep-all}
.ss p.ss-dim,.ss .ss-dim{color:var(--txt-2);font-size:13px;word-break:keep-all}
.ss-block{border-top:1px solid var(--border);padding-top:16px;display:flex;flex-direction:column;gap:10px;min-width:0}
.ss-bars{display:grid;grid-template-columns:max-content minmax(0,1fr) max-content;gap:8px 10px;align-items:center;font-size:13.5px}
.ss-bars .t{height:16px;border-radius:4px;background:var(--bg-elev);overflow:hidden}
.ss-bars .b{display:block;height:100%;border-radius:4px;background:#6d7bd6}
.ss-bars .b.p{background:#fbbf24}
.ss-bars .n{font-variant-numeric:tabular-nums;font-weight:700;text-align:right}
.ss-req,.ss-ctl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:12px}
.ss-req>div,.ss-out{background:var(--bg-elev);border:1px solid var(--border);border-radius:11px;padding:13px 14px}
.ss-big{font-size:24px;font-weight:800;font-variant-numeric:tabular-nums;margin:3px 0}
.ss-lab{display:flex;justify-content:space-between;gap:8px;font-size:13.5px;font-weight:700;margin-bottom:4px}
.ss-lab output{color:var(--cyan);font-variant-numeric:tabular-nums}
.ss-ctl input{width:100%;height:28px}
.ss-seg{display:flex;gap:6px}
.ss-seg button{flex:1;min-height:38px;border-radius:8px;border:1px solid var(--border);background:var(--bg-elev);color:var(--txt-1);font:inherit;font-size:13px;cursor:pointer}
.ss-seg button[aria-pressed=true]{border-color:var(--accent);background:var(--accent-bg);font-weight:800}
.ss-reset{margin-top:8px;min-height:34px;padding:0 12px;border-radius:8px;border:1px solid var(--border);background:transparent;color:var(--txt-1);font:inherit;font-size:13px;cursor:pointer}
.ss-scroll{overflow-x:auto}
.ss table{width:100%;border-collapse:collapse;font-size:13.5px}
.ss th,.ss td{padding:8px 9px;border-bottom:1px solid var(--border);text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.ss th{color:var(--txt-2);font-weight:700}
.ss th:first-child,.ss td:first-child{text-align:left}
.ss details{font-size:13.5px;color:var(--txt-2)}
.ss summary{cursor:pointer;color:var(--txt-1);font-weight:700;min-height:28px}
.ss dl{margin:8px 0 0}.ss dt{color:var(--txt-1);font-weight:700;margin-top:8px}.ss dd{margin:2px 0 0}
@media (max-width:640px){.ss table{font-size:12px}.ss th,.ss td{padding:7px 2px;white-space:normal;word-break:keep-all}}
.ss :focus-visible{outline:2px solid var(--cyan);outline-offset:2px}
"""

_JS = """(()=>{const D=__DATA__,$=i=>document.getElementById(i),B=[...document.querySelectorAll("#stockSense [data-r]")];let r=1;
const won=["원","엔","KRW","JPY"].includes(D.u);
const f=v=>Number(v).toLocaleString("ko-KR",won?{maximumFractionDigits:0}:{minimumFractionDigits:2,maximumFractionDigits:2})+D.u;
function draw(){const c=D.g[r][+$("ssG").value][+$("ssM").value],d=(c["값"]/D.p-1)*100;
const n=c["성장"]===null?"-":c["성장"].toFixed(1),m=c["률"].toFixed(1);$("ssG").setAttribute("aria-valuetext","연 "+n+"%");$("ssM").setAttribute("aria-valuetext",m+"%");
$("ssGo").textContent="연 "+(c["성장"]===null?"-":c["성장"].toFixed(1))+"%";$("ssMo").textContent=c["률"].toFixed(1)+"%";$("ssRo").textContent=c["할인"].toFixed(1)+"%";
$("ssV").textContent=c["값"]>0?f(c["값"]):"0 이하";
const w="매출이 "+D.y+"년 동안 해마다 "+n+"%씩 변하고 그 뒤 이익률 "+m+"%를 지킨다고 본 값입니다.";
$("ssT").textContent=(c["값"]<=0?"이 가정에서는 영업에서 버는 돈이 모자라 주주 몫이 0 이하로 계산됩니다.":Math.abs(d)<1?"종가 "+f(D.p)+""+(won&&D.u==="원"?"과":"와")+" 거의 같습니다.":"종가 "+f(D.p)+"보다 "+Math.abs(d).toFixed(0)+"% "+(d>0?"높습니다.":"낮습니다."))+" "+w;}
$("ssB").onclick=()=>{$("ssG").value=$("ssM").value=3;r=1;B.forEach(x=>x.setAttribute("aria-pressed",String(x.dataset.r==="1")));draw();};
$("ssG").oninput=$("ssM").oninput=draw;
B.forEach(b=>{b.onclick=()=>{r=+b.dataset.r;B.forEach(x=>x.setAttribute("aria-pressed",String(x===b)));draw();};});
draw();})();"""


def 화면(b: dict) -> str:
    """듀엣 보고서 맨 위에 넣는 카드(HTML + 스크립트)."""
    e, 주 = html.escape, b["주당단위"]
    줄 = sorted([(s, b["값"][s]) for s in 시나리오] + [("종가", b["종가"])], key=lambda t: t[1])
    큰 = max(v for _, v in 줄) or 1
    막대 = "".join(
        f'<span>{"시장 종가" if n == "종가" else n + " 시나리오"}</span><span class="t"><span class="b{" p" if n == "종가" else ""}" style="width:{max(0, v) / 큰 * 100:.1f}%"></span></span><span class="n">{주당표기(v, 주)}</span>'
        for n, v in 줄
    )
    요구 = "".join(f'<div><div class="ss-dim">{e(x["제목"])}</div><div class="ss-big">{e(x["값"])}</div><div class="ss-dim">{e(x["기준"])}. {e(x["견줌"])}.</div></div>' for x in b["요구"])
    동인 = "".join(f'<tr><td>{e(t["이름"])}</td><td>{주당표기(t["아래"], 주)} ({t["아래율"]:+.1f}%)</td><td>{주당표기(t["위"], 주)} ({t["위율"]:+.1f}%)</td></tr>' for t in b["동인"])
    점검 = "".join(f'<tr><td>{e(p["이름"])}</td><td>{p["실적"]}</td><td>{p["비관"]}</td><td>{p["기준"]}</td><td>{p["낙관"]}</td></tr>' for p in b["점검"])
    실 = b["실적"]
    기록 = f"최근 {실['년']}년 실제 영업이익률은 {실['이익률최저']:.1f}~{실['이익률최고']:.1f}%" + (f", 매출 증가율은 연평균 {실['성장']:.1f}%" if 실["성장"] is not None else "") + "였습니다."
    per = f" 종가를 주당순이익으로 나눈 배수(PER)는 {b['주가수익비율']:.1f}배입니다." if b["주가수익비율"] else f" {b['실적끝']} 순이익이 적자라 PER은 셈하지 않습니다."
    문 = lambda t: t if not t or t.endswith((".", "?", "!")) else t + "."
    길 = "".join(f"<p><strong>{머리}</strong> {e(문(글))}</p>" for 머리, 글 in (("값이 더 낮을 수 있는 이유", b["반론"] or b["장면"]["비관"]), ("값이 더 높을 수 있는 이유", b["장면"]["낙관"])) if 글)
    차이 = f"<p>{e(b['차이말'])}</p>" if b["차이말"] else ""
    길 += "".join(f"<p><strong>가정 가운데 주의해서 볼 것</strong> {e(문(x))}</p>" for x in b["참고"])
    자료 = json.dumps({"g": b["격자"], "p": b["종가"], "u": 주, "y": b["년수"]}, ensure_ascii=False).replace("</", "<\\/")
    다음 = f" 함께 볼 항목은 {e(b['다음점검']).rstrip('. ')}입니다." if b["다음점검"] and not b["다음점검"].rstrip(". ").endswith("다") else (" " + e(b["다음점검"]) if b["다음점검"] else "")
    return f"""<style>{_CSS}</style>
<section class="card ss" id="stockSense" aria-labelledby="ssTitle">
  <div><h2 id="ssTitle">처음 보는 분을 위한 주식 감각</h2>
  <p class="ss-dim">회사가 앞으로 벌 현금을 오늘 돈으로 바꿔 더한 값이 DCF 주당가치입니다. 가정에 따라 움직이는 범위로 읽습니다.</p>
  <p class="ss-dim">{고지} 종가는 {e(str(b["종가일"]))} 기준이라 오늘 주가와 다를 수 있습니다.</p></div>
  <div class="ss-block"><h3>1. 기준일 종가는 어디쯤인가</h3>
    <div class="ss-bars">{막대}</div>
    <p>{e(str(b['종가일']))} 종가의 위치는 <strong>{b['위치']}</strong>입니다. {b['위치말']}</p>
    {차이}
    <p>{e(_유지말(b))}{per}</p></div>
  <div class="ss-block"><h3>2. 이 종가가 맞으려면 무엇이 필요한가</h3>
    <div class="ss-req">{요구}</div>
    <p class="ss-dim">하나만 바꾸고 나머지는 기준 시나리오로 둔 결과입니다. 필요한 값이 실제 기록에서 얼마나 먼지 보고, 그 일이 가능한지 스스로 판단해 보십시오.</p></div>
  <div class="ss-block"><h3>3. 내 생각을 넣으면 얼마가 되는가</h3>
    <div class="ss-ctl">
      <div><label class="ss-lab" for="ssG"><span>매출 성장률(연평균)</span><output id="ssGo"></output></label><input id="ssG" type="range" min="0" max="6" step="1" value="3"></div>
      <div><label class="ss-lab" for="ssM"><span>장기 영업이익률</span><output id="ssMo"></output></label><input id="ssM" type="range" min="0" max="6" step="1" value="3"></div>
      <div><div class="ss-lab"><span>할인율</span><output id="ssRo"></output></div><div class="ss-seg" role="group" aria-label="할인율"><button type="button" data-r="0" aria-pressed="false">1%p 낮게</button><button type="button" data-r="1" aria-pressed="true">기준</button><button type="button" data-r="2" aria-pressed="false">1%p 높게</button></div></div>
    </div>
    <div class="ss-out" aria-live="polite"><div class="ss-dim">이 가정의 주당가치</div><div class="ss-big" id="ssV"></div><p id="ssT"></p><button type="button" class="ss-reset" id="ssB">기준 시나리오로 되돌리기</button></div>
    <p class="ss-dim">{기록} 147개 조합을 평가 엔진으로 미리 계산해 두었습니다.</p></div>
  <div class="ss-block"><h3>4. 무엇이 값을 가장 크게 움직이는가</h3>
    <div class="ss-scroll"><table><thead><tr><th>바뀌는 것</th><th>값이 내려갈 때</th><th>값이 올라갈 때</th></tr></thead><tbody>{동인}</tbody></table></div>
    <p>{e(_영향말(b))}</p></div>
  <div class="ss-block"><h3>5. {e(b['첫해'])} 연간 실적에서 맞춰 볼 숫자</h3>
    <div class="ss-scroll"><table><thead><tr><th>확인할 숫자</th><th>{e(b.get('점검끝', b['실적끝']))} 실제</th><th>비관</th><th>기준</th><th>낙관</th></tr></thead><tbody>{점검}</tbody></table></div>
    <p class="ss-dim">발표된 숫자가 어느 시나리오에 가까운지 가늠하는 표입니다. 한 해 실적만으로 장기 이익률까지 확인되지는 않습니다.{다음}</p></div>
  <div class="ss-block"><h3>6. 이 계산이 틀렸다면 무엇 때문일까</h3>
    {길}
    <p>영업가치의 {b['영구비중']:.0f}%가 {e(이(b['끝해']))} 지난 뒤 먼 미래의 현금흐름에서 나옵니다. 먼 미래를 조금만 다르게 봐도 값이 크게 달라집니다.</p>
    <details><summary>용어 풀이</summary><dl>
      <dt>영업이익률</dt><dd>매출 100에서 원가와 판매·관리비를 빼고 남는 몫입니다.</dd>
      <dt>할인율(WACC)</dt><dd>회사에 돈을 댄 주주와 채권자가 바라는 수익률의 평균입니다. 주주만 놓고 보면 보통 이보다 높습니다. 할인율이 높을수록 미래의 돈이 오늘 값으로 작아집니다.</dd>
      <dt>설비투자 ÷ 매출</dt><dd>매출 100 가운데 공장, 장비, 소프트웨어에 쓴 돈입니다.</dd>
      <dt>잉여현금흐름</dt><dd>영업으로 번 돈에서 세금, 설비투자, 운전자금을 빼고 남는 현금입니다.</dd>
      <dt>영구가치</dt><dd>추정기간이 끝난 뒤의 현금흐름을 한 번에 묶어 셈한 값입니다.</dd>
      <dt>역산(Reverse DCF)</dt><dd>지금 종가가 나오려면 어떤 가정이 필요한지 거꾸로 푸는 방법입니다.</dd></dl></details></div>
  <p class="ss-dim">교육과 정보 제공을 위한 화면입니다. 거래를 권하지 않으며, 값은 위에 적은 가정에서만 성립합니다.</p>
</section>
<script>{_JS.replace("__DATA__", 자료)}</script>"""
