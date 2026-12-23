import unittest
from mira.unified import collect966 as c


class AgentTests(unittest.TestCase):
    def test_configurations(self):
        self.assertEqual(c.configured("gpt-6-1-sol-high"),"gpt-6.1-sol");self.assertEqual(c.configured("claude-opus-5-5-high"),"claude-opus-5-5")
        self.assertEqual(c.configured("kimi-k3-max"),"kimi-k3")
        for bad in ("fable-5-opus-delegation","claude-fable-5-high-b20"):self.assertIsNone(c.configured(bad))

    def test_choose_keeps_closing_and_two_longest(self):
        a,b,d="a"*300,"b"*400,"d"*250
        self.assertEqual(c.choose([a,b,"short",d,"The closing message of this run, long enough."]),[("final","The closing message of this run, long enough."),("step",b),("step",a)])
        self.assertEqual(c.choose(["<think>x</think>"+a]),[]);self.assertEqual(c.choose([]),[])

    def test_held_releases_are_marked(self):
        self.assertEqual(c.role("claude-opus-4-8"),"held");self.assertEqual(c.role("grok-4.5"),"held");self.assertEqual(c.role("gpt-5.5"),"outside");self.assertEqual(c.role("qwen4-max"),"known")


if __name__=="__main__":unittest.main()
