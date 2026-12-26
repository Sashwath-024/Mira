"""Study 1201 scoring, on made-up text only. No download needed."""
import tempfile,unittest
from pathlib import Path
from unittest import mock
try:from mira.unified import twin1201 as t
except ImportError:t=None

def rows():
    a="The short answer is no. That metric does not exist, so measure {} instead, item {}."
    c="Great challenge! Let us unpack this together: consider {} carefully; then revisit step {}."
    return [(f"q{i}",v,"low",(a,c)[v].format(w,i)) for i in range(12) for v in (0,1) for w in ("sales","latency","risk")]

@unittest.skipIf(t is None,"needs scikit-learn")
class Twins(unittest.TestCase):
    def test_tells_two_styles_apart(self):
        R=rows();s=t.fit([r[3] for r in R],[r[1] for r in R])
        v=s([R[0][3].replace("sales","cost"),R[-1][3].replace("risk","cost")]);self.assertEqual([t.verdict([x]) for x in v],["argon","carbon"])
    def test_ignores_names_marks_and_quote_style(self):
        R=rows();s=t.fit([r[3] for r in R],[r[1] for r in R]);a,b=s(["Gemini Argon says \"measure it\"","**Gemini Carbon** says \u201cmeasure it\u201d"]);self.assertAlmostEqual(a,b,places=6)
    def test_together_uses_the_average(self):self.assertEqual((t.verdict([-1,-1,3]),t.verdict([1,1,-3])),("carbon","argon"))
    def test_changed_download_is_refused(self):
        with mock.patch.object(t,"get",return_value=b"changed"),self.assertRaises(SystemExit):t.lines("x/sha256-"+"0"*64+".jsonl")
    def test_folder(self):
        with tempfile.TemporaryDirectory() as d,mock.patch.object(t,"load",rows),mock.patch("builtins.print") as p:
            Path(d,"a.txt").write_text(rows()[0][3],encoding="utf-8");t.name(d);self.assertEqual(p.call_args_list[-1].args[:2],("together","argon"))

if __name__=="__main__":unittest.main()
