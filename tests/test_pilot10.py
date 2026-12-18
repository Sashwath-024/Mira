import unittest,importlib.util


@unittest.skipUnless(importlib.util.find_spec("sklearn"),"ML environment")
class Ten(unittest.TestCase):
    def test_channels(self):
        from mira.pilot10.oss import final
        tag="<|channel|>final<|message|>"
        head="<|channel|>analysis<|message|>placeholder<|end|><|start|>assistant"
        self.assertEqual(final(head+tag+"ok<|return|>"),"ok")
        self.assertEqual(final(tag+"direct"),"direct")
        for bad in ("text","unclosed"+tag+"bad",tag+tag+"two",head,tag+"<|start|>"):
            self.assertEqual(final(bad),"")

    def test_expansion(self):
        import numpy as np
        from mira.pilot10.expand import compare,original,GRID
        a=np.array([[str(i),"sample"] for i in range(12)])
        x=compare(a[:10],["3"],GRID[0][1])
        y=original(a[:10],["3"],GRID[0][1])
        for k in x:
            np.testing.assert_array_equal(x[k],y[k])
        for size in (11,12):
            z=compare(a[:size],["3"],GRID[0][1])
            self.assertEqual(z["full"].shape,(1,size,x["full"].shape[-1]))

    def test_causal(self):
        import numpy as np
        from mira.pilot10.evaluate import route,file
        from mira.pilot10.rank import slot,RANK
        values=np.random.default_rng(99).normal(size=(8,10))
        for mode in ("adaptive","shuffled","ranked"):
            route1=route(slot(28),mode,file(RANK),values.__getitem__)
            self.assertEqual(sorted(route1),list(range(8)))
            y=values.copy()
            y[route1[3:]]*=-10
            self.assertEqual(route1[:4],route(slot(28),mode,file(RANK),y.__getitem__)[:4])
