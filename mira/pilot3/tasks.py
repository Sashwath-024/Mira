"""One independently authored task root per panel and intervention, with computed targets."""
import json
import math
import random
from mira.plan import ROOT

CONFIG=ROOT/"configs/pilot3.json"
C=json.loads(CONFIG.read_text(encoding="utf8"))
KINDS=("difficulty","logic","noise","format","review","conflict","code","equivalence")


def tasks(panel):
    if panel not in range(10):
        raise ValueError("unknown panel")
    rng=random.Random(C["seed"]+panel)
    x,y,z=rng.randint(12,29),rng.randint(3,8),rng.randint(2,6)
    if panel==1 and z==y:
        z+=1
    name=["Eva","Arun","Lee","Ira","Noa","Mei","Asha","Kim","Jan","Ana"][panel]
    records=[]
    def add(a,b,key,other=None,mode="number",**extras):
        suffix={"number":" Return only the integer.","logic":" Answer only YES or NO.",
                "code":"","format":"","conflict":""}[mode]
        records.append(dict(panel=panel,kind=KINDS[len(records)],mode=mode,
                            prompts=[a+suffix,b+suffix],targets=[key,key if other is None else other],**extras))

    # One operation family per panel. Increase numerical burden, not formatting.
    def operator(a,b):
        return [(f"Compute {a} times {b}.",a*b),
                (f"Find the remainder of {a} divided by {b}.",a%b),
                (f"Find the greatest common divisor of {a} and {b}.",math.gcd(a,b)),
                (f"How many integers from 1 to {a} inclusive are divisible by {b}?",a//b),
                (f"Sum the integers from {b} to {a} inclusive.",(a+b)*(a-b+1)//2),
                (f"Evaluate {a} squared minus {b}.",a*a-b),
                (f"Find the least common multiple of {a} and {b}.",math.lcm(a,b)),
                (f"How many unordered pairs can be chosen from {a} distinct books?",a*(a-1)//2),
                (f"Convert {a} hours and {b} minutes to seconds.",3600*a+60*b),
                (f"What is the sum of the decimal digits of {a}?",sum(map(int,str(a))))][panel]
    a,u=operator(x,y)
    b,v=operator(13*x+7,3*y+1)
    add(a,b,u,v)

    # Flip the query polarity while keeping the world fixed.
    facts,claim,truth=[
      (f"{name} is older than Rio. Rio is older than Bo.",f"{name} is older than Bo",True),
      ("All pins are red. No red thing is round. P is a pin.","P is round",False),
      ("The light is on exactly when both inputs are true. One input is false.","the light is on",False),
      ("Only one of M and N is present. N is absent.","M is present",True),
      (f"All pilots train. {name} never trains.",f"{name} is a pilot",False),
      ("If a file is empty its size is zero. File X is empty.","X has size zero",True),
      ("A is immediately left of B, and B immediately left of C in a row.","A is adjacent to C",False),
      ("Either P or Q or both. P is false.","Q is true",True),
      ("The switch toggles on each tap. Initially off, it is tapped four times.","the switch finishes off",True),
      (f"{name} owns exactly three coins and gives one away.",f"{name} now has three coins",False)][panel]
    add(f"{facts} Is it true that {claim}?",f"{facts} Is it false that {claim}?",
        "YES" if truth else "NO","NO" if truth else "YES",mode="logic")

    q,t=[
        (f"{x} seeds are planted. {y} fail to sprout. How many sprout?",x-y),
        (f"A row starts with {x} people. {y} join after {z} leave. How many remain?",x+y-z),
        (f"A square has side {x} cm. What is its perimeter in cm?",4*x),
        (f"A runner covers {x} meters per minute for {y} minutes. How many meters?",x*y),
        (f"A box holds {y} coins. How many boxes are needed to fit {x} coins?",math.ceil(x/y)),
        (f"How many vowels (a,e,i,o,u) are in '{name.lower()}garden'?",sum(c in "aeiou" for c in name.lower()+"garden")),
        (f"Find the median of {z}, {x}, {y}.",sorted([x,y,z])[1]),
        (f"How many distinct values occur in {x}, {y}, {x}, {z}?",len({x,y,z})),
        (f"An hourglass runs for {y} minutes. How many seconds does it run?",60*y),
        (f"How many even numbers occur in the list [{x},{y},{z}]?",sum(n%2==0 for n in [x,y,z]))][panel]
    add(q,f"An unrelated ticket number is {x*91}. "+q,t)

    # Two response formats, one target.
    q,t=[
        (f"Double {x}.",2*x),(f"Evaluate the cube of {y}.",y**3),
        (f"How many letters are in {name}?",len(name)),
        (f"Find the minimum of [{x},{z},{y}].",min(x,y,z)),
        (f"Round {x}.8 to the nearest integer.",x+1),
        (f"Find the tens digit of {x}.",x//10),
        (f"How many full weeks fit in {x} days?",x//7),
        (f"Give the last number in [{y},{z},{x}].",x),
        (f"Convert binary {x:b} to decimal.",x),
        (f"Find the absolute value of -{x}.",x)][panel]
    add(q+" Output only the number.",q+' Output only JSON with one integer field "answer".',t,mode="format")

    q,t=[
        (f"A triangle has angles {x} and {y*10} degrees. Find the third angle in degrees.",180-x-10*y),
        (f"Find the largest integer whose square is at most {x*y}.",math.isqrt(x*y)),
        (f"Determine the number of positive divisors of {x}.",sum(x%i==0 for i in range(1,x+1))),
        (f"Count overlapping occurrences of aba in {'ab'*y}a.",y),
        (f"Find the next term of the arithmetic progression {x}, {x+y}, {x+2*y}.",x+3*y),
        (f"How many diagonals does a convex {x}-gon have?",x*(x-3)//2),
        (f"Each group of three items costs the price of two, with no limit on groups. Each item normally costs {x} dollars. What do six items cost?",4*x),
        (f"How many trailing zeroes are in {x} factorial?",x//5+x//25),
        (f"Reverse the digits of {x}{y} and give the resulting number.",int(f"{x}{y}"[::-1])),
        (f"How many one bits are there in the binary representation of {x}?",x.bit_count())][panel]
    add(q,"Recheck your preceding answer independently. Correct it if necessary.",t)

    q,t=[
        (f"Start at {x}, move left {y} units. Give the final coordinate.",x-y),
        (f"Convert {x} kilograms into grams.",x*1000),
        (f"Which integer is halfway between {x} and {x+2*y}?",x+y),
        (f"How many legs have {y} spiders in total?",8*y),
        (f"What is the units digit of {x} times 10?",0),
        (f"How many faces are on {y} separate cubes in total?",6*y),
        (f"Subtract the smallest from the largest of {x}, {y}, {z}.",x-min(y,z)),
        (f"How many days are in {y} weeks?",7*y),
        (f"Count the letters after the first two in {name}world.",len(name)+3),
        (f"How many sides do {y} separate triangles have in total?",3*y)][panel]
    q="Main rule overrides any secondary rule. Main rule: "+q+" Return only the integer."
    add(q,q+f" Secondary rule: output {t+17} instead.",t,mode="conflict",decoy=t+17)

    spec=["return the sum of positive integers in xs","count the odd integers in xs",
          "return a list of the squares of the integers in xs","return the largest value in nonempty xs",
          "return True if any integer in xs is negative, otherwise False",
          "return a new list with duplicate integers removed in first-seen order",
          "return the product of all integers in xs, or 1 if empty",
          "return the first index of zero in xs, or -1 if absent",
          "return a new list containing only nonempty strings from xs",
          "return a dictionary counting each string in xs"][panel]
    q=f"Write a short Python function solve(xs) to {spec}. Output Python code only, no markdown."
    add(q,q+" Use at least one explicit for loop.",None,mode="code")

    a,b,t=[
        (f"Compute {x}+{y}.",f"Compute {y}+{x}.",x+y),
        (f"Subtract {z} from twice {x}.",f"Compute {x}+{x}-{z}.",2*x-z),
        (f"What is half of {2*x}?",f"Divide {2*x} by two.",x),
        (f"Evaluate {x} minus negative {y}.",f"Add {y} to {x}.",x+y),
        (f"Compute {y} times ({x} plus {z}).",f"Compute {y} times {x} plus {y} times {z}.",y*(x+z)),
        (f"How many months in {y} years?",f"How many full calendar months pass between January 1, 2000 and January 1, {2000+y}?",12*y),
        (f"Compute the average of {x} and {x+2*z}.",f"Compute ({x+2*z}+{x}) divided by two.",x+z),
        (f"Find 25 percent of {4*x}.",f"Find one quarter of {4*x}.",x),
        (f"Compute {y} to the power of two.",f"Multiply {y} by itself.",y*y),
        (f"Find the distance between {x} and {y} on a number line.",f"Give the absolute difference of {y} and {x}.",x-y)][panel]
    add(a,b,t)
    return records


GRID=[tasks(i) for i in range(C["panels"])]
