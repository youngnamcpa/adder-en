# -*- coding: utf-8 -*-
"""기준일인자 — 날짜 인자로 도는 도구가 두 기준일(재무기준일 F · 평가기준일 T)을 한 규칙으로 푼다(날짜 둘).

날짜의 정본은 `기준일.py` 다(가정 파일의 메타 두 칸). 이 모듈은 **가정 파일 없이 날짜 인자로 도는 도구**가 그 정본을 같은 규칙으로
부르게 하는 얇은 다리다 — 도구마다 따로 읽지 않는다.

도구는 두 쪽으로 갈린다.
  재무 쪽  재무 원천을 받는 · 읽는 도구(dart_fetch · sec_fetch · 원천축적 씨앗 · 받기 · 신고서재무 · 이력판정 · dart_원천 · sec_원천 ·
           미국원천읽기 · 동인원천 · 투자능력 · 공시채움 · tw_원천 재무). `--기준일` = 재무기준일 F — **지금 뜻 그대로**(별칭 `--재무기준일`)
  평가 쪽  시장 자료를 받는 도구(market_data · kofia_bond_yield · naver_price · peer_* · sec_peer_* · 산업베타 · 무차입세율 · 한계세율 ·
           tw_원천 종가). `--date` · `--기준일` = 평가기준일 T — **지금 뜻 그대로**(별칭 `--평가기준일`)

`--가정 가정.json` 을 주면 날짜 인자를 비워도 그 쪽 날짜를 `기준일.py` 로 푼다(메타.재무기준일이 없으면 F = T — 옛 가정 파일은 지금과 같다).
날짜 인자와 가정이 둘 다 있고 서로 다르면 **인자를 그대로 쓰되(옛 뜻) 경보**를 낸다 — 재무 도구에 평가기준일(분석일)을 넣거나 시장 도구에
재무기준일(분기말)을 넣은 실수를 잡는다.

재무기준일점검 — T 를 알면 받은 정기보고서 목록으로 F 를 대 본다(계약 0-5): F 의 보고가 T 뒤에 제출됐으면 F 가 T 의 정보 집합 밖이고,
F 보다 늦은 기간의 정기 보고가 T 이전에 제출됐으면 F 를 그 기간 끝으로 옮긴다.

사실거르기 · 공시거르기: T 를 알면 미국 원천(companyfacts 사실 · submissions 제출)에서 접수일이 T 뒤인 것을 뺀다(시점 자료).
뺀 건수는 기록으로 돌려준다. T 를 모르면 부르지 않는다(옛 동작 그대로).

표준 라이브러리만 쓴다. 회사 · 업종 이름은 없다.
"""
import datetime
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 기준일 as _기                                          # noqa: E402

재무, 평가 = "재무", "평가"
이름 = {재무: "재무기준일", 평가: "평가기준일"}
도움말 = {
    재무: "재무기준일 F YYYY-MM-DD — 재무 원천을 받는 날(평가기준일 전에 제출된 마지막 정기보고서의 기간 끝 · 회사 분기말). "
          "가정의 메타.재무기준일(없으면 메타.평가기준일). 옛 이름 --기준일 은 지금 뜻 그대로 재무기준일이다",
    평가: "평가기준일 T YYYY-MM-DD — 시장 자료(금리 · ERP · CRP · 스프레드 · 종가 · 시가총액 · 주식수 · 베타 창 끝 · 법령 시행일)를 받는 날 = "
          "분석일(가정의 메타.평가기준일)",
}
가정도움말 = ("가정 파일 — 날짜 인자를 비우면 기준일.py 로 이 도구 쪽 날짜(재무 쪽 F · 평가 쪽 T)를 푼다. "
          "둘 다 주고 다르면 인자를 그대로 쓰고 경보한다(옛 가정 파일은 F = T)")
제출허용일 = 7          # 52 · 53주 결산 — 기간 끝이 분기말과 며칠 어긋나는 회사


def 날짜(v):
    """'YYYY-MM-DD' · 'YYYYMMDD' · date → date (꼴이 아니면 기준일.기준일오류)."""
    if isinstance(v, str):
        s = v.strip()
        if re.match(r"^\d{8}$", s):
            s = "%s-%s-%s" % (s[:4], s[4:6], s[6:8])
        return _기.날짜(s)
    return _기.날짜(v)


