import unittest,importlib.util


@unittest.skipUnless(importlib.util.find_spec("torch") and importlib.util.find_spec("sklearn"),"ML environment")
class Atlas(unittest.TestCase):
    def test_formula(self):
        import torch
        from mira.atlas.network import aggregate
        ll=torch.tensor([[[0.,-1.,-2.],[2.,2.,2.]]])
        mask=torch.tensor([[True,False]])
        a,b=aggregate(ll,mask)
        expected=sum(torch.tensor([0.,-1.,-3.]).div(t).exp() for t in (1,2,4,8))/4
        torch.testing.assert_close(a[0],expected)
        torch.testing.assert_close(b[0],ll[0,0])
        torch.testing.assert_close(a,aggregate(ll+100,mask)[0])

    def test_adapter(self):
        import torch
        from mira.atlas.network import Adapter
        x=torch.randn(3,4,8)
        base=torch.nn.Linear(8,6)
        a=Adapter(base,rank=3).eval()
        torch.testing.assert_close(a(x),base(x))
        a.source=2
        a(x).sum().backward()
        self.assertIsNone(base.weight.grad)
        self.assertEqual(int(a.up.grad[:2].count_nonzero()),0)
        self.assertGreater(int(a.up.grad[2].count_nonzero()),0)
        with torch.no_grad():
            a.up[2].fill_(1)
        self.assertFalse(torch.equal(a(x),base(x)))
        a.source=4
        torch.testing.assert_close(a(x),base(x))

    def test_grouping(self):
        import numpy as np
        from mira.atlas.evaluate import compare,metrics
        y=np.tile(np.arange(5),300)
        k=np.repeat(np.arange(300),5)
        d=np.repeat(["a","b"],750)
        p=np.eye(5)[y]
        ok=np.ones(len(y),bool)
        r=compare(dict(fusion=p,full=np.roll(p,1,axis=1)),y,d,k,ok)
        self.assertEqual(r["interval"],[1.,1.])
        y[0]=5
        ok[1]=False
        r=metrics(p,y,d,ok,1.,ok)
        self.assertEqual(r["correct"],1498)
        self.assertEqual(r["confidence"]["outside"]["Qwen"]["accepted"],1)
        self.assertEqual(r["confusion"][1][5],1)

    def test_followup(self):
        from mira.atlas.probes import GENRES,prompt
        for name in GENRES:
            self.assertIn("Elmford",prompt(name))
