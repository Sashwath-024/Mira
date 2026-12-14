import json
import sqlite3
import unittest
from mira.smoke import PLAN, RUN, grid, seed_for, setup, utc
from mira.audit import check_answer, load, report


class SmokeTests(unittest.TestCase):
    def setUp(self):
        db = self.db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        setup(db, "fixture")
        for n, key in enumerate(sorted(grid())):
            s, pid, rep = key
            cfg = dict(PLAN["settings"], threads=PLAN["threads"], device="cpu", dtype="float32",
                       attention="eager", seed=seed_for(*key), python="test", torch="test", transformers="test")
            db.execute("INSERT INTO response VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       (str(n), RUN, pid, s, "E0", rep, str(n), utc(), json.dumps(cfg),
                        "synthetic response", "text", None, None, 7, 64, 1, 0))

    def test_all_cells(self):
        summary = report(load(self.db))
        self.assertEqual(summary["rows"], 96)
        self.assertEqual(summary["shared_normalized_strings"], 1)
        self.assertEqual(summary["usable_blocks"], 12)

    def test_scope_and_resume(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE run SET kind='study'")
        with self.assertRaises(ValueError):
            setup(self.db, "other")

    def test_incomplete_block(self):
        self.db.execute("UPDATE response SET error_category='length' WHERE sample_id='0'")
        self.assertEqual(report(load(self.db))["completion_gate"], "fail")

    def test_provenance(self):
        self.db.execute("UPDATE source SET revision='wrong'")
        with self.assertRaises(ValueError):
            load(self.db)

    def test_missing(self):
        self.db.execute("DELETE FROM response WHERE sample_id='1'")
        with self.assertRaises(ValueError):
            load(self.db)

    def test_seed(self):
        self.db.execute("UPDATE response SET settings_json=json_set(settings_json,'$.seed',12)")
        with self.assertRaises(ValueError):
            load(self.db)

    def test_rules(self):
        self.assertTrue(check_answer("7 x 6 - 8 = 34.", 34))
        self.assertFalse(check_answer("34.2", 34))
        self.assertFalse(check_answer("[true]", [1]))
        self.assertFalse(check_answer("irrelevant", ["x"]))
        self.assertIsNone(check_answer("code", None))