def 가정읽기(가정):
    """경로 · dict · None → dict | None."""
    if isinstance(가정, dict):
        return 가정
    if not 가정:
        return None
    with io.open(가정, encoding="utf-8") as f:
        return json.load(f)


def 가정날짜(가정, 쪽):
    """가정(경로 · dict)의 그 쪽 날짜 → date | None. 재무 쪽은 기준일.재무기준일(없으면 평가기준일) · 평가 쪽은 기준일.평가기준일."""
    g = 가정읽기(가정)
    if g is None:
        return None
    return _기.재무기준일(g) if 쪽 == 재무 else _기.평가기준일(g)


def 꼴(d, 모양="iso"):
    """date → 'YYYY-MM-DD'(iso) · 'YYYYMMDD'(ymd)."""
    return d.strftime("%Y%m%d") if 모양 == "ymd" else d.isoformat()


def 풀기(주어진, 가정, 쪽, 모양="iso", 인자="--기준일", 경보=None, 출력=True):
    """날짜 인자와 가정에서 그 쪽 날짜를 푼다 → 글 | None.

    주어진 값이 있으면 **그대로 돌려준다**(옛 뜻 · 꼴도 바꾸지 않는다). 가정도 있고 날이 다르면 경보(목록 `경보` 에 더하고 표준오류에 한 줄).
    주어진 값이 없고 가정이 있으면 그 쪽 날짜를 `모양` 꼴로. 둘 다 없으면 None(부르는 쪽이 지금처럼 다룬다)."""
    if 주어진 not in (None, ""):
        if 가정:
            try:
                g날 = 가정날짜(가정, 쪽)
                if g날 is not None and 날짜(주어진) != g날:
                    _경보(경보, 출력, "%s %s 이(가) 가정의 %s %s 와 다릅니다 — %s 은(는) %s 입니다. 인자 값을 그대로 씁니다"
                        % (인자, 주어진, 이름[쪽], g날.isoformat(), 인자, 이름[쪽]))
            except (_기.기준일오류, OSError, ValueError) as e:
                _경보(경보, 출력, "가정의 날짜를 읽지 못했습니다 — %s" % e)
        return 주어진
    if 가정:
        try:
            g날 = 가정날짜(가정, 쪽)
        except (_기.기준일오류, OSError, ValueError) as e:
            sys.stderr.write("입력 오류 — 가정에서 %s 을(를) 풀지 못했습니다: %s\n" % (이름[쪽], e))
            raise SystemExit(2)                                        # 종료코드 입력오류 — 명령에서만 부른다
        return 꼴(g날, 모양) if g날 is not None else None
    return None


def 두날짜(가정=None, 재무주어진=None, 평가주어진=None):
    """(F 글 | None, T 글 | None) — 가정이 있으면 기준일.py 로, 없으면 주어진 값. 재무만 주고 평가가 없으면 T = None(부르는 쪽이 F = T 로 읽는다)."""
    F = 풀기(재무주어진, 가정, 재무, 출력=False)
    T = 풀기(평가주어진, 가정, 평가, 출력=False)
    return (꼴(날짜(F)) if F else None), (꼴(날짜(T)) if T else None)


def _경보(목록, 출력, 글):
    if isinstance(목록, list):
        목록.append(글)
    if 출력:
        try:
            sys.stderr.write("경보 — %s\n" % 글)
        except (OSError, ValueError):
            pass


def 머리(낸, 재무기준일=None, 평가기준일=None):
    """산출 머리에 두 날짜를 적는다 — `재무기준일` = F(값이 그날 것) · `평가기준일` = T(알면 · 모르면 지금 값 그대로 둔다). dict 를 고쳐 돌려준다.
    읽는 쪽이 재무 날짜가 필요하면 `재무기준일` 을 먼저, 없으면(옛 파일) `평가기준일` 을 본다."""
    if not isinstance(낸, dict):
        return 낸
    if 재무기준일:
        낸["재무기준일"] = _안전꼴(재무기준일)
    if 평가기준일:
        낸["평가기준일"] = _안전꼴(평가기준일)
    return 낸


