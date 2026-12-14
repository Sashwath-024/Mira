"""Synthetic arithmetic checks only. No inferred model performance."""
import unittest
from mira.adaptive import Probe, Session


class SelectionTests(unittest.TestCase):
    def test_information_and_budget(self):
        session = Session((.5,.5), 4, 256)
        uninformative = Probe("a", ((2,2),(2,2)))
        strong = Probe("b", ((8,0),(0,8)))
        expensive = Probe("c", strong.counts, token_cap=256)
        self.assertEqual(session.choose([uninformative, expensive, strong]), strong)
        self.assertEqual(session.observe(strong, 0), (.9,.1))
        self.assertIsNone(session.choose([uninformative, strong, expensive]))
        with self.assertRaises(ValueError):
            session.observe(strong, 1)

    def test_bad_evidence(self):
        for counts in [((1,0),(0,0)), ((1,0),(1,0,1)), ((-1,2),(0,1))]:
            with self.assertRaises(ValueError):
                Probe("x",counts).likelihood()
        session = Session((.5,.5), 2, 128)
        with self.assertRaises(ValueError):
            session.observe(Probe("a", ((1,0),(0,1))), -1)
        self.assertFalse(session.used)
