"""Compare a single visible answer locally against historical benchmark groups."""
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
import queue,threading
from .data import clean

LABELS=("GPT-4o mini · Jul 2024","GPT-5 nano · Aug 2025","Claude 3.5 Haiku · Oct 2024","Claude Sonnet 4.5 · Sep 2025")
BG="#f3f5f2"
INK="#162d36"
GREEN="#006456"


class App:
    def __init__(self,root):
        self.root=root
        root.title("MIRA   /   One reply")
        root.configure(bg=BG)
        root.minsize(700,630)
        root.geometry("780x720")
        self.events=queue.Queue()
        self.generation=0
        self.bundle=None
        def line(text,sz=11,color=INK,bold=False):
            w=tk.Label(root,text=text,wraplength=640,bg=BG,fg=color,justify="left",anchor="w",
                font=("Segoe UI",sz,"bold" if bold else "normal"))
            w.pack(fill="x",padx=28,pady=5)
            return w
        line("MIRA   /   RESEARCH PREVIEW",10,GREEN,True)
        line("One reply",23,INK,True)
        line("Paste one visible answer without the question, speaker name or app interface. Avoid private content. This runs locally and does not save your reply.")
        self.text=ScrolledText(root,height=7,font=("Segoe UI",11),bd=0,padx=10,pady=10,wrap="word",undo=False)
        self.text.pack(fill="both",expand=True,padx=28,pady=8)
        controls=tk.Frame(root,bg=BG)
        controls.pack(fill="x",padx=28,pady=4)
        def button(title,cmd):
            b=tk.Button(controls,text=title,command=cmd,font=("Segoe UI",10,"bold"),bd=0,padx=18,pady=8,bg=GREEN,fg="white")
            b.pack(side="left",padx=(0,10))
            return b
        self.run=button("Compare reply",self.compare)
        button("Clear",self.clear)
        self.status=line("Waiting for one reply",13,GREEN,True)
        self.result=line("",11)
        self.detail=line("",10)
        line("Only four historical benchmark labels are compared. Other versions, Gemini, human writing and edited answers can all look like a match. Never use this as proof of authorship.",10,"#804123")
        root.after(100,self.poll)

    def clear(self):
        self.generation+=1
        self.text.delete("1.0","end")
        self.result.configure(text="")
        self.detail.configure(text="")
        self.status.configure(text="Waiting for one reply")

    def compare(self):
        t=self.text.get("1.0","end-1c")
        if not 1<=len(t)<=32768 or not clean(t):
            self.status.configure(text="Use a visible reply of 1–32,768 characters, without hidden channels.")
            return
        self.run.configure(state="disabled")
        self.status.configure(text="Comparing locally…")
        self.result.configure(text="")
        self.detail.configure(text="")
        threading.Thread(target=self.classify,args=(self.generation,t),daemon=True).start()

    def classify(self,version,t):
        try:
            from .transfer import load,infer,torch
            torch.set_num_threads(3)
            if self.bundle is None:
                self.bundle=load()
            scores,cuts,ok=infer(self.bundle,[t])
            v=scores["ensemble"][0]
            order=(-v).argsort()
            names=("char","cnn","bge")
            votes=[int(scores[k][0].argmax()) for k in names]
            n=sum(i==order[0] for i in votes)
            title="Closest benchmark group" if v.max()>=cuts["ensemble"] else "Below the experimental matching threshold"
            if len(t.strip())<=20:
                title="Too short for a reliable conclusion"
            ranking="\n".join(f"{j}.  {LABELS[i]}" for j,i in enumerate(order[:3],1))
            summary=f"{n}/3 component models favor the first label. This is a forced ranking, not a probability."
            self.events.put((version,title,ranking,summary))
        except Exception:
            self.events.put((version,"Unable to verify or run local models.","","Check the private artifacts and Python environment."))

    def poll(self):
        try:
            version,title,result,detail=self.events.get_nowait()
            self.run.configure(state="normal")
            if self.generation==version:
                self.status.configure(text=title)
                self.result.configure(text=result)
                self.detail.configure(text=detail)
        except queue.Empty:
            pass
        self.root.after(100,self.poll)


if __name__=="__main__":
    root=tk.Tk()
    App(root)
    root.mainloop()
