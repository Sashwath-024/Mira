"""Study 975 rules."""
import unittest
import numpy as np
from mira.ask import decide975 as d,extra975 as x

class Ask(unittest.TestCase):
    def test_reserved(self):
        self.assertTrue(x.reserved("web-max-04") and x.reserved("environment-12"));self.assertFalse(x.reserved("web-max-03") or x.reserved("environment-02"))

    def test_random_tool(self):
        r=np.random.default_rng(1);self.assertEqual(d.name([", ".join(map(str,r.integers(1,356,300))) for _ in range(3)])[0],"random")
if __name__=="__main__":unittest.main()
