import csv
import unittest
from mira.frontier_plan import queue,scorecard,zero_event_units


class FrontierPlanning(unittest.TestCase):
    def test_alias_separation(self):
        rows=list(csv.DictReader(queue().splitlines()))
        self.assertEqual(len(rows),77)
        self.assertEqual({r["collection_status"] for r in rows},{"hold"})
        flash=[r for r in rows if r["id_lead"]=="deepseek-flash"]
        self.assertEqual(len(flash),2)
        self.assertNotEqual(flash[0]["candidate_label"],flash[1]["candidate_label"])

    def test_floor(self):
        rows=list(csv.DictReader(scorecard().splitlines()))
        self.assertEqual(len(rows),48)
        for r in rows:
            self.assertLessEqual(float(r["worst_cell_recall_pct"]),float(r["worst_environment_pct"]))
            self.assertLessEqual(float(r["worst_environment_pct"]),float(r["mean_exact_pct"]))
        row=next(x for x in rows if x["slots"]=="8" and x["method"]=="raw")
        self.assertEqual(row["one_worst_source"],"Qwen500")
        self.assertEqual(float(row["worst_cell_recall_pct"]),0.)

    def test_precision(self):
        self.assertEqual(zero_event_units(.05),59)
        self.assertEqual(zero_event_units(.01),299)
        with self.assertRaises(ValueError):
            zero_event_units(1)
