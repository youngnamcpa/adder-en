# -*- coding: utf-8 -*-
"""국내 종목 **원천(13번) 조립** — 이미 받아 둔 `_raw/dart_재무_*.json` 만 읽는다.

**왜 만들었나.** `sec_원천.py`(미국)의 짝이다. 국내도 회차마다 계정 매핑을 손으로
다시 짰다. 대부분은 IFRS 표준 태그(`account_id`)로 기계적으로 잡히는데, 그 기계적인
부분까지 매번 손으로 하느라 **판단이 정말 필요한 자리에 쓸 시간이 줄었다.**

**이 도구가 하는 일과 안 하는 일**
  한다   IFRS 표준 태그로 잡히는 행을 잡는다. 잡은 근거(태그·계정명)를 함께 낸다
         **태그와 계정명이 어긋나면 알린다** — 태그와 계정명이 반대 뜻을 가리키는 공시가 있다.
         태그만 믿으면 자산을 부채로 읽는다
         **꼭 있어야 하는데 빈 행**을 이름 대어 낸다
         **소계를 공시 소계와 맞대어 빠진 금액을 낸다**(아래)
         **영업수익/영업비용 단일 표시 회사를 알아채 63·65 를 스위치대로 붓는다**(같은 날)
         **앵커 네 줄(매출·매출원가·판관비·영업이익)을 같은 규칙으로 낸다**(같은 날)
  안 한다 **「기타」 계열을 배분하지 않는다.** 기타유동부채·기타금융부채는 주석을
         열어야 무엇이 들었는지 안다(리스인지 예수금인지 미지급금인지). 그것은
         **운전자본으로 갈지 이자부부채로 갈지를 가르는 판단**이라 사람의 몫이다.
         후보만 금액과 함께 내고 배분하지 않는다. **지어내지 않는다.**

## 수리 (국내 공시 회사 넷의 갈래 보정본과 맞댐)
- **연간 열은 뒤 해 사업보고서의 전기 비교값을 먼저 쓴다.** 옛 사업보고서(FY2022 전후)는 `dart_Other…` · 표준계정코드 없음 ·
  이름과 어긋난 태그로 행이 대량으로 비었다. 재무제표 단위로 고르고, 뒤 해 비교값이 줄을 더 묶었으면 원 보고서를 둔다(`열출처`)
- **음수로 표시한 영업비용**은 「매출 + 영업비용 = 영업이익」 이 닫힐 때만 크기로 읽는다(닫히지 않는데 크기로 읽으면 영업이익이 부푼다)
- **공시 줄 하나는 행 하나에만 싣는다**(사채 이중 계상). 이름으로 잡을 때는 공시 구획(유동 · 비유동)을 본다
- **합산 행은 무태그 줄을 이름으로 더한다**(유동성장기차입금). 차입금 총계 태그가 있어도 따로 표시된 유동성사채 · 지정 FVPL 은 더한다
- **구획 자동 배치**, 매핑 표에 없는 줄(파생 · 확정계약 · 무태그 FVPL 따위)을 구획 안 기타 계열 행에 넣는다(`dart_원천문턱.json`)
- **70 기타영업외손익**, 영업외 총액 태그면 67 · 68 · 69 몫을 빼고, 비었으면 기타수익 − 기타비용 짝, 그래도 안 닫히면 나머지(항등식 값)
- **경고 · 종료코드 4**, 안 읽은 이자부 · 매입채무 · 신종자본증권 줄, 이중 계상 의심, 자동 배치 뒤 소계 어긋남
- 태그 더함: 비유동 계약부채(53), `ifrs-full_SellingGeneralAndAdministrativeExpense`(65), 지정 FVPL 유동 dart_ 태그(38) 따위

## 수리 (A2a 가 손으로 메우던 자리)
- **dart_ 확장 태그가 표에 없어 행이 통째로 비었다.** 비유동 FVPL `dart_NonCurrentFairValueFinancialAsset`
  (자산의 큰 몫일 수 있다)·유동 FVPL `dart_CurrentFinancialAssetDesignationAsAtFairValueThroughProfitOrLoss`·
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

# 한 열에 태그 둘이 같이 걸리면 행 목록의 태그 차례로 고르는 행. 17: 순수 유형자산이 사용권자산 포함 태그보다 먼저.
_태그차례행 = {17}

# ── 13번 행 → (합산이냐, IFRS 태그 후보, 계정명 후보) ──────────────────
# 태그를 먼저 보고 없으면 계정명으로 간다. **둘 다 보는 이유는 아래 «어긋남» 때문이다.**
# **재무상태표에는 같은 계정명이 유동·비유동에 두 번 나온다**(「충당부채」「기타채무」
# 「당기손익-공정가치측정금융자산」). 그런 행은 **이름 후보를 비워 태그로만** 잡는다.
표 = {
    7:  (False, ("ifrs-full_CashAndCashEquivalents",), ("현금및현금성자산",)),
    # 실제 태그는 ifrs-full_ 이다. 옛 표의 dart_ 이름은 이름 매칭으로 우연히 맞았다.
    8:  (False, ("ifrs-full_ShorttermDepositsNotClassifiedAsCashEquivalents",
                 "dart_ShortTermDepositsNotClassifiedAsCashEquivalents"),
                ("단기금융상품", "단기예치금")),
    9:  (False, (), ("단기투자자산",)),
    # 옛 사업보고서(FY2022 전후)의 매출채권 dart_ 태그. 매출채권이 이 태그면 10 이 못 잡고
    # 같은 표의 「기타수취채권」(TradeAndOther 태그)을 10 이 집었다. 매출채권이 구획 자동 배치로 14(기타수취채권)에 갔다
    10: (False, ("ifrs-full_TradeAndOtherCurrentReceivables",
                 "ifrs-full_CurrentTradeReceivables", "dart_ShortTermTradeReceivable"),
                ("매출채권", "매출채권및기타채권")),
    11: (False, ("ifrs-full_Inventories",), ("재고자산",)),
    12: (False, ("ifrs-full_CurrentTaxAssets", "ifrs-full_CurrentTaxAssetsCurrent"), ("당기법인세자산",)),   # Current 꼬리 태그(분기)
    # 유동 FVPL 은 스캐폴드 라벨상 13행(비영업자산)이다 — 기타유동금융자산과 합산한다.
    13: (True,  ("ifrs-full_OtherCurrentFinancialAssets",
                 "ifrs-full_CurrentFinancialAssetsAtFairValueThroughProfitOrLoss",
                 "dart_CurrentFinancialAssetDesignationAsAtFairValueThroughProfitOrLoss",
                 # 1.1.8 — 국내 유니버스 40곳 전수에서 행 없는 계정으로 남던 유동 금융자산 태그(의무 FVPL · 유동 FVOCI · 단기대여금)
                 "ifrs-full_CurrentFinancialAssetsAtFairValueThroughProfitOrLossMandatorilyMeasuredAtFairValue",
                 "ifrs-full_CurrentFinancialAssetsMeasuredAtFairValueThroughOtherComprehensiveIncome",
                 "dart_ShortTermLoansNet",
                 # 상각후원가 유동 금융자산 · 유동 FVOCI 의 다른 태그 이름
                 "ifrs-full_CurrentFinancialAssetsAtAmortisedCost",
                 "ifrs-full_CurrentFinancialAssetsAtFairValueThroughOtherComprehensiveIncome"),
                ("기타 유동 금융자산", "기타유동금융자산")),
    # 1.1.8 — 14 기타수취채권(유동 · 운전자본 — 기타 NWC). 미수금 · 기타채권. 이름은 「매출채권및기타채권」 과 겹쳐 태그로만
    # `dart_CurrentNontradeReceivables`(기타수취채권 유동). 매핑에 없어 구획 자동 배치로만 실렸고, 그 앞에 뒤 원천(분기 전기말)의
    # 같은 줄(ifrs-full_OtherCurrentReceivables)이 같은 칸을 메워 두 번 실렸다(유동자산 넘침)
    14: (True,  ("ifrs-full_OtherCurrentReceivables", "dart_ShortTermOtherReceivablesNet", "dart_CurrentNontradeReceivables"), ()),
    # 계약자산(미청구공사)을 합산한다 — 43행 계약부채의 반대편.
    # 옛 사업보고서(FY2022 전후)는 기타유동자산을 `dart_OtherCurrentAssets` 로 냈다(빈칸이 되던 자리)
    15: (True,  ("ifrs-full_OtherCurrentAssets", "dart_OtherCurrentAssets", "ifrs-full_ContractAssets",
                 "ifrs-full_CurrentContractAssets",
                 "ifrs-full_CurrentPrepaidExpenses", "ifrs-full_CurrentPrepayments"),       # 1.1.8 — 선급비용 · 선급금(운전자본)
                ("기타 유동 자산", "계약자산", "유동계약자산")),
    16: (False, ("ifrs-full_CurrentAssets",), ("유동자산",)),
    # 사용권자산을 함께 담은 유형자산 표준 태그(「사용권자산을 포함하는 유형자산」). 이 태그 금액이
    # 매핑에 없어 구획 자동 배치로 31(기타비유동자산)에 갔다. 이 태그로 잡으면 19(사용권자산)는 비고 17 에 사용권이 섞인다(주의로 알린다)
    17: (False, ("ifrs-full_PropertyPlantAndEquipment", "ifrs-full_PropertyPlantAndEquipmentIncludingRightofuseAssets"),
                ("유형자산", "사용권자산을 포함하는 유형자산", "사용권자산을포함하는유형자산")),
    18: (False, ("ifrs-full_IntangibleAssetsAndGoodwill",
                 "ifrs-full_IntangibleAssetsOtherThanGoodwill"), ("무형자산",)),
    19: (False, ("ifrs-full_RightofuseAssets",), ("사용권자산",)),
    # **둘을 나눈 태그만 두면 합친 표준 태그를 못 잡는다** — 예:
    # `ifrs-full_InvestmentAccountedForUsingEquityMethod` 한 줄로 낸 회사에서
    # 관계 · 공동기업 투자가 통째로 빠진다. 합친 태그를 먼저 둔다.
    20: (True,  ("ifrs-full_InvestmentAccountedForUsingEquityMethod",
                 "ifrs-full_InvestmentsInSubsidiariesJointVenturesAndAssociates",
                 "ifrs-full_InvestmentsInAssociatesAccountedForUsingEquityMethod",
                 "ifrs-full_InvestmentsInAssociates",                     # 짧은 표준 태그
                 "ifrs-full_InvestmentsInJointVenturesAccountedForUsingEquityMethod"),
                ("관계기업및공동기업투자", "관계기업투자", "공동기업투자",
                 "관계기업및공동기업에대한투자")),
    21: (False, ("ifrs-full_InvestmentProperty",), ("투자부동산",)),
    22: (False, ("dart_LongTermDepositsNotClassifiedAsCashEquivalents",
                 "ifrs-full_LongtermDepositsNotClassifiedAsCashEquivalents",
                 "ifrs-full_LongtermDeposits"), ("장기금융상품",)),   # 짧은 표준 태그(분기 「금융기관예치금」)
    24: (False, ("ifrs-full_Goodwill",), ("영업권",)),
    # 1.1.8 — 25 종업원급여자산(비영업 — 11번 14). 국내 40곳 가운데 18곳이 행 없는 계정으로 남겼다
    25: (False, ("ifrs-full_NoncurrentRecognisedAssetsDefinedBenefitPlan",), ("순확정급여자산", "확정급여자산")),
    26: (False, ("ifrs-full_DeferredTaxAssets", "ifrs-full_NetDeferredTaxAssets"), ("이연법인세자산",)),   # Net 태그(분기 · 반기)
    # 1.1.8 — FVOCI 는 채무상품 · 지분상품을 따로 잡는 회사가 있어 더한다(태그 셋)
    27: (True,  ("ifrs-full_NoncurrentFinancialAssetsMeasuredAtFairValueThrough"
                 "OtherComprehensiveIncome",
                 "ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughOtherComprehensiveIncome",
                 "ifrs-full_NoncurrentInvestmentsInEquityInstrumentsDesignatedAtFairValueThroughOtherComprehensiveIncome"),
                ("장기투자자산",)),
    28: (True,  ("ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughProfitOrLoss",
                 "dart_NonCurrentFairValueFinancialAsset",
                 "ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughProfitOrLossMandatorilyMeasuredAtFairValue",
                 "ifrs-full_NoncurrentFinancialAssetsAtFairValueThroughProfitOrLossDesignatedUponInitialRecognition"),
                ()),
    # 1.1.8 — 29 기타금융자산(비유동 · 비영업 — 11번 15). 국내 40곳 가운데 28곳이 행 없는 계정으로 남겼다 · 장기대여금
    29: (True,  ("ifrs-full_OtherNoncurrentFinancialAssets", "dart_LongTermLoansNet",
                 "ifrs-full_NoncurrentFinancialAssetsAtAmortisedCost"), ()),   # 상각후원가 비유동 금융자산
    30: (True,  ("ifrs-full_NoncurrentReceivables",
                 "ifrs-full_OtherNoncurrentReceivables", "ifrs-full_NoncurrentTradeReceivables",   # 1.1.8, 기타 · 장기매출채권
                 "dart_LongTermTradeAndOtherNonCurrentReceivablesGross",   # 옛 사업보고서 「매출채권및기타채권」(비유동)
                 "dart_NoncurrentNontradeReceivables",
                 "dart_LongTermTradeReceivablesGross"), ()),   # 장기매출채권 dart_ 태그   # 기타수취채권(비유동) dart_ 태그. 14 와 같은 이중 실림
    31: (False, ("ifrs-full_OtherNoncurrentAssets", "dart_OtherNonCurrentAssets"), ("기타 비유동 자산",)),   # dart_ 는 옛 사업보고서 태그
    32: (False, ("ifrs-full_NoncurrentAssets",), ("비유동자산",)),
    33: (False, ("ifrs-full_Assets",), ("자산총계",)),
    34: (False, ("ifrs-full_TradeAndOtherCurrentPayables",
                 "ifrs-full_TradeAndOtherCurrentPayablesToTradeSuppliers",
                 "dart_ShortTermTradePayables"),
                ("매입채무", "매입채무및기타채무")),
    35: (False, ("ifrs-full_OtherCurrentFinancialLiabilities",),
                ("기타 유동 금융부채",)),
    37: (False, ("ifrs-full_ShorttermBorrowings", "dart_ShortTermBorrowings"), ("단기차입금",)),   # dart_ 태그
    # 유동성장기차입금 + 유동성사채를 합산한다. 둘을 합친 표준 태그가
    # 있으면 그것만 쓴다(`_총계우선`) — 셋을 다 더하면 이중계상이다.
    # 유동성사채의 표준 태그(`…CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued`)도 합산한다 —
    # 이 태그가 표에 없으면 유동성사채가 38 에서 빠지고 행 없는 계정으로만 남는다.
    # 유동성 전환사채 · 유동 지정 FVPL(유동 RCPS · CB)도 이자부부채다 — 유동 구획의 D 줄인 여기에 합산한다(비유동은 110)
    38: (True,  ("ifrs-full_CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
                 "ifrs-full_CurrentPortionOfLongtermBorrowings", "dart_CurrentPortionOfBonds",
                 "ifrs-full_CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued",
                 "ifrs-full_CurrentFinancialLiabilitiesAtFairValueThroughProfitOrLossDesignatedUponInitialRecognition",
                 # 지정 FVPL 유동(RCPS)의 dart_ 태그. 이 태그 줄이 어느 행에도 안 실리던 자리
                 "dart_CurrentFinancialLiabilitiesDesignationAsAtFairValueThroughProfitOrLoss",
                 # 금융기관 차입금(사채 제외)의 유동분 표준 태그
                 "ifrs-full_CurrentLoansReceivedAndCurrentPortionOfNoncurrentLoansReceived"),
                ("유동성장기부채", "유동성장기차입금", "유동성사채", "유동성전환사채", "유동성신주인수권부사채", "유동성교환사채")),
    # 1.1.8 — 36 미지급금(운전자본 — 기타 NWC). 이름은 「매입채무및기타채무」 와 겹쳐 태그로만
    36: (True,  ("ifrs-full_OtherCurrentPayables", "dart_ShortTermOtherPayables"), ()),
    # 옛 금융리스 dart_ 태그(공시 태그 철자 그대로 「Curent」)
    39: (False, ("ifrs-full_CurrentLeaseLiabilities", "dart_CurentPortionOfFinanceLeaseLiabilities",
                 "dart_CurrentPortionOfFinanceLeaseLiabilities"), ("유동성리스부채",)),
    40: (True,  ("ifrs-full_CurrentProvisions", "ifrs-full_OtherShorttermProvisions"), ()),   # 1.1.8 — 기타 단기충당부채(16곳)
    # 같은 계정 「미지급법인세」가 해마다 다른 태그로 온다(FY2024·25 dart_… · 2026 반기 ifrs-full_…).
    41: (False, ("ifrs-full_CurrentTaxLiabilities", "dart_PaymentsOfIncomeTaxesPayable", "ifrs-full_CurrentTaxLiabilitiesCurrent"),
                ("당기법인세부채", "미지급법인세")),
    # 계약부채(수주업 선수금)를 합산한다 — 수주 회사는 계약부채가 연매출의 절반에 이르기도 해
    # 어느 행에도 안 실리면 순 WC 가 통째로 어긋난다. 계약자산은 위 15행에 합산한다.
    43: (True,  ("ifrs-full_OtherCurrentLiabilities", "dart_OtherCurrentLiabilities", "ifrs-full_ContractLiabilities",
                 "ifrs-full_CurrentContractLiabilities",
                 "ifrs-full_CurrentAdvances", "dart_ShortTermDueToCustomersForContractWork"),   # 1.1.8 — 선수금 · 초과청구공사
                ("기타 유동 부채", "계약부채", "유동계약부채")),
    44: (False, ("ifrs-full_CurrentLiabilities",), ("유동부채",)),
    45: (False, ("dart_LongTermBondsIssued", "ifrs-full_NoncurrentPortionOfNoncurrentBondsIssued",
                 "ifrs-full_BondsIssued", "dart_BondsIssued"), ("사채",)),
    # 금융기관 차입금(사채 제외)의 비유동분 표준 태그와 dart_ 총액 태그(옛 사업보고서 「장기차입금」)
    46: (False, ("ifrs-full_LongtermBorrowings", "ifrs-full_NoncurrentPortionOfNoncurrentLoansReceived",
                 "dart_LongTermBorrowingsGross"), ("장기차입금",)),
    47: (False, ("ifrs-full_NoncurrentLeaseLiabilities", "dart_NonCurrentFinanceLeaseLiabilities"), ("리스부채",)),   # 옛 금융리스 태그
    48: (False, ("dart_PostemploymentBenefitObligations", "ifrs-full_NoncurrentRecognisedLiabilitiesDefinedBenefitPlan",
                 "ifrs-full_RecognisedLiabilitiesDefinedBenefitPlan"), ("순확정급여부채",)),
    49: (False, ("ifrs-full_DeferredTaxLiabilities", "ifrs-full_NetDeferredTaxLiabilities"), ("이연법인세부채",)),   # Net 태그
    # 계정명 「기타채무」가 유동(34)과 같다 — 태그로만 잡는다.
    50: (True,  ("dart_LongTermTradeAndOtherNonCurrentPayables",
                 "dart_NoncurrentNontradePayables", "ifrs-full_NoncurrentPayables"), ("기타비유동채무",)),   # 1.1.8
    51: (False, ("ifrs-full_OtherNoncurrentPayables", "dart_LongTermOtherPayablesGross"), ()),   # 1.1.8 — 장기미지급금 · dart_ 태그
    52: (False, ("ifrs-full_OtherNoncurrentFinancialLiabilities",
                 "ifrs-full_NoncurrentFinancialLiabilitiesAtFairValueThroughProfitOrLoss"),
                ("기타비유동금융부채", "장기기타금융부채")),
    # 전환형 · 상환형 금융부채(13번 110 — 이자부부채). CB · BW · EB · 부채로 분류된 상환(전환)우선주와 **최초 인식 때 당기손익-공정가치로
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
    # 비유동 계약부채(네 열 빈칸이던 자리)와 옛 사업보고서의 dart_ 기타비유동부채
    53: (True,  ("ifrs-full_OtherNoncurrentLiabilities", "dart_OtherNonCurrentLiabilities", "ifrs-full_NoncurrentProvisions",
                 "ifrs-full_OtherLongtermProvisions", "ifrs-full_NoncurrentAdvances", "ifrs-full_NoncurrentProvisionsForEmployeeBenefits",
                 "ifrs-full_NoncurrentContractLiabilities"), ("기타 비유동 부채", "비유동계약부채")),
    54: (False, ("ifrs-full_NoncurrentLiabilities",), ("비유동부채",)),
    55: (False, ("ifrs-full_Liabilities",), ("부채총계",)),
    # **56 은 자본총계가 아니라 지배기업소유주지분이다** — 스캐폴드가 58=56+57 로
    # 자본총계를 만든다. 여기에 `ifrs-full_Equity`(자본총계)를 넣으면 **비지배지분이
    # 두 번 더해진다.**
    56: (False, ("ifrs-full_EquityAttributableToOwnersOfParent",),
                ("지배기업의 소유주에게 귀속되는 자본", "지배기업소유주지분",
                 "지배기업의 소유주지분", "지배주주지분")),
    57: (False, ("ifrs-full_NoncontrollingInterests",), ("비지배지분",)),
    58: (False, ("ifrs-full_Equity",), ("자본총계",)),
    59: (False, ("ifrs-full_EquityAndLiabilities",), ("부채와자본총계", "자본과부채총계",
                                                     "부채와 자본총계", "자본과 부채총계")),
    62: (False, ("ifrs-full_Revenue",), ("매출액", "수익(매출액)", "영업수익", "매출")),
    63: (False, ("ifrs-full_CostOfSales",), ("매출원가",)),
    # `ifrs-full_SellingGeneralAndAdministrativeExpense`, 「판매 및 일반관리비」 가 이 태그로 와 65 가 비었다
    65: (False, ("dart_TotalSellingGeneralAdministrativeExpenses", "ifrs-full_SellingGeneralAndAdministrativeExpense"),
                ("판매비와관리비",)),
    66: (False, ("dart_OperatingIncomeLoss", "ifrs-full_ProfitLossFromOperatingActivities"),
                ("영업이익", "영업이익(손실)", "영업손실", "영업손익")),
    67: (False, ("ifrs-full_FinanceIncome",), ("금융수익",)),
    68: (False, ("ifrs-full_FinanceCosts",), ("금융비용",)),
    69: (False, ("dart_ProfitsOfAssociatesAndJointVenturesAccountedForUsingEquityMethod",
                 "ifrs-full_ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsing"
                 "EquityMethod",
                 "ifrs-full_ShareOfProfitLossOfAssociatesAccountedForUsingEquityMethod",
                 "ifrs-full_ShareOfProfitLossOfJointVenturesAccountedForUsingEquityMethod"),
                ("지분법손익", "지분법이익", "지분법손익(손실)", "지분법이익(손실)", "관계기업투자손익", "관계기업투자손익(손실)", "지분법투자손익")),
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
# 총계 태그는 차입금(단기 · 유동성장기차입금)의 총계다. 사채 · 지정 FVPL 처럼 따로 표시된 다른 성격 줄은 총계에 들지 않는다, 함께 더한다.
# 예: 「차입금」 총계와 따로 표시된 유동 「사채」 가운데 사채가 38 에서 빠진다
_총계곁 = {38: ("dart_CurrentPortionOfBonds",
              "ifrs-full_CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued",
              "ifrs-full_CurrentFinancialLiabilitiesAtFairValueThroughProfitOrLossDesignatedUponInitialRecognition",
              "dart_CurrentFinancialLiabilitiesDesignationAsAtFairValueThroughProfitOrLoss")}

# **행에 보태는 흔한 확장 태그** — 그 행의 주 태그와 따로 공시되는 같은 성격의 줄.
# 예: `dart_CurrentNontradePayables`(기타지급채무)가 어느 행에도 안 실리면
# 「행 없는 계정」으로만 남는다. 35(기타지급채무 유동)는 운전자본 자리라 미지급금 성격 줄을 여기에 더한다.
# 35 → 37 이동 판정(차입 성격 계정명)은 주 태그 줄로만 한다 — 보탬 줄은 이름이 「미지급금 · 기타지급채무」다.
# `ifrs-full_TradeAndOtherCurrentPayables` 도 보탠다. 예: 매입채무는 dart_ShortTermTradePayables 로 34 가 잡았고
# 「기타지급채무」 가 이 태그로 따로 표시돼 어느 행에도 안 실렸다(유동부채 소계 어긋남 · 경고). 다른 행이 이미 읽은 줄은 보태지 않으므로
# 이 태그가 34 의 주 줄인 회사(매입채무및기타채무 한 줄)는 그대로다
_보탬 = {35: ("dart_CurrentNontradePayables", "ifrs-full_TradeAndOtherCurrentPayables")}

# **스캐폴드에서 수식인 행** — 값을 붓지 않는다. `검산행` 으로만 내고 행 합과 맞댄다.
# (33·55·66 은 종전대로 `원천` 에 남긴다 — 대조·검사 도구가 그 키를 읽는다.)
수식칸 = (16, 32, 44, 54, 58, 59, 73)

# 소계 = 구성 행 합 (스캐폴드 수식과 같은 범위)
소계구성 = {16: range(7, 16), 32: range(17, 32), 44: range(34, 44), 54: list(range(45, 54)) + [110, 111]}   # 110 · 111 — 비유동 구획

# 13번 원천 시트의 줄 이름 — 스캐폴드의 라벨(H-0nn)과 같은 말이다. 레터의 계정 표(`레터본문.계정분류`)가 이 사전으로 계정을 부르므로
# 이름이 빠진 줄은 표에서 조용히 빠진다. 줄을 더하면 이름도 더한다.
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
    74: "지배기업소유주 귀속 순이익",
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
# 「영업수익 − 영업비용 = 영업이익」 한 줄로 낸다.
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
    # ── 영업비용을 음수로 표시한 해 ──────────────────────────────
    # 예: 「영업비용」 이 음수로 오면 65 에 음수가 실리고 66(수식) 이 공시보다 크게 부푼다.
    # 「매출 + 영업비용 = 영업이익」 이 닫힐 때만 크기로 읽는다. 안 닫히면 값을 그대로 두고 항등식 대조가 알린다
    if 총액 is not None and 총액 < 0:
        매, 영 = None, None
        for it in 항목들 or []:
            if (it.get("sj_div") or "").strip() not in ("IS", "CIS"):
                continue
            tid = (it.get("account_id") or "").strip()
            nm = (it.get("account_nm") or "").strip()
            v = _금액(it, 칸)
            if v is None and 폴백칸:
                v = _금액(it, 폴백칸)
            if v is None:
                continue
            if 매 is None and (tid == "ifrs-full_Revenue" or nm in 표[62][2]):
                매 = v
            if 영 is None and (tid in 표[66][1] or nm in 표[66][2]):
                영 = v
        if 매 is not None and 영 is not None and abs(매 + 총액 - 영) < 1:
            총액 = -총액
            근거 = "%s · 음수 표시를 크기로 읽음(매출 + 영업비용 = 영업이익)" % 근거
    return (총액 is not None and not 원가), 총액, 근거


# ── 구획 · 안 읽은 줄 · 경고 ─────────────────────────────
# 재무상태표 줄은 공시 순서(`ord`)로 구획(유동자산 · 비유동자산 · 유동부채 · 비유동부채)에 든다. 표준계정코드가 없는 줄(`-표준계정코드 미사용-`)은
# 같은 이름이 두 구획에 나와(「당기손익-공정가치 측정 금융자산」 유동 · 비유동) 이름 · 태그로는 행을 못 정한다. 구획으로 가른다.
_구획태그 = {"ifrs-full_CurrentAssets": 16, "ifrs-full_NoncurrentAssets": 32,
           "ifrs-full_CurrentLiabilities": 44, "ifrs-full_NoncurrentLiabilities": 54}
_구획이름 = {"유동자산": 16, "비유동자산": 32, "유동부채": 44, "비유동부채": 54}
_구획끝태그 = ("ifrs-full_Assets", "ifrs-full_Liabilities", "ifrs-full_Equity", "ifrs-full_EquityAndLiabilities",
          "ifrs-full_EquityAttributableToOwnersOfParent")
_자본구성 = ("IssuedCapital", "CapitalSurplus", "SharePremium", "RetainedEarnings",
         "ElementsOfOtherStockholdersEquity", "OtherComprehensiveIncomeLossAccumulated",
         "TreasuryShares", "OtherReserves", "OtherEquityInterest",
         "AccumulatedOtherComprehensiveIncome", "AdditionalPaidinCapital",                   # 1.1.8, 자본 구성 줄이 행 없는 계정으로 섞이던 자리
         "AmountRecognisedInOtherComprehensiveIncomeAndAccumulatedInEquity",
         "CapitalAdjustments")
_문턱길 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_원천문턱.json")


def _문턱():
    try:
        return json.load(io.open(_문턱길, encoding="utf-8"))
    except Exception:                                          # noqa: BLE001
        return {}


def _옛접두고침(항목들):
    """옛 IFRS 분류체계 접두 `ifrs_`(2018 전 사업보고서)를 `ifrs-full_` 로 읽는다. 옛 해 공시에서
    `ifrs_PropertyPlantAndEquipment` · `ifrs_Inventories` 가 매핑에 안 걸려 이름으로만 잡혔다. 원래 태그는 `account_id_원문` 에 둔다(메모리 안에서만)."""
    for it in 항목들:
        t = (it.get("account_id") or "").strip()
        if t.startswith("ifrs_"):
            it.setdefault("account_id_원문", t)
            it["account_id"] = "ifrs-full_" + t[len("ifrs_"):]
    return 항목들


def _행구획(행):
    """13번 잔액 행이 드는 구획(16 · 32 · 44 · 54). 구획 밖(총계 · 자본 · 손익)이면 None."""
    if 7 <= 행 <= 15:
        return 16
    if 17 <= 행 <= 31:
        return 32
    if 34 <= 행 <= 43:
        return 44
    if 45 <= 행 <= 53 or 행 in (110, 111):
        return 54
    return None


def _안읽은줄(원천쌍, 쓴항목, 자본구성, 다=False):
    """한 열의 한 잔액 원천에서 어느 행도 안 읽어 간 BS 줄. [{구획, 계정명, 태그, 금액, id}].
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
        if 다:                                   # 구획만 본다(금액 · 읽음과 무관하게 모든 줄)
            낸.append({"구획": 구획, "id": id(it)})
            continue
        if id(it) in 쓴항목 or any(w in tid for w in 자본구성):
            continue
        v = _금액(it, 칸)
        if v:
            낸.append({"구획": 구획, "계정명": nm, "태그": "" if tid.startswith("-") else tid, "금액": v, "id": id(it)})
    return 낸


