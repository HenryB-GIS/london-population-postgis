"""Negative controls for a join that can look correct at borough level."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from check_map_export import index, percent, verify


class ExportTests(unittest.TestCase):
    def test_rounding_and_zero_base(self):
        self.assertEqual(percent(32, 33), '3.13')
        self.assertEqual(percent(32, 31), '-3.13')
        self.assertEqual(percent(20, 20), '0.00')
        self.assertEqual(percent(0, 10), '')

    def test_duplicate_join_key(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            index([{'geo_id': 'a'}, {'geo_id': 'a'}])

    def test_swapped_changes_do_not_pass(self):
        areas = {k: dict(geo_name=k, borough_code='b') for k in ('x', 'y')}
        boroughs = {'b': dict(borough_name='Example')}
        source = {k: dict(geo_name=k, ar1_2001='100', ar1_2013=n)
                  for k, n in [('x', '110'), ('y', '120')]}
        results = {k: dict(geo_id=k, geo_name=k, borough_name='Example',
                           population_2001='100', population_2013='1' + n,
                           absolute_change=n, change_percent=n + '.00')
                   for k, n in [('x', '10'), ('y', '20')]}
        self.assertEqual(verify(areas, source, boroughs, results), [10, 20])
        results['x']['change_percent'], results['y']['change_percent'] = '20.00', '10.00'
        with self.assertRaisesRegex(ValueError, 'differs'):
            verify(areas, source, boroughs, results)
        del results['x']
        with self.assertRaisesRegex(ValueError, 'IDs differ'):
            verify(areas, source, boroughs, results)
