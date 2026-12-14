"""All response records used here are synthetic fixtures in an in-memory database."""
import sqlite3
import unittest
from collections import defaultdict

from mira.plan import ROOT, allocation, load_inputs, summary, validate


class PlanTests(unittest.TestCase):
    def test_snapshot_and_costs(self):
        result = summary()
        self.assertEqual(result["configurations"], 76)
        self.assertEqual(result["organizations"], 20)
        self.assertEqual(result["model_labels"], 70)
        self.assertEqual(result["nonempty"]["router_candidate"], 70)
        self.assertEqual(result["authorized_usd"], 0)
        self.assertEqual(result["scenario_usd"], {"500": "1.88805", "2000": "6.96765"})
        self.assertEqual(result["planned_outputs"], 3000)
        self.assertEqual(result["catalogue_sha256"],
                         "c53e92299a1a6e15a92f8a89ad26e9c07afe654f7e51e86eea3e48d307649662")

    def test_groups(self):
        config, _, _ = load_inputs()
        plan = list(allocation(config))
        self.assertEqual(plan, list(allocation(config)))
        self.assertEqual(len({p["parent"] for p in plan}), 75)
        groups = defaultdict(set)
        for p in plan:
            groups[p["template"]].add(p["split"])
        self.assertEqual(len(groups), 25)
        self.assertTrue(all(len(v) == 1 for v in groups.values()))
        self.assertEqual(summary()["parent_slots"], {"train": 45, "validation": 15, "test": 15})

    def test_reject_invalid_records(self):
        for key, value in [("arena_label", "GPT-6.3 Astra (Max)"), ("terms", "approved"),
                           ("router_usd_in_M", "-1"), ("router_usd_out_M", ""),
                           ("rank", "2"), ("ground_truth", "verified")]:
            config, rows, _ = load_inputs()
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(config, rows)

    def test_no_spending(self):
        config, rows, _ = load_inputs()
        config["authorized_usd"] = 1
        with self.assertRaises(ValueError):
            validate(config, rows)


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript((ROOT / "mira/schema.sql").read_text(encoding="utf8"))
        for kind in ("synthetic", "smoke", "study"):
            self.db.execute("INSERT INTO run VALUES(?,?,?,?,?,?,?)",
                            (kind, "fixture", "fixture", "0"*64, "1"*64, "fixture", kind))
        for split in ("train", "smoke", "validation", "test"):
            self.db.execute("INSERT INTO template VALUES(?,?,?)", (split, "toy", split))
            self.db.execute("INSERT INTO parent VALUES(?,?)", (split, split))
            self.db.execute("INSERT INTO prompt VALUES(?,?,?,?,NULL)", (split, split, "base", split))
        for status in ("synthetic", "research", "hold"):
            self.db.execute("INSERT INTO source VALUES(?,?,?,?,?,?,?,?,?,0)",
                            (status, "toy", "toy", "toy", None, "toy", "fixture", "fixture", status))

    def insert(self, run="study", source="research", split="train", cost=0, key="sample"):
        self.db.execute("INSERT INTO response VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (key, run, split, source, "E0", 1, key, "fixture", "{}",
                         "fixture text", "text", None, None, None, None, None, cost))

    def test_training_projection(self):
        for split in ("train", "validation", "test"):
            self.insert(split=split, key=split)
        self.insert("synthetic", "synthetic", key="toy")
        self.insert("smoke", split="smoke", key="smoke")
        self.assertEqual(self.db.execute("SELECT * FROM passive_text").fetchall(), [("fixture text",)])

    def test_partition_and_rights(self):
        for args in [("study", "hold"), ("study", "synthetic"), ("smoke", "research", "train"),
                     ("study", "research", "smoke"), ("synthetic", "research")]:
            with self.subTest(args=args), self.assertRaises(sqlite3.IntegrityError):
                self.insert(*args)

    def test_duplicate_block(self):
        self.insert()
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert(key="other")

    def test_cost_guard(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert(cost=1)
