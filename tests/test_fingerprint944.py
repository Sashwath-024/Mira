import unittest
from unittest.mock import patch
import numpy as np
from mira.unified import intake944 as src, validate944 as audit, evaluate944 as ev, fingerprint944 as net

class NeuralFingerprintTests(unittest.TestCase):
    def message(self,**kw):
        m=dict(role="assistant",model="claude-opus-5-5",content=[dict(type="text",text="A useful brief answer.")],stop_reason="end_turn")
        m.update(kw)
        return dict(type="assistant",message=m)

    def test_final_only(self):
        good=self.message()
        self.assertEqual(len(src.parse([good])[1]),1)
        for r in (self.message(stop_reason=None),self.message(stop_reason="tool_use"),
                  self.message(provider="openai"),self.message(requestedModel="claude-fable-5"),
                  self.message(tool_calls=[{}]),self.message(content=[{"type":"thinking","thinking":"omit"}]),
                  dict(good,isSidechain=True),dict(good,isApiErrorMessage=True)):
            self.assertFalse(src.parse([r])[1])

    def test_request_copy_excluded(self):
        self.assertFalse(audit.strict([dict(self.message(),type="request")])[1])
        self.assertEqual(len(audit.strict([self.message()])[1]),1)

    def test_visible_mask(self):
        r=self.message(content=[dict(type="thinking",thinking="ignore me"),
                                dict(type="text",text="Claude Opus sees the result.")])
        t=src.parse([r])[1][0][-1]
        self.assertNotIn("ignore",t)
        self.assertNotIn("Claude",t)

    def test_training_weights(self):
        y=np.array([0,0,0,1])
        w=ev.weights(y,["a","a","b","b"])
        self.assertAlmostEqual(w.mean(),1.)
        self.assertAlmostEqual(w[:3].sum(),w[3])
        self.assertAlmostEqual(w[:2].sum(),w[2])

    def test_one_answer_independent(self):
        x=src.features(["First response","Another one."])
        net.torch.manual_seed(1)
        model=net.Encoder(x.shape[1]).eval()
        with net.torch.no_grad():
            a,b,c=model(net.torch.from_numpy(x))
            aa=model(net.torch.from_numpy(x[:1]))[0]
        self.assertEqual(tuple(a.shape),(2,20))
        self.assertEqual(tuple(b.shape),(2,3))
        np.testing.assert_allclose(c.norm(dim=1).numpy(),1,atol=1e-6)
        np.testing.assert_allclose(a[:1].numpy(),aa.numpy(),atol=1e-6)

    def test_invalid_attempts_and_rejection(self):
        ids=np.array([["held","x/p","s","message",m,t] for m,t in
                      [(net.TARGETS[0],"a"),(net.TARGETS[1],""),("gpt-4","b"),("outside-gemma4","c")]])
        z=np.zeros((4,20));z[0,0]=10;z[2,0]=10
        r=ev.summary(ids,{"linear":z,"centroid":z},np.zeros((4,3)),np.zeros((4,20)),
                     {"linear":.8,"centroid":.1})
        self.assertEqual(r["known"],2)
        self.assertEqual(r["linear"]["correct"],1)
        self.assertEqual(r["linear"]["older"]["accepted_outside"],1)
        self.assertEqual(r["linear"]["open_family"]["accepted_outside"],0)
        self.assertEqual(r["centroid"]["kept"],0)
        self.assertIsNone(r["linear"]["delta95"])

    def test_filter_before_model(self):
        with patch.object(net,"predict") as fn:
            self.assertIsNone(net.query(" "))
            self.assertIsNone(net.query("x"*32769))
            fn.assert_not_called()

    def test_screen_isolates_project_and_calibration(self):
        from mira.unified.reject947 import partition
        rows=np.array([["prior",project,key,"message",label,"token"] for project,key,label in
                       [("a","01",net.TARGETS[1]),("b","00",net.TARGETS[2]),
                        ("b","01","old"),("b","02",net.TARGETS[0]),("b","04","old")]])
        fit,cal=partition(rows,"a")
        self.assertEqual(fit.tolist(),[False,False,True,True,False])
        self.assertEqual(cal.tolist(),[False,True,False,False,False])

    def test_unseen_negative_denominator(self):
        from mira.unified.reject947 import measure
        rows=np.array([["held","p","a","message",m,"valid"] for m in (net.TARGETS[0],"old","new")])
        r=measure(rows,np.zeros(3),{"screen":(np.array([1,.9,.1]),np.array([True,True,False]))},
                  np.array([False,False,True]))
        self.assertEqual(r["novel"],1)
        self.assertEqual(r["screen"]["false_accepts"],1)
        self.assertEqual(r["screen"]["novel_accepts"],0)
