"""Second unseen family for the locked open-set assessment."""
from .assets import STORE,piece,BLOCK,check,direct,staging
from concurrent.futures import ThreadPoolExecutor

DANUBE=dict(label="Danube500",repo="bartowski/h2o-danube3-500m-chat-GGUF",
    revision="34005c67faf918e19c8748e501fa8418b51060fe",file="h2o-danube3-500m-chat-Q4_K_M.gguf",
    license="Apache-2.0",size=317877760,sha256="cf914c12a2143bae2a7a3d87cfb7ebfb3b25a922ec40f183c9158b9889260648")


if __name__=="__main__":
    direct(STORE).mkdir(exist_ok=True)
    target=direct(STORE/DANUBE["file"])
    if not target.exists():
        with ThreadPoolExecutor(3) as pool,staging(target) as tmp:
            with tmp.open("wb") as f:
                for p in pool.map(piece,[(DANUBE,i) for i in range(0,DANUBE["size"],BLOCK)]):
                    f.write(p.read_bytes())
            check(tmp,DANUBE["sha256"])
    check(target,DANUBE["sha256"])
    print("Danube verified")
