import unittest
from collections import Counter
from unittest.mock import patch
from mira.unified import native959 as n, speech959 as s,model960 as m

class TestSpeech(unittest.TestCase):
    def test_slug(self):
        self.assertEqual(len(set(map(s.slug,s.src.TARGETS))),20)
        self.assertEqual(s.slug("claude-haiku-5-5"),"anthropic/claude-haiku-5.5")
        self.assertEqual(s.slug("gpt-6.1-sol"),"openai/gpt-6.1-sol")

    def test_checks(self):
        name=s.slug("gpt-6.1-sol")
        msg=dict(role="assistant",content="hello")
        choice=dict(message=msg,finish_reason="stop")
        response=dict(model=name,id="test",choices=[choice])
        row=dict(model=name,response=response,question="First   Question")
        with patch.object(s.src.matched,"clean",side_effect=lambda t:t):
            base=s.parse(row,name,Counter())
            self.assertEqual(base,s.parse(dict(row,question="first question"),name,Counter()))
            self.assertIsNone(s.parse(dict(row,api_model="other"),name,Counter()))
            self.assertIsNone(s.parse(dict(row,response_status="failed"),name,Counter()))
            choice["finish_reason"]="length"
            self.assertIsNone(s.parse(row,name,Counter()))
            choice["finish_reason"]="stop"
            msg["tool_calls"]=[{}]
            self.assertIsNone(s.parse(row,name,Counter()))

    def test_native(self):
        name=s.slug("claude-sonnet-5")
        msg=dict(role="assistant",content=[dict(type="thinking",thinking="ignored"),dict(type="text",text="ok")],
                 stop_reason="end_turn",model=name+"-20260630",id="test")
        row=dict(model=name,response=msg,question="sample")
        with patch.object(s.src.matched,"clean",side_effect=lambda t:t):
            self.assertEqual(n.parse(row,name,Counter())[-1],"ok")
            msg["model"]=name+"-20261231"
            self.assertIsNone(n.parse(row,name,Counter()))
            msg["model"]=name
            msg["content"].append(dict(type="tool_use"))
            self.assertIsNone(n.parse(row,name,Counter()))

    def test_geometry(self):
        x=m.np.array([[0.,0.],[3.,4.]])
        m.np.testing.assert_allclose(m.unit(x),[[0,0],[.6,.8]])
        m.np.testing.assert_allclose(m.centered(x).sum(1),0)
