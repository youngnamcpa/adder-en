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
