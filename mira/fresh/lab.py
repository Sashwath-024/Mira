"""Local, single-answer research demo. No network, history or model downloads."""
import queue
import threading
import tkinter as tk
from tkinter.scrolledtext import ScrolledText

class Detector:
    def __init__(self):
        from .transfer import restore
        self.m,self.cuts=restore()

    def analyze(self,text):
        from .transfer import predict,clean
        if len(text)>32768 or not clean(text).strip():
            return "Please paste one visible reply of 1 to 32,768 characters."
        p,s=predict(self.m,[clean(text)])["reject"]
        if s[0]<self.cuts["reject"]:
            return "Inconclusive"
        return "Closest match   /   "+("GPT","Claude","Gemini","Mistral","Llama")[p[0].argmax()]

def main():
    root=tk.Tk()
    root.title("MIRA   /   Conversation Lab")
    root.geometry("760x620")
    root.minsize(680,580)
    root.configure(bg="#f1f5f4")
    def label(t,size=11,color="#164345"):
        w=tk.Label(root,text=t,font=("Segoe UI",size),bg="#f1f5f4",fg=color,
                   wraplength=610,anchor="w",justify="left")
        w.pack(fill="x",padx=28,pady=6)
        return w
    label("MIRA     /     PRIVATE RESEARCH     •     LOCAL CPU",10)
    label("Which family does this reply resemble?",19)
    label("Paste one nonprivate answer without the question or model name. Keep line breaks and punctuation. This app saves no reply history.")
    box=ScrolledText(root,wrap="word",height=7,relief="flat",font=("Segoe UI",11),padx=12,pady=10)
    box.pack(fill="both",expand=True,padx=28,pady=8)
    row=tk.Frame(root,bg="#f1f5f4")
    row.pack(fill="x",padx=28)
    status=label("Waiting for a reply",16)
    label("Candidates include GPT, Claude, Gemini, Mistral and Llama. A match cannot verify a model or version. The filter accepted 456 of 600 Grok replies in a shared-chat test.",11,"#824b22")
    label("Experimental   /   Noncommercial use only",10)
    q=queue.Queue()
    detector=None
    def work(text):
        nonlocal detector
        try:
            if detector is None:
                detector=Detector()
            q.put(detector.analyze(text))
        except Exception:
            q.put("Could not load or verify the local model.")
    def check():
        try:
            status.configure(text=q.get_nowait())
        except queue.Empty:
            root.after(80,check)
            return
        for w in (box,run,clear):
            w.configure(state="normal")
    def start():
        t=box.get("1.0","end-1c")
        for w in (box,run,clear):
            w.configure(state="disabled")
        status.configure(text="Comparing locally…")
        threading.Thread(target=work,args=(t,),daemon=True).start()
        check()
    def reset(event=None):
        status.configure(text="Waiting for a reply")
    def erase():
        box.delete("1.0","end")
        reset()
    def changed(event):
        if box.edit_modified():
            reset()
            box.edit_modified(False)
    box.bind("<<Modified>>",changed)
    run=tk.Button(row,text="Check reply",command=start,bg="#125949",fg="white",padx=14,pady=6)
    clear=tk.Button(row,text="Clear",command=erase,padx=14,pady=6)
    run.pack(side="left",padx=(0,10))
    clear.pack(side="left")
    root.mainloop()

if __name__=="__main__":
    main()