def _안전꼴(v):
    """날짜로 읽히면 'YYYY-MM-DD', 아니면 받은 글 그대로(머리 칸에 적을 때 — 꼴 검사는 도구 본문이 한다)."""
    try:
        return 꼴(날짜(v))
    except (_기.기준일오류, TypeError, ValueError):
        return "%s" % v


def 재무날짜읽기(d):
    """도구 산출 머리에서 재무 날짜 → 글 | ''. `재무기준일` 먼저, 없으면(옛 파일 — F = T) `평가기준일`."""
    if not isinstance(d, dict):
        return ""
    return ("%s" % (d.get("재무기준일") or d.get("평가기준일") or "")).strip()


def 재무기준일점검(재무기준일, 평가기준일, 보고들, 허용=제출허용일):
    """T 를 알 때 정기보고서 목록으로 F 를 대 본다 → 경보 글 목록(계약 0-5).

    보고들 = [{"기간끝": 'YYYY-MM-DD', "제출일": 'YYYY-MM-DD' | 'YYYYMMDD', "이름": 글}] — 정기보고서(사업 · 반기 · 분기 · 10-K · 10-Q · 20-F …)만.
      ① F 를 기간 끝(± 허용일)으로 하는 보고가 있는데 모두 T 뒤에 제출됐다 — F 가 T 의 정보 집합 밖이다
      ② F 보다 늦은 기간 끝(허용일 넘게)의 보고가 T 이전(같은 날 포함)에 제출됐다 — F 를 그 기간 끝으로 옮긴다
    F · T 가 같거나 둘 중 하나가 없으면 빈 목록(옛 판 그대로)."""
    if not 재무기준일 or not 평가기준일:
        return []
    F, T = 날짜(재무기준일), 날짜(평가기준일)
    if F == T:
        return []
    경보 = []
    맞는 = []
    늦은 = []
    for b in 보고들 or []:
        try:
            끝 = 날짜(b.get("기간끝"))
            제 = 날짜(b.get("제출일"))
        except (_기.기준일오류, TypeError, AttributeError):
            continue
        if abs((끝 - F).days) <= 허용:
            맞는.append((제, b))
        elif 끝 > F + datetime.timedelta(days=허용) and 제 <= T:
            늦은.append((끝, 제, b))
    if 맞는 and all(제 > T for 제, _ in 맞는):
        제, b = min(맞는, key=lambda x: x[0])
        경보.append("재무기준일 %s 의 보고(%s · 제출 %s)가 평가기준일 %s 뒤에 제출됐습니다 — 평가기준일에 알 수 없던 재무입니다. "
                  "재무기준일을 그 앞 분기말로 물립니다" % (F.isoformat(), b.get("이름") or "", 제.isoformat(), T.isoformat()))
    if 늦은:
        끝, 제, b = max(늦은, key=lambda x: (x[0], x[1]))
        경보.append("평가기준일 %s 전에 더 늦은 기간(%s)의 정기 보고 %s 가 %s 에 제출됐습니다 — 재무기준일 %s 를 %s 로 옮깁니다"
                  % (T.isoformat(), 끝.isoformat(), b.get("이름") or "", 제.isoformat(), F.isoformat(), 끝.isoformat()))
    return 경보


# ══════════════════════════════════════════════════════════ 접수일 거르기(시점 자료)
# 평가기준일 T 에 알 수 있던 것만 쓴다. 미국 원천(submissions · companyfacts)에서 접수일이 T 뒤인 제출물과 사실을 뺀다.
# 같은 (태그, 기간)에 접수가 여럿이면 남은 것(T 이하) 가운데 가장 늦은 접수를 읽는 쪽이 고른다(sec_원천 · 미국원천읽기 규칙 그대로).
# T 를 모르면(None) 부르는 쪽이 이 함수를 부르지 않는다: 옛 동작 그대로다.
# 접수일이 T 와 같은 날이면 쓴다(신고서고르기의 「제출일 ≤ 기준일」 과 같은 경계).

