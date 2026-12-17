import unittest
import importlib.util


@unittest.skipUnless(importlib.util.find_spec("sklearn"),"ML environment")
class PilotSeven(unittest.TestCase):
    def test_schedule(self):
        from mira.pilot7.collect import schedule
        from mira.pilot7.tasks import GRID,key
        grid=[(p,m) for m,g,ps in schedule() for p in ps]
        self.assertEqual(len(grid),992)
        self.assertEqual(len(set(grid)),992)
        self.assertEqual(len({q["text"] for panel in GRID for q in panel}),800)
        self.assertEqual(len({key(p,k) for p in range(80) for k in range(10)}),800)
        for p,m in grid:
            self.assertTrue(m<10 or p<12 and m in (10,11) or p>=24 and m>=12)

    def test_reveal(self):
        import numpy as np
        from mira.pilot7.policy import route,learn,POLICIES,mask
        rng=np.random.default_rng(27)
        z=rng.normal(size=(12,10,10,10))
        kind=np.broadcast_to(np.arange(10),z.shape[:-1])
        tab=learn(z,kind)
        for name in POLICIES:
            history=[]
            def observe(i,s):
                history.append(s.copy())
                return z[0,i,s]
            a=route(kind[0],observe,name,tab)
            np.testing.assert_array_equal(a,np.stack(history,1))
            np.testing.assert_array_equal(a[:,:2],kind[0,:,:2])
            np.testing.assert_array_equal(np.sort(a,axis=1),kind[0])
            b=z[0].copy()
            for j in range(10):
                b[j,a[j,5:]]*=100
            other=route(kind[0],lambda i,s:b[i,s],name,tab)
            np.testing.assert_array_equal(a[:,:6],other[:,:6])
            selected=mask(np.full_like(kind,100),np.broadcast_to(a,kind.shape),1450)
            self.assertTrue((selected.sum(2)==5).all())

    def test_empty_and_ties(self):
        import numpy as np
        from mira.pilot7.novelty import cutoff,summarize,train,scores
        from mira.pilot7.stats import rejection,signflip
        self.assertAlmostEqual(signflip([3,3,3,3,3,3,0]),.03125)
        self.assertEqual(signflip([1,-1]),1.)
        self.assertEqual(cutoff(np.arange(120).reshape(12,10),np.ones((12,10))),107.)
        rng=np.random.default_rng(93)
        def sample(n,m):
            dims=(n,m,10)
            ok=np.ones(dims,bool)
            ok[0,0]=False
            b=dict(ok=ok,cost=np.ones(dims),z=rng.normal(size=(*dims,10)),
                   shape=rng.normal(size=(*dims,4)),d=rng.random((*dims,10)))
            return summarize(b,np.ones(dims,bool),np.zeros((10,6)))
        fitted=train(sample(12,12))
        test=sample(56,13)
        self.assertEqual(test["pred"][0,0],0)
        for s in scores(test,fitted).values():
            r,take=rejection(test,s,s.max())
            self.assertFalse(take[0,0])
            self.assertEqual(r["known"]["accepted"],559)
