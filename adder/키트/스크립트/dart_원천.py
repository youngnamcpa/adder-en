# -*- coding: utf-8 -*-
"""국내 종목 **원천(13번) 조립** — 이미 받아 둔 `_raw/dart_재무_*.json` 만 읽는다.

**왜 만들었나.** `sec_원천.py`(미국)의 짝이다. 국내도 회차마다 계정 매핑을 손으로
다시 짰다. 대부분은 IFRS 표준 태그(`account_id`)로 기계적으로 잡히는데, 그 기계적인
부분까지 매번 손으로 하느라 **판단이 정말 필요한 자리에 쓸 시간이 줄었다.**

**이 도구가 하는 일과 안 하는 일**
  한다   IFRS 표준 태그로 잡히는 행을 잡는다. 잡은 근거(태그·계정명)를 함께 낸다
         **태그와 계정명이 어긋나면 알린다** — 실측(HMM): 「장기차입금」의 태그가
         `ifrs-full_NoncurrentPortionOfNoncurrentLoansReceivable` 이다. 받을 돈을
         가리키는 태그에 줄 돈 이름이 붙어 있다. 태그만 믿으면 자산을 부채로 읽는다
         **꼭 있어야 하는데 빈 행**을 이름 대어 낸다
         **소계를 공시 소계와 맞대어 빠진 금액을 낸다**(2026-09-13 신설 — 아래)
         **영업수익/영업비용 단일 표시 회사를 알아채 63·65 를 스위치대로 붓는다**(같은 날)
         **앵커 네 줄(매출·매출원가·판관비·영업이익)을 같은 규칙으로 낸다**(같은 날)
  안 한다 **「기타」 계열을 배분하지 않는다.** 기타유동부채·기타금융부채는 주석을
         열어야 무엇이 들었는지 안다(리스인지 예수금인지 미지급금인지). 그것은
         **운전자본으로 갈지 이자부부채로 갈지를 가르는 판단**이라 사람의 몫이다.
         후보만 금액과 함께 내고 배분하지 않는다. **지어내지 않는다.**

## 2026-09-13 수리 (펄어비스 실측 — A2a 가 손으로 메운 자리)
- **dart_ 확장 태그가 표에 없어 행이 통째로 비었다.** 비유동 FVPL `dart_NonCurrentFairValueFinancialAsset`
  (1,976억 — **자산의 15.4%**)·유동 FVPL `dart_CurrentFinancialAssetDesignationAsAtFairValueThroughProfitOrLoss`·
  장기금융상품 `dart_LongTermDepositsNotClassifiedAsCashEquivalents` → 28·13·22 행.
- **아예 표에 없던 행**: 12·26·41·49·50·52(잔액) · 67·69·70·74(손익) · 79·82·83(현금흐름).
- **소계 행**(16·32·44·54·58·59·73)은 스캐폴드에서 수식칸이라 붓지 않는다 — `검산행` 으로 따로 내고
  행 합과 맞댄다(`소계대조`). 이 대조가 있었으면 15% 누락이 첫 실행에서 드러났다.
- 8행 태그가 실제(`ifrs-full_ShorttermDeposits…`)와 달라 **이름으로 우연히 맞았다** — 태그를 바로잡았다.
- **45행(사채) FY2025 열이 비었다.** 둘째 열 잔액을 반기보고서의 전기말(`frmtrm`)에서 받았는데
  반기 재무상태표에 「사채」 줄이 없었다. 이제 **앵커의 그 해 사업보고서 당기말을 먼저** 보고,
  거기 없는 행만 반기 전기말로 메운다(메운 행은 `주의` 에 적는다).
- **영업수익/영업비용 단일 표시**(국내 게임·플랫폼사) — 2017~2023 은 영업비용 총액이
  `dart_TotalSellingGeneralAdministrativeExpenses` 태그에 「영업비용」 이름으로 붙어 와 **판관비로 읽혔다.**
  `--단일표시` 스위치로 처리 경로를 명시한다(기본 `총액65_원가0`).
- **유동 FVPL 은 13행**(스캐폴드 라벨 「기타금융자산 (유동 — 단기대여금·유동 FVPL 등)」)이다. 옛 표는
  `ifrs-full_CurrentFinancialAssetsAtFairValueThroughProfitOrLoss` 를 9행(현금성으로 흐름)에 두었다.
  MMF 성격이면 9행으로 옮기는 판단은 사람이 한다.

## 2026-11-30 수리 (회차 시험 결함 24 — 70 기타영업외손익 이중계상)
- `dart_NonOperatingProfitLoss` 를 영업외 총액(금융수익 · 금융비용 · 지분법손익 포함)으로 쓰는 회사에서 총액이 70 에 그대로 실려
  67 · 68 · 69 와 겹쳤다. 그 열의 「법인세차감전 − 공시 영업이익」 과 맞대어 총액이 품은 줄을 가리고, 그 몫을 뺀 나머지만 70 에 둔다.
  같은 태그를 기타수익 − 기타비용에만 쓰는 회사는 그대로다. 못 가리면 값을 두고 `주의` 로 알린다. 공시 총액은 `검산행.70_공시`.
- `소계대조` 에 「영업이익 + 금융수익 − 금융비용 + 지분법손익 + 기타영업외손익 = 법인세차감전」 줄을 더했다.
- 70 을 잡을 태그가 없는 열은 기타수익 − 기타비용(`_기타손익짝`)을 후보로 세우고, 넣었을 때 위 줄이 닫히는 열에서만 70 에 둔다.
  안 닫히면 비워 두고 `주의` 에 후보를 적는다.

## 2026-12-03 수리 (회차 시험 결함 17: 이자부부채 약 4,400억이 빠진 채 rc 0)
- 매입채무 `…TradeAndOtherCurrentPayablesToTradeSuppliers` · `dart_ShortTermTradePayables`(34), 금융기관 차입금
  `…CurrentLoansReceivedAndCurrentPortionOfNoncurrentLoansReceived`(38) · `…NoncurrentPortionOfNoncurrentLoansReceived` ·
  `dart_LongTermBorrowingsGross`(46)를 매핑에 더했다. 상각후원가 금융자산(13 · 29)과 몇 줄도 같이 더했다.
- 소계가 어긋나면 그 구획(유동 · 비유동 자산 · 부채)에서 안 읽어 간 줄을 `소계대조[].빠진태그후보` 로 적는다. 차와 같은 줄에 표지를 단다.
- 안 읽어 간 줄 가운데 차입 · 사채 · 리스 · 매입채무 성격이 그 열 자산총계의 일정 몫 이상이면 `경고` 로 내고 종료코드 1 이다.
  몫과 낱말은 판단값이라 `dart_원천문턱.json` 에 둔다.

## 2026-12-03 수리 (2차 회차 결함 8 · 1차 18: 리스 39 · 47, 상각 77 · 78, 이자비용 75, FY2023 소계 둘)
- 재무제표 API 에 줄이 없는 칸을 원문 주석 표(`_raw/사업YYYY` · `_raw/반기` 의 XML, `공시표.py` 로 격자 읽기)에서 채운다(`주석보충`).
  39 · 47 은 기타금융부채 명세의 「리스부채」. 명세의 구성 합과 같은 13번 줄을 찾아 그 줄에서 리스 몫을 빼고 옮긴다(소계 그대로).
  못 가리면 옮기지 않고 `원천근거` 에 「묶임」 을 적는다. 77 · 78 은 현금흐름표 주석 조정 내역(태그와 같은 개념), 없으면 변동표.
  75 는 금융원가 명세 「이자비용」, 없으면 현금흐름표 주석의 이자비용 조정. API 값이 있는 칸은 건드리지 않는다. 출처는 `원천근거`.
- 이름이 유동 · 비유동에 같이 나오는 줄(표준계정코드 없는 「기타금융자산」, 범용 태그 `ifrs-full_Provisions` 「충당부채」)을
  공시 순서의 구획으로 가려 13 · 29 · 40 · 53 에 더한다(`_구획보충`). 아세아시멘트 FY2023 소계 어긋남 둘이 이것이었다.

## 2026-12-03 수리 (5차 회차 결함 10 · 11 · 12 · 24 일부)
- 10: 연간 열 y 는 y+1 사업보고서의 전기 비교값(재분류 반영)을 재무제표 단위로 먼저 쓴다(`_뒤해비교`). 줄이 갈려도 13번 행 값이
  반올림 안에서 같으면 원 보고서 값을 지킨다(`_뒤해되돌림`, 허용폭 `dart_원천문턱.json` 재분류반올림배수). `열출처` · `재분류` · `재분류줄`.
  앵커 네 줄도 같은 규칙이다. 66 차를 설명하는 줄(판관비 밖 물류원가 따위)을 찾아 주의에 이름을 적는다.
- 11: 주석 「차입금」 표로 37 · 46 에서 38 · 45 몫을 가른다(총액 그대로일 때만). 기타지급채무 줄이 따로 있는 열의 기타유동금융부채는
  35 가 아니라 42 에 둔다. 유동 기타포괄손익-공정가치 금융자산 태그를 13 에 더했다. 비유동 매출채권이 30 에 합쳐지면 주의를 낸다.
- 24: 그 열 재무상태표가 있는데 줄이 없는 행(52 · 69 포함)은 0 과 근거 「줄 없음(0)」 으로 둔다(`줄없음`).
- 12: 주석 「공급자금융약정」 의 장부금액 · 지급기일을 `공급자금융약정` 에 적고 `분류` 는 비운다. 분류는 사람이 정한다.

## 2026-12-03 수리 (9차 회차 결함 1 · 2 · 3)
- 1: 매핑 표 · 구획 보충에 안 걸린 재무상태표 줄을 공시 구획(16 · 32 · 44 · 54) 안에서 태그 · 이름 조각으로 기타 계열 행에 넣는다(`구획자동`).
  규칙은 `dart_원천문턱.json` 「구획자동배치」(판단값). 차입 · 사채 · 리스 · 매입채무 성격 줄은 넣지 않는다. 그 뒤에도 구획 소계가 어긋나면
  남은 줄 이름을 `경고` 로 대고 종료코드 1 이다. 에스원 9차 A2 손 보정 56칸이 이 규칙으로 같은 값이 된다.
- 2: 종전 길로 못 읽은 열은 부문 주석 제목 변형(「영업부문」 · 「부문정보」)의 쌍 머리(3개월 · 누적) 표를 누적 칸으로 읽는다(지역 표 뺌).
  사업의 내용 매출실적 표(기수 머리 · 부문 계 줄 · 총계와 맞는 열만)를 `부문매출.json` 에 「매출실적:<부문>」 멤버로 더한다.
  사람이 구조.매출구분[s]._부문멤버 에 그 멤버를 적으면 공시채움.py ⑥ 이 86 ~ 91 을 근거와 함께 채운다(이 도구는 붓지 않는다).
- 3: 공급자금융약정 표 꼴 C(머리 · 주석 제목에 약정 낱말, 부채 줄 이름, 값 열 하나)를 읽는다. 표가 있으면 「표 있음(약정 표 읽음)」 과 값을 적고
  분류는 물음(35, 35 가 비면 34)으로 올린다.

사용:
    python 스크립트/dart_원천.py --기준일 2026-06-30
    python 스크립트/dart_원천.py --기준일 2026-06-30 --별도
    python 스크립트/dart_원천.py --기준일 2026-06-30 --원천폴더 D:/회차/_raw --출력 D:/작업/원천_조립.json
    python 스크립트/dart_원천.py --기준일 2026-06-30 --단일표시 총액65_원가비움

산출: `_raw/원천_조립.json`
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "_raw")

# ── 13번 행 → (합산이냐, IFRS 태그 후보, 계정명 후보) ──────────────────
# 태그를 먼저 보고 없으면 계정명으로 간다. **둘 다 보는 이유는 아래 «어긋남» 때문이다.**
# **재무상태표에는 같은 계정명이 유동·비유동에 두 번 나온다**(「충당부채」「기타채무」
# 「당기손익-공정가치측정금융자산」 — 펄어비스 실측). 그런 행은 **이름 후보를 비워 태그로만** 잡는다.
표 = {
    7:  (False, ("ifrs-full_CashAndCashEquivalents",), ("현금및현금성자산",)),
    # 실제 태그는 ifrs-full_ 이다(펄어비스). 옛 표의 dart_ 이름은 이름 매칭으로 우연히 맞았다.
    8:  (False, ("ifrs-full_ShorttermDepositsNotClassifiedAsCashEquivalents",
                 "dart_ShortTermDepositsNotClassifiedAsCashEquivalents"),
                ("단기금융상품", "단기예치금")),
    9:  (False, (), ("단기투자자산",)),
    10: (False, ("ifrs-full_TradeAndOtherCurrentReceivables",
                 "ifrs-full_CurrentTradeReceivables"),
                ("매출채권", "매출채권및기타채권")),
    11: (False, ("ifrs-full_Inventories",), ("재고자산",)),
    12: (False, ("ifrs-full_CurrentTaxAssets",), ("당기법인세자산",)),
    # 유동 FVPL 은 스캐폴드 라벨상 13행(비영업자산)이다 — 기타유동금융자산과 합산한다.
    13: (True,  ("ifrs-full_OtherCurrentFinancialAssets",
                 "ifrs-full_CurrentFinancialAssetsAtFairValueThroughProfitOrLoss",
                 "ifrs-full_CurrentFinancialAssetsAtAmortisedCost",        # 2026-12-03 결함 17: 상각후원가 유동 금융자산(아세아시멘트)
                 "dart_CurrentFinancialAssetDesignationAsAtFairValueThroughProfitOrLoss",
                 # 1.1.8 — 국내 유니버스 40곳 전수에서 행 없는 계정으로 남던 유동 금융자산 태그(의무 FVPL · 유동 FVOCI · 단기대여금)
                 "ifrs-full_CurrentFinancialAssetsAtFairValueThroughProfitOrLossMandatorilyMeasuredAtFairValue",
                 "ifrs-full_CurrentFinancialAssetsMeasuredAtFairValueThroughOtherComprehensiveIncome",
                 # 2026-12-03 5차 결함 11: 같은 개념의 다른 태그 이름(유동 FVOCI). 넥센타이어 FY2024 728억이 어느 행에도 안 실려 16 소계가 어긋났다
                 "ifrs-full_CurrentFinancialAssetsAtFairValueThroughOtherComprehensiveIncome",
                 "dart_ShortTermLoansNet"),
                ("기타 유동 금융자산", "기타유동금융자산")),
    # 1.1.8 — 14 기타수취채권(유동 · 운전자본 — 기타 NWC). 미수금 · 기타채권. 이름은 「매출채권및기타채권」 과 겹쳐 태그로만
    14: (True,  ("ifrs-full_OtherCurrentReceivables", "dart_ShortTermOtherReceivablesNet"), ()),
    # 계약자산(미청구공사)을 합산한다 — 43행 계약부채의 반대편(한화에어로 7.1조).
    15: (True,  ("ifrs-full_OtherCurrentAssets", "ifrs-full_ContractAssets",
                 "ifrs-full_CurrentContractAssets",
                 "ifrs-full_CurrentPrepaidExpenses", "ifrs-full_CurrentPrepayments"),       # 1.1.8 — 선급비용 · 선급금(운전자본)
                ("기타 유동 자산", "계약자산", "유동계약자산")),
    16: (False, ("ifrs-full_CurrentAssets",), ("유동자산",)),
    17: (False, ("ifrs-full_PropertyPlantAndEquipment",), ("유형자산",)),
    18: (False, ("ifrs-full_IntangibleAssetsAndGoodwill",
                 "ifrs-full_IntangibleAssetsOtherThanGoodwill"), ("무형자산",)),
    19: (False, ("ifrs-full_RightofuseAssets",), ("사용권자산",)),
    # **둘을 나눈 태그만 두면 합친 표준 태그를 못 잡는다** — 실측(한화오션 2026 반기):
    # `ifrs-full_InvestmentAccountedForUsingEquityMethod` 한 줄로 낸 회사에서
    # **1조 2,354억(자산의 6.1%)** 이 통째로 빠졌다. 합친 태그를 먼저 둔다.
    20: (True,  ("ifrs-full_InvestmentAccountedForUsingEquityMethod",
                 "ifrs-full_InvestmentsInSubsidiariesJointVenturesAndAssociates",
                 "ifrs-full_InvestmentsInAssociatesAccountedForUsingEquityMethod",
                 "ifrs-full_InvestmentsInJointVenturesAccountedForUsingEquityMethod"),
                ("관계기업및공동기업투자", "관계기업투자", "공동기업투자",
                 "관계기업및공동기업에대한투자")),
    21: (False, ("ifrs-full_InvestmentProperty",), ("투자부동산",)),
    22: (False, ("dart_LongTermDepositsNotClassifiedAsCashEquivalents",
                 "ifrs-full_LongtermDepositsNotClassifiedAsCashEquivalents"), ("장기금융상품",)),
    24: (False, ("ifrs-full_Goodwill",), ("영업권",)),
    # 1.1.8 — 25 종업원급여자산(비영업 — 11번 14). 국내 40곳 가운데 18곳이 행 없는 계정으로 남겼다
    25: (False, ("ifrs-full_NoncurrentRecognisedAssetsDefinedBenefitPlan",), ("순확정급여자산",)),
    26: (False, ("ifrs-full_DeferredTaxAssets",), ("이연법인세자산",)),
    # 1.1.8 — FVOCI 는 채무상품 · 지분상품을 따로 잡는 회사가 있어 더한다(태그 셋)
    27: (True,  ("ifrs-full_NoncurrentFinancialAssetsMeasuredAtFairValueThrough"
                 "OtherComprehensiveIncome",
                 "ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughOtherComprehensiveIncome",
                 "ifrs-full_NoncurrentInvestmentsInEquityInstrumentsDesignatedAtFairValueThroughOtherComprehensiveIncome"),
                ("장기투자자산",)),
    28: (True,  ("ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughProfitOrLoss",
                 "dart_NonCurrentFairValueFinancialAsset",
                 "ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughProfitOrLossMandatorilyMeasuredAtFairValue",
                 "ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughProfitOrLossDesignatedUponInitialRecognition"),   # 2026-12-03: 아세아시멘트 FY2023 623억
                ()),
    # 1.1.8 — 29 기타금융자산(비유동 · 비영업 — 11번 15). 국내 40곳 가운데 28곳이 행 없는 계정으로 남겼다 · 장기대여금
    29: (True,  ("ifrs-full_OtherNoncurrentFinancialAssets", "dart_LongTermLoansNet",
                 "ifrs-full_NoncurrentFinancialAssetsAtAmortisedCost"), ()),   # 2026-12-03 결함 17: 상각후원가 비유동 금융자산
    30: (True,  ("ifrs-full_NoncurrentReceivables",
                 "ifrs-full_OtherNoncurrentReceivables", "ifrs-full_NoncurrentTradeReceivables",   # 1.1.8 — 기타 · 장기매출채권
                 "dart_LongTermTradeAndOtherNonCurrentReceivablesGross"), ()),   # 2026-12-03: 아세아시멘트 FY2023
    31: (False, ("ifrs-full_OtherNoncurrentAssets",), ("기타 비유동 자산",)),
    32: (False, ("ifrs-full_NoncurrentAssets",), ("비유동자산",)),
    33: (False, ("ifrs-full_Assets",), ("자산총계",)),
    # 2026-12-03 결함 17: 아세아시멘트는 「유동 매입채무」를 `…ToTradeSuppliers`(FY2024~), 「단기매입채무」를 `dart_ShortTermTradePayables`(FY2023)로 냈다.
    # 표에 없어 34 가 네 열 모두 비었다
    34: (False, ("ifrs-full_TradeAndOtherCurrentPayables",
                 "ifrs-full_TradeAndOtherCurrentPayablesToTradeSuppliers",
                 "dart_ShortTermTradePayables"),
                ("매입채무", "매입채무및기타채무")),
    35: (False, ("ifrs-full_OtherCurrentFinancialLiabilities",),
                ("기타 유동 금융부채",)),
    37: (False, ("ifrs-full_ShorttermBorrowings",), ("단기차입금",)),
    # 유동성장기차입금 + 유동성사채를 합산한다(펄어비스 FY2024). 둘을 합친 표준 태그가
    # 있으면 그것만 쓴다(`_총계우선`) — 셋을 다 더하면 이중계상이다.
    # 유동성사채의 표준 태그(`…CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued`)도 합산한다 —
    # 실측(NAVER 2026 반기): 이 태그가 표에 없어 유동성사채 3,028억이 38 에서 빠지고 행 없는 계정으로만 남았다.
    # S7-10 — 유동성 전환사채 · 유동 지정 FVPL(유동 RCPS · CB)도 이자부부채다 — 유동 구획의 D 줄인 여기에 합산한다(비유동은 110)
    38: (True,  ("ifrs-full_CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
                 "ifrs-full_CurrentPortionOfLongtermBorrowings", "dart_CurrentPortionOfBonds",
                 "ifrs-full_CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued",
                 # 2026-12-03 결함 17: 금융기관 차입금(사채 제외)의 유동분 표준 태그. 아세아시멘트 FY2024 3,782억이 빠졌다
                 "ifrs-full_CurrentLoansReceivedAndCurrentPortionOfNoncurrentLoansReceived",
                 "ifrs-full_CurrentFinancialLiabilitiesAtFairValueThroughProfitOrLossDesignatedUponInitialRecognition"),
                ("유동성장기부채", "유동성사채", "유동성전환사채", "유동성신주인수권부사채", "유동성교환사채")),
    # 1.1.8 — 36 미지급금(운전자본 — 기타 NWC). 이름은 「매입채무및기타채무」 와 겹쳐 태그로만
    36: (True,  ("ifrs-full_OtherCurrentPayables", "dart_ShortTermOtherPayables"), ()),
    39: (False, ("ifrs-full_CurrentLeaseLiabilities",), ("유동성리스부채",)),
    40: (True,  ("ifrs-full_CurrentProvisions", "ifrs-full_OtherShorttermProvisions"), ()),   # 1.1.8 — 기타 단기충당부채(16곳)
    # 같은 계정 「미지급법인세」가 해마다 다른 태그로 온다(펄어비스: FY2024·25 dart_… · 2026 반기 ifrs-full_…).
    41: (False, ("ifrs-full_CurrentTaxLiabilities", "dart_PaymentsOfIncomeTaxesPayable", "ifrs-full_CurrentTaxLiabilitiesCurrent"),
                ("당기법인세부채", "미지급법인세")),
    # 계약부채(수주업 선수금)를 합산한다 — 실측(한화에어로): 계약부채 **15.0조**
    # (연매출의 절반)가 어느 행에도 안 실려 순 WC 가 통째로 어긋났다. BA(64.1B)·
    # LMT(12.2B)의 국내판. 계약자산(7.1조)은 위 15행에 합산한다.
    43: (True,  ("ifrs-full_OtherCurrentLiabilities", "ifrs-full_ContractLiabilities",
                 "ifrs-full_CurrentContractLiabilities",
                 "ifrs-full_CurrentAdvances", "dart_ShortTermDueToCustomersForContractWork"),   # 1.1.8 — 선수금 · 초과청구공사
                ("기타 유동 부채", "계약부채", "유동계약부채")),
    44: (False, ("ifrs-full_CurrentLiabilities",), ("유동부채",)),
    45: (False, ("dart_LongTermBondsIssued", "ifrs-full_NoncurrentPortionOfNoncurrentBondsIssued",
                 "ifrs-full_BondsIssued"), ("사채",)),
    # 2026-12-03 결함 17: 금융기관 차입금(사채 제외)의 비유동분 표준 태그와 dart_ 총액 태그. 아세아시멘트 2026 반기 4,005억이 빠졌다
    46: (False, ("ifrs-full_LongtermBorrowings", "ifrs-full_NoncurrentPortionOfNoncurrentLoansReceived",
                 "dart_LongTermBorrowingsGross"), ("장기차입금",)),
    47: (False, ("ifrs-full_NoncurrentLeaseLiabilities",), ("리스부채",)),
    48: (False, ("dart_PostemploymentBenefitObligations", "ifrs-full_NoncurrentRecognisedLiabilitiesDefinedBenefitPlan",
                 "ifrs-full_RecognisedLiabilitiesDefinedBenefitPlan"), ("순확정급여부채",)),
    49: (False, ("ifrs-full_DeferredTaxLiabilities",), ("이연법인세부채",)),
    # 계정명 「기타채무」가 유동(34)과 같다 — 태그로만 잡는다.
    50: (True,  ("dart_LongTermTradeAndOtherNonCurrentPayables",
                 "dart_NoncurrentNontradePayables", "ifrs-full_NoncurrentPayables"), ("기타비유동채무",)),   # 1.1.8
    51: (False, ("ifrs-full_OtherNoncurrentPayables",), ()),                                    # 1.1.8 — 장기미지급금
    52: (False, ("ifrs-full_OtherNoncurrentFinancialLiabilities",
                 "ifrs-full_NoncurrentFinancialLiabilitiesAtFairValueThroughProfitOrLoss"),
                ("기타비유동금융부채", "장기기타금융부채")),   # 2026-12-03: 아세아시멘트 FY2023 은 표준계정코드 없이 이 이름
    # S7-10 — 전환형 · 상환형 금융부채(13번 110 — 이자부부채). CB · BW · EB · 부채로 분류된 상환(전환)우선주와 **최초 인식 때 당기손익-공정가치로
    # 지정한 금융부채**(국내 상장 초기 · 바이오 · 구조조정 회사의 RCPS · CB 가 흔히 여기) — 비유동분만 이 줄에(유동분은 38 — 아래). 종전에는 지정 FVPL 이
    # 52(기타금융부채 — D 밖)로 가서 D/E 와 브리지가 같이 과소였다. 「사채」(45)에 이미 든 몫은 계정명이 달라 겹치지 않는다
    #   **비유동만 싣는다** — 이 줄은 13번 비유동부채 구획(합계 54 의 범위)에 있다. 유동분(유동성전환사채 · 유동 지정 FVPL)은 38 에 합산한다
    110: (True, ("ifrs-full_NoncurrentFinancialLiabilitiesAtFairValueThroughProfitOrLoss"
                 "DesignatedUponInitialRecognition",),
                ("전환사채", "신주인수권부사채", "교환사채",
                 "상환전환우선주부채", "전환상환우선주부채", "상환우선주부채", "상환전환우선주", "전환상환우선주")),
    # 111 기타 이자부부채 — 이름이 분명한 이자부 장기미지급금만. 기타금융부채의 이자부 몫은 주석으로 갈라 사람이 옮긴다
    111: (True, (), ("장기미지급금(금융)", "금융리스미지급금", "이자부장기미지급금")),
    # 1.1.8 — 비유동 충당부채 · 장기선수금 · 장기종업원급여는 13번에 줄이 없어 기타비유동부채(브리지 밖)에 더한다(국내 40곳 가운데 13 · 12 · 8 · 4곳)
    53: (True,  ("ifrs-full_OtherNoncurrentLiabilities", "ifrs-full_NoncurrentProvisions", "ifrs-full_OtherLongtermProvisions",
                 "ifrs-full_NoncurrentAdvances", "ifrs-full_NoncurrentProvisionsForEmployeeBenefits"), ("기타 비유동 부채",)),
    54: (False, ("ifrs-full_NoncurrentLiabilities",), ("비유동부채",)),
    55: (False, ("ifrs-full_Liabilities",), ("부채총계",)),
    # **56 은 자본총계가 아니라 지배기업소유주지분이다** — 스캐폴드가 58=56+57 로
    # 자본총계를 만든다. 여기에 `ifrs-full_Equity`(자본총계)를 넣으면 **비지배지분이
    # 두 번 더해진다.** 실측(한화오션 2026 반기)에서 잡혔다.
    56: (False, ("ifrs-full_EquityAttributableToOwnersOfParent",),
                ("지배기업의 소유주에게 귀속되는 자본", "지배기업소유주지분",
                 "지배기업의 소유주지분", "지배주주지분")),
    57: (False, ("ifrs-full_NoncontrollingInterests",), ("비지배지분",)),
    58: (False, ("ifrs-full_Equity",), ("자본총계",)),
    59: (False, ("ifrs-full_EquityAndLiabilities",), ("부채와자본총계", "자본과부채총계",
                                                     "부채와 자본총계", "자본과 부채총계")),
    62: (False, ("ifrs-full_Revenue",), ("매출액", "수익(매출액)", "영업수익", "매출")),
    63: (False, ("ifrs-full_CostOfSales",), ("매출원가",)),
    65: (False, ("dart_TotalSellingGeneralAdministrativeExpenses",),
                ("판매비와관리비",)),
    66: (False, ("dart_OperatingIncomeLoss", "ifrs-full_ProfitLossFromOperatingActivities"),
                ("영업이익", "영업이익(손실)", "영업손실", "영업손익")),
    67: (False, ("ifrs-full_FinanceIncome",), ("금융수익",)),
    68: (False, ("ifrs-full_FinanceCosts",), ("금융비용",)),
    # 2026-12-03 제일기획 11차 1번: 관계기업만 공시하는 태그(「관계기업투자손익」)를 못 물어 69 가 「줄 없음」 0 이 됐다. 관계기업만 · 공동기업만
    # 태그를 뒤에 둔다(첫 태그가 이긴다). 둘이 따로 공시된 회사는 하나만 실리고 나머지는 영업외 소계대조 후보에 이름으로 나온다
    69: (False, ("dart_ProfitsOfAssociatesAndJointVenturesAccountedForUsingEquityMethod",
                 "ifrs-full_ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsing"
                 "EquityMethod",
                 "ifrs-full_ShareOfProfitLossOfAssociatesAccountedForUsingEquityMethod",
                 "ifrs-full_ShareOfProfitLossOfJointVenturesAccountedForUsingEquityMethod"),
                ("지분법손익", "지분법이익", "지분법손익(손실)", "관계기업투자손익", "관계기업투자손익(손실)", "지분법투자손익")),
    70: (False, ("dart_NonOperatingProfitLoss",), ("기타손익", "기타영업외손익")),
    71: (False, ("ifrs-full_ProfitLossBeforeTax",), ("법인세비용차감전순이익",)),
    72: (False, ("ifrs-full_IncomeTaxExpenseContinuingOperations",), ("법인세 비용",)),
    73: (False, ("ifrs-full_ProfitLoss",), ("당기순이익", "당기순이익(손실)")),
    74: (False, ("ifrs-full_ProfitLossAttributableToOwnersOfParent",),
                ("지배기업의 소유주에게 귀속되는 당기순이익(손실)", "지배기업소유주지분순이익")),
}
# 현금흐름표(CF)에서 오는 행 — 부호가 뒤집혀 오는 것이 있어 따로 둔다
CF표 = {
    77: (False, ("ifrs-full_AdjustmentsForDepreciationExpense", "ifrs-full_DepreciationExpense",
                 "ifrs-full_DepreciationAndAmortisationExpense"), ("감가상각비",)),
    78: (False, ("ifrs-full_AdjustmentsForAmortisationExpense", "ifrs-full_AmortisationExpense"),
                ("무형자산상각비",)),
    79: (False, ("ifrs-full_CashFlowsFromUsedInOperatingActivities",), ("영업활동현금흐름",)),
    80: (False, ("ifrs-full_PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvesting"
                 "Activities",), ("유형자산의 취득", "유형자산의취득")),
    81: (False, ("ifrs-full_PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities",),
                ("무형자산의 취득", "무형자산의취득")),
    82: (False, ("ifrs-full_CashFlowsFromUsedInInvestingActivities",), ("투자활동현금흐름",)),
    83: (False, ("ifrs-full_CashFlowsFromUsedInFinancingActivities",), ("재무활동현금흐름",)),
}

# **합산 행에서 총계 태그가 보이면 그것만 쓴다** — 부분까지 더하면 이중계상이다.
_총계우선 = {38: "ifrs-full_CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings"}

# **행에 보태는 흔한 확장 태그** — 그 행의 주 태그와 따로 공시되는 같은 성격의 줄(2026-10-16, S1 리뷰).
# 실측(SK하이닉스 2026 반기): `dart_CurrentNontradePayables`(기타지급채무 11.8조)가 어느 행에도 안 실려
# 「행 없는 계정」으로만 남았다. 35(기타지급채무 유동)는 운전자본 자리라 미지급금 성격 줄을 여기에 더한다.
# 35 → 37 이동 판정(차입 성격 계정명)은 주 태그 줄로만 한다 — 보탬 줄은 이름이 「미지급금 · 기타지급채무」다.
_보탬 = {35: ("dart_CurrentNontradePayables",)}

# **70(기타영업외손익)의 주 태그는 회사마다 범위가 다르다** (2026-11-30, 회차 시험 결함 24).
# `dart_NonOperatingProfitLoss` 를 영업외 총액(금융수익 · 금융비용 · 지분법손익 포함)으로 쓰는 회사와
# 기타수익 − 기타비용만 담는 회사가 섞여 있다. 총액으로 쓴 열에서 그대로 70 에 두면 67 · 68 · 69 와 겹친다.
# 어느 쪽인지는 그 열의 「법인세차감전 − 영업이익」 과 맞대어 가린다(조립의 「70 영업외 총액」 구획).
_영업외총액태그 = "dart_NonOperatingProfitLoss"
# 70 을 채울 줄이 없을 때 보는 기타수익 · 기타비용 짝(수익 태그, 비용 태그). 회사에 따라 `dart_NonOperatingIncome` · `dart_NonOperatingExpense` 가
# 금융수익 · 금융비용까지 품은 영업외수익 · 영업외비용 총액이기도 해서, 태그만으로는 붓지 않는다. 짝의 차(수익 − 비용)를 넣었을 때
# 「영업이익 + 67 − 68 + 69 + 70 = 법인세차감전」 이 닫히는 열에서만 70 에 둔다(조립의 「70 빈 열」 구획).
_기타손익짝 = (("dart_OtherGains", "dart_OtherLosses"), ("dart_NonOperatingIncome", "dart_NonOperatingExpense"))
_영업외대조이름 = "영업이익 + 금융수익 − 금융비용 + 지분법손익 + 기타영업외손익 = 법인세차감전"

# **스캐폴드에서 수식인 행** — 값을 붓지 않는다. `검산행` 으로만 내고 행 합과 맞댄다.
# (33·55·66 은 종전대로 `원천` 에 남긴다 — 대조·검사 도구가 그 키를 읽는다.)
수식칸 = (16, 32, 44, 54, 58, 59, 73)

# 소계 = 구성 행 합 (스캐폴드 수식과 같은 범위)
소계구성 = {16: range(7, 16), 32: range(17, 32), 44: range(34, 44), 54: list(range(45, 54)) + [110, 111]}   # 110 · 111 — 비유동 구획(S7-10)

# 13번 원천 시트의 줄 이름 — 스캐폴드의 라벨(H-0nn)과 같은 말이다. 계정 표가 이 사전으로 계정을 부르면
# 이름이 빠진 줄은 표에서 조용히 빠진다(실측: 미지급금 6.05조 원이 운전자본 계정 표에서 빠졌다 — 2026-10-22). 줄을 더하면 이름도 더한다.
행이름 = {
    7: "현금및현금성자산", 8: "단기금융상품", 9: "단기투자자산", 10: "매출채권",
    11: "재고자산", 12: "당기법인세자산", 13: "기타금융자산(유동·FVPL 포함)",
    14: "기타수취채권(유동)",                                # 14 · 23 · 25 · 29 · 36 · 42 · 51 — 이 도구가 태그로 채우지 않는 줄도 이름은 둔다
    15: "기타유동자산", 16: "유동자산 합계", 17: "유형자산",
    18: "무형자산", 19: "사용권자산", 20: "관계기업·공동기업투자", 21: "투자부동산",
    22: "장기금융상품", 23: "장기투자자산", 24: "영업권", 25: "종업원급여자산", 26: "이연법인세자산", 27: "FVOCI 금융자산",
    28: "FVPL 금융자산(비유동)", 29: "기타금융자산(비유동)", 30: "기타수취채권(비유동)", 31: "기타비유동자산",
    32: "비유동자산 합계", 33: "자산총계",
    34: "매입채무", 35: "기타지급채무(유동)", 36: "미지급금", 37: "단기차입금", 38: "유동성장기부채",
    39: "리스부채(유동)", 40: "충당부채(유동)", 41: "당기법인세부채", 42: "기타금융부채(유동)", 43: "기타유동부채",
    44: "유동부채 합계", 45: "사채",
    46: "장기차입금", 47: "리스부채(비유동)", 48: "순확정급여부채", 49: "이연법인세부채",
    50: "기타지급채무(비유동)", 51: "장기미지급금", 52: "기타금융부채(비유동)", 110: "전환형 · 상환형 금융부채", 111: "기타 이자부부채",
    53: "기타비유동부채", 54: "비유동부채 합계", 55: "부채총계",
    56: "지배기업소유주지분", 57: "비지배지분", 58: "자본총계", 59: "부채와자본총계",
    62: "매출액", 63: "매출원가", 65: "판매비와관리비", 66: "영업이익",
    67: "금융수익", 68: "금융비용", 69: "지분법손익", 70: "기타영업외손익",
    71: "법인세비용차감전순이익", 72: "법인세비용", 73: "당기순이익",
    74: "지배기업소유주 귀속 순이익", 75: "이자비용(단독)",
    77: "감가상각비", 78: "무형자산상각비", 79: "영업활동현금흐름", 80: "유형자산 취득",
    81: "무형자산 취득", 82: "투자활동현금흐름", 83: "재무활동현금흐름",
}

필수 = (7, 10, 17, 33, 34, 55, 56, 62, 63, 66, 72, 77, 80)

# **태그와 계정명이 어긋나는지 본다.** 태그의 뜻과 이름의 뜻이 반대면 알린다.
_어긋남표 = (("Receivable", ("차입금", "부채", "채무")),
          ("Payable", ("채권", "자산")),
          ("Asset", ("부채", "채무", "차입금")),
          ("Liabilit", ("자산", "채권")))

# ── 영업수익/영업비용 단일 표시 ────────────────────────────────────────────
# 국내 게임·플랫폼사는 손익을 기능별(매출원가·판관비)로 나누지 않고
# 「영업수익 − 영업비용 = 영업이익」 한 줄로 낸다. 실측(펄어비스 2017~2025 전부).
# 2017~2023 은 영업비용 **총액**이 `dart_TotalSellingGeneralAdministrativeExpenses`(판관비 태그)에
# 「영업비용」 이름으로 붙어 온다 — 태그만 보면 판관비로 읽힌다. 2024~ 는 `ifrs-full_OperatingExpense`.
_영업비용태그 = ("ifrs-full_OperatingExpense",)
_영업비용이름 = ("영업비용", "영업비용합계", "영업비용 합계")
단일표시경로 = {
    "총액65_원가0":   "65 에 영업비용 총액, 63 은 0 — 스캐폴드 64=62−63·66=64−65 가 공시 영업이익과 맞는다. "
                    "**63=0 은 원가가 0 이라는 뜻이 아니라 기능별 분리 공시가 없다는 뜻**이다(원가율 해석 불가)",
    "총액65_원가비움": "65 에 영업비용 총액, 63 은 빈칸 — 13번 111행 미입력으로 세이니 G63 에 「확인 불가(항목 부재 — "
                    "단일 표시)」를 적어야 통과한다",
    "안붓기":         "63·65 둘 다 비운다 — 성격별 비용 주석으로 나눠 사람이 붓는다. 66 은 공시값을 그대로 둔다",
}
단일표시기본 = "총액65_원가0"


def _금액(it, 칸):
    s = ("%s" % (it.get(칸) or "")).replace(",", "").strip()
    if not s or s in ("-", "--"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _비용표시(항목들, 칸, 폴백칸=None):
    """한 열의 손익이 단일 표시인지 본다. → (단일이냐, 영업비용 총액, 근거 문자열)."""
    원가, 총액, 근거 = False, None, None
    for it in 항목들 or []:
        if (it.get("sj_div") or "").strip() not in ("IS", "CIS"):
            continue
        tid = (it.get("account_id") or "").strip()
        nm = (it.get("account_nm") or "").strip()
        if tid == "ifrs-full_CostOfSales" or nm in ("매출원가",):
            원가 = True
        if 총액 is None and (tid in _영업비용태그 or nm in _영업비용이름
                            or (tid == "dart_TotalSellingGeneralAdministrativeExpenses"
                                and "영업비용" in nm and "판매" not in nm)):
            v = _금액(it, 칸)
            if v is None and 폴백칸:
                v = _금액(it, 폴백칸)
            if v is not None:
                총액, 근거 = v, "%s (%s)" % (tid or "태그없음", nm)
    return (총액 is not None and not 원가), 총액, 근거


_구획태그 = {"ifrs-full_CurrentAssets": 16, "ifrs-full_NoncurrentAssets": 32,
           "ifrs-full_CurrentLiabilities": 44, "ifrs-full_NoncurrentLiabilities": 54}
_구획이름 = {"유동자산": 16, "비유동자산": 32, "유동부채": 44, "비유동부채": 54}
_구획끝태그 = ("ifrs-full_Assets", "ifrs-full_Liabilities", "ifrs-full_Equity", "ifrs-full_EquityAndLiabilities",
          "ifrs-full_EquityAttributableToOwnersOfParent")


# ── 뒤 해 보고서의 전기 비교값 (2026-12-03 · 5차 회차 결함 10) ─────────────────────────────────────
# 회사가 표시를 바꾸면(예: 따로 표시하던 물류원가를 판관비에 합침) 원 보고서의 값과 뒤 해 보고서의 전기 비교값이 갈린다. 뒤 해 비교값이
# 재분류를 반영한 값이고, 뒤 해 · 기준일 열과 같은 표시다. 연간 열 y 는 y+1 사업보고서의 `frmtrm_amount` 를 먼저 쓴다.
# 줄마다 섞으면 재분류된 줄이 두 번 실리므로 재무제표 단위(재무상태표 · 손익 · 현금흐름)로 고른다. 뒤 해 보고서에 그 재무제표의 비교값이
# 하나도 없으면 원 보고서를 쓴다. 반기 · 분기 보고서의 전기말 비교값은 요약 표시라 줄이 빠질 수 있어 여기서 쓰지 않는다(2026-09-13 45행 사채 결함).
_비교묶음 = (("재무상태표", ("BS",)), ("손익", ("IS", "CIS")), ("현금흐름", ("CF",)))


def _보고서표지(항목들, 해):
    접수 = next(((it.get("rcept_no") or "").strip() for it in 항목들 or [] if (it.get("rcept_no") or "").strip()), "")
    return "사업%d%s" % (해, " %s" % 접수 if 접수 else "")


def _반올림배수():
    """`dart_원천문턱.json` 재분류반올림배수. 파일이 없거나 칸이 없으면 5."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json"), encoding="utf-8"))
        return float(d["재분류반올림배수"]["값"])
    except Exception:                                          # noqa: BLE001
        return 5.0


