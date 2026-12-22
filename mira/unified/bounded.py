"""In-memory reader for a deliberately small subset of tar.gz. Never extract."""
import re,json,zlib,os
from pathlib import PureWindowsPath

LIMIT=120*1024**2
BLOCK=512

def check(ok,why):
    if not ok:raise ValueError(why)

def number(field):
    s=field.strip(b" \0")
    check(re.fullmatch(b"[0-7]+",s),"numeric")
    return int(s,8)

def string(field):
    name,_,end=field.partition(b"\0")
    check(not end.strip(b"\0"),"embedded")
    return name.decode("ascii")

def entries(b):
    check(0<len(b)<=32000000,"compressed")
    decoder=zlib.decompressobj(31)
    data=decoder.decompress(b,LIMIT+1)
    check(len(data)<=LIMIT and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"stream")
    check(len(data)%BLOCK==0,"alignment")
    i=0
    paths=set()
    found=[]
    while True:
        block=data[i:i+BLOCK]
        check(len(block)==BLOCK,"missing end")
        if not any(block):
            check(len(data)-i>=1024 and not any(memoryview(data)[i:]),"end")
            return data,found
        check(len(paths)<2048,"count")
        check(number(block[148:156])==sum(block[:148])+256+sum(block[156:]),"checksum")
        magic=block[257:265]
        check(magic in (b"ustar\x0000",b"ustar  \x00"),"format")
        kind=block[156:157]
        check(kind in (b"\0",b"0",b"5") and not any(block[157:257]),"type")
        n=number(block[124:136])
        check(n<=32000000 and (kind!=b"5" or n==0),"member")
        name=string(block[:100])
        if magic==b"ustar\x0000":
            prefix=string(block[345:500])
            if prefix:name=prefix+"/"+name
        else:check(not any(block[345:]),"extension")
        if kind==b"5":name=name.removesuffix("/")
        parts=name.split("/")
        check(len(parts)<=32 and all(re.fullmatch(r"[a-zA-Z0-9_.+() -]+",p)
            and not p.endswith((" ",".")) and not os.path.isreserved(p) for p in parts),"path")
        check(not PureWindowsPath(name).anchor and name.casefold() not in paths,"duplicate")
        paths.add(name.casefold())
        start=i+BLOCK
        i=start+((n+511)//512)*512
        check(i<=len(data) and not any(data[start+n:i]),"padding")
        if kind!=b"5" and name.lower().endswith(".jsonl"):found.append((start,n))
    # No filesystem destinations.

def unique(pairs):
    d=dict(pairs)
    check(len(d)==len(pairs),"keys")
    return d

def records(data,start,n):
    end=start+n
    count=0
    while start<end:
        stop=data.find(b"\n",start,end)
        if stop<0:stop=end
        check(stop-start<=2000000 and count<50000,"records")
        line=data[start:stop].strip()
        start=stop+1
        count+=1
        if not line:continue
        text=line.decode("utf8")
        depth=0
        quoted=escaped=False
        for c in line:
            if escaped:escaped=False
            elif quoted and c==92:escaped=True
            elif c==34:quoted=not quoted
            elif not quoted and c in (123,91):
                depth+=1
                check(depth<=48,"depth")
            elif not quoted and c in (125,93):depth-=1
        r=json.loads(text,object_pairs_hook=unique)
        check(isinstance(r,dict),"record")
        yield r