def _경고설정():
    """`dart_원천문턱.json` 의 (문턱, 낱말). 파일이 없으면 문턱 0(크기와 무관하게 다 경고)으로 둔다."""
    기본낱말 = {"태그": ["Loan", "Borrowing", "Bond", "Debenture", "Lease", "TradePayable", "TradeSuppliers", "TradeAndOther"],
             "태그제외": ["Receivable", "Asset"], "이름": ["차입", "사채", "리스", "매입채무", "신종자본"], "이름제외": ["채권", "자산"]}
    d = _문턱()
    try:
        return float(d["빠진이자부경고"]["값"]), (d.get("빠진이자부낱말") or 기본낱말)
    except Exception:                                          # noqa: BLE001
        return 0.0, 기본낱말


def _구획자동설정():
    """`dart_원천문턱.json` 「구획자동배치」 의 {구획 글: {기본행, 규칙}}. 파일이나 묶음이 없으면 {} (자동 배치를 안 한다)."""
    return dict((_문턱().get("구획자동배치") or {}).get("구획") or {})


def _이자부낱말(y, 낱말):
    tid, nm = y["태그"], y["계정명"]
    태그걸림 = any(w in tid for w in 낱말.get("태그", [])) and not any(w in tid for w in 낱말.get("태그제외", []))
    이름걸림 = any(w in nm for w in 낱말.get("이름", [])) and not any(w in nm for w in 낱말.get("이름제외", []))
    return 태그걸림 or 이름걸림


