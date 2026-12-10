"""Unit tests for check.py.   python -m unittest discover -s check"""
import copy, csv, io, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check
from fractions import Fraction as F


def case(arch, **inputs):
    return {'architecture': arch, 'inputs': inputs}


class Formulas(unittest.TestCase):
    def test_1oo1_perfect(self):
        self.assertEqual(check.pfd_avg(case('1oo1', lambda_du_per_h='1E-6', proof_test_interval_h=8760)), F(438, 100000))

    def test_1oo1_imperfect_test(self):
        p = check.pfd_avg(case('1oo1', lambda_du_per_h='1E-6', proof_test_interval_h=8760, proof_test_coverage='0.9', mission_time_h=131400))
        self.assertEqual(check.sci(p, 5), '1.0512E-2')

    def test_1oo2_and_2oo3(self):
        a = dict(lambda_du_per_h='1E-6', proof_test_interval_h=8760, beta='0.05')
        self.assertEqual(check.sci(check.pfd_avg(case('1oo2', **a)), 4), '2.421E-4')
        self.assertEqual(check.sci(check.pfd_avg(case('2oo3', **a)), 4), '2.883E-4')

    def test_series_adds(self):
        self.assertEqual(check.pfd_avg(case('series', subsystem_pfd_avg=['1E-4', '2E-4'])), F(3, 10000))


class Bands(unittest.TestCase):
    def test_boundaries_low_demand(self):
        for value, sil in [(F(1, 100), 1), (F(1, 1000), 2), (F(1, 10000), 3), (F(1, 100000), 4)]:
            self.assertEqual(check.sil_band(value), sil, 'lower limit is inclusive: %s' % value)
        for value, sil in [(F(99999, 10000000), 2), (F(9999, 10000000), 3), (F(99999, 1000000000), 4)]:
            self.assertEqual(check.sil_band(value), sil, 'just below the limit is the better band: %s' % value)

    def test_outside(self):
        self.assertIsNone(check.sil_band(F(1, 10)))
        self.assertIsNone(check.sil_band(F(1, 10**6)))

    def test_three_band_edge_cases_are_exact(self):
        """The cases on a band limit: 2E-2/8760 x 8760 / 2 is exactly 1E-2, so exact arithmetic gives SIL 1, never SIL 2."""
        for lam, sil in [('2E-2/8760', 1), ('2E-3/8760', 2), ('2E-4/8760', 3)]:
            p = check.pfd_avg(case('1oo1', lambda_du_per_h=lam, proof_test_interval_h=8760))
            self.assertEqual(check.sil_band(p), sil)

    def test_rrf_rounds_to_nearest(self):
        self.assertEqual(check.rrf(F(1, 228)), 228)
        self.assertEqual(check.rrf(F(2, 455)), 228)      # 227.5 rounds up
        self.assertEqual(check.rrf(F(1000, 4587000)), 4587)


class Files(unittest.TestCase):
    def run_main(self, argv=None):
        buf, old = io.StringIO(), sys.stdout
        sys.stdout = buf
        try:
            return check.main(argv or []), buf.getvalue()
        finally:
            sys.stdout = old

    def test_all_shipped_formula_cases_pass(self):
        code, text = self.run_main()
        self.assertEqual(code, 0, text)
        self.assertIn('12 of 12 formula cases pass', text)
        self.assertEqual(text.count('PASS BM-'), 12)

    def test_a_wrong_expected_value_fails(self):
        cases = check.load('formula-cases.json')['cases']
        bad = copy.deepcopy(cases[0]); bad['expected']['pfd_avg'] = '4.500E-3'
        original = check.load
        check.load = lambda name: {'cases': [bad]} if name == 'formula-cases.json' else original(name)
        try:
            self.assertEqual(check.check_formula_cases(lambda *_: None), 1)
        finally:
            check.load = original

    def test_compare_flags_a_wrong_band(self):
        with tempfile.NamedTemporaryFile('w', suffix='.csv', delete=False, newline='') as fh:
            csv.writer(fh).writerows([['id', 'value', 'sil', 'rrf'], ['BM-09', '0.0099999999', '2', '100'], ['BM-01', '0.00438', '2', '228']])
        try:
            out = []
            failures = check.compare(fh.name, out.append)
        finally:
            os.unlink(fh.name)
        self.assertEqual(failures, 1)
        self.assertTrue(any(line.startswith('FAIL BM-09') for line in out))
        self.assertTrue(any(line.startswith('PASS BM-01') for line in out))

    def test_reference_cases_structure(self):
        self.assertEqual(check.check_reference_structure(lambda *_: None), 0)
        for c in check.load('reference-cases.json')['cases']:
            self.assertNotEqual(c['source_type'], 'engine-derived')


if __name__ == '__main__':
    unittest.main()