def _접수날(글):
    s = ("%s" % (글 or "")).strip()[:10]
    if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
        return s
    if re.match(r"^\d{8}$", s):
        return "%s-%s-%s" % (s[:4], s[4:6], s[6:8])
    return None


def 사실거르기(cf, 평가기준일):
    """companyfacts 를 받아 (새 cf, 기록) 을 돌려준다. 접수일(filed)이 T 뒤인 사실을 뺀다. 사실이 모두 빠진 단위 · 태그는 지운다.
    접수일이 없는 사실은 판단할 수 없어 남기고 건수를 센다. 원본 dict 는 고치지 않는다."""
    T = 꼴(날짜(평가기준일))
    기록 = {"평가기준일": T, "기준": "companyfacts 사실의 filed > 평가기준일 이면 뺀다",
          "전체사실": 0, "거른사실": 0, "접수일없음": 0, "거른태그": 0, "거른접수": []}
    if not isinstance(cf, dict):
        return cf, 기록
    새 = dict(cf)
    새facts = {}
    거른접수 = {}
    for ns, 태그들 in (cf.get("facts") or {}).items():
        새ns = {}
        for 태그, 몸 in (태그들 or {}).items():
            새단위 = {}
            for 단위, arr in ((몸 or {}).get("units") or {}).items():
                남 = []
                for x in arr or []:
                    기록["전체사실"] += 1
                    f = _접수날(x.get("filed"))
                    if f is None:
                        기록["접수일없음"] += 1
                        남.append(x)
                    elif f <= T:
                        남.append(x)
                    else:
                        기록["거른사실"] += 1
                        k = (x.get("accn") or "", x.get("form") or "", f)
                        거른접수[k] = 거른접수.get(k, 0) + 1
                if 남:
                    새단위[단위] = 남
            if 새단위:
                새몸 = dict(몸)
                새몸["units"] = 새단위
                새ns[태그] = 새몸
            else:
                기록["거른태그"] += 1
        새facts[ns] = 새ns
    if "facts" in cf:
        새["facts"] = 새facts
    기록["거른접수"] = [{"accn": a, "양식": fm, "접수일": d, "사실수": n}
                    for (a, fm, d), n in sorted(거른접수.items(), key=lambda kv: (kv[0][2], kv[0][0]))]
    return 새, 기록


def 제출배열어긋남(sub):
    """submissions filings.recent 의 열 배열 길이가 서로 다르면 그 사실을 적은 글, 같으면 None.
    recent 는 같은 차례의 평행 배열이라 길이가 다르면 i 번째 줄의 양식 · 접수일 · 접수번호가 서로 다른 제출을 가리킨다."""
    rec = ((sub or {}).get("filings") or {}).get("recent") if isinstance(sub, dict) else None
    if not isinstance(rec, dict):
        return None
    길이 = {k: len(v) for k, v in rec.items() if isinstance(v, list)}
    if len(set(길이.values())) <= 1:
        return None
    n = len(rec.get("form") or [])
    다른 = sorted(k for k, v in 길이.items() if v != n)
    return ("submissions filings.recent 배열 길이가 어긋납니다(form %d줄 · %s). 줄 차례로 읽으면 다른 제출의 칸이 섞입니다. "
            "sec_fetch.py 로 다시 받거나 모든 배열을 같은 줄로 거른 판을 쓰십시오"
            % (n, " · ".join("%s %d줄" % (k, 길이[k]) for k in 다른[:6])))


