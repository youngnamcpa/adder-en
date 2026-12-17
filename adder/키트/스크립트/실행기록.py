# -*- coding: utf-8 -*-
"""실행기록: 무거운 도구(워크북마감 · 대조)가 결과 곁에 남기는 실행 기록과 그 확인.

레터 게이트는 결과 파일의 글만 읽어 통과를 판정했다. 「마감」 판정과 빈 미완목록만 적은 JSON, 「어긋난 자리 0곳」 한 줄 파일로
⑤ · ⑥ 을 넘을 수 있었다. 이 두 도구는 다시 돌리는 값이 크므로(엑셀 재계산) 게이트가 새로 돌리지 않는다.
대신 도구가 결과를 쓸 때 입력 해시(가정 · 워크북)와 결과 파일 해시를 함께 적은 기록을 결과 곁(`<결과>.실행.json`)에 남긴다.
게이트와 넘긴몫은 기록의 입력 해시가 지금 입력과 같고 결과 파일 해시가 기록과 같을 때만 그 파일을 받는다.
결과 파일만 꾸미면 해시가 기록과 어긋나 막힌다. 기록이 없는 파일은 받지 않는다(도구를 다시 돌린다).
마감 기록은 기록이 가리키는 마감본 파일까지 본다. 그 파일이 있고 해시가 같아야 하며, 저장값(1번 시나리오별 결과 아홉 칸 ·
2번 계산값 칸 · 15번 총괄 칸의 미결 수)이 마감 기록의 엔진 값 · 판정과 맞아야 한다(`마감본맞대기`).

대조는 게이트 ⑤ 가 확인된 마감본으로 새로 돌려 센다(`대조받기` 의 새로). 대조 기록은 레터 글이 읽는 자리에만 쓴다.

한계: 마감 기록 확인은 무결성 확인이지 위조 방지가 아니다. 결과 · 기록 · 원본 파일(마감본 워크북의 저장값까지)을 함께 꾸미면 못 막는다.
기록에 서명 열쇠가 없으므로 기록을 쓰는 함수를 직접 부르면 기록도 만들 수 있다. 막는 것은 낡은 파일 · 다른 판의 파일 ·
결과 파일 하나만 손댄 경우다.

기록 꼴: {"도구", "시각", "입력": {"가정": {"해시", "값해시"}, ...}, "결과": {파일 이름: sha256}, "요약": {...}}
"""
from __future__ import annotations

import datetime
import glob
import hashlib
import io
import json
import os

꼬리 = ".실행.json"


