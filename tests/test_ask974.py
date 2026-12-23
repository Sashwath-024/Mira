"""The browser copy must give the same answers as Python."""
import json,shutil,subprocess,unittest
from pathlib import Path
import numpy as np
from mira.ask import decide as d,screen973 as q

HERE=Path(d.__file__).parent
class Ask(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(q.numbers("Here are 3 numbers: 5, 400, 7, 8\n9 done"),[7,8,9])

    def test_right(self):
        self.assertTrue(d.right("exact",["gpt-6-astra"],"gpt-6.1-sol"));self.assertFalse(d.right("company",["gpt"],"kimi-k3"))

    def test_random_tool(self):
        r=np.random.default_rng(1);self.assertTrue(d.machine([r.integers(1,356,300).tolist() for _ in range(3)]))

    @unittest.skipUnless(shutil.which("node"),"needs node")
    def test_browser_matches(self):
        r=np.random.default_rng(974);sets=[]
        for i in range(30):
            low=r.integers(1,120);sets.append([", ".join(map(str,np.where(np.arange(300)%2,r.integers(low,200,300),r.integers(180,356,300)))) for _ in range(1+i%3)])
        code="""const A=require(process.argv[1]),m=JSON.parse(require('fs').readFileSync(process.argv[2])),x=JSON.parse(require('fs').readFileSync(0));
console.log(JSON.stringify(x.map(t=>{const l=t.map(A.numbers),s=A.score(l,m);return [A.machine(l)?{kind:"random",names:[]}:A.answer(s,m.cuts[l.length],new Set(m.listed)),s]})))"""
        out=json.loads(subprocess.run(["node","-e",code,str(HERE/"page/ask.js"),str(HERE/"page/model.json")],input=json.dumps(sets),capture_output=True,text=True,check=True).stdout)
        for t,(a,s) in zip(sets,out):
            kind,names,want=d.name(t);self.assertNotEqual(kind,"random");self.assertEqual((a["kind"],a["names"]),(kind,names));self.assertLess(max(abs(want[k]-s[k]) for k in want),1e-6)
if __name__=="__main__":unittest.main()
