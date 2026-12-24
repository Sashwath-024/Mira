"""Study 978: the browser copy must give the same answers as Python."""
import json,re,shutil,subprocess,unittest
from collections import Counter
from pathlib import Path
import numpy as np
from mira.ask import decide978 as d,screen973 as q
from mira.ask.pool977 import features

PAGE=Path(d.__file__).parent/"page"
class Ask(unittest.TestCase):
    def test_random_tool(self):
        r=np.random.default_rng(1);self.assertEqual(d.name([", ".join(map(str,r.integers(1,356,300))) for _ in range(3)])[0],"random")

    @unittest.skipUnless(shutil.which("node"),"needs node")
    def test_browser_matches(self):
        r=np.random.default_rng(975);example=json.loads(re.search(r"EXAMPLE=(\[\[.*?\]\]);",(PAGE/"index.html").read_text(encoding="utf-8")).group(1))
        sets=[[", ".join(map(str,a)) for a in example[:k]] for k in (1,2,3)]
        for i in range(45):  # from the example's own numbers to pure chance, to reach every kind of answer
            mix=r.random();sets.append([", ".join(str(v) if r.random()>mix else str(r.integers(1,356)) for v in example[j]) for j in (0,1,2,0,1)[:1+i%5]])
        one=example[0];rows=[one[i:i+20] for i in range(0,len(one),20)];plain=d.name([", ".join(map(str,one))])[:2]
        messy=["\n".join(f"{i+1}. {v}" for i,v in enumerate(one)),"\n".join(f"| {i+1} | {v} |" for i,v in enumerate(one)),
            "\n".join(f"**{20*i+1}-{20*i+20}:** "+", ".join(map(str,r)) for i,r in enumerate(rows)),"\n".join(f"**Set {i+1}**\n"+", ".join(map(str,r)) for i,r in enumerate(rows)),
            "Thought for 12 seconds\n"+", ".join(map(str,one[:150]+[400]+one[150:]))+"\nWant 300 more?"]
        for t in messy:self.assertEqual(d.name([t])[:2],plain);sets.append([t])
        code="""const A=require(process.argv[1]),fs=require('fs'),m=JSON.parse(fs.readFileSync(process.argv[2])),x=JSON.parse(fs.readFileSync(0));
console.log(JSON.stringify([x.map(t=>A.answer(A.score(t.map(A.numbers),m),m,t.length)),x.map(t=>A.features(A.numbers(t[0])))]))"""
        out=json.loads(subprocess.run(["node","-e",code,str(PAGE/"ask.js"),str(PAGE/"model.json")],input=json.dumps(sets),capture_output=True,text=True,check=True).stdout);seen=Counter()
        for t,f in zip(sets,out[1]):np.testing.assert_allclose(f,features(q.numbers(d.tidy(t[0]))),atol=1e-9)
        for t,a in zip(sets,out[0]):kind,names,_=d.name(t);seen[kind]+=1;self.assertEqual((a["kind"],a["names"]),(kind,names))
        self.assertGreaterEqual(len(seen),3,seen)
if __name__=="__main__":unittest.main()
