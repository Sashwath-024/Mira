import unittest
from mira.unified import collect965 as c


class NameTests(unittest.TestCase):
    def test_release_names(self):
        self.assertEqual(c.name("anthropic/claude-opus-5.5"),"claude-opus-5-5")
        self.assertEqual(c.name("claude-opus-5[1m]"),"claude-opus-5")
        self.assertEqual(c.name("claude-haiku-5-5-20261001"),"claude-haiku-5-5")
        self.assertEqual(c.name("gemini-4-neon-high"),"gemini-4-neon")
        self.assertEqual(c.name("deepseek/deepseek-v4.1-flash-1017:krea"),"deepseek-v4.1-flash-1017")
        self.assertEqual(c.name("gpt-5.3-codex"),"gpt-5.3-codex")
        for bad in ("<synthetic>","my-model","qwen4-35b-a3b-lora",None):self.assertIsNone(c.name(bad))


class SessionTests(unittest.TestCase):
    def test_claude_chunks_join_and_tools_drop(self):
        def r(i,b,stop):return dict(type="assistant",message=dict(id=i,role="assistant",model="claude-opus-5-5",content=[b],stop_reason=stop))
        text=dict(type="text",text="Done.");tool=dict(type="tool_use",name="x")
        self.assertEqual(list(c.session([r("msg_1",dict(type="thinking",thinking="x"),None),r("msg_1",text,"end_turn")])),[("claude-code","claude-opus-5-5","Done.")])
        self.assertEqual(list(c.session([r("msg_1",text,None),r("msg_1",tool,"end_turn")])),[("claude-code","claude-opus-5-5",None)])
        self.assertEqual(list(c.session([r("msg_1",text,"tool_use")])),[])
        self.assertEqual(list(c.session([r("chatcmpl-1",text,"end_turn")])),[])

    def test_antigravity_and_timeline(self):
        a=dict(type="PLANNER_RESPONSE",source="MODEL",status="DONE",model="gemini-4-neon-high",content="Finished.")
        self.assertEqual(list(c.session([a])),[("antigravity","gemini-4-neon-high","Finished.")])
        self.assertEqual(list(c.session([dict(a,tool_calls=[1])])),[]);self.assertEqual(list(c.session([dict(a,truncated_fields=["content"])])),[])
        use=dict(kind="usage",model="claude-opus-5-5");say=dict(kind="message",role="assistant",text="Ok.")
        self.assertEqual(list(c.session([use,say,use])),[("timeline","claude-opus-5-5","Ok.")])
        self.assertEqual(list(c.session([use,say,dict(kind="usage",model="gpt-6-sol")])),[])
        self.assertEqual(list(c.session([use,say,dict(kind="tool_call")])),[])

    def test_codex_needs_openai_and_completion(self):
        def rows(p):return [dict(type="session_meta",payload=dict(model_provider=p)),dict(type="turn_context",payload=dict(model="gpt-6.2-sol")),
            dict(type="response_item",payload=dict(type="message",role="assistant",content=[dict(type="output_text",text="All set.")])),dict(type="event_msg",payload=dict(type="task_complete"))]
        self.assertEqual(list(c.session(rows("openai"))),[("codex","gpt-6.2-sol","All set.")])
        self.assertEqual(list(c.session(rows("local"))),[]);self.assertEqual(list(c.session(rows("openai")[:3])),[])

    def test_split_is_by_owner(self):
        self.assertEqual(c.split("Someone"),c.split("someone"));self.assertEqual(c.split("Someone",{"someone"}),"train")


if __name__=="__main__":unittest.main()
