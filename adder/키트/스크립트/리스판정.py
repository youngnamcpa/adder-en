# -*- coding: utf-8 -*-
"""리스판정 — 회사 회계기준과 리스 구분을 보고 리스를 한 방식으로만 셈하게 한다(1.1.3 · US GAAP 운용리스 이중 차감).

    python 스크립트/리스판정.py <가정.json>                 # 판정 · 값 영향만(가정을 바꾸지 않는다)
    python 스크립트/리스판정.py <가정.json> --고치기        # 이중 차감이면 가정을 고친다(옛 판은 _raw/_리스판정전_<날>.json)

왜 — 키트의 리스 스위치 「포함」(기본)은 리스를 금융으로 본다: 리스부채(원천 39 · 47)를 브리지에서 빼고 사용권자산(19)을 상각 밑값에 더한다.
  K-IFRS · IFRS 16 회사는 리스료가 영업비용에 없어(사용권 상각 + 이자) 짝이 맞는다. **US GAAP 운용리스는 리스료(정액 리스 비용)가 영업비용 안에
  남는다** — 그 회사에 「포함」을 두면 리스료를 영업이익에서 한 번, 리스부채를 브리지에서 또 한 번 뺀다(이중 차감). 둘 중 하나만 한다.

판정 — 회계기준(메타.회계기준 → `_raw/원천_조립.json` 「리스구분.회계기준」 → 원천근거의 us-gaap · ifrs 표지 → 관할 US 면 US GAAP) ·
  리스 구분(원천_조립 「리스구분」 의 운용 · 금융 잔액 → 원천근거 39 · 47 의 OperatingLease 태그) · 스위치(리스부채포함) · 리스 재조정(영업비용에서 리스료를
  뺀 판 — `도착점.조정.리스재조정` 이나 `스위치사유.리스부채포함` 에 「리스료」 · 「재조정」 · 「영업비용에서 뺐」).
    이중 차감   US GAAP · 운용리스가 39 · 47 에 있다 · 스위치 포함 · 리스 재조정 없음
    한 방식     그 밖(IFRS · 제외 · 재조정한 판 · 운용리스 없음)
고치기: 금융리스(부채 · 사용권)만 금융 줄로 옮긴다: 금융리스부채를 차입 줄(38 유동성장기부채 · 45 사채 · 장기부채)로, 금융 사용권을 유형자산(17)으로.
  스위치(리스부채포함) 값 · 스위치사유 · 39 · 47 · 19 소비처 · 상각률(156)은 바꾸지 않는다. 사람 몫이라 물음으로 낸다(미국시험 5회 새 결함 3:
  옛 판은 스위치를 「제외」 로 두고 사실과 다른 사유를 적었고 소비처 39 · 47 을 비워 두었다). 운용리스 태그가 금융을 품은 합계인 열(원천 조립
  리스구분 「합계열」)은 그 금융 몫을 옮기고, 금융 몫을 모르는 열(「금융몫모름」, 10-Q)은 옮기지 않고 이자부부채 쪽 물음을 낸다.
값 영향: 엔진으로 「제외」 판(금융 몫을 옮기고 스위치 제외 · 운용리스 소비처 명시적 제외 · 상각률 환산)과 지금 판의 주당가치를 함께 낸다(값을
  지어내지 않는다. 그 판은 쓰지 않는다). 회사 · 업종 이름은 이 도구에 없다.
종료 코드 — 0 한 방식 · 1 이중 차감(고치기 전) · 2 입력 오류.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import io
import json
import os
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류  # noqa: E402

재조정말 = ("리스료", "재조정", "영업비용에서 뺐", "영업비용에서 제외", "operating lease cost")
운용말 = ("OperatingLease", "Operating lease", "operating lease", "운용리스", "운용 +", "리스 주석 운용")


def _n(x):
    try:
        return None if x is None or isinstance(x, bool) else float(x)
    except (TypeError, ValueError):
        return None


def _조립(가정경로):
    p = os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw", "원천_조립.json") if 가정경로 else None
    try:
        return json.load(io.open(p, encoding="utf-8")) if p and os.path.exists(p) else {}
    except (OSError, ValueError):
        return {}


def 회계기준(가정, 조=None):
    m = 가정.get("메타") or {}
    if m.get("회계기준"):
        return "%s" % m["회계기준"], "메타.회계기준"
    리 = ((조 or {}).get("리스구분") or {})
    if 리.get("회계기준"):
        return 리["회계기준"], "원천 조립(리스구분)"
    근 = json.dumps(가정.get("원천근거") or {}, ensure_ascii=False)
    if "us-gaap" in 근 or "OperatingLease" in 근:
        return "US GAAP", "원천근거의 us-gaap 태그"
    if "ifrs-full" in 근:
        return "IFRS", "원천근거의 ifrs-full 태그"
    관 = ("%s" % (m.get("관할") or "")).upper() or {"KRW": "KR", "USD": "US"}.get(("%s" % (m.get("표시통화") or "KRW")).upper(), "")
    if 관 == "KR":
        return "K-IFRS", "관할 KR"
    if 관 == "US":
        return "US GAAP", "관할 US(추정 — 메타.회계기준으로 밝힌다)"
    return None, "모름"


def _열들(가정):
    """원천 39 · 47 의 열(엔진 기간 축 차례) — 잔액일 셋(조립)과 같은 차례다."""
    from 엔진.읽개 import 축내기                              # noqa: PLC0415
    축 = 축내기(가정)
    return [축.ID[i] for i in 축.실적]


def 판정(가정, 가정경로=None):
    조 = _조립(가정경로)
    기준, 출 = 회계기준(가정, 조)
    스 = ((가정.get("스위치") or {}).get("리스부채포함") or "포함")
    사 = "%s" % ((가정.get("스위치사유") or {}).get("리스부채포함") or "")
    재 = bool(((가정.get("도착점") or {}).get("조정") or {}).get("리스재조정")) or any(w in 사 for w in 재조정말)
    리 = 조.get("리스구분") or {}
    근 = json.dumps({k: (가정.get("원천근거") or {}).get(k) for k in ("39", "47")}, ensure_ascii=False)
    태 = json.dumps((리.get("태그") or {}), ensure_ascii=False)
    운용 = (any(_n(v) for v in (리.get("운용부채유동") or []) + (리.get("운용부채비유동") or [])) or any(w in 근 for w in 운용말)
          or ("OperatingLease" in 태))
    원 = 가정.get("원천") or {}
    리합 = {k: (원.get(k) or {}) for k in ("39", "47")}
    out = {"회계기준": 기준, "회계기준출처": 출, "스위치": 스, "재조정": 재, "운용리스": bool(운용), "리스구분": bool(리), "리스행": 리합}
    try:                                                     # 기준일 열의 리스 금액(39 · 47 · 19) — 모두 0 이면 겹칠 것이 없다
        from 엔진.읽개 import _기준일값, 축내기               # noqa: PLC0415
        축 = 축내기(가정)
        금 = sum(abs(_n(_기준일값(가정, r, 축)) or 0.0) for r in (39, 47, 19))
    except Exception:                                        # noqa: BLE001
        금 = None
    out["리스금액"] = 금
    # 미국시험 5회 새 결함 3. 기준일 열 39 · 47 에 금융리스가 섞였는데 금액을 모르면(운용 태그가 합계 · 10-Q 는 금융 몫 태그 없음) 알린다.
    #   그 채로 스위치 「제외」 면 금융리스도 순차입에서 빠진다
    끝날 = (리.get("잔액일") or [None])[-1]
    if 끝날 and 끝날 in (리.get("금융몫모름") or []):
        앞 = [i for i, x in enumerate(리.get("합계열") or []) if x]
        앞금 = sum(_n((리.get(k) or [None] * (앞[-1] + 1))[앞[-1]]) or 0.0 for k in ("금융부채유동", "금융부채비유동")) if 앞 else None
        out["금융섞임"] = ("기준일 열(%s) 39 · 47 리스부채에 금융리스가 섞여 있다(운용리스 태그가 합계, 이 열의 금융 몫은 태그 없음%s). "
                       "주석에서 금액을 읽어 이자부부채 줄(38 · 45)로 옮길지 정한다. 섞인 채로 스위치 「제외」 면 금융리스도 순차입에서 빠진다"
                       % (끝날, (", 직전 합계 열 %s 금융리스 %.6g" % ((리.get("잔액일") or [])[앞[-1]], 앞금 / float(((가정.get("메타") or {}).get("환산배율")) or 1)))
                              if 앞금 else ""))
    미 = [x for x in (리.get("표시줄미확인") or []) if isinstance(x, dict) and "%s" % x.get("태그", "").startswith("FinanceLease")]
    if 미:
        out["표시줄미확인"] = ("%s 은 원천 조립이 리스 표시줄을 확인하지 못해 리스 금액을 다른 행에서 빼지 않았다(그 열은 리스가 두 번 들었을 수 있다). "
                         "--고치기 는 그 열의 금융 몫을 옮기지 않는다. 그 열 공시 인스턴스를 받아 원천 조립을 다시 돌리거나 원문으로 그 행 값을 고친다"
                         % " · ".join(sorted({"%s %d 행" % (x.get("잔액일"), x.get("행")) for x in 미})))
    if 기준 == "US GAAP" and 운용 and 스 == "포함" and not 재 and (금 is None or 금 > 0):
        out["판정"] = "이중 차감"
        out["까닭"] = ("US GAAP 운용리스 — 리스료가 영업비용에 남아 있는데 스위치 「포함」 이 리스부채(39 · 47)를 브리지에서 또 뺀다. 금융리스는 차입 줄로 옮기고 "
                     "스위치를 「제외」 로 두거나(운용리스를 영업으로), 영업비용에서 리스료를 뺀 재조정 판이면 그 근거를 스위치사유에 적는다")
    else:
        out["판정"] = "한 방식"
        out["까닭"] = ("회계기준 %s · 스위치 %s%s%s" % (기준 or "모름", 스, " · 리스 재조정" if 재 else "", "" if 운용 else " · 운용리스 없음"))
    # 거울 쪽 — IFRS 16 회사는 리스료가 영업비용에 없다(사용권 상각 + 이자). 그 회사에 「제외」 를 두면 리스부채는 브리지에서, 사용권 상각은
    # 상각 밑값에서 함께 빠져 리스 지출이 FCFF 에도 브리지에도 남지 않는다. 리스료를 원가 줄에 따로 넣은 판이면 그 근거를 스위치사유에 적는다
    if 기준 in ("K-IFRS", "IFRS") and 스 == "제외" and not 재 and 금:
        out["누락후보"] = ("%s 회사 — 리스료가 영업비용에 없는데 스위치 「제외」 가 리스부채(39 · 47)를 브리지에서, 사용권자산(19) 상각을 영업비용에서 함께 뺀다. "
                       "리스 지출이 어디에도 남지 않는다. 스위치를 「포함」 으로 두거나, 리스료를 영업비용 줄에 넣은 판이면 그 근거(「리스료」)를 스위치사유에 적는다" % 기준)
    return out


def 포함판(가정):
    """거울 쪽 값 영향 — 스위치만 「포함」 으로 돌린 사본."""
    a = copy.deepcopy(가정)
    a.setdefault("스위치", {})["리스부채포함"] = "포함"
    return a


def 고친판(가정, 가정경로=None):
    """금융리스 몫만 옮긴 가정 사본과 바꾼 것 목록(스위치 · 사유 · 소비처 · 156 은 그대로. 미국시험 5회 새 결함 3)."""
    조 = _조립(가정경로)
    리 = 조.get("리스구분") or {}
    a = copy.deepcopy(가정)
    원 = a.setdefault("원천", {})
    바꿈 = []
    try:
        열 = _열들(a)
    except Exception:                                        # noqa: BLE001
        열 = []
    n = len(리.get("잔액일") or [])
    # (미국시험 6회 결함 6, AZO D열) 원천 조립이 표시줄을 확인하지 못해 다른 행(35 · 53 · 17 따위)에서 빼지 않은 열: 그 열은 리스 금액이 그 행에도 남아 있을 수 있다.
    #   옮기면 넣을 행에 한 번 더 들어간다(17 에 금융 사용권 두 번). 그 열은 옮기지 않고 물음으로 남긴다
    _행칸 = {"FinanceLeaseLiabilityCurrent": "금융부채유동", "FinanceLeaseLiabilityNoncurrent": "금융부채비유동", "FinanceLeaseRightOfUseAsset": "금융사용권"}
    미확인 = {}
    for x in 리.get("표시줄미확인") or []:
        if isinstance(x, dict) and x.get("태그") in _행칸 and x.get("잔액일") in (리.get("잔액일") or []):
            미확인.setdefault((_행칸[x["태그"]], (리.get("잔액일") or []).index(x["잔액일"])), []).append(x)
    근옮김 = {}                                               # 행: [(열, 글)]. 원천근거에 덧붙일 것
    if 리 and 열 and n == len(열):
        for 칸, 뺄행, 넣을행 in (("금융부채유동", "39", "38"), ("금융부채비유동", "47", "45"), ("금융사용권", "19", "17")):
            값들 = 리.get(칸) or []
            if 뺄행 == "19" and any("FinanceLeaseRightOfUseAsset" in ("%s" % t) for t in ((리.get("태그") or {}).get("17") or [])):
                continue                                         # 17 이 이미 금융 사용권을 품었다(조립이 19 에서 뺐다)
            if 뺄행 == "19" and not any("FinanceLeaseRightOfUseAsset" in ("%s" % t) for t in ((리.get("태그") or {}).get("19") or [])):
                continue
            운용들 = 리.get({"39": "운용부채유동", "47": "운용부채비유동", "19": "운용사용권"}[뺄행]) or []
            for i, (c, v) in enumerate(zip(열, 값들)):
                v = _n(v)
                if not v:
                    continue
                배 = float(((a.get("메타") or {}).get("환산배율")) or 1)
                v = v / 배
                # 1.1.8 — 그 줄에 금융 몫이 이미 없으면(원천 조립 · A2 가 차입 줄로 갈랐다) 옮기지 않는다. 종전에는 두 번 옮겨 음수가 되거나(금융 > 운용)
                #   운용 몫을 차입으로 옮겼다(금융 < 운용). 그 줄 값이 「운용 + 금융」 보다 「운용만」 에 가까우면 이미 갈라졌다고 본다
                if (칸, i) in 미확인:
                    y = 미확인[(칸, i)][0]
                    바꿈.append("%s 금융 몫 %.6g 은 옮기지 않았다(%s 열): 원천 조립이 표시줄을 확인하지 못해 %s 행(표시줄 %s)에서 빼지 않은 열이다. 옮기면 리스가 두 번 든다. "
                              "그 열 공시 인스턴스를 받아 원천 조립을 다시 돌리거나 원문으로 %s 행 값을 고친 뒤 다시 돈다" % (칸, v, c, y.get("행"), y.get("줄"), y.get("행")))
                    continue
                현 = _n((원.get(뺄행) or {}).get(c)) or 0.0
                운 = (_n(운용들[i]) or 0.0) / 배 if i < len(운용들) else None
                if 현 < v - max(1e-9, abs(v) * 1e-9) or (운 is not None and abs(현 - 운) < abs(현 - (운 + v))):
                    바꿈.append("%s 금융 몫 %.6g 은 %s(%s 열 %.6g)에 없어 옮기지 않았다 — 이미 %s 쪽에 갈라져 있다고 본다" % (칸, v, 뺄행, c, 현, 넣을행))
                    continue
                for 행, 부호 in ((뺄행, -1), (넣을행, 1)):
                    줄 = 원.setdefault(행, {})
                    줄[c] = (_n(줄.get(c)) or 0.0) + 부호 * v
                    근옮김.setdefault(행, []).append("%s %s%.6g" % (c, "-" if 부호 < 0 else "+", v))
                바꿈.append("%s 금융 몫 %.6g 을 %s → %s 로(%s)" % (칸, v, 뺄행, 넣을행, c))
    else:
        바꿈.append("원천 조립의 리스구분이 없거나 열이 맞지 않아 금융리스 몫을 옮기지 못했다. 스위치를 「제외」 로 두면 39 · 47 에 든 금융리스 부채도 브리지에서 빠진다")
    # (미국시험 6회 결함 6, AZO) 값만 옮기고 원천근거를 그대로 두면 근거가 옮기기 전 값을 말한다(38 근거 「no such line 0」 인데 값 114.873).
    #   옮긴 행마다 근거 첫 칸(출처) 뒤에 옮긴 열 · 금액을 잇는다. 근거가 없던 행은 뺀 행의 기준일 · 확인상태로 세운다(넷째 칸 계정 분류는 건드리지 않는다)
    if 근옮김:
        근 = a.setdefault("원천근거", {})
        짝 = {"39": "38", "38": "39", "47": "45", "45": "47", "19": "17", "17": "19"}
        for 행, 글들 in 근옮김.items():
            덧 = "[계산] 리스판정 --고치기: 금융리스 몫 %s %s(원천 조립 리스구분 · %s 행과 맞바꿈)" % ("빼고" if 행 in ("39", "47", "19") else "더함", " · ".join(글들), 짝[행])
            옛 = 근.get(행)
            if isinstance(옛, list) and 옛:
                옛 = (list(옛) + [None] * 4)[:4]
                if 덧 not in ("%s" % (옛[0] or "")):
                    옛[0] = ("%s · %s" % (옛[0], 덧)) if 옛[0] else 덧
                근[행] = 옛
            else:
                남 = (list(근.get(짝[행]) or []) + [None] * 4)[:4] if isinstance(근.get(짝[행]), list) else [None] * 4
                근[행] = [덧, 남[1], 남[2], None]
    return a, 바꿈


def 제외판(가정, 가정경로=None):
    """값 영향을 보이려는 판(쓰지 않는다): 고친판 위에 스위치 「제외」 · 운용리스만 남은 19 · 39 · 47 소비처 「명시적 제외」 · 상각률(156) 환산.
    스위치 값과 소비처는 사람이 정한다. 이 판은 「제외」 로 정했을 때의 값을 보일 뿐이다."""
    a, 바꿈 = 고친판(가정, 가정경로)
    원 = a.setdefault("원천", {})
    try:
        열 = _열들(a)
    except Exception:                                        # noqa: BLE001
        열 = []
    a.setdefault("스위치", {})["리스부채포함"] = "제외"
    바꿈.append("스위치 리스부채포함 = 제외")
    # 1.1.4(R3) — 계정 분류도 스위치와 맞춘다: 운용리스만 남은 39 · 47(리스부채) · 19(사용권)는 브리지 · 영업자산 소비처에서 「명시적 제외」
    # (종전에는 소비처가 이자부부채 · 영업자산(사용권) 그대로라 마감 정합성 I-02 · I-03 · I-28 이 오류였다 — 엔진 값은 같다)
    소 = a.setdefault("소비처", {})
    if isinstance(소, dict):
        for 행 in ("19", "39", "47"):
            if 소.get(행) != "명시적 제외":
                바꿈.append("소비처 %s 「%s」 에서 「명시적 제외」 로" % (행, 소.get(행) or "비어 있음"))
                소[행] = "명시적 제외"
    # 1.1.4(P-01) — 상각률(156)을 「유형 + 사용권」 밑으로 잰 회차(근거 글에 사용권)는 사용권이 밑에서 빠지면 상각비가 줄어든다 — 그 비를 마지막 실적 열의
    # (유형 + 사용권) ÷ 유형 배로 옮겨 유형자산 밑으로 다시 잰다(근거가 유형자산만으로 잰 상각률이면 그대로 — 사용권 상각은 리스료와 겹친 몫이었다)
    import re as _re                                         # noqa: PLC0415
    근 = (a.get("근거") or {}).get("156")
    근글 = ("%s" % (근[0] if isinstance(근, (list, tuple)) and 근 else (근 or "")))
    방 = ((a.get("구조") or {}).get("투자") or {}).get("상각방식") or "상각률"
    벌 = (a.get("가정") or {}).get("156")
    if 방 == "상각률" and isinstance(벌, dict) and _re.search(r"사용권|right[- ]of[- ]use|\bROU\b", 근글, _re.I):
        실 = [c for c in (열 or []) if _n((원.get("17") or {}).get(c)) and _n((원.get("19") or {}).get(c)) is not None]
        if 실:
            c = 실[-1]
            v17, v19 = _n(원["17"][c]), _n(원["19"][c]) or 0.0
            k = (v17 + v19) / v17 if v17 else None
            if k and k > 1.0 + 1e-9:
                for s, 열값 in 벌.items():
                    if isinstance(열값, dict):
                        for cc, v in list(열값.items()):
                            if _n(v) is not None:
                                열값[cc] = _n(v) * k
                바꿈.append("상각률 156 을 %.3f배로(유형 + 사용권 밑 → 유형자산 밑 · %s 열 (%.6g + %.6g) ÷ %.6g)" % (k, c, v17, v19, v17))
                if isinstance(근, list) and 근:
                    근[0] = "%s · [계산] 1.1.4 리스판정 — 사용권을 상각 밑에서 뺀 판: 유형자산 밑으로 %.3f배" % (근[0], k)
    return a, 바꿈


def 값영향(가정, 고친, 가정경로=None):
    """지금 · 고친 판 · 브리지만(운용리스 부채만 39 · 47 에서 뺀 판 — 스위치 그대로)의 기준 주당가치. 고친 판과 브리지만의 차는 사용권 상각
    (영업비용의 리스료와 겹친 8번 상각 · 유지 투자)의 몫이다."""
    from 엔진.계산 import 계산                                # noqa: PLC0415
    지 = 계산(가정, "기준")["요약"]["주당가치"]
    새 = 계산(고친, "기준")["요약"]["주당가치"]
    out = {"지금": 지, "고친판": 새, "변화": ((새 - 지) / 지) if 지 else None}
    리 = (_조립(가정경로).get("리스구분") or {})
    try:
        열 = _열들(가정)
    except Exception:                                        # noqa: BLE001
        열 = []
    if 리 and 열 and len(리.get("잔액일") or []) == len(열):
        b = copy.deepcopy(가정)
        배 = float(((b.get("메타") or {}).get("환산배율")) or 1)
        for 칸, 행 in (("운용부채유동", "39"), ("운용부채비유동", "47")):
            for c, v in zip(열, 리.get(칸) or []):
                if _n(v):
                    줄 = b.setdefault("원천", {}).setdefault(행, {})
                    줄[c] = (_n(줄.get(c)) or 0.0) - _n(v) / 배
        br = 계산(b, "기준")["요약"]["주당가치"]
        out.update({"브리지만": br, "브리지만변화": ((br - 지) / 지) if 지 else None})
    return out


def 물음들(가정, 판, 영=None):
    """사람이 정할 것: 스위치 값 · 운용리스 소비처 · 금융리스 이자부부채 · 상각률. 글 목록(도구는 값을 정하지 않는다)."""
    낸 = []
    스 = 판.get("스위치")
    값 = ""
    if 영 and 영.get("변화") is not None:
        값 = " 「제외」 로 두면 기준 주당가치 %+.2f%%(그 가운데 브리지 몫 %s)." % (100 * 영["변화"], ("%+.2f%%" % (100 * 영["브리지만변화"])) if 영.get("브리지만변화") is not None else "모름")
    낸.append("스위치 리스부채포함(지금 「%s」): US GAAP 운용리스는 리스료가 영업비용에 남아 「포함」 이면 이중 차감이다.%s 「제외」 로 둘지, 영업비용에서 "
              "리스료를 뺀 재조정 판이면 그 근거를 스위치사유에 적을지 정한다" % (스, 값))
    소 = 가정.get("소비처") if isinstance(가정.get("소비처"), dict) else {}
    낸.append("소비처 19 · 39 · 47(지금 %s): 「제외」 로 두면 운용리스만 남은 세 줄의 분류(보통 「명시적 제외」)를 함께 적는다. 비워 두면 스캐폴드 기본 "
              "(사용권 영업자산 · 리스부채 이자부부채)으로 읽혀 15번 I-02 · I-28 과 자체검사 21 보존이 걸린다"
              % " · ".join("%s %s" % (k, 소.get(k) or "비어 있음") for k in ("19", "39", "47")))
    if 판.get("금융섞임"):
        낸.append("이자부부채: " + 판["금융섞임"])
    if 판.get("표시줄미확인"):
        낸.append("옛 열 리스: " + 판["표시줄미확인"])
    근 = (가정.get("근거") or {}).get("156")
    근글 = ("%s" % (근[0] if isinstance(근, (list, tuple)) and 근 else (근 or "")))
    import re as _re                                         # noqa: PLC0415
    if _re.search(r"사용권|right[- ]of[- ]use|\bROU\b", 근글, _re.I):
        낸.append("상각률 156: 근거가 사용권을 밑에 넣어 잰 비다. 「제외」 로 두면 사용권이 상각 밑에서 빠지니 유형자산 밑으로 다시 잰다(「제외」 판 값 영향에 반영)")
    return 낸


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:                                        # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description="리스를 한 방식으로만 — US GAAP 운용리스 이중 차감 판정 · 고치기")
    ap.add_argument("가정")
    ap.add_argument("--고치기", action="store_true")
    a = ap.parse_args(argv)
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
        판 = 판정(가정, a.가정)
    except (OSError, ValueError) as e:
        print("입력오류 — %s" % e)
        return 입력오류
    print("리스 판정 — %s (%s) · 회계기준 %s(%s)" % (판["판정"], 판["까닭"], 판["회계기준"], 판["회계기준출처"]))
    if 판["판정"] != "이중 차감":
        return 통과
    고친, 바꿈 = 제외판(가정, a.가정)
    영 = None
    try:
        영 = 값영향(가정, 고친, a.가정)
        print("  값 영향(「제외」 판): 기준 주당가치 %.6g 에서 %.6g (%+.2f%%)%s" % (영["지금"], 영["고친판"], 100 * (영["변화"] or 0),
              (" · 그 가운데 브리지(운용리스 부채만) %+.2f%%" % (100 * 영["브리지만변화"])) if 영.get("브리지만변화") is not None else ""))
    except Exception as e:                                   # noqa: BLE001
        print("  값 영향 — 셈 실패: %s" % e)
    for x in 바꿈:
        print("  · 「제외」 판: " + x)
    print("  사람이 정할 것(도구는 바꾸지 않는다):")
    for x in 물음들(가정, 판, 영):
        print("  ? " + x)
    if not a.고치기:
        print("  가정을 바꾸지 않았다. 금융리스 몫을 옮기려면 --고치기(스위치 · 소비처는 바꾸지 않는다)")
        return 발견
    고친, 옮김 = 고친판(가정, a.가정)
    if 고친 == 가정:
        print("  옮길 금융리스 몫이 없어 가정을 바꾸지 않았다")
        return 발견
    for x in 옮김:
        print("  · 옮김 " + x)
    백 = os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw", "_리스판정전_%s.json" % datetime.date.today().isoformat())
    os.makedirs(os.path.dirname(백), exist_ok=True)
    with io.open(백, "w", encoding="utf-8") as f:
        json.dump(가정, f, ensure_ascii=False, indent=1)
    with io.open(a.가정, "w", encoding="utf-8") as f:
        json.dump(고친, f, ensure_ascii=False, indent=1)
    print("  금융리스 몫을 옮겼다: %s (옛 판 %s). 스위치 · 소비처는 그대로다" % (a.가정, 백))
    return 발견


if __name__ == "__main__":
    sys.exit(main())
