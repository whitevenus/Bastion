import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
print(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import unittest
from lib.utils.sql_util import sqlConditionUtil, symbolEnum
from models.input.audience_input import SegmentFilter, PreviewSegmentInput

class TestSqlConditionUtil(unittest.TestCase):
    def setUp(self):
        self.sql_util = sqlConditionUtil()

    def test_process_single_filter_equal(self):
        single_filter = SegmentFilter(dim="age", condition="EQUAL", dimValue=["25"])
        expected = "age in ('25')"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_unequal(self):
        single_filter = SegmentFilter(dim="age", condition="UNEQUAL", dimValue=["25"])
        expected = "age not in ('25')"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_greater_equal(self):
        single_filter = SegmentFilter(dim="age", condition="GREATER_EQUAL", dimValue=["25"])
        expected = "age >= '25'"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_greater(self):
        single_filter = SegmentFilter(dim="age", condition="GREATER", dimValue=["25"])
        expected = "age > '25'"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_less_equal(self):
        single_filter = SegmentFilter(dim="age", condition="LESS_EQUAL", dimValue=["25"])
        expected = "age <= '25'"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_less(self):
        single_filter = SegmentFilter(dim="age", condition="LESS", dimValue=["25"])
        expected = "age < '25'"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_in_interval(self):
        single_filter = SegmentFilter(dim="age", condition="IN_INTERVAL", dimValue=["25", "30"])
        expected = "age between '25' AND '30'"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_string_values(self):
        single_filter = SegmentFilter(dim="name", condition="EQUAL", dimValue=["Alice"])
        expected = "name in ('Alice')"
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_single_filter_empty_dim_value(self):
        single_filter = SegmentFilter(dim="age", condition="EQUAL", dimValue=[])
        expected = ""
        result = self.sql_util.process_single_filter(single_filter)
        self.assertEqual(result, expected)

    def test_process_filters_and(self):
        filters = [
            SegmentFilter(dim="age", condition="EQUAL", dimValue=["25"]),
            SegmentFilter(dim="name", condition="EQUAL", dimValue=["Alice"])
        ]
        preview_input = PreviewSegmentInput(filters=[{"filter": filters, "andOr": True}], filterAndOr=True)
        expected = "(age in ('25') and name in ('Alice'))"
        result = self.sql_util.process_filters(preview_input)
        self.assertEqual(result, expected)

    def test_process_filters_or(self):
        filters = [
            SegmentFilter(dim="age", condition="EQUAL", dimValue=["25"]),
            SegmentFilter(dim="name", condition="EQUAL", dimValue=["Alice"])
        ]
        preview_input = PreviewSegmentInput(filters=[{"filter": filters, "andOr": False}], filterAndOr=False)
        expected = "(age in ('25') or name in ('Alice'))"
        result = self.sql_util.process_filters(preview_input)
        self.assertEqual(result, expected)

    def test_process_filters_nested_and_or(self):
        filters1 = [
            SegmentFilter(dim="age", condition="EQUAL", dimValue=["25"]),
            SegmentFilter(dim="name", condition="EQUAL", dimValue=["Alice"])
        ]
        filters2 = [
            SegmentFilter(dim="age", condition="GREATER", dimValue=["30"]),
            SegmentFilter(dim="name", condition="EQUAL", dimValue=["Bob"])
        ]
        preview_input = PreviewSegmentInput(filters=[
            {"filter": filters1, "andOr": True},
            {"filter": filters2, "andOr": False}
        ], filterAndOr=True)
        expected = "(age in ('25') and name in ('Alice')) and (age > '30' or name in ('Bob'))"
        result = self.sql_util.process_filters(preview_input)
        self.assertEqual(result, expected)

if __name__ == '__main__':
    unittest.main()