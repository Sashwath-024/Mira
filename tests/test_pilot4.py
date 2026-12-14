"""Design and synthetic invariants only. Never query an endpoint or open a held test set."""
import unittest
import importlib.util

from mira.pilot4.tasks import GRID,C,KIND
from mira.pilot4.collect import seed,prompts
from mira.pilot4.read import indicators,forms


class Design4(unittest.TestCase):
    def test_panel_grid(self):
        self.assertEqual(128,len({q["prompts"][0] for panel in GRID for q in panel}))
        self.assertEqual(4096,len({seed(m,p,k,r,v) for m in range(8) for p in range(16)
                                  for k in range(8) for r in range(2) for v in range(2)}))
        for panel in GRID:
            self.assertEqual([x["kind"] for x in panel],KIND)
            for q in panel:
                for v,gold in enumerate(q["answers"]):
                    if gold is None:
                        continue
                    import json
                    response=json.dumps(dict(result=gold)) if q["mode"]=="format" and v else str(gold)
                    self.assertEqual(indicators(response,q,v)[3],1)

    def test_history(self):
        self.assertEqual(prompts(3,7,1,"native","abc")[2]["content"],"abc")
        self.assertEqual(len(prompts(3,1,1,"native","abc")),2)

    def test_views_and_code(self):
        self.assertEqual(forms("Foo  - Bar!")["format"],"w  - w!")
        self.assertEqual(forms("Foo  - Bar!")["normalized"],"foo bar")
        self.assertTrue(indicators("def solve(xs):\n for x in xs: pass",GRID[0][0],1)[3])
        self.assertFalse(indicators("def solve(xs): return xs",GRID[0][0],1)[3])
        self.assertFalse(indicators("3.5",GRID[0][2],1)[1])


@unittest.skipUnless(importlib.util.find_spec("torch"),"ML runtime")
class Replay4(unittest.TestCase):
    def test_unseen(self):
        from mira.pilot4.train import split
        seen=[]
        for i in range(4):
            parts=split(i)
            self.assertEqual(list(map(len,parts)),[8,2,2,4])
            self.assertEqual(sorted(sum(parts,[])),list(range(16)))
            seen+=parts[-1]
        self.assertEqual(sorted(seen),list(range(16)))

    def test_preference(self):
        from mira.pilot4.route import pick
        import numpy as np
        t=np.zeros((8,8,8))
        t[2,0,1]=t[2,1,0]=1
        t[5,2,3]=t[5,3,2]=1
        self.assertEqual(pick(t,np.array([.5,.5,0,0,0,0,0,0]),np.zeros(8)),2)
        self.assertEqual(pick(t,np.array([0,0,.5,.5,0,0,0,0]),np.zeros(8)),5)

    def test_replay(self):
        from mira.pilot4.route import schedules,random_orders,roll
        from mira.pilot4.train import split
        from mira.pilot4.stats import summary
        import numpy as np
        x=np.random.default_rng(4119).normal(size=(4,16,8,8,2,2,8))
        plans,u=schedules(x,random_orders())
        saved=x.copy()
        saved[0,split(0)[-1]]=0
        plans2,u2=schedules(saved,random_orders())
        self.assertEqual(u,u2)
        # First choice cannot depend on any hidden answers.
        self.assertTrue(np.array_equal(plans[0]["targeted"][:4,:,:,0],plans2[0]["targeted"][:4,:,:,0]))
        for i in range(4):
            cal=split(i)[2]
            for policy in ("random","fixed","targeted"):
                q=plans[i][policy][cal+split(i)[-1]]
                self.assertTrue((np.sort(q,axis=-1)==np.arange(16)).all())
        pred=[roll(x,plans,p)[0][32] for p in ("random","fixed","targeted")]
        self.assertEqual(len({round(summary(q)["accuracy"],9) for q in pred}),1)

    def test_hard(self):
        import numpy as np
        from mira.pilot4.route import hard_stop
        from mira.pilot4.evaluate import by_budget,cost_curve,selective
        order=np.tile(np.arange(16),(16,8,1,1))
        logits=np.zeros((16,8,8,2,2,8))
        costs=np.ones((16,8,8,2,2,4))
        costs[...,0]=100
        cumulative,curve=cost_curve(costs,order)
        self.assertEqual(curve[16]["tokens"],1600)
        report=by_budget(logits,costs,order,3600)
        self.assertEqual(report["maximum"],600)
        self.assertEqual(selective({n:logits[:,:,0,0,:1] for n in C["budgets"]},cumulative)["coverage"],0.)
        with self.assertRaises(ValueError):
            hard_stop(np.array([3201]),3600)

    def test_padding(self):
        import torch
        from mira.pilot4.train import ByteCNN
        net=ByteCNN().eval()
        x=torch.tensor([[65,66,0,0,0],[42,43,44,45,46]])
        with torch.no_grad():
            self.assertTrue(torch.allclose(net(x)[0],net(x[:1,:2])[0],atol=1e-6))

    def test_diagnostics(self):
        import numpy as np
        from mira.pilot4.diagnostics import profile,traces
        from mira.pilot4.route import BUDGETS
        ids=np.zeros((16,8,8,2,2),int)
        rows={0:dict(ok=True,flags=[0]*25,text="a",rendered="prompt")}
        x=np.zeros((*ids.shape,8))
        d=profile(rows,[0],ids,dict.fromkeys(("raw","format","normalized","fusion","behaviour","length"),x),
                  {0:dict(values=np.zeros((8,8,8)))})
        self.assertEqual(d["common"]["common_calls"],512)
        pred={n:np.eye(8)[None,:,None,:].repeat(16,0)*10 for n in BUDGETS}
        log,s=traces(np.zeros((16,8,1,16),int),pred,np.ones((16,8,1,32,4)))
        self.assertEqual((s["correct"],s["selected"]),(128,128))
        self.assertEqual(sum(row["action"]=="accept" for row in log),128)

    def test_signflip(self):
        from mira.pilot4.stats import compare
        self.assertEqual(compare([1]*16,[0]*16)["p"],2/65536)
        self.assertEqual(compare([0]*16,[0]*16)["p"],1)
