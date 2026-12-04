# -*- coding: utf-8 -*-
"""Tests for export_en_workbook.py: formula constants move with the cells they compare, links follow the sheet
names, and the self-check reports what is left.  Run: python -X utf8 scripts/test_export_en_workbook.py"""
from __future__ import annotations

import os
import shutil
import sys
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
        for mark in ("사람 확인: 회사 발표", "없음 확인: 10-Q", "Human confirmed: press release 2026-11-20",
                     "Confirmed none: 10-Q filed 2026-12-01", "human confirmed: x"):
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
