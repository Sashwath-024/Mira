"""Private noncommercial local research sandbox. Never persist input."""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
import queue,threading
from .data import clean,LABELS,tokenizer,CAP,ensure,file,digest
from .probes import prompt

NAMES=("GPT","Claude","Gemini","Mistral","Llama")


class Lab:
    def __init__(self):
        from .gpu import setup
        setup()
        from .evaluate import RESULT,read_params,np
        from .infer import folder,restore
        self.report=file(RESULT)
        run=folder(self.report["run"])
        for k in ("epoch3.safetensors","features.npz","fusion.npz"):
            ensure(digest(run/k)==self.report["hashes"][k],"receipt")
        self.net=restore(run,"cuda")
        self.tok=tokenizer()
        self.features=read_params(run)
        with np.load(run/"fusion.npz",allow_pickle=False) as p:
            self.fusion=dict(p)

    def compare(self,text):
        from .network import batch,score
        from .evaluate import probabilities,predict
        t=clean(text)
        enc=self.tok.encode(t,add_special_tokens=False)
        ensure(enc.ids,"empty")
        short=t[:enc.offsets[CAP-1][1]] if len(enc.ids)>CAP else t
        v=predict(self.features,[t],[short])
        v["clipped"],v["raw"]=[a.cpu().numpy().astype(float) for a in score(self.net,batch([enc.ids[:CAP]],"cuda"))]
        p=probabilities(self.fusion,v)
        order=(-p["fusion"][0]).argsort()
        margin=p["fusion"].max()>=self.report["cuts"]["fusion"]
        absolute=v["raw"].max()>=self.report["absolute"]
        ok=bool(margin and absolute)
        i,j=sorted(order[:2])
        genre=self.report["prompts"]["pairs"][f"{i}-{j}"]
        leaders=tuple(int(p[k][0].argmax()) for k in ("fusion","clipped","full"))
        return ok,leaders,genre,len(enc.ids)


class App:
    def __init__(self,root):
        self.root=root
        self.lab=None
        self.results=queue.Queue()
        self.genre=None
        self.serial=0
        root.title("MIRA  /  Five-family lab")
        root.configure(bg="#f5f5ef")
        root.geometry("790x690")
        root.minsize(700,620)
        def line(t,size=11,color="#17333e",bold=False):
            w=tk.Label(root,text=t,bg="#f5f5ef",fg=color,anchor="w",justify="left",wraplength=635,
                       font=("Segoe UI",size,"bold" if bold else "normal"))
            w.pack(fill="x",padx=26,pady=5)
            return w
        line("MIRA    /    PRIVATE NONCOMMERCIAL RESEARCH",10,"#006455",True)
        line("Which family fits this reply?",21,bold=True)
        line("GPT    ·    Claude    ·    Gemini    ·    Mistral    ·    Llama",12,"#006455",True)
        line("Paste a nonprivate English answer without its prompt or app labels. For best comparability use 80–240 words. Local processing only. No replies saved.")
        self.text=ScrolledText(root,height=7,padx=10,pady=9,font=("Segoe UI",11),bd=0,wrap="word")
        self.text.pack(fill="both",expand=True,padx=26,pady=8)
        bar=tk.Frame(root,bg="#f5f5ef")
        bar.pack(fill="x",padx=26,pady=5)
        def button(t,cmd):
            b=tk.Button(bar,text=t,command=cmd,bg="#006455",fg="white",bd=0,padx=13,pady=7,font=("Segoe UI",10,"bold"))
            b.pack(side="left",padx=(0,8))
            return b
        self.run=button("Compare locally",self.start)
        button("Clear",self.clear)
        button("Copy optional prompt",self.copy)
        self.status=line("Waiting for an answer",14,"#006455",True)
        self.info=line("")
        self.note=line("",10)
        line("Research only. On another publisher’s GPT and Claude replies, just 5 of 111 displayed choices were correct. A label cannot establish identity. MAABench by Ko et al. · CC BY-NC 4.0",10,"#864324")
        root.after(100,self.poll)

    def copy(self):
        from .data import ROOT
        genre=self.genre or file(ROOT/"reports/atlas.json")["prompts"]["default"]
        self.root.clipboard_clear()
        self.root.clipboard_append(prompt(genre))
        self.note.configure(text="Copied an experimental writing prompt. Test a fresh answer separately.")

    def clear(self):
        self.serial+=1
        self.genre=None
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.status.configure(text="Waiting for an answer")
        self.info.configure(text="")
        self.note.configure(text="")

    def start(self):
        t=self.text.get("1.0","end-1c")
        self.info.configure(text="")
        self.note.configure(text="")
        self.genre=None
        if len(t)>32768 or len(clean(t).strip())<=20:
            self.status.configure(text="Use 21–32,768 visible characters, without hidden channels.")
            return
        self.text.configure(state="disabled")
        self.run.configure(state="disabled")
        self.status.configure(text="Comparing locally on the GPU…")
        threading.Thread(target=self.worker,args=(self.serial,t),daemon=True).start()

    def worker(self,serial,t):
        try:
            if self.lab is None:
                self.lab=Lab()
            result=self.lab.compare(t)
            self.results.put((serial,result))
        except Exception:
            self.results.put((serial,None))

    def poll(self):
        try:
            serial,r=self.results.get_nowait()
            self.run.configure(state="normal")
            self.text.configure(state="normal")
            if serial==self.serial:
                if r is None:
                    self.status.configure(text="Unable to load or verify local GPU research files.")
                else:
                    ok,(f,n,c),genre,count=r
                    if ok:
                        self.status.configure(text="Closest family in this set · "+NAMES[f])
                        self.info.configure(text=f"Neural model favored {NAMES[n]}. Character model favored {NAMES[c]}.")
                    else:
                        self.genre=genre
                        self.status.configure(text="Inconclusive")
                        self.info.configure(text="One or both evidence checks failed. The optional prompt targets the two closest families.")
                    self.note.configure(text=f"Neural context used {min(count,CAP)} of {count} tokens. Other features used the full reply.")
        except queue.Empty:
            pass
        self.root.after(100,self.poll)


if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()