#
# ── 뒤 해 보고서의 전기 비교값 ─────────────────────────────────────
# 회사가 표시를 바꾸면(예: 따로 표시하던 물류원가를 판관비에 합침) 원 보고서의 값과 뒤 해 보고서의 전기 비교값이 갈린다. 뒤 해 비교값이
# 재분류를 반영한 값이고, 뒤 해 · 기준일 열과 같은 표시다. 연간 열 y 는 y+1 사업보고서의 `frmtrm_amount` 를 먼저 쓴다.
# 줄마다 섞으면 재분류된 줄이 두 번 실리므로 재무제표 단위(재무상태표 · 손익 · 현금흐름)로 고른다. 뒤 해 보고서에 그 재무제표의 비교값이
# 하나도 없으면 원 보고서를 쓴다. 반기 · 분기 보고서의 전기말 비교값은 요약 표시라 줄이 빠질 수 있어 여기서 쓰지 않는다(45행 사채가 비던 결함).
_비교묶음 = (("재무상태표", ("BS",)), ("손익", ("IS", "CIS")), ("현금흐름", ("CF",)))


def _보고서표지(항목들, 해):
    접수 = next(((it.get("rcept_no") or "").strip() for it in 항목들 or [] if (it.get("rcept_no") or "").strip()), "")
    return "사업%d%s" % (해, " %s" % 접수 if 접수 else "")


