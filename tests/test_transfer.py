import unittest
from mira.unified.transfer import np,paired,ranks
from mira.unified.sessions import answer
from mira.unified.outside import matched
from mira.unified.expand import project

class TransferTests(unittest.TestCase):
    def test_restrict(self):
        m=dict(provider="anthropic",model="claude-fable-5",stopReason="stop",content=[dict(type="text",text="Done.")])
        self.assertEqual(answer(m),("valid","Done."))
        for change in [dict(provider="proxy"),dict(stopReason="toolUse"),dict(model="latest"),
                       dict(content=[*m["content"],dict(type="thinking")]),dict(content=[dict(type="text",text="password")])]:
            self.assertFalse(answer(m|change)[1])

    def test_alignment(self):
        with self.assertRaises(ValueError):
            project("hold","k","test",b'{"model":"other"}')

    def test_tied_ranks(self):
        np.testing.assert_allclose(ranks(np.array([[2,2,4],[1,1,1]])),[[.25,.25,1],[.5,.5,.5]])

    def test_coverage(self):
        np.testing.assert_array_equal(matched(np.array([1,2,4,5]),np.array([True,True,True,False]),
            np.array([True,True,False,True]),1),[False,True,True,False])

    def test_grouped(self):
        self.assertEqual(paired(["a","a","b"],np.ones(3)),[1.,1.])
