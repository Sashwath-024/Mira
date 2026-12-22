"""Additional native Anthropic responses, same split as first pass."""
from . import speech959 as sp
import sys
ART=sp.ex.RUN/"native959.npz"
REPORT=sp.ROOT/"reports/native959.json"
ALIASES={"anthropic/claude-sonnet-5":{"anthropic/claude-sonnet-5-20260630"},
         "anthropic/claude-fable-5":{"anthropic/claude-5-fable-20260609","anthropic/claude-fable-5-20260609"}}
def parse(a,name,c):
    r=a.get("response") or {}
    if not isinstance(r,dict):return sp.parse(a,name,c)
    if name.startswith("deepseek/") and r.get("model")==name+"-20260423" and a.get("api_model")==name:
        c["dated_outside"]+=1
        r=dict(r,model=name)
    if name.endswith("5.6") and r.get("model")==a.get("api_model")==name.split("/")[1].replace(".","-"):
        a=dict(a,api_model=name)
        r=dict(r,model=name)
    if r.get("model") in ALIASES.get(name,set()):
        c["dated"]+=1
        r=dict(r,model=name)
    if "choices" not in r and r.get("role")=="assistant" and r.get("stop_reason")=="end_turn":
        text=sp.work.visible(r.get("content"))
        if text:
            c["native"]+=1
            r=dict(r,choices=[dict(finish_reason="stop",message=dict(role="assistant",content=text))])
    return sp.parse(dict(a,response=r),name,c)
if __name__=="__main__":
    with sp.threadpool_limits(1):sp.work.guarded(lambda:sp.main(sys.modules[__name__]))