def 파일해시(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def 가정해시들(가정):
    """{"해시": 전체(레터 장부 · 게이트와 같은 셈), "값해시": 글 블록 뺀 해시}."""
    import 가정해시 as _가해                                  # noqa: PLC0415
    깨끗 = {k: v for k, v in (가정 or {}).items() if not ("%s" % k).startswith("_경로")}
    h = hashlib.sha256(json.dumps(깨끗, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()
    return {"해시": h, "값해시": _가해.값(깨끗)}


def 기록곳(결과):
    return 결과 + 꼬리


def 남기기(도구, 결과들, 가정, 입력=None, 요약=None, 곁없이=()):
    """결과 파일마다 곁에 같은 기록을 쓴다. 결과들 = 경로 목록(없는 경로는 건너뛴다). 곁없이 = 해시만 적고 곁에 기록을 두지 않을
    결과(납품 워크북 · 사용자 폴더에 기록 파일을 늘리지 않는다). 쓴 기록 경로 목록을 낸다."""
    있는 = [p for p in 결과들 if p and os.path.isfile(p)]
    더 = [p for p in 곁없이 if p and os.path.isfile(p)]
    기록 = {"도구": 도구, "시각": datetime.datetime.now().isoformat(timespec="seconds"),
          "입력": dict({"가정": 가정해시들(가정)}, **(입력 or {})),
          "결과": {os.path.basename(p): 파일해시(p) for p in 있는 + 더},
          "요약": 요약 or {}}
    낸 = []
    for p in 있는:
        q = 기록곳(p)
        with io.open(q, "w", encoding="utf-8") as f:
            json.dump(기록, f, ensure_ascii=False, indent=1)
        낸.append(q)
    return 낸


def 확인(결과, 도구, 가정, 입력=None):
    """(기록 또는 None, 걸림 목록)을 낸다. 걸림이 비면 받는다.
    결과 파일 해시 = 기록 · 기록의 가정 해시(전체 또는 값해시) = 지금 가정 · 기록의 다른 입력 해시 = `입력` 에 준 값."""
    이름 = os.path.basename(결과 or "")
    if not 결과 or not os.path.isfile(결과):
        return None, ["%s 결과 파일이 없다" % 도구]
    q = 기록곳(결과)
    try:
        기록 = json.load(io.open(q, encoding="utf-8"))
    except (OSError, ValueError):
        return None, ["%s 의 실행 기록(%s)이 없다: 도구가 남긴 기록이 없는 결과는 받지 않는다(도구 %s 을 다시 돌린다)" % (이름, os.path.basename(q), 도구)]
    걸림 = []
    if not isinstance(기록, dict) or 기록.get("도구") != 도구:
        return None, ["%s 의 실행 기록이 %s 의 것이 아니다" % (이름, 도구)]
    if (기록.get("결과") or {}).get(이름) != 파일해시(결과):
        걸림.append("%s 이 실행 기록의 결과 해시와 다르다(도구가 쓴 뒤 바뀐 파일)" % 이름)
    지금 = 가정해시들(가정)
    기가 = (기록.get("입력") or {}).get("가정") or {}
    if 기가.get("해시") != 지금["해시"] and 기가.get("값해시") != 지금["값해시"]:
        걸림.append("%s 의 실행 기록 가정 해시가 지금 가정과 다르다(다른 판의 가정으로 돈 결과)" % 이름)
    for k, v in (입력 or {}).items():
        if v is not None and (기록.get("입력") or {}).get(k) != v:
            걸림.append("%s 의 실행 기록 입력 %s 이 지금 입력과 다르다(기록 %s · 지금 %s)"
                      % (이름, k, ("%s" % ((기록.get("입력") or {}).get(k)))[:12], ("%s" % v)[:12]))
    return 기록, 걸림


def 마감후보(회차):
    """회차 바로 아래 · _raw · 한 단계 아래 폴더의 `*마감*.json`(실행 기록 파일은 뺀다)."""
    후보 = set(glob.glob(os.path.join(회차, "*마감*.json")) + glob.glob(os.path.join(회차, "_raw", "*마감*.json"))
             + glob.glob(os.path.join(회차, "*", "*마감*.json")))
    return sorted(p for p in 후보 if not p.endswith(꼬리))


def _마감꼴(p):
    try:
        d = json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and "판정" in d and "가정" in d else None


def _수(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _같은수(a, b):
    return a is not None and b is not None and abs(a - b) <= max(1e-6, 1e-6 * abs(b))


def 마감본곳(마, 마곳=None):
    """마감 기록이 가리키는 마감본 경로. 회차를 옮겼으면 마감 기록 곁의 같은 이름 파일."""
    p = ((마 or {}).get("워크북") or {}).get("마감본")
    if not p:
        return None
    if not os.path.isabs(p) and 마곳:                       # 상대 경로는 마감 기록 곁에서 푼다
        r = os.path.join(os.path.dirname(os.path.abspath(마곳)), p)
        if os.path.isfile(r):
            return r
    if os.path.isfile(p):
        return p
    q = os.path.join(os.path.dirname(os.path.abspath(마곳)), os.path.basename(p)) if 마곳 else None
    return q if q and os.path.isfile(q) else None


def 마감본맞대기(마, 마곳=None, 기록=None):
    """마감 기록과 마감본 파일을 맞대 걸림 목록을 낸다. 마감본이 있고 해시 = 마감 기록 = 실행 기록,
    1번 시나리오별 결과 아홉 칸 = 마감 기록 엔진 값, 2번 계산값 칸(납품 시나리오 · 저장된 계산값) = 엔진 값,
    15번 총괄 칸(저장된 미결 수)이 판정과 맞는다(「마감」 이면 사람대기목록 몫 · 없으면 0)."""
    p = 마감본곳(마, 마곳)
    if not p:
        return ["마감 기록이 가리키는 마감본 파일이 없다(%s)" % os.path.basename(((마 or {}).get("워크북") or {}).get("마감본") or "?")]
    걸림 = []
    h = 파일해시(p)
    if h != ((마.get("워크북") or {}).get("파일해시")):
        걸림.append("마감본 %s 의 해시가 마감 기록의 파일 해시와 다르다" % os.path.basename(p))
    if 기록 is not None and (기록.get("결과") or {}).get(os.path.basename(p)) != h:
        걸림.append("마감본 %s 의 해시가 실행 기록과 다르다" % os.path.basename(p))
    if 걸림:
        return 걸림
    try:
        import openpyxl                                    # noqa: PLC0415
        import 좌표                                         # noqa: PLC0415
        import 워크북마감 as _마                             # noqa: PLC0415
        지 = 좌표.지도찾기(p)
        wb = openpyxl.load_workbook(p, data_only=True)
    except Exception as e:                                 # noqa: BLE001
        return ["마감본 %s 을 읽지 못했다(%s: %s)" % (os.path.basename(p), type(e).__name__, str(e)[:120])]

    def 값(시트, 열, 번=None):
        try:
            이름, 칸 = 지.자리(시트, 열, 번)
        except Exception:                                  # noqa: BLE001
            return None
        return wb[이름][칸].value if 칸 and 이름 in wb.sheetnames else None
    엔 = 마.get("엔진") or {}
    다른 = []
    for 키, 번 in _마.결과줄.items():
        for 시, 열 in _마.결과열.items():
            w, e = _수(값("1", 열, 번)), _수((엔.get(시) or {}).get(키))
            if not _같은수(w, e):
                다른.append("1번 %s %s 워크북 %s · 기록 %s" % (시, 키, w, e))
    납품 = 값(*_마.적용시나리오칸)
    납품 = ("%s" % 납품).strip() if 납품 else None
    if 납품 not in _마.시나리오목록:
        다른.append("1번 적용 시나리오 칸이 비었거나 낯설다(%s)" % 납품)
    else:
        첫열 = 지.기간열()[0]
        for 키, 번 in _마.계산줄.items():
            w, e = _수(값("2", 첫열, 번)), _수((엔.get(납품) or {}).get(키))
            if w is None:
                다른.append("2번 %s 칸에 저장된 계산값이 없다(재계산한 마감본이 아니다)" % 키)
            elif not _같은수(w, e):
                다른.append("2번 %s(%s) 워크북 %s · 기록 %s" % (키, 납품, w, e))
    총 = 값("15", "결과", 8)
    총수 = _수(총)
    # 「마감」 이면 총괄은 사람대기목록(⑤ 넘긴 몫이 세는 15번 검토사항) 가운데 납품 시나리오에서 울리고 의견 칸이 빈 줄의 수다(없으면 0).
    # 15번 총괄 칸과 같은 셈(`워크북마감` 총괄 · 울림 1 이고 검토사항이면 의견이 빔)
    대기번호 = {"%s" % x.get("번호") for x in (마.get("사람대기목록") or []) if isinstance(x, dict)}
    기대 = sum(1 for x in (마.get("모델점검") or []) if isinstance(x, dict) and x.get("id") in 대기번호
             and x.get("구분") == "검토사항" and (x.get("판정") or {}).get(납품) in (1, 1.0) and not ("%s" % (x.get("의견") or "")).strip())
    if 마.get("판정") == "마감" and 총수 != 기대:          # 미완인데 총괄 0 은 도구 점검 미완일 수 있어 보지 않는다
        다른.append("마감 기록은 「마감」 인데 15번 총괄 칸의 저장된 미결 수가 %s 다(사람대기목록 몫 %d)" % (총, 기대))
    if 다른:
        걸림.append("마감본 %s 의 저장값이 마감 기록과 다르다: %s" % (os.path.basename(p), " · ".join(다른[:4])))
    return 걸림


def _마감확인(p, 가정):
    """마감 기록 파일 하나를 본다. 낸 것: (기록 dict 또는 None, 실행 기록, 걸림)."""
    d = _마감꼴(p)
    if d is None:
        return None, None, ["워크북 마감 기록을 못 읽었다(%s)" % os.path.basename(p)]
    기록, 걸림 = 확인(p, "워크북마감", 가정)
    if not 걸림:
        걸림 = 마감본맞대기(d, p, 기록)
    if 걸림:
        return None, 기록, 걸림
    d["_파일"] = p
    return d, 기록, []


def 마감받기(회차, 가정, 지정=None):
    """게이트 ⑥ · 넘긴몫 · 레터가 같이 쓰는 워크북 마감 기록. 낸 것: (기록 dict 또는 None, 경로 또는 None, 걸림 목록).
    받는 조건(`_마감확인`): 실행 기록의 입력 가정 해시 = 지금 가정, 결과 해시 = 파일, 마감본 파일과 저장값이 마감 기록과 맞음.
    지정이 있으면 그 파일 하나만 본다. 없으면 회차의 후보 가운데 이 조건을 채우는 것만 남긴다. 남은 것의 내용이 하나면 그것을 받고,
    내용이 다른 것이 둘 이상이면 아무것도 받지 않는다(--마감 으로 하나를 준다). 파일 수정 시각이나 기록 시각으로 고르지 않는다."""
    if 지정:
        d, _기록, 걸림 = _마감확인(지정, 가정)
        return (d, 지정, []) if d is not None else (None, 지정, 걸림)
    받은, 버린 = {}, []
    for p in 마감후보(회차):
        if _마감꼴(p) is None:
            continue
        d, _기록, 걸림 = _마감확인(p, 가정)
        if 걸림:
            버린.append("%s: %s" % (os.path.relpath(p, 회차), 걸림[0]))
            continue
        받은.setdefault(파일해시(p), []).append((p, d))
    if not 받은:
        return None, None, (["확인되는 워크북 마감 기록이 없다"] + 버린[:3]) if 버린 else []
    if len(받은) > 1:
        return None, None, ["확인되는 워크북 마감 기록이 내용이 다른 것 %d개다(%s): --마감 으로 하나를 준다"
                            % (len(받은), " · ".join(os.path.relpath(v[0][0], 회차) for v in 받은.values()))]
    p, d = min(next(iter(받은.values())), key=lambda x: x[0])          # 같은 내용의 사본이면 경로 차례로 하나
    return d, p, []


def 대조후보(회차, 지정=None):
    """회차 `_raw` 와 `_raw/*/` 의 `대조*.txt` · `_대조*.txt`(`도구대조` 제외) 가운데 「어긋난 자리 N곳」 이 있는 파일을 [(N, 경로)] 로 낸다(최근 것부터).
    지정이 있으면 그 파일 하나."""
    import re                                              # noqa: PLC0415
    if 지정:
        후보 = [지정]
    else:
        r = os.path.join(회차 or "", "_raw")
        폴더 = ([r] + [os.path.join(r, d) for d in os.listdir(r) if os.path.isdir(os.path.join(r, d))]) if (회차 and os.path.isdir(r)) else []
        후보 = [p for d in 폴더 for 꼴 in ("대조*.txt", "_대조*.txt") for p in glob.glob(os.path.join(d, 꼴))
              if os.path.isfile(p) and "도구" not in os.path.basename(p)]
        후보 = sorted(set(후보), key=lambda p: (-round(os.path.getmtime(p)), os.path.basename(p).startswith("_"), p))
    낸 = []
    for p in 후보:
        try:
            m = re.findall(r"어긋난 자리 (\d+)곳", io.open(p, encoding="utf-8", errors="ignore").read())
        except Exception:                                  # noqa: BLE001
            m = []
        if m:
            낸.append((int(m[-1]), p))
    return 낸


def 대조받기(회차, 가정, 지정=None, 마감본해시=None, 새로=None):
    """게이트 ⑤ 와 레터가 같이 쓰는 대조 결과. 낸 것: (N 또는 None, 경로 또는 None, 걸림 목록).
    새로 = (마감본 경로, 가정 경로) 를 주면(게이트 ⑤) 대조.py 의 맞대기를 그 마감본으로 새로 돌려 N 을 직접 센다. 넘긴 파일(지정, 없으면
    회차의 가장 최근 대조 결과)은 쓰지 않고 맞대기만 한다. 그 파일의 N 이 새 N 과 다르면 걸림이다. 파일이 없어도 새 N 으로 센다.
    새로 가 없으면(레터 글) 실행 기록이 맞고(가정 해시 · 결과 해시) 기록의 워크북 해시가 마감본 해시와 같고 기록의 어긋난 자리 수가
    파일과 같은 첫 파일을 받는다. 마감본 해시를 모르면(확인된 마감 기록이 없으면) 받지 않는다."""
    if not 마감본해시:
        return None, None, ["확인된 마감본이 없어 대조 결과를 받지 않는다"]
    if 새로:
        마감본, 가정경로 = 새로
        try:
            import 대조 as _대                                  # noqa: PLC0415
            if 파일해시(마감본) != 마감본해시:
                return None, None, ["대조할 마감본의 해시가 확인된 마감본과 다르다"]
            _글, n = _대.대조(마감본, 가정경로)
            지문경보 = list(getattr(_대.대조, "지문경보", []) or [])
        except BaseException as e:                         # noqa: BLE001 (대조 안의 SystemExit 포함)
            return None, None, ["대조를 새로 돌리지 못했다(%s: %s)" % (type(e).__name__, str(e)[:160])]
        걸림 = ["대조 지문 경보: %s" % x for x in 지문경보[:3]]
        후보 = 대조후보(회차, 지정)
        p = 후보[0][1] if 후보 else None
        if 후보 and 후보[0][0] != n:
            걸림.append("대조 결과 파일 %s 의 어긋난 자리 %d곳이 새로 돌린 대조 %d곳과 다르다" % (os.path.basename(p), 후보[0][0], n))
        elif 지정 and not 후보:
            걸림.append("넘긴 대조 결과 파일(%s)에서 「어긋난 자리 N곳」 을 못 읽었다" % os.path.basename(지정))
        return n, p, 걸림
    버림 = []
    for n, p in 대조후보(회차, 지정):
        기록, 걸 = 확인(p, "대조", 가정, 입력={"워크북해시": 마감본해시})
        if not 걸 and (기록.get("요약") or {}).get("어긋난자리") != n:
            걸 = ["%s 의 어긋난 자리 %d곳이 실행 기록(%s)과 다르다" % (os.path.basename(p), n, (기록.get("요약") or {}).get("어긋난자리"))]
        if 걸:
            버림.append(" · ".join(걸))
            continue
        return n, p, []
    return None, None, 버림
