"""Process-local timeout extension for authenticated local evaluation."""
import http.client
from .active import main,ROOT,save,lock,HERE


class SlowLocal(http.client.HTTPConnection):
    def __init__(self,host,port=None,**kwargs):
        if host!="127.0.0.1":
            raise ValueError("local only")
        super().__init__(host,port,**dict(kwargs,timeout=900))


if __name__=="__main__":
    save(ROOT/"data/single-timeout.json",lock([HERE/"resume.py",ROOT/"research/single-timeout.md"]))
    http.client.HTTPConnection=SlowLocal
    main()
