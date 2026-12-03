# -*- coding: utf-8 -*-
"""리포트사다리: B1 · B2 가 웹 검색으로 얻은 리포트 주소를 금지 출처와 열 후보로 가르고, 다음 사다리 단계를 찍는다(네트워크 0회).

왜 있나 (2026-12-03 7차 12번)
    B1 의 리포트 검색이 네이버 리서치 PDF 주소(네이버 정적 파일 호스트)만 돌려주었다. B1 은 금지 규정으로 열지 않았고
    사다리를 「검색」 한 줄로 끝냈다. 증권사 자체 공개 페이지 · KIRS · 회사 IR · 1차 공시로 내려가는 다음 단계를 적지 않았다.
    이 도구는 검색 결과에서 금지 출처를 빼고, 남은 주소와 다음 단계(명령 · 검색어)를 낸다. 기본은 주소를 열지 않는다.

robots 단계 (2026-12-03 8차 20번)
    8차 B1 이 robots.txt 를 보기 전에 증권사 PDF 를 받았다. 열 후보를 받을 때는 이 도구의 `--받기` 로 받는다.
    후보마다 그 호스트의 robots.txt 를 먼저 읽고(`IR묶음.robots판정`, 같은 사용자 에이전트), 허용일 때만 받는다.
    robots 가 금지면 「막힘(robots 금지)」, robots.txt 를 읽지 못하면(망 오류 · 5xx) 「확인 못 함」 으로 적고 받지 않는다.
    받은 것은 첫 바이트가 `%PDF` 일 때만 `_raw/리포트/` 에 둔다(파일 하나 상한 `IR묶음.웹받기상한MB`). 받지 않고 판정만 보려면 `--robots만`.
    결과는 `robots[]`(주소 · 판정 · robots 글 · 파일 · 해시)로 내고, `--적기` 면 사다리 줄에 함께 적는다.

금지 출처
    `IR묶음.안쓰는곳`(리포트출처.md 「쓰지 않는 곳」 · 공통 규칙)에 아래 `더금지` 를 더한다.
    pstatic.net 은 네이버 리서치 PDF 가 걸리는 네이버 정적 파일 호스트다(7차 12번 실측). robots 로 가른 것이 아니라 출처로 가른 것이다.

쓰는 법
    python 스크립트/리포트사다리.py --주소 <검색 결과 주소> [--주소 …] [--주소파일 주소.txt]
    python 스크립트/리포트사다리.py --주소파일 주소.txt --적기 _raw/매출스트림_웹조사_B1.json   # coverage.사다리[] 에 한 줄을 넣는다
    python 스크립트/리포트사다리.py --주소파일 주소.txt --받기 --적기 _raw/매출스트림_웹조사_B1.json  # robots 확인 뒤 허용만 받는다
    python 스크립트/리포트사다리.py --주소 <주소> --robots만                                   # robots 판정만(받지 않음)
    --시장 국내|미국 (기본: 종목코드가 6자리 숫자면 국내) · --종목 · --기준일 · --회사 (비우면 `_raw/dart_기업개황.json` · 가정.json)

종료 코드: 0 · 2 입력오류.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import urllib.parse as up

여기 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 여기)

더금지 = (
    ("pstatic.net", "네이버 리서치 PDF 가 걸리는 네이버 정적 파일 호스트(7차 12번)"),
)
금지이름 = {
    "naver.com": "네이버 증권 · 네이버 리서치",
    "naver.net": "네이버",
    "yahoo.com": "Yahoo Finance(robots 금지)",
    "dart.fss.or.kr": "DART 뷰어(공통 규칙. OpenDART API 와 _dartcache 만 쓴다)",
    "consensus.hankyung.com": "한경컨센서스(robots 전면 금지)",
    "nasdaq.com": "Nasdaq(robots 금지)",
}


def 금지목록():
    try:
        import IR묶음                                            # noqa: PLC0415
        기본 = tuple(IR묶음.안쓰는곳)
    except Exception:                                           # noqa: BLE001
        기본 = tuple(금지이름)
    목록 = [(h, 금지이름.get(h, "키트가 쓰지 않는 곳")) for h in 기본]
    for h, 까닭 in 더금지:
        if h not in 기본:
            목록.append((h, 까닭))
    return 목록


def 금지인가(주소, 목록=None):
    """돌려주는 것: (호스트, 까닭) 또는 None."""
    h = (up.urlsplit(주소.strip()).hostname or "").lower()
    for x, 까닭 in (목록 or 금지목록()):
        if h == x or h.endswith("." + x):
            return x, 까닭
    return None


def _읽기(p):
    try:
        with io.open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def 대상알기(raw, 가정경로):
    회사 = 종목 = 기준일 = None
    개황 = _읽기(os.path.join(raw, "dart_기업개황.json")) or {}
    회사 = 개황.get("corp_name")
    종목 = 개황.get("stock_code")
    가 = _읽기(가정경로) if 가정경로 else None
    메타 = (가 or {}).get("메타") or {}
    회사 = 회사 or 메타.get("회사명")
    종목 = 종목 or 메타.get("종목코드")
    기준일 = 메타.get("평가기준일")
    return 회사, 종목, 기준일


def 다음단계(시장, 회사, 종목, 기준일, raw):
    이름 = re.sub(r"\(주\)|㈜|주식회사", "", 회사 or "<회사명>").strip()
    단계 = []
    if 시장 == "국내":
        빼기 = " ".join("-site:%s" % h for h in ("pstatic.net", "naver.com", "consensus.hankyung.com"))
        단계.append({"단계": "증권사 자체 공개 리서치 페이지",
                     "할일": "증권사 이름을 붙여 다시 찾는다. 금지 호스트를 검색어에서 뺀다",
                     "검색어": ["%s %s 리포트 pdf %s" % (이름, s, 빼기) for s in ("키움증권", "유안타증권", "하나증권", "신한투자증권")],
                     "규칙": "결과 주소는 이 도구로 다시 가른다. 받을 때는 이 도구에 --받기 를 붙인다(robots.txt 를 먼저 보고 허용만 받는다). 로그인 · 가입 화면이면 「막힘」"})
        kirs = os.path.join(raw, "리포트", "KIRS_%s.json" % (종목 or ""))
        k = _읽기(kirs) if 종목 else None
        if k:
            단계.append({"단계": "KIRS", "할일": "이미 조회함", "결과": "%s(받음 %d건 · 평가기준일 %s)" % (k.get("커버리지"), len(k.get("받음") or []) if isinstance(k.get("받음"), list) else int(k.get("받음") or 0), k.get("평가기준일"))})
        else:
            단계.append({"단계": "KIRS", "할일": "python 스크립트/kirs_리포트.py 받기 --종목 %s --기준일 %s --게시판 모두" % (종목 or "<6자리>", 기준일 or "<평가기준일>")})
        단계.append({"단계": "회사 IR", "할일": "python 스크립트/IR묶음.py 웹받기 --가정 가정.json --주소 <회사 IR 페이지 또는 PDF 주소>",
                     "규칙": "회사 누리집 주소만 준다. 실적 발표자료의 연도별 자기 서술로 비교 대상을 바꾼다(스킬 「커버리지가 없는 회사」)"})
        단계.append({"단계": "1차 공시", "할일": "python 스크립트/공시표뽑기.py --종류 제품가격변동,생산실적,가동률,매출실적",
                     "규칙": "경쟁사 공시는 OpenDART API 로 받은 경쟁사 사업 · 반기보고서 II장을 같은 도구 `--보고서` 로 읽는다"})
    else:
        단계.append({"단계": "미래에셋", "할일": "리포트출처.md 「미국 상장사 가.」 1 의 게시판 주소로 찾는다"})
        단계.append({"단계": "그 밖의 국내 증권사 해외주식 리포트", "할일": "검색어 「<회사 한글명> <분기> 리뷰 pdf」. 결과는 이 도구로 다시 가른다"})
        단계.append({"단계": "1차 자료", "할일": "리포트출처.md 「다.」(10-K · 10-Q · 8-K 첨부) · 「리포트를 대신하는 공개 자료」"})
    단계.append({"단계": "사다리 끝", "할일": "위가 다 비면 `리포트[]` 를 비워 두고 「못 봤다(사다리 끝 · 단계별 까닭)」 로 적는다. 1차 자료로 축의 근거를 세운다",
                 "심화_큐": "금지 출처 리포트를 읽어야 하면 사람이 브라우저로 그 화면을 연다(수집방법.md 10절). 갈래는 열지 않는다"})
    return 단계


def 가르기(주소들):
    목록 = 금지목록()
    금지, 후보 = [], []
    for u in 주소들:
        u = u.strip()
        if not u or u.startswith("#"):
            continue
        g = 금지인가(u, 목록)
        if g:
            금지.append({"주소": u, "호스트": g[0], "까닭": g[1]})
        else:
            후보.append(u)
    return 금지, 후보


def _파일이름(주소, 해):
    h = (up.urlsplit(주소).hostname or "주소").lower()
    return "%s_%s.pdf" % (re.sub(r"[^a-z0-9.\-]+", "_", h), 해[:12])


def robots거치기(후보, 받기=False, 받을곳=None, 상한MB=None):
    """열 후보마다 robots.txt 를 먼저 보고, 허용이고 받기면 받는다. 돌려주는 것: [{주소, 판정, robots, 파일?, 해시?, 바이트?}].
    판정: 허용(받지 않음) · 받음 · 막힘(robots 금지) · 확인 못 함 · 받기 실패 · PDF 아님. 막힘 · 확인 못 함이면 받기를 부르지 않는다."""
    import hashlib                                              # noqa: PLC0415
    import IR묶음                                               # noqa: PLC0415
    상한 = 상한MB or IR묶음.웹받기상한MB
    낸 = []
    for u in 후보:
        줄 = {"주소": u}
        sp = up.urlsplit(u)
        if sp.scheme not in ("http", "https") or not sp.netloc:
            줄.update({"판정": "확인 못 함", "robots": "http(s) 주소가 아님 · 받지 않음"})
            낸.append(줄)
            continue
        try:
            ok, 글 = IR묶음.robots판정(u)
        except Exception as e:                                  # noqa: BLE001
            ok, 글 = False, "robots 판정 중 오류(%s · 받지 않음)" % type(e).__name__
        줄["robots"] = 글
        if not ok:
            줄["판정"] = "막힘(robots 금지)" if ("금지" in 글 and "확인 못 함" not in 글 and "읽지 못함" not in 글) else "확인 못 함"
            낸.append(줄)
            continue
        if not 받기:
            줄["판정"] = "허용(받지 않음)"
            낸.append(줄)
            continue
        try:
            b, 종류 = IR묶음._받기한번(u, 상한)
        except Exception as e:                                  # noqa: BLE001
            줄.update({"판정": "받기 실패", "까닭": "%s: %s" % (type(e).__name__, e)})
            낸.append(줄)
            continue
        if not (b or b"")[:5].startswith(b"%PDF"):
            줄.update({"판정": "PDF 아님", "까닭": "첫 바이트가 %%PDF 가 아니다(%s) · 두지 않음" % (종류 or "내용 종류 모름")})
            낸.append(줄)
            continue
        해 = hashlib.sha256(b).hexdigest()
        os.makedirs(받을곳, exist_ok=True)
        p = os.path.join(받을곳, _파일이름(u, 해))
        with open(p, "wb") as f:
            f.write(b)
        줄.update({"판정": "받음", "파일": p, "해시": "sha256:" + 해, "바이트": len(b)})
        낸.append(줄)
    return 낸


def 사다리줄(금지, 후보, 로봇=None):
    if not 금지 and not 후보:
        return None
    호스트 = sorted({x["호스트"] for x in 금지})
    if 금지 and not 후보:
        결과 = "금지 출처 · 열지 않음(검색 결과 %d건이 전부 %s)" % (len(금지), ", ".join(호스트))
    elif 금지:
        결과 = "금지 출처 %d건 열지 않음(%s) · 열 후보 %d건" % (len(금지), ", ".join(호스트), len(후보))
    else:
        결과 = "열 후보 %d건(robots 확인 뒤 연다)" % len(후보)
    줄 = {"종류": "리포트", "단계": "검색", "결과": 결과, "금지주소수": len(금지), "열후보": 후보, "도구": "리포트사다리"}
    if 로봇 is not None:
        셈 = {}
        for x in 로봇:
            셈[x["판정"]] = 셈.get(x["판정"], 0) + 1
        줄["결과"] += " · robots 확인 %s" % " · ".join("%s %d" % (k, v) for k, v in 셈.items())
        줄["robots"] = [{k: x[k] for k in ("주소", "판정", "robots", "파일", "해시", "까닭") if k in x} for x in 로봇]
    return 줄


def 적기(경로, 줄):
    d = _읽기(경로)
    if not isinstance(d, dict):
        raise SystemExit("적을 파일을 못 읽음: %s" % 경로)
    cov = d.setdefault("coverage", {})
    사 = cov.get("사다리")
    if not isinstance(사, list):
        사 = []
    사 = [x for x in 사 if not (isinstance(x, dict) and x.get("도구") == "리포트사다리")]
    사.append(줄)
    cov["사다리"] = 사
    with io.open(경로, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser(description="검색으로 얻은 리포트 주소를 금지 출처와 열 후보로 가르고 다음 사다리 단계를 찍는다(네트워크 0회)")
    ap.add_argument("--주소", action="append", default=[])
    ap.add_argument("--주소파일")
    ap.add_argument("--시장", choices=["국내", "미국"])
    ap.add_argument("--회사")
    ap.add_argument("--종목")
    ap.add_argument("--기준일")
    ap.add_argument("--raw", default="_raw")
    ap.add_argument("--가정", default="가정.json")
    ap.add_argument("--적기", help="coverage.사다리[] 에 검색 단계 한 줄을 넣을 B1 · B2 산출 JSON")
    ap.add_argument("--받기", action="store_true", help="열 후보마다 robots.txt 를 먼저 보고 허용이면 받는다(막힘 · 확인 못 함은 받지 않고 적는다)")
    ap.add_argument("--robots만", action="store_true", help="열 후보의 robots 판정만 본다(받지 않음)")
    ap.add_argument("--받을곳", default=None, help="받은 PDF 를 둘 곳(기본 <raw>/리포트)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    주소들 = list(a.주소)
    if a.주소파일:
        try:
            with io.open(a.주소파일, encoding="utf-8") as f:
                주소들 += f.read().split()
        except OSError as e:
            print("주소파일을 못 읽음: %s" % e)
            return 2
    회사, 종목, 기준일 = 대상알기(a.raw, a.가정 if os.path.exists(a.가정) else None)
    회사, 종목, 기준일 = a.회사 or 회사, a.종목 or 종목, a.기준일 or 기준일
    시장 = a.시장 or ("국내" if 종목 and re.fullmatch(r"\d{6}", str(종목)) else "미국")
    금지, 후보 = 가르기(주소들)
    단계 = 다음단계(시장, 회사, 종목, 기준일, a.raw)
    로봇 = None
    if (a.받기 or a.robots만) and 후보:
        로봇 = robots거치기(후보, 받기=a.받기 and not a.robots만, 받을곳=a.받을곳 or os.path.join(a.raw, "리포트"))
    줄 = 사다리줄(금지, 후보, 로봇)
    out = {"도구": "리포트사다리", "시장": 시장, "회사": 회사, "종목": 종목, "기준일": 기준일,
           "금지": 금지, "열후보": 후보, "robots": 로봇, "사다리줄": 줄, "다음단계": 단계}
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print("리포트 사다리 · %s %s(%s) · 기준일 %s" % (시장, 회사 or "-", 종목 or "-", 기준일 or "-"))
        print("-- 검색 결과 가르기: 금지 %d건 · 열 후보 %d건" % (len(금지), len(후보)))
        for x in 금지:
            print("  금지 출처 · 열지 않음  %s  (%s)" % (x["주소"], x["까닭"]))
        if 로봇 is None:
            for u in 후보:
                print("  열 후보(robots 먼저)  %s" % u)
            if 후보:
                print("  받을 때는 손으로 받지 않고 `--받기` 를 붙여 다시 돌린다(robots.txt 를 먼저 보고 허용만 받는다)")
        else:
            print("-- robots 확인(받기 전)")
            for x in 로봇:
                print("  %-16s %s  (%s)%s" % (x["판정"], x["주소"], x.get("robots") or "-",
                                             ("  파일 %s" % x["파일"]) if x.get("파일") else (("  %s" % x["까닭"]) if x.get("까닭") else "")))
            if any(x["판정"] in ("막힘(robots 금지)", "확인 못 함") for x in 로봇):
                print("  막힘 · 확인 못 함인 주소는 받지 않았다. 사다리 줄에 적고 다음 단계로 내려간다")
        if 금지 and not 후보:
            print("  검색 결과가 전부 금지 출처다. 검색 단계는 여기서 끝내고 아래 단계로 내려간다")
        print("-- 다음 단계")
        for i, s in enumerate(단계, 1):
            print("  %d. %s: %s" % (i, s["단계"], s.get("결과") or s.get("할일")))
            for q in s.get("검색어") or []:
                print("       검색어  %s" % q)
            if s.get("규칙"):
                print("       %s" % s["규칙"])
            if s.get("심화_큐"):
                print("       심화_큐  %s" % s["심화_큐"])
    if a.적기 and 줄:
        적기(a.적기, 줄)
        print("coverage.사다리[] 에 적음: %s" % a.적기)
    return 0


if __name__ == "__main__":
    sys.exit(main())