def _재분류있나(원줄, 뒤줄):
    """원 보고서의 한 재무제표 줄들과 뒤 해 보고서의 같은 재무제표 전기 비교값 줄들이 반올림 밖에서 다른가. 반환: (다름, 까닭 글).
    반올림 단위는 뒤 해 비교값에서 읽는다(모든 값이 1,000,000 · 1,000 의 배수인가, 표시 단위가 백만원 · 천원으로 바뀐 회사).
    허용폭 = 단위 × 재분류반올림배수(합계 줄은 끝수 맞춤으로 단위보다 조금 더 벌어진다).
    줄 이름 · 태그는 해마다 바뀌고 한 보고서 안에서 겹치기도 해서 금액으로 맞춘다. 금액이 같은 줄끼리 서로 지우고, 양쪽에
    허용폭보다 큰 줄이 남으면 다름이다(재분류는 금액을 한 줄에서 다른 줄로 옮기므로 양쪽 금액 모음이 달라진다).
    한 줄을 유동 · 비유동으로 가르기만 한 표시 변경도 여기서는 다름으로 나온다. 13번 행 값이 실제로 바뀌는지는 `_뒤해되돌림` 이 본다.
    반환: (다름, 까닭 글 목록, 허용폭)"""
    def 주당(it):
        return "PerShare" in (it.get("account_id") or "") or "주당" in (it.get("account_nm") or "")
    뒤값 = [(it, _금액(it, "frmtrm_amount")) for it in 뒤줄 if not 주당(it)]     # 주당이익은 원 단위라 뺀다
    원값 = [(it, _금액(it, "thstrm_amount")) for it in 원줄 if not 주당(it)]
    수 = [abs(v) for _it, v in 뒤값 if v]
    단위 = next((u for u in (1e6, 1e3) if 수 and all(abs(x / u - round(x / u)) < 1e-9 for x in 수)), 1.0)
    폭 = 단위 * _반올림배수()

    def 이름(it):
        return re.sub(r"\s|\(.*?\)", "", (it.get("account_nm") or ""))
    a = [(이름(it), v) for it, v in 원값 if v is not None and abs(v) > 폭]
    b = [(이름(it), v) for it, v in 뒤값 if v is not None and abs(v) > 폭]

    남a = []
    for nm, x in sorted(a, key=lambda t: -abs(t[1])):    # 금액이 같은 줄끼리 지운다(이름이 같은 줄 먼저)
        후보 = [i for i, (_n, y) in enumerate(b) if abs(x - y) <= 폭]
        if 후보:
            b.pop(next((i for i in 후보 if b[i][0] == nm), 후보[0]))
        else:
            남a.append((nm, x))
    a = 남a
    다른 = []
    for nm, x in a:                                     # 남은 줄은 이름이 같은 줄끼리 보여 준다
        k = next((i for i, (n, _y) in enumerate(b) if n == nm), None)
        y = b.pop(k)[1] if k is not None else None
        다른.append("%s %s 에서 %s" % (nm, "{:,.0f}".format(x), "{:,.0f}".format(y) if y is not None else "없음"))
    다른.extend("%s 없음 에서 %s" % (nm, "{:,.0f}".format(y)) for nm, y in b)
    return bool(다른), 다른, 폭


def _이름바뀜(원줄, 뒤줄):
    """12차 한섬 Q9. 원 보고서 줄과 뒤 해 비교값 줄 가운데 금액이 같고(허용폭 안) 이름이 다른 짝 [(원 이름, 뒤 이름, 금액)].
    `_재분류있나` 는 금액으로만 지워 이 짝을 같음으로 본다. 이름이 바뀌면 13번 다른 행으로 갈 수 있다(기타채무가 기타유동금융부채로)."""
    def 주당(it):
        return "PerShare" in (it.get("account_id") or "") or "주당" in (it.get("account_nm") or "")
    뒤값 = [(it, _금액(it, "frmtrm_amount")) for it in 뒤줄 if not 주당(it)]
    원값 = [(it, _금액(it, "thstrm_amount")) for it in 원줄 if not 주당(it)]
    수 = [abs(v) for _it, v in 뒤값 if v]
    단위 = next((u for u in (1e6, 1e3) if 수 and all(abs(x / u - round(x / u)) < 1e-9 for x in 수)), 1.0)
    폭 = 단위 * _반올림배수()

    def 이름(it):
        return re.sub(r"\s|\(.*?\)", "", (it.get("account_nm") or ""))
    a = [(이름(it), v) for it, v in 원값 if v is not None and abs(v) > 폭]
    b = [(이름(it), v) for it, v in 뒤값 if v is not None and abs(v) > 폭]
    이름들b = {n for n, _v in b}
    낸 = []
    for nm, x in sorted(a, key=lambda t: -abs(t[1])):
        후보 = [i for i, (_n, y) in enumerate(b) if abs(x - y) <= 폭]
        if not 후보:
            continue
        k = next((i for i in 후보 if b[i][0] == nm), 후보[0])
        if b[k][0] != nm and nm not in 이름들b:
            낸.append((nm, b[k][0], x))
        b.pop(k)
    return 낸, 폭


def _뒤해비교(연간, 제외해=(), 되돌릴=(), 이름대조=False):
    """{해: (항목들, {묶음: 출처 글}, {묶음: 다른 줄 목록})}. 뒤 해 사업보고서가 있고 그 비교값이 원 보고서와 반올림 밖에서 다른(재분류 · 재작성) 해만 낸다.
    항목들은 원 보고서의 줄을, 다른 재무제표만 뒤 해 비교값으로 바꾼 목록이다(뒤 해 줄의 사본에 `thstrm_amount` = 그 줄의 `frmtrm_amount`).
    반올림 안에서 같은 재무제표는 원 보고서 값 그대로다(표시 단위가 천원 · 백만원으로 바뀐 회사에서 원 단위 값을 잃지 않게).
    제외해 = 바꾸지도, 뒤 해로 쓰지도 않을 해(신고서 · 분할회사 주석에서 보탠 해, 보고실체가 다를 수 있다).
    되돌릴 = 원 보고서 값으로 둘 (해, 묶음), 줄은 달라도 13번 행 값이 반올림 안에서 같은 경우(`_뒤해되돌림`).
    넷째 칸 {묶음: 허용폭} 은 `_뒤해되돌림` 이 쓴다."""
    낸 = {}
    for y in sorted(연간):
        뒤 = 연간.get(y + 1)
        if not 뒤 or y in 제외해 or (y + 1) in 제외해 or not 연간.get(y):
            continue
        새, 출처, 다른표, 폭표, 바꿈 = [], {}, {}, {}, False
        for 묶, sjs in _비교묶음:
            뒤줄 = [it for it in 뒤 if (it.get("sj_div") or "").strip() in sjs]
            원줄 = [it for it in 연간[y] if (it.get("sj_div") or "").strip() in sjs]
            다름, 다른, 폭 = (_재분류있나(원줄, 뒤줄) if any(_금액(it, "frmtrm_amount") is not None for it in 뒤줄) else (False, [], 0.0))
            if 이름대조 and not 다름 and any(_금액(it, "frmtrm_amount") is not None for it in 뒤줄):
                짝, 폭 = _이름바뀜(원줄, 뒤줄)                    # 12차 한섬 Q9. 견줌용(값을 바꾸는 판에는 쓰지 않는다)
                다름, 다른 = bool(짝), ["%s 에서 %s(금액 같음 %s)" % (p, q, "{:,.0f}".format(v)) for p, q, v in 짝]
            if 다름 and (y, 묶) not in 되돌릴:
                for it in 뒤줄:
                    c = dict(it)
                    c["thstrm_amount"] = it.get("frmtrm_amount")
                    c["thstrm_add_amount"] = None
                    새.append(c)
                출처[묶] = "%s 전기 비교값(재분류 반영)" % _보고서표지(뒤, y + 1)
                다른표[묶] = 다른
                폭표[묶] = 폭
                바꿈 = True
            else:
                새.extend(원줄)
                출처[묶] = "%s 당기%s" % (_보고서표지(연간[y], y), "" if not 뒤줄 else
                                         ("(뒤 해 비교값과 줄 표시는 다르나 13번 행 값은 반올림 안에서 같음)" if 다름 else "(뒤 해 비교값과 반올림 안에서 같음)"))
        새.extend(it for it in 연간[y] if (it.get("sj_div") or "").strip() not in ("BS", "IS", "CIS", "CF"))
        if 바꿈:
            낸[y] = (새, 출처, 다른표, 폭표)
    return 낸


def _행묶음(k):
    """13번 원천 번호에서 재무제표 묶음 이름을 낸다(`_비교묶음`)."""
    n = int(k) if str(k).isdigit() else 0
    return "손익" if 62 <= n <= 75 else ("현금흐름" if 76 <= n <= 83 else "재무상태표")


def _뒤해되돌림(비교, 원, 뒤, 열해):
    """뒤 해 비교값으로 바꾼 (해, 묶음) 가운데 13번 행 값이 원 보고서로 조립한 값과 허용폭 안에서 모두 같은 것. 반환: 되돌릴 집합.
    원 · 뒤 = 두 원천으로 조립한 `원천` {번호: [열 값]}, 열해 = 열마다 연간 해(연간 열이 아니면 None).
    줄 이름만 바뀌었거나 한 줄을 유동 · 비유동으로 가르기만 한 표시 변경은 원 보고서 값(원 단위)을 지킨다."""
    되돌릴 = set()
    for i, y in enumerate(열해):
        if y is None or y not in 비교:
            continue
        for 묶, 폭 in 비교[y][3].items():
            움직임 = False
            for k in set(원) | set(뒤):
                if _행묶음(k) != 묶:
                    continue
                a, b = (원.get(k) or [None] * len(열해))[i], (뒤.get(k) or [None] * len(열해))[i]
                if (a is None) != (b is None) and abs(a or b or 0.0) > 폭 or (a is not None and b is not None and abs(a - b) > 폭):
                    움직임 = True
                    break
            if not 움직임:
                되돌릴.add((y, 묶))
    return 되돌릴


# 영업이익 항등식의 차를 설명하는 줄을 고를 때 빼는 손익 줄(합계 · 포괄 · 주당 · 순이익 줄은 영업비용이 아니다)
_차설명제외 = re.compile(r"총이익|포괄|주당|순이익|순손익|법인세|영업이익|영업손익|영업손실")


def _차설명(흐원천, 쓴항목, 차):
    """「매출 − 매출원가 − 판관비 ≠ 영업이익」 의 차와 금액이 같은, 어느 행도 안 읽은 손익 줄 이름 목록(판관비 밖에 따로 표시된 영업비용 · 영업수익 줄)."""
    흐항목, 흐칸, 흐폴백 = 흐원천
    낸 = []
    for it in 흐항목 or []:
        if (it.get("sj_div") or "").strip() not in ("IS", "CIS") or id(it) in 쓴항목:
            continue
        tid, nm = (it.get("account_id") or "").strip(), (it.get("account_nm") or "").strip()
        if _차설명제외.search(nm) or "Comprehensive" in tid or "EarningsPerShare" in tid or "GrossProfit" in tid:
            continue
        v = _금액(it, 흐칸)
        if v is None and 흐폴백:
            v = _금액(it, 흐폴백)
        if v is not None and abs(abs(v) - abs(차)) < 1:
            낸.append(nm or tid)
    return list(dict.fromkeys(낸))


def _안읽은줄(원천쌍, 쓴항목, 자본구성):
    """한 열의 첫 잔액 원천에서 어느 행도 안 읽어 간 BS 줄. [{구획, 계정명, 태그, 금액}].

    구획은 공시 순서(`ord`)에서 바로 앞의 소계 줄(유동자산 · 비유동자산 · 유동부채 · 비유동부채)이다. 총계 줄을 만나면 끊는다."""
    항목들, 칸 = 원천쌍
    줄 = [it for it in 항목들 or [] if (it.get("sj_div") or "").strip() == "BS"]
    try:
        줄.sort(key=lambda it: int(it.get("ord") or 0))
    except (TypeError, ValueError):
        pass
    구획, 낸 = None, []
    for it in 줄:
        tid = (it.get("account_id") or "").strip()
        nm = (it.get("account_nm") or "").strip()
        nm0 = nm.replace(" ", "")
        if tid in _구획태그 or nm0 in _구획이름:
            구획 = _구획태그.get(tid) or _구획이름.get(nm0)
            continue
        if tid in _구획끝태그 or nm0 in ("자산총계", "부채총계", "자본총계", "부채와자본총계", "자본과부채총계"):
            구획 = None
            continue
        if id(it) in 쓴항목 or any(w in tid for w in 자본구성):
            continue
        v = _금액(it, 칸)
        if v:
            낸.append({"구획": 구획, "계정명": nm, "태그": "" if tid.startswith("-") else tid, "금액": v, "id": id(it)})
    return 낸


def _경고설정():
    """`dart_원천문턱.json` 의 (문턱, 낱말). 파일이 없으면 문턱 0(크기와 무관하게 다 경고)으로 둔다."""
    길 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json")
    기본낱말 = {"태그": ["Loan", "Borrowing", "Bond", "Debenture", "Lease", "TradePayable", "TradeSuppliers", "TradeAndOther"],
             "태그제외": ["Receivable", "Asset"], "이름": ["차입", "사채", "리스", "매입채무"], "이름제외": ["채권", "자산"]}
    try:
        d = json.load(io.open(길, encoding="utf-8"))
    except Exception:                                          # noqa: BLE001
        return 0.0, 기본낱말
    return float(d["빠진이자부경고"]["값"]), (d.get("빠진이자부낱말") or 기본낱말)


자동배치표지 = "자동 배치, 소비처 미확인"     # 자체검사 ㉑ 이 이 글로 물음을 짚는다(글을 바꾸면 자체검사의 같은 글도 바꾼다)


def _자동소비처설정():
    """`dart_원천문턱.json` 「구획자동배치」.「소비처」 의 {"보류": [분류 낱말], "짝": {비유동 행: 유동 행}}. 없으면 빈 것(보류 없음 · 짝 없음)."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json"), encoding="utf-8"))
        s = (d.get("구획자동배치") or {}).get("소비처") or {}
        return {"보류": list((s.get("보류") or {}).get("값") or []),
                "짝": {int(k): int(v) for k, v in ((s.get("비유동짝") or {}).get("값") or {}).items()}}
    except Exception:                                          # noqa: BLE001
        return {"보류": [], "짝": {}}


def _구획자동설정():
    """`dart_원천문턱.json` 「구획자동배치」 의 {구획 글: {기본행, 규칙}}. 파일이나 묶음이 없으면 {} (자동 배치를 안 한다)."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json"), encoding="utf-8"))
        return dict((d.get("구획자동배치") or {}).get("구획") or {})
    except Exception:                                          # noqa: BLE001
        return {}


def _이자부낱말(y, 낱말):
    tid, nm = y["태그"], y["계정명"]
    태그걸림 = any(w in tid for w in 낱말.get("태그", [])) and not any(w in tid for w in 낱말.get("태그제외", []))
    이름걸림 = any(w in nm for w in 낱말.get("이름", [])) and not any(w in nm for w in 낱말.get("이름제외", []))
    return 태그걸림 or 이름걸림


