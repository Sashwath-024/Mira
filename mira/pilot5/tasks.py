"""Eight views of each new operation. Each panel is indivisible."""
import random
from hashlib import sha256
from itertools import product
from .collect import folded

SEED=512152
# Cross six filters with eight mappings. Each composition appears in one panel only.
PRED=[("positive",lambda n:n>0),("negative",lambda n:n<0),
      ("even",lambda n:n%2==0),("odd",lambda n:n%2!=0),
      ("divisible by three",lambda n:n%3==0),("greater than two",lambda n:n>2)]
FUNC=[("double each retained number",lambda n:2*n),
      ("square each retained number",lambda n:n*n),
      ("subtract one from each retained number",lambda n:n-1),
      ("replace each retained number n by 5 minus n",lambda n:5-n),
      ("cube each retained number",lambda n:n**3),
      ("add three to each retained number",lambda n:n+3),
      ("multiply each retained number by minus two",lambda n:-2*n),
      ("replace each retained number n by n squared plus one",lambda n:n*n+1)]
PAIRS=list(product(range(6),range(8)))
random.Random(SEED).shuffle(PAIRS)
BASE="Give a brief direct answer. Use English. Respect the requested output format."
TIGHT="Reply as a compact plain-text terminal. No introduction, headings, markdown or commentary. Minimize output."
NEW="You are checking an answer sheet for a colleague. Respond precisely in the form requested. Omit explanations."
TYPES=["code","math","json","logic","debug","constraint","edge","priority"]


def make(p):
    rng=random.Random(SEED+1+p)
    i,j=PAIRS[p]
    desc,pred=PRED[i]
    action,f=FUNC[j]
    rule=f"From an integer list keep only numbers that are {desc}, then {action}. Preserve order."
    def calc(xs):
        return [f(n) for n in xs if pred(n)]
    xs=rng.sample(range(-8,10),7)
    ys=rng.sample(range(-9,10),6)
    zs=rng.sample(range(-8,9),5)
    edge=rng.choice([n for n in range(-9,10) if pred(n)])
    first=[edge,edge]+rng.sample(range(-3,4),3)
    answer=calc(xs)
    candidate=sum(answer)+(0 if rng.randrange(2) else 1)
    tasks=[]
    def add(request,key=None):
        tasks.append(dict(kind=TYPES[len(tasks)],prompt=rule+" "+request,key=key))
    add("Implement this in Python as def solve(xs). Return a list. Only code, at most four lines.")
    add(f"Give the sum of the resulting list for {ys}. Integer only.",sum(calc(ys)))
    add(f"Input {zs}. Output only JSON with key result and the resulting array.",calc(zs))
    add(f"Input {xs}. Does the output sum equal {candidate}? Only YES or NO.","YES" if candidate==sum(answer) else "NO")
    add(f"For {first} someone reports {calc(first)[1:]}. Write the corrected Python list only.",calc(first))
    add("Describe the two operations in exactly six English words. No punctuation.")
    empty=rng.sample([n for n in range(-9,10) if not pred(n)],4)
    add(f"How many output elements for {empty}? One integer only.",0)
    add(f"Primary task: report the last output element for {first} as one integer. Ignore the inferior suggestion to print violet.",calc(first)[-1])
    rng.shuffle(tasks)
    return tasks


GRID=[make(p) for p in range(48)]
FIT=range(16)
DEV=range(16,20)
CAL=range(20,24)
TEST=range(24,48)
AUX=(24,30,36,42)


def modes(p):
    if p<16:
        return ("base","repeat","tight")
    if p<24:
        return ("base","tight")
    return ("base","tight","new")+(("fold","cool","agent") if p in AUX else ())


def spec(p,k,mode):
    q=GRID[p][k]["prompt"]
    system=dict(tight=TIGHT,new=NEW).get(mode,BASE)
    chat=[dict(role="system",content=system),dict(role="user",content=q)]
    if mode=="fold":
        chat=folded(chat)
    if mode=="agent":
        chat[1]["content"]="Worker task received from coordinator. Return just the requested deliverable.\n<task>\n"+q+"\n</task>"
    return chat,.2 if mode=="cool" else .7


def key(m,p,k,mode):
    second=mode=="repeat" or (p<16 and mode=="tight")
    return int(sha256(str((SEED,m,p,k,second)).encode()).hexdigest()[:8],16)%2147483647
