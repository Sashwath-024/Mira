import unittest
import importlib.util

@unittest.skipUnless(importlib.util.find_spec("sklearn"),"ML environment")
class Current(unittest.TestCase):
    def test_masks(self):
        from mira.current.data import mask
        for s in ("Claude Opus 5.5","gpt-6.3-astra","Gemini 4 Neon","OpenAI","Claude Fable 5.2"):
            self.assertFalse(any(x in mask(s).lower() for x in ("claude","astra","neon","openai","fable","gemini","gpt")))
        self.assertEqual(mask("x"*32769),"")
        self.assertEqual(mask("<think>hidden</think>"),"")

    def test_panel_collision(self):
        from mira.current.data import Row,split
        a=[Row("fit","a","x","gpt-6","same long answer of twenty chars"),Row("fit","a","x","claude-5","ok")]
        self.assertEqual(split(a,[a[0]._replace(source="test")]),[])
        self.assertEqual(split(a,[a[1]._replace(source="test")]),a)

    def test_invalid_abstains(self):
        from mira.current.family import metrics,Row,np
        a=[Row("x","0","one","gpt-6",""),Row("x","0","two","outside","valid")]
        out=metrics(a,np.array([[1,0,0],[1,0,0]]),np.array([1.,.9]),dict(strict=.99,standard=.8))
        self.assertEqual(out["known"]["right"],0)
        self.assertEqual(out["known"]["filters"]["strict"],[0,0])
        self.assertEqual(out["outside"]["filters"]["standard"],[1,0])

    def test_coverage(self):
        from mira.current.data import family,FOUR,SIX
        self.assertEqual(len(set(FOUR+SIX)),9)
        self.assertEqual({family(m) for m in SIX},{0,1,2})
        self.assertEqual(family("kimi-k3"),3)

    def test_conservative(self):
        from mira.current.consensus import decision,np
        a=np.array([[.87,.03,.02],[.92,.04,.02],[.45,.01,.02]])
        b=np.array([[.96,.03,.01],[.03,.96,.01],[.95,.04,.01]])
        y,z=decision({"prior":(a,None),"target":(b,None)})
        np.testing.assert_allclose(z,[.87,-1.,.45])
        self.assertEqual(y.tolist(),[0,1,0])
