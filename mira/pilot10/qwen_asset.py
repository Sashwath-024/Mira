"""A second pinned open checkpoint for the same matched feasibility cohort."""
from . import assets
from .assets import ROOT,direct,check,staging,ThreadPoolExecutor

SRC=dict(label="Qwen35-4B",repo="unsloth/Qwen3.5-4B-GGUF",revision="e87f176479d0855a907a41277aca2f8ee7a09523",
    file="Qwen3.5-4B-Q4_K_M.gguf",size=2740937888,sha256="00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4")
STORE=ROOT/"data/pilot10-qwen"
PATH=STORE/SRC["file"]


if __name__=="__main__":
    assets.STORE,assets.SRC=STORE,SRC
    direct(STORE).mkdir(exist_ok=True)
    if not direct(PATH).exists():
        with ThreadPoolExecutor(4) as pool,staging(PATH) as tmp:
            with tmp.open("wb") as out:
                for p in pool.map(assets.part,range(0,SRC["size"],assets.BLOCK)):
                    out.write(p.read_bytes())
            check(tmp,SRC["sha256"])
    check(PATH,SRC["sha256"])
    print("verified")
