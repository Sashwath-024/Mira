"""Independent read-only comparison against original training inputs and new partitions."""
import re,itertools
from .data import rows,earlier,raw,tokenizer,norm,h,Counter,LABELS,ROOT,save,file,ensure,CAP,ALABELS,json


def main():
    memory=list(map(json.loads,raw("memory").splitlines()))
    ensure(len(memory)==len({(v["conversation_id"],v["qid"]) for v in memory})==200 and
           len({v["conversation_id"] for v in memory})==10,"conversation grid")
    for i in range(4):
        a=json.loads(raw("j"+str(i)))
        ensure(len(a)==len({r["id"] for r in a})==100,"Julis IDs")
    for m,vs in enumerate(ALABELS):
        for j in range(len(vs)):
            a=json.loads(raw(f"a{m}-{j}"))
            ensure(len(a)==len({norm(r["instruction"]) for r in a})==805,"instruction keys")
    tok=tokenizer()
    # Keys allow disclosure of generic short answer reuse without any text or prompt.
    counts=Counter()
    train=set()
    encoded=set()
    original=set()
    for s,d,k,r,y,t,ids,_ in earlier():
        if s in ("train","fusion","cal"):
            original.add((h(norm(t)),h(str(ids))))
    exact_old={k for k,v in original}
    toks_old={v for k,v in original}
    sets={}
    reader=rows()
    aliases=re.compile(r"\b(?:astra|sol6[12]|fable|gpt|claude|gemini|mistral|llama|openai|anthropic|chatgpt|deepseek|qwen)\b",re.I)
    while chunk:=list(itertools.islice(reader,400)):
        codes=tok.encode_batch([r[7] for r in chunk],add_special_tokens=False)
        for r,c in zip(chunk,codes,strict=True):
            s,pub,t=r[0],r[1],r[7]
            if len(r)==9:
                ensure(r[8]==c.ids[:CAP],"token drift")
            if not t:
                continue
            k,v=h(norm(t)),h(str(c.ids[:CAP]))
            length="short" if len(t.split())<20 else "long"
            if s not in ("train","dev","cal"):
                if k in exact_old or v in toks_old:
                    counts["old/"+s+"/"+length]+=1
                if aliases.search(t):
                    counts["terms/"+s]+=1
            for higher,(texts,spans) in sets.items():
                if higher==s:
                    continue
                if s in ("train","dev","cal") and (k in texts or v in spans):
                    counts[s+"/"+higher+"/"+length]+=1
            textset,span=sets.setdefault(s,(set(),set()))
            textset.add(k)
            span.add(v)
    result=dict(overlap_or_markers=counts,unique_by_split={k:[len(a),len(b)] for k,(a,b) in sets.items()},
                unique_memory_questions=200,conversations=10,julis_ids=100,alpaca_keys=805,
                torch_seed=42,order_seed=71291)
    dst=ROOT/"reports/diverse-audit.json"
    if dst.exists():
        ensure(file(dst)==result,"drift")
    else:
        save(dst,result)
    print(result)


if __name__=="__main__":
    main()
