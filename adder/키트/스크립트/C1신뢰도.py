# -*- coding: utf-8 -*-
"""C1신뢰도: C1 `핵심표본.json` 의 확정 신뢰도(강함 · 보통 · 약함)를 지시서 표대로 센다 (개정안 2-3).

종전에는 갈래가 표를 읽고 손으로 셌다. 도구 결함 줄 · 규모 표시 줄 · 동작 설명 줄까지 흔들린 자리로 세어 거의 모든 회차가 약함이었다.
이 도구는 표의 조건을 핵심표본 칸으로 다시 재고, 글로 적힌 흔들린 자리는 `C1신뢰도설정.json` 의 낱말로 나눈다.

개정안 넷:
  ① 도구 결함에서 온 줄은 「도구 표지」 로 따로 둔다. 등급에서 빼되 지우지 않는다(`도구표지[]` · 통지의 「도구 표지」 줄)
  ② 「부문 비중 확인 불가」 는 A1 원문이 다부문일 때만 ★ 다. 단일 사업이면 뺀다. A1 원문으로 못 가르면 센다(설정 `부문_A1미확인이면_셈`)
  ③ 경로 ⑤ 로 핵심을 채웠고 채운 곳의 접점이 모두 「유」 면 「⑤ 를 열었다」 는 표시다. 못 채웠거나 「유」 아닌 곳이 있으면 센다
  ④ 규모대 밖이지만 접점 「유」 는 표시다. 핵심에 「유」 아닌 회사가 있으면 규모 줄도 센다

진짜 문제는 가리지 않는다. 핵심 3곳 미만 · 핵심 접점 「유」 아닌 몫 과반은 글이 없어도 칸으로 재어 ★ 로 센다.
표에 없는 줄(갈래가 손으로 적은 우려)은 하나씩 흔들린 자리로 센다. ★ 는 표의 ★ 조건에서만 선다.

쓰기:
  python 스크립트/C1신뢰도.py --핵심 _raw/peers/핵심표본.json [--A1부문 단일|다부문 --A1근거 "접수번호 · 주석"] [--A1원천 _raw/원천_조립.json] [--쓰기]
  --쓰기 이면 `확정신뢰도` 를 새 꼴로 덮어쓰고 옛 값은 `확정신뢰도_이전` 에 남긴다. 없으면 화면과 --출력 에만 낸다
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

여기 = os.path.dirname(os.path.abspath(__file__))
설정길 = os.path.join(여기, "C1신뢰도설정.json")

_국내 = {"KR", "유가", "코스닥", "코넥스", "KOSPI", "KOSDAQ", "유가증권", "유가증권시장", "코스닥시장"}
구조종류 = {"부문비중", "핵심부족", "접점과반", "핵심비유", "경로5", "업종갈림"}


def 설정읽기(길=None):
    with open(길 or 설정길, encoding="utf-8") as f:
        return json.load(f)


def _값(s, k):
    v = s[k]
    return v["값"] if isinstance(v, dict) else v


def 시장(x, 대상시장=None):
    m = ("%s" % (x.get("시장") or "")).strip()
    if m.upper() in ("US", "NYSE", "NASDAQ", "미국"):
        return "US"
    if m in _국내 or m.upper() in _국내 or m.startswith("유가") or m.startswith("코스닥"):
        return "KR"
    if m:
        return m
    if ("%s" % (x.get("종목코드") or "")).strip().isdigit():
        return "KR"
    if x.get("티커"):
        return "US"
    return 대상시장


def 이름(x):
    return x.get("회사명") or x.get("티커") or x.get("종목코드") or "?"


def 접점(x):
    v = ("%s" % (x.get("사업접점") or x.get("접점") or "")).strip()
    for k in ("유", "미확인", "무"):
        if v.startswith(k):
            return k
    return "미확인"


def 대상시장(h):
    d = h.get("대상")
    if isinstance(d, dict):
        if ("%s" % (d.get("종목코드") or "")).strip().isdigit():
            return "KR"
        if d.get("티커") or d.get("CIK"):
            return "US"
    if h.get("대상_업종코드") or h.get("대상_매출액_억"):
        return "KR"
    if isinstance(d, str):
        return "KR" if re.search(r"(?<!\d)\d{6}(?!\d)", d) else "US"
    if h.get("대상CIK"):
        return "US"
    return None


def 글목록(h):
    """흔들린 자리 글을 모은다(옛 산출 꼴 모두). 이 도구가 칸으로 잰 줄(출처 「구조」)은 다시 읽지 않는다."""
    낸, 본 = [], set()

    def 넣기(x, 출처):
        if isinstance(x, dict):
            if x.get("출처") == "구조":
                return
            x = x.get("글") or ""
        x = ("%s" % x).strip()
        if x and x not in 본:
            본.add(x)
            낸.append((x, 출처))

    for x in h.get("흔들린자리_도구판정") or []:
        넣기(x, "도구")
    for x in h.get("흔들린자리") or []:
        넣기(x, "갈래")
    for x in h.get("확정신뢰도_사유") or []:
        넣기(x, "갈래")
    # 갈래가 손으로 쓴 옛 확정신뢰도만 읽는다. 이 도구가 쓴 것은 위 칸에서 다시 나오므로 읽지 않는다(다시 돌려도 같은 등급)
    for 키 in ("확정신뢰도", "확정신뢰도_이전"):
        c = h.get(키)
        if isinstance(c, dict) and c.get("도구") != "C1신뢰도.py":
            for k in ("흔들린자리", "도구표지", "표시", "알림"):
                for x in c.get(k) or []:
                    넣기(x, "갈래")
    return 낸


def 부문판정(h, A1부문=None, A1근거=None, A1원천=None, 문턱=0.10):
    """A1 원문으로 단일 · 다부문을 가른다. 사람(본선)이 준 값이 먼저, 다음 A1 원천_조립 의 부문 매출 칸."""
    if A1부문:
        return {"판정": A1부문, "근거": A1근거 or "본선이 준 값(근거 없음)"}
    if A1원천 and os.path.exists(A1원천):
        with open(A1원천, encoding="utf-8") as f:
            j = json.load(f)
        찾은 = []

        def 훑기(o, 길, 깊이=0):
            if 깊이 > 4 or not isinstance(o, dict):
                return
            for k, v in o.items():
                if isinstance(v, dict) and ("부문매출" in k or k in ("보고부문",)):
                    찾은.append((길 + "/" + k, v))
                elif isinstance(v, dict):
                    훑기(v, 길 + "/" + k, 깊이 + 1)

        훑기(j, "")
        for 길, v in 찾은:
            # 해마다 묶인 꼴이면 마지막 해를 쓴다
            if v and all(isinstance(x, dict) for x in v.values()):
                v = v[sorted(v)[-1]]
            수 = {}
            for k, x in v.items():
                if k in ("합계", "근거", "단위") or "합계" in k or k.lower().startswith("all other") or k.lower().startswith("unalloc"):
                    continue
                if isinstance(x, list):
                    x = next((y for y in reversed(x) if isinstance(y, (int, float))), None)
                if isinstance(x, (int, float)) and x > 0:
                    수[k] = float(x)
            합 = sum(수.values())
            if len(수) >= 1 and 합 > 0:
                큰 = [k for k, x in 수.items() if x / 합 >= 문턱]
                return {"판정": "다부문" if len(큰) >= 2 else "단일",
                        "근거": "A1 원천 %s: %s" % (길.lstrip("/"), " · ".join("%s %.1f%%" % (k, x / 합 * 100) for k, x in 수.items()))}
    return {"판정": "미확인", "근거": "A1 원문 부문 매출을 못 읽음: `--A1부문` 으로 준다"}


def 도구줄(g, 표):
    """도구 결함 줄인가. 사람 판단 줄은 아니다. 뜻이 넓은 낱말(오판 · 오염)은 도구 이름과 함께 나올 때만."""
    if any(w in g for w in 표.get("판단낱말", [])):
        return False
    if any(w in g for w in 표["낱말"]):
        return True
    return any(w in g for w in 표.get("조건낱말", [])) and any(w in g for w in 표.get("도구이름", []))


def 업종코드둘(글):
    m = re.search(r"등록 업종\s*(\d+)\s*와.*?업종\s*(\d+)", 글)
    return (m.group(1), m.group(2)) if m else None


def 매기기(h, s=None, A1부문=None, A1근거=None, A1원천=None):
    s = s or 설정읽기()
    표 = s["표조건"]
    핵 = [r for r in h.get("핵심") or [] if isinstance(r, dict)]
    예 = [r for r in h.get("예비") or [] if isinstance(r, dict)]
    t시장 = 대상시장(h)
    핵비유 = [r for r in 핵 if 접점(r) != "유"]

    별, 셈, 도구, 표시, 알림 = [], [], [], [], []
    종류본 = set()

    def 세기(종류, 글, 출처="구조", 별표=False):
        if 종류 and 종류 in 종류본:
            return
        if 종류:
            종류본.add(종류)
        (별 if 별표 else 셈).append({"종류": 종류 or "기타", "글": 글, "출처": 출처})

    # 구조로 재는 표 조건: 글이 없어도 선다
    if len(핵) < _값(s, "핵심최소"):
        세기("핵심부족", "★ 핵심 표본 %d곳: %d곳 미만(무차입 베타 세 값 대조 불성립)" % (len(핵), _값(s, "핵심최소")), 별표=True)
    if 핵 and len(핵비유) / len(핵) >= _값(s, "접점미확인비율"):
        세기("접점과반", "★ 핵심 표본의 사업 접점 「유」 아님 %d/%d(%s)" % (
            len(핵비유), len(핵), ", ".join("%s %s" % (이름(r), 접점(r)) for r in 핵비유)), 별표=True)
    if 핵비유:
        세기("핵심비유", "사업 접점 「유」 아닌 회사가 핵심에 들어옴: %s" % ", ".join("%s(%s)" % (이름(r), 접점(r)) for r in 핵비유))

    글들 = 글목록(h)

    # ② 부문 비중 확인 불가: A1 원문이 다부문일 때만 ★
    부문글 = [g for g, _ in 글들 if any(k in g for k in 표["부문비중"]) and ("불가" in g or "미확인" in g)]
    부문 = None
    if 부문글:
        부문 = 부문판정(h, A1부문, A1근거, A1원천, _값(s, "부문최소비중"))
        if 부문["판정"] == "다부문" or (부문["판정"] == "미확인" and _값(s, "부문_A1미확인이면_셈")):
            세기("부문비중", "★ 부문 비중 확인 불가: 단일 슬롯 선언(A1 %s · %s)" % (부문["판정"], 부문["근거"]), 별표=True)
        else:
            종류본.add("부문비중")
            표시.append({"종류": "부문비중", "글": "부문 비중 줄 뺌: A1 원문 단일 사업(%s)" % 부문["근거"], "출처": "구조"})

    # ③ 경로 ⑤: 열렸는지, 핵심을 무엇으로 채웠는지
    해외 = h.get("해외경로") if isinstance(h.get("해외경로"), dict) else {}
    오글 = [g for g, _ in 글들 if any(k in g for k in 표["경로5"])]
    국경핵 = [r for r in 핵 if "⑤" in ("%s" % r.get("경로", "")) or "해외" in ("%s" % r.get("경로", ""))
             or (t시장 and 시장(r, t시장) not in (None, t시장))]
    열림 = bool(해외.get("열림")) or bool(오글) or bool(국경핵) or any("⑤" in ("%s" % r.get("경로", "")) for r in 예)
    if 열림:
        if 국경핵 and all(접점(r) == "유" for r in 국경핵):
            종류본.add("경로5")
            표시.append({"종류": "경로5", "글": "경로 ⑤ 를 열어 핵심 %d곳을 채움(접점 유): %s" % (
                len(국경핵), ", ".join(이름(r) for r in 국경핵)), "출처": "구조"})
        else:
            까닭 = ("채운 곳 중 접점 「유」 아님: %s" % ", ".join("%s(%s)" % (이름(r), 접점(r)) for r in 국경핵 if 접점(r) != "유")
                  if 국경핵 else "핵심을 채우지 못함")
            세기("경로5", "국경 너머 동종 경로 ⑤ 를 열었다: %s%s" % (까닭, (" · " + 오글[0][:120]) if 오글 else ""))

    # ④ 규모대 밖 접점 유: 핵심 칸의 규모차이를 표시로
    def _밖(r):
        d = r.get("규모차이")
        if not isinstance(d, dict):
            return False
        대, 처 = "%s" % d.get("규모대", ""), "%s" % d.get("처리", "")
        return 대.startswith("밖") or "밖이어도" in 처 or 처.startswith("남김")

    밖유 = [r for r in 핵 if 접점(r) == "유" and _밖(r)]
    if 밖유:
        표시.append({"종류": "규모", "글": "규모대 밖 같은 사업(접점 유) 핵심 %d곳: %s" % (
            len(밖유), ", ".join("%s %s배" % (이름(r), r["규모차이"].get("매출배")) for r in 밖유)), "출처": "구조"})

    # 글로 적힌 줄 나누기: 표 조건 · 도구 표지 · 표시 · 알림 · 기타
    for g, 출처 in 글들:
        종류 = None
        for k, 낱말 in 표.items():
            if k.startswith("_"):
                continue
            if any(w in g for w in 낱말):
                if k == "완화":
                    m = re.search(r"완화[^\d]{0,40}?(\d+)\s*단", g)
                    if not m:
                        continue
                    if int(m.group(1)) < _값(s, "완화단수"):
                        알림.append({"종류": "완화", "글": g, "출처": 출처, "비고": "완화 %s단: 문턱 %d단 미만" % (m.group(1), _값(s, "완화단수"))})
                        종류 = "처리됨"
                        break
                종류 = k
                break
        if 종류 == "처리됨":
            continue
        if 종류 == "업종갈림":
            둘 = 업종코드둘(g)
            if 둘:
                a, b = 둘
                n = min(len(a), len(b))
                if n >= _값(s, "업종앞자리최소") and a[:n] == b[:n]:
                    도구.append({"글": g, "출처": 출처, "비고": "자리수만 다른 같은 업종: 도구가 자리수를 맞추지 않고 견줌(고침: peer_후보조립_국내.py)"})
                    continue
            세기("업종갈림", g.replace("★(도구) ", "").replace("★ ", ""), 출처)
            continue
        if 종류 in 구조종류:
            # 칸으로 다시 잰 줄만 건넌다. 못 잰 줄(부문 비중 어긋남 · 접점 근거 서술 등)은 흔들린 자리로 센다
            def _잰(k):
                if k == "부문비중":
                    return g in 부문글 and (k in 종류본 or any(x.get("종류") == k for x in 표시))
                return k in 종류본 or any(x.get("종류") == k for x in 표시)
            # 같은 줄에 든 다른 구조 조건이 다시 재졌으면 그 조건이 받는다(「경로 ⑤ ... 미확인 과반」)
            잰 = any(_잰(k) for k in 구조종류 if any(w in g for w in 표.get(k, [])))
            if not 잰:
                세기(None, g, 출처)
            continue
        if 종류 == "원문확인대상":
            # 핵심 밖 후보의 확인 숙제: 표의 ★ 조건이 아니다. 한 번만 센다
            세기("원문확인대상", "핵심 밖 후보 원문 확인 숙제가 남음(슬롯 줄 %d)" % sum(1 for x, _ in 글들 if any(w in x for w in 표["원문확인대상"])), 출처)
            continue
        if 종류:
            별표 = 종류 == "산업βU"
            세기(종류, g, 출처, 별표=별표)
            continue
        if 도구줄(g, s["도구표지"]):
            도구.append({"글": g, "출처": 출처})
            continue
        if any(w in g for w in s["표시"]["낱말"]):
            # 규모 줄은 접점 「유」 회사의 일이다. 「유」 아닌 핵심은 핵심비유 · 접점과반이 따로 센다
            if "미확인" in g:
                세기(None, g, 출처)
            else:
                표시.append({"종류": "규모", "글": g, "출처": 출처})
            continue
        if any(w in g for w in s["알림"]["낱말"]):
            알림.append({"종류": "동작", "글": g, "출처": 출처})
            continue
        세기(None, g.replace("★ ", "", 1) if g.startswith("★") else g, 출처)

    수 = len(셈) + len(별)
    if 별:
        등급 = "약함"
    elif 수 <= _값(s, "강함최대"):
        등급 = "강함"
    elif 수 <= _값(s, "보통최대"):
        등급 = "보통"
    else:
        등급 = "약함"
    취급 = {"강함": "통지", "보통": "통지 + 흔들린 자리 명시", "약함": "문항"}[등급]
    까닭 = "★ %d · 흔들린 자리 %d(★ 포함) · 도구 표지 %d(등급에서 뺌) · 표시 %d" % (len(별), 수, len(도구), len(표시))
    out = {"등급": 등급, "취급": 취급, "흔들린자리수": 수, "까닭": 까닭,
           "별": 별, "흔들린자리": 별 + 셈, "도구표지": 도구, "표시": 표시, "알림": 알림,
           "도구": "C1신뢰도.py", "설정": "C1신뢰도설정.json"}
    if 부문:
        out["A1부문"] = 부문
    return out


def 통지머리(c):
    줄 = ["확정 신뢰도: %s (%s): %s" % (c["등급"], c["취급"], c["까닭"])]
    for x in c["흔들린자리"]:
        줄.append("  흔들린 자리: %s" % x["글"])
    for x in c["표시"]:
        줄.append("  표시: %s" % x["글"])
    if c["도구표지"]:
        줄.append("  도구 표지 %d건(등급에서 뺌 · 도구 결함 목록으로 넘긴다):" % len(c["도구표지"]))
        for x in c["도구표지"]:
            줄.append("    - %s%s" % (x["글"][:200], (" [%s]" % x["비고"]) if x.get("비고") else ""))
    return "\n".join(줄)


def main(argv=None):
    p = argparse.ArgumentParser(description="C1 확정 신뢰도 매기기")
    p.add_argument("--핵심", required=True, help="_raw/peers/핵심표본.json")
    p.add_argument("--A1부문", choices=["단일", "다부문"], help="A1 원문의 보고부문 판정(부문 매출 10%% 이상 부문 수)")
    p.add_argument("--A1근거", help="A1 원문 근거(접수번호 · 주석 번호 · 부문 몫)")
    p.add_argument("--A1원천", help="A1 원천_조립.json(부문 매출 칸을 읽는다). 없으면 --핵심 옆 ../원천_조립.json")
    p.add_argument("--설정", help="설정 파일(기본 C1신뢰도설정.json)")
    p.add_argument("--출력", help="매긴 결과 JSON 을 쓸 곳")
    p.add_argument("--쓰기", action="store_true", help="핵심표본.json 의 확정신뢰도를 덮어쓴다(옛 값은 확정신뢰도_이전)")
    a = p.parse_args(argv)
    with open(a.핵심, encoding="utf-8") as f:
        h = json.load(f)
    원천 = a.A1원천 or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(a.핵심))), "원천_조립.json")
    c = 매기기(h, 설정읽기(a.설정), a.A1부문, a.A1근거, 원천)
    print(통지머리(c))
    if a.출력:
        with open(a.출력, "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False, indent=1)
    if a.쓰기:
        if "확정신뢰도" in h and h["확정신뢰도"] != c:
            h["확정신뢰도_이전"] = h["확정신뢰도"]
        h["확정신뢰도"] = c
        with open(a.핵심, "w", encoding="utf-8") as f:
            json.dump(h, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