def 조립(열원천, 단일표시=단일표시기본, 열이름=None, 보충=None, 줄없음채움=True):
    """`열원천` 은 실적 열 각각의 (잔액 원천들, 흐름 원천) 이다.

    잔액 원천들 — `[(항목들, 금액칸), …]` **앞에서부터** 본다. 앞 원천에 그 행이 없거나 값이
    비면 다음 원천으로 간다(2026-09-13 — 45행 FY2025 가 반기 전기말에 줄이 없어 비던 자리).
    흐름 원천 — `(항목들, 금액칸, 폴백칸)`.
    보충 — `보충(원천, 태그, 열이름)` → (원천근거, 주의, 채운 행). 소계 대조 앞에 부른다(주석 표 보충 · `주석보충`).
    줄없음채움: 그 열의 재무제표에 계정 줄이 없는 행을 0 으로 둔다(`줄없음`). 앵커 · 전년동기처럼 몇 줄만 쓰는 조립은 끈다.

    **왜 열마다 다른가 — 반기 함정.** 반기보고서의 손익·현금흐름 행은
    `thstrm_amount` 가 3개월이고 `thstrm_add_amount` 가 누계다. 실측(HMM):
    앞엣것을 읽어 반기 매출이 6.12조가 아니라 **3.40조(2분기만)** 로 조립됐다.
    게다가 반기 손익에는 전기 연간 값이 없어(`frmtrm_amount`=None) 연간 두 해는
    **앵커 시계열의 그 해 전체 재무제표**에서 받는다 — 새로 조회하지 않는다.
    """
    if 단일표시 not in 단일표시경로:
        raise ValueError("단일표시는 %s 중 하나다" % " · ".join(단일표시경로))
    열수 = len(열원천)
    열이름 = list(열이름 or ["열%d" % i for i in range(열수)])
    원천, 태그, 못찾음, 주의, 기타후보 = {}, {}, [], [], []
    쓴항목 = set()            # id(항목) — 어느 행이 읽어 간 BS 계정
    메운행 = []               # (행, 열) — 둘째 원천으로 메운 자리
    비교차이 = []             # (행, 열, 앞 원천 값, 뒤 원천 값) — 사업보고서 기말 ≠ 반기 전기말
    이동35 = None             # 35 → 37 로 보낼 차입 성격 줄(37 을 다 본 뒤 합친다)
    # 7차 회차 9번(총액 보존): 공시 줄 하나는 13번 행 하나에만 싣는다. 대한유화는 유동 차입금 총액 태그
    # (`…CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings`)에 「단기차입금」 이름을 붙여 37(이름)과 38(태그)이 같은 줄을 둘 다 읽었다.
    # 먼저 읽은 행(번호 차례)이 갖고, 뒤 행은 건너뛴다. 막은 자리는 `주의` 에 적는다. 총액을 가르는 일은 주석 차입금 명세(`주석보충`)가 한다
    # 같은 계정이 원천마다 다른 항목 · 다른 이름으로 온다(대한유화 FY2025: 사업보고서 당기말 「차입금」 · 반기 전기말 비교 「단기차입금」, 태그는 같다).
    # 한 원천에서 막힌 행이 다음 원천의 같은 줄을 집지 않게 (열, sj, 표준 태그) 열쇠로도 막는다. 표준계정코드가 없는 줄은 열쇠로 막지 않는다
    쓴주인 = {}               # id(항목) 또는 (열, sj, 태그): 그 줄을 읽은 13번 행
    막은이중 = []             # (막힌 행, 먼저 읽은 행, 계정명)
    지금열 = [None]           # 한칸 을 부르는 열 번호(열쇠의 첫 칸)

    def _줄열쇠(it):
        tid = (it.get("account_id") or "").strip()
        if not tid or tid.startswith("-") or 지금열[0] is None:
            return None
        return (지금열[0], (it.get("sj_div") or "").strip(), tid)

    쓴금액 = {}               # (열, sj, 태그): 임자가 읽은 금액

    def _남의줄(it, 행, 칸=None):
        주인 = 쓴주인.get(id(it))
        열쇠 = _줄열쇠(it)
        if 주인 is None and 열쇠 is not None:
            주인 = 쓴주인.get(열쇠)
            v = _금액(it, 칸) if (주인 is not None and 주인 != 행 and 칸) else None
            if v is not None and 쓴금액.get(열쇠) is not None and abs(v - 쓴금액[열쇠]) < 1:
                쓴항목.add(id(it))      # 다른 원천에 같은 금액으로 온 같은 줄이다(임자 행이 이미 실었다). 안 읽은 줄로 세지 않는다
        if 주인 is not None and 주인 != 행:
            막은이중.append((행, 주인, (it.get("account_nm") or it.get("account_id") or "").strip()))
            return True
        return False

    def _내줄(it, 행, v=0.0):
        쓴항목.add(id(it))
        if v is None:
            return                   # 그 원천 칸이 빈 줄(반기 전전기말 따위)은 임자를 정하지 않는다
        쓴주인.setdefault(id(it), 행)
        if _줄열쇠(it) is not None:
            쓴주인.setdefault(_줄열쇠(it), 행)
            쓴금액.setdefault(_줄열쇠(it), v)

    def 한칸(항목들, 칸, 후보태그, 후보이름, sj, 폴백칸=None, 합산=False, 행=None):
        """한 열에서 그 행의 값 하나 — (값, 태그, 계정명). 못 찾으면 (None,)*3.

        **`합산=True` 면 후보에 걸리는 것을 전부 더한다.** 15(기타유동자산+계약자산)·
        43(기타유동부채+계약부채)·20(관계기업+공동기업)이 그런 행이다.
        실측(한화오션 2026 반기): 이 갈래가 없어 15행에 계약자산만 잡히고
        **기타유동자산 1.71조**가, 43행에 계약부채만 잡히고 **기타유동부채 0.31조**가
        통째로 빠졌다. 재무상태표 소계 검산으로만 잡히는 종류다.
        같은 계정을 두 번 더하지 않도록 **계정명(없으면 태그)으로 한 번만 센다** —
        「계약자산」에 `ContractAssets` 와 `CurrentContractAssets` 가 같이 붙는 회사가 있다.
        """
        if 합산:
            총계태그 = _총계우선.get(행)
            if 총계태그 and any((it.get("account_id") or "").strip() == 총계태그
                             and (it.get("sj_div") or "").strip() in sj
                             for it in 항목들 or []):
                후보태그, 후보이름 = (총계태그,), ()
            총, 태그들, 이름들, 본것 = None, [], [], set()
            for it in 항목들 or []:
                if (it.get("sj_div") or "").strip() not in sj:
                    continue
                tid = (it.get("account_id") or "").strip()
                nm = (it.get("account_nm") or "").strip()
                if not (tid and tid in 후보태그) and nm not in 후보이름:
                    continue
                키 = nm or tid
                if 키 in 본것 or _남의줄(it, 행, 칸):
                    continue
                v = _금액(it, 칸)
                if v is None and 폴백칸:
                    v = _금액(it, 폴백칸)
                if v is None:
                    continue
                본것.add(키)
                _내줄(it, 행)
                총 = v if 총 is None else 총 + v
                태그들.append(tid or "태그없음")
                이름들.append(nm)
            if 총 is None:
                return None, None, None
            return 총, "+".join(태그들), "+".join(이름들)
        for it in 항목들 or []:
            if (it.get("sj_div") or "").strip() not in sj:
                continue
            tid = (it.get("account_id") or "").strip()
            if tid and tid in 후보태그:
                if _남의줄(it, 행, 칸):
                    continue
                v = _금액(it, 칸)
                if v is None and 폴백칸:
                    v = _금액(it, 폴백칸)
                _내줄(it, 행, v)
                return v, tid, (it.get("account_nm") or "").strip()
        for 이름 in 후보이름:
            for it in 항목들 or []:
                if (it.get("sj_div") or "").strip() not in sj:
                    continue
                if (it.get("account_nm") or "").strip() == 이름:
                    if _남의줄(it, 행, 칸):
                        continue
                    v = _금액(it, 칸)
                    if v is None and 폴백칸:
                        v = _금액(it, 폴백칸)
                    _내줄(it, 행, v)
                    return v, (it.get("account_id") or "").strip(), 이름
        return None, None, None

    for 뭉치, sj, 흐름이냐 in ((표, ("BS",), False), (표, ("IS", "CIS"), True),
                          (CF표, ("CF",), True)):
        for 행, (합산, 태그후보, 이름후보) in sorted(뭉치.items()):
            # BS 행은 잔액 갈래로, 손익·CF 행은 흐름 갈래로 — 표가 섞여 있으므로
            # 이 행이 실제로 그 sj 에서 잡히는지로 가른다
            셋, tid, nm = [], None, None
            for 열i, (잔원천들, (흐항목, 흐칸, 흐폴백)) in enumerate(열원천):
                지금열[0] = 열i
                if 흐름이냐:
                    v, t, n = 한칸(흐항목, 흐칸, 태그후보, 이름후보, sj, 흐폴백, 합산, 행)
                else:
                    # **태그로 모든 원천을 먼저 보고, 그래도 없을 때만 이름으로 본다.**
                    # 앞 원천에서 이름으로 잡으면 같은 이름의 다른 줄을 집는다 — 실측(삼성바이오
                    # FY2025 사업보고서): 유동 `CurrentBorrowings…` 줄과 비유동 `LongtermBorrowings` 줄이
                    # **둘 다 「사채」라는 이름**이라, 45행이 유동 3,197억을 잡을 뻔했다(반기 전기말에는
                    # 비유동 사채 태그 `NoncurrentPortionOfNoncurrentBondsIssued` 5,990억이 있다).
                    v, t, n = None, None, None
                    태그값 = []
                    for 순번, (잔항목, 잔칸) in enumerate(잔원천들):
                        v2, t2, n2 = 한칸(잔항목, 잔칸, 태그후보, (), sj, None, 합산, 행)
                        태그값.append(v2)
                        t, n = t or t2, n or n2
                        if v is None and v2 is not None:
                            v = v2
                            if 순번 > 0:
                                메운행.append((행, 열i))
                    if v is None and 이름후보:
                        for 순번, (잔항목, 잔칸) in enumerate(잔원천들):
                            v2, t2, n2 = 한칸(잔항목, 잔칸, (), 이름후보, sj, None, 합산, 행)
                            t, n = t or t2, n or n2
                            if v2 is not None:
                                v = v2
                                if 순번 > 0:
                                    메운행.append((행, 열i))
                                break
                    # 사업보고서 기말과 반기 전기말 비교값이 다르면 재분류·재작성 신호다 — 적어 둔다
                    잡힌 = [x for x in 태그값 if x is not None]
                    if len(잡힌) > 1 and any(abs(x - 잡힌[0]) >= 1 for x in 잡힌[1:]):
                        비교차이.append((행, 열i, 잡힌[0], 잡힌[1]))
                셋.append(v)
                tid, nm = tid or t, nm or n
            if all(v is None for v in 셋) and tid is None:
                continue                     # 이 sj 갈래에는 그 행이 없다 — 다음 갈래로
            if str(행) in 원천 and any(v is not None for v in 원천[str(행)]):
                continue                     # 앞 갈래에서 이미 잡았다
            # **WC 자리(35)에 차입 성격 계정명이 붙으면 37(단기차입금)로 보낸다** —
            # 실측(셀트리온): 「단기금융부채」 3.5조(차입)가
            # OtherCurrentFinancialLiabilities 태그로 35 에 실려, 엔진 9번이
            # 이자부 부채를 운전자본 유출로 셌다(w13 이 연매출의 −71%). 같은
            # 태그가 한화에어로에선 소액 지급채무(46십억)라 — 태그가 아니라
            # **계정명이 성격을 가른다.**
            # **37 을 다 본 뒤에 합친다** (2026-09-13). 옛 판은 35 가 37 보다 먼저 돌아 37 자리를
            # 35 값으로 채웠고, 그러면 진짜 단기차입금 줄이 「이미 잡았다」로 건너뛰어졌다 — 실측(씨젠):
            # 사업보고서의 「기타유동금융부채 0」이 37 을 차지해 단기차입금 350억이 빠졌다.
            # **「기타…금융부채」는 보내지 않는다** (같은 날). 국내 「기타금융부채」는 미지급금·예수보증금
            # 같은 운전자본성 줄이 대부분이다 — 옛 판은 이것까지 37 로 보내면서 진짜 단기차입금을 밀어냈다
            # (실측: 현대차 반기 37행이 단기차입금 10.8조가 아니라 기타금융부채 1,657억 · 크래프톤·롯데케미칼·
            # SGC에너지·CJ프레시웨이도 같은 꼴). 셀트리온의 「단기금융부채」처럼 「기타」가 없는 이름만 보낸다.
            if 행 == 35 and ("차입" in (nm or "") or
                            ("금융부채" in (nm or "") and "기타" not in (nm or ""))):
                이동35 = (셋, tid, nm)
                continue
            원천[str(행)] = 셋
            태그[str(행)] = ["%s (%s)" % (tid or "태그없음", nm or "")]
            # ── 태그와 이름이 어긋나나 ──────────────────────────────
            for 조각, 반대말들 in _어긋남표:
                if 조각 in (tid or "") and any(w in (nm or "") for w in 반대말들):
                    주의.append(
                        "**%d행 %s — 태그와 계정명이 어긋납니다.** 태그 `%s` 에 "
                        "계정명 「%s」 가 붙어 있습니다. 공시 태깅이 틀렸을 수 있으니 "
                        "**어느 쪽이 맞는지 주석으로 확인하십시오** — 태그만 믿으면 "
                        "자산을 부채로 읽습니다"
                        % (행, 행이름.get(행, ""), tid, nm))

    if 막은이중:
        주의.append("**공시 줄 하나를 두 행에 싣지 않았습니다(총액 보존)**: %s. 이름 후보와 태그 후보가 같은 줄을 가리킨 자리입니다. "
                  "먼저 읽은 행에 두고, 가를 몫은 주석 차입금 명세로 나눕니다"
                  % " · ".join("%d 행이 읽은 「%s」 를 %d 행은 건너뜀" % (먼저, 이름, 막힌)
                               for 막힌, 먼저, 이름 in dict.fromkeys(막은이중)))
    if 이동35:
        셋35, tid35, nm35 = 이동35
        if any(x is not None for x in 셋35):
            옛37 = 원천.get("37") or [None] * 열수
            원천["37"] = [None if (a is None and b is None) else (a or 0.0) + (b or 0.0)
                        for a, b in zip(옛37, 셋35)]
            태그["37"] = (태그.get("37") or []) + ["%s (%s → 35에서 이동·합산)" % (tid35 or "태그없음", nm35 or "")]
        주의.append(
            "**35행 후보 「%s」 는 차입 성격이라 37행(단기차입금)에 합산했습니다** — "
            "운전자본이 아니라 이자부 부채입니다. 주석으로 구성(차입/파생/미지급)을 "
            "확인하십시오" % (nm35 or tid35))
    # ── 보탬 태그 — 그 행에 더한다(이미 다른 행이 읽어 간 줄은 건너뛴다) ─────────────
    주35 = list(원천.get("35") or [None] * 열수)      # 보탬 전 35 의 주 태그 값(기타유동금융부채), 아래 42 가르기에 쓴다
    보탬열 = {}                                     # 행: 보탬 줄이 실린 열 번호
    for 행, 보탬태그 in _보탬.items():
        더한 = []
        for 열i, (잔원천들, _흐) in enumerate(열원천):
            for 잔항목, 잔칸 in 잔원천들:
                후 = [it for it in (잔항목 or []) if (it.get("sj_div") or "").strip() == "BS"
                     and (it.get("account_id") or "").strip() in 보탬태그 and id(it) not in 쓴항목]
                if not 후:
                    continue
                v = sum((_금액(it, 잔칸) or 0.0) for it in 후)
                for it in 후:
                    쓴항목.add(id(it))
                if v:
                    벌 = 원천.setdefault(str(행), [None] * 열수)
                    벌[열i] = (벌[열i] or 0.0) + v
                    보탬열.setdefault(행, set()).add(열i)
                    더한.append("%s %s" % (열이름[열i], "/".join(sorted({(it.get("account_nm") or "").strip() for it in 후}))))
                break
        if 더한:
            태그.setdefault(str(행), [])
            태그[str(행)] = (태그[str(행)] or []) + ["%s (보탬 — %s)" % ("+".join(보탬태그), " · ".join(더한[:3]))]
    # ── 기타유동금융부채를 42 로 (2026-12-03 · 5차 결함 11) ─────────────────────────────────
    # 35 의 주 태그(`OtherCurrentFinancialLiabilities` 「기타 유동 금융부채」)는 기타지급채무 · 미지급금 줄을 따로 표시하지 않는 회사에서
    # 미지급금 성격 줄이라 35 에 둔다(종전 그대로). 같은 열에 기타지급채무(35 보탬) 나 미지급금(36) 줄이 따로 있으면 그 줄은 미지급금이 아니다
    # (넥센타이어: 파생상품부채 · 금융보증부채). 13번에 따로 있는 42(기타금융부채 유동)로 옮긴다. 표시 꼴로 가르고 구성으로 가르지 않는다.
    옮긴42 = []
    for i in range(열수):
        v = 주35[i]
        if v is None or not v or "35" not in 원천:
            continue
        따로 = i in 보탬열.get(35, set()) or (원천.get("36") or [None] * 열수)[i] not in (None, 0.0)
        if not 따로:
            continue
        원천["35"][i] = 원천["35"][i] - v
        원천.setdefault("42", [None] * 열수)[i] = ((원천.get("42") or [None] * 열수)[i] or 0.0) + v
        옮긴42.append("%s %s" % (열이름[i], "{:,.0f}".format(v)))
    if 옮긴42:
        태그["42"] = (태그.get("42") or []) + ["ifrs-full_OtherCurrentFinancialLiabilities (기타 유동 금융부채 · 35 에서 옮김, %s)" % " · ".join(옮긴42[:4])]
        주의.append("**기타유동금융부채를 35 가 아니라 42(기타금융부채 유동)에 두었습니다**: %s. 같은 열에 기타지급채무 · 미지급금 줄이 따로 있어 "
                  "이 줄은 미지급금이 아닙니다(파생상품부채 · 금융보증부채 따위). 42 는 운전자본으로 자동으로 흐르지 않습니다. 구성은 주석 「기타금융부채」 로 확인하십시오"
                  % " · ".join(옮긴42[:4]))
    # ── 30 에 비유동 매출채권이 섞였나 (2026-12-03 · 5차 결함 11), 13번에 비유동 매출채권 줄이 없어 30 에 합친다. 말없이 합치지 않는다 ──
    섞인30 = []
    for i, (잔원천들, _흐) in enumerate(열원천):
        for 잔항목, 잔칸 in 잔원천들:                    # 30 을 채운 원천(앞 원천부터, 조립과 같은 차례)에서만 본다
            v = sum((_금액(it, 잔칸) or 0.0) for it in 잔항목 or []
                    if (it.get("sj_div") or "").strip() == "BS" and id(it) in 쓴항목
                    and (it.get("account_id") or "").strip() == "ifrs-full_NoncurrentTradeReceivables")
            if v:
                섞인30.append("%s %s" % (열이름[i], "{:,.0f}".format(v)))
            if any((it.get("sj_div") or "").strip() == "BS" and (it.get("account_id") or "").strip() in 표[30][1]
                   and _금액(it, 잔칸) is not None for it in 잔항목 or []):
                break
    if 섞인30:
        주의.append("**30 기타수취채권(비유동)에 비유동 매출채권을 합쳤습니다**: %s. 13번에 비유동 매출채권 줄이 없어서입니다. "
                  "운전자본(매출채권 회전)으로 볼지 비영업으로 볼지에 따라 순운전자본과 비영업자산이 갈립니다. 소비처를 정하십시오"
                  % " · ".join(dict.fromkeys(섞인30)))
    # ── 구획 보충(2026-12-03 · 2차 회차 결함 8 FY2023 소계 어긋남 둘) ─────────────────────────
    # 표준계정코드 없이 「기타금융자산」 으로 오거나 범용 태그 `ifrs-full_Provisions`(충당부채)로 오는 줄은 이름 · 태그만으로 유동 · 비유동을
    # 못 가려 표에 넣지 않았다(같은 이름이 두 구획에 나온다). 공시 순서의 구획(바로 앞 소계 줄)으로 가려 그 구획의 행에 더한다.
    # 실측(아세아시멘트 FY2023): 유동 「기타금융자산」 26.1억(표준계정코드 미사용) · 유동 「충당부채」 4.1억(ifrs-full_Provisions)
    # 7차 회차 9번: 어느 행도 안 읽은 금융부채 줄(유동 단기매매 FVPL · 파생상품부채 따위, 태그에 `FinancialLiabilit`, 이름에 「금융부채」)은
    # 그 구획의 기타금융부채(42 유동 · 52 비유동)에 둔다. 대한유화 FVPL 금융부채(유동)가 매핑에 없어 44 소계가 어긋났고 본선이 42 로 손 이동했다.
    # 42 · 52 는 기본 소비처가 없어 물음으로 오른다(분류는 사람)
    _구획보충 = {16: ((13, (), ("기타금융자산",)),), 32: ((29, (), ("기타금융자산",)),),
              44: ((40, ("ifrs-full_Provisions",), ("충당부채",)), (42, (), (), ("FinancialLiabilit",), ("금융부채", "파생상품부채"))),
              54: ((53, ("ifrs-full_Provisions",), ("충당부채",)), (52, (), (), ("FinancialLiabilit",), ("금융부채", "파생상품부채")))}
    구획더함 = []
    for 열i, (잔원천들, _흐) in enumerate(열원천):
        for y in _안읽은줄(잔원천들[0], 쓴항목, ()):
            for 행, 태그들, 이름들, *조각 in _구획보충.get(y["구획"], ()):
                태그조각, 이름조각 = (조각 + [(), ()])[:2]
                if (y["태그"] in 태그들 or y["계정명"].replace(" ", "") in 이름들
                        or any(w in y["태그"] for w in 태그조각) or any(w in y["계정명"] for w in 이름조각)):
                    벌 = 원천.setdefault(str(행), [None] * 열수)
                    벌[열i] = (벌[열i] or 0.0) + y["금액"]
                    쓴항목.add(y["id"])
                    태그.setdefault(str(행), [])
                    태그[str(행)] = 태그[str(행)] + ["%s (%s · 구획 %d 로 가름 · %s)" % (y["태그"] or "태그없음", y["계정명"], y["구획"], 열이름[열i])]
                    구획더함.append("%s %d행 「%s」 %s" % (열이름[열i], 행, y["계정명"], "{:,.0f}".format(y["금액"])))
                    break
    if 구획더함:
        주의.append("**이름 · 태그만으로 유동 · 비유동을 못 가리는 줄을 공시 구획으로 가려 더했습니다** — %s" % " · ".join(구획더함[:6]))
    if 비교차이:
        주의.append(
            "**사업보고서 기말과 반기·분기 보고서의 전기말 비교값이 다른 잔액이 %d칸 있습니다** — %s. "
            "사업보고서 값을 썼습니다. 차이는 재분류·재작성 신호이니 반기 원문 재무상태표 주석을 보십시오"
            % (len(비교차이), " · ".join("%d행 %s %s vs %s" % (r, 열이름[c], "{:,.0f}".format(a), "{:,.0f}".format(b))
                                       for r, c, a, b in 비교차이[:6])))
    if any("CurrentFinancialAssetsAtFairValueThroughProfitOrLoss" in t or
           "CurrentFinancialAssetDesignationAsAtFairValueThroughProfitOrLoss" in t
           for t in (태그.get("13") or [])):
        주의.append(
            "**유동 당기손익-공정가치 금융자산을 13행(기타금융자산 유동 → 비영업자산)에 두었습니다** — "
            "스캐폴드 라벨을 따른 것입니다(옛 판은 9행 단기투자자산 → 현금성). MMF·단기채권형처럼 "
            "현금성이면 9행으로 옮기는 판단은 주석을 보고 사람이 합니다")
    if 메운행:
        주의.append(
            "**잔액 %d칸은 앞 원천(사업보고서 당기말)에 줄이 없어 뒤 원천(반기·분기 전기말 비교)으로 "
            "메웠습니다** — %s. 두 보고서의 표시가 달라진 자리일 수 있으니 원문으로 확인하십시오"
            % (len(메운행), " · ".join("%d행 %s" % (r, 열이름[c] if c < len(열이름) else c)
                                       for r, c in 메운행[:8])))

    # ── 영업수익/영업비용 단일 표시 — 열마다 본다 ─────────────────────────
    비용표시 = []
    for 열i, (_잔, (흐항목, 흐칸, 흐폴백)) in enumerate(열원천):
        단일, 총액, 근거 = _비용표시(흐항목, 흐칸, 흐폴백)
        비용표시.append({"열": 열이름[열i], "표시": "단일" if 단일 else "기능별",
                     "영업비용총액": 총액, "근거": 근거})
    단일열 = [i for i, b in enumerate(비용표시) if b["표시"] == "단일"]
    if 단일열:
        for 행 in (63, 65):
            원천.setdefault(str(행), [None] * 열수)
            태그.setdefault(str(행), [])
        for i in 단일열:
            b = 비용표시[i]
            if 단일표시 == "안붓기":
                원천["63"][i], 원천["65"][i] = None, None
            else:
                원천["65"][i] = b["영업비용총액"]
                원천["63"][i] = 0.0 if 단일표시 == "총액65_원가0" else None
        태그["65"] = ["영업비용 총액(단일 표시) — %s" % " / ".join(
            sorted({비용표시[i]["근거"] for i in 단일열})) if 단일표시 != "안붓기" else "비움(단일 표시)"]
        태그["63"] = ["단일 표시 — %s" % ("0(기능별 분리 없음)" if 단일표시 == "총액65_원가0" else "비움")]
        주의.append(
            "**영업수익/영업비용 단일 표시입니다(%d열: %s)** — 매출원가·판관비를 나누지 않는 회사입니다. "
            "`dart_TotalSellingGeneralAdministrativeExpenses` 태그에 「영업비용」 이름이 붙어 오면 그것은 "
            "**판관비가 아니라 영업비용 총액**입니다. 처리 경로 `--단일표시 %s`: %s. "
            "5번(매출원가)·6번(판관비) 배분은 성격별 비용 주석으로 사람이 정합니다"
            % (len(단일열), " · ".join(비용표시[i]["열"] for i in 단일열), 단일표시,
               단일표시경로[단일표시]))

    # ── 「기타」 계열은 **배분하지 않는다** — 후보만 낸다 ──────────────
    _당기잔항목, _당기잔칸 = 열원천[-1][0][0]
    for it in _당기잔항목 or []:
        if (it.get("sj_div") or "").strip() != "BS":
            continue
        nm = (it.get("account_nm") or "").strip()
        if "기타" not in nm:
            continue
        v = _금액(it, _당기잔칸)
        if v:
            기타후보.append({"계정명": nm, "태그": (it.get("account_id") or "").strip(),
                          "금액": v})
    if 기타후보:
        주의.append(
            "「기타」 계열 %d건은 **배분하지 않았습니다.** 주석을 열어야 무엇이 들었는지 "
            "압니다 — 리스인지 예수금인지 미지급금인지에 따라 **운전자본으로 갈지 "
            "이자부부채로 갈지가 갈립니다.** `기타후보` 목록을 보고 사람이 정하십시오"
            % len(기타후보))

    # ── 수식칸(소계)은 `검산행` 으로 뺀다 ───────────────────────────────
    검산행 = {}
    for 행 in 수식칸:
        if str(행) in 원천:
            검산행[str(행)] = 원천.pop(str(행))
            태그.setdefault("검산:%d" % 행, 태그.pop(str(행), []))
        else:
            검산행[str(행)] = [None] * 열수

    # 두 갈래(BS · 손익/CF)를 다 돈 뒤에 못 찾은 행을 센다
    for 뭉치 in (표, CF표):
        for 행 in 뭉치:
            if 행 in 수식칸:
                continue
            if str(행) not in 원천:
                원천[str(행)] = [None] * 열수
                태그[str(행)] = []
                못찾음.append(행)
            elif all(v is None for v in 원천[str(행)]) and 행 not in 못찾음:
                if not (행 == 63 and 단일열):
                    못찾음.append(행)

    # ── 70 영업외 총액 (2026-11-30, 회차 시험 결함 24) ─────────────────────
    # 70 을 `_영업외총액태그` 로 잡은 열만 본다. 공시 영업이익과 법인세차감전 사이(= 영업외 전체)에 총액이 어떻게 들어맞는지로 범위를 가린다.
    #   총액 + 67 − 68 + 69 = 사이   총액이 나머지 줄(기타수익 − 기타비용)이다. 그대로 둔다
    #   총액 = 사이                  67 · 68 · 69 를 품은 총액이다. 그 몫을 빼고 나머지만 70 에 둔다
    #   총액 + 69 = 사이             67 · 68 만 품었다(지분법손익은 총액 밖 줄). 67 − 68 만 뺀다
    #   총액 + 67 − 68 = 사이        69 만 품었다. 69 만 뺀다
    # 어느 식도 안 맞으면 값을 고치지 않고 알린다. 맞음의 기준은 이 파일의 다른 소계 대조와 같은 1원 미만이다(반올림 여유일 뿐 판단값이 아니다).
    # 공시 총액은 `검산행.70_공시` 에 남긴다.
    뺀70, 모름70 = [], []
    벌70 = 원천.get("70")
    for i, (_잔, (흐항목, 흐칸, 흐폴백)) in enumerate(열원천):
        총 = 벌70[i] if 벌70 else None
        if 총 is None:
            continue
        총액줄 = False
        for it in 흐항목 or []:
            if (it.get("sj_div") or "").strip() in ("IS", "CIS") and \
                    (it.get("account_id") or "").strip() == _영업외총액태그:
                v = _금액(it, 흐칸)
                if v is None and 흐폴백:
                    v = _금액(it, 흐폴백)
                총액줄 = v is not None and abs(v - 총) < 1
                break
        if not 총액줄:
            continue
        수익, 비용, 지분 = [(원천.get(str(r)) or [None] * 열수)[i] for r in (67, 68, 69)]
        if 수익 is None and 비용 is None and 지분 is None:
            continue                         # 겹칠 줄이 없다
        금융, 지분 = (수익 or 0.0) - (비용 or 0.0), 지분 or 0.0
        영, 세전 = [(원천.get(str(r)) or [None] * 열수)[i] for r in (66, 71)]
        if 영 is None or 세전 is None:
            모름70.append("%s(영업이익 또는 법인세차감전이 없어 범위를 못 가림)" % 열이름[i])
            continue
        사이 = 세전 - 영
        if abs(총 + 금융 + 지분 - 사이) < 1:
            continue                         # 나머지 줄로 쓴 회사
        if abs(총 - 사이) < 1:
            안, 품은 = 금융 + 지분, "67 · 68 · 69"
        elif abs(총 + 지분 - 사이) < 1:
            안, 품은 = 금융, "67 · 68"
        elif abs(총 + 금융 - 사이) < 1:
            안, 품은 = 지분, "69"
        else:
            모름70.append("%s(총액 %s · 법인세차감전 − 영업이익 %s)" % (열이름[i], "{:,.0f}".format(총), "{:,.0f}".format(사이)))
            continue
        if abs(안) < 1:
            continue
        벌70[i] = 총 - 안
        검산행.setdefault("70_공시", [None] * 열수)[i] = 총
        뺀70.append("%s %s − %s(%s) = %s" % (열이름[i], "{:,.0f}".format(총), "{:,.0f}".format(안), 품은, "{:,.0f}".format(총 - 안)))
    if 뺀70:
        태그["70"] = (태그.get("70") or []) + ["영업외 총액에서 다른 줄 몫을 뺀 나머지(%d열)" % len(뺀70)]
        주의.append("**70(기타영업외손익)의 태그 `%s` 가 영업외 총액이라 67 · 68 · 69 에 이미 실린 몫을 빼고 나머지만 두었습니다** — %s. "
                  "공시 총액은 `검산행.70_공시` 에 남겼습니다. 총액을 그대로 두면 금융수익 · 금융비용 · 지분법손익이 두 번 실립니다"
                  % (_영업외총액태그, " · ".join(뺀70[:4])))
    if 모름70:
        주의.append("**70(기타영업외손익)의 태그 `%s` 가 67 · 68 · 69 를 품은 총액인지 가리지 못했습니다** — %s. 값을 고치지 않았습니다. "
                  "손익계산서 원문에서 영업이익과 법인세차감전 사이 줄을 보고 겹치는 몫을 직접 빼십시오"
                  % (_영업외총액태그, " · ".join(모름70[:4])))

    # ── 70 빈 열 — 기타수익 − 기타비용 (2026-11-30, 결함 24 후속) ─────────────────
    # 70 을 잡을 태그 · 이름이 없는 회사가 대부분이다(기타수익 · 기타비용을 따로 공시). `_기타손익짝` 의 차를 후보로 세우고,
    # 그 후보가 「법인세차감전 − 공시 영업이익 − 67 + 68 − 69」 와 1원 미만으로 같은 열에서만 70 에 둔다. 짝 하나씩 먼저, 그다음 짝의 합.
    # 안 닫히면 비워 두고 아래 소계 대조의 영업외 줄과 주의가 후보를 알린다. 검산이 증명한 값만 채운다.
    채운70 = []
    for i, (_잔, (흐항목, 흐칸, 흐폴백)) in enumerate(열원천):
        if (원천.get("70") or [None] * 열수)[i] is not None:
            continue
        영, 세전 = [(원천.get(str(r)) or [None] * 열수)[i] for r in (66, 71)]
        if 영 is None or 세전 is None:
            continue
        남 = 세전 - 영 - sum(부호 * ((원천.get(str(r)) or [None] * 열수)[i] or 0.0) for r, 부호 in ((67, 1), (68, -1), (69, 1)))
        짝값 = []                            # (차, 근거 글, 쓴 줄들)
        for 짝 in _기타손익짝:
            줄들, 값들 = [], []
            for 태그1 in 짝:
                v, 줄 = None, None
                for it in 흐항목 or []:
                    if (it.get("sj_div") or "").strip() in ("IS", "CIS") and (it.get("account_id") or "").strip() == 태그1:
                        v = _금액(it, 흐칸)
                        if v is None and 흐폴백:
                            v = _금액(it, 흐폴백)
                        if v is not None:
                            줄 = it
                            break
                값들.append(v)
                if 줄 is not None:
                    줄들.append(줄)
            if 줄들:
                짝값.append(((값들[0] or 0.0) - (값들[1] or 0.0),
                           " − ".join("%s (%s)" % ((it.get("account_id") or "").strip(), (it.get("account_nm") or "").strip()) for it in 줄들), 줄들))
        후보들 = list(짝값)
        if len(짝값) > 1:
            후보들.append((sum(x[0] for x in 짝값), " + ".join(x[1] for x in 짝값), [it for x in 짝값 for it in x[2]]))
        for 차, 근거, 줄들 in 후보들:
            if abs(차 - 남) < 1:
                원천.setdefault("70", [None] * 열수)[i] = 차
                for it in 줄들:
                    쓴항목.add(id(it))
                채운70.append((열이름[i], 차, 근거))
                break
    if 채운70:
        if 70 in 못찾음:
            못찾음.remove(70)
        태그["70"] = (태그.get("70") or []) + ["%s — 수익 − 비용, 영업외 검산이 닫히는 열만(%s)"
                                           % (근거, " · ".join(열 for 열, _차, 근2 in 채운70 if 근2 == 근거))
                                           for 근거 in dict.fromkeys(x[2] for x in 채운70)]
        주의.append("**70(기타영업외손익)을 잡을 태그가 없어 기타수익 − 기타비용을 두었습니다** — %s. 넣었을 때 「영업이익 + 67 − 68 + 69 + 70 = 법인세차감전」 이 "
                  "닫히는 열에서만 넣었습니다. 기타수익 · 기타비용의 구성(유형자산처분 · 외환 · 기부금 등)은 주석으로 확인하십시오"
                  % " · ".join("%s %s [%s]" % (열, "{:,.0f}".format(차), 근거) for 열, 차, 근거 in 채운70[:4]))

    # ── 주석 표 보충(2026-12-03 · 2차 회차 결함 8) — 소계 대조 앞. 리스 몫은 같은 구획 안에서 옮겨 소계가 그대로다 ──
    원천근거 = {}
    if 보충:
        원천근거, 보충주의, 채운 = 보충(원천, 태그, 열이름)
        주의.extend(보충주의)
        for 행 in 채운:
            if 행 in 못찾음 and any(v is not None for v in 원천.get(str(행)) or []):
                못찾음.remove(행)

    # ── 구획 자동 배치(9차 회차 1번) ─────────────────────────────────────────────────────────
    # 매핑 표 · 구획 보충에 안 걸린 재무상태표 줄(서비스업의 선급비용 · 예수금 · 선수수익 · 예수보증금 따위)을 공시 구획 안에서 태그 · 이름 조각으로
    # 기타 계열 행에 넣는다. 낱말을 하나씩 매핑에 더하지 않는다. 규칙과 기본행은 `dart_원천문턱.json` 「구획자동배치」(판단값).
    # 차입 · 사채 · 리스 · 매입채무 성격 줄(빠진이자부낱말)은 넣지 않는다. 남으면 소계 대조가 어긋나고 아래에서 이름을 대고 멈춘다.
    # 자본 구획 줄은 구획이 None 이라(부채총계에서 끊긴다) 여기 오지 않는다
    구획자동 = []
    _자동규칙 = _구획자동설정()
    if _자동규칙:
        _, _낱말0 = _경고설정()
        for 열i, (잔원천들, _흐) in enumerate(열원천):
            for y in _안읽은줄(잔원천들[0], 쓴항목, ()):
                규 = _자동규칙.get(str(y["구획"])) if y["구획"] else None
                if not 규 or _이자부낱말(y, _낱말0):
                    continue
                행, 까닭 = 규.get("기본행"), "구획 %d 기본행" % y["구획"]
                for r in 규.get("규칙") or []:
                    if any(w in y["태그"] for w in r.get("태그") or []) or any(w in y["계정명"] for w in r.get("이름") or []):
                        행, 까닭 = r["행"], r.get("까닭") or "규칙"
                        break
                if 행 is None:
                    continue
                벌 = 원천.setdefault(str(행), [None] * 열수)
                벌[열i] = (벌[열i] or 0.0) + y["금액"]
                쓴항목.add(y["id"])
                if 행 in 못찾음:
                    못찾음.remove(행)
                구획자동.append({"열": 열이름[열i], "행": 행, "계정명": y["계정명"], "태그": y["태그"] or "태그없음",
                             "금액": y["금액"], "구획": y["구획"], "규칙": 까닭})
        for 행 in dict.fromkeys(x["행"] for x in 구획자동):
            줄들 = [x for x in 구획자동 if x["행"] == 행]
            태그[str(행)] = (태그.get(str(행)) or []) + ["구획 자동 배치(%d칸): %s" % (len(줄들), " · ".join(dict.fromkeys(
                "%s %s" % (x["계정명"], x["태그"]) for x in 줄들)))]
        if 구획자동:
            주의.append("**매핑 표에 없는 재무상태표 줄 %d칸을 공시 구획 안의 기타 계열 행에 넣었습니다(구획 자동 배치)**: %s. 규칙은 dart_원천문턱.json "
                      "「구획자동배치」 입니다. 소비처(운전자본 · 비영업)는 13번에서 정하십시오. 넣은 줄은 `구획자동` 에 있습니다"
                      % (len(구획자동), " · ".join(dict.fromkeys("%d행 「%s」" % (x["행"], x["계정명"]) for x in 구획자동))))

    # ── 「줄 없음」 0 (2026-12-03 · 5차 결함 24)─────────────────────────────────────────────
    # 그 열의 재무제표는 있는데 그 계정 줄이 없으면 0 으로 두고 `줄없음` · `원천근거` 에 적는다. 종전에는 한 열도 못 찾은 행(20 · 51)만 본선이
    # 0 으로 채우고, 몇 열에만 있는 행(52)과 손익 행(69)은 빈칸으로 남아 워크북 완결성 검사(C-06 · C-07)에 걸렸다. 빈칸은 「모름」 으로만 남긴다:
    #   필수 행 · 소계 · 손익 흐름 줄(69 빼고)은 채우지 않는다(빠지면 경보가 맞다)
    #   38 · 45 는 37 · 46 에 묶여 있을 수 있어 그 열의 37 · 46 이 있고 주석으로 못 나눴으면 채우지 않는다
    #   39 · 47 은 그 열에 사용권자산이 있으면 채우지 않는다(리스부채 짝 끊김, 아래 주의와 공시채움 ③ 이 받는다)
    줄없음 = {}
    채울행 = [] if not 줄없음채움 else [r for r in 표 if (7 <= r <= 59 or r in (110, 111)) and r not in 필수 and r not in 수식칸 and r not in (33, 55)]
    if 줄없음채움:
        # 23 장기투자자산은 태그 표에 없어 위 목록에 들지 않는다(넥센 6차 결함 6 · 본선이 0 을 손으로 넣었다). 그 열 재무상태표에
        # 「장기투자」 이름 줄이 없을 때만 0 으로 둔다. 이름 줄이 있으면 행없는계정 · 소계대조가 받는다
        채울행 += ([42] if "42" in 원천 else []) + [69] + [23]
    for i, (잔원천들, (흐항목, _흐칸, _흐폴백)) in enumerate(열원천):
        재무상태표있음 = any((it.get("sj_div") or "").strip() == "BS" for 잔항목, _c in 잔원천들 for it in 잔항목 or [])
        손익있음 = any((it.get("sj_div") or "").strip() in ("IS", "CIS") for it in 흐항목 or [])
        for 행 in sorted(set(채울행)):
            if not (손익있음 if 행 == 69 else 재무상태표있음):
                continue
            벌 = 원천.setdefault(str(행), [None] * 열수)
            if 벌[i] is not None:
                continue
            if 행 in (38, 45) and (원천.get("37" if 행 == 38 else "46") or [None] * 열수)[i] not in (None, 0.0):
                continue
            if 행 in (39, 47) and (원천.get("19") or [None] * 열수)[i]:
                continue
            if 행 == 23 and any("장기투자" in (it.get("account_nm") or "") for 잔항목, _c in 잔원천들 for it in 잔항목 or []):
                continue
            if "묶임" in ((원천근거.get(str(행)) or [""])[0] or ""):
                continue
            벌[i] = 0.0
            줄없음.setdefault(str(행), []).append(열이름[i])
    for 행, 열들 in 줄없음.items():
        표면 = "손익계산서" if 행 == "69" else "재무상태표"
        글 = "줄 없음: %s %s 표면에 그 계정 줄이 없어 0" % (" · ".join(열들), 표면)
        if 행 in 원천근거:
            원천근거[행] = [원천근거[행][0] + " / " + 글] + list(원천근거[행][1:])
        else:
            원천근거[행] = [글, None, "줄 없음(0)"]
        태그[행] = (태그.get(행) or []) + ["줄 없음(0: %s)" % " · ".join(열들)]

    # ── **소계 대조** — 행 합이 공시 소계와 맞나 (2026-09-13 신설) ─────────
    # 펄어비스 실측: 28·13 행이 비어 **자산의 15%** 가 빠졌는데, 이 대조가 없어 사람이 A2a 에서
    # 손으로 잡았다. 틀리는 것을 메우지 않는다 — 빠진 금액과 **13번에 행이 없는 계정 후보**를 낸다.
    def _v(행, i):
        벌 = 원천.get(str(행)) or 검산행.get(str(행)) or [None] * 열수
        return 벌[i]

    소계대조 = []
    영업이익바꿈 = []
    영업이익차 = []
    for i in range(열수):
        for 소, 구성 in sorted(소계구성.items()):
            공시 = 검산행[str(소)][i]
            if 공시 is None:
                continue
            합 = sum((_v(r, i) or 0.0) for r in 구성 if str(r) in 원천)
            소계대조.append({"열": 열이름[i], "소계": "%d %s" % (소, 행이름[소]), "공시": 공시,
                         "행합": 합, "차": 공시 - 합,
                         "결과": "일치" if abs(공시 - 합) < 1 else "불일치"})
        for 총, (a, b), 이름 in ((33, (16, 32), "자산총계 = 유동 + 비유동"),
                              (55, (44, 54), "부채총계 = 유동 + 비유동"),
                              (58, (56, 57), "자본총계 = 지배 + 비지배"),
                              (59, (55, 58), "부채와자본총계 = 부채 + 자본")):
            좌, x, y = _v(총, i), _v(a, i), _v(b, i)
            if None in (좌, x, y):
                continue
            소계대조.append({"열": 열이름[i], "소계": 이름, "공시": 좌, "행합": x + y,
                         "차": 좌 - x - y, "결과": "일치" if abs(좌 - x - y) < 1 else "불일치"})
        매, 원, 판, 영 = _v(62, i), _v(63, i), _v(65, i), _v(66, i)
        if None not in (매, 판, 영):
            좌 = 매 - (원 or 0.0) - 판
            소계대조.append({"열": 열이름[i], "소계": "매출 − 매출원가 − 판관비 = 영업이익",
                         "공시": 영, "행합": 좌, "차": 영 - 좌,
                         "결과": "일치" if abs(영 - 좌) < 1 else "불일치"})
            if abs(영 - 좌) >= 1:
                # S10-13 — 13번 66(영업이익)은 스캐폴드에서 수식(매출총이익 − 판관비)이다. 엔진은 원천 66 을 실적 영업이익으로 읽으므로 공시 값을 두면
                #   엔진(공시) ≠ 워크북(수식)으로 6 · 10번 실적 열이 갈린다(실측 기능별 유통 회사 — 27곳). 66 에는 수식과 같은 값을 두고 공시 값은 검산행에 남긴다
                검산행.setdefault("66_공시", [None] * 열수)[i] = 영
                원천["66"][i] = 좌
                # 2026-12-03 5차 결함 10: 차의 까닭을 「기타영업손익 등」 으로 짐작하지 않는다. 판관비 밖에 따로 표시된 줄 가운데 차와 금액이 같은 것을 이름 댄다
                줄 = _차설명(열원천[i][1], 쓴항목, 영 - 좌)
                영업이익차.append({"열": 열이름[i], "차": 영 - 좌, "같은줄": 줄})
                영업이익바꿈.append("%s %s 에서 %s(차 %s, %s)" % (
                    열이름[i], "{:,.0f}".format(영), "{:,.0f}".format(좌), "{:,.0f}".format(영 - 좌),
                    ("판관비 밖에 따로 표시된 「%s」 와 금액이 같음" % "」 · 「".join(줄)) if 줄
                    else "같은 금액의 따로 표시된 손익 줄을 못 찾음. 손익계산서 원문으로 확인"))
        # ── 영업외 — 공시 영업이익 + 67 − 68 + 69 + 70 = 71 (2026-11-30, 회차 시험 결함 24) ──────────────
        # 이 줄이 없어 70 에 영업외 총액이 실려 금융손익이 두 번 든 것이 안 잡혔다. 영업이익은 공시 값이다(위에서 66 을 수식 값으로 바꾸기 전에 읽은 값).
        # 빈 줄은 0 으로 센다. 70 이 비었는데 기타수익 · 기타비용이 따로 공시된 회사도 여기서 드러난다.
        세전0 = _v(71, i)
        if 영 is not None and 세전0 is not None:
            좌 = 영 + (_v(67, i) or 0.0) - (_v(68, i) or 0.0) + (_v(69, i) or 0.0) + (_v(70, i) or 0.0)
            소계대조.append({"열": 열이름[i], "소계": _영업외대조이름, "공시": 세전0, "행합": 좌, "차": 세전0 - 좌,
                         "결과": "일치" if abs(세전0 - 좌) < 1 else "불일치"})
        # ── 법인세 부호 — 71 − 72 = 73 (스캐폴드 73 의 식) (2026-10-16, S1 리뷰) ──────────────
        # 키트가 꼽은 조용한 함정 둘 가운데 하나다(CLAUDE.md 「재무제표를 가져올 때」 — SGC에너지 실측: 「세전 + 법인세비용
        # = 순이익」으로 낸 회사). 중단영업이 있으면 73 은 계속영업이익이 아니다 — 계속영업이익 태그가 있으면 그것과 맞댄다.
        세전, 세, 순 = _v(71, i), _v(72, i), _v(73, i)
        흐항목, 흐칸, 흐폴백 = 열원천[i][1]
        계속 = None
        for it in 흐항목 or []:
            if (it.get("sj_div") or "").strip() in ("IS", "CIS") and \
                    (it.get("account_id") or "").strip() == "ifrs-full_ProfitLossFromContinuingOperations":
                계속 = _금액(it, 흐칸)
                if 계속 is None and 흐폴백:
                    계속 = _금액(it, 흐폴백)
                break
        기준 = 계속 if 계속 is not None else 순
        if None not in (세전, 세, 기준):
            좌 = 세전 - 세
            맞음 = abs(좌 - 기준) < 1
            반전 = (not 맞음) and abs(세전 + 세 - 기준) < 1 and abs(세) >= 1
            소계대조.append({"열": 열이름[i], "소계": "법인세차감전 − 법인세비용 = %s" % ("계속영업이익" if 계속 is not None else "당기순이익"),
                         "공시": 기준, "행합": 좌, "차": 기준 - 좌,
                         "결과": "일치" if 맞음 else ("부호 반전 의심" if 반전 else "불일치")})
            if 반전:
                주의.append(
                    "**%s 법인세비용(72)의 부호 반전 의심 — 71 − 72 가 %s(공시 %s)와 어긋나고 71 + 72 가 맞습니다.** "
                    "「세전 + 법인세비용 = 순이익」으로 낸 회사입니다 — 표시된 %s 은 법인세**수익**일 수 있습니다. "
                    "주석의 법인세 조정표로 부호를 확인하고 어느 쪽을 썼는지 근거 칸에 적으십시오(스캐폴드 73 = 71 − 72)"
                    % (열이름[i], "계속영업이익" if 계속 is not None else "당기순이익", "{:,.0f}".format(기준), "{:,.0f}".format(세)))
    if 영업이익바꿈:
        주의.append("**13번 66(영업이익)은 스캐폴드 수식(매출총이익 − 판관비)이라 원천 66 에 수식과 같은 값을 두었습니다** — %s. 공시 영업이익은 "
                  "`검산행.66_공시` 에 남겼습니다. 차가 판관비 밖에 따로 표시된 영업비용(물류원가 따위)이면 뒤 해 보고서가 그 줄을 판관비에 합쳤는지 보고, "
                  "그 성격을 근거 칸에 적어 원가 줄 · 판관에 넣을지 정하십시오(S10-13, 엔진 = 워크북)"
                  % " · ".join(영업이익바꿈[:4]))
    영업외어긋 = [x for x in 소계대조 if x["소계"] == _영업외대조이름 and x["결과"] != "일치"]
    if 영업외어긋:
        # 후보만 낸다. 어느 행도 안 읽어 간 손익 줄 가운데 이름이나 태그가 영업외 · 기타 계열인 것(당기 열)
        후보 = []
        흐항목, 흐칸, 흐폴백 = 열원천[-1][1]
        for it in 흐항목 or []:
            if (it.get("sj_div") or "").strip() not in ("IS", "CIS") or id(it) in 쓴항목:
                continue
            tid, nm = (it.get("account_id") or "").strip(), (it.get("account_nm") or "").strip()
            if "포괄" in nm or "Comprehensive" in tid or "영업" in nm.replace("영업외", ""):
                continue
            # 제일기획 11차 1번: 관계기업 · 공동기업 지분법 손익 줄도 후보에 넣는다(종전 거름이 빼서 경보가 엉뚱한 후보만 짚었다)
            지분법줄 = bool(re.search(r"관계기업|공동기업|지분법", nm) or re.search(r"EquityMethod|Associates|JointVentures", tid))
            if not ("기타" in nm or "영업외" in nm or "NonOperating" in tid or tid.startswith("dart_Other") or 지분법줄):
                continue
            v = _금액(it, 흐칸)
            if v is None and 흐폴백:
                v = _금액(it, 흐폴백)
            if v:
                후보.append("%s %s" % (nm, "{:,.0f}".format(v)))
        주의.append(
            "**영업이익과 법인세차감전 사이가 67 ~ 70 줄 합과 %d열에서 어긋납니다** — %s. 영업외 줄이 13번 67 ~ 70 에 다 실리지 않았거나 "
            "겹쳐 실렸습니다(70 이 비었으면 기타수익 · 기타비용이 따로 공시된 회사입니다). 안 읽어 간 손익 줄 후보(당기 열): %s. "
            "**비슷한 값으로 메우지 않습니다.** 손익계산서 원문으로 70 을 정하십시오"
            % (len(영업외어긋), " · ".join("%s 차 %s" % (x["열"], "{:,.0f}".format(x["차"])) for x in 영업외어긋[:6]),
               " · ".join(dict.fromkeys(후보[:8])) or "없음"))
    _자본구성 = ("IssuedCapital", "CapitalSurplus", "SharePremium", "RetainedEarnings",
             "ElementsOfOtherStockholdersEquity", "OtherComprehensiveIncomeLossAccumulated",
             "TreasuryShares", "OtherReserves", "OtherEquityInterest",
             "AccumulatedOtherComprehensiveIncome", "AdditionalPaidinCapital",                   # 1.1.8 — 자본 구성 줄이 행 없는 계정으로 섞이던 자리
             "AmountRecognisedInOtherComprehensiveIncomeAndAccumulatedInEquity",
             "CapitalAdjustments")                                 # 2026-12-03: 자본조정(리노공업 FY2023)이 비유동자산 후보로 섞이던 자리

    # ── 2026-12-03 결함 17: 열마다 안 읽어 간 재무상태표 줄을 구획(16 · 32 · 44 · 54)으로 가른다 ─────────
    # 아세아시멘트 실측: 매입채무 · 금융기관 차입금 세 줄(약 4,400억)이 매핑에 없어 비었는데 도구는 소계 어긋남 「주의」만 냈다.
    # 소계가 어긋나면 그 구획에서 안 읽어 간 줄을 후보로 적고, 차입 · 매입채무 성격 줄이 크면 「경고」로 올린다.
    안읽은 = [_안읽은줄(열원천[i][0][0], 쓴항목, _자본구성) for i in range(열수)]
    for x in 소계대조:
        소 = int(x["소계"].split()[0]) if x["소계"][:2].isdigit() else None
        if x["결과"] == "일치" or 소 not in 소계구성 or x["열"] not in 열이름:
            continue
        후 = [y for y in 안읽은[열이름.index(x["열"])] if y["구획"] == 소]
        같음 = [y for y in 후 if abs(y["금액"] - x["차"]) < 1]
        x["빠진태그후보"] = ["%s %s %s%s" % (y["계정명"], y["태그"] or "태그없음", "{:,.0f}".format(y["금액"]),
                                        "(차와 같음)" if y in 같음 else "") for y in 후]
        if len(후) > 1 and not 같음 and abs(sum(y["금액"] for y in 후) - x["차"]) < 1:
            x["빠진태그후보"].append("후보 합이 차와 같음")
        # 7차 회차 9번(총액 보존): 행 합이 공시 소계보다 크고 그 넘친 몫이 어느 행 값과 같으면 같은 금액이 두 행에 실린 것이다
        i = 열이름.index(x["열"])
        겹 = [r for r in 소계구성[소] if x["차"] < -1 and abs((_v(r, i) or 0.0) + x["차"]) < 1]
        if 겹:
            x["이중계상의심"] = ["%d %s" % (r, 행이름.get(r, "")) for r in 겹]
            x.setdefault("빠진태그후보", []).append("이중계상 의심: 넘친 몫이 %s 값과 같음" % " · ".join(x["이중계상의심"]))
    문턱, 낱말 = _경고설정()
    경고 = []
    if 문턱 is not None:
        묶음, 이름표 = {}, {}
        for i in range(열수):
            자산 = _v(33, i)
            for y in 안읽은[i]:
                if not _이자부낱말(y, 낱말):
                    continue
                몫 = abs(y["금액"]) / abs(자산) if 자산 else None
                if 몫 is not None and 몫 < 문턱:
                    continue
                k = y["태그"] or y["계정명"]                       # 같은 태그는 열마다 이름 띄어쓰기가 달라도 한 줄로
                이름표.setdefault(k, (y["태그"], y["계정명"]))
                묶음.setdefault(k, []).append("%s %s%s" % (열이름[i], "{:,.0f}".format(y["금액"]),
                                                        "(자산의 %.1f%%)" % (몫 * 100) if 몫 is not None else ""))
        for k, 칸 in 묶음.items():
            tid, nm = 이름표[k]
            경고.append("**13번 어느 행도 안 읽은 「%s」(%s)가 큽니다**: %s. 차입 · 사채 · 매입채무 · 리스 성격이라 빠지면 순부채나 운전자본이 "
                      "틀립니다. 원문 재무상태표로 행(34 · 37 · 38 · 45 · 46 · 39 · 47 등)을 정해 옮기고, 키트 매핑에 이 태그를 더하십시오"
                      % (nm, tid or "태그없음", " · ".join(칸)))
    for x in 소계대조:
        if x.get("이중계상의심"):
            경고.append("**%s %s 행 합이 공시보다 %s 큽니다. 넘친 몫이 %s 값과 같아 같은 금액이 두 행에 실린 것으로 보입니다(총액 보존 어긋남)**. "
                      "원문 재무상태표에서 그 줄이 어느 행 하나에 속하는지 정하십시오"
                      % (x["열"], x["소계"], "{:,.0f}".format(-x["차"]), " · ".join(x["이중계상의심"])))
    어긋난 = [x for x in 소계대조 if x["결과"] != "일치" and x["소계"] != _영업외대조이름]
    # 9차 회차 1번: 구획 자동 배치 뒤에도 구획 소계(16 · 32 · 44 · 54)가 어긋나면 남은 줄 이름을 대고 멈춘다(경고, 종료코드 1). 손 보정으로 넘기지 않는다
    if _자동규칙:
        for x in 어긋난:
            if x["소계"][:2].isdigit() and int(x["소계"].split()[0]) in 소계구성:
                경고.append("**%s %s: 구획 자동 배치 뒤에도 공시와 %s 어긋납니다**. 남은 줄: %s. 차입 · 사채 · 리스 · 매입채무 성격 줄은 자동으로 넣지 않습니다. "
                          "원문 재무상태표로 행을 정해 옮기고, 키트 매핑이나 「구획자동배치」 규칙에 그 태그를 더하십시오"
                          % (x["열"], x["소계"], "{:,.0f}".format(x["차"]),
                             " · ".join(x.get("빠진태그후보") or []) or "안 읽은 줄을 못 찾음(이중계상이나 부호를 보십시오)"))
    if 어긋난:
        주의.append(
            "**소계와 행 합이 %d곳 어긋납니다** — %s. 13번에 행이 없는 계정이 섞였거나(아래 "
            "`행없는계정`) 태그를 못 잡은 행이 있습니다. **비슷한 값으로 메우지 않습니다**"
            % (len(어긋난), " · ".join("%s %s 차 %s%s" % (x["열"], x["소계"], "{:,.0f}".format(x["차"]),
                                                      " [빠진 줄 후보: %s]" % " · ".join(x["빠진태그후보"][:4])
                                                      if x.get("빠진태그후보") else "")
                                      for x in 어긋난[:6])))

    # ── 어느 행도 안 읽어 간 재무상태표 계정(당기 열) ───────────────────────
    행없는계정 = []
    for 잔항목, 잔칸 in 열원천[-1][0]:
        for it in 잔항목 or []:
            if (it.get("sj_div") or "").strip() != "BS" or id(it) in 쓴항목:
                continue
            tid = (it.get("account_id") or "").strip()
            if any(w in tid for w in _자본구성):
                continue
            v = _금액(it, 잔칸)
            if v:
                행없는계정.append({"계정명": (it.get("account_nm") or "").strip(), "태그": tid,
                               "금액": v})
        break

    # ── **사용권자산 ↔ 리스부채 짝** (2026-10-16, S1 리뷰 — BGF리테일 실측) ──────────────────
    # 리스부채를 「기타금융부채」에 묶어 공시하는 회사가 있다. 그러면 19 사용권자산은 잡히는데 39 · 47 이 비고,
    # 그 금액은 35(운전자본)·52 나 「기타」 후보에 숨는다 — 이자부부채가 통째로 작아진다. IFRS 16 아래 EBITDA 에는
    # 리스비가 빠져 있으므로 부채까지 빠지면 가치가 이중으로 부푼다. 소계 어긋남 속에 묻히지 않게 이름 대어 낸다.
    for i in range(열수):
        사용권 = _v(19, i)
        리스 = [_v(39, i), _v(47, i)]
        if 사용권 and 사용권 > 0 and not any(x for x in 리스 if x):
            후보글 = []
            for 행 in (35, 52, 43, 53):
                v = _v(행, i)
                if v:
                    후보글.append("%d행 %s %s(%s)" % (행, 행이름.get(행, ""), "{:,.0f}".format(v),
                                                  ((태그.get(str(행)) or [""])[0])[:40]))
            if i == 열수 - 1:
                for x in 기타후보 + 행없는계정:
                    if any(k in x["계정명"] for k in ("금융부채", "리스", "기타채무")) or "Lease" in x["태그"]:
                        후보글.append("%s %s" % (x["계정명"], "{:,.0f}".format(x["금액"])))
            주의.append(
                "**%s 사용권자산(19) %s 이 있는데 리스부채(39 · 47)가 비었습니다 — 리스부채 짝 끊김.** "
                "리스부채를 기타금융부채 · 기타채무에 묶어 공시한 회사일 수 있습니다 — 그러면 이자부부채가 그만큼 "
                "작게 잡히고(순차입금 · D/E), EBITDA 에서 빠진 리스비와 겹쳐 가치가 부풉니다. 후보: %s. "
                "**주석(리스)으로 금액을 확인해 39 · 47 로 옮기고, 남은 몫만 운전자본에 두십시오**"
                % (열이름[i], "{:,.0f}".format(사용권), " · ".join(dict.fromkeys(후보글)) or "후보 없음 — 주석을 여십시오"))

    # ── **감가상각비는 주석에만 있는 회사가 많다** ──────────────────────
    # 재무제표 API 의 현금흐름표는 회사에 따라 영업활동 세부(조정 항목)를 안 준다.
    # 실측(HMM): CF 38개 항목에 감가상각비 줄이 아예 없다 — 재무·투자활동만 있다.
    # 그때는 **성격별 비용 주석**에 있고, 그것은 사업보고서 원문을 받아야 나온다.
    # 이 사실을 말하지 않으면 「태그를 못 찾았다」로 읽혀 태그만 계속 뒤진다.
    if 77 in 못찾음 or 78 in 못찾음:
        주의.append(
            "**감가상각비(77)·무형자산상각비(78)를 현금흐름표에서 못 찾았습니다.** "
            "재무제표 API 의 현금흐름표는 회사에 따라 영업활동 세부(조정 항목)를 "
            "주지 않습니다 — 그때는 **성격별 비용 주석**에 있고, 그것은 사업보고서 "
            "원문에만 있습니다. `dart_fetch.py --원문` 으로 받아 여십시오. "
            "**태그를 더 뒤져도 안 나옵니다.**")

    빈필수 = [r for r in 필수 if r in 못찾음]
    return {"원천": 원천, "태그": 태그, "못찾음": 못찾음,
            "못찾은이름": {str(r): 행이름.get(r, "?") for r in 못찾음},
            "빈필수": 빈필수,
            "빈필수이름": {str(r): 행이름.get(r, "?") for r in 빈필수},
            "검산행": 검산행, "수식칸": list(수식칸), "소계대조": 소계대조,
            "행없는계정": 행없는계정, "경고": 경고,
            "비용표시": 비용표시, "단일표시": 단일표시,
            "기타후보": 기타후보, "주의": 주의, "원천근거": 원천근거,
            "영업이익차": 영업이익차, "줄없음": 줄없음, "섞인30": list(dict.fromkeys(섞인30)), "구획자동": 구획자동}


