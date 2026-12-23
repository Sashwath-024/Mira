import unittest
import numpy as np
from mira.unified import encoder972 as e,score972 as s


class CompanyTests(unittest.TestCase):
    def test_every_scored_source_is_held_out_of_its_fold(self):
        self.assertEqual(set(e.FOLDS["A"]),set(s.SKIP["A"]))
        self.assertFalse(set(e.FOLDS["A"])&set(e.FOLDS["B"]))
        self.assertFalse(set(s.HOLD["A"])&set(s.HOLD["B"]))

    def test_addition_lifts_only_three_companies(self):
        z=s.n7(np.zeros((1,7)));a=s.blend(z,z,.5,1.)[0]
        self.assertTrue((a[3:6]>a[0]).all());self.assertAlmostEqual(a[0],a[6]);self.assertAlmostEqual(np.exp(a).sum(),1)


if __name__=="__main__":unittest.main()
