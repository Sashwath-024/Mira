"""Study 975: the browser copy must give the same answers as Python."""
import json,re,shutil,subprocess,unittest
from collections import Counter
from pathlib import Path
import numpy as np
from mira.ask import decide975 as d,extra975 as x

PAGE=Path(d.__file__).parent/"page"
class Ask(unittest.TestCase):
    def test_reserved(self):
        self.assertTrue(x.reserved("web-max-04") and x.reserved("environment-12"));self.assertFalse(x.reserved("web-max-03") or x.reserved("environment-02"))

    def test_random_tool(self):
        r=np.random.default_rng(1);self.assertEqual(d.name([", ".join(map(str,r.integers(1,356,300))) for _ in range(3)])[0],"random")

    @unittest.skipUnless(shutil.which("node"),"needs node")
    def test_browser_matches(self):
        r=np.random.default_rng(975);example=json.loads(re.search(r"EXAMPLE=(\[\[.*?\]\]);",(PAGE/"index.html").read_text(encoding="utf-8")).group(1))
        sets=[[", ".join(map(str,a)) for a in example[:k]] for k in (1,2,3)]
        for i in range(45):  # from the example's own numbers to pure chance, to reach every kind of answer
            mix=r.random();sets.append([", ".join(str(v) if r.random()>mix else str(r.integers(1,356)) for v in example[j]) for j in range(1+i%3)])
        code="""const A=require(process.argv[1]),fs=require('fs'),m=JSON.parse(fs.readFileSync(process.argv[2])),x=JSON.parse(fs.readFileSync(0));
console.log(JSON.stringify(x.map(t=>A.answer(A.score(t.map(A.numbers),m),m,t.length))))"""
        out=json.loads(subprocess.run(["node","-e",code,str(PAGE/"ask.js"),str(PAGE/"model.json")],input=json.dumps(sets),capture_output=True,text=True,check=True).stdout);seen=Counter()
        for t,a in zip(sets,out):kind,names,_=d.name(t);seen[kind]+=1;self.assertEqual((a["kind"],a["names"]),(kind,names))
        self.assertGreaterEqual(len(seen),3,seen)
if __name__=="__main__":unittest.main()