def _반올림배수():
    """`dart_원천문턱.json` 재분류반올림배수. 파일이 없거나 칸이 없으면 5."""
    try:
        return float(_문턱()["재분류반올림배수"]["값"])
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
    """원 보고서 줄과 뒤 해 비교값 줄 가운데 금액이 같고(허용폭 안) 이름이 다른 짝 [(원 이름, 뒤 이름, 금액)].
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
                짝, 폭 = _이름바뀜(원줄, 뒤줄)                    # 견줌용(값을 바꾸는 판에는 쓰지 않는다)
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


def _잘게(연간, y, 묶):
    """원 보고서(y 당기)와 뒤 해 보고서(y+1 전기 비교값)의 그 재무제표에서 금액이 있는 줄 수 (원, 뒤).
    재무상태표는 자산 · 부채 구획 안의 줄만 센다(자본 구성 · 중복 표시 줄이 끼지 않게). 주당이익 줄은 뺀다"""
    sjs = dict(_비교묶음)[묶]

    def 수(줄들, 칸):
        if 묶 == "재무상태표":
            return len(_안읽은줄((줄들, 칸), set(), _자본구성)) - sum(1 for y in _안읽은줄((줄들, 칸), set(), _자본구성) if y["구획"] is None)
        return sum(1 for it in 줄들 if (it.get("sj_div") or "").strip() in sjs and _금액(it, 칸)
                   and "PerShare" not in (it.get("account_id") or "") and "주당" not in (it.get("account_nm") or ""))
    원 = [it for it in 연간.get(y) or [] if (it.get("sj_div") or "").strip() in sjs]
    뒤 = [it for it in 연간.get(y + 1) or [] if (it.get("sj_div") or "").strip() in sjs]
    return 수(원, "thstrm_amount"), 수(뒤, "frmtrm_amount")


_총계행 = {"재무상태표": ("16", "32", "44", "54", "33", "55", "58"), "손익": ("62", "66_공시", "66", "71", "73"), "현금흐름": ("79", "82", "83")}


def _총계다름(원o, 뒤o, i, 묶, 폭):
    """두 조립의 i 열에서 그 재무제표 총계 · 소계 줄이 허용폭 밖으로 다른 것 [글]. 66 은 공시값(66_공시)이 있으면 그것을 본다."""
    낸 = []
    for k in _총계행[묶]:
        if k == "66" and any(((o.get("검산행") or {}).get("66_공시") or [None] * (i + 1))[i] is not None for o in (원o, 뒤o)):
            continue
        a, b = [((o.get("원천") or {}).get(k) or (o.get("검산행") or {}).get(k) or [None] * (i + 1))[i] for o in (원o, 뒤o)]
        if a is None or b is None:
            continue
        if abs(a - b) > 폭:
            낸.append("%s %s 에서 %s" % (k, "{:,.0f}".format(a), "{:,.0f}".format(b)))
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


# 70(기타영업외손익), 주 태그 `dart_NonOperatingProfitLoss` 는 회사마다 범위가 다르다(영업외 총액이거나 기타수익 − 기타비용).
# 70 을 잡을 줄이 없을 때 보는 기타수익 · 기타비용 짝(수익 태그, 비용 태그). 짝의 차를 넣었을 때
# 「영업이익 + 67 − 68 + 69 + 70 = 법인세차감전」 이 닫히는 열에서만 70 에 둔다
_영업외총액태그 = "dart_NonOperatingProfitLoss"
_기타손익짝 = (("dart_OtherGains", "dart_OtherLosses"), ("dart_NonOperatingIncome", "dart_NonOperatingExpense"))
_영업외대조이름 = "영업이익 + 금융수익 − 금융비용 + 지분법손익 + 기타영업외손익 = 법인세차감전"
# 영업이익 항등식의 차를 설명하는 줄을 고를 때 빼는 손익 줄(합계 · 포괄 · 주당 · 순이익 줄은 영업비용이 아니다)
_차설명제외 = re.compile(r"총이익|포괄|주당|순이익|순손익|법인세|영업이익|영업손익|영업손실")


def _차설명(흐원천, 쓴항목, 차):
    """「매출 − 매출원가 − 판관비 ≠ 영업이익」 의 차와 금액이 같은, 어느 행도 안 읽은 손익 줄 이름 목록."""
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


def 조립(열원천, 단일표시=단일표시기본, 열이름=None):
    """`열원천` 은 실적 열 각각의 (잔액 원천들, 흐름 원천) 이다.

    잔액 원천들 — `[(항목들, 금액칸), …]` **앞에서부터** 본다. 앞 원천에 그 행이 없거나 값이
    비면 다음 원천으로 간다(45행 직전 회계연도가 반기 전기말에 줄이 없어 비던 자리).
    흐름 원천 — `(항목들, 금액칸, 폴백칸)`.

    **왜 열마다 다른가 — 반기 함정.** 반기보고서의 손익·현금흐름 행은
    `thstrm_amount` 가 3개월이고 `thstrm_add_amount` 가 누계다.
    앞엣것을 읽으면 반기 매출이 **2분기만으로** 조립된다.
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
    메운값 = {}               # (행, 열): 둘째 원천으로 메운 값(앞 원천 줄과 겹치는지 뒤에서 본다)
    비교차이 = []             # (행, 열, 앞 원천 값, 뒤 원천 값) — 사업보고서 기말 ≠ 반기 전기말
    이동35 = None             # 35 → 37 로 보낼 차입 성격 줄(37 을 다 본 뒤 합친다)
    # ── 공시 줄 하나는 13번 행 하나에만 싣는다 ──────────────
    # 예: 「사채」 줄을 45(이름)와 다른 행(태그)이 둘 다 읽으면 비유동부채 행 합이 공시보다 커진다.
    # 먼저 읽은 행(번호 차례)이 갖고 뒤 행은 건너뛴다. 같은 계정이 원천마다 다른 항목으로 오므로 (열, sj, 표준 태그) 열쇠로도 막는다.
    # 표준계정코드가 없는 줄은 열쇠로 막지 않는다(이름이 같은 다른 줄일 수 있다)
    쓴주인 = {}               # id(항목) 또는 (열, sj, 태그): 그 줄을 읽은 13번 행
    쓴금액 = {}               # (열, sj, 태그): 임자가 읽은 금액
    막은이중 = []             # (막힌 행, 먼저 읽은 행, 계정명)
    지금열 = [None]           # 한칸 을 부르는 열 번호(열쇠의 첫 칸)
    칸이름 = {}               # (행, 열): 그 칸을 채운 공시 줄 이름

    def _줄열쇠(it):
        tid = (it.get("account_id") or "").strip()
        if not tid or tid.startswith("-") or 지금열[0] is None:
            return None
        return (지금열[0], (it.get("sj_div") or "").strip(), tid)

    def _남의줄(it, 행, 칸=None):
        주인 = 쓴주인.get(id(it))
        열쇠 = _줄열쇠(it)
        if 주인 is None and 열쇠 is not None:
            주인 = 쓴주인.get(열쇠)
            v = _금액(it, 칸) if (주인 is not None and 주인 != 행 and 칸) else None
            if v is not None and 쓴금액.get(열쇠) is not None and abs(v - 쓴금액[열쇠]) < 1:
                쓴항목.add(id(it))      # 다른 원천에 같은 금액으로 온 같은 줄(임자 행이 이미 실었다)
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

    # ── 이름으로 잡을 때는 공시 구획을 본다 ──────────────────────────────
    # 같은 이름이 유동 · 비유동 두 구획에 나온다(「사채」 · 「리스부채」 · 「당기손익-공정가치 측정 금융자산」). 예:
    # 유동부채 구획의 「사채」 를 45(비유동 사채)가 이름으로 잡으면 유동 · 비유동 소계가 같은 금액만큼 엇갈린다.
    # 줄의 구획(공시 순서에서 바로 앞 소계 줄)이 행의 구획과 다르면 이름으로 잡지 않는다. 구획을 모르는 줄은 종전대로 본다
    구획표 = {}

    def _줄구획(항목들, it):
        k = id(항목들)
        if k not in 구획표:
            m = {}
            for y in _안읽은줄((항목들, None), set(), (), 다=True):
                m[y["id"]] = y["구획"]
            구획표[k] = m
        return 구획표[k].get(id(it))

    def _구획맞음(항목들, it, 행):
        if 행 is None or (it.get("sj_div") or "").strip() != "BS":
            return True
        r구획 = _행구획(행)
        if r구획 is None:
            return True
        y구획 = _줄구획(항목들, it)
        return y구획 is None or y구획 == r구획

    def 한칸(항목들, 칸, 후보태그, 후보이름, sj, 폴백칸=None, 합산=False, 행=None, 무태그이름=()):
        """한 열에서 그 행의 값 하나 — (값, 태그, 계정명). 못 찾으면 (None,)*3.

        **`합산=True` 면 후보에 걸리는 것을 전부 더한다.** 15(기타유동자산+계약자산)·
        43(기타유동부채+계약부채)·20(관계기업+공동기업)이 그런 행이다.
        이 갈래가 없으면 15행에 계약자산만 잡히고 **기타유동자산**이, 43행에 계약부채만 잡히고
        **기타유동부채**가 통째로 빠진다. 재무상태표 소계 검산으로만 잡히는 종류다.
        같은 계정을 두 번 더하지 않도록 **계정명(없으면 태그)으로 한 번만 센다** —
        「계약자산」에 `ContractAssets` 와 `CurrentContractAssets` 가 같이 붙는 회사가 있다.
        """
        if 합산:
            총계태그 = _총계우선.get(행)
            if 총계태그 and any((it.get("account_id") or "").strip() == 총계태그
                             and (it.get("sj_div") or "").strip() in sj
                             for it in 항목들 or []):
                후보태그 = (총계태그,) + tuple(t for t in 후보태그 if t in _총계곁.get(행, ()))
                후보이름 = tuple(x for x in 후보이름 if "사채" in x)
            총, 태그들, 이름들, 본것 = None, [], [], set()
            for it in 항목들 or []:
                if (it.get("sj_div") or "").strip() not in sj:
                    continue
                tid = (it.get("account_id") or "").strip()
                nm = (it.get("account_nm") or "").strip()
                태그로 = bool(tid and tid in 후보태그)
                무태그 = not tid or tid.startswith("-")
                if not 태그로 and nm not in 후보이름 and not (무태그 and nm in 무태그이름):
                    continue
                if not 태그로 and not _구획맞음(항목들, it, 행):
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
        차례 = list(항목들 or [])
        if 행 in _태그차례행:                                # 두 태그가 같이 있으면 목록 앞 태그(순수 유형자산)를 먼저
            차례.sort(key=lambda it: 후보태그.index((it.get("account_id") or "").strip())
                      if (it.get("account_id") or "").strip() in 후보태그 else len(후보태그))
        for it in 차례:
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
                if 행 in _태그차례행:                        # 같이 걸린 뒤 태그 줄(사용권 포함 합계)은 다른 행에 자동 배치되지 않게 읽은 것으로 둔다
                    for o in 차례:
                        if o is not it and (o.get("sj_div") or "").strip() in sj and (o.get("account_id") or "").strip() in 후보태그:
                            쓴항목.add(id(o))
                return v, tid, (it.get("account_nm") or "").strip()
        for 이름 in 후보이름:
            for it in 항목들 or []:
                if (it.get("sj_div") or "").strip() not in sj:
                    continue
                if (it.get("account_nm") or "").strip() == 이름:
                    if _남의줄(it, 행, 칸) or not _구획맞음(항목들, it, 행):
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
            # BS 행은 잔액 갈래로, 손익·CF 행은 흐름 갈래로만 본다. 종전에는 BS 행(56 「지배기업의 소유주지분」)이 손익 갈래에서
            # 같은 이름의 손익 줄을 읽어 갔다(값은 버렸지만 줄 하나 행 하나 규칙으로 74 가 그 줄을 못 읽었다)
            if 뭉치 is 표 and 흐름이냐 != (행 >= 60 and 행 not in (110, 111)):
                continue
            셋, tid, nm = [], None, None
            for 열i, (잔원천들, (흐항목, 흐칸, 흐폴백)) in enumerate(열원천):
                지금열[0] = 열i
                if 흐름이냐:
                    v, t, n = 한칸(흐항목, 흐칸, 태그후보, 이름후보, sj, 흐폴백, 합산, 행)
                else:
                    # **태그로 모든 원천을 먼저 보고, 그래도 없을 때만 이름으로 본다.**
                    # 앞 원천에서 이름으로 잡으면 같은 이름의 다른 줄을 집는다 — 예:
                    # 유동 `CurrentBorrowings…` 줄과 비유동 `LongtermBorrowings` 줄이
                    # **둘 다 「사채」라는 이름**이면 45행이 유동 줄을 잡을 수 있다(반기 전기말에는
                    # 비유동 사채 태그 `NoncurrentPortionOfNoncurrentBondsIssued` 가 있다).
                    v, t, n = None, None, None
                    태그값 = []
                    for 순번, (잔항목, 잔칸) in enumerate(잔원천들):
                        # 합산 행은 표준계정코드 없는 줄을 이름으로 함께 더한다(구획 안에서만). 예:
                        # 무태그 「유동성장기차입금」 이 38 에서 빠지던 것(태그 줄이 있어 이름 갈래로 안 갔다)
                        v2, t2, n2 = 한칸(잔항목, 잔칸, 태그후보, (), sj, None, 합산, 행, 이름후보 if 합산 else ())
                        태그값.append(v2)
                        t, n = t or t2, n or n2
                        if v is None and v2 is not None:
                            v = v2
                            if 순번 > 0:
                                메운행.append((행, 열i))
                                메운값[(행, 열i)] = v2
                    if v is None and 이름후보:
                        for 순번, (잔항목, 잔칸) in enumerate(잔원천들):
                            v2, t2, n2 = 한칸(잔항목, 잔칸, (), 이름후보, sj, None, 합산, 행)
                            t, n = t or t2, n or n2
                            if v2 is not None:
                                v = v2
                                if 순번 > 0:
                                    메운행.append((행, 열i))
                                    메운값[(행, 열i)] = v2
                                break
                    # 사업보고서 기말과 반기 전기말 비교값이 다르면 재분류·재작성 신호다 — 적어 둔다
                    잡힌 = [x for x in 태그값 if x is not None]
                    if len(잡힌) > 1 and any(abs(x - 잡힌[0]) >= 1 for x in 잡힌[1:]):
                        비교차이.append((행, 열i, 잡힌[0], 잡힌[1]))
                셋.append(v)
                if v is not None and n:
                    칸이름[(행, 열i)] = n
                tid, nm = tid or t, nm or n
            if all(v is None for v in 셋) and tid is None:
                continue                     # 이 sj 갈래에는 그 행이 없다 — 다음 갈래로
            if str(행) in 원천 and any(v is not None for v in 원천[str(행)]):
                continue                     # 앞 갈래에서 이미 잡았다
            # **WC 자리(35)에 차입 성격 계정명이 붙으면 37(단기차입금)로 보낸다** —
            # 예: 「단기금융부채」(차입)가
            # OtherCurrentFinancialLiabilities 태그로 35 에 실려, 엔진 9번이
            # 이자부 부채를 운전자본 유출로 셀 수 있다. 같은
            # 태그가 다른 회사에서는 소액 지급채무라 — 태그가 아니라
            # **계정명이 성격을 가른다.**
            # **37 을 다 본 뒤에 합친다**. 옛 판은 35 가 37 보다 먼저 돌아 37 자리를
            # 35 값으로 채웠고, 그러면 진짜 단기차입금 줄이 「이미 잡았다」로 건너뛰어졌다 — 예:
            # 사업보고서의 「기타유동금융부채 0」이 37 을 차지해 단기차입금이 빠진다.
            # **「기타…금융부채」는 보내지 않는다** (같은 날). 국내 「기타금융부채」는 미지급금·예수보증금
            # 같은 운전자본성 줄이 대부분이다 — 옛 판은 이것까지 37 로 보내면서 진짜 단기차입금을 밀어냈다
            # 37행에 단기차입금이 아니라 기타금융부채가 실리는 회사가 있다. 바이오 제약사의 「단기금융부채」처럼 「기타」가 없는 이름만 보낸다.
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

    지금열[0] = None
    # ── 같은 줄이 열마다 다른 행(52 · 110), 이름이 같으면 110 에 맞춘다 ──────────────
    # 예: 비유동 「당기손익-공정가치 측정 금융부채」(상환전환우선주)가 FY2022 · FY2023 은 지정 FVPL 태그로 110, FY2024 는 일반 FVPL 태그로 52 에
    # 실린다. 같은 계정이 해마다 태그만 바뀐 것이라 열마다 행이 갈리면 순차입금이 해마다 달라진다. 다른 열에서 110 으로 간 줄과 이름이 같으면 110 에 둔다
    맞춘110 = []
    for i in range(열수):
        v52 = (원천.get("52") or [None] * 열수)[i]
        if v52 is None or (원천.get("110") or [None] * 열수)[i] is not None:
            continue
        이름52 = 칸이름.get((52, i))
        if 이름52 and "+" not in 이름52 and any(칸이름.get((110, j)) == 이름52 for j in range(열수) if j != i):
            원천.setdefault("110", [None] * 열수)[i] = v52
            원천["52"][i] = None
            맞춘110.append("%s %s" % (열이름[i], "{:,.0f}".format(v52)))
    if 맞춘110:
        태그.setdefault("110", ["태그없음 ()"])
        태그["110"] = 태그["110"] + ["52 에서 옮김(다른 열과 같은 줄 이름): %s" % " · ".join(맞춘110)]
        주의.append("**비유동 금융부채 줄을 다른 열과 같게 110(전환형 · 상환형)에 두었습니다**: %s. 다른 열에서 지정 FVPL 태그로 110 에 간 줄과 이름이 같습니다. "
                  "상환전환우선주 · 전환사채가 아니면 52 로 돌리십시오" % " · ".join(맞춘110))
    if 막은이중:
        주의.append("**공시 줄 하나를 두 행에 싣지 않았습니다(총액 보존)**: %s. 이름 후보와 태그 후보가 같은 줄을 가리킨 자리입니다. "
                  "먼저 읽은 행에 두었습니다. 가를 몫이 있으면 주석 차입금 명세로 나누십시오"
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
    # 다른 행이 읽은 줄만 뺀다(보탬이 앞 열에서 표시한 줄은 다음 열에서도 본다. 같은 항목 목록을 열마다 다른 칸으로 읽는다).
    # 그 칸이 빈 줄은 고르지 않는다. 종전에는 별도 조립의 첫 열(반기 전전기말 빈칸)이 줄을 써 버려 뒤 열의 기타지급채무가 빠졌다
    앞쓴 = set(쓴항목)
    for 행, 보탬태그 in _보탬.items():
        더한 = []
        for 열i, (잔원천들, _흐) in enumerate(열원천):
            for 잔항목, 잔칸 in 잔원천들:
                후 = [it for it in (잔항목 or []) if (it.get("sj_div") or "").strip() == "BS"
                     and (it.get("account_id") or "").strip() in 보탬태그 and id(it) not in 앞쓴
                     and _금액(it, 잔칸) is not None]
                if not 후:
                    continue
                v = sum((_금액(it, 잔칸) or 0.0) for it in 후)
                for it in 후:
                    쓴항목.add(id(it))
                if v:
                    벌 = 원천.setdefault(str(행), [None] * 열수)
                    벌[열i] = (벌[열i] or 0.0) + v
                    더한.append("%s %s" % (열이름[열i], "/".join(sorted({(it.get("account_nm") or "").strip() for it in 후}))))
                break
        if 더한:
            태그.setdefault(str(행), [])
            태그[str(행)] = (태그[str(행)] or []) + ["%s (보탬 — %s)" % ("+".join(보탬태그), " · ".join(더한[:3]))]
    # ── 30 에 비유동 매출채권이 섞였나. 13번에 비유동 매출채권 줄이 없어 30 에 합친다. 말없이 합치지 않는다 ──
    섞인30 = []
    for i, (잔원천들, _흐) in enumerate(열원천):
        for 잔항목, 잔칸 in 잔원천들:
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

    # ── 70 영업외 총액 ─────────────────────
    # 70 을 `_영업외총액태그` 로 잡은 열만 본다. 공시 영업이익과 법인세차감전 사이(= 영업외 전체)에 총액이 어떻게 들어맞는지로 범위를 가린다.
    #   총액 + 67 − 68 + 69 = 사이   총액이 나머지 줄(기타수익 − 기타비용)이다. 그대로 둔다
    #   총액 = 사이                  67 · 68 · 69 를 품은 총액이다. 그 몫을 빼고 나머지만 70 에 둔다
    #   총액 + 69 = 사이             67 · 68 만 품었다. 67 − 68 만 뺀다
    #   총액 + 67 − 68 = 사이        69 만 품었다. 69 만 뺀다
    # 어느 식도 안 맞으면 값을 고치지 않고 알린다. 공시 총액은 `검산행.70_공시` 에 남긴다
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
            continue
        금융, 지분 = (수익 or 0.0) - (비용 or 0.0), 지분 or 0.0
        영, 세전 = [(원천.get(str(r)) or [None] * 열수)[i] for r in (66, 71)]
        if 영 is None or 세전 is None:
            모름70.append("%s(영업이익 또는 법인세차감전이 없어 범위를 못 가림)" % 열이름[i])
            continue
        사이 = 세전 - 영
        if abs(총 + 금융 + 지분 - 사이) < 1:
            continue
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
        주의.append("**70(기타영업외손익)의 태그 `%s` 가 영업외 총액이라 67 · 68 · 69 에 이미 실린 몫을 빼고 나머지만 두었습니다**, %s. "
                  "공시 총액은 `검산행.70_공시` 에 남겼습니다" % (_영업외총액태그, " · ".join(뺀70[:4])))
    if 모름70:
        주의.append("**70(기타영업외손익)의 태그 `%s` 가 67 · 68 · 69 를 품은 총액인지 가리지 못했습니다**, %s. 값을 고치지 않았습니다. "
                  "손익계산서 원문에서 영업이익과 법인세차감전 사이 줄을 보고 겹치는 몫을 직접 빼십시오"
                  % (_영업외총액태그, " · ".join(모름70[:4])))

    # ── 70 빈 열, 기타수익 − 기타비용 ─────────────────
    # `_기타손익짝` 의 차를 후보로 세우고, 그 후보가 「법인세차감전 − 공시 영업이익 − 67 + 68 − 69」 와 1원 미만으로 같은 열에서만 70 에 둔다.
    # 짝 하나씩 먼저, 그다음 짝의 합. 안 닫히면 비워 두고 아래 영업외 대조와 주의가 후보를 알린다. 검산이 증명한 값만 채운다
    채운70 = []
    나머지70 = []             # 짝으로 안 닫혀 항등식 나머지로 둔 열(따로 표시한다)
    for i, (_잔, (흐항목, 흐칸, 흐폴백)) in enumerate(열원천):
        if (원천.get("70") or [None] * 열수)[i] is not None:
            continue
        영, 세전 = [(원천.get(str(r)) or [None] * 열수)[i] for r in (66, 71)]
        if 영 is None or 세전 is None:
            continue
        남 = 세전 - 영 - sum(부호 * ((원천.get(str(r)) or [None] * 열수)[i] or 0.0) for r, 부호 in ((67, 1), (68, -1), (69, 1)))
        짝값 = []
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
        else:
            # 짝으로 안 닫히면 영업이익과 법인세차감전 사이의 나머지를 둔다. 70 은 스캐폴드에서 「67 · 68 · 69 밖의 영업외 손익」 이라
            # 정의상 나머지다(어림이 아니라 항등식 값). 예: 기타수익 · 기타비용 짝 밖에 무태그 「이자수익」 따위가 따로 있으면 짝이 안 닫혀 70 이 빈다.
            # 67 · 68 이 둘 다 비면(금융손익을 못 읽음) 나머지가 금융손익까지 품으므로 두지 않는다
            if (원천.get("67") or [None] * 열수)[i] is None and (원천.get("68") or [None] * 열수)[i] is None:
                continue
            원천.setdefault("70", [None] * 열수)[i] = 남
            나머지70.append({"열": 열이름[i], "값": 남, "짝": 짝값[0][0] if 짝값 else None,
                          "짝과차": (남 - 짝값[0][0]) if 짝값 else None})
    if 나머지70:
        if 70 in 못찾음:
            못찾음.remove(70)
        태그["70"] = (태그.get("70") or []) + ["나머지(법인세차감전 − 영업이익 − 67 + 68 − 69, 항등식 값 · 공시 줄로 증명 안 됨): %s"
                                           % " · ".join(x["열"] for x in 나머지70)]
        주의.append("**70(기타영업외손익) %d열은 공시 줄로 닫히지 않아 영업이익과 법인세차감전 사이의 나머지를 두었습니다**: %s. "
                  "항등식으로 맞춘 값이라 67 · 68 · 69 를 잘못 읽었으면 그 몫이 여기에 섞입니다. 손익계산서 원문의 영업외 줄로 구성을 확인하십시오(`나머지70`)"
                  % (len(나머지70), " · ".join("%s %s%s" % (x["열"], "{:,.0f}".format(x["값"]),
                                                       "(기타수익 − 기타비용 짝 %s 와 차 %s)" % ("{:,.0f}".format(x["짝"]), "{:,.0f}".format(x["짝과차"]))
                                                       if x["짝"] is not None else "") for x in 나머지70[:4])))
    if 채운70:
        if 70 in 못찾음:
            못찾음.remove(70)
        태그["70"] = (태그.get("70") or []) + ["%s, 수익 − 비용, 영업외 검산이 닫히는 열만(%s)"
                                           % (근거, " · ".join(열 for 열, _차, 근2 in 채운70 if 근2 == 근거))
                                           for 근거 in dict.fromkeys(x[2] for x in 채운70)]
        주의.append("**70(기타영업외손익)을 잡을 태그가 없어 기타수익 − 기타비용을 두었습니다**, %s. 넣었을 때 「영업이익 + 67 − 68 + 69 + 70 = 법인세차감전」 이 "
                  "닫히는 열에서만 넣었습니다. 기타수익 · 기타비용의 구성은 주석으로 확인하십시오"
                  % " · ".join("%s %s [%s]" % (열, "{:,.0f}".format(차), 근거) for 열, 차, 근거 in 채운70[:4]))

    # ── 구획 자동 배치 ──────────────────────────────────────
    # 매핑 표에 안 걸린 재무상태표 줄(표준계정코드 없는 줄 · 파생상품 · 확정계약 · 선급비용 · 예수금 따위)을 공시 구획 안에서 태그 · 이름 조각으로
    # 기타 계열 행에 넣는다. 낱말을 하나씩 매핑에 더하지 않는다. 규칙과 기본행은 `dart_원천문턱.json` 「구획자동배치」(판단값).
    # 차입 · 사채 · 리스 · 매입채무 · 신종자본증권 성격 줄(빠진이자부낱말)은 넣지 않는다. 남으면 소계 대조가 어긋나고 아래 경고가 이름을 댄다
    구획자동 = []
    _자동규칙 = _구획자동설정()
    if _자동규칙:
        _, _낱말0 = _경고설정()
        for 열i, (잔원천들, _흐) in enumerate(열원천):
            for y in _안읽은줄(잔원천들[0], 쓴항목, _자본구성):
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

    # ── 뒤 원천으로 메운 칸이 앞 원천의 다른 줄과 겹치나 ──────────────────────────────
    # 앞 원천(사업보고서 당기말)에 그 행의 태그가 없어 뒤 원천(분기 · 반기 전기말)으로 메웠는데, 앞 원천의 같은 금액 줄이 다른 태그로
    # 다른 행(보탬 · 구획 자동 배치 포함)이나 같은 행에 이미 실렸으면 같은 줄을 두 번 실은 것이다. 예: 「기타지급채무」 같은 금액이
    # 앞 원천에서는 dart_ 태그로 35 에, 뒤 원천에서는 ifrs-full_OtherCurrentPayables 로 36 에 실려 유동부채 행 합이 공시보다 컸다.
    # 같은 구획 안 · 원 단위까지 같은 금액일 때만 메운 값을 뺀다(총액 보존). 뺀 칸은 주의에 적는다
    겹쳐뺌 = []
    for (행, 열i), mv in list(메운값.items()):
        구 = _행구획(행)
        if 구 is None or mv is None or not mv:
            continue
        잔원천들 = 열원천[열i][0]
        if not 잔원천들:
            continue
        앞항목, 앞칸 = 잔원천들[0]
        짝 = None
        for y in _안읽은줄((앞항목, 앞칸), set(), (), 다=True):
            if y["구획"] != 구 or y["id"] not in 쓴항목:
                continue
            it = next((z for z in 앞항목 or [] if id(z) == y["id"]), None)
            v0 = _금액(it, 앞칸) if it is not None else None
            if v0 is not None and abs(v0 - mv) < 1:
                짝 = it
                break
        if 짝 is None:
            continue
        벌 = 원천.get(str(행)) or [None] * 열수
        남 = (벌[열i] or 0.0) - mv
        벌[열i] = None if abs(남) < 1 else 남
        원천[str(행)] = 벌
        if (행, 열i) in 메운행:
            메운행.remove((행, 열i))
        겹쳐뺌.append("%d행 %s %s(앞 원천 「%s」 %s 와 같은 줄)" % (행, 열이름[열i], "{:,.0f}".format(mv),
                     (짝.get("account_nm") or "").strip(), (짝.get("account_id") or "").strip()))
    if 겹쳐뺌:
        주의.append("**뒤 원천으로 메운 칸 %d곳을 뺐습니다(같은 줄 두 번 실림)**: %s. 앞 원천(사업보고서 당기말)에서 다른 태그로 이미 실린 줄입니다. "
                  "두 보고서가 같은 계정에 다른 태그를 붙였습니다" % (len(겹쳐뺌), " · ".join(겹쳐뺌)))
    if 겹쳐뺌:
        for k, x in enumerate(주의):
            if x.startswith("**잔액 ") and "뒤 원천(반기·분기 전기말 비교)으로" in x:
                주의[k] = ("**잔액 %d칸은 앞 원천(사업보고서 당기말)에 줄이 없어 뒤 원천(반기·분기 전기말 비교)으로 메웠습니다** — %s. "
                         "두 보고서의 표시가 달라진 자리일 수 있으니 원문으로 확인하십시오"
                         % (len(메운행), " · ".join("%d행 %s" % (r, 열이름[c] if c < len(열이름) else c) for r, c in 메운행[:8]))) if 메운행 else None
        주의[:] = [x for x in 주의 if x is not None]
    사용권17 = [열이름[i] for i, (잔원천들, _흐) in enumerate(열원천)
              if any(쓴주인.get(id(it)) == 17 and (it.get("account_id") or "").strip() == "ifrs-full_PropertyPlantAndEquipmentIncludingRightofuseAssets"
                     for 잔항목, _칸 in 잔원천들[:1] for it in 잔항목 or [])]
    if 사용권17:
        주의.append("**17행(유형자산)에 사용권자산이 섞인 열이 있습니다**: %s. 공시가 「사용권자산을 포함하는 유형자산」 한 줄로 냈습니다(태그 "
                  "ifrs-full_PropertyPlantAndEquipmentIncludingRightofuseAssets). 그 열의 19행(사용권자산)은 비고 17 이 다른 열과 범위가 다릅니다. "
                  "사용권 몫은 리스 주석으로 갈라 19 에 옮기십시오" % " · ".join(사용권17))

    # ── **소계 대조** — 행 합이 공시 소계와 맞나 ─────────
    # 틀리는 것을 메우지 않는다 — 빠진 금액과 **13번에 행이 없는 계정 후보**를 낸다.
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
                # 13번 66(영업이익)은 스캐폴드에서 수식(매출총이익 − 판관비)이다. 엔진은 원천 66 을 실적 영업이익으로 읽으므로 공시 값을 두면
                #   엔진(공시) ≠ 워크북(수식)으로 6 · 10번 실적 열이 갈린다(기능별 손익 회사). 66 에는 수식과 같은 값을 두고 공시 값은 검산행에 남긴다
                검산행.setdefault("66_공시", [None] * 열수)[i] = 영
                원천["66"][i] = 좌
                # 차의 까닭을 짐작하지 않는다. 판관비 밖에 따로 표시된 줄 가운데 차와 금액이 같은 것을 이름 댄다
                줄 = _차설명(열원천[i][1], 쓴항목, 영 - 좌)
                영업이익차.append({"열": 열이름[i], "차": 영 - 좌, "같은줄": 줄})
                영업이익바꿈.append("%s %s 에서 %s(차 %s, %s)" % (
                    열이름[i], "{:,.0f}".format(영), "{:,.0f}".format(좌), "{:,.0f}".format(영 - 좌),
                    ("판관비 밖에 따로 표시된 「%s」 와 금액이 같음" % "」 · 「".join(줄)) if 줄
                    else "같은 금액의 따로 표시된 손익 줄을 못 찾음. 손익계산서 원문으로 확인"))
        # ── 영업외, 공시 영업이익 + 67 − 68 + 69 + 70 = 71 ──────────────
        세전0 = _v(71, i)
        if 영 is not None and 세전0 is not None:
            좌 = 영 + (_v(67, i) or 0.0) - (_v(68, i) or 0.0) + (_v(69, i) or 0.0) + (_v(70, i) or 0.0)
            소계대조.append({"열": 열이름[i], "소계": _영업외대조이름, "공시": 세전0, "행합": 좌, "차": 세전0 - 좌,
                         "결과": "일치" if abs(세전0 - 좌) < 1 else "불일치"})
        # ── 법인세 부호 — 71 − 72 = 73 (스캐폴드 73 의 식) ──────────────
        # 키트가 꼽은 조용한 함정 둘 가운데 하나다(CLAUDE.md 「재무제표를 가져올 때」 — 「세전 + 법인세비용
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
                  "`검산행.66_공시` 에 남겼습니다. 차가 판관비 밖에 따로 표시된 영업비용이면 그 성격을 근거 칸에 적고, 원가 줄 · 판관에 넣을지 정하십시오(엔진 = 워크북)"
                  % " · ".join(영업이익바꿈[:4]))
    영업외어긋 = [x for x in 소계대조 if x["소계"] == _영업외대조이름 and x["결과"] != "일치"]
    if 영업외어긋:
        후보 = []
        흐항목, 흐칸, 흐폴백 = 열원천[-1][1]
        for it in 흐항목 or []:
            if (it.get("sj_div") or "").strip() not in ("IS", "CIS") or id(it) in 쓴항목:
                continue
            tid, nm = (it.get("account_id") or "").strip(), (it.get("account_nm") or "").strip()
            if "포괄" in nm or "Comprehensive" in tid or "영업" in nm.replace("영업외", ""):
                continue
            지분법줄 = bool(re.search(r"관계기업|공동기업|지분법", nm) or re.search(r"EquityMethod|Associates|JointVentures", tid))
            if not ("기타" in nm or "영업외" in nm or "NonOperating" in tid or tid.startswith("dart_Other") or 지분법줄):
                continue
            v = _금액(it, 흐칸)
            if v is None and 흐폴백:
                v = _금액(it, 흐폴백)
            if v:
                후보.append("%s %s" % (nm, "{:,.0f}".format(v)))
        주의.append(
            "**영업이익과 법인세차감전 사이가 67 ~ 70 줄 합과 %d열에서 어긋납니다**, %s. 영업외 줄이 13번 67 ~ 70 에 다 실리지 않았거나 "
            "겹쳐 실렸습니다. 안 읽어 간 손익 줄 후보(당기 열): %s. **비슷한 값으로 메우지 않습니다.** 손익계산서 원문으로 70 을 정하십시오"
            % (len(영업외어긋), " · ".join("%s 차 %s" % (x["열"], "{:,.0f}".format(x["차"])) for x in 영업외어긋[:6]),
               " · ".join(dict.fromkeys(후보[:8])) or "없음"))

    # ── 열마다 안 읽어 간 재무상태표 줄을 구획(16 · 32 · 44 · 54)으로 가른다 ─────────
    # 소계가 어긋나면 그 구획에서 안 읽어 간 줄을 후보로 적고, 차입 · 사채 · 매입채무 · 신종자본증권 성격 줄이 크면 「경고」 로 올린다.
    # 행 합이 공시보다 크고 넘친 몫이 어느 행 값과 같으면 같은 금액이 두 행에 실린 것이다(이중 계상 의심)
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
        i = 열이름.index(x["열"])
        겹 = [r for r in 소계구성[소] if x["차"] < -1 and abs((_v(r, i) or 0.0) + x["차"]) < 1]
        if 겹:
            x["이중계상의심"] = ["%d %s" % (r, 행이름.get(r, "")) for r in 겹]
            x["빠진태그후보"].append("이중계상 의심: 넘친 몫이 %s 값과 같음" % " · ".join(x["이중계상의심"]))
    문턱, 낱말 = _경고설정()
    경고 = []
    묶음, 이름표 = {}, {}
    for i in range(열수):
        자산 = _v(33, i)
        for y in 안읽은[i]:
            if not _이자부낱말(y, 낱말):
                continue
            몫 = abs(y["금액"]) / abs(자산) if 자산 else None
            if 몫 is not None and 몫 < 문턱:
                continue
            자본쪽 = y["구획"] is None
            k = ("자본", y["계정명"].replace(" ", "")) if 자본쪽 else (y["태그"] or y["계정명"])
            이름표.setdefault(k, (y["태그"], y["계정명"], 자본쪽))
            묶음.setdefault(k, []).append("%s %s%s" % (열이름[i], "{:,.0f}".format(y["금액"]),
                                                    "(자산의 %.1f%%)" % (몫 * 100) if 몫 is not None else ""))
    for k, 칸 in 묶음.items():
        tid, nm, 자본쪽 = 이름표[k]
        if 자본쪽:
            # 신종자본증권 · 영구채는 자본으로 공시되어 13번 56(지배기업소유주지분)에 이미 들어 있다. 빠진 것이 아니라 성격 판단 자리다
            경고.append("**자본으로 공시된 「%s」(%s)가 큽니다**: %s. 13번 56(지배기업소유주지분)에 들어 있습니다. 이자 · 만기 · 상환 조건으로 "
                      "이자부부채(111)로 뺄지, 전환형이면 희석주식으로 더할지(둘 중 하나만) 주석을 보고 사람이 정하십시오. 도구는 옮기지 않았습니다"
                      % (nm, tid or "태그없음", " · ".join(칸)))
            continue
        경고.append("**13번 어느 행도 안 읽은 「%s」(%s)가 큽니다**: %s. 차입 · 사채 · 매입채무 · 리스 · 신종자본증권 성격이라 빠지면 순부채나 운전자본이 "
                  "틀립니다. 원문 재무상태표로 행(34 · 37 · 38 · 45 · 46 · 39 · 47 · 111 등)을 정해 옮기고, 키트 매핑에 이 태그를 더하십시오"
                  % (nm, tid or "태그없음", " · ".join(칸)))
    for x in 소계대조:
        if x.get("이중계상의심"):
            경고.append("**%s %s 행 합이 공시보다 %s 큽니다. 넘친 몫이 %s 값과 같아 같은 금액이 두 행에 실린 것으로 보입니다(총액 보존 어긋남)**. "
                      "원문 재무상태표에서 그 줄이 어느 행 하나에 속하는지 정하십시오"
                      % (x["열"], x["소계"], "{:,.0f}".format(-x["차"]), " · ".join(x["이중계상의심"])))
    어긋난 = [x for x in 소계대조 if x["결과"] != "일치" and x["소계"] != _영업외대조이름]
    if _구획자동설정():
        for x in 어긋난:
            if x["소계"][:2].isdigit() and int(x["소계"].split()[0]) in 소계구성 and not x.get("이중계상의심"):
                경고.append("**%s %s: 구획 자동 배치 뒤에도 공시와 %s 어긋납니다**. 남은 줄: %s. 차입 · 사채 · 리스 · 매입채무 성격 줄은 자동으로 넣지 않습니다. "
                          "원문 재무상태표로 행을 정해 옮기고, 키트 매핑이나 「구획자동배치」 규칙에 그 태그를 더하십시오"
                          % (x["열"], x["소계"], "{:,.0f}".format(x["차"]),
                             " · ".join(x.get("빠진태그후보") or []) or "안 읽은 줄을 못 찾음(이중 계상이나 부호를 보십시오)"))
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

    # ── **사용권자산 ↔ 리스부채 짝** ──────────────────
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
    # 재무제표 API 의 현금흐름표에 감가상각비 줄이 없는 회사가 있다.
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
            "기타후보": 기타후보, "주의": 주의,
            "영업이익차": 영업이익차, "섞인30": list(dict.fromkeys(섞인30)), "구획자동": 구획자동,
            "나머지70": 나머지70}


