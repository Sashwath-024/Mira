import unittest
import numpy as np
from mira.unified import verify942 as v, reference943 as r


class ReferenceTests(unittest.TestCase):
    def test_pairs_same_reference_prompt(self):
        rows=[v.ex.Row("task",g,"task",m,g+" "+m) for g in ("one","two","three") for m in ("alpha","beta")]
        triples,weights=v.pairs(rows,["task"]*len(rows))
        self.assertEqual(len(triples),12)
        self.assertAlmostEqual(weights.mean(),1)
        for i,j,k in triples:
            self.assertEqual(rows[j].group,rows[k].group)
            self.assertNotEqual(rows[i].group,rows[j].group)
            self.assertEqual(rows[i].model,rows[j].model)
            self.assertNotEqual(rows[i].model,rows[k].model)

    def test_index_round_trip(self):
        ts=["Blue sky. 15 items","Two examples!","Check results. 20"]
        feat=v.Features(ts)
        enc=feat.encode(ts)
        restored,ref=r.unpack(r.pack(feat,enc))
        coef=np.arange(3+enc[1].shape[1])
        for x,y in zip(v.similarity(enc,enc,coef),v.similarity(restored.encode(ts),ref,coef)):
            np.testing.assert_allclose(x,y,atol=1e-6)
            np.testing.assert_allclose(y,y.T,atol=1e-6)

    def test_group_means(self):
        z=r.aggregate([np.array([[.1,.3,.5]])],np.array([0,0,1]),2)[0]
        np.testing.assert_allclose(z,[[.2,.5]])
        np.testing.assert_allclose(r.margin(z),[.3])

    def test_unsupported_and_unknown(self):
        labels=list(r.TARGETS[:2])
        rows=[("task","app",m) for m in [*labels,r.TARGETS[2],"outside"]]
        result=r.measure(rows,labels,np.array([[1,0],[0,0],[1,0],[0,0]]),1)["all"]
        self.assertEqual(result,dict(enrolled=2,correct=1,retained=1,hits=1,unsupported=1,
                                     unsupported_accepted=1,outside=1,outside_accepted=0))

    def test_calibration_excludes_entire_prompt(self):
        labels=["a","b"]
        bank=[v.ex.Row("pi",g,"pi",m,g+m) for g in ("one","two") for m in labels]
        base=np.array([[1.,0.]]*4)
        z=np.tile([1.,0.,1.,0.],(4,1))
        z[:2,:2]=100
        z[2:,2:]=100
        np.testing.assert_allclose(r.calibration(bank,labels,base,[z,z]),[1,1,1])
