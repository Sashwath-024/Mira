import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("sklearn"),"ML environment")
class PilotNine(unittest.TestCase):
    def test_separation(self):
        from mira.pilot9.collect import PS,key,ALL
        self.assertEqual(len({key(p,k,r) for p in PS for k in range(8) for r in range(5)}),1280)
        self.assertEqual(len({s["sha256"] for s in ALL}),12)

    def test_rates(self):
        from mira.pilot9.evaluate import rules,compare
        import numpy as np
        z=np.broadcast_to(np.arange(10),(32,12,10))
        a=rules((dict(full=z),np.ones((32,12)),np.full((32,12),4)))
        np.testing.assert_allclose(a["verifier"],2.25)
        np.testing.assert_allclose(a["margin"],.25)
        x=np.ones((32,12),bool)
        y=x.copy()
        y[:,10:]=False
        e=dict(selective=dict(accepted=320,correct=310,by_source=[1.]*10),stress=[0,0])
        r=compare(x,y,dict(similarity=e,verifier=e),True)
        self.assertTrue(r["passed"])
        self.assertEqual(r["delta"],1.)
        self.assertEqual(r["p"],2**-31)