def 앵커네줄(연간, 단일표시=단일표시기본):
    """앵커 시계열의 해마다 **매출·매출원가·판관비·영업이익** 네 줄 — `조립()` 과 같은 규칙.

    A2a 가 손으로 뽑을 때 옛 해의 「영업수익」이
    `-표준계정코드 미사용-` 이라 태그로는 매출이 비고, `dart_TotalSGA` 태그의 값(=영업비용 총액)을
    판관비로 읽을 뻔했다. 여기서는 이름 폴백과 단일 표시 판정을 조립과 똑같이 태운다.
    """
    해들 = sorted(연간)
    if not 해들:
        return {"시계열": [], "부호전환": [], "부호전환횟수": 0}
    열원천 = [([(연간[y], "thstrm_amount")], (연간[y], "thstrm_amount", None)) for y in 해들]
    o = 조립(열원천, 단일표시, ["FY%d" % y for y in 해들])
    줄 = []
    for i, y in enumerate(해들):
        b = o["비용표시"][i]
        r = {"사업연도": y,
             "매출": o["원천"]["62"][i], "매출원가": o["원천"]["63"][i],
             "판관비": o["원천"]["65"][i],
             # 공시 영업이익(조립이 66 을 워크북 수식 값으로 바꿨으면 `검산행.66_공시`). 앵커 항등식은 공시 값으로 본다
             "영업이익": ((o.get("검산행") or {}).get("66_공시") or [None] * len(해들))[i] if ((o.get("검산행") or {}).get("66_공시") or [None] * len(해들))[i] is not None else o["원천"]["66"][i],
             "비용표시": b["표시"], "영업비용총액": b["영업비용총액"]}
        if b["표시"] == "단일":
            r["주의"] = ("단일 표시 — 판관비 칸은 %s" % (
                "영업비용 총액(판관비 아님)" if 단일표시 != "안붓기" else "비움"))
        if r["매출"] and r["영업이익"] is not None:
            r["영업이익률"] = round(r["영업이익"] / r["매출"], 4)
        # **해마다 항등식** — 매출 − 매출원가 − 판관비 = 영업이익. 예: 영업비용이
        # 부호가 뒤집혀 오면 회전일수가 음수로 나간다. 어긋난 해는 범위 산정(회전일수 · 국면)에서 빼라고 표시한다.
        매, 원, 판, 영 = r["매출"], r["매출원가"], r["판관비"], r["영업이익"]
        if None in (매, 판, 영) or not 매:
            r["항등식"] = "재료 없음"
        elif abs(매 - (원 or 0.0) - 판 - 영) <= max(1.0, abs(매) * 0.001):
            r["항등식"] = "일치"
        elif abs(매 - (원 or 0.0) + 판 - 영) <= max(1.0, abs(매) * 0.001) and 판 < 0:
            r["항등식"] = "불일치 — 판관비(영업비용) 부호 반전(크기로 읽으면 맞는다)"
        elif 원 is not None and abs(매 + 원 - abs(판) - 영) <= max(1.0, abs(매) * 0.001) and 원 < 0:
            r["항등식"] = "불일치 — 매출원가 부호 반전(크기로 읽으면 맞는다)"
        else:
            r["항등식"] = "불일치 — 차 %s" % "{:,.0f}".format(매 - (원 or 0.0) - 판 - 영)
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
    for a, b in zip(줄, 줄[1:]):
        if a["매출"] and b["매출"] and a["매출"] > 0 and b["매출"] > 0:
            배 = b["매출"] / a["매출"]
            if 배 > 3.0 or 배 < 1 / 3.0:
                단절.append({"해": "%d→%d" % (a["사업연도"], b["사업연도"]), "매출배수": round(배, 2),
                           "의심": ("%d 이 부분 연도(설립 · 분할 직후)일 수 있다" % a["사업연도"]) if 배 > 3.0
                           else ("%d 에 사업 처분 · 분할이 있었을 수 있다" % b["사업연도"])})
    어긋난해 = [r["사업연도"] for r in 줄 if str(r.get("항등식", "")).startswith("불일치")]
    return {"시계열": 줄, "부호전환": 전환, "부호전환횟수": len(전환), "단일표시": 단일표시,
            "항등식_어긋난해": 어긋난해, "구조단절후보": 단절}


