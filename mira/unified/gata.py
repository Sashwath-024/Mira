"""Project only an eligible visible answer from each opt-in Gata preview thread."""
import csv,io,re
from .rise import get,BASE,verify,h,ensure
from .rise import save,Counter
from mira.fresh.intake import visible,norm
URL="https://huggingface.co/datasets/Gata-community/ChatGPT-RealUser-2.2M-preview/resolve/75d746a9456680695e5fc78be305a99e4c05ff0f/ChatGPT-RealUser-2.2M-preview.csv"

def first(s):
    # Non-JSON, inconsistent quotation marks. Stop at the first turn terminator.
    m=re.search(r"(?m)^\t\t'AI_response': ['‘](.*?)['’]\s*\n\t\}",s,re.S)
    if not m or "user_question" in m[1] or "AI_response" in m[1]:
        return ""
    return visible(m[1].strip())
def main():
    b=get(URL,4513903)
    verify(b,"7eff40e0fd983ca84feac1f2bb50855c5a0337f4")
    data=[]
    counts=Counter()
    for r in csv.DictReader(io.StringIO(b.decode("utf8"))):
        model=r["LLM_type"]
        ensure(model in ("GPT-3.5","GPT-4","o1"),"label")
        t=first(r["conversation"])
        counts[model]+=1
        if t:
            data.append([h(r["user_id"]),h(r["conversation_id"]),model,t])
    ensure(sum(counts.values())==600,"count")
    save(BASE/"gata.json",data)
    print(counts,len(data),len(set(r[0] for r in data)),len(set(r[1] for r in data)))
if __name__=="__main__":
    main()
