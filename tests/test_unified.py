import unittest
from importlib.util import find_spec

@unittest.skipUnless(find_spec("sklearn"),"ML environment")
class UnifiedTests(unittest.TestCase):
    def test_canonical(self):
        from mira.unified.exact import canonical
        self.assertEqual(canonical('{"z":2, "a": 3}'),'{"a":3,"z":2}')
        self.assertEqual(canonical("  prose "),"  prose ")
        self.assertEqual(canonical("{oops"),"{oops")

    def test_masked_loss(self):
        from mira.unified.exact import design,np,loss,TARGETS,Row
        sample=lambda j:Row("choice","g","x",TARGETS[j],"abc")
        ts,y,w,allowed=design({"a":[sample(0),sample(1),sample(1)],"b":[sample(1),sample(2)]})
        self.assertEqual(allowed.shape,(5,20))
        self.assertAlmostEqual(w.sum(),4000)
        _,grad=loss(np.zeros((5,20)),y,w,allowed)
        self.assertTrue((grad[~allowed]==0).all())
        self.assertAlmostEqual(w[0],w[1]+w[2])

    def test_gata(self):
        from mira.unified.gata import first
        self.assertEqual(first("\t\t'user_question': 'secret',\n\t\t'AI_response': 'sample answer’\n\t}"),"sample answer")
        self.assertFalse(first("\t\t'AI_response': 'a@b.com’\n\t}"))
        self.assertFalse(first("\t\t'AI_response': 'unfinished"))

    def test_membership(self):
        from mira.unified.screen import np,membership
        d=np.array([[0.,1.],[0.,-1.]])
        q=membership(d,np.array([.9,.9]),dict(w=np.array([0.,1.]),b=0.))
        self.assertGreater(q[0],q[1])
        self.assertTrue((q<=.9).all())