def 폴더조립(raw, 기준일, 별도=False, 입력=None, 단일표시=단일표시기본, 해수=2):
    """`raw` 폴더(받아 둔 `_raw/`)만 읽어 조립한다. 파일을 쓰지 않는다 — 결과 dict 를 낸다.
    해수 = 실적 회계연도 열의 수(기본 2 · 템플릿 `기간.실적연도수` 와 맞춘다). 셋째 해부터는 앵커 시계열의 그 해 사업보고서(잔액 당기말 ·
    손익 연간)만 읽는다 — 반기보고서의 전기 · 전전기 비교 칸은 둘째 · 첫째 해에만 있다."""
    구분 = "별도" if 별도 else "연결"
    후보 = sorted(glob.glob(os.path.join(raw, "dart_재무_%s_*.json" % 구분)))
    길 = 입력 or (후보[-1] if 후보 else None)
    if not 길 or not os.path.exists(길):
        raise SystemExit("%s/dart_재무_%s_*.json 이 없습니다 — dart_fetch.py 를 먼저 도십시오"
                         % (raw, 구분))

    d = json.loads(io.open(길, encoding="utf-8").read())
    항목 = _옛접두고침(d.get("list") or [])

    # ── 연간 손익 두 해는 **앵커 시계열**에서 받는다 ─────────────────────
    # 반기보고서의 손익에는 전기 연간 값이 없다(frmtrm_amount=None,
    # frmtrm_add_amount 는 전년 **동반기**다). 앵커의 각 해 `list` 가 그 해
    # 사업보고서 전체 재무제표라 거기서 연간 값을 받는다 — 새로 조회하지 않는다.
    앵커길 = os.path.join(raw, "dart_앵커시계열.json")
    연간 = {}
    # **별도 모드에서는 앵커를 섞지 않는다.** 앵커 시계열은 연결 기준이라 별도 열에
    # 연결 연간을 채우면 **두 회사가 한 표에 섞인다** — 예:
    # 별도 조립의 매출이 연결 값으로 찍힌다.
    # 별도 연간 손익은 사업보고서의 별도 재무제표에서 와야 한다 — 없으면 비운다.
    if 별도:
        앵커길 = ""
    보탠 = {}                                   # `이력판정.py --앵커에보태기` 가 보탠 해(신고서 · 분할회사 주석)
    if 앵커길 and os.path.exists(앵커길):
        try:
            앵 = json.loads(io.open(앵커길, encoding="utf-8").read())
            for h in (앵.get("해") or []):
                연간[int(h.get("사업연도") or 0)] = _옛접두고침(h.get("list") or [])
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
    앞해들 = 해들[:-2]                      # 셋째 해부터(앵커 사업보고서만)
    해들 = 해들[-2:]

    # ── 연간 열은 뒤 해 사업보고서의 전기 비교값(재분류 반영)을 먼저 쓴다 ──────────
    # 옛 사업보고서는 옛 태그(`dart_Other…` · 표준계정코드 없음 · 이름과 어긋난 태그)와 음수 영업비용으로
    # 행이 대량으로 비거나 잘못 실리고, 단기차입금 줄이 유동성장기차입금을 품기도 한다. 뒤 해 보고서의 비교값은 새 태그로 줄을 나눠 다시 낸다.
    # 재무제표 단위(재무상태표 · 손익 · 현금흐름)로 고른다(줄마다 섞으면 재분류된 줄이 두 번 실린다). 13번 행 값이 반올림 안에서 같으면 원 보고서로 둔다
    비교 = _뒤해비교(연간)

    def 열원천짓기(뒤해, 비=None):
        def 목(y):
            쓸 = 비교 if 비 is None else 비
            return 쓸[y][0] if (뒤해 and y in 쓸) else 연간.get(y)
        return [([(목(y), "thstrm_amount")], (목(y), "thstrm_amount", None)) for y in 앞해들] + [
            # (잔액 원천들, 흐름 원천), 잔액은 앞에서부터 본다, 흐름은 (항목들, 칸, 폴백칸)
            # **반기보고서의 BS 에는 전전기말이 없다**(bfefrmtrm 이 빈다), 첫 열의
            # 잔액도 앵커 그 해(사업보고서)의 당기말에서 받는다
            ([(목(해들[0]), "thstrm_amount"), (항목, "bfefrmtrm_amount")],
             (목(해들[0]), "thstrm_amount", None)),
            # **둘째 열도 사업보고서 당기말이 먼저다** (45행 사채 직전 회계연도 빈칸),
            # 반기 전기말 비교(frmtrm)에는 줄이 빠진 계정이 있다. 거기 없는 행만 반기 frmtrm 으로 메운다.
            ([(목(해들[1]), "thstrm_amount"), (항목, "frmtrm_amount")],
             (목(해들[1]), "thstrm_amount", None)),
            # **반기 함정**, 손익·CF 는 누계(add)를 먼저 보고, 연차라 add 가 비면
            # thstrm 으로 떨어진다
            ([(항목, "thstrm_amount")], (항목, "thstrm_add_amount", "thstrm_amount")),
        ]
    열이름 = ["FY%d" % y for y in 앞해들] + ["FY%d" % 해들[0], "FY%d" % 해들[1], "당기"]
    연해 = list(앞해들) + list(해들)
    잘게 = {}
    묶음경고 = []
    if 비교:
        원o, 뒤o = 조립(열원천짓기(False), 단일표시, 열이름), 조립(열원천짓기(True), 단일표시, 열이름)
        되돌릴 = _뒤해되돌림(비교, 원o["원천"], 뒤o["원천"], 연해 + [None])
        # 뒤 해 비교값이 원 보고서보다 줄을 덜 나눴으면(묶어 표시) 원 보고서를 둔다.
        # 예: 단기금융상품을 기타금융자산에, 단기차입금 · 유동성장기차입금을 「차입금」 하나로 묶어
        # 8 · 37 이 비고 13 · 38 이 부푼다. 원 보고서 줄 수가 더 많으면 원 보고서, 같거나 적으면 뒤 해 비교값(새 태그 · 재분류 반영)
        for y in list(비교):
            for 묶 in 비교[y][1]:
                if (y, 묶) in 되돌릴 or "전기 비교값" not in 비교[y][1][묶]:
                    continue
                n원, n뒤 = _잘게(연간, y, 묶)
                if n원 <= n뒤:
                    continue
                if y not in 연해:                     # 13번 열이 아닌 해(앵커만)는 줄 수로만 고른다
                    되돌릴.add((y, 묶))
                    continue
                # 줄 수만 보지 않는다. 뒤 해가 줄을 묶으면서 오류 수정 재작성(K-IFRS 1008)까지 했으면 원 보고서로 두면 재작성 값을 버린다.
                # 총계 · 소계가 허용폭 안에서 같을 때만 원 보고서로 두고, 다르면 뒤 해 비교값을 쓰고 경고한다
                폭 = (비교[y][3] or {}).get(묶) or 1.0
                다른총계 = _총계다름(원o, 뒤o, 연해.index(y), 묶, 폭)
                if 다른총계:
                    묶음경고.append("**FY%d %s: 뒤 해 비교값이 줄을 묶었지만(원 보고서 %d줄 · 뒤 해 %d줄) 총계도 다릅니다(%s)**. 재작성(오류 수정 · 재분류)일 수 있어 "
                                  "뒤 해 비교값을 썼습니다. 묶인 줄(8 · 13 · 37 · 38 따위)은 원 보고서와 주석으로 다시 가르십시오"
                                  % (y, 묶, n원, n뒤, " · ".join(다른총계[:4])))
                    continue
                되돌릴.add((y, 묶))
                잘게["FY%d %s" % (y, 묶)] = "원 보고서 %d줄 · 뒤 해 비교값 %d줄, 총계 같음" % (n원, n뒤)
        if 되돌릴:
            비교 = _뒤해비교(연간, 되돌릴=되돌릴)
    열원천 = 열원천짓기(True)
    out = 조립(열원천, 단일표시, 열이름)
    out["열출처"] = {}
    for y in 연해:
        if y in 비교:
            out["열출처"]["FY%d" % y] = dict(비교[y][1])
        elif 연간.get(y):
            out["열출처"]["FY%d" % y] = {묶: "%s 당기" % _보고서표지(연간[y], y) for 묶, _s in _비교묶음}
    out["열출처"]["당기"] = {묶: "기준일 보고서 당기%s" % (" 누계" if 묶 != "재무상태표" else "말") for 묶, _s in _비교묶음}
    재분류 = []
    if any(y in 비교 for y in 연해):
        원 = 조립(열원천짓기(False), 단일표시, 열이름)["원천"]
        for i, y in enumerate(연해):
            if y not in 비교:
                continue
            for k in sorted(set(out["원천"]) | set(원), key=lambda x: int(x) if x.isdigit() else 9999):
                a, b = (원.get(k) or [None] * len(열이름))[i], (out["원천"].get(k) or [None] * len(열이름))[i]
                if a == b or (a is not None and b is not None and abs(a - b) < 1):
                    continue
                재분류.append({"번호": k, "열": "FY%d" % y, "원보고서값": a, "쓴값": b, "쓴보고서": 비교[y][1].get(_행묶음(k))})
    out["재분류"] = 재분류
    out["경고"] = list(out.get("경고") or []) + 묶음경고
    # ── 중단영업 재표시 ─────────────────────────────────
    # 중단영업이 생기면 뒤 해 보고서가 앞 해 손익을 계속영업 기준으로 다시 낸다. 열마다 원 보고서 · 뒤 해 비교값을 따로 고르므로
    # 한 열은 중단 사업을 품고 이웃 열은 빼는 식으로 기준이 갈릴 수 있다. 고른 손익 원천에 금액 있는 중단영업 줄이 있으면 경고한다
    중단 = []
    for i, (_잔, (흐항목, 흐칸, 흐폴백)) in enumerate(열원천):
        for it in 흐항목 or []:
            if (it.get("sj_div") or "").strip() not in ("IS", "CIS"):
                continue
            nm, tid = (it.get("account_nm") or ""), (it.get("account_id") or "")
            if not ("중단" in nm or "Discontinued" in tid) or "PerShare" in tid or "주당" in nm:
                continue
            v = _금액(it, 흐칸)
            if v is None and 흐폴백:
                v = _금액(it, 흐폴백)
            if v:
                중단.append("%s 「%s」 %s" % (열이름[i], nm.strip(), "{:,.0f}".format(v)))
                break
    for 열, 글들 in (out.get("재분류줄") or {}).items():
        for 묶, 줄들 in (글들 or {}).items():
            if 묶 == "손익" and any("중단" in x for x in 줄들 or []):
                중단.append("%s 뒤 해 비교값에서 중단영업 줄이 바뀜" % 열)
    if 중단:
        out["중단영업"] = 중단
        out["경고"].append("**손익에 중단영업 줄이 있습니다**: %s. 열마다 계속영업 범위가 다를 수 있습니다(중단영업 재표시 · 연결 범위 변경). "
                          "실적 열의 매출 · 영업이익이 같은 사업 범위인지 `열출처` 와 주석으로 맞추고, 끊긴 해는 범위 산정에서 빼십시오" % " · ".join(중단[:6]))
    if 잘게:
        out["원보고서유지"] = 잘게
        out["주의"].append("**뒤 해 비교값이 줄을 묶어 표시해 원 보고서를 그대로 둔 재무제표가 있습니다**: %s. 재분류 차이는 `재분류줄` 을 보십시오"
                          % " · ".join("%s(%s)" % (k, v) for k, v in 잘게.items()))
    out["재분류줄"] = {"FY%d" % y: 비교[y][2] for y in 연해 if y in 비교}
    if 재분류:
        out["주의"].append(
            "**뒤 해 사업보고서의 전기 비교값(재분류 반영)을 연간 열에 두었습니다**: 원 보고서 값과 차이 난 칸 %d곳: %s. 어느 보고서 값을 썼는지는 `열출처` · `재분류` 에 있습니다"
            % (len(재분류), " · ".join("%s %s %s 에서 %s" % (x["번호"], x["열"], "{:,.0f}".format(x["원보고서값"]) if x["원보고서값"] is not None else "없음",
                                                       "{:,.0f}".format(x["쓴값"]) if x["쓴값"] is not None else "없음") for x in 재분류[:6])))
    out["열설명"] = (["FY%d(잔액 · 손익 모두 %s)" % (y, "뒤 해 사업보고서 전기 비교값" if y in 비교 else "앵커 그 해 사업보고서") for y in 앞해들] +
                  ["FY%d(잔액 %s · 손익 %s)" % (해들[0], "뒤 해 사업보고서 전기말 비교값" if 해들[0] in 비교 else "사업보고서 기말",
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

    if 연간 and not 별도:
        out["앵커"] = 앵커네줄(앵커연간, 단일표시)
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
                "그 해는 회전일수 · 국면 · 상하한 범위 산정에서 빼십시오(부호 반전이면 크기로 읽으면 맞습니다)"
                % (len(앵["항등식_어긋난해"]), " · ".join("%d %s" % (r["사업연도"], r["항등식"][6:])
                                                     for r in 앵["시계열"] if r["사업연도"] in 앵["항등식_어긋난해"])))
        if 앵.get("구조단절후보"):
            out["주의"].append(
                "**앵커에 구조 단절 후보가 %d곳 있습니다** — %s. 앵커 표를 구조 블록으로 끊을지 정하십시오"
                "(분할 · 합병 · 부분 연도는 회전일수와 이익률 범위를 오염시킵니다)"
                % (len(앵["구조단절후보"]), " · ".join("%s 매출 %.2f배(%s)" % (x["해"], x["매출배수"], x["의심"])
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
    # ── 전년 동기 누계(손익 흐름 줄). 기준일 열이 누계(반기 · 분기 · 9개월)면 반기보고서의 `frmtrm_add_amount` 가 전년 같은 기간의
    # 누계다(새로 조회하지 않는다 — 같은 응답). 잔여 기간 열을 「전년 동기 × (1 + g)」로 잡는 길(`잔여기간.py --경로 전년동기`)의 재료다.
    # 연차 보고서(기준일 = 결산일)면 그 칸이 없어 비운다. 값은 원(이 파일의 다른 줄과 같은 단위)
    # N6-b — **1분기 보고서(11013)는 누계 = 3개월이라 `frmtrm_add_amount` 가 비는 응답이 있다.** 그때만 `frmtrm_amount`(전년 1분기 3개월
    # = 전년 1분기 누계)로 떨어진다. 반기(11012) · 3분기(11014)는 frmtrm_amount 가 전년 그 분기 3개월이라 누계가 아니므로 폴백하지 않는다.
    보고서코드 = (re.search(r"_(1101[1-4])\.json$", os.path.basename(길)) or [None, None])[1]
    일분기 = 보고서코드 == "11013" or (보고서코드 is None and 기준일[5:7] == "03")
    try:
        전 = 조립([([(None, "frmtrm_amount")], (항목, "frmtrm_add_amount", "frmtrm_amount" if 일분기 else None))], 단일표시, ["전년동기"])   # 잔액 원천 없음 — 흐름 줄만 선다
        전년 = {k: v[0] for k, v in (전.get("원천") or {}).items() if isinstance(v, list) and v and v[0] is not None}
        전년.update({k: v[0] for k, v in (전.get("검산행") or {}).items() if isinstance(v, list) and v and v[0] is not None and k not in 전년})
    except Exception:                                          # noqa: BLE001
        전년 = {}
    if 전년:
        out["전년동기"] = {"설명": "기준일 누계 열의 전년 같은 기간 누계(%s — 손익 흐름 줄만 · 원)" % (
                           "1분기보고서 frmtrm_add_amount, 비면 frmtrm_amount(전년 1분기 3개월 = 누계 — N6-b)" if 일분기 else "반기 · 분기보고서 frmtrm_add_amount"),
                       "보고서코드": 보고서코드,
                       "원천": {k: 전년[k] for k in sorted(전년, key=lambda x: int(x) if x.isdigit() else 9999)}}
    out["원본"] = os.path.basename(길)
    통화들 = {("%s" % (x.get("currency") or "")).strip() for x in 항목 if isinstance(x, dict) and x.get("currency")}
    if len(통화들) == 1:
        out["단위"] = 통화들.pop()          # 값은 그 통화의 기본 단위(KRW 면 원). 원천붓기.py 가 13번으로 옮길 때 읽는다
    out["기준일"] = 기준일
    out["기준"] = 구분
    return out


경고종료 = 4          # 조립은 끝났고 `경고` 가 있다(원천_조립.json 을 썼다). 회차실행은 이 코드와 새로 쓴 산출의 `경고` 를 함께 볼 때만 발견으로 받는다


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
                    help="실적 회계연도 열의 수(기본 2) — 가정 템플릿의 기간.실적연도수(기본 3)와 맞춘다. 셋째 해부터는 앵커 시계열의 사업보고서로 채운다")
    ap.add_argument("--단일표시", default=단일표시기본, choices=sorted(단일표시경로),
                    help="영업수익/영업비용 단일 표시 회사의 63·65 처리 경로. " +
                         " / ".join("%s: %s" % (k, v[:40]) for k, v in 단일표시경로.items()))
    a = ap.parse_args()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 기준일인자 as _기인                                  # noqa: PLC0415 — 날짜 둘
    a.기준일 = _기인.풀기(a.기준일, a.가정, _기인.재무, 인자="--기준일")
    a.평가기준일 = _기인.풀기(a.평가기준일, a.가정, _기인.평가, 인자="--평가기준일")
    if not a.기준일:
        ap.error("--기준일(재무기준일) 또는 --가정 이 있어야 합니다")

    raw = a.원천폴더
    # ── 번호↔방 대조 — 하드코딩한 고유번호가 다른 회사
    # (같은 그룹의 지주사 따위)를 받으면 매출이 몇 배로 보인다. 방 폴더명이 종목코드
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

    out = 폴더조립(raw, a.기준일, a.별도, a.입력, a.단일표시, a.해수)
    out["재무기준일"] = out.get("기준일") or a.기준일                  # 「기준일」 은 지금 뜻 그대로 재무기준일 F
    if a.평가기준일:
        out["평가기준일"] = a.평가기준일

    dst = a.출력 or os.path.join(raw, "원천_조립.json")
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    io.open(dst, "w", encoding="utf-8").write(
        json.dumps(out, ensure_ascii=False, indent=1))

    def 쉼표(v):
        return "{:,.0f}".format(v) if v is not None else "—"

    print("원본 %s (%s)" % (out["원본"], out["기준"]))
    print()
    for 행 in sorted((int(k) for k in out["원천"]), key=int):
        셋 = out["원천"][str(행)]
        print(("%3d %-20s " + " ".join(["%18s"] * len(셋)) + "  %s")              # 열 수는 --해수 + 1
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
        print("  !! 경고 %d건: 13번에 실리지 않은 줄이 있다(이자부부채 · 매입채무 성격의 큰 줄, 이중 계상 의심, 구획 자동 배치 뒤 소계 어긋남)" % len(out["경고"]))
        for s in out["경고"]:
            print("  !! %s" % s)
    if out["빈필수"]:
        print()
        print("  ★ **꼭 있어야 하는데 빈 행** — %s"
              % " · ".join("%d %s" % (r, 행이름.get(r, "?")) for r in out["빈필수"]))
        print("     계정명을 가정하지 말고 원본 JSON 의 계정 목록을 훑으십시오. "
              "**비슷한 값으로 메우지 않습니다.**")
    print()
    print("저장: %s" % dst)
    if out.get("경고"):
        # 진행판의 끝줄이 이 줄이다(회차실행 · 끝줄). 경고 수와 첫 경고를 한 줄로 남긴다
        첫 = re.sub(r"\*\*", "", out["경고"][0])
        print("경고 %d건: %s" % (len(out["경고"]), 첫[:160]))
        sys.exit(경고종료)                                     # 발견(경고). 1 은 처리 안 된 오류 · sys.exit(글)과 겹쳐 따로 둔다


if __name__ == "__main__":
    main()