항등식불일치 = "불일치: "       # 앵커 항등식 글의 머리(넥센 6차 결함 3, em-dash 를 뺐다). 뒤를 자를 때 이 길이를 쓴다


def _구조단절문턱():
    """`dart_원천문턱.json` 의 「구조단절신호」 묶음(판단값). 못 읽으면 {} (부르는 쪽이 종전 기본을 쓴다)."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json"), encoding="utf-8"))
        return d.get("구조단절신호") or {}
    except Exception:                                          # noqa: BLE001
        return {}


_해이음 = "\u2192"     # 구조단절후보 「해」 의 두 해 사이 표(종전 꼴 그대로). 거친바퀴._구조해 가 이 글자로 자른다. 바꾸면 그쪽도 바꾼다


def _단절해글(a, b):
    return "%d%s%d" % (a, _해이음, b)


def 앵커네줄(연간, 단일표시=단일표시기본, 제외해=(), 뒤해비교=True, 원문신호=None):
    """앵커 시계열의 해마다 **매출·매출원가·판관비·영업이익** 네 줄 — `조립()` 과 같은 규칙.

    2026-09-13 신설(펄어비스 실측). A2a 가 손으로 뽑을 때 2017~2023 은 「영업수익」이
    `-표준계정코드 미사용-` 이라 태그로는 매출이 비고, `dart_TotalSGA` 태그의 값(=영업비용 총액)을
    판관비로 읽을 뻔했다. 여기서는 이름 폴백과 단일 표시 판정을 조립과 똑같이 태운다.
    """
    해들 = sorted(연간)
    if not 해들:
        return {"시계열": [], "부호전환": [], "부호전환횟수": 0}
    # 2026-12-03 5차 결함 10: 뒤 해 사업보고서가 있는 해는 그 보고서의 전기 비교값(재분류 반영)으로 본다, 13번 실적 열과 같은 규칙(`_뒤해비교`)
    비교 = _뒤해비교(연간, 제외해) if 뒤해비교 else {}

    def 짓기(뒤해):
        목록 = {y: (비교[y][0] if (뒤해 and y in 비교) else 연간[y]) for y in 해들}
        return [([(목록[y], "thstrm_amount")], (목록[y], "thstrm_amount", None)) for y in 해들]
    o = 조립(짓기(True), 단일표시, ["FY%d" % y for y in 해들], 줄없음채움=False)
    if 비교:                         # 13번 행 값이 반올림 안에서 같은 재무제표는 원 보고서로 되돌린다(폴더조립과 같은 규칙)
        되돌릴 = _뒤해되돌림(비교, 조립(짓기(False), 단일표시, ["FY%d" % y for y in 해들], 줄없음채움=False)["원천"], o["원천"], 해들)
        if 되돌릴:
            비교 = _뒤해비교(연간, 제외해, 되돌릴=되돌릴)
            o = 조립(짓기(True), 단일표시, ["FY%d" % y for y in 해들], 줄없음채움=False)
    차표 = {x["열"]: x for x in o.get("영업이익차") or []}
    줄 = []
    for i, y in enumerate(해들):
        b = o["비용표시"][i]
        r = {"사업연도": y,
             "매출": o["원천"]["62"][i], "매출원가": o["원천"]["63"][i],
             "판관비": o["원천"]["65"][i],
             # 공시 영업이익(조립이 66 을 워크북 수식 값으로 바꿨으면 `검산행.66_공시` — S10-13). 앵커 항등식은 공시 값으로 본다
             "영업이익": ((o.get("검산행") or {}).get("66_공시") or [None] * len(해들))[i] if ((o.get("검산행") or {}).get("66_공시") or [None] * len(해들))[i] is not None else o["원천"]["66"][i],
             "비용표시": b["표시"], "영업비용총액": b["영업비용총액"],
             "손익출처": (비교[y][1]["손익"] if y in 비교 else _보고서표지(연간[y], y) + " 당기")}
        if b["표시"] == "단일":
            r["주의"] = ("단일 표시 — 판관비 칸은 %s" % (
                "영업비용 총액(판관비 아님)" if 단일표시 != "안붓기" else "비움"))
        if r["매출"] and r["영업이익"] is not None:
            r["영업이익률"] = round(r["영업이익"] / r["매출"], 4)
        # **해마다 항등식** — 매출 − 매출원가 − 판관비 = 영업이익 (2026-10-16, S1 리뷰). 실측(NAVER 2022): 영업비용이
        # −6.9조(부호 반전)로 와 회전일수가 음수로 나갔다. 어긋난 해는 범위 산정(회전일수 · 국면)에서 빼라고 표시한다.
        매, 원, 판, 영 = r["매출"], r["매출원가"], r["판관비"], r["영업이익"]
        if None in (매, 판, 영) or not 매:
            r["항등식"] = "재료 없음"
        elif abs(매 - (원 or 0.0) - 판 - 영) <= max(1.0, abs(매) * 0.001):
            r["항등식"] = "일치"
        elif abs(매 - (원 or 0.0) + 판 - 영) <= max(1.0, abs(매) * 0.001) and 판 < 0:
            r["항등식"] = 항등식불일치 + "판관비(영업비용) 부호 반전(크기로 읽으면 맞는다)"
        elif 원 is not None and abs(매 + 원 - abs(판) - 영) <= max(1.0, abs(매) * 0.001) and 원 < 0:
            r["항등식"] = 항등식불일치 + "매출원가 부호 반전(크기로 읽으면 맞는다)"
        else:
            같은줄 = (차표.get("FY%d" % y) or {}).get("같은줄") or []
            r["항등식"] = 항등식불일치 + "차 %s%s" % ("{:,.0f}".format(매 - (원 or 0.0) - 판 - 영),
                                          ("(판관비 밖에 따로 표시된 「%s」 와 금액이 같음, 그 줄을 판관비에 더해 읽으면 닫힘)" % "」 · 「".join(같은줄))
                                          if 같은줄 else "")
            if 같은줄:
                r["따로표시줄"] = 같은줄
        줄.append(r)
    전환, 이전 = [], None
    for r in 줄:
        if r["영업이익"] is None or not r["매출"]:
            continue
        s = 1 if r["영업이익"] >= 0 else -1
        if 이전 is not None and s != 이전[1]:
            전환.append("%d→%d" % (이전[0], r["사업연도"]))
        이전 = (r["사업연도"], s)
    # **구조 단절 후보** — 매출이 전년 대비 1/3 미만이거나 3배를 넘는 해(분할 · 합병 · 부분 연도 · 연결 범위 변화).
    # 끊을지는 사람이 정한다(CLAUDE.md 「앵커 표를 구조 블록으로 끊는다」) — 도구는 자리만 짚는다.
    단절 = []
    문배 = float((_구조단절문턱().get("매출배수") or {}).get("값") or 3.0)    # 7차 회차 8번: 문턱을 dart_원천문턱.json 으로 옮겼다(판단값)
    for a, b in zip(줄, 줄[1:]):
        if a["매출"] and b["매출"] and a["매출"] > 0 and b["매출"] > 0:
            배 = b["매출"] / a["매출"]
            if 배 > 문배 or 배 < 1 / 문배:
                단절.append({"해": "%d→%d" % (a["사업연도"], b["사업연도"]), "매출배수": round(배, 2),
                           "의심": ("%d 이 부분 연도(설립 · 분할 직후)일 수 있다" % a["사업연도"]) if 배 > 3.0
                           else ("%d 에 사업 처분 · 분할이 있었을 수 있다" % b["사업연도"])})
    if 원문신호:
        _신호단절(줄, 단절, 원문신호)
    어긋난해 = [r["사업연도"] for r in 줄 if str(r.get("항등식", "")).startswith(항등식불일치.strip(": "))]
    return {"시계열": 줄, "부호전환": 전환, "부호전환횟수": len(전환), "단일표시": 단일표시,
            "항등식_어긋난해": 어긋난해, "구조단절후보": 단절}


# ── 구조 단절 신호 (2026-12-03 · 7차 회차 결함 8) ─────────────────────────────────────────
# 종전에는 매출 배수(3배 · 1/3) 하나로만 구조 단절을 짚었다. 대한유화 2025 ㈜한주 편입(관계기업이 종속기업으로)은 매출이 약 1.1배라
# 걸리지 않았고, 매출성장 범위와 증가율 이력에 편입 해가 섞였다. 그해 사업보고서 원문과 13번 잔액에서 신호 넷을 센다.
#   범위   「연결대상회사의 변동내용」 표의 신규연결(사유가 취득 · 인수 · 합병) · 연결제외(사유가 처분 · 매각 · 분할)
#   결합   연결 주석 「사업결합」 의 당기 표(「취득한 사업의 기여수익」 의 매출액이 있으면 같이 적는다)
#   비지배 13번 57 의 전년 대비 변동 / 자본총계(56 + 57)
#   관계   13번 20 의 전년 대비 변동 / 자산총계(33), 그리고 전년 잔액 대비 변동률
# 신호가 최소신호수 이상인 해를 후보로 올린다. 문턱은 `dart_원천문턱.json` 「구조단절신호」(판단값). 끊을지는 사람이 정한다(도구는 자리와 표지만).
def _낱말맞음(글, 낱말들):
    글 = re.sub(r"\s+", "", 글 or "")
    return next((w for w in 낱말들 if re.sub(r"\s+", "", w) in 글), None)


def 구조신호(raw, 해들, 원천=None, 열이름=None):
    """{해: [{"종류": 범위편입 · 범위제외 · 사업결합 · 비지배지분 · 관계기업, "글": …, "출처": …, ("기여매출": 원), ("기여매출후보": 원)}]}. 원문이 없는 해는 13번 신호만.
    `기여매출후보` 는 수익과 이익이 갈리지 않은 표의 「수익(손실)」 줄이라 이익일 수 있다. 크기 판단에 쓰지 않는다."""
    문턱 = _구조단절문턱()
    취득 = (문턱.get("취득사유낱말") or {}).get("값") or ["취득", "인수", "합병", "편입"]
    처분 = (문턱.get("처분사유낱말") or {}).get("값") or ["처분", "매각", "양도", "분할"]
    기여낱 = [re.sub(r"\s+", "", w) for w in ((문턱.get("기여매출줄낱말") or {}).get("값") or [])]     # 판정 5회차 J5-1(파일에 없으면 걸지 않는다)
    이익낱 = (문턱.get("기여이익줄낱말") or {}).get("값") or ["이익", "손익"]
    낸 = {}
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import 공시표 as G                                       # noqa: PLC0415
    except Exception:                                          # noqa: BLE001
        G = None
    for y in sorted(해들):
        신 = []
        길들 = sorted(glob.glob(os.path.join(raw, "사업%d" % y, "[0-9]" * 14 + ".xml")))[-1:] if (G and raw) else []
        길들 += sorted(glob.glob(os.path.join(raw, "사업%d" % y, "[0-9]" * 14 + "_00761.xml"))) if (G and raw) else []
        봤다 = set()
        취 = {"표": {}, "글": set(), "끝": None, "열값": None, "이름": {}, "편입뒤": []}     # 판정 6회차 D6-2 · J6-2. 사업결합 주석의 취득일 재료
        편입이름 = set()                                       # 12차 코웨이 Q3. 그해 신규연결 회사 이름(견줌 꼴)
        for 길 in 길들:
            문 = G.읽기(길)
            if not 문:
                continue
            첨부 = "_" in os.path.basename(길)
            이름 = os.path.basename(길)
            _취득일모으기(G, 문, 첨부, y, 취)
            _편입뒤매출모으기(G, 문, 첨부, 취, 이름)
            for 표 in 문["표"]:
                맥 = G.맥락(표)
                if not 첨부 and re.search(r"연결대상\s*회사의\s*변동", 맥):
                    for r in 표["격자"][1:]:
                        칸들 = [c.strip() for c in r if c is not None]
                        if len(칸들) < 3 or 칸들[1] in ("", "-", "해당없음", "해당사항없음"):
                            continue
                        구 = G.표준(칸들[0])
                        if "신규" in 구 and _낱말맞음(칸들[-1], 취득):
                            편입이름.add(_회사이름꼴(칸들[1]))
                            신.append({"종류": "범위편입", "글": "신규연결 %s(%s)" % (칸들[1], 칸들[-1]), "출처": "%s 연결대상회사의 변동내용" % 이름})
                        elif "제외" in 구 and _낱말맞음(칸들[-1], 처분):
                            신.append({"종류": "범위제외", "글": "연결제외 %s(%s)" % (칸들[1], 칸들[-1]), "출처": "%s 연결대상회사의 변동내용" % 이름})
                    continue
                if (표["연결"] is True or 첨부) and re.search(r"사업\s*결합", " ".join(표["제목경로"][-1:])) and _당기표인가(표) and "결합" not in 봤다:
                    봤다.add("결합")
                    신.append({"종류": "사업결합", "글": "연결 주석 「%s」 당기 표" % 표["제목경로"][-1], "출처": 이름})
                if (표["연결"] is True or 첨부) and re.search(r"사업\s*결합", " ".join(표["제목경로"][-1:])) and re.search(r"기여\s*수익", 맥):
                    배 = G.단위배수(표.get("단위")) or 1.0
                    for 줄이름, 칸, _i in G.줄들(표):
                        if G.표준(줄이름).startswith("매출"):
                            v = next((G.수(c) for c in 칸 if G.수(c) is not None), None)
                            if v is not None:
                                for x in 신:
                                    if x["종류"] == "사업결합" and "기여매출" not in x:
                                        x["기여매출"] = v * 배
                                        x["글"] += ", 취득한 사업의 기여 매출 %s원" % "{:,.0f}".format(v * 배)
                            break
                # 판정 5회차 J5-1. 사업결합 당기 표의 「취득일 이후 피취득자의 수익(손실)」 꼴 줄(낱말은 판단값 `기여매출줄낱말`).
                # 이름에 매출이 있거나 같은 표에 이익 줄이 따로 있을 때만 기여매출이다. 아니면 이익일 수 있어 `기여매출후보` 로만 적는다
                if (표["연결"] is True or 첨부) and re.search(r"사업\s*결합", " ".join(표["제목경로"][-1:])) and _당기표인가(표) \
                        and not any(x.get("기여매출") or x.get("기여매출후보") for x in 신 if x["종류"] == "사업결합"):
                    배 = G.단위배수(표.get("단위")) or 1.0
                    줄 = [(G.표준(n), 칸) for n, 칸, _i in G.줄들(표)]
                    합계열 = any(re.fullmatch(r"(합계|계|총계)", G.표준(c or "")) for c in ((표.get("격자") or [[]])[0] or []))
                    for 이, 칸 in 줄:
                        if not any(이.startswith(w) for w in 기여낱):
                            continue
                        수들 = [G.수(c) for c in 칸 if G.수(c) is not None]
                        if not 수들:
                            continue
                        v = (수들[-1] if 합계열 else sum(수들)) * 배
                        갈림 = "매출" in 이 or any(m != 이 and m.startswith("취득일이후") and any(w in m for w in 이익낱) for m, _c in 줄)
                        if 갈림 and not 합계열:                    # 판정 6회차 J6-2. 열(피취득 회사)마다 값. 같은 표의 취득일 줄과 열로 짝짓는다
                            취["열값"] = (id(표), _열값(G, 표, 이, 배))
                        for x in 신:
                            if x["종류"] == "사업결합":
                                if 갈림:
                                    x["기여매출"] = v
                                    x["글"] += ", 취득일 이후 피취득자 수익 %s원(%s)" % ("{:,.0f}".format(v), "합계 열" if 합계열 else "%d열 합" % len(수들))
                                else:
                                    x["기여매출후보"] = v
                                    x["글"] += ", 기여매출 후보(이익일 수 있음) %s원" % "{:,.0f}".format(v)
                                break
                        break
        _편입뒤매출싣기(신, 취, 편입이름)
        _취득일싣기(신, 취, y)
        # 13번 잔액 신호(FY 열만 · 전년 열이 있을 때)
        if 원천 and 열이름 and ("FY%d" % y) in 열이름 and ("FY%d" % (y - 1)) in 열이름:
            i, j = 열이름.index("FY%d" % y), 열이름.index("FY%d" % (y - 1))

            def 값(r, k):
                v = (원천.get(str(r)) or [None] * len(열이름))[k]
                return v if isinstance(v, (int, float)) else None
            지, 비, 비전 = 값(56, i), 값(57, i), 값(57, j)
            자본 = (지 or 0.0) + (비 or 0.0)
            몫 = float((문턱.get("비지배지분몫") or {}).get("값") or 0.05)
            if 비 is not None and 비전 is not None and 자본 > 0 and abs(비 - 비전) >= 몫 * 자본:
                신.append({"종류": "비지배지분", "글": "57 비지배지분 %s원에서 %s원(자본총계의 %.1f%%)" % ("{:,.0f}".format(비전), "{:,.0f}".format(비), abs(비 - 비전) / 자본 * 100),
                          "출처": "13번 57", "방향": "편입" if 비 > 비전 else "제외"})
            관, 관전, 자산 = 값(20, i), 값(20, j), 값(33, i)
            몫2 = float((문턱.get("관계기업몫") or {}).get("값") or 0.03)
            률 = float((문턱.get("관계기업변동률") or {}).get("값") or 0.5)
            if 관 is not None and 관전 and 자산 and abs(관 - 관전) >= 몫2 * 자산 and abs(관 - 관전) >= 률 * abs(관전):
                신.append({"종류": "관계기업", "글": "20 관계기업투자 %s원에서 %s원(자산총계의 %.1f%%, 전년 잔액의 %.0f%%)"
                          % ("{:,.0f}".format(관전), "{:,.0f}".format(관), abs(관 - 관전) / 자산 * 100, abs(관 - 관전) / abs(관전) * 100),
                          "출처": "13번 20"})
        if 신:
            낸[y] = 신
    return 낸


# ── 사업결합 취득일 (판정 6회차 D6-2 · J6-2) ─────────────────────────────────────────
# 기여매출은 취득일 뒤 몫이다. 연중 늦은 취득이면 한 해 크기보다 작다. 사업결합 주석에서 취득일을 읽어 사업결합 신호에 `취득일` 로 싣고,
# 기여매출이 있으면 취득일 뒤 개월 수(`기여매출_개월`, 반달 단위)와 연환산 값(`기여매출_연환산` = 기여매출 × 12 ÷ 개월)을 함께 둔다.
# 크기 판단은 이 도구가 하지 않는다(판단 재료만). 읽는 곳은 둘이다.
#   표  사업결합 당기 표의 「취득일」 꼴 줄(줄 이름은 판단값 `취득일줄낱말`). 열마다 날짜이고, 같은 표의 기여매출 줄과 열로 짝짓는다
#   글  사업결합 주석(연결 · 첨부 감사보고서)의 문단에서 그 해 날짜 가운데 앞 · 뒤 글에 `취득일글낱말` 이 붙은 것
_취득날짜꼴 = re.compile(r"((?:19|20)\d{2})\s*(?:[-./]|년)\s*(\d{1,2})\s*(?:[-./]|월)\s*(\d{1,2})\s*일?")


def _날짜(y, mo, d):
    import datetime as _dt                                     # noqa: PLC0415
    try:
        return _dt.date(int(y), int(mo), int(d))
    except ValueError:
        return None


def _취득일모으기(G, 문, 첨부, y, 취):
    """문서 하나에서 y 해 사업결합의 취득일 재료를 `취` 에 모은다. 표 줄 {표: {열: 날짜}}, 글 날짜 집합, 회계기간 끝, 피취득 회사 이름(열)."""
    문턱 = _구조단절문턱()
    줄낱 = [re.sub(r"\s+", "", w) for w in ((문턱.get("취득일줄낱말") or {}).get("값") or [])]
    이름낱 = [re.sub(r"\s+", "", w) for w in ((문턱.get("피취득자이름줄낱말") or {}).get("값") or [])]
    글낱 = (문턱.get("취득일글낱말") or {}).get("값") or {}
    앞낱 = [re.sub(r"\s+", "", w) for w in (글낱.get("앞") or [])] if isinstance(글낱, dict) else []
    뒤낱 = [re.sub(r"\s+", "", w) for w in (글낱.get("뒤") or [])] if isinstance(글낱, dict) else []
    문장낱 = [re.sub(r"\s+", "", w) for w in (글낱.get("문장") or [])] if isinstance(글낱, dict) else []
    기 = 문.get("기간") or {}
    if 취["끝"] is None and isinstance(기.get("끝"), str):
        d = _날짜(*기["끝"].split("-")) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", 기["끝"]) else None
        if d and d.year == y:
            취["끝"] = d
    if not 줄낱 and not (앞낱 or 뒤낱):
        return                                                     # 낱말이 파일에 없으면 읽지 않는다
    for 표 in 문["표"]:
        if not ((표["연결"] is True or 첨부) and re.search(r"사업\s*결합", " ".join(표["제목경로"][-1:])) and _당기표인가(표)):
            continue
        for r in 표.get("격자") or []:
            머 = G.표준(r[0] if r else "")
            if 머 in 줄낱:
                열 = {}
                for j, c in enumerate(r[1:], 1):
                    mo = _취득날짜꼴.fullmatch((c or "").strip())
                    d = _날짜(*mo.groups()) if mo else None
                    if d:
                        열[j] = d
                if 열:
                    취["표"].setdefault(id(표), 열)
            elif 머 in 이름낱:
                취["이름"].setdefault(id(표), {j: (c or "").strip() for j, c in enumerate(r[1:], 1) if (c or "").strip()})
    for 경로, 글 in 문.get("글") or []:
        if not re.search(r"사업\s*결합", " ".join(경로[-1:])) or not (첨부 or G._연결(list(경로)) is True):
            continue
        for mo in _취득날짜꼴.finditer(글):
            d = _날짜(*mo.groups())
            if not d or d.year != y:
                continue
            앞, 뒤 = re.sub(r"\s+", "", 글[max(0, mo.start() - 15):mo.start()]), re.sub(r"\s+", "", 글[mo.end():mo.end() + 12])
            if any(w in 앞 for w in 앞낱) or any(뒤.startswith(w) or w in 뒤[:8] for w in 뒤낱):
                취["글"].add(d)
                continue
            # 12차 코웨이 Q3 · M9. 날짜로 문장을 열고 같은 문장 안에 편입 · 취득을 적는 꼴(낱말은 판단값 `취득일글낱말.문장`)
            if 문장낱:
                머리 = re.sub(r"[\s\-·•]+|\(\d+\)", "", re.split(r"다\.", 글[:mo.start()])[-1])
                문장 = re.split(r"다\.", 글[mo.end():], maxsplit=1)[0]
                if not 머리 and not _취득날짜꼴.search(문장) and any(w in re.sub(r"\s+", "", 문장) for w in 문장낱):
                    취["글"].add(d)


def _회사이름꼴(s):
    """회사 이름 견줌 꼴: 각주 표지 · 빈칸 · 문장부호를 빼고 소문자."""
    return re.sub(r"[\s.,()㈜·]|주식회사", "", re.sub(r"\(\s*주\s*\d+\s*\)", "", s or "")).lower()


def _편입뒤매출모으기(G, 문, 첨부, 취, 출처):
    """12차 코웨이 Q3. 종속기업 요약 재무 당기 표에서 각주가 「편입 이후」 인 줄의 매출을 `취["편입뒤"]` 에 모은다(낱말은 판단값 `편입뒤매출표`)."""
    낱 = (_구조단절문턱().get("편입뒤매출표") or {}).get("값") or {}
    회사머리 = [re.sub(r"\s+", "", w) for w in (낱.get("회사머리") or [])]
    매출머리 = [re.sub(r"\s+", "", w) for w in (낱.get("매출머리") or [])]
    각주낱 = [re.sub(r"\s+", "", w) for w in (낱.get("편입뒤각주") or [])]
    if not (회사머리 and 매출머리 and 각주낱):
        return                                                     # 낱말이 파일에 없으면 읽지 않는다
    for 표 in 문["표"]:
        if not (표["연결"] is True or 첨부) or not _당기표인가(표):
            continue
        열 = [G.표준(x) for x in (표.get("열이름") or [])]
        if not 열 or 열[0] not in 회사머리:
            continue
        j = next((k for k, x in enumerate(열) if k and "전기" not in x and any(x.endswith(w) for w in 매출머리)), None)
        if j is None:
            continue
        각주글 = " ".join(str(x) for x in (표.get("뒷글") or []) + (표.get("앞글") or [])[-2:])
        배 = G.단위배수(표.get("단위")) or 1.0
        for r in (표.get("격자") or [])[표.get("머리줄수") or 1:]:
            if not r or len(r) <= j:
                continue
            표지 = re.search(r"\(\s*주\s*(\d+)\s*\)", r[0] or "")
            if not 표지:
                continue
            주 = re.search(r"\(\s*주\s*%s\s*\)(.*?)(?=\(\s*주\s*\d+\s*\)|$)" % 표지.group(1), 각주글)
            if not (주 and any(w in re.sub(r"\s+", "", 주.group(1)) for w in 각주낱)):
                continue
            v = G.수(r[j])
            취["편입뒤"].append({"이름": _회사이름꼴(r[0]), "원이름": re.sub(r"\(\s*주\s*\d+\s*\)", "", r[0]).strip(),
                              "값": (v or 0.0) * 배, "출처": 출처, "각주": "(주%s) %s" % (표지.group(1), re.split(r"(?<=다\.)", 주.group(1).strip(), maxsplit=1)[0][:60])})


def _편입뒤매출싣기(신, 취, 편입이름):
    """그해 신규연결 회사(편입이름) 줄의 편입 뒤 매출 합을 사업결합 신호의 `기여매출` 로 싣는다. 사업결합 주석의 기여매출이 있으면 건드리지 않는다."""
    x = next((t for t in 신 if t.get("종류") == "사업결합"), None)
    if x is None or x.get("기여매출") is not None or not 편입이름:
        return
    줄 = {}
    for z in 취.get("편입뒤") or []:
        if z["이름"] in 편입이름:
            줄.setdefault(z["이름"], z)                               # 같은 회사가 본문 · 첨부에 두 번 나오면 하나만
    if not 줄:
        return
    합 = sum(z["값"] for z in 줄.values())
    출처 = next(iter(줄.values()))["출처"]
    x["기여매출"] = 합
    x["기여매출출처"] = "종속기업 요약 재무 당기 표(%s) 편입 뒤 매출, 회사별 단독 값(내부거래 제거 전)" % 출처
    x["글"] += ", 종속기업 요약 표의 편입 뒤 매출 %s원(%s. %s)" % ("{:,.0f}".format(합), " · ".join("%s %s" % (z["원이름"], "{:,.0f}".format(z["값"])) for z in 줄.values()),
                                                      next(iter(줄.values()))["각주"])


def _열값(G, 표, 이, 배):
    """기여매출 줄(빈칸을 뺀 이름 이)의 열마다 값 {열: 값}."""
    for r in 표.get("격자") or []:
        if r and G.표준(r[0]) == 이:
            return {j: G.수(c) * 배 for j, c in enumerate(r[1:], 1) if G.수(c) is not None}
    return {}


def _개월(D, 끝):
    """취득일 D 뒤 회계기간 끝까지 개월 수(반달 단위). 셈 꼴이지 판단값이 아니다."""
    return round(((끝 - D).days / (365.25 / 12)) * 2) / 2 if (D and 끝 and 끝 >= D) else None


def _취득일싣기(신, 취, y):
    """모은 취득일을 y 해 사업결합 신호에 싣는다. 기여매출이 있으면 개월 수와 연환산 값도 둔다(판단 재료. 크기 판단은 거친 바퀴가 한다)."""
    x = next((t for t in 신 if t.get("종류") == "사업결합"), None)
    if x is None:
        return
    import datetime as _dt                                     # noqa: PLC0415
    끝 = 취["끝"] or _dt.date(y, 12, 31)
    짝 = None
    if 취["열값"] and 취["열값"][0] in 취["표"]:
        tid, 값들 = 취["열값"]
        날 = 취["표"][tid]
        이름 = 취["이름"].get(tid) or {}
        if 값들 and set(값들) <= set(날):
            짝 = [{"이름": 이름.get(j), "취득일": 날[j].isoformat(), "기여매출": 값들[j], "개월": _개월(날[j], 끝)} for j in sorted(값들)]
    날들 = sorted({d for 열 in 취["표"].values() for d in 열.values() if d.year == y} | 취["글"])
    if not 날들:
        return
    x["취득일"] = 날들[0].isoformat() if len(날들) == 1 else [d.isoformat() for d in 날들]
    v = x.get("기여매출") if isinstance(x.get("기여매출"), (int, float)) else None
    덧 = []
    if 짝:
        for z in 짝:
            z["연환산"] = (z["기여매출"] * 12 / z["개월"]) if z["개월"] else None      # 취득일 뒤 0개월(기말 취득)은 한 해 크기를 모른다
        x["기여매출_명세"] = 짝
        빠짐 = [z for z in 짝 if z["연환산"] is None]
        if v is not None and len(빠짐) < len(짝):
            x["기여매출_연환산"] = sum(z["연환산"] for z in 짝 if z["연환산"] is not None)
        if 빠짐:
            x["기여매출_연환산빠짐"] = ["%s(취득일 %s)" % (z["이름"] or "이름 미확인", z["취득일"]) for z in 빠짐]
        덧.append("취득일 %s" % " · ".join("%s%s %s개월" % ((z["이름"] + " ") if z["이름"] else "", z["취득일"], ("%g" % z["개월"]) if z["개월"] is not None else "?") for z in 짝))
    elif len(날들) == 1:
        덧.append("취득일 %s" % 날들[0].isoformat())
        개 = _개월(날들[0], 끝)
        if v is not None and 개 is not None:
            x["기여매출_개월"] = 개
            if 개 > 0:
                x["기여매출_연환산"] = v * 12 / 개
    else:
        덧.append("취득일 %s(건별 기여매출을 못 짝지어 연환산하지 않음)" % " · ".join(d.isoformat() for d in 날들))
    if v is not None and x.get("기여매출_연환산") is not None:
        덧.append("기여매출은 취득일 뒤 몫%s, 연환산 %s원%s" % ((" %g개월" % x["기여매출_개월"]) if x.get("기여매출_개월") is not None else "",
                                                       "{:,.0f}".format(x["기여매출_연환산"]),
                                                       ("(%s 은 취득일 뒤 개월이 없어 빠짐. 다음 해에 한 해 몫이 든다)" % " · ".join(x["기여매출_연환산빠짐"]))
                                                       if x.get("기여매출_연환산빠짐") else ""))
    x["글"] += ", " + ". ".join(덧)


def _신호단절(줄, 단절, 원문신호):
    """신호가 최소신호수 이상인 해를 `단절`(구조단절후보)에 더하고 앵커 `줄` 에 「구조표지」 를 단다. 매출 배수로 이미 짚은 해는 그 항목에 신호를 붙인다."""
    최소 = int((_구조단절문턱().get("최소신호수") or {}).get("값") or 2)
    해줄 = {r["사업연도"]: r for r in 줄}
    for y in sorted(원문신호):
        신 = 원문신호[y]
        if len({x["종류"] for x in 신}) < 최소 or y not in 해줄 or (y - 1) not in 해줄:
            continue
        제외 = any(x["종류"] == "범위제외" or x.get("방향") == "제외" for x in 신) and not any(x["종류"] in ("범위편입", "사업결합") for x in 신)
        뜻 = "제외" if 제외 else "편입"
        # 판정 6회차 J6-4. 첫 신호와 같은 종류(범위편입 따위)가 여럿이면 편입 회사가 여럿이다. 모두 이름을 적는다
        글 = "연결 범위 변동(%s 전후) 신호 %d(%s): %s" % (뜻, len(신), " · ".join(dict.fromkeys(x["종류"] for x in 신)),
                                                 " · ".join(x["글"] for x in 신 if x["종류"] == 신[0]["종류"]))   # 신호 낱낱은 「신호」 에
        해글 = _단절해글(y - 1, y)
        있던 = next((x for x in 단절 if x.get("해") == 해글), None)
        if 있던:
            있던["의심"] = "%s. %s" % (있던["의심"], 글)
            있던["신호"] = 신
            있던["종류"] = 뜻
            continue
        a, b = 해줄[y - 1].get("매출"), 해줄[y].get("매출")
        단절.append({"해": 해글, "매출배수": round(b / a, 2) if (a and b and a > 0) else None, "의심": 글, "신호": 신,
                   "근거": "신호", "종류": 뜻, "앞해뺌": False})
        for r in 줄:
            u = r["사업연도"]
            r.setdefault("구조표지", "%s 전" % 뜻 if u < y else ("%s 해(기중이면 부분 연결)" % 뜻 if u == y else
                                                         ("%s 뒤 첫 온전한 해" % 뜻 if u == y + 1 else "%s 뒤" % 뜻)))


# ── 주석 표 보충 (2026-12-03 · 2차 회차 결함 8, 1차 18) ─────────────────────────────────────
# 재무제표 API 에 줄이 없는 셋을 원문 주석 표에서 읽는다. 읽는 곳은 `_raw/사업YYYY/`, `_raw/반기/` 같은 원문 XML(dart_fetch --원문)이다.
#   39 · 47 리스부채   기타금융부채 같은 묶음 줄의 구성 명세에서 「리스부채」 줄. 구성 합이 13번 어느 줄과 같은지로 묶인 줄을 가리고,
#                      그 줄에서 리스 몫을 빼 39 · 47 로 옮긴다(소계는 그대로). 묶인 줄을 못 가리면 옮기지 않고 「묶임」 을 원천근거에 적는다
#   77 · 78 상각       현금흐름표 주석의 조정 내역(「감가상각비(에 대한 조정)」 · 「무형자산상각비(에 대한 조정)」). 태그 77 · 78 과 같은 개념이다.
#                      그 표가 없으면 유형자산 · 무형자산 변동표의 상각 줄(합계 열)을 쓰고 범위가 다르다는 것을 적는다
#   75 이자비용(단독)  금융원가(금융비용) 명세의 「이자비용」 줄. 없으면 현금흐름표 주석의 「이자비용」 조정 줄
# API 값이 있는 칸은 건드리지 않는다. 열 하나에 원문 하나: FYyyyy = 사업yyyy, 당기 = 기준일 보고서(반기 · 1분기 · 3분기, 연말이면 사업).
# 표 · 열 고르기는 원문 꼴 규칙이다(회사 · 업종 이름 없음). 당기 · 당반기 표를 쓰고 전기 · 전반기 표는 건너뛴다. 누적 열이 있으면 누적 열.

_주석리스표 = r"기타\s*(유동|비유동)?\s*금융\s*부채|기타\s*채무|금융\s*부채의?\s*(내역|구성)"
_주석현금표 = r"현금\s*흐름"
_주석금융표 = r"금융\s*(원가|비용)"
_전기앞글 = re.compile(r"^\s*[<(]?\s*전(전)?\s*(기|반기|분기)")      # 「전기」 · 「전반기말」 · 「전기>」 처럼 전기 표의 머리 글로 시작하는 것만


def _원문들(raw, 열이름, 기준일):
    """열마다 주석을 읽을 원문 XML 후보(본문 먼저, 그다음 첨부 감사보고서). {열: [경로 …]}."""
    낸 = {}
    for 열 in 열이름:
        if 열.startswith("FY"):
            폴더 = ["사업%s" % 열[2:]]
        elif 기준일[5:] == "12-31":
            폴더 = ["사업%s" % 기준일[:4]]
        else:
            폴더 = {"03": ["1분기"], "06": ["반기"], "09": ["3분기"]}.get(기준일[5:7], ["반기", "1분기", "3분기"])
        길 = []
        for f in 폴더:
            본문 = sorted(glob.glob(os.path.join(raw, f, "[0-9]" * 14 + ".xml")))
            첨부 = sorted(glob.glob(os.path.join(raw, f, "[0-9]" * 14 + "_*.xml")))
            길 += 본문[-1:] + 첨부
        낸[열] = 길
    return 낸


def _주석표들(문, 연결, 첨부=False):
    """그 원문의 연결(또는 별도) 주석 구획 표. 첨부 감사보고서(…_00760 별도 · …_00761 연결 — DART 첨부 번호 관례)는 구획 표지가 없어 그대로 쓴다."""
    표들 = (문 or {}).get("표") or []
    if 첨부:
        return 표들
    있음 = any(t["연결"] is True for t in 표들)
    return [t for t in 표들 if t["연결"] is 연결 or (not 있음 and 연결 and t["연결"] is not True)]


def _당기표인가(표):
    끝 = (표["앞글"][-1] if 표["앞글"] else "")
    끝 = re.sub(r"\(?\s*단\s*위\s*[:：][^)]*\)?", "", 끝).strip()
    return not _전기앞글.search(끝)


def _값열(표):
    """수를 읽을 열 하나: 누적 열 · 당기 열(전기 아님) · 값 열이 하나뿐이면 그것. 못 고르면 None."""
    import 공시표 as G                                           # noqa: PLC0415
    이름 = [G.표준(x) for x in 표["열이름"]]
    수열 = [j for j in range(표["열수"]) if any(G.수(표["격자"][i][j]) is not None for i in range(표["머리줄수"], 표["줄수"]))]
    for j in 수열:
        if "누적" in 이름[j] and not re.search(r"전", 이름[j].replace("누적", "")):
            return j
    for j in 수열:
        if re.search(r"당(기|반기|분기)", 이름[j]) and not re.search(r"전(기|반기|분기)", 이름[j]):
            return j
    if len(수열) == 1:
        return 수열[0]
    합열 = [j for j in 수열 if "합계" in 이름[j]]
    return 합열[-1] if 합열 else None


def _줄값(표, 줄정규식, 뺄정규식=None):
    """당기 표에서 줄 이름이 맞는 첫 줄의 (값 × 단위배수, 줄 이름). 못 찾으면 None."""
    import 공시표 as G                                           # noqa: PLC0415
    배 = G.단위배수(표.get("단위"))
    j = _값열(표)
    if 배 is None or j is None:
        return None
    for 이름, 칸, i in G.줄들(표):
        이름칸 = 표["격자"][i][:len(표["격자"][i]) - len(칸)]
        끝칸 = G.표준(이름칸[-1]) if 이름칸 else ""
        if not (re.search(줄정규식, G.표준(이름)) or re.search(줄정규식, 끝칸)) or (뺄정규식 and re.search(뺄정규식, G.표준(이름))):
            continue
        v = G.칸수(표, i, j, 복사포함=True)
        if v is not None:
            return abs(v) * 배, 이름
    return None


def _표이름(표, 원문길):
    import 공시표 as G                                           # noqa: PLC0415
    제 = " > ".join(x for x in 표["제목경로"][-2:] if x and x != "목 차")
    끝 = re.sub(r"\(?\s*단\s*위\s*[:：][^)]*\)?", "", (표["앞글"][-1] if 표["앞글"] else "")).strip()
    return "%s %s 주석 「%s」%s(단위 %s)" % (os.path.basename(os.path.dirname(원문길)), os.path.basename(원문길), 제 or "표 %d" % 표["번호"],
                                         " %s" % 끝[:30] if 끝 else "", 표.get("단위") or "?")


def _흐름찾기(문서들, 맥락정규식, 줄정규식, 뺄정규식=None, 맥락뺄=None):
    """[(문, 첨부)] 에서 맥락이 맞는 당기 표의 그 줄 — (값, 줄 이름, 표 이름). 못 찾으면 None."""
    import 공시표 as G                                           # noqa: PLC0415
    for 문, 표들 in 문서들:
        for 표 in 표들:
            맥 = G.맥락(표)
            if not re.search(맥락정규식, 맥) or (맥락뺄 and re.search(맥락뺄, 맥)) or not _당기표인가(표):
                continue
            r = _줄값(표, 줄정규식, 뺄정규식)
            if r:
                return r[0], r[1], _표이름(표, 문["경로"])
    return None


def _리스명세(표):
    """기타금융부채 같은 묶음 줄의 구성 명세 표 → {"유동" | "비유동": (리스, 구성 합, 총계 줄 값 | None, 줄 수, 단위배수)} (단위배수를 곱한 원)."""
    import 공시표 as G                                           # noqa: PLC0415
    배 = G.단위배수(표.get("단위"))
    if 배 is None:
        return {}
    낸 = {}
    줄 = G.줄들(표)
    # 꼴 B: 열이 유동 · 비유동으로 갈린 표(당기말 열만)
    열들 = {}
    for j, x in enumerate(표["열이름"]):
        k = G.표준(x)
        if re.search(r"전(기|반기|분기)", k):
            continue
        if "비유동" in k:
            열들.setdefault("비유동", j)
        elif "유동" in k:
            열들.setdefault("유동", j)
    if 열들:
        for 구, j in 열들.items():
            리, 합, 총, n = None, 0.0, None, 0
            for 이름, _c, i in 줄:
                v = G.칸수(표, i, j, 복사포함=True)
                if v is None:
                    continue
                k = G.표준(이름)
                if re.fullmatch(r"(합\s*계|계|총\s*계)", k):
                    총 = v * 배
                    continue
                if "리스부채" in k:
                    리 = v * 배
                합 += v * 배
                n += 1
            if 리 is not None:
                낸[구] = (리, 합, 총, n, 배)
        return 낸
    # 꼴 A: 줄 이름 앞머리가 묶음 줄 이름(「기타 유동 금융부채 리스부채」), 값 열 하나
    j = _값열(표)
    if j is None:
        return {}
    묶 = {}
    for 이름, _c, i in 줄:
        v = G.칸수(표, i, j, 복사포함=True)
        if v is None or not 이름:
            continue
        머리 = 표["격자"][i][0].strip() if 표["격자"][i] else ""
        k0 = G.표준(머리)
        구 = "비유동" if "비유동" in k0 else ("유동" if "유동" in k0 else None)
        if 구 is None:
            continue
        리, 합, 총, n = 묶.get(구, (None, 0.0, None, 0))
        k = G.표준(이름)
        if k == k0:                                     # 총계 줄(이름 칸 둘이 같아 하나로 합쳐짐)
            총 = v * 배
        else:
            if "리스부채" in k[len(k0):]:
                리 = v * 배
            합 += v * 배
            n += 1
        묶[구] = (리, 합, 총, n)
    return {구: x + (배,) for 구, x in 묶.items() if x[0] is not None}


_리스묶음후보 = {"유동": (35, 42, 43, 36), "비유동": (52, 50, 53, 51)}


# 주석에서 상각 · 이자를 찾는 길(맥락 정규식, 줄 정규식, 뺄 줄, 뺄 맥락, 뜻). 앞 길이 먼저다
_상각길 = {77: ((_주석현금표, r"(^|[^가-힣])감가상각비(에대한조정|의?조정)?$", r"사용권|투자부동산|누계|무형", None, "현금흐름표 주석 조정 내역"),
                (r"유형\s*자산", r"감가상각비", r"누계|사용권|투자부동산", r"사용권|투자\s*부동산", "유형자산 변동표(사용권 · 투자부동산 상각 제외)")),
         78: ((_주석현금표, r"무형자산상각비(에대한조정|의?조정)?$", r"누계", None, "현금흐름표 주석 조정 내역"),
                (r"무형\s*자산", r"(무형자산)?상각비", r"누계|기능별|매출원가|판관", r"기능별", "무형자산 변동표"))}
_이자길 = ((_주석금융표, r"(^|[^가-힣])이자비용(\(금융(원가|비용)\))?$", r"리스|확정급여|사채할인", r"범주|순손익", "금융원가 명세"),
         (_주석현금표, r"(^|[^가-힣])이자비용(에대한조정|의?조정)?$", r"리스|확정급여", None, "현금흐름표 주석 조정 내역"))


_묶음상각줄 = r"(감가상각비|유형자산상각비)(및|와|과|,)?(무형자산)?상각비|유무형자산상각비|감가상각비등"   # D&A 가 한 줄로 묶인 CF 조정 줄


def _기간값열(표, 기간):
    """당기 · 전기 가운데 한 기간의 값 열. 당기는 _값열 과 같다(당기 표만). 전기는 당기 표의 전기 열, 또는 전기 표(앞글이 「전기」)의 값 열."""
    import 공시표 as G                                           # noqa: PLC0415
    if 기간 == "당기":
        return _값열(표) if _당기표인가(표) else None
    이름 = [G.표준(x) for x in 표["열이름"]]
    수열 = [j for j in range(표["열수"]) if any(G.수(표["격자"][i][j]) is not None for i in range(표["머리줄수"], 표["줄수"]))]
    if not _당기표인가(표):                                     # 전기 표. 열 이름이 「전기」 거나 값 열이 하나
        for j in 수열:
            if re.search(r"전(기|반기|분기)", 이름[j]) and not re.search(r"전전", 이름[j]):
                return j
        if len(수열) == 1:
            return 수열[0]
        합열 = [j for j in 수열 if "합계" in 이름[j]]
        return 합열[-1] if 합열 else None
    for j in 수열:                                              # 당기 표 안의 전기 열
        if re.search(r"전(기|반기|분기)", 이름[j]) and not re.search(r"당(기|반기|분기)|전전", 이름[j]):
            return j
    return None


def _기간흐름찾기(문서들, 기간, 맥락정규식, 줄정규식, 뺄정규식=None, 맥락뺄=None):
    """_흐름찾기 의 기간판. → (값, 줄 이름, 표 이름) 또는 None."""
    import 공시표 as G                                           # noqa: PLC0415
    for 문, 표들 in 문서들:
        for 표 in 표들:
            맥 = G.맥락(표)
            if not re.search(맥락정규식, 맥) or (맥락뺄 and re.search(맥락뺄, 맥)):
                continue
            j = _기간값열(표, 기간)
            배 = G.단위배수(표.get("단위"))
            if j is None or 배 is None:
                continue
            for 이름, 칸, i in G.줄들(표):
                이름칸 = 표["격자"][i][:len(표["격자"][i]) - len(칸)]
                끝칸 = G.표준(이름칸[-1]) if 이름칸 else ""
                if not (re.search(줄정규식, G.표준(이름)) or re.search(줄정규식, 끝칸)) or (뺄정규식 and re.search(뺄정규식, G.표준(이름))):
                    continue
                v = G.칸수(표, i, j, 복사포함=True)
                if v is not None:
                    return abs(v) * 배, 이름, _표이름(표, 문["경로"])
    return None


def 주석상각(원문길들, 별도=False, 회계연도=None):
    """한 보고서의 원문 XML(본문 + 첨부 감사보고서)에서 감가상각비(유형) · 무형자산상각비 · D&A 를 주석 표로 읽는다. 당기와 전기 두 해.
    2026-12-03 3차 회차: 유사기업 운영지표의 D&A 가 API 현금흐름표에 따로 없는 회사(조정을 한 줄로 묶음)의 대안 길이다.
    → {"당기" | "전기" (회계연도를 주면 그 해 · 앞 해 숫자 키): {"감가상각비": {값, 출처} | None, "무형자산상각비": … | None,
       "D&A": {값, 출처, 구성} | None}, "읽은원문": [경로]}.
    D&A = 감가상각비 + 무형자산상각비(무형이 없으면 감가상각비만, 구성에 적는다). CF 조정 줄이 「감가상각비 및 무형자산상각비」 처럼 묶여 있으면 그 줄을 그대로 쓴다.
    찾는 길은 dart_원천 77 · 78 과 같다."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import 공시표 as G                                       # noqa: PLC0415
    except Exception:                                          # noqa: BLE001
        return {"읽은원문": [], "까닭": "공시표.py 를 못 읽음"}
    문서들, 읽은 = [], []
    for 길 in 원문길들:
        이름 = os.path.basename(길)
        첨부 = "_" in 이름
        if 첨부 and not 이름.endswith("_0076%d.xml" % (0 if 별도 else 1)):
            continue
        문 = G.읽기(길)
        if not 문:
            continue
        읽은.append(길)
        문서들.append((문, _주석표들(문, not 별도, 첨부)))
    낸 = {"읽은원문": 읽은}
    for 기간, 뒤 in (("당기", 0), ("전기", 1)):
        한 = {}
        for 행, 키 in ((77, "감가상각비"), (78, "무형자산상각비")):
            한[키] = None
            for 맥, 줄re, 뺄, 맥뺄, 뜻 in _상각길[행]:
                r = _기간흐름찾기(문서들, 기간, 맥, 줄re, 뺄, 맥뺄)
                if r:
                    한[키] = {"값": r[0], "출처": "%s %s: %s 「%s」" % (기간, 뜻, r[2], r[1])}
                    break
        묶 = _기간흐름찾기(문서들, 기간, _주석현금표, _묶음상각줄, r"누계|사용권")
        if 묶:
            한["D&A"] = {"값": 묶[0], "출처": "%s 현금흐름표 주석 조정 내역: %s 「%s」" % (기간, 묶[2], 묶[1]), "구성": "감가 + 무형(한 줄로 묶인 조정 줄)"}
        elif 한["감가상각비"]:
            무 = 한["무형자산상각비"]
            한["D&A"] = {"값": 한["감가상각비"]["값"] + (무["값"] if 무 else 0.0),
                        "출처": 한["감가상각비"]["출처"] + ((" + " + 무["출처"]) if 무 else ""),
                        "구성": "감가 + 무형" if 무 else "감가만(무형자산상각비 줄 없음)"}
        else:
            한["D&A"] = None
        낸[(회계연도 - 뒤) if 회계연도 else 기간] = 한
    return 낸


