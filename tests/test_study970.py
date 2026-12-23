import unittest
from mira.unified import collect970 as c
from mira.unified.collect969 import company


class CodeTests(unittest.TestCase):
    def test_undated_release_counts_for_company_only(self):
        self.assertEqual(c.c6.role("deepseek-v4.1-flash-undated"),"outside");self.assertEqual(company("deepseek-v4.1-flash-undated"),5)

    def test_final_source_never_reaches_training(self):
        self.assertNotIn("efe",open(c.__file__.replace("collect970","encoder970"),encoding="utf-8").read())
        self.assertEqual(c.path("final").name,"final970.jsonl.gz")

    def test_calibration_releases_are_skipped(self):
        self.assertEqual(c.SKIP,{"gpt-5.6-luna","qwen3.8-27b"})


if __name__=="__main__":unittest.main()
