"""Project the Claude interviewer only. Never persist human turns."""
from .intake import csv,io,BASE,direct,re,visible,ensure,hashlib,digest,save,staging
from .data import read,rows,token
from mira.diverse.intake import get

PINS={"creatives":(1116650,"2b8aecbd2953a498c14ddbc5f0e98d06b3d6a2e2"),
      "scientists":(1066693,"93c6cda287c30fd4e1cd40feef450c37a7cd31bb"),
      "workforce":(9251048,"25f738e47dbb3bac7bdfe7acc5d1b6c892be87e5")}
SRC="https://huggingface.co/datasets/Anthropic/AnthropicInterviewer/resolve/c9e1ec1e6b093712b9c42235c7303ece647490e9/interview_transcripts/"
PATH=BASE/"interviews.txt"
def followup(text):
    n=0
    for turn in re.split(r"(?m)^(?=Assistant:|User:|AI:)",text):
        if turn.startswith("User:"):
            n+=1
        if n>=2 and turn.startswith("AI:"):
            t=visible(turn[3:].strip())
            if t and "[masked]" not in t:
                return " ".join(t.split())

def main():
    seen={token(r[4]) for r in read()}
    seen.update(token(r[7]) for r in rows())
    out=[]
    info={}
    for k,(n,sha) in PINS.items():
        b=get(SRC+k+"_transcripts.csv",n)
        ensure(len(b)==n and hashlib.sha1(b"blob "+str(n).encode()+bytes(1)+b).hexdigest()==sha,"file")
        raw=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
        start=len(out)
        for r in raw:
            t=followup(r["text"])
            if t and token(t) not in seen:
                seen.add(token(t))
                out.append(t)
        info[k]=[len(raw),len(out)-start]
    ensure(sum(v[0] for v in info.values())==1250 and out,"interviews")
    with staging(PATH) as tmp:
        tmp.write_text("\n".join(out),encoding="utf8")
    save(BASE/"interviews.json",dict(counts=info,sha=digest(PATH)))
    print(info)
if __name__=="__main__":
    main()
