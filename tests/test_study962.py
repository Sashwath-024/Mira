import unittest
from collections import Counter
import numpy as np
from mira.unified import roster962 as ro,collect962 as co,collect963 as be,bank962,score962 as sc


def reply(model,text="A plain answer with enough words.",**kw):
    return dict(model=model,question="Why?",response_status="success",
                response=dict(model=model.split("/")[1],choices=[dict(finish_reason="stop",message=dict(role="assistant",content=text))]),**kw)


class RosterTests(unittest.TestCase):
    def test_groups_are_disjoint(self):
        groups=[{co.full(m) for m in ro.KNOWN},*map(set,(ro.NEG_TRAIN,ro.NEG_CAL,ro.NEW_FAMILY,ro.SIBLING,ro.CONFIRM))]
        self.assertEqual(sum(map(len,groups)),len(set().union(*groups)))
        self.assertEqual(len(ro.KNOWN),32);self.assertEqual(len(ro.FAMILY),32)

    def test_new_families_never_train(self):
        orgs={m.split("/")[0] for m in ro.NEG_TRAIN+ro.NEG_CAL}
        self.assertFalse(orgs&{m.split("/")[0] for m in ro.NEW_FAMILY})


class CollectTests(unittest.TestCase):
    def test_returned_version_must_match(self):
        name="google/gemini-4-neon";c=Counter()
        self.assertTrue(co.text(reply(name),name,c))
        bad=reply(name);bad["response"]["model"]="gemini-4-carbon"
        self.assertIsNone(co.text(bad,name,c));self.assertEqual(c["version"],1)

    def test_unfinished_and_tool_replies_are_dropped(self):
        name="google/gemini-4-neon";c=Counter()
        a=reply(name);a["response"]["choices"][0]["finish_reason"]="length"
        self.assertIsNone(co.text(a,name,c));self.assertEqual(c["unfinished"],1)
        a=reply(name);a["response"]["choices"][0]["message"]["tool_calls"]=[{}]
        self.assertIsNone(co.text(a,name,c));self.assertEqual(c["nontext"],1)

    def test_dated_versions_stay_distinct(self):
        self.assertFalse(co.same("deepseek-v4.1-flash","deepseek/deepseek-v4.1-flash-1017"))
        self.assertTrue(co.same("claude-opus-5-5-20261001","anthropic/claude-opus-5.5"))

    def test_bench_labels(self):
        self.assertEqual(be.label("anthropic/claude-opus-5.5"),"claude-opus-5-5")
        self.assertIsNone(be.label("stealth/mystery"))
        self.assertTrue(be.held("anything","meta"))
        for m in ro.CONFIRM:self.assertTrue(be.held(m.split("/")[1],m.split("/")[0]),m)


class ScoreTests(unittest.TestCase):
    def test_passage_is_deterministic_and_from_reply(self):
        t="\n\n".join("Paragraph %d "%i+"word "*60 for i in range(20))
        a=bank962.passage(t,"k");self.assertEqual(a,bank962.passage(t,"k"));self.assertIn(a,t)
        self.assertEqual(bank962.passage("short","k"),"")

    def test_retention_weights_sources_equally(self):
        big=np.linspace(0,1,1001);small=np.linspace(2,3,11)
        cut=sc.retain([big,small],.9)
        kept=((big>=cut).mean()+(small>=cut).mean())/2
        self.assertAlmostEqual(kept,.9,places=2)

    def test_fuse_normalises(self):
        z=sc.fuse(np.random.default_rng(1).normal(size=(4,3,33)),"both")
        np.testing.assert_allclose(np.exp(z).sum(1),1)


class RejectTests(unittest.TestCase):
    def test_weights_balance_sources_and_releases(self):
        from mira.unified import reject964 as rj
        src=np.array(["a"]*5+["b"]*2);rel=np.array(["x"]*4+["y"]+["z"]*2);w=rj.weights(src,rel)
        self.assertAlmostEqual(w.sum(),1);self.assertAlmostEqual(w[src=="a"].sum(),.5);self.assertAlmostEqual(w[4],.25)

    def test_summary_is_finite_and_agreement_flagged(self):
        from mira.unified import reject964 as rj
        z=rj.norm(np.random.default_rng(2).normal(size=(3,33))*9);x=rj.summary(z,z,["a","b {}","c"*900])
        self.assertTrue(np.isfinite(x).all());self.assertTrue((x[:,18]==1).all());np.testing.assert_allclose(x[:,19],0,atol=1e-9)


if __name__=="__main__":unittest.main()
