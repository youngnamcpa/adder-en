# -*- coding: utf-8 -*-
"""Tests for export_en_workbook.py: formula constants move with the cells they compare, links follow the sheet
names, and the self-check reports what is left.  Run: python -X utf8 scripts/test_export_en_workbook.py"""
from __future__ import annotations

import os
import re
import shutil
import sys
import json
import tempfile
import unittest

import openpyxl
from openpyxl.packaging.custom import StringProperty

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import export_en_workbook as E  # noqa: E402


def _workbook(path):
    wb = openpyxl.Workbook()
    s13 = wb.active
    s13.title = "13. 원천_재무제표"
    s13["J10"] = "현금성"
    s13["J11"] = "운전자본"
    s13["J12"] = "영업자산(사용권)"
    s13["G10"] = "계정 없음"
    s12 = wb.create_sheet("12. 가정_시나리오")
    s12["B89"] = "매출액"
    s15 = wb.create_sheet("15. 검증")
    s15["A1"] = ("=SUMPRODUCT(--(LEFT('13. 원천_재무제표'!$J10:$J12,{3,4,4})={\"현금성\",\"운전자본\",\"영업자산\"}))")
    s15["A2"] = "=IF(LEFT('13. 원천_재무제표'!$J11,4)<>\"운전자본\",1,0)"
    s15["A3"] = "=ISERROR(SEARCH(\"계정 없음\",'13. 원천_재무제표'!$G10))*1"
    s15["A4"] = "평가기준일"
    s15["A4"].hyperlink = "#'12. 가정_시나리오'!B89"
    s1 = wb.create_sheet("1. 주당가치")
    s1["C78"] = "배"
    s1["D78"] = 1.8
    s1["G78"] = '=IF(ISNUMBER($D78),"낙관 주당가치가 비관의 "&TEXT($D78,"0.00")&"배","")'
    wb.custom_doc_props.append(StringProperty(name="DCF_부은_워크북", value="예"))
    wb.save(path)


class _Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="adder_en_test_")
        self.src = os.path.join(self.tmp, "ko.xlsx")
        self.dst = os.path.join(self.tmp, "en.xlsx")
        _workbook(self.src)
        self.info = E.convert_workbook(self.src, self.dst, recalc=False, check=True)
        self.wb = openpyxl.load_workbook(self.dst)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


class ExportTests(_Fixture):
    def test_left_array_lengths_follow_translation(self):
        f = self.wb["15. Checks"]["A1"].value
        self.assertIn('{9,15,15})={"Cash-like","Working capital","Operating asset"}', f)
        self.assertIn("'13. Source_financials'!", f)

    def test_left_scalar_and_prefix_cell(self):
        self.assertIn('LEFT(\'13. Source_financials\'!$J11,15)<>"Working capital"', self.wb["15. Checks"]["A2"].value)
        self.assertTrue(self.wb["13. Source_financials"]["J12"].value.startswith("Operating asset"))

    def test_search_constant_and_cell_agree(self):
        f = self.wb["15. Checks"]["A3"].value
        needle = E.load_bundle()["search_literals"]["계정 없음"]
        self.assertIn('SEARCH("%s"' % needle, f)
        self.assertIn(needle.lower(), self.wb["13. Source_financials"]["G10"].value.lower())

    def test_hyperlink_and_custom_property(self):
        hl = self.wb["15. Checks"]["A4"].hyperlink
        self.assertIn("'12. Assumptions_scenarios'!B89", (hl.target or "") + (hl.location or ""))
        names = [p.name for p in self.wb.custom_doc_props.props]
        self.assertIn("DCF_filled_workbook", names)

    def test_self_check_reports(self):
        res = self.info["self_check"]
        self.assertEqual(res["broken_links"], [])
        self.assertEqual(res["korean_other"], [])
        self.assertEqual(res["korean_cells"], [], res["korean_cells"])

    def test_self_check_catches_a_broken_link_and_korean(self):
        wb = openpyxl.load_workbook(self.dst)
        ws = wb["15. Checks"]
        ws["B1"] = "남은 글"
        ws["B2"] = "=SUM('12. 가정_시나리오'!B1:B2)"
        bad = os.path.join(self.tmp, "bad.xlsx")
        wb.save(bad)
        res = E.self_check(self.src, bad, E.AuthorText(None, None), recalc_check=False)
        self.assertFalse(res["ok"])
        self.assertTrue(any("B1" in x for x in res["korean_cells"]))
        self.assertTrue(any("missing sheet" in x for x in res["broken_links"]))


class UnitAndCheckTests(_Fixture):
    def test_unit_cell_keeps_its_table_entry(self):
        ws = self.wb["1. Value_per_share"]
        self.assertEqual(ws["C78"].value, "x")
        self.assertIn('"Bull value per share is "&TEXT($D78,"0.00")&"x the bear value"', ws["G78"].value)
        self.assertEqual(self.info["self_check"]["mistranslated"], [])

    def test_self_check_catches_a_cell_that_differs_from_the_table(self):
        wb = openpyxl.load_workbook(self.dst)
        wb["1. Value_per_share"]["C78"] = "x the bear value"
        bad = os.path.join(self.tmp, "bad_unit.xlsx")
        wb.save(bad)
        res = E.self_check(self.src, bad, E.AuthorText(None, None), recalc_check=False, B=E.load_bundle())
        self.assertFalse(res["ok"])
        self.assertTrue(any("C78" in x and "'x'" in x for x in res["mistranslated"]), res["mistranslated"])

    def test_formula_fragments_do_not_shadow_whole_cell_entries(self):
        B = E.load_bundle()
        for src in ("fx_literals", "wildcards"):
            for k, v in B[src].items():
                for m in ("values", "units", "cells"):
                    if k in B[m]:
                        self.assertEqual(B[m][k], v, f"{src} {k!r} = {v!r} but {m} says {B[m][k]!r}")


class ToolTextTests(unittest.TestCase):
    """Korean the kit's tools write (공시채움, 결합 민감도, 거친 바퀴, 동인진단) has English."""
    CASES = [
        "[공시] 배당 지급 현금: SEC 0000815556-26-000049 · 사이자본거래.py · 공시채움.py",
        "도구 채움 · 원문 표 1건",
        "도구 채움 · 원문 표 2건 · 확인 필요 — 확인완료(원문 표) · 확인 필요 — 보상 지급 처분",
        "[공시] 10-K 0000320187-26-000088(FY2024A · FY2025A) / 10-Q 0000320187-26-000193(1Q27A) XBRL 부문 차원 사실 "
        "us-gaap:Revenues · 부문 = nke:ConverseSegmentMember(Converse Segment): 공시채움.py",
        "도구 채움 · 감사(연차 보고서) · 미감사 중간(분기 보고서) · 부문 합 검산 FY2024A 맞음(조정 포함) · 1Q27A 어긋남",
        "비관 0.17% ~ 낙관 6.17%(A-30 외 1줄)",
        "판단 칸(운전자본.기타 · 근거 추정) · 지금(예측 열 평균) -1.00% 대비 -9.25%p ~ -3.65%p(범위가 지금 값을 감싸지 않음)",
        "예측기간 매출 증가율(뒤의 시나리오 손잡이(Net sales 판매량 증가율)가 이 손잡이가 민 줄 30 을 보간 값으로 덮어쓴다"
        "(분포를 움직이지 않는다). 결합에서 뺐다, 홀로 33.7%) / A-156 감가상각률(순위 밖, 기저 오류: 범위의 기저 「다른자」가 "
        "엔진이 이 칸을 읽는 자(엔진자)가 아니다(사용권 신규가 유형 상각의 78%(FY2025A). 엔진 156 의 밑은 기초 유형 + , 홀로 2.6%)",
        "이월결손금 법인세효과(세액 행, 결손금처리 = 결손금금액일 때) (판단 칸 법인세)(손잡이 없음. 거친 바퀴가 이 줄을 미는 "
        "손잡이를 세우지 못했다, 홀로 0.4%)",
        "가정 원천 (579 - 78) ÷ (기초(17 + 19) + 80 ÷ 2). FY2024A 11.8% · FY2025A 11.6%, 156 은 관측 상각률을 넣는다"
        "(1 ÷ 내용연수가 아니다). 사용권자산이 큰 회사는 유형 몫 자(사용권 제외)로 재면 상각이 절반 아래로 잡힌다",
    ]

    def test_tool_text_has_no_korean_left(self):
        B = E.load_bundle()
        E._CURRENT_B = B
        for s in self.CASES:
            en = E.translate_text(s, B)
            self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)


class CloseAndGateTests(unittest.TestCase):
    """워크북마감 keeps the self-check verdict; 납품관문 blocks on it."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "스크립트"))
        import 워크북마감 as M  # noqa: PLC0415
        import 납품관문 as G  # noqa: PLC0415
        cls.M, cls.G = M, G

    def _res(self, **kw):
        res = {"korean_cells": [], "mistranslated": [], "korean_other": [], "broken_links": [], "notes": [],
               "recalc": {"status": "same"}, "ok": True}
        res.update(kw)
        return res

    def test_pass_fail_and_unchecked(self):
        self.assertEqual(self.M.영문점검기록(self._res())["판정"], "통과")
        bad = self.M.영문점검기록(self._res(ok=False, mistranslated=["'1. Value_per_share'!C78: ..."]))
        self.assertEqual(bad["판정"], "미통과")
        self.assertTrue(bad["보기"])
        skipped = self.M.영문점검기록(self._res(ok=False, recalc={"status": "skipped", "reason": "no engine"}))
        self.assertEqual(skipped["판정"], "확인 못 함")
        self.assertEqual(self.M.영문점검기록(None)["판정"], "확인 못 함")

    def test_gate(self):
        g = self.G.영문점검확인
        rec = lambda res: {"영문점검": self.M.영문점검기록(res)}  # noqa: E731
        self.assertEqual(g(rec(self._res()))[0], [])
        self.assertTrue(g(rec(self._res(ok=False, korean_cells=["x"])))[0])
        blocked, warn, _ = g(rec(self._res(ok=False, recalc={"status": "skipped", "reason": "no engine"})))
        self.assertEqual(blocked, [])
        self.assertTrue(warn)
        self.assertTrue(g({"판정": "마감"})[0])                   # an old close record without the check
        self.assertEqual(g({"영문점검": {"판정": "해당 없음", "까닭": "built in English"}})[0], [])


class AcquisitionClauseTests(unittest.TestCase):
    """Acquisition-year clauses (동인진단 · 거친바퀴) are translated part by part; unknown parts stay Korean."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def _clean(self, en):
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)

    def test_sheet14_judgment_cell_with_years_before_an_acquisition(self):
        en = E.translate_text("판단 칸(운전자본.기타 · 근거 추정) · 편입 전 해 포함(FY2008A · FY2014A)", self.B)
        self.assertEqual(en, "Judgment cell (working capital (other); evidence estimated); "
                             "range includes years before an acquisition (FY2008A, FY2014A)")

    def test_sheet17_range_source_with_acquisition_years_left_out(self):
        s = ("실적 매출채권회전일수 국면별 · 전체(FY2008A~FY2025A · 9해) · 편입 해 뺌: FY2009A 사업결합(현금 취득 1,583, "
             "전년 매출의 5% 이상. 판단값 `거친범위.비현금편입문턱`) · FY2018A 사업결합(현금 취득 6,314 · 유형자산 사업결합 편입 120"
             "(토지 · 건설중 뺀 종류 합. 변동표 합계 130), 전년 매출의 5% 이상. 판단값 `거친범위.비현금편입문턱`), 사이클 회사, "
             "시나리오마다 국면 범위에서 고른다(비관 · 골 경로 = 저점 국면)")
        en = E.translate_text(s, self.B)
        self._clean(en)
        self.assertIn("acquisition years left out: FY2009A business combination (cash paid for acquisitions 1,583;", en)
        self.assertIn("PP&E added through business combinations 120", en)
        self.assertIn("roll-forward total 130", en)
        self.assertTrue(en.startswith("Reported receivables days by cycle regime"), en)

    def test_not_left_out_variant(self):
        en = E.translate_text("실적 매입채무회전일수 몇 개년(FY2023A~FY2025A · 3해) · 편입 해 못 뺌(남는 해 1): FY2024A 사업결합"
                              "(현금 취득 50, 전년 매출의 5% 이상. 판단값 `거친범위.비현금편입문턱`), 사이클이 아니다", self.B)
        self._clean(en)
        self.assertIn("acquisition years not left out (1 years would remain)", en)

    def test_unknown_part_is_not_made_up(self):
        en = E.translate_text("판단 칸(운전자본.기타 · 근거 추정) · 편입 해 뺌: FY2009A 사업결합(무엇인가 새 글 12)", self.B)
        self.assertTrue(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)

    def test_setting_key_in_backticks_is_a_kit_name(self):
        self.assertEqual(E.IDENT_RE.sub("", "threshold `거친범위.비현금편입문턱`"), "threshold ")


class ClosePriceTextTests(unittest.TestCase):
    """회차실행.py 종가채우기 evidence for line 99, with and without a price file."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def test_matched_to_a_price_file(self):
        en = E.translate_text("[관측] 평가기준일 종가 36.07(레터_주가.csv 2026-12-03 종가와 같음) · 회차실행.py --종가", self.B)
        self.assertEqual(en, "[Observed] Closing price for the valuation date 36.07 (same as the 2026-12-03 close in "
                             "레터_주가.csv); 회차실행.py --종가")
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)))

    def test_without_a_price_file_the_date_is_not_asserted(self):
        en = E.translate_text("[관측] 평가기준일 종가 350(시세 파일 대조 없음(조회처 · 조회일을 근거 첫 칸에 더한다)) · 회차실행.py --종가",
                              self.B)
        self.assertIn("not matched to a price file", en)
        self.assertIn("trading date is not checked", en)
        self.assertNotIn("Closing price on the valuation date", en)


class BetweenDatesEvidenceTests(unittest.TestCase):
    """Sheet 13 evidence the US kit fixes write: open capital transaction lines (공시채움 ⑦ with 사이자본거래.py),
    what a 0 rests on, the unconfirmed closing-price date and the US share counts (공시채움 ⑤-1)."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 사이자본거래 as S  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.S, cls.F = S, F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def open_cell(self, line, reasons):
        return "확인 불가: 빈칸(엔진은 0 으로 읽는다). 닫는 길: %s. 까닭: %s" % (self.S.닫는길(line, "C"), reasons.strip()[:300])

    def test_unresolved_first_cell(self):
        en = self.tr("[미해결] %s: (F, T] 사건 확인 불가로 비움 · 사이자본거래.py · %s" % ("배당 지급 현금", self.F.도구표지))
        self.assertTrue(en.startswith("[Unresolved] Dividends paid in cash: (F, T] events unverifiable, left blank"))

    def test_open_line_names_the_english_closing_marks(self):
        why = ("확인 불가: XBRL 에 정기 배당 이력(분기 5 번, 끝 2026-08-31)이 있는데 (F, T] 배당 선언을 8-K · 정기보고서에서 찾지 못했다"
               "(보도자료로만 낼 수 있다). 사람이 회사 발표로 선언일 · 기준일 · 지급일 · 총액을 적는다. 추정(참고, 값으로 넣지 않음): "
               "직전 분기 주당 0.41 USD(CommonStockDividendsPerShareDeclared · 2026-08-31 분기)")
        en = self.tr(self.open_cell("133", why))
        self.assertIn('"Human confirmed: <source>"', en)
        self.assertIn('"Confirmed none: <source>"', en)
        self.assertIn("sheet 13 line 133", en)
        self.assertIn("latest quarter 0.41 USD per share", en)

    def test_reason_cut_at_300_characters_ends_with_dots(self):
        why = ("확인 불가: 자기주식 매입이 (F, T] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 못했다. 근거: "
               "XBRL PaymentsForRepurchaseOfCommonStock 분기 매입 5번(끝 2026-08-29, 직전 분기 2,200,000,000 USD) · "
               "표지 주식수가 재무기준일 발행주식수보다 적다(389,200,000, 2026-09-18 대 391,000,000, 2026-08-29). "
               "사람이 회사 발표 · 다음 10-Q Part II Item 2 월별 매입 표로 132 · 135 를 적는다(직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)")
        self.assertGreater(len(why), 300)
        en = self.tr(self.open_cell("132", why))
        self.assertTrue(en.endswith("..."))
        self.assertIn("389,200,000 at 2026-09-18 vs 391,000,000 at 2026-08-29", en)

    def test_several_reasons_with_accession_numbers(self):
        why = ("0001234567-26-000001 확인 불가: 배당 꼴 글이 (F, T] 를 가리키는데 금액 · 주식수를 세우지 못했다(후속사건 주석): "
               "「On October 1, 2026, the Board declared a dividend.」 /  확인 불가: 8-K 원문을 읽지 못했다(글 없음)")
        en = self.tr(self.open_cell("133", why))
        self.assertIn("0001234567-26-000001 Unverifiable: dividend-type text points to (F, T]", en)
        self.assertIn("could not be read (no text)", en)

    def test_unknown_reason_is_not_made_up(self):
        ko = self.F.대시빼기(self.open_cell("131", "확인 불가 \u2014 유상증자 납입(2026-10-01)의 결과 공시가 평가기준일까지 없다(사람이 원문으로)"))
        self.assertTrue(E.KO_RE.search(E.translate_text(ko, self.B)))

    def test_zero_rests_on_a_search_or_on_no_search(self):
        self.assertEqual(self.tr("도구 채움 · 확인한 사건 없음: (F, T] 공시 목록에 해당 사건 없음"),
                         "Auto-populated; no event found: no matching event in the (F, T] filings")
        with open(os.path.join(E.KIT_SCRIPTS, "사이자본거래.py"), encoding="utf-8") as f:
            src = f.read()
        for why in E.NOT_SEARCHED_EN:
            self.assertIn(why, src)                      # the kit still writes this sentence
            self.assertTrue(self.tr("도구 채움 · 찾지 않음: " + why).startswith("Auto-populated; not searched: "))
        en = self.tr("[공시] 자기주식 취득 현금 \u2014 (F, T] 2026-08-29 ~ 2026-11-18 금액 찾지 않음 · 사이자본거래.py · 공시채움.py")
        self.assertIn("2026-08-29 to 2026-11-18, amounts not searched", en)

    def test_unconfirmed_close_date_cell(self):
        en = self.tr("2026-11-18(시세 파일 대조 없음, 평가기준일을 적음. 거래일 미확인)")
        self.assertTrue(en.startswith("2026-11-18 (valuation date entered"))
        self.assertIn("trading day is unconfirmed", en)

    def test_us_share_counts(self):
        en = self.tr("[기본값] 발행주식총수: A2 원천_조립(sec_원천) 가중평균 기본 주식수(기간 2025-12-01~2026-08-29 · 기말 주식수가 아님) "
                     "/ C 1,234,000(10-Q 2026-08-29) / 공시채움.py")
        self.assertTrue(en.startswith("[Default] Total shares issued: A2 source table"))
        en = self.tr("기본값 · 사람 확인 대기 · 단위 주(환산배율로 나누지 않음). 빈칸만 채웠다. 다르면 사람이 13번 95 에 바로 적는다"
                     "(공시채움은 적힌 값을 덮지 않는다). 가중평균 주식수는 기말 주식수가 아니다. 10-Q · 10-K 표지 주식수로 고친다")
        self.assertIn("sheet 13 line 95", en)
        self.assertIn("not period-end shares", en)

    def test_english_closing_marks_close_the_line(self):
        def 가정(mark):
            return {"원천": {"133": {"C": 0.0}}, "원천근거": {"133": ["x", "2026-11-18", mark, None]}}
        for mark in ("사람 확인: 회사 발표 2026-11-20", "없음 확인: 10-Q", "Human confirmed: press release 2026-11-20",
                     "Confirmed none: 10-Q filed 2026-12-01", "human confirmed: 8-K 2026-11-20"):
            self.assertTrue(self.S.사람닫음(가정(mark), "133", "C"), mark)
        for mark in ("확인 불가: 빈칸. 닫는 길: 「사람 확인: 출처」", "Unverifiable: Human confirmed", ""):
            self.assertFalse(self.S.사람닫음(가정(mark), "133", "C"), mark)
        self.assertFalse(self.S.사람닫음({"원천": {"133": {}}, "원천근거": {"133": ["x", "", "Human confirmed: x", None]}}, "133", "C"))


