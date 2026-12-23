import unittest
import numpy as np
from mira.unified import collect969 as c,tiers969 as t


class TierTests(unittest.TestCase):
    def test_company(self):
        for a,j in (("openai/o3",0),("gpt-5.5",0),("google/gemma-4-31b-it",2),("claude-opus-4-8",1),("moonshotai/kimi-k2.5",3),("qwen_qwq-32b",4),("deepseek-r1",5),("tngtech/deepseek-r1t-chimera",6),("grok-4.5",6),("allenai/olmo-3.1-32b-think",6)):self.assertEqual(c.company(a),j,a)
        self.assertEqual(c.tau_label("gpt-5-2-none_sierra_2026-02-26"),"gpt-5.2");self.assertIsNone(c.tau_label("qwen3-8-max_sierra_2026-08-04"));self.assertEqual(c.tau_label("kimi-k3_sierra_2026-08-04"),"kimi-k3")

    def test_lowest_cut(self):
        s=np.arange(200)[::-1].astype(float);right=np.r_[np.ones(100),np.zeros(100)].astype(bool)
        self.assertEqual(t.lowest(s,right,np.ones(200),.8),75.);self.assertEqual(t.lowest(s,~right,np.ones(200),.8),float("inf"))

    def test_weights(self):
        w=t.weigh(np.array(["a"]*4),np.array([0,0,1,2]),np.array(["x","y","z","q"]));np.testing.assert_allclose(w,[.25,.25,.25,.25])


if __name__=="__main__":unittest.main()
