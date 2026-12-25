"""Download the public files listed in catalogue/public-files.json, check them, and put them where the code expects them. Plain Python, no packages.

python -m mira.fetch_public              show the groups
python -m mira.fetch_public reader chats download groups
"""
import hashlib,json,sys,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def fetch(r,root=ROOT):
    p=(root/r["path"]).resolve();assert p.is_relative_to((root/"data").resolve()) and r["url"].startswith("https://huggingface.co/"),r["path"]
    if p.exists():
        h=hashlib.sha256()
        with open(p,"rb") as f:
            while b:=f.read(1<<20):h.update(b)
        if h.hexdigest()!=r["sha256"]:raise SystemExit(f"{p} exists but differs, so it was left alone")
        print("already here",r["path"]);return
    p.parent.mkdir(parents=True,exist_ok=True);t=p.with_name(p.name+".part");h=hashlib.sha256();n=0
    with urllib.request.urlopen(urllib.request.Request(r["url"],headers={"User-Agent":"research-client"}),timeout=60) as s,open(t,"wb") as f:
        while b:=s.read(1<<20):
            n+=len(b)
            if n>r["bytes"]:break
            h.update(b);f.write(b)
    if n!=r["bytes"] or h.hexdigest()!=r["sha256"]:t.unlink();raise SystemExit("download does not match its checksum: "+r["path"])
    t.replace(p);print("saved",r["path"])

def main():
    rows=json.loads((ROOT/"catalogue/public-files.json").read_text(encoding="utf-8"));groups=sorted({r["group"] for r in rows});want=sys.argv[1:]
    if not want:
        for g in groups:q=[r for r in rows if r["group"]==g];print(g,len(q),"files",round(sum(r["bytes"] for r in q)/1e6,1),"MB","(sealed test, do not open before a plan allows it)" if g=="sealed" else "")
        return
    if set(want)-set(groups):raise SystemExit("unknown group, choose from "+", ".join(groups))
    for r in rows:
        if r["group"] in want:fetch(r)
if __name__=="__main__":main()
