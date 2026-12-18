"""Synthetic records only. Run from the project root as python3 tests/check_tube_review.py."""
import csv
from decimal import Decimal as D
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import tube_review as tr


class Characterization(unittest.TestCase):
    def setUp(self):
        work=tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.path=Path(work.name)/'test.csv'
        tr.template(self.path)
        with self.path.open() as f:
            self.rows=list(csv.DictReader(f))
        self.assertEqual(len(self.rows),22)
        for r in self.rows:
            i='2.75' if r['role']=='digit' else '0.5'
            r.update(sample='synthetic',lot='test',v_min='128',v_max='170',v_err='0',
                     i_min_ma=i,i_max_ma=i,i_err_ma='0.01',switch_max_v='0',
                     leak_total_ua='0',strike_ok='yes',ghost_free='yes',evidence='simulation')

    def save(self,rows):
        with self.path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=tr.FIELDS)
            w.writeheader()
            w.writerows(rows)

    def test_empty_and_incomplete(self):
        with self.assertRaises(ValueError):
            tr.review(self.path)
        for rows in ([],self.rows[1:],self.rows+[self.rows[0]]):
            self.save(rows)
            with self.assertRaises(ValueError):
                tr.review(self.path)

    def test_full(self):
        self.save(self.rows)
        self.assertEqual(len(tr.review(self.path)),2)
        self.save(self.rows[-2:])
        self.assertEqual(len(tr.review(self.path)),1)

    def test_envelope(self):
        from driver_budget import DIGIT
        x=tr.evaluate(self.rows[0])
        lo,hi=DIGIT.resistor_window_kohm(200,210,.01)
        self.assertAlmostEqual(float(x.r_low),lo)
        self.assertAlmostEqual(float(x.r_high),hi)
        self.assertGreater(x.r_low,x.r_high)
        self.assertEqual(x.loss,D('.246'))
        self.assertEqual(x.allowed_error,D('.25'))
        y=tr.evaluate(dict(self.rows[0],leak_total_ua='90',switch_max_v='1',v_err='2'))
        self.assertEqual(y.headroom,27)
        self.assertEqual(y.allowed_error,D('.16'))
        self.assertLess(y.r_high,x.r_high)
        self.assertGreater(y.r_low,x.r_low)

    def test_point(self):
        x=tr.evaluate(dict(self.rows[-1],v_max='198',v_err='1',switch_max_v='1'))
        self.assertEqual(x.headroom,0)
        self.assertEqual(x.allowed_error,D('.2'))
        self.assertFalse(tr.evaluate(dict(self.rows[-1],i_max_ma='.699')).current_ok)
        self.assertFalse(tr.evaluate(dict(self.rows[-1],ghost_free='no')).optical_ok)

    def test_bad_record(self):
        for bad in (dict(pin='2'),dict(v_err='-1'),dict(i_max_ma='NaN'),
                    dict(v_max='Infinity'),dict(v_min='199'),dict(strike_ok='unknown'),
                    dict(evidence=''),dict(leak_total_ua=''),dict(role='point')):
            with self.assertRaises(ValueError):
                tr.evaluate(dict(self.rows[0],**bad))


if __name__=='__main__':
    unittest.main()
