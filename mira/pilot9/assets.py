from mira.pilot7 import assets
from mira.storage import direct

STORE=assets.ROOT/"data/pilot9-models"
NEW=[
dict(label="Sailor1B",repo="bartowski/Sailor2-1B-Chat-GGUF",revision="9f8154a0ffdf04bb7f29e4f6c3cb938b9178dba3",file="Sailor2-1B-Chat-Q4_K_M.gguf",size=738628576,sha256="782e8abed13d51a2083eadfb2f6d94c2cd77940532f612a99e6f6bec9b3501d4"),
dict(label="Phi35",repo="bartowski/Phi-3.5-mini-instruct-GGUF",revision="6d70da17e749a471ccb62ade694486011a75cda3",file="Phi-3.5-mini-instruct-Q4_K_M.gguf",size=2393232672,sha256="e4165e3a71af97f1b4820da61079826d8752a2088e313af0c7d346796c38eff5")]
if __name__=="__main__":
    direct(STORE).mkdir(exist_ok=True)
    assets.STORE=STORE
    for item in NEW:
        assets.finish(item)
