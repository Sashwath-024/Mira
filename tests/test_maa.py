import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("torch") and importlib.util.find_spec("sklearn"),"ML environment")
class MAATest(unittest.TestCase):
    def test_bytes(self):
        from mira.single.maa import grams,counts,evidence
        self.assertEqual(grams("abcd").tolist(),[97,0x6162,0x616263,0x61626364])
        pair=[counts(["abcx"]*10),counts(["abcy"]*10)]
        c,r=evidence(pair,"abcx")
        self.assertAlmostEqual(c,.25)
        self.assertGreater(r,c)
        self.assertEqual(evidence(pair[::-1],"abcx"),(-c,-r))
        self.assertEqual(evidence(pair,"abcd"),(0.,0.))
        self.assertEqual(evidence(pair,""),(0.,0.))

    def test_grouping(self):
        import numpy as np
        from mira.single.maa import summarize
        ok=np.ones((2,3,5),bool)
        ok[1,0,0]=False
        v=np.tile([.5,-.4,.3,.2,-.8],6)
        a,h=summarize(v,ok,.4)
        self.assertEqual(a["correct"],11)
        self.assertEqual(a["accepted"],11)
        self.assertEqual(a["selective"],1.)
        self.assertEqual(a["outside"],{"gemini":0.,"mistral":0.,"llama":1.})
        np.testing.assert_allclose(h,[1,5/6])
