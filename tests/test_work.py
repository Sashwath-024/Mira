import unittest
import numpy as np
from mira.unified.work import extract,release,visible
from mira.unified.work_eval import groups,specialize,summary
from mira.unified.pair import adapt,PAIR


class ExternalWork(unittest.TestCase):
    def test_pair(self):
        p=np.full((2,20),.05)
        z=adapt(p,np.array([1.,-1.]))
        for r in z.values():
            np.testing.assert_allclose(r.sum(1),1.)
        self.assertGreater(z["likelihood"][0,PAIR[1]],z["likelihood"][0,PAIR[0]])
        np.testing.assert_array_equal(np.delete(z["within"],PAIR,axis=1),np.delete(p,PAIR,axis=1))
        np.testing.assert_allclose(z["within"][:,PAIR].sum(1),.1)

    def test_model(self):
        self.assertEqual(release("google/gemini-4-neon-high"),"gemini-4-neon")
        for n in ("openai/gemini-4-neon","gpt-6","openai/gpt-chat-latest","claude-sonnet-5-preview"):
            self.assertIsNone(release(n))

    def test_content(self):
        self.assertIsNone(visible([{"type":"tool_use","text":"hidden"}]))
        self.assertEqual(visible([dict(type="thinking"),dict(type="text",text="answer")]),"answer")

    def test_metadata(self):
        m=dict(role="assistant",content="Complete.",model="claude-opus-5-5",stop_reason="end_turn")
        _,a=extract([dict(message=m),dict(message=m|dict(toolCalls=[1])),
                     dict(message=m,requestedModel="gpt-6-astra"),dict(message=m|dict(role="user"))])
        self.assertEqual(a,[("stop","claude-opus-5-5","Complete.")])

    def test_response(self):
        e=dict(message=dict(role="MESSAGE_ROLE_ASSISTANT",content=[dict(text="Done.")]),
               provider_metadata_json='{"providerModelId":"gpt-6.2-sol"}',model_response_id="one")
        d=[dict(turn_id="a",event=e),dict(turn_id="a",event=dict(finish=dict(reason="FINISH_REASON_STOP")))]
        self.assertEqual(extract(d)[1],[("lor","gpt-6.2-sol","Done.")])
        self.assertFalse(extract(d+[dict(event=dict(tool_call={},model_response_id="one"))])[1])

    def test_groups(self):
        a=groups(["a/2603-12345","b/2603.12345","b/other","c/project"])
        self.assertEqual(len(set(a)),2)

    def test_specialist(self):
        y=np.array([0,1,2]*3)
        ts=np.array(["word one","word two","word three"]*3)
        group=np.repeat(["a","b","c"],3)
        base=np.full((9,20),.05)
        z=specialize(ts,y,group,base,[0,1,2])
        np.testing.assert_allclose(z[:,3:],base[:,3:])
        self.assertEqual(summary(z,y,group,group)["correct"],9)
