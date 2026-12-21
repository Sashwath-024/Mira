import unittest
import numpy as np
from mira.unified import matched,refit,linked,reported


class LinkedTests(unittest.TestCase):
    def test_session(self):
        a=[dict(role="user",session="x",text="Hello"),dict(role="assistant",session="x",text="Hi")]
        stats={"kept: user message":1,"kept: assistant message":1}
        self.assertEqual(reported.project(a,"x",2,stats)[1],"Hi")
        self.assertEqual(reported.project(a,"y",2,stats),"mapping")
        self.assertEqual(reported.project(a,"x",2,{}),"counts")
        self.assertEqual(reported.project(a[::-1],"x",2,stats),"ending")

    def test_join(self):
        meta=dict(model_response_id="same", provider_metadata_json='{"providerModelId":"gpt-6.2-sol"}')
        events=[dict(meta,message=dict(role="MESSAGE_ROLE_ASSISTANT",content=[dict(text="Done.")])),
                dict(meta,metrics={}),dict(finish=dict(reason="FINISH_REASON_STOP"))]
        data=[dict(event_id=i+1,parent_event_id=i,turn_id="a",position=i,event=dict(e,index=i)) for i,e in enumerate(events)]
        self.assertEqual(linked.parse(data)[1],[("linked","gpt-6.2-sol","Done.")])
        for bad in (dict(turn_id="b"),dict(parent_event_id=-1),dict(event=dict(events[1],index=7)),
                    dict(event=dict(events[1],index=1,tool_call={}))):
            self.assertFalse(linked.parse([data[0],data[1]|bad,data[2]])[1])
        redacted=[r|dict(event_id="masked",parent_event_id="masked") for r in data]
        self.assertEqual(linked.parse(redacted)[1][0][0],"collapsed")

    def test_weights(self):
        rows=[("x",0,"")]*3+[("y",0,""),("z",1,"")]
        w=refit.weights(rows)
        self.assertAlmostEqual(w[0]*3,w[3])
        self.assertAlmostEqual(sum(w[:4]),w[-1])

    def test_codex(self):
        items=[("session_meta",dict(model_provider="openai")),
               ("event_msg",dict(type="task_started",turn_id="a")),
               ("turn_context",dict(turn_id="a",model="gpt-6-luna")),
               ("response_item",dict(role="assistant",phase="final_answer",content=[dict(type="output_text",text="Done.")])),
               ("token_usage_record",dict(turn_id="a")),
               ("event_msg",dict(type="task_complete",turn_id="a",last_agent_message="Done."))]
        d=[dict(type=k,payload=v) for k,v in items]
        self.assertEqual(matched.codex(d),("gpt-6-luna","Done."))
        self.assertIsNone(matched.codex(d+[d[3]]))
        self.assertIsNone(matched.codex(d[:-2]+d[-1:]))
        self.assertIsNone(matched.codex(d[:3]+[dict(type="turn_context",payload=dict(turn_id="a",model="gpt-6-sol"))]+d[3:]))
        interim=dict(type="response_item",payload=d[3]["payload"]|dict(content=[dict(type="output_text",text="Interim.")]))
        self.assertEqual(matched.codex(d[:3]+[interim,d[2]]+d[3:],True),("gpt-6-luna","Done."))
        self.assertIsNone(matched.codex(d[:3]+[d[3]]+d[3:],True))
        self.assertIsNone(matched.codex(d[:3]+[dict(type="event_msg",payload=dict(type="retry"))]+d[3:],True))

    def test_ambiguous(self):
        r=dict(message=dict(role="assistant",model="claude-opus-5-5",stop_reason="end_turn",content="Done."))
        self.assertTrue(matched.assistant([r],"claude-code"))
        self.assertIsNone(matched.assistant([r,r],"claude-code"))

    def test_compare(self):
        y=np.array([0,0,1,-1])
        base=np.full((4,20),.05)
        r=refit.compare(base,np.zeros(4),y,np.array(["a","b","c","d"]),np.array([True,False,False,False]))
        self.assertEqual(r["full"]["entropy"]["outside"],1)
        self.assertEqual(r["n"],2)
