# -*- coding: utf-8 -*-
"""넘긴몫 — 판정을 다른 자리(15번 워크북 · 사람 · 검증 갈래)로 넘긴 몫을 한 장부에 모은다(S10-02 · 2026-10-18).

넘긴 몫이 흩어져 있으면 막는 길에 닿지 않는다 — 자체검사의 「→ 15번 … 가 판정」 줄은 목록(rc 무영향)이고, 거친 바퀴의 문항 · 범위 문항이
답을 받았는지, V1~V4 의 「사람이 볼 것」이 닫혔는지, 기본값으로 둔 판단이 사람 확인을 받았는지 읽는 기계가 없었다(S10 리뷰 실측: 예측 매출 0 ·
인건비 0 이 목록으로만 지나갔다). 이 장부가 그 정본이고 **납품관문과 8단계 「넘기기 전 점검」이 미결 0(또는 사유 적힘)을 요구한다.**

    python 스크립트/넘긴몫.py 가정.json                      # _raw/넘긴몫.json 을 (다시) 쓰고 요약을 찍는다 — 미결이 있으면 rc 1
    python 스크립트/넘긴몫.py 가정.json --사유 <키> "<사유>"   # 그 줄을 사유와 함께 닫는다(사람이 적는다 — 다시 써도 사유는 남는다)
    python 스크립트/넘긴몫.py 가정.json --사유 <키> "<까닭>" --확인 <지금 값>   # 분류 · 스위치 · 가정 키 숫자 · 원가 줄 대응 줄(고침 31회. 확인 값이 지금 가정과 같아야 닫힌다)
    python 스크립트/넘긴몫.py 가정.json --보기                # 쓰지 않고 보기만
    python 스크립트/넘긴몫.py 가정.json --보기 --사유 <키> "<사유>"   # 장부를 쓰지 않고 그 사유가 받힐지만 알린다(받힘 rc 0 · 거절 rc 2)

모으는 것(있는 것만 — 회사 · 업종 이름은 어디에도 없다)
  15번      자체검사의 「→ 15번 X-n 가 판정」 줄 — 워크북 마감 기록(「마감」이고 그 번호가 미완목록에 없음)이 있으면 닫힘, 없으면 미결
  검토      자체검사의 검토 경보(「검토 R-n — `검토의견.R-n` 로 닫는다」) — 닫히지 않은 것
  멈춤      `_raw/멈춤기록.json` 의 마지막 멈춤 문항(값 문항 · 범위 문항) — 같은 대상 · 노드의 답(`답[]`)이 멈춤 시각 뒤에 없으면 미결
  지도      동인진단이 돈 회차인데 동인 지도가 없음 · 원가 노드의 성격확정(사람)이 없음
  기본값    가정의 근거 칸(근거 · 원천근거 · WACC근거)에 「[기본값]」 · 「[판단] 기본값」 딱지 — 사람 답 대신 둔 기본값(사람 확인 대기).
            `[기본값]` 은 정식 출처 딱지다(가정_스키마 「출처 딱지」 · S10R1-N3) — 답이 없어 규칙의 기본으로 둔 칸은 근거 첫 칸을 `[기본값]` 으로 시작한다
  기본값 의심  판단 칸(동인 지도 · 거친 바퀴의 판단칸) · 멈춤 문항 대상인데 근거 첫 칸이 `[판단]` 이고 멈춤기록에 그 대상의 답이 없는 칸 —
            사람 답 없이 기본값을 두고 `[판단]` 으로 적었을 수 있다(`기본값의심` — 자체검사 ⑯ 도 같은 함수로 목록을 낸다)
  검증      `_raw/검증_V1~V4.md` 의 「사람이 볼 것」 절의 항목
  critical  `_raw/모순장부.json` 의 critical 가운데 해소 · 승격이 없는 것.
            `_raw/사이자본거래.json` 의 확인 불가가 닿은 13번 131~135 칸 가운데 사람이 닫지 않은 칸(키 `사이확인불가:<번호>`, us3 NIKE 133).
            사유 · 확인으로 닫지 않는다. 기준일 열에 값을 적고 원천근거 셋째 칸을 「사람 확인」 · 「없음 확인」 으로 적으면 사라진다
  원천 물음  `_raw/원천_조립.json` 의 「물음」(dart_원천 이 낸 판단 행 · 사람이 가를 물음, 넥센 6차 결함 2). 가정 `소비처` 에 분류 낱말을 적으면
            (기본 분류가 있는 줄은 기본과 다르게 적거나 `--사유`) 닫힌다. 원천 칸 물음(98 따위)은 그 칸에 값과 근거가 서면 닫힌다.
            번호 없는 물음(구조 단절 따위)도 싣는다. `--사유` 로 닫고, 구조 단절은 `관측.구조블록시작연도` 를 적으면 닫힌다(11차)
            구조 단절 물음에는 편입 회사 크기 칸(`편입크기` 따위. 물음 칸 또는 `_raw/거친바퀴.json` 머리)이 있으면 끝에 붙인다(판정 4회차)
  매출 정의  손익계산서에 총액 매출과 다른 수익 지표(`거친바퀴.매출정의물음`, 판단값 `거친범위.순액지표낱말`)가 있으면 어느 분모 위에
            세울지 묻는다. `--사유` 로 닫는다(11차 제일기획 3절). 근거 파일은 연결 재무 파일을 먼저 적는다(판정 4회차)
  미배선 축  `_raw/매출스트림_웹조사.json` 의 축(B1 `scenario_axes[]` · B2 `축추가[]`) 가운데 `_raw/축배선.json` 으로 가정 줄에 잇지 않은 것
            (`거친바퀴.미배선축`. 한 표의 `B1축_미배선` · `B2축_미배선` 과 같은 셈). 축을 배선하면 줄이 사라지고, 축배선 줄이나 축 항목의
            `안담은사유`(20자 넘게)를 적으면 닫힌다
  확인 불가  `_raw/동인원천.json` 의 `확인불가[]`(동인원천이 읽지 못한 칸 · 사업지표 보류). 원천 칸 번호면 가정 원천에 값과 근거가
            서면 닫히고, 그 밖은 `--사유` 로 닫는다(판정 3회차 C3)
닫는 법 — 원인을 고치고 다시 돌리거나(그 줄이 사라진다), 고치지 않을 까닭이 있으면 `--사유` 로 적는다(사유가 있는 줄은 미결로 세지 않는다).
종료 코드 — 0 미결 0 · 1 미결 있음 · 2 입력 오류
"""
import argparse
import collections
import datetime
import glob
import hashlib
import io
import json
import os
import re
import decimal
import sys
import unicodedata

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:                                    # noqa: BLE001
    pass
여기 = os.path.dirname(os.path.abspath(__file__))
if 여기 not in sys.path:
    sys.path.insert(0, 여기)
from 종료코드 import 통과, 발견, 입력오류                # noqa: E402

파일이름 = "넘긴몫.json"
기본값딱지 = re.compile(r"\[기본값\]|\[Default\]|\[판단\]\s*기본값|\[Judgment\]\s*default", re.I)
_15번 = re.compile(r"\u2192\s*((?:15번\s+[ICR]-\d+\S*\s*(?:·\s*)?)+)\s*[이가] 판정")     # 고침 38회. 자체검사 스위치 무효 줄은 조사를 맞춘다
_번호들 = re.compile(r"([ICR]-\d+)")
_검토 = re.compile(r"\(검토 (R-\d+)")


_시나리오re = re.compile(r"\[?(비관|기준|낙관)\]?")
_같은물음넘김 = re.compile(r"같은 물음: 넘긴 몫 원천 물음")


def _시나리오빼기(머리):
    """판정7 S7-1. 경보 머리에서 시나리오 낱말(비관 · 기준 · 낙관)을 뺀 글. 시나리오만 다른 같은 경보를 한 줄로 묶는 키."""
    return re.sub(r"\s+", " ", _시나리오re.sub("", 머리, count=1)).strip()[:80]


def _펴기(글):
    """판정7 S7-1 · O7-3. 여러 줄 경보를 한 줄로 편다(줄 사이 「 / 」). 장부는 첫 줄만 실어 뒤 줄(손잡이 · 행 이름)을 잃었다."""
    return " / ".join(l.strip() for l in ("%s" % 글).replace("PLACE_N", "\n").split("\n") if l.strip())


def _읽기(p):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _키(*조각):
    return hashlib.md5("|".join("%s" % x for x in 조각).encode("utf-8")).hexdigest()[:10]


def _칸값(가정, 블록, 번):
    """근거 블록의 번호 칸이 가리키는 가정 값(3차 회차 6번 — 넘긴몫 키를 글이 아니라 칸과 값에 묶는다). 근거 → 가정 · 시점가정 · 표,
    원천근거 → 원천, WACC근거 → WACC. 못 찾으면 None(그때도 키는 칸에 묶인다)."""
    곳 = {"근거": ("가정", "시점가정", "표"), "원천근거": ("원천",), "WACC근거": ("WACC",), "소비처": ("소비처",)}.get(블록, ())
    for k in 곳:
        d = 가정.get(k)
        if isinstance(d, dict) and str(번) in d:
            return d[str(번)]
    return None


_칸키들 = set()        # 이번 모으기에서 칸과 값에 묶인 줄의 키(옛키끼리 잇기는 글에 묶인 줄만 한다)
# 판정 10회차 H10-1 · H10-5. 이번 모으기에서 자체검사 결과(㊴ 무게 표 · 결합 경보)가 적은 「범위 근거 약」 표지와 엔진 자 범위.
# 묶기가 읽는다. 자체검사를 돌리지 않은 모으기(납품관문)는 비어 있고 결합민감도 파일의 표지만 쓴다
_검사재료 = {"근약": [], "엔진자": []}

_근약줄 = re.compile(r"^\s*(A-\d+|\S.*?\S)\s{2,}.*?범위 근거 약:\s*(.*)$")
_엔진자줄 = re.compile(r"^\s*(A-\d+|\S.*?\S)\s{2,}엔진 자 범위 \[([-\d.e+]+), ([-\d.e+]+)\] · 주당가치 최대 변화 ([\d.]+)%")


def _검사재료읽기(결):
    """판정 10회차 H10-1 · H10-5. 자체검사 결과의 목록 · 경보 줄에서 (1) 「범위 근거 약:」 표지가 붙은 손잡이(㊴ 무게 표 머리의 가정 번호
    또는 이름)와 그 까닭 (2) ㊴ 무게 표의 「엔진 자 범위 [하, 상] · 주당가치 최대 변화 n%」 를 읽어 `_검사재료` 에 둔다."""
    _검사재료["근약"], _검사재료["엔진자"] = [], []
    for 검 in ((결 or {}).get("검사") or []) if isinstance(결, dict) else []:
        for 글 in list(검.get("목록") or []) + list(검.get("경보") or []):
            for l in ("%s" % 글).replace("PLACE_N", "\n").split("\n"):
                l = re.sub(r"\*\*", "", l)
                m = _엔진자줄.match(l)
                if m:
                    try:
                        _검사재료["엔진자"].append((m.group(1).strip(), float(m.group(2)), float(m.group(3)), float(m.group(4)) / 100.0))
                    except ValueError:
                        pass
                m = _근약줄.match(l)
                if m:
                    _검사재료["근약"].append((m.group(1).strip(), m.group(2).strip()))


def 사유찾기(사유표, x, 옛키표=None):
    """줄 x 의 사유. 지금 키, 없으면 옛 키(글 해시 키, 3차 회차 6번 전 장부)로 찾는다. 옛 키는 글이 그대로일 때만 같다.
    판정 9회차 H9-5. 글에 묶인 줄은 옛 장부 줄의 `옛키`(표지를 걷은 글의 키)로도 찾는다(옛키표). 표지가 붙었다 떨어져도 사유가 이어진다.
    칸에 묶인 줄은 옛키끼리 잇지 않는다(값이 바뀌면 다시 열려야 한다)."""
    return 사유찾기키(사유표, x, 옛키표)[0]


def 사유찾기키(사유표, x, 옛키표=None):
    """사유찾기와 같다. (사유, 찾은 키) 를 돌려준다. 옛키표에서 찾았으면 키 앞에 「옛」(판정 11회차 H11-4. `_사유옛글` 로 사유를 단 옛 줄의 글을 찾는다)."""
    합 = x.get("옛합친")
    if isinstance(합, dict) and 합.get("키") and isinstance(합.get("형제"), list):
        return _옛합친사유(사유표, x, 옛키표, 합)
    공 = x.get("옛공유")
    if isinstance(공, dict) and 공.get("키"):
        return _옛공유사유(사유표, x, 옛키표, 공)
    return _사유찾기키(사유표, x, 옛키표)


def _옛합친고르기(사유, 합):
    """판정 12회차 J12-1. 옛 합친 줄 사유가 짚는 나뉜 줄의 주의 ID 집합. 사유 글의 주의 ID(M-nn-xxxxxx)가 먼저,
    없으면 사유 글의 13번 행(「13번 n」 · 판단값 `행꼴`)이 형제 일부의 행과만 겹칠 때. 고를 수 없으면 빈 집합."""
    형제 = [("%s" % i) for i in 합.get("형제") or []]
    고른 = {i for i in re.findall(r"M-\d+-[0-9a-f]+", "%s" % 사유) if i in 형제}
    if 고른:
        return 고른
    행 = set(옛주의행(사유)) | {int(n) for n in re.findall(r"13번 0*(\d{1,3})\b", "%s" % 사유)}
    행표 = 합.get("행") if isinstance(합.get("행"), dict) else {}
    고른 = {i for i in 형제 if 행 & set(행표.get(i) or [])} if 행 else set()
    return 고른 if len(고른) < len(형제) else set()


_옛합친표 = {}         # 판정 12회차 J12-1. _사유표 가 채운다: {옛 합친 키: 나뉜 줄 어디에도 못 보낸 옛 합친 줄 사유}
_나뉜키 = set()       # 판정 12회차 J12-1. _사유표 가 채운다: 나뉜 뒤에 쓴 장부 줄(`옛합친` 칸이 있는 줄)의 키


def _옛합친사유(사유표, x, 옛키표, 합):
    """판정 12회차 J12-1. 옛 원천 주의 여러 건 줄을 나눈 줄의 사유. 첫 줄이 물려받은 옛 합친 키의 사유는 사유 글이 짚는 주의 줄로 보낸다.
    짚는 줄을 못 고르면(옛 합친 줄의 글이 합친 꼴이었을 때) 나뉜 줄을 모두 열어 두고 글에 옛 사유를 보인다.
    나뉜 뒤 사람이 첫 줄에 단 사유(옛 글이 나뉜 꼴, 사유에 다른 주의 ID 없음)는 첫 줄에 둔다."""
    합키 = 합["키"]
    첫 = x["키"] == 합키
    if not 첫:
        v, k = _사유찾기키(사유표, x, 옛키표)
        if v:
            return v, k
    v, k = _사유찾기키(사유표, x if 첫 else {"키": 합키}, 옛키표)
    남긴 = _옛합친표.get(합키)
    if v and k == 합키 and 합키 in _나뉜키:
        if 첫:
            return v, k                                     # 나뉜 뒤 사람이 첫 줄에 단 사유
        v = None
    if v:
        고른 = _옛합친고르기(v, 합)
        if 고른:
            return (v, k) if 합.get("주의") in 고른 else (None, None)
        옛글 = (_사유옛글.get(k) or ("", False))[0]
        if not (_옛주의.search("%s" % 옛글) or v == 남긴):
            return (v, k) if 첫 else (None, None)
        남긴 = v
    if 남긴:
        x["옛합친사유"] = 남긴
        덧 = " (옛 합친 줄 사유: %s. 어느 주의 몫인지 사유 글에서 못 골라 나뉜 줄을 모두 엽니다. 맞는 줄에 `--사유` 를 다시 적습니다)" % 남긴
        if "옛 합친 줄 사유:" not in "%s" % x.get("글"):
            x["글"] = "%s%s" % (x.get("글") or "", 덧)
    return None, None


_공유옛사유 = {}       # 판정 13회차 K13-2. _사유표 가 채운다: {옛 장부 키: {그 줄의 옛키(없으면 ""): 사유}}
_옛공유표 = {}         # 판정 13회차 K13-2. _사유표 가 채운다: {나뉘기 전 칸 키: 나뉜 줄 어디에도 못 보낸 사유}


def _원천물음칸셈(조립):
    """판정 13회차 K13-2. 원천 조립 물음이 쓰는 칸(블록, 13번 행)마다 물음 수. 한 칸을 물음 둘 이상이 쓰면 그 줄들은 키를 나눈다."""
    셈 = {}
    for q in ((조립 or {}).get("물음") or []) if isinstance(조립, dict) else []:
        if isinstance(q, dict) and q.get("번호") is not None:
            칸 = ("소비처" if q.get("종류") == "소비처" else "원천근거", "%s" % q["번호"])
            셈[칸] = 셈.get(칸, 0) + 1
    return 셈


def _보정행(조):
    """판정 15회차 N4. 원천 조립 `보정`(A2 보정본) 가운데 기준일 열(`열이름` 마지막)을 고친 행: {번호 글: {"후": 보정 뒤 기준일 금액(원천 표, 없으면 새값), "까닭"}}.
    원천 물음(「물음」)의 금액 · 글은 도구가 보정 전에 적은 것이라, 이 행은 보정 뒤 금액으로 읽는다."""
    if not isinstance(조, dict):
        return {}
    열 = 조.get("열이름") if isinstance(조.get("열이름"), list) and 조.get("열이름") else None
    if not 열:
        return {}
    끝 = 열[-1]
    낸 = {}
    for y in 조.get("보정") or []:
        if not (isinstance(y, dict) and y.get("번호") is not None and y.get("열") == 끝):
            continue
        n = "%s" % y["번호"]
        원 = (조.get("원천") or {}).get(n) if isinstance(조.get("원천"), dict) else None
        후 = 원[len(열) - 1] if isinstance(원, list) and len(원) == len(열) and _수(원[len(열) - 1]) else y.get("새값")
        if _수(후):
            낸[n] = {"후": float(후), "까닭": "%s" % (y.get("까닭") or "")}
    return 낸


def _보정글(q, 보):
    """판정 15회차 N4. 보정이 기준일 금액을 바꾼 원천 물음 행의 줄 글 머리(없으면 빈 글)."""
    b = 보.get("%s" % q.get("번호"))
    if not b:
        return ""
    전 = q.get("금액")
    if _수(전) and abs(abs(전) - abs(b["후"])) < 0.5:
        return ""
    return ("(보정 뒤 이 행 기준일 잔액 %s. 뒤 물음 글의 금액은 보정 전 도구 값이다. 보정: %s) "
            % ("0" if b["후"] == 0 else "{:,.0f}".format(b["후"]), _말자르기(b["까닭"], 60) if b["까닭"] else "까닭 없음"))


def _옛공유형제(줄들):
    """판정 13회차 K13-2. 키를 나눈 원천 물음 줄(`옛공유`)마다 같은 칸 줄들의 옛키(글 키)를 `형제` 에 적는다."""
    모 = {}
    for x in 줄들:
        공 = x.get("옛공유")
        if isinstance(공, dict) and 공.get("키"):
            모.setdefault(공["키"], []).append(x.get("옛키") or "")
    for x in 줄들:
        공 = x.get("옛공유")
        if isinstance(공, dict) and 공.get("키"):
            공["형제"] = list(모[공["키"]])


def _옛공유사유(사유표, x, 옛키표, 공):
    """판정 13회차 K13-2. 한 칸을 같이 쓰던 원천 물음 줄(나뉘기 전 키 하나)을 나눈 줄의 사유. 제 키에 단 사유가 먼저다.
    나뉘기 전 키에 단 옛 사유는 옛 장부 줄의 옛키로 보낸다: 사유가 형제 가운데 한 줄에만 있으면(옛키로 그 줄만 닫았으면) 그 줄로,
    줄마다 다른 사유면 제 옛키 줄의 사유로 간다. 같은 사유가 여러 줄에 있거나(나뉘기 전 키 하나로 함께 닫음) 옛키를 모르는 줄에 있으면
    어느 물음 몫인지 못 고른다. 그때는 나뉜 줄을 모두 열고 글에 옛 사유를 보인다(옛 합친 주의 줄 처리와 같은 꼴)."""
    v, k = _사유찾기키(사유표, x, 옛키표)
    if v:
        return v, k
    합키 = 공["키"]
    표 = {o: s for o, s in (_공유옛사유.get(합키) or {}).items() if s}
    형제 = set(공.get("형제") or [])
    나 = x.get("옛키") or ""
    남긴 = None
    if 표:
        글들 = list(표.values())
        if set(표) <= 형제 and len(set(글들)) == len(글들):
            return (표[나], 합키) if 나 in 표 else (None, None)
        남긴 = 표.get(나) or 글들[0]
    남긴 = 남긴 or _옛공유표.get(합키)
    if 남긴:
        x["옛공유사유"] = 남긴
        if "옛 공유 키 사유:" not in "%s" % x.get("글"):
            x["글"] = ("%s (옛 공유 키 사유: %s. 한 행의 원천 물음 둘이 키 %s 를 같이 썼고 어느 물음 몫인지 사유 글에서 못 골라 나뉜 줄을 모두 엽니다. "
                      "맞는 줄에 `--사유` 를 다시 적습니다)" % (x.get("글") or "", 남긴, 합키))
    return None, None


def _사유찾기키(사유표, x, 옛키표=None):
    for k in (x["키"], x.get("옛키")):
        if k and 사유표.get(k):
            return 사유표[k], k
    if not 옛키표 or x["키"] in _칸키들:
        return None, None
    # 판정 10회차 H10-4. 옛키표에는 옛 장부 줄의 정규키(표지 문장 · 줄표 · 화살표를 걷은 글의 키, 「정:」 머리)도 든다
    k = x.get("옛키") or x["키"]
    if 옛키표.get(k):
        return 옛키표[k], "옛" + k
    if x.get("정규키") and 옛키표.get("정:" + x["정규키"]):
        return 옛키표["정:" + x["정규키"]], "옛정:" + x["정규키"]
    return None, None


def _표지빼기(글):
    """판정 9회차 H9-5. 키를 셀 글에서 판단값 `넘긴몫정렬.키표지꼴` 의 표지를 걷는다(걷은 글로 `옛키` 를 센다)."""
    글 = "%s" % 글
    for 쌍 in (정렬설정()[0].get("키표지꼴") or []):
        try:
            글 = re.sub(쌍[0], 쌍[1], 글)
        except (re.error, IndexError, TypeError):
            continue
    return 글


def _화살표빼기(글):
    """판정 10회차 S10-6. 장부에 싣는 글의 화살표를 걷는다. 주당가치 앞은 쌍점, 해와 해 사이는 물결, 그 밖은 「에서」.
    키와 옛키는 바꾸기 전 글로 센다(사람이 단 사유가 이어진다). 다른 도구의 원래 글은 그 도구 산출에 그대로 있다."""
    글 = "%s" % 글
    if "\u2192" not in 글:
        return 글
    글 = re.sub("\\s*\u2192\\s*(?=주당가치)", ": ", 글)
    글 = re.sub("(\\d{4})\\s*\u2192\\s*(\\d{4})", r"\1~\2", 글)
    return re.sub("\\s*\u2192\\s*", " 에서 ", 글)


def _문장들(글):
    """괄호 밖의 「. 」 에서 나눈 문장 목록(마침표는 뗀다)."""
    낸, 깊이, 앞 = [], 0, 0
    for i, c in enumerate(글):
        if c in "(「[":
            깊이 += 1
        elif c in ")」]":
            깊이 = max(0, 깊이 - 1)
        elif c == "." and 깊이 == 0 and i + 1 < len(글) and 글[i + 1] == " ":
            낸.append(글[앞:i])
            앞 = i + 2
    낸.append(글[앞:])
    return [s.strip() for s in 낸 if s.strip()]


def 정규글(글):
    """판정 10회차 H10-4. 키를 셀 글을 표지와 꾸밈에서 걷은 글. 줄표 · 화살표를 바꾸고, 판단값 `키표지꼴` 을 걷고,
    판단값 `키표지머리` 로 시작하는 문장(괄호 밖 「. 」 단위)과 「 · 」 꼬리 조각, 괄호 안 「, <머리>」 덧붙임을 일반 규칙으로 걷는다.
    새 표지가 와도 머리 낱말만 판단값에 더하면 된다. 기존 키는 바꾸지 않는다(이 글로 정규키를 하나 더 센다)."""
    글 = _표지빼기(_화살표빼기(_줄표빼기(re.sub(r"\*\*", "", "%s" % 글))))
    머리 = tuple(w for w in (정렬설정()[0].get("키표지머리") or []) if isinstance(w, str) and w)
    if not 머리:
        return re.sub(r"\s+", " ", 글).strip()
    조각 = []
    for s in _문장들(글):
        if s.startswith(머리):
            continue
        s = " · ".join(p for p in s.split(" · ") if not p.strip().startswith(머리))
        for w in 머리:
            s = re.sub(r",\s*" + re.escape(w.rstrip(": ")) + r"[^()]*(?=\))", "", s)
        if s.strip():
            조각.append(s.strip())
    return re.sub(r"\s+", " ", ". ".join(조각)).strip()


def _정규키(출처, 종류, 번호, 글):
    """판정 10회차 H10-4. 정규글로 센 키(출처는 장부에 실린 꼴로). 옛 장부 줄은 실린 글로, 새 줄은 펴기 전 글로 센다."""
    return _키(_줄표빼기(출처), 종류, 번호, 정규글(글)[:80])


_줄표 = "\u2014"


def _줄표빼기(글):
    """판정 8회차. 장부에 싣는 글의 줄표를 괄호 밖은 마침표, 괄호 안은 쉼표로 바꾼다. 키와 옛키는 바꾸기 전 글로 센다(사람이 단 사유가 이어진다).
    다른 도구에서 받은 글(자체검사 경보 따위)도 장부에 실을 때 같이 바꾼다. 그 도구의 원래 글은 그 도구 산출에 그대로 있다."""
    글 = "%s" % 글
    if _줄표 not in 글:
        return 글
    낸, 깊이, i = [], 0, 0
    while i < len(글):
        c = 글[i]
        if c in "(「[":
            깊이 += 1
        elif c in ")」]":
            깊이 = max(0, 깊이 - 1)
        if c != _줄표:
            낸.append(c)
            i += 1
            continue
        while 낸 and 낸[-1] == " ":
            낸.pop()
        if 낸 and 낸[-1] not in ".,:;(「[":
            낸.append("," if 깊이 else ".")
        i += 1
        while i < len(글) and 글[i] == " ":
            i += 1
        if 낸 and 낸[-1] not in "(「[":
            낸.append(" ")
    return "".join(낸).strip()


def _첫줄(글, 길=240):
    return re.sub(r"\*\*", "", ("%s" % 글).strip().split("\n")[0]).strip()[:길]


def 마감기록(회차):
    # 회차 바로 아래 · _raw · 한 단계 아래 폴더(워크북을 짓는 폴더에 마감 기록을 두는 회차 — 회차 20261023 `짓기/`)
    후보 = sorted(set(glob.glob(os.path.join(회차, "*마감*.json")) + glob.glob(os.path.join(회차, "_raw", "*마감*.json"))
                    + glob.glob(os.path.join(회차, "*", "*마감*.json"))),
                key=lambda p: -os.path.getmtime(p))
    for p in 후보:
        d = _읽기(p)
        if isinstance(d, dict) and "판정" in d and "가정" in d:
            return d, p
    return None, None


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
    """S10R1-N3 — 판단 칸(동인 지도 노드의 판단칸 · 거친 바퀴의 판단칸) · 멈춤 문항 대상(거친 바퀴 표의 문항)인데 근거 첫 칸이 `[판단]` 이고
    (「기본값」 낱말 없음) 멈춤기록에 그 대상의 답이 없으면 「기본값 의심」 → [(번호, 근거 첫 칸, 출처)]. 본선이 답 없이 기본값을 두고 `[판단]` 으로
    적으면 기본값 딱지 장부가 0 건이 되던 틈(리뷰 대행의 딱지에만 기대던 틈)을 메운다. 숫자 번호(가정 칸)만 본다 — 구조 선택 칸은 근거 칸이 없다."""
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
        if ((첫.startswith("[판단]") or 첫.lower().startswith("[judgment]")) or 첫.lower().startswith("[judgment]")) and not 기본값딱지.search(첫) and 번 not in 답:
            낸.append((번, 첫, 대상[번]))
    return 낸


편입크기칸 = ("편입크기", "편입회사크기", "편입규모")


def _크기수(k, x):
    """편입 크기 칸 하나를 사람이 읽는 꼴로. 배수 칸은 「배」, 비(比) 칸은 %, 큰 금액은 천 단위 쉼표, 목록은 빼고 적는다."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None if isinstance(x, (list, dict)) else "%s %s" % (k, x)
    if k.endswith("배수"):
        return "%s %.3f배" % (k, x)
    if k.endswith("비") or k.endswith("몫"):
        return "%s %.2f%%" % (k, x * 100)
    return "%s %s" % (k, "{:,.0f}".format(x) if abs(x) >= 1000 else ("%.4g" % x))


def _크기말(v):
    """판정 5회차 J5-2. 거친 바퀴가 지은 「글」 이 있으면 그것만 쓴다(칸 꼴이 바뀌어도 글이 정본이다). 없을 때만 칸을 사람이 읽는 꼴로 잇는다."""
    if isinstance(v, dict):
        if isinstance(v.get("글"), str) and v["글"].strip():
            return v["글"].strip()
        return " · ".join(t for t in (_크기수(k, x) for k, x in v.items() if x not in (None, "") and k not in ("해", "근거")) if t)
    if isinstance(v, (list, tuple)):
        return " / ".join(t for t in (_크기말(x) for x in v) if t)
    return ("%s" % v).strip() if v not in (None, "") else ""


_앵커연환산 = re.compile(r"구조신호 (\d{4}) 사업결합 기여매출_연환산 새로 ([\d,]+)")


def _앵커편입(y):
    """판정 11회차 K11-2. 새 판 신호 앵커 줄 요약의 {해: 사업결합 기여매출 연환산(원)}."""
    낸 = {}
    if ("%s" % (y.get("칸") or "")).strip() != "앵커":
        return 낸
    for m in _앵커연환산.finditer("%s" % (y.get("요약") or "")):
        try:
            낸.setdefault(m.group(1), float(m.group(2).replace(",", "")))
        except ValueError:
            continue
    return 낸


_앵커크기re = re.compile(r"(\d{4} 사업결합 기여매출 연환산 [^,()]+, 전년\(FY\d{4}A\) 매출의 \d+(?:\.\d+)?%)")   # _앵커크기글 이 쓰는 꼴


def _앵커크기글(회차, 가정, 해):
    """판정 11회차 K11-2. 편입 크기를 모르는 해에 새 판 신호 앵커가 사업결합 기여매출 연환산을 냈으면 그 크기와 전년 매출(원천 62) 대비 몫을 적는다."""
    해 = "%s" % (해 or "")
    새 = _읽기(os.path.join(회차, "_회차실행", "새신호.json"))
    for y in (새 if isinstance(새, list) else []):
        v = _앵커편입(y).get(해) if isinstance(y, dict) else None
        if v is None:
            continue
        몫 = ""
        try:
            배 = (정렬설정()[0].get("금액단위배") or {}).get(((가정.get("메타") or {}).get("금액단위") or ""))
            전 = ((가정.get("원천") or {}).get("62") or {}).get("FY%dA" % (int(해) - 1))
            if _수(배) and _수(전) and 전:
                몫 = ", 전년(FY%dA) 매출의 %.2f%%" % (int(해) - 1, v / (전 * 배) * 100)
        except (ValueError, TypeError, AttributeError):
            몫 = ""
        return (" (새 판 신호 앵커: %s 사업결합 기여매출 연환산 %s%s. 보호된 원천이 옛 판이라 거친 바퀴가 이 크기를 읽지 못했다)"
                % (해, ("%.1f억" % (v / 1e8)) if 1e8 <= abs(v) < 1e10 else _억글(v), 몫))
    return ""


def _편입크기글(q, 폴더):
    """판정 4회차(J1). 구조 단절 물음에 편입 회사 크기(매출 · 자산 · 연결 대비 몫)를 붙인다. 크기는 다른 도구(거친 바퀴)가 낼 칸이라
    아직 없을 수 있다. 물음 자체의 칸, 또는 `_raw/거친바퀴.json` 머리의 같은 이름 칸(해가 물음 이름의 해와 맞는 것)에 있으면 싣고, 없으면 빈 글."""
    for k in 편입크기칸:
        t = _크기말(q.get(k))
        if t:
            return " (편입 회사 크기: %s)" % t
    바 = _읽기(os.path.join(폴더, "거친바퀴.json"))
    해들 = set(re.findall(r"\d{4}", "%s" % (q.get("이름") or "")))
    for k in 편입크기칸:
        v = 바.get(k) if isinstance(바, dict) else None
        if isinstance(v, list):
            v = [x for x in v if not (isinstance(x, dict) and x.get("해") and not (set(re.findall(r"\d{4}", "%s" % x.get("해"))) & 해들))]
        t = _크기말(v)
        if t:
            return " (편입 회사 크기: %s)" % t
    t = _작은편입글(바, 해들)
    return (" (편입 회사 크기: %s)" % t) if t else ""


작은편입머리 = "작은 편입, 뺌 안 함"      # 거친바퀴.작은편입머리 와 같은 글이어야 한다(그쪽을 바꾸면 여기도 바꾼다)


def _작은편입글(바, 해들):
    """판정 6회차 J6-4. 거친 바퀴 머리 `편입크기` 는 범위에서 뺀 해만 싣는다. 편입 크기가 판단값 `거친범위.편입크기문턱` 아래라 빼지 않은 해는
    범위 출처 글에만 「작은 편입, 뺌 안 함 YYYY(…)」 로 남는다. 그 괄호 안 글을 찾아 「그 해를 범위에서 빼지 않음」 과 함께 돌려준다. 없으면 빈 글."""
    글들 = []

    def 훑기(o):
        if isinstance(o, str):
            if 작은편입머리 in o:
                글들.append(o)
        elif isinstance(o, dict):
            for v in o.values():
                훑기(v)
        elif isinstance(o, list):
            for v in o:
                훑기(v)
    훑기(바)
    for 글 in 글들:
        for mo in re.finditer(re.escape(작은편입머리) + r"\s*(\d{4})\(", 글):
            if mo.group(1) not in 해들:
                continue
            i, 깊이 = mo.end(), 1
            while i < len(글) and 깊이:
                깊이 += {"(": 1, ")": -1}.get(글[i], 0)
                i += 1
            if not 깊이:
                return "%s. 거친 바퀴가 이 해를 매출 증가율 범위에서 빼지 않았다(%s)" % (글[mo.end():i - 1], 작은편입머리)
    return ""


def _연결근거(폴더, x):
    """판정 4회차. 매출 정의 물음의 근거 파일을 연결 재무 파일로 댄다(엔진 매출은 연결이다). `거친바퀴.매출정의물음` 은 파일 이름 차례로
    별도 파일을 먼저 집는다. 같은 계정이 연결 파일(`dart_재무_연결_*.json`)의 손익계산서에 있으면 그 파일을, 없으면 물음이 집은 파일을 적는다.
    글 끝에 붙여 줄 키(글 앞 80자)는 바뀌지 않는다."""
    계정 = ("%s" % (x.get("계정") or "")).strip()
    for p in sorted(glob.glob(os.path.join(폴더, "dart_재무_연결_*.json"))):
        d = _읽기(p)
        for r in ((d or {}).get("list") or []) if isinstance(d, dict) else []:
            if isinstance(r, dict) and r.get("sj_div") in ("IS", "CIS") and ("%s" % (r.get("account_nm") or "")).strip() == 계정:
                return " (근거 _raw/%s, 연결)" % os.path.basename(p)
    f = x.get("파일")
    return (" (근거 _raw/%s%s)" % (f, ", 별도. 연결 파일에서 이 계정을 찾지 못했다" if "별도" in f else "")) if f else ""


설정파일 = os.path.join(여기, "자체검사문턱.json")


def 정렬설정():
    """판정 8회차. 판단값 `넘긴몫정렬` · `넘긴몫사유`(자체검사문턱.json)을 읽어 (정렬 값, 사유 값)을 돌려준다. 파일이나 키가 없으면 빈 사전(무게 0 · 묶음은 뿌리만)."""
    d = _읽기(설정파일)
    d = d if isinstance(d, dict) else {}
    낸 = []
    for k in ("넘긴몫정렬", "넘긴몫사유"):
        v = d.get(k).get("값") if isinstance(d.get(k), dict) else None
        낸.append(v if isinstance(v, dict) else {})
    return tuple(낸)


다른자기저 = ("다른자", "다른정의")      # 「다른범위」(급여와 인원의 범위 차 · 묶음 태그)는 자체검사 ㊴ 목록에 표지만 단다


def _수들(v):
    """가정 칸 값(스칼라 · 시나리오 · 열 사전)의 숫자 잎 목록."""
    if isinstance(v, bool):
        return []
    if isinstance(v, (int, float)):
        return [float(v)]
    if isinstance(v, dict):
        return [y for k in v for y in _수들(v[k])]
    if isinstance(v, list):
        return [y for k in v for y in _수들(k)]
    return []


def _값글(값들):
    if not 값들:
        return "없음"
    a, b = min(값들), max(값들)
    return ("%.4g" % a) if abs(a - b) <= 1e-12 else "%.4g ~ %.4g" % (a, b)


_빈절 = (re.compile(r"빠진 행 -\s*,\s*"), re.compile(r",?\s*값이 다른 행 -(?=\s*[.)]|$)"))


def _문장자르기(글, 길, 곳):
    """판정 8회차 J8-1. 글이 길을 넘으면 괄호 밖의 문장 끝(「. 」 또는 글 끝의 「.」)에서 자르고 「…(전문은 곳)」 을 붙인다.
    길 안에 문장 끝이 없으면 첫 문장 끝까지 둔다(괄호 가운데서 끊지 않는다). 문장 끝이 아예 없으면 길에서 자른다."""
    글 = ("%s" % 글).strip()
    if len(글) <= 길:
        return 글
    깊이, 끝 = 0, None
    for i, c in enumerate(글):
        if c in "(「[":
            깊이 += 1
        elif c in ")」]":
            깊이 = max(0, 깊이 - 1)
        elif c == "." and 깊이 == 0 and (i + 1 == len(글) or 글[i + 1] == " "):
            if i + 1 <= 길 or 끝 is None:
                끝 = i + 1
            if i + 1 > 길:
                break
    if 끝 is None:
        끝 = 길
    if 끝 >= len(글):
        return 글
    return "%s …(전문은 %s)" % (글[:끝].rstrip(), 곳)


def _기저근거글(글, 설):
    """다른 자 · 근거 모름 줄에 싣는 기저근거. 빈 목록 절(「빠진 행 -,」 · 「값이 다른 행 -」, 판정 8회차 S8-2)을 빼고 문장 끝에서 자른다(J8-1).
    길이는 판단값 `넘긴몫정렬.기저근거글자`."""
    글 = "%s" % 글
    for r in _빈절:
        글 = r.sub("", 글)
    길 = 설.get("기저근거글자") if isinstance(설.get("기저근거글자"), int) else 400
    return _문장자르기(글, 길, "_raw/동인진단.json")


def _엔진자실적손잡이(결합, 번, 가정, 설):
    """판정 8회차 O8-4 · H8-3. 결합 `손잡이` 가운데 출처가 엔진 자 실적인 가산 손잡이(하 · 상은 지금 값 대비 오프셋)로 엔진 자 범위를 만든다.
    지금 값은 거친 바퀴와 같은 함수(`_지금값`, 기준 · 예측 열 평균)로 읽는다. 출처 머리는 판단값 `넘긴몫정렬.엔진자출처머리`. 못 만들면 None."""
    머리들 = [w for w in (설.get("엔진자출처머리") or []) if isinstance(w, str) and w]
    if not (머리들 and isinstance(결합, dict) and isinstance(가정, dict)):
        return None
    for h in 결합.get("손잡이") or []:
        if not isinstance(h, dict) or h.get("방식") != "가산" or h.get("시나리오"):
            continue
        if 번 not in {("%s" % y).replace("A-", "").strip() for y in (h.get("대상") or [])}:
            continue
        출 = ("%s" % (h.get("출처") or "")).strip()
        a, b = h.get("하"), h.get("상")
        if not (any(출.startswith(w) for w in 머리들) and isinstance(a, (int, float)) and isinstance(b, (int, float))):
            continue
        try:
            import 거친바퀴 as _바퀴                              # noqa: PLC0415
            지금 = _바퀴._지금값(가정, 번, "기준")
        except Exception:                                       # noqa: BLE001
            지금 = None
        if not isinstance(지금, (int, float)) or isinstance(지금, bool):
            continue
        lo, hi = 지금 + min(a, b), 지금 + max(a, b)
        폭 = max(abs(hi - lo) * 0.01, 1e-9)
        머 = next(w for w in 머리들 if 출.startswith(w))
        창 = re.search(r"FY\d{4}A\s*~\s*FY\d{4}A(?:\(\d+해\))?", 출)
        return {"글": "[%.4g, %.4g]" % (lo, hi), "출처": "결합 손잡이 「%s」 의 %s%s 범위. 기준 지금 값 %.4g 에 하 · 상 오프셋을 더함"
                % (h.get("이름") or 번, 머, (" " + 창.group(0)) if 창 else "", 지금),
                "안": (lambda 값들, lo=lo, hi=hi, 폭=폭: bool(값들) and all(lo - 폭 <= x <= hi + 폭 for x in 값들))}
    return None


def 엔진자범위(칸, 결합, 번, 가정=None, 설=None):
    """판정7 S7-2 · J7-3. 다른 자 칸의 엔진 자 범위. 돌려주는 것은 {"글", "출처", "안"(값들이 범위 안인가)} 또는 None.
    ① 결합민감도 손잡이(`손잡이` · `뺀손잡이`)의 `다시쓴범위` {하, 상, 근거}(judge-21. 하 · 상은 그 줄의 값)
    ② 결합 `손잡이` 의 출처가 엔진 자 실적이면 그 하 · 상(지금 값 대비 오프셋)과 지금 값(판정 8회차 O8-4 · H8-3)
    ③ 동인진단 판단 칸 `대조` 가운데 「가정 원천」 으로 「다시 잰」 값(회계연도 열만. 없으면 모든 열)의 최소 ~ 최대."""
    for h in (list((결합 or {}).get("손잡이") or []) + list((결합 or {}).get("뺀손잡이") or [])) if isinstance(결합, dict) else []:
        if not isinstance(h, dict) or not isinstance(h.get("다시쓴범위"), dict):
            continue
        if 번 not in {("%s" % y).replace("A-", "").strip() for y in (h.get("대상") or [])}:
            continue
        d = h["다시쓴범위"]
        a, b = d.get("하"), d.get("상")
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            lo, hi = min(a, b), max(a, b)                 # 결합 `다시쓴범위` 의 하 · 상은 그 줄의 값이다(오프셋이 아니다)
            폭 = max(abs(hi - lo) * 0.01, 1e-9)
            return {"글": "[%.4g, %.4g]" % (lo, hi), "출처": "결합 다시쓴범위%s" % ((". %s" % ("%s" % d["근거"])[:80]) if d.get("근거") else ""),
                    "안": (lambda 값들, lo=lo, hi=hi, 폭=폭: bool(값들) and all(lo - 폭 <= x <= hi + 폭 for x in 값들))}
    엔 = _엔진자실적손잡이(결합, 번, 가정, 설 or {})
    if 엔:
        return 엔
    for k, v in ((칸.get("대조") or {}).items() if isinstance(칸.get("대조"), dict) else []):
        if "가정 원천" in k and "다시 잰" in k and isinstance(v, dict):
            쌍 = [(c, x) for c, x in v.items() if isinstance(x, (int, float)) and not isinstance(x, bool)]
            연 = [x for c, x in 쌍 if ("%s" % c).startswith("FY")] or [x for _c, x in 쌍]
            if not 연:
                continue
            lo, hi = min(연), max(연)
            폭 = max(abs(hi - lo) * 0.01, 1e-9)
            return {"글": "[%.4g, %.4g]" % (lo, hi), "출처": "동인진단 대조: %s" % k[:40],
                    "안": (lambda 값들, lo=lo, hi=hi, 폭=폭: bool(값들) and all(lo - 폭 <= x <= hi + 폭 for x in 값들))}
    # ④ 판정 10회차 H10-5. 자체검사 ㊴ 무게 표가 엔진 자 실적으로 다시 잰 범위(「A-080 엔진 자 범위 [하, 상]」)
    for 이, lo, hi, _w in _검사재료.get("엔진자") or []:
        m = re.match(r"^A-0*(\d+)$", 이)
        if m and m.group(1) == ("%s" % 번).lstrip("0"):
            lo, hi = min(lo, hi), max(lo, hi)
            폭 = max(abs(hi - lo) * 0.01, 1e-9)
            return {"글": "[%.4g, %.4g]" % (lo, hi), "출처": "자체검사 ㊴ 무게 표가 엔진 자 실적으로 다시 잰 범위",
                    "안": (lambda 값들, lo=lo, hi=hi, 폭=폭: bool(값들) and all(lo - 폭 <= x <= hi + 폭 for x in 값들))}
    return None


def _빈열(글):
    """판정7 한섬 Q8. 확인 불가 글이 짚은 빈 열(「뒤 열 FY2025A · 1H26A 을 찾지 못했다」) 목록. 못 읽으면 빈 목록."""
    m = re.search(r"뒤 열\s+(.+?)\s*(?:을|를)\s*찾지 못했다", "%s" % 글)
    return re.findall(r"(?:FY\d{4}A|\d[HQ]\d{2}A)", m.group(1)) if m else []


def _약정글(y):
    """판정 8회차 H8-5. 공급자금융 약정 한 줄의 재료 글. 투자능력이 단위 · 금액종류 · 사용액(run-22)을 실었으면 「이름 5,000 백만원(약정 한도, 사용액 원문에 없음)(기준일)」,
    없으면 종전 꼴(「이름 금액 통화(기준일)」)."""
    이름, 금, 기 = y.get("이름") or "", y.get("금액"), y.get("기준일") or ""
    if not any(k in y for k in ("단위", "원문금액", "금액종류", "사용액")):
        return "%s %s %s(%s)" % (이름, 금 if 금 is not None else "", y.get("통화") or "", 기)

    def 수글(v, u):
        return ("{:,.0f}".format(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v - round(v)) < 1e-9 else "%s" % v) + (" %s" % u if u else "")
    if 금 is not None:
        값 = 수글(금, y.get("단위") or y.get("통화") or "")
    elif y.get("원문금액") is not None:
        값 = 수글(y["원문금액"], y.get("원문단위") or "")
    else:
        값 = "금액 모름"
    종 = y.get("금액종류")
    if 종 == "잔액":
        덧 = ["채무 잔액"]
    else:
        덧 = ["약정 한도"] if 종 == "한도" else ([종] if 종 else [])
        u = y.get("사용액")
        u = u if isinstance(u, list) else ([u] if isinstance(u, dict) else [])
        u = [수글(z["원문금액"], z.get("원문단위") or "") for z in u if isinstance(z, dict) and z.get("원문금액") is not None]
        덧.append(("사용액 " + " · ".join(u)) if u else "사용액 원문에 없음")
    return "%s %s(%s)(%s)" % (이름, 값, ", ".join(덧), 기)


def 결합범위물음(결):
    """판정 5회차 S5-1 · J5-1. `_raw/결합민감도.json` 의 손잡이(`손잡이` · `뺀손잡이`) 가운데 `범위밖` 이면서 범위 근거가 약하다는 표지(`범위약`)가 있거나
    덮여 결합에서 뺀(`덮은손잡이`) 것의 물음 글 목록. 결합 경보는 이런 손잡이를 단정하지 않으므로 사람이 범위를 정하는 자리를 여기에 둔다."""
    낸 = []
    if not isinstance(결, dict):
        return 낸
    for h in list(결.get("손잡이") or []) + list(결.get("뺀손잡이") or []):
        if not isinstance(h, dict) or not h.get("범위밖") or not (h.get("범위약") or h.get("덮은손잡이")):
            continue
        a, b = h.get("하"), h.get("상")
        범 = ("지금 값 대비 [%+.4g, %+.4g]" % (a, b)) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else "범위 미상"
        약 = ("범위 근거가 약하다(%s). " % h["범위약"]) if h.get("범위약") else ""
        덮 = ("결합에서는 뺐다(뒤의 시나리오 손잡이가 그 줄을 덮는다: %s). " % " · ".join("%s" % n for n in h["덮은손잡이"])[:80]) if h.get("덮은손잡이") else ""
        낸.append("%s: 지금 값이 근거 범위 밖이다(%s, %s). %s%s기준 주당가치가 틀렸다고 단정하지 않는다. 이 범위가 예측을 대표하는지 정한다. "
                 "범위를 다시 세우거나 지금 값을 둔 까닭을 `--사유` 로 적는다" % (h.get("이름"), 범, h["범위밖"], 약, 덮))
    return 낸


_큰수 = re.compile(r"\d{1,3}(?:,\d{3}){2,}|\d{7,}")


def _지난설명(폴더, 결):
    """판정 10회차 J10-4. 옛 장부에만 남은 원천 주의(자체검사가 「옛 원천 주의」 로 적은 모순 장부 항목) 가운데 지금 경보와 같은 칸을 짚은 것.
    같은 칸 = 두 항목의 `칸` 이 같거나, 판단값 `넘긴몫정렬.지난설명같은수` 개 넘게 같은 큰 금액(7자리 넘는 수)을 적었다. 돌려주는 것 {지금 ID: [(옛 ID, 글)]}."""
    옛 = set()
    for 검 in ((결 or {}).get("검사") or []) if isinstance(결, dict) else []:
        for 글 in 검.get("경보") or []:
            if "옛 원천 주의" in ("%s" % 글):
                옛.update(re.findall(r"M-\d+-[0-9a-f]{6}", "%s" % 글))
    장 = _읽기(os.path.join(폴더, "모순장부.json"))
    if not (옛 and isinstance(장, dict)):
        return {}
    n = 정렬설정()[0].get("지난설명같은수")
    n = n if isinstance(n, int) and not isinstance(n, bool) else 2
    항 = {("%s" % x.get("ID")): x for x in 장.get("항목") or [] if isinstance(x, dict) and x.get("ID")}
    낸 = {}
    for i in sorted(옛):
        a = 항.get(i)
        if not a:
            continue
        aa = set(_큰수.findall("%s" % a.get("충돌")))
        for j, b in 항.items():
            if j == i or j in 옛 or b.get("상태") == "해소" or j.split("-")[:2] != i.split("-")[:2]:
                continue
            같칸 = bool(a.get("칸")) and a.get("칸") == b.get("칸")
            if 같칸 or len(aa & set(_큰수.findall("%s" % b.get("충돌")))) >= n:
                t = re.sub(r"^조립기 주의:\s*", "", re.sub(r"\*\*", "", "%s" % a.get("충돌"))).strip()
                낸.setdefault(j, []).append((i, _말자르기(t, 200)))
    return 낸


def _옮길칸글(x):
    """판정 11회차 J11-3. 보존본 줄에 회차실행이 견준 `옮길칸` 을 싣는다. 칸이 없으면 없다고 적는다(옛 보존본은 칸이 없어 아무것도 싣지 않는다).
    판정 13회차 O13-1. 돌려주는 것 (요약, 하위). 요약(「옮길 칸 n개(사람이 고친 칸 m개 먼저: …)」)은 글 머리(단계 다음)에, 하위 칸 글은 글 끝에 둔다.
    종전에는 정형 안내 문구 뒤라 로그가 160자에서 잘라 옮길 칸 목록이 안 보였다."""
    칸 = x.get("옮길칸")
    if not isinstance(칸, list):
        return "", ""
    if not 칸:
        return "회차실행이 보존본과 새 판을 견준 결과 옮길 칸이 비었습니다(보존본에만 있는 칸도, 사람이 고친 칸도 없음)", ""
    # 판정 12회차 O12-1. 사람이 고친 칸은 보임 수와 무관하게 먼저 다 싣고, 그 하위 칸(경로 · 보존본 · 새 산출)도 싣는다.
    # 나머지 칸은 판단값 `넘긴몫옛주의.옮길칸보임수` 에서 사람 칸 수를 뺀 만큼(종전에는 8개에서 잘라 사람이 고친 칸이 「외」 로 가려졌다)
    설 = 옛주의설정()
    보임, 하위보임 = _설정수(설, "옮길칸보임수", 8), _설정수(설, "하위보임수", 3)
    칸 = [c for c in 칸 if isinstance(c, dict)]
    사람 = [c for c in 칸 if "사람이 고친" in "%s" % (c.get("까닭") or "")]
    남 = [c for c in 칸 if c not in 사람]

    def 이름(c):
        return "%s %s" % (c.get("키") or "?", c.get("개수") if c.get("개수") is not None else "?")

    def 하위글(c):
        hs = [h for h in (c.get("하위") or []) if isinstance(h, dict)]
        if not hs:
            return ""
        수 = c.get("하위수") if isinstance(c.get("하위수"), int) else len(hs)
        return "%s(%s%s)" % (이름(c), "; ".join("%s: 보존본 %s, 새 산출 %s" % (h.get("길") or "?", h.get("보존본") or "?", h.get("새산출") or "?")
                                             for h in hs[:하위보임]), (" 외 %d" % (수 - min(len(hs), 하위보임))) if 수 > min(len(hs), 하위보임) else "")
    뒤 = max(0, 보임 - len(사람))
    목 = [이름(c) for c in 사람] + [이름(c) for c in 남[:뒤]]
    요약 = "옮길 칸 %d개(%s%s%s)" % (len(칸), ("사람이 고친 칸 %d개 먼저: " % len(사람)) if 사람 else "", " · ".join(목),
                               (" 외 %d" % (len(남) - 뒤)) if len(남) > 뒤 else "")
    하 = [g for g in (하위글(c) for c in 사람) if g]
    return 요약, (". 옮길 칸 하위(사람이 고친 칸): %s" % " · ".join(하)) if 하 else ""


def _같은줄오류(결, 닿):
    """판정 11회차 S11-2. critical 의 닿는 행(13번 원천 `H-n`)을 「13번 n」 으로 짚는 자체검사 오류(㉑ 보존 어긋남 따위)의 굵은 머리를 덧붙인다.
    오류는 장부 줄이 아니라(자체검사 관문이 본다) 같은 뿌리임만 적는다. 없으면 빈 글."""
    번들 = {"%d" % int(m.group(1)) for y in 닿 for m in [re.match(r"^H-0*(\d+)$", "%s" % y)] if m}
    낸 = []
    for 검 in ((결 or {}).get("검사") or []) if isinstance(결, dict) and 번들 else []:
        for g in 검.get("오류") or []:
            g = "%s" % g
            같 = sorted({n for n in re.findall(r"13번 0*(\d+)", g) if n in 번들}, key=int)
            m = re.search(r"\*\*(.+?)\*\*", g)
            if 같 and m:
                낸.append("자체검사 %s 오류 「%s」(13번 %s)" % ((검.get("기호") or "").split()[0], m.group(1).strip().rstrip(":"), " · ".join(같)))
    return (". 같은 줄을 짚는 %s" % " · ".join(낸[:3])) if 낸 else ""


_옛주의 = re.compile(r"옛 원천 주의 (\d+)건이 남았습니다\(((?:M-\d+-[0-9a-f]+(?:\s*·\s*)?)+)\)")


def 옛주의설정():
    """판정 12회차. 판단값 `넘긴몫옛주의`(자체검사문턱.json). 없으면 빈 사전(행을 읽지 않고, 옛 합친 줄 사유는 나뉜 줄을 모두 연다)."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫옛주의") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def _설정수(설, 키, 기본):
    v = 설.get(키)
    return v if isinstance(v, int) and not isinstance(v, bool) else 기본


def 옛주의행(글, 설=None):
    """판정 12회차 H12-3 · J11-1. 원천 주의 글이 적은 13번 행(「17행」 · 「37 · 46 을」 · 「지금 43」 · 「37=0」 · 「(46)」 꼴, 판단값 `행꼴`).
    글에 나온 차례대로, 겹치지 않게. 「13번 n」 꼴은 기존 뿌리꼴이 읽는다."""
    설 = 옛주의설정() if 설 is None else 설
    자리 = []
    for 꼴 in 설.get("행꼴") or []:
        try:
            자리 += [(m.start(), int(m.group(1))) for m in re.finditer(꼴, "%s" % 글)]
        except (re.error, IndexError, ValueError, TypeError):
            continue
    낸 = []
    for _i, n in sorted(자리):
        if n not in 낸:
            낸.append(n)
    return 낸


def _옛주의쪼개기(x, 옛주의글):
    """판정 11회차 J11-1. 「옛 원천 주의 N건이 남았습니다(M-a · M-b)」 경보를 주의마다 나눈 [(글, 덧)] . 한 건이면 빈 목록.
    덧 = 그 주의 내용(모순 장부 충돌 글) 과 ID. 묶기는 그 줄 글로 뿌리를 읽어 주의마다 제 뿌리에 선다."""
    m = _옛주의.search("%s" % x)
    ids = re.findall(r"M-\d+-[0-9a-f]+", m.group(2)) if m else []
    if len(ids) < 2:
        return []
    낸 = []
    for k, i in enumerate(ids):
        xi = ("%s" % x).replace(m.group(0), "옛 원천 주의 %d건 가운데 %d번째가 남았습니다" % (len(ids), k + 1), 1)
        낸.append((xi, " (주의 내용: %s) %s" % (_말자르기(옛주의글.get(i) or "모순 장부에 글 없음", 200), i)))
    return 낸


def _자체검사(가정, 가정경로):
    import 자체검사 as _자                                 # noqa: PLC0415
    return _자.검사결과(가정, 복사=True, 가정경로=가정경로)


# 미국시험 5회(4회 결함 9 · 10): 사유 재료 · 묶기가 회차 폴더의 「가정.json」 만 읽어 「가정_TXN.json」 같은 이름의 가정을 못 보고
#   있는 칸을 「칸이 없음」 으로 거절했다. 모으기가 받은 가정 경로를 _raw 폴더별로 적어 두고 그것을 먼저 읽는다
_가정곳 = {}


def _가정파일(폴더):
    """_raw 폴더(폴더)의 가정 파일 경로. 모으기가 받은 경로가 있으면 그것, 없으면 회차 폴더의 「가정.json」(옛 길)."""
    if not 폴더:
        return None
    return _가정곳.get(os.path.abspath(폴더)) or os.path.join(os.path.dirname(os.path.abspath(폴더)), "가정.json")


def 모으기(가정, 가정경로, 원천폴더=None, 자체검사포함=True):
    """→ [{"키", "출처", "종류", "글", "번호", "상태"("미결" · "닫힘"), "닫힘까닭"}].
    `자체검사포함=False` 면 자체검사 몫(15번 판정 · 검토 경보)을 빼고 모은다 — 부르는 쪽이 자체검사 결과와
    워크북 마감을 따로 볼 때 같은 것을 다시 세지 않게 한다."""
    회차 = os.path.dirname(os.path.abspath(가정경로))
    폴더 = 원천폴더 or os.path.join(회차, "_raw")
    _가정곳[os.path.abspath(폴더)] = os.path.abspath(가정경로)
    줄 = []
    _칸키들.clear()

    def 넣기(출처, 종류, 글, 번호=None, 닫힘=None, 칸=None, 길=240, 키글=None, 칸나눔=False, 칸값고정=False):
        """칸 = (블록, 번호) 면 키를 칸과 그 값에 묶는다(근거 글을 다듬어도 닫힘이 풀리지 않고, 값이 바뀌면 다시 열린다 — 3차 회차 6번).
        칸이 없는 줄(도구가 낸 글)은 종전대로 글에 묶는다. 길 = 장부에 남기는 글 길이(키는 글 앞 80자라 길이와 무관하다).
        키글 = 키를 셀 글(판정7 S7-1. 여러 줄 경보를 한 줄로 펴 실을 때 키는 종전처럼 첫 줄로 센다).
        칸나눔 = 참이면 같은 칸을 여러 줄이 쓴다(판정 13회차 K13-2. 한 행에 원천 물음 둘). 칸 키에 이 줄의 글 키를 더해 줄마다 다른 키를 주고,
        종전 칸 키는 `옛공유` 에 남긴다(그 키에 단 옛 사유는 `_옛공유사유` 가 옛키 사슬로 보낸다)."""
        옛키 = _키(출처, 종류, 번호, _첫줄(글 if 키글 is None else 키글)[:80])
        공유 = None
        if 칸:
            # 미국시험 12회 새 7(KO 28). 칸값고정 = 참이면 키를 칸 값과 무관하게 빈 칸 꼴로 센다(소비처를 적어도 키가 그대로다)
            값 = json.dumps(None if 칸값고정 else _칸값(가정, 칸[0], 칸[1]), ensure_ascii=False, sort_keys=True)
            키 = _키(출처, 종류, "칸", 칸[0], 칸[1], "값", 값)
            if 칸나눔:
                공유, 키 = 키, _키(출처, 종류, "칸", 칸[0], 칸[1], "값", 값, "물음", 옛키)
            _칸키들.add(키)
        else:
            # 판정 9회차 H9-5. 키는 글 그대로 센다(기존 키를 바꾸지 않는다). 표지를 걷은 글의 키가 다르면 그것을 `옛키` 로 단다
            키, 옛키 = 옛키, _키(출처, 종류, 번호, _첫줄(_표지빼기(글 if 키글 is None else 키글))[:80])
        줄.append({"키": 키, "출처": _줄표빼기(출처), "종류": 종류, "번호": 번호, "글": _화살표빼기(_줄표빼기(_첫줄(글, 길))),
                  "상태": "닫힘" if 닫힘 else "미결", "닫힘까닭": _화살표빼기(_줄표빼기(닫힘)) if 닫힘 else 닫힘})
        if 키 != 옛키:
            줄[-1]["옛키"] = 옛키
        if 공유:
            줄[-1]["옛공유"] = {"키": 공유, "형제": []}           # 형제(같은 칸 줄들의 옛키)는 원천 물음을 다 실은 뒤 채운다
        if not 칸:
            # 판정 10회차 H10-4. 표지 문장 · 줄표 · 화살표를 걷은 글의 키. 옛 장부 줄은 실린 글로 같은 키를 센다(사람이 단 사유를 잇는다)
            줄[-1]["정규키"] = _정규키(출처, 종류, 번호, _펴기(글))

    # ── 자체검사 — 15번으로 넘긴 줄 · 닫히지 않은 검토 경보
    마, 마곳 = 마감기록(회차)
    미완 = {("%s" % (x.get("번호") or "")) for x in ((마 or {}).get("미완목록") or []) if isinstance(x, dict)}
    결 = None
    try:
        if 자체검사포함:
            결 = _자체검사(가정, 가정경로)
    except Exception as e:                                  # noqa: BLE001
        넣기("자체검사", "검사 못 돎", "자체검사를 돌리지 못했다 — %s: %s" % (type(e).__name__, e))
    _검사재료읽기(결)
    지난 = _지난설명(폴더, 결)
    _장 = _읽기(os.path.join(폴더, "모순장부.json"))
    옛주의글 = {("%s" % y.get("ID")): re.sub(r"^조립기 주의:\s*", "", re.sub(r"\*\*", "", "%s" % (y.get("충돌") or ""))).strip()
               for y in ((_장 or {}).get("항목") or []) if isinstance(y, dict) and y.get("ID")} if isinstance(_장, dict) else {}
    for 검 in ((결 or {}).get("검사") or []):
        기호 = 검.get("기호") or ""
        for x in 검.get("목록") or []:
            m = _15번.search("%s" % x)
            if not m:
                continue
            번호들 = _번호들.findall(m.group(1))
            닫 = None
            if isinstance(마, dict) and 마.get("판정") == "마감" and not (set(번호들) & 미완):
                닫 = "워크북 마감(%s) — 15번 %s 통과" % (os.path.basename(마곳), " · ".join(번호들))
            넣기("자체검사 %s" % 기호, "15번 판정", x, " · ".join(번호들), 닫)
        # 판정7 S7-1. 「검토 R-n」 꼬리표가 없는 경보도 싣는다(㉖ 반기 금액 · 물량 역방향 · 스프레드 · 인건비율 따위가 장부에 닿지 않았다).
        # 키는 검사 기호와 글 머리. 시나리오 낱말만 다른 같은 글은 한 줄로 묶고 시나리오를 적는다(정보는 그대로 남는다).
        # 여러 줄 경보는 한 줄로 펴서 싣는다(판정7 O7-3. 첫 줄만 실어 뒤 줄의 손잡이가 장부에 닿지 않았다). 키는 종전처럼 첫 줄로 센다
        묶음 = {}
        for x in 검.get("경보") or []:
            x = "%s" % x
            if x.strip().startswith("방향 미선언 "):
                continue                                    # 자체검사도 세지 않는 줄
            m = _검토.search(x)
            if m:
                넣기("자체검사 %s" % 기호, "검토 의견", _펴기(x), m.group(1), 길=1200, 키글=x)
                continue
            m = _15번.search(x)
            if m:
                번호들 = _번호들.findall(m.group(1))
                닫 = None
                if isinstance(마, dict) and 마.get("판정") == "마감" and not (set(번호들) & 미완):
                    닫 = "워크북 마감(%s). 15번 %s 통과" % (os.path.basename(마곳), " · ".join(번호들))
                넣기("자체검사 %s" % 기호, "15번 판정", _펴기(x), " · ".join(번호들), 닫, 길=600, 키글=x)
                continue
            if _같은물음넘김.search(x):
                continue                                    # 같은 물음을 원천 물음 줄이 이미 싣는다(㉟ 공급자금융)
            머리 = _시나리오빼기(_첫줄(x))
            시 = _시나리오re.search(_첫줄(x))
            if 머리 in 묶음:
                if 시:
                    묶음[머리][1].append(시.group(1))
                continue
            묶음[머리] = (x, [시.group(1)] if 시 else [])
        for 머리, (x, 시들) in 묶음.items():
            덧 = (" (같은 경보: 시나리오 %s)" % " · ".join(시들)) if len(시들) > 1 else ""
            mi = re.match(r"[\s*]*\[(M-\d+-[0-9a-f]+)\b", "%s" % x)
            if mi and 지난.get(mi.group(1)):                  # 판정 10회차 J10-4. 같은 칸의 옛 장부 사람 설명을 붙여 보인다(닫지 않는다)
                덧 += "".join(" (지난 설명 %s, 이 경보를 닫지 않음: %s)" % (i, t) for i, t in 지난[mi.group(1)][:2])
            쪼갬 = _옛주의쪼개기(x, 옛주의글)
            if 쪼갬:                                          # 판정 11회차 J11-1. 옛 원천 주의 여러 건은 주의마다 한 줄(첫 줄은 종전 키)
                ids = [덧i.split()[-1] for _xi, 덧i in 쪼갬]
                옛설 = 옛주의설정()
                for k, (xi, 덧i) in enumerate(쪼갬):
                    넣기("자체검사 %s" % 기호, "자체검사 경보", _펴기(xi) + 덧 + 덧i, None, 길=1200 + len(덧) + len(덧i),
                        키글=머리 if k == 0 else "%s %s" % (ids[k], 머리))
                    # 판정 12회차 J12-1. 첫 줄은 옛 합친 줄의 키를 물려받는다. 옛 합친 줄에 단 사유를 어느 주의 줄로 보낼지
                    # 사유찾기키가 가리게, 나뉜 줄마다 합친 키 · 제 주의 ID · 형제 ID · 형제가 적은 13번 행을 단다
                    if k == 0:
                        합 = {"키": 줄[-1]["키"], "형제": ids, "행": {i: 옛주의행(옛주의글.get(i) or "", 옛설) for i in ids}}
                    줄[-1]["옛합친"] = dict(합, 주의=ids[k])
                continue
            넣기("자체검사 %s" % 기호, "자체검사 경보", _펴기(x) + 덧, None, 길=1200 + len(덧), 키글=머리)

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
                넣기("멈춤기록", 종류, "%s — %s" % (문.get("이름") or 문.get("대상"), (문.get("뼈대") or {}).get("원인") or ""),
                    "+".join("%s" % y for y in (문.get("대상") or [])) if isinstance(문.get("대상"), list) else None,
                    ("답(%s) — %s" % (a.get("시각"), ("%s" % a.get("답"))[:60])) if a else None)

    # ── 동인 지도
    지도 = _읽기(os.path.join(폴더, "동인지도.json"))
    진단 = _읽기(os.path.join(폴더, "동인진단.json"))
    if 지도 is None and isinstance(진단, dict):
        넣기("동인 지도", "지도 없음", "동인진단이 돈 회차인데 동인 지도(_raw/동인지도.json)가 없다 — `동인지도짓기.py` 로 v0 를 짓는다")
    elif isinstance(지도, dict):
        for x in 지도.get("노드") or []:
            if isinstance(x, dict) and ("%s" % x.get("노드", "")).startswith("원가줄") and x.get("선택") != "해당 없음":
                확 = x.get("성격확정") if isinstance(x.get("성격확정"), dict) else {}
                넣기("동인 지도", "성격 확정 대기", "%s — 성격(변동 · 고정 · 준변동) 판정을 사람이 확정하지 않았다" % x.get("노드"),
                    x.get("노드"), ("%s(%s)" % (확.get("방식"), 확.get("시각"))) if 확.get("누가") == "사람" else None)

    # ── 다른 갈래가 남긴 「모름」 표지(12차 gate-20). 키가 없는 회차는 건너뛴다.
    #    ① 동인진단 판단 칸의 기저 「다른자」(판정7: 「다른정의」 도. 엔진이 그 칸을 읽고 범위가 있을 때만): 그 범위는 엔진이 읽는 자와
    #       다른 자로 잰 것이다. 엔진 자 범위(결합 `다시쓴범위`, 없으면 동인진단 `대조` 의 가정 원천으로 다시 잰 값)를 함께 싣는다.
    #       판정7 S7-2. 근거 칸에 「다른 자」 라고만 적어서는 닫지 않는다. 지금 값이 엔진 자 범위 안이거나 `--사유` 가 있어야 닫힌다
    결합 = _읽기(os.path.join(폴더, "결합민감도.json"))
    정설 = 정렬설정()[0]
    기글자 = 정설.get("기저근거글자") if isinstance(정설.get("기저근거글자"), int) else 400
    for x in ((진단 or {}).get("항목") or []) if isinstance(진단, dict) else []:
        판 = (x.get("판정") if isinstance(x, dict) and isinstance(x.get("판정"), dict) else {}) or {}
        for 칸 in 판.get("판단칸") or []:
            if not (isinstance(칸, dict) and 칸.get("번호") is not None):
                continue
            번 = "%s" % 칸["번호"]
            기근 = "%s" % (칸.get("기저근거") or "기저근거 없음")
            if 칸.get("근거모름") is True:            # drv-21 표지. 모르는 값으로 잰 기저근거
                # 판정 8회차 J8-1. 기저근거를 글자 수로 자르면 핵심 절이 빠지고 괄호 가운데서 끊긴다. 문장 끝에서 자른다(키는 종전 글로 센다)
                틀 = ("%s %s: 동인진단이 범위 근거의 한 값을 모른 채 쟀습니다(%s). 그 값을 원문에서 확인한 뒤 범위를 씁니다. "
                      "확인했거나 이 범위를 쓰지 않으면 `--사유` 로 적습니다")
                넣기("동인 진단", "근거 모름", 틀 % (번, 칸.get("이름") or "", _기저근거글(기근, 정설)), 번, None, 길=400 + 기글자,
                    키글=틀 % (번, 칸.get("이름") or "", 기근[:200]))
            기 = 칸.get("기저")
            범 = 칸.get("범위")
            범있음 = isinstance(범, list) and bool(범) and all(isinstance(v, (int, float)) for v in 범)
            if 기 not in 다른자기저 or (기 != "다른자" and (_칸값(가정, "근거", 번) is None or not 범있음)):
                continue
            엔 = 엔진자범위(칸, 결합, 번, 가정, 정설)
            값들 = _수들(_칸값(가정, "근거", 번))
            닫, 엔글 = None, "엔진 자 범위는 아직 없습니다"
            if 엔:
                엔글 = "엔진 자 범위 %s(%s)" % (엔["글"], 엔["출처"])
                if 엔["안"](값들):
                    닫 = "지금 값이 엔진 자 범위 %s 안" % 엔["글"]
            범글 = ("범위 [%s]" % ", ".join("%.4g" % v for v in 범)) if 범있음 else "범위"
            틀 = ("%s %s: 동인진단이 낸 %s 는 엔진이 읽는 자와 다른 자(기저 %s)로 잰 것입니다(%s). %s. 지금 값 %s. "
                  "이 범위로 값을 고르지 않습니다. 엔진 자 범위 안 값을 고르거나 그 값을 둔 까닭을 `--사유` 로 적습니다(근거 칸에 「다른 자」 만 적어서는 닫히지 않습니다)")
            넣기("동인 진단", "다른 자 범위", 틀 % (번, 칸.get("이름") or "", 범글, 기, _기저근거글(기근, 정설), 엔글, _값글(값들)),
                번, 닫, 칸=("근거", 번), 길=700 + 기글자, 키글=틀 % (번, 칸.get("이름") or "", 범글, 기, 기근[:160], 엔글, _값글(값들)))
    #    ③ 회차실행이 `--다시` 로 보호 단계를 덮기 전에 남긴 보존본(run-21 `_회차실행/보존.json`). 사람이 고친 판이었으면 고친 몫을 새 판에 옮겨야 한다
    보존 = _읽기(os.path.join(회차, "_회차실행", "보존.json"))
    for x in (보존 if isinstance(보존, list) else ((보존 or {}).get("보존") or []) if isinstance(보존, dict) else []):
        if isinstance(x, dict) and x.get("보존"):
            # 판정 13회차 O13-1. 옮길 칸 요약은 단계 다음(로그 160자 안), 하위 칸 글은 끝. 키 · 옛키 · 정규키는 종전 글(요약 없는 꼴)로 센다
            보안내 = "`--다시` 로 덮기 전 산출 %s 를 %s 에 남겼습니다. 사람이나 갈래가 고친 판이었으면 두 판을 견주어 고친 몫을 새 판에 다시 " \
                "옮깁니다. 옮겼거나 옮길 것이 없으면 `--사유` 로 적습니다%s" % (x.get("원래") or "?", x.get("보존"),
                                                        (" (까닭: %s)" % x.get("까닭")) if x.get("까닭") else "")
            옮요, 옮하 = _옮길칸글(x)
            보단계 = x.get("단계") or "?"
            보옛글 = "%s 단계: %s" % (보단계, 보안내)
            넣기("회차실행", "보존본", "%s 단계: %s%s%s" % (보단계, ("%s. " % 옮요) if 옮요 else "", 보안내, 옮하), None, None,
                길=600 + len(옮요) + len(옮하), 키글=보옛글)       # 판정 12회차 O12-1. 옮길 칸 글이 잘리지 않게(키는 글 앞 80자)
            if 줄[-1].get("정규키"):
                줄[-1]["정규키"] = _정규키("회차실행", "보존본", None, _펴기(보옛글))
    #    ② 거친 바퀴 편입크기 행의 「크기모름」: 편입 의심 해의 크기를 셈하지 못했다. 사람이 `관측.구조블록시작연도` 를 적으면 닫힌다
    바퀴 = _읽기(os.path.join(폴더, "거친바퀴.json"))
    본해 = set()
    for x in (바퀴.get("편입크기") or []) if isinstance(바퀴, dict) and isinstance(바퀴.get("편입크기"), list) else []:
        if not (isinstance(x, dict) and x.get("크기모름") is True) or x.get("해") in 본해:
            continue
        본해.add(x.get("해"))
        블 = (가정.get("관측") or {}).get("구조블록시작연도") if isinstance(가정.get("관측"), dict) else None
        닫 = ("관측.구조블록시작연도 %s" % 블) if (isinstance(블, (int, float)) and not isinstance(블, bool)) else None
        넣기("거친 바퀴", "편입 크기 모름", "%s 편입 크기 모름: %s%s" % (x.get("해"), _크기말(x) or "글 없음", _앵커크기글(회차, 가정, x.get("해"))),
            None, 닫, 길=800)

    # ── 원천 물음(넥센 6차 결함 2). 조립 도구(dart_원천)가 소비처 칸 대신 올린 판단 행 · 사람이 가를 물음. 분류(가정 `소비처`)를 정하면 닫힌다.
    #    기본 분류가 있는 줄(30 · 35 따위)은 기본과 다른 분류를 적거나 `--사유` 로 기본을 확인한다. 98 같은 원천 칸은 가정 원천에 값과 근거가 서면 닫힌다
    조립 = None
    for 곳 in (os.path.join(폴더, "원천_조립.json"), os.path.join(폴더, "도구원본", "원천_조립.json")):
        조립 = _읽기(곳)
        if isinstance(조립, dict) and isinstance(조립.get("물음"), list):
            break
    분류어 = ("현금성", "운전자본", "비영업자산", "영업자산", "이자부부채", "부채성차감", "명시적 제외")
    칸셈 = _원천물음칸셈(조립)                              # 판정 13회차 K13-2. 같은 칸(13번 행)을 쓰는 원천 물음 수
    보정행 = _보정행(조립)                                  # 판정 15회차 N4
    안읽표 = _엔진안읽는칸(None, 가정)                       # 판정 16회차 O16-1 · O16-2. 엔진이 소비처를 읽지 않는 행(9번 회전일수)
    안읽분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    처음 = len(줄)
    스위치물음행 = set()                                       # 고침 34회(K1). 원천 물음 스위치 줄이 맡는 13번 행(엔진안닿음 줄과 겹치지 않게)
    밖구 = {k: y for k, y in _엔진밖칸(None, 가정).items() if y.get("구조")}     # 고침 36회(M22-1). 구조 값이 갈래를 정하는 행
    for q in ((조립 or {}).get("물음") or []) if isinstance(조립, dict) else []:
        if not isinstance(q, dict):
            continue
        if q.get("번호") is None:
            # 11차 제일기획 13번. 번호 없는 물음(구조 단절 따위)도 싣는다. 칸이 없어 글에 묶고 `--사유` 로 닫는다.
            # 구조 단절 물음은 사람이 `관측.구조블록시작연도` 를 적으면 닫힌다
            블 = (가정.get("관측") or {}).get("구조블록시작연도") if isinstance(가정.get("관측"), dict) else None
            닫 = ("관측.구조블록시작연도 %s" % 블) if (q.get("종류") == "구조단절" and isinstance(블, (int, float)) and not isinstance(블, bool)) else None
            # 판정 12회차 K12-2. 편입 묶음 머리가 되는 줄이라 새 판 신호 앵커 크기(편입 해 = 이름의 마지막 해)를 편입 크기 글 앞에 싣는다(600자에서 잘리지 않게)
            해들 = re.findall(r"\d{4}", "%s" % (q.get("이름") or ""))
            바 = _읽기(os.path.join(폴더, "거친바퀴.json")) if q.get("종류") == "구조단절" else None
            바 = 바.get("편입크기") if isinstance(바, dict) and isinstance(바.get("편입크기"), list) else []
            모름해 = {"%s" % x.get("해") for x in 바 if isinstance(x, dict) and x.get("크기모름") is True}
            앵 = _앵커크기글(회차, 가정, 해들[-1]) if 해들 and 해들[-1] in 모름해 else ""   # 거친 바퀴가 크기를 모르는 해만
            넣기("원천 조립", "원천 물음", "%s: %s%s%s" % (q.get("이름") or q.get("종류") or "번호 없는 물음", q.get("물음") or "", 앵,
                                                  _편입크기글(q, 폴더) if q.get("종류") == "구조단절" else ""), None, 닫,
                길=600 if q.get("종류") == "구조단절" else 240)   # 판정 5회차 J5-2. 편입 크기 글이 잘리지 않게(키는 글 앞 80자)
            if isinstance(q.get("원문값"), dict):
                줄[-1]["원문값"] = q["원문값"]                # 미국시험 12회 새 7. 사유의 금액을 견줄 원문 값(sec_원천)
                상 = _원천물음행상태(가정, q, 조립)           # 미국시험 13회 새 3. 사유의 행 결정을 견줄 가정 13번 기준일 열 상태
                if 상:
                    줄[-1]["행상태"] = 상
            급 = _급변행값(가정, q)                           # 미국시험 16회 새 7(ABBV 34). 열간 급변 물음 사유의 금액을 견줄 지금 행 값
            if 급:
                줄[-1]["급변"] = 급
            continue
        번 = "%s" % q["번호"]
        닫 = None
        안닿음 = ""
        if q.get("종류") == "소비처":
            # 고침 33회(판정 19회차 R19-1). 분류 칸은 엔진 · 붓기와 같은 길로 읽는다(소비처 키가 없으면 원천근거 넷째 칸)
            칸c = _칸분류글(가정, 번, 안읽분)
            v = 칸c["글"]
            곳 = "소비처" if 칸c["출처"] != "원천근거[3]" else "원천근거 넷째 칸"     # 줄 글에는 「원천근거.n」 꼴을 적지 않는다(뿌리꼴)
            # 판정 13회차 D13-2 · J13-1. 스위치에 걸린 줄(기본 칸 빔)은 엔진이 분류를 읽지 않는다. 적은 분류가 스위치 지금 값이 거는 분류와
            # 다르면 닫지 않고 글 앞에 「적은 분류가 엔진에 닿지 않는다」 를 싣는다(스위치 이름과 값은 가정 `스위치` 와 물음 글에서 읽는다)
            스줄 = _스위치줄(q, {"스위치꼴": [w for w in (정렬설정()[0].get("스위치기본꼴") or []) if isinstance(w, str) and w],
                             "스위치": 가정.get("스위치") if isinstance(가정.get("스위치"), dict) else {}}) if (v and not q.get("기본")) else None
            if q.get("번호") is not None and not q.get("기본") and _스위치줄(q, {"스위치꼴": [w for w in (정렬설정()[0].get("스위치기본꼴") or []) if isinstance(w, str) and w],
                                                               "스위치": 가정.get("스위치") if isinstance(가정.get("스위치"), dict) else {}}):
                스위치물음행.add(번)
            if 스줄 and v.startswith(분류어) and v != (스줄[2] or ""):
                갈 = _스위치엔진값(스줄[0], (가정.get("스위치") or {}).get(스줄[0]))        # 고침 36회(S22-1). 받는 값이 아니면 엔진 갈래를 함께 적는다
                안닿음 = ("(%s에 적은 분류 「%s」. 적은 분류가 엔진에 닿지 않는다. 바뀌는 것은 스위치 「%s」 값이다(%s)) "
                       % (곳, v[:30], 스줄[0], ("지금 「%s」" % 스줄[1]) if 갈 == 스줄[1] else "지금 %s, 엔진은 %s" % (
                           _스위치값글(스줄[1]), ("「%s」 갈래로 계산" % 갈) if 갈 else "갈래 모름")))
            elif 번 in 안읽표:
                # 판정 16회차 O16-1. 엔진이 소비처를 읽지 않는 행(9번 회전일수)은 소비처로 닫지 않는다. 엔진이 읽는 갈래와 다른 분류를 적으면
                # 스위치 줄처럼 「적은 분류가 엔진에 닿지 않는다」 를 싣고 어떤 사유로도 닫지 않는다(`엔진안닿음`)
                # 판정 17회차. 「적은 분류가 엔진에 닿지 않는다」 글은 `엔진안닿음:<행>` 줄 하나에만 싣는다(같은 묶음 13번 행). 이 줄은 가리키기만 한다
                # 고침 32회. 분류 이름과 정확히 같은 글만 엔진안닿음 줄로, 정확히 같지 않은 글은 `분류칸글:<행>` 줄로 가리킨다
                if v and _분류칸행(번) and not _분류칸정확(v):
                    안닿음 = "(%s에 적은 글 「%s」 는 줄 분류칸글:%s 에서 다룬다) " % (곳, v[:30], 번)
                elif _분류칸정확(v) and v != 안읽분:
                    안닿음 = "(%s에 적은 분류 「%s」 는 줄 엔진안닿음:%s 에서 다룬다) " % (곳, v[:30], 번)
            elif 번 in 밖구 and _분류칸정확(v) and v != 밖구[번].get("기본"):
                # 고침 36회(판정 22회차 M22-1). 가정 구조 값 때문에 분류가 값에 닿지 않는 행(미지급 항목 원천식 · 기타 「미사용」)은
                # 소비처로 닫지 않고 엔진안닿음 줄을 가리킨다(43 이자부부채 를 「닫힘」 으로 적던 것)
                안닿음 = "(%s에 적은 분류 「%s」 는 줄 엔진안닿음:%s 에서 다룬다) " % (곳, v[:30], 번)
            elif (_분류칸정확(v) and v != (q.get("기본") or "") and 칸c["원글"] == 칸c["원글"].lstrip()
                  and not _값물음(q.get("물음"))):          # 고침 44회(미국시험 9 새 결함 6). 값도 묻는 물음은 분류 칸만으로 닫지 않는다
                닫 = ("소비처 「%s」" % v[:30]) if 곳 == "소비처" else "소비처 「%s」(%s)" % (v[:30], 곳)
            칸 = ("소비처", 번)
        else:
            원 = (가정.get("원천") or {}).get(번)
            if isinstance(원, dict) and any(x is not None for x in 원.values()) and (가정.get("원천근거") or {}).get(번):
                닫 = "원천 %s 에 값과 근거가 섰다" % 번
            칸 = ("원천근거", 번)
        # 판정 3회차 C4(에스원). 공급자금융 분류는 모순 장부 M-06 · 투자능력 물음과 같은 판단이다. 이 줄 하나에서 정하게 글에 적는다
        같 = "(모순 장부 M-06 · 투자능력 물음과 같은 판단. 이 줄에서 정하면 자체검사 ㉟ 의 그 경보도 닫힌다) " if "공급자금융" in ("%s" % q.get("물음")) else ""
        보글 = _보정글(q, 보정행) if q.get("종류") == "소비처" else ""      # 판정 15회차 N4. 물음 글은 보정 전 값이라 보정 뒤 잔액을 앞에 적는다
        # 판정 16회차 O16-1 · O16-2. 9번이 회전일수로 굴리는 행은 엔진이 소비처를 읽지 않는다. 글 머리에 그 말을 싣고,
        # 소비처로 정하면 ㉟ 가 닫힌다는 말은 뺀다(값은 그대로라 오도)
        안y = 안읽표.get(번) if q.get("종류") == "소비처" else None
        # 판정 17회차 O17-2. 공급자금융 물음이면 원천 보정 길에 원천 조립의 모든 실적 기간 몫을 적는다
        안기 = _보정기간글(조립, q.get("이름"), 가정, 번) if (안y and "공급자금융" in ("%s" % q.get("물음"))) else ""
        엔머 = ("(%s) " % _안읽기본글(번, q.get("이름"), 안y, 안기)) if 안y else ""
        if 안y and 같:
            같 = "(모순 장부 M-06 · 투자능력 물음과 같은 판단) "
        넣기("원천 조립", "원천 물음", "13번 %s %s: %s%s%s%s%s" % (번, q.get("이름") or "", 안닿음, 엔머, 보글, 같, q.get("물음") or ""), 번, 닫, 칸=칸,
            길=240 + len(안닿음) + len(엔머) + len(보글), 칸나눔=칸셈.get(칸, 0) > 1,
            칸값고정=bool(q.get("종류") == "소비처" and _값물음(q.get("물음"))))   # 미국시험 12회 새 7. 값 물음은 소비처로 닫히지 않으니 키를 소비처와 무관하게
        if _값물음(q.get("물음")):
            줄[-1]["값물음"] = True                        # 고침 44회(미국시험 9 새 결함 6). 글이 잘려도 값 물음임을 남긴다
        if 안y:
            줄[-1]["엔진안읽음"] = _안읽거절글(번, q.get("이름"), 안y, 안읽분, 기간=안기)
            if 안닿음 and "분류칸글:" in 안닿음:
                줄[-1]["엔진안닿음"] = ("13번 %s %s 의 글 「%s」%s 분류 이름과 정확히 같지 않다(줄 분류칸글:%s). 사유로는 닫지 않습니다. "
                                    "칸에 분류 이름 하나만 적고 다시 돌린다" % (번, 칸c["칸말"], v[:30], _조사(v[:30], "이", "가"), 번))
            elif 안닿음:
                줄[-1]["엔진안닿음"] = _안읽거절글(번, q.get("이름"), 안y, 안읽분, 적=v[:30], 기간=안기)
    _옛공유형제(줄[처음:])
    # ── 판정 17회차 O17-1 · D17-1 · 한섬 C · J17-5. 엔진이 소비처를 읽지 않는 행은 원천 물음 줄이 없어도 가정 소비처를 돈다
    줄.extend(_엔진안닿음줄(가정, 조립, 안읽분, 스위치물음행))
    줄.extend(_스위치값줄(가정))                              # 고침 36회(판정 22회차 S22-1). 엔진이 받지 않는 스위치 값
    # 고침 32회(판정 18회차 H18-1). 가정 소비처 칸 글이 분류 이름과 정확히 같지 않으면 `분류칸글:<행>` 줄
    줄.extend(_분류칸글줄(가정, 안읽분))
    _안읽후보표지(줄, 조립, 안읽표)

    # ── 투자능력 공급자금융 물음(판정7 H7-2). 원천 조립이 약정 표를 못 찾아 물음을 내지 않은 회차에서 투자능력만 약정을 읽고 물었다.
    #    같은 물음이 원천 조립에 있으면 그 줄이 정본이라 싣지 않는다. `--사유` 로 닫는다(분류는 사람이 정한다)
    공원천 = any(isinstance(q, dict) and "공급자금융" in ("%s" % q.get("물음")) for q in ((조립 or {}).get("물음") or [])) if isinstance(조립, dict) else False
    능 = _읽기(os.path.join(폴더, "투자능력.json"))
    공 = 능.get("공급자금융") if isinstance(능, dict) and isinstance(능.get("공급자금융"), dict) else None    # drv-21 최상위 키. 약정이 없으면 null
    능물음 = ([dict(공, 재료=["%s %s %s(%s)" % (y.get("이름") or "", y.get("금액") if y.get("금액") is not None else "", y.get("통화") or "", y.get("기준일") or "")
                              for y in (공.get("약정") or []) if isinstance(y, dict)],
                    새재료=[_약정글(y) for y in (공.get("약정") or []) if isinstance(y, dict)])] if 공 and 공.get("분류") is None
            else ([] if 공 else ((능 or {}).get("물음") or []) if isinstance(능, dict) else []))
    for q in (능물음 if not 공원천 else []):
        if not (isinstance(q, dict) and "공급자금융" in ("%s" % q.get("항목")) + ("%s" % q.get("물음"))):
            continue
        재 = q.get("재료") if isinstance(q.get("재료"), list) else ([q["재료"]] if q.get("재료") else [])
        틀 = ("%s: %s. 후보 %s. 재료 %s. 원천 조립은 약정 표를 못 찾아 이 물음을 내지 않았다(모순 장부 M-06 과 같은 판단). "
              "분류를 정하면 가정 `소비처`(35 · 37 따위)에 적고 이 줄은 `--사유` 로 닫는다")
        머 = (q.get("항목") or "공급자금융약정", q.get("물음") or "", " / ".join("%s" % y for y in (q.get("후보") or [])) or "-")
        옛재 = " / ".join(("%s" % y).strip()[:80] for y in 재[:3]) or "-"
        새재 = " / ".join(("%s" % y).strip() for y in (q.get("새재료") or [])[:3]) or 옛재      # 판정 8회차 H8-5. 키는 종전 글로 센다
        넣기("투자능력", "원천 물음", 틀 % (머 + (새재,)), None, None, 길=800, 키글=틀 % (머 + (옛재,)))

    # ── 동인원천 확인 불가(판정 3회차 C3). 동인원천이 읽지 못한 칸(퇴직급여 538 · 사업지표 따위)은 로그에만 남았다. 원천 칸 번호면
    #    가정 원천에 값과 근거가 서면 닫히고, 번호가 아닌 항목은 `--사유` 로 닫는다
    동원 = _읽기(os.path.join(폴더, "동인원천.json"))
    for x in ((동원 or {}).get("확인불가") or []) if isinstance(동원, dict) else []:
        if not isinstance(x, dict):
            continue
        항 = ("%s" % (x.get("항목") or "")).strip()
        닫, 칸 = None, None
        if 항.isdigit():
            # 판정7 한섬 Q8. 옛 열에 값이 있다고 닫으면 「뒤 열을 찾지 못했다」 는 확인 불가가 스스로 닫힌다. 글이 짚은 빈 열(「뒤 열 X · Y」)에
            # 모두 값이 서야 닫는다. 빈 열을 글에서 못 읽으면 닫지 않는다(`--사유` 로 닫는다)
            원 = (가정.get("원천") or {}).get(항)
            빈열 = _빈열(x.get("원인") or x.get("까닭") or "")
            if (빈열 and isinstance(원, dict) and all(원.get(c) is not None for c in 빈열) and (가정.get("원천근거") or {}).get(항)):
                닫 = "원천 %s 의 빈 열(%s)에 값과 근거가 섰다" % (항, " · ".join(빈열))
            칸 = ("원천근거", 항)
        넣기("동인원천", "확인 불가", "%s: %s" % (항 or "항목 없음", x.get("원인") or x.get("까닭") or ""), 항 or None, 닫, 칸=칸)

    # ── 기본값 딱지 — 사람 답 대신 둔 기본값
    for 블록 in ("근거", "원천근거", "WACC근거"):
        for 번, v in ((가정.get(블록) or {}).items() if isinstance(가정.get(블록), dict) else ()):
            글 = json.dumps(v, ensure_ascii=False)
            if 기본값딱지.search(글):
                넣기("가정 %s" % 블록, "기본값 확인 대기", "%s.%s — 사람 답 대신 기본값을 두었다: %s" % (블록, 번, 글[:120]), "%s" % 번,
                    칸=(블록, "%s" % 번))

    # ── 기본값 의심 — 판단 칸 · 문항 대상인데 근거가 [판단] 이고 답이 없다(S10R1-N3 — 자체검사 몫이 아니다: 납품관문도 센다)
    for 번, 첫, 출 in 기본값의심(가정, 가정경로, 원천폴더):
        넣기("가정 근거", "기본값 의심", "근거.%s — %s인데 근거가 [판단] 이고 멈춤 답이 없다(사람 답 없이 둔 값이면 근거 첫 칸을 [기본값] 으로): %s"
            % (번, 출, 첫[:80]), 번, 칸=("근거", "%s" % 번))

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

    # ── 조사 축. 가정 줄에 잇지 않은 축(거친 바퀴 한 표의 하단에만 나오던 것을 장부에 올린다)
    웹 = _읽기(os.path.join(폴더, "매출스트림_웹조사.json"))
    if isinstance(웹, dict) and (웹.get("scenario_axes") or 웹.get("축추가")):
        try:
            import 거친바퀴 as _바퀴                              # noqa: PLC0415
            미 = _바퀴.미배선축(웹, 가정, _바퀴.축배선읽기(os.path.join(폴더, "축배선.json")))
        except Exception as e:                              # noqa: BLE001
            미 = []
            넣기("조사 축", "축 못 읽음", "조사 축의 배선을 읽지 못했다(%s: %s). 웹조사 파일과 축배선 파일의 꼴을 확인한다" % (type(e).__name__, ("%s" % e)[:120]))
        for x in 미:
            사 = x.get("안담은사유") or ""
            넣기("조사 축 %s" % (x.get("국면") or "B1"), "미배선 축",
                "%s: 가정 줄에 잇지 않았다(조사가 적은 자리: %s%s). `거친바퀴.py --배선 \"축 이름=가정번호\"` 로 잇거나, 담지 않을 축이면 "
                "축배선 줄이나 축 항목의 `안담은사유` 에 까닭을 20자 넘게 적는다"
                % (x.get("이름"), ("%s" % (x.get("maps_to") or "미기재"))[:60], (" · 배선 오류: %s" % ("%s" % x["까닭"])[:60]) if x.get("까닭") else ""),
                None, ("안담은사유: %s" % 사[:80]) if 사 else None)

    # ── 매출 정의 물음(11차 제일기획 3절). 손익계산서에 총액 매출과 다른 수익 지표가 있으면 어느 분모 위에 세울지 사람이 정한다. `--사유` 로 닫는다
    try:
        import 거친바퀴 as _바퀴2                                   # noqa: PLC0415
        매물 = _바퀴2.매출정의물음(가정경로)
    except Exception as e:                                  # noqa: BLE001
        매물 = []
        넣기("매출 정의", "물음 못 셈", "매출 정의 물음을 세지 못했다(%s: %s)" % (type(e).__name__, ("%s" % e)[:120]))
    for x in 매물:
        넣기("매출 정의", "원천 물음", "%s: %s%s" % (x.get("이름"), x.get("물음"), _연결근거(폴더, x)), None)

    # ── 결합 범위 물음(판정 5회차 S5-1 · J5-1). 지금 값이 근거 범위 밖인 손잡이 가운데 범위 근거가 약하다는 표지(`범위약`)가 있거나
    #    뒤의 시나리오 손잡이가 덮어 결합에서 뺀 것은 결합 경보가 「기준 주당가치는 이 범위 안 값이 아니다」 로 단정하지 않는다. 그 자리에 범위를 묻는다
    for x in 결합범위물음(_읽기(os.path.join(폴더, "결합민감도.json"))):
        넣기("결합민감도", "범위 물음", x, None, 길=400)

    # ── 모순 장부 critical. 장부의 칸 이름은 「중요도」 다(에스원 10차 5번: 「등급」 만 읽어 critical 이 한 줄도 안 실렸다)
    장 = _읽기(os.path.join(폴더, "모순장부.json"))
    if isinstance(장, dict):
        for x in 장.get("항목") or []:
            if isinstance(x, dict) and ("%s" % (x.get("중요도") or x.get("등급") or "")).lower() == "critical" and x.get("상태") != "해소" and not x.get("승격"):
                닿 = [("%s" % y) for y in (x.get("닿는_행") or [])]
                글 = "%s: %s%s" % (x.get("ID") or x.get("id") or "?", x.get("내용") or x.get("요약") or x.get("충돌") or "",
                                (". 닿는 행 %s" % " · ".join(닿)) if 닿 else "")
                넣기("모순 장부", "critical", 글 + _같은줄오류(결, 닿), x.get("ID") or x.get("id"), 길=600, 키글=글)
    줄.extend(_사이확인불가줄(가정, 폴더, 줄))                 # us3 NIKE 133. 사이 자본거래 확인 불가가 닫히지 않은 칸(사유로 닫지 않는다)
    # ── 회차실행 옛 판 산출 · 새 판 신호(판정 9회차 D9-1). 보호된 판단 산출이 옛 키트 판이면 관문에만 경보가 갔다. 사람 몫 줄로 싣는다.
    #    `_회차실행/새신호.json`(회차실행이 덮지 않는 이름으로 이번 판 도구를 돌려 새 산출에만 있는 칸)이 있으면 줄마다 싣는다. 없으면 건너뛴다
    판 = _읽기(os.path.join(회차, "진행판.json"))
    for 단, r in ((판 or {}).get("단계") or {}).items() if isinstance(판, dict) and isinstance(판.get("단계"), dict) else []:
        y = (r.get("마지막판정") if isinstance(r.get("마지막판정"), dict) else r) if isinstance(r, dict) else {}
        if y.get("상태") == "보호" and isinstance(y.get("옛판"), dict) and y["옛판"].get("글"):
            넣기("회차실행", "옛 판 산출", "%s 단계 산출이 보호되어 이번 판 도구로 다시 짓지 않았습니다(%s): %s" % (단, y["옛판"].get("종류") or "옛 판", y["옛판"]["글"]),
                None, None, 길=1200, 키글="옛 판 산출 %s %s" % (단, y["옛판"].get("종류") or ""))
    새 = _읽기(os.path.join(회차, "_회차실행", "새신호.json"))
    안셈재 = None
    for y in (새 if isinstance(새, list) else []):
        if not isinstance(y, dict):
            continue
        영 =("%s" % y["값영향"]).strip() if y.get("값영향") not in (None, "", "None") else ""
        # 판정 10회차 K10-2 · D10-3 · S10-5. run-24 의 `크기`(값 영향이 없을 때 금액과 견줄 값), `자리`(들어갈 가정 칸), `층`(「글」 이면 글만 다른 칸)
        크 = ("%s" % y["크기"]).strip() if y.get("크기") not in (None, "", "None") and not 영 else ""
        자리 = [("%s" % z).strip() for z in (y.get("자리") if isinstance(y.get("자리"), list) else ([y["자리"]] if y.get("자리") else []))]
        자리 = [z for z in 자리 if re.match(r"^(A-\d+|13번 \d+)$", z)]
        기록 = ("%s" % (y.get("층") or "")).strip() == "글"
        # 판정 11회차 K11-1. 크기 글은 칸 이름 바로 뒤(로그 · 먼저 볼 것이 160자에서 자른다). D11-3. 값 층인데 값 영향이 없으면 run-25 의 까닭을 싣는다
        무까 = ("%s" % y["값영향없음까닭"]).strip() if (not 영 and not 기록 and y.get("값영향없음까닭") not in (None, "", "None")) else ""
        # 판정 12회차 S12-3. 「값 영향 없음」 은 까닭이 값에 닿지 않는다고 적을 때만(판단값 `넘긴몫정렬.값영향없음낱말`). 그 밖은 「값 영향 안 셈」 이고
        # 들어갈 자리의 13번 줄 금액 합 ÷ 기준 주주가치를 크기로 칸 이름 바로 뒤에 싣는다(무게로는 쓰지 않는다)
        없음 = bool(무까) and any(w in 무까 for w in (정렬설정()[0].get("값영향없음낱말") or []) if isinstance(w, str) and w)
        크덧 = ""
        if 무까 and not 없음 and not 크:
            if 안셈재 is None:
                안셈재 = _사람값재료(폴더, 가정, 정렬설정()[0])
            크 = _자리크기글(자리, 안셈재, 폴더)
            크, 크덧 = _같은갈래빼기(크, 자리, "%s" % (y.get("요약") or ""), 안셈재, 폴더)      # 판정 13회차 S12-3 기록
        넣기("회차실행", "새 판 신호", "보호된 %s 산출이 옛 판이라 새 판 신호가 가정에 닿지 않았습니다: %s%s. %s%s%s%s" % (
            y.get("단계") or "?", y.get("칸") or "?", ("(크기 %s)" % 크) if 크 else "", ("%s" % (y.get("요약") or "")).strip(),
            (". 값 영향 %s" % 영) if 영 else "", (". 값 영향 %s: %s" % ("없음" if 없음 else "안 셈", 무까)) if 무까 else "",
            (". 들어갈 자리 %s" % " · ".join(자리)) if 자리 else ""),
            None, "기록 층: 글만 다른 칸이라 사유를 요구하지 않는다(회차실행 새신호 층 「글」)" if 기록 else None,
            길=800, 키글="새 판 신호 %s %s" % (y.get("단계") or "", y.get("칸") or ""))
        if 크덧 and 줄[-1].get("정규키"):                    # 판정 13회차 S12-3 기록. 정규키는 덧붙이기 전 글로 센다
            줄[-1]["정규키"] = _정규키("회차실행", "새 판 신호", None, 줄[-1]["글"].replace(크덧, "", 1))
        편해 = sorted(_앵커편입(y)) if not 기록 else []          # 판정 11회차 K11-2. 앵커의 사업결합 해는 편입 뿌리
        if 자리 or 편해:
            줄[-1]["자리"] = 자리 + ["편입 %s" % h for h in 편해]
        if 기록:
            줄[-1]["층"] = "기록"
    # ── 동인진단의 원가 줄 정의 어긋남 주의(판정 9회차 H9-1). 성격 분류기 줄이 가정 원가 줄의 어느 노드에도 들지 않으면 동인원천 값을
    #       그대로 부을 때 그 줄 몫이 원가에서 빠진다. 같은 원가 줄의 원천 어긋남(판단 칸 `원천어긋남` 의 13번 57k)이 있으면 그 줄을 글에 적어 묶음을 잇는다
    for 주 in ((진단 or {}).get("주의") or []) if isinstance(진단, dict) else []:
        if not (isinstance(주, str) and "원가 줄 정의 어긋남" in 주):
            continue
        어줄 = []
        for x in (진단.get("항목") or []):
            for 칸 in ((x.get("판정") or {}).get("판단칸") or []) if isinstance(x, dict) and isinstance(x.get("판정"), dict) else []:
                for z in (칸.get("원천어긋남") or []) if isinstance(칸, dict) else []:
                    n = ("%s" % (z.get("줄") if isinstance(z, dict) else z)).strip()
                    if re.match(r"^57\d$", n) and n not in 어줄:
                        어줄.append(n)
        빠 = re.search(r"노드에서 빠진 줄 ([\d ·]+\d)", "%s" % (진단.get("원가줄어긋남") or ""))
        대응 = ("어느 노드에도 들지 않는 분류기 줄 %s 의 자리. 어느 가정 원가 줄에 둘지" % 빠.group(1)) if 빠 else "가정 원가 줄과 성격 분류기 줄의 대응"
        같 = ("(%s 의 원천 어긋남과 같은 뿌리)" % " · ".join("13번 %s" % n for n in 어줄)) if 어줄 else ""
        틀 = "원가 줄 정의 어긋남%s: 동인원천 값을 가정 원천에 붓기 전에 원가 줄 대응(%s)을 먼저 정합니다. 그대로 부으면 그 줄 몫이 원가에서 빠집니다. 동인진단 주의: %s"
        a3 = re.search(r"A3 나머지 줄 (\d+) 이 받음", "%s" % (진단.get("원가줄어긋남") or ""))
        if a3:                                                    # 판정 11회차 H11-1: A3 가 이미 줄 k 를 나머지로 돌았다. 붓기를 말리지 않는다
            k = a3.group(1)
            대응 = 빠.group(1) if 빠 else "?"
            틀 = ("원가 줄 정의 어긋남%%s: A3 는 줄 %s 을 나머지로 돌려 분류기 줄 %%s 몫이 동인원천 57%s 에 들어 있습니다. 57%s 을 가정 원천에 부으면 원가에 듭니다. "
                  "붓기 전 가정 원가는 그만큼 작습니다. 동인진단 주의: %%s" % (k, k, k))
        넣기("동인 진단", "원가 줄 정의", 틀 % (같, 대응, re.sub(r"^경보\s*", "", 주.strip())), None, None, 길=1200,
            키글="원가 줄 정의 어긋남: %s" % (진단.get("원가줄어긋남") or 주[:80]))
    return 줄


def 사유빈약(사유, 설, x=None, 수가림=False):
    """판정 8회차 S8-4. 사유가 판단값 `넘긴몫사유.최소글자`(공백 · 부호 뺀 글자 수) 아래이거나 빈 낱말(`넘긴몫사유.빈낱말`)만이면
    그 까닭 글, 아니면 None. 끝의 날짜 꼬리(「 (YYYY-MM-DD)」)는 세지 않는다.
    판정 10회차 S10-4. 빈 낱말과 빈 말(`넘긴몫사유.빈말`, 「검토 완료」 · 「특이사항 없음」 따위)을 뺀 뒤 숫자 · 가정 번호 · 남는 낱말이 없으면 거절한다
    (빈 낱말을 길게 이어 붙인 사유). 거절 글은 다른 자 줄일 때만 「다른 자 류」 라고 적는다."""
    s = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*$", "", "%s" % (사유 or "")).strip()
    대 = 결정대조설정()                                     # 판정 16회차(고침 30회). 잠정 · 빈 근거(「업계 관행대로」 · 「모형 특성상 자연스러운 현상」)
    for 꼴 in 대.get("잠정꼴") or []:
        try:
            m = _잠정찾기(꼴, s)
        except re.error:
            m = None
        if m:
            return ("사유가 「%s」 %s 아직 정하지 않은 값입니다(판단값 `넘긴몫결정대조.잠정꼴`). 정한 값과 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다" % (m.group(0).strip(), _으로끝(m.group(0).strip())))
    빈근 = []
    for 꼴 in 대.get("빈근거꼴") or []:
        try:
            빈근 += [m.group(0).strip() for m in re.finditer(꼴, s)] if isinstance(꼴, str) and 꼴 else []
            s = re.sub(꼴, " ", s) if isinstance(꼴, str) and 꼴 else s
        except re.error:
            continue
    if 빈근:
        까 = 사유빈약(s, 설, x, 수가림)
        if not 까 and not (_꼴있음(s, 설.get("까닭꼴")) and len(_사유사실(s, 설, x)) >= _설정수(설, "까닭사실최소", 2)):
            # 권위 · 관행에 기댄 사유는 결정 꼴(「운전자본으로 둔다」)만으로 닫지 않는다. 걷고 남은 글에 까닭 꼴과 이 줄 글에 없는 사실이 있어야 한다
            까 = "빈 근거를 걷고 남은 글에 까닭(「…이라 · …므로 · …때문」 앞에 이 줄 글에 없는 사실 %d개 이상)이 없습니다" % _설정수(설, "까닭사실최소", 2)
        return ("%s. 「%s」 는 근거로 세지 않습니다(판단값 `넘긴몫결정대조.빈근거꼴`)" % (까, "」 · 「".join(빈근))) if 까 else None
    최소 = 설.get("최소글자") if isinstance(설.get("최소글자"), int) and not isinstance(설.get("최소글자"), bool) else None
    낱 = sorted((w for w in (설.get("빈낱말") or []) if isinstance(w, str) and w), key=len, reverse=True)
    류 = "「다른 자」 류 낱말" if (x is None or x.get("종류") in set(설.get("종류") or [])) else "빈 낱말"
    알맹 = re.sub(r"[\s\W_]+", "", s)
    결정 = _결정꼴(s, 설, x, 수가림=수가림) is True          # 판정 14회차 O14-2. 결정 꼴(「원가줄1 은 변동으로 본다」)은 최소글자 아래여도 잰다
    if 최소 is not None and len(알맹) < 최소 and not 결정:
        return "사유가 %d자(공백 · 부호 뺌)로 판단값 `넘긴몫사유.최소글자` %d자 아래입니다" % (len(알맹), 최소)
    남 = s
    for w in 낱:
        남 = 남.replace(w, " ")
    남알 = re.sub(r"[\s\W_]+", "", 남)
    if 낱 and not 남알:
        return "사유가 %s(판단값 `넘긴몫사유.빈낱말`)만 적었습니다" % 류
    if 낱 and 최소 is not None and len(남알) < 최소 and not 결정:   # 판정 9회차 S9-6. 빈 낱말을 이어 붙인 문장
        return "사유에서 빈 낱말(판단값 `넘긴몫사유.빈낱말`)을 빼면 %d자로 최소글자 %d자 아래입니다" % (len(남알), 최소)
    빈말 = sorted((w for w in (설.get("빈말") or []) if isinstance(w, str) and w), key=len, reverse=True)
    if 빈말 and not re.search(r"\d", 남):
        남2 = 남
        for w in 빈말:
            남2 = 남2.replace(w, " ")
        if not re.sub(r"[\s\W_]+", "", 남2):
            return ("사유에서 빈 낱말과 빈 말(판단값 `넘긴몫사유.빈낱말` · `빈말`)을 빼면 숫자 · 가정 번호 · 고유 낱말이 남지 않습니다")
    행 = _행분류사유(s, 설, x)
    if 행:
        return 행
    return _내용없음(s, 설, x, 수가림)


def _내용없음(s, 설, x, 수가림=False):
    """판정 13회차 K13-1 · K13-3 · O13-2 · O13-3 · D13-1 · H13-2 · S13-3 · J13-3. 사유가 「값을 무엇으로 했는가」 를 말하면 닫힌다.
    (가) 결정 꼴: 분류 · 처리 이름(판단값 `결정이름`)이나 값(숫자 · 스위치 값) 뒤에 「…로 · …에」 와 결정 말(`결정말`, 둔다 · 본다 · 넣는다 · 뺀다 ·
    더한다 따위)이 온다(「이자부부채로 본다」 · 「순차입금에 더한다」 · 「3%로 둔다」).
    (나) 까닭 · 근거: 까닭 꼴(`까닭꼴`, 「…이라」 · 「…므로」 · 「…때문」 · 「…작아」 따위)이나 한 일(`처리말` · `결정말`)이 있고, 이 줄 글에 없는 사실이
    `까닭사실최소` 개 이상이다. 사실은 낱말(2자 이상, 이 줄 글 · 그 합성어 앞부분 · 틀 낱말 · `사실아님` · 빈 낱말 · 일반말 · 처리말 · 결정말 밖, 용언 꼴 끝
    `사실끝뺌` 밖), 사실 숫자(`사실수꼴`. 날짜 · 가정 번호 · 이 줄 글의 숫자 밖), 출처(`출처낱말`, 한 개로 센다)다. 까닭 꼴도 한 일도 없으면 사실이
    `풍부사실최소` 개 이상이어야 한다. 중요성 까닭(`중요성꼴`, 「금액이 작아」)은 사람 몫 판단이라 받는다.
    닫지 않는 꼴: 예정 · 미루기(`미루기꼴`. (나) 의 까닭 꼴과 사실이 함께 있으면 받는다), 동어반복(같은 대상 낱말이 `동어반복수` 번 이상).
    대상(가정 번호 · 계정 이름)은 더는 요구하지 않는다. 대상 낱말은 사실로 세지 않는다.
    판정 15회차: 양자택일은 「· , / 및 내지 (또는 …)」 와 두 줄 번호(「원가 줄 2 또는 7」)도 잡는다. 미확정(「가닥」 · 「확정은 회의 뒤」)은 미루기다.
    분류를 묻는 원천 물음 행의 「값 · 수준으로」(`값수준빈말꼴`)는 까닭과 사실 둘 없이 닫지 않는다. 분류를 묻지 않는 줄의 분류 결정 말
    (「RONIC 은 이자부부채로 둔다」)은 한 일로 세지 않고, 그때는 사실 수만으로 받지 않는다. 사실이 숫자뿐이면 사실 수로 받지 않는다(J15-2).
    판단값 `내용요구` 가 거짓이면 보지 않는다. 한계: 낱말 꼴로 재는 휴리스틱이라 꾸며 낸 사실 낱말과 결정 꼴은 지나간다. 무심코 쓴 빈말을 막는 것이 목표다."""
    if 설.get("내용요구") is False:
        return None
    반복 = _사유동어반복(s, 설, x)
    if 반복:
        return ("사유가 같은 대상 낱말(「%s」)을 %d번 되풀이했습니다(판단값 `넘긴몫사유.동어반복수`). 대상 말고 그 값을 무엇으로 했는지, "
                "왜인지(이 줄 글에 없는 사실)를 적습니다" % 반복)
    양 = _양자택일(s, 설)
    if 양:
        return ("사유가 「%s」 처럼 둘 가운데 하나를 고르지 않았습니다(판단값 `넘긴몫사유.양자택일꼴`). 이 행을 무엇으로 두었는지 하나만 적습니다" % 양)
    # 판정 15회차 H14-2 · N1. 분류를 묻지 않는 줄의 분류 결정 말(「이자부부채로 둔다」)은 사실 · 한 일로 세지 않고, 그 말이 있으면 사실 수만으로 받지 않는다
    오결정 = _분류오결정(s, 설, x)
    사실 = _사유사실(오결정 or s, 설, x)
    까닭 = _꼴있음(s, 설.get("까닭꼴"))
    결정 = _결정꼴(s, 설, x, 수가림=수가림)              # 판정 16회차 K16-2. 가정 값을 못 읽는 숫자 손잡이 줄은 값 결정을 세지 않는다
    최소 = _설정수(설, "까닭사실최소", 2)
    풍부 = _설정수(설, "풍부사실최소", 3)
    까닭됨 = 까닭 and len(사실) >= 최소
    미 = _미루기결정자리(s, 설) if 까닭됨 else None          # 고침 33회(판정 19회차 W5). 까닭이 붙어도 결정 자리의 미루기 말은 받지 않는다
    강 = _강한미루기(s)                                  # 고침 34회(판정 20회차 W5). 까닭이 붙어도 받지 않는 미루기 말
    if (_미루기찾기(s, _미루기꼴들(설)) and not 까닭됨) or 미 or 강:
        머 = (("결정 자리(문장 끝 서술)가 미루기 말 「%s」 입니다. " % 미) if 미 else
              ("까닭이 붙어도 받지 않는 미루기 말 「%s」 이 있습니다(판단값 `넘긴몫까닭경보.강한미루기꼴`). " % 강) if 강 else "")
        return ("사유가 예정 · 미루기 · 미확정 · 검토만 말한 꼴(판단값 `넘긴몫사유.미루기꼴` · `넘긴몫까닭경보.미루기꼴`, 예: 예정 · 나중에 · 가닥 · 확정은 회의 뒤 · 확인 중 · 검토 후 유지 · 보류)입니다. "
                "%s지금 그 값을 무엇으로 두었는지 적고, 아직 정하지 않았으면 줄을 열어 둡니다" % 머)
    _마디줄["x"] = x                                     # 고침 50회(C36-2). 해소 꾸밈의 계정 이름을 이 줄 이름과 맞댄다
    try:
        마, 마조, _마s = _마디끝판별(s)                   # 고침 48회(미국시험 13 새 결함 6). 확인 값 없는 줄(구조 밖)도 마디 끝 열림 · 미해소는 받지 않는다
    finally:
        _마디줄["x"], _마디줄["t"] = None, None
    if 마 == "열림" and re.search(_지난반대꼴, 마조 or ""):
        return _지난반대글 % 마조                        # 고침 50회(C36-6)
    if 마 in ("열림", "미해소"):
        return ("사유의 「%s」 마디가 %s(판단값 `넘긴몫까닭경보.가림.마디끝`). 결정이 났으면 그 결정과 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다"
                % (마조, "끝나지 않은 서술(진행 · 대기 · 미래 · 의무 · 조건 · 양태 · 물음 · 미완)로 결정이 아직 열려 있습니다" if 마 == "열림"
                   else "이견을 적고 그 뒤에 이견을 받는 끝남 마디(해소됐다 · 정리됐다 · X 로 확정했다)가 없습니다"))
    이 = _이견미결기본(s)                                # 고침 44회(판정 30회차 M30-1). 확인 값 없는 줄도 이견의 해소가 부정 · 불확실이면 받지 않는다(고침 47회. 기본값 뒤집기 먼저)
    마설 = _마디끝설정()
    if 이 and 마 == "닫힘" and any(_마디꼴(마설, k) and re.search(마설[k], 이) for k in ("다툼말", "대기말")):
        이 = None                                       # 고침 48회(X34-0). 다툼 · 대기 낱말 마디가 모두 끝남 · 출처로 닫힌 글은 받는다
    if 이 and _해소부정(이):
        return ("사유가 이견을 적고 그 해소를 「%s」 로 적어 결정이 났다는 말이 없습니다(판단값 `넘긴몫까닭경보.가림.이견미결.해소확정꼴`, 「해소됐다 · 정리됐다 · 합의했다」 같은 확정 과거 서술만 해소로 봅니다). "
                "결정이 났으면 그 결정과 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다" % 이)
    if _영어글(s, 설)[0] and _영어설정(설):              # 고침 43회(미국시험 8 새 결함 2 · 3, J29-9). 영어 사유는 결정말 · 까닭 둘로 본다
        return _영어사유거절(s, 설, False, x)
    if x is not None and x.get("종류") == "원천 물음" and _분류줄(x, 설) and _꼴있음(s, 설.get("값수준빈말꼴")) and not 까닭됨:
        # 판정 15회차 K15-2. 분류를 묻는 행에서 「값 수준으로 · 0.4% 수준으로」 는 분류를 말하지 않는다
        return ("이 행은 분류를 묻습니다. 사유의 「값 · 수준으로」(판단값 `넘긴몫사유.값수준빈말꼴`)는 값 크기를 말할 뿐 분류와 그 까닭이 아닙니다. "
                "분류 이름과 까닭(이 줄 글에 없는 사실)을 적습니다(예: 「…라 운전자본으로 둔다」)")
    if 결정 or 까닭됨 or _꼴있음(s, 설.get("중요성꼴")) or _중요성무게(s, 설, x):
        return None
    if _꼴있음(s, 설.get("부정결정꼴")) and _꼴있음(s, 설.get("중복까닭꼴")):
        return None                                     # 판정 14회차. 「인건비 531 에 이미 들어 있어 따로 세우지 않는다」(겹셈 까닭과 하지 않는 결정)
    s한 = 오결정 or s
    한일 = _말있음(s한, 설.get("처리말")) or _말있음(s한, 설.get("결정말"))
    # 판정 15회차 J15-2. 숫자만 늘어놓은 사유(「183억 0.7% 1.2% 2.65조」)는 사실 수로 받지 않는다
    숫자뿐 = bool(사실) and all(re.search(r"\d", w) for w in 사실)
    if not 숫자뿐 and ((한일 and len(사실) >= 최소) or (len(사실) >= 풍부 and not 오결정)):
        return None
    예 = _대상예(x, 설)
    예글 = (" 이 줄의 대상 예: %s." % " · ".join("「%s」" % w for w in 예)) if 예 else ""
    셈글 = ("이 줄 글에 없는 사실 %d개(%s)" % (len(사실), " · ".join(sorted(사실))[:60])) if 사실 else "이 줄 글에 없는 사실 없음"
    return ("사유가 값을 무엇으로 했는지 말하지 않습니다(%s).%s (가) 분류 · 처리 이름이나 값에 「…로 둔다 · 본다 · 넣는다 · 뺀다 · 더한다」 "
            "(예: 「운전자본으로 둔다」 · 「3%%로 둔다」), 또는 (나) 「…이라 · …므로 · …때문 · …작아」 앞에 이 줄 글에 없는 사실(낱말 · 숫자 · 출처 %d개 이상)을 "
            "적습니다(판단값 `넘긴몫사유.결정이름` · `까닭꼴` · `까닭사실최소`). 「검토 완료」 · 「정함」 · 「반영함」 · 「인지」 는 무엇으로 했는지가 아닙니다"
            % (셈글, 예글, 최소))


def _중요성무게(s, 설, x):
    """판정 15회차 J15-3. 「중요하지 않음 0.7%」 처럼 이 줄의 무게 까닭(도구가 적은 값 영향)에 든 숫자를 들어 중요성을 말하면(판단값 `중요성무게꼴`,
    첫 괄호 = 숫자) 사람 몫 판단이라 받는다(「0.08% 로 작아」 와 같다). 무게 까닭에 없는 숫자(「0.5% 이라」 를 2.2% 줄에)는 받지 않는다."""
    for 꼴 in 설.get("중요성무게꼴") or []:
        try:
            for m in re.finditer(꼴, s) if isinstance(꼴, str) and 꼴 else []:
                if _무게수인가(m.group(1), x, 설):
                    return True
        except (re.error, IndexError):
            continue
    return False


def _분류오결정(s, 설, x):
    """판정 15회차 H14-2 · N1. 분류를 묻지 않는 줄(x)의 사유에 분류 이름 결정 꼴(「이자부부채로 둔다」)이 있으면 그 구절을 끊은 글, 아니면 None."""
    if x is None or _분류줄(x, 설):
        return None
    이름 = sorted((w for w in 설.get("분류이름") or [] if isinstance(w, str) and w), key=len, reverse=True)
    말 = sorted((w for w in 설.get("결정말") or [] if isinstance(w, str) and w), key=len, reverse=True)
    if not (이름 and 말):
        return None
    줄글0 = re.sub(r"\s+", "", "%s" % (x.get("글") or ""))
    꼴 = r"(%s)(?:\s*\([^)]*\))?\s*(?:으로|로|에)\s*[^.,;]{0,%d}?(?:%s)" % (
        "|".join(re.escape(w) for w in 이름), _설정수(설, "결정창", 14), "|".join(re.escape(w) for w in 말))
    끊 = [m for m in re.finditer(꼴, s) if m.group(1) not in 줄글0]
    if not 끊:
        return None
    for m in reversed(끊):
        s = s[:m.start()] + " . " + s[m.end():]
    return s


def _꼴있음(s, 꼴들):
    for 꼴 in 꼴들 or []:
        try:
            if isinstance(꼴, str) and 꼴 and re.search(꼴, s):
                return True
        except re.error:
            continue
    return False


def _결정꼴(s, 설, x=None, 수모음=False, 수가림=False):
    """판정 13회차. (가) 결정 꼴: 결정 이름 · 값(숫자, 가정 번호 · 13번 n 밖) 뒤(사이에 「기본」 이나 낱말 하나, 괄호 하나까지) 「…로 · …에 · …를」 에서
    판단값 `결정창` 자 안에 결정 말. 「볼지 · 둘지」 같은 물음 꼴(창 안의 「지」), 창 안의 「그대로」, 약한 말(`결정약한말`, 유지 · 처리)은 결정이 아니다.
    판정 14회차. 줄(x)을 주면 (1) 분류 이름(`분류이름`)은 그 줄이 분류를 묻는 줄(줄 글에 그 이름이나 `분류줄낱말` 이 있음)일 때만 결정이다(H14-2,
    숫자 손잡이 줄의 「이자부부채로 본다」). (2) 줄 글에 이미 있는 숫자도 결정 값으로 둔다(「8.5% 로 둔다」 는 지금 값을 고른 결정이다).
    J14-2(「24.6% 범위 안이라 그대로 반영 예정」)는 결정 꼴이 아니라 「예정」 을 사실로 센 것이 까닭이라 `사실아님` 에서 막는다. (3) 값 뒤 낱말 셋까지와 `값머리말`(수준 · 값 따위)
    뒤 「…로 둔다」 도 결정이다(K14-3 「FY2025A 133억 실적과 같은 수준으로 둔다」). (4) 행의 기본 분류(원천 물음 기본, 스위치가 거는 분류, 가정 소비처)를
    적고 `유지꼴`(그대로 · 유지 따위)을 쓰면 기본 유지 결정이다.
    판정 15회차. (5) 분류를 묻는 원천 물음 행에서 숫자 값(「0.4% 수준으로 둔다」)은 결정이 아니다(K15-2). (6) 분류를 묻지 않는 줄에서 사이 낱말이
    분류 이름이면 그 이름도 H14-2 로 잰다(「경계 변동 비영업자산으로 본다」). (7) 띄어 쓴 음수 값(「-15.1% 를」)도 값이다.
    (8) 값 바로 뒤 「그대로」 는 값을 말한 결정이다(「판가 변동 0 을 그대로 둔다」, O14-1). 결정말에 「끊는다」(D15-5).
    판정 16회차 K16-2. 수모음 = 참이면 결정으로 센 값 꼴의 [(숫자 글, 단위)] 를 돌려준다. 수가림 = 참이면 값 꼴을 결정으로 세지 않는다
    (가정 값을 못 읽는 숫자 손잡이 줄은 까닭 길만 본다)."""
    이름 = sorted((w for w in 설.get("결정이름") or [] if isinstance(w, str) and w), key=len, reverse=True)
    약 = {w for w in 설.get("결정약한말") or [] if isinstance(w, str)}
    말 = sorted((w for w in 설.get("결정말") or [] if isinstance(w, str) and w and w not in 약), key=len, reverse=True)
    if not 말:
        return False
    줄글0 = re.sub(r"\s+", "", "%s" % ((x or {}).get("글") or "")) if x is not None else ""
    분류 = {w for w in 설.get("분류이름") or [] if isinstance(w, str) and w}
    분류줄 = x is not None and (any(isinstance(w, str) and w and w in 줄글0 for w in 설.get("분류줄낱말") or []))
    분류행 = 분류줄 and (x or {}).get("종류") == "원천 물음"   # 판정 15회차 K15-2. 분류를 묻는 원천 물음 행
    기 = _행기본분류(x)
    if 기 and not 수모음 and _꼴있음(s, 설.get("유지꼴")) and any(re.search(r"(?<!비)%s" % re.escape(b), s) for b in 기):
        return "기본유지"                               # 최소글자 예외는 주지 않는다(「기타유동부채 그대로 운전자본 둠」 은 판정 13회차 거절 그대로)
    창 = _설정수(설, "결정창", 14)
    사이 = r"(?:\s*\([^)]*\))?(?:\s*기본)?(?:\s+(?!그대)[가-힣A-Za-z]{1,5})?"
    뒤 = r"\s*(?:으로|로|에서|에|대로|을|를)(\s*[^.,;지]{0,%d}?)(?:%s)" % (창, "|".join(re.escape(w) for w in 말))
    꼴들 = []
    if 이름:
        꼴들.append((r"(%s)%s%s" % ("|".join(re.escape(w) for w in 이름), 사이, 뒤), False))
    # 판정 15회차. 앞이 띄어 쓴 음수 부호(「실적 -15.1% 를 그대로 쓴다」)인 값도 결정 값이다(「A-190」 같은 번호는 아래에서 뺀다)
    수꼴 = r"(?:(?<![\w.,-])|(?<=\s-)|(?<=^-))\d[\d,]*(?:\.\d+)?\s*(?:조|억|백만원|만원|원|%p|%|bp|배)?"
    꼴들.append((수꼴 + 사이 + 뒤, True))
    머리 = [w for w in 설.get("값머리말") or [] if isinstance(w, str) and w]
    if 머리:
        # 단위 붙은 값만(「2026 기준 수준으로」 같은 연도 · 번호는 값이 아니다)
        꼴들.append((r"(?<![\w.,-])\d[\d,]*(?:\.\d+)?\s*(?:조|억|백만원|만원|원|%%p|%%|bp|배)(?:\s+[가-힣A-Za-z0-9]{1,6}){0,3}\s*(?:%s)"
                    % "|".join(re.escape(w) for w in 머리) + 뒤, True))
    자리 = [w for w in 설.get("결정자리") or [] if isinstance(w, str) and w]
    if 자리:                                             # 「판관비 수수료 줄에 넣는다」 · 「43행에 둔다」. 「이 줄에서 정함」 같은 지시말 뒤는 아니다
        꼴들.append((r"(?<=[가-힣0-9A-Za-z\s])(?:%s)%s" % ("|".join(re.escape(w) for w in 자리), 뒤), None))
    지시 = {w for w in 설.get("지시말") or [] if isinstance(w, str)}
    모은 = []
    for 꼴, 수 in 꼴들:
        for m in re.finditer(꼴, s):
            if "그대로" in m.group(m.lastindex) and not (수 and re.fullmatch(r"\s*그대로\s*", m.group(m.lastindex))):
                continue                                # 판정 15회차 O14-1. 「0 을 그대로 둔다」 는 값을 말한 결정이다
            if 수 and 분류행:
                continue                                # 판정 15회차 K15-2. 분류를 묻는 행에서 숫자 · 「n% 수준」 은 분류 결정이 아니다
            if 수 is None:
                앞 = re.findall(r"[가-힣A-Za-z0-9]+", s[:m.start()])
                if not 앞 or 앞[-1] in 지시 or not re.search(r"[가-힣A-Za-z0-9]$", s[:m.start()].rstrip() or " "):
                    continue
            if 수 and re.search(r"(?:[AR]-|M-\d+-|근거\.|1[23]번\s*)$", s[:m.start()]):
                continue                                # 가정 번호 · 13번 n 은 값이 아니다(「13번 53 으로 둔다」)
            if 수 is False and x is not None and not 분류줄:
                # 판정 14회차 H14-2. 분류를 묻지 않는 줄(숫자 손잡이)의 분류 이름. 판정 15회차: 사이 낱말이 분류 이름이면 그것이 결정한 이름이다
                # (「경계 변동 비영업자산으로 본다」 의 「비영업자산」)
                구 = s[m.start(1):m.start(m.lastindex)]
                뒤이름 = [w for w in 분류 if w in 구[len(m.group(1)):]]
                if any(w not in 줄글0 for w in ([m.group(1)] if m.group(1) in 분류 else []) + 뒤이름):
                    continue
            if 수 and (수모음 or 수가림):
                if 수모음:
                    n = re.match(r"\s*(-?\s*\d[\d,]*(?:\.\d+)?)\s*(조|억|백만원|만원|원|%p|%|bp|배)?", m.group(0))
                    범위 = re.search(r"[~∼]\s*$", s[:m.start()]) or re.match(r"\s*-?\d[\d,.]*\s*(?:조|억|백만원|만원|원|%p|%|bp|배)?\s*[~∼]", s[m.start():])
                    if n and not 범위 and (n.group(1), n.group(2) or "") not in 모은:
                        모은.append((n.group(1), n.group(2) or ""))
                continue
            if 수모음:
                continue
            return True
    return 모은 if 수모음 else False


def _행기본분류(x):
    """판정 14회차 J14-1 · K14-2. 원천 물음 행(x)의 지금 기본 분류 이름들: 원천 조립 물음의 기본, 스위치가 지금 값에서 거는 분류, 가정 소비처에 적은 분류."""
    r = _원천행(x)
    if not r:
        return set()
    return {v for v in (r.get("기본"), (r.get("스위치") or (None, None, None))[2], r.get("적은")) if v}


def _원천행(x):
    if not x or x.get("출처") != "원천 조립" or x.get("종류") != "원천 물음" or x.get("번호") is None:
        return None
    return (_사유재료.get("행기본") or {}).get("%s" % x["번호"])


def _양자택일(s, 설):
    """판정 14회차 H14-1. 「이자부부채 또는 운전자본으로 둔다」 처럼 둘 가운데 하나를 고르지 않은 꼴이면 그 구절, 아니면 None.
    그 구절을 뺀 나머지에 결정 꼴이 있으면(하나를 따로 골라 적음) None."""
    이름 = sorted((w for w in 설.get("결정이름") or [] if isinstance(w, str) and w), key=len, reverse=True)
    if not 이름:
        return None
    이 = "|".join(re.escape(w) for w in 이름)
    for 꼴 in 설.get("양자택일꼴") or []:
        if not (isinstance(꼴, str) and 꼴):
            continue
        try:
            m = re.search(꼴.replace("{이름}", "(?:%s)" % 이), s)
        except re.error:
            continue
        if m and not _결정꼴(s[:m.start()] + " . " + s[m.end():], 설):   # 판정 15회차 K15-3. 뺀 자리를 끊어 앞 숫자 머리와 뒤 조사가 붙지 않게
            return m.group(0).strip()
    return None


def _행분류사유(s, 설, x):
    """판정 14회차 J14-1 · K14-2. 원천 물음 행(소비처)에 맞춘 거절 까닭, 아니면 None.
    (1) 스위치에 걸린 줄: 엔진은 이 줄의 분류를 읽지 않는다. 사유가 적은 분류(`스위치분류어`, 「…로 · …에」 앞)가 스위치 지금 값이 거는 분류와 다르고
    사유가 지금과 다른 스위치 값을 말하지 않으면 닫지 않는다(소비처 경로의 「적은 분류가 엔진에 닿지 않는다」 와 같은 판단).
    (2) 기본 분류가 없는 행(원천 기본 · 스위치 · 가정 소비처 모두 빔): 분류 이름 없이 `유지꼴` 만 쓴 사유는 결정이 아니다."""
    r = _원천행(x)
    if not r or 설.get("행분류검사") is False:
        return None
    분류 = sorted((w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w), key=len, reverse=True)
    if not 분류:
        return None
    이 = "|".join(re.escape(w) for w in 분류)
    적은 = []
    for m in re.finditer(r"(%s)" % 이, s):
        if re.match(r"\s*(?:\([^)]*\)\s*)?(?:으로|로|에)(?![가-힣])|\s*(?:\([^)]*\)\s*)?(?:으로|로|에)\s", s[m.end():]):
            적은.append(m.group(1))
    if not 적은:
        적은 = re.findall(r"(%s)" % 이, s)
    남 = re.sub(이, " ", s)
    스 = r.get("스위치")
    if 스:
        칸, 지금, 분, 값들 = 스
        # 판정 15회차 D15-1. 스위치 값은 스위치 이름이나 「스위치」 낱말이 든 문장에서 결정 말과 함께 쓴 값만 읽는다(그냥 「제외」 낱말은 값이 아니다)
        말값 = {v for v, 부 in _스위치값읽기(s, 칸, 값들, 설) if 부 == "+"}
        if 말값 - {지금}:
            return None                                 # 스위치를 다른 값으로 바꾼다고 적었다
        다른 = sorted({w for w in 적은 if w != 분})
        if 다른:
            return ("이 줄은 스위치 「%s」 에 걸려 엔진이 분류를 읽지 않습니다(지금 「%s」, %s). 사유에 적은 분류 「%s」 는 엔진에 닿지 않습니다. "
                    "스위치 값(%s)을 무엇으로 두는지와 그 까닭을 적거나, 지금 값이 거는 분류를 그대로 둔다고 적습니다(판단값 `넘긴몫사유.스위치분류어`)"
                    % (칸, 지금, ("엔진이 「%s」 쪽으로 읽음" % 분) if 분 else "어디에도 안 닿음", " · ".join(다른),
                       " · ".join("「%s」" % v for v in 값들)))
        return None
    if not (r.get("기본") or r.get("적은")) and not 적은 and _꼴있음(s, 설.get("유지꼴")):
        return ("이 행은 기본 분류가 없고 가정 `소비처` 도 비어 있어 「유지 · 그대로」 가 가리키는 분류가 없습니다(판단값 `넘긴몫사유.유지꼴`). "
                "분류 이름을 적습니다(예: 「운전자본으로 둔다」 · 「명시적 제외로 둔다」)")
    return None



def 결정대조설정():
    """판정 15회차. 판단값 `넘긴몫결정대조`(자체검사문턱.json). 없으면 빈 사전(견주지 않는다)."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫결정대조") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def _결정읽기(s, 이름표, 설, 대):
    """판정 15회차 D15-1 · O15-1. 사유 s 에서 이름(이름표 {쓴 꼴: 읽을 이름})마다 결정을 읽는다. 돌려주는 것 [(이름, "+" 또는 "-", 구절)].
    이름 뒤(괄호 하나까지) 조사(으로 · 로 · 에서 · 에 · 을 · 를 · 은 · 는, 없어도 됨) 다음 판단값 `창` 자 안에서 다음 이름 · 문장 끝 앞의 결정 말
    (`넘긴몫사유.결정말` + `덧결정말`)을 찾는다. 「…이 아니」(`아님꼴`), 결정 말 둘레의 부정(`부정꼴`, 「두지 않는다」), 「…에서 · …을 · 조사 없음」 뒤 뺌 말(`뺌말`)은
    「-」(그 이름으로 두지 않는다)다. 「…이면」(`조건꼴`), 「볼지 · 둘지」(`물음꼴`)는 결정이 아니다. 결정 말은 까닭 꼴(`넘긴몫사유.까닭꼴`, 「있어」 · 「이라」) 앞까지만 찾는다
    (「운전자본에 이미 들어 있어 따로 넣지 않는다」 의 「넣지 않는다」 는 운전자본의 결정이 아니다)."""
    if not 이름표:
        return []
    창 = _설정수(대, "창", 14)
    말 = sorted({w for w in list(설.get("결정말") or []) + list(대.get("덧결정말") or []) if isinstance(w, str) and w}, key=len, reverse=True)
    뺌 = {w for w in 대.get("뺌말") or [] if isinstance(w, str) and w}
    부정 = [w for w in 대.get("부정꼴") or [] if isinstance(w, str) and w]
    끊 = [w for w in 설.get("까닭꼴") or [] if isinstance(w, str) and w]
    이꼴 = "|".join(re.escape(w) for w in sorted(이름표, key=len, reverse=True))
    ms = list(re.finditer(이꼴, s))
    낸 = []
    for i, m in enumerate(ms):
        이 = 이름표[m.group(0)]
        끝 = ms[i + 1].start() if i + 1 < len(ms) else len(s)
        뒤 = s[m.end():끝]
        e = re.search(r"[.;!?\n]", 뒤)
        뒤 = 뒤[:e.start()] if e else 뒤
        구 = (m.group(0) + 뒤).strip()[:40]
        if 대.get("아님꼴") and _꼴있음(뒤, [대["아님꼴"]]):
            낸.append((이, "-", 구))
            continue
        if (대.get("이미꼴") and _꼴있음(뒤, [대["이미꼴"]])) or (대.get("이미앞꼴") and _꼴있음(s[max(0, m.start() - 6):m.start()], [대["이미앞꼴"]])
                                                          and _꼴있음(뒤, [대.get("이미뒤꼴") or "(?!x)x"])):
            낸.append((이, "+", 구))                    # 「운전자본에 이미 들어 있어」 는 지금 그 분류에 있다는 말이다
            continue
        if 대.get("조건꼴") and _꼴있음(뒤, [대["조건꼴"]]):
            continue
        p = re.match(r"\s*[」』\"']?\s*(?:\([^)]*\)\s*)?(으로|로|에서|에|을|를|은|는)?", 뒤)
        조 = p.group(1) or ""
        창0 = 뒤[p.end():p.end() + 창 + 6]
        창1 = 창0[:창]
        c = re.search(r",", 창1)
        창1 = 창1[:c.start()] if c else 창1
        for 꼴 in 끊:
            try:
                c = re.search(꼴, 창1)
            except re.error:
                continue
            if c:
                창1 = 창1[:c.start()]
        위 = None
        for w in 말:
            j = 창1.find(w)
            if j >= 0 and (위 is None or j < 위[0]):
                위 = (j, w)
        음 = None
        for 꼴 in 부정:
            try:
                c = re.search(꼴, 창0)
            except re.error:
                continue
            if c and (음 is None or c.start() < 음[0]):
                음 = (c.start(), c.end())
        if 음 is not None:                              # 부정 앞에서 까닭 꼴로 끊긴 절(「…에 이미 들어 있어 넣지 않는다」)의 부정은 이 이름 몫이 아니다
            for 꼴 in 끊:
                try:
                    c = re.search(꼴, 창0)
                except re.error:
                    continue
                if c and c.end() <= 음[0]:
                    음 = None
                    break
        뺌쪽 = 조 in ("에서", "을", "를", "은", "는", "")        # 「…에서 빼 · …을 바꾼」 은 그 이름에서 떼는 말이다
        if 음 is not None and (위 is None or 음[0] <= 위[0] + len(위[1]) + 4):
            뺌말 = 위 is not None and any(위[1].startswith(w) or w.startswith(위[1]) for w in 뺌)
            if 위 is None:                              # 결정 말 없이 부정 꼴만: 앞 동사가 뺌 말이면 「빼지 않는다」 = 둔다
                앞 = 창0[:음[1]]
                뺌말 = any(w in 앞 for w in 뺌)
            낸.append((이, "+" if (뺌말 and 뺌쪽) else "-", 구))
            continue
        if 위 is None:
            continue
        if 대.get("물음꼴") and re.search(대["물음꼴"], 창1[:위[0] + len(위[1]) + 2]):
            continue
        뺌말 = any(위[1].startswith(w) or w.startswith(위[1]) for w in 뺌)
        낸.append((이, "-" if (뺌말 and 뺌쪽) else "+", 구))
    return 낸


def _스위치값읽기(s, 칸, 값들, 설, 대=None):
    """판정 15회차 D15-1 · J15-1. 스위치 값 결정 [(값, "+" 또는 "-")]. 스위치 이름(가정 칸 이름)이나 판단값 `스위치말`(「스위치」)이 든 문장에서만 읽는다.
    문장에서 칸 이름과 분류 이름(`넘긴몫사유.스위치분류어`, 「명시적 제외」 의 「제외」)을 걷은 뒤 값(「포함」 · 「제외」)마다 `_결정읽기` 로 읽는다."""
    대 = 대 if 대 is not None else 결정대조설정()
    말 = [w for w in 대.get("스위치말") or [] if isinstance(w, str) and w]
    값들 = [v for v in 값들 or [] if isinstance(v, str) and v]
    if not (값들 and (말 or 칸)):
        return []
    분류 = sorted((w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w), key=len, reverse=True)
    낸 = []
    for 문 in re.split(r"[.;!?\n]", s):
        if not ((칸 and 칸 in 문) or any(w in 문 for w in 말)):
            continue
        if 칸:
            문 = 문.replace(칸, " ")
        for w in 분류:
            문 = 문.replace(w, " ")
        for 이, 부, _구 in _결정읽기(문, {v: v for v in 값들}, 설, 대):
            낸.append((이, 부))
    return 낸


def _결정대조(s, 설, x):
    """판정 15회차 D15-1 · J15-1. 사유가 말한 결정을 그 원천 물음 행(미결)의 지금 가정 상태와 견준다. 다르면 거절 글, 같거나 결정을 못 읽으면 None.
    스위치에 걸린 줄: (1) 가정 소비처에 스위치가 거는 분류와 다른 분류를 적었으면 어떤 사유로도 닫지 않는다(엔진이 그 분류를 읽지 않는다).
    (2) 사유가 읽은 스위치 값(`_스위치값읽기`)이 가정 스위치 값과 다르거나, 사유가 지금 값을 부정하면 닫지 않는다.
    판정 15회차 O15-1 · K15-1 · O15-3. 일반 행: 사유가 말한 분류(`_결정읽기`, 「+」)가 지금 분류(가정 소비처, 없으면 원천 기본)와 다르거나,
    지금 분류를 부정하면(「운전자본으로 두지 않는다」) 닫지 않는다. 지금 분류가 없는데(가정 빔 · 기본 없음) 분류를 말하면 어긋남이다(가정에 적어야 엔진이 읽는다)."""
    대 = 결정대조설정()
    if 대.get("검사") is False or not 대:
        return None
    if (x or {}).get("상태") not in (None, "미결"):
        return None
    r = _원천행(x)
    번 = (x or {}).get("번호")
    분류어 = tuple(w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w)
    if not r:
        # 판정 15회차. 원천 물음이 아닌 줄(검토 의견 · 경보)은 뿌리의 13번 행이 하나이고 가정 소비처에 분류를 적었을 때만 견준다(기본 모름이면 견주지 않음)
        행 = [("%s" % t)[4:] for t in (x or {}).get("뿌리") or [] if re.match(r"^13번 \d+$", "%s" % t)]
        적 = (_사유재료.get("소비처") or {}).get(행[0]) if len(행) == 1 else None
        if not (isinstance(적, str) and 적.startswith(분류어 or ("\0",))):
            return None
        적 = next(w for w in sorted(분류어, key=len, reverse=True) if 적.startswith(w))
        결 = _결정읽기(s, _분류이름표(설, 대), 설, 대)
        다른 = [이 for 이, 부, _구 in 결 if 부 == "+" and 이 != 적]
        if 다른:
            return ("사유는 13번 %s %s 「%s」, 가정은 「%s」(%s). %s 「%s」 %s 고치고 다시 돌리거나 사유를 고친다"
                    % (행[0], _을를수(행[0]), 다른[0], 적, _칸말(행[0]), _칸말(행[0], " " + _을를수(행[0]), "을"), 다른[0], _으로끝(다른[0])))
        if any(부 == "-" and 이 == 적 for 이, 부, _구 in 결):
            return "사유는 13번 %s %s 「%s」 %s 두지 않는다, 가정은 「%s」(%s). %s" % (행[0], _을를수(행[0]), 적, _으로끝(적), 적, _칸말(행[0]), "가정을 고치고 다시 돌리거나 사유를 고친다")
        return None
    b = r.get("보정")
    if b and b["후"] == 0 and 대.get("금액꼴"):
        # 판정 15회차 N4. 보정 뒤 잔액 0 인 행에 금액을 다루는 결정(「250억은 브리지에 더한다」)은 가정(이 행 0)과 어긋난다
        금 = re.search(대["금액꼴"], s)
        말 = [w for w in list(설.get("결정말") or []) + list(설.get("처리말") or []) + list(대.get("덧결정말") or []) if isinstance(w, str) and w]
        if 금 and any(w in s for w in 말) and not re.fullmatch(r"0[\s,.]*(?:조|억|백만원|만원|원)", 금.group(0).strip()):
            return ("사유는 금액 「%s」 을 이 행에서 다루나 가정(원천 보정 뒤)은 13번 %s 기준일 잔액 0. 보정: %s. 금액이 옮겨 간 행에서 정하고 이 줄은 잔액 0 에 맞게 "
                    "사유를 고친다" % (금.group(0).strip(), 번, _말자르기(b["까닭"], 60) if b.get("까닭") else "까닭 없음"))
    적 = r.get("적은") if (r.get("적은") and ("%s" % r["적은"]).startswith(분류어 or ("\0",))) else None
    if 적:                                              # 「명시적 제외: 까닭」 은 분류 「명시적 제외」 다
        적 = next(w for w in sorted(분류어, key=len, reverse=True) if 적.startswith(w))
    스 = r.get("스위치")
    끝말 = "가정을 고치고 다시 돌리거나 사유를 고친다"
    if not 스:
        # 판정 15회차 O15-1 · K15-1 · O15-3. 일반 행: 지금 분류는 가정 소비처(분류 낱말), 없으면 원천 기본 분류
        기 = ("%s" % r["기본"]).strip() if r.get("기본") else None
        지금분 = 적 or 기
        상태글 = ("「%s」(%s)" % (적, _칸말(번))) if 적 else (("「%s」(원천 기본 분류, %s)" % (기, _빔글(번))) if 기
                                                       else "비어 있음(%s, 기본 분류 없음. 엔진이 이 행을 읽지 않음)" % _빔글(번))
        결 = _결정읽기(s, _분류이름표(설, 대), 설, 대)
        다른 = [이 for 이, 부, _구 in 결 if 부 == "+" and 이 != 지금분]
        # 행 일부 몫을 묻는 물음(구획 자동 배치 · 공급자금융 몫 · 합쳐진 줄, 판단값 `몫꼴`)은 소비처가 행 전체에 걸려 「가정을 X 로」 만 적으면 행째 옮긴다
        몫 = any(isinstance(w, str) and w and w in ("%s" % (x.get("글") or "")) for w in 대.get("몫꼴") or [])
        if 다른 and 몫 and 지금분:
            return ("사유는 「%s」, 가정은 %s. 이 물음은 행 일부 몫을 묻고 %s 행 전체에 걸린다. 행 전체를 「%s」 %s 고칠지, "
                    "그 몫만 원천 보정으로 다른 행에 나눌지 정해 가정을 고치고 다시 돌리거나 사유를 고친다" % (다른[0], 상태글, _칸말(번, " 는", "은"), 다른[0], _으로끝(다른[0])))
        if 다른:
            return ("사유는 「%s」, 가정은 %s. %s 「%s」 %s 고치고 다시 돌리거나 사유를 고친다"
                    % (다른[0], 상태글, _칸말(번, " " + _을를수(번), "을"), 다른[0], _으로끝(다른[0])))
        if 지금분 and any(부 == "-" and 이 == 지금분 for 이, 부, _구 in 결):
            구 = next(구 for 이, 부, 구 in 결 if 부 == "-" and 이 == 지금분)
            return ("사유는 「%s」 %s 두지 않는다(「%s」), 가정은 %s. %s 사유가 말한 분류로 고치고 다시 돌리거나 사유를 고친다"
                    % (지금분, _으로끝(지금분), 구, 상태글, _칸말(번, " " + _을를수(번), "을")))
        return None
    칸, 지금, 분, 값들 = 스
    if 적 and 적 != 분:
        return ("이 줄은 스위치 「%s」 에 걸려 엔진이 %s 분류(「%s」)를 읽지 않습니다(지금 스위치 「%s」, %s). 사유로는 닫지 않습니다. "
                "%s 지우거나 스위치가 거는 분류로 고치거나, 스위치 값을 바꾸고 다시 돌린다"
                % (칸, _칸말(번, " 의", "의"), 적, 지금, ("엔진이 「%s」 쪽으로 읽음" % 분) if 분 else "어디에도 안 닿음", _칸말(번, " 를", "을")))
    값결 = _스위치값읽기(s, 칸, 값들, 설, 대)
    다른 = [v for v, 부 in 값결 if 부 == "+" and v != 지금]
    if 다른:
        return ("사유는 스위치 「%s」 「%s」, 가정은 「%s」. 가정 `스위치.%s` 값을 「%s」 %s 고치고 다시 돌리거나 사유를 고친다"
                % (칸, 다른[0], 지금, 칸, 다른[0], _으로끝(다른[0])))
    if any(부 == "-" and v == 지금 for v, 부 in 값결):
        return ("사유는 스위치 「%s」%s 「%s」 %s 두지 않는다, 가정은 「%s」. %s" % (칸, _조사(칸, "을", "를"), 지금, _으로끝(지금), 지금, 끝말))
    if 분 and any(부 == "-" and 이 == 분 for 이, 부, _구 in _결정읽기(s, _분류이름표(설, 대), 설, 대)):
        return ("사유는 「%s」 %s 두지 않는다, 가정은 스위치 「%s」 「%s」 라 엔진이 「%s」 쪽으로 읽음. 스위치 값을 고치고 다시 돌리거나 사유를 고친다"
                % (분, _으로끝(분), 칸, 지금, 분))
    return None


def _분류이름표(설, 대):
    """판정 15회차. 사유에서 분류로 읽을 이름 {쓴 꼴: 가정 분류}: `넘긴몫사유.스위치분류어` 와 판단값 `넘긴몫결정대조.별칭`."""
    표 = {w: w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w}
    별 = 대.get("별칭") if isinstance(대.get("별칭"), dict) else {}
    표.update({k: v for k, v in 별.items() if isinstance(k, str) and k and isinstance(v, str) and v in 표})
    return 표


def 닫음까닭(사유, 설, x, 확인=None, 장부=False):
    """판정 15회차. 사유 v 로 줄 x 를 닫지 않는 까닭(내용 없음 · 결정이 가정과 다름) 또는 None. 스위치 줄에 다른 분류를 가정에 적은 경우(어떤 사유로도 못 닫음)를 먼저 본다.
    판정 16회차(고침 30회). 분류 · 스위치를 묻는 줄은 확인 꼴(`_확인꼴까닭`)만 닫는다. 숫자 손잡이 줄은 숫자 결정을 가정 값과 견준다(`_수결정까닭`, K16-2).
    확인 꼴이어도 기존 내용 요구(까닭 · 사실)는 그대로 잰다.
    고침 31회(판정 17회차 B1 · B2 · B3). 구조 줄(`_구조대상`: 분류 · 스위치 · 가정 키 숫자 · 원가 줄 대응)은 확인 값(`확인`)이 지금 가정 값과 같고
    까닭 글이 빈말 · 미루기가 아닐 때만 닫는다(`확인닫음까닭`). 그 밖의 줄은 종전 길이되 숫자 결정은 결정으로 세지 않는다(수가림)."""
    구, _경, 갈 = 확인닫음까닭(사유, 설, x, 확인, 장부)
    if 갈 is True or 갈 == "못세움" or 구:              # 고침 32회. 못세움 줄도 구조 줄처럼 확인(그대로)으로만 닫는다
        return 구
    # 구조 줄이 아닌 줄: 분류 결정 대조 대상이 아니고(`_확인대상` 밖) 숫자 결정도 결정으로 세지 않는다. 까닭 · 사실 길만 본다
    return 사유빈약(사유, 설, x, 수가림=True) if 사유검사할줄(x, 설) else None


def _붙임(글):
    return re.sub(r"\s+", "", "%s" % (글 or ""))


def _확인이름표(설, 대):
    """확인 꼴이 읽는 분류 이름 {띄어쓰기 뺀 쓴 꼴: {가정 분류 …}}. `넘긴몫사유.스위치분류어` 와 판단값 `넘긴몫결정대조.별칭`(값이 목록이면 그 가운데 하나)."""
    분류 = [w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w]
    표 = {_붙임(w): {w} for w in 분류}
    for k, v in (대.get("별칭") or {}).items() if isinstance(대.get("별칭"), dict) else []:
        vs = [v] if isinstance(v, str) else (v if isinstance(v, list) else [])
        vs = {w for w in vs if isinstance(w, str) and w in 분류}
        if isinstance(k, str) and _붙임(k) and vs:
            표.setdefault(_붙임(k), set()).update(vs)
    return 표


def _확인대상(설, x, s=None):
    """분류 · 스위치를 묻는 줄(원천 물음 소비처 행, 스위치 줄, 결정 대조 대상 줄, 공급자금융 줄)이면 {"행": [(번호, 지금 분류 또는 None, 출처 글)],
    "스위치": (칸, 지금 값, 값들) 또는 None}, 아니면 None. 원천 물음 줄은 미결이거나 소비처로 닫힌 줄(S16-3), 그 밖은 미결 줄만."""
    분류어 = tuple(sorted((w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w), key=len, reverse=True))
    if not 분류어 or not x:
        return None

    def 적은(n):
        v = (_사유재료.get("소비처") or {}).get("%s" % n)
        return next((w for w in 분류어 if isinstance(v, str) and v.startswith(w)), None)
    r = _원천행(x)
    if r:
        if x.get("상태") not in (None, "미결") and not ("%s" % (x.get("닫힘까닭") or "")).startswith("소비처"):
            return None
        번 = "%s" % x["번호"]
        적 = 적은(번)
        스 = r.get("스위치")
        if 스:
            짝 = ((결정대조설정().get("스위치짝분류") or {}).get(스[0]) or {}) if isinstance(결정대조설정().get("스위치짝분류"), dict) else {}
            짝 = [w for w in (짝.get(스[1]) or []) if isinstance(w, str) and w in 분류어] if isinstance(짝, dict) else []
            return {"행": [(번, 스[2], "스위치 「%s」 「%s」 가 거는 분류" % (스[0], 스[1]))], "스위치": (스[0], 스[1], 스[3]), "짝": 짝}
        기 = ("%s" % r["기본"]).strip() if r.get("기본") else None
        return {"행": [(번, 적 or 기, _칸말(번) if 적 else "원천 기본 분류, %s" % _빔글(번))], "스위치": None}
    if x.get("상태") not in (None, "미결"):
        return None
    행 = list(dict.fromkeys(("%s" % t)[4:] for t in x.get("뿌리") or [] if re.match(r"^13번 \d+$", "%s" % t)))
    def 지금값(n):
        적 = 적은(n)
        if 적:
            return 적, _칸말(n)
        기 = ((_사유재료.get("행기본") or {}).get(n) or {}).get("기본")
        if 기:
            return 기, "원천 기본 분류, %s" % _빔글(n)
        엔 = _엔진기본분류(n)
        return 엔, ("엔진 고정 줄 기본, %s" % _빔글(n)) if 엔 else _빔글(n)

    if "공급자금융" in "%s" % (x.get("글") or "") and not 행 and not x.get("뿌리") and x.get("종류") == "원천 물음":
        # 고침 33회(판정 19회차 한섬 N19-3). 뿌리 없는 원천 물음 줄(투자능력 공급자금융)은 묶기가 가리키는 줄(자체검사 ㉟)이 있을 때만
        # 그 글의 13번 행을 뿌리로 받는다(`_짝물음뿌리`). 자체검사를 빼고 모으는 관문 셈에서도 장부와 같은 행을 읽게 그 글에서 직접 읽는다
        행 = ["%d" % n for n in 옛주의행(x.get("글"), 옛주의설정())]
    if "공급자금융" in "%s" % (x.get("글") or "") and 행 and len(행) <= 2:
        # 판정 16회차 H16-3. 뿌리 둘인 공급자금융 줄은 두 행 지금 값 모두와 견준다
        return {"행": [(n,) + 지금값(n) for n in 행], "스위치": None}
    # 결정 대조 대상 줄: 뿌리가 13번 행 하나뿐이고(가정 번호 · 손잡이 뿌리가 없음) 가정 소비처에 분류를 적은 줄
    if len(행) == 1 and len(x.get("뿌리") or []) == 1 and 적은(행[0]):
        return {"행": [(행[0], 적은(행[0]), _칸말(행[0]))], "스위치": None}
    # 고침 32회(판정 18회차 E-묶임 · 제일기획 N18-2 · 코웨이 N2). 줄 종류는 줄 자신(출처 · 뿌리 · 줄 글)으로 정한다. 사유 글이 분류 이름이나
    # 「13번 n」 을 적어도 줄 종류를 바꾸지 않는다(숫자 줄 근거.190 의 까닭에 「13번 43 … 운전자본」 을 쓰면 분류 줄로 바뀌어 숫자를 견주지 않던 틈).
    # 뿌리가 13번 행뿐인 줄은 출처를 가리지 않고 그 행들의 분류에 묶는다(가정 번호 뿌리가 있으면 숫자 줄). 분류를 묻는 출처
    # (판단값 `넘긴몫묶임.분류출처`)인데 뿌리에 13번 행이 없으면 결정 칸을 못 세운 줄로 둔다(㉑ 줄 R-22 를 「13번 43 … 이자부부채」 글로 닫던 틈)
    묶 = 묶임설정()
    분출 = any(isinstance(w, str) and w and ("%s" % (x.get("출처") or "")).startswith(w) for w in 묶.get("분류출처") or [])
    if not 행 and 분출 and not x.get("뿌리"):
        return {"행": [], "스위치": None, "못세움": "분류를 묻는 줄인데 뿌리에 13번 행이 없어 어느 행 분류인지 못 세움", "칸": ["소비처.<행 번호>"]}
    if 행 and len(행) == len(x.get("뿌리") or []):
        상한 = 묶.get("분류행상한") if isinstance(묶.get("분류행상한"), int) and not isinstance(묶.get("분류행상한"), bool) else 12
        낸 = [(n,) + 지금값(n) for n in 행]
        모름 = [n for n, v, _w in 낸 if not v and not _엔진분류자유(n)]
        if not 분출 and (모름 or len(행) > 상한):
            return None                                  # 분류를 묻는 출처가 아닌 줄은 분류를 아는 13번 행에만 묶는다(동인원천 538 같은 모형 행은 그대로)
        if len(행) > 상한:
            return {"행": [], "스위치": None, "못세움": "분류를 묻는 13번 행이 %d개로 판단값 `넘긴몫묶임.분류행상한` %d 을 넘음" % (len(행), 상한),
                    "칸": ["소비처.%s" % n for n in 행]}
        if 모름:
            return {"행": [], "스위치": None, "못세움": "13번 %s 의 지금 분류를 이 자리에서 모름(엔진이 모형으로 굴리는 행)" % " · ".join(모름),
                    "칸": ["소비처.%s" % n for n in 행]}
        return {"행": 낸, "스위치": None}
    return None


def _엔진기본분류(n):
    """13번 행 n 의 가정 `소비처` 가 비었을 때 엔진이 읽는 기본 분류(엔진/noa.py 의 `분류고정` 갈래, 9번이 읽는 `구번고정` 줄은 운전자본). 모르면 None."""
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        n = int(n)
    except Exception:                                       # noqa: BLE001
        return None
    for G, 지도 in (getattr(noa, "분류고정", None) or {}).items():
        if n in 지도:
            return G
    return "운전자본" if n in (getattr(noa, "구번고정", None) or ()) else None


def _엔진분류자유(n):
    """13번 행 n 이 엔진이 분류로만 갈래를 정하는 줄(엔진/noa.py `분류자유` · 이연 26 · 49)인가. 가정이 비면 어디에도 안 닿는다."""
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        return int(n) in tuple(getattr(noa, "분류자유", ())) + tuple(getattr(noa, "이연줄", ()))
    except Exception:                                       # noqa: BLE001
        return False


def _행이름들(x, 행, 설=None):
    """사유에서 걷을 이 줄의 계정 · 행 이름(띄어쓰기 뺌). 「당기손익-공정가치측정금융부채」 의 「금융부채」 를 분류 별칭으로 읽지 않게."""
    낸 = set()
    for n in 행:
        낸 |= {_붙임(w) for w in (_사유재료.get("행") or {}).get("%s" % n) or [] if len(_붙임(w)) >= 2}
    for m in re.finditer(r"13번 \d+ ([^:(]+?)(?:\([^)]*\))?:", "%s" % (x.get("글") or "")):
        if len(_붙임(m.group(1))) >= 2:
            낸.add(_붙임(m.group(1)))
    # 줄 글의 합성 계정 이름(분류 이름 · 별칭이 낱말 머리가 아닌 자리에 든 낱말, 「공정가치측정금융부채」)도 그 이름까지 걷는다
    이름표 = _확인이름표(설 if 설 is not None else 정렬설정()[1], 결정대조설정())
    for w in re.findall(r"[가-힣A-Za-z0-9][가-힣A-Za-z0-9\-]+", "%s" % (x.get("글") or "")):
        if any(w.startswith(b) for b in 이름표):
            continue                                    # 「비영업자산」 은 분류 이름 그 자체다
        for a in 이름표:
            i = w.find(a)
            if i >= 2:
                낸.add(w[:i + len(a)])
    return sorted(낸, key=len, reverse=True)


def _부정까닭밖(s, 대, 설, 이름꼴):
    """판단값 `넘긴몫결정대조.부정표지`(않 · 아니 · 틀렸 · 맞지 않 · 말고 · 반대 · 끈다 · 뺀다 · 빼서 · 넣지 따위) 가운데 결정을 뒤집거나 평가하는 첫 자리의 표지, 없으면 None.
    (1) `평가표지`(틀렸 · 맞지 않 · 말고 · 반대 · 잘못)는 늘 센다. (2) `허용부정꼴`(「바꾸지 않는다」 · 「빼지 않는다」 · 「따로 더하지 않는다」, 뒤에 「…을 이유가 없다」
    같은 겹부정이 없을 때)은 지금 값을 그대로 둔다는 말이라 세지 않는다. (3) 「않 · 아니 · 못」 은 앞 동사가 `결정동사`(두 · 보 · 넣 따위)이거나
    그 절에서 표지 앞에 분류 이름 · 스위치 값 · `부정지시말`(그렇게 · 그리 따위)이 있을 때만 센다(「이자를 주지 않는 보증금」 은 사실 서술이다).
    `약한부정표지` 가운데 「아」 로 시작하는 꼴(아니 · 아닌 · 아님)은 동사를 보지 않는다. (4) 그 밖의 표지(끈다 · 뺀다 · 넣지 따위)는 센다. 절은 문장을 쉼표와 까닭 꼴(`넘긴몫사유.까닭꼴`) 끝에서 나눈다. 이름 · 별칭 안의 말(「계산에서 뺀다」)은 표지가 아니다."""
    표지 = sorted((_붙임(w) for w in 대.get("부정표지") or [] if isinstance(w, str) and _붙임(w)), key=len, reverse=True)
    if not 표지:
        return None
    평가 = {_붙임(w) for w in 대.get("평가표지") or [] if isinstance(w, str) and _붙임(w)}
    지시 = [_붙임(w) for w in 대.get("부정지시말") or [] if isinstance(w, str) and _붙임(w)]
    동사 = sorted((_붙임(w) for w in 대.get("결정동사") or [] if isinstance(w, str) and _붙임(w)), key=len, reverse=True)
    허용 = [w for w in 대.get("허용부정꼴") or [] if isinstance(w, str) and w]
    약 = {_붙임(w) for w in 대.get("약한부정표지") or ["않", "아니", "못"] if isinstance(w, str) and _붙임(w)}
    끊 = [w for w in 설.get("까닭꼴") or [] if isinstance(w, str) and w]
    for 문 in re.split(r"[.;!?\n]", s):
        조각 = []
        for 꼴 in 끊:
            try:
                조각 += [(m.start(), m.end()) for m in re.finditer(꼴, 문)]
            except re.error:
                continue
        자리, 절들 = 0, []
        for a, b in sorted(조각):
            if a < 자리:
                continue
            절들.append(문[자리:b])
            자리 = b
        절들.append(문[자리:])
        절들 = [c for 절 in 절들 for c in 절.split(",")]
        for 절 in 절들:
            t = re.sub(이름꼴, "▦", _붙임(절))              # 이름 · 별칭 안의 말은 표지가 아니다
            for 꼴 in 허용:
                try:
                    t = re.sub(꼴, "▧", t)
                except re.error:
                    continue
            for w in 표지:
                for m in re.finditer(re.escape(w), t):
                    if w in 평가:
                        return w
                    if w in 약:
                        앞 = t[:m.start()]
                        결정부정 = any(re.search(r"%s지$" % re.escape(v), 앞) for v in 동사) if not w.startswith("아") else False
                        # 이름 · 지시말이 표지 앞에 있을 때만(「이자부부채가 아니다」). 뒤에 있는 이름은 까닭 다음의 결정이다(「이자가 붙지 않아 운전자본으로 둔다」)
                        if 결정부정 or "▦" in 앞 or any(v in 앞 for v in 지시):
                            return w
                        continue
                    return w
    return None

def _확인꼴까닭(s, 설, x):
    """판정 16회차(고침 30회) 확인 꼴. 분류 · 스위치를 묻는 줄(`_확인대상`)은 사유에 지금 값(가정 소비처, 비면 원천 기본 분류. 스위치 줄은 스위치 지금 값이나
    그 값이 거는 분류)의 이름(별칭 포함, 띄어쓰기 무시)이 있고, 다른 분류 이름 · 다른 스위치 값 · 그 별칭, 부정 · 평가 표지가 없을 때만 닫는다.
    그 밖은 닫지 않고 「사유로 결정을 바꾸지 않는다」 를 남긴다. 가정 · 기본 모두 빈 행, 엔진이 소비처를 읽지 않는 행(`_엔진안읽는행`)은 사유로 닫지 않는다.
    스위치 값은 스위치 이름이나 `스위치말` 이 든 문장에서만 지금 값으로 센다(다른 값은 어디에 있든 막는다). 사유에 든 이 줄의 계정 이름은 걷고 읽는다.
    판단값 `넘긴몫결정대조.확인꼴`(거짓이면 보지 않음) · `별칭` · `부정표지` · `부정지시말` · `스위치말`."""
    대 = 결정대조설정()
    if not 대 or 대.get("확인꼴") is False:
        return None
    t0 = _확인대상(설, x, s)
    if not t0 or t0.get("못세움"):
        return None
    행 = t0["행"]
    스 = t0["스위치"]
    안읽 = sorted(n for n, _v, _w in 행 if n in (_사유재료.get("엔진안읽음") or set()))
    if 안읽:
        return ("13번 %s %s 엔진이 가정 소비처를 읽지 않는 행입니다. 사유로 닫지 않습니다. 원천 물음 줄 글의 길을 따릅니다" % (" · ".join(안읽), _은는수(안읽[-1])))
    빈 = [n for n, v, _w in 행 if not v and not 스]
    if 빈:
        return ("이 줄은 분류를 묻는데 13번 %s 는 %s습니다. 사유로 닫지 않습니다. %s 분류를 적고 다시 돌린다"
                % (" · ".join(빈), _빈말(빈), _빈칸들(빈)))
    지금글 = " · ".join("13번 %s 「%s」(%s)" % (n, v or "어디에도 안 닿음", w) for n, v, w in 행)
    if 스:
        지금글 = "스위치 「%s」 「%s」, %s" % (스[0], 스[1], 지금글)
    둘값 = ("「%s」" % 스[1]) if 스 else " · ".join("「%s」" % v for _n, v, _w in 행)
    틀 = ("이 줄은 분류 · 스위치를 묻습니다(지금 %s). 사유로 결정을 바꾸지 않는다. 바꾸려면 가정 칸을 고치고 다시 돌린다. 지금 값을 그대로 둘 때는 "
          "「%s 으로 둔다」 와 까닭을 적는다. 이 사유는 %s(판단값 `넘긴몫결정대조.별칭` · `부정표지`)")
    표 = _확인이름표(설, 대)
    지금 = {v for _n, v, _w in 행 if v} | set(t0.get("짝") or [])    # 짝: 스위치 지금 값이 함께 거는 분류(판단값 `스위치짝분류`)
    t = _붙임(s)
    for nm in _행이름들(x, [n for n, _v, _w in 행], 설):
        t = t.replace(nm, "·")
    if 스:
        t = t.replace(_붙임(스[0]), "·")
    이꼴 = "|".join(re.escape(w) for w in sorted(표, key=len, reverse=True)) or "(?!x)x"
    접들 = {w for w in 대.get("부정접두") or [] if isinstance(w, str) and len(w) == 1}
    접아님 = [_붙임(w) for w in 대.get("부정접두아님") or [] if isinstance(w, str) and _붙임(w)]
    말 = [(m.group(0), 표[m.group(0)], m.start() > 0 and t[m.start() - 1] in 접들 and not any(t[:m.start()].endswith(w) for w in 접아님))
         for m in re.finditer(이꼴, t)]
    가린 = re.sub(이꼴, "▦", t)
    다른 = [w for w, vs, 접 in 말 if not (vs & 지금) and not 접]     # 「무이자 부채」 는 「이자부채」 를 말한 것이 아니다(판단값 `부정접두`)
    if 다른:
        return 틀 % (지금글, 둘값, "다른 분류 「%s」%s 적었습니다" % ("」 · 「".join(dict.fromkeys(다른)), _조사(다른[-1], " 을", " 를")))
    값들 = [v for v in ((스[2] if 스 else None) or []) if isinstance(v, str) and v]
    if 스:
        남값 = [v for v in 값들 if v != 스[1] and _붙임(v) in 가린]
        if 남값:
            return 틀 % (지금글, 둘값, "다른 스위치 값 「%s」%s 적었습니다" % ("」 · 「".join(남값), _조사(남값[-1], " 을", " 를")))
    값꼴 = "|".join(re.escape(_붙임(v)) for v in 값들)
    부 = _부정까닭밖(s, 대, 설, ("%s|%s" % (이꼴, 값꼴)) if 값꼴 else 이꼴)
    접 = "".join(re.escape(w) for w in 대.get("부정접두") or [] if isinstance(w, str) and len(w) == 1)
    if not 부 and 접:
        # 「미포함」 · 「불포함」: 이름 바로 앞에 붙은 부정 접두(판단값 `부정접두`). 이름은 긴 것부터 먼저 가려 「비영업자산」 의 「비」 를 접두로 읽지 않는다.
        # 띄어 쓴 낱말 머리(「스위치는 불포함」)와, 띄어쓰기 뺀 글에서 앞이 한글이 아닌 자리(「리스부채포함 = 미포함」 · 스위치 이름 바로 뒤)를 본다
        모두 = sorted(set(표) | {_붙임(v) for v in 값들}, key=len, reverse=True)
        지금말 = {w for w in 표 if 표[w] & 지금} | ({_붙임(스[1])} if 스 else set())
        모두꼴 = "|".join(re.escape(w) for w in 모두)

        def 가림(u):                                   # 지금 값 이름은 ▦, 다른 이름은 ▤(다른 이름 앞 접두는 「무이자 부채」 처럼 그 이름을 말한 것이 아니다)
            return re.sub(모두꼴, lambda m: "▦" if m.group(0) in 지금말 else "▤", u)
        낱 = [가림(_붙임(w)) for w in re.split(r"[\s=:;,.()「」\[\]]+", s)] + [가림(t)]
        m = next((m for u in 낱[:-1] for m in [re.match(r"[%s]▦" % 접, u)] if m), None) or re.search(r"(?:^|[^가-힣▦])[%s]▦" % 접, 낱[-1])
        부 = ("%s(이름 앞 부정 접두)" % m.group(0).lstrip("·=").replace("▦", "…")) if m else None
    if 부:
        return 틀 % (지금글, 둘값, "부정 · 평가 표지 「%s」%s 있습니다(결정을 뒤집는 말인지 읽지 않습니다)" % (부, _조사(부, " 이", " 가")))
    있음 = {v for _w, vs, 접 in 말 for v in vs if len(vs) == 1 and not 접}
    if 스:
        스말 = [w for w in 대.get("스위치말") or [] if isinstance(w, str) and w]
        for 문 in re.split(r"[.;!?\n]", s):
            if _붙임(스[0]) in _붙임(문) or any(w in 문 for w in 스말):
                u = re.sub(이꼴, "▦", _붙임(문).replace(_붙임(스[0]), "·"))
                if _붙임(스[1]) in u:
                    return None
        if any(v in 있음 for _n, v, _w in 행 if v):
            return None
        return 틀 % (지금글, 둘값, "지금 값 이름(스위치 값은 스위치 이름이 든 문장에서)을 적지 않았습니다")
    못 = [n for n, v, _w in 행 if v not in 있음]
    if 못:
        return 틀 % (지금글, 둘값, "13번 %s 의 지금 값 이름을 적지 않았습니다" % " · ".join(못))
    return None


def _손잡이값들(x):
    """숫자 손잡이 줄(출처 「가정 근거 · 원천근거 · WACC근거」 와 번호, 뿌리에 가정 번호 A-n 하나, 또는 뿌리 「편입 n」 의 `관측.구조블록시작연도`)의
    가정 값 숫자들. 못 읽으면 None, 칸은 읽었는데 비었으면 빈 목록."""
    가 = _사유재료.get("가정") if isinstance(_사유재료.get("가정"), dict) else None
    if not 가 or not x:
        return None
    A = [("%s" % t)[2:] for t in x.get("뿌리") or [] if re.match(r"^A-\d+$", "%s" % t)]
    편 = [t for t in x.get("뿌리") or [] if re.match(r"^편입 \d+$", "%s" % t)]
    if 편 and not A and isinstance(가.get("관측"), dict) and "구조블록시작연도" in 가["관측"]:
        v = 가["관측"]["구조블록시작연도"]                      # 비었으면 끊지 않는 값(연도 결정과 다름)
        return [float(v)] if isinstance(v, (int, float)) and not isinstance(v, bool) else [0.0]
    v = None
    m = re.match(r"^가정 (근거|원천근거|WACC근거)$", "%s" % (x.get("출처") or ""))
    if m and x.get("번호") is not None:
        v = _칸값(가, m.group(1), "%s" % x["번호"])
    else:
        # 가정 번호 뿌리는 줄 글이 그 번호(「A-092」 · 「근거.92」)를 적었을 때만 그 줄의 손잡이로 본다(뿌리가 이웃 줄에서 온 경보는 다른 손잡이를 말한다)
        글 = "%s" % (x.get("글") or "")
        A = [a for a in dict.fromkeys(A) if re.search(r"(?<![\w-])(?:A-0*%d|근거\.0*%d)(?!\d)" % (int(a), int(a)), 글)]
        v = [_칸값(가, "근거", "%d" % int(a)) for a in A] if A else None
    수 = []

    def 훑(o):
        if isinstance(o, bool):
            return
        if isinstance(o, (int, float)):
            수.append(float(o))
        elif isinstance(o, dict):
            for w in o.values():
                훑(w)
        elif isinstance(o, list):
            for w in o:
                훑(w)
    훑(v)
    return 수 or None


def _수같음(글, 단위, 수들):
    """사유의 숫자 글이 가정 값 가운데 하나와 사유가 적은 자리로 반올림해 같은가. %는 분수 값 × 100 도 본다. 금액은 원 · 백만원 · 억 자를 바꿔 본다(단위 환산)."""
    a = _수단위(re.sub(r"^-\s*", "", 글))
    if not a:
        return None
    값, 자리 = a[0], a[1]
    배 = {"%": (1, 100), "%p": (1, 100), "bp": (1, 10000), "조": (1, 1e-12, 1e-6, 1e-4), "억": (1, 1e-8, 1e-2, 1e-4),
         "백만원": (1, 1e-6), "만원": (1, 1e-4, 100), "원": (1, 1e6)}.get(단위, (1,))
    for v in 수들:
        for k in 배:
            if abs(round(abs(v * k), 자리) - 값) < 1e-9:
                return True
    return False


def _수결정까닭(s, 설, x):
    """판정 16회차 K16-2. 숫자 손잡이 줄: 사유의 숫자 결정(「5% 로 둔다」, `_결정꼴` 의 값 꼴) 단위가 줄 글에도 있으면 가정 값과 견준다.
    숫자 결정 가운데 하나가 가정 값(사유가 적은 자리로 반올림)과 같으면 None. 다르면 거절 글.
    가정 값을 못 읽거나(칸 없음 · 빔) 값의 갈래가 단위와 맞지 않으면(비율 칸에 금액) 「가림:」 으로 시작하는 글을 돌려준다
    (숫자 결정은 결정으로 세지 않고 까닭 길만 본다). 연도(19xx · 20xx, 단위 없음)도 단위로 본다. 단위 없는 다른 숫자(「0 을 그대로」)는 견주지 않는다.
    판단값 `넘긴몫결정대조.수결정견줌`(거짓이면 보지 않음)."""
    if x is None or 설.get("내용요구") is False or 결정대조설정().get("수결정견줌") is False:
        return None
    # 손잡이 줄만 본다: 가정 근거 줄이거나 뿌리에 가정 번호 · 편입 · WACC · 손잡이가 있는 줄(검증 · 원천 조립 경보의 금액은 손잡이 값이 아니다)
    if not (re.match(r"^가정 (?:근거|원천근거|WACC근거)$", "%s" % (x.get("출처") or ""))
            or any(re.match(r"^(?:A-\d+|편입 \d+|WACC |손잡이 )", "%s" % t) for t in x.get("뿌리") or [])):
        return None
    결 = _결정꼴(s, 설, x, 수모음=True)
    if not 결:
        return None
    줄글 = "%s" % (x.get("글") or "")
    글수 = [(m.group(1), m.group(2) or "") for m in re.finditer(r"(?<![\w.,])(-?\d[\d,]*(?:\.\d+)?)\s*(조|억|백만원|만원|원|%p|%|bp|배)?", 줄글)]
    금액 = ("조", "억", "백만원", "만원", "원")
    수들, 읽음 = None, False
    어긋, 가림 = [], None
    for 글, 단위 in 결:
        연 = 단위 == "" and re.fullmatch(r"(?:19|20)\d\d", _붙임(글)) is not None
        if 단위 == "" and not 연:
            continue
        if 연:
            같단위 = re.search(r"(?<!\d)(?:19|20)\d\d(?!\d)", 줄글) is not None
        elif 단위 in 금액:                                  # 금액은 한 갈래로 본다(줄 글이 원 · 백만원으로 적어도 사유는 억으로 쓴다)
            같단위 = any(u in 금액 for _v, u in 글수)
        else:
            같단위 = any(u == 단위 for _v, u in 글수)
        if not 같단위:
            continue
        if not 읽음:
            수들, 읽음 = _손잡이값들(x), True
        갈래 = (연 and 수들 and any(1900 <= v <= 2100 for v in 수들)) or (단위 in 금액 and 수들 and any(abs(v) >= 1000 for v in 수들)) \
            or (not 연 and 단위 not in 금액 and 수들 and any(abs(v) <= 100 for v in 수들))
        if not 수들 or not 갈래:
            가림 = 가림 or ("가림: 숫자 손잡이 줄의 가정 값을 못 읽어 숫자 결정 「%s」%s 견주지 못함" % (글, _조사(글, " 을", " 를")))
            continue
        if _수같음(글, 단위, 수들):
            return None                                     # 숫자 결정 가운데 하나가 가정 값과 같다
        어긋.append((글, 단위))
    if 어긋:
        글, 단위 = 어긋[0]
        보 = " · ".join(sorted({("%.4g" % v) for v in 수들})[:4]) + (", 분수는 × 100 이 %" if 단위 in ("%", "%p") else "")
        return ("사유의 숫자 결정 「%s」%s 이 줄의 가정 값(%s)과 다릅니다. 사유로 값을 바꾸지 않는다. 바꾸려면 가정 칸을 고치고 다시 돌린다. "
                "지금 값을 그대로 둘 때는 그 값과 까닭을 적는다" % (글.strip(), _조사(글.strip(), " 이", " 가"), 보))
    return 가림


# ── 고침 31회(판정 17회차 B1 · B2 · B3 · 막다른 길). 분류 · 스위치 · 숫자 손잡이 줄의 결정은 사유 글에서 읽지 않는다.
#    `--사유 키 "까닭" --확인 값` 의 확인 값(구조 값)이 그 줄의 지금 가정 값과 같을 때만 닫는다. 까닭 글은 빈말 · 미루기만 잰다.
#    글에서 읽던 결정 대조(`_확인꼴까닭` · `_결정대조` · 숫자 결정)는 닫는 조건이 아니라 「까닭 글에 다른 결정으로 읽히는 말」 경보로만 남긴다.
def 확인값설정():
    """판단값 `넘긴몫확인값`(자체검사문턱.json)의 값. 없으면 빈 사전(그때도 구조 확인은 하고 허용 오차는 0 으로 본다)."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫확인값") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


_줄명세이름표 = {}


def _줄명세이름(키트=None):
    """키트 생성기 줄명세(12번 「S12R번호」)의 {띄어쓰기 뺀 칸 이름: 번호}. 경보 글 머리가 칸 이름(「매입채무회전일수.」)인 줄을 가정 키에 잇는다."""
    키트 = 키트 or os.path.dirname(여기)
    표 = _줄명세이름표.get(키트)
    if 표 is None:
        표 = {}
        for p in glob.glob(os.path.join(키트, "생성기", "줄명세", "S12*.jsonl")):
            try:
                for 줄 in io.open(p, encoding="utf-8"):
                    m = re.match(r'\{"id":\s*"S12R(\d+)",\s*"이름":\s*"([^"]+)"', 줄)
                    if m and _붙임(m.group(2)):
                        표.setdefault(_붙임(m.group(2)), m.group(1))
            except OSError:
                pass
        _줄명세이름표[키트] = 표
    return 표


def _3번머리줄(번, 키트=None):
    """고침 33회. 키트 생성기 줄명세 3번(「S03R번호」)에서 그 번호 줄이 구획 머리(종류 「구획머리」)면 그 이름, 아니면 None."""
    키트 = 키트 or os.path.dirname(여기)
    표 = _줄명세이름표.get(("S03머리", 키트))
    if 표 is None:
        표 = {}
        for p in glob.glob(os.path.join(키트, "생성기", "줄명세", "S03*.jsonl")):
            try:
                for 줄 in io.open(p, encoding="utf-8"):
                    try:
                        d = json.loads(줄)
                    except ValueError:
                        continue
                    m = re.match(r"^S03R0*(\d+)$", "%s" % d.get("id")) if isinstance(d, dict) else None
                    if m and d.get("종류") == "구획머리":
                        표[m.group(1)] = "%s" % (d.get("이름") or "")
            except OSError:
                pass
        _줄명세이름표[("S03머리", 키트)] = 표
    return 표.get(("%s" % 번).lstrip("0") or "0")


def _수글(v):
    return ("%.10g" % v) if isinstance(v, (int, float)) else "%s" % v


def _숫자대상(x):
    """숫자 손잡이 줄(x)이 가리키는 가정 키와 지금 값. 줄 글이 아니라 줄 칸으로 키를 세운다.
    (1) 출처 「가정 근거 · 원천근거 · WACC근거」 와 번호 (2) 출처 「동인 진단」 의 칸 번호(A-번호) (3) 뿌리의 가정 번호 A-n 이 하나 (4) 뿌리 「편입 n」 의
    `관측.구조블록시작연도` (5) 뿌리가 없고 글 머리 문장이 키트 12번 칸 이름과 같은 줄(「매입채무회전일수.」).
    돌려주는 것 {"갈래": "숫자", "키", "자리", "값": [서로 다른 값], "비움"} 또는 {"갈래": "못세움", "까닭"}(숫자 손잡이 줄인데 키나 값을 못 세움) 또는 None(숫자 줄 아님).
    글이 「비관. …」 처럼 시나리오 하나로 시작하면 그 시나리오 값만 본다. 서로 다른 값이 판단값 `넘긴몫확인값.값수상한` 을 넘으면 확인으로 닫지 않는다."""
    if not x:
        return None
    가 = _사유재료.get("가정") if isinstance(_사유재료.get("가정"), dict) else {}
    설 = 확인값설정()
    출 = "%s" % (x.get("출처") or "")
    번 = "%s" % (x.get("번호") or "")
    뿌 = ["%s" % t for t in x.get("뿌리") or []]
    A = list(dict.fromkeys(t[2:].lstrip("0") or "0" for t in 뿌 if re.match(r"^A-\d+$", t)))
    편 = [t for t in 뿌 if re.match(r"^편입 \d+$", t)]
    옛꼴 = bool(re.match(r"^가정 (?:근거|원천근거|WACC근거)$", 출) or any(re.match(r"^(?:A-\d+|편입 \d+|WACC |손잡이 )", t) for t in 뿌))
    칸들 = _뿌리칸들(x)
    키조 = _숫자키(x)
    if not 키조:
        return {"갈래": "못세움", "까닭": "줄이 가리키는 가정 칸을 못 세움(가정 번호 뿌리 없음)", "칸": 칸들} if 옛꼴 else None
    if 키조[0] == "못세움":
        return {"갈래": "못세움", "까닭": 키조[1], "칸": 칸들}
    블록, 칸번, 시명 = 키조
    if 블록 == "관측":
        if isinstance(가.get("관측"), dict) and "구조블록시작연도" in 가["관측"]:
            v = 가["관측"]["구조블록시작연도"]
            값 = [float(v)] if isinstance(v, (int, float)) and not isinstance(v, bool) else []
            return {"갈래": "숫자", "키": "관측.구조블록시작연도", "자리": "가정 `관측.구조블록시작연도`", "값": 값, "비움": not 값}
        return {"갈래": "못세움", "까닭": "편입 뿌리인데 가정 `관측.구조블록시작연도` 칸이 없음", "칸": ["관측.구조블록시작연도"]}
    WACC칸 = None
    if 블록 == "WACC근거":
        # 고침 32회(코웨이 N1). WACC 는 명명 키다(`WACC.<구간>.베타u`). 3번 줄 번호를 이름으로 읽는다(판단값 `넘긴몫묶임.WACC번호`, 붓기 3번 줄 자리와 같음)
        v, WACC칸 = _WACC칸값(가, 칸번)
        머리 = _3번머리줄(칸번) if v is None and not WACC칸 else None
        if 머리:
            # 고침 33회(판정 19회차 WACC근거 22). 3번 그 줄이 구획 머리(값 칸 없음)면 묶을 가정 칸이 없다. 엔진은 WACC근거를 읽지 않는다
            return {"갈래": "못세움", "까닭": "WACC근거 %s 는 3번 %s행 구획 머리 「%s」 라 값 칸이 없고 가정 `WACC` 칸에 대응하지 않음(근거는 값 줄 번호에 적는다)"
                    % (칸번, 칸번, 머리), "칸": ["WACC근거.%s" % 칸번]}
        if v is None:
            return {"갈래": "못세움", "까닭": "WACC근거 %s 가 가리키는 가정 `WACC` 칸(판단값 `넘긴몫묶임.WACC번호`)이 없음" % 칸번,
                    "칸": ["WACC.<구간>.%s" % w for w in (WACC칸 or [])] or 칸들}
    else:
        v = _칸값(가, 블록, 칸번)
    곳 = {"근거": "가정 · 시점가정 · 표", "원천근거": "원천", "WACC근거": "WACC"}[블록]
    if v is None and not any(isinstance(가.get(k), dict) and 칸번 in 가[k] for k in 곳.split(" · ")):
        return {"갈래": "못세움", "까닭": "가정 %s 에 %s 칸이 없음" % (곳, 칸번), "칸": 칸들}
    시 = re.match(r"^\s*\[?(비관|기준|낙관)\]?\s*[.:]", "%s" % (x.get("글") or ""))
    if 시 and isinstance(v, dict) and isinstance(v.get(시.group(1)), (dict, list, int, float)):
        v = v[시.group(1)]
    수 = []
    길 = []           # 고침 32회(대한유화 N18-2 E-집합). 서로 다른 값마다 그 값이 놓인 자리(시나리오 · 열 · 구간 경로)들. 확인 값은 이 차례대로 견준다

    def 훑(o, 경):
        if isinstance(o, bool):
            return
        if isinstance(o, (int, float)):
            i = next((j for j, w in enumerate(수) if abs(o - w) <= 1e-12 * max(1.0, abs(w))), None)
            if i is None:
                수.append(float(o))
                길.append([경])
            else:
                길[i].append(경)
        elif isinstance(o, dict):
            for k, w in o.items():
                훑(w, 경 + ("%s" % k,))
        elif isinstance(o, list):
            for j, w in enumerate(o):
                훑(w, 경 + ("%d" % j,))
    훑(v, ())
    상한 = 설.get("값수상한") if isinstance(설.get("값수상한"), int) and not isinstance(설.get("값수상한"), bool) else 3
    키 = "%s.%s" % ({"근거": "근거", "원천근거": "원천근거", "WACC근거": "WACC근거"}[블록], 칸번)
    if len(수) > 상한:
        return {"갈래": "못세움", "까닭": "%s 의 서로 다른 값이 %d개로 판단값 `넘긴몫확인값.값수상한` %d 을 넘음" % (키, len(수), 상한), "칸": 칸들}
    if WACC칸:
        자리 = "가정 `WACC.<구간>.%s`(WACC근거 %s)" % (WACC칸[0], 칸번)
    else:
        자리 = "가정 `%s.%s`%s" % ({"근거": "가정", "원천근거": "원천", "WACC근거": "WACC"}[블록], 칸번, (" %s" % 시.group(1)) if 시 else "")
    return {"갈래": "숫자", "키": 키, "자리": 자리, "값": 수, "비움": not 수, "자리말": _값자리말(길)}


def _값자리말(길):
    """고침 32회(E-집합). 서로 다른 값마다 놓인 자리를 짧은 말로(「예측 열」 · 「TV」 · 「비관 예측 열」 · 「예측기간 · 영구기간」). 값이 하나면 빈 목록."""
    if len(길) < 2:
        return []
    시나 = ("비관", "기준", "낙관")
    모든시 = {p[0] for ps in 길 for p in ps if p and p[0] in 시나}
    낸 = []
    for ps in 길:
        시 = [w for w in 시나 if any(p and p[0] == w for p in ps)]
        끝 = [p[-1] for p in ps if p]
        열 = [p for p in 끝 if p not in 시나]
        if 열 and all(c == "TV" for c in 열):
            열말 = "TV"
        elif 열 and all(re.match(r"^(?:\dH|FY)?\d{2,4}[A-Z]?$", c) for c in 열):
            열말 = "예측 열"
        elif 열 and all(c in ("예측기간", "영구기간") or re.match(r"^(?:\dH|FY)?\d{2,4}[A-Z]?$|^TV$", c) for c in 열):
            열말 = " · ".join(dict.fromkeys(("TV" if c == "TV" else c if c in ("예측기간", "영구기간") else "예측 열") for c in 열))
        else:
            열말 = " · ".join(list(dict.fromkeys(열))[:3])
        시말 = " · ".join(시) if (시 and set(시) != 모든시) else ""
        if 시말 and 열말 == "예측 열 · TV":
            열말 = ""                                   # 그 시나리오 열 전부
        낸.append(" ".join(w for w in (시말, 열말) if w) or "?")
    return 낸


def 묶임설정():
    """판단값 `넘긴몫묶임`(자체검사문턱.json, 고침 32회)의 값. 없으면 빈 사전."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫묶임") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def _숫자키(x):
    """고침 32회. 숫자 손잡이 줄이 가리키는 가정 칸을 줄 칸(출처 · 번호 · 뿌리 · 줄 글 머리)만으로 세운다(가정 값은 읽지 않는다).
    (블록, 칸 번호, 시나리오 또는 None) · ("관측", "구조블록시작연도", None) · ("못세움", 까닭) · None(숫자 줄 아님).
    출처가 판단값 `넘긴몫묶임.글출처`(검증 글)인 줄의 가정 번호 뿌리는 다루는 대상일 뿐 결정 칸이 아니다(오뚜기 28e334f307: 「결합 판에 A-092 를 넣을지」)."""
    출 = "%s" % (x.get("출처") or "")
    번 = "%s" % (x.get("번호") or "")
    뿌 = ["%s" % t for t in x.get("뿌리") or []]
    A = list(dict.fromkeys(t[2:].lstrip("0") or "0" for t in 뿌 if re.match(r"^A-\d+$", t)))
    편 = [t for t in 뿌 if re.match(r"^편입 \d+$", t)]
    글 = "%s" % (x.get("글") or "")
    시 = re.match(r"^\s*\[?(비관|기준|낙관)\]?\s*[.:]", 글)
    시명 = 시.group(1) if 시 else None
    m = re.match(r"^가정 (근거|원천근거|WACC근거)$", 출)
    if m and 번:
        return m.group(1), 번, 시명
    if 출 == "동인 진단" and 번.isdigit():
        return "근거", "%d" % int(번), 시명
    if (A or 편) and any(isinstance(w, str) and w and 출.startswith(w) for w in 묶임설정().get("글출처") or []):
        return ("못세움", "검증 글 줄의 가정 번호 뿌리(%s)는 다루는 대상이고 결정 칸이 아님(판단값 `넘긴몫묶임.글출처`)"
                % " · ".join(["A-%s" % a for a in A] + 편))
    if len(A) == 1:
        return "근거", A[0], 시명
    if len(A) > 1:
        return ("못세움", "뿌리에 가정 번호가 둘 이상(%s)이라 한 칸으로 못 세움" % " · ".join("A-%s" % a for a in A))
    if 편:
        return "관측", "구조블록시작연도", None
    if not 뿌:
        # 시나리오 머리(「낙관.」)는 걷고 본다. 걷지 않으면 12번 칸 이름 「낙관」 으로 읽힌다(대한유화 809131fd35 가 근거.199 로 떨어지던 틈)
        머 = re.match(r"^\s*([^.(:]{2,30})\.", 글[시.end():] if 시 else 글)
        n = _줄명세이름().get(_붙임(머.group(1))) if 머 else None
        if n:
            return "근거", n, 시명
    return None


def _WACC칸값(가, 번):
    """WACC근거 번호 번이 가리키는 `WACC.<구간>.<이름>` 값들 ({구간: 값}, 이름 목록). 판단값 `넘긴몫묶임.WACC번호` 의 이름 가운데 구간에 든 첫 이름."""
    이름 = (묶임설정().get("WACC번호") or {}).get("%s" % 번)
    이름 = [이름] if isinstance(이름, str) else [w for w in (이름 or []) if isinstance(w, str) and w]
    w = 가.get("WACC") if isinstance(가.get("WACC"), dict) else {}
    v = {}
    for 구간 in ("예측기간", "영구기간"):
        d = w.get(구간) if isinstance(w.get(구간), dict) else {}
        k = next((n for n in 이름 if n in d), None)
        if k is not None:
            v[구간] = d[k]
    쓴 = [n for n in 이름 if any(isinstance(w.get(g), dict) and n in w[g] for g in ("예측기간", "영구기간"))]
    return (v or None), (쓴 or 이름)


def _뿌리칸들(x):
    """못세움 줄 안내 글이 보일 가정 칸 후보(뿌리의 가정 번호 · WACC 번호 · 편입 · 13번 행 · 손잡이)."""
    낸 = []
    뿌 = ["%s" % t for t in (x or {}).get("뿌리") or []]
    W = any(re.match(r"^WACC \d+$", t) for t in 뿌)                # WACC 줄의 A-n 뿌리는 3번 줄 번호다(가정 칸 아님)
    for t in 뿌:
        m = None if W else re.match(r"^A-0*(\d+)$", t)
        if m:
            낸.append("가정.%s" % m.group(1))
        elif re.match(r"^WACC \d+$", t):
            n = t.split()[1]
            이름 = (묶임설정().get("WACC번호") or {}).get(n)
            이름 = [이름] if isinstance(이름, str) else list(이름 or [])
            낸.append(("WACC.<구간>.%s" % 이름[0]) if 이름 else "WACC")
        elif re.match(r"^편입 \d+$", t):
            낸.append("관측.구조블록시작연도")
        elif re.match(r"^13번 \d+$", t):
            낸.append("소비처.%s" % t[4:])
        elif t.startswith("손잡이 "):
            낸.append("손잡이 「%s」 가 읽는 칸" % t[4:])
    return list(dict.fromkeys(낸))


def _원가대응대상(x):
    """원가 줄 정의 줄(출처 「동인 진단」, 종류 「원가 줄 정의」)의 지금 대응 {분류기 줄: 「빠짐」 또는 받는 가정 원가 줄}. 못 읽으면 None."""
    if not x or x.get("종류") != "원가 줄 정의":
        return None
    글 = "%s" % (x.get("글") or "")
    빠짐 = "%s" % (확인값설정().get("빠짐말") or "빠짐")
    m = re.search(r"A3 는 줄 (\d+) 을 나머지로 돌려 분류기 줄 ([\d ·]+?) 몫이", 글)
    if m:
        return {n: m.group(1) for n in re.findall(r"\d+", m.group(2))}
    m = re.search(r"분류기 줄 ([\d ·]+?) 의 자리", 글)
    if m:
        return {n: 빠짐 for n in re.findall(r"\d+", m.group(1))}
    # 고침 32회(오뚜기 E1 2a339b723b). 가정이 선언한 원가 줄에 성격 분류기 줄이 없는 꼴(「선언에만 있는 줄 7 은 성격별 줄이 없어」).
    # 지금 대응은 「가정 원가 줄 7 은 받는 분류기 줄이 없음」(판단값 `넘긴몫확인값.비움말` 첫 말, 「7=비움」)
    m = re.search(r"선언에만 있는 줄 ([\d ·]+?) 은 성격별 줄이 없어", 글)
    if m:
        빔 = ([w for w in (확인값설정().get("비움말") or []) if isinstance(w, str) and w] or ["비움"])[0]
        return {n: 빔 for n in re.findall(r"\d+", m.group(1))}
    return None


def _기타계열행(x):
    """㉟ 기타 계열 분류 줄(글에 판단값 `넘긴몫확인값.기타계열꼴`)이 가리키는 13번 행: 원천 조립 `기타후보` 태그가 든 행. 아니면 None."""
    꼴 = 확인값설정().get("기타계열꼴")
    if not (x and isinstance(꼴, str) and 꼴 and 꼴 in "%s" % (x.get("글") or "")):
        return None
    return list(_사유재료.get("기타행") or [])


def _구조대상(설, x, s=None):
    """줄 x 가 구조 값으로만 닫는 줄이면 그 지금 값, 아니면 None. 돌려주는 것
    {"갈래": "분류", "행": [(행, 지금 분류 또는 None, 출처 글)], "스위치": (칸, 지금 값, 값들) 또는 None},
    {"갈래": "숫자", …}(`_숫자대상`), {"갈래": "원가대응", "줄": {분류기 줄: 지금}}, {"갈래": "못세움", "까닭"}.
    분류 · 스위치 줄은 `_확인대상`(원천 물음 소비처 행 · 스위치 줄 · 결정 대조 대상 줄 · 공급자금융 줄)과 기타 계열 분류 줄이다."""
    if not x:
        return None
    성 = _원가성격대상(x)
    if 성:
        return 성
    원 = _원가대응대상(x)
    if 원:
        return {"갈래": "원가대응", "줄": 원}
    구 = _구조칸대상(x)
    if 구:
        return 구
    기행 = _기타계열행(x)
    if 기행 is not None and x.get("상태") in (None, "미결"):
        if not 기행:
            return {"갈래": "못세움", "까닭": "기타 계열 분류 줄인데 원천 조립 `기타후보` 가 든 13번 행을 못 읽음"}
        분류어 = tuple(sorted((w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w), key=len, reverse=True))
        행 = []
        for n in 기행:
            v = (_사유재료.get("소비처") or {}).get(n)
            적 = next((w for w in 분류어 if isinstance(v, str) and v.startswith(w)), None)
            기 = ((_사유재료.get("행기본") or {}).get(n) or {}).get("기본") or _엔진기본분류(n)
            행.append((n, 적 or 기, _칸말(n) if 적 else (("기본, %s" % _빔글(n)) if 기 else _빔글(n))))
        return {"갈래": "분류", "행": 행, "스위치": None}
    t = _확인대상(설, x, s)
    if t and t.get("못세움"):
        return {"갈래": "못세움", "까닭": t["못세움"], "칸": t.get("칸") or []}
    if t:
        return {"갈래": "분류", "행": t["행"], "스위치": t["스위치"]}
    return _숫자대상(x) or _결정묶임대상(x)


def _결정묶임칸들(x):
    """고침 33회(판정 19회차 W3). 구조 밖 결정 줄이 가리키는 가정 칸 경로들(가정 값은 읽지 않는다). 판단값 `넘긴몫묶임.결정묶임` 의 규칙을
    줄 자신(출처 머리 · 번호 · 글 머리 꼴)으로 맞춘다. 칸 틀의 `{1}` 은 글꼴의 첫 묶음. 맞는 규칙이 없으면 None."""
    출 = "%s" % ((x or {}).get("출처") or "")
    번 = "%s" % ((x or {}).get("번호") or "")
    글 = "%s" % ((x or {}).get("글") or "")
    for r in 묶임설정().get("결정묶임") or []:
        if not (isinstance(r, dict) and isinstance(r.get("출처"), str) and r["출처"] and 출.startswith(r["출처"])):
            continue
        if r.get("번호") and 번 != "%s" % r["번호"]:
            continue
        조 = ()
        if r.get("글꼴"):
            try:
                m = re.search(r["글꼴"], 글)
            except re.error:
                continue
            if not m:
                continue
            조 = (m.group(0),) + m.groups()
        칸 = []
        for c in r.get("칸") or []:
            try:
                칸.append(("%s" % c).format(*조) if 조 else "%s" % c)
            except (IndexError, KeyError, ValueError):
                칸 = []
                break
        칸 = [c for c in 칸 if c]
        if 칸:
            return 칸
    return None


def _결정묶임대상(x):
    """고침 33회(판정 19회차 W3 · 제일기획 22b7b4afd4 · 9142936e02). 구조 밖 결정 줄(자체검사 경보 · 검토 의견 가운데 가정 칸 결정을 묻는 줄)을
    그 가정 칸의 지금 값에 묶는다(`_결정묶임칸들`). 확인 값으로만 닫는다(「영구기간 βU 0.8 로 바꾼 것으로 본다」 가 글로 닫던 틈).
    칸 「근거.<n>」 은 가정 근거 숫자 칸(`_숫자대상`), 그 밖은 가정 경로. 수 칸이 여럿이면 숫자 갈래(칸 차례대로 견줌), 글 칸 하나는 구조 갈래.
    없는 칸은 빼고, 남는 칸이 없으면 못세움(`--확인 그대로` 길). 맞는 규칙이 없으면 None."""
    칸들 = _결정묶임칸들(x)
    if not 칸들:
        return None
    가 = _사유재료.get("가정") if isinstance(_사유재료.get("가정"), dict) else {}
    if len(칸들) == 1 and re.match(r"^근거\.\d+$", 칸들[0]):
        t = _숫자대상({"출처": "가정 근거", "번호": 칸들[0][3:], "글": "", "뿌리": []})
        if t and t.get("갈래") == "못세움":
            t["칸"] = ["가정.%s" % 칸들[0][3:]]
        return t
    수, 말, 쓴, 없는, 대체 = [], [], [], [], []
    for c in 칸들:
        d = 가
        for k in c.split("."):
            d = d.get(k) if isinstance(d, dict) else None
        대 = _엔진대체규칙(c) if (d is None or (isinstance(d, str) and not d.strip())) and len(칸들) > 1 else None
        if 대:
            # 고침 34회(판정 20회차 W3 R-169 D/E). 칸이 비면 엔진이 쓰는 대체 값을 그 자리의 지금 값으로 세운다(판단값 `넘긴몫묶임.엔진대체`)
            v = _엔진대체값(가, 대)
            if v is None:
                return {"갈래": "못세움", "까닭": "결정 칸 `%s` 가 가정에 없고 엔진이 쓰는 대체 값(%s)을 못 읽음" % (c, 대.get("말") or 대.get("엔진")),
                        "칸": 칸들}
            수.append(v)
            말.append("%s(엔진 대체)" % c.split(".")[-1])
            쓴.append(c)
            대체.append("`%s` 칸 없음. 엔진이 칸 대신 쓰는 값은 %s" % (c, 대.get("말") or "엔진 `%s`" % 대.get("엔진")))
            continue
        if isinstance(d, bool) or d is None:
            없는.append(c)
        elif isinstance(d, (int, float)):
            수.append(float(d))
            말.append(c.split(".")[-1])
            쓴.append(c)
        elif isinstance(d, str) and len(칸들) == 1:
            return {"갈래": "구조", "키": c, "자리": "가정 `%s`" % c, "값": d}
        else:
            없는.append(c)
    if not 쓴:
        if len(칸들) == 1 and not isinstance(_칸경로값(가, 칸들[0]), (dict, list)):
            return {"갈래": "구조", "키": 칸들[0], "자리": "가정 `%s`" % 칸들[0], "값": None}   # 빈 칸 하나는 비움말로 닫는다
        return {"갈래": "못세움", "까닭": "결정 칸 %s 에 값이 없거나 수 · 글 한 값이 아님(판단값 `넘긴몫묶임.결정묶임`)" % " · ".join("`%s`" % c for c in 칸들),
                "칸": 칸들}
    자리 = "가정 %s%s%s" % (" · ".join("`%s`" % c for c in 쓴), ("(%s 칸 없음)" % " · ".join("`%s`" % c for c in 없는)) if 없는 else "",
                         ("(%s)" % ". ".join(대체)) if 대체 else "")
    return {"갈래": "숫자", "키": " · ".join(쓴), "자리": 자리, "값": 수, "비움": False, "자리말": 말 if len(수) > 1 else []}


_엔진대체보관 = {"가": None, "결과": None}


def _엔진대체규칙(c):
    """고침 34회. 판단값 `넘긴몫묶임.엔진대체` 에서 가정 칸 경로 c 의 규칙({"엔진": 엔진 결과 경로, "말": 그 값의 출처 글}) 또는 None."""
    표 = 묶임설정().get("엔진대체")
    r = 표.get(c) if isinstance(표, dict) else None
    return r if isinstance(r, dict) and isinstance(r.get("엔진"), str) and r["엔진"] else None


def _엔진대체값(가, 규칙):
    """고침 34회(판정 20회차 W3). 가정 칸이 비었을 때 엔진이 실제로 쓰는 값(기준 시나리오 엔진 결과의 규칙 `엔진` 경로). 엔진은 읽기만 한다.
    같은 가정 사전이면 엔진을 한 번만 돌린다. 못 읽으면 None."""
    if _엔진대체보관["가"] is not 가:
        _엔진대체보관["가"], _엔진대체보관["결과"] = 가, None
        try:
            from 엔진.계산 import 계산 as _계산                         # noqa: PLC0415
            _엔진대체보관["결과"] = _계산(json.loads(json.dumps(가)), "기준")
        except Exception:                                       # noqa: BLE001
            _엔진대체보관["결과"] = None
    d = _엔진대체보관["결과"]
    for k in 규칙["엔진"].split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return float(d) if isinstance(d, (int, float)) and not isinstance(d, bool) else None


def _원가성격설정():
    v = 묶임설정().get("원가성격")
    return v if isinstance(v, dict) else {}


# 고침 36회(판정 22회차 오뚜기 3-5). `성격확정` 의 「방식」 값 안내. 자체검사 ㊶(R-155)이 이 값과 멈춤 기록을 견준다
성격방식글 = ("「방식」 은 「답」 또는 「통지무응답」 이다. 「답」 이면 사람 답 원문을 `_raw/멈춤기록.json` 의 `답[]` 에 {시각, 노드, 물음, 답, 누가} 로 함께 적고, "
          "「통지무응답」 이면 그 노드를 실은 `통지[]` {시각, 노드들} 가 확정 시각 앞에 있어야 한다. 기록이 없거나 다른 값이면 자체검사 ㊶ 이 경보를 낸다. "
          "도구가 「볼것」 을 단 노드(사전과 갈림 · 분리 필요 · 근거 추정)는 「답」 으로만 확정한다")


def _원가성격대상(x):
    """고침 34회(판정 20회차 W3 잔여, 제일기획 원가줄 2 · 4 · 7). 동인 지도 「성격 확정 대기」 줄을 그 노드의 성격 칸 지금 값에 묶는다(판단값
    `넘긴몫묶임.원가성격`). 확인 값 `--확인 <지금 성격>` 으로만 닫는다(「원가줄2 는 고정비로 확정한다」 가 글로 닫던 틈). 성격 칸이 비었거나 대기 표지면
    어떤 확인으로도 닫지 않고(`막음`) 지도 성격 칸에 적고 다시 돌리라고 안내한다. 성격을 정하지 않는다(사람 몫). 이 줄이 아니면 None."""
    설 = _원가성격설정()
    if not (x and 설 and "%s" % (x.get("출처") or "") == 설.get("출처") and "%s" % (x.get("종류") or "") == 설.get("종류")):
        return None
    노 = "%s" % (x.get("번호") or "")
    지도 = _읽기(os.path.join(_사유재료.get("폴더") or "", "동인지도.json")) if _사유재료.get("폴더") else None
    y = next((n for n in ((지도 or {}).get("노드") or []) if isinstance(n, dict) and "%s" % n.get("노드") == 노), None) if isinstance(지도, dict) else None
    대기 = [w for w in 설.get("대기꼴") or [] if isinstance(w, str) and w]
    값, 칸 = None, None
    for c in 설.get("칸") or []:
        v = _칸경로값(y, c) if isinstance(y, dict) else None
        if isinstance(v, str) and v.strip():
            값, 칸 = v.strip(), c
            break
    판 = _칸경로값(y, 설["판정칸"]) if isinstance(y, dict) and isinstance(설.get("판정칸"), str) else None
    칸글 = " · ".join("`%s`" % c for c in 설.get("칸") or [])
    자리 = "동인 지도 `%s` 성격 칸(%s)" % (노, ("`%s`" % 칸) if 칸 else 칸글)
    바꿈 = ("사람이 정한 성격을 동인 지도(`_raw/동인지도.json`) `%s` 노드 성격 칸(%s)에 적고 다시 돌린다. 사람이 확정했으면 `성격확정` "
          "{\"누가\": \"사람\", \"시각\", \"방식\"} 을 적는다(줄이 닫힌다). %s" % (노, 칸글, 성격방식글))
    판표지 = [w for w in 대기 if isinstance(판, str) and w in 판]
    if 판표지:
        # 고침 35회(판정 21회차 오뚜기 원가줄 1 · 4). 판정 칸에 대기 표지(「보류」 따위)가 있으면 성격 칸을 고쳐도 확인 값으로 닫히지 않는다.
        # 실제로 닫는 길(`성격확정` {누가: 사람})을 먼저 적는다
        바꿈 = ("사람이 성격을 확정했으면 동인 지도(`_raw/동인지도.json`) `%s` 노드에 `성격확정` {\"누가\": \"사람\", \"시각\", \"방식\", \"성격\"} 을 적고 "
              "다시 돌린다(줄이 닫힌다). %s. 판정 칸 `%s` 이 「%s」 인 동안에는 성격 칸만 고쳐서는 확인 값으로 닫히지 않는다"
              % (노, 성격방식글, 설["판정칸"], 판))
    t = {"갈래": "구조", "키": "동인지도.%s.%s" % (노, 칸 or "성격"), "자리": 자리, "값": 값, "묻는것": "원가 줄 성격", "바꿈": 바꿈}
    표지 = [w for w in 대기 if any(isinstance(v, str) and w in v for v in (값, 판))]
    if not isinstance(y, dict):
        t["막음"] = "이 줄은 원가 줄 성격을 묻는다. 동인 지도에 `%s` 노드가 없어 확인할 지금 성격이 없다. 어떤 확인으로도 닫지 않는다. %s" % (노, 바꿈)
    elif 값 is None or 표지:
        t["막음"] = ("이 줄은 원가 줄 성격을 묻는다. %s%s 확인 값으로 닫지 않는다. 성격은 사람이 정한다. %s"
                   % (자리, "이 비어" if 값 is None else " 「%s」%s 에 대기 표지 %s 가 있어" % (
                       값, (", 판정 「%s」" % 판) if isinstance(판, str) and 판 != 값 else "", " · ".join("「%s」" % w for w in 표지)), 바꿈))
    return t


def _성격다른말(s, t):
    """고침 34회. 원가 줄 성격 줄 까닭 글에 지금 성격과 다른 성격 이름(판단값 `넘긴몫묶임.원가성격.이름`)이 있으면 그 조각. 긴 이름부터 가린다(준변동 · 변동)."""
    if t.get("묻는것") != "원가 줄 성격" or not isinstance(t.get("값"), str):
        return []
    이름 = sorted((w for w in _원가성격설정().get("이름") or [] if isinstance(w, str) and w), key=len, reverse=True)
    낸, 가림 = [], "%s" % s
    for w in 이름:
        if w in 가림:
            if _붙임(w) != _붙임(t["값"]):
                낸.append("다른 성격 「%s」" % w)
            가림 = 가림.replace(w, "□" * len(w))
    return 낸


def _칸경로값(가, 경로):
    d = 가
    for k in 경로.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def _구조칸대상(x):
    """고침 32회(대한유화 809131fd35). 출처가 판단값 `넘긴몫묶임.구조출처` 의 줄은 그 가정 구조 칸(「구조.영구가치.정상화계단」)의 지금 값에 묶는다.
    {"갈래": "구조", "키": 경로, "자리", "값": 지금 값 또는 None} 또는 None."""
    출 = "%s" % ((x or {}).get("출처") or "")
    표 = 묶임설정().get("구조출처")
    경로 = next((v for k, v in (표.items() if isinstance(표, dict) else []) if isinstance(k, str) and k and 출.startswith(k) and isinstance(v, str) and v), None)
    if not 경로:
        return None
    d = _사유재료.get("가정") if isinstance(_사유재료.get("가정"), dict) else {}
    for k in 경로.split("."):
        d = d.get(k) if isinstance(d, dict) else None
    v = d if isinstance(d, (str, int, float)) and not isinstance(d, bool) else (("%s" % d).lower() if isinstance(d, bool) else None)
    return {"갈래": "구조", "키": 경로, "자리": "가정 `%s`" % 경로, "값": v}


def _확인보기(t):
    """구조 대상 t 의 지금 값을 `--확인` 에 그대로 적을 글."""
    g = t["갈래"]
    if g == "숫자":
        return ", ".join(_수글(v) for v in t["값"]) if t["값"] else (확인값설정().get("비움말") or ["비움"])[0]
    if g == "원가대응":
        return ",".join("%s=%s" % kv for kv in t["줄"].items())
    if g == "구조":
        return _수글(t["값"]) if t["값"] is not None else (확인값설정().get("비움말") or ["비움"])[0]
    if t.get("스위치"):
        return "%s" % t["스위치"][1]
    안읽 = _사유재료.get("엔진안읽음") or set()
    분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    값 = [(n, 분 if n in 안읽 else v) for n, v, _w in t["행"]]
    if len(값) == 1:
        return "%s" % (값[0][1] or "?")
    return ",".join("%s=%s" % (n, v or "?") for n, v in 값)


def _지금글(t):
    g = t["갈래"]
    if g == "숫자":
        말 = t.get("자리말") or []
        if t["값"] and len(말) == len(t["값"]):          # 고침 32회(E-집합). 값이 여럿이면 자리와 함께 차례대로 보인다
            return "%s 차례대로 %s" % (t["자리"], ", ".join("%s %s" % (m, _수글(v)) for v, m in zip(t["값"], 말)))
        return "%s %s" % (t["자리"], ", ".join(_수글(v) for v in t["값"]) if t["값"] else "빔")
    if g == "원가대응":
        빠짐 = "%s" % (확인값설정().get("빠짐말") or "빠짐")
        빔 = [w for w in (확인값설정().get("비움말") or ["비움"]) if isinstance(w, str)]
        return "원가 줄 대응 " + " · ".join(("분류기 줄 %s 은 어느 가정 원가 줄에도 들지 않음" % n) if v == 빠짐 else
                                       ("가정 원가 줄 %s 은 받는 성격 분류기 줄이 없음" % n) if v in 빔 else ("분류기 줄 %s 은 가정 원가 줄 %s" % (n, v))
                                       for n, v in t["줄"].items())
    if g == "구조":
        return "%s %s" % (t["자리"], ("「%s」" % _수글(t["값"])) if t["값"] is not None else "빔")
    글 = " · ".join("13번 %s 「%s」(%s)" % (n, v or "어디에도 안 닿음", w) for n, v, w in t["행"])
    if t.get("스위치"):
        글 = "스위치 「%s」 「%s」, %s" % (t["스위치"][0], t["스위치"][1], 글)
    return 글


def _묻는것(t):
    if t.get("묻는것"):                                  # 고침 34회. 원가 줄 성격 줄
        return t["묻는것"]
    return {"숫자": "가정 값", "원가대응": "원가 줄 대응", "구조": "가정 구조 칸"}.get(t["갈래"]) or ("스위치" if t.get("스위치") else "분류")


def _확인없음글(t, x, 장부=False):
    """확인 값 없이 닫으려는 구조 줄의 안내 글."""
    머 = "확인 값 없이 닫힌 줄입니다. " if 장부 else ""
    바꿈 = _바꿈글(t)                                    # 고침 32회. 엔진이 읽지 않는 행(34 류)은 원천 보정 길만 말한다
    if t["갈래"] == "분류" and not t.get("스위치"):
        먼 = _분류칸먼저글(t)
        if 먼:
            return 머 + 먼
        안읽 = _사유재료.get("엔진안읽음") or set()
        빈 = [n for n, v, _w in t["행"] if not v and n not in 안읽]
        if 빈:
            return ("%s이 줄은 분류를 묻습니다(지금 %s). 13번 %s%s %s어 확인할 지금 값이 없습니다. %s "
                    "분류를 적고 다시 돌린 뒤 `--사유 %s \"까닭\" --확인 <지금 값>` 으로 닫는다" % (머, _지금글(t), " · ".join(빈), _조사(빈[-1], " 은", " 는"), _빈말(빈),
                                                                    _빈칸들(빈), (x or {}).get("키") or "<키>"))
    return ("%s이 줄은 %s%s 묻습니다(지금 %s). 사유 글에서 결정을 읽지 않는다. 지금 값을 그대로 둘 때는 `--사유 %s \"까닭\" --확인%s` %s 닫는다. "
            "바꾸려면 %s" % (머, _묻는것(t), "을" if _으로(_묻는것(t)) == "으로" else "를", _지금글(t), (x or {}).get("키") or "<키>", _확인붙임(_확인인자(t)),
                             _으로끝(_확인인자(t)), 바꿈))


def _분류칸먼저글(t):
    """고침 34회(판정 20회차 N20-1). 분류를 묻는 줄의 행 가운데 분류칸글 줄이 선 행(엔진이 읽는 칸이 비었는데 워크북에 다른 값이 보임)이 있으면
    확인 안내 대신 그 줄을 먼저 말하는 글. 없으면 None. 지금 값으로 `--확인` 하라고 안내하면 따라도 거절되거나 어긋난 채 닫힌다."""
    for n, _v, _w in t.get("행") or []:
        원 = (_사유재료.get("소비처") or {}).get("%s" % n)
        if isinstance(원, str) and 원 and _분류칸행(n) and not _분류칸정확(원):
            # 고침 34회(판정 20회차 오뚜기 14bf2fd4c9). 칸 글이 분류 이름이 아니면 앞머리 분류로 `--확인` 을 안내하지 않는다(따르면 다시 거절)
            return ("이 줄은 분류를 묻습니다. 13번 %s 의 분류 칸(%s) 글 「%s」%s 분류 이름과 정확히 같지 않다. 먼저 줄 분류칸글:%s 안내대로 칸에 분류 이름 "
                    "하나만 적고 다시 돌린 뒤 이 줄을 `--확인 <지금 값>` 으로 닫는다" % (n, _칸말(n), _분류칸정리(원)[:30], _조사(_분류칸정리(원)[:30], "이", "가"), n))
        어 = (_사유재료.get("어긋남") or {}).get("%s" % n)
        if 어 and _분류칸행(n):
            return ("이 줄은 분류를 묻습니다. 13번 %s 의 분류 칸: %s. 워크북 13번에는 %s 보인다. 먼저 줄 분류칸글:%s 안내대로 칸에 분류 이름 하나만 적고 "
                    "다시 돌린 뒤 이 줄을 `--확인 <지금 값>` 으로 닫는다" % (n, 어["말"], 어["워크북이"], n))
    return None


def _으로끝(w):
    """안내 글 `--확인 값` 뒤 「으로 · 로」. 숫자 끝은 읽는 소리(영 · 삼 · 육 은 받침), 한글 끝은 `_으로`, 그 밖은 「로」."""
    v = re.sub(r"[\s)\]」』\"'`\u200b-\u200f\u2060\ufeff\u00ad…]+$", "", ("%s" % (w or "")).strip("\"' "))
    c = v[-1:] or " "
    if c.isdigit():
        return "으로" if c in "036" else "로"
    return _으로(v)


def _확인인자(t):
    """안내 글의 `--확인` 인자(띄어쓰기 · 쉼표가 들면 따옴표로 묶는다)."""
    v = _확인보기(t)
    return ('"%s"' % v) if re.search(r"[\s,]", v) else v


def _확인수들(확인):
    """확인 값 글을 수 목록으로. % · %p 는 ÷ 100, bp 는 ÷ 10000, 일 · 배 는 떼고 읽는다. 「비움」 류는 빈 목록. 못 읽으면 None."""
    s = re.sub(r"(\d)\s+(%p|%|bp|일|배)", r"\1\2", "%s" % 확인).strip()
    if s in [w for w in (확인값설정().get("비움말") or ["비움"]) if isinstance(w, str)]:
        return []
    낸 = []
    for 조 in [c for c in re.split(r"[;/\s]+|,(?!\d{3}(?!\d))", s) if c]:
        m = re.fullmatch(r"([+-]?(?:\d[\d,]*(?:\.\d+)?|\.\d+))(%p|%|bp|일|배)?", 조)
        if not m:
            return None
        v = float(m.group(1).replace(",", ""))
        낸.append(v / 100.0 if m.group(2) in ("%", "%p") else v / 10000.0 if m.group(2) == "bp" else v)
    return 낸 or None


def _같은수(a, b, 설):
    상 = 설.get("상대") if isinstance(설.get("상대"), (int, float)) and not isinstance(설.get("상대"), bool) else 0.0
    절 = 설.get("절대") if isinstance(설.get("절대"), (int, float)) and not isinstance(설.get("절대"), bool) else 0.0
    return abs(a - b) <= max(절, 상 * abs(b))


def _확인견줌(확인, t, x):
    """확인 값이 구조 대상 t 의 지금 값과 같으면 None, 다르면 거절 글."""
    확 = re.sub(r"\s+", " ", "%s" % 확인).strip().strip("\"'「」`").strip()
    g = t["갈래"]
    보 = _확인붙임(_확인인자(t))                         # 고침 32회. 음수는 `--확인=-3%` 꼴
    바꿈 = _바꿈글(t)
    다름 = "확인 값 「%s」, 지금 %s(`--확인%s`). 결정을 바꾸려면 %s" % (확, _지금글(t), 보, 바꿈)
    if g == "숫자":
        수 = _확인수들(확)
        if 수 is None:
            return "확인 값 「%s」%s 수로 읽지 못했습니다(가정 칸 값 그대로, 여럿이면 쉼표와 띄어쓰기로 나눔. 억 · 조 단위는 쓰지 않음). 지금 %s(`--확인%s`)" % (확, _조사(확, " 을", " 를"), _지금글(t), 보)
        설 = 확인값설정()
        if not t["값"]:
            return None if not 수 else 다름
        if len(t["값"]) == 1:                          # 값이 하나인 줄은 종전대로(같은 값을 되풀이해 적어도 받는다)
            return None if (수 and all(_같은수(a, t["값"][0], 설) for a in 수)) else 다름
        # 고침 32회(대한유화 N18-2 E-집합). 값이 여럿이면 자리 차례대로 하나씩 견준다(「0.01, 0.03」 처럼 기간 값과 TV 를 뒤바꾸면 다르다)
        if len(수) == len(t["값"]) and all(_같은수(a, b, 설) for a, b in zip(수, t["값"])):
            return None
        if len(수) == len(t["값"]) and _순서만다름(수, t["값"], 설):
            # 고침 33회(판정 19회차 에스원). 같은 수를 다른 차례로 적은 것을 반올림으로 설명하지 않는다
            말 = t.get("자리말") or []
            return ("확인 값 「%s」%s 지금 값과 같은 수이나 순서가 다르다. 자리 차례(%s)대로 적는다. " % (
                확, _조사(확, " 은", " 는"), " · ".join(말) if len(말) == len(t["값"]) else "가정 칸 차례")) + 다름
        return _반올림글(확, t, 설) + 다름
    빔말 = [_붙임(w) for w in (확인값설정().get("비움말") or ["비움"]) if isinstance(w, str) and _붙임(w)]
    if g == "구조":
        # 고침 32회. 가정 구조 칸(문자 값). 빈 칸은 비움말, 수는 수로 견준다
        if t["값"] is None:
            return None if _붙임(확) in 빔말 else 다름
        if isinstance(t["값"], (int, float)):
            수 = _확인수들(확)
            return None if (수 and len(수) == 1 and _같은수(수[0], float(t["값"]), 확인값설정())) else 다름
        return None if _붙임(확) == _붙임(t["값"]) else 다름
    쌍 = []
    for 조 in [c.strip() for c in re.split(r"[,;/]", 확) if c.strip()]:
        m = re.match(r"^(?:13번\s*)?0*(\d+)\s*[=:]\s*(.+)$", 조)
        쌍.append((m.group(1), _붙임(m.group(2))) if m else (None, _붙임(조)))
    if g == "원가대응":
        # 비움말은 어느 말로 적어도 첫 말과 같다(「7=빈칸」 = 「7=비움」)
        지 = {n: (빔말[0] if 빔말 and _붙임(v) in 빔말 else _붙임(v)) for n, v in t["줄"].items()}
        받 = {n: (빔말[0] if 빔말 and v in 빔말 else v) for n, v in 쌍 if n}
        return None if (받 == 지 and len(쌍) == len(받)) else 다름
    if t.get("스위치"):
        칸, 지금 = t["스위치"][0], t["스위치"][1]
        어 = _스위치어긋남(t, x)
        if 어:
            return 어
        if len(쌍) == 1 and 쌍[0][1] == _붙임(지금) and (쌍[0][0] is None):
            return None
        if len(쌍) == 1 and _붙임(확).replace(":", "=") == _붙임("%s=%s" % (칸, 지금)):
            return None
        return 다름
    안읽 = _사유재료.get("엔진안읽음") or set()
    분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    for n, v, _w in t["행"]:
        # 고침 33회(판정 19회차 R19-1). 분류 칸 글이 분류 이름과 정확히 같지 않으면(엔진은 앞머리만 읽음) 확인 값을 견주지 않는다(줄 분류칸글)
        원 = (_사유재료.get("소비처") or {}).get(n)
        if isinstance(원, str) and 원 and _분류칸행(n) and not _분류칸정확(원):
            return ("13번 %s 의 분류 칸(%s) 글 「%s」%s 분류 이름과 정확히 같지 않다(엔진은 %s). 어떤 확인으로도 닫지 않는다. "
                    "칸에 분류 이름 하나만 적고 다시 돌린다(줄 분류칸글:%s)" % (n, _칸말(n), _분류칸정리(원)[:30], _조사(_분류칸정리(원)[:30], "이", "가"),
                                                             ("「%s」%s 읽음" % (v, _으로(v))) if v else "분류로 읽지 않음", n))
        어 = (_사유재료.get("어긋남") or {}).get(n)
        if 어 and _분류칸행(n):
            # 고침 34회(판정 20회차 N20-1). 엔진이 읽는 칸은 비었으나 워크북에는 다른 값이 보인다. 엔진 기본 분류로 확인해도 워크북과 어긋난 채 닫힌다
            return ("13번 %s 의 분류 칸: %s. 엔진은 빈 칸으로 읽으나 워크북 13번에는 %s 보인다. 어떤 확인으로도 닫지 않는다. "
                    "엔진이 읽는 칸에 분류 이름 하나만 적거나 빈 키 · 글이 아닌 값을 지우고 다시 돌린다(줄 분류칸글:%s)" % (n, 어["말"], 어["워크북이"], n))
    for n, v, _w in t["행"]:
        if n in 안읽 and v and v != 분 and (_사유재료.get("소비처") or {}).get(n):
            return ("13번 %s %s 엔진이 가정 소비처를 읽지 않는 행(9번이 회전일수로 굴림)인데 %s 「%s」%s 적었습니다. 적은 분류가 엔진에 닿지 않습니다. "
                    "어떤 확인으로도 닫지 않는다. %s 지우거나 「%s」%s 고치고 다시 돌린다"
                    % (n, _은는수(n), _칸말(n, " 에", "에"), v, _조사(v, "을", "를"), _칸말(n, " " + _을를수(n), "을"), 분, _으로(분)))
    빈 = [n for n, v, _w in t["행"] if not v and n not in 안읽]
    if 빈:
        return ("13번 %s%s %s어 확인할 지금 값이 없습니다. %s 분류를 적고 다시 돌린다"
                % (" · ".join(빈), _조사(빈[-1], " 은", " 는"), _빈말(빈), _빈칸들(빈)))
    지 = {n: _붙임(분 if n in 안읽 else v) for n, v, _w in t["행"]}
    if len(지) == 1 and len(쌍) == 1 and (쌍[0][0] in (None,) + tuple(지)):
        return None if 쌍[0][1] == list(지.values())[0] else 다름
    받 = {n: v for n, v in 쌍 if n}
    return None if (받 == 지 and len(쌍) == len(받)) else 다름


def _빈칸들(빈, 소조=" 에", 원조="에"):
    """고침 33회(대한유화 1616597898). 분류가 빈 행 모두의 분류 칸 이름(「가정 `소비처.52` · 가정 `소비처.53` 에」). 첫 행만 적던 것.
    칸 이름은 `_칸말`(소비처 칸, 없으면 원천근거 넷째 칸), 조사는 끝 칸에만 붙인다."""
    return " · ".join([_칸말(n) for n in 빈[:-1]] + [_칸말(빈[-1], 소조, 원조)])


def _스위치어긋남(t, x):
    """고침 32회(제일기획 N18-1 · int30 동작). 스위치에 걸린 행인데 가정 소비처에 스위치가 거는 분류와 다른 분류를 적었으면 엔진이 그 분류를 읽지 않는다.
    그 거절 글(어떤 확인으로도 닫지 않는다), 아니면 None. 장부를 다시 돌릴 때도 같은 길이라 이미 닫힌 줄도 다시 연다."""
    if not t.get("스위치"):
        return None
    칸, 지금 = t["스위치"][0], t["스위치"][1]
    r = _원천행(x) or {}
    분류어 = sorted((w for w in 정렬설정()[1].get("스위치분류어") or [] if isinstance(w, str) and w), key=len, reverse=True)
    적 = next((w for w in 분류어 if isinstance(r.get("적은"), str) and r["적은"].startswith(w)), None)
    분 = t["행"][0][1] if t.get("행") else None
    if not (적 and 적 != 분):
        return None
    n = t["행"][0][0] if t.get("행") else (x or {}).get("번호")
    return ("이 줄은 스위치 「%s」 에 걸려 엔진이 %s 분류(「%s」)를 읽지 않습니다(지금 스위치 「%s」, %s). 어떤 확인으로도 닫지 않는다. "
            "%s 지우거나 스위치가 거는 분류로 고치거나, 스위치 값을 바꾸고 다시 돌린다"
            % (칸, _칸말(n, " 의", "의"), 적, 지금, ("엔진이 「%s」 쪽으로 읽음" % 분) if 분 else "어디에도 안 닿음", _칸말(n, " 를", "을")))


def _주어미루기(s, 설, x, t=None):
    """고침 43회(판정 29회차 J29-3). 문장 끝이 미루기 서술(「검토 중이다 · 검토하고 있다 · 회신 전이다」, 판단값 `넘긴몫까닭경보.가림.주어미루기.서술꼴`)인
    문장은 그 서술 바로 앞의 주어 · 목적어로 가른다. 이 행 · 이 줄의 행 번호 · 지금 값 · 가정 번호 · 수(단위 · 소수) · 자기 말(`자기말`)이거나
    주어가 없으면 이 줄의 결정을 미룬 말이라 (그 조각, s) 를 돌려 거절하게 한다. 다른 행(「13번 46 은 · 회사는 13번 46 을」)이 주어면 그 문장을 빼고,
    다른 대상(「법령 세율은」)이면 남은 글에 결정 말(`가림.이견미결.결정꼴`)이 있을 때만 뺀다. (None, 뺀 글)."""
    설2 = _가림설정().get("주어미루기")
    if not (isinstance(설2, dict) and isinstance(설2.get("서술꼴"), str) and 설2["서술꼴"]):
        return None, s
    try:
        if t is None:
            t = _구조대상(설, x, s)
    except Exception:                                   # noqa: BLE001
        t = None
    t = t or {}
    행들 = {"%s" % n for n, _v, _w in (t.get("행") or [])}
    값들 = [v for v in (t.get("값") or []) if isinstance(v, (int, float))]
    자기 = [w for w in 설2.get("자기말") or [] if isinstance(w, str) and w]
    행위 = [w for w in 설2.get("행위자말") or [] if isinstance(w, str) and w]
    지시 = 설2.get("받는지시꼴")
    결 = _이견설정().get("결정꼴")
    s0 = s
    영자 = 설2.get("영어자기행꼴")                       # 고침 46회(판정 32회차 V32-2). 「13 row <이 행 번호> pending · still under review · TBC」 는 이 줄의 미루기다
    try:
        for q in (re.finditer(영자, s) if isinstance(영자, str) and 영자 else []):
            if any(q.groupdict().get(k) and q.group(k).lstrip("0") in {w.lstrip("0") for w in 행들} for k in ("n", "m")):
                return re.sub(r"\s+", " ", q.group(0)).strip()[:40], s0
        if 행들 and isinstance(영자, str) and 영자:     # 고침 47회(판정 33회차 X33-2). 다른 행만 든 「13 row 39 pending」 은 그 행의 미루기다. 미루기 판별에서 뺀다
            def _뺌(q):
                앞, 뒤 = q.string[max(0, q.start() - 24):q.start()], q.string[q.end():q.end() + 16]
                if re.search(r"(?i)this\s+(?:row|line|account|item)\s*(?:and|&|,)\s*(?:13\s+)?$", 앞) or re.match(r"(?i)\s*(?:and|&|,)\s*this\s+(?:row|line)", 뒤):
                    return q.group(0)
                if not re.search(r"(?:^|[;:,.]|(?<![A-Za-z])and|[가-힣])\s*(?:13\s*)?$", q.string[:q.start()]):
                    return q.group(0)                   # 「moved to 13 row 43 pending reply」 처럼 절 머리가 아닌 다른 행은 이 줄 결정의 미루기다
                return " "
            s = re.sub(영자, _뺌, s)
    except re.error:
        pass
    절 = 설2.get("절끝꼴")                               # 고침 44회(M30-2). 「검토 중이고 13번 37 은 …」 의 절 끝도 문장 끝으로 본다
    if isinstance(절, str) and 절:
        try:
            s = re.sub(절, "다.", s)
        except re.error:
            pass
    문들 = [w for w in re.split(r"(?<=[;!?\n])|(?<=\.)(?!\d)", s)]
    남 = list(문들)
    for i, 문 in enumerate(문들):
        try:
            m = re.search(설2["서술꼴"], 문)
        except re.error:
            return None, s0
        if not m:
            continue
        나 = _주어나열미룸(문[:m.start()], 설2, 행들, 값들, "".join(남[:i] + 남[i + 1:]))       # 고침 44회(M30-2). 「이 행과 13번 46 은 검토 중이다」 의 나열 주어
        if 나 is True:
            return re.sub(r"\s+", " ", 문.strip())[:40], s0
        if 나 is False:
            남[i] = " "
            continue
        앞 = re.split(r",", 문[:m.start()])[-1]
        주 = re.search(r"(?P<n>(?:[^\s,]+\s+){0,2}?[^\s,]+?)\s*(?P<j>은|는|이|가|을|를)\s*(?:아직\s*|현재\s*|지금\s*|여전히\s*)?$", 앞)
        조각 = re.sub(r"\s+", " ", 문.strip())[:40]
        if not 주:
            return 조각, s0
        n = 주.group("n").strip()
        if (any(w in n for w in 자기) or re.search(r"(?<![A-Za-z])[AR]-\d", n)
                or (주.group("j") in ("은", "는", "이", "가") and any(n == w or n.endswith(" " + w) for w in 행위))):
            return 조각, s0                             # 행위자(「회사가 검토 중이다」)만 있고 대상이 없으면 이 줄이 대상이다
            return 조각, s0
        수들 = list(re.finditer(r"(?P<r>13번\s*)?(?P<v>-?\d[\d,]*(?:\.\d+)?)\s*(?P<u>%p|%|bp|일|배)?", n))
        다꼴 = 설2.get("다른문장행꼴")                   # 고침 45회(Q31-2). 행이 둘 이상인 줄의 다른 문장 「13번 37 은 검토 중이다」 는 이 줄 결정을 막지 않는다
        나머지 = "".join(남[:i] + 남[i + 1:])
        if (isinstance(다꼴, str) and 다꼴 and len(행들) > 1 and re.search(다꼴, 문[:m.start()])
                and isinstance(결, str) and 결 and (re.search(결, 나머지) or re.search(결, 문[:m.start()])
                                                  or re.search(설2.get("절결정꼴") or "(?!)", 문[:m.start()]))
                and not (isinstance(지시, str) and 지시 and re.search(지시, "".join(남[i + 1:])))):
            남[i] = " "
            continue
        if 수들:
            다른 = True
            for q in 수들:
                v = q.group("v").replace(",", "")
                if q.group("r"):
                    if v.lstrip("0") in 행들 or v in 행들:
                        다른 = False
                    continue
                if q.group("u") or "." in v or v.startswith("-") or v in 행들 or len(v) > 3:
                    다른 = False
                    continue
                if any(abs(float(v) - c) < 1e-9 or abs(float(v) - c * 100) < 1e-9 for c in 값들):
                    다른 = False
            if not 다른 or (isinstance(지시, str) and 지시 and re.search(지시, "".join(남[i + 1:]))):
                return 조각, s0                         # 「13번 53 은 검토 중이다. 이 행도 마찬가지다」 는 이 행도 미룬 말이다
            남[i] = " "
            continue
        나머지 = "".join(남[:i] + 남[i + 1:])
        if isinstance(결, str) and 결 and re.search(결, 나머지):
            남[i] = " "
            continue
        return 조각, s0
    return None, "".join(남)


def _주어나열미룸(앞, 설2, 행들, 값들, 남글=""):
    """고침 44회(판정 30회차 M30-2). 미루기 서술 앞 주어가 나열(판단값 `가림.주어미루기.나열꼴`)이면 항마다 본다. 이 행 · 이 줄 행 번호 · 지금 값 · 단위 수가
    끼면 참(이 줄의 미루기), 모두 다른 행이면 거짓(그 문장을 뺀다), 나열이 아니면 None(종전 길).
    고침 46회(판정 32회차 V32-2). 거꾸로 짠다: 나열 잇말(`넓은나열잇말`, 과 · 와 · 및 · 쉼표 · 이나 · 또는 · 그리고 · 이랑 · 하고 · 을 포함한)로 나눈 항 가운데
    행 번호 꼴(`행번호항꼴`, 13번 N · N번 행 · 행 N · row N)이 아닌 항은 모두 이 행 쪽이다. 다만 자기 말(`자기항꼴`, 이 행 · 해당 행 · 본 행 · 이 계정 · 지금 값)이 아닌 항은
    다른 문장이 이 행을 주어로 결정을 적었으면(`이행결정꼴`) 이 행 쪽으로 보지 않는다(「사업보고서와 13번 46 은 검토 중이다. 이 행은 … 확정했다」)."""
    넓 = _주어나열넓게(앞, 설2, 행들, 남글)
    if 넓 is not None:
        return 넓
    꼴, 항 = 설2.get("나열꼴"), 설2.get("나열항꼴")
    if not (isinstance(꼴, str) and 꼴 and isinstance(항, str) and 항):
        return None
    try:
        m = re.search(꼴, 앞)
        if not m:
            return None
        for q in re.finditer(항, m.group("list")):
            w = re.sub(r"\s+", " ", q.group(0)).strip()
            if w.startswith("이"):
                return True
            r = re.match(r"(13번\s*)?(-?\d[\d,]*(?:\.\d+)?)\s*(%p|%|bp|일|배)?$", w)
            if not r:
                return True
            v = r.group(2).replace(",", "")
            if r.group(1):
                if v.lstrip("0") in 행들 or v in 행들:
                    return True
                continue
            if r.group(3) or "." in v or v.startswith("-") or v in 행들 or len(v) > 3:
                return True
            if any(abs(float(v) - c) < 1e-9 or abs(float(v) - c * 100) < 1e-9 for c in 값들):
                return True
        return False
    except (re.error, ValueError):
        return None


def _주어나열넓게(앞, 설2, 행들, 남글=""):
    """고침 46회(판정 32회차 V32-2). `_주어나열미룸` 의 넓은 판별. 행 번호 항이 하나라도 낀 나열만 본다(없으면 None, 종전 길).
    자기 항 · 이 줄 행 번호 항이 있으면 참, 나머지 비행 항이 있으면 참(이행결정꼴이 남은 글에 있으면 그 항은 넘김), 모두 다른 행이면 거짓."""
    잇, 행꼴, 자꼴 = 설2.get("넓은나열잇말"), 설2.get("행번호항꼴"), 설2.get("자기항꼴")
    if not all(isinstance(w, str) and w for w in (잇, 행꼴, 자꼴)):
        return None
    try:
        m = re.search(r"(?P<subj>[^,.;!?\n]*?(?:(?:,|·)\s*[^,.;!?\n]*?)*)\s*(?:은|는|이|가|을|를|도)\s*(?:아직\s*|현재\s*|지금\s*|여전히\s*|모두\s*|둘\s*다\s*|셋\s*다\s*)?$", 앞)
        if not m:
            return None
        주 = m.group("subj").strip()
        제 = 설2.get("제외머리꼴")                         # 고침 47회(X33-2). 「이 행을 빼고 13번 46 과 13번 53 은」 의 제외 말은 나열 항이 아니다
        if isinstance(제, str) and 제:
            주 = re.sub(제, " ", 주).strip()
        주 = re.sub(r"^.*?(?:는|은)\s+(?=(?:이|해당|본|위|그|13번|\d))", "", 주) if re.search(r"(?:는|은)\s", 주) else 주
        주 = re.sub(r"^.*(?<![가-힣])(?:중|가운데)\s+", "", 주)   # 「이 행과 13번 46 중 13번 46 은」 은 고른 항만 주어다
        조각 = re.split("(%s)" % 잇, 주)                  # 뒤에서부터 모은다. 쉼표 앞 항은 행 번호 · 자기 항일 때만 나열로 본다(「주석 7 장기금융리스채권, 13번 43, 13번 46 은」)
        항들 = []
        for k in range(len(조각) - 1, -1, -2):
            w = (조각[k] or "").strip()
            if not w:
                continue
            if 항들 and k + 1 < len(조각) and re.fullmatch(r"\s*[,·]\s*", 조각[k + 1] or "") and not (re.fullmatch(행꼴, w) or re.match(자꼴, w)):
                break
            항들.insert(0, w)
        if len(항들) < 2:
            return None
        행항 = [w for w in 항들 if re.fullmatch(행꼴, w)]
        if 행항:                                        # 고침 47회(X33-2). 행 번호 항 뒤의 맨 수(「13번 43 이나 46 · 13번 46 · 47」)도 행 번호 항이다
            항들 = [("13번 " + w) if re.fullmatch(r"\d{1,3}", w) else w for w in 항들]
            행항 = [w for w in 항들 if re.fullmatch(행꼴, w)]
        if not 행항:                                    # 행 번호 항이 없으면 자기 항(「이 행과 그 행 · 이 행 및 다른 행」)이 낄 때만 이 행 쪽
            return True if any(re.match(자꼴, w) for w in 항들) else None
        결 = 설2.get("이행결정꼴")
        이결 = bool(isinstance(결, str) and 결 and re.search(결, 남글 or ""))
        참 = False
        for w in 항들:
            q = re.fullmatch(행꼴, w)
            if q:
                n = next((g for g in q.groups() if g), "")
                if n.lstrip("0") in {r.lstrip("0") for r in 행들}:
                    return True
                continue
            if re.match(자꼴, w):
                return True
            출 = _이행주어설정().get("출처꼴")             # 고침 47회(판정 33회차 X33-2). 행 번호 꼴이 아닌 항은 출처 명사만 빼고 이 행 쪽이다
            if isinstance(출, str) and 출:
                if not re.search(출, w):
                    return True
                continue
            if not 이결:
                참 = True
        return 참
    except re.error:
        return None


_지난반대꼴 = r"동의하지\s*(?:는\s*)?(?:않았|못했)|(?i:\bdid\s+not\s+(?:agree|consent)\b|\bdidn't\s+(?:agree|consent)\b)"
_지난반대글 = ("까닭 글의 「%s」 는 지난 반대를 적었는데 그 뒤에 그 반대를 받는 해소 마디(동의했다 · 철회됐다 · 해소됐다)가 없습니다. "
             "「X 로 확정했다」 만으로는 반대가 풀렸다고 보지 않습니다(판단값 `넘긴몫까닭경보.가림.마디끝`). 반대가 풀렸으면 그렇게 적고, "
             "반대가 남은 채 정했으면 줄을 열어 두거나 사람이 확인 값으로 닫습니다")
_마디줄 = {"x": None, "t": None}                                    # 고침 50회(C36-2). 마디 판별이 보는 줄(이 줄 이름 맞대기). 부르는 쪽이 넣고 끝나면 비운다


def _줄이름들(x, 행들=(), t=None):
    """고침 50회(판정 36회차 C36-2). 이 줄의 계정 · 행 이름(띄어쓰기 뺌)과 다른 행 이름. 이 줄 이름은 줄 글 머리 이름(「13번 N 이름(괄호):」 ·
    「N 이름(」 · 「이름.」 · 「이름:」), 줄 글의 「」 안 이름, 줄 번호(R-161), 이 줄 행의 가정 행 이름 표(`_사유재료["행"]`), 구조 값의 지금 분류 이름.
    다른 행 이름은 행 이름 표의 다른 행 이름. (이 줄 이름 집합, 다른 행 이름 집합)."""
    이, 다 = set(), set()
    글 = "%s" % ((x or {}).get("글") or "")
    m = re.match(r"\s*(?:13번\s*)?(\d{1,3})?\s*([가-힣A-Za-z][가-힣A-Za-z0-9 \-]{1,30}?)\s*(\([^()]{1,12}\))?\s*[:(.]", 글)
    if m:
        이.add(_붙임(m.group(2)) + (_붙임(m.group(3)) if m.group(3) and re.fullmatch(r"\((?:유동|비유동|단기|장기|current|noncurrent|non-current)\)", m.group(3).strip(), re.I) else ""))
        if m.group(1):
            행들 = tuple(행들) + (m.group(1),)
    든 = {_붙임(w) for w in re.findall(r"「([^「」]{2,30})」", 글[:400])}
    if len(든) == 1:
        이 |= 든                                         # 줄 글에 든 항목이 하나면 그 이름이 이 행이다. 여럿이면 각각은 이 행의 한 부분이다
    if (x or {}).get("번호"):
        이.add(_붙임((x or {}).get("번호")))
    표 = _사유재료.get("행") or {}
    내 = {("%s" % n).lstrip("0") for n in 행들}
    for n, ws in 표.items():
        (이 if ("%s" % n).lstrip("0") in 내 else 다).update(_붙임(w) for w in ws or [] if len(_붙임(w)) >= 2)
    for r in ((t or {}).get("행") or []) if isinstance(t, dict) else []:
        if isinstance(r, (list, tuple)) and len(r) > 1 and isinstance(r[1], str) and r[1]:
            이.add(_붙임(r[1]))
    for n, ws in (_사유재료.get("행구성") or {}).items():
        if ("%s" % n).lstrip("0") not in 내:
            다.update(_붙임(w) for w in ws or [] if len(_붙임(w)) >= 2)   # 고침 51회(E37-1). 다른 행에 구획 자동 배치된 구성 이름도 다른 행 이름이다
    다.update(w for w in _줄명세이름() if len(w) >= 2)    # 고침 51회(E37-1). 12번 칸 이름(재고자산회전일수)도 다른 이름이다. 이 줄 이름은 아래에서 뺀다
    이 = {w for w in 이 if len(w) >= 2}
    return 이, {w for w in 다 if len(w) >= 2} - 이


def _영어대상이름(w, 설=None):
    """고침 51회(E37-1). 영어 해소 마디의 계정 이름(「the dispute on trade payables · the other financial liabilities (current) dispute」).
    판단값 `마디끝.영어대상이름꼴`(이름 묶음 n) · `영어대상아님꼴`(this row · auditor · company 따위 이름이 아닌 말). 없으면 None."""
    설 = 설 if 설 is not None else _마디끝설정()
    아님 = 설.get("영어대상아님꼴") if isinstance(설.get("영어대상아님꼴"), str) else None
    for 꼴 in 설.get("영어대상이름꼴") or []:
        try:
            for m in re.finditer(꼴, w):
                n = re.sub(r"\s+", " ", m.group("n")).strip()
                if n and not (아님 and re.search(아님, n)):
                    return n
        except (re.error, IndexError):
            continue
    return None


def _이름정규(n, 설=None):
    """고침 51회(판정 37회차 E37-1). 계정 이름을 (바탕, 갈래 집합)으로 맞춘다. 띄어쓰기 · 「의」 를 빼고, 끝 괄호의 갈래 말과
    앞말 갈래(판단값 `마디끝.이름갈래꼴`, 유동성 · 유동 · 비유동 · 장기 · 단기)를 속성으로 뗀다. 갈래 말이 아닌 괄호는 이름에 남긴다."""
    설 = 설 if 설 is not None else _마디끝설정()
    갈꼴 = 설.get("이름갈래꼴") if isinstance(설.get("이름갈래꼴"), dict) else {}
    n = _붙임(n).replace("의", "")
    갈 = set()

    def 갈래(w):
        for k, v in 갈꼴.items():
            try:
                if isinstance(v, str) and v and re.fullmatch(v, w):
                    return k
            except re.error:
                continue
        return None
    for _ in range(3):
        q = re.search(r"\(([^()]+)\)$", n)
        g = 갈래(q.group(1)) if q else None
        if not g:
            break
        갈.add(g)
        n = n[:q.start()]
    for _ in range(3):
        m = next(((k, re.match(r"(?:%s)" % v, n)) for k, v in 갈꼴.items() if isinstance(v, str) and v and re.match(r"(?:%s)" % v, n)), None)
        if not m or len(n) - m[1].end() < 2:
            break
        갈.add(m[0])
        n = n[m[1].end():]
    if not 갈:                                          # 이름 안의 갈래(「기타유동부채」 의 유동, 「기타비유동부채」 의 비유동)
        안 = []
        for k, v in 갈꼴.items():
            try:
                안 += [(len(m.group(0)), k) for m in re.finditer(v, n)] if isinstance(v, str) and v else []
            except re.error:
                continue
        if 안:
            return n, {max(안)[1]}                      # 긴 갈래 말이 먼저(「비유동」 안의 「유동」 을 갈래로 읽지 않는다)
    return n, 갈


def _이름판정(식, 행들=(), t=None):
    """고침 50회(C36-2) · 51회(판정 37회차 E37-1). 해소 마디의 다툼 꾸밈(`_다툼수식`)이 계정 이름이면 가정 행 이름 표와 맞대 「이 행」 · 「다른 행」 을 가른다.
    포함 관계로 맞대지 않는다. 띄어쓰기를 뺀 이름이 다른 행 이름 · 구성 이름과 같으면 다른 행, 이 줄 이름과 같으면 이 행이다. 그다음 갈래(유동 · 비유동,
    괄호든 앞말이든)를 속성으로 뗀 바탕과 갈래가 이 줄 이름과 같고 다른 행 이름과 같지 않을 때만 이 행이다. 갈래를 적지 않은 이름은 바탕이 같은 다른 행이
    있으면 이 행이 아니다. 이 줄 이름을 품고 더 붙은 이름(「기타유동부채 중 선수수익」)과 이 줄 이름의 일부(「급여부채」)는 이 행 전체가 아니라 다른 행으로 본다(미결 유지).
    「이 약정 · 그 채무」 처럼 지시어 뒤 낱말이 이 줄 이름 안에 들면 이 행이다. 영어 이름은 영문 행 이름 표가 없어 이 행으로 보지 않는다. 못 가르면 None."""
    x = _마디줄.get("x")
    if not 식 or not isinstance(x, dict):
        return None
    이, 다 = _줄이름들(x, 행들, t if t is not None else _마디줄.get("t"))
    설 = _마디끝설정()
    f = _붙임(식)
    if re.search(r"몫|일부|부분|(?i:portion|part)", f):
        return None                                     # 「선수수익 몫 이견」 은 이 행의 한 부분이다
    if f in 이:
        return "이 행"                                  # 줄 번호(R-161) · 이름 그대로
    꼬 = 설.get("이름꼬리말꼴") if isinstance(설.get("이름꼬리말꼴"), str) and 설.get("이름꼬리말꼴") else r"(?:분류|쟁점|관련|처리|건|문제|판단)+"
    f2 = re.sub(r"(?:%s)$" % 꼬, "", f)
    f2 = re.sub(r"^(?:13번)?\d{1,3}(?:번행|행)?(?=[가-힣A-Za-z])", "", f2)
    후보 = [w for w in dict.fromkeys((f, f2)) if len(w) >= 2]
    if not 후보 or not re.search(r"[가-힣A-Za-z]{2}", f2):
        return None
    if any(w in 다 for w in 후보):
        return "다른 행"
    if any(w in 이 for w in 후보):
        return "이 행"
    tt = t if t is not None else _마디줄.get("t")
    분 = {_붙임(r[1]) for r in ((tt or {}).get("행") or []) if isinstance(r, (list, tuple)) and len(r) > 1 and isinstance(r[1], str) and r[1]}
    if f != f2 and len(f2) >= 2 and any(n.startswith(f2) for n in 분):
        return "이 행"                                  # 「비영업 분류 이견」 은 이 행의 지금 분류(비영업자산)를 두고 한 다툼이다
    조 = [w for w in re.split(r"\s*(?:와|과|및|,|·)\s+|\s+(?:및)\s+", 식.strip()) if w.strip()]
    if len(조) > 1:
        판 = [_이름판정(w, 행들, t) for w in 조]
        if "이 행" in 판:
            return "이 행"                              # 「매입채무회전일수와 재고자산회전일수 이견은 모두」 는 이 행 이름을 든 나열이다
        return "다른 행" if "다른 행" in 판 else None
    지 = re.match(r"^\s*(?:이|그|해당|본)\s+(\S.*)$", 식.strip())
    if 지:
        w = re.sub(r"(?:%s)$" % 꼬, "", _붙임(지.group(1)))
        if len(w) >= 2 and re.search(r"[가-힣]", w) and any(w in n for n in 이) and not any(w in n for n in 다):
            return "이 행"                              # 「이 약정 이견」 의 약정은 이 줄 이름(공급자금융약정) 안의 낱말이다
    if not re.search(r"[가-힣]", f2):
        return None                                     # 영어 이름은 영문 행 이름 표가 없다
    판 = [_이름바탕판정(w, 이, 다, 설) for w in 후보]     # 꼬리말을 떼기 전 이름과 뗀 이름을 모두 맞댄다
    return "이 행" if "이 행" in 판 else ("다른 행" if "다른 행" in 판 else None)


def _이름바탕판정(f2, 이, 다, 설):
    """고침 51회(E37-1). 갈래를 속성으로 뗀 바탕으로 이름 하나를 이 줄 이름 · 다른 행 이름과 맞댄다(`_이름판정` 의 뒤 절반)."""
    qb, qg = _이름정규(f2, 설)
    if len(qg) > 1:
        return "다른 행"                                # 「유동성 장기금융리스채권」 처럼 갈래가 엇갈리면 이 행 이름이 아니다

    def 맞(n):
        nb, ng = _이름정규(n, 설)
        if nb != qb:
            return False
        if qg and ng:
            return "같음" if qg == ng else "갈래다름"
        if qg and not ng:
            return "다른갈래없음"                       # 갈래를 적었는데 그 이름은 갈래가 없다
        return "같음"
    이맞 = [n for n in 이 if 맞(n) in ("같음", "다른갈래없음")]
    갈 = any(맞(n) == "갈래다름" for n in 이)
    다맞 = [n for n in 다 if 맞(n) == "같음"]           # 갈래를 적지 않은 이름(「기타지급채무 · 차입금」)은 바탕이 같은 다른 행이 있으면 이 행이 아니다
    if 이맞 and not 다맞:
        return "이 행"
    if 이맞 or 다맞 or 갈:
        return "다른 행"
    이바 = [nb for nb, _g in (_이름정규(n, 설) for n in 이)]
    if len(qb) >= 2 and any(nb != qb and nb in qb for nb in 이바):
        return "다른 행"                                # 이 줄 이름을 품고 더 붙은 이름(「기타유동부채 중 선수수익」)은 이 행의 일부다
    if len(qb) >= 3 and any(qb in nb and (not qg or qg == ng) for nb, ng in (_이름정규(n, 설) for n in 이)):
        다바 = [nb for nb, _g in (_이름정규(n, 설) for n in 다)]
        if any(qb in nb for nb in 다바):
            return "다른 행"                            # 이 줄 이름의 일부(「급여부채 · 회전일수」)를 다른 행 · 다른 칸 이름도 가진다
        return "이 행"                                  # 이 줄만 가진 일부 이름(「장기종업원급여 · 공급자금융」)
    if any(qb == _이름정규(n, 설)[0] for n in 이):
        return "다른 행"                                # 바탕은 같으나 갈래를 다르게 적은 이름
    return None


def _마디끝설정():
    """고침 48회(판정 34회차 X34-0). 판단값 `넘긴몫까닭경보.가림.마디끝`({값, 뜻, 근거}). 없으면 빈 사전(종전대로 본다)."""
    v = _가림설정().get("마디끝")
    if isinstance(v, dict) and isinstance(v.get("값"), dict):
        return v["값"]
    return {}


def _마디꼴(설, 키):
    v = 설.get(키)
    return v if isinstance(v, str) and v else None


def _마디나눔(s, 설):
    """고침 48회(X34-0). 글을 문장(. ; ! ? 줄바꿈)으로, 문장을 마디(잇는 어미 「고 · 며 · 나 · 지만 · 되 · 는데」, 쉼표)로 나눈다.
    잇는 어미는 앞 마디에 붙여 둔다(판단값 `마디끝.문장나눔꼴` · `마디나눔꼴`). [(문장 번호, 마디 글)]."""
    문꼴 = _마디꼴(설, "문장나눔꼴") or r"(?<=[;!?\n])|(?<=\.)(?!\d)"
    마꼴 = _마디꼴(설, "마디나눔꼴")
    낸 = []
    for i, 문 in enumerate(re.split(문꼴, s)):
        if not 문.strip():
            continue
        자 = [0] + ([m.end() for m in re.finditer(마꼴, 문)] if 마꼴 else []) + [len(문)]
        for a, b in zip(자, 자[1:]):
            w = 문[a:b].strip()
            if w:
                낸.append((i, w))
    return 낸


def _마디끝글(w, 설):
    """마디 끝 판별에 쓰는 글. 끝 괄호(출처 · 날짜)와 끝 부호를 걷는다."""
    v = w
    for _ in range(3):
        v2 = re.sub(r"\s*\([^()]*\)\s*$", "", v)
        v2 = re.sub(r"[\s.;,!:]+$", "", v2)
        if v2 == v:
            break
        v = v2
    return v


def _마디규칙(w, 끝, 규칙들, 설, 완료=False):
    """규칙 목록(판단값 `마디끝.열림`)에서 마디 w 에 서는 첫 규칙. 규칙은 {이름, 꼴, 대상꼴?, 막는꼴?, 앞막는꼴?, 끝만?, ㄹ받침?, 완료뒤막음?}.
    꼴 바로 뒤가 `열림뒤막는꼴`(「필요 없이 · 지 않고」)이거나 바로 앞이 규칙의 앞막는꼴(「안은 · 의견은」 받지 않았다)이면 그 자리는 열림이 아니다.
    대상꼴이 있으면 그 꼴이 마디에 있을 때만, 막는꼴이 마디에 있으면 서지 않는다. 완료뒤막음이 참인 규칙(다시 볼 예정 · 다음 분기)은 앞 마디가 확정
    완료(`완료꼴`)를 말했으면 서지 않는다. (이름, 조각) 또는 None."""
    막 = _마디꼴(설, "열림뒤막는꼴")
    for r in 규칙들 or []:
        if not (isinstance(r, dict) and isinstance(r.get("꼴"), str) and r["꼴"]):
            continue
        글 = 끝 if r.get("끝만") else w
        try:
            if r.get("대상꼴") and not re.search(r["대상꼴"], w):
                continue
            if r.get("막는꼴") and re.search(r["막는꼴"], w):
                continue
            if r.get("완료뒤막음") and 완료:
                continue
            if r.get("사실받음") and _사실마디(w, 설):        # 고침 49회(A35-4). 사업 사실(매출 · 지급 · 보유 · 계약)의 진행 · 미래형은 까닭 사실이다
                continue
            for m in re.finditer(r["꼴"], 글):
                if r.get("사실받음"):
                    앞잇 = list(re.finditer(r"(?:고|며|으며|지만|는데)\s+|,\s*", 글[:m.start()]))
                    if 앞잇 and _사실마디(글[앞잇[-1].end():], 설):
                        continue                        # 고침 51회(E37-6). 「동의 절차는 끝났고 계약은 이어지고 있다」 는 뒤 잇는 마디만 사업 사실로 본다
                if 막 and re.match(막, 글[m.end():]):
                    continue
                if r.get("앞막는꼴") and re.search(r["앞막는꼴"], 글[:m.start()]):
                    continue
                if r.get("ㄹ받침"):
                    c = m.groupdict().get(r["ㄹ받침"]) or ""
                    if not ("가" <= c[-1:] <= "힣" and (ord(c[-1]) - 0xAC00) % 28 == 8):
                        continue
                return r.get("이름") or "열림", m.group(0)
        except (re.error, IndexError):
            continue
    return None


def _괄호마디(마디들, 설):
    """고침 49회(판정 35회차 A35-3). 마디 안 괄호 · 대괄호 글(판단값 `마디끝.괄호마디꼴`)을 그 마디 뒤에 따로 마디로 더한다(원 마디는 그대로 둔다).
    괄호 바로 앞이 다른 행 번호(「13번 46 (검토 중)과 달리」)면 그 행을 주어로 붙여 다른 행 마디로 읽힌다. ([(문장 번호, 마디 글)], {더한 마디 자리: 걷을 원문})."""
    꼴 = _마디꼴(설, "괄호마디꼴")
    if not 꼴:
        return 마디들, {}
    낸, 원 = [], {}
    for i, w in 마디들:
        낸.append((i, w))
        try:
            for m in re.finditer(꼴, w):
                속 = (m.groupdict().get("속") or "").strip()
                if not re.search(r"[가-힣]{2}|[A-Za-z]{3}", 속):
                    continue
                앞 = re.search(r"((?:13번\s*\d{1,3}|(?i:\brow\s+\d{1,3})))\s*$", w[:m.start()])
                원[len(낸)] = m.group(0)
                낸.append((i, ("%s 은 %s" % (앞.group(1), 속)) if 앞 else 속))
        except (re.error, IndexError):
            continue
    return 낸, 원


def _사실마디(w, 설):
    """고침 49회(판정 35회차 A35-4). 마디 w 가 사업 사실(판단값 `마디끝.사실마디꼴`, 매출 · 지급 · 수령 · 보유 · 계약 · 계절성 · 만기 …)을 말하고
    결정 · 분류 · 값 · 검토 · 회신 · 동의 말(`사실막는결정꼴`)이 없으면 참. 그 마디의 진행 · 미래형은 열림이 아니라 까닭 사실이다."""
    사, 막 = _마디꼴(설, "사실마디꼴"), _마디꼴(설, "사실막는결정꼴")
    try:
        주 = _마디꼴(설, "결정대상주어꼴")                # 고침 50회(C36-3). 서술어에 가장 가까운 주어가 결정 대상(분류 · 금액 · 처리 · 비율)이면 사실이 아니다
        주들 = list(re.finditer(r"([가-힣A-Za-z]+?)\s*(?:은|는|이|가|도)(?=\s|$)", w))
        if 주 and 주들:
            끝주 = 주들[-1]
            앞글 = w[:끝주.end()]
            꼬 = _마디꼴(설, "결정대상꼬리꼴")              # 고침 51회(E37-5). 「분류 기준은 · 원가율 판단 기준은」 의 복합 명사도 결정 대상이다
            흐앞, 흐주 = _마디꼴(설, "사업흐름앞꼴"), _마디꼴(설, "사업흐름주어꼴")
            if 흐앞 and 흐주 and re.search(r"(?:%s)\s*(?:%s)\s*(?:은|는|이|가|도)$" % (흐앞, 흐주), 앞글) and \
                    not re.search(r"(?:%s)\s*(?:%s)\s*(?:은|는|이|가|도)$" % (주, 흐주), 앞글):
                pass                                    # 고침 51회(E37-6). 「매입 금액 · 고객 수 · 처리 대수」 는 사업 흐름의 양이다(「분류 금액」 은 결정 대상)
            elif re.search(r"%s$" % 주, 끝주.group(1)) or (꼬 and re.search(r"(?:%s)\s*(?:%s)\s*(?:은|는|이|가|도)$" % (주, 꼬), 앞글)):
                return False
        무 = _마디꼴(설, "사실무관구꼴")                  # 고침 51회(E37-6). 「분류와 별개로 매출은 늘 것이다」 의 분류는 결정 말이 아니다
        w막 = re.sub(무, " ", w) if 무 else w
        return bool(사 and re.search(사, w) and not (막 and re.search(막, w막)))
    except re.error:
        return False


def _다툼부정걷기(w, 설):
    """고침 49회(A35-5). 다툼 말 자체가 부정 꼴(「동의하지 않는다」, 판단값 `마디끝.다툼말부정꼴`)이면 없음 판별 전에 걷는다(「…않는다는 말은 없었다」 의 없음만 본다)."""
    꼴 = _마디꼴(설, "다툼말부정꼴")
    try:
        return re.sub(꼴, " ", w) if 꼴 else w
    except re.error:
        return w


def _사실마디걷기(s):
    """고침 49회(판정 35회차 헛 까닭경보). 결정 말을 찾기 전에 사업 사실 마디(`_사실마디`, 「잔액이 매출을 따른다 · 만기가 계속 1년 안이다」)를 걷는다."""
    설 = _마디끝설정()
    if not 설:
        return s
    try:
        for _i, w in _마디나눔(s, 설):
            끝꼴 = _마디꼴(설, "사실끝꼴")                 # 사실 서술어로 끝난 마디만 걷는다(「투자부동산은 시가 평가 대상」 의 대상은 결정 말이다)
            if _사실마디(w, 설) and not re.search(r"[A-Za-z]{3}", w) and 끝꼴 and re.search(끝꼴, _마디끝글(w, 설)):
                s = s.replace(w, " ")               # 영어 마디는 결정 말(treated as)과 사실이 한 마디에 붙어 걷지 않는다
    except (re.error, TypeError):
        pass
    return s


def _마디해소(w, 설):
    """고침 48회(X34-0). 마디 w 에 이견을 받는 해소 서술(판단값 `마디끝.해소꼴`)이 끝남으로 섰는가. 해소 말 뒤가 마디 끝(「됐다 · 됐고 · 됐음」,
    `해소끝꼴`)이어야 하고, 앞이 부분 · 미래 · 부정 말(`해소앞막는꼴`)이거나 뒤가 「는지 · 다고 · 다는 · 다면 · 지만」(`해소뒤막는꼴`)이면 해소가 아니다.
    참 · 「막힘」(해소 말이 있으나 끝남이 아님) · 거짓."""
    해 = _마디꼴(설, "해소꼴")
    if not 해:
        return False
    앞막, 뒤막, 끝꼴 = _마디꼴(설, "해소앞막는꼴"), _마디꼴(설, "해소뒤막는꼴"), _마디꼴(설, "해소끝꼴")
    막힘 = False
    for m in re.finditer(해, w):
        뒤 = w[m.end():]
        이음 = bool(_마디꼴(설, "해소이음꼴") and re.search(설["해소이음꼴"], m.group(0)))   # 「해소돼 X 로 확정했다」 의 잇는 꼴은 끝남으로 본다
        이음 = 이음 or not re.search(r"[가-힣]", m.group(0))      # 영어 과거분사(resolved on · agreed with)는 뒤에 목적어가 와도 끝남이다
        if (앞막 and re.search(앞막, w[max(0, m.start() - 16):m.start()])) or (뒤막 and re.match(뒤막, 뒤)) or (끝꼴 and not 이음 and not re.match(끝꼴, 뒤)):
            막힘 = True
            continue
        return True
    return "막힘" if 막힘 else False


def _다툼수식(w, 설):
    """고침 49회(판정 35회차 A35-1). 마디 w 의 다툼 낱말 바로 앞 꾸밈말(「세율 쟁점 · 회사 이견 · 감사인과의 이견 · 다른 행 이견」 의 앞말)을 맞춘 꼴로.
    조사 · 부사로 끝난 낱말(「회신으로 · 결국」, 판단값 `마디끝.해소수식뗌꼴`)에서 끊는다. 꾸밈이 없으면 빈 글, 다툼 낱말이 없으면 None."""
    다 = _마디꼴(설, "다툼말")
    if not 다:
        return None
    w = re.sub(r"(?<=[가-힣A-Za-z0-9])\s+(?=\([^()]{1,12}\))", "", w)   # 고침 51회(E37-1). 「기타금융부채 (비유동)」 의 띄운 괄호도 이름에 붙인다
    m = re.search(다, w)
    if not m:
        return None
    뗌 = _마디꼴(설, "해소수식뗌꼴") or "(?!)"
    낱 = []
    for 토 in reversed(re.split(r"\s+", w[:m.start()].strip())):
        이름괄 = bool(re.fullmatch(r"[가-힣A-Za-z0-9]{2,}\([가-힣A-Za-z0-9 \-]{1,12}\)", 토 or ""))   # 고침 50회(C36-2). 「기타금융부채(비유동)」 은 이름이다
        지시 = 토 in ("이", "그") and bool(낱)              # 고침 50회(C36-2). 「이 채권 · 그 쟁점」 의 지시어는 꾸밈에 든다
        if not 토 or len(낱) >= 3 or (re.search(뗌, 토) and not 이름괄 and not 지시):
            break
        낱.insert(0, 토)
    글 = " ".join(낱)
    for _ in range(2):
        글 = re.sub(r"(?:에\s*대한|에\s*관한|과의|와의|의|과|와|에)$", "", 글).strip()
    return 글


def _해소이행(w, 설, 행들, 연수식, 연글=None):
    """고침 49회(판정 35회차 A35-1). 해소 · 결정 마디 w 가 이 행의 이견을 받는가. 행 번호(13번 N · row N · 맨 수 주어)가 이 줄 행이 아니거나,
    한정(「13번 46 만 · 일부」, `해소한정꼴`)이 붙거나, 다툼 낱말 앞 꾸밈(`_다툼수식`)이 이 행 · 그 이견 가리킴(`해소수식같음꼴`)도 아니고
    열린 다툼의 꾸밈(연수식)과도 다르면 다른 쟁점 · 다른 주체의 해소다. 열린 다툼에 꾸밈이 없을 때는 주체 꾸밈(`해소수식주체꼴`, 회사 · 감사인)을 받는다."""
    try:
        제 = _마디꼴(설, "이행제외꼴")
        v = re.sub(제, " 다른 행", w) if 제 else w
        이꼴 = _마디꼴(설, "이행말꼴")
        이행 = bool(이꼴 and re.search(이꼴, v))
        내 = {("%s" % n).lstrip("0") for n in 행들}
        수 = {n.lstrip("0") for n in re.findall(r"(?:13번\s*|(?i:\brow\s+)|(?<![가-힣])행\s*)(\d{1,3})(?![\d.,%])", v)}
        수 |= {n.lstrip("0") for n in re.findall(r"(?:13번\s*)?\d{1,3}\s*(?:과|와|,|및|·)\s*(\d{1,3})\s*(?:은|는|이|가|도)(?![가-힣\d])", v)}
        수 |= {n.lstrip("0") for n in re.findall(r"(?:^|(?<=\s))(\d{1,3})\s*(?:번\s*행\s*)?(?:은|는|이|가|도|만)(?![가-힣\d])", v)}
        for 나 in re.finditer(r"13번\s*\d{1,3}(?:\s*(?:과|와|,|및|·)\s*\d{1,3}(?![\d.,%]))+", v):    # 고침 50회(C36-2). 「13번 35 · 37 이견」 의 나열
            수 |= {n.lstrip("0") for n in re.findall(r"\d{1,3}", 나.group(0)[3:])}
        모두 = bool(re.search(r"모두|둘\s*다|함께|(?i:\bboth\b|\ball\b)", v))
        if (수 - 내) and not (이행 and (수 & 내 or 모두)):
            return False
        한 = _마디꼴(설, "해소한정꼴")
        if 한 and re.search(한, v):
            return False
        if _영어대상이름(v, 설) and not 이행:
            return False                                # 고침 51회(E37-1). 영어 계정 이름은 영문 행 이름 표가 없어 이 행으로 보지 않는다
        if 수 and 수 < 내 and len(내) > 1 and not 이행:      # 고침 49회. 행이 둘 이상인 줄에서 한 행만 해소했으면 열린 다툼이 그 행의 것일 때만 받는다
            연수 = {n.lstrip("0") for n in re.findall(r"(?:13번\s*|(?i:\brow\s+))(\d{1,3})(?!\d)", 연글 or "")} & 내
            return bool(연수) and 수 >= 연수
        if 이행 or (수 and 수 <= 내):
            return True
        식 = _다툼수식(v, 설)
        if not 식:
            return True
        식수 = {n.lstrip("0") for n in re.findall(r"(?<![\d.])\d{1,3}(?![\d.,%])", 식)}
        if 식수 and 식수 <= 내 and re.fullmatch(r"(?:13번\s*)?[\d\s·,과와및]+(?:번\s*)?행?", 식.strip()):
            return True                                 # 고침 50회(C36-2). 「35 행 이견」 은 이 줄 행 번호다
        이름 = _이름판정(식, 행들)                        # 고침 50회(C36-2). 계정 이름은 가정 행 이름 표와 맞댄다
        if 이름 == "이 행":
            return True
        if 이름 == "다른 행":
            return False
        주 = _마디꼴(설, "해소수식주체꼴")
        if 주 and 연글 and re.fullmatch(주, 식) and len({m.group(0) for m in re.finditer(주, 연글)}) >= 2:
            return False                                # 고침 50회(C36-1). 「회사와 감사인 모두 이견」 에서 한 주체만 해소하면 남은 다툼이 있다
        같 = _마디꼴(설, "해소수식같음꼴")
        if 같 and re.fullmatch(같, 식):
            return True
        if 연수식 and re.sub(r"\s+", "", 식) == re.sub(r"\s+", "", 연수식):
            return True
        주 = _마디꼴(설, "해소수식주체꼴")
        return bool(not 연수식 and 주 and re.fullmatch(주, 식))
    except (re.error, TypeError):
        return True


def _마디대상(w, 설, 행들=()):
    """마디 w 가 이 행에 걸리는가(X33-2 · X34-3). 이 행 제외 말(`이행제외꼴`, 「이 행 아닌 · 이 행을 뺀 · 이 행과 무관하게」)은 먼저 걷는다.
    이 행 말(`이행말꼴`, 이 행 · 해당 행 · 이 계정 · 지금 값 · 「〇〇 행은」)이나 이 줄의 행 번호가 있으면 이 행. 행 번호(`다른행주어꼴`)가 주어 · 목적어로 섰을 때
    그 앞이 나열 잇말(`나열잇말꼴`)이고 앞 항이 출처 명사(`출처주어꼴`)가 아니면 이 행(「46일과 13번 46 은 · 장기금융리스채권과 13번 43 은」), 아니면 다른 행.
    출처 명사가 주어인 마디(「출처 문서는 · 사업보고서와 13번 46 은」)는 「출처」(미루기 주어 예외, X34-4). 행 번호가 없으면 None(같은 문장 앞 마디를 물려받거나 이 행)."""
    이꼴, 다꼴 = _마디꼴(설, "이행말꼴"), _마디꼴(설, "다른행주어꼴")
    try:
        제 = _마디꼴(설, "이행제외꼴")
        if 제:
            w = re.sub(제, " 다른 행", w)
        if 이꼴 and re.search(이꼴, w):
            return "이 행"
        내 = {("%s" % n).lstrip("0") for n in 행들}
        수 = set()
        if len(내) == 1:                                # 행이 둘 이상인 줄의 「13번 37 은 검토 중이다」 는 다른 문장 행으로 본다(종전 다른문장행꼴 길)
            수 = {n.lstrip("0") for n in re.findall(r"(?:13번\s*|(?i:row\s+)|행\s*)(\d{1,3})(?!\d)", w)}
            나 = re.search(r"13번\s*\d{1,3}[^.;]*?(?:과|와|,|및|·|이나|또는|혹은)\s*(\d{1,3})(?![\d.,%])", w)
            if 나:
                수.add(나.group(1).lstrip("0"))
        수 |= {n.lstrip("0") for n in re.findall(r"(?i)\brow\s+(\d{1,3})(?!\d)", w)}   # 영어 「13 row <이 줄 행> still under review」 는 행이 여럿이어도 이 줄이다(종전 영어자기행꼴)
        for 맨 in re.finditer(r"(?:^|(?<=\s))(?<!13번\s)(?<!13번)(\d{1,3})\s*(?:분류|값|출처)?\s*(?:은|는|이|가|도)(?![가-힣\d])", w):   # 맨 수 주어(「37 은 아직 검토 중이다」)
            수.add(맨.group(1).lstrip("0"))
        if 수 & 내:
            return "이 행"
        출 = _마디꼴(설, "출처주어꼴")
        잇 = _마디꼴(설, "나열잇말꼴")
        q = re.search(다꼴, w) if 다꼴 else None
        if q:
            앞 = w[:q.start()]
            r = re.search(r"(?P<item>\S+(?:\s+\S+)?)\s*(?P<j>%s)\s*$" % 잇, 앞) if 잇 else None
            if r and r.group("j") in (",", "·") and not (이꼴 and re.search(이꼴, r.group("item") + " ")):
                r = None                                # 쉼표 앞 항은 이 행 말일 때만 나열(「주석 7 장기금융리스채권, 13번 43 은」 은 나열이 아니다)
            나출 = _마디꼴(설, "나열출처꼴") or 출
            if r and not (나출 and re.search(나출, r.group("item"))) and not re.search(r"13번|(?i:row)", r.group("item")):
                return "이 행"
            if r and 나출 and re.search(나출, r.group("item")):
                return "출처"
            return "다른 행"
        if 출 and re.search(r"(?:^|[\s,])(?:%s)\s*(?:은|는|이|가)(?![가-힣])" % 출, w):
            return "출처"
    except re.error:
        return "이 행"
    return None


def _마디끝판별(s, t=None):
    """고침 48회(판정 34회차 X34-0 ~ X34-3 · X34-5). 미결 · 해소 · 출처를 낱말 목록이 아니라 마디의 서술어 끝으로 가른다(판단값 `넘긴몫까닭경보.가림.마디끝`).
    - 열림(진행 · 대기 · 미래 · 의무 · 조건 · 양태 · 물음 · 모름 · 주장 · 미완, `열림` · `양태`) 마디가 이 행에 걸리면 미결이다. 다른 행 번호가 주어인 마디는 그 행의 일이라 빼고,
      출처 명사가 주어인 마디도 뺀다. 다만 다른 행 마디 뒤에 받는 말(`받는지시꼴`, 이 행도 마찬가지다)이 있으면 이 행의 미결이다. 행 번호 · 이 행 말이 없는 다른 대상 주어
      (「법령 세율은」)의 열림은 다른 문장이 이 행 · 지금 값을 주어로 결정을 적었으면(`이행결정꼴`) 뺀다.
    - 다툼 낱말(`다툼말`) 마디: 없음 끝(`다툼없음꼴`)이면 닫힘, 지금 있음(`다툼있음꼴`)이면 열림, 지난 있음이면 그 뒤 마디에 그 이견을 받는 끝남 마디
      (`해소꼴`, 판단값 `결정해소` 가 참이면 「X 로 확정했다」 도)가 있어야 해소다.
    - 대기 낱말(`대기말`) 마디: 없음(`대기없음꼴`, 「회신이 없었다 · no reply received」)이면 열림, 그 밖(받음 · 값 · 날짜 · 출처)은 닫힘.
    (판정, 조각, 뺀 글). 판정은 「열림」 · 「미해소」 · 「닫힘」(다툼 · 대기 낱말이 모두 닫힘) · None(판별할 낱말 없음). 뺀 글은 다른 행 마디를 걷은 글."""
    설 = _마디끝설정()
    if not 설:
        return None, None, s
    try:
        행들 = tuple("%s" % r[0] for r in ((t or {}).get("행") or []) if isinstance(r, (list, tuple)) and r)
    except (TypeError, ValueError, AttributeError):
        행들 = ()
    try:
        글 = _메타부정풀기(_해소확정풀기(_층메타풀기(s)))
        표지 = []                                       # 고침 49회(A35-4). 따옴표 안 옛 표지 인용(「"회신 대기" 표기는 지난 판 것」)은 걷는다
        if _마디꼴(설, "표지인용꼴"):
            표지 = [m.group(0) for m in re.finditer(설["표지인용꼴"], 글)]
            for w in 표지:
                글 = 글.replace(w, " ")
        for 짝 in 설.get("메타긍정꼴") or []:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                글 = re.sub(짝[0], 짝[1], 글)
        마디들 = _마디나눔(글, 설)
        마디들, 원글 = _괄호마디(마디들, 설)                # 고침 49회(A35-3). 괄호 · 대괄호 안 서술(「(감사인 검토는 진행 중)」)도 마디로 본다
        다, 대 = _마디꼴(설, "다툼말"), _마디꼴(설, "대기말")
        결해 = _마디꼴(설, "결정해소꼴") if 설.get("결정해소") is True else None
        받지 = (_가림설정().get("주어미루기") or {}).get("받는지시꼴")
        이결 = _마디꼴(설, "이행결정꼴")
        완료꼴 = _마디꼴(설, "완료꼴")
        본 = False
        남은다툼 = None
        남은수식 = None                                # 고침 49회(A35-1). 열린 다툼의 꾸밈(「감사인 이견」 의 감사인)
        지금있음 = _마디꼴(설, "다툼지금있음꼴")
        이전문, 이전대상 = -1, None
        완료 = False
        열린, 최근 = [], [None]                          # 고침 50회(C36-1). 이 행에 열린 다툼들([마디, 꾸밈])과 가장 가까운 앞 다툼(("이" | "다른", 마디))
        차례 = []                                       # 고침 51회(E37-2). 다툼이 적힌 차례(("이" | "다른", 마디)). 「전자 · 후자」 는 이 차례로 푼다
        지앞 = _마디꼴(설, "지시앞꼴") or r"(?<![가-힣])(?:전자|앞의\s*(?:이견|것|다툼|쟁점)|앞서\s*적은|먼저\s*적은)|(?i:\bthe\s+former\b)"
        지뒤 = _마디꼴(설, "지시뒤꼴") or r"(?<![가-힣])(?:후자|뒤의\s*(?:이견|것|다툼|쟁점)|나중에\s*적은)|(?i:\bthe\s+latter\b)"
        내행 = {("%s" % n).lstrip("0") for n in 행들}

        def 딴행다툼(w):
            """다툼 마디가 이 줄 행이 아닌 행 번호를 적고 이 행 말이 없으면 다른 행 다툼이다(「13번 46 이견이 있었다」)."""
            수 = {n.lstrip("0") for n in re.findall(r"(?:13번\s*|(?i:\brow\s+))(\d{1,3})(?!\d)", w)}
            이 = _마디꼴(설, "이행말꼴")
            return bool(수 - 내행) and not (수 & 내행) and not (이 and re.search(이, w))

        def 두주체(w, 이쪽):
            """고침 51회(E37-2). 한 다툼 마디에 이 행과 다른 행이 함께 적혔으면 적힌 차례대로 [("이" | "다른", w)], 아니면 [(이쪽, w)]."""
            이꼴_ = _마디꼴(설, "지시이행꼴") or r"(?<![가-힣])(?:이|해당|본)\s*(?:행|계정|항목|줄)(?![가-힣]*\s*(?:과|와)\s*같)|(?i:\bthis\s+row\b)"
            자 = [(m.start(), "이") for m in re.finditer(이꼴_, w)]
            for m in re.finditer(r"(?:13번\s*|(?i:\brow\s+))(\d{1,3})(?!\d)", w):
                자.append((m.start(), "이" if m.group(1).lstrip("0") in 내행 else "다른"))
            자.sort()
            종 = [k for _p, k in 자]
            if "이" in 종 and "다른" in 종:
                낸 = []
                for k in 종:
                    if not 낸 or 낸[-1][0] != k:
                        낸.append((k, w))
                return 낸
            return [(이쪽, w)]

        def 홀로(w):
            """해소 마디가 행 번호 · 이 행 말 · 계정 이름 없이 홀로 선 주어(그 이견은 · 이견은 · 후자는 · 그것은 · 쟁점은)인가."""
            v = re.sub(r"(?<![가-힣])(?:그것|이것|후자|전자)|%s|%s" % (지앞, 지뒤), " ", w)
            if re.search(r"13번\s*\d|(?i:\brow\s+\d)|(?<![가-힣])행\s*\d|\d{1,3}\s*(?:번\s*)?행|(?:^|(?<=\s))\d{1,3}\s*(?:은|는|이|가|도|만)(?![가-힣\d])", v):
                return False
            이 = _마디꼴(설, "이행말꼴")
            if 이 and re.search(이, v):
                return False
            if _영어대상이름(w, 설):
                return False                            # 고침 51회(E37-1). 「the dispute on trade payables was resolved」 는 계정 이름을 단 해소다
            식 = _다툼수식(w, 설)
            return not 식 or bool(re.fullmatch(r"(?:그|이|그런|이런|앞의?|앞서|위|해당|후자|그것|뒤의?|앞서\s*적은|먼저\s*적은|나중에\s*적은|두|세|네|모든|(?i:that|the|this|both|all|these|those|the\s+two|the\s+three))", 식))

        def 반대(e):
            """고침 51회(E37-3). 열린 다툼 e 가 지난 반대(「감사인이 동의하지 않았다」)인가."""
            return bool(re.search(_지난반대꼴, e[0]))

        def 반대받음(e, w):
            """고침 51회(E37-3). 해소 마디 w 가 지난 반대 e 를 받는가. 같은 주체 · 이 행 대상이어야 한다. 다른 행 번호 · 다른 행 이름 ·
            다른 주체(반대 주체가 감사인인데 「회사는 동의했다」)의 해소는 받지 않는다."""
            수 = {n.lstrip("0") for n in re.findall(r"(?:13번\s*|(?i:\brow\s+))(\d{1,3})(?!\d)", w)}
            수 |= {n.lstrip("0") for n in re.findall(r"(?:^|(?<=\s))(\d{1,3})\s*(?:번\s*행\s*)?(?:은|는|이|가|도|만)(?![가-힣\d])", w)}
            if 수 - 내행:
                return False
            주 = _마디꼴(설, "해소수식주체꼴")
            if 주:
                d = {re.sub(r"\s+", "", m.group(0)).lower() for m in re.finditer(주, e[0])}
                r = {re.sub(r"\s+", "", m.group(0)).lower() for m in re.finditer(주, w)}
                if d and r and not (d & r):
                    return False
            if _영어대상이름(w, 설):
                return False
            식 = _다툼수식(w, 설)
            if 식 and not re.fullmatch(r"(?:그|이|그런|이런|앞의?|앞서|위|해당|(?i:that|the|this))", 식) and not (주 and re.fullmatch(주, 식)):
                return _이름판정(식, 행들) != "다른 행"
            return True

        def 닫기(w):
            """해소 마디 w 가 닫는 열린 다툼을 지운다. 「모두 · 둘 다」 는 다 닫는다. 홀로 주어는 가장 가까운 앞 다툼만 닫는다
            (그것이 다른 행 · 다른 대상의 다툼이면 이 행 다툼은 남는다). 그 밖은 `_해소이행` 이 이 행이라 하면 다 닫는다."""
            if not 열린:
                return
            if any(반대(e) for e in 열린):            # 고침 51회(E37-3). 지난 반대는 같은 주체 · 이 행 대상의 해소만 닫는다
                남 = [e for e in 열린 if 반대(e) and not 반대받음(e, w)]
                열린[:] = [e for e in 열린 if not 반대(e)]
                if 열린 or not 남:
                    닫기1(w)
                열린[:] = 남 + 열린
                return
            닫기1(w)

        def 닫기1(w):
            if not 열린:
                return
            모 = bool(re.search(r"(?<![가-힣])(?:모두|둘\s*다|다\s+(?=해소|해결|정리)|전부)|(?i:\bboth\b|\ball\b)", w))
            한 = _마디꼴(설, "해소한정꼴")
            if 홀로(w) and 한 and re.search(한, w):
                return                                  # 고침 50회(미국시험 15 새 4). 「it was resolved only for FY2025A」 는 한정 해소다
            if 홀로(w):
                앞 = bool(re.search(지앞, w))
                뒤 = bool(re.search(지뒤, w))
                if not 모 and (앞 or 뒤) and len(차례) >= 2:
                    k, 마 = 차례[-2] if 앞 else 차례[-1]  # 고침 51회(E37-2). 전자는 앞선 두 다툼 가운데 먼저 적힌 것, 후자는 나중 것
                    if k == "이":
                        열린[:] = [e for e in 열린 if e[0] != 마] if any(e[0] == 마 for e in 열린) else 열린[:-1]
                    return
                if 모:
                    열린[:] = []
                elif 최근[0] is None or 최근[0][0] == "이":
                    대 = 최근[0][1] if 최근[0] else 열린[-1][0]
                    열린[:] = [e for e in 열린 if e[0] != 대] if any(e[0] == 대 for e in 열린) else 열린[:-1]
                    최근[0] = ("이", 열린[-1][0]) if 열린 else None
            elif _해소이행(w, 설, 행들, 열린[0][1], 열린[0][0]):
                열린[:] = []
        뺄 = list(표지)
        문번 = {w: i for i, w in 마디들}
        for k, (i, w) in enumerate(마디들):
            끝 = _마디끝글(w, 설)
            대상 = _마디대상(w, 설, 행들)
            if 대상 is None:
                대상 = 이전대상 if i == 이전문 else None
            이전문, 이전대상 = i, 대상
            열 = _마디규칙(w, 끝, 설.get("열림"), 설, 완료)
            if 열 is None and _마디꼴(설, "양태대상꼴") and re.search(설["양태대상꼴"], w):
                열 = _마디규칙(w, 끝, 설.get("양태"), 설, 완료)
            있다 = bool(다 and re.search(다, w)) or bool(re.search(_지난반대꼴, w))   # 고침 51회(E37-3). 영어 지난 반대(did not agree)도 다툼 마디다
            있대 = bool(대 and re.search(대, w))
            해소 = _마디해소(w, 설)
            if 열 is None and 해소 == "막힘":
                열 = ("해소 아님", w)                     # 「해소됐는지 확인되지 않았다 · 해소됐다고 믿는다 · 해소됐다면」 은 해소가 아니다
            if 열 is not None and 있다 and 열[0] == "미완" and re.search(r"(?:않|못)았|못했|(?i:\bdid\s+not\b|\bdidn't\b)", w) and \
                    any(_마디해소(x, 설) is True for _j, x in 마디들[k + 1:]):
                열 = None                                # 고침 50회(C36-6). 지난 「동의하지 않았다」 뒤 해소 마디(해소됐다 · 동의했다)가 오면 다툼 길로 본다(「X 로 확정했다」 만으로는 받지 않는다)
            if 열 is None and 있다:
                if 해소 is True:
                    열 = None
                elif _마디꼴(설, "다툼있음꼴") and re.search(설["다툼있음꼴"], 끝):
                    열 = ("다툼 있음", re.search(설["다툼있음꼴"], 끝).group(0))
                elif 지금있음 and re.search(지금있음, 끝):
                    열 = ("다툼 지금 있음", 끝)             # 고침 50회(C36-5). 「이견은 아직 그대로다 · 지금도 그대로다」
            if 열 is None and 있대 and not 있다 and _마디꼴(설, "대기없음꼴"):
                막, 앞막 = _마디꼴(설, "열림뒤막는꼴"), _마디꼴(설, "대기없음앞막는꼴")
                출뒤 = _마디꼴(설, "대기때말뒤꼴")
                for d in re.finditer(대, w):                 # 없음은 대기 낱말 곁(앞 12자 · 뒤 14자)에 붙은 것만 본다(「회신 받아 확정, 보류 없음」 의 없음은 회신의 것이 아니다)
                    if 출뒤 and re.match(출뒤, w[d.end():]):
                        continue                         # 고침 49회(A35-4). 「회신 이후 바뀐 것은 없다」 의 회신은 때를 가리킨다
                    a0 = max(0, d.start() - 12)
                    쉼 = w.find(",", d.end())
                    q = re.compile(설["대기없음꼴"]).search(w, a0, min(len(w), d.end() + 14, 쉼 if 쉼 >= 0 else len(w)))
                    if q and not ((막 and re.match(막, w[q.end():])) or (앞막 and re.search(앞막, w[:q.start()]))):
                        열 = ("대기 없음", q.group(0))
                        break
            if 열 is None and 남은다툼 is not None and not 있다 and 지금있음 and re.search(지금있음, 끝) and not _사실마디(w, 설):
                열 = ("다툼 지금 있음", 끝)                 # 고침 49회(A35-1). 「이견이 있었고 지금도 있다 · 아직 남아 있다」 는 뒤 확정과 무관하게 열림
            if 완료꼴 and re.search(완료꼴, w):
                완료 = True
            if 열 is None and not 있다 and not 있대 and _사실마디(w, 설):
                설무 = dict(설, 사실마디꼴="")
                if _마디규칙(w, 끝, 설.get("열림"), 설무, 완료) or _마디규칙(w, 끝, 설.get("양태"), 설무, 완료):
                    뺄.append(원글.get(k, w))            # 고침 49회(A35-4). 진행 · 미래형으로 쓴 사업 사실 마디(「리스채권을 계속 보유할 예정이다」)는 미루기 판별 글에서 걷는다
            if 열 is not None:
                if 대상 in ("다른 행", "출처"):
                    뒤글 = " ".join(x for _j, x in 마디들[k + 1:])
                    if not (대상 == "다른 행" and isinstance(받지, str) and 받지 and re.search(받지, 뒤글)):
                        뺄.append(원글.get(k, w))
                        continue
                elif 대상 is None and 이결 and re.search(r"^\s*\S+(?:\s+\S+){0,2}?\s*(?:은|는)\s", w):
                    남글 = " ".join(x for j, (_i, x) in enumerate(마디들) if j != k)
                    if re.search(이결, 남글):
                        뺄.append(원글.get(k, w))        # 「법령 세율은 검토 중이다. 27.5% 는 확정했다」: 다른 대상의 검토, 이 행 결정은 따로 적음
                        continue
                return "열림", re.sub(r"\s+", " ", w).strip()[:40], s
            if 있다:
                본 = True
                없음 = _마디꼴(설, "다툼없음꼴")
                이해 = 남은다툼 is None or _해소이행(w, 설, 행들, 남은수식, 남은다툼)     # 고침 49회(A35-1). 다른 행 · 다른 쟁점 · 다른 주체의 해소는 이 행 이견을 닫지 않는다
                if 해소 is True:
                    해자 = re.search(설["해소꼴"], w)
                    머 = w[:해자.start()] if 해자 else w      # 고침 51회(E37-4). 「disagreed and it was resolved only for row 46」 의 다툼 대상은 해소 말 앞에서 본다
                    대머 = _마디대상(머, 설, 행들) if 머 != w else 대상
                    if not 열린 and 대머 not in ("다른 행", "출처") and not 딴행다툼(머) and re.search(다 or "(?!)", 머) and \
                            not _해소이행(w, 설, 행들, _다툼수식(w, 설), w):
                        열린.append([w, _다툼수식(w, 설)])     # 고침 50회(미국시험 15 새 4). 한 마디의 「disagreed and it was resolved for row 37 · only for」 는 이 행 다툼이 남는다
                        최근[0] = ("이", w)
                        차례.append(("이", w))
                    닫기(w)                             # 고침 50회(C36-1). 홀로 주어 해소는 가장 가까운 앞 다툼을 닫는다
                elif 결해 and re.search(결해, 끝):
                    if 이해:
                        열린[:] = [e for e in 열린 if 반대(e) and 문번.get(e[0]) != i]   # 「쟁점이던 분류는 X 로 확정했다」 는 같은 마디에서 받는다. 지난 반대는 남긴다(고침 51회 E37-3)
                elif 없음 and re.search(없음, _다툼부정걷기(w, 설)) and not re.search(설.get("다툼겹부정꼴") or "(?!)", w):
                    if 이해:
                        열린[:] = []                    # 「이의 제기 기간이 지났고 이의는 없었다」
                elif 대상 not in ("다른 행", "출처") and not (re.search(r"13번\s*\d{1,3}\s*(?:에서|으로|로|에)(?![가-힣])", w) and 대상 is None) \
                        and not 딴행다툼(w):
                    식 = _다툼수식(w, 설)
                    딴 = bool(re.search(r"\S도\s+(?:\S+\s+){0,1}?$", w[:(re.search(다, w) or re.search(_지난반대꼴, w)).start()]) or re.search(r"(?:이견|쟁점|다툼|반대|이의)도", w)) or \
                        bool(식 and not re.fullmatch(r"(?:그|이|그런|이런|앞의?|앞서|위|해당|이\s*행(?:\s*분류)?|이\s*(?:계정|항목|줄))", 식))
                    if not 열린 or (딴 and not any(e[0] == w for e in 열린)):
                        열린.append([w, 식])            # 「이 행은 이견이 있었다. 회사도 이견이 있었다」 는 다툼 둘이다
                    최근[0] = ("이", 열린[-1][0])
                    차례.extend((k, 열린[-1][0] if k == "이" else w) for k, _w in 두주체(w, "이"))
                else:
                    최근[0] = ("다른", w)               # 고침 50회(C36-1). 다른 행 · 다른 대상의 다툼도 가장 가까운 앞 다툼이 된다
                    둘 = 두주체(w, "다른")
                    if any(k == "이" for k, _w in 둘) and not any(e[0] == w for e in 열린):
                        열린.append([w, None])          # 고침 51회(E37-2). 「13번 46 과 이 행에 이견이 있었다」 는 이 행 다툼도 연다
                    차례.extend(둘)
                남은다툼, 남은수식 = (열린[0][0], 열린[0][1]) if 열린 else (None, None)
                continue
            if 있대:
                본 = True
            if 해소 is True and not 열린 and not 차례 and not 있다 and _마디꼴(설, "대상없는해소꼴") and re.search(설["대상없는해소꼴"], w):
                return "열림", re.sub(r"\s+", " ", w).strip()[:40], s    # 고침 51회(미국시험 16). 다툼을 적지 않은 「it was resolved」 는 무엇이 풀렸는지 모른다
            if 열린 and 해소 is True:
                닫기(w)
            elif 열린 and 결해 and re.search(결해, 끝) and _해소이행(w, 설, 행들, 남은수식, 남은다툼):
                열린[:] = [e for e in 열린 if 반대(e) and 문번.get(e[0]) != i]   # 고침 51회(E37-3). 「X 로 확정했다」 는 다른 문장의 지난 반대를 닫지 않는다(같은 문장 양보절 「않았으나 X 로 확정했다」 는 받는다)
            남은다툼, 남은수식 = (열린[0][0], 열린[0][1]) if 열린 else (None, None)
        if 남은다툼 is not None:
            return "미해소", re.sub(r"\s+", " ", 남은다툼).strip()[:40], s
        s2 = s
        for w in 뺄:
            s2 = s2.replace(w, " ")
        return ("닫힘" if 본 else None), None, s2
    except (re.error, IndexError, TypeError):
        return None, None, s


def _마디닫힘걷기(s):
    """고침 48회(판정 34회차 헛 까닭경보). 까닭경보 재료를 찾기 전에 닫힌 다툼 마디(「반대 의견은 제기되지 않았다 · 반대한 사람이 없었다 · 이견은 해소됐다」)와
    걷는 꼴(판단값 `마디끝.걷는꼴`, 부사 「반대로」 · 「초안의 X 는 철회하고」)을 걷는다. 그 마디의 「반대 · 철회」 는 다른 결정이 아니다."""
    설 = _마디끝설정()
    if not 설:
        return s
    try:
        for 꼴 in 설.get("걷는꼴") or []:
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, " ", s)
        다, 없음 = _마디꼴(설, "다툼말"), _마디꼴(설, "다툼없음꼴")
        if not 다:
            return s
        마디들 = _마디나눔(s, 설)
        구 = _마디꼴(설, "다툼구절꼴")
        결해 = _마디꼴(설, "결정해소꼴") if 설.get("결정해소") is True else None
        해걷 = _마디꼴(설, "해소말걷기꼴")              # 걷는 것은 철회 · 해소 말뿐이다(「결론은 35% 다」 의 값은 남긴다)
        열린 = None                                     # 고침 49회(A35-5). 지난 다툼 마디 뒤 해소 마디가 오면 두 마디의 다툼 · 해소 말을 함께 걷는다
        for _i, w in 마디들:
            if not re.search(다, w):
                if 열린 is not None and (_마디해소(w, 설) is True or (결해 and re.search(결해, _마디끝글(w, 설)))):
                    s = s.replace(열린, re.sub(구 or 다, " ", 열린))
                    s = s.replace(w, re.sub(해걷, " ", w) if 해걷 else w)
                    열린 = None
                continue
            규 = _마디규칙(w, _마디끝글(w, 설), 설.get("열림"), 설)
            if 규 and not (규[0] == "미완" and re.search(r"(?:않|못)았|못했|(?i:\bdid\s+not\b|\bdidn't\b)", w)):   # 고침 50회(C36-6). 지난 「동의하지 않았다」 는 다툼 마디로 본다
                continue
            if _마디해소(w, 설) is True or (없음 and re.search(없음, _다툼부정걷기(w, 설)) and not re.search(설.get("다툼겹부정꼴") or "(?!)", w)):
                # 마디의 값 · 결정 말은 남기고 다툼 구절(「이견이 없다 · 반대 의견은 제기되지 않았다」)만 걷는다. 고침 49회. 해소 말(철회했다)도 걷는다
                v = re.sub(구 or 다, " ", w)
                s = s.replace(w, re.sub(해걷, " ", v) if (해걷 and _마디해소(w, 설) is True) else v)
            elif not (_마디꼴(설, "다툼있음꼴") and re.search(설["다툼있음꼴"], _마디끝글(w, 설))):
                열린 = 열린 or w
        return s
    except (re.error, IndexError, TypeError):
        return s


def 마디열림판정(글, x=None, t=None):
    """고침 51회(판정 37회차 F37-1 공용). 까닭 글 하나를 넘긴몫과 같은 차례(`_사유정규` 뒤 `_마디끝판별`)로 갈라 「이 마디들이 열림인가」 를 한 번에 낸다.
    x 는 장부 줄(이 줄 이름 맞대기에 쓴다, 없으면 None), t 는 그 줄의 구조 대상(`_구조대상`, 없으면 None).
    돌려주는 것 (열림, 판정, 조각): 열림은 판정이 「열림」 · 「미해소」 이면 참. 판정은 「열림」 · 「미해소」 · 「닫힘」 · None, 조각은 그 마디 글(앞 40자).
    사람닫음 · ⑭ 처럼 다른 곳이 같은 글을 넘긴몫과 같게 가르려면 이 함수를 부른다(마디 함수를 따로 부르지 않는다). 미루기꼴 · 빈말 판별은 담지 않는다."""
    s = _사유정규(re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*$", "", "%s" % (글 or "")).strip())
    옛 = (_마디줄.get("x"), _마디줄.get("t"))
    _마디줄["x"], _마디줄["t"] = x, t
    try:
        판, 조각, _뺀 = _마디끝판별(s, t)
    finally:
        _마디줄["x"], _마디줄["t"] = 옛
    return 판 in ("열림", "미해소"), 판, 조각


def _까닭글검사(사유, 설, x, t=None):
    """확인 값으로 결정을 받은 줄의 까닭 글 검사: 빈말 · 미루기만(잠정꼴, 빈 근거꼴을 걷은 뒤 까닭, 최소글자, 빈 낱말 · 빈 말, 동어반복, 미루기꼴).
    결정을 말하라는 요구(`_내용없음` 의 결정 꼴)는 확인 값이 대신한다."""
    s = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*$", "", "%s" % (사유 or "")).strip()
    _마디줄["x"], _마디줄["t"] = x, t                    # 고침 50회(C36-2). 해소 꾸밈의 계정 이름을 이 줄 이름과 맞댄다
    try:
        마, 마조, s마 = _마디끝판별(s, t)                # 고침 48회(판정 34회차 X34-0). 마디의 서술어 끝으로 미결 · 해소 · 출처를 가른다
    finally:
        _마디줄["x"], _마디줄["t"] = None, None
    if 마 == "열림" and re.search(_지난반대꼴, 마조 or ""):
        return _지난반대글 % 마조                        # 고침 50회(C36-6). 지난 반대 뒤 해소 마디가 없는 글은 그 까닭을 그대로 적는다
    if 마 == "열림":
        return ("까닭 글의 「%s」 마디가 끝나지 않은 서술(진행 · 대기 · 미래 · 의무 · 조건 · 양태 · 물음 · 미완)로 이 줄의 결정이 아직 열려 있습니다"
                "(판단값 `넘긴몫까닭경보.가림.마디끝`). 결정이 났으면 그 결정과 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다. "
                "다른 행의 일이면 그 행 번호를 주어로 적습니다" % 마조)
    if 마 == "미해소":
        return ("까닭 글이 이견 「%s」 을 적고 그 뒤에 이견을 받는 끝남 마디(해소됐다 · 정리됐다 · X 로 확정했다)가 없습니다(판단값 `넘긴몫까닭경보.가림.마디끝`). "
                "결정이 났으면 그 결정과 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다" % 마조)
    주미, s미 = _주어미루기(s마, 설, x, t)              # 고침 43회(판정 29회차 J29-3). 「검토 중이다」 는 주어로 가른다(미루기 판별만 뺀 글 s미 로). 고침 48회. 다른 행 마디를 걷은 글로
    if 주미:
        return ("까닭 글의 「%s」 는 이 줄의 결정을 미룬 말입니다(판단값 `넘긴몫까닭경보.가림.주어미루기`). 지금 값을 둔다는 결정과 그 까닭을 적고, "
                "아직 정하지 않았으면 줄을 열어 둡니다. 다른 행 · 다른 대상의 검토는 그 행 번호나 이름을 주어로 적습니다" % 주미)
    대 = 결정대조설정()
    for 꼴 in 대.get("잠정꼴") or []:
        try:
            m = _잠정찾기(꼴, s)
        except re.error:
            m = None
        if m:
            return ("까닭 글이 「%s」 %s 아직 정하지 않은 값입니다(판단값 `넘긴몫결정대조.잠정꼴`). 정했으면 그 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다" % (m.group(0).strip(), _으로끝(m.group(0).strip())))
    최소 = _설정수(설, "까닭사실최소", 2)
    빈근 = []
    for 꼴 in 대.get("빈근거꼴") or []:
        try:
            빈근 += [m.group(0).strip() for m in re.finditer(꼴, s)] if isinstance(꼴, str) and 꼴 else []
            s = re.sub(꼴, " ", s) if isinstance(꼴, str) and 꼴 else s
        except re.error:
            continue
    if 빈근 and not (_꼴있음(s, 설.get("까닭꼴")) and len(_사유사실(s, 설, x)) >= 최소):
        return ("까닭 글에서 근거로 세지 않는 말(「%s」, 판단값 `넘긴몫결정대조.빈근거꼴`)을 걷고 남은 글에 까닭(「…이라 · …므로 · …때문」 앞에 이 줄 글에 없는 사실 %d개 이상)이 없습니다"
                % ("」 · 「".join(빈근), 최소))
    알맹 = re.sub(r"[\s\W_]+", "", s)
    최 = 설.get("최소글자") if isinstance(설.get("최소글자"), int) and not isinstance(설.get("최소글자"), bool) else None
    기대 = _기본대로받음(s, 설, x) if (최 is not None and len(알맹) < 최) else None     # 고침 32회. 기본을 확인한 「기본대로 둔다」 는 받는다
    if 최 is not None and len(알맹) < 최 and 기대 is not True:
        return "까닭 글이 %d자(공백 · 부호 뺌)로 판단값 `넘긴몫사유.최소글자` %d자 아래입니다. %s그 값을 둔 까닭(어느 실적 · 원문 · 판단)을 적습니다" % (
            len(알맹), 최, ("%s. " % 기대) if isinstance(기대, str) else "")
    남 = s
    for w in sorted((w for w in (설.get("빈낱말") or []) if isinstance(w, str) and w), key=len, reverse=True):
        남 = 남.replace(w, " ")
    for w in sorted((w for w in (설.get("빈말") or []) if isinstance(w, str) and w), key=len, reverse=True):
        남 = 남.replace(w, " ")
    if not re.sub(r"[\s\W_]+", "", 남):
        return "까닭 글에서 빈 낱말과 빈 말(판단값 `넘긴몫사유.빈낱말` · `빈말`)을 빼면 남는 글이 없습니다"
    영 = _영어사유거절(s, 설, True)                       # 고침 43회(미국시험 8 새 결함 2 · J29-9). 영어 까닭 글도 출처 · 사실이 있어야 받는다
    if 영:
        return 영
    빈영 = _영어빈결정조각(s, 설)                         # 고침 44회(M30-7). 한국어 글에 붙은 영어 조각이 까닭 없는 결정 말뿐이면 받지 않는다
    if 빈영:
        return ("까닭 글의 영어 조각 「%s」 은 까닭 없는 결정 말입니다(판단값 `넘긴몫사유.영어사유.빈결정꼴`). The English part states no reason. "
                "어느 공시 · 주석의 무엇을 보고 그렇게 두었는지 적습니다" % 빈영)
    반복 = _사유동어반복(s, 설, x)
    if 반복:
        return "까닭 글이 같은 대상 낱말(「%s」)을 %d번 되풀이했습니다(판단값 `넘긴몫사유.동어반복수`). 왜 그 값인지(이 줄 글에 없는 사실)를 적습니다" % 반복
    빈 = _빈까닭(s, 설, x)                               # 고침 42회(판정 28회차 G28-5). 사실 없는 까닭 · 결정 없는 영어 까닭
    if 빈:
        return ("까닭 글의 까닭 「%s」 에 이 줄 글에 없는 사실이 없거나 결정 없이 까닭만 적었습니다(판단값 `넘긴몫사유.빈까닭`). "
                "그 값을 둔 까닭(어느 실적 · 원문 · 판단)을 적습니다" % 빈)
    이 = _의견미결(s) or _이견미결기본(s, t)              # 고침 42회(판정 28회차 G28-2). 다툼이 있다고만 말한 글은 결정이 아니다(고침 44회. 메타 부정을 푼 글로. 고침 47회. 기본값 뒤집기 먼저)
    if 이 and s마 != s and not (_의견미결(s마) or _이견미결기본(s마, t)):
        이 = None                                       # 고침 49회(A35-4). 걷은 마디(표지 인용 · 다른 행 · 사업 사실)에만 있던 미결은 이 행의 것이 아니다
    마설 = _마디끝설정()
    if 이 and 마 == "닫힘" and any(_마디꼴(마설, k) and re.search(마설[k], 이) for k in ("다툼말", "대기말")):
        이 = None                                       # 고침 48회(X34-0). 다툼 · 대기 낱말 마디가 모두 끝남 · 출처로 닫힌 글(다른 문장의 해소 · 「된 적 없다」 · 회신 값)은 받는다
    if 이:
        if _해소부정(이):
            return ("까닭 글이 이견을 적고 그 해소를 「%s」 로 적어 결정이 났다는 말이 없습니다(판단값 `넘긴몫까닭경보.가림.이견미결.해소확정꼴`, 「해소됐다 · 정리됐다 · 합의했다」 같은 확정 과거 서술만 해소로 봅니다). "
                    "결정이 났으면 그 결정과 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다" % 이)
        return ("까닭 글이 「%s」 로 끝나 결정이 났다는 말이 없습니다(판단값 `넘긴몫까닭경보.가림.이견미결`). 결정이 났으면 그 결정과 까닭을 적고, "
                "아직 정하지 않았으면 줄을 열어 둡니다" % 이)
    강 = _강한미루기(s미)                                  # 고침 34회(판정 20회차 W5). 까닭이 붙어도 받지 않는 미루기 말(판단값 `넘긴몫까닭경보.강한미루기꼴`)
    if 강:
        return ("까닭 글에 미루기 말 「%s」 이 있습니다(판단값 `넘긴몫까닭경보.강한미루기꼴`, 예: 일단 · 한시적 · 가결정 · pending · TBC · 추가 확인 후). "
                "지금 값을 둔다는 결정과 그 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다" % 강)
    if _미루기찾기(s미, _미루기꼴들(설)) and not (_꼴있음(s, 설.get("까닭꼴")) and len(_사유사실(s, 설, x)) >= 최소):
        return ("까닭 글이 예정 · 미루기 · 미확정 · 검토만 말한 꼴(판단값 `넘긴몫사유.미루기꼴` · `넘긴몫까닭경보.미루기꼴`, 예: 확인 중 · 검토 후 유지 · 일단 유지함 · 보류)입니다. 지금 값을 둔 까닭을 적고, 아직 정하지 않았으면 줄을 열어 둡니다")
    미 = _미루기결정자리(s미, 설)                          # 고침 33회(판정 19회차 W5). 까닭 문장이 붙어도 결정 자리의 미루기 말은 받지 않는다
    if 미:
        return ("까닭 글의 결정 자리(문장 끝 서술)가 미루기 말 「%s」 입니다(판단값 `넘긴몫까닭경보.미루기꼴` · `미루기끝자`). 지금 값을 둔다는 결정과 그 까닭을 적고, "
                "아직 정하지 않았으면 줄을 열어 둡니다" % 미)
    return None


def _다른결정말(사유, 설, x, t, 확인=None):
    """까닭 글에 확인 값과 다른 결정으로 읽히는 말(옛 글 대조의 거르개). 짧은 조각 목록. 닫는 조건이 아니다.
    고침 32회. 평가 · 철회 · 반대 말과 글로 쓴 수(`_까닭경보말`)를 더하고, 숫자 줄은 확인 값과 단위가 같은 숫자만 견준다(`_사실수거름`)."""
    s = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*$", "", "%s" % (사유 or "")).strip()
    낸 = []
    try:
        if t["갈래"] == "분류":
            for 글 in (_확인꼴까닭(s, 설, x), _결정대조(s, 설, x)):
                if not 글:
                    continue
                for 꼴 in (r"다른 분류 「[^」]+」", r"다른 스위치 값 「[^」]+」", r"부정 · 평가 표지 「[^」]+」", r"^사유는 [^,.]*?「[^」]+」"):
                    m = re.search(꼴, 글)
                    if m:
                        if m.group(0) not in 낸:
                            낸.append(m.group(0))
                        break
            for 조 in _행별다른분류(s, 설, t):
                if 조 not in 낸 and 조.replace("13번 ", "다른 분류 ", 1) not in 낸:
                    낸.append(조)
        elif t["갈래"] == "숫자":
            # 고침 33회(판정 19회차 W1). 아스키 음수 · 단위 없는 정수 · 큰 금액 단위 · 자리 말 · 빈 값 줄은 `_수까닭조각`
            for 조 in _수까닭조각(s, x, 설, t, 확인) + (_값말함(s) if not t["값"] else []):
                if 조 not in 낸:
                    낸.append(조)
        elif t["갈래"] == "구조":
            # 고침 33회(판정 19회차 W1 바 · W2). 가정 구조 칸. 빈 칸은 값 · 결정을 말한 꼴, 수 값은 숫자 견줌, 글 값은 다른 값을 말한 꼴
            v = t.get("값")
            if v is None:
                조들 = _값말함(s)
            elif isinstance(v, (int, float)):
                조들 = _수까닭조각(s, x, 설, {"값": [float(v)]}, 확인)
            else:
                조들 = [w for w in _값말함(s) if _붙임(v) not in _붙임(w)]
            낸 += [w for w in 조들 if w not in 낸]
        elif t["갈래"] == "원가대응":
            낸 += [w for w in _원가대응다른말(s, t) if w not in 낸]
    except Exception:                                       # noqa: BLE001
        pass
    for 조 in _까닭경보말(s, t):
        if 조 not in 낸:
            낸.append(조)
    try:
        낸 = _결정대상맞춤(낸, s, t, 확인, x)           # 고침 34회(판정 20회차 W1). 결정 꼴의 대상이 지금 값이 아니면 까닭경보
    except Exception:                                   # noqa: BLE001
        pass
    낸 += [w for w in (t or {}).get("가림경보") or [] if w not in 낸]      # 고침 37회. 지금 값을 버리는 말(`_기각가림`)
    return _가림표빼기(낸)


def _가림표빼기(말들):
    """고침 39회. 경보 조각에 남은 가림 표(□)를 걷는다(가린 글은 판별 재료일 뿐 사람에게 보일 말이 아니다)."""
    낸 = []
    for w in 말들:
        w2 = re.sub(r"\s{2,}", " ", re.sub(r"「\s+", "「", re.sub(r"\s*□+\s*", " ", w)))
        if w2 not in 낸:
            낸.append(w2)
    return 낸


def _행별다른분류(s, 설, t):
    """고침 31회(판정 17회차 B3). 분류 줄 까닭 글에서 「13번 N … X(으)로 둔다 · 본다」 의 X 가 그 행의 지금 값과 다르거나,
    행 번호 없이 적은 「X(으)로 둔다 · 본다」 의 X 가 어느 행의 지금 값에도 없으면 그 조각. 여러 행 줄(공급자금융 · 기타 계열)의 경보 재료다."""
    별 = 결정대조설정().get("별칭") or {}
    분류어 = [w for w in 설.get("스위치분류어") or [] if isinstance(w, str) and w]
    이름들 = sorted(set(분류어) | {k for k, v in 별.items() if isinstance(k, str) and k and v in 분류어}, key=len, reverse=True)
    if not 이름들:
        return []
    안읽 = _사유재료.get("엔진안읽음") or set()
    분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    지 = {"%s" % n: (분 if n in 안읽 else v) for n, v, _w in t["행"]}
    # 고침 33회(판정 19회차 W1 마). 까닭경보에서만 읽는 분류 별칭(net debt · EV 에서 빼는 항목. 판단값 `넘긴몫까닭경보.분류별칭`, 값이 목록이면 그 가운데 하나)
    덧별 = {k: v for k, v in (까닭경보설정().get("분류별칭") or {}).items() if isinstance(k, str) and k}
    이름들 = sorted(set(이름들) | set(덧별), key=len, reverse=True)
    낸 = []
    # 고침 37회(판정 23회차 한섬). 「37 행 … 성격이라 35 를 이자부부채로 옮긴다」 처럼 문장 안 이 줄의 행 번호(은 · 는 · 을 · 를 · 도)에서도 끊는다
    행끊 = "|".join(re.escape(k) for k in sorted(지, key=len, reverse=True)) or "(?!)"
    for 조 in re.split(r"(?=13번\s*\d+)|(?<=[.?!,])\s+|\s(?=(?:%s)\s*(?:은|는|을|를|도|행은|행도)\s)" % 행끊, s):
        m = re.match(r"\s*(?:13번\s*)?(\d+)\s*(?:은|는|행|번|을|를|도)", 조)       # 「13번 35 는 운전자본, 37 은 이자부부채로」 의 뒤 행도 잡는다
        m = m if (m and m.group(1) in 지) else None
        if not m and t.get("가리킨행") in 지:
            m = re.match(r"(.*)", t["가리킨행"])        # 고침 36회. 글이 이 줄의 행 하나를 가리키면(「37 에 들어 있어」) 그 행과 견준다
        가림 = 조
        for w in 이름들:
            for mm in re.finditer(re.escape(w) + r"\s*(?:으로|로)(?:\s*,|\s*(?:둔|두|본|보|넣|옮|분류|잡))", 가림):
                if re.match(r"\S{0,4}\s*(?:지\s*않|지\s*말|않|아니|말고)", 가림[mm.end():]):
                    continue
                이 = 덧별.get(w, 별.get(w, w))
                이들 = set(이) if isinstance(이, list) else {이}
                if m and m.group(1) in 지:
                    if 지[m.group(1)] not in 이들:
                        낸.append("13번 %s 「%s」" % (m.group(1), w))
                elif not (이들 & set(지.values())):
                    낸.append("다른 분류 「%s」" % w)
                elif len({v for v in 지.values() if v}) > 1 and not ({v for v in 지.values() if v} <= 이들):
                    # 고침 33회(판정 19회차 W1 아, 한섬 120c). 행마다 분류가 다른 줄에서 행 번호 없이 한 분류를 말하면 어느 행인지 모른다
                    # 고침 50회(헛 까닭경보). 글이 다른 행을 번호와 지금 분류로 따로 적었고 남은 행이 모두 이 분류면 그 남은 행이다
                    원 = "%s" % (t.get("원글") or s)          # 가리기 전 글로 본다(앞 단계가 행 조각을 가린다)
                    명 = {k for k in 지 if re.search(r"(?:13번\s*%s|(?<![\d.])%s\s*(?:은|는|행은|행도|도))(?!\d)[^.;]*?(?:%s)\s*(?:으로|로)\s*(?:둔|두|본|보|넣|분류)" % (k, k, "|".join(re.escape(n) for n in 이름들 if 덧별.get(n, 별.get(n, n)) == 지[k] or n == 지[k]) or "(?!)"), 원)}
                    if 명 and all(v in 이들 for k, v in 지.items() if k not in 명):
                        continue
                    낸.append("어느 행인지 없음 「%s」(지금 %s)" % (w, " · ".join("13번 %s %s" % kv for kv in 지.items())))
            가림 = re.sub(re.escape(w), lambda q: "□" * len(q.group(0)), 가림)
    return list(dict.fromkeys(낸))


def _받침더하기(c, 끝):
    """한글 글자 c 에 종성 끝(ㄴ=4)을 붙인 글자. 이미 받침이 있거나 한글이 아니면 None."""
    o = ord(c) - 0xAC00
    if not (0 <= o < 11172) or o % 28:
        return None
    return chr(0xAC00 + o + 끝)


def _존재서술풀기(s):
    """고침 41회(판정 27회차 E27-1). 「P 는 데 · 것에 · 점에 이견 · 반대 · 문제 · 이의 · 다툼 · 다른 의견이 없다」 는 명사의 존재를 말한다.
    P 의 극성을 뒤집지 않으므로 P 를 결정 문장으로 바꿔 읽는다(「같게 두는 데 이견이 없다」 를 「같게 둔다.」 로). 판단값 `넘긴몫까닭경보.가림.존재서술`
    (명사꼴 · 머리꼴 · 끝꼴). 근거 · 까닭 · 이유의 없다는 앞 명제를 받지 않는 말이라 그대로 둔다(보수 쪽). 설정이 없으면 글을 그대로 돌려준다."""
    for 키 in ("존재서술", "근거존재서술"):               # 근거존재서술: 「P 는 데 근거가 없지 않다 · 있다」(고침 41회 헛 까닭경보)
        s = _존재서술한(s, _가림설정().get(키))
    return s


def _존재서술한(s, 설):
    if not (isinstance(설, dict) and isinstance(설.get("명사꼴"), str) and 설["명사꼴"]):
        return s
    머 = 설.get("머리꼴") or "데|것에|점에"
    끝 = 설.get("끝꼴") or "없"
    try:
        꼴 = re.compile(r"(?P<p>[가-힣]+?)(?P<j>다는|라는|는)\s*(?:%s)\s*(?:는|도|대해서?는?|대하여)?\s*(?:%s)\s*(?:이|가|은|는|도)?\s*(?:전혀\s*)?(?:%s)[^\s.,;]*" % (머, 설["명사꼴"], 끝))
    except re.error:
        return s
    def 풀(m):
        p, j = m.group("p"), m.group("j")
        if j == "다는":
            return p + "다"
        if j == "라는":
            return p + "다"
        if j == "는":
            c = _받침더하기(p[-1], 4)
            return (p[:-1] + c + "다") if c else (p + "는다")
        return m.group(0)
    return 꼴.sub(풀, s)


def _현재말(줄기):
    """동사 줄기의 현재 서술 꼴(「바꾸」 는 「바꾼다」, 「받」 은 「받는다」, 「확정하」 는 「확정한다」)."""
    c = _받침더하기(줄기[-1], 4) if 줄기 else None
    return (줄기[:-1] + c + "다") if c else (줄기 + "는다")


def _이중부정풀기(s):
    """고침 41회(판정 27회차 E27-5). 결정 · 바꿈 동사(판단값 `넘긴몫까닭경보.가림.이중부정동사`)의 이중부정을 긍정 서술로 바꿔 읽는다.
    「바꾸지 않는 것은 아니다 · 확정하지 않은 것은 아니다 · 수용하지 않은 적이 없다 · 받아들이지 않은 바 없다 · 확정하지 않을 수 없다」 는 「바꾼다 · 확정한다 · 수용한다 ·
    받아들인다 · 확정한다」, 「받아들인 바 없지 않다 · 수용한 적이 없지 않다」 는 「받아들인다 · 수용한다」 다(바 · 적 없다를 부정 하나로 센다).
    「N 이 아니라고 볼 수 없다」 는 「N 이다」 다. 설정이 없으면 글을 그대로 돌려준다."""
    가 = _가림설정()
    동 = 가.get("이중부정동사")
    if not (isinstance(동, list) and 동):
        return s
    긍 = {}
    for e in 동:                                        # 줄기 또는 [줄기, 긍정 서술]
        if isinstance(e, str) and e:
            긍[e] = _현재말(e)
        elif isinstance(e, list) and len(e) == 2 and all(isinstance(w, str) and w for w in e):
            긍[e[0]] = e[1]
    if not 긍:
        return s
    줄기들 = sorted(긍, key=len, reverse=True)
    v = "|".join(re.escape(w) for w in 줄기들)
    관형 = {}
    for w in 줄기들:
        c = _받침더하기(w[-1], 4)
        관형[(w[:-1] + c) if c else (w + "은")] = w
    vn = "|".join(re.escape(w) for w in sorted(관형, key=len, reverse=True))
    끝아님 = r"(?:아니(?:다|었다|였다|며|고|지만|나|요)?(?![가-힣])|아님)"
    끝없음 = r"없(?:다|었다|음|었음|고|으며|으나|어서)?(?![가-힣])"
    아님 = r"(?:\s*(?:것|게|건)\s*(?:은|는|이|도)?\s*%s|\s*(?:바|적)\s*(?:이|가|은|는|도)?\s*%s)" % (끝아님, 끝없음)
    try:
        s = re.sub(r"(?<![가-힣])(?P<v>%s)\s*지\s*(?:않(?:은|는|았던|던)%s|않을\s*수\s*(?:가|는|도)?\s*%s)" % (v, 아님, 끝없음),
                   lambda m: 긍[m.group("v")], s)
        s = re.sub(r"(?<![가-힣])(?P<w>%s)\s*(?:바|적)\s*(?:이|가|은|는|도)?\s*없\s*지\s*(?:는|도)?\s*않(?:다|았다|음|았음|고)?(?![가-힣])" % vn,
                   lambda m: 긍[관형[m.group("w")]], s)
        꼴 = 가.get("아님볼수없음꼴")
        if isinstance(꼴, str) and 꼴:
            s = re.sub(꼴, lambda m: m.group("n") + "이다", s)
    except re.error:
        return s
    꼴 = 가.get("안수용꼴")                               # 고침 42회(판정 28회차 G28-6). 「P 는 안을 받았다 · 수용했다」 의 P 를 결정으로 읽는다
    if isinstance(꼴, str) and 꼴:
        def 풀(m):
            p, j = m.group("p"), m.group("j")
            if j in ("다는", "라는"):
                return p + "다"
            c = _받침더하기(p[-1], 4)
            return (p[:-1] + c + "다") if c else (p + "는다")
        try:
            s = re.sub(꼴, 풀, s)
        except re.error:
            pass
    return s


def _것과풀기(s):
    """고침 41회(판정 27회차 E27-3). 「13번 43 이 운전자본인 것과 같이 · 것처럼 · 것과 달리 …」 를 끊은 앞 조각은 다른 행 사실이다. 뒤 조각의 서술 극성과
    지시어는 그대로 판별하도록 견줌 말로 바꿔 읽는다(판단값 `넘긴몫까닭경보.가림.것과풀기꼴`).
    뒤 조각에 주어가 없으면 「이 행은 13번 43 과 같이(다르게) …」, 주어 뒤가 지시어면 「그렇게 · 그렇지 않 · 그렇다」 를 「13번 43 과 같이 · 같지 않 · 같다」 로,
    그 밖은 「13번 43 은 운전자본이다. …」 로 읽는다. 설정이 없으면 글을 그대로 돌려준다."""
    꼴 = _가림설정().get("것과풀기꼴")
    if not (isinstance(꼴, str) and 꼴):
        return s
    def 풀(m):
        n, v, k, 뒤 = m.group("n"), m.group("v"), m.group("k"), m.group("rest")
        와 = "과" if _받침수(n) else "와"
        달리 = bool(re.match(r"과\s*(?:달리|다르게)", k))
        주 = re.match(r"(?P<su>이\s*(?:행|줄|칸)|(?:13번\s*)?\d{1,3})\s*(?P<p>도|은|는|역시|이|가)\s+(?P<r>.*)$", 뒤, re.S)
        if not 주 and 달리:
            # 고침 42회(판정 28회차 G28-4). 「N 이 X 인 것과 달리 그렇지 않다」 의 지시어는 X 를 가리킨다(이 행은 X 가 아니다)
            지0 = re.match(r"그렇지\s*않(?P<e>고|으며|으나|지만)?[^\s.,;]*", 뒤)
            if 지0:
                return "이 행은 %s%s 아니%s%s" % (v, _조사(v, "이", "가"), 지0.group("e") and "고" or "다", 뒤[지0.end():])
        if not 주:
            if not 달리 and re.match(r"(?:두|둔|둘|보|본|볼|넣|분류|처리|하|한)", 뒤):
                return "이 행은 %s%s %s" % (v, _으로(v), 뒤)      # 「것과 같이 두지 않는다」 의 대상은 앞 조각의 값이다
            return "이 행은 %s %s %s %s" % (n, 와, "다르게" if 달리 else "같이", 뒤)
        r = 주.group("r")
        지 = re.match(r"그렇게(?=\s)|그렇지\s*않(?P<e>고|으며|으나|지만)?[^\s.,;]*|그렇다|그러하다", r)
        if not 지:
            return m.group(0)                            # 주어 뒤가 값 · 결정이면 앞 조각 가림(종전 `행조각끝꼴`)에 맡긴다
        w = 지.group(0)
        if w.startswith("그렇게"):
            바 = "%s%s" % (v, _으로(v))
        elif w.startswith("그렇지"):
            바 = "%s%s 아니%s" % (v, _조사(v, "이", "가"), 지.group("e") and "고" or "다")
        else:
            바 = "%s%s" % (v, "이다" if _받침(v) else "다")
        return "%s %s%s" % (뒤[:주.end("p")], 바, r[지.end():])
    try:
        return re.sub(꼴, 풀, s)
    except re.error:
        return s


def _이견설정():
    """고침 42회(판정 28회차 G28-2). 판단값 `넘긴몫까닭경보.가림.이견미결`(꼴 · 가림꼴 · 결정꼴). 없으면 빈 사전."""
    v = _가림설정().get("이견미결")
    return v if isinstance(v, dict) else {}


def _이견가림(s):
    """고침 42회(판정 28회차 G28-2). 「P 는 데 · 점에 이견 · 반대가 있다 · 있었으나 · 없지 않으나」 마디(판단값 `가림.이견미결.가림꼴`)를 걷는다.
    다툼이 있다는 명제 P 는 결정이 아니다(「-10% 로 바꾸는 데 반대가 있었다」 의 -10% · 「이자부부채로 옮기는 데 이견이 있다」 의 이자부부채). 설정이 없으면 그대로."""
    꼴 = _이견설정().get("가림꼴")
    제 = _이견설정().get("제안가림꼴")                      # 고침 46회(V32-1). 「X 로 두자는 이견」 의 X 는 다툰 쪽의 안이다. 견줄 결정이 아니다
    try:
        if isinstance(제, str) and 제:
            s = re.sub(제, " 이견", s)
    except re.error:
        pass
    if not (isinstance(꼴, str) and 꼴):
        return s
    try:
        return re.sub(꼴, " ", s)
    except re.error:
        return s


def _해소명제풀기(s):
    """고침 43회(판정 29회차 J29-1 · J29-2). 「P 는 데 이견이 있었으나 해소됐다」 · 「P 는 것을 완료했고 다시 볼 예정이다」 의 해소 · 완료는 결정의 시제다.
    결정 내용은 P 이므로 P 를 결정 문장(「P 는다.」)으로 바꿔 읽어 지금 값 · 견줄 행과 견준다. 판단값 `넘긴몫까닭경보.가림.해소명제`(꼴 목록,
    이름 붙은 묶음 p 는 명제 줄기, j 는 「는 · 다는 · 라는」). 설정이 없으면 그대로."""
    꼴들 = _가림설정().get("해소명제")
    if not isinstance(꼴들, list):
        return s
    def 풀(m):
        p, j = m.group("p").rstrip(), m.group("j")
        if j in ("다는", "라는"):
            return p + "다. "
        c = _받침더하기(p[-1], 4) if p else None
        return ((p[:-1] + c + "다") if c else (p + "는다")) + ". "
    for 꼴 in 꼴들:
        try:
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, 풀, s)
        except (re.error, IndexError):
            continue
    return s


def _영어풀기(s):
    """고침 42회(판정 28회차 G28-5). 영어 분류 결정(판단값 `넘긴몫까닭경보.가림.영어분류꼴`, 「changed to working capital」 은 「운전자본로 둔다」)과
    영어 견줄 행(`가림.영어행꼴`, 「13 row 43 · row 43 of sheet 13 · same as · follows · like 13 row 43」 은 「13번 43 과 같다」)을 한국어 꼴로 바꿔
    한국어 견줄 행과 같은 길로 판별한다. 설정이 없으면 그대로."""
    가 = _가림설정()
    분 = 가.get("영어분류꼴")
    if isinstance(분, dict) and isinstance(분.get("꼴"), str) and "%s" in 분["꼴"]:
        짝들 = [p for p in 분.get("분류") or [] if isinstance(p, list) and len(p) == 2 and all(isinstance(w, str) and w for w in p)]
        if 짝들:
            def 이름(c):
                return next((n for k, n in 짝들 if re.fullmatch("(?i)" + k, c.strip())), None)
            try:
                s = re.sub(분["꼴"] % "|".join("(?:%s)" % k for k, _n in 짝들),
                           lambda m: ("%s로 둔다" % 이름(m.group("c"))) if 이름(m.group("c")) else m.group(0), s)
            except re.error:
                pass
    for 짝 in 가.get("영어행꼴") or []:
        try:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        except re.error:
            continue
    return s


def _영어값결정풀기(s):
    """고침 44회(판정 30회차 M30-7). 영어 결정 값(판단값 `넘긴몫까닭경보.가림.영어값결정`, 「kept at 50 days · set to 24.2%」)을 「50일 로 둔다.」 꼴로 바꿔
    한국어 값 결정과 같은 길로 지금 값과 견준다. 설정이 없으면 그대로."""
    설 = _가림설정().get("영어값결정")
    if not (isinstance(설, dict) and isinstance(설.get("꼴"), str) and 설["꼴"]):
        return s
    단 = 설.get("단위") if isinstance(설.get("단위"), dict) else {}
    try:
        return re.sub(설["꼴"], lambda m: " %s%s 로 둔다. " % (m.group("v"), 단.get((m.group("u") or "").lower(), "")), s)
    except (re.error, IndexError):
        return s


def _빈까닭(s, 설, x):
    """고침 42회(판정 28회차 G28-5). 판단값 `넘긴몫사유.빈까닭`. 까닭 마디(because · since · due to 뒤, 때문 · 탓 앞)에 사실(`_사유사실`, 일반말에 `빈까닭.일반말` 을 더함)이
    하나도 없거나, 영어 까닭 마디 밖에 결정 말(`결정꼴`)도 출처 밖 사실도 없으면 그 까닭 조각. 표식 낱말(`영어사실.표식낱말`)이 붙은 글에 출처 밖 사실이 없어도 그 조각. 아니면 None."""
    빈 = 설.get("빈까닭")
    if not isinstance(빈, dict):
        return None
    설2 = dict(설)
    설2["일반말"] = list(설.get("일반말") or []) + [w for w in 빈.get("일반말") or [] if isinstance(w, str)]
    영 = 설2.get("영어사실") if isinstance(설2.get("영어사실"), dict) else {}
    if 영:
        영 = dict(영)
        영["일반말"] = list(영.get("일반말") or []) + [w for w in 빈.get("일반말") or [] if isinstance(w, str)]
        설2["영어사실"] = 영
    결 = 빈.get("결정꼴")
    try:
        for 키 in ("영어까닭꼴", "한국까닭꼴"):
            꼴 = 빈.get(키)
            if not (isinstance(꼴, str) and 꼴):
                continue
            for m in re.finditer(꼴, s):
                r = m.group("r") or ""
                행 = _영어설정(설).get("행꼴")
                if (isinstance(행, str) and 행 and re.search(행, r)) or re.search(r"13번\s*\d", r):
                    continue                            # 고침 44회(M30-7 지나친 거절). 「because 13 row 14 is the same」 의 견줄 행은 까닭이다
                if not (_사유사실(r, 설2, x) - {"출처"}) and not _출처있음(r, 설2):
                    return re.sub(r"\s+", " ", m.group(0)).strip()[:40] or 키
                if 키 == "영어까닭꼴":
                    남 = s[:m.start()] + " " + s[m.end():]
                    if not (isinstance(결, str) and 결 and re.search(결, 남)) and not (_사유사실(남, 설2, x) - {"출처"}):
                        return re.sub(r"\s+", " ", m.group(0)).strip()[:40]
        표 = [w for w in ((설.get("영어사실") or {}).get("표식낱말") or []) if isinstance(w, str) and w] if isinstance(설.get("영어사실"), dict) else []
        if any(re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(w), s) for w in 표) and not (_사유사실(s, 설2, x) - {"출처"}):
            return next(w for w in 표 if re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(w), s))
    except re.error:
        return None
    return None


_원문글캐시 = {}


def _영어설정(설):
    """고침 43회(미국시험 8 새 결함 2 · 3, 판정 29회차 J29-9). 판단값 `넘긴몫사유.영어사유`. 없으면 빈 사전."""
    v = (설 or {}).get("영어사유")
    return v if isinstance(v, dict) else {}


def _영어글(s, 설):
    """한글이 없고 로마자 낱말이 있는 글(표식 낱말 `영어사실.표식낱말` 은 걷고 본다)."""
    표 = [w for w in (((설 or {}).get("영어사실") or {}).get("표식낱말") or []) if isinstance(w, str) and w]
    for w in sorted(표, key=len, reverse=True):
        s = re.sub(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(w), " ", s)
    return (not re.search(r"[가-힣]", s)) and bool(re.search(r"[A-Za-z]{2,}", s)), s


def _영어까닭(s, 설, x=None):
    """영어 글의 까닭: 출처 낱말(`영어사유.출처꼴`) · 견줄 행 · 근거 머리(`근거머리꼴`, per · according to · based on 뒤 낱말) · 사실 숫자(`사실수꼴`, 연도 · 문서 번호 ·
    행 번호 밖) 가운데 첫 조각, 그것도 없으면 이 줄 글에 없는 사실 낱말(`_사유사실`, 일반말 밖)이 `까닭사실최소` 개 이상일 때 그 낱말들. 없으면 None."""
    영 = _영어설정(설)
    try:
        for 키 in ("출처꼴", "행꼴", "근거머리꼴"):
            m = re.search(영.get(키) or "(?!)", s)
            if m:
                return m.group(0)
        for q in re.finditer(영.get("사실수꼴") or "(?!)", s):
            w = q.group(0)
            if re.fullmatch(r"(?:19|20)\d{2}", w) or re.search(r"(?i)(?:row|note|page|p\.|item|exhibit|FY|Q)\s*$", s[:q.start()]):
                continue
            return w
        사 = _사유사실(s, 설, x) - {"출처"}
        if len(사) >= _설정수(설, "까닭사실최소", 2):
            return " · ".join(sorted(사))[:40]
    except re.error:
        return None
    return None


def _원문글(폴더):
    """폴더(`_raw`) 안 공시 원문(htm · html · txt, 판단값 `영어사유.원문꼴`)을 이은 글. 캐시한다. 없으면 빈 글."""
    if not 폴더:
        return ""
    if 폴더 in _원문글캐시:
        return _원문글캐시[폴더]
    import glob
    꼴들 = _영어설정(정렬설정()[1]).get("원문꼴") or ["*.htm", "*.html"]
    글 = []
    for 꼴 in 꼴들:
        for p in sorted(glob.glob(os.path.join(폴더, 꼴))):
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    글.append(f.read())
            except OSError:
                continue
    _원문글캐시[폴더] = "\n".join(글)
    return _원문글캐시[폴더]


def _문서원문글(폴더, 종류):
    """고침 44회(미국시험 9 새 결함 2). 폴더(`_raw`) 안에서 문서 종류(10-K · 10-Q · 8-K, 판단값 `영어사유.문서원문꼴`)에 맞는 원문만 이은 글.
    종류가 없으면 SEC 원문 셋을 모두 이은 글. 맞는 파일이 없으면 빈 글. 태그를 걷고 공백을 맞춘다. 캐시한다."""
    if not 폴더:
        return ""
    k = (폴더, 종류 or "*")
    if k in _원문글캐시:
        return _원문글캐시[k]
    import glob
    꼴표 = _영어설정(정렬설정()[1]).get("문서원문꼴") or {}
    꼴들 = (꼴표.get(종류) or []) if 종류 else [c for v in 꼴표.values() for c in (v or [])]
    글, 본 = [], set()
    for 꼴 in 꼴들:
        for q in sorted(glob.glob(os.path.join(폴더, 꼴))):
            if q in 본:
                continue
            본.add(q)
            try:
                with open(q, "r", encoding="utf-8", errors="ignore") as f:
                    글.append(f.read())
            except OSError:
                continue
    t = "\n".join(글)
    t = re.sub(r"<[^>]{0,2000}>", " ", t)
    t = t.replace("&amp;", "&").replace("&#160;", " ").replace("&nbsp;", " ")
    _원문글캐시[k] = re.sub(r"\s+", " ", t)
    return _원문글캐시[k]


def _문서원문글들(폴더, 종류):
    """고침 47회(미국시험 12 새 결함 6). `_문서원문글` 과 같은 길로 문서 파일마다 따로 정리한 글 목록. 캐시한다."""
    if not 폴더:
        return []
    k = (폴더, 종류 or "*", "파일마다")
    if k in _원문글캐시:
        return _원문글캐시[k]
    import glob
    꼴표 = _영어설정(정렬설정()[1]).get("문서원문꼴") or {}
    꼴들 = (꼴표.get(종류) or []) if 종류 else [c for v in 꼴표.values() for c in (v or [])]
    낸, 본 = [], set()
    for 꼴 in 꼴들:
        for q in sorted(glob.glob(os.path.join(폴더, 꼴))):
            if q in 본:
                continue
            본.add(q)
            try:
                with open(q, "r", encoding="utf-8", errors="ignore") as f:
                    t = f.read()
            except OSError:
                continue
            t = re.sub(r"<[^>]{0,2000}>", " ", t)
            import html                                 # 「STOCKHOLDERS&#8217; EQUITY」 같은 글자 참조도 풀어 주석 머리를 읽는다
            t = html.unescape(t.replace("&#160;", " ").replace("&nbsp;", " "))
            낸.append(re.sub(r"\s+", " ", t))
    _원문글캐시[k] = 낸
    return 낸


def _절글(s, m):
    """고침 47회. 조각 m 이 든 절(쌍반점 · 마침표로 나눔)."""
    a = max(s.rfind(";", 0, m.start()), s.rfind(". ", 0, m.start()))
    b = [i for i in (s.find(";", m.end()), s.find(". ", m.end())) if i >= 0]
    return s[a + 1:(min(b) if b else len(s))]


def _절문서종류(s, m):
    """고침 47회(미국시험 12 새 결함 6). 주석 인용 m 이 든 절(쌍반점 · 마침표로 나눔)에 적은 문서 종류(10-K · 10-Q · 8-K). 하나만 있으면 그 종류, 아니면 None."""
    a = max(s.rfind(";", 0, m.start()), s.rfind(". ", 0, m.start()))
    b = [i for i in (s.find(";", m.end()), s.find(". ", m.end())) if i >= 0]
    종들 = {_문서종류(q.group(0)) for q in re.finditer(r"(?i)(?<![A-Za-z\d-])(?:10-K|10-Q|8-K)(?![A-Za-z\d])", s[a + 1:(min(b) if b else len(s))])}
    종들.discard(None)
    return 종들.pop() if len(종들) == 1 else None


def _문서종류(d):
    d = (d or "").upper()
    return d if d in ("10-K", "10-Q", "8-K") else None


def _영어사실못맞댐(s, 설, x=None):
    """고침 43회(J29-9). 영어 까닭 글이 출처가 보인다고 적은 수(`영어사유.읽음꼴` 뒤의 `사실수꼴`)가 공시 원문(`_원문글`)에 없거나,
    맞대 볼 수 없는 사실(`맞댈사실꼴`, 「reports one segment」)이면 그 조각 목록. 원문이 없으면 수는 「원문 없음」 조각으로 낸다."""
    영 = _영어설정(설)
    낸 = []
    try:
        읽 = 영.get("읽음꼴")
        원 = None
        for q in re.finditer(영.get("사실수꼴") or "(?!)", s):
            w = q.group(0)
            if re.fullmatch(r"(?:19|20)\d{2}", w) or not (isinstance(읽, str) and 읽 and re.search(읽, s[:q.start()])):
                continue
            if 원 is None:
                원 = _원문글(_사유재료.get("폴더"))
            if not 원:
                낸.append("원문이 없어 맞대지 못한 수 「%s」" % w)
                continue
            파 = 영.get("파생수앞꼴")                       # 고침 49회(미국시험 14 새 9). 「annualized sales of about 78,400」 은 글쓴이가 셈한 수다(셈은 수맞춤이 본다)
            if isinstance(파, str) and 파 and re.search(파, s[max(0, q.start() - 60):q.start()]):
                continue
            if not re.search(r"(?<![\d,.])%s(?![\d]|,\d)" % re.escape(w), 원) and not _companyfacts수있음(w, s, 영):
                낸.append("출처에서 읽지 못한 수 「%s」" % w)
        예 = 영.get("예외꼴")                             # 「follows 13 row 37 except for …」 는 견줌에 예외를 둔 말이다
        if isinstance(예, str) and 예:
            for m in re.finditer(예, s):
                낸.append("예외를 둔 말 「%s」" % re.sub(r"\s+", " ", m.group(0)).strip())
                break
        for 꼴 in 영.get("맞댈사실꼴") or []:
            if isinstance(꼴, str) and 꼴:
                for m in re.finditer(꼴, s):
                    낸.append("맞대 보지 못한 사실 「%s」" % re.sub(r"\s+", " ", m.group(0)).strip())
        낸 += _영어주석부정맞댐(s, 영, x)                  # 고침 44회(미국시험 9 새 결함 2). 주석 번호 · 부정 주장도 원문과 맞댄다
        낸 += _영어수맞춤(s, 영)                          # 고침 47회(미국시험 12). 회전일 · 비율 셈과 결정 값을 글 안에서 맞댄다
        빈 = 영.get("빈판정꼴")
        if isinstance(빈, str) and 빈 and re.search(빈, s):
            낸.append("무엇을 봤는지 없이 판정만 적은 말 「%s」" % re.search(빈, s).group(0).strip(" :;,."))
    except re.error:
        return 낸
    return 낸


def _companyfacts수있음(w, s, 영):
    """고침 49회(미국시험 14 새 9). 글이 companyfacts 를 출처로 댔으면(판단값 `영어사유.companyfacts꼴`) 수 w 가 `_raw/companyfacts.json` 의 값
    (그대로 · 천 · 백만 배)에 있는가. 파일이 없거나 출처로 대지 않았으면 거짓."""
    꼴 = 영.get("companyfacts꼴")
    try:
        if not (isinstance(꼴, str) and 꼴 and re.search(꼴, s)):
            return False
        폴 = _사유재료.get("폴더")
        k = ("companyfacts수", 폴)
        if k not in _원문글캐시:
            값 = {}
            p = os.path.join(폴 or "", "companyfacts.json")
            if os.path.isfile(p):
                d = json.load(io.open(p, encoding="utf-8"))
                for tx in (d.get("facts") or {}).values():
                    for 태, c in tx.items():
                        for u in (c.get("units") or {}).values():
                            for e in u:
                                if isinstance(e.get("val"), (int, float)):
                                    값.setdefault(float(e["val"]), set()).add((태.lower(), "%s" % (e.get("end") or "")[:4], "%s" % (e.get("fy") or "")))
            _원문글캐시[k] = 값
        v = float(w.replace(",", ""))
        흔 = set(x.lower() for x in (영.get("주석흔한말") or []) if isinstance(x, str)) | {"companyfacts", "shows", "fiscal", "before", "column", "model", "outside", "about"}
        줄기 = {x.lower()[:5] for x in re.findall(r"[A-Za-z]{5,}", s) if x.lower() not in 흔}
        해들 = set(re.findall(r"(?<!\d)(?:19|20)\d{2}(?!\d)", s))
        for f in (1.0, 1e3, 1e6):                      # 값이 있고 그 태그 이름이 글의 낱말(앞 다섯 글자)을 담을 때만 맞다(우연히 같은 수를 받지 않게). 글에 해가 있으면 그 해의 값이어야 한다
            if any(any(q in 태 for q in 줄기) and (not 해들 or 끝 in 해들 or fy in 해들) for 태, 끝, fy in _원문글캐시[k].get(v * f, ())):
                return True
        return False
    except (OSError, ValueError, TypeError, AttributeError, re.error):
        return False


def _영어수맞춤(s, 영):
    """고침 47회(미국시험 12 구조 줄 거짓 수). 영어 까닭 글 안의 셈(「A over B is C days · A on B is C% · A is C% of B」, 판단값 `영어사유.수맞춤.셈꼴`)을
    다시 셈해(일수는 `일수` 의 기간 가운데 하나, 허용 `허용`) 맞지 않으면, 결정 값(「kept at 60 days」, `결정꼴`)과 단위가 같은 다른 수(`다른수꼴`)가
    대조 말(`대조말`, vs · against · less · before 따위) 없이 적혔으면 그 조각. 설정이 없으면 빈 목록."""
    설 = 영.get("수맞춤")
    if not isinstance(설, dict):
        return []
    낸 = []
    def 수(w):
        return float(w.replace(",", ""))
    try:
        일수 = [float(d) for d in (설.get("일수") or [365]) if isinstance(d, (int, float))]
        기 = 설.get("기간일수")                          # 고침 48회(미국시험 13 11회차 잔여). 기간 말이 없으면 한 해 일수로만 다시 센다(273일로 맞춰 거짓 수가 지나가지 않게)
        if isinstance(기, dict) and isinstance(기.get("기본"), list):
            일수 = [float(d) for d in 기["기본"] if isinstance(d, (int, float))]
            for 꼴, ds in (기.get("말") or {}).items():
                if re.search(꼴, s):
                    일수 += [float(d) for d in ds if isinstance(d, (int, float))]
        허 = float(설.get("허용") or 0.03)
        s = re.sub(r"\b(?:19|20)\d{2}-\d{2}-\d{2}\b", "DATE", s)    # 고침 49회(미국시험 14 새 9). 「17,138 at 2026-09-30 over」 의 날짜는 셈의 수가 아니다
        for 꼴 in 설.get("셈꼴") or []:
            for m in re.finditer(꼴, s):
                a, b, c, u = 수(m.group("a")), 수(m.group("b")), 수(m.group("c")), m.group("u").lower()
                if not b:
                    continue
                r = a / b
                맞 = (any(abs(c - r * d) <= max(1.5, 허 * c) for d in 일수) if u.startswith("day")
                      else abs(c - r * 100) <= max(0.15, 허 * c))
                if not 맞:
                    낸.append("셈이 맞지 않는 수 「%s」(다시 셈하면 %s)" % (re.sub(r"\s+", " ", m.group(0)).strip()[:60],
                              ("%.1f days" % (r * 365)) if u.startswith("day") else ("%.1f%%" % (r * 100))))
        if not re.search(설.get("대조말") or "(?!)", s):
            for m in re.finditer(설.get("결정꼴") or "(?!)", s):
                v, u = 수(m.group("v")), m.group("u").lower()
                for q in re.finditer(설.get("다른수꼴") or "(?!)", s):
                    if q.start() < m.end() and q.end() > m.start():
                        continue
                    if q.group("u").lower()[:1] == u[:1] and abs(수(q.group("n")) - v) > 1e-9:
                        낸.append("결정 값과 다른 출처 수 「%s」(결정 %s)" % (q.group(0).strip(), m.group(0).strip()))
                        break
    except (re.error, ValueError, IndexError, ZeroDivisionError):
        return 낸
    return 낸


def _영어주석부정맞댐(s, 영, x=None):
    """고침 44회(미국시험 9 새 결함 2). 영어 사유의 주석 번호(판단값 `영어사유.주석번호꼴`)는 SEC 원문(`문서원문꼴`)이 있을 때 그 번호가 원문에 있는지,
    부정 주장(`부정주장꼴`, 「no NOL carryforward in the 10-K · the 10-K shows no separate line」)은 그 대상(`부정주장낱말`, 대상이 일반말이면 줄 글에서)이
    원문에 있는지 맞댄다. 조각 목록: 「원문에 없는 주석 번호」 · 「원문에 있는 항목을 없다고 한 말」 · 「원문이 없어 맞대지 못한 말」."""
    폴 = _사유재료.get("폴더")
    낸 = []
    try:
        sec = bool(_문서원문글(폴, None))
        꼴 = 영.get("주석번호꼴")
        if isinstance(꼴, str) and 꼴 and sec:
            for m in re.finditer(꼴, s):
                종 = _문서종류(m.group("d")) or _절문서종류(s, m)
                원 = _문서원문글(폴, 종) if 종 else _문서원문글(폴, None)
                # 고침 47회(미국시험 12 새 결함 6). 주석 구간은 문서 파일마다 찾는다(이은 글에서는 뒤 문서의 「1. 제목」 이 앞 문서 주석 머리를 가린다).
                # 주석 n 은 그 머리부터 다음 주석 머리까지의 구간에서 사실을 찾는다
                파일들 = _문서원문글들(폴, 종) or ([원] if 원 else [])
                n = int(m.group("n"))
                구간들 = [g for g in (_주석구간(w, n, 영) for w in 파일들) if g]
                덧 = re.match(r"\s*(?:/|and|&|,)\s*(\d{1,2})(?![\d.])", s[m.end():])   # 고침 49회(미국시험 14 새 9). 「Notes 8/9 · Notes 3 and 13」 은 두 주석을 함께 본다
                if 덧:
                    구간들 += [g for g in (_주석구간(w, int(덧.group(1)), 영) for w in 파일들) if g]
                if not 원:
                    낸.append("원문이 없어 맞대지 못한 말 「%s」" % m.group(0).strip())
                elif not 구간들 and not any(re.search(r"(?i)(?<![A-Za-z])note\s*%s(?![\d])" % m.group("n"), w) for w in 파일들):
                    낸.append("원문에 없는 주석 번호 「%s」" % m.group(0).strip())
                elif not any(_주석주장맞음(g, s, m, 영) for g in 구간들):
                    # 고침 45회(미국시험 10 결함 2). 주석이 있어도 그 주석에서 적은 사실(수 · 낱말)을 찾지 못하면 맞대지 못한 인용이다
                    낸.append("원문에서 확인하지 못한 주석 인용 「%s」(그 주석에 적은 사실이 없음)" % m.group(0).strip())
        꼴 = 영.get("부정주장꼴")
        표 = [e for e in 영.get("부정주장낱말") or [] if isinstance(e, dict) and isinstance(e.get("말"), str) and isinstance(e.get("원문"), str)]
        일 = 영.get("부정주장일반말")
        if isinstance(꼴, str) and 꼴 and 표:
            for m in re.finditer(꼴, s):
                gd = m.groupdict()
                w = re.sub(r"\s+", " ", (gd.get("w") or gd.get("w2") or gd.get("w3") or gd.get("w4") or gd.get("w5") or gd.get("w6") or gd.get("w7") or "")).strip()
                종 = _문서종류(gd.get("d") or gd.get("d2") or gd.get("d5")) or _절문서종류(s, m)
                일반 = bool(isinstance(일, str) and 일 and re.search(일, w))
                대 = re.sub(r"\s+", " ", "%s" % ((x or {}).get("글") or "")) if 일반 else w
                번 = "%s" % ((x or {}).get("번호") or "")
                e = None
                if 일반 and 번:                            # 고침 45회(미국시험 10 결함 2). 「no such item」 은 줄 번호로 대상을 고른다(판단값 `부정주장낱말.행`)
                    e = next((e for e in 표 if 번 in [("%s" % v) for v in (e.get("행") or [])]), None)
                if e is None:
                    e = next((e for e in 표 if re.search(e["말"], 대)), None)
                if e is None:
                    continue                            # 대상을 못 읽으면 맞대지 않는다
                원 = _문서원문글(폴, 종) if 종 else _문서원문글(폴, None)
                조 = re.sub(r"\s+", " ", m.group(0)).strip()
                if not 원:
                    if sec or 종:
                        낸.append("원문이 없어 맞대지 못한 말 「%s」" % 조)
                    continue
                # 고침 47회(미국시험 12 새 결함 6 · 7). 없음 주장이 주석을 가리키면 그 주석 구간 안에서만 맞대고, 아니면 문서 파일을 새 것부터 본다
                # (10-Q 둘을 이은 글에서 앞 분기 값 「Inventories 4,647」 을 인용하지 않게, 재무기준일 문서의 값을 먼저)
                주n = gd.get("n3") or next((q.group("n") for q in re.finditer(영.get("주석번호꼴") or "(?!)", _절글(s, m))), None)
                파일들 = list(reversed(_문서원문글들(폴, 종))) or [원]
                if 주n:
                    구들 = [g for g in (_주석구간(f, int(주n), 영) for f in 파일들) if g]
                    if 구들:
                        파일들 = 구들
                줄꼴 = 영.get("부정주장줄말")             # 고침 45회. 「no separate line · no split」 은 표 줄(이름 뒤 금액, `줄원문`)로 맞댄다
                원꼴 = e["원문"]
                if isinstance(줄꼴, str) and 줄꼴 and re.search(줄꼴, w) and isinstance(e.get("줄원문"), str) and e["줄원문"]:
                    원꼴 = e["줄원문"]
                q = next((q for q in (re.search(원꼴, f) for f in 파일들) if q), None)
                딴주 = [z.group("n") for z in re.finditer(영.get("주석번호꼴") or "(?!)", s) if z.group("n") != 주n]
                if q is None and 주n and not 딴주:       # 가리킨 주석에 없어도 같은 문서의 다른 곳에 있으면 그 주석을 잘못 가리킨 없음 주장이다(고침 49회. 글이 다른 주석에서 그 항목을 따로 댔으면 아니다)
                    q = next((q for q in (re.search(원꼴, f) for f in reversed(_문서원문글들(폴, 종))) if q), None)
                if q:
                    낸.append("원문에 있는 항목을 없다고 한 말 「%s」(원문에 「%s」)" % (조, q.group(0)))
    except (re.error, IndexError):
        return 낸
    return 낸


def _주석구간(원, n, 영):
    """고침 45회(미국시험 10 결함 2). 원문 글에서 주석 n 의 본문 구간(머리 「NOTE 7 SHARE-BASED · Note 9. Goodwill」 부터 다음 주석 머리까지)을 이은 글.
    「see Note 7 · Note 7 to the」 같은 참조와 목차(구간이 `주석구간최소` 자 아래)는 뺀다. 못 찾으면 빈 글."""
    k = ("주석", id(원), n)
    if k in _원문글캐시:
        return _원문글캐시[k]
    머 = r"(?<![A-Za-z])(?:NOTE|Note)\s*%d\s*[:.\-]?\s*(?=[A-Z])"
    최소 = 영.get("주석구간최소") if isinstance(영.get("주석구간최소"), int) else 400
    상한 = 영.get("주석구간상한") if isinstance(영.get("주석구간상한"), int) else 60000
    구 = []
    # 고침 46회(미국시험 11 새 결함 4). 머리 꼴을 넓힌다(판단값 `영어사유.주석머리꼴`, %d 자리에 번호): 「3.PROPERTY AND LEASES · 3. PROPERTY · NOTE 3 -」.
    # 번호 · 대문자 제목 꼴(「n. TITLE」)은 위험 요인 목록 같은 앞 글을 잡지 않게, 「1. 제목」 뒤에 「2. 제목」 이 오는 주석 첫머리부터만 본다
    머들 = [w for w in (영.get("주석머리꼴") or []) if isinstance(w, str) and "%d" in w] or [머]
    try:
        시작 = 0
        첫 = 영.get("주석첫머리꼴")
        if isinstance(첫, str) and 첫 and any(w != 머 for w in 머들):
            for q1 in re.finditer(첫 % 1, 원):
                if re.compile(첫 % 2).search(원, q1.end(), q1.end() + 상한 * 2):
                    시작 = q1.start()
        머 = "(?:%s)" % "|".join(머들)
        다음꼴 = re.compile(머.replace("%d", "%d" % (n + 1)))
        뒤꼴 = re.compile("|".join(머.replace("%d", "%d" % k) for k in (n + 2, n + 3)))   # 고침 47회. 다음 머리를 못 읽으면 그다음 주석 머리에서 끊는다
        for m in re.finditer(머.replace("%d", "%d" % n), 원):
            if re.search(r"(?i)(?:see|in|to|of|and|within|under|per|refer)\s*$", 원[max(0, m.start() - 14):m.start()]):
                continue
            if m.start() < 시작 and not re.match(r"(?i)note", m.group(0)):
                continue
            q = 다음꼴.search(원, m.end()) or 뒤꼴.search(원, m.end())
            if re.match(r"(?i)note", m.group(0)):          # 고침 49회(미국시험 14 새 9). 「NOTE 1:」 머리면 다음 「NOTE 2:」 까지 본다(주석 안 「2. TITLE」 목록에서 끊지 않게)
                q2 = next((z for z in re.compile(r"(?<![A-Za-z])(?:NOTE|Note)\s*%d\s*[:.\-]?\s*(?=[A-Z])" % (n + 1)).finditer(원, m.end(), m.end() + 상한)
                           if not re.search(r"(?i)(?:see|in|to|of|and|within|under|per|refer)\s*$", 원[max(0, z.start() - 14):z.start()])), None)
                if q2:
                    q = q2
            끝 = min(q.start() if q else len(원), m.end() + 상한)
            괄 = m.group(0).lstrip("\u200b \t").startswith("(")
            if 괄:                                      # 고침 50회(미국시험 15 새 6). 괄호 번호 머리의 마지막 주석은 다음 Item 머리에서 끊는다
                it = re.compile(r"(?<![A-Za-z])(?:Item|ITEM)\s+\d[A-Z]?\.\s").search(원, m.end(), 끝)
                끝 = it.start() if it else 끝
            if 끝 - m.end() < 최소 and not re.search(r"\d{1,3},\d{3}", 원[m.end():끝]) and not 괄:   # 고침 50회(미국시험 15 새 6). 「(23) Subsequent Event」 꼴 머리는 목차가 아니다
                continue                                # 고침 48회(미국시험 13). 짧은 주석(표 하나)은 천 단위 수가 있으면 목차가 아니다
            구.append(원[m.start():끝])
    except re.error:
        구 = []
    if not 구:
        구 = _주석문장구간(원, n, 영, 최소, 상한)
    _원문글캐시[k] = " ".join(구)
    return _원문글캐시[k]


def _주석문장구간(원, n, 영, 최소, 상한):
    """고침 47회(미국시험 12 새 결함 6). 제목이 문장 꼴인 주석 머리(「9. Property, plant and equipment」, 판단값 `영어사유.주석문장머리꼴`)는 주석 첫머리
    (`주석시작꼴`, 「Notes to Consolidated Financial Statements」 뒤 3,000자 안의 「1.」, 목차를 건너 마지막 것) 뒤에서만 읽는다. 그 머리마다 다음 번호 머리까지를
    구간 후보로 모은다(목록 속 번호가 섞일 수 있어 후보 모두를 돌려준다). 못 찾으면 빈 목록."""
    머, 시꼴 = 영.get("주석문장머리꼴"), 영.get("주석시작꼴")
    if not (isinstance(머, str) and "%d" in 머 and isinstance(시꼴, str) and 시꼴):
        return []
    try:
        시작 = None
        for q in re.finditer(시꼴, 원):
            q1 = re.compile(머 % 1).search(원, q.end(), q.end() + 3000)
            if q1:
                시작 = q1.start()
        if 시작 is None:
            return []
        다음 = re.compile("|".join(머 % k for k in (n + 1, n + 2)))
        구 = []
        for m in re.compile(머 % n).finditer(원, 시작):
            q = 다음.search(원, m.end())
            끝 = min(q.start() if q else len(원), m.end() + 상한)
            if 끝 - m.end() >= 최소 or re.search(r"\d{1,3},\d{3}", 원[m.end():끝]):   # 고침 48회(미국시험 13). 「8. Inventories」 표 하나뿐인 짧은 주석
                구.append(원[m.start():끝])
        return 구
    except re.error:
        return []


def _주석주장맞음(구간, s, m, 영):
    """고침 45회(미국시험 10 결함 2). 주석 인용 m 이 든 절(쌍반점 · 마침표로 나눔)이 그 주석에서 읽었다고 적은 사실이 주석 구간에 있는가.
    절의 사실 수(결정 값 · 연도 · 날짜 · 문서 번호 · 행 번호 밖)가 있으면 그 가운데 하나가 구간에 있어야 하고, 수가 없으면 읽음 말
    (`영어사유.주석읽음꼴`, gives · shows) 뒤 낱말(`주석낱말최소` 자 이상, 흔한 말 `주석흔한말` 밖)이 모두 구간에 있어야 한다. 사실이 없으면 거짓."""
    if not 구간:
        return False
    a = max(s.rfind(";", 0, m.start()), s.rfind(". ", 0, m.start()))
    b = [i for i in (s.find(";", m.end()), s.find(". ", m.end())) if i >= 0]
    절 = s[a + 1:(min(b) if b else len(s))]
    절 = 절.replace(m.group(0), " ")
    없꼴 = 영.get("주석없음절꼴")                         # 고침 47회(미국시험 12 새 결함 6). 「Note 1 lists no X · is not split」 는 없음 주장이다. 낱말 맞대기는 없음 주장 맞대기에 맡긴다
    if isinstance(없꼴, str) and 없꼴 and re.search(없꼴, 절):
        return True
    절 = re.sub(영.get("달날꼴") or "(?!)", " ", 절)     # 고침 47회. 「May 11, 2026」 의 날은 사실 수가 아니다
    절 = re.sub(r"(?i)\b(?:FY|Q[1-4])\s*\d{2,4}\b|\b[1-4]Q\d{2}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{10}-\d{2}-\d{6}\b|(?<![A-Za-z])(?:10-K|10-Q|8-K)(?![A-Za-z])", " ", 절)
    절 = re.sub(r"(?i)\brows?\s+\d{1,3}(?:\s*(?:and|,|&)\s*\d{1,3})*", " ", 절)
    절 = re.sub(r"(?i)(?<![A-Za-z])(?:set|kept|left|keep|leave|moved?|changed?|held)\s+(?:it\s+)?(?:to|at|as)\s+-?\d[\d,.]*\s*%?", " ", 절)
    본 = 구간
    수들 = [q for q in re.finditer(r"(?<![\w.,])(-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?)(\s*(?:%|percent))?", 절) if not re.fullmatch(r"(?:19|20)\d{2}", q.group(1))]
    if 수들:
        for q in 수들:
            v = q.group(1)
            vs = {v, re.sub(r"\.0+$", "", v)}
            for w in vs:
                배 = re.match(r"\s*(billion|million|thousand)\b", 절[q.end():], re.I)
                if q.group(2):
                    꼴 = r"(?<![\d.,])%s(?:\.0+)?\s*(?:%%|percent)" % re.escape(w)
                elif 배:                                # 고침 48회(미국시험 13). 「3.1 billion」 은 단위 말까지 같아야 맞는다(별첨 번호 3.1 과 맞지 않게)
                    꼴 = r"(?i)(?<![\d.,])\$?\s*%s\s*%s" % (re.escape(w), 배.group(1))
                else:
                    꼴 = r"(?<![\d.,])%s(?![\d]|[.,]\d)" % re.escape(w)
                if re.search(꼴, 본):
                    return True
        return False
    읽 = 영.get("주석읽음꼴") or r"(?i)(?<![A-Za-z])(?:gives?|shows?|reports?|states?|discloses?|lists?|says?)\s+"
    q = re.search(읽, 절)
    if not q:
        제 = re.match(r"\s*[:.\-]?\s*((?:[A-Z][A-Za-z&,'-]*\s*){1,5})", s[m.end():])     # 고침 49회(미국시험 14 새 9). 「Note 6 Inventories」 처럼 주석 제목만 댄 인용은 제목을 주석 머리와 맞댄다
        낱 = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", 제.group(1))] if 제 else []
        return bool(낱) and all(re.search(r"(?i)(?<![A-Za-z])%s" % re.escape(w), 본[:300]) for w in 낱)
    흔 = set(w.lower() for w in (영.get("주석흔한말") or []) if isinstance(w, str))
    최 = 영.get("주석낱말최소") if isinstance(영.get("주석낱말최소"), int) else 4
    낱 = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z-]+", 절[q.end():]) if len(w) >= 최 and w.lower() not in 흔]
    return bool(낱) and all(re.search(r"(?i)(?<![A-Za-z])%s" % re.escape(w), 본) for w in 낱)


def _영어빈결정조각(s, 설):
    """고침 44회(판정 30회차 M30-7). 한글이 섞인 글에서 로마자만 든 조각(쉼표 · 쌍반점 · 마침표로 나눔)이 까닭 없는 결정 말(판단값 `영어사유.빈결정꼴`,
    keep · no change · keep the current value)이고 영어 조각 모두에 까닭(`_영어까닭`)이 없으면 그 조각. 아니면 None. 영어만 쓴 글은 `_영어사유거절` 이 본다."""
    꼴 = _영어설정(설).get("빈결정꼴")
    if not (isinstance(꼴, str) and 꼴 and re.search(r"[가-힣]", s or "")):
        return None
    try:
        조각 = [w.strip() for w in re.split(r"[,;]|\.(?!\d)", s) if w.strip()]
        영 = [w for w in 조각 if not re.search(r"[가-힣]", w) and re.search(r"[A-Za-z]{2,}", w)]
        빈 = [w for w in 영 if re.search(꼴, w)]
        if 빈 and not _영어까닭(" ; ".join(영), 설):
            return 빈[0]
        if len(조각) == 1 and not 영:                       # 고침 45회. 조각이 하나뿐인 「검토 결과 no change」 는 로마자 줄기를 따로 본다
            줄기 = [q.group(0).strip() for q in re.finditer(r"[A-Za-z][A-Za-z' -]*[A-Za-z]", 조각[0])
                    if not re.search(r"[A-Za-z0-9]\s*$", 조각[0][:q.start()])]
            빈 = [w for w in 줄기 if re.search(꼴, w)]
            남 = [w for w in 줄기 if w not in 빈]
            if 빈 and not (남 and _영어까닭(" ; ".join(남), 설)):
                return 빈[0]
    except re.error:
        return None
    return None


def _영어사유거절(s, 설, 구조=True, x=None):
    """고침 43회(J29-9). 영어 사유는 한국어와 같은 수준으로 결정 · 까닭 둘 다 있어야 받는다. 구조 줄은 확인 값이 결정이라 까닭만,
    구조 밖 줄은 영어 결정말(`영어사유.결정꼴`)과 까닭(출처 · 사실 숫자)을 본다. 구조 밖 줄의 출처 수가 원문에 없으면 거절. 거절 글 또는 None."""
    영어, s2 = _영어글(s, 설)
    영 = _영어설정(설)
    if not (영어 and 영):
        return None
    표 = 영.get("사람표지꼴")                             # 고침 45회(미국시험 10 결함 8). 「Human confirmed: · Confirmed none:」 은 결정 표지다. 표지 뒤 글을 출처로 읽는다
    사람 = False
    try:
        if isinstance(표, str) and 표 and re.search(표, s2):
            사람, s2 = True, re.sub(표, " ", s2, 1)
    except re.error:
        pass
    if not 구조 and not 사람:
        try:
            if not re.search(영.get("결정꼴") or "(?!)", s2):
                return ("영어 사유에 결정 말(keep · kept · left · set · use · follow · same as · treat as · move to 따위, 판단값 `넘긴몫사유.영어사유.결정꼴`)이 없습니다. "
                        "The reason states no decision. 무엇으로 두었는지와 그 출처를 적습니다(예: left at 0; no such item in the Q3 10-Q)")
        except re.error:
            return None
    if not _영어까닭(s2, 설):
        return ("영어 사유에 까닭(출처 낱말 10-K · 10-Q · 8-K · note · page 또는 사실 숫자, 판단값 `넘긴몫사유.영어사유`)이 없습니다. "
                "The reason cites no source or fact. 어느 공시 · 주석의 무엇을 보고 그렇게 두었는지 적습니다")
    if not 구조:
        초 = re.search(영.get("초안수꼴") or "(?!)", s2)   # 고침 49회(미국시험 14 · 13회차 6 잔여). 구조 밖 줄도 「draft rejected; 46 days」 는 출처 없는 수다
        if 초 and not re.search(영.get("출처꼴") or "(?!)", s2[초.start():]):    # 고침 50회(미국시험 15). 꼬리 「…; draft rejected; 46 days」 는 그 수 곁의 출처만 본다
            return ("영어 사유의 버린 초안 말 곁의 수 「%s」 에 출처가 없습니다(판단값 `넘긴몫사유.영어사유.초안수꼴`). The figure next to the rejected draft cites no source. "
                    "어느 공시 · 주석에서 그 값을 읽었는지 적습니다" % 초.group("n").strip())
        결 = re.search((_가림설정().get("영어값결정") or {}).get("꼴") or "(?!)", s2)
        줄일 = [float(v) for v in re.findall(r"(\d+(?:\.\d+)?)\s*일", "%s" % ((x or {}).get("글") or ""))]
        if 결 and (결.group("u") or "").lower().startswith("day") and re.match(r"(?i)agreed", 결.group(0)):
            v = float(결.group("v").replace(",", ""))           # 고침 50회(미국시험 15 · 13회차 6 잔여). 「agreed with the auditor at 46 days」 의 값이 줄의 지금 일수와 다르면 받지 않는다
            if not any(abs(v - w) <= max(0.5, 0.005 * w) for w in 줄일):   # 고침 51회(미국시험 16). 줄 글에 일수가 없는 줄(인건비 · 공사 중 자산)도 같게 거절한다(회사마다 판정 통일)
                return ("영어 사유의 합의 값 「%s」 이 이 줄 글의 일수(%s)에 없습니다. The agreed value is not the current value. 가정 칸을 그 값으로 고치고 다시 돌리거나, "
                        "지금 값을 둔 까닭과 출처를 적습니다" % (결.group(0).strip(), " · ".join("%g일" % w for w in 줄일[:4]) or "없음"))
        못 = [w for w in _영어사실못맞댐(s2, 설, x) if w.startswith(("출처에서", "원문에 없는", "원문에 있는", "원문에서 확인하지", "맞대 보지 못한", "무엇을 봤는지", "셈이 맞지", "결정 값과 다른"))]
        if 못:
            return "영어 사유의 %s. 원문에서 확인한 사실만 적습니다(The cited figure, note or absence claim does not match the filings)" % " · ".join(못)
    return None


def _까닭다른값(s, t, x):
    """고침 42회(판정 28회차 G28-5). 숫자 줄에서 지금 값을 말한 글에 같은 꼴의 다른 수가 있으면(「Kept at 46 days because the half-year report shows 50」 ·
    「46일로 둔다. 반기보고서상 50일」) 그 수. 출처가 그 값을 보인다는 자리(판단값 `넘긴몫까닭경보.까닭다른값앞꼴`)의 수만 보고, 사실 수 앞말(`사실수앞꼴`) 뒤의 수,
    연도, 범위, 버린 값(가림 □)은 뺀다. 경보 조각 목록."""
    if (t or {}).get("갈래") != "숫자":
        return []
    try:
        자리 = _값자리들(s, t)
        if not any(_값지금(w, t, x) for _a, _b, w in 자리):
            return []
        사앞 = 까닭경보설정().get("사실수앞꼴")
        출앞 = 까닭경보설정().get("까닭다른값앞꼴")
        if not (isinstance(출앞, str) and 출앞):
            return []
        연 = 까닭경보설정().get("연도꼴") or r"^(?:19|20)\d{2}$"
        낸 = []
        for a, b, w in 자리:
            if _값지금(w, t, x) is not False:
                continue
            if re.match(연, w.strip()) or (isinstance(사앞, str) and 사앞 and re.search(사앞, s[:a])):
                continue
            if not re.search(출앞, s[:a]) or re.match(r"\s*[~\-]", s[b:]) or re.search(r"[~]\s*$", s[:a]):
                continue                                # 출처가 그 값을 보인다는 자리의 수만 본다. 범위(9~12억)는 뺀다
            if re.fullmatch(r"\d", w.strip()):
                continue
            if re.match(r"\s*(?:으로|로)?\s*(?:두|보|정하|잡)지\s*않", s[b:]):
                continue                                # 고침 45회(헛 까닭경보). 「50일로 두지 않는다」(메타 부정을 푼 글)는 버린 값이다
            낸.append("까닭 속 다른 값 「%s」" % w.strip())
        return 낸
    except Exception:                                   # noqa: BLE001
        return []


def _헛풀기(s):
    """고침 42회(판정 28회차 헛 까닭경보). 판단값 `넘긴몫까닭경보.가림.헛풀기`([꼴, 바꿈] 목록)와 `가림.아니라주어꼴`(「35 가 아니라 43 이 X 다」 는
    「43 은 X 이다. 35 는 X 가 아니다」). 설정이 없으면 그대로."""
    가 = _가림설정()
    for 짝 in 가.get("헛풀기") or []:
        try:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        except re.error:
            continue
    꼴 = 가.get("아니라주어꼴")
    try:
        if isinstance(꼴, str) and 꼴:
            s = re.sub(꼴, lambda m: "%s %s %s%s. %s %s %s%s 아니다" % (m.group("b"), _은는수(m.group("b")), m.group("v"), "이다" if _받침(m.group("v")) else "다",
                                                                  m.group("a"), _은는수(m.group("a")), m.group("v"), _조사(m.group("v"), "이", "가")), s)
    except re.error:
        pass
    return s


def _견줄행풀기(s):
    """고침 42회(판정 28회차 G28-4). 판단값 `넘긴몫까닭경보.가림.견줄행풀기`. 주어와 견줄 행 사이 부사구(「이 행은 회신에 따라 13번 43 과」)를 걷고(부사구꼴),
    견줄 행이 둘인 꼴은 행마다 같은 견줌 문장으로 푼다. 「A 과 같은 B 과 R」 · 「A 과 B 모두와 R」 은 「A 과 R. B 과 R」(같은꼴 · 모두꼴), 「A 가 아니라 B 과」 는 B 만(아니라꼴),
    「B 와도」 는 「B 와」(도꼴). 행마다 판별해 하나라도 지금 값과 어긋나면 경보가 선다. 설정이 없으면 그대로."""
    설 = _가림설정().get("견줄행풀기")
    if not isinstance(설, dict):
        return s
    def 와(n):
        return "과" if _받침수(n) else "와"
    def 을(n):
        return "을" if _받침수(n) else "를"
    def 둘(m):
        a, b, j, rel = m.group("a"), m.group("b"), m.group("j"), m.group("rel")
        ja = 을(a) if j in ("을", "를") else 와(a)
        return "%s %s %s. %s %s %s" % (a, ja, rel, b, j, rel)
    try:
        if isinstance(설.get("부사구꼴"), str) and 설["부사구꼴"]:
            s = re.sub(설["부사구꼴"], lambda m: m.group("s"), s)
        for 키 in ("같은꼴", "모두꼴"):
            if isinstance(설.get(키), str) and 설[키]:
                s = re.sub(설[키], 둘, s)
        if isinstance(설.get("아니라꼴"), str) and 설["아니라꼴"]:
            s = re.sub(설["아니라꼴"], "", s)
        짝 = 설.get("도꼴")
        if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
            s = re.sub(짝[0], 짝[1], s)
    except re.error:
        return s
    return s


def _부사구풀기(s):
    """고침 43회(판정 29회차 J29-5). 부사구 속 행 번호와 부사구 걷기. 판단값 `넘긴몫까닭경보.가림.부사구풀기`.
    (가) 출처꼴: 「13번 43 · 37 회신에 따라 · 검토 결과에 따라 · 회신 기준으로」 의 행 번호는 출처다. 부사구째 걷는다.
    (나) 부사구꼴: 주어와 견줄 행 사이의 출처 부사구(「회사 회신과 반기보고서에 따라 · 2026-04-30 자 회신 3쪽에 따라」)를 걷는다.
    (다) 같음꼴: 「35 는 13번 37 처럼 · 과 함께 · 에 맞춰 · 기준으로 X 로 둔다」 는 37 과 같음 견줌과 X 결정 둘로 읽는다. 설정이 없으면 그대로."""
    설 = _가림설정().get("부사구풀기")
    if not isinstance(설, dict):
        return s
    빈 = 설.get("빈결정꼴")
    def 같음(m):                                        # 고침 44회(M30-3). 주어가 없으면 이 행, 뒤가 빈 결정이면 견줌 하나만
        su = m.group("s") or ""
        머 = su if su.strip() else " 이 행은 "
        뒤 = m.group("rest")
        덧 = "" if (isinstance(빈, str) and 빈 and re.search(빈, 뒤)) else "%s%s" % (머, 뒤)
        return "%s%s %s 같게 둔다. %s" % (머, m.group("r"), "과" if _받침수(m.group("r")) else "와", 덧)
    try:
        if 설.get("같음먼저") is True and isinstance(설.get("같음꼴"), str) and 설["같음꼴"]:
            s = re.sub(설["같음꼴"], 같음, s)
        for 키 in ("출처꼴", "부사구꼴"):
            if isinstance(설.get(키), str) and 설[키]:
                s = re.sub(설[키], lambda m: m.groupdict().get("s") or "", s)
        if 설.get("같음먼저") is not True and isinstance(설.get("같음꼴"), str) and 설["같음꼴"]:
            s = re.sub(설["같음꼴"], 같음, s)
    except (re.error, IndexError):
        return s
    return s


def _나열풀기(s):
    """고침 43회(판정 29회차 J29-4). 견줄 행 나열(와 · 과 · 및 · 쉼표 · 가운뎃점, 「A 과 같고 B 와 다르게」, 「A 과도 다르고 B 과도」)을 행 목록으로 풀고
    서술(같게 · 다르게)을 행마다 걸어 「<주어> A 과 같게 둔다. <주어> B 와 다르게 둔다.」 로 읽는다. 「A 가 아니라 B 가 이 행과 같다」 는
    「이 행은 B 와 같게 둔다. 이 행은 A 과 다르게 둔다.」 다. 판단값 `넘긴몫까닭경보.가림.나열풀기`(행꼴 · 잇말꼴 · 막는꼴 · 아니라이행꼴).
    부정 · 부사구 · 견줄 행이 하나뿐인 문장은 그대로 둔다(종전 길). 설정이 없으면 그대로."""
    설 = _가림설정().get("나열풀기")
    if not (isinstance(설, dict) and all(isinstance(설.get(k), str) and 설[k] for k in ("행꼴", "잇말꼴"))):
        return s
    def 와(n):
        return "과" if _받침수(n) else "와"
    행, 잇 = 설["행꼴"], 설["잇말꼴"]
    try:
        아 = 설.get("아니라이행꼴")
        if isinstance(아, str) and 아:
            s = re.sub(아, lambda m: "이 행은 %s %s 같게 둔다. 이 행은 %s %s 다르게 둔다" % (
                m.group("b"), 와(m.group("b")), m.group("a"), 와(m.group("a"))), s)
        C = re.compile(r"(?P<list>%s(?:\s*%s\s*%s)*)\s*(?:과|와)\s*(?:도\s*)?(?P<rel>같(?:게|이|고|으며|다|음)|다르(?:게|고|며|다)|달리|다름|동일(?:하게|하고|하며|하다))" % (행, 잇, 행))
        주꼴 = re.compile(r"(?P<sub>(?:이\s*(?:행|줄|칸)|(?<![\d.,%%A-Za-z-])(?:13번\s*)?\d{1,3})\s*(?P<pj>은|는|도|을|를))\s*$")
        낸 = []
        for 문 in re.split(r"(?<=[;!?\n])|(?<=\.)(?!\d)", s):
            ms = list(C.finditer(문))
            if not ms or (isinstance(설.get("막는꼴"), str) and 설["막는꼴"] and re.search(설["막는꼴"], 문)):
                낸.append(문)
                continue
            행들 = [[re.sub(r"\s+", " ", r.group(0)).strip() for r in re.finditer(행, m.group("list"))] for m in ms]
            if sum(len(r) for r in 행들) < 2:
                낸.append(문)
                continue
            사이 = [문[ms[k].end():ms[k + 1].start()] for k in range(len(ms) - 1)]
            if any(not re.fullmatch(r"\s*,?\s*", g) for g in 사이):
                낸.append(문)
                continue
            앞 = 문[:ms[0].start()]
            주 = 주꼴.search(앞)
            if 주:
                머리, sub = 앞[:주.start()], re.sub(r"\s+", " ", 주.group("sub")).strip()
                sub = re.sub(r"(을|를)$", lambda q: "은" if q.group(1) == "을" else "는", sub)
                sub = re.sub(r"도$", "은" if _받침수(re.sub(r"\D", "", sub) or "0") else "는", sub) if re.search(r"\d\s*도$", sub) else re.sub(r"도$", "은", sub)
            elif not 앞.strip() or 앞.rstrip().endswith(","):
                머리, sub = 앞, "이 행은"
            else:
                낸.append(문)
                continue
            이행 = sub.startswith("이")
            조 = []
            for m, rs in zip(ms, 행들):
                관 = "같게" if re.match(r"같|동일", m.group("rel")) else "다르게"
                조 += ["%s %s%s %s %s 둔다." % (sub, "13번 " if (이행 and not r.startswith("13번")) else "", r, 와(r), 관) for r in rs]
            낸.append(머리 + " ".join(조) + " ")
        return "".join(낸)
    except re.error:
        return s


def _이견미결(s):
    """고침 42회(판정 28회차 G28-2). 이견 · 이의 · 다툼 · 문제 · 반대가 있다 · 남아 있다 · 없지 않다로 끝난 문장(판단값 `가림.이견미결.꼴`)이 있고
    그 밖의 문장에 결정 말(`결정꼴`)이 없으면 결정이 나지 않은 글이다. 그 말 조각, 아니면 None."""
    설 = _이견설정()
    꼴, 결 = 설.get("꼴"), 설.get("결정꼴")
    부, 이말 = 설.get("해소부정꼴"), 설.get("이견말꼴")
    허 = _해소미결(s)                                   # 고침 45회(판정 31회차 Q31-1). 해소 서술은 확정 과거 긍정(허용 목록)만 해소로 본다
    if 허:
        return 허
    허용 = isinstance(설.get("해소확정꼴"), str) and bool(설.get("해소확정꼴"))   # 허용 목록이 서면 아래 부정 꼴 목록은 쓰지 않는다
    try:                                                # 고침 44회(판정 30회차 M30-1). 이견을 말한 글의 해소 서술이 부정 · 불확실이면 다른 결정 말이 있어도 미결이다
        if not 허용 and isinstance(부, str) and 부 and isinstance(이말, str) and 이말 and re.search(이말, s):
            잇 = 설.get("해소부정잇말꼴")
            for m in re.finditer(부, s):
                뒤 = re.split(r"[;!?\n]|\.(?!\d)", s[m.end():], 1)[0]
                if (isinstance(잇, str) and 잇 and re.search(잇, m.group(0)) and isinstance(결, str) and 결 and re.search(결, 뒤)):
                    continue                            # 「해소되지 않아 32.5% 를 유지한다」 는 같은 문장의 결정을 종전 견줌에 맡긴다(사람 판단 대기)
                return re.sub(r"\s+", " ", m.group(0)).strip()
    except re.error:
        pass
    if not (isinstance(꼴, str) and 꼴):
        return None
    try:
        문들 = [w for w in re.split(r"(?<=[.;!?\n])\s*", s) if w.strip()]
        걸 = [w for w in 문들 if re.search(꼴, w)]
        if not 걸:
            return None
        남 = [w for w in 문들 if w not in 걸]
        if isinstance(결, str) and 결 and any(re.search(결, w) for w in 남):
            return None
        return re.sub(r"\s+", " ", re.search(꼴, 걸[0]).group(0)).strip()
    except re.error:
        return None


def _이견미결기본(s, t=None):
    """고침 47회(판정 33회차 X33-1). 원래 글로 기본값 뒤집기 판별(`_미결기본`)을 먼저 하고, 그 판별이 낱말을 못 찾았거나 종전 판별에 맡긴 글만
    메타 부정을 푼 글로 종전 판별(`_이견미결`)을 한다. 미결 조각 또는 None."""
    기 = _미결기본(s, t)
    if 기 is not None:
        return 기 or None
    return _이견미결(_메타부정풀기(s))


def _메타부정풀기(s):
    """고침 44회(판정 30회차 M30-5). 「P 는 말 · 것은 사실이 아니다 · 틀렸다 · 맞다고 보기 어렵다」 는 P 의 극성을 뒤집어 읽는다. 판단값 `가림.메타부정`
    (이중꼴 · 꼴 · 막는꼴 · 다름꼴 · 같음꼴 · 결정꼴). 「사실이 아니라고 할 수 없다」 는 부정 둘이라 P 를 그대로 읽는다. 이견이 있다는 말(막는꼴)은 해소명제에 맡긴다.
    뒤집을 꼴(견줌 · 결정)이 아니면 그대로 둔다. 설정이 없으면 그대로."""
    설 = _가림설정().get("메타부정")
    if not isinstance(설, dict):
        return s
    막 = 설.get("막는꼴")
    def 바로(m):
        p, j = m.group("p").rstrip(), m.group("j")
        if not p:
            return m.group(0)
        if j in ("다는", "라는"):
            return p + "다. "
        c = _받침더하기(p[-1], 4)
        return ((p[:-1] + c + "다") if c else (p + "는다")) + ". "
    def 뒤집(m):
        p, j = m.group("p").rstrip(), m.group("j")
        if not p or (isinstance(막, str) and 막 and re.search(막, p)):
            return m.group(0)
        try:
            for 키, 끝 in (("다름꼴", "같다"), ("같음꼴", "다르다")):
                q = re.search(설.get(키) or "(?!)", p)
                if q:
                    return "%s %s. " % (q.group("a"), 끝)
            q = re.search(설.get("결정꼴") or "(?!)", p)
            if q:
                v = q.group("v")
                v = v[:-1] if v.endswith("는") and len(v) > 1 else v
                c = v[-1]
                if "가" <= c <= "힣" and (ord(c) - 0xAC00) % 28 == 4:       # 받침 ㄴ(둔 · 본 · 분류한)을 걷어 줄기로
                    v = v[:-1] + chr(ord(c) - 4)
                return "%s%s지 않는다. " % (q.group("a"), v)
        except (re.error, IndexError):
            return m.group(0)
        return m.group(0)
    층 = 설.get("층꼴")                                  # 고침 46회(판정 32회차 V32-4). 메타 부정을 층마다 세어 홀짝으로 뒤집는다(셋 이상만, 하나 · 둘은 아래 꼴)
    if isinstance(층, dict) and all(isinstance(층.get(k), str) and 층.get(k) for k in ("머리", "고리", "겹")):
        def 층풀(m):
            n = 1 + len(re.findall(층["고리"], m.group("chain") or "")) + (1 if re.search(층["겹"], m.group("tail") or "") else 0)
            if n < 3:
                return m.group(0)
            return 바로(m) if n % 2 == 0 else 뒤집(m)
        try:
            s = re.sub(층["머리"] + "(?P<chain>(?:" + 층["고리"] + ")*)(?P<tail>[^\\s.,;]*(?:" + 층["겹"] + ")?[^\\s.,;]*)", 층풀, s)
        except (re.error, IndexError):
            pass
    try:
        if isinstance(설.get("이중꼴"), str) and 설["이중꼴"]:
            s = re.sub(설["이중꼴"], 바로, s)
        for 꼴 in 설.get("삼중꼴") or []:              # 고침 45회(Q31-5). 「P 는 말이 틀렸다는 것은 사실이 아니다 · 말은 틀렸다」 는 P 그대로
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, 바로, s)
        for 꼴 in 설.get("꼴") or []:
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, 뒤집, s)
    except (re.error, IndexError):
        return s
    return s


def _해소부정(w):
    """고침 44회(M30-1). 조각 w 가 해소 부정 · 불확실 꼴(판단값 `가림.이견미결.해소부정꼴`)인가.
    고침 45회(Q31-1). 허용 목록 판별(`_해소미결`)이 낸 조각(해소말로 시작)도 참."""
    부 = _이견설정().get("해소부정꼴")
    말 = _이견설정().get("해소말꼴")
    try:
        if isinstance(말, str) and 말 and isinstance(_이견설정().get("해소확정꼴"), str) and re.match(말, w or ""):
            return True
        return bool(isinstance(부, str) and 부 and re.fullmatch(부, w or ""))
    except re.error:
        return False


def _처럼풀기(s):
    """고침 45회(판정 31회차 헛 까닭경보). 「A 처럼 두지 않고 B 처럼 둔다」(판단값 `넘긴몫까닭경보.가림.처럼풀기꼴`, 이름 붙은 묶음 a · b 는 견줄 행)를
    「A 과 다르게 둔다. 이 행은 B 과 같게 둔다」 로 읽는다. 설정이 없으면 그대로."""
    꼴 = _가림설정().get("처럼풀기꼴")
    if not (isinstance(꼴, str) and 꼴):
        return s
    try:
        return re.sub(꼴, lambda m: "%s 과 다르게 둔다. 이 행은 %s 과 같게 둔다" % (m.group("a"), m.group("b")), s)
    except (re.error, IndexError):
        return s


def _의견미결(s):
    """고침 45회(Q31-5). 「P 는 말이 틀렸다는 의견도 있었다」(판단값 `가림.의견메타꼴`)만 있고 그 밖에 결정 말(`가림.이견미결.결정꼴`)이 없으면
    다툼만 적은 글이다. 그 조각, 아니면 None. 메타 부정을 풀기 전 원글을 본다."""
    결 = _이견설정().get("결정꼴")
    for 의 in _가림설정().get("의견메타꼴") or []:
        try:
            m = re.search(의, s) if isinstance(의, str) and 의 else None
            if m and isinstance(결, str) and 결 and not re.search(결, s[:m.start()] + " " + s[m.end():]):
                return re.sub(r"\s+", " ", m.group(0)).strip()[:40]
        except re.error:
            continue
    return None


def _해소확정풀기(s):
    """고침 45회(Q31-1). 이견 맥락의 이중 부정 해소(허용 목록 `해소확정꼴` 가운데 「않 · 없」 이 든 꼴)를 「해소됐다.」 로 바꿔 읽는다.
    「해소되지 않았다는 말은 틀렸다」 의 「틀렸」 이 반대 말로, 「해소되지 않은 것은 아니고 P」 가 미결로 읽히지 않게. 설정이 없으면 그대로."""
    설 = _이견설정()
    맥, 말, 확 = 설.get("해소맥락꼴"), 설.get("해소말꼴"), 설.get("해소확정꼴")
    if not all(isinstance(w, str) and w for w in (맥, 말, 확)):
        return s
    맥 = 설.get("거는꼴") if isinstance(설.get("거는꼴"), str) and 설.get("거는꼴") else 맥      # 고침 46회(V32-1). 「해소되지 않은 쟁점은 없다」
    try:
        if not re.search(맥, s):
            return s
        앞막 = 설.get("해소앞막는꼴")
        낸, i = [], 0
        for m in re.finditer(말, s):
            if m.start() < i:
                continue
            q = re.match(확, s[m.start():])
            if not q or not re.search(r"않|없", q.group(0)):
                continue
            if isinstance(앞막, str) and 앞막 and re.search(앞막, s[max(0, m.start() - 16):m.start()]):
                continue
            j = m.start() + q.end()
            j += len(re.match(r"[^\s.,;]*", s[j:]).group(0))
            낸.append(s[i:m.start()] + "해소됐다. ")
            i = j
        return "".join(낸) + s[i:]
    except re.error:
        return s


def _해소미결(s):
    """고침 45회(판정 31회차 Q31-1). 이견 · 다툼 · 반대를 적은 글(판단값 `가림.이견미결.해소맥락꼴`)의 해소 서술(`해소말꼴`)을 허용 목록으로 가른다.
    확정 과거 긍정(「해소됐다 · 정리됐다 · 합의했다 · 결론을 냈다」)과 이중 부정 해소(「해소되지 않은 것은 아니다 · 해소되지 않은 쟁점은 없다 ·
    해소되지 않았다는 말은 틀렸다」, `해소확정꼴`)만 해소로 본다. 그 앞에 부분 · 미래 · 부정 말(`해소앞막는꼴`, 「일부만 · 곧 · 안」)이 오면 미결이다.
    「해소 여부와 상관없이」(`해소무관꼴`)는 해소 서술이 아니다. 미결 서술이 하나라도 있으면 그 조각(해소말로 시작), 모두 해소면 빈 글, 설정이 없거나
    맥락이 없으면 None."""
    설 = _이견설정()
    맥, 말, 확 = 설.get("해소맥락꼴"), 설.get("해소말꼴"), 설.get("해소확정꼴")
    if not all(isinstance(w, str) and w for w in (맥, 말, 확)):
        return None
    try:
        거 = 설.get("거는꼴") if isinstance(설.get("거는꼴"), str) and 설.get("거는꼴") else 맥     # 고침 46회(V32-1). 판별을 거는 쪽을 넓힌다
        if not re.search(거, s):
            return None
        해거 = 설.get("해소거는꼴") if isinstance(설.get("해소거는꼴"), str) and 설.get("해소거는꼴") else 맥   # 허용 목록 판별은 다툼 · 합의 · 쟁점 글에만
        무 = 설.get("해소무관꼴")
        s2 = re.sub(무, lambda m: " " * len(m.group(0)), s) if isinstance(무, str) and 무 else s
        # 고침 46회(판정 32회차 V32-1). 거는 낱말이 든 문장의 미결 서술(판단값 `가림.이견미결.미결서술꼴` · `미래꼴`)은 해소 낱말이 없어도 미결이다.
        # 이중 부정 해소(「해소되지 않은 것은 아니다」)는 「해소됐다.」 로 바꾼 글에서 본다
        가림 = 설.get("가림꼴")
        for 문 in re.split(r"(?<=[;!?\n])|(?<=\.)(?!\d)", _해소확정풀기(s2)):
            if re.search(거, 문):
                if isinstance(가림, str) and 가림:       # 「P 는 데 이견이 있다」 의 다툼은 P 를 두고 한 것이다(종전 `가림꼴` 길). 남은 글만 본다
                    문 = re.sub(가림, " ", 문)
                q = _미결서술(문, 설)
                if q is not None:
                    return re.sub(r"\s+", " ", re.split(r"[;!?\n]|\.(?!\d)", 문[max(0, q.start() - 12):], 1)[0]).strip()[:40]
        if not re.search(해거, s2):
            return None
        앞막 = 설.get("해소앞막는꼴")
        뒤막 = 설.get("해소뒤막는꼴")
        본, 끝 = False, -1
        for m in re.finditer(말, s2):
            if m.start() < 끝:                          # 고침 46회. 앞 허용 서술 안에 든 해소 말(「합의가 끝났다」 의 끝)은 다시 보지 않는다
                continue
            본 = True
            앞 = s2[max(0, m.start() - 16):m.start()]
            q = re.match(확, s2[m.start():])
            if q and not (isinstance(앞막, str) and 앞막 and re.search(앞막, 앞)):
                j = m.start() + q.end()
                j += len(re.match(r"[^\s.,;?(]*", s2[j:]).group(0))
                if isinstance(뒤막, str) and 뒤막 and re.match(뒤막, s2[j:]):     # 고침 46회(V32-1). 허용 서술 뒤 미결 토막(「(구두) · ? · 회사 측 주장 · 단 … 다음 주」)
                    return re.sub(r"\s+", " ", s2[m.start():j + 24]).strip()[:40]
                끝 = j
                continue
            return re.sub(r"\s+", " ", re.split(r"[;!?\n,]|\.(?!\d)", s2[m.start():], 1)[0]).strip()[:40]
        return "" if 본 else None
    except re.error:
        return None


def _미결서술(문, 설):
    """고침 46회(판정 32회차 V32-1). 문장 문의 미결 서술 자리(판단값 `가림.이견미결.미결서술꼴`, 「여전하다 · 남아 있다 · 아직이다 · 모른다 · 한다고 한다 ·
    기다린다 · 오지 않았다 · 이견이 있다」)나 앞날 서술(`미래꼴`, 받침 ㄹ 뒤 「것이다」: 동의할 것이다 · 풀릴 것이다). 없으면 None."""
    try:
        꼴 = 설.get("미결서술꼴")
        if isinstance(꼴, str) and 꼴:
            m = re.search(꼴, 문)
            if m:
                return m
        래 = 설.get("미래꼴")
        if isinstance(래, str) and 래:
            for m in re.finditer(래, 문):
                c = m.group("v")
                if "가" <= c <= "힣" and (ord(c) - 0xAC00) % 28 == 8:
                    return m
    except (re.error, IndexError):
        return None
    return None


def _미결기본설정():
    """고침 47회(판정 33회차 X33-1). 판단값 `넘긴몫까닭경보.가림.이견미결.기본뒤집기`. 없으면 빈 사전."""
    v = _이견설정().get("기본뒤집기")
    return v if isinstance(v, dict) else {}


def _층메타풀기(s, 있음=True):
    """고침 47회(판정 33회차 X33-4). 해소 · 있음 명제(「이견이 해소됐다 · 해소되지 않았다 · 이견이 있다」) 뒤에 메타 부정(「는 말이 틀렸다 · 것은 사실이
    아니다」)이 몇 층 붙든 층을 세어 홀수면 극성을 뒤집고 짝수면 그대로 읽는다. 판단값 `가림.이견미결.기본뒤집기.층머리`(묶음 v, 이름 붙은 묶음 neg 가 서면
    부정 명제) · `층고리`(가운데 층) · `층끝`(마지막 층). 해소 명제는 「해소됐다.」 · 「해소되지 않았다.」 로, 있음 명제는 「X 이 있다.」 · 「X 이 없다.」 로 바꾼다."""
    설 = _미결기본설정()
    머, 고, 끝 = 설.get("층머리"), 설.get("층고리"), 설.get("층끝")
    if not all(isinstance(w, str) and w for w in (머, 고, 끝)):
        return s
    def 풀(m):
        n = 1 + len(re.findall(고, m.group("chain") or ""))
        양 = not (m.groupdict().get("neg") or "")
        if n % 2 == 1:
            양 = not 양
        x = m.groupdict().get("x") or ""
        if x:                                           # 「X 이 틀렸다는 말은 사실이 아니다」: 층이 홀수면 X 를 받은 말(지움), 짝수면 「X 이 틀렸다.」
            return " " if n % 2 == 1 else "%s %s 틀렸다. " % (x, _조사(x, "이", "가"))
        말 = m.groupdict().get("w") or ""
        if 말 and not 있음:
            return m.group(0)
        if 말:
            return "%s %s. " % (말, "있다" if 양 else "없다")
        return "해소됐다. " if 양 else "해소되지 않았다. "
    try:
        return re.sub("(?:%s)(?P<chain>(?:%s)*)(?:%s)" % (머, 고, 끝), 풀, s)
    except (re.error, IndexError):
        return s


def _미결기본(s, t=None):
    """고침 47회(판정 33회차 X33-1). 기본값을 뒤집는다. 다툼 낱말(이견 · 다툼 · 반대 · 이의 · 쟁점 · disagreement · dispute · objection, 판단값
    `기본뒤집기.다툼말`)과 기다림 낱말(회신 · 동의 · 협의 · 합의 · reply · response · consent · agreed, `대기말`)이 미결의 대상으로 쓰인 마디는, 같은 마디(또는
    바로 뒤 마디)에 해소 허용 목록(확정 과거 긍정, `가림.이견미결.해소확정꼴` · `영어해소꼴`)이 없으면 미결이다. 미결 서술 목록에 기대지 않는다.
    허용 목록 말이 있어도 그 마디나 바로 뒤 조각에 불확실 토막(`불확실꼴`)이 붙으면 미결이다.
    그 낱말이 끝났다는 서술 · 출처 · 근거로만 쓰였으면 미결이 아니다: 다툼 낱말 뒤 없음(`다툼없음꼴`, 「없이 · 없었다 · 하지 않았다」), 기다림 낱말 뒤 받음 · 출처
    (`대기받음꼴`, 「에 따라 · 대로 · 해 · 하여 · 받아 · 된 · 결과」), 앞 꼴(`없음앞꼴`, no · without).
    기다림 낱말만 든 마디에 결정 말(`가림.이견미결.결정꼴`)이 있거나 다른 행 번호가 든 마디는 종전 판별에 맡긴다.
    미결이면 그 조각, 낱말이 모두 끝났으면 빈 글, 낱말이 없거나 종전 판별에 맡길 마디가 있으면 None."""
    설 = _미결기본설정()
    다, 대 = 설.get("다툼말"), 설.get("대기말")
    if not (isinstance(다, str) and 다 and isinstance(대, str) and 대):
        return None
    이설 = _이견설정()
    확, 영확 = 이설.get("해소확정꼴"), 설.get("영어해소꼴")
    없, 받, 앞없 = 설.get("다툼없음꼴"), 설.get("대기받음꼴"), 설.get("없음앞꼴")
    불, 행 = 설.get("불확실꼴"), 설.get("행꼴")
    결 = 이설.get("결정꼴")
    def 맞(꼴, 글, 처음=False):
        if not (isinstance(꼴, str) and 꼴):
            return None
        return re.match(꼴, 글) if 처음 else re.search(꼴, 글)
    try:
        글 = _층메타풀기(s)
        글 = _해소말맞춤(글, 쪽=False)                 # 「X 쪽으로 정리됐다」 의 해소 서술은 남겨 둔다
        글 = _해소확정풀기(글)
        문들 = [w for w in re.split(r"(?<=[;!?\n])|(?<=\.)(?!\d)", 글)]
        맡김 = 본 = False
        for i, 문 in enumerate(문들):
            걸 = []                                     # (자리, 갈래, 열림)
            for 꼴, 갈 in ((다, "다"), (대, "대")):
                for m in re.finditer(꼴, 문):
                    뒤, 앞 = 문[m.end():], 문[:m.start()]
                    끝남 = False                       # 끝났다는 서술로 닫힘(뒤 낱말이 앞 미결을 풀 수 있음). 출처로만 닫힌 낱말은 앞 미결을 풀지 않는다
                    if 갈 == "다":
                        닫 = bool(맞(앞없, 앞[-24:]) or 맞(없, 뒤, True))
                        끝남 = 닫
                    else:
                        끝남 = bool(맞(받, 뒤, True))
                        한 = bool(re.match(r"[가-힣]", m.group(0)))      # 문장 끝 · 쉼표에서 닫는 꼴은 한국어 명사(「회사 동의.」)만. 영어 동사(「has not yet replied;」)는 아니다
                        닫 = bool(끝남 or 맞(설.get("대기출처꼴"), 뒤, True) or (한 and 맞(설.get("대기끝출처꼴"), 뒤, True))
                                 or 맞(설.get("대기받음앞꼴"), 앞[-24:]))
                    걸.append((m.start(), 갈, not 닫, 끝남))
            if not 걸:
                continue
            본 = True
            걸.sort()
            열린 = [w for w in 걸 if w[2]]
            if 맞(행, 문) or (열린 and all(g == "대" for _a, g, _o, _e in 열린) and 맞(설.get("대기결정꼴"), 문)):
                맡김 = True                              # 다른 행 번호가 든 마디, 기다림 낱말 곁에 결정 말이 선 마디는 종전 판별(주어 미루기 · 미루기)에 맡긴다
                continue
            뒤문 = 문들[i + 1] if i + 1 < len(문들) else ""
            덧 = 뒤문 if (뒤문.strip() and not 맞(결, 뒤문) and not 맞(다, 뒤문) and not 맞(대, 뒤문)
                        and len(re.sub(r"\s+", "", 뒤문)) <= 24) else ""
            첫 = 열린[0][0] if 열린 else 걸[0][0]
            조각 = re.sub(r"\s+", " ", 문[max(0, 첫 - 12):]).strip()[:40] or re.sub(r"\s+", " ", 문).strip()[:40]
            if 열린:
                해 = bool(맞(확, 문[첫:]) or 맞(영확, 문[첫:])
                         or (맞(설.get("덧해소꼴"), 문[첫:]) and not 맞(이설.get("해소부정꼴"), 문)))   # 「해소되지 않았지만 X 로 확정했다」 의 확정은 해소가 아니다
                해 = 해 or any(a > 첫 and not o and e for a, _g, o, e in 걸)     # 「이견이 있었으나 이견은 더 없다 · 회사가 동의했다」 는 뒤 낱말이 끝난 서술이다
                if not 해 and 덧 and (맞(확, 덧) or 맞(영확, 덧) or 맞(설.get("덧해소꼴"), 덧)):
                    해, 덧 = True, ""
                if not 해:
                    return 조각
            if ((맞(불, 문[max(0, 첫 - 16):]) or 맞(불, 문[:첫][-8:])) if 열린 else
                    (맞(불, 문[첫:]) or 맞(설.get("앞불확실꼴"), 문[:첫][-16:]))) or (덧 and 맞(불, 덧)):
                if not 열린 and not any(e for _a, _g, _o, e in 걸):
                    맡김 = True                          # 출처로만 닫힌 마디의 불확실 토막(「잠정 결론이던 것을 회신으로 확정」)은 종전 판별에 맡긴다
                    continue
                return 조각
        if 맡김 or not 본:
            return None
        return ""
    except (re.error, IndexError):
        return None


def _해소말맞춤(s, 쪽=True):
    """고침 46회(판정 32회차 V32-1). 거는 낱말(판단값 `가림.이견미결.거는꼴`)이 든 글의 해소 서술(`해소맞춤꼴`: 풀렸다 · 사라졌다 · 일단락됐다 · 철회됐다 ·
    받아들였다 · 동의했다 · 합의가 끝났다 · 해소됨 따위)을 「해소됐다」 로, 「X 쪽으로 정리됐다」(`쪽해소꼴`)를 「X 으로 둔다.」 로 읽는다. 해소명제
    판별이 그 명제를 결정으로 견주게 한다. 미결 판별은 원래 글을 본다. 설정이 없으면 그대로."""
    설 = _이견설정()
    거 = 설.get("거는꼴") or 설.get("해소맥락꼴")
    try:
        if not (isinstance(거, str) and 거 and re.search(거, s)):
            return s
        for 짝 in 설.get("해소맞춤꼴") or []:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        짝 = 설.get("쪽해소꼴") if 쪽 else None
        if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
            s = re.sub(짝[0], 짝[1], s)
    except (re.error, IndexError):
        return s
    return s


def _이행주어설정():
    """고침 47회(판정 33회차 X33-2). 판단값 `넘긴몫까닭경보.가림.이행주어`. 없으면 빈 사전."""
    v = _가림설정().get("이행주어")
    return v if isinstance(v, dict) else {}


def _주어줄기(앞, 설):
    """고침 47회(X33-2). 글 앞(조사 바로 앞에서 끝남)의 끝 낱말부터 거슬러 주어 줄기를 모은다. 앞 낱말이 조사 · 부호로 끝나면 멈춘다(최대 `주어낱말수`).
    (줄기 시작 자리, 줄기 글)."""
    최 = 설.get("주어낱말수") if isinstance(설.get("주어낱말수"), int) else 3
    끝꼴 = 설.get("주어끝꼴") or "(?:은|는|이|가|을|를|도|에|의|로|고|며|서|[,.;:!?()])$"
    낱 = list(re.finditer(r"\S+", 앞))
    if not 낱:
        return None, ""
    모 = [낱[-1]]
    for q in reversed(낱[:-1]):
        if len(모) >= 최 or re.search(끝꼴, q.group(0)):
            break
        모.insert(0, q)
    return 모[0].start(), 앞[모[0].start():]


def _이행주어맞춤(s, 영어만=False):
    """고침 47회(판정 33회차 X33-2). 이 행 기본값. 견줌 문장(「X 은 13번 N 과 같게 · 같은 분류다」, 「X 과 13번 N 은 같게」)의 주어 X 가 행 번호 꼴
    (판단값 `가림.이행주어.행꼴`)이 아니면 모두 이 행으로 읽는다(해당 계정 · 이 계정 · 그 행 · 본 행 · 위 행 · 이것 · 이 항목 · 「〇〇 행은」). 출처 명사
    (`출처꼴`, 사업보고서 · 반기보고서 · 회사 담당자 · 감사인)만 예외다. 영어 「this account is kept the same as 13 row N · same classification as 13 row N」
    (`영어꼴`)도 이 행 견줌으로. 설정이 없으면 그대로."""
    설 = _이행주어설정()
    뒤꼴, 나꼴, 행꼴, 출꼴 = 설.get("견줌뒤꼴"), 설.get("나열견줌꼴"), 설.get("행꼴"), 설.get("출처꼴")
    if not all(isinstance(w, str) and w for w in (뒤꼴, 행꼴, 출꼴)):
        return s
    try:
        for 짝 in (설.get("영어꼴") or []) if 영어만 else []:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        for 꼴, 조 in () if 영어만 else ((뒤꼴, "은"), (나꼴, "과")):
            if not (isinstance(꼴, str) and 꼴):
                continue
            낸, i = [], 0
            for m in re.finditer(꼴, s):
                if m.start() < i:
                    continue
                앞 = s[i:m.start()]
                k, 줄 = _주어줄기(앞, 설)
                if k is None or not 줄.strip() or re.search(행꼴, 줄) or re.search(출꼴, 줄):
                    continue
                낸.append(앞[:k] + "이 행" + 조 + " ")
                i = m.end()
            s = "".join(낸) + s[i:]
    except (re.error, IndexError):
        return s
    return s


def _사유정규(s):
    """고침 41회(판정 27회차). 까닭경보 판별 앞에 글 꼴을 맞춘다. 존재 서술(`_존재서술풀기`), 「이 행을 13번 N 과 같이 둔다」 의 목적격 이 행을
    주어로(판단값 `넘긴몫까닭경보.가림.이행목적꼴`). 거절 판별(`_까닭글검사`)은 원래 글을 본다."""
    s = _층메타풀기(s, 있음=False)                       # 고침 47회(X33-4). 해소 명제 뒤 메타 부정 층을 세어 홀짝으로 읽는다
    for 짝 in (_마디끝설정().get("견줌맞춤꼴") or []) + (_마디끝설정().get("메타긍정꼴") or []):   # 고침 48회(X34-4). 출처 명사 주어 견줌 · 처럼 · 같은 쪽은 이 행 견줌으로, 「해소됐다는 말은 맞다」 는 해소 명제 그대로
        try:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        except re.error:
            pass
    s = _이행주어맞춤(s, 영어만=True)                    # 고침 47회(X33-2). 영어 「this account is kept the same as 13 row N」 은 이 행 견줌
    s = _해소말맞춤(s)                                   # 고침 46회(V32-1). 해소 서술을 「해소됐다」 로 읽어 해소된 명제를 견준다
    s = _헛풀기(s)                                       # 고침 42회(판정 28회차 헛 까닭경보). 결정이 아닌 말을 판별 앞에 맞춘다
    for 짝 in _가림설정().get("값견줌풀기") or []:      # 고침 44회(판정 30회차 M30-6). 값 견줌 이중 서술은 절마다, 행 견줌 「같지 않게」 는 「다르게」
        try:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        except re.error:
            continue
    s = _영어풀기(s)                                     # 고침 42회(판정 28회차 G28-5). 영어 견줄 행 · 분류 결정을 한국어 꼴로
    s = _영어값결정풀기(s)                               # 고침 44회(M30-7). 「kept at 50 days」 를 「50일 로 둔다」 로
    s = _이행주어맞춤(s)                                 # 고침 47회(판정 33회차 X33-2). 견줌 주어가 행 번호 꼴이 아니면 이 행으로 읽는다
    for 짝 in _가림설정().get("삼중부정꼴") or []:      # 고침 43회(판정 29회차 J29-8). 「V 지 않은 것은 아니라고 볼 수 없다」 는 부정 셋, 「V 지 않았다」
        try:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        except re.error:
            continue
    문들 = re.split(r"(?<=[;!?\n])|(?<=\.)(?!\d)", s)      # 고침 43회(판정 29회차 J29-7). 끝난 확정 뒤 다시 볼 계획 문장은 결정 말이 아니다
    s = "".join(" " if (k and _완료뒤재검토("".join(문들[:k]), w)) else w for k, w in enumerate(문들))
    for 꼴 in _가림설정().get("의견메타꼴") or []:       # 고침 45회(Q31-5). 「P 는 말이 틀렸다는 의견도 있었(으나)」 는 보고한 의견이다. 결정으로 읽지 않는다
        try:
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, " ", s)
        except re.error:
            continue
    s = _처럼풀기(s)                                     # 고침 45회(헛 까닭경보). 「13번 43 처럼 두지 않고 13번 39 처럼 둔다」
    s = _메타부정풀기(s)                                 # 고침 44회(판정 30회차 M30-5). 「P 는 말은 틀렸다」 는 P 를 뒤집어 읽는다
    s = _해소확정풀기(s)                                 # 고침 45회(Q31-1). 이중 부정 해소(「해소되지 않았다는 말은 틀렸다」)를 「해소됐다.」 로
    s = _해소명제풀기(s)                                 # 고침 43회(판정 29회차 J29-1 · J29-2). 해소 · 완료된 명제 P 를 결정 문장으로 읽는다
    s = _이견가림(s)                                     # 고침 42회(판정 28회차 G28-2). 「P 는 데 이견이 있다」 의 P 는 결정이 아니다
    s = _부사구풀기(s)                                   # 고침 43회(판정 29회차 J29-5). 부사구 속 출처 행 번호 · 같음 견줌
    s = _견줄행풀기(s)                                   # 고침 42회(판정 28회차 G28-4). 부사구를 걷고 견줄 행이 둘이면 행마다 풀어 읽는다
    s = _나열풀기(s)                                     # 고침 43회(판정 29회차 J29-4). 견줄 행 나열을 행마다 견줌 문장으로
    s = _존재서술풀기(s)
    s = _이중부정풀기(s)
    s = _것과풀기(s)
    for 키 in ("지는않꼴", "주어이가꼴", "근거있음지시꼴", "재검토없음꼴", "가정절꼴", "수목적꼴", "주어없는견줌꼴"):   # 고침 42회. 「35 를 43 과」 · 문장 머리 「43 과 다르게」             # 고침 41회(판정 27회차 E27-3 · E27-8). 「두지는 않는다」 의 보조사, 「37 이 …이고」 의 이 · 가 주어, 「그렇게 볼 근거가 있다」 의 지시어 받음
        짝 = _가림설정().get(키)
        try:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        except re.error:
            pass
    꼴 = _가림설정().get("이행목적꼴")
    try:
        if isinstance(꼴, str) and 꼴:
            s = re.sub(꼴, lambda m: "이 %s은 " % m.group("w"), s)
    except re.error:
        pass
    꼴 = _가림설정().get("이음절꼴")                     # 고침 41회(판정 27회차 E27-2). 「…않고 · …두고」 뒤 절에 견줄 행이 또 있으면 절을 문장으로 끊는다
    try:
        if isinstance(꼴, str) and 꼴:
            s = re.sub(꼴, lambda m: ("아니다" if m.group("v") == "아니" else _현재말(m.group("v"))) + ". ", s)
    except re.error:
        pass
    for 꼴 in _가림설정().get("문서번호꼴") or []:           # 고침 41회(미국시험 6 새 결함 11). 접수번호 · 문서 이름(10-K) 속 숫자는 값이 아니다
        try:
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, lambda m: re.sub(r"\d", "□", m.group(0)), s)
        except re.error:
            continue
    for 짝 in _가림설정().get("행번호꼴") or []:         # 「13번 행 43 · 13번의 43 · 43번 행 · 13번 0043 · 13번 A-043」 을 「13번 43」 으로
        try:
            if isinstance(짝, list) and len(짝) == 2 and all(isinstance(w, str) for w in 짝) and 짝[0]:
                s = re.sub(짝[0], 짝[1], s)
        except re.error:
            continue
    return s


def _행번호이상말(s):
    """고침 41회(판정 27회차 E27-7). 정규화(`_사유정규`) 뒤에도 남은 다른 꼴 견줄 행 번호(「13번 43a · 43-1 · 1-14 · B-43」,
    판단값 `넘긴몫까닭경보.가림.행번호이상꼴`)는 장부 행으로 못 읽으니 까닭경보 말로 낸다. 없으면 빈 목록."""
    꼴 = _가림설정().get("행번호이상꼴")
    낸 = []
    다 = _가림설정().get("다른시트견줌꼴")                  # 고침 45회(28회차부터 남은 조용). 「35 는 14번 43 과 다르게」 는 13번 밖 시트 행이라 장부 행으로 못 읽는다
    try:
        if isinstance(다, str) and 다:
            낸 += ["13번 밖 시트 행과 견준 말 「%s」(장부 행으로 읽지 못함)" % re.sub(r"\s+", " ", m.group(0)).strip() for m in re.finditer(다, s)]
    except re.error:
        pass
    if not (isinstance(꼴, str) and 꼴):
        return 낸
    try:
        return 낸 + ["견줄 행 번호 꼴을 못 읽은 말 「%s」" % re.sub(r"\s+", " ", m.group(0)).strip() for m in re.finditer(꼴, s)]
    except re.error:
        return 낸


def _부정겹침말(s):
    """고침 44회. 부정이 셋 겹친 말(판단값 `넘긴몫까닭경보.가림.부정겹침꼴`, 「바꾸지 않은 바 없지 않다」)은 뜻을 정하지 못해 까닭경보 조각으로 낸다."""
    낸 = []
    for 꼴 in _가림설정().get("부정겹침꼴") or []:
        try:
            if isinstance(꼴, str) and 꼴:
                낸 += ["부정이 셋 겹쳐 뜻을 정하지 못한 말 「%s」" % re.sub(r"\s+", " ", m.group(0)).strip() for m in re.finditer(꼴, s)]
        except re.error:
            continue
    return 낸


def _참고가림(s, t, x):
    """고침 41회(판정 27회차 헛 까닭경보). 값 있는 「X 의견은 참고로 본다 · X 로 확정한 바 없다 · X 를 수용한 바 없다」(판단값 `넘긴몫까닭경보.가림.참고기각꼴`)는
    같은 글의 다른 문장에 지금 값이 있을 때만 X 를 버린 말(「X 안은 기각했다」)로 읽는다. 지금 값이 글에 없으면 그대로 둔다(경보, 보수 쪽)."""
    꼴 = _가림설정().get("참고기각꼴")
    if not (isinstance(꼴, str) and 꼴 and t):
        return s
    try:
        조각 = re.split(r"(?<=[.;!?\n])", s)
        for i, 문 in enumerate(조각):
            if not re.search(꼴, 문):
                continue
            남 = "".join(조각[:i] + 조각[i + 1:])
            if any(_값지금(w, t, x) for _a, _b, w in _값자리들(남, t)):
                조각[i] = re.sub(꼴, " 안은 기각했다", 문)
        return "".join(조각)
    except re.error:
        return s


def 확인닫음까닭(사유, 설, x, 확인=None, 장부=False):
    """구조 줄이면 (거절 글 또는 None, 경보 글 또는 None, 참), 구조 줄이 아니면 (None, None, 거짓). 못세움 줄은 (확인이 있으면 거절 글, None, "못세움")."""
    s = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*$", "", "%s" % (사유 or "")).strip()
    s = _사유정규(s)                                      # 고침 41회(판정 27회차 E27-1 · E27-7). 존재 서술 · 이 행 목적격 · 행 번호 꼴을 맞춘 글로 판별한다
    if isinstance(확인, str):
        # 고침 32회(판정 18회차 에스원 N1). 확인 값은 여기 한 곳에서 NFC 로 맞춰 읽는다(맥 입력 · 복사의 NFD 글이 같은 분류 이름을 거절당하지 않게)
        확인 = unicodedata.normalize("NFC", 확인)
    t = _구조대상(설, x, s)
    if not t:
        if 확인 is not None:
            return ("이 줄은 확인 값으로 닫는 줄이 아닙니다(분류 · 스위치 · 가정 키 숫자 · 원가 줄 대응 줄이 아님). `--확인` 없이 까닭을 적는다", None, False)
        return None, None, False
    s = _이행번호(s, t)                                  # 고침 46회(V32-2). 「이 행은 · 이 행과 13번 N 은 같게」 는 이 줄 행 번호를 주어로 견준다
    if t["갈래"] == "못세움":
        # 고침 32회(판정 18회차 E-묶임). 결정을 묻는데 결정 칸을 못 세운 줄은 글로 닫지 않는다(「영구 OPM 7.60% 로 올린 것으로 본다」 가 닫던 틈).
        # 막다른 길이 되지 않게 지금 값을 그대로 둔다는 확인(판단값 `넘긴몫묶임.그대로말`)으로 닫는 길을 둔다. 까닭 글은 빈말 · 미루기만 잰다
        그대로 = [w for w in (묶임설정().get("그대로말") or ["그대로"]) if isinstance(w, str) and _붙임(w)] or ["그대로"]
        if 확인 is None or not ("%s" % 확인).strip() or _붙임(("%s" % 확인).strip("\"'「」`")) not in {_붙임(w) for w in 그대로}:
            return _못세움글(t, x, 확인, 장부, 그대로[0]), None, "못세움"
        까 = _까닭글검사(사유, 설, x, t)
        # 고침 33회(판정 19회차 W2). 못세움 줄은 견줄 지금 값이 없다. 까닭 글이 값 · 결정을 말하면(「7.60% 로 올린 것으로 본다」) 까닭경보를 남긴다
        가s, 가t = _기각가림(s, t, x) if not 까 else (s, t)   # 고침 36회. 부정 · 기각된 다른 값 · 단위를 고른 글로 본다
        말 = [] if 까 else _가림표빼기(_값말함(가s) + _까닭경보말(가s, 가t))
        if not 까:
            try:
                말 = _결정대상맞춤(말, 가s, 가t, 확인, x)     # 고침 34회(판정 20회차 W2). 숫자 없는 결정(「공정가치를 반영한다」)도 대상이 지금 값이 아니면 까닭경보
            except Exception:                           # noqa: BLE001
                pass
            말 += [w for w in (가t or {}).get("가림경보") or [] if w not in 말]     # 고침 38회(판정 24회차 B24-1). 「그대로 두자는 안은 기각했다」
            영어, 영글 = _영어글("%s" % (사유 or ""), 설)      # 고침 47회(미국시험 12). 못세움 줄도 영어 까닭 글의 사실(없음 주장 · 셈 · 맞대 볼 수 없는 사실)을 원문과 맞댄다
            if 영어:
                말 += [w for w in _영어사실못맞댐(영글, 설, x) if w not in 말]
            말 = _가림표빼기(말)
        경 = ("까닭 글에 다른 결정으로 읽히는 말이 있다(%s). 닫는 조건은 아니다. 이 줄은 결정 칸을 못 세워 까닭 글의 값이 가정에 닿지 않는다. "
             "결정은 확인 값 「%s」%s 받았다(지금 값을 그대로 둠). 다른 결정이면 %s 고치고 다시 돌린다"
             % (" · ".join(말), 그대로[0], _으로끝(그대로[0]),
                ("가정 %s 을" % " · ".join("`%s`" % w for w in (t.get("칸") or [])[:6])) if t.get("칸") else "이 줄이 가리키는 가정 칸을")) if 말 else None
        return 까, 경, "못세움"
    if t.get("막음"):
        return t["막음"], None, True                   # 고침 34회. 원가 줄 성격이 비었거나 대기 표지면 어떤 확인으로도 닫지 않는다
    어 = _스위치어긋남(t, x) if t["갈래"] == "분류" else None
    if 어:
        return 어, None, True
    if 확인 is None or not ("%s" % 확인).strip():
        return _확인없음글(t, x, 장부), None, True
    다 = _확인견줌(확인, t, x)
    if 다:
        return 다, None, True
    까 = _까닭글검사(사유, 설, x, t)
    if 까:
        return 까, None, True
    s = _마디닫힘걷기(s)                                 # 고침 48회(판정 34회차 헛 까닭경보). 닫힌 다툼 마디 · 부사 「반대로」 는 다른 결정 말이 아니다
    s = _참고가림(s, t, x)                               # 고침 41회. 지금 값을 따로 적은 글의 「X 는 참고로 본다 · X 로 확정한 바 없다」 는 X 를 버린 말이다
    if _의견값물음(x) or ((x or {}).get("종류") == "원천 물음" and ((x or {}).get("값물음") is True or _값물음((x or {}).get("글")))):
        for 꼴 in _값물음설정().get("값사유가림꼴") or []:   # 고침 46회(V32-5). 값 물음 줄의 「매출 · EBIT 에서 뺐다 · 차감」 은 값을 어디서 뺐는지 적은 말이다
            try:
                if isinstance(꼴, str) and 꼴:
                    s = re.sub(꼴, " ", s)
            except re.error:
                continue
    가s, 가t = _기각가림(s, t, x)                         # 고침 36회(판정 22회차 헛 까닭경보). 부정 · 기각된 다른 값, 다른 행 조각을 가리고 단위를 맞춘 글
    말 = _다른결정말(가s, 설, x, 가t, 확인)
    말 += [w for w in _의견금액만(사유, x) if w not in 말]   # 고침 47회(판정 33회차 X33-5). 금액만 적고 어디서 뺐는지 없는 검토 의견 사유
    말 += [w for w in _성격다른말(s, t) if w not in 말]     # 고침 34회. 원가 줄 성격 줄은 까닭 글의 다른 성격 이름도 본다
    말 += [w for w in _행번호이상말(s) if w not in 말]     # 고침 41회(판정 27회차 E27-7). 다른 꼴 견줄 행 번호는 장부에서 못 읽는다
    말 += [w for w in _부정겹침말("%s" % (사유 or "")) if w not in 말]   # 고침 44회(28회차부터 남은 조용). 부정이 셋 겹친 말
    말 += [w for w in _까닭다른값(가s, 가t, x) if w not in 말]   # 고침 42회(판정 28회차 G28-5). 지금 값을 둔다는 글 속 다른 값
    영어, 영글 = _영어글("%s" % (사유 or ""), 설)          # 고침 43회(J29-9). 영어 까닭 글의 출처 수 · 맞대 보지 못한 사실(원래 글로 본다)
    if 영어:
        말 += [w for w in _영어사실못맞댐(영글, 설, x) if w not in 말]
        영설 = _영어설정(설)                              # 고침 45회(미국시험 10 결함 2). 영어 까닭 글은 결정 말(허용 목록)이 있어야 조용히 받는다
        try:
            초 = re.search(영설.get("초안수꼴") or "(?!)", 영글)   # 고침 48회(미국시험 13 새 결함 6). 「draft rejected; 46 days」 는 출처 없는 수다
            if 초 and not re.search(영설.get("출처꼴") or "(?!)", 영글[초.start():]):   # 고침 50회(미국시험 15). 수 곁의 출처만 본다
                말.append("버린 초안 말 곁의 수 「%s」 에 출처가 없음(판단값 `넘긴몫사유.영어사유.초안수꼴`)" % 초.group("n").strip())
            if 영설 and not re.search(영설.get("결정꼴") or "(?!)", 영글) and not re.search(영설.get("사람표지꼴") or "(?!)", 영글):
                말.append("영어 까닭 글에 결정 말(판단값 `넘긴몫사유.영어사유.결정꼴`)이 없음")
        except re.error:
            pass
    확글 = re.sub(r"\s+", " ", "%s" % 확인).strip().strip("\"'`「」").strip()        # 고침 32회. 확인 값의 「」 를 겹쳐 보이지 않는다
    경 = ("까닭 글에 다른 결정으로 읽히는 말이 있다(%s). 닫는 조건은 아니다. 결정은 확인 값 「%s」%s 받았다. 다른 결정이면 %s"
         % (" · ".join(말), 확글, _으로끝(확글), _바꿈글(t))) if 말 else None
    return None, 경, True


def _이행번호(s, t):
    """고침 46회(판정 32회차 V32-2). 주어가 수가 아닌 견줌(「이 행은 13번 37 과 같게 · 이 행과 13번 37 은 같은 분류로」, 판단값 `넘긴몫까닭경보.가림.이행견줌꼴`,
    이름 붙은 묶음 n 은 견줄 행)의 이 행을 이 줄 행 번호로 바꿔 견줄 행 길에 태운다. 줄 행이 하나면 그 행, 둘이고 견줄 행이 그 가운데 하나면 나머지 행.
    정하지 못하면 그대로."""
    꼴들 = _가림설정().get("이행견줌꼴")
    if not (isinstance(꼴들, list) and t and t.get("갈래") == "분류"):
        return s
    행들 = list(dict.fromkeys("%s" % n for n, _v, _w in (t.get("행") or [])))
    if not 행들:
        return s
    def 자기(n):
        if len(행들) == 1:
            return 행들[0]
        남 = [r for r in 행들 if r.lstrip("0") != n.lstrip("0")]
        return 남[0] if len(남) == 1 and len(남) < len(행들) else None
    def 바꿈(m):
        r = 자기(m.group("n"))
        return ("%s 는 13번 %s 과 " % (r, m.group("n"))) if r else m.group(0)
    for 꼴 in 꼴들:
        try:
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, 바꿈, s)
        except (re.error, IndexError):
            continue
    return s


def _못세움글(t, x, 확인, 장부, 그대로):
    """고침 32회. 결정 칸을 못 세운 줄의 안내 글. 바꿀 칸 후보와 지금 값 확인 길을 보인다."""
    머 = "확인 값 없이 닫힌 줄입니다. " if (장부 and 확인 is None) else ""
    받지않음 = ("확인 값 「%s」%s 이 줄에서 받지 않는다. " % (re.sub(r"\s+", " ", "%s" % 확인).strip(), _조사(re.sub(r"\s+", " ", "%s" % 확인).strip(), " 은", " 는"))) if (확인 is not None and ("%s" % 확인).strip()) else ""
    칸 = [w for w in t.get("칸") or [] if w]
    칸글 = ("가정 %s" % " · ".join("`%s`" % w for w in 칸[:6])) if 칸 else "이 줄이 가리키는 가정 칸"
    return ("%s%s이 줄의 결정 칸을 못 찾았다(%s). 사유 글에서 결정을 읽지 않는다. 결정을 바꾸려면 %s %s 고치고 다시 돌린다. "
            "지금 값을 그대로 둘 때는 `--사유 %s \"까닭\" --확인 %s` %s 닫는다"
            % (머, 받지않음, t.get("까닭") or "칸 없음", 칸글, "을" if 칸 and _으로(칸[-1].strip("`")) == "으로" else "를",
               (x or {}).get("키") or "<키>", 그대로, _으로끝(그대로)))


def _분류줄(x, 설):
    """판정 14회차 H14-2. 줄 글에 판단값 `분류줄낱말` 이 있으면 분류를 묻는 줄이다."""
    줄글0 = re.sub(r"\s+", "", "%s" % ((x or {}).get("글") or ""))
    return x is not None and any(isinstance(w, str) and w and w in 줄글0 for w in 설.get("분류줄낱말") or [])


def _수단위(v):
    """「0.7%」 · 「1,712억」 꼴 숫자 글을 (값, 소수 자리 수, 단위) 로. 못 읽으면 None."""
    m = re.fullmatch(r"(\d[\d,]*)(?:\.(\d+))?(\D*)", re.sub(r"\s+", "", "%s" % v))
    if not m:
        return None
    return float(m.group(1).replace(",", "") + ("." + m.group(2) if m.group(2) else "")), len(m.group(2) or ""), m.group(3)


def _무게수인가(v, x, 설):
    """판정 15회차 J15-3. 사유의 숫자(v)가 이 줄의 무게 까닭(도구가 적은 값 영향 · 크기 글)에 든 숫자와 같으면(사유가 적은 자리로 반올림해 같음)
    참. 도구가 이미 적은 숫자는 줄 글의 숫자처럼 사람이 더한 사실로 세지 않는다(무게 까닭에만 있는 숫자를 줄 글과 같게 본다)."""
    a = _수단위(v)
    if not a:
        return False
    for 꼴 in 설.get("사실수꼴") or []:
        try:
            for m in re.finditer(꼴, "%s" % ((x or {}).get("무게까닭") or "")):
                b = _수단위(m.group(0))
                if b and b[2] == a[2] and abs(round(b[0], a[1]) - a[0]) < 1e-9:
                    return True
        except re.error:
            continue
    return False


def _사유사실(s, 설, x):
    """판정 13회차. 사유에 든 사실 가운데 이 줄 글에 없는 것(낱말 · 사실 숫자 · 출처 하나).
    판정 15회차. (1) 숫자에 붙은 단위 · 조사 낱말(「원과」 · 「억은」)은 낱말로 세지 않는다(숫자는 `사실수꼴` 이 센다). (2) 판단값 `사실꼬리`(대로)는
    앞 한 글자만 남아도 뗀다(「의견대로」 의 「의견」). (3) 이 줄의 무게 까닭에 든 숫자(도구가 적은 값 영향)는 사실로 세지 않는다(J15-3)."""
    줄글 = "%s" % ((x or {}).get("글") or "")
    줄글0 = re.sub(r"\s+", "", 줄글)
    줄낱 = {w for w in _사유낱말들(줄글, 설) if len(w) >= 3}
    출처 = {w for w in 설.get("출처낱말") or [] if isinstance(w, str)}
    비 = set()
    for k in ("사실아님", "빈낱말", "빈말", "일반말", "처리말", "결정말"):
        비 |= {re.sub(r"\s+", "", w) for w in 설.get(k) or [] if isinstance(w, str) and w}
    끝 = tuple(w for w in 설.get("사실끝뺌") or [] if isinstance(w, str) and w)
    날끝 = tuple(w for w in 설.get("사실날끝뺌") or [] if isinstance(w, str) and w)
    꼬리 = sorted((w for w in (설.get("낱말꼬리") or []) if isinstance(w, str) and w), key=len, reverse=True)
    틀 = _사유재료.get("틀") or set()
    면명사 = {w for w in 설.get("면명사") or [] if isinstance(w, str) and w}

    def 비말(w):                                         # 빈 말 둘을 붙여 쓴 낱말(「확인완료」)도 빈 말이다
        return w in 비 or any(w[:i] in 비 and w[i:] in 비 for i in range(1, len(w)))
    # 고침 41회(미국시험 6 새 결함 11). 표식 낱말(「TEST ONLY」)은 사실로 세지 않는다. 한글이 없는 영어 글은 영어 낱말(판단값 `넘긴몫사유.영어사실`
    # 최소글자 이상, 일반말 밖)도 사실로 센다(종전에는 대문자 약어 · 숫자 붙은 말만 셌다)
    영 = 설.get("영어사실") if isinstance(설.get("영어사실"), dict) else {}
    for w in sorted((w for w in 영.get("표식낱말") or [] if isinstance(w, str) and w), key=len, reverse=True):
        s = re.sub(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(w), " ", s)
    영어글 = bool(영) and not re.search(r"[가-힣]", s)
    영최소 = 영.get("최소글자") if isinstance(영.get("최소글자"), int) and not isinstance(영.get("최소글자"), bool) else 4
    영일반 = {w.lower() for w in 영.get("일반말") or [] if isinstance(w, str)}
    사꼬 = sorted((w for w in (설.get("사실꼬리") or []) if isinstance(w, str) and w), key=len, reverse=True)
    낸 = set()
    for mm in re.finditer(r"[가-힣]+|[A-Za-z][A-Za-z0-9&]+", s):
        날 = mm.group(0)
        if mm.start() > 0 and s[mm.start() - 1].isdigit() and re.match(r"(?:조|억|백만원|만원|원|배|개월|인|명)", 날):
            continue                                    # 숫자에 붙은 단위 · 조사(「292,342,005,000원과」 의 「원과」). 숫자는 `사실수꼴` 이 따로 센다
        w = next((날[:-len(c)] for c in 사꼬 if len(날) > len(c) and 날.endswith(c)), None) or _낱말꼬리뗌(날, 꼬리)
        if len(w) < 2 or w in 출처 or 날 in 출처 or 비말(날) or 비말(w) or w in 틀:
            continue
        if re.fullmatch(r"[A-Za-z0-9&]+", w) and not re.search(r"[A-Z]{2}|\d", w):
            if not (영어글 and len(w) >= 영최소 and w.lower() not in 영일반 and w.lower() not in {q.lower() for q in 출처}):
                continue                                # 영문은 약어(대문자 둘 이상)나 숫자 붙은 말(md5)만 사실로 센다(영어 글은 위 판단값)
            if w.lower() in 줄글0.lower():
                continue
        if w not in 면명사 and ((끝 and w.endswith(끝)) or (날끝 and 날.endswith(날끝))):
            continue                                    # 용언 · 부사 꼴. 판정 14회차 O14-1. 「라면」 처럼 「면」 으로 끝나는 명사(`면명사`)는 뺀다
        if w in 줄글0 or any(w.startswith(n) for n in 줄낱):
            continue                                    # 이 줄 글의 낱말과 그 합성어(퇴직급여율 의 퇴직급여)는 대상이다
        낸.add(w)
    쓴자리 = []
    for 꼴 in 설.get("사실수꼴") or []:
        try:
            for m in re.finditer(꼴, s):
                v = re.sub(r"\s+", "", m.group(0))
                if any(a < m.end() and m.start() < b for a, b in 쓴자리):
                    continue                            # 앞 꼴이 이미 센 숫자(「1,712억」 의 「1,712」)
                쓴자리.append((m.start(), m.end()))
                if re.search(r"(?:[AR]-|M-\d+-|근거\.|1[23]번\s*)$", s[:m.start()]) or v in 줄글0 or _무게수인가(v, x, 설):
                    continue
                낸.add(v)
        except re.error:
            continue
    if _출처있음(s, 설):
        낸.add("출처")
    return 낸


def _사유동어반복(s, 설, x):
    """판정 13회차 K13-1 · S13-3. 같은 대상 낱말(가정 번호 · 13번 n · 이 줄 글의 낱말)이 판단값 `동어반복수` 번 이상이면 (낱말, 수)."""
    n = _설정수(설, "동어반복수", 3)
    셈 = {}
    for m in re.finditer(r"(?<![A-Za-z])(?:[AR]-\d+|근거\.\d+|1[23]번\s*\d+)", s):
        k = re.sub(r"\s+", " ", m.group(0))
        셈[k] = 셈.get(k, 0) + 1
    줄글0 = re.sub(r"\s+", "", "%s" % ((x or {}).get("글") or ""))
    # 판정 14회차 O14-3. 「매입채무라서」 · 「매입채무이므로」 도 같은 낱말로 센다(판단값 `반복꼬리`, 이 검사에서만 뗀다)
    덧꼬리 = sorted((w for w in (설.get("반복꼬리") or []) if isinstance(w, str) and w), key=len, reverse=True)
    꼬리 = sorted((w for w in (설.get("낱말꼬리") or []) if isinstance(w, str) and w), key=len, reverse=True)
    뺄 = {w.lower() for w in (설.get("동어반복뺄말") or []) if isinstance(w, str) and w}   # 고침 47회(미국시험 12 새 결함 6). 기능어 · 일반 명사는 세지 않는다
    for 날 in re.findall(r"[가-힣]+|[A-Za-z][A-Za-z&]+", s):
        w = _낱말꼬리뗌(_낱말꼬리뗌(날, 덧꼬리), 꼬리)
        if w.lower() in 뺄:
            continue
        if len(w) >= 2 and w in 줄글0:
            셈[w] = 셈.get(w, 0) + 1
    많 = sorted(((c, k) for k, c in 셈.items() if c >= n), reverse=True)
    return (많[0][1], 많[0][0]) if 많 else None


# 판정 12회차. 사유 검사 재료(`_사유재료짓기` 가 채운다): 여러 줄에 공통인 틀 낱말, 계정 · 항목 이름, 13번 줄 이름
_사유재료 = {"틀": set(), "이름": [], "행": {}, "드문": set(), "행기본": {}, "소비처": {}, "가정": {}, "엔진안읽음": set(), "기타행": [], "칸말": {}}


def _낱말꼬리뗌(낱, 꼬리):
    for w in 꼬리:
        if len(낱) - len(w) >= 2 and 낱.endswith(w):
            return 낱[:-len(w)]
    return 낱


def _사유낱말들(글, 설):
    꼬리 = sorted((w for w in (설.get("낱말꼬리") or []) if isinstance(w, str) and w), key=len, reverse=True)
    return [_낱말꼬리뗌(w, 꼬리) for w in re.findall(r"[가-힣]+|[A-Za-z][A-Za-z&]+", "%s" % (글 or ""))]


def _사유재료짓기(줄, 폴더, 설=None):
    """판정 12회차. 사유 검사 재료를 짓는다. 틀: 줄 글 가운데 판단값 `틀비율` 이상의 줄에 든 낱말(기본값 줄 공통 문구 따위).
    이름: 원천 조립의 태그 이름 · 못 찾은 이름 · 물음 이름 · 계정명, 가정 구조의 이름, 결합 · 거친 바퀴의 손잡이 이름, 판단값 `항목말`."""
    설 = 설 if 설 is not None else 정렬설정()[1]
    _사유재료["폴더"] = 폴더                              # 고침 43회(J29-9). 영어 사유의 출처 수를 맞댈 원문 자리
    _사유재료["행구성"] = {}
    셈 = {}
    for x in 줄 or []:
        for w in set(_사유낱말들(x.get("글"), 설)):
            셈[w] = 셈.get(w, 0) + 1
    n = len(줄 or [])
    비 = 설.get("틀비율") if isinstance(설.get("틀비율"), (int, float)) and not isinstance(설.get("틀비율"), bool) else None
    최소줄 = 설.get("틀최소줄") if isinstance(설.get("틀최소줄"), int) else 10
    _사유재료["틀"] = {w for w, c in 셈.items() if 비 is not None and n >= 최소줄 and c >= max(2, 비 * n)}
    희 = 설.get("드문줄") if isinstance(설.get("드문줄"), int) else 0
    _사유재료["드문"] = {w for w, c in 셈.items() if c <= 희}
    이름, 행 = set(w for w in (설.get("항목말") or []) if isinstance(w, str) and len(w) >= 2), {}

    def 이름더(nm):
        nm = re.sub(r"\s+", "", "%s" % (nm or ""))
        if len(nm) >= 2:
            이름.add(nm)
    if 폴더:
        원 = _읽기(os.path.join(폴더, "원천_조립.json"))
        원 = 원 if isinstance(원, dict) else {}
        for k, v in (원.get("태그") or {}).items() if isinstance(원.get("태그"), dict) else []:
            for t in v if isinstance(v, list) else [v]:
                m = re.search(r"\(([^()]+)\)\s*$", "%s" % t)
                if m:
                    이름더(m.group(1))
                    행.setdefault("%s" % k, []).append(re.sub(r"\s+", "", m.group(1)))
        for k, v in (원.get("못찾은이름") or {}).items() if isinstance(원.get("못찾은이름"), dict) else []:
            이름더(v)
            행.setdefault("%s" % k, []).append(re.sub(r"\s+", "", "%s" % v))
        for 칸, 이칸 in (("물음", "이름"), ("구획자동", "계정명"), ("기타후보", "계정명"), ("행없는계정", "계정명")):
            for y in 원.get(칸) or []:
                if isinstance(y, dict):
                    이름더(y.get(이칸))
                    if 칸 == "물음" and "%s" % (y.get("번호") or "") and y.get(이칸):
                        행.setdefault("%s" % y["번호"], []).append(re.sub(r"\s+", "", "%s" % y[이칸]))
        구성 = {}                                         # 고침 51회(E37-1). 구획 자동 배치 구성 이름(행마다). 다른 행 이름 맞대기에만 쓴다
        for y in 원.get("구획자동") or []:
            if isinstance(y, dict) and "%s" % (y.get("행") or "") and y.get("계정명"):
                구성.setdefault("%s" % y["행"], set()).add(re.sub(r"\s+", "", "%s" % y["계정명"]))
        _사유재료["행구성"] = 구성
        가 = _읽기(_가정파일(폴더))

        def 훑기(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "이름" and isinstance(v, str):
                        이름더(v)
                    else:
                        훑기(v)
            elif isinstance(o, list):
                for v in o:
                    훑기(v)
        훑기((가 or {}).get("구조") if isinstance(가, dict) else None)
        결 = _읽기(os.path.join(폴더, "결합민감도.json"))
        for 곳 in ("손잡이", "뺀손잡이"):
            for h in ((결 or {}).get(곳) or []) if isinstance(결, dict) else []:
                if isinstance(h, dict):
                    이름더(_이름다듬기(h.get("이름")))
        바 = _읽기(os.path.join(폴더, "거친바퀴.json"))
        for r in ((바 or {}).get("표") or []) if isinstance(바, dict) else []:
            if isinstance(r, dict):
                이름더(_이름다듬기(r.get("이름")))
    _사유재료["이름"] = sorted(이름, key=len, reverse=True)
    _사유재료["폴더"] = 폴더                                   # 고침 34회. 원가 줄 성격 줄이 동인 지도를 읽는다
    _사유재료["행"] = 행
    _사유재료["행기본"] = _행기본짓기(폴더) if 폴더 else {}
    가0 = _읽기(_가정파일(폴더)) if 폴더 else None     # 판정 15회차. 결정 대조가 읽는 가정 소비처
    소0 = 가0.get("소비처") if isinstance(가0, dict) and isinstance(가0.get("소비처"), dict) else {}
    _사유재료["소비처"] = {"%s" % k: v.strip() for k, v in 소0.items() if isinstance(v, str) and v.strip()}
    # 고침 33회(판정 19회차 R19-1). 분류 칸은 엔진 · 붓기와 같은 길(`_칸분류글`)로 읽는다. 소비처 키가 없는 행은 원천근거 넷째 칸 글을 싣고
    # 그 칸 이름을 `칸말` 에 둔다(거절 · 안내 글이 「가정 `원천근거.43` 넷째 칸」 을 적는다)
    _사유재료["칸말"] = {}
    _사유재료["어긋남"] = {}
    if isinstance(가0, dict):
        for n in _분류칸행들(가0):
            c = _칸분류글(가0, n)
            if c["출처"] == "원천근거[3]" and c["글"]:
                _사유재료["소비처"][n] = c["글"]
                _사유재료["칸말"][n] = c["칸말"]
            # 고침 34회(판정 20회차 N20-1). 엔진이 읽는 칸이 비었거나 글이 아닌데 워크북에는 다른 값이 보이는 행(줄 분류칸글 「빈칸」 꼴).
            # 원천 물음 「지금 값」 글 · 확인 견줌 · 확인 안내 글이 이 행을 「빔」 으로 적지 않고 분류칸글 줄을 먼저 말한다
            if _분류칸줄설까(c) == "빈칸":
                보 = _값보기(c["워크북"])
                _사유재료["어긋남"][n] = {"말": _원값말(c), "워크북": "%s 「%s」" % (c["워크북칸글"], 보),
                                       "워크북이": "%s 「%s」%s" % (c["워크북칸글"], 보, _조사(보, "이", "가"))}
    _사유재료["가정"] = 가0 if isinstance(가0, dict) else {}           # 판정 16회차 K16-2. 숫자 손잡이 줄의 가정 값
    원0 = _읽기(os.path.join(폴더, "원천_조립.json")) if 폴더 else None
    # 고침 31회 B3. 기타 계열 분류 줄이 가리키는 13번 행: 원천 조립 `기타후보` 의 태그가 든 `태그` 행
    기행 = set()
    if isinstance(원0, dict) and isinstance(원0.get("태그"), dict):
        for y in 원0.get("기타후보") or []:
            태 = "%s" % (y.get("태그") or "") if isinstance(y, dict) else ""
            for k, v in 원0["태그"].items() if 태 else []:
                if any(re.match(r"^%s(?:\s|$)" % re.escape(태), "%s" % t) for t in (v if isinstance(v, list) else [v])):
                    기행.add("%s" % k)
    _사유재료["기타행"] = sorted(기행, key=lambda n: int(n) if n.isdigit() else 0)
    try:                                                    # 고침 30회. 엔진이 소비처를 읽지 않는 행(engine-30 이 채운다)
        _사유재료["엔진안읽음"] = {"%s" % n for n in (_엔진안읽는행(os.path.dirname(여기), None) or ())}
    except Exception:                                       # noqa: BLE001
        _사유재료["엔진안읽음"] = set()


def _행기본짓기(폴더):
    """판정 14회차 J14-1 · K14-2. 원천 조립 소비처 물음 행마다 {기본, 스위치 (칸, 지금 값, 지금 값이 거는 분류, 스위치 값들) 또는 None, 적은(가정 소비처)}."""
    원 = _읽기(os.path.join(폴더, "원천_조립.json"))
    가 = _읽기(_가정파일(폴더))
    if not (isinstance(원, dict) and isinstance(가, dict)):
        return {}
    재 = {"스위치꼴": [w for w in (정렬설정()[0].get("스위치기본꼴") or []) if isinstance(w, str) and w],
         "스위치": 가.get("스위치") if isinstance(가.get("스위치"), dict) else {}}
    소 = 가.get("소비처") if isinstance(가.get("소비처"), dict) else {}
    보 = _보정행(원)
    낸 = {}
    for q in 원.get("물음") or []:
        if not (isinstance(q, dict) and q.get("종류") == "소비처" and q.get("번호") is not None):
            continue
        번 = "%s" % q["번호"]
        적 = _칸분류글(가, 번)["글"] or None                   # 고침 33회(R19-1). 소비처가 없으면 원천근거 넷째 칸(엔진 · 붓기와 같은 길)
        스 = _스위치줄(q, 재) if not q.get("기본") else None
        if 스:
            값들 = list(dict.fromkeys(re.findall(r"「([^」]{1,8})」\s*(?:이)?면", "%s" % (q.get("물음") or ""))))
            스 = (스[0], 스[1], 스[2], 값들 or [스[1]])
        y = 낸.setdefault(번, {"기본": None, "스위치": None, "적은": 적})
        y["기본"] = y["기본"] or (q.get("기본") or None)
        y["스위치"] = y["스위치"] or 스
        b = 보.get(번)                                    # 판정 15회차 N4. 보정 뒤 기준일 잔액(물음 금액과 다를 때만)
        if b and _수(q.get("금액")) and abs(abs(q["금액"]) - abs(b["후"])) >= 0.5:
            y["보정"] = b
    return 낸


def _말있음(s, 말들):
    return any(isinstance(w, str) and w and w in s for w in (말들 or []))


def _출처있음(s, 설):
    """판정 12회차 H12-2. 출처 낱말을 낱말 경계로만 찾는다(「AIR」 의 「IR」 · 「그쪽」 의 「쪽」 은 출처가 아니다).
    앞은 같은 글자 갈래(한글 · 영문)가 아니어야 하고, 뒤는 같은 갈래가 아니거나 끝 조사(`낱말꼬리`)여야 한다."""
    꼬리 = "|".join(re.escape(w) for w in sorted((w for w in (설.get("낱말꼬리") or []) if isinstance(w, str) and w), key=len, reverse=True))
    for w in 설.get("출처낱말") or []:
        if not (isinstance(w, str) and w):
            continue
        갈 = "A-Za-z" if re.match(r"[A-Za-z]", w) else "가-힣"
        뒤 = "(?:%s)(?![가-힣])" % 꼬리 if (꼬리 and 갈 == "가-힣") else "(?!x)x"
        if re.search(r"(?<![%s])%s(?:(?![%s])|%s)" % (갈, re.escape(w), 갈, 뒤), s):
            return True
    return False


def _대상예(x, 설, 수=3):
    """판정 12회차 S12-5 · H12-2. 거절 글에 보일 이 줄의 대상 예(뿌리의 가정 번호 · 13번 n · 이 줄 글에 든 항목 이름)."""
    예 = []
    for t in (x or {}).get("뿌리") or []:                     # 묶기가 단 뿌리(「A-156」 · 「13번 53」 · 「편입 2025」 · 「손잡이 <이름>」)
        t = "%s" % t
        if re.match(r"^(?:A-\d+|13번 \d+|편입 \d+|WACC \d+)$", t):
            예.append(t)
        elif t.startswith("손잡이 "):
            예.append(t[4:])
    if len(예) < 수:
        줄글 = "%s" % ((x or {}).get("글") or "")
        틀 = _사유재료.get("틀") or set()
        줄글0 = re.sub(r"\s+", "", 줄글)
        자리 = sorted((줄글0.find(nm), nm) for nm in _사유재료.get("이름") or []
                    if len(nm) >= 3 and nm in 줄글0 and nm not in 틀 and re.search(r"[가-힣]{2}", nm))
        for _i, nm in 자리:
            if nm not in 예 and not any(nm in e for e in 예):
                예.append(nm)
            if len(예) >= 수:
                break
    return 예[:수]


def 사유검사할줄(x, 설):
    """판정 9회차 K9-2 · S9-6. 내용 없는 사유를 거절할 줄: 판단값 `넘긴몫사유.종류` 의 줄이거나 무게가 사람 몫 바닥 이상인 줄(묶기 뒤)."""
    if x.get("종류") in set(설.get("종류") or []):
        return True
    if x.get("층") in set(설.get("검사층") or []):     # 판정 13회차 D13-1. 무게 0 인 보통 줄(시나리오 이야기 · ㉟ 기타 계열)도 사유를 잰다
        return True
    # 판정 11회차 K11-4. 무게가 0 보다 큰 줄(결합 무게 0.1~10% 줄), 근거.n 줄, 사람 몫 줄(층 위 · 사람) 전부를 잰다
    if (x.get("무게") or 0.0) > 0 or x.get("층") in ("위", "사람"):
        return True
    return bool(re.search(r"근거\.\d+", "%s" % (x.get("글") or ""))) or x.get("출처") in ("가정 근거", "동인 진단")


_사이못닫음시각 = {}


def _사유표(장부, 옛키로=False):
    """장부 파일의 {키: 사유}. 내용 없는 사유로 닫지 못한 줄(`사유못닫음`)의 사유도 실어 다시 잰다(판정 8회차 S8-4).
    옛키로 = True 면 {옛키: 사유}(판정 9회차 H9-5. 글에 묶인 줄의 표지 뺀 키로 잇는다)."""
    낸 = {}
    if not 옛키로:
        _옛합친표.clear()                                   # 판정 12회차 J12-1. 이번에 읽는 장부로만 채운다
        _나뉜키.clear()
        _공유옛사유.clear()                                 # 판정 13회차 K13-2
        _옛공유표.clear()
        _옛칸사유.clear()
        _옛칸사유키.clear()
        _옛묶임사유.clear()
        _확인표.clear()
        _사이못닫음시각.clear()                            # 미국 고침 16회(미국시험 16 새 3)
    for x in ((장부 or {}).get("줄") or []) if isinstance(장부, dict) else []:
        if isinstance(x, dict):
            # 미국 고침 16회(미국시험 16 새 3). `--사유` 로 거절된 사이닫힘값 사유를 장부 `사유못닫음` 에 남긴 시각(다시 잴 때 잇는다)
            y = x.get("사유못닫음")
            if not 옛키로 and isinstance(y, dict) and y.get("시각") and ("%s" % x.get("키") or "").startswith("사이닫힘값:"):
                _사이못닫음시각[x["키"]] = (y.get("사유"), y["시각"])
            v = x.get("사유") or ((x.get("사유못닫음") or {}).get("사유") if isinstance(x.get("사유못닫음"), dict) else None)
            k = x.get("옛키") if 옛키로 else x.get("키")
            # 고침 31회. 사유와 함께 적은 확인 값(`--확인`). 닫히지 못한 줄은 `사유못닫음.확인` 에 남는다
            확 = x.get("확인") if x.get("사유") else ((x.get("사유못닫음") or {}).get("확인") if isinstance(x.get("사유못닫음"), dict) else None)
            if v and k and 확 is not None:
                _확인표.setdefault(("옛" if 옛키로 else "") + k, 확)
                if 옛키로 and x.get("키") not in _칸키들 and isinstance(x.get("글"), str):
                    _확인표.setdefault("옛정:" + (x.get("정규키") or _정규키(x.get("출처") or "", x.get("종류"), x.get("번호"), x["글"])), 확)
            # 판정 11회차 H11-4. 사유를 단 옛 줄의 글과 다시 열림 표지(사람이 다시 사유를 달기 전까지 이어진다)
            옛글 = ("%s" % (x.get("글") or ""), x.get("다시열림") or False)
            if isinstance(x.get("옛합친"), dict) and x["옛합친"].get("키") and not 옛키로:
                # 판정 12회차 J12-1. 못 보낸 옛 합친 줄 사유를 잇는다. 나뉜 뒤에 쓴 줄(`옛합친` 칸)의 사유는 그 줄 몫이다
                if x.get("옛합친사유"):
                    _옛합친표.setdefault(x["옛합친"]["키"], x["옛합친사유"])
                if x.get("키"):
                    _나뉜키.add(x["키"])
            if not 옛키로:                                  # 판정 13회차 K13-2. 한 키를 같이 쓴 옛 줄들의 사유를 옛키별로, 나뉜 줄이 못 보낸 사유를 이어 둔다
                if v and k:
                    _공유옛사유.setdefault(k, {})[x.get("옛키") or ""] = v
                if isinstance(x.get("옛공유"), dict) and x["옛공유"].get("키") and x.get("옛공유사유"):
                    _옛공유표.setdefault(x["옛공유"]["키"], x["옛공유사유"])
            if v and k and not 옛키로 and x.get("번호") is not None and (x.get("종류") == "원천 물음" or (x.get("옛키") and "정규키" not in x)):
                # 판정 16회차 S16-3. 원천 물음 칸 줄의 사유를 (출처, 종류, 번호) 로 둔다. 가정이 바뀌어 칸 키가 바뀐 새 줄이 찾는다.
                # 판정 17회차 K17-3. 칸에 묶인 다른 줄(근거 · 원천근거 · WACC근거 칸 줄. 정규키 없이 옛키만 단 줄)도 같이 둔다
                _옛칸사유.setdefault((x.get("출처"), x.get("종류"), "%s" % x["번호"]), []).append((k, x.get("옛키") or "", v, 확))
            if v and k and not 옛키로 and x.get("옛칸사유"):
                # 고침 32회. 번호 없는 줄(자체검사 경보 · 검토 의견)과 키가 그대로인 줄의 표지도 잇는다. 값은 그 옛 사유가 온 옛 줄의 옛키(옛 장부는 None)
                _옛칸사유키[k] = x.get("옛칸사유옛키") if isinstance(x.get("옛칸사유옛키"), str) else None
            if v and k and not 옛키로 and (x.get("번호") is None or not (x.get("종류") == "원천 물음" or (x.get("옛키") and "정규키" not in x))):
                # 고침 32회(에스원 N4 · 오뚜기 E3). 번호 없는 결정 줄(자체검사 숫자 줄 따위)은 글에 묶인 키라 값이 바뀌면 키가 바뀐다.
                # 줄이 가리키는 결정 칸(`_묶임이름`)으로 사유를 두고 키가 바뀐 새 줄이 찾는다.
                # 고침 33회(판정 19회차 오뚜기 E3 98c176f69c). 번호가 있어도 글에 묶인 줄(검토 의견 R-161 처럼 같은 번호 줄이 여럿)은 같은 길로 둔다.
                # 칸에 묶인 줄(원천 물음 · 근거 칸 줄)은 위 `_옛칸사유` 가 맡는다
                묶 = _묶임이름(x)
                if 묶:
                    _옛묶임사유.setdefault((x.get("출처"), x.get("종류"), 묶), []).append((k, x.get("옛키") or "", v, 확))
            if v and k:
                낸.setdefault(k, v)
                _사유옛글[("옛" if 옛키로 else "") + k] = _사유옛글.get(("옛" if 옛키로 else "") + k) or 옛글
            if v and 옛키로 and x.get("키") not in _칸키들 and isinstance(x.get("글"), str):
                # 판정 10회차 H10-4. 옛 장부 줄의 정규키(장부에 적힌 것, 없으면 실린 글로 센다). 8회차 키처럼 정규키 칸이 없는 장부도 잇는다
                정 = x.get("정규키") or _정규키(x.get("출처") or "", x.get("종류"), x.get("번호"), x["글"])
                낸.setdefault("정:" + 정, v)
                _사유옛글["옛정:" + 정] = _사유옛글.get("옛정:" + 정) or 옛글
    if not 옛키로:
        # 고침 33회(판정 19회차 코웨이 3d66). 가정을 바꾼 동안 사라졌던 줄(`쉰줄`)이 같은 키로 돌아오면 그때 적은 사유 · 확인 값을 잇는다.
        # 키가 같을 때만 잇는다(옛키 · 칸 · 묶임 잇기에는 쓰지 않는다). 확인 값은 지금 가정과 다시 견준다
        칸자리, 묶자리 = set(_옛칸사유), set(_옛묶임사유)
        for x in ((장부 or {}).get("쉰줄") or []) if isinstance(장부, dict) else []:
            if isinstance(x, dict) and x.get("키") and x.get("사유") and x["키"] not in 낸:
                낸[x["키"]] = x["사유"]
                if x.get("확인") is not None:
                    _확인표.setdefault(x["키"], x["확인"])
                # 고침 34회(판정 20회차 오뚜기 98c176f69c). 사라졌던 줄이 다른 키로 돌아오면(186 을 47 로 바꿔 쉰줄, 45 로 바꿈) 같은 칸 · 같은 결정 칸의
                # 옛 사유로 잇는다(「가정 바뀜 뒤 옛 사유」 표지를 달고 연다). 옛 장부 `줄` 에 같은 자리 줄이 있으면 그쪽이 먼저다(후보가 둘이 되지 않게)
                칸줄 = x.get("번호") is not None and (x.get("종류") == "원천 물음" or (x.get("옛키") and not x.get("정규키있음")))
                if 칸줄 and (x.get("출처"), x.get("종류"), "%s" % x["번호"]) not in 칸자리:
                    _옛칸사유.setdefault((x.get("출처"), x.get("종류"), "%s" % x["번호"]), []).append((x["키"], x.get("옛키") or "", x["사유"], x.get("확인")))
                if not 칸줄 and x.get("묶임") and (x.get("출처"), x.get("종류"), x["묶임"]) not in 묶자리:
                    _옛묶임사유.setdefault((x.get("출처"), x.get("종류"), x["묶임"]), []).append((x["키"], x.get("옛키") or "", x["사유"], x.get("확인")))
    return 낸


def _쉰줄짓기(줄, 옛):
    """고침 33회(판정 19회차 코웨이 3d66). 옛 장부(`줄` 과 `쉰줄`)에서 사유를 단 줄 가운데 이번 줄에 키가 없는 줄. 돌아오면 `_사유표` 가 사유 · 확인을 잇는다."""
    지금 = {x.get("키") for x in 줄}
    쉰 = {}
    for y in list(((옛 or {}).get("쉰줄") or []) if isinstance(옛, dict) else []) + list(((옛 or {}).get("줄") or []) if isinstance(옛, dict) else []):
        if isinstance(y, dict) and y.get("키") and y.get("사유") and y["키"] not in 지금:
            쉰[y["키"]] = {"키": y["키"], "출처": y.get("출처"), "종류": y.get("종류"), "번호": y.get("번호"), "글": ("%s" % (y.get("글") or ""))[:240],
                          "사유": y["사유"], "확인": y.get("확인")}
            # 고침 34회. 다른 키로 돌아온 줄이 옛 사유를 찾을 자리(옛키 · 칸 줄 여부 · 결정 칸 이름). 옛 쉰줄에서 온 것은 그대로 잇는다
            if "묶임" in y or "정규키있음" in y:
                쉰[y["키"]].update({k: y.get(k) for k in ("옛키", "정규키있음", "묶임")})
            else:
                try:
                    묶 = _묶임이름(y)
                except Exception:                           # noqa: BLE001
                    묶 = None
                쉰[y["키"]].update({"옛키": y.get("옛키"), "정규키있음": "정규키" in y, "묶임": 묶})
    return list(쉰.values())


_확인표 = {}           # 고침 31회. _사유표 가 채운다: {사유를 찾은 키(사유찾기키 의 찾은 키 꼴): 그 사유와 함께 적은 확인 값}
_옛칸사유 = {}         # 판정 16회차 S16-3. _사유표 가 채운다: {(출처, 종류, 번호): [(옛 장부 키, 옛키, 사유, 확인)]}(원천 물음 칸 줄, 판정 17회차부터 칸에 묶인 줄 모두)
_옛묶임사유 = {}       # 고침 32회. _사유표 가 채운다: {(출처, 종류, 결정 칸 이름): [(옛 장부 키, 옛키, 사유, 확인)]}(번호 없는 결정 줄)
_옛칸사유키 = {}       # 판정 16회차 S16-3. 옛 장부에서 「가정 바뀜 뒤 옛 사유」 로 다시 연 줄의 키(사람이 새로 사유를 달 때까지 표지를 잇는다). 고침 32회: {키: 옛 사유가 온 옛 줄의 옛키}
_사유옛글 = {}         # 판정 11회차 H11-4. _사유표 가 채운다: {표 키: (사유를 단 옛 줄의 글, 다시 열림이었나)}


def _근약표지들(글, 설):
    """판정 11회차 H11-4. 글에 든 근거 약 표지(판단값 `넘긴몫사유.근약표지`) 집합."""
    return {w for w in (설.get("근약표지") or []) if isinstance(w, str) and w and w in ("%s" % 글)}


_공급닫음말 = "이 줄은 `--사유` 로 닫는다"


def _공급확인안내(줄, 설):
    """고침 34회(판정 20회차 한섬 120c3a9e36). 투자능력 공급자금융 원천 물음 줄은 13번 행 분류(`_확인대상`)에 묶여 `--확인` 으로만 닫히는데
    안내 글 끝은 「이 줄은 `--사유` 로 닫는다」 였다. 그 끝을 지금 분류의 `--사유 <키> "까닭" --확인 35=운전자본,37=이자부부채` 꼴로 바꾼다.
    키는 바꾸기 전 글로 세었다(사람이 단 사유가 이어진다). 지금 값을 못 세우면 그대로 둔다."""
    for x in 줄:
        g = "%s" % (x.get("글") or "")
        if not (x.get("출처") == "투자능력" and x.get("종류") == "원천 물음" and g.endswith(_공급닫음말)):
            continue
        try:
            t = _구조대상(설, x, "")
        except Exception:                                   # noqa: BLE001
            t = None
        if not (t and t.get("갈래") == "분류" and not t.get("막음")) or any(not v for _n, v, _w in t["행"]):
            continue
        x["글"] = g[:-len(_공급닫음말)] + ("다시 돌린다. 지금 분류(%s)를 그대로 두면 `--사유 %s \"까닭\" --확인%s` %s 닫는다(확인 값이 지금 가정 분류와 같아야 닫힌다)"
                                          % (" · ".join("13번 %s %s" % (n, v) for n, v, _w in t["행"]), x["키"], _확인붙임(_확인인자(t)), _으로끝(_확인인자(t))))


_확인값머리 = "[확인할 지금 값: "


def _반올림값표기(줄, 설):
    """고침 34회(판정 20회차 코웨이 c20f35f3b3). 숫자 줄 글에 지금 가정 값을 반올림한 수(「0.545」, 가정 0.5448)만 있으면 사람이 그 수로 확인해 거절된다.
    그런 줄 글 끝에 확인할 정확한 값(`--확인` 에 적는 글)을 덧붙인다. 확인 규칙(판단값 `넘긴몫확인값` 허용 오차)은 바꾸지 않는다."""
    허 = 확인값설정()
    for x in 줄:
        g = "%s" % (x.get("글") or "")
        if _확인값머리 in g or not re.search(r"\d\.\d", g):
            continue
        try:
            t = _구조대상(설, x, "")
        except Exception:                                   # noqa: BLE001
            t = None
        if not (t and t.get("갈래") == "숫자" and t.get("값")):
            continue
        반 = []
        for m in re.finditer(r"(?<![\d.])(-?\d+\.(\d+))(%?)(?![\d.])", g):
            a = float(m.group(1)) / (100.0 if m.group(3) else 1.0)
            자 = len(m.group(2)) + (2 if m.group(3) else 0)
            if any(not _같은수(a, v, 허) and abs(round(v, 자) - a) <= 1e-12 * max(1.0, abs(a)) for v in t["값"]):
                반.append(m.group(0))
        if 반:
            반 = list(dict.fromkeys(반))
            x["글"] = "%s %s`--확인%s`. 글의 %s%s 반올림한 수]" % (g, _확인값머리, _확인붙임(_확인인자(t)), " · ".join(반), _조사(반[-1], " 은", " 는"))


_금액단위 = (("trillion", 1e12), ("billion", 1e9), ("bn", 1e9), ("million", 1e6), ("mn", 1e6), ("thousand", 1e3),
          ("조", 1e12), ("억", 1e8), ("백만", 1e6), ("천", 1e3))
_금액꼴 = re.compile(r"(?<![\w.])\$?\s*(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*(trillion|billion|bn|million|mn|thousand|조|억|백만|천)(?![a-z])", re.I)


def _원문금액경보(글, x):
    """미국시험 12회 새 7(HD). 원천 물음 줄에 원문 값(`원문값` {값, 허용, 출처}, sec_원천)이 있으면 사유 글의 단위 붙은 금액(3.1 billion · 1,813 million ·
    1.1조 따위)을 그 값들과 견준다. 원문 값 가운데 큰 값의 0.1 ~ 10 배 안의 금액이 어느 원문 값과도 허용 폭(또는 적은 자릿수의 반올림 폭) 밖이면 까닭경보 글.
    단위 없는 수 · 연도는 보지 않는다. 닫음은 막지 않는다."""
    원 = x.get("원문값") if isinstance(x, dict) else None
    if not isinstance(원, dict):
        return None
    값들 = [float(v) for v in 원.get("값") or [] if isinstance(v, (int, float)) and not isinstance(v, bool) and v]
    if not 값들:
        return None
    허 = 원.get("허용") if isinstance(원.get("허용"), (int, float)) else 0.05
    큰 = max(abs(v) for v in 값들)
    틀 = []
    for m in _금액꼴.finditer("%s" % (글 or "")):
        수글, 단 = m.group(1), m.group(2).lower()
        배 = next(b for u, b in _금액단위 if u == 단)
        a = float(수글.replace(",", "")) * 배
        if not (0.1 * 큰 <= a <= 10 * 큰):
            continue
        눈 = (10 ** -len(수글.split(".")[1]) if "." in 수글 else 1) * 배 / 2
        if any(abs(a - abs(v)) <= max(허 * abs(v), 눈) for v in 값들):
            continue
        틀.append(m.group(0).strip())
    if not 틀:
        return None
    return ("사유의 금액 %s 이 이 물음의 원문 값(%s)과 맞지 않는다(상대 폭 %.0f%% · 판단값 sec_원천문턱.json 원천물음금액허용). 닫는 조건은 아니다. "
            "원문 금액을 다시 보고 사유를 고친다" % (" · ".join(dict.fromkeys(틀)), " · ".join(원.get("출처") or [format(int(v), ",") for v in 값들]), 허 * 100))


# ── 원천 물음 결정대조(2026-12-07 미국시험 13회 새 3, CAT). 원문 값을 실은 원천 물음(미배분 잔액 · 편입 후보) 사유의 「행 N 에 넣었다」 · 「어느 행에도
#    넣지 않았다(모델 밖)」 결정을 가정 13번 기준일 열과 견준다. 「Not put in any row … left out of the model」 이 22 에 같은 금액이 있는데도 받혔고,
#    금융채권을 모델 밖에 두고 금융 차입은 이자부부채에 남긴 길(−22.1%)도 경보 없이 받혔다. 판단값은 sec_원천문턱.json(원천물음행꼴 · 원천물음행밖꼴 ·
#    금융비대칭허용 · 금융비대칭몫). 행 · 분류를 정하지 않는다(어긋난 결정만 막고, 짝 어긋남은 까닭경보)


def _원천물음판단값():
    """sec_원천문턱.json 의 원천 물음 결정대조 판단값 {행꼴, 밖꼴, 허용, 비대칭몫, 멤버꼴}. 파일 · 칸이 없으면 꼴은 빈 목록(견주지 않는다)."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sec_원천문턱.json"), encoding="utf-8"))
    except Exception:                                       # noqa: BLE001
        d = {}

    def 값(k):
        v = (d.get(k) or {}).get("값") if isinstance(d.get(k), dict) else None
        return v if isinstance(v, list) else []

    def 꼴(k):
        낸 = []
        for t in 값(k):
            try:
                낸.append(re.compile(t))
            except (re.error, TypeError):
                continue
        return 낸

    def 수(k, 기본):
        v = 값(k)
        return float(v[0]) if v and isinstance(v[0], (int, float)) and not isinstance(v[0], bool) else 기본
    return {"행꼴": 꼴("원천물음행꼴"), "밖꼴": 꼴("원천물음행밖꼴"), "허용": 수("금융비대칭허용", 0.05), "비대칭몫": 수("금융비대칭몫", 0.3),
            "멤버꼴": 꼴("금융부문멤버꼴")}


def _원천물음행상태(가정, q, 조립):
    """원천 물음 줄에 싣는 가정 13번 기준일 열 상태: {"배율", "행": {번호: [값, 분류]}(값이 있는 재무상태표 행), "갈래"(sec_원천 금융채권 · 차입),
    "소계"(원천 물음이 선 소계 구획), "금융멤버"(물음 이름의 차원 멤버가 금융 꼴), "금융": {"이자부부채", "표면차입", "금융차입", "차입몫", "채권몫"}
    (원천_조립 금융부문이 있을 때. 차입몫 · 채권몫은 DCF적합성 금융비대칭과 같은 셈)}. 분류는 엔진이 읽는 갈래(소비처 · 원천근거 넷째 칸, 비면 고정 줄의 제 갈래).
    엔진을 못 읽으면 None."""
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        from 엔진.읽개 import 축내기, _기준일값                 # noqa: PLC0415
        축 = 축내기(가정)
    except Exception:                                       # noqa: BLE001
        return None

    def 갈래(r):
        L = noa.계정분류(가정, r)
        if L:
            return L
        for G, 지도 in noa.분류고정.items():
            if r in 지도:
                return G
        return "운전자본" if r in noa.구번고정 else ""
    행 = {}
    for k in (가정.get("원천") or {}):
        try:
            r = int(k)
        except (TypeError, ValueError):
            continue
        if not (7 <= r <= 59 or r in (110, 111)) or r in (16, 32, 33, 44, 54, 55, 56):
            continue
        try:
            v = _기준일값(가정, r, 축)
        except Exception:                                   # noqa: BLE001
            continue
        if isinstance(v, (int, float)) and not isinstance(v, bool) and v:
            행["%d" % r] = [float(v), 갈래(r)]
    낸 = {"배율": float((가정.get("메타") or {}).get("환산배율") or 1) or 1.0, "행": 행}
    if q.get("갈래"):
        낸["갈래"] = q["갈래"]
    if q.get("소계"):
        낸["소계"] = q["소계"]
    # 미국시험 14회 새 2. 물음 이름의 차원 멤버(「DebtCurrent[GmFinancial]」 의 [] 안)가 금융 꼴인가. 개념 이름(LongTermDebtAndFinanceLeases…)은 보지 않는다
    멤 = re.findall(r"\[([^\[\]]+)\]", "%s" % (q.get("이름") or ""))
    if 멤 and any(c.search(m) for m in 멤 for c in _원천물음판단값()["멤버꼴"]):
        낸["금융멤버"] = True
    금 = (조립 or {}).get("금융부문") if isinstance(조립, dict) else None
    if isinstance(금, dict) and isinstance(금.get("표면차입"), list):
        총 = {z.get("개념") for z in 금["표면차입"] if isinstance(z, dict) and not z.get("차원")}
        S = sum(float(z["값"]) for z in 금["표면차입"] if isinstance(z, dict) and isinstance(z.get("값"), (int, float))
                and (not z.get("차원") or z.get("개념") not in 총)) / 낸["배율"]
        금차 = sum(v for v in (금.get("차입") or {}).values() if isinstance(v, (int, float))) / 낸["배율"]
        낸["금융"] = {"이자부부채": sum(v for v, g in 행.values() if g.startswith("이자부부채")), "표면차입": S, "금융차입": 금차 or None}
        try:                                                # 미국시험 14회 새 3. 비대칭 양쪽(채권만 브리지 · 차입만 브리지)을 DCF적합성 과 같은 셈으로 싣는다
            import DCF적합성 as _적                          # noqa: PLC0415
            비 = _적._금융비대칭(가정, 금)
        except Exception:                                   # noqa: BLE001
            비 = None
        if isinstance(비, dict):
            낸["금융"]["차입몫"], 낸["금융"]["채권몫"] = 비.get("차입몫"), 비.get("채권몫")
    return 낸


def _행금액꼴(N):
    """「row N at 금액」 · 「row N: 금액」 · 「row N = 금액」 · 「row N, 금액」 과 「row N: <낱말 몇> 금액」 의 금액(첫 수) 꼴. 연도 · 문서 번호는 금액으로 읽지 않는다."""
    return re.compile(r"(?i)\brow\s+%s\b\s*(?:at|:|=|,)\s*(?:[A-Za-z][A-Za-z ,'\-]{0,40}?\s)?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{3,}(?:\.\d+)?)(?![\d\-/])" % N)


def _원천물음행대조(글, x):
    """반환: (닫지 않는 까닭 또는 None, 까닭경보 또는 None). 원문 값과 행 상태(`_원천물음행상태`)가 실린 원천 물음 줄만 본다.
      · 「행 N 에 넣었다」(원천물음행꼴): 13번 N 기준일 값이 원문 값보다 허용 폭 넘게 작으면 막는다. N 값이 원문 값과 다르고 원문 값과 같은 값이 다른 행에
        있으면 막는다(다른 행 이름). 「row N at · : 금액」 의 금액이 행 값 · 원문 값과 다르면 경보
      · 「어느 행에도 넣지 않았다 · 모델 밖」(원천물음행밖꼴): 원문 값과 같은 기준일 값을 가진 행이 있고 그 분류가 명시적 제외가 아니면 막는다.
        차입 갈래 줄은 그 값이 어느 행에도 없으면 막는다(금융 멤버 차입이고 금융채권도 브리지 밖인 짝이면 받는다). 그 밖의 부채 쪽 줄은 까닭경보
      · 금융채권 갈래 줄: 금융 차입이 이자부부채에 남았는데 채권이 브리지 밖이거나, 채권이 브리지 안인데 금융 차입이 이자부부채 밖이면 까닭경보
        (DCF적합성 금융비대칭과 같은 몫, 양쪽)"""
    원, 상 = (x or {}).get("원문값"), (x or {}).get("행상태")
    if not (isinstance(원, dict) and isinstance(상, dict) and 원.get("값")):
        return None, None
    설 = _원천물음판단값()
    if not (설["행꼴"] or 설["밖꼴"]):
        return None, None
    s = re.sub(r"\s+", " ", "%s" % (글 or ""))
    배 = 상.get("배율") or 1.0
    c = abs(float(원["값"][0])) / 배
    허 = 설["허용"]
    행 = 상.get("행") or {}
    경 = []
    본행 = []
    for p in 설["행꼴"]:
        for m in p.finditer(s):
            if m.group(1) and m.group(1) not in 본행:
                본행.append(m.group(1))

    def 같다(v):
        return abs(abs(v) - c) <= max(0.002 * c, 0.5)                  # 같은 금액은 반올림 폭으로만 본다
    for N in 본행:
        w = (행.get("%d" % int(N)) or [None])[0]
        if w is None or abs(w) < c * (1 - 허) - 0.5:
            return ("사유는 13번 %s 에 넣었다고 적었는데 그 행 기준일 값이 %s 로 이 줄 원문 값 %s 보다 작습니다(판단값 sec_원천문턱.json 원천물음행꼴 · 금융비대칭허용). "
                    "가정 13번 %s 에 값을 넣고 다시 돌리거나, 실제로 둔 자리를 사유에 적습니다"
                    % (N, "비어 있어 0" if w is None else format(w, ",.0f"), format(c, ",.0f"), N)), None
        # 미국시험 14회 새 3(CAT 「Moved to row 23 at 11,051」, 23 = 14,402 · 22 = 11,051). 이름한 행 값이 원문 값과 다르고 원문 값과 같은 행이 따로 있으면 다른 행이다
        딴 = [k for k, (v, _g) in 행.items() if k != "%d" % int(N) and 같다(v)]
        if not 같다(w) and 딴 and not any(("%d" % int(M)) in 딴 for M in 본행):
            return ("사유는 13번 %s 에 넣었다고 적었는데 그 행 기준일 값 %s 는 이 줄 원문 값 %s 와 다르고, 원문 값과 같은 값은 13번 %s 에 있습니다(판단값 sec_원천문턱.json "
                    "원천물음행꼴). 실제로 둔 행 번호를 사유에 적거나, 두 행에 나눠 넣었으면 행마다 금액을 적습니다"
                    % (N, format(w, ",.0f"), format(c, ",.0f"), " · ".join(딴))), None
        a = _행금액꼴(int(N)).search(s)
        if a:
            amt = float(a.group(1).replace(",", ""))
            if not any(abs(amt - v) <= max(허 * v, 0.5) for v in (abs(w), c)):
                경.append("사유의 「row %s %s」 금액이 13번 %s 기준일 값 %s · 원문 값 %s 과 맞지 않는다. 원문 금액을 다시 보고 사유를 고친다"
                         % (N, a.group(1), N, format(w, ",.0f"), format(c, ",.0f")))
    밖말 = [m.group(0) for p in 설["밖꼴"] for m in [p.search(s)] if m]
    부채쪽 = "부채" in "%s" % (상.get("소계") or "")
    if not 본행 and 밖말:
        # 「어느 행에도 넣지 않았다(not in any row)」 는 명시적 제외 행에 둔 것과도 어긋난다. 「모델 밖(left out of the model)」 은 명시적 제외 행이면 맞다
        행말 = any(re.search(r"(?i)\brows?\b|행", w) for w in 밖말)
        같 = [(k, v, g) for k, (v, g) in 행.items() if 같다(v) and (행말 or not g.startswith("명시적 제외"))]
        if 같:
            return ("사유는 어느 행에도 넣지 않았다(모델 밖)고 적었는데 13번 %s 기준일 값이 이 줄 원문 값 %s 와 같고 그 행이 모델 안에 있습니다(분류 %s)"
                    "(판단값 sec_원천문턱.json 원천물음행밖꼴). 그 행을 비우고 다시 돌리거나, 넣은 행과 분류를 사유에 적습니다(명시적 제외 행이면 「row N, explicit exclusion」 처럼)"
                    % (" · ".join("%s(%s)" % (k, format(v, ",.0f")) for k, v, _g in 같), format(c, ",.0f"),
                       " · ".join(dict.fromkeys(g or "기본" for _k, _v, g in 같)))), None
        # 미국시험 14회 새 2(GM Automotive 15,270 · DE 40,626). 차입 줄을 모델 밖에 두면 순차입에서 빠져 주주가치가 그만큼 커진다. 그 값이 어느 행에도 없으면 막는다.
        #   금융 멤버 차입이고 금융채권도 브리지 밖(DCF적합성 채권몫이 허용 폭 안)이면 짝으로 함께 뺀 길이라 받는다(평가 방식은 사람 몫)
        든 = any(같다(v) for v, _g in 행.values())
        금 = 상.get("금융") or {}
        짝 = 상.get("금융멤버") and isinstance(금.get("채권몫"), (int, float)) and 금["채권몫"] <= 허
        if 상.get("갈래") == "차입" and not 든 and not 짝:
            return ("사유는 이 차입 줄 %s 을 모델 밖에 두었다고 적었는데 그 값이 13번 어느 행에도 없습니다. 차입을 모델 밖에 두면 순차입에서 빠져 주주가치가 그만큼 커집니다"
                    "(판단값 sec_원천문턱.json 원천물음행밖꼴). 이자부부채 행(37 · 38 · 45 · 46)에 넣거나, 금융 자회사 차입이면 금융채권과 짝으로 명시적 제외 행에 넣고 "
                    "그 행을 사유에 적습니다(「row 52, explicit exclusion paired with finance receivables in row 30」 처럼). 이미 다른 행 금액에 들어 있으면 그 행과 금액을 적습니다"
                    % format(c, ",.0f")), None
        if 부채쪽 and 상.get("갈래") != "차입" and not 든:
            경.append("부채 쪽 줄(%s) %s 을 모델 밖에 두면 브리지에서 빠지지 않아 주주가치가 그만큼 커집니다. 부채성 차감 · 운전자본 행에 넣었는지, 빼도 되는 까닭"
                     "(다른 행 금액에 이미 듦 따위)과 그 출처를 적는다" % (상.get("소계"), format(c, ",.0f")))
    # 금융채권 갈래 줄: 그 금액이 브리지 안 행(명시적 제외가 아닌 행)에 없는데 금융 차입이 이자부부채에 남았으면 까닭경보(행 결정 · 모델 밖 결정 모두)
    금 = 상.get("금융") or {}
    안 = any(같다(v) and not g.startswith("명시적 제외") for v, g in 행.values())
    if 상.get("갈래") == "금융채권" and 금.get("표면차입") and not 안 and (본행 or 밖말):
        S, D, 이 = 금["표면차입"], 금.get("금융차입"), 금.get("이자부부채") or 0.0
        몫 = max(0.0, min(1.0, (이 - max(0.0, S - D)) / D)) if D else max(0.0, min(1.0, 이 / S))
        if 몫 >= 설["비대칭몫"]:
            경.append("금융채권이 브리지 밖(행 밖 · 명시적 제외)인데 이자부부채 %s 가 %s 의 %.0f%% 를 품습니다(금융 차입 · 금융채권 비대칭, DCF적합성 금융비대칭 · "
                     "판단값 sec_원천문턱.json 금융비대칭몫). 금융 차입도 짝으로 뺐는지 보고, 뺐으면 그 행과 금액을, 아니면 금융채권을 둔 자리를 적는다"
                     % (format(이, ",.0f"), ("부문 축 금융 차입 %s" % format(D, ",.0f")) if D else ("표면 차입 줄 합 %s" % format(S, ",.0f")), 몫 * 100))
    # 미국시험 14회 새 3(CAT 길 F 369.00 · GM E 267.04). 반대쪽: 금융채권은 브리지 안(비영업자산 따위)인데 금융 차입은 이자부부채 밖이면 까닭경보
    차몫, 채몫 = 금.get("차입몫"), 금.get("채권몫")
    if 상.get("갈래") == "금융채권" and 안 and 본행 and isinstance(차몫, (int, float)) and isinstance(채몫, (int, float)) and 채몫 - 차몫 >= 설["비대칭몫"]:
        경.append("금융채권은 브리지 안(13번 행 · 명시적 제외 아님)인데 금융 차입은 이자부부채에 %.0f%% 만 듭니다(금융채권 브리지 몫 %.0f%%, DCF적합성 금융비대칭 · "
                 "판단값 sec_원천문턱.json 금융비대칭몫). 채권만 주주가치에 더해집니다. 금융 차입도 이자부부채에 넣었는지 보고, 넣었으면 그 행과 금액을, 아니면 "
                 "금융채권을 짝으로 뺀 자리를 적는다" % (차몫 * 100, 채몫 * 100))
    return None, (" / ".join(경) if 경 else None)


def _급변행값(가정, q):
    """미국시험 16회 새 7(ABBV 34). 열간 급변 물음(sec_원천 `급변행`)의 13번 행 지금 값 {"행", "값": {열: 값}}. 물음이 아니거나 값이 없으면 None."""
    r = (q or {}).get("급변행")
    if r is None:
        r = (q or {}).get("상쇄행")                        # 열마다 넓은 태그 상쇄 물음(sec_원천)도 열 값 물음이다
    if not isinstance(r, int) or isinstance(r, bool):
        return None
    v = ((가정.get("원천") or {}).get("%d" % r)) if isinstance(가정.get("원천"), dict) else None
    값 = {c: float(w) for c, w in (v.items() if isinstance(v, dict) else ()) if isinstance(w, (int, float)) and not isinstance(w, bool)}
    return {"행": r, "값": 값} if 값 else None


_급변금액꼴 = re.compile(r"(?<![\d.\-/])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{3,}(?:\.\d+)?)(?![\d,\-/])")


def _급변값대조(글, x):
    """미국시험 16회 새 7(ABBV 34). 열간 급변 물음은 열마다 값을 확인해 적으라는 값 물음이다. 사유의 금액(쉼표 수 · 세 자리 넘는 수, 연도 · 문서 번호 뺌)
    가운데 13번 그 행의 지금 값(어느 실적 열이든, 반올림 폭)과 맞는 것이 없으면 닫지 않는 까닭을 낸다. 금액이 없어도 닫지 않는다.
    사유를 받은 뒤 행 값이 바뀌면 다음 판에서 같은 셈으로 다시 열린다. 해당 없으면 None."""
    급 = (x or {}).get("급변")
    if not (isinstance(급, dict) and isinstance(급.get("값"), dict) and 급["값"]):
        return None
    s = re.sub(r"\s+", " ", "%s" % (글 or ""))
    수 = []
    for m in _급변금액꼴.finditer(s):
        t = m.group(1)
        if "," not in t and re.fullmatch(r"(?:19|20)\d{2}", t):
            continue
        if re.search(r"(?i)(?:\brows?|\bnotes?|\bitem|행)\s*$", s[max(0, m.start() - 8): m.start()]):
            continue                                         # 행 번호 · 주석 번호는 금액이 아니다
        수.append((t, float(t.replace(",", ""))))
    값 = 급["값"]
    표 = " · ".join("%s %s" % (c, format(v, ",.0f")) for c, v in 값.items())
    if not 수:
        return ("이 줄은 열마다 값을 확인하는 물음입니다. 13번 %d 의 지금 값(%s) 가운데 확인한 열의 값을 출처와 함께 사유에 적습니다(예: 「%s per the balance sheet」). "
                "값 없이 까닭만 적은 사유로는 닫지 않습니다" % (급["행"], 표, "%s %s" % (list(값)[-1], format(list(값.values())[-1], ",.0f"))))
    if not any(abs(a - v) <= max(0.005 * abs(v), 1.0) for _t, a in 수 for v in 값.values()):
        return ("사유의 금액 %s 이 13번 %d 의 지금 값(%s)과 맞지 않습니다. 사유를 적은 뒤 행 값을 바꿨거나 다른 값을 적었습니다. 지금 값을 출처와 함께 적거나, "
                "사유의 값으로 13번 행을 고친 뒤 다시 돌립니다" % (" · ".join(dict.fromkeys(t for t, _a in 수)), 급["행"], 표))
    return None


def _원천물음결정글(글, x):
    """미국시험 14회 새 9(GM · CAT 「Added to row N」, DE README 「not put in any row」 단독). 원천 물음 줄의 영어 사유가 행 결정(원천물음행꼴)이나
    모델 밖 결정(원천물음행밖꼴)을 적었는데 영어 결정 말 꼴에 없어 거절되면, 그 결정 대목을 결정 말 꼴(placed in row N · left out of the model)로
    바꾼 글을 돌려준다(그 밖의 검사는 바꾼 글로 다시 받는다). 해당 없으면 None."""
    if not ((x or {}).get("종류") == "원천 물음" and (x or {}).get("행상태")):
        return None
    설 = _원천물음판단값()
    s = "%s" % (글 or "")
    바꿈 = s
    for p in 설["행꼴"]:
        바꿈 = p.sub(lambda m: (" placed in row %s " % m.group(1)) if m.group(1) else m.group(0), 바꿈)
    for p in 설["밖꼴"]:
        바꿈 = p.sub(" left out of the model ", 바꿈)
    return 바꿈 if 바꿈 != s else None


def _원천물음경보(글, x):
    """원천 물음 줄의 까닭경보: 원문 금액(`_원문금액경보`)과 행 결정대조(`_원천물음행대조`)."""
    경 = [g for g in (_원문금액경보(글, x), _원천물음행대조(글, x)[1]) if g]
    return " / ".join(경) if 경 else None


def 사유붙이기(줄, 사유표, 건너뛸키=None, 옛키표=None, 폴더=None):
    """줄마다 장부의 사유를 붙인다. 판단값 `넘긴몫사유.종류` 의 줄(다른 자 범위)은 사유가 내용 없으면(`사유빈약`) 닫지 않고
    `사유못닫음` {사유, 까닭} 에 남긴다(판정 8회차 S8-4. 「--사유 키 "다른 자"」 로 닫히던 틈).
    판정 12회차. 폴더(_raw)를 주면 사유 검사 재료(틀 낱말 · 항목 이름)를 그 회차에서 짓는다."""
    설 = 정렬설정()[1]
    _사유재료짓기(줄, 폴더, 설)
    _공급확인안내(줄, 설)                                  # 고침 34회(한섬 120c3a9e36). 공급자금융 줄 안내 글에 지금 분류의 `--확인` 을 보인다
    _반올림값표기(줄, 설)                                  # 고침 34회(코웨이 c20f35f3b3). 줄 글의 반올림한 값 곁에 확인할 정확한 값을 보인다
    지금키 = {x["키"] for x in 줄}
    # 판정 17회차 K17-2. 같은 (출처, 종류, 번호) 의 이번 줄 수. 형제 줄이 있으면 옛 칸 사유는 옛키가 같은 줄에만 보낸다
    칸형제 = collections.Counter((x.get("출처"), x.get("종류"), "%s" % x.get("번호")) for x in 줄)
    묶형제 = collections.Counter((x.get("출처"), x.get("종류"), _묶임이름(x)) for x in 줄 if x.get("번호") is None or x["키"] not in _칸키들)
    for x in 줄:
        if 건너뛸키 and 건너뛸키 in (x["키"], x.get("옛키")):
            continue
        v, 찾키 = 사유찾기키(사유표, x, 옛키표)
        옛칸 = bool(v) and 찾키 in _옛칸사유키
        확 = _확인표.get(찾키) if v else None             # 고침 31회. 그 사유와 함께 적은 확인 값
        출원 = (x.get("옛키") or "") if v else None       # 고침 32회. 옛 사유가 온 옛 줄의 옛키(표지를 이을 때 형제 줄로 옮겨 간 사유를 가린다)
        if 옛칸:
            출원 = _옛칸사유키.get(찾키)
            if x.get("번호") is not None and 칸형제.get((x.get("출처"), x.get("종류"), "%s" % x["번호"]), 0) > 1 and (출원 if 출원 is not None else "\0") != (x.get("옛키") or ""):
                # 고침 32회(코웨이 N5 · 352f 류). 판정 17회차에 형제 줄에서 옮겨 간 옛 사유 표지가 장부에 남아 이어지던 것. 형제 줄이 있으면
                # 옛키가 같은 줄에서 온 표지만 잇는다(K17-2 와 같은 규칙). 출처를 모르는 옛 장부 표지는 버린다(이 줄 몫이라는 근거가 없다)
                continue
        if not v:
            v, 확, 출원 = _옛칸사유찾기(x, 지금키, 칸형제)
            옛칸 = bool(v)
        if not v:
            v, 확, 출원 = _옛묶임사유찾기(x, 지금키, 묶형제)
            옛칸 = bool(v)
        if not v:
            continue
        x.pop("확인", None)
        # 판정 15회차. 내용 없음과 결정 · 가정 어긋남(판정 16회차 엔진 안 읽음 행). 고침 31회: 구조 줄은 확인 값을 다시 돌릴 때마다 가정과 견준다
        까 = _닫음까닭엔진(v, 설, x, 확, 장부=True)
        if 까 and x.get("상태") == "닫힘" and ("%s" % (x.get("닫힘까닭") or "")).startswith("소비처"):
            # 판정 16회차 S16-3. 소비처로 닫힌 줄에도 사람이 단 사유가 확인 꼴이 아니면 다시 연다(가정과 사유가 어긋난 채 닫히지 않게)
            x["소비처닫힘"] = x.get("닫힘까닭")
            x["상태"], x["닫힘까닭"] = "미결", None
        if 까 and not 옛칸 and 확 is not None and _확인어긋남(설, x, v, 확):
            # 고침 32회(대한유화 N18-4 · 오뚜기 E3). 키가 그대로여도 가정이 바뀌어 적은 확인 값이 지금 값과 어긋나면 옛 사유 표지를 단다
            옛칸 = True
        if 옛칸 and not 까 and x.get("종류") != "원천 물음" and not (확 is not None and _확인맞은구조줄(설, x, v)):
            # 판정 17회차 K17-3. 칸 값이 바뀌어 키가 바뀐 줄(가정 근거 칸 등)은 옛 사유가 내용이 있어도 그대로 닫지 않는다. 바뀐 값을 보고 다시 적는다.
            # 고침 32회(코웨이 N5). 확인 값을 적은 구조 줄은 확인 값이 지금 값과 같으면(가정을 바꿨다 되돌림) 분류 줄처럼 다시 닫는다
            까 = "가정 칸 값이 바뀐 뒤 옛 사유. 바뀐 값을 보고 이 줄에 `--사유` 를 다시 적는다"
        if 까 and 옛칸:
            # 판정 16회차 S16-3. 사유를 단 뒤 가정이 바뀌어 칸 키가 바뀐 줄. 옛 사유를 새 줄 글에 보이고 연다
            x["옛칸사유"] = True
            x["옛칸사유옛키"] = 출원 if isinstance(출원, str) else ""
            x["글"] = "%s [가정 바뀜 뒤 옛 사유: %s]" % (x.get("글") or "", re.sub(r"\s+", " ", "%s" % v).strip()[:120])
            if x.get("상태") == "닫힘":
                x["소비처닫힘"] = x.get("닫힘까닭")
                x["상태"], x["닫힘까닭"] = "미결", None
        # 판정 11회차 H11-4. 사유를 단 옛 줄에 없던 근거 약 표지가 이 줄 글에 새로 붙었으면 사유는 보이되 다시 연다.
        # 사람이 이 줄에 사유를 다시 달 때까지(`다시열림` 이 이어진다) 열어 둔다. 표지가 그대로면 닫힌 채 둔다
        옛글, 옛열림 = _사유옛글.get(찾키) or (None, False)
        새표지 = sorted(_근약표지들(x.get("글"), 설) - _근약표지들(옛글, 설)) if 옛글 is not None else []
        if not 까 and (새표지 or 옛열림):
            x.pop("사유", None)
            x["다시열림"] = " · ".join(새표지) if 새표지 else (옛열림 if isinstance(옛열림, str) else "근거 약 표지")
            x["사유못닫음"] = {"사유": v, "까닭": "다시 열림(근거 약 표지 새로 붙음: %s). 표지를 보고 이 줄에 `--사유` 를 다시 적는다" % x["다시열림"]}
            if 확 is not None:
                x["사유못닫음"]["확인"] = 확
            continue
        if 까:
            x.pop("사유", None)
            x["사유못닫음"] = {"사유": v, "까닭": 까}
            if 확 is not None:
                x["사유못닫음"]["확인"] = 확
            시 = _사이못닫음시각.get(찾키)                     # 미국 고침 16회(미국시험 16 새 3). 같은 사유의 거절 시각을 잇는다
            if 시 and 시[0] == v:
                x["사유못닫음"]["시각"] = 시[1]
        else:
            x["사유"] = v
            if 확 is not None:
                x["확인"] = 확
            경 = 확인닫음까닭(v, 설, x, 확)[1] if 확 is not None else None
            금경 = _원천물음경보(v, x)                     # 미국시험 12회 새 7 · 13회 새 3. 원천 물음 원문 값 · 행 결정과 사유
            if 금경:
                경 = ("%s / %s" % (경, 금경)) if 경 else 금경
            if 경:
                x["까닭경보"] = 경
            else:
                x.pop("까닭경보", None)


def _옛칸사유찾기(x, 지금키, 칸형제=None):
    """판정 16회차 S16-3. 키로 사유를 못 찾은 원천 물음 칸 줄이면, 옛 장부에서 같은 (출처, 종류, 번호) 이고 키가 다른(가정이 바뀌어 칸 키가 바뀐) 줄의 사유.
    옛키가 같은 옛 줄이 있으면 그 줄, 없으면 그런 옛 줄이 하나뿐일 때만. 옛 키가 이번 줄에 아직 있으면(키가 바뀐 줄이 아님) 잇지 않는다.
    판정 17회차 K17-2. 이번 줄에 같은 (출처, 종류, 번호) 형제가 있으면 옛키가 같은 옛 줄에만 잇는다(형제 줄로 사유가 옮겨 가지 않게)."""
    if x.get("번호") is None or x["키"] not in _칸키들:                # 판정 17회차 K17-3. 원천 물음 밖 칸 줄도 찾는다
        return None, None, None
    후 = [(k, 옛, v, 확) for k, 옛, v, 확 in _옛칸사유.get((x.get("출처"), x.get("종류"), "%s" % x["번호"])) or [] if k != x["키"] and k not in 지금키]
    같 = [(v, 확, 옛) for _k, 옛, v, 확 in 후 if 옛 and 옛 == x.get("옛키")]
    if 같:
        return 같[0]
    if 칸형제 is not None and 칸형제.get((x.get("출처"), x.get("종류"), "%s" % x["번호"]), 0) > 1:
        return None, None, None
    return (후[0][2], 후[0][3], 후[0][1]) if len(후) == 1 else (None, None, None)


def _묶임이름(x):
    """고침 32회. 번호 없는 결정 줄이 가리키는 결정 칸 이름(가정 값은 읽지 않는다): 숫자 칸(`_숫자키`, 시나리오 머리 포함) · 구조 칸(판단값
    `넘긴몫묶임.구조출처`) · 분류 출처 줄의 13번 행. 못 세우면 None."""
    try:
        k = _숫자키(x)
    except Exception:                                       # noqa: BLE001
        k = None
    if k and k[0] != "못세움":
        return "%s.%s|%s" % (k[0], k[1], k[2] or "")
    출 = "%s" % (x.get("출처") or "")
    묶 = 묶임설정()
    표 = 묶.get("구조출처") if isinstance(묶.get("구조출처"), dict) else {}
    경로 = next((v for kk, v in 표.items() if isinstance(kk, str) and kk and 출.startswith(kk) and isinstance(v, str)), None)
    if 경로:
        return "구조." + 경로
    결 = _결정묶임칸들(x)                                   # 고침 33회(W3). 구조 밖 결정 줄도 묶인 가정 칸으로 옛 사유를 잇는다
    if 결:
        return "결정." + ",".join(결)
    행 = ["%s" % t for t in x.get("뿌리") or [] if re.match(r"^13번 \d+$", "%s" % t)]
    if 행 and len(행) == len(x.get("뿌리") or []):
        return "분류." + ",".join(행)
    return None


def _옛묶임사유찾기(x, 지금키, 묶형제=None):
    """고침 32회. 키로 사유를 못 찾은 번호 없는 결정 줄이면, 옛 장부에서 같은 (출처, 종류, 결정 칸) 이고 키가 다른(이번 줄에 없는) 줄의 (사유, 확인).
    옛키가 같은 옛 줄이 있으면 그 줄, 없으면 그런 옛 줄이 하나뿐이고 이번 줄에 같은 결정 칸 형제가 없을 때만."""
    if x.get("번호") is not None and x["키"] in _칸키들:        # 고침 33회(오뚜기 E3). 번호 있는 글 묶인 줄도 찾는다. 칸 줄은 `_옛칸사유찾기`
        return None, None, None
    묶 = _묶임이름(x)
    if not 묶:
        return None, None, None
    후 = [(k, 옛, v, 확) for k, 옛, v, 확 in _옛묶임사유.get((x.get("출처"), x.get("종류"), 묶)) or [] if k != x["키"] and k not in 지금키]
    같 = [(v, 확, 옛) for _k, 옛, v, 확 in 후 if 옛 and 옛 == x.get("옛키")]
    if 같:
        return 같[0]
    if 묶형제 is not None and 묶형제.get((x.get("출처"), x.get("종류"), 묶), 0) > 1:
        return None, None, None
    return (후[0][2], 후[0][3], 후[0][1]) if len(후) == 1 else (None, None, None)


def _확인맞은구조줄(설, x, v):
    """고침 32회(코웨이 N5). 확인 값으로 닫는 구조 줄(분류 · 스위치 · 숫자 · 원가 대응 · 구조 칸, 못세움 밖)인가. 못세움 줄의 「그대로」 는 값을 견주지 않아 옛 사유를 다시 적게 둔다."""
    try:
        t = _구조대상(설, x, v)
        return bool(t) and t["갈래"] != "못세움"
    except Exception:                                       # noqa: BLE001
        return False


def _확인어긋남(설, x, v, 확):
    """고침 32회. 적은 확인 값이 이 줄의 지금 구조 값(분류 · 스위치 · 숫자 · 원가 대응 · 구조 칸)과 어긋나는가(가정이 바뀐 탓)."""
    try:
        t = _구조대상(설, x, v)
        if not t or t["갈래"] == "못세움":
            return False
        return bool((t["갈래"] == "분류" and _스위치어긋남(t, x)) or _확인견줌(확, t, x))
    except Exception:                                       # noqa: BLE001
        return False


def 장부짓기(줄, 낼, 가정경로, 옛):
    """사유를 붙이고 무게 · 묶음을 단 장부 사전(쓰지 않는다). 「먼저볼것」 과 요약 「묶음」 은 미결(사유 없음) 줄로 센다(판정 8회차 H8-2)."""
    설 = 정렬설정()[0]
    묶기(줄, os.path.dirname(os.path.abspath(낼)), 설, _읽기(가정경로) if 가정경로 else None)
    _안읽후보덧(줄)                                      # 판정 17회차. 묶기 뒤에 붙여 뿌리 · 무게를 바꾸지 않는다
    # 판정 12회차 H12-1. 옛 글 표는 이번에 읽는 장부로만 채운다. `--사유` 가 먼저 읽은 장부의 「다시 열림」 이
    # 남아 있으면 사람이 방금 다시 단 사유를 또 다시 열림으로 돌려 그 줄을 영영 닫지 못한다
    _사유옛글.clear()
    사유붙이기(줄, _사유표(옛), 옛키표=_사유표(옛, True), 폴더=os.path.dirname(os.path.abspath(낼)))       # 판정 9회차 K9-2. 무게를 단 뒤 사유를 잰다
    미결 = [x for x in 줄 if x["상태"] == "미결" and not x.get("사유")]
    차례 = 묶음차례(미결)
    엇 = 엇갈림표(줄)                                    # 고침 32회. 닫힌 줄이라도 까닭경보가 있으면 따로 보인다(먼저 볼 것 차례는 그대로)
    return {"판": "넘긴몫-1", "작성": datetime.datetime.now().isoformat(timespec="seconds"), "가정": os.path.basename(가정경로),
            "요약": {"전체": len(줄), "미결": len(미결), "사유로닫힘": sum(1 for x in 줄 if x["상태"] == "미결" and x.get("사유")),
                   "닫힘": sum(1 for x in 줄 if x["상태"] == "닫힘"), "묶음": len(차례),
                   "종류별미결": {k: sum(1 for x in 미결 if x["종류"] == k) for k in sorted({x["종류"] for x in 미결})},
                   "까닭경보": len(엇)},
            "먼저볼것": 먼저볼것(차례, 설), "엇갈림": 엇, "줄": _사유상태(줄), "쉰줄": _쉰줄짓기(줄, 옛)}


def _사유상태(줄):
    """판정 10회차 S10-6. `--사유` 로 닫은 줄의 JSON 상태를 「사유로 닫힘」 으로 적는다(요약 셈은 끝난 뒤. 다음 모으기는 새 줄로 다시 센다)."""
    for x in 줄:
        if x.get("상태") == "미결" and x.get("사유"):
            x["상태"] = "사유로 닫힘"
        elif x.get("상태") == "미결" and x.get("다시열림"):           # 판정 11회차 H11-4. 미결로 센다
            x["상태"] = "다시 열림(근거 약 표지 새로 붙음)"
    return 줄


def 미결상태(x):
    """장부 파일의 줄이 미결인가(「미결」 이고 사유 없음, 또는 판정 11회차 H11-4 「다시 열림(…)」)."""
    상 = "%s" % (x.get("상태") or "")
    return (상 == "미결" and not x.get("사유")) or 상.startswith("다시 열림")


def 장부쓰기(줄, 낼, 가정경로):
    옛 = _읽기(낼) if os.path.exists(낼) else None
    장부 = 장부짓기(줄, 낼, 가정경로, 옛)
    os.makedirs(os.path.dirname(os.path.abspath(낼)), exist_ok=True)
    io.open(낼, "w", encoding="utf-8").write(json.dumps(장부, ensure_ascii=False, indent=1))
    return 장부


def 미결수(가정, 가정경로, 원천폴더=None, 자체검사포함=True):
    """납품관문 · 8단계가 부른다 — (미결 수, 미결 줄 목록). 장부 파일의 사유를 읽어 닫는다(쓰지 않는다)."""
    줄 = 모으기(가정, 가정경로, 원천폴더, 자체검사포함)
    낼 = os.path.join(원천폴더 or os.path.join(os.path.dirname(os.path.abspath(가정경로)), "_raw"), 파일이름)
    옛 = _읽기(낼)
    묶기(줄, os.path.dirname(os.path.abspath(낼)), None, 가정)
    사유붙이기(줄, _사유표(옛), 옛키표=_사유표(옛, True), 폴더=os.path.dirname(os.path.abspath(낼)))
    미결 = [x for x in 줄 if x["상태"] == "미결" and not x.get("사유")]
    global 마지막까닭경보
    마지막까닭경보 = [x["키"] for x in 줄 if x.get("까닭경보") and x.get("사유")]      # 고침 32회. 납품관문이 경보 줄 수를 보인다(막지는 않는다)
    if not 자체검사포함:
        # 고침 33회(판정 19회차 W4). 관문은 자체검사 몫을 빼고 미결을 세지만 까닭경보는 출처와 상관없이 센다(미결 셈 · 막기는 그대로)
        try:
            온 = 모으기(가정, 가정경로, 원천폴더, True)
            묶기(온, os.path.dirname(os.path.abspath(낼)), None, 가정)
            사유붙이기(온, _사유표(옛), 옛키표=_사유표(옛, True), 폴더=os.path.dirname(os.path.abspath(낼)))
            마지막까닭경보 = list(dict.fromkeys(마지막까닭경보 + [x["키"] for x in 온 if x.get("까닭경보") and x.get("사유")]))
        except Exception:                               # noqa: BLE001
            pass
    return len(미결), 미결


# ── 무게와 묶음(판정 8회차 H8-2 · J8-2 · O8-5 · K8-4 · S8-3). 줄을 지우거나 키를 바꾸지 않는다. 줄마다 `무게` · `층` · `묶음` 을 달고
#    사람이 읽는 글(로그)만 묶음 머리 아래 무게 순으로 보인다. 판단값은 자체검사문턱.json `넘긴몫정렬`.
def _뿌리글(t):
    머, n = t.split(":", 1)
    if 머 == "손":                                        # 가정 번호로 잇지 못한 손잡이 대상(영구이익률가감 따위). 이름으로 적는다
        return "손잡이 %s" % _손이름.get(t, n)
    if 머 == "값쌍":                                      # 판정 10회차 J10-2. 시나리오만 다른 같은 값 쌍(「⑱ 마진 2.95%」)
        return n
    if 머.startswith("검증"):                             # 판정 10회차 O9-4. 검증 갈래의 항목 번호(「검증 V1 N6」)
        return "%s%s" % (머, n)
    return ("A-%03d" % int(n)) if 머 == "A" else "%s %s" % (머, n)


_손이름 = {}
_옛설 = {}            # 판정 12회차. 묶기가 채우는 판단값 `넘긴몫옛주의`
_행만줄 = set()       # 판정 12회차. 원천 주의 행만으로 뿌리를 단 ㉟ 줄의 키(행끼리 잇지 않는다)
_모순글 = {}          # 판정 10회차 J10-2. 묶기가 채우는 모순 장부 {ID: 충돌 글}
_있는번 = None        # 묶기가 채우는 그 회차 가정 번호 집합


def _뿌리차례(t):
    머, n = t.split(":", 1)
    return ({"A": 0, "13번": 1}.get(머, 2), int(n) if n.isdigit() else 0, n)


def _수(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _이름다듬기(nm):
    """손잡이 · 거친 바퀴 줄 이름에서 「A-nnn 」 머리와 끝 괄호 덧붙임을 뗀다(글에서 찾을 이름)."""
    nm = "%s" % (nm or "")
    for _ in range(2):
        nm = re.sub(r"\s*\([^()]*\)\s*$", "", nm)
    return re.sub(r"^A-\d+\s*", "", nm).strip()


def _약한줄(h, 뺀=True):
    """판정 9회차 J9-1 · K9-3. 근거 약(범위약 · 약표지) · 다른 자(까닭에 「기저」) 표지가 있는 손잡이 · 거친 바퀴 줄인가. 결합에 든 손잡이는 묻지 않는다."""
    if not 뺀:
        return False
    까 = "%s %s" % (h.get("까닭") or "", h.get("순위밖까닭") or "")
    return bool(h.get("범위약") or h.get("약표지") or "기저" in 까)


def _손잡이무게(폴더, 가정=None, 설=None):
    """가정 번호(뿌리 "A:n")마다 (무게, 까닭). ① 결합 `손잡이`(가산 · 시나리오 아님)의 최대변화 ② 결합 `뺀손잡이` 가운데 하 · 상이 있는 것
    ③ 거친 바퀴 표의 `엔진자범위.최대변화`(엔진 자로 다시 잰 단독 변화) ④ 순위 밖이 아닌 거친 바퀴 표 줄의 최대변화(단독 주당 변화).
    앞의 것이 있으면 뒤의 것은 쓰지 않는다(결합은 엔진 자 범위로 잰다. 순위 밖 줄의 거친 변화는 다른 자 범위로 잰 값일 수 있다).
    판정 9회차 J9-1 · K9-3. ② · ④ 가운데 근거 약 · 다른 자 표지가 있는 것은 무게로 쓰지 않고 `약` 에 둔다(그 뿌리 줄은 사람 몫 바닥).
    K9-1 · S9-1. 대상이 가정 번호가 아닌 손잡이(매출성장 따위)는 판단값 `넘긴몫정렬.손잡이대상` 으로 가정 번호에 잇는다. 못 이으면 뿌리 "손:<대상>".
    이름 별칭에 거친 바퀴 줄 이름과 판단값 별칭도 싣는다.
    판정 10회차. 거친 바퀴의 순위 내림 까닭이 판단값 `무게제외순위내림` 낱말을 품으면(범위의 기저 모름, S10-1) 무게로 쓰지 않고 차례 재료로도 쓰지 않는다.
    자체검사 ㊴ 무게 표가 엔진 자 실적으로 다시 잰 최대 변화(H10-5)는 ③ 과 같이 무게로 쓴다. 결합이 그 손잡이를 뺀 까닭(J10-3)을 약 까닭에 싣는다.
    결합 손잡이(든 것 · 뺀 것)의 범위 근거 약 표지(`범위약` · `약표지` · 머리 `근거약`)는 `근약` 에 둔다(H10-1).
    돌려주는 것: 무 · 이름 별칭 [(이름, [뿌리])] · 결합 약표지가 잇는 뿌리 쌍 [(A 뿌리, 13번 뿌리)] · 약 {뿌리: (변화, 이름, 까닭, 차례값)} · 근약 {뿌리: 까닭}."""
    설 = 설 if 설 is not None else 정렬설정()[0]
    표 = 설.get("손잡이대상") if isinstance(설.get("손잡이대상"), dict) else {}
    있는번 = set(((가정 or {}).get("가정") or {}).keys()) if isinstance((가정 or {}).get("가정"), dict) else None
    제외낱말 = [w for w in (설.get("무게제외순위내림") or []) if isinstance(w, str) and w]
    무, 이름, 쌍, 약, 근약 = {}, [], [], {}, {}
    _손이름.clear()

    def 대상들(h):
        낸 = []
        for y in h.get("대상") or []:
            y = ("%s" % y).replace("A-", "").strip()
            if y.isdigit():
                낸.append("A:%d" % int(y))
                continue
            d = 표.get(y) if isinstance(표.get(y), dict) else {}
            번들 = [("%s" % n) for n in (d.get("번호") or []) if 있는번 is None or ("%s" % n) in 있는번]
            if 번들:
                낸.extend("A:%d" % int(n) for n in 번들)
            elif y and not y.startswith("WACC"):
                낸.append("손:%s" % y)
                _손이름.setdefault("손:%s" % y, _이름다듬기(h.get("이름")) or y)
        for t in 낸[1:]:
            쌍.append((낸[0], t))                         # 한 손잡이의 대상끼리는 한 뿌리
        return 낸

    def 이름더(nm, 대):
        nm = _이름다듬기(nm)
        if 대 and nm and (nm, 대) not in 이름:
            이름.append((nm, 대))
    결 = _읽기(os.path.join(폴더, "결합민감도.json"))
    결 = 결 if isinstance(결, dict) else {}
    뺀까닭 = {}                                             # 판정 10회차 J10-3. 결합이 뺀 손잡이의 까닭(이름으로 찾는다)
    for h in 결.get("뺀손잡이") or []:
        if isinstance(h, dict) and h.get("까닭"):
            뺀까닭.setdefault(_이름다듬기(h.get("이름")), "%s" % h["까닭"])
    for 곳, 말 in (("손잡이", "결합 최대변화"), ("뺀손잡이", "결합 뺀 손잡이 최대변화")):
        for h in 결.get(곳) or []:
            if not isinstance(h, dict):
                continue
            대 = 대상들(h)
            이름더(h.get("이름"), 대)
            if h.get("범위약") or h.get("약표지"):
                for t in 대:
                    근약.setdefault(t, ("%s" % (h.get("범위약") or "범위 근거 약")).replace("범위 근거 약. ", "", 1))
            if 곳 == "손잡이" and (h.get("시나리오") or h.get("방식") != "가산"):
                continue
            if 곳 == "뺀손잡이" and not (_수(h.get("하")) and _수(h.get("상"))):
                continue
            for t in 대:
                if not _수(h.get("최대변화")) or t in 무:
                    continue
                if _약한줄(h, 곳 == "뺀손잡이") or t.startswith("손:"):
                    약.setdefault(t, (abs(h["최대변화"]), _이름다듬기(h.get("이름")) or _뿌리글(t), h.get("까닭"), abs(h["최대변화"])))
                else:
                    무[t] = (abs(h["최대변화"]), "%s %s" % (말, _뿌리글(t)))
            for 표지 in h.get("약표지") or []:
                for z in (표지.get("줄") or []) if isinstance(표지, dict) else []:
                    zz = ("%s" % (z.get("줄") if isinstance(z, dict) else z)).strip()
                    if zz.isdigit():
                        쌍.extend((t, "13번:%d" % int(zz)) for t in 대)
    for h in 결.get("근거약") or []:
        if isinstance(h, dict):
            for t in 대상들({"대상": h.get("대상"), "이름": h.get("이름")}):
                근약.setdefault(t, ("%s" % (h.get("까닭") or "범위 근거 약")).replace("범위 근거 약. ", "", 1))
    # 판정 10회차 H10-5. 자체검사 ㊴ 무게 표의 엔진 자 범위 최대 변화(가정 번호 머리 줄만)
    for 이, _lo, _hi, w in _검사재료.get("엔진자") or []:
        m = re.match(r"^A-0*(\d+)$", 이)
        if m and "A:%d" % int(m.group(1)) not in 무:
            무["A:%d" % int(m.group(1))] = (abs(w), "㊴ 엔진 자 범위 단독 변화 A-%03d" % int(m.group(1)))
    바 = _읽기(os.path.join(폴더, "거친바퀴.json"))
    바퀴제외 = set()
    for r in ((바 or {}).get("표") or []) if isinstance(바, dict) else []:
        if not isinstance(r, dict):
            continue
        엔 = r.get("엔진자범위") if isinstance(r.get("엔진자범위"), dict) else {}
        대 = 대상들(r)
        이름더(r.get("이름"), 대)
        if r.get("범위약") or r.get("약표지"):
            for t in 대:
                근약.setdefault(t, ("%s" % (r.get("범위약") or "범위 근거 약")).replace("범위 근거 약. ", "", 1))
        내림 = " ".join("%s" % z for z in (r.get("순위내림") or [])) if isinstance(r.get("순위내림"), list) else "%s" % (r.get("순위내림") or "")
        제외 = bool(제외낱말) and any(w in 내림 for w in 제외낱말)
        for t in 대:
            if t in 무:
                continue
            if _수(엔.get("최대변화")):
                무[t] = (abs(엔["최대변화"]), "거친 바퀴 엔진 자 범위 단독 변화 %s" % _뿌리글(t))
            elif _수(r.get("최대변화")) and 제외:
                # 판정 11회차 S11-4. 거친 바퀴가 기저 모름으로 내린 줄은 결합의 「손잡이 없음」 보다 이 까닭이 먼저(결합이 먼저 넣었어도 덮는다)
                약[t] = (abs(r["최대변화"]), (약.get(t) or (0, None))[1] or _이름다듬기(r.get("이름")) or _뿌리글(t), "순위 내림: %s" % 내림.strip()[:60], 0.0)
                바퀴제외.add(t)
            elif _수(r.get("최대변화")) and (r.get("순위밖") or _약한줄(r) or t.startswith("손:")):
                약.setdefault(t, (abs(r["최대변화"]), _이름다듬기(r.get("이름")) or _뿌리글(t), r.get("순위밖까닭") or r.get("까닭") or r.get("축아님"),
                                  abs(r["최대변화"])))
            elif _수(r.get("최대변화")):
                무[t] = (abs(r["최대변화"]), "거친 바퀴 단독 변화 %s" % _뿌리글(t))
    for y, d in 표.items():                                   # 판단값 별칭(글에 손잡이 이름 대신 적히는 말)
        if not isinstance(d, dict):
            continue
        대 = 대상들({"대상": [y], "이름": (d.get("별칭") or [y])[0]})
        if any(t in 무 or t in 약 for t in 대):
            for 별 in d.get("별칭") or []:
                if isinstance(별, str) and 별 and (별, 대) not in 이름:
                    이름.append((별, 대))
    for t in list(약):
        if t in 무:
            약.pop(t)
        elif t not in 바퀴제외 and 뺀까닭.get(약[t][1]):                           # 결합이 뺀 까닭을 그대로(「축 아님: … 결과다」 따위)
            약[t] = (약[t][0], 약[t][1], 뺀까닭[약[t][1]], 약[t][3])
    return 무, 이름, 쌍, 약, 근약


def _줄뿌리(x, 설, 이름표):
    """줄 하나의 뿌리(가정 번호 "A:n" · 13번 줄 "13번:n" · "WACC:n"). 돌려주는 것은 (번호 뿌리, 이름 뿌리). 번호 뿌리는 줄의 번호 칸이 먼저, 그다음 글에서 나온 차례
    (판단값 `뿌리꼴`). 이름 뿌리는 결합 손잡이 이름이 글에 든 것(번호 뿌리끼리만 묶음을 잇고, 이름 뿌리는 번호 뿌리가 없는 줄을 붙이는 데만 쓴다)."""
    낸 = []
    번 = "%s" % (x.get("번호") or "")
    출 = "%s" % (x.get("출처") or "")
    if 번.isdigit():
        머 = {"동인 진단": "A", "가정 근거": "A", "원천 조립": "13번", "동인원천": "13번", "가정 원천근거": "13번", "가정 WACC근거": "WACC"}.get(출)
        if 머:
            낸.append("%s:%d" % (머, int(번)))
    글 = "%s" % (x.get("글") or "")
    if x.get("종류") == "보존본":
        # 판정 12회차 O12-1 · 13회차 O13-1. 옮길 칸 요약(단계 다음)과 하위 경로(「원천근거.77」, 글 끝)를 가정 번호로 읽지 않는다
        글 = re.sub(r"^(\s*\S+ 단계: )(?:옮길 칸 |회차실행이 보존본과 새 판을).*?(?=`--다시`)", r"\1", 글).split(". 옮길 칸 ")[0]
    # 판정 10회차 D10-3 · O10-1. 회차실행 새 판 신호가 적은 들어갈 자리(`자리`, 「A-214」 · 「13번 21」)가 먼저
    for z in x.get("자리") or []:
        m = re.match(r"^(A|13번|편입)[- ]0*(\d+)$", "%s" % z)
        if m and "%s:%d" % (m.group(1), int(m.group(2))) not in 낸:
            낸.append("%s:%d" % (m.group(1), int(m.group(2))))
    # 판정 10회차 J10-1. 판단값 `출처뿌리`: 글에 번호가 없는 출처(매출 정의 물음)를 손잡이대상의 가정 번호(그 회차 가정에 있는 첫 번호)에 잇는다
    대 = (설.get("출처뿌리") or {}).get(출) if isinstance(설.get("출처뿌리"), dict) else None
    if 대:
        d = (설.get("손잡이대상") or {}).get(대) if isinstance(설.get("손잡이대상"), dict) else None
        번들 = [("%s" % n) for n in ((d or {}).get("번호") or []) if _있는번 is None or ("%s" % n) in _있는번]
        if 번들 and "A:%d" % int(번들[0]) not in 낸:
            낸.append("A:%d" % int(번들[0]))
    # 판정 10회차 J10-2. 모순 장부 ID 만 적은 줄(「옛 원천 주의 2건(M-06-…)」)은 그 항목 글에서 편입 뿌리를 읽는다
    덧글 = " ".join(_모순글.get(i, "") for i in re.findall(r"M-\d+-[0-9a-f]{6}", 글) if i not in 글[:20])
    자리 = []
    for 머, 꼴들 in (설.get("뿌리꼴") or {}).items():
        for 꼴 in 꼴들 or []:
            try:
                for m in re.finditer(꼴, 글):
                    자리.append((m.start(), "%s:%d" % (머, int(m.group(1)))))
                if 머 == "편입" and 덧글:
                    for m in re.finditer(꼴, 덧글):
                        자리.append((len(글) + m.start(), "%s:%d" % (머, int(m.group(1)))))
            except (re.error, IndexError, ValueError):
                continue
    # 판정 10회차 O9-4 · J10-2. 검증 갈래 줄은 글 머리의 항목 번호(「N6.」 · 「N6 의 등급」)로, 자체검사 줄은 시나리오만 다른 같은 값 쌍으로 묶는다
    if 출.startswith("검증 V"):
        for 꼴 in 설.get("검증번호꼴") or []:
            try:
                m = re.search(꼴, 글[:40])
            except re.error:
                m = None
            if m:
                자리.append((m.start(), "검증 %s %s:%s" % (출.split()[-1], m.group(1), m.group(2))))
                break
        for 꼴 in 설.get("검증같은꼴") or []:              # 판정 11회차 O11-3. 「N1 과 같은 결함」 은 N1 항목과 한 뿌리
            try:
                for m in re.finditer(꼴, 글):
                    자리.append((len(글) + m.start(), "검증 %s %s:%s" % (출.split()[-1], m.group(1), m.group(2))))
            except (re.error, IndexError):
                continue
    if 출.startswith("자체검사"):
        for 꼴 in 설.get("값쌍꼴") or []:
            try:
                m = re.search(꼴, 글)
            except re.error:
                m = None
            if m:
                자리.append((m.start(), "값쌍:%s %s %s" % (출.replace("자체검사 ", "").split(" ")[0], m.group(1), m.group(2))))
                break
    for _i, t in sorted(자리, key=lambda z: z[0]):
        if t not in 낸:
            낸.append(t)
    # 판정 12회차 H12-3 · J11-1. 「옛 원천 주의」 줄은 그 주의 전문에서, 뿌리가 없는 원천 주의 ㉟ 줄은 제 글에서 13번 행(판단값 `넘긴몫옛주의.행꼴`)을 읽는다
    if 출.startswith("자체검사") and _옛설.get("행꼴"):
        id꼴 = "%s" % (_옛설.get("주의ID꼴") or r"M-\d+-[0-9a-f]+")
        try:
            ids = re.findall(id꼴, 글)
        except re.error:
            ids = []
        if "옛 원천 주의" in 글 or (ids and not 낸):
            if "옛 원천 주의" not in 글:
                _행만줄.add(x.get("키"))                     # 뿌리 없던 ㉟ 줄은 첫 행 묶음에 서기만 하고 행끼리 잇지 않는다
            본 = 글 + " " + " ".join(_모순글.get(i, "") for i in ids)
            for n in 옛주의행(본, _옛설):
                if "13번:%d" % n not in 낸:
                    낸.append("13번:%d" % n)
    최소 = 설.get("이름최소글자") if isinstance(설.get("이름최소글자"), int) else 4
    이름자리 = sorted(((글.find(nm), t) for nm, 대 in 이름표 if len(nm) >= 최소 and nm in 글 for t in 대), key=lambda z: z[0])
    이름 = []
    for _i, t in 이름자리:
        if t not in 낸 and t not in 이름:
            이름.append(t)
    return 낸, 이름


def _값글무게(글, 설, 이름표=()):
    """경보 글에 적힌 값 영향(주당 · 주주가치 변화 %, 판단값 `값글꼴`)의 가장 큰 절대값과 그 조각, 그 값 바로 앞에 적힌 손잡이 이름의 뿌리.
    판정 9회차 K9-1. 조각은 열린 괄호에서 끝나지 않게 자른다(「-30.9%(분산」 이 분산 몫처럼 읽혔다). 뿌리는 묶음을 무게를 준 손잡이에 둔다(O9-2)."""
    큰, 조각, 뿌리 = 0.0, None, None
    최소 = 설.get("이름최소글자") if isinstance(설.get("이름최소글자"), int) else 4
    for 꼴 in 설.get("값글꼴") or []:
        try:
            ms = list(re.finditer(꼴, 글))
        except re.error:
            continue
        for m in ms:
            for gi, g in enumerate(m.groups(), 1):
                try:
                    v = abs(float(("%s" % g).replace("−", "-").replace("+", ""))) / 100.0
                except (TypeError, ValueError):
                    continue
                if v > 큰:
                    조 = re.sub(r"^.*?\):\s*", "", m.group(0))[-60:]
                    if 조.count("(") > 조.count(")"):
                        조 = 조[:조.rfind("(")].rstrip()
                    창 = 글[max(0, m.start() - 120):m.start(gi)]
                    후 = sorted(((창.rfind(nm), len(nm), 대) for nm, 대 in 이름표 if len(nm) >= 최소 and nm in 창), key=lambda z: (z[0], z[1]))
                    큰, 조각, 뿌리 = v, 조, (후[-1][2][0] if 후 else None)
    return 큰, 조각, 뿌리


def _사람값재료(폴더, 가정, 설):
    """판정 9회차 O9-3. 사람 몫 줄의 값 영향을 셀 재료: 원천 조립 물음(번호별) · 투자능력 공급자금융 약정 · 기준 주주가치(원). 판단값 `금액단위배`."""
    배 = 설.get("금액단위배") if isinstance(설.get("금액단위배"), dict) else {}
    재 = {"물음": {}, "약정원": None, "주주가치원": None, "자동몫": None}
    for 곳 in (os.path.join(폴더, "원천_조립.json"), os.path.join(폴더, "도구원본", "원천_조립.json")):
        조 = _읽기(곳)
        if isinstance(조, dict) and isinstance(조.get("물음"), list):
            재["물음"] = {"%s" % q["번호"]: q for q in 조["물음"] if isinstance(q, dict) and q.get("번호") is not None}
            재["물음들"] = {}                               # 판정 13회차 K13-2. 한 행에 물음이 둘 이상이면 줄 글로 제 물음을 고른다
            for q in 조["물음"]:
                if isinstance(q, dict) and q.get("번호") is not None:
                    재["물음들"].setdefault("%s" % q["번호"], []).append(q)
            재["자동몫"] = _자동몫읽기(조)
            재["보정"] = _보정행(조)                       # 판정 15회차 N4
            break
    엔 = _읽기(os.path.join(폴더, "엔진_결과.json"))
    주 = ((엔 or {}).get("기준") or {}).get("주주가치") if isinstance(엔, dict) else None
    단 = (((가정 or {}).get("메타") or {}).get("금액단위") or "") if isinstance(가정, dict) else ""
    if _수(주) and _수(배.get(단)) and 주 > 0:
        재["주주가치원"] = 주 * 배[단]
    능 = _읽기(os.path.join(폴더, "투자능력.json"))
    공 = 능.get("공급자금융") if isinstance(능, dict) and isinstance(능.get("공급자금융"), dict) else None
    약정 = [y for y in ((공 or {}).get("약정") or []) if isinstance(y, dict)]
    if 약정 and all(_수(y.get("금액")) and _수(배.get(y.get("단위") or "")) for y in 약정):
        재["약정원"] = sum(abs(y["금액"]) * 배[y["단위"]] for y in 약정)
    # 판정 12회차 D12-1 · J12-2 · S12-2. 기본 분류가 있는 원천 물음의 차례 감쇠와 스위치가 거는 기본(판단값 `기본있음감쇠` · `스위치기본꼴`)
    감 = 설.get("기본있음감쇠")
    감 = 감.get("값") if isinstance(감, dict) else 감
    재["감쇠"] = float(감) if _수(감) and 0 <= 감 <= 1 else None
    재["스위치꼴"] = [w for w in (설.get("스위치기본꼴") or []) if isinstance(w, str) and w]
    재["스위치"] = ((가정 or {}).get("스위치") or {}) if isinstance((가정 or {}).get("스위치"), dict) else {}
    # 판정 13회차 S13-1. 구획 자동 배치 물음의 크기는 자동 배치 몫으로 잰다(판단값 `자동몫`)
    자 = 설.get("자동몫") if isinstance(설.get("자동몫"), dict) else {}
    자 = 자.get("값") if isinstance(자.get("값"), dict) else 자
    재["자동꼴"] = [w for w in (자.get("물음꼴") or []) if isinstance(w, str) and w]
    # 판정 13회차 D13-2 · J13-1. 스위치에 걸린 줄의 차례값과 어림 여부(판단값 `스위치줄`)
    s = 설.get("스위치줄") if isinstance(설.get("스위치줄"), dict) else {}
    재["스위치줄설"] = s.get("값") if isinstance(s.get("값"), dict) else s
    재["근거식"] = _근거식행읽기(가정, 설)                 # 판정 13회차 J13-2
    # 판정 13회차 K13-2. 행 일부 몫을 묻는 물음(물음 글이 그 몫 금액을 적는다)의 크기는 그 몫으로 잰다(판단값 `몫물음`)
    몫 = 설.get("몫물음") if isinstance(설.get("몫물음"), dict) else {}
    몫 = 몫.get("값") if isinstance(몫.get("값"), dict) else 몫
    재["몫꼴"] = [w for w in (몫.get("꼴") or []) if isinstance(w, str) and w]
    # 판정 15회차. 1% 아래 크기의 소수 자리(판단값 `작은크기자리`), 공급자금융 행째 크기를 잴 후보 행(판단값 `공급자금융행`)
    작 = 설.get("작은크기자리") if isinstance(설.get("작은크기자리"), dict) else {}
    _크기자리["문턱"] = float(작["문턱"]) if _수(작.get("문턱")) else None
    _크기자리["자리"] = int(작["자리"]) if isinstance(작.get("자리"), int) and not isinstance(작.get("자리"), bool) else 1
    재["공급행"] = ["%s" % n for n in (설.get("공급자금융행") or []) if isinstance(n, (str, int)) and not isinstance(n, bool)]
    for 곳 in (os.path.join(폴더, "원천_조립.json"), os.path.join(폴더, "도구원본", "원천_조립.json")):
        조 = _읽기(곳)
        if isinstance(조, dict) and isinstance(조.get("원천"), dict):
            재["원천"] = 조["원천"]
            break
    재["소비처"] = ((가정 or {}).get("소비처") or {}) if isinstance((가정 or {}).get("소비처"), dict) else {}
    재["안읽"] = _엔진안읽는칸(None, 가정)                # 판정 16회차 O16-1. 엔진이 소비처를 읽지 않는 행
    # 고침 34회(판정 20회차 한섬 120c). 공급자금융 후보 행의 지금 분류 칸 말. 엔진 · 붓기와 같은 길(`_칸분류글`)로 읽는다(소비처가 없으면 원천근거 넷째 칸)
    재["칸지금"] = {}
    for n in 재["공급행"]:
        try:
            c = _칸분류글(가정 or {}, n)
            설까 = _분류칸줄설까(c)
        except Exception:                                   # noqa: BLE001
            continue
        if 설까 == "빈칸":
            재["칸지금"][n] = "%s. 워크북 13번에는 %s 「%s」%s 보임, 줄 분류칸글:%s" % (_원값말(c, 번호=False), c["워크북칸글"], _값보기(c["워크북"]), _조사(_값보기(c["워크북"]), "이", "가"), n)
        elif c["글"] and c["출처"] == "소비처" and not 설까:
            재["칸지금"][n] = "지금 소비처 「%s」" % _분류칸정리(c["글"])[:30]
        elif c["글"]:
            재["칸지금"][n] = "지금 분류 칸 「%s」(%s)%s" % (_분류칸정리(c["글"])[:30], c["칸글"], (", 줄 분류칸글:%s" % n) if 설까 else "")
        else:
            재["칸지금"][n] = "지금 분류 칸 빔(%s), 엔진 기본 「%s」" % (c["칸글"], c["엔진"] or "없음")
    return 재


_크기자리 = {"문턱": None, "자리": 1}     # 판정 15회차. `_사람값재료` 가 판단값 `넘긴몫정렬.작은크기자리` 로 채운다


def _퍼(v):
    """판정 15회차(코웨이 554억 「최대 0.2%」, 실측 -0.25%). 크기 v(%, 숫자)를 글로. 판단값 `작은크기자리.문턱`(%) 아래면 `자리` 자리까지, 아니면 한 자리."""
    문, 자 = _크기자리.get("문턱"), _크기자리.get("자리") or 1
    return ("%%.%df" % 자) % v if (문 is not None and abs(v) < 문) else "%.1f" % v


def _자동몫읽기(조):
    """판정 13회차 S13-1. 원천 조립 `구획자동` 의 기준일 열(`열이름` 마지막) 금액을 행 번호별로 더한다: {번호 글: 원}.
    목록이나 열 이름을 못 읽으면 None(자동 몫 모름)."""
    목 = 조.get("구획자동")
    열 = 조.get("열이름")
    if not (isinstance(목, list) and isinstance(열, list) and 열):
        return None
    끝, 합 = 열[-1], {}
    for y in 목:
        if isinstance(y, dict) and y.get("열") == 끝 and y.get("행") is not None and _수(y.get("금액")):
            n = "%s" % y["행"]
            합[n] = 합.get(n, 0.0) + y["금액"]
    return 합


def _자동몫(x, 재):
    """판정 13회차 S13-1. 구획 자동 배치 물음 줄(줄 글에 판단값 `자동몫.물음꼴` 이 든 줄)이면 자동 몫(원) 또는 None 을, 아니면 False 를 돌려준다.
    None 은 자동 배치 물음인데 자동 몫을 못 읽은 것이다(행 전체 금액을 상한으로 쓴다)."""
    글 = "%s" % (x.get("글") or "")
    if not any(w in 글 for w in 재.get("자동꼴") or []):
        return False
    v = (재.get("자동몫") or {}).get("%s" % (x.get("번호") or ""))
    return v if _수(v) else None


def _자리크기글(자리, 재, 폴더):
    """판정 12회차 S12-3. 새 판 신호 「값 영향 안 셈」 줄의 크기 글: 들어갈 자리의 13번 줄 기준일 금액(원천 물음 금액, 없으면 원천 조립의
    그 줄 마지막 열) 절대값 합 ÷ 기준 주주가치. 13번 자리가 없거나 주주가치를 모르면 빈 글."""
    주 = 재.get("주주가치원")
    번들 = [z.split()[-1] for z in 자리 if z.startswith("13번 ")]
    if not (주 and 번들):
        return ""
    조 = None
    for 곳 in (os.path.join(폴더, "원천_조립.json"), os.path.join(폴더, "도구원본", "원천_조립.json")):
        조 = _읽기(곳)
        if isinstance(조, dict) and isinstance(조.get("원천"), dict):
            break
    원 = (조 or {}).get("원천") if isinstance(조, dict) and isinstance(조.get("원천"), dict) else {}
    합, 쓴 = 0.0, []
    for n in 번들:
        q = (재.get("물음") or {}).get(n)
        v = q.get("금액") if isinstance(q, dict) else None
        if not _수(v):
            열 = 원.get(n)
            v = 열[-1] if isinstance(열, list) and 열 else None
        if _수(v):
            합 += abs(v)
            쓴.append(n)
    if not 쓴:
        return ""
    return "최대 %s%%, 값 영향 안 셈: 13번 %s 금액 합 %s ÷ 주주가치 %s" % (_퍼(합 / 주 * 100), " · ".join(쓴), _억글(합), _억글(주))


def _같은갈래빼기(크, 자리, 요약, 재, 폴더):
    """판정 13회차 S12-3 기록. 새 판 신호 크기 「최대 n%」 는 들어갈 자리 13번 줄 금액을 모두 더한 느슨한 상한이다. 신호 요약이 그 행에 적은 분류
    (「22 빠짐(전 「비영업자산」)」 · 「50 새로 「운전자본」」 의 「」 안)가 모두 그 행 원천 물음의 기본 분류와 같으면 신호를 따라도 그 행 몫은 바뀌지 않는다.
    그런 행이 있으면 크기 글의 「최대 n%」 뒤에 「기본 갈래와 같은 행(13번 …) 빼면 m%」 를 덧붙인다. 돌려주는 것 (크기 글, 덧붙인 글). 읽지 못하면 (크기 글, 빈 글)."""
    m0 = re.match(r"최대 [\d.]+%", 크 or "")
    if not m0:
        return 크, ""
    분류 = {}
    for 조 in re.split(r"\s*/\s*|^값 다름\.\s*", 요약):
        m = re.match(r"\s*(\d{1,3}) (.*)$", 조)
        if m:
            분류.setdefault(m.group(1), []).extend(re.findall(r"「([^」]+)」", m.group(2)))
    같은 = []
    for z in 자리:
        n = z.split()[-1] if z.startswith("13번 ") else None
        q = (재.get("물음") or {}).get(n) if n else None
        기 = ("%s" % (q.get("기본") or "")).strip() if isinstance(q, dict) else ""
        if not 기 and isinstance(q, dict):
            스 = _스위치기본(q, 재)
            기 = 스[0] if 스 else ""
        if 기 and 분류.get(n) and all(c.strip() == 기 for c in 분류[n]):
            같은.append(z)
    if not 같은:
        return 크, ""
    남 = [z for z in 자리 if z not in 같은]
    m1 = re.match(r"최대 ([\d.]+%)", _자리크기글(남, 재, 폴더)) if 남 else None
    if 남 and not m1:
        return 크, ""
    덧 = ", 기본 갈래와 같은 행(13번 %s) 빼면 %s" % (" · ".join(z.split()[-1] for z in 같은), m1.group(1) if m1 else "0.0%")
    return 크[:m0.end()] + 덧 + 크[m0.end():], 덧


def _스위치기본(q, 재):
    """판정 12회차 D12-1 · J12-2. 기본 칸이 비어도 물음 글이 「<이름> 스위치 「값」 이면 … <분류>으로 읽고」 꼴로 스위치에 걸린 기본 분류를 적으면
    가정 `스위치` 에서 그 이름으로 시작하는 칸을 읽어 값이 같을 때 그 분류를 돌려준다(꼴은 판단값 `스위치기본꼴`, 첫 괄호 이름 · 둘째 값 · 셋째 분류).
    스위치 칸을 못 찾거나 값이 다르면 None(기본 없음으로 본다). 돌려주는 것 (분류, 스위치 칸, 값) 또는 None."""
    물 = "%s" % (q.get("물음") or "")
    for 꼴 in 재.get("스위치꼴") or []:
        try:
            ms = list(re.finditer(꼴, 물))
        except re.error:
            continue
        for m in ms:
            try:
                이, 값, 분 = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
            except IndexError:
                continue
            칸 = [k for k in (재.get("스위치") or {}) if 이 and ("%s" % k).startswith(이)]
            # 고침 36회(S22-1). 스위치 값은 엔진이 계산하는 갈래로 견준다(걷지 않음. 「제외 」 는 「포함」 갈래)
            if len(칸) == 1 and _스위치엔진값(칸[0], 재["스위치"][칸[0]]) == 값:
                return 분, 칸[0], 값
    return None


def _스위치줄(q, 재):
    """판정 13회차 D13-2 · J13-1. 물음 글이 `스위치기본꼴` 로 가정 `스위치` 칸 하나를 가리키면 스위치에 걸린 줄이다(값이 같든 다르든).
    엔진은 이 줄의 분류(소비처)를 읽지 않는다(엔진/noa.py 「리스 스위치 줄」 주석: 8 · 9번이 모형으로 굴리는 줄은 옮기지 않는다).
    돌려주는 것 (스위치 칸, 지금 값, 지금 값에서 물음 글이 적은 분류 또는 None) 또는 None."""
    물 = "%s" % (q.get("물음") or "")
    칸들, 쌍 = set(), []
    for 꼴 in 재.get("스위치꼴") or []:
        try:
            ms = list(re.finditer(꼴, 물))
        except re.error:
            continue
        for m in ms:
            try:
                이, 값, 분 = m.group(1).strip(), m.group(2).strip(), m.group(3).strip()
            except IndexError:
                continue
            칸 = [k for k in (재.get("스위치") or {}) if 이 and ("%s" % k).startswith(이)]
            if len(칸) == 1:
                칸들.add(칸[0])
                쌍.append((값, 분))
    if len(칸들) != 1:
        return None
    칸 = 칸들.pop()
    # 고침 36회(판정 22회차 S22-1). 지금 값은 가정 값 그대로(걷지 않음), 분류는 엔진이 그 값을 계산하는 갈래에서 읽는다
    원 = 재["스위치"][칸]
    지금 = 원 if isinstance(원, str) else "%s" % 원
    갈 = _스위치엔진값(칸, 원)
    분 = next((분 for 값, 분 in 쌍 if 값 == 갈), None)
    if 분 is None and 갈 is not None and q.get("번호") is not None:
        # 고침 36회(판정 22회차 대한유화 19). 물음 글이 그 값의 분류를 적지 않으면(「제외」 면 어디에도 안 닿는다) 판단값
        # `넘긴몫엔진안읽음.스위치행분류`[칸][값][행](리스판정.py 가 적는 값 · 15번 I-28 이 바라는 분류)을 쓴다
        d = (_엔진안읽음설정().get("스위치행분류") or {}).get(칸) if isinstance(_엔진안읽음설정().get("스위치행분류"), dict) else None
        d = ((d or {}).get("값") or {}).get(갈) if isinstance(d, dict) else None
        분 = d.get("%s" % q["번호"]) if isinstance(d, dict) else None
    return 칸, 지금, 분


def _스위치줄글(q, 재, 금, 주):
    """판정 13회차 D13-2 · J13-1. 스위치에 걸린 줄의 (차례값, 글, 크기 또는 None). 분류로는 값이 바뀌지 않으므로 「최대 n%」 를 분류 크기로 적지 않는다.
    스위치를 바꿀 때의 크기는 판단값 `스위치줄.어림` 이 참일 때만 행 금액 ÷ 주주가치(「스위치 어림」)로 적고, 아니면 「크기 모름」. 차례값은 `스위치줄.차례`."""
    칸, 지금, 분 = _스위치줄(q, 재)
    갈 = _스위치엔진값(칸, 재["스위치"].get(칸))
    지금글 = "지금 「%s」" % 지금
    if 갈 != 지금:                                         # 고침 36회(S22-1). 받는 값과 정확히 같지 않은 값은 따옴표로 보이고 엔진 갈래를 적는다
        지금글 = "지금 %s, 엔진은 %s" % (_스위치값글(재["스위치"].get(칸))[:30], ("「%s」 갈래로 계산" % 갈) if 갈 else "갈래 모름")
    설 = 재.get("스위치줄설") or {}
    차 = 설.get("차례") if _수(설.get("차례")) else 0.0
    읽 = ("지금 값이면 어디에도 안 닿음(맞는 분류 「%s」)" % 분 if 분 == "명시적 제외" else "지금 값이면 엔진이 「%s」 쪽으로 읽음" % 분) if 분 else "지금 값이면 어디에도 안 닿음"
    if 설.get("어림") is True and 주:
        크, 크글 = 금 / 주, "스위치 어림 %s%%(행 금액 %s ÷ 주주가치 %s, 스위치가 함께 바꾸는 다른 줄은 담지 않음)" % (_퍼(금 / 주 * 100), _억글(금), _억글(주))
    else:
        크, 크글 = None, "스위치를 바꿀 때의 크기 모름(행 금액 ÷ 주주가치 어림은 스위치가 함께 바꾸는 다른 줄을 담지 못해 쓰지 않음. 엔진을 스위치 값마다 돌려 잰다)"
    return 차, ("분류로는 값이 바뀌지 않는다(엔진이 스위치에 걸린 이 줄의 분류를 읽지 않음). 바뀌는 것은 스위치 「%s」 값이다(%s, %s). %s. "
                "차례는 판단값 `스위치줄.차례` %s" % (칸, 지금글, 읽, 크글, 차)), 크


# ── 판정 16회차 O16-1 · O16-2 · 제일기획 34. 엔진이 가정 `소비처` 를 읽지 않는 13번 행(9번이 회전일수로 굴리는 행)
_안읽칸표 = {}


def _엔진안읽음설정():
    """판단값 `넘긴몫엔진안읽음`(자체검사문턱.json)의 값. 없으면 빈 사전."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫엔진안읽음") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def _엔진안읽는칸(키트=None, 원천=None):
    """엔진이 가정 `소비처` 를 읽지 않는 13번 행. 돌려주는 것 {행: {"가정": 회전일수 가정 번호 글, "이름": 칸 이름, "출처": "엔진" 또는 "설정"}}.
    엔진 모듈에서 읽는다: 엔진/noa.py 가 소비처를 읽는 행(분류고정 · 분류자유 · 이연줄 · 구번고정) 밖에서, 엔진/운전자본.py 의
    재고 · 계산 함수가 실적 잔액을 읽.H(행) 로 고정해 읽고 같은 줄 변수의 예측을 회전일수 가정 A(번호)로 굴리는 행이다.
    칸 이름은 키트 생성기 줄명세(12번 「S12R번호」)에서 읽는다. 엔진을 못 읽으면 판단값 `넘긴몫엔진안읽음.행` 을 쓴다.
    키트 = 키트 뿌리 폴더(스크립트 · 생성기가 든 곳, 없으면 이 파일의 위 폴더). 원천 = 가정 사전이나 그 `원천` 블록(주면 값이 있는 행만 남긴다)."""
    키트 = 키트 or os.path.dirname(여기)
    표 = _안읽칸표.get(키트)
    if 표 is None:
        표 = {}
        try:
            import inspect                                      # noqa: PLC0415
            from 엔진 import noa, 운전자본                         # noqa: PLC0415
            읽는 = ({r for 지도 in noa.분류고정.values() for r in 지도} | set(noa.분류자유) | set(noa.이연줄) | set(noa.구번고정))
            src = inspect.getsource(운전자본.재고) + inspect.getsource(운전자본.계산)
            변행 = {m.group(1): m.group(2) for m in re.finditer(r"\b(w\d+)\[i\]\s*=\s*(?:_n\()?읽\.H\((\d+),\s*i\)", src)}
            변가 = {}
            for m in re.finditer(r"\b(w\d+)\[i\]\s*=[^\n]*?\bA(?:\[(\d+)\]|(\d+))\[i\]", src):
                변가.setdefault(m.group(1), m.group(2) or m.group(3))
            for 변, 행 in 변행.items():
                if 변 in 변가 and int(행) not in 읽는:
                    표[행] = {"가정": 변가[변], "이름": None, "출처": "엔진"}
        except Exception:                                       # noqa: BLE001
            표 = {}
        설행 = _엔진안읽음설정().get("행") if isinstance(_엔진안읽음설정().get("행"), dict) else {}
        if not 표:
            for 행, y in 설행.items():
                if isinstance(y, dict) and y.get("가정"):
                    표["%s" % 행] = {"가정": "%s" % y["가정"], "이름": y.get("이름"), "출처": "설정"}
        이름 = {}
        for p in glob.glob(os.path.join(키트, "생성기", "줄명세", "S12*.jsonl")):
            try:
                for 줄 in io.open(p, encoding="utf-8"):
                    m = re.match(r'\{"id":\s*"S12R(\d+)",\s*"이름":\s*"([^"]+)"', 줄)
                    if m:
                        이름[m.group(1)] = m.group(2)
            except OSError:
                pass
        for 행, y in 표.items():
            y["이름"] = 이름.get(y["가정"]) or y.get("이름") or ((설행.get(행) or {}).get("이름") if isinstance(설행.get(행), dict) else None)
        _안읽칸표[키트] = 표
    원 = 원천.get("원천") if isinstance(원천, dict) and isinstance(원천.get("원천"), dict) else 원천
    if isinstance(원, dict) and 원:
        return {k: dict(v) for k, v in 표.items() if k in 원}
    return {k: dict(v) for k, v in 표.items()}


def _엔진안읽는행(키트=None, 원천=None, 넓게=False):
    """엔진이 가정 `소비처` 를 읽지 않는 13번 행 번호(글) 집합. `_엔진안읽는칸` 참고.
    고침 34회(판정 20회차 K1). 넓게 = 참이면 9번 회전일수 행 밖에서 엔진(noa)이 분류를 읽지 않는 분류 칸 행(`_엔진밖칸`: 8번 영업자산 줄 · 리스 스위치 줄 ·
    합계 줄 따위)도 더한다(원천 값이 없어도 더한다). 확인 값 견줌(`_사유재료["엔진안읽음"]`)은 회전일수 행만 쓴다(그 행의 지금 값은 판단값 `넘긴몫엔진안읽음.분류`)."""
    낸 = set(_엔진안읽는칸(키트, 원천))
    if 넓게:
        # 합계 줄처럼 원천 값이 없는 행도 붓기는 분류 칸 글을 워크북 13번에 쓴다. 고침 35회(C49). 가정 상태(구조 값)를 넣어 가린다
        낸 |= set(_엔진밖칸(키트, 원천 if isinstance(원천, dict) else None))
    return 낸


# ── 고침 34회(판정 20회차 K1). 엔진(noa)이 분류 칸을 읽지 않는 13번 행 가운데 9번 회전일수 행 밖의 행(코웨이 17 · 18 · 19 · 39 · 47)
_밖칸표 = {}


def _엔진밖칸(키트=None, 가정=None):
    """엔진이 분류 칸을 읽지 않는 분류 칸 행(판단값 `넘긴몫분류칸.행범위`) 가운데 9번 회전일수 행(`_엔진안읽는칸`)이 아닌 것.
    돌려주는 것 {행: {"읽는곳": [엔진 모듈 이름], "스위치": 가정 `스위치` 칸 또는 None, "이름": 줄 이름, "기본": 엔진이 그 행을 쓰는 갈래 또는 None, "출처"}}.
    엔진 코드에서 읽는다: 분류를 읽는 행은 noa 의 분류고정 · 분류자유 · 이연줄 · 구번고정, 그 밖 행을 직접 읽는 곳은 엔진 모듈의 `읽.H(행` · `_기준일값(가정, 행` 부름,
    스위치에 걸린 읽기는 스위치 값을 받은 변수가 조건인 식의 한쪽 갈래에만 그 행이 있는 곳이다. 못 읽으면 판단값 `넘긴몫엔진안읽음.밖행` 을 쓴다.
    기본: 스위치에 걸린 행은 판단값 `넘긴몫엔진안읽음.스위치행분류`[스위치][가정 스위치 지금 값][행](없으면 그 값에서 아무 갈래도 아님),
    아니면 워크북 13번 스캐폴드 기본 분류(엔진이 그 행을 쓰는 갈래와 같다. 합계 줄 따위는 없음)."""
    키트 = 키트 or os.path.dirname(여기)
    표 = _밖칸표.get(키트)
    if 표 is None:
        표 = {}
        try:
            import ast                                          # noqa: PLC0415
            import importlib                                    # noqa: PLC0415
            import inspect                                      # noqa: PLC0415
            import pkgutil                                      # noqa: PLC0415
            import 엔진 as _엔                                    # noqa: PLC0415
            from 엔진 import noa                                   # noqa: PLC0415
            # 고침 35회(판정 21회차 C49). 늘 분류를 읽는 행(분류고정 · 구번고정)만 뺀다. 분류자유 · 이연줄은 가정 상태(구조 이연법인세 ·
            # 미지급 항목 원천식)에 따라 엔진이 읽거나 읽지 않으므로 표에 두고, 부를 때 엔진 함수(noa.자유줄 · 미지급원천줄)를 그 가정으로 불러 가린다
            # 고침 36회(판정 22회차 M22-1 · G22-1). 분류고정 · 구번고정 행도 가정 구조(운전자본 기타 「미사용」 · 미지급 항목 원천식)에 따라
            # 분류가 값에 닿지 않을 수 있다. 분류를 읽는 행은 모두 조건 행으로 표에 두고, 부를 때 그 가정의 엔진 갈래로 가린다
            읽는 = ({r for 지도 in noa.분류고정.values() for r in 지도} | set(noa.구번고정))
            회전 = set(_엔진안읽는칸(키트))
            설 = _분류칸설정()
            범 = 설.get("행범위") if isinstance(설.get("행범위"), list) else [[7, 59], [110, 111]]
            후보 = {n for r in 범 if isinstance(r, list) and len(r) == 2 for n in range(int(r[0]), int(r[1]) + 1)
                  if "%d" % n not in 회전}
            조건행 = set(noa.분류자유) | set(noa.이연줄) | 읽는
            for 후 in 후보:
                표["%d" % 후] = {"읽는곳": [], "스위치": None, "출처": "엔진", "조건": 후 in 조건행}

            def 읽행(node):
                f = node.func
                if isinstance(f, ast.Attribute) and f.attr == "H" and isinstance(f.value, ast.Name) and f.value.id == "읽" and node.args:
                    a = node.args[0]
                elif isinstance(f, ast.Name) and f.id == "_기준일값" and len(node.args) > 1:
                    a = node.args[1]
                else:
                    return None
                return a.value if isinstance(a, ast.Constant) and isinstance(a.value, int) and a.value in 후보 else None

            def 행들(node):
                return {r for x in ast.walk(node) if isinstance(x, ast.Call) for r in [읽행(x)] if r is not None}
            for m in pkgutil.iter_modules(_엔.__path__):
                src = inspect.getsource(importlib.import_module("엔진." + m.name))
                tree = ast.parse(src)
                스변 = {}
                for node in ast.walk(tree):
                    if isinstance(node, ast.Assign):
                        seg = ast.get_source_segment(src, node.value) or ""
                        mm = re.search(r'스위치[^\n]*?\(\s*"([^"]+)"', seg)
                        for t in node.targets if mm else []:
                            if isinstance(t, ast.Name):
                                스변[t.id] = mm.group(1)
                for r in 행들(tree):
                    표["%d" % r]["읽는곳"].append(m.name)
                for node in ast.walk(tree):
                    if isinstance(node, (ast.IfExp, ast.If)):
                        조 = [x.id for x in ast.walk(node.test) if isinstance(x, ast.Name) and x.id in 스변]
                        if not 조:
                            continue
                        몸 = 행들(node.body) if isinstance(node, ast.IfExp) else set().union(*[행들(b) for b in node.body] or [set()])
                        밖 = 행들(node.orelse) if isinstance(node, ast.IfExp) else set().union(*[행들(b) for b in node.orelse] or [set()])
                        for r in 몸 ^ 밖:
                            표["%d" % r]["스위치"] = 스변[조[0]]
        except Exception:                                       # noqa: BLE001
            표 = {}
        if not 표:
            밖설 = _엔진안읽음설정().get("밖행") if isinstance(_엔진안읽음설정().get("밖행"), dict) else {}
            for 행, y in 밖설.items():
                if isinstance(y, dict):
                    표["%s" % 행] = {"읽는곳": [w for w in (y.get("읽는곳") or []) if isinstance(w, str)], "스위치": y.get("스위치"), "출처": "설정"}
        for 행, y in 표.items():
            y["읽는곳"] = sorted(set(y["읽는곳"]))
            y["이름"] = _줄이름(행)
        _밖칸표[키트] = 표
    낸 = {k: dict(v) for k, v in 표.items()}
    # 고침 35회(판정 21회차 C49). 분류자유 · 이연줄 행은 엔진이 지금 가정으로 분류를 읽는 행(noa.자유줄(가정) 가운데 미지급 항목 원천식 밖)이면 뺀다.
    # 이연법인세 「예」 면 26 · 49 를 11번 101 이 읽고, 미지급 항목 원천식 행은 9번 미지급 항목이 읽어 분류 칸이 엔진에 닿지 않는다
    조건 = [k for k, v in 낸.items() if v.get("조건")]
    if 조건:
        try:
            from 엔진 import noa                                   # noqa: PLC0415
            가 = 가정 if isinstance(가정, dict) else {}
            자유, 미지급, 이연 = set(noa.자유줄(가)), set(noa.미지급원천줄(가)), noa.이연선언(가)
            구번 = set(noa.구번고정)
            고정 = {r for 지도 in noa.분류고정.values() for r in 지도}
            # 고침 36회(판정 22회차 M22-1 · G22-1). 9번 기타 순운전자본(13)이 서는지는 엔진(운전자본.계산 `운전["기타"] == "사용"`)이 정규화한
            # 구조 값으로 읽는다. 「미사용」 이면 9번 13 으로 가는 행(구번고정 행 가운데 noa.구번읽나 · noa.운전자본편입줄)은 어디에도 닿지 않는다
            from 엔진 import 구조 as _구                             # noqa: PLC0415
            구오, 구 = _구.구조오류(가)
            기타없음 = (not 구오) and 구["운전자본"]["기타"] != "사용"
            편입 = {r for r, _부 in noa.운전자본편입줄(가)} if 기타없음 else set()
        except Exception:                                       # noqa: BLE001
            자유, 미지급, 이연, 구번, 고정, 기타없음, 편입 = None, set(), False, set(), set(), False, set()
        for k in 조건:
            r = int(k)
            if 자유 is not None and r in 미지급 and (r in 자유 or r in 구번):
                # 미지급 항목 원천식 행은 9번 미지급 항목이 읽고 분류조정은 건너뛴다(noa.분류조정). 구번고정 행도 같다(M22-1)
                낸[k]["구조"], 낸[k]["구조키"] = "구조.운전자본.미지급항목 원천식", "미지급항목"
            elif 자유 is not None and 기타없음 and ((r in 구번 and noa.구번읽나(가, r)) or r in 편입):
                낸[k]["구조"], 낸[k]["구조키"] = "구조.운전자본.기타 「미사용」", "기타미사용"
            elif 자유 is None or r in 자유 or r in 구번 or r in 고정:
                낸.pop(k)
            elif r in 미지급:
                낸[k]["구조"], 낸[k]["구조키"] = "구조.운전자본.미지급항목 원천식", "미지급항목"
            elif 이연:
                낸[k]["구조"], 낸[k]["구조키"] = "구조.가치조정.이연법인세 「예」", "이연법인세"
    스 = ((가정 or {}).get("스위치") if isinstance((가정 or {}).get("스위치"), dict) else None) or {}
    스분 = _엔진안읽음설정().get("스위치행분류") if isinstance(_엔진안읽음설정().get("스위치행분류"), dict) else {}
    구분 = _엔진안읽음설정().get("구조행분류") if isinstance(_엔진안읽음설정().get("구조행분류"), dict) else {}
    for 행, y in 낸.items():
        기 = _스캐폴드분류(행)
        y["기본"] = None if 기 == "모름" else 기
        y["스캐폴드"] = y["기본"]
        if y.get("구조키") and isinstance(구분.get(y["구조키"]), str):
            y["기본"] = 구분[y["구조키"]]                      # 고침 35회. 구조 값이 정하는 갈래(15번 I-28 이 이 칸에 바라는 분류)
        if y.get("스위치") and isinstance(스분.get(y["스위치"]), dict):
            d = 스분[y["스위치"]]
            # 고침 36회(판정 22회차 S22-1). 스위치 값은 엔진 · 워크북이 하는 비교 그대로 읽는다(걷거나 정규화하지 않는다).
            # 「제외 」(끝 공백)는 엔진 noa 의 `== "제외"` 에 걸리지 않아 「포함」 갈래로 계산된다. 갈래는 `_스위치엔진값` 이 정한다
            원 = 스.get(y["스위치"]) if y["스위치"] in 스 else None
            y["스위치값"] = 원 if 원 is not None else (d.get("빔") or "")
            지금 = _스위치엔진값(y["스위치"], 원)
            y["스위치갈래"] = 지금
            갈 = d.get("값") if isinstance(d.get("값"), dict) else {}
            if 지금 is not None and isinstance(갈.get(지금), dict):
                y["기본"] = 갈[지금].get(행)
    return 낸


# ── 고침 36회(판정 22회차 S22-1). 스위치 값이 엔진이 받는 값과 정확히 같지 않을 때 엔진이 실제로 계산하는 갈래
_스위치비교표 = {}


def _스위치비교(키트=None):
    """엔진 모듈에서 스위치마다 {"비교": 값을 견주는 글 상수들, "기본": 키가 없을 때 쓰는 값}. 스위치 칸을 읽은 변수(`가정["스위치"].get("키", 기본)` ·
    `읽.스위치("키", 기본)`)나 그 부름을 `==` · `!=` 로 글 상수와 견주는 곳을 읽는다. 못 읽으면 빈 사전."""
    키트 = 키트 or os.path.dirname(여기)
    if 키트 in _스위치비교표:
        return _스위치비교표[키트]
    표 = {}
    try:
        import ast                                          # noqa: PLC0415
        import importlib                                    # noqa: PLC0415
        import inspect                                      # noqa: PLC0415
        import pkgutil                                      # noqa: PLC0415
        import 엔진 as _엔                                    # noqa: PLC0415

        def 부름키(node):
            if isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                f = node.func
                if isinstance(f, ast.Attribute) and (f.attr == "스위치" or (f.attr == "get" and "스위치" in ast.dump(f.value))):
                    기 = node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) else None
                    return node.args[0].value, 기
            return None
        def 칸(k):
            return 표.setdefault(k, {"비교": set(), "기본": None, "빈읽기": [], "곳": "엔진"})

        def 비교들(tree, 이름들):
            """tree 안에서 이름(변수) 또는 스위치 부름을 `==` · `!=` 로 견주는 글 상수들. 돌려주는 것 [(키, 상수)]."""
            낸 = []
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], (ast.Eq, ast.NotEq))):
                    continue
                c = node.comparators[0]
                if not (isinstance(c, ast.Constant) and isinstance(c.value, str)):
                    continue
                k = 이름들.get(node.left.id) if isinstance(node.left, ast.Name) else (부름키(node.left) or (None,))[0]
                if k:
                    낸.append((k, c.value))
            return 낸
        트리, 넘김, 트리이름 = [], [], []
        for m in pkgutil.iter_modules(_엔.__path__):
            트리.append(ast.parse(inspect.getsource(importlib.import_module("엔진." + m.name))))
            트리이름.append(m.name)
        try:                                                # 고침 37회(판정 23회차 한섬). 엔진이 스위치 값을 넘겨 견주게 하는 함수가 기간축.py 에 있다
            import 기간축 as _축                                 # noqa: PLC0415
            축트리 = ast.parse(inspect.getsource(_축))
        except Exception:                                   # noqa: BLE001
            축트리 = None
        for tree, 모 in zip(트리, 트리이름):
            변 = {}
            for node in ast.walk(tree):
                if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                    k = 부름키(node.value)
                    if k:
                        변[node.targets[0].id] = k[0]
                        칸(k[0])["기본"] = k[1]
                    elif (isinstance(node.value, ast.BoolOp) and isinstance(node.value.op, ast.Or) and len(node.value.values) == 2
                          and isinstance(node.value.values[1], ast.Constant) and isinstance(node.value.values[1].value, str)):
                        # 고침 37회(N23-4). `(... .get("키")) or "값"` 은 빈 값 · null 을 그 값으로 읽는다(키 없음 기본과 다른 읽기)
                        k = 부름키(node.value.values[0])
                        if k:
                            변[node.targets[0].id] = k[0]
                            칸(k[0])["빈읽기"].append((node.value.values[1].value, "%s.py %d줄" % (모, node.lineno)))
            for k, c in 비교들(tree, 변):
                칸(k)["비교"].add(c)
            # 고침 37회(판정 23회차 한섬). 스위치 값을 받은 변수를 함수에 넘기면(`축.적용할인기간(발생시점)`) 그 함수가 인자를 견주는 상수도 비교다
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, (ast.Attribute, ast.Name)):
                    이 = node.func.attr if isinstance(node.func, ast.Attribute) else node.func.id
                    for i, a in enumerate(node.args):
                        k = 변.get(a.id) if isinstance(a, ast.Name) else (부름키(a) or (None,))[0]
                        if k:
                            넘김.append((이, i, isinstance(node.func, ast.Attribute), k))
        for 이, i, 메서드, k in 넘김:
            for tree in 트리 + ([축트리] if 축트리 is not None else []):
                for f in ast.walk(tree):
                    if not (isinstance(f, ast.FunctionDef) and f.name == 이):
                        continue
                    인자 = [x.arg for x in f.args.args]
                    if 메서드 and 인자 and 인자[0] in ("self", "cls"):
                        인자 = 인자[1:]
                    if i < len(인자):
                        for _k, c in 비교들(f, {인자[i]: k}):
                            칸(k)["비교"].add(c)
        # 고침 37회(판정 23회차 제일기획 N23-3). 엔진이 읽지 않는 스위치(적용시나리오)는 워크북 스캐폴드 식이 그 칸을 견주는 상수를 읽는다
        for k, 자리 in _스위치워크북칸.items():
            if k in 표:
                continue
            c = _스캐폴드칸비교(자리)
            if c:
                표[k] = {"비교": c, "기본": None, "빈읽기": [], "곳": "워크북"}
    except Exception:                                       # noqa: BLE001
        표 = {}
    _스위치비교표[키트] = 표
    return 표


# 엔진이 읽지 않고 워크북이 견주는 스위치 칸(붓기 · 대조 · 워크북마감의 `적용시나리오칸` 과 같은 칸 번호)
_스위치워크북칸 = {"적용시나리오": ("12", "D12")}


def _스캐폴드칸비교(자리):
    """키트 스캐폴드에서 좌표 지도 자리(시트 번호, 칸 번호)가 가리키는 칸을 `=` · `<>` 로 견주는 글 상수들. 못 읽으면 빈 집합."""
    try:
        import openpyxl                                     # noqa: PLC0415
        import 좌표 as _좌                                     # noqa: PLC0415
        스 = _좌.스캐폴드경로()
        시트, 칸 = _좌.지도찾기(스).자리(*자리)
        m = re.match(r"([A-Z]+)(\d+)$", 칸)
        꼴 = re.compile(r'(?<![A-Z$])\$?%s\$?%s(?!\d)\s*(?:=|<>)\s*"([^"]*)"' % (m.group(1), m.group(2)))
        wb = openpyxl.load_workbook(스, read_only=True)
        낸 = set()
        for row in wb[시트].iter_rows():
            for c in row:
                if isinstance(c.value, str) and c.value.startswith("="):
                    낸.update(x.group(1) for x in 꼴.finditer(c.value))
        wb.close()
        return 낸
    except Exception:                                       # noqa: BLE001
        return set()


def _스위치받는전부():
    """엔진이 받는 스위치 값들 {칸: (값들)}. 엔진/등록 `스위치받는전부` 에 엔진 시나리오 목록(적용시나리오)을 더한다(고침 37회 N23-3)."""
    try:
        from 엔진 import 등록                                  # noqa: PLC0415
        받전 = {k: tuple(v) for k, v in 등록.스위치받는전부().items()}
    except Exception:                                       # noqa: BLE001
        받전 = {}
    try:
        from 엔진 import 시나리오목록                             # noqa: PLC0415
        받전.setdefault("적용시나리오", tuple(시나리오목록))
    except Exception:                                       # noqa: BLE001
        pass
    return 받전


def _스위치받는값(칸):
    """엔진이 받는 스위치 값들(엔진/등록 `스위치받는전부`). 못 읽으면 판단값 `넘긴몫엔진안읽음.스위치행분류` 의 값 이름들."""
    받 = _스위치받는전부().get(칸)                              # 고침 37회(N23-3). 적용시나리오는 엔진 시나리오 목록
    if 받:
        return tuple(받)
    d = (_엔진안읽음설정().get("스위치행분류") or {}).get(칸) if isinstance(_엔진안읽음설정().get("스위치행분류"), dict) else None
    return tuple(((d or {}).get("값") or {}).keys()) if isinstance(d, dict) else ()


def _스위치엔진값(칸, v, 키있음=False):
    """가정 `스위치.<칸>` 값 v(키가 없으면 None)를 엔진이 어느 값으로 계산하는지. 엔진이 받는 값과 정확히 같으면 그 값,
    아니면 엔진이 견주는 글 상수(`_스위치비교`)에 걸리지 않으므로 견주지 않는 받는 값(하나뿐일 때). 모르면 None. 걷거나 정규화하지 않는다.
    고침 37회(N23-4). 키있음 = 참이면 null 도 키 없음 기본이 아니라 값 그대로 견준다(엔진 `읽.스위치(키, 기본)` 은 키가 있으면 null 을 받는다)."""
    받 = _스위치받는값(칸)
    비 = _스위치비교().get(칸) or {}
    if v is None and not 키있음:
        d = (_엔진안읽음설정().get("스위치행분류") or {}).get(칸) if isinstance(_엔진안읽음설정().get("스위치행분류"), dict) else None
        return 비.get("기본") or ((d or {}).get("빔") if isinstance(d, dict) else None)
    if isinstance(v, str) and (v in 받 or v in (비.get("비교") or ())):
        return v
    if not 비.get("비교"):
        return None
    남 = [w for w in 받 if w not in 비["비교"]]
    return 남[0] if len(남) == 1 else None


def _스위치값글(v):
    """스위치 값을 줄 글에 보이는 꼴. 글은 따옴표로 싸 끝 공백 · 탭이 보이게 한다."""
    return json.dumps(v, ensure_ascii=False)[:40]


def _스위치다름말(v, 받):
    """받는 값과 정확히 같지 않은 스위치 값 v 가 어떻게 다른지(앞뒤 공백 · 글자 꼴 · 대소문자 · 다른 글)."""
    if not isinstance(v, str):
        return "글이 아닌 값"
    if v.strip() in 받:
        return "앞뒤에 공백 · 탭 · 줄바꿈이 있음"
    if unicodedata.normalize("NFC", v).strip() in 받:
        return "글자 꼴(NFC)이 다름"
    if v.strip().lower() in {w.lower() for w in 받}:
        return "대소문자가 다름"
    return "받는 값이 아닌 글"


def _자체검사시나리오글(가정, 칸, v, 갈):
    """고침 38회(판정 24회차 대한유화 · 코웨이). 자체검사가 적용시나리오 값 v 를 실제로 어느 시나리오로 읽는지(자체검사 `_적용시나리오`)와
    스위치 무효 줄(④ `스위치검사`)을 내는지를 자체검사 코드를 불러 읽고 글로 잇는다(「. 」 로 시작, 못 읽으면 빈 글).
    자체검사는 앞뒤 공백만 걷고 글자 꼴(NFC)은 맞추지 않는다. 그래서 「비관 」 은 비관으로 읽고, NFD 「비관」 은 기준으로 읽으며 무효 줄을 낸다."""
    try:
        import 자체검사 as _자                             # noqa: PLC0415
        g = dict(가정)
        g["스위치"] = dict(가정.get("스위치") or {}, **{칸: v})
        자 = _자._적용시나리오(g)
        무 = [("%s" % x) for x in (_자.스위치검사(g, {})[2] or []) if ("스위치.%s " % 칸) in ("%s" % x) and "스위치 무효" in ("%s" % x)]
    except Exception:                                       # noqa: BLE001
        return ""
    if 자 == 갈:
        글 = ". 자체검사도 이 값을 받는 값으로 읽지 못해 「%s」%s 읽는다(워크북과 같은 갈래)" % (자, _으로(자))
    elif isinstance(v, str) and v.strip() == 자:
        글 = ". 앞뒤 공백을 걷어 읽는 도구(자체검사)는 「%s」%s 읽어 워크북과 다르다" % (자, _으로(자))
    else:
        글 = ". 자체검사는 「%s」%s 읽어 워크북과 다르다" % (자, _으로(자))
    if 무:
        m = re.search(r"\u2192\s*(15번\s+[ICR]-\d+)", 무[0])     # 화살표는 자체검사 `_넘김` 꼬리
        글 += (". 자체검사는 이 값을 유효값 밖으로 보고 스위치 무효 줄(%s 자리)을 따로 낸다" % m.group(1)) if m else ". 자체검사는 이 값을 유효값 밖으로 보고 스위치 무효 줄을 따로 낸다"
    return 글


def _스위치값줄(가정):
    """고침 36회(판정 22회차 S22-1). 가정 `스위치` 값이 엔진이 받는 값(엔진/등록 `스위치받는전부`)과 정확히 같지 않으면 줄 하나(키 `스위치값:<칸>`).
    엔진과 워크북은 값을 그대로 견주므로 「제외 」 는 「제외」 로 읽히지 않는다. 엔진이 실제로 계산하는 갈래를 밝히고 값을 정확히 고치라고 한다.
    어떤 사유 · 확인으로도 닫지 않는다(`엔진안닿음` 칸에 거절 글). 키 없음은 엔진의 기본 값이라 세우지 않는다.
    고침 37회(판정 23회차 N23-4). 키가 있고 값이 null · 빈 글이면 엔진이 하는 비교 그대로 갈래를 읽어, 그 갈래가 키 없음 기본과 다를 때만 줄을 세운다
    (엔진 `읽.스위치(키, 기본)` 은 키가 있으면 null 을 그대로 받아 견준다. 리스부채포함처럼 null 이 기본 갈래로 가는 스위치는 줄이 없다).
    적용시나리오는 엔진 시나리오 목록을 받는 값으로, 워크북 스캐폴드 식의 비교를 갈래로 읽는다(N23-3)."""
    스 = 가정.get("스위치") if isinstance(가정.get("스위치"), dict) else {}
    받전 = _스위치받는전부()
    스분 = _엔진안읽음설정().get("스위치행분류") if isinstance(_엔진안읽음설정().get("스위치행분류"), dict) else {}
    낸 = []
    스키마멈춤 = None
    for 칸 in sorted(받전):
        if 칸 not in 스:
            continue
        v = 스[칸]
        받 = tuple(받전[칸])
        if isinstance(v, str) and v in 받:
            continue
        비 = _스위치비교().get(칸) or {}
        곳 = "워크북 스캐폴드 식(엔진은 이 칸을 읽지 않는다)" if 비.get("곳") == "워크북" else "엔진과 워크북"
        빈, 멈춤 = v is None or v == "", False
        if 빈:
            갈 = _스위치엔진값(칸, v, 키있음=True)
            기 = 비.get("기본") or 갈                          # 키 없음 기본을 적지 않은 읽기(`.get(키)`)는 키 없음도 null 과 같은 갈래
            if 갈 is None or 갈 == 기:
                continue
        else:
            갈 = _스위치엔진값(칸, v)
            if 갈 and 비.get("곳") != "워크북":
                # 고침 37회(판정 23회차 한섬). 엔진 스키마 검사가 이 값을 오류로 막으면 엔진은 멈춘다. 갈래는 값만 견주는 곳의 읽기다
                if 스키마멈춤 is None:
                    try:
                        from 엔진 import 스키마 as _스키                     # noqa: PLC0415
                        스키마멈춤 = list(_스키.검증전부(가정)[0])
                    except Exception:                       # noqa: BLE001
                        스키마멈춤 = []
                if any(("%s" % e).startswith("스위치.%s " % 칸) for e in 스키마멈춤):
                    곳, 멈춤 = "엔진은 스키마 오류로 멈춘다. 멈추지 않고 값만 견주는 곳(워크북 식 · 엔진 셈)", True
        행 = sorted({r for d in ((스분.get(칸) or {}).get("값") or {}).values() if isinstance(d, dict) for r in d}, key=lambda n: int(n) if n.isdigit() else 0)
        받글 = " · ".join("「%s」" % w for w in 받)
        읽 = ("%s은 값을 그대로 견주어 이 값을 「%s」 갈래로 계산한다" % (곳, 갈)) if 갈 else "엔진이 이 값을 어느 갈래로 계산하는지 이 도구가 읽지 못했다(스키마 오류로 멈출 수 있다)"
        뜻 = unicodedata.normalize("NFC", v).strip() if isinstance(v, str) else None
        뜻 = 뜻 if 뜻 in 받 else None                          # 앞뒤 공백 · 글자 꼴만 걷으면 받는 값이 되는 글(적은 뜻으로 읽히는 값)
        if 비.get("곳") == "워크북" and not 빈:
            # 고침 37회(판정 23회차 코웨이). 엔진은 이 칸을 읽지 않고 세 시나리오를 모두 계산한다. 엔진 계산에 이 이름을 넘기면
            # 엔진이 받는지(엔진/계산 의 시나리오 이름 검사)를 엔진에서 읽는다. 워크북 식 갈래와 뜻이 다르면 그것도 밝힌다
            try:
                import importlib                            # noqa: PLC0415
                importlib.import_module("엔진.계산").계산({}, v)
                엔받 = True
            except Exception as e:                          # noqa: BLE001
                엔받 = not ("%s" % e).startswith("시나리오는")         # 엔진/계산 의 시나리오 이름 검사 글. 다른 멈춤(빈 가정)은 이름을 받은 뒤다
            읽 += (". 엔진은 이 칸을 읽지 않고 세 시나리오를 모두 계산하며, 엔진 계산에 이 이름을 넘기면 %s" % ("받는다" if 엔받 else "받지 않고 멈춘다(엔진 시나리오 이름 검사)"))
            if 뜻 and 갈 and 뜻 != 갈:
                읽 += (". 워크북 머리에는 적은 글 %s%s 보이나 값은 「%s」 시나리오다%s"
                      % (_스위치값글(v), _조사(unicodedata.normalize("NFC", _스위치값글(v)), "이", "가"), 갈, _자체검사시나리오글(가정, 칸, v, 갈)))
            elif not 뜻 and 갈:
                읽 += _자체검사시나리오글(가정, 칸, v, 갈)        # 고침 39회(판정 25회차 C25-10). 받는 이름이 아닌 글(예: 영어 이름)도 다른 꼴처럼 자체검사가 읽는 갈래를 잇는다
        걸 = (". 이 스위치가 갈래를 정하는 13번 행(%s)의 분류 칸 줄도 「%s」 갈래로 본다" % (" · ".join(행), 갈)) if (행 and 갈) else ""
        if 빈:
            다읽 = sorted({w for w in 비.get("빈읽기") or () if w[0] != 갈})
            글 = ("가정 `스위치.%s` 키가 있고 값이 %s(빈 값)이다. 엔진은 키가 없을 때만 기본 「%s」 을 쓰고, 키가 있으면 값을 그대로 견주어 이 값을 「%s」 갈래로 계산한다%s%s. "
                 "%s뜻한 값(%s) 하나를 적거나 키를 지우고 다시 돌린다"
                 % (칸, _스위치값글(v), 기, 갈,
                    ("(엔진 안에서도 갈린다. 엔진 %s 은 `or` 로 빈 값을 %s 갈래로 읽는다)" % (" · ".join(w[1] for w in 다읽), " · ".join(sorted({"「%s」" % w[0] for w in 다읽})))) if 다읽 else "", 걸,
                    "null 이면 붓기가 칸을 쓰지 않아 워크북에는 스캐폴드 값이 남고 엔진과 어긋날 수 있다. " if v is None else "", 받글))
        else:
            글 = ("가정 `스위치.%s` 값 %s%s 엔진이 받는 값(%s)과 정확히 같지 않다(%s). %s%s. 값을 받는 값 하나로 정확히 고치고 다시 돌린다"
                 % (칸, _스위치값글(v), _조사(unicodedata.normalize("NFC", _스위치값글(v)), "이", "가"), 받글, _스위치다름말(v, 받), 읽, 걸))
        거 = ("이 줄은 사유나 확인으로 닫지 않는다. 가정 `스위치.%s` 값 %s 는 엔진이 받는 값(%s)이 아니다(%s). 값을 정확히 고치고 다시 돌리면 이 줄이 사라진다"
             % (칸, _스위치값글(v), 받글, "엔진은 스키마 오류로 멈춤" if 멈춤 else "엔진은 「%s」 갈래로 계산" % 갈 if 갈 else "엔진 갈래 모름"))
        낸.append({"키": "스위치값:%s" % 칸, "출처": "가정 스위치", "종류": "엔진 안 닿음", "번호": None, "칸": "가정 `스위치.%s`" % 칸,
                  "글": 글, "상태": "미결", "닫힘까닭": None, "엔진안닿음": 거, "스위치값줄": True, "스위치행": 행,
                  "스위치갈래": 갈, "스위치뜻": 뜻, "스위치멈춤": 멈춤, "스위치빈": 빈})
    return 낸


def _줄이름(행, 키트=None):
    """13번 행의 줄 이름(키트 생성기 줄명세 S13 의 「이름」). 못 읽으면 빈 글."""
    키트 = 키트 or os.path.dirname(여기)
    k = ("S13이름", 키트)
    if k not in _줄명세이름표:
        d = {}
        for p in glob.glob(os.path.join(키트, "생성기", "줄명세", "S13.jsonl")):
            try:
                for 줄 in io.open(p, encoding="utf-8"):
                    m = re.match(r'\{"id":\s*"S13R0*(\d+)",\s*"이름":\s*"([^"]+)"', 줄)
                    if m:
                        d[m.group(1)] = m.group(2)
            except OSError:
                pass
        _줄명세이름표[k] = d
    return _줄명세이름표[k].get("%s" % 행) or ""


def _밖읽곳글(y):
    """`_엔진밖칸` 행에서 엔진이 그 행을 어떻게 쓰는지의 말(줄 글. 칸 번호 꼴을 적지 않는다)."""
    곳 = " · ".join("엔진 %s" % w for w in y.get("읽는곳") or [])
    if y.get("구조키") == "기타미사용":                       # 고침 36회(G22-1). 엔진은 이 행을 9번 기타 순운전자본으로 보내나 그 줄이 서지 않음
        return "엔진은 이 행을 9번 기타 순운전자본(13) 갈래로 읽으나 가정 %s이라 그 줄이 서지 않아 이 행 잔액이 어디에도 닿지 않음" % y["구조"]
    if y.get("구조"):                                       # 고침 35회(C49). 가정 구조 값이 엔진 읽기를 정하는 행
        return "가정 %s%s 엔진이 분류 칸 대신 원천 잔액을 그 구조로 읽음" % (y["구조"], _조사(y["구조"], "이라", "라"))
    if y.get("스위치"):
        원 = y.get("스위치값")
        if isinstance(원, str) and 원 and 원 == y.get("스위치갈래"):
            지금 = "지금 「%s」" % 원
        else:                                               # 고침 36회(S22-1). 받는 값과 정확히 같지 않은 값은 따옴표로 보이고 엔진 갈래를 함께 적는다
            지금 = "지금 %s, 엔진은 %s" % (_스위치값글(원), ("「%s」 갈래로 계산" % y["스위치갈래"]) if y.get("스위치갈래") else "갈래 모름")
        return "%s%s 스위치 「%s」 값에 따라 원천 잔액을 읽음(%s)" % (곳 or "엔진", _조사(곳 or "엔진", "이", "가"), y["스위치"], 지금)
    if 곳:
        return "%s%s 원천 잔액을 그대로 읽음" % (곳, _조사(곳, "이", "가"))
    return "엔진은 이 행을 계산에 읽지 않음"


def _회전칸글(y, 이름=True):
    """「가정 186 매입채무 회전일수」 꼴. 줄 글(묶기가 뿌리를 읽는 글)에는 이름 = 거짓으로 「가정 186」 만 적는다.
    「A-186」 꼴이나 칸 이름을 줄 글에 적으면 묶기가 그 칸을 뿌리로 읽어 A-186 묶음에 붙고 차례가 올라간다(분류로는 값이 안 바뀌는 줄)."""
    try:
        n = "가정 %d" % int(y.get("가정"))
    except (TypeError, ValueError):
        return "회전일수 가정"
    return ("%s %s" % (n, y["이름"])) if (이름 and y.get("이름")) else n


def _으로(w):
    """낱말 끝 받침에 맞춘 「으로 · 로」."""
    c = (w or " ")[-1]
    return "으로" if ("가" <= c <= "힣" and (ord(c) - 0xAC00) % 28 not in (0, 8)) else "로"


# 판정 16회차 O16-1. 원천 보정 길 글. 오뚜기 실측: 공급자금융 몫을 37 로 옮기기만 하면 +0.34%, 회전일수를 그 몫을 뺀 실적으로 함께 맞추면 -7~-8%
보정회전글 = "그 몫을 다른 행으로 옮기면 회전일수(%s)도 그 몫을 뺀 실적으로 다시 맞춘다. 안 맞추면 13번 %s %s 잔액이 다시 불어나 값이 반대로 간다"


def _안읽기본글(번, 이름, y, 기간=""):
    """엔진이 소비처를 읽지 않는 행의 원천 물음 줄 머리 글(원천 보정 길 글 포함). 기간 = `_보정기간글` 이 지은 기간마다 옮길 몫 글."""
    return ("분류로는 값이 바뀌지 않는다. 9번이 회전일수(%s)로 굴린다. 몫을 옮기는 길은 원천 보정이다. " % _회전칸글(y, 이름=False)
            + 보정회전글 % (_회전칸글(y, 이름=False), 번, (이름 or "").strip()) + 기간)


# 판정 17회차 O17-2. 원천 보정 길 글이 당기 몫만 주어 그것만 옮기면 회전일수 실적 범위 경보(자체검사 ㊺, R-159)가 옛 실적 범위를 보였다.
# 오뚜기 실측: 당기 몫만 옮기고 186 을 27일로 맞추면 R-159 가 「실적 43.0~49.5일 안에서 고른다」 를 세우고 따르면 +0.34%(반대쪽)
보정범위글 = "실적 기간 몫을 모두 옮기지 않으면 회전일수 실적 범위 경보(R-159)가 옛 범위를 보인다. 그 경보 범위는 옮긴 뒤 실적으로 다시 본다"


def _보정기간글(조립, 이름, 가정=None, 번=None):
    """판정 17회차 O17-2. 엔진이 소비처를 읽지 않는 행의 원천 보정 길에 붙일 기간마다 옮길 몫 글(앞 글에 「. 」 로 잇는다. 못 지으면 빈 글).
    원천 조립 `공급자금융약정`(열마다 약정 표)의 장부금액 가운데 이름(13번 행 이름, 빈칸 무시)이 든 유형의 몫을 원천 조립의 모든 실적 기간
    (`열이름`)마다 적는다. 금액은 가정 금액 단위(판단값 `넘긴몫정렬.금액단위배`)로, 가정 원천 열 이름을 함께 적는다. 약정 표가 없는 기간은 「약정 표 없음」."""
    if not isinstance(조립, dict):
        return ""
    열 = [c for c in (조립.get("열이름") or []) if isinstance(c, str)]
    약 = [y for y in (조립.get("공급자금융약정") or []) if isinstance(y, dict) and isinstance(y.get("장부금액"), dict)]
    이 = re.sub(r"\s+", "", "%s" % (이름 or ""))
    if not (열 and 약 and 이):
        return ""
    몫 = {}
    딴 = {}                                                  # 고침 32회(판정 18회차 코웨이 N6). 약정 표는 있으나 유형 이름에 행 이름이 없는 기간
    남 = {}                                                  # 고침 33회(에스원 엔진안닿음:10). 유형 머리가 다른 13번 행 이름 머리와 같은 약정(그 행 몫)
    이머 = _약정머리(이)
    딴머 = {h for n, h in _행머리들(조립).items() if "%s" % n != "%s" % 번 and h and h != 이머}
    # 공급자금융약정은 지급 쪽 약정이다. 자산 행(매출채권 10 · 재고 11, 13번 비유동자산 합계 줄 위)은 유형 이름이 그 행 이름을 품은 약정만
    # 옮길 몫이고, 나머지는 「이 행 몫이 아님」. 부채 행은 유형 머리가 다른 행 머리와 같은 약정만 빼고 「이 행 몫인지 모름」 으로 보인다
    자끝 = _자산끝행()
    자산행 = bool(자끝) and ("%s" % 번).isdigit() and int("%s" % 번) < 자끝
    for y in 약:
        맞 = [v for k, v in y["장부금액"].items() if 이 in re.sub(r"\s+", "", "%s" % k) and _수(v)]
        if 맞 and y.get("열") in 열:
            몫[y["열"]] = 몫.get(y["열"], 0.0) + sum(abs(v) for v in 맞)
        elif y.get("열") in 열:
            for k, v in y["장부금액"].items():
                if _수(v):
                    곳 = 남 if (자산행 or _약정머리(k) in 딴머) else 딴
                    곳.setdefault(y["열"], {})["%s" % k] = 곳.get(y["열"], {}).get("%s" % k, 0.0) + abs(v)
    딴 = {c: d for c, d in 딴.items() if c not in 몫}
    if not (몫 or 딴):
        if 남:
            # 행에 맞는 약정만 옮길 몫이다. 다른 행 몫(매출채권 줄에 매입채무 약정)을 옮길 몫으로 적지 않는다
            # 고침 34회(판정 20회차 코웨이 10). 약정 표 칸이 거래상대방이면 유형 자리에 두지 않는다(34 의 `_약정유형글` 과 같은 길)
            return ". 옮길 몫: 이 행에 맞는 약정 표 없음(약정 표의 유형: %s. 이 행 몫이 아님)" % " · ".join(
                _약정유형글(k) for k in dict.fromkeys(k for d in 남.values() for k in d))
        return ""
    단 = ("%s" % (((가정 or {}).get("메타") or {}).get("금액단위") or "")) if isinstance(가정, dict) else ""
    배 = (정렬설정()[0].get("금액단위배") or {}).get(단)
    원 = ((가정 or {}).get("원천") or {}).get("%s" % 번) if (isinstance(가정, dict) and isinstance(가정.get("원천"), dict)) else None
    가열 = list(원.keys()) if isinstance(원, dict) and len(원) == len(열) else None

    def 금(v):
        return ("{:,.0f}%s" % 단).format(v / 배) if (_수(배) and 배 and 단) else _억글(v)
    있 = ["%s%s %s" % (c, ("(가정 원천 %s)" % 가열[i]) if 가열 else "", 금(몫[c])) for i, c in enumerate(열) if c in 몫]
    없 = [c for c in 열 if c not in 몫 and c not in 딴]
    이름 = (이름 or "").strip()
    # 약정 유형 이름이 행 이름과 다른 기간은 몫을 짓지 않는다. 약정 표의 유형과 장부금액만 보이고 이 행 몫인지 모른다고 적는다
    딴글 = " · ".join("%s%s(%s)" % (c, ("(가정 원천 %s)" % 가열[i]) if 가열 else "", " · ".join("%s %s" % (_약정유형글(k), 금(v)) for k, v in 딴[c].items()))
                     for i, c in enumerate(열) if c in 딴)
    딴열 = [c for c in 열 if c in 딴]
    # 고침 33회(코웨이 34). 약정 표 칸이 거래상대방이면(「거래상대방KEB하나은행」) 유형 자리에 두지 않고 유형 칸 없음 · 거래상대방으로 적는다
    상대만 = bool(딴) and all(_약정상대방(k) for d in 딴.values() for k in d)
    딴까 = ("약정 표에 유형 칸이 없어" if 상대만 else
           "약정 유형 이름이 행 이름 「%s」%s 다르거나 유형 칸이 없어" % (이름, _조사(이름, "과", "와")) if any(_약정상대방(k) for d in 딴.values() for k in d) else
           "약정 유형 이름이 행 이름 「%s」%s 달라" % (이름, _조사(이름, "과", "와")))
    딴말 = ((" %s %s %s 기간 몫을 못 읽음(약정 표의 유형과 장부금액: %s. 이 행 몫인지 모름)."
            % (" · ".join(딴열), _조사(딴열[-1], "은", "는"), 딴까, 딴글)) if 딴 else "")
    없말 = (" %s %s 약정 표 없음(옮길 몫 모름)." % (" · ".join(없), _조사(없[-1], "은", "는"))) if 없 else ""
    if not 몫:
        return ". 옮길 몫:%s%s %s" % (딴말, 없말, 보정범위글)
    return (". 옮길 몫(약정 표의 「%s」 유형): %s.%s%s %s" % (이름, " · ".join(있), 딴말, 없말, 보정범위글))


def _약정머리(k):
    """고침 33회. 약정 유형 · 행 이름의 머리 낱말(띄어쓰기 뺀 글을 「및 · , · · · (」 앞에서 자름). 「매입채무 및 기타유동채무」 는 「매입채무」."""
    t = re.sub(r"\s+", "", "%s" % (k or ""))
    return re.split(r"및|,|·|\(|/", t, maxsplit=1)[0] if t else ""


def _행머리들(조립):
    """고침 33회. 원천 조립의 13번 행 이름 머리 {행: 머리}(태그 끝 괄호 이름 · 물음 이름). 이름이 한글 · 영문 낱말이 아니면 뺀다."""
    낸 = {}
    if not isinstance(조립, dict):
        return 낸
    for n, t in ((조립.get("태그") or {}).items() if isinstance(조립.get("태그"), dict) else []):
        m = re.search(r"\(([^()]+)\)\s*$", "%s" % (t[0] if isinstance(t, list) and t else (t or "")))
        if m and re.match(r"^[가-힣A-Za-z]", m.group(1).strip()):
            낸.setdefault("%s" % n, _약정머리(m.group(1)))
    for q in 조립.get("물음") or []:
        if isinstance(q, dict) and q.get("번호") is not None and q.get("이름") and re.match(r"^[가-힣A-Za-z]", ("%s" % q["이름"]).strip()):
            낸.setdefault("%s" % q["번호"], _약정머리(q["이름"]))
    return 낸


def _자산끝행(키트=None):
    """고침 33회. 키트 생성기 줄명세 13번(「S13R번호」)의 「비유동자산 합계」 줄 번호(그 위가 자산 행). 못 읽으면 None."""
    키트 = 키트 or os.path.dirname(여기)
    k = ("S13자산끝", 키트)
    if k not in _줄명세이름표:
        v = None
        for p in glob.glob(os.path.join(키트, "생성기", "줄명세", "S13.jsonl")):
            try:
                for 줄 in io.open(p, encoding="utf-8"):
                    m = re.match(r'\{"id":\s*"S13R0*(\d+)",\s*"이름":\s*"비유동자산\s*합계"', 줄)
                    if m:
                        v = int(m.group(1))
                        break
            except OSError:
                pass
        _줄명세이름표[k] = v
    return _줄명세이름표[k]


def _약정상대방(k):
    """고침 33회(코웨이 34). 약정 표 장부금액 칸 이름이 거래상대방 칸(판단값 `넘긴몫엔진안읽음.약정상대방머리` 로 시작)이면 상대방 이름, 아니면 None."""
    머 = [w for w in (_엔진안읽음설정().get("약정상대방머리") or []) if isinstance(w, str) and w]
    t = re.sub(r"\s+", "", "%s" % (k or ""))
    w = next((w for w in sorted(머, key=len, reverse=True) if t.startswith(w)), None)
    return (t[len(w):].lstrip(":·") or "이름 모름") if w else None


def _약정유형글(k):
    """약정 표 칸 이름을 글로. 거래상대방 칸이면 「유형 칸 없음, 거래상대방 「…」」, 아니면 「「유형」」."""
    상 = _약정상대방(k)
    return ("유형 칸 없음, 거래상대방 「%s」" % 상) if 상 else "「%s」" % k


def _안읽거절글(번, 이름, y, 분="운전자본", 적=None, 기간=""):
    """엔진이 소비처를 읽지 않는 행의 사유 거절 글(가정 소비처를 고치라는 안내 대신).
    적 = 가정 소비처에 적은 다른 분류. 있으면 어떤 사유로도 닫지 않는다(스위치 줄의 「적은 분류가 엔진에 닿지 않는다」 와 같은 판단).
    기간 = `_보정기간글` 이 지은 기간마다 옮길 몫 글(판정 17회차 O17-2)."""
    if 적:
        머 = ("13번 %s %s 9번이 회전일수(%s)로 굴려 엔진이 가정 `소비처.%s` 의 분류(「%s」)를 읽지 않는다. 적은 분류가 엔진에 닿지 않는다. "
             "사유로는 닫지 않습니다. 가정 `소비처.%s` %s 지우거나 「%s」%s 고치고 다시 돌린다"
             % (번, _은는수(번), _회전칸글(y), 번, 적, 번, _을를수(번), 분, _으로(분)))
    else:
        머 = ("13번 %s %s 9번이 회전일수(%s)로 굴려 엔진이 가정 `소비처.%s` %s 읽지 않는다. 사유나 소비처로 분류를 바꿔도 값은 바뀌지 않는다. "
             "지금 분류를 그대로 둘 때는 「%s%s 둔다」 와 까닭을 적는다" % (번, _은는수(번), _회전칸글(y), 번, _을를수(번), 분, _으로(분)))
    return ("%s. 그 몫을 옮기려면 원천 보정으로 다른 행에 나누도록 가정을 고치고 다시 돌린다. %s%s"
            % (머, 보정회전글 % (_회전칸글(y), 번, (이름 or "").strip()), 기간))


def _안닿음줄글(번, 이름, y, 적, 분="운전자본", 기간="", 칸말=None):
    """판정 17회차 O17-1 · D17-1 · 한섬 C · J17-5. 엔진이 소비처를 읽지 않는 행에 기본과 다른 분류를 적은 줄(`엔진안닿음:<행>`)의 글.
    회전일수 가정 번호는 `_엔진안읽는칸` 이 엔진 코드(못 읽으면 판단값)에서 읽은 것이다."""
    try:
        a = "A-%d" % int(y.get("가정"))
    except (TypeError, ValueError, AttributeError):
        a = "회전일수 가정"
    c = (적 or " ")[-1]
    을 = "을" if ("가" <= c <= "힣" and (ord(c) - 0xAC00) % 28) else "를"
    곳 = ("%s에" % 칸말) if 칸말 else "가정 소비처에"         # 고침 33회. 원천근거 넷째 칸에 적은 분류는 그 칸 이름을 적는다
    return ("13번 %s %s 「%s」 %s 적었다. 이 행은 9번 회전일수(%s)로 굴려 분류가 엔진에 닿지 않는다. 워크북 13번에는 적은 분류가 보이나 "
            "값은 그대로다. 가정 칸을 비우거나 기본(「%s」)으로 되돌린다. 금액을 옮기려면 원천 보정 길을 따른다. %s%s"
            % (번, 곳, 적, 을, a, 분, 보정회전글 % (_회전칸글(y), 번, (이름 or "").strip()), 기간))


def _안닿음거절글(번, 분="운전자본", 칸말=None):
    """`엔진안닿음:<행>` 줄에 사유나 확인을 적었을 때의 거절 글(어떤 사유 · 확인으로도 닫지 않는다)."""
    곳 = ("%s의 분류를" % 칸말) if 칸말 else ("가정 `소비처.%s` %s" % (번, _을를수(번)))
    return ("이 줄은 사유나 확인으로 닫지 않는다. 13번 %s %s 엔진이 %s 읽지 않아 적은 분류가 값에 닿지 않는다. "
            "가정 칸을 비우거나 「%s」%s 고치고 다시 돌리면 이 줄이 사라진다" % (번, _은는수(번), 곳, 분, _으로(분)))


def 사이미실행까닭(가정, 폴더):
    """미국시험 4회차 새 결함 1. 이월 판(재무기준일 ≠ 평가기준일)인데 `<폴더>/사이자본거래.json` 이 없거나 꼴이 아니거나 날짜 둘이 가정과 다르면
    그 까닭 글, 아니면 None(F = T · 날짜를 못 읽음 포함). 자체검사 · 납품관문도 이 함수를 쓴다."""
    try:
        import 기준일 as _기                                        # noqa: PLC0415
        F, T = _기.재무기준일(가정).isoformat(), _기.평가기준일(가정).isoformat()
    except Exception:                                              # noqa: BLE001
        return None
    if F == T:
        return None
    d = _읽기(os.path.join(폴더, "사이자본거래.json"))
    if not isinstance(d, dict) or d.get("형식") != "사이자본거래/1":
        return "재무기준일 %s 와 평가기준일 %s 가 다른데 `_raw/사이자본거래.json` 이 없다" % (F, T)
    if d.get("재무기준일") != F or d.get("평가기준일") != T:
        return ("`_raw/사이자본거래.json` 의 날짜(%s · %s)가 가정(%s · %s)과 다르다(가정보다 낡은 파일)"
                % (d.get("재무기준일"), d.get("평가기준일"), F, T))
    return _사이옛산출(d)


def _사이옛산출(d):
    """미국 고침 16회(미국시험 16 새 2). 미국 산출이 옛 키트로 지은 판(F앞값 · 사이문서 따위 없음)이면 까닭 글(`사이자본거래.옛산출까닭`), 아니면 None."""
    try:
        import 사이자본거래 as _사이                                  # noqa: PLC0415
        return _사이.옛산출까닭(d)
    except Exception:                                              # noqa: BLE001
        return None


def 사이미실행길(가정이름=None):
    """`사이미실행` 을 닫는 길(도구를 돌리는 명령)."""
    g = 가정이름 or "<가정>"
    return ("`python 스크립트/회차실행.py 돌기 --가정 %s --단계 사이,사이채움`(또는 `python 스크립트/사이자본거래.py --가정 %s --raw _raw` 뒤 "
            "`python 스크립트/공시채움.py %s --적기`). 그 뒤 자체검사 · 넘긴몫을 다시 돌린다" % (g, g, g))


def _사이확인불가줄(가정, 폴더, 앞줄=None, 옛봄=False):
    """us3 NIKE 133 · Adobe 132 · 135. `_raw/사이자본거래.json` 의 확인 불가가 닿은 13번 131~135 칸 가운데 사람이 닫지 않은 칸마다 critical 줄 하나
    (키 `사이확인불가:<번호>`). 빈칸 · 도구 0 은 엔진이 0 으로 읽어 이월 다리에서 그 거래가 빠진다. 판정은 `사이자본거래.열린칸`(공시채움 ⑦ · 자체검사와 같다).
    어떤 사유 · 확인으로도 닫지 않고(`엔진안닿음` 칸에 거절 글), 기준일 열에 값을 적고 원천근거 셋째 칸을 「사람 확인」 · 「없음 확인」 으로 적으면 사라진다.
    앞줄(이미 모은 줄)에 같은 칸의 자체검사 경보 줄이 있으면 빼서 한 줄로 보인다(자체검사 관문은 그 경보를 따로 센다)."""
    p = os.path.join(폴더, "사이자본거래.json")
    미실행 = 사이미실행까닭(가정, 폴더)
    옛 = _사이옛산출(_읽기(p)) if 미실행 else None
    if 미실행 and 옛 and not 옛봄:
        # 미국 고침 16회(미국시험 16 새 2). 날짜는 맞는데 옛 키트로 지은 산출이다. 다시 돌리라는 줄을 세우고(관문이 막는다) 나머지 줄도 그대로 본다
        길 = 사이미실행길()
        if 앞줄 is not None:
            앞줄[:] = [x for x in 앞줄 if not ("%s" % x.get("출처") or "").startswith("자체검사") or "사이 자본거래를 확인하지 않았다" not in ("%s" % x.get("글"))]
        옛줄 = [{"키": "사이미실행", "출처": "사이자본거래", "종류": "critical", "번호": None,
                "글": "사이 자본거래 산출이 옛 판이다: %s. 닫는 길: %s" % (옛, 길),
                "상태": "미결", "닫힘까닭": None, "엔진안닿음": "이 줄은 사유나 확인으로 닫지 않는다. 닫는 길: %s" % 길, "닫는길": 길}]
        return 옛줄 + _사이확인불가줄(가정, 폴더, 앞줄, 옛봄=True)
    if 미실행 and not 옛봄:                                        # 미국시험 4회차 새 결함 1. F ≠ T 인데 사이 파일이 없거나 낡았다
        길 = 사이미실행길()
        if 앞줄 is not None:                                       # 같은 뜻의 자체검사 경보 줄은 빼서 한 줄로 보인다(자체검사 관문은 따로 센다)
            앞줄[:] = [x for x in 앞줄 if not ("%s" % x.get("출처") or "").startswith("자체검사") or "사이 자본거래를 확인하지 않았다" not in ("%s" % x.get("글"))]
        return [{"키": "사이미실행", "출처": "사이자본거래", "종류": "critical", "번호": None,
                 "글": "사이 자본거래를 확인하지 않았다: %s. 엔진은 13번 131~135 빈칸을 0 으로 읽어 (재무기준일, 평가기준일] 배당 · 자기주식 · 발행이 "
                       "이월 다리에서 빠진다. 닫는 길: %s" % (미실행, 길),
                 "상태": "미결", "닫힘까닭": None, "엔진안닿음": "이 줄은 사유나 확인으로 닫지 않는다. 닫는 길: %s" % 길, "닫는길": 길}]
    if not os.path.exists(p):
        return []
    try:
        import 사이자본거래 as _사이                                  # noqa: PLC0415
        _산 = _읽기(p)
        열린 = _사이.열린칸(가정, _산)
        닫값 = _사이.닫힘값경보(가정, _산)                        # 고침 48회 Y34-3. 판정은 그 함수 한 곳(값 · 닫힘은 그대로)
    except Exception as e:                                         # noqa: BLE001
        return [{"키": "사이확인불가:못읽음", "출처": "사이자본거래", "종류": "critical", "번호": None,
                 "글": "사이 자본거래 확인 불가를 읽지 못했다(%s: %s). `_raw/사이자본거래.json` 을 다시 짓는다" % (type(e).__name__, ("%s" % e)[:120]),
                 "상태": "미결", "닫힘까닭": None, "엔진안닿음": "이 줄은 사유나 확인으로 닫지 않는다. 사이자본거래.json 을 다시 지어 읽히게 한다"}]
    낸 = []
    for y in 열린:
        거절 = "이 줄은 사유나 확인으로 닫지 않는다. 닫는 길: %s" % y["닫는길"]
        낸.append({"키": "사이확인불가:%s" % y["번호"], "출처": "사이자본거래", "종류": "critical", "번호": y["번호"],
                  # 미국 고침 14회. 손으로 바꾼 칸(`손바뀜`)은 머리 글이 다르다(`사이자본거래.열린칸머리`, 자체검사 ⑳ 과 같은 글)
                  # 미국 고침 15회(미국시험 15 새 9). 지금 글 · 엔진 글은 `사이자본거래.열린칸지금`(자체검사 ⑳ 과 같은 글)
                  "글": "%s%s(기준일 열 %s, 지금 %s). %s. "
                        "닫는 길: %s. 까닭: %s" % ((_사이.열린칸머리(y), y["이름"], y["열"]) + _사이.열린칸지금(y)
                                                  + (y["닫는길"], y["까닭"][:300])),
                  "상태": "미결", "닫힘까닭": None, "엔진안닿음": 거절, "닫는길": y["닫는길"]})
    if 앞줄 is not None and 낸:
        같은글 = tuple(_사이.열린칸머리(y) for y in 열린)
        앞줄[:] = [x for x in 앞줄 if not ("%s" % x.get("출처") or "").startswith("자체검사") or not any(g in ("%s" % x.get("글")) for g in 같은글)]
    # 고침 48회 Y34-3(us12 Coca-Cola). 사람이 닫은 13번 131~135 값이 F 전 누계와 같거나 닫는 글 기간이 재무기준일 이하인 칸(`사이자본거래.닫힘값경보`)마다
    # critical 줄 하나(키 `사이닫힘값:<번호>:<값>`, 값이 바뀌면 다시 열린다). 닫힘은 막지 않으니 이 줄은 `--사유` 로 닫는다(사유 판별은 다른 줄과 같다).
    # 같은 칸의 자체검사 ⑳ 경보 줄은 빼서 한 줄로 보인다(자체검사는 이 줄의 사유를 읽어 목록으로 내린다)
    닫낸 = []
    for y in 닫값:
        키 = 사이닫힘값키(y)
        길 = ("기준일 열 값을 (재무기준일, 평가기준일] 사이 값으로 고치거나, 그 값이 맞으면 `--사유 %s \"까닭(출처와 그 기간)\"` 으로 닫는다" % 키)
        닫낸.append({"키": 키, "출처": "사이자본거래", "종류": "critical", "번호": y["번호"],
                    "글": "사람이 닫은 사이 자본거래 값이 (재무기준일, 평가기준일] 값이 아닐 수 있다: 13번 %s %s(기준일 열 %s, 값 %s). %s. 닫는 길: %s"
                          % (y["번호"], y["이름"], y["열"], "{:,.10g}".format(y["값"]), y["까닭"][:300], 길),
                    "상태": "미결", "닫힘까닭": None, "닫는길": 길,
                    "사이기간": [y.get("재무기준일"), y.get("평가기준일")]})   # 미국 고침 14회. 사유 판별(`사이자본거래.닫힘사유까닭`)이 쓴다
    if 앞줄 is not None and 닫낸:
        같은글 = tuple("사람이 닫은 사이 자본거래 값이 (재무기준일, 평가기준일] 값이 아닐 수 있다: 13번 %s " % y["번호"] for y in 닫값)
        앞줄[:] = [x for x in 앞줄 if not ("%s" % x.get("출처") or "").startswith("자체검사") or not any(g in ("%s" % x.get("글")) for g in 같은글)]
    return 낸 + 닫낸


def 사이닫힘값키(y):
    """고침 48회 Y34-3. 닫힘값경보 한 칸(`사이자본거래.닫힘값경보` 의 줄)의 넘긴몫 키. 번호와 값에 묶는다(값을 고치면 새 키라 사유를 다시 단다).
    자체검사 ⑳ 이 같은 키로 장부의 사유를 찾는다."""
    v = y.get("값")
    return "사이닫힘값:%s:%s" % (y.get("번호"), "{:.10g}".format(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v)


def _엔진안닿음줄(가정, 조립, 안읽분, 스위치물음행=None):
    """판정 17회차 O17-1 · D17-1 · 한섬 C · J17-5. 엔진이 소비처를 읽지 않는 행(`_엔진안읽는행`)마다, 원천 물음 줄이 있든 없든,
    가정 `소비처` 가 비지 않고 기본 분류(판단값 `넘긴몫엔진안읽음.분류`)와 다르면 줄 하나를 낸다. 키 `엔진안닿음:<행>`, 줄 칸 `엔진안닿음: true`.
    어떤 사유 · 확인으로도 닫지 않고(`_닫음까닭엔진`), 가정 칸을 비우거나 기본으로 되돌리면 줄이 사라진다."""
    소 = 가정.get("소비처") if isinstance(가정.get("소비처"), dict) else {}
    칸 = _엔진안읽는칸(None, 가정)
    물이름 = {}
    태그 = (조립 or {}).get("태그") if isinstance((조립 or {}).get("태그"), dict) else {}
    for q in ((조립 or {}).get("물음") or []) if isinstance(조립, dict) else []:
        if isinstance(q, dict) and q.get("번호") is not None and q.get("이름"):
            물이름.setdefault("%s" % q["번호"], ("%s" % q["이름"]).strip())
    낸 = []
    for 번 in sorted(_엔진안읽는행(None, 가정), key=lambda n: int(n) if n.isdigit() else 0):
        c = _칸분류글(가정, 번, 안읽분)                         # 고침 33회(R19-1). 소비처가 없으면 원천근거 넷째 칸(엔진 · 붓기와 같은 길)
        v = c["글"]
        칸말 = c["칸글"] if c["출처"] == "원천근거[3]" else None
        # 고침 32회. 칸 글이 분류 이름과 정확히 같을 때만 선다(앞머리로 읽지 않는다). 정확히 같지 않은 글은 `분류칸글:<행>` 줄 하나가 맡는다
        if not v or not _분류칸정확(v) or v == 안읽분:
            continue
        y = 칸.get(번) or {}
        이름 = 물이름.get(번)
        if not 이름:
            t = 태그.get(번)
            m = re.search(r"\(([^()]+)\)\s*$", "%s" % (t[0] if isinstance(t, list) and t else (t or "")))
            이름 = m.group(1).strip() if m else ""
        # 고침 34회(판정 20회차 에스원). 출처 칸은 분류를 적은 칸(원천근거 넷째 칸이면 그 칸), `칸` 은 관문 안내가 행마다 적는 칸 이름
        낸.append({"키": "엔진안닿음:%s" % 번, "출처": c["칸글"], "종류": "엔진 안 닿음", "번호": 번, "칸": c["칸말"],
                  "글": _안닿음줄글(번, 이름, y, v[:30], 안읽분, _보정기간글(조립, 이름, 가정, 번), 칸말), "상태": "미결", "닫힘까닭": None,
                  "엔진안닿음": True, "엔진안닿음글": _안닿음거절글(번, 안읽분, 칸말)})
    # 고침 34회(판정 20회차 K1). 9번 회전일수 행 밖에서 엔진이 분류 칸을 읽지 않는 행(`_엔진밖칸`). 칸 글이 분류 이름과 정확히 같고
    # 엔진이 그 행을 쓰는 갈래(기본)와 다르면 선다. 원천 물음 스위치 줄이 같은 행을 맡으면(그 줄이 「적은 분류가 엔진에 닿지 않는다」 를 싣고 닫지 않음) 서지 않는다
    밖 = _엔진밖칸(None, 가정)
    for 번 in sorted(_엔진안읽는행(None, 가정, 넓게=True) - _엔진안읽는행(None, 가정), key=lambda n: int(n) if n.isdigit() else 0):
        y = 밖.get(번) or {}
        if 번 in (스위치물음행 or set()):
            continue
        c = _칸분류글(가정, 번, 안읽분)
        v = c["글"]
        if not v:
            # 고침 35회(판정 21회차 K21-1). 스위치 · 구조 값이 갈래를 정하는 행의 칸이 비면 워크북 13번에는 붓기가 쓴 다른 칸 글이나 스캐폴드 기본이 보인다.
            # 보이는 글이 지금 스위치 · 구조 값의 갈래와 다르면 줄을 세운다(15번 I-28 은 빈 칸을 세지 않고, 글이 있는 칸은 그 갈래와 견준다)
            보 = c["워크북"] if c["워크북"] is not None else c.get("워크북기본")
            기 = y.get("기본")
            if (y.get("스위치") or y.get("구조")) and 기 and isinstance(보, str) and 보.strip() and 보 != 기:
                낸.append({"키": "엔진안닿음:%s" % 번, "출처": "가정 소비처", "종류": "엔진 안 닿음", "번호": 번, "칸": "가정 `소비처.%s`" % 번,
                          "글": _밖빈줄글(번, y, _값보기(보), c), "상태": "미결", "닫힘까닭": None,
                          "엔진안닿음": True, "엔진안닿음글": _밖빈거절글(번, y, _값보기(보))})
            continue
        if not _분류칸정확(v) or v == y.get("기본"):
            continue
        칸말 = c["칸글"] if c["출처"] == "원천근거[3]" else None
        낸.append({"키": "엔진안닿음:%s" % 번, "출처": c["칸글"], "종류": "엔진 안 닿음", "번호": 번, "칸": c["칸말"],
                  "글": _밖줄글(번, y, v[:30], 칸말), "상태": "미결", "닫힘까닭": None,
                  "엔진안닿음": True, "엔진안닿음글": _밖거절글(번, y, 칸말)})
    return 낸


def _밖되돌림(y, 거절=False):
    """고침 35회(판정 21회차 K21-1). `_엔진밖칸` 행을 닫는 칸 값 안내. 칸을 비우면 워크북 13번에 스캐폴드 기본이 보이므로
    스캐폴드 기본이 없거나 지금 갈래와 같을 때만 「비운다」 를 안내한다. 스위치 · 구조 값이 갈래를 정하는 행은 그 갈래를 적거나 스위치 · 구조 값을 바꾸는 길을 적는다."""
    기, 스캐 = y.get("기본"), y.get("스캐폴드")
    if y.get("구조키") == "기타미사용":
        # 고침 36회(G22-1). 사람이 정할 몫: 운전자본으로 둘지(구조 값을 바꿈, 값이 바뀜) 이 행을 뺄지(분류 칸에 적음, 값 그대로)
        return ("운전자본으로 두려면 가정 구조.운전자본.기타 를 「사용」%s 바꾸고(값이 바뀐다), 이 행을 빼는 것이 맞으면 가정 `소비처` 칸에 「%s」%s 적%s"
                % (_으로("사용"), 기 or "명시적 제외", _조사(기 or "명시적 제외", "을", "를"), "고" if 거절 else "는다(값 그대로). 어느 쪽인지는 사람이 정한다"))
    비움 = 스캐 in (None, 기)
    if 기 and 비움:
        글 = ("가정 칸을 비우거나 「%s」%s 고치고" % (기, _으로(기))) if 거절 else "가정 칸을 비우거나 기본(「%s」)으로 되돌린다" % 기
    elif 기:
        글 = ("가정 `소비처` 칸에 「%s」%s 적고" % (기, _조사(기, "을", "를"))) if 거절 else (
            "가정 `소비처` 칸에 「%s」%s 적는다(칸을 비우면 워크북 13번에 스캐폴드 기본 「%s」%s 보여 15번 I-28 이 막는다)" % (기, _조사(기, "을", "를"), 스캐, _조사(스캐, "이", "가")))
    else:
        글 = "가정 칸을 비우고" if 거절 else "가정 칸을 비운다"
    if y.get("스위치"):
        글 += ("" if 거절 else ". 이 칸을 값에 닿게 하려면 스위치 「%s」 값을 바꾼다" % y["스위치"])
    elif y.get("구조"):
        글 += ("" if 거절 else ". 이 칸을 값에 닿게 하려면 가정 %s 값을 바꾼다" % y["구조"].split(" ")[0])
    return 글


def _기타없음글(번, y, 보, 칸말=None, 빈=False, 거절=False):
    """고침 36회(판정 22회차 G22-1 · M22-1). 구조.운전자본.기타 「미사용」 으로 9번 13 이 서지 않아 운전자본 갈래 행이 어디에도 닿지 않는 줄의 글.
    15번 I-28 은 이 어긋남을 세지 않는다(워크북도 9번 13 을 짓지 않아 「운전자본」 을 맞다고 본다). 보존 어긋남은 자체검사 ㉑ 이 본다."""
    곳 = "가정 소비처 칸이 비어 워크북 13번에 스캐폴드 기본" if 빈 else ("%s에 적은" % 칸말 if 칸말 else "가정 소비처에 적은")
    if 거절:
        return ("이 줄은 사유나 확인으로 닫지 않는다. 13번 %s %s %s 「%s」%s 보이나 %s. %s 다시 돌리면 이 줄이 사라진다"
                % (번, _은는수(번), 곳, 보, _조사(보, "이", "가"), _밖읽곳글(y), _밖되돌림(y, 거절=True)))
    return ("13번 %s %s%s 「%s」%s 보인다. %s(15번 I-28 은 이 어긋남을 세지 않음). %s"
            % (번, ("%s " % y["이름"]) if y.get("이름") else "", 곳, 보, _조사(보, "이", "가"), _밖읽곳글(y), _밖되돌림(y)))


def _밖빈줄글(번, y, 보, c):
    """고침 35회(판정 21회차 K21-1). 스위치 · 구조 행의 칸이 비어 워크북 13번에 다른 글이 보이는 `엔진안닿음:<행>` 줄의 글."""
    if y.get("구조키") == "기타미사용":
        return _기타없음글(번, y, 보, 빈=True)
    곳 = ("%s의 글" % c["워크북칸글"]) if c.get("워크북") is not None else "스캐폴드 기본"
    return ("13번 %s %s가정 소비처 칸이 비어 워크북 13번에는 %s 「%s」%s 보인다. 엔진은 이 행의 분류 칸을 읽지 않고(%s) 「%s」 갈래로 쓴다. "
            "워크북에 보이는 분류와 엔진이 쓰는 갈래가 다르다(15번 I-28 이 막는다). %s"
            % (번, ("%s " % y["이름"]) if y.get("이름") else "", 곳, 보, _조사(보, "이", "가"), _밖읽곳글(y), y.get("기본"), _밖되돌림(y)))


def _밖빈거절글(번, y, 보):
    if y.get("구조키") == "기타미사용":
        return _기타없음글(번, y, 보, 빈=True, 거절=True)
    return ("이 줄은 사유나 확인으로 닫지 않는다. 13번 %s %s 분류 칸이 비어 워크북 13번에 「%s」%s 보이나 엔진은 「%s」 갈래로 쓴다(%s). %s 다시 돌리면 이 줄이 사라진다"
            % (번, _은는수(번), 보, _조사(보, "이", "가"), y.get("기본"), _밖읽곳글(y), _밖되돌림(y, 거절=True)))


def _밖줄글(번, y, 적, 칸말=None):
    """고침 34회(판정 20회차 K1). `_엔진밖칸` 행에 기본과 다른 분류를 적은 `엔진안닿음:<행>` 줄의 글."""
    if y.get("구조키") == "기타미사용":
        return _기타없음글(번, y, 적, 칸말)
    곳 = ("%s에" % 칸말) if 칸말 else "가정 소비처에"
    되 = _밖되돌림(y) if (y.get("기본") or y.get("스위치") or y.get("구조")) else "가정 칸을 비운다(소비처면 키째 지운다)"
    return ("13번 %s %s%s 「%s」%s 적었다. 이 행은 엔진이 분류 칸을 읽지 않는다(%s). 워크북 13번에는 적은 분류가 보이나 값은 그대로다. %s"
            % (번, ("%s " % y["이름"]) if y.get("이름") else "", 곳, 적, _조사(적, "을", "를"), _밖읽곳글(y), 되))


def _밖거절글(번, y, 칸말=None):
    """고침 34회(판정 20회차 K1). `_엔진밖칸` 행의 `엔진안닿음:<행>` 줄 거절 글."""
    if y.get("구조키") == "기타미사용":
        return _기타없음글(번, y, "운전자본", 칸말, 거절=True)
    곳 =("%s의 분류를" % 칸말) if 칸말 else ("가정 `소비처.%s` %s" % (번, _을를수(번)))
    되 = _밖되돌림(y, 거절=True) if (y.get("기본") or y.get("스위치") or y.get("구조")) else "가정 칸을 비우고(소비처면 키째 지움)"
    return ("이 줄은 사유나 확인으로 닫지 않는다. 13번 %s %s 엔진이 %s 읽지 않아(%s) 적은 분류가 값에 닿지 않는다. %s 다시 돌리면 이 줄이 사라진다"
            % (번, _은는수(번), 곳, _밖읽곳글(y), 되))


def _안읽후보표지(줄, 조립, 안읽표):
    """판정 17회차(대한유화 1616597898). 기타 계열 분류 줄(판단값 `넘긴몫엔진안읽음.기타계열꼴`)이 원천 조립 `기타후보` 로 올린 계정 가운데
    엔진이 소비처를 읽지 않는 행(태그로 13번 행을 찾는다)에 든 것에 「분류로는 값이 바뀌지 않는다. 회전일수로 굴린다」 표지를 `안읽후보` 칸에 단다.
    글에는 `장부짓기` 가 묶기 뒤에 끝에 붙인다(키 · 정규키 · 뿌리 · 무게를 바꾸지 않는다)."""
    꼴들 = [w for w in (_엔진안읽음설정().get("기타계열꼴") or []) if isinstance(w, str) and w]
    if not (꼴들 and 안읽표 and isinstance(조립, dict)):
        return
    태그 = 조립.get("태그") if isinstance(조립.get("태그"), dict) else {}
    행태그 = {}
    for n, ts in 태그.items():
        for t in (ts if isinstance(ts, list) else [ts]):
            if isinstance(t, str) and t.split():
                행태그.setdefault(t.split()[0], "%s" % n)
    후 = []
    for y in 조립.get("기타후보") or []:
        n = 행태그.get("%s" % (y.get("태그") or "")) if isinstance(y, dict) else None
        if n in 안읽표:
            후.append("%s %s(13번 %s 자리)" % (("%s" % (y.get("계정명") or "")).strip(), _억글(abs(y["금액"])) if _수(y.get("금액")) else "금액 모름", n))
    if not 후:
        return
    가 = " · ".join(sorted({"가정 %s" % 안읽표[n]["가정"] for n in 안읽표 if any("13번 %s 자리" % n in h for h in 후) and 안읽표[n].get("가정")}))
    표 = (" (후보 가운데 %s 는 엔진이 소비처를 읽지 않는 행이다. 분류로는 값이 바뀌지 않는다. 회전일수로 굴린다%s)"
          % (" · ".join(후), ("(%s)" % 가) if 가 else ""))
    for x in 줄:
        글 = "%s" % (x.get("글") or "")
        for 꼴 in 꼴들:
            try:
                맞 = re.search(꼴, 글)
            except re.error:
                맞 = None
            if 맞:
                x["안읽후보"] = 표
                break


def _안읽후보덧(줄):
    """`_안읽후보표지` 가 단 표지를 글 끝에 붙인다(한 번만)."""
    for x in 줄:
        표 = x.get("안읽후보")
        if 표 and 표 not in ("%s" % (x.get("글") or "")):
            x["글"] = "%s%s" % (x.get("글") or "", 표)


def _값물음설정():
    v = (정렬설정()[1] or {}).get("값물음")
    return v if isinstance(v, dict) else {}


def _값물음(글):
    """고침 44회(미국시험 9 새 결함 6). 원천 물음 글이 값도 묻는 꼴(판단값 `넘긴몫사유.값물음.물음꼴`)인가."""
    꼴 = _값물음설정().get("물음꼴")
    try:
        return bool(isinstance(꼴, str) and 꼴 and re.search(꼴, "%s" % (글 or "")))
    except re.error:
        return False


def _값사유(사유):
    """고침 44회. 사유에 값 말(`값물음.값말꼴`)이나 값 수(`값수꼴`)가 있는가."""
    설 = _값물음설정()
    s = "%s" % (사유 or "")
    try:
        return any(isinstance(설.get(k), str) and 설[k] and re.search(설[k], s) for k in ("값말꼴", "값수꼴"))
    except re.error:
        return False


def _의견값물음(x):
    """고침 46회(판정 32회차 V32-5). 줄 x 가 값을 묻는 검토 의견(종류가 판단값 `넘긴몫사유.값물음.의견종류` 가운데 하나이고 글이 `물음꼴` 에 맞음)인가."""
    종 = _값물음설정().get("의견종류")
    return bool(isinstance(종, list) and (x or {}).get("종류") in 종 and _값물음((x or {}).get("글")))


def _의견금액만(사유, x):
    """고침 47회(판정 33회차 X33-5). 값을 묻는 검토 의견 줄(또는 이중 반영 · 두 번 셈을 말한 사유, 판단값 `넘긴몫사유.값물음.이중말꼴`, 부정 `이중없음꼴` 은 뺌)의 사유가 금액(`값수꼴`)만 적고
    어디서 뺐는지(`의견값말꼴` · `값사유가림꼴` · `어디꼴`, 「매출 · EBIT 에서 뺐다 · EBIT 에 넣지 않았다」)가 없으면 까닭경보 조각 하나. 없으면 빈 목록."""
    설 = _값물음설정()
    s = _값사유글(사유)
    try:
        if not (_의견값물음(x) or (re.search(설.get("이중말꼴") or "(?!)", s) and not re.search(설.get("이중없음꼴") or "(?!)", s))):
            return []
        금 = re.search(설.get("값수꼴") or "(?!)", re.sub(r"(?<![A-Za-z0-9])[A-Z]{1,3}-\d{1,4}(?![\d,.])", lambda m: " " * len(m.group(0)), s))
        if not 금:                                      # 고침 48회(판정 34회차 경보 글 표기). 검토 번호 「R-165」 는 금액이 아니다
            return []
        for 꼴 in [설.get("의견값말꼴"), 설.get("어디꼴")] + list(설.get("값사유가림꼴") or []):
            if isinstance(꼴, str) and 꼴 and re.search(꼴, s):
                return []
    except re.error:
        return []
    return ["금액 「%s」 만 적고 어디서 뺐는지(예: 매출 · EBIT 에서 뺐다)가 없음" % 금.group(0).strip()]


def _값사유글(사유):
    """고침 46회(V32-5). 값 사유 판별 앞에 문서 번호 · 연도(판단값 `넘긴몫사유.값물음.값아닌꼴`, 「사업보고서 2025 주석 7」)를 걷은 글."""
    s = "%s" % (사유 or "")
    for 꼴 in _값물음설정().get("값아닌꼴") or []:
        try:
            if isinstance(꼴, str) and 꼴:
                s = re.sub(꼴, " ", s)
        except re.error:
            continue
    return s


def _닫음까닭엔진(사유, 설, x, 확인=None, 장부=False):
    """`닫음까닭` 앞뒤의 엔진 안 읽음 처리. 소비처에 엔진이 읽는 갈래와 다른 분류를 적은 행(`엔진안닿음`)은 어떤 사유로도 닫지 않는다.
    그 밖의 거절 글이 가정 소비처를 고치라고 하면 엔진이 읽지 않으니 `엔진안읽음` 글로 바꾼다."""
    if (x or {}).get("분류칸글") is True:
        # 고침 32회(판정 18회차 H18-1). `분류칸글:<행>` 줄은 어떤 사유 · 확인으로도 닫지 않는다. 칸에 분류 이름 하나만 적으면 사라진다
        return x.get("분류칸글글") or "이 줄은 사유나 확인으로 닫지 않는다. 가정 소비처 칸에 분류 이름 하나만 적고 다시 돌린다"
    if (x or {}).get("엔진안닿음"):
        # 고침 31회. engine-31 의 `엔진안닿음:<행>` 줄은 칸이 참(글은 `엔진안닿음글`). 어떤 사유 · 확인으로도 닫지 않는다
        v = x["엔진안닿음"]
        return v if isinstance(v, str) else (x.get("엔진안닿음글") or
            "적은 분류가 엔진에 닿지 않는 줄입니다. 어떤 사유 · 확인으로도 닫지 않는다. 가정 칸을 엔진이 읽는 분류로 되돌리고 다시 돌린다")
    if ("%s" % (x or {}).get("키") or "").startswith("사이닫힘값:") and isinstance((x or {}).get("사이기간"), list) and len(x["사이기간"]) == 2:
        # 미국 고침 14회(미국시험 14 새 4). 사이닫힘값 줄의 사유가 재무기준일 이하 기간만 적었으면 닫지 않는다(판정은 사이자본거래.닫힘사유까닭 한 곳)
        try:
            import 사이자본거래 as _사이                          # noqa: PLC0415
            까0 = _사이.닫힘사유까닭(사유, x["사이기간"][0], x["사이기간"][1])
        except Exception:                                   # noqa: BLE001
            까0 = None
        if 까0:
            return 까0
    까 = 닫음까닭(사유, 설, x, 확인, 장부)
    if 까 and "The reason states no decision" in 까:
        결글 = _원천물음결정글(사유, x)                      # 미국시험 14회 새 9. 「Added to row N」 · 「not put in any row」 는 원천 물음의 결정이다
        if 결글:
            까 = 닫음까닭(결글, 설, x, 확인, 장부)
    if not 까 and (x or {}).get("종류") == "원천 물음" and (x or {}).get("행상태"):
        까 = _원천물음행대조(사유, x)[0]                   # 미국시험 13회 새 3. 행 결정이 가정 13번 기준일 열과 어긋나면 닫지 않는다
    if not 까 and (x or {}).get("종류") == "원천 물음" and (x or {}).get("급변"):
        까 = _급변값대조(사유, x)                          # 미국시험 16회 새 7. 열간 급변 사유의 금액을 지금 행 값과 맞댄다
    if not 까 and _의견값물음(x) and not _값사유(_값사유글(사유)) and not re.search(_값물음설정().get("의견값말꼴") or "(?!)", "%s" % (사유 or "")):
        # 고침 46회(판정 32회차 V32-5). 검토 의견 줄도 이중 반영 · 겹침 · 두 번 셈을 말하면 값 물음이다. 분류만 적은 사유로 닫지 않는다
        return ("이 검토 의견은 분류와 함께 값을 묻습니다(이중 반영 · 겹침, 판단값 `넘긴몫사유.값물음.의견종류`). 분류만 적은 사유로는 닫지 않습니다. "
                "두 번 서지 않게 무엇을 어디서 뺐는지 그 금액과 출처를 적습니다(예: 판매형 리스 이자수익 1,234억은 매출 · EBIT 에서 뺐다(사업보고서 주석 7))")
    if not 까 and (x or {}).get("종류") == "원천 물음" and ((x or {}).get("값물음") is True or _값물음((x or {}).get("글"))) and not _값사유(사유):
        # 고침 44회(미국시험 9 새 결함 6). 값도 묻는 원천 물음(지분법 상장 투자 시가)은 분류 낱말만으로 닫지 않는다
        return ("이 줄은 분류와 함께 값을 묻습니다(판단값 `넘긴몫사유.값물음`). 분류만 적은 사유로는 닫지 않습니다. "
                "둔 값(장부대로 · 시가 반영 따위)과 그 금액, 까닭을 적습니다(예: 장부 20,235 대로 둔다. 시가는 상장 투자만의 값이라 장부 전체와 견줄 수 없다)")
    if 까 and (x or {}).get("엔진안읽음") and "고치" in 까 and ("소비처" in 까 or "가정 칸" in 까) and 확인 is None and not _구조대상(설, x, 사유):
        return x["엔진안읽음"]
    return 까


# ── 고침 32회(판정 18회차 H18-1 · 대한유화 N18-3). 가정 소비처 칸 글이 분류 이름과 정확히 같지 않은 줄(`분류칸글:<행>`).
#    엔진(noa.분류낱말)은 칸 글의 앞머리만 읽어 「운전자본 아님 이자부부채」 를 운전자본으로 읽고, 분류 이름으로 시작하지 않는 글은 빈 분류(기본)로 읽는다.
#    워크북 13번에는 적은 글이 보이거나(분류 이름으로 시작하는 글) 스캐폴드 기본이 남는다(붓기). 엔진은 고치지 않고 이 줄로 묻는다


def _분류칸설정():
    """판단값 `넘긴몫분류칸`(자체검사문턱.json)의 값. 없으면 빈 사전."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫분류칸") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def _분류이름들():
    """분류 목록의 이름(엔진/noa.py `분류어`). 엔진을 못 읽으면 빈 튜플."""
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        return tuple(w for w in noa.분류어 if isinstance(w, str) and w)
    except Exception:                                       # noqa: BLE001
        return ()


def _분류칸정리(v):
    """칸 글을 NFC 로 맞추고 공백을 정리한 글(앞뒤를 걷고 안쪽 연이은 공백은 한 칸)."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", v)).strip() if isinstance(v, str) else ""


def _분류칸정확(v):
    """칸 글이 분류 이름 하나와 정확히 같은가. 엔진은 앞뒤 공백만 걷고 읽으므로 그 글이 정리한 글과도 같아야 한다
    (NFD 로 적었거나 안쪽 공백이 겹친 글은 엔진이 분류 이름으로 읽지 못한다)."""
    원 = v.strip() if isinstance(v, str) else ""
    return bool(원) and 원 == _분류칸정리(v) and 원 in _분류이름들()


def _분류칸행(n, 설=None):
    """13번 행 n 이 분류를 읽는 재무상태표 줄인가(판단값 `넘긴몫분류칸.행범위`. 붓기 `_분류낱말아님` 과 같은 범위)."""
    설 = 설 if 설 is not None else _분류칸설정()
    범 = 설.get("행범위") if isinstance(설.get("행범위"), list) else [[7, 59], [110, 111]]
    try:
        n = int(n)
    except (TypeError, ValueError):
        return False
    return any(isinstance(r, list) and len(r) == 2 and r[0] <= n <= r[1] for r in 범)


def _받침수(번):
    """행 번호(글)를 읽은 소리의 끝에 받침이 있는가. 일 · 삼 · 육 · 칠 · 팔, 끝이 0 이면(십 · 백 · 천 · 만 · 영) 받침."""
    t = re.sub(r"\D", "", "%s" % 번)
    return bool(t) and t[-1] in "013678"


def _은는수(번):
    return "은" if _받침수(번) else "는"


def _을를수(번):
    return "을" if _받침수(번) else "를"


def _조사(글, 받침, 없음):
    """글 끝 낱자의 받침에 맞춘 조사. 끝의 닫는 괄호 · 부호는 걷고 본다. 숫자는 읽는 소리, 그 밖(로마자 따위)은 받침 없음 꼴."""
    t = re.sub(r"[\s)\]」』>\"'.,·/]+$", "", "%s" % (글 or ""))
    c = t[-1:] or " "
    if c.isdigit():
        return 받침 if _받침수(t) else 없음
    return 받침 if ("가" <= c <= "힣" and (ord(c) - 0xAC00) % 28) else 없음


def _엔진읽는분류(가정, 번, 안읽분):
    """엔진이 13번 행 번 의 소비처 칸을 무엇으로 읽는지. (분류 이름 또는 None, 글 「엔진은 이 칸을 … 읽는다」).
    엔진 함수(noa.계정분류 · 분류어, 엔진이 소비처를 읽지 않는 행 목록)를 불러 얻는다. 규칙을 다시 쓰지 않는다."""
    if 번 in _엔진안읽는행(None, 가정):
        return 안읽분, "엔진은 이 칸을 「%s」%s 읽는다(9번이 회전일수로 굴려 칸 글을 읽지 않음)" % (안읽분, _으로(안읽분))
    밖 = _엔진밖칸(None, 가정).get("%s" % 번)
    if 밖 is not None:
        # 고침 34회(판정 20회차 K1). 엔진이 분류 칸을 읽지 않는 행(8번 영업자산 줄 · 리스 스위치 줄 · 합계 줄). 스위치 행은 스위치가 정한다
        기 = 밖.get("기본")
        return 기, "엔진은 이 칸의 분류를 읽지 않는다(%s%s)" % (_밖읽곳글(밖), (". 엔진이 쓰는 갈래는 「%s」" % 기) if 기 else "")
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        L = noa.계정분류(가정, int(번))
        이름 = next((w for w in noa.분류어 if L.startswith(w)), None) if L else None
    except Exception:                                       # noqa: BLE001
        return None, "엔진이 이 칸을 무엇으로 읽는지 모른다(엔진 모듈을 못 읽음)"
    if 이름:
        return 이름, "엔진은 이 칸을 「%s」%s 읽는다(칸 글의 앞머리만 읽음)" % (이름, _으로(이름))
    기 = _엔진기본분류(번)
    if 기:
        return 기, "엔진은 이 칸을 기본 분류 「%s」%s 읽는다(칸 글이 분류 이름으로 시작하지 않아 빈 분류로 읽음)" % (기, _으로(기))
    if _엔진분류자유(번):
        return None, "엔진은 이 칸을 빈 분류로 읽는다(칸 글이 분류 이름으로 시작하지 않음. 이 행 금액은 어디에도 안 닿음)"
    return None, "엔진은 이 행의 소비처 칸을 읽지 않는다"


def _분류칸글줄(가정, 안읽분):
    """가정의 13번 계정 분류 칸(엔진 · 붓기가 읽는 길: `소비처.<행>`, 그 키가 없으면 `원천근거.<행>` 넷째 칸. `_칸분류글`)마다
    글을 NFC · 공백 정리한 뒤 분류 이름과 정확히 같지 않으면 줄 하나를 낸다. 키 `분류칸글:<행>`, 줄 칸 `분류칸글: true`.
    어떤 사유 · 확인으로도 닫지 않고(`_닫음까닭엔진`), 칸에 분류 이름 하나만 적으면 사라진다.
    같은 칸의 `엔진안닿음:<행>` 줄은 칸 글이 분류 이름과 정확히 같을 때만 서므로 한 칸에 두 줄이 서지 않는다.
    고침 33회(판정 19회차 R19-1). `원천근거` 넷째 칸도 같은 줄로 본다. 칸 글 앞 탭 · 공백(워크북 LEFT 견줌이 깨짐), 워크북에 보이는 분류와
    엔진이 읽는 분류가 다른 칸(빈 `소비처` 가 `원천근거` 넷째 칸을 가림), 행 번호 꼴이 아닌 키(「030」, `분류칸키:<블록>.<키>`)도 줄을 세운다."""
    설 = _분류칸설정()
    이름들 = _분류이름들()
    if not 이름들:
        return []
    낸 = []
    넓행 = _엔진안읽는행(None, 가정, 넓게=True)
    for 번 in _분류칸행들(가정, 설):
        c = _칸분류글(가정, 번, 안읽분)
        v, 원 = c["글"], c["원글"]
        읽분, 읽글 = c["엔진"], c["엔진글"]
        칸말 = c["칸말"]
        거머 = "이 줄은 사유나 확인으로 닫지 않는다. "
        설까 = _분류칸줄설까(c, 이름들)
        if 설까 is None:
            continue
        if 설까 == "빈칸":
            # 고침 34회(판정 20회차 N20-1). 엔진이 읽는 칸이 비었거나(빈 글 · null · 공백뿐) 글이 아닌 값이다. 엔진은 빈 분류(기본)로 읽고
            # 붓기는 그 칸을 건너뛰어 다른 칸 글을 쓰거나 글이 아닌 값을 그대로 쓴다. 워크북에 보일 값이 분류 이름과 정확히 같지 않으면
            # 앞머리가 엔진 분류와 같아도 선다(「운전자본 아님 이자부부채」 는 워크북에 그 글이 보이고 엔진은 기본 운전자본)
            보 = c["워크북"]
            보글 = _값보기(보)
            엔글 = (읽글 if 번 in _엔진안읽는행(None, 가정, 넓게=True) else
                   ("엔진은 이 칸을 기본 분류 「%s」%s 읽는다" % (읽분, _으로(읽분))) if 읽분 else "엔진은 이 행을 빈 분류로 읽는다(이 행 금액은 어디에도 안 닿음)")
            다름 = ("분류 이름과 정확히 같지 않다" if not (isinstance(보, str) and 보 in 이름들) else
                   "엔진이 읽는 분류와 다르다")
            글 = ("13번 %s %s. %s. 워크북 13번에는 %s의 %s 「%s」%s 보이고 %s. 칸에 분류 이름 하나만 적는다(까닭은 `--사유`)"
                 % (번, _원값말(c, 번호=False), 엔글, c["워크북칸글"], "글" if isinstance(보, str) else "글이 아닌 값", 보글, _조사(보글, "이", "가"), 다름))
            if c.get("붓기멈춤"):
                # 고침 36회(판정 22회차 코웨이 ³⁰ 형제 줄). 붓기가 그 키에서 멈추면 워크북이 나오지 않는다. 「보인다」 고 적지 않는다
                글 = ("13번 %s %s. %s. %s. 가정 %s 키 「%s」 의 글 「%s」%s 엔진이 읽지 않는다. 키를 행 번호 꼴로 고친다(줄 분류칸키)"
                     % (번, _원값말(c, 번호=False), 엔글, c["워크북글"], c["붓기멈춤"][0], c["붓기멈춤"][1], 보글, _조사(보글, "은", "는")))
            거 = 거머 + ("13번 %s 의 분류 칸(%s)이 비었거나 글이 아니어서 엔진과 워크북이 다른 값을 읽는다(워크북 %s 「%s」). 엔진이 읽는 칸에 분류 이름 하나만(%s) "
                       "적거나, 빈 키 · 글이 아닌 값을 지우고 다시 돌리면 이 줄이 사라진다" % (번, 칸말, c["워크북칸글"], 보글, " · ".join(이름들)))
        elif 설까 == "앞공백":
            # 앞 탭 · 공백. 엔진은 걷고 읽으나 붓기는 원글을 칸에 쓰고 워크북 수식(LEFT)은 앞 글자로 견준다
            글 = ("13번 %s %s 글 「%s」 앞에 탭이나 공백이 있다. %s. 워크북 13번 칸에는 앞 글자가 든 원글이 들어가 수식(LEFT)이 분류 「%s」%s 읽지 못한다(대조 어긋남의 원인). "
                 "칸에 분류 이름 하나만 적는다" % (번, c["칸글"], v, 읽글, v, _조사(v, "을", "를")))
            거 = 거머 + "13번 %s %s 글 앞 탭 · 공백을 지우고 다시 돌리면 이 줄이 사라진다" % (번, 칸말)
        elif 설까 == "뒤공백":
            # 고침 34회(판정 20회차 N20-1 원칙). 뒤 탭 · 공백 · 줄바꿈. 엔진은 걷고 읽으나 붓기는 원글을 칸에 써 워크북 13번에 보일 글이 분류 이름과 정확히 같지 않다
            글 = ("13번 %s %s 글 「%s」 뒤에 탭 · 공백 · 줄바꿈이 있다. %s. 워크북 13번 칸에는 뒤 글자가 든 원글이 들어가 분류 이름과 정확히 같지 않다. "
                 "칸에 분류 이름 하나만 적는다" % (번, c["칸글"], v, 읽글))
            거 = 거머 + "13번 %s %s 글 뒤 탭 · 공백 · 줄바꿈을 지우고 다시 돌리면 이 줄이 사라진다" % (번, 칸말)
        else:
            정 = _분류칸정리(v)
            적 = 정[:40]
            꼴 = " 글자 꼴(NFC)이나 공백만 다르다. 엔진은 원글 그대로 견준다." if 정 in 이름들 else ""
            # 분류 이름 목록은 줄 글에 싣지 않는다(묶기가 글의 분류 낱말을 다른 행 뿌리로 읽어 엉뚱한 묶음에 붙인다). 거절 글에만 싣는다
            if c["출처"] == "소비처":
                글 = ("13번 %s 가정 소비처 글 「%s」%s 분류 이름과 정확히 같지 않다.%s %s. %s. 칸에 분류 이름 하나만 적는다"
                     % (번, 적, _조사(적, "이", "가"), 꼴, 읽글, c["워크북글"]))
            else:
                글 = ("13번 %s %s(13번 계정 분류 칸. 가정 소비처에 이 행 키가 없어 엔진 · 붓기가 이 칸을 읽는다)의 글 「%s」%s 분류 이름과 정확히 같지 않다.%s %s. %s. "
                     "칸에 분류 이름 하나만 적는다(메모는 출처 칸, 까닭은 `--사유`)" % (번, c["칸글"], 적, _조사(적, "이", "가"), 꼴, 읽글, c["워크북글"]))
            거 = 거머 + ("13번 %s %s의 글 「%s」%s 분류 이름과 정확히 같지 않다. "
                       "칸에 분류 이름 하나만(%s) 적고 다시 돌리면 이 줄이 사라진다" % (번, 칸말, 적, _조사(적, "이", "가"), " · ".join(이름들)))
            if c["출처"] == "소비처":
                거 = 거머 + ("13번 %s 가정 `소비처.%s` 의 글 「%s」%s 분류 이름과 정확히 같지 않다. "
                           "칸에 분류 이름 하나만(%s) 적고 다시 돌리면 이 줄이 사라진다" % (번, 번, 적, _조사(적, "이", "가"), " · ".join(이름들)))
        if 읽분 in 이름들 and 번 in 넓행:
            # 고침 35회(판정 21회차 코웨이 10). 엔진이 분류 칸을 읽지 않는 행은 다른 분류 이름을 적으면 엔진안닿음 줄로 바뀐다. 엔진이 쓰는 갈래를 안내한다
            글 = 글.replace("칸에 분류 이름 하나만 적는다", "칸에 「%s」 하나만 적는다(이 행은 엔진이 분류 칸을 읽지 않아 다른 분류 이름은 값에 닿지 않는다)" % 읽분)
            거 = re.sub(r"칸에 분류 이름 하나만\([^)]*\) ", "칸에 「%s」 하나만 " % 읽분, 거)
        낸.append({"키": "분류칸글:%s" % 번, "출처": "가정 소비처", "종류": "분류 칸 글", "번호": 번, "글": 글, "상태": "미결",
                  "닫힘까닭": None, "분류칸글": True, "분류칸글글": 거})
    낸.extend(_분류칸키줄(가정, 설, 안읽분))
    return 낸


# ── 고침 33회(판정 19회차 R19-1). 13번 계정 분류 칸 통로 하나. 엔진(noa.계정분류원글 · 계정분류)과 붓기는 `소비처.<행>` 키가 있으면 그 글,
#    없으면 `원천근거.<행>` 넷째 칸(가정_스키마 「원천근거 … 소비처」)을 읽는다. 넘긴몫의 분류 칸 검사(분류칸글 · 엔진안닿음 · 스위치 다른 분류 ·
#    원천 물음 지금 값 · 확인 견줌)는 이 함수 하나로 칸을 읽는다. 엔진 쪽은 엔진 함수를 불러 얻고 규칙을 다시 쓰지 않는다
_스캐폴드분류표 = {}


def _행키(k):
    """가정 블록 키가 붓기 · 좌표가 행 번호로 읽는 꼴이면 그 수, 아니면 None(붓기 `_행번호인가` 와 같은 잣대)."""
    t = ("%s" % k).strip()
    if not t.isdigit():
        return None
    try:
        return int(t)
    except ValueError:
        # 고침 34회(판정 20회차 코웨이). 윗첨자 「³⁰」 처럼 isdigit 은 참이나 int 가 못 읽는 숫자. 붓기는 행 번호로 받아 좌표에서 죽는다.
        # 낱자 숫자값으로 읽어 분류칸키 줄(「%d」 꼴이 아님)이 서게 한다
        try:
            return int("".join("%d" % unicodedata.digit(ch) for ch in t))
        except (TypeError, ValueError):
            return None


def _분류칸행들(가정, 설=None):
    """`소비처` · `원천근거` 의 행 번호 꼴 키(엔진이 읽는 「%d」 꼴) 가운데 분류 칸 행(`_분류칸행`)을 차례대로."""
    설 = 설 if 설 is not None else _분류칸설정()
    행 = set()
    for 블 in ("소비처", "원천근거"):
        d = 가정.get(블) if isinstance(가정.get(블), dict) else {}
        for k in d:
            n = _행키(k)
            if n is not None and "%s" % k == "%d" % n and _분류칸행(n, 설):
                행.add(n)
    return ["%d" % n for n in sorted(행)]


def _스캐폴드분류(번):
    """워크북 13번 행의 스캐폴드 기본 분류 글(생성기 줄명세 S13 의 「글」.소비처). 없으면 None. 키트 줄명세를 못 읽으면 「모름」."""
    키트 = os.path.dirname(여기)
    표 = _스캐폴드분류표.get(키트)
    if 표 is None:
        표 = {}
        for p in glob.glob(os.path.join(키트, "생성기", "줄명세", "S13*.jsonl")):
            try:
                for 줄 in io.open(p, encoding="utf-8"):
                    try:
                        y = json.loads(줄)
                    except ValueError:
                        continue
                    m = re.match(r"^S13R(\d+)$", "%s" % (y.get("id") or "")) if isinstance(y, dict) else None
                    if m:
                        표["%d" % int(m.group(1))] = ((y.get("글") or {}).get("소비처") if isinstance(y.get("글"), dict) else None)
            except OSError:
                pass
        표 = 표 or {"모름": True}
        _스캐폴드분류표[키트] = 표
    if 표.get("모름") is True:
        return "모름"
    return 표.get("%s" % 번)


def _분류낱말앞(v):
    """글이 분류 이름으로 시작하면 그 분류 이름(엔진 noa.분류낱말 이 받는 글의 앞머리), 아니면 None."""
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        글 = noa.분류낱말(v)
        return next((w for w in sorted(noa.분류어, key=len, reverse=True) if 글.startswith(w)), None) if 글 else None
    except Exception:                                       # noqa: BLE001
        return None


def _붓기건너뜀():
    """고침 35회(판정 21회차 N21-1). 붓기가 13번 계정 분류 칸(J)에 글을 쓰지 않고 건너뛰는가를 가리는 함수 (키, 값) -> 참 · 거짓.
    붓기의 견줌 함수(`붓기._분류낱말아님` · `붓기._빈분류`)를 그대로 불러 쓴다(정규화 · 공백 처리 · 앞머리 견줌 모두 붓기 그대로).
    붓기를 못 불러오면 같은 견줌(앞뒤 공백만 걷은 원글이 분류 이름으로 시작하는가, 정규화 없음)을 쓴다."""
    try:
        import 붓기 as _붓                                     # noqa: PLC0415
        return lambda k, w: bool(_붓._분류낱말아님(k, w) or _붓._빈분류(k, w))
    except Exception:                                       # noqa: BLE001
        return lambda k, w: isinstance(w, str) and not (w.strip() and _분류낱말앞(w))


def _칸분류글(가정, 행, 안읽분=None):
    """13번 행의 계정 분류 칸을 엔진 · 붓기와 같은 길로 읽는다. 돌려주는 것
    {"행", "글": 엔진이 읽는 칸 글(앞뒤 공백 걷음, noa.계정분류원글), "원글": 그 칸의 원글, "출처": "소비처" · "원천근거[3]" · "기본",
     "칸": "소비처.<행>" · "원천근거.<행>[3]" · None, "칸말": 줄 글에 적는 칸 이름, "엔진": 엔진이 읽는 분류(없으면 None), "엔진글",
     "워크북": 붓기가 워크북 13번 칸에 쓰는 글(None 이면 스캐폴드 기본), "워크북칸", "워크북기본": 스캐폴드 기본 분류, "워크북글": 워크북에 보이는 것}.
    엔진: `소비처` 에 「%d」 꼴 키가 있으면 그 글(빈 글이어도), 없으면 `원천근거` 넷째 칸. 붓기: `원천근거` 넷째 칸을 먼저 쓰고 `소비처` 가 덮는다.
    두 블록 모두 행 번호 꼴 키(「030」 · 「 30」 포함)를 그 행에 쓰고, 분류 이름으로 시작하지 않는 글 · 빈 글은 쓰지 않는다(붓기 `_분류낱말아님` · `_빈분류`)."""
    번 = "%s" % 행
    가정 = 가정 if isinstance(가정, dict) else {}
    안읽분 = 안읽분 or ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    소 = 가정.get("소비처") if isinstance(가정.get("소비처"), dict) else {}
    근 = 가정.get("원천근거") if isinstance(가정.get("원천근거"), dict) else {}
    if 번 in 소:
        원, 출, 칸 = 소[번], "소비처", "소비처.%s" % 번
        칸말 = "가정 `소비처.%s`" % 번
        원값 = 원
    else:
        넷 = 근.get(번)
        원 = 넷[3] if isinstance(넷, list) and len(넷) > 3 else None
        원값 = 원
        출, 칸 = ("원천근거[3]", "원천근거.%s[3]" % 번) if (isinstance(원, str) and 원.strip()) else ("기본", None)
        칸말 = ("가정 `원천근거.%s` 넷째 칸" % 번) if 칸 else "가정 `소비처.%s`" % 번
    원 = 원 if isinstance(원, str) else ""
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        글 = noa.계정분류원글(가정, int(번))
    except Exception:                                       # noqa: BLE001
        글 = 원.strip()
    if 출 == "기본" and not 글:
        칸말 = "가정 `소비처.%s`" % 번
    읽분, 읽글 = _엔진읽는분류(가정, 번, 안읽분)
    # 붓기의 차례(원천근거 넷째 칸 뒤 소비처가 덮는다). 행 번호 꼴 키를 모두 그 행으로 읽는다
    보, 보칸, 보칸글 = None, None, None
    멈 = None
    건너 = _붓기건너뜀()
    for 블, d in (("원천근거", 근), ("소비처", 소)):
        for k, y in d.items():
            if _행키(k) != int(번):
                continue
            if 멈 is None and "%s" % k != 번 and _붓기키멈춤(블, k, y):
                멈 = (블, k)                                  # 고침 36회(코웨이 ³⁰ 형제 줄). 이 키에서 붓기가 좌표 오류로 멈춰 워크북이 나오지 않는다
            w = (y[3] if isinstance(y, list) and len(y) > 3 else None) if 블 == "원천근거" else y
            # 고침 34회(판정 20회차 N20-1). 붓기 차례 그대로: None 은 쓰지 않고, 글이면 공백뿐 · 분류 이름으로 시작하지 않는 글은 쓰지 않는다.
            # 글이 아닌 값(수 따위)은 붓기가 그대로 칸에 쓴다(`_분류낱말아님` · `_빈분류` 가 글만 본다).
            # 고침 35회(판정 21회차 N21-1). 붓기의 견줌 함수를 그대로 불러 쓴다(NFD 글은 붓기가 정규화 없이 견주어 쓰지 않는다)
            if w is None or 건너(k, w):
                continue
            보 = w
            보칸 = ("가정 `원천근거.%s` 넷째 칸" % k) if 블 == "원천근거" else "가정 `소비처.%s`" % k
            보칸글 = ("가정 원천근거 넷째 칸" if 블 == "원천근거" else "가정 소비처") + ("" if "%s" % k == 번 else "(키 「%s」)" % k)
    기 = _스캐폴드분류(번)
    if 보 is not None and not isinstance(보, str):
        워 = "워크북 13번에는 %s의 글이 아닌 값 「%s」%s 보인다(붓기는 글이 아닌 값을 그대로 칸에 씀)" % (보칸글, _값보기(보), _조사(_값보기(보), "이", "가"))
    elif 보 is not None:
        워 = ("워크북 13번에는 적은 글이 보인다" if 보 == 원 else
             "워크북 13번에는 %s의 글 「%s」%s 보인다" % (보칸글, _분류칸정리(보)[:40], _조사(_분류칸정리(보)[:40], "이", "가")))
    elif 기 == "모름":
        워 = "워크북 13번에 무엇이 보이는지 모른다(키트 줄명세를 못 읽음)"
    elif 기:
        워 = ("워크북 13번에는 적은 글이 아니라 스캐폴드 기본 분류 「%s」%s 보인다(붓기는 분류 이름으로 시작하지 않는 글을 칸에 쓰지 않음)"
             % (기, _조사(기, "이", "가")))
    else:
        워 = "워크북 13번 칸은 비어 있다(스캐폴드 기본 분류가 없는 행이고, 붓기는 분류 이름으로 시작하지 않는 글을 칸에 쓰지 않음)"
    if 멈:
        워 = "워크북이 나오지 않는다(붓기가 가정 %s 키 「%s」 에서 칸 번호를 풀지 못해 좌표 오류로 멈춤)" % 멈
    # 줄 글(묶기가 뿌리를 읽는 글)에는 「원천근거.43」 꼴을 적지 않는다(판단값 `뿌리꼴` 「근거.n」 이 가정 번호 뿌리로 읽음). `칸글` 은 번호 없는 칸 이름
    칸글 = "가정 원천근거 넷째 칸" if 출 == "원천근거[3]" else "가정 소비처"
    return {"행": 번, "글": 글, "원글": 원 if 출 != "기본" else "", "출처": 출, "칸": 칸, "칸말": 칸말, "칸글": 칸글, "엔진": 읽분, "엔진글": 읽글,
            "워크북": 보, "워크북칸": 보칸, "워크북칸글": 보칸글, "워크북기본": None if 기 == "모름" else 기, "워크북글": 워,
            "소비처키": 번 in 소, "원값": 원값, "붓기멈춤": 멈}


def _값보기(v):
    """칸 값을 줄 글에 보이는 꼴(글이 아닌 값은 JSON 꼴 「3」 · 「null」 · 「true」, 글은 공백 정리)."""
    if isinstance(v, str):
        return _분류칸정리(v)[:40]
    try:
        return json.dumps(v, ensure_ascii=False)[:40]
    except (TypeError, ValueError):
        return ("%s" % v)[:40]


def _원값말(c, 번호=True):
    """고침 34회(판정 20회차 N20-1). 엔진이 읽는 분류 칸의 값이 비었거나 글이 아닐 때의 말(「가정 `소비처.43` 이 빈 글이다」 따위).
    번호 = 거짓이면 칸 이름에 행 번호를 적지 않는다(줄 글. 「원천근거.43」 꼴은 판단값 `뿌리꼴` 이 가정 번호 뿌리로 읽음)."""
    v = c.get("원값")
    if c.get("소비처키"):
        곳 = ("가정 `소비처.%s` 이" % c["행"]) if 번호 else "가정 소비처 칸이"
    else:
        곳 = ("가정 `소비처` 에 이 행 키가 없고 `원천근거.%s` 넷째 칸이" % c["행"]) if 번호 else "가정 소비처에 이 행 키가 없고 원천근거 넷째 칸이"
    if v is None:
        return 곳 + (" null 이다" if c.get("소비처키") else " 비어 있다")
    if isinstance(v, str):
        return 곳 + (" 빈 글이다" if v == "" else " 공백뿐인 글이다")
    return 곳 + " 글이 아닌 값 「%s」 이다(엔진은 글만 읽어 빈 칸으로 본다)" % _값보기(v)


def 분류칸상태말(가정, 번):
    """고침 34회(판정 20회차 N20-1). 자체검사 ㉑ 자동 배치 행 글의 분류 칸 상태 말(앞에 「, 」 를 붙여 쓴다. 분류 이름과 정확히 같으면 빈 글).
    `_칸분류글` · `_분류칸줄설까` 와 같은 길로 읽는다: 칸 글이 분류 이름이 아님 · 엔진이 읽는 칸은 비었으나 워크북에 다른 값이 보임 · 비어 스캐폴드 기본."""
    c = _칸분류글(가정, 번)
    설까 = _분류칸줄설까(c)
    if c["글"] and 설까 is None:
        # 고침 36회(판정 22회차 E12). 분류칸글 줄이 서지 않으면(NFD 「운전자본」 처럼 엔진 · 워크북이 같은 분류로 읽음) 없는 줄을 가리키지 않는다
        return ""
    if c["글"]:
        return "분류 칸 글 「%s」%s 분류 이름과 정확히 같지 않음(넘긴몫 분류칸글)" % (_분류칸정리(c["글"])[:30], _조사(_분류칸정리(c["글"])[:30], "이", "가"))
    if 설까 == "빈칸":
        return "%s. 워크북 13번에는 %s 「%s」%s 보임(넘긴몫 분류칸글)" % (_원값말(c), c["워크북칸글"], _값보기(c["워크북"]), _조사(_값보기(c["워크북"]), "이", "가"))
    return "소비처 칸 비어 스캐폴드 기본"


def _분류칸줄설까(c, 이름들=None):
    """고침 34회(판정 20회차 N20-1). `_칸분류글` 의 결과 c 로 `분류칸글:<행>` 줄이 서는지와 그 꼴. None(안 섬) · "빈칸"(엔진이 읽는 칸이 비었거나
    글이 아닌데 워크북 13번에는 분류 이름과 정확히 같지 않거나 엔진 분류와 다른 값이 보임) · "앞공백" · "글"(칸 글이 분류 이름과 정확히 같지 않음).
    원칙: 워크북 13번 칸에 실제로 보일 값(붓기 차례)이 분류 이름과 정확히 같지 않으면 앞머리가 엔진 분류와 같아도 선다."""
    이름들 = 이름들 if 이름들 is not None else _분류이름들()
    v, 원 = c["글"], c["원글"]
    if not v:
        w = c["워크북"]
        if w is None:
            return None                                     # 워크북에는 스캐폴드 기본, 엔진도 기본(빈 분류)으로 읽음
        if isinstance(w, str) and w in 이름들 and w == c["엔진"]:
            return None
        return "빈칸"
    if _분류칸정확(v) and 원 != 원.lstrip():
        return "앞공백"
    if _분류칸정확(v) and 원 != v and c["워크북"] == 원:
        return "뒤공백"                                     # 붓기는 원글을 칸에 쓴다. 워크북에 보일 글이 분류 이름과 정확히 같지 않다
    if _분류칸정확(v):
        return None
    정 = _분류칸정리(v)
    # 고침 35회(판정 21회차 N21-1). 정규화는 엔진 쪽 읽기에만 쓴다. 워크북 쪽은 붓기가 실제로 칸에 쓸 값(`c["워크북"]`, 없으면 스캐폴드 기본)을
    # 정규화 없이 견준다. NFD 「운전자본」 은 붓기가 건너뛰어 다른 칸(원천근거 넷째 칸 메모 따위)이나 스캐폴드 기본이 보일 수 있다
    보 = c["워크북"] if c["워크북"] is not None else c.get("워크북기본")
    if 정 in 이름들 and c["엔진"] == 정 and 원 == 원.lstrip() and isinstance(보, str) and 보 == 정:
        return None                                         # NFC · 공백 정리로 분류 이름과 같고 엔진도 워크북도 그 분류
    return "글"


def _칸말붙임(c, 받침, 없음):
    """칸 이름 뒤 조사(「가정 `소비처.43` 이」 · 「가정 `원천근거.43` 넷째 칸이」)."""
    w = c["칸말"]
    return ("%s %s" % (w, 받침)) if w.endswith("`") else "%s%s" % (w, _조사(w, 받침, 없음))


def _분류칸키줄(가정, 설, 안읽분):
    """고침 33회(판정 19회차 코웨이). `소비처` · `원천근거` 의 분류 칸 행 키 가운데 행 번호 꼴이 아닌 키(「030」 · 「 30」). 엔진은 「%d」 꼴 키만 읽고
    붓기는 그 키도 행에 쓴다. 키 `분류칸키:<블록>.<키>`, 분류칸글 줄처럼 어떤 사유 · 확인으로도 닫지 않는다."""
    낸 = []
    for 블 in ("소비처", "원천근거"):
        d = 가정.get(블) if isinstance(가정.get(블), dict) else {}
        for k, y in d.items():
            n = _행키(k)
            if n is None or "%s" % k == "%d" % n or not _분류칸행(n, 설):
                continue
            w = (y[3] if isinstance(y, list) and len(y) > 3 else None) if 블 == "원천근거" else y
            w = _분류칸정리(w)[:40] if isinstance(w, str) else ""
            c = _칸분류글(가정, "%d" % n, 안읽분)
            겹 = (" 같은 행의 키 「%d」 도 있다(겹키). 하나만 남긴다." % n) if "%d" % n in d else ""
            쓰기 = ("붓기는 이 키의 글을 워크북 13번 %d 칸에 쓴다" % n) if (w and _분류낱말앞(w)) else "붓기는 이 키의 글을 칸에 쓰지 않는다(분류 이름으로 시작하지 않는 글)"
            워글 = c["워크북글"]
            if _붓기키멈춤(블, k, y):
                # 고침 35회(판정 21회차 코웨이 ³⁰ · 대한유화 「 35」). 붓기는 이 키를 행 번호로 받으나 칸 번호를 풀지 못해 좌표 오류로 멈춘다
                쓰기, 워글 = "붓기는 이 키를 행 번호로 받으나 칸 번호를 풀지 못해 좌표 오류로 멈춘다", "워크북이 나오지 않는다"
            글 = ("13번 %d 가정 %s 키 「%s」%s 행 번호 꼴(앞 0 · 공백 없는 수 「%d」)이 아니다. 엔진은 이 키를 읽지 않는다(글 「%s」). %s. %s. %s.%s 키를 「%d」%s 고친다"
                 % (n, 블, k, _조사(k, "은", "는"), n, w, 쓰기, c["엔진글"], 워글, 겹, n, _으로끝("%d" % n)))
            거 = ("이 줄은 사유나 확인으로 닫지 않는다. 가정 `%s` 키 「%s」%s 「%d」%s 고치고(겹키면 하나만 남김) 다시 돌리면 이 줄이 사라진다"
                 % (블, k, _조사(k, "을", "를"), n, _으로끝("%d" % n)))
            낸.append({"키": "분류칸키:%s.%s" % (블, k), "출처": "가정 소비처", "종류": "분류 칸 글", "번호": "%d" % n, "글": 글, "상태": "미결",
                      "닫힘까닭": None, "분류칸글": True, "분류칸글글": 거})
    return 낸


def _붓기키멈춤(블, k, y):
    """고침 35회. 가정 `소비처` · `원천근거` 키 k(값 y)로 붓기가 좌표 오류로 멈추는가. 붓기와 같은 함수로 가린다: 붓기 `_행번호인가` 가 행 번호로 받고
    그 칸에 무엇을 쓰는데(원천근거는 G~J 가운데 None 아닌 칸, 소비처는 `_붓기건너뜀` 이 거르지 않은 값) 좌표.칸풀기 가 「J<키>」 를 못 풀면 멈춘다."""
    try:
        import 붓기 as _붓                                     # noqa: PLC0415
        import 좌표 as _좌                                     # noqa: PLC0415
        if not _붓._행번호인가(k) or _좌.칸풀기("J%s" % k) is not None:
            return False
    except Exception:                                       # noqa: BLE001
        return False
    if 블 == "원천근거":
        넷 = (list(y) if isinstance(y, list) else []) + [None] * 4
        return any(v is not None for v in 넷[:3]) or (넷[3] is not None and not _붓기건너뜀()(k, 넷[3]))
    return y is not None and not _붓기건너뜀()(k, y)


def _빈말(빈):
    """「가정 `소비처` 와 기본 분류가 모두 비어 있」(뒤에 「어」 · 「습니다」 를 붙인다). 고침 33회(판정 19회차 한섬 52). 분류 칸(소비처, 없으면 원천근거 넷째 칸)에
    분류 이름이 아닌 글이 있으면 비었다고 쓰지 않고 그 칸과 글을 적는다(엔진은 그 글을 분류로 읽지 않는다. 줄 분류칸글)."""
    글 = [(n, (_사유재료.get("소비처") or {}).get("%s" % n)) for n in 빈]
    글 = [(n, w) for n, w in 글 if isinstance(w, str) and w]
    어 = [(n, (_사유재료.get("어긋남") or {}).get("%s" % n)) for n in 빈]
    어 = [(n, y) for n, y in 어 if y]
    if 어 and not 글:                                        # 고침 34회(N20-1). 엔진은 빈 칸으로 읽으나 워크북에는 다른 값이 보인다
        return ("엔진이 읽는 분류 칸은 비었으나 워크북 13번에는 다른 값이 보이고(%s) 기본 분류도 비어 있"
                % " · ".join("%s, 워크북 %s, 줄 분류칸글:%s" % (y["말"], y["워크북"], n) for n, y in 어))
    if not 글:
        return "가정 `소비처` 와 기본 분류가 모두 비어 있"
    return ("분류 칸 글이 분류 이름이 아니고(%s. 엔진은 이 글을 분류로 읽지 않음) 기본 분류도 비어 있"
            % " · ".join("%s 「%s」, 줄 분류칸글:%s" % (_칸말(n), _분류칸정리(w)[:30], n) for n, w in 글))


def _빔글(n):
    """「가정 `소비처.n` 빔」. 고침 33회(R19-1). 분류 칸(소비처, 없으면 원천근거 넷째 칸)에 분류 이름이 아닌 글이 있으면 그 칸과 「분류 이름 아님」 을 적는다."""
    w = (_사유재료.get("소비처") or {}).get("%s" % n)
    if isinstance(w, str) and w:
        return "%s 글은 분류 이름 아님(줄 분류칸글:%s)" % (_칸말(n), n)
    어 = (_사유재료.get("어긋남") or {}).get("%s" % n)
    if 어:                                                  # 고침 34회(N20-1). 엔진은 빈 칸으로 읽으나 워크북에는 다른 값이 보인다
        return "%s. 워크북 13번에는 %s 보임(줄 분류칸글:%s)" % (어["말"], 어["워크북이"], n)
    return "가정 `소비처.%s` 빔" % n


def _칸말(n, 소조="", 원조=""):
    """사유 재료(`_사유재료["칸말"]`)로 13번 행 n 의 분류 칸 이름. 소비처 칸이면 「가정 `소비처.n`」+소조, 원천근거 넷째 칸이면 그 이름+원조."""
    w = (_사유재료.get("칸말") or {}).get("%s" % n)
    return ("%s%s" % (w, 원조)) if w else ("가정 `소비처.%s`%s" % (n, 소조))


def _안읽크기글(q, 재, 금, 주):
    """엔진이 소비처를 읽지 않는 행의 (차례값, 글, 크기 None). 분류 크기는 0 이라 「행째 바꾸면 최대 n%」 를 적지 않는다."""
    y = (재.get("안읽") or {}).get("%s" % q.get("번호")) or {}
    감 = _엔진안읽음설정().get("차례감쇠")
    감 = float(감) if _수(감) and 0 <= 감 <= 1 else 0.0
    차 = (금 / 주 * 감) if (주 and 금) else 0.0
    몫 = ("물음 금액 %s(주주가치의 %s%%)은 원천 보정 길의 금액이다(분류 크기 아님). 차례는 그 몫 × 판단값 `넘긴몫엔진안읽음.차례감쇠` %s"
         % (_억글(금), _퍼(금 / 주 * 100), 감)) if (주 and 금) else "차례 재료 없음(물음 금액이나 주주가치를 못 읽음)"
    return 차, ("분류로는 0(9번이 회전일수(%s)로 굴려 엔진이 이 행의 소비처를 읽지 않음). 바뀌는 것은 원천 보정과 회전일수다. 둘을 함께 고치면 "
                "값이 크게 바뀔 수 있다(크기 모름. 엔진을 돌려 잰다). %s" % (_회전칸글(y), 몫)), None


def _억글(v):
    return ("%.2f조" % (v / 1e12)) if abs(v) >= 1e12 else ("{:,.0f}억".format(v / 1e8) if abs(v) >= 1e8 else "{:,.0f}원".format(v))


def _사람값(x, 재):
    """사람 몫 줄의 값 영향 (몫, 까닭) 또는 None. 원천 조립 물음은 기준일 금액(공급자금융 물음은 그 줄 이름이 든 약정 몫), 투자능력 공급자금융은 약정 금액.
    기준일 금액 0 이면 (0, 까닭). 주주가치를 모르면 None."""
    주 = 재.get("주주가치원")
    if x.get("종류") == "새 판 신호":                     # 회차실행이 적은 값 영향(「기준 주주가치 … 의 +1.39%」)
        m = re.search(r"값 영향 .*?의\s*([-−+]?\d+(?:\.\d+)?)%", "%s" % (x.get("글") or ""))
        if m:
            v = abs(float(m.group(1).replace("−", "-")) / 100.0)
            return v, "회차실행이 적은 값 영향 주주가치의 %.2f%%" % (v * 100)
        return None
    if x.get("종류") != "원천 물음" or not 주:
        return None
    if x.get("출처") == "투자능력" and _수(재.get("약정원")):
        금 = 재["약정원"]
        return 금 / 주, "약정 금액 %s ÷ 주주가치 %s" % (_억글(금), _억글(주)) + _공급행째글(금, 재, 주)
    q = _줄물음(x, 재) if x.get("출처") == "원천 조립" else None
    if not q or not _수(q.get("금액")):
        return None
    if "%s" % q.get("번호") in (재.get("안읽") or {}):
        # 판정 16회차 O16-1 · O16-2. 9번이 회전일수로 굴리는 행은 엔진이 소비처를 읽지 않는다. 분류 크기(「행째 바꾸면」)를 적지 않는다
        쌍 = [(m.group(1), float(m.group(2).replace(",", ""))) for m in re.finditer(r"([가-힣A-Za-z][^()·,0-9]*?)\s([\d,]{5,})원", "%s" % (q.get("물음") or ""))]
        맞 = [v for 라, v in 쌍 if ("%s" % (q.get("이름") or "")).strip() and ("%s" % q.get("이름")).strip() in 라]
        return _안읽크기글(q, 재, max(맞) if 맞 else (max(v for _l, v in 쌍) if 쌍 else abs(q["금액"])), 주)
    금 = abs(q["금액"])
    # 판정 15회차 N4. 보정(A2)이 기준일 금액을 바꾼 행은 보정 뒤 금액으로 잰다(물음 금액 · 자동 몫 · 물음 몫은 보정 전 도구 값)
    보 = (재.get("보정") or {}).get("%s" % q.get("번호")) if x.get("출처") == "원천 조립" else None
    if 보 and abs(abs(보["후"]) - 금) >= 0.5:
        if 보["후"] == 0:
            return 0.0, "사람 몫. 보정 뒤 이 행 기준일 잔액 0(물음 글의 금액 %s 은 보정 전 도구 값)이라 크기 0" % _억글(금)
        return abs(보["후"]) / 주, ("보정 뒤 기준일 금액 %s ÷ 주주가치 %s(물음 글의 금액 %s 은 보정 전 도구 값)"
                                   % (_억글(abs(보["후"])), _억글(주), _억글(금))) + _근거식덧(x, 재)
    if 금 == 0:
        return 0.0, "사람 몫. 기준일 금액 0 이라 바닥 아래"
    물 = "%s" % (q.get("물음") or "")
    if "공급자금융" in 물:
        쌍 = [(m.group(1), float(m.group(2).replace(",", ""))) for m in re.finditer(r"([가-힣A-Za-z][^()·,0-9]*?)\s([\d,]{5,})원", 물)]
        이 = ("%s" % (q.get("이름") or "")).strip()
        맞 = [v for 라, v in 쌍 if 이 and 이 in 라]
        if 맞 or 쌍:
            금 = max(맞) if 맞 else max(v for _l, v in 쌍)
            # 판정 15회차 S15-1. 같은 행에 구획 자동 배치 물음(기본 분류 있음)이 함께 있으면 그 몫도 적고, 소비처는 행 전체에 걸리므로 행째 크기를 적는다
            자 = _자동몫(x, 재)
            기 = ("%s" % (q.get("기본") or "")).strip()
            자글 = (". 같은 행의 구획 자동 배치 몫 %s(%s%%, 기본 「%s」)도 이 줄 물음이다" % (_억글(abs(자)), _퍼(abs(자) / 주 * 100), 기 or "없음")
                   if (자 not in (False, None) and 자) else "")
            return 금 / 주, ("공급자금융 몫 %s ÷ 주주가치 %s" % (_억글(금), _억글(주)) + 자글 + _행째글(금, abs(q["금액"]), 주, "운전자본", 방향=True)
                            + _근거식덧(x, 재))
    # 판정 11회차 S11-2. 기본 분류가 없는 판단 행(어느 계산 시트도 읽지 않는 줄)은 기준일 금액 ÷ 기준 주주가치(분류에 따라 값에 닿는 몫).
    # 판정 12회차 D12-1 · J12-2 · S12-2. 기본 분류가 있는 줄(스위치에 걸린 기본 포함)도 크기를 적는다. 기본대로 두면 값 변화 0, 기본이 틀리면
    # 최대 그 크기다. 차례 · 무게 재료는 그 크기 × 판단값 `기본있음감쇠`. 돌려주는 셋째 값이 크기(값영향 칸에 둔다)
    기 = ("%s" % q["기본"]).strip() if q.get("기본") else ""
    # 판정 13회차 D13-2 · J13-1. 스위치에 걸린 줄은 엔진이 분류를 읽지 않는다. 분류 크기를 적지 않고 스위치를 손잡이로 적는다
    if not 기 and _스위치줄(q, 재):
        return _스위치줄글(q, 재, 금, 주)
    스 = None if 기 else _스위치기본(q, 재)
    if 스:
        기 = 스[0]
    if 기:
        감 = 재.get("감쇠")
        if 감 is None:
            return None
        # 판정 13회차 S13-1. 구획 자동 배치 물음은 물음 대상이 자동 배치 몫이라 그 몫(기준일 열)으로 잰다. 못 읽으면 행 전체 금액을 상한으로 적는다
        자 = _자동몫(x, 재)
        몫 = _물음몫(q, 재) if 자 is False else None
        행 = 금
        if 몫 is not None:                                  # 판정 13회차 K13-2. 물음 글이 적은 행 일부 몫
            잰 = "물음이 적은 몫 %s ÷ 주주가치 %s" % (_억글(몫), _억글(주))
            금 = 몫
        elif 자 is False:
            잰 = "기준일 금액 %s ÷ 주주가치 %s" % (_억글(금), _억글(주))
        elif 자 is None:
            잰 = "행 전체 금액 기준 상한: 기준일 금액 %s ÷ 주주가치 %s, 자동 배치 몫 못 읽음" % (_억글(금), _억글(주))
        else:
            잰 = "구획 자동 배치 몫 %s ÷ 주주가치 %s" % (_억글(abs(자)), _억글(주))
            금 = abs(자)
        return 금 / 주 * 감, ("기본 분류 「%s」%s. 기본대로 두면 값 변화 0. 기본이 틀리면 최대 %s%%(%s)%s. "
                            "차례는 그 크기 × 기본 있음 감쇠 %.2f" % (기, ("(스위치 %s = %s 가 건 기본)" % (스[1], 스[2])) if 스 else "",
                                                          _퍼(금 / 주 * 100), 잰, _행째글(금, 행, 주, 기), 감)) + _근거식덧(x, 재), 금 / 주
    return 금 / 주, ("기본 분류 없는 판단 행. 기준일 금액 %s ÷ 주주가치 %s(분류에 따라 닿을 수 있는 최대 몫)" % (_억글(금), _억글(주))
                    + _근거식덧(x, 재))


def _공급행째글(금, 재, 주):
    """판정 15회차 N5. 투자능력 공급자금융 줄은 약정이 든 행을 모른다. 판단값 `공급자금융행` 후보 행 가운데 기준일 금액이 가장 큰 행으로
    「행째 바꾸면 최대 n%」 를 적고 방향 단서를 붙인다(한섬 실측: 35 를 행째 이자부부채로 옮기면 주당가치 +1.48%). 후보 행 금액을 못 읽으면 빈 글."""
    원 = 재.get("원천") or {}
    후 = []
    for n in 재.get("공급행") or []:
        if n in (재.get("안읽") or {}):                    # 판정 16회차. 엔진이 소비처를 읽지 않는 행은 행째 크기를 잴 후보가 아니다
            continue
        열 = 원.get(n)
        v = 열[-1] if isinstance(열, list) and 열 else None
        if _수(v) and v:
            후.append((abs(v), n))
    if not 후:
        return ""
    v, n = max(후)
    지 = (재.get("칸지금") or {}).get(n) or "지금 소비처 「%s」" % (재.get("소비처", {}).get(n) or "없음")
    return (". 약정이 든 행을 몰라 후보 행(판단값 `공급자금융행`) 가운데 가장 큰 13번 %s(%s)로 잰다" % (n, 지)
            + _행째글(금, v, 주, "운전자본", 방향=True, 머="13번 %s " % n))


def _줄물음(x, 재):
    """판정 13회차 K13-2. 원천 조립 물음 줄 x 의 물음. 한 행에 물음이 둘 이상이면 물음 글이 줄 글에 든 것을 고른다(못 고르면 번호의 마지막 물음)."""
    번 = "%s" % (x.get("번호") or "")
    후보 = (재.get("물음들") or {}).get(번) or []
    if len(후보) > 1:
        글 = "%s" % (x.get("글") or "")
        맞 = [q for q in 후보 if ("%s" % (q.get("물음") or ""))[:60] and ("%s" % (q.get("물음") or ""))[:60] in 글]
        if len(맞) == 1:
            return 맞[0]
    return (재.get("물음") or {}).get(번)


def _물음몫(q, 재):
    """판정 13회차 K13-2. 물음 글이 판단값 `몫물음.꼴`(첫 괄호 = 기준일 열 금액, 원)로 행 일부 몫을 적으면 그 금액(원), 아니면 None."""
    물 = "%s" % (q.get("물음") or "")
    for 꼴 in 재.get("몫꼴") or []:
        try:
            m = re.search(꼴, 물)
        except re.error:
            continue
        if m:
            try:
                v = float(m.group(1).replace(",", ""))
            except (IndexError, ValueError):
                continue
            return abs(v)
    return None


def _행째글(금, 행, 주, 기="", 방향=False, 머=""):
    """판정 14회차 K14-1. 크기 글이 행 일부 몫(자동 배치 몫 · 물음이 적은 몫)일 때, 사람이 고르는 손잡이(소비처)는 행 전체라
    행 전체 분류를 바꾸면 닿는 크기(행 전체 금액 ÷ 주주가치)를 함께 적는다. 몫이 행 전체와 같으면(같은 글로 읽히면) 그 글은 뺀다.
    기본 분류가 운전자본이거나 주주가치 가감 갈래(엔진 noa `분류조정줄` 의 갈래)면 그 사이로 옮길 때 실적 경계의 순운전자본 변동이 겹친다
    (예측 순운전자본은 190 · 회전일 비율이라 실적 잔액을 따르지 않는다). 부호에 따라 상쇄하거나 더해져 0 에서 두 배까지 가므로 그 말을 붙인다.
    코웨이 엔진 실측: 43 운전자본을 명시적 제외 +2.44%, 비영업자산 +4.91%, 이자부부채 +0.22%.
    판정 15회차 N5 · S15-1. 공급자금융 줄(방향 = 참)은 기본 분류와 상관없이 단서를 붙이고 방향도 바뀔 수 있다고 적는다(부채를 이자부부채로 옮겨도
    실적 경계 변동이 반대로 겹쳐 주당가치가 오를 수 있다. 한섬 35 실측 +1.48%). 머 = 행째 괄호 앞 행 이름."""
    if not (주 and _수(행)):
        return ""
    글 = ""
    if _퍼(abs(행) / 주 * 100) != _퍼(abs(금) / 주 * 100) or _억글(abs(행)) != _억글(abs(금)):
        글 = ". 행째 바꾸면 최대 %s%%(%s행 전체 %s ÷ 주주가치 %s. 소비처는 행 전체에 걸린다)" % (_퍼(abs(행) / 주 * 100), 머, _억글(abs(행)), _억글(주))
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        가감 = set(noa.분류조정줄)
    except Exception:                                           # noqa: BLE001
        가감 = set()
    if 방향:
        글 += (". 운전자본과 이자부부채 · 주주가치 가감 갈래 사이로 옮기면 실적 경계의 순운전자본 변동이 겹쳐 그 크기의 0 에서 두 배까지 가고, "
              "방향은 갈래 경계 변동에 따라 바뀔 수 있다(이자부부채로 옮겨도 주당가치가 오를 수 있음)")
    elif 가감 and (기 == "운전자본" or 기 in 가감):
        글 += (". 운전자본과 주주가치 가감 갈래 사이로 옮기면 실적 경계의 순운전자본 변동이 겹쳐 그 크기의 0 에서 두 배까지 간다"
              "(부호에 따라 상쇄하거나 더해짐)")
    return 글


def _근거식행읽기(가정, 설):
    """판정 13회차 J13-2. 판단값 `근거식행` {번호, 식꼴}: 가정 `근거.<번호>` 의 글에서 식꼴(첫 괄호 = 13번 행 번호와 + · - 만 든 식)을 읽어
    (번호, 식 글, {행 번호 글}) 을 돌려준다. 근거가 없거나 식을 못 읽으면 None(덧붙이지 않는다)."""
    s = 설.get("근거식행") if isinstance(설.get("근거식행"), dict) else {}
    s = s.get("값") if isinstance(s.get("값"), dict) else s
    번, 꼴 = "%s" % (s.get("번호") or ""), s.get("식꼴")
    근 = ((가정 or {}).get("근거") or {}).get(번) if (번 and isinstance(꼴, str) and isinstance((가정 or {}).get("근거"), dict)) else None
    글들 = [근] if isinstance(근, str) else [g for g in (근 or []) if isinstance(g, str)] if isinstance(근, list) else []
    for g in 글들:
        try:
            m = re.search(꼴, g)
        except re.error:
            return None
        if m:
            식 = re.sub(r"\s+", " ", m.group(1)).strip()
            return 번, 식, set(re.findall(r"\d+", 식))
    # 판정 14회차 S14-2. 식 대신 엔진 자 이름(판단값 `근거식행.식낱말`, 예: 「기타 순운전자본 ÷ 매출」)만 적은 근거는 엔진이 그 자로 읽는 13번 행
    # (엔진/운전자본.py 9번 13 의 실적 자: noa 고정 줄 가운데 읽는 줄과 분류가 운전자본인 편입 줄. 가정 원천에 값이 있는 행만)을 식으로 본다
    낱 = [w for w in (s.get("식낱말") or []) if isinstance(w, str) and w]
    if 낱 and any(w in g for g in 글들 for w in 낱):
        행 = _엔진기타운전행(가정)
        if 행:
            w = next(w for w in 낱 if any(w in g for g in 글들))
            식 = " ".join(("%s %d" % ("+" if 부 > 0 else "-", r)) if k else ("%d" % r if 부 > 0 else "- %d" % r) for k, (r, 부) in enumerate(행))
            return 번, "%s: %s" % (w, 식), {"%d" % r for r, _부 in 행}
    return None


def _엔진기타운전행(가정):
    """판정 14회차 S14-2. 엔진 9번 13(기타 순운전자본) 실적 자에 드는 13번 행 [(번호, 부호)]. 엔진 모듈을 읽어 쓴다(행 목록을 여기 두지 않는다).
    가정 원천에 값이 있는 행만. 엔진을 못 읽거나 `구조.운전자본.기타` 가 「사용」 이 아니면 빈 목록."""
    if not isinstance(가정, dict) or ((가정.get("구조") or {}).get("운전자본") or {}).get("기타") != "사용":
        return []
    try:
        from 엔진 import noa                                   # noqa: PLC0415
        후보 = [(r, 1 if r < noa.자산끝 else -1) for r in noa.구번고정 if noa.구번읽나(가정, r)] + list(noa.운전자본편입줄(가정))
    except Exception:                                           # noqa: BLE001
        return []
    원 = 가정.get("원천") if isinstance(가정.get("원천"), dict) else {}
    있음 = lambda r: isinstance(원.get("%d" % r), dict) and any(_수(v) and v for v in 원["%d" % r].values())   # noqa: E731
    return [(r, 부) for r, 부 in 후보 if 있음(r)]


def _근거식덧(x, 재):
    """판정 13회차 J13-2. 근거식이 이 줄의 13번 행을 품으면 크기 글 끝에 한 줄을 덧붙인다(그 행을 다른 분류로 옮기면 근거식 가정도 다시 맞춰야 하고,
    그때의 변화는 금액 ÷ 주주가치보다 클 수 있다). 아니면 빈 글."""
    식 = 재.get("근거식")
    if not 식 or "%s" % (x.get("번호") or "") not in 식[2]:
        return ""
    return ". %s 근거식 (%s) 이 이 행을 품는다. %s 을 같이 다시 맞추면 더 클 수 있다" % (식[0], 식[1], 식[0])


def _글머리(x, 갈래):
    """판단값 갈래 {"종류": [...], "글머리": [...]} 에 드는 줄인가."""
    갈래 = 갈래 if isinstance(갈래, dict) else {}
    글 = "%s" % (x.get("글") or "")
    return x.get("종류") in set(갈래.get("종류") or []) or any(글.startswith(w) for w in (갈래.get("글머리") or []) if isinstance(w, str) and w)


def _글꼴맞음(글, 꼴들):
    for 꼴 in 꼴들 or []:
        try:
            if re.search(꼴, 글):
                return True
        except re.error:
            continue
    return False


def _정의물음(x, 글, 갈래):
    """판정 11회차 O11-1. 사람이 정할 정의 물음 줄인가(판단값 `넘긴몫정렬.머리.정의물음` {종류, 출처종류 [[출처, 종류]], 글꼴})."""
    갈래 = 갈래 if isinstance(갈래, dict) else {}
    if x.get("종류") in set(갈래.get("종류") or []):
        return True
    if any(isinstance(p, list) and len(p) == 2 and x.get("출처") == p[0] and x.get("종류") == p[1] for p in (갈래.get("출처종류") or [])):
        return True
    return _글꼴맞음(글, 갈래.get("글꼴"))


def _짝물음뿌리(줄, 뿌리들):
    """판정 13회차 H13-1. 글이 「넘긴 몫 「<출처>」 원천 물음 줄에서 정한다」 꼴(판단값 `넘긴몫옛주의.가리킴꼴`, 첫 괄호 출처)로 다른 원천 물음 줄을
    가리키는 줄(조립기 공급자금융 주의 ㉟ 줄 따위)과 그 원천 물음 줄을 한 묶음에 둔다. 뿌리는 원천 물음 줄의 뿌리, 없으면 그 글의 13번 행(`행꼴`).
    옛 원천 주의 행 잇기(판정 12회차 H12-3)는 그 주의 글에서 읽은 행끼리 잇는 것이라, 행 하나를 같이 쓴다는 것만으로 이 두 줄이 그 묶음에 붙지 않게
    묶음 이름은 뿌리 행과 출처로 따로 짓는다. 뿌리들을 고치고 {줄 번호: 묶음 이름} 을 돌려준다."""
    꼴 = _옛설.get("가리킴꼴")
    if not (isinstance(꼴, str) and 꼴):
        return {}
    낸 = {}
    for i, x in enumerate(줄):
        try:
            m = re.search(꼴, "%s" % (x.get("글") or ""))
        except re.error:
            return {}
        if not m:
            continue
        출 = m.group(1).strip()
        대 = [j for j, y in enumerate(줄) if j != i and "%s" % (y.get("출처") or "") == 출 and y.get("종류") == "원천 물음"]
        if not 대:
            continue
        j = 대[0]
        r = list(뿌리들[j][0]) or ["13번:%d" % n for n in 옛주의행(줄[j].get("글"), _옛설)]
        if not r:
            continue
        이름 = " · ".join(_뿌리글(t) for t in sorted(r, key=_뿌리차례)[:4]) + " · %s 원천 물음" % 출
        for k in (i, j):
            뿌리들[k] = (list(r), 뿌리들[k][1])
            낸[k] = 이름
    return 낸


def _이름뿌리들(줄, 뿌리들):
    """판정 14회차 O14-5. 묶음 이름에 쓸 뿌리. 원천 조립 원천 물음 줄(13번 행 번호가 있는 줄)은 제 행(첫 뿌리)만 이름에 넣는다.
    그 줄 글이 다른 행을 견줌으로 적은 것(「유동 짝 13번 43」)은 묶음을 잇는 데는 쓰되, 그 행에 줄이 없으면 묶음 이름에 넣지 않는다.
    다른 줄의 뿌리는 모두 이름에 쓴다."""
    낸 = set()
    for (r, 이름), x in zip(뿌리들, 줄):
        if x.get("종류") == "원천 물음" and x.get("출처") == "원천 조립" and x.get("번호") is not None:
            낸.update(r[:1])
        else:
            낸.update(r)
        낸.update(이름)
    return 낸


def 묶기(줄, 폴더, 설=None, 가정=None):
    """줄마다 `뿌리` · `묶음` · `무게` · `층` · `무게까닭` 을 단다(줄 차례 · 키는 그대로). 돌려주는 것: 묶음 차례(무게 순) [(묶음, [줄 번호])].
    층: 위(critical) · 사람(사람 몫 물음) · 보통 · 아래(기본값 확인 대기 · 참고). 무게 = 값 영향(손잡이 최대변화 · 글의 %)과 층 바닥 가운데 큰 것.
    묶음: 같은 뿌리를 가진 줄은 한 묶음(뿌리가 `묶음최대뿌리` 개 이하인 줄만 뿌리끼리 잇는다. 많이 든 목록 줄은 첫 뿌리 묶음에 붙는다).
    판정 9회차. 무게를 준 손잡이가 있으면 그 뿌리 묶음에 선다(O9-2). 근거 약 · 다른 자 표지 손잡이만 닿는 줄은 사람 몫 바닥(J9-1 · K9-3).
    사람 몫 줄은 값 영향을 알면 그 값(O9-3). 뿌리가 없는 자체검사 · 검증 줄은 검사 번호로 엉겨 붙이지 않고 홀로 둔다(K9-1 · D9-2 · O9-4).
    그 밖에 뿌리가 없는 줄은 출처와 종류로 묶는다.
    판정 10회차 H10-1. 범위 근거 약 표지(결합 · 거친 바퀴 · 자체검사 ㊴ 무게 표 「범위 근거 약:」)가 붙은 뿌리의 무게(결합 최대변화 · 글의 %)는
    그 뿌리를 고치는 처방 줄(판단값 `근약처방`: 원가 줄 정의 · ㉔ 원가 줄 대조)만 쓴다. 그 밖의 줄은 사람 몫 바닥에 두고 까닭을 적는다.
    원가 줄 정의 표지가 붙은 뿌리(판단값 `원가정의.표지낱말`)는 원가 줄 정의 줄과 ㉔ 원가합빠짐 줄의 뿌리가 된다(574 어긋남이 사라져도 묶음이 남는다).
    D10-1. 글에 적힌 금액 차(판단값 `금액글꼴`, 가정 금액 단위)는 기준 주주가치에 대한 몫을 값 영향으로 쓴다(사람 몫 바닥 동률 안 차례).
    J10-1 · K10-1. 줄마다 `머리`(0 사람이 정할 줄 · 1 보통 · 2 진실발견이 끝낸 웹조사 줄)를 단다. 묶음 안 차례만 바꾸고 무게는 그대로다.
    K10-3. 바닥 동률 안 차례 재료 `차례값`(값 영향 · 거친 바퀴 단독 크기. 「0.1% 미만」 은 뒤로)."""
    global _있는번
    설 = 설 if 설 is not None else 정렬설정()[0]
    if 가정 is None:
        가정 = _읽기(_가정파일(폴더))
    _있는번 = set(((가정 or {}).get("가정") or {}).keys()) if isinstance(가정, dict) and isinstance(가정.get("가정"), dict) else None
    장 = _읽기(os.path.join(폴더, "모순장부.json"))
    _모순글.clear()
    _옛설.clear()
    _행만줄.clear()
    _옛설.update(옛주의설정())
    보존조각 = _보존조각(os.path.dirname(os.path.abspath(폴더)))
    진실 = {}
    for y in (장.get("항목") or []) if isinstance(장, dict) else []:
        if isinstance(y, dict) and y.get("ID"):
            _모순글["%s" % y["ID"]] = re.sub(r"\*\*", "", "%s" % (y.get("충돌") or ""))
            v = y.get("진실발견")
            진실["%s" % y["ID"]] = ("%s" % (v.get("판정") or "")) if isinstance(v, dict) else ""
    무, 이름표, 쌍, 약, 근약 = _손잡이무게(폴더, 가정 if isinstance(가정, dict) else None, 설)
    # 판정 10회차 H10-1. 자체검사 ㊴ 무게 표 · 결합 경보가 적은 「범위 근거 약:」 표지(머리가 가정 번호 또는 손잡이 이름)
    for 이, 까 in _검사재료.get("근약") or []:
        m = re.match(r"^A-0*(\d+)$", 이)
        대 = ["A:%d" % int(m.group(1))] if m else [t for nm, ts in 이름표 if nm == _이름다듬기(이) for t in ts]
        for t in 대:
            근약.setdefault(t, 까)
    원설 = 설.get("원가정의") if isinstance(설.get("원가정의"), dict) else {}
    원뿌리 = sorted({t for t, 까 in 근약.items() if t.startswith("A:") and any(w in ("%s" % 까) for w in (원설.get("표지낱말") or []) if w)},
                  key=_뿌리차례)
    처방갈래 = 설.get("근약처방") if isinstance(설.get("근약처방"), dict) else {}
    재 = _사람값재료(폴더, 가정 if isinstance(가정, dict) else None, 설)
    배 = 설.get("금액단위배") if isinstance(설.get("금액단위배"), dict) else {}
    단 = (((가정 or {}).get("메타") or {}).get("금액단위") or "") if isinstance(가정, dict) else ""
    층설 = 설.get("층") or {}
    바닥 = 설.get("바닥") or {}
    머설 = 설.get("머리") if isinstance(설.get("머리"), dict) else {}
    K = 설.get("묶음최대뿌리") if isinstance(설.get("묶음최대뿌리"), int) else 3
    홀로머리 = tuple(w for w in (설.get("홀로출처머리") or []) if isinstance(w, str) and w)
    부모 = {}

    def 찾(t):
        부모.setdefault(t, t)
        while 부모[t] != t:
            부모[t] = 부모[부모[t]]
            t = 부모[t]
        return t

    def 잇(a, b):
        ra, rb = 찾(a), 찾(b)
        if ra != rb:
            a2, b2 = sorted((ra, rb), key=_뿌리차례)
            부모[b2] = a2
    for a, b in 쌍:
        잇(a, b)
    뿌리들 = []
    for x in 줄:
        r, 이름 = _줄뿌리(x, 설, 이름표)
        if 원뿌리 and _글머리(x, 원설.get("줄")):            # H10-1(c). 원가 줄 정의 줄 · ㉔ 원가합빠짐 줄은 그 원가 줄을 담는 가정 번호가 뿌리
            r = r + [t for t in 원뿌리 if t not in r]
        for 짝 in 설.get("뿌리짝") or []:                    # 판정 11회차 D11-1. 함께 정하는 칸(214 세후 차액과 217 세효과율)
            if isinstance(짝, dict) and set(짝.get("뿌리") or []) & set(r) and _글꼴맞음("%s" % (x.get("글") or ""), [짝.get("글꼴") or ""]):
                r = r + [t for t in (짝.get("더할") or []) if t not in r]
        보 = _보존뿌리(x, 보존조각)
        if 보:                                              # 판정 12회차 D12-3. 보존본 뿌리 줄은 행끼리 잇지 않고 보존본 묶음에 선다
            r = [보] + [t for t in r if t != 보]
        뿌리들.append((r, 이름))
        for t in r + 이름:
            찾(t)
        if 보 or x.get("키") in _행만줄:
            pass
        elif 1 < len(r) <= K or ("옛 원천 주의" in "%s" % (x.get("글") or "") and 1 < len(r) <= _설정수(_옛설, "잇는최대", K)):
            for t in r[1:]:                                 # 판정 12회차 H12-3. 옛 원천 주의 하나는 한 뿌리라 읽은 행을 더 많이 잇는다
                잇(r[0], t)
    # 판정 11회차 J11-2. 뿌리가 없는 줄이 (1) 매출 정의 물음의 지표 낱말(「영업총이익」)을 적으면 매출 정의 뿌리, (2) 확인 불가 칸 이름이
    # 근거 모름 줄 글(빈칸 뺀)에 있으면 그 줄 뿌리를 단다
    지표 = []
    for (r, _n), x in zip(뿌리들, 줄):
        if r and x.get("출처") == "매출 정의":
            for m in re.finditer(r"「([^」]{2,20})」\((?:ifrs|dart|[A-Za-z-]+_)", "%s" % (x.get("글") or "")):
                지표.append((m.group(1), r[0]))
    근모 = [(re.sub(r"\s+", "", "%s" % (x.get("글") or "")), r[0]) for (r, _n), x in zip(뿌리들, 줄) if r and x.get("종류") == "근거 모름"]
    for i, ((r, 이름), x) in enumerate(zip(뿌리들, 줄)):
        if r:
            continue
        글 = "%s" % (x.get("글") or "")
        본 = 글.split(":")[0] if x.get("종류") in set(list(설.get("칸단위묶음") or []) + ["미배선 축"]) else 글   # 축 · 칸 줄은 이름만 본다
        t = next((t for w, t in 지표 if w in 본), None)
        항 = re.sub(r"\s+", "", "%s" % (x.get("번호") or ""))
        if t is None and x.get("종류") == "확인 불가" and len(항) >= 2 and not 항.isdigit():
            t = next((t for g, t in 근모 if 항 in g), None)
        if t:
            뿌리들[i] = ([t], 이름)
    # 판정 12회차 H12-3. 뿌리가 없는 줄(줄이름바뀜 새 판 신호 따위)이 옛 원천 주의와 큰 금액(판단값 `금액최소자리` 자리 이상)을
    # `금액같은수` 개 이상 같이 적으면 그 주의 뿌리에 선다
    금뿌리 = set()
    자리수, 같은수 = _설정수(_옛설, "금액최소자리", 0), _설정수(_옛설, "금액같은수", 0)

    def 큰금액(t):
        return {re.sub(r"\D", "", m) for m in re.findall(r"\d{1,3}(?:,\d{3})+|\d+", t) if len(re.sub(r"\D", "", m)) >= 자리수}
    닻 = []
    if 자리수 and 같은수:
        for (r, _n), x in zip(뿌리들, 줄):
            글 = "%s" % (x.get("글") or "")
            if r and "옛 원천 주의" in 글:
                닻.append((큰금액(글 + " " + " ".join(_모순글.get(i, "") for i in re.findall(r"M-\d+-[0-9a-f]+", 글))), r[0]))
    for i, ((r, 이름), x) in enumerate(zip(뿌리들, 줄)):
        if r or not 닻:
            continue
        금 = 큰금액("%s" % (x.get("글") or ""))
        t = next((t for 닻금, t in 닻 if len(금 & 닻금) >= 같은수), None) if 금 else None
        if t:
            뿌리들[i] = ([t], 이름)
            금뿌리.add(i)
    # 판정 11회차 S11-2. critical 줄(닿는 행이 많아 묶음최대뿌리를 넘는다)은 같은 13번 줄을 짚는 원천 물음 줄과 가정 번호 뿌리를 한 묶음으로 잇는다
    물음뿌리 = {r[0] for (r, _n), x in zip(뿌리들, 줄) if r and x.get("종류") == "원천 물음" and x.get("출처") == "원천 조립"}
    for (r, _n), x in zip(뿌리들, 줄):
        if x.get("종류") == "critical" and len(r) > K:
            잇는 = [t for t in r if t in 물음뿌리] + [t for t in r if t.startswith("A:")][:K]
            for t in 잇는:
                잇(잇는[0], t)
    모둠 = {}
    for t in list(부모):
        모둠.setdefault(찾(t), set()).add(t)
    # 판정 11회차 S11-2 짝. 자리(새 판 신호)에 뿌리가 묶음최대뿌리보다 많으면 첫 자리가 아니라 다른 줄과 겹치는 자리의 묶음 하나에 선다
    # (겹치는 줄이 가장 많은 묶음. 같으면 앞 자리). 겹치는 자리가 없으면 첫 자리
    닻 = [찾((r or 이름)[0]) if (r or 이름) else None for r, 이름 in 뿌리들]
    for i, x in enumerate(줄):
        r, 이름 = 뿌리들[i]
        if x.get("자리") and len(r) > K:
            셈 = [(sum(1 for j, a in enumerate(닻) if j != i and a == 찾(t)), -k, t) for k, t in enumerate(r)]
            n, _k, t = max(셈)
            if n:
                뿌리들[i] = ([t] + [u for u in r if u != t], 이름)
    짝묶 = _짝물음뿌리(줄, 뿌리들)
    주뿌리 = _이름뿌리들(줄, 뿌리들)                       # 판정 14회차 O14-5
    for i, x in enumerate(줄):
        번뿌리, 이름 = 뿌리들[i]
        무뿌리 = 번뿌리 + 이름                               # 무게는 둘 다 본다
        글 = "%s" % (x.get("글") or "")
        처방 = _글머리(x, 처방갈래) or _글머리(x, 원설.get("줄"))
        w, 까, 준, 약걸림 = 0.0, None, None, None
        x.pop("값영향", None)
        x.pop("차례값", None)
        if len(무뿌리) <= K:
            t = max((t for t in 무뿌리 if t in 무), key=lambda z: 무[z][0], default=None)
            if t and t in 근약 and not 처방:
                약걸림 = (t, 무[t][0], "%s" % 무[t][1])
            elif t:
                (w, 까), 준 = 무[t], t
        gw, 조, 글뿌리 = _값글무게(글, 설, 이름표)
        글사값 = None
        if gw > w:
            if 글뿌리 and 글뿌리 in 근약 and not 처방:
                약걸림 = 약걸림 or (글뿌리, gw, "글에 적힌 값")
            elif not 약걸림 and _글꼴맞음(조 or "", 설.get("사람값글꼴")):
                글사값 = (gw, "글: %s" % 조)                  # 판정 11회차 D11-1. 주주가치 몫 값 영향은 새 판 신호와 같은 사람 몫 무게 규칙
            elif not 약걸림:
                w, 까, 준 = gw, "글: %s" % 조, 글뿌리
        if 준 and 준 not in 무뿌리:
            무뿌리 = 무뿌리 + [준]
        r = [준] if 준 else (번뿌리 or 이름)                 # 묶음은 무게를 준 뿌리. 없으면 번호 뿌리, 그다음 이름 뿌리
        if x.get("종류") in (설.get("종류묶음") or []) and not x.get("자리") and i not in 금뿌리:
            묶 = "%s · %s" % (x.get("출처"), x.get("종류"))
        elif r:
            반 = sorted((t for t in (모둠.get(찾(r[0])) or {r[0]}) if t in 주뿌리 or t == r[0]), key=_뿌리차례)
            묶 = " · ".join(_뿌리글(t) for t in 반[:4]) + (" 외 %d" % (len(반) - 4) if len(반) > 4 else "")
        elif 홀로머리 and ("%s" % x.get("출처")).startswith(홀로머리):
            묶 = "%s · %s" % (x.get("출처"), x["키"])
        else:
            번 = "%s" % (x.get("번호") or "")
            # 판정 11회차 J11-2. 칸마다 다른 뿌리라 칸(번호 · 축 이름) 단위로 묶는다.
            # 판정 12회차 N12-1: 종류는 이 줄에서 읽는다. 종전에는 아래에서 정하는 `종` 을 먼저 읽어 첫 줄에서 UnboundLocalError(관문 집계 실패),
            # 그 뒤로는 앞 줄의 종류를 물려 써 뿌리 없는 줄이 「확인 불가」 줄 뒤에 오면 칸 단위로 잘못 묶였다
            if x.get("종류") in set(설.get("칸단위묶음") or []):
                묶 = "%s · %s · %s" % (x.get("출처"), x.get("종류"), 번 or 글.split(":")[0].strip()[:40])
            else:
                묶 = "%s · %s" % (x.get("출처"), 번 if re.match(r"^R-\d+$", 번) else x.get("종류"))
        if i in 짝묶:                                       # 판정 13회차 H13-1. 원천 물음 줄을 가리키는 줄과 그 원천 물음 줄은 제 묶음
            묶 = 짝묶[i]
        종 = x.get("종류")
        층 = ("위" if 종 in (층설.get("위") or []) else "사람" if 종 in (층설.get("사람") or []) else
             "아래" if (종 in (층설.get("아래") or []) or any(글.startswith(낱) for 낱 in (설.get("아래낱말") or []))) else "보통")
        if x.get("층") == "기록":                            # 판정 10회차 D10-3. 글만 다른 새 판 신호(기록 층)
            층 = "기록"
        if x.get("분류칸글") is True:                        # 고침 32회(판정 18회차 H18-1). 판단값 `넘긴몫분류칸.층`
            층 = "%s" % (_분류칸설정().get("층") or "위")
        if x.get("엔진안닿음") is True or x.get("스위치값줄") is True:      # 판정 17회차. 워크북과 엔진이 어긋난 줄. 크기를 몰라도 낮게 두지 않는다(판단값 `넘긴몫엔진안읽음.안닿음층`)
            층 = "%s" % (_엔진안읽음설정().get("안닿음층") or "위")
            열0 = (재.get("원천") or {}).get("%s" % x.get("번호")) if x.get("엔진안닿음") is True else None
            if (isinstance(열0, list) and 열0 and all(v is None or (_수(v) and v == 0) for v in 열0)
                    and isinstance(_엔진안읽음설정().get("잔액0층"), str)):
                층 = _엔진안읽음설정()["잔액0층"]                 # 고침 37회(판정 23회차 에스원). 모든 열 잔액 0 인 행은 분류가 값에 닿지 않는다
                x["잔액0"] = True
        사값 = _사람값(x, 재) if 층 == "사람" and not w else None
        if 사값 is None and 글사값 and not w and 층 != "아래":
            사값 = 글사값
        if 사값 is None and not w and not 약걸림 and 층 != "아래" and not x.get("엔진안닿음") and not x.get("분류칸글"):
            사값 = _금액글값(글, 설, 재, 배, 단)            # 판정 10회차 D10-1. 글에 적힌 금액 차의 주주가치 몫
        b = 바닥.get(층) if 층 != "보통" or 사값 is None else 바닥.get("사람")
        if 사값 is not None:
            # 판정 12회차 S12-2. 셋째 값(기본 분류가 있는 원천 물음의 크기)이 있으면 값영향은 그 크기, 차례값은 감쇠한 첫째 값
            영 = 사값[2] if len(사값) > 2 else 사값[0]
            if 영 is not None:                            # 판정 13회차 D13-2. 스위치 줄은 크기 모름(None)일 수 있다
                x["값영향"] = round(영, 4)
            x["차례값"] = round(사값[0], 4) if 사값[0] >= 0.001 else -1.0
        if 사값 is not None and (사값[0] == 0 or not isinstance(b, (int, float)) or 사값[0] >= b):
            w, 까 = 사값[0], ("사람 몫. %s" % 사값[1]) if 사값[0] else 사값[1]
        elif isinstance(b, (int, float)) and b > w:
            w, 까 = float(b), "%s 몫(%s) 바닥%s" % ({"위": "critical", "사람": "사람"}.get(층, "사람" if 사값 is not None else 층), 종,
                                               ((". %s" % 사값[1]) if len(사값) > 2 else
                                                (". 값 영향 %s: %s" % (("%s%%" % _퍼(사값[0] * 100)) if 사값[0] >= 0.001 else "0.1% 미만", 사값[1])))
                                               if 사값 is not None else "")
            # 판정 12회차 K12-2. 값 영향을 모르는 사람 몫 줄이 글에 편입 앵커 크기(_앵커크기글)를 적으면 무게 까닭에 「크기 참고」 로 싣는다(매출 몫이라 무게로 쓰지 않는다)
            ak = _앵커크기re.search(글) if 사값 is None and 층 in ("사람", "보통") else None
            if ak:
                까 += ". 크기 참고: %s(매출 몫, 무게로 쓰지 않음)" % ak.group(1)
        if not w and 약걸림 and 층 != "아래" and isinstance(바닥.get("사람"), (int, float)):
            t, v, 말 = 약걸림
            w, 까 = float(바닥["사람"]), ("사람 몫(범위 근거 약: %s 의 %s %.1f%% 는 무게로 쓰지 않음. 까닭: %s. 같은 묶음의 처방 줄을 먼저 본다) 바닥"
                                         % (_뿌리글(t), re.sub(r"\s*%s$" % re.escape(_뿌리글(t)), "", 말), v * 100, _말자르기(근약[t], 120)))
            x["차례값"] = 0.0
        if not w and 사값 is None and 층 != "아래":
            for 꼴 in 설.get("사람바닥글꼴") or []:            # 판정 9회차 D9-3. 주당 변화가 아닌 값(결합 음수판 몫)은 사람 몫 바닥
                try:
                    m = re.search(꼴, 글)
                except re.error:
                    m = None
                if m and isinstance(바닥.get("사람"), (int, float)):
                    w, 까 = float(바닥["사람"]), "사람 몫(글: %s) 바닥" % m.group(0)[-40:]
                    break
        if not w and 사값 is None and 층 != "아래" and len(무뿌리) <= K:
            약뿌 = [t for t in 무뿌리 if t in 약]
            사바닥 = 바닥.get("사람")
            if 약뿌 and isinstance(사바닥, (int, float)):
                t = max(약뿌, key=lambda z: 약[z][0])
                ㄲ = ("%s" % (약[t][2] or "")).strip()
                w, 까 = float(사바닥), ("사람 몫(%s: %s 단독 변화 %.1f%% 는 무게로 쓰지 않음) 바닥"
                                       % ((("거친 바퀴 「%s」" if ㄲ.startswith("순위 내림") else "결합이 뺀 까닭 「%s」") % _말자르기(ㄲ, 80)) if ㄲ
                                          else "근거 약 · 다른 자 표지", 약[t][1], 약[t][0] * 100))
                # 판정 11회차 K11-0 · 판정 12회차 S12-4. 「무게로 쓰지 않음」 이라 적은 단독 변화는 까닭과 무관하게 차례 재료로도 쓰지 않는다(0).
                # 종전에는 기저 오류 · 기저 모름(판단값 `차례제외까닭`)만 뺐고 「축 아님」 영구 OPM 18.9% 가 차례값으로 남아 5번에 섰다
                x["차례값"] = 0.0
        # 판정 10회차 J10-1 · K10-1. 묶음 안 머리 차례: 사람이 정할 줄(근거.n · 기준 자리 · 원천 물음) 먼저, 진실발견이 끝낸 웹조사 줄은 뒤
        머 = 1
        근약바닥 = bool(약걸림) and "범위 근거 약" in ("%s" % (까 or ""))
        if 근약바닥:
            pass                                            # 범위 근거 약 뿌리의 무게를 쓰지 않은 줄은 처방 줄보다 앞에 서지 않는다(H10-1)
        elif 층 == "위" or _정의물음(x, 글, 머설.get("정의물음")):
            머 = -1                                         # 판정 11회차 O11-1. 사람이 정할 정의 물음은 결합 기준 자리보다 앞(critical 은 늘 머리, S11-2)
        elif 종 in set(머설.get("먼저종류") or []) or _글꼴맞음(글, 머설.get("먼저글꼴")):
            머 = 0
        else:
            mi = re.match(r"\s*\[(M-\d+-[0-9a-f]+)\b", 글)
            if mi and 진실.get(mi.group(1)) in set(머설.get("뒤진실발견") or []):
                머 = 2
        x["뿌리"] = [_뿌리글(t) for t in 무뿌리]
        x["묶음"] = 묶
        x["무게"] = round(w, 4)
        x["층"] = 층
        x["무게까닭"] = 까
        x["머리"] = 머
        if x.get("엔진안닿음") is True or x.get("분류칸글") is True:
            # 판정 17회차. 같은 층 안 차례는 그 행 기준일 금액 ÷ 기준 주주가치(분류로는 값이 바뀌지 않아 값영향은 적지 않는다). 모르면 0
            열 = (재.get("원천") or {}).get("%s" % x.get("번호"))
            v = 열[-1] if isinstance(열, list) and 열 else None
            주 = 재.get("주주가치원")
            x["차례값"] = round(abs(v) / 주, 4) if (_수(v) and 주) else 0.0
            x["무게까닭"] = ("%s. 적은 분류가 엔진에 닿지 않아 워크북과 엔진이 어긋남(분류 크기 0, 행 기준일 금액 %s)" if x.get("엔진안닿음") is True else
                          "%s. 13번 분류 칸(가정 소비처, 그 키가 없으면 원천근거 넷째 칸) 글이 분류 이름과 정확히 같지 않아 적은 글과 엔진이 읽는 분류가 어긋날 수 있음(크기 모름, 행 기준일 금액 %s)") % (
                까 or "", _억글(abs(v)) if _수(v) else "모름")
            if x.pop("잔액0", None):
                x["무게까닭"] = ("모든 열 잔액 0 인 행이라 분류가 어디에 닿든 값이 바뀌지 않음(층 「%s」, 판단값 `넘긴몫엔진안읽음.잔액0층`). "
                              "워크북 13번 분류와 15번 I-28 은 그대로 맞춘다" % 층)
        if x.get("스위치값줄") is True:
            # 고침 36회(S22-1). 엔진이 받지 않는 스위치 값 줄. 차례는 그 스위치가 갈래를 정하는 13번 행 기준일 금액 합 ÷ 기준 주주가치
            vs = [((재.get("원천") or {}).get("%s" % n) or [None])[-1] for n in x.get("스위치행") or []]
            합 = sum(abs(v) for v in vs if _수(v))
            주 = 재.get("주주가치원")
            x["차례값"] = round(합 / 주, 4) if (합 and 주) else 0.0
            갈, 뜻 = x.get("스위치갈래"), x.get("스위치뜻")
            # 고침 37회(판정 23회차 코웨이). 「포함 」 처럼 뜻과 같은 갈래로 계산되는 꼴은 「다른 갈래」 라 적지 않는다
            if x.get("스위치멈춤"):
                말 = "스위치 값이 받는 값이 아니라 엔진이 스키마 오류로 멈춤"
            elif x.get("스위치빈"):
                말 = "키가 있고 값이 비어 엔진이 키 없음 기본과 다른 「%s」 갈래로 계산함" % 갈
            elif 뜻 and 갈 == 뜻:
                말 = "스위치 값 꼴이 받는 값과 정확히 같지 않으나 지금은 적은 뜻과 같은 「%s」 갈래로 계산됨(꼴만 고친다)" % 갈
            elif 뜻 and 갈:
                말 = "스위치 값을 받는 값으로 읽지 못해 적은 뜻 「%s」%s 다른 「%s」 갈래로 계산됨" % (뜻, _조사(뜻, "과", "와"), 갈)
            elif 갈:
                말 = "스위치 값이 받는 값이 아닌 글이라 「%s」 갈래로 계산됨" % 갈
            else:
                말 = "스위치 값이 받는 값이 아니고 엔진 갈래를 이 도구가 읽지 못함"
            x["무게까닭"] = "%s. %s(스위치 행 기준일 금액 %s)" % (까 or "", 말, _억글(합) if 합 else "모름")
    return 줄


def _보존조각(회차):
    """판정 12회차 D12-3. `_회차실행/보존.json` 에서 {단계: [옮길칸 「주의」 하위 글 조각]}. 「주의」 칸이 있는 단계만(조각이 없으면 빈 목록).
    조각은 보존본 · 새 산출 글에서 「」 · 굵게 · 「(줄임)」 을 걷은 것으로, 판단값 `넘긴몫옛주의.보존조각최소` 글자 이상만."""
    보존 = _읽기(os.path.join(회차, "_회차실행", "보존.json"))
    최소 = _설정수(_옛설, "보존조각최소", 15)
    낸 = {}
    for y in (보존 if isinstance(보존, list) else ((보존 or {}).get("보존") or []) if isinstance(보존, dict) else []):
        if not (isinstance(y, dict) and y.get("보존")):
            continue
        for c in y.get("옮길칸") or []:
            if not (isinstance(c, dict) and c.get("키") == "주의"):
                continue
            조각 = 낸.setdefault("%s" % (y.get("단계") or "?"), [])
            for h in c.get("하위") or []:
                for v in ((h.get("보존본"), h.get("새산출")) if isinstance(h, dict) else ()):
                    t = re.sub(r"\s*\(줄임\)\s*」?$", "", re.sub(r"\*\*", "", "%s" % (v or ""))).strip().lstrip("「").rstrip("」").strip()
                    if len(t) >= 최소 and t not in 조각:
                        조각.append(t)
    return 낸


def _보존뿌리(x, 보존조각):
    """판정 12회차 D12-3. 줄이 설 보존본 뿌리(「보존본:단계」) 또는 None. 보존본 줄은 제 단계. 자체검사 줄은 글(그 줄이 적은 모순 장부 주의 전문 포함)에
    보존본 옮길칸 「주의」 하위 글 조각이 있으면 그 단계. 「옛 원천 주의」 줄은 조각이 없어도 원천 단계 보존본에 「주의」 칸이 있으면 원천 단계."""
    if not 보존조각:
        return None
    글 = "%s" % (x.get("글") or "")
    if x.get("종류") == "보존본":
        m = re.match(r"\s*(\S+) 단계:", 글)
        return ("보존본:%s" % m.group(1)) if m and m.group(1) in 보존조각 else None
    if not ("%s" % (x.get("출처") or "")).startswith("자체검사"):
        return None
    본 = re.sub(r"\*\*", "", 글 + " " + " ".join(_모순글.get(i, "") for i in re.findall(r"M-\d+-[0-9a-f]+", 글)))
    for 단계, 조각 in 보존조각.items():
        if any(t in 본 for t in 조각):
            return "보존본:%s" % 단계
    if "옛 원천 주의" in 글 and "원천" in 보존조각:
        return "보존본:원천"
    return None


def _금액글값(글, 설, 재, 배, 단):
    """판정 10회차 D10-1. 글의 금액 차(판단값 `금액글꼴`, 첫 괄호가 가정 금액 단위 금액) ÷ 기준 주주가치. 돌려주는 것 (몫, 까닭) 또는 None."""
    주 = 재.get("주주가치원")
    if not (주 and _수(배.get(단))):
        return None
    for 꼴 in 설.get("금액글꼴") or []:
        try:
            m = re.search(꼴, 글)
        except re.error:
            continue
        if not m:
            continue
        try:
            v = abs(float(m.group(1).replace(",", "").replace("−", "-"))) * 배[단]
        except (ValueError, IndexError):
            continue
        return v / 주, "글의 금액 차 %s ÷ 주주가치 %s(세전)" % (_억글(v), _억글(주))
    return None


def _정렬값(x):
    """(아래 층 뒤, 무게 큰 것 먼저, 바닥 동률 안 차례값 큰 것 먼저). 차례값은 값 영향 · 거친 바퀴 단독 크기(K10-3), 「0.1% 미만」 은 -1 로 뒤."""
    차 = x.get("차례값")
    if 차 is None:
        차 = x.get("값영향") or 0.0
    return (1 if x.get("층") == "아래" else 0, -(x.get("무게") or 0.0), -차)


def _무게줄(xs):
    """묶음의 무게를 주는 줄(묶음 안 _정렬값 이 가장 앞인 줄). 머리 줄과 다를 수 있다(J10-1 · K10-1)."""
    return min(xs, key=_정렬값)


def _값모름(x):
    """사람 몫 바닥으로 선 줄인데 값 영향을 모른다(K10-2)."""
    return "바닥" in ("%s" % (x.get("무게까닭") or "")) and x.get("값영향") is None and x.get("층") in ("사람", "보통")


def 묶음차례(줄):
    """보일 줄(미결 · 사유 없음)을 묶음으로 모아 무게 순으로 돌려준다: [(묶음, [줄])]. 묶음 차례는 묶음 안 가장 무거운 줄로 잰다.
    판정 10회차 J10-1 · K10-1. 묶음 안은 머리(0 사람이 정할 줄 · 1 보통 · 2 진실발견이 끝낸 웹조사 줄) 다음 무게 순(같으면 장부 차례)."""
    모 = {}
    for i, x in enumerate(줄):
        모.setdefault(x.get("묶음") or x["키"], []).append((i, x))
    낸 = []
    for 묶, xs in 모.items():
        xs.sort(key=lambda z: (z[1].get("머리", 1), _정렬값(z[1]), z[0]))
        무 = min(xs, key=lambda z: (_정렬값(z[1]), z[0]))
        낸.append((묶, [x for _i, x in xs], 무))
    낸.sort(key=lambda z: (_정렬값(z[2][1]), z[2][0]))
    return [(묶, xs) for 묶, xs, _i in 낸]


def _무게글(x):
    """판정 9회차 S9-2. 층 바닥으로 받은 무게는 값 영향처럼 읽히지 않게 「무게: critical」 · 「무게: 사람 몫(…)」 으로 적는다."""
    까 = "%s" % (x.get("무게까닭") or "")
    if not x.get("무게"):
        return ("무게 0(%s)" % 까) if 까 else "무게 없음"
    if 까.startswith("critical 몫"):
        return "무게: critical"
    if 까.startswith("사람 몫") and "바닥" in 까:
        안 = re.sub(r"^사람 몫\((.*)\) 바닥", r"\1", 까)
        안 = re.sub(r"^사람 몫\(([^()]*)\) 바닥\. ", r"\1. ", 안)
        return "무게: 사람 몫(%s)" % 안
    return "무게 %.1f%%%s" % (x["무게"] * 100, ("(%s)" % 까) if 까 else "")


def _말자르기(t, 길):
    """판정 9회차 H9-3. 글을 길 안에서 자르되 낱말 · 숫자 · 단위 가운데서 끊지 않는다(「약정 금액 5,0 …」). 길 안 마지막 빈칸에서 자른다."""
    t = "%s" % t
    if len(t) <= 길:
        return t
    끝 = 길
    if not t[길].isspace() and not t[길 - 1].isspace():
        빈 = t.rfind(" ", 0, 길)
        if 빈 > 길 * 0.6:
            끝 = 빈
    return t[:끝].rstrip()


def _열림말(x):
    """판정 11회차 H11-4. 다시 연 줄은 글 앞에 지난 사유를 짧게 보인다."""
    if not x.get("다시열림"):
        return ""
    return "[다시 열림: %s 새로 붙음. 지난 사유 「%s」] " % (x["다시열림"], _말자르기(((x.get("사유못닫음") or {}).get("사유") or ""), 40))


def _못닫음말(x):
    """판정 14회차(기록, 넷 회사 공통). 사유를 받지 않고 다시 연 줄은 거절 까닭(장부 JSON `사유못닫음.까닭`)을 로그 글 앞에 짧게 보인다.
    근거 약 표지로 다시 연 줄은 `_열림말` 이 보이므로 여기서는 싣지 않는다."""
    y = x.get("사유못닫음")
    if x.get("다시열림") or not isinstance(y, dict) or not y.get("까닭"):
        return ""
    def 짧(t, 길):
        t = "%s" % t
        return t if len(t) <= 길 else _말자르기(t, 길) + " …"
    return "[사유 못 닫음: 「%s」. 까닭: %s] " % (짧(y.get("사유") or "", 30), 짧(y["까닭"], 140))


def _옛합친말(x):
    """판정 13회차 J12-1 콘솔. 나뉜 줄을 모두 연 옛 합친 줄 사유는 글 끝(`_옛합친사유` 덧)이라 로그가 잘랐다. 로그 · 먼저 볼 것은 글 앞에 짧게 보인다.
    키는 덧을 붙이기 전 글로 세었으므로 바뀌지 않는다(장부 JSON 글은 그대로). 판정 13회차 K13-2. 나뉜 공유 키 줄의 옛 사유도 같은 꼴로 보인다."""
    if x.get("옛공유사유") and not x.get("옛합친사유"):
        return "[옛 공유 키 사유: 「%s」. 어느 물음 몫인지 못 골라 나뉜 줄을 모두 엶. 맞는 줄에 `--사유`] " % _말자르기(x["옛공유사유"], 60)
    if not x.get("옛합친사유"):
        return ""
    return "[옛 합친 줄 사유: 「%s」. 어느 주의 몫인지 못 골라 나뉜 줄을 모두 엶. 맞는 줄에 `--사유`] " % _말자르기(x["옛합친사유"], 60)


def _보일글(x):
    """로그에 싣는 글. 앞에 보인 옛 합친 줄 사유 덧은 글 끝에서 뗀다."""
    글 = "%s" % (x.get("글") or "")
    if x.get("옛공유사유"):
        글 = 글.split(" (옛 공유 키 사유: ")[0]
    return 글.split(" (옛 합친 줄 사유: ")[0] if x.get("옛합친사유") else 글


def 먼저볼것거르기설정():
    """판정 13회차 S13-2. 판단값 `넘긴몫먼저볼것`(자체검사문턱.json). 없으면 빈 사전(종전 거르기: 출처 · 종류마다 하나, 차례값 0 줄도 그 자리)."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫먼저볼것") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def 먼저볼것(차례, 설):
    """「먼저 볼 것」: 묶음마다 머리 줄 하나(무게는 묶음의 무게 줄). 무게가 문턱 이상인 묶음을 최대 수까지, 모자라면 최소 수까지 다음 묶음으로 채운다(판단값 `먼저볼것`).
    판정 10회차 S10-2. 같은 출처 · 종류 거르기는 사람 몫 바닥 동률 묶음에만 건다(값 영향으로 선 묶음은 거르지 않는다)."""
    p = 설.get("먼저볼것") or {}
    최소, 최대, 문턱 = int(p.get("최소") or 5), int(p.get("최대") or 10), float(p.get("문턱") or 0.0)
    사바닥 = (설.get("바닥") or {}).get("사람")
    후보 = [i for i, (_m, xs) in enumerate(차례) if _무게줄(xs).get("층") != "아래" and (_무게줄(xs).get("무게") or 0.0) >= 문턱]
    # 같은 무게의 사람 몫이 여럿이면(원천 물음 네 줄 따위) 출처 · 종류가 다른 것을 먼저 고른다(공급자금융이 소비처 물음 뒤에 묻히지 않게)
    # 판정 13회차 S13-2. 차례값(크기)이 있는 줄은 같은 출처 · 종류라도 판단값 `넘긴몫먼저볼것.크기같은출처한도` 까지 들인다.
    # 차례값이 0 이하인 바닥 줄(「무게로 쓰지 않음」 · 「0.1% 미만」)은 거르기에서 밀린 줄보다도 뒤에 둔다
    거 = 먼저볼것거르기설정()
    한도 = _설정수(거, "크기같은출처한도", 1)
    본, 첫, 뒤 = {}, [], []
    for i in 후보:
        x = _무게줄(차례[i][1])
        if not (isinstance(사바닥, (int, float)) and abs((x.get("무게") or 0.0) - 사바닥) < 1e-9):
            첫.append(i)
            continue
        차 = x.get("차례값")
        if 거.get("차례값0뒤로") and isinstance(차, (int, float)) and 차 <= 0:
            뒤.append(i)
            continue
        k = (x.get("출처"), x.get("종류"))
        if k not in 본 or (isinstance(차, (int, float)) and 차 > 0 and 본[k] < 한도):
            본[k] = 본.get(k, 0) + 1
            첫.append(i)
    고른 = (첫 + [i for i in 후보 if i not in 첫 and i not in 뒤] + 뒤)[:최대]
    고른 = sorted(i for i in 고른 if i not in 뒤) + [i for i in 고른 if i in 뒤]       # 차례값 0 이하 줄은 채울 때만, 맨 뒤에
    for i in range(len(차례)):
        if len(고른) >= 최소:
            break
        if i not in 고른:
            고른.append(i)
    고른 = [차례[i] for i in 고른]
    낸 = []
    for 묶, xs in 고른:
        머, 무 = xs[0], _무게줄(xs)
        y = {"묶음": 묶, "키": 머["키"], "줄수": len(xs), "무게": 무.get("무게"), "무게까닭": 무.get("무게까닭"),
             "층": 머.get("층"), "종류": 머.get("종류"), "글": _말자르기(_옛합친말(머) + _보일글(머), 160)}
        if 무 is not 머:
            y["무게줄"] = 무["키"]
        n = sum(1 for x in xs if _값모름(x))
        if n and n < len(xs) and any(x.get("값영향") is not None for x in xs):
            y["값영향모름"] = n
        낸.append(y)
    return 낸


def _보일경로(p, 기준):
    """고침 46회(미국시험 11 새 결함 7). 화면 글의 경로는 기준 폴더(회차 폴더) 기준 상대 경로로 보인다(사용자 홈 · 이름이 든 절대 경로를 찍지 않는다)."""
    try:
        return os.path.relpath(p, 기준)
    except ValueError:
        return os.path.basename(p)


def _회차경로(p, 회차=None):
    """고침 47회 Y33-3. 회차 폴더 잡기 경보 · 알림 글의 경로 기준을 하나로 둔다. 회차 폴더(회차)를 알면 「회차 폴더 이름/회차 안 상대 경로」,
    p 가 회차 밖이거나 회차를 모르면 p 의 폴더 이름 기준(「폴더 이름/파일 이름」)이다. 지금 폴더와 상관없이 같은 글이 나오고 절대 경로를 찍지 않는다."""
    p = os.path.abspath(p)
    if 회차:
        기 = os.path.abspath(회차)
        try:
            r = os.path.relpath(p, 기)
        except ValueError:
            r = os.pardir
        if r == os.curdir:
            return os.path.basename(기) or 기
        if not (r == os.pardir or r.startswith(os.pardir + os.sep)):
            return "%s/%s" % (os.path.basename(기), r.replace(os.sep, "/"))
    부 = os.path.basename(os.path.dirname(p))
    return "%s/%s" % (부, os.path.basename(p)) if 부 else (os.path.basename(p) or p)


def _회차표지(회차, 가정경로=None):
    """고침 48회 Y34-4. 링크 알림 · 경보에 회차 폴더 이름과 함께 적는 표지(「가정 파일 지문 앞 12자 …, 장부 작성 …」).
    이름이 같은 회차 사본(판정 18 · 34 의 adder_run12_코웨이 따위)을 가른다. 가정 파일이 없거나 장부가 없으면 그 뜻을 적는다.
    고침 49회 B35-4. 지문은 그 회차 가정 파일 바이트로 센 지문이다(장부 · 결과 파일에 적힌 지문이 아니다). 글에 그렇게 적는다."""
    낸 = []
    try:
        import 가정해시 as _해                                       # noqa: PLC0415
        g = _읽기(가정경로) if 가정경로 and os.path.isfile(가정경로) else None
        낸.append("가정 파일 지문 %s" % _해.전체(g)[:12] if isinstance(g, dict) else "가정 파일 없음")
    except Exception:                                              # noqa: BLE001
        낸.append("가정 파일 지문 못 셈")
    장 = _읽기(os.path.join(회차, "_raw", 파일이름)) if 회차 else None
    낸.append("장부(_raw/%s) 작성 %s" % (파일이름, 장.get("작성")) if isinstance(장, dict) and 장.get("작성") else "장부(_raw/%s) 없음" % 파일이름)
    return ", ".join(낸)


def _지금폴더이름():
    """고침 47회 Y33-3. 경보 글에 찍을 지금 폴더 이름(홈이면 「~」, 그 밖은 폴더 이름만)."""
    c = os.path.abspath(os.getcwd())
    return "~" if c == os.path.abspath(os.path.expanduser("~")) else (os.path.basename(c) or c)


def 로그글(장부, 낼, 보기, 설):
    """사람이 읽는 글(화면 · 회차실행 로그). 맨 앞 「먼저 볼 것」, 그다음 묶음 머리 아래 들여 쓴 줄(무게 순).
    줄 수가 판단값 `로그줄상한` 을 넘으면 무게가 낮은 줄부터 빼고 「외 N줄(종류별)」 을 적는다. 층 위 · 사람 줄은 빼지 않는다.
    줄 글은 판단값 `로그글자` 에서 자르고 「…」 를 단다(전문은 장부 JSON)."""
    요 = 장부["요약"]
    보일 = [x for x in 장부["줄"] if 미결상태(x)]
    차례 = 묶음차례(보일)
    길 = 설.get("로그글자") if isinstance(설.get("로그글자"), int) else 160
    상한 = 설.get("로그줄상한") if isinstance(설.get("로그줄상한"), int) else 10 ** 6

    def 자름(t):
        t = "%s" % t
        return t if len(t) <= 길 else _말자르기(t, 길) + " …"
    L = ["넘긴 몫: 전체 %d · 미결 %d%s · 묶음 %d%s%s" % (요["전체"], 요["미결"], (" · 사유로 닫힘 %d" % 요["사유로닫힘"]) if 요.get("사유로닫힘") else "",
                                                len(차례), (" · 까닭경보 %d(확인 값과 까닭 글이 엇갈림)" % 요["까닭경보"]) if 요.get("까닭경보") else "",
                                                ("  (장부 %s)" % 낼) if not 보기 else "")]
    # 판정 13회차 H13-3. 묶음 줄 수는 미결 줄 수다. 같은 묶음에 사유로 닫힌 줄이 있으면 그 수와 모두 몇 줄인지 함께 적는다(10줄 묶음을 「9줄」 로만 적었다)
    닫셈 = {}
    for y in 장부["줄"]:
        if ("%s" % (y.get("상태") or "")).startswith("사유로 닫힘") and y.get("묶음"):
            닫셈[y["묶음"]] = 닫셈.get(y["묶음"], 0) + 1

    def 닫힘말(묶, n):
        return (", 사유로 닫힘 %d줄 더, 모두 %d줄" % (닫셈[묶], n + 닫셈[묶])) if 닫셈.get(묶) else ""
    먼 = 장부.get("먼저볼것") or []
    if 먼:
        L.append("먼저 볼 것(묶음마다 맨 위 한 줄. 무게 = 값 영향 또는 사람 몫 바닥, 판단값 `넘긴몫정렬`):")
        for i, x in enumerate(먼, 1):
            덧 = (" · 무게 줄 %s" % x["무게줄"]) if x.get("무게줄") else ""
            덧 += (" · 값 영향 모름 %d줄" % x["값영향모름"]) if x.get("값영향모름") else ""
            L.append("  %d. [%s] %s · 묶음 %s(%d줄%s%s) · %s: %s" % (i, x["키"], _무게글(x), x["묶음"], x["줄수"], 닫힘말(x["묶음"], x["줄수"]), 덧, x["종류"],
                                                                자름(x["글"])))
    L += 엇갈림글(장부.get("엇갈림") or [], 자름)
    if 요.get("종류별미결"):
        L.append("종류별 미결: %s" % " · ".join("%s %d" % (k, n) for k, n in 요["종류별미결"].items()))
    남 = [(묶, list(xs)) for 묶, xs in 차례]

    def 셈():
        return sum(len(xs) + (1 if (len(xs) > 1 or 닫셈.get(_m)) else 0) for _m, xs in 남 if xs)
    뺀 = []
    while 셈() + len(L) + 1 > 상한:
        찾음 = False
        for 묶, xs in reversed(남):
            for x in reversed(xs):
                if x.get("층") not in ("위", "사람"):
                    xs.remove(x)
                    뺀.append(x)
                    찾음 = True
                    break
            if 찾음:
                break
        if not 찾음:
            break
    # 판정 8회차 S8-3. 뿌리가 여럿인 줄(손잡이 두 개를 함께 적는 결합 경보 따위)은 첫 뿌리 묶음에 서므로, 다른 뿌리 묶음 머리에 그 줄 키를 적는다
    참조 = {}
    for 묶, xs in 차례:
        조각 = set(("%s" % 묶).split(" · "))
        참조[묶] = [y["키"] for 묶2, ys in 차례 if 묶2 != 묶 for y in ys if 조각 & set(y.get("뿌리") or [])]

    def 닿음(묶):
        return (" · 다른 묶음에서 닿는 줄 %s" % " · ".join(참조[묶][:6])) if 참조.get(묶) else ""
    L.append("묶음별 미결(무게 순):")
    for (묶, 원), (_m, xs) in zip(차례, 남):
        if not xs:
            continue
        if len(원) > 1 or 닫셈.get(묶):                     # 판정 14회차 H14-3. 같은 묶음 줄이 사유로 닫혀 하나만 남아도 묶음 머리를 단다
            # 판정 10회차 K10-2. 묶음 머리 무게는 묶음 안 최대(무게 줄). 값 영향을 모르는 줄이 섞이면 그 수를 함께 적는다
            모름 = sum(1 for y in 원 if _값모름(y))
            모름글 = (" · 값 영향 모름 %d줄" % 모름) if 모름 and 모름 < len(원) and any(y.get("값영향") is not None for y in 원) else ""
            L.append("  [묶음 %s] %d줄%s%s · %s%s%s" % (묶, len(원), ("(%s)" % (("같은 묶음 %d줄 사유로 닫힘, 모두 %d줄" % (닫셈[묶], len(원) + 닫셈[묶]))
                                                                      if len(원) == 1 else 닫힘말(묶, len(원))[2:])) if 닫셈.get(묶) else "",
                                                    (" (여기 %d줄)" % len(xs)) if len(xs) < len(원) else "", _무게글(_무게줄(원)),
                                                  모름글, 닿음(묶)))
            for x in xs:
                L.append("      [%s] %s · %s: %s%s" % (x["키"], x["출처"], x["종류"], _열림말(x) + _못닫음말(x) + _옛합친말(x), 자름(_보일글(x))))
        else:
            x = xs[0]
            L.append("  [%s] %s%s · %s: %s%s%s" % (x["키"], ("%s · " % _무게글(x)) if x.get("무게") else "", x["출처"], x["종류"], _열림말(x) + _못닫음말(x) + _옛합친말(x), 자름(_보일글(x)),
                                               닿음(묶)))
    if 뺀:
        종 = {}
        for x in 뺀:
            종[x["종류"]] = 종.get(x["종류"], 0) + 1
        L.append("외 %d줄(무게가 낮은 줄. 종류별 %s). 전문은 %s" % (len(뺀), " · ".join("%s %d" % kv for kv in sorted(종.items(), key=lambda z: -z[1])),
                                                    "_raw/넘긴몫.json"))
    return L


# ── 고침 32회(text-32, 판정 18회차 E-까닭 · 조사 · 안내 글). 판단값 `넘긴몫보이기`(자체검사문턱.json).
def 보이기설정():
    """판단값 `넘긴몫보이기`. 없으면 빈 사전(까닭경보말 · 글수꼴을 보지 않고, 숫자는 종전대로 단위를 가리지 않고 견준다)."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫보이기") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def _확인값들(t):
    """구조 대상 t 의 지금 값(받힌 확인 값과 같다) 글 목록. 분류는 별칭을 맞춘 이름."""
    별 = 결정대조설정().get("별칭") or {}
    if t.get("스위치"):
        return ["%s" % t["스위치"][1]]
    if t["갈래"] == "분류":
        안읽 = _사유재료.get("엔진안읽음") or set()
        분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
        return [별.get(v, v) for v in ((분 if n in 안읽 else v) for n, v, _w in t["행"]) if v]
    if t["갈래"] == "원가대응":
        return ["%s" % v for v in t["줄"].values()]
    return [_수글(v) for v in t.get("값") or []]


def _까닭경보말(s, t):
    """확인 값으로 닫힌 줄의 까닭 글에서 평가 · 철회 · 반대 말(`까닭경보말`)과 글로 쓴 수(`글수꼴`) 조각. 닫는 조건이 아니다(사람이 보게 한다)."""
    p = 보이기설정()
    if not p:
        return []
    대 = 결정대조설정()
    별 = 대.get("별칭") or {}
    값들 = _확인값들(t)
    붙값 = {_붙임(별.get(v, v)) for v in 값들}
    찾을 = {w for w in 붙값 if w} | {_붙임(k) for k, v in 별.items() if isinstance(k, str) and _붙임(v) in 붙값}
    찾을 |= {_붙임(w) for w in 대.get("부정지시말") or [] if isinstance(w, str) and _붙임(w)}
    창 = p.get("앞창") if isinstance(p.get("앞창"), int) and not isinstance(p.get("앞창"), bool) else 14
    낸 = []
    경설 = 까닭경보설정()                                   # 고침 33회(판정 19회차 W1 다). 결정 동사 · 반대 판단 꼴(`넘긴몫까닭경보.까닭경보말`)을 더한다
    for e in list(p.get("까닭경보말") or []) + list(경설.get("까닭경보말") or []):
        if not (isinstance(e, dict) and isinstance(e.get("꼴"), str) and e["꼴"]):
            continue
        if e.get("갈래") and t["갈래"] not in e["갈래"]:
            continue
        if e.get("맞는확인") and 붙값 & {_붙임(별.get(w, w)) for w in e["맞는확인"] if isinstance(w, str)}:
            continue
        try:
            for m in re.finditer(e["꼴"], s):
                if e.get("앞에확인") and not any(w in _붙임(s[max(0, m.start() - 창):m.start()]) for w in 찾을):
                    continue
                if e.get("앞이확인으로") and _앞확인으로(s[max(0, m.start() - 창):m.start()], t, 찾을):
                    continue
                if _미루기말앞(s, m.start()):             # 고침 36회. 「홀드 해제 · 임시 조치 아님」 은 미루기를 푼 말이다
                    continue
                낸.append("평가 · 철회 · 반대 말 「%s」" % m.group(0).strip())
                break
        except re.error:
            continue
    for 꼴 in list(p.get("글수꼴") or []) + list(경설.get("글수덧꼴") or []) if p else []:
        try:
            for m in (re.finditer(꼴, s) if isinstance(꼴, str) and 꼴 else []):
                if _글수같음(m.group(0), t):                 # 고침 33회(W1 라). 읽을 수 있는 글로 쓴 수가 지금 값과 같으면 세지 않는다
                    continue
                낸.append("글로 쓴 수 「%s」" % m.group(0).strip())
        except re.error:
            continue
    return list(dict.fromkeys(낸))


def _수단위갈래(u):
    return {"%p": "%", "%": "%"}.get(u or "", u or "")


def _사실수거름(s, m, 단위, 확인):
    """숫자 줄 까닭 글의 숫자 m 을 견주지 않고 거를까(판단값 `넘긴몫보이기.사실수같은단위만`). 숫자 뒤가 결정 꼴(`결정수꼴`, 「가 맞다」 · 「로 둔다」)이면
    늘 견준다. 아니면 숫자 뒤가 회사 실적을 말하는 꼴(`사실수뒤꼴`, 「…이라」 · 「오른」 · 「넘게」)이거나, 단위가 `비율단위` 밖(일 · 배)인데 확인 값에
    그 단위가 없으면 거른다(오뚜기 「지급 조건이 45일이라」 대 확인 46). 확인 값을 모르면 거르지 않는다."""
    p = 보이기설정()
    if not p.get("사실수같은단위만") or 확인 is None:
        return False
    뒤 = s[m.end():]
    try:
        if _결정수뒤(뒤):                                # 고침 33회. 결정수덧꼴(늘린다 · 줄인다 · 되돌림)도 결정 꼴이다
            return False
        if p.get("사실수뒤꼴") and re.match(p["사실수뒤꼴"], 뒤):
            return True
    except re.error:
        pass
    비율 = {_수단위갈래(u) for u in (p.get("비율단위") or ["%", "%p", "bp", ""]) if isinstance(u, str)}
    u = _수단위갈래(단위)
    if u in 비율:
        return False
    return u not in {_수단위갈래(w) for w in re.findall(r"\d\s*(%p|%|bp|일|배)", "%s" % 확인)}



# ── 고침 33회(warn-33, 판정 19회차 W1 · W2 · W5). 판단값 `넘긴몫까닭경보`(자체검사문턱.json). 까닭경보는 닫는 조건이 아니다(결정은 확인 값이 받는다).
def 까닭경보설정():
    """판단값 `넘긴몫까닭경보`. 없으면 빈 사전(종전대로 본다)."""
    d = _읽기(설정파일)
    v = d.get("넘긴몫까닭경보") if isinstance(d, dict) else None
    v = v.get("값") if isinstance(v, dict) else None
    return v if isinstance(v, dict) else {}


def _결정수뒤(뒤):
    """숫자 바로 뒤 글이 결정 꼴(`넘긴몫보이기.결정수꼴` · `넘긴몫까닭경보.결정수덧꼴`)인가."""
    for 꼴 in (보이기설정().get("결정수꼴"), 까닭경보설정().get("결정수덧꼴")):
        try:
            if isinstance(꼴, str) and 꼴 and re.match(꼴, 뒤):
                return True
        except re.error:
            continue
    return False


def _퍼센트글맞춤(s):
    """「3 퍼센트 · 3 프로 · 1 퍼센트 포인트 · 20 비피」 를 「3% · 1%p · 20bp」 로(숫자 견줌이 읽게)."""
    s = re.sub(r"(\d)\s*(?:퍼센트|프로)\s*포인트", r"\1%p", s)
    s = re.sub(r"(\d)\s*(?:퍼센트|프로(?![가-힣A-Za-z]))", r"\1%", s)
    return re.sub(r"(\d)\s*(?:비피|베이시스(?:\s*포인트)?)", r"\1bp", s)


def _자리값(앞, 값, 자리말):
    """값이 여럿인 숫자 줄에서 숫자 바로 앞의 자리 말(판단값 `넘긴몫까닭경보.자리앞꼴` · `자리낱말`)이 가리키는 자리 [(값, 자리 말)]. 없으면 빈 목록."""
    경 = 까닭경보설정()
    if len(값) < 2 or len(자리말) != len(값) or not isinstance(경.get("자리앞꼴"), str):
        return []
    try:
        m = re.search(경["자리앞꼴"], 앞[-16:])
    except re.error:
        return []
    if not m:
        return []
    표 = 경.get("자리낱말") if isinstance(경.get("자리낱말"), dict) else {}
    낸 = []
    for v, 말 in zip(값, 자리말):
        조각 = [w.strip() for w in re.split(r"\s*·\s*", "%s" % 말)] + ("%s" % 말).split()
        if any(m.group(1) in (표.get(c) or []) for c in 조각):
            낸.append((v, 말))
    return 낸


def _수까닭조각(s, x, 설, t, 확인):
    """숫자 줄 까닭 글의 숫자 가운데 지금 값(t["값"])과 다른 것의 조각. 단위(% · %p · bp · 일 · 배)가 붙었거나 소수인 수는 종전대로 견준다.
    고침 33회(판정 19회차 W1). (가) 아스키 음수(「-5%」 · 「-0.05」)는 부호까지 읽어 음수 값과 견준다. (나) 단위 없는 정수 · 천 단위 쉼표 수 · 큰 금액 단위
    (판단값 `넘긴몫까닭경보.큰수단위`)는 숫자 바로 뒤가 결정 꼴일 때만 견주고 연도(`연도꼴`)는 빼고 본다. (바) 지금 값이 비면 거르고 남은 숫자는 모두 조각.
    (사) 값이 여럿이면 숫자 바로 앞 자리 말(TV · 비관 따위)의 자리 값과만 견준다. 범위(「17.4~19.5%」)의 수, 가정 번호 · 13번 n, 도구가 적은 무게 숫자는 빼고 본다."""
    경 = 까닭경보설정()
    s = _퍼센트글맞춤(s)
    큰 = [w for w in 경.get("큰수단위") or [] if isinstance(w, str) and w]
    단위꼴 = "|".join(["%p", "%", "bp", "일", "배"] + [re.escape(w) for w in sorted(큰, key=len, reverse=True)])
    연도 = 경.get("연도꼴") if isinstance(경.get("연도꼴"), str) else r"^(?:19|20)\d{2}$"
    값 = [v for v in (t.get("값") or []) if isinstance(v, (int, float))]
    낸 = []
    for m in re.finditer(r"(?<![\w.,~∼-])(?:(-)\s?)?(\d[\d,]*\.\d+|\d[\d,]*\d|\d)\s*(" + 단위꼴 + r")?(?![\d~∼])", s):
        부, 글, 단위 = m.group(1) or "", m.group(2), m.group(3) or ""
        if re.search(r"(?:[AR]-|M-\d+-|근거\.|1[23]번\s*)$", s[:m.start()]) or re.match(r"\s*(?:%p|%|bp)?\s*[~∼]", s[m.end():]):
            continue
        try:
            사실앞 = bool(isinstance(경.get("사실수앞꼴"), str) and re.search(경["사실수앞꼴"], s[max(0, m.start() - 16):m.start()]))
        except re.error:
            사실앞 = False
        if (사실앞 or 단위 == "%p") and not _결정수뒤(s[m.end():]):
            continue                                    # 실적을 말한 숫자 · 차이(%p)는 결정 꼴 뒤일 때만 견준다
        if 단위 in 큰 or not (단위 or "." in 글 or 부):
            if not _결정수뒤(s[m.end():]) or (not 단위 and re.match(연도, 글.replace(",", ""))):
                continue
        if _무게수인가(글 + 단위, x, 설) or _사실수거름(s, m, 단위, 확인):
            continue
        표 = "%s%s%s" % (부, 글, 단위)
        if not 값:
            낸.append("숫자 「%s」(지금 값 빔)" % 표)
            continue
        자 = _자리값(s[:m.start()], 값, t.get("자리말") or [])
        기 = [v for v, _ in 자] if 자 else 값
        if 부:
            기 = [v for v in 기 if v < 0]
        수들 = 기 if (단위 in ("%", "%p", "bp") or 단위 in 큰) else (기 + [v * 100 for v in 기])
        if not (수들 and _수같음(글, 단위 if (단위 in ("%", "%p", "bp") or 단위 in 큰) else "", 수들)):
            조 = ("숫자 「%s」(%s 자리 지금 %s)" % (표, " · ".join(dict.fromkeys(w for _, w in 자)), ", ".join(_수글(v) for v, _ in 자))) if 자 else "숫자 「%s」" % 표
            if 조 not in 낸:
                낸.append(조)
    return 낸


def _값말함(s):
    """고침 33회(판정 19회차 W2 · W1 바). 견줄 지금 값이 없는 줄(못세움 · 빈 숫자 · 빈 구조 칸)의 까닭 글이 값이나 결정을 말한 조각
    (판단값 `넘긴몫까닭경보.값말함꼴`: 수 + 결정 동사, 「…한 것으로 본다」, 「예로 선언」). 가정 번호 · 13번 n · 연도 범위 뒤 숫자는 빼고 본다."""
    낸 = []
    s = _퍼센트글맞춤(s)
    for 꼴 in 까닭경보설정().get("값말함꼴") or []:
        try:
            for m in (re.finditer(꼴, s) if isinstance(꼴, str) and 꼴 else []):
                if re.search(r"(?:[AR]-|M-\d+-|근거\.|1[23]번\s*|[~∼])$", s[:m.start()]):
                    continue
                w = "값 · 결정 말 「%s」" % m.group(0).strip()
                if w not in 낸 and not any(m.group(0).strip() in v for v in 낸):
                    낸.append(w)
        except re.error:
            continue
    return 낸


def _원가대응다른말(s, t):
    """고침 33회(판정 19회차 W2). 원가 줄 대응 줄 까닭 글의 「분류기 줄 3 · 6 은 원가 줄 4 로 둔다」 가 지금 대응과 다르면 그 조각."""
    지 = {"%s" % k: _붙임(v) for k, v in (t.get("줄") or {}).items()}
    낸 = []
    for m in re.finditer(r"(?:분류기\s*)?줄\s*((?:\d+\s*(?:·|,|및|과|와)?\s*)+?)\s*(?:은|는|을|를)?\s*\S{0,6}?\s*(?:가정\s*)?원가\s*줄\s*(\d+)\s*(?:으로|로|에)\s*(?:둔|두|본|보|넣|옮|잡|붙|모)", s):
        b = m.group(2)
        for a in re.findall(r"\d+", m.group(1)):
            if a in 지 and 지[a] != _붙임(b):
                낸.append("원가 줄 대응 「%s」" % m.group(0).strip())
                break
    return list(dict.fromkeys(낸))


def _앞확인으로(앞, t, 찾을):
    """판단값 `앞이확인으로` 의 말 바로 앞이 「<확인 값>(으)로」 인가(「이자부부채로 옮긴다」 를 이자부부채 확인에, 「0.03 으로 올린다」 를 0.03 확인에)."""
    m = re.search(r"(\S+?)\s*(?:으로|로)\s*$", 앞)
    if not m:
        return False
    w = m.group(1).strip("「」\"'`")
    별 = 결정대조설정().get("별칭") or {}
    if _붙임(w) in 찾을 or _붙임(별.get(w, w) if isinstance(별.get(w, w), str) else w) in 찾을:
        return True
    n = re.fullmatch(r"(-?)(\d[\d,]*(?:\.\d+)?)(%p|%|bp)?", _퍼센트글맞춤(w))
    값 = [v for v in (t.get("값") or []) if isinstance(v, (int, float))] if t.get("갈래") == "숫자" else []
    if n and 값:
        기 = [v for v in 값 if v < 0] if n.group(1) else 값
        u = n.group(3) or ""
        return bool(기) and bool(_수같음(n.group(2), u, 기 if u else (기 + [v * 100 for v in 기])))
    return False


_한글숫자 = {"영": 0, "공": 0, "일": 1, "이": 2, "삼": 3, "사": 4, "오": 5, "육": 6, "칠": 7, "팔": 8, "구": 9}
_한글자리 = {"십": 10, "백": 100, "천": 1000}
_토박이수 = {"한": 1, "두": 2, "세": 3, "네": 4, "다섯": 5, "여섯": 6, "일곱": 7, "여덟": 8, "아홉": 9, "열": 10}


def _한글수(w):
    """「오 · 천오백 · 영점팔 · 이백 · 다섯」 을 수로. 못 읽으면 None."""
    w = re.sub(r"\s+", "", w)
    if w in _토박이수:
        return float(_토박이수[w])
    m = re.fullmatch(r"([영공일이삼사오육칠팔구십백천]+)(?:점([영공일이삼사오육칠팔구]+))?", w)
    if not m:
        return None
    합, 지금 = 0, 0
    for c in m.group(1):
        if c in _한글숫자:
            지금 = 지금 * 10 + _한글숫자[c] if 지금 else _한글숫자[c]
        else:
            합 += (지금 or 1) * _한글자리[c]
            지금 = 0
    v = float(합 + 지금)
    if m.group(2):
        v += float("0." + "".join("%d" % _한글숫자[c] for c in m.group(2)))
    return v


def _글수같음(글, t):
    """글로 쓴 수 조각(글)을 읽을 수 있고 숫자 줄의 지금 값과 같으면 참(「오%」 를 0.05 줄에). 배 · 반 · 분의 · 날수는 늘 다른 말로 본다."""
    if t.get("갈래") != "숫자" or not t.get("값"):
        return False
    m = re.fullmatch(r"\s*([가-힣]+?)\s*(퍼센트\s*포인트|퍼센트|프로|%p|%|bp|비피|베이시스)?\s*(?:으로|로|이|가|을|를|억|만)?\s*", 글)
    if not m:
        return False
    v = _한글수(m.group(1))
    if v is None:
        return False
    u = {"퍼센트포인트": "%p", "퍼센트": "%", "프로": "%", "비피": "bp", "베이시스": "bp"}.get(re.sub(r"\s+", "", m.group(2) or ""), m.group(2) or "")
    값 = [v2 for v2 in t["값"] if isinstance(v2, (int, float))]
    글수 = ("%.10g" % v)
    return bool(_수같음(글수, u, 값 if u else 값 + [v2 * 100 for v2 in 값]))


def _미루기꼴들(설):
    """`넘긴몫사유.미루기꼴` 과 덧꼴(`넘긴몫까닭경보.미루기꼴`)."""
    return list(설.get("미루기꼴") or []) + list(까닭경보설정().get("미루기꼴") or [])


def _미루기결정자리(s, 설):
    """고침 33회(판정 19회차 W5). 미루기 말이 문장 끝 서술(결정 자리)에 있으면 그 말. 미루기 말 뒤 남은 글이 판단값 `넘긴몫까닭경보.미루기끝자` 글자
    이하이고 그 안에 까닭 꼴(`넘긴몫사유.까닭꼴`) · 숫자가 없으면 결정 자리다(「…라서. 운전자본 유지를 검토함」 · 「우선 유지함」 · 「다음 회차에 다시 본다」)."""
    끝자 = _설정수(까닭경보설정(), "미루기끝자", 8)
    for 문 in re.split(r"[.!?;\n]+|(?<=[다함임음])\s*,\s*", s):
        문 = 문.strip(" \t·,)」\"'")
        if not 문:
            continue
        for 꼴 in _미루기꼴들(설):
            try:
                ms = list(re.finditer(꼴, 문)) if isinstance(꼴, str) and 꼴 else []
            except re.error:
                continue
            for m in ms:
                꼬리 = 문[m.end():].strip()
                if re.match(r"(?:없|아니|아님|않)", 꼬리):          # 「회신 대기 없이 정함」 · 「확인 필요 없음」 은 미루기가 아니다
                    continue
                if _미루기아님(문, m):                       # 고침 34회(판정 20회차 W5). 「보류할 까닭이 없다 · 미정이던 것」 은 미루기가 아니다
                    continue
                if _완료뒤재검토(s[:max(0, s.find(문))], 문):  # 고침 43회(판정 29회차 J29-7). 앞 문장이 확정 · 완료면 다음 분기 재검토는 미루기가 아니다
                    continue
                if len(re.sub(r"\s+", "", 꼬리)) <= 끝자 and not re.search(r"\d", 꼬리) and not _꼴있음(꼬리, 설.get("까닭꼴")):
                    return m.group(0).strip() or 문
                # 고침 37회(대한유화 판정 23 미루기 놓침). 꼬리가 미루기를 잇거나 해소를 부정하면(「보류를 이번에도 이어간다 · 풀지 못했다」) 결정 자리다
                for 키 in ("미루기잇는꼴", "미루기해소부정꼴"):
                    꼴2 = 까닭경보설정().get(키)
                    try:
                        if isinstance(꼴2, str) and 꼴2 and re.search(꼴2, 꼬리):
                            return m.group(0).strip() or 문
                    except re.error:
                        pass
    return None


# ── 고침 34회(warn-34, 판정 20회차 W1 · W2 · W5 잔여). 까닭경보의 기본을 뒤집는다. 판단값 `넘긴몫까닭경보`(결정꼴 · 지금말 · 숫자견줌 · 강한미루기꼴 따위).
#    확인 값으로 닫힌 줄의 까닭 글에서 결정 꼴(닫힌 동사 목록)의 대상이 지금 값으로 읽힐 때만 경보를 내지 않는다. 그 밖은 모두 까닭경보다(막지 않는다).

def _미루기아님(s, m):
    """미루기 말 m 이 부정 · 해소 꼴(판단값 `넘긴몫까닭경보.미루기부정꼴` · `미루기부정창` · `미루기아님꼴`)이면 참(「향후 재검토 계획 없음」 · 「보류할 까닭이 없다」)."""
    경 = 까닭경보설정()
    # 고침 37회(판정 23회차 N23-2). 미루기 말 뒤 같은 문장이 해소를 부정하거나 뒤로 미루면(「홀드 해제 전까지 · 보류를 풀지 않았다 · 해제는 회신 뒤」,
    # 판단값 `미루기해소부정꼴`) 미루기 그대로다. 해소 · 부정 · 사실 꼴보다 먼저 본다
    해부 = 경.get("미루기해소부정꼴")
    try:
        if isinstance(해부, str) and 해부 and re.search(해부, re.split(r"[.!?;\n]", s[m.start():], 1)[0]):
            return False
    except re.error:
        pass
    for 꼴 in 경.get("미루기아님꼴") or []:
        try:
            if isinstance(꼴, str) and 꼴 and re.match(꼴, s[m.start():]):
                return True
        except re.error:
            continue
    영부 = 경.get("미루기영어부정앞꼴")                   # 고침 45회(Q31-3). 「not draft · no draft pending · 13 row 46 pending」 은 이 줄의 미루기가 아니다
    try:
        if isinstance(영부, str) and 영부 and re.search(r"[A-Za-z]", m.group(0)) and re.search(영부, re.split(r"[.!?;,\n(]", s[:m.start()])[-1]):
            return True
    except re.error:
        pass
    if _초안버림(s, m, 경):                            # 고침 46회(판정 32회차 V32-3). 「draft rejected · the draft was superseded · earlier draft said」
        return True
    if _미루기끝남(s, m):                              # 고침 38회(판정 24회차 B24-6). 「회신 전까지 보류했던 값을 회신 받아 확정」
        return True
    재 = _가림설정().get("완료뒤재검토꼴")                # 고침 42회(판정 28회차 불편). 「확정 완료했고 다시 볼 예정」 은 끝난 결정 뒤 다시 보는 말
    try:
        if isinstance(재, str) and 재 and any(r.start() <= m.start() < r.end() for r in re.finditer(재, s)):
            return True
    except re.error:
        pass
    a0, b0 = _문장자리(s, m.start(), m.end())           # 고침 43회(판정 29회차 J29-7 지나친 거절). 「확정 완료했다. 다음 분기 다시 볼 계획이다」
    if _완료뒤재검토(s[:a0], s[a0:b0]):
        return True
    창 = _설정수(경, "미루기부정창", 12)
    뒤 = re.split(r"[.!?;\n]", s[m.end():], 1)[0][:창]
    try:
        if isinstance(경.get("미루기부정꼴"), str) and 경["미루기부정꼴"] and re.search(경["미루기부정꼴"], 뒤):
            return True
    except re.error:
        pass
    # 고침 35회(판정 21회차 새 지나친 거절). 미루기 말이 사실 · 결과 서술 안에 있으면(「일단 확인해 보니 · pending 이던 회신을 받았다 · 홀드 해제」) 미루기가 아니다
    사 = 경.get("미루기사실꼴")
    뒤2 = re.split(r"[.!?;\n]", s[m.end():], 1)[0][:_설정수(경, "미루기사실창", 24)]
    try:
        if isinstance(사, str) and 사 and re.search(사, 뒤2):
            return True
    except re.error:
        pass
    return _미루기해소(s, m)                            # 고침 36회(판정 22회차 새 지나친 거절). 「지난 회차 보류를 이번에 풀었다」


def _초안버림(s, m, 경):
    """고침 46회(판정 32회차 V32-3). 미루기 말 m 이 초안(draft)을 버리고 확정한 글 속이면 참. 판단값 `넘긴몫까닭경보.초안버림`
    (뒤꼴: 같은 절 뒤가 rejected · superseded · 기각 · 버렸다, 앞꼴: 바로 앞이 supersedes the · earlier · previous, 말함꼴과 확정꼴: 「the draft said …; final: …」)."""
    설 = 경.get("초안버림")
    if not (isinstance(설, dict) and m is not None):
        return False
    try:
        if not re.search(설.get("대상꼴") or "(?!)", m.group(0)):
            return False
        뒤 = re.split(r"[!?;\n]|\.(?!\d)", s[m.end():], 1)[0]        # 고침 47회(X33-3). 「24.2% 는 버리고」 의 소수점에서 끊지 않는다
        앞 = re.split(r"[.!?;\n(]", s[:m.start()])[-1]
        if re.match(설.get("뒤꼴") or "(?!)", 뒤) or re.search(설.get("앞꼴") or "(?!)", 앞):
            return True
        return bool(re.match(설.get("말함꼴") or "(?!)", 뒤) and re.search(설.get("확정꼴") or "(?!)", s[m.end():]))
    except re.error:
        return False


def _완료뒤재검토(앞, 문):
    """고침 43회(판정 29회차 J29-7). 문장 문이 조건 없는 재검토 계획(판단값 `넘긴몫까닭경보.가림.완료뒤재검토문장.문장꼴`, 「다음 분기 다시 볼 계획이다」)이고
    앞 글에 끝난 확정 · 완료(`완료꼴`)가 있으면 참. 「회신 뒤 다시 볼」 처럼 조건이 붙으면 문장꼴에 맞지 않아 거짓이다."""
    재 = _가림설정().get("완료뒤재검토문장")
    try:
        return bool(isinstance(재, dict) and all(isinstance(재.get(k), str) and 재[k] for k in ("문장꼴", "완료꼴"))
                    and re.fullmatch(재["문장꼴"], 문.strip()) and re.search(재["완료꼴"], 앞))
    except re.error:
        return False


def _미루기끝남(s, m):
    """고침 38회(판정 24회차 B24-6). 미루기 말 m 바로 뒤가 지난 일의 꾸밈(판단값 `가림.미루기끝난꼴`, 「보류했던 · 확정하기로 한 · 미뤘던」)이고
    같은 문장 끝이 해소 · 확정 말(`가림.미루기해소끝꼴` · `미루기확정끝꼴`)이며 그 사이에 앞날 말(`가림.미루기해소막는꼴`)이 없으면 참.
    「회신 전까지 보류했던 것을 오늘 확정 · 회신 뒤 확정하기로 한 값, 회신이 와서 확정」 은 끝난 미루기다."""
    가 = _가림설정()
    꼴 = 가.get("미루기끝난꼴")
    if not (isinstance(꼴, str) and 꼴 and m is not None):
        return False
    _a, b = _문장자리(s, m.start(), m.end())
    뒤 = s[m.end():b]
    try:
        h = re.match(꼴, 뒤)
        if not h:
            return False
        남 = 뒤[h.end():]
        끝 = re.search(가.get("미루기해소끝꼴") or "(?!)", 남) or re.search(가.get("미루기확정끝꼴") or "(?!)", 남)
        if not 끝:
            return False
        막 = 가.get("미루기해소막는꼴")
        return not (isinstance(막, str) and 막 and re.search(막, 남[:끝.start()]))
    except re.error:
        return False


def _잠정찾기(꼴, s):
    """고침 35회(판정 21회차 새 지나친 거절). `넘긴몫결정대조.잠정꼴` 의 첫 자리. 바로 뒤가 판단값 `넘긴몫까닭경보.잠정부정꼴`(아님 · 아닌)이면
    잠정이 아니다(「잠정치가 아님 · 잠정치 아닌 확정치」). 없으면 None."""
    if not (isinstance(꼴, str) and 꼴):
        return None
    부 = 까닭경보설정().get("잠정부정꼴")
    for m in re.finditer(꼴, s):
        if isinstance(부, str) and 부 and re.match(부, s[m.end():]):
            continue
        if _미루기해소(s, m):                           # 고침 36회. 「잠정 판단을 원문 확인으로 확정」
            continue
        return m
    return None


def _미루기찾기(s, 꼴들):
    """꼴들 가운데 부정 · 해소 꼴이 아닌 첫 미루기 말. 없으면 None."""
    for 꼴 in 꼴들 or []:
        try:
            for m in (re.finditer(꼴, s) if isinstance(꼴, str) and 꼴 else []):
                if not _미루기아님(s, m):
                    return m.group(0).strip() or 꼴
        except re.error:
            continue
    return None


def _강한미루기(s):
    """까닭이 붙어도 받지 않는 미루기 말(판단값 `넘긴몫까닭경보.강한미루기꼴`, 일단 · 한시적 · 가결정 · pending · TBC 따위). 없으면 None.
    고침 40회(판정 26회차 D26-3). 확정 말 뒤 서술의 부정 · 불확실 표지(`_확정부정`)와 앞 조각의 미루기를 옮겨 받는 말(`_옮김미루기`)도 본다."""
    return _미루기찾기(s, 까닭경보설정().get("강한미루기꼴")) or _값바없음(s) or _확정부정(s) or _옮김미루기(s)


def _값바없음(s):
    """고침 42회(판정 28회차 G28-3). 「46일로 · 32.5% 로 · 운전자본으로 확정한 바 · 정한 적 · 수용한 바 없다」(판단값 `넘긴몫까닭경보.가림.값바없음.꼴`)는
    그 값으로 정한 적이 없다는 말이다. 값극성 판별(`_확정부정` 의 값극성꼴)보다 먼저 본다. 다른 문장에 숫자(`다른값꼴`) · 결정 말(`가림.이견미결.결정꼴`)이 있으면
    그 값을 버린 말로 읽어(「3% 로 확정한 바 없다. 2%」) 보지 않는다. 그 말 조각, 아니면 None."""
    설 = _가림설정().get("값바없음")
    if not isinstance(설, dict) or not (isinstance(설.get("꼴"), str) and 설["꼴"]):
        return None
    다, 결 = 설.get("다른값꼴"), _이견설정().get("결정꼴")
    try:
        for 문 in [w for w in re.split(r"(?<=[.;!?\n])\s+", s) if w.strip()]:
            m = re.search(설["꼴"], 문)
            if not m:
                continue
            남 = s.replace(문, " ")
            if (isinstance(다, str) and 다 and re.search(다, 남)) or (isinstance(결, str) and 결 and re.search(결, 남)):
                continue
            return re.sub(r"\s+", " ", m.group(0)).strip()
    except re.error:
        return None
    return None


def _부정수(글, 꼴):
    """글에 나온 부정 표지 꼴(겹치지 않게)의 수. 꼴이 없거나 틀리면 0."""
    try:
        return len(re.findall(꼴, 글 or "")) if isinstance(꼴, str) and 꼴 else 0
    except re.error:
        return 0


def _확정부정(s):
    """고침 40회(판정 26회차 D26-3). 확정 말(판단값 `넘긴몫까닭경보.확정부정.머리꼴`) 뒤 같은 절(`끝꼴` 까지) 서술의 부정 · 불확실 표지
    (`표지꼴`: 없다 · 어렵다 · 모른다 · 못 · 않 · 안 함 · 미루 따위)를 세어 홀수면 확정하지 않았다는 말이다(「지금은 확정할 수 없다 · 확정이라 보기 어렵다 ·
    확정했는지 모른다 · 이번에도 확정하지 않는다 · 확정 여부를 정하지 못했다」). 짝수면 확정한 말이다(「확정하지 않을 까닭이 없다 · 확정을 미룰 이유가 없다」).
    절 안에 바꿈 말(`막는꼴`, 「확정한 값을 바꾸지 않는다」)이 있거나 「(으)로 확정하지 않는다」(`값극성앞꼴` · `값극성꼴`, 값의 극성 말)면 보지 않는다.
    해소 머리(지금은 · 이번에 · 오늘 · 이미) 뒤여도 서술이 부정 · 불확실이면 해소가 아니다. 그 말 조각, 없으면 None."""
    설 = 까닭경보설정().get("확정부정")
    if not isinstance(설, dict):
        return None
    머, 끝, 표 = 설.get("머리꼴"), 설.get("끝꼴"), 설.get("표지꼴")
    if not (isinstance(머, str) and 머 and isinstance(표, str) and 표):
        return None
    try:
        for m in re.finditer(머, s):
            e = re.search(끝, s[m.end():]) if isinstance(끝, str) and 끝 else None
            창 = s[m.end():m.end() + (e.start() if e else len(s) - m.end())]
            if isinstance(설.get("막는꼴"), str) and 설["막는꼴"] and re.search(설["막는꼴"], 창):
                continue
            if (isinstance(설.get("값극성앞꼴"), str) and 설["값극성앞꼴"] and re.search(설["값극성앞꼴"], s[:m.start()])
                    and isinstance(설.get("값극성꼴"), str) and 설["값극성꼴"] and re.match(설["값극성꼴"], 창)):
                continue
            뺄 = 설.get("다른결정있으면뺄꼴")            # 고침 43회(판정 29회차 J29-7 지나친 거절). 「35% 로 확정해야 할 까닭이 없다. 32.5% 유지」
            if isinstance(뺄, str) and 뺄 and re.match(뺄, 창):
                a0, b0 = _문장자리(s, m.start(), m.end())
                남 = s[:a0] + " " + s[b0:]
                다, 결 = (_가림설정().get("값바없음") or {}).get("다른값꼴"), _이견설정().get("결정꼴")
                if (isinstance(다, str) and 다 and re.search(다, 남)) or (isinstance(결, str) and 결 and re.search(결, 남)):
                    continue
            양 = 설.get("양태꼴")                       # 고침 42회(판정 28회차 G28-1). 확정 · 완료 뒤 절 끝이 의지 · 앞날 · 계획 · 의무 · 목표 · 앞둠 · 전이면 미루기
            if isinstance(양, str) and 양 and re.search(양, 창):
                return re.sub(r"\s+", " ", s[m.start():m.end() + len(창)]).strip()[:40]
            if _부정수(창, 표) % 2:
                return re.sub(r"\s+", " ", s[m.start():m.end() + len(창)]).strip()[:40]
    except re.error:
        return None
    return None


def _옮김미루기(s):
    """고침 40회(판정 26회차 D26-3). 옮겨 받는 말(판단값 `가림.옮김지시꼴`, 「이 행도 마찬가지다 · 35 도 그렇다」)이 앞 조각의 미루기를 받으면
    미루기다(「13번 14 는 검토 중이다. 이 행도 마찬가지다」). 앞 조각은 옮김 말과 같은 문장의 앞 글, 그 글이 주어뿐이면 바로 앞 문장이다. 앞 조각의 미루기는
    강한미루기꼴 · 미루기꼴(해소 · 부정 꼴은 뺀다) · 확정 부정과 판단값 `넘긴몫까닭경보.확정부정.앞미루기꼴`(검토 중 · 모른다 · 미정)로 본다. 그 말 조각, 없으면 None."""
    경 = 까닭경보설정()
    지시 = _가림설정().get("옮김지시꼴")
    앞꼴 = (경.get("확정부정") or {}).get("앞미루기꼴") if isinstance(경.get("확정부정"), dict) else None
    if not (isinstance(지시, str) and 지시):
        return None
    try:
        for m in re.finditer(지시, s):
            a, _b = _문장자리(s, m.start(), m.end())
            앞 = s[a:m.start()]
            if not re.search(r"[가-힣]{2,}", re.sub(r"(?:13번\s*)?\d{1,3}(?:\s*행)?|이\s*(?:행|줄|칸)|[A-Z]-\d{1,3}", "", 앞)):
                앞 = s[_문장자리(s, a - 1, a - 1)[0]:a] if a > 0 else ""
            if not 앞.strip():
                continue
            미 = _미루기찾기(앞, 경.get("강한미루기꼴")) or _미루기찾기(앞, 경.get("미루기꼴")) or _확정부정(앞)
            if not 미 and isinstance(앞꼴, str) and 앞꼴:
                q = re.search(앞꼴, 앞)
                미 = q.group(0).strip() if q else None
            if 미:
                return "%s(앞 조각 미루기 %s)" % (re.sub(r"\s+", " ", m.group(0)).strip()[:30], 미)
    except re.error:
        return None
    return None


def _대상수들(글, 경):
    """결정 대상 글의 숫자 [(보인 글, 갈래, 수)]. 갈래: "분수"(% · %p · bp 를 나눈 값), "그냥"(단위 없음), "일배", "금액"(원), "한글"(글로 쓴 수, 단위 없음).
    숫자 앞이 `수아닌앞꼴`(A- · 13번 · 줄 · 주석 · FY)이거나 단위 없는 연도는 뺀다."""
    낸 = []
    아닌앞 = 경.get("수아닌앞꼴") if isinstance(경.get("수아닌앞꼴"), str) else r"(?:[AR]-|1[23]번\s*)$"
    g = _퍼센트글맞춤(re.sub(r"\(\s*(백만원|천원|억원|만원|원)\s*\)", r" \1", 글))
    조사 = ((경.get("숫자견줌") or {}) if isinstance(경.get("숫자견줌"), dict) else {}).get("단위뒤조사")
    조사 = 조사 if isinstance(조사, str) and 조사 else "(?!)"   # 고침 35회. 「10억으로」 처럼 조 · 억 · 만 뒤 조사(`숫자견줌.단위뒤조사`)는 단위를 끊지 않는다
    for m in re.finditer(r"(?<![\w.])(-|마이너스\s*)?((?:\d[\d,]*(?:\.\d+)?\s*[조억만천백](?:(?![가-힣])|(?=(?:%s)(?![가-힣])))\s*)+\d*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?)\s*(%%p|%%|bp|일(?![가-힣])|배(?![가-힣])|백만원|천원|만원|억원|원)?" % 조사, g):
        try:
            if re.search(아닌앞, g[:m.start()]):
                continue
        except re.error:
            pass
        if not m.group(3) and re.match(r"\s*(?:번|행|호|차|회|개월|년|명|곳|개|위|분기|월|일차)", g[m.end():]):
            continue                                    # 셈 말(「13번 · 10년 · 3개」)이 붙은 수는 값이 아니다
        if not m.group(3) and re.match(r"[A-Za-z]{1,2}\d", g[m.end():]):
            continue                                    # 고침 36회. 기간 표지(「2H26 · 1Q25」)의 수는 값이 아니다
        부 = -1.0 if m.group(1) else 1.0
        몸, 단 = m.group(2).strip(), m.group(3) or ""
        if re.search(r"[조억만천백]", 몸):
            합, 작 = 0.0, 0.0
            금 = False
            for n, u in re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*([조억만천백]?)", 몸):
                v = float(n.replace(",", ""))
                if u in ("천", "백"):
                    작 += v * (1000 if u == "천" else 100)
                elif u in ("만", "억", "조"):
                    합 += (작 + v) * {"만": 1e4, "억": 1e8, "조": 1e12}[u]
                    작, 금 = 0.0, True
                else:
                    작 += v
            v = 합 + 작
            if 단 in ("원", "억원", "만원", "천원", "백만원"):
                금 = True
            if 금:
                낸.append((m.group(0).strip(), "금액", 부 * v * {"억원": 1, "만원": 1, "천원": 1, "백만원": 1}.get(단, 1)))
            else:
                낸.append((m.group(0).strip(), "그냥", 부 * v))
            continue
        v = float(몸.replace(",", ""))
        if not 단 and not m.group(1) and "." not in 몸 and re.fullmatch(r"(?:19|20)\d{2}", 몸.replace(",", "")):
            continue
        if 단 in ("%", "%p"):
            낸.append((m.group(0).strip(), "분수", 부 * v / 100))
        elif 단 == "bp":
            낸.append((m.group(0).strip(), "분수", 부 * v / 10000))
        elif 단 in ("일", "배"):
            낸.append((m.group(0).strip(), "일배", 부 * v))
        elif 단:
            낸.append((m.group(0).strip(), "금액", 부 * v * {"원": 1, "천원": 1e3, "만원": 1e4, "백만원": 1e6, "억원": 1e8}[단]))
        else:
            낸.append((m.group(0).strip(), "그냥", 부 * v))
    # 글로 쓴 수(칠점육 퍼센트 · 영점이삼 · 이백 bp · 영으로)
    for m in re.finditer(r"(?<![가-힣])([영공일이삼사오육칠팔구십백천]+(?:점[영공일이삼사오육칠팔구]+)?)\s*(퍼센트\s*포인트|퍼센트|프로|%p|%|bp|비피|베이시스)?(?=\s|$|으로|로|이|가|을|를|다|[.,)])", 글):
        w, u = m.group(1), re.sub(r"\s+", "", m.group(2) or "")
        if not u and not (w in ("영", "공") or (len(w) >= 2 and (("점" in w) or re.search(r"[십백천]", w)))):
            continue
        v = _한글수(w)
        if v is None:
            continue
        u = {"퍼센트포인트": "%p", "퍼센트": "%", "프로": "%", "비피": "bp", "베이시스": "bp"}.get(u, u)
        낸.append((m.group(0).strip(), "분수" if u else "한글", v / (100 if u in ("%", "%p") else 10000 if u == "bp" else 1)))
    return 낸


def _수맞음(갈, 수, 값들, 경, 보=None, 문맥=None):
    """대상 숫자 하나(갈래 갈, 수)가 지금 값들 가운데 하나와 표시 자리수로 같은가. 부호 없는 수는 크기만 본다(종전 규칙).
    고침 35회(판정 21회차 헛 까닭경보). 보(쓴 글)가 유효 숫자 `숫자견줌.표시유효` 자리 이상이면 지금 값을 그 글의 소수 자리로 반올림해 견준다(「-15.1%」 · 「0.545」).
    고침 36회(판정 22회차 한섬 852 「3% 로 둔다」 지금 -3%). 문맥(그 수가 든 절)을 주면 부호 없는 수는 문맥에 음수 말(판단값 `숫자견줌.음수말`)이 있을 때만 음수 값과 크기로 견준다."""
    if 보 and _표시같음(갈, 수, 값들, 경, 보, 문맥):
        return True
    견 = 경.get("숫자견줌") if isinstance(경.get("숫자견줌"), dict) else {}
    비폭 = float(견.get("비율폭", 0.00005))
    큰폭 = float(견.get("큰값폭", 0.5))
    큰문 = float(견.get("큰값문턱", 10))
    자 = 견.get("금액자") if isinstance(견.get("금액자"), dict) else {"원": 1, "천원": 1e3, "백만원": 1e6, "억원": 1e8}
    for v in 값들:
        if 갈 == "분수":
            후 = [수]
        elif 갈 in ("그냥", "한글"):
            후 = [수, 수 / 100] if abs(v) < 큰문 else [수]
        elif 갈 == "일배":
            후 = [수]
        else:
            후 = [수 / float(k) for k in 자.values() if isinstance(k, (int, float)) and k]
        폭 = 비폭 if abs(v) < 큰문 else 큰폭
        크기만 = 수 >= 0 and 갈 != "금액" and _크기만견줌(v, 문맥, 견)
        for c in 후:
            if abs(c - v) <= 폭 * (1 + 1e-9) or (크기만 and abs(abs(c) - abs(v)) <= 폭 * (1 + 1e-9)):
                return True
    return False


def _크기만견줌(v, 문맥, 견):
    """부호 없는 수를 값 v 와 크기로만 견줄까. 문맥이 없거나 v 가 음수가 아니면 참(종전). v 가 음수면 문맥에 음수 말(`숫자견줌.음수말`)이 있을 때만."""
    if 문맥 is None or v >= 0:
        return True
    음 = 견.get("음수말") if isinstance(견.get("음수말"), str) else None
    try:
        return not 음 or bool(re.search(음, "%s" % 문맥))
    except re.error:
        return True


def _분류이름표34():
    """{붙임 쓴 꼴: {분류}} 별칭 · 까닭경보 분류별칭 · 분류 이름."""
    대 = 결정대조설정()
    표 = {}
    for w in 정렬설정()[1].get("스위치분류어") or []:
        if isinstance(w, str) and w:
            표.setdefault(_붙임(w), set()).add(w)
    for 원 in (대.get("별칭") or {}, 까닭경보설정().get("분류별칭") or {}):
        for k, v in 원.items():
            if isinstance(k, str) and _붙임(k):
                표.setdefault(_붙임(k), set()).update([v] if isinstance(v, str) else [w for w in v if isinstance(w, str)] if isinstance(v, list) else [])
    return 표


def _대상지금(대상, 앞글, t, 확인, 경, 이다=False, 대상원=None, x=None):
    """결정 대상 글이 지금 값으로 읽히면 None, 아니면 까닭 글(짧은 말). 이다 꼴은 대상에 숫자 · 분류 이름이 없으면 "결정아님".
    대상원은 조사를 떼기 전 글(지금말 「그대로」 를 찾는다).
    고침 35회. x(줄)가 있으면 줄 글 · 지금 값 설명에서 뽑은 지금말 후보(`_줄지금말`), 「X 와 같은 Y」, 비교 서술(「관측 상단보다 높게」), 「X 와 다르게」, 여러 행 줄의 대표 행(`_주행`)을 본다."""
    붙 = _붙임(대상원 or 대상)
    if x is not None and isinstance(경.get("근거대상꼴"), str):
        try:
            if re.search(경["근거대상꼴"], "%s" % (대상원 or 대상)) or (isinstance(경.get("근거대상앞꼴"), str) and re.search(경["근거대상앞꼴"], 앞글 or "")):
                return "결정아님"                      # 고침 35회. 「주석 18 로 정함」 · 「21 · 108 에서 정한다」 는 근거를 가리킨 말
        except re.error:
            pass
    지금말 = [w for w in 경.get("지금말") or [] if isinstance(w, str) and w]
    표지 = any(_붙임(w) in 붙 for w in 지금말)
    if x is not None and not 표지:
        표지 = _줄지금맞음(대상, 앞글, x, t, 경)
    if not 표지 and isinstance(경.get("같은값앞꼴"), str) and 경["같은값앞꼴"]:
        try:                                            # 고침 36회. 「차기 회차에도 같은 값을 쓴다」 의 「같은 값」 은 지금 값을 가리킨다
            첫 = (대상 or "").split()[:1]
            mg = re.search(경["같은값앞꼴"] + r"\s*" + re.escape(첫[0][:2]), 앞글 or "") if 첫 else None
            견앞 = (앞글 or "")[:mg.start()] if mg else ""
            표지 = bool(mg and not re.search(r"(?:와|과)\s*$", 견앞))      # 「13번 7 과 같은 분류」 는 다른 것을 가리킨다
        except re.error:
            pass
    확붙 = [_붙임(w) for w in re.split(r"[,;/]|\s+|=", "%s" % (확인 or "")) if _붙임(w) and not re.fullmatch(r"\d+", _붙임(w))]
    if 확붙 and any(w in 붙 for w in 확붙) and t.get("갈래") != "숫자":
        표지 = True
    수들 = _대상수들(대상, 경)
    이름표 = _분류이름표34()
    든이름 = set()
    가림 = 붙
    for k in sorted(이름표, key=len, reverse=True):
        if k and k in 가림:
            든이름 |= 이름표[k]
            가림 = 가림.replace(k, "□")
    if 이다 and not 수들 and not 든이름 and not (re.search(r"\S\s?(?:은|는)\s+\S", 앞글 or "") and _값가리킴(대상, 경)):
        return "결정아님"                              # 고침 35회. 주제(「…은 · 는」)가 있는 이다 꼴은 값 가리킴 말(법정세율 · 업종 평균)도 결정으로 본다
    갈 = t.get("갈래")
    if 갈 == "숫자" or (갈 == "구조" and isinstance(t.get("값"), (int, float))):
        값 = [v for v in (t.get("값") if 갈 == "숫자" else [t.get("값")]) or [] if isinstance(v, (int, float))]
        if 수들:
            자 = _대상자리값(대상 + " " + re.split(r"[,，]", 앞글)[-1], 값, t.get("자리말") or [], 경)
            모두 = bool(re.search(경.get("모두말") or r"모두", 대상)) if isinstance(경.get("모두말"), str) else False
            문맥 = re.split(r"[,，]", 앞글 or "")[-1] + " " + 대상
            상 = _상대값(문맥, x, 값, 경)                 # 고침 36회. 「관측 상단보다 1%p 높게」 는 상단 + 1%p 를 견준다
            if 상 is not None:
                return None if 상 else "상대 값(%s)이 지금 값 %s 과 다름" % (re.sub(r"\s+", " ", 대상).strip(), ", ".join(_수글(v) for v in 값))
            for 보, g, 수 in 수들:
                if 모두 and len(값) > 1:
                    if not all(_수맞음(g, 수, [v], 경, 보, 문맥) for v in 값):
                        return "숫자 %s 가 모든 자리 값(%s)과 같지 않음" % (보, ", ".join(_수글(v) for v in 값))
                    continue
                기 = 자 if 자 else 값
                if not 기 or not _수맞음(g, 수, 기, 경, 보, 문맥):
                    return "숫자 %s 가 지금 값 %s 과 다름" % (보, ", ".join(_수글(v) for v in 기) or "빔") if 기 else "숫자 %s 를 견줄 지금 값 없음" % 보
            return None
        if 든이름:
            return "분류 말 %s" % " · ".join(sorted(든이름))
        return None if 표지 else "대상이 지금 값으로 읽히지 않음"
    if 갈 == "분류":
        별 = 결정대조설정().get("별칭") or {}
        지 = {_붙임(별.get(v, v)) for v in _확인값들(t)}
        if t.get("스위치"):
            칸, 지값, 값들 = t["스위치"]
            다른 = [w for w in 값들 or [] if isinstance(w, str) and _붙임(w) and _붙임(w) != _붙임(지값) and _붙임(w) in 붙]
            if 다른:
                return "다른 스위치 값 %s" % " · ".join(다른)
            return None if (_붙임(지값) in 붙 or 표지) else "대상이 지금 스위치 값으로 읽히지 않음"
        if 든이름:
            if not any(_붙임(n) in 지 for n in 든이름):
                return "분류 %s 가 지금 값(%s)과 다름" % (" · ".join(sorted(든이름)), " · ".join(sorted(set(_확인값들(t)))))
            여러 = {v for v in _확인값들(t) if v}
            행말 = re.search(r"(?:13번\s*)?(\d+)\s*(?:은|는|행|번)", 앞글)
            if len(여러) > 1 and not 행말 and not ({_붙임(v) for v in 여러} <= {_붙임(n) for n in 든이름}):
                # 고침 35회(판정 21회차 헛 까닭경보). 행 번호 없는 분류 말은 대표 행(`_주행`)이 있으면 그 행과, 없으면 어느 행과도 같으면 조용
                # 고침 36회(판정 22회차 한섬 37 꼴). 글이 이 줄의 행 하나를 가리키면(「37 에 들어 있어」) 그 행과 견준다
                주 = _가리킨행값(t) or _주행(x, t)
                if 주:
                    주값 = _붙임(별.get(주[1], 주[1]))
                    if 주값 in {_붙임(n) for n in 든이름}:
                        return None
                    return "분류 %s 가 13번 %s 지금 값(%s)과 다름" % (" · ".join(sorted(든이름)), 주[0], 주[1])
                return None
            return None
        if 수들 and not 표지:
            return "분류 줄에 숫자 %s" % 수들[0][0]
        return None if 표지 else "대상이 지금 분류로 읽히지 않음"
    if 갈 == "원가대응":
        if 표지:
            return None
        지 = {"%s" % v for v in (t.get("줄") or {}).values()}
        m = re.search(r"원가\s*줄\s*(\d+)", 대상)
        return None if (m and m.group(1) in 지) else "대상이 지금 원가 줄 대응으로 읽히지 않음"
    if 갈 == "구조":
        v = t.get("값")
        if v is not None and _붙임("%s" % v) and _붙임("%s" % v) in 붙:
            return None
        return None if 표지 and not 수들 else ("숫자 %s 를 견줄 지금 값 없음" % 수들[0][0] if (수들 and not 표지) else (None if 표지 else "대상이 지금 값으로 읽히지 않음"))
    # 못세움: 견줄 지금 값이 없다. 지금말이 있으면 지금 값을 말한 글로 본다
    if 표지:
        return None
    return ("숫자 %s 를 견줄 지금 값 없음" % 수들[0][0]) if 수들 else "대상이 지금 값으로 읽히지 않음"


def _대상자리값(대상, 값, 자리말, 경):
    """값이 여럿인 숫자 줄에서 대상 안의 자리 말(판단값 `자리낱말`)이 가리키는 자리 값들. 없으면 빈 목록."""
    if len(값) < 2 or len(자리말) != len(값):
        return []
    표 = 경.get("자리낱말") if isinstance(경.get("자리낱말"), dict) else {}
    비뒤 = 경.get("자리견줌뒤꼴") if isinstance(경.get("자리견줌뒤꼴"), str) and 경.get("자리견줌뒤꼴") else None
    # 고침 38회(판정 24회차 B24-3). 「TV 는 예측과 같은 3%」 의 「예측」 은 견줌 말이라 자리를 바꾸지 않는다(판단값 `넘긴몫까닭경보.자리견줌뒤꼴`)
    든 = {w for ws in 표.values() if isinstance(ws, list) for w in ws if isinstance(w, str) and w
         and any(not (비뒤 and re.match(비뒤, 대상[q.end():])) for q in re.finditer(r"(?<![A-Za-z가-힣])" + re.escape(w), 대상))}
    if not 든:
        return []
    낸 = []
    for v, 말 in zip(값, 자리말):
        조각 = [w.strip() for w in re.split(r"\s*·\s*", "%s" % 말)] + ("%s" % 말).split()
        if any(w in (표.get(c) or []) for c in 조각 for w in 든):
            낸.append(v)
    return 낸


def _결정대상조각(s, t, 확인, x=None):
    """까닭 글의 결정 꼴마다 대상이 지금 값으로 읽히는지 본다. 돌려주는 것 (조각들, 결정 수, 지금 값 결정 수).
    고침 35회(판정 21회차 까닭경보 비켜감 · 헛 까닭경보). 결정 말을 동사 끝꼴 목록 밖으로 넓힌다(`결정말`: 확정 · 정한다 · 채택 · 갈음 · 대체 · 적용 따위 어간 · 명사 꼴,
    `영어결정꼴`, `뒤대상꼴` 「결론: X」). 넓힌 말은 대상에 값(숫자 · 분류 · 스위치 값) · 값 가리킴 말(`값가리킴말`) · 지금말이 없으면 결정으로 세지 않는다(구조 · 못세움 줄은 센다).
    결정 말이 부정(`부정결정꼴`, 「바꾸지 않는다 · 선언하지 않은」)과 묶이면 대상이 지금 값일 때만 경보, 아니면 지금 값을 지키는 결정으로 센다."""
    경 = 까닭경보설정()
    꼴들 = [w for w in 경.get("결정꼴") or [] if isinstance(w, str) and w]
    if not 꼴들 or not t:
        return [], 0, 0
    새꼴들 = [w for w in 경.get("결정말") or [] if isinstance(w, str) and w]
    부꼴들 = _꼴목록(경.get("부정결정꼴"))
    try:
        옛꼴 = re.compile("|".join("(?:%s)" % w for w in 꼴들))
        새꼴 = re.compile("|".join("(?:%s)" % w for w in 새꼴들)) if 새꼴들 else None
        부꼴 = re.compile("|".join("(?:%s)" % w for w in 부꼴들)) if 부꼴들 else None
        영꼴 = re.compile(경["영어결정꼴"]) if isinstance(경.get("영어결정꼴"), str) and 경["영어결정꼴"] else None
        뒤꼴 = re.compile(경["뒤대상꼴"]) if isinstance(경.get("뒤대상꼴"), str) and 경["뒤대상꼴"] else None
        값없꼴 = re.compile(경["값없으면결정아닌꼴"]) if isinstance(경.get("값없으면결정아닌꼴"), str) and 경["값없으면결정아닌꼴"] else None
    except re.error:
        새꼴 = 부꼴 = 영꼴 = 뒤꼴 = 값없꼴 = None
    s = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*$", "", "%s" % (s or ""))
    잇 = 경.get("결정꼴잇말") if isinstance(경.get("결정꼴잇말"), str) else r"(?:으로|로|을|를|이|가|은|는|에)"
    끊말 = {w for w in 경.get("대상끊는말") or [] if isinstance(w, str)}
    끊끝 = 경.get("대상끊는끝") if isinstance(경.get("대상끊는끝"), str) else r"(?:은|는|이|가|을|를|[,;:])$"
    최대 = _설정수(경, "대상낱말수", 4)
    싸개 = {w for w in 경.get("싸개") or ["것", "게"] if isinstance(w, str)}
    싸개끝 = 경.get("싸개끝") if isinstance(경.get("싸개끝"), str) else r"(?:다고|라고|다는|라는)$"
    판정 = 경.get("판정꼴") if isinstance(경.get("판정꼴"), str) else None
    판조 = [w for w in 경.get("판정앞조사") or [] if isinstance(w, str)]
    try:
        큰꼴 = re.compile("|".join("(?:%s)" % w for w in 꼴들 + (새꼴들 if 새꼴 else [])))
    except re.error:
        return [], 0, 0
    이다꼴 = 경.get("이다꼴") if isinstance(경.get("이다꼴"), str) else None
    낸, 셈, 지셈 = [], 0, 0
    부사머리 = 경.get("부사머리") if isinstance(경.get("부사머리"), str) else None
    까닭머리 = 경.get("까닭머리") if isinstance(경.get("까닭머리"), str) else None
    for 문 in re.split(r"(?<!\d)\.(?!\d)|\.(?=\s|$)|[!?;\n]+", s):         # 소수점(「8.90%」)에서 끊지 않는다(고침 35회: 「1500. 사업보고서」 는 끊는다)
        if not 문.strip():
            continue
        자리들 = [(m.start(), m.end(), False) for m in 큰꼴.finditer(문)]
        자리들 = [_옛꼴자리(옛꼴, 문, z, 큰꼴) for z in 자리들]      # 고침 36회. 넓힌 말(「로 + 두 글자」)이 감싼 종전 결정 동사(「로 둔다」)는 종전 꼴로 잰다
        if 부꼴:
            # 고침 35회. 부정과 묶인 결정 말(「바꾸지 않는다」)은 따로 잰다. 겹치는 결정 꼴 자리는 버린다
            부자리 = [(m.start(), m.end()) for m in 부꼴.finditer(문)]
            자리들 = [z for z in 자리들 if not any(a <= z[0] < b or z[0] <= a < z[1] for a, b in 부자리)]
            for a, b in 부자리:
                k = _결정부정판단(문, a, b, t, 확인, 경, x, 잇, 끊말, 끊끝)
                if k == "넘김":
                    continue
                셈 += 1
                if k is None:
                    지셈 += 1
                elif k not in 낸:
                    낸.append(k)
        for 꼴x, 종 in ((영꼴, "영어"), (뒤꼴, "뒤")):
            for m in (꼴x.finditer(문) if 꼴x else []):
                대상 = re.split(r"[,;:]", 문[m.end():].strip(), 1)[0]
                대상 = " ".join(대상.split()[:_설정수(경, "대상낱말수", 4)])
                if not 대상:
                    continue
                if 종 == "뒤" and 큰꼴.match(대상) and not _대상수들(대상, 경):
                    continue                           # 고침 36회. 「유지가 아니라 확정이다」 의 뒤 말은 값이 아니라 결정 말이다. 결정 꼴이 따로 잰다
                까 = _대상지금(대상, 문[:m.start()], t, 확인, 경, False, None, x)
                if 까 == "결정아님":
                    continue
                if 까 and 까.startswith("대상이 지금") and t.get("갈래") not in ("구조", "못세움") and not _값가리킴(대상, 경):
                    continue
                셈 += 1
                if 까 is None:
                    지셈 += 1
                    continue
                w = "결정 말 「%s」(%s)" % (re.sub(r"\s+", " ", 문[m.start():m.end()] + " " + 대상).strip()[-40:], 까)
                if w not in 낸:
                    낸.append(w)
                자리들 = [z for z in 자리들 if not (m.start() <= z[0] < m.end() + len(대상) + 2)]
        if 이다꼴:
            try:
                자리들 += [(m.start(), m.end(), True) for m in re.finditer(이다꼴, 문)
                         if not any(a <= m.start() < b for a, b, _ in 자리들)]
            except re.error:
                pass
        자번 = re.search(r"(\d+)$", "%s" % (t.get("키") or "")) if t.get("갈래") in ("숫자", "구조") else None
        mm = re.match(r"^\s*(?:13번\s*)?(\d{1,4})\s*(?:은|는)\s+(\S.*?)\s*$", 문) if (자번 and not 자리들) else None
        if mm and mm.group(1) == 자번.group(1):
            # 고침 36회(판정 22회차 에스원 「190 은 동종 중앙값」). 이 줄의 가정 번호가 주제인 명사문의 서술은 결정 값이다(사실 꼴이어도)
            까 = _대상지금(mm.group(2), 문, t, 확인, 경, True, None, x)
            if 까 != "결정아님":
                셈 += 1
                if 까 is None:
                    지셈 += 1
                else:
                    w = "결정 말 「%s」(%s)" % (re.sub(r"\s+", " ", mm.group(0)).strip()[-40:], 까)
                    if w not in 낸:
                        낸.append(w)
        for a, b, 이다 in sorted(자리들):
            앞 = 문[:a]
            새 = bool(새꼴 and not 이다 and not 옛꼴.fullmatch(문[a:b]))      # 고침 35회. 넓힌 결정 말(어간 · 명사 꼴)
            if 이다 and re.search(r"(?:였|이었|었|았|겠)\s*$", 앞):
                continue                               # 지난 사실(「-19.24% 였다」)은 결정이 아니다
            if re.match(r"\s*(?:으므로|므로|기\s*때문|하기\s*때문|으니|니까|어서|아서|서(?![가-힣])|던(?![가-힣]))", 문[b:]):
                continue                               # 까닭 · 지난 일 속 동사(「다시 재 보았으므로」 · 「썼기 때문」)는 결정이 아니다
            if re.match(r"[보봐봤두둔둠뒀]", 문[a:b]) and re.search(r"(?:해|여|어|아|워|재|켜)\s*$", 앞):
                continue                               # 보조 용언(「대조해 보았」 · 「비워 둔다」)
            if re.match(r"[보봐봤]", 문[a:b]) and isinstance(경.get("결정아닌앞꼴"), str) and 경["결정아닌앞꼴"] and re.search(경["결정아닌앞꼴"], 앞):
                continue                               # 고침 35회. 「직접 보았다 · 다시 보았다」 는 결정이 아니다(판단값 `결정아닌앞꼴`)
            m새 = 새꼴.match(문, a) if (새꼴 and not 이다) else None
            if m새 and m새.end() >= b:
                b, 새 = m새.end(), True                  # 고침 35회. 「맞춘다」 는 판정꼴 「맞」 이 아니라 넓힌 결정 말이다
            if 판정 and not 이다 and not 새 and re.match(판정, 문[a:b]):
                # 판정꼴(맞다 · 옳다)은 바로 앞이 주격 · 보조사(판단값 `판정앞조사`)일 때만 결정이다(「계획과 맞다」 는 사실)
                if 판조 and not re.search(r"(?:%s)\s*$" % "|".join(re.escape(w) for w in 판조), 앞):
                    continue
            낱 = 앞.split()
            while 낱 and re.fullmatch(잇, 낱[-1]):        # 띄어 쓴 조사(「-3% 로」 · 「0.5448 을」)
                낱.pop()
            대상원 = None
            부사 = False
            if not 낱:
                대상 = ""
                if 새:
                    셈 += 1                             # 고침 35회. 대상 없는 맨 결정 말(「확정이다」)은 지금 값을 정한다는 말이다
                    지셈 += 1
                    continue
            else:
                자리말들 = {w for ws in (경.get("자리낱말") or {}).values() if isinstance(ws, list) for w in ws if isinstance(w, str) and w} | {"영구기간", "예측기간"}
                lm = re.fullmatch(r"(.+?)(?:에도|에는|에서|에|까지)", 낱[-1]) if (len(낱) > 1 and not 이다) else None
                if lm and lm.group(1) in 자리말들:
                    낱.pop()                             # 자리 말(「영구에도 쓴다」 · 「비관에 쓴다」)은 대상이 아니다. 그 앞 대상을 본다
                    while 낱 and re.fullmatch(잇, 낱[-1]) and not re.fullmatch(r"을|를", 낱[-1]):
                        낱.pop()
                    if 낱 and re.fullmatch(r"을|를", 낱[-1]):
                        낱.pop()
                    elif not 낱 or (re.search(끊끝, 낱[-1]) and not re.search(r"(?:을|를)$", 낱[-1])):
                        continue                       # 자리 말 앞에 대상이 없다(「…이라서 비관에 쓴다」)
                if not 낱:
                    낱 = [""]
                첫 = 낱[-1]
                if 까닭머리 and not 이다 and re.search(까닭머리, 첫):
                    # 까닭 꼴 바로 뒤 맨 결정(「실적 평균이라 둔다」 · 「실적과 맞아 둔다」)은 지금 값을 둔다는 말이다
                    셈 += 1
                    지셈 += 1
                    continue
                부사 = bool(부사머리 and not 이다 and re.fullmatch(부사머리, 첫))
                바결 = 경.get("부사머리바꿈말") if isinstance(경.get("부사머리바꿈말"), str) and 경.get("부사머리바꿈말") else None
                if 부사 and 바결 and re.match(바결, 문[a:b]):
                    부사 = False                       # 고침 37회(판정 23회차 한섬 852). 「실적 연속성 기준으로 맞춘다」 의 바꿈 말은 근거가 아니라 값을 바꾸는 결정이다(판단값 `부사머리바꿈말`)
                mm = re.search(잇 + r"$", 첫) if not 이다 else None
                첫몸 = 첫[:mm.start()] if (mm and mm.start() > 0) else 첫
                if 첫몸 in 싸개 or re.search(싸개끝, 첫몸):
                    안 = " ".join(낱[:-1] + ([re.sub(싸개끝, "", 첫몸)] if 첫몸 not in 싸개 else []))
                    if 큰꼴.search(안) or (부꼴 and 부꼴.search(안)):
                        continue                       # 안쪽 결정 꼴(고침 35회: 부정 결정 꼴 포함)이 따로 잰다
                    대상 = re.sub(r"^.*?\S(?:은|는)\s+", "", 안, count=1) if re.search(r"\S(?:은|는)\s+\S", 안) else 안
                else:
                    모 = [첫몸] if 첫몸 else []
                    for w in reversed(낱[:-1]):
                        if (len(모) < 최대 and re.search(r"(?:도록|토록)$", 첫몸) and re.search(r"(?:와|과)$", w)
                                and len(모) == 1):
                            모.insert(0, w)                # 고침 36회. 「실적과 연속하도록 조정한다」 의 견줄 말(실적과)까지 대상이다
                            continue
                        if len(모) >= 최대 or w in 끊말 or re.search(끊끝, w) or re.fullmatch(잇, w):
                            break
                        모.insert(0, w)
                    대상 = " ".join(모)
                    대상원 = " ".join(모[:-1] + [첫]) if 모 else 첫        # 조사를 떼기 전 글(「그대로」 의 「로」)
                if 이다:
                    # 이다 꼴은 주어(「…은 · 는」) 뒤 앞부분 전체를 대상으로 본다(「EV 에서 빼는 항목이다」)
                    대상원 = None
                    대상 = re.sub(r"^.*?\S\s?(?:은|는)\s+", "", 앞, count=1) if re.search(r"\S\s?(?:은|는)\s+\S", 앞) else 앞
                    끊 = [m.end() for w in 끊말 for m in re.finditer(r"(?<![가-힣])%s(?![가-힣])" % re.escape(w), 대상)]
                    if 끊:
                        대상 = re.sub(r"^\s*\S+(?:은|는)\s+", "", 대상[max(끊):]).strip()     # 「실적 대신 값은 -19.24% 다」
            if 이다:
                사실 = 경.get("이다사실꼴") if isinstance(경.get("이다사실꼴"), str) else None
                if len(대상.split()) > _설정수(경, "이다최대낱말", 4) or (사실 and re.search(사실, 대상)):
                    continue                           # 긴 서술 · 실적을 말한 이다 꼴(「FY2025A 실적이다」)은 결정으로 세지 않는다
                try:
                    if isinstance(경.get("이다까닭주어꼴"), str) and 경["이다까닭주어꼴"] and re.search(경["이다까닭주어꼴"], 앞):
                        continue                       # 고침 36회. 「…다르게 둔 까닭은 해외 종속 이익이다」 는 까닭 서술이다
                except re.error:
                    pass
            까 = _대상지금(대상, 앞, t, 확인, 경, 이다, 대상원, x)
            if 까 == "결정아님":
                continue
            if 까 and 까.startswith("대상이 지금") and (새 or (값없꼴 and 값없꼴.match(문[a:b]))) and not _값가리킴(대상원 or 대상, 경):
                if 새 and t.get("갈래") in ("구조", "못세움"):
                    pass                               # 고침 35회. 구조 · 못세움 줄은 넓힌 결정 말도 대상이 지금말이 아니면 경보
                elif t.get("갈래") == "분류" and not t.get("스위치") and re.search(r"(?:으로|로)\s*분류\s*$", 대상원 or 대상):
                    pass                               # 고침 36회. 「부채로 분류 결정」 은 분류 이름이 목록 밖이어도 분류를 정한 말이다
                else:
                    continue                           # 고침 35회. 넓힌 결정 말 · 「반영」 은 대상에 값 · 값 가리킴 말이 없으면 결정이 아니다(「증설 반영」 · 「지방세 포함」)
            if 까 and 새 and t.get("스위치") and 까.startswith("대상이 지금"):
                continue                               # 스위치 줄의 넓힌 결정 말은 대상에 분류 · 스위치 값이 있어야 센다(「EBITDA 피어와 맞춘다」)
            if 까 and 부사 and 까.startswith("대상이 지금"):
                까 = None                              # 「… 기준으로 · 근거로 둔다」 는 근거를 말한다. 대상 안 숫자 · 분류 말이 지금 값과 다를 때만 경보
            셈 += 1
            if 까 is None:
                지셈 += 1
                continue
            보 = re.sub(r"\s+", " ", (대상 + " " if 대상 else "") + 문[a:b]).strip()
            w = "결정 말 「%s」(%s)" % (보[-40:], 까)
            if w not in 낸:
                낸.append(w)
    return 낸, 셈, 지셈


def _분류금액사실걷기(s, t):
    """고침 51회(판정 37회차 헛 까닭경보). 분류 줄에서 잔액 · 한도 사실 문장(판단값 `넘긴몫까닭경보.가림.분류금액사실꼴`,
    「장기종업원급여부채는 21억원이다 · 약정 한도는 50억이다」)은 결정 말 · 금액 값으로 읽지 않게 걷는다. 분류 줄이 아니면 그대로."""
    if not (isinstance(t, dict) and t.get("갈래") == "분류" and not t.get("스위치")):
        return s
    꼴 = _가림설정().get("분류금액사실꼴")
    if not (isinstance(꼴, str) and 꼴):
        return s
    try:
        return re.sub(꼴, " ", s)
    except re.error:
        return s


def _결정대상맞춤(낸, s, t, 확인, x=None):
    """종전 조각 목록 낸에 결정 대상 조각을 더한다. 결정 꼴이 있고 모두 지금 값을 가리키면 종전 숫자 조각(사실 숫자 · 값 말)을 뺀다.
    고침 35회(판정 21회차). 절마다 그 줄의 결정 자리와 같은 종류의 값이 지금 값과 다르게 나오면 동사가 무엇이든 경보(`_값먼저`).
    결정이 모두 지금 값을 가리키고 값 먼저 경보가 없으면 종전 분류 · 글수 · 부정 표지 조각(「다른 분류 「이자부부채」」 · 「어느 행인지 없음」)도 뺀다."""
    결, 셈, 지셈 = _결정대상조각(_사실마디걷기(_분류금액사실걷기(s, t)), t, 확인, x)     # 고침 49회(헛 까닭경보). 사업 사실 마디(「잔액이 매출을 따른다」)의 동사는 결정 말이 아니다
    제행 = {("%s" % r[0]).lstrip("0") for r in ((t or {}).get("행") or []) if isinstance(r, (list, tuple)) and r}
    결 = [w for w in 결 if not (re.match(r"결정 말 「13번\s*(\d{1,3})\s*(?:에\s*)?넣", w) and re.match(r"결정 말 「13번\s*(\d{1,3})", w).group(1).lstrip("0") in 제행)]   # 고침 49회. 「13번 N 에 넣었다」 의 N 이 이 줄 행이면 지금 분류다
    try:
        값 = _값먼저(s, t, 확인, x)
    except Exception:                                   # noqa: BLE001
        값 = []
    값 = [w for w in 값 if not any(_값조각글(w) and _값조각글(w) in v for v in 결)]
    if 셈 and 셈 == 지셈:
        낸 = [w for w in 낸 if not (w.startswith("숫자 「") or w.startswith("값 · 결정 말 「"))]
        if not 값:
            머 = tuple(w for w in 까닭경보설정().get("지킴때뺄조각") or [] if isinstance(w, str) and w)
            if len((t or {}).get("행") or []) > 1:
                # 고침 37회(판정 23회차 한섬). 여러 행 줄은 결정 값이 한 행의 지금 값이어도 다른 행을 바꾸는 말일 수 있다. 행을 짚은 조각(「13번 35 「이자부부채」」)은 남긴다
                머 = tuple(w for w in 머 if not w.startswith("13번"))
            낸 = [w for w in 낸 if not (머 and w.startswith(머))]
    return list(dict.fromkeys(낸 + 결 + 값))



# ── 고침 35회(warn-35, 판정 21회차 까닭경보 비켜감 · 헛 까닭경보). 판단값 `넘긴몫까닭경보`(결정말 · 부정결정꼴 · 값가리킴말 · 값먼저 따위).
#    값 우선: 까닭 글의 절에 그 줄의 결정 자리와 같은 종류의 값이 지금 값과 다르게 나오면 동사가 무엇이든 경보다(사실 절은 뺀다).
#    값 없는 결정은 넓힌 결정 말의 대상이 지금 값 · 지금말이 아니면 경보다. 부정과 묶인 결정은 지금 값을 지키는 쪽으로 읽는다.

def _표시같음(갈, 수, 값들, 경, 보, 문맥=None):
    """쓴 글 보(「-15.1%」 · 「0.545」)의 유효 숫자가 판단값 `숫자견줌.표시유효` 자리 이상이면, 지금 값을 그 글의 소수 자리로 반올림해 같은가.
    고침 36회(판정 22회차 「23.2%」 대 0.2315 · 「βU 0.54」 대 0.5448). 소수 자리를 적은 글은 유효 숫자 `숫자견줌.표시소수유효` 자리부터 견주고,
    반올림은 화면과 같이 사사오입이다(경계 23.15 는 23.2). 「-15%」 처럼 소수 없이 두 자리인 글은 종전대로 다르게 본다."""
    견 = 경.get("숫자견줌") if isinstance(경.get("숫자견줌"), dict) else {}
    최유효 = 견.get("표시유효") if isinstance(견.get("표시유효"), int) and not isinstance(견.get("표시유효"), bool) else None
    if 최유효 is None or 갈 == "금액":
        return False
    m = re.search(r"(\d[\d,]*)(?:\.(\d+))?", "%s" % 보)
    if not m:
        return False
    정, 소 = m.group(1).replace(",", ""), m.group(2) or ""
    소유효 = 견.get("표시소수유효") if isinstance(견.get("표시소수유효"), int) and not isinstance(견.get("표시소수유효"), bool) else None
    유효 = len((정 + 소).lstrip("0"))
    if 유효 < 최유효 and not (소 and 소유효 is not None and 유효 >= 소유효):
        return False
    w = float(정 + ("." + 소 if 소 else ""))
    if not w or not 수:
        return False
    큰문 = float(견.get("큰값문턱", 10))
    쓴 = decimal.Decimal(정 + ("." + 소 if 소 else ""))
    for v in 값들:
        후 = [수] if 갈 in ("분수", "일배") else ([수, 수 / 100] if abs(v) < 큰문 else [수])
        for c in 후:
            if not c:
                continue
            배 = w / abs(c)
            배 = round(배) if 배 >= 1 else 1 / round(1 / 배)
            try:
                sv = decimal.Decimal(repr(float(v))) * decimal.Decimal(repr(배))
                if (sv < 0) != (c < 0):
                    if not (수 >= 0 and _크기만견줌(v, 문맥, 견)):
                        continue
                보임 = abs(sv).quantize(decimal.Decimal(1).scaleb(-len(소)), rounding=decimal.ROUND_HALF_UP)
            except (decimal.InvalidOperation, ValueError, OverflowError):
                continue
            if 보임 == 쓴:
                return True
    return False


def _낱말들35(글):
    """지금말 견줌용 낱말(조사를 뗀 두 글자 이상)."""
    낸 = []
    for w in re.findall(r"[가-힣A-Za-zβ]+(?:/[A-Za-z]+)?", "%s" % (글 or "")):
        if len(w) > 2:
            w = re.sub(r"(?:에서|으로|은|는|이|가|을|를|의|에|로|과|와|도|만)$", "", w)
        if len(w) >= 2:
            낸.append(w)
    return 낸


_줄지금말칸 = {}


def _줄지금말(x, t):
    """고침 35회(판정 21회차 헛 까닭경보 「가중한 세율로 둔다 · 기준일 D/E 를 영구에도 쓴다 · 예측기간 βU 를 영구에도 둔다」).
    그 줄의 지금 값을 말로 적은 낱말 후보. (1) 줄이 가리키는 가정 근거 칸 글(지금 값 설명) (2) 지금 값 자리 글(엔진 대체 값 설명) (3) 값이 같은 형제 칸의 구간 이름
    (`WACC.영구기간.베타u` 와 같은 값인 `WACC.예측기간.베타u` 의 「예측기간」) (4) 분류 줄은 줄 글에서 지금 분류 이름 뒤 괄호 안 말(「운전자본(매입채무 · 미지급금)」).
    (1)~(3)은 줄 글(경보 글)에 나오는 낱말 · 분류 이름 · 판단값 `줄지금말뺌` 을 뺀다(줄 글은 흔히 다른 값을 말한다)."""
    if not x or not t:
        return set()
    k = (x.get("키"), "%s" % t.get("키"), "%s" % t.get("자리"))
    if k in _줄지금말칸:
        return _줄지금말칸[k]
    경 = 까닭경보설정()
    뺌 = {w for w in 경.get("줄지금말뺌") or [] if isinstance(w, str)}
    가 = _사유재료.get("가정") if isinstance(_사유재료.get("가정"), dict) else {}
    글들 = []
    m = re.match(r"^(근거|원천근거|WACC근거)\.(\S+)$", "%s" % (t.get("키") or ""))
    if m:
        v = (가.get(m.group(1)) or {}).get(m.group(2)) if isinstance(가.get(m.group(1)), dict) else None
        if isinstance(v, list):
            글들 += ["%s" % w for w in v if isinstance(w, str) and not re.fullmatch(r"\d{4}-\d{2}-\d{2}|추정|확인완료|확인\s*필요|사람", w.strip())]
    글들.append("%s" % (t.get("자리") or ""))
    for 길 in re.findall(r"`([^`]+)`", "%s" % (t.get("자리") or "")) + ["%s" % w for w in ("%s" % (t.get("키") or "")).split(" · ")]:
        조 = [w for w in 길.split(".") if w]
        if len(조) < 3:
            continue
        부 = 가
        for w in 조[:-2]:
            부 = 부.get(w) if isinstance(부, dict) else None
        if not isinstance(부, dict) or not isinstance(부.get(조[-2]), dict):
            continue
        v = 부[조[-2]].get(조[-1])
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            continue
        for k2, 형 in 부.items():
            if k2 != 조[-2] and isinstance(형, dict) and 형.get(조[-1]) == v:
                글들.append(k2)
    이름 = {k for k in _분류이름표34()}
    줄낱 = set(_낱말들35(x.get("글")))
    후 = {w for g in 글들 for w in _낱말들35(g)
         if w not in 뺌 and w not in 줄낱 and _붙임(w) not in 이름 and not re.fullmatch(r"[A-Za-z]{1,2}", w)}
    if t.get("갈래") == "분류":
        for v in set(_확인값들(t)):
            for mm in re.finditer(re.escape(v) + r"\s*\(([^)]*)\)", "%s" % (x.get("글") or "")):
                후 |= {w for w in _낱말들35(mm.group(1)) if w not in 뺌}
    _줄지금말칸[k] = 후
    return 후


def _줄지금맞음(대상, 앞글, x, t, 경):
    """결정 대상이 그 줄의 지금 상태를 말로 적은 글인가: 지금말 후보(`_줄지금말`)와 겹침, 「X 와 같은 Y」 의 X, 비교 서술(「관측 상단보다 높게」 가
    줄 글의 범위와 지금 값의 자리와 맞음), 「X 와 다르게 · 달리」(X 를 버린다는 말)."""
    마 = re.split(r"[,，]", "%s" % (앞글 or ""))[-1]
    if re.search(r"\d", 대상 or "") or _까닭경보말(대상 or "", t):
        return False                                   # 숫자 · 글로 쓴 수가 든 대상은 숫자 견줌이 본다
    후 = _줄지금말(x, t)
    낱 = _낱말들35(대상)
    mm = re.search(r"(\S+?)(?:와|과)\s*같은\s*\S*\s*$", 마)
    if mm:
        낱 += _낱말들35(mm.group(1))
    if 후 and any(w == c or (len(c) >= 2 and w.startswith(c)) for w in 낱 for c in 후):
        return True
    if re.search(r"(?:와|과)\s*(?:다르게|달리)\s*$", 마) or re.search(r"(?:와|과)\s*(?:다름|다른\s*것|차이)\s*(?:이|가|은|는)?\s*$", 마):
        return True                                    # 고침 36회. 「법령표와 다름이 맞다」 는 다름을 확인한 말
    비 = re.search(r"(상단|하단|상한|하한|위쪽|아래쪽|범위|띠|끝)\S*\s*(?:보다|밖으로|밖에|위로|아래로)\s*(?:더\s*)?(높게|낮게|크게|작게|위|아래)?\s*$", 마)
    값 = [v for v in (t.get("값") or []) if isinstance(v, (int, float)) and not isinstance(v, bool)] if t.get("갈래") == "숫자" else []
    if 비 and 값:
        r = re.search(r"\[\s*(-?\d[\d.]*)\s*,\s*(-?\d[\d.]*)\s*\]", "%s" % (x.get("글") or ""))
        if r:
            lo, hi = float(r.group(1)), float(r.group(2))
            위 = 비.group(1) in ("상단", "상한", "위쪽") or (비.group(2) or "") in ("높게", "크게", "위")
            아래 = 비.group(1) in ("하단", "하한", "아래쪽") or (비.group(2) or "") in ("낮게", "작게", "아래")
            if 위 and not 아래 and all(v > hi for v in 값):
                return True
            if 아래 and not 위 and all(v < lo for v in 값):
                return True
    return False


def _주행(x, t):
    """여러 행 분류 줄의 대표 행 (행, 지금 분류). 줄 무게 글이 「후보 행 가운데 가장 큰 13번 n」 으로 잰 행(공급자금융 줄). 없으면 None."""
    if not x or not t or t.get("갈래") != "분류" or len(t.get("행") or []) < 2:
        return None
    m = re.search(r"가장\s*큰\s*13번\s*(\d+)", "%s %s" % (x.get("무게까닭") or "", x.get("글") or ""))
    if not m:
        return None
    안읽 = _사유재료.get("엔진안읽음") or set()
    분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    for n, v, _w in t["행"]:
        if "%s" % n == m.group(1) and v:
            return ("%s" % n, 분 if n in 안읽 else v)
    return None


def _값가리킴(대상, 경):
    """대상이 값을 가리키는 말(판단값 `값가리킴말`: 법령 · 평균 · 실적 · 동종 · 공정가치 · 시가 · n 행 따위)을 담는가."""
    대상 = re.sub(r"\d*[A-Za-z]{1,2}\d+", " ", "%s" % (대상 or ""))   # 고침 36회. 기간 표지(「2H26 · 1Q25」)의 수는 값이 아니다
    for w in 경.get("값가리킴말") or []:
        try:
            if isinstance(w, str) and w and re.search(w, "%s" % (대상 or "")):
                return True
        except re.error:
            continue
    return False


def _꼴목록(v):
    """판단값 꼴 하나(글) 또는 목록을 빈 것 없는 글 목록으로."""
    return [v] if (isinstance(v, str) and v) else [w for w in (v or []) if isinstance(w, str) and w] if isinstance(v, list) else []


def _값조각글(w):
    m = re.search(r"「([^」]+)」", "%s" % w)
    return m.group(1) if m else ""


def _결정부정판단(문, a, b, t, 확인, 경, x, 잇, 끊말, 끊끝):
    """부정과 묶인 결정 말(판단값 `부정결정꼴`) 하나. 바꾸는 동사(`부정바꿈말`)가 을 · 를 · 은 · 는 대상을 받으면(「운전자본 기본을 바꾸지 않는다」) 지킴(None).
    그 밖(「53.6일로 바꾸지 않는다」 · 「정상화계단은 선언하지 않은」 · 「장부금액은 쓰지 않는다」)은 대상이 지금 값이면 경보 조각, 아니면 지킴(None)."""
    낱 = 문[:a].split()
    while 낱 and re.fullmatch(잇, 낱[-1]):
        낱.pop()
    if not 낱:
        return None
    첫 = 낱[-1]
    조사 = re.search(r"(으로|로|을|를|은|는|이|가|에)$", 첫)
    첫몸 = 첫[:조사.start()] if (조사 and 조사.start() > 0) else 첫
    모 = [첫몸] if 첫몸 else []
    for w in reversed(낱[:-1]):
        if len(모) >= _설정수(경, "대상낱말수", 4) or w in 끊말 or re.search(끊끝, w) or re.fullmatch(잇, w):
            break
        모.insert(0, w)
    대상 = " ".join(모)
    if t.get("스위치"):
        return "넘김"                                  # 스위치 줄의 부정 결정(「리스부채를 순차입금에 넣지 않는다」)은 종전 조각이 본다
    바꿈 = 경.get("부정바꿈말") if isinstance(경.get("부정바꿈말"), str) else None
    이중 = 경.get("이중부정꼴") if isinstance(경.get("이중부정꼴"), str) else None
    if 이중 and re.match(이중, 문[b:]):
        까 = _대상지금(대상, 문[:a], t, 확인, 경, False, None, x)
        return None if (까 is None or 까 == "결정아님") else "결정 말 「%s」(%s)" % (re.sub(r"\s+", " ", 대상 + " " + 문[a:]).strip()[:40], 까)
    if 바꿈 and re.match(바꿈, 문[a:b]):
        if not 조사 or 조사.group(1) in ("을", "를", "은", "는", "이", "가") or t.get("갈래") != "분류":
            return None
        표 = _분류이름표34()                           # 「이미 운전자본에 들어 있어 빼지 않는다」: 대상 안 분류 이름이 지금 분류와 다를 때만 경보
        지 = {_붙임(w) for w in _확인값들(t)}
        붙 = _붙임(대상)
        든 = set().union(*[표[k] for k in 표 if k and k in 붙]) if any(k and k in 붙 for k in 표) else set()
        if not 든 or ({_붙임(w) for w in 든} & 지):
            return None
        return "결정 말 「%s」(지금 분류와 다른 곳을 지킨다는 말)" % re.sub(r"\s+", " ", 대상 + " " + 문[a:b]).strip()[-40:]
    까 = _대상지금(대상, 문[:a], t, 확인, 경, False, None, x)
    if 까 == "결정아님" or 까:
        return None
    return "결정 말 「%s」(지금 값을 하지 않는다는 말)" % re.sub(r"\s+", " ", 대상 + " " + 문[a:b]).strip()[-40:]


def _영어사실수(s, 절, 앞, 경):
    """고침 44회(미국시험 9 MCD 오도 2). 한글 없는 글에서 수 바로 앞이 사실 앞말(판단값 `넘긴몫까닭경보.영어사실수.앞꼴`, of · was · 괄호)이고
    같은 문장(쌍반점 · 마침표까지)의 그 수 앞에 출처가 보인다는 말(`읽음꼴`, shows · gives · reports)이 있으면 참."""
    설 = 경.get("영어사실수")
    if not isinstance(설, dict) or re.search(r"[가-힣]", s or ""):
        return False
    try:
        if not re.search(설.get("앞꼴") or "(?!)", 앞[-24:]):
            return False
        i = s.find(절)
        문 = re.split(r"[;!?\n]|\.(?!\d)", (s[:i] if i >= 0 else "") )[-1] + 앞
        return bool(re.search(설.get("읽음꼴") or "(?!)", 문))
    except re.error:
        return False


def _값먼저(s, t, 확인, x=None):
    """고침 35회(판정 21회차 까닭경보 비켜감). 까닭 글을 절로 나눠, 그 줄의 결정 자리와 같은 종류의 값(숫자 줄은 숫자, 분류 줄은 분류 이름 · 별칭,
    스위치 줄은 스위치 값)이 지금 값과 다르게 나오면 결정 말이 무엇이든 경보 조각을 낸다. 결정 말이 없고 사실 꼴(`사실절꼴`: 실적 · 평균 · 과거 · 관측 · 공시 따위)이
    있는 절은 뺀다. 숫자는 결정 자리(절에 결정 말이 있거나, 「(으)로」 앞 · 절 끝 · 「가 맞다」 앞)에 있을 때만 보고, 범위 · 비교(와 · 보다 · 대비 · 의) · 부정 앞 · 줄 글의 수는 뺀다.
    분류 이름은 부정(아님 · 아닌 · 대신 · 에서 덜어낸다)과 묶이면 지금 분류일 때만 경보, 물음 꼴(볼지 · 둘지) 절은 뺀다. 판단값 `넘긴몫까닭경보.값먼저`."""
    경 = 까닭경보설정()
    먼 = 경.get("값먼저") if isinstance(경.get("값먼저"), dict) else None
    if not 먼 or not t:
        return []
    갈 = t.get("갈래")
    s = re.sub(r"\s*\(\d{4}-\d{2}-\d{2}\)\s*$", "", "%s" % (s or ""))
    결꼴 = _꼴목록(경.get("결정꼴")) + _꼴목록(경.get("결정말")) + _꼴목록(경.get("부정결정꼴"))
    for k in ("이다꼴", "영어결정꼴", "뒤대상꼴"):
        if isinstance(경.get(k), str) and 경[k]:
            결꼴.append(경[k])
    try:
        결 = re.compile("|".join("(?:%s)" % w for w in 결꼴)) if 결꼴 else None
        사실 = re.compile(먼["사실절꼴"]) if isinstance(먼.get("사실절꼴"), str) else None
        비교 = re.compile(먼["수뒤뺌꼴"]) if isinstance(먼.get("수뒤뺌꼴"), str) else None
        자리 = re.compile(먼["수자리꼴"]) if isinstance(먼.get("수자리꼴"), str) else None
        부정 = re.compile(먼["수부정꼴"]) if isinstance(먼.get("수부정꼴"), str) else None
        분부 = re.compile(먼["분류부정꼴"]) if isinstance(먼.get("분류부정꼴"), str) else None
        물음 = re.compile(먼["물음꼴"]) if isinstance(먼.get("물음꼴"), str) else None
        지난 = re.compile(먼["지난꼴"]) if isinstance(먼.get("지난꼴"), str) else None
        붙음 = re.compile(먼["수붙음꼴"]) if isinstance(먼.get("수붙음꼴"), str) else None
        근앞 = re.compile(먼["근거수앞꼴"]) if isinstance(먼.get("근거수앞꼴"), str) else None
        없지 = re.compile(먼["값없을때지킴꼴"]) if isinstance(먼.get("값없을때지킴꼴"), str) else None
        곁뺌 = re.compile(먼["지금수곁뺌"]) if isinstance(먼.get("지금수곁뺌"), str) else None
        값머리 = re.compile(먼["값머리꼴"]) if isinstance(먼.get("값머리꼴"), str) else None
    except re.error:
        return []
    줄글 = "%s" % ((x or {}).get("글") or "")
    줄수 = {re.sub(r"[,\s]", "", w) for w in re.findall(r"-?\d[\d,]*(?:\.\d+)?\s*%?", 줄글)}
    낸 = []
    # 고침 36회(판정 22회차 명사문 비켜감 「반기보고서상 지급조건 50일」 · 「…의 답은 1500」 · 「동종 평균 βU 는 0.62 정도」).
    # 글 어디에도 지금 값과 같은 수가 없으면 사실 꼴 절도 결정 자리의 수를 본다. 지금 값이 있어도 이 줄 항목 이름 바로 뒤 수(「매입채무 50일」)는 본다
    값0 = [v for v in ((t.get("값") or []) if 갈 == "숫자" else ([t.get("값")] if 갈 == "구조" else [])) if isinstance(v, (int, float)) and not isinstance(v, bool)]
    전지 = (not 값0) or any(_수맞음(g, 수, 값0, 경, 보) for 보, g, 수 in _대상수들(s, 경))
    if 갈 == "분류" and not t.get("스위치"):
        표0 = _분류이름표34()                          # 분류 줄은 글에 지금 분류 이름이 없으면 사실 꼴 절의 분류 이름도 본다(「13번 13 은 반기보고서상 cash equivalent」)
        지0 = {_붙임(w) for w in _확인값들(t)}
        붙s = _붙임(s)
        전지 = any(k and k in 붙s and ({_붙임(w) for w in 표0[k]} & 지0) for k in 표0)
    항목 = re.sub(r"^[\d\s.]+", "", re.split(r"[.:(（]", 줄글, 1)[0]).strip() if 줄글 else ""
    # 고침 38회(판정 24회차 B24-3). 동사 없이 결정 머리(「최종은 · 실제 적용은 · 이 행은」, 판단값 `값먼저.결정머리꼴`)나 이 줄 항목 이름 주어(「무형자산 취득은」)
    # 뒤에 값만 적은 절은 결정 절이다. 그 머리 앞에서 절을 끊고, 머리 절은 사실 꼴(반기보고서상)이 있어도 결정 자리로 본다
    머꼴 = [먼["결정머리꼴"]] if isinstance(먼.get("결정머리꼴"), str) and 먼["결정머리꼴"] else []
    항낱 = [re.sub(r"의$", "", w) for w in re.findall(r"[가-힣A-Za-z]{2,}", 항목)]
    if 항낱 and sum(len(w) for w in 항낱) >= 4:
        머꼴.append(r"\s*(?:의\s*)?".join(re.escape(w) for w in 항낱) + r"\s*(?:은|는)(?=\s)")
    머 = None
    try:
        머 = re.compile("|".join("(?:%s)" % w for w in 머꼴)) if 머꼴 else None
        if 머:
            s = re.sub(r"\s(?=%s)" % 머.pattern, "\x01", s)
    except re.error:
        머 = None
    for 절 in re.split(r"(?<!\d)\.(?!\d)|\.(?=\s|$)|[!?;\n\x01]+|,(?!\d)|，", s):
        if not 절.strip():
            continue
        머절 = bool(머 and 머.match(절))
        결있 = 머절 or bool(결 and 결.search(절)) or bool(isinstance(먼.get("수기준끝꼴"), str) and re.search(먼["수기준끝꼴"], 절))
        항목수 = bool(항목 and len(항목) >= 4 and any(len(w) >= 2 and 항목.startswith(w) for w in re.findall(r"([가-힣A-Za-z]+)\s*-?\d", 절)))
        if 갈 == "분류" and _분류금액사실걷기(절, t).strip():
            for 키, 말 in (("일부꼴", "일부 몫만 분류, 소비처는 행 전체에 걸린다"), ("분류줄값끝꼴", "분류 줄에 금액 값")):
                try:                                   # 고침 36회. 「3.83조 가운데 1조만 비영업자산」 · 「…검토 결과 15억이다」(사실 꼴 절이어도 본다)
                    mq = re.search(먼[키], 절) if isinstance(먼.get(키), str) and 먼[키] else None
                except re.error:
                    mq = None
                if mq:
                    w = "값 「%s」(%s)" % (mq.group(0).strip(), 말)
                    if w not in 낸:
                        낸.append(w)
        if 사실 and not 결있 and not 머절 and 사실.search(절) and 전지 and not 항목수:
            continue
        if 물음 and 물음.search(절):
            continue
        if 갈 in ("숫자", "못세움") or (갈 == "구조" and not isinstance(t.get("값"), str)):
            값 = [v for v in ((t.get("값") or []) if 갈 == "숫자" else ([t.get("값")] if 갈 == "구조" else [])) if isinstance(v, (int, float)) and not isinstance(v, bool)]
            큰문 = float(((경.get("숫자견줌") or {}) if isinstance(경.get("숫자견줌"), dict) else {}).get("큰값문턱", 10))
            맞갈 = ({"분수", "그냥", "한글"} if all(abs(v) < 큰문 for v in 값) else {"그냥", "일배", "금액", "한글"}) if 값 else {"분수", "그냥", "한글", "일배", "금액"}
            모두 = bool(isinstance(경.get("모두말"), str) and re.search(경["모두말"], 절))
            자값 = _대상자리값(절, 값, t.get("자리말") or [], 경) if len(값) > 1 else []
            수목 = [(보, g, 수) for 보, g, 수 in _대상수들(절, 경)]
            지금수 = bool(값) and any(g in 맞갈 and _수맞음(g, 수, 자값 or 값, 경, 보) for 보, g, 수 in 수목)
            끝 = 0
            for 보, g, 수 in 수목:
                i = 절.find(보, 끝)
                if i < 0:
                    continue
                j = i + len(보)
                끝 = j
                뒤, 앞 = 절[j:], 절[:i]
                다른갈 = bool(값 and g == "금액" and "분수" in 맞갈)      # 고침 36회. 비율 줄에 금액(「-1,216억 수준을 유지한다」)은 값 종류가 다르다
                if (g not in 맞갈 and not 다른갈) or re.search(r"[~∼]\s*$", 앞) or re.match(r"\s*[~∼]", 뒤) or "%p" in 보:
                    continue
                if (비교 and 비교.match(뒤)) or (부정 and 부정.match(뒤)):
                    continue
                if (붙음 and (붙음.match(뒤) or 붙음.search(앞[-1:]))) or (근앞 and 근앞.search(앞)):
                    continue                           # 2H26 · IFRS16 · 주석 18 · 「21 · 108 에서」
                if not 값 and 없지 and 없지.search(절):
                    continue                           # 견줄 지금 값이 없는 줄에서 「장부 220억으로 둔다」 · 「그대로 둔다」
                if 지금수 and 곁뺌 and not 곁뺌.match(뒤) and not _수맞음(g, 수, 자값 or 값, 경, 보, 절):
                    continue                           # 지금 값과 같은 수가 있는 절의 다른 수(「지급조건 45일이라 46일로 둔다」)는 사실
                try:
                    사앞 = bool(isinstance(경.get("사실수앞꼴"), str) and re.search(경["사실수앞꼴"], 앞[-16:]))
                except re.error:
                    사앞 = False
                if _영어사실수(s, 절, 앞, 경) and not _결정수뒤(뒤):
                    continue                           # 고침 44회(미국시험 9 오도). 「tax note shows … of 878」 의 수는 출처 사실이다
                if 사앞 and not _결정수뒤(뒤) and (전지 or not (자리 and 자리.match(뒤))):
                    continue                           # 고침 36회. 글에 지금 값이 없으면 실적 · 평균 뒤 수도 절 끝 자리면 본다(「동종 평균 βU 는 0.62 정도」)
                if (re.sub(r"[,\s]", "", 보) in 줄수 and not re.match(r"\s*(?:으로|로)(?![가-힣])", 뒤) and not (값머리 and 값머리.search(앞))
                        and not (자값 and not _수맞음(g, 수, 자값, 경, 보))):
                    continue                           # 줄 글(도구가 적은 지금 상태)의 수를 다시 적은 것(고침 36회: 절의 자리 말 값과 다르면 본다, 「TV 임금상승률 3%」)
                if not (결있 or (자리 and 자리.match(뒤))):
                    continue
                if not 값:
                    w = "값 「%s」(견줄 지금 값 없음)" % 보
                elif 다른갈:
                    w = "값 「%s」(지금 %s, 금액이라 값 종류가 다름)" % (보, ", ".join(_수글(v) for v in 값))
                elif 모두 and len(값) > 1:
                    if all(_수맞음(g, 수, [v], 경, 보) for v in 값):
                        continue
                    w = "값 「%s」(모든 자리 지금 %s)" % (보, ", ".join(_수글(v) for v in 값))
                else:
                    기 = 자값 or 값
                    if _수맞음(g, 수, 기, 경, 보, 절):
                        continue
                    w = "값 「%s」(지금 %s)" % (보, ", ".join(_수글(v) for v in 기))
                if w not in 낸:
                    낸.append(w)
        elif 갈 == "분류":
            표 = _분류이름표34()
            주 = _가리킨행값(t) or _주행(x, t)            # 고침 36회. 글이 가리킨 이 줄의 행(「37 에 들어 있어」)이 먼저다
            지 = {_붙임(w) for w in _확인값들(t)}
            if t.get("스위치"):
                짝 = ((결정대조설정().get("스위치짝분류") or {}).get(t["스위치"][0]) or {}).get(t["스위치"][1])
                지 = {_붙임(w) for w in 짝 or [] if isinstance(w, str)}      # 스위치 줄은 지금 스위치 값이 거는 분류(`넘긴몫결정대조.스위치짝분류`)와 견준다
            스대 = ((먼.get("스위치대상말") or {}) if isinstance(먼.get("스위치대상말"), dict) else {}).get(t["스위치"][0]) if t.get("스위치") else None
            행지 = {"%s" % n: v for n, v, _w in t.get("행") or []}
            rm = re.search(r"(?:13번\s*)?(\d+)\s*(?:은|는|행|번)", 절)
            if rm and rm.group(1) in 행지 and 행지[rm.group(1)]:
                지 = {_붙임((결정대조설정().get("별칭") or {}).get(행지[rm.group(1)], 행지[rm.group(1)]))}
            elif 주:
                지 = {_붙임((결정대조설정().get("별칭") or {}).get(주[1], 주[1]))}
            가림 = 절
            try:                                        # 고침 51회(판정 37회차 헛 까닭경보). 이 줄 행 이름(기타유동금융부채 · 유동차입금) 안의 분류 말은 분류로 읽지 않는다
                표붙 = {_붙임(k) for k in 표}
                for n in sorted(_줄이름들(x, tuple("%s" % r[0] for r in t.get("행") or [] if r), t)[0], key=len, reverse=True):
                    if len(n) >= 3 and n not in 표붙 and any(k and k in n for k in 표붙) and re.search(r"[가-힣]", n):
                        가림 = re.sub(r"\s*".join(re.escape(c) for c in n), " ", 가림)
            except (re.error, TypeError):
                pass
            지0 = 지
            # 고침 38회(판정 24회차 B24-2). 여러 행 줄은 분류 이름마다 바로 앞 행 말(「37 은 · 35 도」)의 지금 값과 견준다(「37 은 이자부부채고 35 도 이자부부채」)
            머행 = [(q.start(), q.group(1)) for q in re.finditer(r"(?<![\d.,%A-Za-z-])(?:13번\s*)?(\d{1,3})\s*(?:은|는|도|행은|행도|을|를)(?=\s)", 절)
                  if q.group(1) in 행지 and 행지[q.group(1)]] if len(행지) > 1 else []
            for k in (sorted(표, key=len, reverse=True) if 지 else []):
                꼴k = r"\s*".join(re.escape(c) for c in k)
                for mm in list(re.finditer(꼴k, 가림)):
                    뒤 = 가림[mm.end():]
                    앞머 = [n for i, n in 머행 if i < mm.start()]
                    지 = {_붙임((결정대조설정().get("별칭") or {}).get(행지[앞머[-1]], 행지[앞머[-1]]))} if 앞머 else 지0
                    주행말 = ("13번 %s %s" % (앞머[-1], 행지[앞머[-1]])) if 앞머 else None
                    if 지난 and 지난.match(뒤):
                        continue
                    if 스대 and not _스위치주제맞음(절[:mm.start()], 스대):
                        continue                       # 스위치 줄은 주제가 스위치 대상(리스부채)인 분류 말만 본다(「사용권자산을 영업자산으로」 는 뺀다)
                    든 = {_붙임(w) for w in 표[k]}
                    if 분부 and 분부.match(뒤):
                        if 든 & 지:
                            w = "분류 「%s」 를 부정(지금 %s)" % (mm.group(0).strip(), " · ".join(sorted(_확인값들(t))))
                            if w not in 낸:
                                낸.append(w)
                        continue
                    if not (든 & 지):
                        w = "분류 「%s」(지금 %s)" % (mm.group(0).strip(), 주행말 or (" · ".join(sorted(set(_확인값들(t)))) if not 주 else "13번 %s %s" % 주))
                        if w not in 낸:
                            낸.append(w)
                    elif t.get("가리킨행들") and isinstance(경.get("모두말"), str) and re.search(경["모두말"], 절):
                        # 고침 36회(판정 22회차 한섬 「35 · 37 모두 운전자본」). 여러 행 「모두」 는 행마다 견준다
                        for n in t["가리킨행들"]:
                            v = 행지.get(n)
                            if v and _붙임((결정대조설정().get("별칭") or {}).get(v, v)) not in 든:
                                w = "분류 「%s」(13번 %s 지금 %s)" % (mm.group(0).strip(), n, v)
                                if w not in 낸:
                                    낸.append(w)
                가림 = re.sub(꼴k, lambda q: "□" * len(q.group(0)), 가림)
            if t.get("스위치"):
                _칸, 지값, 값들 = t["스위치"]
                for w2 in 값들 or []:
                    if isinstance(w2, str) and len(_붙임(w2)) >= 2 and _붙임(w2) != _붙임(지값):
                        for mm in re.finditer(re.escape(w2), 절):
                            if not (분부 and 분부.match(절[mm.end():])):
                                w = "스위치 값 「%s」(지금 %s)" % (w2, 지값)
                                if w not in 낸:
                                    낸.append(w)
    return 낸


def _스위치주제맞음(앞, 대상말):
    """스위치 줄에서 분류 이름 앞 글의 마지막 주제(「…을 · 를 · 은 · 는」 또는 대상말)가 스위치 대상말(리스부채)이면 True."""
    i = 앞.rfind(대상말)
    if i < 0:
        return False
    딴 = [m.end() for m in re.finditer(r"[가-힣A-Za-z]+(?:을|를|은|는)(?=\s)", 앞) if 대상말 not in m.group(0)]
    return i > max(딴, default=-1)


# ── 고침 36회(warn-36, 판정 22회차 까닭경보 비켜감 · 헛 까닭경보 · 미루기 놓침 · 새 지나친 거절). 판단값 `넘긴몫까닭경보.가림`.
#    까닭경보 판별 앞에 글을 고른다(단위 맞춤, 부정 · 기각된 다른 값 가림, 다른 행 조각 가림, 가리킨 행). 낱말 목록이 아니라 문장 꼴로 가린다.
#    미루기 말이 지난 상태를 지금 확정으로 끝내는 꼴(「지난 회차 보류를 이번에 풀었다」)은 미루기가 아니다.

def _가림설정():
    """판단값 `넘긴몫까닭경보.가림`. 없으면 빈 사전(종전대로 본다)."""
    v = 까닭경보설정().get("가림")
    return v if isinstance(v, dict) else {}


def _단위맞춤(s, 가=None):
    """판단값 `가림.단위맞춤` [{꼴, 배, 단위}]: 꼴의 (부호)(수) 를 수 × 배 + 단위로 옮겨 적는다(「-30 퍼밀」 을 「-3%」, 「1.0 십억」 을 「10억」, 「6.6주」 를 「46.2일」)."""
    가 = _가림설정() if 가 is None else 가
    for e in 가.get("단위맞춤") or []:
        if not (isinstance(e, dict) and isinstance(e.get("꼴"), str) and e["꼴"] and isinstance(e.get("배"), (int, float))):
            continue

        def 바꿈(m, e=e):
            try:
                v = float(m.group(2).replace(",", "")) * float(e["배"])
            except (ValueError, IndexError):
                return m.group(0)
            앞 = re.match(r"\s*", m.group(0)).group(0)      # 고침 37회. 꼴 머리 빈칸(「반영해 231.5 퍼밀」)을 지운 채 붙이지 않는다
            return "%s%s%s%s" % (앞, m.group(1) or "", "%.10g" % v, e.get("단위") or "")
        try:
            s = re.sub(e["꼴"], 바꿈, s)
        except re.error:
            continue
    return s


def _줄행들(t):
    return ["%s" % n for n, _v, _w in (t.get("행") or [])] if (t and t.get("갈래") == "분류" and not t.get("스위치")) else []


def _기각가림(s, t, x=None):
    """까닭경보 판별에 넘길 글과 덧 t. (가) 단위 맞춤. (나) 부정 · 기각 가림(판단값 `가림.기각꼴`): 지금 값이 아닌 값 X(분류 줄은 분류 이름 · 별칭,
    숫자 줄은 수) 바로 뒤가 부정 · 기각 꼴(「X 로 옮기지 않는다 · X 아님 · X 성격 없음 · X 로 하자는 안은 버렸다 · X 는 참고만 한다 · X was one-off」)이면
    X 와 그 말을 가린다. 지금 값이면 가리지 않는다(지금 값을 부정하는 글은 경보 몫). 「A 가 아니라 B」 는 A 만 가리므로 B 가 결정 값으로 남는다.
    (다) 다른 행 가림: 행이 있는 분류 줄에서 이 줄에 없는 행 번호를 주제로 한 조각(「13번 42 는 이자부부채」)을 다음 행 말 · 문장 끝까지 가린다.
    (라) 가리킨 행: 행이 둘 이상인 분류 줄에서 이 줄의 행 번호가 글에 하나만 나오면(「37 에 들어 있어」 · 「단기차입금(37)」) 덧 t `가리킨행`, 둘 이상이면 `가리킨행들`."""
    가 = _가림설정()
    if not 가 or not t:
        return s, t
    원글 = s                                            # 고침 50회(헛 까닭경보). 가리기 전 글(`_행별다른분류` 가 행 번호와 분류를 맞댄다)
    s = _단위맞춤(s, 가)
    s, 극버림 = _극성곱(s, t, 가, x)                     # 고침 39회(판정 25회차 C25-1 ~ C25-4). 옮김 · 명제 받음 · 양보절의 극성을 곱해 고쳐 적는다
    s = _옮겨받기(s, t, 가)                              # 고침 38회(판정 24회차 B24-2). 「37 은 이자부부채고 35 도 그렇다」 를 「… 35 도 이자부부채」 로 적는다
    s = _이중부정바꿈(s, 가)                            # 고침 37회. 「X 로 바꾸지 않는다는 안은 기각」 · 「X 를 버리지 않는다」 는 X 를 고른 말로 고쳐 적는다
    t2 = dict(t)
    t2["원글"] = 원글
    갈 = t.get("갈래")
    버림 = list(극버림)                                 # 고침 37회. 지금 값을 버리는 말(기각 · 부정의 대상이 지금 값)
    경 = 까닭경보설정()
    try:
        기 = re.compile("|".join("(?:%s)" % w for w in _꼴목록(가.get("기각꼴")))) if _꼴목록(가.get("기각꼴")) else None
    except re.error:
        기 = None
    try:
        이중 = re.compile(경["이중부정꼴"]) if isinstance(경.get("이중부정꼴"), str) and 경["이중부정꼴"] else None
    except re.error:
        이중 = None
    후 = []
    if _줄행들(t):
        # 고침 38회(판정 24회차 헛 까닭경보). 다른 행 조각(「13번 42 는 운전자본 아님」)은 기각 · 부정 판별 앞에 가린다. 다른 행 말의 부정을 이 줄 값 버림으로 읽지 않는다
        s = _행머리가림(s, t, 가, _줄행들(t), 먼저=True)
    if 갈 == "분류" and not t.get("스위치"):
        표 = _분류이름표34()
        지 = {_붙임(w) for w in _확인값들(t)}
        행값 = [{_붙임(v)} for _n, v, _w in (t.get("행") or []) if v]
        전지 = set.intersection(*행값) if 행값 else 지      # 여러 행 줄은 모든 행의 지금 값일 때만 「지금 값을 버리는 말」 로 본다
        덮 = s
        행지 = {"%s" % n: _붙임(v) for n, v, _w in (t.get("행") or []) if v} if len(t.get("행") or []) > 1 else {}
        for k in sorted(표, key=len, reverse=True):
            if not k:
                continue
            꼴k = r"\s*".join(re.escape(c) for c in k)
            for m in re.finditer(꼴k, 덮):
                든 = {_붙임(w) for w in 표[k]}
                지금, 전지금 = bool(든 & 지), bool(든 & 전지)
                # 고침 38회(판정 24회차 헛 까닭경보). 여러 행 줄에서 같은 문장 앞에 이 줄의 행 말(「35 는 · 35 를」)이 있으면 그 행의 지금 값과 견준다
                # (「35 는 이자부부채 아님」 의 이자부부채는 35 의 지금 값이 아니라 가린다, 「35 를 운전자본으로 두지 않을 이유가 없다」 는 35 의 지금 값을 지킨다)
                if 행지:
                    문a = _문장자리(s, m.start(), m.end())[0]
                    앞행 = [q.group(1) for q in re.finditer(r"(?<![\d.,%])(\d{1,3})\s*(?:은|는|을|를|도|행은|행도|행을)(?=\s)", s[문a:m.start()]) if q.group(1) in 행지]
                    if 앞행:
                        지금 = 전지금 = 행지[앞행[-1]] in 든
                후.append((m.start(), m.end(), 지금, 전지금))
            덮 = re.sub(꼴k, lambda q: "\0" * len(q.group(0)), 덮)
    elif 갈 in ("숫자", "못세움") or (갈 == "구조" and isinstance(t.get("값"), (int, float)) and not isinstance(t.get("값"), bool)):
        값 = [v for v in ((t.get("값") or []) if 갈 == "숫자" else ([t.get("값")] if 갈 == "구조" else [])) if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if 갈 == "못세움" and x is not None:
            값 = [수 for _보, _g, 수 in _대상수들("%s" % (x.get("글") or ""), 경)]      # 못세움 줄은 줄 글에 나온 수를 지금 값으로 본다(「4.71% 에 동의하지 않는다」 는 지금 값 반대)
        끝 = 0
        for 보, g, 수 in _대상수들(s, 경):
            i = s.find(보, 끝)
            if i < 0:
                continue
            끝 = i + len(보)
            a0, _b0 = _문장자리(s, i, 끝)
            자 = _대상자리값(s[a0:끝], 값, t.get("자리말") or [], 경) if len(값) > 1 else []
            맞 = bool(값) and _수맞음(g, 수, 자 or 값, 경, 보)
            후.append((i, 끝, 맞, 맞))      # 자리 말(TV)이 있으면 그 자리 값과 견준다
    try:
        같 = re.compile(가["같음꼴"]) if isinstance(가.get("같음꼴"), str) and 가["같음꼴"] else None
    except re.error:
        같 = None
    # 고침 38회(판정 24회차 B24-1). 값 없이 지금 값을 가리키는 말(「지금 세율 · 그대로 두자 · 장부가 유지」, 판단값 `가림.지금지시꼴`)도 지금 값 자리로 본다
    if 기 and isinstance(가.get("지금지시꼴"), str) and 가["지금지시꼴"]:
        try:
            for m in re.finditer(가["지금지시꼴"], s):
                if not any(z[0] <= m.start() < z[1] or m.start() <= z[0] < m.end() for z in 후):
                    후.append((m.start(), m.end(), True, True))
        except re.error:
            pass
    if 기:
        try:
            바꿈말 = re.compile(가["지금버림뺄말"]) if isinstance(가.get("지금버림뺄말"), str) and 가["지금버림뺄말"] else None
        except re.error:
            바꿈말 = None
        for a, b, 지금, 전지금 in sorted(후, reverse=True):
            m = 기.match(s, b)
            겹, 고름 = None, False                       # 고침 38회. 이중부정(겹친 부정)의 끝 자리, 지금 아닌 값을 고른 말인가
            if m and 이중 and 이중.match(s[m.end():]):
                겹 = m.end() + 이중.match(s[m.end():]).end()
                m = None                                # 「X 로 두지 않을 까닭이 없다」 는 X 를 정한 말이다(판단값 `이중부정꼴`)
            elif m and m.end() > b:
                # 고침 38회(판정 24회차 B24-1 · 헛 까닭경보). 기각된 명제의 극성을 본다. 부정 뒤에 다시 기각 · 부정이 오면(「X 는 참고만 한다는 의견은 기각 ·
                # X 가 아닌 것은 아니다」, 판단값 `가림.이중뒤꼴`) X 를 고른 말이다. 기각된 명제 안 서술이 X 를 버리는 말이면(「X 를 버리자는 · X 가 틀렸다는 ·
                # X 에서 빼자는 안은 받지 않았다」, 판단값 `가림.명제부정꼴`) X 를 지키는 말이다
                뒤겹 = _꼴맞음(가.get("이중뒤꼴"), s, m.end())
                if 뒤겹:
                    겹, 고름 = 뒤겹.end(), True
                    m = None
                elif _명제부정(s[b:m.end()], 가):
                    if 지금:
                        겹 = m.end()
                        m = None
                    elif _명제부정(s[b:m.end()], 가, 단언=True):
                        겹, 고름 = m.end(), True        # 「이자부부채가 아니라는 의견은 받지 않았다」 는 지금 아닌 X 를 고른 말이다(판정 23회차 에스원)
                        m = None
            if 겹 is not None:
                if 지금:
                    if 전지금:
                        s = s[:a] + "□" * (겹 - a) + s[겹:]
                elif 고름:
                    버림.insert(0, "지금과 다른 값을 고르는 말 「%s」" % re.sub(r"\s+", " ", s[a:겹]).strip()[:40])
                continue
            if not m and not 지금 and 같:
                m = 같.match(s, b)                       # 고침 37회. 「6.6주 곧 46일」 의 앞 값은 뒤 값을 바꿔 적은 말이다(판단값 `가림.같음꼴`)
            if m and m.end() > b and 지금:
                # 고침 37회(판정 23회차 N23-1 · 제일기획 N23-2). 기각 · 부정의 대상이 지금 값이면 지금 값을 버리는 결정이다. 가리지 않고 경보 재료로 남긴다
                # (「46일로 두자는 안은 받지 않았다 · 27.5% 는 받지 않는다 · 비영업자산이라는 판단을 버렸다」). 「X 로 바꾸지 않는다」 따위 바꿈 말 부정은 뺀다(판단값 `가림.지금버림뺄말`)
                if 전지금 and not (바꿈말 and 바꿈말.search(s[b:m.end()])):
                    버림.insert(0, "지금 값을 버리는 말 「%s」" % re.sub(r"\s+", " ", s[a:m.end()]).strip()[:40])
                continue
            if m and m.end() > b:
                s = s[:a] + "□" * (m.end() - a) + s[m.end():]
    행들 = _줄행들(t)
    수머 = 가.get("수줄행머리꼴") if isinstance(가.get("수줄행머리꼴"), str) and 가.get("수줄행머리꼴") else None
    if 수머 and 갈 in ("숫자", "구조") and x is not None:
        # 고침 37회(판정 23회차 오뚜기 헛 까닭경보). 숫자 줄 글의 「13번 10 은 50일로 둔다 · 매출채권(10)은 50일」 은 다른 행 말이다.
        # 줄 글이 그 행 번호를 말하지 않으면 조각(판단값 `가림.행조각끝꼴` 까지)을 가린다
        줄글 = "%s" % (x.get("글") or "")
        끝꼴0 = 가.get("행조각끝꼴") if isinstance(가.get("행조각끝꼴"), str) and 가.get("행조각끝꼴") else r"[.!?;\n]"
        try:
            for m in reversed(list(re.finditer(수머, s))):
                n = m.group("n") or m.group("n2") or m.groupdict().get("n3")
                if not n:
                    continue
                if re.search(r"(?:13번\s*%s|\(\s*%s\s*\))(?!\d)" % (n, n), 줄글) or n == "%s" % (x.get("번호") or ""):
                    continue                            # 고침 38회(판정 24회차 B24-4). 「무형자산의 취득(160) 은」 은 이 줄(번호 160)의 말이다
                if m.groupdict().get("n3") and re.search(r"(?<![A-Za-z\d-])%s(?!\d)" % re.escape(n), 줄글):
                    continue                            # 고침 38회(판정 24회차 헛 까닭경보). 「A-79 는 22.15%」 는 줄 글이 A-80 이면 다른 항목 말이다
                e = re.search(끝꼴0, s[m.end():])
                b = m.end() + (e.start() if e else len(s) - m.end())
                if not re.search(r"\d", s[m.end():b]):
                    continue                            # 수 없는 조각(「13번 43 은 이자부부채로 둔다」)은 이 줄 항목의 다른 결정일 수 있어 남긴다
                if not any(z[2] and not (m.start() <= z[0] < b) for z in 후):
                    continue                            # 조각 밖에 지금 값이 없으면 그 조각이 이 줄 값을 말한 것일 수 있어 남긴다(경보 쪽)
                s = s[:m.start()] + "□" * (b - m.start()) + s[b:]
        except (re.error, IndexError):
            pass
    if 행들 and len(행들) > 1 and isinstance(가.get("각각꼴"), str) and 가.get("각각꼴"):
        # 고침 37회(판정 23회차 한섬). 「35 · 37 은 각각 운전자본, 이자부부채로 둔다」 는 행마다 견줘 모두 지금 값이면 가린다
        행지 = {"%s" % k: _붙임(v) for k, v, _w in t.get("행") or [] if v}
        표 = _분류이름표34()
        try:
            for m in reversed(list(re.finditer(가["각각꼴"], s))):
                rs = re.findall(r"\d{1,3}", m.group("rows"))
                vs = [w.strip() for w in re.split(r"[,·]|\s(?:와|과|및)\s", m.group("vals")) if w.strip()]
                if len(rs) == len(vs) and all(r in 행지 and 행지[r] in ({_붙임(w) for w in 표.get(_붙임(v), set())} | {_붙임(v)}) for r, v in zip(rs, vs)):
                    s = s[:m.start()] + "□" * (m.end() - m.start()) + s[m.end():]
        except (re.error, IndexError, KeyError):
            pass
    if 행들:
        s = _행머리가림(s, t, 가, 행들)
        if len(행들) > 1:
            꼴 = 가.get("행가리킴꼴") if isinstance(가.get("행가리킴꼴"), str) else None
            참 = []
            try:
                for m in re.finditer(꼴, s) if 꼴 else []:
                    if m.group("n") in 행들:
                        참.append(m.group("n"))
            except (re.error, IndexError):
                참 = []
            참 = list(dict.fromkeys(참))
            if not 참 and isinstance(가.get("모든행꼴"), str) and 가["모든행꼴"]:
                try:
                    if re.search(가["모든행꼴"], s):
                        참 = list(행들)         # 고침 37회(판정 23회차 한섬). 「두 행 모두 운전자본으로 둔다」 는 행마다 견준다(판단값 `가림.모든행꼴`)
                except re.error:
                    pass
            if len(참) == 1:
                t2["가리킨행"] = 참[0]
            elif len(참) > 1:
                t2["가리킨행들"] = 참
    if 버림:
        t2["가림경보"] = list(dict.fromkeys(버림))
    return s, t2


def _행머리가림(s, t, 가, 행들, 먼저=False):
    """다른 행 가림(_기각가림 (다)). 먼저=True 면 기각 · 부정 판별 앞에 이 줄에 없는 행의 조각만 가린다(옮김 말이 붙은 조각은 뒤로 미룬다)."""
    머 = 가.get("행머리꼴") if isinstance(가.get("행머리꼴"), str) else None
    try:
        머들 = list(re.finditer(머, s)) if 머 else []
        if len(행들) > 1:
            # 여러 행 줄은 「13번」 없이 이 줄의 행 번호가 주제인 조각(「37 은 …」)도 행 조각으로 본다
            맨 = r"(?<![\d.,%%A-Za-z-])(?P<n>%s)\s*(?:은|는|행은|행도)(?=\s)" % "|".join(re.escape(r) for r in sorted(행들, key=len, reverse=True))
            머들 += [m for m in re.finditer(맨, s) if not any(q.start() <= m.start() < q.end() for q in 머들)]
            머들.sort(key=lambda q: q.start())
        # 고침 38회(판정 24회차 헛 까닭경보). 「13번」 없이 이 줄에 없는 행 번호가 주제인 조각(「43 은 이자부부채로 한다 · 43 행은 …」)도 다른 행 말로 본다.
        # 근거 번호(「주석 18 은」, 판단값 `넘긴몫까닭경보.값먼저.근거수앞꼴`)는 뺀다
        경0 = (까닭경보설정().get("값먼저") or {})
        근앞 = 경0.get("근거수앞꼴") if isinstance(경0.get("근거수앞꼴"), str) and 경0.get("근거수앞꼴") else None
        맨밖 = [m for m in re.finditer(r"(?<![\d.,%A-Za-z-])(?P<n>\d{1,3})\s*(?:은|는|행은|행도)(?=\s)", s)
               if m.group("n") not in 행들 and not any(q.start() <= m.start() < q.end() for q in 머들)
               and not (근앞 and re.search(근앞, s[max(0, m.start() - 8):m.start()]))
               and not re.search(r"13번\s*$", s[:m.start()])]
        if 맨밖:
            머들 = sorted(머들 + 맨밖, key=lambda q: q.start())
        끝꼴 = 가.get("행조각끝꼴") if isinstance(가.get("행조각끝꼴"), str) and 가.get("행조각끝꼴") else r"[.!?;\n]|,\s*(?=(?:13번\s*)?\d{1,3}\s*(?:은|는|행|번))"
        옮꼴 = 가.get("행옮김꼴") if isinstance(가.get("행옮김꼴"), str) and 가.get("행옮김꼴") else None
        for m in reversed(머들):
            n = m.group("n")
            뒤 = s[m.end():]
            # 고침 37회(판정 23회차 N23-1). 조각은 쉼표 · 「이고」 · 다음 행 말 · 「이 행」 에서 끊는다(판단값 `가림.행조각끝꼴`). 같은 문장의 이 행 결정을 가리지 않는다
            e = re.search(끝꼴, 뒤)
            b = m.end() + (e.start() if e else len(뒤))
            # 「13번 42 는 이자부부채, 13 도 마찬가지」 처럼 뒤 말이 조각 값을 이 줄의 행으로 옮기면(판단값 `가림.행옮김꼴`) 조각을 그 행 말로 읽는다
            문끝 = re.search(r"[.!?;\n]", s[b:])
            옮 = re.match(옮꼴, s[b:b + (문끝.start() if 문끝 else len(s) - b)]) if 옮꼴 else None
            옮행 = None
            if 옮:
                w = re.sub(r"\s+", "", 옮.group("n"))
                옮행 = w if w in 행들 else (행들[0] if (not w.isdigit() and len(행들) == 1) else None)
            # 고침 38회(판정 24회차 B24-2). 「13번 39 도 마찬가지로 이자부부채」 는 다른 행 말에 이 줄도 같다는 말이다(판단값 `가림.도옮김꼴`). 한 행 줄은 이 행 말로 읽는다
            도옮 = 가.get("도옮김꼴") if isinstance(가.get("도옮김꼴"), str) and 가.get("도옮김꼴") else None
            if (not 옮행 and 도옮 and len(행들) == 1 and n not in 행들 and re.search(r"도\s*$", m.group(0))
                    and re.match(도옮, s[m.end():b])):
                옮행 = 행들[0]
            if 먼저 and (n in 행들 or 옮 or (도옮 and re.search(r"도\s*$", m.group(0)))):
                continue                                # 먼저 가릴 때는 이 줄 행 말 · 옮김 말이 붙은 조각을 남긴다(뒤 판별에서 본다)
            if 옮행 and 옮행 != n:
                s = s[:m.start("n")] + 옮행 + s[m.end("n"):]
                continue
            # 고침 38회. 「35 와 37 은 둘 다 …」 처럼 이 줄의 다른 행과 함께 쓴 주어는 행마다 맞을 때만 가린다
            짝 = re.search(r"(?<![\d.,%A-Za-z-])(\d{1,3})\s*(?:와|과|·|,|및)\s*(?:13번\s*)?$", s[:m.start()])
            if n in 행들 and 짝 and 짝.group(1) in 행들 and len(행들) > 1:
                if not all(_행조각맞음(s[m.end():b], r, t) for r in (n, 짝.group(1))):
                    continue
            if n in 행들 and not (len(행들) > 1 and _행조각맞음(s[m.end():b], n, t)):
                continue
            s = s[:m.start()] + "□" * (b - m.start()) + s[b:]
    except (re.error, IndexError):
        pass
    return s


def _옮길값(앞, t, 행=None):
    """고침 38회. 앞 글에서 옮겨 받을 결정 값(분류 줄은 마지막 분류 이름 · 별칭, 숫자 줄은 마지막 값 수). 행이 있으면 그 행 말(「37 은 …」) 뒤의 첫 값. 없으면 None."""
    if 행 is not None:
        m = None
        for q in re.finditer(r"(?<![\d.,%%A-Za-z-])(?:13번\s*)?%s\s*(?:은|는|도|행은|행도|행)(?=\s)" % re.escape(행), 앞):
            m = q
        if not m:
            return None
        문끝 = re.search(r"[.;!?\n]", 앞[m.end():])
        앞 = 앞[m.end():m.end() + (문끝.start() if 문끝 else len(앞) - m.end())]
    낸 = []
    if t.get("갈래") == "분류" and not t.get("스위치"):
        덮 = 앞
        for k in sorted(_분류이름표34(), key=len, reverse=True):
            if not k:
                continue
            꼴k = r"\s*".join(re.escape(c) for c in k)
            for q in re.finditer(꼴k, 덮):
                낸.append((q.start(), q.group(0).strip()))
            덮 = re.sub(꼴k, lambda q: "\0" * len(q.group(0)), 덮)
    elif t.get("갈래") in ("숫자", "구조"):
        for q in re.finditer(r"(?<![\d.,A-Za-z-])-?\d[\d,]*(?:\.\d+)?\s*(?:%p|%|bp|일(?=이고|이며|이나|이다|으로|로|은|는|(?![가-힣]))|배(?![가-힣])|억|조|원)?", 앞):
            if re.search(r"(?:13번|[A-Z]-|주석)\s*$", 앞[:q.start()]) or re.match(r"\s*(?:은|는|도|행|번|과|와|을|를|의)(?=\s|$)", 앞[q.end():]):
                continue
            낸.append((q.start(), q.group(0).strip()))
    if not 낸:
        return None
    return (min(낸) if 행 is not None else max(낸))[1]


def _옮겨받기(s, t, 가):
    """고침 38회(판정 24회차 B24-2). 앞 조각의 결정을 뒤 행으로 옮겨 받는 말을 값으로 고쳐 적는다. 마침표 · 쌍반점으로 나뉘어도 앞 글을 본다.
    (가) 판단값 `가림.옮김지시꼴`: 「37 은 이자부부채고 35 도 그렇다 · 35 도 마찬가지 · 53 역시 · 이 행도 그렇다」 의 지시 말을 앞 글의 마지막 결정 값으로.
    (나) 판단값 `가림.옮김따름꼴`: 「35 도 37 과 동일 · 35 는 37 을 따라간다 · 35 는 37 과 같게 둔다」 를 「35 는 <37 의 결정>」 으로. 37 의 결정은 글의
    「37 은 …」 조각 값, 없으면 이 줄의 37 지금 값이다. 옮길 값을 못 찾으면 그대로 둔다."""
    if not t or t.get("스위치"):
        return s
    따름 = 가.get("옮김따름꼴")
    if isinstance(따름, str) and 따름:
        try:
            for m in reversed(list(re.finditer(따름, s))):
                a = re.sub(r"\s+", "", m.group("a"))
                v = _옮길값(s[:m.start()] + " " + s[m.end():], t, a)
                if v is None and t.get("갈래") == "분류":
                    v = next(("%s" % vv for n, vv, _w in (t.get("행") or []) if "%s" % n == a and vv), None)
                if v is not None:
                    s = s[:m.start()] + "%s 는 %s" % (m.group("b"), v) + s[m.end():]
        except (re.error, IndexError):
            pass
    지시 = 가.get("옮김지시꼴")
    if isinstance(지시, str) and 지시:
        try:
            for m in reversed(list(re.finditer(지시, s))):
                v = _옮길값(s[:m.start()], t)
                if v is not None:
                    s = s[:m.start("ana")] + v + s[m.end("ana"):]
        except (re.error, IndexError):
            pass
    return s


# ── 고침 39회(warn-39, 판정 25회차 C25-1 ~ C25-4 · 헛 까닭경보). 극성 곱. 판단값 `넘긴몫까닭경보.가림.극성`.
#    옮겨 받는 말 · 명제를 받는 동사 · 양보절을 목록으로 늘리지 않고, 말의 극성(긍정 1 · 부정 -1)을 곱해 이 행 결정을 「X 다」 · 「X 가 아니다」 로 정한다.
#    「X 다」 는 X 가 지금 값이면 가리고 아니면 「지금과 다른 값을 고르는 말」, 「X 가 아니다」 는 X 가 지금 값이면 「지금 값을 버리는 말」 아니면 가린다.

def _극성설정(가=None):
    """판단값 `가림.극성`. 없으면 빈 사전(극성 곱을 하지 않는다)."""
    가 = _가림설정() if 가 is None else 가
    v = 가.get("극성")
    return v if isinstance(v, dict) else {}


def _극꼴(극, 키):
    v = 극.get(키)
    try:
        return re.compile(v) if isinstance(v, str) and v else None
    except re.error:
        return None


def _극셈(꼴, 글):
    """꼴이 글에 나온 수(겹치지 않게). 꼴이 없으면 0."""
    return len(꼴.findall(글 or "")) if 꼴 is not None else 0


def _값자리들(글, t, 극=None):
    """글 안 결정 값 자리 [(시작, 끝, 보인 글)] 차례대로. 분류 줄(스위치 아님)은 분류 이름 · 별칭, 숫자 · 수 구조 · 못세움 줄은 수.
    행 번호(「13번 10」 · 「53 은」) · 근거 번호(「주석 7」) · 항목 번호(「A-79」) · 단위가 셈 말인 수(판단값 `극성.수아닌뒤꼴`)는 뺀다."""
    극 = _극성설정() if 극 is None else 극
    낸 = []
    갈 = (t or {}).get("갈래")
    지시 = _가림설정().get("지금지시꼴")
    try:
        if isinstance(지시, str) and 지시:
            낸 += [(q.start(), q.end(), q.group(0)) for q in re.finditer(지시, 글)]     # 값 없이 지금 값을 가리키는 말(「그대로 두자 · 지금 세율」)
    except re.error:
        pass
    if 갈 == "분류" and not t.get("스위치"):
        덮 = 글
        for k in sorted(_분류이름표34(), key=len, reverse=True):
            if not k:
                continue
            꼴k = r"\s*".join(re.escape(c) for c in k)
            for q in re.finditer(꼴k, 덮):
                낸.append((q.start(), q.end(), q.group(0)))
            덮 = re.sub(꼴k, lambda q: "\0" * len(q.group(0)), 덮)
    elif 갈 in ("숫자", "못세움") or (갈 == "구조" and isinstance(t.get("값"), (int, float)) and not isinstance(t.get("값"), bool)):
        뒤아닌 = _극꼴(극, "수아닌뒤꼴")
        for q in re.finditer(r"(?<![\d.,A-Za-z-])-?\d[\d,]*(?:\.\d+)?(?:\s*(?:%p|%|bp|일(?=[이으로은는과와을를도의]|(?![가-힣]))|배(?![가-힣])|억|조|원))?", 글):
            if re.search(r"(?:13번|[A-Z]-|주석|FY)\s*$", 글[:q.start()]):
                continue
            if 뒤아닌 is not None and 뒤아닌.match(글, q.end()):
                continue
            if re.fullmatch(r"\d{1,3}", q.group(0)) and re.match(r"\s*(?:은|는|도|행|번|과|와|을|를|의)(?=\s|$)", 글[q.end():]):
                continue                                # 「53 은」 은 행 번호다
            낸.append((q.start(), q.end(), q.group(0)))
    return sorted(낸)


def _행가정분류(n):
    """13번 행 n 의 지금 분류(가정 소비처 · 원천 기본 · 엔진 기본). 모르면 None."""
    분류어 = [w for w in 정렬설정()[1].get("스위치분류어") or [] if isinstance(w, str) and w]
    v = (_사유재료.get("소비처") or {}).get("%s" % n)
    적 = next((w for w in sorted(분류어, key=len, reverse=True) if isinstance(v, str) and v.startswith(w)), None)
    if 적:
        return 적
    기 = ((_사유재료.get("행기본") or {}).get("%s" % n) or {}).get("기본")
    return 기 or _엔진기본분류("%s" % n)


def _행지금들(t, 행=None):
    """이 줄 행의 지금 분류(붙임) 모음. 행을 주면 그 행(이 줄에 없으면 None), 없으면 모든 행이 같을 때만 그 값. 모르면 None."""
    별 = 결정대조설정().get("별칭") or {}
    안읽 = _사유재료.get("엔진안읽음") or set()
    분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    지 = {}
    for n, v, _w in (t or {}).get("행") or []:
        v2 = 분 if n in 안읽 else v
        if v2:
            지["%s" % n] = _붙임(별.get(v2, v2))
    if 행 is not None:
        return {지["%s" % 행]} if "%s" % 행 in 지 else None
    vs = set(지.values())
    return vs if len(vs) == 1 else None


def _값지금(보, t, x=None, 행=None, 문맥=""):
    """값 글 보가 이 줄(행을 주면 그 행)의 지금 값인가. 참 · 거짓, 모르면 None."""
    갈 = (t or {}).get("갈래")
    if 갈 == "분류" and not t.get("스위치"):
        든 = {_붙임(w) for w in _분류이름표34().get(_붙임(보)) or set()}
        지 = _행지금들(t, 행)
        if not 든 or not 지:
            return None
        return bool(든 & 지)
    경 = 까닭경보설정()
    if 갈 == "숫자":
        값 = [v for v in t.get("값") or [] if isinstance(v, (int, float)) and not isinstance(v, bool)]
    elif 갈 == "구조":
        값 = [t.get("값")] if isinstance(t.get("값"), (int, float)) and not isinstance(t.get("값"), bool) else []
    elif 갈 == "못세움" and x is not None:
        값 = [수 for _보, _g, 수 in _대상수들("%s" % (x.get("글") or ""), 경)]
    else:
        return None
    수들 = _대상수들(보, 경)
    if not 값 or not 수들:
        return None
    자 = _대상자리값(문맥 or 보, 값, t.get("자리말") or [], 경) if len(값) > 1 else []
    return any(_수맞음(g, 수, 자 or 값, 경, 보2) for 보2, g, 수 in 수들)


def _극가림(s, a, b):
    return s[:a] + "□" * (b - a) + s[b:]


def _극말(s, a, b, 길=40):
    return re.sub(r"\s+", " ", s[a:b].replace("□", "")).strip()[:길]


def _극행(앞, t):
    """명제 · 옮김 글의 주어 행. (행 번호 또는 None, 다른 행인가). 이 줄에 없는 행이 주어면 다른 행이다."""
    행들 = _줄행들(t)
    m = None
    for q in re.finditer(r"(?<![\d.,%A-Za-z-])(?:13번\s*)?(\d{1,3})\s*(?:행)?\s*(?:이|가|은|는|을|를|도)(?=\s)", 앞):
        m = q
    if not m or not 행들:
        return None, False
    return (m.group(1), False) if m.group(1) in 행들 else (None, True)


def _명제극성(앞, 극, 값없음=False):
    """명제 글(값 뒤부터 잇는 말 앞까지)의 극성. 부정 말(판단값 `극성.명제부정말`)마다 뒤집고, 바꿈 말(`극성.바꿈말`)은 값 뒤 조사가
    「(으)로」 가 아닐 때만 뒤집는다(「X 를 바꾸자」 는 X 를 버리는 말, 「X 로 바꾸자」 는 X 를 고르는 말). 값없음이면 바꿈 말 바로 앞이
    「(으)로」 인지로 본다(「법령 세율로 바꾸지 않는다는」)."""
    n = _극셈(_극꼴(극, "명제부정말"), 앞)
    꼴 = _극꼴(극, "바꿈말")
    if 값없음:
        n += sum(1 for q in (꼴.finditer(앞 or "") if 꼴 is not None else []) if not re.search(r"(?:으로|로)\s*$", (앞 or "")[:q.start()]))
    elif not re.match(r"\s*(으로|로)(?![가-힣])", 앞 or ""):
        n += _극셈(꼴, 앞)
    return -1 if n % 2 else 1


def _동사극성(v, 극):
    """받음 동사 글의 극성. 버림 동사(판단값 `극성.버림동사`)면 -1 에서 시작하고 부정 말(`극성.동사부정말` · `극성.바적없음꼴`)마다 뒤집는다(「기각하지 않았다」 는 1)."""
    # 고침 40회(판정 26회차 헛 까닭경보). 「받은 바 없다 · 받아들인 적이 없다 · 기각한 바 없다」 의 바 · 적 (이/가) 없다(판단값 `극성.바적없음꼴`)는
    # 부정 표지 하나로 세고, 버림 동사(없) 판별에서는 뺀다
    바적 = _극꼴(극, "바적없음꼴")
    n0 = _극셈(바적, v)
    v = 바적.sub(" ", v or "") if (바적 is not None and n0) else v
    p = -1 if (_극꼴(극, "버림동사") and _극꼴(극, "버림동사").search(v or "")) else 1
    return -p if (_극셈(_극꼴(극, "동사부정말"), v) + n0) % 2 else p


def _명제값판정(s, a, b, X, 극성, t, x, 행, 버림, 다시쓸=True):
    """X(값 자리 (i, j, 글))에 극성을 매겨 s[a:b] 를 가리거나 경보 재료를 적는다. 모르면(다시쓸) 「X 로 둔다」 로 고쳐 적는다."""
    i, j, 보 = X
    지시 = _가림설정().get("지금지시꼴")
    try:
        q = re.compile(지시).match(s, i) if isinstance(지시, str) and 지시 else None
    except re.error:
        q = None
    지금 = True if (q and q.end() == j) else _값지금(보, t, x, 행, s[max(0, i - 30):j])     # 지금 지시 말(판단값 `가림.지금지시꼴`)은 지금 값
    말 = _극말(s, i, b)
    if 극성 < 0:
        if 지금:
            버림.append("지금 값을 버리는 말 「%s」" % 말)
        return _극가림(s, a, b)
    if 지금 is False:
        _문a, 문b = _문장자리(s, b - 1, b)
        if not any(_값지금(w, t, x, 행, s[문b + p:문b + q]) for p, q, w in _값자리들(s[문b:], t)):
            버림.append("지금과 다른 값을 고르는 말 「%s」" % 말)     # 뒤 문장이 지금 값을 적으면 그 문장이 결정이다(「50일을 버리자는 안은 받지 않았다. 46일」)
        return _극가림(s, a, b)
    if 지금:
        return _극가림(s, a, b)
    if 다시쓸:
        새 = "%s%s 둔다" % (보, _조사(보, "으로", "로"))
        return s[:i] + 새 + " " * max(0, (b - i) - len(새)) + s[b:]
    return s


def _주어조사맞춤(s, i, t):
    """값 자리 i 바로 앞 이 줄 행 주어의 「가 · 이 · 을 · 를」 을 「는」 으로 적는다(「35 가 운전자본이 …」 를 가린 뒤 「35 는 □」)."""
    m = re.search(r"(?<![\d.,%A-Za-z-])((?:13번\s*)?(\d{1,3}))\s*(?:행)?\s*(이|가|을|를)\s+$", s[:i])
    if m and m.group(2) in _줄행들(t):
        k = m.start(3)
        return s[:k] + "는" + s[k + 1:]
    return s


def _양보가림(s, t, 극, x=None, 버림=None):
    """C25-3. 「X 가 맞다는 의견도 있었으나 Y · X 안이 나왔으나 결론은 Y · X 안은 기각하지 않았으나 최종은 Y」 의 앞 절은 의견 소개다.
    뒤 절에 값이나 결정 머리(판단값 `극성.양보뒤결정꼴`)가 있으면 앞 절을 첫 값부터 잇는 말까지 가린다(뒤 절이 결정).
    고침 40회(판정 26회차 D26-2 · 헛 까닭경보). 뒤 절이 견줄 행을 든 옮겨 받기(「35 는 37 과 달리 둔다」, `극성.양보뒤옮김꼴`)여도 앞 절을 가린다
    (옮겨 받기 판별이 뒤 절을 본다). 뒤 절이 지시어 서술이면 `_양보지시` 가 극성을 곱한다."""
    끝꼴, 명, 뒤결 = _극꼴(극, "양보끝꼴"), _극꼴(극, "양보명사"), _극꼴(극, "양보뒤결정꼴")
    뒤옮 = _극꼴(극, "양보뒤옮김꼴")
    if 끝꼴 is None or 명 is None:
        return s
    for m in reversed(list(끝꼴.finditer(s))):
        a, e = _문장자리(s, m.start(), m.end())
        절 = s[a:m.end()]
        if not 명.search(절):
            continue
        뒤 = s[m.end():e]
        if 버림 is not None:
            s2 = _양보지시(s, t, 극, x, 버림, a, m.start(), m.end(), e)
            if s2 != s:
                s = s2
                continue                                # 지시어 서술이 먼저다(「그대로 두지 않는다」 의 두 를 값으로 읽지 않는다)
        if not (_값자리들(뒤, t, 극) or (뒤결 is not None and 뒤결.search(뒤)) or (뒤옮 is not None and 뒤옮.search(뒤))):
            continue
        값 = _값자리들(절, t, 극)
        i = a + 값[0][0] if 값 else a
        s = _주어조사맞춤(s, i, t)
        s = _극가림(s, i, m.end())
    return s


def _양보지시(s, t, 극, x, 버림, a, k, b, e):
    """고침 40회(판정 26회차 D26-2 · 헛 까닭경보). 양보절(s[a:k], 으나 끝 b) 뒤 절(s[b:e])이 지시어 서술일 때 극성을 곱한다.
    (1) 지금 값 지시(판단값 `극성.양보지금꼴`, 「그대로 간다 · 그대로 두지 않는다」): 서술의 부정 표지(`견줌세기표지`)가 짝수면 지금 값을 두는 말이라
    양보절과 함께 가리고, 홀수면 지금 값을 버리는 말이다. (2) 명제 지시(`극성.양보명제지시꼴`, 「그렇게 하지 않는다 · 그렇게 보지 않는다」):
    서술 극성 × 양보절 명제 극성(`_명제극성`)으로 양보절 값 X 를 고른 말인지 버린 말인지 정한다(「46일이 맞다는 의견도 있었으나 그렇게 하지 않는다」 는 46일을 버림)."""
    잘 = _극꼴(극, "견줌세기끝꼴")
    w = 잘.search(s, b, e) if 잘 is not None else None
    e = w.start() if (w and w.start() > b) else e           # 지시 서술은 그 절까지만 본다(「그렇게 두지 않고 52일로 둔다」 의 뒤 절은 종전 판별 몫)
    뒤 = s[b:e]
    표 = _극꼴(극, "견줌세기표지")
    지금꼴, 명지 = _극꼴(극, "양보지금꼴"), _극꼴(극, "양보명제지시꼴")
    q = 지금꼴.match(뒤) if 지금꼴 is not None else None
    if q:
        n = _극셈(표, 뒤[q.end():])
        if n % 2:
            버림.append("지금 값을 두지 않는 말 「%s」" % _극말(s, b, e))
        return _극가림(s, a, e)
    q = 명지.match(뒤) if 명지 is not None else None
    if not q:
        return s
    값 = _값자리들(s[a:k], t, 극)
    if not 값:
        return s
    i, j, 보 = 값[-1]
    행, 남 = _극행(s[a:a + i], t)
    if 남:
        return s
    서 = -1 if _극셈(표, 뒤[q.end():]) % 2 else 1
    극성 = 서 * _명제극성(s[a + j:k], 극)
    return _명제값판정(s, a + i, e, (a + i, a + j, 보), 극성, t, x, 행, 버림, 다시쓸=False)


def _명제받음(s, t, x, 극, 버림):
    """C25-2 · 헛 까닭경보. 「X 가 맞지 않다는 의견은 받지 않았다 · X 를 바꾸자는 안을 채택했다 · X 가 옳다는 안은 기각하지 않았다 ·
    X 로 확정했다는 말은 틀렸다 · X 라고 볼 근거는 없다」 의 극성(명제 극성 × 받음 동사 극성)으로 X 를 고른 말인지 버린 말인지 정한다.
    명제에 값이 없으면 버린 명제만 가린다(「A-79 와 같게 둔다는 안은 받지 않았다」). 이 줄에 없는 행이 주어면 건드리지 않는다."""
    for 키 in ("받음꼴", "근거없음꼴"):
        꼴 = _극꼴(극, 키)
        if 꼴 is None:
            continue
        for m in reversed(list(꼴.finditer(s))):
            a, _e = _문장자리(s, m.start(), m.end())
            앞 = s[a:m.start("n")]
            if "□" in s[m.start():m.end()]:
                continue
            값 = _값자리들(앞, t, 극)
            동 = _동사극성(m.group("v"), 극)
            if not 값:
                쉼 = [q.end() for q in re.finditer(r",\s*", 앞)]
                a2 = a + (쉼[-1] if 쉼 else 0)
                if 키 == "받음꼴" and 동 * _명제극성(s[a2:m.start("n")], 극, 값없음=True) < 0:
                    s = _극가림(s, a2, m.end())         # 값 없는 명제를 버린 말(「A-79 와 같게 둔다는 안은 받지 않았다」). 고른 말은 종전 판별 몫
                continue
            i, j, 보 = 값[-1]
            행, 남 = _극행(앞[:i], t)
            if 남:
                continue
            극성 = 동 * _명제극성(앞[j:], 극)
            s = _명제값판정(s, a + i, m.end(), (a + i, a + j, 보), 극성, t, x, 행, 버림)
    return s


def _앞결정(글, t, 극, 행=None, 자리=False):
    """앞 글에서 옮겨 받을 결정 (값 글, 극성). 행을 주면 그 행 말(「43 은 · 13번 43 이」) 뒤 첫 값, 없으면 글의 마지막 값.
    값 뒤 말이 판단값 `극성.앞결정부정꼴`(아니다 · 에서 뺀다 · 로 두지 않는다)이면 극성 -1. 없으면 None."""
    if 행 is not None:
        m = None
        for q in re.finditer(r"(?<![\d.,%%A-Za-z-])(?:13번\s*)?%s\s*(?:은|는|도|행은|행도|행|이|가)(?=\s)" % re.escape(행), 글):
            m = q
        if not m:
            return None
        끝 = re.search(r"[.;!?\n]|,(?=\s)", 글[m.end():])
        b = m.end() + (끝.start() if 끝 else len(글) - m.end())
        값 = [(m.end() + i, m.end() + j, w) for i, j, w in _값자리들(글[m.end():b], t, 극)][:1]
    else:
        값 = _값자리들(글, t, 극)[-1:]
    if not 값:
        return None
    _i, j, 보 = 값[0]
    끝 = re.search(r"[.;!?\n,]", 글[j:])
    뒤 = 글[j:j + (끝.start() if 끝 else len(글) - j)]
    부 = _극꼴(극, "앞결정부정꼴")
    # 고침 40회(판정 26회차 헛 까닭경보). 값 뒤가 모름 · 검토 중이면(「43 이 운전자본인지는 모른다」, 판단값 `극성.앞결정모름꼴`) 결정이 없다.
    # 값 뒤 같은 절의 뒤집는 말(`극성.앞결정뒤집음`, 「운전자본이 아니라는 안은 기각했고」 의 기각)을 세어 극성을 한 번 더 뒤집는다
    모름 = _극꼴(극, "앞결정모름꼴")
    if 모름 is not None and 모름.search(뒤):
        return None
    h = 부.match(뒤) if 부 is not None else None
    극성 = -1 if h else 1
    잘 = _극꼴(극, "견줌세기끝꼴")
    나머 = 뒤[h.end() if h else 0:]
    e = 잘.search(나머) if 잘 is not None else None
    if _극셈(_극꼴(극, "앞결정뒤집음"), 나머[:e.start() if e else len(나머)]) % 2:
        극성 = -극성
    return (보, 극성, (값[0][0], j)) if 자리 else (보, 극성)


def _옮김극성(s, t, x, 극, 버림):
    """C25-1. 「53 은 그렇지 않다 · 35 는 43 과 다르게 둔다 · 이 행은 43 을 따르지 않는다 · 43 도 그렇지 않다 · 14 는 운전자본이 아니다. 43 도 마찬가지다」.
    옮겨 받는 말(판단값 `극성.옮김맞음말` · `옮김반대말`)의 극성과 앞 조각 결정의 극성(`_앞결정`)을 곱해 이 행 결정을 정한다. 「도」 뒤 부정
    (「43 도 그렇지 않다」)은 앞 값이 아니라는 말이다. 반대 말 뒤 같은 절에 값이 있으면(「13번 10 의 46일과 다르게 50일」) 견줌 말만 가린다.
    둘 다 긍정인 옮김(「35 도 그렇다」)은 종전 `_옮겨받기` 몫이다. 견줄 행의 값을 글에서 못 읽고 가정에서도 못 읽으면 그 행 값을 글에 적으라는 주의를 남긴다.
    고침 40회(판정 26회차 D26-1 · 헛 까닭경보). 주어 없는 견줌(「환불부채, 13번 14 와 다르게 둔다」)은 이 행 말이다. 견줄 행이 주어 앞에 오는 꼴
    (「43 과 53 은 같지 않다」)도 읽는다. 여러 행 줄의 「이 행」 은 글에 하나만 나온 이 줄 행이다. 앞 조각에 다른 결정이 둘이면 옮겨 받는 말은 주의다.
    가정에서 읽은 견줄 행 값이 이미 지금 값과 다르면 반대 말은 조용하다. 앞 조각에 결정이 없으면(검토 중 · 모른다) 「그와 다르다」 는 결정으로 읽지 않는다.
    숫자 줄의 견줄 항목(「A-79 와 같다」)은 값을 글에서 못 읽으면 주의, 두 값 견줌(「1000 은 1500 과 같다」)은 지금 값과 다른 값을 같다고 하면 주의다."""
    주꼴, 맞, 반 = _극꼴(극, "옮김주어꼴"), _극꼴(극, "옮김맞음말"), _극꼴(극, "옮김반대말")
    if 주꼴 is None or 맞 is None or 반 is None:
        return s
    갈 = (t or {}).get("갈래")
    행들 = _줄행들(t)
    무주 = _극꼴(극, "무주어견줌꼴")
    if 무주 is not None and 갈 == "분류":
        for m in reversed(list(무주.finditer(s))):
            a0 = max([0] + [q.end() for q in re.finditer(r"[.;!?\n]|,(?=\s)", s[:m.start()])])
            if not 주꼴.search(s[a0:m.start()]):
                s = s[:m.start()] + "이 행은 " + s[m.start():]
    한행 = None
    if 갈 == "분류" and len(행들) > 1:
        나온 = list(dict.fromkeys(q.group(1) for q in re.finditer(r"(?<![\d.,%A-Za-z-])(\d{1,3})(?![\d.,%])", s) if q.group(1) in 행들))
        한행 = 나온[0] if len(나온) == 1 else None
    줄글 = "%s" % ((x or {}).get("글") or "")
    for m in reversed(list(주꼴.finditer(s))):
        b글 = re.sub(r"\s+", " ", m.group("b"))
        이행 = bool(re.match(r"이\s*(?:행|줄|칸)", b글))
        항목 = re.fullmatch(r"[A-Z]-\d{1,3}", b글)
        if 항목:
            if 갈 not in ("숫자", "구조", "못세움") or not re.search(r"(?<![A-Za-z\d-])%s(?!\d)" % re.escape(b글), 줄글):
                continue                                # 이 줄 항목이 아닌 항목 주어(「A-79 는」)는 다른 항목 말이다
            이행 = True
        n = None if 이행 else re.search(r"(\d{1,3})(?:\s*행)?$", b글).group(1)
        if n is not None and (갈 != "분류" or (행들 and n not in 행들) or not 행들):
            continue                                    # 이 줄에 없는 행(숫자 줄의 「13번 10 은」)이 주어면 다른 행 말이다
        if n is None and 한행:
            n = 한행
        끝 = re.search(r"[.;!?\n]|,(?=\s)", s[m.end():])
        ce = m.end() + (끝.start() if 끝 else len(s) - m.end())
        꼬 = s[m.end():ce]
        r = re.match(r"\s*(?:(?:13번\s*)?(?P<r>\d{1,3})\s*(?:행)?\s*(?:의\s*(?P<rv>[^\s.,;]+?)\s*)?|(?P<g>그)\s*|(?P<ra>[A-Z]-\d{1,3})\s*)(?:과|와|을|를)\s+", 꼬)
        rb = None if r else re.search(r"(?<![\d.,%A-Za-z-])(?:13번\s*)?(?P<r>\d{1,3})\s*(?:행)?\s*(?:과|와)\s*$", s[:m.start()])
        if rb and 갈 != "분류":
            rb = None
        rn = (r.group("r") if r else None) or (rb.group("r") if rb else None)
        k = r.end() if r else 0
        p = re.match(r"\s*(?:(?![\d])[^\s.,;]+\s+){0,2}?", 꼬[k:])
        위 = k + (p.end() if p else 0)
        w반, w맞 = 반.match(꼬, 위), 맞.match(꼬, 위)
        if not (w반 or w맞):
            continue
        w = w반 or w맞
        종 = "반대" if w반 else "맞음"
        if 종 == "반대" and m.group("p") == "도" and not (r or rb):
            종 = "도부정"
        말끝 = m.end() + w.end()
        시작 = rb.start() if rb else m.start()
        if 종 == "반대" and _값자리들(꼬[w.end():], t, 극):
            s = _극가림(s, m.end() + (r.start() if r else w.start()), 말끝)     # 「… 과 다르게 50일」 은 뒤 값이 결정이다
            continue
        앞글 = s[:시작] + " " + s[ce:]
        출처 = "글"
        뒤값 = bool(_값자리들(s[ce:], t, 극))                # 다음 문장에 이 행 값을 적었는가(「… 따르지 않는다. 비영업자산」)
        if r and r.group("ra"):
            if not 뒤값:
                버림.append("견줄 항목 값을 글에서 못 읽은 견줌 말 「%s」" % _극말(s, 시작, 말끝))
            s = _극가림(s, 시작, ce)
            continue
        if r and r.group("rv"):
            앞 = _앞결정(r.group("rv"), t, 극) or None
        elif rn:
            앞 = _앞결정(앞글, t, 극, rn)
            if 앞 is None and 갈 == "분류":
                rv = next((v for nn, v, _w in t.get("행") or [] if "%s" % nn == rn and v), None)
                출처 = "줄" if rv else "가정"
                rv = rv or _행가정분류(rn)
                앞 = (rv, 1) if rv else None
        else:
            앞 = _앞결정(s[:시작], t, 극)
        앞자리 = None                                    # 고침 40회. 글에서 읽은 앞 값 자리(s 안 위치). 결정이 맞아 가릴 때 그 값도 다른 행 말로 가린다
        if 앞 is not None and 출처 == "글" and not (r and r.group("rv")):
            q3 = _앞결정(앞글 if rn else s[:시작], t, 극, rn, 자리=True)
            if q3:
                i3, j3 = q3[2]
                앞자리 = (i3, j3) if (not rn or j3 <= 시작) else (i3 - 시작 - 1 + ce, j3 - 시작 - 1 + ce)
        if 앞 is None:
            if 종 == "반대" and (r or rb):
                if not 뒤값 and rn:
                    버림.append("견줄 행 값을 글에서 못 읽은 반대 말 「%s」" % _극말(s, 시작, 말끝))
                s = _극가림(s, 시작, ce)                   # 「그와 다르다」 의 앞 조각에 결정이 없으면(검토 중 · 모른다) 결정으로 읽지 않는다
            continue
        X, 앞극 = 앞
        결 = 앞극 if 종 == "맞음" else (-1 if 종 == "도부정" else -앞극)
        if 종 == "맞음" and 앞극 > 0 and not (r or rb):
            if _앞결정둘(s[:시작], t, 극, x):
                버림.append("앞 조각에 결정이 둘인 옮겨 받는 말 「%s」" % _극말(s, 시작, 말끝))
                s = _극가림(s, 시작, ce)
            continue                                    # 견줄 행 없이 둘 다 긍정(「35 도 그렇다」)은 `_옮겨받기` 가 값으로 적는다
        지금 = _값지금(X, t, x, n)
        말 = _극말(s, 시작, 말끝)
        if 결 < 0:
            if 지금:
                버림.append("지금 값을 버리는 말 「%s」(앞 값 %s)" % (말, X))
            elif 지금 is None and 출처 == "가정" and not 뒤값:
                버림.append("견줄 행 값을 글에 적지 않은 반대 말 「%s」(가정 13번 %s %s)" % (말, rn, X))
            elif 지금 is False and 앞자리 and 앞자리[1] <= 시작:
                s = _극가림(s, *앞자리)                   # 「13번 196 은 24.2% 다. 이 행은 그를 따르지 않는다」 의 24.2% 는 다른 행 값이다
            s = _극가림(s, 시작, ce)
        elif 지금 is False:
            버림.append("지금과 다른 값을 고르는 말 「%s」(앞 값 %s)" % (말, X))
            s = _극가림(s, 시작, ce)
        elif 지금:
            s = _극가림(s, 시작, ce)
        else:
            새 = "%s 는 %s" % (b글, X)
            if re.match(r"다(?![가-힣])", s[말끝:]):        # 고침 47회(판정 33회차 헛 까닭경보). 「같은 분류다」 의 「다」 만 남으면 「X 이다」 로 잇는다(「운전자본다」 를 「운전자 본다」 로 읽지 않게)
                새 += " 이"
            s = s[:m.start()] + 새 + s[말끝:]
    if 갈 in ("숫자", "구조", "못세움"):
        s = _값견줌(s, t, x, 극, 버림, 맞, 반)
    return s


def _앞결정둘(글, t, 극, x=None):
    """고침 40회(판정 26회차 D26-1). 옮겨 받는 말의 앞 조각(같은 문장 앞 글, 주어뿐이면 바로 앞 문장)에 부정되지 않은 결정 값이 둘 이상이고 서로 다르면 참
    (「43 은 이자부부채이고 42 는 운전자본이다. 53 도 그렇다」)."""
    a, _b = _문장자리(글, max(0, len(글) - 1), len(글))
    앞 = 글[a:]
    if not _값자리들(앞, t, 극) and a > 0:
        앞 = 글[_문장자리(글, a - 1, a - 1)[0]:a]
    부 = _극꼴(극, "앞결정부정꼴")
    별 = 결정대조설정().get("별칭") or {}
    값 = set()
    for i, j, w in _값자리들(앞, t, 극):
        if 부 is not None and 부.match(앞, j):
            continue
        값.add(_붙임(별.get(w.strip(), w.strip())))
    return len(값) > 1


def _값견줌(s, t, x, 극, 버림, 맞, 반):
    """고침 40회(판정 26회차 D26-1). 숫자 줄의 「X 는 Y 와 같다 · 다르다」(두 값 견줌). 같다면서 한쪽만 지금 값이면 주의, 둘 다 지금 값이 아니면
    다른 값을 고르는 말이다. 다르다면서 한쪽이 지금 값이면 가린다."""
    자리 = _값자리들(s, t, 극)
    for (i1, j1, w1), (i2, j2, w2) in reversed(list(zip(자리, 자리[1:]))):
        if not re.fullmatch(r"\s*(?:은|는|이|가|도)\s+", s[j1:i2]):
            continue
        q = re.match(r"\s*(?:과|와)\s+", s[j2:])
        if not q:
            continue
        k = j2 + q.end()
        w반, w맞 = 반.match(s, k), 맞.match(s, k)
        if not (w반 or w맞):
            continue
        e = (w반 or w맞).end()
        a1, a2 = _값지금(w1, t, x), _값지금(w2, t, x)
        말 = _극말(s, i1, e)
        if w맞:
            if a1 and a2:
                s = _극가림(s, j1, e)
            elif (a1 is True and a2 is False) or (a1 is False and a2 is True):
                버림.append("지금 값과 다른 값을 같다고 하는 말 「%s」" % 말)
                s = _극가림(s, i1, e)
            elif a1 is False and a2 is False:
                버림.append("지금과 다른 값을 고르는 말 「%s」" % 말)
                s = _극가림(s, i1, e)
        elif a1 is True and a2 is False:
            s = _극가림(s, j1, e)                        # 「1000 은 1500 과 다르게 둔다」 는 지금 값 1000 이 결정으로 남는다
        elif a1 is False and a2 is True:
            s = _극가림(s, i1, i2)
            s = _극가림(s, j2, e)
    return s


def _부정세기바꿈(s, 극, t=None):
    """고침 40회(판정 26회차 D26-1). 견줌 · 따름 서술의 부정 표지를 세어 극성을 한 번에 정하고 긍정 · 부정 바른 꼴로 고쳐 적는다.
    견줌 말(판단값 `극성.견줌세기꼴` 의 이름 묶음 w: 「37 과 다르 · 그와 같 · 43 을 따르 · 이 행도 다르」) 뒤 같은 절(`견줌세기끝꼴` 까지)의 부정 표지
    (`견줌세기표지`: 않 · 아니 · 없 · 못 · 어렵)를 세고, 다름 말(`견줌세기음말`: 다르 · 달리 · 차이)이면 한 번 더 뒤집는다. 짝수면 같음 쪽이다
    (「다르지 않다 · 다를 바 없다 · 차이가 없다 · 다르다고 볼 수 없다 · 같지 않다고 볼 수 없다 · 같지 않은 것이 아니다 · 다르게 둘 까닭이 없다 ·
    따르지 않는 것이 아니다」). 바꿔 적는 말은 `견줌세기바꿈` [[줄기꼴, 같음 꼴, 다름 꼴]]. 같음 말 뒤 바로 「지 않」 하나뿐이면(「같지 않다 · 그렇지 않다」)
    종전 꼴 그대로 둔다. 견줌 말과 부정 표지 사이에 값이 있으면(「29 와 달리 비영업자산이 아니다」) 그 부정은 값의 말이라 세지 않는다.
    「X 가 아닌 것이 아니다」 도 같은 셈으로 「X 이다」 로 적는다(`아님겹꼴`)."""
    꼴, 끝, 표, 음 = _극꼴(극, "견줌세기꼴"), _극꼴(극, "견줌세기끝꼴"), _극꼴(극, "견줌세기표지"), _극꼴(극, "견줌세기음말")
    바꿈 = [w for w in 극.get("견줌세기바꿈") or [] if isinstance(w, list) and len(w) == 3 and all(isinstance(q, str) and q for q in w)]
    if 꼴 is None or 표 is None or 음 is None or not 바꿈:
        return s
    for m in reversed(list(꼴.finditer(s))):
        w = next((g for g in ("w1", "w2", "w3") if m.groupdict().get(g)), None)
        if w is None:
            continue
        a, b = m.start(w), m.end(w)
        e = 끝.search(s, b) if 끝 is not None else None
        창끝 = e.start() if e else len(s)
        부들 = list(표.finditer(s, b, 창끝))
        if not 부들 or (t and _값자리들(s[b:부들[0].start()], t, 극)):
            continue
        n = len(부들)
        밑 = -1 if 음.fullmatch(s[a:b]) else 1
        if 밑 > 0 and n == 1 and re.match(r"\s*지\s*(?:않|아니)", s[b:창끝]):
            continue                                    # 「같지 않다 · 그렇지 않다 · 따르지 않는다」 는 종전 꼴이 읽는다
        극성 = 밑 * (-1 if n % 2 else 1)
        줄 = next((q for q in 바꿈 if re.fullmatch(q[0], s[a:b])), None)
        if 줄 is None:
            continue
        새 = 줄[1] if 극성 > 0 else 줄[2]
        q = re.match(r"\S*", s[부들[-1].end():창끝])
        c = 부들[-1].end() + (q.end() if q else 0)
        s = s[:a] + 새 + s[c:]
    겹 = _극꼴(극, "아님겹꼴")
    if 겹 is not None:
        for m in reversed(list(겹.finditer(s))):
            e = 끝.search(s, m.end()) if 끝 is not None else None
            n = 2 + len(list(표.finditer(s, m.end(), e.start() if e else len(s))))
            s = s[:m.start()] + (" 이다" if n % 2 == 0 else " 이 아니다") + s[m.end():]
    return s


def _극성곱(s, t, 가, x=None):
    """고침 39회. 까닭경보 판별 앞에 극성을 곱해 글을 고쳐 적는다. (고친 글, 경보 재료 목록).
    차례: 부정 아닌 말 가림(「변함없다」) · 결정 뒤 괄호 항목 이름 걷기 · 괄호 붙은 계정 이름 주어를 행 번호로 · 끝난 미루기 절 · 양보절 · 명제 받음 · 대조 가림 · 옮김 극성."""
    극 = _극성설정(가)
    버림 = []
    if not 극 or not t or t.get("스위치"):
        return s, 버림
    try:
        꼴 = _극꼴(극, "부정아닌말")
        if 꼴 is not None:
            s = 꼴.sub(lambda q: "□" * len(q.group(0)), s)
        s = _부정세기바꿈(s, 극, t)                        # 고침 40회(판정 26회차 D26-1). 「다르지 않다 · 다를 바 없다」 는 같음 쪽으로 적는다
        꼴 = _극꼴(극, "참고말꼴")
        if 꼴 is not None:                               # 고침 40회(판정 26회차 헛 까닭경보). 「회신은 참고로만 본다」 는 값 없는 문장이면 결정 말이 아니다
            for m in reversed(list(꼴.finditer(s))):
                a, e = _문장자리(s, m.start(), m.end())
                if not _값자리들(s[a:e], t, 극):
                    s = _극가림(s, m.start(), m.end())
        꼴 = _극꼴(극, "결정뒤괄호꼴")
        if 꼴 is not None:
            s = 꼴.sub(lambda q: " " * len(q.group(0)), s)    # 「확정치는 1500 이다(무형자산 취득)」 의 괄호는 결정 대상 이름이다
        꼴 = _극꼴(극, "괄호주어꼴")
        if 꼴 is not None and _줄행들(t):
            이름 = _사유재료.get("행") or {}
            for m in reversed(list(꼴.finditer(s))):
                q = m.group("q").strip()
                r = q if re.fullmatch(r"\d{1,3}", q) else next((n for n, ws in 이름.items()
                                                               if _붙임(m.group("nm") + "(" + q + ")") in {_붙임(w) for w in ws or []}), None)
                if r:
                    s = s[:m.start()] + "13번 %s %s" % (r, "도" if m.group("j") == "도" else "는") + s[m.end():]
        꼴 = _극꼴(극, "지난미루기꼴")
        if 꼴 is not None:
            for m in reversed(list(꼴.finditer(s))):
                s = _극가림(s, _문장자리(s, m.start(), m.end())[0], m.end())     # C25-6. 「회신 전까지만 두기로 했고 이번에 확정」 의 앞 절은 끝난 일이다
        s = _양보가림(s, t, 극, x, 버림)
        s = _명제받음(s, t, x, 극, 버림)
        꼴 = _극꼴(극, "대조가림꼴")
        if 꼴 is not None:
            for m in reversed(list(꼴.finditer(s))):
                끝 = re.search(r"[.;!?\n]|,(?=\s)", s[m.end():])
                if _값자리들(s[m.end():m.end() + (끝.start() if 끝 else len(s) - m.end())], t, 극):
                    s = _극가림(s, m.start(), m.end())   # 「13번 43 이 운전자본인 것과 달리 비영업자산」 은 뒤 값이 결정이다
        s = _옮김극성(s, t, x, 극, 버림)
    except (re.error, IndexError, KeyError, AttributeError, TypeError):
        pass
    return s, 버림


def _꼴맞음(꼴, s, i):
    """판단값 꼴(글)이 s 의 i 자리에서 맞으면 그 맞춤, 아니면 None."""
    if not (isinstance(꼴, str) and 꼴):
        return None
    try:
        return re.compile(꼴).match(s, i)
    except re.error:
        return None


def _명제부정(조각, 가, 단언=False):
    """고침 38회(판정 24회차 B24-1). 「X 를 버리자는 안은 기각」 의 조각(X 뒤부터 기각 말까지)에서 「…자는 · …다는 · …라는」 앞 서술이
    X 를 버리거나 부정하는 말(판단값 `가림.명제부정꼴`)이면 참. 서술이 없거나(「X 안은 기각」) X 를 긍정하면(「X 가 맞다는 · X 로 두자는」) 거짓.
    단언이 참이면 제안(「…자는」)이 아닌 단언(「…다는 · …라는」, 「X 가 아니라는 · X 가 틀렸다는」)일 때만 참이다."""
    꼴 = 가.get("명제부정꼴")
    if not (isinstance(꼴, str) and 꼴):
        return False
    m = re.match(r"(.*?)(자는|다는|라는|이란|란)(?=\s)", 조각 or "")
    if not m or (단언 and m.group(2) == "자는"):
        return False
    try:
        return bool(re.search(꼴, m.group(1)))
    except re.error:
        return False


def _이중부정바꿈(s, 가=None):
    """고침 37회(판정 23회차 이중부정 비켜감). 판단값 `가림.이중부정바꿈` [{꼴, 바꿈}]. 꼴의 이름 묶음 j(조사) · v(동사 줄기)를 「j v-ㄴ다」 로 고쳐 적는다
    (「50일로 바꾸지 않는다는 안은 기각」 을 「50일로 바꾼다」, 「24.2% 를 버리지 않는다」 를 「24.2% 를 둔다」). 긍정으로 읽은 뒤 종전 판별이 대상을 견준다."""
    가 = _가림설정() if 가 is None else 가

    def 끝(v):
        v = (v or "").strip()
        for 줄, 붙 in (("하", "한다"), ("기", "긴다"), ("꾸", "꾼다"), ("두", "둔다"), ("쓰", "쓴다"), ("리", "린다"), ("추", "춘다"), ("이", "인다")):
            if v.endswith(줄):
                return v[:-len(줄)] + 붙
        return "둔다"
    for e in 가.get("이중부정바꿈") or []:
        if not (isinstance(e, dict) and isinstance(e.get("꼴"), str) and e["꼴"]):
            continue
        try:
            s = re.sub(e["꼴"], lambda m: "%s %s" % (m.groupdict().get("j") or "", e.get("바꿈") or 끝(m.groupdict().get("v"))), s)
        except (re.error, IndexError):
            continue
    return s


def _행조각맞음(조각, n, t):
    """고침 36회. 여러 행 분류 줄에서 「37 은 …」 조각이 그 행의 지금 분류와 맞거나(분류 이름이 모두 그 행 값) 분류 말이 없으면(「37 은 무관」) 참.
    부정 말(않 · 아니 · 없)이 있으면 거짓(「37 은 이자부부채로 옮기지 않는다」 는 견줄 몫)."""
    if re.search(r"않|아니|아님|없", 조각 or ""):
        return False
    지 = None
    for k, v, _w in t.get("행") or []:
        if "%s" % k == n:
            지 = v
    if not 지:
        return False
    별 = 결정대조설정().get("별칭") or {}
    표 = _분류이름표34()
    붙 = _붙임(조각)
    든 = set()
    for k in sorted(표, key=len, reverse=True):
        if k and k in 붙:
            든 |= 표[k]
            붙 = 붙.replace(k, "□")
    return all(_붙임(별.get(w, w)) == _붙임(별.get(지, 지)) for w in 든)


def _가리킨행값(t):
    """`_기각가림` 이 적은 가리킨 행 (행, 지금 분류). 없으면 None."""
    n = (t or {}).get("가리킨행")
    if not n:
        return None
    안읽 = _사유재료.get("엔진안읽음") or set()
    분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    for k, v, _w in t.get("행") or []:
        if "%s" % k == n and v:
            return ("%s" % k, 분 if k in 안읽 else v)
    return None


def _문장자리(s, i, j):
    """s[i:j] 를 품은 문장(마침표 · 물음표 · 쌍반점 · 줄바꿈 사이)의 시작과 끝. 소수점(「8.90」)에서 끊지 않는다."""
    a = 0
    for m in re.finditer(r"(?<!\d)\.(?!\d)|\.(?=\s|$)|[!?;\n]", s[:i]):
        a = m.end()
    e = re.search(r"(?<!\d)\.(?!\d)|\.(?=\s|$)|[!?;\n]", s[j:])
    return a, (j + e.start()) if e else len(s)


def _미루기해소(s, m):
    """미루기 말 m 이 든 문장이 지난 미루기 상태를 지금 확정으로 끝내는 꼴이면 참(판단값 `가림.미루기해소머리꼴` · `미루기해소끝꼴` ·
    `미루기확정끝꼴` · `미루기지난뒤꼴` · `미루기지난앞꼴` · `미루기해소막는꼴`). 머리 말(임시 · 보류 · 잠정 따위) 뒤가 지난 표지(했던 · 이던 · 받았으나)이거나
    앞이 「지난 회차」 면 문장 끝이 해소(풀었다 · 해제 · 같았다) 또는 확정 말일 때, 머리 말 뒤가 목적격(을 · 를)이면 문장 끝이 해소 말이거나 「…(으)로 확정」 일 때다.
    머리 말과 끝 사이에 앞날 말(추후 · 향후 · 뒤 · 다음 · 까지 · 받으면)이 있으면 아니다(「잠정치로 두고 추후 확정」)."""
    가 = _가림설정()
    머 = 가.get("미루기해소머리꼴")
    if not (isinstance(머, str) and 머 and m is not None):
        return False
    a, b = _문장자리(s, m.start(), m.end())
    문 = s[a:b]
    try:
        for h in re.finditer(머, 문):
            if a + h.start() > m.start():
                break
            뒤 = 문[h.end():]
            해 = re.search(가.get("미루기해소끝꼴") or "(?!)", 뒤)
            확 = re.search(가.get("미루기확정끝꼴") or "(?!)", 뒤)
            끝 = 해 or 확
            if not 끝 or a + h.end() + 끝.end() < m.end():
                continue
            if 가.get("미루기해소막는꼴") and re.search(가["미루기해소막는꼴"], 뒤[:끝.start()]):
                continue
            지난 = bool(re.match(가.get("미루기지난뒤꼴") or "(?!)", 뒤) or re.search(가.get("미루기지난앞꼴") or "(?!)", 문[:h.start()]))
            목적 = bool(re.match(r"\s*\S{0,4}?\s*(?:을|를)(?![가-힣])", 뒤))
            if 지난:
                return True
            if 목적 and (해 or (확 and re.search(r"(?:으로|로)\s*$", 뒤[:확.start()]))):
                return True
    except re.error:
        return False
    return False


def _상대값(글, x, 값, 경):
    """글이 「(관측) 상단 · 하단보다 N%p 높게 · 낮게」 꼴(판단값 `가림.상대꼴`, 이름 묶음 끝 · n · 쪽)이면 줄 글의 범위 [하단, 상단] 에서 값을 풀어
    지금 값과 같은지(참 · 거짓). 꼴이 아니거나 범위가 없으면 None."""
    꼴 = _가림설정().get("상대꼴")
    if not (isinstance(꼴, str) and 꼴 and 값 and x):
        return None
    try:
        m = re.search(꼴, "%s" % 글)
    except re.error:
        return None
    r = re.search(r"\[\s*(-?\d[\d.]*)\s*,\s*(-?\d[\d.]*)\s*\]", "%s" % (x.get("글") or ""))
    if not (m and r):
        return None
    try:
        lo, hi, n = float(r.group(1)), float(r.group(2)), float(m.group("n")) / 100
    except (ValueError, IndexError):
        return None
    기 = hi if m.group("끝") in ("상단", "상한", "위쪽", "최고") else lo
    v = 기 + n if m.group("쪽") in ("높게", "크게", "위로", "더") else 기 - n
    return _수맞음("분수", v, 값, 경)


def _미루기말앞(s, i):
    """s[i] 바로 앞이 미루기 머리 말(판단값 `가림.미루기해소머리꼴`) 과 그 대상 낱말 하나인가(「홀드 해제」 · 「임시 조치 아님」 의 해제 · 아님은 철회 · 반대가 아니다)."""
    머 = _가림설정().get("미루기해소머리꼴")
    if not (isinstance(머, str) and 머):
        return False
    try:
        return bool(re.search(r"(?:%s)\s*(?:[가-힣A-Za-z]{1,4}\s*)?(?:을|를|이|가|은|는|의|도)?\s*$" % 머, s[max(0, i - 16):i]))
    except re.error:
        return False


def _옛꼴자리(옛꼴, 문, z, 큰꼴=None):
    """고침 36회. 넓힌 결정 말 자리 z 안에 종전 결정 꼴(없으면 다른 결정 말)이 있으면 그 자리로 바꾼다
    (「별도로 둔다」 는 종전 「둔다」, 「50일로 확정」 은 「확정」 으로 대상을 본다)."""
    a, b, 이 = z
    if 옛꼴.fullmatch(문[a:b]):
        return z
    for 꼴 in (옛꼴, 큰꼴):
        for i in range(a + 1, b):
            m = 꼴.match(문, i, b) if (꼴 is not None and 문[i - 1].isspace() and not 문[i].isspace()) else None
            if m and m.end() > i:
                return (m.start(), m.end(), 이)
    return z


마지막까닭경보 = []


def 엇갈림표(줄):
    """사유와 확인 값으로 닫혔으나 까닭 글이 다른 결정으로 읽히는 줄(`까닭경보`). 장부 「엇갈림」 과 요약 「까닭경보」 의 재료."""
    return [{"키": x["키"], "종류": x.get("종류"), "확인": x.get("확인"), "까닭경보": x["까닭경보"],
             "사유": _말자르기(re.sub(r"\s+", " ", "%s" % (x.get("사유") or "")), 80)}
            for x in 줄 if x.get("까닭경보") and x.get("사유")]


def 엇갈림글(엇, 자름):
    """로그의 「확인 값과 까닭 글이 엇갈림」 표(먼저 볼 것 바로 뒤). 닫는 조건이 아니다. 막을지는 사람이 정한다."""
    if not 엇:
        return []
    L = ["확인 값과 까닭 글이 엇갈림(닫힌 줄 %d. 결정은 확인 값이 받았다. 까닭 글이 다른 결정이면 가정 칸을 고치고 다시 돌린다):" % len(엇)]
    for y in 엇:
        경 = re.sub(r"^까닭 글에 다른 결정으로 읽히는 말이 있다\(", "", "%s" % y["까닭경보"]).split("). 닫는 조건은 아니다", 1)[0]
        L.append("  [%s] %s · 확인 「%s」 · 까닭 「%s」: %s" % (y["키"], y.get("종류"), ("%s" % (y.get("확인") or "")).strip("「」"), y.get("사유"), 자름(경)))
    return L


def _확인붙임(v):
    """안내 글의 `--확인` 뒤 글. 「-」 로 시작하는 값은 argparse 가 옵션으로 읽으므로 `--확인=-0.03` 꼴로 붙인다."""
    v = "%s" % v
    return ("=" + v) if v.lstrip("\"'").startswith("-") else (" " + v)


def 음수확인잡기(argv):
    """`--확인 -3%` 처럼 「-」 로 시작하는 확인 값을 띄어 적었으면 안내 글, 아니면 None(argparse 의 「expected one argument」 앞에서 잡는다)."""
    for i, a in enumerate(argv[:-1]):
        if a == "--확인" and re.match(r"^-\s*[\d.]", argv[i + 1] or ""):
            return ("`--확인 %s` 는 argparse 가 「-」 로 시작하는 값을 옵션으로 읽어 받지 못합니다. 음수 확인 값은 `--확인=%s` 꼴로 붙여 적습니다"
                    % (argv[i + 1], argv[i + 1]))
    return None


def _순서만다름(수, 값, 설):
    """두 수 목록이 차례만 다르고 같은 수들인가(허용 오차 `넘긴몫확인값`)."""
    남 = list(값)
    for a in 수:
        j = next((i for i, b in enumerate(남) if _같은수(a, b, 설)), None)
        if j is None:
            return False
        남.pop(j)
    return not 남


def _반올림글(확, t, 설):
    """숫자 확인 값이 지금 값을 화면 자리수로 반올림한 값으로 보이면(「3.27%」 대 0.032676) 정확한 값과 허용 오차를 보이는 머리 글, 아니면 빈 글.
    받아들이지는 않는다(허용 오차는 판단값 `넘긴몫확인값.상대` · `절대`)."""
    낸 = []
    for 조 in [c for c in re.split(r"[;/\s]+|,(?!\d{3}(?!\d))", re.sub(r"(\d)\s+(%p|%|bp|일|배)", r"\1\2", "%s" % 확)) if c]:
        m = re.fullmatch(r"([+-]?)(\d[\d,]*)(?:\.(\d+))?(%p|%|bp|일|배)?", 조)
        if not m:
            continue
        배 = 100.0 if m.group(4) in ("%", "%p") else 10000.0 if m.group(4) == "bp" else 1.0
        a = float((m.group(1) or "") + m.group(2).replace(",", "") + ("." + m.group(3) if m.group(3) else "")) / 배
        폭 = 0.5 * 10 ** -len(m.group(3) or "") / 배
        if len((m.group(2).replace(",", "") + (m.group(3) or "")).lstrip("0")) < 2:      # 유효숫자 하나(「3%」 · 「0.03」)는 반올림으로 보지 않는다
            continue
        for b in t.get("값") or []:
            if isinstance(b, (int, float)) and not _같은수(a, b, 설) and abs(a - b) <= 폭 * (1 + 1e-9):
                지 = _수글(b) + (("(%s%s)" % ("%.10g" % (b * 배), m.group(4))) if 배 != 1.0 else "")
                낸.append("「%s」%s 지금 값 %s%s 반올림한 값으로 보인다" % (조, _조사(조, " 은", " 는"), 지, _조사(지, " 을", " 를")))
                break
    if not 낸:
        return ""
    return ("%s. 확인 값은 가정 칸 값 그대로 적는다(허용 오차 max(절대 %s, 상대 %s × |가정 값|), 판단값 `넘긴몫확인값`). "
            % (" · ".join(낸), _수글(설.get("절대") or 0), _수글(설.get("상대") or 0)))


def _받침(w):
    """글 끝 받침 여부(조사 고르기). 숫자는 읽는 소리(영 · 일 · 삼 · 육 · 칠 · 팔 은 받침), % 는 「퍼센트」, 닫는 괄호 · 따옴표는 건너뛴다."""
    # 고침 33회(판정 19회차 조사). 보이지 않는 글자(폭 없는 빈칸 따위)와 줄임표 「…」 는 걷고 본다
    v = re.sub(r"[\s)\]」』\"'`\u200b-\u200f\u2060\ufeff\u00ad…]+$", "", "%s" % (w or ""))
    c = v[-1:] or " "
    if c.isdigit():
        return c in "013678"
    if "가" <= c <= "힣":
        return (ord(c) - 0xAC00) % 28 != 0
    return False


def _조사(w, 받침말, 없음말):
    """「은 · 는」, 「이 · 가」, 「을 · 를」 고르기(숫자 끝도 읽는 소리로)."""
    return 받침말 if _받침(w) else 없음말


def _기본대로받음(s, 설, x):
    """까닭 글이 「기본대로 둔다」 꼴(판단값 `넘긴몫보이기.기본대로꼴`)이고 분류 줄의 모든 행 지금 값이 그 행 기본 분류와 같으면 참(최소 글자를 보지 않는다).
    꼴이 아니면 None, 꼴인데 기본과 다르면 그 까닭 글."""
    꼴 = 보이기설정().get("기본대로꼴")
    try:
        if not (isinstance(꼴, str) and 꼴 and re.match(꼴, s)):
            return None
    except re.error:
        return None
    t = _구조대상(설, x, s)
    if not t or t.get("갈래") != "분류" or t.get("스위치") or not t.get("행"):
        return None
    별 = 결정대조설정().get("별칭") or {}
    안읽 = _사유재료.get("엔진안읽음") or set()
    분 = ("%s" % (_엔진안읽음설정().get("분류") or "운전자본")).strip()
    for n, v, _w in t["행"]:
        기 = 분 if n in 안읽 else (((_사유재료.get("행기본") or {}).get(n) or {}).get("기본") or _엔진기본분류(n))
        if not (v and 기 and 별.get(v, v) == 별.get(기, 기)):
            if not 기:
                return "「기본대로」 라 적었으나 13번 %s%s 기본 분류가 없고 지금 값 「%s」%s 가정 `소비처.%s` 에 적은 값이다" % (
                    n, _조사(n, " 은", " 는"), v or "빔", _조사(v or "빔", " 은", " 는"), n)
            return "「기본대로」 라 적었으나 13번 %s 의 지금 값 「%s」%s 기본 「%s」%s 다르다" % (n, v or "빔", _조사(v or "빔", " 은", " 는"), 기, _조사(기, " 과", " 와"))
    return True


def _안읽행만(t):
    """구조 대상 t 가 엔진이 소비처를 읽지 않는 행(34 류)만 묻는 분류 줄인가."""
    안읽 = _사유재료.get("엔진안읽음") or set()
    return t.get("갈래") == "분류" and not t.get("스위치") and bool(t.get("행")) and all(n in 안읽 for n, _v, _w in t["행"])


def _바꿈글(t):
    """안내 글의 「바꾸려면 …」 길. 엔진이 소비처를 읽지 않는 행만 묻는 줄은 가정 칸 대신 원천 보정 길만 말한다(판정 18회차 34 줄 안내)."""
    if t.get("바꿈"):                                     # 고침 34회. 원가 줄 성격 줄은 동인 지도 성격 칸을 고친다
        return t["바꿈"]
    if t.get("갈래") == "원가대응":
        return "동인원천을 `--원가줄` 로 다시 돌린다"
    if _안읽행만(t):
        return ("원천 보정으로 몫을 다른 행에 나누고 회전일수도 그 몫을 뺀 실적으로 맞춘 뒤 다시 돌린다. 이 행은 9번이 회전일수로 굴려 "
                "가정 `소비처` 를 읽지 않는다(소비처를 고치면 엔진안닿음 줄이 선다)")
    return "가정 칸을 고치고 다시 돌린다"


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False, description="넘긴 몫 장부(S10-02)")
    ap.add_argument("가정")
    ap.add_argument("--원천폴더", default=None)
    ap.add_argument("--보기", action="store_true", help="쓰지 않고 보기만")
    ap.add_argument("--사유", nargs=2, metavar=("키", "사유"), help="그 줄을 사유와 함께 닫는다")
    ap.add_argument("--확인", default=None, metavar="값",
                    help="분류 · 스위치 · 가정 키 숫자 · 원가 줄 대응 줄을 닫을 때 그 줄의 지금 값(사람이 적는다). 예: 운전자본 · 포함 · 0.03 · 35=운전자본,37=이자부부채. 음수는 --확인=-0.03 꼴")
    음 = 음수확인잡기(sys.argv[1:])                       # 고침 32회(판정 18회차 한섬). argparse 오류 글 앞에서 붙잡는다
    if 음:
        sys.stderr.write(음 + "\n")
        sys.exit(입력오류)
    a = ap.parse_args()
    if a.확인 is not None and not a.사유:
        sys.stderr.write("`--확인` 은 `--사유 키 \"까닭\"` 과 함께 씁니다\n")
        sys.exit(입력오류)
    try:
        가정 = json.load(io.open(a.가정, encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.stderr.write("가정을 못 읽었습니다: %s\n" % e)
        sys.exit(입력오류)
    # 고침 42회 H28-6. 회차 폴더는 지금 폴더가 아니라 가정 파일 경로로 잡는다. 회차 폴더 밖에서 부르면 자체검사 몫 줄이 알림 없이 빠지고
    # 먼저 볼 것 차례가 바뀌었다(한섬 136 대 117). 가정 곁에 _raw 폴더가 없어 회차 폴더를 못 잡으면 경보 한 줄을 낸다
    a.가정 = os.path.abspath(a.가정)
    if a.원천폴더:
        a.원천폴더 = os.path.abspath(a.원천폴더)
    _회차 = os.path.dirname(a.가정)
    _링크 = None
    _잡음 = False                                   # 고침 50회 D36-4. 링크 _raw 로 회차 폴더를 그 회차로 잡았나(알림을 냈나)
    if os.path.isdir(os.path.join(_회차, "_raw")) and not a.원천폴더:
        # 고침 45회 R31-3. 곁 _raw 가 다른 폴더(회차)의 링크면 _회차실행 · 진행판.json 같은 회차 몫은 그 회차에 있다.
        # 곁 가정이 그 회차의 같은 이름 가정과 바이트가 같으면 회차 폴더를 그쪽으로 잡고(안에서 부른 것과 줄이 같다), 다르면 경보에 싣는다
        _진 = os.path.dirname(os.path.realpath(os.path.join(_회차, "_raw")))
        if _진 != os.path.realpath(_회차):
            _짝 = os.path.join(_진, os.path.basename(a.가정))
            try:
                with io.open(a.가정, "rb") as _f1, io.open(_짝, "rb") as _f2:
                    _같 = _f1.read() == _f2.read()
            except OSError:
                _같 = False
            if _같:
                sys.stderr.write("알림: 가정 파일(%s) 곁 _raw 가 회차 폴더 %s(%s)의 링크이고 곁 가정이 그 회차의 가정 파일(%s)과 바이트가 같아 회차 폴더를 그 회차로 잡습니다\n"
                                 % (_회차경로(a.가정, _회차), _회차경로(_진, _진), _회차표지(_진, _짝), os.path.basename(a.가정)))
                a.가정, _회차 = _짝, _진
                _잡음 = True
            else:
                _링크 = _진
    if os.path.isdir(os.path.join(_회차, "_raw")):
        if os.path.abspath(os.getcwd()) != _회차:
            os.chdir(_회차)
        # 고침 43회 L29-3. 곁에 _raw 가 있어도 그 회차의 원천 · 장부가 없거나 가정과 짝이 아니면(기준일 · 종목코드가 다름) 경보 한 줄.
        # 빈 _raw 곁에 가정을 두면 경보 없이 줄이 줄었다(에스원 18줄). 읽을 파일 이름은 판단값 넘긴몫회차원천(자체검사문턱.json)
        _설 = _읽기(설정파일)
        _설 = _설.get("넘긴몫회차원천") if isinstance(_설, dict) else None
        _설 = _설.get("값") if isinstance(_설, dict) and isinstance(_설.get("값"), dict) else {}
        _폴 = a.원천폴더 or os.path.join(_회차, "_raw")
        _안 = ["%s 없음" % f for f in (_설.get("원천") or []) if not os.path.isfile(os.path.join(_폴, f))]
        if (a.보기 or a.사유) and not os.path.isfile(os.path.join(_폴, 파일이름)):
            _안.append("장부 %s 없음" % 파일이름)
        try:
            import 기준일 as _기                                    # noqa: PLC0415
            _조 = _읽기(os.path.join(_폴, "원천_조립.json"))
            for _k, _f in (("재무기준일", _기.재무기준일), ("평가기준일", _기.평가기준일)):
                if isinstance(_조, dict) and _조.get(_k) and "%s" % _조.get(_k) != _f(가정).isoformat():
                    _안.append("원천_조립.json %s %s 대 가정 %s" % (_k, _조.get(_k), _f(가정).isoformat()))
        except Exception:                                          # noqa: BLE001
            pass
        _개 = _읽기(os.path.join(_폴, _설["개황"])) if _설.get("개황") else None
        _코 = ((가정.get("메타") or {}) if isinstance(가정.get("메타"), dict) else {}).get("종목코드")
        if isinstance(_개, dict) and _개.get("stock_code") and _코 and "%s" % _개.get("stock_code") != "%s" % _코:
            _안.append("기업개황 종목코드 %s 대 가정 %s" % (_개.get("stock_code"), _코))
        # 고침 44회 P30-3. 같은 회사 · 같은 기준일 다른 회차 _raw 는 위 검사로 못 가린다. 장부 · 결과 파일에 적힌 가정 지문
        # (판단값 넘긴몫회차원천.지문: [파일, 키] 차례로 처음 찾은 것, 가정해시.전체)이 지금 가정과 맞는지 본다. 지문이 없거나 다르면 경보에 싣는다
        if _링크:
            _안.append("_raw 는 회차 폴더 %s(%s)의 링크인데 곁 가정이 그 회차의 가정 파일(%s)과 다르거나 그 파일이 없다. 그 회차의 _회차실행 · 진행판.json 몫 줄을 이 폴더에서 읽지 못한다"
                       % (_회차경로(_링크, _링크), _회차표지(_링크, os.path.join(_링크, os.path.basename(a.가정))), os.path.basename(a.가정)))
        _지다름 = None
        if _설.get("지문"):
            _지 = None
            for _f, _k in _설["지문"]:
                _j = _읽기(os.path.join(_폴, _f))
                _v = _j.get(_k) if isinstance(_j, dict) else None
                _v = _v.get("전체") if isinstance(_v, dict) else _v
                if isinstance(_v, str) and _v:
                    _지 = (_f, _v)
                    break
            try:
                import 가정해시 as _해                                # noqa: PLC0415
                _지금 = _해.전체(가정)
            except Exception:                                      # noqa: BLE001
                _지금 = None
            # 고침 49회 B35-4. 링크 알림의 「가정 파일 지문」(가정 파일로 센 것)과 가르게, 여기 지문은 장부 · 결과 파일에 적힌 지문이라고 적는다
            if _지 is None:
                _안.append("장부 · 결과 파일에 적힌 가정 지문 없음(%s 에 없다. 지금 가정 파일 지문은 %s)"
                           % (" · ".join("%s %s" % (f, k) for f, k in _설["지문"]), _지금[:12] if _지금 else "못 셈"))
            elif _지금 and _지[1] != _지금:
                _지다름 = "%s 에 적힌 가정 지문 %s 대 지금 가정 파일 지문 %s" % (_지[0], _지[1][:12], _지금[:12])
                _안.append(_지다름 + "(가정을 고친 뒤면 닫힘검사를 다시 돌리면 맞는다)")
        if len(_안) == 1 and _지다름:
            # 고침 45회 R31-3. 지문만 다르면 회차 자료는 짝이다. 회차 안에서 가정을 고친 뒤 닫힘검사를 다시 돌리지 않은 꼴이 흔하다
            sys.stderr.write("경보: 가정 파일 곁 _raw(%s)에 남은 가정 지문이 지금 가정과 다릅니다(%s). 가정을 고친 뒤 닫힘검사를 다시 돌리지 않았으면 "
                             "줄 수와 먼저 볼 것 차례가 고치기 전 가정 기준입니다. 가정을 고쳤으면 닫힘검사를 다시 돌린 뒤 부르고, "
                             "다른 가정을 넣었으면 회차 폴더의 가정 파일로 다시 부릅니다\n" % (_회차경로(_폴, _회차), _지다름))
        elif _잡음 and len(_안) == 1 and _설.get("지문") and _지 is None:
            # 고침 50회 D36-4. 링크 알림으로 그 회차를 잡았고 남은 것이 장부의 지문 없음뿐이면 「짝이 아닙니다」 라 적지 않는다(알림과 엇갈림).
            # 가정 파일은 그 회차 가정과 바이트가 같다. 장부가 이 가정으로 만든 것인지 지문으로 확인하지 못한 것만 적는다
            sys.stderr.write("경보: 잡은 회차 폴더 %s 의 장부 · 결과 파일에 가정 지문이 없어 장부가 지금 가정으로 만든 것인지 지문으로 확인하지 못했습니다(%s). "
                             "가정 파일은 그 회차 가정 파일과 바이트가 같아 회차 폴더는 그 회차로 잡았습니다. 닫힘검사를 다시 돌리면 지문이 적힙니다\n"
                             % (_회차경로(_회차, _회차), _안[0]))
        elif _안:
            sys.stderr.write("경보: 가정 파일 곁 _raw(%s)가 이 가정의 회차 자료와 짝이 아닙니다(%s). 줄 수와 먼저 볼 것 차례가 회차 안에서 부른 것과 "
                             "다를 수 있습니다. 회차 폴더의 가정 파일로 다시 부릅니다\n" % (_회차경로(_폴, _회차), " · ".join(_안)))
    else:
        # 고침 47회 Y33-3. 회차 폴더를 모르면 가정 파일의 폴더 이름 기준으로 적고, 지금 폴더는 이름으로 적는다(「.」 · 「../../Users/…」 를 찍지 않는다)
        sys.stderr.write("경보: 가정 파일(%s) 곁에 _raw 폴더가 없어 회차 폴더를 잡지 못했습니다. 자체검사 몫 줄이 빠지거나 먼저 볼 것 차례가 바뀔 수 있습니다"
                         "(지금 폴더 %s 기준으로 읽어 부른 폴더마다 줄 수가 다를 수 있습니다). 회차 폴더의 가정 파일로 다시 부릅니다\n" % (_회차경로(a.가정), _지금폴더이름()))
    낼 = os.path.join(a.원천폴더 or os.path.join(os.path.dirname(os.path.abspath(a.가정)), "_raw"), 파일이름)
    줄 = 모으기(가정, a.가정, a.원천폴더)
    if a.사유:
        k, 글 = a.사유
        if not any(k in (x["키"], x.get("옛키")) for x in 줄):
            나 = [x["키"] for x in 줄 if (x.get("옛공유") or {}).get("키") == k]
            if 나:                                         # 판정 13회차 K13-2. 한 행의 원천 물음 둘이 같이 쓰던 키는 줄마다 나뉘었다
                sys.stderr.write("키 %s 는 한 행의 원천 물음 %d줄이 같이 쓰던 키입니다. 줄마다 키를 나눴습니다: %s. 맞는 줄 키로 `--사유` 를 적습니다\n"
                                 % (k, len(나), " · ".join(나)))
                sys.exit(입력오류)
            sys.stderr.write("키 %s 인 줄이 지금 장부에 없습니다\n" % k)
            sys.exit(입력오류)
        옛 = _읽기(낼) or {"줄": []}
        사설 = 정렬설정()[1]
        폴 = os.path.dirname(os.path.abspath(낼))
        묶기(줄, 폴, None, 가정)      # 판정 9회차 K9-2. 무게가 사람 몫 바닥 이상인 줄도 사유를 잰다
        _사유재료짓기(줄, 폴, 사설)
        for x in 줄:
            if k in (x["키"], x.get("옛키")):
                # 판정 15회차. 결정이 가정과 다르면 막는다(판정 16회차 엔진 안 읽음 행). 고침 31회: 구조 줄은 확인 값으로만 닫는다
                까 = _닫음까닭엔진(글, 사설, x, a.확인)
                if 까 and not a.보기 and ("%s" % x.get("키") or "").startswith("사이닫힘값:") and k == x.get("키"):
                    # 미국 고침 16회(미국시험 16 새 3). 거절된 사이닫힘값 사유를 장부 그 줄의 `사유못닫음` {사유, 까닭, 시각} 에 남긴다(Letter 가 영어 까닭을 단다).
                    # 이 키 줄에 이미 받힌 사유가 있으면 그 사유를 두고 남기지 않는다(옛 값의 사유 · 옛칸사유와 새 거절이 같은 글로 섞이지 않게 새 사유 글과 시각을 둔다)
                    받힌 = next((y.get("사유") for y in (옛.get("줄") or []) if isinstance(y, dict) and y.get("키") == k and y.get("사유")), None)
                    if not 받힌:
                        x.pop("사유", None)
                        x.pop("확인", None)
                        x["사유못닫음"] = {"사유": "%s (%s)" % (글, datetime.date.today().isoformat()), "까닭": 까,
                                       "시각": datetime.datetime.now().isoformat(timespec="seconds")}
                        _사유옛글.clear()
                        사유붙이기(줄, _사유표(옛), 건너뛸키=k, 옛키표=_사유표(옛, True), 폴더=폴)
                        io.open(낼, "w", encoding="utf-8").write(json.dumps({"줄": 줄, "쉰줄": (옛 or {}).get("쉰줄") or []}, ensure_ascii=False))
                        장부쓰기(줄, 낼, a.가정)
                        sys.stderr.write("키 %s 인 줄(%s, %s)을 닫지 않았습니다: %s. 거절한 사유와 까닭을 장부 그 줄의 사유못닫음에 남겼습니다\n"
                                         % (k, x.get("종류"), _무게글(x), 까))
                        sys.exit(입력오류)
                if 까:                                    # 판정 8회차 S8-4. 내용 없는 사유로는 다른 자 줄을 닫지 않는다
                    # 고침 34회(판정 20회차 한섬). 칸을 고쳐 다시 돌리라는 거절 글(원천 물음 빈 분류 · 분류칸글 따위) 끝에는 까닭 꼬리를 붙이지 않는다
                    sys.stderr.write("키 %s 인 줄(%s, %s)을 닫지 않았습니다: %s%s\n"
                                     % (k, x.get("종류"), _무게글(x), 까, "" if (("가정" in 까 and "고치" in 까) or "--확인" in 까 or "까닭" in 까
                                                          or "다시 돌린다" in 까 or "닫지 않는다" in 까)
                                        else ". 그 값을 둔 까닭(어느 실적 · 원문 · 판단)을 적습니다"))
                    sys.exit(입력오류)
                경 = 확인닫음까닭(글, 사설, x, a.확인)[1] if a.확인 is not None else None
                금경 = _원천물음경보(글, x)               # 미국시험 12회 새 7 · 13회 새 3. 원천 물음 원문 값 · 행 결정과 사유
                if 금경:
                    경 = ("%s / %s" % (경, 금경)) if 경 else 금경
                if a.보기:                               # 판정 12회차 H12-4. 보기는 장부를 쓰지 않고 받을지만 알린다
                    print("키 %s 인 줄(%s, %s): 이 사유는 받힙니다(보기라 장부에 쓰지 않았습니다)%s" % (k, x.get("종류"), _무게글(x), (". 까닭경보: %s" % 경) if 경 else ""))
                    sys.exit(통과)
                x["사유"] = "%s (%s)" % (글, datetime.date.today().isoformat())
                if a.확인 is not None:
                    x["확인"] = re.sub(r"\s+", " ", a.확인).strip()
                if 경:
                    x["까닭경보"] = 경
                    print("키 %s 까닭경보: %s" % (k, 경))
        _사유옛글.clear()                                # 판정 12회차 H12-1
        사유붙이기(줄, _사유표(옛), 건너뛸키=k, 옛키표=_사유표(옛, True), 폴더=폴)
        # 고침 34회. 사라진 줄 표(`쉰줄`)도 넘긴다(다른 줄을 닫는 사이에 쉰줄 사유가 지워지지 않게)
        io.open(낼, "w", encoding="utf-8").write(json.dumps({"줄": 줄, "쉰줄": (옛 or {}).get("쉰줄") or []}, ensure_ascii=False))
    if a.보기:                                       # S10R1-N3 — 보기도 장부의 사유를 읽어 닫힌 줄을 미결로 세지 않는다
        장부 = 장부짓기(줄, 낼, a.가정, _읽기(낼))
    else:
        장부 = 장부쓰기(줄, 낼, a.가정)
    요 = 장부["요약"]
    # 판정 8회차 S8-1. 미결을 40줄에서 「외 N줄」 없이 자르던 것을 묶음 · 무게 순 글로 바꾼다(critical · 사람 몫 · 다른 자는 빼지 않는다)
    print("\n".join(로그글(장부, 낼, a.보기, 정렬설정()[0])))
    if a.사유:                                       # 미국시험 5회 결함 7. 그 줄을 닫았으면 통과다(남은 미결은 위 글에 있다. 닫지 못하면 앞에서 입력오류로 끝난다)
        sys.exit(통과)
    sys.exit(통과 if 요["미결"] == 0 else 발견)


if __name__ == "__main__":
    main()