class KeptListTests(_Fixture):
    """Korean the check allows is listed by cell address, in the result and in `notes` (the close record keeps notes)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="adder_en_test_")
        self.src = os.path.join(self.tmp, "ko.xlsx")
        self.dst = os.path.join(self.tmp, "en.xlsx")
        _workbook(self.src)
        wb = openpyxl.load_workbook(self.src)
        wb["13. 원천_재무제표"]["H117"] = "[공시] 배당 지급 현금: SEC 0000815556-26-000049 · 사이자본거래.py · 공시채움.py"
        wb.save(self.src)
        self.info = E.convert_workbook(self.src, self.dst, recalc=False, check=True)

    def test_kit_names_only_cell_is_listed(self):
        res = self.info["self_check"]
        self.assertIn("'13. Source_financials'!H117", res["kept_kit_names"])
        self.assertEqual(res["korean_cells"], [])
        note = [n for n in res["notes"] if n.startswith(E.KEPT_NOTE_HEAD) and "kit file names" in n]
        self.assertTrue(note and "'13. Source_financials'!H117" in note[0], res["notes"])

    def test_format_check_does_not_repeat_the_kept_notes(self):
        text = "\n".join(E.format_check(self.info["self_check"]))
        self.assertNotIn("Note: " + E.KEPT_NOTE_HEAD, text)
        self.assertIn("kit file names, command flags and setting keys only", text)

    def test_kept_notes_cover_every_kind(self):
        notes = E.kept_notes(["'a'!A1"], ["'b'!B2"], [], ["'c'!C3", "'c'!C4"])
        self.assertEqual(len(notes), 3)
        self.assertTrue(notes[2].endswith("2 cells: 'c'!C3, 'c'!C4"), notes)


class SummaryFixupTests(unittest.TestCase):
    def _wb(self, d7, d9):
        wb = openpyxl.Workbook()
        s0 = wb.active
        s0.title = "0. 요약"
        s0["D7"], s0["D9"] = d7, d9
        s12 = wb.create_sheet("12. 가정_시나리오")
        s12["A39"], s12["B39"] = "A-030", "Total revenue volume growth"
        s12["A121"], s12["B121"] = "A-112", "Operating expenses (excl. D&A) (to revenue)"
        s12["A50"], s12["B50"] = "A-040", "매출 구분 2"
        return wb

    def test_line_numbers_take_the_row_label(self):
        wb = self._wb("x", "Moving only the assumption on line A-30 and the assumption on line A-112 to the bear values. "
                           "Moving the assumptions on lines A-30 and A-112 together.")
        E.summary_fixups(wb, False)
        d9 = wb["0. 요약"]["D9"].value
        self.assertNotIn("line A-", d9)
        self.assertIn("Moving only Total revenue volume growth and Operating expenses (excl. D&A) (to revenue) to", d9)
        self.assertIn("Moving Total revenue volume growth and Operating expenses (excl. D&A) (to revenue) together", d9)

    def test_line_without_an_english_label_stays(self):
        wb = self._wb("x", "Moving only the assumption on line A-40 to the bear value.")
        E.summary_fixups(wb, False)
        self.assertIn("the assumption on line A-40", wb["0. 요약"]["D9"].value)

    def test_unmatched_close_date_is_flagged(self):
        d7 = "The closing price on December 4, 2026, USD 350.00, is above the range."
        wb = self._wb(d7, "y")
        E.summary_fixups(wb, True)
        self.assertEqual(wb["0. 요약"]["D7"].value, "The closing price entered for the valuation date (December 4, 2026; "
                                                    "not matched to a price file), USD 350.00, is above the range.")
        wb = self._wb(d7, "y")
        E.summary_fixups(wb, False)
        self.assertEqual(wb["0. 요약"]["D7"].value, d7)

    def test_unmatched_close_is_detected_in_the_source(self):
        self.assertTrue(E.UNMATCHED_CLOSE_RE.match("[관측] 평가기준일 종가 350(시세 파일 대조 없음(조회처 · 조회일을 근거 첫 칸에 더한다))"))
        self.assertFalse(E.UNMATCHED_CLOSE_RE.match("[관측] 평가기준일 종가 36.07(레터_주가.csv 2026-12-03 종가와 같음)"))


class LetterTests(unittest.TestCase):
    """build_en_letter: section numbers without gaps, the reported anchor, the closing price label."""

    @classmethod
    def setUpClass(cls):
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def test_sections_have_no_gap(self):
        sec = self.L._Sections()
        self.assertEqual([sec.head("a"), sec.head("b")], ["## 1. a", "## 2. b"])

    def test_anchor_uses_the_year_to_date_column(self):
        P = {"자리": {"FY실적.끝": "FY2025A", "누계": "9M26A"}}
        self.assertEqual(self.L._anchor_text(P), "`9M26A` reported year-to-date anchor (last full fiscal year `FY2025A`)")
        self.assertEqual(self.L._anchor_text({"자리": {"FY실적.끝": "FY2025A", "누계": "FY2025A"}}), "`FY2025A` reported anchor")

    def test_close_label(self):
        P = {"자리": {"기준일": "9M26A"}}
        A = {"원천": {"99": {"9M26A": 350.0}},
             "원천근거": {"99": ["[관측] 평가기준일 종가 350(시세 파일 대조 없음(조회처 · 조회일을 근거 첫 칸에 더한다)) · 회차실행.py --종가"]}}
        px, label = self.L._close_price(A, P, "2026-12-04")
        self.assertEqual(px, 350.0)
        self.assertIn("not checked", label)
        A["원천근거"]["99"] = ["[관측] 평가기준일 종가 350(레터_주가.csv 2026-12-03 종가와 같음) · 회차실행.py --종가"]
        self.assertEqual(self.L._close_price(A, P, "2026-12-04")[1], "2026-12-03 close")
        self.assertEqual(self.L._close_price({}, P, "2026-12-04"), (None, "2026-12-04"))


class LetterStatusTests(unittest.TestCase):
    """build_en_letter: gate status, TEST ONLY, workbook path, scenario cell from the map, (F, T] bridge."""

    @classmethod
    def setUpClass(cls):
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "_raw"))
        os.makedirs(os.path.join(self.tmp, "짓기"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _put(self, rel, doc):
        import json  # noqa: PLC0415
        with open(os.path.join(self.tmp, rel), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False)

    def test_no_gate_record_is_stated(self):
        text = "\n".join(self.L._status_lines({"메타": {}}, self.tmp))
        self.assertIn("not run for this folder", text)
        self.assertIn("no ledger found", text)

    def test_failed_gate_open_items_test_only_and_defaults(self):
        A = {"메타": {"회사명": "X"}, "원천근거": {"10": ["[Judgment] TEST ONLY placeholder", "x", "y", "z"]}}
        self._put("_raw/납품관문.json", {"판정": "미통과", "조건수": 9, "미통과수": 2, "만든때": "2026-12-05T04:04:21",
                                       "가정": {"해시": self.L._assumptions_hash(A)},
                                       "조건": [{"id": "자체검사", "판정": "미통과"}, {"id": "넘긴몫", "판정": "미통과"},
                                              {"id": "모순", "판정": "통과"}]})
        self._put("_raw/넘긴몫.json", {"요약": {"미결": 54, "사유로닫힘": 0, "종류별미결": {"기본값 의심": 9, "확인 불가": 20}}})
        text = "\n".join(self.L._status_lines(A, self.tmp))
        self.assertIn("**NOT PASSED**: 2 of 9 conditions open, that is: self-check; open items, recorded", text)
        self.assertNotIn("자체검사", text)
        self.assertNotIn("another version", text)
        self.assertIn("54 open", text)
        self.assertIn("9 judgment values", text)
        self.assertIn("1 entries in the assumptions file are marked TEST ONLY", text)
        A["메타"]["회사명"] = "Y"
        self.assertIn("another version", "\n".join(self.L._status_lines(A, self.tmp)))

    def test_missing_workbook_is_not_named_as_present(self):
        wb, note = self.L._find_workbook("짓기/Nope_DCF.xlsx", self.tmp)
        self.assertIsNone(wb)
        self.assertIn("not found", note)
        self.assertEqual(self.L._find_workbook(None, self.tmp)[0], None)
        open(os.path.join(self.tmp, "짓기", "Co_DCF.xlsx"), "wb").close()
        self._put("짓기/워크북마감.json", {"워크북": {"마감본": "/elsewhere/짓기/Co_DCF.xlsx"}})
        self.assertTrue(self.L._find_workbook(None, self.tmp)[0].endswith("Co_DCF.xlsx"))
        self.assertTrue(self.L._find_workbook("Co_DCF.xlsx", self.tmp)[0].endswith(os.path.join("짓기", "Co_DCF.xlsx")))

    def test_scenario_cell_comes_from_the_coordinate_map(self):
        wb = os.path.join(self.tmp, "짓기", "Co_DCF.xlsx")
        self.assertIsNone(self.L._scenario_cell(wb, self.tmp))
        self._put("짓기/Co_DCF.xlsx.좌표지도.json", {"칸": {"12. 가정_시나리오!B12": "12. 가정_시나리오!B18"}})
        self.assertEqual(self.L._scenario_cell(wb, self.tmp), "D18")
        self._put("짓기/DCF_워크북_좌표지도.json", {"칸": {}, "행": {"S12R012": 17}})
        self.assertEqual(self.L._scenario_cell(None, self.tmp), "D17")

    def test_scaffold_scenario_cell_is_where_the_builder_writes(self):
        tool = os.path.join(os.path.dirname(HERE), "스크립트", "붓기.py")
        if not os.path.isfile(tool):
            self.skipTest("kit layout only")
        sheet, row, col = self.L.SCAFFOLD_SCENARIO
        with open(tool, encoding="utf-8") as f:
            self.assertIn('_쓰기(s12, "%s%d", S.get("적용시나리오"' % (col, row), f.read())

    def _assump(self, F, T, lines=None, ev=None):
        return {"메타": {"평가기준일": T, "재무기준일": F}, "원천": lines or {}, "원천근거": ev or {}}

    def test_bridge_same_dates(self):
        out = self.L._bridge_lines(self._assump("2026-12-04", "2026-12-04"), {}, self.tmp, "USD mn")
        self.assertIn("none to bridge", out[0])

    def test_bridge_amounts_status_and_missing_tool_output(self):
        A = self._assump("2026-08-30", "2026-12-04",
                         {"133": {"FY2026A": 13945.28}, "132": {"FY2026A": 200.0}, "135": {"FY2026A": 210000.0},
                          "131": {"FY2026A": 0.0}},
                         {"133": ["[Filing] 8-K", "2026-12-04", "Human confirmed: SEC 8-K (TEST ONLY)", ""],
                          "131": ["[공시]", "", "도구 채움 · 찾지 않음: 주식 보상 행사", ""],
                          "132": ["x", "", "Confirmed none: 10-Q", ""]})
        R = {"기간": {"자리": {"기준일": "FY2026A"}}, "요약": {"이월적용": True, "자본거래합": -14145.28, "주식수변동합": -210000.0}}
        out = "\n".join(self.L._bridge_lines(A, R, self.tmp, "USD mn"))
        self.assertIn("dividends paid 13,945.3", out)
        self.assertIn("shares removed 210,000 shares", out)
        self.assertIn("shares added blank", out)
        self.assertIn("Net equity bridge -14,145.3 (USD mn)", out)
        # the kit refuses a hand-close source with a test mark, so the memo does not call it confirmed
        self.assertIn("133 marked by hand but refused by the kit", out)
        A["원천근거"]["133"][2] = "Human confirmed: SEC 8-K 0000080424-26-000214 filed 2026-10-14"
        self.assertIn("133 confirmed by hand", "\n".join(self.L._bridge_lines(A, R, self.tmp, "USD mn")))
        A["원천근거"]["133"][2] = "Human confirmed: SEC 8-K (TEST ONLY)"
        self.assertIn("131 not searched by the tool", out)
        self.assertIn("134 blank, read as 0", out)
        self.assertIn("TEST ONLY", out)
        self.assertIn("`_raw/사이자본거래.json` is missing", out)
        self._put("_raw/사이자본거래.json", {"형식": "사이자본거래/1"})
        self.assertNotIn("is missing", "\n".join(self.L._bridge_lines(A, R, self.tmp, "USD mn")))
        self.assertNotIn("\u2014", out)

    def test_between_dates_events_from_the_tool_output(self):
        # an ASR settlement and a completed acquisition in (F, T]
        A = self._assump("2026-09-30", "2026-12-04")
        self._put("_raw/사이자본거래.json", {"형식": "사이자본거래/1", "사건": [
            {"날짜": "2026-10-31", "종류": "자기주식취득", "접수번호": "0000018230-26-000057", "제목": "10-Q (재무기준일 분기)",
             "근거": {"ASR": True, "사이후보": "132 · 135", "때": "October 2026", "주식수": 400000.0, "금액": None}},
            {"날짜": "2026-10-31", "종류": "자본부채", "접수번호": "0000018230-26-000057", "제목": "10-Q (재무기준일 분기)",
             "근거": {"사업결합": "John Fabick Tractor Company", "사이후보": "순차입 · 비영업", "때": "October 31, 2026",
                    "현금": 1240000000.0}},
            {"날짜": "2026-10-15", "종류": "배당", "근거": {"x": 1}}]})
        out = self.L._between_event_lines(A, self.tmp)
        self.assertEqual(len(out), 2, out)
        self.assertIn("about 400,000 shares received, no cash named in the sentence", out[0])
        self.assertIn("candidate for lines 132 and 135", out[0])
        self.assertIn("completed October 31, 2026 (John Fabick Tractor Company), cash 1,240.0 USD mn as filed", out[1])
        for x in out:
            self.assertFalse(re.search(r"[\uac00-\ud7a3]", x), x)
            self.assertNotIn("\u2014", x)
        os.remove(os.path.join(self.tmp, "_raw", "사이자본거래.json"))
        self.assertEqual(self.L._between_event_lines(A, self.tmp), [])

    def test_memo_without_workbook_says_so(self):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        src = os.path.join(os.path.dirname(HERE), "가정_예시_물량단가형.json")
        if not os.path.isfile(src):
            self.skipTest("kit layout only")
        dst = os.path.join(self.tmp, "가정_T.json")
        shutil.copy(src, dst)
        md, _html = self.L.build_english_memo(dst, "짓기/Missing_DCF.xlsx", os.path.join(self.tmp, "Letter_T.md"))
        with open(md, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("not found at `짓기/Missing_DCF.xlsx`", text)
        self.assertNotIn("Open `", text)
        self.assertIn("Delivery gate", text)
        self.assertIn("(per-share figures in USD)", text)


class US4ToolTextTests(unittest.TestCase):
    """Reverse-solve reasons, a segment check verdict with no column, partly unverifiable dividend dates,
    a left-out reason cut before its verb, and the PP&E-note depreciation source with an acquisition clause."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 공시채움 as F  # noqa: PLC0415
        cls.F = F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def test_reverse_solve_reasons(self):
        try:
            import 붓기  # noqa: PLC0415
            texts = [붓기._역산까닭글({"까닭": k, "닿는끝": {"값": 0.03, "주당": 886.2}})
                     for k in ("막힘", "범위밖", "값중립", "계산실패")]
        except Exception:                                # noqa: BLE001
            texts = ["막힘 \u2014 닿는 끝 0.03(주당 886)", "범위 밖 \u2014 닿는 끝 0.03(주당 886)"]
        for t in texts:
            en = self.tr(t)
            self.assertIn("the range end 0.03 gives value per share 886", en)
        self.assertEqual(self.tr("범위 밖, 닿는 끝 0.99(주당 199)"), "Out of range; the range end 0.99 gives value per share 199")

    def test_segment_check_without_column(self):
        en = self.tr("도구 채움 · 감사(연차 보고서) · 부문 합 검산 맞음(조정 포함) · TEST ONLY: placed by a test script")
        self.assertIn("segment sum check ties (with reconciling items); TEST ONLY: placed by a test script", en)

    def test_partly_unverifiable_dividend_dates(self):
        en = self.tr("도구 채움 · 원문 표 1건 · 일부 확인 불가 \u2014 0000909832-26-000096 확인 불가 \u2014 지급 예정일 · "
                     "배당기준일을 둘 다 원문에서 못 읽었다")
        self.assertIn("partly unverifiable: 0000909832-26-000096 Unverifiable: neither the payment date", en)
        self.assertNotIn("일부", en)
        self.assertIn("needs review: treasury shares", self.tr("도구 채움 · 원문 표 1건 · 확인 필요 \u2014 보상 지급 처분"))

    def test_unknown_partly_unverifiable_reason_stays_visible(self):
        en = E.translate_text("도구 채움 · 원문 표 1건 · 일부 확인 불가: 0000 확인 불가: 처음 보는 까닭", self.B)
        self.assertIn("partly unverifiable: 0000 ", en)
        self.assertIn("처음 보는 까닭", en)

    def test_left_out_reason_cut_before_the_verb(self):
        en = self.tr("예측기간 매출 증가율(뒤의 시나리오 손잡이(United States · Canada 판매량 증가율)가 이 손잡이가 민 줄 "
                     "30 · 38 을 보간 값으로 , 홀로 16.5%)")
        self.assertIn("overwrites line 30, 38", en)
        self.assertIn("(text cut short), 16.5% alone)", en)

    def test_depreciation_source_with_acquisition_clause(self):
        en = self.tr("유형 몫 상각(유형자산 주석 종류별 상각 · 미국 us-gaap:Depreciation \u2014 사용권 · 무형 상각 뺀) ÷ "
                     "(기초 순장부 + 취득 ÷ 2). FY2024A 12.2% · FY2025A 14.1% · 편입 해와 그 앞 해 뺌(편입 뒤 구조로 잼): "
                     "FY2011A 사업결합(현금 취득 5,425, 전년 매출의 5% 이상. 판단값 `거친범위.비현금편입문턱`), 156 은 관측 "
                     "상각률을 넣는다(1 ÷ 내용연수가 아니다). 신규 투자가 큰 회사는 상각률 판이 새 투자를 혼합 관측률로 "
                     "상각해 앞당긴다 \u2014 빈티지를 본다")
        self.assertTrue(en.startswith("Depreciation of property and equipment"), en)
        self.assertIn("FY2024A 12.2%; FY2025A 14.1%", en)
        self.assertIn("FY2011A business combination", en)
        en = self.tr("579(감가상각 · 사용권 · 무형 상각 합 \u2014 유형 몫을 못 갈랐다) ÷ 기초 순장부(취득을 몰라 엔진 밑의 취득 ÷ 2 를 "
                     "못 더했다). FY2024A 11.8% · FY2025A 11.6%, 156 은 관측 상각률을 넣는다(1 ÷ 내용연수가 아니다). "
                     "사용권자산이 큰 회사는 유형 몫 자(사용권 제외)로 재면 상각이 절반 아래로 잡힌다")
        self.assertTrue(en.startswith("Line 579"), en)


class US4FollowUpTextTests(unittest.TestCase):
    """Text later tools write: a closing mark with no source, cover share count sources, 424B offering
    reasons, the [Default] label of an unsearched 0, income statement revenue lines, renamed segment members and a
    close taken from the last trading day before the valuation date."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 사이자본거래 as S  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.S, cls.F = S, F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def open_cell(self, line, reasons):
        return "확인 불가: 빈칸(엔진은 0 으로 읽는다). 닫는 길: %s. 까닭: %s" % (self.S.닫는길(line, "C"), reasons.strip()[:300])

    def test_closing_mark_needs_a_source(self):
        en = self.tr(self.open_cell("131", "확인 불가: 8-K 원문을 읽지 못했다(글 없음)"))
        self.assertIn("A mark with no source does not close the line", en)
        self.assertFalse(self.S.사람닫음({"원천": {"133": {"C": 0.0}}, "원천근거": {"133": ["x", "", "Human confirmed: ", None]}},
                                      "133", "C"))

    def test_cover_share_count_sources(self):
        why = ("확인 불가: XBRL 에 정기 배당 이력(분기 5 번, 끝 2026-08-31)이 있는데 (F, T] 배당 선언을 8-K · 정기보고서에서 찾지 못했다"
               "(보도자료로만 낼 수 있다). 사람이 회사 발표로 선언일 · 기준일 · 지급일 · 총액을 적는다. 추정(참고, 값으로 넣지 않음): "
               "직전 분기 주당 1.42 USD(CommonStockDividendsPerShareDeclared · 2026-09-30 분기) · 표지 주식수 908,000,000주"
               "(2026-10-17 · 정기보고서 인라인 표지 txn-20260930.htm(제출 2026-10-24))")
        en = _tr_reasons(self, why)
        self.assertIn("cover share count 908,000,000 shares (2026-10-17, inline cover of periodic report txn-20260930.htm "
                      "(filed 2026-10-24))", en)
        why = ("확인 불가: 자기주식 매입이 (F, T] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 못했다. 근거: "
               "표지 주식수가 재무기준일 발행주식수보다 적다(389,200,000, 2026-10-17 대 391,000,000, 2026-09-30): "
               "표지는 companyfacts us-gaap CommonStockSharesOutstanding(0000097476-26-000071, 재무상태표 발행주식수). "
               "사람이 회사 발표 · 다음 10-Q Part II Item 2 월별 매입 표로 132 · 135 를 적는다(직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)")
        en = _tr_reasons(self, why)
        self.assertIn("; cover from companyfacts us-gaap CommonStockSharesOutstanding (0000097476-26-000071, balance sheet "
                      "shares outstanding)", en)
        en = _tr_reasons(self, "확인 불가: 표지 주식수 못 읽음. 주당 0.25 달러는 읽었으나 companyfacts dei · 정기보고서 인라인 표지 · "
                               "us-gaap 발행주식수에서 쓸 만한 주식수를 못 찾아 총액을 못 셈(사람이 기준일 주식수로 133 을 적는다)")
        self.assertTrue(en.startswith("Unverifiable: no cover share count. 0.25 USD per share was read"), en)

    def test_offering_document_reasons(self):
        en = _tr_reasons(self, "0001193125-26-434821 확인 불가: 424B5 공모 서류 원문을 읽지 못했다(받아 둔 원문 없음(오프라인 · 연락처 없음)). "
                               "지분 공모인지 사채 공모인지 사람이 보고 131 · 134 를 적는다 / 0001193125-26-434900 확인 불가: 424B2 공모 서류 "
                               "원문을 읽지 못했다(문턱 공모받기최대 10 건을 넘어 받지 않았다). 지분 공모인지 사채 공모인지 사람이 보고 131 · 134 를 적는다")
        self.assertIn("the 424B5 offering document could not be read (no saved original (offline or no contact))", en)
        self.assertIn("over the limit of 10 in `사이자본거래문턱.공모받기최대`", en)
        en = _tr_reasons(self, "확인 불가: 424B5 공모 서류 첫 장이 지분 · 전환 공모 꼴이다(납입이 (F, T] 면 131 · 134 에 닿는다): "
                               "「offering of 10,000,000 shares of our common stock」")
        self.assertIn('reads as an equity or convertible offering', en)
        self.assertIn('"offering of 10,000,000 shares of our common stock"', en)
        en = _tr_reasons(self, "확인 불가: 424B3 공모 서류 첫 장에서 지분 · 사채를 가리지 못했다. 사람이 보고 131 · 134 를 적는다")
        self.assertIn("does not show whether it is an equity or a debt offering", en)
        with open(os.path.join(E.KIT_SCRIPTS, "사이자본거래.py"), encoding="utf-8") as f:
            src = f.read()
        for part in ("공모 서류 원문을 읽지 못했다(%s). 지분 공모인지 사채 공모인지 사람이 보고 131 · 134 를 적는다",
                     "공모 서류 첫 장에서 지분 · 사채를 가리지 못했다. 사람이 보고 131 · 134 를 적는다",
                     "받아 둔 원문 없음(오프라인 · 연락처 없음)", "문턱 공모받기최대 %d 건을 넘어 받지 않았다"):
            self.assertIn(part, src)                     # the kit still writes this text

    def test_unsearched_zero_is_a_default(self):
        en = self.tr("[기본값] 자기주식 취득 현금 \u2014 (F, T] 2026-09-30 ~ 2026-12-04 금액 찾지 않음 · 사이자본거래.py · 공시채움.py")
        self.assertTrue(en.startswith("[Default] "), en)
        self.assertIn("2026-09-30 to 2026-12-04, amounts not searched", en)
        why = next(iter(E.NOT_SEARCHED_EN))
        en = self.tr("도구 채움 · 찾지 않음: %s. 규칙의 기본 0(사람이 회사 발표 · 다음 10-Q 로 확인하면 근거 첫 칸 딱지를 바꾼다)" % why)
        self.assertTrue(en.startswith("Auto-populated; not searched: "), en)
        self.assertIn("The rule's default 0", en)
        with open(os.path.join(E.KIT_SCRIPTS, "공시채움.py"), encoding="utf-8") as f:
            self.assertIn("규칙의 기본 0(사람이 회사 발표 · 다음 10-Q 로 확인하면 근거 첫 칸 딱지를 바꾼다)", f.read())

    def test_revenue_lines_and_renamed_members(self):
        en = self.tr("[공시] 10-K 0000909832-25-000077(FY2025A) XBRL 손익 매출 줄 사실 us-gaap:RevenueFromContractWithCustomer"
                     "ExcludingAssessedTax · 매출줄 = cost:MembershipMember(Membership fees): 공시채움.py")
        self.assertIn("XBRL income statement revenue line facts", en)
        self.assertIn("revenue lines = cost:MembershipMember(Membership fees)", en)
        en = self.tr("도구 채움 · 감사(연차 보고서) · 매출줄 검산 FY2024A 매출줄 합 = 총매출(sec_부문 매출줄) · "
                     "FY2025A 매출줄 합 = 총매출(sec_부문 매출줄)")
        self.assertIn("revenue line check FY2024A revenue lines sum = total revenue (revenue lines from sec_부문.py); FY2025A", en)
        en = self.tr("[공시] 10-K 0000097476-26-000010(FY2025A) XBRL 부문 차원 사실 us-gaap:Revenues · 부문 = "
                     "txn:EmbeddedProcessingMember: 공시채움.py · 이름만 바뀐 같은 부문의 공시 멤버 이름 txn:OtherSegmentMember · "
                     "txn:OtherMember(부문매출.json 이음)")
        self.assertIn("; filed member names of the same renamed segment: txn:OtherSegmentMember, txn:OtherMember", en)

    def test_close_from_the_last_trading_day_before(self):
        en = self.tr("[관측] 평가기준일 2026-12-05 앞 마지막 거래일 2026-12-04 종가(시세 파일에 평가기준일 행 없음) 294.63"
                     "(레터_주가.csv 2026-12-04 종가와 같음) · 회차실행.py --종가")
        self.assertTrue(en.startswith("[Observed] Closing price on 2026-12-04, the last trading day before the valuation "
                                      "date 2026-12-05"), en)
        en = self.tr("도구 채움 · --종가 인자를 13번 99 C 열에 옮김. 평가기준일이 거래일이면 그 날 종가로 바꾼다")
        self.assertIn("replace it with that day's close", en)


class US5TextTests(unittest.TestCase):
    """Text the newer tools write: placeholder sources a closing mark does not accept, US dividend verdicts that
    read the F balance sheet dividends payable, a conditional dividend pre-announcement, repurchase sentences, vesting
    share history, the treasury share count computed from issued and outstanding shares, and sheet 14 and 17 text."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 사이자본거래 as S  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.S, cls.F = S, F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def test_placeholder_sources_do_not_close(self):
        def 가정(mark):
            return {"원천": {"133": {"C": 0.0}}, "원천근거": {"133": ["x", "2026-11-18", mark, None]}}
        for mark in ("Human confirmed: N/A", "Confirmed none: TBD", "human confirmed: pending", "Human confirmed: source",
                     "Human confirmedx: 10-Q"):
            self.assertFalse(self.S.사람닫음(가정(mark), "133", "C"), mark)
        for mark in ("Human confirmed: 10-Q 2026-09-30 p.12", "Confirmed none: Source: 8-K 2026-11-20"):
            self.assertTrue(self.S.사람닫음(가정(mark), "133", "C"), mark)
        cell = "확인 불가: 빈칸(엔진은 0 으로 읽는다). 닫는 길: %s. 까닭: %s" % (self.S.닫는길("133", "C"),
                                                                    "확인 불가: 8-K 원문을 읽지 못했다(글 없음)")
        en = self.tr(cell)
        self.assertIn('for example "Human confirmed: 10-Q 2026-09-30 p.12"', en)
        self.assertIn("neither does a placeholder source (unconfirmed, later, N/A, TBD and the like)", en)

    def test_dividend_verdicts_with_f_dividends_payable(self):
        F, T = "2026-09-30", "2026-12-04"
        none = {"값": None, "끝": None, "태그": None}
        cases = [
            self.S.배당판정("2026-09-01", None, "2026-12-15", F, T, F미지급=none, 총액=1.0e9),
            self.S.배당판정("2026-09-01", None, None, F, T, F미지급=none, 총액=1.0e9),
            self.S.배당판정("2026-09-01", None, "2026-12-15", F, T, F미지급={"값": 4.0e8, "끝": F, "태그": "DividendsPayableCurrent"},
                         총액=1.0e9),
            self.S.배당판정(None, None, "2026-12-15", F, T, F미지급=None, 총액=1.0e9, 공시일="2026-10-02"),
            self.S.배당판정(None, None, "2026-12-15", F, T, F미지급=none, 총액=1.0e9, 공시일="2026-09-15"),
        ]
        for 반, _날, 표 in cases:
            self.assertIsNone(반, 표)
            en = _tr_reasons(self, "0000063908-26-000080 " + 표 + " (선언 총액 참고: 주당 1.93 × 주식수 705,784,744 = 1,362,164,556)")
            self.assertTrue(en.startswith("0000063908-26-000080 Unverifiable: "), en)
            self.assertIn("(declared total for reference: 1.93 per share × shares 705,784,744 = 1,362,164,556)", en)

    def test_conditional_dividend(self):
        en = _tr_reasons(self, "0000950103-26-014118 확인 불가: 조건부 예고다(정식 선언 예정 2026-10, 이사회 정식 선언을 공시에서 확인하지 "
                               "못했다). 선언됐다면 (F, T] 결정 2026-10-01 · 지급 2026-11-10 ≤ T: 주당 1.52 달러 × 주식수 913,770,316 = "
                               "1,388,930,880(참고). 사람이 회사 발표로 정식 선언을 보고 133 을 적는다")
        self.assertIn("a conditional pre-announcement (formal declaration expected 2026-10", en)
        self.assertIn("If declared: (F, T] declaration 2026-10-01; payment 2026-11-10 on or before T: 1.52 USD per share", en)

    def test_repurchase_sentences_and_vesting(self):
        en = _tr_reasons(self, "0001104659-26-118791 확인 불가: 원문 문장은 2026-08-29 ~ 2026-10-19 매입 106,862주 · 310,600,000 USD 를 "
                               "적었다(읽음). 2026-10-19 뒤 평가기준일 2026-12-04 까지 매입은 공시에서 찾지 못했다. 사람이 회사 발표 · "
                               "다음 10-Q Part II Item 2 월별 표로 둘을 더해 132 · 135 를 적는다 · 참고: XBRL PaymentsForRepurchaseOfCommonStock "
                               "직전 분기 580,663,000 USD: 「Subsequent to August 29, 2026, and through October 19, 2026, we have "
                               "repurchased 106,862 shares」")
        self.assertIn("No repurchases after 2026-10-19 up to the valuation date 2026-12-04 were found in filings", en)
        en = _tr_reasons(self, "0000909832-26-000134 확인 불가: 매입 프로그램 누적 매입액 3,100,000,000 USD(공시일 2026-11-10 기준)를 "
                               "읽었다. (F, T] 매입은 이 누적에서 재무기준일 누적(직전 10-K · 10-Q Part II 매입 표의 남은 한도로 셈)을 뺀 값과 "
                               "공시일 뒤 매입의 합이다. 사람이 그렇게 132 · 135 를 적는다: 「under which $3.1 billion had been purchased」")
        self.assertIn("a cumulative repurchase program amount of 3,100,000,000 USD", en)
        en = _tr_reasons(self, "확인 불가: 주식 보상 행사 · ESPP · 자기주식 재발행 같은 주식 발행이 (F, T] 에도 이어졌을 수 있는데 금액 · "
                               "주식수를 공시에서 세우지 못했다. 근거: XBRL ShareBasedCompensationArrangementByShareBasedPaymentAwardEquity"
                               "InstrumentsOtherThanOptionsVestedInPeriod 2025-09-01 ~ 2026-08-30 1,303,000주, 1년 전 같은 철(2025-11-23) "
                               "1,285,000주, 같은 철 원천징수 납부 357,000,000 USD(PaymentsRelatedToTaxWithholdingForShareBasedCompensation, "
                               "132 쪽 유출일 수 있다). 사람이 다음 10-Q 현금흐름표 · 자본변동표(또는 Form 4)로 131 · 134 를 적는다(현금 없는 "
                               "RSU 가득은 134 만, 직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)")
        self.assertIn("2025-09-01 to 2026-08-30, 1,303,000 shares; same season a year earlier (2025-11-23) 1,285,000 shares", en)
        with open(os.path.join(E.KIT_SCRIPTS, "사이자본거래.py"), encoding="utf-8") as f:
            src = f.read()
        for why in E.NOT_SEARCHED_EN_OLD:
            self.assertTrue(self.tr("도구 채움 · 찾지 않음: " + why).startswith("Auto-populated; not searched: "))
        self.assertIn("no vesting share history", self.tr("도구 채움 · 찾지 않음: " + next(
            w for w in E.NOT_SEARCHED_EN if w in src and "가득" in w)))

    def test_treasury_shares_computed(self):
        en = self.tr("[공시] 자기주식수: A2 원천_조립(sec_원천) 계산: 95 발행 - 97 유통(같은 날 재무상태표 us-gaap:CommonStockSharesIssued · "
                     "CommonStockSharesOutstanding. 자기주식 주식수 태그 없음) / C 1,234(10-Q 2026-08-29) / 공시채움.py")
        self.assertIn("computed: 95 issued - 97 outstanding", en)

    def test_sheet_14_and_17_tool_text(self):
        self.assertEqual(self.tr("엔진 자 실적(9번 회전일수) FY2023A~FY2025A(3해)"),
                         "Reported series (sheet 9 turnover days) FY2023A~FY2025A (3 yrs)")
        en = self.tr("엔진 자 실적(유형 상각 ÷ (기초 순장부 + 취득 · 대체의 절반)) FY2023A~FY2025A(3해)")
        self.assertIn("PP&E depreciation ÷ (opening net book value + half of additions and transfers)", en)
        en = self.tr("예측기간 매출 증가율(뒤의 시나리오 손잡이(U.S. Market · International Operated Markets · International "
                     "Developmental Licensed Mark, 홀로 36.3%) / A-156 감가상각률(순위 밖, 기저 오류: 범위의 기저 「다른범위」가 엔진이 "
                     "이 칸을 읽는 자(엔진자)가 아니다, 홀로 6.7%)")
        self.assertIn("left out of the joint run (text cut short), 36.3% alone) / A-156", en)
        self.assertEqual(self.tr("매입채무회전기준 매출원가"), "Payables turnover basis: Cost of revenue")
        en = self.tr("증설이 작은 해가 둘 미만, 현금 유형 CAPEX ÷ 매출 최저 ~ 중앙값(성장 투자 포함), 자산 경량 회사 · 매출을 따르는 투자, "
                     "유지 CAPEX(유형) = 매출 × 851, 무형 취득은 160 으로 따로")
        self.assertIn("intangibles separately through 160", en)


