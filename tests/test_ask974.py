"""Study 974 rules."""
import unittest
import numpy as np
from mira.ask import decide as d,screen973 as q

class Ask(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(q.numbers("Here are 3 numbers: 5, 400, 7, 8\n9 done"),[7,8,9])

    def test_right(self):
        self.assertTrue(d.right("exact",["gpt-6-astra"],"gpt-6.1-sol"));self.assertFalse(d.right("company",["gpt"],"kimi-k3"))

    def test_random_tool(self):
        r=np.random.default_rng(1);self.assertTrue(d.machine([r.integers(1,356,300).tolist() for _ in range(3)]))
if __name__=="__main__":unittest.main()
