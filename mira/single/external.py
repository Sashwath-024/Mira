"""Independent publisher challenge. Never fitted."""
import hashlib,subprocess,json
from .data import BASE,ROOT,direct,save,ensure,digest

URL="https://raw.githubusercontent.com/julienmerconsulting/llm-determinism-bench/850af3e8980fcb2f246b312301748822e7284ab5/"
VERSIONS=["gpt-5-4-nano","gpt-5-4","haiku-4-5","opus-4-7","opus-4-8"]


def read(path,h):
    b=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--retry","2","--max-filesize","150000",
                      "--max-time","45",URL+path],stdout=subprocess.PIPE,check=True).stdout
    ensure(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes(1)+b).hexdigest()==h,"source drift")
    return b


def main():
    license=read("LICENSE","267a512dca853834b1e6e38b5937d288b38750da").decode()
    rows=json.loads(read("results/responses_consolidated.json","65de172c2d189a34932c1c240e4bf61557caf1ab"))
    ensure(len(rows)==len({r["prompt_id"] for r in rows})==93,"grid")
    answers=[]
    for r in rows:
        ensure(set(r["responses"])==set(VERSIONS),"labels")
        answers.append([r["category"],*[r["responses"][k] or "" for k in VERSIONS]])
    p=BASE/"external.json"
    save(p,dict(license=license,answers=answers,versions=VERSIONS))
    save(ROOT/"reports/single-external-source.json",dict(license=license,source=URL,labels=VERSIONS,sha256=digest(p)))
    print(len(answers),sum(bool(t) for row in answers for t in row[1:]))


if __name__=="__main__":
    main()