def _tr_reasons(case, reasons):
    """Reasons of an open between-dates line, translated on their own (the reason part of the open-line cell)."""
    en = E._tr_captx_reasons(reasons)
    case.assertIsNotNone(en, reasons)
    case.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
    return en


class TemplateCurrencyTests(unittest.TestCase):
    """The English edition's assumption templates start in US dollars (the engine reads 메타.표시통화 · 금액단위 · 환산배율)."""

    def test_templates_are_usd(self):
        import glob  # noqa: PLC0415
        import json  # noqa: PLC0415
        files = glob.glob(os.path.join(os.path.dirname(HERE), "가정_템플릿_*.json"))
        if not files:
            self.skipTest("kit layout only")
        for p in files:
            with open(p, encoding="utf-8") as f:
                m = json.load(f)["메타"]
            self.assertEqual((m["표시통화"], m["금액단위"], m["주당단위"], m["환산배율"]), ("USD", "백만달러", "달러", 1000000), p)


class TemplateGuidanceTests(unittest.TestCase):
    """First-user test (MSFT): guidance the templates ship (Korean sources such as the Korean tax law) reached sheets 12
    and 13 untouched and failed the export's Korean-text check, text the user never wrote. Every Korean string of the
    four templates outside `_` keys now has English in `en_template_guidance.json`."""

    def _strings(self):
        import glob  # noqa: PLC0415
        import json  # noqa: PLC0415
        files = glob.glob(os.path.join(os.path.dirname(HERE), "가정_템플릿_*.json"))
        if not files:
            self.skipTest("kit layout only")
        out = set()

        def walk(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if not (isinstance(k, str) and k.startswith("_")):
                        walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
            elif isinstance(x, str) and E.KO_RE.search(x):
                out.add(x)
        for p in files:
            with open(p, encoding="utf-8") as f:
                walk(json.load(f))
        return out

    def test_every_template_string_translates(self):
        B = E.load_bundle()
        left = [t for t in self._strings() if E.KO_RE.search(E.IDENT_RE.sub("", E.translate_text(t, B)))]
        self.assertEqual(left, [])

    def test_guidance_names_us_sources(self):
        tg = E.load_bundle()["template_guidance"]
        for ko, en in tg.items():
            self.assertNotRegex(en, r"[\u2014\u2013\u2192]|->", ko)
            self.assertNotRegex(en, r"Bank of Korea|Corporate Tax Act|DART|KOSPI|KRX", ko)
        self.assertIn("Federal Reserve", tg["(어디서) 한국은행 물가안정목표 · 소비자물가 전망"])


class UpdateSkillTests(unittest.TestCase):
    def test_backup_folder_name_matches_the_tool(self):
        skill = os.path.join(os.path.dirname(os.path.dirname(HERE)), "skills", "update", "SKILL.md")
        tool = os.path.join(os.path.dirname(HERE), "스크립트", "키트펴기.py")
        if not (os.path.isfile(skill) and os.path.isfile(tool)):
            self.skipTest("plugin layout only")
        with open(tool, encoding="utf-8") as f:
            self.assertIn('"_키트갱신전_%s_%s"', f.read())
        with open(skill, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("_raw/_키트갱신전_", text)
        self.assertNotIn("_before_update_", text)



class US6TextTests(unittest.TestCase):
    """A left-out reason cut right after `을`, the 기본형 template's segment 6 label on
    sheet 17, and the A2 tag notes of sec_원천.py that travel into the sheet 13 evidence column."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(ko, self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def _tool(self, name):
        p = os.path.join(E.KIT_SCRIPTS, name)
        if not os.path.isfile(p):
            self.skipTest("kit layout only")
        with open(p, encoding="utf-8") as f:
            return f.read()

    def test_left_out_reason_cut_after_the_object_marker(self):
        en = self.tr("예측기간 매출 증가율(뒤의 시나리오 손잡이(North America · International · Channel Development 판매량 "
                     "증가율)가 이 손잡이가 민 줄 30 · 38 · 46 을 , 홀로 16.3%) / A-156 감가상각률(순위 밖, 기저 오류: 범위의 기저 "
                     "「다른정의」가 엔진이 이 칸을 읽는 자(엔진자)가 아니다, 홀로 6.7%)")
        self.assertIn("overwrites line 30, 38, 46 that this driver moves", en)
        self.assertIn("(text cut short), 16.3% alone) / A-156", en)
        en = self.tr("예측기간 매출 증가율(뒤의 시나리오 손잡이(A · B)가 이 손잡이가 민 줄 30 · 3, 홀로 16.3%)")
        self.assertIn("overwrites line 30, 3... that", en)
        en = self.tr("예측기간 매출 증가율(뒤의 시나리오 손잡이(A · B)가 이 손, 홀로 16.3%)")
        self.assertIn("a later scenario driver (A, B) overwrites the lines", en)

    def test_left_out_reason_with_lines_not_overwritten(self):
        en = self.tr("예측기간 매출 증가율(뒤의 시나리오 손잡이(A · B)가 이 손잡이가 민 줄 30 · 38 을 보간 값으로 덮어쓴다. 덮이지 "
                     "않은 줄 46 이 남긴 주당가치 변화는 끝에서 0.67% 로 홀로 최대변화 137.6% 의 0.5% 다(판단값 "
                     "`결합덮임남은몫`). 결합에서 뺐다, 홀로 16.3%)")
        self.assertIn("the lines it does not overwrite (46) still change value per share by 0.67%", en)
        self.assertIn("0.5% of its 137.6% largest change alone", en)
        self.assertNotIn("cut short", en)

    def test_overwrite_reason_matches_the_tool(self):
        text = self._tool("결합민감도.py")
        self.assertIn('"뒤의 시나리오 손잡이(%s)가 이 손잡이가 민 줄 %s 을 보간 값으로 덮어쓴다%s. 결합에서 뺐다"', text)
        self.assertIn("덮이지 않은 줄 %s 이 남긴 주당가치 변화는 끝에서 %.2f%% 로 홀로 최대변화 %.1f%% 의 %.1f%% 다(판단값 `결합덮임남은몫`)",
                      text)

    def test_segment_six_label_on_sheet_17(self):
        self.assertIn('"구조.매출구분[6].경로 · A-70(기타 매출액 증가율)"', self._tool("동인지도짓기.py"))
        self.assertEqual(self.tr("구조.매출구분[6].경로 · A-70(기타 매출액 증가율)"),
                         "structure.segment[6].path; A-70(Other revenue growth)")
        self.assertEqual(self.tr("구조.매출구분[2].단가경로 · A-42(판매단가 증가율)"),
                         "structure.segment[2].price_path; A-42(unit price growth rate)")

    def test_a2_tag_notes(self):
        text = self._tool("sec_원천.py")
        for frag in ('"+ %s(소계 대조)"', '"%s %s(소계 대조)"', '"계산: CommonStockSharesIssued - CommonStockSharesOutstanding(같은 날)"',
                     '"매출 \u2212 매출원가 \u2212 판관비"', '"자산총계 \u2212 자본총계(비지배 포함)"', '"보정: %s"'):
            self.assertIn(frag, text)
        en = self.tr("[Filing] SEC XBRL companyfacts OtherLiabilitiesNoncurrent,\u2212 FinanceLeaseLiabilityNoncurrent(소계 대조)")
        self.assertTrue(en.endswith("\u2212 FinanceLeaseLiabilityNoncurrent (subtotal tie-out)"), en)
        en = self.tr("[공시] SEC XBRL companyfacts · 계산: CommonStockSharesIssued - CommonStockSharesOutstanding(같은 날)")
        self.assertIn("computed: CommonStockSharesIssued - CommonStockSharesOutstanding (same date)", en)
        en = self.tr("us-gaap:X,+ Foo \u2212 12행(소계 대조),계산: 자산총계 \u2212 자본총계(비지배 포함),"
                     "보정: OperatingExpenses(잔여와 일치)")
        self.assertIn("+ Foo \u2212 line 12 (subtotal tie-out)", en)
        self.assertIn("computed: total assets \u2212 total equity (incl. non-controlling interests)", en)
        self.assertIn("adjusted: OperatingExpenses (matches the residual)", en)
        self.assertTrue(E.TOOL_TEXT_RE.search("x + EmployeeRelatedLiabilitiesCurrent(소계 대조)"))


class US6NamesFontsTests(unittest.TestCase):
    """The self-check counts Korean in sheet-scoped names, font and cell style names, comment
    authors and document properties; the export renames fonts and cell styles and keeps the hidden structure name."""

    def setUp(self):
        from openpyxl.comments import Comment  # noqa: PLC0415
        from openpyxl.styles import Font, NamedStyle  # noqa: PLC0415
        from openpyxl.workbook.defined_name import DefinedName  # noqa: PLC0415
        self.tmp = tempfile.mkdtemp(prefix="adder_en_test6_")
        self.src = os.path.join(self.tmp, "ko.xlsx")
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "12. 가정_시나리오"
        ns = NamedStyle(name="값_입력", font=Font(name="맑은 고딕", sz=10, bold=True))
        wb.add_named_style(ns)
        ws["B5"] = "평가기준일"
        ws["B5"].style = "값_입력"
        ws["C5"] = 1
        ws["C5"].font = Font(name="맑은 고딕", sz=9, italic=True)
        ws["C5"].comment = Comment("note", "검토자")
        ws.defined_names["_구조지문"] = DefinedName("_구조지문", attr_text='"abc123"', hidden=True)
        ws.defined_names["숨은이름"] = DefinedName("숨은이름", attr_text='"x"', hidden=True)
        wb.properties.title = "DCF 시작키트"
        wb.save(self.src)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_check_counts_names_fonts_styles_comments_properties(self):
        res = E.self_check(self.src, self.src, E.AuthorText(None, None), recalc_check=False, B=E.load_bundle())
        other = "\n".join(res["korean_other"])
        self.assertIn("font name '맑은 고딕'", other)
        self.assertIn("cell style name '값_입력'", other)
        self.assertIn("comment author", other)
        self.assertIn("document property 'title'", other)
        self.assertIn("defined name '숨은이름'", other)
        self.assertNotIn("_구조지문", other)
        self.assertTrue(any("_구조지문" in x for x in res["kept_names"]))
        self.assertFalse(res["ok"])

    def test_export_renames_fonts_and_styles(self):
        dst = os.path.join(self.tmp, "en.xlsx")
        info = E.convert_workbook(self.src, dst, recalc=False, check=True)
        res = info["self_check"]
        self.assertEqual([x for x in res["korean_other"] if "숨은이름" not in x], [], res["korean_other"])
        wb = openpyxl.load_workbook(dst)
        ws = wb["12. Assumptions_scenarios"]
        self.assertEqual(ws["B5"].style, "Value_input")
        self.assertEqual((ws["B5"].font.name, ws["B5"].font.sz, ws["B5"].font.b), ("Calibri", 10, True))
        self.assertEqual((ws["C5"].font.name, ws["C5"].font.sz, ws["C5"].font.i), ("Calibri", 9, True))
        self.assertFalse(E.KO_RE.search(ws["C5"].comment.author))
        self.assertEqual(ws.defined_names["_구조지문"].attr_text, '"abc123"')
        sys.path.insert(0, E.KIT_SCRIPTS)
        try:
            import 좌표  # noqa: PLC0415
        except ImportError:
            self.skipTest("kit layout only")
        self.assertEqual(좌표.구조이름, "_구조지문")
        self.assertEqual(좌표.워크북구조지문(wb), "abc123")


class US6LetterTests(unittest.TestCase):
    """The Letter names the workbook file, not the kit's build folder, and gives the gate
    conditions in English."""

    @classmethod
    def setUpClass(cls):
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "_raw"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_gate_names_in_english(self):
        import json  # noqa: PLC0415
        with open(os.path.join(self.tmp, "_raw", "납품관문.json"), "w", encoding="utf-8") as f:
            json.dump({"판정": "미통과", "조건수": 10, "미통과수": 2, "만든때": "2026-12-05T07:56:28",
                       "조건": [{"id": "영문점검.ko", "판정": "미통과"}, {"id": "대조.en", "판정": "미통과"}]}, f, ensure_ascii=False)
        text = "\n".join(self.L._status_lines({"메타": {}}, self.tmp))
        self.assertIn("that is: English workbook check; engine cross-check (English-built workbook)", text)
        self.assertNotIn("납품관문.json", text)
        self.assertNotIn("넘긴몫.json", text)
        self.assertEqual(self.L._gate_name("새조건", {}), "condition 새조건")

    def test_memo_names_the_file_only(self):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        src = os.path.join(os.path.dirname(HERE), "가정_예시_물량단가형.json")
        if not os.path.isfile(src):
            self.skipTest("kit layout only")
        dst = os.path.join(self.tmp, "가정_T.json")
        shutil.copy(src, dst)
        os.makedirs(os.path.join(self.tmp, "짓기"))
        open(os.path.join(self.tmp, "짓기", "Co_DCF.xlsx"), "wb").close()
        md, _html = self.L.build_english_memo(dst, "짓기/Co_DCF.xlsx", os.path.join(self.tmp, "Letter_T.md"))
        with open(md, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("**Companion 17-Sheet Model**: `Co_DCF.xlsx`", text)
        self.assertIn("Open `Co_DCF.xlsx` in Microsoft Excel", text)
        self.assertNotIn("짓기", text)
        self.assertNotIn("_raw/", text)


class Sync41TextTests(unittest.TestCase):
    """Kit text: the closing path asks for a source form, US dividends payable that no bridge deduction line
    carries, the finance lease note that 리스판정.py --고치기 adds to the evidence, share count evidence appended per
    column, and the renamed bridge line."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 사이자본거래 as S  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.S, cls.F = S, F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def open_cell(self, line, reason):
        return "확인 불가: 빈칸(엔진은 0 으로 읽는다). 닫는 길: %s. 까닭: %s" % (self.S.닫는길(line, "C"), reason.strip()[:300])

    def payable(self, tags):
        F미 = {"값": 718200000.0, "끝": "2026-09-27", "태그": "DividendsPayableCurrent"}
        if tags is not None:
            F미["자리"] = self.S.미지급배당자리({"태그": tags} if tags != "unread" else None, "DividendsPayableCurrent")
        return F미

    def test_closing_path_names_the_source_forms(self):
        en = self.tr(self.open_cell("133", "확인 불가: 8-K 원문을 읽지 못했다(글 없음)"))
        self.assertIn("The source names a document type, a date, a page, an accession number or a filing name", en)
        self.assertIn("or a source with a pending word (expected, under review, pending and the like)", en)

    def test_dividends_payable_outside_the_bridge(self):
        cases = [({"35": ["us-gaap:AccruedLiabilitiesCurrent"]}, "not carried separately on any sheet 13 line"),
                 ({"35": ["us-gaap:DividendsPayableCurrent"]}, "sit on sheet 13 line 35, outside the bridge deduction lines (42, 52)"),
                 ("unread", "the source assembly (_raw/원천_조립.json) could not be read"),
                 (None, "not checked whether the dividends payable are carried separately")]
        for tags, want in cases:
            F미 = self.payable(tags)
            ok, _d, why = self.S.배당판정("2026-09-10", None, "2026-11-27", "2026-09-27", "2026-12-04", F미지급=F미, 총액=718000000.0)
            self.assertIsNone(ok, why)
            en = self.tr(self.open_cell("133", why))
            self.assertIn("Reason: Unverifiable: declared 2026-09-10 on or before the financial date; paid after F; "
                          "dividends payable at F 718,200,000 (DividendsPayableCurrent, 2026-09-27), but ", en)
            self.assertIn(want, en)
            ok, _d, why = self.S.배당판정(None, None, "2026-11-27", "2026-09-27", "2026-12-04", F미지급=F미, 총액=718000000.0, 공시일="2026-10-29")
            self.assertIsNone(ok, why)
            en = self.tr(self.open_cell("133", why))
            self.assertIn("(the filing date 2026-10-29 is not the declaration date); dividends payable at F 718,200,000 "
                          "(DividendsPayableCurrent, 2026-09-27). ", en)
            self.assertIn(want[:1].upper() + want[1:] if want.startswith("the source") else want, en)

    def test_dividends_payable_on_a_deduction_line_is_not_a_reason(self):
        ok, _d, _why = self.S.배당판정("2026-09-10", None, "2026-11-27", "2026-09-27", "2026-12-04",
                                     F미지급=self.payable({"42": ["us-gaap:DividendsPayableCurrent"]}), 총액=718000000.0)
        self.assertIs(ok, False)

    def test_lease_fix_note_in_the_evidence(self):
        text = open(os.path.join(E.KIT_SCRIPTS, "리스판정.py"), encoding="utf-8").read()
        self.assertIn('"[계산] 리스판정 --고치기: 금융리스 몫 %s %s(원천 조립 리스구분 · %s 행과 맞바꿈)"', text)
        en = self.tr("[공시] 10-K 재무상태표 us-gaap:OperatingLeaseLiabilityNoncurrent · [계산] 리스판정 --고치기: 금융리스 몫 빼고 "
                     "C -528.482 · D -500.1(원천 조립 리스구분 · 38 행과 맞바꿈)")
        self.assertIn("[Calculated] 리스판정.py --고치기: finance lease amount taken out (C -528.482, D -500.1; lease split "
                      "in the source assembly, swapped with line 38)", en)
        en = self.tr("[계산] 리스판정 --고치기: 금융리스 몫 더함 C +528.482(원천 조립 리스구분 · 39 행과 맞바꿈)")
        self.assertIn("finance lease amount added (C +528.482;", en)
        self.assertTrue(E.TOOL_TEXT_RE.search("x · [계산] 리스판정 --고치기: 금융리스 몫 더함 C +1(원천 조립 리스구분 · 39 행과 맞바꿈)"))

    def test_share_evidence_appended_per_column(self):
        first = ("[기본값] 발행주식총수: A2 원천_조립(sec_원천) 가중평균 기본 주식수(기간 2025-12-01~2026-08-29 · 기말 주식수가 아님) "
                 "/ C 1,234,000(10-Q 2026-08-29) / 공시채움.py")
        more = "[공시] 발행주식총수: A2 원천_조립(sec_원천) us-gaap:CommonStockSharesIssued(재무상태표) / D 17,082,810(10-Q 2024-05-31) / 공시채움.py"
        en = self.tr("%s / FY2024A: %s" % (first, more))
        self.assertIn(" / FY2024A: [Filing] Total shares issued: A2 source table (sec_원천.py) "
                      "us-gaap:CommonStockSharesIssued (balance sheet)", en)
        chk = "기본값 · 사람 확인 대기 · 단위 주(환산배율로 나누지 않음). 빈칸만 채웠다. 다르면 사람이 13번 95 에 바로 적는다(공시채움은 적힌 값을 덮지 않는다)"
        en = self.tr("%s / FY2024A: %s" % (chk, chk.replace("기본값 · 사람 확인 대기", "도구 채움 · 사람 확인")))
        self.assertIn(" / FY2024A: Auto-populated; for human review; unit: shares", en)

    def test_renamed_bridge_line(self):
        self.assertEqual(self.tr("(−) 순확정급여부채 · 부채성 차감"), "(−) Net defined benefit liability and debt-like deductions")



class US7TextTests(unittest.TestCase):
    """Kit text earlier runs left in Korean: the 리스판정.py --고치기 note with real assumptions column names, the
    156 range source with an acquisition year left out and its structural break note, and the 잔여기간.py note on a
    growth rate line. The Korean text is built with the kit's own functions where they can be called."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 공시채움 as F  # noqa: PLC0415
        import 동인진단 as D  # noqa: PLC0415
        import 잔여기간 as R  # noqa: PLC0415
        cls.F, cls.D, cls.R = F, D, R
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(ko, self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def test_lease_fix_note_with_assumptions_column_names(self):
        fmt = "[계산] 리스판정 --고치기: 금융리스 몫 %s %s(원천 조립 리스구분 · %s 행과 맞바꿈)"
        self.assertIn('"%s"' % fmt, open(os.path.join(E.KIT_SCRIPTS, "리스판정.py"), encoding="utf-8").read())
        cases = [(("더함", "FY2024A +11 · FY2025A +23", "39"), "added (FY2024A +11, FY2025A +23; "),
                 (("빼고", "FY2024A -1770 · FY2025A -2329 · 9M26A -2329", "45"), "taken out (FY2024A -1770, FY2025A -2329, 9M26A -2329; "),
                 (("빼고", "1H26A -%.6g" % 1234567.0, "38"), "taken out (1H26A -1.23457e+06; "),
                 (("더함", "FY2027E +5 · 4Q27E +1.5", "47"), "added (FY2027E +5, 4Q27E +1.5; ")]
        for args, want in cases:
            ko = "[공시] SEC XBRL companyfacts LongTermDebtNoncurrent · " + fmt % args
            en = self.tr(ko)
            self.assertIn("finance lease amount " + want, en)
            self.assertIn("swapped with line %s)" % args[2], en)
            self.assertTrue(E.TOOL_TEXT_RE.search(ko))

    def _source(self, obs, acq, reason, brk):
        src = "579(감가상각 · 사용권 · 무형 상각 합, 유형 몫을 못 갈랐다) ÷ (기초 순장부 + 취득 ÷ 2). %s%s" % (
            " · ".join("%s %.1f%%" % (c, v * 100) for c, v in sorted(obs.items())), acq)
        return ", ".join([src, reason] + (["구조 단절. " + brk] if brk else []))

    def test_depreciation_source_with_structural_break(self):
        편 = {"FY2026A": "FY2026A 사업결합(현금 취득 10,088, 전년 매출의 5% 이상. 판단값 `거친범위.비현금편입문턱`)"}
        reason = "156 은 관측 상각률을 넣는다(1 ÷ 내용연수가 아니다). 신규 투자가 큰 회사는 상각률 판이 새 투자를 혼합 관측률로 상각해 앞당긴다, 빈티지를 본다"
        for 관, 누, want in (({"FY2024A": .093, "FY2025A": .093, "FY2026A": .12}, None, "acquisition years left out: "),
                            ({"FY2025A": .093, "FY2026A": .12}, ("1H27A", 0.081), "acquisition years not left out (1 years would remain): ")):
            남, 편글, 단절, 끝 = self.D._편입가름(관, 편)
            self.assertTrue(단절)
            en = self.tr(self._source(남, 편글, reason, self.D._단절글(끝, 편, 누)))
            self.assertTrue(en.startswith("Line 579"), en)
            self.assertIn("Structural break. The range was measured on the pre-acquisition structure (FY2026A business "
                          "combination (cash paid for acquisitions 10,088; ", en)
            self.assertIn(want + "FY2026A business combination", en)
            self.assertIn("does not by itself mean the current value is wrong", en)
            if 누:
                self.assertIn("after the acquisition 1H27A annualized 8.1%", en)
        # the column-only item, the 가정 원천 form with the right-of-use note, and the bare break note in 거친바퀴 notes
        brk = self.D._단절글("FY2026A", {}, None) + (". 다만 FY2024A · FY2025A 은 579 - 78 이 소유 유형자산 상각(유형자산 주석 종류별 합)과 "
                                                     "거의 같아 분자에 사용권 상각이 빠졌다. 밑에는 사용권(19)이 들어 있어 이 범위는 낮게 "
                                                     "잡힌다. 리스 주석의 사용권 상각을 분자에 더해 다시 잰다")
        en = self.tr("가정 원천 (579 - 78) ÷ (기초(17 + 19) + 80 ÷ 2). FY2024A 11.8% · FY2025A 11.6%, 156 은 관측 상각률을 넣는다"
                     "(1 ÷ 내용연수가 아니다). 사용권자산이 큰 회사는 유형 몫 자(사용권 제외)로 재면 상각이 절반 아래로 잡힌다, 구조 단절. " + brk)
        self.assertIn("pre-acquisition structure (FY2026A)", en)
        self.assertIn("for FY2024A, FY2025A line 579 - 78", en)
        self.assertEqual(self.tr("구조 단절. 범위가 편입 전 구조로 잰 값이다"),
                         "Structural break. The range was measured on the pre-acquisition structure")
        unknown = "구조 단절. 처음 보는 단절 글"
        self.assertTrue(E.KO_RE.search(E.translate_text(unknown, self.B)))

    @staticmethod
    def old_note(잔, 경로, 구분=None):
        """The note as 잔여기간.py wrote it in older kits (an em-dash and the tool name inside the brackets)."""
        return "잔여 기간 열(%s)은 관측.잔여기간(%s%s \u2014 잔여기간.py)으로 환산한 회계연도 전년 대비 율" % (
            잔, 경로, (", 구분 %d" % 구분) if 구분 else "")

    def test_remaining_period_note_on_a_growth_rate_line(self):
        for 경로, 구분, 잔, path_en in (("전년동기", 1, "4Q27E", "prior-year same-period path, segment 1"),
                                    ("누계연장", None, "2H26E", "year-to-date extension path"),
                                    ("금액", 12, "4Q30E", "amount path, segment 12")):
            ko = self.old_note(잔, 경로, 구분)
            for cell in ("TEST ONLY: rough value · " + ko, self.F.대시빼기(ko), ko.replace(" \u2014 ", ", ")):
                en = self.tr(cell)
                self.assertIn("the remaining-period column (%s) holds the fiscal-year growth rate converted with "
                              "`관측.잔여기간` (%s; 잔여기간.py)" % (잔, path_en), en)
            self.assertTrue(E.TOOL_TEXT_RE.search(ko))

    def test_remaining_period_path_is_not_held_as_author_text(self):
        # the path name also sits in the assumptions file (관측.잔여기간.경로), so it must not be held out as the author's word
        import json  # noqa: PLC0415
        a = {"관측": {"잔여기간": {"경로": "전년동기"}}, "근거": {"30": ["", "", self.old_note("4Q27E", "전년동기", 1), ""]}}
        cell = "TEST ONLY: rough value · " + a["근거"]["30"][2]
        tmp = tempfile.mkdtemp()
        try:
            path = os.path.join(tmp, "가정_X.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(a, f, ensure_ascii=False)
            en = E.Translator(self.B, E.AuthorText(path, self.B)).cell("12. 가정_시나리오", "Q39", cell)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertIn("(prior-year same-period path, segment 1; 잔여기간.py)", en)

    def test_remaining_period_fixed_note(self):
        for 경로, 구분, 잔, path_en in (("전년동기", 1, "4Q27E", "prior-year same-period path, segment 1"),
                                    ("누계연장", None, "2H26E", "year-to-date extension path"),
                                    ("금액", 12, "4Q30E", "amount path, segment 12")):
            a = {}
            self.R._근거덧(a, 30, 잔, 경로, 구분)
            ko = a["근거"]["30"][2]
            self.assertIn("관측.잔여기간(경로 %s" % 경로, ko)
            for cell in ("TEST ONLY: rough value · " + ko, self.F.대시빼기(ko), ko):
                en = self.tr(cell)
                self.assertIn("the remaining-period column (%s) holds the fiscal-year growth rate converted with "
                              "`관측.잔여기간` (%s)" % (잔, path_en), en)
                self.assertNotIn("잔여기간.py", en)
            self.assertTrue(E.TOOL_TEXT_RE.search(ko))
            head = a["근거"]["30"][0]
            self.assertEqual(head, self.R.원래근거머리)
            for cell in (head, self.F.대시빼기(head)):
                self.assertEqual(self.tr(cell), "[Judgment] Remaining-period column: `관측.잔여기간`")

    def test_remaining_period_old_note_is_replaced_by_the_fixed_one(self):
        a = {"근거": {"30": ["[판단] x", "", "TEST ONLY: rough value · " + self.old_note("4Q27E", "전년동기", 1), ""]}}
        self.R._근거덧(a, 30, "4Q27E", "전년동기", 1)
        en = self.tr(a["근거"]["30"][2])
        self.assertEqual(en, "TEST ONLY: rough value; the remaining-period column (4Q27E) holds the fiscal-year growth rate "
                             "converted with `관측.잔여기간` (prior-year same-period path, segment 1)")

    def test_remaining_period_fixed_note_is_not_held_as_author_text(self):
        import json  # noqa: PLC0415
        a = {"관측": {"잔여기간": {"경로": "전년동기"}}}
        self.R._근거덧(a, 30, "4Q27E", "전년동기", 1)
        cell = "TEST ONLY: rough value · " + a["근거"]["30"][2]
        tmp = tempfile.mkdtemp()
        try:
            path = os.path.join(tmp, "가정_X.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(a, f, ensure_ascii=False)
            en = E.Translator(self.B, E.AuthorText(path, self.B)).cell("12. 가정_시나리오", "Q39", cell)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        self.assertIn("(prior-year same-period path, segment 1)", en)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)


class Sync42TextTests(unittest.TestCase):
    """Kit text: dividends payable that a person moved to a bridge deduction line in the assumptions file (matched,
    short, over, a class the bridge does not deduct), no trace on the deduction lines, other lines whose evidence names
    dividends payable, the XBRL history path, the 300-character cut of the evidence cell, and a closing price that no
    price file matched."""

    F_DATE, T_DATE, PAYABLE = "2025-12-31", "2026-02-27", 718200000.0

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import json  # noqa: PLC0415
        import 사이자본거래 as S  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.S, cls.F = S, F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B
        with open(os.path.join(os.path.dirname(E.KIT_SCRIPTS), "가정_예시.json"), encoding="utf-8") as f:
            cls.A0 = json.load(f)

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def open_cell(self, reason, cut=300):
        return "확인 불가: 빈칸(엔진은 0 으로 읽는다). 닫는 길: %s. 까닭: %s" % (self.S.닫는길("133", "FY2025A"), reason.strip()[:cut])

    def assumptions(self, value=718.2, cls="부채성차감", trace=True, other=None):
        import copy  # noqa: PLC0415
        a = copy.deepcopy(self.A0)
        a["원천"]["42"] = {"FY2023A": 0, "FY2024A": 0, "FY2025A": value}
        a["원천근거"]["42"] = ["TEST ONLY 10-K XBRL " + ("DividendsPayableCurrent" if trace else "OtherLiabilitiesCurrent"),
                            self.F_DATE, "TEST ONLY", cls]
        if other:
            a["원천근거"][other] = ["TEST ONLY 10-K: accrued liabilities incl. dividends payable", self.F_DATE, "TEST ONLY", None]
        return a

    def payable(self, a, raw=None):
        F미 = {"값": self.PAYABLE, "끝": self.F_DATE, "태그": "DividendsPayableCurrent"}
        # a folder with no `원천_조립.json`: the placement comes from the assumptions file alone
        return self.S._자리붙임(F미, raw or os.path.join(os.path.dirname(os.path.abspath(__file__)), "_no_raw_folder"), a)

    def verdicts(self, F미):
        out = []
        for 결정일, 공시일 in (("2025-12-10", None), (None, "2026-01-29")):
            out.append(self.S.배당판정(결정일, None, "2026-01-27", self.F_DATE, self.T_DATE, F미지급=F미, 총액=self.PAYABLE, 공시일=공시일))
        return out

    def test_moved_to_a_deduction_line_and_matched(self):
        F미 = self.payable(self.assumptions())
        self.assertTrue(F미["자리"]["차감"])
        (ok1, _d, _w), (ok2, _d2, why) = self.verdicts(F미)
        self.assertIs(ok1, False)
        self.assertIsNone(ok2)
        en = self.tr(self.open_cell(why, cut=None))
        self.assertIn("If it was declared before F, it is an F dividend payable (the assumptions file shows the dividends "
                      "payable moved to sheet 13 line 42 valuation-date column (FY2025A) 718,200,000 (account class "
                      "debt-like deduction) (a trace in the source evidence or the source assembly). The amount deducted "
                      "in the bridge, 718,200,000, matches the dividends payable at F (placed by a person): it is deducted "
                      "in the bridge, so it is not entered on line 133); if after F, it is judged for (F, T]", en)
        self.tr(self.open_cell(why))

    def test_moved_but_the_amount_or_the_class_differs(self):
        cases = [(500.0, "부채성차감", "differs from the dividends payable at F, 718,200,000, by 218,200,000 (a shortfall "
                                       "left on a working capital line is not deducted anywhere)"),
                 (900.0, "부채성차감", "by 181,800,000 (check whether the deduction line holds amounts other than the "
                                       "dividends payable)"),
                 (718.2, "운전자본", "(account class working capital, a class the bridge does not deduct)")]
        for value, cls, want in cases:
            F미 = self.payable(self.assumptions(value, cls, other="35"))
            self.assertFalse(F미["자리"]["차감"])
            for ok, _d, why in self.verdicts(F미):
                self.assertIsNone(ok, why)
                en = self.tr(self.open_cell(why, cut=None))
                self.assertIn("the assumptions file shows the dividends payable moved to sheet 13 line 42", en.lower())
                self.assertIn(want, en)
                self.assertIn("Other lines whose source evidence mentions dividends payable: 35 (account class blank, read "
                              "by sheet 9 working capital). A person decides whether to correct the value or the account "
                              "class of the deduction line, or to enter the cash paid for the remaining amount on line 133", en)
                self.assertTrue(self.tr(self.open_cell(why)).endswith("..."))

    def test_no_trace_on_the_deduction_lines(self):
        F미 = self.payable(self.assumptions(0, None, trace=False, other="43"))
        self.assertFalse(F미["자리"]["차감"])
        for ok, _d, why in self.verdicts(F미):
            self.assertIsNone(ok, why)
            en = self.tr(self.open_cell(why, cut=None))
            self.assertIn("The source evidence of sheet 13 lines 42, 52 in the assumptions file shows no trace of moved "
                          "dividends payable either. Other lines whose source evidence mentions dividends payable: 43 "
                          "(account class blank, read by sheet 9 working capital)", en)
            self.tr(self.open_cell(why))

    def test_the_cut_falls_inside_the_other_lines(self):
        F미 = self.payable(self.assumptions(0, None, trace=False, other="43"))
        why = self.verdicts(F미)[0][2]
        start = why.index("다른 행: ") + len("다른 행: ")
        for cut in range(start, len(why)):
            en = self.tr(self.open_cell(why, cut=cut))
            self.assertIn("Reason: Unverifiable: declared 2025-12-10", en)

    def test_xbrl_history_path_carries_the_placement(self):
        for a, want in ((self.assumptions(), ": they are deducted in the bridge, so they are not entered again on line 133 "
                                             "(only a new declaration after F goes on line 133)."),
                        (self.assumptions(500.0), ". Either move that amount to a sheet 13 bridge deduction line (42 or 52) "
                                                  "and leave it off line 133, or, if it stays in working capital, add the "
                                                  "cash paid to line 133 (apart from any new declaration after F; a person "
                                                  "decides).")):
            F미 = self.payable(a)
            why = ("확인 불가: XBRL 에 정기 배당 이력(분기 12 번, 끝 %s)이 있는데 (F, T] 배당 선언을 8-K · 정기보고서에서 찾지 못했다"
                   "(보도자료로만 낼 수 있다). 사람이 회사 발표로 선언일 · 기준일 · 지급일 · 총액을 적는다.%s 추정(참고, 값으로 넣지 않음): "
                   "직전 분기 주당 1.25 USD(CommonStockDividendsPerShareDeclared · 2025-12-31 분기)" % (self.F_DATE, self.S._이력자리글(F미)))
            en = self.tr(self.open_cell(why, cut=None))
            self.assertIn("from the company announcement. The dividends payable at F, 718,200,000 (DividendsPayableCurrent, "
                          "2025-12-31), were declared before F. The assumptions file shows", en)
            self.assertIn(want + " Estimate (reference only, not entered as a value): latest quarter 1.25 USD per share", en)
            self.tr(self.open_cell(why))

    def test_unmatched_close_is_a_judgment(self):
        ko = "[판단] 평가기준일 종가 350(시세 파일 대조 없음(조회처 · 조회일을 근거 첫 칸에 더한다)) · 회차실행.py --종가"
        self.assertTrue(self.tr(ko).startswith("[Judgment] Closing price 350 as entered for the valuation date, not matched "
                                               "to a price file"))
        self.assertTrue(E.UNMATCHED_CLOSE_RE.match(ko))
        self.assertFalse(E.UNMATCHED_CLOSE_RE.match("[판단] 평가기준일 종가 36.07(레터_주가.csv 2026-12-03 종가와 같음)"))


class US8TextTests(unittest.TestCase):
    """Kit text: the non-controlling interest rate (line 220) and the lease pair defaults (lines 47 and 39) that
    공시채움.py fills by rule, as the tool writes them into the assumptions file, and nearby forms of the same notes."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import json  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.F = F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B
        with open(os.path.join(os.path.dirname(E.KIT_SCRIPTS), "가정_예시.json"), encoding="utf-8") as f:
            cls.A0 = json.load(f)

    def tr(self, ko):
        en = E.translate_text(ko, self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def written(self, nci=None, lease=False):
        """The evidence entries the kit tool writes for lines 220, 47 and 39 (`채울것` then `적기`)."""
        import copy  # noqa: PLC0415
        a = copy.deepcopy(self.A0)
        a["시점가정"].pop("220", None)
        a.get("근거", {}).pop("220", None)
        if nci is not None:
            a["원천"]["57"] = {c: nci for c in a["원천"]["57"]}
        if lease:
            a["원천"]["39"] = {c: None for c in a["원천"]["39"]}
            a["원천"]["47"] = {c: None for c in a["원천"]["47"]}
        d = tempfile.mkdtemp()
        try:
            filled = self.F.채울것(a, os.path.join(d, "가정_X.json"))[0]
        finally:
            shutil.rmtree(d, ignore_errors=True)
        self.F.적기(a, filled)
        return a

    def test_default_rate_with_noncontrolling_interest(self):
        a = self.written(nci=2161.0)
        first, _date, third, fourth = a["근거"]["220"]
        self.assertTrue(first.startswith("[기본값] 비지배지분 조정률 1("), first)
        self.assertEqual(self.tr(first), "[Default] Non-controlling interest adjustment rate 1 (100% of book value deducted; "
                                         "sheet 13 line 57 FY2025A 2,161); 공시채움.py")
        self.assertEqual(self.tr(third), "Default; awaiting human review; change the rate if a market value or a multiple "
                                         "for the non-controlling interest is available")
        self.tr(fourth)

    def test_no_noncontrolling_interest(self):
        a = self.written(nci=0.0)
        first, _date, third, _fourth = a["근거"]["220"]
        self.assertEqual(self.tr(first), "[Filing] No non-controlling interest (sheet 13 line 57 is 0); 공시채움.py")
        self.assertEqual(self.tr(third), "blank (no adjustment)")
        self.assertEqual(self.tr("[공시] 비지배지분 없음(13번 57 줄 없음) \u2014 공시채움.py"),
                         "[Filing] No non-controlling interest (no sheet 13 line 57); 공시채움.py")

    def test_nearby_forms_of_the_rate_note(self):
        for ko in ("[기본값] 비지배지분 조정률 1(100% 장부가 차감: 13번 57 9M26A 2,161): 공시채움.py",
                   "[기본값] 비지배지분 조정률 0.5(50% 장부가 차감, 13번 57 FY2025A 12.5) · 공시채움.py",
                   "[기본값] 비지배지분 조정률 1 (100 % 장부가 차감 \u2014 13번 57 4Q26A 2,161) \u2014 공시채움.py"):
            self.assertTrue(self.tr(ko).startswith("[Default] Non-controlling interest adjustment rate "), ko)
        for ko in ("기본값: 사람 확인 대기 · 비지배지분의 시가 · 배수가 있으면 조정률을 바꾼다",
                   "기본값: 사람 확인 대기 · 비지배지분 시가 또는 배수가 있으면 조정률을 바꾼다."):
            self.assertTrue(self.tr(ko).startswith("Default; awaiting human review; change the rate"), ko)
        self.assertEqual(self.tr("비지배지분 장부 2,161(13번 57 9M26A) \u2014 100% 장부가 차감"),
                         "Non-controlling interest book value 2,161 (sheet 13 line 57 9M26A); 100% of book value deducted")
        unknown = "[기본값] 비지배지분 조정률 1(모르는 말 \u2014 13번 57 9M26A 2,161) \u2014 공시채움.py"
        self.assertTrue(E.KO_RE.search(E.IDENT_RE.sub("", E.translate_text(unknown, self.B))))

    def test_lease_pair_defaults(self):
        a = self.written(lease=True)
        got = {k: a["원천근거"][k] for k in ("47", "39")}
        self.assertTrue(got["47"][0].startswith("[기본값] 리스부채(비유동)"), got)
        self.assertTrue(self.tr(got["47"][0]).startswith("[Default] Lease liabilities (non-current) = right-of-use asset book "
                                                         "value (sheet 13 line 19)"))
        self.assertTrue(self.tr(got["47"][2]).startswith("Default; awaiting human review; approximation of the IFRS 16"))
        self.assertTrue(self.tr(got["39"][0]).startswith("[Default] Lease liabilities (current) 0; all of it in non-current"))
        self.assertEqual(self.tr(got["39"][2]), "Default; awaiting human review; split out the current portion from the "
                                                "maturity table in the lease note")

    def test_share_pair_notes(self):
        for ko in ("[공시] 자기주식수 = 발행주식총수(95) \u2212 유통주식수(97) · 공시채움.py",
                   "도구 채움 · 13번 97 = 95 \u2212 96 식의 되풀이(A2 가 발행 · 유통을 주고 자기주식 줄이 없는 서식)",
                   "[공시] 발행주식총수 = 보고서 표지 유통주식수(97) · 공시채움.py",
                   "도구 채움 · 그 기준일에는 표지 유통주식수뿐이다(10-Q · 분기 표지): 자기주식 0 으로(96)",
                   "[공시] 자기주식수 0: 표지 유통주식수를 발행으로 둠 · 공시채움.py",
                   "도구 채움 · 표지에는 자기주식 줄이 없다"):
            self.tr(ko)

    def test_every_form_of_the_kit_rate_template(self):
        """The kit builds the line 220 notes from one template (`공시채움.비지배틀`) and gives their patterns
        (`공시채움.비지배근거꼴`). Every note the template can write, with and without the dash removed, fits the kit
        pattern and translates with no Korean left."""
        T, P = self.F.비지배틀, self.F.비지배근거꼴()
        for g in (lambda x: x, self.F.대시빼기):
            for col in ("9M26A", "FY2025A", "1H26A", "4Q27E"):
                for v in ("2,161", "12", "1,234,567"):
                    ko = g(T["기본"]["근거"][0] % (col, v, "공시채움.py"))
                    self.assertTrue(re.fullmatch(P["기본"][0], ko), ko)
                    self.assertEqual(self.tr(ko), "[Default] Non-controlling interest adjustment rate 1 (100%% of book value "
                                                  "deducted; sheet 13 line 57 %s %s); 공시채움.py" % (col, v))
                    self.assertEqual(self.tr(g(T["기본"]["출처"] % (v, col))),
                                     "Non-controlling interest book value %s (sheet 13 line 57 %s); 100%% of book value "
                                     "deducted" % (v, col))
            for v, en in (("0", "sheet 13 line 57 is 0"), ("줄 없음", "no sheet 13 line 57")):
                ko = g(T["없음"]["근거"][0] % (v, "공시채움.py"))
                self.assertTrue(re.fullmatch(P["없음"][0], ko), ko)
                self.assertEqual(self.tr(ko), "[Filing] No non-controlling interest (%s); 공시채움.py" % en)
                self.tr(g(T["없음"]["출처"] % v))
            for k in ("기본", "없음"):
                for i in (2, 3):
                    ko = g(T[k]["근거"][i])
                    self.assertTrue(re.fullmatch(P[k][i], ko), ko)
                    self.tr(ko)


class Sync43TextTests(unittest.TestCase):
    """Kit text: the placement head that 사이자본거래.자리머리 puts first in the line 133 blank reason (one form per state),
    alone, before other reasons, and cut at the 300-character limit of the evidence cell; the US prior-year source name of
    the remaining-period step."""

    F_DATE = "2025-12-31"

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 사이자본거래 as S  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.S, cls.F = S, F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def open_cell(self, reason, cut=300):
        return "확인 불가: 빈칸(엔진은 0 으로 읽는다). 닫는 길: %s. 까닭: %s" % (self.S.닫는길("133", "FY2025A"), reason.strip()[:cut])

    def payable(self, state=None, rows=(), out=None, seen=True, value=718200000.0):
        p = {"값": value, "끝": self.F_DATE, "태그": "DividendsPayableCurrent"}
        if state is not None:
            p["자리"] = {"상태": state, "행들": list(rows), "빠짐": out, "가정봄": seen}
        return p

    CASES = [
        (None, {}, 'Placement of the dividends payable "unknown": the dividends payable on the F balance sheet were not read'),
        ("x", {"value": 0.0}, 'Placement of the dividends payable "no balance at F": the F balance sheet carries no dividends '
                              'payable (DividendsPayableCurrent or DividendsPayableCurrentAndNoncurrent absent at F or 0)'),
        ("차감 행에 있음", {"rows": (42,)}, 'Placement of the dividends payable "on a deduction line": the dividends payable at '
                                       'F, 718,200,000 (DividendsPayableCurrent, 2025-12-31), are deducted in the bridge on '
                                       'sheet 13 line 42. They are not entered again on line 133'),
        ("모자람", {"rows": (42, 52), "out": 500000000.0}, 'the amount deducted in the bridge on sheet 13 lines 42 and 52 is '
                                                          '500,000,000, and the remaining 218,200,000 may not be deducted'),
        ("넘침", {"rows": (42,), "out": 900000000.0}, 'is 900,000,000, above the dividends payable at F, 718,200,000 '
                                                     '(DividendsPayableCurrent, 2025-12-31) by 181,800,000. A person checks'),
        ("차감 행 밖", {"rows": (35,)}, 'sit on sheet 13 line 35 (outside the deduction lines 42 and 52). If they stay in '
                                     'working capital'),
        ("흔적 없음", {}, 'are not on a sheet 13 deduction line (42, 52; source assembly tags and the assumptions source '
                         'evidence). If they stay in working capital, they are not deducted anywhere. A person decides'),
        ("흔적 없음", {"seen": False}, "(42, 52; source assembly tags). If they stay"),
        ("모름", {}, ": the sheet 13 line that carries them was not checked. A person decides"),
    ]

    def head(self, state, kw):
        if state is None:
            return self.S.자리머리(None)
        kw = dict(kw)
        value = kw.pop("value", 718200000.0)
        return self.S.자리머리(self.payable(state, value=value, **kw))

    def test_every_placement_state(self):
        for state, kw, want in self.CASES:
            ko = self.head(state, kw)
            self.assertTrue(ko.startswith("미지급배당 자리 「"), ko)
            self.assertIn(want, self.tr(self.open_cell(ko, cut=None)))
            self.assertEqual(E._tr_captx_reasons(ko).count("Placement of the dividends payable"), 1)

    def test_head_before_other_reasons_and_cut(self):
        other = ("0000000000-26-000001 확인 불가: XBRL 에 정기 배당 이력(분기 8 번, 끝 2025-12-31)이 있는데 (F, T] 배당 선언을 "
                 "8-K · 정기보고서에서 찾지 못했다(보도자료로만 낼 수 있다). 사람이 회사 발표로 선언일 · 기준일 · 지급일 · 총액을 적는다.")
        for state, kw, want in self.CASES:
            reasons = self.head(state, kw) + " / " + other
            full = self.tr(self.open_cell(reasons, cut=None))
            self.assertIn(want, full)
            self.assertIn(" / 0000000000-26-000001 Unverifiable: XBRL shows a regular dividend history", full)
            # the evidence cell keeps 300 characters: the head survives and the cut reason ends with "..."
            cut = self.tr(self.open_cell(reasons))
            self.assertIn(want[:60], cut)
            # the head is always shorter than 300 characters, so a cut falls in a later reason
            self.assertLess(len(self.head(state, kw)), 300)
            self.assertIn(want[:60], self.tr(self.open_cell(reasons, cut=len(self.head(state, kw)) + 40)))

    def test_head_from_the_kit_sum(self):
        out = self.S.줄합계({"사건": [], "국가": "US", "F미지급배당": self.payable("차감 행에 있음", (42,)),
                            "확인불가": [{"접수번호": "0000000000-26-000001", "종류": "배당", "까닭": "확인 불가: 시험"}]})
        why = out["빈칸까닭"]["133"]
        self.assertTrue(why.startswith("미지급배당 자리 「차감 행에 있음」"), why)

    def test_us_prior_year_source(self):
        ko = "A2 원천_조립.json 전년동기.원천.62(10-Q 전년 같은 기간 누계 · SEC XBRL companyfacts) ÷ 환산배율 1e+06"
        self.assertEqual(self.tr(ko), "A2 원천_조립.json prior-year same period line 62 (10-Q prior-year year-to-date, SEC XBRL "
                                      "companyfacts) / conversion factor 1e+06")
        self.assertEqual(self.tr("10-Q 전년 같은 기간 누계 · SEC XBRL companyfacts"),
                         "10-Q prior-year year-to-date, SEC XBRL companyfacts")


class US9ShareJoinTests(unittest.TestCase):
    """Kit text: 공시채움 ⑤-1 appends the A2 share count evidence to the author's own earlier evidence of lines 95 and 96
    (`<old text> / FY2024A: [공시] 발행주식총수: ...`); the export translates every appended piece."""

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 공시채움 as F  # noqa: PLC0415
        cls.F = F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(ko, self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def written(self, old):
        """The evidence the kit writes on lines 95 and 96 (`주식수옮길것` then `적기`) over the author's evidence `old`."""
        import datetime  # noqa: PLC0415
        import types  # noqa: PLC0415
        cols = {"FY2024A": "2024-06-30", "FY2025A": "2025-06-30", "1Q27A": "2026-09-30"}
        a2 = {"잔액일": list(cols.values()),
              "원천": {"95": [4009200000.0] * 3, "96": [1652200000.0, 1667300000.0, 1691416857.0],
                      "97": [2357000000.0, 2341900000.0, 2317783143.0]},
              "태그": {"95": ["us-gaap:CommonStockSharesIssued(재무상태표)"], "96": ["us-gaap:TreasuryStockCommonShares(재무상태표)"],
                     "97": ["dei:EntityCommonStockSharesOutstanding(보고서 표지)"]}}
        a = {"원천": {"95": {}, "96": {}}, "원천근거": {"95": list(old), "96": list(old)}}
        열들 = {c: types.SimpleNamespace(종료일=datetime.date.fromisoformat(d)) for c, d in cols.items()}
        filled, _ = self.F.주식수옮길것(a, a2, list(cols), 열들, "2026-09-30")
        self.assertTrue(filled)
        self.F.적기(a, filled)
        return a["원천근거"]

    def test_appended_to_author_text(self):
        ev = self.written(["[Filing] TEST ONLY: not disclosed / not used", "2026-09-30", "TEST ONLY", None])
        first, third = ev["95"][0], ev["95"][2]
        self.assertIn(" / FY2024A: [공시] 발행주식총수: ", first)
        self.assertIn(" / FY2024A: 도구 채움 · 사람 확인", third)
        en = self.tr(first)
        self.assertTrue(en.startswith("[Filing] TEST ONLY: not disclosed / not used / FY2024A: [Filing] Total shares issued: "
                                      "A2 source table (sec_원천.py) us-gaap:CommonStockSharesIssued (balance sheet)"), en)
        self.assertTrue(self.tr(third).startswith("TEST ONLY / FY2024A: Auto-populated; for human review; unit: shares"))
        self.assertIn("[Filing] Treasury shares: ", self.tr(ev["96"][0]))

    def test_author_text_with_korean_stays_listed(self):
        # the author's own Korean is not translated; the appended kit pieces still are
        ev = self.written(["[공시] 저자가 적은 우선주 메모", "2026-09-30", "검토 중", None])
        en = E.translate_text(ev["95"][0], self.B)
        self.assertIn(" / FY2024A: [Filing] Total shares issued: ", en)
        self.assertIn("저자가 적은 우선주 메모", en)

    def test_unrelated_slash_text_is_not_taken(self):
        self.assertIsNone(E._tr_share_joined("[Filing] a / FY2024A: [공시] 다른 글", self.B))


class US9LetterCallTests(unittest.TestCase):
    """build_en_letter: the earnings call line from `_raw/IR묶음.json`. A no-call record or a summary is
    "transcript not read", and a no-call record is checked against the saved release text."""

    @classmethod
    def setUpClass(cls):
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "_raw", "IR", "2026-09-30"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _ir(self, calls, release=None, read=True):
        import json  # noqa: PLC0415
        rel = "_raw/IR/2026-09-30/이번_20261104_ex991.htm"
        if release is not None:
            with open(os.path.join(self.tmp, *rel.split("/")) + ".txt", "w", encoding="utf-8") as f:
                f.write(release)
        doc = {"형식": "IR묶음/1", "시장": "US", "콜전사": calls,
               "실적묶음": [{"분기": "이번", "양식": "8-K", "제출일": "2026-11-04", "accession": "0000000000-26-000001",
                          "첨부": [{"파일": rel, "형식": "EX-99.1"}]}],
               "읽음": [{"누가": "본선", "메모": "x"}] if read else []}
        with open(os.path.join(self.tmp, "_raw", "IR묶음.json"), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False)
        text = "\n".join(self.L._status_lines({"메타": {}}, self.tmp))
        self.assertFalse(self.L.KO_RE.search(text), text)
        return text

    def test_no_record(self):
        self.assertIn("earnings call transcript not read (no earnings material record",
                      "\n".join(self.L._status_lines({"메타": {}}, self.tmp)))
        self.assertIn("earnings call transcript not read (none recorded", self._ir([]))

    def test_no_call_record_against_the_release(self):
        calls = [{"분기": "이번", "상태": "해당없음", "까닭": "The company held no call this quarter per its IR calendar"}]
        text = self._ir(calls, "The Company will broadcast its investor earnings conference call live at 8:00 a.m.")
        self.assertIn("earnings call transcript not read. Self-check 63 was closed with a record that the company held no call", text)
        self.assertIn('(reason given: "The company held no call this quarter per its IR calendar")', text)
        self.assertIn('The saved earnings release (EX-99.1 8-K 0000000000-26-000001 filed 2026-11-04) mentions a '
                      '"conference call", so that record conflicts with the filing', text)
        text = self._ir([{"분기": "이번", "상태": "해당없음", "까닭": "콜이 없는 회사다(IR 일정 확인)"}], "Quarterly results.", read=False)
        self.assertIn("(the reason is recorded in the IR bundle record, not in English)", text)
        self.assertNotIn("conflicts", text)
        self.assertIn("The earnings material is not marked as read either.", text)

    def test_summary_and_full_transcript(self):
        self.assertIn("earnings call transcript not read in full",
                      self._ir([{"분기": "이번", "상태": "요약", "까닭": "글자 5000 < 12000"}]))
        text = self._ir([{"분기": "이번", "상태": "전문", "출처": "https://example.com/call"}])
        self.assertIn("transcript read in full (https://example.com/call).", text)
        self.assertNotIn("not read", text)


class Sync44TextTests(unittest.TestCase):
    """Kit text: the preferred dividend reasons that 사이자본거래 puts in the line 133 blank reason
    (built here by the kit), cut by the evidence cell, and the line 65 note for an R&D tag taken out of SG&A."""

    F_DATE, T_DATE = "2026-09-30", "2026-12-04"
    ROW = {"rcept_no": "0000080424-26-000214", "rcept_dt": "2026-10-14", "report_nm": "8-K"}
    HIST = {"태그": "DividendsPreferredStock", "최근값": 72000000.0, "최근끝": "2026-09-30", "분기수": 5}
    HISTORY_ONLY = ("확인 불가: 우선주 배당. XBRL DividendsPreferredStock 에 우선주 배당 분기 이력(분기 5번, 직전 분기 72,000,000 USD, "
                    "끝 2026-09-30)이 있는데 (F, T] 배당 선언 문장에서 우선주 몫을 읽지 못했다(8-K · 정기보고서). 사람이 회사 발표로 "
                    "우선주 배당의 선언일 · 기준일 · 지급일 · 총액을 본다. 엔진은 우선주 배당을 따로 빼지 않는다(이월 다리는 131 · 132 · 133 만 "
                    "본다). 가치조정.우선주 「지분동등」 이면 133 에 더하고, 「시가차감」 · 「부채성」 · 「없음」 이면 98 · 이자부부채가 이 배당을 "
                    "품는지 보고 사람이 정한다(지금 갈래: 모름). 직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다")

    @classmethod
    def setUpClass(cls):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 사이자본거래 as S  # noqa: PLC0415
        import 공시채움 as F  # noqa: PLC0415
        cls.S, cls.F = S, F
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def tr(self, ko):
        en = E.translate_text(self.F.대시빼기(ko), self.B)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        return en

    def reason(self, kind="함께", verdict=None, hist=True, branch="지분동등"):
        d = {"주당": 1.0885, "문장": "x", "우선주": kind, "지급일": "2026-11-14", "기준일": "2026-10-23", "결정일": "2026-10-13"}
        verdict = verdict or (True, "2026-10-23", "(F, T] 결정 2026-10-13 · 배당기준일 2026-10-23 ≤ T: T 주가는 배당락 뒤다(뺀다)")
        s = self.S._우선주배당사건(d, self.ROW, self.F_DATE, self.T_DATE, verdict, self.HIST if hist else None, branch)
        return s["확인상태"]

    def test_preferred_dividend_from_the_kit(self):
        for kind in ("함께", "만"):
            for hist in (True, False):
                for branch in ("지분동등", "시가차감", "부채성", "없음", None):
                    ko = self.reason(kind, hist=hist, branch=branch)
                    en = E._tr_captx_reasons(ko)
                    self.assertIsNotNone(en, ko)
                    self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
                    self.assertTrue(en.startswith("Unverifiable: preferred dividend. The same declaration sentence"), en)
                    self.assertIn("Date verdict: (F, T] declaration 2026-10-13; record date 2026-10-23 on or before T", en)
                    self.assertIn("current branch: %s)" % {"지분동등": "equity-equivalent", "시가차감": "market-value deduction",
                                                           "부채성": "debt-like", "없음": "none", None: "unknown"}[branch], en)
                    self.assertIn("XBRL DividendsPreferredStock latest quarter 72,000,000 USD" if hist
                                  else "no quarterly preferred dividend history in XBRL", en)
                    self.assertIn("only the common share amount was added" if kind == "함께" else "not a common dividend", en)

    def test_preferred_dividend_with_an_unsettled_verdict(self):
        for pay in ("2026-12-20", None):
            v = self.S._T판정(None, pay, self.T_DATE, "(F, T] 결정 2026-10-13", True)
            self.assertIsNone(v[0])
            en = E._tr_captx_reasons(self.reason(verdict=v))
            self.assertIsNotNone(en)
            self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
            self.assertIn("read from the original", en)

    def test_preferred_history_only(self):
        with open(os.path.join(E.KIT_SCRIPTS, "사이자본거래.py"), encoding="utf-8") as f:
            text = f.read()
        # an optional short history mark follows the last date ("끝 %s%s)")
        for frag in ("에 우선주 배당 분기 이력(분기 %d번, 직전 분기 %s USD, 끝 %s%s)이 있는데 (F, T] 배당 선언 문장에서 우선주 몫을 ",
                     "이 배당을 품는지 보고 사람이 정한다(지금 갈래: %s). 직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다"):
            self.assertIn(frag, text)
        en = E._tr_captx_reasons(" " + self.HISTORY_ONLY)
        self.assertIsNotNone(en)
        self.assertIn("shows a quarterly preferred dividend history (5 quarters, latest quarter 72,000,000 USD, last "
                      "2026-09-30)", en)
        self.assertTrue(en.endswith("(current branch: unknown). The latest quarter amount is an estimate for reference only "
                                    "and is not entered as a value"), en)

    def test_cut_preferred_reason_in_the_evidence_cell(self):
        head = self.S.자리머리({"값": 718200000.0, "끝": self.F_DATE, "태그": "DividendsPayableCurrent",
                              "자리": {"상태": "차감 행에 있음", "행들": [42], "빠짐": None, "가정봄": True}})
        reasons = head + " / " + self.ROW["rcept_no"] + " " + self.reason()
        # 공시채움 ⑦: a filled line keeps 160 characters, an open line 300; cut at each word boundary as well
        for n in [160, 300] + list(range(len(head) + 3, len(head) + 30)) + [i for i in range(len(head) + 30, len(reasons))
                                                                               if reasons[i] == " "]:
            en = self.tr("도구 채움 · 원문 표 1건 · 일부 확인 불가: " + reasons[:n])
            self.assertIn("partly unverifiable: ", en)
            if n > len(head) + 30:
                self.assertIn(" / 0000080424-26-000214 ", en)
            if n > len(head) + 60:
                self.assertIn(" / 0000080424-26-000214 Unverifiable: preferred dividend", en)

    def test_cut_inside_the_next_accession_number(self):
        # the 160-character cut of a filled line 133 ended at "0000080424-26-00" after the placement head
        ko = ("도구 채움 · 원문 표 1건 · 일부 확인 불가: 미지급배당 자리 「F 잔액 없음」: F 재무상태표에 미지급배당이 없다(DividendsPayableCurrent/"
              "DividendsPayableCurrentAndNoncurrent 가 F 에 없거나 0). 133 에는 F 뒤 선언 몫의 지급 현금만 적는다 / 0000080424-26-00")
        en = self.tr(ko)
        self.assertTrue(en.endswith("Line 133 takes only the cash paid for dividends declared after F / 0000080424-26-00..."), en)

    def test_line_65_note_with_rd_inside_sga(self):
        with open(os.path.join(E.KIT_SCRIPTS, "sec_원천.py"), encoding="utf-8") as f:
            self.assertIn('"- %s(SG&A 안)"', f.read())
        en = self.tr("us-gaap:SellingGeneralAndAdministrativeExpense,보정: 합산 + OtherSellingGeneralAndAdministrativeExpense "
                     "- ResearchAndDevelopmentExpense(SG&A 안)(잔여와 일치)")
        self.assertIn("adjusted: sum + OtherSellingGeneralAndAdministrativeExpense - ResearchAndDevelopmentExpense (inside "
                      "SG&A) (matches the residual)", en)


class Sync45TextTests(unittest.TestCase):
    """Newer kit text: the line 133 evidence cell with the reason before the way to close, 424B offerings
    told apart by the cover, and a preferred dividend XBRL history shorter than the regular threshold."""

    F_DATE, T_DATE, ROW, HIST = Sync44TextTests.F_DATE, Sync44TextTests.T_DATE, Sync44TextTests.ROW, Sync44TextTests.HIST
    HISTORY_ONLY = Sync44TextTests.HISTORY_ONLY
    setUpClass = classmethod(Sync44TextTests.setUpClass.__func__)
    tr = Sync44TextTests.tr
    reason = Sync44TextTests.reason

    COVER_TEXT = ("Prospectus Supplement (To Prospectus dated May 1, 2026) 19,250,000 Depositary Shares Each Representing "
                  "a 1/20th Interest in a Share of 6.25% Mandatory Convertible Preferred Stock")

    def kit_text(self, name):
        with open(os.path.join(E.KIT_SCRIPTS, name), encoding="utf-8") as f:
            return f.read()

    def open_cell(self, reasons, line="133"):
        return "확인 불가: 빈칸(엔진은 0 으로 읽는다). 까닭: %s. 닫는 길: %s" % (reasons.strip()[:300], self.S.닫는길(line, "C"))

    def test_reason_first_cell_from_the_kit_template(self):
        self.assertIn('"확인 불가: 빈칸(엔진은 0 으로 읽는다). 까닭: %s. 닫는 길: %s" % (까닭[:300], 사.닫는길(번호, 열))',
                      self.kit_text("공시채움.py"))
        for reasons in (self.ROW["rcept_no"] + " " + self.reason(), " " + self.HISTORY_ONLY, ""):
            en = self.tr(self.open_cell(reasons))
            self.assertTrue(en.startswith("Unverifiable: left blank (the engine reads a blank as 0). Reason: "), en)
            self.assertIn(". To close: enter the value from the company announcement or the next 10-Q", en)
            if len(reasons.strip()) > 300:
                self.assertIn(")... To close: ", en)
                self.assertNotIn("....", en)

    def test_both_orders_give_the_same_parts(self):
        reasons = " " + self.HISTORY_ONLY[:200]
        old = "확인 불가: 빈칸(엔진은 0 으로 읽는다). 닫는 길: %s. 까닭: %s" % (self.S.닫는길("133", "C"), reasons.strip())
        en_old, en_new = self.tr(old), self.tr(self.open_cell(reasons))
        why, how = en_new.split("Reason: ", 1)[1].split(" To close: ", 1)
        self.assertIn("To close: " + how + ". Reason: " + why.rstrip("."), en_old)

    def test_424b_cover_reasons(self):
        text = self.kit_text("사이자본거래.py")
        eq = "확인 불가: %s 표지가 지분 · 전환 증권(%s%s)을 판다(납입이 (F, T] 면 131 · 134 에 닿는다): 「%s」"
        unk = "확인 불가: %s 표지에서 증권 종류(사채 · 지분)를 가리지 못했다. 사람이 보고 131 · 134 를 적는다: 「%s」"
        debt = "참고(사람이 볼 사건: %s 사채 공모(표지 증권 %s%s). 현금과 부채가 함께 늘어 13번 131~135 에 닿지 않는다): 「%s」"
        for t in (eq, unk, debt):
            self.assertIn(t, text)
        for cur in ("", " · 통화 $", " · 통화 C$ €"):
            en = E._tr_captx_reasons("0001193125-26-467927 " + eq % ("424B5", "Depositary Shares", cur, self.COVER_TEXT))
            self.assertIsNotNone(en)
            self.assertTrue(en.startswith("0001193125-26-467927 Unverifiable: the cover of the 424B5 offering document offers "
                                          "equity or convertible securities (Depositary Shares"), en)
            if cur:
                self.assertIn("; currency " + cur.split("통화 ")[1] + ") (if it settled", en)
            self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        en = E._tr_captx_reasons("0001193125-26-467927 " + unk % ("424B2", self.COVER_TEXT[-120:]))
        self.assertIn("424B2 offering document does not show the kind of security (debt or equity)", en)
        # cut inside the security or the quote
        cell = eq % ("424B5", "Depositary Shares", " · 통화 $", self.COVER_TEXT)
        for n in range(len("확인 불가: 424B5 표지가 지분 · 전환 증권(") + 3, len(cell), 7):
            en = E._tr_captx_reasons("0001193125-26-467927 " + cell[:n])
            self.assertIsNotNone(en, cell[:n])
            self.assertTrue(en.endswith("..."), en)
            self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        for cur in ("", " · 통화 C$"):
            en = self.tr(debt % ("424B2", "Notes", cur, "C$1,000,000,000 4.10% Senior Notes due 2031"))
            self.assertTrue(en.startswith("Reference (an event for a person to review: 424B2 debt offering (cover security "
                                          "Notes"), en)
        en = self.tr("참고(사람이 볼 사건: 424B2 사채 공모. 현금과 부채가 함께 늘어 13번 131~135 에 닿지 않는다): 「4.10% Senior Notes」")
        self.assertIn("424B2 debt offering. Cash and debt rise together", en)

    def test_short_preferred_history(self):
        short = dict(self.HIST, 분기수=1, 짧음=True)
        ref = self.S._우선이력글(short)
        self.assertIn("정기 문턱", ref)
        d = {"주당": 1.0885, "문장": "x", "우선주": "함께", "지급일": "2026-11-14", "기준일": "2026-10-23", "결정일": "2026-10-13"}
        verdict = (True, "2026-10-23", "(F, T] 결정 2026-10-13 · 배당기준일 2026-10-23 ≤ T: T 주가는 배당락 뒤다(뺀다)")
        ko = self.S._우선주배당사건(d, self.ROW, self.F_DATE, self.T_DATE, verdict, short, "지분동등")["확인상태"]
        en = E._tr_captx_reasons(ko)
        self.assertIsNotNone(en, ko)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        self.assertIn("(quarter ended 2026-09-30, 1 quarters; fewer than the regular threshold of 3 quarters: the preferred "
                      "stock may be newly issued)", en)
        ko = self.HISTORY_ONLY.replace("끝 2026-09-30)이", "끝 2026-09-30, 정기 문턱 3 분기 미만)이").replace("분기 5번", "분기 1번")
        en = E._tr_captx_reasons(" " + ko)
        self.assertIsNotNone(en)
        self.assertIn("(1 quarters, latest quarter 72,000,000 USD, last 2026-09-30; fewer than the regular threshold of 3 "
                      "quarters), but no preferred amount", en)


class Sync44LetterCallTests(US9LetterCallTests):
    """The Letter earnings call line reads the kit's IR state first (IR묶음): a call recorded as held with
    no transcript, call sentences stored on the exhibits, the kit's call sentence rule (a call word with an event word
    and no negation), and a no-call reason that itself names a call."""

    def test_call_held_transcript_not_read(self):
        calls = [{"분기": "이번", "상태": "해당없음", "까닭": "The transcript is not available from any source we can reach",
                  "콜있음": True, "콜근거": [{"출처": "이번_20261104_ex991.htm",
                                         "문장": "The company will host a conference call today at 8:30 a.m. ET."}]}]
        text = self._ir(calls)
        self.assertIn("earnings call held but the transcript was not read (recorded as call held, transcript not read; "
                      'reason given: "The transcript is not available from any source we can reach").', text)
        self.assertIn('The filing says: "The company will host a conference call today at 8:30 a.m. ET." (EX-99.1 8-K '
                      '0000000000-26-000001 filed 2026-11-04).', text)
        self.assertNotIn("held no call", text)

    def test_stored_call_sentences_come_first(self):
        import json  # noqa: PLC0415
        calls = [{"분기": "이번", "상태": "해당없음", "까닭": "The company held no call this quarter per its IR calendar"}]
        self._ir(calls)
        p = os.path.join(self.tmp, "_raw", "IR묶음.json")
        with open(p, encoding="utf-8") as f:
            doc = json.load(f)
        doc["실적묶음"][0]["첨부"][0]["콜문장"] = ["Management will hold an earnings call at 9:00 a.m. ET."]
        with open(p, "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False)
        text = "\n".join(self.L._status_lines({"메타": {}}, self.tmp))
        self.assertIn('mentions an "earnings call", so that record conflicts with the filing', text)

    def test_kit_call_rule(self):
        calls = [{"분기": "이번", "상태": "해당없음", "까닭": "The company held no call this quarter per its IR calendar"}]
        text = self._ir(calls, "Dates of future investor conferences and earnings calls are posted on the website.")
        self.assertNotIn("conflicts", text)
        text = self._ir(calls, "There will be no conference call this quarter.")
        self.assertNotIn("conflicts", text)

    def test_reason_that_names_a_call(self):
        calls = [{"분기": "이번", "상태": "해당없음",
                  "까닭": "TEST ONLY: placeholder for this test run with filings only; the company holds a quarterly earnings call"}]
        text = self._ir(calls, "Quarterly results.")
        self.assertIn('The no-call reason itself mentions an "earnings call", so that record conflicts with its own reason.', text)


class US11LetterPeriodTests(unittest.TestCase):
    """build_en_letter: the fiscal year name map, 53-week reported years and an acquisition inside
    the year-to-date column, each only when the kit's outputs carry it."""

    @classmethod
    def setUpClass(cls):
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "_raw"))
        self.P = {"재무기준일": "2026-11-01", "열": ["FY2024A", "FY2025A", "FY2026A", "9M27A", "4Q27E", "FY2028E", "FY2029E",
                                                "FY2030E", "FY2031E", "TV"],
                  "자리": {"FY실적.끝": "FY2026A", "누계": "9M27A"},
                  "묶음": {"FY실적": ["FY2024A", "FY2025A", "FY2026A"]},
                  "속성": {"FY2024A": {"실제종료일": "2024-01-28"}, "FY2025A": {"실제종료일": "2025-02-02"},
                         "FY2026A": {"실제종료일": "2026-02-01"}, "9M27A": {"시작일": "2026-02-01"}}}

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _put(self, rel, doc):
        import json  # noqa: PLC0415
        with open(os.path.join(self.tmp, rel), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False)

    def _lines(self):
        return "\n".join(self.L._period_lines({}, self.P, self.tmp, "백만달러", "USD mn"))

    def test_nothing_without_kit_outputs(self):
        self.assertEqual(self._lines(), "")
        self._put("_raw/원천_조립.json", {"회계연도이름차": None, "오십삼주": None})
        self.assertEqual(self._lines(), "")

    def test_fiscal_names_and_53_weeks(self):
        self._put("_raw/원천_조립.json", {
            "회계연도이름차": 1,
            "오십삼주": {"이력": ["2023-01-29", "2024-01-28", "2025-02-02", "2026-02-01"], "규칙": ["가까움"],
                      "53주": {"가까움": [{"회계연도": "FY2030", "끝": "2030-02-03"}]}}})
        text = self._lines()
        self.assertIn("`FY2026A` is the company's fiscal 2025, and `9M27A` falls in the company's fiscal 2026", text)
        self.assertIn('"fiscal 2025" refers to the `FY2026A` column', text)
        self.assertIn("reported year `FY2025A` (ended 2025-02-02) had 53 weeks", text)
        self.assertNotIn("`FY2024A` (ended", text)
        self.assertIn("`FY2030E` (ends 2030-02-03) will have 53 weeks", text)
        self.assertIsNone(re.search(r"[가-힣]", text))

    def test_acquisition_cash_in_the_year_to_date_column(self):
        fact = lambda s, e, v, form="10-Q": {"start": s, "end": e, "val": v, "form": form, "fy": 2026, "fp": "Q3",  # noqa: E731
                                             "accn": "0000000000-26-000001", "filed": "2026-11-25"}
        self._put("_raw/companyfacts.json", {"facts": {"us-gaap": {"PaymentsToAcquireBusinessesNetOfCashAcquired": {"units": {"USD": [
            fact("2025-02-03", "2026-02-01", 5410000000, "10-K"), fact("2026-02-02", "2026-08-02", 1333000000),
            fact("2026-02-02", "2026-11-01", 1813000000)]}}}}})
        text = self._lines()
        self.assertIn("**Acquisition inside `9M27A`**: cash paid for business combinations in the year-to-date period is "
                      "1,813.0 USD mn (10-Q tag PaymentsToAcquireBusinessesNetOfCashAcquired, 2026-02-02 to 2026-11-01)", text)
        self.assertIn("does not list this column", text)
        self._put("_raw/거친바퀴.json", {"편입크기": [{"해": 2027, "열": "9M27A", "글": "x"}]})
        self.assertIn("acquisition check lists this column", self._lines())
        self.P["자리"]["누계"] = "FY2026A"
        self.assertEqual(self._lines(), "")

    def test_year_to_date_candidate_from_the_source_assembly(self):
        cand = {"열": "9M27A", "기간": ["2026-02-02", "2026-11-01"], "태그": "PaymentsToAcquireBusinessesNetOfCashAcquired",
                "값": 1813000000.0, "전년매출몫": 0.011}
        self._put("_raw/원천_조립.json", {"사업결합": {"해": {}, "기준일누계": cand},
                                       "물음": [{"번호": None, "종류": "원천", "편입후보": True}]})
        text = self._lines()
        self.assertIn("is 1,813.0 USD mn (filing tag PaymentsToAcquireBusinessesNetOfCashAcquired, 2026-02-02 to 2026-11-01)", text)
        self.assertIn("marks this column as an acquisition candidate (a source note and a source question, 1.10% of the last "
                      "full year's revenue) but does not size it", text)
        self.assertNotIn("does not list this column", text)
        self._put("_raw/원천_조립.json", {"사업결합": {"해": {}, "기준일누계": dict(cand, 전년매출몫=0.0005)}, "물음": []})
        self.assertIn("(a source note, 0.05% of the last full year's revenue)", self._lines())
        self._put("_raw/거친바퀴.json", {"편입크기": [{"해": 2027, "열": "9M27A", "글": "x"}]})
        self.assertIn("acquisition check lists this column", self._lines())
        self._put("_raw/거친바퀴.json", {})
        self._put("_raw/원천_조립.json", {"사업결합": {"해": {}, "기준일누계": dict(cand, 열="G")}})
        self.assertIn("marks this column as an acquisition candidate (a source note, 1.10%", self._lines())
        self._put("_raw/원천_조립.json", {"사업결합": {"해": {}, "기준일누계": dict(cand, 열="G",
                                                                       기간=["2026-05-04", "2026-11-01"])}})
        self.assertEqual(self._lines(), "")
        self.assertIsNone(re.search(r"[가-힣]", text))


class Sync46TextTests(unittest.TestCase):
    """Newer kit text in the line 131 to 135 evidence cells: an ATM equity sales program and the last
    repurchase table row before F put first in the basis, and the preferred dividend history piece of line 133."""

    setUpClass = classmethod(Sync44TextTests.setUpClass.__func__)
    tr = Sync44TextTests.tr

    ISSUE = ("확인 불가: 주식 보상 행사 · ESPP · 자기주식 재발행%s 같은 주식 발행이 (F, T] 에도 이어졌을 수 있는데 금액 · 주식수를 공시에서 "
             "세우지 못했다. 근거: %s. 사람이 다음 10-Q 현금흐름표 · 자본변동표(또는 Form 4)로 131 · 134 를 적는다(현금 없는 RSU 가득은 "
             "134 만, 직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)")
    BUY = ("확인 불가: 자기주식 매입이 (F, T] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 못했다. 근거: %s. "
           "사람이 회사 발표 · 다음 10-Q Part II Item 2 월별 매입 표로 132 · 135 를 적는다(직전 분기 값은 추정 참고일 뿐 값으로 넣지 않는다)")
    ATM = ("발행 사건 후보 ATM(at-the-market) 지분 판매 프로그램(10-Q 0001652044-26-000123, 남은 한도 27,600,000,000 USD · "
           "2026-09-30 기준): 「issued 12 million shares for net proceeds of $12.3 billion」")
    TABLE = ("10-Q 0001628280-26-067844 매입 표 F 직전 줄 「August 29, 2026 through October 2, 2026 1,110,655 87.94 1,110,145」"
             " · XBRL 누계 PaymentsForRepurchaseOfCommonStock 2026-01-01 ~ 2026-10-02 900,000,000 USD")
    XBRL_ISSUE = "XBRL ProceedsFromStockOptionsExercised 분기 유입 8번(끝 2026-09-30, 직전 분기 120,000,000 USD)"

    def kit_text(self):
        with open(os.path.join(E.KIT_SCRIPTS, "사이자본거래.py"), encoding="utf-8") as f:
            return f.read()

    def test_kit_forms(self):
        text = self.kit_text()
        self.assertIn('"발행 사건 후보 ATM(at-the-market) 지분 판매 프로그램(%s %s%s)%s"', text)
        self.assertIn('", 남은 한도 %s USD%s" % (_글수(a["남은"]), " · %s 기준"', text)
        self.assertIn('"%s %s 매입 표 F 직전 줄 「%s」%s"', text)
        self.assertIn('" · XBRL 누계 %s %s ~ %s %s USD"', text)
        self.assertIn('" · ATM 판매" if ATM else ""', text)

    def test_atm_basis_first(self):
        en = E._tr_captx_reasons(" " + self.ISSUE % (" · ATM 판매", self.ATM + " · " + self.XBRL_ISSUE))
        self.assertIsNotNone(en)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        self.assertIn("ESPP purchases, treasury share reissues and ATM sales may have continued", en)
        self.assertIn("Basis: issue event candidate: an ATM (at-the-market) equity sales program (10-Q 0001652044-26-000123, "
                      "remaining capacity 27,600,000,000 USD as of 2026-09-30): \"issued 12 million shares", en)
        self.assertIn('billion"; XBRL ProceedsFromStockOptionsExercised: inflows in 8 quarters', en)
        no_left = self.ATM.replace(", 남은 한도 27,600,000,000 USD · 2026-09-30 기준", ", 남은 한도 못 읽음")
        en = E._tr_captx_reasons(" " + self.ISSUE % (" · ATM 판매", no_left))
        self.assertIn("(10-Q 0001652044-26-000123, remaining capacity not read)", en)
        en = E._tr_captx_reasons(" " + self.ISSUE % ("", self.XBRL_ISSUE))
        self.assertIn("ESPP purchases and treasury share reissues may have", en)
        cut = (" " + self.ISSUE % (" · ATM 판매", self.ATM))[:300]
        en = E._tr_captx_reasons(cut)
        self.assertIsNotNone(en, cut)
        self.assertTrue(en.endswith("..."), en)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)

    def test_repurchase_table_first(self):
        en = E._tr_captx_reasons(" " + self.BUY % self.TABLE)
        self.assertIsNotNone(en)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)
        self.assertIn('Basis: 10-Q 0001628280-26-067844 repurchase table, last row before F: "August 29, 2026 through October 2, '
                      '2026 1,110,655 87.94 1,110,145"; XBRL year to date PaymentsForRepurchaseOfCommonStock 2026-01-01 to '
                      '2026-10-02, 900,000,000 USD. Enter lines 132 and 135', en)
        en = E._tr_captx_reasons(" " + self.BUY % (self.TABLE.split(" · XBRL")[0] + " · XBRL PaymentsForRepurchaseOfCommonStock "
                                                   "분기 매입 8번(끝 2026-09-30, 직전 분기 300,000,000 USD)"))
        self.assertIn('1,110,145"; XBRL PaymentsForRepurchaseOfCommonStock: repurchases in 8 quarters', en)
        cut = (" " + self.BUY % self.TABLE)[:200]
        en = E._tr_captx_reasons(cut)
        self.assertIsNotNone(en, cut)
        self.assertTrue(en.endswith("..."), en)

    def test_preferred_history_piece(self):
        hist = {"태그": "DividendsPreferredStock", "최근값": 298000000.0, "최근끝": "2026-09-30", "분기수": 1, "짧음": True}
        out = {"사건": [{"종류": "배당", "반영": None, "확인상태": "확인 불가: x", "근거": {"우선주이력": hist}}]}
        ko = self.S.이력요약(out)
        self.assertTrue(ko.startswith("이력 참고(값으로 넣지 않음): 우선주 배당 XBRL "), ko)
        en = E._tr_captx_reasons(ko)
        self.assertEqual(en, "History for reference (not entered as a value): preferred dividend XBRL DividendsPreferredStock "
                             "latest quarter 298,000,000 USD (quarter ended 2026-09-30, 1 quarters, short history)")
        out["사건"].append({"종류": "배당", "반영": None, "확인상태": "확인 불가: y",
                          "근거": {"우선주이력": dict(hist, 태그="PreferredStockDividendsIncomeStatementImpact", 짧음=False)}})
        en = E._tr_captx_reasons(self.S.이력요약(out))
        self.assertIn("short history); PreferredStockDividendsIncomeStatementImpact latest quarter", en)
        en = E._tr_captx_reasons(self.S.이력요약(out)[:120])
        self.assertTrue(en is not None and en.endswith("..."), en)


class US12CheckAndCutTests(unittest.TestCase):
    """The check passed "Korean cells left: 0" while lines 132 and 135 held a Korean note. The
    note was held as the author's words (a kit tool writes it into the assumptions file) and its 300-character cut ended
    inside a date. The check now counts every cell with a Korean word but kit names, and a cut value is kept as written."""

    REASON = ("확인 불가: 자기주식 매입이 (F, T] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 못했다. 근거: 10-Q "
              "0000018230-26-000057 매입 표 F 직전 줄 「September 1-30, 2026 1,048,540 $ 802.34 1,048,540」 · XBRL 누계 "
              "PaymentsForRepurchaseOfCommonStock 2026-01-01 ~ 2026-09-30 7,745,000,000 USD · XBRL PaymentsForRepurchaseOfCommonStock "
              "분기 매입 5번(끝 2026-09-30, 직전 분기 2,000,000,000 USD)")
    CLOSE = ("13번 132 기준일 열(9M26A)에 회사 발표 · 다음 10-Q 의 값을 적고(사건이 없으면 0) 원천근거.132 셋째 칸을 "
             "「사람 확인: 출처」(사건이 없으면 「없음 확인: 출처」)로 적는다")

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def test_reason_cut_anywhere_is_english(self):
        full = E._tr_captx_reasons(self.REASON)
        self.assertTrue(full and not E.HANGUL_RE.search(full), full)
        for cut in range(120, len(self.REASON) + 1):
            en = E._tr_captx_reasons(self.REASON[:cut])
            self.assertTrue(en is not None and not E.HANGUL_RE.search(E.IDENT_RE.sub("", en)), (cut, self.REASON[cut - 12:cut], en))

    def test_cut_inside_the_date_keeps_it(self):
        cut = self.REASON[:self.REASON.index("(끝 ") + 5]           # ends "(끝 20", as on the Caterpillar workbook
        cell = "확인 불가: 빈칸(엔진은 0 으로 읽는다). 까닭: " + cut + ". 닫는 길: " + self.CLOSE
        en = E.translate_text(cell, self.B)
        self.assertIn("repurchases in 5 quarters (last 20... To close: ", en)
        self.assertFalse(E.HANGUL_RE.search(E.IDENT_RE.sub("", E.QUOTE_RE.sub("", en))), en)

    def test_open_line_note_is_tool_text(self):
        self.assertTrue(E.TOOL_TEXT_RE.search("확인 불가: 빈칸(엔진은 0 으로 읽는다). 까닭: x"))

    def _check(self, cells, assumptions=None):
        import json  # noqa: PLC0415
        tmp = tempfile.mkdtemp(prefix="adder_en_test12_")
        try:
            p = os.path.join(tmp, "x.xlsx")
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "13. Source_financials"
            for addr, v in cells.items():
                ws[addr] = v
            wb.save(p)
            path = None
            if assumptions is not None:
                path = os.path.join(tmp, "가정_X.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(assumptions, f, ensure_ascii=False)
            return E.self_check(p, p, E.AuthorText(path, self.B), recalc_check=False, B=self.B)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_check_counts_author_korean_and_keeps_kit_names(self):
        note = "저자가 적은 우선주 메모입니다"
        res = self._check({"H1": note, "H2": "[Unresolved] x; 사이자본거래.py; 공시채움.py", "H3": '"September 1-30"',
                           "H4": "「September 1-30, 2026」"}, {"원천근거": {"98": [note, "", "", None]}})
        self.assertFalse(res["ok"])
        self.assertEqual(len(res["korean_cells"]), 1, res["korean_cells"])
        self.assertIn("H1 [text the author wrote in the assumptions file]", res["korean_cells"][0])
        self.assertEqual(res["kept_author"], [])
        self.assertIn("'13. Source_financials'!H2", res["kept_kit_names"])
        self.assertIn("'13. Source_financials'!H4", res["kept_quoted_source"])

    def test_share_evidence_starting_with_the_column_head(self):
        for ko, head in (("FY2023A: [공시] 발행주식총수: A2 원천_조립(sec_원천) us-gaap:CommonStockSharesIssued(재무상태표) / "
                          "FY2023A 814,894,624(10-K 2023-12-31) / 공시채움.py", "FY2023A: [Filing] Total shares issued: "),
                         ("FY2024A: 도구 채움 · 사람 확인 · 단위 주(환산배율로 나누지 않음). 빈칸만 채웠다. 다르면 사람이 13번 96 에 "
                          "바로 적는다(공시채움은 적힌 값을 덮지 않는다)", "FY2024A: Auto-populated; for human review")):
            en = E.translate_text(ko, self.B)
            self.assertTrue(en.startswith(head), en)
            self.assertFalse(E.HANGUL_RE.search(E.IDENT_RE.sub("", en)), en)
        self.assertIsNone(E._tr_share_joined("FY2023A: [공시] 다른 글", self.B))

    def test_asr_settlement_reason_and_acquisition_reference(self):
        # the ASR reason the kit puts before the regular repurchase reason, cut or whole
        ko = ("0000018230-26-000057 확인 불가: (F, T] ASR 정산 후보(10-Q 0000018230-26-000057, October 2026): 약 400,000주 수령"
              "(135 후보), 문장에 현금 없음(선지급이 F 전이면 132 밖). 사람이 확인해 132 · 135 를 적는다: 「In October 2026, upon "
              "final settlement of the remaining first quarter 2026 ASR agreement, we received approximately 0.4 million」 /  "
              "0000018230-26-000057 확인 불가: 자기주식 매입이 (F, T] 에도 이어졌을 수 있는데 매입 금액 · 주식수를 공시에서 세우지 "
              "못했다. 근거: 10-Q 0000018230-26-000057 매입 표 F 직전 줄 「September 1-30, 20")
        en = E._tr_captx_reasons(ko)
        self.assertIsNotNone(en)
        self.assertIn("ASR settlement candidate (10-Q 0000018230-26-000057, October 2026): about 400,000 shares received "
                      "(line 135 candidate), no cash in the sentence", en)
        self.assertTrue(en.endswith('"September 1-30, 20...'), en)
        self.assertFalse(E.HANGUL_RE.search(E.IDENT_RE.sub("", en)), en)
        # the whole evidence cell (Caterpillar test copy, line 132): the ASR reason fills the 300-character cut
        cell = "확인 불가: 빈칸(엔진은 0 으로 읽는다). 까닭: 0000018230-26-000057 확인 불가: (F, T] ASR 정산 후보(10-Q 0000018230-26-000057, October 2026): 약 400,000주 수령(135 후보), 문장에 현금 없음(선지급이 F 전이면 132 밖). 사람이 확인해 132 · 135 를 적는다: 「In October 2026, upon final settlement of the remaining first quarter 2026 ASR agreement, we received approximately 0.4 million」 /  확인 . 닫는 길: 13번 132 기준일 열(9M26A)에 회사 발표 · 다음 10-Q 의 값을 적고(사건이 없으면 0) 원천근거.132 셋째 칸을 「사람 확인: 출처」(사건이 없으면 「없음 확인: 출처」)로 적는다(예: 사람 확인: 10-Q 2026-09-30 p.12). 출처는 문서 종류 · 날짜 · 쪽 · 접수번호 · 공시 이름 가운데 하나를 담는다. 출처가 비었거나 자리표시(미확인 · 추후 · N/A · TBD 따위) · 미결 낱말(예정 · 검토 중 · pending 따위)이면 닫히지 않는다"
        en = E.translate_text(cell, self.B)
        self.assertFalse(E.HANGUL_RE.search(E.IDENT_RE.sub("", en)), en)
        self.assertIn('approximately 0.4 million" /... To close: ', en)
        cash = E._tr_captx_reasons("확인 불가: (F, T] ASR 정산 후보(8-K 0000000000-26-000001, November 2026): 약 1,000,000주 "
                                   "수령(135 후보), 문장의 정산 현금 250,000,000 USD. 사람이 확인해 132 · 135 를 적는다: 「In Nov")
        self.assertIn("settlement cash in the sentence 250,000,000 USD", cash)
        self.assertTrue(cash.endswith('"In Nov...'), cash)
        ref = ("참고(사람이 볼 사건: (F, T] 사업결합 완료 October 1, 2026, 10-Q 0000080424-26-000256. 인수 현금 3,900,000,000 USD 는 "
               "(F, T] 순차입 · 비영업 변화 후보다. 13번 131~135 에 닿지 않는다. 재무기준일 순차입 · 비영업 자산과 가치에 넣을지 사람이 "
               "정한다. 값으로 넣지 않는다): 「On October 1, 2026, the Company completed the acquisition of Thorne」 · 「for $ 3.9 "
               "billion in an all-cash」")
        en = E.translate_text(ref, self.B)
        self.assertTrue(en.startswith("Reference (an event for a person to review: (F, T] business combination completed "
                                      "October 1, 2026, 10-Q 0000080424-26-000256. The acquisition cash of 3,900,000,000 USD"), en)
        self.assertTrue(en.endswith('"On October 1, 2026, the Company completed the acquisition of Thorne"; "for $ 3.9 billion '
                                    'in an all-cash"'), en)
        unread = E.translate_text(ref.replace("인수 현금 3,900,000,000 USD 는 (F, T] 순차입 · 비영업 변화 후보다",
                                              "인수 현금은 읽지 못했다(순차입 · 비영업 변화 후보)").split(" · 「for")[0], self.B)
        self.assertIn("The acquisition cash was not read", unread)
        self.assertFalse(E.HANGUL_RE.search(unread), unread)

    def test_cash_adjustment_marker(self):
        self.assertEqual(E.translate_text("현금 보정 마침", self.B), "Cash adjustment done")
        self.assertEqual(E.translate_text("현금 보정 전", self.B), "Before cash adjustment")



class DeereCheckGateTests(unittest.TestCase):
    """Deere: the English check stopped the gate on 0. Summary C14 to C17 (company row heads, no English
    manuscript) and sheet 17 D33 (`기타 사용` alone). The Letter named the open gate conditions by their Korean ids."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B

    def test_company_row_heads_pair_from_the_templates(self):
        pairs = E._summary_label_pairs()
        self.assertEqual(pairs.get("무엇으로 돈을 버나"), "How it makes money")
        self.assertEqual(pairs.get("매출 구성"), "Revenue mix")
        self.assertEqual(pairs.get("강점과 제약"), "Strengths and constraints")
        self.assertEqual(pairs.get("쟁점"), "Key question")
        self.assertFalse(any(E.KO_RE.search(v) for v in pairs.values()))

    def test_other_nwc_choice_alone(self):
        self.assertEqual(E.translate_text("기타 사용", self.B), "Other: used")
        self.assertEqual(E.translate_text("기타 미사용", self.B), "Other: not used")
        self.assertEqual(E.translate_text("실적 범위 A-190 · 기타 사용", self.B), "Reported range A-190; other: used")
        self.assertFalse(E.KO_RE.search(E.translate_text("재고회전기준 매출원가 · 기타 사용", self.B)))

    def test_gate_header_names_the_english_edition(self):
        if E.KIT_SCRIPTS not in sys.path:
            sys.path.insert(0, E.KIT_SCRIPTS)
        import 납품관문 as G  # noqa: PLC0415
        if G._판 != "en":
            self.skipTest("not the English edition kit")
        self.assertEqual(G.본말(["ko"]), "본 판 영문 변환 본판")
        self.assertNotIn("언어 ko", G.본말(["ko"]))

    def test_chain_text_has_no_language_flag(self):
        with open(os.path.join(E.KIT_SCRIPTS, "회차실행.py"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn('"영문판 키트라 본판 워크북이 마감에서 영문으로 바뀐다. 따로 짓는 영어판(짓기/en/)은 없다"', text)
        self.assertNotIn("따로 영어판을 짓지 않는다(--언어", text)


class DeereLetterPeriodTests(unittest.TestCase):
    """Deere: the source assembly recorded no 52/53-week year because older 10-K balance dates in the XBRL
    facts are calendar month-ends (Wednesday to Monday) next to the later Sunday year ends, and the fiscal year number
    equals the column year, so the Letter said nothing about fiscal 2025 (53 weeks, ended 2025-11-02)."""

    ENDS = [("2014-10-31", 2014), ("2015-10-31", 2015), ("2016-10-31", 2016), ("2017-10-29", 2017), ("2018-10-28", 2018),
            ("2019-11-03", 2019), ("2020-11-01", 2020), ("2021-10-31", 2021), ("2022-10-30", 2022), ("2023-10-29", 2023),
            ("2024-10-27", 2024), ("2025-11-02", 2025)]

    setUpClass = classmethod(US11LetterPeriodTests.setUpClass.__func__)
    tearDown = US11LetterPeriodTests.tearDown
    _put = US11LetterPeriodTests._put

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.tmp, "_raw"))
        self.P = {"재무기준일": "2026-08-02", "열": ["FY2023A", "FY2024A", "FY2025A", "9M26A", "4Q26E", "FY2027E", "TV"],
                  "자리": {"FY실적.끝": "FY2025A", "누계": "9M26A"},
                  "묶음": {"FY실적": ["FY2023A", "FY2024A", "FY2025A"]},
                  "속성": {"FY2023A": {"실제종료일": "2023-10-31"}, "FY2024A": {"실제종료일": "2024-10-31"},
                         "FY2025A": {"실제종료일": "2025-10-31"}, "9M26A": {"시작일": "2025-11-01"}}}
        facts = [{"end": e, "val": 1, "form": "10-K", "fy": f, "accn": "0000315189-%02d-000001" % (f % 100)} for e, f in self.ENDS]
        self._put("_raw/companyfacts.json", {"facts": {"us-gaap": {"Assets": {"units": {"USD": facts}}}}})
        self._put("_raw/원천_조립.json", {"오십삼주": None})
        self.A = {"기간": {"결산월": 10}}

    def _lines(self):
        return "\n".join(self.L._period_lines(self.A, self.P, self.tmp, "백만달러", "USD mn"))

    def test_nothing_without_kit_outputs(self):
        self.A = {}
        self.assertEqual(self._lines(), "")

    def test_fiscal_names_and_53_weeks(self):
        text = self._lines()
        self.assertIn("`FY2025A` is the company's fiscal 2025, which ended 2025-11-02 (the model dates the column 2025-10-31), "
                      "and `9M26A` falls in the company's fiscal 2026", text)
        self.assertIn("reported year `FY2025A` (ended 2025-11-02) had 53 weeks", text)
        self.assertNotIn("`FY2024A` (ended", text)
        self.assertIn("fit neither the nearest-weekday nor the last-weekday rule", text)
        self.assertIn("older 10-K balance dates in the XBRL facts are calendar month-ends", text)
        self.assertIsNone(re.search(r"[가-힣]", text))

    def test_kit_record_wins(self):
        self._put("_raw/원천_조립.json", {"오십삼주": {"이력": ["2023-10-29", "2024-10-27", "2025-11-02"], "규칙": [],
                                                  "53주": {}}})
        text = self._lines()
        self.assertIn("reported year `FY2025A` (ended 2025-11-02) had 53 weeks", text)
        self.assertNotIn("calendar month-ends", text)

    def test_month_end_company_says_nothing(self):
        facts = [{"end": "%d-12-31" % y, "val": 1, "form": "10-K", "fy": y, "accn": "a%d" % y} for y in range(2018, 2026)]
        self._put("_raw/companyfacts.json", {"facts": {"us-gaap": {"Assets": {"units": {"USD": facts}}}}})
        self.A = {"기간": {"결산월": 12}}
        self.P["속성"] = {"FY2023A": {"실제종료일": "2023-12-31"}, "FY2024A": {"실제종료일": "2024-12-31"},
                        "FY2025A": {"실제종료일": "2025-12-31"}}
        self.assertEqual(self._lines(), "")

class Sync48TextTests(unittest.TestCase):
    """The line 132 and 135 summary piece (사이자본거래.매입요약) and the closed-value warning
    reasons for the quarter that ends at F (사이자본거래.닫힘값경보) in English."""

    SUMMARY = ("요약: ASR 정산 후보 October 2026 약 400,000주(10-Q 0000018230-26-000057, 135 후보, 현금 없음) · 정기 매입 이어짐 "
               "후보(0000018230-26-000057 표 F 직전 줄 「September 1-30, 2026 1,048,540 $ 802.34 1,048,540」, XBRL 분기 매입 5번, "
               "직전 분기 1,223,000,000 USD). 둘 다 132 · 135 에 사람이 확인해 적는다")

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def test_summary_piece(self):
        en = E._tr_captx_reasons(self.SUMMARY)
        self.assertEqual(en, "Summary: ASR settlement candidate October 2026, about 400,000 shares received (10-Q "
                             "0000018230-26-000057, line 135 candidate, no cash in the sentence); regular repurchases may "
                             "have continued (0000018230-26-000057 repurchase table, last row before F: \"September 1-30, "
                             "2026 1,048,540 $ 802.34 1,048,540\", XBRL quarterly repurchases in 5 quarters, last quarter "
                             "1,223,000,000 USD). A person checks both and enters lines 132 and 135")
        cover = self.SUMMARY.replace(", 현금 없음", ", 현금 250,000,000 USD").replace(
            "0000018230-26-000057 표 F 직전 줄 「September 1-30, 2026 1,048,540 $ 802.34 1,048,540」, XBRL 분기 매입 5번, "
            "직전 분기 1,223,000,000 USD", "표지 주식수 감소 467,000,000 대 468,000,000")
        en = E._tr_captx_reasons(cover)
        self.assertIn("settlement cash 250,000,000 USD", en)
        self.assertIn("(cover share count down: 467,000,000 against 468,000,000 at F)", en)

    def test_summary_cut_anywhere_is_english(self):
        for n in range(5, len(self.SUMMARY) + 1):
            en = E._tr_captx_reasons(self.SUMMARY[:n])
            self.assertIsNotNone(en, n)
            self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), (n, en))

    def _warn_lines(self, why):
        import json  # noqa: PLC0415
        import types  # noqa: PLC0415
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        os.makedirs(os.path.join(tmp, "_raw"))
        with open(os.path.join(tmp, "_raw", "사이자본거래.json"), "w", encoding="utf-8") as f:
            json.dump({"사건": []}, f)
        fake = types.ModuleType("사이자본거래")
        fake.닫힘값경보 = lambda A, raw: [{"번호": "133", "까닭": why}]
        saved = sys.modules.get("사이자본거래")
        sys.modules["사이자본거래"] = fake
        try:
            return "\n".join(self.L._between_event_lines({}, tmp))
        finally:
            if saved is None:
                sys.modules.pop("사이자본거래", None)
            else:
                sys.modules["사이자본거래"] = saved

    def test_closed_value_quarter_reasons(self):
        text = self._warn_lines("값 = F 분기 값: 436,793,167 는 XBRL PaymentsOfDividendsCommonStock 2026-08-02 에 끝난 분기 값 "
                                "436,793,167 와 같고 닫는 글에 (F, T] 날짜 · 선언 표지가 없다. 닫힘은 그대로 둔다. "
                                "(2026-08-02, 2026-12-04] 값인지 사람이 다시 본다")
        self.assertIn("Hand-closed line 133 may not be a between-dates value", text)
        self.assertIn("it equals the value of the quarter that ends at the financial data date", text)
        self.assertNotIn("year-to-date period", text)
        text = self._warn_lines("기간 어긋남: 닫는 글의 한 분기 기간 끝 「three months ended August 2, 2026」 이 재무기준일 "
                                "2026-08-02 이하다(F 분기 값). 닫힘은 그대로 둔다")
        self.assertIn("names a three-month period that ends on or before the financial data date", text)
        self.assertNotIn("year-to-date period", text)
        text = self._warn_lines("기간 어긋남: 닫는 글의 분기 이름 「in the third quarter」 이 재무기준일 2026-08-02 의 분기다"
                                "(F 분기 값). 닫힘은 그대로 둔다")
        self.assertIn("names the quarter of the financial data date", text)
        text = self._warn_lines("기간 어긋남: 닫는 글에 누계 기간 말 「nine months」 이 있다. 닫힘은 그대로 둔다")
        self.assertIn("names a year-to-date period", text)
        self.assertIsNone(re.search(r"[가-힣]", text))

    def _ledger_lines(self, rows, value=900.0):
        import json  # noqa: PLC0415
        import types  # noqa: PLC0415
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        os.makedirs(os.path.join(tmp, "_raw"))
        with open(os.path.join(tmp, "_raw", "사이자본거래.json"), "w", encoding="utf-8") as f:
            json.dump({"사건": []}, f)
        if rows is not None:
            with open(os.path.join(tmp, "_raw", "넘긴몫.json"), "w", encoding="utf-8") as f:
                json.dump({"줄": rows}, f, ensure_ascii=False)
        fake = types.ModuleType("사이자본거래")
        fake.닫힘값경보 = lambda A, raw: [{"번호": "132", "값": value, "까닭": "값 = F 전 누계: 900,000,000 는 누계와 같다"}]
        saved = sys.modules.get("사이자본거래")
        sys.modules["사이자본거래"] = fake
        try:
            return "\n".join(self.L._between_event_lines({}, tmp))
        finally:
            if saved is None:
                sys.modules.pop("사이자본거래", None)
            else:
                sys.modules["사이자본거래"] = saved

    def test_closed_value_warning_closed_by_reason(self):
        """A closed-value warning closed with `--사유` in the hand-off ledger is marked closed."""
        why = ("Kept at 900: the 10-Q statement of cash flows shows purchases of stock for treasury of 900 for the nine "
               "months ended October 2, 2026; the (F, T] amount is not filed (2026-12-07)")
        row = {"키": "사이닫힘값:132:900", "상태": "사유로 닫힘", "사유": why}
        text = self._ledger_lines([row])
        self.assertIn("Hand-closed line 132, between-dates value warning closed by reviewer", text)
        self.assertIn('Closed by reviewer: "Kept at 900', text)
        self.assertIn("...", text)
        self.assertNotIn("may not be a between-dates value", text)
        # open cases: no ledger, the line still open, reopened, a reason that was refused, or another value
        for rows, value in ((None, 900.0), ([{"키": "사이닫힘값:132:900", "상태": "미결", "사유": None}], 900.0),
                            ([dict(row, 상태="다시 열림(값 바뀜)")], 900.0),
                            ([{"키": "사이닫힘값:132:900", "상태": "미결", "사유못닫음": {"사유": why}}], 900.0),
                            ([row], 899.0)):
            text = self._ledger_lines(rows, value)
            self.assertIn("Hand-closed line 132 may not be a between-dates value", text, (rows, value))
            self.assertNotIn("closed by reviewer", text)
        text = self._ledger_lines([dict(row, 사유="사람 확인: 10-Q 누계 900 (2026-12-07)")])
        self.assertIn("closed by reviewer", text)
        self.assertIsNone(re.search(r"[가-힣]", text))


class SummaryRootOfCopiedWorkbook(unittest.TestCase):
    """A workbook copied out of the run folder finds the run's `_raw/` through `--assumptions`."""

    def test_root_from_assumptions(self):
        run = tempfile.mkdtemp()
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, run, ignore_errors=True)
        self.addCleanup(shutil.rmtree, out, ignore_errors=True)
        os.makedirs(os.path.join(run, "_raw"))
        a = os.path.join(run, "가정_X.json")
        wb = os.path.join(out, "copy.xlsx")
        self.assertIsNone(E._kit_root(wb))
        self.assertEqual(E._kit_root(wb, a), run)
        os.makedirs(os.path.join(out, "_raw"))
        self.assertEqual(E._kit_root(wb, a), out)        # the workbook's own folder still comes first
        _p, _a, note = E.summary_pairs(os.path.join(tempfile.gettempdir(), "nowhere", "x", "copy.xlsx"), E.load_bundle())
        self.assertIn("--assumptions", note)


class Sync49TextTests(unittest.TestCase):
    """The exhausted authorization candidate in the line 132 reason, the Letter's names of the
    new hand-close refusals and hand-changed lines, the one-quarter period that starts before F, and a refused reason on a
    closed-value warning."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L
        import importlib  # noqa: PLC0415
        try:
            cls.S = importlib.import_module("사이자본거래")
        except Exception:                                   # noqa: BLE001
            cls.S = None

    SENTENCE = ("In 2025 our Board authorized repurchases up to an aggregate of $6.3 billion, which we fully utilized in "
                "October 2026")

    def _reason(self):
        if self.S is None or not hasattr(self.S, "_소진후보"):
            self.skipTest("kit layout only")
        cand = self.S._소진후보(self.SENTENCE, "2026-09-30",
                              ("2026-01-01", "2026-09-30", 4_100_000_000.0, "PaymentsForRepurchaseOfCommonStock"))
        self.assertIsNotNone(cand)
        return ("0001467858-26-000180 확인 불가: 자기주식취득 꼴 글이 (F, T] 를 가리키는데 금액 · 주식수를 세우지 못했다. %s: 「%s」"
                % (cand, self.SENTENCE))

    def test_exhausted_authorization_candidate(self):
        en = E._tr_captx_reasons(self._reason())
        self.assertIsNotNone(en)
        self.assertIn("Candidate (reference only, not entered as a value): an authorization of 6,300,000,000 USD was used "
                      "up in October 2026; repurchases up to F were 4,100,000,000 USD (PaymentsForRepurchaseOfCommonStock, "
                      "2026-01-01 to 2026-09-30), so (F, T] repurchases may be about 2,200,000,000 USD.", en)
        self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)

    def test_exhausted_candidate_cut_anywhere_is_english(self):
        ko = self._reason()
        for n in range(ko.index(". 후보"), len(ko) + 1):
            en = E._tr_captx_reasons(ko[:n])
            self.assertIsNotNone(en, n)
            self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), (n, en))

    def test_refusal_names(self):
        self.assertIn("a none mark on a nonzero value", self.L._refusal_en(
            "없음 표지 「Confirmed none」 인데 기준일 열 값이 200 이다(사건이 없으면 0, 값이 있으면 「사람 확인: 출처」)"))
        self.assertIn("does not name an event", self.L._refusal_en(
            "표지 뒤 출처 「no change in policy」 의 없음 주장이 사건(매입 · 배당 · 발행 · 감자 · 분할 · 전환 · 행사 따위)에 대한 것이 "
            "아니라 출처로 받지 않는다."))
        self.assertIn("also says an event took place", self.L._refusal_en(
            "표지 뒤 출처 「no buybacks; dividend declared」 가 없음 주장과 함께 사건 「dividend declared」 이 있다고 적어 출처로 받지 않는다"))
        self.assertIn("ends open", self.L._refusal_en("표지 뒤 출처 「10-Q」 의 마디 「x」 끝이 열림(열림 「x」, 판단값 `y`)이라 출처로 받지 않는다"))

    def test_none_mark_on_nonzero_value_in_the_bridge(self):
        A = {"메타": {"평가기준일": "2026-12-04", "재무기준일": "2026-08-30"}, "원천": {"132": {"FY2026A": 200.0}},
             "원천근거": {"132": ["[Filing] 10-Q", "", "Confirmed none: 10-Q 0000080424-26-000214 filed 2026-10-14", ""]}}
        R = {"기간": {"자리": {"기준일": "FY2026A"}}, "요약": {}}
        if self.S is None:
            self.skipTest("kit layout only")
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        out = "\n".join(self.L._bridge_lines(A, R, tmp, "USD mn"))
        self.assertIn("132 marked by hand but refused by the kit (a none mark on a nonzero value", out)
        self.assertIsNone(re.search(r"[가-힣]", out.split("\n")[0]))

    def test_hand_changed_line_status(self):
        import types  # noqa: PLC0415
        import json  # noqa: PLC0415
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        os.makedirs(os.path.join(tmp, "_raw"))
        with open(os.path.join(tmp, "_raw", "사이자본거래.json"), "w", encoding="utf-8") as f:
            json.dump({"사건": []}, f)
        fake = types.ModuleType("사이자본거래")
        fake.열린칸 = lambda A, raw: [{"번호": "133", "손바뀜": True}]
        fake.사람닫음까닭 = lambda A, k, col: None
        fake.닫힘값경보 = lambda A, raw: []
        saved = sys.modules.get("사이자본거래")
        sys.modules["사이자본거래"] = fake
        try:
            A = {"메타": {"평가기준일": "2026-12-04", "재무기준일": "2026-08-30"}, "원천": {"133": {"FY2026A": 500.0}},
                 "원천근거": {"133": ["[Filing] 8-K", "", "", ""]}}
            out = "\n".join(self.L._bridge_lines(A, {"기간": {"자리": {"기준일": "FY2026A"}}, "요약": {}}, tmp, "USD mn"))
        finally:
            if saved is None:
                sys.modules.pop("사이자본거래", None)
            else:
                sys.modules["사이자본거래"] = saved
        self.assertIn("133 changed by hand but not closed with a hand-close mark; see the hand-off ledger", out)

    def _closed(self, why, rows=None):
        import types  # noqa: PLC0415
        import json  # noqa: PLC0415
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        os.makedirs(os.path.join(tmp, "_raw"))
        with open(os.path.join(tmp, "_raw", "사이자본거래.json"), "w", encoding="utf-8") as f:
            json.dump({"사건": []}, f)
        if rows is not None:
            with open(os.path.join(tmp, "_raw", "넘긴몫.json"), "w", encoding="utf-8") as f:
                json.dump({"줄": rows}, f, ensure_ascii=False)
        fake = types.ModuleType("사이자본거래")
        fake.닫힘값경보 = lambda A, raw: [{"번호": "132", "값": 899.0, "까닭": why}]
        saved = sys.modules.get("사이자본거래")
        sys.modules["사이자본거래"] = fake
        try:
            return "\n".join(self.L._between_event_lines({}, tmp))
        finally:
            if saved is None:
                sys.modules.pop("사이자본거래", None)
            else:
                sys.modules["사이자본거래"] = saved

    def test_quarter_that_starts_before_f(self):
        text = self._closed("기간 어긋남: 닫는 글의 한 분기 기간 「three months ended November 2, 2026」 이 재무기준일 2026-11-01 "
                            "앞(2026-08-03 무렵)에서 시작한다(끝이 F 뒤여도 F 분기 값). 닫힘은 그대로 둔다")
        self.assertIn("names a three-month period that starts before the financial data date", text)
        self.assertIsNone(re.search(r"[가-힣]", text))

    def test_refused_reason_on_a_closed_value_warning(self):
        bad = {"사유": "the 899 is the (F, T] amount, nine months ended October 2, 2026",
               "까닭": "사유가 재무기준일 2026-10-02 이하 기간만 적었다(누계 기간 말 「nine months」). 닫힘값 경보는 …"}
        text = self._closed("값 = F 전 누계: 899 는 누계와 같다", [{"키": "사이닫힘값:132:899", "상태": "미결", "사유못닫음": bad}])
        self.assertIn("Hand-closed line 132 may not be a between-dates value", text)
        self.assertIn("A reason was written in the hand-off ledger but the kit refused it (the reason names only a period "
                      "that ends on or before the financial data date", text)
        self.assertNotIn("closed by reviewer", text)
        self.assertIsNone(re.search(r"[가-힣]", text))

    def test_refusal_kinds_are_named_in_english(self):
        """Every refusal the ledger keeps for a closed-value reason has English, not
        `see the hand-off ledger`: an old reason after a value change, the period it names, and an unknown refusal."""
        cases = [
            ("가정 칸 값이 바뀐 뒤 옛 사유. 바뀐 값을 보고 이 줄에 `--사유` 를 다시 적는다",
             "the reason was written for an earlier value of this line"),
            ("사유가 재무기준일 2026-10-02 이하 기간만 적었다(한 분기 기간 끝 「three months ended October 2, 2026」 이 재무기준일 "
             "2026-10-02 이하다(F 분기 값)). 닫힘값 경보는 …",
             'the three-month period "three months ended October 2, 2026", which ends on or before'),
            ("사유가 재무기준일 2026-10-02 이하 기간만 적었다(닫는 글의 기간 끝 「through September 30, 2026」 이 재무기준일 "
             "2026-10-02 이하다). 닫힘값 경보는 …", 'the period end "through September 30, 2026"'),
            ("기간 어긋남: 닫는 글의 분기 이름 「the third quarter」 이 재무기준일 2026-10-02 의 분기다(F 분기 값)",
             'the quarter name "the third quarter"'),
            ("새로운 거절 글", "the kit's reason check refused it for a reason this memo cannot word in English"),
        ]
        for why, want in cases:
            bad = {"사유": "Kept at 899: per the 10-Q", "까닭": why}
            text = self._closed("값 = F 전 누계: 899 는 누계와 같다", [{"키": "사이닫힘값:132:899", "상태": "미결", "사유못닫음": bad}])
            self.assertIn(want, text)
            self.assertNotIn("see the hand-off ledger", text)
            self.assertIsNone(re.search(r"[가-힣]", text), text)


class US15DepreciationBreakTests(unittest.TestCase):
    """AbbVie sheet 17 N25: the 156 range source whose structural break note is the right-of-use base note
    (동인진단 `기저근거`, 기저 「다른범위」) after an acquisition year was left out has English."""

    def test_rou_break_after_acquisition_year(self):
        B = E.load_bundle()
        E._CURRENT_B = B
        head = ("유형 몫 상각(유형자산 주석 종류별 상각 · 미국 us-gaap:Depreciation, 사용권 · 무형 상각 뺀) ÷ (기초 순장부 + 취득 ÷ 2). "
                "FY2019A 14.7% · FY2020A 19.8% · FY2025A 13.3% · 편입 해 뺌: FY2024A 사업결합(현금 취득 17,493, 전년 매출의 5% 이상. "
                "판단값 `거친범위.비현금편입문턱`), 156 은 관측 상각률을 넣는다(1 ÷ 내용연수가 아니다). 신규 투자가 큰 회사는 상각률 판이 "
                "새 투자를 혼합 관측률로 상각해 앞당긴다, 빈티지를 본다, 구조 단절. ")
        tails = {
            "사용권 신규가 유형 상각의 28%(FY2025A), 엔진 156 의 밑은 유형 + 사용권(리스부채포함 = 포함)이다. 사용권 상각 · 잔액을 더해 다시 잰다":
                "New right-of-use assets are 28% of PP&E depreciation (FY2025A)",
            "FY2025A 사용권 신규를 모르나 사용권 잔액(원천 19)이 유형 잔액(원천 17)의 35%다(판단값 `동인검산.사용권비중` 10%). "
            "엔진 156 의 밑은 유형 + 사용권(리스부채포함 = 포함)이다. 사용권 상각 · 잔액을 더해 다시 잰다":
                "the right-of-use balance (source line 19) is 35% of the PP&E balance",
        }
        for tail, want in tails.items():
            en = E.translate_text(head + tail, B)
            self.assertIn("Structural break. ", en)
            self.assertIn(want, en)
            self.assertIn("acquisition years left out: FY2024A business combination", en)
            self.assertFalse(E.KO_RE.search(E.IDENT_RE.sub("", en)), en)


class Sync50TextTests(unittest.TestCase):
    """The Letter names the new hand-close refusals, a no-event claim the kit reopens against
    the tool's own event (열린칸 `없음어긋남`), a closed value equal to a period before F, and the new closed-value reason
    refusals (a quarter name, a range that starts on or before F, no period) in English."""

    @classmethod
    def setUpClass(cls):
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L
        import importlib  # noqa: PLC0415
        try:
            cls.S = importlib.import_module("사이자본거래")
        except Exception:                                   # noqa: BLE001
            cls.S = None

    def test_new_hand_close_refusals(self):
        cases = [
            ("표지 뒤 출처 「10-Q; dividend declared on」 가 사건 「dividend declared」 이 있다고 적어 출처로 받지 않는다(사건이 없으면 "
             "없음을, 값이면 그 값의 출처를 적는다)", "says an event was decided or took place"),
            ("표지 뒤 출처 「no buybacks, as management said」 에 전언 「as management said」 이 있어 출처로 받지 않는다", "hearsay"),
            ("표지 뒤 출처 「no buybacks as yet」 에 끝나지 않은 확인 「yet」 이 있어 출처로 받지 않는다", "check is not finished"),
            ("표지 뒤 출처 「no buybacks other than the ASR」 에 예외 · 앞날 「other than」 이 있어 출처로 받지 않는다",
             "exception or a future condition"),
            ("표지 뒤 출처 「10-Q」 의 마디 「x」 가 끝나지 않은 서술(열림, 판단값 `넘긴몫까닭경보.가림.마디끝`)이라 출처로 받지 않는다",
             "clause of the source is unfinished"),
            ("표지 뒤 출처 「no buybacks; dividend declared」 가 없음 주장과 함께 사건 「dividend declared」 이 있다고 적어 출처로 받지 않는다",
             "also says an event took place"),
        ]
        for why, want in cases:
            self.assertIn(want, self.L._refusal_en(why), why)

    def test_none_conflict_reasons(self):
        a = self.L._none_conflict_en("없음(0)으로 닫았는데 도구가 (F, T] 사건을 읽었다: 2026-10-31 자기주식취득 주식수 400,000"
                                     "(0000018230-26-000057). 그 사건이 이 칸 값이면 값과 「사람 확인: 출처」 를, …", {})
        self.assertIn("a share repurchase on 2026-10-31, shares 400,000 (0000018230-26-000057)", a)
        b = self.L._none_conflict_en("없음 주장이 도구가 세운 확인 불가 사건(「확인 불가: 자기주식취득 꼴 글」)을 맞대지 않았다. 없음 글에 …",
                                     {"재무기준일": "2026-09-30"})
        self.assertIn("does not answer the unverifiable event", b)
        self.assertIn("covers only up to 2026-09-30", b)
        for x in (a, b):
            self.assertIsNone(re.search(r"[가-힣]", x), x)

    def test_none_conflict_in_the_bridge(self):
        import types  # noqa: PLC0415
        import json  # noqa: PLC0415
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        os.makedirs(os.path.join(tmp, "_raw"))
        with open(os.path.join(tmp, "_raw", "사이자본거래.json"), "w", encoding="utf-8") as f:
            json.dump({"사건": [], "재무기준일": "2026-09-30"}, f)
        fake = types.ModuleType("사이자본거래")
        fake.열린칸 = lambda A, raw: [{"번호": "132", "열": "FY2026A", "손바뀜": True, "없음어긋남": True}]
        fake.없음어긋남까닭 = lambda A, raw, k, col: "없음 주장이 도구가 세운 확인 불가 사건(「x」)을 맞대지 않았다. …"
        fake.사람닫음까닭 = lambda A, k, col: None
        fake.닫힘값경보 = lambda A, raw: []
        saved = sys.modules.get("사이자본거래")
        sys.modules["사이자본거래"] = fake
        try:
            A = {"메타": {"평가기준일": "2026-12-04", "재무기준일": "2026-09-30"}, "원천": {"132": {"FY2026A": 0.0}},
                 "원천근거": {"132": ["[Filing] 10-Q", "", "Confirmed none: 10-Q 0000018230-26-000057, no repurchases after F", ""]}}
            out = "\n".join(self.L._bridge_lines(A, {"기간": {"자리": {"기준일": "FY2026A"}}, "요약": {}}, tmp, "USD mn"))
        finally:
            if saved is None:
                sys.modules.pop("사이자본거래", None)
            else:
                sys.modules["사이자본거래"] = saved
        self.assertIn("132 closed as none by hand but reopened by the kit (the no-event claim does not answer", out)
        self.assertNotIn("confirmed none by hand", out.split("Line status:")[1].split(";")[0] if "Line status:" in out else out)
        self.assertIsNone(re.search(r"[가-힣]", out.split("\n")[0]))

    def test_value_of_a_period_before_f(self):
        kinds = self.L._before_f_value_en("값 = F 앞 기간 값: 4,643 는 XBRL us-gaap:PaymentsForRepurchaseOfCommonStock 2026-02-02 ~ "
                                          "2026-08-02 누계 4,643 와 같다(재무기준일 앞에 끝난 기간의 값)")
        self.assertEqual(["it equals the year-to-date value from 2026-02-02 to 2026-08-02 "
                          "(us-gaap:PaymentsForRepurchaseOfCommonStock, 4,643), a period that ended before the financial data date"],
                         kinds)
        q = self.L._before_f_value_en("값 = F 앞 기간 값: 703 는 XBRL us-gaap:PaymentsForRepurchaseOfCommonStock 2026-03-31 에 끝난 "
                                      "분기 값 703 와 같다(재무기준일 앞에 끝난 기간의 값)")
        self.assertIn("the value of the quarter that ended 2026-03-31", q[0])

    def test_new_closed_value_reason_refusals(self):
        if self.S is None or not hasattr(self.S, "닫힘사유까닭"):
            self.skipTest("kit layout only")
        F, T = "2026-09-30", "2026-12-04"
        cases = [("Kept at 899 per the 10-Q", "names no period for the value"),
                 ("The 899 is the third quarter amount (Q3 2026)", 'the quarter name "Q3"'),
                 ("covers August 3 to November 1, 2026", 'only a date range that starts on or before the financial data date')]
        for r, want in cases:
            why = self.S.닫힘사유까닭(r, F, T)
            self.assertTrue(why, r)
            en = self.L._closed_value_refusal_en(why)
            self.assertIn(want, en)
            self.assertNotIn("cannot word", en)
            self.assertIsNone(re.search(r"[가-힣]", en), en)



class US16Tests(unittest.TestCase):
    """Verizon sheet 14 H35 and sheet 17 N19 had no English: the sensitivity knob names of
    `엔진/민감도.py` must all be in the bundle, and the wage range (line 504) without a macro wage series is read item by
    item. The Letter writes a refused closed-value reason the ledger keeps for the current value ({사유, 까닭, 시각})
    and leaves out a refusal made for an earlier value."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L
        cls.sync49 = Sync49TextTests("test_quarter_that_starts_before_f")
        cls.sync49.setUpClass()

    def test_every_sensitivity_knob_name_has_english(self):
        src = os.path.join(os.path.dirname(HERE), "스크립트", "엔진", "민감도.py")
        if not os.path.isfile(src):
            self.skipTest("kit layout only")
        with open(src, encoding="utf-8") as f:
            names = sorted(set(re.findall(r'"이름": "([^"%]+)"', f.read())))
        self.assertIn("비영업자산 할인율 (장부 대비)", names)
        for n in names:
            en = E.translate_text(n, self.B)
            self.assertIsNone(re.search(r"[가-힣]", en), (n, en))

    def test_wage_range_without_macro_series(self):
        s = ("범위 끝 = 하한 물가 2.50%(가정 106 기준 4Q26E, 실질 임금 0, R-43) · 계리 가정 연결 3.00%(SEC companyfacts "
             "us-gaap:DefinedBenefitPlanAssumptionsUsedCa, 승급 포함 개인 경로: 1인당 평균의 위 끝), 명목 임금, 평평하게 두지 "
             "않는다. 엔진자 근거(이 회사 1인당 급여 추세 · 거시 명목 임금 · 하한 물가)로 범위를 세우고, 영구기간 열은 g")
        en = E.translate_text(s, self.B)
        self.assertTrue(en.startswith("Nominal wage growth bounds: CPI inflation floor 2.50% (assumption 106, 4Q26E basis; "
                                      "real wage 0, R-43); actuarial salary increase, consolidated 3.00%"), en)
        self.assertIn("Nominal wages, not held flat.", en)
        self.assertIsNone(re.search(r"[가-힣]", en), en)
        s2 = ("범위 끝 = 하한 물가 2.10%(가정 106 기준 FY27E \u2014 실질 임금 0, R-43) · 같은 범위 1인당 증가율 중앙값 3.40%"
              "(543 직원 현황 · 4해) / 대조: 계리 가정 별도 4.00%(SEC \u2014 승급 포함 개인 경로: 1인당 평균의 위 끝) / "
              "같은 범위 1인당 증가율은 넣지 않았다(성과급이 섞였다)")
        en2 = E.translate_text(s2, self.B)
        self.assertIn("median same-scope pay-per-employee growth 3.40% (543 employee disclosure; 4 yrs)", en2)
        self.assertIn("cross-checks: actuarial salary increase, parent 4.00%", en2)
        self.assertIn("left out (bonuses are mixed in)", en2)
        self.assertIsNone(re.search(r"[가-힣]", en2), en2)
        macro = "범위 끝 = 거시 3.02%(시장데이터) · 하한 물가 3.74%(가정 106 기준 2H27E, 실질 임금 0, R-43), 명목 임금"
        self.assertEqual("Nominal wage growth bounds: BLS macro wage growth (3.02%) and CPI inflation floor (3.74%)",
                         E.translate_text(macro, self.B))

    WHY = ("사유가 재무기준일 2026-11-01 이하 기간만 적었다(분기 이름 「Q3」 은 (F, T] 표지가 아니다). 닫힘값 경보는 …")

    def _text(self, row):
        self.sync49.addCleanup = self.addCleanup            # the helper's temporary folder goes with this test
        return self.sync49._closed("값 = F 전 누계: 899 는 누계와 같다", [row])

    def test_refusal_kept_by_the_reason_path_is_written(self):
        bad = {"사유": "Kept at 899: cash dividends paid in Q3 per the 10-Q", "까닭": self.WHY, "시각": "2026-12-07T15:42:10"}
        text = self._text({"키": "사이닫힘값:132:899", "상태": "미결", "사유못닫음": bad})
        self.assertIn('the kit refused it (the reason names only a period that ends on or before the financial data date '
                      '(the quarter name "Q3"', text)
        self.assertIn('Refused reason (refused 2026-12-07 15:42): "Kept at 899: cash dividends paid in Q3 per the 10-Q".', text)
        self.assertIsNone(re.search(r"[가-힣]", text), text)
        ko = dict(bad, 사유="10-Q 3분기 배당")
        text = self._text({"키": "사이닫힘값:132:899", "상태": "미결", "사유못닫음": ko})
        self.assertIn("Refused reason (refused 2026-12-07 15:42): not in English", text)
        self.assertIsNone(re.search(r"[가-힣]", text), text)

    def test_refusal_for_an_earlier_value_is_not_written(self):
        old = "Kept at 2,316: cash dividends paid in Q3 per the 10-Q"
        row = {"키": "사이닫힘값:132:899", "상태": "미결", "옛칸사유": True,
               "글": "닫힘값 경보 ... [가정 바뀜 뒤 옛 사유: %s]" % old,
               "사유못닫음": {"사유": old, "까닭": self.WHY}}
        text = self._text(row)
        self.assertIn("Hand-closed line 132 may not be a between-dates value", text)
        self.assertNotIn("refused", text)
        stale = dict(row, 사유못닫음={"사유": old, "까닭": "가정 칸 값이 바뀐 뒤 옛 사유. 바뀐 값을 보고 이 줄에 `--사유` 를 다시 적는다"})
        self.assertNotIn("refused", self._text(stale))
        other = {"키": "사이닫힘값:132:899", "상태": "미결", "사유못닫음": {"사유": old, "까닭": self.WHY, "값": 2316.0}}
        self.assertNotIn("refused", self._text(other))
        fresh = dict(row, 사유못닫음={"사유": "Kept at 899: the third quarter dividend", "까닭": self.WHY,
                                     "시각": "2026-12-07T16:00:00"})
        self.assertIn("Refused reason (refused 2026-12-07 16:00)", self._text(fresh))
        self.assertNotIn("refused", self._text({"키": "사이닫힘값:132:899", "상태": "미결"}))


class Sync51TextTests(unittest.TestCase):
    """The line 133 note for a dividends payable tag missing at F but present in the earlier
    annual report, the no-event claim matched to the documents it cites, the no-event refusal on a nonzero value and the
    old between-dates output are written in English."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def test_dividends_payable_no_tag_at_f(self):
        s = ("확인 불가: 빈칸(엔진은 0 으로 읽는다). 까닭: 미지급배당 자리 「F 태그 없음」: F 재무상태표에 미지급배당 태그가 없으나 앞 공시 "
             "DividendsPayableCurrent 2025-12-31 에 2,937,000,000 이 있다(분기에는 기타 유동부채 안에 두는 회사로 보인다). F 잔액은 0 이 "
             "아니다. 그 몫을 13번 브리지 차감 행(42 · 52)으로 가를지, 운전자본에 남기고 133 에 F 뒤 지급 현금(F 앞 선언 몫 포함)을 적을지 사람이 정한다. 닫는 길: 13번 133 기준일 열(9M26A)에 회사 발표 · 다음 10-Q 의 값을 적고(사건이 없으면 0) 원천근거.133 셋째 칸을 "
             "「사람 확인: 출처」(사건이 없으면 「없음 확인: 출처」)로 적는다")
        en = E.translate_text(s, self.B)
        self.assertIn('Placement of the dividends payable "no tag at F": the F balance sheet has no dividends payable tag, but '
                      'the earlier filing carries DividendsPayableCurrent at 2025-12-31, 2,937,000,000', en)
        self.assertIn("bridge deduction line (42, 52)", en)
        self.assertIsNone(re.search(r"[가-힣]", en), en)

    def test_none_claim_cites_documents(self):
        raw = {"재무기준일": "2026-09-30"}
        put = ("없음(0)으로 닫았는데 도구가 (F, T] 사건을 읽어 이 칸에 넣었다([공시]): 2026-10-15 배당 현금 3,058(0001551152-26-000040). "
               "그 사건이 이 칸 값이면 값을 되돌리고, 이 칸 값이 아니면 왜 아닌지와 그 출처를 「사람 확인: 출처」 로 적는다")
        en = self.L._none_conflict_en(put, raw)
        self.assertTrue(en.startswith("closed as none (0), but the tool had entered a between-dates event on this line from "
                                      "the filings: a dividend on 2026-10-15, cash 3,058 (0001551152-26-000040)"), en)
        rec = ("없음 주장이 인용한 문서가 이 칸 사건을 적었다: 8-K 0001467858-26-000201(제출 2026-10-20, 사건일 2026-10-20, Item 8.01): "
               "원문이 매입 사건을 적었다(「completed the accelerated share repurchase」). 그 사건이 (F, T] 사건이면 값과 「사람 확인: 출처」 를, "
               "아니면 왜 아닌지와 그 출처를 「사람 확인: 출처」 로 적는다")
        en = self.L._none_conflict_en(rec, raw)
        self.assertIn('8-K 0001467858-26-000201 (filed 2026-10-20, event date 2026-10-20, Item 8.01): the text records a '
                      'repurchase event ("completed the accelerated share repurchase")', en)
        bad = ("없음 주장이 인용한 8-K 가 (F, T] 에 사건이 없다는 근거가 아니다: 8-K 0000018230-26-000150(제출 2026-10-28, Item 2.02): "
               "실적 보도(Item 2.02)는 재무기준일까지의 기간을 적는다(원문 기간 끝 2026-09-30) / 접수번호 0000018230-26-999999 를 제출 목록"
               "(submissions, F 앞 창 ~ 평가기준일)에서 찾지 못했다 / 8-K 0000018230-26-000160(제출 2026-11-02, Item 5.02): 이 8-K 의 Item 은 "
               "자본거래를 알리는 Item(판단값 `없음8K표지항목꼴`: 7.01 · 8.01)이 아니다. 8-K 는 이 칸 주제를 다루는 Item 7.01 · 8.01 문서이고 "
               "원문에 사건이 없을 때만 근거로 본다")
        en = self.L._none_conflict_en(bad, raw)
        self.assertIn("an earnings release (Item 2.02) reports the period up to the financial data date (period end in the "
                      "text: 2026-09-30)", en)
        self.assertIn("accession number 0000018230-26-999999 is not in the filing list", en)
        self.assertIn("Item 5.02): its Item is not one that announces a capital transaction", en)
        for t in (en, self.L._none_conflict_en(put, raw), self.L._none_conflict_en(rec, raw)):
            self.assertIsNone(re.search(r"[가-힣]", t), t)

    def test_none_refusal_on_a_nonzero_value(self):
        why = "표지 뒤 출처 「no buybacks after September 30, 2026 per the 10-Q」 는 사건 없음을 적었는데 기준일 열 값이 5 이다(사건이 없으면 0, 값이 있으면 그 값의 출처)"
        self.assertTrue(self.L._refusal_en(why).startswith("the source says there was no event but the valuation-date column"))

    def test_old_between_output_line(self):
        import tempfile, json  # noqa: PLC0415,E401
        d = tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, d, True)
        os.makedirs(os.path.join(d, "_raw"))
        raw = {"형식": "사이자본거래/1", "국가": "US", "재무기준일": "2026-09-30", "평가기준일": "2026-12-04", "조회일": "2026-12-01"}
        with open(os.path.join(d, "_raw", "사이자본거래.json"), "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False)
        try:
            line = self.L._old_between_output(d)
        except Exception as e:                              # noqa: BLE001
            self.fail(e)
        if not line:
            self.skipTest("kit layout only")
        self.assertIn("Between-dates output built by an earlier kit", line)
        self.assertIn("(read 2026-12-01)", line)
        self.assertIsNone(re.search(r"[가-힣]", line.replace("사이자본거래", "")), line)


    def test_missing_debt_and_indefinite_intangibles_lines(self):
        import tempfile, json  # noqa: PLC0415,E401
        d = tempfile.mkdtemp()
        self.addCleanup(__import__("shutil").rmtree, d, True)
        os.makedirs(os.path.join(d, "_raw"))
        self.assertEqual([], self.L._check_lines(d, "USD mn"))
        fit = {"금융부문": {"비대칭": {"차입누락": 5825.0, "이자부부채": 3500.0, "비금융바닥": 9325.0, "표면차입": 63836.0,
                                     "따로둔차입": 54511.0, "누락글": "차입 누락: 이자부부채 3,500 가 비금융 차입 바닥 9,325(표면 차입 줄 합 "
                                     "63,836 − 따로 둔 차입 54,511, 13번 52 의 명시적 제외 · 부채성차감 값)에 5,825 모자란다."}}}
        with open(os.path.join(d, "_raw", "DCF적합성.json"), "w", encoding="utf-8") as f:
            json.dump(fit, f, ensure_ascii=False)
        with open(os.path.join(d, "_raw", "자체검사.txt"), "w", encoding="utf-8") as f:
            f.write("  **무기한 무형자산이 상각 범위(18 무형자산)에 든 것으로 보입니다**. 기준일 2026-09-30 의 IndefiniteLivedLicenseAgreements "
                    "161,417 가 18 기준일 값 173,419 안에 있습니다(유한 무형 순액 FiniteLivedIntangibleAssetsNet 12,002). 무형상각 = 상각률이라\n")
        out = self.L._check_lines(d, "USD mn")
        self.assertEqual(2, len(out), out)
        self.assertIn("interest-bearing debt 3,500 (USD mn) is 5,825 short of the non-finance debt floor 9,325 (surface debt "
                      "lines 63,836 less 54,511 set apart on sheet 13 line 52", out[0])
        self.assertIn("IndefiniteLivedLicenseAgreements 161,417 (USD mn) at 2026-09-30 appears to sit inside line 18 intangible "
                      "assets 173,419", out[1])
        for t in out:
            self.assertIsNone(re.search(r"[가-힣]", t), t)


class Sync52TextTests(unittest.TestCase):
    """New kit text from the first-user fixes: the 10-Q note sentence for dividends payable with no tag at F, the
    dividend declaration guidance on a refused line 133 mark, the history check run without anchors and acquisition
    cash in a company extension tag, all in English."""

    @classmethod
    def setUpClass(cls):
        cls.B = E.load_bundle()
        E._CURRENT_B = cls.B
        import build_en_letter as L  # noqa: PLC0415
        cls.L = L

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="adder_en_test52_")
        os.makedirs(os.path.join(self.tmp, "_raw"))

    def _put(self, name, obj):
        with open(os.path.join(self.tmp, "_raw", name), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False)

    def test_dividends_payable_note_sentence(self):
        s = ("확인 불가: 빈칸(엔진은 0 으로 읽는다). 까닭: 미지급배당 자리 「F 태그 없음」: F 재무상태표에 미지급배당 태그가 없으나 "
             "10-Q(기간 끝 2026-09-30, 0000950170-26-123456) 주석이 「The quarterly dividend declared on September 16 was included "
             "in other current liabilities」 라고 적는다. F 잔액은 0 이 아니다(기타 유동부채 안). 그 금액(같은 주석의 선언 배당 표)을 "
             "13번 브리지 차감 행(42 · 52)으로 가를지, 운전자본에 남기고 133 에 F 뒤 지급 현금(F 앞 선언 몫 포함)을 적을지 사람이 정한다. "
             "닫는 길: 13번 133 기준일 열(9M26A)에 회사 발표 · 다음 10-Q 의 값을 적고(사건이 없으면 0) 원천근거.133 셋째 칸을 "
             "「사람 확인: 출처」(사건이 없으면 「없음 확인: 출처」)로 적는다")
        en = E.translate_text(s, self.B)
        self.assertIn('the F balance sheet has no dividends payable tag, but the 10-Q note (period ended 2026-09-30, '
                      'accession 0000950170-26-123456) says "The quarterly dividend declared on September 16 was included in '
                      'other current liabilities"', en)
        self.assertIn("bridge deduction line (42, 52)", en)
        self.assertIsNone(re.search(r"[가-힣]", en), en)

    def test_dividend_declaration_refusal(self):
        why = ("표지 뒤 출처 「Dividend declared on September 16, 2026」 가 사건 「declared」 이 있다고 적어 출처로 받지 않는다"
               "(사건이 없으면 없음을, 값이면 그 값의 출처를 적는다). 배당 선언은 없음 주장이 아니라 사건 있음이다. 그 배당 가운데 ...")
        en = self.L._refusal_en(why)
        self.assertTrue(en.startswith("the source says an event was decided or took place"), en)
        self.assertIn("a dividend declaration is an event, not a no-event claim", en)
        self.assertNotIn("dividend declaration", self.L._refusal_en("표지 뒤 출처 「x」 가 사건 「declared」 이 있다고 적어"))

    def test_history_without_anchors(self):
        self._put("DCF적합성.json", {"항목": [{"이름": "이력", "앵커없음": True, "글": (
            "이력: 재료 없음. 이력판정이 정기 앵커 없이 돌아 해 수가 0 으로 적혔다(감사받은 연간 재무가 0해라는 뜻이 아니다). "
            "앵커 단계를 먼저 돌린다: `python 스크립트/sec_앵커.py --결산월 6` 뒤 `python 스크립트/이력판정.py --가정 가정.json`, "
            "그 뒤 이 도구를 다시")}]})
        lines = self.L._check_lines(self.tmp, "USD mn")
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("History check not judged", lines[0])
        self.assertIn("fiscal year-end month 6", lines[0])
        self.assertIsNone(re.search(r"[가-힣]", lines[0]), lines[0])

    def test_memo_without_values(self):
        path = os.path.join(self.tmp, "가정_T.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"메타": {"회사명": "Test Co", "종목코드": "TST", "평가기준일": "2026-12-07"}}, f, ensure_ascii=False)

        class 가정오류(Exception):
            pass
        md, _html = self.L._no_value_memo(path, None, 가정오류("가정 JSON 오류 2건\n  - 하나\n  - 둘"))
        with open(md, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("**No value yet.**", text)
        self.assertIn("(2 assumption errors)", text)
        self.assertIsNone(re.search(r"[가-힣]", text), text)

    def test_extension_tag_acquisition(self):
        self._put("원천_조립.json", {"사업결합": {"확장태그": [{"해": "2024", "개념": "msft:PaymentsToAcquireBusinessesNetOfCash",
                                                         "값": 69132000000, "접수번호": "0000950170-24-087843"}]},
                                     "물음": [{"이름": "회사 확장 태그의 인수 현금(편입 후보)", "편입후보": True}]})
        line = self.L._extension_acquisition_line(self.tmp, "백만달러", "USD mn")
        self.assertIn("FY2024 PaymentsToAcquireBusinessesNetOfCash 69,132.0 USD mn (0000950170-24-087843)", line)
        self.assertIn("A source question asks a person", line)
        self.assertIsNone(re.search(r"[가-힣]", line), line)
        self._put("원천_조립.json", {})
        self.assertIsNone(self.L._extension_acquisition_line(self.tmp, "백만달러", "USD mn"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
