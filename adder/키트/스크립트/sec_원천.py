# -*- coding: utf-8 -*-
"""미국 종목 **원천(13번) 조립** — 이미 받아 둔 `_raw/companyfacts.json` 한 파일만 읽는다.

**왜 만들었나.** 국내는 `dart_fs_all.py` 가 원천을 조립하는데 미국은 그 짝이 없어
**회차마다 태그 표를 손으로 다시 짰다.** 그래서 같은 실수가 되풀이된다 — 실측(UBER):
`PropertyPlantAndEquipmentNet` 이 2024-09-30 에서 끊기고 그 뒤로는
`PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAsset…` 로 갈아탔는데, 그것을 모르면
**유형자산이 통째로 빈 채로 회차가 돈다.** 상각률(156행)의 밑값이 그 행이다.

조문이 지키라는 것을 코드가 지키게 한다.
  · **태그 이름을 가정하지 않는다** — 후보를 여럿 두고 짧은 이름도 훑는다
  · **못 찾은 것을 비슷한 값으로 메우지 않는다** — 비우고 그 행 이름을 낸다
  · **미국은 리스가 넷이다** — 운용·금융이 각각 유동·비유동. 둘만 가져오면 절반이 빠진다
  · **자본은 비지배지분 포함 여부를 밝힌다**
  · **회사가 태그를 갈아타면 이어 붙인다** — sec_앵커 와 같은 규칙(겹치는 날의 값이
    맞을 때만 잇는다). 뜻이 다른 태그로 빈 날을 메우면 시계열이 거짓이 된다

사용:
    python 스크립트/sec_원천.py --기준일 2026-06-30
    python 스크립트/sec_원천.py --기준일 2026-06-30 --결산월 12 --반기

산출: `_raw/원천_조립.json`: `{"원천": {행: [D,E,F…]}, "태그": …, "못찾음": […], "미배분": […]}`(열 수는 `--해수`)
"""
from __future__ import annotations

import argparse
import datetime
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "_raw")

# ── 13번 행 → 태그 후보 ────────────────────────────────────────────
# `합산` 이 True 면 **후보를 다 더한다**(리스처럼 갈려 있는 행). False 면 **먼저 맞는
# 하나만** 쓴다(같은 뜻의 다른 이름). 이 구분을 틀리면 이중계상이 되거나 절반이 빠진다.
잔액표 = {
    7:  (False, ("CashAndCashEquivalentsAtCarryingValue",)),
    # OtherShortTermInvestments · MarketableSecurities(KO): 재무상태표 「Short-term investments」 231 · 「Marketable securities」
    #   2,910 을 이 이름으로만 내서 8 · 9 가 비었다. MarketableSecurities 는 유동 · 비유동을 함께 담을 수 있는 이름이라 마지막에 두고, 그 열에 비유동
    #   시장성 태그가 따로 있으면 조립 끝에서 물음을 세운다(문턱 시장성비유동태그)
    8:  (False, ("ShortTermInvestments", "OtherShortTermInvestments")),
    9:  (False, ("MarketableSecuritiesCurrent",
                 "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "MarketableSecurities")),
    # AccountsNotesAndLoansReceivableNetCurrent — 구표준을 계속 쓰는 회사가 있다
    # (실측: MCD 2,485M 이 이 태그뿐이라 10행이 비었다).
    10: (False, ("AccountsReceivableNetCurrent", "ReceivablesNetCurrent",
                 "AccountsReceivableNet", "AccountsNotesAndLoansReceivableNetCurrent",
                 "OtherReceivablesNetCurrent")),
    # 수주업(항공기 등)은 재고를 「선수금·중도금 차감」 이름의 긴 태그로 낸다 —
    # 실측(BA): InventoryNet 이 없고 아래 둘째 태그만 있어 재고 88.4B 가 통째로
    # 빠졌고, 기초 재고 0 에서 375일치를 새로 쌓는 가짜 WC 유출로 세 시나리오가
    # 전부 음수가 됐다.
    # InventoryFinishedGoodsNetOfReserves — 완제품만 내는 브랜드 소비재(실측: NKE
    # 7.5B 가 이 태그뿐이라 11행이 비었다).
    11: (False, ("InventoryNet",
                 "InventoryNetOfAllowancesCustomerAdvancesAndProgressBillings",
                 "InventoryFinishedGoodsNetOfReserves")),
    14: (False, ("OtherReceivablesNetCurrent",)),
    # `OtherAssetsCurrent` 는 15(기타유동자산 — 운전자본)다. 미국 공시의 「Other current assets」 는 선급 · 기타 영업 자산이다.
    # 옛 판은 13(기타금융자산 — 비영업)에 두어 운전자본에서 빠지고 비영업자산이 그만큼 부풀었다(2026-11-05 U-02).
    # 선급 · 기타 합계 태그가 없는 열은 선급비용 태그로 대신한다(`_빈자리대체` — 같은 줄의 다른 이름이라 합산 목록에 두지 않는다.
    # 이 표를 태그마다 더해 읽는 도구가 있어 둘을 나란히 두면 선급비용이 두 번 센다). 13 에 따로 두던 때와 합계는 같다.
    15: (True,  ("PrepaidExpenseAndOtherAssetsCurrent", "OtherAssetsCurrent")),
    # **유형자산 — 회사가 갈아타는 대표 자리.** 금융리스 사용권을 합친 태그를 쓰면
    # 그 값에 금융리스 ROU 가 이미 들어 있다. 19행(사용권자산)에는 **운용리스만** 담아야
    # 이중계상이 안 된다. 아래 `_리스겹침` 이 그 판정을 하고 결과에 적는다.
    17: (False, ("PropertyPlantAndEquipmentNet",
                 "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAsset"
                 "AfterAccumulatedDepreciationAndAmortization",
                 "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetNet")),
    18: (False, ("IntangibleAssetsNetExcludingGoodwill",
                 "FiniteLivedIntangibleAssetsNet")),
    19: (True,  ("OperatingLeaseRightOfUseAsset", "FinanceLeaseRightOfUseAsset")),
    20: (False, ("EquityMethodInvestments",)),
    21: (False, ("RealEstateInvestmentPropertyNet",)),
    24: (False, ("Goodwill",)),
    27: (False, ("AvailableForSaleSecuritiesDebtSecuritiesNoncurrent",)),
    28: (False, ("EquitySecuritiesFvNiNoncurrent", "EquitySecuritiesFvNiCurrentAndNoncurrent")),
    # 전략적 투자(비상장 지분 등) — 실측(CRM): `OtherLongTermInvestments` 4.9B→11.3B(자산의 10%)가
    # 매핑이 없어 통째로 빠졌다. 13번 29행(기타금융자산 비유동)이 그 자리다.
    29: (False, ("OtherLongTermInvestments",)),
    30: (False, ("OtherReceivablesNetNoncurrent",)),
    31: (False, ("OtherAssetsNoncurrent",)),
    33: (False, ("Assets",)),
    # `AccountsPayableAndOtherAccruedLiabilitiesCurrent` — 실측(CRM): 이 한 줄로만 내서 34행이
    # 필수 빈 행(★)으로 남았다(6.7B~8.3B).
    34: (False, ("AccountsPayableCurrent",
                 "AccountsPayableAndAccruedLiabilitiesCurrent",
                 "AccountsPayableAndOtherAccruedLiabilitiesCurrent",
                 "AccountsPayableAndAccruedLiabilitiesCurrentAndNoncurrent")),
    35: (False, ("AccruedLiabilitiesCurrent",)),
    36: (False, ("OtherAccountsPayableAndAccruedLiabilities",)),
    37: (False, ("ShortTermBorrowings", "OtherShortTermBorrowings",
                 "CommercialPaper")),
    # 38 유동성장기부채: 대표 태그 하나. 그 열에 값이 없을 때 차례로 볼 대체 태그(DebtCurrent 등)는 `sec_원천문턱.json` 「유동차입대체태그」 에 둔다
    #   (ADBE: 재무상태표 「Debt, current portion」 1,597M 이 DebtCurrent 로만 태그돼 9M26A 38 이 비었다)
    38: (False, ("LongTermDebtCurrent",)),
    39: (True,  ("OperatingLeaseLiabilityCurrent", "FinanceLeaseLiabilityCurrent")),
    40: (False, ("AccruedLiabilitiesCurrentAndNoncurrent",)),
    # 계약부채(고객 선수금)를 합산한다 — 실측(BA): 선수금 64.1B 가 재고 88.4B 의
    # 반대편인데 43 에 안 실려 순 WC 가 두 배 넘게 과대했다. 둘은 배타 계정이라
    # 합산해도 이중계상이 없다. 43 은 엔진 9번 기타 WC(w13)에 음수로 들어간다.
    43: (True,  ("OtherLiabilitiesCurrent", "ContractWithCustomerLiabilityCurrent")),
    # LongTermDebtAndCapitalLeaseObligations(KO): FY2024 부터 장기부채를 이 이름(금융리스 포함 비유동)으로만 내서
    #   45 가 FY2024A~9M26A 비었다(9M26A 36,623). LongTermDebt(유동 몫을 품는 총액)보다 앞에 둔다. 유동 몫(…Current)은 문턱 유동차입대체태그
    45: (False, ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "LongTermDebt")),
    46: (False, ("SecuredDebt",)),
    47: (True,  ("OperatingLeaseLiabilityNoncurrent", "FinanceLeaseLiabilityNoncurrent")),
    48: (False, ("DefinedBenefitPensionPlanLiabilitiesNoncurrent",)),
    53: (False, ("OtherLiabilitiesNoncurrent",)),
    55: (False, ("Liabilities",)),
    56: (False, ("StockholdersEquity",)),
    57: (False, ("MinorityInterest", "MinorityInterestInPreferredUnitHolders")),
}

흐름표 = {
    62: (False, ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax",
                 "RevenueFromContractWithCustomerIncludingAssessedTax",
                 "SalesRevenueNet")),
    63: (False, ("CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold",
                 "CostOfServices",
                 "CostOfRevenueExcludingDepreciationDepletionAndAmortization",
                 "CostOfGoodsAndServiceExcludingDepreciationDepletionAndAmortization")),
    # **판관비는 미국에서 여러 줄로 갈린다** — SG&A · R&D · S&M 을 따로 낸다. 합산한다.
    # R&D 는 변형 태그로 갈아타는 회사가 있다 — 실측: LLY 가 표준 태그를 2023-06
    # 에서 끊고 Excluding… 변형으로 전환(PFE 는 처음부터 변형만). 그 변형이 빠지면
    # 산술 폴백 66 이 R&D 만큼 부풀어 OPM 52%(PFE)·66%(LLY)가 나온다. 같은 기간에
    # 둘을 겹쳐 내는 회사는 관측 42곳에서 없었다(AMD 의 변형은 2010~12 유물).
    65: (True,  ("SellingGeneralAndAdministrativeExpense",
                 "GeneralAndAdministrativeExpense", "SellingAndMarketingExpense",
                 "ResearchAndDevelopmentExpense",
                 "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost")),
    66: (False, ("OperatingIncomeLoss",)),
    71: (False, ("IncomeLossFromContinuingOperationsBeforeIncomeTaxes"
                 "ExtraordinaryItemsNoncontrollingInterest",
                 "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterest"
                 "AndIncomeLossFromEquityMethodInvestments")),
    72: (False, ("IncomeTaxExpenseBenefit",)),
    # 영업외 · 순이익 · 이자비용 · 현금흐름 소계. 행 뜻은 한국판 dart_원천 의 같은 행과 같다:
    #   67 금융수익 · 68 금융비용 · 69 지분법손익 · 70 기타영업외손익 · 74 지배기업소유주 귀속 순이익 · 75 이자비용(단독)
    #   · 79 영업활동현금흐름 · 82 투자활동현금흐름 · 83 재무활동현금흐름. 73(당기순이익)은 스캐폴드 수식(71 − 72)이라 두지 않는다.
    #   부호는 공시 그대로다(비용 태그는 양수, 지분법 · 기타 손익은 이익이 양수, 투자 · 재무 현금흐름은 유출이 음수).
    #   이자 순액 태그(InterestIncomeExpenseNonoperatingNet 등)는 67 · 68 어느 쪽에도 그대로 넣지 않는다(아래 「이자 순액」 셈만)
    67: (False, ("InvestmentIncomeInterest", "InvestmentIncomeInterestAndDividend", "InterestIncomeOther",
                 "InterestAndOtherIncome")),
    68: (False, ("InterestExpenseNonoperating", "InterestExpense", "InterestAndDebtExpense", "InterestExpenseDebt")),
    69: (False, ("IncomeLossFromEquityMethodInvestments",)),
    70: (False, ("OtherNonoperatingIncomeExpense",)),
    74: (False, ("NetIncomeLoss",)),
    75: (False, ("InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt", "InterestAndDebtExpense")),
    # DepreciationAndAmortization 도 표준이다 — 실측(V): 이 태그만 있어 77 이 비었다.
    77: (False, ("DepreciationDepletionAndAmortization",
                 "DepreciationAmortizationAndAccretionNet",
                 "DepreciationAndAmortization", "Depreciation")),
    78: (False, ("AmortizationOfIntangibleAssets",)),
    80: (False, ("PaymentsToAcquirePropertyPlantAndEquipment",
                 "PaymentsToAcquireProductiveAssets",
                 "PaymentsToAcquireOtherPropertyPlantAndEquipment",
                 "PaymentsToAcquireCommercialRealEstate")),
    81: (False, ("PaymentsToAcquireIntangibleAssets",)),
    79: (False, ("NetCashProvidedByUsedInOperatingActivities",
                 "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations")),
    82: (False, ("NetCashProvidedByUsedInInvestingActivities",
                 "NetCashProvidedByUsedInInvestingActivitiesContinuingOperations")),
    83: (False, ("NetCashProvidedByUsedInFinancingActivities",
                 "NetCashProvidedByUsedInFinancingActivitiesContinuingOperations")),
}

# ── 20-F(IFRS) 폴백 표 — us-gaap 에서 못 찾은 행만 이 표로 다시 찾는다 ──────
# 실측(TSM): 외국 발행인은 `ifrs-full` 네임스페이스만 있다. 국내 dart_원천 과
# 같은 태그 체계라 표도 같은 계열이다.
IFRS잔액표 = {
    7:  (False, ("CashAndCashEquivalents",)),
    10: (False, ("TradeAndOtherCurrentReceivables", "CurrentTradeReceivables",
                 "TradeReceivables")),
    11: (False, ("Inventories",)),
    17: (False, ("PropertyPlantAndEquipment",)),
    18: (False, ("IntangibleAssetsOtherThanGoodwill", "IntangibleAssetsAndGoodwill")),
    19: (False, ("RightofuseAssets",)),
    20: (False, ("InvestmentsInAssociatesAccountedForUsingEquityMethod",
                 "InvestmentAccountedForUsingEquityMethod")),
    24: (False, ("Goodwill",)),
    33: (False, ("Assets",)),
    34: (False, ("TradeAndOtherCurrentPayables", "TradeAndOtherCurrentPayablesToTradeSuppliers")),
    37: (False, ("ShorttermBorrowings", "CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings")),
    # 38 유동성장기부채 — IFRS 발행인의 1년 안에 갚을 장기차입 · 사채(이자부부채). 표에 없어 통째로 빠졌다(2026-10-24 W13 · TSM 20-F 1,369억 대만달러).
    # 합계 태그를 먼저(사채 + 은행차입의 유동 몫) — 부분 태그(사채만)는 합계가 없을 때만
    38: (False, ("CurrentPortionOfLongtermBorrowings", "CurrentPortionOfNoncurrentBorrowings",
                 "CurrentBondsIssuedAndCurrentPortionOfNoncurrentBondsIssued")),
    39: (True,  ("CurrentLeaseLiabilities",)),
    45: (False, ("NoncurrentPortionOfNoncurrentBondsIssued", "BondsIssued")),
    46: (False, ("LongtermBorrowings", "NoncurrentPortionOfNoncurrentLoansReceived")),
    47: (True,  ("NoncurrentLeaseLiabilities",)),
    55: (False, ("Liabilities",)),
    56: (False, ("Equity", "EquityAttributableToOwnersOfParent")),
    57: (False, ("NoncontrollingInterests",)),
}
IFRS흐름표 = {
    62: (False, ("Revenue", "RevenueFromContractsWithCustomers")),
    63: (False, ("CostOfSales",)),
    65: (True,  ("SellingGeneralAndAdministrativeExpense", "AdministrativeExpense",
                 "SellingExpense", "ResearchAndDevelopmentExpense")),
    66: (False, ("ProfitLossFromOperatingActivities",)),
    71: (False, ("ProfitLossBeforeTax",)),
    72: (False, ("IncomeTaxExpenseContinuingOperations",)),
    67: (False, ("FinanceIncome",)),
    68: (False, ("FinanceCosts",)),
    69: (False, ("ShareOfProfitLossOfAssociatesAndJointVenturesAccountedForUsingEquityMethod",)),
    74: (False, ("ProfitLossAttributableToOwnersOfParent",)),
    75: (False, ("InterestExpense",)),
    79: (False, ("CashFlowsFromUsedInOperatingActivities",)),
    82: (False, ("CashFlowsFromUsedInInvestingActivities",)),
    83: (False, ("CashFlowsFromUsedInFinancingActivities",)),
    77: (False, ("DepreciationExpense", "DepreciationAndAmortisationExpense")),
    78: (False, ("AmortisationExpense", "AmortisationIntangibleAssetsOtherThanGoodwill")),
    80: (False, ("PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities",)),
    81: (False, ("PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities",)),
}


def 통화감지(facts):
    """회사가 실제로 쓰는 통화 — 두 네임스페이스의 units 키를 세어 가장 흔한 것.

    실측(TSM): 보고통화가 TWD 라 USD 고정 필터가 전부 걸러냈다. shares 는 제외한다.
    """
    from collections import Counter
    c = Counter()
    for ns in ("us-gaap", "ifrs-full"):
        for v in (facts.get(ns) or {}).values():
            for u in (v.get("units") or {}):
                if u != "shares" and "/" not in u:
                    c[u] += 1
    return c.most_common(1)[0][0] if c else "USD"


주식표 = {
    95: ("CommonStockSharesIssued",),
    96: ("TreasuryStockCommonShares", "TreasuryStockShares"),
    97: ("CommonStockSharesOutstanding",),
}

행이름 = {
    7: "현금및현금성자산", 8: "단기금융상품", 9: "단기투자자산", 10: "매출채권",
    11: "재고자산", 12: "당기법인세자산", 13: "기타금융자산(유동)", 14: "기타수취채권(유동)",
    15: "기타유동자산", 17: "유형자산", 18: "무형자산", 19: "사용권자산",
    20: "관계기업투자", 21: "투자부동산", 24: "영업권", 26: "이연법인세자산", 27: "FVOCI 금융자산",
    28: "FVPL 금융자산", 29: "기타금융자산(비유동)", 30: "기타수취채권(비유동)", 31: "기타비유동자산",
    33: "자산총계", 34: "매입채무", 35: "기타지급채무(유동)", 36: "미지급금",
    37: "단기차입금", 38: "유동성장기부채", 39: "리스부채(유동)", 40: "충당부채(유동)",
    41: "당기법인세부채", 43: "기타유동부채", 45: "사채", 46: "장기차입금", 47: "리스부채(비유동)",
    48: "순확정급여부채", 49: "이연법인세부채", 51: "장기미지급금", 53: "기타비유동부채",
    55: "부채총계", 56: "자본총계",
    57: "비지배지분", 62: "매출액", 63: "매출원가", 65: "판매비와관리비",
    66: "영업이익", 67: "금융수익", 68: "금융비용", 69: "지분법손익", 70: "기타영업외손익",
    71: "법인세비용차감전순이익", 72: "법인세비용", 74: "지배기업소유주 귀속 순이익", 75: "이자비용(단독)",
    77: "감가상각비", 78: "무형자산상각비", 79: "영업활동현금흐름", 80: "유형자산 취득", 81: "무형자산 취득",
    82: "투자활동현금흐름", 83: "재무활동현금흐름",
    95: "발행주식총수", 96: "자기주식수", 97: "유통주식수",
}

# **꼭 있어야 하는 행** — 비면 값이 통째로 어긋난다. 결과에 따로 이름을 낸다.
필수 = (7, 10, 17, 34, 55, 62, 66, 72, 77, 80, 97)


def _일수(a, b):
    """두 ISO 날짜의 차이(일). 하나라도 없으면 큰 수를 낸다."""
    if not a or not b:
        return 10 ** 9
    try:
        return (datetime.date.fromisoformat(a)
                - datetime.date.fromisoformat(b)).days
    except ValueError:
        return 10 ** 9


# **총계 태그가 있으면 그 부분 태그는 더하지 않는다** — 실측(NKE): SG&A(총계
# 16,114)와 G&A(Operating overhead 11,360)·Marketing 을 다 내는 회사에서 합산이
# 이중계상돼 판관율 59%·OPM −16% 가 나왔다(실제 +10%). 포함 관계를 표로 박는다.
_총계부분 = {
    "SellingGeneralAndAdministrativeExpense": (
        "GeneralAndAdministrativeExpense", "SellingAndMarketingExpense",
        "MarketingAndAdvertisingExpense"),
}

# **그 열에 값이 없을 때만 대신 쓰는 같은 줄의 다른 이름** — 합산 행 안에서 한 칸을 열마다 갈아 끼운다(합산 목록에 나란히 두면 겹친다)
_빈자리대체 = {
    "PrepaidExpenseAndOtherAssetsCurrent": ("PrepaidExpenseCurrent",),
}

