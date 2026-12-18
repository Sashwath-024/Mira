"""Development, calibration and assessment have separate prompt blueprints."""
import hashlib,random

SEED=819553
KINDS=["numeric","logic","record","code","repair","constraints","choice","writing"]
PHASES={"dev":range(16),"cal":range(16,28),"assess":range(28,60)}
PHRASES=["Answer briefly. Give only what is requested, without commentary.",
         "Make the deliverable compact and self-contained. Omit a preamble.",
         "Follow the specified output format. Do not explain your thinking."]
WORDS="agate alder amber anise apple arch ash bark bay beech birch bluff brook cane cedar chalk cherry clay cliff cloud coal coral crane creek dune elm fern fir flint frost glen gold grove haze heath hill iris jade lake lark leaf lime linen maple marsh mint moss oak olive opal palm pine plum pond quartz rain reed ridge river rose sage sand sea shell sky slate snow spring star stone sun tide vale wave west willow wind wood wren".split()
random.Random(SEED).shuffle(WORDS)


def key(p,k,r):
    return int(hashlib.sha256(f"{SEED}/{p}/{k}/{r}".encode()).hexdigest()[:8],16)%2147483647


def panel(p):
    rng=random.Random(SEED+p)
    w=WORDS[p]
    a,b,c=rng.sample(range(11,80),3)
    j=int(p>=16)+int(p>=28)
    tag=f"{w}-{a}"
    banks=[
      [(f"Shipment {tag} packs {a*b+c} items into boxes of {b}. Give full boxes, leftover items and boxes needed in total as a comma separated triple.",
        f"{(a*b+c)//b},{(a*b+c)%b},{(a*b+c+b-1)//b}"),
       (f"At {tag} the rule is: every dax is green. Some green items are tall. Must a dax be tall? Give YES or NO and one short reason.","NO"),
       (f"Convert '{w}|{a}|{b}' into a JSON object with id, width and height. Numbers as integers. JSON only.",dict(id=w,width=a,height=b)),
       (f"At {tag}, write Python def clip(xs) to keep values between {min(a,b)} and {max(a,b)} inclusive in order. At most five lines. Code only.",None),
       (f"Fix the bug in Python 'def head_{w}(xs): return xs[1]' to return the first value or None for empty input. Only corrected code.",None),
       (f"Give three lowercase words starting with {w[0]} that describe a forest. Separate with slashes. Exclude {w}.",None),
       (f"List four everyday objects associated with {w} in order from light to heavy. Use one line.",None),
       (f"Turn this into a polite request of twelve words or fewer: Send the {w} files before {a} minutes pass.",None)],
      [(f"Ticket {tag} has readings [{a},{b},{c}]. Give the minimum, median and range in that order separated by commas.",
        f"{min(a,b,c)},{sorted([a,b,c])[1]},{max(a,b,c)-min(a,b,c)}"),
       (f"At {tag}, if the pump runs the lamp glows. The lamp is dark. Can the pump be running? Start with YES or NO and add one sentence.","NO"),
       (f"Emit YAML for one {w} sample with keys material, cost and stock on separate lines. Cost {a}, stock {b}. No other text.",None),
       (f"Write a Python function called count_{w} that returns frequencies of words ignoring case. No imports. Code only in six lines or less.",None),
       (f"Repair this Python loop so it prints {w} exactly {a} times: for i in range(1,{a}): print('{w}'). Return only source.",None),
       (f"Supply four distinct verbs that could follow the word {w} in a poem. Use a numbered list. No word longer than six letters.",None),
       (f"Suggest two memorable section titles for a field guide to {w}. One line each, no subtitles.",None),
       (f"Draft one neutral log entry about a {w} sample arriving {b} minutes late. Limit fifteen words.",None)],
      [(f"Station {tag} shows {a} at noon. It increases by {b}, doubles, then falls by {c}. Output the three successive readings, commas only between values.",
        f"{a+b},{2*(a+b)},{2*(a+b)-c}"),
       (f"In the {w} league, Ada beat Ben, Ben beat Cy. Games have no draws. Does that prove Ada beat Cy? Begin YES or NO, justify in at most ten words.","NO"),
       (f"Create a JSON array of two objects. Each has fields label and score. Use {w} with {a}, then {w}2 with {c}. No markdown.",
        [dict(label=w,score=a),dict(label=w+"2",score=c)]),
       (f"Only Python source, maximum six lines. Implement def unique_{w}(xs) returning integers occurring exactly once, in original order.",None),
       (f"Debug Python: def avg_{w}(xs): return sum(xs)//len(xs). Need the arithmetic mean, or zero when empty. Give the replacement function only.",None),
       (f"Invent three two-word names for a cafe; each must include {w}. Format as a single line delimited by semicolons.",None),
       (f"Name five things a traveller might take on a day trip to {w.title()} Island. Just a comma-separated list.",None),
       (f"Write a vivid sentence of 10 to 16 words about {w} at sunrise. Avoid the words light and morning.",None)]
    ]
    tasks=[]
    for k,(text,answer) in enumerate(banks[j]):
        tasks.append(dict(kind=KINDS[k],question=PHRASES[j]+"\n\n"+text,answer=answer))
    rng.shuffle(tasks)
    return tasks


GRID=[panel(p) for p in range(60)]


def chat(p,k):
    return [dict(role="user",content=GRID[p][k]["question"])]
