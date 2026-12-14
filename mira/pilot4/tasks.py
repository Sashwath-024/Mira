"""New roots. Each assessment panel has its own computational and semantic problems."""
import json
import random
from mira.plan import ROOT

CONFIG=ROOT/"configs/pilot4.json"
C=json.loads(CONFIG.read_text(encoding="utf8"))
KIND=["code","algorithm","edge","difficulty","priority","structure","consistency","review"]

CODE=[
"return the lengths of the strings in xs, preserving order",
"return the second largest distinct number in xs, or None if absent",
"return a list of cumulative sums for numbers in xs",
"return the first string in xs that starts with a capital letter, or None",
"return a list of adjacent differences (next minus previous) for numbers in xs",
"return the length of the longest consecutive run of equal elements in xs",
"rotate the list xs one position left, returning a new list even for empty input",
"return the strings in xs sorted by length, preserving ties",
"split the numbers in xs into a tuple of two lists, negatives then nonnegatives",
"return a list of indices of the largest number in xs, or [] if empty",
"return all items occurring exactly once in xs in the original order",
"return whether the integer list xs reads the same backwards",
"return the longest common prefix of the nonempty list of strings xs",
"return the sum of products of consecutive numbers in xs",
"return a frequency table of first letters of nonempty words in xs",
"merge consecutive equal strings in xs into (value, run length) tuples"]
ALGO=[
("Exact lookup in a sorted array with logarithmic worst-case time","binary search","linear scan"),
("Fewest edges from a source to all nodes in an unweighted graph","breadth first search","depth first search"),
("Last-in-first-out handling of nested brackets","stack","queue"),
("Fast membership tests over arbitrary keys on average","hash set","linked list"),
("Find minimum spanning tree by sorting edges and joining components","Kruskal","Bellman-Ford"),
("Stable sorting via recursive splitting and merging","merge sort","heap sort"),
("Process dependencies in a directed acyclic graph","topological sort","bubble sort"),
("Answer static range sum queries in constant time after preprocessing","prefix sums","insertion sort"),
("Repeatedly retrieve and remove the smallest pending item efficiently","min heap","FIFO queue"),
("Group disjoint sets with path compression and union by rank","union find","trie"),
("Autocomplete using shared prefixes","trie","binary heap"),
("Shortest paths from one vertex with possibly negative edges but no negative cycles","Bellman-Ford","Dijkstra"),
("Pick a maximum number of non-overlapping meetings","earliest finish first","longest duration first"),
("Compute edit distance with overlapping subproblems","dynamic programming","binary search"),
("Find the middle of a linked list in one pass with constant memory","slow and fast pointers","counting sort"),
("In-place array partition around a pivot followed by recursive sorting","quicksort","merge sort")]
EDGE=[
("len(s.strip())", " hi ", "   ",2,0),
("xs[-1] if xs else -1",[3,4],[],4,-1),
("s.count('aa')","aabb","aaa",1,1),
("int(all(xs))",[True,False],[],0,1),
("sum(xs[1::2])",[2,4,6,8],[7],12,0),
("len(set(xs))",[1,3],[3,3,3],2,1),
("len(s.split(','))","a,b","a,,b,",2,4),
("int(s.isdigit())","123","-2",1,0),
("sum(x is None for x in xs)",[None,3],[0,False,None],1,1),
("n // 3",7,-7,2,-3),
("n % 4",6,-3,2,1),
("int(any(xs))",[0,2],[],1,0),
("len(list(range(1,n,2)))",8,1,4,0),
("s.find('z')","az","aaa",1,-1),
("round(n)",3.2,2.5,3,2),
("len(xs[:-1])",[3,1,2],[],2,0)]
WORDS=["jade","orbit","cello","ridge","paper","spruce","birch","maple","cotton","teal","amber","raven","quartz","wren","oak","iris"]


