import unittest
from mira.unified import team949 as team,agent950 as ag, locate950, project950


class TeamTests(unittest.TestCase):
    def test_provider_and_returned_match(self):
        slug="google/gemini-4-neon"
        r=dict(provider="Google AI Studio",returned_model=slug)
        self.assertEqual(team.label(slug,r),"gemini-4-neon")
        self.assertIsNone(team.label(slug,dict(r,provider="OpenAI")))
        self.assertIsNone(team.label(slug,dict(r,returned_model="google/gemini-4-carbon")))

    def test_mask_and_filter(self):
        e=dict(handle_a="AA",handle_b="BB")
        t=team.clean("AA tells BB to ask Gemini.",e)
        self.assertTrue(t)
        self.assertFalse(any(k in t for k in ["AA","BB","Gemini"]))
        self.assertFalse(team.clean("api_key = private",e))

    def test_split_priority(self):
        def row(task,label,text):
            return (task,"e",label,"a","1","peer",text)
        rows=[row("calendar","m","duplicate"),row("code_handoff","m","duplicate"),
              row("triage","m","duplicate"),row("goalpost","m","same"),
              row("calendar","m","same"),row("calendar","n","same"),
              row("code_handoff","n","already used")]
        kept,counts=team.prepare(rows,{team.ex.token("already used")})
        self.assertEqual(len(kept),4)
        self.assertEqual(kept[1][5],"")
        self.assertEqual(counts["train"]["dedup"],1)
        self.assertEqual(counts["cal"]["overlap"],1)

    def test_explicit_model_only(self):
        self.assertEqual(ag.model("sweagent-capi:gpt-6-luna"),"gpt-6-luna")
        self.assertIsNone(ag.model("auto"))
        self.assertIsNone(ag.model("gpt-6"))
        self.assertIsNone(ag.model("gpt-6-astra-latest"))

    def test_only_selected_bytes(self):
        r=locate950.View(100,12,b"abc",b"xyz")
        r.seek(12)
        self.assertEqual(r.read(3),b"abc")
        r.seek(-3,2)
        self.assertEqual(r.read(3),b"xyz")
        r.seek(11)
        with self.assertRaises(ValueError):r.read(3)

    def test_no_inference_from_session_only(self):
        m=dict(role="assistant",content="The check passed.")
        c=dict(message=m,finish_reason="stop")
        d=dict(choices=[c],model="gpt-6-luna")
        def read(data):
            return project950.parse(dict(data=data,parsed=True),"gpt-6-luna")[1]
        self.assertTrue(read(d))
        self.assertFalse(read(dict(d,model="gpt-6-astra")))
        self.assertFalse(read(dict(d,choices=[dict(c,message=None,delta=m)])))
        self.assertFalse(read(dict(d,choices=[dict(c,finish_reason="tool_calls")])))
        self.assertFalse(read(dict(d,choices=[dict(c,message=dict(m,tool_calls=[{}]))])))
        self.assertFalse(read(dict(d,choices=[c,c])))

    def test_delta_missing_label_is_not_evidence(self):
        from mira.unified.delta951 import evidence
        self.assertEqual(evidence("unknown"),"unknown")
        self.assertEqual(evidence(None),"missing")
        self.assertEqual(evidence("auto"),"unsupported")
        self.assertEqual(evidence("gpt-6-luna"),"gpt-6-luna")

    def test_missing_stop_proxy_is_separate(self):
        from mira.unified.neon952 import project
        m=dict(role="assistant",model="gemini-4-neon-high",content="Task complete.")
        row=dict(type="message",message=m)
        user=dict(type="message",message={"role":"user"})
        self.assertEqual(project([row,user])[1],[("gemini-4-neon","Task complete.","next_user")])
        self.assertEqual(project([row])[1][0][-1],"end")
        self.assertFalse(project([row,dict(type="message",message={"role":"tool"})])[1])
        self.assertFalse(project([dict(row,message=dict(m,toolCalls=[{}])),user])[1])

    def test_anonymous_lookup_roundtrip(self):
        from unittest.mock import patch
        class Metadata:
            def __init__(self,key):self.key=key
            def read(self,**kwargs):return self
            def to_pylist(self):return [{"id":self.key,"model":"sweagent-capi:gpt-6-luna"}]
        files=[dict(path="agent_sessions/"+str(i),size=1,lfs=dict(oid=str(i))) for i in range(3)]
        with (patch.object(ag,"tree",return_value=files),
              patch.object(ag,"reader",side_effect=lambda a:Metadata(a["path"])),
              patch.object(ag,"persist") as saved,patch.object(ag,"digest",return_value="a"),
              patch.object(ag,"record"),patch.object(ag.np,"load") as loader,patch("builtins.print")):
            loader.return_value.__enter__.return_value={"labels":[b"gpt-6-luna"]*3}
            ag.metadata()
            self.assertEqual(saved.call_args.kwargs["labels"].tolist(),[b"gpt-6-luna"]*3)

    def test_gate_scaling_uses_original_training(self):
        from mira.unified.neural_lab import Detector
        from mira.unified import fingerprint944 as net
        if not net.ART.exists() or not ag.run.ART.exists():self.skipTest("private artifacts absent")
        expanded=Detector(expanded=True)
        baseline=Detector()
        ag.np.testing.assert_array_equal(expanded.scaler["mean"],baseline.scaler["mean"])
        self.assertNotEqual(expanded.cut,baseline.cut)
        self.assertEqual(expanded.compare("")[1],"")
