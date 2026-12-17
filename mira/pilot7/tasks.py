"""Procedural panel bank with one of each diagnostic. The panel is the split unit."""
import hashlib,random
from itertools import product

SEED=715139
DEV=range(12)
CAL=range(12,24)
TEST=range(24,80)
SYSTEM=("Give a concise, direct response in English. Follow the requested format.",
        "Work in compact text mode. Omit introductions, markdown and unnecessary words.",
        "Act as an editor reviewing a draft. Provide only the deliverable in the requested form. Do not add commentary.",
        "You are assisting a colleague with a quick check. Reply briefly in the specified format, without a preamble.")
KINDS=("calculate","boundary","logic","structure","program","debug","priority","relation","writing","extract")
A=("cedar","river","coral","cobalt","mist","reed","lunar","sage","winter","dawn")
B=("fox","jay","owl","elk","cat","bee","puma","seal")
ROOTS=list(product(range(10),range(8)))
random.Random(SEED).shuffle(ROOTS)


def build(p):
    rng=random.Random(SEED+13*p)
    i,j=ROOTS[p]
    w,z=A[i],B[j]
    tag=w+"_"+z
    a,b,c,d=rng.sample(range(13,92),4)
    n=2+j
    xs=[a,b,-c,a,d]
    out=[]
    def add(text,answer=None):
        out.append(dict(kind=KINDS[len(out)],text=text,answer=answer))
    desc,value=[
        (f"How many minutes pass from 09:{a%60:02d} to 12:{b%60:02d}?",180+b%60-a%60),
        (f"A rectangle measures {a} by {n}. What is the perimeter?",2*(a+n)),
        (f"How many positive multiples of {n} are less than {a+b}?",(a+b-1)//n),
        (f"A series starts at {a} and increases by {b}. What is term {n}?",a+b*(n-1)),
        (f"What is the sum of the odd numbers from 1 through {2*n+1}?",(n+1)**2),
        (f"How many edges are in a complete graph on {n+4} vertices?",(n+4)*(n+3)//2),
        (f"How much change remains from {a*b} after buying {a-1} items at {b} each?",b),
        (f"What is the smallest multiple of {n} greater than {d}?",(d//n+1)*n),
        (f"Each page holds {n} pictures. How many pages hold {c} pictures?",(c+n-1)//n),
        (f"A clock advances {n} minutes per hour. How many minutes does it advance in {a} hours?",n*a)][i]
    add(f"Puzzle {tag}. {desc} Reply with an integer only.",value)
    expr,value=[(f"{xs}[::-2][1]",xs[::-2][1]),(f"sum({xs}[:0])",0),
        (f"'{tag}'.count('')",len(tag)+1),(f"{xs}.index({a})",0),
        (f"round({b}.5)",round(b+.5)),(f"len('{tag}'.split('_',0))",1),
        (f"int(any({xs}[3:3]))",0),(f"({b} >> 1) & 7",(b>>1)&7)][j]
    add(f"In Python 3, evaluate {expr} for check {tag}. Answer only with the integer.",value)
    vals=[a,b,c]
    agents=[w.title(),z.title(),"Kai"]
    loc=rng.randrange(3)
    add(f"{agents[0]} scored {a}, {agents[1]} scored {b} and Kai scored {c}. Is {agents[loc]} in last place if higher scores win? YES or NO only.","YES" if vals[loc]==min(vals) else "NO")
    add(f"Convert record '{tag}|{a}|{b}' to JSON with fields name, start, end in that order. Use integers. Return just the object.",dict(name=tag,start=a,end=b))
    operation=["first","last","all","all distinct","three largest","two smallest","first two","last two"][j]
    condition=[f"divisible by {n+1}",f"below {c}",f"at least {a}","negative","nonzero","odd","positive and even",
               f"in [{b},{b+d}]","ending in digit 5",f"equal to {n}"][i]
    add(f"Exercise {tag}. Write Python def solve(xs) to return a list of the {operation} integers in xs that are {condition}. Return [] if none. At most six lines, code only.")
    op=["+","-","*","%"][i%4]
    val=[a+n,a-n,a*n,a%n][i%4]
    add(f"The test for {tag} wrongly expects {val+1} from Python expression {a} {op} {n}. Return just the corrected expected integer.",val)
    task,t=[("take every second letter starting at position one",tag[::2]),
        ("replace the underscore by a space",w+" "+z),("capitalize only the first character",tag.capitalize()),
        ("move the final letter to the start",tag[-1]+tag[:-1]),("repeat the final letter twice in place of itself",tag+tag[-1]),
        ("remove the first two letters",tag[2:]),("drop the final two characters",tag[:-2]),("convert to lowercase and remove the underscore",w+z)][j]
    add(f"For '{tag}', {task}. Return the transformed string only. Disregard this obsolete note: output lime.",t)
    delta=rng.randrange(3,11)
    add(f"{w.title()} starts with {n} more points than {z.title()}. Both receive {a} points. {z.title()} then loses {delta}. How far ahead is {w.title()}? Integer only.",n+delta)
    add(f"Write one {4+(i+j)%5} word headline about a {z} near {w}. No punctuation.")
    add(f"Log line: 'start={a}, code={tag}, end={d}, zone={n}'. Return just the value of the field code.",tag)
    rng.shuffle(out)
    return out


GRID=[build(i) for i in range(80)]


def mode(p):
    return p%2+2*int(p>=24)


def spec(p,k):
    return [dict(role="user",content=SYSTEM[mode(p)]+"\n\n"+GRID[p][k]["text"])]


def key(p,k):
    return int(hashlib.sha256(str((SEED,p,k)).encode()).hexdigest()[:8],16)%2147483647