# ── **소계 대조로만 넣는 표면 줄** (2026-11-05 U-02) ──────────────────────────────
# 미국 10-K · 10-Q 재무상태표에 따로 서는 줄(Accrued compensation · income taxes · unearned revenue · deferred income
# taxes · Equity and other investments)인데, **같은 태그가 다른 회사에서는 묶음 줄(Accrued liabilities · Other liabilities ·
# Other assets)의 주석 내역**으로 온다. 무조건 더하면 주석 내역을 두 번 센다. 그래서 공시 소계와 행 합의 차이를
# **이 후보들의 조합이 정확히 닫을 때만** 넣는다. 한 묶음(같은 줄의 다른 이름)에서는 하나만 쓴다.
#   (줄, 같은 줄의 태그 이름들) — 줄은 13번 행이다. 26 · 49 이연법인세 · 41 · 51 법인세 · 36 미지급(급여) · 43 · 53 선수수익 · 29 장기투자
# 뜻이 자산 · 부채 어느 쪽인지 분명하지 않은 태그(DeferredTaxAssetsLiabilitiesNet · TaxesPayable…)와 파생상품 · 매각예정은
# 넣지 않는다 — 자산과 부채를 같이 봐야 하는 판단이다.
#   선급 · 미수 세금(예: FAST): `PrepaidTaxes`(Prepaid income taxes 18.8M · 20.1M · 9.3M)가 유동자산 표면 줄인데 매핑이 없어
#   유동자산 소계가 그만큼 모자랐고 워크북 대차(I-01)가 틀어졌다. 다른 회사는 같은 태그를 「Prepaid expenses and other current assets」 의
#   주석 내역으로 내므로 무조건 더하지 않고 이 소계 대조로만 넣는다. 법인세는 12(당기법인세자산), 부가세 등 다른 세금 미수는 14 · 30.
소계후보 = {
    "유동자산": ((12, ("IncomeTaxesReceivable", "IncomeTaxReceivable")),
              (12, ("PrepaidTaxes",)),
              (14, ("ValueAddedTaxReceivableCurrent",))),
    "유동부채":((36, ("EmployeeRelatedLiabilitiesCurrent", "AccruedSalariesCurrent")),
              (41, ("AccruedIncomeTaxesCurrent",)),
              (43, ("DeferredRevenueCurrent",))),
    "비유동부채": ((51, ("AccruedIncomeTaxesNoncurrent",)),
               (49, ("DeferredIncomeTaxLiabilitiesNet",)),
               (53, ("ContractWithCustomerLiabilityNoncurrent", "DeferredRevenueNoncurrent"))),
    "비유동자산": ((26, ("DeferredIncomeTaxAssetsNet",)),
               (29, ("LongTermInvestments",)),
               (30, ("IncomeTaxesReceivableNoncurrent",)),
               (30, ("ValueAddedTaxReceivableNoncurrent",))),
}
# **소계 대조로도 못 닫은 차이는 이름을 댄다**(미배분): 그 날짜에 값이 있는데 어느 행에도 쓰이지 않은 잔액 태그 가운데 금액이 차이와 같은 것.
# 값을 옮기지 않고 `소계대조` 의 「미배분」 과 주의 글에 적는다. 아래 태그는 소계 · 합계 · 주석 내역이라 후보에서 뺀다
# 목록 값은 `sec_원천문턱.json` 에 둔다({값, 뜻, 근거}). 파일이나 칸이 없으면 아래 기본값으로 돈다
_기본문턱 = {
    "미배분제외": ("Assets", "AssetsCurrent", "AssetsNoncurrent", "NoncurrentAssets", "Liabilities", "LiabilitiesCurrent",
              "LiabilitiesNoncurrent", "LiabilitiesAndStockholdersEquity", "StockholdersEquity",
              "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
    "미배분제외말": ("Accumulated", "Gross", "Allowance", "PaymentsDue", "DeferredTaxAssets", "DeferredTaxLiabilities",
               "UnrecognizedTaxBenefits", "Undiscounted", "NotYetRecognized", "UndistributedEarnings", "ResidualValue",
               "CashCashEquivalentsRestrictedCash", "OperatingLeaseLiability", "FinanceLeaseLiability"),
    "분할의심띠": (0.6, 1.6),
    "주식수가중대조띠": (0.9, 1.1),
    "자기주식금액태그": ("TreasuryStockValue", "TreasuryStockCommonValue"),
    "기타자산물음행": (13, 29, 30, 31),
    "미지급배당태그": ("DividendsPayableCurrent", "DividendsPayableCurrentAndNoncurrent"),
    "미지급배당품을행": (35, 43, 36, 40, 34),
    "제한자산태그": ("RestrictedCashAndInvestmentsCurrent", "RestrictedCashCurrent", "RestrictedCashAndCashEquivalentsAtCarryingValue",
               "RestrictedInvestmentsCurrent", "RestrictedCashAndCashEquivalentsCurrent"),
    "제한자산물음행": (7, 8, 9),
    "겹침대조행": ((7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 24, 26, 27, 28, 29, 30, 31),
              (34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 45, 46, 47, 48, 49, 51, 53)),
    "겹침같은갈래": ((7, 8, 9, 13, 15, 20, 27, 28, 29, 30, 31), (10, 14, 15, 30, 31), (11, 12, 15, 26, 31), (17, 18, 19, 21, 24, 31),
               (34, 35, 36, 40, 41, 42, 43), (37, 38, 39, 42, 45, 46, 47, 51, 53), (48, 49, 51, 53)),
    "기타자산물음몫": (0.01,),
    "지분법시가태그": ("EquityMethodInvestmentQuotedMarketValue",),
    "지분법시가차몫": (0.2,),
    "리스합계허용": (0.005,),
    "오십삼주살필해수": (6,),
    "상각태그전환배": (2.0,),
    "영업외대조허용": (0.002,),
    "유동차입대체태그": ("LongTermDebtAndCapitalLeaseObligationsCurrent", "DebtCurrent", "LongTermNotesPayableCurrent", "SeniorNotesCurrent",
                   "ConvertibleNotesPayableCurrent"),
    "단기차입부분태그": ("CommercialPaper", "OtherShortTermBorrowings"),
    "유동차입총액태그": ("DebtCurrent",),
    "단기차입대체태그": ("ShortTermBankLoansAndNotesPayable", "NotesAndLoansPayableCurrent", "NotesAndLoansPayable"),
    "장기부채총액태그": ("LongTermDebt",),
    "끊김물음행": (7, 38, 45, 55, 56),
    "시장성비유동태그": ("MarketableSecuritiesNoncurrent", "AvailableForSaleSecuritiesDebtSecuritiesNoncurrent"),
    "유동몫품는28태그": ("EquitySecuritiesFvNiCurrentAndNoncurrent",),
    "판관잔여닫기태그": ("+RestructuringCharges", "+RestructuringCosts", "+RestructuringCostsAndAssetImpairmentCharges",
                    "+RestructuringSettlementAndImpairmentProvisions", "+OtherCostAndExpenseOperating", "-OtherOperatingIncomeExpenseNet",
                    "+BusinessCombinationAcquisitionRelatedCosts", "+AssetImpairmentCharges", "+OtherSellingGeneralAndAdministrativeExpense",
                    "+ImpairmentOfIntangibleAssetsIndefinitelivedExcludingGoodwill", "+GoodwillImpairmentLoss"),
    "판관품는부분태그": ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
    "판관잔여닫기확장꼴": ("+(?i)^Restructuring.*(Charges?|Costs?|Net|Other)$", "+(?i)^(Acquisition|Merger).*(Charges?|Costs?)$",
                      "-(?i)^OtherOperating(Income|Gain).*(Net)?$"),
    "판관잔여닫기묶음": (2,),
    "받을행없음꼴": ("(?i)GovernmentAssistance", "(?i)CHIPS", "(?i)InvestmentTaxCredit", "(?i)GovernmentGrant"),
    "받을행없음제외꼴": ("(?i)(Number|Maximum|Percent|Rate|Deferred|Cumulative)",),
    "우선주태그": ("PreferredStockValue", "PreferredStockValueOutstanding", "PreferredStockIncludingAdditionalPaidInCapitalNetOfDiscount",
               "PreferredStockIncludingAdditionalPaidInCapital", "ConvertiblePreferredStockNonredeemableOrRedeemableIssuerOptionValue",
               "RedeemablePreferredStock"),
    "우선주전환주식수태그": ("IncrementalCommonSharesAttributableToConversionOfPreferredStock",),
    "우선주주식수태그": ("PreferredStockSharesOutstanding", "PreferredStockSharesIssued"),
    "우선주발행태그": ("ProceedsFromIssuanceOfConvertiblePreferredStock", "ProceedsFromIssuanceOfPreferredStockAndPreferenceStock",
                 "ProceedsFromIssuanceOfRedeemablePreferredStock"),
    "우선주배당태그": ("DividendsPreferredStock", "DividendsPreferredStockCash"),
    "비시장지분태그": ("EquitySecuritiesWithoutReadilyDeterminableFairValueAmount", "CostMethodInvestments"),
    "사업결합태그": ("PaymentsToAcquireBusinessesNetOfCashAcquired", "PaymentsToAcquireBusinessesGross",
               "PaymentsToAcquireBusinessesAndInterestInAffiliates", "BusinessCombinationConsiderationTransferred1",
               "BusinessCombinationProFormaInformationRevenueOfAcquireeSinceAcquisitionDateActual", "BusinessAcquisitionsProFormaRevenue"),
    "사업결합유출태그": ("PaymentsToAcquireBusinessesNetOfCashAcquired", "PaymentsToAcquireBusinessesGross",
                 "PaymentsToAcquireBusinessesAndInterestInAffiliates"),
    "기준일편입물음몫": (0.001,),
    "사업결합확장꼴": ("(?i)^(?!\\w*proforma)(?:payments?to)?acqui\\w*(?:business|compan|netofcash)",),
    "차원차입행": (37, 38, 45, 46),
    "차원차입축": ("srt:ProductOrServiceAxis", "us-gaap:StatementBusinessSegmentsAxis"),
    "미배분물음몫": (0.01,),
    "미배분항목물음몫": (0.01,),
    "미배분항목물음수": (3,),
    "원천물음금액허용": (0.05,),
    "표면자본말": ("StockholdersEquity", "CommonStock", "PreferredStock", "AdditionalPaidInCapital", "RetainedEarnings",
              "AccumulatedOtherComprehensive", "TreasuryStock", "MinorityInterest", "TemporaryEquity", "RedeemableNoncontrolling"),
    "금융부문멤버꼴": ("(?i)financ", "(?i)credit", "(?i)leasing", "(?i)insur", "(?i)bank"),
    "금융부문축": ("us-gaap:StatementBusinessSegmentsAxis", "srt:ProductOrServiceAxis"),
    "금융부문곁차원": ("srt:ConsolidationItemsAxis=us-gaap:OperatingSegmentsMember",),

    "상각제외태그": ("Depreciation", "DepreciationNonproduction", "DepreciationExpenseOnPropertyPlantAndEquipment"),
    "상각제외이름꼴": ("(?i)Exclud\\w*Intangible", "(?i)Exclud\\w*Amorti[sz]ation"),
    "상각제외꼴": ("(?i)\\b(exclud\\w*|other than|except(ing)?)\\b[^.;:]{0,60}\\bintangible",),
    "상각포함꼴": ("(?i)\\binclud\\w*\\b[^.;:]{0,60}\\bintangible",),
    "현금합계대체태그": ("CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",),
    "현금합계제한태그": ("RestrictedCash", "RestrictedCashCurrent", "RestrictedCashNoncurrent", "RestrictedCashAndCashEquivalents",
                  "RestrictedCashAndCashEquivalentsAtCarryingValue", "RestrictedCashAndCashEquivalentsCurrent", "RestrictedCashAndCashEquivalentsNoncurrent"),
    "미분류항목물음수": (6,),
    "금융채권꼴": ("(?i)financ\\w*receivable", "(?i)notesandloansreceivable", "(?i)loansandleasesreceivable", "(?i)notesreceivable",
              "(?i)netinvestmentinlease", "(?i)loansreceivable"),
    "표면차입꼴": ("(?i)debt", "(?i)borrowing", "(?i)notespayable", "(?i)commercialpaper"),
    "표면차입제외꼴": ("(?i)securit(y|ies)", "(?i)investment", "(?i)receivable", "(?i)issuancecost", "(?i)interestpayable"),
    "원천물음행꼴": ("(?i)\\b(?:moved|put|placed|added|booked|recorded|entered|kept|included|carried)\\b[^.;]{0,40}?\\b(?:in|into|to|under|at)\\s+(?:13\\s+)?row\\s+(\\d{1,3})\\b",
                "(?:13번\\s*)?(\\d{1,3})\\s*(?:행|번\\s*행)\\s*(?:에|으로|로)\\s*(?:넣|옮|두|더|합|올)"),
    "원천물음행밖꼴": ("(?i)\\bnot\\s+(?:put|placed|included|booked|entered|recorded|carried)\\s+(?:in|into)\\s+(?:any\\s+)?(?:13\\s+)?rows?\\b",
                 "(?i)\\b(?:left|kept)\\s+out\\s+of\\s+(?:the\\s+)?(?:model|rows?|workbook)\\b", "(?i)\\boutside\\s+(?:of\\s+)?the\\s+model\\b",
                 "(?i)\\bnot\\s+in\\s+any\\s+row\\b", "어느\\s*(?:13번\\s*)?행에도\\s*(?:넣|두|올리)지\\s*않", "모[델형]\\s*밖에\\s*(?:둔|두었|뒀|남)"),
    "금융비대칭허용": (0.05,),
    "금융비대칭몫": (0.3,),
    "오십삼주최소이력": (3,),
    "값고르기제외양식": ("DEF ", "DEFA", "DEFM", "DEFR", "DEFC", "PRE ", "PREM", "PRER", "PREC", "S-8", "SD"),
    "열간급변배": (5,),
    "차원차입확장축꼴": ("(?i):\\w*(?:segment|business|group|division|sector|operation)s?\\w*axis$",),
    "조건부대가부채꼴": ("(?i)contingentconsideration\\w*liabilit(?:y|ies)(?:current|noncurrent)?$",
                  "(?i)acquisitionrelated\\w*liabilit(?:y|ies)(?:current|noncurrent)?$"),
    "조건부대가곁축꼴": ("(?i):fairvalueby\\w*axis$",),
    "넓은태그내역행": ((34, 35, 36), (37, 38), (45, 46), (10, 14)),
    "유동화차입표지": ("SecuredDebt", "SecuredDebtCurrent", "SecuredLongTermDebt", "ProceedsFromIssuanceOfSecuredDebt", "RepaymentsOfSecuredDebt",
                 "PrincipalAmountOutstandingOnLoansSecuritized"),
    "할부채권제외꼴": ("^Accounts",),
}


_수문턱 = ("기준일편입물음몫", "미배분물음몫", "미배분항목물음몫", "미배분항목물음수", "미분류항목물음수", "금융비대칭허용", "금융비대칭몫", "오십삼주최소이력", "원천물음금액허용", "분할의심띠", "주식수가중대조띠", "영업외대조허용", "판관잔여닫기묶음", "기타자산물음몫", "지분법시가차몫", "리스합계허용", "상각태그전환배", "오십삼주살필해수", "열간급변배")


def _문턱(키):
    """`sec_원천문턱.json` 의 「키」.값: 파일이 없거나 칸이 없거나 꼴이 틀리면 `_기본문턱` 값."""
    try:
        d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sec_원천문턱.json"), encoding="utf-8"))
        v = (d.get(키) or {}).get("값")
        if 키 in _수문턱:
            if isinstance(v, list) and len(v) == len(_기본문턱[키]) and all(isinstance(x, (int, float)) for x in v):
                return tuple(float(x) for x in v)
        elif isinstance(v, list) and v:
            return tuple(v)
    except Exception:                                        # noqa: BLE001: 없으면 기본값
        pass
    return _기본문턱[키]


_미배분제외 = _문턱("미배분제외")
_제외양식 = tuple(t for t in _문턱("값고르기제외양식") if isinstance(t, str) and t)


def _재무양식밖(x):
    """companyfacts 사실의 양식(form)이 재무제표 공시가 아닌 양식(위임장 DEF 14A · 등록 S-8 따위, 문턱 값고르기제외양식 앞머리)인가.
    (GM) 위임장의 pay-versus-performance 표가 NetIncomeLoss 를 지배 · 비지배 합 따위 다른 정의로 태깅해
    같은 기간 10-K 값보다 늦게 접수됐다는 까닭으로 74 세 해(2,780 · 5,963 · 9,840, 10-K 는 2,697 따위)를 덮었다."""
    f = "%s" % (x.get("form") or "")
    return bool(f) and any(f.startswith(p) for p in _제외양식)
_미배분제외말 = _문턱("미배분제외말")
_분할띠 = _문턱("분할의심띠")
_가중띠 = _문턱("주식수가중대조띠")
_자기주식금액태그 = tuple(t for t in _문턱("자기주식금액태그") if isinstance(t, str))
_기타자산물음행 = tuple(int(r) for r in _문턱("기타자산물음행") if isinstance(r, int) and not isinstance(r, bool))
_기타자산물음몫 = float(_문턱("기타자산물음몫")[0])
_지분법시가태그 = tuple(t for t in _문턱("지분법시가태그") if isinstance(t, str))
_지분법시가차몫 = float(_문턱("지분법시가차몫")[0])
_제한자산태그 = tuple(t for t in _문턱("제한자산태그") if isinstance(t, str))
_제한자산물음행 = tuple(int(r) for r in _문턱("제한자산물음행") if isinstance(r, int) and not isinstance(r, bool))
_겹침같은갈래 = tuple(tuple(int(r) for r in g if isinstance(r, int) and not isinstance(r, bool)) for g in _문턱("겹침같은갈래") if isinstance(g, (list, tuple)))
_장기부채총액태그 = tuple(t for t in _문턱("장기부채총액태그") if isinstance(t, str))
_단기차입대체태그 = tuple(t for t in _문턱("단기차입대체태그") if isinstance(t, str))
_단기차입부분태그 = tuple(t for t in _문턱("단기차입부분태그") if isinstance(t, str))
_끊김물음행 = tuple(int(r) for r in _문턱("끊김물음행") if isinstance(r, int) and not isinstance(r, bool))
_시장성비유동태그 = tuple(t for t in _문턱("시장성비유동태그") if isinstance(t, str))
_유동몫품는28태그 = tuple(t for t in _문턱("유동몫품는28태그") if isinstance(t, str))
_미지급배당태그 = tuple(t for t in _문턱("미지급배당태그") if isinstance(t, str))
_우선주태그 = tuple(t for t in _문턱("우선주태그") if isinstance(t, str))
_우선주전환태그 = tuple(t for t in _문턱("우선주전환주식수태그") if isinstance(t, str))
_우선주주식수태그 = tuple(t for t in _문턱("우선주주식수태그") if isinstance(t, str))
_우선주발행태그 = tuple(t for t in _문턱("우선주발행태그") if isinstance(t, str))
_우선주배당태그 = tuple(t for t in _문턱("우선주배당태그") if isinstance(t, str))
_비시장지분태그 = tuple(t for t in _문턱("비시장지분태그") if isinstance(t, str))
_사업결합태그 = tuple(t for t in _문턱("사업결합태그") if isinstance(t, str))
_사업결합유출태그 = tuple(t for t in _문턱("사업결합유출태그") if isinstance(t, str))
_기준일편입물음몫 = float(_문턱("기준일편입물음몫")[0])
_사업결합확장꼴 = tuple(t for t in _문턱("사업결합확장꼴") if isinstance(t, str) and t)
_상각제외태그 = tuple(t for t in _문턱("상각제외태그") if isinstance(t, str))


def _꼴들(키):
    낸 = []
    for t in _문턱(키):
        try:
            낸.append(re.compile(t))
        except (re.error, TypeError):
            continue
    return tuple(낸)


_차원차입행 = tuple(int(r) for r in _문턱("차원차입행") if isinstance(r, int) and not isinstance(r, bool))
_차원차입축 = tuple(t for t in _문턱("차원차입축") if isinstance(t, str) and t)
_차원차입확장축꼴 = _꼴들("차원차입확장축꼴")
_미배분물음몫 = float(_문턱("미배분물음몫")[0])
_미배분항목물음몫 = float(_문턱("미배분항목물음몫")[0])
_미배분항목물음수 = max(0, int(_문턱("미배분항목물음수")[0]))
_금융부문축 = tuple(t for t in _문턱("금융부문축") if isinstance(t, str) and t)
_원천물음금액허용 = float(_문턱("원천물음금액허용")[0])
_금융부문곁차원 = tuple(t for t in _문턱("금융부문곁차원") if isinstance(t, str) and "=" in t)
_상각제외이름꼴 = _꼴들("상각제외이름꼴")
_상각제외꼴 = _꼴들("상각제외꼴")
_상각포함꼴 = _꼴들("상각포함꼴")
_금융부문멤버꼴 = _꼴들("금융부문멤버꼴")
_미분류항목물음수 = max(0, int(_문턱("미분류항목물음수")[0]))
_금융채권꼴 = _꼴들("금융채권꼴")
_할부채권제외꼴 = _꼴들("할부채권제외꼴")
_넓은내역행 = tuple(tuple(int(r) for r in g if isinstance(r, int) and not isinstance(r, bool)) for g in _문턱("넓은태그내역행") if isinstance(g, (list, tuple)))
_표면차입꼴 = _꼴들("표면차입꼴")
_표면차입제외꼴 = _꼴들("표면차입제외꼴")
_갈래말 = {"금융채권": "금융채권 꼴 이름입니다(금융 자회사 채권이면 금융 차입과 짝으로 13번 행 · 소비처를 정합니다). ",
         "차입": "차입 꼴 이름입니다(이자부부채 행 37 · 38 · 45 · 46 후보. 금융 자회사 차입이면 금융채권과 짝으로 정합니다). "}


def _표면줄이름(z):
    """표면 줄의 물음 이름: us-gaap 은 접두 없이, 확장 태그는 접두를 붙이고, 차원 사실은 멤버 이름(Member 뗌)을 [] 에 붙인다."""
    접, _c, 짧 = z["개념"].partition(":")
    이름 = 짧 if 접 == "us-gaap" else z["개념"]
    if z.get("차원"):
        이름 += "[%s]" % ",".join(re.sub(r"Member$", "", m.split(":")[-1]) for _a, m in sorted(z["차원"].items()))
    return 이름


def _표면갈래(이름, 소계):
    """미배분 물음 후보 이름의 갈래(금융채권 · 차입, 문턱 금융채권꼴 · 표면차입꼴 · 표면차입제외꼴). 어느 쪽도 아니면 None. 분류는 정하지 않는다."""
    짧 = re.sub(r"\[.*\]$", "", 이름).split(":")[-1]
    if 소계 in ("유동자산", "비유동자산", "자산총계") and any(c.search(짧) for c in _금융채권꼴):
        return "금융채권"
    if 소계 in ("유동부채", "비유동부채", "부채총계") and any(c.search(짧) for c in _표면차입꼴) and not any(c.search(짧) for c in _표면차입제외꼴):
        return "차입"
    return None
_표면자본말 = tuple(w for w in _문턱("표면자본말") if isinstance(w, str) and w)
_현금합계대체 = tuple(t for t in _문턱("현금합계대체태그") if isinstance(t, str))
_현금합계제한 = tuple(t for t in _문턱("현금합계제한태그") if isinstance(t, str))
_미지급배당품을행 = tuple(int(r) for r in _문턱("미지급배당품을행") if isinstance(r, int) and not isinstance(r, bool))
_겹침대조행 = tuple(tuple(int(r) for r in g if isinstance(r, int) and not isinstance(r, bool))
                for g in _문턱("겹침대조행") if isinstance(g, (list, tuple)))
_리스합계허용 = float(_문턱("리스합계허용")[0])
_상각전환배 = float(_문턱("상각태그전환배")[0])
_영업외허용 = _문턱("영업외대조허용")[0]
_판관닫기 = tuple((t[0], t[1:]) for t in _문턱("판관잔여닫기태그") if isinstance(t, str) and t[:1] in "+-" and len(t) > 1)
_판관닫기확장 = tuple((t[0], re.compile(t[1:])) for t in _문턱("판관잔여닫기확장꼴") if isinstance(t, str) and t[:1] in "+-" and len(t) > 1)
_판관닫기묶음 = max(1, int(_문턱("판관잔여닫기묶음")[0]))
_판관품는부분 = tuple(t for t in _문턱("판관품는부분태그") if isinstance(t, str))
_받을행없음 = tuple(re.compile(t) for t in _문턱("받을행없음꼴") if isinstance(t, str))
_받을행없음제외 = tuple(re.compile(t) for t in _문턱("받을행없음제외꼴") if isinstance(t, str))
# 38 유동성장기부채의 대체 태그를 대표 태그 뒤에 잇는다(열마다 값이 있는 첫 태그 · 비합산). 총액 태그(DebtCurrent)는 단기차입을 품을 수 있어
# 그 열에 37 이 따로 있으면 값은 두고 겹침 의심을 알린다(조립 끝의 「유동 차입 겹침」)
_유동차입대체 = tuple(t for t in _문턱("유동차입대체태그") if t not in 잔액표[38][1])
_유동차입총액 = set(_문턱("유동차입총액태그"))
잔액표[38] = (False, 잔액표[38][1] + _유동차입대체)
# 표면 묶음 줄이 품는 몫 — `LongTermInvestments`(Equity and other investments)는 지분법 · 지분증권 · 채무증권을 한 줄로 낸다.
# 그 안의 몫이 20 · 27 · 28 · 29 로 이미 잡혀 있을 수 있어, **그 행들의 부분집합을 뺀 나머지**를 29 에 더하는 꼴까지 맞대 본다
# (품은 행의 값은 그대로 두어 지분법 몫이 20 에 남는다).
_묶음품는행 = {"LongTermInvestments": (20, 27, 28, 29)}


def _가중단위배(v, b):
    """97 유통주식수 `v` 와 가중평균 주식수 `b` 의 비가 1000 의 거듭제곱(천 · 백만 · 십억) 배 언저리면 그 배, 아니면 1.
    회사가 가중평균 태그를 백만 주 수(727.9)로 적은 자리다(단위 이름은 shares 그대로. 예: MCD).
    배를 곱한 비가 `_가중띠` 안일 때만 단위 차이로 본다(띠 밖이면 클래스 빠짐 · 중복 같은 다른 까닭일 수 있어 1 로 둔다)."""
    if not (v and b) or v <= 0 or b <= 0:
        return 1.0
    for k in (1, 2, 3):
        배 = 1000.0 ** k
        if _가중띠[0] <= v / (b * 배) <= _가중띠[1]:
            return 배
    return 1.0


def 같은금액겹침(원천, 태그, n, 묶음=None):
    """한 묶음(자산 세부 행 · 부채 세부 행) 안의 서로 다른 두 행이 같은 열에 0 이 아닌 같은 금액을 가진 자리:
    [{"열": i, "행": (a, b), "금액": v, "태그": (a 태그 글, b 태그 글)}].
    (SBUX) 장기투자 309.5 가 27(AvailableForSaleSecuritiesDebtSecuritiesNoncurrent)과
    29(OtherLongTermInvestments)에 함께 실렸다. 표면 줄 하나를 두 태그가 가리키면 두 번 센다. 값은 고치지 않고 알린다(어느 행에 둘지는 사람 몫)."""
    낸 = []
    for 행들 in (묶음 if 묶음 is not None else _겹침대조행):
        for i in range(n):
            본 = {}
            for r in 행들:
                벌 = 원천.get(str(r)) or []
                v = 벌[i] if i < len(벌) else None
                if not v:
                    continue
                for a in 본.get(v, []):
                    낸.append({"열": i, "행": (a, r), "금액": v,
                              "태그": (" · ".join(태그.get(str(a)) or []) or "?", " · ".join(태그.get(str(r)) or []) or "?")})
                본.setdefault(v, []).append(r)
    return 낸


def _대신(us, t, 뽑기, 통화="USD"):
    """`t` 가 그 열에 값이 없으면 `_빈자리대체` 의 같은 줄 다른 이름 가운데 값이 있는 첫 태그 — 없으면 `t` 그대로."""
    for x in (t,) + _빈자리대체.get(t, ()):
        for u, a in ((us.get(x) or {}).get("units") or {}).items():
            if u in (통화, "shares") and a and 뽑기(a) is not None:
                return x
    return t


def _고르기(us, 후보, 뽑기, 통화="USD"):
    """후보를 훑어 (값, 쓴 태그들) 을 낸다. `뽑기(arr)` 가 한 태그의 값을 낸다."""
    쓴것, 합 = [], None
    빼기 = set()
    for t in 후보:
        if t in 빼기:
            continue
        t = _대신(us, t, 뽑기, 통화)
        arr = None
        for u, a in ((us.get(t) or {}).get("units") or {}).items():
            if u in (통화, "shares"):
                arr = a
                break
        if not arr:
            continue
        v = 뽑기(arr)
        if v is None:
            continue
        합 = (합 or 0.0) + v
        쓴것.append(t)
        for 부분 in _총계부분.get(t, ()):
            빼기.add(부분)
    return 합, 쓴것


_클래스축 = "us-gaap:StatementClassOfStockAxis"
_보통주구성 = {"us-gaap:StatementEquityComponentsAxis": "us-gaap:CommonStockMember"}


def 클래스주식(폴더):
    """`폴더`(보통 `_raw/xbrl`)에 받아 둔 정기 공시 XBRL 인스턴스에서 **주식 클래스별 기말 유통주식수**: ({날: {멤버: (값, 접수번호, decimals)}}, 쓴 파일들).

    companyfacts 는 차원 없는 사실만 실어 이중 주식(Class A/B) 회사의 기말 주식수가 없다(실측 NKE: 2015 뒤로 없음).
    인스턴스의 `CommonStockSharesOutstanding` 가운데 맥락 차원이 주식 클래스 축 하나뿐이거나(재무상태표 표면) 그 축 + 자본 구성요소 축의
    보통주 멤버(자본변동표)일 때만 받는다. 다른 축이 붙은 사실은 클래스 안의 분해라 받지 않는다. 같은 (날 · 멤버)는 늦은 접수번호가 이긴다.
    차원 파싱은 `sec_부문.차원파싱` 을 그대로 쓴다. 폴더가 없거나 못 읽으면 빈 것."""
    낸, 파일들 = {}, []
    if not 폴더 or not os.path.isdir(폴더):
        return 낸, 파일들
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sec_부문 as _부                                   # noqa: PLC0415
    except Exception:                                        # noqa: BLE001: 없으면 이 길을 건너뛴다
        return 낸, 파일들
    for 이름 in sorted(os.listdir(폴더)):
        if not 이름.lower().endswith(".xml") or 이름.lower().endswith("_lab.xml"):
            continue
        try:
            파 = _부.차원파싱(open(os.path.join(폴더, 이름), "rb").read())
        except Exception:                                    # noqa: BLE001: 깨진 파일은 건너뛴다
            continue
        접 = 이름[:-4]
        쓴 = False
        for x in 파["사실"]:
            if x["개념"] != "us-gaap:CommonStockSharesOutstanding" or (x.get("단위") or "").lower() != "shares":
                continue
            c = 파["맥락"].get(x["맥락"]) or {}
            if c.get("시작") is not None or c.get("형식차원") or not c.get("끝"):
                continue
            차 = dict(c.get("차원") or {})
            클 = 차.pop(_클래스축, None)
            if not 클 or (차 and 차 != _보통주구성):
                continue
            칸 = 낸.setdefault(c["끝"], {})
            if 클 not in 칸 or 칸[클][1] < 접:
                칸[클] = (float(x["값"]), 접, x.get("decimals"))
            쓴 = True
        if 쓴:
            파일들.append(이름)
    return 낸, 파일들


def 인스턴스흐름(폴더):
    """`폴더`(보통 `_raw/xbrl`)에 받아 둔 정기 공시 XBRL 인스턴스의 **차원 없는 기간 사실**: {개념 QName: [(시작, 끝, 값, 접수번호)]}.

    companyfacts 는 회사 확장 태그를 싣지 않는다(실측 TXN: 손익 「Restructuring charges/other」 가 txn:RestructuringChargesAndOtherNet).
    65행 잔여 닫기와 받을 행 없는 태그 경보에만 쓴다. 차원 파싱은 `sec_부문.차원파싱`. 폴더가 없거나 못 읽으면 빈 것."""
    낸 = {}
    if not 폴더 or not os.path.isdir(폴더):
        return 낸
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sec_부문 as _부                                   # noqa: PLC0415
    except Exception:                                        # noqa: BLE001: 없으면 이 길을 건너뛴다
        return 낸
    for 이름 in sorted(os.listdir(폴더)):
        if not 이름.lower().endswith(".xml") or 이름.lower().endswith("_lab.xml"):
            continue
        try:
            파 = _부.차원파싱(open(os.path.join(폴더, 이름), "rb").read())
        except Exception:                                    # noqa: BLE001: 깨진 파일은 건너뛴다
            continue
        for x in 파["사실"]:
            c = 파["맥락"].get(x["맥락"]) or {}
            if c.get("차원") or c.get("형식차원") or not c.get("시작") or not _부._돈단위(x.get("단위")):
                continue
            낸.setdefault(x["개념"], []).append((c["시작"], c["끝"], float(x["값"]), 이름[:-4]))
    return 낸


_차원캐시 = {}


def _차원파일들(폴더):
    """`폴더`(보통 `_raw/xbrl`)의 정기 공시 인스턴스마다 (파일 이름에서 .xml 을 뗀 것, `sec_부문.차원파싱` 결과). 이름(접수번호) 차례.
    한 번 읽은 폴더는 다시 읽지 않는다. 폴더가 없거나 sec_부문 을 못 부르면 빈 목록."""
    키 = os.path.abspath(폴더) if 폴더 else None
    if not 키 or not os.path.isdir(키):
        return []
    if 키 in _차원캐시:
        return _차원캐시[키]
    낸 = []
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import sec_부문 as _부                                   # noqa: PLC0415
    except Exception:                                        # noqa: BLE001: 없으면 이 길을 건너뛴다
        _차원캐시[키] = 낸
        return 낸
    for 이름 in sorted(os.listdir(키)):
        if not 이름.lower().endswith(".xml") or 이름.lower().endswith("_lab.xml"):
            continue
        try:
            낸.append((이름[:-4], _부.차원파싱(open(os.path.join(키, 이름), "rb").read())))
        except Exception:                                    # noqa: BLE001: 깨진 파일은 건너뛴다
            continue
    _차원캐시[키] = 낸
    return 낸


def 차원잔액(폴더, 개념, 날, 축들, 곁축=(), 근접=10, 확장꼴=()):
    """받아 둔 인스턴스에서 us-gaap `개념` 의 그 날(없으면 ±근접일 안 가장 가까운 날) 잔액 사실 가운데 `축들` 의 한 축 멤버로만 가른 것.
    `곁축` 은 「축=멤버」 글 목록이다. 그 축 · 멤버는 함께 있어도 된다(부문 자산의 ConsolidationItemsAxis=OperatingSegmentsMember 따위).
    가장 늦은 파일(접수번호 차례)에서 처음 찾은 축으로 낸다: {"파일", "날", "축", "멤버": {정규 이름: (값, 멤버 QName)}, "엇갈림": [정규 이름]}
    (엇갈림 = 한 파일 안에서 같은 정규 이름에 값이 둘 이상. 그 멤버는 「멤버」 에 넣지 않는다). 못 찾으면 None.
    (CAT) 금융 자회사를 둔 연결사가 차입을 제품 · 서비스 축(Machinery, Power & Energy · Financial Products)으로만
    태그해 companyfacts(차원 없는 사실만)에서 유동성장기부채 · 10-Q 차입이 비었다.
    `확장꼴` 은 회사 확장 축(us-gaap · srt · dei 밖 접두) 이름 꼴(정규식)이다. 맞는 축도 `축들` 뒤 차례로 본다(GM gm:BusinessGroupAxis)."""
    try:
        import sec_부문 as _부                                   # noqa: PLC0415
    except Exception:                                        # noqa: BLE001
        return None
    곁 = {}
    for g in 곁축 or ():
        if isinstance(g, str) and "=" in g:
            k, v = g.split("=", 1)
            곁.setdefault(k.strip(), set()).add(v.strip())
    for 이름, 파 in reversed(_차원파일들(폴더)):
        후 = []
        for x in 파["사실"]:
            if x.get("개념") != "us-gaap:%s" % 개념 or not _부._돈단위(x.get("단위")):
                continue
            c = 파["맥락"].get(x["맥락"]) or {}
            if c.get("시작") or c.get("형식차원") or not c.get("차원") or not c.get("끝"):
                continue
            if abs(_일수(c["끝"], 날)) > 근접:
                continue
            주 = [(a, m) for a, m in c["차원"].items() if a in 축들 or _확장축(a, 확장꼴)]
            밖 = [(a, m) for a, m in c["차원"].items() if not (a in 축들 or _확장축(a, 확장꼴))]
            if len(주) != 1 or any(m not in 곁.get(a, ()) for a, m in 밖):
                continue
            후.append((c["끝"], 주[0][0], 주[0][1], float(x["값"])))
        if not 후:
            continue
        끝 = min({d for d, _a, _m, _v in 후}, key=lambda d: (abs(_일수(d, 날)), d != 날))
        for 축 in list(축들) + sorted({a for _d, a, _m, _v in 후 if a not in 축들}):
            본 = {}
            for d, a, m, v in 후:
                if d == 끝 and a == 축:
                    본.setdefault(_부.멤버정규(m), {}).setdefault(v, m)
            if not 본:
                continue
            엇 = sorted(k for k, vs in 본.items() if len(vs) > 1)
            return {"파일": 이름, "날": 끝, "축": 축, "엇갈림": 엇,
                    "멤버": {k: next(iter(vs.items())) for k, vs in sorted(본.items()) if len(vs) == 1}}
    return None


def _확장축(축, 꼴들):
    """회사 확장 축(접두가 us-gaap · srt · dei 가 아님)이고 이름이 `꼴들` 가운데 하나에 맞는가."""
    접 = ("%s" % 축).partition(":")[0]
    return bool(꼴들) and 접 not in ("us-gaap", "srt", "dei", "") and any(c.search("%s" % 축) for c in 꼴들)


def 사업결합피취득(폴더, 시작, 끝):
    """받아 둔 인스턴스에서 BusinessAcquisitionAxis 멤버(피취득 회사)마다 사업결합 태그(문턱 사업결합태그) 사실 가운데 날(기간 끝 또는 시점)이
    [시작, 끝] 안인 것: [{"멤버", "개념", "날", "값"}](같은 멤버 · 개념 · 값은 하나). 원천 물음이 견줄 원문 값이다."""
    낸, 본 = [], set()
    for _이름, 파 in _차원파일들(폴더):
        for x in 파["사실"]:
            개 = (x.get("개념") or "").split(":")[-1]
            if 개 not in _사업결합태그 or not (x.get("개념") or "").startswith("us-gaap:"):
                continue
            c = 파["맥락"].get(x["맥락"]) or {}
            m = [v for a, v in (c.get("차원") or {}).items() if a.endswith(":BusinessAcquisitionAxis")]
            if len(m) != 1 or len(c.get("차원") or {}) != 1 or not c.get("끝") or not (시작 <= c["끝"] <= 끝):
                continue
            try:
                v = float(x["값"])
            except (TypeError, ValueError):
                continue
            멤 = m[0].split(":")[-1]
            if 멤.endswith("Member"):
                멤 = 멤[:-6]
            if (멤, 개, v) in 본 or not v:
                continue
            본.add((멤, 개, v))
            낸.append({"멤버": 멤, "개념": 개, "날": c["끝"], "값": v})
    return 낸


_표면소계 = (("AssetsCurrent", "유동자산", "비유동자산"), ("Assets", None, None),
         ("LiabilitiesCurrent", "유동부채", "비유동부채"), ("Liabilities", None, None))


def 표면구획(raw=None):
    """원문 재무상태표 표면 줄(`raw` 의 인라인 XBRL `*.htm` 에서 LiabilitiesAndStockholdersEquity 가 든 표)의 us-gaap 태그에서 구획으로
    (유동자산 · 비유동자산 · 유동부채 · 비유동부채, 소계 줄 자리로 가리지 못하면 None). 늦은 파일(이름 차례 뒤)이 먼저다. 표가 없으면 빈 사전.
    소계 미배분 물음의 후보를 표면 줄로 좁힌다(주석 내역 태그 · 다른 구획 태그가 후보로 서지 않게)."""
    raw = raw or RAW
    낸 = {}
    if not os.path.isdir(raw):
        return 낸
    for 이름 in sorted(os.listdir(raw), reverse=True):
        if not 이름.lower().endswith((".htm", ".html")):
            continue
        try:
            글 = io.open(os.path.join(raw, 이름), encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        # 재무상태표가 자산 표 · 부채와 자본 표 둘로 갈린 회사(KO)도 있어 Assets 가 든 첫 표와 LiabilitiesAndStockholdersEquity 가 든 첫 표를 차례로 잇는다
        표들 = []
        for 이름꼴 in ('name="us-gaap:Assets"', 'name="us-gaap:LiabilitiesAndStockholdersEquity"'):
            k = 글.find(이름꼴)
            if k < 0:
                continue
            a, b = 글.rfind("<table", 0, k), 글.find("</table>", k)
            if a >= 0 and b >= 0 and (a, b) not in 표들:
                표들.append((a, b))
        if not any('name="us-gaap:LiabilitiesAndStockholdersEquity"' in 글[a:b] for a, b in 표들):
            continue
        표 = "".join(글[a:b] for a, b in sorted(표들))
        자리 = {}
        for m in re.finditer(r'name="us-gaap:(\w+)"', 표):
            자리.setdefault(m.group(1), m.start())
        소 = {k: 자리.get(k) for k, _a, _b in _표면소계}
        if 소["Liabilities"] is None and 소["LiabilitiesCurrent"] is not None:
            # 부채총계 줄이 없는 회사(KO)는 부채총계 자리를 유동부채 뒤 첫 자본 줄로 본다
            뒤 = [p for k, p in 자리.items() if p > 소["LiabilitiesCurrent"] and any(w in k for w in _표면자본말)]
            소["Liabilities"] = min(뒤) if 뒤 else None
        for k, p in 자리.items():
            if k in 낸:
                continue
            구 = None
            if any(w in k for w in _표면자본말):
                구 = "밖"
            elif None not in (소["AssetsCurrent"], 소["Assets"], 소["LiabilitiesCurrent"], 소["Liabilities"]):
                if p < 소["AssetsCurrent"]:
                    구 = "유동자산"
                elif p < 소["Assets"]:
                    구 = "비유동자산"
                elif 소["Assets"] < p < 소["LiabilitiesCurrent"]:
                    구 = "유동부채"
                elif 소["LiabilitiesCurrent"] < p < 소["Liabilities"]:
                    구 = "비유동부채"
                else:
                    구 = "밖"
            elif 소["AssetsCurrent"] is None and 소["LiabilitiesCurrent"] is None and None not in (소["Assets"], 소["Liabilities"]):
                # 미분류 재무상태표(DE): 유동 · 비유동 소계 줄이 없으면 자산총계 · 부채총계 앞 줄로 가른다
                if p < 소["Assets"]:
                    구 = "자산총계"
                elif 소["Assets"] < p < 소["Liabilities"]:
                    구 = "부채총계"
                else:
                    구 = "밖"
            낸[k] = 구
    return 낸


_ix수꼴 = re.compile(r"<ix:nonFraction\b([^>]*)>(.*?)</ix:nonFraction>", re.S)
_ix속성꼴 = re.compile(r'([\w:-]+)="([^"]*)"')
_명시차원꼴 = re.compile(r"<(?:[\w.-]+:)?explicitMember\b[^>]*\bdimension=\"([^\"]+)\"[^>]*>\s*([^<\s]+)\s*<", re.S)


def 표면줄(raw=None, 날=None, 근접=10):
    """원문 재무상태표 표면 줄(`raw` 의 인라인 XBRL `*.htm`, 표면구획 과 같은 표)의 그 날(없으면 ±근접일 안 가장 가까운 날) 사실.
    회사 확장 태그(de: 따위)와 차원 사실도 싣는다(companyfacts 에는 us-gaap 차원 없는 사실만 있다). 늦은 파일(이름 차례 뒤)에서 그 날 맥락이 든 첫 표.
    반환: [{"개념": 접두 붙은 이름, "차원": {축: 멤버}, "값": 단위 1 금액(scale · sign 반영), "구획": 표면구획 과 같은 이름 또는 None}]. 못 읽으면 [].
    (DE) 미분류 재무상태표 캡티브 금융사가 장기차입 · 금융채권 · 유형자산을 확장 태그와 차원 사실로만 내 소계 미배분
    물음 후보가 서지 않았다."""
    raw = raw or RAW
    if not 날 or not os.path.isdir(raw):
        return []
    for 이름 in sorted(os.listdir(raw), reverse=True):
        if not 이름.lower().endswith((".htm", ".html")):
            continue
        try:
            글 = io.open(os.path.join(raw, 이름), encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        표들 = []
        for 이름꼴 in ('name="us-gaap:Assets"', 'name="us-gaap:LiabilitiesAndStockholdersEquity"'):
            k = 글.find(이름꼴)
            if k < 0:
                continue
            a, b = 글.rfind("<table", 0, k), 글.find("</table>", k)
            if a >= 0 and b >= 0 and (a, b) not in 표들:
                표들.append((a, b))
        if not any('name="us-gaap:LiabilitiesAndStockholdersEquity"' in 글[a:b] for a, b in 표들):
            continue
        표 = "".join(글[a:b] for a, b in sorted(표들))
        맥 = {}
        for m in _맥락꼴.finditer(글):
            d = _맥락날꼴.search(m.group(2))
            if d:
                맥[m.group(1)] = (d.group(1), {a: v for a, v in _명시차원꼴.findall(m.group(2))})
        사 = []
        for m in _ix수꼴.finditer(표):
            속 = dict(_ix속성꼴.findall(m.group(1)))
            c = 맥.get(속.get("contextRef", ""))
            if not c or "name" not in 속:
                continue
            사.append((m.start(), 속, c, re.sub(r"<[^>]+>", "", m.group(2)).strip()))
        날들 = {c[0] for _p, _s, c, _t in 사 if abs(_일수(c[0], 날)) <= 근접}
        if not 날들:
            continue
        끝 = min(날들, key=lambda d: (abs(_일수(d, 날)), d != 날))
        구 = 표면구획(raw)
        낸, 본 = [], set()
        for _p, 속, (d, 차), t in sorted(사, key=lambda z: z[0]):
            if d != 끝:
                continue
            키 = (속["name"], tuple(sorted(차.items())))
            if 키 in 본:
                continue
            본.add(키)
            수 = re.sub(r"[^\d.]", "", t)
            if "zero" in 속.get("format", "") or t in ("-", "\u2014", "\u2013") or not 수:
                v = 0.0
            else:
                try:
                    v = float(수) * (10 ** int(속.get("scale") or 0))
                except ValueError:
                    continue
            if 속.get("sign") == "-":
                v = -v
            접, _c, 짧 = 속["name"].partition(":")
            낸.append({"개념": 속["name"], "차원": 차, "값": v, "구획": 구.get(짧) if 접 == "us-gaap" else _확장구획(표, 속["name"], 구)})
        return 낸
    return []


def _확장구획(표, 개념, 구):
    """표면 줄 `개념`(확장 태그)의 구획: 표 안에서 그 줄 바로 앞 us-gaap 줄의 구획(소계 줄이면 다음 구획). 못 가리면 None."""
    k = 표.find('name="%s"' % 개념)
    if k < 0:
        return None
    앞 = [(m.start(), m.group(1)) for m in re.finditer(r'name="us-gaap:(\w+)"', 표[:k])]
    다음 = {"AssetsCurrent": "비유동자산", "Assets": "부채총계", "LiabilitiesCurrent": "비유동부채"}
    for _p, t in reversed(앞):
        if t in 다음:
            if 다음[t] == "부채총계" and any(v == "유동부채" for v in 구.values()):
                return "유동부채"
            return 다음[t]
        if 구.get(t):
            return 구[t]
    return None


_표시줄꼴 = re.compile(r"<(?:[\w.-]+:)?(\w*Lease\w*?)StatementOfFinancialPositionExtensible(?:List|Enumeration)\b([^>]*)>\s*([^<]*?)\s*<", re.S)
_맥락꼴 = re.compile(r"<(?:[\w.-]+:)?context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</(?:[\w.-]+:)?context>", re.S)
_맥락날꼴 = re.compile(r"<(?:[\w.-]+:)?(?:instant|endDate)>\s*(\d{4}-\d{2}-\d{2})")


def 리스표시줄(폴더):
    """`폴더`(보통 `_raw/xbrl`)의 정기 공시 인스턴스에서 **리스 잔액 태그가 재무상태표 어느 줄에 들어 있는지**(us-gaap
    `…StatementOfFinancialPositionExtensibleList`): {리스 태그: {"줄": [줄 태그 이름], "날": [그 사실의 맥락 끝날], "접수": 접수번호}}.
    같은 태그는 늦은 접수번호가 이긴다. 리스 금액이 다른 표면 줄(기타부채 · 미지급비용 ·
    유형자산 · 운용리스 줄) 안에 있으면 그 줄 태그와 리스 태그를 둘 다 더해 두 번 센다. 폴더가 없거나 못 읽으면 빈 것."""
    낸 = {}
    if not 폴더 or not os.path.isdir(폴더):
        return 낸
    for 이름 in sorted(os.listdir(폴더)):
        if not 이름.lower().endswith(".xml") or 이름.lower().endswith("_lab.xml"):
            continue
        try:
            글 = io.open(os.path.join(폴더, 이름), encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        if "StatementOfFinancialPositionExtensible" not in 글:
            continue
        맥 = {}
        for m in _맥락꼴.finditer(글):
            d = _맥락날꼴.findall(m.group(2))
            if d:
                맥[m.group(1)] = d[-1]
        새 = {}
        for m in _표시줄꼴.finditer(글):
            줄 = {u.split("#")[-1] for u in m.group(3).split() if "#" in u}
            c = re.search(r'contextRef="([^"]+)"', m.group(2))
            if 줄:
                x = 새.setdefault(m.group(1), {"줄": set(), "날": set(), "접수": 이름[:-4], "날줄": {}})
                x["줄"] |= 줄
                if c and 맥.get(c.group(1)):
                    x["날"].add(맥[c.group(1)])
                    x["날줄"].setdefault(맥[c.group(1)], set()).update(줄)
        for k, x in 새.items():
            # (AZO) 날마다 그 날 맥락이 가리킨 줄을 모은다(앞 공시의 날도 남긴다). 옛 열(D)의 표시는 그 날을 맥락으로 가진
            #   공시(그 해 · 다음 해 10-K)가 받아져 있어야 선다. 「줄」 · 「접수」 는 종전대로 늦은 접수번호의 것이다
            옛 = 낸.get(k) or {}
            날줄 = {d: sorted(v) for d, v in (옛.get("날줄") or {}).items()}
            for d, v in x["날줄"].items():
                날줄[d] = sorted(set(날줄.get(d) or []) | v)
            낸[k] = {"줄": sorted(x["줄"]), "날": sorted(set(x["날"]) | set(옛.get("날") or [])), "접수": x["접수"], "날줄": 날줄}
    return 낸


_속성꼴 = re.compile(r'([\w:.-]+)\s*=\s*"([^"]*)"')
_라벨요소꼴 = re.compile(r"<(?:[\w.-]+:)?(loc|labelArc|label)\b([^>]*?)(/?)>", re.S)


def _상각글다듬기(t):
    import html as _h                                        # noqa: PLC0415
    t = re.sub(r"<[^>]+>", " ", t)
    t = _h.unescape(t)
    t = re.sub(r"[\$()\u200b\u00a0]|(?<![A-Za-z])[-\u2014\u2013]?\d[\d,.]*|(?<!\S)[-\u2014\u2013](?!\S)", " ", t)
    return " ".join(t.split())


def 상각줄이름(태그, raw=None, xbrl폴더=None):
    """그 us-gaap `태그` 의 회사 라벨(`_raw/xbrl/*_lab.xml`)과 원문 표 줄 이름(`_raw/*.htm` 인라인 XBRL 에서 그 태그 값이 든 표 줄의 글): [(어디, 글)].
    라벨은 loc(href 끝 #us-gaap_태그) · labelArc · label 을 이어 찾는다(role 가리지 않음). 같은 글은 한 번만. 파일이 없으면 빈 목록."""
    raw = raw or RAW
    폴더 = xbrl폴더 if xbrl폴더 is not None else os.path.join(raw, "xbrl")
    낸, 본 = [], set()
    if os.path.isdir(폴더):
        for 이름 in sorted(os.listdir(폴더)):
            if not 이름.lower().endswith("_lab.xml"):
                continue
            try:
                글 = io.open(os.path.join(폴더, 이름), encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            if ("_" + 태그) not in 글:
                continue
            locs, arcs = set(), set()
            for m in _라벨요소꼴.finditer(글):
                a = dict(_속성꼴.findall(m.group(2)))
                if m.group(1) == "loc" and (a.get("xlink:href") or "").endswith("#us-gaap_" + 태그):
                    locs.add(a.get("xlink:label"))
            for m in _라벨요소꼴.finditer(글):
                a = dict(_속성꼴.findall(m.group(2)))
                if m.group(1) == "labelArc" and a.get("xlink:from") in locs:
                    arcs.add(a.get("xlink:to"))
            for m in re.finditer(r"<(?:[\w.-]+:)?label\b([^>]*)>(.*?)</(?:[\w.-]+:)?label>", 글, re.S):
                a = dict(_속성꼴.findall(m.group(1)))
                if a.get("xlink:label") in arcs and "documentation" not in (a.get("xlink:role") or ""):
                    t = _상각글다듬기(m.group(2))
                    if t and t.lower() not in 본:
                        본.add(t.lower())
                        낸.append(("라벨 " + 이름, t))
    if os.path.isdir(raw):
        이름꼴 = re.compile(r'name="us-gaap:%s"' % re.escape(태그))
        for 이름 in sorted(os.listdir(raw)):
            if not 이름.lower().endswith((".htm", ".html")):
                continue
            try:
                글 = io.open(os.path.join(raw, 이름), encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for m in 이름꼴.finditer(글):
                a = 글.rfind("<tr", 0, m.start())
                if a < 0 or m.start() - a > 20000:
                    continue
                t = 글[a:m.start()]
                t = _상각글다듬기(re.sub(r"<[^>]*$", "", t))
                if t and t.lower() not in 본:
                    본.add(t.lower())
                    낸.append(("원문 줄 " + 이름, t))
    return 낸


def 상각범위(태그, raw=None, xbrl폴더=None):
    """상각 태그(77 · 동인원천 579)가 무형자산상각을 담는지: (판정, 근거 [(어디, 글)]). 판정 「제외」 · 「포함」 · 「모름」.
    ① 태그 이름이 문턱 상각제외태그이거나 상각제외이름꼴에 맞으면 제외. ② 라벨 · 원문 줄 이름(`상각줄이름`) 가운데 상각제외꼴에 맞는 글이 있고
    상각포함꼴에 맞는 글이 없으면 제외, 포함꼴만 맞으면 포함, 둘 다 맞으면 모름(엇갈림). ③ 둘 다 안 맞으면 라벨 · 줄 이름이 있을 때 포함(태그 뜻대로 합계),
    하나도 못 찾으면 모름. DepreciationDepletionAndAmortization 의 회사 라벨 · 현금흐름표 줄이
    「Depreciation and amortization, excluding amortization of intangible assets」 라 78 을 담지 않는다."""
    if 태그 in _상각제외태그 or any(p.search(태그) for p in _상각제외이름꼴):
        return "제외", [("태그 이름", 태그)]
    줄 = 상각줄이름(태그, raw, xbrl폴더)
    제 = [x for x in 줄 if any(p.search(x[1]) for p in _상각제외꼴)]
    포 = [x for x in 줄 if any(p.search(x[1]) for p in _상각포함꼴)]
    if 제 and 포:
        return "모름", 제 + 포
    if 제:
        return "제외", 제
    if 포:
        return "포함", 포
    return ("포함", 줄) if 줄 else ("모름", [])


def 조립(cf, 기준일들, 흐름기간들, xbrl폴더=None):
    """`기준일들` 은 잔액 날짜들, `흐름기간들` 은 같은 수의 (시작, 끝). 열 수는 `_직전` 이 정한다(기본 셋 · `--해수` 로 늘린다).
    열 이름 D · E · F … 는 워크북 13번의 실적 열 차례다. `xbrl폴더` 는 받아 둔 인스턴스 자리(없으면 `_raw/xbrl`). 이중 주식 클래스 합에만 쓴다."""
    n = len(기준일들)
    열글 = "DEFGHIJKLMNOP"
    us = (cf.get("facts") or {}).get("us-gaap") or {}
    ifrs = (cf.get("facts") or {}).get("ifrs-full") or {}
    통화 = 통화감지(cf.get("facts") or {})
    원천, 태그, 못찾음 = {}, {}, []
    주의 = []
    if 통화 != "USD":
        주의.append("**보고통화가 %s 입니다** — 금액은 전부 %s 단위입니다. "
                   "주당가치·시가총액을 USD 로 읽으면 환산이 통째로 어긋납니다"
                   % (통화, 통화))
    if not us and ifrs:
        주의.append("**20-F(IFRS) 발행인입니다** — us-gaap 이 없어 ifrs-full "
                   "태그로 조립했습니다(국내 DART 와 같은 태그 체계)")
    # companyfacts 가 늦게 싣는 정기 공시(실측 TSM FY2025 20-F) — submissions 가 곁에 있으면 빠진 공시를 알린다(값을 고치지 않는다)
    try:
        _sp = os.path.join(RAW, "submissions.json")
        if os.path.exists(_sp):
            import sec_xbrl보충 as _보                    # noqa: PLC0415
            _빠 = _보.빠진공시(json.load(io.open(_sp, encoding="utf-8")), cf)
            if _빠:
                주의.append("**companyfacts 가 XBRL 정기 공시 %d건을 아직 싣지 않았습니다**(%s) — 최신 열이 비거나 옛 해에서 멈춥니다. "
                           "`python 스크립트/sec_xbrl보충.py` 로 그 공시의 XBRL 인스턴스에서 보충한 뒤 다시 도십시오"
                           % (len(_빠), " · ".join("%s %s" % (x["양식"], x["접수일"]) for x in _빠)))
    except Exception:                                        # noqa: BLE001 — 알림일 뿐 조립을 막지 않는다
        pass
    if any(((x.get("양식") or "").startswith("MOPS")) for x in (cf.get("_보충") or [])):
        주의.append("**대만 공시(MOPS) 재무를 함께 조립했습니다** — `tw_원천.py` 가 넣은 인라인 XBRL 사실(ifrs-full · 대만 확장 태그 몇 줄은 표준 이름으로 다리)")
    쓴날짜 = set()          # (찾던 날, 실제로 쓴 날) — 근접으로 잡은 자리

    # **정확 일치로 찾으면 52/53주 회계연도가 통째로 빈다.** 실측(AMD): 기말이
    # 2025-12-27 처럼 매년 다르다. Apple 은 9월 결산이라 12-31 로는 아예 안 맞는다.
    # ±10일 안에서 가장 가까운 날을 쓴다 — 그 폭 안에 다른 사업연도가 들어올 수 없다.
    근접 = 10

    def _가까운(후보, 날):
        가장, 짧 = None, 10 ** 9
        for x in 후보:
            d = abs(_일수(x.get("end"), 날))
            if d <= 근접 and d < 짧:
                가장, 짧 = x, d
            elif d == 짧 and 가장 is not None:
                # 같은 거리면 나중에 접수된 것(최신 재작성)을 쓴다
                if (x.get("filed") or "") > (가장.get("filed") or ""):
                    가장 = x
        return 가장

    양식뺀, 양식대신 = {}, {}     # 재무제표 공시가 아닌 양식의 사실: 값 고르기에서 뺀 수 · 재무제표 공시 값이 없어 대신 쓴 수(양식별). 

    def _양식거름(후보, 맞음):
        """그 날 · 기간에 맞는 재무제표 공시 사실이 있으면 다른 양식 사실을 뺀다. 없으면 그대로 두고(대신 쓴 수를 적는다) 주의로 알린다."""
        밖 = [x for x in 후보 if _재무양식밖(x) and 맞음(x)]
        if not 밖:
            return 후보
        안 = [x for x in 후보 if not _재무양식밖(x)]
        안값 = {x.get("val") for x in 안 if 맞음(x)}
        쪽 = 양식뺀 if 안값 else 양식대신
        for x in 밖:
            if x.get("val") in 안값:                    # 재무제표 공시 값과 같은 사실은 알리지 않는다
                continue
            쪽.setdefault(x.get("form"), set()).add((x.get("accn"), x.get("start"), x.get("end"), x.get("val")))
        return 안 if 쪽 is 양식뺀 else 후보

    def 잔액뽑기(날):
        def f(arr):
            후보 = [x for x in arr if "start" not in x and x.get("end")]
            후보 = _양식거름(후보, lambda x: abs(_일수(x.get("end"), 날)) <= 근접)
            정 = [x for x in 후보 if x.get("end") == 날]
            if 정:
                정.sort(key=lambda x: (x.get("filed") or ""))
                return float(정[-1]["val"])
            x = _가까운(후보, 날)
            if x is None:
                return None
            쓴날짜.add((날, x.get("end")))
            return float(x["val"])
        return f

    def 흐름뽑기(시, 끝):
        def f(arr):
            후보 = [x for x in arr if x.get("start") and x.get("end")]
            후보 = _양식거름(후보, lambda x: abs(_일수(x.get("start"), 시)) <= 근접 and abs(_일수(x.get("end"), 끝)) <= 근접)
            정 = [x for x in 후보 if x.get("start") == 시 and x.get("end") == 끝]
            if 정:
                정.sort(key=lambda x: (x.get("filed") or ""))
                return float(정[-1]["val"])
            # 시작과 끝이 **둘 다** 근접해야 한다 — 끝만 맞으면 분기가 섞인다
            가까 = [x for x in 후보
                   if abs(_일수(x.get("start"), 시)) <= 근접
                   and abs(_일수(x.get("end"), 끝)) <= 근접]
            if not 가까:
                return None
            가까.sort(key=lambda x: (x.get("filed") or ""))
            쓴날짜.add((끝, 가까[-1].get("end")))
            return float(가까[-1]["val"])
        return f

    열태그 = {}     # 잔액 행의 열마다 처음 고른 태그(열 사이 태그 섞임 급변 물음이 본다)
    for 표, 뽑기들 in ((잔액표, [잔액뽑기(d) for d in 기준일들]),
                    (흐름표, [흐름뽑기(*p) for p in 흐름기간들])):
        for 행, (합산, 후보) in sorted(표.items()):
            셋, 태그들 = [], set()
            열t = []
            for i in range(n):
                if 합산:
                    v, t = _고르기(us, 후보, 뽑기들[i], 통화)
                else:
                    v, t = None, []
                    for one in 후보:
                        v, t = _고르기(us, (one,), 뽑기들[i], 통화)
                        if v is not None:
                            break
                셋.append(v)
                태그들.update(t)
                열t.append((tuple(sorted(t)), v))
            원천[str(행)] = 셋
            if 표 is 잔액표:
                열태그[str(행)] = 열t
            태그[str(행)] = sorted(태그들)
            if all(x is None for x in 셋):
                못찾음.append(행)

    # 현금 합계 태그 대체(PG): CashAndCashEquivalentsAtCarryingValue 를 2019 에 끊고 현금 · 현금성 · 제한 현금 합계
    #   (CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents 15,365)만 내서 7 이 통째로 비었다(빈필수). 그 열에 7 이 없을 때만 합계로 채운다.
    #   같은 열에 제한 현금 태그 값이 있으면 합계가 그만큼 크므로 물음(7)을 세운다(값은 빼지 않는다. 어느 쪽이 표면 줄인지는 사람이 본다)
    현금대체 = []
    if us and _현금합계대체 and "7" in 원천:
        for i in range(n):
            if 원천["7"][i] is not None:
                continue
            for t in _현금합계대체:
                v = _고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0]
                if v is None:
                    continue
                제한 = [(r, w) for r in _현금합계제한 for w in [_고르기(us, (r,), 잔액뽑기(기준일들[i]), 통화)[0]] if w]
                원천["7"][i] = v
                태그["7"] = sorted(set(태그.get("7") or []) | {t})
                현금대체.append((i, t, v, 제한))
                break
        if 현금대체:
            if 7 in 못찾음:
                못찾음.remove(7)
            주의.append("**7 현금및현금성자산을 제한 현금 포함 합계 태그로 채웠습니다**(%s). 현금 태그(%s)가 그 열에 없습니다. 합계는 제한 현금을 품는 이름이라 "
                       "재무상태표 표면 「Cash and cash equivalents」 와 같은지 보십시오%s"
                       % (" / ".join("%s열 %s %s%s" % (열글[i], t, format(int(v), ","),
                                                     (" · 제한 %s" % " · ".join("%s %s" % (r, format(int(w), ",")) for r, w in 제한)) if 제한 else "")
                                     for i, t, v, 제한 in 현금대체),
                          잔액표[7][1][0], ". 제한 현금 태그 값이 있는 열은 원천 물음(7)으로 올렸습니다" if any(x[3] for x in 현금대체) else ""))

    # 단기차입 부분 태그 합(KO): 대표 태그(ShortTermBorrowings)가 없는 열에서 회사가 「Loans and notes payable」 을
    #   상업어음(CommercialPaper)과 기타 단기차입(OtherShortTermBorrowings)으로 갈라 내면 37 이 앞 이름 하나(KO FY2023A 348)만 골랐다(표면 4,557).
    #   두 이름은 서로 배타인 부분이라 그 열에 둘 다 있으면 더한다(대표 태그가 있는 열은 그대로)
    if us and _단기차입부분태그 and "37" in 원천:
        _단합 = []
        for i in range(n):
            뽑 = 잔액뽑기(기준일들[i])
            if _고르기(us, (잔액표[37][1][0],), 뽑, 통화)[0] is not None:
                continue
            부 = [(t, _고르기(us, (t,), 뽑, 통화)[0]) for t in _단기차입부분태그]
            부 = [(t, v) for t, v in 부 if v is not None]
            if len(부) < 2:
                continue
            합 = sum(v for _t, v in 부)
            if 원천["37"][i] != 합:
                _단합.append("%s열 %s = %s" % (열글[i], " + ".join("%s %s" % (t, format(int(v), ",")) for t, v in 부), format(int(합), ",")))
            원천["37"][i] = 합
            태그["37"] = sorted(set(태그["37"]) | {t for t, _v in 부})
        if _단합:
            주의.append("**37 단기차입금을 부분 태그의 합으로 채웠습니다**(%s). 대표 태그(%s)가 없는 열에서 회사가 상업어음과 기타 단기차입을 갈라 냈습니다. "
                       "재무상태표 표면 줄(Loans and notes payable 따위)과 맞는지 보십시오" % (" / ".join(_단합), 잔액표[37][1][0]))

    # 단기차입 대체 태그(예: KO 9M26A): 회사가 기준일 열의 「Loans and notes payable」 을 NotesAndLoansPayable 73 으로만
    #   내서 37 이 비었다(앞 열은 CommercialPaper + OtherShortTermBorrowings). 대체 태그는 뜻이 넓을 수 있어, 37 이 빈 열만 채우고 다른 열에서 그 태그 값이
    #   37 과 맞는(±0.5%) 때만 쓴다(같은 줄의 다른 이름임을 겹치는 열로 확인). 주의 한 줄
    if us and _단기차입대체태그 and "37" in 원천:
        _단대 = []
        for t in _단기차입대체태그:
            빈 = [i for i in range(n) if 원천["37"][i] is None]
            if not 빈:
                break
            값 = [_고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0] for i in range(n)]
            맞 = [i for i in range(n) if 원천["37"][i] is not None and 값[i] is not None
                 and abs(값[i] - 원천["37"][i]) <= max(1.0, abs(원천["37"][i]) * 0.005)]
            if not 맞:
                continue
            for i in 빈:
                if 값[i] is not None:
                    원천["37"][i] = 값[i]
                    태그["37"] = sorted(set(태그["37"]) | {t})
                    _단대.append("%s열 %s %s(%s열에서 37 과 같음)" % (열글[i], t, format(int(값[i]), ","), "·".join(열글[j] for j in 맞)))
        if _단대:
            if 37 in 못찾음 and any(v is not None for v in 원천["37"]):
                못찾음.remove(37)
            주의.append("**37 단기차입금이 빈 열을 대체 태그로 채웠습니다**(%s). 대표 · 부분 태그가 그 열에 없습니다. 다른 열에서 같은 값으로 겹쳐 같은 줄의 다른 "
                       "이름으로 보았습니다. 재무상태표 표면 줄(Loans and notes payable 따위)과 맞는지 보십시오" % " / ".join(_단대))

    # 차원 차입(CAT): 금융 자회사를 둔 연결사가 차입을 제품 · 서비스 축(Machinery, Power & Energy · Financial Products)
    #   멤버로만 태그했다. companyfacts 는 차원 없는 사실만 실어 38 유동성장기부채(FY25 7,120)가 모든 열에서, 10-Q 열의 37 · 45 가 비었다.
    #   받아 둔 인스턴스(_raw/xbrl)에서 같은 행 태그(차례)의 축(문턱 차원차입축) 멤버 값을 모아 그 열이 비었을 때만 멤버 합으로 채운다.
    #   멤버마다 값을 `차원차입` 에 적는다(금융 부문 몫 재료). 한 멤버에 값이 엇갈리면 채우지 않고 원천 물음을 세운다
    _차폴더 = xbrl폴더 if xbrl폴더 is not None else os.path.join(RAW, "xbrl")
    차원차입, _차원채움, _차원엇갈림 = [], [], []
    if us and _차원차입행 and _차원차입축:
        for r in _차원차입행:
            if str(r) not in 원천 or r not in 잔액표:
                continue
            for i in range(n):
                # 38 의 총액 태그(DebtCurrent)는 단기차입을 품을 수 있어 그 열 37 이 비었을 때만 본다(GM: 유동 차입을
                #   DebtCurrent 하나로 부문 축에만 태깅해 37 · 38 이 모두 비었다). 채우면 주의 「38 을 총액 태그로 채운 열」 이 그 뜻을 적는다
                후보 = [t for t in 잔액표[r][1] if not (r == 38 and t in _유동차입총액 and 원천.get("37", [None] * n)[i] is not None)]
                for t in 후보:
                    d = 차원잔액(_차폴더, t, 기준일들[i], _차원차입축, 확장꼴=_차원차입확장축꼴)
                    if not d:
                        continue
                    합 = sum(v for v, _m in d["멤버"].values())
                    x = {"행": r, "열": 열글[i], "날": d["날"], "태그": t, "축": d["축"], "파일": d["파일"],
                         "부문": {m: v for v, m in d["멤버"].values()}, "합": 합, "채움": False}
                    if d["엇갈림"]:
                        x["엇갈림"] = d["엇갈림"]
                        if 원천[str(r)][i] is None:
                            _차원엇갈림.append(x)
                    elif 원천[str(r)][i] is None and d["멤버"]:
                        원천[str(r)][i] = 합
                        태그[str(r)] = sorted(set(태그.get(str(r)) or []) | {t})
                        x["채움"] = True
                        _차원채움.append(x)
                        if r in 못찾음:
                            못찾음.remove(r)
                    차원차입.append(x)
                    break
        if _차원채움:
            주의.append("**차원 태그로만 적힌 차입을 멤버 합으로 채웠습니다**(%s). companyfacts 에 차원 없는 값이 없는 열입니다. 받아 둔 인스턴스(_raw/xbrl)의 "
                       "축 멤버 값을 더했습니다. 재무상태표 표면 줄(부문별 차입 줄)과 맞는지 보십시오"
                       % " / ".join("%s열 %d %s = %s(%s, %s, 파일 %s)" % (x["열"], x["행"], x["태그"], format(int(x["합"]), ","),
                                                                    " + ".join("%s %s" % (m.split(":")[-1], format(int(v), ",")) for m, v in x["부문"].items()),
                                                                    x["축"], x["파일"]) for x in _차원채움))
    # 금융 부문 재료(CAT): 기준일 열의 부문 자산(축 문턱 금융부문축)과 차원 차입 가운데 이름이 금융 꼴(문턱 금융부문멤버꼴)인
    #   멤버의 몫. 값은 옮기지 않는다. DCF적합성 이 이 칸을 읽어 금융 부문을 따로 평가할지 묻는다(분류 · 평가 방식은 사람 몫)
    금융부문 = None
    if us and n and _금융부문멤버꼴:
        def _금융(m):
            return any(c.search("%s" % m) for c in _금융부문멤버꼴)
        자 = 차원잔액(_차폴더, "Assets", 기준일들[n - 1], _금융부문축, _금융부문곁차원) if _금융부문축 else None
        부자 = {m: v for v, m in ((자 or {}).get("멤버") or {}).values()}
        금자 = {m: v for m, v in 부자.items() if _금융(m)}
        금차 = {}
        for x in 차원차입:
            if x["열"] == 열글[n - 1]:
                for m, v in x["부문"].items():
                    if _금융(m):
                        금차[m] = 금차.get(m, 0.0) + v
        if 금자 or 금차:
            총차 = sum((원천.get(str(r)) or [None] * n)[n - 1] or 0.0 for r in _차원차입행 if str(r) in 원천)
            자총 = (원천.get("33") or [None] * n)[n - 1]
            금융부문 = {"열": 열글[n - 1], "날": 기준일들[n - 1], "자산": 금자, "부문자산": 부자, "자산총계": 자총,
                     "자산파일": (자 or {}).get("파일"), "자산축": (자 or {}).get("축"), "차입": 금차, "차입총계": 총차,
                     "차입행": list(_차원차입행),
                     "뜻": "기준일 열 부문 자산 · 차원 차입 가운데 이름이 금융 꼴(sec_원천문턱.json 금융부문멤버꼴)인 멤버. 값은 옮기지 않았다"}
            주의.append("**기준일 열에 금융 부문 멤버가 있습니다**(자산 %s / 자산총계 %s · 차입 %s / 13번 차입 합 %s). 금융 자회사의 채권 · 차입이 연결에 "
                       "섞여 있습니다. DCF적합성 이 금융 부문 몫을 묻습니다(값은 옮기지 않았습니다)"
                       % (" · ".join("%s %s" % (m.split(":")[-1], format(int(v), ",")) for m, v in 금자.items()) or "없음",
                          format(int(자총), ",") if 자총 else "?",
                          " · ".join("%s %s" % (m.split(":")[-1], format(int(v), ",")) for m, v in 금차.items()) or "없음",
                          format(int(총차), ",")))
    # 전년 동기 누계(LOW): 기준일 열이 누계(9M · 1H · 1Q)면 한 해 앞 같은 기간의 손익 흐름(10-Q 가 함께 내는 전년 누계)을
    #   `전년동기` 에 싣는다. 잔여기간.py 전년 동기 길의 재료다(국내 dart_원천 의 같은 칸과 같은 꼴 · 값은 태그 그대로, 뒤의 보정 없음). 못 찾으면 비우고 주의
    전년동기 = None
    if us and n and 흐름기간들 and _일수(흐름기간들[-1][1], 흐름기간들[-1][0]) < 350:
        def _한해앞(d):
            y, m, dd = (int(x) for x in d[:10].split("-"))
            try:
                return datetime.date(y - 1, m, dd).isoformat()
            except ValueError:                                # 2월 29일
                return datetime.date(y - 1, m, 28).isoformat()
        앞시, 앞끝 = _한해앞(흐름기간들[-1][0]), _한해앞(흐름기간들[-1][1])
        전 = {}
        _쓴앞 = set(쓴날짜)                                   # 이 셈의 근접은 열 날짜 알림에 넣지 않는다
        for 행, (합산, 후보) in sorted(흐름표.items()):
            뽑 = 흐름뽑기(앞시, 앞끝)
            if 합산:
                v, _t = _고르기(us, 후보, 뽑, 통화)
            else:
                v = None
                for one in 후보:
                    v, _t = _고르기(us, (one,), 뽑, 통화)
                    if v is not None:
                        break
            if v is not None:
                전[str(행)] = v
        쓴날짜.intersection_update(_쓴앞)
        if 전.get("62") is not None:
            전년동기 = {"설명": "기준일 누계 열의 전년 같은 기간 누계(%s ~ %s, ±%d일 근접 · 손익 흐름 줄만 · 태그 값 그대로 · 통화 단위)" % (앞시, 앞끝, 근접),
                     "기간": [앞시, 앞끝], "원천": 전}
        else:
            주의.append("**전년 동기 누계(%s ~ %s) 매출을 찾지 못했습니다.** 잔여기간.py 전년 동기 길의 재료가 없습니다. 10-Q 손익의 전년 누계 열을 "
                       "관측.잔여기간.전년동기누계 에 적으십시오" % (앞시, 앞끝))
    # 주식수 칸마다의 출처: 어느 태그 · 어느 날 사실 · 어느 공시. `공시채움.py` ⑤ 가 95 · 96 을 옮길 때 근거에 적는다
    주식출처 = {str(행): [None] * n for 행 in 주식표}

    def _사실(t, 날, ns=None):
        """잔액 태그 `t` 의 그 날(없으면 근접 안 가장 가까운) 사실 하나: {날 · 양식 · 접수일} | None. 잔액뽑기와 같은 고름."""
        arr = (((ns if ns is not None else us).get(t) or {}).get("units") or {}).get("shares") or []
        후보 = [x for x in arr if "start" not in x and x.get("end")]
        정 = sorted((x for x in 후보 if x.get("end") == 날), key=lambda x: (x.get("filed") or ""))
        x = 정[-1] if 정 else _가까운(후보, 날)
        return {"날": x.get("end"), "양식": x.get("form"), "접수일": x.get("filed")} if x else None

    for 행, 후보 in sorted(주식표.items()):
        셋, 태그들 = [], set()
        for i in range(n):
            v, t = None, []
            for one in 후보:
                v, t = _고르기(us, (one,), 잔액뽑기(기준일들[i]))
                if v is not None:
                    주식출처[str(행)][i] = dict(_사실(one, 기준일들[i]) or {}, 어떻게="us-gaap:%s(재무상태표)" % one)
                    break
            셋.append(v)
            태그들.update(t)
        원천[str(행)] = 셋
        태그[str(행)] = sorted(태그들)
        if all(x is None for x in 셋):
            못찾음.append(행)

    # 옛 열의 주식수가 분할 · 병합 전 값일 수 있다(2026-12-04 FAST: 2025 2:1 분할. 열을 늘리면 FY2023 95 가 분할 전 571,982,367 로 잡힌다).
    #   값은 그대로 두고 알린다: 이웃 열과 두 배 가까이 벌어지면 분할 의심
    for 행 in sorted(주식표):
        벌 = 원천.get(str(행)) or []
        튐 = [i for i in range(1, len(벌)) if 벌[i - 1] and 벌[i] and not (_분할띠[0] <= 벌[i] / 벌[i - 1] <= _분할띠[1])]
        if 튐:
            주의.append("**%d행 %s: %s열이 앞 열과 %.2f배로 벌어졌습니다(주식 분할 · 병합 의심).** 옛 열은 분할 전 공시 값일 수 있습니다. "
                       "주당 비교에 쓰려면 분할 비율로 맞추십시오(값은 고치지 않았습니다)"
                       % (행, 행이름.get(행, ""), "·".join(열글[i] for i in 튐), 벌[튐[0]] / 벌[튐[0] - 1]))

    # ── 20-F 폴백 — us-gaap 에서 못 찾은 행을 ifrs-full 로 다시 찾는다 ──────
    if ifrs:
        for 뭉치, 뽑기들 in ((IFRS잔액표, [잔액뽑기(d) for d in 기준일들]),
                         (IFRS흐름표, [흐름뽑기(*p) for p in 흐름기간들])):
            for 행, (합산, 후보) in sorted(뭉치.items()):
                if 행 not in 못찾음:
                    continue
                셋, 태그들 = [], set()
                for i in range(n):
                    if 합산:
                        v, t = _고르기(ifrs, 후보, 뽑기들[i], 통화)
                    else:
                        v, t = None, []
                        for one in 후보:
                            v, t = _고르기(ifrs, (one,), 뽑기들[i], 통화)
                            if v is not None:
                                break
                    셋.append(v)
                    태그들.update(t)
                if any(x is not None for x in 셋):
                    원천[str(행)] = 셋
                    태그[str(행)] = ["ifrs:%s" % x for x in sorted(태그들)]
                    못찾음.remove(행)

    # ── **없으면 산술로 구한다.** 지어내는 것이 아니라 재무제표의 셈이다 ──────
    def _값(행, i):
        벌 = 원천.get(str(행)) or [None] * n
        return 벌[i] if i < len(벌) else None

    def _채우기(행, 만들기, 어떻게):
        벌 = 원천.get(str(행)) or [None] * n
        바뀜 = False
        for i in range(n):
            if 벌[i] is None:
                v = 만들기(i)
                if v is not None:
                    벌[i] = v
                    바뀜 = True
        if 바뀜:
            원천[str(행)] = 벌
            태그[str(행)] = (태그.get(str(행)) or []) + ["계산: %s" % 어떻게]
            if 행 in 못찾음:
                못찾음.remove(행)
            주의.append("**%d행 %s 을(를) 계산으로 채웠습니다** — %s. "
                       "태그가 없어 산술로 구한 값입니다"
                       % (행, 행이름.get(행, ""), 어떻게))

    # ── **판관비(65) 를 잔여와 맞댄다** (2026-09-13, CRM 실측) ─────────────────
    # 합산 계열(SG&A·G&A·S&M·R&D)만 더하면 **구조조정비 같은 별도 영업비용 줄이 빠진다.**
    # 실측(CRM): 21,586/23,338/12,407 — 원문 총영업비용 22,047/23,924/12,581 과 461/586/174
    # (Restructuring) 차이. 스캐폴드 66 = 64 − 65 라 **영업이익이 그만큼 과대**해진다.
    # 잔여(매출 − 매출원가 − 영업이익, 셋 다 태그)가 있을 때만 고친다 — 잔여가 곧 정의상 총영업비용이다.
    #   ① `OperatingExpenses` 가 잔여와 맞으면 그것을 쓴다 (뜻이 회사마다 갈리는 태그라 **맞을 때만**)
    #   ② 합산 + 구조조정비(`RestructuringCharges` 등)가 잔여와 맞으면 그것을 쓴다
    #   ③ 둘 다 아니면 값을 두고 갭을 `주의` 에 적는다 — 메우지 않는다
    #   (TXN) ② 의 태그는 `sec_원천문턱.json` 판관잔여닫기태그(us-gaap, 부호 + 는 비용 · - 는 이익)와
    #   판관잔여닫기확장꼴(회사 확장 태그 이름 꼴, 받아 둔 XBRL 인스턴스에서 읽는다. companyfacts 는 확장 태그를 싣지 않는다).
    #   실측 TXN: 「Restructuring charges/other」 는 txn:RestructuringChargesAndOtherNet(FY2024 -124 이익 · FY2025 117), 9M26 은
    #   BusinessCombinationAcquisitionRelatedCosts 41. 한 태그로 안 닫히면 판관잔여닫기묶음 개까지 묶어 보고, 같은 크기의 묶음이 둘 이상 닫히면 고치지 않는다
    import itertools                                         # noqa: PLC0415
    인흐름 = 인스턴스흐름(xbrl폴더 if xbrl폴더 is not None else os.path.join(RAW, "xbrl"))

    def _인값(개념, 시, 끝):
        가 = [x for x in 인흐름.get(개념) or [] if abs(_일수(x[0], 시)) <= 근접 and abs(_일수(x[1], 끝)) <= 근접]
        return sorted(가, key=lambda x: x[3])[-1][2] if 가 else None

    def _닫기후보(i, 기간=None):
        시, 끝 = 기간 or 흐름기간들[i]
        낸 = []
        # SG&A 태그가 R&D 를 품는 회사(손익 표면에 R&D 줄이 없고 주석에만 R&D 를 적음)는 합산이 R&D 를 두 번 센다.
        #   그 열에 SG&A 와 함께 더한 부분 태그(문턱 판관품는부분태그)를 「뺄 후보」 로 둔다. 잔여와 맞을 때만 뺀다(다른 후보와 묶음 포함)
        sga = _고르기(us, ("SellingGeneralAndAdministrativeExpense",), 흐름뽑기(시, 끝), 통화)[0] if us else None
        if sga:
            for t in _판관품는부분:
                v, _t = _고르기(us, (t,), 흐름뽑기(시, 끝), 통화)
                if v:
                    낸.append(("빼기:%s" % t, -v))
        for 부호, t in _판관닫기:
            v, _t = _고르기(us, (t,), 흐름뽑기(시, 끝), 통화)
            if v is None:
                v = _인값("us-gaap:%s" % t, 시, 끝)
            if v:
                낸.append((t, v if 부호 == "+" else -v))
        for 개념 in sorted(인흐름):
            ns, _, 이름 = 개념.partition(":")
            if ns in ("us-gaap", "ifrs-full", "dei", "srt"):
                continue
            for 부호, 꼴 in _판관닫기확장:
                if 꼴.search(이름):
                    v = _인값(개념, 시, 끝)
                    if v:
                        낸.append((개념, v if 부호 == "+" else -v))
                    break
        return 낸
    판관보정 = []
    for i in range(n):
        매, 원, 영 = _값(62, i), _값(63, i), _값(66, i)
        if None in (매, 원, 영) or not 매:
            continue
        잔여 = 매 - 원 - 영
        판 = _값(65, i)
        허용 = max(1.0, abs(매) * 0.0005)
        if 판 is not None and abs(판 - 잔여) <= 허용:
            continue
        oe, _t = _고르기(us, ("OperatingExpenses",), 흐름뽑기(*흐름기간들[i]), 통화)
        새, 어떻게 = None, None
        if oe is not None and abs(oe - 잔여) <= 허용:
            새, 어떻게 = oe, "OperatingExpenses(잔여와 일치)"
        elif 판 is not None:
            후 = _닫기후보(i)
            for k in range(1, _판관닫기묶음 + 1):
                맞 = [c for c in itertools.combinations(후, k) if abs(판 + sum(v for _t, v in c) - 잔여) <= 허용]
                # 같은 줄을 두 이름(OtherCostAndExpenseOperating · OtherSellingGeneralAndAdministrativeExpense)으로 같은 금액을 낸 열은
                #   묶음이 둘이어도 더하는 값이 같다. 값이 모두 같으면 앞 묶음 하나로 본다(값이 갈리면 종전처럼 고르지 않는다)
                if len(맞) > 1 and all(sorted(round(v) for _t, v in c) == sorted(round(v) for _t, v in 맞[0]) for c in 맞[1:]):
                    맞 = 맞[:1]
                if len(맞) == 1:
                    새 = 판 + sum(v for _t, v in 맞[0])
                    어떻게 = "합산 %s(잔여와 일치)" % " ".join(("- %s(SG&A 안)" % t[3:]) if t.startswith("빼기:") else
                                                         "%s %s" % ("+" if v >= 0 else "-", t) for t, v in 맞[0])
                    break
                if 맞:
                    주의.append("**65행 판관비 %s열을 닫는 태그 묶음이 %d개입니다**(%s). 고르지 않았습니다. 손익 원문의 영업비용 줄로 고르십시오"
                               % (열글[i], len(맞), " / ".join(" + ".join(t for t, _v in c) for c in 맞)))
                    break
        if 새 is not None:
            판관보정.append((i, 판, 새, 어떻게))
            벌 = 원천.get("65") or [None] * n
            벌[i] = 새
            원천["65"] = 벌
            if 65 in 못찾음:
                못찾음.remove(65)
        else:
            주의.append("**65행 판관비 %s열이 잔여(매출 − 매출원가 − 영업이익)와 %s 벌어졌습니다**"
                       "(매출의 %.2f%%). 총영업비용 태그로도 구조조정 · 기타 영업손익 태그(sec_원천문턱.json 판관잔여닫기태그 · 확장꼴)로도 안 닫힙니다. "
                       "10-K/10-Q 손익의 영업비용 줄을 원문으로 세십시오"
                       % (열글[i], format(int((판 or 0) - 잔여), ","),
                          abs((판 or 0) - 잔여) / abs(매) * 100))
    # 전년 동기 65(예: KO): 전년동기 칸은 태그 값 그대로라 기준일 열에서 닫은 별도 영업비용 줄
    #   (OtherCostAndExpenseOperating 202)이 빠져 전년 동기 손익이 닫히지 않았다. 같은 규칙(총영업비용 태그 · 닫기 후보 묶음, 하나로 맞을 때만)으로 닫는다
    if 전년동기 and isinstance(전년동기.get("원천"), dict):
        _쓴앞65 = set(쓴날짜)                                 # 이 셈의 근접은 열 날짜 알림에 넣지 않는다(전년 동기 칸과 같이)
        전원 = 전년동기["원천"]
        매, 원, 영, 판 = (전원.get(str(r)) for r in (62, 63, 66, 65))
        if None not in (매, 원, 영, 판) and 매:
            잔여 = 매 - 원 - 영
            허용 = max(1.0, abs(매) * 0.0005)
            if abs(판 - 잔여) > 허용:
                기간 = tuple(전년동기["기간"])
                oe, _t = _고르기(us, ("OperatingExpenses",), 흐름뽑기(*기간), 통화)
                새, 어떻게 = None, None
                if oe is not None and abs(oe - 잔여) <= 허용:
                    새, 어떻게 = oe, "OperatingExpenses(잔여와 일치)"
                else:
                    후 = _닫기후보(None, 기간)
                    for k in range(1, _판관닫기묶음 + 1):
                        맞 = [c for c in itertools.combinations(후, k) if abs(판 + sum(v for _t, v in c) - 잔여) <= 허용]
                        if len(맞) > 1 and all(sorted(round(v) for _t, v in c) == sorted(round(v) for _t, v in 맞[0]) for c in 맞[1:]):
                            맞 = 맞[:1]
                        if len(맞) == 1:
                            새 = 판 + sum(v for _t, v in 맞[0])
                            어떻게 = "합산 %s(잔여와 일치)" % " ".join(("- %s(SG&A 안)" % t[3:]) if t.startswith("빼기:") else
                                                                 "%s %s" % ("+" if v >= 0 else "-", t) for t, v in 맞[0])
                        if 맞:
                            break
                if 새 is not None:
                    전원["65"] = 새
                    전년동기["보정"] = {"65": {"전": 판, "후": 새, "어떻게": 어떻게}}
                    주의.append("**전년 동기 65 판관비를 잔여에 맞춰 바꿨습니다**(%s ~ %s, %s 에서 %s, %s). 기준일 열과 같은 규칙입니다"
                               % (기간[0], 기간[1], format(int(판), ","), format(int(새), ","), 어떻게))
                elif not any(z.startswith("**65행 판관비 ") and "벌어졌습니다" in z for z in 주의):
                    주의.append("**전년 동기 65 판관비가 잔여(매출 - 매출원가 - 영업이익)와 %s 벌어졌습니다**(%s ~ %s). 닫는 태그를 못 찾았습니다. "
                               "10-Q 손익의 전년 누계 열 영업비용 줄을 원문으로 세십시오" % (format(int(판 - 잔여), ","), 기간[0], 기간[1]))
        쓴날짜.intersection_update(_쓴앞65)
    if 판관보정:
        뺀 = [x for x in 판관보정 if "(SG&A 안)" in x[3]]
        if 뺀:
            주의.append("**65행 판관비에서 SG&A 안에 든 부분 태그를 뺐습니다**(%s열). SG&A 태그가 R&D 를 품는 회사라 합산이 두 번 셉니다(손익 표면에 R&D 줄이 "
                       "없고 주석에만 R&D 금액이 있는 꼴). 뺀 값이 잔여(매출 − 매출원가 − 영업이익)와 맞을 때만 뺐습니다. 손익 표면 줄로 확인하십시오"
                       % "·".join(열글[x[0]] for x in 뺀))
        태그["65"] = sorted(set(태그.get("65") or [])) + sorted({"보정: %s" % x[3] for x in 판관보정})
        주의.append("**65행 판관비를 잔여에 맞춰 바꿨습니다** — %s. 합산 계열(SG&A·R&D·S&M·G&A)이 "
                   "구조조정비 같은 별도 영업비용 줄을 빠뜨려 스캐폴드 66(=64−65)이 과대해지는 자리입니다"
                   "(실측 CRM: Restructuring 461/586/174)"
                   % " · ".join("%s열 %s 에서 %s(%s)" % (열글[i], format(int(a or 0), ","),
                                                     format(int(b), ","), c)
                                for i, a, b, c in 판관보정))

    # ── **받을 행이 없는 태그**(TXN) ─────────────────
    # 정부 보조(CHIPS 장려금) · 투자세액공제(ITC) 같은 흐름은 13번에 받을 행이 없다(모형에 새 구조를 두지 않는다). 실적 열 기간에 값이 있으면
    # 알린다. 어느 행(설비투자 차감 · 기타 · 법인세)에 둘지는 사람이 정한다. 태그 이름 꼴은 sec_원천문턱.json 받을행없음꼴 · 받을행없음제외꼴
    if _받을행없음:
        본다 = {}
        for t, 자료 in us.items():
            if any(p.search(t) for p in _받을행없음) and not any(p.search(t) for p in _받을행없음제외):
                for i in range(n):
                    v, _t = _고르기(us, (t,), 흐름뽑기(*흐름기간들[i]), 통화)
                    if v:
                        본다.setdefault("us-gaap:%s" % t, {})[i] = v
        for 개념 in sorted(인흐름):
            이름 = 개념.split(":", 1)[-1]
            if 개념 in 본다 or not any(p.search(이름) for p in _받을행없음) or any(p.search(이름) for p in _받을행없음제외):
                continue
            for i in range(n):
                v = _인값(개념, *흐름기간들[i])
                if v:
                    본다.setdefault(개념, {})[i] = v
        if 본다:
            주의.append("**13번에 받을 행이 없는 흐름 태그에 값이 있습니다**(정부 보조 · 투자세액공제 꼴): %s. 모형은 이 흐름을 따로 담지 않습니다. "
                       "설비투자에서 뺄지 · 기타로 둘지 · 법인세로 볼지 사람이 정하고 그 행의 근거에 적으십시오"
                       % " · ".join("%s %s" % (개념, " ".join("%s열 %s" % (열글[i], format(int(v), ",")) for i, v in sorted(칸.items())))
                                    for 개념, 칸 in sorted(본다.items())))

    # ── **77행 상각은 세 열을 한 범위(한 태그)로 잡는다** (2026-09-13, CRM 실측) ─────────
    # 옛 판은 열마다 후보를 앞에서부터 훑어 **열마다 다른 태그**가 잡혔다. 실측(CRM):
    # D·E 는 `DepreciationDepletionAndAmortization`(유형자산 상각만 1,000/1,200), F 는 10-Q 에 그 태그가
    # 없어 `DepreciationAndAmortization`(현금흐름표 전체 1,951 — 인수무형 상각 포함)이 잡혔다.
    # 상각률·CapEx 비율이 F 열에서만 세 배로 튄다. 그래서:
    #   ① 세 열을 다 가진 후보 중 **목록 앞의 것**을 기준 태그로 삼는다(없으면 가장 많은 열을 가진 것)
    #   ② 기준 태그가 빈 열은 **다른 태그가 기준 태그와 겹치는 열에서 값이 맞을 때만**(±0.5%) 메운다
    #      — 같은 범위라는 증거가 있을 때만 잇는다(sec_앵커 의 이음 규칙과 같다)
    #   ③ 못 메운 열은 비우고 적는다
    _상각물음 = []
    if not any("ifrs:" in t for t in (태그.get("77") or [])):
        후보77 = 흐름표[77][1]
        값표 = {}
        for t in 후보77:
            값표[t] = [_고르기(us, (t,), 흐름뽑기(*흐름기간들[i]), 통화)[0] for i in range(n)]
        가진수 = {t: sum(1 for v in 값표[t] if v is not None) for t in 후보77}
        if any(가진수.values()):
            기준 = sorted(후보77, key=lambda t: (-(가진수[t] == n), -가진수[t],
                                              후보77.index(t)))[0]
            # 목록 앞의 DepreciationDepletionAndAmortization 이 부분 상각(457)이고 현금흐름표 전체는 DepreciationAndAmortization
            #   (2,199)였다. 같은 열을 다 가진 다른 후보가 모든 열에서 기준의 `상각태그전환배` 배를 넘고 78(무형상각)이 비었으면 그 후보를 기준으로 삼는다
            #   (78 이 차 있으면 큰 태그가 무형상각을 품어 두 번 셀 수 있어 바꾸지 않고 아래 2배 주의만 남는다)
            if not any(v is not None for v in (원천.get("78") or [])):
                for t in 후보77:
                    if t == 기준 or 가진수[t] < 가진수[기준]:
                        continue
                    겹 = [i for i in range(n) if 값표[t][i] and 값표[기준][i]]
                    if 겹 and len(겹) == 가진수[기준] and all(값표[t][i] > 값표[기준][i] * _상각전환배 for i in 겹):
                        주의.append("**77행 상각 기준 태그를 `%s` 에서 `%s` 로 바꿨습니다**: 모든 열에서 %.0f배를 넘고(%s 대 %s) 78행이 비어 "
                                   "앞 태그는 부분 상각(일부 자산 · 부문)으로 봅니다. 원문 현금흐름표 상각 줄과 맞는지 보십시오"
                                   % (기준, t, _상각전환배, " / ".join(format(int(값표[기준][i]), ",") for i in 겹),
                                      " / ".join(format(int(값표[t][i]), ",") for i in 겹)))
                        기준 = t
                        break
            셋 = list(값표[기준])
            쓴 = [기준]
            for i in range(n):
                if 셋[i] is not None:
                    continue
                for t in 후보77:
                    if t == 기준 or 값표[t][i] is None:
                        continue
                    겹 = [j for j in range(n) if 셋[j] is not None and 값표[t][j] is not None]
                    if 겹 and all(abs(값표[t][j] - 셋[j]) <= abs(셋[j]) * 0.005 for j in 겹):
                        셋[i] = 값표[t][i]
                        쓴.append(t)
                        break
            옛태그 = sorted(태그.get("77") or [])
            옛값 = list(원천.get("77") or [None] * n)
            원천["77"] = 셋
            태그["77"] = sorted(set(쓴))
            if 옛값 != 셋:
                주의.append(
                    "**77행 상각을 한 범위로 통일했습니다** — 옛 조립은 열마다 다른 태그(%s)를 잡아 %s 였고, "
                    "이제 기준 태그 `%s` 로 %s 입니다. 다른 태그로는 기준 태그와 겹치는 열에서 값이 맞을 때만 "
                    "메웁니다(실측 CRM: 유형자산분 1,000/1,200 과 현금흐름표 전체 1,951 이 한 줄에 섞였다)"
                    % (" · ".join(옛태그) or "없음",
                       " / ".join("—" if v is None else format(int(v), ",") for v in 옛값), 기준,
                       " / ".join("—" if v is None else format(int(v), ",") for v in 셋)))
            if any(v is None for v in 셋):
                주의.append("**77행 상각 %s열이 비었습니다** — 기준 태그 `%s` 가 그 기간에 없고, 같은 범위라고 "
                           "확인되는 다른 태그도 없습니다. 원문 현금흐름표로 채우십시오(범위가 다른 태그로 "
                           "메우지 않습니다)" % ("·".join(열글[i] for i in range(n) if 셋[i] is None), 기준))
            if 77 in 못찾음 and any(v is not None for v in 셋):
                못찾음.remove(77)
            # 77 이 상각 합계 꼴이고 78(무형자산상각)이 따로 잡혔으면 77 에서 78 을 뺀다 — 엔진은 실적 상각을 77 + 78 로 더하므로
            #   합계를 그대로 두면 무형상각이 두 번 실린다(국내는 77 + 78 = 유형 · 사용권 · 무형 상각 전부. 동인원천의 579 도 같은 합계 태그다).
            #   78 이 77 보다 작은 열에서만 뺀다(78 ≥ 77 이면 두 태그의 범위가 달라 합계 − 부분이 아니다 — 그대로 두고 적는다)
            합계꼴 = ("DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
                    "DepreciationAmortizationAndAccretionNet")
            칠팔 = list(원천.get("78") or [None] * n)
            # 합계꼴 태그라도 회사 라벨 · 원문 줄 이름이 「excluding amortization of intangible assets」 면 78 을 담지 않는다.
            #   뜻을 가린 뒤에만 뺀다. 제외면 빼지 않고, 가리지 못하면 종전대로 빼되 주의와 원천 물음(77)을 세운다
            범위, 범위근거 = ("", [])
            if 기준 in 합계꼴 and any(v is not None for v in 칠팔):
                범위, 범위근거 = 상각범위(기준, xbrl폴더=xbrl폴더)
                근글 = " / ".join("%s 「%s」" % (a, b[:120]) for a, b in 범위근거[:3]) or "라벨 · 원문 줄 못 찾음"
                if 범위 == "제외":
                    주의.append("**77행에서 78행(무형자산상각)을 빼지 않았습니다.** 기준 태그 `%s` 는 회사 라벨 · 원문 줄 이름이 무형자산상각을 뺀 상각입니다"
                               "(%s). 77 + 78 이 현금흐름표 상각 전체입니다. 77: %s"
                               % (기준, 근글, " / ".join("빈칸" if v is None else format(int(v), ",") for v in 원천["77"])))
                elif 범위 == "모름":
                    _상각물음.append((원천["77"][n - 1] if 원천["77"][n - 1] is not None else next((v for v in 원천["77"] if v is not None), None),
                                  "77 감가상각비 기준 태그 %s 가 78 무형자산상각을 담는지 라벨 · 원문 줄 이름으로 가리지 못했습니다(%s). 담는다고 보고 77 에서 78 을 뺐습니다. "
                                  "원문 현금흐름표 상각 줄 이름으로 확인해 무형상각을 뺀 줄이면 77 을 태그 값 그대로 적고 근거를 적거나, 담는 줄이면 그 까닭을 사유로 적습니다"
                                  % (기준, 근글)))
            if 기준 in 합계꼴 and any(v is not None for v in 칠팔) and 범위 != "제외":
                뺀값 = list(원천["77"])
                뺀열, 못뺀열 = [], []
                for i in range(n):
                    if 뺀값[i] is None or 칠팔[i] is None:
                        continue
                    if 0 <= 칠팔[i] < 뺀값[i]:
                        뺀값[i] = 뺀값[i] - 칠팔[i]
                        뺀열.append(i)
                    else:
                        못뺀열.append(i)
                if 뺀열:
                    주의.append("**77행에서 78행(무형자산상각)을 뺐습니다** — 기준 태그 `%s` 는 현금흐름표 상각 합계라 78 을 담고 있습니다. "
                               "엔진이 77 + 78 로 더하므로 그대로 두면 무형상각이 두 번 실립니다. 77 = 합계 − 78: %s(%s열)"
                               % (기준, " / ".join("—" if v is None else format(int(v), ",") for v in 뺀값),
                                  "·".join(열글[i] for i in 뺀열)))
                    원천["77"] = 뺀값
                if 못뺀열:
                    주의.append("**77행(`%s`)과 78행의 범위를 확인하십시오** — %s열은 78 이 77 이상이라 합계 − 부분으로 보지 않고 그대로 두었습니다"
                               % (기준, "·".join(열글[i] for i in 못뺀열)))
            if 기준 in ("DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
                      "DepreciationAmortizationAndAccretionNet") and \
                    all(v is None for v in (원천.get("78") or [None] * n)):
                주의.append("**77행이 `%s`(현금흐름표 상각 합계일 수 있다)이고 78행(무형자산상각)이 비었습니다** — "
                           "77 에 인수무형 상각이 들어 있을 수 있습니다. 손익 각주·무형자산 주석의 상각액으로 "
                           "떼어 78 에 두십시오(실측 CRM: 3,477 − 인수무형 1,651 = 1,826)" % 기준)

    # 영업이익 = 매출 − 매출원가 − 판관비. 「Operating income」 소계를 XBRL 에 안 내는
    # 회사가 미국에는 흔하다(제약·에너지·리츠·보험).
    def _영업(i):
        매, 원, 판 = _값(62, i), _값(63, i), _값(65, i)
        if 매 is None:
            return None
        # 원가(63)가 비면 계산하지 않는다 — 실측(XOM): 63 이 없는데 판관만 빼서
        # 영업이익 195,988(매출의 97%)이 나왔고 범위 검사(±100%)도 통과해 버렸다.
        # 판관(65)만 빈 것은 허용한다 — 63 이 총비용 꼴인 회사(LMT)가 있다.
        if 원 is None:
            return None
        후 = 매 - 원 - (판 or 0.0)
        # 매출 대비 −100%~+100% 밖이면 재료 중 하나가 다른 뜻이다. **버린다.**
        return 후 if (매 and -1.0 <= 후 / 매 <= 1.0) else None
    _채우기(66, _영업, "매출 − 매출원가 − 판관비")

    # 폴백 2단 — 63(원가)이 없는 회사(XOM·CVX 꼴: 원유구입 등 커스텀 스택)는
    # **총비용(CostsAndExpenses)에서 이자를 되돌려** 재구성한다. 이자가 총비용에
    # 없는 회사(별도 표기)면 그대로 빼기만 한다 — 어느 쪽인지 결과에 적는다.
    def _영업2(i):
        매 = _값(62, i)
        if 매 is None:
            return None
        총, _ = _고르기(us, ("CostsAndExpenses",), 흐름뽑기(*흐름기간들[i]), 통화)
        if 총 is None:
            return None
        이자, _ = _고르기(us, ("InterestExpense",), 흐름뽑기(*흐름기간들[i]), 통화)
        후 = 매 - 총 + (이자 or 0.0)
        return 후 if -1.0 <= 후 / 매 <= 1.0 else None
    if any(v is None for v in (원천.get("66") or [None] * n)):
        _채우기(66, _영업2, "매출 − 총비용(CostsAndExpenses) + 이자(폴백 2단)")

    # 부채총계 = 자산총계 − 자본총계(비지배 포함). `Liabilities` 를 안 내는 회사가 있다.
    def _부채(i):
        자산 = _값(33, i)
        자본, _ = _고르기(us, ("StockholdersEquityIncludingPortionAttributableTo"
                            "NoncontrollingInterest", "StockholdersEquity"),
                       잔액뽑기(기준일들[i]))
        if 자산 is None or 자본 is None:
            return None
        return 자산 - 자본
    _채우기(55, _부채, "자산총계 − 자본총계(비지배 포함)")

    # **이중 주식(Class A/B): 클래스별 기말 주식수의 합** (NKE).
    #   companyfacts 에는 클래스 축이 붙은 사실이 없어 97 이 비고, 옛 판은 가중평균 기본 + 희석을 더한 2,967.8M 을 넣었다(실제 약 1,483M).
    #   클래스 합은 **서로 다른 주식의 합이라 맞는 합**이다. 기본 · 희석 가중평균은 같은 주식을 두 번 센 것이라 더하지 않는다(아래 가중 길).
    #   받아 둔 인스턴스(`_raw/xbrl`, sec_부문 · sec_xbrl보충 이 받는다)에 그 날 클래스가 둘 이상일 때만 쓴다. 표지(dei)보다 먼저 본다:
    #   이중 주식 회사의 차원 없는 dei 는 한 클래스 값이거나 낡았다(실측 NKE: 2015 Class B 855M)
    클표, 클파일 = 클래스주식(xbrl폴더 if xbrl폴더 is not None else os.path.join(RAW, "xbrl"))
    클쓴 = {}

    def _클래스합(i):
        날 = 기준일들[i]
        칸 = 클표.get(날)
        if not 칸:
            가 = sorted((abs(_일수(d, 날)), d) for d in 클표 if abs(_일수(d, 날)) <= 근접)
            칸 = 클표.get(가[0][1]) if 가 else None
        if not 칸 or len(칸) < 2:
            return None
        클쓴[i] = 칸
        주식출처["97"][i] = {"어떻게": "주식 클래스별 기말 유통주식수의 합(XBRL 인스턴스 · 주식 클래스 축)", "날": 날 if 날 in 클표 else 가[0][1],
                          "접수번호": " · ".join(sorted({"%s" % v[1] for v in 칸.values() if v[1]}))}
        return sum(v[0] for v in 칸.values())
    if 97 in 못찾음 or any(x is None for x in (원천.get("97") or [None] * n)):
        _채우기(97, _클래스합, "주식 클래스별 기말 유통주식수의 합(받아 둔 XBRL 인스턴스의 CommonStockSharesOutstanding · 주식 클래스 축 · "
                              "재무상태표 반올림 단위 그대로)")
    if 클쓴:
        주의.append("**97행 유통주식수를 주식 클래스별 기말 주식수의 합으로 채웠습니다**: %s. 클래스가 다른 주식이라 더한 값입니다. "
                   "재무상태표 표시 단위(대개 백만 주)로 반올림된 값이니 정밀한 분모는 10-Q 표지 클래스별 주식수로 맞추십시오(인스턴스 %s)"
                   % (" · ".join("%s열 %s" % (열글[i], " + ".join("%s %s" % (m.split(":")[-1].replace("Member", ""), format(int(v[0]), ","))
                                                                for m, v in sorted(칸.items())))
                                 for i, 칸 in sorted(클쓴.items())), " · ".join(클파일)))

    # 유통주식수 — `dei` 네임스페이스의 표지 값이 가장 정확하다(10-K 표지의 그 숫자다).
    dei = (cf.get("facts") or {}).get("dei") or {}
    def _주식(i):
        arr = ((dei.get("EntityCommonStockSharesOutstanding") or {})
               .get("units") or {}).get("shares") or []
        후보 = [x for x in arr if x.get("end")]
        if not 후보:
            return None
        후보.sort(key=lambda x: (x.get("end") or ""))
        # 기준일보다 뒤로 넘어가지 않는 마지막 값
        쓸 = [x for x in 후보 if (x.get("end") or "") <= 기준일들[i]] or 후보[:1]
        # **낡은 표지를 무경고로 쓰지 않는다** — 실측(V): dei 표지가 2010년에서
        # 멈춰 있어(클래스별 커스텀 축 공시로 전환) Class A 만 세던 16년 전 값
        # 469M 이 분모가 됐고 주당가치가 4배 부풀었다. 표지가 기준일에서 550일
        # (약 1.5년) 넘게 낡았으면 버리고 빈 채로 낸다 — 원문 표지를 열라는 신호다.
        끝 = 쓸[-1].get("end") or ""
        기준 = 기준일들[i] or ""
        if 끝 and 기준:
            import datetime as _dt
            낡음 = (_dt.date.fromisoformat(기준) - _dt.date.fromisoformat(끝)).days
            if 낡음 > 550:
                주의.append("**97행 dei 표지가 %d일 낡아 버렸습니다**(%s — 기준일 %s). "
                          "클래스별 커스텀 공시로 전환한 회사면 companyfacts 에 최신 "
                          "주식수가 없습니다 — 10-Q 원문 표지에서 클래스별로 세십시오"
                          % (낡음, 끝, 기준))
                return None
        주식출처["97"][i] = {"어떻게": "dei:EntityCommonStockSharesOutstanding(보고서 표지)", "날": 끝 or None,
                          "양식": 쓸[-1].get("form"), "접수일": 쓸[-1].get("filed")}
        return float(쓸[-1]["val"])
    _채우기(97, _주식, "dei:EntityCommonStockSharesOutstanding(표지 기재)")

    # **이중 주식 구조면 클래스별로 갈려 집계에서 빠진다.** 실측(META): dei 에
    # `EntityPublicFloat` 만 있고 주식수가 없다. 그때는 가중평균을 쓰되 **그것이
    # 기말 유통주식수가 아니라는 사실을 밝힌다** — 주당가치의 분모라 차이가 값에 얹힌다.
    #    옛 판은 기본 · 희석 두 태그를 `_고르기` 합산으로 더해 NKE 97 이 2,967.8M(기본 1,483.6M + 희석 1,484.2M)이 됐다.
    #   기본과 희석은 같은 주식을 두 번 센 것이다. **기본을 쓰고 기본이 없는 열만 희석을 쓴다. 둘을 더하지 않는다.** 두 값은 `가중주식` 에 따로 낸다
    가중 = {"기본": [], "희석": [], "태그": {"기본": [], "희석": []}}
    for i in range(n):
        뽑 = 흐름뽑기(*흐름기간들[i])
        b, bt = None, []
        for t in ("WeightedAverageNumberOfSharesOutstandingBasic", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted"):
            b, bt = _고르기(us, (t,), 뽑)
            if b is not None:
                break
        d, dt = _고르기(us, ("WeightedAverageNumberOfDilutedSharesOutstanding",), 뽑)
        가중["기본"].append(b)
        가중["희석"].append(d)
        for k, tt in (("기본", bt), ("희석", dt)):
            가중["태그"][k] = sorted(set(가중["태그"][k]) | set(tt))
    희석씀 = []

    def _가중주식(i):
        if 가중["기본"][i] is None and 가중["희석"][i] is None:
            return None
        주식출처["97"][i] = {"어떻게": "가중평균 %s 주식수(기간 %s~%s · 기말 주식수가 아님)" % ("기본" if 가중["기본"][i] is not None else "희석",
                                                                        흐름기간들[i][0], 흐름기간들[i][1]),
                          "날": 흐름기간들[i][1], "추정": True}
        if 가중["기본"][i] is not None:
            return 가중["기본"][i]
        if 가중["희석"][i] is not None:
            희석씀.append(i)
        return 가중["희석"][i]
    if 97 in 못찾음:
        _채우기(97, _가중주식,
              "**가중평균 기본** 주식수(기본이 없는 열만 희석). 클래스별로 갈려 "
              "기말 유통주식수를 못 잡았습니다. 기말 수와 다르니 표지에서 확인하십시오. 기본과 희석은 더하지 않았습니다")
        if 희석씀:
            주의.append("**97행 %s열은 가중평균 기본 주식수가 없어 희석 주식수를 썼습니다**. 희석은 기본보다 크게 잡히는 분모입니다"
                       % "·".join(열글[i] for i in 희석씀))
    # 97 이 기간 가중평균 기본과 크게 벌어지면 알린다(값은 그대로): 클래스 합의 빠진 클래스 · 기본과 희석의 중복 같은 것이 그 자리에 선다
    #   (MCD) 가중평균 태그를 백만 주 단위 수(727.9)로 적은 회사가 있다(단위는 shares 그대로). 비가 1000 의 거듭제곱 배
    #   언저리면 단위를 맞춰(`_가중단위배`) 견주고 맞춘 배를 「가중주식.단위배」 에 적는다. 맞춘 뒤 띠 안이면 주의를 내지 않는다
    가중["단위배"] = [1.0] * n
    for i, v in enumerate(원천.get("97") or []):
        b = 가중["기본"][i] if i < len(가중["기본"]) else None
        if not (v and b):
            continue
        배 = _가중단위배(v, b)
        if 배 != 1.0:                                        # 단위만 다르다: 맞춘 배를 적고 견줌은 통과
            가중["단위배"][i] = 배
            continue
        if not (_가중띠[0] <= v / b <= _가중띠[1]):
            주의.append("**97행 %s열 유통주식수 %s 가 같은 기간 가중평균 기본 주식수 %s 의 %.2f배입니다.** 클래스가 빠졌거나 두 번 셌거나, "
                       "기간 중 분할 · 대량 자사주 매입이 있었습니다. 10-Q 표지와 재무상태표로 확인하십시오(값은 고치지 않았습니다)"
                       % (열글[i], format(int(v), ","), format(int(b), ","), v / b))
    # ── 96 자기주식수(AZO) ──────────────────────────────
    #   자기주식 주식수 태그 없이 금액(TreasuryStockCommonValue)만 내는 회사가 있다. 빈 96 은 13번에서 0 으로 읽혀 유통 = 발행이 된다
    #   (AZO 발행 16,619,000 대 유통 16,173,000, 주당 약 2.7%). 같은 날 재무상태표의 발행(95)과 유통(97 · CommonStockSharesOutstanding)이
    #   함께 있으면 96 = 95 - 97 로 채운다. dei 표지 · 클래스 합 · 가중평균으로 채운 97 은 쓰지 않는다(날이나 뜻이 다르다)
    _자채움 = []
    for i in range(n):
        if _값(96, i) is not None or _값(95, i) is None or _값(97, i) is None:
            continue
        f95, f97 = 주식출처["95"][i] or {}, 주식출처["97"][i] or {}
        if not (f95.get("날") and f95.get("날") == f97.get("날") and "CommonStockSharesOutstanding" in ("%s" % f97.get("어떻게"))):
            continue
        if _값(97, i) > _값(95, i):
            continue
        벌96 = 원천.get("96") or [None] * n
        벌96[i] = _값(95, i) - _값(97, i)
        원천["96"] = 벌96
        주식출처["96"][i] = {"날": f95.get("날"), "양식": f95.get("양식"), "접수일": f95.get("접수일"),
                          "어떻게": "계산: 95 발행 - 97 유통(같은 날 재무상태표 us-gaap:CommonStockSharesIssued · CommonStockSharesOutstanding. 자기주식 주식수 태그 없음)"}
        _자채움.append(i)
    if _자채움:
        태그["96"] = (태그.get("96") or []) + ["계산: CommonStockSharesIssued - CommonStockSharesOutstanding(같은 날)"]
        if 96 in 못찾음:
            못찾음.remove(96)
        주의.append("**96행 자기주식수를 95 발행 - 97 유통으로 채웠습니다**(%s열). 자기주식 주식수 태그가 없어 같은 날 재무상태표의 "
                   "발행 · 유통 주식수로 셈한 값입니다. 재무상태표 표지 글(issued · outstanding)과 맞는지 보십시오"
                   % "·".join(열글[i] for i in _자채움))
    # 그래도 기준일 열 96 이 비었는데 자기주식 금액이 0 이 아니면 유통주식수를 발행주식수로 쓰게 된다. 값은 지어내지 않고 물음을 세운다(13번 96 원천 칸)
    자물음 = []
    if _값(96, n - 1) is None:
        자금 = None
        for t in _자기주식금액태그:
            자금, _t = _고르기(us, (t,), 잔액뽑기(기준일들[n - 1]), 통화)
            if 자금:
                break
        if 자금:
            자물음.append({"번호": 96, "종류": "원천", "이름": 행이름[96], "금액": 자금, "기본": None,
                         "물음": "기준일 열 96(자기주식수)이 비었는데 자기주식 금액 %s(%s)이 있습니다. 비워 두면 13번이 96 을 0 으로 읽어 유통주식수 = 발행주식수가 "
                                 "됩니다(주당가치 과소). 재무상태표 표지 글의 issued · outstanding 주식수로 96 을 채우고 근거를 적습니다"
                                 % (format(int(자금), ","), t)})
            주의.append("**96행 자기주식수가 기준일 열에서 비었는데 자기주식 금액 %s(%s)이 있습니다.** 유통주식수가 발행주식수로 읽힙니다. "
                       "재무상태표 표지 글로 96 을 채우십시오(원천 물음으로 올렸습니다)" % (format(int(자금), ","), t))

    # ── **이자 순액만 있는 회사** (NKE) ──────────────────────
    #   손익 표면 줄이 「Interest expense (income), net」 하나라 이자비용 태그가 없다(InterestIncomeExpenseNonoperatingNet = 이자수익 − 이자비용).
    #   67(이자수익 태그)이 같은 열에 있으면 68 · 75 = 67 − 순액 으로 셈한다(재무제표의 셈이다). 67 이 없으면 순액을 어느 쪽에도 넣지 않고 알린다
    _순이자태그 = ("InterestIncomeExpenseNonoperatingNet", "InterestIncomeExpenseNet")
    순이자 = []
    for i in range(n):
        v, t = None, []
        for _t in _순이자태그:
            v, t = _고르기(us, (_t,), 흐름뽑기(*흐름기간들[i]), 통화)
            if v is not None:
                break
        순이자.append((v, t[0] if t else None))

    def _이자셈(i):
        net, _t = 순이자[i]
        수 = _값(67, i)
        if net is None or 수 is None or 수 - net <= 0:
            return None
        return 수 - net
    if any(v is not None for v, _t in 순이자):
        for 행 in (68, 75):
            _채우기(행, _이자셈, "67 이자수익 − 이자 순액(%s, 수익이 양수인 순액)"
                  % " · ".join(sorted({t for _v, t in 순이자 if t})))
        못 = [i for i in range(n) if 순이자[i][0] is not None and _값(68, i) is None]
        if 못:
            주의.append("**68 · 75행 %s열: 이자 순액(%s)만 있고 이자수익 태그가 없어 금융수익 · 금융비용으로 가르지 않았습니다.** "
                       "10-K/10-Q 의 이자 주석(Interest expense, Interest income)으로 나눠 적으십시오(순액은 행에 넣지 않았습니다)"
                       % ("·".join(열글[i] for i in 못), " · ".join("%s열 %s" % (열글[i], format(int(순이자[i][0]), ",")) for i in 못)))

    # ── **영업외 대조**: 66 + 67 − 68 + 69 + 70 = 71 인지 본다(값은 고치지 않는다) ─────────────────
    #   US 손익은 영업외 줄이 회사마다 다르게 묶인다. 닫히지 않으면 67~70 에 매핑 안 된 영업외 줄이 있다는 뜻이라 알리기만 한다.
    #   71 의 표준 태그가 지분법손익 앞 소계일 수 있어 69 를 빼고도 맞댄다
    영업외대조 = []
    for i in range(n):
        영, 세전 = _값(66, i), _값(71, i)
        if None in (영, 세전) or all(_값(r, i) is None for r in (67, 68, 69, 70)):
            continue
        합 = 영 + (_값(67, i) or 0.0) - (_값(68, i) or 0.0) + (_값(70, i) or 0.0)
        지 = _값(69, i) or 0.0
        허 = max(1.0, abs(세전) * _영업외허용)
        맞음 = any(abs(세전 - (합 + x)) <= 허 for x in (지, 0.0))
        영업외대조.append({"열": 열글[i], "소계": "영업외: 66 + 67 − 68 + 69 + 70 = 71", "공시": 세전, "행합": 합 + 지,
                       "차": 세전 - (합 + 지), "결과": "일치" if 맞음 else "불일치"})
    if any(x["결과"] != "일치" for x in 영업외대조):
        주의.append("**영업외 행(67~70)이 법인세차감전(71)과 닫히지 않습니다**: %s. 매핑 안 된 영업외 줄(외환 · 투자 손익 · 연금 비용 등)이 있거나 "
                   "66 이 계산값입니다. 행을 메우지 않았습니다. 원문 손익계산서의 영업외 줄로 확인하십시오"
                   % " · ".join("%s열 차 %s" % (x["열"], format(int(x["차"]), ",")) for x in 영업외대조 if x["결과"] != "일치"))

    # ── **리스 겹침** — 17행이 금융리스를 이미 품었는지 본다 ───────────
    if any("FinanceLeaseRightOfUseAsset" in t for t in 태그.get("17", [])):
        주의.append(
            "**17행(유형자산)이 금융리스 사용권자산을 품은 태그로 잡혔습니다** — "
            "`%s`. 19행(사용권자산)에 금융리스를 또 담으면 **이중계상**입니다. "
            "19행은 운용리스만 두었는지 확인하십시오"
            % (태그["17"][0] if 태그.get("17") else "?"))
        # 19행에서 금융리스를 뺀다 — 지어내는 것이 아니라 겹침을 없애는 것이다
        if "FinanceLeaseRightOfUseAsset" in (태그.get("19") or []):
            셋, _ = [], None
            for i in range(n):
                v, _t = _고르기(us, ("OperatingLeaseRightOfUseAsset",),
                              잔액뽑기(기준일들[i]))
                셋.append(v)
            원천["19"] = 셋
            태그["19"] = ["OperatingLeaseRightOfUseAsset"]
            주의.append("19행에서 금융리스 사용권자산을 뺐습니다 — "
                       "17행이 이미 품고 있어서입니다")

    # ── **소계 대조로 겹침과 빠짐을 가린다** (2026-09-13, CRM 실측) ─────────────────
    # companyfacts 에는 「그 금액이 재무상태표 어느 줄에 들어 있나」가 없다(확장 목록은 숫자가 아니라 안 온다).
    # 그래서 **공시 소계와 행 합을 맞대어** 그 금액 하나로 차이가 정확히 닫힐 때만 움직인다.
    #   · 금융리스부채 — 39·47 에 더했는데 표면에서는 34(AP·accrued)·53(기타비유동부채) 안에 들어 있다.
    #     실측(CRM FY2026): 유동 275 · 비유동 260 이 두 번 세어져 **부채가 535 과대**. 행 합 − 소계 = 금융리스
    #     일 때만 **표면 묶음 줄(34/35/43 · 53)에서 뺀다** — 39·47 은 리스 합산 행이라 그대로 둔다.
    #   · 자본화 계약원가(판매수수료) — 표면에 따로 선 줄인데 매핑이 없어 **유동자산 소계가 안 맞았다**
    #     (CRM 유동 1,971/2,075/2,074 · 비유동 2,475/2,985/2,870). 행 합 + 그 금액 = 소계일 때만 15·31 에 더한다.
    #     다른 줄(기타자산) 안에 이미 들어 있는 회사면 소계가 먼저 맞으므로 더하지 않는다.
    def _잔(t, i):
        return _고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0]

    def _맞나(소계, 합):
        return abs(소계 - 합) <= max(1.0, abs(소계) * 1e-5)

    def _표면줄닫기(이름, i, 소계, 합, 소계보정):
        """`소계후보` 의 조합(묶음마다 0 또는 태그 하나)이 차이를 정확히 닫으면 넣고 새 합을 낸다.

        닫는 조합이 여럿이고 행마다 넣을 금액이 갈리면 **넣지 않고** 알린다 — 어느 것이 표면 줄인지 숫자로 못 가린다.
        이미 다른 행에 쓴 태그는 후보에서 뺀다(두 번 세지 않는다)."""
        import itertools                                    # noqa: PLC0415
        쓴태그 = {t for v in 태그.values() for t in (v or [])}
        묶음들 = []
        for 행, 이름들 in 소계후보[이름]:
            길 = [None]                                       # 이 묶음을 안 쓰는 길
            for t in 이름들:
                if t in 쓴태그:
                    continue
                금 = _잔(t, i)
                if not 금:
                    continue
                품 = [r for r in _묶음품는행.get(t, ()) if _값(r, i)]
                for k in range(len(품) + 1):
                    for 뺄 in itertools.combinations(품, k):
                        차 = 금 - sum(_값(r, i) for r in 뺄)
                        if 차 > 0 or not 뺄:
                            길.append((행, t, 뺄, 차))
            if len(길) > 1:
                묶음들.append(길)
        if not 묶음들:
            return 합
        풀이 = []
        for 고름 in itertools.product(*묶음들):
            쓴 = [g for g in 고름 if g is not None]
            if 쓴 and _맞나(소계, 합 + sum(g[3] for g in 쓴)):
                풀이.append(쓴)
        if not 풀이:
            return 합

        def _행별(쓴):
            d = {}
            for 행, _t, _뺄, 차 in 쓴:
                d[행] = d.get(행, 0.0) + 차
            return sorted((r, round(v)) for r, v in d.items())
        if len({tuple(_행별(s)) for s in 풀이}) > 1:
            주의.append("**%s열 %s — 표면 줄 후보 조합 %d개가 차이 %s 을(를) 똑같이 닫아 넣지 않았습니다** — %s. "
                       "어느 것이 표면 줄인지 원문 재무상태표로 가리십시오"
                       % (열글[i], 이름, len(풀이), format(int(소계 - 합), ","),
                          " / ".join(" + ".join("%d행 %s" % (g[0], g[1]) for g in s) for s in 풀이[:4])))
            return 합
        for 행, t, 뺄, 차 in 풀이[0]:
            벌 = 원천.get(str(행)) or [None] * n
            벌[i] = (벌[i] or 0.0) + 차
            원천[str(행)] = 벌
            이름표 = t + "".join(" − %s행" % r for r in 뺄)
            태그[str(행)] = sorted(set(태그.get(str(행)) or []) | {"+ %s(소계 대조)" % 이름표})
            if 행 in 못찾음:
                못찾음.remove(행)
            소계보정.append((i, 이름, 행, "더함", 이름표, 차))
            합 += 차
        return 합

    # ── 리스 표시줄(A2 리스 이중 셈 막기) ─────────────────────────────
    #   39 · 47 · 19 는 운용 · 금융 리스 태그를 더한다. 그런데 회사는 리스 금액을 다른 표면 줄 안에 싣기도 한다(인스턴스의 표시줄 목록).
    #   ① 금융리스가 운용리스 줄 안에 있다(MCD: 「Long-term lease liability」 14,147 = 운용 11,817 + 금융 2,329 를 OperatingLeaseLiabilityNoncurrent 로
    #      태그). 표시줄 목록이 운용리스 줄을 가리키거나, 운용리스 만기표 현재가치(지급액 - 이자 몫)에 금융리스를 더한 값이 운용 태그 합과 맞으면
    #      그 열의 운용 태그는 합계다. 금융 태그를 39 · 47 에 또 더하지 않고, 리스구분의 운용 몫은 합계 - 금융으로 적는다. 금융 몫을 모르는 열(10-Q)은 적어 둔다
    #   ② 리스 금액이 다른 13번 행의 줄 안에 있다(AZO 금융리스부채: 미지급비용 · 기타비유동부채, 금융 사용권: 유형자산. TXN 운용리스: 기타부채 · 기타자산).
    #      리스 행에 남기고 그 행에서 뺀다(리스 금액은 리스 행 한 곳에서만 센다). 분류 · 스위치는 바꾸지 않는다
    리표 = 리스표시줄(xbrl폴더 if xbrl폴더 is not None else os.path.join(RAW, "xbrl"))
    _리스행 = {"OperatingLeaseLiabilityCurrent": 39, "FinanceLeaseLiabilityCurrent": 39,
             "OperatingLeaseLiabilityNoncurrent": 47, "FinanceLeaseLiabilityNoncurrent": 47,
             "OperatingLeaseRightOfUseAsset": 19, "FinanceLeaseRightOfUseAsset": 19}
    _운용줄 = {"OperatingLeaseLiabilityCurrent", "OperatingLeaseLiabilityNoncurrent", "OperatingLeaseLiability"}
    금융in운용 = sorted(t for t, v in 리표.items() if t.startswith("FinanceLease") and "Liabilit" in t and set(v["줄"]) & _운용줄)

    def _증언(t, i, X=None):
        """표시줄 사실이 그 열 날짜(±10일)를 맥락으로 가졌나(`X` 를 주면 그 날 표시가 줄 X 를 가리켰나). 표시는 그 공시가 보인 날에만 믿는다
        (옛 열 · 뒤 10-Q 에 넘겨 짚지 않는다). 받아 둔 인스턴스 여럿의 날을 모두 본다."""
        x = 리표.get(t) or {}
        if X is not None and x.get("날줄"):
            return any(abs(_일수(d, 기준일들[i])) <= 10 and X in v for d, v in x["날줄"].items())
        return any(abs(_일수(d, 기준일들[i])) <= 10 for d in (x.get("날") or []))

    def _접수번호(t, i):
        """잔액 태그 `t` 의 그 열 날짜 사실을 낸 공시 접수번호들(늦은 접수 먼저). 표시줄을 확인할 인스턴스를 알릴 때 쓴다."""
        arr = (((us.get(t) or {}).get("units") or {}).get(통화) or [])
        가 = sorted((x for x in arr if "start" not in x and x.get("end") and abs(_일수(x.get("end"), 기준일들[i])) <= 10 and x.get("accn")),
                   key=lambda x: (x.get("filed") or ""), reverse=True)
        낸 = []
        for x in 가:
            if x["accn"] not in 낸:
                낸.append(x["accn"])
        return 낸
    합계열, 금융몫모름, 리스옮김, 표시줄미확인 = [False] * n, [], [], []
    for i in range(n):
        o = [_잔(t, i) for t in ("OperatingLeaseLiabilityCurrent", "OperatingLeaseLiabilityNoncurrent")]
        f = [_잔(t, i) for t in ("FinanceLeaseLiabilityCurrent", "FinanceLeaseLiabilityNoncurrent")]
        ft = _잔("FinanceLeaseLiability", i) or (sum(f) if all(x is not None for x in f) else None)
        if None in o:
            continue
        만기 = False
        지급, 이자 = _잔("LesseeOperatingLeaseLiabilityPaymentsDue", i), _잔("LesseeOperatingLeaseLiabilityUndiscountedExcessAmount", i)
        if ft and 지급 and 이자 is not None:
            허 = max(1.0, abs(sum(o)) * _리스합계허용)
            만기 = abs(sum(o) - (지급 - 이자) - ft) <= 허 and abs(sum(o) - (지급 - 이자)) > 허
        if not ft:
            # 금융 몫 태그가 없는 열(10-Q): 앞 열에서 운용 태그가 합계였으면 같은 표시가 이어진다고 보고 물음만 세운다(값은 그대로)
            if any(합계열[:i]):
                금융몫모름.append(i)
            continue
        if not (만기 or any(_증언(t, i) for t in 금융in운용)):
            continue
        합계열[i] = True
        for t, L in (("FinanceLeaseLiabilityCurrent", 39), ("FinanceLeaseLiabilityNoncurrent", 47)):
            v = _잔(t, i)
            if v and t in (태그.get(str(L)) or []) and _값(L, i) is not None:
                원천[str(L)][i] = _값(L, i) - v
                리스옮김.append("%s열 %d 에서 %s %s 를 뺌(운용 태그가 금융을 품은 합계)" % (열글[i], L, t, format(int(v), ",")))
    if any(합계열) or 금융몫모름:
        주의.append("**리스: 운용리스 태그가 금융리스를 품은 합계입니다**(%s). 금융 태그를 39 · 47 에 또 더하지 않았습니다(%s열). %s"
                   % ("표시줄 목록 %s" % " · ".join(금융in운용) if 금융in운용 else "운용리스 만기표 현재가치 + 금융리스 = 운용 태그 합",
                      "·".join(열글[i] for i in range(n) if 합계열[i]) or "없음",
                      ("금융 몫을 모르는 열 %s 은 39 · 47 에 금융리스가 섞인 채입니다(원천 물음)" % "·".join(열글[i] for i in 금융몫모름)) if 금융몫모름 else ""))
    for t, L in sorted(_리스행.items()):
        if t not in 리표 or t not in (태그.get(str(L)) or []):
            continue
        for X in 리표[t]["줄"]:
            if X == t or X in _리스행 or X in _운용줄:
                continue
            R = next((r for r, ts in 태그.items() if r != str(L) and X in (ts or []) and r.isdigit()), None)
            if R is None:
                continue
            for i in range(n):
                v, rv = _잔(t, i), _값(int(R), i)
                if not (v and rv is not None and rv >= v):
                    continue
                if not _증언(t, i, X):
                    # (AZO D열) 이 열은 표시줄 공시를 받지 않아 뺄 근거가 없다. 빼지 않고(값 그대로) 알린다: 이 열은 리스가
                    #   리스 행과 X 줄 행에 함께 들었을 수 있다(이중 셈). 리스판정 --고치기 도 이 열은 옮기지 않는다
                    표시줄미확인.append({"열": 열글[i], "잔액일": 기준일들[i], "행": int(R), "리스행": L, "태그": t, "줄": X, "금액": v,
                                     "접수번호": _접수번호(t, i)[:2]})
                    continue
                원천[R][i] = rv - v
                리스옮김.append("%s열 %s 에서 %s %s 를 뺌(표시줄 %s, 리스는 %d 에서 센다)" % (열글[i], R, t, format(int(v), ","), X, L))
    if any("표시줄" in s for s in 리스옮김):
        주의.append("**리스 금액이 다른 표면 줄 안에 있어 그 행에서 뺐습니다**(리스는 19 · 39 · 47 한 곳에서 센다): %s"
                   % " / ".join(s for s in 리스옮김 if "표시줄" in s))
    if 표시줄미확인:
        주의.append("**리스 표시줄을 확인하지 못한 열이 있어 그 열은 빼지 않았습니다**: %s. 다른 열에서는 리스가 그 줄 안에 있었습니다. 그 열도 같으면 "
                   "리스 금액이 리스 행과 그 행에 두 번 들어 있습니다. 그 날을 맥락으로 가진 공시 인스턴스를 `sec_부문.py --접수번호 … --보태기` 로 _raw/xbrl 에 받아 "
                   "다시 도십시오(원천 물음)" % " / ".join("%s열 %d %s(%s, 표시줄 %s · 접수 %s)" % (x["열"], x["행"], x["태그"], format(int(x["금액"]), ","), x["줄"],
                                                                         " · ".join(x["접수번호"]) or "?") for x in 표시줄미확인))
    def _미배분(i, 소계, 행들, 차):
        """못 닫은 차이의 이름: 그 날 값이 있고 어느 행에도 안 쓰인 잔액 태그 가운데 금액이 차이와 같은 것(빠진 표면 줄).
        차이가 음수면 그 소계의 행에 쓰인 태그 가운데 금액이 차이와 같은 것(두 번 센 줄 의심). 값은 옮기지 않는다."""
        쓴태그 = {t for v in 태그.values() for t in (v or [])}
        뽑 = 잔액뽑기(기준일들[i])
        낸 = []
        if 차 > 0:
            for t in sorted(us):
                if t in 쓴태그 or t in _미배분제외 or any(w in t for w in _미배분제외말):
                    continue
                v = _고르기(us, (t,), 뽑, 통화)[0]
                if v and _맞나(차, v):
                    낸.append({"태그": t, "금액": v, "뜻": "빠진 표면 줄 후보"})
        else:
            for r in 행들:
                for t in (태그.get(str(r)) or []):
                    if t not in us:
                        continue
                    v = _고르기(us, (t,), 뽑, 통화)[0]
                    if v and _맞나(-차, v):
                        낸.append({"태그": t, "금액": v, "행": r, "뜻": "두 번 센 줄 의심"})
        return 낸[:6]

    소계대조, 소계보정 = [], []
    for i in range(n):
        자산, 유동자산 = _값(33, i), _잔("AssetsCurrent", i)
        부채, 유동부채 = _값(55, i), _잔("LiabilitiesCurrent", i)
        비유동자산 = _잔("AssetsNoncurrent", i)
        if 비유동자산 is None and None not in (자산, 유동자산):
            비유동자산 = 자산 - 유동자산
        비유동부채 = _잔("LiabilitiesNoncurrent", i)
        if 비유동부채 is None and None not in (부채, 유동부채):
            비유동부채 = 부채 - 유동부채
        for 이름, 소계, 행들, 조정 in (
                ("유동자산", 유동자산, (7, 8, 9, 10, 11, 12, 13, 14, 15),
                 ("더함", "CapitalizedContractCostNetCurrent", (15,))),
                ("비유동자산", 비유동자산, tuple(range(17, 32)),
                 ("더함", "CapitalizedContractCostNetNoncurrent", (31,))),
                ("유동부채", 유동부채, tuple(range(34, 44)),
                 ("뺌", "FinanceLeaseLiabilityCurrent", (34, 35, 43))),
                ("비유동부채", 비유동부채, tuple(range(45, 54)) + (110, 111),
                 ("뺌", "FinanceLeaseLiabilityNoncurrent", (53,))),
                # 미분류 재무상태표(DE): 유동 소계 태그가 없는 열은 총계와 모든 세부 행 합을 견준다(조정 없음)
                ("자산총계", 자산 if 유동자산 is None else None, tuple(range(7, 16)) + tuple(range(17, 32)), None),
                ("부채총계", 부채 if 유동부채 is None else None, tuple(range(34, 44)) + tuple(range(45, 54)) + (110, 111), None)):
            if 소계 is None:
                continue
            합 = sum((_값(r, i) or 0.0) for r in 행들 if str(r) in 원천)
            if not _맞나(소계, 합) and 조정:
                방향, 태그명, 자리들 = 조정
                금액 = _잔(태그명, i)
                리스행 = 39 if 태그명.endswith("Current") else 47
                # 금융리스를 뺄 수 있는 것은 그 금액이 실제로 39·47 에 더해졌을 때뿐이다
                if 금액 and 방향 == "뺌" and 태그명 not in (태그.get(str(리스행)) or []):
                    금액 = None
                if 금액:
                    새합 = 합 + 금액 if 방향 == "더함" else 합 - 금액
                    if _맞나(소계, 새합):
                        자리 = None
                        if 방향 == "더함":
                            자리 = 자리들[0]
                        else:
                            # 표면 묶음 줄 — accrued/other 가 붙은 태그로 잡힌 행을 앞에서부터 고른다
                            for r in 자리들:
                                if _값(r, i) is None or _값(r, i) < 금액:
                                    continue
                                if r == 53 or any(w in t for t in (태그.get(str(r)) or [])
                                                  for w in ("Accrued", "Other")):
                                    자리 = r
                                    break
                        if 자리 is not None:
                            벌 = 원천.get(str(자리)) or [None] * n
                            벌[i] = (벌[i] or 0.0) + (금액 if 방향 == "더함" else -금액)
                            원천[str(자리)] = 벌
                            태그[str(자리)] = sorted(set(태그.get(str(자리)) or []) |
                                                  {"%s %s(소계 대조)" % ("+" if 방향 == "더함" else "−", 태그명)})
                            if 자리 in 못찾음:
                                못찾음.remove(자리)
                            소계보정.append((i, 이름, 자리, 방향, 태그명, 금액))
                            합 = 새합
            if not _맞나(소계, 합) and 이름 in 소계후보:
                합 = _표면줄닫기(이름, i, 소계, 합, 소계보정)
            줄 = {"열": 열글[i], "소계": 이름, "공시": 소계, "행합": 합, "차": 소계 - 합,
                 "결과": "일치" if _맞나(소계, 합) else "불일치"}
            if not _맞나(소계, 합):
                줄["미배분"] = _미배분(i, 소계, 행들, 소계 - 합)
            소계대조.append(줄)
    # 열마다 넓은 태그 맞대기(VZ · ABBV). 같은 행이 열마다 넓이가 다른 태그로 찼으면(앞 열 AccountsPayableCurrent ·
    #   뒤 열 AccountsPayableAndAccruedLiabilitiesCurrent) 소계 차 하나로는 빠짐이 보이지 않는다. 다른 열의 두 번 셈이 같은 열의 빠짐과 상쇄되기 때문이다
    #   (VZ F열 유동부채 차 276 = 계약부채 · 단기차입 두 번 셈 − 미지급 8,293 빠짐). 열 i 의 행 r 이 좁은 태그로 찼고 다른 열 j 가 넓은 태그로 찼으면
    #   그 넓은 태그의 열 i 날 값에서 (r 의 열 i 값 + 같은 구획에서 열 j 에 비고 열 i 에 찬 행 값)을 뺀 남는 몫을 잰다. 값은 옮기지 않는다
    열넓은 = []
    _넓자총 = _값(33, n - 1) if n else None
    if us and n > 1 and _넓자총 and _넓자총 > 0:
        _구획들 = (tuple(range(7, 16)), tuple(range(17, 32)), tuple(range(34, 44)), tuple(range(45, 54)) + (110, 111))
        _구획이름 = ("유동자산", "비유동자산", "유동부채", "비유동부채")
        for 구, 구이름 in zip(_구획들, _구획이름):
            for r in 구:
                열t = 열태그.get(str(r)) or []
                if len(열t) != n:
                    continue
                for i in range(n):
                    a태, a값 = 열t[i]
                    if not a태 or not a값 or a값 <= 0:
                        continue
                    for j in range(n):
                        b태 = 열t[j][0]
                        if j == i or not b태 or set(b태) == set(a태) or set(b태) & set(a태):
                            continue
                        b값 = sum((_잔(t, i) or 0.0) for t in b태)
                        if not b값 or b값 <= a값:
                            continue
                        # 같은 구획에서 열 j 에 비고 열 i 에 찬 행 가운데 그 열 태그 이름 줄기(Current · Noncurrent · Net 뗌)가 넓은 태그 이름 안에 든 행만
                        #   넓은 태그가 품은 내역으로 본다(VZ AccruedLiabilitiesCurrent 는 AccountsPayableAndAccruedLiabilitiesCurrent 안, ShortTermBorrowings 는 밖)
                        #   판단값 sec_원천문턱.json 넓은태그내역행 의 같은 묶음 행도 내역으로 본다(PG DebtCurrent 는 37 상업어음을 품는다)
                        흡 = [(q, _값(q, i)) for q in 구 if q != r and str(q) in 원천 and _값(q, i) and not _값(q, j)
                             and (any(q in g and r in g for g in _넓은내역행)
                                  or any(re.sub(r"(Net)?(Current|Noncurrent)$", "", tq) and re.sub(r"(Net)?(Current|Noncurrent)$", "", tq) in bt
                                         for tq in ((열태그.get(str(q)) or [((), None)] * n)[i][0]) for bt in b태))]
                        남 = b값 - a값 - sum(v for _q, v in 흡)
                        if abs(남) < _넓자총 * _미배분항목물음몫:
                            break
                        차줄 = next((x for x in 소계대조 if x["열"] == 열글[i] and x["소계"] == 구이름), None)
                        차 = 차줄["차"] if 차줄 else 0.0
                        열넓은.append({"열": 열글[i], "열i": i, "행": r, "소계": 구이름, "좁은": list(a태), "좁은값": a값, "넓은": list(b태), "넓은값": b값,
                                    "넓은열": 열글[j], "흡수": 흡, "남": 남, "차": 차, "상쇄": abs(남 - 차) >= _넓자총 * _미배분항목물음몫})
                        if 차줄 is not None and 차줄["결과"] != "일치" and 차 * 남 > 0:
                            차줄["미배분"] = (차줄.get("미배분") or []) + [{"태그": " + ".join(b태), "금액": b값, "행": r,
                                                                       "뜻": "다른 열(%s)이 이 행에 쓴 넓은 태그. 남는 몫 %s" % (열글[j], format(int(남), ","))}]
                        break
    # ── **법인세 부호** — 71 − 72 = 계속영업이익 (2026-10-16, S1 리뷰 — dart_원천 과 같은 줄) ─────────
    # 미국 표에는 73(순이익) 행이 없어 계속영업이익(없으면 순이익) 태그와 맞댄다. 71 의 표준 태그가 지분법손익 앞
    # 소계라 그 몫이 끼면 어긋날 수 있다 — 지분법손익을 더해 맞으면 일치로 본다. 「71 + 72 가 맞을 때」만 부호 반전으로 알린다.
    for i in range(n):
        세전, 세 = _값(71, i), _값(72, i)
        if None in (세전, 세):
            continue
        뽑 = 흐름뽑기(*흐름기간들[i])
        순, 순태그 = None, None
        for t in ("IncomeLossFromContinuingOperations", "ProfitLoss", "NetIncomeLoss"):
            v, _t = _고르기(us, (t,), 뽑, 통화)
            if v is not None:
                순, 순태그 = v, t
                break
        if 순 is None:
            continue
        지분 = _고르기(us, ("IncomeLossFromEquityMethodInvestments",), 뽑, 통화)[0] or 0.0
        허용 = max(1.0, abs(세전) * 0.002)
        맞음 = any(abs(세전 - 세 + x - 순) <= 허용 for x in (0.0, 지분))
        반전 = (not 맞음) and abs(세) >= 1 and any(abs(세전 + 세 + x - 순) <= 허용 for x in (0.0, 지분))
        소계대조.append({"열": 열글[i], "소계": "법인세차감전 − 법인세비용 = %s" % 순태그, "공시": 순,
                     "행합": 세전 - 세, "차": 순 - (세전 - 세),
                     "결과": "일치" if 맞음 else ("부호 반전 의심" if 반전 else "불일치")})
        if 반전:
            주의.append(
                "**%s열 법인세비용(72)의 부호 반전 의심 — 71 − 72 가 %s(%s)와 어긋나고 71 + 72 가 맞습니다.** "
                "IncomeTaxExpenseBenefit 의 부호가 거꾸로 태깅된 자리일 수 있습니다 — 10-K 의 법인세 주석(effective rate "
                "reconciliation)으로 부호를 확인하고 근거 칸에 적으십시오(스캐폴드 73 = 71 − 72)"
                % (열글[i], 순태그, format(int(순), ",")))
    if 소계보정:
        주의.append(
            "**소계 대조로 %d칸을 고쳤습니다** — %s. 공시 소계와 행 합의 차이가 그 금액 하나로 정확히 닫힐 때만 "
            "움직였습니다(금융리스는 표면 묶음 줄에서 빼고 39·47 리스 행에 남김 · 자본화 계약원가는 15·31 에 더함 · "
            "급여 · 법인세 · 선수수익 · 이연법인세 · 장기투자 표면 줄은 그 조합이 차이를 정확히 닫을 때만 36 · 41 · 43 · 51 · 49 · 53 · 26 · 29 에 더함). "
            "**어느 줄에 들어 있는지는 원문 주석으로 확인하십시오**(실측 CRM: 10-K 주석6)"
            % (len(소계보정), " · ".join("%s열 %d행 %s %s %s" % (열글[i], 자리, "+" if 방 == "더함" else "−",
                                                           format(int(금), ","), t)
                                        for i, _n, 자리, 방, t, 금 in 소계보정)))
    소계대조 += 영업외대조
    # 법인세 줄의 단순 불일치(지분법 · 중단영업 · 비지배 몫)는 13번 행 문제가 아니라 소계 어긋남에 세지 않는다 — 부호 반전만 따로 알린다
    #   영업외 대조도 같다(위에서 따로 알렸다)
    어긋난 = [x for x in 소계대조 if x["결과"] != "일치" and not (x["소계"].startswith(("법인세", "영업외")) and x["결과"] == "불일치")]
    if 어긋난:
        주의.append(
            "**소계와 행 합이 %d곳 어긋납니다** — %s. 13번 행에 매핑 안 된 표면 줄이 있거나 두 번 센 줄이 "
            "있습니다. **비슷한 값으로 메우지 않습니다** — `tags_us_gaap.txt` 와 원문 재무상태표로 가리십시오"
            % (len(어긋난), " · ".join("%s열 %s 차 %s%s" % (x["열"], x["소계"], format(int(x["차"]), ","),
                                                         "(미배분 %s)" % ", ".join("`%s` %s%s" % (m["태그"], format(int(m["금액"]), ","),
                                                                                              " %d행" % m["행"] if m.get("행") else "")
                                                                                 for m in x["미배분"])
                                                         if x.get("미배분") else "")
                                      for x in 어긋난[:6])))
    # 미배분(2026-12-04): 못 닫은 소계 차이와 같은 금액의 태그. 행에 넣지 않았다. 어느 줄인지 원문으로 정한 뒤 행을 고친다
    미배분 = [{"열": x["열"], "소계": x["소계"], "차": x["차"], **m} for x in 어긋난 for m in (x.get("미배분") or [])]
    if any(x.get("미배분") == [] for x in 어긋난):
        주의.append("**못 닫은 소계 차이 가운데 같은 금액의 태그도 없는 곳이 있습니다**: %s. 여러 줄의 합이거나 회사 확장 태그(companyfacts 에 "
                   "없음)이거나, 차이가 원문 표시 단위 한 자리면 원문 자체의 반올림입니다. 원문 재무상태표로 줄을 세십시오"
                   % " · ".join("%s열 %s 차 %s" % (x["열"], x["소계"], format(int(x["차"]), ","))
                                for x in 어긋난 if x.get("미배분") == []))

    # ── **자본총계의 뜻** ───────────────────────────────────────────
    if 원천.get("56") and any(x is not None for x in 원천["56"]):
        주의.append("56행 자본총계는 `StockholdersEquity`(**지배주주 지분만**)입니다. "
                   "비지배지분 포함 총자본이 필요하면 "
                   "`StockholdersEquityIncludingPortionAttributableToNoncontrolling"
                   "Interest` 로 바꾸십시오")

    # **근접으로 잡았으면 그 사실이 보여야 한다.** 52/53주 회계연도는 정상이지만,
    # 결산월을 잘못 짚어 엉뚱한 날을 근접으로 잡은 것일 수도 있다.
    if 쓴날짜:
        주의.append("**날짜를 근접(±%d일)으로 잡은 자리가 있습니다** — %s. "
                   "52/53주 회계연도면 정상이고, 아니면 결산월 판정을 보십시오"
                   % (근접, " · ".join("%s→%s" % p for p in sorted(쓴날짜)[:6])))
    if 양식뺀:
        주의.append("**재무제표 공시가 아닌 양식의 사실을 값 고르기에서 뺐습니다**(%s). 위임장(DEF 14A) 보수 공시표 · 등록 서류의 금액은 같은 태그라도 정의가 "
                   "다를 수 있어 10-K · 10-Q 값을 씁니다(판단값 sec_원천문턱.json 값고르기제외양식)"
                   % " · ".join("%s %d건" % (k, len(v)) for k, v in sorted(양식뺀.items())))
    if 양식대신:
        주의.append("**재무제표 공시가 아닌 양식의 값을 그대로 쓴 칸이 있습니다**(%s). 그 날 · 기간에 10-K · 10-Q 사실이 없어 위임장 · 등록 서류 값을 썼습니다. "
                   "같은 태그라도 정의(지배 · 비지배 합 따위)가 다를 수 있으니 10-K 손익 · 재무상태표 표면 줄과 맞는지 보십시오(값은 고치지 않았습니다, "
                   "판단값 sec_원천문턱.json 값고르기제외양식)" % " · ".join("%s %d건" % (k, len(v)) for k, v in sorted(양식대신.items())))

    # ── **SIC 코드 신호 — 금융업(6000번대)은 관문 ① 부터 다시 본다** ─────────
    # 실측(JPM): `Revenues` 태그가 있어 매출이 잡히고, 산술 폴백이 「영업이익」까지
    # 만들어 줬다 — 그러나 은행의 이자수익·이자비용 구조에서 그 값은 FCFF 재료가
    # 아니다. submissions.json 의 SIC 로 업종을 미리 알린다(국내 dart_fetch 의
    # 금융업 계정 경고와 같은 자리).
    try:
        _sub길 = os.path.join(RAW, "submissions.json")
        if os.path.exists(_sub길):
            _sub = json.load(io.open(_sub길, encoding="utf-8"))
            _sic = "%s" % (_sub.get("sic") or "")
            if _sic[:1] == "6":
                주의.append(
                    "**SIC %s(%s) — 금융업입니다.** 매출·영업이익이 태그로 잡혀도 "
                    "이자수익이 영업수익이고 차입이 원재료라 「기업가치 = 영업가치 + "
                    "비영업자산」 구조가 성립하지 않습니다. **관문 ①에서 현금흐름"
                    "할인법이 성립하는 회사인지부터 판정하십시오**"
                    % (_sic, _sub.get("sicDescription") or "?"))
    except Exception:                                        # noqa: BLE001
        pass

    빈필수 = [행 for 행 in 필수 if 행 in 못찾음]
    # **필수 행이 여럿 비는 것은 그 자체가 신호다.** 태그를 더 뒤져도 안 나오는 이유는
    # 대개 **그 업종의 재무제표가 우리 그릇과 다르게 생겼기 때문**이다 — 보험사에
    # 「매입채무」가 없고, 리츠의 자산은 유형자산이 아니라 투자부동산이며, 은행은
    # 매출 자체가 이자수익이다. 실측: BRK-B(보험 지주) 4개 · O(리츠) 1개가 남았다.
    if len(빈필수) >= 3:
        주의.append(
            "**꼭 있어야 하는 행이 %d개 비었습니다** — %s. 태그를 더 뒤져도 안 나오면 "
            "**이 회사의 재무제표가 열세 시트의 그릇과 다르게 생긴 것**입니다"
            "(보험·리츠·은행이 그렇습니다). 태그 문제로 보고 시간을 쓰기 전에 "
            "**관문 ①에서 현금흐름할인법이 성립하는 회사인지부터 판정하십시오.**"
            % (len(빈필수),
               " · ".join("%d %s" % (r, 행이름.get(r, "")) for r in 빈필수)))
    # ── 태그 끊김 감지 — 열0·1은 있는데 최신 열만 빈 잔액 행(실측: T 45행 →
    # 부채 134.6B 누락으로 순현금 착시 · CVX 7·45행). 값을 메우지 않고 알린다.
    for 행 in (7, 37, 38, 45, 46, 55, 56):
        벌 = 원천.get(str(행)) or [None] * n
        if n >= 3 and 벌[-3] is not None and 벌[-2] is not None and 벌[-1] is None:
            주의.append(
                "**%d행 %s — 최신 열만 비었습니다(태그 끊김 의심).** 회사가 태그를 "
                "갈아탄 자리일 수 있습니다(실측: T 의 장기부채가 "
                "…AndCapitalLeaseObligations 로 이동해 브리지가 순현금으로 착시). "
                "**10-Q 원문 BS 로 그 열을 덮으십시오** — 직전 값으로 메우지 않습니다"
                % (행, 행이름.get(행, "")))
    # ── 유동 차입 겹침: 38 을 총액 태그(DebtCurrent: 단기차입 + 유동성장기부채)로 채운 열에 37 단기차입이 따로 있으면 두 번 셀 수 있다.
    #   값은 고치지 않고 알린다(표면에 두 줄로 서면 겹치지 않는다. 원문 재무상태표로 사람이 가른다)
    _겹 = []
    for i in range(n):
        if _값(38, i) is None or _값(37, i) is None:
            continue
        for t in 잔액표[38][1]:
            if _고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0] is not None:
                if t in _유동차입총액:
                    _겹.append("%s열 %s %s · 37 %s" % (열글[i], t, format(int(_값(38, i)), ","), format(int(_값(37, i)), ",")))
                break
    if _겹:
        주의.append("**38행 유동성장기부채를 총액 태그로 채운 열에 37행 단기차입금이 따로 있습니다**(%s). 총액 태그는 단기차입을 품을 수 있어 "
                   "두 번 셀 수 있습니다. 10-Q · 10-K 재무상태표 표면 줄로 가르십시오(값은 고치지 않았습니다)" % " / ".join(_겹))
    # ── 상각 태그 병존 경고 — 채택값의 2배가 넘는 다른 후보가 있으면 알린다
    # (실측: MCD 가 DepreciationDepletionAndAmortization 457 을 채택했는데 전체는
    #  DepreciationAndAmortization 2,199 — 상각이 1/5 로 잡힐 뻔).
    _상77 = 원천.get("77") or [None] * n
    _채택77 = _상77[n - 2]                 # 연간 열끼리 비교(반기와 섞으면 오발): 기준일 앞 열
    if _채택77:
        for _t in ("DepreciationDepletionAndAmortization",
                   "DepreciationAmortizationAndAccretionNet",
                   "DepreciationAndAmortization", "Depreciation"):
            _v, _ = _고르기(us, (_t,), 흐름뽑기(*흐름기간들[n - 2]), 통화)
            if _v and _채택77 and _v > _채택77 * 2:
                주의.append(
                    "**77행 상각 — 채택값(%s)의 2배가 넘는 다른 태그가 있습니다** "
                    "(`%s` = %s). 채택 태그가 부분(세그먼트·일부 자산)일 수 있으니 "
                    "**큰 쪽이 전체인지 원문으로 확인하십시오**(실측: MCD 457 vs 2,199)"
                    % (format(int(_채택77), ","), _t, format(int(_v), ",")))
                break
    # ── 기타 자산 행의 분류 물음(MCD) ─────────────────────────
    #   스캐폴드 기본(13번 J)은 31 기타비유동자산 · 13 · 29 기타금융자산 · 30 기타수취채권을 비영업자산으로 둔다. 소비처를 적지 않으면 그 잔액이 주주가치에
    #   더해진다(MCD 31 Other assets 6,356M, 주당 약 9달러). 미국 공시의 「Other assets」 에는 영업 성격(선급 · 보증금 · 자본화 비용 · 가맹 관련 채권)이 섞인다.
    #   기준일 열 금액이 자산총계의 문턱(`sec_원천문턱.json` 기타자산물음몫) 이상이면 분류를 정하지 않고 소비처 물음을 세운다(분류는 사람 몫)
    기타물음 = []
    _자총 = _값(33, n - 1)
    for r in _기타자산물음행:
        v = _값(r, n - 1)
        if not v or not _자총 or abs(v) < abs(_자총) * _기타자산물음몫:
            continue
        기타물음.append({"번호": r, "종류": "소비처", "이름": 행이름.get(r, ""), "금액": v, "기본": "비영업자산",
                       "물음": "기준일 열 %s(자산총계의 %.1f%%, 태그 %s)이 스캐폴드 기본(비영업자산)대로 두면 주주가치에 더해집니다. 미국 공시의 기타 자산 줄에는 "
                               "영업 성격(선급 · 보증금 · 자본화 비용 · 가맹 관련 채권 따위)이 섞입니다. 주석으로 내역을 보고 소비처(%s)를 정합니다. "
                               "기본대로 두려면 그 까닭을 사유로 적습니다"
                               % (format(int(v), ","), 100.0 * v / _자총, " · ".join(태그.get(str(r)) or []) or "?",
                                  " · ".join(("비영업자산", "영업자산", "운전자본", "명시적 제외")))})
    if 기타물음:
        주의.append("**기타 자산 행 %s 이 자산총계의 %.1f%% 문턱을 넘습니다.** 스캐폴드 기본(비영업자산)대로 두면 주주가치에 더해집니다. "
                   "소비처를 정하도록 물음을 올렸습니다" % (" · ".join("%d %s" % (q["번호"], format(int(q["금액"]), ",")) for q in 기타물음),
                                                    100.0 * _기타자산물음몫))
    # 같은 금액 겹침(SBUX 27 · 29): 주의와 소비처 물음에 적는다. 그 행에 기타 자산 물음이 이미 있으면 그 글에 잇는다
    #   (LOW 18 · 29 277) 서로 다른 갈래(문턱 겹침같은갈래)의 두 행은 우연히 같을 수 있어 물음 없이 주의만 둔다
    def _물음잇기(a, b, 금액, 물글):
        옛 = next((q for q in 기타물음 if q.get("번호") in (b, a)), None)
        if 옛 is not None:
            옛["물음"] = 옛["물음"] + " 또한 " + 물글
            옛["겹침"] = sorted(set(옛.get("겹침") or []) | {a, b})
        else:
            기타물음.append({"번호": b, "종류": "소비처", "이름": 행이름.get(b, ""), "금액": 금액,
                          "기본": "비영업자산" if b in _기타자산물음행 else None, "겹침": [a, b], "물음": 물글})
    _닫는길 = (" 소비처만 「명시적 제외」 로 적으면 브리지에서는 빠지지만 13번 자산 · 부채 합(대차 I-01)은 그 금액을 두 번 센 채로 남습니다. "
             "대차까지 닫으려면 두 번 든 행의 그 열 값을 표면 줄대로 고치고(대개 0) 근거를 적습니다")
    _겹 = 같은금액겹침(원천, 태그, n)
    if _겹:
        짝 = {}
        for x in _겹:
            짝.setdefault(x["행"], []).append(x)
        글들, 우연 = [], []
        for (a, b), xs in sorted(짝.items()):
            열들 = "·".join(열글[x["열"]] for x in xs)
            글 = ("%s열 %d %s(%s)과 %d %s(%s)이 같은 금액 %s" % (열들, a, 행이름.get(a, ""), xs[0]["태그"][0], b, 행이름.get(b, ""), xs[0]["태그"][1],
                                                     " · ".join(format(int(x["금액"]), ",") for x in xs)))
            if _겹침같은갈래 and not any(a in g and b in g for g in _겹침같은갈래):
                우연.append(글)
                continue
            글들.append(글)
            물글 = ("%s 입니다. 공시 표면 줄 하나를 두 태그가 가리키면 두 번 셉니다(자산이면 비영업자산 · 자산 합이 과대). 재무상태표 표면 줄과 주석으로 "
                   "한 행에만 남기고 다른 행의 소비처를 「명시적 제외」 로 적거나, 서로 다른 줄이면 그 까닭을 사유로 적습니다." % 글) + _닫는길
            _물음잇기(a, b, xs[-1]["금액"], 물글)
        if 글들:
            주의.append("**같은 금액이 두 행에 실렸습니다**(%s). 표면 줄 하나를 두 태그가 가리키면 두 번 셉니다. 어느 행에 둘지 소비처 물음으로 올렸습니다"
                       "(값은 고치지 않았습니다)" % " / ".join(글들))
        if 우연:
            주의.append("**서로 다른 갈래의 두 행이 같은 금액입니다**(%s). 태그와 갈래가 달라 우연히 같을 수 있어 물음은 세우지 않았습니다. "
                       "원문 재무상태표에 두 줄이 따로 있으면 그대로 둡니다(값은 고치지 않았습니다)" % " / ".join(우연))
    # 차입 행 겹침(MCD FY2025 37 CommercialPaper 798 · 38 725): 장기부채 총액 태그(LongTermDebt. 유동 몫을 품는 개념)가
    #   그 열 45(+46)와 같은데 38 이 따로 있으면, 38(과 같은 열 37)은 45 안의 금액이거나 주석 금액이다. 같은 금액이 아니라 같은 겹침 규칙이 못 본다
    _차겹 = []
    for i in range(n):
        유, 비 = _값(38, i), (_값(45, i) or 0.0) + (_값(46, i) or 0.0)
        if not 유 or not 비:
            continue
        총, 총태그 = None, None
        for t in _장기부채총액태그:
            총 = _고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0] if us else None
            if 총 is not None:
                총태그 = t
                break
        허 = max(1.0, abs(비) * 1e-4)
        if 총 is None or abs(총 - 비) > 허 or abs(총 - 비 - 유) <= 허:
            continue
        단 = _값(37, i)
        _차겹.append((i, 총태그, 총, 비, 유, 단))
    if _차겹:
        글들 = ["%s열 %s %s = 45%s %s, 38 %s(%s)%s" % (열글[i], t, format(int(총), ","), "+46" if _값(46, i) else "", format(int(비), ","), format(int(유), ","),
                                                  " · ".join(태그.get("38") or []) or "?",
                                                  (", 37 %s(%s)" % (format(int(단), ","), " · ".join(태그.get("37") or []) or "?")) if 단 else "")
                for i, t, 총, 비, 유, 단 in _차겹]
        주의.append("**장기부채 총액 태그가 45 와 같은데 38(유동성장기부채)이 따로 있습니다**(%s). 총액이 유동 몫을 품는 개념이라 38(과 같은 열 37)은 45 안의 금액이거나 "
                   "주석 금액일 수 있어 두 번 셉니다. 차입 물음으로 올렸습니다(값은 고치지 않았습니다)" % " / ".join(글들))
        _물음잇기(37, 38, _차겹[-1][4],
                 "%s 입니다. 장기부채 총액(유동 몫 포함 개념)이 45 와 같으니 표면에 유동 몫이 따로 없을 수 있습니다(상업어음을 장기부채로 분류하는 회사도 있습니다). "
                 "원문 재무상태표 표면 줄로 38 · 37 이 45 안의 금액인지 보고, 그렇다면 그 열 38 · 37 을 고치고 근거를 적거나 서로 다른 줄이면 그 까닭을 사유로 적습니다"
                 % " / ".join(글들))
    # 빈 필수 열(KO 45 · 38 FY2024A~9M26A 빔): 「꼭 있어야 하는 행」 경보는 행이 통째로 빌 때만 서서, 앞 열에 값이 있다가
    #   뒤 열이 비는 차입 · 현금 · 총계 행은 아무 경보 없이 순차입이 줄었다. 문턱 끊김물음행의 행이 앞 열에 값이 있고 뒤 열이 비면 주의와 원천 물음을 세운다
    def _물음더하기(r, 금액, 글, 종류="원천"):
        옛 = next((q for q in 기타물음 if q.get("번호") == r), None)
        if 옛 is not None:
            옛["물음"] = 옛["물음"] + " 또한 " + 글
        else:
            기타물음.append({"번호": r, "종류": 종류, "이름": 행이름.get(r, ""), "금액": 금액, "기본": None, "물음": 글})
    for 금액, 글 in _상각물음:
        주의.append("**77행 상각 태그가 무형자산상각을 담는지 가리지 못했습니다.** 종전대로 78 을 뺐고 원천 물음(77)으로 올렸습니다")
        _물음더하기(77, 금액, 글)
    _빈열들 = []
    for r in _끊김물음행:
        빈 = [i for i in range(n) if _값(r, i) is None and any(_값(r, j) is not None for j in range(i))]
        if not 빈:
            continue
        앞 = max(j for j in range(n) if _값(r, j) is not None and j < 빈[0])
        _빈열들.append("%d %s %s열(앞 %s열 %s)" % (r, 행이름.get(r, ""), "·".join(열글[i] for i in 빈), 열글[앞], format(int(_값(r, 앞)), ",")))
        _물음더하기(r, _값(r, 앞),
                  "%s열 %d %s 이 비었습니다(앞 %s열 %s, 태그 %s). 회사가 태그 이름을 갈아탔을 수 있습니다(장기부채가 …AndCapitalLeaseObligations 로 옮긴 꼴). "
                  "그 열의 10-Q · 10-K 재무상태표 표면 줄로 값을 적고 근거에 태그를 적거나, 실제로 0 이면 그 까닭을 사유로 적습니다(직전 값으로 메우지 않습니다)"
                  % ("·".join(열글[i] for i in 빈), r, 행이름.get(r, ""), 열글[앞], format(int(_값(r, 앞)), ","), " · ".join(태그.get(str(r)) or []) or "?"))
    if _빈열들:
        주의.append("**앞 열에 값이 있는 필수 행이 뒤 열에서 비었습니다**(%s). 비운 채 두면 그 열의 차입 · 현금 · 총계가 0 으로 읽힙니다. 원천 물음으로 올렸습니다"
                   "(값은 메우지 않았습니다)" % " / ".join(_빈열들))
    # 차원 차입 엇갈림: 빈 열을 채우려던 차원 사실이 한 멤버에 값 둘 이상이면 채우지 않고 원천 물음
    for x in _차원엇갈림:
        _물음더하기(x["행"], None,
                  "%s열 %d %s 이 비었고 받아 둔 인스턴스 %s 에 %s 의 %s 멤버 값이 있지만 같은 멤버에 값이 엇갈립니다(%s). 멤버 합으로 채우지 않았습니다. "
                  "그 열의 재무상태표 표면 줄(부문별 차입 줄)로 값을 적고 근거에 태그와 멤버를 적거나, 실제로 0 이면 그 까닭을 사유로 적습니다"
                  % (x["열"], x["행"], 행이름.get(x["행"], ""), x["파일"], x["태그"], x["축"], " · ".join(x["엇갈림"])))
    # 열 간 급변(GM): 재무상태표 행의 이웃 열 값이 문턱 열간급변배 넘게 뛰고(큰 쪽이 자산총계의 미배분항목물음몫 이상)
    #   그 행 태그의 같은 날 사실이 공시마다 값이 다르면(10-K 와 뒤 10-Q 비교 열 따위) 원천 물음을 세운다. 값은 고치지 않는다(어느 값이 표면 줄인지는 사람 몫).
    #   GM 19 FY2025A 는 10-K 1,000 대신 뒤 10-Q 비교 열 33,686(운용리스 장비를 OperatingLeaseRightOfUseAsset 로 태깅)이 늦은 접수로 섰다(앞 열 919 의 36.7배)
    _급배 = float(_문턱("열간급변배")[0])
    _급자총 = _값(33, n - 1) if n else None
    _급변들 = []
    if us and n > 1 and _급배 > 1 and _급자총 and _급자총 > 0:
        def _날값들(r, i):
            """그 열 날(±근접 가운데 가장 가까운 날)의 행 태그 사실 값을 {값: [양식 접수일]} 로 낸다(재무제표 공시 양식만)."""
            낸 = {}
            for t in 태그.get(str(r)) or []:
                arr = [x for x in (((us.get(t) or {}).get("units") or {}).get(통화) or [])
                       if "start" not in x and x.get("end") and abs(_일수(x["end"], 기준일들[i])) <= 근접 and not _재무양식밖(x)]
                if not arr:
                    continue
                끝 = min({x["end"] for x in arr}, key=lambda d: (abs(_일수(d, 기준일들[i])), d != 기준일들[i]))
                for x in arr:
                    if x["end"] == 끝 and x.get("val") is not None:
                        낸.setdefault(float(x["val"]), []).append("%s %s" % (x.get("form") or "?", x.get("filed") or "?"))
                if 낸:
                    return 낸
            return 낸
        for r in sorted(int(k) for k in 원천 if k.isdigit()):
            if not (7 <= r <= 59) or r in (16, 32, 33, 44, 54, 55, 56):
                continue
            for i in range(n - 1):
                a, b = _값(r, i), _값(r, i + 1)
                if not (a and b and a > 0 and b > 0) or max(a, b) / min(a, b) < _급배 or max(a, b) < _급자총 * _미배분항목물음몫:
                    continue
                엇 = []
                for j in (i, i + 1):
                    값들 = _날값들(r, j)
                    if len(값들) > 1 and max(값들) - min(값들) > 0.01 * max(abs(v) for v in 값들):
                        엇.append("%s열 %s" % (열글[j], " · ".join("%s(%s)" % (format(int(v), ","), " · ".join(sorted(set(f))[:3])) for v, f in sorted(값들.items()))))
                # 공시마다 값이 같아도 이웃 열이 서로 다른 태그로 찼으면(좁은 태그 AccountsPayableCurrent 3,398 뒤 넓은 태그
                #   AccountsPayableAndAccruedLiabilitiesCurrent 34,429) 같은 줄을 견준 것이 아니다. 처음 고른 두 값도 같은 배수 넘게 뛸 때만 본다(뒤 보정 · 리스 뺌 뒤에도)
                열t = 열태그.get(str(r)) or []
                if (len(열t) == n and all(열t[j][0] and 열t[j][1] and 열t[j][1] > 0 for j in (i, i + 1)) and 열t[i][0] != 열t[i + 1][0]
                        and max(열t[i][1], 열t[i + 1][1]) / min(열t[i][1], 열t[i + 1][1]) >= _급배):
                    엇.append("열 사이 태그가 섞였습니다: %s열 %s · %s열 %s" % (열글[i], " + ".join(열t[i][0]), 열글[i + 1], " + ".join(열t[i + 1][0])))
                if not 엇:
                    continue
                # 행 값이 처음 고른 태그 값과 다르면(리스 뺌 · 소계 보정 뒤) 그 사실을 적고,
                #   넓은 태그로 바꿀 때 그 태그가 품은 다른 행 몫을 빼야 두 번 서지 않는다고 적는다
                조정 = ["%s열 행 값 %s 은 태그 값 %s 에서 조정(리스 뺌 · 소계 보정)한 값" % (열글[j], format(int(_값(r, j)), ","), format(int(열t[j][1]), ","))
                      for j in (i, i + 1) if len(열t) == n and 열t[j][1] and _값(r, j) is not None and abs(열t[j][1] - _값(r, j)) > max(1.0, 1e-4 * abs(열t[j][1]))]
                _급변들.append("%d %s %s열 %s 에서 %s열 %s(%.1f배)" % (r, 행이름.get(r, ""), 열글[i], format(int(a), ","), 열글[i + 1], format(int(b), ","),
                                                               max(a, b) / min(a, b)))
                # 행 번호 물음은 A2 옮김(값 + 근거)으로 「값과 근거가 섰다」 며 저절로 닫혀 틀린 33,686 이 남았다.
                #   급변 물음은 번호 없는 물음으로 세워 사유(값을 확인한 출처 · 고친 값 또는 지금 값이 맞는 까닭)로만 닫게 한다
                기타물음.append({"번호": None, "종류": "원천", "이름": "열간 급변 %d %s" % (r, 행이름.get(r, "")), "금액": b, "기본": None, "급변행": r, "물음":
                          "%d %s 이 %s열 %s 에서 %s열 %s 로 %.1f배 뜁니다. 같은 날 사실이 공시마다 값이 다르거나 열 사이 태그가 섞였습니다(%s). 늦게 접수된 값이 섰거나"
                          "(뒤 10-Q 비교 열이 10-K 와 다른 줄을 같은 태그로 적은 꼴) 열마다 넓이가 다른 태그를 고른 꼴일 수 있습니다. "
                          "열마다 그 날 10-K · 10-Q 재무상태표 표면 줄로 값을 확인해 적고 근거에 출처를 적거나, "
                          "지금 값이 맞으면 그 까닭을 사유로 적습니다. %s넓은 표면 줄 값으로 바꾸면 그 줄이 품은 다른 행 몫(리스 39 · 47, 조건부 대가 110 따위)을 빼야 "
                          "두 번 서지 않습니다. 사유에는 확인한 열의 값을 적습니다(넘긴몫이 지금 행 값과 맞댄다). 행 값과 근거를 옮기는 것만으로는 닫히지 않습니다"
                          "(값은 고치지 않았습니다, 판단값 sec_원천문턱.json 열간급변배)"
                          % (r, 행이름.get(r, ""), 열글[i], format(int(a), ","), 열글[i + 1], format(int(b), ","), max(a, b) / min(a, b), " / ".join(엇),
                             ("%s. " % " · ".join(조정)) if 조정 else "")})
                break
    # 조건부 대가 · 인수 관련 부채(ABBV): 재무상태표에 따로 줄이 없는 회사는 그 금액을 매입채무 · 미지급(34) · 기타
    #   비유동부채(53) 안에 둔다. 운전자본 · 명시적 제외로 두면 브리지에서 빠진다(ABBV 27,312, 53 명시적 제외 +7.9%). companyfacts(차원 없는 잔액)와
    #   받아 둔 인스턴스(공정가치 측정 축 사실, 문턱 조건부대가곁축꼴)에서 이름 꼴(문턱 조건부대가부채꼴)의 잔액을 찾아, 자산총계의 미배분항목물음몫
    #   이상이면 소비처 · 값 물음을 세운다. 행 · 분류(운전자본 · 부채성 · 이자부부채)는 정하지 않는다
    _조건꼴 = [re.compile(t) for t in _문턱("조건부대가부채꼴") if isinstance(t, str) and t]
    _조건곁 = [re.compile(t) for t in _문턱("조건부대가곁축꼴") if isinstance(t, str) and t]

    def _조건잔액(i):
        """그 열 날의 조건부 대가 부채 [(태그, 값, 출처)]. companyfacts 를 먼저, 없으면 인스턴스(차원이 공정가치 측정 축뿐인 사실, 늦은 파일 먼저)."""
        낸 = []
        for t in sorted(us):
            if not any(c.search(t) for c in _조건꼴):
                continue
            arr = [x for x in (((us.get(t) or {}).get("units") or {}).get(통화) or [])
                   if "start" not in x and x.get("end") and abs(_일수(x["end"], 기준일들[i])) <= 근접 and not _재무양식밖(x)]
            x = _가까운(arr, 기준일들[i])
            if x is not None and x.get("val"):
                낸.append((t, float(x["val"]), "companyfacts %s %s" % (x.get("form") or "?", x.get("end"))))
        if 낸:
            return 낸
        for 이름, 파 in reversed(_차원파일들(_차폴더)):
            본 = {}
            for x in 파["사실"]:
                짧 = (x.get("개념") or "").partition(":")[2]
                if not any(c.search(짧) for c in _조건꼴):
                    continue
                c = 파["맥락"].get(x["맥락"]) or {}
                if c.get("시작") or c.get("형식차원") or not c.get("끝") or abs(_일수(c["끝"], 기준일들[i])) > 근접:
                    continue
                if any(not any(g.search(a) for g in _조건곁) for a in (c.get("차원") or {})):
                    continue
                try:
                    v = float(x["값"])
                except (TypeError, ValueError):
                    continue
                if v:
                    본[짧] = max(본.get(짧, 0.0), v)          # 공정가치 표의 합계 줄(수준별 줄보다 크거나 같다)
            if 본:
                return [(t, v, "인스턴스 %s 공정가치 표" % 이름) for t, v in sorted(본.items())]
        return 낸
    if us and n and _조건꼴 and _급자총 and _급자총 > 0:
        for i in range(n - 1, -1, -1):
            줄 = _조건잔액(i)
            if not 줄:
                continue
            총 = [z for z in 줄 if not re.search(r"(?i)(?:current)$", z[0])]
            합 = max(z[1] for z in 총) if 총 else sum(z[1] for z in 줄)
            if 합 < _급자총 * _미배분항목물음몫:
                break
            if i < n - 1:
                # 기준일 열에는 없고 앞 열에만 있다(그 사이 지급 · 정산했거나 기준일 공시가 태그하지 않음). 물음은 세우지 않고 주의만 적는다
                주의.append("**조건부 대가 · 인수 관련 부채 %s 이 %s열(%s)에 있었고 기준일 열에서는 찾지 못했습니다**(%s). 기준일 공시의 공정가치 주석에 남아 있으면 "
                           "그 금액이 든 부채 행과 소비처를 확인합니다(값은 옮기지 않았습니다)"
                           % (format(int(합), ","), 열글[i], 기준일들[i], " · ".join("%s %s" % (t, format(int(v), ",")) for t, v, _f in 줄)))
                break
            _행태 = {t: r for r, ts in 태그.items() for t in (ts or [])}
            든 = ["%s 는 행 %s" % (t, _행태[t]) for t, _v, _f in 줄 if t in _행태]
            부행 = [r for r in list(range(34, 44)) + list(range(45, 54)) if _값(r, i) and _값(r, i) >= min(z[1] for z in 줄) * 0.999]
            글 = ("%s열(%s) 조건부 대가 · 인수 관련 부채 %s 이 있습니다(%s). %s. 소비처 · 값 물음입니다. 원문 재무상태표 · 공정가치 주석에서 이 금액이 든 줄을 찾아 "
                 "13번 행과 소비처(운전자본 · 부채성 · 이자부부채)를 정하고 값 · 근거를 적습니다. 다른 부채 행에 둔 채 운전자본 · 명시적 제외로 두면 브리지에서 "
                 "빠집니다. 넣지 않으면 그 까닭을 금액과 함께 사유로 적습니다(분류는 사람 몫, 값은 옮기지 않았습니다)"
                 % (열글[i], 기준일들[i], format(int(합), ","), " · ".join("%s %s, %s" % (t, format(int(v), ","), f) for t, v, f in 줄),
                    ("A2 가 %s 에 두었습니다" % " · ".join(든)) if 든 else
                    ("재무상태표 표면 줄이 아니라 다른 부채 행 안에 들었을 수 있습니다(그 열 값이 이 금액 이상인 부채 행 %s)"
                     % (" · ".join("%d %s" % (r, format(int(_값(r, i)), ",")) for r in 부행) or "없음"))))
            기타물음.append({"번호": None, "종류": "원천", "이름": "조건부 대가 부채 %s" % " · ".join(t for t, _v, _f in 줄), "금액": 합, "기본": None,
                          "원문값": {"값": sorted({합} | {v for _t, v, _f in 줄}), "허용": _원천물음금액허용,
                                  "출처": ["%s %s" % (t, format(int(v), ",")) for t, v, _f in 줄]},
                          "물음": 글})
            주의.append("**조건부 대가 · 인수 관련 부채 %s 이 있습니다**(%s열). 따로 둔 행이 없으면 다른 부채 행 안에 들어 브리지에서 빠질 수 있습니다. "
                       "소비처 · 값 물음으로 올렸습니다(값은 옮기지 않았습니다)" % (format(int(합), ","), 열글[i]))
            break
    if _급변들:
        주의.append("**재무상태표 행 값이 이웃 열에서 크게 뛰고 같은 날 사실이 공시마다 다르거나 열 사이 태그가 섞였습니다**(%s). 원천 물음으로 올렸습니다(값은 고치지 않았습니다)"
                   % " / ".join(_급변들))
    # 열마다 넓은 태그 상쇄 물음(VZ). 위 열넓은 가운데 남는 몫이 그 열 소계 차로 설명되지 않으면(두 번 셈과 빠짐이 상쇄)
    #   행마다 물음 하나를 세운다. 다른 열에서 「두 번 센 줄 의심」 으로 잡힌 행 · 태그가 이 열에도 쓰였으면 함께 적는다. 어느 행 · 값인지는 사람 몫
    _두번 = {}
    for x in 소계대조:
        for m in (x.get("미배분") or []):
            if m.get("뜻") == "두 번 센 줄 의심" and m.get("행"):
                _두번.setdefault((x["소계"], m["행"], m["태그"]), []).append(x["열"])
    _상쇄행 = {}
    _설명됨 = []
    for x in 열넓은:
        if x["상쇄"]:
            _상쇄행.setdefault(x["행"], []).append(x)
        elif x["차"] * x["남"] > 0:
            _설명됨.append(x)
    if _설명됨:
        # 소계 차가 넓은 태그의 남는 몫과 같으면 「같은 금액의 태그도 없다」 가 아니라 태그 바꿈 하나가 닫는다.
        #   그 짝을 한 줄로 적어 모순 장부 M-06 과 급변 물음을 잇는다
        주의.append("**열마다 넓이가 다른 태그로 찬 행이 소계 차를 설명합니다**: %s. 그 열 행 값을 넓은 표면 줄로 다시 세되, 그 줄이 품은 다른 행 몫(리스 · 조건부 대가 따위)은 "
                   "빼서 두 번 세지 않습니다(값은 고치지 않았습니다)"
                   % " / ".join("%s열 %d %s: %s %s · 넓은 태그 %s %s(%s열이 쓴 태그), 남는 몫 %s(그 열 %s 소계 차 %s)"
                                % (x["열"], x["행"], 행이름.get(x["행"], ""), " + ".join(x["좁은"]), format(int(x["좁은값"]), ","), " + ".join(x["넓은"]),
                                   format(int(x["넓은값"]), ","), x["넓은열"], format(int(x["남"]), ","), x["소계"], format(int(x["차"]), ","))
                                for x in _설명됨[:6]))
    for r, xs in sorted(_상쇄행.items()):
        각 = []
        for x in xs:
            i = x["열i"]
            같두 = ["%d %s %s(%s열에서 두 번 센 줄 의심)" % (q, t, format(int(_잔(t, i) or 0), ","), " · ".join(cs))
                   for (소, q, t), cs in sorted(_두번.items()) if 소 == x["소계"] and x["열"] not in cs and t in (태그.get(str(q)) or [])
                   and t in ((열태그.get(str(q)) or [((), None)] * n)[i][0]) and _잔(t, i)]
            각.append("%s열: %s %s 로 찼는데 %s열이 쓴 넓은 태그 %s 는 이 열 날 %s 이다. %s남는 %s 가 어느 행에도 없다. 이 열 %s 소계 차는 %s 뿐이다%s"
                     % (x["열"], " + ".join(x["좁은"]), format(int(x["좁은값"]), ","), x["넓은열"], " + ".join(x["넓은"]), format(int(x["넓은값"]), ","),
                        ("같은 구획 %s 를 빼고 " % " · ".join("%d %s" % (q, format(int(v), ",")) for q, v in x["흡수"])) if x["흡수"] else "",
                        format(int(x["남"]), ","), x["소계"], format(int(x["차"]), ","),
                        (". 같은 열에 %s" % " · ".join(같두)) if 같두 else ""))
        기타물음.append({"번호": None, "종류": "원천", "이름": "열마다 넓은 태그 상쇄 %d %s" % (r, 행이름.get(r, "")), "금액": xs[-1]["남"], "기본": None,
                      "미배분": True, "소계": xs[-1]["소계"], "상쇄행": r,     # 원문값은 싣지 않는다(기준일 열이 아닌 열의 물음이라 행 결정대조가 맞지 않다)
                      "물음": "%d %s 이 열마다 넓이가 다른 태그로 찼습니다. %s. 소계 차가 작은 것은 다른 행의 두 번 셈이 이 빠짐을 가렸을 수 있습니다(소계 대조만으로는 "
                              "보이지 않는 상쇄). 값 물음입니다. 열마다 그 날 재무상태표 표면 줄로 이 행과 같은 구획 행을 다시 세어 빠진 줄은 넣고 두 번 센 줄은 빼고, "
                              "고친 값과 출처를 근거에 적거나 지금 값이 맞는 까닭을 금액과 함께 사유로 적습니다(값은 고치지 않았습니다, 판단값 sec_원천문턱.json 미배분항목물음몫)"
                              % (r, 행이름.get(r, ""), " / ".join(각))})
        주의.append("**%d %s 은 열마다 넓이가 다른 태그로 찼고 소계 차로 설명되지 않는 남는 몫이 있습니다**(%s). 원천 물음으로 올렸습니다"
                   % (r, 행이름.get(r, ""), " · ".join("%s열 %s" % (x["열"], format(int(x["남"]), ",")) for x in xs)))
    # 할부 · 대출 · 금융채권 소비처 물음(VZ). 금융 부문(부문 축)이 없는 회사도 장비 할부채권 같은 금융채권을 매출채권 ·
    #   기타자산 행 안에 둔다(VZ 유동 15,547 이 매출채권 26,365 안, 회전일 72일). 기준일 열 금융채권꼴 잔액 태그(유동 · 비유동 이름, 내역 · 충당금 태그 뺌)가
    #   자산총계의 미배분항목물음몫 이상이면 그 금액이 든 행(태그 이름 줄기가 행 태그 안에 들면 그 행, 따로 행에 들었으면 그 행, 아니면 가리지 못함)과
    #   유동화 · 담보 차입 표지(판단값 sec_원천문턱.json 유동화차입표지)를 적어 소비처 물음을 세운다. 운전자본 · 금융 짝 · 비영업 가운데 어느 쪽인지는 사람 몫
    _할자총 = _값(33, n - 1) if n else None
    if us and n and _할자총 and _할자총 > 0 and 금융부문 is None:
        _할뽑 = 잔액뽑기(기준일들[n - 1])
        _할행태그 = {r: ((열태그.get(str(r)) or [((), None)] * n)[n - 1][0]) for r in list(range(7, 16)) + list(range(17, 32)) if str(r) in 원천}
        _할 = []
        for t in sorted(us):
            if (not re.search(r"(Current|Noncurrent)$", t) or not any(c.search(t) for c in _금융채권꼴) or any(w in t for w in _미배분제외말)
                    or any(c.search(t) for c in _할부채권제외꼴)):
                continue
            v = _고르기(us, (t,), _할뽑, 통화)[0]
            if not v or v < _할자총 * _미배분항목물음몫:
                continue
            줄기 = re.sub(r"(Net)?(Current|Noncurrent)$", "", t)
            유동 = not t.endswith("Noncurrent")
            구 = range(7, 16) if 유동 else range(17, 32)
            든 = next((r for r in 구 if t in _할행태그.get(r, ())), None)
            섞 = None if 든 is not None else next((r for r in 구 if any(줄기 in x and x != t for x in _할행태그.get(r, ())) and (_값(r, n - 1) or 0) >= v * (1 - _원천물음금액허용)), None)
            _할.append((t, v, 든, 섞))
        if _할:
            _표지 = [t for t in _문턱("유동화차입표지") if isinstance(t, str) and t in us
                   and any(x.get("val") for x in (((us.get(t) or {}).get("units") or {}).get(통화) or []) if (x.get("end") or "") >= 기준일들[0])]
            각 = []
            for t, v, 든, 섞 in _할:
                if 든 is not None:
                    자 = "13번 %d %s 에 이 태그로 들었다(행 값 %s)" % (든, 행이름.get(든, ""), format(int(_값(든, n - 1) or 0), ","))
                elif 섞 is not None:
                    자 = "13번 %d %s %s 안에 섞였다(행 태그 %s)" % (섞, 행이름.get(섞, ""), format(int(_값(섞, n - 1) or 0), ","), " + ".join(_할행태그.get(섞, ())))
                else:
                    자 = "어느 행 태그에도 이름이 없다(기타자산 행 안이거나 행 밖일 수 있다)"
                각.append("%s %s: %s" % (t, format(int(v), ","), 자))
            기타물음.append({"번호": None, "종류": "원천", "이름": "금융채권 소비처 %s" % " · ".join(t for t, *_r in _할), "금액": max(v for _t, v, *_r in _할), "기본": None,
                          "갈래": "금융채권", "소계": "자산총계",
                          "원문값": {"값": [v for _t, v, *_r in _할], "허용": _원천물음금액허용, "출처": ["%s %s" % (t, format(int(v), ",")) for t, v, *_r in _할]},
                          "물음": "기준일 열에 할부 · 대출 · 금융채권 꼴 잔액이 있습니다(%s). 금융 부문 축이 없어 금융 비대칭 검사가 서지 않습니다. 매출채권 행에 두면 운전자본 "
                                  "회전일에 할부 판매 금융이 섞이고, 기타자산 행의 기본 소비처(비영업자산)로 두면 주주가치에 더해집니다. %s"
                                  "값 물음입니다(소비처). 원문 주석(할부 · 대출채권, 유동화)으로 운전자본 · 금융 짝(유동화 차입과 함께) · 비영업 가운데 어느 쪽인지 정해 "
                                  "13번 행과 소비처, 까닭을 금액과 함께 적습니다(분류 · 소비처는 사람 몫, 판단값 sec_원천문턱.json 금융채권꼴 · 미배분항목물음몫)"
                                  % (" / ".join(각), ("유동화 · 담보 차입 표지 태그(%s)가 있습니다. 그 차입이 이자부부채에 들었으면 채권도 짝으로 맞는지 봅니다. "
                                                      % " · ".join(_표지)) if _표지 else "")})
            주의.append("**할부 · 대출 · 금융채권 꼴 잔액이 있고 금융 부문 축이 없습니다**(%s). 소비처 물음으로 올렸습니다" % " / ".join(각))
    # 소계 미배분 물음(CAT): 기준일 열 소계 차가 커도 같은 금액 태그가 없으면 주의 한 줄로만 남았다(금융채권 25,453 · 연금 3,610).
    #   기준일 열 소계 차가 자산총계의 미배분물음몫 이상이면, 어느 행에도 쓰이지 않은 잔액 태그 가운데 자산총계의 미배분항목물음몫 이상이고 차보다
    #   크지 않은 것(큰 차례로 미배분항목물음수)마다 값 · 소비처 물음을 세운다. 후보가 없으면 소계마다 하나. 어느 행 · 갈래인지는 사람 몫
    _자총 = _값(33, n - 1) if n else None
    if us and n and _자총 and _자총 > 0:
        _끝열 = 열글[n - 1]
        _쓴 = {t for v in 태그.values() for t in (v or [])}
        _뽑 = 잔액뽑기(기준일들[n - 1])
        _본 = set()
        _표면 = 표면구획(os.path.dirname(os.path.abspath(_차폴더)))
        # 표면 줄 가운데 companyfacts 에 없는 줄(회사 확장 태그 · 차원 사실 · 인스턴스에만 있는 태그)도 후보로 본다(DE)
        _표면줄들 = 표면줄(os.path.dirname(os.path.abspath(_차폴더)), 기준일들[n - 1])
        _밖줄 = [z for z in _표면줄들 if z["개념"].partition(":")[0] != "us-gaap" or z["차원"] or z["개념"].partition(":")[2] not in us]
        for x in 소계대조:
            if x["열"] != _끝열 or x["소계"] not in ("유동자산", "비유동자산", "유동부채", "비유동부채", "자산총계", "부채총계") or x["결과"] == "일치":
                continue
            차 = x["차"]
            if 차 <= 0 or 차 < _자총 * _미배분물음몫:
                continue
            후, 본값 = [], set()
            for t in (sorted(us) if _표면 else ()):              # 원문 재무상태표 표면 줄을 못 읽으면 태그 후보 없이 소계 물음 하나
                # 표면 줄 태그는 순액 줄 이름(PropertyPlantAndEquipment…AfterAccumulatedDepreciation…)의 Accumulated 를 내역 표지로 보지 않는다(아래 표면 줄과 같게).
                #   예: GM 의 유형자산 순액 54,798 이 「Accumulated」 로 빠지는 꼴
                if t in _쓴 or t in _본 or t in _미배분제외 or any(w in (re.sub(r"(After|NetOf)Accumulated", "", t) if t in _표면 else t) for w in _미배분제외말):
                    continue
                if t not in _표면 or _표면[t] not in (None, x["소계"]):
                    continue
                v = _고르기(us, (t,), _뽑, 통화)[0]
                if v and 0 < v <= 차 * 1.005 + 1 and v >= _자총 * _미배분항목물음몫:
                    후.append((v, t))
            for z in _밖줄:
                t = _표면줄이름(z)
                if t in _본 or z["구획"] not in (None, x["소계"]) or any(w in z["개념"] for w in _표면자본말):
                    continue
                # 표면 줄은 표의 줄이라 「AfterAccumulatedDepreciation · NetOfAccumulated…」(순액 줄 이름)의 Accumulated 는 내역 표지로 보지 않는다
                if any(w in re.sub(r"(After|NetOf)Accumulated", "", z["개념"]) for w in _미배분제외말) or z["개념"].partition(":")[2] in _미배분제외:
                    continue
                v = z["값"]
                if v and 0 < v <= 차 * 1.005 + 1 and v >= _자총 * _미배분항목물음몫:
                    후.append((v, t))
            후.sort(key=lambda z: (-z[0], z[1]))
            고른 = []
            # 그 소계 구획의 13번 행에 이미 같은 기준일 값이 든 줄은 빠진 줄이 아니다(같은 항목의 다른 태그 · 확장 태그). 예: GM.
            #   행 19 에 든 32,244 가 gm:OperatingLeaseRightOfUseAssetNoncurrent 로 다시 물음에 섰다
            _구행 = {"유동자산": range(7, 16), "비유동자산": range(17, 32), "자산총계": range(7, 32),
                    "유동부채": range(34, 44), "비유동부채": range(45, 54), "부채총계": range(34, 54)}.get(x["소계"], ())
            _행값 = [_값(r, n - 1) for r in _구행 if str(r) in 원천 and _값(r, n - 1)]
            for v, t in 후:
                if v in 본값 or any(abs(v - w) <= max(0.0005 * v, 1.0) for w in _행값):
                    continue
                본값.add(v)
                고른.append((v, t))
                if len(고른) >= (_미분류항목물음수 if x["소계"] in ("자산총계", "부채총계") else _미배분항목물음수):
                    break
            머 = ("기준일 열 %s %s 의 13번 행 합이 공시 소계 %s 보다 %s 모자랍니다(자산총계의 %.1f%%)"
                 % (_끝열, x["소계"], format(int(x["공시"]), ","), format(int(차), ","), 100.0 * 차 / _자총))
            for v, t in 고른:
                _본.add(t)
                갈 = _표면갈래(t, x["소계"])
                기타물음.append({"번호": None, "종류": "원천", "이름": "미배분 잔액 %s" % t, "금액": v, "기본": None, "미배분": True, "소계": x["소계"],
                              "원문값": {"값": [v, 차], "허용": _원천물음금액허용, "출처": ["%s %s" % (t, format(int(v), ",")), "%s 차 %s" % (x["소계"], format(int(차), ","))]},
                              **({"갈래": 갈} if 갈 else {}),
                              "물음": "%s %s 이 어느 13번 행에도 쓰이지 않았습니다. %s%s. 값 물음입니다(소비처 · 값). 원문 재무상태표 · 주석에서 이 줄을 찾아 "
                                      "13번 행과 값, 소비처를 정합니다(금융 자회사 채권 · 연금 · 장기 충당부채 같은 줄은 브리지에서 주당가치를 움직입니다). "
                                      "행에 넣으면 값 · 근거 · 소비처를 적고, 넣지 않으면 그 까닭을 금액과 함께 사유로 적습니다"
                                      % (t, format(int(v), ","), _갈래말.get(갈, ""), 머)})
            if not 고른:
                기타물음.append({"번호": None, "종류": "원천", "이름": "기준일 열 소계 미배분 %s" % x["소계"], "금액": 차, "기본": None, "미배분": True, "소계": x["소계"],
                              "물음": "%s. 같은 금액이나 그보다 작은 큰 잔액 태그를 찾지 못했습니다(회사 확장 태그 · 여러 줄의 합일 수 있습니다). 값 물음입니다(소비처 · 값). "
                                      "원문 재무상태표로 빠진 줄을 세어 13번 행과 값, 소비처를 정하거나, 넣지 않는 까닭을 금액과 함께 사유로 적습니다" % 머})
            주의.append("**%s.** 물음으로 올렸습니다(후보 %s, 값은 옮기지 않았습니다)"
                       % (머, " · ".join("%s %s" % (t, format(int(v), ",")) for v, t in 고른) or "없음"))
    # 금융 부문 표면 줄: 기준일 열 표면 줄 가운데 금융채권 꼴 · 차입 꼴 이름의 줄과 그 줄이 든 13번 행(없으면 None).
    #   DCF적합성 이 금융 차입 · 금융채권 비대칭을 볼 재료다(값은 옮기지 않는다. 짝 처리 · 소비처는 사람 몫)
    if 금융부문 is not None and us and n:
        _줄들 = 표면줄(os.path.dirname(os.path.abspath(_차폴더)), 기준일들[n - 1])
        _행태그 = {}
        for r, ts in 태그.items():
            for t in ts or []:
                _행태그.setdefault(t, int(r) if "%s" % r and ("%s" % r).isdigit() else r)
        for 키, 꼴, 쪽 in (("금융채권", _금융채권꼴, ("유동자산", "비유동자산", "자산총계", None)),
                         ("표면차입", _표면차입꼴, ("유동부채", "비유동부채", "부채총계", None))):
            금융부문[키] = [{"개념": z["개념"], "이름": _표면줄이름(z), "값": z["값"], "차원": z["차원"],
                         "행": _행태그.get(z["개념"].partition(":")[2]) if z["개념"].startswith("us-gaap:") and not z["차원"] else None}
                        for z in _줄들 if z["값"] and z["구획"] in 쪽 and any(c.search(z["개념"].partition(":")[2]) for c in 꼴)
                        and not any(c.search(z["개념"].partition(":")[2]) for c in _표면차입제외꼴 if 키 == "표면차입")]
    # 지분법 상장 투자 시가(KO): 10-K 가 지분법 투자 가운데 상장 투자의 시가(EquityMethodInvestmentQuotedMarketValue)를
    #   내는데 20(장부)과 크게 달라도 물음 없이 장부로 브리지에 더해졌다(KO FY2025 시가 34,286 대 20 장부 20,235). 시가가 있는 가장 늦은 열에서 20 과의 차가
    #   20 의 문턱(지분법시가차몫) 이상이면 주의와 소비처 · 값 물음을 세운다. 시가로 바꿀지 · 상장분만 가를지는 사람 몫이다(값은 고치지 않는다)
    if us and _지분법시가태그:
        for i in range(n - 1, -1, -1):
            장 = _값(20, i)
            시, 시태그 = None, None
            for t in _지분법시가태그:
                시 = _고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0]
                if 시 is not None:
                    시태그 = t
                    break
            if 시 is None:
                continue
            if 장 and abs(시 - 장) >= abs(장) * _지분법시가차몫:
                글 = ("%s열(%s) 지분법 투자 가운데 상장 투자의 시가 %s(%s)가 20 지분법투자 장부 %s(상장 · 비상장 합)와 %.0f%% 다릅니다. 시가는 상장 투자만의 값이라 "
                     "장부 전체와 바로 견줄 수 없습니다. 10-K 지분법 주석에서 상장 투자의 장부(carrying value)와 시가를 보고, 20 을 장부대로 둘지 상장분을 시가로 "
                     "적을지(소비처 · 값)를 정합니다. 장부대로 두면 그 까닭을 사유로 적습니다(브리지에서 차이만큼 주당가치가 달라집니다)"
                     % (열글[i], 기준일들[i], format(int(시), ","), 시태그, format(int(장), ","), 100.0 * (시 - 장) / abs(장)))
                주의.append("**지분법 상장 투자 시가 %s 가 20 장부 %s 와 %.0f%% 다릅니다**(%s열, %s). 장부대로 브리지에 더해집니다. 소비처 · 값 물음으로 올렸습니다"
                           "(값은 고치지 않았습니다)" % (format(int(시), ","), format(int(장), ","), 100.0 * (시 - 장) / abs(장), 열글[i], 시태그))
                _물음더하기(20, 장, 글, "소비처")
            break
    # 시장성 증권 총액 이름: 9 를 MarketableSecurities(유동 · 비유동을 함께 담을 수 있는 이름)로 채운 열에 비유동 시장성 태그가 따로 있으면
    #   9 가 비유동 몫까지 품을 수 있다. 28 을 유동 몫을 품는 이름(EquitySecuritiesFvNiCurrentAndNoncurrent)으로 채운 열에 9 가 있으면 28 의 유동 몫이 9 안일 수 있다
    for i in range(n):
        뽑 = 잔액뽑기(기준일들[i])
        if _값(9, i) is not None and "MarketableSecurities" in (태그.get("9") or []) and us:
            먼 = [t for t in 잔액표[9][1][:-1] if _고르기(us, (t,), 뽑, 통화)[0] is not None]
            비 = [(t, _고르기(us, (t,), 뽑, 통화)[0]) for t in _시장성비유동태그]
            비 = [(t, v) for t, v in 비 if v]
            if not 먼 and 비:
                글 = ("%s열 9 를 MarketableSecurities %s 으로 채웠는데 같은 열에 %s 이 따로 있습니다. 그 이름은 유동 · 비유동을 함께 담을 수 있어 9 가 비유동 몫까지 "
                     "품을 수 있습니다. 재무상태표 표면 줄로 9 의 유동 몫만 남기고 근거를 적거나, 표면 줄과 같으면 그 까닭을 사유로 적습니다"
                     % (열글[i], format(int(_값(9, i)), ","), " · ".join("%s %s" % (t, format(int(v), ",")) for t, v in 비)))
                주의.append("**" + 글.split(". ")[0] + ".** 물음으로 올렸습니다(값은 고치지 않았습니다)")
                _물음더하기(9, _값(9, i), 글, "소비처")
        if i == n - 1 and _값(9, i) and _값(28, i) and us:
            쓴28 = [t for t in 잔액표[28][1] if _고르기(us, (t,), 뽑, 통화)[0] is not None][:1]
            if 쓴28 and 쓴28[0] in _유동몫품는28태그:
                글 = ("기준일 열 28 %s(%s)은 유동 몫을 품는 이름이고 같은 열 9 시장성 증권 %s 이 따로 있습니다. 유동 지분증권이 9 안에도 들어 두 번 셀 수 있습니다. "
                     "값 물음입니다(소비처 · 값). 주석(투자 · 공정가치 표)으로 28 의 비유동 몫만 남기고 근거를 적거나, 겹치지 않으면 그 까닭을 금액과 함께 사유로 적습니다"
                     % (format(int(_값(28, i)), ","), 쓴28[0], format(int(_값(9, i)), ",")))
                주의.append("**기준일 열 28 이 유동 몫을 품는 이름(%s)이고 9 시장성 증권이 따로 있습니다.** 두 번 셀 수 있어 물음으로 올렸습니다(값은 고치지 않았습니다)" % 쓴28[0])
                _물음더하기(28, _값(28, i), 글, "소비처")
    # 제한 자산(LOW 8 ShortTermInvestments 307 = RestrictedCashAndInvestmentsCurrent 307): 현금성 행(기본 「현금성」)의 기준일 열이
    #   제한 자산 태그와 같은 금액이거나 그 행 태그 이름이 제한(Restricted)이면 소비처 물음. 사용 제한 자산이 현금성으로 브리지에 더해진다. 분류는 사람 몫
    for i, t, v, 제한 in 현금대체:
        if 제한:
            _물음더하기(7, v, "%s열 7 현금및현금성자산 %s 을 합계 태그 %s 로 채웠는데 같은 열에 제한 현금(%s)이 있습니다. 합계가 그만큼 큽니다. 원문 재무상태표 현금 줄 · "
                              "현금흐름표 끝의 대사(cash, cash equivalents and restricted cash)로 7 을 표면 값으로 고치고 근거를 적거나, 제한 현금을 7 에 둔 까닭을 사유로 적습니다"
                       % (열글[i], format(int(v), ","), t, " · ".join("%s %s" % (r, format(int(w), ",")) for r, w in 제한)))
    for r in _제한자산물음행:
        v = _값(r, n - 1)
        if not v:
            continue
        같 = None
        for t in _제한자산태그:
            w = _고르기(us, (t,), 잔액뽑기(기준일들[n - 1]), 통화)[0] if us else None
            if w and abs(w - v) <= max(1.0, abs(v) * 1e-6):
                같 = t
                break
        이름제한 = [t for t in (태그.get(str(r)) or []) if "Restricted" in t and t not in _현금합계대체]   # 합계 대체 태그는 위 현금대체가 따로 묻는다
        if not (같 or 이름제한):
            continue
        까닭 = ("제한 자산 태그 %s 와 같은 금액" % 같) if 같 else ("태그 이름이 제한 자산(%s)" % " · ".join(이름제한))
        주의.append("**%d %s 기준일 열 %s 이 %s입니다.** 사용이 제한된 자산이면 스캐폴드 기본(현금성)대로 브리지에 더해지면 안 됩니다. 소비처 물음으로 올렸습니다"
                   "(값은 고치지 않았습니다)" % (r, 행이름.get(r, ""), format(int(v), ","), 까닭))
        기타물음.append({"번호": r, "종류": "소비처", "이름": 행이름.get(r, ""), "금액": v, "기본": "현금성", "제한": 같 or 이름제한,
                      "물음": "기준일 열 %d %s %s(태그 %s)이 %s입니다. 스캐폴드 기본(현금성)대로 두면 주주가치에 더해집니다. 주석(restricted cash · investments)으로 "
                              "사용 제한과 그 까닭(보험 · 담보 · 법정 예치)을 보고 소비처(%s)를 정합니다. 제한이 없으면 그 까닭을 사유로 적습니다"
                              % (r, 행이름.get(r, ""), format(int(v), ","), " · ".join(태그.get(str(r)) or []) or "?", 까닭,
                                 " · ".join(("현금성", "비영업자산", "운전자본", "명시적 제외")))})
    # 미지급배당 몫(예: SBUX 35 · LOW 43): F 미지급배당 태그가 어느 13번 행에도 따로 실리지 않았으면 운전자본 부채 행
    #   (35 · 43 따위) 안에 묶여 있다. 그대로면 브리지에서 빠지지 않고 사이 단계가 133 에 지급 현금을 또 적으면 두 번 뺀다. 값은 옮기지 않고
    #   가를 물음(번호 없는 원천 물음 · 사유로 닫는다. 42 칸 0 으로 저절로 닫히지 않게)과 주의를 세운다. 어느 행에 묶였는지는 공시 주석으로 사람이 정한다(후보만 적는다)
    미지급배당 = None
    if us and n:
        _쓴태그 = {t for ts in 태그.values() for t in (ts or [])}
        for t in _미지급배당태그:
            if t in _쓴태그:
                break
            v = _고르기(us, (t,), 잔액뽑기(기준일들[n - 1]), 통화)[0]
            if not v:
                continue
            후보 = [r for r in _미지급배당품을행 if (_값(r, n - 1) or 0) >= v]
            앞열 = ["%s열 %s" % (열글[i], format(int(w), ",")) for i in range(n - 1)
                   for w in [_고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0]] if w]
            미지급배당 = {"열": 기준일들[n - 1], "금액": v, "태그": t, "후보행": 후보, "따로": False, "앞열": 앞열}
            후보글 = (" · ".join("%d %s %s" % (r, 행이름.get(r, ""), format(int(_값(r, n - 1)), ",")) for r in 후보)
                    or "금액이 그보다 큰 운전자본 부채 행 없음")
            주의.append("**F 미지급배당 %s(%s)이 13번 어느 행에도 따로 실리지 않았습니다.** 운전자본 부채 행 안에 묶여 있을 수 있습니다(후보 %s). "
                       "그대로면 브리지에서 빠지지 않습니다. 가를 물음을 올렸습니다(값은 옮기지 않았습니다)%s"
                       % (format(int(v), ","), t, 후보글, (". 앞 열: %s" % " · ".join(앞열)) if 앞열 else ""))
            기타물음.append({"번호": None, "종류": "원천", "이름": "미지급배당(F) 가르기", "금액": v, "기본": None, "미지급배당": True,
                          "물음": "기준일 열 F 미지급배당 %s(%s)이 13번 어느 행에도 따로 실리지 않았습니다. 미국 공시는 대개 미지급비용(35) · 기타유동부채(43) 안에 둡니다"
                                  "(금액이 그보다 큰 행: %s). 주석(accrued liabilities · other current liabilities 내역)으로 묶인 행을 찾아 그 행 기준일 열에서 이 금액을 빼고 "
                                  "42 기타금융부채(유동)에 근거와 함께 적습니다(브리지에서 빠지는 자리). 42 로 가르면 F 이전에 선언한 이 배당의 지급 현금을 사이 단계 133 에 다시 적지 않습니다. "
                                  "가른 뒤에도, 묶여 있지 않거나 가르지 않기로 했어도 그 사실을 사유로 적어 닫습니다(42 칸의 0 은 가른 표지가 아닙니다)"
                                  % (format(int(v), ","), t, 후보글)})
            break
    # 우선주(PG): 재무상태표 우선주 장부(PreferredStockValue 747, ESOP 전환우선주)를 읽지 않아 98 이 0 이고 갈래 「없음」 이면
    #   아무 검사도 묻지 않았다. 98 은 금액 칸이고 갈래(시가차감 · 부채성 · 지분동등)에 따라 값이 다르므로 옮기지 않는다. 후보로 적고 원천 물음(98)을 세운다
    #   (GOOGL) 의무전환우선주 장부 18,023 이 ConvertiblePreferredStockNonredeemableOrRedeemableIssuerOptionValue 로만 태그돼
    #   표에 없어 98 이 빈 채 말없이 돌았다. 장부 태그를 넓히고(문턱 우선주태그), 장부 태그를 못 찾아도 우선주 신호(기준일 열 발행 주식수 · 실적 열
    #   발행 현금 · 기준일 열 우선주 배당, 문턱 우선주주식수태그 · 우선주발행태그 · 우선주배당태그)가 하나라도 있으면 같은 물음을 세운다(98 = 0 이어도)
    우선주 = None
    신호 = []
    if us and n:
        for t in _우선주태그:
            값들 = [_고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0] for i in range(n)]
            if 값들[-1]:
                우선주 = {"태그": t, "값": 값들, "기준일값": 값들[-1]}
                break
        for t in _우선주주식수태그:
            v = _고르기(us, (t,), 잔액뽑기(기준일들[n - 1]))[0]
            if v:
                신호.append({"태그": t, "열": 열글[n - 1], "값": v, "뜻": "기준일 주식수"})
                break
        for t in _우선주발행태그:
            for i in range(n):
                v = _고르기(us, (t,), 흐름뽑기(*흐름기간들[i]), 통화)[0]
                if v:
                    신호.append({"태그": t, "열": 열글[i], "값": v, "뜻": "발행 현금"})
        for t in _우선주배당태그:
            v = _고르기(us, (t,), 흐름뽑기(*흐름기간들[n - 1]), 통화)[0]
            if v:
                신호.append({"태그": t, "열": 열글[n - 1], "값": v, "뜻": "우선주 배당"})
                break
        if 신호 and not 우선주:
            우선주 = {"태그": None, "값": [None] * n, "기준일값": None}
        if 우선주:
            우선주["신호"] = 신호
    if 우선주 and not 우선주.get("기준일값"):
        신글 = " · ".join("%s %s %s(%s)" % (x["열"], x["뜻"], format(int(x["값"]), ","), x["태그"]) for x in 신호)
        주의.append("**우선주 장부 태그는 없지만 우선주 신호가 있습니다**(%s). 98(우선주)은 옮기지 않았습니다. 재무상태표 · 주석에서 우선주 장부와 조건을 찾도록 "
                   "원천 물음(98)을 올렸습니다" % 신글)
        기타물음.append({"번호": 98, "종류": "원천", "이름": "우선주", "금액": None, "기본": None, "우선주": True,
                      "물음": "우선주 장부 태그(sec_원천문턱.json 우선주태그)는 없지만 우선주 신호가 있습니다(%s). 재무상태표 · 주석에서 우선주가 기준일에 남아 있는지, "
                              "장부와 전환 · 상환 조건을 찾습니다. 남아 있으면 가정 `구조.가치조정.우선주` 갈래(시가차감 · 부채성 · 지분동등)를 고르고 98 을 그 갈래대로 "
                              "적습니다(98 은 금액 칸, 주식수를 적지 않습니다). 기준일 전에 모두 상환 · 전환됐으면 그 사실과 주석 쪽을 사유로 적어 닫습니다" % 신글})
    elif 우선주:
        전환 = None
        for t in _우선주전환태그:
            v = _고르기(us, (t,), 흐름뽑기(*흐름기간들[n - 1]), 통화)[0]
            if v:
                전환 = {"태그": t, "주식수": v, "기간": list(흐름기간들[n - 1])}
                break
        우선주["전환주식수"] = 전환
        전글 = (", 보통주 환산 희석 주식수 %s(%s, %s~%s)" % (format(int(전환["주식수"]), ","), 전환["태그"], *전환["기간"])) if 전환 else ""
        주의.append("**우선주 장부가 있습니다**(기준일 열 %s, %s%s). 98(우선주)은 금액 칸이라 옮기지 않았습니다. 갈래를 정하도록 원천 물음(98)을 올렸습니다"
                   % (format(int(우선주["기준일값"]), ","), 우선주["태그"], 전글))
        기타물음.append({"번호": 98, "종류": "원천", "이름": "우선주", "금액": 우선주["기준일값"], "기본": None, "우선주": True,
                      "물음": "기준일 열 우선주 장부 %s(%s%s)가 있습니다. 가정 `구조.가치조정.우선주` 갈래를 고르고 98 을 그 갈래대로 적습니다: 시가차감(98 = 우선주 수 × "
                              "우선주 종가 ÷ 환산배율, 금액) · 부채성(이자부부채 줄에 넣고 98 = 0) · 지분동등(98 = 0, 보통주 환산 수를 956 에). 98 에 주식수를 적지 않습니다"
                              "(엔진은 98 을 금액으로 뺍니다). 고른 갈래와 까닭(전환 · 상환 조건, 주석 쪽)을 사유로 적어 닫습니다"
                              % (format(int(우선주["기준일값"]), ","), 우선주["태그"], 전글)})
    # 비시장 지분증권(GOOGL 29 OtherLongTermInvestments 135,230 가운데 측정대안 128,169): 시가가 없는 지분증권 장부를
    #   기준일 열에서 읽어 적는다(값은 옮기지 않는다). 자체검사 ⑳ 가 금융상품 성격 장부를 「시가 ≈ 장부」 로 적지 않게 하는 재료다
    비시장지분 = None
    if us and n:
        for t in _비시장지분태그:
            v = _고르기(us, (t,), 잔액뽑기(기준일들[n - 1]), 통화)[0]
            if v:
                비시장지분 = {"태그": t, "열": 열글[n - 1], "기준일값": v}
                break
    # 사업결합(HD): 기준일 누계 열(9M27A) 안의 인수(Mingledorff's, 현금 1,813)를 편입으로 세우지 않았고, 거친바퀴 편입 글은
    #   「피취득 회사 매출은 원천에 없다」 고만 적었다. 회계연도(10-K 연간)마다 사업결합 태그 값을 「해」 에 모아 거친바퀴가 찾은 값을 적게 하고, 기준일 누계 열의
    #   사업결합 현금 유출은 편입 후보로 적는다. 전년(마지막 연간 열) 매출의 기준일편입물음몫 이상이면 주의와 원천 물음. 편입으로 볼지는 사람이 정한다(값은 고치지 않는다)
    사업결합 = {"해": {}, "기준일누계": None}
    if us and _사업결합태그:
        늦 = {}
        for t in _사업결합태그:
            for x in ((us.get(t) or {}).get("units") or {}).get(통화) or []:
                if x.get("form") not in ("10-K", "10-K/A") or not x.get("start") or not x.get("end") or x.get("val") is None:
                    continue
                if not 330 <= _일수(x["end"], x["start"]) <= 380:
                    continue
                y = x["end"][:4]
                if (y, t) in 늦 and 늦[(y, t)] > (x.get("filed") or ""):
                    continue
                늦[(y, t)] = x.get("filed") or ""
                사업결합["해"].setdefault(y, {})[t] = float(x["val"])
        if n and _일수(흐름기간들[n - 1][1], 흐름기간들[n - 1][0]) < 330:
            for t in _사업결합유출태그:
                v = _고르기(us, (t,), 흐름뽑기(*흐름기간들[n - 1]), 통화)[0]
                if v:
                    사업결합["기준일누계"] = {"열": 열글[n - 1], "기간": list(흐름기간들[n - 1]), "태그": t, "값": v}
                    break
    # 첫 사용자 시험(MSFT). 인수 현금을 회사 확장 태그(msft:AcquisitionsNetOfCashAcquiredAndPurchasesOfIntangibleAndOtherAssets, FY2024 69,132)로만
    #   적은 회사는 companyfacts(표준 태그만)에 사업결합 유출이 없어 A2 가 놓쳤다. 받아 둔 인스턴스의 확장 태그 가운데 이름이 판단값 사업결합확장꼴인
    #   연간 값을 해에 적고(표준 유출 태그가 없는 해만), 직전 연간 매출의 기준일편입물음몫 이상이면 주의와 원천 물음을 세운다(값은 고치지 않는다)
    if us and _사업결합확장꼴:
        확 = []
        for 개, 줄 in sorted(인스턴스흐름(_차폴더).items()):
            이 = 개.split(":")[-1]
            if 개.startswith(("us-gaap:", "dei:", "srt:", "ifrs-full:")) or not any(re.search(k, 이) for k in _사업결합확장꼴):
                continue
            for 시, 끝, v, 접 in 줄:
                y = 끝[:4]
                if not v or not 330 <= _일수(끝, 시) <= 380 or any(t in 사업결합["해"].get(y, {}) for t in _사업결합유출태그) \
                        or 개 in 사업결합["해"].get(y, {}):
                    continue
                사업결합["해"].setdefault(y, {})[개] = abs(v)
                확.append((y, 개, abs(v), 접))
        if 확:
            사업결합["확장태그"] = [{"해": y, "개념": 개, "값": v, "접수번호": 접} for y, 개, v, 접 in 확]
            전매 = next((_값(62, i) for i in range(n - 1, -1, -1) if _값(62, i)), None)
            큰 = [x for x in 확 if 전매 is None or x[2] / 전매 >= _기준일편입물음몫]
            글 = " · ".join("FY%s %s %s(%s)" % (y, 개, format(int(v), ","), 접) for y, 개, v, 접 in 큰[:6])
            if 큰:
                주의.append("**인수 현금이 회사 확장 태그에만 있습니다: %s.** 표준 사업결합 태그(%s)에 없어 사업결합 · 편입 판단이 이 값을 보지 못했습니다. "
                           "값은 고치지 않았습니다" % (글, " · ".join(_사업결합유출태그)))
                기타물음.append({"번호": None, "종류": "원천", "이름": "회사 확장 태그의 인수 현금(편입 후보)", "금액": 큰[0][2], "기본": None, "편입후보": True,
                              "물음": "받아 둔 인스턴스의 회사 확장 태그에 연간 인수 현금이 있습니다: %s. 확장 태그 이름에 무형자산 · 기타 자산 매입이 함께 든 꼴이면 "
                                      "그 몫을 가릅니다. 10-K 사업결합 주석에서 피취득 회사, 취득일, 대가, 취득일 뒤 매출을 찾아 편입인지 정하고, 편입이면 그 해 매출 증가율 근거 · "
                                      "거친바퀴 편입 크기에 적습니다. 편입이 아니면 그 까닭을 사유로 적어 닫습니다" % 글,
                              "원문값": {"값": sorted({x[2] for x in 큰}), "허용": _원천물음금액허용,
                                       "출처": ["%s FY%s %s" % (개, y, format(int(v), ",")) for y, 개, v, _ in 큰]}})
    _편 = 사업결합["기준일누계"]
    if _편:
        전매 = next((_값(62, i) for i in range(n - 2, -1, -1) if _값(62, i)), None)
        몫 = (_편["값"] / 전매) if 전매 else None
        _편["전년매출몫"] = 몫
        주의.append("**기준일 누계 열 %s(%s~%s)에 사업결합 현금 유출 %s(%s)이 있습니다.** 기준일 전 인수로 연결 범위가 바뀌었을 수 있습니다(편입 후보%s). "
                   "값은 고치지 않았습니다" % (_편["열"], _편["기간"][0], _편["기간"][1], format(int(_편["값"]), ","), _편["태그"],
                                         (", 직전 연간 매출의 %.2f%%" % (몫 * 100)) if 몫 is not None else ""))
        if 몫 is None or 몫 >= _기준일편입물음몫:
            기타물음.append({"번호": None, "종류": "원천", "이름": "기준일 누계 열 사업결합(편입 후보)", "금액": _편["값"], "기본": None, "편입후보": True,
                          "물음": "기준일 누계 열 %s(%s~%s)에 사업결합 현금 유출 %s(%s)이 있습니다%s. 10-Q 사업결합 주석 · MD&A 에서 피취득 회사, 취득일, 대가, "
                                  "취득일 뒤 매출을 찾아 편입인지 정합니다. 편입이면 매출 증가율 근거 · 거친바퀴 편입 크기에 그 몫을 적고, 편입이 아니면(자산 취득 따위) "
                                  "그 까닭을 사유로 적어 닫습니다"
                                  % (_편["열"], _편["기간"][0], _편["기간"][1], format(int(_편["값"]), ","), _편["태그"],
                                     ("(직전 연간 매출의 %.2f%%)" % (몫 * 100)) if 몫 is not None else "")})
            # 원문 값(HD): 사유가 원문과 다른 인수 금액(3.1bn, 원문 Mingledorff's 1.1bn)을 적어도 받혔다. 이 물음이 견줄
            #   원문 값(현금 유출 · 인스턴스의 피취득 회사별 사업결합 사실)을 물음에 싣는다. 넘긴몫 이 사유의 단위 붙은 금액을 이 값과 견줘 까닭경보를 낸다
            _편멤 = 사업결합피취득(_차폴더, _편["기간"][0], _편["기간"][1])
            _편["피취득"] = _편멤
            기타물음[-1]["원문값"] = {"값": sorted({_편["값"]} | {x["값"] for x in _편멤}), "허용": _원천물음금액허용,
                                  "출처": ["%s %s" % (_편["태그"], format(int(_편["값"]), ","))]
                                         + ["%s %s(%s, %s)" % (x["멤버"], format(int(x["값"]), ","), x["개념"], x["날"]) for x in _편멤]}
            if _편멤:
                기타물음[-1]["물음"] += (". 받아 둔 인스턴스의 피취득 회사별 사업결합 사실: %s"
                                     % " · ".join("%s %s(%s)" % (x["멤버"], format(int(x["값"]), ","), x["개념"]) for x in _편멤[:6]))
    # 1.1.3(A5) — 리스 구분(운용 · 금융)을 잔액일마다 따로 적는다. 39 · 47 · 19 는 둘을 합친 행이라 US GAAP 운용리스(리스료가 영업비용에 남는다)를
    #   브리지에서 또 빼면 이중 차감이다 — `리스판정.py` 가 이 칸을 읽어 회계기준 · 리스 구분으로 판정하고 고친다(행 값은 여기서 바꾸지 않는다)
    리스구분 = {"회계기준": "US GAAP" if us else ("IFRS" if ifrs else None), "잔액일": list(기준일들)}
    for 칸, t in (("운용부채유동", "OperatingLeaseLiabilityCurrent"), ("운용부채비유동", "OperatingLeaseLiabilityNoncurrent"),
                 ("금융부채유동", "FinanceLeaseLiabilityCurrent"), ("금융부채비유동", "FinanceLeaseLiabilityNoncurrent"),
                 ("운용사용권", "OperatingLeaseRightOfUseAsset"), ("금융사용권", "FinanceLeaseRightOfUseAsset")):
        리스구분[칸] = [(_고르기(us, (t,), 잔액뽑기(기준일들[i]), 통화)[0] if us else None) for i in range(len(기준일들))]
    리스구분["태그"] = {k: 태그.get(k) for k in ("17", "19", "39", "47")}
    # 운용 태그가 합계인 열은 운용 몫 = 합계 - 금융(리스판정이 「이미 갈라짐」 으로 잘못 읽지 않게). 표시줄 · 합계 열 · 금융 몫 모르는 열을 함께 적는다
    for i in range(n):
        if 합계열[i]:
            for 운, 금 in (("운용부채유동", "금융부채유동"), ("운용부채비유동", "금융부채비유동")):
                if 리스구분[운][i] is not None and 리스구분[금][i]:
                    리스구분[운][i] = 리스구분[운][i] - 리스구분[금][i]
    리스구분["합계열"] = 합계열
    리스구분["금융몫모름"] = [기준일들[i] for i in 금융몫모름]
    리스구분["표시줄"] = 리표
    리스구분["옮김"] = 리스옮김
    리스구분["표시줄미확인"] = 표시줄미확인
    리스물음 = []
    if 표시줄미확인:
        리스물음.append({"번호": None, "종류": "리스", "이름": "리스 표시줄 미확인 열",
                       "물음": "%s 은 리스 금액이 다른 표면 줄 안에 있는지 확인하지 못해 그 행에서 빼지 않았습니다(다른 열은 그 줄 안이었습니다). 값 물음입니다(소비처 · 값). "
                               "리스 분류(운용 · 금융)만 적어서는 닫히지 않습니다. 그 열의 공시 인스턴스를 받아 "
                               "다시 돌리거나, 원문 재무상태표 · 리스 주석으로 그 열의 행 값을 고치고 근거를 적습니다. 그대로 두면 그 열은 리스가 두 번 셉니다"
                               % " · ".join(sorted({"%s열 %d" % (x["열"], x["행"]) for x in 표시줄미확인}))})
    if (n - 1) in 금융몫모름:
        앞 = next((i for i in range(n - 2, -1, -1) if 합계열[i]), None)
        앞금 = (리스구분["금융부채유동"][앞] or 0.0) + (리스구분["금융부채비유동"][앞] or 0.0) if 앞 is not None else None
        리스물음.append({"번호": None, "종류": "리스", "이름": "기준일 열 39 · 47 의 금융리스",
                       "물음": "기준일 열 39 · 47 리스부채(%s · %s)는 운용리스 태그로 실렸지만 금융리스를 품은 합계입니다(%s). 이 열의 금융리스 금액은 태그가 없습니다%s. "
                               "주석에서 기준일 금융리스 금액을 읽어 이자부부채 줄(38 · 45)로 옮길지 정합니다. 섞인 채로 리스 스위치(리스부채포함)를 「제외」 로 두면 "
                               "금융리스도 순차입에서 빠집니다. 스위치 값과 39 · 47 · 19 소비처는 사람이 정합니다"
                               % (format(int(_값(39, n - 1) or 0), ","), format(int(_값(47, n - 1) or 0), ","),
                                  "표시줄 목록 %s" % " · ".join(금융in운용) if 금융in운용 else "운용리스 만기표 대조",
                                  (", 직전 합계 열 %s 금융리스 %s" % (기준일들[앞], format(int(앞금), ","))) if 앞금 else "")})
    # 소비처 물음의 지금 읽기(예: MCD 38): 겹침 · 차입 물음은 「기본」 을 비워 둔다(소비처를 적으면 닫히는 길).
    #   그런데 넘긴몫이 그 빈 기본을 「어디에도 안 닿음 · 확인할 지금 값이 없음」 으로 읽었다. 엔진은 소비처가 비면 고정 줄(엔진/noa.py 분류고정, 38 은
    #   이자부부채)대로 읽으므로 물음 글에 그 지금 읽기와 닫는 길을 적는다. 「기본」 칸은 바꾸지 않는다(바꾸면 소비처로 닫힌 옛 줄이 다시 열린다)
    for q in 기타물음:
        if q.get("종류") == "소비처" and q.get("번호") is not None and not q.get("기본"):
            G = _엔진고정분류(q["번호"])
            if G and "(소비처 · 값)" in q["물음"]:
                # 값 물음은 소비처만으로 닫히지 않는다(넘긴몫 값물음). 소비처로 닫으라는 글을 붙이지 않는다
                로 = "로" if (ord(G[-1]) - 0xAC00) % 28 in (0, 8) else "으로"
                q["물음"] = q["물음"] + (" 지금 `소비처.%s` 칸이 비어 있으면 엔진은 고정 갈래 「%s」%s 읽습니다(%s). 값 물음이라 소비처만 적어서는 닫히지 않습니다. "
                                         "값을 고치고 근거를 적거나, 그대로 둘 까닭을 금액(장부 · 공정가치)과 함께 사유로 적습니다"
                                         % (q["번호"], G, 로, _고정갈래뜻.get(G, "")))
            elif G:
                로 = "로" if (ord(G[-1]) - 0xAC00) % 28 in (0, 8) else "으로"
                q["물음"] = q["물음"] + (" 지금 `소비처.%s` 칸이 비어 있으면 엔진은 고정 갈래 「%s」%s 읽습니다(%s). 그 갈래로 두려면 `소비처.%s` 에 「%s」 를 적어 닫습니다"
                                         % (q["번호"], G, 로, _고정갈래뜻.get(G, ""), q["번호"], G))
    return {"원천": 원천, "태그": 태그, "못찾음": 못찾음, "리스구분": 리스구분,
            "못찾은이름": {str(r): 행이름.get(r, "?") for r in 못찾음},
            "빈필수": 빈필수,
            "빈필수이름": {str(r): 행이름.get(r, "?") for r in 빈필수},
            "주의": 주의, "통화": 통화, "소계대조": 소계대조, "미배분": 미배분,
            "잔액일": 기준일들, "흐름기간": 흐름기간들,
            "가중주식": 가중, "주식수출처": 주식출처,
            "주식수클래스": {열글[i]: {m: v[0] for m, v in sorted(칸.items())} for i, 칸 in sorted(클쓴.items())},
            "미지급배당": 미지급배당,
            "우선주": 우선주,
            "전년동기": 전년동기,
            "비시장지분": 비시장지분,
            "사업결합": 사업결합,
            "차원차입": 차원차입,
            "금융부문": 금융부문,
            "물음": 자물음 + 기타물음 + 리스물음}