def 원문받기(접수번호, 낼곳, 키=None):
    """OpenDART document.xml 로 공시 원문 zip 하나를 받아 낼곳에 푼다(뷰어 우회 없음). → ([xml 경로], 까닭).
    이미 받은 것이 있으면 다시 받지 않는다. 키는 환경변수 OPENDART_API_KEY 를 쓰고 화면 · 파일에 적지 않는다."""
    import zipfile                                             # noqa: PLC0415
    있음 = sorted(glob.glob(os.path.join(낼곳, "%s*.xml" % 접수번호)))
    if 있음:
        return 있음, "캐시"
    키 = 키 or os.environ.get("OPENDART_API_KEY", "")
    if not 키:
        return [], "OPENDART_API_KEY 없음"
    import urllib.parse                                        # noqa: PLC0415
    import urllib.request                                      # noqa: PLC0415
    url = "https://opendart.fss.or.kr/api/document.xml?" + urllib.parse.urlencode({"crtfc_key": 키, "rcept_no": 접수번호})
    try:
        바 = urllib.request.urlopen(url, timeout=60).read()
    except Exception as e:                                     # noqa: BLE001
        return [], "document.xml 호출 실패(%s)" % type(e).__name__
    if 바[:2] != b"PK":
        return [], "원문이 zip 이 아님(앞머리 %r)" % 바[:60].decode("utf-8", "ignore")
    os.makedirs(낼곳, exist_ok=True)
    낸 = []
    with zipfile.ZipFile(io.BytesIO(바)) as z:
        for n in z.namelist():
            if not n.lower().endswith(".xml"):
                continue
            p = os.path.join(낼곳, os.path.basename(n))
            with open(p, "wb") as f:
                f.write(z.read(n))
            낸.append(p)
    return sorted(낸), "신규"


# ── 차입금 명세로 37 · 38 · 45 · 46 가르기 (2026-12-03 · 5차 결함 11) ─────────────────────────────────
# 재무상태표가 「유동차입금」(단기 + 유동성장기 + 유동성사채) · 「차입금(비유동)」(장기차입금 + 사채) 두 줄로만 내면 37 · 46 에 통째로 실리고
# 38 · 45 가 빈다. 주석 「차입금」 의 세부 표(XBRL 꼴: 부모 줄 아래 자식 줄)에서 유동성 몫 · 사채 몫을 읽어 가른다.
#   유동 구획(부모 이름이 「유동」 · 「단기」 로 시작)   이름에 「유동성」 이 있으면 38, 아니면 37(단기차입금 · 단기사채)
#   비유동 구획(부모 이름에 「비유동성부분」 · 「비유동」 으로 시작)   이름에 「사채」 가 있으면 45, 아니면 46
# 구획 자식 합이 13번 37(또는 46) 값과 반올림 여유(단위배수 × (줄 수 + 1)) 안에서 같을 때만 가른다. 38 · 45 에 주석 값을 두고
# 37 · 46 은 「공시 값 − 그 몫」 으로 둔다(두 줄 합 = 공시 총액 그대로). 표 · 열 고르기는 원문 꼴 규칙이다(회사 이름 없음).
_주석차입표 = r"차입금"
_주석차입뺄 = r"담보|재무위험|위험\s*관리|자본\s*관리|약정|공급자|은행\s*차입금|사채의?\s*(상세|세부)|사채에\s*대한|만기|이자율|상환\s*계획"


def _차입금명세(표):
    """반환: {"유동": {"단기": 원, "유동성": 원, "n": 줄 수}, "비유동": {"장기": 원, "사채": 원, "n": 줄 수}, "배": 단위배수} 또는 None."""
    import 공시표 as G                                           # noqa: PLC0415
    배 = G.단위배수(표.get("단위"))
    j = _값열(표)
    if 배 is None or j is None:
        return None
    낸 = {"유동": {"단기": 0.0, "유동성": 0.0, "n": 0}, "비유동": {"장기": 0.0, "사채": 0.0, "n": 0}, "배": 배}
    for _이름, 칸, i in G.줄들(표):
        이름칸 = [G.표준(x) for x in 표["격자"][i][:len(표["격자"][i]) - len(칸)] if (x or "").strip()]
        if len(이름칸) < 2 or 이름칸[-1] == 이름칸[-2]:
            continue                                          # 구획 합계 줄(이름 칸이 겹침) · 부모 없는 줄
        끝, 부모 = 이름칸[-1], 이름칸[-2]
        if "비유동성부분" in 부모 or (부모.startswith("비유동") and "유동성" not in 부모):
            구 = "비유동"
        elif 부모.startswith("유동") or 부모.startswith("단기"):
            구 = "유동"
        else:
            continue
        v = G.칸수(표, i, j, 복사포함=True)
        if v is None:
            continue
        if 구 == "유동":
            낸[구]["유동성" if "유동성" in 끝 else "단기"] += v * 배
        else:
            낸[구]["사채" if "사채" in 끝 else "장기"] += v * 배
        낸[구]["n"] += 1
    if not (낸["유동"]["n"] or 낸["비유동"]["n"]):
        return None
    return 낸


# 7차 회차 9번: 넥센의 차입금 주석은 XBRL 부모 · 자식 줄 꼴이라 위 `_차입금명세` 가 읽었다. 대한유화 원문은 다른 꼴 셋이었다.
#   ① 줄 이름에 종류(「단기차입금」 · 「유동성장기차입금」 · 「장기차입금」 · 「비유동 사채」 · 「차입금, 비유동」), 열은 대주(은행)마다(반기 세부 표 · 요약 표)
#   ② 줄 이름은 모호(「단기차입금 및 유동성장기차입금」), 종류는 열 머리(「단기차입금」 · 「유동성 장기차입금」 · 「… 합계」)(사업보고서 세부 표)
#   ③ 주석 제목이 「차입금 및 담보제공자산」 이라 제목의 「담보」 가 뺄 낱말에 걸려 표 전부가 빠졌다
# 그래서 칸마다 종류를 줄 이름에서 먼저, 모호하면 열 머리에서 읽는다. 「합계 · 소계 · 총계」 가 붙은 종류 머리의 줄 · 열은 더하지 않는다.
# 뺄 낱말은 표 자신의 제목(앞글)에만 대 본다. 가른 결과는 13번 총액과 반올림 안에서 같을 때만 쓴다(`주석보충`).
_차입종류낱말 = r"차입|사채|부채"
_차입합계 = r"합계|소계|총계"
_차입안셀줄 = r"이자율|금리|만기|할인|할증|상환일|%"


def _차입금종류(글):
    """칸 이름 글을 「단기」 · 「유동성」 · 「장기」 · 「사채」 · 「합계」 · 「모호」 · None 으로 가른다."""
    t = re.sub(r"\s+", "", 글 or "")
    if not re.search(_차입종류낱말, t):
        return None
    if re.search(_차입합계, t):
        return "합계"
    종 = set()
    for 조각 in re.split(r"및|와|과|/", t):
        if "유동성" in 조각:
            종.add("유동성")
        elif 조각.startswith("단기") or "단기차입" in 조각 or "단기사채" in 조각:
            종.add("단기")
        elif "사채" in 조각 and "포함" not in 조각:
            종.add("사채")
        elif "장기" in 조각 or ("비유동" in 조각 and "차입" in 조각):
            종.add("장기")
    return 종.pop() if len(종) == 1 else ("모호" if 종 else None)


