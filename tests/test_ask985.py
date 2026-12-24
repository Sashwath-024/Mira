"""Study 985: new example lists are read, checked and weighted by the study 982 rule."""
import tempfile,unittest
from pathlib import Path
import numpy as np
from mira.ask import enroll985 as e

class Enroll(unittest.TestCase):
    def lists(self,n):r=np.random.default_rng(1);return "\n".join(", ".join(map(str,r.integers(1,356,300))) for _ in range(n))
    def read(self,text):
        with tempfile.TemporaryDirectory() as t:p=Path(t)/"a.txt";p.write_text(text,encoding="utf-8");return e.read(p)
    def test_weights(self):
        old=dict(X=np.zeros((40,930)),**{k:np.array([x]*40) for k,x in dict(model="kimi-k3.1-pro",env="a",route="b",effort="none",source="ref").items()})
        for n,rows in ((3,3),(4,20),(8,16)):  # 40 old lists: four count five times each, eight count twice
            D=e.add(old,self.read("# kimi-k3.1-pro | Kimi app, thinking\n"+self.lists(n)));self.assertEqual(len(D["X"]),40+rows);self.assertEqual({len(v) for v in D.values()},{40+rows})
    def test_refuses_unknown_model(self):
        with self.assertRaises(AssertionError):self.read("# kimi-k9 | app\n"+self.lists(1))
if __name__=="__main__":unittest.main()