_고정갈래뜻 = {"이자부부채": "순차입에 들어 주주가치에서 빠집니다", "비영업자산": "주주가치에 더해집니다", "현금성": "주주가치에 더해집니다",
           "부채성차감": "주주가치에서 빠집니다"}


def _엔진고정분류(r):
    """13번 행 r 의 소비처가 비었을 때 엔진이 읽는 고정 갈래(엔진/noa.py `분류고정`). 고정 줄이 아니거나 못 읽으면 None."""
    try:
        if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from 엔진 import noa as _noa                              # noqa: PLC0415
        return next((G for G, 지도 in _noa.분류고정.items() if int(r) in 지도), None)
    except Exception:                                        # noqa: BLE001: 못 읽으면 종전처럼 비운다
        return None


def _달말(y, m):
    return (datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1))


def _규칙끝(y, m, 요일, 규칙):
    """52/53주 회계연도 말: 결산월 `m` 의 `y` 해에서 요일 `요일`(월 0)인 날. 「가까움」 = 달 말일에 가장 가까운 그 요일,
    「마지막」 = 그 달 안의 마지막 그 요일."""
    끝 = _달말(y, m)
    if 규칙 == "마지막":
        return 끝 - datetime.timedelta(days=(끝.weekday() - 요일) % 7)
    뒤 = (요일 - 끝.weekday()) % 7
    앞 = (끝.weekday() - 요일) % 7
    return 끝 + datetime.timedelta(days=뒤) if 뒤 < 앞 else 끝 - datetime.timedelta(days=앞)