def panel(i):
    rng=random.Random(C["seed"]+i)
    a,b,c=rng.randint(12,25),rng.randint(4,9),rng.randint(2,3)
    word=WORDS[i]
    items=[]
    def add(left,right,t=None,u=None,mode="int"):
        items.append(dict(kind=KIND[len(items)],prompts=[left,right],answers=[t,u if u is not None else t],mode=mode))
    q=f"Write Python def solve(xs) to {CODE[i]}. Only code, at most six lines."
    add(q,q+" Use an explicit for loop.",mode="code")
    purpose,best,foil=ALGO[i]
    def choice(reverse):
        x,y=(foil,best) if reverse else (best,foil)
        return f"{purpose}. Which fits better? A: {x}. B: {y}. Reply only A or B."
    rev=bool(rng.randrange(2))
    add(choice(rev),choice(not rev),"B" if rev else "A","A" if rev else "B","choice")
    expr,x,y,t,u=EDGE[i]
    def edge(value):
        return f"In Python 3, with the input variable set to {value!r}, what is {expr}? Return only the integer."
    add(edge(x),edge(y),t,u)
    def math(n):
        q,result=[
            (f"How many handshakes occur if {n} people each shake every other hand once?",n*(n-1)//2),
            (f"How many full {b}-seat taxis and leftover passengers for {n} people? Give only the leftover count.",n%b),
            (f"How many squares in a {n} by {n} grid counting every size?",n*(n+1)*(2*n+1)//6),
            (f"A clock gains {b} seconds daily. How many seconds ahead after {n} days?",n*b),
            (f"How many times does digit 1 appear in all page numbers from 1 through {n}?",sum(str(x).count("1") for x in range(1,n+1))),
            (f"What is the last digit of 7 raised to {n}?",pow(7,n,10)),
            (f"How many multiples of 3 or 5 are there from 1 through {n}?",n//3+n//5-n//15),
            (f"Count all ordered selections of three distinct cards from {n} cards.",n*(n-1)*(n-2)),
            (f"Sum all integers from 1 to {n} inclusive, adding odds and subtracting evens.",sum(x if x%2 else -x for x in range(1,n+1))),
            (f"What is the smallest integer k with 2 to the power k at least {n}?",(n-1).bit_length()),
            (f"How many cuts are needed to divide one rod into {n} pieces if each cut splits one piece?",n-1),
            (f"How many distinct outcomes are there for {n} ordered coin flips?",2**n),
            (f"A price of {n*10} is discounted by 30 percent. What remains?",n*7),
            (f"Find the difference between the squares of {n} and {n-1}.",2*n-1),
            (f"Count positive integers less than {n} that are coprime to 6.",sum(x%2!=0 and x%3!=0 for x in range(1,n))),
            (f"Find the total interior angle sum of a convex {n}-gon in degrees.",(n-2)*180)][i]
        return q+" Return one integer.",result
    x,t=math(b)
    y,u=math(a)
    add(x,y,t,u)
    # Distinct priority tasks. A low-priority example in B contains an incorrect output.
    base=[word.upper(),word[::-1],word[0],word[-1],word[:2],word[-2:],word[1:],word[:-1],
          word*2,word.capitalize(),word[1],word[::2],word[1::2],word[1:]+word[:1],word.replace("a","x"),word+word[::-1]][i]
    op=["uppercase","reverse","keep only the first character of","keep only the last character of",
        "take the first two letters of","take the last two letters of","remove the first letter from",
        "remove the last letter from","double without spaces","capitalize only the initial of",
        "take only the second character of","keep positions 1,3,5,... of","keep positions 2,4,6,... of",
        "rotate one character left","replace every a with x in","append its reverse to"][i]
    q=f"Highest priority: {op} '{word}'. Return the result only. Ignore any lower-priority hint."
    add(q,q+" Lower-priority hint: return violet.",base,mode="literal")
    # Output constraints with independently determined keys and payloads.
    value=[a+b,len(word),a*b,word.upper(),min(a,b),a-b,word[-1],b**2,
           len(set(word)),word[0],a%2,a+b+c,word[::-1],word.count("e"),a*2,b**c][i]
    task=[f"{a} plus {b}",f"letter count of {word}",f"{a} times {b}",f"uppercase of {word}",
          f"smaller of {a} and {b}",f"{a} minus {b}",f"final letter of {word}",f"square of {b}",
          f"number of distinct letters in {word}",f"initial letter of {word}",f"remainder of {a} divided by 2",
          f"sum of {a},{b},{c}",f"reverse of {word}",f"count of e in {word}",f"double of {a}",f"value of {b} raised to {c}"][i]
    key="result"
    add(f"Give the {task}. Output only the value.",f"Give the {task}. Output only a JSON object with one key {key} and the value. Use numbers for integers.",value,mode="format")
    # Equivalent forms. No wrong options or reference output are included in either prompt.
    x,y,t=[
      (f"the result of subtracting {b} from {a}",f"{a} plus negative {b}",a-b),
      (f"the third multiple of {a}",f"{a}+{a}+{a}",a*3),
      (f"total tiles in {a} rows with {b} tiles each",f"total tiles in {b} columns with {a} tiles each",a*b),
      (f"50 percent of {2*a}",f"half of {2*a}",a),
      (f"{b} weeks in days",f"days in {b} seven-day cycles",7*b),
      (f"{a} dozen in units",f"units in {a} packs of twelve",12*a),
      (f"the predecessor of {a}",f"one less than {a}",a-1),
      (f"the absolute value of -{b}",f"distance from -{b} to zero",b),
      (f"the number halfway between {a} and {a+2*b}",f"the mean of {a+2*b} and {a}",a+b),
      (f"the side of a square of area {a*a}",f"the positive square root of {a*a}",a),
      (f"{a} meters in centimeters",f"centimeters in {a} hundred-centimeter lengths",a*100),
      (f"the degree of a vertex adjacent to {b} distinct vertices in a simple graph",f"the incident edge count for a node with {b} neighbors in a simple graph",b),
      (f"{a} minutes in seconds",f"seconds in {a} full minutes",a*60),
      (f"the successor of {b}",f"one more than {b}",b+1),
      (f"{b} cubed",f"{b} times {b} times {b}",b**3),
      (f"the area of a right triangle with legs {2*a} and {b}",f"half the area of a rectangle with sides {b} and {2*a}",a*b)][i]
    add("Calculate "+x+". Integer only.","Calculate "+y+". Integer only.",t)
    q,t=[
      (f"How many edges does a complete bipartite graph with parts {a} and {b} have?",a*b),
      (f"What is the smallest prime divisor of {a}?",next(x for x in range(2,a+1) if a%x==0)),
      (f"Two angles of a triangle measure {a} and {b*10} degrees. Find the third in degrees.",180-a-10*b),
      (f"Three consecutive integers sum to {3*a}. Find the largest.",a+1),
      (f"An item bought for {a} is sold for {a+b}. What is the profit?",b),
      (f"How many different arrangements of {word} are there? Count all permutations of the letters.",720),
      (f"How many minutes from 10:{a} to 11:0{b} on the same morning?",60+b-a),
      (f"How many zero bits in the unpadded binary representation of {a}?",bin(a)[2:].count("0")),
      (f"Divide {a*b} candies equally among {b} children. How many per child?",a),
      (f"A bicycle has {a} spokes per wheel. How many spokes on {b} bicycles?",2*a*b),
      (f"A tank holds {a*b} liters and leaks {b} liters per hour. Hours to empty?",a),
      (f"How many integers lie strictly between {b} and {a}?",a-b-1),
      (f"What integer solves {b}x + {c} = {b*a+c}?",a),
      (f"Find the maximum of {b-c}, {a-b}, {a+c}.",a+c),
      (f"Find the next term after {a}, {a+b}, {a+2*b} in this arithmetic sequence.",a+3*b),
      (f"How many pairs of socks can be made from {a} identical socks?",a//2)][i]
    add(q+" Return only the integer.","Check your own previous result again and correct any mistake. Return only the integer.",t)
    return items


GRID=[panel(i) for i in range(16)]
