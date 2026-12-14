import hashlib
import unittest
from mira.partitions import KNOWN, UNKNOWN, audit_groups as check_groups


def audit_groups(rows):
    grid = [(s,s,"a","new" if s=="environment_final" else "common","1") for s in KNOWN|UNKNOWN]
    return check_groups(rows, grid)


def synthetic():
    rows = []
    for split in sorted(KNOWN) + ["unknown_validation", "unknown_final"]:
        for label in (["one","two"] if split in KNOWN else [split]):
            rows.append(dict(sample=split+label, source=label, session=split+label,
                             prompt_sha256=hashlib.sha256(split.encode()).hexdigest(),
                             template=split, parent=split, duplicate_cluster=split,
                             conversation=None, project=None, split=split, task_family=split,
                             environment="new" if split=="environment_final" else "common",
                             variant="a", repeat="1"))
    return rows


class GroupTests(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(audit_groups(synthetic())["known_models"],2)

    def test_linked_groups(self):
        for name in ("template","parent","duplicate_cluster","session","conversation","project"):
            rows = synthetic()
            rows[0][name] = rows[2][name] = "linked"
            with self.subTest(name=name), self.assertRaises(ValueError):
                audit_groups(rows)

    def test_contradictions(self):
        for name in ("task_family","template","duplicate_cluster","prompt_sha256"):
            rows = synthetic()
            rows[0][name] = "a"*64
            with self.subTest(name=name), self.assertRaisesRegex(ValueError,"inconsistent"):
                audit_groups(rows)

    def test_whole_cell_absent(self):
        rows = synthetic()
        grid = {(r["split"],r["parent"],"a",r["environment"],"1") for r in rows}
        grid.add(("train","train","a","common","2"))
        with self.assertRaisesRegex(ValueError,"missing planned"):
            check_groups(rows, grid)

    def test_unknown(self):
        rows = synthetic()
        rows[-1]["source"] = rows[0]["source"]
        with self.assertRaisesRegex(ValueError,"source leakage"):
            audit_groups(rows)

    def test_new_family(self):
        rows = synthetic()
        rows[-1]["task_family"] = rows[0]["task_family"]
        with self.assertRaisesRegex(ValueError,"family"):
            audit_groups(rows)

    def test_missing(self):
        with self.assertRaises(ValueError):
            audit_groups(synthetic()[1:])