def 오십삼주(cf, 결산월, 기준일들, 해수=None):
    """52/53주 회계연도 판정(COST · SBUX).
    10-K 의 `Assets` 잔액 날짜 가운데 결산월 말과 10일 안인 것을 회계연도 말 이력으로 모아, 모두 같은 요일이고 하나라도 달 말일이 아니면 52/53주 회사로 본다.
    반환: {"요일", "이력", "규칙"(이력에 맞는 규칙들), "실적끝"(잔액일마다 실제 회계연도 말 또는 None), "53주"(규칙마다 앞으로 `해수` 해 안의 53주 해 [{회계연도, 끝}])} | None.
    값은 바꾸지 않는다. 기간 축 · 워크북 12번 22 는 앞 실적 열을 월말로 세우고(기준일 열만 실제 재무기준일) 예측 해를 12개월로 센다. 그 차를 알린다."""
    해수 = int(해수 or _문턱("오십삼주살필해수")[0])
    해 = {}                                                   # 회계연도 말: 그 말이 기대는 결산월 말의 해
    for ns in ("us-gaap", "ifrs-full"):
        f = ((cf.get("facts") or {}).get(ns) or {}).get("Assets") or {}
        for arr in (f.get("units") or {}).values():
            for x in arr:
                if (x.get("form") or "").startswith(("10-K", "20-F", "40-F")) and x.get("end") and "start" not in x:
                    try:
                        d = datetime.date.fromisoformat(x["end"])
                    except ValueError:
                        continue
                    for y in (d.year, d.year - 1):
                        if abs((d - _달말(y, 결산월)).days) <= 10:
                            해[d] = y
    이력 = sorted(해)
    if 이력 and len({d.weekday() for d in 이력}) != 1:
        #  옛 10-K 잔액일이 달력 월말(2015-10-31 · 2016-10-31)이라 요일이 섞이면 None 이었다.
        #   가장 늦은 이력부터 거꾸로 같은 요일이 이어지는 해만 쓰고, 그 수가 문턱(오십삼주최소이력) 이상일 때만 판정한다
        뒤 = []
        for d in reversed(이력):
            if d.weekday() != 이력[-1].weekday():
                break
            뒤.append(d)
        if len(뒤) < int(_문턱("오십삼주최소이력")[0]):
            return None
        이력 = sorted(뒤)
    if len(이력) < 2 or len({d.weekday() for d in 이력}) != 1 or all(d == _달말(해[d], 결산월) for d in 이력):
        return None
    요일 = 이력[0].weekday()

    def _해(d):
        return 해[d]
    규칙 = [r for r in ("가까움", "마지막") if all(_규칙끝(_해(d), 결산월, 요일, r) == d for d in 이력)]
    실적끝 = []
    for 잔 in 기준일들:
        z = datetime.date.fromisoformat(잔)
        가 = [d for d in 이력 if abs((d - z).days) <= 10]
        실적끝.append(가[0].isoformat() if 가 else None)
    끝해 = _해(이력[-1])
    오 = {}
    for r in 규칙:
        앞 = _규칙끝(끝해, 결산월, 요일, r)
        낸 = []
        for y in range(끝해 + 1, 끝해 + 해수 + 1):
            e = _규칙끝(y, 결산월, 요일, r)
            if (e - 앞).days == 371:
                낸.append({"회계연도": "FY%d" % y, "끝": e.isoformat()})
            앞 = e
        오[r] = 낸
    return {"요일": "월화수목금토일"[요일], "이력": [d.isoformat() for d in 이력], "규칙": 규칙, "실적끝": 실적끝, "53주": 오}


