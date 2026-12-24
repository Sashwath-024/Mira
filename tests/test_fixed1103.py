import numpy as np
from mira.unified.fixed1103 import asked

def test_averaging_questions_beats_one():
    r=np.random.default_rng(0);y=np.repeat(np.arange(4),50);P=r.normal(size=(200,4));P[np.arange(200),y]+=1
    hit=lambda k:np.mean([a==b for a,b,_ in asked(P,y,None,k,np.random.default_rng(1))])
    assert hit(5)>hit(1)>.25
