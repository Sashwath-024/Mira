import unittest,importlib.util


@unittest.skipUnless(importlib.util.find_spec("sklearn"),"ML environment")
class External(unittest.TestCase):
    def test_reference_isolation(self):
        import numpy as np
        from mira.pilot11.evaluate import compare
        from mira.pilot8.features import compare as prior
        refs=np.array([[str(i),str(i+1)] for i in range(10)],object)
        task=dict(answer=None,kind="generic")
        a=prior(refs,["12"],task)
        b=compare(refs,["12","unrelated"],task)
        for k in a:
            np.testing.assert_allclose(a[k][0],b[k][0],atol=1e-10)

    def test_panel_shapes(self):
        import numpy as np
        from mira.pilot11.evaluate import decide
        for n,r,c,t in ((9,8,9,27),(6,3,6,21)):
            z=np.zeros((c+t,n+2,r,8,n,2))
            good=np.ones(z.shape[:4],bool)
            for i in range(n):
                z[:,i,:,:,i,:]=1
            good[c,0,0]=False
            a,pred,accept=decide(z,good,c,n,4)
            self.assertEqual(a["verifier"]["correct"],n*r*t-1)
            self.assertEqual(a["stress_counts"],[0,0])
            self.assertFalse(accept[0,0,0])
            self.assertEqual(pred[0,0,0,0],-1)
            z[:,n:]=500
            b,_,_=decide(z,good,c,n,4)
            self.assertEqual(a["verifier"],b["verifier"])
            self.assertEqual(a["coverage"],b["coverage"])