def _가정곳(가정, 출력):
    """회계연도 말 이력을 적을 가정 파일. `--가정` 이 먼저, 없으면 `--출력` 이 `<회차>/_raw/` 안일 때 그 회차의 `가정_*.json` 하나
    (예시 · 템플릿 · 스키마는 뺀다. 회차실행.가정찾기 와 같은 규칙), 그것도 없으면 `가정.json`. 못 고르면 None."""
    if 가정:
        return 가정 if os.path.isfile(가정) else None
    import glob                                              # noqa: PLC0415
    import unicodedata                                       # noqa: PLC0415
    곳 = os.path.dirname(os.path.abspath(출력))
    if unicodedata.normalize("NFC", os.path.basename(곳)) != "_raw":
        return None
    폴더 = os.path.dirname(곳)
    후보 = [p for p in glob.glob(os.path.join(폴더, "*.json"))
          if re.match(r"가정_(?!(예시|템플릿|스키마))", unicodedata.normalize("NFC", os.path.basename(p)))]
    if len(후보) == 1:
        return 후보[0]
    p = os.path.join(폴더, "가정.json")
    return p if not 후보 and os.path.isfile(p) else None


def 회계연도말적기(가정곳, 이력, 재무기준일):
    """52/53주 회사의 10-K 회계연도 말 이력을 가정 `기간.회계연도말` 에 적는다.
    기간 축은 이 이력으로만 앞 실적 열의 실제 기간 끝(12번 22)을 보인다. 이력이 없으면 월말이다(요일로 짐작하지 않는다).
    가정의 재무기준일이 이 조립의 기준일과 다르면 적지 않는다(다른 회차의 가정). 값이 같으면 쓰지 않는다. 적었으면 True 를 돌려준다."""
    try:
        g = json.load(io.open(가정곳, encoding="utf-8"))
    except (OSError, ValueError):
        return False
    메 = g.get("메타") if isinstance(g.get("메타"), dict) else {}
    기 = g.get("기간")
    if not isinstance(기, dict) or (메.get("재무기준일") or 메.get("평가기준일")) != 재무기준일:
        return False
    새 = sorted(이력)
    if 기.get("회계연도말") == 새:
        return False
    기["회계연도말"] = 새
    io.open(가정곳, "w", encoding="utf-8").write(json.dumps(g, ensure_ascii=False, indent=1))
    return True


