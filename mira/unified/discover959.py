"""Exact strings in public cards are leads only."""
from . import work as w,agent950 as ag
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import json,urllib.parse,re
REPORT=w.ROOT/"reports/discover959.json"
def query(m):
    q=urllib.parse.quote('"'+m+'"')
    a=json.loads(w.get(w.HF+'api/search/full-text?q='+q+'&type=dataset&limit=100',20000000))
    return [x["name"] for x in a["hits"] if not x["isPrivate"] and
            re.search(r'license:(?:mit|cc-by-4\.0|apache-2\.0|cc0-1\.0)(?:,|$)',x["tags"] or "")]
def main():
    names=defaultdict(list)
    with ThreadPoolExecutor(3) as pool:
        for m,items in zip(w.TARGETS,pool.map(query,w.TARGETS)):
            for k in items:names[k].append(m)
    ag.record(REPORT,dict(names))
    print(len(names),sorted([(len(a),k) for k,a in names.items()],reverse=True)[:25])
if __name__=="__main__":main()
