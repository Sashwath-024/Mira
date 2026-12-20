"""Run the fixed comparison on a pasted reply, in memory and on this machine."""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
import threading,queue
from .data import CAP,ROOT,clean,tokenizer,digest,ensure,file


NAMES=("GPT","Claude","Gemini","Mistral","Llama")


class Lab:
    def __init__(self):
        from mira.atlas.gpu import setup
        setup()
        from .infer import load_new
        from .fusion import folder,RESULT,params,LINEAR
        report=file(RESULT)
        run=folder(report["run"])
        self.cuts=report["cuts"]
        self.tok=tokenizer()
        for k in (*LINEAR,"stack"):
            pin=report["hashes"]["stack.npz"] if k=="stack" else report["linear"][k]["sha"]
            ensure(pin==digest(run/(k+".npz")),"model drift")
        ensure(report["hashes"]["epoch3.safetensors"]==digest(run/"epoch3.safetensors"),"adapter")
        self.net=load_new(run)
        self.params={k:params(run,k) for k in LINEAR}
        self.stack=params(run,"stack")

    def compare(self,text):
        from mira.atlas.network import batch,score
        from .fusion import outputs,apply
        t=clean(text)
        ids=self.tok.encode(t,add_special_tokens=False).ids
        ensure(len(t.strip())>20 and ids,"input")
        v={k:apply(k,p,[t]) for k,p in self.params.items()}
        v["clipped"],v["raw"]=[z.cpu().numpy().astype(float) for z in score(self.net,batch([ids[:CAP]],"cuda"))]
        prob=outputs(self.stack,v)
        votes=tuple(int(prob[k][0].argmax()) for k in ("combined","mixed","word","neural"))
        return votes,bool(prob["combined"].max()>=self.cuts["combined"]),bool(v["raw"].max()>=self.cuts["absolute"]),len(ids)


class App:
    def __init__(self,root):
        self.root=root
        self.model=None
        self.version=0
        self.events=queue.Queue()
        root.title("MIRA   /   Cross-publisher study")
        root.geometry("790x700")
        root.minsize(700,625)
        root.configure(bg="#f2f5f6")
        def line(t,size=11,color="#14343f",bold=False):
            w=tk.Label(root,text=t,bg="#f2f5f6",fg=color,font=("Segoe UI",size,"bold" if bold else "normal"),
                justify="left",anchor="w",wraplength=640)
            w.pack(fill="x",padx=28,pady=5)
            return w
        line("MIRA    /    PRIVATE RESEARCH     •     NONCOMMERCIAL",10,"#116753",True)
        line("One reply, five possible families",20,bold=True)
        line("GPT    ·    Claude    ·    Gemini    ·    Mistral    ·    Llama",12,"#116753",True)
        line("Paste a nonprivate reply without its question, speaker or app labels. Keep the original punctuation and line breaks. Your text stays on this computer and is never saved by this lab.")
        self.text=ScrolledText(root,height=7,wrap="word",bd=0,font=("Segoe UI",11),padx=12,pady=10)
        self.text.pack(fill="both",expand=True,padx=28,pady=8)
        controls=tk.Frame(root,bg="#f2f5f6")
        controls.pack(fill="x",padx=28,pady=4)
        def button(t,fn):
            w=tk.Button(controls,text=t,command=fn,font=("Segoe UI",10,"bold"),bg="#125949",fg="white",bd=0,padx=16,pady=9)
            w.pack(side="left",padx=(0,10))
            return w
        self.run=button("Compare locally",self.start)
        button("Clear",self.clear)
        self.status=line("Waiting for one reply",14,"#116753",True)
        self.detail=line("")
        self.note=line("",10)
        line("A match can be wrong even when both checks pass. Human writing and other models can fit these families. Do not use this as proof of authorship or an exact model version.",10,"#88411a")
        self.text.bind("<<Modified>>",self.changed)
        root.after(100,self.poll)

    def changed(self,event):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            if self.text.cget("state")=="normal":
                self.reset()

    def reset(self):
        self.status.configure(text="Waiting for one reply")
        self.detail.configure(text="")
        self.note.configure(text="")

    def clear(self):
        self.version+=1
        self.text.configure(state="normal")
        self.text.delete("1.0","end")
        self.reset()

    def start(self):
        t=self.text.get("1.0","end-1c")
        self.text.edit_modified(False)
        self.reset()
        if len(t)>32768 or len(clean(t).strip())<=20:
            self.status.configure(text="Use 21–32,768 visible characters without hidden channels.")
            return
        self.run.configure(state="disabled")
        self.text.configure(state="disabled")
        self.status.configure(text="Comparing on the local GPU…")
        threading.Thread(target=self.worker,args=(self.version,t),daemon=True).start()

    def worker(self,version,t):
        try:
            if self.model is None:
                self.model=Lab()
            self.events.put((version,self.model.compare(t)))
        except Exception:
            self.events.put((version,None))

    def poll(self):
        try:
            version,result=self.events.get_nowait()
            self.run.configure(state="normal")
            self.text.configure(state="normal")
            if version==self.version:
                if result is None:
                    self.status.configure(text="Could not verify or load local GPU files.")
                else:
                    (f,c,w,n),margin,fit,length=result
                    if margin and fit:
                        self.status.configure(text="Closest family in this set · "+NAMES[f])
                        self.detail.configure(text=f"Character model chose {NAMES[c]}, word model chose {NAMES[w]} and neural model chose {NAMES[n]}.")
                    else:
                        self.status.configure(text="Inconclusive")
                        self.detail.configure(text="The reply is a poor fit for the training examples." if not fit else "The combined score is below the comparison threshold.")
                    self.note.configure(text=f"Neural model used {min(length,CAP)} of {length} tokens. Text models used the entire reply.")
        except queue.Empty:
            pass
        self.root.after(100,self.poll)


if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()