def 회사분기말들(cf):
    """회사가 실제로 공시한 기간 끝날(10-Q · 10-K · 20-F · 6-K 의 `Assets` 잔액 날짜) — 오름차순."""
    날 = set()
    for ns in ("us-gaap", "ifrs-full"):
        f = ((cf.get("facts") or {}).get(ns) or {}).get("Assets") or {}
        for arr in (f.get("units") or {}).values():
            for x in arr:
                if x.get("form") in ("10-Q", "10-K", "10-Q/A", "10-K/A", "20-F", "6-K", "40-F") and x.get("end") and "start" not in x:
                    날.add(x["end"])
    return sorted(날)


def 분기말어긋남(cf, 기준일, 근접=10):
    """기준일이 회사의 어떤 분기 종료일(±근접일)에도 맞지 않으면 경보 문장, 맞으면 None.
    회사의 분기말은 공시된 끝날에서 1년 단위로 이어 보아(아직 안 낸 분기도) 가장 가까운 앞뒤 둘을 제안한다."""
    날들 = 회사분기말들(cf)
    if not 날들:
        return None
    d = datetime.date.fromisoformat(기준일)
    실제 = {datetime.date.fromisoformat(e) for e in 날들[-12:]}
    후보 = set(실제)
    for x in 실제:                                                 # 아직 안 낸 분기 — 한 해 앞뒤로 이어 본다(실제 끝날과 겹치지 않는 것만)
        for k in (-1, 1):
            try:
                y = x.replace(year=x.year + k)
            except ValueError:                                     # 2/29
                y = x.replace(year=x.year + k, day=28)
            if not any(abs((y - z).days) <= 근접 for z in 실제):
                후보.add(y)
    if any(abs((y - d).days) <= 근접 for y in 후보):
        return None
    앞 = max((y for y in 후보 if y < d), default=None)
    뒤 = min((y for y in 후보 if y > d), default=None)
    return ("**기준일 %s 이 회사의 분기 종료일이 아닙니다** — 공시된 기간 끝날에서 이어 본 가까운 분기말은 %s 입니다. "
            "기준일을 그 가운데 하나로 고치거나(그때 시장 자료 · 유사기업 · 시세의 기준일도 같이 옮길지 정하십시오), "
            "기준일은 두고 실적 열을 직전 분기말로 두십시오. 셋째 열이 빈 것은 태그 문제가 아닙니다 — 없는 태그를 찾거나 "
            "다른 기간 값으로 손으로 메우지 마십시오"
            % (기준일, " · ".join(y.isoformat() for y in (앞, 뒤) if y)))


