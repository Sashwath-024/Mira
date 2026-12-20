import unittest,importlib.util


@unittest.skipUnless(importlib.util.find_spec("torch") and importlib.util.find_spec("sklearn"),"ML environment")
class Passive(unittest.TestCase):
    def test_display(self):
        from unittest.mock import Mock
        from mira.single.desktop import App
        for t in ("  ","yes","<think>hidden</think>answer","a"*32769):
            app=Mock()
            app.text.get.return_value=t
            App.compare(app)
            app.result.configure.assert_called_once_with(text="")
            app.classify.assert_not_called()
            app.run.configure.assert_not_called()

    def test_cut_ties(self):
        from mira.single.models import thresholds
        import numpy as np
        a=np.tile([.5,.25,.25,0],(20,1))
        a[0]=.25
        cut=thresholds({"a":a})["a"]
        self.assertEqual(cut,.5)
        self.assertEqual(int((a.max(1)>=cut).sum()),19)

    def test_inputs(self):
        from mira.single.data import clean
        from mira.single.net import tensor
        self.assertNotIn("OpenAI",clean("OpenAI GPT-5"))
        self.assertFalse(clean("<think>private</think>answer"))
        x=tensor(["z"*512+"x","é",""])
        self.assertEqual(x.shape,(3,512))
        self.assertEqual(x[0,-1],ord("x")+1)
        self.assertFalse(x[2].any())
        self.assertEqual(int((x[1]!=0).sum()),2)

    def test_open_set(self):
        from mira.single.evaluate import measure
        import numpy as np
        p=np.eye(4)[[0,1,2,3,3,0]]
        m=measure(p,np.arange(6),np.array([0,1,1,1,1,1],bool),.5)
        self.assertEqual(m["accepted"],3)
        self.assertEqual(m["correct"],3)
        self.assertEqual(m["false_accept"],2)
        self.assertEqual(m["confusion"][0][4],1)

    def test_pairing(self):
        from mira.single.evaluate import paired,NEW
        import numpy as np
        y=np.tile(np.arange(4),6)
        d=np.repeat(NEW,8)
        s=np.full(len(y),"novel")
        k=np.repeat(np.arange(6),4)
        p=np.eye(4)[y]
        q=np.roll(p,1,axis=1)
        a=paired(p,q,np.full(len(y),"a"),y,s,k,d)
        self.assertEqual(a["delta"],1.)
        self.assertEqual(a["interval"],[1.,1.])