def 공시거르기(sub, 평가기준일):
    """submissions 를 받아 (새 sub, 기록) 을 돌려준다. filings.recent 에서 접수일(filingDate, 없으면 acceptanceDateTime 앞 10자)이 T 뒤인 줄을 뺀다.
    filings.files(옛 쪽 목록)는 recent 보다 앞선 제출이라 그대로 둔다. 원본 dict 는 고치지 않는다."""
    T = 꼴(날짜(평가기준일))
    기록 = {"평가기준일": T, "기준": "submissions filings.recent 의 filingDate > 평가기준일 이면 뺀다",
          "전체제출": 0, "거른제출": 0, "양식별": {}, "거른보고": []}
    if not isinstance(sub, dict):
        return sub, 기록
    어긋 = 제출배열어긋남(sub)
    if 어긋:                                                  # 길이가 다른 배열을 그대로 두면 거른 뒤 줄이 섞인다. 거르지 않고 멈춘다
        raise ValueError(어긋)
    rec = ((sub.get("filings") or {}).get("recent")) or {}
    양 = rec.get("form") or []
    n = len(양)
    기록["전체제출"] = n
    둘 = []
    for i in range(n):
        def 칸(k):
            v = rec.get(k) or []
            return v[i] if i < len(v) else None
        f = _접수날(칸("filingDate")) or _접수날(칸("acceptanceDateTime"))
        if f is not None and f > T:
            기록["거른제출"] += 1
            기록["양식별"][양[i]] = 기록["양식별"].get(양[i], 0) + 1
            if 양[i] in ("10-K", "10-K/A", "10-Q", "10-Q/A", "20-F", "20-F/A", "40-F", "40-F/A", "10-KT", "6-K"):
                기록["거른보고"].append({"양식": 양[i], "기간끝": 칸("reportDate"), "접수일": f, "accession": 칸("accessionNumber")})
        else:
            둘.append(i)
    새rec = {}
    for k, v in rec.items():
        if isinstance(v, list) and len(v) == n:
            새rec[k] = [v[i] for i in 둘]
        else:
            새rec[k] = v
    새 = dict(sub)
    새filings = dict(sub.get("filings") or {})
    새filings["recent"] = 새rec
    새["filings"] = 새filings
    return 새, 기록


def 거름문장(사실기록=None, 공시기록=None):
    """기록 둘을 한 줄 요약으로(산출 로그 · 화면)."""
    조각 = []
    if 공시기록:
        조각.append("제출 %d건 가운데 %d건(10-K · 10-Q · 20-F · 40-F · 6-K %d건)" % (공시기록["전체제출"], 공시기록["거른제출"], len(공시기록["거른보고"])))
    if 사실기록:
        조각.append("companyfacts 사실 %d건 가운데 %d건(접수 %d건 · 사실이 모두 빠진 태그 %d개)"
                  % (사실기록["전체사실"], 사실기록["거른사실"], len(사실기록["거른접수"]), 사실기록["거른태그"]))
    T = (사실기록 or 공시기록 or {}).get("평가기준일", "")
    return "평가기준일 %s 뒤 접수를 뺐다: %s" % (T, " · ".join(조각) or "대상 없음")


# ══════════════════════════════════════════════════════════ 유사기업 쪽 시점 판정(frames · 개별 개념 · 상장 여부)
# frames 창구 값에는 접수일이 없고 접수번호(accn)만 있다. 접수번호 가운데 두 자리는 접수 해다(0001045810-26-000021 은 2026 접수).
# 회사의 submissions 접수일표(sec_peer_meta 가 sub_<티커>.json 에 남긴다)가 있으면 그 날로, 없으면 해로만 가린다.
# 해가 T 의 해와 같고 접수일표에 없으면 「모름」 이다. 모르는 값은 쓰지 않고 확인 불가(시점)로 둔다.

def 접수해(accn):
    """접수번호  접수 해(int) | None. 꼴: 10자리-2자리-6자리(대시 없이 18자리도)."""
    s = re.sub(r"\D", "", "%s" % (accn or ""))
    if len(s) != 18:
        return None
    yy = int(s[10:12])
    return 2000 + yy if yy < 80 else 1900 + yy


def 접수판정(accn, 접수일표, 평가기준일):
    """접수번호가 T 이하에 접수됐나  ("이하" | "뒤" | "모름", 접수일 글 | None).
    접수일표 = {접수번호: 'YYYY-MM-DD'}(대시 있는 꼴). 표에 있으면 그 날로, 없으면 접수 해로 가린다."""
    T = 꼴(날짜(평가기준일))
    d = (접수일표 or {}).get("%s" % (accn or ""))
    if d:
        d = _접수날(d)
        if d:
            return ("이하" if d <= T else "뒤"), d
    y = 접수해(accn)
    if y is None:
        return "모름", None
    if y < int(T[:4]):
        return "이하", None
    if y > int(T[:4]):
        return "뒤", None
    return "모름", None
