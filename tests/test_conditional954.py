import unittest
from unittest.mock import patch
from mira.unified import project953 as p, screen954 as s
from mira.unified.fingerprint944 import availability, np

class Conditional(unittest.TestCase):
    def test_train_mask(self):
        y=np.array([0,2,2,3])
        mask=availability(y,np.array(["a","a","b","b"])).numpy()
        self.assertEqual(mask.shape,(4,20))
        self.assertTrue(mask[np.arange(4),y].all())
        self.assertFalse(mask[0,3] or mask[3,0])
        self.assertEqual(mask.sum(),8)

    def test_ties(self):
        z=np.array([1,3,3,4])
        k=np.array([True,True,True,False])
        self.assertEqual(s.matched(z,k,1).tolist(),[False,True,True,True])
        self.assertFalse(s.matched(z,k,0).any())

    def test_link(self):
        def event(i,model,stop):
            return i,dict(model=model,choices=[dict(delta=dict(role="assistant",content="abc "),
                  finish_reason="stop" if stop else None)])
        a=event(1,"a",False)
        b=event(2,"a",True)
        with patch.object(p.ag,"model",side_effect=lambda m:m),patch.object(p.src.matched,"clean",side_effect=lambda t:t):
            self.assertEqual(p.answer([b,a],"a"),"abc abc ")
            for rows in ([a],[a,a,b],[a,event(3,"a",True)],[a,event(2,"unknown",True)],[event(1,"b",False),b]):
                self.assertIsNone(p.answer(rows,"a"))
            b[1]["choices"][0]["delta"]["tool_calls"]=[{}]
            self.assertIsNone(p.answer([a,b],"a"))
