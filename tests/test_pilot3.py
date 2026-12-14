import unittest
from mira.pilot3.collect import cells,seed,messages
from mira.pilot3.tasks import GRID,KINDS
from mira.pilot3.verify import grade,transitions,structure


class ThirdPilot(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(set(map(seed,cells()))),800)
        roots=[t["prompts"][0] for panel in GRID for t in panel]
        self.assertEqual(len(set(roots)),80)
        for panel in GRID:
            self.assertEqual([t["kind"] for t in panel],list(KINDS))
            for t in panel:
                for v,value in enumerate(t["targets"]):
                    if value is None:
                        continue
                    answer='{"answer":'+str(value)+'}' if t["mode"]=="format" and v else str(value)
                    self.assertTrue(grade(t,v,answer).success)

    def test_correction(self):
        t=GRID[0][4]
        with self.assertRaises(ValueError):
            messages(t,1)
        self.assertEqual(messages(t,1,"101")[2]["content"],"101")
        self.assertEqual(len(messages(GRID[0][0],1,"101")),2)
        self.assertTrue(transitions(grade(t,0,"101"),grade(t,1,"112"))[2])

    def test_objective(self):
        t=GRID[0][3]
        self.assertFalse(grade(t,1,"36").success)
        self.assertTrue(grade(t,1,"36").flags[1])
        self.assertFalse(grade(t,0,"36.5").flags[1])
        self.assertFalse(grade(t,1,'{"answer":36,"extra":0}').success)
        self.assertFalse(grade(GRID[0][1],0,"YES or NO").flags[0])
        self.assertTrue(grade(GRID[0][5],1,"30").flags[7])

    def test_static_only(self):
        t=GRID[0][6]
        self.assertTrue(grade(t,1,"def solve(xs):\n for v in xs: pass").success)
        self.assertFalse(grade(t,1,"def solve(xs): return sum(xs)").success)
        self.assertFalse(grade(t,0,"def solve(y): pass").success)
        self.assertFalse(structure("def :")[0])
        self.assertEqual(structure("raise RuntimeError()")[0],1)
