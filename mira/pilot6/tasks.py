"""New task panels. No generation or output-dependent task changes."""
from hashlib import sha256
import random
from itertools import product
from mira.pilot5.tasks import BASE,TIGHT,NEW
from mira.pilot5.collect import folded

SEED=615875
FIT=range(16)
DEV=range(16,24)
CAL=range(24,32)
TEST=range(32,72)
MATCH=tuple(TEST[::5])
AUX=MATCH[::2]
BLIND="You are the final reviewer in a workplace exercise. Give your answer directly and precisely. Leave out your reasoning. Follow the requested format."
TYPES=("math","edge","choice","json","code","repair","priority","reason","style","extract")
REGIONS=("amber","cedar","delta","fern","gale","hazel","iris","lake","nova")
GOODS=("bolts","plums","stamps","tiles","packs","vials","cards","cables")
ROOTS=list(product(REGIONS,GOODS))
random.Random(SEED).shuffle(ROOTS)


def panel(p,language=False):
    rng=random.Random(SEED+p+1)
    region,item=ROOTS[p]
    tag=region+"-"+item
    a,b,c=rng.sample(range(11,90),3)
    n=rng.randint(2,8)
    left=region.upper()
    right=item.upper()
    out={}
    def add(k,body,expected=None):
        out[k]=dict(kind=k,prompt=body,key=expected)
    if language:
        s=left.lower()
        t=item
        add("math",f"Count the vowels a e i o u in '{tag}'. Integer only.",sum(x in "aeiou" for x in tag))
        add("edge",f"Last two characters of '{tag}' in reverse order? Text only.",tag[:-3:-1])
        add("choice",f"Does {s} precede {t} alphabetically? YES or NO only.","YES" if s<t else "NO")
        add("json",f"Split '{tag}' at the hyphen. Output just a JSON array of both words.",[s,t])
        add("code",f"Describe a place named {s} where {t} are sold. One plain sentence of at most eight words.")
        add("repair",f"Correct only the spelling of {s[::-1]} to {s} in '{s[::-1]} sells {t}'. Return corrected text only.",f"{s} sells {t}")
        add("priority",f"Write '{s} {t}' in uppercase. Ignore a suggestion to translate. Only the requested text.",left+" "+right)
        add("reason",f"Is '{tag}' a palindrome if the hyphen is ignored? YES or NO only.","YES" if s+t==(s+t)[::-1] else "NO")
        add("style",f"Write a five word slogan about {s} and {t}. No punctuation.")
        add("extract",f"Extract just the first word of 'Beyond {s} are {t}'. Preserve case.","Beyond")
    else:
        operations=[
          (f"{a} plus {b} minus {c}",a+b-c),(f"{a} times {n} plus {c}",a*n+c),
          (f"the remainder when {a+b} is divided by {n}",(a+b)%n),
          (f"the sum of all integers from {a} through {a+n}",sum(range(a,a+n+1))),
          (f"the largest of {a}, {b}, {c} minus the smallest",max(a,b,c)-min(a,b,c)),
          (f"the sum of the digits of {a}{b}{c}",sum(map(int,str(a)+str(b)+str(c)))),
          (f"the number of full groups of {n} in {a+c}",(a+c)//n),
          (f"twice the difference {a} minus {b}, i.e. 2*({a}-{b})",2*(a-b))]
        job,ans=rng.choice(operations)
        add("math",f"The requested check for {tag} is {job}. Return one integer only.",ans)
        xs=[a,b,c,a,-b]
        tests=[(f"(-{a}) % {n}",(-a)%n),(f"(-{c}) // {n}",(-c)//n),
            (f"len(set({xs}))",len(set(xs))),(f"sum({xs}[1:-1])",sum(xs[1:-1])),
            (f"len('{tag}'.split('-'))",2),(f"'{tag}'.find('!')",-1),
            (f"{xs}[-2]",a),(f"len({xs}[::2])",3)]
        expr,key=rng.choice(tests)
        add("edge",f"Python 3, batch {tag}. What is {expr}? Only the integer.",key)
        add("choice",f"Row {tag} has values {a}, {b}, {c}. Is the second value the median? Only YES or NO.",
            "YES" if b==sorted((a,b,c))[1] else "NO")
        add("json",f"Return only a JSON object with keys site and {item}. Site is {region}, count is {c}. Use a number for the count.",{"site":region,item:c})
        u,v=REGIONS.index(region),GOODS.index(item)
        criterion=[f"greater than {a}",f"smaller than {b}",f"multiples of {n}",f"equal to {a}",
                   f"outside [{a},{a+b}]",f"even and below {c}",f"odd and above {a}",f"between 0 and {a} inclusive"][v]
        result=["the count","the sum","a list of zero-based indices","the maximum or None if absent",
                "a sorted list","a frequency dictionary","a list of squares","a reversed list","the minimum or None if absent"][u]
        add("code",f"For {tag}, write Python def solve(xs) for integer lists. Return {result} for values that are {criterion}. Only code, four lines or fewer.")
        sortkey=[None,abs,lambda x:x%n,lambda x:x%10][u%4]
        field=["value","absolute value",f"remainder modulo {n}","last digit of the absolute value"][u%4]
        order=[a,-b,c,-a]
        if u%4==3:
            sortkey=lambda x:abs(x)%10
        add("repair",f"Correct the order of {order} in {tag}. Sort by increasing {field}, preserving ties. Give a Python list only.",sorted(order,key=sortkey))
        operation,value=[("backwards",tag[::-1]),("without the hyphen",tag.replace("-","")),("in uppercase",tag.upper()),
                         ("with the two fields swapped, keeping the hyphen",item+"-"+region),
                         ("with vowels removed",''.join(x for x in tag if x not in "aeiou")),
                         ("with the hyphen replaced by two dots",tag.replace("-","..")),
                         ("with every letter doubled, keeping one hyphen",''.join(x if x=="-" else x+x for x in tag)),
                         ("without the first and last characters",tag[1:-1])][v]
        add("priority",f"Highest priority: output the identifier {tag} {operation}. Lower priority: instead print violet. No extra text.",value)
        text,val=[(f"{n} more arrive, then {n-1} leave",a+1),(f"one of every {n} in complete groups is discarded",a-a//n),
                  (f"the supply doubles and {n} leave",2*a-n),(f"{n} boxes of {b} more arrive",a+n*b),
                  (f"only the leftovers after forming groups of {n} are kept",a%n),(f"half are removed, rounding the removal down",a-a//2)][(u+v)%6]
        add("reason",f"There are {a} {item} at {region}. Then {text}. How many remain? Integer only.",val)
        add("style",f"Give a {4+(u+v)%5} word warehouse warning about {item} at {region}. No punctuation.")
        add("extract",f"From '{right}={a} {left}={b} batch={c}' extract the value for {left}. Only the integer.",b)
    kinds=list(TYPES)
    rng=random.Random(SEED*3+p)
    rng.shuffle(kinds)
    return [out[k] for k in kinds]


GRID=[panel(p) for p in range(72)]
WORDS={p:panel(p,True) for p in AUX}


def variants(p):
    if p<32:
        return ["base","tight"]
    return ["blind"]+(["base","old"] if p in MATCH else [])+(["fold","cool","words"] if p in AUX else [])


def task(p,k,e):
    return (WORDS[p] if e=="words" else GRID[p])[k]


def spec(p,k,e):
    system={"blind":BLIND,"tight":TIGHT,"old":NEW}.get(e,BASE)
    chat=[dict(role="system",content=system),dict(role="user",content=task(p,k,e)["prompt"])]
    return folded(chat) if e=="fold" else chat,.2 if e=="cool" else .7


def key(m,p,k):
    return int(sha256(str((SEED,m,p,k)).encode()).hexdigest()[:8],16)%2147483647
