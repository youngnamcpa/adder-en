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
    wb.custom_doc_props.append(StringProperty(name="DCF_부은_워크북", value="예"))
    wb.save(path)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="adder_en_test_")
        self.src = os.path.join(self.tmp, "ko.xlsx")
        self.dst = os.path.join(self.tmp, "en.xlsx")
        _workbook(self.src)
        self.info = E.convert_workbook(self.src, self.dst, recalc=False, check=True)
        self.wb = openpyxl.load_workbook(self.dst)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