def _차입금명세_칸(표):
    """꼴 ① · ② 의 차입금 표. 반환: `_차입금명세` 와 같은 꼴 또는 None."""
    import 공시표 as G                                           # noqa: PLC0415
    배 = G.단위배수(표.get("단위"))
    if 배 is None:
        return None
    머 = 표["머리줄수"]
    열종 = {}
    for j in range(1, 표["열수"]):
        칸들 = [표["격자"][i][j] for i in range(머) if re.search(_차입종류낱말, G.표준(표["격자"][i][j]))]
        종들 = [_차입금종류(c) for c in dict.fromkeys(칸들)]
        열종[j] = "합계" if "합계" in 종들 else next((k for k in 종들 if k in ("단기", "유동성", "장기", "사채")), None)
    낸 = {"유동": {"단기": 0.0, "유동성": 0.0, "n": 0}, "비유동": {"장기": 0.0, "사채": 0.0, "n": 0}, "배": 배, "꼴": "칸"}
    for i in range(머, 표["줄수"]):
        줄 = 표["격자"][i]
        이름 = " ".join(dict.fromkeys(c for c in 줄[:1] if c))
        if re.search(_차입안셀줄, G.표준(이름)):
            continue
        줄종 = _차입금종류(이름)
        if 줄종 == "합계":
            continue
        for j in range(1, 표["열수"]):
            v = G.칸수(표, i, j)
            if v is None or 열종.get(j) == "합계":
                continue
            종 = 줄종 if 줄종 in ("단기", "유동성", "장기", "사채") else 열종.get(j)
            if 종 not in ("단기", "유동성", "장기", "사채"):
                continue
            구 = "유동" if 종 in ("단기", "유동성") else "비유동"
            낸[구][종] += v * 배
            낸[구]["n"] += 1
    if not (낸["유동"]["n"] or 낸["비유동"]["n"]):
        return None
    return 낸


def _차입표제뺄(표):
    """뺄 낱말(`_주석차입뺄`)에 걸리나, 주석 제목(제목경로 끝)은 빼고 표 자신의 앞글에만 대 본다(7차 회차 9번 ③)."""
    import 공시표 as G                                           # noqa: PLC0415
    끝제목 = G.표준((표.get("제목경로") or [""])[-1])
    앞 = [x for x in (표.get("앞글") or [])[-3:] if G.표준(x) != 끝제목]
    return bool(re.search(_주석차입뺄, " ".join(앞)))


# ── 공급자금융약정 (2026-12-03 · 5차 결함 12) ─────────────────────────────────────────────
# K-IFRS 공급자금융약정 공시(장부금액 · 통상 지급기일)를 찾으면 원천에 적고 사람 판단 물음으로 올린다. 이자부부채로 볼지 운전자본으로 둘지는
# 도구가 정하지 않는다. 표 꼴: 「장부금액」 줄(열 = 약정 유형) · 「지급기일」 표(줄 = 약정 채무 · 비교 가능한 채무, 열 = 하위 · 상위 × 유형).
_주석공급자표 = r"공급자\s*금융\s*약정"
# 11차 Q12: 「공급자가 이미 받은 부분」 줄 · 열(장부금액이 아니다). 기준서 공시 문구 꼴이고 판단값이 아니다
_공급자수령줄 = r"이미\s*(대금을\s*)?(수취|받은|지급받)|금융\s*제공자에게서|공급자가\s*이미"


def _기간열인가(열글):
    """열 이름이 기간(당기말 · 전기말 · 당반기말)뿐인가."""
    return bool(re.fullmatch(r"(당|전|전전)\s*(기|반기|분기|년|연도)\s*말?", re.sub(r"\s+", "", 열글 or "")))


def _전기열인가(열글):
    return bool(re.fullmatch(r"(전|전전)\s*(기|반기|분기|년|연도)\s*말?", re.sub(r"\s+", "", 열글 or "")))


def _공급자금융(문서들):
    """반환: {"장부금액": {유형: 원}, "지급기일": {유형: [하위, 상위]}, "비교채무지급기일": {유형: [하위, 상위]}, "출처": [표 이름]} 또는 None.
    두 꼴을 읽는다. 꼴 A: 유형이 열(「단기차입금」 · 「미지급금」)이고 지급기일이 따로 있는 날 수 표. 꼴 B: 유형이 자식 줄(「… 장부금액 > 매입채무」)이고
    지급기일이 글 칸(「청구서 발행일 후 15 ~ 90일」)."""
    import 공시표 as G                                           # noqa: PLC0415
    낸 = {"장부금액": {}, "지급기일": {}, "비교채무지급기일": {}, "출처": []}

    def 유형(열글):
        if _기간열인가(열글):
            return "약정 전체"                                    # 열이 기간(당기말)인 표. 유형이 아니다
        k = re.sub(r"범위|하위범위|상위범위|하위|상위|약정의유형|공급자금융약정|합계|공시금액", "", G.표준(열글))
        return k or "약정 전체"

    def 이름칸(표, i, 칸):
        return [G.표준(x) for x in 표["격자"][i][:len(표["격자"][i]) - len(칸)] if (x or "").strip()]

    for 문, 표들 in 문서들:
        for 표 in 표들:
            if not re.search(_주석공급자표, G.맥락(표)) or not _당기표인가(표):
                continue
            배 = G.단위배수(표.get("단위"))
            수열 = [j for j in range(표["열수"]) if any(G.수(표["격자"][i][j]) is not None for i in range(표["머리줄수"], 표["줄수"]))]
            줄 = G.줄들(표)
            읽음 = False
            # 2026-12-03 오뚜기 11차 Q12: 「금융제공자에게서 이미 대금을 수취한 부분 … 장부금액」 줄도 「장부금액」 낱말이 있어 유형 열 값을 덮어썼다.
            # 그 줄은 `공급자수령` 에 따로 둔다. 자식 줄(「… 장부금액 > 매입채무」)이 있으면 부모 줄(유형 열 값)은 같은 돈이라 읽지 않는다.
            # 열이 기간(당기말 · 전기말)인 표는 당기 열만 읽는다(전기말 값이 유형 「전기말」 로 들어갔다, 제일기획 11차)
            자식있음 = any("장부금액" in "".join(이) and len(이) > 1 and 이[-1] != 이[-2]
                       for 이 in (이름칸(표, i, 칸) for _n, 칸, i in 줄))
            for _이름, 칸, i in 줄:
                이 = 이름칸(표, i, 칸)
                이름 = "".join(이)
                자식 = 이[-1] if len(이) > 1 and 이[-1] != 이[-2] else None
                if "장부금액" in 이름 and 배 is not None and re.search(_공급자수령줄, 이름):
                    for j in 수열:
                        v = G.칸수(표, i, j, 복사포함=True)
                        if v is not None and not _전기열인가(표["열이름"][j]):
                            낸.setdefault("공급자수령", {})[(자식 if (자식 and "장부금액" not in 자식) else 유형(표["열이름"][j])).strip()] = v * 배
                    continue
                if "장부금액" in 이름 and 배 is not None and 자식있음 and 자식 is None:
                    continue
                if "장부금액" in 이름 and 배 is not None:
                    for j in 수열:
                        if _전기열인가(표["열이름"][j]):
                            continue
                        v = G.칸수(표, i, j, 복사포함=True)
                        if v is None:
                            continue
                        k = 자식 if (자식 and "장부금액" not in 자식) else 유형(표["열이름"][j])
                        if 자식 is None and k == "약정 전체" and any(x != "약정 전체" for x in 낸["장부금액"]):
                            continue
                        낸["장부금액"][k] = v * 배
                        읽음 = True
                elif "지급기일" in 이름:                       # 꼴 B, 글 칸의 「15 ~ 90일」
                    자리 = "비교채무지급기일" if "비교" in 이름 else "지급기일"
                    for c in 칸:
                        m = re.search(r"(\d+)\s*[~∼-]\s*(\d+)\s*일", c or "")
                        if m:
                            낸[자리][자식 if (자식 and "지급기일" not in 자식) else "약정 전체"] = [float(m.group(1)), float(m.group(2))]
                            읽음 = True
                            break
            if not 읽음 and "지급기일" in G.표준(G.맥락(표)):    # 꼴 A, 날 수 표(줄 = 약정 채무 · 비교 가능한 채무, 열 = 하위 · 상위 × 유형)
                for 이름, _c, i in 줄:
                    k = G.표준(이름)
                    자리 = "비교채무지급기일" if "비교" in k else ("지급기일" if ("일부" in k or "공급자" in k) else None)
                    if 자리 is None:
                        continue
                    for j in 수열:
                        v = G.칸수(표, i, j, 복사포함=True)
                        if v is None:
                            continue
                        칸값 = 낸[자리].setdefault(유형(표["열이름"][j]), [None, None])
                        칸값[0 if "하위" in G.표준(표["열이름"][j]) else 1] = v
                        읽음 = True
            표제 = " ".join([G.표준(x) for x in 표["열이름"]] + [G.표준(표.get("주석") or "")])
            if not 읽음 and 배 is not None and 수열 and not 낸["장부금액"] and re.search(_주석공급자표, 표제):
                # 9차 회차 3번 꼴 C: 「장부금액」 낱말 없이 줄 이름이 그 약정 채무가 든 부채 줄(「매입채무 및 기타유동채무」)이고 값 열이 하나인 표.
                # 「공급자가 금융제공자로부터 이미 받은 금액」 줄은 장부금액이 아니라 따로 적는다. 설명 줄은 글이라 건너뛴다
                # 표 머리나 주석 제목에 「공급자금융약정」 이 있는 표만 본다(앞글에만 낱말이 걸린 자본관리 표 따위를 읽지 않게)
                for 이름, _c, i in 줄:
                    k = G.표준(이름)
                    v = G.칸수(표, i, 수열[0], 복사포함=True)
                    if v is None or "설명" in k:
                        continue
                    if re.search(r"공급자가|금융제공자|지급받은|이미지급", k):
                        낸.setdefault("공급자수령", {})[이름.strip()] = v * 배
                    elif re.search(r"채무|부채|미지급|차입", k):
                        낸["장부금액"][이름.strip()] = v * 배
                        읽음 = True
            if 읽음:
                낸["출처"].append(_표이름(표, 문["경로"]))
        if 낸["장부금액"]:
            break                                             # 본문에서 찾았으면 첨부 감사보고서의 같은 표는 보지 않는다
    if len(낸["장부금액"]) > 1:
        낸["장부금액"].pop("약정 전체", None)                 # 유형별 값이 있으면 합계 줄은 뺀다
    return 낸 if 낸["장부금액"] else None


_공급자낱말 = r"공급자\s*금융\s*약정"
_개정낱말 = r"개정|제\s*1007\s*호|제\s*1107\s*호|시행|도입|적용\s*(예정|하지)|영향"


def _공급자금융언급(길들):
    """원문 글(XML 곁 txt)에서 「공급자금융약정」 언급을 센다. 반환 {"원문": [파일], "본문언급": n, "개정언급": n, "보기": [글]}."""
    낸 = {"원문": [], "본문언급": 0, "개정언급": 0, "보기": []}
    for 길 in 길들:
        txt = 길[:-4] + ".txt" if 길.endswith(".xml") else 길
        if not os.path.exists(txt):
            continue
        글 = io.open(txt, encoding="utf-8", errors="replace").read()
        낸["원문"].append(os.path.basename(txt))
        for m in re.finditer(_공급자낱말, 글):
            곁 = 글[max(0, m.start() - 150):m.end() + 150]
            if re.search(_개정낱말, 곁):
                낸["개정언급"] += 1
            else:
                낸["본문언급"] += 1
                if len(낸["보기"]) < 2:
                    낸["보기"].append(re.sub(r"\s+", " ", 곁).strip()[:160])
    return 낸


def _영업활동설비(문서들):
    """현금흐름 주석 당기 표에서 판단값 `영업활동설비` 낱말 줄(증가 · 감소 · 취득)의 {값(부호 그대로, 원), 줄, 표}. 못 찾으면 None."""
    import 공시표 as G                                           # noqa: PLC0415
    낱 = [re.sub(r"\s+", "", w) for w in (_판단값("영업활동설비").get("값") or [])]
    if not 낱:
        return None
    for 문, 표들 in 문서들:
        for 표 in 표들:
            if not re.search(_주석현금표, G.맥락(표)) or not _당기표인가(표):
                continue
            배, j = G.단위배수(표.get("단위")), _값열(표)
            if 배 is None or j is None:
                continue
            for 이름, _칸, i in G.줄들(표):
                n = G.표준(이름)
                if any(w in n for w in 낱) and re.search(r"증가|감소|취득", n) and not re.search(r"처분|상각|손상|대체", n):
                    v = G.칸수(표, i, j, 복사포함=True)
                    if v is not None:
                        return {"값": v * 배, "줄": 이름, "표": _표이름(표, 문["경로"])}
    return None


def _금융자산영업성(문서들):
    """12차 한섬 Q5. 주석 당기 표에서 「기타(유동 · 비유동) 금융자산」 아래 구성 줄 가운데 판단값 낱말(미수금 · 보증금 따위) 줄을 모은다. 반환 꼴은 {"유동": [(이름, 값)], "비유동": [...], "표": 글}."""
    import 공시표 as G                                           # noqa: PLC0415
    낱 = [re.sub(r"\s+", "", w) for w in ((_판단값("기타금융자산영업성").get("낱말") or {}).get("값") or [])]
    if not 낱:
        return None
    for 문, 표들 in 문서들:
        for 표 in 표들:
            if not _당기표인가(표):
                continue
            배, j = G.단위배수(표.get("단위")), _값열(표)
            if 배 is None or j is None:
                continue
            낸 = {"유동": [], "비유동": []}
            for 이름, _칸, i in G.줄들(표):
                n = G.표준(이름)
                m = re.match(r"기타(비?유동)?금융자산(.+)", n)
                if not m or not any(w in m.group(2) for w in 낱):
                    continue
                v = G.칸수(표, i, j, 복사포함=True)
                if v:
                    낸["비유동" if (m.group(1) == "비유동" or re.search(r"장기", m.group(2))) else "유동"].append((m.group(2), v * 배))
            if 낸["유동"] or 낸["비유동"]:
                낸["표"] = _표이름(표, 문["경로"])
                return 낸
    return None


def _투자부동산공정가치(문서들):
    """12차 한섬 Q1. 투자부동산 공정가치 공시 당기 표의 합계(없으면 「투자부동산」 한 줄) {값(원), 장부(원 · 있으면), 줄, 표}. 못 찾으면 None.
    값 열은 머리에 「공정가치」 가 있고 「전기」 가 없는 열, 없으면 당기 값 열. 줄 이름에 토지 · 건물 · 투자부동산이 있는 표만 본다."""
    import 공시표 as G                                           # noqa: PLC0415
    for 문, 표들 in 문서들:
        for 표 in 표들:
            맥 = G.맥락(표)
            if not (re.search(r"투자\s*부동산", 맥) and re.search(r"공정\s*가치", 맥)) or not _당기표인가(표):
                continue
            배 = G.단위배수(표.get("단위"))
            if 배 is None:
                continue
            이름들 = [(G.표준(n), i) for n, _c, i in G.줄들(표)]
            if not any(re.search(r"토지|건물|투자부동산", n) for n, _i in 이름들):
                continue
            열 = [G.표준(x) for x in 표["열이름"]]
            j = next((k for k, x in enumerate(열) if k and "공정가치" in x and not re.search(r"전기|전반기|전분기", x)), None)
            if j is None:
                j = _값열(표)
            if j is None:
                continue
            장j = next((k for k, x in enumerate(열) if k and "장부" in x and not re.search(r"전기|전반기|전분기", x)), None)
            줄 = next(((n, i) for n, i in 이름들 if re.fullmatch(r"(투자부동산)?(합계|계|총계)", n)), None) \
                or next(((n, i) for n, i in 이름들 if n == "투자부동산"), None)
            if 줄 is None:
                continue
            v = G.칸수(표, 줄[1], j, 복사포함=True)
            if v is None or v <= 0:
                continue
            장 = G.칸수(표, 줄[1], 장j, 복사포함=True) if 장j is not None else None
            return {"값": v * 배, "장부": (장 * 배) if 장 is not None else None, "줄": 줄[0], "표": _표이름(표, 문["경로"])}
    return None


