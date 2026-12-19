"""Independent prompt alignment checks without retaining questions."""
import unicodedata,re
from .intake import *
from mira.pilot8.collect import file


def normalize(t):
    return " ".join(unicodedata.normalize("NFKC",t).casefold().split())


def run():
    byword={}
    byitem={}
    telemetry=set()
    stops=Counter()
    for r in scan(True):
        if r["prompt_variant"]=="paper" and r["setting"] in GROUND:
            word=r["word"]
            ensure(byword.setdefault(normalize(word),hashtext(word))==hashtext(word),"word collision")
    ensure(len(byword)==293,"word grid")
    for i,(label,h) in enumerate(PINS.items()):
        url=HH+"data/exp_mbti_"+label+".json"
        b=subprocess.run(["curl.exe","-q","-fsSL","--proto","=https","--max-filesize","15000000",
            "--max-time","120","--retry","2",url],check=True,stdout=subprocess.PIPE).stdout
        ensure(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==h,"blob")
        rows=json.loads(b)["results_by_persona"]["Default"]["responses"]
        for r in rows:
            item=(r["scale"],str(r["item_id"]))
            pair=(hashtext(r["user_prompt"]),hashtext(r["item_text"]))
            ensure(byitem.setdefault(item,pair)==pair,"alignment")
            for s in r["samples"]:
                meta=s.get("telemetry") or {}
                telemetry.update(meta.keys())
                stops[str(meta.get("finish_reason"))]+=1
    ensure(len(byitem)==len({x[0] for x in byitem.values()})==221,"unique IDs")
    print(len(byword),len(byitem),sorted(telemetry),stops)
    save(ROOT/"reports/pilot11-check.json",dict(unique_normalized_words=len(byword),
        aligned_items=len(byitem),finish_reasons=stops))


if __name__=="__main__":
    run()
