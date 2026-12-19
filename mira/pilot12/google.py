"""Google-issued text checkpoint, never a Gemini label."""
from mira.pilot10 import assets
from mira.pilot10.assets import ROOT,direct,check,staging,ThreadPoolExecutor

SRC=dict(label="Gemma4E2B",repo="google/gemma-4-E2B-it-qat-q4_0-gguf",
    revision="675cff42a74c774d6cb76f76d8eacb49b48c9b93",file="gemma-4-E2B_q4_0-it.gguf",size=3349516256,
    sha256="fa401b55b07ee70a54c6dae3903c783a6e65064312529ea57175cb5f8dec6634")
STORE=ROOT/"data/pilot12-google"
PATH=STORE/SRC["file"]

if __name__=="__main__":
    assets.STORE,assets.SRC=STORE,SRC
    direct(STORE).mkdir(exist_ok=True)
    if not direct(PATH).exists():
        with ThreadPoolExecutor(6) as pool,staging(PATH) as tmp:
            with tmp.open("wb") as out:
                for p in pool.map(assets.part,range(0,SRC["size"],assets.BLOCK)):
                    out.write(p.read_bytes())
            check(tmp,SRC["sha256"])
    check(PATH,SRC["sha256"])
    print("verified")
