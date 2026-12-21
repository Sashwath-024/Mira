import unittest
import io
from collections import Counter
from mira.fresh.intake import project,visible
from mira.fresh.data import split,token
from mira.fresh.model import combine,softmax,np,cut,candidates
from mira.fresh.evaluate import paired,stats

class Chats(unittest.TestCase):
    def test_domains(self):
        from mira.fresh.transfer import domains
        old=[["dev",name,"","","",i,"","text"] for name in ("alpaca","maa") for i in range(5)]
        new=[["dev","","",i,"text"] for i in [0,0,1,2]]
        _,_,w=domains(new,old,"dev")
        np.testing.assert_allclose([x.sum() for x in np.split(w,[4,8,13])],[.25]*4)
        self.assertAlmostEqual(w[0]+w[1],w[2])

    def test_interviews(self):
        from mira.fresh.interviews import followup
        text="Assistant: opening\nUser: private\nAI: early\nUser: private\nAI: next\nUser: private"
        self.assertEqual(followup(text),"next")

    def test_no_prompts(self):
        f=io.StringIO("platform,url,role,plain_text,detected_language_final\nclaude,url1,user,private,English\nclaude,url1,llm,someone@example.org,English\nclaude,url1,llm,Claude wrote one,English\nclaude,url1,llm,other,English\nclaude,url2,llm,no user,English\n")
        rows=list(project("claude",f,Counter()))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0][2:],[1,"[masked] wrote one"])
        self.assertNotIn("private",str(rows))
        self.assertNotIn("url1",str(rows))
        self.assertFalse(visible("<think>hidden</think>"))
        self.assertEqual(token(" a  B "),token("A b"))
        self.assertEqual(split(rows[0][0]),split(rows[0][0]))

    def test_mass(self):
        v=dict(base=np.array([[1.,2.,0.,1.,4.]]),word=np.array([[0.,5.,4.]]))
        base=softmax(v["base"],axis=1)
        p=combine(v,("word",1,True))
        np.testing.assert_allclose(p[:,3:],base[:,3:])
        np.testing.assert_allclose(p.sum(1),1)
        np.testing.assert_allclose(combine(v,next(candidates())),base)

    def test_calibration(self):
        y=np.array([0]*8+[1,2])
        z=np.arange(10,dtype=float)
        self.assertEqual(cut(z,y),4.)
        self.assertEqual(paired(y,y,y),[0.,0.])
        y=np.array([0,1,2,5])
        r=stats(y,np.ones(4,bool),np.eye(5)[:4],np.arange(4),2)
        self.assertEqual(r["known"]["accepted"],1)
        self.assertEqual(r["outside"]["first"]["accepted"],1)
        self.assertEqual(r["known"]["selective"],1)
