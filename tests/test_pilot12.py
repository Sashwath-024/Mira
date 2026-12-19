import unittest,importlib.util


@unittest.skipUnless(importlib.util.find_spec("sklearn"),"ML environment")
class ShortSessions(unittest.TestCase):
    def test_bank(self):
        from mira.pilot12.collect import GRID,key
        self.assertEqual(len({t for a in GRID for t in a}),128)
        self.assertEqual(len({key(p,k,r) for p in range(32) for k in range(4) for r in range(3)}),384)

    def test_reference_only(self):
        import numpy as np
        from mira.pilot12.evaluate import utility
        refs=np.array([["a","a"],["b","b"]],object)
        self.assertEqual(utility(refs),1)
        self.assertEqual(utility(refs.T),-.5)
        self.assertEqual(utility(np.full((2,2),"",object)),-2.)

    def test_rejection(self):
        import numpy as np
        from mira.pilot12.evaluate import summarize
        v=np.zeros((32,4,15,1,12,2))
        for i in range(12):
            v[:,:,i,:,i,:]=1.
        good=np.ones(v.shape[:4],bool)
        perm=np.broadcast_to(np.arange(12),(32,1,1,12))
        a,_=summarize(v,good,None,8,12,perm)
        self.assertEqual(a["correct"],288)
        self.assertEqual(a["gap"]["stress"],[0,0,0])
        v[:8,:,12:]=100.
        b,_=summarize(v,good,None,8,12,perm)
        self.assertEqual(a,b)
