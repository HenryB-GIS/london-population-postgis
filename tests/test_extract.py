"""Exercise archive checks without using the private source tables."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from extract_coursework_sample import destination, pivot


class ExtractionTests(unittest.TestCase):
    def setUp(self):
        self.areas = [['sample', 'Example']]
        self.records = [dict(geo_id='sample', year=year, age_range_id=f'ar{i}', population=str(n))
                        for year in ('2001', '2013')
                        for i, n in enumerate((20, 1, 2, 3, 4, 10, 9), start=1)]

    def test_order_and_subset(self):
        other = dict(self.records[0], geo_id='outside')
        unused_year = dict(self.records[1], year='2002')
        wide, values = pivot([other, unused_year] + self.records[::-1], self.areas)
        self.assertEqual(len(values), 14)
        self.assertEqual(wide[0][:6], ['sample', 'Example', 20, 20, 1, 1])

    def test_duplicate_even_if_identical(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            pivot(self.records + [self.records[0]], self.areas)

    def test_missing_and_unexpected_cells(self):
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            pivot(self.records[1:], self.areas)
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            pivot(self.records + [dict(self.records[0], age_range_id='ar8')], self.areas)

    def test_non_integer_counts_never_get_truncated(self):
        for value in ('20.9', '-1', '', None):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'integer'):
                pivot([dict(self.records[0], population=value)] + self.records[1:], self.areas)

    def test_age_partition_is_checked_before_writing(self):
        with self.assertRaisesRegex(ValueError, 'sum'):
            pivot([dict(self.records[0], population='21')] + self.records[1:], self.areas)

    def test_new_destination_outside_sources_only(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            base, tables = root / 'course', root / 'tables'
            base.mkdir()
            tables.mkdir()
            for bad in (root, base / 'new', tables / 'new', base / '..' / 'tables' / 'new'):
                with self.assertRaises(ValueError):
                    destination(base, tables, bad)
            self.assertEqual(destination(base, tables, root / 'ok'), (root / 'ok').resolve())
