"""Synthetic tests. No study answers are loaded."""
import unittest,importlib.util
from mira.pilot6.tasks import key,GRID,WORDS,AUX,TEST,variants,spec
from mira.pilot6.collect import schedule


class Collection6(unittest.TestCase):
    def test_jobs(self):
        sessions=list(schedule(range(12)))
        self.assertEqual(len(sessions),510)
        self.assertEqual(sum(len(jobs) for _,_,jobs in sessions),1400)
        self.assertEqual(len({key(m,p,k) for m,_,jobs in sessions for p,e in jobs for k in range(10)}),8000)
        self.assertEqual(len({q["prompt"] for panel in GRID+list(WORDS.values()) for q in panel}),760)
        for m,g,jobs in sessions:
            for p,e in jobs:
                if m>=10:
                    self.assertEqual(e,"blind")
                self.assertEqual(g,p if p>=32 else 24 if p>=24 else 16 if p>=16 else 0)

    def test_controls(self):
        for p in AUX:
            for k in range(10):
                a,t=spec(p,k,"base")
                b,v=spec(p,k,"cool")
                self.assertEqual(a,b)
                self.assertNotEqual(t,v)
                self.assertEqual(a[1],spec(p,k,"blind")[0][1])
                self.assertEqual(GRID[p][k]["kind"],WORDS[p][k]["kind"])


@unittest.skipUnless(importlib.util.find_spec("torch"),"ML runtime")
class Analysis6(unittest.TestCase):
    def test_causal(self):
        import numpy as np
        from mira.pilot6.policy import learn,route,ORDERS
        rng=np.random.default_rng(64)
        shape=(8,10,10)
        types=np.broadcast_to(np.arange(10),shape)
        tab=learn([(rng.normal(size=(*shape,10)),types) for _ in range(2)])
        self.assertTrue(np.allclose(tab["offset"],-tab["offset"].swapaxes(1,2)))
        for mode in ORDERS:
            calls=[]
            x=rng.normal(size=(10,10))
            def reveal(i):
                calls.append(i)
                return x[i]
            order,values=route(mode,np.arange(10),reveal,tab)
            self.assertEqual(len(set(calls)),8)
            self.assertEqual(calls,order.tolist())
            self.assertEqual(calls[:4],[0,1,2,3])
            x[order[5:]]=999
            modified,other=route(mode,np.arange(10),lambda i:x[i],tab)
            self.assertTrue(np.array_equal(order[:6],modified[:6]))
            self.assertTrue(np.allclose(values[:5],other[:5]))

    def test_evidence(self):
        import numpy as np
        from mira.pilot6.stats import primary,metrics,rejection,temperature
        a=np.tile(np.eye(10)*4,(40,1,1))
        b=a.copy()
        b[:,1,:]=0
        self.assertEqual(primary(a,b)["p"],2/2**40)
        self.assertEqual(primary(a,a)["p"],1.)
        self.assertEqual(metrics(a)["accuracy"],1)
        with self.assertRaises(ValueError):
            metrics(a[:,:2])
        out=rejection(a[:16],a,np.zeros((40,2,10)),1,
                      (np.zeros((16,10)),np.zeros((40,10)),np.ones((40,2))))
        self.assertEqual(out["inclusion"],1)
        self.assertEqual(out["rules"]["distance"]["false_accept"],[0.,0.])

    def test_masks(self):
        import torch,numpy as np
        from mira.pilot6.models import infer,EvidenceSet
        model=EvidenceSet(10).eval()
        x=np.random.default_rng(6).normal(size=(2,2,8,1048)).astype("float32")
        x[:,:,:,-1]=1.
        x[0,0,:,-1]=0.
        x[0,1,3:,-1]=0.
        a=infer([model],x)
        b=infer([model],x,np.ones((2,2,8)))
        self.assertTrue(np.allclose(a,b,atol=1e-5))
        self.assertTrue(np.isfinite(b).all())
        self.assertEqual(float(abs(a[0,0,0]).sum()),0.)

    def test_aggregate(self):
        import numpy as np
        from mira.pilot6.policy import aggregate
        from mira.pilot6.evaluate import group
        t=dict(corr=np.zeros((10,10)),offset=np.zeros((10,10,10)),reliability=np.ones((10,10,10)))
        row=np.arange(10)*.2
        a=aggregate([row],[0],t)
        self.assertTrue(np.allclose(a,aggregate([row,np.zeros(10)],[0,2],t)))
        self.assertEqual(a.argmax(),9)
        self.assertEqual(group(np.tile(row,(40,1)),8).shape,(5,10))

    def test_end_to_end_synthetic(self):
        from types import SimpleNamespace
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from threadpoolctl import threadpool_limits
        import numpy as np
        import torch
        import json
        from mira.pilot6.models import Bank
        from mira.pilot6.policy import learn
        from mira.pilot6.evaluate import bundle,decisions
        rng=np.random.default_rng(42)
        def block(n,e,count=10):
            y=np.tile(np.repeat(np.arange(count),10),n)
            shape=(n,count,10)
            return SimpleNamespace(ids=list(range(count)),panels=list(range(n)),env=e,y=y,
                good=np.ones(len(y),bool),shape=shape,cost=np.ones(shape),
                text=np.array(["Synthetic output "+str(i) for i in y],object),
                embedding=np.eye(10)[y],kind=np.broadcast_to(np.arange(10),shape))
        torch.set_num_threads(2)
        with TemporaryDirectory() as tmp,threadpool_limits(1):
            bank=Bank(block(16,"base"),block(16,"tight"),Path(tmp))
            dev=block(8,"base")
            tab=learn([(bank.raw(dev),dev.kind)]*2)
            b=block(40,"blind")
            z,orders,x=bundle(bank,b,tab)
            t={n:{k:1. for k in values} for n,values in z.items()}
            records={}
            scores,stops=decisions(b,z,orders,x,t,tab,records,"blind")
            self.assertEqual(scores[64]["methods"]["fixed"]["episodes"],50)
            self.assertEqual(scores[8]["methods"]["fixed"]["accuracy"],1.)
            self.assertEqual(stops["fixed"]["persistent"]["total"],400)
            u=bundle(bank,block(40,"blind",2),tab)[0]
            self.assertEqual(u[8]["challenge"].shape,(40,2,10))
            json.dumps(scores)