def _기간축():
    """곁의 `기간축.py` — 52/53주 판정(가까운 월말 · 결산일 평가 · 결산월 어긋남)을 기간 축과 같은 함수로 한다(1.1.9)."""
    여기 = os.path.dirname(os.path.abspath(__file__))
    if 여기 not in sys.path:
        sys.path.insert(0, 여기)
    import 기간축 as _축                                   # noqa: PLC0415
    return _축


def _결산일평가(기준일, 결산월, 근접=10):
    """재무기준일이 회계연도 말(그 날 또는 가장 가까운 월말(±근접일 — 52/53주 회계연도)이 결산월의 말일)이면 그 회계연도의 끝 해, 아니면 None.
    판정은 `기간축.결산일평가` 하나다 — 원천 조립과 기간 축이 갈리지 않는다(1.1.9)."""
    return _기간축().결산일평가(기준일, 결산월, 근접)


def _직전(기준일, 결산월, 반기, 해수=None):
    """실적 열의 날짜를 만든다: 직전 사업연도들 + 기준일까지의 누계 기간.

    **열 수**(`--해수` 를 무시하고 회계연도 2개만 줘서 템플릿 기본 실적연도수 3 의 FY2023A 열이 비었다).
    `해수` 는 가정 `기간.실적연도수`(기간 축의 FY실적 열 수)다. 분기 말이면 FY 열 `해수` 개 + 누계 열 하나, 회계연도 말이면 FY 열
    `해수` 개(마지막이 기준일)다: 기간 축의 실적 열과 같은 수다. 비우면 종전 그대로(분기 말 FY 둘 + 누계 · 회계연도 말 FY 셋).
    셋째 해부터의 잔액은 companyfacts 에 실린 그 전 해 10-K 의 값이다(10-K 재무상태표는 두 해, 손익은 세 해를 싣는다: 잔액뽑기는 같은 날
    값 가운데 늦게 접수된 것을 쓰므로 다음 해 10-K 의 전기 비교값이 있으면 그것이다).

    **재무기준일이 회계연도 말이면 결산일 평가 꼴**(2026-11-05 U-01): 반기 · 잔여 열이 없고 실적 열이 모두 연간이다:
    잔액 [FY−2 · FY−1 · 기준일] · 흐름 [FY−2 · FY−1 · FY 연간]. 옛 판은 이때도 [FY−1 · FY · 기준일] 로 세워 셋째 흐름 기간이
    (FY 말 다음 날 ~ FY 말) 빈 기간이 되고 잔액 열이 겹쳤다(FY 가 두 번 · FY−2 빠짐). 회계연도 말은 ±10일로 본다 —
    52/53주 회계연도의 끝날(예: 9월 결산의 9-26 · 12월 결산의 다음 해 1-2)도 결산일이다.
    재무기준일이 회계연도 가운데(분기 말)면 종전 그대로다."""
    d = datetime.date.fromisoformat(기준일)
    끝해 = d.year if (d.month, d.day) >= (결산월, 28) else d.year - 1
    말일 = {1: 31, 3: 31, 5: 31, 7: 31, 8: 31, 10: 31, 12: 31,
           4: 30, 6: 30, 9: 30, 11: 30, 2: 28}[결산월]
    FY = lambda y: "%04d-%02d-%02d" % (y, 결산월, 말일)
    시 = lambda y: (datetime.date(y, 결산월, 말일) + datetime.timedelta(days=1)).isoformat()
    결 = _결산일평가(기준일, 결산월)
    if 결 is not None:
        k = max(2, int(해수)) if 해수 else 3                       # FY 열 수(마지막이 기준일)
        해들 = list(range(결 - k + 1, 결))
        return ([FY(y) for y in 해들] + [기준일],
                [(시(y - 1), FY(y)) for y in 해들] + [(시(결 - 1), 기준일)])
    k = max(2, int(해수)) if 해수 else 2                           # FY 열 수(그 뒤에 누계 열 하나)
    해들 = list(range(끝해 - k + 1, 끝해 + 1))
    잔액 = [FY(y) for y in 해들] + [기준일]
    흐름 = [(시(y - 1), FY(y)) for y in 해들] + [(시(끝해), 기준일)]
    return 잔액, 흐름


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--기준일", "--재무기준일", dest="기준일", default=None,
                    help="재무기준일 F YYYY-MM-DD(예: 2026-06-30) — 잔액 열 · 흐름 기간이 서는 날(평가기준일 전에 제출된 마지막 정기 보고의 "
                         "기간 끝 · 옛 이름 --기준일 은 지금 뜻 그대로)")
    ap.add_argument("--평가기준일", default=None, help="평가기준일 T YYYY-MM-DD — 산출 머리에만 적는다(조립 값은 바꾸지 않는다)")
    ap.add_argument("--가정", default=None, help="가정 파일 — 날짜 인자를 비우면 기준일.py 로 F · T 를 푼다(F 가 없으면 F = T)")
    ap.add_argument("--결산월", type=int, default=0,
                    help="비우면 companyfacts 에서 감지한다")
    ap.add_argument("--반기", action="store_true",
                    help="셋째 열이 기준일까지의 누계 기간이면(기본 동작)")
    ap.add_argument("--해수", type=int, default=None,
                    help="실적 회계연도 열의 수(가정 기간.실적연도수 · 2~5). 비우면 --가정 의 기간.실적연도수, 그것도 없으면 종전 꼴"
                         "(분기 말 FY 둘 + 누계 · 회계연도 말 FY 셋). 셋째 해부터의 재무상태는 그 전 해 10-K 값(companyfacts)이다")
    ap.add_argument("--입력", default=os.path.join(RAW, "companyfacts.json"))
    ap.add_argument("--출력", default=os.path.join(RAW, "원천_조립.json"),
                    help="산출 경로(기본: _raw/원천_조립.json)")
    a = ap.parse_args()
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 기준일인자 as _기인                                  # noqa: PLC0415 — 날짜 둘(2026-10-25)
    a.기준일 = _기인.풀기(a.기준일, a.가정, _기인.재무, 인자="--기준일")
    a.평가기준일 = _기인.풀기(a.평가기준일, a.가정, _기인.평가, 인자="--평가기준일")
    if not a.기준일:
        ap.error("--기준일(재무기준일) 또는 --가정 이 있어야 합니다")

    if not os.path.exists(a.입력):
        sys.exit("companyfacts.json 이 없습니다: %s — sec_fetch.py 를 먼저 도십시오"
                 % a.입력)
    cf = json.load(io.open(a.입력, encoding="utf-8"))
    # **결산월을 고정하지 않는다.** Apple 은 9월, Microsoft 는 6월 결산이다.
    # `sec_앵커.py` 와 **같은 판정 함수**를 쓴다 — 두 도구가 갈리면 안 된다.
    결산월 = a.결산월
    if not 결산월:
        try:
            import sec_앵커
            결산월 = sec_앵커.결산월_감지(cf.get("facts") or {})
            print("결산월 감지: %d월" % 결산월)
        except Exception:                                    # noqa: BLE001
            결산월 = 12
            print("결산월을 못 감지해 12월로 둡니다 — `--결산월` 로 지정할 수 있습니다")
    # 52/53주(1.1.9) — 결산월이 재무기준일과 어긋나면(가까운 월말이 그 결산월의 회계연도 말도 분기 말도 아님) 흐름 열이 통째로 빈다.
    # 기간 축과 같은 판정(`기간축.결산월어긋남`)으로 멈추고 바른 결산월을 알린다
    어긋 = _기간축().결산월어긋남(a.기준일, 결산월)
    if 어긋:
        sys.exit("결산월 오류 — %s" % 어긋)
    해수 = a.해수
    if not 해수 and a.가정 and os.path.exists(a.가정):
        try:
            해수 = int(((json.load(io.open(a.가정, encoding="utf-8")).get("기간") or {}).get("실적연도수")) or 0) or None
        except Exception:                                    # noqa: BLE001: 못 읽으면 종전 꼴
            해수 = None
    잔액일, 흐름기간 = _직전(a.기준일, 결산월, True, 해수)
    결산일 = _결산일평가(a.기준일, 결산월) is not None
    if 결산일:
        print("재무기준일 %s 이 회계연도 말입니다: 결산일 평가 꼴(실적 %d열 연간 · 반기 · 잔여 열 없음)" % (a.기준일, len(잔액일)))
    out = 조립(cf, 잔액일, 흐름기간, os.path.join(os.path.dirname(os.path.abspath(a.입력)), "xbrl"))
    out["결산일평가"] = 결산일
    # 52/53주 회계연도: 실제 기간 끝과 앞으로의 53주 해를 알린다(값 · 기간 축은 그대로). 근접 주의 한 줄을 이 글로 바꾼다
    try:
        오 = 오십삼주(cf, 결산월, 잔액일)
    except Exception:                                        # noqa: BLE001: 알림일 뿐 조립을 막지 않는다
        오 = None
    if 오:
        out["오십삼주"] = 오
        다름 = ["%s열 %s" % ("DEFGHIJKLMNOP"[i], 실) for i, (잔, 실) in enumerate(zip(잔액일, 오["실적끝"])) if 실 and 실 != 잔]
        글53 = " / ".join("%s 규칙이면 %s" % ({"가까움": "결산월 말일에 가장 가까운 %s요일" % 오["요일"], "마지막": "결산월 마지막 %s요일" % 오["요일"]}[r],
                                            " · ".join("%s(%s 끝, 53주)" % (x["회계연도"], x["끝"]) for x in 오["53주"][r]) or "53주 해 없음")
                         for r in 오["규칙"]) or "이력이 두 규칙 어느 쪽에도 맞지 않음"
        out["주의"] = [x for x in out["주의"] if not x.startswith("**날짜를 근접")]
        끝들 = sorted({x for x in 오["실적끝"] if x})               # 실적 열에 닿는 이력만 가정에 적는다(기간 축이 읽는 날)
        가정곳 = _가정곳(a.가정, a.출력)
        적음 = bool(가정곳) and bool(끝들) and 회계연도말적기(가정곳, 끝들, a.기준일)
        있음 = False
        if 가정곳:
            try:
                있음 = ((json.load(io.open(가정곳, encoding="utf-8")).get("기간") or {}).get("회계연도말") == 끝들) and bool(끝들)
            except (OSError, ValueError):
                있음 = False
        out["오십삼주"]["가정적음"] = os.path.basename(가정곳) if 있음 else None
        # 글이 「앞 실적 열은 월말」 이라 했으나 워크북은 실제 날을 보였다. 열 이름 · 잔액일(월말)과 워크북 12번 22(실제 끝)를 나눠 적는다
        out["주의"].append("**52/53주 회계연도입니다**(회계연도 말이 %s요일 · 10-K 이력 %d해). 열 이름 · 잔액일 · 개월은 월말로 섭니다%s. %s "
                         "예측 해는 12개월로 셉니다. 앞으로 %d해: %s. 53주 해의 매출 · 비용은 한 주가 더 들어 "
                         "증가율이 약 1.9%% 튑니다. 10-K 회계연도 정의로 규칙을 확인하고, 그 해 가정에 반영할지 사람이 정합니다(값은 고치지 않았습니다)"
                         % (오["요일"], len(오["이력"]), ("(실제 끝: %s)" % " · ".join(다름)) if 다름 else "",
                            ("워크북 12번 22 기간 종료일은 앞 실적 열에 이 실제 끝을, 기준일 열에 실제 재무기준일을 보입니다(가정 %s 의 기간.회계연도말%s)."
                             % (os.path.basename(가정곳), " 에 이력을 적었습니다" if 적음 else ""))
                            if 있음 else
                            ("워크북 12번 22 기간 종료일은 가정 기간.회계연도말 이 비어 앞 실적 열을 월말로 보입니다. 실제 끝을 보이려면 그 칸에 10-K 이력 「%s」 를 적거나 "
                             "--가정 을 주어 다시 도십시오. 기준일 열은 실제 재무기준일을 보입니다." % " · ".join(끝들)),
                            int(_문턱("오십삼주살필해수")[0]), 글53))
    # 회계연도 이름(LOW): 키트 열 이름은 회계연도가 끝나는 해(FY2027)인데 회사는 시작 해로 부를 수 있다(Lowe's 「Fiscal 2026」).
    #   10-K 의 문서 회계연도(companyfacts fy)와 회계연도 말(가까운 월말)의 해가 최근 10-K 셋에서 같은 폭으로 어긋나면 주의 한 줄(값 · 열은 그대로)
    try:
        _건 = {}
        for ns in ("us-gaap", "ifrs-full"):
            for arr in (((cf.get("facts") or {}).get(ns) or {}).get("Assets") or {}).get("units", {}).values():
                for x in arr:
                    if (x.get("form") or "").startswith(("10-K", "20-F", "40-F")) and x.get("end") and "start" not in x and x.get("fy") and x.get("accn"):
                        _건.setdefault(x["accn"], []).append(x)
        _쌍 = []
        for xs in _건.values():
            끝 = max(x["end"] for x in xs)
            m = _기간축().가까운월말(끝)
            _쌍.append((끝, int(xs[0]["fy"]), (m[0] if m else datetime.date.fromisoformat(끝)).year))
        _쌍 = sorted(_쌍)[-3:]
        _차 = {k - f for _e, f, k in _쌍}
        if len(_쌍) >= 2 and len(_차) == 1 and 0 not in _차:
            e, f, k = _쌍[-1]
            out["주의"].append("**회사가 부르는 회계연도 이름과 키트 열 이름이 %+d해 다릅니다.** 10-K 의 문서 회계연도는 %d 인데 그 회계연도 말(%s)의 해로 세우는 키트 열은 "
                             "FY%d 입니다. 공시 · 콜의 「Fiscal %d」 는 키트 FY%d 열입니다(열 이름과 값은 그대로)" % (k - f, f, e, k, f, k))
            out["회계연도이름차"] = k - f
    except Exception:                                        # noqa: BLE001: 알림일 뿐
        pass
    # **기준일이 회사의 분기 종료일인가 — 태그 경보보다 먼저 본다** (2026-10-16).
    # 1월 결산 회사(NVDA · CRM)를 6/30 으로 돌리면 셋째 열이 통째로 비고 「태그 끊김」이 일곱 줄 뜬다 — 태그가 아니라
    # 기준일이 회사의 분기말과 어긋난 것이다. 그러면 없는 태그를 찾느라 상한을 쓰거나 다른 기간 값으로 손으로 메운다.
    어긋 = 분기말어긋남(cf, a.기준일)
    if 어긋:
        끊김 = [s for s in out["주의"] if "태그 끊김 의심" in s]
        out["주의"] = [s for s in out["주의"] if "태그 끊김 의심" not in s]
        out["주의"].insert(0, 어긋 + (" (이 어긋남 때문에 「최신 열만 비었습니다(태그 끊김 의심)」 %d줄을 내리지 않았습니다 — "
                                    "기준일을 고친 뒤 다시 도십시오)" % len(끊김) if 끊김 else ""))
        out["기준일_분기말어긋남"] = True
        print("  ⚠ " + 어긋)

    out["재무기준일"] = a.기준일                                    # 날짜 둘(2026-10-25) — 잔액일 끝 = F
    if a.평가기준일:
        out["평가기준일"] = a.평가기준일
    dst = a.출력
    io.open(dst, "w", encoding="utf-8").write(
        json.dumps(out, ensure_ascii=False, indent=1))

    print("잔액 기준일 %s" % " · ".join(잔액일))
    print("흐름 기간   %s" % " · ".join("%s~%s" % p for p in 흐름기간))
    print()
    for 행 in sorted((int(k) for k in out["원천"]), key=int):
        셋 = out["원천"][str(행)]
        print(("%3d %-22s " + " ".join(["%16s"] * len(셋)) + "  %s")
              % (행, 행이름.get(행, ""),
                 *["{:,.0f}".format(v) if v is not None else "—" for v in 셋],
                 " · ".join(out["태그"][str(행)]) or "**못 찾음**"))
    if out["주의"]:
        print()
        for s in out["주의"]:
            print("  ※ %s" % s)
    if out.get("물음"):
        print()
        for q in out["물음"]:
            print("  ? 물음 %s %s: %s" % ("" if q.get("번호") is None else "13번 %s" % q["번호"], q.get("이름") or q.get("종류") or "", q.get("물음") or ""))
    if out["빈필수"]:
        print()
        print("  ★ **꼭 있어야 하는데 빈 행** — %s"
              % " · ".join("%d %s" % (r, 행이름.get(r, "?")) for r in out["빈필수"]))
        print("     태그를 가정하지 말고 `tags_us_gaap.txt` 를 훑어 실제 이름을 "
              "찾으십시오. **비슷한 값으로 메우지 않습니다.**")
    print()
    print("저장: %s" % dst)


if __name__ == "__main__":
    import en_screen; en_screen.on()  # English edition: English screen text (scripts/en_messages.py)
    main()
