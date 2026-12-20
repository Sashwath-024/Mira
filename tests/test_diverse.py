import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("torch") and importlib.util.find_spec("sklearn"),"ML environment")
class Diverse(unittest.TestCase):
    def test_masked_probabilities(self):
        from mira.diverse.linear import np,loss
        z=np.array([[1.,0.,9999.],[1.,3.,-900.]])
        mask=np.array([[True,True,False]]*2)
        w=np.array([1.,3.])
        y=np.array([0,1])
        v,g=loss(z,y,w,mask)
        self.assertAlmostEqual(v,np.log1p(np.exp(-1))+3*np.log1p(np.exp(-2)))
        np.testing.assert_array_equal(g[:,2],0.)
        np.testing.assert_allclose(g.sum(1),0.,atol=1e-12)
        z[0,1]+=1e-6
        self.assertAlmostEqual((loss(z,y,w,mask)[0]-v)/1e-6,g[0,1],places=5)

    def test_masses(self):
        from mira.diverse.linear import design,np
        tr=[[0,p,d,0,0,y,v] for p,d in (("a","a1"),("b","b1"),("b","b2")) for y,v in ((0,"1"),(0,"2"),(2,"1"))]
        y,w,mask=design(tr)
        np.testing.assert_allclose(w,[1500,1500,3000,750,750,1500,750,750,1500])
        self.assertTrue(mask[:,2].all())
        self.assertFalse(mask[:,1].any())

    def test_equal_group(self):
        from mira.diverse.evaluate import groupscore,np
        # For the first case, two correct versions of family 0 and one wrong family 1 give 50%.
        a=groupscore([1,1,0,1,1,0,1],list("aaaabbb"),list("1112222"),[0,0,1,1,0,1,5])
        np.testing.assert_allclose(a,[.75,.5])

    def test_abstentions(self):
        from mira.diverse.evaluate import summarize,np
        y=np.array([0,1,5,6])
        v=summarize(y==0,np.ones(4,bool),y,y,np.array([False,True,False,True]))
        self.assertEqual(v["accuracy"],.5)
        self.assertEqual(v["selective"],0.)
        self.assertEqual(v["outside"]["qwen"]["accepted"],0)
        self.assertEqual(v["outside"]["deepseek"]["accepted"],1)

    def test_permutation(self):
        from mira.diverse.fusion import np,outputs,FUSED
        p=dict(scale=np.ones(5),w=np.arange(5),linear=np.ones(3))
        a=np.random.default_rng(8).normal(size=(4,5))
        scores={k:a.copy() for k in (*FUSED,"complete")}
        order=[4,0,3,1,2]
        left=outputs(p,scores)
        right=outputs(p,{k:v[:,order] for k,v in scores.items()})
        for k,v in right.items():
            np.testing.assert_allclose(left[k][:,order],v)
