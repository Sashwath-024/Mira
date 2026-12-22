import unittest
from mira.unified.weekly import speech,matched
from mira.unified.check940 import align

class WeeklyTests(unittest.TestCase):
    def test_separation(self):
        line=dict(k="say",x="Google 123 finished.")
        tool=dict(k="call",x="hidden")
        self.assertFalse(speech([line,line]))
        self.assertFalse(speech([line,tool]))
        t=speech([tool,line])
        self.assertIn("finished",t)
        for s in ("Google","123","hidden"):
            self.assertNotIn(s,t)

    def test_aligned(self):
        rows=[((i+1,2),900+10*i,i,"") for i in range(3)]
        self.assertFalse(matched(rows).any())
        self.assertEqual(align(rows),[0,1,2])
        self.assertFalse(align(rows+[rows[0]]))
        self.assertFalse(align(rows[:2]+[((3,2),1300,2,"")]))
        self.assertFalse(align(rows[:2]+[((3,2),940,1,"")]))
