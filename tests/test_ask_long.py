"""A reply that ignores the 300-number limit gets a warning, in Python and on the page. All replies here are made up."""
import json,random,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
try:from mira.ask.decide978 import LONG,long
except ImportError:long=None

def reply(n,seed=0):r=random.Random(seed);return [r.randint(1,355) for _ in range(n)]
flat=lambda a:", ".join(map(str,a))
CASES={
    "asked":(flat(reply(300)),0),
    "a little over":(flat(reply(312)),0),
    "at the limit":(flat(reply(400)),0),
    "just over":(flat(reply(401)),401),
    "runaway":(flat(reply(2000)),2000),
    "numbered lines are not counted twice":("\n".join(f"{i}. {v}" for i,v in enumerate(reply(300),1)),0),
    "runaway split by words":("\nand more\n".join(flat(reply(250,s)) for s in range(4)),1000),
    "empty":("",0)}

@unittest.skipIf(long is None,"needs numpy")
class LongReplies(unittest.TestCase):
    def test_python(self):
        self.assertEqual(LONG,400)
        for k,(text,want) in CASES.items():
            with self.subTest(k):self.assertEqual(long(text),want)
    @unittest.skipUnless(shutil.which("node"),"needs node")
    def test_page_agrees(self):
        code="const A=require(process.argv[1]);let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.stringify(JSON.parse(s).map(A.long))))"
        r=subprocess.run(["node","-e",code,str(ROOT/"mira/ask/page/ask.js")],input=json.dumps([t for t,_ in CASES.values()]),capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(r.stdout),[w for _,w in CASES.values()])
    def test_command_warns_but_keeps_its_answer(self):
        def run(lists):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)/"r.txt";p.write_text("\n".join(map(flat,lists)),encoding="utf-8")
                return subprocess.run([sys.executable,"-m","mira.ask.decide978","name",str(p)],cwd=ROOT,capture_output=True,text=True,check=True)
        a=reply(2000);bad,good=run([a]),run([a[:300]])
        self.assertIn("reply 1 has 2000 numbers",bad.stderr);self.assertEqual(good.stderr,"");self.assertEqual(bad.stdout,good.stdout)

if __name__=="__main__":unittest.main()
