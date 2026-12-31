import json,subprocess,tempfile,threading,time,unittest
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from mira.ask import kaggle1207 as k

class Fake(BaseHTTPRequestHandler):
    seen=[];fail=False
    def do_POST(self):
        b=json.loads(self.rfile.read(int(self.headers["Content-Length"])));Fake.seen.append(b)
        if Fake.fail and b["seed"]%2:self.send_error(500);return
        d=json.dumps(dict(choices=[dict(message=dict(content="1, 2, 3",reasoning_content="hm"),finish_reason="stop")],usage=dict(completion_tokens=9))).encode()
        self.send_response(200);self.send_header("Content-Length",str(len(d)));self.end_headers();self.wfile.write(d)
    def log_message(self,*a):pass

class Kaggle1207(unittest.TestCase):
    def setUp(self):
        Fake.seen=[];Fake.fail=False;self.s=ThreadingHTTPServer(("127.0.0.1",0),Fake);threading.Thread(target=self.s.serve_forever,daemon=True).start()
        self.url=f"http://127.0.0.1:{self.s.server_port}"
    def tearDown(self):self.s.shutdown();self.s.server_close()

    def test_question_is_the_page_question(self):
        page=(Path(k.__file__).parent/"page/index.html").read_text(encoding="utf-8")
        self.assertEqual(page.split('<div id="ask">')[1].split("</div>")[0],k.ASK)

    def test_learning_and_testing_never_share_a_setting(self):
        self.assertFalse(set(k.LEARN)&set(k.TEST));J=k.jobs(False)+k.jobs(True)
        self.assertEqual((len(J),sum(j["use"]=="test" for j in J)),(84,36))
        self.assertEqual(len({j["id"] for j in J}),84);self.assertEqual(len({j["seed"] for j in J}),84)

    def test_collects_once_and_continues(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"o.jsonl";Fake.fail=True;k.collect(self.url,p,False,time.time()+60,dict(part="x"));n=len(k.done(p));self.assertTrue(0<n<42)
            with open(p,"a") as f:f.write('{"id": "half')
            Fake.fail=False;Fake.seen=[];k.collect(self.url,p,False,time.time()+60,dict(part="x"))
            self.assertEqual(len(Fake.seen),42-n);R=[json.loads(l) for l in p.read_text(encoding="utf-8").splitlines()]
            self.assertEqual({r["id"] for r in R},{j["id"] for j in k.jobs(False)});self.assertEqual(len(R),42);self.assertEqual(R[0]["reply"],"1, 2, 3")

    def test_stops_when_time_is_up(self):
        with tempfile.TemporaryDirectory() as d:
            k.collect(self.url,Path(d)/"o.jsonl",True,time.time()-1,{});self.assertEqual(Fake.seen,[])

    def test_finds_the_driver_library(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/"a";b=Path(d)/"b";a.mkdir();b.mkdir();self.assertIsNone(k.driver([a,b]))
            (b/"libcuda.so.1").write_text("");self.assertEqual(k.driver([a,b]),str(b/"libcuda.so.1"))

    def test_build_falls_back_once_then_gives_up(self):
        def runner(bad):
            calls=[]
            def run(*a):
                calls.append(" ".join(map(str,a)))
                if any(b in calls[-1] for b in bad):raise subprocess.CalledProcessError(1,a)
            return calls,run
        src=Path("x");calls,run=runner([]);self.assertIn("/lib/libcuda.so.1",k.build(src,"/lib/libcuda.so.1",run)[0]);self.assertEqual(len(calls),2)
        calls,run=runner(["cuda_driver"]);self.assertEqual(k.build(src,"/lib/libcuda.so.1",run),["-DGGML_CUDA_NO_VMM=ON"]);self.assertEqual(len(calls),3)
        calls,run=runner([]);self.assertEqual(k.build(src,None,run),["-DGGML_CUDA_NO_VMM=ON"])
        calls,run=runner(["cmake"])
        with self.assertRaises(subprocess.CalledProcessError):k.build(src,None,run)

if __name__=="__main__":unittest.main()
