"""Synthetic and manifest-only tests. No model calls or access to holdouts."""
import copy
import importlib.util
import unittest
from collections import Counter

from mira.pilot2.audit import clean,normalized
from mira.pilot2.collect import CFG,LABELS,PARENTS,cells,seed,prompt,valid


class Design(unittest.TestCase):
    def test_grid(self):
        plan=list(cells())
        self.assertEqual(len(plan),640)
        self.assertEqual(len(set(map(seed,plan))),640)
        self.assertEqual(set(Counter(k[0] for k in plan).values()),{128})
        self.assertEqual(set(Counter(k[1] for k in plan).values()),{20})
        self.assertEqual(len(set(prompt(i,v) for i in range(32) for v in "AB")),64)
        counts=Counter((domain,change) for domain,_,change in PARENTS)
        self.assertEqual(len(counts),16)
        self.assertEqual(set(counts.values()),{2})

    def test_limits(self):
        c=next(cells())
        row=dict(seed=seed(c),cap=256,cell=list(c),system=CFG["system"],user=prompt(c[1],c[2]),
                 result=dict(generation_settings=dict(CFG["settings"],seed=seed(c),n_predict=256),
                             tokens_evaluated=12,stop_type="eos",truncated=False,content="example"))
        self.assertTrue(valid(row,c,256))
        for delta in [dict(stop_type="limit"),dict(content=" "),dict(truncated=True)]:
            tmp=copy.deepcopy(row)
            tmp["result"].update(delta)
            self.assertFalse(valid(tmp,c,256))
        row["result"]["generation_settings"]["temperature"]=0.5
        with self.assertRaises(ValueError):
            valid(row,c,256)

    def test_blinding(self):
        self.assertEqual(normalized("É   abc\tDEF"),"? abc def")
        self.assertNotIn("qwen",clean("Qwen2.5 by Alibaba").lower())
        self.assertNotIn("SmolLM",clean("SmolLM2"))


@unittest.skipUnless(importlib.util.find_spec("torch"),"ML dependencies required")
class Metrics(unittest.TestCase):
    def test_sign_flips(self):
        from mira.pilot2.metrics import contrast,scores
        a={(LABELS[0],p,"A",1):LABELS[0] for p in range(32)}
        b={k:LABELS[1] for k in a}
        self.assertEqual(contrast(a,b)["two_sided_p"],2/256)
        self.assertEqual(contrast(a,a)["two_sided_p"],1)
        self.assertEqual(scores(a)["interval95"],[1.,1.])
        b.pop(next(iter(b)))
        with self.assertRaises(ValueError):
            contrast(a,b)

    def test_padding(self):
        from mira.pilot2.network import Network,encode,torch
        net=Network(True).eval()
        texts=["an example","x"]
        with torch.no_grad():
            torch.testing.assert_close(net(encode(texts,32)),net(encode(texts,256)))

    def test_matching(self):
        from mira.pilot2.evaluate import transform,paired
        texts={c:transform("An example with at least thirty two bytes here "+c[0],"strict") for c in cells()}
        self.assertEqual({len(t.encode()) for t in texts.values()},{32})
        with self.assertRaises(ValueError):
            transform("short","strict")
        train=[k for k in texts if k[1]>=4]
        held=[k for k in texts if k[1]<4]
        ordered,interaction=paired(texts,train,held,False)
        self.assertEqual(ordered[1],interaction[1])
        self.assertEqual(len(ordered[1]),40)
        repeat,=paired(texts,train,held,True)
        self.assertEqual(len(repeat[1]),20)