def 주석보충(원천, 태그, 열이름, raw, 기준일, 별도=False, 더=None):
    """주석 표로 39 · 47 · 75 · 77 · 78 빈칸을 채우고 37 · 46 을 38 · 45 와 가른다(원천 · 태그를 그 자리에서 고친다).
    반환: (원천근거 {행: [출처, 기준일, 확인상태]}, 주의 [글], 채운 행 set). `더` (dict)를 주면 공급자금융약정 공시를 `더["공급자금융약정"]` 에 적는다."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import 공시표 as G                                       # noqa: PLC0415
    except Exception:                                          # noqa: BLE001
        return {}, ["주석 보충을 건너뜀: 공시표.py 를 못 읽음"], set()
    열수 = len(열이름)
    근거, 주의, 채운 = {}, [], set()
    원문 = _원문들(raw, 열이름, 기준일)
    없는열 = [열 for 열 in 열이름 if not 원문.get(열)]
    상세 = {}                                                   # 행 → [열마다 글]
    빈칸 = {}                                                   # 행: [못 찾은 열의 까닭 글] (77 · 78 · 75)
    차못 = []                                                   # 차입금 명세는 읽었는데 13번 줄과 합이 안 맞아 가르지 않은 자리

    def 적기(행, i, 글):
        상세.setdefault(행, [None] * 열수)[i] = 글

    for i, 열 in enumerate(열이름):
        문서들 = []
        for 길 in 원문.get(열) or []:
            문 = G.읽기(길)
            if not 문:
                continue
            첨부 = "_" in os.path.basename(길)
            if 첨부 and not os.path.basename(길).endswith("_0076%d.xml" % (0 if 별도 else 1)):
                continue
            문서들.append((문, _주석표들(문, not 별도, 첨부)))
        if not 문서들:
            continue
        # 77 · 78 · 75 — API 값이 빈 칸만
        for 행, 길들 in ((77, _상각길[77]), (78, _상각길[78]), (75, _이자길)):
            벌 = 원천.setdefault(str(행), [None] * 열수)
            태그.setdefault(str(행), [])
            if 벌[i] is not None:
                continue
            for 맥, 줄re, 뺄, 맥뺄, 뜻 in 길들:
                r = _흐름찾기(문서들, 맥, 줄re, 뺄, 맥뺄)
                if r:
                    벌[i] = r[0]
                    채운.add(행)
                    적기(행, i, "%s %s: %s 「%s」 %s원" % (열, 뜻, r[2], r[1], "{:,.0f}".format(r[0])))
                    break
            else:
                # 8차 회차 17번: 원문은 있는데 어느 길에서도 줄을 못 찾은 칸은 빈칸의 까닭을 남긴다(78 FY2023 이 표기 없이 비었다)
                빈칸.setdefault(행, []).append("%s: 원문 주석(%s)에 그 줄이 없어 빈칸(API 값도 없음)" % (열, " · ".join(뜻 for *_, 뜻 in 길들)))
        # 37 · 38 · 45 · 46, 38(45)이 비고 37(46)에 값이 있는 열만(5차 결함 11)
        # 7차 회차 9번: 표 하나만 고르지 않고 후보를 모두 모은 뒤 구획(유동 · 비유동)마다 13번 총액과 맞는 첫 후보를 쓴다.
        # 요약 표가 비유동(사채)만 가르고 세부 표가 유동(단기 · 유동성)만 가르는 회사가 있다(대한유화 반기)
        차후보 = []
        for 문, 표들 in 문서들:
            for 표 in 표들:
                맥 = G.맥락(표)
                if not re.search(_주석차입표, 맥) or _차입표제뺄(표) or not _당기표인가(표):
                    continue
                for 읽개 in (_차입금명세, _차입금명세_칸):
                    m = 읽개(표)
                    if m:
                        차후보.append((m, _표이름(표, 문["경로"])))
        총계태그38 = any(_총계우선[38] in t for t in (태그.get("38") or []))
        for 구, 총행, 몫행, 몫키, 남키 in (("유동", 37, 38, "유동성", "단기"), ("비유동", 46, 45, "사채", "장기")):
            if not 차후보:
                break
            총 = (원천.get(str(총행)) or [None] * 열수)[i]
            몫값 = (원천.get(str(몫행)) or [None] * 열수)[i]
            # 거꾸로 실린 자리: 유동 차입금 총액 태그가 38 에만 실리고 37 줄이 없으면(대한유화 FY2024 「차입금」) 38 이 총액이다. 단기 몫을 37 로 가른다
            거꾸로 = 구 == "유동" and 총 is None and 몫값 is not None and 총계태그38
            if 거꾸로:
                총, 총행, 몫행, 몫키, 남키 = 몫값, 38, 37, "단기", "유동성"
            elif 총 is None or 몫값 is not None:
                continue
            맞은, 첫어긋 = None, None
            for 차명세, 차표글 in 차후보:
                c = 차명세[구]
                if not c["n"]:
                    continue
                합 = c[몫키] + c[남키]
                if abs(총 - 합) <= 차명세["배"] * (c["n"] + 1):
                    맞은 = (c, 차표글)
                    break
                첫어긋 = 첫어긋 or 합
            if 맞은 is None:
                if 첫어긋 is not None:
                    차못.append("%s %d(공시 %s · 주석 구성 합 %s)" % (열, 총행, "{:,.0f}".format(총), "{:,.0f}".format(첫어긋)))
                continue
            c, 차표글 = 맞은
            if not c[몫키]:
                if 몫값 is None:            # 주석 구성이 총액과 맞고 그 몫이 0 이다(사채 없음 따위). 빈칸이 아니라 0 으로 둔다
                    원천.setdefault(str(몫행), [None] * 열수)[i] = 0.0
                    태그.setdefault(str(몫행), [])
                    채운.add(몫행)
                    적기(몫행, i, "%s %s: 주석 구성 %s %s원 + %s 0원 = %d 공시 총액(%s 몫 0)"
                         % (열, 차표글, 남키, "{:,.0f}".format(c[남키]), 몫키, 총행, 몫키))
                continue
            원천.setdefault(str(몫행), [None] * 열수)[i] = c[몫키]
            원천[str(총행)][i] = 총 - c[몫키]
            태그.setdefault(str(몫행), [])
            채운.add(몫행)
            적기(몫행, i, "%s %s: %s 몫 %s원을 %d 에서 갈라 옮김(%d %s원 = 주석 %s %s + %s %s · 두 줄 합 = 공시 총액 그대로)"
                 % (열, 차표글, 몫키, "{:,.0f}".format(c[몫키]), 총행, 총행, "{:,.0f}".format(총),
                    남키, "{:,.0f}".format(c[남키]), 몫키, "{:,.0f}".format(c[몫키])))
            태그[str(총행)] = (태그.get(str(총행)) or []) + ["%s 몫을 %d 로 옮김(주석 차입금 명세 · %s)" % (몫키, 몫행, 열)]
        # 공급자금융약정, 값은 원천에 넣지 않고 물음 재료로만 적는다(5차 결함 12)
        if 더 is not None:
            공 = _공급자금융(문서들)
            if 공:
                공["열"] = 열
                더.setdefault("공급자금융약정", []).append(공)
            # 7차 회차 9번: 표가 없을 때 무엇을 봤는지 남긴다(본선이 원문을 grep 해 「낱말 없음」 을 손으로 적었다). 기준서 개정 소개 문단의 언급과
            # 본문 언급을 가른다. 본문 언급이 있으면 표 꼴이 달라 못 읽은 것일 수 있다(물음)
            언 = _공급자금융언급([길 for 길 in 원문.get(열) or []])
            언["열"], 언["표"] = 열, bool(공)
            더.setdefault("공급자금융탐지", []).append(언)
        # 12차 한섬 Q5. 기타금융자산 묶음 안의 미수금 · 보증금(기준일 열만). 소비처 물음 재료
        if 더 is not None and i == 열수 - 1:
            금 = _금융자산영업성(문서들)
            if 금:
                금["열"] = 열
                더["금융자산영업성"] = 금
        # 12차 한섬 Q1. 투자부동산 공정가치 공시. 값은 원천에 넣지 않고 신호로만 싣는다(반영은 사람 · 자체검사 ⑤ 가 214 = 0 에 근거를 묻는다)
        if 더 is not None:
            투 = _투자부동산공정가치(문서들)
            if 투:
                더.setdefault("투자부동산공정가치", {})[열] = 투
        # 12차 코웨이 Q6. 영업활동 안의 설비(렌탈자산 따위) 증감. 80 은 투자활동 줄만이라 이 취득이 빠진다. 값은 원천에 넣지 않고 물음 재료로만 적는다
        if 더 is not None:
            설 = _영업활동설비(문서들)
            if 설:
                더.setdefault("영업활동설비", {})[열] = 설
        # 39 · 47 — 둘 다 빈 열만
        if (원천.get("39") or [None] * 열수)[i] is not None or (원천.get("47") or [None] * 열수)[i] is not None:
            continue
        명세, 표글 = {}, None
        for 문, 표들 in 문서들:
            for 표 in 표들:
                if not re.search(_주석리스표, G.맥락(표)) or not _당기표인가(표):
                    continue
                m = _리스명세(표)
                if m:
                    명세, 표글 = m, _표이름(표, 문["경로"])
                    break
            if 명세:
                break
        for 구, 리행 in (("유동", 39), ("비유동", 47)):
            if 구 not in 명세:
                continue
            리, 합, 총, n, 배 = 명세[구]
            여유 = 배 * (n + 1)
            맞은 = None
            for 후행 in _리스묶음후보[구]:
                v = (원천.get(str(후행)) or [None] * 열수)[i]
                if v is None:
                    continue
                if abs(v - 합) <= 여유 or (총 is not None and abs(v - 총) <= 여유 and abs(합 - 총) <= 여유):
                    맞은 = 후행
                    break
            if 리 == 0:
                continue
            if 맞은 is None:
                적기(리행, i, "%s 묶임: 리스부채 %s원이 %s 의 「기타」 묶음 줄에 들어 있음. 구성 합 %s원과 같은 13번 줄(%s)이 없어 어느 줄인지 못 가려 옮기지 않음"
                     % (열, "{:,.0f}".format(리), 표글, "{:,.0f}".format(합), " · ".join("%d" % r for r in _리스묶음후보[구])))
                continue
            원천.setdefault(str(리행), [None] * 열수)[i] = 리
            태그.setdefault(str(리행), [])
            원천[str(맞은)][i] = 원천[str(맞은)][i] - 리
            채운.add(리행)
            적기(리행, i, "%s %s: 리스부채 %s원을 %d %s 에서 갈라 옮김(그 줄 %s원 = 구성 합)"
                 % (열, 표글, "{:,.0f}".format(리), 맞은, 행이름.get(맞은, ""), "{:,.0f}".format(합)))
            태그[str(맞은)] = (태그.get(str(맞은)) or []) + ["리스부채 몫을 %d 로 옮김(주석 명세 · %s)" % (리행, 열)]

    for 행, 글들 in 상세.items():
        채운열 = [열이름[i] for i in range(열수) if (원천.get(str(행)) or [None] * 열수)[i] is not None and 글들[i] and "묶임" not in 글들[i]]
        if any(글들):
            근거[str(행)] = [" / ".join(g for g in 글들 if g), 기준일, "주석 표 읽음(원문 대조 권함)" if 채운열 else "묶임(옮기지 않음)"]
        if 채운열:
            태그[str(행)] = (태그.get(str(행)) or []) + ["주석 표(%s)" % " · ".join(채운열)]
    for 행, 글들 in 빈칸.items():
        if not any(v is not None for v in (원천.get(str(행)) or [])) and str(행) not in 근거:
            continue                                         # 한 열도 못 채운 행은 못찾음 · 빈필수가 받는다(종전 그대로)
        글 = "빈칸 까닭: " + " / ".join(글들)
        if str(행) in 근거:
            근거[str(행)] = [근거[str(행)][0] + " / " + 글] + list(근거[str(행)][1:])
        else:
            근거[str(행)] = [글, 기준일, "빈칸(주석에 줄 없음)"]
    if 상세:
        주의.append("**주석 표에서 읽어 채운 칸** — %s. 자세한 출처는 `원천근거`. 리스부채는 묶음 줄에서 갈라 옮겨 소계는 그대로다"
                  % " · ".join("%d(%s)" % (행, " · ".join(열이름[i] for i, g in enumerate(글들) if g and "묶임" not in g) or "묶임만")
                               for 행, 글들 in sorted(상세.items())))
    if 없는열:
        주의.append("주석을 읽을 원문이 없는 열: %s(`dart_fetch.py --원문` 이 받는 `_raw/사업YYYY` · `_raw/반기` 꼴)" % " · ".join(없는열))
    if 차못:
        주의.append("**주석 차입금 명세의 구성 합이 13번 차입금 줄과 어긋나 37 · 46 을 가르지 않았습니다**: %s. 38 · 45 몫이 37 · 46 에 묶여 있을 수 있습니다. "
                  "주석 「차입금」 으로 단기 · 유동성장기 · 장기 · 사채를 나누십시오" % " · ".join(차못[:6]))
    return 근거, 주의, 채운


# ── 소비처 · 물음 · 원천근거 · 주식 · 부문 매출 (2026-12-03 · 넥센 6차 결함 2 · 3 · 6) ─────────────────────────────
# 6차 회차에서 A2 가 소비처 칸에 분류 낱말 대신 물음 글(「판단 행 · 물음 Q2 · 스캐폴드 기본값」)을 손으로 적어 엔진과 9 · 11번이 그 줄을 읽지 않았다.
# 도구가 소비처를 낸다. 칸에는 분류 낱말만 둔다(스캐폴드 13번 J 의 기본, `생성기/줄명세/S13.jsonl`). 기본이 없는 판단 행과 사람이 가를 물음은
# `물음` 에 올린다(넘긴몫.py 가 읽어 관문의 넘긴 몫으로 센다). 분류는 정하지 않는다.
분류낱말들 = ("현금성", "운전자본", "비영업자산", "영업자산", "이자부부채", "부채성차감", "명시적 제외")   # 엔진/noa.분류어 와 같다
_잔액줄 = tuple(range(7, 16)) + tuple(range(17, 32)) + tuple(range(34, 44)) + tuple(range(45, 54)) + (110, 111)
# 기본 분류가 없을 때 비워 두면 생기는 일(엔진 noa 의 고정 줄). 글은 물음에만 쓴다
_빈칸뜻 = {19: "리스 스위치 「포함」 이면 8번이 영업자산으로 읽고 「제외」 면 어디에도 안 닿는다",
         25: "11번 14(종업원급여자산 · 비영업자산 고정 줄)가 읽는다",
         29: "11번 15(기타금융자산 비유동 · 비영업자산 고정 줄)가 읽는다"}


def 스캐폴드기본소비처():
    """{13번 번호: 기본 분류 낱말}. 키트의 `생성기/줄명세/S13.jsonl` 의 「소비처」 칸(워크북 13번 J 의 기본)을 읽는다. 못 읽으면 {}."""
    길 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "생성기", "줄명세", "S13.jsonl")
    낸 = {}
    try:
        for l in io.open(길, encoding="utf-8"):
            m = re.match(r'\{"id": "S13R(\d{3})"', l)
            k = re.search(r'"소비처": "([^"]*)"', l) if m else None
            if m and k and k.group(1).startswith(분류낱말들):
                낸[int(m.group(1))] = k.group(1)
    except OSError:
        return {}
    return 낸


def 소비처와물음(out):
    """ 다음  (소비처 {번호: 분류 낱말}, 물음 [{번호, 종류, 이름, 금액, 기본, 물음}]). 금액은 기준일 열(마지막 열) 원 단위."""
    기본 = 스캐폴드기본소비처()
    원 = out.get("원천") or {}

    def 끝값(r):
        v = 원.get(str(r))
        return v[-1] if isinstance(v, list) and v else None
    소, 물 = {}, []
    # 에스원 10차 4번: 자동 배치한 줄이 기준일 열에 든 행은 기본 소비처를 조용히 주지 않는다. 기본은 스캐폴드 기본, 없으면 유동 짝의 기본
    #   (「구획자동배치」.「소비처」.「비유동짝」). 보류 낱말(주주가치에 더하거나 빼는 쪽)이면 소비처 칸에 넣지 않고 물음의 기본에만 적는다.
    #   어느 쪽이든 물음에 표지(자동배치표지)를 단다. 자체검사 ㉑ 이 그 표지로 「자동 배치, 소비처 미확인」 행을 짚는다
    끝열 = (out.get("열이름") or [""])[-1]
    자설 = _자동소비처설정()
    자동줄 = {}
    for y in out.get("구획자동") or []:
        if y["열"] == 끝열:
            자동줄.setdefault(y["행"], []).append(y)
    for r in _잔액줄:
        x = 끝값(r)
        앞 = [(c, v) for c, v in zip(out.get("열이름") or [], 원.get(str(r)) or []) if v]
        if not x and not 앞:
            continue
        if x and r in 자동줄:
            짝 = 자설["짝"].get(r)
            정 = 기본.get(r) or (기본.get(짝) if 짝 else None)
            어디 = "" if r in 기본 or not 정 else "(유동 짝 13번 %d 의 기본과 같은 규칙)" % 짝
            보류 = bool(정) and 정.startswith(tuple(자설["보류"]))
            if 정 and not 보류:
                소[str(r)] = 정
            if not 정:
                뒤 = "기본 분류가 없습니다. 분류를 정합니다(%s). %s" % (" · ".join(분류낱말들), ("비워 두면 " + _빈칸뜻[r]) if r in _빈칸뜻
                                                                  else "비워 두면 어느 계산 시트도 읽지 않아 자체검사 ㉑ 보존이 막습니다")
            elif 보류:
                뒤 = ("기본(%s)은 주주가치에 더하거나 빼는 쪽이라 도구가 소비처 칸에 넣지 않았습니다. 스캐폴드 13번 J 의 기본 글이 남으면 계산 시트가 "
                      "그 기본대로 읽습니다. 기본대로 둘지 다른 분류로 둘지 정합니다" % 정)
            else:
                뒤 = "도구가 기본 %s 을 두었습니다%s. 그대로 둘지 다른 분류로 둘지 정합니다" % (정, 어디)
            물.append({"번호": r, "종류": "소비처", "이름": 행이름.get(r, ""), "금액": x, "기본": 정, "자동배치": True, "표지": 자동배치표지,
                      "물음": "%s. 구획 자동 배치로 매핑 밖 줄이 들어 있습니다(%s: %s). %s" % (
                          자동배치표지, 끝열, " · ".join("「%s」 %s" % (y["계정명"], "{:,.0f}".format(y["금액"])) for y in 자동줄[r]), 뒤)})
        elif r in 기본:
            소[str(r)] = 기본[r]
        else:
            물.append({"번호": r, "종류": "소비처", "이름": 행이름.get(r, ""), "금액": x, "기본": None,
                      "물음": "자동으로 흐르는 분류가 없는 판단 행입니다%s. %s를 정합니다(%s). %s" % (
                          "" if x else "(기준일 0, 실적 열 %s)" % " · ".join("%s %s" % (c, "{:,.0f}".format(v)) for c, v in 앞),
                          "분류", " · ".join(분류낱말들), ("비워 두면 " + _빈칸뜻[r]) if r in _빈칸뜻 else "비워 두면 어느 계산 시트도 읽지 않아 자체검사 ㉑ 보존이 막습니다")})
    for z in out.get("줄이름바뀜") or []:
        물.append({"번호": None, "종류": "줄이름바뀜", "이름": "%s %d 대 %d" % (z["열"], z["지금행"], z["뒤해행"]),
                  "물음": "%s 「%s」 %s원이 지금 13번 %d(%s)에 있습니다. 뒤 해 보고서는 같은 금액을 「%s」 로 실어 %d(%s)에 갑니다. 해마다 같은 행에 두어야 "
                          "범위 · 회전일수가 이어집니다. 어느 행으로 둘지 정하고 원천 값을 고칩니다" % (
                              z["열"], z["원이름"], "{:,.0f}".format(z["금액"]), z["지금행"], 행이름.get(z["지금행"], ""), z["뒤이름"], z["뒤해행"], 행이름.get(z["뒤해행"], ""))})
    # 12차 한섬 Q5. 13 · 29 기타금융자산 묶음 안의 미수금 · 보증금. 기본(비영업자산)대로 두면 주주가치에 더해진다. 분류는 사람이 정한다
    금 = out.get("금융자산영업성") or {}
    몫 = float(((_판단값("기타금융자산영업성").get("최소몫") or {}).get("값")) or 0.0)
    for 구, r in (("유동", 13), ("비유동", 29)):
        줄 = 금.get(구) or []
        합 = sum(v for _n, v in 줄)
        if not 줄 or not 끝값(r) or 합 < 몫 * abs(끝값(r)):
            continue
        글 = ("%s 묶음에 영업 성격일 수 있는 줄이 있습니다(%s %s: %s, 합 %s원, 그 행의 %.0f%%). 기본(%s)대로 두면 이 몫이 주주가치에 더해집니다. "
              "운전자본으로 볼지 기본대로 둘지 정합니다" % (행이름.get(r, ""), 금.get("열"), 금.get("표"), " · ".join("「%s」 %s" % (n, "{:,.0f}".format(v)) for n, v in 줄),
                                              "{:,.0f}".format(합), 합 / abs(끝값(r)) * 100, 기본.get(r)))
        옛 = next((q for q in 물 if q["번호"] == r and q["종류"] == "소비처"), None)
        if 옛:
            옛["물음"] = 옛["물음"] + " 또한 " + 글
        else:
            물.append({"번호": r, "종류": "소비처", "이름": 행이름.get(r, ""), "금액": 끝값(r), "기본": 기본.get(r), "물음": 글})
    if out.get("섞인30") and 끝값(30):
        물.append({"번호": 30, "종류": "소비처", "이름": 행이름[30], "금액": 끝값(30), "기본": 기본.get(30),
                  "물음": "비유동 매출채권(%s)이 합쳐져 있습니다. 운전자본(매출채권 회전)으로 볼지 기본(%s)대로 둘지 정합니다" % (" · ".join(out["섞인30"]), 기본.get(30))})
    if out.get("공급자금융약정"):
        # 에스원 10차 4번: 약정 채무의 장부 항목은 매입채무 및 기타채무다. 물음은 매입채무(34)에 붙인다. 34 가 비고 35 에 값이 있을 때만 35 에 붙인다
        끝 = out["공급자금융약정"][-1]
        줄 = 35 if (not 끝값(34) and 끝값(35)) else 34
        글 = ("공급자금융약정 채무(%s, %s)가 들어 있을 수 있습니다. 그 몫을 이자부부채로 볼지 운전자본에 둘지 정합니다. 유형이 차입금인 몫이 37 · 38 에 들었는지도 봅니다"
              % (" · ".join("%s %s원" % (k, "{:,.0f}".format(v)) for k, v in (끝.get("장부금액") or {}).items()), 끝.get("열")))
        옛 = next((q for q in 물 if q["번호"] == 줄 and q["종류"] == "소비처"), None)   # 9차 회차 3번: 같은 줄 물음이 이미 있으면 한 물음으로 잇는다
        if 옛:
            옛["물음"] = 옛["물음"] + " 또한 " + 글
        else:
            물.append({"번호": 줄, "종류": "소비처", "이름": 행이름[줄], "금액": 끝값(줄), "기본": 기본.get(줄), "물음": 글})
    elif (out.get("공급자금융탐지") or {}).get("상태") == "본문 언급만(표 못 읽음)":
        물.append({"번호": 34, "종류": "공급자금융", "이름": "공급자금융약정", "금액": None, "기본": None,
                  "물음": "원문 본문에 공급자금융약정 언급이 있으나 약정 표(장부금액 · 지급기일)를 못 읽었습니다. 원문으로 금액을 확인하고 이자부부채로 볼지 운전자본에 둘지 정합니다"})
    설 = (out.get("영업활동설비") or {}).get("열") or {}
    if any((x.get("값") or 0) < 0 for x in 설.values()):
        물.append({"번호": None, "종류": "CAPEX정의", "이름": "영업활동 안의 설비 취득",
                  "물음": "현금흐름 주석의 영업활동 줄에 설비 취득이 있습니다(%s). 13번 80(유형자산 취득)은 투자활동 줄만이라 이 몫이 빠져 실적 CAPEX/D&A 가 낮게 보입니다. "
                          "유지 CAPEX 근거와 80 실적을 볼 때 이 몫을 더할지 정합니다"
                          % " · ".join("%s 「%s」 %s원" % (c, x["줄"], "{:,.0f}".format(x["값"])) for c, x in 설.items())})
    if 끝값(42) and "42" in (out.get("태그") or {}):
        pass                                                # 42 는 기본이 없어 위에서 이미 물음으로 올렸다
    for x in ((out.get("앵커") or {}).get("구조단절후보") or []):   # 7차 회차 8번: 신호로 잡은 연결 범위 변동. 번호가 없어 넘긴몫 관문에는 세지 않는다
        if x.get("신호"):
            물.append({"번호": None, "종류": "구조단절", "이름": "구조 단절 %s" % x["해"], "금액": None, "기본": None,
                      "물음": "%s. 매출성장 · 이익률 범위에서 이 해를 뺄지, 앵커를 이 해에서 끊을지(`관측.구조블록시작연도`) 정합니다" % x["의심"]})
    return 소, 물


def _원천근거_태그줄(out, 구분, 기준일):
    """API 태그로 채운 줄의 원천근거 4칸. 6차 A2 가 손으로 채운 자리(손우회 「API 태그로 채운 행은 원천근거가 null」)."""
    근 = out.setdefault("원천근거", {})
    열 = out.get("열이름") or []
    출처 = out.get("열출처") or {}
    날 = []
    for c in 열:
        if c.startswith("FY") and c[2:6].isdigit():
            날.append("%s %s-12-31" % (c, c[2:6]))
        else:
            날.append("%s %s" % (c, 기준일))
    날글 = " · ".join(날) + ("(손익 · 현금흐름은 %s-01-01 부터 누계)" % 기준일[:4] if 기준일[5:] != "12-31" else "")
    for k, v in (out.get("원천") or {}).items():
        if k in 근 or not isinstance(v, list) or not any(x not in (None, 0, 0.0) for x in v):
            continue
        태 = [t for t in ((out.get("태그") or {}).get(k) or []) if t]
        if not 태:
            continue
        묶 = _행묶음(k)
        열글 = " · ".join("%s %s" % (c, (출처.get(c) or {}).get(묶, "")) for c, x in zip(열, v) if x is not None)
        근[k] = ["DART %s %s: %s" % (구분, " + ".join(태[:3]), 열글), 날글, "도구 조립(원문 대조 전)", None]


def _원문표들(raw, 기준일, 열):
    """그 열의 원문 XML 본문(가장 새 것)의 공시표 dict. 없으면 None."""
    import 공시표 as G                                           # noqa: PLC0415
    for 길 in (_원문들(raw, [열], 기준일).get(열) or []):
        if "_" in os.path.basename(길):
            continue
        문 = G.읽기(길)
        if 문:
            return 문, 길
    return None, None


def 주식읽기(raw, 기준일):
    """기준일 보고서 원문 「주식의 총수 현황」 표 다음 {보통주발행 · 보통주자기 · 우선주발행 · 우선주자기 · 출처} | None. 공시 값 그대로(주)."""
    try:
        import 공시표 as G                                       # noqa: PLC0415
    except Exception:                                          # noqa: BLE001
        return None
    문, 길 = _원문표들(raw, 기준일, "당기")
    if not 문:
        return None
    for 표 in 문.get("표") or []:
        # 7차 회차 9번: 대한유화 원문의 표 제목은 「가. 주식의 총수」(「현황」 없음)라 못 찾았다. 제목은 「주식의 총수」 까지만 보고
        # 표 꼴(보통주 열 · 「발행주식의 총수」 줄)로 가린다
        if not re.search(r"주식의?\s*총수", G.맥락(표)):
            continue
        열 = {}
        for j in range(표["열수"]):
            k = G.표준(표["열이름"][j])
            if "보통주" in k:
                열.setdefault("보통주", j)
            elif "우선주" in k or "종류주" in k:
                열.setdefault("우선주", j)
        if "보통주" not in 열:
            continue
        낸 = {}
        for 이름, _c, i in G.줄들(표):
            k = G.표준(이름)
            자리 = "발행" if re.search(r"발행주식의?총수", k) and "발행할" not in k and "현재까지" not in k else ("자기" if "자기주식수" in k else None)
            if not 자리:
                continue
            for 종, j in 열.items():
                v = G.칸수(표, i, j, 복사포함=True)
                낸["%s%s" % (종, 자리)] = abs(v) if v is not None else (0.0 if (표["격자"][i][j] or "").strip() in ("-", "") else None)
        if 낸.get("보통주발행"):
            낸["출처"] = _표이름(표, 길)
            return 낸
    return None


_부문표 = r"부문별\s*(매출|수익|영업)"
_부문뺄열 = r"내부거래|연결조정|조정|제거|합계|소계|전사|공통"
# 7차 회차 9번 · 19번: 부문별 매출 표가 없고 「고객과의 계약에서 생기는 수익의 구분」 표가 부문을 열 묶음으로 둔 회사(대한유화 반기 ·
# 사업보고서). 머리 줄 하나가 부문 이름(묶음마다 같은 글이 여러 열에 걸침)이고 그 아래 머리가 총 부문 수익 · 부문간 수익 · 합계 같은 몫이다
_부문열표글 = r"수익의?\s*구분|매출액?의?\s*(구분|구성|내역)|부문별\s*(매출|수익)"
_기간머리 = r"\d+개월|누적|^(당|전)(기|반기|분기)|금액$|비율|%|^합계$"
_외부수익줄 = r"외부(고객)?(으로부터의?|에대한)?(매출|수익)|고객과의계약에서생기는수익$"
# 9차 회차 2번: 부문 주석의 제목 변형(「영업부문에 대한 공시」 · 「부문정보」)과 3개월 · 누적 쌍 머리. 쌍 머리 표는 부문 이름 줄 아래에 기간 줄이 있다.
# 누적 칸을 읽는다(반기 · 분기 보고서의 기간 누계, 실적 열과 같은 기간). 부문 계 · 보고부문 계 열은 부문이 아니다. 내부거래 · 조정 열은 따로 센다
_부문주석제목 = r"영업\s*부문|부문\s*정보|부문별\s*(매출|수익|영업)"
_부문계열 = r"부문계$|^계$|총계$"
_부문조정열 = r"내부거래|연결조정|조정|제거"
_부문매출줄 = r"^(매출액?|영업수익|수익)(\(주\d*\))?$"
_부문지역글 = r"지역|국가별|지리"


def 부문열표(표, 쌍=False):
    """부문이 열 묶음인 매출 표 하나를 읽는다. 반환 {"부문": [(이름, 값)], "총": 값 | None, "판정", "줄", "몫열"} 또는 None.
    값은 표에 적힌 수(단위 배수를 곱하지 않음). 부문마다 같은 자리(몫열)의 열을 읽는데, 부문 합이 「합계」 묶음의 같은 자리와 맞는
    자리 가운데 가장 뒤(부문간 수익을 뺀 순 몫)를 고른다. 맞는 자리가 없으면 묶음의 끝 열을 쓰고 판정 「어긋남」. 표 꼴의 규칙이다(회사 이름 없음)."""
    import 공시표 as G                                           # noqa: PLC0415
    머 = 표["머리줄수"]
    if 머 < 1 or 표["열수"] < 3:
        return None
    묶음 = None
    for r in range(머):
        칸 = [G.표준(표["격자"][r][j]) for j in range(1, 표["열수"])]
        조각 = []
        for j, x in enumerate(칸, start=1):
            if 조각 and 조각[-1][0] == x:
                조각[-1][1].append(j)
            else:
                조각.append((x, [j]))
        이름들 = [x for x, _js in 조각]
        부문 = [(x, js) for x, js in 조각 if x and not re.search(_부문뺄열, x)]
        if any(re.search(_기간머리, x) for x, _js in 부문):
            continue                                          # 기간 머리(3개월 · 누적 · 당기 · 전기) 줄은 부문 줄이 아니다
        if 쌍:
            부문 = [(x, js) for x, js in 부문 if not re.search(_부문계열, x)]
        if len(부문) >= 2 and len(set(이름들)) == len(이름들):     # 묶음 이름이 겹치지 않고(이어진 열) 부문이 둘 이상인 머리 줄
            묶음 = (부문, [(x, js) for x, js in 조각 if x and re.search(r"합계|총계", x) and not re.search(r"내부거래|조정|제거", x)])
            묶음줄, 조정묶 = r, [(x, js) for x, js in 조각 if x and re.search(_부문조정열, x)]
            break
    if 묶음 is None:
        return None
    부문, 합묶음 = 묶음
    줄, 개념 = None, "외부매출"
    for i in range(머, 표["줄수"]):
        이름 = G.표준(" ".join(dict.fromkeys(c for c in 표["격자"][i][:1] if c)))
        if re.search(_외부수익줄, 이름):
            줄 = (i, 이름)
            break
    if 줄 is None and 쌍:
        # 외부 매출 줄이 없는 부문 주석(매출액 한 줄, 부문간 포함). 조정 열이 있으면 「부문 합 + 조정 = 합계」 로 닫힘을 본다
        for i in range(머, 표["줄수"]):
            이름 = G.표준(표["격자"][i][0])
            if re.search(_부문매출줄, 이름):
                줄, 개념 = (i, 이름), "매출(부문간 포함)"
                break
    if 줄 is None:
        return None
    i = 줄[0]

    def 값(j):
        return G.칸수(표, i, j, 복사포함=True)
    폭 = {len(js) for _x, js in 부문}
    몫열, 판정, 총 = None, "합계 묶음 없음", None
    # 쌍 머리(3개월 · 누적): 부문 줄 아래 머리에서 누적 자리를 고른다. 부문마다 같은 자리다
    누적k = None
    if 쌍 and len(폭) == 1:
        n0 = next(iter(폭))
        for r2 in range(묶음줄 + 1, 머):
            자리 = [k for k in range(n0) if "누적" in G.표준(표["격자"][r2][부문[0][1][k]]) and "전" not in G.표준(표["격자"][r2][부문[0][1][k]])]
            if len(자리) == 1 and any("3개월" in G.표준(표["격자"][r2][j]) for j in 부문[0][1]):
                누적k = 자리[0]
                break
    if 누적k is not None:
        n = next(iter(폭))
        몫열 = 누적k
        합 = sum((값(js[몫열]) or 0.0) for _x, js in 부문)
        조정 = sum((값(js[몫열]) or 0.0) for _x, js in 조정묶 if len(js) == n)
        총 = 값(합묶음[0][1][몫열]) if 합묶음 and len(합묶음[0][1]) == n else None
        끝수 = len(부문) + 1
        if 총 is None:
            판정 = "합계 묶음 없음"
        elif abs(합 - 총) <= 끝수:
            판정 = "맞음"
        elif 조정묶 and abs(합 + 조정 - 총) <= 끝수 + len(조정묶):
            판정 = "맞음(조정 열로 닫힘)"
        else:
            판정 = "어긋남"
        낸 = [(x, 값(js[몫열])) for x, js in 부문 if 값(js[몫열]) is not None]
        if len(낸) < 2:
            return None
        return {"부문": 낸, "총": 총, "판정": 판정, "줄": 줄[1], "몫열": 몫열, "개념": 개념, "조정": 조정 if 조정묶 else None, "기간": "누적"}
    if len(폭) == 1:
        n = 폭.pop()
        for k in range(n - 1, -1, -1):
            합 = sum((값(js[k]) or 0.0) for _x, js in 부문)
            if 합묶음 and len(합묶음[0][1]) == n and 값(합묶음[0][1][k]) is not None:
                총k = 값(합묶음[0][1][k])
                if abs(합 - 총k) <= len(부문) + 1:                # 표에 적힌 단위의 끝수 맞춤(부문 수만큼)
                    몫열, 판정, 총 = k, "맞음", 총k
                    break
        if 몫열 is None:
            몫열 = n - 1
            if 합묶음:
                판정 = "어긋남"
                총 = 값(합묶음[0][1][-1]) if len(합묶음[0][1]) == n else None
    else:
        몫열 = -1
    낸 = [(x, 값(js[몫열])) for x, js in 부문 if 값(js[몫열]) is not None]
    if len(낸) < 2:
        return None
    return {"부문": 낸, "총": 총, "판정": 판정, "줄": 줄[1], "몫열": 몫열, "개념": 개념}


# 9차 회차 2번: 「II. 사업의 내용」 의 매출실적(사업부문별 품목) 표. 첫 열이 부문, 다음 이름 열에 「부문 계」 · 「소계」 줄이 있고 값 열이 기수(제NN기)다.
# 부문 계 합이 「총계」 줄과 맞으면 부문 매출(외부 고객 기준, 부문 내 내부거래 제거 뒤)로 읽는다. 표 꼴의 규칙이다(업종 낱말 없음)
_매출실적표글 = r"매출\s*실적|부문별\s*품목|매출\s*및\s*수주"
_부문계줄 = r"^(부문)?(소)?계$"
_총계줄 = r"^(총계|합계)$"


def _매출실적표(표, c, 기준일):
    """매출실적 표 하나를 읽는다. 반환 ({열: {부문: 값(표 단위)}}, {열: 총계}, 판정 {열: 글}). 못 읽으면 None."""
    import 공시표 as G                                           # noqa: PLC0415
    머 = 표["머리줄수"]
    if 머 < 1 or 표["열수"] < 3:
        return None
    열이 = [G.표준(x) for x in 표["열이름"]]
    수열 = [j for j in range(1, 표["열수"]) if not re.search(r"비율|%|비중", 열이[j])
           and any(G.수(표["격자"][i][j]) is not None for i in range(머, 표["줄수"]))]
    if not 수열:
        return None
    이름끝 = min(수열)
    기수 = [re.search(r"제(\d+)기", 열이[j]) for j in 수열]
    if not all(기수):
        return None                                           # 값 열이 기수(기간) 머리가 아닌 표(부문이 열인 요약표 따위)는 이 꼴이 아니다
    끝해 = int(c[2:6]) if c.startswith("FY") else int(기준일[:4])
    n0 = max(int(m.group(1)) for m in 기수)
    열자리 = {j: (c if int(m.group(1)) == n0 else "FY%d" % (끝해 - (n0 - int(m.group(1))))) for j, m in zip(수열, 기수)}
    묶, 총 = {}, {}
    for i in range(머, 표["줄수"]):
        r = 표["격자"][i]
        이름들 = [G.표준(x) for x in r[:이름끝]]
        부문 = 이름들[0] if 이름들 else ""
        if not 부문 or re.search(_부문조정열, 부문):
            continue
        if re.search(_총계줄, 부문):
            총 = {열자리[j]: G.칸수(표, i, j, 복사포함=True) for j in 수열}
            continue
        계 = any(re.search(_부문계줄, x) for x in 이름들[1:])
        묶.setdefault(부문, []).append((계, {열자리[j]: G.칸수(표, i, j, 복사포함=True) for j in 수열}))
    낸 = {}
    for 부문, 줄 in 묶.items():
        계줄 = [v for 계, v in 줄 if 계]
        if len(계줄) == 1:
            값 = 계줄[0]
        elif len(줄) == 1:
            값 = 줄[0][1]                                         # 품목 한 줄뿐인 부문은 그 줄이 부문 계다
        else:
            continue
        for k, v in 값.items():
            if v is not None:
                낸.setdefault(k, {})[부문] = v
    if not 총 or not any(len(v) >= 2 for v in 낸.values()):
        return None
    판정 = {}
    for k, 부 in 낸.items():
        if 총.get(k) is None:
            판정[k] = "총계 없음"
        else:
            판정[k] = "맞음" if abs(sum(부.values()) - 총[k]) <= len(부) + 1 else "어긋남"
    return 낸, 총, 판정


def 매출실적읽기(raw, 기준일, 열이름):
    """열마다 원문 「II. 사업의 내용」 매출실적 표의 부문 계. 가장 새 보고서부터 보고, 그 보고서의 비교 기수 열로 앞 열을 채운다
    (뒤 해 비교값을 먼저 쓰는 `_뒤해비교` 와 같은 뜻. 부문 이름 · 재분류가 가장 새 표시로 맞는다). 총계와 맞는 열만 쓴다.
    반환 {열: {"부문": {이름: 값(원)}, "총": 값, "판정": 글, "접수번호", "양식", "출처", "시작", "끝", "개월"}} 또는 {}."""
    try:
        import 공시표 as G                                       # noqa: PLC0415
    except Exception:                                          # noqa: BLE001
        return {}
    낸 = {}
    for 차례 in (0,):
        for c in reversed(list(열이름)):
            문, 길 = _원문표들(raw, 기준일, c)
            if not 문:
                continue
            for 표 in 문.get("표") or []:
                if 표.get("연결") is not None or not re.search(_매출실적표글, G.맥락(표)):
                    continue
                배 = G.단위배수(표.get("단위"))
                읽 = _매출실적표(표, c, 기준일) if 배 is not None else None
                if not 읽:
                    continue
                값들, 총, 판정 = 읽
                for k, 부 in 값들.items():
                    if k not in 열이름 or k in 낸 or 판정.get(k) != "맞음":
                        continue
                    끝 = "%s-12-31" % k[2:6] if k.startswith("FY") else 기준일
                    낸[k] = {"부문": {n: v * 배 for n, v in 부.items()}, "총": 총[k] * 배, "판정": 판정[k],
                            "접수번호": os.path.basename(길)[:14], "양식": os.path.basename(os.path.dirname(길)),
                            "출처": _표이름(표, 길), "시작": "%s-01-01" % 끝[:4], "끝": 끝, "개월": int(끝[5:7])}
                break
    return 낸


def 부문매출읽기(raw, 기준일, 열이름, 연결=True):
    """열마다 원문 연결 주석 「부문별 매출액」 표의 외부 매출(없으면 매출) 다음 「부문매출/1」(sec_부문.py 와 같은 꼴, 국내 원문 표). 없으면 None."""
    try:
        import 공시표 as G                                       # noqa: PLC0415
    except Exception:                                          # noqa: BLE001
        return None
    값표, 멤버, 서류, 검산 = {}, {}, [], []
    for c in 열이름:
        문, 길 = _원문표들(raw, 기준일, c)
        if not 문:
            continue
        끝 = "%s-12-31" % c[2:6] if c.startswith("FY") else 기준일
        시작 = "%s-01-01" % 끝[:4]
        개월 = int(끝[5:7])
        접수 = os.path.basename(길)[:14]
        양식 = os.path.basename(os.path.dirname(길))
        표들 = [t for t in _주석표들(문, 연결) if _당기표인가(t)]
        본표있음 = any(re.search(_부문표, G.맥락(t)) for t in 표들)        # 부문별 매출 표가 있으면 그것만 본다(종전 그대로)
        # 9차 회차 2번: 종전 길(부문별 매출 표 · 부문이 열인 수익 구분 표)로 그 열을 못 읽었을 때만, 부문 주석 제목 변형 · 쌍 머리(3개월 · 누적)
        # 표를 누적 칸으로 읽는다(둘째 차례). 지역 · 국가 정보 표는 부문이 아니라 빼고 본다
        for 쌍차례, 표 in [(False, t) for t in 표들] + [(True, t) for t in 표들]:
            if 쌍차례 and any(c in v for v in 값표.values()):
                break
            쌍묶 = None
            if 쌍차례:
                if not (re.search(_부문주석제목, G.맥락(표)) and 표["머리줄수"] >= 2) or re.search(_부문지역글, G.맥락(표)):
                    continue
                쌍묶 = 부문열표(표, 쌍=True)
                if not (쌍묶 and 쌍묶.get("기간") == "누적"):
                    continue
            if 쌍묶 or not re.search(_부문표, G.맥락(표)):
                열묶 = 쌍묶 or (부문열표(표) if (not 본표있음 and re.search(_부문열표글, G.맥락(표))) else None)
                배 = G.단위배수(표.get("단위"))
                if not 열묶 or 배 is None or (not 쌍묶 and "3개월" in G.표준(" ".join(표.get("앞글") or [])[-40:])):
                    continue
                for 이름, v in 열묶["부문"]:
                    멤버.setdefault(이름, {"멤버": 이름, "이름": 이름, "종류": "보고부문"})
                    값표.setdefault(이름, {})[c] = {"값": v * 배, "시작": 시작, "끝": 끝, "개월": 개월, "기간종류": "누계" if 개월 < 12 else "연간",
                                                 "개념": 열묶.get("개념") or "외부매출", "단위": "KRW", "접수번호": 접수, "양식": 양식, "접수일": None}
                if 열묶["총"] is not None:
                    합 = sum(v for _n, v in 열묶["부문"]) * 배
                    z = {"종류": "매출", "접수번호": 접수, "시작": 시작, "끝": 끝, "기간id": c, "개념": 열묶.get("개념") or "외부매출",
                         "보고부문합": 합, "총": 열묶["총"] * 배, "차": 합 - 열묶["총"] * 배, "판정": 열묶["판정"]}
                    if 열묶.get("조정") is not None:
                        z["조정"] = 열묶["조정"] * 배
                    검산.append(z)
                서류.append({"양식": 양식, "접수번호": 접수, "출처": _표이름(표, 길) + ("(부문 주석 쌍 머리 표, 누적 칸)" if 쌍묶 else "(부문이 열인 수익 구분 표)")})
                break
            배 = G.단위배수(표.get("단위"))
            if 배 is None or 표["머리줄수"] < 1:
                continue
            머리 = 표["격자"][표["머리줄수"] - 1]
            열들 = [(j, G.표준(머리[j])) for j in range(1, 표["열수"])
                   if 머리[j] and not re.search(_부문뺄열, G.표준(머리[j])) and "3개월" not in G.표준(표["열이름"][j])]
            if not 열들:
                continue
            줄 = {G.표준(이름): i for 이름, _c, i in G.줄들(표)}
            i = next((줄[k] for k in 줄 if re.search(r"외부(고객)?(매출|수익)", k)), None)
            개념 = "외부매출"
            if i is None:
                i = next((줄[k] for k in 줄 if re.fullmatch(r"(매출액?|수익|영업수익)", k)), None)
                개념 = "매출"
            if i is None:
                continue
            합열 = next((j for j in range(표["열수"]) if "합계" in G.표준(머리[j])), None)
            합 = 0.0
            for j, 이름 in 열들:
                v = G.칸수(표, i, j, 복사포함=True)
                if v is None:
                    continue
                v *= 배
                합 += v
                멤버.setdefault(이름, {"멤버": 이름, "이름": 이름, "종류": "보고부문"})
                값표.setdefault(이름, {})[c] = {"값": v, "시작": 시작, "끝": 끝, "개월": 개월, "기간종류": "누계" if 개월 < 12 else "연간",
                                             "개념": 개념, "단위": "KRW", "접수번호": 접수, "양식": 양식, "접수일": None}
            if 합열 is not None:
                총 = G.칸수(표, i, 합열, 복사포함=True)
                if 총 is not None:
                    총 *= 배
                    검산.append({"종류": "매출", "접수번호": 접수, "시작": 시작, "끝": 끝, "기간id": c, "개념": 개념,
                               "보고부문합": 합, "총": 총, "차": 합 - 총, "판정": "맞음" if abs(합 - 총) <= max(1.0, 배) * 2 else "어긋남"})
            서류.append({"양식": 양식, "접수번호": 접수, "출처": _표이름(표, 길)})
            break
    # 9차 회차 2번: 사업의 내용 매출실적 부문 계를 「매출실적:<부문>」 멤버로 더한다. 주석 부문 표(부문간 포함)와 섞이지 않게 머리를 단다.
    # 사람이 구조.매출구분[s]._부문멤버 에 이 멤버를 적으면 공시채움.py ⑥ 이 86 ~ 91 을 근거와 함께 채운다
    실적 = 매출실적읽기(raw, 기준일, 열이름) if 연결 else {}
    for c, x in 실적.items():
        for 이름, v in x["부문"].items():
            m = "매출실적:%s" % 이름
            멤버.setdefault(m, {"멤버": m, "이름": "%s(사업의 내용 매출실적 부문 계)" % 이름, "종류": "매출실적 부문"})
            값표.setdefault(m, {})[c] = {"값": v, "시작": x["시작"], "끝": x["끝"], "개월": x["개월"], "기간종류": "누계" if x["개월"] < 12 else "연간",
                                      "개념": "매출실적 부문 계", "단위": "KRW", "접수번호": x["접수번호"], "양식": x["양식"], "접수일": None}
        합 = sum(x["부문"].values())
        검산.append({"종류": "매출", "접수번호": x["접수번호"], "시작": x["시작"], "끝": x["끝"], "기간id": c, "개념": "매출실적 부문 계",
                   "보고부문합": 합, "총": x["총"], "차": 합 - x["총"], "판정": x["판정"]})
        서류.append({"양식": x["양식"], "접수번호": x["접수번호"], "출처": x["출처"] + "(사업의 내용 매출실적 부문 계, %s)" % c})
    if not 값표:
        return None
    return {"형식": "부문매출/1", "도구": "dart_원천.py(국내 원문 연결 주석 부문별 매출 표)", "기준일": 기준일, "통화": "KRW",
            "단위": "공시 값 그대로(원 단위) · 13번으로 옮길 때 메타.환산배율로 나눈다",
            "서류": 서류, "멤버": sorted(멤버.values(), key=lambda m: m["멤버"]), "값표": {"매출": 값표}, "검산": 검산,
            "메모": "부문 이름을 매출 구분에 대응하는 것은 사람 판단이다. 구조.매출구분[s]._부문멤버 에 부문 이름을 적으면 공시채움.py ⑥ 이 86 ~ 91 을 채운다. "
                    "「매출실적:」 멤버는 사업의 내용 매출실적 표의 부문 계(총계와 맞는 열만)이고, 머리 없는 멤버는 연결 주석 부문 표다(개념 칸이 부문간 포함 여부를 적는다)"}


def 대시빼기(x):
    """산출 글에서 em-dash 를 뺀다(넥센 6차 결함 3). 「, 」 는 「: 」 로, 남은 것은 「-」 로. 키는 두고 값만 바꾼다."""
    if isinstance(x, str):
        return x.replace(" — ", ": ").replace("— ", ": ").replace(" —", ":").replace("—", "-")
    if isinstance(x, list):
        return [대시빼기(v) for v in x]
    if isinstance(x, dict):
        return {k: 대시빼기(v) for k, v in x.items()}
    return x


def _판단값(묶음):
    """`dart_원천문턱.json` 의 최상위 묶음 하나(판단값). 못 읽으면 {}."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json"), encoding="utf-8"))
        return d.get(묶음) or {}
    except Exception:                                          # noqa: BLE001
        return {}


def _부문연결견줌(out, 부, 물):
    """12차 코웨이 Q5. 부문 검산은 같은 표 소계와만 맞춘다. 보고부문 합을 같은 열 13번 62(연결 매출)와도 견주고, 차가 문턱보다 크면 물음을 올린다."""
    몫 = (_판단값("부문검산").get("연결매출차몫") or {}).get("값")
    열이름 = out.get("열이름") or []
    매 = (out.get("원천") or {}).get("62") or []
    if 몫 is None or not 열이름:
        return
    틀 = []
    for z in 부.get("검산") or []:
        c = z.get("기간id")
        if c not in 열이름 or 열이름.index(c) >= len(매):
            continue
        v = 매[열이름.index(c)]
        if not isinstance(v, (int, float)) or v <= 0:
            continue
        합 = z.get("보고부문합")
        if "부문간" in ("%s" % z.get("개념")):
            if z.get("조정") is None:
                continue
            합 = (합 or 0.0) + z["조정"]
        if not isinstance(합, (int, float)) or abs(합 - v) <= float(몫) * v:
            continue
        z["연결매출"], z["연결차"], z["연결판정"] = v, 합 - v, "어긋남"
        틀.append(z)
    if not 틀:
        return
    글 = " · ".join("%s %s 합 %s원 대 연결 매출(62) %s원(차 %s원, %.1f%%)" % (z["기간id"], z.get("개념"), "{:,.0f}".format(z["보고부문합"]), "{:,.0f}".format(z["연결매출"]),
                                                            "{:,.0f}".format(z["연결차"]), z["연결차"] / z["연결매출"] * 100) for z in 틀)
    물.append({"번호": None, "종류": "부문검산", "이름": "부문 매출 합 대 연결 매출",
              "물음": "부문 매출 표의 합이 연결 매출과 다릅니다(%s). 표 소계끼리는 맞아 검산이 「맞음」 이었습니다. 빠진 매출(리스매출 · 부문 밖 매출 따위)이 있는지 "
                      "보고, 이 표를 매출 구분(_부문멤버)에 쓸지 정합니다" % 글})
    out.setdefault("주의", []).append("부문 매출 합이 연결 매출(62)과 다릅니다: %s" % 글)


def 원천덧(out, raw, 기준일, 별도=False):
    """폴더조립 끝에서 부른다. 소비처 · 물음 · 태그 줄 원천근거 · 주식 · 부문매출을 out 에 더한다."""
    구분 = "별도" if 별도 else "연결"
    _원천근거_태그줄(out, 구분, 기준일)
    소, 물 = 소비처와물음(out)
    out["소비처"] = 소
    try:
        주 = 주식읽기(raw, 기준일)
    except Exception as e:                                     # noqa: BLE001
        주 = None
        out["주의"].append("주식의 총수 표를 읽지 못했습니다(%s)" % type(e).__name__)
    if 주:
        out["주식"] = dict(주, 기준일=기준일, 설명="기준일 보고서 원문 「주식의 총수 현황」. 단위 주. 공시채움.py 가 95 · 96 에 옮긴다(환산배율로 나누지 않는다)")
        if 주.get("우선주발행"):
            물.append({"번호": 98, "종류": "원천", "이름": "우선주 차감 금액", "금액": None, "기본": None,
                      "물음": "우선주 %s주(자기주식 %s주)가 있습니다. 98 에 차감 금액(시가 × 주수 따위)을 둘지, 0 으로 두고 보통주와 같은 몫으로 볼지 정합니다"
                              % ("{:,.0f}".format(주["우선주발행"]), "{:,.0f}".format(주.get("우선주자기") or 0))})
    else:
        out["주의"].append("기준일 보고서 원문에서 「주식의 총수 현황」 표를 못 찾았습니다. 95 · 96 은 사람이 옮깁니다")
    try:
        부 = 부문매출읽기(raw, 기준일, out.get("열이름") or [], 연결=not 별도)
    except Exception as e:                                     # noqa: BLE001
        부 = None
        out["주의"].append("부문별 매출 표를 읽지 못했습니다(%s)" % type(e).__name__)
    if 부:
        out["부문매출"] = 부
        _부문연결견줌(out, 부, 물)
    out["물음"] = 물
    return out


