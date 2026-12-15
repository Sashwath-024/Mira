"""Synthetic invariants. No network, task answers or held study data."""
import unittest
import importlib.util
import json
from mira.pilot5.tasks import GRID,modes,PAIRS,key,spec
from mira.pilot5.study import schedule


class Grid5(unittest.TestCase):
    def test_allocation(self):
        self.assertEqual(len(set(PAIRS)),48)
        self.assertEqual(len({q["prompt"] for panel in GRID for q in panel}),384)
        for large,size in [(False,9472),(True,384)]:
            all_keys=set()
            for m,g,jobs in schedule(large):
                for p,e in jobs:
                    self.assertEqual(g,p if p>=24 else 20 if p>=20 else 16 if p>=16 else 0)
                    self.assertNotIn((m,p,e),all_keys)
                    all_keys.add((m,p,e))
            self.assertEqual(8*len(all_keys),size)

    def test_matched(self):
        seen={}
        for p in range(48):
            for k in range(8):
                for mode in modes(p):
                    self.assertIn(GRID[p][k]["prompt"],spec(p,k,mode)[0][-1]["content"])
                    for m in range(9):
                        second=(mode=="repeat" or (p<16 and mode=="tight"))
                        cell=(m,p,k,second)
                        self.assertEqual(seen.setdefault(key(m,p,k,mode),cell),cell)
        self.assertEqual(len(seen),4608)


@unittest.skipUnless(importlib.util.find_spec("torch"),"ML runtime")
class Analysis5(unittest.TestCase):
    def test_verifier(self):
        from mira.pilot5.evidence import features
        for panel in GRID:
            for q in panel:
                v=q["key"]
                if v is None:
                    continue
                txt=json.dumps({"result":v}) if q["kind"]=="json" else str(v)
                self.assertEqual(features(txt,q)[1],1)
                self.assertEqual(features("violet",q)[1],0)
                self.assertEqual(len(features(txt,q)),23)

    def test_pool(self):
        import numpy as np
        from mira.pilot5.models import pool
        x=np.arange(24*8*8).reshape(24,8,8,1)
        for n in [1,2,4,8,16,24,32,64]:
            v=pool(x,n)
            self.assertEqual(len(np.unique(v)),v.size)
            self.assertEqual(v.shape,(min(24,192//n),8,n,1))
            for m in range(8):
                self.assertTrue(np.all((v[:,m]//8)%8==m))

    def test_stop(self):
        import numpy as np
        from mira.pilot5.evaluate import trajectory
        from mira.pilot5.stats import BUDGETS,contrast
        a={f"base-{n}-raw":np.tile(np.eye(8)*8,(min(24,192//n),1,1)) for n in BUDGETS}
        result=trajectory(a,"base","raw",64)
        self.assertEqual((result["total"],result["accepted"],result["mean_slots"]),(24,24,4))
        a["base-4-raw"]*=0
        self.assertEqual(trajectory(a,"base","raw",64)["mean_slots"],15.)
        self.assertEqual(contrast([1]*24,[0]*24)["p"],2/2**24)
        self.assertEqual(contrast([.125]*24,[.125]*24)["p"],1)

    def test_permutation(self):
        import torch
        from mira.pilot5.net import EvidenceSet,metric
        net=EvidenceSet().eval()
        z=torch.randn(8,8,1048)
        z[:,:,-1]=1
        z[0,:,-1]=0
        z[1,4:,-1]=0
        with torch.inference_mode():
            a,h=net(z)
            b,_=net(z.flip(1))
            self.assertTrue(torch.allclose(a,b,atol=1e-5))
            self.assertTrue(torch.isfinite(metric(h,torch.arange(8))))
            self.assertEqual(a[0].abs().sum(),0.)

    def test_guards(self):
        from mira.pilot5.search import accepts
        a=dict(accuracy=.4,macro_f1=.4,ece=.1,coverage=1.)
        self.assertFalse(accepts([a],[a]))
        self.assertTrue(accepts([a],[dict(a,accuracy=.5)]))
        self.assertFalse(accepts([a],[dict(a,accuracy=.5,ece=.2)]))

    def test_rerank(self):
        import numpy as np
        from mira.pilot5.models import specialist
        flat=np.eye(8)[None]*2
        flat[:,:,6]+=.5
        val,mask=specialist(flat,np.tile([0.,3.],(1,8,1)))
        self.assertTrue(np.array_equal(val[~mask],flat[~mask]))
        self.assertEqual(val[0,1].argmax(),6)
        self.assertTrue(np.allclose(np.exp(val).sum(-1),np.exp(flat).sum(-1)))

    def test_full_synthetic(self):
        import numpy as np
        from types import SimpleNamespace
        from mira.pilot5.models import Bank
        from mira.pilot5.net import EvidenceSet
        from mira.pilot5.evaluate import attach,at,compare_blocks,trajectory
        from threadpoolctl import threadpool_limits
        import torch
        torch.set_num_threads(2)
        def blocks(n):
            rng=np.random.default_rng(n)
            y=np.tile(np.repeat(np.arange(8),8),n)
            return SimpleNamespace(ids=list(range(8)),labels=y,shape=(n,8,8),
                flags=rng.random((len(y),23)),cost=np.ones((n,8,8)),
                texts=np.array(["Synthetic term "+str(i) for i in y]),good=np.ones(len(y),bool))
        with threadpool_limits(1):
            model=Bank(blocks(3),blocks(3),full=True)
            control=Bank(blocks(3),blocks(3))
            networks={k:[EvidenceSet().eval() for _ in range(3)] for k in ("attention","contrastive")}
            cal=attach(model,control,blocks(4),networks)
            d={n:at(cal,n,.5,networks) for n in (1,2,4,8)}
            held=blocks(24)
            arrays={}
            results=compare_blocks(held,attach(model,control,held,networks),d,.5,networks,"new",arrays)
            self.assertEqual(results[64]["methods"]["raw"]["accuracy"],1.)
            self.assertEqual(trajectory(arrays,"new","joint",64)["total"],24)
            json.dumps(results)
