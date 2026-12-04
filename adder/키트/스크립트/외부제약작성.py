# -*- coding: utf-8 -*-
"""**외부 제약 작성** — D 갈래가 `_raw/외부제약.json` 을 손으로 쓰지 않고 블록마다 넣는 작은 도구.

    python 스크립트/외부제약작성.py --새로 --회사 "…" --평가기준일 2026-06-30
    python 스크립트/외부제약작성.py --법령 '{"이름": "…", "조문": "…", "규칙": "…", "경로": {"2030": 0.0}, "적용행": "200", "영구화금지": true, …}'
    python 스크립트/외부제약작성.py --원가 '{"이름": "…", "닿는_원가줄": "인건비", "경로": {"2027": 0.05}, "영구화금지": false, …}'
    python 스크립트/외부제약작성.py --해당없음 산업상한 "그 유형에 물리 상한이 없다"
    python 스크립트/외부제약작성.py --고치기 법령 2 '{"공표일": "2026-07-06", "기준일뒤": true, "반영": false, "미반영사유": "…"}'   # 번호(0부터)나 이름
    python 스크립트/외부제약작성.py --빼기 원가 "산업용 전기요금"
    python 스크립트/외부제약작성.py --coverage '{"분": 6, "문서": 9, "못_본_것": ["…"]}' --출처종류 법령원문 "못 봤다"
    python 스크립트/외부제약작성.py --사유 "법령 원문 미열람 2건, LAW_OC 없음"      # 머리 칸 사유를 바꾼다(빈 글이면 지운다)
    python 스크립트/외부제약작성.py --확인불가빼기 "EU 반덤핑"                    # 확인불가[] 한 줄을 뺀다(번호 또는 항목 글)
    python 스크립트/외부제약작성.py --못본것빼기 "EUR-Lex 본문"                  # coverage.못_본_것 한 줄을 뺀다(번호 또는 글)
    python 스크립트/외부제약작성.py --보기
    python 스크립트/외부제약작성.py --원가줄보기 --가정 가정.json                  # 가정의 원가 줄 번호 · 이름(닿는_원가줄 고르기)
    python 스크립트/외부제약작성.py --경쟁사 '{"경쟁사": "…", "종류": "규제", "내용": "…", "닿는_칸": "추가물량.규제", …}'   # _raw/경쟁사제약.json
    python 스크립트/외부제약작성.py --경쟁사없음 "무엇을 봤나"                    # 경쟁사에 걸리는 규제가 없을 때

왜 있나 — 자유 JSON 은 형식이 계속 깨졌다(2026-10-16 S1 리뷰: 옛 D 산출 넷 — 하이닉스 · 펄어비스 · 세일즈포스 · LG에너지솔루션 — 이
전부 `외부제약검증.py` rc 1 이었다. 경로에 「영구」 · 「주석」 키, 문자열 영구화금지, 「MACR≥60%」 같은 문자열 잔존비율).
형식이 틀린 제약은 받는 쪽(㉟ · M-07 · M-08 · 동인진단)에서 조용히 죽는다.

이 도구는 **항목 하나를 더할 때마다 파일 전체를 `외부제약검증.검사()` 로 재고, 위반이 있으면 쓰지 않는다**(rc 1 · 위반 문장).
블록 다섯(`법령` · `산업상한` · `규제가격` · `재무약정` · `원가`)과 꼴은 `가정_스키마.md` 「갈래 산출물」 · D 갈래 「산출물」 절이 정본이다.
값(잔존비율 · 금액)을 정하지 않는다 — 받은 항목을 꼴대로 넣을 뿐이다.
기준일 뒤 공표(5차 회차 8번)는 항목의 `공표일` · `기준일뒤` · `반영`(+ `반영사유` · `미반영사유`) 칸에 적는다. 검증기가 평가기준일과 견준다.
`--고치기` 는 이미 넣은 항목에 칸을 덧쓴다(값이 null 인 칸은 지운다). `--coverage` · `--출처종류` 는 머리 칸 `coverage` 를 손 JSON 없이 채운다.
`--사유` · `--확인불가빼기` · `--못본것빼기` 는 머리 칸을 고친다(2026-12-03 넥센타이어 6차 13번: 이 셋이 없어 D 가 JSON 을 손으로 고쳤다).
2026-12-03 대한유화 7차 16번: ① 경고는 이번 호출에서 새로 생긴 것만 찍고 앞서 본 경고는 수만 적는다(경고가 호출마다 되풀이됐다).
② 가정 파일(`--가정` · 없으면 `_raw` 곁의 `가정.json`)이 있으면 `원가[].닿는_원가줄` 을 가정의 원가 줄 번호와 대조한다. 가정에 없는 줄(예시를 옮긴
자리표시)이면 있는 줄 목록과 고치는 명령을 낸다. 원가 줄 이름(가정의 `구조.원가줄[].이름` 일부)을 주면 그 줄 번호로 바꿔 넣는다.
③ `LAW_OC` 가 없고 원문 미열람 항목이 있으면 한 번 안내한다. ④ `--경쟁사` · `--경쟁사없음` 이 `_raw/경쟁사제약.json` 을 쓴다(손 작성 대신).
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
여기 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 여기)
import 외부제약검증 as 검                                      # noqa: E402

블록 = 검.블록


def 읽기(p):
    if os.path.exists(p):
        return json.load(io.open(p, encoding="utf-8-sig"))
    return None


def 빈틀(회사="", 기준일=""):
    return {"회사": 회사, "평가기준일": 기준일, "조회일": datetime.date.today().isoformat(), "status": "부분", "사유": "",
            "제약": {b: [] for b in 블록}, "해당없음": [], "확인불가": []}


출처종류상태 = ("봤다", "봤고 없었다", "못 봤다")


def _항목찾기(벌, 열쇠):
    """블록 목록에서 항목 하나: 번호(0부터) 또는 이름(이름 · 지표 칸이 같거나 그 글을 품은 것이 하나뿐일 때). 못 찾으면 (None, 까닭)."""
    if re.fullmatch(r"\d+", 열쇠.strip()):
        i = int(열쇠)
        return (i, None) if 0 <= i < len(벌) else (None, "번호 %d 이 없다(항목 %d개)" % (i, len(벌)))
    같은 = [i for i, x in enumerate(벌) if isinstance(x, dict) and 열쇠 in (x.get("이름"), x.get("지표"))]
    if not 같은:
        같은 = [i for i, x in enumerate(벌) if isinstance(x, dict) and 열쇠 in "%s %s" % (x.get("이름") or "", x.get("지표") or "")]
    if len(같은) == 1:
        return 같은[0], None
    return None, ("이름 「%s」 에 닿는 항목이 %d개다. 번호로 준다" % (열쇠, len(같은)))


def _줄찾기(목록, 열쇠, 글칸=None):
    """목록에서 한 줄: 번호(0부터) 또는 글(글칸이 있으면 그 칸, 없으면 줄 글)이 같거나 그 글을 품은 줄이 하나뿐일 때. 못 찾으면 (None, 까닭)."""
    def 글(x):
        return "%s" % (x.get(글칸) if (글칸 and isinstance(x, dict)) else x)
    if re.fullmatch(r"\d+", 열쇠.strip()):
        i = int(열쇠)
        return (i, None) if 0 <= i < len(목록) else (None, "번호 %d 이 없다(%d줄)" % (i, len(목록)))
    같은 = [i for i, x in enumerate(목록) if 글(x) == 열쇠] or [i for i, x in enumerate(목록) if 열쇠 in 글(x)]
    if len(같은) == 1:
        return 같은[0], None
    return None, "「%s」 에 닿는 줄이 %d개다. 번호로 준다" % (열쇠, len(같은))


def 가정원가줄(가정경로):
    """가정 `구조.원가줄[]` 돌려주는 것: [(번호, 이름)]. 못 읽으면 None."""
    try:
        g = json.load(io.open(가정경로, encoding="utf-8-sig"))
    except (OSError, ValueError, TypeError):
        return None
    줄 = ((g.get("구조") or {}).get("원가줄")) if isinstance(g, dict) else None
    if not isinstance(줄, list):
        return None
    return [(int(x["번호"]), "%s" % (x.get("이름") or "")) for x in 줄 if isinstance(x, dict) and isinstance(x.get("번호"), int)]


def 원가줄잇기(j, 줄들):
    """원가[] 의 닿는_원가줄 을 가정의 원가 줄과 대조한다. 원가 줄 이름 일부를 준 항목은 번호로 바꾼다. 돌려주는 것: 알림 글 목록."""
    if not 줄들:
        return []
    있는 = {"원가줄%d" % n: 이름 for n, 이름 in 줄들}
    목록 = " · ".join("원가줄%d %s" % (n, 이름) for n, 이름 in 줄들)
    말 = []
    for i, x in enumerate((j.get("제약") or {}).get("원가") or []):
        if not isinstance(x, dict):
            continue
        닿 = ("%s" % (x.get("닿는_원가줄") or "")).strip()
        if not 닿 or 닿 in ("인건비", "투자", "법인세") or 닿 in 있는:
            continue
        if not 검.닿는자리.fullmatch(닿):
            맞 = [k for k, 이름 in 있는.items() if 닿 and 닿 in 이름]
            if len(맞) == 1:
                x["닿는_원가줄"] = 맞[0]
                말.append("원가[%d] 「%s」 의 닿는_원가줄 「%s」 를 가정의 %s(%s)로 바꿨다" % (i, x.get("이름") or "", 닿, 맞[0], 있는[맞[0]]))
                continue
        말.append("★ 원가[%d] 「%s」 의 닿는_원가줄 %s 이 가정에 없다(예시를 옮긴 자리표시일 수 있다). 가정의 원가 줄: %s. "
                 "고치기: `외부제약작성.py --고치기 원가 %d '{\"닿는_원가줄\": \"원가줄k\"}'` (원가 줄 이름 일부도 받는다)"
                 % (i, x.get("이름") or "", 닿, 목록, i))
    return 말


def 법령키안내(j):
    """LAW_OC 가 없고 원문 미열람 · 확인 필요 항목이 있으면 안내 한 줄(값은 찍지 않는다)."""
    if os.environ.get("LAW_OC"):
        return None
    n = sum(1 for b in ("법령", "원가", "규제가격") for x in ((j.get("제약") or {}).get(b) or [])
            if isinstance(x, dict) and re.search(r"미열람|확인\s*필요|미확인", "%s" % (x.get("확인상태") or "")))
    if not n:
        return None
    return ("LAW_OC 없음 · 원문 미열람 항목 %d개. 국내 조문은 `조문조회.py` 가 캐시만 읽는다. 키는 `python 스크립트/준비점검.py --설치`(법제처 Open API 신청 아이디 · 선택). "
            "키 없이는 국가법령정보센터 웹 원문(www.law.go.kr 법령 · 조문 쪽)에서 조 번호 · 시행일 · 주소를 적고, 못 열었으면 "
            "`--출처종류 법령원문 \"못 봤다\"` · `--사유 \"… LAW_OC 없음\"` 으로 남긴다" % n)


def _보임(p):
    """작업 폴더 안이면 상대 경로, 밖이면 그대로."""
    r = os.path.relpath(p)
    return p if r.startswith("..") else r


def 원가줄대조표지(j, 가정경로, 줄들, 기본경로=None):
    """한섬 12차 Q18. 닿는_원가줄 대조를 어느 가정으로 했는지(또는 못 했는지) 산출에 남기고, 못 했으면 알림 글을 돌려준다.
    가정을 못 찾으면 대조가 말없이 꺼졌다(기본 경로는 출력 파일 두 칸 위의 가정.json 하나)."""
    원가 = [x for x in ((j.get("제약") or {}).get("원가") or []) if isinstance(x, dict) and ("%s" % (x.get("닿는_원가줄") or "")).strip()]
    if 줄들:
        j["원가줄대조"] = {"상태": "대조함", "가정": _보임(가정경로)}
        return None
    까닭 = ("가정 없음(찾은 경로 %s)" % (_보임(기본경로) if 기본경로 else "-") if not 가정경로
           else "가정의 구조.원가줄 을 못 읽음(%s)" % _보임(가정경로))
    j["원가줄대조"] = {"상태": "안 함", "까닭": 까닭}
    if not 원가:
        return None
    return ("★ 닿는_원가줄 대조를 하지 않았다: %s. 원가 %d건의 원가줄 번호가 가정과 맞는지 보지 못했다. `--가정 가정.json` 으로 다시 쓴다"
            % (까닭, len(원가)))


def 쓰기(p, j, 앞경고=None, 가정경로=None, 앞안내=None, 기본경로=None):
    줄들 = 가정원가줄(가정경로) if 가정경로 else None
    for 말 in 원가줄잇기(j, 줄들):
        print("  " + 말)
    꺼짐 = 원가줄대조표지(j, 가정경로, 줄들, 기본경로)
    if 꺼짐:
        print("  " + 꺼짐)
    위, 경 = 검.검사(j.get("제약"), 평가기준일=j.get("평가기준일"))
    앞 = set(앞경고 or [])
    새경 = [(사슬, 말) for 사슬, 말 in 경 if (사슬, 말) not in 앞]
    for 사슬, 말 in 새경:
        print("  경고 %s — %s" % (사슬, 말))
    if len(경) > len(새경):
        print("  앞서 본 경고 %d건은 그대로다(`--보기` 로 모두)" % (len(경) - len(새경)))
    안 = 법령키안내(j)
    if 안 and not 앞안내:                                    # 이번 호출에서 처음 선 안내만(되풀이하지 않는다)
        print("  " + 안)
    if 위:
        for 사슬, 말 in 위:
            print("  위반 %s — %s" % (사슬, 말))
        print("**형식 위반 — 쓰지 않았습니다.** 항목을 고쳐 다시 넣으십시오(규약: .claude/갈래/D_외부제약.md 「산출물」)")
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(j, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("→ %s (위반 0 · 경고 %d)" % (p, len(경)))
    return 0


def _지은지문(가정, 이름):
    """닫힘검사 ⑦ 이 견줄 지은 때 가정 지문(고침 40회 D26-6). 못 내면 None(산출은 그대로 낸다)."""
    try:
        import 닫힘검사                                  # noqa: PLC0415
        return 닫힘검사.지은지문(가정, 이름) if isinstance(가정, dict) else None
    except Exception:                                    # noqa: BLE001
        return None


def _지은지문적기(산출경로, 지문):
    """지문이 있을 때만 적는다. 못 적으면 한 줄 알린다(닫힘검사는 이 산출을 기억 · 시각으로 본다)."""
    if not 지문:
        return
    try:
        import 닫힘검사                                  # noqa: PLC0415
        된 = 닫힘검사.지은지문적기(산출경로, 지문)
    except Exception:                                    # noqa: BLE001
        된 = None
    if 된 is None:
        print("  주의: 지은 때 가정 지문을 적지 못했다(닫힘검사는 이 산출을 기억 · 시각으로 본다)")


def main(argv=None):
    ap = argparse.ArgumentParser(allow_abbrev=False, description="D 외부 제약 — 블록마다 넣고 검증을 통과해야 쓴다")
    ap.add_argument("-o", "--출력", default=os.path.join(os.path.dirname(여기), "_raw", "외부제약.json"))
    ap.add_argument("--새로", action="store_true", help="빈 틀로 시작한다(있으면 덮는다)")
    ap.add_argument("--회사", default="")
    ap.add_argument("--평가기준일", default="", help="평가기준일 T(정보 경계)")
    ap.add_argument("--재무기준일", default="", help="재무기준일 F(2026-10-25 날짜 둘 — 평가기준일과 다를 때만 적힌다 · 스트림병합이 회차 F 로 읽는다)")
    ap.add_argument("--가정", default="", help="두 날짜를 가정 파일에서 읽는다(`기준일.py` — 메타.평가기준일 · 메타.재무기준일)")
    for b in 블록:
        ap.add_argument("--" + b, action="append", default=[], metavar="JSON", help="%s 블록에 항목 하나(JSON 객체)" % b)
    ap.add_argument("--해당없음", nargs=2, action="append", default=[], metavar=("블록", "까닭"),
                    help="그 회사 유형에 닿지 않는 블록 — `해당없음[]` 에 한 줄(블록은 [] 그대로)")
    ap.add_argument("--확인불가", nargs=2, action="append", default=[], metavar=("무엇", "원인"))
    ap.add_argument("--고치기", nargs=3, action="append", default=[], metavar=("블록", "번호또는이름", "JSON"),
                    help="이미 넣은 항목에 칸을 덧쓴다(null 이면 그 칸을 지운다). 기준일 뒤 공표면 공표일 · 기준일뒤 · 반영을 여기로")
    ap.add_argument("--빼기", nargs=2, action="append", default=[], metavar=("블록", "번호또는이름"), help="항목 하나를 뺀다")
    ap.add_argument("--coverage", default=None, metavar="JSON", help="머리 칸 coverage 에 덧쓴다(분 · 문서 · 출처종류 · 못_본_것 · 비고)")
    ap.add_argument("--출처종류", nargs=2, action="append", default=[], metavar=("종류", "상태"),
                    help="coverage.출처종류 한 칸. 상태는 %s 가운데 하나" % " · ".join(출처종류상태))
    ap.add_argument("--상태", choices=["완료", "부분", "실패"], default=None, help="status 칸")
    ap.add_argument("--사유", default=None, help="머리 칸 사유를 이 글로 바꾼다(빈 글이면 비운다)")
    ap.add_argument("--확인불가빼기", action="append", default=[], metavar="번호또는항목", help="확인불가[] 에서 한 줄을 뺀다(번호 또는 항목 글)")
    ap.add_argument("--못본것빼기", action="append", default=[], metavar="번호또는글", help="coverage.못_본_것 에서 한 줄을 뺀다(번호 또는 글)")
    ap.add_argument("--보기", action="store_true")
    ap.add_argument("--원가줄보기", action="store_true", help="가정의 원가 줄 번호 · 이름을 보인다(닿는_원가줄 고르기)")
    ap.add_argument("--경쟁사", action="append", default=[], metavar="JSON",
                    help="_raw/경쟁사제약.json 의 경쟁사_규제[] 에 한 줄(경쟁사 · 종류 · 내용 · 조문 · 출처 · 기준일 · 공표일 · 기준일뒤 · 닿는_칸)")
    ap.add_argument("--경쟁사없음", default=None, metavar="까닭", help="경쟁사에 걸리는 규제가 없다: 무엇을 봤나")
    a = ap.parse_args(argv)
    명시날짜 = bool(a.평가기준일 or a.재무기준일)
    if a.가정:                                              # 2026-10-25 날짜 둘 — 날짜는 기준일.py 한 곳에서 푼다
        import 기준일 as _기                                  # noqa: PLC0415
        r = _기.기준일들(json.load(io.open(a.가정, encoding="utf-8-sig")))
        if r.get("오류"):
            print("  가정의 날짜를 읽지 못했습니다 — %s" % " · ".join(r["오류"]))
            return 2
        a.평가기준일 = a.평가기준일 or r["평가기준일"]
        if not r["같음"]:
            a.재무기준일 = a.재무기준일 or r["재무기준일"]
    j = None if a.새로 else 읽기(a.출력)
    앞경고, 앞안내 = None, (법령키안내(j) if isinstance(j, dict) else None)
    if j is not None and isinstance(j.get("제약"), dict):
        try:
            앞경고 = 검.검사(j.get("제약"), 평가기준일=j.get("평가기준일"))[1]
        except Exception:                                    # noqa: BLE001
            앞경고 = None
    가정경로 = a.가정 or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(a.출력))), "가정.json")
    기본경로 = 가정경로
    가정경로 = 가정경로 if os.path.exists(가정경로) else None
    if a.원가줄보기:
        줄 = 가정원가줄(가정경로) if 가정경로 else None
        print("가정의 원가 줄(%s): %s" % (가정경로 or "가정 없음", " · ".join("원가줄%d %s" % (n, 이름) for n, 이름 in 줄) if 줄 else "읽지 못함"))
        print("그 밖의 닿는 자리: 인건비 · 투자 · 법인세")
        return 0 if 줄 else 1
    if a.경쟁사 or a.경쟁사없음:
        return 경쟁사쓰기(os.path.join(os.path.dirname(os.path.abspath(a.출력)), "경쟁사제약.json"), a)
    if j is None:
        j = 빈틀(a.회사, a.평가기준일)
    j.setdefault("제약", {})
    for b in 블록:
        j["제약"].setdefault(b, [])
    if a.회사:
        j["회사"] = a.회사
    if a.평가기준일:
        j["평가기준일"] = a.평가기준일
    if a.재무기준일 and a.재무기준일[:10] != (j.get("평가기준일") or "")[:10]:
        j["재무기준일"] = a.재무기준일[:10]
    if a.보기:
        print(json.dumps(j, ensure_ascii=False, indent=1))
        위, 경 = 검.검사(j.get("제약"))
        print("위반 %d · 경고 %d" % (len(위), len(경)))
        return 1 if 위 else 0
    for b in 블록:
        for 글 in getattr(a, b):
            try:
                x = json.loads(글)
            except ValueError as e:
                print("  %s 항목 JSON 을 읽지 못했습니다: %s" % (b, e))
                return 2
            if not isinstance(x, dict):
                print("  %s 항목은 JSON 객체여야 합니다" % b)
                return 2
            j["제약"][b].append(x)
    for b, 열쇠, 글 in a.고치기:
        if b not in 블록:
            print("  모르는 블록 「%s」: %s 가운데 하나" % (b, " · ".join(블록)))
            return 2
        i, 까닭 = _항목찾기(j["제약"][b], 열쇠)
        if i is None:
            print("  %s 고치기: %s" % (b, 까닭))
            return 2
        try:
            덧 = json.loads(글)
        except ValueError as e:
            print("  %s 고치기 JSON 을 읽지 못했습니다: %s" % (b, e))
            return 2
        if not isinstance(덧, dict):
            print("  %s 고치기는 JSON 객체여야 합니다" % b)
            return 2
        for k, v in 덧.items():
            if v is None:
                j["제약"][b][i].pop(k, None)
            else:
                j["제약"][b][i][k] = v
    for b, 열쇠 in a.빼기:
        if b not in 블록:
            print("  모르는 블록 「%s」: %s 가운데 하나" % (b, " · ".join(블록)))
            return 2
        i, 까닭 = _항목찾기(j["제약"][b], 열쇠)
        if i is None:
            print("  %s 빼기: %s" % (b, 까닭))
            return 2
        j["제약"][b].pop(i)
    if a.coverage or a.출처종류:
        cov = j.get("coverage") if isinstance(j.get("coverage"), dict) else {}
        if a.coverage:
            try:
                덧 = json.loads(a.coverage)
            except ValueError as e:
                print("  coverage JSON 을 읽지 못했습니다: %s" % e)
                return 2
            if not isinstance(덧, dict):
                print("  coverage 는 JSON 객체여야 합니다")
                return 2
            for k, v in 덧.items():
                if k == "출처종류" and isinstance(v, dict):
                    cov.setdefault("출처종류", {}).update(v)
                elif k == "못_본_것" and isinstance(v, list):
                    cov["못_본_것"] = list(cov.get("못_본_것") or []) + [x for x in v if x not in (cov.get("못_본_것") or [])]
                else:
                    cov[k] = v
        for 종류, 상태 in a.출처종류:
            cov.setdefault("출처종류", {})[종류] = 상태
        틀린 = {k: v for k, v in (cov.get("출처종류") or {}).items() if v not in 출처종류상태}
        if 틀린:
            print("  coverage.출처종류 상태는 %s 가운데 하나다: %s" % (" · ".join(출처종류상태), json.dumps(틀린, ensure_ascii=False)))
            return 2
        j["coverage"] = cov
    for b, 까닭 in a.해당없음:
        if b not in 블록:
            print("  모르는 블록 「%s」 — %s 가운데 하나" % (b, " · ".join(블록)))
            return 2
        j.setdefault("해당없음", []).append({"항목": b, "까닭": 까닭})
    for 무엇, 원인 in a.확인불가:
        j.setdefault("확인불가", []).append({"항목": 무엇, "원인": 원인})
    for 열쇠 in a.확인불가빼기:
        목 = j.get("확인불가") or []
        i, 까닭 = _줄찾기(목, 열쇠, "항목")
        if i is None:
            print("  확인불가 빼기: %s" % 까닭)
            return 2
        목.pop(i)
        j["확인불가"] = 목
    for 열쇠 in a.못본것빼기:
        cov = j.get("coverage") if isinstance(j.get("coverage"), dict) else {}
        목 = list(cov.get("못_본_것") or [])
        i, 까닭 = _줄찾기(목, 열쇠)
        if i is None:
            print("  못_본_것 빼기: %s" % 까닭)
            return 2
        목.pop(i)
        cov["못_본_것"] = 목
        j["coverage"] = cov
    if a.사유 is not None:
        j["사유"] = a.사유
    if a.상태:
        j["status"] = a.상태
    지문 = None
    if a.가정 and 가정경로 and not 명시날짜:                  # 고침 40회 D26-6. 날짜와 원가 줄을 --가정 에서 읽을 때만 지은 때 지문을 적는다
        try:
            지문 = _지은지문(json.load(io.open(가정경로, encoding="utf-8-sig")), os.path.basename(a.출력))
        except (OSError, ValueError):
            지문 = None
    rc = 쓰기(a.출력, j, 앞경고, 가정경로, 앞안내, 기본경로)
    if rc == 0:
        _지은지문적기(a.출력, 지문)
    return rc


경쟁사종류 = ("규제", "인허가", "수출통제", "철수", "보조금")
경쟁사칸 = ("추가물량.규제", "추가물량.철수")


def 경쟁사쓰기(p, a):
    """`_raw/경쟁사제약.json`: 경쟁 위치 재료(검증기 밖). 줄마다 꼴(경쟁사 · 종류 · 내용 · 닿는_칸)만 본다."""
    d = 읽기(p) or {}
    d.setdefault("경쟁사_규제", [])
    if a.평가기준일 or not d.get("평가기준일"):
        d["평가기준일"] = a.평가기준일 or d.get("평가기준일") or ""
    for 글 in a.경쟁사:
        try:
            x = json.loads(글)
        except ValueError as e:
            print("  경쟁사 항목 JSON 을 읽지 못했습니다: %s" % e)
            return 2
        if not isinstance(x, dict):
            print("  경쟁사 항목은 JSON 객체여야 합니다")
            return 2
        빈 = [k for k in ("경쟁사", "종류", "내용", "닿는_칸") if not x.get(k)]
        if 빈:
            print("  경쟁사 항목에 빈 칸: %s" % " · ".join(빈))
            return 2
        if x["종류"] not in 경쟁사종류 or x["닿는_칸"] not in 경쟁사칸:
            print("  종류는 %s, 닿는_칸은 %s 가운데 하나다" % (" · ".join(경쟁사종류), " · ".join(경쟁사칸)))
            return 2
        d["경쟁사_규제"].append(x)
    if a.경쟁사없음 is not None:
        if d["경쟁사_규제"]:
            print("  경쟁사_규제 에 줄이 %d개 있다: 「해당 없음」 을 적지 않았다" % len(d["경쟁사_규제"]))
            return 2
        d["비고"] = "해당 없음: %s" % a.경쟁사없음
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("적음: %s (경쟁사 규제 %d줄)%s" % (p, len(d["경쟁사_규제"]), " · 경쟁사 이름은 B 갈래 mentioned_peers 의 회사 글자와 맞춘다" if d["경쟁사_규제"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
