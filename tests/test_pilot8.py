import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("sklearn"),"ML environment")
class PilotEight(unittest.TestCase):
    def test_grid(self):
        from mira.pilot8.tasks import GRID,key,KINDS
        self.assertEqual(len({q["question"] for panel in GRID for q in panel}),480)
        self.assertEqual(len({key(p,k,r) for p in range(60) for k in range(8) for r in range(3)}),1440)
        for panel in GRID:
            self.assertCountEqual([q["kind"] for q in panel],KINDS)

    def test_anonymity(self):
        import numpy as np
        from mira.pilot8.features import compare,bytegrams
        from mira.pilot8.tasks import GRID
        refs=np.array([[str(i),"text "+str(i)] for i in range(10)],object)
        self.assertEqual(list(bytegrams("3")),["3"])
        q=GRID[0][1]
        a=compare(refs,["3"],q)
        b=compare(refs[::-1],["3","totally different"],q)
        self.assertTrue(a["ok"].all())
        for k in a:
            np.testing.assert_allclose(a[k][0],b[k][0,::-1],atol=1e-10)
        self.assertFalse(compare(refs,[""],q)["ok"].any())

    def test_bounds(self):
        import numpy as np
        from mira.pilot8.evaluate import cutoff
        from mira.pilot8.model import fit,standard,center
        from mira.pilot8.tasks import PHASES
        from mira.pilot8.predict import questions
        with self.assertRaises(ValueError):
            questions(2)
        with self.assertRaises(ValueError):
            fit((PHASES["assess"],None,None))
        self.assertEqual(cutoff(np.arange(120).reshape(12,10),np.ones((12,10))),11)
        np.testing.assert_allclose(standard(np.ones((2,10))),0.)
        np.testing.assert_allclose(center(np.array([[1,3,9]]),np.array([[True,True,False]])),[[-1,1,0]])

    def test_single_prediction_and_missing_evidence(self):
        import numpy as np
        from mira.pilot8.model import infer,VARIANTS
        from mira.pilot8.features import compare
        from mira.pilot8.tasks import GRID
        from mira.pilot8.evaluate import stats,cutoff
        rng=np.random.default_rng(88)
        refs=np.array([[[[str(i)+str(k) for k in range(8)] for j in range(2)] for i in range(10)]],object)
        refs[0,1,:,0]=""
        query=refs[:,:,0].copy()
        a=compare(refs[0,:,:,0],query[0,:,0],GRID[28][0])
        model=dict(idf=np.ones(32768),coef=rng.normal(size=(10,32768)),bias=np.zeros(10))
        for k in VARIANTS:
            size=a["full" if k=="single" else k].shape[-1]
            model.update({k+"_mean":np.zeros(size),k+"_scale":np.ones(size),
                          k+"_w":rng.normal(size=size),k+"_b":np.zeros(1)})
        full=infer(model,([28],refs,query))
        for n in full:
            solo=query[:,1:2].copy()
            solo[:,:,n:]=""
            scores,match,count=infer(model,([28],refs,solo))[n]
            for name in scores:
                np.testing.assert_allclose(scores[name][0,0],full[n][0][name][0,1],atol=1e-9)
            self.assertAlmostEqual(match[0,0],full[n][1][0,1])
        self.assertAlmostEqual(full[8][1][0,1],1.)
        empty=np.zeros((12,10),dtype=int)
        self.assertEqual(cutoff(empty,empty),0.)
        r=stats(empty,empty,empty>0)
        self.assertEqual(r["correct"],0)
        self.assertEqual(r["confusion"][0][-1],12)
