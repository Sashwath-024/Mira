import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("torch"),"ML environment required")
class Replay(unittest.TestCase):
    def test_splits(self):
        from mira.pilot3.fit import split
        for i in range(10):
            a,b,c=split(i)
            self.assertEqual(list(map(len,(a,b,c))),[7,2,1])
            self.assertEqual(sorted(a+b+c),list(range(10)))
            self.assertEqual(c,[i])

    def test_information_and_privacy(self):
        import numpy as np
        from mira.pilot3.sequence import select,gain
        table=np.full((8,5,4),0.25)
        table[4,:,0]=[.6,.6,.1,.1,.1]
        table[4,:,1]=[.1,.1,.6,.6,.6]
        table/=table.sum(-1,keepdims=True)
        self.assertGreater(gain(table,np.full(5,.2))[4],0)
        events=[]
        def reveal(k):
            self.assertNotIn(k,events)
            events.append(k)
            return 0
        fixed=select(table,None,False)
        adaptive=select(table,reveal,True)
        self.assertEqual(adaptive,events)
        self.assertEqual(sorted(adaptive),list(range(8)))
        self.assertEqual(fixed[0],4)
        self.assertEqual(adaptive[0],4)

    def test_order_and_calibration(self):
        import numpy as np
        from mira.pilot3.sequence import accumulate,calibrate
        rng=np.random.default_rng(8)
        x=rng.normal(size=(8,2,5))
        order=np.stack([np.arange(8),np.arange(7,-1,-1)])
        np.testing.assert_array_equal(accumulate(x,order,16)[0],accumulate(x,order,16)[1])
        np.testing.assert_array_equal(accumulate(x,order,1)[0],x[0,0])
        self.assertEqual(calibrate(np.eye(5)[None,:,None,:]),.25)
        self.assertEqual(calibrate(-np.eye(5)[None,:,None,:]),16)

    def test_panel_units(self):
        import numpy as np
        from mira.pilot3.stats import score,compare,uncertainty
        x=np.broadcast_to(np.eye(5)[None,:,None,:],(10,5,20,5))
        self.assertEqual(score(x)["accuracy"],1.)
        self.assertEqual(compare(score(x),score(-x))["p"],2/1024)
        self.assertEqual(compare(score(x),score(x))["p"],1.)
        self.assertAlmostEqual(uncertainty(x*0)["brier"],.8)

    def test_length_projection(self):
        import numpy as np
        from mira.pilot3.lengths import design,residual,match_weights
        from scipy.sparse import csr_matrix
        texts=["a"*n for n in range(1,30)]
        feat=csr_matrix(design(texts))
        a,b=residual(texts,texts,feat,feat)
        self.assertLess(abs(a).max(),1e-8)
        self.assertLess(abs(b).max(),1e-8)
        y=np.array([0,0,1,2,3,4])
        w=match_weights(["aaa"]*6,y,["a"]*6)
        np.testing.assert_array_equal(np.bincount(y,weights=w),np.ones(5))
