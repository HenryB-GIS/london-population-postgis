"""Malformed input tests for the revised loader; no database required."""
import csv
import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('prepare',ROOT/'scripts/prepare.py')
p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)

class InputContract(unittest.TestCase):
    def setUp(self):
        with (ROOT/'data/input/population_wide.csv').open(encoding='utf-8',newline='') as f:
            self.row=next(csv.DictReader(f))
    def test_fractional_count_rejected(self):
        self.row['ar1_2001']='1.5'
        with self.assertRaises(ValueError):p.normalise([self.row],p.FIELDS)
    def test_negative_rejected(self):
        self.row['ar1_2001']='-1'
        with self.assertRaises(ValueError):p.normalise([self.row],p.FIELDS)
    def test_missing_rejected(self):
        self.row['ar1_2001']=''
        with self.assertRaises(ValueError):p.normalise([self.row],p.FIELDS)
    def test_duplicate_key_rejected(self):
        with self.assertRaises(ValueError):p.normalise([self.row,self.row],p.FIELDS)
    def test_inconsistent_partition_rejected(self):
        self.row['ar2_2001']=str(int(self.row['ar2_2001'])+1)
        with self.assertRaises(ValueError):p.normalise([self.row],p.FIELDS)
    def test_wrong_header_rejected(self):
        with self.assertRaises(ValueError):p.normalise([self.row],list(reversed(p.FIELDS)))
    def test_empty_input_rejected(self):
        with self.assertRaises(ValueError):p.normalise([],p.FIELDS)

if __name__=='__main__':unittest.main()