def 폴더조립(raw, 기준일, 별도=False, 입력=None, 단일표시=단일표시기본, 해수=2):
    """`raw` 폴더(받아 둔 `_raw/`)만 읽어 조립한다. 파일을 쓰지 않는다 — 결과 dict 를 낸다.
    해수 = 실적 회계연도 열의 수(S10-16 — 기본 2 · 템플릿 `기간.실적연도수` 와 맞춘다). 셋째 해부터는 앵커 시계열의 그 해 사업보고서(잔액 당기말 ·
    손익 연간)만 읽는다 — 반기보고서의 전기 · 전전기 비교 칸은 둘째 · 첫째 해에만 있다."""
    구분 = "별도" if 별도 else "연결"
    후보 = sorted(glob.glob(os.path.join(raw, "dart_재무_%s_*.json" % 구분)))
    길 = 입력 or (후보[-1] if 후보 else None)
    if not 길 or not os.path.exists(길):
        raise SystemExit("%s/dart_재무_%s_*.json 이 없습니다 — dart_fetch.py 를 먼저 도십시오"
                         % (raw, 구분))

    d = json.loads(io.open(길, encoding="utf-8").read())
    항목 = d.get("list") or []

    # ── 연간 손익 두 해는 **앵커 시계열**에서 받는다 ─────────────────────
    # 반기보고서의 손익에는 전기 연간 값이 없다(frmtrm_amount=None,
    # frmtrm_add_amount 는 전년 **동반기**다). 앵커의 각 해 `list` 가 그 해
    # 사업보고서 전체 재무제표라 거기서 연간 값을 받는다 — 새로 조회하지 않는다.
    앵커길 = os.path.join(raw, "dart_앵커시계열.json")
    연간 = {}
    # **별도 모드에서는 앵커를 섞지 않는다.** 앵커 시계열은 연결 기준이라 별도 열에
    # 연결 연간을 채우면 **두 회사가 한 표에 섞인다** — 실측(두산에너빌리티):
    # 별도 조립의 FY2024 매출이 16.2조(연결)로 찍혔다(별도는 그 절반이 안 된다).
    # 별도 연간 손익은 사업보고서의 별도 재무제표에서 와야 한다 — 없으면 비운다.
    if 별도:
        # 2026-11-29 회차 시험 — 종속회사가 없어 연결 재무제표가 없는 회사는 앵커도 전부 별도(OFS)로 받는다. 그때는 섞일 연결이 없으므로 앵커를 쓴다
        try:
            with io.open(앵커길, encoding="utf-8") as _f:
                _앵 = json.load(_f)
            앵커모두별도 = bool(_앵.get("해")) and all(h.get("재무구분") == "OFS" for h in _앵.get("해"))
        except Exception:                                    # noqa: BLE001
            앵커모두별도 = False
        if not 앵커모두별도:
            앵커길 = ""
    보탠 = {}                                   # 2026-10-25 Y2 — `이력판정.py --앵커에보태기` 가 보탠 해(신고서 · 분할회사 주석)
    if 앵커길 and os.path.exists(앵커길):
        try:
            앵 = json.loads(io.open(앵커길, encoding="utf-8").read())
            for h in (앵.get("해") or []):
                연간[int(h.get("사업연도") or 0)] = h.get("list") or []
                if h.get("원천"):
                    보탠[int(h.get("사업연도") or 0)] = h["원천"]
        except Exception:                                    # noqa: BLE001
            pass
    # 보탠 해는 앵커 네 줄(관측 · 관문 ② 재료)에는 남기고 13번 실적 열에는 쓰지 않는다 — 재무상태표 칸이 없고 보고실체가 다를 수 있다
    # (분할 전 사업 · 신고서 소급 결합). 실적 열은 대상 자신의 사업보고서 해만이다
    앵커연간 = 연간
    연간 = {y: v for y, v in 연간.items() if y not in 보탠}
    끝해 = max(연간) if 연간 else int(기준일[:4]) - 1
    해수 = max(2, int(해수 or 2))
    해들 = tuple(range(끝해 - 해수 + 1, 끝해 + 1))
    앞해들 = 해들[:-2]                      # S10-16 — 셋째 해부터(앵커 사업보고서만)
    해들 = 해들[-2:]

    # 2026-12-03 5차 결함 10: 연간 열은 뒤 해 사업보고서의 전기 비교값(재분류 반영)을 먼저 쓴다(`_뒤해비교`). 넥센타이어 FY2023 은
    # 원 보고서(물류원가 별도 표시)를 읽어 판관비가 941억 작았고 66 이 항등식으로 2,811억(공시 1,870억)이 됐다
    비교 = _뒤해비교(연간)

    def 열원천짓기(뒤해, 비=None):
        def 목(y):
            쓸 = 비교 if 비 is None else 비
            return 쓸[y][0] if (뒤해 and y in 쓸) else 연간.get(y)
        return [([(목(y), "thstrm_amount")], (목(y), "thstrm_amount", None)) for y in 앞해들] + [
            # (잔액 원천들, 흐름 원천) — 잔액은 앞에서부터 본다, 흐름은 (항목들, 칸, 폴백칸)
            # **반기보고서의 BS 에는 전전기말이 없다**(bfefrmtrm 이 빈다) — 첫 열의
            # 잔액도 앵커 그 해(사업보고서)의 당기말에서 받는다
            ([(목(해들[0]), "thstrm_amount"), (항목, "bfefrmtrm_amount")],
             (목(해들[0]), "thstrm_amount", None)),
            # **둘째 열도 사업보고서 당기말이 먼저다** (2026-09-13, 펄어비스 45행 사채 FY2025 빈칸) —
            # 반기 전기말 비교(frmtrm)에는 줄이 빠진 계정이 있다. 거기 없는 행만 반기 frmtrm 으로 메운다.
            ([(목(해들[1]), "thstrm_amount"), (항목, "frmtrm_amount")],
             (목(해들[1]), "thstrm_amount", None)),
            # **반기 함정** — 손익·CF 는 누계(add)를 먼저 보고, 연차라 add 가 비면
            # thstrm 으로 떨어진다
            ([(항목, "thstrm_amount")], (항목, "thstrm_add_amount", "thstrm_amount")),
        ]
    열이름 = ["FY%d" % y for y in 앞해들] + ["FY%d" % 해들[0], "FY%d" % 해들[1], "당기"]
    if 비교:                         # 13번 행 값이 반올림 안에서 같은 재무제표는 원 보고서로 되돌린다(표시만 바뀐 경우)
        되돌릴 = _뒤해되돌림(비교, 조립(열원천짓기(False), 단일표시, 열이름, 줄없음채움=False)["원천"],
                         조립(열원천짓기(True), 단일표시, 열이름, 줄없음채움=False)["원천"], list(앞해들) + list(해들) + [None])
        if 되돌릴:
            비교 = _뒤해비교(연간, 되돌릴=되돌릴)
    열원천 = 열원천짓기(True)
    더 = {}
    out = 조립(열원천, 단일표시, 열이름,
               보충=lambda 원, 태, 열들: 주석보충(원, 태, 열들, raw, 기준일, 별도, 더=더))
    # ── 공급자금융약정(5차 결함 12), 금액과 지급기일을 적고 분류는 사람에게 묻는다. 도구는 35 · 37 어느 쪽으로도 옮기지 않는다 ──
    if 더.get("공급자금융약정"):
        def _일(x):
            return "~".join("%s" % ("%g" % v if v is not None else "?") for v in x) + "일"
        공들 = 더["공급자금융약정"]
        for 공 in 공들:
            공["분류"] = None
            공["판단"] = "사람: 이자부부채(순차입금)로 볼지 운전자본(매입채무 · 미지급금)에 둘지"
        끝 = 공들[-1]
        out["공급자금융약정"] = 공들
        out["주의"].append(
            "**공급자금융약정 채무가 있습니다(%s)**: %s. 출처 %s. 이 채무를 이자부부채로 볼지 운전자본에 둘지에 따라 순차입금과 순운전자본이 갈립니다. "
            "도구는 분류하지 않았습니다. 지급기일이 비교 가능한 채무보다 길면 차입 성격이 짙다는 신호이니 주석과 약정 내용을 보고 정하십시오. "
            "유형이 차입금인 몫은 차입금 줄(37 · 38)에 이미 들어 있는지 확인하십시오"
            % (끝["열"], " · ".join("%s 장부금액 %s원%s" % (
                유형, "{:,.0f}".format(금액),
                "(%s)" % (", ".join(x for x in (
                    ("지급기일 %s" % _일(끝["지급기일"].get(유형) or 끝["지급기일"].get("약정 전체")))
                    if (끝["지급기일"].get(유형) or 끝["지급기일"].get("약정 전체")) else "",
                    ("비교 가능한 채무 %s" % _일(끝["비교채무지급기일"].get(유형) or 끝["비교채무지급기일"].get("약정 전체")))
                    if (끝["비교채무지급기일"].get(유형) or 끝["비교채무지급기일"].get("약정 전체")) else "") if x) or "지급기일 공시 못 읽음"))
                for 유형, 금액 in 끝["장부금액"].items()), " · ".join(dict.fromkeys(끝["출처"]))))
    탐 = 더.get("공급자금융탐지") or []
    if 탐:
        본문 = sum(x["본문언급"] for x in 탐)
        상태 = ("표 있음(약정 표 읽음)" if any(x["표"] for x in 탐) else
              "본문 언급만(표 못 읽음)" if 본문 else
              "기준서 개정 소개 문단 언급만" if any(x["개정언급"] for x in 탐) else "낱말 없음")
        out["공급자금융탐지"] = {"상태": 상태, "열": 탐,
                           "뜻": "원문 주석 표(공급자금융약정 장부금액 · 지급기일)와 글(XML 곁 txt)을 열마다 본 결과. 분류는 사람이 정한다"}
        if not any(x["표"] for x in 탐):
            out["주의"].append("공급자금융약정 탐지: %s(본 원문 %s). 약정 표가 없어 35 · 37 은 그대로 두었습니다%s"
                              % (상태, " · ".join("%s %s" % (x["열"], "/".join(x["원문"]) or "원문 없음") for x in 탐),
                                 ". 본문 언급 보기: %s" % " / ".join(sum((x["보기"] for x in 탐), [])[:2]) if 본문 else ""))
    if 더.get("금융자산영업성"):
        out["금융자산영업성"] = dict(더["금융자산영업성"], 뜻="기준일 열 주석의 기타금융자산 구성 가운데 영업 성격일 수 있는 줄(판단값 `기타금융자산영업성`). 분류는 사람이 정한다")
    # 12차 한섬 Q1. 투자부동산 공정가치(갈래 사이 산출 키 `투자부동산공정가치` {값, 단위, 근거}). 값은 열 차례로 가장 늦은 열
    if 더.get("투자부동산공정가치"):
        투 = 더["투자부동산공정가치"]
        끝 = [c for c in (out.get("열이름") or []) if c in 투][-1:] or sorted(투)[-1:]
        x = 투[끝[0]]
        out["투자부동산공정가치"] = {"값": x["값"], "단위": "원", "열": 끝[0],
                              "근거": "%s %s 「%s」 %s원%s. 공시만 된 공정가치(재무상태표는 원가)" % (끝[0], x["표"], x["줄"], "{:,.0f}".format(x["값"]),
                                                                       (", 같은 표 장부 %s원" % "{:,.0f}".format(x["장부"])) if x.get("장부") is not None else ""),
                              "장부": x.get("장부"), "열별": {c: {"값": v["값"], "장부": v.get("장부"), "표": v["표"]} for c, v in 투.items()}}
    # 12차 코웨이 Q6. 영업활동 안의 설비 증감(렌탈자산 따위). 80 은 투자활동 줄만이다. 값은 그대로 두고 물음 재료로 적는다(소비처와물음이 올린다)
    if 더.get("영업활동설비"):
        out["영업활동설비"] = {"열": 더["영업활동설비"],
                          "뜻": "현금흐름 주석의 영업활동 자산부채 변동 줄 가운데 설비 성격(판단값 `영업활동설비`). 13번 80(유형자산 취득, 투자활동)에 들지 않는다. 음수가 취득(현금 유출)이다"}
    for k, v in (out.get("원천근거") or {}).items():               # 「줄 없음」 근거의 기준일 칸, 재무기준일(주석 보충 근거와 같다)
        if isinstance(v, list) and len(v) > 1 and v[1] is None:
            v[1] = 기준일
    연해 = list(앞해들) + list(해들)
    out["열출처"] = {}
    for y in 연해:
        if y in 비교:
            out["열출처"]["FY%d" % y] = dict(비교[y][1])
        elif 연간.get(y):
            out["열출처"]["FY%d" % y] = {묶: "%s 당기" % _보고서표지(연간[y], y) for 묶, _s in _비교묶음}
    out["열출처"]["당기"] = {묶: "기준일 보고서 당기%s" % (" 누계" if 묶 != "재무상태표" else "말") for 묶, _s in _비교묶음}
    # 원 보고서 값과 뒤 해 비교값이 다른 칸(재분류 · 재작성). 주석 보충을 빼고 두 번 조립해 맞댄다(같은 규칙 · 원천만 다르다)
    재분류 = []
    if any(y in 비교 for y in 연해):
        뒤 = 조립(열원천, 단일표시, 열이름, 줄없음채움=False)["원천"]
        원 = 조립(열원천짓기(False), 단일표시, 열이름, 줄없음채움=False)["원천"]
        for i, y in enumerate(연해):
            if y not in 비교:
                continue
            for k in sorted(set(뒤) | set(원), key=lambda x: int(x) if x.isdigit() else 9999):
                a, b = (원.get(k) or [None] * len(열이름))[i], (뒤.get(k) or [None] * len(열이름))[i]
                if a == b or (a is not None and b is not None and abs(a - b) < 1):
                    continue
                묶 = _행묶음(k)
                재분류.append({"번호": k, "열": "FY%d" % y, "원보고서값": a, "쓴값": b, "쓴보고서": 비교[y][1].get(묶)})
    out["재분류"] = 재분류
    # 12차 한섬 Q9. 금액이 같고 이름만 바뀐 줄이 13번 다른 행으로 가는지 본다. 값은 바꾸지 않고(쓴 보고서 그대로) 물음만 올린다.
    #   이름 대조로 바꾼 판(견줌용)을 한 번 더 조립해, 한 행에서 빠진 금액이 다른 행에 같은 금액으로 들어간 짝만 적는다
    try:
        이름비교 = _뒤해비교(연간, 이름대조=True)
        이름해 = [y for y in 연해 if y in 이름비교 and (y not in 비교 or 이름비교[y][2] != 비교[y][2])]
        바뀜 = []
        if 이름해:
            원판 = 조립(열원천, 단일표시, 열이름, 줄없음채움=False)["원천"]
            새판 = 조립(열원천짓기(True, 이름비교), 단일표시, 열이름, 줄없음채움=False)["원천"]
            for y in 이름해:
                i = 연해.index(y)
                for 묶, 글들 in 이름비교[y][2].items():
                    폭 = 이름비교[y][3].get(묶) or 1.0
                    for 글 in 글들:
                        m = re.match(r"(.+) 에서 (.+)\(금액 같음 ([\d,.-]+)\)$", 글)
                        if not m:
                            continue
                        x = float(m.group(3).replace(",", ""))
                        def _차(k):
                            return ((새판.get(k) or [None] * len(열이름))[i] or 0.0) - ((원판.get(k) or [None] * len(열이름))[i] or 0.0)
                        행들 = [k for k in set(원판) | set(새판) if _행묶음(k) == 묶 and k.isdigit()]
                        빠 = [k for k in 행들 if abs(_차(k) + x) <= 폭]
                        듦 = [k for k in 행들 if abs(_차(k) - x) <= 폭]
                        if 빠 and 듦 and 빠[0] != 듦[0]:
                            바뀜.append({"열": "FY%d" % y, "원이름": m.group(1), "뒤이름": m.group(2), "금액": x, "지금행": int(빠[0]), "뒤해행": int(듦[0]),
                                       "뒤해보고서": 이름비교[y][1].get(묶)})
        if 바뀜:
            out["줄이름바뀜"] = 바뀜
            글 = " · ".join("%s 「%s」 %s원: 지금 %d, 뒤 해 보고서 「%s」 이면 %d" % (z["열"], z["원이름"], "{:,.0f}".format(z["금액"]), z["지금행"], z["뒤이름"], z["뒤해행"])
                           for z in 바뀜[:6])
            out["주의"].append("**금액은 같고 줄 이름이 바뀌어 13번 행이 갈리는 칸이 있습니다**: %s. 값은 원 보고서대로 두었습니다" % 글)
    except Exception as e:                                     # noqa: BLE001
        out["주의"].append("줄 이름 대조를 하지 못했습니다(%s)" % type(e).__name__)
    out["재분류줄"] = {"FY%d" % y: 비교[y][2] for y in 연해 if y in 비교}     # 원 보고서와 뒤 해 비교값이 반올림 밖에서 다른 공시 줄(재무제표별)
    if 재분류:
        out["주의"].append(
            "**뒤 해 사업보고서의 전기 비교값(재분류 반영)을 연간 열에 두었습니다**: 원 보고서 값과 차이 난 칸 %d곳: %s. 어느 보고서 값을 썼는지는 `열출처` · `재분류` 에 있습니다"
            % (len(재분류), " · ".join("%s %s %s 에서 %s" % (x["번호"], x["열"], "{:,.0f}".format(x["원보고서값"]) if x["원보고서값"] is not None else "없음",
                                                       "{:,.0f}".format(x["쓴값"]) if x["쓴값"] is not None else "없음") for x in 재분류[:6])))
    out["열설명"] = (["FY%d(잔액 · 손익 모두 %s, S10-16)" % (y, "뒤 해 사업보고서 전기 비교값" if y in 비교 else "앵커 그 해 사업보고서") for y in 앞해들] +
                  ["FY%d(잔액 %s · 손익 %s)" % (해들[0], "뒤 해 사업보고서 전기말 비교값, 없으면 반기 전전기말" if 해들[0] in 비교 else "사업보고서 기말",
                                            "뒤 해 사업보고서 전기 비교값" if 해들[0] in 비교 else "앵커 연간"),
                   "FY%d(잔액 사업보고서 기말 → 없으면 반기 전기말·손익 앵커 연간)" % 해들[1],
                   "당기(잔액 당기말·손익 누계 add)"])
    out["열이름"] = 열이름
    없는해 = [y for y in 앞해들 if not 연간.get(y)]
    if 없는해:
        out["주의"].append("**앵커에 %s 사업보고서가 없어 그 열을 비웠습니다** — `dart_fetch.py --해수` 로 앵커를 늘리거나 `--해수` 를 줄이십시오"
                          % " · ".join("%d" % y for y in 없는해))

    # ── 현금흐름표 순이익 행이 3개월인지 — dart_fetch 와 같은 판정 ─────────
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import dart_fetch as _DF                                # noqa: PLC0415
        대조 = _DF._현금순이익대조(항목)
    except Exception:                                          # noqa: BLE001
        대조 = None
    if 대조:
        out["현금흐름표_순이익대조"] = {k: v for k, v in 대조.items() if k != "행"}
        out["주의"].append(
            "**당기 열 현금흐름표의 「%s」 행이 손익계산서 누계와 다릅니다 — 판정 %s** "
            "(CF API %s / 손익 3개월 %s / 손익 누계 %s). 이 행을 쓰는 곳은 손익계산서 누계를 쓰십시오"
            % (대조["계정"], 대조["판정"], "{:,.0f}".format(대조["준값"]),
               "{:,.0f}".format(대조["손익_3개월"]) if 대조["손익_3개월"] is not None else "—",
               "{:,.0f}".format(대조["손익_누계"])))

    if 연간 and (not 별도 or 앵커길):
        try:                                                   # 7차 회차 8번: 연결 범위 변동 신호(사업결합 · 비지배지분 · 관계기업)
            신호 = 구조신호(raw, sorted(앵커연간), out.get("원천"), out.get("열이름"))
        except Exception as e:                                 # noqa: BLE001
            신호 = {}
            out["주의"].append("구조 단절 신호를 읽지 못함: %s" % e)
        out["앵커"] = 앵커네줄(앵커연간, 단일표시, 제외해=set(보탠), 원문신호=신호)
        if 신호:
            out["앵커"]["구조신호"] = {str(k): v for k, v in sorted(신호.items())}
        앵 = out["앵커"]
        for r in 앵.get("시계열") or []:                     # 보탠 해 표지 — 앵커 표에서 「신고서 · 분할회사 주석」 해로 보이게
            if r.get("사업연도") in 보탠:
                r["원천"] = {k: 보탠[r["사업연도"]].get(k) for k in ("종류", "접수번호", "보고실체", "개월") if 보탠[r["사업연도"]].get(k) is not None}
        if 보탠:
            out["주의"].append("앵커에 신고서 · 분할회사 주석에서 보탠 해 %s 가 있다 — 앵커 네 줄(관측)에만 쓰고 13번 실적 열에는 쓰지 않았다(`이력판정.py`)"
                              % " · ".join("%d" % y for y in sorted(보탠)))
        if 앵.get("항등식_어긋난해"):
            out["주의"].append(
                "**앵커 %d해에서 「매출 − 매출원가 − 판관비 = 영업이익」이 어긋납니다** — %s. "
                "판관비 밖에 따로 표시된 줄과 금액이 같은 해는 그 줄을 판관비에 더해 읽으면 닫힙니다(표시 차). 나머지 해는 회전일수 · 국면 · 상하한 범위 산정에서 "
                "빼십시오(부호 반전이면 크기로 읽으면 맞습니다). 뒤 해 사업보고서가 있는 해는 이미 그 전기 비교값(재분류 반영)으로 봤습니다"
                % (len(앵["항등식_어긋난해"]), " · ".join("%d %s" % (r["사업연도"], r["항등식"][len(항등식불일치):])
                                                     for r in 앵["시계열"] if r["사업연도"] in 앵["항등식_어긋난해"])))
        if 앵.get("구조단절후보"):
            out["주의"].append(
                "**앵커에 구조 단절 후보가 %d곳 있습니다** — %s. 앵커 표를 구조 블록으로 끊을지 정하십시오"
                "(분할 · 합병 · 부분 연도는 회전일수와 이익률 범위를 오염시킵니다)"
                % (len(앵["구조단절후보"]), " · ".join("%s 매출 %s배(%s)" % (x["해"], "%.2f" % x["매출배수"] if x.get("매출배수") is not None else "모름", x["의심"])
                                                   for x in 앵["구조단절후보"])))
    if 별도 and not 연간:
        out["주의"].append(
            "**별도 모드 — 연간 두 해를 비웠습니다.** 앵커 시계열은 연결 기준이라 "
            "섞지 않습니다. 별도 연간 손익이 필요하면 사업보고서의 별도 재무제표를 "
            "받아 넣으십시오")
    elif not 연간:
        out["주의"].append(
            "**앵커 시계열이 없어 연간 손익 두 해를 못 채웠습니다** — "
            "`dart_fetch.py --회사 … --기준일 …` 로 앵커를 먼저 받으십시오. "
            "반기보고서의 손익에는 전기 연간 값이 없습니다")
    # ── S10R1-N1 — 전년 동기 누계(손익 흐름 줄). 기준일 열이 누계(반기 · 분기 · 9개월)면 반기보고서의 `frmtrm_add_amount` 가 전년 같은 기간의
    # 누계다(새로 조회하지 않는다 — 같은 응답). 잔여 기간 열을 「전년 동기 × (1 + g)」로 잡는 길(`잔여기간.py --경로 전년동기`)의 재료다.
    # 연차 보고서(기준일 = 결산일)면 그 칸이 없어 비운다. 값은 원(이 파일의 다른 줄과 같은 단위)
    # N6-b(2026-10-18) — **1분기 보고서(11013)는 누계 = 3개월이라 `frmtrm_add_amount` 가 비는 응답이 있다.** 그때만 `frmtrm_amount`(전년 1분기 3개월
    # = 전년 1분기 누계)로 떨어진다. 반기(11012) · 3분기(11014)는 frmtrm_amount 가 전년 그 분기 3개월이라 누계가 아니므로 폴백하지 않는다.
    보고서코드 = (re.search(r"_(1101[1-4])\.json$", os.path.basename(길)) or [None, None])[1]
    일분기 = 보고서코드 == "11013" or (보고서코드 is None and 기준일[5:7] == "03")
    try:
        전 = 조립([([(None, "frmtrm_amount")], (항목, "frmtrm_add_amount", "frmtrm_amount" if 일분기 else None))], 단일표시, ["전년동기"])   # 잔액 원천 없음 — 흐름 줄만 선다
        전년 = {k: v[0] for k, v in (전.get("원천") or {}).items() if isinstance(v, list) and v and v[0] is not None}
        전년.update({k: v[0] for k, v in (전.get("검산행") or {}).items() if isinstance(v, list) and v and v[0] is not None and k not in 전년})
    except Exception:                                          # noqa: BLE001
        전년 = {}
    # 8차 회차 17번: 잔액 행(13번 재무상태표 7 ~ 59 · 110 · 111)은 흐름이 아니다. 손익계산서의 귀속 줄(지배기업 · 비지배 귀속 순이익)이
    # 이름으로 56 · 57 에 걸려 흐름 값이 잔액 행에 실렸다. 전년동기 원천에서 빼고 `뺀잔액행` 에 값과 까닭을 남긴다
    뺀잔액 = {k: 전년.pop(k) for k in list(전년) if k.isdigit() and (int(k) <= 59 or int(k) in (110, 111))}
    if 전년:
        out["전년동기"] = {"설명": "기준일 누계 열의 전년 같은 기간 누계(%s — 손익 흐름 줄만 · 원)" % (
                           "1분기보고서 frmtrm_add_amount, 비면 frmtrm_amount(전년 1분기 3개월 = 누계 — N6-b)" if 일분기 else "반기 · 분기보고서 frmtrm_add_amount"),
                       "보고서코드": 보고서코드,
                       "원천": {k: 전년[k] for k in sorted(전년, key=lambda x: int(x) if x.isdigit() else 9999)}}
        if 뺀잔액:
            out["전년동기"]["뺀잔액행"] = {"행": {k: 뺀잔액[k] for k in sorted(뺀잔액, key=int)},
                                     "까닭": "재무상태표 잔액 행이라 전년 동기 흐름이 아니다. 손익계산서 귀속 줄 등이 이름으로 걸린 값이다(흐름으로 쓰지 않는다)"}
    out["원본"] = os.path.basename(길)
    out["기준일"] = 기준일
    out["기준"] = 구분
    원천덧(out, raw, 기준일, 별도)
    return 대시빼기(out)


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--기준일", "--재무기준일", dest="기준일", default=None,
                    help="재무기준일 F YYYY-MM-DD — 실적 열 · 당기 열이 서는 날(평가기준일 전에 제출된 마지막 분기말 · 옛 이름 --기준일 은 지금 뜻 그대로)")
    ap.add_argument("--평가기준일", default=None, help="평가기준일 T YYYY-MM-DD — 산출 머리에만 적는다(조립 값은 바꾸지 않는다)")
    ap.add_argument("--가정", default=None, help="가정 파일 — 날짜 인자를 비우면 기준일.py 로 F · T 를 푼다(F 가 없으면 F = T)")
    ap.add_argument("--별도", action="store_true", help="연결 대신 별도(OFS)를 쓴다")
    ap.add_argument("--입력", default=None)
    ap.add_argument("--원천폴더", default=RAW,
                    help="받아 둔 _raw 폴더(기본: 스크립트 부모의 _raw). 읽기만 한다")
    ap.add_argument("--출력", default=None,
                    help="산출 경로(기본: 원천폴더/원천_조립.json)")
    ap.add_argument("--해수", type=int, default=2,
                    help="실적 회계연도 열의 수(기본 2) — 가정 템플릿의 기간.실적연도수(기본 3)와 맞춘다. 셋째 해부터는 앵커 시계열의 사업보고서로 채운다(S10-16)")
    ap.add_argument("--단일표시", default=단일표시기본, choices=sorted(단일표시경로),
                    help="영업수익/영업비용 단일 표시 회사의 63·65 처리 경로. " +
                         " / ".join("%s: %s" % (k, v[:40]) for k, v in 단일표시경로.items()))
    a = ap.parse_args()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 기준일인자 as _기인                                  # noqa: PLC0415 — 날짜 둘(2026-10-25)
    a.기준일 = _기인.풀기(a.기준일, a.가정, _기인.재무, 인자="--기준일")
    a.평가기준일 = _기인.풀기(a.평가기준일, a.가정, _기인.평가, 인자="--평가기준일")
    if not a.기준일:
        ap.error("--기준일(재무기준일) 또는 --가정 이 있어야 합니다")

    raw = a.원천폴더
    # ── 번호↔방 대조 — 실측(HD한국조선): 하드코딩한 고유번호가 다른 회사
    # (자산 394조 HD현대 추정)를 받아 매출이 6배로 보였다. 방 폴더명이 종목코드
    # 꼴이면 기업개황의 종목코드와 대 본다.
    _방 = os.path.basename(os.path.dirname(os.path.abspath(raw)))
    _개황길 = os.path.join(raw, "dart_기업개황.json")
    if _방.isdigit() and len(_방) == 6 and os.path.exists(_개황길):
        try:
            _개황 = json.load(io.open(_개황길, encoding="utf-8"))
            _종목 = (_개황.get("stock_code") or "").strip()
            if _종목 and _종목 != _방:
                sys.exit("**다른 회사의 재무입니다** — 방 폴더는 %s 인데 받아 둔 "
                         "기업개황은 %s(%s)입니다. dart_fetch 의 --회사 고유번호가 "
                         "틀렸습니다(찾기 JSON 을 다시 보십시오)."
                         % (_방, _종목, _개황.get("corp_name")))
        except SystemExit:
            raise
        except Exception:
            pass

    if (not a.별도 and not a.입력 and not glob.glob(os.path.join(raw, "dart_재무_연결_*.json"))
            and glob.glob(os.path.join(raw, "dart_재무_별도_*.json"))):
        a.별도 = True                                        # 연결 재무제표가 없는 회사(dart_fetch 가 별도만 받았다) — 별도로 조립한다
        print("연결 재무제표 파일이 없고 별도만 있다 — 별도로 조립한다(종속회사가 없는 회사)")
    out = 폴더조립(raw, a.기준일, a.별도, a.입력, a.단일표시, a.해수)
    out["재무기준일"] = out.get("기준일") or a.기준일                  # 「기준일」 은 지금 뜻 그대로 재무기준일 F
    if a.평가기준일:
        out["평가기준일"] = a.평가기준일

    dst = a.출력 or os.path.join(raw, "원천_조립.json")
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    io.open(dst, "w", encoding="utf-8").write(
        json.dumps(out, ensure_ascii=False, indent=1))
    # 부문 매출(국내 원문 표)을 `_raw/부문매출.json` 으로도 낸다(공시채움.py ⑥ 이 읽는 꼴). sec_부문.py 가 쓴 파일은 덮지 않는다
    부문길 = os.path.join(os.path.dirname(os.path.abspath(dst)), "부문매출.json")
    if out.get("부문매출"):
        try:
            옛부문 = json.load(io.open(부문길, encoding="utf-8")) if os.path.exists(부문길) else None
        except ValueError:
            옛부문 = None
        if 옛부문 is None or ("%s" % 옛부문.get("도구", "")).startswith("dart_원천"):
            io.open(부문길, "w", encoding="utf-8").write(json.dumps(out["부문매출"], ensure_ascii=False, indent=1))

    def 쉼표(v):
        return "{:,.0f}".format(v) if v is not None else "-"

    print("원본 %s (%s)" % (out["원본"], out["기준"]))
    print()
    for 행 in sorted((int(k) for k in out["원천"]), key=int):
        셋 = out["원천"][str(행)]
        print(("%3d %-20s " + " ".join(["%18s"] * len(셋)) + "  %s")              # S10-16 — 열 수는 --해수 + 1
              % (행, 행이름.get(행, ""), *[쉼표(v) for v in 셋],
                 (out["태그"][str(행)] or ["**못 찾음**"])[0][:52]))
    print()
    print("  검산행(스캐폴드 수식칸 — 붓지 않는다)")
    for 행 in out["수식칸"]:
        print(("%3d %-20s " + " ".join(["%18s"] * len(out["검산행"][str(행)])))
              % (행, 행이름.get(행, ""), *[쉼표(v) for v in out["검산행"][str(행)]]))
    어긋 = [x for x in out["소계대조"] if x["결과"] != "일치"]
    print("  소계 대조 %d건 · 어긋남 %d건" % (len(out["소계대조"]), len(어긋)))
    for x in 어긋:
        print("     %-6s %-28s 공시 %18s 행합 %18s 차 %16s"
              % (x["열"], x["소계"], 쉼표(x["공시"]), 쉼표(x["행합"]), 쉼표(x["차"])))
    if out.get("행없는계정"):
        print("  13번 행이 안 읽어 간 재무상태표 계정(당기)")
        for x in out["행없는계정"]:
            print("     %-28s %18s  %s" % (x["계정명"][:26], 쉼표(x["금액"]), x["태그"][:50]))
    if out["기타후보"]:
        print()
        print("  「기타」 계열 — **배분은 사람이 합니다**")
        for x in out["기타후보"]:
            print("     %-24s %18s  %s"
                  % (x["계정명"][:22], "{:,.0f}".format(x["금액"]), x["태그"][:40]))
    if out.get("앵커"):
        앵 = out["앵커"]
        print()
        print("  앵커 네 줄 — 부호 전환 %d회 %s" % (앵["부호전환횟수"], 앵["부호전환"]))
        for r in 앵["시계열"]:
            print("     %d  매출 %18s  원가 %16s  판관 %18s  영업 %18s  %s"
                  % (r["사업연도"], 쉼표(r["매출"]), 쉼표(r["매출원가"]), 쉼표(r["판관비"]),
                     쉼표(r["영업이익"]), r["비용표시"]))
    if out["주의"]:
        print()
        for s in out["주의"]:
            print("  ※ %s" % s)
    if out.get("경고"):
        print()
        print("  !! 경고 %d건: 13번에 실리지 않은 줄이 있다(이자부부채 · 매입채무 성격의 큰 줄, 또는 구획 자동 배치 뒤 소계 어긋남)" % len(out["경고"]))
        for s in out["경고"]:
            print("  !! %s" % s)
    if out["빈필수"]:
        print()
        print("  ★ **꼭 있어야 하는데 빈 행** — %s"
              % " · ".join("%d %s" % (r, 행이름.get(r, "?")) for r in out["빈필수"]))
        print("     계정명을 가정하지 말고 원본 JSON 의 계정 목록을 훑으십시오. "
              "**비슷한 값으로 메우지 않습니다.**")
    if out.get("물음"):
        print()
        print("  물음 %d건(사람이 정한다. 넘긴몫.py 가 센다)" % len(out["물음"]))
        for q in out["물음"]:
            print("     %s %s %s: %s" % (q["번호"], q.get("이름", ""), 쉼표(q.get("금액")), q["물음"][:70]))
    if out.get("주식"):
        print("  주식(기준일 원문): 보통주 발행 %s · 자기 %s · 우선주 발행 %s" % (쉼표(out["주식"].get("보통주발행")), 쉼표(out["주식"].get("보통주자기")),
                                                                  쉼표(out["주식"].get("우선주발행"))))
    if out.get("부문매출"):
        print("  부문 매출(원문 표): %s" % " · ".join("%s %s" % (m["멤버"], 쉼표((out["부문매출"]["값표"]["매출"][m["멤버"]].get("당기") or {}).get("값")))
                                                for m in out["부문매출"]["멤버"]))
    print()
    print("저장: %s" % dst)
    if out.get("경고"):
        sys.exit(1)                                           # 종료코드 1(발견). 틀린 원천을 rc 0 으로 넘기지 않는다(결함 17)


if __name__ == "__main__":
    main()
