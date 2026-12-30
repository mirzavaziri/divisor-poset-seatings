import io
import os
import sys
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import divisor_poset_seatings as D  # noqa: E402


class KnownValues(unittest.TestCase):
    def test_counts(self):
        self.assertEqual([len(D.enumerate_pictures('C', n)) for n in range(1, 11)],
                         [1, 2, 3, 6, 8, 21, 26, 56, 102, 246])
        self.assertEqual([len(D.enumerate_pictures('T', n)) for n in range(1, 11)],
                         [1, 2, 3, 6, 8, 19, 24, 52, 91, 198])

    def test_psi_and_H(self):
        psi, H = D.psi_table(12), D.H_table(12)
        self.assertEqual(psi[1:13], [1, 2, 2, 4, 2, 6, 2, 8, 4, 6, 2, 16])
        self.assertEqual(H[1:13], [1, 1, 1, 2, 1, 3, 1, 4, 2, 3, 1, 8])

    def test_maxima(self):
        self.assertEqual([D.max_out('C', n)[0] for n in range(1, 16)], [0, 1, 1, 2, 2, 3, 3, 3, 4, 5, 5, 5, 5, 6, 7])
        self.assertEqual(D.max_out('T', 24)[0], 10)
        self.assertEqual(D.prime_bound(39), (4, 18))

    def test_stuck_example(self):
        ex = (0, 3, 6, 0, 8, 5, 0, 7, 0)
        self.assertTrue(D.is_mapping('C', 8, ex))
        self.assertFalse(D.is_mapping('T', 8, D.inverse(ex)))


class QuickRun(unittest.TestCase):
    def test_quick_checks_pass(self):
        D.RESULTS.clear()
        with redirect_stdout(io.StringIO()):
            ok = D.main(quick=True)
        self.assertTrue(ok)


if __name__ == '__main__':
    unittest.main()
